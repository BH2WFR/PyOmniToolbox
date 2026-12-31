"""Install per-user desktop launcher entries without shipping binary artifacts."""

from pathlib import Path
import os
import plistlib
import shlex
import subprocess
import sys
import tempfile
from typing import TYPE_CHECKING, cast

from launcher.process import ROOT, invoking_uid, windows_python
from utils import ConfigStore, Paths
from utils.app_icons import icon_path, windows_app_id
from utils.macos_permissions import desktop_command

if TYPE_CHECKING:
    # These COM interface types are supplied only by the pywin32 stubs.
    from _win32typing import PyIPersistFile, PyIPropertyStore, PyIShellLink  # pyright: ignore[reportMissingModuleSource]

NAME = "PyOmniToolbox"
BUNDLE_ID = "org.pyomnitoolbox.launcher"
_ENTRY = ROOT / "pyomni-gui.py"


def _launcher_ico() -> bytes:
    """Render independent PNG frames for the Windows Shell without a QApplication."""
    import struct
    from PySide6 import QtCore, QtGui, QtSvg

    source = icon_path(_ENTRY)
    if source is None:
        raise FileNotFoundError("Missing launcher artwork.")
    renderer = QtSvg.QSvgRenderer(str(source))
    if not renderer.isValid():
        raise ValueError(f"Cannot render {source}.")

    # Each frame is drawn directly from the SVG. Align the case edges to the
    # pixel grid at small sizes, keeping room for its white outline.
    frames = ((16, 0.5), (20, 0.25), (24, 0.75), (32, 0), (40, 0.5), (48, 0.75), (64, 0), (256, 0))
    directory = bytearray(struct.pack("<HHH", 0, 1, len(frames)))
    images = bytearray()
    record = struct.Struct("<BBBBHHII")
    offset = len(directory) + record.size * len(frames)
    for size, inset in frames:
        image = QtGui.QImage(size, size, QtGui.QImage.Format.Format_ARGB32_Premultiplied)
        image.fill(QtCore.Qt.GlobalColor.transparent)
        with QtGui.QPainter(image) as painter:
            side = size - 2 * inset
            renderer.render(painter, QtCore.QRectF(inset, inset, side, side))
        buffer = QtCore.QBuffer()
        if not buffer.open(QtCore.QIODevice.OpenModeFlag.WriteOnly):
            raise OSError(buffer.errorString())
        writer = QtGui.QImageWriter(buffer, b"PNG")
        if not writer.write(image):
            raise OSError(writer.errorString())
        # ICO stores 256 as zero and points each directory record at a complete PNG.
        dimension = size % 256
        directory.extend(record.pack(dimension, dimension, 0, 0, 1, 32, buffer.size(), offset + len(images)))
        images.extend(buffer.data().data())
    return bytes(directory + images)


def _windows_icon() -> Path:
    """Keep a single stable icon path for installed and pinned launcher shortcuts."""
    target = ConfigStore.directory() / "pyomni-gui.ico"
    data = _launcher_ico()
    if target.is_file() and target.stat().st_size == len(data) and target.read_bytes() == data:
        return target
    Paths.create_output_directory(target.parent)
    with Paths.staging_directory(target.parent, "icon") as stage:
        pending = stage / target.name
        with open(pending, "xb", opener=Paths.output_opener) as output:
            output.write(data)
        pending.replace(target)
    return target


def windows_shortcut(programs: Path) -> Path:
    """Create or refresh our GUI shortcut in the user's Programs folder."""
    import pythoncom
    from win32com import storagecon
    from win32comext.propsys import propsys, pscon
    from win32comext.shell import shell

    Paths.create_output_directory(programs)
    target = programs / f"{NAME}.lnk"
    interface = pythoncom.CoCreateInstance(
        shell.CLSID_ShellLink, None, pythoncom.CLSCTX_INPROC_SERVER, shell.IID_IShellLink
    )
    link = cast("PyIShellLink", interface)
    file = cast("PyIPersistFile", interface.QueryInterface(pythoncom.IID_IPersistFile))
    if target.exists():
        # IPropertyStore refuses to update the AppUserModelID on a read-only link.
        file.Load(str(target), storagecon.STGM_READWRITE)
        if link.GetDescription() != NAME:
            raise FileExistsError(f"A different shortcut already exists at {target}.")
    link.SetPath(str(windows_python(True)))
    link.SetArguments(subprocess.list2cmdline([str(_ENTRY)]))
    link.SetWorkingDirectory(str(ROOT))
    link.SetDescription(NAME)
    link.SetIconLocation(str(_windows_icon()), 0)
    properties = cast("PyIPropertyStore", interface.QueryInterface(propsys.IID_IPropertyStore))
    app_id = propsys.PROPVARIANTType(windows_app_id(_ENTRY), pythoncom.VT_LPWSTR)
    properties.SetValue(pscon.PKEY_AppUserModel_ID, app_id)
    properties.Commit()
    with Paths.staging_directory(programs, "shortcut") as stage:
        staged = stage / target.name
        file.Save(str(staged), 0)
        staged.replace(target)
    return target


def mac_shortcut(applications: Path) -> Path:
    """Publish a Finder application bundle or refresh the executable in our existing bundle."""
    applications.mkdir(exist_ok=True, parents=True)
    target = applications / f"{NAME}.app"
    entry = Path("Contents/MacOS/launcher")
    with tempfile.TemporaryDirectory(dir=applications) as directory:
        bundle = Path(directory) / target.name
        script = bundle / entry
        script.parent.mkdir(parents=True)
        script.write_text("#!/bin/bash\nexec " + shlex.join([sys.executable, str(_ENTRY)])
                          + ' "$@"\n', encoding="utf-8", newline="\n")
        script.chmod(0o755)
        info = {"CFBundleName": NAME, "CFBundleIdentifier": BUNDLE_ID, "CFBundleExecutable": "launcher",
                "CFBundlePackageType": "APPL", "CFBundleVersion": "1"}
        (bundle / "Contents/Info.plist").write_bytes(plistlib.dumps(info))
        if target.exists():
            plist = target / "Contents/Info.plist"
            if not plist.is_file() or plistlib.loads(plist.read_bytes()).get("CFBundleIdentifier") != BUNDLE_ID:
                raise FileExistsError(f"A different application already exists at {target}.")
            script.replace(target / entry)
        else:
            bundle.rename(target)
    return target


def install_shortcut() -> Path:
    """Install the GUI for the current Windows user or invoking macOS user."""
    if os.name == "nt":
        from win32comext.shell import shell, shellcon
        return windows_shortcut(Path(shell.SHGetFolderPath(0, shellcon.CSIDL_PROGRAMS, 0, 0)))
    if sys.platform == "darwin":
        if os.geteuid() == 0:
            import pwd
            account = pwd.getpwuid(invoking_uid())
            command = desktop_command([sys.executable, "-m", "launcher.shortcuts"], uid=account.pw_uid)
            subprocess.run(command, cwd=ROOT, check=True)
            return Path(account.pw_dir) / "Applications" / f"{NAME}.app"
        return mac_shortcut(Path.home() / "Applications")
    raise OSError("Shortcut installation is available on Windows and macOS.")


if __name__ == "__main__":
    install_shortcut()

"""Build a single-file Swift helper off the GUI thread and exec it as the desktop user."""

import hashlib
import json
import os
from pathlib import Path
import platform
import plistlib
import signal
import subprocess
import sys
from typing import TYPE_CHECKING

from .config import APP_DIRECTORY_NAME, ConfigStore
from .macos_permissions import desktop_command
from .paths import Paths

if TYPE_CHECKING:
    from PySide6.QtCore import QProcess


def start_swift_helper(process: "QProcess", source: Path, *, identifier: str,
                       descriptions: dict[str, str], args: tuple[str, ...] = ()) -> None:
    """Start a worker with separate argument, input, output and diagnostic channels.

    Connect signals first. The bootstrap replaces itself with the native worker
    so the caller owns one process for the whole action, including compilation.
    """
    if sys.platform != "darwin":
        raise OSError("Swift helpers require macOS.")
    command = [sys.executable, "-m", "utils.macos_swift", str(source.resolve()), identifier,
               json.dumps(descriptions), *args]
    if os.geteuid() == 0:
        uid = os.environ.get("SUDO_UID", "")
        if not uid.isdecimal() or int(uid) <= 0:
            raise OSError("Launch the tool from the desktop account to use this feature.")
        command = desktop_command(command, uid=int(uid))
    process.setWorkingDirectory(str(Path(__file__).resolve().parents[1]))
    process.start(command[0], command[1:])


def _build(source: Path, identifier: str, descriptions: dict[str, str]) -> Path:
    """Publish a complete binary at a stable path, coalescing concurrent builds."""
    if sys.platform != "darwin" or os.geteuid() == 0:
        raise OSError("Build Swift helpers as the macOS desktop user.")
    from CoreFoundation import CFBundleCopyInfoDictionaryForURL  # pyright: ignore[reportAttributeAccessIssue]
    from Foundation import NSURL  # pyright: ignore[reportAttributeAccessIssue]
    from filelock import FileLock

    if not identifier or any(not part.replace("-", "").isalnum() for part in identifier.split(".")):
        raise ValueError("Expected a dotted Swift helper identifier.")
    if source.suffix != ".swift" or not source.stem.isidentifier():
        raise ValueError("Expected a single Swift source file.")
    cache = ConfigStore.user_home() / "Library/Caches" / APP_DIRECTORY_NAME / identifier
    Paths.create_output_directory(cache)
    target = cache / source.stem
    info = {**descriptions, "CFBundleIdentifier": identifier, "CFBundleName": source.stem}
    fingerprint = hashlib.sha256(source.read_bytes() + plistlib.dumps(info) + platform.machine().encode()).hexdigest()
    key = "PyOmniToolboxSourceVersion"
    with FileLock(str(cache / "build.lock"), timeout=120):
        if target.is_file() and not target.is_symlink() and os.access(target, os.X_OK):
            metadata = CFBundleCopyInfoDictionaryForURL(NSURL.fileURLWithPath_(str(target)))
            if metadata and metadata.get(key) == fingerprint:
                return target
        if subprocess.run(["/usr/bin/xcode-select", "-p"], capture_output=True).returncode:
            raise OSError("Install Xcode Command Line Tools to compile this helper.")
        with Paths.staging_directory(cache, "build") as stage:
            plist = stage / "Info.plist"
            plist.write_bytes(plistlib.dumps({**info, key: fingerprint}))
            binary = stage / target.name
            command = ["/usr/bin/xcrun", "swiftc", str(source), "-o", str(binary)]
            for option in ("-sectcreate", "__TEXT", "__info_plist", str(plist)):
                command.extend(("-Xlinker", option))
            subprocess.run(command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, check=True, timeout=120)
            binary.replace(target)
    return target


if __name__ == "__main__":
    # Let subprocess.run and the staging context clean up a cancelled build.
    # execv restores the default disposition for the successfully built worker.
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(1))
    try:
        path, bundle_id, usage, *arguments = sys.argv[1:]
        executable = _build(Path(path), bundle_id, json.loads(usage))
        os.execv(executable, [str(executable), *arguments])
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        sys.exit(f"Cannot run the Swift helper. Check Xcode Command Line Tools and the user cache. {exc}")

"""Independent tool processes and native desktop terminal selection."""

from __future__ import annotations

import os
from pathlib import Path
import shlex
import shutil
import socket
import subprocess
import sys
from dataclasses import dataclass
from enum import Enum, auto
from uuid import UUID

from utils import System, macos_permissions

ROOT = Path(__file__).resolve().parents[1]


class LaunchMode(Enum):
    """Privilege level requested for the child process."""

    INHERIT = auto()
    ELEVATED = auto()
    UNELEVATED = auto()


@dataclass(frozen=True, slots=True)
class ReloadRequest:
    """One launcher replacement and its one-time, loopback-only startup acknowledgement."""

    elevated: bool
    port: int
    token: UUID

    @classmethod
    def parse(cls, value: str) -> ReloadRequest:
        """Read the private argument passed to the replacement launcher."""
        level, port, token = value.split(":")
        if level not in ("elevated", "unelevated") or not 1024 <= int(port) <= 65535:
            raise ValueError("Invalid launcher reload request.")
        return cls(level == "elevated", int(port), UUID(hex=token))

    def start(self) -> None:
        """Start the GUI entry directly so it can report its own initialization errors."""
        mode = LaunchMode.ELEVATED if self.elevated else LaunchMode.UNELEVATED
        value = f"{mode.name.lower()}:{self.port}:{self.token.hex}"
        _launch_python([str(ROOT / "pyomni-gui.py"), "--_reload", value],
                       gui=True, mode=mode, elevated=System.is_elevated(), prefer_terminal=False)

    def reply(self, ready: bool) -> bytes:
        """Identify the result of this specific reload, ignoring stale replies."""
        return self.token.bytes + (b"ready" if ready else b"failed")

    def notify(self, ready: bool) -> None:
        """Tell the original launcher whether the replacement window opened."""
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender:
            sender.sendto(self.reply(ready), ("127.0.0.1", self.port))


def split_arguments(text: str) -> list[str]:
    """Parse an argument field using the native quoting convention, without a shell."""
    if os.name != "nt":
        return shlex.split(text)
    import ctypes
    from ctypes import wintypes

    argc = ctypes.c_int()
    parse = ctypes.windll.shell32.CommandLineToArgvW
    parse.argtypes = (wintypes.LPCWSTR, ctypes.POINTER(ctypes.c_int))
    parse.restype = ctypes.POINTER(wintypes.LPWSTR)
    result = parse("launcher " + text, ctypes.byref(argc))
    if not result:
        raise ctypes.WinError()
    try:
        return result[1:argc.value]
    finally:
        free = ctypes.windll.kernel32.LocalFree
        free.argtypes = (ctypes.c_void_p,)
        free.restype = ctypes.c_void_p
        free(result)


def windows_python(gui: bool) -> Path:
    """Select the console or windowed interpreter from the active runtime."""
    path = Path(sys.executable).with_name("pythonw.exe" if gui else "python.exe")
    if not path.is_file():
        raise FileNotFoundError(f"Python executable not found: {path}")
    return path


def _desktop_shell_execute(command: list[str]) -> None:
    """Ask the non-elevated desktop Explorer process to start a tool."""
    import win32api
    import win32con
    import win32process
    import win32security
    from pywintypes import com_error
    from win32com.client.dynamic import Dispatch

    # SWC_DESKTOP and SWFO_NEEDDISPATCH select the desktop even with all folders closed.
    desktop = Dispatch("Shell.Application").Windows().FindWindowSW(0, 0, 8, 0, 1)
    if desktop is None:
        raise OSError("No desktop Explorer session was found.")
    _, pid = win32process.GetWindowThreadProcessId(desktop.HWND)
    process = win32api.OpenProcess(win32con.PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
    try:
        token = win32security.OpenProcessToken(process, win32con.TOKEN_QUERY)
        try:
            if win32security.GetTokenInformation(token, win32security.TokenElevation):
                raise OSError("The desktop Explorer session is elevated.")
        finally:
            win32api.CloseHandle(token)
    finally:
        win32api.CloseHandle(process)
    shell = desktop.Document.Application
    # Explorer starts the child on our behalf. Let it pass on the user's focus
    # request, even when the child will in turn activate an existing instance.
    System.allow_set_foreground_window(pid)
    try:
        shell.ShellExecute(command[0], subprocess.list2cmdline(command[1:]), str(ROOT), "open", 1)
    except com_error as exc:
        # Use the same Windows Terminal fallback as a failed direct launch.
        raise OSError(str(exc)) from exc


def _start_windows(command: list[str], console: bool, via_explorer: bool) -> None:
    if via_explorer:
        _desktop_shell_execute(command)
    else:
        subprocess.Popen(command, cwd=ROOT, creationflags=subprocess.CREATE_NEW_CONSOLE if console else 0)


def invoking_uid() -> int:
    """Identify the original non-root desktop user for a launch from sudo."""
    uid = os.environ.get("SUDO_UID")
    if uid and uid.isdecimal() and int(uid) > 0:
        return int(uid)
    if sys.platform == "darwin":
        owner = os.stat("/dev/console").st_uid
        if owner > 0:
            return owner
    raise OSError("Cannot identify the original desktop user for an unelevated launch.")


def _terminal_command(command: list[str], elevated: bool) -> list[str]:
    """Select a Linux desktop terminal and its command-line convention."""
    for program, flag in (("xterm", "-e"), ("gnome-terminal", "--"), ("konsole", "-e"),
                          ("x-terminal-emulator", "-e"), ("xfce4-terminal", "-x")):
        executable = shutil.which(program)
        if executable:
            if elevated and program != "xterm":
                command = ["sudo", "--", *command]
            return [executable, flag, *command]
    raise FileNotFoundError("No supported desktop terminal was found.")


def _open_mac_terminal(command: list[str], *, desktop_uid: int | None) -> None:
    """Send the command to the desktop user's Terminal, even from a root launcher."""
    script = """on run argv
        tell application "Terminal"
            activate
            do script (item 1 of argv)
        end tell
    end run"""
    line = f"cd {shlex.quote(str(ROOT))} && exec {shlex.join(command)}"
    macos_permissions.run_automation("Terminal", script, line, cwd=ROOT, desktop_uid=desktop_uid)


def launch_tool(path: Path, args: list[str], *, gui: bool, mode: LaunchMode, prefer_terminal: bool,
                keep_terminal_after_exit: bool = False) -> None:
    """Launch an exact catalog entry in its own process under the chosen identity."""
    # The child applies project PATH settings even when started through Explorer or Terminal.
    command = [str(ROOT / "launcher" / "execute.py")]
    if keep_terminal_after_exit and not gui:
        command.append("--keep-terminal-after-exit")
    elevated = System.is_elevated()
    # Terminal always starts as the desktop user. Inherit root by requesting
    # sudo in the dispatcher, just like an explicit Run Elevated action.
    if sys.platform == "darwin" and not gui and elevated and mode is LaunchMode.INHERIT:
        mode = LaunchMode.ELEVATED
    if mode is LaunchMode.ELEVATED and (not gui or sys.platform == "linux"):
        command.append("--elevated")
    command.extend([str(path), *args])
    _launch_python(command, gui=gui, mode=mode, elevated=elevated, prefer_terminal=prefer_terminal)


def _launch_python(args: list[str], *, gui: bool, mode: LaunchMode, elevated: bool, prefer_terminal: bool) -> None:
    """Share interpreter selection and OS privilege changes between tools and the launcher."""
    python = str(windows_python(gui)) if os.name == "nt" else sys.executable
    elevate = mode is LaunchMode.ELEVATED and not elevated
    unelevated = mode is LaunchMode.UNELEVATED
    command = [python, *args]
    if os.name == "nt":
        if gui and elevate:
            from utils._windows_elevation import start_elevated_executable
            start_elevated_executable(python, subprocess.list2cmdline(command[1:]), str(ROOT))
            return
        # Keep the same launch identity if Windows Terminal needs a console fallback.
        via_explorer = elevated and unelevated
        wt = shutil.which("wt.exe") if prefer_terminal and not gui else None
        # Terminal parses semicolons as commands and reconstructs its child's command line.
        if wt and all(arg and ";" not in arg and '"' not in arg for arg in command):
            try:
                _start_windows([wt, "-w", "new", "new-tab", "-d", str(ROOT), *command], False, via_explorer)
                return
            except OSError:
                pass
        _start_windows(command, not gui, via_explorer)
        return

    if sys.platform == "darwin":
        if not gui:
            _open_mac_terminal(command, desktop_uid=invoking_uid() if elevated else None)
            return
        if elevate:
            macos_permissions.run_with_admin_dialog(command, cwd=ROOT, detach=True)
            return
        if elevated and unelevated:
            command = macos_permissions.desktop_command(command, uid=invoking_uid())
    elif not gui or elevate:
        command = _terminal_command(command, elevated and not unelevated)

    if elevated and unelevated and sys.platform != "darwin":
        import pwd
        account = pwd.getpwuid(invoking_uid())
        env = dict(os.environ, HOME=account.pw_dir, USER=account.pw_name, LOGNAME=account.pw_name)
        for key in ("SUDO_UID", "SUDO_GID", "SUDO_USER", "SUDO_COMMAND"):
            env.pop(key, None)
        subprocess.Popen(command, cwd=ROOT, start_new_session=True, env=env, user=account.pw_uid,
                         group=account.pw_gid, extra_groups=os.getgrouplist(account.pw_name, account.pw_gid))
    else:
        subprocess.Popen(command, cwd=ROOT, start_new_session=True)

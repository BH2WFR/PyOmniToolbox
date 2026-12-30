"""Verify permission dispatch without changing the user's privacy settings."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from PySide6.QtCore import QCoreApplication, QObject, Qt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from utils import macos_permissions as permissions
from utils.macos_permissions import MacAccess


class MacPermissionTests(unittest.TestCase):
    def test_elevated_worker_waits_for_result_and_quotes_each_argument(self) -> None:
        command = [sys.executable, "a file's name", "", "中文", "a;b"]
        account = SimpleNamespace(getuid=lambda: 501, getgid=lambda: 20)
        reply = subprocess.CompletedProcess([], 0, "done\n", "")
        with (patch.object(sys, "platform", "darwin"), patch.object(permissions, "os", account),
              patch.object(permissions.subprocess, "run", return_value=reply) as request):
            self.assertEqual(permissions.run_with_admin_dialog(command, cwd=ROOT), "done\n")
            request.assert_called_once()
            argv = request.call_args.args[0]
            self.assertEqual(request.call_args.kwargs["cwd"], ROOT)
            self.assertIn("quoted form of (contents of arg)", argv[2])
            self.assertNotIn("/dev/null", argv[2])
            self.assertEqual(argv[3:], [str(ROOT), "/bin/launchctl", "asuser", "501", "/usr/bin/env",
                                        "SUDO_UID=501", "SUDO_GID=20", *command])
            reply.returncode, reply.stderr = 1, "Worker failed"
            with self.assertRaisesRegex(OSError, "Worker failed"):
                permissions.run_with_admin_dialog(command)

    def test_invalid_commands_and_other_platforms_never_prompt(self) -> None:
        account = SimpleNamespace(getuid=lambda: 501, getgid=lambda: 20)
        with (patch.object(permissions.subprocess, "run") as run, patch.object(permissions, "os", account)):
            with patch.object(sys, "platform", "darwin"):
                for invalid in ([], ["relative"], "shell string"):
                    with self.assertRaises(ValueError):
                        permissions.run_with_admin_dialog(invalid)
            with patch.object(sys, "platform", "linux"):
                with self.assertRaises(OSError):
                    permissions.run_with_admin_dialog([sys.executable])
                with self.assertRaises(OSError):
                    permissions.run_automation("Terminal", "script")
            run.assert_not_called()

    def test_automation_forwards_finder_arguments_and_timeout(self) -> None:
        denied = subprocess.CompletedProcess([], 1, "", "denied (-1743)")
        with (patch.object(sys, "platform", "darwin"),
              patch.object(permissions.subprocess, "run", return_value=denied) as run,
              self.assertRaisesRegex(PermissionError, "Finder")):
            permissions.run_automation("Finder", "script", "/file's name", timeout=15)
        run.assert_called_once_with(["/usr/bin/osascript", "-e", "script", "/file's name"],
                                    cwd=None, capture_output=True, text=True, timeout=15)

    def test_read_only_checks_and_requests_use_distinct_native_calls(self) -> None:
        cg = Mock()
        with (patch.object(sys, "platform", "darwin"),
              patch.object(permissions, "_framework", return_value=cg)):
            for access in (MacAccess.INPUT_MONITORING, MacAccess.POST_EVENTS, MacAccess.SCREEN_RECORDING):
                preflight = getattr(cg, f"CGPreflight{access.value}Access")
                request = getattr(cg, f"CGRequest{access.value}Access")
                preflight.return_value = False
                self.assertFalse(permissions.has_access(access))
                preflight.assert_called_once()
                request.assert_not_called()
                request.return_value = False
                with self.assertRaisesRegex(PermissionError, access.pane):
                    permissions.require_access(access)
                request.assert_called_once()

    def test_microphone_completion_never_requests_again(self) -> None:
        status = Qt.PermissionStatus
        for initial, final in ((status.Granted, status.Granted), (status.Denied, status.Denied),
                               (status.Undetermined, status.Denied), (status.Undetermined, status.Granted),
                               (status.Undetermined, status.Undetermined)):
            with (self.subTest(initial=initial, final=final), patch.object(QCoreApplication, "instance") as instance,
                  patch.dict(sys.modules, Foundation=Mock())):
                app = instance.return_value
                app.checkPermission.side_effect = [initial, final]
                finished = Mock()
                permissions.request_microphone(QObject(), finished)
                if initial == status.Undetermined:
                    finished.assert_not_called()
                    app.requestPermission.call_args.args[2]()
                    app.requestPermission.assert_called_once()
                else:
                    app.requestPermission.assert_not_called()
                finished.assert_called_once()
                self.assertEqual(finished.call_args.args[0] is None, final == status.Granted)

    def test_automation_denial_names_the_target_and_other_errors_retain_details(self) -> None:
        for target in ("Terminal", "Finder"):
            with self.assertRaisesRegex(PermissionError, target):
                permissions.check_automation_result(subprocess.CompletedProcess([], 1, "", "denied (-1743)"), target)
        with self.assertRaisesRegex(OSError, "Window disappeared"):
            permissions.check_automation_result(subprocess.CompletedProcess([], 1, "", "Window disappeared"), "Finder")

    def test_only_undeclared_first_request_can_start_a_helper(self) -> None:
        foundation = Mock()
        foundation.NSBundle.mainBundle.return_value.objectForInfoDictionaryKey_.return_value = None
        status = Qt.PermissionStatus
        with (patch.object(sys, "platform", "darwin"), patch.dict(sys.modules, Foundation=foundation),
              patch.object(QCoreApplication, "instance") as instance):
            app = instance.return_value
            for state in (status.Granted, status.Denied, status.Undetermined):
                app.checkPermission.return_value = state
                done, worker = Mock(), Mock()
                permissions.request_microphone(QObject(), done, undeclared=worker)
                app.requestPermission.assert_not_called()
                if state == status.Undetermined:
                    worker.assert_called_once_with()
                    done.assert_not_called()
                else:
                    worker.assert_not_called()
                    self.assertEqual(done.call_args.args[0] is None, state == status.Granted)

    @unittest.skipUnless(sys.platform == "darwin" and shutil.which("swiftc"), "macOS Swift compiler")
    def test_native_helper_embeds_usage_and_reuses_current_binary(self) -> None:
        from utils.macos_swift import ConfigStore, _build

        with (tempfile.TemporaryDirectory() as directory,
              patch.object(ConfigStore, "user_home", return_value=Path(directory))):
            source = Path(directory) / "probe.swift"
            source.write_text('import Foundation\nprint(Bundle.main.object(forInfoDictionaryKey: '
                              '"NSMicrophoneUsageDescription") as! String)\n', encoding="utf-8")
            args = source, "org.pyomnitoolbox.Test"
            usage = {"NSMicrophoneUsageDescription": "Test microphone input."}
            target = _build(*args, usage)
            first = target.stat().st_ino
            self.assertEqual(subprocess.check_output([target], text=True).strip(), usage["NSMicrophoneUsageDescription"])
            self.assertEqual(_build(*args, usage).stat().st_ino, first)
            source.write_text('print("Updated")\n', encoding="utf-8")
            self.assertEqual(_build(*args, usage), target)
            self.assertEqual(subprocess.check_output([target], text=True).strip(), "Updated")
            self.assertFalse(list(Path(directory).rglob("*.app")))

    def test_elevated_helper_drops_privileges_before_build(self) -> None:
        from utils import macos_swift

        account = SimpleNamespace(geteuid=lambda: 0, environ={"SUDO_UID": "501"})
        process = Mock()
        with (patch.object(sys, "platform", "darwin"), patch.object(macos_swift, "os", account)):
            macos_swift.start_swift_helper(process, ROOT / "probe.swift", identifier="org.pyomnitoolbox.Test",
                                          descriptions={}, args=("two words", ""))
        program, arguments = process.start.call_args.args
        self.assertEqual(program, "/usr/bin/sudo")
        self.assertIn("#501", arguments)
        self.assertEqual(arguments[-2:], ["two words", ""])

"""Exercise native overlay startup without reading the clipboard or posting input."""

import os
from pathlib import Path
import subprocess
import sys
from textwrap import dedent
import unittest


ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(sys.platform == "darwin", "Cocoa activation and window roles")
class MacWindowTests(unittest.TestCase):
    def test_overlays_show_without_becoming_active(self) -> None:
        script = dedent("""
            import sys, tempfile
            from pathlib import Path
            from unittest.mock import patch
            import AppKit as A
            from PySide6.QtCore import QTimer, QMimeData
            from PySide6.QtWidgets import QApplication
            from utils import ConfigStore
            from utils.macos_windows import accessory_application

            sys.path[:0] = ["tools/input-and-text", "tools/others"]
            def check():
                app = A.NSApplication.sharedApplication()
                windows = [w for w in app.windows() if w.isVisible()]
                assert windows and not app.isActive() and not app.keyWindow()
                assert app.activationPolicy() == A.NSApplicationActivationPolicyAccessory
                panel = windows[0]
                assert panel.collectionBehavior() & A.NSWindowCollectionBehaviorTransient
                assert not (panel.collectionBehavior() & A.NSWindowCollectionBehaviorManaged)

            if sys.argv[1] == "keyboard":
                from screen_keyboard.mac_ui import create_panel
                from utils.macos_windows import order_window_front
                app = accessory_application()
                panel = create_panel()
                order_window_front(panel, activate=False)
                try:
                    check()
                finally:
                    panel.orderOut_(None)
                sys.exit(0)

            loop = QApplication.exec
            def run_loop():
                passed = []
                def verify():
                    try:
                        check()
                        passed.append(True)
                    finally:
                        QApplication.exit(0)
                QTimer.singleShot(300, verify)
                loop()
                assert passed
                return 0

            with patch.object(QApplication, "exec", staticmethod(run_loop)), tempfile.TemporaryDirectory() as directory:
                if sys.argv[1] == "mask":
                    from screen_mask.app import run
                    with patch.object(ConfigStore, "directory", return_value=Path(directory)):
                        sys.exit(run(hollow=True))
                from auto_typer.macos import run_macos
                with patch.object(QApplication, "clipboard") as clipboard:
                    mime = QMimeData()
                    mime.setText("example")
                    clipboard.return_value.mimeData.return_value = mime
                    sys.exit(run_macos())
        """)
        for tool in ("mask", "typer", "keyboard"):
            with self.subTest(tool=tool):
                subprocess.run([sys.executable, "-c", script, tool], check=True, cwd=ROOT, timeout=15,
                               env={**os.environ, "QT_QPA_PLATFORM": "cocoa"})

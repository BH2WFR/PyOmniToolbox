"""Desktop launcher regression tests with an isolated catalog and user settings."""

from contextlib import redirect_stdout
import io
import os
from pathlib import Path
import plistlib
import runpy
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
import unittest
from unittest.mock import Mock, call, patch
from uuid import uuid4

import yaml
from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtTest import QSignalSpy, QTest

from launcher import gui, process, shortcuts
from launcher.process import ROOT, LaunchMode, split_arguments
from utils import ConfigStore, macos_permissions
from utils.app_icons import icon_path, qt_app_icon, windows_app_id
from utils.qt_styles import button_stylesheet, set_window_theme_palette, theme_text_color
from utils.qt_widgets import configure_qt_application

if TYPE_CHECKING:
    from _win32typing import PyIPersistFile, PyIPropertyStore, PyIShellLink  # pyright: ignore[reportMissingModuleSource]


class DesktopTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        with patch.dict(os.environ, QT_QPA_PLATFORM="offscreen"):
            application = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
        assert isinstance(application, QtWidgets.QApplication)
        cls.app = application
        configure_qt_application(cls.app)

    def _isolated_project(self) -> Path:
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        shutil.copyfile(ROOT / "launcher-config.yaml", root / "launcher-config.yaml")
        (root / "tools").mkdir()
        self.enterContext(patch.dict(os.environ))
        self.enterContext(patch.object(gui, "ROOT", root))
        self.enterContext(patch.object(ConfigStore, "directory", return_value=root / "settings"))
        return root

    def _menu(self, view: gui.Launcher, point: QtCore.QPoint) -> dict[str, QtGui.QAction]:
        menu = view._context_menu(point)
        self.addCleanup(menu.deleteLater)
        return {action.text(): action for action in menu.actions() if not action.isSeparator()}

    def test_first_launch_copies_settings_before_building_window(self) -> None:
        root = self._isolated_project()
        previous = root / "PersonalScripts"
        previous.mkdir()
        data = b"# keep original\r\nadditional-paths: []\r\nprefer-windows-terminal: false\r\n"
        (previous / "launcher.yaml").write_bytes(data)
        with redirect_stdout(io.StringIO()) as output:
            view = gui.Launcher()
        self.addCleanup(view.window.close)
        self.assertTrue(view.window.windowTitle().startswith("PyOmniToolbox Launcher"))
        self.assertEqual(view.store.path.read_bytes(), data)
        self.assertFalse(view.store.load()["prefer-windows-terminal"])
        self.assertIn(str(previous), output.getvalue())
        self.assertIn(str(view.store.path.parent), output.getvalue())

    def test_generated_window_runs_without_the_designer_file(self) -> None:
        root = self._isolated_project()
        with patch.object(gui, "__file__", str(root / "gui.py")):
            view = gui.Launcher()
        self.addCleanup(view.window.close)
        self.assertIs(view.ui.toolTree, view.tree)
        self.assertIs(view.ui.tools, view.table)
        self.assertEqual(view.tree.columnCount(), 3)
        self.assertEqual(view.table.columnCount(), 4)
        self.assertIs(view.ui.argsLabel.buddy(), view.arguments)
        view.window.show()
        view.ui.exitButton.click()
        self.assertTrue(view.window.isHidden())

    def test_tree_search_context_and_refresh(self) -> None:
        root = self._isolated_project()
        for name in ("first/group/one.py", "first/group/two.py", "second/one.py"):
            script = root / "tools" / name
            script.parent.mkdir(parents=True, exist_ok=True)
            script.touch()
        view = gui.Launcher()
        self.addCleanup(view.window.close)
        view.window.show()
        self.app.processEvents()
        tree = view.tree
        self.assertTrue(tree.isVisible())
        self.assertFalse(view.table.isVisible())
        self.assertEqual(tree.topLevelItemCount(), 2)
        first, second = tree.topLevelItem(0), tree.topLevelItem(1)
        assert first is not None and second is not None
        group = first.child(0)
        assert group is not None
        self.assertTrue(first.isExpanded() and group.isExpanded() and second.isExpanded())
        self.assertEqual(group.text(0), "group")
        self.assertEqual(group.foreground(0).color(), theme_text_color("red", tree))
        self.assertTrue(group.font(0).bold())
        tree.setCurrentItem(group.child(0))
        target = second.child(0)
        assert target is not None
        menu = self._menu(view, tree.visualItemRect(target).center())
        expected = root / "tools/second/one.py"
        with patch.object(QtWidgets.QApplication, "clipboard") as clipboard:
            menu["Copy Path"].trigger()
            clipboard.return_value.setText.assert_called_once_with(str(expected))
        with patch.object(gui, "launch_tool") as launch:
            menu[view.run.text()].trigger()
            self.assertEqual(launch.call_args.args[0], expected)
            tree.itemDoubleClicked.emit(first, 0)
            launch.assert_called_once()
        menu["Collapse All"].trigger()
        self.assertFalse(first.isExpanded() or second.isExpanded() or view.run.isEnabled())
        folder_menu = self._menu(view, tree.visualItemRect(first).center())
        self.assertFalse(folder_menu[view.run.text()].isEnabled())
        with patch.object(QtWidgets.QApplication, "clipboard") as clipboard:
            folder_menu["Copy Path"].trigger()
            clipboard.return_value.setText.assert_called_once_with(str(root / "tools/first"))
        folder_menu["Expand"].trigger()
        self.assertTrue(first.isExpanded())
        folder_menu["Expand All"].trigger()
        self.assertTrue(group.isExpanded() and second.isExpanded())
        tree.setCurrentItem(group.child(0))
        group.setExpanded(False)
        self.assertIsNone(view.selected())
        self.assertFalse(view.run.isEnabled())

        view.search_text.setText("one")
        view.search_button.click()
        self.app.processEvents()
        self.assertTrue(view.table.isVisible())
        self.assertFalse(tree.isVisible())
        self.assertEqual([i for i in range(3) if not view.table.isRowHidden(i)], [0, 2])
        flat = self._menu(view, view.table.visualItemRect(view._cell(0, 1)).center())
        self.assertNotIn("Expand All", flat)
        self.assertIn("Refresh", flat)
        self.assertIn("Copy Path", flat)
        with patch.object(gui, "launch_tool") as launch:
            flat[view.run.text()].trigger()
            self.assertEqual(launch.call_args.args[0], root / "tools/first/group/one.py")
        blank = self._menu(view, QtCore.QPoint(-1, -1))
        self.assertFalse(blank[view.run.text()].isEnabled() or blank["Copy Path"].isEnabled())
        view.search_text.clear()
        self.assertTrue(tree.isVisible())
        self.assertFalse(group.isExpanded())
        (root / "tools/first/group/new.py").touch()
        menu["Refresh"].trigger()
        self.assertEqual(group.childCount(), 3)
        self.assertFalse(group.isExpanded())
        self.assertIs(second.child(0), target)
        self.assertIsNone(view.selected())

    def test_privilege_actions_and_disabled_tools(self) -> None:
        self._isolated_project()
        tools = [gui.Tool("group/ordinary.py", True, False, ""),
                 gui.Tool("group/admin.py", False, True, ""),
                 gui.Tool("group/disabled.py", False, False, "Unavailable")]
        for elevated in (False, True):
            with (self.subTest(elevated=elevated), patch.object(gui.System, "is_elevated", return_value=elevated),
                  patch.object(gui, "discover_tools", return_value=tools), patch.object(gui, "launch_tool") as launch):
                view = gui.Launcher()
                self.addCleanup(view.window.close)
                view.window.show()
                self.app.processEvents()
                primary, alternate = ("Run Elevated", "Run Unelevated") if elevated else ("Run", "Run Elevated")
                self.assertEqual((view.run.text(), view.alternate.text()), (primary, alternate))
                width = view.run.width()
                self.assertGreaterEqual(width, 100)
                self.assertEqual(view.alternate.width(), width)
                marker = "[ELEVATED]" if os.name == "nt" else "[SUDO]"
                title = "PyOmniToolbox Launcher"
                self.assertEqual(view.window.windowTitle(), f"{title} {marker}" if elevated else title)
                folder = view.tree.topLevelItem(0)
                assert folder is not None
                ordinary, admin, disabled = (folder.child(i) for i in range(3))
                assert ordinary is not None and admin is not None and disabled is not None
                menu = self._menu(view, view.tree.visualItemRect(ordinary).center())
                self.assertTrue(menu[alternate].isEnabled())
                elevated_button = view.run if elevated else view.alternate
                blue = button_stylesheet("blue", view.window)
                orange = button_stylesheet("orange", view.window, tone="light")
                self.assertEqual(view.run.styleSheet(), blue)
                self.assertEqual(view.alternate.styleSheet(), orange)
                self.assertTrue(view.run.isVisible() and view.alternate.isVisible())
                self.app.processEvents()
                self.assertLess(view.alternate.geometry().right(), view.run.x())
                self.assertEqual((view.run.width(), view.alternate.width()), (width, width))
                right_edge = view.run.geometry().right()
                menu[alternate].trigger()
                self.assertEqual(launch.call_args.kwargs["mode"],
                                 LaunchMode.UNELEVATED if elevated else LaunchMode.ELEVATED)
                view.tree.itemDoubleClicked.emit(ordinary, 0)
                self.assertEqual(launch.call_args.kwargs["mode"], LaunchMode.INHERIT)
                launch.reset_mock()
                self.assertEqual(ordinary.text(1), "[GUI]")
                self.assertEqual(admin.text(2), "[SUDO]")
                menu = self._menu(view, view.tree.visualItemRect(admin).center())
                self.assertEqual(menu[primary].isEnabled(), elevated)
                self.assertEqual(view.run.isVisible(), elevated)
                self.assertEqual(view.run.isEnabled(), elevated)
                self.assertEqual(view.alternate.isVisible(), not elevated)
                self.assertEqual(menu[alternate].isEnabled(), not elevated)
                self.assertEqual(view.alternate.isEnabled(), not elevated)
                self.assertEqual(elevated_button.styleSheet(), blue)
                self.app.processEvents()
                self.assertEqual(elevated_button.geometry().right(), right_edge)
                self.assertEqual(elevated_button.width(), width)
                if not elevated:
                    view.run.click()
                    launch.assert_not_called()
                elevated_button.click()
                self.assertEqual(launch.call_args.kwargs["mode"],
                                 LaunchMode.INHERIT if elevated else LaunchMode.ELEVATED)
                launch.reset_mock()
                if elevated:
                    view.start(True)
                    view.alternate.click()
                    launch.assert_not_called()
                menu = self._menu(view, view.tree.visualItemRect(disabled).center())
                self.assertTrue(menu["Copy Path"].isEnabled())
                self.assertTrue(view.run.isVisible() and view.alternate.isVisible())
                self.assertEqual(elevated_button.styleSheet(), "")
                self.assertFalse(menu[primary].isEnabled() or menu[alternate].isEnabled())
                view.tree.itemDoubleClicked.emit(disabled, 0)
                launch.assert_not_called()
                view.category_bar.buttons[1].click()
                self.app.processEvents()
                self.assertTrue(view.table.isVisible())
                self.assertFalse(view.tree.isVisible())
                menu = self._menu(view, view.table.visualItemRect(view._cell(1, 2)).center())
                self.assertEqual(view.run.isVisible(), elevated)
                self.assertEqual(view.alternate.isVisible(), not elevated)
                self.assertEqual(elevated_button.styleSheet(), blue)
                self.assertEqual(menu[alternate].isEnabled(), not elevated)
                self.assertEqual(menu[primary].isEnabled(), elevated)
                self.assertNotIn("Collapse All", menu)
                menu[elevated_button.text()].trigger()
                self.assertEqual(launch.call_args.args[0].name, "admin.py")
                view.table.selectRow(0)
                self.assertTrue(view.run.isVisible() and view.run.isEnabled())
                self.assertTrue(view.alternate.isVisible() and view.alternate.isEnabled())
                self.app.processEvents()
                self.assertLess(view.alternate.geometry().right(), view.run.x())
                self.assertEqual(view.run.geometry().right(), right_edge)
                self.assertEqual((view.run.width(), view.alternate.width()), (width, width))
                self.assertEqual(view.run.styleSheet(), blue)
                self.assertEqual(view.alternate.styleSheet(), orange)
                view.window.close()

    def test_enter_uses_the_default_action_only_in_the_active_view(self) -> None:
        root = self._isolated_project()
        tools = [gui.Tool("group/ordinary.py", True, False, ""),
                 gui.Tool("group/admin.py", False, True, "")]
        with (patch.object(gui, "discover_tools", return_value=tools),
              patch.object(gui.System, "is_elevated", return_value=False),
              patch.object(gui, "launch_tool") as launch):
            view = gui.Launcher()
            self.addCleanup(view.window.close)
            view.window.show()
            view.tree.setFocus()
            self.app.processEvents()
            key, mod = QtCore.Qt.Key, QtCore.Qt.KeyboardModifier
            folder = view.tree.topLevelItem(0)
            assert folder is not None
            admin = folder.child(1)
            assert admin is not None
            view.tree.setCurrentItem(folder)
            QTest.keyClick(view.tree, key.Key_Return)
            launch.assert_not_called()
            view.tree.setCurrentItem(admin)
            view.arguments.setText('--path "a b"')
            QTest.keyClick(view.tree, key.Key_Return)
            launch.assert_called_once_with(root / "tools/group/admin.py", ["--path", "a b"],
                                           gui=False, mode=LaunchMode.ELEVATED, prefer_terminal=True,
                                           keep_terminal_after_exit=False)
            launch.reset_mock()
            view.tree.itemDoubleClicked.emit(admin, 0)
            self.assertEqual(launch.call_args.kwargs["mode"], LaunchMode.ELEVATED)
            view.category_bar.buttons[1].click()
            view.table.setFocus()
            view.table.selectRow(0)
            self.app.processEvents()
            for code, modifier in ((key.Key_Return, mod.NoModifier), (key.Key_Enter, mod.KeypadModifier)):
                launch.reset_mock()
                QTest.keyClick(view.table, code, modifier)
                launch.assert_called_once()
                self.assertEqual(launch.call_args.args[0], root / "tools/group/ordinary.py")
                self.assertEqual(launch.call_args.kwargs["mode"], LaunchMode.INHERIT)
            launch.reset_mock()
            QTest.keyClick(view.table, key.Key_Return, mod.ControlModifier)
            view.arguments.setFocus()
            QTest.keyClick(view.arguments, key.Key_Return)
            view.search_text.setFocus()
            view.search_text.setText("ordinary")
            QTest.keyClick(view.search_text, key.Key_Return)
            self.assertEqual(view.search_query, "ordinary")
            launch.assert_not_called()
            view.table.setFocus()
            QTest.keyClick(view.table, key.Key_Enter)
            launch.assert_called_once()

    def test_same_privilege_launch_restores_minimized_owner(self) -> None:
        root = self._isolated_project()
        main = runpy.run_path(str(ROOT / "pyomni-gui.py"))["main"]
        # A second event loop would be a duplicate window. Use a distinctive status for that case.
        script = """
import runpy, sys
from pathlib import Path
from unittest.mock import patch
from PySide6 import QtWidgets
from utils import ConfigStore, System
settings = Path(sys.argv.pop())
with (patch.object(ConfigStore, 'directory', return_value=settings),
      patch.object(System, 'is_elevated', return_value=False),
      patch.object(QtWidgets.QMessageBox, 'critical'),
      patch.object(QtWidgets.QApplication, 'exec', return_value=42)):
    runpy.run_path('pyomni-gui.py', run_name='__main__')
"""
        app = self.app
        child = QtCore.QProcess()
        environment = QtCore.QProcessEnvironment.systemEnvironment()
        environment.insert("QT_QPA_PLATFORM", "offscreen")
        child.setProcessEnvironment(environment)
        child.setWorkingDirectory(str(ROOT))

        def launch_again() -> int:
            window = next(w for w in app.topLevelWidgets() if w.isVisible() and w.objectName() == "LauncherWindow")
            self.addCleanup(window.close)
            window.showMinimized()
            finished = QSignalSpy(child.finished)
            child.start(sys.executable, ["-c", script, str(root / "settings")])
            if not finished.wait(10000):
                child.kill()
                child.waitForFinished()
                return 2
            return child.exitCode() if window.isVisible() and not window.isMinimized() else 3

        with (patch.object(sys, "argv", ["pyomni-gui.py"]),
              patch.object(gui.System, "is_elevated", return_value=False),
              patch.object(QtWidgets.QApplication, "exec", side_effect=launch_again),
              patch.object(QtWidgets.QMessageBox, "critical") as dialog):
            self.assertEqual(main(), 0, child.readAllStandardError().data())
            dialog.assert_not_called()

    def test_reload_switches_privileges_only_after_matching_confirmation(self) -> None:
        self._isolated_project()
        for elevated in (False, True):
            with (self.subTest(elevated=elevated), patch.object(gui.System, "is_elevated", return_value=elevated),
                  patch.object(process, "_launch_python") as start):
                view = gui.Launcher()
                self.addCleanup(view.window.close)
                view.window.show()
                view.arguments.setText("--script-only")
                action = view.reload_action
                self.assertEqual(action.text(), "Reload Unelevated" if elevated else "Reload Elevated")
                action.trigger()
                self.assertTrue(view.window.isVisible())
                self.assertFalse(action.isEnabled())
                view.reload()
                start.assert_called_once()
                command = start.call_args.args[0]
                self.assertEqual(command[:-1], [str(ROOT / "pyomni-gui.py"), "--_reload"])
                request = process.ReloadRequest.parse(command[-1])
                self.assertEqual(request.elevated, not elevated)
                self.assertEqual(start.call_args.kwargs["mode"],
                                 LaunchMode.UNELEVATED if elevated else LaunchMode.ELEVATED)
                self.assertTrue(start.call_args.kwargs["gui"])
                enabled = QSignalSpy(action.enabledChanged)
                process.ReloadRequest(request.elevated, request.port, uuid4()).notify(True)
                request.notify(False)
                self.assertTrue(enabled.wait(1000))
                self.assertTrue(action.isEnabled())
                self.assertTrue(view.window.isVisible())
                self.assertEqual(view.arguments.text(), "--script-only")
                action.trigger()
                replacement = process.ReloadRequest.parse(start.call_args.args[0][-1])
                self.assertNotEqual(request.token, replacement.token)
                replacement.notify(True)
                self.assertTrue(enabled.wait(1000))
                self.assertTrue(view.window.isHidden())

    def test_reload_cancellation_and_timeout_allow_retry(self) -> None:
        self._isolated_project()
        view = gui.Launcher()
        self.addCleanup(view.window.close)
        view.window.show()
        with (patch.object(process.ReloadRequest, "start", side_effect=OSError("cancelled")) as start,
              patch.object(QtWidgets.QMessageBox, "warning") as warning):
            view.reload_action.trigger()
            self.assertTrue(view.window.isVisible())
            self.assertTrue(view.reload_action.isEnabled())
            self.assertIn("cancelled", warning.call_args.args[2])
            start.side_effect = None
            view.reload_action.trigger()
            view._reload_timer.timeout.emit()
            self.assertTrue(view.window.isVisible())
            self.assertTrue(view.reload_action.isEnabled())
            self.assertEqual(warning.call_count, 2)

    def test_replacement_checks_privileges_before_confirming_startup(self) -> None:
        self._isolated_project()
        main = runpy.run_path(str(ROOT / "pyomni-gui.py"))["main"]
        for target, elevated in ((True, False), (True, True), (False, True), (False, False)):
            level = "elevated" if target else "unelevated"
            argv = ["pyomni-gui.py", "--_reload", f"{level}:51800:{uuid4().hex}"]
            with (self.subTest(target=target, elevated=elevated), patch.object(sys, "argv", argv),
                  patch.object(gui.System, "is_elevated", return_value=elevated),
                  patch.object(gui.System, "restart_elevated") as elevate,
                  patch("utils.qt_widgets.show_foreground_tool") as foreground,
                  patch.object(gui, "Launcher") as constructor, patch.object(process.ReloadRequest, "notify") as notify,
                  patch.object(QtWidgets.QMessageBox, "critical") as dialog,
                  patch.object(QtWidgets.QApplication, "exec", return_value=0) as event_loop):
                ready = target == elevated
                self.assertEqual(main(), 0 if ready else 1)
                self.assertEqual(elevate.called, target and sys.platform == "linux")
                if ready:
                    foreground.assert_called_once_with(constructor.return_value.window)
                else:
                    foreground.assert_not_called()
                self.assertEqual(event_loop.called, ready)
                self.assertEqual(dialog.called, not ready)
                notify.assert_called_once_with(ready)

    def test_refresh_reloads_config_directories_and_search(self) -> None:
        root = self._isolated_project()
        config = root / "launcher-config.yaml"
        for name in ("network/old.py", "network/other.py", "private/stays.py"):
            script = root / "tools" / name
            script.parent.mkdir(exist_ok=True)
            script.touch()
        initial_path = os.environ["PATH"]
        (root / "deps/tools").mkdir(parents=True)
        view = gui.Launcher()
        self.addCleanup(view.window.close)
        view.window.show()
        self.app.processEvents()
        refresh = view.ui.refresh
        view.category_bar.buttons[1].click()
        view.search_text.setText("old")
        view.search_button.click()
        view.table.selectRow(0)
        self.assertTrue(view.run.isEnabled())
        self.assertTrue(view.table.isRowHidden(1))
        view.arguments.setText("--help")

        # Replace a category and change a surviving tool's launch attributes.
        settings = yaml.safe_load(config.read_text(encoding="utf-8"))
        settings["ignore-list"]["all-platforms"] = ["network/"]
        settings["script-name-highlight-pattern"] = {"FLYellow": ["stays"]}
        settings["extra-env-paths"] = {"all-platforms": []}
        private = root / "tools/private/launcher-config-private.yaml"
        private.write_text(yaml.safe_dump({
            "gui-tools-list": ["private/stays.py"],
            "elevation-needed-list": ["private/stays.py"],
            "category-aliases": {"private/stays.py": ["New"]},
            "extra-env-paths": {"all-platforms": ["tools/new"]},
        }), encoding="utf-8")
        (root / "tools/new").mkdir()
        (root / "tools/new/added.py").touch()
        config.write_text(yaml.safe_dump(settings), encoding="utf-8")
        refresh.trigger()
        self.app.processEvents()
        self.assertEqual([b.text() for b in view.category_bar.buttons], ["All", "New", "Private"])
        self.assertTrue(view.category_bar.buttons[0].isChecked())
        self.assertEqual(view.table.parentWidget(), view.tabs.widget(0))
        self.assertEqual(view.search_text.text(), "")
        self.assertEqual(view.search_query, "")
        self.assertIsNone(view.filename_delegate.search_pattern)
        self.assertEqual([p.pattern for p in view.filename_delegate.patterns], ["stays"])
        self.assertEqual(view.arguments.text(), "--help")
        self.assertFalse(view.run.isEnabled())
        self.assertFalse(view.alternate.isEnabled())
        self.assertEqual(view.table.rowCount(), 2)
        self.assertEqual([view._cell(i, 1).text() for i in range(2)], ["added.py", "stays.py"])
        self.assertEqual([view._cell(1, i).text() for i in (2, 3)], ["[GUI]", "[SUDO]"])
        self.assertFalse(any(view.table.isRowHidden(i) for i in range(2)))
        view.category_bar.buttons[1].click()
        self.assertFalse(view.table.isRowHidden(1))

        # An unchanged refresh clears draft text and selection without replacing cells.
        cell = view.table.item(1, 1)
        view.table.selectRow(1)
        view.search_text.setText("draft")
        refresh.trigger()
        self.assertIs(view.table.item(1, 1), cell)
        self.assertIsNone(view.selected())
        self.assertFalse(view.search_text.text())
        self.assertEqual(os.environ["PATH"], os.pathsep.join((str(root / "tools/new"), initial_path)))
        view.category_bar.buttons[2].click()
        (root / "tools/private/stays.py").unlink()
        private.unlink()
        (root / "tools/new/added.py").unlink()
        refresh.trigger()
        self.app.processEvents()
        self.assertEqual(view.tabs.count(), 1)
        self.assertEqual(len(view.category_bar.buttons), 1)
        self.assertEqual(view.table.rowCount(), 0)
        (root / "tools/new/again.py").touch()
        refresh.trigger()
        self.app.processEvents()
        view.category_bar.buttons[1].click()
        view.table.selectRow(0)
        selected = view.selected()
        assert selected is not None
        self.assertEqual(selected[0], root / "tools/new/again.py")

    def test_refresh_reports_parse_error_before_exiting(self) -> None:
        root = self._isolated_project()
        view = gui.Launcher()
        self.addCleanup(view.window.close)
        view.window.show()
        (root / "launcher-config.yaml").write_text("launcher: [", encoding="utf-8")
        events: list[tuple[str, bool]] = []
        with (patch.object(QtWidgets.QMessageBox, "critical",
                           side_effect=lambda *_: events.append(("dialog", view.window.isVisible()))) as dialog,
              patch.object(QtWidgets.QApplication, "exit",
                           side_effect=lambda _: events.append(("exit", view.window.isVisible()))) as exit_app):
            view.ui.refresh.trigger()
        dialog.assert_called_once()
        self.assertIn("launcher-config.yaml", dialog.call_args.args[2])
        self.assertIn("line 1", dialog.call_args.args[2])
        exit_app.assert_called_once_with(1)
        self.assertEqual(events, [("dialog", True), ("exit", False)])

    def test_refresh_reports_unreadable_script_directory(self) -> None:
        root = self._isolated_project()
        view = gui.Launcher()
        self.addCleanup(view.window.close)
        denied = PermissionError(13, "Permission denied", str(root / "tools"))
        with (patch.object(os, "scandir", side_effect=denied),
              patch.object(QtWidgets.QMessageBox, "critical") as dialog,
              patch.object(QtWidgets.QApplication, "exit") as exit_app):
            view.refresh()
        dialog.assert_called_once()
        self.assertIn(str(denied), dialog.call_args.args[2])
        exit_app.assert_called_once_with(1)

    def test_startup_reports_yaml_validation_and_loading_errors(self) -> None:
        root = self._isolated_project()
        main = runpy.run_path(str(ROOT / "pyomni-gui.py"))["main"]
        config = root / "launcher-config.yaml"
        original = config.read_text(encoding="utf-8")
        (root / "tools").rmdir()
        for content, reason in (("launcher: [", "line 1"), ("launcher: []", "'launcher' must be a mapping"),
                                (original, "Script directory not found")):
            with (self.subTest(reason=reason), patch.object(sys, "argv", ["pyomni-gui.py"]),
                  patch.object(QtWidgets.QMessageBox, "critical") as dialog,
                  patch.object(QtWidgets.QApplication, "exec") as event_loop):
                config.write_text(content, encoding="utf-8")
                self.assertEqual(main(), 1)
                event_loop.assert_not_called()
                dialog.assert_called_once()
                message = dialog.call_args.args[2]
                self.assertIn(reason, message)
                self.assertIn("launcher-config.yaml" if content != original else str(root / "tools"), message)

    def test_startup_reports_qt_setup_failure(self) -> None:
        self._isolated_project()
        main = runpy.run_path(str(ROOT / "pyomni-gui.py"))["main"]
        with (patch.object(sys, "argv", ["pyomni-gui.py"]),
              patch("utils.qt_widgets.configure_qt_application", side_effect=RuntimeError("Qt setup failed")),
              patch.object(QtWidgets.QMessageBox, "critical") as dialog,
              patch.object(QtWidgets.QApplication, "exec") as event_loop):
            self.assertEqual(main(), 1)
        event_loop.assert_not_called()
        dialog.assert_called_once()
        self.assertIn("Qt setup failed", dialog.call_args.args[2])

    def test_selection_arguments_and_preference(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            shutil.copyfile(ROOT / "launcher-config.yaml", root / "launcher-config.yaml")
            settings = root / "settings"
            settings.mkdir()
            (settings / "launcher-config.patch.yaml").write_text(
                "keep-terminal-after-exit: [windows/example.py]", encoding="utf-8",
            )
            for rel in ("macos/example.py", "windows/example.py", "windows/locale_launcher/private.py"):
                p = root / "tools" / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.touch()
            with (patch.object(gui, "ROOT", root),
                  patch.object(ConfigStore, "directory", return_value=settings),
                  patch.object(gui.System, "is_elevated", return_value=True),
                  patch("launcher.catalog._platform_key", return_value="windows")):
                view = gui.Launcher()
                self.addCleanup(view.window.close)
                toolbar = view.ui.launcherToolbar
                self.assertEqual(view.window.toolBarArea(toolbar), QtCore.Qt.ToolBarArea.TopToolBarArea)
                controls = [toolbar.widgetForAction(action) for action in toolbar.actions()]
                self.assertEqual(controls[-2:], [view.search_text, view.search_button])
                view.window.show()
                self.app.processEvents()
                def check_search_widths() -> None:
                    self.app.processEvents()
                    self.assertEqual(view.search_text.width(), 315)
                    button = view.search_button
                    option = QtWidgets.QStyleOptionButton()
                    button.initStyleOption(option)
                    content = button.style().subElementRect(QtWidgets.QStyle.SubElement.SE_PushButtonContents,
                                                            option, button)
                    self.assertGreaterEqual(content.width(), button.fontMetrics().horizontalAdvance(button.text()))

                view.arguments.setFocus()
                check_search_widths()
                view.search_text.setFocus()
                QTest.keyClicks(view.search_text, "example")
                check_search_widths()
                view.arguments.setFocus()
                check_search_widths()
                view.search_text.clear()
                check_search_widths()
                right_margin = toolbar.width() - view.search_button.geometry().right()
                search_x = view.search_text.x()
                self.assertGreater(controls[-3].width(), 0)
                self.assertLess(right_margin, view.search_button.width())
                view.window.resize(view.window.width() + 200, view.window.height())
                check_search_widths()
                self.assertEqual(view.search_text.x(), search_x + 200)
                self.assertEqual(toolbar.width() - view.search_button.geometry().right(), right_margin)
                menu_button = controls[0]
                assert isinstance(menu_button, QtWidgets.QToolButton)
                menu = menu_button.menu()
                assert menu is not None
                refresh, reload_action, *platform_actions = menu.actions()
                self.assertEqual(refresh.text(), "Refresh")
                self.assertIs(reload_action, view.reload_action)
                self.assertEqual(reload_action.text(), "Reload Unelevated")
                if os.name == "nt" or sys.platform == "darwin":
                    install, terminal = platform_actions
                    self.assertIs(terminal, view.terminal)
                    self.assertEqual(terminal.isVisible(), os.name == "nt")
                    with patch.object(gui, "install_shortcut", return_value=root) as shortcut, \
                            patch.object(QtWidgets.QMessageBox, "information"):
                        install.trigger()
                        shortcut.assert_called_once_with()
                else:
                    self.assertEqual(platform_actions, [])
                self.assertEqual(view.table.rowCount(), 2)
                view.category_bar.buttons[1].click()
                self.assertFalse(view.table.item(0, 0).flags() & QtCore.Qt.ItemFlag.ItemIsEnabled)
                self.assertFalse(view.run.isEnabled())
                view.table.selectRow(1)
                self.assertTrue(view.run.isEnabled())
                self.assertFalse(view.arguments.text())
                view.terminal.setChecked(False)
                self.assertIs(view.store.load()["prefer-windows-terminal"], False)
                view.arguments.setText('--dir "space here" ""')
                with patch.object(gui, "launch_tool") as launch:
                    view.alternate.click()
                    launch.assert_called_once_with(root / "tools/windows/example.py", ["--dir", "space here", ""],
                                                   gui=False, mode=LaunchMode.UNELEVATED, prefer_terminal=False,
                                                   keep_terminal_after_exit=True)
                    self.assertFalse(view.arguments.text())
                    view.arguments.setText("--help")
                    view.table.itemDoubleClicked.emit(view.table.item(1, 1))
                    self.assertEqual(launch.call_args.kwargs["mode"], LaunchMode.INHERIT)
                    self.assertFalse(view.arguments.text())
                    view.arguments.setText("retry")
                    launch.side_effect = OSError("launch failed")
                    with patch.object(QtWidgets.QMessageBox, "warning") as warning:
                        view.run.click()
                        warning.assert_called_once()
                    self.assertEqual(view.arguments.text(), "retry")
                reopened = gui.Launcher()
                self.addCleanup(reopened.window.close)
                self.assertFalse(reopened.terminal.isChecked())
                self.assertFalse(reopened.arguments.text())

    def test_column_styles_follow_theme_and_skip_disabled_rows(self) -> None:
        tools = [gui.Tool("first/active.py", True, True, ""), gui.Tool("disabled/inactive.py", True, True, "Unavailable")]
        tools.extend(gui.Tool(f"category-{i}/active.py", False, False, "") for i in range(len(gui.CATEGORY_COLORS)))
        tools.append(gui.Tool("first/another.py", False, False, ""))
        with (tempfile.TemporaryDirectory() as temp,
              patch.object(ConfigStore, "directory", return_value=Path(temp)),
              patch.object(gui, "discover_tools", return_value=tools),
              patch.object(gui, "_resolve_additional_directories", return_value=[])):
            view = gui.Launcher()
            self.addCleanup(view.window.close)
            view.search_text.setText(".py")
            view.apply_search()
            view.table.selectRow(len(tools) - 1)
            for background in ("white", "#202020", "white"):
                palette = QtGui.QPalette(view.window.palette())
                palette.setColor(QtGui.QPalette.ColorRole.Window, QtGui.QColor(background))
                set_window_theme_palette(view.window, palette)
                self.app.processEvents()
                self.assertEqual(view.search_button.styleSheet(), button_stylesheet("yellow", view.window, tone="light"))
                self.assertEqual(view.run.styleSheet(), button_stylesheet("blue", view.window))
                self.assertEqual(view.alternate.styleSheet(), button_stylesheet("orange", view.window, tone="light"))
                red = theme_text_color("red", view.tree)
                for index in range(view.tree.topLevelItemCount()):
                    folder = view.tree.topLevelItem(index)
                    assert folder is not None
                    self.assertEqual(folder.foreground(0).color(), red)
                    self.assertTrue(folder.font(0).bold())
                first = view.tree.topLevelItem(0)
                assert first is not None
                leaf = first.child(0)
                assert leaf is not None
                self.assertIsNone(leaf.data(0, QtCore.Qt.ItemDataRole.ForegroundRole))
                self.assertIsNone(view.table.item(0, 1).data(QtCore.Qt.ItemDataRole.ForegroundRole))
                self.assertEqual(leaf.foreground(1).color(), theme_text_color("green", view.tree))
                self.assertEqual(leaf.foreground(2).color(), red)
                for column, color in ((0, "cyan"), (2, "green"), (3, "red")):
                    self.assertEqual(view.table.item(0, column).foreground().color(), theme_text_color(color, view.table))
                colors = [theme_text_color(color, view.table) for color in gui.CATEGORY_COLORS]
                active_rows = [0, *range(2, len(tools) - 1)]
                self.assertEqual([view.table.item(row, 0).foreground().color() for row in active_rows],
                                 [*colors, colors[0]])
                self.assertEqual(view.table.item(len(tools) - 1, 0).foreground().color(), colors[0])
                for column in range(4):
                    self.assertIsNone(view.table.item(1, column).data(QtCore.Qt.ItemDataRole.ForegroundRole))
                for column in range(3):
                    self.assertTrue(leaf.font(column).bold())
                    self.assertTrue(view.table.item(0, column + 1).font().bold())

    def test_public_gui_entries_have_scalable_transparent_artwork(self) -> None:
        config = yaml.safe_load((ROOT / "launcher-config.yaml").read_text(encoding="utf-8"))
        entries = [ROOT / "pyomni-gui.py"]
        for relative in config["gui-tools-list"]:
            tool = ROOT / "tools" / relative
            entries.append(tool if tool.is_file() else ROOT / "test" / relative)

        ids = {windows_app_id(entry).lower() for entry in entries}
        self.assertEqual(len(ids), len(entries))
        self.addCleanup(self.app.setWindowIcon, self.app.windowIcon())
        images: set[bytes] = set()
        for entry in entries:
            with self.subTest(entry=entry.name), patch.object(sys, "argv", [str(entry)]):
                self.assertTrue(entry.is_file())
                path = icon_path()
                self.assertIsNotNone(path)
                icon = qt_app_icon(entry)
                assert icon is not None
                configure_qt_application(self.app)
                self.assertEqual(self.app.windowIcon().cacheKey(), icon.cacheKey())
                for size in (16, 32, 128):
                    image = icon.pixmap(size, size).toImage()
                    self.assertEqual(image.size(), QtCore.QSize(size, size))
                    self.assertTrue(image.hasAlphaChannel())
                self.assertTrue(all(image.pixelColor(x, y).alpha() == 0 for n in range(size)
                                    for x, y in ((0, n), (n, 0), (size - 1, n), (n, size - 1))))
                pixels = bytes(image.constBits())
                self.assertIn(b"\xff\xff\xff\xff", pixels)
                self.assertNotIn(pixels, images, entry.name)
                images.add(pixels)
        self.assertIsNone(qt_app_icon(ROOT.parent / "tools" / "multimedia" / "audio-recorder.py"))

    def test_windows_taskbar_identity_follows_the_entry(self) -> None:
        launcher = ROOT / "pyomni-gui.py"
        entry = ROOT / "tools/input-and-text/unicode-inspector.py"
        self.assertEqual(windows_app_id(launcher), "PyOmniToolbox.Launcher")
        self.assertEqual(windows_app_id(entry), "PyOmniToolbox.InputAndText.UnicodeInspector")
        self.assertEqual(windows_app_id(entry), windows_app_id(entry.with_name(entry.name.upper())))
        self.assertNotEqual(windows_app_id(entry), windows_app_id(ROOT / "tools/others" / entry.name))
        unusual = ROOT / "tools" / ("long name " * 15) / entry.name
        self.assertRegex(windows_app_id(unusual), r"^[A-Za-z0-9.]{1,128}$")
        self.assertNotEqual(windows_app_id(unusual), windows_app_id(unusual.with_name("different.py")))

        self.addCleanup(self.app.setWindowIcon, self.app.windowIcon())
        with (patch.object(sys, "argv", [str(entry)]),
              patch("utils.qt_widgets._set_windows_app_id") as set_id,
              patch.object(sys, "platform", "win32"),
              patch.object(self.app, "platformName", return_value="offscreen") as platform):
            configure_qt_application(self.app)
            platform.return_value = "windows"
            qt_app_icon(launcher)
            with patch.object(sys, "argv", [str(ROOT / "unknown.py")]):
                configure_qt_application(self.app)
            set_id.assert_not_called()
            configure_qt_application(self.app)
            set_id.assert_called_once_with(entry)

    def test_private_icons_stay_in_the_optional_repository(self) -> None:
        repository = ROOT / "tools" / "private"
        with patch.object(Path, "is_file", return_value=True):
            self.assertEqual(icon_path(repository / "group" / "example.py"),
                             repository / "app_icons" / "group" / "example.svg")

    def test_tree_categories_and_search_share_entry_icons(self) -> None:
        tools = [gui.Tool("multimedia/audio-recorder.py", True, False, ""),
                 gui.Tool("multimedia/console.py", False, False, "")]
        with (tempfile.TemporaryDirectory() as directory,
              patch.object(ConfigStore, "directory", return_value=Path(directory)),
              patch.object(gui, "discover_tools", side_effect=lambda root, *_a, **_kw:
                           tools if Path(root).name == "tools" else []),
              patch.object(gui, "_resolve_additional_directories", return_value=[])):
            view = gui.Launcher()
            self.addCleanup(view.window.close)
            view.window.show()
            self.app.processEvents()
            folder = view.tree.topLevelItem(0)
            assert folder is not None
            leaf = folder.child(0)
            assert leaf is not None

            def text_offset(delegate: gui.FilenameDelegate, index: QtCore.QModelIndex) -> int:
                widget = delegate.table
                option = QtWidgets.QStyleOptionViewItem()
                option.initFrom(widget)
                option.rect = widget.visualRect(index)
                option.decorationSize = widget.iconSize()
                delegate.initStyleOption(option, index)
                rect = widget.style().subElementRect(QtWidgets.QStyle.SubElement.SE_ItemViewItemText,
                                                     option, widget)
                return rect.left() - option.rect.left()

            parent = view.tree.indexFromItem(folder)
            offset = text_offset(view.tree_delegate, view.tree.indexFromItem(leaf))
            self.assertGreater(offset, text_offset(view.tree_delegate, parent))
            self.assertEqual(offset, text_offset(view.tree_delegate, view.tree.model().index(1, 0, parent)))
            key = leaf.icon(0).cacheKey()
            self.assertFalse(leaf.icon(0).isNull())
            self.assertEqual(leaf.text(1), "[GUI]")
            self.assertTrue(leaf.font(1).bold())
            self.assertTrue(view.table.item(1, 1).icon().isNull())
            view.category_bar.buttons[1].click()
            self.app.processEvents()
            self.assertEqual(text_offset(view.filename_delegate, view.table.model().index(0, 1)),
                             text_offset(view.filename_delegate, view.table.model().index(1, 1)))
            self.assertEqual(view.table.item(0, 1).icon().cacheKey(), key)
            view.search_text.setText("recorder")
            view.apply_search()
            self.assertTrue(view.table.isRowHidden(1))
            self.assertEqual(view.table.item(0, 1).icon().cacheKey(), key)
            self.assertEqual(view.table.item(0, 1).text(), "audio-recorder.py")
            self.assertEqual(view.table.item(0, 2).text(), "[GUI]")
            self.assertTrue(view.table.item(0, 2).font().bold())
            self.assertLessEqual(view.table.iconSize().height(), view.table.rowHeight(0))
            self.assertLessEqual(view.tree.iconSize().height(), view.tree.visualItemRect(leaf).height())

    def test_compact_rows_follow_content_and_font_changes(self) -> None:
        tools = [gui.Tool("tools/" + "long-filename-" * 10 + ".py", True, True, "")]
        with (tempfile.TemporaryDirectory() as temp,
              patch.object(ConfigStore, "directory", return_value=Path(temp)),
              patch.object(gui, "discover_tools", return_value=tools),
              patch.object(gui, "_resolve_additional_directories", return_value=[])):
            view = gui.Launcher()
            self.addCleanup(view.window.close)
            view.window.show()
            view.category_bar.buttons[1].click()
            table = view.table
            table.selectRow(0)
            original = table.font()
            larger = QtGui.QFont(original)
            larger.setPointSizeF(original.pointSizeF() * 1.5)
            heights = []
            for font in (original, larger, original):
                table.setFont(font)
                self.app.processEvents()
                height = table.rowHeight(0)
                self.assertGreaterEqual(height, table.sizeHintForRow(0))
                self.assertGreaterEqual(height, table.fontMetrics().height())
                self.assertEqual(table.currentRow(), 0)
                heights.append(height)
            self.assertEqual(heights[0], max(table.verticalHeader().minimumSectionSize(), table.fontMetrics().height()))
            self.assertGreater(heights[1], heights[0])
            self.assertEqual(heights[2], heights[0])

    def test_alias_tabs_filter_rows_without_changing_the_launch_target(self) -> None:
        tools = [gui.Tool("windows/keyboard-remapper.py", True, True, ""),
                 gui.Tool("filesystem/git-demo.py", False, False, "Unavailable"),
                 gui.Tool("linux/example.sh", False, False, "Unavailable"),
                 gui.Tool("macos/example.py", False, False, "Unavailable"),
                 gui.Tool("private/example.py", False, False, "")]
        with (tempfile.TemporaryDirectory() as temp,
              patch.object(ConfigStore, "directory", return_value=Path(temp)),
              patch.object(gui, "discover_tools", return_value=tools),
              patch.object(gui, "_resolve_additional_directories", return_value=[])):
            view = gui.Launcher()
            self.addCleanup(view.window.close)
            tabs = {view.tabs.tabText(i): i for i in range(view.tabs.count())}
            self.assertEqual(list(tabs), ["All", "Filesystem", "Private", "platform-specified"])
            self.assertEqual([view.table.item(i, 0).text() for i in (0, 2, 3)], ["windows", "linux", "macos"])
            expected = self.app.font().pointSizeF()
            if sys.platform == "win32" and expected > 0:
                expected = max(10, expected)
            for widget in (view.tree, view.tree.header(), view.table, view.table.horizontalHeader()):
                self.assertEqual(widget.font().pointSizeF(), expected)
            self.assertEqual(view.table.item(0, 2).text(), "[GUI]")
            self.assertEqual(view.table.item(0, 3).text(), "[SUDO]")
            self.assertTrue(view.terminal.isCheckable())
            self.assertNotIn("Input and Text", tabs)
            self.assertTrue(view.category_bar.buttons[0].font().bold())
            for name, visible in (("platform-specified", [0, 2, 3]), ("Filesystem", [0, 1]), ("All", [0, 1, 2, 3, 4])):
                view.category_bar.buttons[tabs[name]].click()
                self.assertEqual(view.table.parentWidget(), view.tabs.currentWidget())
                self.assertEqual(view.table.font().pointSizeF(), expected)
                self.assertEqual([i for i in range(len(tools)) if not view.table.isRowHidden(i)], visible)
                self.assertEqual(view.table.item(0, 0).text(), "windows")
                self.assertFalse(view.run.isEnabled())
                if name == "All":
                    view.tree.setCurrentItem(view.tree.topLevelItem(0).child(0))
                else:
                    view.table.selectRow(0)
                self.assertEqual(view.selected()[0], ROOT / "tools/windows/keyboard-remapper.py")

    def test_search_commit_clear_and_category_scope(self) -> None:
        tools = [gui.Tool("network/git-http-server.py", True, False, ""),
                 gui.Tool("network/dns.py", False, False, "Unavailable"),
                 gui.Tool("private/http-demo.py", False, False, "")]
        with (tempfile.TemporaryDirectory() as temp,
              patch.object(ConfigStore, "directory", return_value=Path(temp)),
              patch.object(gui, "discover_tools", return_value=tools),
              patch.object(gui, "_resolve_additional_directories", return_value=[])):
            view = gui.Launcher()
            self.addCleanup(view.window.close)
            view.window.show()
            view.search_text.setFocus()
            self.app.processEvents()

            def visible() -> list[int]:
                return [i for i in range(len(tools)) if not view.table.isRowHidden(i)]

            def filename_colors(row: int) -> set[int]:
                rect = view.table.visualItemRect(view.table.item(row, 1))
                image = view.table.viewport().grab(rect).toImage()
                return {image.pixel(x, y) for y in range(image.height()) for x in range(image.width())}

            yellow = QtGui.QColor("#ffff66").rgb()
            text = view.table.palette().color(QtGui.QPalette.ColorRole.Text).rgb()
            blue = theme_text_color("blue", view.table).rgb()
            QTest.keyClicks(view.search_text, "HTTP")
            self.assertEqual(visible(), [0, 1, 2])
            QTest.keyClick(view.search_text, QtCore.Qt.Key.Key_Return)
            self.assertEqual(visible(), [0, 2])
            self.assertTrue({text, blue, yellow} <= filename_colors(0))
            view.category_bar.buttons[1].click()  # Network
            self.assertEqual(visible(), [0])
            view.table.selectRow(0)
            view.search_text.setFocus()
            view.search_text.selectAll()
            QTest.keyClicks(view.search_text, "dns")
            self.assertEqual(visible(), [0])
            QTest.keyClick(view.search_text, QtCore.Qt.Key.Key_Tab)
            self.assertEqual(visible(), [1])
            self.assertNotIn(yellow, filename_colors(1))
            self.assertFalse(view.run.isEnabled())
            self.assertFalse(view.table.item(1, 0).flags() & QtCore.Qt.ItemFlag.ItemIsEnabled)
            clear = view.search_text.findChild(QtWidgets.QToolButton)
            QTest.mouseClick(clear, QtCore.Qt.MouseButton.LeftButton)
            self.assertEqual(view.search_text.text(), "")
            self.assertEqual(visible(), [0, 1])
            view.search_text.setText("network")
            view.search_button.click()
            self.assertEqual(visible(), [])
            view.search_text.selectAll()
            QTest.keyClick(view.search_text, QtCore.Qt.Key.Key_Backspace)
            self.assertEqual(visible(), [0, 1])
            view.search_text.setText("GIT")
            view.search_button.click()
            palette = view.table.palette()
            selected_text = QtGui.QColor("#ffebd2")
            palette.setColor(QtGui.QPalette.ColorRole.HighlightedText, selected_text)
            palette.setColor(QtGui.QPalette.ColorRole.Highlight, QtGui.QColor("#25375d"))
            view.table.setPalette(palette)
            view.table.selectRow(0)
            colors = filename_colors(0)
            self.assertIn(selected_text.rgb(), colors)
            self.assertFalse({text, blue, yellow} & colors)
            view.table.clearSelection()
            self.assertTrue({text, yellow} <= filename_colors(0))
            view.table.selectRow(0)
            view.search_text.clear()
            colors = filename_colors(0)
            self.assertIn(selected_text.rgb(), colors)
            self.assertFalse({text, blue, yellow} & colors)
            view.table.clearSelection()
            self.assertTrue({text, blue} <= filename_colors(0))

    def test_category_tabs_wrap_and_preserve_selection(self) -> None:
        pages = QtWidgets.QTabWidget()
        for label in ("All", "Document Processing", "Filesystem", "Input and Text", "Network", "Windows"):
            pages.addTab(QtWidgets.QWidget(), label)
        bar = gui.CategoryBar(pages)
        self.addCleanup(bar.close)
        wide = bar.sizeHint().width()
        bar.buttons[-1].click()
        bar.show()
        for width in (wide // 2, wide, wide // 2):
            bar.resize(width, bar.heightForWidth(width))
            self.app.processEvents()
            rows = {button.y() for button in bar.buttons}
            self.assertEqual(len(rows) == 1, width == wide)
            self.assertTrue(all(bar.rect().contains(button.geometry()) for button in bar.buttons))
            self.assertTrue(bar.buttons[-1].isChecked())
            self.assertEqual(pages.currentIndex(), pages.count() - 1)

    def test_elevation_dispatches_inside_the_new_terminal(self) -> None:
        path = ROOT / "tools/example script.py"
        args = ["--elevated", "two words", ""]
        dispatcher = str(ROOT / "launcher/execute.py")
        for graphical in (False, True):
            with (self.subTest(gui=graphical), patch.object(process, "os", SimpleNamespace(name="posix")),
                  patch.object(sys, "platform", "linux"), patch.object(process.System, "is_elevated", return_value=False),
                  patch.object(process, "_terminal_command", return_value=["terminal"]) as terminal,
                  patch.object(process.subprocess, "Popen") as start):
                process.launch_tool(path, args, gui=graphical, mode=LaunchMode.ELEVATED,
                                    prefer_terminal=False, keep_terminal_after_exit=True)
                flags = [] if graphical else ["--keep-terminal-after-exit"]
                terminal.assert_called_once_with([sys.executable, dispatcher, *flags, "--elevated", str(path), *args],
                                                 False)
                start.assert_called_once_with(["terminal"], cwd=ROOT, start_new_session=True)
        with (patch.object(sys, "argv", [dispatcher, "--elevated", str(path), *args]),
              patch.object(sys, "path", sys.path.copy()),
              patch.object(process.System, "restart_elevated", side_effect=SystemExit(7)) as restart,
              self.assertRaises(SystemExit) as status):
            runpy.run_path(dispatcher, run_name="__main__")
        self.assertEqual(status.exception.code, 7)
        restart.assert_called_once_with(entry=dispatcher, args=[str(path), *args])

    def test_windows_gui_elevation_uses_native_request(self) -> None:
        path = ROOT / "tools/example script.py"
        args = ["a b", 'say "hi"', ""]
        python = Path("pythonw.exe")
        with (patch.object(process, "os", SimpleNamespace(name="nt")),
              patch.object(process.System, "is_elevated", return_value=False),
              patch.object(process, "windows_python", return_value=python),
              patch("utils._windows_elevation.start_elevated_executable") as elevate,
              patch.object(process, "_start_windows") as ordinary):
            process.launch_tool(path, args, gui=True, mode=LaunchMode.ELEVATED, prefer_terminal=True)
            tail = subprocess.list2cmdline([str(ROOT / "launcher/execute.py"), str(path), *args])
            elevate.assert_called_once_with(str(python), tail, str(ROOT))
            ordinary.assert_not_called()

    def _mac_desktop(self, *, elevated: bool) -> None:
        """Exercise macOS dispatch on every host without contacting a desktop."""
        self.enterContext(patch.object(process, "os", SimpleNamespace(name="posix")))
        self.enterContext(patch.object(sys, "platform", "darwin"))
        self.enterContext(patch.object(process.System, "is_elevated", return_value=elevated))
        self.enterContext(patch.object(process, "invoking_uid", return_value=502))
        self.enterContext(patch.object(macos_permissions, "os", SimpleNamespace(getuid=lambda: 502, getgid=lambda: 20)))

    def test_mac_gui_elevation_passes_arguments_and_reports_cancellation(self) -> None:
        self._mac_desktop(elevated=False)
        path = ROOT / "tools/example script.py"
        args = ["a b", "user's input", "", "a;b"]
        reply = subprocess.CompletedProcess([], 1, "", "Authorization cancelled")
        with (patch.object(process.subprocess, "run", return_value=reply) as request,
              patch.object(process.subprocess, "Popen") as ordinary,
              self.assertRaisesRegex(OSError, "Authorization cancelled")):
            process.launch_tool(path, args, gui=True, mode=LaunchMode.ELEVATED, prefer_terminal=False)
        ordinary.assert_not_called()
        request.assert_called_once()
        command = request.call_args.args[0]
        self.assertEqual(command[:2], ["/usr/bin/osascript", "-e"])
        self.assertIn("with administrator privileges", command[2])
        self.assertIn("</dev/null >/dev/null 2>&1 &", command[2])
        self.assertNotIn("user's input", command[2])
        self.assertEqual(command[3:], [
            str(ROOT), "/bin/launchctl", "asuser", "502", "/usr/bin/env",
            "SUDO_UID=502", "SUDO_GID=20", sys.executable,
            str(ROOT / "launcher/execute.py"), str(path), *args,
        ])

    def test_mac_reload_elevated_joins_the_invoking_desktop(self) -> None:
        self._mac_desktop(elevated=False)
        request = process.ReloadRequest(True, 51800, uuid4())
        with patch.object(process.subprocess, "run", return_value=subprocess.CompletedProcess([], 0)) as start:
            request.start()
        command = start.call_args.args[0]
        self.assertEqual(command[4:7], ["/bin/launchctl", "asuser", "502"])
        self.assertEqual(command[-4:-1], [sys.executable, str(ROOT / "pyomni-gui.py"), "--_reload"])
        self.assertEqual(process.ReloadRequest.parse(command[-1]), request)

    def test_mac_terminal_uses_desktop_automation_and_reports_denial(self) -> None:
        self._mac_desktop(elevated=True)
        path = ROOT / "tools/example script.py"
        denied = subprocess.CompletedProcess([], 1, "", "denied (-1743)")
        with (patch.object(process.subprocess, "run", return_value=denied) as start,
              self.assertRaisesRegex(PermissionError, "Terminal")):
            process.launch_tool(path, [], gui=False, mode=LaunchMode.INHERIT, prefer_terminal=False)
        start.assert_called_once()
        command = start.call_args.args[0]
        self.assertEqual(command[:6], ["/usr/bin/sudo", "-n", "-H", "-u", "#502", "--"])
        self.assertEqual(command[-4:-2], ["/usr/bin/osascript", "-e"])
        self.assertIn('tell application "Terminal"', command[-2])
        self.assertIn(" --elevated ", command[-1])
        self.assertNotIn("/usr/bin/sudo", command[-1])

    def test_mac_root_launcher_can_open_user_terminal_without_sudo(self) -> None:
        self._mac_desktop(elevated=True)
        with (patch.object(macos_permissions, "run_with_admin_dialog") as dialog,
              patch.object(macos_permissions, "run_automation") as event):
            process.launch_tool(ROOT / "tools/example.py", [], gui=False, mode=LaunchMode.UNELEVATED,
                                prefer_terminal=False)
        dialog.assert_not_called()
        event.assert_called_once()
        self.assertEqual(event.call_args.kwargs["desktop_uid"], 502)
        line = event.call_args.args[2]
        self.assertNotIn("--elevated", line)
        self.assertNotIn("/usr/bin/sudo", line)

    def test_mac_shortcut_uses_the_invoking_account_from_elevated_launcher(self) -> None:
        self._mac_desktop(elevated=True)
        home = ROOT / "mock user"
        account = SimpleNamespace(pw_dir=str(home), pw_uid=502)
        pwd = SimpleNamespace(getpwuid=Mock(return_value=account))
        with (patch.object(shortcuts, "os", SimpleNamespace(name="posix", geteuid=lambda: 0)),
              patch.object(shortcuts, "invoking_uid", return_value=502), patch.dict(sys.modules, pwd=pwd),
              patch.object(subprocess, "run") as start):
            target = shortcuts.install_shortcut()
        self.assertEqual(target, home / "Applications" / f"{shortcuts.NAME}.app")
        start.assert_called_once_with(macos_permissions.desktop_command(
            [sys.executable, "-m", "launcher.shortcuts"], uid=502), cwd=ROOT, check=True)

    def test_mac_console_elevation_from_gui_stays_in_terminal(self) -> None:
        self._mac_desktop(elevated=False)
        path = ROOT / "tools/example script.py"
        with (patch.object(macos_permissions, "run_with_admin_dialog") as dialog,
              patch.object(macos_permissions, "run_automation") as event):
            process.launch_tool(path, ["two words"], gui=False, mode=LaunchMode.ELEVATED, prefer_terminal=False)
        dialog.assert_not_called()
        event.assert_called_once()
        target, _, line = event.call_args.args
        self.assertEqual(target, "Terminal")
        self.assertIsNone(event.call_args.kwargs["desktop_uid"])
        self.assertIn(" --elevated ", line)
        self.assertNotIn("/usr/bin/sudo", line)
        # The dispatcher owns the interactive sudo request inside Terminal.
        with (patch.object(process.shutil, "which", return_value="/usr/bin/sudo"),
              patch("os.execv") as execute, patch.object(macos_permissions, "run_with_admin_dialog") as dialog):
            process.System.restart_elevated(entry=str(path), args=["two words"])
        execute.assert_called_once_with("/usr/bin/sudo", [
            "/usr/bin/sudo", "-u", "root", os.path.abspath(sys.executable), str(path), "two words",
        ])
        dialog.assert_not_called()

    def test_mac_elevated_launcher_inherits_or_uses_desktop_identity(self) -> None:
        self._mac_desktop(elevated=True)
        path = ROOT / "tools/example script.py"
        command = [sys.executable, str(ROOT / "launcher/execute.py"), str(path), "test"]
        with patch.object(process.subprocess, "Popen") as start:
            process.launch_tool(path, ["test"], gui=True, mode=LaunchMode.INHERIT, prefer_terminal=False)
            start.assert_called_once_with(command, cwd=ROOT, start_new_session=True)
            process.launch_tool(path, ["test"], gui=True, mode=LaunchMode.UNELEVATED, prefer_terminal=False)
            args = start.call_args.args[0]
            self.assertEqual(args[:6], ["/usr/bin/sudo", "-n", "-H", "-u", "#502", "--"])
            self.assertIn("SUDO_UID", args)
            self.assertEqual(args[-len(command):], command)
            self.assertNotIn("extra_groups", start.call_args.kwargs)

    @unittest.skipUnless(os.name == "nt", "Windows argument parser")
    def test_windows_argument_round_trip(self) -> None:
        args = ["", "a b", 'embedded"quote', "D:\\data files\\", "semi;colon"]
        self.assertEqual(split_arguments(subprocess.list2cmdline(args)), args)

    @unittest.skipUnless(os.name == "nt", "Windows Explorer launch")
    def test_windows_unelevated_launch_passes_focus_only_to_verified_explorer(self) -> None:
        from pywintypes import com_error

        # Use our own process for the query handles. Never launch a real application.
        pid = os.getpid()
        desktop = Mock()
        events = Mock()
        desktop.Document.Application.ShellExecute = events.execute
        request = process.ReloadRequest(False, 51800, uuid4())
        path = ROOT / "tools/example script.py"
        args = ["two words", "", 'a"b']
        with (patch.object(process.System, "is_elevated", return_value=True),
              patch("win32com.client.dynamic.Dispatch") as dispatch,
              patch("win32process.GetWindowThreadProcessId", return_value=(1, pid)),
              patch("win32security.GetTokenInformation", return_value=1) as elevated,
              patch("ctypes.windll.user32.AllowSetForegroundWindow", events.grant),
              patch.object(process.subprocess, "Popen") as direct):
            dispatch.return_value.Windows.return_value.FindWindowSW.return_value = desktop
            with self.assertRaisesRegex(OSError, "Explorer session is elevated"):
                request.start()
            self.assertEqual(events.mock_calls, [])

            elevated.return_value = 0
            events.grant.return_value = 1
            request.start()
            events.grant.return_value = 0  # The user can switch away during launch.
            process.launch_tool(path, args, gui=True, mode=LaunchMode.UNELEVATED, prefer_terminal=False)
            pythonw = str(process.windows_python(True))
            reload_args = [str(ROOT / "pyomni-gui.py"), "--_reload", f"unelevated:51800:{request.token.hex}"]
            tool_args = [str(ROOT / "launcher/execute.py"), str(path), *args]
            self.assertEqual(events.mock_calls, [
                call.grant(pid), call.execute(pythonw, subprocess.list2cmdline(reload_args), str(ROOT), "open", 1),
                call.grant(pid), call.execute(pythonw, subprocess.list2cmdline(tool_args), str(ROOT), "open", 1),
            ])

            events.reset_mock()
            events.execute.side_effect = [com_error(-2147024894, "Missing Terminal", None, None), None]
            with patch.object(process.shutil, "which", return_value="wt.exe"):
                process.launch_tool(path, [], gui=False, mode=LaunchMode.UNELEVATED, prefer_terminal=True)
            self.assertEqual([c.args[0] for c in events.execute.call_args_list],
                             ["wt.exe", str(process.windows_python(False))])
            direct.assert_not_called()

    @unittest.skipUnless(os.name == "nt", "Windows console launch")
    def test_keep_terminal_in_windows_terminal_and_console(self) -> None:
        path = ROOT / "tools/filesystem/disk-inventory.py"
        dispatcher = str(ROOT / "launcher/execute.py")
        flag = "--keep-terminal-after-exit"
        for prefer, wt, fail, args, terminal in (
            (True, "wt.exe", False, ["with space"], True),
            (True, "wt.exe", True, ["--help"], False),
            (True, "wt.exe", False, ["", "a;b"], False),
            (True, None, False, [], False),
            (False, None, False, ["--help"], False),
        ):
            with (self.subTest(prefer=prefer, wt=wt, fail=fail, args=args),
                  patch.object(process.System, "is_elevated", return_value=True),
                  patch.object(process.shutil, "which", return_value=wt),
                  patch.object(process, "_start_windows", side_effect=[OSError(), None] if fail else None) as start):
                process.launch_tool(path, args, gui=False, mode=LaunchMode.UNELEVATED, prefer_terminal=prefer,
                                    keep_terminal_after_exit=True)
                child = [str(process.windows_python(False)), dispatcher, flag, str(path), *args]
                if terminal:
                    start.assert_called_once_with(["wt.exe", "-w", "new", "new-tab", "-d", str(ROOT), *child],
                                                  False, True)
                else:
                    self.assertEqual(start.call_args.args, (child, True, True))
        for is_gui, keep in ((False, False), (True, True)):
            with self.subTest(gui=is_gui, keep=keep), patch.object(process, "_start_windows") as start:
                process.launch_tool(path, [flag], gui=is_gui, mode=LaunchMode.INHERIT, prefer_terminal=False,
                                    keep_terminal_after_exit=keep)
                start.assert_called_once_with([str(process.windows_python(is_gui)), dispatcher, str(path), flag],
                                              not is_gui, False)

    @unittest.skipUnless(os.name == "nt", "Windows Shell Link")
    def test_windows_shortcut_target_and_refresh(self) -> None:
        import pythoncom
        from win32com import storagecon
        from win32comext.propsys import propsys, pscon
        from win32comext.shell import shell
        with tempfile.TemporaryDirectory() as temp:
            settings = Path(temp) / "settings"
            self.enterContext(patch.object(ConfigStore, "directory", return_value=settings))
            destination = shortcuts.windows_shortcut(Path(temp))
            icon = settings / "pyomni-gui.ico"
            modified = icon.stat().st_mtime_ns
            self.assertEqual(shortcuts.windows_shortcut(Path(temp)), destination)
            self.assertEqual(icon.stat().st_mtime_ns, modified)
            interface = pythoncom.CoCreateInstance(shell.CLSID_ShellLink, None, pythoncom.CLSCTX_INPROC_SERVER,
                                                   shell.IID_IShellLink)
            link = cast("PyIShellLink", interface)
            file = cast("PyIPersistFile", interface.QueryInterface(pythoncom.IID_IPersistFile))
            file.Load(str(destination), storagecon.STGM_READ)
            self.assertEqual(Path(link.GetPath(0, 260)[0]), Path(sys.executable).with_name("pythonw.exe"))
            self.assertEqual(split_arguments(link.GetArguments()), [str(ROOT / "pyomni-gui.py")])
            self.assertEqual(Path(link.GetWorkingDirectory()), ROOT)
            self.assertEqual(link.GetIconLocation(260), (str(icon), 0))
            props = cast("PyIPropertyStore", interface.QueryInterface(propsys.IID_IPropertyStore))
            self.assertEqual(props.GetValue(pscon.PKEY_AppUserModel_ID).GetValue(),
                             windows_app_id(ROOT / "pyomni-gui.py"))
            buffer = QtCore.QBuffer()
            buffer.setData(icon.read_bytes())
            self.assertTrue(buffer.open(QtCore.QIODevice.OpenModeFlag.ReadOnly))
            reader = QtGui.QImageReader(buffer, b"ico")
            sizes = (16, 20, 24, 32, 40, 48, 64, 256)
            self.assertEqual(reader.imageCount(), len(sizes))
            for index, size in enumerate(sizes):
                self.assertTrue(reader.jumpToImage(index))
                frame = reader.read()
                self.assertEqual(frame.size(), QtCore.QSize(size, size))
                self.assertEqual(frame.pixelColor(0, 0).alpha(), 0)
                self.assertEqual(frame.pixelColor(size // 2, size // 2).alpha(), 255)

    def test_mac_bundle_install_update_and_name_collision(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            target = shortcuts.mac_shortcut(Path(temp))
            info = target / "Contents/Info.plist"
            metadata = plistlib.loads(info.read_bytes())
            executable = target / "Contents/MacOS" / metadata["CFBundleExecutable"]
            self.assertIn("pyomni-gui.py", executable.read_text(encoding="utf-8"))
            self.assertEqual(target, shortcuts.mac_shortcut(Path(temp)))
            metadata["CFBundleIdentifier"] = "other.bundle"
            info.write_bytes(plistlib.dumps(metadata))
            with self.assertRaises(FileExistsError):
                shortcuts.mac_shortcut(Path(temp))

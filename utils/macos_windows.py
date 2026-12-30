"""Present Cocoa tool windows on the GUI thread."""

import os
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from typing import Any

import objc  # pyright: ignore[reportMissingImports]
from AppKit import (  # pyright: ignore[reportAttributeAccessIssue]
    NSApplication, NSApplicationActivateIgnoringOtherApps, NSApplicationActivationPolicyAccessory,
    NSApplicationDidFinishLaunchingNotification, NSRunningApplication,
    NSWindowCollectionBehaviorCanJoinAllSpaces, NSWindowCollectionBehaviorFullScreenAuxiliary,
    NSWindowCollectionBehaviorManaged, NSWindowCollectionBehaviorStationary, NSWindowCollectionBehaviorTransient,
)
from Foundation import NSNotificationCenter  # pyright: ignore[reportAttributeAccessIssue]


def include_in_app_expose(view_id: int) -> None:
    """Include a Cocoa view's window in its app's overview without activating it.

    Args:
        view_id: Native NSView address, such as a Cocoa QWidget's winId().
    """
    window = objc.objc_object(c_void_p=view_id).window()  # pyright: ignore[reportAttributeAccessIssue]
    exclusive = NSWindowCollectionBehaviorTransient | NSWindowCollectionBehaviorStationary
    window.setCollectionBehavior_((window.collectionBehavior() & ~exclusive) | NSWindowCollectionBehaviorManaged)


def accessory_application() -> Any:
    """Prepare a standalone overlay process without a Dock icon."""
    app = NSApplication.sharedApplication()
    app.setActivationPolicy_(NSApplicationActivationPolicyAccessory)
    return app


def configure_overlay_panel(panel: Any, *, extra_behavior: int = 0) -> None:
    """Show a nonactivating panel across Spaces without listing it in App Exposé."""
    panel.setCollectionBehavior_(NSWindowCollectionBehaviorCanJoinAllSpaces
                                 | NSWindowCollectionBehaviorFullScreenAuxiliary
                                 | NSWindowCollectionBehaviorTransient | extra_behavior)


@contextmanager
def nonactivating_qt_session() -> Iterator[Callable[[Callable[[], object]], None]]:
    """Yield a scheduler for first display and retain the returned native host through Qt's loop.

    Enter before constructing QApplication. Showing even a non-key panel during
    Cocoa startup can activate the process. A Qt timer by itself can run too early.
    """
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QApplication

    variable = "QT_MAC_DISABLE_FOREGROUND_APPLICATION_TRANSFORM"
    previous = os.environ.get(variable)
    center = NSNotificationCenter.defaultCenter()
    token = None
    host: object = None
    failure: Exception | None = None

    def schedule(show: Callable[[], object]) -> None:
        nonlocal token, host
        if QApplication.platformName() != "cocoa" or NSRunningApplication.currentApplication().isFinishedLaunching():
            host = show()
            return

        def display() -> None:
            nonlocal host, failure
            try:
                host = show()
            except Exception as exc:
                failure = exc
                QApplication.exit(1)

        def finished(_note: object) -> None:
            QTimer.singleShot(0, display)

        token = center.addObserverForName_object_queue_usingBlock_(
            NSApplicationDidFinishLaunchingNotification, None, None, finished)

    os.environ[variable] = "1"
    try:
        accessory_application()
        yield schedule
        if failure is not None:
            raise failure
    finally:
        if token is not None:
            center.removeObserver_(token)
        host = None
        if previous is None:
            del os.environ[variable]
        else:
            os.environ[variable] = previous


def order_window_front(window: Any, *, activate: bool) -> None:
    """Raise an NSWindow, optionally activating its app and giving it keyboard focus."""
    if window.isMiniaturized():
        window.deminiaturize_(None)
    if activate:
        NSRunningApplication.currentApplication().activateWithOptions_(NSApplicationActivateIgnoringOtherApps)
        window.makeKeyAndOrderFront_(None)
    else:
        window.orderFrontRegardless()

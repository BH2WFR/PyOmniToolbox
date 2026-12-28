# macOS elevation and privacy permissions

## Administrator privileges

Choose the elevation method by the tool being run, even when the GUI launcher
starts it.

- **Terminal**. Python console tools call `System.restart_elevated()`. The
  dispatcher runs this inside Terminal for an explicit elevated launch.
  It uses `sudo` in the current terminal and preserves interactive input.
- **GUI**. Call `utils.macos_permissions.run_with_admin_dialog(command, cwd=...)`
  from an unprivileged desktop process to run one worker as root. Supply the
  executable's absolute path and each argument separately, including empty
  arguments. The working directory defaults to the current directory. The
  caller retains its privileges and the worker joins the invoking desktop
  session. `ConfigStore` uses the original account for per-user settings.

By default the call waits for authorization and completion, returning the
text reported by `osascript`. Use a background thread for long operations.
For an independent GUI process, including a launcher reload, pass `detach=True`.
This waits for authorization and returns `None` after submitting the launch.
The child's standard streams are disconnected. Confirm startup separately if
needed. Cancellation and reported errors raise `OSError`. Do not retry
automatically or switch to the other elevation method.

Use `desktop_command(command, uid=...)` from an elevated launcher to start an
ordinary desktop process as the invoking non-root user without prompting.

## Privacy permissions

Administrator privileges do not replace the user's consent for protected
resources. Request access only in the process performing the operation.

Use `utils.macos_permissions.has_access(MacAccess.…)` for a passive check.
`require_access(access)` requests the native permission and raises
`PermissionError` with the relevant Settings pane if access is unavailable.
Pass `request=False` on refreshes or other paths that must stay passive.
Console tools can use `System.ensure_macos_permissions` to wait for the user.

| Operation | Tools | Permission handling |
| --- | --- | --- |
| Inspect or control another app's windows | Window Inspector and shared window picker | Use `ACCESSIBILITY` for AX. Window discovery can fall back to WindowServer. |
| Send keyboard or mouse events | Auto Typer, Screen Keyboard, Keyboard Hook Viewer API | Use `POST_EVENTS` for Quartz event posting (Accessibility in Settings). |
| Observe global input | Keyboard Hook Viewer, Document Screenshot hotkeys | Use `INPUT_MONITORING` for listening. Document Screenshot also needs Accessibility to intercept its selection hotkeys and turn pages. |
| Capture screen pixels | Document Screenshot | Use `SCREEN_RECORDING` and verify the screenshot backend through its direct-capture probe. |
| Capture microphone input | Audio Recorder | Declare the microphone usage key, then call `request_microphone(context, finished)` on the Qt thread. The callback receives `None` on grant or an error message. The window owns the pending action and invalidates it on a source change or close. |
| Capture system audio | Audio Recorder's Swift helper | ScreenCaptureKit handles consent in the capturing process when a test or recording starts. |
| Send Apple events | GUI launcher to Terminal, Window Inspector to Finder | Call `run_automation(target, script, *args, cwd=None, desktop_uid=None, timeout=None)`. Supply a fixed AppleScript and separate arguments. An elevated launcher passes the desktop UID. The event triggers consent for the target app. `check_automation_result` maps denial to `PermissionError` and other failures to `OSError`. |

Protected files such as Safari data in Privacy Cleaner may require Full Disk
Access. The user grants it in System Settings. File access errors also depend
on normal filesystem permissions.

## Usage descriptions for Python entries

Call `utils.macos_permissions.ensure_usage_descriptions(__file__, name=..., bundle_id=..., descriptions=...)`
in a macOS Python entry after handling help and before starting Qt or requesting
access. Use a plain filename for the app name and supply the usage keys needed by
this process, such as `NSMicrophoneUsageDescription` for microphone capture.

If the main bundle already declares the keys, execution continues in place.
Otherwise the helper restarts the entry with the same Python environment and
arguments. It links the interpreter into a tool-specific bundle under the
user's `~/Library/Caches/PyOmniToolbox/` directory, leaving the installed
interpreter intact. Concurrent launches can reuse the completed bundle.

A helper process that requests its own protected resource needs its own usage
declaration where required by macOS.

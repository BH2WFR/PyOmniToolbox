# macOS elevation and privacy permissions

## Direct launches and app bundles

Run GUI and console tools directly, including when launched from PyOmniToolbox.
Use the native permission mechanism for the operation. Avoid creating a temporary
or persistent `.app` just to ask for access, change a Dock label or manage
[App Exposé](qt.md#macos-windows-and-dock).

| When a bundle is created | Purpose |
| --- | --- |
| The user selects **Install Shortcut** in the GUI launcher | [The shortcut installer](../../launcher/shortcuts.py) creates or updates `~/Applications/PyOmniToolbox.app`. It starts `pyomni-gui.py`. Launching a tool does not install a shortcut for it. |
| The user explicitly runs [Script to App](../../tools/others/script-to-app.py) to create a macOS shortcut | The generated app is the requested output. Other tools do not invoke this step to obtain permissions. |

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
For example, the launcher may need Automation to open Terminal. The command
running there checks its own access to input or screen contents. Direct the
user to the app or host shown in System Settings for that launch path.

Use `utils.macos_permissions.has_access(MacAccess.…)` for a passive check.
`require_access(access)` requests the native permission and raises
`PermissionError` with the relevant Settings pane if access is unavailable.
Pass `request=False` on refreshes or other paths that must stay passive.
Console tools can use `System.ensure_macos_permissions` to wait for the user
with a timeout and passive rechecks.

Request access when the user starts the protected action. For a tool whose
sole function requires access, starting the tool can be that action. For
example, Screen Keyboard checks before opening its keyboard, while Auto Typer
checks when typing starts. Keep at most one request pending per permission.
On an asynchronous grant, resume only the original action if its window is
still open and the target is unchanged. On denial, cancellation or an
unresolved result, stop the action, explain how to proceed and wait for the
user to retry.

| Operation | Tools | Permission handling |
| --- | --- | --- |
| Inspect or control another app's windows | Window Inspector and shared window picker | Use `ACCESSIBILITY` for AX. Window discovery can fall back to WindowServer. |
| Send keyboard or mouse events | Auto Typer, Screen Keyboard, Keyboard Hook Viewer API | Use `POST_EVENTS` for Quartz event posting (Accessibility in Settings). |
| Observe global input | Keyboard Hook Viewer, Document Screenshot hotkeys | Use `INPUT_MONITORING` for listening. Document Screenshot also needs Accessibility to intercept its selection hotkeys and turn pages. |
| Capture screen pixels | Document Screenshot | Use `SCREEN_RECORDING` and verify the screenshot backend through its direct-capture probe. |
| Capture microphone input | Audio Recorder | Check [microphone authorization](#microphone-authorization) before testing or recording. |
| Capture system audio | Audio Recorder | PyObjC calls ScreenCaptureKit in the GUI process when testing or recording starts. Only the audio output is attached. |
| Send Apple events | GUI launcher to Terminal, Window Inspector to Finder | Call `run_automation(target, script, *args, cwd=None, desktop_uid=None, timeout=None)`. Supply a fixed AppleScript and separate arguments. An elevated launcher passes the desktop UID. The event triggers consent for the target app. `check_automation_result` maps denial to `PermissionError` and other failures to `OSError`. |

Protected files such as Safari data in Privacy Cleaner may require Full Disk
Access. The user grants it in System Settings. File access errors also depend
on normal filesystem permissions.

## Microphone authorization

Call `request_microphone(context, finished, undeclared=...)` on the Qt thread.
The callback receives `None` on grant or a diagnostic on failure. When consent
already exists, use the microphone in the current process. For an undetermined
status, Qt requests consent if the effective `Info.plist` contains
`NSMicrophoneUsageDescription`. Only an undetermined request with a missing
declaration can invoke `undeclared`. This callback owns completion. Without
one the caller receives an error. A denial never triggers another prompt.

[Audio Recorder](../../tools/multimedia/audio-recorder.py) enumerates devices
without prompting. Only testing or recording can start its microphone worker.
The worker reports readiness after authorization and waits for the selected
device ID and format before opening the microphone. The window cancels a stale
request on source or device changes and close. Once started, the same worker
delivers interleaved float samples until capture stops.

## Swift helpers

Prefer authorization and resource access in the current process using Qt,
PyObjC or shared native calls. A missing permission or a denial alone does
not justify a helper. Use a helper only for an operation the host cannot
perform, such as requesting a permission that requires a missing usage key.
The helper must request and use the protected resource itself.

- Ship the single Swift source with the owning tool. Keep it out of launcher
  discovery. Do not install a service, change the interpreter or generate an
  application bundle.
- Connect the owning `QProcess` signals before calling
  [`start_swift_helper(process, source, identifier=..., descriptions=..., args=...)`](../macos_swift.py).
  Use a stable dotted identifier per helper, required usage strings and
  separate arguments. Only launch in response to the requested action.
- The bootstrap drops elevated privileges before building or running a user
  cache entry. It compiles with Xcode Command Line Tools in a staging
  directory, embeds the declarations and publishes the executable under
  `~/Library/Caches/PyOmniToolbox/<identifier>/<source-stem>`. A build lock
  serializes launches. Source, declarations and processor architecture
  determine reuse. The next invocation rebuilds a missing or outdated binary.
- The bootstrap replaces itself with the worker. Keep diagnostics on standard
  error, reserve standard output for the tool's protocol and close the worker
  on cancellation, failure or shutdown. Handle late replies and process exit
  before consuming data. Do not automatically retry a failed request.

## Verification

Check direct and launcher entry points. Help, discovery and passive refreshes
must not request access or create bundles. Test grants, denial, pending requests
and cancellation with mocked permission responses. Include closing the window
and switching targets before a reply. Verify that ordinary launches leave the
Applications and tool cache directories free of new app bundles.

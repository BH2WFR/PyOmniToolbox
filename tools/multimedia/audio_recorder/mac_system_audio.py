"""Receive ScreenCaptureKit audio in the Qt process without a video output."""

from collections.abc import Callable
from typing import Any, cast

import CoreMedia
import dispatch
import numpy as np
import objc
import ScreenCaptureKit
from Foundation import NSObject  # pyright: ignore[reportAttributeAccessIssue]

CM = cast(Any, CoreMedia)
SC = cast(Any, ScreenCaptureKit)
_dispatch = cast(Any, dispatch)
MAIN_QUEUE = _dispatch.dispatch_get_main_queue()

# Core Audio's linear PCM flags. ScreenCaptureKit supplies either two planes
# or a single interleaved stereo buffer.
FLOAT = 1
BIG_ENDIAN = 2
NON_INTERLEAVED = 32
LINEAR_PCM = int.from_bytes(b"lpcm")


def _samples(buffer: Any) -> bytes:
    """Copy a sample buffer before returning it to ScreenCaptureKit."""
    frames = CM.CMSampleBufferGetNumSamples(buffer)
    if not frames or not CM.CMSampleBufferIsValid(buffer):
        return b""
    description = CM.CMSampleBufferGetFormatDescription(buffer)
    rate, kind, flags, _, _, stride, channels, bits, _ = CM.CMAudioFormatDescriptionGetStreamBasicDescription(description)
    planar = flags & NON_INTERLEAVED
    if (kind != LINEAR_PCM or not flags & FLOAT or flags & BIG_ENDIAN or rate != 48000
            or channels != 2 or bits != 32 or stride != (4 if planar else 8)):
        raise ValueError("Unexpected system audio format.")
    block = CM.CMSampleBufferGetDataBuffer(buffer)
    size = frames * 8
    if block is None or CM.CMBlockBufferGetDataLength(block) != size:
        raise ValueError("Incomplete system audio buffer.")
    status, data = CM.CMBlockBufferCopyDataBytes(block, 0, size, None)
    if status:
        raise ValueError(f"Cannot copy system audio ({status}).")
    if planar:
        return np.frombuffer(data, dtype="<f4").reshape(2, frames).T.tobytes()
    return bytes(data)


class RecorderStreamOutput(NSObject, protocols=[objc.protocolNamed("SCStreamOutput"),  # pyright: ignore[reportAttributeAccessIssue]
                                               objc.protocolNamed("SCStreamDelegate")]):  # pyright: ignore[reportAttributeAccessIssue]
    """Bridge the native callbacks to the main thread, including late replies."""

    owner: "SystemAudio"

    def stream_didOutputSampleBuffer_ofType_(self, stream: Any, buffer: Any, kind: int) -> None:
        if self.owner.stopped or kind != SC.SCStreamOutputTypeAudio:
            return
        try:
            data = _samples(buffer)
        except Exception as exc:
            self.owner.post_error(str(exc))
        else:
            if data:
                self.owner.receive(data)

    def stream_didStopWithError_(self, stream: Any, error: Any) -> None:
        self.owner.post_error(str(error.localizedDescription()))


class SystemAudio:
    """Own a single asynchronous ScreenCaptureKit session on the GUI thread."""

    _request_pending = False

    def __init__(self, receive: Callable[[bytes], None], failed: Callable[[str], None]) -> None:
        self.receive = receive
        self.failed = failed
        self.stream: Any = None
        self.sink: Any = RecorderStreamOutput.alloc().init()
        self.sink.owner = self
        self.stopped = False
        self.started = False

    def start(self) -> None:
        """Request access on first use, before selecting a display."""
        if SystemAudio._request_pending:
            raise OSError("Wait for the pending Screen Recording request to finish.")

        def content_ready(content: Any, error: Any) -> None:
            def resume() -> None:
                SystemAudio._request_pending = False
                self._open(content, error)

            _dispatch.dispatch_async(MAIN_QUEUE, resume)

        SystemAudio._request_pending = True
        try:
            SC.SCShareableContent.getShareableContentExcludingDesktopWindows_onScreenWindowsOnly_completionHandler_(
                False, True, content_ready)
        except Exception as exc:
            SystemAudio._request_pending = False
            raise OSError(f"Cannot start ScreenCaptureKit. {exc}") from exc

    def _open(self, content: Any, error: Any) -> None:
        if self.stopped:
            return
        try:
            if error:
                raise OSError(f"Check Screen Recording access in System Settings. {error.localizedDescription()}")
            if not content.displays():
                raise OSError("No display available for system audio.")
            source = SC.SCContentFilter.alloc().initWithDisplay_excludingWindows_(content.displays()[0], [])
            config = SC.SCStreamConfiguration.alloc().init()
            config.setCapturesAudio_(True)
            config.setSampleRate_(48000)
            config.setChannelCount_(2)
            config.setWidth_(2)
            config.setHeight_(2)
            stream = SC.SCStream.alloc().initWithFilter_configuration_delegate_(source, config, self.sink)
            ok, error = stream.addStreamOutput_type_sampleHandlerQueue_error_(
                self.sink, SC.SCStreamOutputTypeAudio, MAIN_QUEUE, None)
            if not ok:
                raise OSError(str(error.localizedDescription()))
            self.stream = stream

            def started(error: Any) -> None:
                _dispatch.dispatch_async(MAIN_QUEUE, lambda: self._started(error))

            stream.startCaptureWithCompletionHandler_(started)
        except Exception as exc:
            self.post_error(str(exc))

    def _started(self, error: Any) -> None:
        if error:
            self.stream = None
            self.post_error(str(error.localizedDescription()))
            return
        self.started = True
        if self.stopped:
            self.stop()

    def post_error(self, message: str) -> None:
        """Report native failures on the GUI thread."""
        def report() -> None:
            if not self.stopped:
                self.failed(message)
                self.stop()

        _dispatch.dispatch_async(MAIN_QUEUE, report)

    def stop(self) -> None:
        """Release the stream even if startup completes after cancellation."""
        self.stopped = True
        self.sink = None
        if self.stream is not None and self.started:
            self.stream.stopCaptureWithCompletionHandler_(None)
            self.stream = None

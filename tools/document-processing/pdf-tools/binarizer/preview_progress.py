"""Cooperative cancellation and stage-local progress for one preview request."""

from collections.abc import Callable
from time import monotonic

from ..common.protocol import Json
from ..common.task_control import TaskControl


class PreviewProgress:
    """Check for superseded input even when intermediate updates are throttled."""

    def __init__(self, request: dict[str, Json], send: Callable[[dict[str, Json]], None]) -> None:
        self.control = TaskControl.from_request(request, send)
        self.revision = request.get("revision")
        self._stage = ""
        self._next_report = 0.0

    def update(self, stage: str, done: int = 0, total: int = 0) -> None:
        """Report measured progress within a stage, or activity if its size is unknown."""
        self.control.checkpoint()
        now = monotonic()
        if self._stage == stage and now < self._next_report and (not total or done < total):
            return
        self._stage = stage
        self._next_report = now + 0.08
        # Keep page-preview counters separate from the document export progress bar.
        self.control.progress({"kind": "progress", "preview_revision": self.revision, "stage": stage,
                               "stage_done": done, "stage_total": total})

"""Shared SVG artwork for project entries, including the launcher."""

from functools import lru_cache
from pathlib import Path
import sys
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from PySide6.QtGui import QIcon


_ARTWORK = Path(__file__).resolve().parent
_ROOT = _ARTWORK.parents[1]
_PRIVATE = Path("tools/private")


def icon_path(entry: Path | None = None) -> Path | None:
    """Find the SVG for an absolute entry path, defaulting to the running tool."""
    if entry is None:
        if not sys.argv or not sys.argv[0]:
            return None
        entry = Path(sys.argv[0]).resolve()
    if entry.suffix != ".py":
        return None
    try:
        relative = entry.relative_to(_ROOT)
    except ValueError:
        return None
    if ".." in relative.parts:
        return None
    if relative.is_relative_to(_PRIVATE):
        svg = _ROOT / _PRIVATE / "app_icons" / relative.relative_to(_PRIVATE).with_suffix(".svg")
    else:
        svg = _ARTWORK / relative.with_suffix(".svg")
    return svg if svg.is_file() else None


@lru_cache(maxsize=128)
def qt_app_icon(entry: Path) -> "QIcon | None":
    """Share a scalable Qt icon between views. Pass the absolute entry path."""
    from PySide6.QtGui import QIcon

    svg = icon_path(entry)
    return QIcon(str(svg)) if svg else None

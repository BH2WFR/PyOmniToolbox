"""Copy the previous settings as the invoking account, including under sudo."""

import os
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory


def copy_if_missing(source: Path, destination: Path) -> bool:
    """Publish a complete, independent copy without merging into existing settings.

    Returns True only for the caller that published the directory. Copy failures
    leave the destination absent so the next launch can retry.
    """
    if os.path.lexists(destination) or not source.is_dir():
        return False
    if __package__:
        from .paths import Paths
        workspace = Paths.staging_directory(destination.parent, destination.name)
    else:
        # The isolated POSIX sudo worker has only the standard library.
        workspace = TemporaryDirectory(dir=destination.parent, prefix=f".{destination.name}-")
    with workspace as staging:
        staged = Path(staging) / "settings"
        shutil.copytree(source, staged)
        # Another launcher or a standalone tool may have initialized settings.
        if os.path.lexists(destination):
            return False
        try:
            staged.rename(destination)
        except OSError:
            if os.path.lexists(destination):
                return False
            raise
    return True


if __name__ == "__main__":
    # The sudo parent runs this standard-library worker with the user's privileges.
    if copy_if_missing(Path(sys.argv[1]), Path(sys.argv[2])):
        print("copied")

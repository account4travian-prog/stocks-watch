"""Path guard for the PIT replay build.

Every file or database open in this package goes through
``resolve_data_path``.  A path is admitted only when its fully resolved
form lies inside the build root (the directory that contains the ``pit``
package).  Anything else is refused with a typed error, so replay code can
never read or write the live book, the website sources, or any other tree
outside this build root.
"""

from __future__ import annotations

from pathlib import Path

# Build root = parent directory of this package.
BUILD_ROOT: Path = Path(__file__).resolve().parent.parent


class PathRefusedError(Exception):
    """Raised when a path resolves outside the build root."""


# Alias matching the wording used in the build STATUS contract.
PathRefused = PathRefusedError


def resolve_data_path(p) -> Path:
    """Return the resolved ``Path`` for *p* if it lies inside the build root.

    Relative paths are interpreted relative to the build root.  Symlinks
    and ``..`` segments are resolved before the containment check.

    Raises:
        PathRefusedError: if the resolved path is outside the build root.
    """
    candidate = Path(p).expanduser()
    if not candidate.is_absolute():
        candidate = BUILD_ROOT / candidate
    resolved = candidate.resolve()
    if not resolved.is_relative_to(BUILD_ROOT):
        raise PathRefusedError(
            f"path {str(p)!r} resolves to {resolved}, outside build root {BUILD_ROOT}"
        )
    return resolved

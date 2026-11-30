"""PIT replay package (Phase 1, synthetic only).

Worker A surface: path guard + sealed bitemporal archive with as-of gate.
"""

from .paths import BUILD_ROOT, PathRefused, PathRefusedError, resolve_data_path

__all__ = ["BUILD_ROOT", "PathRefused", "PathRefusedError", "resolve_data_path"]

"""KiCad 10 bundled Python 3.9 bootstrap and standard path helpers."""

from __future__ import annotations

import os
import pathlib
import sys

KICAD_PYTHON = pathlib.Path(
    "/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3"
)
KICAD_CLI = pathlib.Path("/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli")
FP_DIR = pathlib.Path("/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints")


def repo_root() -> pathlib.Path:
    """Return the repository root directory."""
    return pathlib.Path(__file__).resolve().parents[2]


def custom_fp_dirs() -> tuple[pathlib.Path, ...]:
    """Return custom footprint base directories (containing *.pretty libraries)."""
    return (repo_root() / "shared" / "footprints",)


def ensure_kicad_python() -> None:
    """Re-exec under KiCad's bundled Python if `pcbnew` is not importable."""
    try:
        import pcbnew  # noqa: F401
    except ModuleNotFoundError:
        if KICAD_PYTHON.exists():
            os.execv(str(KICAD_PYTHON), [str(KICAD_PYTHON), *sys.argv])
        raise

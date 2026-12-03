"""KiCad 10 bundled Python 3.9 bootstrap and standard path helpers."""

from __future__ import annotations

import os
import pathlib
import shutil
import sys

_DEFAULT_KICAD_PYTHON = (
    "/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3"
)
_DEFAULT_KICAD_CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
_DEFAULT_FP_DIR = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"


def _resolve_kicad_cli() -> pathlib.Path:
    env_val = os.environ.get("KICAD_CLI")
    if env_val:
        return pathlib.Path(env_val)
    default = pathlib.Path(_DEFAULT_KICAD_CLI)
    if default.exists():
        return default
    found = shutil.which("kicad-cli")
    return pathlib.Path(found) if found else default


KICAD_PYTHON = pathlib.Path(os.environ.get("KICAD_PYTHON", _DEFAULT_KICAD_PYTHON))
KICAD_CLI = _resolve_kicad_cli()
FP_DIR = pathlib.Path(os.environ.get("KICAD10_FOOTPRINT_DIR", _DEFAULT_FP_DIR))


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

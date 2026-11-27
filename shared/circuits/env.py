"""Environment setup for SKiDL 3 + KiCad 10 on macOS."""

import os
from pathlib import Path

KICAD_MACOS_BIN = "/Applications/KiCad/KiCad.app/Contents/MacOS"
KICAD_SHARED_SYMBOLS = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols"
KICAD_SHARED_FOOTPRINTS = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"


def repo_root() -> Path:
    """Return the repository root path."""
    return Path(__file__).resolve().parents[2]


def configure_skidl_env(work_dir: str | Path) -> None:
    """Pin CWD and configure KiCad/SKiDL environment variables before importing skidl."""
    os.chdir(Path(work_dir).resolve())
    os.environ.setdefault("XDG_DATA_HOME", "/tmp/xdg_data")
    os.environ.setdefault("MPLCONFIGDIR", "/tmp/mpl_config")

    if os.path.isdir(KICAD_SHARED_SYMBOLS):
        os.environ.setdefault("KICAD_SYMBOL_DIR", KICAD_SHARED_SYMBOLS)
        for ver in (6, 7, 8, 9, 10):
            os.environ.setdefault(f"KICAD{ver}_SYMBOL_DIR", KICAD_SHARED_SYMBOLS)

    if os.path.isdir(KICAD_SHARED_FOOTPRINTS):
        os.environ.setdefault("KICAD10_FOOTPRINT_DIR", KICAD_SHARED_FOOTPRINTS)

    if os.path.isdir(KICAD_MACOS_BIN):
        current_path = os.environ.get("PATH", "")
        if KICAD_MACOS_BIN not in current_path.split(os.pathsep):
            os.environ["PATH"] = (
                f"{KICAD_MACOS_BIN}{os.pathsep}{current_path}" if current_path else KICAD_MACOS_BIN
            )


def register_footprint_paths() -> None:
    """Register project-local .pretty footprint directories with SKiDL."""
    from skidl import KICAD, footprint_search_paths

    custom_fp_dir = str(repo_root() / "shared" / "footprints")
    if custom_fp_dir not in footprint_search_paths[KICAD]:
        footprint_search_paths[KICAD].append(custom_fp_dir)

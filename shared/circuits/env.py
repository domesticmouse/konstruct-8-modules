"""Cross-platform KiCad 10 and SKiDL 3 environment configuration."""

from __future__ import annotations

import os
import shutil
import tempfile
from pathlib import Path

KICAD_MACOS_BIN = "/Applications/KiCad/KiCad.app/Contents/MacOS"
KICAD_SHARED_SYMBOLS = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols"
KICAD_SHARED_FOOTPRINTS = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"

_SYMBOL_ENV_VARS = (
    "KICAD10_SYMBOL_DIR",
    "KICAD_SYMBOL_DIR",
    "KICAD9_SYMBOL_DIR",
    "KICAD8_SYMBOL_DIR",
)
_FOOTPRINT_ENV_VARS = (
    "KICAD10_FOOTPRINT_DIR",
    "KICAD_FOOTPRINT_DIR",
    "KICAD9_FOOTPRINT_DIR",
    "KICAD8_FOOTPRINT_DIR",
)


def _windows_kicad_roots() -> list[Path]:
    """Return candidate KiCad installation roots from Windows environment variables."""
    roots: list[Path] = []
    program_files = os.environ.get("PROGRAMFILES", "").strip()
    if program_files:
        pf = Path(program_files)
        roots.extend((pf / "KiCad" / "10.0", pf / "KiCad"))
    local_app_data = os.environ.get("LOCALAPPDATA", "").strip()
    if local_app_data:
        roots.append(Path(local_app_data) / "Programs" / "KiCad" / "10.0")
    return roots


def _support_dir_candidates(subdir: str) -> list[Path]:
    """Return standard KiCad symbol or footprint directory candidates across OSes."""
    candidates = [
        Path(f"/Applications/KiCad/KiCad.app/Contents/SharedSupport/{subdir}"),
        Path(f"/usr/share/kicad/{subdir}"),
        Path(f"/usr/local/share/kicad/{subdir}"),
        Path(f"/app/share/kicad/{subdir}"),
        Path(f"/snap/kicad/current/usr/share/kicad/{subdir}"),
    ]
    for root in _windows_kicad_roots():
        candidates.append(root / "share" / "kicad" / subdir)
    return candidates


def resolve_kicad_symbol_dir() -> Path | None:
    """Resolve the KiCad symbol library directory from env overrides or standard install paths."""
    for var in _SYMBOL_ENV_VARS:
        val = os.environ.get(var, "").strip()
        if val:
            return Path(val)
    for candidate in _support_dir_candidates("symbols"):
        if candidate.is_dir():
            return candidate
    return None


def resolve_kicad_footprint_dir() -> Path | None:
    """Resolve the KiCad footprint directory from env overrides or standard install paths."""
    for var in _FOOTPRINT_ENV_VARS:
        val = os.environ.get(var, "").strip()
        if val:
            return Path(val)
    for candidate in _support_dir_candidates("footprints"):
        if candidate.is_dir():
            return candidate
    return None


def resolve_kicad_bin_dir() -> Path | None:
    """Resolve the directory containing `kicad-cli` from env, PATH, or standard install paths."""
    kicad_cli_env = os.environ.get("KICAD_CLI", "").strip()
    if kicad_cli_env:
        parent = Path(kicad_cli_env).parent
        if str(parent) not in ("", ".") and parent.is_dir():
            return parent

    kicad_bin_env = os.environ.get("KICAD_BIN_DIR", "").strip()
    if kicad_bin_env:
        return Path(kicad_bin_env)

    found = shutil.which("kicad-cli")
    if found:
        return Path(found).parent

    macos_bin = Path(KICAD_MACOS_BIN)
    if macos_bin.is_dir():
        return macos_bin

    for linux_bin in (Path("/usr/bin"), Path("/usr/local/bin")):
        if (linux_bin / "kicad-cli").is_file():
            return linux_bin

    for root in _windows_kicad_roots():
        win_bin = root / "bin"
        if win_bin.is_dir():
            return win_bin

    return None


def repo_root() -> Path:
    """Return the repository root path."""
    return Path(__file__).resolve().parents[2]


def configure_kicad_env() -> None:
    """Configure KiCad symbol, footprint, binary, and scratch env vars cross-platform."""
    tmp_root = Path(tempfile.gettempdir())
    os.environ.setdefault("XDG_DATA_HOME", str(tmp_root / "xdg_data"))
    os.environ.setdefault("MPLCONFIGDIR", str(tmp_root / "mpl_config"))

    symbol_dir = resolve_kicad_symbol_dir()
    if symbol_dir is not None:
        sym_str = str(symbol_dir)
        os.environ.setdefault("KICAD_SYMBOL_DIR", sym_str)
        for ver in (6, 7, 8, 9, 10):
            os.environ.setdefault(f"KICAD{ver}_SYMBOL_DIR", sym_str)

    footprint_dir = resolve_kicad_footprint_dir()
    if footprint_dir is not None:
        fp_str = str(footprint_dir)
        os.environ.setdefault("KICAD_FOOTPRINT_DIR", fp_str)
        os.environ.setdefault("KICAD10_FOOTPRINT_DIR", fp_str)

    bin_dir = resolve_kicad_bin_dir()
    if bin_dir is not None:
        bin_str = str(bin_dir)
        current_path = os.environ.get("PATH", "")
        if bin_str not in current_path.split(os.pathsep):
            os.environ["PATH"] = f"{bin_str}{os.pathsep}{current_path}" if current_path else bin_str


def configure_skidl_env(work_dir: str | Path) -> None:
    """Pin CWD and configure KiCad/SKiDL environment variables before importing skidl."""
    os.chdir(Path(work_dir).resolve())
    configure_kicad_env()


def register_footprint_paths() -> None:
    """Register project-local .pretty footprint directories with SKiDL."""
    from skidl import KICAD, footprint_search_paths

    custom_fp_dir = str(repo_root() / "shared" / "footprints")
    if custom_fp_dir not in footprint_search_paths[KICAD]:
        footprint_search_paths[KICAD].append(custom_fp_dir)

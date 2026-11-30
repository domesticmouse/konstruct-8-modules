"""Subprocess wrapper for rendering mm-ruler 3D previews via render_silk_preview.py."""

from __future__ import annotations

import pathlib
import subprocess
from collections.abc import Sequence

from .bootstrap import repo_root


def _preview_tool_paths() -> tuple[pathlib.Path, pathlib.Path]:
    root = repo_root()
    venv_py = root / ".venv" / "bin" / "python"
    preview_script = (
        root
        / ".agents"
        / "skills"
        / "kicad-silkscreen-markup"
        / "scripts"
        / "render_silk_preview.py"
    )
    if not venv_py.exists():
        raise FileNotFoundError(f"Missing virtualenv python for Pillow rendering: {venv_py}")
    if not preview_script.exists():
        raise FileNotFoundError(f"Missing render_silk_preview.py: {preview_script}")
    return venv_py, preview_script


def render_board_previews(
    pcb_path: pathlib.Path,
    out_dir: pathlib.Path,
    *,
    prefix: str = "placement",
    board_size: tuple[float, float] | None = None,
    silk_layout_path: pathlib.Path | None = None,
) -> tuple[pathlib.Path, pathlib.Path]:
    """Render full-board top and bottom mm-ruler 3D PNG previews into `out_dir`."""
    venv_py, preview_script = _preview_tool_paths()

    out_dir.mkdir(parents=True, exist_ok=True)
    outputs: list[pathlib.Path] = []
    for side in ("top", "bottom"):
        out_png = out_dir / f"{prefix}_{side}.png"
        cmd = [
            str(venv_py),
            str(preview_script),
            "--pcb",
            str(pcb_path),
            "--side",
            side,
            "--full",
            "--output",
            str(out_png),
        ]
        if silk_layout_path is not None:
            cmd.extend(["--silk-layout", str(silk_layout_path)])
        if board_size is not None:
            cmd.extend(["--board-size", f"{board_size[0]:.3f}", f"{board_size[1]:.3f}"])
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if res.returncode != 0:
            raise RuntimeError(
                f"render_silk_preview.py ({side}) failed with {res.returncode}:\n"
                f"{res.stdout}\n{res.stderr}"
            )
        if res.stdout.strip():
            print(res.stdout.strip())
        outputs.append(out_png)

    return outputs[0], outputs[1]


def render_zoomed_silk_previews(
    pcb_path: pathlib.Path,
    out_dir: pathlib.Path,
    refs: Sequence[str],
    *,
    silk_layout_path: pathlib.Path | None = None,
    board_size: tuple[float, float] | None = None,
    margin_mm: float = 8.0,
) -> list[pathlib.Path]:
    """Render zoomed mm-ruler 3D PNG previews centered on each ref in `refs`."""
    venv_py, preview_script = _preview_tool_paths()
    out_dir.mkdir(parents=True, exist_ok=True)
    outputs: list[pathlib.Path] = []
    for ref in refs:
        out_png = out_dir / f"silk_zoom_{ref}.png"
        cmd = [
            str(venv_py),
            str(preview_script),
            "--pcb",
            str(pcb_path),
            "--ref",
            ref,
            "--pad-mm",
            f"{margin_mm:.3f}",
            "--output",
            str(out_png),
        ]
        if silk_layout_path is not None:
            cmd.extend(["--silk-layout", str(silk_layout_path)])
        if board_size is not None:
            cmd.extend(["--board-size", f"{board_size[0]:.3f}", f"{board_size[1]:.3f}"])
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if res.returncode != 0:
            raise RuntimeError(
                f"render_silk_preview.py ({ref}) failed with {res.returncode}:\n"
                f"{res.stdout}\n{res.stderr}"
            )
        if res.stdout.strip():
            print(res.stdout.strip())
        outputs.append(out_png)
    return outputs

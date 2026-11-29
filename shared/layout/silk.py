"""Value-only collision-free silkscreen placement using KiCad silk_annotator."""

from __future__ import annotations

import importlib.util
import pathlib
from typing import Any

import pcbnew

from .board import get_footprint_field
from .bootstrap import repo_root

_SILK_ANNOTATOR_CACHE: Any = None


def _load_silk_annotator() -> Any:
    """Dynamically load the repo's kicad-silkscreen-markup silk_annotator module."""
    global _SILK_ANNOTATOR_CACHE
    if _SILK_ANNOTATOR_CACHE is not None:
        return _SILK_ANNOTATOR_CACHE
    script_path = (
        repo_root()
        / ".agents"
        / "skills"
        / "kicad-silkscreen-markup"
        / "scripts"
        / "silk_annotator.py"
    )
    spec = importlib.util.spec_from_file_location("k8_silk_annotator", script_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Failed to load silk_annotator from {script_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    _SILK_ANNOTATOR_CACHE = mod
    return mod


def _value_label_for_footprint(fp: pcbnew.FOOTPRINT) -> str:
    """Return the user-facing value or functional label for a footprint (never bare refdes)."""
    fp_id = fp.GetFPIDAsString()
    val = fp.GetValue().strip()
    silk = get_footprint_field(fp, "Silkscreen")
    if "Potentiometer" in fp_id:
        return f"{silk} {val}".strip() if silk else val
    if silk:
        return silk
    return val


def _reserve_keepout(grid: Any, x0: float, y0: float, rect: dict, *, margin: float = 0.0) -> None:
    side = 1 if str(rect.get("side", "B.Cu")).upper().startswith("B") else 0
    grid.keepout[side].append(
        (
            x0 + float(rect["x0"]) - margin,
            y0 + float(rect["y0"]) - margin,
            x0 + float(rect["x1"]) + margin,
            y0 + float(rect["y1"]) + margin,
        )
    )


def apply_value_silkscreen(
    board: pcbnew.BOARD,
    footprints: dict[str, pcbnew.FOOTPRINT],
    x0: float,
    y0: float,
    *,
    keepouts: dict[str, dict] | None = None,
    height: float = 0.80,
    thickness: float = 0.15,
) -> list[str]:
    """Place collision-free value/function labels on SilkS, returning any unplaced refs."""
    sa = _load_silk_annotator()

    for fp in board.GetFootprints():
        fab_layer = pcbnew.B_Fab if fp.IsFlipped() else pcbnew.F_Fab
        fp.Reference().SetLayer(fab_layer)
        fp.Reference().SetVisible(False)
        fp.Value().SetLayer(fab_layer)
        fp.Value().SetVisible(False)
        to_del = [
            gi
            for gi in fp.GraphicalItems()
            if hasattr(gi, "GetText") and gi.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS)
        ]
        for item in to_del:
            fp.Delete(item)

    grid = sa.SilkGrid(board, block_smd_fab=True, block_tht_fab=True)

    ko = keepouts or {}
    for kname in ("qr_back", "github_url_back"):
        if kname in ko:
            _reserve_keepout(grid, x0, y0, ko[kname], margin=0.20)

    def _priority(ref: str) -> tuple[int, float, float, str]:
        fp = footprints[ref]
        pos = fp.GetPosition()
        px, py = pcbnew.ToMM(pos.x), pcbnew.ToMM(pos.y)
        base = ref.split("_", 1)[1] if "_" in ref else ref
        if ref == "J_PWR":
            tier = 0
        elif ref.startswith(("C_BULK", "C_PWR")) or base.startswith(("U", "DD", "C1", "C2", "C8")):
            tier = 1
        elif ref.startswith("TP"):
            tier = 2
        elif not sa.is_smd_footprint(fp):
            tier = 3
        else:
            tier = 4
        return (tier, py, px, ref)

    ordered_refs = [
        ref
        for ref in sorted(footprints, key=_priority)
        if not sa.is_fiducial_ref(ref) and not sa.is_mounting_hole(footprints[ref])
    ]

    unplaced: list[str] = []
    pwr_strip_reserved = False
    for ref in ordered_refs:
        if ref != "J_PWR" and not pwr_strip_reserved and "pwr_neg12v_strip" in ko:
            _reserve_keepout(grid, x0, y0, ko["pwr_neg12v_strip"], margin=0.0)
            pwr_strip_reserved = True

        fp = footprints[ref]
        label = _value_label_for_footprint(fp)
        if not label:
            unplaced.append(ref)
            continue

        placed = sa.place_val_only(
            grid,
            fp,
            label,
            height=height,
            thickness=thickness,
            step=0.25,
            compact=False,
        )
        if placed is None:
            unplaced.append(ref)

    return unplaced


def inspect_pcb_silkscreen(pcb_path: pathlib.Path) -> bool:
    """Run silk_annotator.inspect_board_silk on `pcb_path` and return True if clean."""
    sa = _load_silk_annotator()
    return bool(sa.inspect_board_silk(pcb_path))

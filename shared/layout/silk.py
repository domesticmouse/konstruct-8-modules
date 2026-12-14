"""Value-only collision-free silkscreen placement using KiCad silk_annotator."""

from __future__ import annotations

import importlib.util
import pathlib
import sys
from collections.abc import Sequence
from typing import Any

import pcbnew

from .board import get_footprint_field
from .bootstrap import repo_root

_SILK_ANNOTATOR_CACHE: Any = None
_SILK_LAYOUT_CACHE: Any = None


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


def _load_silk_layout() -> Any:
    """Dynamically load the repo's kicad-silkscreen-markup silk_layout module."""
    global _SILK_LAYOUT_CACHE
    if _SILK_LAYOUT_CACHE is not None:
        return _SILK_LAYOUT_CACHE
    script_path = (
        repo_root()
        / ".agents"
        / "skills"
        / "kicad-silkscreen-markup"
        / "scripts"
        / "silk_layout.py"
    )
    script_dir = str(script_path.parent)
    if script_dir not in sys.path:
        sys.path.insert(0, script_dir)
    spec = importlib.util.spec_from_file_location("k8_silk_layout", script_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Failed to load silk_layout from {script_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    _SILK_LAYOUT_CACHE = mod
    return mod


_SHORT_SILK_VALUES: dict[str, str] = {
    "1N4148WS": "4148",
    "B5819W": "5819",
}


def _value_label_for_footprint(fp: pcbnew.FOOTPRINT) -> str:
    """Return the user-facing value or functional label for a footprint (never bare refdes)."""
    fp_id = fp.GetFPIDAsString()
    val = fp.GetValue().strip()
    silk = get_footprint_field(fp, "Silkscreen")
    if "Potentiometer" in fp_id:
        return f"{silk} {val}".strip() if silk else val
    if silk:
        return _SHORT_SILK_VALUES.get(silk, silk)
    return _SHORT_SILK_VALUES.get(val, val)


def _add_stackup_fab_notes(board: pcbnew.BOARD, sa: Any, cx: float, y_start: float) -> None:
    """Stamp B.Fab stackup & fabrication notes reflecting the board's copper layer count."""
    copper_layers = board.GetCopperLayerCount()
    lines = [
        f"FAB NOTES: {copper_layers}L FR4 | THICKNESS: 1.6mm | 1oz CU",
        "FINISH: ENIG / HASL-LF | IPC-6012 CLASS 2",
        "SOLDER MASK: BLACK | SILK: WHITE | MIN TR/SP: 0.127mm",
        "DRILL TOL: +/-0.08mm | NO EDGE CUT",
    ]
    for idx, line in enumerate(lines):
        sa.add_silk_text(board, pcbnew.B_Fab, line, cx, y_start + idx * 2.2, 0.0, 0.80, 0.15, True)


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
    board_title: str = "",
    board_size: tuple[float, float] | None = None,
    add_fab_notes: bool = False,
) -> list[str]:
    """Place collision-free value/function labels, QR/URL/polarity markings, and B.Fab notes."""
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
    for key, layer_id, side_idx in (
        ("qr_front", pcbnew.F_SilkS, 0),
        ("qr_back", pcbnew.B_SilkS, 1),
    ):
        if key in ko:
            qr = ko[key]
            qx0, qy0 = x0 + float(qr["x0"]), y0 + float(qr["y0"])
            qx1, qy1 = x0 + float(qr["x1"]), y0 + float(qr["y1"])
            sa.add_silk_rect(board, layer_id, qx0, qy0, qx1, qy1, filled=True, width=0.15)
            grid.reserve(side_idx, qx0 - 0.20, qy0 - 0.20, qx1 + 0.20, qy1 + 0.20)

    for key, layer_id, side_idx, mirrored in (
        ("github_url_front", pcbnew.F_SilkS, 0, False),
        ("github_url_back", pcbnew.B_SilkS, 1, True),
    ):
        if key in ko:
            gh = ko[key]
            gx0, gy0 = x0 + float(gh["x0"]), y0 + float(gh["y0"])
            gx1, gy1 = x0 + float(gh["x1"]), y0 + float(gh["y1"])
            gh_cx, gh_cy = (gx0 + gx1) * 0.5, (gy0 + gy1) * 0.5
            url_text = "github.com/domesticmouse/konstruct-8-modules"
            sa.add_silk_text(
                board, layer_id, url_text, gh_cx, gh_cy, 0.0, 0.80, 0.15, mirrored=mirrored
            )
            grid.reserve(side_idx, gx0 - 0.15, gy0 - 0.15, gx1 + 0.15, gy1 + 0.15)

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

        if ref == "J_PWR" and "pwr_neg12v_strip" in ko:
            ps = ko["pwr_neg12v_strip"]
            px0, py0 = x0 + float(ps["x0"]), y0 + float(ps["y0"])
            px1, py1 = x0 + float(ps["x1"]), y0 + float(ps["y1"])
            if (py1 - py0) > (px1 - px0):
                bar_y0, bar_y1 = py0 + 0.2, py1 - 0.2
                if str(ps.get("bar_side", "right")).lower() == "left":
                    bar_x0, bar_x1 = px0 + 0.2, px0 + 1.0
                    text_x = px1 - 1.6
                else:
                    bar_x0, bar_x1 = px1 - 1.0, px1 - 0.2
                    text_x = px0 + 1.6
                text_y = (py0 + py1) * 0.5
                text_rot = 90.0
            else:
                bar_x0, bar_x1 = px0 + 0.2, px1 - 0.2
                bar_y0, bar_y1 = py0 + 0.2, py0 + 1.0
                text_x = (px0 + px1) * 0.5
                text_y = py0 + 2.6
                text_rot = 0.0
            sa.add_silk_rect(
                board, pcbnew.B_SilkS, bar_x0, bar_y0, bar_x1, bar_y1, filled=True, width=0.15
            )
            sa.add_silk_text(
                fp,
                pcbnew.B_SilkS,
                label,
                text_x,
                text_y,
                text_rot,
                0.80,
                0.15,
                mirrored=True,
            )
            _reserve_keepout(grid, x0, y0, ps, margin=0.0)
            pwr_strip_reserved = True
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

    if board_title:
        bw_val = board_size[0] if board_size is not None else (grid.board_x1 - grid.board_x0)
        bh_val = board_size[1] if board_size is not None else (grid.board_y1 - grid.board_y0)
        placed_title = sa.place_board_label(
            grid,
            board,
            1,
            board_title,
            target=(x0 + bw_val * 0.5, y0 + bh_val * 0.70),
            height=0.80,
            thickness=0.15,
            max_distance=14.0,
            step=0.25,
            rotations=(0.0, 90.0),
        )
        if placed_title is None:
            placed_title = sa.place_board_label(
                grid,
                board,
                1,
                board_title,
                height=0.80,
                thickness=0.15,
                step=0.50,
                rotations=(0.0, 90.0),
            )
        if placed_title is None:
            unplaced.append("BOARD_TITLE")

    if add_fab_notes:
        bw_val = board_size[0] if board_size is not None else (grid.board_x1 - grid.board_x0)
        bh_val = board_size[1] if board_size is not None else (grid.board_y1 - grid.board_y0)
        _add_stackup_fab_notes(board, sa, x0 + bw_val * 0.5, y0 + bh_val + 5.0)

    return unplaced


def inspect_pcb_silkscreen(pcb_path: pathlib.Path) -> bool:
    """Run silk_annotator.inspect_board_silk on `pcb_path` and return True if clean."""
    sa = _load_silk_annotator()
    return bool(sa.inspect_board_silk(pcb_path))


def sync_silk_layout_from_pcb(
    pcb_path: pathlib.Path,
    layout_path: pathlib.Path,
) -> tuple[list[str], bool]:
    """Extract current PCB silkscreen into `layout_path`, print diff, and inspect."""
    sl = _load_silk_layout()
    board = pcbnew.LoadBoard(str(pcb_path))
    new_layout = sl.extract_silk_layout(board)
    old_layout = sl.load_silk_layout(layout_path) if layout_path.exists() else None
    changes = sl.summarize_silk_diff(old_layout, new_layout)
    layout_path.parent.mkdir(parents=True, exist_ok=True)
    layout_path.write_text(sl.format_silk_layout_json(new_layout), encoding="utf-8")
    print(f"Synced silkscreen from {pcb_path.name} -> {layout_path.name}")
    if changes:
        for line in changes:
            print(f"  - {line}")
    else:
        print("  - No changes.")
    ok = inspect_pcb_silkscreen(pcb_path)
    return changes, ok


def apply_silk_layout_file(
    board: pcbnew.BOARD,
    layout_path: pathlib.Path,
    *,
    restamp_fab_notes: bool = False,
) -> tuple[int, int]:
    """Strip managed silkscreen on `board` and stamp entries from `layout_path`."""
    sl = _load_silk_layout()
    layout = sl.load_silk_layout(layout_path)
    pinned, auto = sl.apply_silk_layout(board, layout, add_fab_notes=False)
    if restamp_fab_notes:
        sa = _load_silk_annotator()
        sl.strip_board_fab_notes(board)
        bx0, _, bx1, by1 = sa.board_edge_bounds(board)
        _add_stackup_fab_notes(board, sa, (bx0 + bx1) * 0.5, by1 + 5.0)
    return pinned, auto


def restamp_silk_only(
    pcb_path: pathlib.Path,
    layout_path: pathlib.Path,
    *,
    restamp_fab_notes: bool = False,
) -> tuple[int, int, bool]:
    """Restamp silkscreen from `layout_path` in place on `pcb_path` without touching copper."""
    board = pcbnew.LoadBoard(str(pcb_path))
    pinned, auto = apply_silk_layout_file(board, layout_path, restamp_fab_notes=restamp_fab_notes)
    board.Save(str(pcb_path))
    print(f"Updated silkscreen in {pcb_path.name}: {pinned} pinned, {auto} auto-placed.")
    ok = inspect_pcb_silkscreen(pcb_path)
    return pinned, auto, ok


def show_silk_layout(pcb_path: pathlib.Path, refs: Sequence[str] = ()) -> int:
    """Print full silkscreen overview or <= 5 mm neighborhood details for `refs`."""
    sl = _load_silk_layout()
    return int(sl.main(["--pcb", str(pcb_path), "--show", *refs]))

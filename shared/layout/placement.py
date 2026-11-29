"""Placement JSON management, KiCad GUI sync, and mechanical/clearance validation."""

from __future__ import annotations

import json
import math
import pathlib

import pcbnew

from .router import extract_pad_geometry


def load_placement(path: pathlib.Path) -> dict:
    """Load placement.json metadata, keepouts, fiducials, and part coordinates."""
    return json.loads(path.read_text(encoding="utf-8"))


def save_placement(path: pathlib.Path, data: dict) -> None:
    """Write placement.json cleanly with 2-space indentation and trailing newline."""
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def placement_to_board_coords(
    data: dict,
) -> tuple[dict[str, tuple[float, float, float, bool]], dict[str, tuple[float, float]]]:
    """Convert board-local placement.json entries to absolute KiCad canvas coordinates."""
    x0, y0 = (float(v) for v in data["board_origin_mm"])
    parts: dict[str, tuple[float, float, float, bool]] = {}
    for ref, entry in data["parts"].items():
        lx = float(entry["x"])
        ly = float(entry["y"])
        rot = float(entry.get("rot", 0.0))
        is_back = str(entry.get("side", "B.Cu")).upper().startswith("B")
        parts[ref] = (x0 + lx, y0 + ly, rot, is_back)

    fiducials: dict[str, tuple[float, float]] = {}
    for ref, entry in data.get("fiducials", {}).items():
        fiducials[ref] = (x0 + float(entry["x"]), y0 + float(entry["y"]))

    return parts, fiducials


def mounting_holes_to_board_coords(data: dict) -> dict[str, tuple[float, float]]:
    """Convert board-local placement.json mounting_holes to absolute KiCad canvas coordinates."""
    x0, y0 = (float(v) for v in data["board_origin_mm"])
    holes: dict[str, tuple[float, float]] = {}
    for ref, entry in data.get("mounting_holes", {}).items():
        holes[ref] = (x0 + float(entry["x"]), y0 + float(entry["y"]))
    return holes


def sync_placement_from_pcb(pcb_path: pathlib.Path, placement_path: pathlib.Path) -> int:
    """Sync manual KiCad GUI footprint moves from `pcb_path` back into `placement.json`."""
    data = load_placement(placement_path)
    x0, y0 = (float(v) for v in data["board_origin_mm"])
    board = pcbnew.LoadBoard(str(pcb_path))

    changed = 0
    parts = data["parts"]
    fids = data.get("fiducials", {})
    holes = data.get("mounting_holes", {})

    for fp in board.GetFootprints():
        ref = fp.GetReference().strip()
        pos = fp.GetPosition()
        lx = round(pcbnew.ToMM(pos.x) - x0, 3)
        ly = round(pcbnew.ToMM(pos.y) - y0, 3)
        rot = round(fp.GetOrientationDegrees() % 360.0, 2)
        if abs(rot - 360.0) < 1e-3:
            rot = 0.0
        side = "B.Cu" if fp.IsFlipped() else "F.Cu"

        if ref in parts:
            entry = parts[ref]
            if (
                round(float(entry["x"]), 3) != lx
                or round(float(entry["y"]), 3) != ly
                or round(float(entry.get("rot", 0.0)) % 360.0, 2) != rot
                or str(entry.get("side", "B.Cu")) != side
            ):
                changed += 1
            entry["x"] = lx
            entry["y"] = ly
            entry["rot"] = rot
            entry["side"] = side
        elif ref in fids:
            entry = fids[ref]
            if (
                round(float(entry["x"]), 3) != lx
                or round(float(entry["y"]), 3) != ly
                or str(entry.get("side", "B.Cu")) != side
            ):
                changed += 1
            entry["x"] = lx
            entry["y"] = ly
            entry["side"] = side
        elif ref in holes:
            entry = holes[ref]
            if (
                round(float(entry["x"]), 3) != lx
                or round(float(entry["y"]), 3) != ly
                or str(entry.get("side", "F.Cu")) != side
            ):
                changed += 1
            entry["x"] = lx
            entry["y"] = ly
            entry["side"] = side

    save_placement(placement_path, data)
    return changed


def _rect_gap(
    ax0: float, ay0: float, ax1: float, ay1: float, bx0: float, by0: float, bx1: float, by1: float
) -> float:
    dx = max(0.0, max(ax0 - bx1, bx0 - ax1))
    dy = max(0.0, max(ay0 - by1, by0 - ay1))
    return math.hypot(dx, dy)


def _rect_overlap(
    ax0: float, ay0: float, ax1: float, ay1: float, bx0: float, by0: float, bx1: float, by1: float
) -> bool:
    return ax0 < bx1 and ax1 > bx0 and ay0 < by1 and ay1 > by0


def _footprint_body_box(
    fp: pcbnew.FOOTPRINT, x0: float, y0: float
) -> tuple[float, float, float, float]:
    """Return board-local (x0, y0, x1, y1) bounding box covering pads and courtyard/fab shapes."""
    xs: list[float] = []
    ys: list[float] = []

    for pad in fp.Pads():
        _, _, px0, py0, px1, py1, _ = extract_pad_geometry(pad)
        xs.extend((px0 - x0, px1 - x0))
        ys.extend((py0 - y0, py1 - y0))

    target_layers = {pcbnew.F_CrtYd, pcbnew.B_CrtYd, pcbnew.F_Fab, pcbnew.B_Fab}
    for item in fp.GraphicalItems():
        if hasattr(item, "GetText") or item.GetLayer() not in target_layers:
            continue
        bb = item.GetBoundingBox()
        xs.extend((pcbnew.ToMM(bb.GetLeft()) - x0, pcbnew.ToMM(bb.GetRight()) - x0))
        ys.extend((pcbnew.ToMM(bb.GetTop()) - y0, pcbnew.ToMM(bb.GetBottom()) - y0))

    if not xs or not ys:
        bb = fp.GetBoundingBox(False, False)
        return (
            pcbnew.ToMM(bb.GetLeft()) - x0,
            pcbnew.ToMM(bb.GetTop()) - y0,
            pcbnew.ToMM(bb.GetRight()) - x0,
            pcbnew.ToMM(bb.GetBottom()) - y0,
        )
    return (min(xs), min(ys), max(xs), max(ys))


def _is_tht_footprint(fp: pcbnew.FOOTPRINT) -> bool:
    return any(0 in layers and 1 in layers for _, _, _, _, _, _, layers in _pad_geoms(fp))


def _pad_geoms(
    fp: pcbnew.FOOTPRINT,
) -> list[tuple[float, float, float, float, float, float, set[int]]]:
    return [extract_pad_geometry(pad) for pad in fp.Pads()]


def _panel_bushing_local(fp: pcbnew.FOOTPRINT, x0: float, y0: float) -> tuple[float, float] | None:
    """Return board-local bushing/shaft center for F.Cu panel controls."""
    fp_id = fp.GetFPIDAsString()
    pos = fp.GetPosition()
    ox = pcbnew.ToMM(pos.x) - x0
    oy = pcbnew.ToMM(pos.y) - y0

    for item in fp.GraphicalItems():
        if hasattr(item, "GetShape") and item.GetShape() == pcbnew.SHAPE_T_CIRCLE:
            layer = item.GetLayer()
            if layer in (pcbnew.F_Fab, pcbnew.F_SilkS):
                c = item.GetCenter()
                return (pcbnew.ToMM(c.x) - x0, pcbnew.ToMM(c.y) - y0)

    if "Potentiometer" in fp_id or "RK09K" in fp_id or "RV09AF" in fp_id or "RD901F" in fp_id:
        rot = fp.GetOrientationDegrees()
        rad = math.radians(rot)
        dx = 7.5 * math.cos(rad) + 2.5 * math.sin(rad)
        dy = -7.5 * math.sin(rad) + 2.5 * math.cos(rad)
        return (ox + dx, oy + dy)
    if "WQP-PJ398SM" in fp_id or "WQP-PJ366ST" in fp_id:
        rot = fp.GetOrientationDegrees()
        rad = math.radians(rot)
        return (ox + 6.48 * math.sin(rad), oy + 6.48 * math.cos(rad))
    return (ox, oy)


def validate_placement(
    board: pcbnew.BOARD,
    components: dict[str, dict],
    placement_data: dict,
    *,
    edge_clearance: float = 0.40,
    pad_clearance: float = 0.32,
) -> list[str]:
    """Validate placement bounds, pad clearances, THT/control collisions, and keepouts."""
    x0, y0 = (float(v) for v in placement_data["board_origin_mm"])
    bw, bh = (float(v) for v in placement_data["board_size_mm"])
    panel_hp = int(placement_data.get("panel_hp", round(bw / 5.08)))
    panel_w_table = {8: 40.30, 10: 50.50, 12: 60.60, 14: 70.80, 16: 80.90, 54: 274.00}
    if "panel_size_mm" in placement_data:
        panel_w = float(placement_data["panel_size_mm"][0])
    else:
        panel_w = panel_w_table.get(panel_hp, round(panel_hp * 5.08 - 0.3, 2))
    panel_x_off = (panel_w - bw) * 0.5
    panel_y_off = (128.50 - bh) * 0.5

    errors: list[str] = []

    board_fps: dict[str, pcbnew.FOOTPRINT] = {}
    for fp in board.GetFootprints():
        ref = fp.GetReference().strip()
        board_fps[ref] = fp

    placed_non_board_only = {
        r
        for r, fp in board_fps.items()
        if not r.upper().startswith("FID") and not (hasattr(fp, "IsBoardOnly") and fp.IsBoardOnly())
    }
    missing = sorted(set(components) - placed_non_board_only)
    extra = sorted(placed_non_board_only - set(components))
    if missing:
        errors.append(f"Missing components in placement: {', '.join(missing)}")
    if extra:
        errors.append(f"Extra components in placement: {', '.join(extra)}")

    fp_bodies: dict[str, tuple[float, float, float, float]] = {}
    fp_pads: dict[str, list[tuple[float, float, float, float, float, float, set[int]]]] = {}
    fp_is_tht: dict[str, bool] = {}
    fp_is_back: dict[str, bool] = {}

    for ref, fp in sorted(board_fps.items()):
        bx0, by0, bx1, by1 = _footprint_body_box(fp, x0, y0)
        fp_bodies[ref] = (bx0, by0, bx1, by1)
        is_back = fp.IsFlipped()
        fp_is_back[ref] = is_back

        geoms: list[tuple[float, float, float, float, float, float, set[int]]] = []
        for pad in fp.Pads():
            cx, cy, px0, py0, px1, py1, layers = extract_pad_geometry(pad)
            lx0, ly0, lx1, ly1 = px0 - x0, py0 - y0, px1 - x0, py1 - y0
            geoms.append((cx - x0, cy - y0, lx0, ly0, lx1, ly1, layers))
            if (
                lx0 < edge_clearance - 1e-3
                or ly0 < edge_clearance - 1e-3
                or lx1 > bw - edge_clearance + 1e-3
                or ly1 > bh - edge_clearance + 1e-3
            ):
                errors.append(
                    f"Edge clearance violation: {ref}.{pad.GetNumber()} "
                    f"box=({lx0:.2f},{ly0:.2f})..({lx1:.2f},{ly1:.2f}) vs 0..{bw}x0..{bh}"
                )
        fp_pads[ref] = geoms
        fp_is_tht[ref] = any(0 in g[6] and 1 in g[6] for g in geoms)

        if bx0 < -0.05 or by0 < -0.05 or bx1 > bw + 0.05 or by1 > bh + 0.05:
            errors.append(
                f"Body out of board bounds: {ref} ({bx0:.2f},{by0:.2f})..({bx1:.2f},{by1:.2f})"
            )

    refs = sorted(board_fps)
    for i, r1 in enumerate(refs):
        b1 = fp_bodies[r1]
        for r2 in refs[i + 1 :]:
            b2 = fp_bodies[r2]
            same_side = fp_is_back[r1] == fp_is_back[r2]
            both_tht = fp_is_tht[r1] and fp_is_tht[r2]
            if (same_side or both_tht) and _rect_overlap(*b1, *b2):
                errors.append(
                    f"Body/courtyard overlap ({'same-side' if same_side else 'THT-both'}): "
                    f"{r1} {tuple(round(v, 2) for v in b1)} vs "
                    f"{r2} {tuple(round(v, 2) for v in b2)}"
                )

            for _, _, ax0, ay0, ax1, ay1, alayers in fp_pads[r1]:
                for _, _, cx0, cy0, cx1, cy1, clayers in fp_pads[r2]:
                    if not (alayers & clayers):
                        continue
                    gap = _rect_gap(ax0, ay0, ax1, ay1, cx0, cy0, cx1, cy1)
                    if gap < pad_clearance - 1e-3:
                        errors.append(
                            f"Pad clearance violation ({gap:.2f} mm < {pad_clearance:.2f} mm): "
                            f"{r1} vs {r2}"
                        )

    keepouts = placement_data.get("keepouts", {})
    for kname, rect in keepouts.items():
        if "github" in kname.lower():
            continue
        margin = 0.50 if "qr" in kname.lower() else 0.0
        kx0 = float(rect["x0"]) - margin
        ky0 = float(rect["y0"]) - margin
        kx1 = float(rect["x1"]) + margin
        ky1 = float(rect["y1"]) + margin
        kside = str(rect.get("side", "B.Cu")).upper()
        klayer = 1 if kside.startswith("B") else 0

        for ref in refs:
            for _, _, px0, py0, px1, py1, layers in fp_pads[ref]:
                if klayer in layers and _rect_overlap(px0, py0, px1, py1, kx0, ky0, kx1, ky1):
                    errors.append(
                        f"Pad enters keepout '{kname}': {ref} "
                        f"({px0:.2f},{py0:.2f})..({px1:.2f},{py1:.2f})"
                    )
            if fp_is_back[ref] == (klayer == 1) and _rect_overlap(
                *fp_bodies[ref],
                float(rect["x0"]),
                float(rect["y0"]),
                float(rect["x1"]),
                float(rect["y1"]),
            ):
                errors.append(f"Body enters keepout '{kname}': {ref}")

    print("\nPanel Control Coordinates (F.Cu -> 3U Panel):")
    print(f"  PCB: {bw:.2f} x {bh:.2f} mm | Panel ({panel_hp} HP): {panel_w:.2f} x 128.50 mm")
    for ref in refs:
        if not fp_is_back[ref]:
            bushing = _panel_bushing_local(board_fps[ref], x0, y0)
            if bushing is not None:
                px, py = bushing
                lbl = placement_data["parts"].get(ref, {}).get("note", "")
                print(
                    f"  {ref:6s} pcb=({px:5.2f}, {py:5.2f}) "
                    f"panel=({px + panel_x_off:5.2f}, {py + panel_y_off:5.2f}) {lbl}"
                )

    return errors

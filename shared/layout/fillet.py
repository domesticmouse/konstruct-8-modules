"""Adaptive circular-arc track corner filleting for KiCad 10 boards (Python 3.9 compatible)."""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import TYPE_CHECKING

import pcbnew

if TYPE_CHECKING:
    from .router import GridRouter

_SAFETY_MM = 0.01
_CELL_SIZE_MM = 5.0


def _bbox_mm(box: pcbnew.BOX2I) -> tuple[float, float, float, float]:
    return (
        pcbnew.ToMM(box.GetLeft()),
        pcbnew.ToMM(box.GetTop()),
        pcbnew.ToMM(box.GetRight()),
        pcbnew.ToMM(box.GetBottom()),
    )


class _SpatialGrid:
    """2D bucketed spatial index for fast bounding-box prefiltering before SHAPE.Collide."""

    def __init__(self, cell_size_mm: float = _CELL_SIZE_MM) -> None:
        self._cell = cell_size_mm
        self._buckets: dict[tuple[int, int], list[int]] = {}
        self._items: list[tuple[float, float, float, float, int, object]] = []

    def insert(
        self,
        bbox_mm: tuple[float, float, float, float],
        net_code: int,
        shape: object,
    ) -> None:
        idx = len(self._items)
        self._items.append((bbox_mm[0], bbox_mm[1], bbox_mm[2], bbox_mm[3], net_code, shape))
        cx0 = math.floor(bbox_mm[0] / self._cell)
        cx1 = math.floor(bbox_mm[2] / self._cell)
        cy0 = math.floor(bbox_mm[1] / self._cell)
        cy1 = math.floor(bbox_mm[3] / self._cell)
        for cy in range(cy0, cy1 + 1):
            for cx in range(cx0, cx1 + 1):
                self._buckets.setdefault((cx, cy), []).append(idx)

    def query(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        *,
        skip_net_code: int | None = None,
    ) -> list[object]:
        cx0 = math.floor(x0 / self._cell)
        cx1 = math.floor(x1 / self._cell)
        cy0 = math.floor(y0 / self._cell)
        cy1 = math.floor(y1 / self._cell)
        seen: set[int] = set()
        out: list[object] = []
        for cy in range(cy0, cy1 + 1):
            for cx in range(cx0, cx1 + 1):
                bucket = self._buckets.get((cx, cy))
                if not bucket:
                    continue
                for idx in bucket:
                    if idx in seen:
                        continue
                    seen.add(idx)
                    bx0, by0, bx1, by1, ncode, shape = self._items[idx]
                    if skip_net_code is not None and ncode == skip_net_code:
                        continue
                    if bx1 < x0 or bx0 > x1 or by1 < y0 or by0 > y1:
                        continue
                    out.append(shape)
        return out


def _copper_layer_ids(board: pcbnew.BOARD) -> tuple[int, ...]:
    if board.GetCopperLayerCount() >= 4:
        layers = [pcbnew.F_Cu, pcbnew.B_Cu]
        for attr in ("In1_Cu", "In2_Cu"):
            lid = getattr(pcbnew, attr, None)
            if lid is not None:
                layers.append(lid)
        return tuple(layers)
    return (pcbnew.F_Cu, pcbnew.B_Cu)


def _end_pt(seg: pcbnew.PCB_TRACK, end_idx: int) -> pcbnew.VECTOR2I:
    return seg.GetStart() if end_idx == 0 else seg.GetEnd()


def _set_end_pt(seg: pcbnew.PCB_TRACK, end_idx: int, pt: pcbnew.VECTOR2I) -> None:
    if end_idx == 0:
        seg.SetStart(pt)
    else:
        seg.SetEnd(pt)


def _candidate_radii(r_max: float, min_radius_mm: float) -> list[float]:
    radii: list[float] = []
    r = r_max
    while r > min_radius_mm + 1e-6:
        radii.append(r)
        r *= 0.72
    if not radii or radii[-1] > min_radius_mm + 1e-6:
        radii.append(min_radius_mm)
    return radii


def fillet_board_tracks(
    board: pcbnew.BOARD,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    *,
    max_radius_mm: float = 1.0,
    min_radius_mm: float = 0.15,
    clearance: float = 0.20,
    edge_clearance: float = 0.40,
    qr_rects: Sequence[tuple[int, float, float, float, float]] = (),
    router: GridRouter | None = None,
    routing_pcb_layers: Sequence[int] | None = None,
) -> tuple[int, int]:
    """Replace eligible degree-2 track bends with clearance-checked PCB_ARC fillets.

    Returns ``(filleted_corners, total_eligible_corners)``.
    """
    if max_radius_mm <= 0.0 or max_radius_mm < min_radius_mm:
        return (0, 0)

    ds = board.GetDesignSettings()
    eff_clearance = max(clearance, pcbnew.ToMM(ds.GetSmallestClearanceValue()))
    eff_hole_clearance = max(eff_clearance, pcbnew.ToMM(ds.m_HoleClearance))
    eff_edge_clearance = max(edge_clearance, pcbnew.ToMM(ds.m_CopperEdgeClearance))

    clearance_iu = pcbnew.FromMM(eff_clearance + _SAFETY_MM)
    hole_clearance_iu = pcbnew.FromMM(eff_hole_clearance + _SAFETY_MM)
    safety_iu = pcbnew.FromMM(_SAFETY_MM)
    copper_inflate = eff_clearance + _SAFETY_MM
    hole_inflate = eff_hole_clearance + _SAFETY_MM
    edge_margin = eff_edge_clearance + _SAFETY_MM

    copper_layers = _copper_layer_ids(board)
    layer_grids: dict[int, _SpatialGrid] = {ly: _SpatialGrid() for ly in copper_layers}
    keepout_grids: dict[int, _SpatialGrid] = {ly: _SpatialGrid() for ly in copper_layers}
    hole_grid = _SpatialGrid()

    qr_by_layer: dict[int, list[tuple[float, float, float, float]]] = {}
    for layer_idx, qx0, qy0, qx1, qy1 in qr_rects:
        ly_id = pcbnew.B_Cu if layer_idx == 1 else pcbnew.F_Cu
        qr_by_layer.setdefault(ly_id, []).append(
            (min(qx0, qx1) - 0.05, min(qy0, qy1) - 0.05, max(qx0, qx1) + 0.05, max(qy0, qy1) + 0.05)
        )

    segs: list[pcbnew.PCB_TRACK] = []
    via_coords_mm: list[tuple[float, float]] = []

    for trk in board.GetTracks():
        # PCB_ARC and PCB_VIA inherit from PCB_TRACK in KiCad 10; match straight segments exactly.
        if type(trk) is pcbnew.PCB_TRACK:
            p0 = trk.GetStart()
            p1 = trk.GetEnd()
            if math.hypot(pcbnew.ToMM(p1.x - p0.x), pcbnew.ToMM(p1.y - p0.y)) > 1e-4:
                segs.append(trk)
            ly_id = trk.GetLayer()
            if ly_id in layer_grids:
                shp = trk.GetEffectiveShape()
                layer_grids[ly_id].insert(_bbox_mm(shp.BBox()), trk.GetNetCode(), shp)
        elif isinstance(trk, pcbnew.PCB_ARC):
            ly_id = trk.GetLayer()
            if ly_id in layer_grids:
                shp = trk.GetEffectiveShape()
                layer_grids[ly_id].insert(_bbox_mm(shp.BBox()), trk.GetNetCode(), shp)
        elif isinstance(trk, pcbnew.PCB_VIA):
            vpos = trk.GetPosition()
            via_coords_mm.append((pcbnew.ToMM(vpos.x), pcbnew.ToMM(vpos.y)))
            ncode = trk.GetNetCode()
            vshp = trk.GetEffectiveShape()
            vbbox = _bbox_mm(vshp.BBox())
            for ly_id in copper_layers:
                layer_grids[ly_id].insert(vbbox, ncode, vshp)
            hshp = trk.GetEffectiveHoleShape()
            hole_grid.insert(_bbox_mm(hshp.BBox()), ncode, hshp)

    same_net_pads: dict[tuple[int, int], list[pcbnew.PAD]] = {}
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            ncode = pad.GetNetCode()
            lset = pad.GetLayerSet()
            for ly_id in copper_layers:
                if lset.Contains(ly_id):
                    pshp = pad.GetEffectiveShape(ly_id)
                    layer_grids[ly_id].insert(_bbox_mm(pshp.BBox()), ncode, pshp)
                    same_net_pads.setdefault((ly_id, ncode), []).append(pad)
            if pad.HasDrilledHole():
                hshp = pad.GetEffectiveHoleShape()
                hole_grid.insert(_bbox_mm(hshp.BBox()), ncode, hshp)
        for zone in fp.Zones():
            if not (zone.GetIsRuleArea() and zone.GetDoNotAllowTracks()):
                continue
            lset = zone.GetLayerSet()
            outline = zone.Outline()
            zbbox = _bbox_mm(outline.BBox())
            for ly_id in copper_layers:
                if lset.Contains(ly_id):
                    keepout_grids[ly_id].insert(zbbox, -1, outline)

    if not segs:
        return (0, 0)

    # Spatial bucket for quick via proximity check at vertices.
    via_buckets: dict[tuple[int, int], list[tuple[float, float]]] = {}
    for vx, vy in via_coords_mm:
        via_buckets.setdefault((math.floor(vx), math.floor(vy)), []).append((vx, vy))

    def _near_via(vx_mm: float, vy_mm: float) -> bool:
        bx, by = math.floor(vx_mm), math.floor(vy_mm)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                for pvx, pvy in via_buckets.get((bx + dx, by + dy), ()):
                    if (vx_mm - pvx) ** 2 + (vy_mm - pvy) ** 2 <= 0.05 * 0.05:
                        return True
        return False

    # Group segment endpoints by (layer_id, net_code, x_iu, y_iu).
    vertices: dict[tuple[int, int, int, int], list[tuple[int, int]]] = {}
    seg_lengths_mm: list[float] = []
    for seg_idx, seg in enumerate(segs):
        p0 = seg.GetStart()
        p1 = seg.GetEnd()
        seg_lengths_mm.append(math.hypot(pcbnew.ToMM(p1.x - p0.x), pcbnew.ToMM(p1.y - p0.y)))
        ly_id = seg.GetLayer()
        ncode = seg.GetNetCode()
        vertices.setdefault((ly_id, ncode, p0.x, p0.y), []).append((seg_idx, 0))
        vertices.setdefault((ly_id, ncode, p1.x, p1.y), []).append((seg_idx, 1))

    min_theta = math.radians(5.0)
    min_alpha = math.radians(30.0)

    # Identify eligible degree-2 corners.
    eligible_corners: list[
        tuple[
            int,
            int,
            int,
            int,
            int,
            int,
            float,
            float,
            float,
            float,
            float,
            float,
            float,
        ]
    ] = []
    eligible_ends: set[tuple[int, int]] = set()

    for (ly_id, ncode, vx_iu, vy_iu), incident in vertices.items():
        if ly_id not in layer_grids or len(incident) != 2:
            continue
        (s1, e1), (s2, e2) = incident
        if s1 == s2:
            continue
        if segs[s1].GetWidth() != segs[s2].GetWidth():
            continue
        vx_mm = pcbnew.ToMM(vx_iu)
        vy_mm = pcbnew.ToMM(vy_iu)
        if _near_via(vx_mm, vy_mm):
            continue
        v_pt = pcbnew.VECTOR2I(vx_iu, vy_iu)
        if any(pad.HitTest(v_pt) for pad in same_net_pads.get((ly_id, ncode), ())):
            continue

        o1 = _end_pt(segs[s1], 1 - e1)
        o2 = _end_pt(segs[s2], 1 - e2)
        dx1, dy1 = pcbnew.ToMM(o1.x - vx_iu), pcbnew.ToMM(o1.y - vy_iu)
        dx2, dy2 = pcbnew.ToMM(o2.x - vx_iu), pcbnew.ToMM(o2.y - vy_iu)
        l1 = math.hypot(dx1, dy1)
        l2 = math.hypot(dx2, dy2)
        if l1 <= 1e-4 or l2 <= 1e-4:
            continue
        u1x, u1y = dx1 / l1, dy1 / l1
        u2x, u2y = dx2 / l2, dy2 / l2
        dot = max(-1.0, min(1.0, u1x * u2x + u1y * u2y))
        alpha = math.acos(dot)
        theta = math.pi - alpha
        if theta < min_theta or alpha < min_alpha:
            continue

        eligible_corners.append(
            (ly_id, ncode, s1, e1, s2, e2, vx_mm, vy_mm, u1x, u1y, u2x, u2y, theta)
        )
        eligible_ends.add((s1, e1))
        eligible_ends.add((s2, e2))

    if not eligible_corners:
        return (0, 0)

    # Pre-allocate per-(seg_idx, end_idx) trim budgets so opposite ends never collide.
    budgets: dict[tuple[int, int], float] = {}
    for seg_idx, length_mm in enumerate(seg_lengths_mm):
        e0_elig = (seg_idx, 0) in eligible_ends
        e1_elig = (seg_idx, 1) in eligible_ends
        if e0_elig and e1_elig:
            b = max(0.0, 0.5 * (length_mm - 0.04))
            budgets[(seg_idx, 0)] = b
            budgets[(seg_idx, 1)] = b
        elif e0_elig:
            budgets[(seg_idx, 0)] = max(0.0, length_mm - 0.05)
        elif e1_elig:
            budgets[(seg_idx, 1)] = max(0.0, length_mm - 0.05)

    router_layer_map: dict[int, int] = {}
    if router is not None and routing_pcb_layers is not None:
        router_layer_map = {pcb_lid: idx for idx, pcb_lid in enumerate(routing_pcb_layers)}

    filleted_count = 0
    for (
        ly_id,
        ncode,
        s1,
        e1,
        s2,
        e2,
        vx_mm,
        vy_mm,
        u1x,
        u1y,
        u2x,
        u2y,
        theta,
    ) in eligible_corners:
        tan_half = math.tan(0.5 * theta)
        cos_half = math.cos(0.5 * theta)
        if tan_half <= 1e-6 or cos_half <= 1e-6:
            continue
        t_max = min(budgets[(s1, e1)], budgets[(s2, e2)], max_radius_mm * tan_half)
        r_max = t_max / tan_half
        if r_max < min_radius_mm:
            continue

        bx_raw, by_raw = u1x + u2x, u1y + u2y
        b_len = math.hypot(bx_raw, by_raw)
        if b_len <= 1e-6:
            continue
        bx, by = bx_raw / b_len, by_raw / b_len

        width_iu = segs[s1].GetWidth()
        width_mm = pcbnew.ToMM(width_iu)
        net_item = segs[s1].GetNet()
        c_grid = layer_grids[ly_id]
        k_grid = keepout_grids[ly_id]
        qr_list = qr_by_layer.get(ly_id, ())

        for r in _candidate_radii(r_max, min_radius_mm):
            t = r * tan_half
            d_mid = r * (1.0 / cos_half - 1.0)
            t1x, t1y = vx_mm + t * u1x, vy_mm + t * u1y
            t2x, t2y = vx_mm + t * u2x, vy_mm + t * u2y
            mx, my = vx_mm + d_mid * bx, vy_mm + d_mid * by

            p_t1 = pcbnew.VECTOR2I(pcbnew.FromMM(t1x), pcbnew.FromMM(t1y))
            p_m = pcbnew.VECTOR2I(pcbnew.FromMM(mx), pcbnew.FromMM(my))
            p_t2 = pcbnew.VECTOR2I(pcbnew.FromMM(t2x), pcbnew.FromMM(t2y))

            arc = pcbnew.PCB_ARC(board)
            arc.SetLayer(ly_id)
            arc.SetWidth(width_iu)
            arc.SetNet(net_item)
            arc.SetStart(p_t1)
            arc.SetMid(p_m)
            arc.SetEnd(p_t2)

            if arc.IsDegenerated() or pcbnew.ToMM(arc.GetLength()) < 0.05:
                continue

            arc_shape = arc.GetEffectiveShape()
            ax0, ay0, ax1, ay1 = _bbox_mm(arc_shape.BBox())

            if (
                ax0 < x0 + edge_margin
                or ay0 < y0 + edge_margin
                or ax1 > x1 - edge_margin
                or ay1 > y1 - edge_margin
            ):
                continue

            if any(
                not (ax1 < qx0 or ax0 > qx1 or ay1 < qy0 or ay0 > qy1)
                for qx0, qy0, qx1, qy1 in qr_list
            ):
                continue

            blocked = False
            for k_outline in k_grid.query(
                ax0 - _SAFETY_MM,
                ay0 - _SAFETY_MM,
                ax1 + _SAFETY_MM,
                ay1 + _SAFETY_MM,
            ):
                if arc_shape.Collide(k_outline, safety_iu):
                    blocked = True
                    break
            if blocked:
                continue

            for obs_shape in c_grid.query(
                ax0 - copper_inflate,
                ay0 - copper_inflate,
                ax1 + copper_inflate,
                ay1 + copper_inflate,
                skip_net_code=ncode,
            ):
                if arc_shape.Collide(obs_shape, clearance_iu):
                    blocked = True
                    break
            if blocked:
                continue

            for hole_shape in hole_grid.query(
                ax0 - hole_inflate,
                ay0 - hole_inflate,
                ax1 + hole_inflate,
                ay1 + hole_inflate,
                skip_net_code=ncode,
            ):
                if arc_shape.Collide(hole_shape, hole_clearance_iu):
                    blocked = True
                    break
            if blocked:
                continue

            _set_end_pt(segs[s1], e1, p_t1)
            _set_end_pt(segs[s2], e2, p_t2)
            board.Add(arc)
            c_grid.insert((ax0, ay0, ax1, ay1), ncode, arc_shape)

            r_ly = router_layer_map.get(ly_id)
            if router is not None and r_ly is not None:
                cx = vx_mm + (r / cos_half) * bx
                cy = vy_mm + (r / cos_half) * by
                a1 = math.atan2(t1y - cy, t1x - cx)
                a2 = math.atan2(t2y - cy, t2x - cx)
                da = (a2 - a1 + math.pi) % (2.0 * math.pi) - math.pi
                pts = [
                    (
                        cx + r * math.cos(a1 + da * (k / 4.0)),
                        cy + r * math.sin(a1 + da * (k / 4.0)),
                    )
                    for k in range(5)
                ]
                for idx_c in range(4):
                    router.mark_segment(
                        r_ly,
                        pts[idx_c][0],
                        pts[idx_c][1],
                        pts[idx_c + 1][0],
                        pts[idx_c + 1][1],
                        width_mm,
                        ncode,
                    )

            filleted_count += 1
            break

    return (filleted_count, len(eligible_corners))


def enable_pth_and_via_teardrops(board: pcbnew.BOARD) -> tuple[int, int]:
    """Enable KiCad 10 native teardrops on PTH pads and vias, keeping SMD pads off."""
    pth_count = 0
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            if pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                pad.SetTeardropsEnabled(True)
                pth_count += 1
            else:
                pad.SetTeardropsEnabled(False)

    via_count = 0
    for trk in board.GetTracks():
        if isinstance(trk, pcbnew.PCB_VIA):
            trk.SetTeardropsEnabled(True)
            via_count += 1

    return (pth_count, via_count)

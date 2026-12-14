"""KiCad track/via primitives, GND zone pours, stitching vias, and teardrops (Python 3.9)."""

from __future__ import annotations

import math
from collections import deque
from collections.abc import Sequence
from typing import TYPE_CHECKING

import pcbnew

from .fillet import enable_pth_and_via_teardrops
from .grid import _compute_cell_depths

if TYPE_CHECKING:
    from .astar import GridRouter


def add_track(
    board: pcbnew.BOARD,
    layer_id: int,
    ax: float,
    ay: float,
    bx: float,
    by: float,
    width: float,
    net_item: pcbnew.NETINFO_ITEM,
) -> pcbnew.PCB_TRACK:
    trk = pcbnew.PCB_TRACK(board)
    trk.SetLayer(layer_id)
    trk.SetWidth(pcbnew.FromMM(width))
    trk.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(ax), pcbnew.FromMM(ay)))
    trk.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(bx), pcbnew.FromMM(by)))
    trk.SetNet(net_item)
    board.Add(trk)
    return trk


def add_via(
    board: pcbnew.BOARD,
    cx: float,
    cy: float,
    net_item: pcbnew.NETINFO_ITEM,
    diam: float = 0.60,
    drill: float = 0.30,
) -> pcbnew.PCB_VIA:
    via = pcbnew.PCB_VIA(board)
    via.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(cx), pcbnew.FromMM(cy)))
    via.SetWidth(pcbnew.FromMM(diam))
    via.SetDrill(pcbnew.FromMM(drill))
    via.SetViaType(pcbnew.VIATYPE_THROUGH)
    via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    via.SetNet(net_item)
    board.Add(via)
    return via


def pour_gnd_zones(
    board: pcbnew.BOARD,
    gnd_net: pcbnew.NETINFO_ITEM,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    edge_clearance: float = 0.40,
    clearance: float = 0.20,
    gnd_layers: Sequence[int] | None = None,
) -> None:
    """Add GND zones across copper layers (4-layer pours In1.Cu solid + outer/In2) and fill."""
    zx0, zy0 = x0 + edge_clearance, y0 + edge_clearance
    zx1, zy1 = x1 - edge_clearance, y1 - edge_clearance
    layers = (
        tuple(gnd_layers)
        if gnd_layers is not None
        else (
            (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu)
            if board.GetCopperLayerCount() >= 4
            else (pcbnew.F_Cu, pcbnew.B_Cu)
        )
    )
    for layer_id in layers:
        zone = pcbnew.ZONE(board)
        zone.SetLayer(layer_id)
        zone.SetNet(gnd_net)
        zone.SetLocalClearance(pcbnew.FromMM(clearance))
        min_th = (
            0.25
            if (layer_id in (pcbnew.F_Cu, pcbnew.B_Cu) and board.GetCopperLayerCount() >= 4)
            else 0.20
        )
        zone.SetMinThickness(pcbnew.FromMM(min_th))
        zone.SetThermalReliefGap(pcbnew.FromMM(0.18))
        zone.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.20))
        if (
            layer_id == getattr(pcbnew, "In2_Cu", -1)
            and board.GetCopperLayerCount() >= 4
            and hasattr(pcbnew, "ZONE_CONNECTION_FULL")
        ):
            zone.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
        if hasattr(pcbnew, "ISLAND_REMOVAL_MODE_ALWAYS"):
            zone.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        outline = zone.Outline()
        outline.NewOutline()
        for (
            px,
            py,
        ) in (
            (zx0, zy0),
            (zx1, zy0),
            (zx1, zy1),
            (zx0, zy1),
        ):
            outline.Append(pcbnew.VECTOR2I(pcbnew.FromMM(px), pcbnew.FromMM(py)))
        board.Add(zone)

    board.BuildConnectivity()
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    board.BuildConnectivity()


def add_copper_keepout_zones(
    board: pcbnew.BOARD,
    rects: Sequence[tuple[int, float, float, float, float]],
) -> None:
    """Add KiCad rule-area keepout zones (no copper pour, tracks, or vias) for QR areas."""
    for layer_idx, qx0, qy0, qx1, qy1 in rects:
        layer_id = pcbnew.B_Cu if layer_idx == 1 else pcbnew.F_Cu
        zone = pcbnew.ZONE(board)
        zone.SetLayer(layer_id)
        zone.SetIsRuleArea(True)
        zone.SetDoNotAllowZoneFills(True)
        zone.SetDoNotAllowTracks(True)
        zone.SetDoNotAllowVias(True)
        outline = zone.Outline()
        outline.NewOutline()
        for px, py in ((qx0, qy0), (qx1, qy0), (qx1, qy1), (qx0, qy1)):
            outline.Append(pcbnew.VECTOR2I(pcbnew.FromMM(px), pcbnew.FromMM(py)))
        board.Add(zone)


def _stitch_removed_gnd_pockets(
    board: pcbnew.BOARD,
    router: GridRouter,
    gnd_net: pcbnew.NETINFO_ITEM,
    zones_list: list[pcbnew.ZONE],
    *,
    min_island_area_mm2: float = 6.0,
    min_via_spacing_mm: float = 3.5,
) -> int:
    """Stitch isolated GND pour pockets >= min_island_area_mm2 to the opposite GND plane."""
    if (
        min_island_area_mm2 <= 0.0
        or len(zones_list) < 2
        or not hasattr(pcbnew, "ISLAND_REMOVAL_MODE_NEVER")
        or not hasattr(pcbnew, "ISLAND_REMOVAL_MODE_ALWAYS")
    ):
        return 0

    in1_zone = next((z for z in zones_list if z.GetFirstLayer() == pcbnew.In1_Cu), None)
    gnd_code = gnd_net.GetNetCode()
    min_spacing_sq = min_via_spacing_mm * min_via_spacing_mm
    total_added = 0

    for _pass in range(2):
        always_polys = {
            z.GetFirstLayer(): pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(z.GetFirstLayer()))
            for z in zones_list
        }
        try:
            for z in zones_list:
                z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_NEVER)
            pcbnew.ZONE_FILLER(board).Fill(board.Zones())
            never_polys = {
                z.GetFirstLayer(): pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(z.GetFirstLayer()))
                for z in zones_list
            }
        finally:
            for z in zones_list:
                z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)

        pockets: list[tuple[float, pcbnew.SHAPE_POLY_SET, pcbnew.SHAPE_POLY_SET]] = []
        for z in zones_list:
            ly_id = z.GetFirstLayer()
            if ly_id == pcbnew.In1_Cu:
                continue
            if in1_zone is not None:
                opp_ly = pcbnew.In1_Cu
            elif ly_id == pcbnew.F_Cu:
                opp_ly = pcbnew.B_Cu
            elif ly_id == pcbnew.B_Cu:
                opp_ly = pcbnew.F_Cu
            else:
                continue
            opp_poly = always_polys.get(opp_ly)
            if opp_poly is None:
                continue
            removed = pcbnew.SHAPE_POLY_SET(never_polys[ly_id])
            removed.BooleanSubtract(always_polys[ly_id])
            for idx_r in range(removed.OutlineCount()):
                ps = removed.Subset(idx_r, idx_r + 1)
                area_mm2 = ps.Area() / 1e12
                if area_mm2 >= min_island_area_mm2:
                    pockets.append((area_mm2, opp_poly, ps))

        pockets.sort(key=lambda item: item[0], reverse=True)
        pass_vias: list[pcbnew.PCB_VIA] = []

        for area_mm2, opp_poly, ps in pockets:
            bb = ps.BBox()
            bx0_g = max(2, math.floor((pcbnew.ToMM(bb.GetLeft()) - router.x0) / router.step))
            bx1_g = min(
                router.nx - 3,
                math.ceil((pcbnew.ToMM(bb.GetRight()) - router.x0) / router.step),
            )
            by0_g = max(2, math.floor((pcbnew.ToMM(bb.GetTop()) - router.y0) / router.step))
            by1_g = min(
                router.ny - 3,
                math.ceil((pcbnew.ToMM(bb.GetBottom()) - router.y0) / router.step),
            )
            valid_cells: list[tuple[int, int]] = []
            for gy_i in range(by0_g, by1_g + 1):
                vm = router.y0 + gy_i * router.step
                for gx_i in range(bx0_g, bx1_g + 1):
                    um = router.x0 + gx_i * router.step
                    pt_c = pcbnew.VECTOR2I(pcbnew.FromMM(um), pcbnew.FromMM(vm))
                    if (
                        ps.Contains(pt_c)
                        and opp_poly.Contains(pt_c)
                        and router.can_place_via(gx_i, gy_i, gnd_code)
                    ):
                        valid_cells.append((gx_i, gy_i))
            if not valid_cells:
                continue

            depth = _compute_cell_depths(valid_cells)
            sum_x = 0.0
            sum_y = 0.0
            for gx_i, gy_i in valid_cells:
                um, vm = router.to_mm(gx_i, gy_i)
                sum_x += um
                sum_y += vm
            cx_bb = sum_x / len(valid_cells)
            cy_bb = sum_y / len(valid_cells)

            target_vias = 1 if area_mm2 < 16.0 else min(4, int(area_mm2 // 16.0) + 1)
            placed_mm: list[tuple[float, float]] = []

            for via_idx in range(target_vias):
                if via_idx == 0:
                    best_cell = max(
                        valid_cells,
                        key=lambda cell: (
                            min(depth[cell], 3),
                            -(
                                (router.to_mm(cell[0], cell[1])[0] - cx_bb) ** 2
                                + (router.to_mm(cell[0], cell[1])[1] - cy_bb) ** 2
                            ),
                        ),
                    )
                else:
                    spaced: list[tuple[tuple[int, int], float]] = []
                    for cell in valid_cells:
                        if not router.can_place_via(cell[0], cell[1], gnd_code):
                            continue
                        um, vm = router.to_mm(cell[0], cell[1])
                        min_d2 = min((um - px) ** 2 + (vm - py) ** 2 for px, py in placed_mm)
                        if min_d2 >= min_spacing_sq:
                            spaced.append((cell, min_d2))
                    if not spaced:
                        break
                    best_cell = max(spaced, key=lambda item: (min(depth[item[0]], 2), item[1]))[0]

                vx, vy = router.to_mm(best_cell[0], best_cell[1])
                pass_vias.append(add_via(board, vx, vy, gnd_net))
                placed_mm.append((vx, vy))
                router.mark_via_obstacle(vx, vy, 0.70, gnd_code)

        # Always refill with ISLAND_REMOVAL_MODE_ALWAYS restored so NEVER islands never linger.
        board.BuildConnectivity()
        pcbnew.ZONE_FILLER(board).Fill(board.Zones())
        board.BuildConnectivity()

        kept = 0
        pruned = 0
        for via in pass_vias:
            vpos = via.GetPosition()
            connected_layers = sum(
                1 for z in zones_list if z.HitTestFilledArea(z.GetFirstLayer(), vpos)
            )
            if connected_layers < 2:
                board.Delete(via)
                pruned += 1
            else:
                kept += 1
        if pruned > 0:
            board.BuildConnectivity()
            pcbnew.ZONE_FILLER(board).Fill(board.Zones())
            board.BuildConnectivity()

        total_added += kept
        if kept == 0:
            break

    return total_added


def _stitch_disconnected_gnd_islands(
    board: pcbnew.BOARD,
    router: GridRouter,
    footprints: dict[str, pcbnew.FOOTPRINT],
    gnd_net: pcbnew.NETINFO_ITEM,
    zones_list: list[pcbnew.ZONE],
) -> int:
    """Stitch remaining disconnected GND zone islands into the main connected component."""
    if len(zones_list) < 2:
        return 0
    gnd_code = gnd_net.GetNetCode()
    in1_zone = next((z for z in zones_list if z.GetFirstLayer() == pcbnew.In1_Cu), None)
    gnd_anchor_pts = [
        t.GetPosition()
        for t in board.GetTracks()
        if isinstance(t, pcbnew.PCB_VIA) and t.GetNetCode() == gnd_code
    ] + [
        pad.GetPosition()
        for fp in footprints.values()
        for pad in fp.Pads()
        if pad.GetNetCode() == gnd_code and pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH
    ]
    outlines: dict[tuple[int, int], tuple[pcbnew.SHAPE_POLY_SET, pcbnew.BOX2I]] = {}
    for z in zones_list:
        ly_id = z.GetFirstLayer()
        polys = z.GetFilledPolysList(ly_id)
        for idx_o in range(polys.OutlineCount()):
            o = polys.Outline(idx_o)
            ps = pcbnew.SHAPE_POLY_SET()
            ps.AddOutline(o)
            outlines[(ly_id, idx_o)] = (ps, o.BBox())

    adj: dict[tuple[int, int], set[tuple[int, int]]] = {k: set() for k in outlines}
    node_hits: dict[tuple[int, int], int] = {k: 0 for k in outlines}
    for pt_v in gnd_anchor_pts:
        hit_nodes = [k for k, (ps, _) in outlines.items() if ps.Contains(pt_v)]
        for a_n in hit_nodes:
            node_hits[a_n] += 1
            for b_n in hit_nodes:
                if a_n != b_n:
                    adj[a_n].add(b_n)

    main_comp: set[tuple[int, int]] = set()
    if outlines:
        root_node = max(
            outlines,
            key=lambda k: (
                node_hits[k],
                pcbnew.ToMM(outlines[k][1].GetWidth()) * pcbnew.ToMM(outlines[k][1].GetHeight()),
            ),
        )
        q_m: deque[tuple[int, int]] = deque([root_node])
        main_comp.add(root_node)
        while q_m:
            cur_n = q_m.popleft()
            for nb_n in adj[cur_n]:
                if nb_n not in main_comp:
                    main_comp.add(nb_n)
                    q_m.append(nb_n)

    added_island_vias = 0
    for _pass in range(3):
        progressed = False
        for (ly_id, idx_o), (ps, bb) in outlines.items():
            if (ly_id, idx_o) in main_comp or ly_id == pcbnew.In1_Cu:
                continue
            if in1_zone is not None:
                opp_ly = pcbnew.In1_Cu
            elif ly_id == pcbnew.F_Cu:
                opp_ly = pcbnew.B_Cu
            elif ly_id == pcbnew.B_Cu:
                opp_ly = pcbnew.F_Cu
            else:
                continue
            opp_main_ps = [
                ops
                for (oly, oidx), (ops, _obb) in outlines.items()
                if oly == opp_ly and (oly, oidx) in main_comp
            ]
            if not opp_main_ps:
                continue
            cx_bb = pcbnew.ToMM(bb.GetCenter().x)
            cy_bb = pcbnew.ToMM(bb.GetCenter().y)
            bx0_g = max(2, math.floor((pcbnew.ToMM(bb.GetLeft()) - router.x0) / router.step))
            bx1_g = min(
                router.nx - 3,
                math.ceil((pcbnew.ToMM(bb.GetRight()) - router.x0) / router.step),
            )
            by0_g = max(2, math.floor((pcbnew.ToMM(bb.GetTop()) - router.y0) / router.step))
            by1_g = min(
                router.ny - 3,
                math.ceil((pcbnew.ToMM(bb.GetBottom()) - router.y0) / router.step),
            )
            cands: list[tuple[float, int, int]] = []
            for gy_i in range(by0_g, by1_g + 1):
                vm = router.y0 + gy_i * router.step
                for gx_i in range(bx0_g, bx1_g + 1):
                    um = router.x0 + gx_i * router.step
                    pt_c = pcbnew.VECTOR2I(pcbnew.FromMM(um), pcbnew.FromMM(vm))
                    if ps.Contains(pt_c) and router.can_place_via(gx_i, gy_i, gnd_code):
                        cands.append(((um - cx_bb) ** 2 + (vm - cy_bb) ** 2, gx_i, gy_i))
            cands.sort()
            for _, gx_i, gy_i in cands:
                vx, vy = router.to_mm(gx_i, gy_i)
                pt_c = pcbnew.VECTOR2I(pcbnew.FromMM(vx), pcbnew.FromMM(vy))
                if any(ops.Contains(pt_c) for ops in opp_main_ps):
                    add_via(board, vx, vy, gnd_net)
                    router.mark_via_obstacle(vx, vy, 0.70, gnd_code)
                    added_island_vias += 1
                    progressed = True
                    q_add: deque[tuple[int, int]] = deque([(ly_id, idx_o)])
                    main_comp.add((ly_id, idx_o))
                    while q_add:
                        cur_a = q_add.popleft()
                        for nb_a in adj[cur_a]:
                            if nb_a not in main_comp:
                                main_comp.add(nb_a)
                                q_add.append(nb_a)
                    break
        if not progressed:
            break
    if added_island_vias > 0:
        board.BuildConnectivity()
        pcbnew.ZONE_FILLER(board).Fill(board.Zones())
        board.BuildConnectivity()
    return added_island_vias


def _fix_starved_pth_thermals(
    board: pcbnew.BOARD,
    footprints: dict[str, pcbnew.FOOTPRINT],
    gnd_net: pcbnew.NETINFO_ITEM,
    zones_list: list[pcbnew.ZONE],
) -> list[str]:
    """Upgrade pinched PTH GND pads with <2 thermal spokes on any zone polygon to solid."""
    if not hasattr(pcbnew, "ZONE_CONNECTION_FULL"):
        return []
    gnd_code = gnd_net.GetNetCode()
    outer_zones = [z for z in zones_list if z.GetFirstLayer() in (pcbnew.F_Cu, pcbnew.B_Cu)]
    if not outer_zones:
        return []

    layer_polys: dict[int, list[pcbnew.SHAPE_POLY_SET]] = {}
    for z in outer_zones:
        ly_id = z.GetFirstLayer()
        polys = z.GetFilledPolysList(ly_id)
        ps_list: list[pcbnew.SHAPE_POLY_SET] = []
        for idx_o in range(polys.OutlineCount()):
            ps = pcbnew.SHAPE_POLY_SET()
            ps.AddOutline(polys.Outline(idx_o))
            ps_list.append(ps)
        layer_polys[ly_id] = ps_list

    upgraded: list[str] = []
    for ref, fp in sorted(footprints.items()):
        for pad in fp.Pads():
            if (
                pad.GetNetCode() != gnd_code
                or pad.GetAttribute() != pcbnew.PAD_ATTRIB_PTH
                or not hasattr(pad, "SetLocalZoneConnection")
            ):
                continue
            pos = pad.GetPosition()
            bb = pad.GetBoundingBox()
            rx = bb.GetWidth() // 2 + pcbnew.FromMM(0.32)
            ry = bb.GetHeight() // 2 + pcbnew.FromMM(0.32)
            probe_pts = (
                pcbnew.VECTOR2I(pos.x + rx, pos.y),
                pcbnew.VECTOR2I(pos.x - rx, pos.y),
                pcbnew.VECTOR2I(pos.x, pos.y + ry),
                pcbnew.VECTOR2I(pos.x, pos.y - ry),
            )
            starved = False
            for ps_list in layer_polys.values():
                poly_spokes: dict[int, int] = {}
                for pt in probe_pts:
                    for p_idx, ps in enumerate(ps_list):
                        if ps.Contains(pt):
                            poly_spokes[p_idx] = poly_spokes.get(p_idx, 0) + 1
                            break
                if any(cnt < 2 for cnt in poly_spokes.values()):
                    starved = True
                    break
            if starved:
                pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
                upgraded.append(f"{ref}.{pad.GetNumber()}")

    if upgraded:
        board.BuildConnectivity()
        pcbnew.ZONE_FILLER(board).Fill(board.Zones())
        board.BuildConnectivity()
    return upgraded


def stitch_and_pour_gnd_zones(
    board: pcbnew.BOARD,
    router: GridRouter,
    footprints: dict[str, pcbnew.FOOTPRINT],
    net_items: dict[str, pcbnew.NETINFO_ITEM],
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    *,
    qr_rects: Sequence[tuple[int, float, float, float, float]] = (),
    edge_clearance: float = 0.40,
    clearance: float = 0.20,
    stitch_grid_mm: float = 9.0,
    min_island_area_mm2: float = 6.0,
    enable_teardrops: bool = True,
) -> None:
    """Place stitching vias, pour GND zones, stitch isolated islands, and add teardrops."""
    gnd_net = net_items.get("GND")
    if gnd_net is not None:
        gnd_code = gnd_net.GetNetCode()
        eff_stitch_mm = (
            min(stitch_grid_mm, 5.0) if board.GetCopperLayerCount() >= 4 else stitch_grid_mm
        )
        gx_step = max(4, round(eff_stitch_mm / router.step))
        stitched_vias: list[pcbnew.PCB_VIA] = []
        for gy in range(8, router.ny - 8, gx_step):
            for gx in range(8, router.nx - 8, gx_step):
                if router.can_place_via(gx, gy, gnd_code):
                    vx, vy = router.to_mm(gx, gy)
                    stitched_vias.append(add_via(board, vx, vy, gnd_net))
                    router.mark_via_obstacle(vx, vy, 0.70, gnd_code)

        if qr_rects:
            add_copper_keepout_zones(board, qr_rects)

        pour_gnd_zones(
            board, gnd_net, x0, y0, x1, y1, edge_clearance=edge_clearance, clearance=clearance
        )
        zones_list = [z for z in board.Zones() if not z.GetIsRuleArea()]
        removed_dangling = 0
        for via in stitched_vias:
            vpos = via.GetPosition()
            connected_layers = sum(
                1 for z in zones_list if z.HitTestFilledArea(z.GetFirstLayer(), vpos)
            )
            if connected_layers < 2:
                board.Delete(via)
                removed_dangling += 1
        if removed_dangling > 0:
            board.BuildConnectivity()
            pcbnew.ZONE_FILLER(board).Fill(board.Zones())
            board.BuildConnectivity()
            zones_list = [z for z in board.Zones() if not z.GetIsRuleArea()]

        if len(zones_list) >= 2:
            added_island_vias = _stitch_disconnected_gnd_islands(
                board, router, footprints, gnd_net, zones_list
            )
            if added_island_vias > 0:
                print(
                    f"  Added {added_island_vias} targeted GND island stitching via(s).",
                    flush=True,
                )

            added_pocket_vias = _stitch_removed_gnd_pockets(
                board,
                router,
                gnd_net,
                zones_list,
                min_island_area_mm2=min_island_area_mm2,
            )
            if added_pocket_vias > 0:
                print(
                    f"  Added {added_pocket_vias} GND pocket stitching via(s) "
                    f"(threshold >= {min_island_area_mm2:.1f} mm^2).",
                    flush=True,
                )
                post_island_vias = _stitch_disconnected_gnd_islands(
                    board, router, footprints, gnd_net, zones_list
                )
                if post_island_vias > 0:
                    print(
                        f"  Added {post_island_vias} post-pocket GND island stitching via(s).",
                        flush=True,
                    )

            upgraded_pads = _fix_starved_pth_thermals(board, footprints, gnd_net, zones_list)
            if upgraded_pads:
                print(
                    f"  Upgraded {len(upgraded_pads)} pinched PTH GND pad(s) to solid "
                    f"zone connection: {', '.join(upgraded_pads)}.",
                    flush=True,
                )

    if enable_teardrops:
        td_pth, td_vias = enable_pth_and_via_teardrops(board)
        print(
            f"  Enabled KiCad teardrops on {td_pth} PTH pad(s) and {td_vias} via(s) "
            "(SMD pads off).",
            flush=True,
        )

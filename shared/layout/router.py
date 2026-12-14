"""Board-level PCB routing orchestration and rip-up/reroute driver (Python 3.9 compatible)."""

from __future__ import annotations

import math
import time
from collections.abc import Sequence
from dataclasses import dataclass

import pcbnew

from .astar import GridRouter, _merge_collinear_path, _voice_group
from .fillet import fillet_board_tracks
from .grid import (
    OccupancyGrid,
    _wide_clearance_offsets,
    extract_keepout_circles,
    extract_pad_geometry,
)
from .zones import (
    add_copper_keepout_zones,
    add_track,
    add_via,
    pour_gnd_zones,
    stitch_and_pour_gnd_zones,
)

__all__ = [
    "GridRouter",
    "OccupancyGrid",
    "add_copper_keepout_zones",
    "add_track",
    "add_via",
    "extract_keepout_circles",
    "extract_pad_geometry",
    "pour_gnd_zones",
    "route_and_pour_board",
]


@dataclass
class _GridSetup:
    router: GridRouter
    routing_pcb_layers: tuple[int, ...]
    n_ly: int
    net_pads: dict[str, list[tuple[str, str, float, float, set[int]]]]
    cdec_gnd_pads: list[tuple[int, float, float]]
    priority_gnd_pads: list[tuple[int, float, float]]
    deferred_gnd_pads: list[tuple[int, float, float]]
    smd_ic_pad_coords: list[tuple[float, float]]
    ic_gnd_pad_keys: set[tuple[float, float]]
    cap_gnd_pad_keys: set[tuple[float, float]]
    pre_routed_pairs: dict[str, list[tuple[tuple[int, int], tuple[int, int]]]]
    all_power_nets: set[str]
    ic_nets: set[str]
    ic_cap_dist: dict[str, float]


def _setup_routing_grid(
    board: pcbnew.BOARD,
    footprints: dict[str, pcbnew.FOOTPRINT],
    net_items: dict[str, pcbnew.NETINFO_ITEM],
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    *,
    qr_rects: Sequence[tuple[int, float, float, float, float]],
    power_nets: tuple[str, ...],
    power_width: float,
    entry_power_nets: tuple[str, ...],
    entry_power_width: float,
    signal_width: float,
    edge_clearance: float,
    clearance: float,
) -> _GridSetup:
    """Build GridRouter occupancy state, pad boxes, keepouts, and IC escape stubs."""
    copper_layers = board.GetCopperLayerCount()
    routing_pcb_layers: tuple[int, ...] = (
        (pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In2_Cu)
        if copper_layers >= 4
        else (pcbnew.F_Cu, pcbnew.B_Cu)
    )
    n_ly = len(routing_pcb_layers)
    router = GridRouter(
        x0,
        y0,
        x1,
        y1,
        step=0.25,
        edge_clearance=edge_clearance,
        track_width=signal_width,
        clearance=clearance,
        num_layers=n_ly,
    )

    for layer_id, cx, cy, radius in extract_keepout_circles(footprints, routing_pcb_layers):
        router.mark_static_circle(layer_id, cx, cy, radius + 0.25, block_via=True)

    for layer_id, qx0, qy0, qx1, qy1 in qr_rects:
        router.mark_static_rect(layer_id, qx0, qy0, qx1, qy1, margin=0.50, block_via=True)

    net_pads: dict[str, list[tuple[str, str, float, float, set[int]]]] = {}
    cdec_gnd_pads: list[tuple[int, float, float]] = []
    priority_gnd_pads: list[tuple[int, float, float]] = []
    deferred_gnd_pads: list[tuple[int, float, float]] = []
    smd_ic_pad_coords: list[tuple[float, float]] = []
    ic_gnd_pad_keys: set[tuple[float, float]] = set()
    cap_gnd_pad_keys: set[tuple[float, float]] = set()

    for ref, fp in footprints.items():
        pads_in_fp = list(fp.Pads())
        is_smd_ic = len(pads_in_fp) >= 8 and not any(
            (0 in extract_pad_geometry(p, routing_pcb_layers)[6])
            and (1 in extract_pad_geometry(p, routing_pcb_layers)[6])
            for p in pads_in_fp
        )
        is_smd_cap = (
            ref.startswith("C") or ("_" in ref and ref.split("_", 1)[1].startswith("C"))
        ) and len(pads_in_fp) == 2
        is_ic_or_cap = len(pads_in_fp) >= 8 or is_smd_cap
        for pad in pads_in_fp:
            ncode = pad.GetNetCode()
            nname = pad.GetNetname()
            cx, cy, px0, py0, px1, py1, layers = extract_pad_geometry(pad, routing_pcb_layers)
            is_tht = (0 in layers) and (1 in layers)
            if is_smd_ic:
                smd_ic_pad_coords.append((cx, cy))
                if nname == "GND" and 1 in layers:
                    ic_gnd_pad_keys.add((round(cx, 2), round(cy, 2)))
            elif is_smd_cap and not is_tht and nname == "GND" and 1 in layers:
                cap_gnd_pad_keys.add((round(cx, 2), round(cy, 2)))
            margin_sig = 0.45 if is_tht else 0.33
            margin_pwr = (
                max(0.50, power_width * 0.5 + clearance + 0.08)
                if is_tht
                else max(0.39, power_width * 0.5 + clearance + 0.03)
            )
            margin_entry = max(
                margin_pwr,
                entry_power_width * 0.5 + clearance + (0.08 if is_tht else 0.05),
            )
            for layer in layers:
                router.mark_pad_box(layer, px0, py0, px1, py1, margin_sig, ncode)
                router.mark_pad_box(layer, px0, py0, px1, py1, margin_pwr, ncode, power=True)
                router.mark_pad_box(layer, px0, py0, px1, py1, margin_entry, ncode, entry=True)
            if is_tht:
                gx, gy = router.to_grid(cx, cy)
                drill_mm = max(
                    pcbnew.ToMM(pad.GetDrillSize().x),
                    pcbnew.ToMM(pad.GetDrillSize().y),
                )
                r_hole = max(max(px1 - px0, py1 - py0) * 0.5 + 0.30, drill_mm * 0.5 + 0.65)
                router.mark_via_block_circle(cx, cy, r_hole)
                if ncode > 0:
                    router.tht_pad_grid[(gx, gy)] = ncode
                else:
                    for ly in range(n_ly):
                        router.mark_static_circle(ly, cx, cy, r_hole, block_via=True)
            else:
                router.mark_smd_via_block(px0, py0, px1, py1, margin=0.32)
                if nname == "GND" and 1 in layers:
                    if ref.startswith("C_DEC_"):
                        cdec_gnd_pads.append((ncode, cx, cy))
                    elif is_ic_or_cap:
                        priority_gnd_pads.append((ncode, cx, cy))
                    else:
                        deferred_gnd_pads.append((ncode, cx, cy))

            if nname and nname != "GND":
                net_pads.setdefault(nname, []).append((ref, pad.GetNumber(), cx, cy, layers))

    for fp in board.GetFootprints():
        ref = fp.GetReference().strip()
        if ref in footprints:
            continue
        for pad in fp.Pads():
            cx, cy, px0, py0, px1, py1, layers = extract_pad_geometry(pad, routing_pcb_layers)
            is_tht = (0 in layers) and (1 in layers)
            if is_tht:
                radius = max(px1 - px0, py1 - py0) * 0.5 + 0.55
                for ly in range(n_ly):
                    router.mark_static_circle(ly, cx, cy, radius, block_via=True)
            else:
                radius = max(1.50, max(px1 - px0, py1 - py0) * 0.5 + 0.50)
                for layer in layers:
                    router.mark_static_circle(layer, cx, cy, radius, block_via=True)

    # Reserve outward escape stubs for dense multi-pin SMD ICs (>= 8 pads)
    # and pre-route adjacent SMD decoupling caps to matching IC power pins.
    ic_pads: list[tuple[str, pcbnew.PAD, float, float, float, float, float, float]] = []
    pre_routed_pairs: dict[str, list[tuple[tuple[int, int], tuple[int, int]]]] = {}
    decoupling_caps = [
        (ref, fp)
        for ref, fp in footprints.items()
        if (ref.startswith("C") or ("_" in ref and ref.split("_", 1)[1].startswith("C")))
        and len(list(fp.Pads())) == 2
        and all(
            not ((0 in extract_pad_geometry(p)[6]) and (1 in extract_pad_geometry(p)[6]))
            for p in fp.Pads()
        )
    ]

    for ref, fp in footprints.items():
        pads_list = list(fp.Pads())
        if len(pads_list) < 8:
            continue
        if any(
            (0 in extract_pad_geometry(p)[6]) and (1 in extract_pad_geometry(p)[6])
            for p in pads_list
        ):
            continue
        ic_cx = sum(pcbnew.ToMM(p.GetPosition().x) for p in pads_list) / len(pads_list)
        ic_cy = sum(pcbnew.ToMM(p.GetPosition().y) for p in pads_list) / len(pads_list)
        for pad in sorted(pads_list, key=lambda p: 0 if p.GetNetname() in power_nets else 1):
            nname = pad.GetNetname()
            ncode = pad.GetNetCode()
            if not nname:
                continue
            cx, cy, px0, py0, px1, py1, _ = extract_pad_geometry(pad)
            if nname != "GND":
                ic_pads.append((ref, pad, cx, cy, px0, py0, px1, py1))
            if nname in power_nets:
                best_cap_pad = None
                best_dist = 4.5
                for _, cap_fp in decoupling_caps:
                    for cpad in cap_fp.Pads():
                        if cpad.GetNetname() == nname:
                            ccx = pcbnew.ToMM(cpad.GetPosition().x)
                            ccy = pcbnew.ToMM(cpad.GetPosition().y)
                            d = math.hypot(ccx - cx, ccy - cy)
                            if d < best_dist:
                                gx_a, gy_a = router.to_grid(cx, cy)
                                gx_b, gy_b = router.to_grid(ccx, ccy)
                                if router.line_passable(1, gx_a, gy_a, gx_b, gy_b, ncode):
                                    best_dist = d
                                    best_cap_pad = (ccx, ccy)
                if best_cap_pad is not None:
                    ccx, ccy = best_cap_pad
                    add_track(board, pcbnew.B_Cu, cx, cy, ccx, ccy, power_width, net_items[nname])
                    router.mark_segment(
                        1,
                        cx,
                        cy,
                        ccx,
                        ccy,
                        power_width,
                        ncode,
                        other_half_width=power_width * 0.5,
                    )
                    if nname in net_pads:
                        net_pads[nname] = [
                            item
                            for item in net_pads[nname]
                            if not (item[0] == ref and item[1] == pad.GetNumber())
                        ]
                    continue

            dx_c = cx - ic_cx
            dy_c = cy - ic_cy
            if (py1 - py0) >= (px1 - px0):
                ey = (py0 - 0.55) if dy_c < 0 else (py1 + 0.55)
                ex = cx
            else:
                ex = (px0 - 0.55) if dx_c < 0 else (px1 + 0.55)
                ey = cy
            gx, gy = router.to_grid(cx, cy)
            egx, egy = router.to_grid(ex, ey)
            sx, sy = router.to_mm(egx, egy)
            if (gx, gy) != (egx, egy) and router.line_passable(1, gx, gy, egx, egy, ncode):
                if nname in entry_power_nets:
                    w_stub = entry_power_width
                elif nname in power_nets:
                    w_stub = power_width
                else:
                    w_stub = signal_width
                add_track(board, pcbnew.B_Cu, cx, cy, sx, sy, w_stub, net_items[nname])
                stub_other = max(w_stub, power_width) * 0.5
                router.mark_segment(1, cx, cy, sx, sy, w_stub, ncode, other_half_width=stub_other)
                if nname == "GND":
                    priority_gnd_pads = [
                        (nc, sx, sy)
                        if (nc == ncode and abs(px_p - cx) < 0.01 and abs(py_p - cy) < 0.01)
                        else (nc, px_p, py_p)
                        for nc, px_p, py_p in priority_gnd_pads
                    ]
                elif len(net_pads.get(nname, [])) >= 2:
                    net_pads[nname] = [
                        (ref, pad.GetNumber(), sx, sy, {1})
                        if (item[0] == ref and item[1] == pad.GetNumber())
                        else item
                        for item in net_pads[nname]
                    ]
                else:
                    pre_routed_pairs.setdefault(nname, []).append(((gx, gy), (egx, egy)))
                    if nname in net_pads:
                        net_pads[nname].append((ref, pad.GetNumber(), sx, sy, {1}))

    all_power_nets = set(power_nets) | set(entry_power_nets)
    ic_nets = {pad.GetNetname() for _, pad, *_ in ic_pads if pad.GetNetname() not in all_power_nets}
    ic_cap_dist: dict[str, float] = {}
    for _, pad, cx, cy, *_ in ic_pads:
        nname = pad.GetNetname()
        if nname not in ic_nets:
            continue
        best_d = ic_cap_dist.get(nname, 1e9)
        for _, cap_fp in decoupling_caps:
            for cpad in cap_fp.Pads():
                d = math.hypot(
                    pcbnew.ToMM(cpad.GetPosition().x) - cx,
                    pcbnew.ToMM(cpad.GetPosition().y) - cy,
                )
                if d < best_d:
                    best_d = d
        ic_cap_dist[nname] = best_d

    return _GridSetup(
        router=router,
        routing_pcb_layers=routing_pcb_layers,
        n_ly=n_ly,
        net_pads=net_pads,
        cdec_gnd_pads=cdec_gnd_pads,
        priority_gnd_pads=priority_gnd_pads,
        deferred_gnd_pads=deferred_gnd_pads,
        smd_ic_pad_coords=smd_ic_pad_coords,
        ic_gnd_pad_keys=ic_gnd_pad_keys,
        cap_gnd_pad_keys=cap_gnd_pad_keys,
        pre_routed_pairs=pre_routed_pairs,
        all_power_nets=all_power_nets,
        ic_nets=ic_nets,
        ic_cap_dist=ic_cap_dist,
    )


def _link_smd_gnd_pads(
    board: pcbnew.BOARD,
    router: GridRouter,
    gnd_net: pcbnew.NETINFO_ITEM | None,
    gnd_anchors: set[tuple[int, int]],
    pads_to_link: Sequence[tuple[int, float, float]],
    power_width: float,
    max_steps: int,
    max_visited: int,
) -> tuple[int, list[tuple[int, float, float]]]:
    """Connect B.Cu SMD GND pads to nearby GND anchors or vias via bounded BFS."""
    from collections import deque

    if gnd_net is None or not pads_to_link:
        return (0, [])
    gnd_code = gnd_net.GetNetCode()
    bfs_dirs = (
        (1, 0),
        (-1, 0),
        (0, 1),
        (0, -1),
        (1, 1),
        (1, -1),
        (-1, 1),
        (-1, -1),
    )
    linked = 0
    unlinked: list[tuple[int, float, float]] = []
    for ncode_g, px, py in pads_to_link:
        pgx, pgy = router.to_grid(px, py)
        q: deque[tuple[int, int, int]] = deque([(pgx, pgy, 0)])
        parent_g: dict[tuple[int, int], tuple[int, int] | None] = {(pgx, pgy): None}
        found_via: tuple[int, int] | None = None
        found_existing: tuple[int, int] | None = None
        visited = 0
        while q and visited < max_visited:
            cx_g, cy_g, dist_s = q.popleft()
            visited += 1
            if (cx_g, cy_g) != (pgx, pgy):
                if (cx_g, cy_g) in gnd_anchors:
                    found_existing = (cx_g, cy_g)
                    break
                if (
                    2 <= cx_g < router.nx - 2
                    and 2 <= cy_g < router.ny - 2
                    and router.can_place_via(cx_g, cy_g, gnd_code)
                ):
                    found_via = (cx_g, cy_g)
                    break
            if dist_s >= max_steps:
                continue
            for dx, dy in bfs_dirs:
                nx_g, ny_g = cx_g + dx, cy_g + dy
                if (nx_g, ny_g) in parent_g:
                    continue
                if not router.is_passable(1, nx_g, ny_g, gnd_code):
                    continue
                if (
                    dx != 0
                    and dy != 0
                    and (
                        not router.is_passable(1, cx_g + dx, cy_g, gnd_code)
                        or not router.is_passable(1, cx_g, cy_g + dy, gnd_code)
                    )
                ):
                    continue
                parent_g[(nx_g, ny_g)] = (cx_g, cy_g)
                q.append((nx_g, ny_g, dist_s + 1))

        target_cell = found_via or found_existing
        if target_cell is None:
            unlinked.append((ncode_g, px, py))
            continue
        raw_pts: list[tuple[int, int, int]] = []
        cur_c: tuple[int, int] | None = target_cell
        while cur_c is not None:
            raw_pts.append((1, cur_c[0], cur_c[1]))
            cur_c = parent_g[cur_c]
        raw_pts.reverse()
        merged_g = _merge_collinear_path(raw_pts)
        _, x0_g, y0_g = merged_g[0]
        sx0, sy0 = router.to_mm(x0_g, y0_g)
        if math.hypot(px - sx0, py - sy0) > 0.01:
            add_track(board, pcbnew.B_Cu, px, py, sx0, sy0, 0.25, gnd_net)
            router.mark_segment(1, px, py, sx0, sy0, power_width, gnd_code)
        for idx_g in range(len(merged_g) - 1):
            _, ax_g, ay_g = merged_g[idx_g]
            _, bx_g, by_g = merged_g[idx_g + 1]
            ax_m, ay_m = router.to_mm(ax_g, ay_g)
            bx_m, by_m = router.to_mm(bx_g, by_g)
            add_track(board, pcbnew.B_Cu, ax_m, ay_m, bx_m, by_m, 0.25, gnd_net)
            router.mark_segment(1, ax_m, ay_m, bx_m, by_m, power_width, gnd_code)
        for _, gx_m, gy_m in raw_pts[1:]:
            gnd_anchors.add((gx_m, gy_m))
        if found_via is not None:
            vx, vy = router.to_mm(found_via[0], found_via[1])
            add_via(board, vx, vy, gnd_net)
            router.mark_via_obstacle(vx, vy, 0.72, gnd_code)
        linked += 1
    return (linked, unlinked)


def _prelink_gnd_pads(
    board: pcbnew.BOARD,
    setup: _GridSetup,
    gnd_net: pcbnew.NETINFO_ITEM | None,
    power_width: float,
    forced_prelink_gnd_pads: Sequence[tuple[int, float, float]],
) -> tuple[list[tuple[int, float, float]], set[tuple[int, int]]]:
    """Pre-link high-priority B.Cu SMD GND pads before general signal routing."""
    router = setup.router
    gnd_anchors: set[tuple[int, int]] = set()
    if gnd_net is not None:
        gnd_code = gnd_net.GetNetCode()
        gnd_anchors = {gp for gp, nc in router.tht_pad_grid.items() if nc == gnd_code}

    remaining_gnd_pads: list[tuple[int, float, float]] = [
        *setup.cdec_gnd_pads,
        *setup.priority_gnd_pads,
        *setup.deferred_gnd_pads,
    ]
    if setup.n_ly == 2 and gnd_net is not None and remaining_gnd_pads:
        forced_keys = {(round(px, 2), round(py, 2)) for _, px, py in forced_prelink_gnd_pads}
        prelink_2l: list[tuple[int, float, float]] = []
        other_2l: list[tuple[int, float, float]] = []
        for item in remaining_gnd_pads:
            _, px_g, py_g = item
            key = (round(px_g, 2), round(py_g, 2))
            is_near_ic_cap = key in setup.cap_gnd_pad_keys and any(
                math.hypot(px_g - icx, py_g - icy) <= 5.0 for icx, icy in setup.smd_ic_pad_coords
            )
            if key in setup.ic_gnd_pad_keys or is_near_ic_cap or key in forced_keys:
                prelink_2l.append(item)
            else:
                other_2l.append(item)
        if prelink_2l:
            pre_2l, failed_pre_2l = _link_smd_gnd_pads(
                board,
                router,
                gnd_net,
                gnd_anchors,
                prelink_2l,
                power_width,
                max_steps=20,
                max_visited=2500,
            )
            print(
                f"  Pre-linked {pre_2l}/{len(prelink_2l)} 2-layer IC/forced B.Cu SMD GND pads"
                " via local BFS.",
                flush=True,
            )
            remaining_gnd_pads = [*failed_pre_2l, *other_2l]
    if setup.n_ly >= 3 and gnd_net is not None:
        gnd_code = gnd_net.GetNetCode()
        radial_dirs = (
            (1, 0),
            (-1, 0),
            (0, 1),
            (0, -1),
            (1, 1),
            (1, -1),
            (-1, 1),
            (-1, -1),
        )
        cdec_fallback: list[tuple[int, float, float]] = []
        cdec_linked = 0
        for ncode_g, px_g, py_g in setup.cdec_gnd_pads:
            pgx, pgy = router.to_grid(px_g, py_g)
            placed_cdec = False
            for r in range(4, 11):
                for dx, dy in radial_dirs:
                    vgx, vgy = pgx + dx * r, pgy + dy * r
                    if (
                        2 <= vgx < router.nx - 2
                        and 2 <= vgy < router.ny - 2
                        and router.can_place_via(vgx, vgy, gnd_code)
                        and router.line_passable(1, pgx, pgy, vgx, vgy, gnd_code)
                    ):
                        vx, vy = router.to_mm(vgx, vgy)
                        add_via(board, vx, vy, gnd_net)
                        add_track(board, pcbnew.B_Cu, px_g, py_g, vx, vy, 0.25, gnd_net)
                        router.mark_via_obstacle(vx, vy, 0.72, gnd_code)
                        router.mark_segment(1, px_g, py_g, vx, vy, power_width, gnd_code)
                        gnd_anchors.add((vgx, vgy))
                        cdec_linked += 1
                        placed_cdec = True
                        break
                if placed_cdec:
                    break
            if not placed_cdec:
                cdec_fallback.append((ncode_g, px_g, py_g))

        pre_queue = [*cdec_fallback, *setup.priority_gnd_pads, *setup.deferred_gnd_pads]
        pre_linked, remaining_gnd_pads = _link_smd_gnd_pads(
            board,
            router,
            gnd_net,
            gnd_anchors,
            pre_queue,
            power_width,
            max_steps=28,
            max_visited=2500,
        )
        tot_gnd = (
            len(setup.cdec_gnd_pads) + len(setup.priority_gnd_pads) + len(setup.deferred_gnd_pads)
        )
        print(
            f"  Pre-linked {cdec_linked + pre_linked}/{tot_gnd} B.Cu SMD GND pads via local BFS.",
            flush=True,
        )

    return remaining_gnd_pads, gnd_anchors


def _attempt_route(
    board: pcbnew.BOARD,
    footprints: dict[str, pcbnew.FOOTPRINT],
    net_items: dict[str, pcbnew.NETINFO_ITEM],
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    *,
    qr_rects: Sequence[tuple[int, float, float, float, float]],
    power_nets: tuple[str, ...],
    power_width: float,
    entry_power_nets: tuple[str, ...],
    entry_power_width: float,
    signal_width: float,
    edge_clearance: float,
    clearance: float,
    promoted_nets: list[str],
    max_expansions: int = 0,
    initial_cell_penalty: dict[tuple[int, int], float] | None = None,
    forced_prelink_gnd_pads: Sequence[tuple[int, float, float]] = (),
) -> tuple[
    GridRouter,
    str | None,
    str,
    dict[tuple[int, int], float],
    list[tuple[int, float, float]],
]:
    """Run one routing attempt; return (router, failed_net, error_msg, cell_penalty, unlinked)."""
    setup = _setup_routing_grid(
        board,
        footprints,
        net_items,
        x0,
        y0,
        x1,
        y1,
        qr_rects=qr_rects,
        power_nets=power_nets,
        power_width=power_width,
        entry_power_nets=entry_power_nets,
        entry_power_width=entry_power_width,
        signal_width=signal_width,
        edge_clearance=edge_clearance,
        clearance=clearance,
    )
    router = setup.router
    routing_pcb_layers = setup.routing_pcb_layers
    n_ly = setup.n_ly
    net_pads = setup.net_pads
    all_power_nets = setup.all_power_nets
    ic_nets = setup.ic_nets
    ic_cap_dist = setup.ic_cap_dist
    pre_routed_pairs = setup.pre_routed_pairs

    gnd_net = net_items.get("GND")
    promoted_rank = {name: idx for idx, name in enumerate(promoted_nets)}

    def _net_sort_key(name: str) -> tuple[int, int, float, str]:
        pts = net_pads[name]
        xs = [p[2] for p in pts]
        ys = [p[3] for p in pts]
        span = (max(xs) - min(xs)) + (max(ys) - min(ys))
        if name in promoted_rank:
            return (-1, -3, float(promoted_rank[name]), name)
        vg = _voice_group(name)
        if n_ly >= 3:
            if name not in all_power_nets and span <= 22.0:
                return (vg, -2, span, name)
            if name in ic_nets and span <= 65.0:
                cap_d = round(ic_cap_dist.get(name, 99.0), 1)
                return (vg, -1, cap_d * 100.0 + span, name)
            if name in entry_power_nets:
                return (vg, 1, span, name)
            if name in power_nets:
                return (vg, 1, span, name)
            return (vg, 0, span, name)
        if name in entry_power_nets:
            return (vg, -3, span, name)
        if name in all_power_nets:
            return (vg, -2, span, name)
        if name in ic_nets and span <= 65.0:
            cap_d = round(ic_cap_dist.get(name, 99.0), 1)
            return (vg, -1, cap_d * 100.0 + span, name)
        return (vg, 1, span, name)

    remaining_gnd_pads, gnd_anchors = _prelink_gnd_pads(
        board, setup, gnd_net, power_width, forced_prelink_gnd_pads
    )

    base_owner = [router.owner[ly].copy() for ly in range(n_ly)]
    base_via_block = bytearray(router.via_block)

    routed_net_data: dict[
        str,
        tuple[
            int,
            float,
            list[list[tuple[int, int, int]]],
            set[int],
            set[tuple[int, int, int]],
            list[tuple[float, float, set[int], tuple[int, int]]],
        ],
    ] = {}
    net_marks: dict[str, tuple[int, list[set[int]], set[int]]] = {}
    pending = sorted(net_pads, key=_net_sort_key)
    ripup_counts: dict[int, int] = {}
    boost_nets: dict[str, int] = {}
    seed_override: dict[str, int] = {}
    accepted_probe_edge: dict[str, list[tuple[int, int, int]]] = {}
    pair_hits: dict[tuple[str, tuple[str, ...]], int] = {}
    cell_penalty: dict[tuple[int, int], float] = (
        dict(initial_cell_penalty) if initial_cell_penalty else {}
    )
    total_ripups = 0
    max_ripups = 600
    max_net_ripups = 16

    dyn_l: list[dict[int, set[int]]] = [{} for _ in range(n_ly)]
    dyn_via: dict[int, int] = {}

    def _sync_owner(layer: int, idx_c: int) -> None:
        base = base_owner[layer][idx_c]
        s = dyn_l[layer].get(idx_c)
        if not s:
            router.owner[layer][idx_c] = base
        elif len(s) == 1:
            only = next(iter(s))
            router.owner[layer][idx_c] = only if (base == -1 or base == only) else -2
        else:
            router.owner[layer][idx_c] = -2

    def _register_cells(nc: int, new_layers: Sequence[set[int]], new_via: set[int]) -> None:
        for ly in range(n_ly):
            dly = dyn_l[ly]
            for idx_c in new_layers[ly]:
                s = dly.get(idx_c)
                if s is None:
                    dly[idx_c] = {nc}
                else:
                    s.add(nc)
                _sync_owner(ly, idx_c)
        for idx_v in new_via:
            dyn_via[idx_v] = dyn_via.get(idx_v, 0) + 1
            router.via_block[idx_v] = 1

    def _unregister_cells(nc: int, cl_layers: Sequence[set[int]], cvia: set[int]) -> None:
        for ly in range(n_ly):
            dly = dyn_l[ly]
            for idx_c in cl_layers[ly]:
                s = dly.get(idx_c)
                if s is not None:
                    s.discard(nc)
                    if not s:
                        dly.pop(idx_c, None)
                _sync_owner(ly, idx_c)
        for idx_v in cvia:
            cnt = dyn_via.get(idx_v, 0) - 1
            if cnt <= 0:
                dyn_via.pop(idx_v, None)
                router.via_block[idx_v] = base_via_block[idx_v]
            else:
                dyn_via[idx_v] = cnt

    t_start = time.monotonic()
    while pending:
        net_name = pending.pop(0)
        pads = net_pads[net_name]
        if len(pads) < 2:
            continue
        net_item = net_items[net_name]
        ncode = net_item.GetNetCode()
        if net_name in entry_power_nets:
            width = entry_power_width
            pad_tier = 2
            min_edge_cells = math.ceil((edge_clearance + width * 0.5) / router.step)
            other_hw: float | None = max(power_width, entry_power_width) * 0.5
        elif net_name in power_nets:
            width = power_width
            pad_tier = 1
            min_edge_cells = math.ceil((edge_clearance + width * 0.5) / router.step)
            other_hw = power_width * 0.5
        else:
            width = signal_width
            pad_tier = 0
            min_edge_cells = 0
            other_hw = None

        anchors: list[tuple[float, float, set[int], tuple[int, int]]] = []
        for _, _, cx, cy, layers in pads:
            gx, gy = router.to_grid(cx, cy)
            anchors.append((cx, cy, layers, (gx, gy)))

        n_pts = len(anchors)
        parent_uf = list(range(n_pts))

        def _uf_find(idx: int, parent_uf: list[int] = parent_uf) -> int:
            while parent_uf[idx] != idx:
                parent_uf[idx] = parent_uf[parent_uf[idx]]
                idx = parent_uf[idx]
            return idx

        def _uf_union(a: int, b: int, parent_uf: list[int] = parent_uf) -> None:
            ra, rb = _uf_find(a, parent_uf), _uf_find(b, parent_uf)
            if ra != rb:
                parent_uf[rb] = ra

        grid_to_idx: dict[tuple[int, int], list[int]] = {}
        for idx_a, (_, _, _, gp) in enumerate(anchors):
            grid_to_idx.setdefault(gp, []).append(idx_a)
        for _gp, idxs in grid_to_idx.items():
            for other in idxs[1:]:
                _uf_union(idxs[0], other)
        for ga, gb in pre_routed_pairs.get(net_name, []):
            ia_list = grid_to_idx.get(ga, [])
            ib_list = grid_to_idx.get(gb, [])
            if ia_list and ib_list:
                _uf_union(ia_list[0], ib_list[0])

        # Seed Prim tree with closest distinct-UF pair (or anchor 0 if all already united)
        best_seed_u = 0
        best_seed_d = 1e18
        for u in range(n_pts):
            ru = _uf_find(u)
            for v in range(u + 1, n_pts):
                if _uf_find(v) == ru:
                    continue
                d = math.hypot(anchors[u][0] - anchors[v][0], anchors[u][1] - anchors[v][1])
                if d < best_seed_d:
                    best_seed_d = d
                    best_seed_u = u

        all_paths: list[list[tuple[int, int, int]]] = []
        junctions: set[tuple[int, int, int]] = set()
        used_anchors: set[int] = set()
        cur_l: list[set[int]] = [set() for _ in range(n_ly)]
        cur_via: set[int] = set()
        cur_own_vias: set[tuple[int, int]] = set()

        if net_name in seed_override and 0 <= seed_override[net_name] < n_pts:
            best_seed_u = seed_override[net_name]
        seed_root = _uf_find(best_seed_u)
        tree_comp: set[int] = {i for i in range(n_pts) if _uf_find(i) == seed_root}
        connected_cells: set[tuple[int, int, int]] = {
            (ly, anchors[i][3][0], anchors[i][3][1]) for i in tree_comp for ly in anchors[i][2]
        }
        heuristic_pts: list[tuple[int, int]] = [
            (anchors[i][3][0], anchors[i][3][1]) for i in tree_comp
        ]
        failed_edge: (
            tuple[
                int,
                int,
                list[tuple[int, int, int]],
                set[tuple[int, int, int]],
                list[tuple[int, int]],
            ]
            | None
        ) = None

        while len(tree_comp) < n_pts:
            best_d = 1e18
            best_pair = (0, 0)
            for u in tree_comp:
                for v in range(n_pts):
                    if v in tree_comp:
                        continue
                    d = math.hypot(anchors[u][0] - anchors[v][0], anchors[u][1] - anchors[v][1])
                    if d < best_d:
                        best_d = d
                        best_pair = (u, v)
            u_closest, v = best_pair
            _, _, vlayers, (vgx, vgy) = anchors[v]
            v_root = _uf_find(v)
            v_group = {i for i in range(n_pts) if _uf_find(i) == v_root}
            starts = [(ly, vgx, vgy) for ly in sorted(vlayers)]

            if any(s in connected_cells for s in starts):
                used_anchors.update(v_group)
                used_anchors.add(u_closest)
                tree_comp.update(v_group)
                for gi in v_group:
                    for ly in anchors[gi][2]:
                        connected_cells.add((ly, anchors[gi][3][0], anchors[gi][3][1]))
                    heuristic_pts.append((anchors[gi][3][0], anchors[gi][3][1]))
                continue

            if n_ly >= 3:
                if net_name in all_power_nets and best_d > 6.5:
                    pref = 2
                elif (1 in vlayers and 1 in anchors[u_closest][2]) and best_d <= 8.0:
                    pref = 1
                else:
                    pref = None
            elif (
                (net_name in all_power_nets and best_d > 6.5)
                or (net_name in ic_nets and best_d > 6.5)
                or best_d > 8.0
            ):
                pref = 0
            elif (1 in vlayers and 1 in anchors[u_closest][2]) and best_d <= 8.0:
                pref = 1
            else:
                pref = None

            best_ht = min(
                heuristic_pts,
                key=lambda p: (p[0] - vgx) * (p[0] - vgx) + (p[1] - vgy) * (p[1] - vgy),
            )
            boost_lvl = boost_nets.get(net_name, 0)
            if boost_lvl == 0:
                edge_exp = (
                    min(max_expansions, max(45_000, int(best_d * 1_600)))
                    if max_expansions > 0
                    else 0
                )
                edge_hw = 1.5 if best_d > 35.0 else 1.25
                edge_cpen = cell_penalty
            elif boost_lvl == 1:
                edge_exp = min(max_expansions, 150_000) if max_expansions > 0 else 150_000
                edge_hw = 2.2
                edge_cpen = cell_penalty
            elif boost_lvl == 2:
                edge_exp = min(max_expansions, 200_000) if max_expansions > 0 else 200_000
                edge_hw = 3.0
                edge_cpen = None
            else:
                edge_exp = max(max_expansions, 250_000) if max_expansions > 0 else 250_000
                edge_hw = 3.8
                edge_cpen = None
            cand_edge = accepted_probe_edge.pop(net_name, None) if not all_paths else None
            if (
                cand_edge is not None
                and cand_edge[0] in set(starts)
                and cand_edge[-1] in connected_cells
            ):
                path = cand_edge
            else:
                path = router.route(
                    starts,
                    connected_cells,
                    ncode,
                    preferred_layer=None if boost_lvl > 0 else pref,
                    max_expansions=edge_exp,
                    heuristic_targets=[best_ht],
                    own_vias=cur_own_vias,
                    cell_penalty=edge_cpen,
                    h_weight=edge_hw,
                    pad_tier=pad_tier,
                    min_edge_cells=min_edge_cells,
                )
            if path is None and router.last_hit_limit:
                path = router.route(
                    starts,
                    connected_cells,
                    ncode,
                    preferred_layer=None,
                    max_expansions=45_000,
                    heuristic_targets=[best_ht],
                    own_vias=cur_own_vias,
                    cell_penalty=None,
                    h_weight=3.2,
                    pad_tier=pad_tier,
                    min_edge_cells=min_edge_cells,
                )
            if (
                path is None
                and router.last_hit_limit
                and not all_paths
                and len(connected_cells) > 16
            ):
                rev_path = router.route(
                    sorted(connected_cells),
                    set(starts),
                    ncode,
                    preferred_layer=None,
                    max_expansions=45_000,
                    heuristic_targets=[(vgx, vgy)],
                    own_vias=cur_own_vias,
                    cell_penalty=None,
                    h_weight=3.2,
                    pad_tier=pad_tier,
                    min_edge_cells=min_edge_cells,
                )
                if rev_path is not None:
                    rev_path.reverse()
                    path = rev_path
            if path is None:
                failed_hit_limit = router.last_hit_limit
                u_root_targets = {
                    (ly, anchors[u_closest][3][0], anchors[u_closest][3][1])
                    for ly in sorted(anchors[u_closest][2])
                }
                u_hpts = [(anchors[u_closest][3][0], anchors[u_closest][3][1])]
                failed_edge = (v, u_closest, starts, u_root_targets, u_hpts)
                break

            used_anchors.update(v_group)
            used_anchors.add(u_closest)
            junctions.add(path[0])
            junctions.add(path[-1])
            all_paths.append(path)
            for idx_step, cell in enumerate(path):
                connected_cells.add(cell)
                if idx_step % 4 == 0:
                    heuristic_pts.append((cell[1], cell[2]))

            edge_l: list[set[int]] = [set() for _ in range(n_ly)]
            edge_via: set[int] = set()
            for idx_p in range(len(path) - 1):
                l1, gx1, gy1 = path[idx_p]
                l2, gx2, gy2 = path[idx_p + 1]
                ax, ay = router.to_mm(gx1, gy1)
                bx, by = router.to_mm(gx2, gy2)
                if l1 != l2:
                    if (
                        router.tht_pad_grid.get((gx1, gy1)) != ncode
                        and (gx1, gy1) not in cur_own_vias
                    ):
                        router.mark_via_obstacle(
                            ax, ay, 0.72, ncode, rec_layers=edge_l, rec_via=edge_via
                        )
                        cur_own_vias.add((gx1, gy1))
                        heuristic_pts.append((gx1, gy1))
                else:
                    router.mark_segment(
                        l1,
                        ax,
                        ay,
                        bx,
                        by,
                        width,
                        ncode,
                        rec_cells=edge_l[l1],
                        other_half_width=other_hw,
                    )
            _register_cells(
                ncode, [edge_l[ly] - cur_l[ly] for ly in range(n_ly)], edge_via - cur_via
            )
            for ly in range(n_ly):
                cur_l[ly] |= edge_l[ly]
            cur_via |= edge_via

            tree_comp.update(v_group)
            for gi in v_group:
                for ly in anchors[gi][2]:
                    connected_cells.add((ly, anchors[gi][3][0], anchors[gi][3][1]))
                heuristic_pts.append((anchors[gi][3][0], anchors[gi][3][1]))

        if failed_edge is not None:
            u, v, starts, probe_targets, probe_hpts = failed_edge
            err_msg = f"Failed to route net {net_name}: {anchors[u]} -> {anchors[v]}"
            _unregister_cells(ncode, cur_l, cur_via)
            if total_ripups >= max_ripups:
                return (
                    router,
                    net_name,
                    f"{err_msg} [max_ripups={total_ripups}]",
                    cell_penalty,
                    [],
                )

            rev_starts = sorted(probe_targets)
            rev_targets = set(starts)
            rev_hpts = [(starts[0][1], starts[0][2])]
            probe_attempts = (
                [
                    (rev_starts, rev_targets, rev_hpts, 25_000, 1.3),
                    (starts, probe_targets, probe_hpts, 50_000, 2.0),
                    (rev_starts, rev_targets, rev_hpts, 100_000, 3.0),
                    (starts, probe_targets, probe_hpts, 200_000, 4.0),
                ]
                if failed_hit_limit
                else [
                    (starts, probe_targets, probe_hpts, 25_000, 1.3),
                    (rev_starts, rev_targets, rev_hpts, 50_000, 2.0),
                    (starts, probe_targets, probe_hpts, 100_000, 3.0),
                    (rev_starts, rev_targets, rev_hpts, 200_000, 4.0),
                ]
            )
            probe = None
            probe_is_rev = False
            for p_starts, p_targets, p_hpts, p_exp, p_hw in probe_attempts:
                probe_is_rev = p_starts == rev_starts
                probe = router.route(
                    p_starts,
                    p_targets,
                    ncode,
                    preferred_layer=None,
                    max_expansions=p_exp,
                    heuristic_targets=p_hpts,
                    base_owner=base_owner,
                    base_via_block=base_via_block,
                    history_cost=ripup_counts,
                    cell_penalty=cell_penalty,
                    max_net_ripups=max_net_ripups,
                    h_weight=p_hw,
                    dyn_owner=dyn_l,
                    pad_tier=pad_tier,
                    min_edge_cells=min_edge_cells,
                )
                if probe is not None:
                    break
            if probe is None:
                return (
                    router,
                    net_name,
                    f"{err_msg} [probe_none hit_limit={router.last_hit_limit}]",
                    cell_penalty,
                    [],
                )

            probe_l: list[set[int]] = [set() for _ in range(n_ly)]
            probe_via: set[int] = set()
            extra_offsets = _wide_clearance_offsets(pad_tier)
            for idx_p in range(len(probe)):
                pl_i, pgx, pgy = probe[idx_p]
                pidx = pgy * router.nx + pgx
                probe_l[pl_i].add(pidx)
                for hdx, hdy in extra_offsets:
                    hx, hy = pgx + hdx, pgy + hdy
                    if 0 <= hx < router.nx and 0 <= hy < router.ny:
                        probe_l[pl_i].add(hy * router.nx + hx)
                if (
                    idx_p < len(probe) - 1
                    and probe[idx_p][0] != probe[idx_p + 1][0]
                    and router.tht_pad_grid.get((pgx, pgy)) != ncode
                ):
                    for dy_v in (-2, -1, 0, 1, 2):
                        for dx_v in (-2, -1, 0, 1, 2):
                            if dx_v * dx_v + dy_v * dy_v <= 4:
                                vx_i, vy_i = pgx + dx_v, pgy + dy_v
                                if 0 <= vx_i < router.nx and 0 <= vy_i < router.ny:
                                    probe_via.add(vy_i * router.nx + vx_i)

            blockers: list[tuple[int, int, str]] = []
            for bname, (bcode, b_layers, bvia) in net_marks.items():
                b_all = set(bvia)
                hits = 0
                for ly in range(n_ly):
                    hits += len(probe_l[ly] & b_layers[ly])
                    b_all |= b_layers[ly]
                hits += len(probe_via & b_all)
                if hits > 0:
                    blockers.append((ripup_counts.get(bcode, 0), -hits, bname))
            if not blockers:
                if not all_paths:
                    cand = list(reversed(probe)) if probe_is_rev else list(probe)
                    starts_set = set(starts)
                    legal = len(cand) >= 2 and cand[0] in starts_set and cand[-1] in connected_cells
                    if legal:
                        for c_ly, c_gx, c_gy in cand[1:-1]:
                            if not router.is_passable(c_ly, c_gx, c_gy, ncode, pad_tier=pad_tier):
                                legal = False
                                break
                    if legal:
                        for idx_p in range(len(cand) - 1):
                            l1, gx1, gy1 = cand[idx_p]
                            l2, gx2, gy2 = cand[idx_p + 1]
                            if l1 == l2:
                                if gx2 != gx1 and gy2 != gy1:
                                    c1 = (l1, gx2, gy1)
                                    c2 = (l1, gx1, gy2)
                                    if (
                                        c1 not in starts_set
                                        and c1 not in connected_cells
                                        and not router.is_passable(
                                            l1, gx2, gy1, ncode, pad_tier=pad_tier
                                        )
                                    ) or (
                                        c2 not in starts_set
                                        and c2 not in connected_cells
                                        and not router.is_passable(
                                            l1, gx1, gy2, ncode, pad_tier=pad_tier
                                        )
                                    ):
                                        legal = False
                                        break
                            elif (
                                gx1 != gx2
                                or gy1 != gy2
                                or (
                                    router.tht_pad_grid.get((gx1, gy1)) != ncode
                                    and (gx1, gy1) not in cur_own_vias
                                    and not router.can_place_via(gx1, gy1, ncode)
                                )
                            ):
                                legal = False
                                break
                    if legal:
                        accepted_probe_edge[net_name] = cand
                        pending.insert(0, net_name)
                        continue
                if boost_nets.get(net_name, 0) < 3:
                    boost_nets[net_name] = boost_nets.get(net_name, 0) + 1
                    if all_paths:
                        seed_override[net_name] = u
                        for ly in range(n_ly):
                            for idx_h in cur_l[ly]:
                                cell_penalty[(ly, idx_h)] = cell_penalty.get((ly, idx_h), 0.0) + 6.0
                    pending.insert(0, net_name)
                    continue
                detail = f"probe_len={len(probe)} partial_edges={len(all_paths)}"
                return (
                    router,
                    net_name,
                    f"{err_msg} [no_blockers {detail}]",
                    cell_penalty,
                    [],
                )

            blockers.sort()
            chosen_blockers = [bname for _, _, bname in blockers[:4]]
            pair_key = (net_name, tuple(chosen_blockers))
            pair_hits[pair_key] = pair_hits.get(pair_key, 0) + 1
            ping_pong = pair_hits[pair_key] >= 8
            bump_trace = 15.0 if ping_pong else 8.0
            cap_trace = 1e9 if ping_pong else 60.0
            nx_g = router.nx
            n_cells = nx_g * router.ny
            for bname in chosen_blockers:
                bcode, b_layers, bvia = net_marks.pop(bname)
                b_all = set(bvia)
                for layer_h in range(n_ly):
                    b_all |= b_layers[layer_h]
                    for idx_h in probe_l[layer_h] & b_layers[layer_h]:
                        cell_penalty[(layer_h, idx_h)] = min(
                            cap_trace, cell_penalty.get((layer_h, idx_h), 0.0) + bump_trace
                        )
                        row_start = (idx_h // nx_g) * nx_g
                        if idx_h > row_start:
                            n_h = idx_h - 1
                            cell_penalty[(layer_h, n_h)] = min(
                                24.0, cell_penalty.get((layer_h, n_h), 0.0) + 2.5
                            )
                        if idx_h + 1 < row_start + nx_g:
                            n_h = idx_h + 1
                            cell_penalty[(layer_h, n_h)] = min(
                                24.0, cell_penalty.get((layer_h, n_h), 0.0) + 2.5
                            )
                        if idx_h >= nx_g:
                            n_h = idx_h - nx_g
                            cell_penalty[(layer_h, n_h)] = min(
                                24.0, cell_penalty.get((layer_h, n_h), 0.0) + 2.5
                            )
                        if idx_h + nx_g < n_cells:
                            n_h = idx_h + nx_g
                            cell_penalty[(layer_h, n_h)] = min(
                                24.0, cell_penalty.get((layer_h, n_h), 0.0) + 2.5
                            )
                for idx_h in probe_via & b_all:
                    for layer_v in range(n_ly):
                        cell_penalty[(layer_v, idx_h)] = min(
                            cap_trace, cell_penalty.get((layer_v, idx_h), 0.0) + 12.0
                        )
                routed_net_data.pop(bname, None)
                ripup_counts[bcode] = ripup_counts.get(bcode, 0) + 1
                _unregister_cells(bcode, b_layers, bvia)
            total_ripups += 1
            if total_ripups == 1 or total_ripups % 25 == 0:
                elapsed = time.monotonic() - t_start
                print(
                    f"  Rip-up #{total_ripups} ({elapsed:.1f}s, pending={len(pending)}): "
                    f"'{net_name}' cleared {chosen_blockers}",
                    flush=True,
                )
            if ping_pong:
                for bname in chosen_blockers:
                    if bname not in pending:
                        pending.append(bname)
            else:
                for bname in reversed(chosen_blockers):
                    if bname not in pending:
                        pending.insert(0, bname)
            pending.insert(0, net_name)
            continue

        routed_net_data[net_name] = (ncode, width, all_paths, used_anchors, junctions, anchors)
        net_marks[net_name] = (ncode, cur_l, cur_via)

    if total_ripups > 0:
        print(f"  Completed routing cleanly after {total_ripups} local rip-up(s).", flush=True)

    for net_name, (
        ncode,
        width,
        all_paths,
        used_anchors,
        junctions,
        anchors,
    ) in routed_net_data.items():
        net_item = net_items[net_name]
        for idx_a in used_anchors:
            cx, cy, layers, (gx, gy) = anchors[idx_a]
            for ly in layers:
                junctions.add((ly, gx, gy))
            sx, sy = router.to_mm(gx, gy)
            if math.hypot(cx - sx, cy - sy) > 0.01:
                ly_id = pcbnew.B_Cu if 1 in layers else pcbnew.F_Cu
                add_track(board, ly_id, cx, cy, sx, sy, width, net_item)

        emitted_vias: set[tuple[int, int]] = set()
        for path in all_paths:
            merged = _merge_collinear_path(path, junctions)
            for idx_p in range(len(merged) - 1):
                l1, gx1, gy1 = merged[idx_p]
                l2, gx2, gy2 = merged[idx_p + 1]
                ax, ay = router.to_mm(gx1, gy1)
                bx, by = router.to_mm(gx2, gy2)
                if l1 != l2:
                    if (
                        router.tht_pad_grid.get((gx1, gy1)) != ncode
                        and (gx1, gy1) not in emitted_vias
                    ):
                        add_via(board, ax, ay, net_item)
                        emitted_vias.add((gx1, gy1))
                else:
                    ly_id = routing_pcb_layers[l1]
                    add_track(board, ly_id, ax, ay, bx, by, width, net_item)

    unlinked_post: list[tuple[int, float, float]] = []
    if gnd_net is not None and remaining_gnd_pads:
        linked_post, unlinked_post = _link_smd_gnd_pads(
            board,
            router,
            gnd_net,
            gnd_anchors,
            remaining_gnd_pads,
            power_width,
            max_steps=56,
            max_visited=4000,
        )
        print(
            f"  Post-linked {linked_post}/{len(remaining_gnd_pads)} B.Cu SMD GND pads via local BFS"
            f" ({len(unlinked_post)} remaining).",
            flush=True,
        )

    return router, None, "", cell_penalty, unlinked_post


def route_and_pour_board(
    board: pcbnew.BOARD,
    footprints: dict[str, pcbnew.FOOTPRINT],
    net_items: dict[str, pcbnew.NETINFO_ITEM],
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    *,
    qr_rects: tuple[tuple[int, float, float, float, float], ...]
    | list[tuple[int, float, float, float, float]] = (),
    power_nets: tuple[str, ...] = (
        "+12V",
        "-12V",
        "PWR_IN_POS",
        "PWR_IN_NEG",
        "PWR_PROT_POS",
        "PWR_PROT_NEG",
    ),
    power_width: float = 0.50,
    entry_power_nets: tuple[str, ...] = (
        "PWR_IN_POS",
        "PWR_IN_NEG",
        "PWR_PROT_POS",
        "PWR_PROT_NEG",
    ),
    entry_power_width: float = 0.80,
    signal_width: float = 0.25,
    edge_clearance: float = 0.40,
    clearance: float = 0.20,
    max_retries: int = 12,
    stitch_grid_mm: float = 9.0,
    max_expansions: int = 0,
    min_island_area_mm2: float = 6.0,
    fillet_radius_mm: float = 1.0,
    enable_teardrops: bool = True,
    initial_promoted_nets: tuple[str, ...] = (),
) -> None:
    """Route all non-GND nets with DFM rules, stitch GND vias, and pour GND zones."""
    promoted_nets: list[str] = list(initial_promoted_nets)
    seen_orders: set[tuple[str, ...]] = {tuple(promoted_nets)}
    carry_penalty: dict[tuple[int, int], float] = {}
    forced_prelink: list[tuple[int, float, float]] = []
    seen_forced: set[tuple[float, float]] = set()
    router: GridRouter | None = None
    last_err = ""
    for attempt in range(max_retries):
        print(
            f"Routing attempt {attempt + 1}/{max_retries} (promoted={promoted_nets})...",
            flush=True,
        )
        for trk in list(board.GetTracks()):
            board.Delete(trk)
        router, failed_net, last_err, ret_penalty, unlinked_post = _attempt_route(
            board,
            footprints,
            net_items,
            x0,
            y0,
            x1,
            y1,
            qr_rects=qr_rects,
            power_nets=power_nets,
            power_width=power_width,
            entry_power_nets=entry_power_nets,
            entry_power_width=entry_power_width,
            signal_width=signal_width,
            edge_clearance=edge_clearance,
            clearance=clearance,
            promoted_nets=promoted_nets,
            max_expansions=max_expansions,
            initial_cell_penalty=carry_penalty,
            forced_prelink_gnd_pads=forced_prelink,
        )
        if failed_net is None:
            new_forced = [
                p for p in unlinked_post if (round(p[1], 2), round(p[2], 2)) not in seen_forced
            ]
            if new_forced:
                for p in new_forced:
                    seen_forced.add((round(p[1], 2), round(p[2], 2)))
                    forced_prelink.append(p)
                print(
                    f"  Retrying with {len(new_forced)} stranded B.Cu SMD GND pad(s) pre-linked...",
                    flush=True,
                )
                continue
            print(f"Routing succeeded on attempt {attempt + 1}.", flush=True)
            break
        print(f"  Attempt {attempt + 1} failed on net '{failed_net}': {last_err}", flush=True)
        carry_penalty = {k: v * 0.5 for k, v in ret_penalty.items() if v >= 1.0}
        if failed_net in promoted_nets:
            promoted_nets.remove(failed_net)
        promoted_nets.insert(0, failed_net)
        order_key = tuple(promoted_nets)
        if order_key in seen_orders:
            break
        seen_orders.add(order_key)
    else:
        raise RuntimeError(last_err)

    if failed_net is not None or router is None:
        raise RuntimeError(last_err)

    if fillet_radius_mm > 0.0:
        routing_pcb_layers = (
            (pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In2_Cu)
            if board.GetCopperLayerCount() >= 4
            else (pcbnew.F_Cu, pcbnew.B_Cu)
        )
        filleted, eligible = fillet_board_tracks(
            board,
            x0,
            y0,
            x1,
            y1,
            max_radius_mm=fillet_radius_mm,
            clearance=clearance,
            edge_clearance=edge_clearance,
            qr_rects=qr_rects,
            router=router,
            routing_pcb_layers=routing_pcb_layers,
        )
        print(
            f"  Filleted {filleted}/{eligible} track corner(s) "
            f"(adaptive r <= {fillet_radius_mm:.2f} mm).",
            flush=True,
        )

    stitch_and_pour_gnd_zones(
        board,
        router,
        footprints,
        net_items,
        x0,
        y0,
        x1,
        y1,
        qr_rects=qr_rects,
        edge_clearance=edge_clearance,
        clearance=clearance,
        stitch_grid_mm=stitch_grid_mm,
        min_island_area_mm2=min_island_area_mm2,
        enable_teardrops=enable_teardrops,
    )

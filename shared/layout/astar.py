"""Multi-layer A* grid router and path/net helpers (pure Python, Python 3.9 compatible)."""

from __future__ import annotations

import heapq
from collections.abc import Sequence

from .grid import OccupancyGrid, _wide_clearance_offsets


class GridRouter(OccupancyGrid):
    """Multi-layer A* router with exact SMD via keepouts and free THT layer transitions."""

    def route(
        self,
        starts: list[tuple[int, int, int]],
        targets: set[tuple[int, int, int]],
        net_code: int,
        preferred_layer: int | None = None,
        max_expansions: int = 0,
        *,
        heuristic_targets: list[tuple[int, int]] | None = None,
        own_vias: set[tuple[int, int]] | None = None,
        base_owner: list[list[int]] | None = None,
        base_via_block: bytearray | None = None,
        history_cost: dict[int, int] | None = None,
        cell_penalty: dict[tuple[int, int], float] | None = None,
        max_net_ripups: int = 10,
        h_weight: float | None = None,
        dyn_owner: Sequence[dict[int, set[int]]] | None = None,
        use_power_pad_net: bool = False,
        pad_tier: int = 0,
        min_edge_cells: int = 0,
    ) -> list[tuple[int, int, int]] | None:
        self.last_hit_limit = False
        h_coords = heuristic_targets if heuristic_targets else [(tx, ty) for _, tx, ty in targets]
        probe_mode = base_owner is not None and base_via_block is not None
        hist = history_cost or {}
        cpen = cell_penalty or {}
        eff_tier = pad_tier if pad_tier > 0 else (1 if use_power_pad_net else 0)
        if eff_tier >= 2:
            pad_net_grid = self.entry_pad_net
        elif eff_tier == 1:
            pad_net_grid = self.power_pad_net
        else:
            pad_net_grid = self.pad_net
        edge_min = max(0, min_edge_cells)
        edge_max_x = self.nx - edge_min
        edge_max_y = self.ny - edge_min
        extra_offsets = _wide_clearance_offsets(eff_tier)

        def _cell_clear(layer: int, gx: int, gy: int) -> bool:
            if edge_min > 0 and (
                gx < edge_min or gx >= edge_max_x or gy < edge_min or gy >= edge_max_y
            ):
                return False
            cidx = gy * nx + gx
            if static_block[layer][cidx]:
                return False
            cov = owner[layer][cidx]
            if cov != -1 and cov != net_code:
                return False
            cpv = pad_net[layer][cidx]
            if cpv != -1 and cpv != net_code:
                return False
            for hdx, hdy in extra_offsets:
                hx, hy = gx + hdx, gy + hdy
                if 0 <= hx < nx and 0 <= hy < ny:
                    hidx = hy * nx + hx
                    if static_block[layer][hidx]:
                        return False
                    hov = owner[layer][hidx]
                    if hov != -1 and hov != net_code:
                        return False
            return True

        def _probe_owner_cost(own_val: int, layer: int, idx_c: int) -> float | None:
            if own_val == -1 or own_val == net_code:
                return 0.0
            if own_val == -2:
                if dyn_owner is not None:
                    owners = dyn_owner[layer].get(idx_c)
                    if not owners:
                        return None
                    rcnt = max(hist.get(c, 0) for c in owners)
                else:
                    rcnt = 2
            else:
                rcnt = hist.get(own_val, 0)
            return 35.0 + 10.0 * min(rcnt, 8)

        def _probe_cell_cost(layer: int, gx: int, gy: int) -> float | None:
            if gx < edge_min or gx >= edge_max_x or gy < edge_min or gy >= edge_max_y:
                return None
            idx = gy * self.nx + gx
            if self.static_block[layer][idx]:
                return None
            pnet = pad_net_grid[layer][idx]
            if pnet != -1 and pnet != net_code:
                return None
            assert base_owner is not None
            bown = base_owner[layer][idx]
            if bown != -1 and bown != net_code:
                return None
            max_cost = _probe_owner_cost(self.owner[layer][idx], layer, idx)
            if max_cost is None:
                return None
            for hdx, hdy in extra_offsets:
                hx, hy = gx + hdx, gy + hdy
                if 0 <= hx < self.nx and 0 <= hy < self.ny:
                    hidx = hy * self.nx + hx
                    if self.static_block[layer][hidx]:
                        return None
                    hbown = base_owner[layer][hidx]
                    if hbown != -1 and hbown != net_code:
                        return None
                    hcost = _probe_owner_cost(self.owner[layer][hidx], layer, hidx)
                    if hcost is None:
                        return None
                    if hcost > max_cost:
                        max_cost = hcost
            return max_cost

        def _probe_via_cost(gx: int, gy: int) -> float | None:
            idx = gy * self.nx + gx
            assert base_via_block is not None and base_owner is not None
            if base_via_block[idx] or self.smd_via_block[idx]:
                return None
            for dy in (-2, -1, 0, 1, 2):
                for dx in (-2, -1, 0, 1, 2):
                    if dx * dx + dy * dy > 4:
                        continue
                    nx_i, ny_i = gx + dx, gy + dy
                    if nx_i < 0 or nx_i >= self.nx or ny_i < 0 or ny_i >= self.ny:
                        return None
                    nidx = ny_i * self.nx + nx_i
                    for layer in range(self.num_layers):
                        if self.static_block[layer][nidx]:
                            return None
                        pnet = pad_net_grid[layer][nidx]
                        if pnet != -1 and pnet != net_code:
                            return None
                        bown = base_owner[layer][nidx]
                        if bown != -1 and bown != net_code:
                            return None
            return 12.0 if self.can_place_via(gx, gy, net_code) else 45.0

        hw = h_weight if h_weight is not None else (1.15 if probe_mode else 1.25)
        nx = self.nx
        ny = self.ny
        plane = nx * ny
        n_ly = self.num_layers
        static_block = self.static_block
        owner = self.owner
        pad_net = pad_net_grid
        tht_pad_grid = self.tht_pad_grid
        can_place_via = self.can_place_via
        targets_id = {cl * plane + ty * nx + tx for cl, tx, ty in targets}
        starts_id = {cl * plane + sy * nx + sx for cl, sx, sy in starts}
        if not starts_id or not targets_id:
            return None
        common_id = starts_id & targets_id
        if common_id:
            sid0 = next(iter(common_id))
            cl0, rem0 = divmod(sid0, plane)
            cy0, cx0 = divmod(rem0, nx)
            return [(cl0, cx0, cy0)]

        h_coords = list(dict.fromkeys(h_coords))
        dirs = (
            (1, 0, 1.0),
            (-1, 0, 1.0),
            (0, 1, 1.0),
            (0, -1, 1.0),
            (1, 1, 1.414),
            (1, -1, 1.414),
            (-1, 1, 1.414),
            (-1, -1, 1.414),
        )

        # Bidirectional A* for non-probe edges with <=16 target cells so enclosed
        # pockets on either endpoint terminate immediately instead of exhausting A*.
        if not probe_mode and len(targets_id) <= 16:
            tx0, ty0 = h_coords[0]
            sx0, sy0 = starts[0][1], starts[0][2]
            pq_f: list[tuple[float, float, int, int]] = []
            pq_b: list[tuple[float, float, int, int]] = []
            best_g_f: dict[int, float] = {}
            best_g_b: dict[int, float] = {}
            parent_f: dict[int, int] = {}
            parent_b: dict[int, int] = {}

            for cl, sx, sy in starts:
                ssid = cl * plane + sy * nx + sx
                best_g_f[ssid] = 0.0
                parent_f[ssid] = -1
                ddx = abs(sx - tx0)
                ddy = abs(sy - ty0)
                h0 = hw * (ddx + 0.414 * ddy if ddx >= ddy else ddy + 0.414 * ddx)
                heapq.heappush(pq_f, (h0, 0.0, ssid, -1))

            for tcl, tx, ty in targets:
                tsid = tcl * plane + ty * nx + tx
                best_g_b[tsid] = 0.0
                parent_b[tsid] = -1
                ddx = abs(tx - sx0)
                ddy = abs(ty - sy0)
                h0 = hw * (ddx + 0.414 * ddy if ddx >= ddy else ddy + 0.414 * ddx)
                heapq.heappush(pq_b, (h0, 0.0, tsid, -1))

            expansions = 0
            while pq_f and pq_b:
                if len(pq_f) <= len(pq_b):
                    pq = pq_f
                    best_g = best_g_f
                    parent = parent_f
                    opp_seeds = targets_id
                    htx, hty = tx0, ty0
                    other_g = best_g_b
                    other_parent = parent_b
                    is_fwd = True
                else:
                    pq = pq_b
                    best_g = best_g_b
                    parent = parent_b
                    opp_seeds = starts_id
                    htx, hty = sx0, sy0
                    other_g = best_g_f
                    other_parent = parent_f
                    is_fwd = False

                _, cg, sid, cdir = heapq.heappop(pq)
                if cg > best_g.get(sid, 1e18):
                    continue
                expansions += 1
                if max_expansions > 0 and expansions > max_expansions:
                    self.last_hit_limit = True
                    return None
                if sid in other_g:
                    p_fwd = parent if is_fwd else other_parent
                    p_bwd = other_parent if is_fwd else parent
                    path: list[tuple[int, int, int]] = []
                    cur = sid
                    while cur != -1:
                        cl_r, rem_r = divmod(cur, plane)
                        cy_r, cx_r = divmod(rem_r, nx)
                        path.append((cl_r, cx_r, cy_r))
                        cur = p_fwd[cur]
                    path.reverse()
                    cur = p_bwd[sid]
                    while cur != -1:
                        cl_r, rem_r = divmod(cur, plane)
                        cy_r, cx_r = divmod(rem_r, nx)
                        path.append((cl_r, cx_r, cy_r))
                        cur = p_bwd[cur]
                    return path

                cl, rem = divmod(sid, plane)
                cy, cx = divmod(rem, nx)
                l_off = cl * plane
                row = cy * nx

                for d_i, (dx, dy, step_cost) in enumerate(dirs):
                    nx_i, ny_i = cx + dx, cy + dy
                    if nx_i < 0 or nx_i >= nx or ny_i < 0 or ny_i >= ny:
                        continue
                    nidx = ny_i * nx + nx_i
                    nsid = l_off + nidx
                    if nsid not in opp_seeds and not _cell_clear(cl, nx_i, ny_i):
                        continue
                    if dx != 0 and dy != 0:
                        c1_sid = l_off + row + nx_i
                        c2_sid = l_off + ny_i * nx + cx
                        if c1_sid not in opp_seeds and not _cell_clear(cl, nx_i, cy):
                            continue
                        if c2_sid not in opp_seeds and not _cell_clear(cl, cx, ny_i):
                            continue
                    bend = 0.25 if (cdir != -1 and cdir != d_i) else 0.0
                    layer_pen = (
                        0.12 if (preferred_layer is not None and cl != preferred_layer) else 0.0
                    )
                    if n_ly == 2:
                        hv_pen = 0.30 if ((cl == 0 and dy != 0) or (cl == 1 and dx != 0)) else 0.0
                    elif cl == 0 and dy != 0:
                        hv_pen = 0.30
                    elif cl == 2 and dx != 0:
                        hv_pen = 0.25
                    elif cl == 1 and dx != 0:
                        hv_pen = 0.20
                    else:
                        hv_pen = 0.0
                    hist_pen = cpen.get((cl, nidx), 0.0) if cpen else 0.0
                    ng = cg + step_cost + bend + layer_pen + hv_pen + hist_pen
                    if ng < best_g.get(nsid, 1e18):
                        best_g[nsid] = ng
                        parent[nsid] = sid
                        ddx = abs(nx_i - htx)
                        ddy = abs(ny_i - hty)
                        h_val = hw * (ddx + 0.414 * ddy if ddx >= ddy else ddy + 0.414 * ddx)
                        heapq.heappush(pq, (ng + h_val, ng, nsid, d_i))

                is_tht_pad = tht_pad_grid.get((cx, cy)) == net_code or (
                    own_vias is not None and (cx, cy) in own_vias
                )
                via_ng: float | None = None
                if is_tht_pad:
                    via_ng = cg
                elif can_place_via(cx, cy, net_code):
                    via_ng = cg + 12.0

                if via_ng is not None:
                    ddx = abs(cx - htx)
                    ddy = abs(cy - hty)
                    h_here = hw * (ddx + 0.414 * ddy if ddx >= ddy else ddy + 0.414 * ddx)
                    idx_c = row + cx
                    for nl in range(n_ly):
                        if nl == cl:
                            continue
                        vsid = nl * plane + idx_c
                        if vsid not in opp_seeds and not _cell_clear(nl, cx, cy):
                            continue
                        if via_ng < best_g.get(vsid, 1e18):
                            best_g[vsid] = via_ng
                            parent[vsid] = sid
                            heapq.heappush(pq, (via_ng + h_here, via_ng, vsid, -1))

            return None

        single_h = len(h_coords) == 1
        tx0, ty0 = h_coords[0]

        pq = []
        best_g = {}
        parent = {}
        for cl, sx, sy in starts:
            ssid = cl * plane + sy * nx + sx
            best_g[ssid] = 0.0
            parent[ssid] = -1
            if single_h:
                ddx = abs(sx - tx0)
                ddy = abs(sy - ty0)
                h0 = hw * (ddx + 0.414 * ddy if ddx >= ddy else ddy + 0.414 * ddx)
            else:
                h_best = 1e9
                for tx, ty in h_coords:
                    ddx = abs(sx - tx)
                    ddy = abs(sy - ty)
                    hd = ddx + 0.414 * ddy if ddx >= ddy else ddy + 0.414 * ddx
                    if hd < h_best:
                        h_best = hd
                h0 = hw * h_best
            heapq.heappush(pq, (h0, 0.0, ssid, -1))

        expansions = 0
        while pq:
            _, cg, sid, cdir = heapq.heappop(pq)
            if cg > best_g.get(sid, 1e18):
                continue
            expansions += 1
            if max_expansions > 0 and expansions > max_expansions:
                self.last_hit_limit = True
                return None
            if sid in targets_id:
                path = []
                cur = sid
                while cur != -1:
                    cl_r, rem_r = divmod(cur, plane)
                    cy_r, cx_r = divmod(rem_r, nx)
                    path.append((cl_r, cx_r, cy_r))
                    cur = parent[cur]
                path.reverse()
                return path

            cl, rem = divmod(sid, plane)
            cy, cx = divmod(rem, nx)
            l_off = cl * plane
            row = cy * nx

            for d_i, (dx, dy, step_cost) in enumerate(dirs):
                nx_i, ny_i = cx + dx, cy + dy
                if nx_i < 0 or nx_i >= nx or ny_i < 0 or ny_i >= ny:
                    continue
                nidx = ny_i * nx + nx_i
                nsid = l_off + nidx
                rip_cost = 0.0
                if nsid not in targets_id:
                    if probe_mode:
                        pc = _probe_cell_cost(cl, nx_i, ny_i)
                        if pc is None:
                            continue
                        rip_cost = pc
                    elif not _cell_clear(cl, nx_i, ny_i):
                        continue
                if dx != 0 and dy != 0:
                    c1_sid = l_off + row + nx_i
                    c2_sid = l_off + ny_i * nx + cx
                    if probe_mode:
                        c1 = 0.0 if c1_sid in targets_id else _probe_cell_cost(cl, cx + dx, cy)
                        c2 = 0.0 if c2_sid in targets_id else _probe_cell_cost(cl, cx, cy + dy)
                        if c1 is None or c2 is None or c1 > 0.0 or c2 > 0.0:
                            continue
                    else:
                        if c1_sid not in targets_id and not _cell_clear(cl, nx_i, cy):
                            continue
                        if c2_sid not in targets_id and not _cell_clear(cl, cx, ny_i):
                            continue
                bend = 0.25 if (cdir != -1 and cdir != d_i) else 0.0
                layer_pen = 0.12 if (preferred_layer is not None and cl != preferred_layer) else 0.0
                if n_ly == 2:
                    hv_pen = 0.30 if ((cl == 0 and dy != 0) or (cl == 1 and dx != 0)) else 0.0
                elif cl == 0 and dy != 0:
                    hv_pen = 0.30
                elif cl == 2 and dx != 0:
                    hv_pen = 0.25
                elif cl == 1 and dx != 0:
                    hv_pen = 0.20
                else:
                    hv_pen = 0.0
                hist_pen = 0.0 if probe_mode else (cpen.get((cl, nidx), 0.0) if cpen else 0.0)
                ng = cg + step_cost + bend + layer_pen + hv_pen + rip_cost + hist_pen
                if ng < best_g.get(nsid, 1e18):
                    best_g[nsid] = ng
                    parent[nsid] = sid
                    if single_h:
                        ddx = abs(nx_i - tx0)
                        ddy = abs(ny_i - ty0)
                        h_val = hw * (ddx + 0.414 * ddy if ddx >= ddy else ddy + 0.414 * ddx)
                    else:
                        h_best = 1e9
                        for tx, ty in h_coords:
                            ddx = abs(nx_i - tx)
                            ddy = abs(ny_i - ty)
                            hd = ddx + 0.414 * ddy if ddx >= ddy else ddy + 0.414 * ddx
                            if hd < h_best:
                                h_best = hd
                        h_val = hw * h_best
                    heapq.heappush(pq, (ng + h_val, ng, nsid, d_i))

            is_tht_pad = tht_pad_grid.get((cx, cy)) == net_code or (
                own_vias is not None and (cx, cy) in own_vias
            )
            via_ng: float | None = None
            if is_tht_pad:
                via_ng = cg
            elif probe_mode:
                vc = _probe_via_cost(cx, cy)
                if vc is not None:
                    via_ng = cg + vc
            elif can_place_via(cx, cy, net_code):
                via_ng = cg + 12.0

            if via_ng is not None:
                if single_h:
                    ddx = abs(cx - tx0)
                    ddy = abs(cy - ty0)
                    h_here = hw * (ddx + 0.414 * ddy if ddx >= ddy else ddy + 0.414 * ddx)
                else:
                    h_best = 1e9
                    for tx, ty in h_coords:
                        ddx = abs(cx - tx)
                        ddy = abs(cy - ty)
                        hd = ddx + 0.414 * ddy if ddx >= ddy else ddy + 0.414 * ddx
                        if hd < h_best:
                            h_best = hd
                    h_here = hw * h_best
                idx_c = row + cx
                for nl in range(n_ly):
                    if nl == cl:
                        continue
                    vsid = nl * plane + idx_c
                    if vsid not in targets_id:
                        if probe_mode:
                            if _probe_cell_cost(nl, cx, cy) is None:
                                continue
                        elif not _cell_clear(nl, cx, cy):
                            continue
                    if via_ng < best_g.get(vsid, 1e18):
                        best_g[vsid] = via_ng
                        parent[vsid] = sid
                        heapq.heappush(pq, (via_ng + h_here, via_ng, vsid, -1))

        return None


def _merge_collinear_path(
    path: list[tuple[int, int, int]],
    junctions: set[tuple[int, int, int]] | None = None,
) -> list[tuple[int, int, int]]:
    """Collapse collinear grid steps on the same layer while preserving T-junction vertices."""
    if len(path) <= 2:
        return path
    out = [path[0]]
    for idx in range(1, len(path) - 1):
        p_prev = out[-1]
        p_cur = path[idx]
        p_next = path[idx + 1]
        if junctions and p_cur in junctions:
            out.append(p_cur)
            continue
        if p_prev[0] == p_cur[0] == p_next[0]:
            dx1, dy1 = p_cur[1] - p_prev[1], p_cur[2] - p_prev[2]
            dx2, dy2 = p_next[1] - p_cur[1], p_next[2] - p_cur[2]
            if dx1 * dy2 == dy1 * dx2 and (dx1 * dx2 + dy1 * dy2) > 0:
                continue
        out.append(p_cur)
    out.append(path[-1])
    return out


def _voice_group(name: str) -> int:
    """Return Combined-unit voice ordering bucket for a net name."""
    if name.startswith("S_") or name.endswith("_SNARE"):
        return 0
    if name.startswith("F_") or name.endswith("_FM"):
        return 1
    if name.startswith("H_") or name.endswith("_HHAT"):
        return 2
    if name.startswith("K_") or name.endswith("_KICK"):
        return 3
    if name.startswith("M_") or name.endswith("_MIX"):
        return 4
    return 5

"""2-layer A* router, DFM keepouts, and GND zone pour helpers (Python 3.9 compatible)."""

from __future__ import annotations

import heapq
import math
from collections.abc import Sequence

import pcbnew


def _rect_bbox(
    cx: float, cy: float, w: float, h: float, deg: float
) -> tuple[float, float, float, float]:
    rad = math.radians(deg)
    c = abs(math.cos(rad))
    s = abs(math.sin(rad))
    bw = w * c + h * s
    bh = w * s + h * c
    return (cx - bw * 0.5, cy - bh * 0.5, cx + bw * 0.5, cy + bh * 0.5)


def extract_pad_geometry(
    pad: pcbnew.PAD,
) -> tuple[float, float, float, float, float, float, set[int]]:
    """Return (cx, cy, x0, y0, x1, y1, copper_layers) in mm for a pad."""
    pos = pad.GetPosition()
    cx = pcbnew.ToMM(pos.x)
    cy = pcbnew.ToMM(pos.y)
    sz = pad.GetSize()
    x0, y0, x1, y1 = _rect_bbox(
        cx, cy, pcbnew.ToMM(sz.x), pcbnew.ToMM(sz.y), pad.GetOrientation().AsDegrees()
    )
    layers: set[int] = set()
    lset = pad.GetLayerSet()
    if lset.Contains(pcbnew.F_Cu):
        layers.add(0)
    if lset.Contains(pcbnew.B_Cu):
        layers.add(1)
    return cx, cy, x0, y0, x1, y1, layers


def extract_keepout_circles(
    footprints: dict[str, pcbnew.FOOTPRINT],
) -> list[tuple[int, float, float, float]]:
    """Extract F.Cu/B.Cu internal footprint keepout circles (e.g. WQP-PJ398SM jack)."""
    keepouts: list[tuple[int, float, float, float]] = []
    for fp in footprints.values():
        for zone in fp.Zones():
            lset = zone.GetLayerSet()
            lids: list[int] = []
            if lset.Contains(pcbnew.F_Cu):
                lids.append(0)
            if lset.Contains(pcbnew.B_Cu):
                lids.append(1)
            if not lids:
                continue
            bbox = zone.GetBoundingBox()
            x0, y0 = pcbnew.ToMM(bbox.GetLeft()), pcbnew.ToMM(bbox.GetTop())
            x1, y1 = pcbnew.ToMM(bbox.GetRight()), pcbnew.ToMM(bbox.GetBottom())
            cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
            r = max(x1 - x0, y1 - y0) * 0.5
            for lid in lids:
                keepouts.append((lid, cx, cy, r))
    return keepouts


class GridRouter:
    """2-layer A* router with exact SMD via keepouts and free THT layer transitions."""

    def __init__(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        step: float = 0.25,
        edge_clearance: float = 0.40,
        track_width: float = 0.25,
        clearance: float = 0.20,
    ) -> None:
        self.x0 = x0
        self.y0 = y0
        self.step = step
        self.track_width = track_width
        self.clearance = clearance
        self.nx = round((x1 - x0) / step) + 1
        self.ny = round((y1 - y0) / step) + 1
        self.static_block = [bytearray(self.nx * self.ny), bytearray(self.nx * self.ny)]
        self.owner = [[-1] * (self.nx * self.ny), [-1] * (self.nx * self.ny)]
        self.pad_net = [[-1] * (self.nx * self.ny), [-1] * (self.nx * self.ny)]
        self.via_block = bytearray(self.nx * self.ny)
        self.smd_via_block = bytearray(self.nx * self.ny)
        self.tht_pad_grid: dict[tuple[int, int], int] = {}

        edge_cells = math.ceil((edge_clearance + track_width * 0.5) / step)
        for layer in (0, 1):
            for gy in range(self.ny):
                for gx in range(self.nx):
                    if (
                        gx < edge_cells
                        or gx >= self.nx - edge_cells
                        or gy < edge_cells
                        or gy >= self.ny - edge_cells
                    ):
                        self.static_block[layer][gy * self.nx + gx] = 1

    def to_grid(self, x: float, y: float) -> tuple[int, int]:
        return (
            max(0, min(self.nx - 1, round((x - self.x0) / self.step))),
            max(0, min(self.ny - 1, round((y - self.y0) / self.step))),
        )

    def to_mm(self, gx: int, gy: int) -> tuple[float, float]:
        return (self.x0 + gx * self.step, self.y0 + gy * self.step)

    def mark_static_circle(
        self, layer: int, cx: float, cy: float, radius: float, block_via: bool = False
    ) -> None:
        gx0 = max(0, math.floor((cx - radius - self.x0) / self.step))
        gx1 = min(self.nx - 1, math.ceil((cx + radius - self.x0) / self.step))
        gy0 = max(0, math.floor((cy - radius - self.y0) / self.step))
        gy1 = min(self.ny - 1, math.ceil((cy + radius - self.y0) / self.step))
        r2 = radius * radius
        for gy in range(gy0, gy1 + 1):
            dy2 = (self.y0 + gy * self.step - cy) ** 2
            for gx in range(gx0, gx1 + 1):
                if (self.x0 + gx * self.step - cx) ** 2 + dy2 <= r2:
                    idx = gy * self.nx + gx
                    self.static_block[layer][idx] = 1
                    if block_via:
                        self.via_block[idx] = 1

    def mark_static_rect(
        self,
        layer: int,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        margin: float = 0.0,
        block_via: bool = False,
    ) -> None:
        rx0, rx1 = min(x0, x1) - margin, max(x0, x1) + margin
        ry0, ry1 = min(y0, y1) - margin, max(y0, y1) + margin
        gx0 = max(0, math.floor((rx0 - self.x0) / self.step))
        gx1 = min(self.nx - 1, math.ceil((rx1 - self.x0) / self.step))
        gy0 = max(0, math.floor((ry0 - self.y0) / self.step))
        gy1 = min(self.ny - 1, math.ceil((ry1 - self.y0) / self.step))
        for gy in range(gy0, gy1 + 1):
            row = gy * self.nx
            for gx in range(gx0, gx1 + 1):
                idx = row + gx
                self.static_block[layer][idx] = 1
                if block_via:
                    self.via_block[idx] = 1

    def mark_pad_box(
        self,
        layer: int,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        margin: float,
        net_code: int,
    ) -> None:
        gx0 = max(0, math.floor((x0 - margin - self.x0) / self.step))
        gx1 = min(self.nx - 1, math.ceil((x1 + margin - self.x0) / self.step))
        gy0 = max(0, math.floor((y0 - margin - self.y0) / self.step))
        gy1 = min(self.ny - 1, math.ceil((y1 + margin - self.y0) / self.step))
        arr = self.pad_net[layer]
        r2 = margin * margin
        for gy in range(gy0, gy1 + 1):
            py = self.y0 + gy * self.step
            dy = max(0.0, y0 - py, py - y1)
            dy2 = dy * dy
            row = gy * self.nx
            for gx in range(gx0, gx1 + 1):
                px = self.x0 + gx * self.step
                dx = max(0.0, x0 - px, px - x1)
                if dx * dx + dy2 <= r2:
                    cur = arr[row + gx]
                    if cur == -1:
                        arr[row + gx] = net_code
                    elif cur != net_code:
                        arr[row + gx] = -2

    def mark_smd_via_block(
        self, x0: float, y0: float, x1: float, y1: float, margin: float = 0.32
    ) -> None:
        """Block exact grid coordinates inside an SMD pad from receiving vias (prevents VP-001)."""
        for gy in range(self.ny):
            py = self.y0 + gy * self.step
            if py < y0 - margin or py > y1 + margin:
                continue
            row = gy * self.nx
            for gx in range(self.nx):
                px = self.x0 + gx * self.step
                if x0 - margin <= px <= x1 + margin:
                    self.smd_via_block[row + gx] = 1

    def mark_via_obstacle(self, cx: float, cy: float, radius: float, net_code: int) -> None:
        gx, gy = self.to_grid(cx, cy)
        idx = gy * self.nx + gx
        self.owner[0][idx] = net_code
        self.owner[1][idx] = net_code
        gx0 = max(0, math.floor((cx - radius - self.x0) / self.step))
        gx1 = min(self.nx - 1, math.ceil((cx + radius - self.x0) / self.step))
        gy0 = max(0, math.floor((cy - radius - self.y0) / self.step))
        gy1 = min(self.ny - 1, math.ceil((cy + radius - self.y0) / self.step))
        r2 = radius * radius
        for ny_i in range(gy0, gy1 + 1):
            dy2 = (self.y0 + ny_i * self.step - cy) ** 2
            for nx_i in range(gx0, gx1 + 1):
                if (self.x0 + nx_i * self.step - cx) ** 2 + dy2 <= r2:
                    nidx = ny_i * self.nx + nx_i
                    for layer in (0, 1):
                        if self.owner[layer][nidx] == -1:
                            self.owner[layer][nidx] = net_code
                        elif self.owner[layer][nidx] != net_code:
                            self.owner[layer][nidx] = -2
                    self.via_block[nidx] = 1

    def mark_segment(
        self,
        layer: int,
        ax: float,
        ay: float,
        bx: float,
        by: float,
        width: float,
        net_code: int,
    ) -> None:
        r = width * 0.5 + self.clearance + self.track_width * 0.5
        gx0 = max(0, math.floor((min(ax, bx) - r - self.x0) / self.step))
        gx1 = min(self.nx - 1, math.ceil((max(ax, bx) + r - self.x0) / self.step))
        gy0 = max(0, math.floor((min(ay, by) - r - self.y0) / self.step))
        gy1 = min(self.ny - 1, math.ceil((max(ay, by) + r - self.y0) / self.step))
        vx, vy = bx - ax, by - ay
        vlen2 = vx * vx + vy * vy
        r2 = r * r
        own = self.owner[layer]
        for gy in range(gy0, gy1 + 1):
            py = self.y0 + gy * self.step
            row = gy * self.nx
            for gx in range(gx0, gx1 + 1):
                px = self.x0 + gx * self.step
                if vlen2 == 0.0:
                    d2 = (px - ax) ** 2 + (py - ay) ** 2
                else:
                    t = max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / vlen2))
                    d2 = (px - (ax + t * vx)) ** 2 + (py - (ay + t * vy)) ** 2
                if d2 <= r2:
                    idx = row + gx
                    if own[idx] == -1:
                        own[idx] = net_code
                    elif own[idx] != net_code:
                        own[idx] = -2

    def is_passable(self, layer: int, gx: int, gy: int, net_code: int) -> bool:
        if gx < 0 or gx >= self.nx or gy < 0 or gy >= self.ny:
            return False
        idx = gy * self.nx + gx
        if self.static_block[layer][idx]:
            return False
        own = self.owner[layer][idx]
        if own != -1 and own != net_code:
            return False
        pnet = self.pad_net[layer][idx]
        return not (pnet != -1 and pnet != net_code)

    def can_place_via(self, gx: int, gy: int, net_code: int) -> bool:
        idx = gy * self.nx + gx
        if self.via_block[idx] or self.smd_via_block[idx]:
            return False
        for dy in (-2, -1, 0, 1, 2):
            for dx in (-2, -1, 0, 1, 2):
                if dx * dx + dy * dy > 4:
                    continue
                nx_i, ny_i = gx + dx, gy + dy
                if nx_i < 0 or nx_i >= self.nx or ny_i < 0 or ny_i >= self.ny:
                    return False
                nidx = ny_i * self.nx + nx_i
                for layer in (0, 1):
                    if self.static_block[layer][nidx]:
                        return False
                    own = self.owner[layer][nidx]
                    if own != -1 and own != net_code:
                        return False
                    pnet = self.pad_net[layer][nidx]
                    if pnet != -1 and pnet != net_code:
                        return False
        return True

    def line_passable(
        self, layer: int, gx0: int, gy0: int, gx1: int, gy1: int, net_code: int
    ) -> bool:
        """Check whether every grid cell along a straight line is passable."""
        steps = max(abs(gx1 - gx0), abs(gy1 - gy0))
        if steps == 0:
            return self.is_passable(layer, gx0, gy0, net_code)
        for step_i in range(1, steps + 1):
            t = step_i / steps
            ix = round(gx0 + (gx1 - gx0) * t)
            iy = round(gy0 + (gy1 - gy0) * t)
            if not self.is_passable(layer, ix, iy, net_code):
                return False
        return True

    def route(
        self,
        starts: list[tuple[int, int, int]],
        targets: set[tuple[int, int, int]],
        net_code: int,
        preferred_layer: int | None = None,
    ) -> list[tuple[int, int, int]] | None:
        target_coords = list(targets)

        def heuristic(gx: int, gy: int) -> float:
            best = 1e9
            for _, tx, ty in target_coords:
                dx, dy = abs(gx - tx), abs(gy - ty)
                d = max(dx, dy) + 0.414 * min(dx, dy)
                best = min(best, d)
            return best

        pq: list[tuple[float, float, int, int, int, int]] = []
        best_g: dict[tuple[int, int, int], float] = {}
        parent: dict[tuple[int, int, int], tuple[int, int, int] | None] = {}
        for s in starts:
            best_g[s] = 0.0
            parent[s] = None
            heapq.heappush(pq, (heuristic(s[1], s[2]), 0.0, s[0], s[1], s[2], -1))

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
        while pq:
            _, cg, cl, cx, cy, cdir = heapq.heappop(pq)
            state = (cl, cx, cy)
            if cg > best_g.get(state, 1e18):
                continue
            if state in targets:
                path: list[tuple[int, int, int]] = []
                cur: tuple[int, int, int] | None = state
                while cur is not None:
                    path.append(cur)
                    cur = parent[cur]
                path.reverse()
                return path

            for d_i, (dx, dy, step_cost) in enumerate(dirs):
                nx_i, ny_i = cx + dx, cy + dy
                nstate = (cl, nx_i, ny_i)
                if nstate not in targets and not self.is_passable(cl, nx_i, ny_i, net_code):
                    continue
                if (
                    dx != 0
                    and dy != 0
                    and (
                        (
                            (cl, cx + dx, cy) not in targets
                            and not self.is_passable(cl, cx + dx, cy, net_code)
                        )
                        or (
                            (cl, cx, cy + dy) not in targets
                            and not self.is_passable(cl, cx, cy + dy, net_code)
                        )
                    )
                ):
                    continue
                bend = 0.25 if (cdir != -1 and cdir != d_i) else 0.0
                layer_pen = 0.12 if (preferred_layer is not None and cl != preferred_layer) else 0.0
                ng = cg + step_cost + bend + layer_pen
                if ng < best_g.get(nstate, 1e18):
                    best_g[nstate] = ng
                    parent[nstate] = state
                    heapq.heappush(pq, (ng + heuristic(nx_i, ny_i), ng, cl, nx_i, ny_i, d_i))

            nl = 1 - cl
            vstate = (nl, cx, cy)
            is_tht_pad = self.tht_pad_grid.get((cx, cy)) == net_code
            if is_tht_pad and (vstate in targets or self.is_passable(nl, cx, cy, net_code)):
                if cg < best_g.get(vstate, 1e18):
                    best_g[vstate] = cg
                    parent[vstate] = state
                    heapq.heappush(pq, (cg + heuristic(cx, cy), cg, nl, cx, cy, -1))
            elif self.can_place_via(cx, cy, net_code) and (
                vstate in targets or self.is_passable(nl, cx, cy, net_code)
            ):
                ng = cg + 10.0
                if ng < best_g.get(vstate, 1e18):
                    best_g[vstate] = ng
                    parent[vstate] = state
                    heapq.heappush(pq, (ng + heuristic(cx, cy), ng, nl, cx, cy, -1))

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
) -> None:
    """Add F.Cu and B.Cu GND zones and rebuild connectivity before and after filling."""
    zx0, zy0 = x0 + edge_clearance, y0 + edge_clearance
    zx1, zy1 = x1 - edge_clearance, y1 - edge_clearance
    for layer_id in (pcbnew.F_Cu, pcbnew.B_Cu):
        zone = pcbnew.ZONE(board)
        zone.SetLayer(layer_id)
        zone.SetNet(gnd_net)
        zone.SetLocalClearance(pcbnew.FromMM(clearance))
        zone.SetMinThickness(pcbnew.FromMM(0.20))
        zone.SetThermalReliefGap(pcbnew.FromMM(0.25))
        zone.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.30))
        if hasattr(pcbnew, "ISLAND_REMOVAL_MODE_ALWAYS"):
            zone.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        outline = zone.Outline()
        outline.NewOutline()
        for px, py in ((zx0, zy0), (zx1, zy0), (zx1, zy1), (zx0, zy1)):
            outline.Append(pcbnew.VECTOR2I(pcbnew.FromMM(px), pcbnew.FromMM(py)))
        board.Add(zone)

    board.BuildConnectivity()
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    board.BuildConnectivity()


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
    signal_width: float,
    edge_clearance: float,
    clearance: float,
    promoted_nets: list[str],
) -> tuple[GridRouter, str | None, str]:
    """Run one full routing attempt; return (router, failed_net_name, error_msg)."""
    router = GridRouter(
        x0,
        y0,
        x1,
        y1,
        step=0.25,
        edge_clearance=edge_clearance,
        track_width=signal_width,
        clearance=clearance,
    )

    for layer_id, cx, cy, radius in extract_keepout_circles(footprints):
        router.mark_static_circle(layer_id, cx, cy, radius + 0.25, block_via=True)

    for layer_id, qx0, qy0, qx1, qy1 in qr_rects:
        router.mark_static_rect(layer_id, qx0, qy0, qx1, qy1, margin=0.50, block_via=True)

    net_pads: dict[str, list[tuple[str, str, float, float, set[int]]]] = {}
    gnd_smd_pads: list[tuple[int, float, float]] = []

    for ref, fp in footprints.items():
        for pad in fp.Pads():
            ncode = pad.GetNetCode()
            nname = pad.GetNetname()
            cx, cy, px0, py0, px1, py1, layers = extract_pad_geometry(pad)
            is_tht = (0 in layers) and (1 in layers)
            margin = (0.45 if is_tht else 0.325) if nname else (0.45 if is_tht else 0.25)
            for layer in layers:
                router.mark_pad_box(layer, px0, py0, px1, py1, margin, ncode)
            if is_tht:
                gx, gy = router.to_grid(cx, cy)
                if ncode > 0:
                    router.tht_pad_grid[(gx, gy)] = ncode
                else:
                    router.mark_static_circle(
                        0, cx, cy, max(px1 - px0, py1 - py0) * 0.5 + 0.3, block_via=True
                    )
                    router.mark_static_circle(
                        1, cx, cy, max(px1 - px0, py1 - py0) * 0.5 + 0.3, block_via=True
                    )
            else:
                router.mark_smd_via_block(px0, py0, px1, py1, margin=0.32)
                if nname == "GND" and 1 in layers:
                    gnd_smd_pads.append((ncode, cx, cy))

            if nname and nname != "GND":
                net_pads.setdefault(nname, []).append((ref, pad.GetNumber(), cx, cy, layers))

    # Reserve outward escape stubs for dense multi-pin SMD ICs (>= 8 pads)
    # and pre-route adjacent SMD decoupling caps to matching IC power pins.
    ic_pads: list[tuple[str, pcbnew.PAD, float, float, float, float, float, float]] = []
    pre_routed_pairs: dict[str, list[tuple[tuple[int, int], tuple[int, int]]]] = {}
    decoupling_caps = [
        (ref, fp)
        for ref, fp in footprints.items()
        if ref.startswith("C")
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
        for pad in pads_list:
            nname = pad.GetNetname()
            ncode = pad.GetNetCode()
            if not nname or nname == "GND":
                continue
            cx, cy, px0, py0, px1, py1, _ = extract_pad_geometry(pad)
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
                                best_dist = d
                                best_cap_pad = (ccx, ccy)
                if best_cap_pad is not None:
                    ccx, ccy = best_cap_pad
                    add_track(board, pcbnew.B_Cu, cx, cy, ccx, ccy, power_width, net_items[nname])
                    router.mark_segment(1, cx, cy, ccx, ccy, power_width, ncode)
                    if nname in net_pads:
                        net_pads[nname] = [
                            item
                            for item in net_pads[nname]
                            if not (item[0] == ref and item[1] == pad.GetNumber())
                        ]
                    continue

            dx_c = cx - ic_cx
            dy_c = cy - ic_cy
            if abs(dy_c) >= abs(dx_c):
                ey = (py0 - 0.55) if dy_c < 0 else (py1 + 0.55)
                ex = cx
            else:
                ex = (px0 - 0.55) if dx_c < 0 else (px1 + 0.55)
                ey = cy
            gx, gy = router.to_grid(cx, cy)
            egx, egy = router.to_grid(ex, ey)
            sx, sy = router.to_mm(egx, egy)
            if (gx, gy) != (egx, egy) and router.is_passable(1, egx, egy, ncode):
                w_stub = power_width if nname in power_nets else signal_width
                add_track(board, pcbnew.B_Cu, cx, cy, sx, sy, w_stub, net_items[nname])
                router.mark_segment(1, cx, cy, sx, sy, w_stub, ncode)
                if len(net_pads.get(nname, [])) >= 2:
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

    # Immediate B.Cu SMD GND stitching vias before signal tracks box them in.
    gnd_net = net_items.get("GND")
    if gnd_net is not None:
        gnd_code = gnd_net.GetNetCode()
        for _, px, py in gnd_smd_pads:
            pgx, pgy = router.to_grid(px, py)
            placed = False
            for r in range(3, 12):
                for dx, dy in (
                    (0, r),
                    (0, -r),
                    (r, 0),
                    (-r, 0),
                    (r, r),
                    (-r, r),
                    (r, -r),
                    (-r, -r),
                ):
                    vgx, vgy = pgx + dx, pgy + dy
                    if (
                        2 <= vgx < router.nx - 2
                        and 2 <= vgy < router.ny - 2
                        and router.can_place_via(vgx, vgy, gnd_code)
                        and router.line_passable(1, pgx, pgy, vgx, vgy, gnd_code)
                    ):
                        vx, vy = router.to_mm(vgx, vgy)
                        add_via(board, vx, vy, gnd_net)
                        add_track(board, pcbnew.B_Cu, px, py, vx, vy, 0.25, gnd_net)
                        router.mark_via_obstacle(vx, vy, 0.72, gnd_code)
                        router.mark_segment(1, px, py, vx, vy, 0.25, gnd_code)
                        placed = True
                        break
                if placed:
                    break

    ic_nets = {pad.GetNetname() for _, pad, *_ in ic_pads if pad.GetNetname() not in power_nets}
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

    promoted_rank = {name: idx for idx, name in enumerate(promoted_nets)}

    def _net_sort_key(name: str) -> tuple[int, float, str]:
        pts = net_pads[name]
        xs = [p[2] for p in pts]
        ys = [p[3] for p in pts]
        span = (max(xs) - min(xs)) + (max(ys) - min(ys))
        if name in promoted_rank:
            return (-3, float(promoted_rank[name]), name)
        if name in ic_nets and span <= 65.0:
            cap_d = round(ic_cap_dist.get(name, 99.0), 1)
            return (-1, cap_d * 100.0 + span, name)
        if name in power_nets:
            return (0, span, name)
        return (1, span, name)

    for net_name in sorted(net_pads, key=_net_sort_key):
        pads = net_pads[net_name]
        if len(pads) < 2:
            continue
        net_item = net_items[net_name]
        ncode = net_item.GetNetCode()
        width = power_width if net_name in power_nets else signal_width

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

        edges: list[tuple[int, int]] = []
        while len({_uf_find(i) for i in range(n_pts)}) > 1:
            best_d = 1e18
            best_pair = (0, 1)
            for u in range(n_pts):
                ru = _uf_find(u)
                for v in range(u + 1, n_pts):
                    if _uf_find(v) == ru:
                        continue
                    d = math.hypot(anchors[u][0] - anchors[v][0], anchors[u][1] - anchors[v][1])
                    if d < best_d:
                        best_d = d
                        best_pair = (u, v)
            _uf_union(best_pair[0], best_pair[1])
            edges.append(best_pair)

        all_paths: list[list[tuple[int, int, int]]] = []
        junctions: set[tuple[int, int, int]] = set()
        used_anchors: set[int] = set()

        for u, v in edges:
            _, _, ulayers, (ugx, ugy) = anchors[u]
            _, _, vlayers, (vgx, vgy) = anchors[v]
            starts = [(ly, ugx, ugy) for ly in sorted(ulayers)]
            targets = {(ly, vgx, vgy) for ly in sorted(vlayers)}
            if any(s in targets for s in starts):
                used_anchors.add(u)
                used_anchors.add(v)
                continue

            dist_uv = math.hypot(anchors[u][0] - anchors[v][0], anchors[u][1] - anchors[v][1])
            if (net_name in power_nets and dist_uv > 10.0) or (
                net_name in ic_nets and dist_uv > 12.0
            ):
                pref = 0
            elif (1 in ulayers and 1 in vlayers) and dist_uv <= 15.0:
                pref = 1
            else:
                pref = None
            path = router.route(starts, targets, ncode, preferred_layer=pref)
            if path is None:
                path = router.route(starts, targets, ncode, preferred_layer=None)
            if path is None:
                return (
                    router,
                    net_name,
                    f"Failed to route net {net_name}: {anchors[u]} -> {anchors[v]}",
                )

            used_anchors.add(u)
            used_anchors.add(v)
            junctions.add(path[0])
            junctions.add(path[-1])
            all_paths.append(path)

            for idx_p in range(len(path) - 1):
                l1, gx1, gy1 = path[idx_p]
                l2, gx2, gy2 = path[idx_p + 1]
                ax, ay = router.to_mm(gx1, gy1)
                bx, by = router.to_mm(gx2, gy2)
                if l1 != l2:
                    if router.tht_pad_grid.get((gx1, gy1)) != ncode:
                        router.mark_via_obstacle(ax, ay, 0.72, ncode)
                else:
                    router.mark_segment(l1, ax, ay, bx, by, width, ncode)

        for idx_a in used_anchors:
            cx, cy, layers, (gx, gy) = anchors[idx_a]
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
                    ly_id = pcbnew.F_Cu if l1 == 0 else pcbnew.B_Cu
                    add_track(board, ly_id, ax, ay, bx, by, width, net_item)

    return router, None, ""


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
    power_width: float = 0.35,
    signal_width: float = 0.25,
    edge_clearance: float = 0.40,
    clearance: float = 0.20,
) -> None:
    """Route all non-GND nets with DFM rules, stitch GND vias, and pour F.Cu/B.Cu GND zones."""
    promoted_nets: list[str] = []
    router: GridRouter | None = None
    last_err = ""
    for _ in range(6):
        for trk in list(board.GetTracks()):
            board.Delete(trk)
        router, failed_net, last_err = _attempt_route(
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
            signal_width=signal_width,
            edge_clearance=edge_clearance,
            clearance=clearance,
            promoted_nets=promoted_nets,
        )
        if failed_net is None:
            break
        if failed_net not in promoted_nets:
            promoted_nets.append(failed_net)
        else:
            break
    else:
        raise RuntimeError(last_err)

    if failed_net is not None or router is None:
        raise RuntimeError(last_err)

    # Board-wide GND stitching vias on a 9 mm grid (skipping keepouts/pads/tracks).
    gnd_net = net_items.get("GND")
    if gnd_net is not None:
        gnd_code = gnd_net.GetNetCode()
        gx_step = round(9.0 / router.step)
        for gy in range(8, router.ny - 8, gx_step):
            for gx in range(8, router.nx - 8, gx_step):
                if router.can_place_via(gx, gy, gnd_code):
                    vx, vy = router.to_mm(gx, gy)
                    add_via(board, vx, vy, gnd_net)
                    router.mark_via_obstacle(vx, vy, 0.70, gnd_code)

        pour_gnd_zones(
            board, gnd_net, x0, y0, x1, y1, edge_clearance=edge_clearance, clearance=clearance
        )

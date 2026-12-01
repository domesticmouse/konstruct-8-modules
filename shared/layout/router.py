"""2/4-layer A* router, DFM keepouts, and GND zone pour helpers (Python 3.9 compatible)."""

from __future__ import annotations

import heapq
import math
import time
from collections import deque
from collections.abc import Sequence

import pcbnew

from .fillet import enable_pth_and_via_teardrops, fillet_board_tracks


def _wide_clearance_offsets(tier: int) -> tuple[tuple[int, int], ...]:
    """Extra 0.25 mm grid offsets needed so wide tracks clear existing 0.25 mm tracks."""
    if tier >= 2:
        return ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1))
    if tier == 1:
        return ((-1, 0), (1, 0), (0, -1), (0, 1))
    return ()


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
    routing_layers: Sequence[int] = (pcbnew.F_Cu, pcbnew.B_Cu),
) -> tuple[float, float, float, float, float, float, set[int]]:
    """Return (cx, cy, x0, y0, x1, y1, router_layer_indices) in mm for a pad."""
    pos = pad.GetPosition()
    cx = pcbnew.ToMM(pos.x)
    cy = pcbnew.ToMM(pos.y)
    sz = pad.GetSize()
    x0, y0, x1, y1 = _rect_bbox(
        cx, cy, pcbnew.ToMM(sz.x), pcbnew.ToMM(sz.y), pad.GetOrientation().AsDegrees()
    )
    lset = pad.GetLayerSet()
    layers: set[int] = {idx for idx, pcb_lid in enumerate(routing_layers) if lset.Contains(pcb_lid)}
    return cx, cy, x0, y0, x1, y1, layers


def extract_keepout_circles(
    footprints: dict[str, pcbnew.FOOTPRINT],
    routing_layers: Sequence[int] = (pcbnew.F_Cu, pcbnew.B_Cu),
) -> list[tuple[int, float, float, float]]:
    """Extract footprint keepout circles mapped to active routing layer indices."""
    keepouts: list[tuple[int, float, float, float]] = []
    for fp in footprints.values():
        for zone in fp.Zones():
            lset = zone.GetLayerSet()
            lids: list[int] = [
                idx for idx, pcb_lid in enumerate(routing_layers) if lset.Contains(pcb_lid)
            ]
            if (
                len(routing_layers) >= 3
                and lset.Contains(pcbnew.F_Cu)
                and lset.Contains(pcbnew.B_Cu)
                and 2 not in lids
            ):
                lids.append(2)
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
    """Multi-layer A* router with exact SMD via keepouts and free THT layer transitions."""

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
        num_layers: int = 2,
    ) -> None:
        self.x0 = x0
        self.y0 = y0
        self.step = step
        self.track_width = track_width
        self.clearance = clearance
        self.num_layers = num_layers
        self.nx = round((x1 - x0) / step) + 1
        self.ny = round((y1 - y0) / step) + 1
        self.static_block = [bytearray(self.nx * self.ny) for _ in range(num_layers)]
        self.owner = [[-1] * (self.nx * self.ny) for _ in range(num_layers)]
        self.pad_net = [[-1] * (self.nx * self.ny) for _ in range(num_layers)]
        self.power_pad_net = [[-1] * (self.nx * self.ny) for _ in range(num_layers)]
        self.entry_pad_net = [[-1] * (self.nx * self.ny) for _ in range(num_layers)]
        self.via_block = bytearray(self.nx * self.ny)
        self.smd_via_block = bytearray(self.nx * self.ny)
        self.tht_pad_grid: dict[tuple[int, int], int] = {}
        self.last_hit_limit: bool = False

        edge_cells = math.ceil((edge_clearance + track_width * 0.5) / step)
        for layer in range(num_layers):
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
        power: bool = False,
        entry: bool = False,
    ) -> None:
        gx0 = max(0, math.floor((x0 - margin - self.x0) / self.step))
        gx1 = min(self.nx - 1, math.ceil((x1 + margin - self.x0) / self.step))
        gy0 = max(0, math.floor((y0 - margin - self.y0) / self.step))
        gy1 = min(self.ny - 1, math.ceil((y1 + margin - self.y0) / self.step))
        if entry:
            arr = self.entry_pad_net[layer]
        elif power:
            arr = self.power_pad_net[layer]
        else:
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

    def mark_via_block_circle(self, cx: float, cy: float, radius: float) -> None:
        """Prevent vias too close to any THT drill hole; same-net pads stay passable."""
        gx0 = max(0, math.floor((cx - radius - self.x0) / self.step))
        gx1 = min(self.nx - 1, math.ceil((cx + radius - self.x0) / self.step))
        gy0 = max(0, math.floor((cy - radius - self.y0) / self.step))
        gy1 = min(self.ny - 1, math.ceil((cy + radius - self.y0) / self.step))
        r2 = radius * radius
        for gy in range(gy0, gy1 + 1):
            dy2 = (self.y0 + gy * self.step - cy) ** 2
            row = gy * self.nx
            for gx in range(gx0, gx1 + 1):
                if (self.x0 + gx * self.step - cx) ** 2 + dy2 <= r2:
                    self.via_block[row + gx] = 1

    def mark_smd_via_block(
        self, x0: float, y0: float, x1: float, y1: float, margin: float = 0.32
    ) -> None:
        """Block exact grid coordinates inside an SMD pad from receiving vias (prevents VP-001)."""
        gx0 = max(0, math.floor((x0 - margin - self.x0) / self.step))
        gx1 = min(self.nx - 1, math.ceil((x1 + margin - self.x0) / self.step))
        gy0 = max(0, math.floor((y0 - margin - self.y0) / self.step))
        gy1 = min(self.ny - 1, math.ceil((y1 + margin - self.y0) / self.step))
        for gy in range(gy0, gy1 + 1):
            py = self.y0 + gy * self.step
            if py < y0 - margin or py > y1 + margin:
                continue
            row = gy * self.nx
            for gx in range(gx0, gx1 + 1):
                px = self.x0 + gx * self.step
                if x0 - margin <= px <= x1 + margin:
                    self.smd_via_block[row + gx] = 1

    def mark_via_obstacle(
        self,
        cx: float,
        cy: float,
        radius: float,
        net_code: int,
        rec_l0: set[int] | None = None,
        rec_l1: set[int] | None = None,
        rec_via: set[int] | None = None,
        rec_layers: Sequence[set[int]] | None = None,
    ) -> None:
        gx, gy = self.to_grid(cx, cy)
        idx = gy * self.nx + gx
        for layer in range(self.num_layers):
            if self.owner[layer][idx] == -1:
                self.owner[layer][idx] = net_code
            elif self.owner[layer][idx] != net_code:
                self.owner[layer][idx] = -2
            rec = (
                rec_layers[layer]
                if rec_layers is not None
                else (rec_l0 if layer == 0 else (rec_l1 if layer == 1 else None))
            )
            if rec is not None:
                rec.add(idx)
        self.via_block[idx] = 1
        if rec_via is not None:
            rec_via.add(idx)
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
                    for layer in range(self.num_layers):
                        if self.owner[layer][nidx] == -1:
                            self.owner[layer][nidx] = net_code
                        elif self.owner[layer][nidx] != net_code:
                            self.owner[layer][nidx] = -2
                        rec = (
                            rec_layers[layer]
                            if rec_layers is not None
                            else (rec_l0 if layer == 0 else (rec_l1 if layer == 1 else None))
                        )
                        if rec is not None:
                            rec.add(nidx)
                    self.via_block[nidx] = 1
                    if rec_via is not None:
                        rec_via.add(nidx)

    def mark_segment(
        self,
        layer: int,
        ax: float,
        ay: float,
        bx: float,
        by: float,
        width: float,
        net_code: int,
        rec_cells: set[int] | None = None,
        other_half_width: float | None = None,
    ) -> None:
        half_other = other_half_width if other_half_width is not None else self.track_width * 0.5
        r = width * 0.5 + self.clearance + half_other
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
                    if rec_cells is not None:
                        rec_cells.add(idx)

    def is_passable(
        self,
        layer: int,
        gx: int,
        gy: int,
        net_code: int,
        use_power: bool = False,
        pad_tier: int = 0,
    ) -> bool:
        if gx < 0 or gx >= self.nx or gy < 0 or gy >= self.ny:
            return False
        idx = gy * self.nx + gx
        if self.static_block[layer][idx]:
            return False
        own = self.owner[layer][idx]
        if own != -1 and own != net_code:
            return False
        tier = pad_tier if pad_tier > 0 else (1 if use_power else 0)
        if tier >= 2:
            pnet = self.entry_pad_net[layer][idx]
        elif tier == 1:
            pnet = self.power_pad_net[layer][idx]
        else:
            pnet = self.pad_net[layer][idx]
        if pnet != -1 and pnet != net_code:
            return False
        for hdx, hdy in _wide_clearance_offsets(tier):
            hx, hy = gx + hdx, gy + hdy
            if 0 <= hx < self.nx and 0 <= hy < self.ny:
                hidx = hy * self.nx + hx
                if self.static_block[layer][hidx]:
                    return False
                hov = self.owner[layer][hidx]
                if hov != -1 and hov != net_code:
                    return False
        return True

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
                for layer in range(self.num_layers):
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
                path: list[tuple[int, int, int]] = []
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
    copper_layers = board.GetCopperLayerCount()
    routing_pcb_layers = (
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

    gnd_net = net_items.get("GND")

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

    promoted_rank = {name: idx for idx, name in enumerate(promoted_nets)}

    def _voice_group(name: str) -> int:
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

    gnd_anchors: set[tuple[int, int]] = set()
    if gnd_net is not None:
        gnd_code = gnd_net.GetNetCode()
        gnd_anchors = {gp for gp, nc in router.tht_pad_grid.items() if nc == gnd_code}

    def _link_smd_gnd_pads(
        pads_to_link: Sequence[tuple[int, float, float]],
        max_steps: int,
        max_visited: int,
    ) -> tuple[int, list[tuple[int, float, float]]]:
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

    remaining_gnd_pads: list[tuple[int, float, float]] = [
        *cdec_gnd_pads,
        *priority_gnd_pads,
        *deferred_gnd_pads,
    ]
    if n_ly == 2 and gnd_net is not None and remaining_gnd_pads:
        forced_keys = {(round(px, 2), round(py, 2)) for _, px, py in forced_prelink_gnd_pads}
        prelink_2l: list[tuple[int, float, float]] = []
        other_2l: list[tuple[int, float, float]] = []
        for item in remaining_gnd_pads:
            _, px_g, py_g = item
            key = (round(px_g, 2), round(py_g, 2))
            is_near_ic_cap = key in cap_gnd_pad_keys and any(
                math.hypot(px_g - icx, py_g - icy) <= 5.0 for icx, icy in smd_ic_pad_coords
            )
            if key in ic_gnd_pad_keys or is_near_ic_cap or key in forced_keys:
                prelink_2l.append(item)
            else:
                other_2l.append(item)
        if prelink_2l:
            pre_2l, failed_pre_2l = _link_smd_gnd_pads(prelink_2l, max_steps=20, max_visited=2500)
            print(
                f"  Pre-linked {pre_2l}/{len(prelink_2l)} 2-layer IC/forced B.Cu SMD GND pads"
                " via local BFS.",
                flush=True,
            )
            remaining_gnd_pads = [*failed_pre_2l, *other_2l]
    if n_ly >= 3 and gnd_net is not None:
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
        for ncode_g, px_g, py_g in cdec_gnd_pads:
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

        pre_queue = [*cdec_fallback, *priority_gnd_pads, *deferred_gnd_pads]
        pre_linked, remaining_gnd_pads = _link_smd_gnd_pads(
            pre_queue, max_steps=28, max_visited=2500
        )
        tot_gnd = len(cdec_gnd_pads) + len(priority_gnd_pads) + len(deferred_gnd_pads)
        print(
            f"  Pre-linked {cdec_linked + pre_linked}/{tot_gnd} B.Cu SMD GND pads via local BFS.",
            flush=True,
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
            remaining_gnd_pads, max_steps=56, max_visited=4000
        )
        print(
            f"  Post-linked {linked_post}/{len(remaining_gnd_pads)} B.Cu SMD GND pads via local BFS"
            f" ({len(unlinked_post)} remaining).",
            flush=True,
        )

    return router, None, "", cell_penalty, unlinked_post


def _compute_cell_depths(valid_cells: list[tuple[int, int]]) -> dict[tuple[int, int], int]:
    """Compute 4-connected interior BFS depth (1 at boundary) for a set of grid cells."""
    valid_set = set(valid_cells)
    depth: dict[tuple[int, int], int] = {}
    queue: deque[tuple[int, int]] = deque()
    for gx, gy in valid_cells:
        if any(
            (gx + dx, gy + dy) not in valid_set
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
        ):
            depth[(gx, gy)] = 1
            queue.append((gx, gy))
    while queue:
        gx, gy = queue.popleft()
        next_d = depth[(gx, gy)] + 1
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = (gx + dx, gy + dy)
            if nb in valid_set and nb not in depth:
                depth[nb] = next_d
                queue.append(nb)
    return depth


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
) -> None:
    """Route all non-GND nets with DFM rules, stitch GND vias, and pour GND zones."""
    promoted_nets: list[str] = []
    seen_orders: set[tuple[str, ...]] = {()}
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

    # Board-wide GND stitching vias on a regular grid (skipping keepouts/pads/tracks).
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
                        pcbnew.ToMM(outlines[k][1].GetWidth())
                        * pcbnew.ToMM(outlines[k][1].GetHeight()),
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
            for _pass in range(2):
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
                    bx0_g = max(
                        2, math.floor((pcbnew.ToMM(bb.GetLeft()) - router.x0) / router.step)
                    )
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

    if enable_teardrops:
        td_pth, td_vias = enable_pth_and_via_teardrops(board)
        print(
            f"  Enabled KiCad teardrops on {td_pth} PTH pad(s) and {td_vias} via(s) "
            "(SMD pads off).",
            flush=True,
        )

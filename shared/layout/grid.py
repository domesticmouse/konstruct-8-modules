"""Occupancy grid, geometry extraction, and DFM keepout primitives (Python 3.9 compatible)."""

from __future__ import annotations

import math
from collections import deque
from collections.abc import Sequence
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pcbnew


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
    """Compute axis-aligned bounding box (x0, y0, x1, y1) of a rotated rectangle."""
    rad = math.radians(deg)
    c = abs(math.cos(rad))
    s = abs(math.sin(rad))
    bw = w * c + h * s
    bh = w * s + h * c
    return (cx - bw * 0.5, cy - bh * 0.5, cx + bw * 0.5, cy + bh * 0.5)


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


def extract_pad_geometry(
    pad: pcbnew.PAD,
    routing_layers: Sequence[int] | None = None,
) -> tuple[float, float, float, float, float, float, set[int]]:
    """Return (cx, cy, x0, y0, x1, y1, router_layer_indices) in mm for a pad."""
    import pcbnew

    if routing_layers is None:
        routing_layers = (pcbnew.F_Cu, pcbnew.B_Cu)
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
    routing_layers: Sequence[int] | None = None,
) -> list[tuple[int, float, float, float]]:
    """Extract footprint keepout circles mapped to active routing layer indices."""
    import pcbnew

    if routing_layers is None:
        routing_layers = (pcbnew.F_Cu, pcbnew.B_Cu)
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


class OccupancyGrid:
    """Multi-layer occupancy grid with exact SMD via keepouts and free THT layer transitions."""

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

"""Pure-Python unit tests for shared.layout.grid and shared.layout.astar (no pcbnew)."""

from __future__ import annotations

import math
import unittest

from shared.layout import GridRouter, OccupancyGrid
from shared.layout.astar import _merge_collinear_path, _voice_group
from shared.layout.grid import _compute_cell_depths, _rect_bbox, _wide_clearance_offsets


class TestGeometryAndKeepoutHelpers(unittest.TestCase):
    def test_rect_bbox_rotations(self) -> None:
        self.assertEqual(_rect_bbox(10.0, 20.0, 4.0, 2.0, 0.0), (8.0, 19.0, 12.0, 21.0))

        x0, y0, x1, y1 = _rect_bbox(10.0, 20.0, 4.0, 2.0, 90.0)
        self.assertAlmostEqual(x0, 9.0, places=6)
        self.assertAlmostEqual(y0, 18.0, places=6)
        self.assertAlmostEqual(x1, 11.0, places=6)
        self.assertAlmostEqual(y1, 22.0, places=6)

        half_45 = (4.0 + 2.0) * math.sqrt(0.5) * 0.5
        rx0, ry0, rx1, ry1 = _rect_bbox(0.0, 0.0, 4.0, 2.0, 45.0)
        self.assertAlmostEqual(rx0, -half_45, places=6)
        self.assertAlmostEqual(ry0, -half_45, places=6)
        self.assertAlmostEqual(rx1, half_45, places=6)
        self.assertAlmostEqual(ry1, half_45, places=6)

    def test_wide_clearance_offsets(self) -> None:
        self.assertEqual(_wide_clearance_offsets(0), ())
        self.assertEqual(len(_wide_clearance_offsets(1)), 4)
        self.assertEqual(len(_wide_clearance_offsets(2)), 8)

    def test_compute_cell_depths(self) -> None:
        cells_3x3 = [(gx, gy) for gx in range(3) for gy in range(3)]
        d3 = _compute_cell_depths(cells_3x3)
        self.assertEqual(d3[(1, 1)], 2)
        self.assertEqual(d3[(0, 0)], 1)

        cells_5x5 = [(gx, gy) for gx in range(5) for gy in range(5)]
        d5 = _compute_cell_depths(cells_5x5)
        self.assertEqual(d5[(2, 2)], 3)
        self.assertEqual(d5[(1, 2)], 2)
        self.assertEqual(d5[(0, 2)], 1)


class TestOccupancyGrid(unittest.TestCase):
    def test_coordinate_roundtrip_and_clamping(self) -> None:
        grid = OccupancyGrid(10.0, 20.0, 20.0, 30.0, step=0.25)
        self.assertEqual(grid.nx, 41)
        self.assertEqual(grid.ny, 41)
        self.assertEqual(grid.to_grid(12.5, 25.0), (10, 20))
        self.assertEqual(grid.to_mm(10, 20), (12.5, 25.0))
        self.assertEqual(grid.to_grid(-5.0, 999.0), (0, 40))

    def test_edge_clearance_and_static_obstacles(self) -> None:
        grid = OccupancyGrid(0.0, 0.0, 10.0, 10.0, step=0.25, edge_clearance=0.40)
        self.assertFalse(grid.is_passable(0, 0, 20, 1))
        self.assertFalse(grid.is_passable(0, 2, 20, 1))
        self.assertTrue(grid.is_passable(0, 3, 20, 1))

        grid.mark_static_circle(0, 5.0, 5.0, 0.60, block_via=False)
        gx, gy = grid.to_grid(5.0, 5.0)
        self.assertFalse(grid.is_passable(0, gx, gy, 1))
        self.assertTrue(grid.is_passable(1, gx, gy, 1))
        self.assertFalse(grid.can_place_via(gx, gy, 1))

        grid.mark_static_rect(1, 2.0, 2.0, 3.0, 3.0, margin=0.25, block_via=True)
        rx, ry = grid.to_grid(2.5, 2.5)
        self.assertFalse(grid.is_passable(1, rx, ry, 1))
        self.assertTrue(grid.via_block[ry * grid.nx + rx])

    def test_pad_tiers_and_multinet_overlap(self) -> None:
        grid = OccupancyGrid(0.0, 0.0, 10.0, 10.0, step=0.25)
        grid.mark_pad_box(0, 4.0, 4.0, 4.5, 4.5, margin=0.30, net_code=10)
        grid.mark_pad_box(0, 4.0, 4.0, 4.5, 4.5, margin=0.55, net_code=10, power=True)
        grid.mark_pad_box(0, 4.0, 4.0, 4.5, 4.5, margin=0.80, net_code=10, entry=True)

        # Outside signal margin (0.30) but inside power/entry margin
        gx_edge, gy_edge = grid.to_grid(5.0, 4.25)
        self.assertTrue(grid.is_passable(0, gx_edge, gy_edge, 20, pad_tier=0))
        self.assertFalse(grid.is_passable(0, gx_edge, gy_edge, 20, pad_tier=1))
        self.assertFalse(grid.is_passable(0, gx_edge, gy_edge, 20, pad_tier=2))
        self.assertTrue(grid.is_passable(0, gx_edge, gy_edge, 10, pad_tier=1))

        # Second net overlapping same pad box sets shared cell to -2 (blocked for both)
        grid.mark_pad_box(0, 4.0, 4.0, 4.5, 4.5, margin=0.30, net_code=11)
        gx_in, gy_in = grid.to_grid(4.25, 4.25)
        self.assertFalse(grid.is_passable(0, gx_in, gy_in, 10))
        self.assertFalse(grid.is_passable(0, gx_in, gy_in, 11))

    def test_via_blocking_and_segment_marking(self) -> None:
        grid = OccupancyGrid(0.0, 0.0, 12.0, 12.0, step=0.25)
        gx, gy = grid.to_grid(6.0, 6.0)
        self.assertTrue(grid.can_place_via(gx, gy, 1))

        grid.mark_smd_via_block(5.7, 5.7, 6.3, 6.3, margin=0.32)
        self.assertFalse(grid.can_place_via(gx, gy, 1))

        gx2, gy2 = grid.to_grid(9.0, 6.0)
        grid.mark_via_block_circle(9.0, 6.0, 0.50)
        self.assertFalse(grid.can_place_via(gx2, gy2, 1))

        rec_l0: set[int] = set()
        rec_l1: set[int] = set()
        rec_via: set[int] = set()
        grid.mark_via_obstacle(3.0, 3.0, 0.60, 7, rec_l0=rec_l0, rec_l1=rec_l1, rec_via=rec_via)
        self.assertTrue(rec_l0)
        self.assertEqual(rec_l0, rec_l1)
        self.assertEqual(rec_l0, rec_via)
        vx, vy = grid.to_grid(3.0, 3.0)
        self.assertTrue(grid.is_passable(0, vx, vy, 7))
        self.assertFalse(grid.is_passable(0, vx, vy, 8))

        seg_cells: set[int] = set()
        grid.mark_segment(0, 2.0, 8.0, 5.0, 8.0, 0.25, 4, rec_cells=seg_cells)
        grid.mark_segment(0, 2.0, 9.5, 2.0, 9.5, 0.25, 4, rec_cells=seg_cells)
        self.assertTrue(seg_cells)
        self.assertFalse(grid.line_passable(0, 8, 32, 20, 32, 5))
        self.assertTrue(grid.line_passable(0, 8, 32, 20, 32, 4))
        self.assertTrue(grid.line_passable(0, 12, 12, 12, 12, 7))
        self.assertTrue(grid.line_passable(0, 30, 30, 30, 30, 5))


class TestGridRouterAndHelpers(unittest.TestCase):
    def test_start_equals_target_and_straight_route(self) -> None:
        router = GridRouter(0.0, 0.0, 10.0, 10.0, step=0.25)
        self.assertEqual(router.route([(0, 10, 10)], {(0, 10, 10)}, 1), [(0, 10, 10)])
        self.assertIsNone(router.route([], {(0, 10, 10)}, 1))

        path = router.route([(0, 8, 20)], {(0, 20, 20)}, 1)
        self.assertIsNotNone(path)
        assert path is not None
        self.assertEqual(path[0], (0, 8, 20))
        self.assertEqual(path[-1], (0, 20, 20))

    def test_detour_around_wall_and_no_diagonal_corner_cut(self) -> None:
        router = GridRouter(0.0, 0.0, 10.0, 10.0, step=0.25)
        # Vertical wall on F_Cu (layer 0) from y=3..7 at x=5.0, plus B_Cu blocked too
        router.mark_static_rect(0, 4.9, 3.0, 5.1, 7.0)
        router.mark_static_rect(1, 4.9, 3.0, 5.1, 7.0)

        path = router.route([(0, 14, 20)], {(0, 26, 20)}, 1)
        self.assertIsNotNone(path)
        assert path is not None
        self.assertEqual(path[0], (0, 14, 20))
        self.assertEqual(path[-1], (0, 26, 20))
        for ly, gx, gy in path:
            if (ly, gx, gy) != path[0] and (ly, gx, gy) != path[-1]:
                self.assertTrue(router.is_passable(ly, gx, gy, 1))

        # Diagonal squeeze test: block (0, 15, 14) and (0, 14, 15) as well as B_Cu transition
        r2 = GridRouter(0.0, 0.0, 10.0, 10.0, step=0.25)
        for gy_w in range(3, 38):
            r2.static_block[0][gy_w * r2.nx + 20] = 1
            r2.static_block[1][gy_w * r2.nx + 20] = 1
        # Open a checkerboard diagonal gap at row 20, col 20 -> blocked orthogonals prevent cutting
        r2.static_block[0][20 * r2.nx + 20] = 0
        r2.static_block[0][20 * r2.nx + 19] = 1
        r2.static_block[0][21 * r2.nx + 20] = 1
        # Diagonal move from (19, 21) -> (20, 20) would cut across blocked (19, 20) and (20, 21)
        r2.static_block[0][20 * r2.nx + 19] = 1
        for x_b in range(r2.nx):
            r2.static_block[1][20 * r2.nx + x_b] = 1
        # Verify corner-cut check blocks direct jump when boxed in
        r3 = GridRouter(0.0, 0.0, 6.0, 6.0, step=0.25)
        r3.static_block[0][10 * r3.nx + 11] = 1
        r3.static_block[0][11 * r3.nx + 10] = 1
        r3.static_block[0][10 * r3.nx + 9] = 1
        r3.static_block[0][9 * r3.nx + 10] = 1
        r3.static_block[1][10 * r3.nx + 10] = 1
        r3.via_block[10 * r3.nx + 10] = 1
        self.assertIsNone(r3.route([(0, 10, 10)], {(0, 11, 11)}, 1))

    def test_multilayer_tht_transition_and_via_vs_smd_block(self) -> None:
        router = GridRouter(0.0, 0.0, 10.0, 10.0, step=0.25)
        # Layer 0 walled off vertically at x=5.0; layer 1 open
        router.mark_static_rect(0, 4.9, 0.0, 5.1, 10.0)
        # Block vias everywhere except around THT pad at (12, 20)
        router.via_block[:] = b"\x01" * len(router.via_block)
        router.tht_pad_grid[(12, 20)] = 3

        path = router.route([(0, 10, 20)], {(0, 26, 20)}, 3)
        # Can't return to layer 0 on the right because vias are blocked on the right
        self.assertIsNone(path)

        # Target on layer 1 succeeds via free THT pad transition at (12, 20)
        path_l1 = router.route([(0, 10, 20)], {(1, 26, 20)}, 3)
        self.assertIsNotNone(path_l1)
        assert path_l1 is not None
        self.assertIn((0, 12, 20), path_l1)
        self.assertIn((1, 12, 20), path_l1)

    def test_many_targets_unidirectional_limit_and_probe_mode(self) -> None:
        router = GridRouter(0.0, 0.0, 12.0, 12.0, step=0.25)
        targets = {(0, 30, gy) for gy in range(10, 28)}  # 18 targets -> single-dir A*
        path = router.route([(0, 10, 18)], targets, 2, max_expansions=5)
        self.assertIsNone(path)
        self.assertTrue(router.last_hit_limit)

        path_ok = router.route([(0, 10, 18)], targets, 2)
        self.assertIsNotNone(path_ok)
        self.assertFalse(router.last_hit_limit)

        # Probe mode: cross a dynamic net-5 segment while respecting base_owner
        p_router = GridRouter(0.0, 0.0, 10.0, 10.0, step=0.25)
        base_owner = [row.copy() for row in p_router.owner]
        base_via_block = bytearray(p_router.via_block)
        dyn_cells: set[int] = set()
        p_router.mark_segment(0, 5.0, 1.0, 5.0, 9.0, 0.25, 5, rec_cells=dyn_cells)
        p_router.mark_segment(1, 5.0, 1.0, 5.0, 9.0, 0.25, 5)
        dyn_owner: list[dict[int, set[int]]] = [{idx: {5} for idx in dyn_cells}, {}]

        self.assertIsNone(p_router.route([(0, 10, 20)], {(0, 30, 20)}, 6))
        probe_path = p_router.route(
            [(0, 10, 20)],
            {(0, 30, 20)},
            6,
            base_owner=base_owner,
            base_via_block=base_via_block,
            history_cost={5: 1},
            dyn_owner=dyn_owner,
        )
        self.assertIsNotNone(probe_path)

    def test_merge_collinear_path_and_voice_group(self) -> None:
        raw = [
            (0, 0, 0),
            (0, 1, 0),
            (0, 2, 0),
            (0, 3, 0),
            (0, 3, 1),
            (0, 3, 2),
            (1, 3, 2),
            (1, 4, 2),
            (1, 5, 2),
        ]
        self.assertEqual(
            _merge_collinear_path(raw),
            [(0, 0, 0), (0, 3, 0), (0, 3, 2), (1, 3, 2), (1, 5, 2)],
        )
        self.assertEqual(
            _merge_collinear_path(raw, junctions={(0, 2, 0)}),
            [(0, 0, 0), (0, 2, 0), (0, 3, 0), (0, 3, 2), (1, 3, 2), (1, 5, 2)],
        )
        self.assertEqual(_merge_collinear_path([(0, 1, 1), (0, 2, 1)]), [(0, 1, 1), (0, 2, 1)])

        self.assertEqual(_voice_group("S_OUT"), 0)
        self.assertEqual(_voice_group("TRIG_SNARE"), 0)
        self.assertEqual(_voice_group("F_VCO"), 1)
        self.assertEqual(_voice_group("ACC_FM"), 1)
        self.assertEqual(_voice_group("H_BPF"), 2)
        self.assertEqual(_voice_group("OUT_HHAT"), 2)
        self.assertEqual(_voice_group("K_RES"), 3)
        self.assertEqual(_voice_group("CLK_KICK"), 3)
        self.assertEqual(_voice_group("M_SUM"), 4)
        self.assertEqual(_voice_group("PHONES_MIX"), 4)
        self.assertEqual(_voice_group("+12V"), 5)


if __name__ == "__main__":
    unittest.main()

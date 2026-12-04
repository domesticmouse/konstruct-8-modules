"""Reusable KiCad 10 pcbnew layout, placement, routing, and preview helpers."""

from __future__ import annotations

from .astar import GridRouter
from .bootstrap import FP_DIR, KICAD_CLI, KICAD_PYTHON, custom_fp_dirs, ensure_kicad_python
from .grid import OccupancyGrid, extract_keepout_circles, extract_pad_geometry
from .netlist import parse_netlist, parse_schematic_unit1_uuids, parse_sexpr
from .preview import render_board_previews, render_zoomed_silk_previews
from .production import export_mainboard_production
from .standalone import StandaloneBoardConfig

try:
    import pcbnew as _pcbnew  # noqa: F401
except ModuleNotFoundError:
    __all__ = [
        "FP_DIR",
        "GridRouter",
        "KICAD_CLI",
        "KICAD_PYTHON",
        "OccupancyGrid",
        "StandaloneBoardConfig",
        "custom_fp_dirs",
        "ensure_kicad_python",
        "export_mainboard_production",
        "extract_keepout_circles",
        "extract_pad_geometry",
        "parse_netlist",
        "parse_schematic_unit1_uuids",
        "parse_sexpr",
        "render_board_previews",
        "render_zoomed_silk_previews",
    ]
else:
    from .board import (
        add_fiducials,
        add_keepout_guides,
        add_mounting_holes,
        assign_nets,
        create_base_board,
        get_footprint_field,
        load_footprint,
        populate_footprints,
    )
    from .fillet import enable_pth_and_via_teardrops, fillet_board_tracks
    from .placement import (
        load_placement,
        mounting_holes_to_board_coords,
        placement_to_board_coords,
        save_placement,
        sync_placement_from_pcb,
        validate_placement,
    )
    from .router import route_and_pour_board
    from .silk import (
        apply_silk_layout_file,
        apply_value_silkscreen,
        inspect_pcb_silkscreen,
        restamp_silk_only,
        show_silk_layout,
        sync_silk_layout_from_pcb,
    )
    from .standalone import build_standalone_board, run_standalone_cli
    from .zones import add_track, add_via, pour_gnd_zones

    __all__ = [
        "FP_DIR",
        "GridRouter",
        "KICAD_CLI",
        "KICAD_PYTHON",
        "OccupancyGrid",
        "StandaloneBoardConfig",
        "add_fiducials",
        "add_keepout_guides",
        "add_mounting_holes",
        "add_track",
        "add_via",
        "apply_silk_layout_file",
        "apply_value_silkscreen",
        "assign_nets",
        "build_standalone_board",
        "create_base_board",
        "custom_fp_dirs",
        "enable_pth_and_via_teardrops",
        "ensure_kicad_python",
        "export_mainboard_production",
        "extract_keepout_circles",
        "extract_pad_geometry",
        "fillet_board_tracks",
        "get_footprint_field",
        "inspect_pcb_silkscreen",
        "load_footprint",
        "load_placement",
        "mounting_holes_to_board_coords",
        "parse_netlist",
        "parse_schematic_unit1_uuids",
        "parse_sexpr",
        "placement_to_board_coords",
        "populate_footprints",
        "pour_gnd_zones",
        "render_board_previews",
        "render_zoomed_silk_previews",
        "restamp_silk_only",
        "route_and_pour_board",
        "run_standalone_cli",
        "save_placement",
        "show_silk_layout",
        "sync_placement_from_pcb",
        "sync_silk_layout_from_pcb",
        "validate_placement",
    ]

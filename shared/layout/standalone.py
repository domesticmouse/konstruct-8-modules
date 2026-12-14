"""Shared staged 2-layer KiCad 10 PCB driver for Konstruct-8 Standalone modules."""

from __future__ import annotations

import argparse
import pathlib
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    import pcbnew


@dataclass(frozen=True)
class StandaloneBoardConfig:
    """Configuration for a 2-layer Standalone module layout script."""

    module_dir: pathlib.Path
    stem: str
    title: str
    board_title: str | None = None
    revision: str = "v1.0"
    company: str = "Konstruct-8 Rebuild"
    dnp_prefixes: tuple[str, ...] = ("TP",)
    power_nets: tuple[str, ...] | None = None
    initial_promoted_nets: tuple[str, ...] = ()
    kicad_subdir: str = "kicad"
    analysis_subdir: str = "analysis"
    production_subdir: str = "production"
    placement_name: str = "placement.json"
    silk_layout_name: str = "silk_layout.json"

    @property
    def kicad_dir(self) -> pathlib.Path:
        return self.module_dir / self.kicad_subdir

    @property
    def analysis_dir(self) -> pathlib.Path:
        return self.module_dir / self.analysis_subdir

    @property
    def production_dir(self) -> pathlib.Path:
        return self.module_dir / self.production_subdir

    @property
    def net_path(self) -> pathlib.Path:
        return self.kicad_dir / f"{self.stem}.net"

    @property
    def sch_path(self) -> pathlib.Path:
        return self.kicad_dir / f"{self.stem}.kicad_sch"

    @property
    def pcb_path(self) -> pathlib.Path:
        return self.kicad_dir / f"{self.stem}.kicad_pcb"

    @property
    def bom_src_path(self) -> pathlib.Path:
        return self.kicad_dir / f"{self.stem}_jlcpcb_bom.csv"

    @property
    def placement_path(self) -> pathlib.Path:
        return self.module_dir / self.placement_name

    @property
    def silk_layout_path(self) -> pathlib.Path:
        return self.module_dir / self.silk_layout_name

    @property
    def resolved_board_title(self) -> str:
        if self.board_title is not None:
            return self.board_title
        return f"{self.title} {self.revision}"


def build_standalone_board(
    cfg: StandaloneBoardConfig,
    *,
    place_only: bool = False,
) -> tuple[pcbnew.BOARD, dict[str, Any], list[str]]:
    """Build a Standalone module PCB from its netlist and placement.json."""
    from .board import (
        add_fiducials,
        add_keepout_guides,
        add_mounting_holes,
        assign_nets,
        create_base_board,
        populate_footprints,
    )
    from .bootstrap import custom_fp_dirs
    from .netlist import parse_netlist, parse_schematic_unit1_uuids
    from .placement import (
        load_placement,
        mounting_holes_to_board_coords,
        placement_to_board_coords,
        validate_placement,
    )
    from .router import route_and_pour_board
    from .silk import apply_silk_layout_file, apply_value_silkscreen

    placement_data = load_placement(cfg.placement_path)
    x0, y0 = (float(v) for v in placement_data["board_origin_mm"])
    bw, bh = (float(v) for v in placement_data["board_size_mm"])
    x1, y1 = x0 + bw, y0 + bh

    components, nets = parse_netlist(cfg.net_path, dnp_prefixes=cfg.dnp_prefixes)
    sch_uuids = parse_schematic_unit1_uuids(cfg.sch_path) if cfg.sch_path.exists() else None
    part_coords, fid_coords = placement_to_board_coords(placement_data)
    hole_coords = mounting_holes_to_board_coords(placement_data)

    board = create_base_board(
        cfg.pcb_path,
        x0,
        y0,
        x1,
        y1,
        title=cfg.title,
        revision=cfg.revision,
        company=cfg.company,
    )

    footprints = populate_footprints(
        board,
        components,
        part_coords,
        custom_fp_dirs=custom_fp_dirs(),
        sch_uuids=sch_uuids,
    )
    if fid_coords:
        add_fiducials(board, fid_coords, is_back=True)
    if hole_coords:
        add_mounting_holes(board, hole_coords)
    net_items, _ = assign_nets(board, footprints, nets)

    keepouts = placement_data.get("keepouts", {})
    if place_only:
        add_keepout_guides(board, x0, y0, keepouts)

    errors = validate_placement(board, components, placement_data)
    if errors:
        print(f"\nPlacement validation failed ({len(errors)} issue(s)):")
        for err in errors:
            print(f"  - {err}")
        board.Save(str(cfg.pcb_path))
        return board, placement_data, errors

    if not place_only and cfg.silk_layout_path.exists():
        pinned, auto = apply_silk_layout_file(board, cfg.silk_layout_path, restamp_fab_notes=True)
        print(f"Applied {cfg.silk_layout_path.name}: {pinned} pinned, {auto} auto-placed.")
    else:
        unplaced_silk = apply_value_silkscreen(
            board,
            footprints,
            x0,
            y0,
            keepouts=keepouts,
            board_title=cfg.resolved_board_title,
            board_size=(bw, bh),
            add_fab_notes=True,
        )
        if unplaced_silk:
            msg = (
                f"Unplaced value silkscreen labels ({len(unplaced_silk)}): "
                f"{', '.join(unplaced_silk)}"
            )
            print(f"\n{msg}")
            board.Save(str(cfg.pcb_path))
            return board, placement_data, [msg]

    if not place_only:
        qr_rects: list[tuple[int, float, float, float, float]] = []
        for side_idx, key in ((0, "qr_front"), (1, "qr_back")):
            qr = keepouts.get(key)
            if qr is not None:
                qr_rects.append(
                    (
                        side_idx,
                        x0 + float(qr["x0"]),
                        y0 + float(qr["y0"]),
                        x0 + float(qr["x1"]),
                        y0 + float(qr["y1"]),
                    )
                )
        route_kwargs: dict[str, Any] = {"qr_rects": qr_rects}
        if cfg.power_nets is not None:
            route_kwargs["power_nets"] = cfg.power_nets
        if cfg.initial_promoted_nets:
            route_kwargs["initial_promoted_nets"] = cfg.initial_promoted_nets
        route_and_pour_board(
            board,
            footprints,
            net_items,
            x0,
            y0,
            x1,
            y1,
            **route_kwargs,
        )

    board.Save(str(cfg.pcb_path))
    stage = "Stage 1 place-only" if place_only else "Stage 2 routed"
    print(f"\nSaved PCB: {cfg.pcb_path} ({stage})")
    return board, placement_data, []


def run_standalone_cli(cfg: StandaloneBoardConfig, argv: list[str] | None = None) -> int:
    """CLI entrypoint for Stage 1/2 build, Stage 3 silkscreen hooks, and production export."""
    from .placement import load_placement, sync_placement_from_pcb
    from .preview import render_board_previews
    from .production import export_mainboard_production
    from .silk import (
        inspect_pcb_silkscreen,
        restamp_silk_only,
        show_silk_layout,
        sync_silk_layout_from_pcb,
    )

    parser = argparse.ArgumentParser(description=f"{cfg.title} staged 2-layer PCB builder.")
    parser.add_argument(
        "--place-only",
        action="store_true",
        help="Stage 1 only: place components, validate clearances, save PCB, and render previews.",
    )
    parser.add_argument(
        "--no-preview",
        action="store_true",
        help="Skip rendering mm-ruler PNG previews.",
    )
    parser.add_argument(
        "--sync-placement",
        action="store_true",
        help=f"Pull manual footprint moves from {cfg.pcb_path.name} back into placement.json.",
    )
    parser.add_argument(
        "--silk-only",
        action="store_true",
        help="Stage 3: restamp silk_layout.json in place without changing copper, vias, or zones.",
    )
    parser.add_argument(
        "--restamp-fab-notes",
        action="store_true",
        help="With --silk-only, strip and restamp B.Fab fabrication notes cleanly below Edge.Cuts.",
    )
    parser.add_argument(
        "--sync-silk",
        action="store_true",
        help="Stage 3: extract current PCB silkscreen moves back into silk_layout.json.",
    )
    parser.add_argument(
        "--show-silk",
        nargs="*",
        metavar="REF",
        default=None,
        help="Stage 3: print all silkscreen items or <= 5 mm neighborhood details for REF...",
    )
    parser.add_argument(
        "--check-silk",
        action="store_true",
        help=f"Stage 3: run silk_annotator.py --inspect on {cfg.pcb_path.name}.",
    )
    parser.add_argument(
        "--export-production",
        action="store_true",
        help=(
            "Export JLCPCB Gerbers, Excellon drills, zip, BOM, and BOM-filtered CPL to production/."
        ),
    )
    args = parser.parse_args(argv)

    if args.sync_placement:
        changed = sync_placement_from_pcb(cfg.pcb_path, cfg.placement_path)
        print(
            f"Synced {changed} footprint change(s) from {cfg.pcb_path.name} "
            f"into {cfg.placement_path.name}"
        )
        return 0

    if args.sync_silk:
        _, ok = sync_silk_layout_from_pcb(cfg.pcb_path, cfg.silk_layout_path)
        return 0 if ok else 1

    if args.show_silk is not None:
        return show_silk_layout(cfg.pcb_path, args.show_silk)

    if args.check_silk:
        return 0 if inspect_pcb_silkscreen(cfg.pcb_path) else 1

    if args.silk_only:
        if not cfg.silk_layout_path.exists():
            print(f"ERROR: Missing silk layout file: {cfg.silk_layout_path}")
            return 1
        _, _, ok = restamp_silk_only(
            cfg.pcb_path, cfg.silk_layout_path, restamp_fab_notes=args.restamp_fab_notes
        )
        if not ok:
            return 1
        if not args.no_preview:
            placement_data = load_placement(cfg.placement_path)
            bw, bh = (float(v) for v in placement_data["board_size_mm"])
            render_board_previews(
                cfg.pcb_path,
                cfg.analysis_dir,
                prefix="silk",
                board_size=(bw, bh),
                silk_layout_path=cfg.silk_layout_path,
            )
        return 0

    if args.export_production:
        summary = export_mainboard_production(
            cfg.pcb_path, cfg.bom_src_path, cfg.production_dir, cfg.stem, smd_side="back"
        )
        print(
            f"Exported production package to {cfg.production_dir}:\n"
            f"  Gerbers/drills: {len(summary['gerber_files'])} files "
            f"-> {summary['zip_path'].name}\n"
            f"  JLCPCB BOM:     {summary['bom_path'].name} "
            f"({summary['bom_rows']} grouped rows, {summary['smd_parts']} SMDs)\n"
            f"  JLCPCB CPL:     {summary['cpl_path'].name} ({summary['cpl_rows']} rows, 0 orphans)"
        )
        return 0

    _, placement_data, errors = build_standalone_board(cfg, place_only=args.place_only)
    if errors:
        return 1

    if not args.no_preview:
        bw, bh = (float(v) for v in placement_data["board_size_mm"])
        prefix = "placement" if args.place_only else "routed"
        render_board_previews(
            cfg.pcb_path,
            cfg.analysis_dir,
            prefix=prefix,
            board_size=(bw, bh),
            silk_layout_path=cfg.silk_layout_path if cfg.silk_layout_path.exists() else None,
        )

    return 0

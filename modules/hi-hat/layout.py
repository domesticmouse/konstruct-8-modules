#!/usr/bin/env python3
"""Staged 2-layer KiCad 10 PCB generator for the Konstruct-8 Hi-Hat Standalone module."""

from __future__ import annotations

import argparse
import pathlib
import sys

MODULE_DIR = pathlib.Path(__file__).resolve().parent
REPO_ROOT = MODULE_DIR.parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.layout.bootstrap import ensure_kicad_python  # noqa: E402

ensure_kicad_python()

import pcbnew  # noqa: E402

from shared.layout import (  # noqa: E402
    add_fiducials,
    add_keepout_guides,
    apply_silk_layout_file,
    apply_value_silkscreen,
    assign_nets,
    create_base_board,
    custom_fp_dirs,
    export_mainboard_production,
    inspect_pcb_silkscreen,
    load_placement,
    parse_netlist,
    parse_schematic_unit1_uuids,
    placement_to_board_coords,
    populate_footprints,
    render_board_previews,
    restamp_silk_only,
    route_and_pour_board,
    show_silk_layout,
    sync_placement_from_pcb,
    sync_silk_layout_from_pcb,
    validate_placement,
)

KICAD_DIR = MODULE_DIR / "kicad"
ANALYSIS_DIR = MODULE_DIR / "analysis"
PRODUCTION_DIR = MODULE_DIR / "production"
NET_PATH = KICAD_DIR / "hi_hat.net"
SCH_PATH = KICAD_DIR / "hi_hat.kicad_sch"
PCB_PATH = KICAD_DIR / "hi_hat.kicad_pcb"
BOM_SRC_PATH = KICAD_DIR / "hi_hat_jlcpcb_bom.csv"
PLACEMENT_PATH = MODULE_DIR / "placement.json"
SILK_LAYOUT_PATH = MODULE_DIR / "silk_layout.json"


def _relieve_xs3_sleeve_thermal(board: pcbnew.BOARD, x0: float, y0: float) -> bool:
    """Nudge tracks around XS3.S and XS1.S so F.Cu/B.Cu GND pours form >= 2 thermal spokes."""
    moved = False
    degenerate: list[pcbnew.PCB_TRACK] = []
    for trk in list(board.GetTracks()):
        if isinstance(trk, pcbnew.PCB_VIA) or not isinstance(trk, pcbnew.PCB_TRACK):
            continue
        layer = trk.GetLayer()
        net = trk.GetNetname()
        for setter, getter in (
            (trk.SetStart, trk.GetStart),
            (trk.SetEnd, trk.GetEnd),
        ):
            pt = getter()
            lx, ly = pt.x / 1e6 - x0, pt.y / 1e6 - y0
            if layer == pcbnew.B_Cu and net == "DECAY_POT_BOT":
                if abs(lx - 32.50) < 0.02 and abs(ly - 73.50) < 0.02:
                    setter(pcbnew.VECTOR2I(pcbnew.FromMM(x0 + 32.50), pcbnew.FromMM(y0 + 75.50)))
                    moved = True
                elif abs(lx - 30.75) < 0.02 and abs(ly - 75.25) < 0.02:
                    setter(pcbnew.VECTOR2I(pcbnew.FromMM(x0 + 30.75), pcbnew.FromMM(y0 + 77.25)))
                    moved = True
            elif layer == pcbnew.F_Cu and net == "VCA_OUT":
                if abs(lx - 28.75) < 0.02 and abs(ly - 74.00) < 0.02:
                    setter(pcbnew.VECTOR2I(pcbnew.FromMM(x0 + 27.75), pcbnew.FromMM(y0 + 73.00)))
                    moved = True
                elif abs(lx - 30.50) < 0.02 and abs(ly - 74.00) < 0.02:
                    setter(pcbnew.VECTOR2I(pcbnew.FromMM(x0 + 29.50), pcbnew.FromMM(y0 + 73.00)))
                    moved = True
            elif layer == pcbnew.B_Cu and net == "ACC_NORM":
                if abs(lx - 17.50) < 0.02 and abs(ly - 91.00) < 0.02:
                    setter(pcbnew.VECTOR2I(pcbnew.FromMM(x0 + 17.00), pcbnew.FromMM(y0 + 91.00)))
                    moved = True
                elif (abs(lx - 17.50) < 0.02 and abs(ly - 93.25) < 0.02) or (
                    abs(lx - 17.25) < 0.02 and abs(ly - 93.50) < 0.02
                ):
                    setter(pcbnew.VECTOR2I(pcbnew.FromMM(x0 + 17.00), pcbnew.FromMM(y0 + 93.25)))
                    moved = True
        if trk.GetStart() == trk.GetEnd():
            degenerate.append(trk)
    for trk in degenerate:
        board.Remove(trk)
    if moved:
        board.BuildConnectivity()
        pcbnew.ZONE_FILLER(board).Fill(board.Zones())
        board.BuildConnectivity()
    return moved


def build_board(place_only: bool = False) -> tuple[pcbnew.BOARD, dict, list[str]]:
    """Build Hi-Hat PCB from hi_hat.net + placement.json, optionally routing & pouring."""
    placement_data = load_placement(PLACEMENT_PATH)
    x0, y0 = (float(v) for v in placement_data["board_origin_mm"])
    bw, bh = (float(v) for v in placement_data["board_size_mm"])
    x1, y1 = x0 + bw, y0 + bh

    components, nets = parse_netlist(NET_PATH, dnp_prefixes=("TP",))
    sch_uuids = parse_schematic_unit1_uuids(SCH_PATH) if SCH_PATH.exists() else None
    part_coords, fid_coords = placement_to_board_coords(placement_data)

    board = create_base_board(
        PCB_PATH,
        x0,
        y0,
        x1,
        y1,
        title="Konstruct-8 Hi-Hat",
        revision="v1.0",
        company="Konstruct-8 Rebuild",
    )

    footprints = populate_footprints(
        board,
        components,
        part_coords,
        custom_fp_dirs=custom_fp_dirs(),
        sch_uuids=sch_uuids,
    )
    add_fiducials(board, fid_coords, is_back=True)
    net_items, _ = assign_nets(board, footprints, nets)

    keepouts = placement_data.get("keepouts", {})
    if place_only:
        add_keepout_guides(board, x0, y0, keepouts)

    errors = validate_placement(board, components, placement_data)
    if errors:
        print(f"\nPlacement validation failed ({len(errors)} issue(s)):")
        for err in errors:
            print(f"  - {err}")
        board.Save(str(PCB_PATH))
        return board, placement_data, errors

    if not place_only and SILK_LAYOUT_PATH.exists():
        pinned, auto = apply_silk_layout_file(board, SILK_LAYOUT_PATH, restamp_fab_notes=True)
        print(f"Applied {SILK_LAYOUT_PATH.name}: {pinned} pinned, {auto} auto-placed.")
    else:
        unplaced_silk = apply_value_silkscreen(
            board,
            footprints,
            x0,
            y0,
            keepouts=keepouts,
            board_title="Hi-Hat v1.0",
            board_size=(bw, bh),
            add_fab_notes=True,
        )
        if unplaced_silk:
            msg = (
                f"Unplaced value silkscreen labels ({len(unplaced_silk)}): "
                f"{', '.join(unplaced_silk)}"
            )
            print(f"\n{msg}")
            board.Save(str(PCB_PATH))
            return board, placement_data, [msg]

    if not place_only:
        qr_rects: list[tuple[int, float, float, float, float]] = []
        for key, side in (("qr_front", 0), ("qr_back", 1)):
            qr = keepouts.get(key)
            if qr is not None:
                qr_rects.append(
                    (
                        side,
                        x0 + float(qr["x0"]),
                        y0 + float(qr["y0"]),
                        x0 + float(qr["x1"]),
                        y0 + float(qr["y1"]),
                    )
                )
        route_and_pour_board(
            board,
            footprints,
            net_items,
            x0,
            y0,
            x1,
            y1,
            qr_rects=qr_rects,
        )
        _relieve_xs3_sleeve_thermal(board, x0, y0)

    board.Save(str(PCB_PATH))
    print(f"\nSaved PCB: {PCB_PATH} ({'Stage 1 place-only' if place_only else 'Stage 2 routed'})")
    return board, placement_data, []


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for Stage 1/2 build, Stage 3 silkscreen hooks, and production export."""
    parser = argparse.ArgumentParser(description="Konstruct-8 Hi-Hat staged 2-layer PCB builder.")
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
        help="Pull manual footprint moves from hi_hat.kicad_pcb back into placement.json.",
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
        help="Stage 3: run silk_annotator.py --inspect on hi_hat.kicad_pcb.",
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
        changed = sync_placement_from_pcb(PCB_PATH, PLACEMENT_PATH)
        print(
            f"Synced {changed} footprint change(s) from {PCB_PATH.name} into {PLACEMENT_PATH.name}"
        )
        return 0

    if args.sync_silk:
        _, ok = sync_silk_layout_from_pcb(PCB_PATH, SILK_LAYOUT_PATH)
        return 0 if ok else 1

    if args.show_silk is not None:
        return show_silk_layout(PCB_PATH, args.show_silk)

    if args.check_silk:
        return 0 if inspect_pcb_silkscreen(PCB_PATH) else 1

    if args.silk_only:
        if not SILK_LAYOUT_PATH.exists():
            print(f"ERROR: Missing silk layout file: {SILK_LAYOUT_PATH}")
            return 1
        _, _, ok = restamp_silk_only(
            PCB_PATH, SILK_LAYOUT_PATH, restamp_fab_notes=args.restamp_fab_notes
        )
        if not ok:
            return 1
        if not args.no_preview:
            placement_data = load_placement(PLACEMENT_PATH)
            bw, bh = (float(v) for v in placement_data["board_size_mm"])
            render_board_previews(
                PCB_PATH,
                ANALYSIS_DIR,
                prefix="silk",
                board_size=(bw, bh),
                silk_layout_path=SILK_LAYOUT_PATH,
            )
        return 0

    if args.export_production:
        summary = export_mainboard_production(
            PCB_PATH, BOM_SRC_PATH, PRODUCTION_DIR, "hi_hat", smd_side="back"
        )
        print(
            f"Exported production package to {PRODUCTION_DIR}:\n"
            f"  Gerbers/drills: {len(summary['gerber_files'])} files "
            f"-> {summary['zip_path'].name}\n"
            f"  JLCPCB BOM:     {summary['bom_path'].name} "
            f"({summary['bom_rows']} grouped rows, {summary['smd_parts']} SMDs)\n"
            f"  JLCPCB CPL:     {summary['cpl_path'].name} ({summary['cpl_rows']} rows, 0 orphans)"
        )
        return 0

    _, placement_data, errors = build_board(place_only=args.place_only)
    if errors:
        return 1

    if not args.no_preview:
        bw, bh = (float(v) for v in placement_data["board_size_mm"])
        prefix = "placement" if args.place_only else "routed"
        render_board_previews(
            PCB_PATH,
            ANALYSIS_DIR,
            prefix=prefix,
            board_size=(bw, bh),
            silk_layout_path=SILK_LAYOUT_PATH if SILK_LAYOUT_PATH.exists() else None,
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

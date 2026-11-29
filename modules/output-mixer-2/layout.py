#!/usr/bin/env python3
"""Staged 2-layer KiCad 10 PCB generator for the Konstruct-8 Output Mixer 2 Standalone module."""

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
    apply_value_silkscreen,
    assign_nets,
    create_base_board,
    custom_fp_dirs,
    load_placement,
    parse_netlist,
    parse_schematic_unit1_uuids,
    placement_to_board_coords,
    populate_footprints,
    render_board_previews,
    route_and_pour_board,
    sync_placement_from_pcb,
    validate_placement,
)

KICAD_DIR = MODULE_DIR / "kicad"
ANALYSIS_DIR = MODULE_DIR / "analysis"
NET_PATH = KICAD_DIR / "output_mixer_2.net"
SCH_PATH = KICAD_DIR / "output_mixer_2.kicad_sch"
PCB_PATH = KICAD_DIR / "output_mixer_2.kicad_pcb"
PLACEMENT_PATH = MODULE_DIR / "placement.json"

MIXER_POWER_NETS = (
    "+12V_MIX",
    "-12V_MIX",
    "+12V_HP",
    "-12V_HP",
    "PWR_IN_POS",
    "PWR_IN_NEG",
    "PWR_PROT_POS",
    "PWR_PROT_NEG",
)


def build_board(place_only: bool = False) -> tuple[pcbnew.BOARD, dict, list[str]]:
    """Build Output Mixer 2 PCB from output_mixer_2.net + placement.json."""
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
        title="Konstruct-8 Output Mixer 2",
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
    add_keepout_guides(board, x0, y0, keepouts)

    errors = validate_placement(board, components, placement_data)
    if errors:
        print(f"\nPlacement validation failed ({len(errors)} issue(s)):")
        for err in errors:
            print(f"  - {err}")
        board.Save(str(PCB_PATH))
        return board, placement_data, errors

    unplaced_silk = apply_value_silkscreen(board, footprints, x0, y0, keepouts=keepouts)
    if unplaced_silk:
        msg = f"Unplaced value silkscreen labels ({len(unplaced_silk)}): {', '.join(unplaced_silk)}"
        print(f"\n{msg}")
        board.Save(str(PCB_PATH))
        return board, placement_data, [msg]

    if not place_only:
        qr_rects: list[tuple[int, float, float, float, float]] = []
        qr = keepouts.get("qr_back")
        if qr is not None:
            qr_rects.append(
                (
                    1,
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
            power_nets=MIXER_POWER_NETS,
        )

    board.Save(str(PCB_PATH))
    print(f"\nSaved PCB: {PCB_PATH} ({'Stage 1 place-only' if place_only else 'Stage 2 routed'})")
    return board, placement_data, []


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint supporting --place-only, --sync-placement, and Stage 2 routing."""
    parser = argparse.ArgumentParser(
        description="Konstruct-8 Output Mixer 2 staged 2-layer PCB builder."
    )
    parser.add_argument(
        "--place-only",
        action="store_true",
        help="Stage 1 only: place components, validate clearances, save PCB, and render previews.",
    )
    parser.add_argument(
        "--no-preview",
        action="store_true",
        help="Skip rendering mm-ruler PNG previews after --place-only.",
    )
    parser.add_argument(
        "--sync-placement",
        action="store_true",
        help="Pull manual footprint moves from output_mixer_2.kicad_pcb back into placement.json.",
    )
    args = parser.parse_args(argv)

    if args.sync_placement:
        changed = sync_placement_from_pcb(PCB_PATH, PLACEMENT_PATH)
        print(
            f"Synced {changed} footprint change(s) from {PCB_PATH.name} into {PLACEMENT_PATH.name}"
        )
        return 0

    _, placement_data, errors = build_board(place_only=args.place_only)
    if errors:
        return 1

    if not args.no_preview:
        bw, bh = (float(v) for v in placement_data["board_size_mm"])
        prefix = "placement" if args.place_only else "routed"
        render_board_previews(PCB_PATH, ANALYSIS_DIR, prefix=prefix, board_size=(bw, bh))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Staged 4-layer KiCad 10 PCB generator for the Konstruct-8 54 HP Combined unit."""

from __future__ import annotations

import argparse
import json
import math
import pathlib
import re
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
    add_mounting_holes,
    apply_silk_layout_file,
    apply_value_silkscreen,
    assign_nets,
    create_base_board,
    custom_fp_dirs,
    export_mainboard_production,
    inspect_pcb_silkscreen,
    load_footprint,
    load_placement,
    mounting_holes_to_board_coords,
    parse_netlist,
    parse_schematic_unit1_uuids,
    placement_to_board_coords,
    populate_footprints,
    render_board_previews,
    restamp_silk_only,
    route_and_pour_board,
    save_placement,
    show_silk_layout,
    sync_placement_from_pcb,
    sync_silk_layout_from_pcb,
    validate_placement,
)
from shared.layout.placement import _footprint_body_box, _rect_gap, _rect_overlap  # noqa: E402
from shared.layout.router import extract_pad_geometry  # noqa: E402

KICAD_DIR = MODULE_DIR / "kicad"
ANALYSIS_DIR = MODULE_DIR / "analysis"
PRODUCTION_DIR = MODULE_DIR / "production"
NET_PATH = KICAD_DIR / "combined_unit.net"
SCH_PATH = KICAD_DIR / "combined_unit.kicad_sch"
PCB_PATH = KICAD_DIR / "combined_unit.kicad_pcb"
BOM_SRC_PATH = KICAD_DIR / "combined_unit_jlcpcb_bom.csv"
PLACEMENT_PATH = MODULE_DIR / "placement.json"
SILK_LAYOUT_PATH = MODULE_DIR / "silk_layout.json"
PANEL_SPEC_PATH = MODULE_DIR / "prototype_sketches" / "hud" / "panel_svg_spec.md"

BOARD_ORIGIN_MM = (30.0, 50.0)
BOARD_SIZE_MM = (270.0, 108.0)
PANEL_SIZE_MM = (274.0, 128.5)
PANEL_HP = 54

POWER_NETS = (
    "+12V_KICK",
    "-12V_KICK",
    "+12V_SNARE",
    "-12V_SNARE",
    "+12V_HHAT",
    "-12V_HHAT",
    "+12V_FM",
    "-12V_FM",
    "+12V_MIX",
    "-12V_MIX",
    "+12V_HP",
    "-12V_HP",
    "PWR_IN_POS",
    "PWR_IN_NEG",
    "PWR_PROT_POS",
    "PWR_PROT_NEG",
)

C1_TO_NET_REF = {
    "K_LED": "K_D_TRIG",
    "S_LED": "S_D_TRIG",
    "H_LED": "H_D_TRIG",
    "F_LED": "F_D_TRIG",
    "M_LED": "M_D_SIG",
}

SECTION_BOUNDS = {
    "K": (2.0, 1.0, 156.0, 26.8),
    "S": (2.0, 27.2, 118.5, 52.5),
    "H": (2.0, 52.8, 152.0, 77.0),
    "F": (2.0, 77.5, 152.0, 107.0),
    "M": (162.0, 1.0, 268.5, 107.0),
    "GLOBAL": (116.0, 1.0, 268.5, 107.0),
}


def _load_c1_spec() -> dict:
    text = PANEL_SPEC_PATH.read_text(encoding="utf-8")
    match = re.search(r"```json\s*(\{.*?\})\s*```", text, re.S)
    if not match:
        raise RuntimeError(f"Could not find JSON spec block in {PANEL_SPEC_PATH}")
    return json.loads(match.group(1))


def _section_for_ref(ref: str) -> str:
    if ref.startswith(("K_", "S_", "H_", "F_", "M_")):
        return ref[0]
    return "GLOBAL"


def _measure_bcu_templates(
    unique_fps: set[str],
) -> dict[
    tuple[str, float],
    tuple[tuple[float, float, float, float], list[tuple[float, float, float, float, set[int]]]],
]:
    """Measure exact B.Cu body and pad boxes at cardinal rotations using KiCad footprints."""
    probe_board = create_base_board(
        MODULE_DIR / ".probe_tmp.kicad_pcb",
        0.0,
        0.0,
        BOARD_SIZE_MM[0],
        BOARD_SIZE_MM[1],
        paper="A3",
    )
    out: dict[
        tuple[str, float],
        tuple[tuple[float, float, float, float], list[tuple[float, float, float, float, set[int]]]],
    ] = {}
    cdirs = custom_fp_dirs()
    for fp_str in sorted(unique_fps):
        lib, fp_name = fp_str.split(":", 1)
        for rot in (0.0, 90.0, 180.0, 270.0):
            fp = load_footprint(lib, fp_name, custom_fp_dirs=cdirs)
            probe_board.Add(fp)
            fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(100.0), pcbnew.FromMM(50.0)))
            fp.Flip(fp.GetPosition(), False)
            fp.SetOrientationDegrees(rot)
            body = _footprint_body_box(fp, 100.0, 50.0)
            pads: list[tuple[float, float, float, float, set[int]]] = []
            for pad in fp.Pads():
                _, _, px0, py0, px1, py1, layers = extract_pad_geometry(pad)
                pads.append((px0 - 100.0, py0 - 50.0, px1 - 100.0, py1 - 50.0, layers))
            out[(fp_str, rot)] = (body, pads)
    return out


def _measure_placed_obstacles(
    components: dict[str, dict],
    parts: dict[str, dict],
    mounting_holes: dict[str, dict],
) -> tuple[
    list[tuple[str, tuple[float, float, float, float], bool, bool]],
    list[tuple[str, tuple[float, float, float, float, set[int]]]],
]:
    """Measure exact board-local bodies and pads for already-placed footprints."""
    probe_board = create_base_board(
        MODULE_DIR / ".probe_tmp2.kicad_pcb",
        0.0,
        0.0,
        BOARD_SIZE_MM[0],
        BOARD_SIZE_MM[1],
        paper="A3",
    )
    cdirs = custom_fp_dirs()
    bodies: list[tuple[str, tuple[float, float, float, float], bool, bool]] = []
    pads_out: list[tuple[str, tuple[float, float, float, float, set[int]]]] = []

    for ref, entry in parts.items():
        lib, fp_name = components[ref]["footprint"].split(":", 1)
        fp = load_footprint(lib, fp_name, custom_fp_dirs=cdirs)
        probe_board.Add(fp)
        lx, ly = float(entry["x"]), float(entry["y"])
        is_back = str(entry.get("side", "B.Cu")).upper().startswith("B")
        fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(lx), pcbnew.FromMM(ly)))
        if is_back:
            fp.Flip(fp.GetPosition(), False)
        fp.SetOrientationDegrees(float(entry.get("rot", 0.0)))
        body = _footprint_body_box(fp, 0.0, 0.0)
        geoms = [extract_pad_geometry(p) for p in fp.Pads()]
        is_tht = any(0 in g[6] and 1 in g[6] for g in geoms)
        bodies.append((ref, body, is_back, is_tht))
        for _, _, px0, py0, px1, py1, layers in geoms:
            pads_out.append((ref, (px0, py0, px1, py1, layers)))

    for ref, entry in mounting_holes.items():
        fp = load_footprint("MountingHole", "MountingHole_3.2mm_M3", custom_fp_dirs=cdirs)
        probe_board.Add(fp)
        lx, ly = float(entry["x"]), float(entry["y"])
        fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(lx), pcbnew.FromMM(ly)))
        body = _footprint_body_box(fp, 0.0, 0.0)
        bodies.append((ref, body, False, True))
        for p in fp.Pads():
            _, _, px0, py0, px1, py1, layers = extract_pad_geometry(p)
            pads_out.append((ref, (px0, py0, px1, py1, layers)))

    return bodies, pads_out


def generate_initial_placement() -> dict:
    """Build initial Stage 1 placement.json from combined_unit.net and Option C1 geometry."""
    components, nets = parse_netlist(NET_PATH, dnp_prefixes=("TP",))
    spec = _load_c1_spec()

    bw, bh = BOARD_SIZE_MM
    pw, ph = PANEL_SIZE_MM
    panel_x_off = (pw - bw) * 0.5
    panel_y_off = (ph - bh) * 0.5

    parts: dict[str, dict] = {}
    mounting_holes: dict[str, dict] = {}

    # 1. Locked Option C1 F.Cu panel controls (73) and mid-span M3 standoffs (2)
    for comp in spec["components"]:
        ref = C1_TO_NET_REF.get(comp["ref"], comp["ref"])
        bx = round(float(comp["local_x"]) - panel_x_off, 3)
        by = round(float(comp["local_y"]) - panel_y_off, 3)
        kind = comp["kind"]

        if kind == "standoff":
            mounting_holes[ref] = {"x": bx, "y": by, "side": "F.Cu", "note": f"M3 Standoff {ref}"}
            continue

        if ref not in components:
            raise RuntimeError(f"C1 spec ref {ref} missing from {NET_PATH}")

        if kind == "pot":
            parts[ref] = {
                "x": round(bx - 2.5, 3),
                "y": round(by + 7.5, 3),
                "rot": 90.0,
                "side": "F.Cu",
                "note": comp["label"],
            }
        elif kind == "jack":
            parts[ref] = {
                "x": round(bx, 3),
                "y": round(by - 6.48, 3),
                "rot": 0.0,
                "side": "F.Cu",
                "note": comp["label"],
            }
        elif kind == "switch_submini":
            # F_SW1 (FM) and F_SW2 (SHAPE) keep EDUFMD2.sch pinout (1=ON/SINE, 3=OFF/PULSE);
            # rotate 180 deg so Pad 1 is DOWN (bat UP = 2<->1 ON/SINE, DOWN = 2<->3 OFF/PULSE).
            parts[ref] = {
                "x": round(bx, 3),
                "y": round(by, 3),
                "rot": 180.0 if ref in ("F_SW1", "F_SW2") else 0.0,
                "side": "F.Cu",
                "note": comp["label"],
            }
        elif kind == "button":
            parts[ref] = {
                "x": round(bx - 2.5, 3),
                "y": round(by + 6.25, 3),
                "rot": 90.0,
                "side": "F.Cu",
                "note": f"{comp['section']} {comp['label']} A-4812",
            }
        elif kind == "led":
            parts[ref] = {
                "x": round(bx, 3),
                "y": round(by + 1.27, 3),
                "rot": 90.0,
                "side": "F.Cu",
                "note": f"{comp['section']} {comp['label']} LED",
            }

    # 2. Keepouts & Fiducials (B.Cu)
    keepouts = {
        "pwr_neg12v_strip": {
            "x0": 137.0,
            "y0": 48.0,
            "x1": 150.0,
            "y1": 52.4,
            "side": "B.Cu",
            "note": "-12V / RED STRIPE B.SilkS clearance below J_PWR pins 1-2",
        },
        "qr_back": {
            "x0": 141.0,
            "y0": 56.5,
            "x1": 146.0,
            "y1": 61.5,
            "side": "B.Cu",
            "note": "5.0 x 5.0 mm solid white JLCPCB QR placeholder",
        },
        "github_url_back": {
            "x0": 60.0,
            "y0": 105.6,
            "x1": 120.0,
            "y1": 107.6,
            "side": "B.Cu",
            "note": "github.com/domesticmouse/konstruct-8-modules",
        },
    }

    fiducials = {
        "FID1": {"x": 3.2, "y": 24.0, "side": "B.Cu"},
        "FID2": {"x": 266.8, "y": 48.0, "side": "B.Cu"},
        "FID3": {"x": 3.2, "y": 104.0, "side": "B.Cu"},
    }

    # 3. Architectural B.Cu Anchors (Power Entry, 6x Star RC Banks, 10x ICs + Decoupling,
    #    6x WIMA Films, S_VT2_THT, 2x Trimmers, 4x R_NORM, 33x RH-5001 Test Points)
    anchors: dict[str, dict] = {
        # Power entry (right-of-center in open Voice/Mixer bay)
        "J_PWR": {"x": 142.2, "y": 41.8, "rot": 0.0, "side": "B.Cu", "note": "-12V pins 1-2 down"},
        "VD_PWR_POS": {"x": 131.0, "y": 30.0, "rot": 0.0, "side": "B.Cu", "note": "SS34 +12V"},
        "VD_PWR_NEG": {"x": 131.0, "y": 36.0, "rot": 180.0, "side": "B.Cu", "note": "SS34 -12V"},
        "C_BULK_P": {"x": 120.75, "y": 27.5, "rot": 0.0, "side": "B.Cu", "note": "100uF/35V +"},
        "C_BULK_N": {"x": 122.25, "y": 36.5, "rot": 180.0, "side": "B.Cu", "note": "100uF/35V -"},
        "C_ENT_P": {"x": 131.5, "y": 25.0, "rot": 0.0, "side": "B.Cu"},
        "C_ENT_N": {"x": 131.5, "y": 41.0, "rot": 0.0, "side": "B.Cu"},
        "TP_P12_RAW": {"x": 136.0, "y": 24.5, "rot": 0.0, "side": "B.Cu", "note": "+12V_RAW"},
        "TP_N12_RAW": {"x": 136.0, "y": 44.0, "rot": 0.0, "side": "B.Cu", "note": "-12V_RAW"},
        "TP_GND_L": {"x": 52.0, "y": 103.8, "rot": 0.0, "side": "B.Cu", "note": "GND_L"},
        "TP_GND_R": {"x": 195.0, "y": 3.0, "rot": 0.0, "side": "B.Cu", "note": "GND_R"},
        # Star RC branch K (±12V_KICK)
        "R_PWR_K_P": {"x": 115.0, "y": 3.0, "rot": 0.0, "side": "B.Cu"},
        "R_PWR_K_N": {"x": 123.0, "y": 3.0, "rot": 0.0, "side": "B.Cu"},
        "C_PWR_K_P": {"x": 102.5, "y": 3.8, "rot": 0.0, "side": "B.Cu"},
        "C_PWR_K_N": {"x": 135.5, "y": 3.8, "rot": 180.0, "side": "B.Cu"},
        "C_DEC_K_P": {"x": 103.5, "y": 24.5, "rot": 0.0, "side": "B.Cu"},
        "C_DEC_K_N": {"x": 110.0, "y": 24.5, "rot": 0.0, "side": "B.Cu"},
        "TP_P12_KICK": {"x": 92.0, "y": 3.0, "rot": 0.0, "side": "B.Cu", "note": "+12V_KICK"},
        "TP_N12_KICK": {"x": 144.0, "y": 3.0, "rot": 0.0, "side": "B.Cu", "note": "-12V_KICK"},
        # Star RC branch S (±12V_SNARE)
        "R_PWR_S_P": {"x": 114.0, "y": 24.5, "rot": 0.0, "side": "B.Cu"},
        "R_PWR_S_N": {"x": 114.0, "y": 28.5, "rot": 0.0, "side": "B.Cu"},
        "C_PWR_S_P": {"x": 101.0, "y": 29.0, "rot": 0.0, "side": "B.Cu"},
        "C_PWR_S_N": {"x": 123.0, "y": 44.0, "rot": 0.0, "side": "B.Cu"},
        "C_DEC_S_P": {"x": 109.5, "y": 27.5, "rot": 0.0, "side": "B.Cu"},
        "C_DEC_S_N": {"x": 109.5, "y": 33.8, "rot": 0.0, "side": "B.Cu"},
        "TP_P12_SNARE": {"x": 92.0, "y": 25.5, "rot": 0.0, "side": "B.Cu", "note": "+12V_SNARE"},
        "TP_N12_SNARE": {"x": 97.5, "y": 25.5, "rot": 0.0, "side": "B.Cu", "note": "-12V_SNARE"},
        # Star RC branch H (±12V_HHAT)
        "R_PWR_H_P": {"x": 123.5, "y": 54.0, "rot": 0.0, "side": "B.Cu"},
        "R_PWR_H_N": {"x": 123.5, "y": 58.0, "rot": 0.0, "side": "B.Cu"},
        "C_PWR_H_P": {"x": 124.0, "y": 64.5, "rot": 0.0, "side": "B.Cu"},
        "C_PWR_H_N": {"x": 126.0, "y": 73.0, "rot": 180.0, "side": "B.Cu"},
        "C_DEC_H_P": {"x": 133.0, "y": 64.5, "rot": 0.0, "side": "B.Cu"},
        "C_DEC_H_N": {"x": 133.0, "y": 73.0, "rot": 0.0, "side": "B.Cu"},
        "TP_P12_HHAT": {"x": 122.0, "y": 49.5, "rot": 0.0, "side": "B.Cu", "note": "+12V_HHAT"},
        "TP_N12_HHAT": {"x": 127.5, "y": 49.5, "rot": 0.0, "side": "B.Cu", "note": "-12V_HHAT"},
        # Star RC branch F (±12V_FM)
        "R_PWR_F_P": {"x": 133.0, "y": 79.0, "rot": 0.0, "side": "B.Cu"},
        "R_PWR_F_N": {"x": 133.0, "y": 83.0, "rot": 0.0, "side": "B.Cu"},
        "C_PWR_F_P": {"x": 121.0, "y": 79.3, "rot": 0.0, "side": "B.Cu"},
        "C_PWR_F_N": {"x": 119.75, "y": 86.5, "rot": 180.0, "side": "B.Cu"},
        "C_DEC_F_P": {"x": 133.0, "y": 87.5, "rot": 0.0, "side": "B.Cu"},
        "C_DEC_F_N": {"x": 133.0, "y": 91.0, "rot": 0.0, "side": "B.Cu"},
        "TP_P12_FM": {"x": 133.5, "y": 75.5, "rot": 0.0, "side": "B.Cu", "note": "+12V_FM"},
        "TP_N12_FM": {"x": 133.5, "y": 103.5, "rot": 0.0, "side": "B.Cu", "note": "-12V_FM"},
        # Star RC branch M (±12V_MIX)
        "R_PWR_M_P": {"x": 176.0, "y": 3.0, "rot": 0.0, "side": "B.Cu"},
        "R_PWR_M_N": {"x": 184.0, "y": 3.0, "rot": 0.0, "side": "B.Cu"},
        "C_PWR_M_P": {"x": 163.0, "y": 3.8, "rot": 0.0, "side": "B.Cu"},
        "C_PWR_M_N": {"x": 213.0, "y": 3.8, "rot": 180.0, "side": "B.Cu"},
        "C_DEC_M_P": {"x": 176.0, "y": 7.0, "rot": 0.0, "side": "B.Cu"},
        "C_DEC_M_N": {"x": 184.0, "y": 7.0, "rot": 0.0, "side": "B.Cu"},
        "TP_P12_MIX": {"x": 170.5, "y": 3.0, "rot": 0.0, "side": "B.Cu", "note": "+12V_MIX"},
        "TP_N12_MIX": {"x": 203.0, "y": 3.0, "rot": 0.0, "side": "B.Cu", "note": "-12V_MIX"},
        # Star RC branch HP (±12V_HP) & OPA1688IDR (right Mixer open bay)
        "R_PWR_HP_P": {"x": 258.0, "y": 46.5, "rot": 0.0, "side": "B.Cu"},
        "R_PWR_HP_N": {"x": 258.0, "y": 50.0, "rot": 0.0, "side": "B.Cu"},
        "C_PWR_HP_P": {"x": 260.0, "y": 56.0, "rot": 0.0, "side": "B.Cu"},
        "C_PWR_HP_N": {"x": 262.0, "y": 64.5, "rot": 180.0, "side": "B.Cu"},
        "C_DEC_HP_P": {"x": 253.5, "y": 53.5, "rot": 90.0, "side": "B.Cu"},
        "C_DEC_HP_N": {"x": 253.5, "y": 60.5, "rot": 90.0, "side": "B.Cu"},
        "TP_P12_HP": {"x": 256.0, "y": 43.5, "rot": 0.0, "side": "B.Cu", "note": "+12V_HP"},
        "TP_N12_HP": {"x": 264.0, "y": 43.5, "rot": 0.0, "side": "B.Cu", "note": "-12V_HP"},
        # Kick Drum ICs, decoupling, WIMA films, TPs
        "K_U1": {"x": 76.0, "y": 12.5, "rot": 270.0, "side": "B.Cu", "note": "Kick TL074H"},
        "K_C6": {"x": 76.0, "y": 6.4, "rot": 0.0, "side": "B.Cu"},
        "K_C7": {"x": 76.0, "y": 18.6, "rot": 0.0, "side": "B.Cu"},
        "K_C8A": {"x": 63.0, "y": 25.8, "rot": 0.0, "side": "B.Cu", "note": "220nF WIMA film"},
        "K_C8B": {"x": 73.0, "y": 25.8, "rot": 0.0, "side": "B.Cu", "note": "220nF WIMA film"},
        "TP_K_TRIG": {"x": 22.0, "y": 25.5, "rot": 0.0, "side": "B.Cu", "note": "K_TRIG_PULSE"},
        "TP_K_RES": {"x": 45.0, "y": 25.5, "rot": 0.0, "side": "B.Cu", "note": "K_RES_OUT"},
        "TP_K_OUT": {"x": 147.0, "y": 25.5, "rot": 0.0, "side": "B.Cu", "note": "K_DIST_OUT"},
        # Snare Drum ICs, decoupling, avalanche noise + DNP THT + trimmer, WIMA film, TPs
        "S_U1": {"x": 40.5, "y": 37.5, "rot": 270.0, "side": "B.Cu", "note": "Snare TL074H #1"},
        "S_C2": {"x": 40.5, "y": 31.4, "rot": 0.0, "side": "B.Cu"},
        "S_C3": {"x": 40.5, "y": 43.6, "rot": 0.0, "side": "B.Cu"},
        "S_U2": {"x": 79.5, "y": 37.5, "rot": 270.0, "side": "B.Cu", "note": "Snare TL074H #2"},
        "S_C4": {"x": 79.5, "y": 31.4, "rot": 0.0, "side": "B.Cu"},
        "S_C5": {"x": 79.5, "y": 43.6, "rot": 0.0, "side": "B.Cu"},
        "S_VT2": {"x": 23.0, "y": 36.0, "rot": 0.0, "side": "B.Cu", "note": "Avalanche noise NPN"},
        "S_VT2_THT": {
            "x": 21.5,
            "y": 27.2,
            "rot": 0.0,
            "side": "B.Cu",
            "note": "DNP TO-92 fallback",
        },
        "S_RV_NOISE": {"x": 23.0, "y": 42.0, "rot": 0.0, "side": "B.Cu", "note": "50k noise trim"},
        "S_C10": {"x": 63.0, "y": 51.0, "rot": 0.0, "side": "B.Cu", "note": "1uF WIMA film"},
        "TP_S_TRIG": {"x": 28.0, "y": 25.5, "rot": 0.0, "side": "B.Cu", "note": "S_TRIG_PULSE"},
        "TP_S_NOISE": {"x": 34.0, "y": 25.5, "rot": 0.0, "side": "B.Cu", "note": "S_NOISE_AMP"},
        "TP_S_HPF": {"x": 76.0, "y": 51.0, "rot": 0.0, "side": "B.Cu", "note": "S_HPF_OUT"},
        # Hi-Hat ICs, decoupling, 6x 1206 C0G osc caps, WIMA film, TPs
        "H_DD1": {"x": 40.5, "y": 62.5, "rot": 270.0, "side": "B.Cu", "note": "CD40106BM"},
        "H_C8": {"x": 40.5, "y": 56.4, "rot": 0.0, "side": "B.Cu"},
        "H_C1": {"x": 28.5, "y": 56.5, "rot": 0.0, "side": "B.Cu"},
        "H_C2": {"x": 28.5, "y": 61.5, "rot": 0.0, "side": "B.Cu"},
        "H_C3": {"x": 28.5, "y": 66.5, "rot": 0.0, "side": "B.Cu"},
        "H_C4": {"x": 52.5, "y": 56.5, "rot": 0.0, "side": "B.Cu"},
        "H_C5": {"x": 52.5, "y": 61.5, "rot": 0.0, "side": "B.Cu"},
        "H_C6": {"x": 52.5, "y": 66.5, "rot": 0.0, "side": "B.Cu"},
        "H_U1": {"x": 79.5, "y": 62.5, "rot": 270.0, "side": "B.Cu", "note": "Hi-Hat TL074H"},
        "H_C17": {"x": 79.5, "y": 56.4, "rot": 0.0, "side": "B.Cu"},
        "H_C18": {"x": 79.5, "y": 68.6, "rot": 0.0, "side": "B.Cu"},
        "H_C16": {"x": 63.0, "y": 75.5, "rot": 0.0, "side": "B.Cu", "note": "1uF WIMA film"},
        "TP_H_TRIG": {"x": 22.0, "y": 51.0, "rot": 0.0, "side": "B.Cu", "note": "H_TRIG_PULSE"},
        "TP_H_VDD": {"x": 40.5, "y": 51.0, "rot": 0.0, "side": "B.Cu", "note": "H_DD1_VDD"},
        "TP_H_OUT": {"x": 96.0, "y": 51.0, "rot": 0.0, "side": "B.Cu", "note": "H_HP_OUT"},
        # FM Drum ICs, decoupling, R61 null trimmer, WIMA film, TPs
        "F_U1": {"x": 40.5, "y": 87.5, "rot": 270.0, "side": "B.Cu", "note": "FM TL074H #1"},
        "F_C9": {"x": 40.5, "y": 81.4, "rot": 0.0, "side": "B.Cu"},
        "F_C10": {"x": 40.5, "y": 93.6, "rot": 0.0, "side": "B.Cu"},
        "F_U2": {"x": 79.5, "y": 87.5, "rot": 270.0, "side": "B.Cu", "note": "FM TL074H #2"},
        "F_C12": {"x": 79.5, "y": 81.4, "rot": 0.0, "side": "B.Cu"},
        "F_C13": {"x": 79.5, "y": 93.6, "rot": 0.0, "side": "B.Cu"},
        "F_R61": {"x": 97.5, "y": 88.0, "rot": 0.0, "side": "B.Cu", "note": "100k VCA offset null"},
        "F_C19": {"x": 63.0, "y": 102.0, "rot": 0.0, "side": "B.Cu", "note": "1uF WIMA film"},
        "TP_F_TRIG": {"x": 22.0, "y": 75.5, "rot": 0.0, "side": "B.Cu", "note": "F_TRIG_ACC"},
        "TP_F_VCO1": {"x": 38.0, "y": 75.5, "rot": 0.0, "side": "B.Cu", "note": "F_VCO1_TRI"},
        "TP_F_ENV": {"x": 78.0, "y": 75.5, "rot": 0.0, "side": "B.Cu", "note": "F_DECAY_ENV"},
        "TP_F_VCA": {"x": 98.0, "y": 75.5, "rot": 0.0, "side": "B.Cu", "note": "F_VCA_OUT"},
        # Mixer ICs, decoupling, WIMA film, R_NORM1..4, TPs
        "M_U1": {"x": 181.5, "y": 22.5, "rot": 270.0, "side": "B.Cu", "note": "Mixer TL074H #1"},
        "M_C5": {"x": 181.5, "y": 16.4, "rot": 0.0, "side": "B.Cu"},
        "M_C6": {"x": 181.5, "y": 28.6, "rot": 0.0, "side": "B.Cu"},
        "M_U2": {"x": 227.5, "y": 22.5, "rot": 270.0, "side": "B.Cu", "note": "Mixer TL074H #2"},
        "M_C7": {"x": 227.5, "y": 16.4, "rot": 0.0, "side": "B.Cu"},
        "M_C8": {"x": 227.5, "y": 28.6, "rot": 0.0, "side": "B.Cu"},
        "M_U3": {"x": 260.0, "y": 73.0, "rot": 0.0, "side": "B.Cu", "note": "OPA1688IDR phones"},
        "M_C9": {"x": 253.5, "y": 73.0, "rot": 90.0, "side": "B.Cu"},
        "M_C10": {"x": 266.5, "y": 73.0, "rot": 90.0, "side": "B.Cu"},
        "M_C11": {"x": 180.0, "y": 46.5, "rot": 0.0, "side": "B.Cu", "note": "1uF WIMA film"},
        "TP_M_DRY": {"x": 203.0, "y": 23.0, "rot": 0.0, "side": "B.Cu", "note": "M_DRIVE_CCW"},
        "TP_M_DRV": {"x": 250.5, "y": 10.5, "rot": 0.0, "side": "B.Cu", "note": "M_DRIVE_CW"},
        "TP_M_SEND": {"x": 168.0, "y": 46.5, "rot": 0.0, "side": "B.Cu", "note": "M_SEND_OUT"},
        "TP_M_POST": {"x": 248.0, "y": 43.5, "rot": 0.0, "side": "B.Cu", "note": "M_POST_INS"},
        # Normalling isolation resistors between Voice OUT (x=217.5) & Mixer IN 1-4 (x=232.0)
        "R_NORM1": {"x": 224.75, "y": 48.0, "rot": 0.0, "side": "B.Cu", "note": "KICK->IN1 1k"},
        "R_NORM2": {"x": 224.75, "y": 63.5, "rot": 0.0, "side": "B.Cu", "note": "SNARE->IN2 1k"},
        "R_NORM3": {"x": 224.75, "y": 79.0, "rot": 0.0, "side": "B.Cu", "note": "HHAT->IN3 1k"},
        "R_NORM4": {"x": 224.75, "y": 94.5, "rot": 0.0, "side": "B.Cu", "note": "FM->IN4 1k"},
    }

    # Verify no anchor collides with F.Cu controls / SO1-SO2 / keepouts / other anchors,
    # nudging any overlapping anchor smoothly to nearest clean slot.
    unique_fps = {c["footprint"] for c in components.values()}
    templates = _measure_bcu_templates(unique_fps)

    for ref, entry in anchors.items():
        if ref not in components:
            raise RuntimeError(f"Anchor ref {ref} missing from {NET_PATH}")
        parts[ref] = dict(entry)

    # Check anchors first against F.Cu + SO1/SO2 + fiducials + each other
    fcu_only = {r: v for r, v in parts.items() if str(v["side"]).startswith("F")}
    placed_bodies, placed_pads = _measure_placed_obstacles(components, fcu_only, mounting_holes)
    for fref, fentry in fiducials.items():
        fx, fy = float(fentry["x"]), float(fentry["y"])
        placed_bodies.append((fref, (fx - 1.5, fy - 1.5, fx + 1.5, fy + 1.5), True, False))
        placed_pads.append((fref, (fx - 0.5, fy - 0.5, fx + 0.5, fy + 0.5, {1})))

    keepout_rects = [
        (
            kname,
            float(r["x0"]),
            float(r["y0"]),
            float(r["x1"]),
            float(r["y1"]),
            0.50 if "qr" in kname else 0.25,
        )
        for kname, r in keepouts.items()
    ]

    def _fits(
        fp_str: str,
        lx: float,
        ly: float,
        rot: float,
        *,
        body_pad: float,
        pad_clr: float,
        ignore_keepouts: bool = False,
    ) -> bool:
        body0, pads0 = templates[(fp_str, rot)]
        bx0, by0, bx1, by1 = body0[0] + lx, body0[1] + ly, body0[2] + lx, body0[3] + ly
        if bx0 < 0.20 or by0 < 0.20 or bx1 > bw - 0.20 or by1 > bh - 0.20:
            return False

        is_tht = any(0 in p[4] and 1 in p[4] for p in pads0)
        if not ignore_keepouts:
            for _, kx0, ky0, kx1, ky1, km in keepout_rects:
                if _rect_overlap(bx0, by0, bx1, by1, kx0, ky0, kx1, ky1):
                    return False
                for px0, py0, px1, py1, layers in pads0:
                    if 1 in layers and _rect_overlap(
                        px0 + lx,
                        py0 + ly,
                        px1 + lx,
                        py1 + ly,
                        kx0 - km,
                        ky0 - km,
                        kx1 + km,
                        ky1 + km,
                    ):
                        return False

        label_extra = 0.35 if ("D_SOD-323" in fp_str or "SOT-23" in fp_str) else 0.0
        for oref, ob, o_back, o_tht in placed_bodies:
            if o_back or (is_tht and o_tht):
                extra = (
                    0.8
                    if ((oref.startswith("TP_") or oref in decoupling_set) and body_pad >= 1.2)
                    else 0.0
                )
                pad_eff = body_pad + extra + label_extra
                if _rect_overlap(
                    bx0 - pad_eff,
                    by0 - pad_eff,
                    bx1 + pad_eff,
                    by1 + pad_eff,
                    *ob,
                ):
                    return False

        pad_clr_eff = 0.90 if body_pad >= 1.50 else pad_clr
        for px0, py0, px1, py1, layers in pads0:
            ax0, ay0, ax1, ay1 = px0 + lx, py0 + ly, px1 + lx, py1 + ly
            if ax0 < 0.45 or ay0 < 0.45 or ax1 > bw - 0.45 or ay1 > bh - 0.45:
                return False
            for _, (ox0, oy0, ox1, oy1, olayers) in placed_pads:
                if not (layers & olayers):
                    continue
                if _rect_gap(ax0, ay0, ax1, ay1, ox0, oy0, ox1, oy1) < pad_clr_eff:
                    return False

        return True

    def _record(ref: str, fp_str: str, lx: float, ly: float, rot: float) -> None:
        body0, pads0 = templates[(fp_str, rot)]
        is_tht = any(0 in p[4] and 1 in p[4] for p in pads0)
        pad_buf = 0.40 if ("D_SOD-323" in fp_str or "SOT-23" in fp_str) else 0.0
        placed_bodies.append(
            (
                ref,
                (
                    body0[0] + lx - pad_buf,
                    body0[1] + ly - pad_buf,
                    body0[2] + lx + pad_buf,
                    body0[3] + ly + pad_buf,
                ),
                True,
                is_tht,
            )
        )
        for px0, py0, px1, py1, layers in pads0:
            placed_pads.append((ref, (px0 + lx, py0 + ly, px1 + lx, py1 + ly, layers)))

    # Validate / gently nudge anchors onto legal spots.
    # Place J_PWR and all 10 ICs first so decoupling caps anchor relative to actual IC coords.
    ic_decoupling_pairs: dict[str, tuple[str | None, str | None, str]] = {
        "K_U1": ("K_C6", "K_C7", "soic14"),
        "S_U1": ("S_C2", "S_C3", "soic14"),
        "S_U2": ("S_C4", "S_C5", "soic14"),
        "H_DD1": ("H_C8", None, "soic14"),
        "H_U1": ("H_C17", "H_C18", "soic14"),
        "F_U1": ("F_C9", "F_C10", "soic14"),
        "F_U2": ("F_C12", "F_C13", "soic14"),
        "M_U1": ("M_C5", "M_C6", "soic14"),
        "M_U2": ("M_C7", "M_C8", "soic14"),
        "M_U3": ("M_C9", "M_C10", "soic8"),
    }
    decoupling_refs = [
        c
        for pos_c, neg_c, _ in ic_decoupling_pairs.values()
        for c in (pos_c, neg_c)
        if c is not None
    ]
    decoupling_set = set(decoupling_refs)
    ic_and_pwr = {"J_PWR", *ic_decoupling_pairs.keys(), *decoupling_refs}
    anchor_order = (
        ["J_PWR"]
        + list(ic_decoupling_pairs.keys())
        + decoupling_refs
        + [r for r in anchors if r not in ic_and_pwr]
    )

    for ref in anchor_order:
        entry = anchors[ref]
        fp_str = components[ref]["footprint"]
        tx, ty, trot = float(entry["x"]), float(entry["y"]), float(entry.get("rot", 0.0))
        if _fits(fp_str, tx, ty, trot, body_pad=0.10, pad_clr=0.38):
            chosen_anchor = (tx, ty, trot)
        else:
            # Local spiral search around anchor target
            found = None
            for radius_step in range(1, 50):
                r_mm = radius_step * 0.5
                for ang_idx in range(16):
                    ang = (2.0 * math.pi * ang_idx) / 16.0
                    cx = round(tx + r_mm * math.cos(ang), 2)
                    cy = round(ty + r_mm * math.sin(ang), 2)
                    rot_cands = (
                        (trot, (trot + 90.0) % 360.0)
                        if ref not in ic_decoupling_pairs
                        else (trot, (trot + 180.0) % 360.0)
                    )
                    for rot_cand in rot_cands:
                        if _fits(fp_str, cx, cy, rot_cand, body_pad=0.20, pad_clr=0.38):
                            found = (cx, cy, rot_cand)
                            break
                    if found is not None:
                        break
                if found is not None:
                    break
            if found is None:
                raise RuntimeError(f"Failed to place anchor {ref} near ({tx}, {ty})")
            chosen_anchor = found

        parts[ref] = {
            **entry,
            "x": chosen_anchor[0],
            "y": chosen_anchor[1],
            "rot": chosen_anchor[2],
        }
        _record(ref, fp_str, chosen_anchor[0], chosen_anchor[1], chosen_anchor[2])

        if ref in ic_decoupling_pairs:
            pos_cap, neg_cap, ic_kind = ic_decoupling_pairs[ref]
            ix, iy, irot = chosen_anchor
            if ic_kind == "soic14":
                dy = 5.2 if abs(irot - 90.0) < 1e-3 else -5.2
                if ref == "H_DD1":
                    # CD40106BM has pin 14 (VDD) on the bottom-left and pin 7 (GND) on top-right.
                    if pos_cap is not None:
                        anchors[pos_cap]["x"] = ix
                        anchors[pos_cap]["y"] = round(iy - dy, 3)
                else:
                    if pos_cap is not None:
                        anchors[pos_cap]["x"] = ix
                        anchors[pos_cap]["y"] = round(iy + dy, 3)
                    if neg_cap is not None:
                        anchors[neg_cap]["x"] = ix
                        anchors[neg_cap]["y"] = round(iy - dy, 3)
            elif ic_kind == "soic8":
                # OPA1688IDR has pin 8 (V+) on top-right and pin 4 (V-) on bottom-left.
                if pos_cap is not None:
                    anchors[pos_cap]["x"] = round(ix + 5.2, 3)
                    anchors[pos_cap]["y"] = round(iy + 1.5, 3)
                if neg_cap is not None:
                    anchors[neg_cap]["x"] = round(ix - 5.2, 3)
                    anchors[neg_cap]["y"] = round(iy - 1.5, 3)

    # 4. Connectivity-aware deterministic section packer for remaining B.Cu SMD parts
    adj: dict[str, set[str]] = {}
    skip_nets = set(POWER_NETS) | {"GND"}
    for net in nets:
        if net["name"] in skip_nets:
            continue
        refs_in_net = [r for r, _ in net["nodes"]]
        for r in refs_in_net:
            adj.setdefault(r, set()).update(o for o in refs_in_net if o != r)

    remaining = [r for r in sorted(components) if r not in parts]

    # Larger / power / transistor parts first, passives sorted by anchor degree
    def _pack_priority(ref: str) -> tuple[int, int, str]:
        fp_str = components[ref]["footprint"]
        if "D_SMA" in fp_str or "CP_Elec" in fp_str or "CP_Radial" in fp_str or "1206" in fp_str:
            sz = 0
        elif "SOT-23" in fp_str:
            sz = 1
        elif "0805" in fp_str or "SOD-323" in fp_str:
            sz = 2
        else:
            sz = 3
        placed_neighbors = sum(1 for nb in adj.get(ref, ()) if nb in parts)
        return (sz, -placed_neighbors, ref)

    # Multi-pass: place parts with placed neighbors first, then remaining
    unpacked = sorted(remaining, key=_pack_priority)
    for ref in unpacked:
        fp_str = components[ref]["footprint"]
        sec = _section_for_ref(ref)
        sx0, sy0, sx1, sy1 = SECTION_BOUNDS[sec]

        # Compute target centroid from connected already-placed parts
        nb_coords = [
            (float(parts[nb]["x"]), float(parts[nb]["y"])) for nb in adj.get(ref, ()) if nb in parts
        ]
        if nb_coords:
            tx = sum(p[0] for p in nb_coords) / len(nb_coords)
            ty = sum(p[1] for p in nb_coords) / len(nb_coords)
        else:
            tx = (sx0 + sx1) * 0.5
            ty = (sy0 + sy1) * 0.5

        tx = max(sx0 + 1.0, min(sx1 - 1.0, tx))
        ty = max(sy0 + 1.0, min(sy1 - 1.0, ty))

        # Generate candidate grid points inside section bounds sorted by distance to (tx, ty)
        cands: list[tuple[float, float, float]] = []
        gx0 = math.ceil(sx0 * 2.0) / 2.0
        gy0 = math.ceil(sy0 * 2.0) / 2.0
        x_cur = gx0
        while x_cur <= sx1:
            y_cur = gy0
            while y_cur <= sy1:
                d = math.hypot(x_cur - tx, y_cur - ty)
                cands.append((d, x_cur, y_cur))
                y_cur += 1.0
            x_cur += 1.0
        cands.sort(key=lambda item: item[0])

        chosen = None
        for max_dist in (14.0, 24.0, 40.0, 70.0, 200.0):
            band = [item for item in cands if item[0] <= max_dist]
            for body_pad in (2.00, 1.65, 1.35, 1.00, 0.70):
                for _, cx, cy in band:
                    for rot_cand in (0.0, 90.0, 180.0, 270.0):
                        if _fits(fp_str, cx, cy, rot_cand, body_pad=body_pad, pad_clr=0.40):
                            chosen = (round(cx, 3), round(cy, 3), rot_cand)
                            break
                    if chosen is not None:
                        break
                if chosen is not None:
                    break
            if chosen is not None:
                break

        if chosen is None:
            raise RuntimeError(f"Section packer failed for {ref} ({fp_str}) in section {sec}")

        parts[ref] = {"x": chosen[0], "y": chosen[1], "rot": chosen[2], "side": "B.Cu"}
        _record(ref, fp_str, chosen[0], chosen[1], chosen[2])

    # Auto-relocate any part whose value silkscreen label failed to fit cleanly
    cdirs = custom_fp_dirs()
    for _pass in range(5):
        probe_board = create_base_board(
            MODULE_DIR / ".probe_silk.kicad_pcb",
            0.0,
            0.0,
            bw,
            bh,
            paper="A3",
        )
        p_coords = {
            r: (float(e["x"]), float(e["y"]), float(e.get("rot", 0.0)), e["side"] == "B.Cu")
            for r, e in parts.items()
        }
        f_coords = {r: (float(e["x"]), float(e["y"])) for r, e in fiducials.items()}
        h_coords = {r: (float(e["x"]), float(e["y"])) for r, e in mounting_holes.items()}
        probe_fps = populate_footprints(probe_board, components, p_coords, custom_fp_dirs=cdirs)
        add_fiducials(probe_board, f_coords, is_back=True)
        add_mounting_holes(probe_board, h_coords)
        unplaced_silk = apply_value_silkscreen(probe_board, probe_fps, 0.0, 0.0, keepouts=keepouts)
        (MODULE_DIR / ".probe_silk.kicad_pcb").unlink(missing_ok=True)
        if not unplaced_silk:
            break

        for uref in unplaced_silk:
            if uref in ic_and_pwr or uref.startswith("TP_"):
                continue
            fp_str = components[uref]["footprint"]
            sec = _section_for_ref(uref)
            sx0, sy0, sx1, sy1 = SECTION_BOUNDS[sec]
            occ_pts = [
                ((ob[0] + ob[2]) * 0.5, (ob[1] + ob[3]) * 0.5)
                for _, ob, o_back, _ in placed_bodies
                if o_back
            ] + [
                ((op[0] + op[2]) * 0.5, (op[1] + op[3]) * 0.5)
                for _, (op0, op1, op2, op3, olayers) in placed_pads
                if 1 in olayers
                for op in ((op0, op1, op2, op3),)
            ]
            # Remove old entry from placed_bodies / placed_pads before searching
            placed_bodies = [b for b in placed_bodies if b[0] != uref]
            placed_pads = [p for p in placed_pads if p[0] != uref]

            open_cands: list[tuple[float, float, float]] = []
            x_cur = math.ceil(sx0 + 2.0)
            while x_cur <= sx1 - 2.0:
                y_cur = math.ceil(sy0 + 2.0)
                while y_cur <= sy1 - 2.0:
                    md = min(math.hypot(x_cur - bx, y_cur - by) for bx, by in occ_pts)
                    open_cands.append((md, float(x_cur), float(y_cur)))
                    y_cur += 1.0
                x_cur += 1.0
            open_cands.sort(key=lambda item: item[0], reverse=True)

            moved = None
            for body_pad in (2.40, 1.90, 1.50, 1.10):
                for _, cx, cy in open_cands[:300]:
                    for rot_cand in (0.0, 90.0, 180.0, 270.0):
                        if _fits(fp_str, cx, cy, rot_cand, body_pad=body_pad, pad_clr=0.60):
                            moved = (round(cx, 3), round(cy, 3), rot_cand)
                            break
                    if moved is not None:
                        break
                if moved is not None:
                    break
            if moved is not None:
                parts[uref] = {"x": moved[0], "y": moved[1], "rot": moved[2], "side": "B.Cu"}
                _record(uref, fp_str, moved[0], moved[1], moved[2])

    placement_data = {
        "module": "combined-unit",
        "panel_hp": PANEL_HP,
        "panel_size_mm": list(PANEL_SIZE_MM),
        "board_origin_mm": list(BOARD_ORIGIN_MM),
        "board_size_mm": list(BOARD_SIZE_MM),
        "keepouts": keepouts,
        "fiducials": fiducials,
        "mounting_holes": mounting_holes,
        "parts": parts,
    }
    save_placement(PLACEMENT_PATH, placement_data)
    for tmp_name in (".probe_tmp.kicad_pcb", ".probe_tmp2.kicad_pcb"):
        (MODULE_DIR / tmp_name).unlink(missing_ok=True)
    print(f"Generated {PLACEMENT_PATH} ({len(parts)} parts, {len(mounting_holes)} standoffs)")
    return placement_data


def build_board(place_only: bool = False) -> tuple[pcbnew.BOARD, dict, list[str]]:
    """Build Combined unit PCB from combined_unit.net + placement.json."""
    placement_data = load_placement(PLACEMENT_PATH)
    x0, y0 = (float(v) for v in placement_data["board_origin_mm"])
    bw, bh = (float(v) for v in placement_data["board_size_mm"])
    x1, y1 = x0 + bw, y0 + bh

    components, nets = parse_netlist(NET_PATH, dnp_prefixes=("TP",))
    sch_uuids = parse_schematic_unit1_uuids(SCH_PATH) if SCH_PATH.exists() else None
    part_coords, fid_coords = placement_to_board_coords(placement_data)
    hole_coords = mounting_holes_to_board_coords(placement_data)

    board = create_base_board(
        PCB_PATH,
        x0,
        y0,
        x1,
        y1,
        title="Konstruct-8 Combined Unit (54 HP)",
        revision="v1.0",
        company="Konstruct-8 Rebuild",
        paper="A3",
        copper_layers=4,
    )

    footprints = populate_footprints(
        board,
        components,
        part_coords,
        custom_fp_dirs=custom_fp_dirs(),
        sch_uuids=sch_uuids,
    )
    add_fiducials(board, fid_coords, is_back=True)
    mounting_holes = add_mounting_holes(board, hole_coords)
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
            {**footprints, **mounting_holes},
            x0,
            y0,
            keepouts=keepouts,
            board_title="Konstruct-8 Combined Unit v1.0",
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
        for kname, layer_idx in (("qr_front", 0), ("qr_back", 1)):
            qr = keepouts.get(kname)
            if qr is not None:
                qr_rects.append(
                    (
                        layer_idx,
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
            power_nets=POWER_NETS,
            max_retries=12,
            max_expansions=250_000,
        )

    board.Save(str(PCB_PATH))
    print(f"\nSaved PCB: {PCB_PATH} ({'Stage 1 place-only' if place_only else 'Stage 2 routed'})")
    return board, placement_data, []


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for Stage 1/2 build, Stage 3 silkscreen hooks, and production export."""
    parser = argparse.ArgumentParser(
        description="Konstruct-8 Combined unit staged 4-layer PCB builder."
    )
    parser.add_argument(
        "--init-placement",
        action="store_true",
        help="Generate initial placement.json from netlist and locked Option C1 coordinates.",
    )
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
        help="Pull manual footprint moves from combined_unit.kicad_pcb back into placement.json.",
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
        help="Stage 3: run silk_annotator.py --inspect on combined_unit.kicad_pcb.",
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
            PCB_PATH, BOM_SRC_PATH, PRODUCTION_DIR, "combined_unit", smd_side="back"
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

    if args.init_placement:
        generate_initial_placement()
        if not args.place_only:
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

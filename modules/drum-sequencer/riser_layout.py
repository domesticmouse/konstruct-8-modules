#!/usr/bin/env python3
"""Staged 2-layer KiCad 10 PCB generator for the Drum Sequencer Cherry MX Riser daughterboard."""

from __future__ import annotations

import math
import pathlib
import sys
from typing import Any

MODULE_DIR = pathlib.Path(__file__).resolve().parent
REPO_ROOT = MODULE_DIR.parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.layout.bootstrap import ensure_kicad_python  # noqa: E402

ensure_kicad_python()

import pcbnew  # noqa: E402

from shared.layout import (  # noqa: E402
    StandaloneBoardConfig,
    build_standalone_board,
    run_standalone_cli,
)
from shared.layout.placement import load_placement  # noqa: E402

RISER_POWER_NETS = ("+12V",)

CONFIG = StandaloneBoardConfig(
    module_dir=MODULE_DIR,
    stem="drum_sequencer_riser",
    title="Konstruct-8 Sequencer MX Riser",
    board_title="Sequencer MX Riser v1.0",
    dnp_prefixes=(),
    power_nets=RISER_POWER_NETS,
    kicad_subdir="kicad_riser",
    analysis_subdir="analysis_riser",
    production_subdir="production_riser",
    placement_name="riser_placement.json",
    silk_layout_name="riser_silk_layout.json",
)


def build_board(place_only: bool = False) -> tuple[Any, dict[str, Any], list[str]]:
    """Build Cherry MX Riser PCB from drum_sequencer_riser.net + riser_placement.json."""
    return build_standalone_board(CONFIG, place_only=place_only)


def verify_mating(
    main_pcb_path: pathlib.Path | None = None,
    riser_pcb_path: pathlib.Path | None = None,
) -> list[str]:
    """Verify 1:1 J_MX pin-for-pin + 4x M3 hole + 19.2 mm MX pitch mating against Main Board."""
    main_pcb_file = main_pcb_path or (MODULE_DIR / "kicad" / "drum_sequencer.kicad_pcb")
    riser_pcb_file = riser_pcb_path or CONFIG.pcb_path
    main_pl = load_placement(MODULE_DIR / "placement.json")
    riser_pl = load_placement(CONFIG.placement_path)

    mx0, my0 = (float(v) for v in main_pl["board_origin_mm"])
    rx0, ry0 = (float(v) for v in riser_pl["board_origin_mm"])
    off_x, off_y = (float(v) for v in riser_pl["riser_offset_in_main_mm"])
    panel_w, panel_h = (float(v) for v in main_pl["panel_size_mm"])
    mbw, mbh = (float(v) for v in main_pl["board_size_mm"])
    panel_x_off = (panel_w - mbw) * 0.5
    panel_y_off = (panel_h - mbh) * 0.5

    main_board = pcbnew.LoadBoard(str(main_pcb_file))
    riser_board = pcbnew.LoadBoard(str(riser_pcb_file))

    main_fps = {fp.GetReference().strip(): fp for fp in main_board.GetFootprints()}
    riser_fps = {fp.GetReference().strip(): fp for fp in riser_board.GetFootprints()}

    errors: list[str] = []

    # 1. Verify J_MX pins 1..12 exact XY alignment & net parity
    m_jmx = main_fps.get("J_MX")
    r_jmx = riser_fps.get("J_MX")
    if m_jmx is None or r_jmx is None:
        return ["Missing J_MX footprint on Main Board or Riser PCB."]

    m_pads = {p.GetNumber(): p for p in m_jmx.Pads()}
    r_pads = {p.GetNumber(): p for p in r_jmx.Pads()}
    for pin_num in [str(i) for i in range(1, 13)]:
        mp = m_pads.get(pin_num)
        rp = r_pads.get(pin_num)
        if mp is None or rp is None:
            errors.append(f"J_MX missing pin {pin_num}")
            continue
        m_xy = (pcbnew.ToMM(mp.GetPosition().x) - mx0, pcbnew.ToMM(mp.GetPosition().y) - my0)
        r_xy = (
            pcbnew.ToMM(rp.GetPosition().x) - rx0 + off_x,
            pcbnew.ToMM(rp.GetPosition().y) - ry0 + off_y,
        )
        dist = math.hypot(m_xy[0] - r_xy[0], m_xy[1] - r_xy[1])
        if dist > 0.005:
            errors.append(
                f"J_MX pin {pin_num} XY mismatch: main={m_xy} vs riser_in_main={r_xy} "
                f"(delta={dist:.4f} mm)"
            )
        m_net = mp.GetNetname()
        r_net = rp.GetNetname()
        # Main Board uses *_RAW before 100R surge resistors; Riser uses direct names
        expected_r_net = m_net[:-4] if m_net.endswith("_RAW") else m_net
        if r_net != expected_r_net:
            errors.append(
                f"J_MX pin {pin_num} net mismatch: main='{m_net}' "
                f"(expected riser '{expected_r_net}') vs riser='{r_net}'"
            )

    # 2. Verify 4x M3 mounting holes H1..H4 exact XY alignment
    for href in ("H1", "H2", "H3", "H4"):
        mh = main_fps.get(href)
        rh = riser_fps.get(href)
        if mh is None or rh is None:
            errors.append(f"Missing mounting hole {href}")
            continue
        m_xy = (pcbnew.ToMM(mh.GetPosition().x) - mx0, pcbnew.ToMM(mh.GetPosition().y) - my0)
        r_xy = (
            pcbnew.ToMM(rh.GetPosition().x) - rx0 + off_x,
            pcbnew.ToMM(rh.GetPosition().y) - ry0 + off_y,
        )
        dist = math.hypot(m_xy[0] - r_xy[0], m_xy[1] - r_xy[1])
        if dist > 0.005:
            errors.append(
                f"Mounting hole {href} XY mismatch: main={m_xy} vs riser_in_main={r_xy} "
                f"(delta={dist:.4f} mm)"
            )

    # 3. Verify 5x Cherry MX switch centers, 19.2 mm pitch, and north-facing LED orientation
    expected_panel_xs = {
        "SW9": 81.00,
        "SW10": 100.20,
        "SW11": 119.40,
        "SW12": 138.60,
        "SW13": 157.80,
    }
    expected_panel_y = 104.20
    print("\nCherry MX Switch Centers (Riser -> Main PCB -> 3U Panel):")
    for sw_ref, exp_px in expected_panel_xs.items():
        fp = riser_fps.get(sw_ref)
        if fp is None:
            errors.append(f"Missing switch {sw_ref} on Riser PCB")
            continue
        # Center 4mm NPTH boss pad defines the mechanical switch center
        boss_pads = [
            p for p in fp.Pads() if p.GetNumber() == "" and pcbnew.ToMM(p.GetDrillSize().x) >= 3.5
        ]
        if not boss_pads:
            errors.append(f"Could not locate 4mm boss pad on {sw_ref}")
            continue
        bp = boss_pads[0]
        rlx = pcbnew.ToMM(bp.GetPosition().x) - rx0
        rly = pcbnew.ToMM(bp.GetPosition().y) - ry0
        mlx = rlx + off_x
        mly = rly + off_y
        plx = mlx + panel_x_off
        ply = mly + panel_y_off
        print(
            f"  {sw_ref:5s} riser=({rlx:5.2f}, {rly:5.2f}) "
            f"main=({mlx:6.2f}, {mly:5.2f}) panel=({plx:6.2f}, {ply:6.2f})"
        )
        if abs(plx - exp_px) > 0.01 or abs(ply - expected_panel_y) > 0.01:
            errors.append(
                f"{sw_ref} center ({plx:.2f}, {ply:.2f}) != "
                f"expected ({exp_px:.2f}, {expected_panel_y:.2f})"
            )
        if sw_ref != "SW9":
            led_pads = {p.GetNumber(): p for p in fp.Pads() if p.GetNumber() in ("3", "4")}
            for lpin in ("3", "4"):
                lp = led_pads.get(lpin)
                if lp is None:
                    errors.append(f"{sw_ref} missing LED pad {lpin}")
                    continue
                ly = pcbnew.ToMM(lp.GetPosition().y) - ry0
                if ly >= rly:
                    errors.append(
                        f"{sw_ref} LED pad {lpin} is NOT north-facing (y={ly:.2f} >= {rly:.2f})"
                    )

    if not errors:
        print(
            "\nMating Verification: PASS "
            "(12/12 J_MX pins + 4/4 M3 holes + 5/5 MX switches exact 1:1)"
        )
    else:
        print(f"\nMating Verification: FAIL ({len(errors)} issue(s)):")
        for err in errors:
            print(f"  - {err}")
    return errors


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for Riser Stage 1/2 build, mating check, and production export."""
    args_list = list(sys.argv[1:] if argv is None else argv)
    if "--verify-mating" in args_list:
        errs = verify_mating()
        return 1 if errs else 0
    return run_standalone_cli(CONFIG, args_list)


if __name__ == "__main__":
    raise SystemExit(main())

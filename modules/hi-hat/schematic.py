"""Deterministic KiCad 10 single-sheet A3 schematic generator for Hi-Hat."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / ".agents" / "skills" / "kicad-schematic-layout" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from sch_builder import (  # noqa: E402
    SchematicBuilder,
    load_netlist_parts_metadata,
    load_skidl_parts_metadata,
    verify_schematic,
)


def _place_zone_1_tune_and_oscillators(b: SchematicBuilder) -> None:
    """Zone 1: TUNE / TUNE CV diff amp (U1B), clamped variable VDD, and 6x CD40106BM oscs."""
    b.section_box(
        "1. TUNE DIFF AMP, VARIABLE VDD & 6x CD40106BM OSCILLATORS",
        17.78,
        17.78,
        242.57,
        144.78,
    )

    # TUNE CV jack XS2 -> R2 (B10k) -> R18 -> VD_TCV (BAT54S) -> U1B.6
    b.place(
        "XS2",
        27.94,
        40.64,
        mirror="x",
        ref_offset=(-1.27, -7.62),
        val_offset=(-1.27, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    b.power("GND", 35.56, 30.48, angle=180)
    b.wire(b.pin("XS2", "TN"), (35.56, 38.10), (35.56, 30.48))
    b.power("GND", 35.56, 50.80, angle=0)
    b.wire(b.pin("XS2", "S"), (35.56, 43.18), (35.56, 50.80))

    b.place(
        "R2",
        46.99,
        44.45,
        mirror="x",
        ref_offset=(5.08, -5.08),
        val_offset=(5.08, -2.54),
        ref_justify="left",
        val_justify="left",
    )
    b.text("TUNE CV", 52.07, 36.83, size=1.27, bold=True, justify="left")
    b.wire(b.pin("XS2", "T"), b.pin("R2", "3"))
    b.power("GND", 46.99, 53.34, angle=0)
    b.wire(b.pin("R2", "1"), (46.99, 53.34))
    r2_mp = b.pin("R2", "MP")
    b.power("GND", r2_mp[0], 53.34, angle=0)
    b.wire(r2_mp, (r2_mp[0], 53.34))

    b.place(
        "R18",
        59.69,
        44.45,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("R2", "2"), b.pin("R18", "1"))

    b.place(
        "VD_TCV",
        72.39,
        44.45,
        angle=90,
        ref_offset=(2.54, -7.62),
        val_offset=(2.54, -5.08),
        ref_justify="left",
        val_justify="left",
    )
    b.power("+12V", 72.39, 31.75, angle=0)
    b.power("GND", 72.39, 57.15, angle=0)
    b.wire(b.pin("VD_TCV", "2"), (72.39, 31.75))
    b.wire(b.pin("VD_TCV", "1"), (72.39, 57.15))
    b.wire(
        b.pin("R18", "2"),
        (64.77, 44.45),
        (64.77, 60.96),
        (77.47, 60.96),
        (77.47, 44.45),
        b.pin("VD_TCV", "3"),
    )

    # TUNE pot R1 (B100k) -> R19 / R21 -> U1B.5
    b.place(
        "R1",
        46.99,
        80.01,
        angle=0,
        ref_offset=(5.08, -5.08),
        val_offset=(5.08, -2.54),
        ref_justify="left",
        val_justify="left",
    )
    b.text("TUNE", 52.07, 72.39, size=1.27, bold=True, justify="left")
    b.power("+12V", 46.99, 69.85, angle=0)
    b.wire(b.pin("R1", "1"), (46.99, 69.85))
    b.power("GND", 46.99, 90.17, angle=0)
    b.wire(b.pin("R1", "3"), (46.99, 90.17))
    r1_mp = b.pin("R1", "MP")
    b.power("GND", r1_mp[0], 90.17, angle=0)
    b.wire(r1_mp, (r1_mp[0], 90.17))

    b.place(
        "R19",
        59.69,
        80.01,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("R1", "2"), b.pin("R19", "1"))

    b.place("R21", 72.39, 90.17, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 72.39, 97.79, angle=0)
    b.wire(b.pin("R19", "2"), (72.39, 80.01), b.pin("R21", "1"))
    b.wire(b.pin("R21", "2"), (72.39, 97.79))

    # U1B diff amp (unit=2, mirror="x")
    b.place(
        "U1",
        93.98,
        46.99,
        unit=2,
        mirror="x",
        ref_offset=(0.0, 6.35),
        val_offset=(0.0, 8.89),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((77.47, 44.45), b.pin("U1", "6", unit=2))
    b.wire((72.39, 80.01), (81.28, 80.01), (81.28, 49.53), b.pin("U1", "5", unit=2))

    b.place(
        "R22",
        93.98,
        30.48,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((77.47, 44.45), (77.47, 30.48), b.pin("R22", "1"))
    b.wire(b.pin("U1", "7", unit=2), (105.41, 46.99), (105.41, 30.48), b.pin("R22", "2"))

    # VD1 -> VDD_CTRL (R23 +12V, R11 51k GND) -> VT1 -> DD1_VDD (C8, TP5)
    b.place(
        "VD1",
        113.03,
        46.99,
        angle=180,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((105.41, 46.99), b.pin("VD1", "2"))

    b.place("R23", 121.92, 35.56, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("+12V", 121.92, 26.67, angle=0)
    b.wire((121.92, 26.67), b.pin("R23", "1"))
    b.wire(b.pin("VD1", "1"), (121.92, 46.99), b.pin("R23", "2"))

    b.place(
        "R11",
        121.92,
        58.42,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 121.92, 66.04, angle=0)
    b.wire((121.92, 46.99), b.pin("R11", "1"))
    b.wire(b.pin("R11", "2"), (121.92, 66.04))

    b.place(
        "VT1",
        134.62,
        46.99,
        angle=0,
        ref_offset=(-1.27, -6.35),
        val_offset=(-1.27, -3.81),
        ref_justify="right",
        val_justify="right",
    )
    b.power("+12V", 137.16, 36.83, angle=0)
    b.wire((121.92, 46.99), b.pin("VT1", "1"))
    b.wire(b.pin("VT1", "3"), (137.16, 36.83))

    b.place(
        "C8",
        137.16,
        74.93,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 137.16, 82.55, angle=0)
    b.wire(b.pin("VT1", "2"), (137.16, 62.23), b.pin("C8", "1"))
    b.wire(b.pin("C8", "2"), (137.16, 82.55))

    b.wire((137.16, 62.23), (144.78, 62.23), (144.78, 109.22))
    if getattr(b, "has_part", lambda _r: True)("TP5"):
        b.place("TP5", 137.16, 99.06, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
        b.wire((144.78, 109.22), (137.16, 109.22), b.pin("TP5", "1"))
    b.wire((144.78, 109.22), (144.78, 118.11), (124.46, 118.11))
    b.label("DD1_VDD", 124.46, 118.11, justify="left bottom")

    # 6x CD40106BM relaxation oscillators in 2 columns x 3 rows -> OSC_MIX
    osc_layout = (
        # (unit, pin_in, pin_out, c_ref, r_t_ref, r_m_ref, x_base, y_row)
        (1, "1", "2", "C1", "R5", "R12", 154.94, 38.10),
        (2, "3", "4", "C2", "R6", "R13", 154.94, 72.39),
        (3, "5", "6", "C3", "R7", "R14", 154.94, 106.68),
        (4, "9", "8", "C4", "R8", "R15", 201.93, 38.10),
        (5, "11", "10", "C5", "R9", "R16", 201.93, 72.39),
        (6, "13", "12", "C6", "R10", "R17", 201.93, 106.68),
    )
    mix_bus_x_col1 = 189.23
    mix_bus_x_col2 = 236.22

    for unit, pin_in, pin_out, c_ref, r_t_ref, r_m_ref, xb, yr in osc_layout:
        # Cap C_i vertical left of DD1 input
        b.place(
            c_ref,
            xb,
            yr + 6.35,
            angle=0,
            ref_offset=(-2.54, -1.27),
            val_offset=(-2.54, 1.27),
            ref_justify="right",
            val_justify="right",
        )
        b.power("GND", xb, yr + 13.97, angle=0)
        b.wire(b.pin(c_ref, "2"), (xb, yr + 13.97))

        # Schmitt inverter unit
        b.place(
            "DD1",
            xb + 11.43,
            yr,
            unit=unit,
            angle=0,
            ref_offset=(0.0, 6.35),
            val_offset=(0.0, 8.89),
            ref_justify="center",
            val_justify="center",
        )
        b.wire(b.pin(c_ref, "1"), (xb, yr), b.pin("DD1", pin_in, unit=unit))

        # Timing resistor above inverter
        b.place(
            r_t_ref,
            xb + 11.43,
            yr - 10.16,
            angle=90,
            ref_offset=(0.0, -3.81),
            val_offset=(0.0, 3.81),
            ref_justify="center",
            val_justify="center",
        )
        b.wire((xb, yr), (xb, yr - 10.16), b.pin(r_t_ref, "1"))
        b.wire(
            b.pin("DD1", pin_out, unit=unit),
            (xb + 20.32, yr),
            (xb + 20.32, yr - 10.16),
            b.pin(r_t_ref, "2"),
        )

        # Mixing resistor to column bus
        b.place(
            r_m_ref,
            xb + 27.94,
            yr,
            angle=90,
            ref_offset=(0.0, -3.81),
            val_offset=(0.0, 3.81),
            ref_justify="center",
            val_justify="center",
        )
        b.wire((xb + 20.32, yr), b.pin(r_m_ref, "1"))
        bus_x = mix_bus_x_col1 if xb < 180.0 else mix_bus_x_col2
        b.wire(b.pin(r_m_ref, "2"), (bus_x, yr))

    # Connect Col 1 & Col 2 OSC_MIX buses, R20 (680R) to GND, and OSC_MIX label
    b.wire((mix_bus_x_col1, 38.10), (mix_bus_x_col1, 106.68), (mix_bus_x_col1, 127.00))
    b.wire((mix_bus_x_col2, 38.10), (mix_bus_x_col2, 106.68), (mix_bus_x_col2, 127.00))
    b.wire((mix_bus_x_col1, 127.00), (mix_bus_x_col2, 127.00), (240.03, 127.00))
    b.label("OSC_MIX", 240.03, 127.00, justify="right bottom")

    b.place(
        "R20",
        213.36,
        133.35,
        angle=0,
        ref_offset=(2.54, -1.27),
        val_offset=(2.54, 1.27),
    )
    b.wire((213.36, 127.00), b.pin("R20", "1"))
    b.power("GND", 213.36, 139.70, angle=0)
    b.wire(b.pin("R20", "2"), (213.36, 139.70))


def _place_zone_2_bpf_vca_hpf(
    b: SchematicBuilder,
    *,
    audio_out_label: str | None = None,
) -> None:
    """Zone 2: Active MFB bandpass filter (U1A), BJT VCA (C16/VT2/VD6), Sallen-Key HPF (U1C)."""
    b.section_box(
        "2. ACTIVE BANDPASS FILTER, BJT VCA & SALLEN-KEY HPF OUTPUT",
        246.38,
        17.78,
        403.86,
        144.78,
    )

    # Top half: OSC_MIX -> C7 -> R24 -> U1A MFB BPF (C9, C11, R3 TONE, R29, R26) -> TP2 -> BP_OUT
    b.wire((248.92, 62.23), (257.81, 62.23))
    b.label("OSC_MIX", 248.92, 62.23, justify="left bottom")

    b.place(
        "C7",
        261.62,
        62.23,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.place(
        "R24",
        274.32,
        62.23,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("C7", "2"), b.pin("R24", "1"))

    b.place(
        "U1",
        304.80,
        64.77,
        unit=1,
        mirror="x",
        ref_offset=(0.0, 6.35),
        val_offset=(0.0, 8.89),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("R24", "2"), b.pin("U1", "2", unit=1))
    b.power("GND", 293.37, 72.39, angle=0)
    b.wire(b.pin("U1", "3", unit=1), (293.37, 67.31), (293.37, 72.39))

    # Bridged-T feedback above U1A: C9, C11 at Y=49.53; R26 at Y=30.48; R3+R29 right of U1A/above
    b.place(
        "C9",
        295.91,
        49.53,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.place(
        "C11",
        313.69,
        49.53,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((285.75, 62.23), (285.75, 49.53), b.pin("C9", "1"))
    b.wire(b.pin("C9", "2"), (304.80, 49.53), b.pin("C11", "1"))
    b.wire(b.pin("U1", "1", unit=1), (322.58, 64.77), (322.58, 49.53), b.pin("C11", "2"))

    b.place(
        "R26",
        304.80,
        30.48,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((285.75, 49.53), (285.75, 30.48), b.pin("R26", "1"))
    b.wire((322.58, 49.53), (322.58, 30.48), b.pin("R26", "2"))

    # TONE pot R3 (B10k) + R29 (4.7k) tapped from BP_MID (304.80, 49.53) to the right
    b.place(
        "R3",
        336.55,
        39.37,
        angle=0,
        ref_offset=(7.62, -5.08),
        val_offset=(7.62, -2.54),
        ref_justify="left",
        val_justify="left",
    )
    b.text("TONE", 344.17, 31.75, size=1.27, bold=True, justify="left")
    b.wire((304.80, 49.53), (304.80, 43.18), (336.55, 43.18), b.pin("R3", "3"))
    b.wire(b.pin("R3", "1"), (342.90, 35.56), (342.90, 39.37), b.pin("R3", "2"))
    r3_mp = b.pin("R3", "MP")
    b.power("GND", r3_mp[0], round(r3_mp[1] - 7.62, 4), angle=180)
    b.wire(r3_mp, (r3_mp[0], round(r3_mp[1] - 7.62, 4)))

    b.place("R29", 349.25, 48.26, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 349.25, 55.88, angle=0)
    b.wire((342.90, 39.37), (349.25, 39.37), b.pin("R29", "1"))
    b.wire(b.pin("R29", "2"), (349.25, 55.88))

    b.wire((322.58, 64.77), (331.47, 64.77), (345.44, 64.77))
    if getattr(b, "has_part", lambda _r: True)("TP2"):
        b.place("TP2", 331.47, 57.15, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
        b.wire(b.pin("TP2", "1"), (331.47, 64.77))
    b.label("BP_OUT", 345.44, 64.77, justify="right bottom")

    # Bottom half: BP_OUT -> C16 -> VT2 VCA -> VD6 -> TP3 -> C23/C24 HPF (U1C) -> TP7 -> R47 -> XS5
    b.wire((248.92, 111.76), (257.81, 111.76))
    b.label("BP_OUT", 248.92, 111.76, justify="left bottom")

    b.place(
        "C16",
        261.62,
        111.76,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.place(
        "R33",
        267.97,
        99.06,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("+12V", 267.97, 90.17, angle=0)
    b.wire((267.97, 90.17), b.pin("R33", "1"))
    b.wire(b.pin("C16", "1"), (257.81, 111.76))
    b.wire(b.pin("C16", "2"), (267.97, 111.76), b.pin("R33", "2"))

    b.place(
        "VT2",
        278.13,
        111.76,
        angle=0,
        ref_offset=(-1.27, -6.35),
        val_offset=(-1.27, -3.81),
        ref_justify="right",
        val_justify="right",
    )
    b.wire((267.97, 111.76), b.pin("VT2", "1"))

    b.place(
        "R36",
        280.67,
        124.46,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 280.67, 132.08, angle=0)
    b.wire(b.pin("VT2", "2"), b.pin("R36", "1"))
    b.wire(b.pin("R36", "2"), (280.67, 132.08))

    b.place("C21", 289.56, 116.84, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 289.56, 124.46, angle=0)
    b.wire(b.pin("VT2", "3"), (289.56, 106.68), b.pin("C21", "1"))
    b.wire(b.pin("C21", "2"), (289.56, 124.46))

    b.place(
        "VD6",
        299.72,
        106.68,
        angle=0,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((289.56, 106.68), b.pin("VD6", "1"))

    b.wire(b.pin("VD6", "2"), (307.34, 106.68))
    if getattr(b, "has_part", lambda _r: True)("TP3"):
        b.place("TP3", 307.34, 96.52, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
        b.wire((307.34, 106.68), (307.34, 96.52))
    b.wire((307.34, 106.68), (307.34, 120.65), (299.72, 120.65))
    b.label("VCA_OUT", 299.72, 120.65, justify="left bottom")

    # Sallen-Key HPF: C23 -> C24 -> U1C (+ top pin 10, - bot pin 9, out 8)
    b.place(
        "C23",
        316.23,
        106.68,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((307.34, 106.68), b.pin("C23", "1"))

    b.place(
        "C24",
        331.47,
        106.68,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("C23", "2"), (323.85, 106.68), b.pin("C24", "1"))

    b.place("R44", 339.09, 118.11, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 339.09, 125.73, angle=0)
    b.wire(b.pin("C24", "2"), (339.09, 106.68), b.pin("R44", "1"))
    b.wire(b.pin("R44", "2"), (339.09, 125.73))

    b.place(
        "U1",
        353.06,
        109.22,
        unit=3,
        angle=0,
        ref_offset=(0.0, -7.62),
        val_offset=(0.0, -5.08),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((339.09, 106.68), b.pin("U1", "10", unit=3))

    b.place(
        "R46",
        345.44,
        88.90,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((323.85, 106.68), (323.85, 88.90), b.pin("R46", "1"))
    b.wire(b.pin("U1", "8", unit=3), (363.22, 109.22), (363.22, 88.90), b.pin("R46", "2"))

    b.place(
        "R43",
        345.44,
        129.54,
        angle=0,
        ref_offset=(2.54, -1.27),
        val_offset=(2.54, 1.27),
    )
    b.power("GND", 345.44, 138.43, angle=0)
    b.wire(b.pin("U1", "9", unit=3), (345.44, 111.76), (345.44, 121.92), b.pin("R43", "1"))
    b.wire(b.pin("R43", "2"), (345.44, 138.43))

    b.place(
        "R45",
        355.60,
        121.92,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((345.44, 121.92), b.pin("R45", "1"))
    b.wire(b.pin("R45", "2"), (363.22, 121.92), (363.22, 109.22))

    b.wire((363.22, 109.22), (367.03, 109.22))
    if getattr(b, "has_part", lambda _r: True)("TP7"):
        b.place("TP7", 367.03, 99.06, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
        b.wire((367.03, 109.22), (367.03, 99.06))
    if audio_out_label is not None:
        b.wire((367.03, 109.22), (367.03, 132.08), (374.65, 132.08))
        b.hierarchical_label(
            audio_out_label, 374.65, 132.08, shape="output", angle=0, justify="left"
        )

    b.place(
        "R47",
        375.92,
        109.22,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((367.03, 109.22), b.pin("R47", "1"))

    b.place(
        "XS5",
        393.70,
        109.22,
        angle=180,
        ref_offset=(1.27, -7.62),
        val_offset=(1.27, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("R47", "2"), b.pin("XS5", "T"))
    b.no_connect(b.pin("XS5", "TN"))
    b.power("GND", 386.08, 120.65, angle=0)
    b.wire(b.pin("XS5", "S"), (386.08, 111.76), (386.08, 120.65))


def _place_zone_3_trigger_accent_led(
    b: SchematicBuilder,
    *,
    acc_norm_label: str | None = None,
    acc_tip_label: str | None = None,
) -> None:
    """Zone 3: External/manual TRIG, U1D comparator, ACC shunt, VT4 buffer, and VT7 LED sink."""
    b.section_box(
        "3. TRIGGER, MANUAL TRIG, ACCENT & LED DRIVER",
        17.78,
        148.59,
        156.21,
        281.94,
    )

    # Manual TRIG: SW1 -> R48 -> R49 / C10B -> VD9 -> VD10 -> TRIG_DIFF
    b.place(
        "SW1",
        33.02,
        167.64,
        ref_offset=(0.0, -5.08),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.power("+12V", 24.13, 160.02, angle=0)
    b.wire((24.13, 160.02), (24.13, 167.64), b.pin("SW1", "1"))

    b.place(
        "R48",
        46.99,
        167.64,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("SW1", "2"), b.pin("R48", "1"))

    b.place("R49", 55.88, 177.80, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 55.88, 185.42, angle=0)
    b.wire(b.pin("R48", "2"), (55.88, 167.64), b.pin("R49", "1"))
    b.wire(b.pin("R49", "2"), (55.88, 185.42))

    b.place(
        "C10B",
        64.77,
        167.64,
        angle=90,
        ref_offset=(0.0, -4.445),
        val_offset=(0.0, 4.445),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((55.88, 167.64), b.pin("C10B", "1"))

    b.place("VD9", 73.66, 177.80, angle=270, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 73.66, 185.42, angle=0)
    b.wire(b.pin("C10B", "2"), (73.66, 167.64), b.pin("VD9", "1"))
    b.wire(b.pin("VD9", "2"), (73.66, 185.42))

    b.place(
        "VD10",
        82.55,
        167.64,
        angle=180,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((73.66, 167.64), b.pin("VD10", "2"))

    # External TRIG jack XS4 -> R25 / C10 / R30 / VD4 -> U1D (unit=4, +12, -13, out 14)
    b.place(
        "XS4",
        27.94,
        198.12,
        angle=0,
        ref_offset=(-1.27, -7.62),
        val_offset=(-1.27, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    b.power("GND", 38.10, 190.50, angle=180)
    b.wire(b.pin("XS4", "S"), (35.56, 195.58), (35.56, 190.50), (38.10, 190.50))
    b.power("GND", 35.56, 208.28, angle=0)
    b.wire(b.pin("XS4", "TN"), (35.56, 200.66), (35.56, 208.28))

    b.place("R25", 44.45, 208.28, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 44.45, 215.90, angle=0)
    b.wire(b.pin("XS4", "T"), (44.45, 198.12), b.pin("R25", "1"))
    b.wire(b.pin("R25", "2"), (44.45, 215.90))

    b.place(
        "C10",
        53.34,
        198.12,
        angle=90,
        ref_offset=(0.0, -4.445),
        val_offset=(0.0, 4.445),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((44.45, 198.12), b.pin("C10", "1"))

    b.place("R30", 63.50, 208.28, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 63.50, 215.90, angle=0)
    b.wire(b.pin("C10", "2"), (63.50, 198.12), b.pin("R30", "1"))
    b.wire(b.pin("R30", "2"), (63.50, 215.90))

    b.place("VD4", 73.66, 208.28, angle=270, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 73.66, 215.90, angle=0)
    b.wire((63.50, 198.12), (73.66, 198.12), b.pin("VD4", "1"))
    b.wire(b.pin("VD4", "2"), (73.66, 215.90))

    b.place(
        "U1",
        99.06,
        198.12,
        unit=4,
        angle=0,
        ref_offset=(0.0, -7.62),
        val_offset=(0.0, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((73.66, 198.12), (88.90, 198.12), (88.90, 195.58), b.pin("U1", "12", unit=4))
    b.wire(b.pin("VD10", "1"), (88.90, 167.64), (88.90, 195.58))

    # Threshold divider R32 (+12V) / R31 (GND)
    b.place("R32", 107.95, 215.90, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("+12V", 107.95, 208.28, angle=0)
    b.wire((107.95, 208.28), b.pin("R32", "1"))

    b.place("R31", 107.95, 226.06, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 107.95, 233.68, angle=0)
    b.wire(b.pin("R32", "2"), (107.95, 220.98), b.pin("R31", "1"))
    b.wire(b.pin("R31", "2"), (107.95, 233.68))
    b.wire((107.95, 220.98), (88.90, 220.98), (88.90, 200.66), b.pin("U1", "13", unit=4))

    b.wire(b.pin("U1", "14", unit=4), (109.22, 198.12))
    if getattr(b, "has_part", lambda _r: True)("TP1"):
        b.place("TP1", 109.22, 190.50, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
        b.wire(b.pin("TP1", "1"), (109.22, 198.12))

    b.place(
        "R35",
        118.11,
        198.12,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((109.22, 198.12), b.pin("R35", "1"))

    b.place("R38", 124.46, 212.09, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 124.46, 219.71, angle=0)
    b.wire(b.pin("R35", "2"), (124.46, 198.12), b.pin("R38", "1"))
    b.wire(b.pin("R38", "2"), (124.46, 219.71))

    if getattr(b, "has_part", lambda _r: True)("VD13"):
        b.place(
            "VD13",
            135.89,
            212.09,
            angle=270,
            ref_offset=(2.54, -1.27),
            val_offset=(2.54, 1.27),
        )
        b.power("GND", 135.89, 219.71, angle=0)
        b.wire((124.46, 205.74), (135.89, 205.74), b.pin("VD13", "1"))
        b.wire(b.pin("VD13", "2"), (135.89, 219.71))

    b.place(
        "VT4",
        132.08,
        198.12,
        angle=0,
        ref_offset=(-1.27, -6.35),
        val_offset=(-1.27, -3.81),
        ref_justify="right",
        val_justify="right",
    )
    b.power("+12V", 134.62, 187.96, angle=0)
    b.wire((124.46, 198.12), b.pin("VT4", "1"))
    b.wire(b.pin("VT4", "3"), (134.62, 187.96))

    b.wire(b.pin("VT4", "2"), (134.62, 203.20), (139.70, 203.20), (153.67, 203.20))
    if getattr(b, "has_part", lambda _r: True)("TP4"):
        b.place("TP4", 139.70, 194.31, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
        b.wire(b.pin("TP4", "1"), (139.70, 203.20))
    b.label("TRIG_PULSE", 153.67, 203.20, justify="right bottom")

    # ACC jack XS1 -> R50 (+12V norm) / R34 -> BAT54S VD5 -> PNP VT3 -> R37 -> TRIG_LEVEL
    b.place(
        "XS1",
        27.94,
        238.76,
        mirror="x",
        ref_offset=(-1.27, -7.62),
        val_offset=(-1.27, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    if getattr(b, "has_part", lambda _r: True)("R50"):
        b.place(
            "R50",
            44.45,
            227.33,
            angle=90,
            ref_offset=(0.0, -3.81),
            val_offset=(0.0, 3.81),
            ref_justify="center",
            val_justify="center",
        )
        b.power("+12V", 50.80, 219.71, angle=0)
        b.wire(b.pin("XS1", "TN"), (35.56, 236.22), (35.56, 227.33), b.pin("R50", "1"))
        b.wire(b.pin("R50", "2"), (50.80, 227.33), (50.80, 219.71))
    else:
        b.wire(b.pin("XS1", "TN"), (35.56, 236.22), (35.56, 227.33), (44.45, 227.33))
        b.hierarchical_label(
            acc_norm_label or "ACC_NORM_IN",
            44.45,
            227.33,
            shape="input",
            angle=0,
            justify="left",
        )

    b.power("GND", 35.56, 248.92, angle=0)
    b.wire(b.pin("XS1", "S"), (35.56, 241.30), (35.56, 248.92))

    b.place(
        "R34",
        44.45,
        238.76,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("XS1", "T"), b.pin("R34", "1"))
    if acc_tip_label is not None:
        b.wire((38.10, 238.76), (38.10, 259.08), (72.39, 259.08))
        b.hierarchical_label(acc_tip_label, 72.39, 259.08, shape="output", angle=0, justify="left")

    b.place(
        "VD5",
        62.23,
        238.76,
        angle=90,
        ref_offset=(2.54, -7.62),
        val_offset=(2.54, -5.08),
        ref_justify="left",
        val_justify="left",
    )
    b.power("+12V", 62.23, 227.33, angle=0)
    b.power("GND", 62.23, 250.19, angle=0)
    b.wire(b.pin("VD5", "2"), (62.23, 227.33))
    b.wire(b.pin("VD5", "1"), (62.23, 250.19))
    b.wire(
        b.pin("R34", "2"),
        (50.80, 238.76),
        (50.80, 255.27),
        (67.31, 255.27),
        (67.31, 238.76),
        b.pin("VD5", "3"),
    )

    b.place(
        "VT3",
        82.55,
        238.76,
        mirror="x",
        ref_offset=(-2.54, -5.08),
        val_offset=(-2.54, -2.54),
        ref_justify="right",
        val_justify="right",
    )
    b.wire((67.31, 238.76), b.pin("VT3", "1"))
    b.power("GND", 85.09, 248.92, angle=0)
    b.wire(b.pin("VT3", "3"), (85.09, 248.92))

    if getattr(b, "has_part", lambda _r: True)("VD14"):
        b.place(
            "VD14",
            93.98,
            233.68,
            angle=0,
            ref_offset=(0.0, -3.81),
            val_offset=(0.0, 3.81),
            ref_justify="center",
            val_justify="center",
        )
        b.place(
            "R37",
            106.68,
            233.68,
            angle=90,
            ref_offset=(0.0, -3.81),
            val_offset=(0.0, 3.81),
            ref_justify="center",
            val_justify="center",
        )
        b.wire(b.pin("VT3", "2"), b.pin("VD14", "1"))
        b.wire(b.pin("VD14", "2"), b.pin("R37", "1"))
        b.wire(
            b.pin("R37", "2"),
            (115.57, 233.68),
            (115.57, 203.20),
            (124.46, 203.20),
            (124.46, 198.12),
        )
    else:
        b.place(
            "R37",
            96.52,
            233.68,
            angle=90,
            ref_offset=(0.0, -3.81),
            val_offset=(0.0, 3.81),
            ref_justify="center",
            val_justify="center",
        )
        b.wire(b.pin("VT3", "2"), b.pin("R37", "1"))
        b.wire(
            b.pin("R37", "2"),
            (100.33, 238.76),
            (115.57, 238.76),
            (115.57, 203.20),
            (124.46, 203.20),
            (124.46, 198.12),
        )

    # Pre-buffered 2-BJT high-side LED indicator (VT8 -> VD11 -> C_LED/R_LED_DIS -> VT7)
    b.place(
        "R_LED_CHG",
        31.75,
        266.70,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((19.05, 266.70), b.pin("R_LED_CHG", "1"))
    b.label("TRIG_PULSE", 19.05, 266.70, justify="left bottom")

    b.place(
        "VT8",
        44.45,
        266.70,
        angle=0,
        ref_offset=(3.81, -1.27),
        val_offset=(3.81, 1.27),
    )
    b.wire(b.pin("R_LED_CHG", "2"), b.pin("VT8", "1"))

    b.place("R_LED_BE", 46.99, 274.32, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 46.99, 279.40, angle=0)
    b.wire(b.pin("VT8", "2"), b.pin("R_LED_BE", "1"))
    b.wire(b.pin("R_LED_BE", "2"), (46.99, 279.40))

    b.place("R_LED_BC", 46.99, 254.00, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("+12V", 46.99, 247.65, angle=0)
    b.wire((46.99, 247.65), b.pin("R_LED_BC", "1"))
    b.wire(b.pin("R_LED_BC", "2"), b.pin("VT8", "3"))

    b.place(
        "VD11",
        59.69,
        260.35,
        angle=0,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((46.99, 260.35), b.pin("VD11", "1"))

    b.place("C_LED", 71.12, 252.73, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("+12V", 71.12, 246.38, angle=0)
    b.wire((71.12, 246.38), b.pin("C_LED", "1"))
    b.wire(b.pin("VD11", "2"), (71.12, 260.35), b.pin("C_LED", "2"))

    b.place("R_LED_DIS", 83.82, 252.73, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("+12V", 83.82, 246.38, angle=0)
    b.wire((83.82, 246.38), b.pin("R_LED_DIS", "1"))
    b.wire((71.12, 260.35), (83.82, 260.35), b.pin("R_LED_DIS", "2"))

    b.place(
        "VT7",
        96.52,
        260.35,
        mirror="x",
        ref_offset=(3.81, -1.27),
        val_offset=(3.81, 1.27),
    )
    b.wire((83.82, 260.35), b.pin("VT7", "1"))

    b.place("R_LED_E", 99.06, 252.73, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("+12V", 99.06, 246.38, angle=0)
    b.wire((99.06, 246.38), b.pin("R_LED_E", "1"))
    b.wire(b.pin("R_LED_E", "2"), b.pin("VT7", "2"))

    b.place(
        "R_LED_C",
        111.76,
        269.24,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("VT7", "3"), (99.06, 269.24), b.pin("R_LED_C", "1"))

    b.place(
        "D_TRIG",
        127.00,
        269.24,
        angle=180,
        ref_offset=(0.0, -5.08),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.power("GND", 137.16, 275.59, angle=0)
    b.wire(b.pin("R_LED_C", "2"), b.pin("D_TRIG", "2"))
    b.wire(b.pin("D_TRIG", "1"), (137.16, 269.24), (137.16, 275.59))


def _place_zone_4_decay_envelope(b: SchematicBuilder) -> None:
    """Zone 4: Decay envelope (VD8, C22, R40, R4, R41), DECAY CV (XS3, VD7, VT5), and VT6 buffer."""
    b.section_box(
        "4. DECAY ENVELOPE & DECAY CV CLAMP",
        160.02,
        148.59,
        288.29,
        281.94,
    )

    b.wire((162.56, 172.72), (172.72, 172.72))
    b.label("TRIG_PULSE", 162.56, 172.72, justify="left bottom")

    b.place(
        "VD8",
        176.53,
        172.72,
        angle=180,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )

    b.place(
        "C22",
        184.15,
        184.15,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 184.15, 191.77, angle=0)
    b.wire(b.pin("VD8", "1"), (184.15, 172.72), b.pin("C22", "1"))
    b.wire(b.pin("C22", "2"), (184.15, 191.77))

    b.place(
        "R40",
        198.12,
        184.15,
        angle=0,
        ref_offset=(2.54, -1.27),
        val_offset=(2.54, 1.27),
    )
    b.power("GND", 198.12, 191.77, angle=0)
    b.wire((184.15, 172.72), (198.12, 172.72), b.pin("R40", "1"))
    b.wire(b.pin("R40", "2"), (198.12, 191.77))

    # VT6 follower -> TP6 -> R42 -> VCA_OUT
    b.place(
        "VT6",
        227.33,
        172.72,
        angle=0,
        ref_offset=(-1.27, -6.35),
        val_offset=(-1.27, -3.81),
        ref_justify="right",
        val_justify="right",
    )
    b.power("+12V", 229.87, 162.56, angle=0)
    b.wire((198.12, 172.72), b.pin("VT6", "1"))
    b.wire(b.pin("VT6", "3"), (229.87, 162.56))

    b.wire(b.pin("VT6", "2"), (229.87, 177.80), (236.22, 177.80), (255.27, 177.80))
    if getattr(b, "has_part", lambda _r: True)("TP6"):
        b.place("TP6", 236.22, 168.91, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
        b.wire(b.pin("TP6", "1"), (236.22, 177.80))

    b.place(
        "R42",
        259.08,
        177.80,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("R42", "2"), (284.48, 177.80))
    b.label("VCA_OUT", 284.48, 177.80, justify="right bottom")

    # DECAY CV jack XS3 -> R39 -> VD7 (BAT54S) -> VT5 (BC858B) <- R41 <- R4 (DECAY) <- ENV_CAP
    b.place(
        "XS3",
        170.18,
        245.11,
        angle=0,
        ref_offset=(-1.27, -7.62),
        val_offset=(-1.27, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    b.power("GND", 180.34, 237.49, angle=180)
    b.wire(b.pin("XS3", "S"), (177.80, 242.57), (177.80, 237.49), (180.34, 237.49))
    b.power("GND", 177.80, 255.27, angle=0)
    b.wire(b.pin("XS3", "TN"), (177.80, 247.65), (177.80, 255.27))

    b.place(
        "R39",
        187.96,
        245.11,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("XS3", "T"), b.pin("R39", "1"))

    b.place(
        "VD7",
        205.74,
        245.11,
        angle=90,
        ref_offset=(2.54, -7.62),
        val_offset=(2.54, -5.08),
        ref_justify="left",
        val_justify="left",
    )
    b.power("+12V", 205.74, 233.68, angle=0)
    b.power("GND", 205.74, 256.54, angle=0)
    b.wire(b.pin("VD7", "2"), (205.74, 233.68))
    b.wire(b.pin("VD7", "1"), (205.74, 256.54))
    b.wire(
        b.pin("R39", "2"),
        (194.31, 245.11),
        (194.31, 261.62),
        (210.82, 261.62),
        (210.82, 245.11),
        b.pin("VD7", "3"),
    )

    b.place(
        "VT5",
        226.06,
        245.11,
        mirror="x",
        ref_offset=(-2.54, -5.08),
        val_offset=(-2.54, -2.54),
        ref_justify="right",
        val_justify="right",
    )
    b.wire((210.82, 245.11), b.pin("VT5", "1"))
    b.power("GND", 228.60, 255.27, angle=0)
    b.wire(b.pin("VT5", "3"), (228.60, 255.27))

    if getattr(b, "has_part", lambda _r: True)("VD15"):
        b.place(
            "R41",
            228.60,
            223.52,
            angle=0,
            ref_offset=(2.54, -1.27),
            val_offset=(2.54, 1.27),
        )
        b.place(
            "VD15",
            228.60,
            233.68,
            angle=90,
            ref_offset=(2.54, -1.27),
            val_offset=(2.54, 1.27),
        )
        b.wire(b.pin("R41", "2"), b.pin("VD15", "2"))
        b.wire(b.pin("VD15", "1"), (228.60, 240.03), b.pin("VT5", "2"))
    else:
        b.place(
            "R41",
            228.60,
            228.60,
            angle=0,
            ref_offset=(2.54, -1.27),
            val_offset=(2.54, 1.27),
        )
        b.wire(b.pin("VT5", "2"), (228.60, 240.03), b.pin("R41", "2"))

    b.place(
        "R4",
        228.60,
        207.01,
        angle=0,
        ref_offset=(5.08, -3.81),
        val_offset=(5.08, -1.27),
        ref_justify="left",
        val_justify="left",
    )
    b.text("DECAY", 233.68, 200.66, size=1.27, bold=True, justify="left")
    b.wire((210.82, 172.72), (210.82, 203.20), (228.60, 203.20), b.pin("R4", "1"))
    b.wire(b.pin("R4", "2"), (234.95, 207.01), (234.95, 210.82), b.pin("R4", "3"))
    b.wire(b.pin("R4", "3"), (228.60, 224.79), b.pin("R41", "1"))
    r4_mp = b.pin("R4", "MP")
    b.power("GND", r4_mp[0], 214.63, angle=0)
    b.wire(r4_mp, (r4_mp[0], 214.63))


def _place_zone_5_power_supply(b: SchematicBuilder) -> None:
    """Zone 5: J_PWR, VD2/VD3, R27/R28, C12-C15, C17/C18, U1E, DD1G, PWR_FLAGs, rail TPs."""
    b.section_box(
        "5. POWER ENTRY, IC POWER UNITS & TEST POINTS",
        292.10,
        148.59,
        403.86,
        245.11,
    )

    b.place(
        "J_PWR",
        304.80,
        195.58,
        mirror="x",
        ref_offset=(-1.27, -10.16),
        val_offset=(0.0, 17.78),
        ref_justify="center",
        val_justify="center",
    )

    # +12V entry PWR_IN_POS (pins 9, 10)
    b.wire(b.pin("J_PWR", "9"), (298.45, 190.50), (298.45, 180.34), (313.69, 180.34))
    b.wire(b.pin("J_PWR", "10"), (313.69, 190.50), (313.69, 180.34))

    # GND pins (3..8)
    b.wire(b.pin("J_PWR", "7"), (295.91, 193.04), (295.91, 214.63))
    b.wire(b.pin("J_PWR", "5"), (295.91, 195.58))
    b.wire(b.pin("J_PWR", "3"), (295.91, 198.12))
    b.wire(b.pin("J_PWR", "8"), (313.69, 193.04), (313.69, 209.55), (295.91, 209.55))
    b.wire(b.pin("J_PWR", "6"), (313.69, 195.58))
    b.wire(b.pin("J_PWR", "4"), (313.69, 198.12))
    b.power("GND", 295.91, 214.63, angle=0)

    # -12V entry PWR_IN_NEG (pins 1, 2)
    b.wire(b.pin("J_PWR", "1"), (299.72, 205.74), (312.42, 205.74), b.pin("J_PWR", "2"))
    b.wire((312.42, 205.74), (312.42, 219.71))

    # +12V rail: VD2 -> R27 -> C12, C14, C17, U1E.4, +12V (with PWR_FLAG)
    b.place(
        "VD2",
        321.31,
        166.37,
        angle=180,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((313.69, 180.34), (313.69, 166.37), b.pin("VD2", "2"))

    b.place(
        "R27",
        331.47,
        166.37,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("VD2", "1"), b.pin("R27", "1"))

    b.place(
        "C12",
        340.36,
        175.26,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 340.36, 182.88, angle=0)
    b.wire(b.pin("R27", "2"), (340.36, 166.37), b.pin("C12", "1"))
    b.wire(b.pin("C12", "2"), (340.36, 182.88))

    b.place(
        "C14",
        353.06,
        175.26,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 353.06, 182.88, angle=0)
    b.wire((340.36, 166.37), (353.06, 166.37), b.pin("C14", "1"))
    b.wire(b.pin("C14", "2"), (353.06, 182.88))

    b.place(
        "C17",
        364.49,
        175.26,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 364.49, 182.88, angle=0)
    b.wire((353.06, 166.37), (364.49, 166.37), b.pin("C17", "1"))
    b.wire(b.pin("C17", "2"), (364.49, 182.88))

    b.place(
        "U1",
        378.46,
        193.04,
        unit=5,
        angle=0,
        ref_offset=(-3.81, -1.27),
        val_offset=(-3.81, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.wire((364.49, 166.37), (375.92, 166.37), b.pin("U1", "4", unit=5))

    b.power("+12V", 384.81, 158.75, angle=0, pwr_flag=True, pwr_flag_offset=(5.08, 0.0))
    b.wire((375.92, 166.37), (384.81, 166.37), (384.81, 158.75))

    # -12V rail: VD3 -> R28 -> C13, C15, C18, U1E.11, -12V (with PWR_FLAG)
    b.place(
        "VD3",
        321.31,
        219.71,
        angle=0,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((312.42, 219.71), b.pin("VD3", "1"))

    b.place(
        "R28",
        331.47,
        219.71,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("VD3", "2"), b.pin("R28", "1"))

    b.place(
        "C13",
        340.36,
        209.55,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 340.36, 201.93, angle=180)
    b.wire(b.pin("R28", "2"), (340.36, 219.71), b.pin("C13", "2"))
    b.wire(b.pin("C13", "1"), (340.36, 201.93))

    b.place(
        "C15",
        353.06,
        209.55,
        angle=180,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 353.06, 201.93, angle=180)
    b.wire((340.36, 219.71), (353.06, 219.71), b.pin("C15", "1"))
    b.wire(b.pin("C15", "2"), (353.06, 201.93))

    b.place(
        "C18",
        364.49,
        209.55,
        angle=180,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 364.49, 201.93, angle=180)
    b.wire((353.06, 219.71), (364.49, 219.71), b.pin("C18", "1"))
    b.wire(b.pin("C18", "2"), (364.49, 201.93))

    b.wire((364.49, 219.71), (375.92, 219.71), b.pin("U1", "11", unit=5))

    b.power("-12V", 384.81, 224.79, angle=180, pwr_flag=True, pwr_flag_offset=(5.08, 0.0))
    b.wire((375.92, 219.71), (384.81, 219.71), (384.81, 224.79))

    # DD1 unit 7 (VDD=14, VSS=7) + PWR_FLAG on DD1_VDD
    b.place(
        "DD1",
        396.24,
        193.04,
        unit=7,
        angle=0,
        ref_offset=(-6.35, -1.27),
        val_offset=(-6.35, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.wire(b.pin("DD1", "14", unit=7), (396.24, 175.26))
    b.label("DD1_VDD", 396.24, 175.26, justify="right bottom")
    b.pwr_flag(400.05, 175.26, angle=0)
    b.wire((396.24, 175.26), (400.05, 175.26))
    b.power("GND", 396.24, 208.28, angle=0)
    b.wire(b.pin("DD1", "7", unit=7), (396.24, 208.28))

    # Rail test points + GND PWR_FLAG
    b.place("TP_P12", 304.80, 236.22, angle=180, ref_offset=(2.54, 1.27), val_offset=(2.54, 3.81))
    b.power("+12V", 304.80, 228.60, angle=0)
    b.wire((304.80, 228.60), b.pin("TP_P12", "1"))

    b.place("TP_N12", 328.93, 232.41, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
    b.power("-12V", 328.93, 240.03, angle=180)
    b.wire(b.pin("TP_N12", "1"), (328.93, 240.03))

    b.place("TP_GND", 353.06, 232.41, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
    b.power("GND", 353.06, 240.03, angle=0, pwr_flag=True, pwr_flag_offset=(5.08, 0.0))
    b.wire(b.pin("TP_GND", "1"), (353.06, 240.03))


def build_hi_hat_schematic(out_dir: Path, base_name: str = "hi_hat") -> Path:
    """Build and verify the single-sheet A3 KiCad 10 schematic for Hi-Hat."""
    parts_meta = load_skidl_parts_metadata()
    if not parts_meta:
        parts_meta = load_netlist_parts_metadata(out_dir / f"{base_name}.net")

    b = SchematicBuilder(
        project_name=base_name,
        parts_meta=parts_meta,
        paper="A3",
        title="Konstruct-8 Hi-Hat",
        rev="v1.0",
        company="Konstruct-8 Rebuild",
        comments={
            1: "Modernized Moritz Klein x Erica Synths EDU DIY Hi-Hat (EDUHHAT2 v2.1)",
            2: "1x TL074H | TI CD40106BM (R11=51k) | R2=B10k | C0G/Film | Manual TRIG | BAT54S",
        },
    )

    _place_zone_1_tune_and_oscillators(b)
    _place_zone_2_bpf_vca_hpf(b)
    _place_zone_3_trigger_accent_led(b)
    _place_zone_4_decay_envelope(b)
    _place_zone_5_power_supply(b)

    sch_path = out_dir / f"{base_name}.kicad_sch"
    b.write(sch_path)
    return sch_path


if __name__ == "__main__":
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))
    from shared.circuits.env import configure_kicad_env

    configure_kicad_env()
    kicad_dir = Path(__file__).resolve().parent / "kicad"
    sch = build_hi_hat_schematic(kicad_dir, "hi_hat")
    verify_schematic(sch, kicad_dir / "hi_hat.net")

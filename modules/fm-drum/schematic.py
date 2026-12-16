"""Deterministic KiCad 10 single-sheet A3 schematic generator for FM Drum."""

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


def _place_zone_1_trigger_accent_led(
    b: SchematicBuilder,
    *,
    acc_norm_label: str | None = None,
) -> None:
    """Zone 1: External/manual TRIG, U2A comparator, BAT54S ACC shunt, and VT14 LED sink."""
    b.section_box(
        "1. TRIGGER, MANUAL TRIG, ACCENT & LED DRIVER",
        17.78,
        17.78,
        154.94,
        144.78,
    )

    # Manual TRIG button: SW3 -> R62 (1k) -> R63 (100k) / C1B (10nF) -> VD21 -> VD22 -> TRIG_DIFF
    b.place(
        "SW3",
        31.75,
        30.48,
        ref_offset=(0.0, -5.08),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.power("+12V", 22.86, 22.86, angle=0)
    b.wire((22.86, 22.86), (22.86, 30.48), b.pin("SW3", "1"))

    b.place(
        "R62",
        45.72,
        30.48,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("SW3", "2"), b.pin("R62", "1"))

    b.place("R63", 54.61, 40.64, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 54.61, 48.26, angle=0)
    b.wire(b.pin("R62", "2"), (54.61, 30.48), b.pin("R63", "1"))
    b.wire(b.pin("R63", "2"), (54.61, 48.26))

    b.place(
        "C1B",
        64.77,
        30.48,
        angle=90,
        ref_offset=(0.0, -4.445),
        val_offset=(0.0, 4.445),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((54.61, 30.48), b.pin("C1B", "1"))

    b.place("VD21", 73.66, 40.64, angle=270, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 73.66, 48.26, angle=0)
    b.wire(b.pin("C1B", "2"), (73.66, 30.48), b.pin("VD21", "1"))
    b.wire(b.pin("VD21", "2"), (73.66, 48.26))

    b.place(
        "VD22",
        82.55,
        30.48,
        angle=180,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((73.66, 30.48), b.pin("VD22", "2"))

    # External TRIG jack XS1 -> R7 / C1 / R10 / VD1 -> U2A (unit=1, +3, -2, out 1)
    b.place(
        "XS1",
        27.94,
        60.96,
        angle=0,
        ref_offset=(-1.27, -7.62),
        val_offset=(-1.27, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    b.power("GND", 38.10, 53.34, angle=180)
    b.wire(b.pin("XS1", "S"), (35.56, 58.42), (35.56, 53.34), (38.10, 53.34))
    b.power("GND", 35.56, 71.12, angle=0)
    b.wire(b.pin("XS1", "TN"), (35.56, 63.50), (35.56, 71.12))

    b.place("R7", 44.45, 71.12, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 44.45, 78.74, angle=0)
    b.wire(b.pin("XS1", "T"), (44.45, 60.96), b.pin("R7", "1"))
    b.wire(b.pin("R7", "2"), (44.45, 78.74))

    b.place(
        "C1",
        53.34,
        60.96,
        angle=90,
        ref_offset=(0.0, -4.445),
        val_offset=(0.0, 4.445),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((44.45, 60.96), b.pin("C1", "1"))

    b.place("R10", 63.50, 71.12, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 63.50, 78.74, angle=0)
    b.wire(b.pin("C1", "2"), (63.50, 60.96), b.pin("R10", "1"))
    b.wire(b.pin("R10", "2"), (63.50, 78.74))

    b.place("VD1", 73.66, 71.12, angle=270, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 73.66, 78.74, angle=0)
    b.wire((63.50, 60.96), (73.66, 60.96), b.pin("VD1", "1"))
    b.wire(b.pin("VD1", "2"), (73.66, 78.74))

    b.place(
        "U2",
        99.06,
        60.96,
        unit=1,
        angle=0,
        ref_offset=(0.0, -7.62),
        val_offset=(0.0, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((73.66, 60.96), (88.90, 60.96), (88.90, 58.42), b.pin("U2", "3", unit=1))
    b.wire(b.pin("VD22", "1"), (88.90, 30.48), (88.90, 58.42))

    # Comparator threshold R8 (+12V) / R9 (GND)
    b.place("R8", 107.95, 76.20, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("+12V", 107.95, 68.58, angle=0)
    b.wire((107.95, 68.58), b.pin("R8", "1"))

    b.place("R9", 107.95, 86.36, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 107.95, 93.98, angle=0)
    b.wire(b.pin("R8", "2"), (107.95, 81.28), b.pin("R9", "1"))
    b.wire(b.pin("R9", "2"), (107.95, 93.98))
    b.wire((107.95, 81.28), (88.90, 81.28), (88.90, 63.50), b.pin("U2", "2", unit=1))

    # TRIG_RAW output, TP_TRIG, R20 -> VT6 -> TRIG_ACC_PULSE (R27, TP_ACC)
    b.wire(b.pin("U2", "1", unit=1), (109.22, 60.96), (114.30, 60.96))
    if getattr(b, "has_part", lambda _r: True)("TP_TRIG"):
        b.place(
            "TP_TRIG",
            109.22,
            53.34,
            angle=0,
            ref_offset=(2.54, -3.81),
            val_offset=(2.54, -1.27),
        )
        b.wire(b.pin("TP_TRIG", "1"), (109.22, 60.96))
    b.wire((114.30, 60.96), (114.30, 44.45), (152.40, 44.45))
    b.label("TRIG_RAW", 152.40, 44.45, justify="right bottom")

    b.place(
        "R20",
        118.11,
        60.96,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((114.30, 60.96), b.pin("R20", "1"))

    b.place(
        "VT6",
        132.08,
        60.96,
        angle=0,
        ref_offset=(-1.27, -6.35),
        val_offset=(-1.27, -3.81),
        ref_justify="right",
        val_justify="right",
    )
    b.power("+12V", 134.62, 50.80, angle=0)
    b.wire(b.pin("R20", "2"), (124.46, 60.96), b.pin("VT6", "1"))
    b.wire(b.pin("VT6", "3"), (134.62, 50.80))

    if getattr(b, "has_part", lambda _r: True)("VD23"):
        b.place(
            "VD23",
            124.46,
            74.93,
            angle=270,
            ref_offset=(-2.54, -1.27),
            val_offset=(-2.54, 1.27),
            ref_justify="right",
            val_justify="right",
        )
        b.power("GND", 124.46, 82.55, angle=0)
        b.wire((124.46, 60.96), b.pin("VD23", "1"))
        b.wire(b.pin("VD23", "2"), (124.46, 82.55))

    b.place(
        "R27",
        134.62,
        74.93,
        angle=0,
        ref_offset=(2.54, -1.27),
        val_offset=(2.54, 1.27),
    )
    b.power("GND", 134.62, 82.55, angle=0)
    b.wire(b.pin("VT6", "2"), (134.62, 66.04), b.pin("R27", "1"))
    b.wire(b.pin("R27", "2"), (134.62, 82.55))

    b.wire((134.62, 66.04), (143.51, 66.04), (152.40, 66.04))
    if getattr(b, "has_part", lambda _r: True)("TP_ACC"):
        b.place(
            "TP_ACC",
            143.51,
            74.93,
            angle=180,
            ref_offset=(0.0, 5.08),
            val_offset=(0.0, 7.62),
            ref_justify="center",
            val_justify="center",
        )
        b.wire(b.pin("TP_ACC", "1"), (143.51, 66.04))
    b.label("TRIG_ACC_PULSE", 152.40, 66.04, justify="right bottom")

    # ACC jack XS2 -> R64 (+12V norm) / R15 -> VD_ACC (BAT54S) -> VT4 -> R22 (3.3k) -> TRIG_LEVEL
    b.place(
        "XS2",
        27.94,
        101.60,
        mirror="x",
        ref_offset=(-1.27, -7.62),
        val_offset=(-1.27, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    if getattr(b, "has_part", lambda _r: True)("R64"):
        b.place(
            "R64",
            44.45,
            90.17,
            angle=90,
            ref_offset=(0.0, -3.81),
            val_offset=(0.0, 3.81),
            ref_justify="center",
            val_justify="center",
        )
        b.power("+12V", 50.80, 82.55, angle=0)
        b.wire(b.pin("XS2", "TN"), (35.56, 99.06), (35.56, 90.17), b.pin("R64", "1"))
        b.wire(b.pin("R64", "2"), (50.80, 90.17), (50.80, 82.55))
    else:
        b.wire(b.pin("XS2", "TN"), (35.56, 99.06), (35.56, 90.17), (44.45, 90.17))
        b.hierarchical_label(
            acc_norm_label or "ACC_NORM_IN",
            44.45,
            90.17,
            shape="input",
            angle=0,
            justify="left",
        )

    b.power("GND", 35.56, 111.76, angle=0)
    b.wire(b.pin("XS2", "S"), (35.56, 104.14), (35.56, 111.76))

    b.place(
        "R15",
        44.45,
        101.60,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("XS2", "T"), b.pin("R15", "1"))

    b.place(
        "VD_ACC",
        62.23,
        101.60,
        angle=90,
        ref_offset=(2.54, -7.62),
        val_offset=(2.54, -5.08),
        ref_justify="left",
        val_justify="left",
    )
    b.power("+12V", 62.23, 90.17, angle=0)
    b.power("GND", 62.23, 113.03, angle=0)
    b.wire(b.pin("VD_ACC", "2"), (62.23, 90.17))
    b.wire(b.pin("VD_ACC", "1"), (62.23, 113.03))
    b.wire(
        b.pin("R15", "2"),
        (50.80, 101.60),
        (50.80, 116.84),
        (67.31, 116.84),
        (67.31, 101.60),
        b.pin("VD_ACC", "3"),
    )

    b.place(
        "VT4",
        82.55,
        101.60,
        mirror="x",
        ref_offset=(-2.54, -5.08),
        val_offset=(-2.54, -2.54),
        ref_justify="right",
        val_justify="right",
    )
    b.wire((67.31, 101.60), b.pin("VT4", "1"))
    b.power("GND", 85.09, 111.76, angle=0)
    b.wire(b.pin("VT4", "3"), (85.09, 111.76))

    if getattr(b, "has_part", lambda _r: True)("VD24"):
        b.place(
            "VD24",
            93.98,
            96.52,
            angle=0,
            ref_offset=(0.0, -3.81),
            val_offset=(0.0, 3.81),
            ref_justify="center",
            val_justify="center",
        )
        b.place(
            "R22",
            106.68,
            96.52,
            angle=90,
            ref_offset=(0.0, -3.81),
            val_offset=(0.0, 3.81),
            ref_justify="center",
            val_justify="center",
        )
        b.wire(b.pin("VT4", "2"), b.pin("VD24", "1"))
        b.wire(b.pin("VD24", "2"), b.pin("R22", "1"))
        b.wire(
            b.pin("R22", "2"),
            (115.57, 96.52),
            (115.57, 60.96),
            (124.46, 60.96),
        )
    else:
        b.place(
            "R22",
            96.52,
            96.52,
            angle=90,
            ref_offset=(0.0, -3.81),
            val_offset=(0.0, 3.81),
            ref_justify="center",
            val_justify="center",
        )
        b.wire(b.pin("VT4", "2"), b.pin("R22", "1"))
        b.wire(
            b.pin("R22", "2"),
            (100.33, 101.60),
            (124.46, 101.60),
            (124.46, 60.96),
        )

    # Pre-buffered 2-BJT high-side LED driver (VT15 -> VD_LED -> C_LED/R_LED_DIS -> VT14)
    b.place(
        "R_LED_CHG",
        25.40,
        132.08,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((19.05, 132.08), b.pin("R_LED_CHG", "1"))
    b.label("TRIG_ACC_PULSE", 19.05, 132.08, justify="left bottom")

    b.place(
        "R_LED_BOT",
        33.02,
        138.43,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 33.02, 143.51, angle=0)
    b.wire(b.pin("R_LED_CHG", "2"), (33.02, 132.08), b.pin("R_LED_BOT", "1"))
    b.wire(b.pin("R_LED_BOT", "2"), (33.02, 143.51))

    b.place(
        "VT15",
        43.18,
        132.08,
        angle=0,
        ref_offset=(3.81, -1.27),
        val_offset=(3.81, 1.27),
    )
    b.wire((33.02, 132.08), b.pin("VT15", "1"))

    b.place("R_LED_BE", 45.72, 138.43, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 45.72, 143.51, angle=0)
    b.wire(b.pin("VT15", "2"), b.pin("R_LED_BE", "1"))
    b.wire(b.pin("R_LED_BE", "2"), (45.72, 143.51))

    b.place(
        "R_LED_BC",
        45.72,
        118.11,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("+12V", 45.72, 111.76, angle=0)
    b.wire((45.72, 111.76), b.pin("R_LED_BC", "1"))
    b.wire(b.pin("R_LED_BC", "2"), b.pin("VT15", "3"))

    b.place(
        "VD_LED",
        59.69,
        125.73,
        angle=0,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((45.72, 125.73), b.pin("VD_LED", "1"))

    b.place("C_LED", 73.66, 118.11, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("+12V", 73.66, 111.76, angle=0)
    b.wire((73.66, 111.76), b.pin("C_LED", "1"))
    b.wire(b.pin("VD_LED", "2"), (73.66, 125.73), b.pin("C_LED", "2"))

    b.place("R_LED_DIS", 86.36, 118.11, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("+12V", 86.36, 111.76, angle=0)
    b.wire((86.36, 111.76), b.pin("R_LED_DIS", "1"))
    b.wire((73.66, 125.73), (86.36, 125.73), b.pin("R_LED_DIS", "2"))

    b.place(
        "VT14",
        99.06,
        125.73,
        mirror="x",
        ref_offset=(3.81, -1.27),
        val_offset=(3.81, 1.27),
    )
    b.wire((86.36, 125.73), b.pin("VT14", "1"))

    b.place("R_LED_E", 101.60, 118.11, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("+12V", 101.60, 111.76, angle=0)
    b.wire((101.60, 111.76), b.pin("R_LED_E", "1"))
    b.wire(b.pin("R_LED_E", "2"), b.pin("VT14", "2"))

    b.place(
        "R_LED_C",
        114.30,
        134.62,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("VT14", "3"), (101.60, 134.62), b.pin("R_LED_C", "1"))

    b.place(
        "D_TRIG",
        129.54,
        134.62,
        angle=180,
        ref_offset=(0.0, -5.08),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.power("GND", 139.70, 140.97, angle=0)
    b.wire(b.pin("R_LED_C", "2"), b.pin("D_TRIG", "2"))
    b.wire(b.pin("D_TRIG", "1"), (139.70, 134.62), (139.70, 140.97))


def _place_zone_2_pitch_and_vcos(b: SchematicBuilder) -> None:
    """Zone 2: TUNE CV floor, Pitch Envelope (C3), and Dual Hard-Synced VCOs (U1A-U1D)."""
    b.section_box(
        "2. TUNE CV FLOOR, PITCH ENVELOPE & DUAL HARD-SYNCED VCOS",
        158.75,
        17.78,
        403.86,
        144.78,
    )

    # TUNE CV jack XS3 -> R65 -> VD_TCV -> R5 -> VD2 -> CV_FLOOR (R16 -12V, VT1, VT5)
    b.place(
        "XS3",
        167.64,
        40.64,
        mirror="x",
        ref_offset=(-1.27, -7.62),
        val_offset=(-1.27, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    b.power("GND", 175.26, 30.48, angle=180)
    b.wire(b.pin("XS3", "TN"), (175.26, 38.10), (175.26, 30.48))
    b.power("GND", 175.26, 50.80, angle=0)
    b.wire(b.pin("XS3", "S"), (175.26, 43.18), (175.26, 50.80))

    b.place(
        "R65",
        182.88,
        40.64,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("XS3", "T"), b.pin("R65", "1"))

    b.place(
        "VD_TCV",
        196.85,
        40.64,
        angle=90,
        ref_offset=(2.54, -7.62),
        val_offset=(2.54, -5.08),
        ref_justify="left",
        val_justify="left",
    )
    b.power("+12V", 196.85, 29.21, angle=0)
    b.power("GND", 196.85, 52.07, angle=0)
    b.wire(b.pin("VD_TCV", "2"), (196.85, 29.21))
    b.wire(b.pin("VD_TCV", "1"), (196.85, 52.07))
    b.wire(
        b.pin("R65", "2"),
        (189.23, 40.64),
        (189.23, 55.88),
        (201.93, 55.88),
        (201.93, 40.64),
        b.pin("VD_TCV", "3"),
    )

    b.place(
        "R5",
        212.09,
        44.45,
        mirror="x",
        ref_offset=(0.0, -8.89),
        val_offset=(0.0, -6.35),
        ref_justify="center",
        val_justify="center",
    )
    b.text("TUNE CV", 212.09, 33.02, size=1.27, bold=True, justify="center")
    b.wire((201.93, 40.64), b.pin("R5", "3"))
    b.power("GND", 212.09, 53.34, angle=0)
    b.wire(b.pin("R5", "1"), (212.09, 53.34))
    r5_mp = b.pin("R5", "MP")
    b.power("GND", r5_mp[0], 53.34, angle=0)
    b.wire(r5_mp, (r5_mp[0], 53.34))

    b.place(
        "VD2",
        222.25,
        44.45,
        angle=180,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("R5", "2"), b.pin("VD2", "2"))

    b.place(
        "R16",
        229.87,
        54.61,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("-12V", 229.87, 63.50, angle=180)
    b.wire(b.pin("VD2", "1"), (229.87, 44.45), b.pin("R16", "1"))
    b.wire(b.pin("R16", "2"), (229.87, 63.50))

    # VT1 (TUNE2_BOT -> R2) and VT5 (TUNE1_BOT -> R1)
    b.place(
        "VT1",
        245.11,
        40.64,
        mirror="x",
        ref_offset=(-2.54, -5.08),
        val_offset=(-2.54, -2.54),
        ref_justify="right",
        val_justify="right",
    )
    b.wire((229.87, 44.45), (234.95, 44.45), (234.95, 40.64), b.pin("VT1", "1"))
    b.power("GND", 247.65, 49.53, angle=0)
    b.wire(b.pin("VT1", "3"), (247.65, 49.53))

    b.place(
        "R2",
        259.08,
        36.83,
        mirror="x",
        ref_offset=(5.08, -3.81),
        val_offset=(5.08, -1.27),
        ref_justify="left",
        val_justify="left",
    )
    b.text("TUNE 2", 264.16, 30.48, size=1.27, bold=True, justify="left")
    b.power("+12V", 259.08, 27.94, angle=0)
    b.wire(b.pin("R2", "3"), (259.08, 27.94))
    b.wire(b.pin("VT1", "2"), (247.65, 35.56), (255.27, 35.56), (255.27, 40.64), b.pin("R2", "1"))
    r2_mp = b.pin("R2", "MP")
    b.power("GND", r2_mp[0], round(r2_mp[1] + 7.62, 4), angle=0)
    b.wire(r2_mp, (r2_mp[0], round(r2_mp[1] + 7.62, 4)))

    b.place(
        "VT5",
        220.98,
        74.93,
        mirror="x",
        ref_offset=(-2.54, -5.08),
        val_offset=(-2.54, -2.54),
        ref_justify="right",
        val_justify="right",
    )
    b.wire((234.95, 44.45), (234.95, 67.31), (213.36, 67.31), (213.36, 74.93), b.pin("VT5", "1"))
    b.power("GND", 223.52, 83.82, angle=0)
    b.wire(b.pin("VT5", "3"), (223.52, 83.82))

    b.place("R23", 236.22, 62.23, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("+12V", 236.22, 54.61, angle=0)
    b.wire(b.pin("R23", "1"), (236.22, 54.61))

    b.place(
        "R1",
        236.22,
        74.93,
        mirror="x",
        ref_offset=(5.08, -5.08),
        val_offset=(5.08, -2.54),
        ref_justify="left",
        val_justify="left",
    )
    b.text("TUNE 1", 241.30, 67.31, size=1.27, bold=True, justify="left")
    b.wire(b.pin("R23", "2"), b.pin("R1", "3"))
    b.wire(b.pin("VT5", "2"), (223.52, 69.85), (232.41, 69.85), (232.41, 78.74), b.pin("R1", "1"))
    r1_mp = b.pin("R1", "MP")
    b.power("GND", r1_mp[0], round(r1_mp[1] + 3.81, 4), angle=0)
    b.wire(r1_mp, (r1_mp[0], round(r1_mp[1] + 3.81, 4)))

    b.place(
        "R28",
        248.92,
        74.93,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("R1", "2"), b.pin("R28", "1"))

    # Pitch Envelope: TRIG_RAW -> R19 -> VD3 -> C3 / TP1 -> R4 -> R25; VD5 -> R3 -> R30
    b.wire((161.29, 107.95), (167.64, 107.95))
    b.label("TRIG_RAW", 161.29, 107.95, justify="left bottom")

    b.place(
        "R19",
        171.45,
        107.95,
        angle=270,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.place(
        "VD3",
        182.88,
        107.95,
        angle=180,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("R19", "1"), b.pin("VD3", "2"))

    b.place(
        "C3",
        191.77,
        116.84,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 191.77, 124.46, angle=0)
    b.wire(b.pin("VD3", "1"), (191.77, 107.95), b.pin("C3", "1"))
    b.wire(b.pin("C3", "2"), (191.77, 124.46))

    if getattr(b, "has_part", lambda _r: True)("TP1"):
        b.place("TP1", 191.77, 97.79, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
        b.wire((191.77, 107.95), b.pin("TP1", "1"))

    b.place(
        "R4",
        201.93,
        119.38,
        angle=0,
        ref_offset=(5.08, -3.81),
        val_offset=(5.08, -1.27),
        ref_justify="left",
        val_justify="left",
    )
    b.text("TUNE DECAY", 207.01, 120.65, size=1.27, bold=True, justify="left")
    b.wire((191.77, 107.95), (201.93, 107.95), b.pin("R4", "1"))
    b.wire(b.pin("R4", "2"), (205.74, 123.19), b.pin("R4", "3"))
    r4_mp = b.pin("R4", "MP")
    b.power("GND", r4_mp[0], round(r4_mp[1] + 7.62, 4), angle=0)
    b.wire(r4_mp, (r4_mp[0], round(r4_mp[1] + 7.62, 4)))

    b.place("R25", 201.93, 132.08, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 201.93, 139.70, angle=0)
    b.wire(b.pin("R4", "3"), b.pin("R25", "1"))
    b.wire(b.pin("R25", "2"), (201.93, 139.70))

    b.place(
        "VD5",
        214.63,
        107.95,
        angle=180,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((201.93, 107.95), b.pin("VD5", "2"))

    b.place(
        "R3",
        228.60,
        111.76,
        angle=0,
        ref_offset=(6.35, -5.08),
        val_offset=(6.35, -2.54),
        ref_justify="left",
        val_justify="left",
    )
    b.text("TUNE DEPTH", 234.95, 104.14, size=1.27, bold=True, justify="left")
    b.wire(b.pin("VD5", "1"), b.pin("R3", "1"), (232.41, 107.95), b.pin("R3", "2"))
    r3_mp = b.pin("R3", "MP")
    b.power("GND", r3_mp[0], round(r3_mp[1] + 7.62, 4), angle=0)
    b.wire(r3_mp, (r3_mp[0], round(r3_mp[1] + 7.62, 4)))

    b.place(
        "R30",
        242.57,
        115.57,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("R3", "3"), b.pin("R30", "1"))

    # SW1 (FM ON/OFF) & R29 -> VCO1_PITCH_SUM bus (X=252.73) -> VD6 -> VCO1_PITCH_POS
    b.place(
        "SW1",
        233.68,
        93.98,
        angle=180,
        ref_offset=(0.0, -5.08),
        val_offset=(0.0, 5.08),
        ref_justify="center",
        val_justify="center",
    )
    b.power("GND", 228.60, 88.90, angle=180)
    b.wire(b.pin("SW1", "3"), (228.60, 88.90))
    b.wire(b.pin("SW1", "1"), (218.44, 96.52))
    b.label("VCO2_TRI", 218.44, 96.52, justify="left bottom")

    b.place(
        "R29",
        243.84,
        93.98,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("SW1", "2"), b.pin("R29", "1"))

    # Sum R28, R29, R30 at X=252.73 -> VD6 -> VCO1_PITCH_POS (X=273.05)
    b.wire(b.pin("R28", "2"), (252.73, 115.57))
    b.wire(b.pin("R29", "2"), (252.73, 93.98))
    b.wire(b.pin("R30", "2"), (252.73, 115.57))

    b.place(
        "VD6",
        261.62,
        97.79,
        angle=180,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((252.73, 97.79), b.pin("VD6", "2"))

    # VCO2 Modulator (top-right): R12/R13/R18 -> U1C + VT2/R14 + C2 + VT3/R11/R21 -> U1B
    b.place(
        "R12",
        280.67,
        36.83,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("R2", "2"), b.pin("R12", "1"))

    b.place(
        "R13",
        280.67,
        46.99,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((273.05, 36.83), (273.05, 46.99), b.pin("R13", "1"))

    b.place(
        "R18",
        290.83,
        55.88,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 290.83, 63.50, angle=0)
    b.wire(b.pin("R13", "2"), (290.83, 46.99), b.pin("R18", "1"))
    b.wire(b.pin("R18", "2"), (290.83, 63.50))

    b.place(
        "U1",
        317.50,
        36.83,
        unit=3,
        mirror="x",
        ref_offset=(0.0, 5.08),
        val_offset=(0.0, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("R12", "2"), (295.91, 36.83), (295.91, 34.29), b.pin("U1", "9", unit=3))
    b.wire((290.83, 46.99), (303.53, 46.99), (303.53, 39.37), b.pin("U1", "10", unit=3))

    b.place(
        "C2",
        317.50,
        24.13,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((295.91, 34.29), (295.91, 24.13), b.pin("C2", "1"))
    b.wire(b.pin("U1", "8", unit=3), (332.74, 36.83), (332.74, 24.13), b.pin("C2", "2"))

    # VCO2 hard-sync VT3 (angle=90: C top-left, E top-right, B bottom) + R11 + R21
    b.place(
        "VT3",
        313.69,
        54.61,
        angle=90,
        ref_offset=(0.0, -7.62),
        val_offset=(0.0, -5.08),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((295.91, 36.83), (295.91, 52.07), b.pin("VT3", "3"))

    b.place(
        "R21",
        326.39,
        52.07,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("VT3", "2"), b.pin("R21", "1"))
    b.wire(b.pin("R21", "2"), (332.74, 52.07), (332.74, 36.83))

    b.place(
        "R11",
        309.88,
        62.23,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("R11", "2"), (313.69, 62.23), b.pin("VT3", "1"))
    b.wire(b.pin("R11", "1"), (298.45, 62.23))
    b.label("TRIG_RAW", 298.45, 62.23, justify="left bottom")

    # VCO2 direction switch R14 / VT2 / R17
    b.place("R14", 295.91, 66.04, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.wire((295.91, 52.07), b.pin("R14", "1"))

    b.place(
        "VT2",
        314.96,
        71.12,
        angle=0,
        ref_offset=(3.81, 2.54),
        val_offset=(3.81, 5.08),
        ref_justify="left",
        val_justify="left",
    )
    b.wire(b.pin("R14", "2"), (295.91, 66.04), b.pin("VT2", "3"))
    b.power("GND", 317.50, 78.74, angle=0)
    b.wire(b.pin("VT2", "2"), (317.50, 78.74))

    b.place(
        "R17",
        331.47,
        71.12,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("VT2", "1"), (327.66, 71.12), b.pin("R17", "1"))

    # TP2 on VCO2_TRI -> U1B Schmitt (unit=2) -> TP3 -> VCO2_SQR
    b.wire((332.74, 36.83), (336.55, 36.83), (336.55, 30.48), (344.17, 30.48))
    if getattr(b, "has_part", lambda _r: True)("TP2"):
        b.place("TP2", 336.55, 25.40, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
        b.wire((336.55, 30.48), (336.55, 25.40))
    b.label("VCO2_TRI", 344.17, 30.48, justify="right bottom")

    b.place(
        "U1",
        359.41,
        36.83,
        unit=2,
        mirror="x",
        ref_offset=(0.0, -7.62),
        val_offset=(0.0, -5.08),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((336.55, 36.83), (347.98, 36.83), (347.98, 34.29), b.pin("U1", "6", unit=2))

    b.place(
        "R24",
        347.98,
        55.88,
        angle=180,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 347.98, 63.50, angle=0)
    b.wire(b.pin("U1", "5", unit=2), (347.98, 39.37), (347.98, 46.99), b.pin("R24", "2"))
    b.wire(b.pin("R24", "1"), (347.98, 63.50))

    b.place(
        "R26",
        359.41,
        46.99,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((347.98, 46.99), b.pin("R26", "1"))
    b.wire(b.pin("U1", "7", unit=2), (373.38, 36.83), (373.38, 46.99), b.pin("R26", "2"))
    b.wire((373.38, 46.99), (373.38, 71.12), b.pin("R17", "2"))

    b.wire((373.38, 36.83), (381.00, 36.83), (398.78, 36.83))
    if getattr(b, "has_part", lambda _r: True)("TP3"):
        b.place("TP3", 381.00, 27.94, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
        b.wire((381.00, 36.83), b.pin("TP3", "1"))
    b.label("VCO2_SQR", 398.78, 36.83, justify="right bottom")

    # VCO1 Carrier (bottom-right): R32/R33/R39 -> U1D + VT7/R36 + C8 + VT8/R31/R40 -> U1A
    b.place(
        "R32",
        280.67,
        97.79,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("VD6", "1"), (273.05, 97.79), b.pin("R32", "1"))

    b.place(
        "R33",
        280.67,
        110.49,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((273.05, 97.79), (273.05, 110.49), b.pin("R33", "1"))

    b.place(
        "R39",
        290.83,
        119.38,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 290.83, 127.00, angle=0)
    b.wire(b.pin("R33", "2"), (290.83, 110.49), b.pin("R39", "1"))
    b.wire(b.pin("R39", "2"), (290.83, 127.00))

    b.place(
        "U1",
        317.50,
        100.33,
        unit=4,
        mirror="x",
        ref_offset=(0.0, 5.08),
        val_offset=(0.0, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("R32", "2"), (295.91, 97.79), b.pin("U1", "13", unit=4))
    b.wire((290.83, 110.49), (303.53, 110.49), (303.53, 102.87), b.pin("U1", "12", unit=4))

    b.place(
        "C8",
        317.50,
        88.90,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((295.91, 97.79), (295.91, 88.90), b.pin("C8", "1"))
    b.wire(b.pin("U1", "14", unit=4), (332.74, 100.33), (332.74, 88.90), b.pin("C8", "2"))

    # VCO1 hard-sync VT8 + R31 + R40
    b.place(
        "VT8",
        313.69,
        118.11,
        angle=90,
        ref_offset=(0.0, -7.62),
        val_offset=(0.0, -5.08),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((295.91, 97.79), (295.91, 115.57), b.pin("VT8", "3"))

    b.place(
        "R40",
        326.39,
        115.57,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("VT8", "2"), b.pin("R40", "1"))
    b.wire(b.pin("R40", "2"), (332.74, 115.57), (332.74, 100.33))

    b.place(
        "R31",
        309.88,
        125.73,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("R31", "2"), (313.69, 125.73), b.pin("VT8", "1"))
    b.wire(b.pin("R31", "1"), (298.45, 125.73))
    b.label("TRIG_RAW", 298.45, 125.73, justify="left bottom")

    # VCO1 direction switch R36 / VT7 / R37
    b.place(
        "R36",
        295.91,
        129.54,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.wire((295.91, 115.57), b.pin("R36", "1"))

    b.place(
        "VT7",
        314.96,
        134.62,
        angle=0,
        ref_offset=(3.81, 2.54),
        val_offset=(3.81, 5.08),
        ref_justify="left",
        val_justify="left",
    )
    b.wire(
        b.pin("R36", "2"), (295.91, 134.62), (295.91, 129.54), (317.50, 129.54), b.pin("VT7", "3")
    )
    b.power("GND", 317.50, 142.24, angle=0)
    b.wire(b.pin("VT7", "2"), (317.50, 142.24))

    b.place(
        "R37",
        331.47,
        134.62,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("VT7", "1"), (327.66, 134.62), b.pin("R37", "1"))

    # TP4 on VCO1_TRI -> U1A Schmitt (unit=1) -> TP8 -> VCO1_SQR
    b.wire((332.74, 100.33), (336.55, 100.33), (336.55, 93.98), (344.17, 93.98))
    if getattr(b, "has_part", lambda _r: True)("TP4"):
        b.place("TP4", 336.55, 88.90, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
        b.wire((336.55, 93.98), (336.55, 88.90))
    b.label("VCO1_TRI", 344.17, 93.98, justify="right bottom")

    b.place(
        "U1",
        359.41,
        100.33,
        unit=1,
        mirror="x",
        ref_offset=(0.0, -7.62),
        val_offset=(0.0, -5.08),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((336.55, 100.33), (347.98, 100.33), (347.98, 97.79), b.pin("U1", "2", unit=1))

    b.place(
        "R42",
        347.98,
        119.38,
        angle=180,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 347.98, 127.00, angle=0)
    b.wire(b.pin("U1", "3", unit=1), (347.98, 102.87), (347.98, 110.49), b.pin("R42", "2"))
    b.wire(b.pin("R42", "1"), (347.98, 127.00))

    b.place(
        "R43",
        359.41,
        110.49,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((347.98, 110.49), b.pin("R43", "1"))
    b.wire(b.pin("U1", "1", unit=1), (373.38, 100.33), (373.38, 110.49), b.pin("R43", "2"))
    b.wire((373.38, 110.49), (373.38, 134.62), b.pin("R37", "2"))

    b.wire((373.38, 100.33), (381.00, 100.33), (398.78, 100.33))
    if getattr(b, "has_part", lambda _r: True)("TP8"):
        b.place("TP8", 381.00, 91.44, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
        b.wire((381.00, 100.33), b.pin("TP8", "1"))
    b.label("VCO1_SQR", 398.78, 100.33, justify="right bottom")


def _place_zone_3_shaper_rm_hpf(b: SchematicBuilder) -> None:
    """Zone 3: Dynamic sine shaper + click, XOR diode ring modulator, and Sallen-Key HPF."""
    b.section_box(
        "3. SINE SHAPER, CLICK, XOR RING MOD & SALLEN-KEY HPF",
        17.78,
        148.59,
        154.94,
        281.94,
    )

    # Top: VCO1_TRI -> R44 / (R45 -> VT10 <- R47 <- C17 <- VD13) -> SINE_OUT (VD14/VD15, click)
    b.wire((20.32, 162.56), (30.48, 162.56))
    b.label("VCO1_TRI", 20.32, 162.56, justify="left bottom")

    b.place(
        "R44",
        39.37,
        162.56,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((30.48, 162.56), b.pin("R44", "1"))

    b.place(
        "R45",
        39.37,
        176.53,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((30.48, 162.56), (30.48, 176.53), b.pin("R45", "1"))

    b.place(
        "VT10",
        55.88,
        179.07,
        angle=90,
        ref_offset=(-5.08, -2.54),
        val_offset=(-5.08, 0.0),
        ref_justify="right",
        val_justify="right",
    )
    b.wire(b.pin("R45", "2"), b.pin("VT10", "3"))
    b.wire(b.pin("R44", "2"), (60.96, 162.56), (110.49, 162.56))
    b.wire(b.pin("VT10", "2"), (60.96, 176.53), (60.96, 162.56))

    b.place(
        "R47",
        55.88,
        191.77,
        angle=0,
        ref_offset=(2.54, -1.27),
        val_offset=(2.54, 1.27),
    )
    b.wire(b.pin("VT10", "1"), b.pin("R47", "1"))

    b.place(
        "C17",
        45.72,
        195.58,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 45.72, 203.20, angle=0)
    b.wire(b.pin("R47", "2"), (55.88, 196.85), (45.72, 196.85), (45.72, 191.77), b.pin("C17", "1"))
    b.wire(b.pin("C17", "2"), (45.72, 203.20))

    b.place(
        "VD13",
        34.29,
        191.77,
        angle=180,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("VD13", "1"), (45.72, 191.77))
    b.wire(b.pin("VD13", "2"), (20.32, 191.77))
    b.label("TRIG_ACC_PULSE", 20.32, 191.77, justify="left bottom")

    # Anti-parallel clippers VD14, VD15 on SINE_OUT -> GND
    b.place(
        "VD14",
        77.47,
        173.99,
        angle=90,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 77.47, 181.61, angle=0)
    b.wire((77.47, 162.56), b.pin("VD14", "2"))
    b.wire(b.pin("VD14", "1"), (77.47, 181.61))

    b.place("VD15", 91.44, 173.99, angle=270, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 91.44, 181.61, angle=0)
    b.wire((91.44, 162.56), b.pin("VD15", "1"))
    b.wire(b.pin("VD15", "2"), (91.44, 181.61))

    # Attack click: TRIG_RAW -> VD16 -> R52 -> SINE_OUT (placed cleanly below VD14/VD15)
    b.wire((104.14, 184.15), (104.14, 162.56), (120.65, 162.56))
    b.place(
        "R52",
        93.98,
        201.93,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("R52", "2"), (104.14, 201.93), (104.14, 184.15))

    b.place(
        "VD16",
        81.28,
        201.93,
        angle=180,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("VD16", "1"), b.pin("R52", "1"))
    b.wire(b.pin("VD16", "2"), (68.58, 201.93))
    b.label("TRIG_RAW", 68.58, 201.93, justify="left bottom")

    if getattr(b, "has_part", lambda _r: True)("TP5"):
        b.place("TP5", 110.49, 154.94, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
        b.wire((110.49, 162.56), b.pin("TP5", "1"))
    b.label("SINE_OUT", 120.65, 162.56, justify="right bottom")

    # Bottom: XOR Diode Ring Modulator (VD8, VD10-VD12, R38, VT9, R41, TP9) -> Sallen-Key HPF
    b.wire((19.05, 224.79), (29.21, 224.79))
    b.label("VCO2_SQR", 19.05, 224.79, justify="left bottom")
    b.wire((19.05, 245.11), (29.21, 245.11))
    b.label("VCO1_SQR", 19.05, 245.11, justify="left bottom")

    b.place(
        "VD8",
        38.10,
        217.17,
        angle=180,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.place(
        "VD10",
        38.10,
        228.60,
        angle=180,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.place(
        "VD11",
        38.10,
        241.30,
        angle=0,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.place(
        "VD12",
        38.10,
        252.73,
        angle=0,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )

    b.wire((29.21, 224.79), (29.21, 217.17), b.pin("VD8", "2"))
    b.wire((29.21, 224.79), (29.21, 241.30), b.pin("VD11", "1"))
    b.wire((31.75, 245.11), (29.21, 245.11))
    b.wire((31.75, 245.11), (31.75, 228.60), b.pin("VD10", "2"))
    b.wire((31.75, 245.11), (31.75, 252.73), b.pin("VD12", "1"))

    # RM_TOP joins VD8.1, VD10.1 at X=45.72; RM_BOT joins VD11.2, VD12.2 at X=45.72
    b.wire(b.pin("VD8", "1"), (45.72, 217.17), (45.72, 228.60), b.pin("VD10", "1"))
    b.wire(b.pin("VD11", "2"), (45.72, 241.30), (45.72, 252.73), b.pin("VD12", "2"))

    b.place(
        "R38",
        52.07,
        245.11,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((45.72, 245.11), b.pin("R38", "1"))

    b.place(
        "VT9",
        63.50,
        245.11,
        mirror="x",
        ref_offset=(-2.54, -6.35),
        val_offset=(-2.54, -3.81),
        ref_justify="right",
        val_justify="right",
    )
    b.wire(b.pin("R38", "2"), b.pin("VT9", "1"))
    b.wire((45.72, 222.25), (66.04, 222.25), b.pin("VT9", "2"))

    b.place(
        "R41",
        66.04,
        260.35,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("-12V", 66.04, 269.24, angle=180)
    b.wire(b.pin("VT9", "3"), (66.04, 252.73), b.pin("R41", "1"))
    b.wire(b.pin("R41", "2"), (66.04, 269.24))

    b.wire((66.04, 252.73), (71.12, 252.73))
    if getattr(b, "has_part", lambda _r: True)("TP9"):
        b.place("TP9", 71.12, 242.57, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
        b.wire((71.12, 252.73), b.pin("TP9", "1"))

    # Sallen-Key HPF: C11 -> C16 -> VT11 (R46, R48, R49) -> C18 -> TP6 -> R50 -> PULSE_OUT
    b.place(
        "C11",
        78.74,
        252.73,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((71.12, 252.73), b.pin("C11", "1"))

    b.place(
        "C16",
        92.71,
        252.73,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("C11", "2"), (85.09, 252.73), b.pin("C16", "1"))

    b.place(
        "R48",
        99.06,
        264.16,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 99.06, 271.78, angle=0)
    b.wire(b.pin("C16", "2"), (99.06, 252.73), b.pin("R48", "1"))
    b.wire(b.pin("R48", "2"), (99.06, 271.78))

    b.place(
        "VT11",
        109.22,
        252.73,
        angle=0,
        ref_offset=(-2.54, -6.35),
        val_offset=(-2.54, -3.81),
        ref_justify="right",
        val_justify="right",
    )
    b.power("+12V", 111.76, 241.30, angle=0)
    b.wire((99.06, 252.73), b.pin("VT11", "1"))
    b.wire(b.pin("VT11", "3"), (111.76, 241.30))

    b.place("R49", 111.76, 265.43, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("-12V", 111.76, 274.32, angle=180)
    b.wire(b.pin("VT11", "2"), (111.76, 257.81), b.pin("R49", "1"))
    b.wire(b.pin("R49", "2"), (111.76, 274.32))

    b.place(
        "R46",
        101.60,
        233.68,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((85.09, 252.73), (85.09, 233.68), b.pin("R46", "1"))
    b.wire(b.pin("R46", "2"), (116.84, 233.68), (116.84, 257.81), (111.76, 257.81))

    b.place(
        "C18",
        123.19,
        257.81,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((116.84, 257.81), b.pin("C18", "1"))

    b.wire(b.pin("C18", "2"), (129.54, 257.81))
    if getattr(b, "has_part", lambda _r: True)("TP6"):
        b.place("TP6", 129.54, 247.65, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
        b.wire((129.54, 257.81), b.pin("TP6", "1"))

    b.place(
        "R50",
        137.16,
        257.81,
        angle=270,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((129.54, 257.81), b.pin("R50", "2"))
    b.wire(b.pin("R50", "1"), (152.40, 257.81))
    b.label("PULSE_OUT", 152.40, 257.81, justify="right bottom")


def _place_zone_4_decay_vca_output(
    b: SchematicBuilder,
    *,
    audio_out_label: str | None = None,
) -> None:
    """Zone 4: Decay envelope, U2B/U2C bipolar +-DECAY_ENV_BUF null (R61), VT12 VCA, U2D, XS5."""
    b.section_box(
        "4. DECAY ENV, BIPOLAR NULL, VCA & OUT",
        158.75,
        148.59,
        288.29,
        281.94,
    )

    # Top-left: TRIG_ACC_PULSE -> VD17 -> DECAY_ENV (C19, R6, R55, R57, VT13 <- R59/VD_DCV <- XS4)
    b.wire((160.02, 165.10), (173.99, 165.10))
    b.label("TRIG_ACC_PULSE", 160.02, 165.10, justify="left bottom")

    b.place(
        "VD17",
        177.80,
        165.10,
        angle=180,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )

    b.place(
        "C19",
        185.42,
        173.99,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 185.42, 181.61, angle=0)
    b.wire(b.pin("VD17", "1"), (185.42, 165.10), b.pin("C19", "1"))
    b.wire(b.pin("C19", "2"), (185.42, 181.61))

    b.place(
        "R6",
        196.85,
        179.07,
        angle=0,
        ref_offset=(5.08, -5.08),
        val_offset=(5.08, -2.54),
        ref_justify="left",
        val_justify="left",
    )
    b.text("DECAY", 201.93, 171.45, size=1.27, bold=True, justify="left")
    b.wire((185.42, 165.10), (196.85, 165.10), b.pin("R6", "1"))
    b.wire(b.pin("R6", "2"), (200.66, 182.88), b.pin("R6", "3"))
    r6_mp = b.pin("R6", "MP")
    b.power("GND", r6_mp[0], round(r6_mp[1] + 3.81, 4), angle=0)
    b.wire(r6_mp, (r6_mp[0], round(r6_mp[1] + 3.81, 4)))

    b.place(
        "R55",
        196.85,
        193.04,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 196.85, 200.66, angle=0)
    b.wire(b.pin("R6", "3"), (196.85, 186.69), b.pin("R55", "1"))
    b.wire(b.pin("R55", "2"), (196.85, 200.66))

    if getattr(b, "has_part", lambda _r: True)("VD25"):
        b.place(
            "R57",
            203.20,
            186.69,
            angle=90,
            ref_offset=(0.0, -3.81),
            val_offset=(0.0, 3.81),
            ref_justify="center",
            val_justify="center",
        )
        b.wire((196.85, 186.69), b.pin("R57", "1"))
        b.place(
            "VD25",
            213.36,
            186.69,
            angle=180,
            ref_offset=(0.0, -3.81),
            val_offset=(0.0, 3.81),
            ref_justify="center",
            val_justify="center",
        )
        b.wire(b.pin("R57", "2"), b.pin("VD25", "2"))
        b.place(
            "VT13",
            222.25,
            196.85,
            angle=180,
            ref_offset=(2.54, -5.08),
            val_offset=(2.54, -2.54),
            ref_justify="left",
            val_justify="left",
        )
        b.wire(b.pin("VD25", "1"), (219.71, 186.69), b.pin("VT13", "2"))
        b.power("GND", 219.71, 204.47, angle=0)
        b.wire(b.pin("VT13", "3"), (219.71, 204.47))
    else:
        b.place(
            "R57",
            207.01,
            186.69,
            angle=90,
            ref_offset=(0.0, -3.81),
            val_offset=(0.0, 3.81),
            ref_justify="center",
            val_justify="center",
        )
        b.wire((196.85, 186.69), b.pin("R57", "1"))

        b.place(
            "VT13",
            215.90,
            196.85,
            angle=180,
            ref_offset=(2.54, -5.08),
            val_offset=(2.54, -2.54),
            ref_justify="left",
            val_justify="left",
        )
        b.wire(b.pin("R57", "2"), (213.36, 186.69), b.pin("VT13", "2"))
        b.power("GND", 213.36, 204.47, angle=0)
        b.wire(b.pin("VT13", "3"), (213.36, 204.47))

    # DECAY CV jack XS4 -> R59 -> VD_DCV -> VT13.1
    b.place(
        "XS4",
        167.64,
        218.44,
        angle=0,
        ref_offset=(-1.27, -7.62),
        val_offset=(-1.27, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    b.power("GND", 177.80, 210.82, angle=180)
    b.wire(b.pin("XS4", "S"), (175.26, 215.90), (175.26, 210.82), (177.80, 210.82))
    b.power("GND", 175.26, 228.60, angle=0)
    b.wire(b.pin("XS4", "TN"), (175.26, 220.98), (175.26, 228.60))

    b.place(
        "R59",
        184.15,
        218.44,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("XS4", "T"), b.pin("R59", "1"))

    b.place(
        "VD_DCV",
        204.47,
        220.98,
        angle=90,
        ref_offset=(-2.54, -7.62),
        val_offset=(-2.54, -5.08),
        ref_justify="right",
        val_justify="right",
    )
    b.power("+12V", 204.47, 209.55, angle=0)
    b.power("GND", 204.47, 232.41, angle=0)
    b.wire(b.pin("VD_DCV", "2"), (204.47, 209.55))
    b.wire(b.pin("VD_DCV", "1"), (204.47, 232.41))
    b.wire(
        b.pin("R59", "2"),
        (190.50, 218.44),
        (190.50, 236.22),
        (209.55, 236.22),
        (209.55, 220.98),
        b.pin("VD_DCV", "3"),
    )
    b.wire((209.55, 220.98), (229.87, 220.98), (229.87, 196.85), b.pin("VT13", "1"))

    # Bipolar +-DECAY_ENV_BUF null: U2B -> TP7 -> R66 -> U2C (R67) -> R61 -> R56 -> VCA_SUM
    b.place(
        "U2",
        227.33,
        167.64,
        unit=2,
        angle=0,
        ref_offset=(0.0, -7.62),
        val_offset=(0.0, -5.08),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((196.85, 165.10), b.pin("U2", "5", unit=2))
    b.wire(
        b.pin("U2", "7", unit=2),
        (237.49, 167.64),
        (237.49, 177.80),
        (219.71, 177.80),
        b.pin("U2", "6", unit=2),
    )

    b.wire((237.49, 167.64), (242.57, 167.64))
    if getattr(b, "has_part", lambda _r: True)("TP7"):
        b.place("TP7", 242.57, 158.75, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
        b.wire((242.57, 167.64), b.pin("TP7", "1"))

    b.place(
        "R66",
        251.46,
        167.64,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((242.57, 167.64), b.pin("R66", "1"))

    b.place(
        "U2",
        271.78,
        170.18,
        unit=3,
        mirror="x",
        ref_offset=(0.0, 6.35),
        val_offset=(0.0, 8.89),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("R66", "2"), (259.08, 167.64), b.pin("U2", "9", unit=3))
    b.power("GND", 261.62, 177.80, angle=0)
    b.wire(b.pin("U2", "10", unit=3), (261.62, 172.72), (261.62, 177.80))

    b.place(
        "R67",
        271.78,
        157.48,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((259.08, 167.64), (259.08, 157.48), b.pin("R67", "1"))
    b.wire(b.pin("U2", "8", unit=3), (284.48, 170.18), (284.48, 157.48), b.pin("R67", "2"))

    b.place(
        "R61",
        261.62,
        195.58,
        angle=0,
        ref_offset=(-2.54, -2.54),
        val_offset=(-2.54, 0.0),
        ref_justify="right",
        val_justify="right",
    )
    b.text("VCA NULL", 259.08, 198.12, size=1.27, bold=True, justify="right")
    b.wire((242.57, 167.64), (242.57, 187.96), (261.62, 187.96), b.pin("R61", "1"))
    b.wire((284.48, 170.18), (284.48, 203.20), (261.62, 203.20), b.pin("R61", "3"))

    b.place(
        "R56",
        269.24,
        209.55,
        angle=180,
        ref_offset=(2.54, -1.27),
        val_offset=(2.54, 1.27),
    )
    b.wire(b.pin("R61", "2"), (269.24, 195.58), b.pin("R56", "2"))

    # Bottom: SHAPE SW2 -> R51/R53 -> VT12 (BC848B) <- R54 -> U2D (R58) -> TP_VCA -> R60 -> XS5
    b.wire((160.02, 246.38), (173.99, 246.38))
    b.label("PULSE_OUT", 160.02, 246.38, justify="left bottom")
    b.wire((160.02, 259.08), (173.99, 259.08))
    b.label("SINE_OUT", 160.02, 259.08, justify="left bottom")

    b.place(
        "SW2",
        179.07,
        248.92,
        angle=180,
        ref_offset=(0.0, -5.08),
        val_offset=(0.0, 5.08),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((173.99, 246.38), b.pin("SW2", "3"))
    b.wire((173.99, 259.08), (173.99, 251.46), b.pin("SW2", "1"))

    b.place(
        "R51",
        191.77,
        248.92,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("SW2", "2"), b.pin("R51", "1"))

    b.place(
        "R53",
        200.66,
        260.35,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 200.66, 269.24, angle=0)
    b.wire(b.pin("R51", "2"), (200.66, 248.92), b.pin("R53", "1"))
    b.wire(b.pin("R53", "2"), (200.66, 269.24))

    b.place(
        "VT12",
        214.63,
        251.46,
        angle=90,
        ref_offset=(0.0, -7.62),
        val_offset=(0.0, -5.08),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((200.66, 248.92), b.pin("VT12", "3"))

    b.place(
        "R54",
        214.63,
        265.43,
        angle=0,
        ref_offset=(2.54, -1.27),
        val_offset=(2.54, 1.27),
    )
    b.wire(b.pin("VT12", "1"), b.pin("R54", "1"))
    b.wire(b.pin("R54", "2"), (214.63, 274.32))
    b.label("DECAY_ENV", 214.63, 274.32, justify="left bottom")

    b.wire((191.77, 165.10), (191.77, 157.48))
    b.label("DECAY_ENV", 191.77, 157.48, justify="left bottom")

    b.place(
        "U2",
        243.84,
        251.46,
        unit=4,
        mirror="x",
        ref_offset=(0.0, 6.35),
        val_offset=(0.0, 8.89),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("VT12", "2"), (228.60, 248.92), b.pin("U2", "13", unit=4))
    b.wire(b.pin("R56", "1"), (269.24, 222.25), (228.60, 222.25), (228.60, 248.92))
    b.power("GND", 233.68, 259.08, angle=0)
    b.wire(b.pin("U2", "12", unit=4), (233.68, 254.00), (233.68, 259.08))

    b.place(
        "R58",
        243.84,
        236.22,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((228.60, 248.92), (228.60, 236.22), b.pin("R58", "1"))
    b.wire(b.pin("U2", "14", unit=4), (256.54, 251.46), (256.54, 236.22), b.pin("R58", "2"))

    b.wire((256.54, 251.46), (259.08, 251.46))
    if getattr(b, "has_part", lambda _r: True)("TP_VCA"):
        b.place(
            "TP_VCA",
            259.08,
            241.30,
            angle=0,
            ref_offset=(2.54, -3.81),
            val_offset=(2.54, -1.27),
        )
        b.wire((259.08, 251.46), b.pin("TP_VCA", "1"))
    if audio_out_label is not None:
        b.wire((259.08, 251.46), (259.08, 269.24), (266.70, 269.24))
        b.hierarchical_label(
            audio_out_label, 266.70, 269.24, shape="output", angle=0, justify="left"
        )

    b.place(
        "R60",
        266.70,
        251.46,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((259.08, 251.46), b.pin("R60", "1"))

    b.place(
        "XS5",
        281.94,
        251.46,
        angle=180,
        ref_offset=(1.27, -7.62),
        val_offset=(1.27, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("R60", "2"), b.pin("XS5", "T"))
    b.no_connect(b.pin("XS5", "TN"))
    b.power("GND", 274.32, 261.62, angle=0)
    b.wire(b.pin("XS5", "S"), (274.32, 254.00), (274.32, 261.62))


def _place_zone_5_power_supply(b: SchematicBuilder) -> None:
    """Zone 5: J_PWR, VD7/VD9, R34/R35, C4-C7, C9/C10, C12/C13, U1E/U2E, PWR_FLAGs, rail TPs."""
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

    # +12V rail: VD7 -> R34 -> C4, C6, C9, C12, U1E.4, U2E.4, +12V (with PWR_FLAG)
    b.place(
        "VD7",
        321.31,
        166.37,
        angle=180,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((313.69, 180.34), (313.69, 166.37), b.pin("VD7", "2"))

    b.place(
        "R34",
        331.47,
        166.37,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("VD7", "1"), b.pin("R34", "1"))

    for ref, x in (("C4", 340.36), ("C6", 350.52), ("C9", 360.68), ("C12", 370.84)):
        b.place(
            ref,
            x,
            175.26,
            angle=0,
            ref_offset=(-2.54, -1.27),
            val_offset=(-2.54, 1.27),
            ref_justify="right",
            val_justify="right",
        )
        b.power("GND", x, 182.88, angle=0)
        b.wire(b.pin(ref, "1"), (x, 166.37))
        b.wire(b.pin(ref, "2"), (x, 182.88))

    b.wire(b.pin("R34", "2"), (370.84, 166.37))

    b.place(
        "U1",
        381.00,
        193.04,
        unit=5,
        angle=0,
        ref_offset=(-3.81, -1.27),
        val_offset=(-3.81, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.wire((370.84, 166.37), (378.46, 166.37), b.pin("U1", "4", unit=5))

    b.place(
        "U2",
        396.24,
        193.04,
        unit=5,
        angle=0,
        ref_offset=(-3.81, -1.27),
        val_offset=(-3.81, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.wire((378.46, 166.37), (393.70, 166.37), b.pin("U2", "4", unit=5))

    b.power("+12V", 398.78, 158.75, angle=0, pwr_flag=True, pwr_flag_offset=(-5.08, 0.0))
    b.wire((393.70, 166.37), (398.78, 166.37), (398.78, 158.75))

    # -12V rail: VD9 -> R35 -> C5, C7, C10, C13, U1E.11, U2E.11, -12V (with PWR_FLAG)
    b.place(
        "VD9",
        321.31,
        219.71,
        angle=0,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((312.42, 219.71), b.pin("VD9", "1"))

    b.place(
        "R35",
        331.47,
        219.71,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("VD9", "2"), b.pin("R35", "1"))

    b.place(
        "C5",
        340.36,
        209.55,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 340.36, 201.93, angle=180)
    b.wire(b.pin("R35", "2"), (340.36, 219.71), b.pin("C5", "2"))
    b.wire(b.pin("C5", "1"), (340.36, 201.93))

    for ref, x in (("C7", 350.52), ("C10", 360.68), ("C13", 370.84)):
        b.place(
            ref,
            x,
            209.55,
            angle=180,
            ref_offset=(-2.54, -1.27),
            val_offset=(-2.54, 1.27),
            ref_justify="right",
            val_justify="right",
        )
        b.power("GND", x, 201.93, angle=180)
        b.wire((x, 219.71), b.pin(ref, "1"))
        b.wire(b.pin(ref, "2"), (x, 201.93))

    b.wire((340.36, 219.71), (370.84, 219.71), (378.46, 219.71), b.pin("U1", "11", unit=5))
    b.wire((378.46, 219.71), (393.70, 219.71), b.pin("U2", "11", unit=5))

    b.power("-12V", 398.78, 224.79, angle=180, pwr_flag=True, pwr_flag_offset=(-5.08, 0.0))
    b.wire((393.70, 219.71), (398.78, 219.71), (398.78, 224.79))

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


def build_fm_drum_schematic(out_dir: Path, base_name: str = "fm_drum") -> Path:
    """Build and verify the single-sheet A3 KiCad 10 schematic for FM Drum."""
    parts_meta = load_skidl_parts_metadata()
    if not parts_meta:
        parts_meta = load_netlist_parts_metadata(out_dir / f"{base_name}.net")

    b = SchematicBuilder(
        project_name=base_name,
        parts_meta=parts_meta,
        paper="A3",
        title="Konstruct-8 FM Drum",
        rev="v1.0",
        company="Konstruct-8 Rebuild",
        comments={
            1: "Modernized Moritz Klein x Erica Synths EDU DIY FM Drum (EDUFMD2 v2.0)",
            2: "2x TL074H | BC848B VT12 | Bipolar R61 Null | R22=3.3k | Manual TRIG | BAT54S",
        },
    )

    _place_zone_1_trigger_accent_led(b)
    _place_zone_2_pitch_and_vcos(b)
    _place_zone_3_shaper_rm_hpf(b)
    _place_zone_4_decay_vca_output(b)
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
    sch = build_fm_drum_schematic(kicad_dir, "fm_drum")
    verify_schematic(sch, kicad_dir / "fm_drum.net")

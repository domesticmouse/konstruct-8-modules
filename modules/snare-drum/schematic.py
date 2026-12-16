"""Deterministic KiCad 10 single-sheet A3 schematic generator for Snare Drum."""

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
    acc_tip_label: str | None = None,
) -> None:
    """Zone 1: External/manual TRIG, comparator, ACC shunt, VT3 buffer, and U2B LED driver."""
    b.section_box("1. TRIGGER, MANUAL TRIG, ACCENT & LED DRIVER", 17.78, 17.78, 152.40, 176.53)

    # Manual TRIG momentary button SW1 -> R43 -> R44/C1B -> VD10 -> VD11 -> TRIG_DIFF
    b.place(
        "SW1",
        33.02,
        35.56,
        ref_offset=(0.0, -5.08),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.power("+12V", 24.13, 27.94, angle=0)
    b.wire((24.13, 27.94), (24.13, 35.56), b.pin("SW1", "1"))

    b.place(
        "R43",
        46.99,
        35.56,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("SW1", "2"), b.pin("R43", "1"))

    b.place("R44", 55.88, 45.72, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 55.88, 53.34, angle=0)
    b.wire(b.pin("R43", "2"), (55.88, 35.56), b.pin("R44", "1"))
    b.wire(b.pin("R44", "2"), (55.88, 53.34))

    b.place(
        "C1B",
        64.77,
        35.56,
        angle=90,
        ref_offset=(0.0, -4.445),
        val_offset=(0.0, 4.445),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((55.88, 35.56), b.pin("C1B", "1"))

    b.place("VD10", 73.66, 45.72, angle=270, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 73.66, 53.34, angle=0)
    b.wire(b.pin("C1B", "2"), (73.66, 35.56), b.pin("VD10", "1"))
    b.wire(b.pin("VD10", "2"), (73.66, 53.34))

    b.place(
        "VD11",
        82.55,
        35.56,
        angle=180,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((73.66, 35.56), b.pin("VD11", "2"))

    # External TRIG jack XS4 -> R6/C1/R7/VD3 -> U2A comparator -> VT3 -> TRIG_PULSE
    b.place(
        "XS4",
        27.94,
        69.85,
        angle=0,
        ref_offset=(-1.27, -7.62),
        val_offset=(-1.27, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    b.power("GND", 38.10, 62.23, angle=0)
    b.wire(b.pin("XS4", "S"), (35.56, 67.31), (35.56, 59.69), (38.10, 59.69), (38.10, 62.23))
    b.power("GND", 35.56, 80.01, angle=0)
    b.wire(b.pin("XS4", "TN"), (35.56, 72.39), (35.56, 80.01))

    b.place("R6", 44.45, 80.01, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 44.45, 87.63, angle=0)
    b.wire(b.pin("XS4", "T"), (44.45, 69.85), b.pin("R6", "1"))
    b.wire(b.pin("R6", "2"), (44.45, 87.63))

    b.place(
        "C1",
        53.34,
        69.85,
        angle=90,
        ref_offset=(0.0, -4.445),
        val_offset=(0.0, 4.445),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((44.45, 69.85), b.pin("C1", "1"))

    b.place("R7", 63.50, 80.01, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 63.50, 87.63, angle=0)
    b.wire(b.pin("C1", "2"), (63.50, 69.85), b.pin("R7", "1"))
    b.wire(b.pin("R7", "2"), (63.50, 87.63))

    b.place("VD3", 73.66, 80.01, angle=270, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 73.66, 87.63, angle=0)
    b.wire((63.50, 69.85), (73.66, 69.85), b.pin("VD3", "1"))
    b.wire(b.pin("VD3", "2"), (73.66, 87.63))

    b.place(
        "U2",
        99.06,
        69.85,
        unit=1,
        angle=0,
        ref_offset=(0.0, -7.62),
        val_offset=(0.0, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((73.66, 69.85), (86.36, 69.85), (86.36, 67.31), b.pin("U2", "3", unit=1))
    b.wire(b.pin("VD11", "1"), (88.90, 35.56), (88.90, 67.31))

    # Threshold divider R11 (+12V) / R8 (GND)
    b.place("R11", 107.95, 92.71, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("+12V", 107.95, 83.82, angle=0)
    b.wire((107.95, 83.82), b.pin("R11", "1"))

    b.place("R8", 107.95, 105.41, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 107.95, 113.03, angle=0)
    b.wire(b.pin("R11", "2"), (107.95, 99.06), b.pin("R8", "1"))
    b.wire(b.pin("R8", "2"), (107.95, 113.03))
    b.wire((107.95, 99.06), (88.90, 99.06), (88.90, 72.39), b.pin("U2", "2", unit=1))

    b.wire(b.pin("U2", "1", unit=1), (109.22, 69.85))
    if getattr(b, "has_part", lambda _r: True)("TP1"):
        b.place("TP1", 109.22, 62.23, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
        b.wire(b.pin("TP1", "1"), (109.22, 69.85))

    b.place(
        "R13",
        116.84,
        69.85,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((109.22, 69.85), b.pin("R13", "1"))

    b.place("R16", 121.92, 83.82, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 121.92, 91.44, angle=0)
    b.wire(b.pin("R13", "2"), (121.92, 69.85), b.pin("R16", "1"))
    b.wire(b.pin("R16", "2"), (121.92, 91.44))

    if getattr(b, "has_part", lambda _r: True)("VD13"):
        b.place(
            "VD13",
            133.35,
            83.82,
            angle=270,
            ref_offset=(2.54, -1.27),
            val_offset=(2.54, 1.27),
        )
        b.power("GND", 133.35, 91.44, angle=0)
        b.wire((121.92, 77.47), (133.35, 77.47), b.pin("VD13", "1"))
        b.wire(b.pin("VD13", "2"), (133.35, 91.44))

    b.place(
        "VT3",
        129.54,
        69.85,
        angle=0,
        ref_offset=(-1.27, -6.35),
        val_offset=(-1.27, -3.81),
        ref_justify="right",
        val_justify="right",
    )
    b.power("+12V", 132.08, 59.69, angle=0)
    b.wire((121.92, 69.85), b.pin("VT3", "1"))
    b.wire(b.pin("VT3", "3"), (132.08, 59.69))

    b.wire(b.pin("VT3", "2"), (132.08, 74.93), (137.16, 74.93), (151.13, 74.93))
    if getattr(b, "has_part", lambda _r: True)("TP5"):
        b.place("TP5", 137.16, 66.04, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
        b.wire(b.pin("TP5", "1"), (137.16, 74.93))
    b.label("TRIG_PULSE", 151.13, 74.93, justify="right bottom")

    # ACC jack XS1 -> R45 (+12V norm) / R12 -> BAT54S VD4 -> PNP VT1 -> R14
    b.place(
        "XS1",
        27.94,
        118.11,
        mirror="x",
        ref_offset=(-1.27, -7.62),
        val_offset=(-1.27, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    if getattr(b, "has_part", lambda _r: True)("R45"):
        b.place(
            "R45",
            44.45,
            106.68,
            angle=90,
            ref_offset=(0.0, -3.81),
            val_offset=(0.0, 3.81),
            ref_justify="center",
            val_justify="center",
        )
        b.power("+12V", 50.80, 99.06, angle=0)
        b.wire(b.pin("XS1", "TN"), (35.56, 115.57), (35.56, 106.68), b.pin("R45", "1"))
        b.wire(b.pin("R45", "2"), (50.80, 106.68), (50.80, 99.06))
    else:
        b.wire(b.pin("XS1", "TN"), (35.56, 115.57), (35.56, 106.68), (44.45, 106.68))
        b.hierarchical_label(
            acc_norm_label or "ACC_NORM_IN",
            44.45,
            106.68,
            shape="input",
            angle=0,
            justify="left",
        )

    b.power("GND", 35.56, 128.27, angle=0)
    b.wire(b.pin("XS1", "S"), (35.56, 120.65), (35.56, 128.27))

    b.place(
        "R12",
        44.45,
        118.11,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("XS1", "T"), b.pin("R12", "1"))
    if acc_tip_label is not None:
        b.wire((38.10, 118.11), (38.10, 138.43), (72.39, 138.43))
        b.hierarchical_label(acc_tip_label, 72.39, 138.43, shape="output", angle=0, justify="left")

    b.place(
        "VD4",
        62.23,
        118.11,
        angle=90,
        ref_offset=(2.54, -7.62),
        val_offset=(2.54, -5.08),
        ref_justify="left",
        val_justify="left",
    )
    b.power("+12V", 62.23, 106.68, angle=0)
    b.power("GND", 62.23, 129.54, angle=0)
    b.wire(b.pin("VD4", "2"), (62.23, 106.68))
    b.wire(b.pin("VD4", "1"), (62.23, 129.54))
    b.wire(
        b.pin("R12", "2"),
        (50.80, 118.11),
        (50.80, 134.62),
        (67.31, 134.62),
        (67.31, 118.11),
        b.pin("VD4", "3"),
    )

    b.place(
        "VT1",
        78.74,
        118.11,
        mirror="x",
        ref_offset=(-2.54, -5.08),
        val_offset=(-2.54, -2.54),
        ref_justify="right",
        val_justify="right",
    )
    b.wire((67.31, 118.11), b.pin("VT1", "1"))
    b.power("GND", 81.28, 128.27, angle=0)
    b.wire(b.pin("VT1", "3"), (81.28, 128.27))

    if getattr(b, "has_part", lambda _r: True)("VD14"):
        b.place(
            "VD14",
            91.44,
            113.03,
            angle=0,
            ref_offset=(0.0, -3.81),
            val_offset=(0.0, 3.81),
            ref_justify="center",
            val_justify="center",
        )
        b.place(
            "R14",
            102.87,
            123.19,
            angle=90,
            ref_offset=(0.0, -3.81),
            val_offset=(0.0, 3.81),
            ref_justify="center",
            val_justify="center",
        )
        b.wire(b.pin("VT1", "2"), b.pin("VD14", "1"))
        b.wire(b.pin("VD14", "2"), (96.52, 113.03), (96.52, 123.19), b.pin("R14", "1"))
        b.wire(
            b.pin("R14", "2"),
            (115.57, 123.19),
            (115.57, 74.93),
            (121.92, 74.93),
            (121.92, 69.85),
        )
    else:
        b.place(
            "R14",
            92.71,
            113.03,
            angle=90,
            ref_offset=(0.0, -3.81),
            val_offset=(0.0, 3.81),
            ref_justify="center",
            val_justify="center",
        )
        b.wire(b.pin("VT1", "2"), b.pin("R14", "1"))
        b.wire(
            b.pin("R14", "2"),
            (96.52, 118.11),
            (115.57, 118.11),
            (115.57, 74.93),
            (121.92, 74.93),
            (121.92, 69.85),
        )

    # U2B 5.7x Trigger/Accent LED driver: TRIG_PULSE -> R_LED_CHG -> VD9 -> C_LED/R_LED_DIS -> U2B
    b.place(
        "R_LED_CHG",
        30.48,
        149.86,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((19.05, 149.86), b.pin("R_LED_CHG", "1"))
    b.label("TRIG_PULSE", 19.05, 149.86, justify="left bottom")

    b.place(
        "VD9",
        41.91,
        149.86,
        angle=180,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("R_LED_CHG", "2"), b.pin("VD9", "2"))

    b.place(
        "C_LED",
        50.80,
        162.56,
        angle=0,
        ref_offset=(-3.81, -1.27),
        val_offset=(-3.81, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 50.80, 170.18, angle=0)
    b.wire(b.pin("VD9", "1"), (50.80, 149.86), b.pin("C_LED", "1"))
    b.wire(b.pin("C_LED", "2"), (50.80, 170.18))

    b.place(
        "R_LED_DIS",
        63.50,
        162.56,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 63.50, 170.18, angle=0)
    b.wire((50.80, 149.86), (63.50, 149.86), b.pin("R_LED_DIS", "1"))
    b.wire(b.pin("R_LED_DIS", "2"), (63.50, 170.18))

    b.place(
        "U2",
        90.17,
        152.40,
        unit=2,
        angle=0,
        ref_offset=(0.0, -8.89),
        val_offset=(0.0, -6.35),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((63.50, 149.86), b.pin("U2", "5", unit=2))

    b.place(
        "R_LED_G",
        78.74,
        165.10,
        angle=270,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.power("GND", 72.39, 170.18, angle=0)
    b.wire(b.pin("R_LED_G", "2"), (72.39, 165.10), (72.39, 170.18))
    b.wire(b.pin("R_LED_G", "1"), (85.09, 165.10), (85.09, 154.94), b.pin("U2", "6", unit=2))

    b.place(
        "R_LED_F",
        95.25,
        165.10,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((85.09, 165.10), b.pin("R_LED_F", "1"))
    b.wire(b.pin("U2", "7", unit=2), (102.87, 152.40), (102.87, 165.10), b.pin("R_LED_F", "2"))

    b.place(
        "R_LED",
        111.76,
        152.40,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((102.87, 152.40), b.pin("R_LED", "1"))

    b.place(
        "D_TRIG",
        125.73,
        152.40,
        angle=180,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.power("GND", 133.35, 160.02, angle=0)
    b.wire(b.pin("R_LED", "2"), b.pin("D_TRIG", "2"))
    b.wire(b.pin("D_TRIG", "1"), (133.35, 152.40), (133.35, 160.02))


def _place_zone_2_noise_vca_hpf(b: SchematicBuilder) -> None:
    """Zone 2: Avalanche white noise, RV_NOISE preamp (U1A), Snappy VCA, and U1B Sallen-Key HPF."""
    b.section_box("2. AVALANCHE NOISE, SNAPPY VCA & SALLEN-KEY HPF", 157.48, 17.78, 403.86, 134.62)

    # Top signal row: VT2/VT2_THT -> C10 -> U1A -> TP4 -> C12 -> VT4 -> VD7 -> HPF -> U1B -> C20
    b.place("R15", 168.91, 36.83, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("+12V", 168.91, 29.21, angle=0)
    b.wire((168.91, 29.21), b.pin("R15", "1"))

    b.place(
        "VT2",
        179.07,
        50.80,
        mirror="x",
        ref_offset=(-2.54, -5.08),
        val_offset=(-2.54, -2.54),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 171.45, 55.88, angle=0)
    b.wire(b.pin("VT2", "1"), (171.45, 50.80), (171.45, 55.88))
    b.no_connect(b.pin("VT2", "3"))
    b.wire(b.pin("R15", "2"), (168.91, 45.72), (181.61, 45.72), b.pin("VT2", "2"))

    b.place(
        "VT2_THT",
        194.31,
        50.80,
        mirror="x",
        ref_offset=(3.81, -5.08),
        val_offset=(3.81, -2.54),
        ref_justify="left",
        val_justify="left",
    )
    b.power("GND", 186.69, 55.88, angle=0)
    b.wire(b.pin("VT2_THT", "2"), (186.69, 50.80), (186.69, 55.88))
    b.no_connect(b.pin("VT2_THT", "1"))
    b.wire((181.61, 45.72), (196.85, 45.72), b.pin("VT2_THT", "3"))

    b.place(
        "C10",
        212.09,
        45.72,
        angle=90,
        ref_offset=(0.0, -4.445),
        val_offset=(0.0, 4.445),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((196.85, 45.72), b.pin("C10", "1"))

    b.place(
        "R17",
        219.71,
        55.88,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 219.71, 63.50, angle=0)
    b.wire(b.pin("C10", "2"), (219.71, 45.72), b.pin("R17", "1"))
    b.wire(b.pin("R17", "2"), (219.71, 63.50))

    b.place(
        "U1",
        245.11,
        43.18,
        unit=1,
        mirror="x",
        ref_offset=(0.0, 6.35),
        val_offset=(0.0, 8.89),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((219.71, 45.72), b.pin("U1", "3", unit=1))

    # U1A feedback: R18A -> RV_NOISE -> GND, R20 across pins 2-1
    b.place(
        "R20",
        245.11,
        29.21,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("U1", "2", unit=1), (233.68, 40.64), (233.68, 29.21), b.pin("R20", "1"))
    b.wire(b.pin("U1", "1", unit=1), (257.81, 43.18), (257.81, 29.21), b.pin("R20", "2"))

    b.place("R18A", 233.68, 55.88, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.wire((233.68, 40.64), b.pin("R18A", "1"))

    b.place(
        "RV_NOISE",
        233.68,
        68.58,
        mirror="x",
        ref_offset=(6.35, -3.81),
        val_offset=(6.35, -1.27),
    )
    b.text("NOISE TRIM", 240.03, 71.12, size=1.27, bold=True, justify="left")
    b.power("GND", 238.76, 76.20, angle=0)
    b.wire(b.pin("R18A", "2"), b.pin("RV_NOISE", "3"))
    b.wire(b.pin("RV_NOISE", "1"), (233.68, 76.20), (238.76, 76.20))
    b.wire(b.pin("RV_NOISE", "2"), (238.76, 68.58), (238.76, 76.20))

    b.wire((257.81, 43.18), (264.16, 43.18))
    if getattr(b, "has_part", lambda _r: True)("TP4"):
        b.place("TP4", 264.16, 50.80, angle=180, ref_offset=(2.54, 1.27), val_offset=(2.54, 3.81))
        b.wire(b.pin("TP4", "1"), (264.16, 43.18))

    b.place(
        "C12",
        273.05,
        43.18,
        angle=90,
        ref_offset=(0.0, -4.445),
        val_offset=(0.0, 4.445),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((264.16, 43.18), b.pin("C12", "1"))

    b.place("R27", 280.67, 33.02, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("+12V", 280.67, 25.40, angle=0)
    b.wire(b.pin("C12", "2"), (280.67, 43.18), b.pin("R27", "2"))
    b.wire(b.pin("R27", "1"), (280.67, 25.40))

    b.place(
        "VT4",
        292.10,
        43.18,
        angle=0,
        ref_offset=(3.81, -1.27),
        val_offset=(3.81, 1.27),
    )
    b.wire((280.67, 43.18), b.pin("VT4", "1"))
    b.power("GND", 294.64, 53.34, angle=0)
    b.wire(b.pin("VT4", "2"), (294.64, 53.34))

    b.place("C15", 302.26, 48.26, angle=0, ref_offset=(3.81, -1.27), val_offset=(3.81, 1.27))
    b.power("GND", 302.26, 55.88, angle=0)
    b.wire(b.pin("VT4", "3"), (294.64, 33.02), (302.26, 33.02), (302.26, 44.45))
    b.wire(b.pin("C15", "2"), (302.26, 55.88))

    b.place(
        "VD7",
        312.42,
        33.02,
        angle=0,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((302.26, 33.02), b.pin("VD7", "1"))

    b.place("C16", 322.58, 48.26, angle=0, ref_offset=(3.81, -1.27), val_offset=(3.81, 1.27))
    b.power("GND", 322.58, 55.88, angle=0)
    b.wire(b.pin("VD7", "2"), (322.58, 33.02), b.pin("C16", "1"))
    b.wire(b.pin("C16", "2"), (322.58, 55.88))

    # Sallen-Key HPF: C17 -> C19 -> U1B -> TP7 -> C20 -> NOISE_OUT
    b.place(
        "C17",
        332.74,
        33.02,
        angle=90,
        ref_offset=(0.0, -4.445),
        val_offset=(0.0, 4.445),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((322.58, 33.02), b.pin("C17", "1"))

    b.place(
        "C19",
        345.44,
        33.02,
        angle=90,
        ref_offset=(0.0, -4.445),
        val_offset=(0.0, 4.445),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("C17", "2"), b.pin("C19", "1"))

    b.place(
        "R37",
        351.79,
        48.26,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 351.79, 55.88, angle=0)
    b.wire(b.pin("C19", "2"), (351.79, 33.02), b.pin("R37", "1"))
    b.wire(b.pin("R37", "2"), (351.79, 55.88))

    b.place(
        "U1",
        365.76,
        35.56,
        unit=2,
        angle=0,
        ref_offset=(0.0, -7.62),
        val_offset=(0.0, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((351.79, 33.02), b.pin("U1", "5", unit=2))

    # R35 feedback from HPF_OUT to HP_MID (above U1B) + unity feedback U1.6-U1.7 below
    b.place(
        "R35",
        356.87,
        24.13,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((339.09, 33.02), (339.09, 24.13), b.pin("R35", "1"))
    b.wire(b.pin("U1", "7", unit=2), (375.92, 35.56), (375.92, 24.13), b.pin("R35", "2"))
    b.wire(
        (375.92, 35.56),
        (375.92, 45.72),
        (355.60, 45.72),
        (355.60, 38.10),
        b.pin("U1", "6", unit=2),
    )

    b.wire((375.92, 35.56), (381.00, 35.56))
    if getattr(b, "has_part", lambda _r: True)("TP7"):
        b.place("TP7", 381.00, 27.94, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
        b.wire(b.pin("TP7", "1"), (381.00, 35.56))

    b.place(
        "C20",
        387.35,
        35.56,
        angle=90,
        ref_offset=(0.0, -4.445),
        val_offset=(0.0, 4.445),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((381.00, 35.56), b.pin("C20", "1"))
    b.wire(b.pin("C20", "2"), (401.32, 35.56))
    b.label("NOISE_OUT", 401.32, 35.56, justify="right bottom")

    # Lower row: Snappy env (VD5 -> C14 -> TP6 -> R5) & SNAPPY CV (XS3 -> VD6 -> VT5)
    b.place(
        "VD5",
        179.07,
        93.98,
        angle=180,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((161.29, 93.98), b.pin("VD5", "2"))
    b.label("TRIG_PULSE", 161.29, 93.98, justify="left bottom")

    b.place(
        "C14",
        193.04,
        106.68,
        angle=0,
        ref_offset=(-3.81, -1.27),
        val_offset=(-3.81, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 193.04, 114.30, angle=0)
    b.wire(b.pin("VD5", "1"), (193.04, 93.98), b.pin("C14", "1"))
    b.wire(b.pin("C14", "2"), (193.04, 114.30))

    b.wire((193.04, 93.98), (200.66, 93.98))
    if getattr(b, "has_part", lambda _r: True)("TP6"):
        b.place("TP6", 200.66, 86.36, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
        b.wire(b.pin("TP6", "1"), (200.66, 93.98))

    if getattr(b, "has_part", lambda _r: True)("VD15"):
        b.place(
            "R29",
            210.82,
            93.98,
            angle=90,
            ref_offset=(0.0, -3.81),
            val_offset=(0.0, 3.81),
            ref_justify="center",
            val_justify="center",
        )
        b.wire((200.66, 93.98), b.pin("R29", "1"))
        b.place(
            "VD15",
            222.25,
            93.98,
            angle=180,
            ref_offset=(0.0, -3.81),
            val_offset=(0.0, 3.81),
            ref_justify="center",
            val_justify="center",
        )
        b.wire(b.pin("R29", "2"), b.pin("VD15", "2"))
        b.place(
            "VT5",
            228.60,
            99.06,
            mirror="x",
            ref_offset=(3.81, -1.27),
            val_offset=(3.81, 1.27),
        )
        b.wire(b.pin("VD15", "1"), (231.14, 93.98), b.pin("VT5", "2"))
    else:
        b.place(
            "R29",
            214.63,
            93.98,
            angle=90,
            ref_offset=(0.0, -3.81),
            val_offset=(0.0, 3.81),
            ref_justify="center",
            val_justify="center",
        )
        b.wire((200.66, 93.98), b.pin("R29", "1"))

        b.place(
            "VT5",
            228.60,
            99.06,
            mirror="x",
            ref_offset=(3.81, -1.27),
            val_offset=(3.81, 1.27),
        )
        b.wire(b.pin("R29", "2"), (231.14, 93.98), b.pin("VT5", "2"))
    b.power("GND", 231.14, 109.22, angle=0)
    b.wire(b.pin("VT5", "3"), (231.14, 109.22))

    # SNAPPY pot R5 from SNAPPY_ENV up to NOISE_VCA_OUT (322.58, 29.21)
    b.place(
        "R5",
        322.58,
        80.01,
        angle=180,
        ref_offset=(7.62, -3.81),
        val_offset=(7.62, -1.27),
    )
    b.text("SNAPPY", 330.20, 81.28, size=1.27, bold=True, justify="left")
    b.wire((200.66, 93.98), (200.66, 83.82), (322.58, 83.82))
    b.wire(b.pin("R5", "1"), (322.58, 83.82))
    b.wire(b.pin("R5", "3"), (322.58, 63.50), (326.39, 63.50), (326.39, 33.02))
    b.wire(b.pin("R5", "2"), (316.23, 80.01), (316.23, 73.66), (322.58, 73.66))
    r5_mp = b.pin("R5", "MP")
    b.power("GND", r5_mp[0], round(r5_mp[1] + 6.35, 4), angle=0)
    b.wire(r5_mp, (r5_mp[0], round(r5_mp[1] + 6.35, 4)))

    # SNAPPY CV jack XS3 -> R46 (+12V norm) / R26 -> BAT54S VD6 -> VT5.B
    b.place(
        "XS3",
        275.59,
        118.11,
        mirror="x",
        ref_offset=(-1.27, -7.62),
        val_offset=(-1.27, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    b.place(
        "R46",
        292.10,
        106.68,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.power("+12V", 298.45, 99.06, angle=0)
    b.wire(b.pin("XS3", "TN"), (283.21, 115.57), (283.21, 106.68), b.pin("R46", "1"))
    b.wire(b.pin("R46", "2"), (298.45, 106.68), (298.45, 99.06))
    b.power("GND", 283.21, 128.27, angle=0)
    b.wire(b.pin("XS3", "S"), (283.21, 120.65), (283.21, 128.27))

    b.place(
        "R26",
        292.10,
        118.11,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("XS3", "T"), b.pin("R26", "1"))

    b.place(
        "VD6",
        309.88,
        118.11,
        angle=90,
        ref_offset=(2.54, -7.62),
        val_offset=(2.54, -5.08),
        ref_justify="left",
        val_justify="left",
    )
    b.power("+12V", 309.88, 106.68, angle=0)
    b.power("GND", 309.88, 129.54, angle=0)
    b.wire(b.pin("VD6", "2"), (309.88, 106.68))
    b.wire(b.pin("VD6", "1"), (309.88, 129.54))
    b.wire(
        b.pin("R26", "2"),
        (298.45, 118.11),
        (298.45, 130.81),
        (314.96, 130.81),
        (314.96, 118.11),
        b.pin("VD6", "3"),
    )
    # Connect SNAPPY_CV_BASE back to VT5.B
    b.wire((223.52, 99.06), (223.52, 132.08), (314.96, 132.08), (314.96, 118.11))


def _place_zone_3_body_decay_attack_tunecv(b: SchematicBuilder) -> None:
    """Zone 3: Bridged-T body (U2C), decay loop (U2D), attack transient (VT6), and Tune CV (U1D)."""
    b.section_box("3. BRIDGED-T BODY, DECAY, ATTACK & TUNE CV", 157.48, 139.70, 403.86, 243.84)

    # Trigger impulse divider R19/R21 -> U2C bridged-T body resonator
    b.place(
        "R19",
        177.80,
        175.26,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((161.29, 175.26), b.pin("R19", "1"))
    b.label("TRIG_PULSE", 161.29, 175.26, justify="left bottom")

    b.place(
        "R21",
        186.69,
        186.69,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 186.69, 194.31, angle=0)
    b.wire(b.pin("R19", "2"), (186.69, 175.26), b.pin("R21", "1"))
    b.wire(b.pin("R21", "2"), (186.69, 194.31))

    b.place(
        "U2",
        213.36,
        172.72,
        unit=3,
        mirror="x",
        ref_offset=(0.0, 6.35),
        val_offset=(0.0, 8.89),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((186.69, 175.26), b.pin("U2", "10", unit=3))

    b.place(
        "C11",
        203.20,
        162.56,
        angle=90,
        ref_offset=(0.0, -4.445),
        val_offset=(0.0, 4.445),
        ref_justify="center",
        val_justify="center",
    )
    b.place(
        "C13",
        223.52,
        162.56,
        angle=90,
        ref_offset=(0.0, -4.445),
        val_offset=(0.0, 4.445),
        ref_justify="center",
        val_justify="center",
    )
    b.place(
        "R22",
        213.36,
        151.13,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )

    b.wire(b.pin("C11", "1"), (194.31, 162.56), (194.31, 151.13), b.pin("R22", "1"))
    b.wire((194.31, 162.56), (194.31, 170.18), b.pin("U2", "9", unit=3))
    b.wire(b.pin("U2", "8", unit=3), (232.41, 172.72), (232.41, 151.13), b.pin("R22", "2"))
    b.wire(b.pin("C13", "2"), (232.41, 162.56))
    b.wire(b.pin("C11", "2"), b.pin("C13", "1"))

    b.wire((232.41, 172.72), (238.76, 172.72), (254.00, 172.72))
    if getattr(b, "has_part", lambda _r: True)("TP2"):
        b.place("TP2", 238.76, 165.10, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
        b.wire(b.pin("TP2", "1"), (238.76, 172.72))
    b.label("BODY_OUT", 247.65, 172.72, justify="bottom")

    # T_MID shunt branch: R24 -> TUNE_NODE -> R1 (TUNE) -> R25 -> GND
    b.place(
        "R24",
        213.36,
        191.77,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.wire(
        (213.36, 162.56),
        (213.36, 167.64),
        (226.06, 167.64),
        (226.06, 184.15),
        (213.36, 184.15),
        b.pin("R24", "1"),
    )
    b.wire((226.06, 184.15), (231.14, 184.15))
    b.label("T_MID", 231.14, 184.15, justify="right bottom")

    b.place(
        "R1",
        213.36,
        208.28,
        angle=180,
        ref_offset=(7.62, -3.81),
        val_offset=(7.62, -1.27),
        ref_justify="left",
        val_justify="left",
    )
    b.text("TUNE", 220.98, 210.82, size=1.27, bold=True, justify="left")
    b.wire(b.pin("R24", "2"), (213.36, 199.39), b.pin("R1", "3"))
    b.wire((213.36, 199.39), (222.25, 199.39))
    b.label("TUNE_NODE", 222.25, 199.39, justify="right bottom")
    r1_mp = b.pin("R1", "MP")
    b.power("GND", r1_mp[0], round(r1_mp[1] + 6.35, 4), angle=0)
    b.wire(r1_mp, (r1_mp[0], round(r1_mp[1] + 6.35, 4)))

    b.place(
        "R25",
        213.36,
        222.25,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 213.36, 229.87, angle=0)
    b.wire(b.pin("R1", "1"), b.pin("R25", "1"))
    b.wire(b.pin("R1", "2"), (207.01, 208.28), (207.01, 215.90), (213.36, 215.90))
    b.wire(b.pin("R25", "2"), (213.36, 229.87))

    # Decay feedback loop: R28 -> U2D -> (R30 || R3) -> TP3 -> R23 -> T_MID
    b.place(
        "R28",
        261.62,
        172.72,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((254.00, 172.72), b.pin("R28", "1"))

    b.place(
        "U2",
        287.02,
        175.26,
        unit=4,
        mirror="x",
        ref_offset=(0.0, 6.35),
        val_offset=(0.0, 8.89),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("R28", "2"), (271.78, 172.72), b.pin("U2", "13", unit=4))
    b.power("GND", 274.32, 182.88, angle=0)
    b.wire(b.pin("U2", "12", unit=4), (274.32, 177.80), (274.32, 182.88))

    b.place(
        "R30",
        287.02,
        162.56,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.place(
        "R3",
        287.02,
        149.86,
        angle=270,
        ref_offset=(-5.08, -3.81),
        val_offset=(5.08, -3.81),
        ref_justify="right",
        val_justify="left",
    )
    b.text("DECAY", 292.10, 143.51, size=1.27, bold=True, justify="left")
    b.wire((271.78, 172.72), (271.78, 149.86), b.pin("R3", "3"))
    b.wire(b.pin("R3", "2"), (287.02, 153.67), (271.78, 153.67))
    b.wire((271.78, 162.56), b.pin("R30", "1"))
    r3_mp = b.pin("R3", "MP")
    b.power("GND", r3_mp[0], round(r3_mp[1] - 2.54, 4), angle=180)
    b.wire(r3_mp, (r3_mp[0], round(r3_mp[1] - 2.54, 4)))

    b.wire(b.pin("U2", "14", unit=4), (302.26, 175.26), (302.26, 149.86), b.pin("R3", "1"))
    b.wire(b.pin("R30", "2"), (302.26, 162.56))

    b.wire((302.26, 175.26), (308.61, 175.26))
    if getattr(b, "has_part", lambda _r: True)("TP3"):
        b.place("TP3", 308.61, 167.64, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
        b.wire(b.pin("TP3", "1"), (308.61, 175.26))

    b.place(
        "R23",
        317.50,
        175.26,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((308.61, 175.26), b.pin("R23", "1"))
    b.wire(b.pin("R23", "2"), (327.66, 175.26))
    b.label("T_MID", 327.66, 175.26, justify="right bottom")

    # Attack transient: TRIG_PULSE -> VD8 -> R33 -> R2 -> C18 -> R32 -> VT6.B
    b.place(
        "VD8",
        347.98,
        158.75,
        angle=180,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((334.01, 158.75), b.pin("VD8", "2"))
    b.label("TRIG_PULSE", 334.01, 158.75, justify="left bottom")

    b.place(
        "R33",
        360.68,
        158.75,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("VD8", "1"), b.pin("R33", "1"))

    b.place(
        "R2",
        373.38,
        158.75,
        angle=270,
        ref_offset=(-5.08, -3.81),
        val_offset=(5.08, -3.81),
        ref_justify="right",
        val_justify="left",
    )
    b.text("ATTACK", 378.46, 152.40, size=1.27, bold=True, justify="left")
    b.wire(b.pin("R33", "2"), b.pin("R2", "3"))
    r2_mp = b.pin("R2", "MP")
    b.power("GND", r2_mp[0], round(r2_mp[1] - 3.81, 4), angle=180)
    b.wire(r2_mp, (r2_mp[0], round(r2_mp[1] - 3.81, 4)))

    b.place("C18", 384.81, 170.18, angle=0, ref_offset=(3.81, -1.27), val_offset=(3.81, 1.27))
    b.power("GND", 384.81, 177.80, angle=0)
    b.wire(b.pin("R2", "1"), (384.81, 158.75), b.pin("C18", "1"))
    b.wire(b.pin("R2", "2"), (373.38, 165.10), (384.81, 165.10), (384.81, 158.75))
    b.wire(b.pin("C18", "2"), (384.81, 177.80))

    b.place(
        "R32",
        373.38,
        187.96,
        angle=270,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((384.81, 158.75), (394.97, 158.75), (394.97, 187.96), b.pin("R32", "1"))

    # Tune CV: XS2 -> R4 -> R36 -> VD_TCV -> U1D -> R31 -> VT6 (C -> TUNE_NODE)
    b.place(
        "XS2",
        245.11,
        220.98,
        angle=0,
        ref_offset=(-1.27, -7.62),
        val_offset=(-1.27, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    b.power("GND", 255.27, 213.36, angle=0)
    b.wire(b.pin("XS2", "S"), (252.73, 218.44), (252.73, 213.36), (255.27, 213.36))
    b.power("GND", 252.73, 229.87, angle=0)
    b.wire(b.pin("XS2", "TN"), (252.73, 223.52), (252.73, 229.87))

    b.place(
        "R4",
        266.70,
        220.98,
        mirror="x",
        ref_offset=(0.0, -11.43),
        val_offset=(0.0, -8.89),
        ref_justify="center",
        val_justify="center",
    )
    b.text("TUNE CV", 266.70, 207.01, size=1.27, bold=True, justify="center")
    b.wire(
        b.pin("XS2", "T"),
        (257.81, 220.98),
        (257.81, 214.63),
        (266.70, 214.63),
        b.pin("R4", "3"),
    )
    b.power("GND", 266.70, 229.87, angle=0)
    b.wire(b.pin("R4", "1"), (266.70, 229.87))
    r4_mp = b.pin("R4", "MP")
    b.power("GND", r4_mp[0], 229.87, angle=0)
    b.wire(r4_mp, (r4_mp[0], 229.87))

    b.place(
        "R36",
        276.86,
        220.98,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("R4", "2"), b.pin("R36", "1"))

    b.place(
        "VD_TCV",
        288.29,
        220.98,
        angle=90,
        ref_offset=(2.54, -7.62),
        val_offset=(2.54, -5.08),
        ref_justify="left",
        val_justify="left",
    )
    b.power("+12V", 288.29, 209.55, angle=0)
    b.power("GND", 288.29, 232.41, angle=0)
    b.wire(b.pin("VD_TCV", "2"), (288.29, 209.55))
    b.wire(b.pin("VD_TCV", "1"), (288.29, 232.41))
    b.wire(
        b.pin("R36", "2"),
        (281.94, 220.98),
        (281.94, 234.95),
        (294.64, 234.95),
        (294.64, 220.98),
        b.pin("VD_TCV", "3"),
    )

    b.place(
        "U1",
        312.42,
        218.44,
        unit=4,
        angle=0,
        ref_offset=(0.0, -7.62),
        val_offset=(0.0, -5.08),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((294.64, 220.98), (300.99, 220.98), (300.99, 215.90), b.pin("U1", "12", unit=4))

    b.place(
        "R34",
        312.42,
        231.14,
        angle=270,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("U1", "13", unit=4), (303.53, 220.98), (303.53, 231.14), b.pin("R34", "2"))
    b.wire(b.pin("U1", "14", unit=4), (322.58, 218.44), (322.58, 231.14), b.pin("R34", "1"))

    b.place(
        "R31",
        332.74,
        218.44,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((322.58, 218.44), b.pin("R31", "1"))

    b.place(
        "VT6",
        360.68,
        218.44,
        angle=0,
        ref_offset=(-2.54, -6.35),
        val_offset=(-2.54, -3.81),
        ref_justify="right",
        val_justify="right",
    )
    b.wire(b.pin("R31", "2"), (353.06, 218.44), b.pin("VT6", "1"))
    b.wire(b.pin("R32", "2"), (353.06, 187.96), (353.06, 218.44))
    b.power("GND", 363.22, 229.87, angle=0)
    b.wire(b.pin("VT6", "2"), (363.22, 229.87))
    b.wire(b.pin("VT6", "3"), (363.22, 207.01), (370.84, 207.01))
    b.label("TUNE_NODE", 370.84, 207.01, justify="right bottom")


def _place_zone_4_power_supply(b: SchematicBuilder) -> None:
    """Zone 4: +-12V power header, reverse protection, U1E/U2E decoupling, and rail TPs."""
    b.section_box("4. POWER SUPPLY, DECOUPLING & RAIL TEST POINTS", 17.78, 180.34, 152.40, 283.21)

    b.place(
        "J_PWR",
        29.21,
        220.98,
        mirror="x",
        ref_offset=(0.0, -17.78),
        val_offset=(0.0, -15.24),
        ref_justify="center",
        val_justify="center",
    )

    # +12V entry PWR_IN_POS (pins 9, 10)
    b.wire(
        b.pin("J_PWR", "9"), (24.13, 208.28), (41.91, 208.28), (41.91, 215.90), b.pin("J_PWR", "10")
    )

    # GND pins (3..8)
    b.wire(b.pin("J_PWR", "7"), (20.32, 218.44), (20.32, 243.84))
    b.wire(b.pin("J_PWR", "5"), (20.32, 220.98))
    b.wire(b.pin("J_PWR", "3"), (20.32, 223.52))
    b.wire(b.pin("J_PWR", "8"), (39.37, 218.44), (39.37, 238.76), (20.32, 238.76))
    b.wire(b.pin("J_PWR", "6"), (39.37, 220.98))
    b.wire(b.pin("J_PWR", "4"), (39.37, 223.52))
    b.power("GND", 20.32, 243.84, angle=0)

    # -12V entry PWR_IN_NEG (pins 1, 2)
    b.wire(b.pin("J_PWR", "1"), (24.13, 233.68), (36.83, 233.68), b.pin("J_PWR", "2"))
    b.wire((36.83, 233.68), (36.83, 248.92))

    # +12V rail: VD1 -> R9 -> C6, C8, C2, U1E.4, C4, U2E.4, +12V (with PWR_FLAG)
    b.place(
        "VD1",
        50.80,
        201.93,
        angle=180,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((41.91, 208.28), (41.91, 201.93), b.pin("VD1", "2"))

    b.place(
        "R9",
        63.50,
        201.93,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("VD1", "1"), b.pin("R9", "1"))

    b.place(
        "C6",
        72.39,
        212.09,
        angle=0,
        ref_offset=(-3.81, -1.27),
        val_offset=(-3.81, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 72.39, 219.71, angle=0)
    b.wire(b.pin("R9", "2"), (72.39, 201.93), b.pin("C6", "1"))
    b.wire(b.pin("C6", "2"), (72.39, 219.71))

    b.place("C8", 83.82, 212.09, angle=0, ref_offset=(3.81, -1.27), val_offset=(3.81, 1.27))
    b.power("GND", 83.82, 219.71, angle=0)
    b.wire((72.39, 201.93), (83.82, 201.93), b.pin("C8", "1"))
    b.wire(b.pin("C8", "2"), (83.82, 219.71))

    b.place("C2", 97.79, 212.09, angle=0, ref_offset=(3.81, -1.27), val_offset=(3.81, 1.27))
    b.power("GND", 97.79, 219.71, angle=0)
    b.wire((83.82, 201.93), (97.79, 201.93), b.pin("C2", "1"))
    b.wire(b.pin("C2", "2"), (97.79, 219.71))

    b.place("C4", 111.76, 212.09, angle=0, ref_offset=(3.81, -1.27), val_offset=(3.81, 1.27))
    b.power("GND", 111.76, 219.71, angle=0)
    b.wire((97.79, 201.93), (111.76, 201.93), b.pin("C4", "1"))
    b.wire(b.pin("C4", "2"), (111.76, 219.71))

    b.place(
        "U1",
        125.73,
        226.06,
        unit=5,
        angle=0,
        ref_offset=(2.54, -1.27),
        val_offset=(2.54, 1.27),
    )
    b.wire((111.76, 201.93), (123.19, 201.93), b.pin("U1", "4", unit=5))

    b.place(
        "U2",
        138.43,
        226.06,
        unit=5,
        angle=0,
        ref_offset=(2.54, -1.27),
        val_offset=(2.54, 1.27),
    )
    b.wire((123.19, 201.93), (135.89, 201.93), b.pin("U2", "4", unit=5))

    b.power("+12V", 147.32, 194.31, angle=0, pwr_flag=True, pwr_flag_offset=(5.08, 0.0))
    b.wire((135.89, 201.93), (147.32, 201.93), (147.32, 194.31))

    # -12V rail: VD2 -> R10 -> C7, C9, C3, C5, U1E.11, U2E.11, -12V (with PWR_FLAG)
    b.place(
        "VD2",
        50.80,
        248.92,
        angle=0,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((36.83, 248.92), b.pin("VD2", "1"))

    b.place(
        "R10",
        63.50,
        248.92,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("VD2", "2"), b.pin("R10", "1"))

    b.place(
        "C7",
        72.39,
        238.76,
        angle=0,
        ref_offset=(-3.81, -1.27),
        val_offset=(-3.81, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 72.39, 231.14, angle=180)
    b.wire(b.pin("R10", "2"), (72.39, 248.92), b.pin("C7", "2"))
    b.wire(b.pin("C7", "1"), (72.39, 231.14))

    b.place("C9", 83.82, 238.76, angle=180, ref_offset=(3.81, -1.27), val_offset=(3.81, 1.27))
    b.power("GND", 83.82, 231.14, angle=180)
    b.wire((72.39, 248.92), (83.82, 248.92), b.pin("C9", "1"))
    b.wire(b.pin("C9", "2"), (83.82, 231.14))

    b.place("C3", 97.79, 238.76, angle=180, ref_offset=(3.81, -1.27), val_offset=(3.81, 1.27))
    b.power("GND", 97.79, 231.14, angle=180)
    b.wire((83.82, 248.92), (97.79, 248.92), b.pin("C3", "1"))
    b.wire(b.pin("C3", "2"), (97.79, 231.14))

    b.place("C5", 111.76, 238.76, angle=180, ref_offset=(3.81, -1.27), val_offset=(3.81, 1.27))
    b.power("GND", 111.76, 231.14, angle=180)
    b.wire((97.79, 248.92), (111.76, 248.92), b.pin("C5", "1"))
    b.wire(b.pin("C5", "2"), (111.76, 231.14))

    b.wire((111.76, 248.92), (123.19, 248.92), b.pin("U1", "11", unit=5))
    b.wire((123.19, 248.92), (135.89, 248.92), b.pin("U2", "11", unit=5))

    b.power("-12V", 147.32, 256.54, angle=180, pwr_flag=True, pwr_flag_offset=(5.08, 0.0))
    b.wire((135.89, 248.92), (147.32, 248.92), (147.32, 256.54))

    # Rail test points + GND PWR_FLAG
    b.place("TP_P12", 34.29, 271.78, angle=180, ref_offset=(2.54, 1.27), val_offset=(2.54, 3.81))
    b.power("+12V", 34.29, 264.16, angle=0)
    b.wire((34.29, 264.16), b.pin("TP_P12", "1"))

    b.place("TP_N12", 62.23, 266.70, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
    b.power("-12V", 62.23, 274.32, angle=180)
    b.wire(b.pin("TP_N12", "1"), (62.23, 274.32))

    b.place("TP_GND", 90.17, 266.70, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
    b.power("GND", 90.17, 274.32, angle=0, pwr_flag=True, pwr_flag_offset=(5.08, 0.0))
    b.wire(b.pin("TP_GND", "1"), (90.17, 274.32))


def _place_zone_5_output_mixer(
    b: SchematicBuilder,
    *,
    audio_out_label: str | None = None,
) -> None:
    """Zone 5: U1C inverting output mixer (R39, R40, R41), R42 protection, and OUT jack XS5."""
    b.section_box("5. OUTPUT MIXER & JACK", 157.48, 247.65, 289.56, 283.21)

    b.place(
        "R39",
        182.88,
        262.89,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((161.29, 262.89), b.pin("R39", "1"))
    b.label("NOISE_OUT", 161.29, 262.89, justify="left bottom")

    b.place(
        "R40",
        182.88,
        274.32,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((161.29, 274.32), b.pin("R40", "1"))
    b.label("BODY_OUT", 161.29, 274.32, justify="left bottom")

    b.place(
        "U1",
        214.63,
        269.24,
        unit=3,
        mirror="x",
        ref_offset=(0.0, 6.35),
        val_offset=(0.0, 8.89),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("R39", "2"), (198.12, 262.89), (198.12, 266.70), b.pin("U1", "9", unit=3))
    b.wire(b.pin("R40", "2"), (198.12, 274.32), (198.12, 266.70))

    b.power("GND", 203.20, 278.13, angle=0)
    b.wire(b.pin("U1", "10", unit=3), (203.20, 271.78), (203.20, 278.13))

    b.place(
        "R41",
        214.63,
        255.27,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((198.12, 262.89), (198.12, 255.27), b.pin("R41", "1"))
    b.wire(b.pin("U1", "8", unit=3), (231.14, 269.24), (231.14, 255.27), b.pin("R41", "2"))

    b.place(
        "R42",
        243.84,
        269.24,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((231.14, 269.24), b.pin("R42", "1"))
    if audio_out_label is not None:
        b.wire((236.22, 269.24), (236.22, 279.40), (227.33, 279.40))
        b.hierarchical_label(
            audio_out_label, 227.33, 279.40, shape="output", angle=180, justify="right"
        )

    b.place(
        "XS5",
        269.24,
        269.24,
        angle=180,
        ref_offset=(1.27, -7.62),
        val_offset=(1.27, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("R42", "2"), b.pin("XS5", "T"))
    b.no_connect(b.pin("XS5", "TN"))
    b.power("GND", 260.35, 278.13, angle=0)
    b.wire(b.pin("XS5", "S"), (260.35, 271.78), (260.35, 278.13))


def build_snare_drum_schematic(out_dir: Path, base_name: str = "snare_drum") -> Path:
    """Build and verify the single-sheet A3 KiCad 10 schematic for Snare Drum."""
    parts_meta = load_skidl_parts_metadata()
    if not parts_meta:
        parts_meta = load_netlist_parts_metadata(out_dir / f"{base_name}.net")

    b = SchematicBuilder(
        project_name=base_name,
        parts_meta=parts_meta,
        paper="A3",
        title="Konstruct-8 Snare Drum",
        rev="v1.0",
        company="Konstruct-8 Rebuild",
        comments={
            1: "Modernized Moritz Klein x Erica Synths EDU DIY Snare Drum (EDUSNAR2 v2.1)",
            2: "2x TL074H | Dual VT2 + RV_NOISE | U1B HPF | U2B LED | Manual TRIG | BAT54S",
        },
    )

    _place_zone_1_trigger_accent_led(b)
    _place_zone_2_noise_vca_hpf(b)
    _place_zone_3_body_decay_attack_tunecv(b)
    _place_zone_4_power_supply(b)
    _place_zone_5_output_mixer(b)

    sch_path = out_dir / f"{base_name}.kicad_sch"
    b.write(sch_path)
    return sch_path


if __name__ == "__main__":
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))
    from shared.circuits.env import configure_kicad_env

    configure_kicad_env()
    kicad_dir = Path(__file__).resolve().parent / "kicad"
    sch = build_snare_drum_schematic(kicad_dir, "snare_drum")
    verify_schematic(sch, kicad_dir / "snare_drum.net")

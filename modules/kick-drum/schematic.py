"""Deterministic KiCad 10 single-sheet A3 schematic generator for Kick Drum."""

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


def _place_zone_1_trigger_accent(
    b: SchematicBuilder,
    *,
    acc_tip_label: str | None = None,
) -> None:
    """Zone 1: Trigger input, manual TRIG button, comparator, accent shunt, and VT2 buffer."""
    b.section_box("1. TRIGGER INPUT, MANUAL TRIG & ACCENT", 17.78, 17.78, 152.40, 154.94)

    # Upper branch: manual TRIG momentary switch SW2 -> differentiator -> diode-OR
    b.place(
        "SW2",
        35.56,
        40.64,
        ref_offset=(0.0, -5.08),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.power("+12V", 25.40, 33.02, angle=0)
    b.wire((25.40, 33.02), (25.40, 40.64), b.pin("SW2", "1"))

    b.place(
        "R32",
        50.80,
        40.64,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("SW2", "2"), b.pin("R32", "1"))

    b.place("R33", 59.69, 50.80, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 59.69, 58.42, angle=0)
    b.wire(b.pin("R32", "2"), (59.69, 40.64), b.pin("R33", "1"))
    b.wire(b.pin("R33", "2"), (59.69, 58.42))

    b.place(
        "C5B",
        68.58,
        40.64,
        angle=90,
        ref_offset=(0.0, -4.445),
        val_offset=(0.0, 4.445),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((59.69, 40.64), b.pin("C5B", "1"))

    b.place("VD10", 77.47, 50.80, angle=270, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 77.47, 58.42, angle=0)
    b.wire(b.pin("C5B", "2"), (77.47, 40.64), b.pin("VD10", "1"))
    b.wire(b.pin("VD10", "2"), (77.47, 58.42))

    b.place(
        "VD11",
        86.36,
        40.64,
        angle=180,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((77.47, 40.64), b.pin("VD11", "2"))

    # Middle branch: external TRIG jack XS1 -> differentiator -> U1D comparator -> VT2
    b.place(
        "XS1",
        27.94,
        76.20,
        angle=0,
        ref_offset=(-1.27, -7.62),
        val_offset=(-1.27, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    b.power("GND", 38.10, 68.58, angle=0)
    b.wire(b.pin("XS1", "S"), (35.56, 73.66), (35.56, 66.04), (38.10, 66.04), (38.10, 68.58))
    b.power("GND", 35.56, 86.36, angle=0)
    b.wire(b.pin("XS1", "TN"), (35.56, 78.74), (35.56, 86.36))

    b.place("R8", 45.72, 86.36, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 45.72, 93.98, angle=0)
    b.wire(b.pin("XS1", "T"), (45.72, 76.20), b.pin("R8", "1"))
    b.wire(b.pin("R8", "2"), (45.72, 93.98))

    b.place(
        "C5",
        54.61,
        76.20,
        angle=90,
        ref_offset=(0.0, -4.445),
        val_offset=(0.0, 4.445),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((45.72, 76.20), b.pin("C5", "1"))

    b.place("R10", 64.77, 86.36, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 64.77, 93.98, angle=0)
    b.wire(b.pin("C5", "2"), (64.77, 76.20), b.pin("R10", "1"))
    b.wire(b.pin("R10", "2"), (64.77, 93.98))

    b.place("VD9", 74.93, 86.36, angle=270, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 74.93, 93.98, angle=0)
    b.wire((64.77, 76.20), (74.93, 76.20), b.pin("VD9", "1"))
    b.wire(b.pin("VD9", "2"), (74.93, 93.98))

    b.place(
        "U1",
        101.60,
        76.20,
        unit=4,
        angle=0,
        ref_offset=(0.0, -7.62),
        val_offset=(0.0, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((74.93, 76.20), (86.36, 76.20), (86.36, 73.66), b.pin("U1", "12", unit=4))
    b.wire(b.pin("VD11", "1"), (91.44, 40.64), (91.44, 73.66))

    # Comparator threshold divider R11 (+12V) / R9 (GND), offset right of U1D text
    b.place("R11", 111.76, 97.79, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("+12V", 111.76, 91.44, angle=0)
    b.wire((111.76, 91.44), b.pin("R11", "1"))

    b.place("R9", 111.76, 110.49, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 111.76, 116.84, angle=0)
    b.wire(b.pin("R11", "2"), (111.76, 104.14), b.pin("R9", "1"))
    b.wire(b.pin("R9", "2"), (111.76, 116.84))
    b.wire((111.76, 104.14), (91.44, 104.14), (91.44, 78.74), b.pin("U1", "13", unit=4))

    b.wire(b.pin("U1", "14", unit=4), (111.76, 76.20))
    if getattr(b, "has_part", lambda _r: True)("TP1"):
        b.place("TP1", 111.76, 66.04, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
        b.wire(b.pin("TP1", "1"), (111.76, 76.20))

    b.place(
        "R13",
        118.11,
        76.20,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((111.76, 76.20), b.pin("R13", "1"))

    b.place(
        "R17",
        123.19,
        91.44,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 123.19, 99.06, angle=0)
    b.wire(b.pin("R13", "2"), (123.19, 76.20), b.pin("R17", "1"))
    b.wire(b.pin("R17", "2"), (123.19, 99.06))

    if getattr(b, "has_part", lambda _r: True)("VD13"):
        b.place(
            "VD13",
            133.35,
            96.52,
            angle=270,
            ref_offset=(2.54, -1.27),
            val_offset=(2.54, 1.27),
        )
        b.power("GND", 133.35, 104.14, angle=0)
        b.wire(b.pin("VD13", "1"), (125.73, 92.71))
        b.wire(b.pin("VD13", "2"), (133.35, 104.14))

    b.place(
        "VT2",
        130.81,
        76.20,
        angle=0,
        ref_offset=(-1.27, -7.62),
        val_offset=(-1.27, -5.08),
        ref_justify="right",
        val_justify="right",
    )
    b.power("+12V", 133.35, 66.04, angle=0)
    b.wire((123.19, 76.20), b.pin("VT2", "1"))
    b.wire(b.pin("VT2", "3"), (133.35, 66.04))

    b.wire(b.pin("VT2", "2"), (133.35, 81.28), (137.16, 81.28), (151.13, 81.28))
    if getattr(b, "has_part", lambda _r: True)("TP5"):
        b.place("TP5", 137.16, 71.12, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
        b.wire(b.pin("TP5", "1"), (137.16, 81.28))
    b.label("TRIG_PULSE", 151.13, 81.28, justify="right bottom")

    # Lower branch: ACC jack XS2 -> R34 (+12V norm) / R12 -> BAT54S VD3 -> PNP VT1 -> R16
    b.place(
        "XS2",
        27.94,
        134.62,
        mirror="x",
        ref_offset=(-1.27, -7.62),
        val_offset=(-1.27, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    b.place(
        "R34",
        44.45,
        121.92,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.power("+12V", 50.80, 114.30, angle=0)
    b.wire(b.pin("XS2", "TN"), (35.56, 132.08), (35.56, 121.92), b.pin("R34", "1"))
    b.wire(b.pin("R34", "2"), (50.80, 121.92), (50.80, 114.30))

    b.power("GND", 35.56, 144.78, angle=0)
    b.wire(b.pin("XS2", "S"), (35.56, 137.16), (35.56, 144.78))

    b.place(
        "R12",
        44.45,
        134.62,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("XS2", "T"), b.pin("R12", "1"))
    if acc_tip_label is not None:
        b.wire((38.10, 134.62), (38.10, 152.40), (72.39, 152.40))
        b.hierarchical_label(acc_tip_label, 72.39, 152.40, shape="output", angle=0, justify="left")

    b.place(
        "VD3",
        64.77,
        134.62,
        angle=90,
        ref_offset=(2.54, -7.62),
        val_offset=(2.54, -5.08),
        ref_justify="left",
        val_justify="left",
    )
    b.power("+12V", 64.77, 123.19, angle=0)
    b.power("GND", 64.77, 146.05, angle=0)
    b.wire(b.pin("VD3", "2"), (64.77, 123.19))
    b.wire(b.pin("VD3", "1"), (64.77, 146.05))
    b.wire(
        b.pin("R12", "2"),
        (50.80, 134.62),
        (50.80, 151.13),
        (69.85, 151.13),
        b.pin("VD3", "3"),
    )

    b.place("VT1", 81.28, 134.62, mirror="x", ref_offset=(3.81, 1.27), val_offset=(3.81, 3.81))
    b.power("GND", 83.82, 143.51, angle=0)
    b.wire(b.pin("VD3", "3"), b.pin("VT1", "1"))
    b.wire(b.pin("VT1", "3"), (83.82, 143.51))

    if getattr(b, "has_part", lambda _r: True)("VD14"):
        b.place(
            "VD14",
            96.52,
            129.54,
            angle=0,
            ref_offset=(0.0, -3.81),
            val_offset=(0.0, 3.81),
            ref_justify="center",
            val_justify="center",
        )
        b.place(
            "R16",
            111.76,
            129.54,
            angle=90,
            ref_offset=(0.0, -3.81),
            val_offset=(0.0, 3.81),
            ref_justify="center",
            val_justify="center",
        )
        b.wire(b.pin("VT1", "2"), b.pin("VD14", "1"))
        b.wire(b.pin("VD14", "2"), b.pin("R16", "1"))
        b.wire(b.pin("R16", "2"), (125.73, 129.54), (125.73, 76.20))
    else:
        b.place(
            "R16",
            97.79,
            129.54,
            angle=90,
            ref_offset=(0.0, -3.81),
            val_offset=(0.0, 3.81),
            ref_justify="center",
            val_justify="center",
        )
        b.wire(b.pin("VT1", "2"), b.pin("R16", "1"))
        b.wire(b.pin("R16", "2"), (125.73, 129.54), (125.73, 76.20))


def _place_zone_2_pitch_envelope(b: SchematicBuilder) -> None:
    """Zone 2: Pitch-sweep envelope, SWEEP range switch, Pitch CV clamp, and click transient."""
    b.section_box("2. PITCH-SWEEP ENVELOPE, SWEEP RANGE & CLICK", 157.48, 17.78, 276.86, 154.94)

    b.place(
        "VD4",
        175.26,
        45.72,
        angle=180,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((160.02, 45.72), b.pin("VD4", "2"))
    b.label("TRIG_PULSE", 160.02, 45.72, justify="left bottom")

    # PITCH_ENV_CAP bus across Y=45.72
    b.place(
        "C8A",
        184.15,
        60.96,
        angle=0,
        ref_offset=(-3.81, -1.27),
        val_offset=(-3.81, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 184.15, 68.58, angle=0)
    b.wire(b.pin("VD4", "1"), (184.15, 45.72), b.pin("C8A", "1"))
    b.wire(b.pin("C8A", "2"), (184.15, 68.58))

    b.place(
        "SW1",
        196.85,
        58.42,
        angle=180,
        ref_offset=(0.0, -6.35),
        val_offset=(0.0, 6.35),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((184.15, 45.72), (189.23, 45.72), (189.23, 55.88), b.pin("SW1", "3"))
    b.wire(b.pin("SW1", "1"), (189.23, 60.96), (189.23, 68.58), (184.15, 68.58))

    b.place("C8B", 205.74, 66.04, angle=0, ref_offset=(3.81, -1.27), val_offset=(3.81, 1.27))
    b.power("GND", 205.74, 73.66, angle=0)
    b.wire(b.pin("SW1", "2"), (205.74, 58.42), b.pin("C8B", "1"))
    b.wire(b.pin("C8B", "2"), (205.74, 73.66))

    # Discharge path R18 -> R5 (TUNE DECAY) -> VT3 (BC858B)
    b.place("R18", 217.17, 58.42, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.wire((189.23, 45.72), (217.17, 45.72), b.pin("R18", "1"))

    b.place("R5", 217.17, 76.20, angle=0, ref_offset=(5.08, -1.27), val_offset=(5.08, 1.27))
    b.text("TUNE DECAY", 222.25, 80.01, size=1.27, bold=True, justify="left")
    b.wire(b.pin("R18", "2"), b.pin("R5", "1"))
    b.wire(b.pin("R5", "2"), (220.98, 83.82), (217.17, 83.82))
    b.wire(b.pin("R5", "3"), (217.17, 83.82))
    r5_mp = b.pin("R5", "MP")
    b.power("GND", r5_mp[0], round(r5_mp[1] + 6.35, 4), angle=0)
    b.wire(r5_mp, (r5_mp[0], round(r5_mp[1] + 6.35, 4)))

    has_vd15 = getattr(b, "has_part", lambda _r: True)("VD15")
    if has_vd15:
        b.place(
            "VD15",
            217.17,
            91.44,
            angle=90,
            ref_offset=(2.54, -1.27),
            val_offset=(2.54, 1.27),
        )
        b.place(
            "VT3",
            214.63,
            104.14,
            mirror="x",
            ref_offset=(3.81, -1.27),
            val_offset=(3.81, 1.27),
        )
        b.power("GND", 217.17, 113.03, angle=0)
        b.wire((217.17, 83.82), b.pin("VD15", "2"))
        b.wire(b.pin("VD15", "1"), b.pin("VT3", "2"))
        b.wire(b.pin("VT3", "3"), (217.17, 113.03))
    else:
        b.place("VT3", 214.63, 96.52, mirror="x", ref_offset=(3.81, -1.27), val_offset=(3.81, 1.27))
        b.power("GND", 217.17, 105.41, angle=0)
        b.wire((217.17, 83.82), b.pin("VT3", "2"))
        b.wire(b.pin("VT3", "3"), (217.17, 105.41))

    # PITCH CV jack XS3 -> R20 -> BAT54S VD5 -> R3 -> VT3.B
    b.place(
        "XS3",
        167.64,
        132.08,
        angle=0,
        ref_offset=(-1.27, -7.62),
        val_offset=(-1.27, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    b.power("GND", 177.80, 124.46, angle=0)
    b.wire(
        b.pin("XS3", "S"),
        (175.26, 129.54),
        (175.26, 121.92),
        (177.80, 121.92),
        (177.80, 124.46),
    )
    b.power("GND", 175.26, 142.24, angle=0)
    b.wire(b.pin("XS3", "TN"), (175.26, 134.62), (175.26, 142.24))

    b.place(
        "R20",
        184.15,
        132.08,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("XS3", "T"), b.pin("R20", "1"))

    b.place(
        "VD5",
        200.66,
        132.08,
        angle=90,
        ref_offset=(2.54, -7.62),
        val_offset=(2.54, -5.08),
        ref_justify="left",
        val_justify="left",
    )
    b.power("+12V", 200.66, 120.65, angle=0)
    b.power("GND", 200.66, 143.51, angle=0)
    b.wire(b.pin("VD5", "2"), (200.66, 120.65))
    b.wire(b.pin("VD5", "1"), (200.66, 143.51))
    b.wire(
        b.pin("R20", "2"),
        (190.50, 132.08),
        (190.50, 148.59),
        (208.28, 148.59),
        (208.28, 132.08),
    )
    b.wire(b.pin("VD5", "3"), (208.28, 132.08))

    b.place("R3", 220.98, 135.89, mirror="x", ref_offset=(3.81, -3.81), val_offset=(3.81, 3.81))
    b.text("PITCH CV", 224.79, 142.24, size=1.27, bold=True, justify="left")
    b.power("GND", 220.98, 143.51, angle=0)
    b.wire((208.28, 132.08), b.pin("R3", "3"))
    b.wire(b.pin("R3", "1"), (220.98, 143.51))
    r3_mp = b.pin("R3", "MP")
    b.power("GND", r3_mp[0], 143.51, angle=0)
    b.wire(r3_mp, (r3_mp[0], 143.51))
    r3_bus_y = 118.11 if has_vd15 else 114.30
    vt3_b_y = 104.14 if has_vd15 else 96.52
    b.wire(
        b.pin("R3", "2"),
        (229.87, 135.89),
        (229.87, r3_bus_y),
        (208.28, r3_bus_y),
        (208.28, vt3_b_y),
        b.pin("VT3", "1"),
    )

    # Envelope follower VT4 -> TP4 + Click transient + VT5 pitch shunt
    b.place(
        "VT4",
        226.06,
        45.72,
        angle=0,
        ref_offset=(-1.27, -6.35),
        val_offset=(-1.27, -3.81),
        ref_justify="right",
        val_justify="right",
    )
    b.power("+12V", 228.60, 34.29, angle=0)
    b.wire((217.17, 45.72), b.pin("VT4", "1"))
    b.wire(b.pin("VT4", "3"), (228.60, 34.29))

    b.wire(b.pin("VT4", "2"), (228.60, 58.42), (237.49, 58.42))
    if getattr(b, "has_part", lambda _r: True)("TP4"):
        b.place("TP4", 237.49, 33.02, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
        b.wire(b.pin("TP4", "1"), (237.49, 40.64))

    # Click transient C9 -> VD6 -> R23 -> T_MID
    b.place(
        "C9",
        246.38,
        40.64,
        angle=90,
        ref_offset=(0.0, -4.445),
        val_offset=(0.0, 4.445),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((237.49, 58.42), (237.49, 40.64), b.pin("C9", "1"))

    b.place(
        "VD6",
        255.27,
        50.80,
        angle=90,
        ref_offset=(2.54, -1.27),
        val_offset=(2.54, 1.27),
        ref_justify="left",
        val_justify="left",
    )
    b.power("GND", 255.27, 58.42, angle=0)
    b.wire(b.pin("C9", "2"), (255.27, 40.64), b.pin("VD6", "2"))
    b.wire(b.pin("VD6", "1"), (255.27, 58.42))

    b.place(
        "R23",
        264.16,
        40.64,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((255.27, 40.64), b.pin("R23", "1"))
    b.wire(b.pin("R23", "2"), (274.32, 40.64))
    b.label("T_MID", 274.32, 40.64, justify="right bottom")

    # Pitch shunt R19 -> VT5 -> R24 -> R4 (TUNE DEPTH)
    b.place(
        "R19",
        242.57,
        71.12,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((228.60, 58.42), (228.60, 71.12), b.pin("R19", "1"))

    b.place("VT5", 259.08, 71.12, angle=0, ref_offset=(3.81, -1.27), val_offset=(3.81, 1.27))
    b.wire(b.pin("R19", "2"), b.pin("VT5", "1"))
    b.wire(b.pin("VT5", "3"), (261.62, 60.96), (274.32, 60.96))
    b.label("T_MID", 274.32, 60.96, justify="right bottom")

    b.place("R24", 261.62, 85.09, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.wire(b.pin("VT5", "2"), b.pin("R24", "1"))

    b.place(
        "R4",
        261.62,
        101.60,
        angle=0,
        ref_offset=(5.08, -1.27),
        val_offset=(5.08, 1.27),
        ref_justify="left",
        val_justify="left",
    )
    b.text("TUNE DEPTH", 259.08, 116.84, size=1.27, bold=True, justify="center")
    b.power("GND", 261.62, 109.22, angle=0)
    b.wire(b.pin("R24", "2"), (261.62, 93.98), b.pin("R4", "1"))
    b.wire(b.pin("R4", "2"), (265.43, 93.98), (261.62, 93.98))
    b.wire(b.pin("R4", "3"), (261.62, 109.22))
    r4_mp = b.pin("R4", "MP")
    b.power("GND", r4_mp[0], 109.22, angle=0)
    b.wire(r4_mp, (r4_mp[0], 109.22))


def _place_zone_3_resonator_decay(b: SchematicBuilder) -> None:
    """Zone 3: Bridged-T resonator tank (U1A) and inverting decay feedback loop (U1B)."""
    b.section_box("3. BRIDGED-T RESONATOR & DECAY FEEDBACK", 281.94, 17.78, 403.86, 154.94)

    # Upper half: Decay feedback inverter U1B
    b.place(
        "U1",
        358.14,
        58.42,
        unit=2,
        mirror="x",
        ref_offset=(0.0, 6.35),
        val_offset=(0.0, 8.89),
        ref_justify="center",
        val_justify="center",
    )
    b.power("GND", 346.71, 66.04, angle=0)
    b.wire(b.pin("U1", "5", unit=2), (346.71, 60.96), (346.71, 66.04))

    b.place(
        "R29",
        336.55,
        55.88,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((320.04, 55.88), b.pin("R29", "1"))
    b.label("RES_OUT", 320.04, 55.88, justify="left bottom")
    b.wire(b.pin("R29", "2"), b.pin("U1", "6", unit=2))

    b.place(
        "R30",
        358.14,
        44.45,
        angle=90,
        ref_offset=(0.0, -2.54),
        val_offset=(0.0, 2.54),
        ref_justify="center",
        val_justify="center",
    )
    b.place(
        "R1",
        358.14,
        31.75,
        angle=270,
        ref_offset=(-5.08, -3.81),
        val_offset=(5.08, -3.81),
        ref_justify="right",
        val_justify="left",
    )
    b.text("DECAY", 363.22, 24.13, size=1.27, bold=True, justify="left")
    b.wire((345.44, 55.88), (345.44, 31.75), b.pin("R1", "3"))
    b.wire(b.pin("R1", "2"), (351.79, 35.56), (351.79, 31.75))
    b.wire((345.44, 44.45), b.pin("R30", "1"))
    r1_mp = b.pin("R1", "MP")
    b.power("GND", r1_mp[0], round(r1_mp[1] - 2.54, 4), angle=180)
    b.wire(r1_mp, (r1_mp[0], round(r1_mp[1] - 2.54, 4)))

    b.wire(b.pin("U1", "7", unit=2), (370.84, 58.42), (370.84, 31.75), b.pin("R1", "1"))
    b.wire(b.pin("R30", "2"), (370.84, 44.45))

    b.wire((370.84, 58.42), (375.92, 58.42))
    if getattr(b, "has_part", lambda _r: True)("TP3"):
        b.place("TP3", 375.92, 50.80, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
        b.wire(b.pin("TP3", "1"), (375.92, 58.42))

    b.place(
        "R28",
        386.08,
        58.42,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((375.92, 58.42), b.pin("R28", "1"))
    b.wire(b.pin("R28", "2"), (400.05, 58.42))
    b.label("T_MID", 400.05, 58.42, justify="right bottom")

    # Lower half: Trigger excitation divider + Bridged-T resonator U1A
    b.place(
        "R21",
        304.80,
        118.11,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((285.75, 118.11), b.pin("R21", "1"))
    b.label("TRIG_PULSE", 285.75, 118.11, justify="left bottom")

    b.place(
        "R22",
        314.96,
        128.27,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 314.96, 135.89, angle=0)
    b.wire(b.pin("R21", "2"), (314.96, 118.11), b.pin("R22", "1"))
    b.wire(b.pin("R22", "2"), (314.96, 135.89))

    b.place(
        "U1",
        358.14,
        115.57,
        unit=1,
        mirror="x",
        ref_offset=(0.0, 6.35),
        val_offset=(0.0, 8.89),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((314.96, 118.11), b.pin("U1", "3", unit=1))

    b.place(
        "C10",
        332.74,
        96.52,
        angle=90,
        ref_offset=(0.0, -4.445),
        val_offset=(0.0, 4.445),
        ref_justify="center",
        val_justify="center",
    )
    b.place(
        "C11",
        358.14,
        96.52,
        angle=90,
        ref_offset=(0.0, -4.445),
        val_offset=(0.0, 4.445),
        ref_justify="center",
        val_justify="center",
    )
    b.place(
        "R25",
        358.14,
        76.20,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )

    b.wire(b.pin("C10", "1"), (323.85, 96.52), (323.85, 76.20), b.pin("R25", "1"))
    b.wire((323.85, 96.52), (323.85, 113.03), b.pin("U1", "2", unit=1))

    b.wire(b.pin("U1", "1", unit=1), (375.92, 115.57), (375.92, 76.20), b.pin("R25", "2"))
    b.wire(b.pin("C11", "2"), (375.92, 96.52))

    b.wire((375.92, 115.57), (386.08, 115.57), (400.05, 115.57))
    if getattr(b, "has_part", lambda _r: True)("TP2"):
        b.place("TP2", 386.08, 107.95, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
        b.wire(b.pin("TP2", "1"), (386.08, 115.57))
    b.label("RES_OUT", 400.05, 115.57, justify="right bottom")

    # T_MID node between C10.2 and C11.1 -> T_MID label stub + PITCH pot R2 + R27
    b.wire(b.pin("C10", "2"), b.pin("C11", "1"))
    b.wire((345.44, 96.52), (345.44, 86.36), (336.55, 86.36))
    b.label("T_MID", 336.55, 86.36, justify="left bottom")

    b.place(
        "R2",
        337.82,
        129.54,
        angle=0,
        ref_offset=(5.08, -1.27),
        val_offset=(5.08, 1.27),
        ref_justify="left",
        val_justify="left",
    )
    b.text("PITCH", 342.90, 133.35, size=1.27, bold=True, justify="left")
    b.wire((342.90, 96.52), (342.90, 123.19), (337.82, 123.19), b.pin("R2", "1"))
    b.wire(b.pin("R2", "2"), (341.63, 123.19), (337.82, 123.19))
    r2_mp = b.pin("R2", "MP")
    b.power("GND", r2_mp[0], round(r2_mp[1] + 6.35, 4), angle=0)
    b.wire(r2_mp, (r2_mp[0], round(r2_mp[1] + 6.35, 4)))

    b.place("R27", 337.82, 142.24, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 337.82, 149.86, angle=0)
    b.wire(b.pin("R2", "3"), b.pin("R27", "1"))
    b.wire(b.pin("R27", "2"), (337.82, 149.86))


def _place_zone_4_tone_distortion(
    b: SchematicBuilder,
    *,
    audio_out_label: str | None = None,
) -> None:
    """Zone 4: Passive RC tone filter, soft-clipping overdrive (U1C), and OUT jack."""
    b.section_box("4. TONE LPF, SOFT-CLIP OVERDRIVE & OUTPUT", 266.70, 160.02, 403.86, 241.30)

    b.place(
        "R6",
        288.29,
        213.36,
        angle=90,
        ref_offset=(0.0, -8.89),
        val_offset=(0.0, -6.35),
        ref_justify="center",
        val_justify="center",
    )
    b.text("TONE", 288.29, 200.66, size=1.27, bold=True, justify="center")
    b.wire((270.51, 213.36), b.pin("R6", "1"))
    b.label("RES_OUT", 270.51, 213.36, justify="left bottom")
    r6_mp = b.pin("R6", "MP")
    b.power("GND", r6_mp[0], round(r6_mp[1] + 5.08, 4), angle=0)
    b.wire(r6_mp, (r6_mp[0], round(r6_mp[1] + 5.08, 4)))

    b.place(
        "C12",
        300.99,
        226.06,
        angle=0,
        ref_offset=(-3.81, -1.27),
        val_offset=(-3.81, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 300.99, 233.68, angle=0)
    b.wire(b.pin("R6", "3"), (300.99, 213.36), b.pin("C12", "1"))
    b.wire(b.pin("R6", "2"), (281.94, 209.55), (281.94, 213.36))
    b.wire(b.pin("C12", "2"), (300.99, 233.68))

    b.place(
        "U1",
        325.12,
        210.82,
        unit=3,
        mirror="x",
        ref_offset=(0.0, 6.35),
        val_offset=(0.0, 8.89),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((300.99, 213.36), b.pin("U1", "10", unit=3))

    b.place("R31", 309.88, 226.06, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 309.88, 233.68, angle=0)
    b.wire(b.pin("R31", "1"), (309.88, 208.28), b.pin("U1", "9", unit=3))
    b.wire(b.pin("R31", "2"), (309.88, 233.68))

    # Feedback network above U1C
    b.place("VD7", 327.66, 199.39, angle=180, ref_offset=(6.35, -1.27), val_offset=(6.35, 1.27))
    b.place("VD8", 327.66, 193.04, angle=0, ref_offset=(6.35, -1.27), val_offset=(6.35, 1.27))
    b.place("C13", 327.66, 186.69, angle=90, ref_offset=(6.35, -1.27), val_offset=(6.35, 1.27))
    b.place(
        "R7",
        327.66,
        173.99,
        angle=90,
        ref_offset=(-6.35, -1.27),
        val_offset=(-6.35, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.text("DISTORTION", 327.66, 167.64, size=1.27, bold=True, justify="center")
    r7_mp = b.pin("R7", "MP")
    b.power("GND", 320.04, 179.07, angle=0)
    b.wire(r7_mp, (320.04, 179.07))

    b.wire((313.69, 208.28), (313.69, 173.99), b.pin("R7", "1"))
    b.wire((313.69, 186.69), b.pin("C13", "1"))
    b.wire((313.69, 193.04), b.pin("VD8", "1"))
    b.wire((313.69, 199.39), b.pin("VD7", "2"))

    b.wire(b.pin("U1", "8", unit=3), (346.71, 210.82), (346.71, 173.99), b.pin("R7", "3"))
    b.wire(b.pin("R7", "2"), (335.28, 170.18), (335.28, 173.99))
    b.wire(b.pin("C13", "2"), (346.71, 186.69))
    b.wire(b.pin("VD8", "2"), (346.71, 193.04))
    b.wire(b.pin("VD7", "1"), (346.71, 199.39))

    # Output TP6 -> R26 -> XS4
    b.wire((346.71, 210.82), (351.79, 210.82))
    if getattr(b, "has_part", lambda _r: True)("TP6"):
        b.place("TP6", 351.79, 203.20, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
        b.wire(b.pin("TP6", "1"), (351.79, 210.82))
    if audio_out_label is not None:
        b.wire((351.79, 210.82), (351.79, 231.14), (359.41, 231.14))
        b.hierarchical_label(
            audio_out_label, 359.41, 231.14, shape="output", angle=0, justify="left"
        )

    b.place(
        "R26",
        361.95,
        210.82,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((351.79, 210.82), b.pin("R26", "1"))

    b.place(
        "XS4",
        386.08,
        210.82,
        angle=180,
        ref_offset=(1.27, -7.62),
        val_offset=(1.27, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("R26", "2"), b.pin("XS4", "T"))
    b.no_connect(b.pin("XS4", "TN"))
    b.power("GND", 377.19, 220.98, angle=0)
    b.wire(b.pin("XS4", "S"), (377.19, 213.36), (377.19, 220.98))


def _place_zone_5_power_supply(b: SchematicBuilder) -> None:
    """Zone 5: +-12V Eurorack power header, reverse protection, decoupling, U1E, and rail TPs."""
    b.section_box("5. POWER SUPPLY, DECOUPLING & RAIL TEST POINTS", 17.78, 160.02, 154.94, 276.86)

    b.place(
        "J_PWR",
        30.48,
        203.20,
        mirror="x",
        ref_offset=(0.0, -17.78),
        val_offset=(0.0, -15.24),
        ref_justify="center",
        val_justify="center",
    )

    # +12V entry PWR_IN_POS (pins 9, 10)
    b.wire(
        b.pin("J_PWR", "9"), (25.40, 190.50), (44.45, 190.50), (44.45, 198.12), b.pin("J_PWR", "10")
    )

    # GND pins (3..8)
    b.wire(b.pin("J_PWR", "7"), (21.59, 200.66), (21.59, 228.60))
    b.wire(b.pin("J_PWR", "5"), (21.59, 203.20))
    b.wire(b.pin("J_PWR", "3"), (21.59, 205.74))
    b.wire(b.pin("J_PWR", "8"), (41.91, 200.66), (41.91, 223.52), (21.59, 223.52))
    b.wire(b.pin("J_PWR", "6"), (41.91, 203.20))
    b.wire(b.pin("J_PWR", "4"), (41.91, 205.74))
    b.power("GND", 21.59, 228.60, angle=0)

    # -12V entry PWR_IN_NEG (pins 1, 2)
    b.wire(b.pin("J_PWR", "1"), (25.40, 215.90), (38.10, 215.90), b.pin("J_PWR", "2"))
    b.wire((38.10, 215.90), (38.10, 232.41))

    # +12V rail: VD1 -> R14 -> C1, C3, U1E.4, C6, +12V (with PWR_FLAG)
    b.place(
        "VD1",
        54.61,
        185.42,
        angle=180,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((44.45, 190.50), (44.45, 185.42), b.pin("VD1", "2"))

    b.place(
        "R14",
        69.85,
        185.42,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("VD1", "1"), b.pin("R14", "1"))

    b.place(
        "C1",
        83.82,
        195.58,
        angle=0,
        ref_offset=(-3.81, -1.27),
        val_offset=(-3.81, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 83.82, 203.20, angle=0)
    b.wire(b.pin("R14", "2"), (83.82, 185.42), b.pin("C1", "1"))
    b.wire(b.pin("C1", "2"), (83.82, 203.20))

    b.place("C3", 96.52, 195.58, angle=0, ref_offset=(3.81, -1.27), val_offset=(3.81, 1.27))
    b.power("GND", 96.52, 203.20, angle=0)
    b.wire((83.82, 185.42), (96.52, 185.42), b.pin("C3", "1"))
    b.wire(b.pin("C3", "2"), (96.52, 203.20))

    b.place(
        "U1", 116.84, 210.82, unit=5, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27)
    )
    b.wire((96.52, 185.42), (114.30, 185.42), b.pin("U1", "4", unit=5))

    b.place("C6", 129.54, 195.58, angle=0, ref_offset=(3.81, -1.27), val_offset=(3.81, 1.27))
    b.power("GND", 129.54, 203.20, angle=0)
    b.wire((114.30, 185.42), (129.54, 185.42), b.pin("C6", "1"))
    b.wire(b.pin("C6", "2"), (129.54, 203.20))

    b.power("+12V", 144.78, 177.80, angle=0, pwr_flag=True, pwr_flag_offset=(5.08, 0.0))
    b.wire((129.54, 185.42), (144.78, 185.42), (144.78, 177.80))

    # -12V rail: VD2 -> R15 -> C2, C4, U1E.11, C7, -12V (with PWR_FLAG)
    b.place(
        "VD2",
        54.61,
        232.41,
        angle=0,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((38.10, 232.41), b.pin("VD2", "1"))

    b.place(
        "R15",
        69.85,
        232.41,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("VD2", "2"), b.pin("R15", "1"))

    b.place(
        "C2",
        83.82,
        222.25,
        angle=0,
        ref_offset=(-3.81, -1.27),
        val_offset=(-3.81, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 83.82, 214.63, angle=180)
    b.wire(b.pin("R15", "2"), (83.82, 232.41), b.pin("C2", "2"))
    b.wire(b.pin("C2", "1"), (83.82, 214.63))

    b.place("C4", 96.52, 222.25, angle=180, ref_offset=(3.81, -1.27), val_offset=(3.81, 1.27))
    b.power("GND", 96.52, 214.63, angle=180)
    b.wire((83.82, 232.41), (96.52, 232.41), b.pin("C4", "1"))
    b.wire(b.pin("C4", "2"), (96.52, 214.63))

    b.wire((96.52, 232.41), (114.30, 232.41), b.pin("U1", "11", unit=5))

    b.place("C7", 129.54, 222.25, angle=180, ref_offset=(3.81, -1.27), val_offset=(3.81, 1.27))
    b.power("GND", 129.54, 214.63, angle=180)
    b.wire((114.30, 232.41), (129.54, 232.41), b.pin("C7", "1"))
    b.wire(b.pin("C7", "2"), (129.54, 214.63))

    b.power("-12V", 144.78, 240.03, angle=180, pwr_flag=True, pwr_flag_offset=(5.08, 0.0))
    b.wire((129.54, 232.41), (144.78, 232.41), (144.78, 240.03))

    # Rail test points + GND PWR_FLAG
    b.place("TP_P12", 35.56, 261.62, angle=180, ref_offset=(2.54, 1.27), val_offset=(2.54, 3.81))
    b.power("+12V", 35.56, 254.00, angle=0)
    b.wire((35.56, 254.00), b.pin("TP_P12", "1"))

    b.place("TP_N12", 60.96, 256.54, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
    b.power("-12V", 60.96, 264.16, angle=180)
    b.wire(b.pin("TP_N12", "1"), (60.96, 264.16))

    b.place("TP_GND", 86.36, 256.54, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
    b.power("GND", 86.36, 264.16, angle=0, pwr_flag=True, pwr_flag_offset=(5.08, 0.0))
    b.wire(b.pin("TP_GND", "1"), (86.36, 264.16))


def _place_zone_6_led_indicator(b: SchematicBuilder) -> None:
    """Zone 6: Pre-buffered 2-BJT high-side Trigger/Accent LED indicator."""
    b.section_box("6. BUFFERED TRIGGER / ACCENT LED", 160.02, 160.02, 261.62, 276.86)

    b.place(
        "R35",
        176.53,
        223.52,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((163.83, 223.52), b.pin("R35", "1"))
    b.label("TRIG_PULSE", 163.83, 223.52, justify="left bottom")

    b.place(
        "VT7",
        190.50,
        223.52,
        angle=0,
        ref_offset=(3.81, -1.27),
        val_offset=(3.81, 1.27),
    )
    b.wire(b.pin("R35", "2"), b.pin("VT7", "1"))

    b.place("R39", 193.04, 236.22, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 193.04, 243.84, angle=0)
    b.wire(b.pin("VT7", "2"), b.pin("R39", "1"))
    b.wire(b.pin("R39", "2"), (193.04, 243.84))

    b.place("R40", 193.04, 200.66, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("+12V", 193.04, 191.77, angle=0)
    b.wire((193.04, 191.77), b.pin("R40", "1"))
    b.wire(b.pin("R40", "2"), b.pin("VT7", "3"))

    b.place(
        "VD12",
        204.47,
        213.36,
        angle=0,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((193.04, 213.36), b.pin("VD12", "1"))

    b.place(
        "C14",
        215.90,
        200.66,
        angle=0,
        ref_offset=(-3.81, -1.27),
        val_offset=(-3.81, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("+12V", 215.90, 191.77, angle=0)
    b.wire((215.90, 191.77), b.pin("C14", "1"))
    b.wire(b.pin("VD12", "2"), (215.90, 213.36), b.pin("C14", "2"))

    b.place("R36", 227.33, 200.66, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("+12V", 227.33, 191.77, angle=0)
    b.wire((227.33, 191.77), b.pin("R36", "1"))
    b.wire((215.90, 213.36), (227.33, 213.36), b.pin("R36", "2"))

    b.place(
        "VT6",
        241.30,
        213.36,
        mirror="x",
        ref_offset=(3.81, -1.27),
        val_offset=(3.81, 1.27),
    )
    b.wire((227.33, 213.36), b.pin("VT6", "1"))

    b.place("R37", 243.84, 200.66, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("+12V", 243.84, 191.77, angle=0)
    b.wire((243.84, 191.77), b.pin("R37", "1"))
    b.wire(b.pin("R37", "2"), b.pin("VT6", "2"))

    b.place("R38", 243.84, 228.60, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.wire(b.pin("VT6", "3"), b.pin("R38", "1"))

    b.place("D_TRIG", 243.84, 243.84, angle=90, ref_offset=(3.81, -1.27), val_offset=(3.81, 1.27))
    b.power("GND", 243.84, 252.73, angle=0)
    b.wire(b.pin("R38", "2"), b.pin("D_TRIG", "2"))
    b.wire(b.pin("D_TRIG", "1"), (243.84, 252.73))


def build_kick_drum_schematic(out_dir: Path, base_name: str = "kick_drum") -> Path:
    """Build and verify the single-sheet A3 KiCad 10 schematic for Kick Drum."""
    parts_meta = load_skidl_parts_metadata()
    if not parts_meta:
        parts_meta = load_netlist_parts_metadata(out_dir / f"{base_name}.net")

    b = SchematicBuilder(
        project_name=base_name,
        parts_meta=parts_meta,
        paper="A3",
        title="Konstruct-8 Kick Drum",
        date="2026-12-03",
        rev="v1.0",
        company="Konstruct-8 Rebuild",
        comments={
            1: "Modernized Moritz Klein x Erica Synths EDU DIY Kick Drum (EDUKICK2 v2.0)",
            2: "Single TL074H | SWEEP toggle | Manual TRIG | Buffered LED | BAT54S clamps",
        },
    )

    _place_zone_1_trigger_accent(b)
    _place_zone_2_pitch_envelope(b)
    _place_zone_3_resonator_decay(b)
    _place_zone_4_tone_distortion(b)
    _place_zone_5_power_supply(b)
    _place_zone_6_led_indicator(b)

    sch_path = out_dir / f"{base_name}.kicad_sch"
    b.write(sch_path)
    return sch_path


if __name__ == "__main__":
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))
    from shared.circuits.env import configure_kicad_env

    configure_kicad_env()
    kicad_dir = Path(__file__).resolve().parent / "kicad"
    sch = build_kick_drum_schematic(kicad_dir, "kick_drum")
    verify_schematic(sch, kicad_dir / "kick_drum.net")

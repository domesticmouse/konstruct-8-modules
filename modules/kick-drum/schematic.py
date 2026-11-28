"""Single-sheet A3 KiCad 10 schematic generator for the Kick Drum Standalone module.

Follows the visual style and left-to-right analog signal flow of the EDU DIY Kick Drum
reference schematic (`schematics/kick-drum.pdf` / `EDUKICK2.sch` v2.0) while accurately
rendering all 90 components and 48 nets of `modules/kick-drum/circuit.py`.
"""

from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
_SKILL_SCRIPTS = _REPO_ROOT / ".agents" / "skills" / "kicad-schematic-layout" / "scripts"
if str(_SKILL_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SKILL_SCRIPTS))

from sch_builder import (  # noqa: E402
    PartMetadata,
    SchematicBuilder,
    load_netlist_parts_metadata,
    load_skidl_parts_metadata,
    verify_schematic,
)


def build_kick_drum_schematic(
    parts_meta: dict[str, PartMetadata],
    *,
    project_name: str = "kick_drum",
) -> SchematicBuilder:
    """Construct the complete A3 single-sheet Kick Drum schematic."""
    sb = SchematicBuilder(
        project_name,
        parts_meta,
        paper="A3",
        title="KONSTRUCT-8 KICK DRUM",
        date="2026-11-28",
        rev="v1.0",
        company="github.com/domesticmouse/konstruct-8-rebuild",
        comments={
            1: (
                "Modernized rebuild of Moritz Klein x Erica Synths EDU DIY Kick Drum"
                " (EDUKICK2.sch v2.0)"
            ),
            2: "12 HP Eurorack Standalone Module | TL074H + BJT Pitch-Sweep + Bridged-T Resonator",
        },
    )

    # =========================================================================
    # ZONE 1: Trigger Input, Manual TRIG Button, Comparator (U1D), Accent (VT1)
    # =========================================================================
    # External TRIG input -> differentiator -> U1D.12
    sb.place(
        "XS1",
        25.4,
        132.08,
        angle=0,
        ref_offset=(0, -7.62),
        val_offset=(0, -5.08),
        ref_justify="center",
        val_justify="center",
    )
    sb.place("R8", 38.1, 142.24, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    sb.place(
        "C5",
        48.26,
        132.08,
        angle=90,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place("R10", 58.42, 142.24, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    sb.place("VD9", 68.58, 142.24, angle=270, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))

    # Manual TRIG push-button + dedicated differentiator + OR diode into TRIG_DIFF
    sb.place(
        "SW2",
        38.1,
        104.14,
        angle=0,
        ref_offset=(0, -6.35),
        val_offset=(0, -3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place(
        "R32",
        50.8,
        104.14,
        angle=90,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place(
        "R33",
        58.42,
        114.3,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    sb.place(
        "C5B",
        68.58,
        104.14,
        angle=90,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place(
        "VD10",
        76.2,
        114.3,
        angle=270,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    sb.place(
        "VD11",
        83.82,
        104.14,
        angle=180,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )

    # Comparator U1D (pins 13 -, 12 +, 14 OUT) + threshold divider R9/R11
    sb.place(
        "U1",
        101.6,
        129.54,
        mirror="x",
        unit=4,
        ref_offset=(-2.54, 7.62),
        val_offset=(-2.54, 10.16),
        ref_justify="center",
        val_justify="center",
    )
    sb.place(
        "R9",
        83.82,
        119.38,
        angle=270,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place(
        "R11",
        104.14,
        119.38,
        angle=270,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place(
        "TP1",
        114.3,
        134.62,
        angle=180,
        ref_offset=(0, 5.08),
        val_offset=(0, 7.62),
        ref_justify="center",
        val_justify="center",
    )

    # Accent input & PNP shunt VT1 -> Trigger follower VT2
    sb.place(
        "XS2",
        63.5,
        175.26,
        angle=0,
        ref_offset=(0, -7.62),
        val_offset=(0, -5.08),
        ref_justify="center",
        val_justify="center",
    )
    sb.place("R34", 76.2, 185.42, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    sb.place(
        "R12",
        86.36,
        175.26,
        angle=90,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place(
        "VD3",
        104.14,
        175.26,
        angle=90,
        ref_offset=(-5.08, -5.08),
        val_offset=(-5.08, -2.54),
        ref_justify="right",
        val_justify="right",
    )
    sb.place("VT1", 121.92, 175.26, mirror="x", ref_offset=(5.08, -1.27), val_offset=(5.08, 1.27))
    sb.place(
        "R16",
        124.46,
        154.94,
        angle=180,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    sb.place(
        "R13",
        121.92,
        129.54,
        angle=90,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place("R17", 132.08, 152.4, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    sb.place("VT2", 142.24, 139.7, angle=0, ref_offset=(5.08, -1.27), val_offset=(5.08, 1.27))
    sb.place(
        "TP5",
        154.94,
        157.48,
        angle=180,
        ref_offset=(0, 5.08),
        val_offset=(0, 7.62),
        ref_justify="center",
        val_justify="center",
    )

    # Wire Zone 1
    sb.wire(sb.pin("XS1", "T"), sb.pin("C5", 1))
    sb.wire(sb.pin("R8", 1), (38.1, 132.08))
    sb.power("GND", 38.1, 149.86)
    sb.wire(sb.pin("R8", 2), (38.1, 149.86))
    sb.wire_hv(sb.pin("XS1", "S"), (33.02, 134.62))
    sb.wire(sb.pin("XS1", "TN"), (33.02, 134.62))
    sb.power("GND", 33.02, 139.7)
    sb.wire((33.02, 134.62), (33.02, 139.7))

    sb.wire(sb.pin("C5", 2), sb.pin("U1", 12, unit=4))
    sb.wire(sb.pin("R10", 1), (58.42, 132.08))
    sb.power("GND", 58.42, 149.86)
    sb.wire(sb.pin("R10", 2), (58.42, 149.86))
    sb.wire(sb.pin("VD9", "K"), (68.58, 132.08))
    sb.power("GND", 68.58, 149.86)
    sb.wire(sb.pin("VD9", "A"), (68.58, 149.86))

    sb.power("+12V", 27.94, 101.6)
    sb.wire((27.94, 101.6), (27.94, 104.14), sb.pin("SW2", 1))
    sb.wire(sb.pin("SW2", 2), sb.pin("R32", 1))
    sb.wire(sb.pin("R32", 2), sb.pin("C5B", 1))
    sb.wire(sb.pin("R33", 1), (58.42, 104.14))
    sb.power("GND", 58.42, 121.92)
    sb.wire(sb.pin("R33", 2), (58.42, 121.92))
    sb.wire(sb.pin("C5B", 2), sb.pin("VD11", "A"))
    sb.wire(sb.pin("VD10", "K"), (76.2, 104.14))
    sb.power("GND", 76.2, 121.92)
    sb.wire(sb.pin("VD10", "A"), (76.2, 121.92))
    sb.wire_hv(sb.pin("VD11", "K"), (88.9, 132.08))

    # Threshold divider R9 / R11 -> U1D.13
    sb.wire(sb.pin("R9", 2), (80.01, 121.92), (76.2, 121.92))
    sb.wire(sb.pin("R9", 1), sb.pin("R11", 2))
    sb.power("+12V", 111.76, 116.84)
    sb.wire(sb.pin("R11", 1), (111.76, 119.38), (111.76, 116.84))
    sb.wire((93.98, 119.38), (93.98, 127.0))

    # U1D output -> TP1, R13 -> TRIG_LEVEL
    sb.wire(sb.pin("U1", 14, unit=4), sb.pin("R13", 1))
    sb.wire(sb.pin("TP1", 1), (114.3, 129.54))
    sb.wire(sb.pin("R13", 2), (132.08, 129.54), (132.08, 139.7), sb.pin("VT2", "B"))
    sb.wire(sb.pin("R17", 1), (132.08, 139.7))
    sb.power("GND", 132.08, 160.02)
    sb.wire(sb.pin("R17", 2), (132.08, 160.02))

    # Accent XS2 -> R12 -> VD3 -> VT1 -> R16 -> TRIG_LEVEL
    sb.wire(sb.pin("XS2", "S"), (71.12, 172.72), (71.12, 162.56), (76.2, 162.56), (76.2, 165.1))
    sb.power("GND", 76.2, 165.1)
    sb.wire(sb.pin("XS2", "TN"), (76.2, 177.8), sb.pin("R34", 1))
    sb.power("+12V", 76.2, 193.04, angle=180)
    sb.wire(sb.pin("R34", 2), (76.2, 193.04))
    sb.wire(sb.pin("XS2", "T"), sb.pin("R12", 1))
    sb.wire(
        sb.pin("R12", 2),
        (93.98, 175.26),
        (93.98, 185.42),
        (114.3, 185.42),
        (114.3, 175.26),
        sb.pin("VT1", "B"),
    )
    sb.wire(sb.pin("VD3", "COM"), (114.3, 175.26))
    sb.power("+12V", 104.14, 162.56)
    sb.wire(sb.pin("VD3", "K"), (104.14, 162.56))
    sb.power("GND", 104.14, 190.5)
    sb.wire(sb.pin("VD3", "A"), (104.14, 190.5))
    sb.wire_vh(sb.pin("VT1", "E"), sb.pin("R16", 1))
    sb.wire_vh(sb.pin("R16", 2), (132.08, 139.7))
    sb.power("GND", 124.46, 185.42)
    sb.wire(sb.pin("VT1", "C"), (124.46, 185.42))

    # VT2 collector & emitter -> TRIG_PULSE bus (Y = 152.4)
    sb.power("+12V", 144.78, 129.54)
    sb.wire(sb.pin("VT2", "C"), (144.78, 129.54))
    sb.wire(sb.pin("VT2", "E"), (144.78, 152.4), (246.38, 152.4))
    sb.wire(sb.pin("TP5", 1), (154.94, 152.4))

    # =========================================================================
    # ZONE 2: Pitch-Sweep Envelope, SWEEP Switch, PITCH CV, Click & Shunt
    # =========================================================================
    sb.place(
        "VD4",
        154.94,
        53.34,
        angle=180,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place("C8A", 165.1, 66.04, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    sb.place(
        "SW1",
        180.34,
        66.04,
        angle=180,
        ref_offset=(0, -7.62),
        val_offset=(0, -5.08),
        ref_justify="center",
        val_justify="center",
    )
    sb.place("C8B", 187.96, 73.66, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))

    sb.place("R18", 198.12, 63.5, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    sb.place("R5", 198.12, 78.74, angle=0, ref_offset=(6.35, -1.27), val_offset=(6.35, 1.27))
    sb.place(
        "VT3",
        200.66,
        99.06,
        angle=180,
        ref_offset=(-5.08, -1.27),
        val_offset=(-5.08, 1.27),
        ref_justify="right",
        val_justify="right",
    )

    # PITCH CV attenuator R3, BAT54S clamp VD5, R20, XS3 (placed below R4 for clean clearance)
    sb.place("R3", 213.36, 99.06, angle=180, ref_offset=(5.08, -5.08), val_offset=(5.08, -2.54))
    sb.place(
        "VD5",
        228.6,
        119.38,
        angle=90,
        ref_offset=(-5.08, 2.54),
        val_offset=(-5.08, 5.08),
        ref_justify="right",
        val_justify="right",
    )
    sb.place(
        "R20",
        241.3,
        119.38,
        angle=270,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place(
        "XS3",
        254.0,
        119.38,
        mirror="y",
        ref_offset=(0, -7.62),
        val_offset=(0, -5.08),
        ref_justify="center",
        val_justify="center",
    )

    # Envelope buffer VT4 + TP4 + Click (C9, VD6, R23) + Pitch Shunt (R19, VT5, R24, R4)
    sb.place("VT4", 215.9, 53.34, angle=0, ref_offset=(5.08, -1.27), val_offset=(5.08, 1.27))
    sb.place(
        "TP4",
        223.52,
        68.58,
        angle=180,
        ref_offset=(0, 5.08),
        val_offset=(0, 7.62),
        ref_justify="center",
        val_justify="center",
    )

    sb.place(
        "C9",
        231.14,
        35.56,
        angle=90,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place("VD6", 241.3, 45.72, angle=90, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    sb.place(
        "R23",
        254.0,
        35.56,
        angle=90,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )

    sb.place(
        "R19",
        238.76,
        63.5,
        angle=90,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place(
        "VT5",
        254.0,
        63.5,
        angle=0,
        ref_offset=(-3.81, 3.81),
        val_offset=(-3.81, 6.35),
        ref_justify="right",
        val_justify="right",
    )
    sb.place("R24", 256.54, 76.2, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    sb.place(
        "R4",
        256.54,
        91.44,
        angle=0,
        ref_offset=(-5.08, -1.27),
        val_offset=(-5.08, 1.27),
        ref_justify="right",
        val_justify="right",
    )

    # Wire Zone 2
    sb.wire((149.86, 152.4), (149.86, 53.34), sb.pin("VD4", "A"))
    sb.wire(sb.pin("VD4", "K"), (165.1, 53.34), sb.pin("VT4", "B"))
    sb.wire(sb.pin("C8A", 1), (165.1, 53.34))
    sb.power("GND", 165.1, 73.66)
    sb.wire(sb.pin("C8A", 2), (165.1, 73.66))

    # SWEEP toggle SW1 + C8B
    sb.wire(sb.pin("SW1", 3), (175.26, 53.34))
    sb.power("GND", 175.26, 73.66)
    sb.wire(sb.pin("SW1", 1), (175.26, 73.66))
    sb.wire_hv(sb.pin("SW1", 2), sb.pin("C8B", 1))
    sb.power("GND", 187.96, 81.28)
    sb.wire(sb.pin("C8B", 2), (187.96, 81.28))

    # R18 -> R5 -> VT3 -> GND
    sb.wire(sb.pin("R18", 1), (198.12, 53.34))
    sb.wire(sb.pin("R18", 2), sb.pin("R5", 1))
    sb.wire(sb.pin("R5", 2), (201.93, 82.55), (198.12, 82.55))
    sb.wire(sb.pin("R5", 3), sb.pin("VT3", "E"))
    sb.power("GND", 198.12, 109.22)
    sb.wire(sb.pin("VT3", "C"), (198.12, 109.22))

    # PITCH CV path
    sb.wire(sb.pin("VT3", "B"), (209.55, 99.06))
    sb.power("GND", 213.36, 109.22)
    sb.wire(sb.pin("R3", 1), (213.36, 109.22))
    sb.wire_hv(sb.pin("R3", 3), sb.pin("VD5", "COM"))
    sb.wire(sb.pin("VD5", "COM"), sb.pin("R20", 2))
    sb.power("+12V", 228.6, 109.22)
    sb.wire(sb.pin("VD5", "K"), (228.6, 109.22))
    sb.power("GND", 228.6, 129.54)
    sb.wire(sb.pin("VD5", "A"), (228.6, 129.54))
    sb.wire(sb.pin("R20", 1), sb.pin("XS3", "T"))
    sb.wire_hv(sb.pin("XS3", "S"), (251.46, 121.92))
    sb.wire(sb.pin("XS3", "TN"), (251.46, 121.92))
    sb.power("GND", 251.46, 129.54)
    sb.wire((251.46, 121.92), (251.46, 129.54))

    # VT4 -> TP4, Click branch, Pitch Shunt branch
    sb.power("+12V", 218.44, 43.18)
    sb.wire(sb.pin("VT4", "C"), (218.44, 43.18))
    sb.wire(sb.pin("VT4", "E"), (218.44, 63.5), sb.pin("R19", 1))
    sb.wire(sb.pin("TP4", 1), (223.52, 63.5))
    sb.wire((218.44, 63.5), (223.52, 63.5), (223.52, 35.56), sb.pin("C9", 1))
    sb.wire(sb.pin("C9", 2), sb.pin("R23", 1))
    sb.wire(sb.pin("VD6", "A"), (241.3, 35.56))
    sb.power("GND", 241.3, 53.34)
    sb.wire(sb.pin("VD6", "K"), (241.3, 53.34))
    sb.wire(sb.pin("R23", 2), (284.48, 35.56))

    # VT5 -> R24 -> R4 -> GND
    sb.wire(sb.pin("R19", 2), sb.pin("VT5", "B"))
    sb.wire(sb.pin("VT5", "C"), (256.54, 53.34), (284.48, 53.34))
    sb.wire(sb.pin("VT5", "E"), sb.pin("R24", 1))
    sb.wire(sb.pin("R24", 2), sb.pin("R4", 1))
    sb.wire(sb.pin("R4", 2), (260.35, 87.63), (256.54, 87.63))
    sb.power("GND", 256.54, 99.06)
    sb.wire(sb.pin("R4", 3), (256.54, 99.06))

    # =========================================================================
    # ZONE 3: Bridged-T Resonator (U1A) & External Decay Feedback Loop (U1B)
    # =========================================================================
    sb.place(
        "R21",
        251.46,
        152.4,
        angle=90,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place("R22", 261.62, 162.56, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    sb.place(
        "U1",
        279.4,
        149.86,
        mirror="x",
        unit=1,
        ref_offset=(-1.27, 7.62),
        val_offset=(-1.27, 10.16),
        ref_justify="center",
        val_justify="center",
    )

    sb.place(
        "R25",
        284.48,
        129.54,
        angle=90,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place(
        "C10",
        274.32,
        58.42,
        angle=90,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place(
        "C11",
        294.64,
        58.42,
        angle=90,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place("R2", 284.48, 76.2, angle=0, ref_offset=(6.35, -1.27), val_offset=(6.35, 1.27))
    sb.place("R27", 284.48, 91.44, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    sb.place(
        "TP2",
        309.88,
        154.94,
        angle=180,
        ref_offset=(0, 5.08),
        val_offset=(0, 7.62),
        ref_justify="center",
        val_justify="center",
    )

    # Decay Inverter U1B + R29, R30, R1, TP3, R28
    sb.place(
        "R29",
        317.5,
        86.36,
        angle=90,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place(
        "U1",
        335.28,
        88.9,
        mirror="x",
        unit=2,
        ref_offset=(-1.27, 7.62),
        val_offset=(-1.27, 10.16),
        ref_justify="center",
        val_justify="center",
    )
    sb.place(
        "R30",
        337.82,
        68.58,
        angle=90,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place(
        "R1",
        337.82,
        53.34,
        angle=270,
        ref_offset=(-2.54, -3.81),
        val_offset=(2.54, -3.81),
        ref_justify="right",
        val_justify="left",
    )
    sb.place("TP3", 349.25, 33.02, angle=0, ref_offset=(2.54, -2.54), val_offset=(2.54, 0))
    sb.place(
        "R28",
        322.58,
        35.56,
        angle=270,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )

    # Wire Zone 3
    sb.wire(sb.pin("R21", 1), (246.38, 152.4))
    sb.wire(sb.pin("R21", 2), sb.pin("U1", 3, unit=1))
    sb.wire(sb.pin("R22", 1), (261.62, 152.4))
    sb.power("GND", 261.62, 170.18)
    sb.wire(sb.pin("R22", 2), (261.62, 170.18))

    # Bridged-T resonator nodes
    sb.wire(sb.pin("U1", 2, unit=1), (264.16, 147.32), (264.16, 58.42), sb.pin("C10", 1))
    sb.wire((264.16, 129.54), sb.pin("R25", 1))
    sb.wire(sb.pin("R25", 2), (304.8, 129.54))
    sb.wire(sb.pin("U1", 1, unit=1), (304.8, 149.86), (304.8, 58.42), sb.pin("C11", 2))
    sb.wire(sb.pin("TP2", 1), (309.88, 149.86))
    sb.wire((304.8, 149.86), (314.96, 149.86))

    # T_MID junction column at X = 284.48
    sb.wire(sb.pin("C10", 2), sb.pin("C11", 1))
    sb.wire((284.48, 35.56), (284.48, 58.42), sb.pin("R2", 1))
    sb.wire(sb.pin("R2", 2), (288.29, 72.39), (284.48, 72.39))
    sb.wire(sb.pin("R2", 3), sb.pin("R27", 1))
    sb.power("GND", 284.48, 99.06)
    sb.wire(sb.pin("R27", 2), (284.48, 99.06))

    # Decay Inverter U1B loop
    sb.wire((304.8, 86.36), sb.pin("R29", 1))
    sb.wire(sb.pin("R29", 2), sb.pin("U1", 6, unit=2))
    sb.power("GND", 322.58, 96.52)
    sb.wire(sb.pin("U1", 5, unit=2), (322.58, 91.44), (322.58, 96.52))
    sb.wire((325.12, 86.36), (325.12, 53.34), sb.pin("R1", 3))
    sb.wire((325.12, 68.58), sb.pin("R30", 1))
    sb.wire(sb.pin("R1", 2), (334.01, 57.15), sb.pin("R1", 3))
    sb.wire(sb.pin("R30", 2), (349.25, 68.58))
    sb.wire(sb.pin("R1", 1), (349.25, 53.34))
    sb.wire(sb.pin("U1", 7, unit=2), (349.25, 88.9), (349.25, 35.56), sb.pin("R28", 1))
    sb.wire(sb.pin("TP3", 1), (349.25, 35.56))
    sb.wire(sb.pin("R28", 2), (284.48, 35.56))

    # =========================================================================
    # ZONE 4: Tone LPF, Soft-Clip Overdrive (U1C), and Output (XS4)
    # =========================================================================
    sb.place(
        "R6",
        318.77,
        152.4,
        angle=90,
        ref_offset=(-1.27, 3.81),
        val_offset=(1.27, 3.81),
        ref_justify="right",
        val_justify="left",
    )
    sb.place("C12", 330.2, 162.56, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    sb.place(
        "U1",
        358.14,
        149.86,
        mirror="x",
        unit=3,
        ref_offset=(-1.27, 7.62),
        val_offset=(-1.27, 10.16),
        ref_justify="center",
        val_justify="center",
    )

    # Distortion feedback stack above U1C
    sb.place(
        "R31",
        335.28,
        134.62,
        angle=270,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place(
        "VD7",
        358.14,
        134.62,
        angle=180,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place(
        "VD8",
        358.14,
        124.46,
        angle=0,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place(
        "C13",
        358.14,
        114.3,
        angle=90,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place(
        "R7",
        358.14,
        102.87,
        angle=90,
        ref_offset=(-1.27, -6.35),
        val_offset=(1.27, -6.35),
        ref_justify="right",
        val_justify="left",
    )

    sb.place(
        "TP6",
        373.38,
        154.94,
        angle=180,
        ref_offset=(0, 5.08),
        val_offset=(0, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    sb.place(
        "R26",
        381.0,
        149.86,
        angle=90,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place(
        "XS4",
        393.7,
        149.86,
        mirror="y",
        ref_offset=(0, -7.62),
        val_offset=(0, -5.08),
        ref_justify="center",
        val_justify="center",
    )

    # Wire Zone 4
    sb.wire((314.96, 149.86), (314.96, 152.4), sb.pin("R6", 1))
    sb.wire(sb.pin("R6", 3), (330.2, 152.4), sb.pin("U1", 10, unit=3))
    sb.wire(sb.pin("R6", 2), (318.77, 148.59), (322.58, 148.59), (322.58, 152.4))
    sb.wire(sb.pin("C12", 1), (330.2, 152.4))
    sb.power("GND", 330.2, 170.18)
    sb.wire(sb.pin("C12", 2), (330.2, 170.18))

    # U1C feedback stack
    sb.power("GND", 327.66, 138.43)
    sb.wire((327.66, 138.43), (327.66, 134.62), sb.pin("R31", 2))
    sb.wire(sb.pin("R31", 1), (345.44, 134.62))
    sb.wire(sb.pin("U1", 9, unit=3), (345.44, 147.32), (345.44, 102.87), sb.pin("R7", 1))
    sb.wire((345.44, 134.62), sb.pin("VD7", "A"))
    sb.wire((345.44, 124.46), sb.pin("VD8", "K"))
    sb.wire((345.44, 114.3), sb.pin("C13", 1))

    sb.wire(sb.pin("U1", 8, unit=3), (370.84, 149.86), (370.84, 102.87), sb.pin("R7", 3))
    sb.wire(sb.pin("R7", 2), (358.14, 99.06), (361.95, 99.06), (361.95, 102.87))
    sb.wire((370.84, 134.62), sb.pin("VD7", "K"))
    sb.wire((370.84, 124.46), sb.pin("VD8", "A"))
    sb.wire((370.84, 114.3), sb.pin("C13", 2))
    sb.wire((370.84, 149.86), sb.pin("R26", 1))
    sb.wire(sb.pin("TP6", 1), (373.38, 149.86))
    sb.wire(sb.pin("R26", 2), sb.pin("XS4", "T"))
    sb.wire_hv(sb.pin("XS4", "S"), (391.16, 152.4))
    sb.power("GND", 391.16, 160.02)
    sb.wire((391.16, 152.4), (391.16, 160.02))
    sb.no_connect(sb.pin("XS4", "TN"))

    # =========================================================================
    # ZONE 5: Power Supply Entry (J_PWR), Decoupling, U1E Power, Rail Test Points
    # =========================================================================
    sb.place(
        "J_PWR",
        38.1,
        241.3,
        mirror="x",
        ref_offset=(0, -15.24),
        val_offset=(0, -12.7),
        ref_justify="center",
        val_justify="center",
    )
    sb.place(
        "VD1",
        58.42,
        233.68,
        angle=180,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place(
        "R14",
        73.66,
        233.68,
        angle=90,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place(
        "C1",
        91.44,
        241.3,
        angle=0,
        ref_offset=(-3.81, -1.27),
        val_offset=(-3.81, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    sb.place("C3", 104.14, 241.3, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))

    sb.place(
        "VD2",
        58.42,
        261.62,
        angle=0,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place(
        "R15",
        73.66,
        261.62,
        angle=90,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place(
        "C2",
        91.44,
        254.0,
        angle=0,
        ref_offset=(-3.81, -1.27),
        val_offset=(-3.81, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    sb.place("C4", 104.14, 254.0, angle=180, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))

    sb.place("TP_P12", 121.92, 231.14, angle=0, ref_offset=(2.54, -2.54), val_offset=(2.54, 0))
    sb.place("TP_GND", 121.92, 245.11, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
    sb.place("TP_N12", 121.92, 264.16, angle=180, ref_offset=(2.54, 1.27), val_offset=(2.54, 3.81))

    # Op-amp U1E power unit + local decoupling caps C6, C7
    sb.place("C6", 147.32, 241.3, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    sb.place("C7", 147.32, 254.0, angle=180, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    sb.place(
        "U1", 170.18, 247.65, angle=0, unit=5, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27)
    )

    # Wire Zone 5
    # J_PWR +12V (pins 9, 10 at top)
    sb.wire(
        sb.pin("J_PWR", 9),
        (29.21, 236.22),
        (29.21, 231.14),
        (49.53, 231.14),
        (49.53, 236.22),
        sb.pin("J_PWR", 10),
    )
    sb.wire((49.53, 233.68), sb.pin("VD1", "A"))
    sb.wire(sb.pin("VD1", "K"), sb.pin("R14", 1))
    sb.wire(sb.pin("R14", 2), (83.82, 233.68), (121.92, 233.68))
    sb.wire((91.44, 233.68), sb.pin("C1", 1))
    sb.wire((104.14, 233.68), sb.pin("C3", 1))
    sb.wire((121.92, 233.68), sb.pin("TP_P12", 1))
    sb.power("+12V", 114.3, 228.6, pwr_flag=True)
    sb.wire((114.3, 228.6), (114.3, 233.68))

    # J_PWR -12V (pins 1, 2 at bottom)
    sb.wire(
        sb.pin("J_PWR", 1),
        (29.21, 246.38),
        (29.21, 264.16),
        (49.53, 264.16),
        (49.53, 246.38),
        sb.pin("J_PWR", 2),
    )
    sb.wire((49.53, 261.62), sb.pin("VD2", "K"))
    sb.wire(sb.pin("VD2", "A"), sb.pin("R15", 1))
    sb.wire(sb.pin("R15", 2), (83.82, 261.62), (121.92, 261.62))
    sb.wire((91.44, 261.62), sb.pin("C2", 2))
    sb.wire((104.14, 261.62), sb.pin("C4", 1))
    sb.wire((121.92, 261.62), sb.pin("TP_N12", 1))
    sb.power("-12V", 114.3, 266.7, angle=180, pwr_flag=True)
    sb.wire((114.3, 266.7), (114.3, 261.62))

    # J_PWR GND (pins 3..8 in middle)
    sb.wire(sb.pin("J_PWR", 3), (30.48, 243.84), (30.48, 238.76), sb.pin("J_PWR", 7))
    sb.wire(sb.pin("J_PWR", 5), (30.48, 241.3))
    sb.wire(sb.pin("J_PWR", 4), (48.26, 243.84), (48.26, 238.76), sb.pin("J_PWR", 8))
    sb.wire(sb.pin("J_PWR", 6), (48.26, 241.3))
    sb.wire((30.48, 243.84), (30.48, 248.92), (48.26, 248.92), (48.26, 243.84))
    sb.wire((48.26, 247.65), (121.92, 247.65))
    sb.wire((91.44, 247.65), sb.pin("C1", 2))
    sb.wire((91.44, 247.65), sb.pin("C2", 1))
    sb.wire((104.14, 247.65), sb.pin("C3", 2))
    sb.wire((104.14, 247.65), sb.pin("C4", 2))
    sb.wire((121.92, 247.65), sb.pin("TP_GND", 1))
    sb.power("GND", 132.08, 250.19, pwr_flag=True)
    sb.wire((121.92, 247.65), (132.08, 247.65), (132.08, 250.19))

    # U1E + C6, C7 local decoupling
    sb.power("+12V", 147.32, 232.41)
    sb.wire((147.32, 232.41), sb.pin("C6", 1))
    sb.power("GND", 140.97, 252.73)
    sb.wire((140.97, 252.73), (140.97, 247.65), (147.32, 247.65), sb.pin("C6", 2))
    sb.wire((147.32, 247.65), sb.pin("C7", 2))
    sb.power("-12V", 147.32, 262.89, angle=180)
    sb.wire(sb.pin("C7", 1), (147.32, 262.89))

    sb.power("+12V", 167.64, 236.22)
    sb.wire(sb.pin("U1", 4, unit=5), (167.64, 236.22))
    sb.power("-12V", 167.64, 259.08, angle=180)
    sb.wire(sb.pin("U1", 11, unit=5), (167.64, 259.08))

    # =========================================================================
    # ZONE 6: Buffered Trigger / Accent LED Indicator
    # =========================================================================
    sb.place(
        "R35",
        210.82,
        228.6,
        angle=90,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place(
        "VD12",
        226.06,
        228.6,
        angle=180,
        ref_offset=(0, -3.81),
        val_offset=(0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    sb.place("C14", 236.22, 238.76, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    sb.place("R36", 246.38, 238.76, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    sb.place("VT6", 261.62, 228.6, angle=0, ref_offset=(5.08, -1.27), val_offset=(5.08, 1.27))
    sb.place("R37", 264.16, 241.3, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    sb.place("D_TRIG", 264.16, 213.36, angle=90, ref_offset=(3.81, -1.27), val_offset=(3.81, 1.27))
    sb.place("R38", 264.16, 198.12, angle=180, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))

    # Wire Zone 6
    sb.wire((200.66, 152.4), (200.66, 228.6), sb.pin("R35", 1))
    sb.wire(sb.pin("R35", 2), sb.pin("VD12", "A"))
    sb.wire(sb.pin("VD12", "K"), sb.pin("VT6", "B"))
    sb.wire(sb.pin("C14", 1), (236.22, 228.6))
    sb.power("GND", 236.22, 246.38)
    sb.wire(sb.pin("C14", 2), (236.22, 246.38))
    sb.wire(sb.pin("R36", 1), (246.38, 228.6))
    sb.power("GND", 246.38, 246.38)
    sb.wire(sb.pin("R36", 2), (246.38, 246.38))
    sb.wire(sb.pin("VT6", "E"), sb.pin("R37", 1))
    sb.power("GND", 264.16, 248.92)
    sb.wire(sb.pin("R37", 2), (264.16, 248.92))
    sb.wire(sb.pin("VT6", "C"), sb.pin("D_TRIG", "K"))
    sb.wire(sb.pin("D_TRIG", "A"), sb.pin("R38", 1))
    sb.power("+12V", 264.16, 190.5)
    sb.wire(sb.pin("R38", 2), (264.16, 190.5))

    # Section headings & panel control labels
    sb.text("TRIGGER & ACCENT", 24.13, 91.44, size=1.778, bold=True)
    sb.text("PITCH-SWEEP ENVELOPE & PITCH CV", 152.4, 24.13, size=1.778, bold=True)
    sb.text("BRIDGED-T RESONATOR & DECAY", 269.24, 24.13, size=1.778, bold=True)
    sb.text("TONE & OVERDRIVE", 335.28, 177.8, size=1.778, bold=True)
    sb.text("POWER ENTRY", 24.13, 218.44, size=1.778, bold=True)
    sb.text("TRIG LED", 205.74, 218.44, size=1.778, bold=True)

    # Panel potentiometer function labels (matching reference schematic style)
    sb.text("DECAY", 337.82, 46.99, size=1.27, justify="center")
    sb.text("PITCH", 290.83, 80.01, size=1.27)
    sb.text("PITCH CV", 218.44, 99.06, size=1.27)
    sb.text("TUNE DEPTH", 251.46, 95.25, size=1.27, justify="right")
    sb.text("TUNE DECAY", 204.47, 82.55, size=1.27)
    sb.text("TONE", 318.77, 158.75, size=1.27, justify="center")
    sb.text("DISTORTION", 358.14, 93.98, size=1.27, justify="center")

    return sb


def generate_kick_drum_schematic(out_dir: str | Path, base_name: str = "kick_drum") -> Path:
    """Generate the single-sheet A3 KiCad 10 `.kicad_sch` for Kick Drum and verify it."""
    target_dir = Path(out_dir).resolve()
    net_path = target_dir / f"{base_name}.net"
    parts_meta = (
        load_netlist_parts_metadata(net_path) if net_path.exists() else load_skidl_parts_metadata()
    )
    sb = build_kick_drum_schematic(parts_meta, project_name=base_name)
    sch_path = sb.write(target_dir / f"{base_name}.kicad_sch")
    if net_path.exists():
        verify_schematic(sch_path, net_path)
    return sch_path


if __name__ == "__main__":
    module_dir = Path(__file__).resolve().parent
    kicad_dir = module_dir / "kicad"
    generate_kick_drum_schematic(kicad_dir, "kick_drum")

"""Deterministic KiCad 10 single-sheet A3 schematic generator for Output Mixer 2."""

from __future__ import annotations

import sys
from collections.abc import Sequence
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


def _place_zone_1_inputs(
    b: SchematicBuilder,
    *,
    in_norm_labels: Sequence[str] | None = None,
) -> None:
    """Zone 1: Channels 1-4 (XS1-XS4, R1-R8, R14-R21) and Return FX (XS7, R9, R13)."""
    b.section_box(
        "1. INPUTS 1-4, RETURN FX & LEVEL / SEND POTS",
        15.24,
        15.24,
        142.24,
        165.10,
    )

    ch_rows = (
        (1, 34.29, "XS1", "R1", "R14", "R5", "R18"),
        (2, 60.96, "XS2", "R2", "R15", "R6", "R19"),
        (3, 87.63, "XS3", "R3", "R16", "R7", "R20"),
        (4, 114.30, "XS4", "R4", "R17", "R8", "R21"),
    )
    for ch, sy, xs_ref, r_lvl_ref, r_main_ref, r_snd_ref, r_send_ref in ch_rows:
        b.place(
            xs_ref,
            24.13,
            sy,
            angle=0,
            ref_offset=(-1.27, -7.62),
            val_offset=(-1.27, 7.62),
            ref_justify="center",
            val_justify="center",
        )
        # S=(29.21, sy-2.54), T=(29.21, sy), TN=(29.21, sy+2.54)
        b.power("GND", 33.02, round(sy - 5.08, 4), angle=180)
        b.wire(b.pin(xs_ref, "S"), (33.02, round(sy - 2.54, 4)), (33.02, round(sy - 5.08, 4)))
        if in_norm_labels is None:
            b.power("GND", 33.02, round(sy + 5.08, 4), angle=0)
            b.wire(b.pin(xs_ref, "TN"), (33.02, round(sy + 2.54, 4)), (33.02, round(sy + 5.08, 4)))
        else:
            b.wire(
                b.pin(xs_ref, "TN"),
                (33.02, round(sy + 2.54, 4)),
                (33.02, round(sy + 11.43, 4)),
                (26.67, round(sy + 11.43, 4)),
            )
            b.hierarchical_label(
                in_norm_labels[ch - 1],
                26.67,
                round(sy + 11.43, 4),
                shape="input",
                angle=180,
                justify="right",
            )

        # Level pot (mirror="x": 3=CW top at sy, 1=CCW bot at sy+7.62, 2=W right)
        pot_y = round(sy + 3.81, 4)
        b.place(
            r_lvl_ref,
            49.53,
            pot_y,
            mirror="x",
            ref_offset=(5.08, -5.08),
            val_offset=(5.08, -2.54),
            ref_justify="left",
            val_justify="left",
        )
        b.text(f"LVL {ch}", 54.61, round(pot_y - 7.62, 4), size=1.27, bold=True, justify="left")
        b.wire(b.pin(xs_ref, "T"), b.pin(r_lvl_ref, "3"))
        b.power("GND", 49.53, round(sy + 11.43, 4), angle=0)
        b.wire(b.pin(r_lvl_ref, "1"), (49.53, round(sy + 11.43, 4)))
        r_lvl_mp = b.pin(r_lvl_ref, "MP")
        b.power("GND", r_lvl_mp[0], round(sy + 11.43, 4), angle=0)
        b.wire(r_lvl_mp, (r_lvl_mp[0], round(sy + 11.43, 4)))

        b.place(
            r_main_ref,
            64.77,
            pot_y,
            angle=90,
            ref_offset=(0.0, 3.175),
            val_offset=(0.0, 5.715),
            ref_justify="center",
            val_justify="center",
        )
        b.wire(b.pin(r_lvl_ref, "2"), b.pin(r_main_ref, "1"))
        b.wire(b.pin(r_main_ref, "2"), (82.55, pot_y))
        b.label("MAIN_SUM", 82.55, pot_y, justify="right bottom")

        # Send pot (mirror="x": 3=CW top at sy, 1=CCW bot at sy+7.62, 2=W right)
        b.place(
            r_snd_ref,
            96.52,
            pot_y,
            mirror="x",
            ref_offset=(5.08, -5.08),
            val_offset=(5.08, -2.54),
            ref_justify="left",
            val_justify="left",
        )
        b.text(f"SEND {ch}", 101.60, round(pot_y - 7.62, 4), size=1.27, bold=True, justify="left")
        b.wire(b.pin(r_lvl_ref, "3"), b.pin(r_snd_ref, "3"))
        b.power("GND", 96.52, round(sy + 11.43, 4), angle=0)
        b.wire(b.pin(r_snd_ref, "1"), (96.52, round(sy + 11.43, 4)))
        r_snd_mp = b.pin(r_snd_ref, "MP")
        b.power("GND", r_snd_mp[0], round(sy + 11.43, 4), angle=0)
        b.wire(r_snd_mp, (r_snd_mp[0], round(sy + 11.43, 4)))

        b.place(
            r_send_ref,
            111.76,
            pot_y,
            angle=90,
            ref_offset=(0.0, 3.175),
            val_offset=(0.0, 5.715),
            ref_justify="center",
            val_justify="center",
        )
        b.wire(b.pin(r_snd_ref, "2"), b.pin(r_send_ref, "1"))
        b.wire(b.pin(r_send_ref, "2"), (129.54, pot_y))
        b.label("SEND_SUM", 129.54, pot_y, justify="right bottom")

    # Return FX row (XS7 -> R9 -> R13 -> MAIN_SUM)
    ret_y = 140.97
    ret_pot_y = round(ret_y + 3.81, 4)
    b.place(
        "XS7",
        24.13,
        ret_y,
        angle=0,
        ref_offset=(-1.27, -7.62),
        val_offset=(-1.27, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    b.power("GND", 33.02, round(ret_y - 5.08, 4), angle=180)
    b.wire(b.pin("XS7", "S"), (33.02, round(ret_y - 2.54, 4)), (33.02, round(ret_y - 5.08, 4)))
    b.power("GND", 33.02, round(ret_y + 5.08, 4), angle=0)
    b.wire(b.pin("XS7", "TN"), (33.02, round(ret_y + 2.54, 4)), (33.02, round(ret_y + 5.08, 4)))

    b.place(
        "R9",
        49.53,
        ret_pot_y,
        mirror="x",
        ref_offset=(5.08, -5.08),
        val_offset=(5.08, -2.54),
        ref_justify="left",
        val_justify="left",
    )
    b.text("RETURN", 54.61, round(ret_pot_y - 7.62, 4), size=1.27, bold=True, justify="left")
    b.wire(b.pin("XS7", "T"), b.pin("R9", "3"))
    b.power("GND", 49.53, round(ret_y + 11.43, 4), angle=0)
    b.wire(b.pin("R9", "1"), (49.53, round(ret_y + 11.43, 4)))
    r9_mp = b.pin("R9", "MP")
    b.power("GND", r9_mp[0], round(ret_y + 11.43, 4), angle=0)
    b.wire(r9_mp, (r9_mp[0], round(ret_y + 11.43, 4)))

    b.place(
        "R13",
        64.77,
        ret_pot_y,
        angle=90,
        ref_offset=(0.0, 3.175),
        val_offset=(0.0, 5.715),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("R9", "2"), b.pin("R13", "1"))
    b.wire(b.pin("R13", "2"), (82.55, ret_pot_y))
    b.label("MAIN_SUM", 82.55, ret_pot_y, justify="right bottom")


def _place_zone_2_summers_aux(b: SchematicBuilder) -> None:
    """Zone 2: Main 5-Ch Summer (U1A, TP1) and Pre-Fader Aux Send (U1B, U1C, TP_SEND, XS6)."""
    b.section_box(
        "2. MAIN 5-CH SUMMER & PRE-FADER AUX SEND",
        147.32,
        15.24,
        281.94,
        165.10,
    )

    # Top: Main 5-Ch Inverting Summer U1A (unit=1, -2 top, +3 bot, out 1)
    b.place(
        "U1",
        187.96,
        52.07,
        unit=1,
        mirror="x",
        ref_offset=(0.0, 6.35),
        val_offset=(0.0, 8.89),
        ref_justify="center",
        val_justify="center",
    )
    b.label("MAIN_SUM", 156.21, 49.53, justify="left bottom")
    b.wire((156.21, 49.53), b.pin("U1", "2", unit=1))
    b.power("GND", 175.26, 62.23, angle=0)
    b.wire(b.pin("U1", "3", unit=1), (175.26, 54.61), (175.26, 62.23))

    b.place(
        "R22",
        187.96,
        34.29,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((175.26, 49.53), (175.26, 34.29), b.pin("R22", "1"))
    b.wire(b.pin("R22", "2"), (200.66, 34.29), (200.66, 52.07), b.pin("U1", "1", unit=1))

    b.wire((200.66, 52.07), (209.55, 52.07), (226.06, 52.07))
    if getattr(b, "has_part", lambda _r: True)("TP1"):
        b.place(
            "TP1",
            209.55,
            44.45,
            angle=0,
            ref_offset=(2.54, -2.54),
            val_offset=(2.54, 0.0),
        )
        b.wire((209.55, 52.07), b.pin("TP1", "1"))
    b.label("DRIVE_CCW", 226.06, 52.07, justify="right bottom")

    # Bottom: Pre-Fader Aux Send (U1B -> R25 -> U1C -> TP_SEND -> R29 -> XS6)
    b.place(
        "U1",
        177.80,
        120.65,
        unit=2,
        mirror="x",
        ref_offset=(0.0, 6.35),
        val_offset=(0.0, 8.89),
        ref_justify="center",
        val_justify="center",
    )
    b.label("SEND_SUM", 154.94, 118.11, justify="left bottom")
    b.wire((154.94, 118.11), b.pin("U1", "6", unit=2))
    b.power("GND", 165.10, 130.81, angle=0)
    b.wire(b.pin("U1", "5", unit=2), (165.10, 123.19), (165.10, 130.81))

    b.place(
        "R23",
        177.80,
        102.87,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((165.10, 118.11), (165.10, 102.87), b.pin("R23", "1"))
    b.wire(b.pin("R23", "2"), (189.23, 102.87), (189.23, 120.65), b.pin("U1", "7", unit=2))

    b.place(
        "R25",
        198.12,
        118.11,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((189.23, 120.65), (191.77, 120.65), (191.77, 118.11), b.pin("R25", "1"))

    b.place(
        "U1",
        219.71,
        120.65,
        unit=3,
        mirror="x",
        ref_offset=(0.0, 6.35),
        val_offset=(0.0, 8.89),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("R25", "2"), b.pin("U1", "9", unit=3))
    b.power("GND", 207.01, 130.81, angle=0)
    b.wire(b.pin("U1", "10", unit=3), (207.01, 123.19), (207.01, 130.81))

    b.place(
        "R26",
        219.71,
        102.87,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((207.01, 118.11), (207.01, 102.87), b.pin("R26", "1"))
    b.wire(b.pin("R26", "2"), (231.14, 102.87), (231.14, 120.65), b.pin("U1", "8", unit=3))

    b.wire((231.14, 120.65), (236.22, 120.65))
    if getattr(b, "has_part", lambda _r: True)("TP_SEND"):
        b.place(
            "TP_SEND",
            236.22,
            113.03,
            angle=0,
            ref_offset=(2.54, -2.54),
            val_offset=(2.54, 0.0),
        )
        b.wire((236.22, 120.65), b.pin("TP_SEND", "1"))

    b.place(
        "R29",
        248.92,
        120.65,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((236.22, 120.65), b.pin("R29", "1"))

    b.place(
        "XS6",
        267.97,
        120.65,
        mirror="y",
        ref_offset=(1.27, -7.62),
        val_offset=(1.27, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    # mirror="y": S=(-5.08,-2.54) top, T=(-5.08,0) mid, TN=(-5.08,2.54) bot
    b.wire(b.pin("R29", "2"), b.pin("XS6", "T"))
    b.power("GND", 262.89, 111.76, angle=180)
    b.wire(b.pin("XS6", "S"), (262.89, 111.76))
    b.no_connect(b.pin("XS6", "TN"))


def _place_zone_3_overdrive(b: SchematicBuilder) -> None:
    """Zone 3: Parallel Diode Overdrive (R24, VD3/VD4, U1D, TP2), DRIVE (R10), U2D."""
    b.section_box(
        "3. PARALLEL DIODE OVERDRIVE, DRIVE CROSSFADER & BUFFER",
        287.02,
        15.24,
        406.40,
        120.65,
    )

    b.label("DRIVE_CCW", 290.83, 40.64, justify="left bottom")
    b.place(
        "R24",
        304.80,
        40.64,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((290.83, 40.64), b.pin("R24", "1"))

    # Anti-parallel clipping diodes VD3 (A top, K bot) & VD4 (K top, A bot)
    b.place(
        "VD3",
        312.42,
        54.61,
        angle=90,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.place(
        "VD4",
        321.31,
        54.61,
        angle=270,
        ref_offset=(2.54, -1.27),
        val_offset=(2.54, 1.27),
        ref_justify="left",
        val_justify="left",
    )
    b.wire(b.pin("R24", "2"), (312.42, 40.64), b.pin("VD3", "2"))
    b.wire((312.42, 40.64), (321.31, 40.64), b.pin("VD4", "1"))
    b.power("GND", 316.23, 63.50, angle=0)
    b.wire(b.pin("VD3", "1"), (312.42, 60.96), (316.23, 60.96), (316.23, 63.50))
    b.wire(b.pin("VD4", "2"), (321.31, 60.96), (316.23, 60.96))

    # Non-inverting 7.67x makeup amplifier U1D (+12 top, -13 bot, out 14)
    b.place(
        "U1",
        339.09,
        43.18,
        unit=4,
        angle=0,
        ref_offset=(0.0, -6.35),
        val_offset=(0.0, -8.89),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((321.31, 40.64), b.pin("U1", "12", unit=4))

    b.place(
        "R28",
        339.09,
        59.69,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.place(
        "R27",
        327.66,
        69.85,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 327.66, 77.47, angle=0)
    b.wire(b.pin("U1", "13", unit=4), (327.66, 45.72), (327.66, 59.69), b.pin("R28", "1"))
    b.wire((327.66, 59.69), b.pin("R27", "1"))
    b.wire(b.pin("R27", "2"), (327.66, 77.47))
    b.wire(b.pin("R28", "2"), (350.52, 59.69), (350.52, 43.18), b.pin("U1", "14", unit=4))

    b.wire((350.52, 43.18), (355.60, 43.18))
    if getattr(b, "has_part", lambda _r: True)("TP2"):
        b.place(
            "TP2",
            355.60,
            35.56,
            angle=0,
            ref_offset=(2.54, -2.54),
            val_offset=(2.54, 0.0),
        )
        b.wire((355.60, 43.18), b.pin("TP2", "1"))

    # DRIVE pot R10 (mirror="x": 3=CW top, 1=CCW bot, 2=W right) -> U2D buffer
    b.place(
        "R10",
        345.44,
        93.98,
        mirror="x",
        ref_offset=(5.08, -5.08),
        val_offset=(5.08, -2.54),
        ref_justify="left",
        val_justify="left",
    )
    b.text("DRIVE", 350.52, 86.36, size=1.27, bold=True, justify="left")
    b.wire((355.60, 43.18), (355.60, 81.28), (345.44, 81.28), b.pin("R10", "3"))
    b.wire((293.37, 40.64), (293.37, 97.79), b.pin("R10", "1"))
    r10_mp = b.pin("R10", "MP")
    b.power("GND", r10_mp[0], round(r10_mp[1] - 7.62, 4), angle=180)
    b.wire(r10_mp, (r10_mp[0], round(r10_mp[1] - 7.62, 4)))

    b.place(
        "U2",
        365.76,
        96.52,
        unit=4,
        angle=0,
        ref_offset=(0.0, -6.35),
        val_offset=(0.0, -8.89),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("R10", "2"), b.pin("U2", "12", unit=4))
    b.wire(
        b.pin("U2", "13", unit=4),
        (355.60, 99.06),
        (355.60, 111.76),
        (377.19, 111.76),
        (377.19, 96.52),
        b.pin("U2", "14", unit=4),
    )

    b.wire((377.19, 96.52), (381.00, 96.52))
    if getattr(b, "has_part", lambda _r: True)("TP_INS"):
        b.place(
            "TP_INS",
            381.00,
            88.90,
            angle=0,
            ref_offset=(2.54, -2.54),
            val_offset=(2.54, 0.0),
        )
        b.wire((381.00, 96.52), b.pin("TP_INS", "1"))
    b.wire((381.00, 96.52), (402.59, 96.52))
    b.label("INSERT_FX_IN_NORM", 402.59, 96.52, justify="right bottom")


def _place_zone_4_power(b: SchematicBuilder) -> None:
    """Zone 4: Split Power Entry (+-12V_MIX / +-12V_HP) and Op-Amp Power / Decoupling."""
    b.section_box(
        "4. SPLIT POWER ENTRY (+-12V_MIX / +-12V_HP) & DECOUPLING",
        15.24,
        168.91,
        162.56,
        281.94,
    )

    # J_PWR (mirror="x": pins 9,10 top y=214.63; 3..8 mid; 1,2 bot y=224.79)
    b.place(
        "J_PWR",
        27.94,
        219.71,
        mirror="x",
        ref_offset=(1.27, -11.43),
        val_offset=(1.27, 11.43),
        ref_justify="center",
        val_justify="center",
    )
    # Fix J_PWR pin 10 wire that previously routed to 190.50 (now 195.58)
    b.wire(b.pin("J_PWR", "9"), (22.86, 208.28), (35.56, 208.28), b.pin("J_PWR", "10"))
    b.wire(b.pin("J_PWR", "10"), (38.10, 214.63))

    b.wire(b.pin("J_PWR", "7"), (20.32, 217.17), (20.32, 234.95))
    b.wire(b.pin("J_PWR", "5"), (20.32, 219.71))
    b.wire(b.pin("J_PWR", "3"), (20.32, 222.25))
    b.wire(b.pin("J_PWR", "8"), (38.10, 217.17), (38.10, 232.41), (20.32, 232.41))
    b.wire(b.pin("J_PWR", "6"), (38.10, 219.71))
    b.wire(b.pin("J_PWR", "4"), (38.10, 222.25))
    b.power("GND", 20.32, 234.95, angle=0, pwr_flag=True, pwr_flag_offset=(5.08, 0.0))

    b.wire(b.pin("J_PWR", "1"), (22.86, 229.87), (35.56, 229.87), b.pin("J_PWR", "2"))
    b.wire((35.56, 229.87), (35.56, 255.27))

    # Positive Schottky VD1 (A left, K right) -> +12V_MIX (y=186.69) and +12V_HP (y=210.82)
    b.place(
        "VD1",
        46.99,
        195.58,
        angle=180,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((38.10, 214.63), (38.10, 195.58), b.pin("VD1", "2"))
    b.wire(b.pin("VD1", "1"), (54.61, 195.58), (54.61, 186.69))
    b.wire((54.61, 195.58), (54.61, 210.82))

    # Branch A (+12V_MIX): R11 -> C1, C3, TP_P12, PWR_FLAG, +12V_MIX label
    b.place(
        "R11",
        62.23,
        186.69,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((54.61, 186.69), b.pin("R11", "1"))
    b.place(
        "C1",
        74.93,
        194.31,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.place(
        "C3",
        86.36,
        194.31,
        angle=0,
        ref_offset=(2.54, -1.27),
        val_offset=(2.54, 1.27),
        ref_justify="left",
        val_justify="left",
    )
    b.wire(b.pin("R11", "2"), (74.93, 186.69), b.pin("C1", "1"))
    b.wire((74.93, 186.69), (86.36, 186.69), b.pin("C3", "1"))
    b.power("GND", 74.93, 201.93, angle=0)
    b.wire(b.pin("C1", "2"), (74.93, 201.93))
    b.power("GND", 86.36, 201.93, angle=0)
    b.wire(b.pin("C3", "2"), (86.36, 201.93))

    b.place("TP_P12", 92.71, 180.34, angle=0, ref_offset=(1.27, -2.54), val_offset=(1.27, 0.0))
    b.wire((86.36, 186.69), (92.71, 186.69), b.pin("TP_P12", "1"))
    b.pwr_flag(99.06, 180.34, angle=0)
    b.wire((92.71, 186.69), (99.06, 186.69), (99.06, 180.34))
    b.wire((99.06, 186.69), (105.41, 186.69))
    b.label("+12V_MIX", 105.41, 186.69, justify="right bottom")

    # Branch B (+12V_HP): R11B -> C1B, PWR_FLAG, +12V_HP label
    b.place(
        "R11B",
        62.23,
        210.82,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((54.61, 210.82), b.pin("R11B", "1"))
    b.place(
        "C1B",
        74.93,
        218.44,
        angle=0,
        ref_offset=(2.54, -1.27),
        val_offset=(2.54, 1.27),
        ref_justify="left",
        val_justify="left",
    )
    b.wire(b.pin("R11B", "2"), (74.93, 210.82), b.pin("C1B", "1"))
    b.power("GND", 74.93, 224.79, angle=0)
    b.wire(b.pin("C1B", "2"), (74.93, 224.79))
    b.pwr_flag(87.63, 204.47, angle=0)
    b.wire((74.93, 210.82), (87.63, 210.82), (87.63, 204.47))
    b.wire((87.63, 210.82), (100.33, 210.82))
    b.label("+12V_HP", 100.33, 210.82, justify="right bottom")

    # Negative Schottky VD2 (K left, A right) -> -12V_HP (y=246.38) and -12V_MIX (y=267.97)
    b.place(
        "VD2",
        46.99,
        255.27,
        angle=0,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((35.56, 255.27), b.pin("VD2", "1"))
    b.wire(b.pin("VD2", "2"), (54.61, 255.27), (54.61, 246.38))
    b.wire((54.61, 255.27), (54.61, 267.97))

    # Branch B (-12V_HP): R12B -> C2B (1=+ top to GND, 2=- bot to -12V_HP), PWR_FLAG, -12V_HP label
    b.place(
        "R12B",
        62.23,
        246.38,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((54.61, 246.38), b.pin("R12B", "1"))
    b.place(
        "C2B",
        74.93,
        238.76,
        angle=0,
        ref_offset=(2.54, -1.27),
        val_offset=(2.54, 1.27),
        ref_justify="left",
        val_justify="left",
    )
    b.power("GND", 74.93, 232.41, angle=180)
    b.wire(b.pin("C2B", "1"), (74.93, 232.41))
    b.wire(b.pin("R12B", "2"), (74.93, 246.38), b.pin("C2B", "2"))
    b.pwr_flag(87.63, 251.46, angle=180)
    b.wire((74.93, 246.38), (87.63, 246.38), (87.63, 251.46))
    b.wire((87.63, 246.38), (100.33, 246.38))
    b.label("-12V_HP", 100.33, 246.38, justify="right bottom")

    # Branch A (-12V_MIX): R12 -> C2, C4, TP_N12, PWR_FLAG, -12V_MIX label
    b.place(
        "R12",
        62.23,
        267.97,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((54.61, 267.97), b.pin("R12", "1"))
    b.place(
        "C2",
        74.93,
        260.35,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 74.93, 254.00, angle=180)
    b.wire(b.pin("C2", "1"), (74.93, 254.00))
    b.wire(b.pin("R12", "2"), (74.93, 267.97), b.pin("C2", "2"))

    b.place(
        "C4",
        86.36,
        260.35,
        angle=180,
        ref_offset=(2.54, -1.27),
        val_offset=(2.54, 1.27),
        ref_justify="left",
        val_justify="left",
    )
    b.power("GND", 86.36, 254.00, angle=180)
    b.wire(b.pin("C4", "2"), (86.36, 254.00))
    b.wire((74.93, 267.97), (86.36, 267.97), b.pin("C4", "1"))

    b.place("TP_N12", 92.71, 274.32, angle=180, ref_offset=(1.27, 2.54), val_offset=(1.27, 5.08))
    b.wire((86.36, 267.97), (92.71, 267.97), b.pin("TP_N12", "1"))
    b.pwr_flag(100.33, 274.32, angle=180)
    b.wire((92.71, 267.97), (100.33, 267.97), (100.33, 274.32))
    b.wire((100.33, 267.97), (109.22, 267.97))
    b.label("-12V_MIX", 109.22, 267.97, justify="right bottom")

    b.place("TP_GND", 46.99, 274.32, angle=180, ref_offset=(2.54, 1.27), val_offset=(2.54, 3.81))
    b.power("GND", 46.99, 267.97, angle=180)
    b.wire((46.99, 267.97), b.pin("TP_GND", "1"))

    # IC Power Units & Per-IC Decoupling (U1E, U2E on +-12V_MIX; U3C on +-12V_HP)
    ic_pwr_specs = (
        ("U1", 5, "4", "11", "C5", "C6", "+12V_MIX", "-12V_MIX", 129.54, 198.12),
        ("U2", 5, "4", "11", "C7", "C8", "+12V_MIX", "-12V_MIX", 153.67, 198.12),
        ("U3", 3, "8", "4", "C9", "C10", "+12V_HP", "-12V_HP", 153.67, 252.73),
    )
    for ic_ref, unit, p_pin, n_pin, cp_ref, cn_ref, vp_lbl, vm_lbl, ix, iy in ic_pwr_specs:
        cx = round(ix - 10.16, 4)
        cy_p = round(iy - 7.62, 4)
        cy_n = round(iy + 7.62, 4)
        b.place(
            ic_ref,
            ix,
            iy,
            unit=unit,
            angle=0,
            ref_offset=(1.27, -2.54),
            val_offset=(1.27, 0.0),
        )
        b.place(
            cp_ref,
            cx,
            cy_p,
            angle=0,
            ref_offset=(-2.54, -1.27),
            val_offset=(-2.54, 1.27),
            ref_justify="right",
            val_justify="right",
        )
        b.place(
            cn_ref,
            cx,
            cy_n,
            angle=180,
            ref_offset=(-2.54, -1.27),
            val_offset=(-2.54, 1.27),
            ref_justify="right",
            val_justify="right",
        )
        top_y = round(iy - 12.70, 4)
        bot_y = round(iy + 12.70, 4)
        b.power("GND", cx, iy, angle=270, val_offset=(2.54, 0.0), val_justify="left")
        b.wire(b.pin(cp_ref, "2"), (cx, iy), b.pin(cn_ref, "2"))
        b.wire(b.pin(cp_ref, "1"), (cx, top_y))
        b.wire_hv((cx, top_y), b.pin(ic_ref, p_pin, unit=unit))
        b.wire(b.pin(cn_ref, "1"), (cx, bot_y))
        b.wire_hv((cx, bot_y), b.pin(ic_ref, n_pin, unit=unit))
        b.wire((cx, top_y), (round(cx - 7.62, 4), top_y))
        b.label(vp_lbl, round(cx - 7.62, 4), top_y, justify="left bottom")
        b.wire((cx, bot_y), (round(cx - 7.62, 4), bot_y))
        b.label(vm_lbl, round(cx - 7.62, 4), bot_y, justify="left bottom")


def _place_zone_5_insert_led(b: SchematicBuilder) -> None:
    """Zone 5: Insert FX (XS8, XS9), C11/R30 AC coupling, VD_INS +-12V_MIX clamp, U2B, U2A/D_SIG."""
    b.section_box(
        "5. NORMALLED INSERT FX, BIPOLAR CLAMP & SIG LED",
        166.37,
        168.91,
        292.10,
        281.94,
    )

    # Top row: INSERT_FX_IN_NORM -> R31 -> XS8 (INS OUT) + XS9.TN
    b.label("INSERT_FX_IN_NORM", 168.91, 194.31, justify="left bottom")
    b.place(
        "R31",
        193.04,
        189.23,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((168.91, 194.31), (185.42, 194.31), (185.42, 189.23), b.pin("R31", "1"))

    b.place(
        "XS8",
        210.82,
        189.23,
        mirror="y",
        ref_offset=(1.27, -7.62),
        val_offset=(1.27, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("R31", "2"), b.pin("XS8", "T"))
    b.power("GND", 205.74, 180.34, angle=180)
    b.wire(b.pin("XS8", "S"), (205.74, 180.34))
    b.no_connect(b.pin("XS8", "TN"))

    # XS9 (INS IN, angle=0: S top, T mid, TN bot) -> C11 -> R30 -> R_INS_PROT -> VD_INS -> U2B
    b.place(
        "XS9",
        180.34,
        218.44,
        angle=0,
        ref_offset=(-1.27, -7.62),
        val_offset=(-1.27, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    b.power("GND", 189.23, 209.55, angle=180)
    b.wire(b.pin("XS9", "S"), (189.23, 215.90), (189.23, 209.55))
    b.wire(
        (173.99, 194.31),
        (173.99, 229.87),
        (189.23, 229.87),
        (189.23, 220.98),
        b.pin("XS9", "TN"),
    )

    b.place(
        "C11",
        200.66,
        218.44,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("XS9", "T"), b.pin("C11", "1"))

    b.place(
        "R30",
        209.55,
        227.33,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 209.55, 234.95, angle=0)
    b.wire(b.pin("C11", "2"), (209.55, 218.44), b.pin("R30", "1"))
    b.wire(b.pin("R30", "2"), (209.55, 234.95))

    b.place(
        "R_INS_PROT",
        219.71,
        218.44,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((209.55, 218.44), b.pin("R_INS_PROT", "1"))

    # VD_INS (BAT54S angle=90: 2=K top, 1=A bot, 3=COM right)
    b.place(
        "VD_INS",
        231.14,
        218.44,
        angle=90,
        ref_offset=(2.54, -5.08),
        val_offset=(2.54, -2.54),
        ref_justify="left",
        val_justify="left",
    )
    b.wire(b.pin("R_INS_PROT", "2"), (236.22, 218.44), b.pin("VD_INS", "3"))
    b.wire(b.pin("VD_INS", "2"), (231.14, 205.74), (240.03, 205.74))
    b.label("+12V_MIX", 240.03, 205.74, justify="right bottom")
    b.wire(b.pin("VD_INS", "1"), (231.14, 231.14), (240.03, 231.14))
    b.label("-12V_MIX", 240.03, 231.14, justify="right bottom")

    # U2B Post-Insert Buffer (+5 top, -6 bot, out 7)
    b.place(
        "U2",
        259.08,
        220.98,
        unit=2,
        angle=0,
        ref_offset=(0.0, -6.35),
        val_offset=(0.0, -8.89),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((236.22, 218.44), b.pin("U2", "5", unit=2))
    b.wire(
        b.pin("U2", "6", unit=2),
        (247.65, 223.52),
        (247.65, 233.68),
        (270.51, 233.68),
        (270.51, 220.98),
        b.pin("U2", "7", unit=2),
    )

    b.wire((270.51, 220.98), (274.32, 220.98), (289.56, 220.98))
    if getattr(b, "has_part", lambda _r: True)("TP_POST"):
        b.place(
            "TP_POST",
            274.32,
            213.36,
            angle=0,
            ref_offset=(2.54, -2.54),
            val_offset=(2.54, 0.0),
        )
        b.wire((274.32, 220.98), b.pin("TP_POST", "1"))
    b.label("POST_INS_BUF", 289.56, 220.98, justify="right bottom")

    # Bottom row: Repurposed U2A Signal LED follower -> R_LED -> D_SIG (Tayda A-1076)
    b.label("POST_INS_BUF", 208.28, 256.54, justify="left bottom")
    b.place(
        "U2",
        233.68,
        259.08,
        unit=1,
        angle=0,
        ref_offset=(0.0, -6.35),
        val_offset=(0.0, -8.89),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((208.28, 256.54), b.pin("U2", "3", unit=1))
    b.wire(
        b.pin("U2", "2", unit=1),
        (223.52, 261.62),
        (223.52, 271.78),
        (245.11, 271.78),
        (245.11, 259.08),
        b.pin("U2", "1", unit=1),
    )

    b.place(
        "R_LED",
        254.00,
        259.08,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((245.11, 259.08), b.pin("R_LED", "1"))

    # D_SIG (Device:LED_Dual_Bidirectional, angle=0: 2=AK left, 1=KA right)
    b.place(
        "D_SIG",
        269.24,
        259.08,
        angle=0,
        ref_offset=(0.0, -6.35),
        val_offset=(0.0, 6.35),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(b.pin("R_LED", "2"), b.pin("D_SIG", "2"))
    b.power("GND", 279.40, 266.70, angle=0)
    b.wire(b.pin("D_SIG", "1"), (279.40, 259.08), (279.40, 266.70))
    b.text(
        "Bipolar R/G (2=AK, 1=KA)",
        269.24,
        269.24,
        justify="center",
        size=1.0,
    )


def _place_zone_6_outputs(b: SchematicBuilder) -> None:
    """Zone 6: Dual-Mono Line Out (U2C -> XS10) & OPA1688 Headphone Driver (U3A/U3B -> XS5)."""
    b.section_box(
        "6. DUAL-MONO LINE OUT & OPA1688 HEADPHONE DRIVER",
        295.91,
        124.46,
        406.40,
        246.38,
    )

    # Top: Dual-Mono Line Out (U2C: mirror="x" -> -9 top, +10 bot, out 8)
    b.label("POST_INS_BUF", 298.45, 154.94, justify="left bottom")
    b.place(
        "R34",
        314.96,
        154.94,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((298.45, 154.94), b.pin("R34", "1"))

    b.place(
        "U2",
        336.55,
        157.48,
        unit=3,
        mirror="x",
        ref_offset=(2.54, 5.08),
        val_offset=(2.54, 7.62),
        ref_justify="left",
        val_justify="left",
    )
    b.wire(b.pin("R34", "2"), b.pin("U2", "9", unit=3))
    b.power("GND", 328.93, 166.37, angle=0)
    b.wire(b.pin("U2", "10", unit=3), (328.93, 166.37))

    b.place(
        "C14",
        336.55,
        134.62,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.175),
        ref_justify="center",
        val_justify="center",
    )
    b.place(
        "R37",
        336.55,
        146.05,
        angle=90,
        ref_offset=(0.0, -3.175),
        val_offset=(0.0, 3.175),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((325.12, 154.94), (325.12, 146.05), b.pin("R37", "1"))
    b.wire((325.12, 146.05), (325.12, 134.62), b.pin("C14", "1"))
    b.wire(b.pin("R37", "2"), (347.98, 146.05), (347.98, 157.48), b.pin("U2", "8", unit=3))
    b.wire(b.pin("C14", "2"), (347.98, 134.62), (347.98, 146.05))

    b.place(
        "R40",
        363.22,
        151.13,
        angle=90,
        ref_offset=(0.0, -3.175),
        val_offset=(0.0, 3.175),
        ref_justify="center",
        val_justify="center",
    )
    b.place(
        "R41",
        363.22,
        161.29,
        angle=90,
        ref_offset=(0.0, -3.175),
        val_offset=(0.0, 3.175),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((347.98, 157.48), (353.06, 157.48), (353.06, 151.13), b.pin("R40", "1"))
    b.wire((353.06, 157.48), (353.06, 161.29), b.pin("R41", "1"))

    b.place(
        "XS10",
        388.62,
        157.48,
        angle=180,
        ref_offset=(1.27, -7.62),
        val_offset=(1.27, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    # AudioJack3 angle=180: T=(-5.08,-2.54) top, R=(-5.08,0) mid, S=(-5.08,+2.54) bot
    b.power("GND", 383.54, 166.37, angle=0)
    b.wire(b.pin("XS10", "S"), (383.54, 166.37))
    b.wire(b.pin("R40", "2"), (374.65, 151.13), (374.65, 154.94), b.pin("XS10", "T"))
    b.wire(b.pin("R41", "2"), (374.65, 161.29), (374.65, 157.48), b.pin("XS10", "R"))

    # Bottom: OPA1688 Dual-Mono Headphone Driver (U3B Tip, U3A Ring -> R38/R39 -> XS5)
    b.label("POST_INS_BUF", 298.45, 194.31, justify="left bottom")
    b.place(
        "R32",
        314.96,
        194.31,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((298.45, 194.31), b.pin("R32", "1"))

    b.place(
        "U3",
        336.55,
        196.85,
        unit=2,
        mirror="x",
        ref_offset=(2.54, 5.08),
        val_offset=(2.54, 7.62),
        ref_justify="left",
        val_justify="left",
    )
    b.wire(b.pin("R32", "2"), b.pin("U3", "6", unit=2))
    b.power("GND", 328.93, 204.47, angle=0)
    b.wire(b.pin("U3", "5", unit=2), (328.93, 204.47))

    b.place(
        "C12",
        336.55,
        173.99,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.175),
        ref_justify="center",
        val_justify="center",
    )
    b.place(
        "R35",
        336.55,
        185.42,
        angle=90,
        ref_offset=(0.0, -3.175),
        val_offset=(0.0, 3.175),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((325.12, 194.31), (325.12, 185.42), b.pin("R35", "1"))
    b.wire((325.12, 185.42), (325.12, 173.99), b.pin("C12", "1"))
    b.wire(b.pin("R35", "2"), (347.98, 185.42), (347.98, 196.85), b.pin("U3", "7", unit=2))
    b.wire(b.pin("C12", "2"), (347.98, 173.99), (347.98, 185.42))

    b.label("POST_INS_BUF", 298.45, 232.41, justify="left bottom")
    b.place(
        "R33",
        314.96,
        232.41,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((298.45, 232.41), b.pin("R33", "1"))

    b.place(
        "U3",
        336.55,
        234.95,
        unit=1,
        mirror="x",
        ref_offset=(2.54, 5.08),
        val_offset=(2.54, 7.62),
        ref_justify="left",
        val_justify="left",
    )
    b.wire(b.pin("R33", "2"), b.pin("U3", "2", unit=1))
    b.power("GND", 328.93, 241.30, angle=0)
    b.wire(b.pin("U3", "3", unit=1), (328.93, 241.30))

    b.place(
        "C13",
        336.55,
        213.36,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.175),
        ref_justify="center",
        val_justify="center",
    )
    b.place(
        "R36",
        336.55,
        224.79,
        angle=90,
        ref_offset=(0.0, -3.175),
        val_offset=(0.0, 3.175),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((325.12, 232.41), (325.12, 224.79), b.pin("R36", "1"))
    b.wire((325.12, 224.79), (325.12, 213.36), b.pin("C13", "1"))
    b.wire(b.pin("R36", "2"), (347.98, 224.79), (347.98, 234.95), b.pin("U3", "1", unit=1))
    b.wire(b.pin("C13", "2"), (347.98, 213.36), (347.98, 224.79))

    # Headphone isolation R38/R39 -> XS5 TRS (angle=180: T top, R mid, S bot)
    b.place(
        "R38",
        363.22,
        196.85,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((347.98, 196.85), b.pin("R38", "1"))

    b.place(
        "R39",
        363.22,
        234.95,
        angle=90,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((347.98, 234.95), b.pin("R39", "1"))

    b.place(
        "XS5",
        388.62,
        214.63,
        angle=180,
        ref_offset=(1.27, -7.62),
        val_offset=(1.27, 7.62),
        ref_justify="center",
        val_justify="center",
    )
    b.power("GND", 383.54, 223.52, angle=0)
    b.wire(b.pin("XS5", "S"), (383.54, 223.52))
    b.wire(b.pin("R38", "2"), (374.65, 196.85), (374.65, 212.09), b.pin("XS5", "T"))
    b.wire(b.pin("R39", "2"), (374.65, 234.95), (374.65, 214.63), b.pin("XS5", "R"))


def build_output_mixer_2_schematic(out_dir: Path, base_name: str = "output_mixer_2") -> Path:
    """Build and verify the single-sheet A3 KiCad 10 schematic for Output Mixer 2."""
    parts_meta = load_skidl_parts_metadata()
    if not parts_meta:
        parts_meta = load_netlist_parts_metadata(out_dir / f"{base_name}.net")

    b = SchematicBuilder(
        project_name=base_name,
        parts_meta=parts_meta,
        paper="A3",
        title="Konstruct-8 Output Mixer 2",
        rev="v1.0",
        company="Konstruct-8 Rebuild",
        comments={
            1: "Modernized Moritz Klein x Erica Synths EDU DIY Output Mixer 2 (EMIXDR1 v1.0)",
            2: "Single-PCB | 2x TL074H + OPA1688IDR | Split +-12V_HP | U2A SIG LED | BAT54S",
        },
    )

    _place_zone_1_inputs(b)
    _place_zone_2_summers_aux(b)
    _place_zone_3_overdrive(b)
    _place_zone_4_power(b)
    _place_zone_5_insert_led(b)
    _place_zone_6_outputs(b)

    sch_path = out_dir / f"{base_name}.kicad_sch"
    b.write(sch_path)
    return sch_path


if __name__ == "__main__":
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))
    from shared.circuits.env import configure_kicad_env

    configure_kicad_env()
    kicad_dir = Path(__file__).resolve().parent / "kicad"
    sch = build_output_mixer_2_schematic(kicad_dir, "output_mixer_2")
    verify_schematic(sch, kicad_dir / "output_mixer_2.net")

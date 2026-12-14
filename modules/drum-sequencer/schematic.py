"""Deterministic KiCad 10 7-sheet hierarchical A3 schematic generator for Drum Sequencer."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / ".agents" / "skills" / "kicad-schematic-layout" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from sch_builder import (  # noqa: E402
    PartMetadata,
    _det_uuid,
    load_netlist_parts_metadata,
    verify_schematic,
)

from shared.circuits.env import configure_kicad_env  # noqa: E402

configure_kicad_env()

from shared.circuits.drum_sequencer import TRACK_CONFIGS, TrackRefs  # noqa: E402
from shared.circuits.hier_sch import HierarchicalSchematicBuilder  # noqa: E402

_COMMON_META = {
    "paper": "A3",
    "date": "2026-12-14",
    "rev": "v1.0",
    "company": "Konstruct-8 Rebuild",
    "comments": {
        1: "34 HP Drum Sequencer (EDUDRSQ3 + Option 3 | 8x CD4015BM + CD4520BM + 4x TL074H)",
        2: "Single-sided B.Cu JLCPCB Economic PCBA (3 Extended ICs) + Bare THT Cherry MX Riser",
    },
}


def _place_opamp_power(
    b: HierarchicalSchematicBuilder,
    ic_ref: str,
    cp_ref: str,
    cn_ref: str,
    ix: float,
    iy: float,
) -> None:
    """Place a TL074H power unit (u5) with adjacent +-12V 100nF decoupling caps."""
    cx = round(ix - 10.16, 4)
    cy_p = round(iy - 7.62, 4)
    cy_n = round(iy + 7.62, 4)
    b.place(ic_ref, ix, iy, unit=5, angle=0, ref_offset=(1.27, -2.54), val_offset=(1.27, 0.0))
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
    b.wire_hv((cx, top_y), b.pin(ic_ref, "4", unit=5))
    b.power("+12V", cx, top_y, angle=0, val_offset=(0.0, -3.81))
    b.wire(b.pin(cn_ref, "1"), (cx, bot_y))
    b.wire_hv((cx, bot_y), b.pin(ic_ref, "11", unit=5))
    b.power("-12V", cx, bot_y, angle=180, val_offset=(0.0, 3.81))


def _place_output_jack(
    b: HierarchicalSchematicBuilder,
    r_ref: str,
    xs_ref: str,
    src_pt: tuple[float, float],
    jx: float,
    jy: float,
) -> None:
    """Place a horizontal 1k output resistor feeding an AudioJack2_SwitchT."""
    rx = round(jx - 17.78, 4)
    b.place(
        r_ref,
        rx,
        jy,
        angle=90,
        ref_offset=(0.0, -2.54),
        val_offset=(0.0, 2.54),
    )
    b.place(
        xs_ref,
        jx,
        jy,
        angle=180,
        ref_offset=(2.54, -5.08),
        val_offset=(2.54, 5.08),
        ref_justify="left",
        val_justify="left",
    )
    b.wire_hv(src_pt, b.pin(r_ref, "1"))
    b.wire(b.pin(r_ref, "2"), b.pin(xs_ref, "T"))
    b.no_connect(b.pin(xs_ref, "TN"))
    sp = b.pin(xs_ref, "S")
    b.wire(sp, (sp[0], round(sp[1] + 5.08, 4)))
    b.power("GND", sp[0], round(sp[1] + 5.08, 4))


def _build_power_clock_sheet(
    out_dir: Path,
    base_name: str,
    parts_meta: dict[str, PartMetadata],
    top_uuid: str,
    sheet_uuid: str,
) -> None:
    """Sheet 2: +-12V Power Entry, Op-Amp Power, J_MX Riser Header, RESET IN, Clock & Divider."""
    b = HierarchicalSchematicBuilder(
        base_name,
        parts_meta,
        title="Drum Sequencer — Power, Riser, Reset & Clock/Divider",
        sheet_uuid=sheet_uuid,
        instance_path=f"/{top_uuid}/{sheet_uuid}",
        emit_sheet_instances=False,
        **_COMMON_META,
    )

    # --- Zone 1: Power Entry & Op-Amp Power ---
    b.section_box("1. POWER ENTRY (±12V) & OP-AMP DECOUPLING", 15.24, 15.24, 152.40, 106.68)

    b.place("J_PWR", 30.48, 43.18, angle=0, ref_offset=(0.0, -8.89), val_offset=(0.0, 8.89))
    # Keep -12V on top (Y=30.48) and +12V on bottom (Y=60.96) matching J_PWR pin order.
    b.place("VD5", 53.34, 30.48, angle=0, ref_offset=(0.0, -2.54), val_offset=(0.0, 2.54))
    b.place("R20", 68.58, 30.48, angle=90, ref_offset=(0.0, -2.54), val_offset=(0.0, 2.54))
    b.place(
        "C5",
        81.28,
        38.10,
        angle=180,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.place(
        "C9",
        93.98,
        38.10,
        angle=0,
        ref_offset=(2.54, -1.27),
        val_offset=(2.54, 1.27),
        ref_justify="left",
        val_justify="left",
    )

    b.place("VD4", 53.34, 60.96, angle=180, ref_offset=(0.0, -2.54), val_offset=(0.0, 2.54))
    b.place("R19", 68.58, 60.96, angle=90, ref_offset=(0.0, -2.54), val_offset=(0.0, 2.54))
    b.place(
        "C4",
        81.28,
        53.34,
        angle=180,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.place(
        "C8",
        93.98,
        53.34,
        angle=180,
        ref_offset=(2.54, -1.27),
        val_offset=(2.54, 1.27),
        ref_justify="left",
        val_justify="left",
    )

    # -12V path: J_PWR[1,2] (top Y=38.10) -> VD5(K->A) -> R20(1->2) -> -12V bus
    p1, p2 = b.pin("J_PWR", "1"), b.pin("J_PWR", "2")
    b.wire(p1, (round(p1[0] - 2.54, 4), p1[1]), (round(p1[0] - 2.54, 4), 30.48), b.pin("VD5", "1"))
    b.wire(p2, (43.18, p2[1]), (43.18, 30.48))
    b.wire(b.pin("VD5", "2"), b.pin("R20", "1"))
    b.wire(b.pin("R20", "2"), (116.84, 30.48))
    b.wire((81.28, 30.48), b.pin("C5", "2"))
    b.wire((93.98, 30.48), b.pin("C9", "1"))
    b.power(
        "-12V",
        116.84,
        30.48,
        angle=0,
        val_offset=(0.0, -3.81),
        pwr_flag=True,
        pwr_flag_offset=(7.62, -2.54),
    )
    b.place(
        "TP_N12",
        104.14,
        25.40,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.wire((104.14, 30.48), b.pin("TP_N12", "1"))

    # +12V path: J_PWR[9,10] (bottom Y=48.26) -> VD4(A->K) -> R19(1->2) -> +12V bus
    p9, p10 = b.pin("J_PWR", "9"), b.pin("J_PWR", "10")
    b.wire(p9, (round(p9[0] - 2.54, 4), p9[1]), (round(p9[0] - 2.54, 4), 60.96), b.pin("VD4", "2"))
    b.wire(p10, (43.18, p10[1]), (43.18, 60.96))
    b.wire(b.pin("VD4", "1"), b.pin("R19", "1"))
    b.wire(b.pin("R19", "2"), (116.84, 60.96))
    b.wire((81.28, 60.96), b.pin("C4", "1"))
    b.wire((93.98, 60.96), b.pin("C8", "1"))
    b.power(
        "+12V",
        116.84,
        60.96,
        angle=180,
        val_offset=(0.0, 3.81),
        pwr_flag=True,
        pwr_flag_offset=(7.62, 2.54),
    )
    b.place(
        "TP_P12",
        104.14,
        66.04,
        angle=180,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.wire((104.14, 60.96), b.pin("TP_P12", "1"))

    # GND bus: J_PWR[3..8] + C4/C5/C8/C9 + TP_GND_L/R
    gnd_y = 45.72
    left_gnd_x = round(b.pin("J_PWR", "3")[0] - 5.08, 4)
    for pin_n in ("3", "5", "7"):
        pt = b.pin("J_PWR", pin_n)
        b.wire(pt, (left_gnd_x, pt[1]))
    b.wire(
        (left_gnd_x, b.pin("J_PWR", "3")[1]), (left_gnd_x, 55.88), (45.72, 55.88), (45.72, gnd_y)
    )
    for pin_n in ("4", "6", "8"):
        pt = b.pin("J_PWR", pin_n)
        b.wire(pt, (45.72, pt[1]), (45.72, gnd_y))
    b.wire((45.72, gnd_y), (116.84, gnd_y))
    b.wire(b.pin("C5", "1"), (81.28, gnd_y), b.pin("C4", "2"))
    b.wire(b.pin("C9", "2"), (93.98, gnd_y), b.pin("C8", "2"))
    b.power(
        "GND",
        116.84,
        gnd_y,
        angle=270,
        val_offset=(2.54, 0.0),
        val_justify="left",
        pwr_flag=True,
        pwr_flag_offset=(7.62, 2.54),
    )
    b.place("TP_GND_L", 55.88, gnd_y, angle=0, ref_offset=(0.0, -3.81), val_offset=(0.0, -6.35))
    b.place("TP_GND_R", 66.04, gnd_y, angle=0, ref_offset=(0.0, -3.81), val_offset=(0.0, -6.35))

    # Op-amp power units (DA2, DA3, DA5)
    _place_opamp_power(b, "DA2", "C16", "C17", 45.72, 91.44)
    _place_opamp_power(b, "DA3", "C20", "C21", 86.36, 91.44)
    _place_opamp_power(b, "DA5", "C33", "C34", 127.00, 91.44)

    # --- Zone 2: Cherry MX Riser Header (J_MX) & CLEAR_MODE ---
    b.section_box("2. CHERRY MX RISER HEADER (J_MX) & CLEAR_MODE", 15.24, 111.76, 152.40, 193.04)
    b.place("J_MX", 48.26, 149.86, angle=180, ref_offset=(0.0, -17.78), val_offset=(0.0, 17.78))
    # Pin 1 = +12V, Pin 11,12 = GND
    p1_mx = b.pin("J_MX", "1")
    b.wire(p1_mx, (round(p1_mx[0] + 5.08, 4), p1_mx[1]))
    b.power("+12V", round(p1_mx[0] + 5.08, 4), p1_mx[1])
    for pin_n in ("11", "12"):
        pt = b.pin("J_MX", pin_n)
        b.wire(pt, (round(pt[0] + 5.08, 4), pt[1]))
    b.wire(
        (round(p1_mx[0] + 5.08, 4), b.pin("J_MX", "11")[1]),
        (round(p1_mx[0] + 5.08, 4), b.pin("J_MX", "12")[1]),
    )
    b.power("GND", round(p1_mx[0] + 5.08, 4), b.pin("J_MX", "12")[1])

    # Pin 2 = CLEAR_MODE_RAW -> R106 (100R) -> CLEAR_MODE + C31 + R116 + TP_CLEAR
    p2_mx = b.pin("J_MX", "2")
    b.place("R106", 71.12, p2_mx[1], angle=90, ref_offset=(0.0, -2.54), val_offset=(0.0, 2.54))
    b.wire(p2_mx, b.pin("R106", "1"))
    clr_x = 83.82
    b.wire(b.pin("R106", "2"), (116.84, p2_mx[1]))
    b.place(
        "C31",
        clr_x,
        round(p2_mx[1] + 10.16, 4),
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.place(
        "R116",
        round(clr_x + 12.70, 4),
        round(p2_mx[1] + 10.16, 4),
        angle=0,
        ref_offset=(2.54, -1.27),
        val_offset=(2.54, 1.27),
        ref_justify="left",
        val_justify="left",
    )
    b.wire((clr_x, p2_mx[1]), b.pin("C31", "1"))
    b.wire((round(clr_x + 12.70, 4), p2_mx[1]), b.pin("R116", "1"))
    b.wire(
        b.pin("C31", "2"),
        (clr_x, round(p2_mx[1] + 17.78, 4)),
        (round(clr_x + 12.70, 4), round(p2_mx[1] + 17.78, 4)),
        b.pin("R116", "2"),
    )
    b.power("GND", clr_x, round(p2_mx[1] + 17.78, 4))
    b.place(
        "TP_CLEAR",
        109.22,
        round(p2_mx[1] + 5.08, 4),
        angle=180,
        ref_offset=(0.0, 3.81),
        val_offset=(0.0, 6.35),
    )
    b.wire((109.22, p2_mx[1]), b.pin("TP_CLEAR", "1"))
    b.hierarchical_label("CLEAR_MODE", 116.84, p2_mx[1], shape="output", angle=0, justify="left")

    # Pins 3..10 = T1..T4 TRIG_RAW & LED_A hierarchical labels
    mx_signals = (
        ("3", "T1_TRIG_RAW", "output"),
        ("4", "T1_LED_A", "input"),
        ("5", "T2_TRIG_RAW", "output"),
        ("6", "T2_LED_A", "input"),
        ("7", "T3_TRIG_RAW", "output"),
        ("8", "T3_LED_A", "input"),
        ("9", "T4_TRIG_RAW", "output"),
        ("10", "T4_LED_A", "input"),
    )
    for pin_n, sig, shp in mx_signals:
        pt = b.pin("J_MX", pin_n)
        hx = 116.84
        b.wire(pt, (hx, pt[1]))
        b.hierarchical_label(sig, hx, pt[1], shape=shp, angle=0, justify="left")

    # --- Zone 3: Option 3 Divider-Only RESET IN ---
    b.section_box(
        "3. OPTION 3 DIVIDER-ONLY RESET IN (XS15 -> DIV_RESET)", 15.24, 198.12, 152.40, 279.40
    )
    ry = 233.68
    b.place(
        "XS15",
        25.40,
        ry,
        angle=0,
        ref_offset=(-2.54, -5.08),
        val_offset=(-2.54, 5.08),
        ref_justify="right",
        val_justify="right",
    )
    b.wire(b.pin("XS15", "S"), (b.pin("XS15", "S")[0], round(ry - 5.08, 4)))
    b.power("GND", b.pin("XS15", "S")[0], round(ry - 5.08, 4), angle=180)
    b.wire(b.pin("XS15", "TN"), (b.pin("XS15", "TN")[0], round(ry + 5.08, 4)))
    b.power("GND", b.pin("XS15", "TN")[0], round(ry + 5.08, 4))

    b.place(
        "R107",
        40.64,
        round(ry + 10.16, 4),
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.place("C32", 48.26, ry, angle=90, ref_offset=(0.0, -2.54), val_offset=(0.0, 2.54))
    b.place(
        "R108",
        58.42,
        round(ry + 10.16, 4),
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.place(
        "VD21",
        68.58,
        round(ry - 10.16, 4),
        angle=90,
        ref_offset=(2.54, -2.54),
        val_offset=(2.54, 0.0),
        ref_justify="left",
        val_justify="left",
    )

    b.wire(b.pin("XS15", "T"), b.pin("C32", "1"))
    b.wire((40.64, ry), b.pin("R107", "1"))
    b.power("GND", 40.64, b.pin("R107", "2")[1])
    b.wire(b.pin("C32", "2"), (73.66, ry))
    b.wire((58.42, ry), b.pin("R108", "1"))
    b.power("GND", 58.42, b.pin("R108", "2")[1])
    b.wire_hv((63.50, ry), b.pin("VD21", "3"))
    b.power("+12V", *b.pin("VD21", "2"))
    b.power("GND", *b.pin("VD21", "1"))

    b.place("R109", 81.28, ry, angle=90, ref_offset=(0.0, -2.54), val_offset=(0.0, 2.54))
    b.place(
        "R110",
        91.44,
        round(ry + 10.16, 4),
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.place(
        "VT30",
        101.60,
        ry,
        angle=0,
        ref_offset=(3.81, -2.54),
        val_offset=(3.81, 0.0),
        ref_justify="left",
        val_justify="left",
    )
    b.place(
        "R111",
        104.14,
        round(ry - 12.70, 4),
        angle=180,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.place(
        "R112",
        116.84,
        round(ry - 22.86, 4),
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.place(
        "VT31",
        124.46,
        round(ry - 12.70, 4),
        angle=0,
        mirror="x",
        ref_offset=(3.81, -2.54),
        val_offset=(3.81, 0.0),
        ref_justify="left",
        val_justify="left",
    )
    b.place(
        "R113",
        132.08,
        round(ry + 10.16, 4),
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )

    b.wire((73.66, ry), b.pin("R109", "1"))
    b.wire(b.pin("R109", "2"), b.pin("VT30", "1"))
    b.wire((91.44, ry), b.pin("R110", "1"))
    b.power("GND", 91.44, b.pin("R110", "2")[1])
    b.power("GND", *b.pin("VT30", "2"))
    b.wire(b.pin("VT30", "3"), b.pin("R111", "1"))
    b.wire_vh(b.pin("R111", "2"), b.pin("VT31", "1"))
    b.wire_hv(b.pin("R112", "2"), b.pin("VT31", "1"))
    b.power("+12V", *b.pin("R112", "1"))
    b.power("+12V", *b.pin("VT31", "2"))
    vt31_c = b.pin("VT31", "3")
    b.wire_vh(vt31_c, (144.78, ry))
    b.wire((132.08, ry), b.pin("R113", "1"))
    b.power("GND", 132.08, b.pin("R113", "2")[1])
    b.place("TP_RESET", 139.70, ry, angle=0, ref_offset=(0.0, -3.81), val_offset=(0.0, -6.35))
    b.label("DIV_RESET", 144.78, ry, justify="right bottom")

    # --- Zone 4: Internal Clock, CLOCK IN & Push-Pull Shifter ---
    b.section_box(
        "4. INTERNAL CLOCK (DA2A), CLOCK IN (XS1) & 0V/+12V SHIFTER", 160.02, 15.24, 403.86, 132.08
    )
    cy = 60.96
    b.place("DA2", 205.74, cy, unit=1, angle=0, ref_offset=(0.0, -5.08), val_offset=(0.0, 5.08))
    b.place(
        "C1",
        185.42,
        round(cy + 12.70, 4),
        angle=180,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.place(
        "R3",
        198.12,
        round(cy - 20.32, 4),
        angle=90,
        ref_offset=(0.0, -5.08),
        val_offset=(0.0, -7.62),
    )
    b.place(
        "R15",
        213.36,
        round(cy - 20.32, 4),
        angle=90,
        ref_offset=(0.0, -2.54),
        val_offset=(0.0, 2.54),
    )
    b.place(
        "R6",
        190.50,
        round(cy + 27.94, 4),
        angle=180,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.place(
        "R8",
        205.74,
        round(cy + 17.78, 4),
        angle=90,
        ref_offset=(0.0, -2.54),
        val_offset=(0.0, 2.54),
    )

    # DA2A wiring
    da2_2 = b.pin("DA2", "2", unit=1)
    da2_3 = b.pin("DA2", "3", unit=1)
    da2_1 = b.pin("DA2", "1", unit=1)
    b.wire(b.pin("C1", "2"), (185.42, da2_2[1]), da2_2)
    b.power("GND", *b.pin("C1", "1"))
    b.wire_vh((185.42, da2_2[1]), b.pin("R3", "1"))
    b.wire_hv(b.pin("R3", "2"), (185.42, b.pin("R3", "1")[1]))
    b.power("GND", *b.pin("R3", "MP"))
    b.wire(b.pin("R3", "3"), b.pin("R15", "1"))
    b.wire_hv(b.pin("R15", "2"), (223.52, cy))
    b.wire(da2_1, (228.60, cy))
    b.wire(da2_3, (190.50, da2_3[1]), b.pin("R6", "2"))
    b.power("GND", *b.pin("R6", "1"))
    b.wire((190.50, round(cy + 17.78, 4)), b.pin("R8", "1"))
    b.wire_hv(b.pin("R8", "2"), (223.52, cy))
    b.place(
        "TP1",
        223.52,
        round(cy - 10.16, 4),
        angle=0,
        ref_offset=(2.54, -1.27),
        val_offset=(2.54, 1.27),
        ref_justify="left",
        val_justify="left",
    )
    b.wire((223.52, cy), b.pin("TP1", "1"))

    # R18 -> XS1 (CLK IN) + R114 + VD22 + R22 -> DA2B
    b.place("R18", 236.22, cy, angle=270, ref_offset=(0.0, -2.54), val_offset=(0.0, 2.54))
    b.place(
        "XS1",
        251.46,
        round(cy + 2.54, 4),
        angle=0,
        ref_offset=(-2.54, -6.35),
        val_offset=(-2.54, 6.35),
        ref_justify="right",
        val_justify="right",
    )
    b.wire((228.60, cy), b.pin("R18", "2"))
    b.wire_vh(b.pin("R18", "1"), b.pin("XS1", "TN"))
    b.wire(b.pin("XS1", "S"), (b.pin("XS1", "S")[0], round(cy - 5.08, 4)))
    b.power("GND", b.pin("XS1", "S")[0], round(cy - 5.08, 4))

    clk_y = b.pin("XS1", "T")[1]
    b.place(
        "R114",
        264.16,
        round(clk_y + 10.16, 4),
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.place(
        "VD22",
        274.32,
        round(clk_y - 10.16, 4),
        angle=90,
        ref_offset=(2.54, -2.54),
        val_offset=(2.54, 0.0),
        ref_justify="left",
        val_justify="left",
    )
    b.place("R22", 287.02, clk_y, angle=90, ref_offset=(0.0, -2.54), val_offset=(0.0, 2.54))
    b.wire(b.pin("XS1", "T"), b.pin("R22", "1"))
    b.wire((264.16, clk_y), b.pin("R114", "1"))
    b.power("GND", 264.16, b.pin("R114", "2")[1])
    b.wire_hv((269.24, clk_y), b.pin("VD22", "3"))
    b.power("+12V", *b.pin("VD22", "2"))
    b.power("GND", *b.pin("VD22", "1"))

    b.place(
        "DA2",
        309.88,
        round(clk_y + 2.54, 4),
        unit=2,
        angle=0,
        ref_offset=(0.0, -5.08),
        val_offset=(0.0, 5.08),
    )
    b.wire(b.pin("R22", "2"), b.pin("DA2", "5", unit=2))
    da2_6 = b.pin("DA2", "6", unit=2)
    b.place(
        "R21",
        294.64,
        round(da2_6[1] + 10.16, 4),
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.place(
        "R26",
        294.64,
        round(da2_6[1] + 22.86, 4),
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    mid_ref_y = round(da2_6[1] + 16.51, 4)
    b.wire(da2_6, (299.72, da2_6[1]), (299.72, mid_ref_y), (294.64, mid_ref_y))
    b.wire(b.pin("R21", "2"), b.pin("R26", "1"))
    b.power("+12V", *b.pin("R21", "1"))
    b.power("GND", *b.pin("R26", "2"))

    # Push-pull shifter (R30, R31, VD11, VT8, VT9 -> SIXTEENTH)
    cmp_out = b.pin("DA2", "7", unit=2)
    b.place(
        "R30",
        335.28,
        round(cmp_out[1] - 12.70, 4),
        angle=90,
        ref_offset=(0.0, -2.54),
        val_offset=(0.0, 2.54),
    )
    b.place(
        "R31",
        335.28,
        round(cmp_out[1] + 12.70, 4),
        angle=90,
        ref_offset=(0.0, -2.54),
        val_offset=(0.0, 2.54),
    )
    b.place(
        "VD11",
        347.98,
        round(cmp_out[1] - 2.54, 4),
        angle=270,
        ref_offset=(2.54, -1.27),
        val_offset=(2.54, 1.27),
        ref_justify="left",
        val_justify="left",
    )
    b.place(
        "VT8",
        360.68,
        round(cmp_out[1] - 12.70, 4),
        angle=0,
        ref_offset=(3.81, -2.54),
        val_offset=(3.81, 0.0),
        ref_justify="left",
        val_justify="left",
    )
    b.place(
        "VT9",
        360.68,
        round(cmp_out[1] + 12.70, 4),
        angle=0,
        mirror="x",
        ref_offset=(3.81, -2.54),
        val_offset=(3.81, 0.0),
        ref_justify="left",
        val_justify="left",
    )

    b.wire(cmp_out, (325.12, cmp_out[1]))
    b.wire_vh((325.12, cmp_out[1]), b.pin("R30", "1"))
    b.wire_vh((325.12, cmp_out[1]), b.pin("R31", "1"))
    b.wire(b.pin("R30", "2"), b.pin("VT8", "1"))
    b.wire(b.pin("R31", "2"), b.pin("VT9", "1"))
    b.wire_vh(b.pin("VD11", "1"), (347.98, b.pin("VT8", "1")[1]))
    b.power("GND", *b.pin("VD11", "2"))
    b.power("+12V", *b.pin("VT8", "3"))
    b.power("GND", *b.pin("VT9", "3"))
    b.wire(b.pin("VT8", "2"), b.pin("VT9", "2"))
    s16_y = cmp_out[1]
    b.wire((b.pin("VT8", "2")[0], s16_y), (393.70, s16_y))
    b.place("TP_CLK16", 378.46, s16_y, angle=0, ref_offset=(0.0, -3.81), val_offset=(0.0, -6.35))
    b.label("SIXTEENTH", 393.70, s16_y, justify="right bottom")

    # --- Zone 5: Cascaded CD4520BM Divider (DA4) & Tempo LED ---
    b.section_box(
        "5. CASCADED CLOCK DIVIDER (DA4 CD4520BM) & TEMPO LED", 160.02, 139.70, 289.56, 279.40
    )
    b.place(
        "DA4", 190.50, 175.26, unit=1, angle=0, ref_offset=(0.0, -10.16), val_offset=(0.0, 10.16)
    )
    b.place(
        "DA4", 243.84, 175.26, unit=2, angle=0, ref_offset=(0.0, -10.16), val_offset=(0.0, 10.16)
    )
    b.place(
        "DA4",
        190.50,
        226.06,
        unit=3,
        angle=0,
        ref_offset=(2.54, -2.54),
        val_offset=(2.54, 0.0),
        ref_justify="left",
        val_justify="left",
    )
    b.place(
        "C18",
        177.80,
        226.06,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.wire_hv(b.pin("C18", "1"), b.pin("DA4", "16", unit=3))
    b.power("+12V", *b.pin("DA4", "16", unit=3))
    b.wire_hv(b.pin("C18", "2"), b.pin("DA4", "8", unit=3))
    b.power("GND", *b.pin("DA4", "8", unit=3))

    # DA4A inputs
    ck_a = b.pin("DA4", "1", unit=1)
    b.wire(ck_a, (round(ck_a[0] - 10.16, 4), ck_a[1]))
    b.label("SIXTEENTH", round(ck_a[0] - 10.16, 4), ck_a[1], justify="left bottom")
    en_a = b.pin("DA4", "2", unit=1)
    b.wire(en_a, (round(en_a[0] - 5.08, 4), en_a[1]))
    b.power("+12V", round(en_a[0] - 5.08, 4), en_a[1])
    res_a = b.pin("DA4", "7", unit=1)
    b.wire(res_a, (round(res_a[0] - 10.16, 4), res_a[1]))
    b.label("DIV_RESET", round(res_a[0] - 10.16, 4), res_a[1], justify="left bottom")

    # DA4A outputs -> EIGHTH, QUARTER, HALF, BAR -> DA4B.EN
    for pin_n, lbl in (("3", "EIGHTH"), ("4", "QUARTER"), ("5", "HALF")):
        pt = b.pin("DA4", pin_n, unit=1)
        b.wire(pt, (round(pt[0] + 10.16, 4), pt[1]))
        b.label(lbl, round(pt[0] + 10.16, 4), pt[1], justify="right bottom")
    b.place(
        "TP_HALF",
        round(b.pin("DA4", "5", unit=1)[0] + 5.08, 4),
        b.pin("DA4", "5", unit=1)[1],
        angle=0,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, -6.35),
    )
    q4_a = b.pin("DA4", "6", unit=1)
    en_b = b.pin("DA4", "10", unit=2)
    b.wire(q4_a, en_b)
    b.label("BAR", round((q4_a[0] + en_b[0]) / 2, 4), q4_a[1], justify="bottom")

    # DA4B inputs & outputs
    ck_b = b.pin("DA4", "9", unit=2)
    b.wire(ck_b, (round(ck_b[0] - 5.08, 4), ck_b[1]))
    b.power("GND", round(ck_b[0] - 5.08, 4), ck_b[1])
    res_b = b.pin("DA4", "15", unit=2)
    b.wire(res_b, (round(res_b[0] - 7.62, 4), res_b[1]))
    b.label("DIV_RESET", round(res_b[0] - 7.62, 4), res_b[1], justify="left bottom")

    q1_b = b.pin("DA4", "11", unit=2)
    b.wire(
        q1_b,
        (round(q1_b[0] + 7.62, 4), q1_b[1]),
        (round(q1_b[0] + 7.62, 4), round(q1_b[1] - 5.08, 4)),
    )
    b.place(
        "TP_DIV32",
        round(q1_b[0] + 7.62, 4),
        round(q1_b[1] - 5.08, 4),
        angle=0,
        ref_offset=(2.54, -1.27),
        val_offset=(2.54, 1.27),
        ref_justify="left",
        val_justify="left",
    )
    q2_b = b.pin("DA4", "12", unit=2)
    b.wire(
        q2_b,
        (round(q2_b[0] + 7.62, 4), q2_b[1]),
        (round(q2_b[0] + 7.62, 4), round(q2_b[1] + 5.08, 4)),
    )
    b.place(
        "TP_DIV64",
        round(q2_b[0] + 7.62, 4),
        round(q2_b[1] + 5.08, 4),
        angle=180,
        ref_offset=(2.54, -1.27),
        val_offset=(2.54, 1.27),
        ref_justify="left",
        val_justify="left",
    )
    b.no_connect(b.pin("DA4", "13", unit=2))
    b.no_connect(b.pin("DA4", "14", unit=2))

    # Tempo LED driver (R54, VT16, R58, VD3)
    ty = 259.08
    b.place("R54", 190.50, ty, angle=90, ref_offset=(0.0, -2.54), val_offset=(0.0, 2.54))
    b.place(
        "VT16",
        208.28,
        ty,
        angle=0,
        ref_offset=(3.81, -2.54),
        val_offset=(3.81, 0.0),
        ref_justify="left",
        val_justify="left",
    )
    b.place(
        "R58",
        226.06,
        round(ty + 5.08, 4),
        angle=90,
        ref_offset=(0.0, -2.54),
        val_offset=(0.0, 2.54),
    )
    b.place(
        "VD3",
        243.84,
        round(ty + 5.08, 4),
        angle=180,
        ref_offset=(0.0, -2.54),
        val_offset=(0.0, 2.54),
    )
    b.wire(b.pin("R54", "1"), (177.80, ty))
    b.label("QUARTER", 177.80, ty, justify="left bottom")
    b.wire(b.pin("R54", "2"), b.pin("VT16", "1"))
    b.power("+12V", *b.pin("VT16", "3"))
    b.wire_vh(b.pin("VT16", "2"), b.pin("R58", "1"))
    b.wire(b.pin("R58", "2"), b.pin("VD3", "2"))
    vd3_k = b.pin("VD3", "1")
    b.wire(vd3_k, (round(vd3_k[0] + 5.08, 4), vd3_k[1]))
    b.power("GND", round(vd3_k[0] + 5.08, 4), vd3_k[1])

    # Hierarchical clock bus outputs
    for idx, cname in enumerate(("SIXTEENTH", "EIGHTH", "QUARTER", "HALF")):
        hy = round(210.82 + idx * 7.62, 4)
        b.wire((241.30, hy), (264.16, hy))
        b.label(cname, 241.30, hy, justify="left bottom")
        b.hierarchical_label(cname, 264.16, hy, shape="output", angle=0, justify="left")

    # --- Zone 6: DA5 Clock / Divider Output Buffers ---
    b.section_box("6. CLOCK / DIVIDER BUFFERS (DA5 TL074H)", 294.64, 139.70, 403.86, 243.84)
    buf_specs = (
        (1, "3", "2", "1", "SIXTEENTH", "R59", "XS9", 157.48),
        (2, "5", "6", "7", "EIGHTH", "R60", "XS2", 180.34),
        (3, "10", "9", "8", "QUARTER", "R61", "XS10", 203.20),
        (4, "12", "13", "14", "BAR", "R115", "XS16", 226.06),
    )
    for unit, p_in, p_fb, p_out, src_lbl, r_ref, xs_ref, by in buf_specs:
        b.place(
            "DA5", 332.74, by, unit=unit, angle=0, ref_offset=(0.0, -5.08), val_offset=(0.0, 5.08)
        )
        ip = b.pin("DA5", p_in, unit=unit)
        b.wire(ip, (312.42, ip[1]))
        b.label(src_lbl, 312.42, ip[1], justify="left bottom")
        fb = b.pin("DA5", p_fb, unit=unit)
        op = b.pin("DA5", p_out, unit=unit)
        b.wire(
            fb,
            (fb[0], round(by + 7.62, 4)),
            (round(op[0] + 2.54, 4), round(by + 7.62, 4)),
            (round(op[0] + 2.54, 4), op[1]),
            op,
        )
        _place_output_jack(b, r_ref, xs_ref, (round(op[0] + 2.54, 4), op[1]), 381.00, by)

    b.write(out_dir / f"{base_name}_power_clock.kicad_sch")


def _place_lfo_band(
    b: HierarchicalSchematicBuilder,
    y0: float,
    lfo_num: int,
    *,
    sw_ref: str,
    c_sync: str,
    r_sync_pd: str,
    r_sync_b: str,
    vd_vebo: str,
    vt_rst: str,
    r_rst_lim: str,
    sch_unit: int,
    sch_pins: tuple[str, str, str],
    int_unit: int,
    int_pins: tuple[str, str, str],
    buf_unit: int,
    buf_pins: tuple[str, str, str],
    r_sch_fb: str,
    r_sch_in: str,
    r_freq_min: str,
    r_freq_pot: str,
    c_int: str,
    tp_ref: str,
    c_dc: str,
    vd_clamp: str,
    vt_buf: str,
    r_depth: str,
    r_led: str,
    vd_led: str,
    r_out: str,
    xs_out: str,
) -> None:
    """Place one complete clock-syncable triangle LFO across a horizontal band at y0."""
    b.section_box(
        f"LFO {lfo_num} — SYNCABLE TRIANGLE CORE & UNIPOLAR OUTPUT",
        15.24,
        y0,
        403.86,
        round(y0 + 109.22, 4),
    )

    # SYNC switch (DPDT ON-ON-ON Type 1: u1 + u2 with .3<->.5 jumper)
    sy = round(y0 + 27.94, 4)
    b.place(sw_ref, 38.10, sy, unit=1, angle=180, ref_offset=(0.0, -5.08), val_offset=(0.0, 5.08))
    b.place(
        sw_ref,
        38.10,
        round(sy + 15.24, 4),
        unit=2,
        angle=180,
        ref_offset=(0.0, -5.08),
        val_offset=(0.0, 5.08),
    )
    p1 = b.pin(sw_ref, "1", unit=1)
    b.wire(p1, (22.86, p1[1]))
    b.label("QUARTER", 22.86, p1[1], justify="left bottom")
    p4 = b.pin(sw_ref, "4", unit=2)
    b.wire(p4, (22.86, p4[1]))
    b.label("HALF", 22.86, p4[1], justify="left bottom")
    b.no_connect(b.pin(sw_ref, "6", unit=2))
    p3 = b.pin(sw_ref, "3", unit=1)
    p5 = b.pin(sw_ref, "5", unit=2)
    b.wire(
        p3,
        (27.94, p3[1]),
        (27.94, round(sy + 7.62, 4)),
        (48.26, round(sy + 7.62, 4)),
        (48.26, p5[1]),
        p5,
    )

    # Hard-sync differentiator + VT reverse-V_EBO clamp
    b.place(c_sync, 58.42, sy, angle=90, ref_offset=(0.0, -2.54), val_offset=(0.0, 2.54))
    b.place(
        r_sync_pd,
        68.58,
        round(sy + 10.16, 4),
        angle=180,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.place(r_sync_b, 81.28, sy, angle=90, ref_offset=(0.0, -2.54), val_offset=(0.0, 2.54))
    b.place(
        vd_vebo,
        91.44,
        round(sy + 10.16, 4),
        angle=270,
        ref_offset=(2.54, -1.27),
        val_offset=(2.54, 1.27),
        ref_justify="left",
        val_justify="left",
    )
    b.place(
        vt_rst,
        104.14,
        sy,
        angle=0,
        ref_offset=(3.81, -2.54),
        val_offset=(3.81, 0.0),
        ref_justify="left",
        val_justify="left",
    )
    b.place(
        r_rst_lim,
        119.38,
        round(sy - 5.08, 4),
        angle=90,
        ref_offset=(0.0, -2.54),
        val_offset=(0.0, 2.54),
    )

    b.wire(b.pin(sw_ref, "2", unit=1), b.pin(c_sync, "1"))
    b.wire(b.pin(c_sync, "2"), b.pin(r_sync_b, "1"))
    b.wire((68.58, sy), b.pin(r_sync_pd, "2"))
    b.power("GND", *b.pin(r_sync_pd, "1"))
    b.wire(b.pin(r_sync_b, "2"), b.pin(vt_rst, "1"))
    b.wire((91.44, sy), b.pin(vd_vebo, "1"))
    b.power("GND", *b.pin(vd_vebo, "2"))
    b.wire(b.pin(vt_rst, "3"), b.pin(r_rst_lim, "1"))

    # Triangle core: Schmitt (DA1) + Integrator (DA1)
    core_y = round(y0 + 66.04, 4)
    sp, sn, so = sch_pins
    ip, in_, io = int_pins
    b.place(
        "DA1",
        99.06,
        core_y,
        unit=sch_unit,
        angle=0,
        ref_offset=(0.0, -5.08),
        val_offset=(0.0, 5.08),
    )
    b.place(
        r_sch_fb,
        99.06,
        round(core_y + 15.24, 4),
        angle=90,
        ref_offset=(0.0, -2.54),
        val_offset=(0.0, 2.54),
    )
    b.place(
        r_sch_in,
        76.20,
        round(core_y + 15.24, 4),
        angle=270,
        ref_offset=(0.0, -2.54),
        val_offset=(0.0, 2.54),
    )
    b.place(r_freq_min, 124.46, core_y, angle=90, ref_offset=(0.0, -2.54), val_offset=(0.0, 2.54))
    b.place(r_freq_pot, 147.32, core_y, angle=90, ref_offset=(0.0, -5.08), val_offset=(0.0, -7.62))
    b.place(
        "DA1",
        180.34,
        round(core_y - 2.54, 4),
        unit=int_unit,
        angle=0,
        ref_offset=(0.0, -5.08),
        val_offset=(0.0, 5.08),
    )
    b.place(
        c_int,
        180.34,
        round(core_y - 20.32, 4),
        angle=90,
        ref_offset=(0.0, -2.54),
        val_offset=(0.0, 2.54),
    )

    b.power("GND", *b.pin("DA1", sn, unit=sch_unit))
    sch_pos_pt = b.pin("DA1", sp, unit=sch_unit)
    b.wire(sch_pos_pt, (86.36, sch_pos_pt[1]), (86.36, round(core_y + 15.24, 4)))
    b.wire((86.36, round(core_y + 15.24, 4)), b.pin(r_sch_fb, "1"))
    b.wire((86.36, round(core_y + 15.24, 4)), b.pin(r_sch_in, "1"))
    b.wire(b.pin("DA1", so, unit=sch_unit), b.pin(r_freq_min, "1"))
    b.wire_hv(b.pin(r_sch_fb, "2"), (114.30, core_y))

    b.wire(b.pin(r_freq_min, "2"), b.pin(r_freq_pot, "1"))
    b.wire_hv(b.pin(r_freq_pot, "2"), (round(b.pin(r_freq_pot, "1")[0] - 2.54, 4), core_y))
    b.power("GND", *b.pin(r_freq_pot, "MP"))
    int_in_pt = b.pin("DA1", in_, unit=int_unit)
    b.wire(b.pin(r_freq_pot, "3"), int_in_pt)
    b.power("GND", *b.pin("DA1", ip, unit=int_unit))
    b.wire_vh(b.pin(c_int, "1"), (167.64, int_in_pt[1]))
    b.wire_hv(b.pin(vt_rst, "2"), (167.64, int_in_pt[1]))

    tri_pt = b.pin("DA1", io, unit=int_unit)
    b.wire(tri_pt, (205.74, tri_pt[1]))
    b.wire_hv(b.pin(c_int, "2"), (198.12, tri_pt[1]))
    b.wire_hv(b.pin(r_rst_lim, "2"), (198.12, tri_pt[1]))
    b.wire(
        b.pin(r_sch_in, "2"),
        (66.04, round(core_y + 15.24, 4)),
        (66.04, round(core_y + 27.94, 4)),
        (198.12, round(core_y + 27.94, 4)),
        (198.12, tri_pt[1]),
    )
    b.place(
        tp_ref,
        203.20,
        round(tri_pt[1] - 10.16, 4),
        angle=0,
        ref_offset=(2.54, -1.27),
        val_offset=(2.54, 1.27),
        ref_justify="left",
        val_justify="left",
    )
    b.wire((203.20, tri_pt[1]), b.pin(tp_ref, "1"))

    # DC Restorer + DEPTH + DA2C/D unity buffer + LED + Jack
    b.place(c_dc, 215.90, tri_pt[1], angle=90, ref_offset=(0.0, -2.54), val_offset=(0.0, 2.54))
    b.place(
        vd_clamp,
        226.06,
        round(tri_pt[1] + 10.16, 4),
        angle=270,
        ref_offset=(2.54, -1.27),
        val_offset=(2.54, 1.27),
        ref_justify="left",
        val_justify="left",
    )
    b.place(
        vt_buf,
        241.30,
        tri_pt[1],
        angle=0,
        ref_offset=(3.81, -2.54),
        val_offset=(3.81, 0.0),
        ref_justify="left",
        val_justify="left",
    )
    b.place(
        r_depth,
        261.62,
        round(tri_pt[1] + 15.24, 4),
        angle=0,
        mirror="x",
        ref_offset=(3.81, -2.54),
        val_offset=(3.81, 0.0),
        ref_justify="left",
        val_justify="left",
    )

    b.wire((205.74, tri_pt[1]), b.pin(c_dc, "1"))
    b.wire(b.pin(c_dc, "2"), b.pin(vt_buf, "1"))
    b.wire((226.06, tri_pt[1]), b.pin(vd_clamp, "1"))
    b.power("GND", *b.pin(vd_clamp, "2"))
    b.power("+12V", *b.pin(vt_buf, "3"))
    b.wire_hv(b.pin(vt_buf, "2"), b.pin(r_depth, "3"))
    b.power("GND", *b.pin(r_depth, "1"))
    b.power("GND", *b.pin(r_depth, "MP"))

    bp, bn, bo = buf_pins
    by = round(tri_pt[1] + 12.70, 4)
    b.place(
        "DA2", 297.18, by, unit=buf_unit, angle=0, ref_offset=(0.0, -5.08), val_offset=(0.0, 5.08)
    )
    b.wire_vh(b.pin(r_depth, "2"), b.pin("DA2", bp, unit=buf_unit))
    fb = b.pin("DA2", bn, unit=buf_unit)
    op = b.pin("DA2", bo, unit=buf_unit)
    b.wire(
        fb,
        (fb[0], round(by + 7.62, 4)),
        (round(op[0] + 5.08, 4), round(by + 7.62, 4)),
        (round(op[0] + 5.08, 4), op[1]),
        op,
    )
    _place_output_jack(b, r_out, xs_out, (round(op[0] + 5.08, 4), op[1]), 375.92, by)

    # LFO LED off DA2C/D output
    ly = round(by - 20.32, 4)
    b.place(r_led, 330.20, ly, angle=90, ref_offset=(0.0, -2.54), val_offset=(0.0, 2.54))
    b.place(vd_led, 347.98, ly, angle=180, ref_offset=(0.0, -2.54), val_offset=(0.0, 2.54))
    b.wire_vh((round(op[0] + 5.08, 4), op[1]), b.pin(r_led, "1"))
    b.wire(b.pin(r_led, "2"), b.pin(vd_led, "2"))
    vdl_k = b.pin(vd_led, "1")
    b.wire(vdl_k, (round(vdl_k[0] + 5.08, 4), vdl_k[1]))
    b.power("GND", round(vdl_k[0] + 5.08, 4), vdl_k[1])


def _build_lfos_sheet(
    out_dir: Path,
    base_name: str,
    parts_meta: dict[str, PartMetadata],
    top_uuid: str,
    sheet_uuid: str,
) -> None:
    """Sheet 3: Dual Clock-Syncable Triangle LFOs (DA1 + DA2C/D)."""
    b = HierarchicalSchematicBuilder(
        base_name,
        parts_meta,
        title="Drum Sequencer — Dual Clock-Syncable Triangle LFOs",
        sheet_uuid=sheet_uuid,
        instance_path=f"/{top_uuid}/{sheet_uuid}",
        emit_sheet_instances=False,
        **_COMMON_META,
    )

    _place_lfo_band(
        b,
        15.24,
        1,
        sw_ref="SW14",
        c_sync="C7",
        r_sync_pd="R100",
        r_sync_b="R25",
        vd_vebo="VD23",
        vt_rst="VT7",
        r_rst_lim="R27",
        sch_unit=3,
        sch_pins=("10", "9", "8"),
        int_unit=4,
        int_pins=("12", "13", "14"),
        buf_unit=3,
        buf_pins=("10", "9", "8"),
        r_sch_fb="R7",
        r_sch_in="R14",
        r_freq_min="R13",
        r_freq_pot="R1",
        c_int="C6",
        tp_ref="TP2",
        c_dc="C11",
        vd_clamp="VD10",
        vt_buf="VT10",
        r_depth="R4",
        r_led="R34",
        vd_led="VD1",
        r_out="R35",
        xs_out="XS7",
    )

    _place_lfo_band(
        b,
        129.54,
        2,
        sw_ref="SW15",
        c_sync="C25",
        r_sync_pd="R101",
        r_sync_b="R64",
        vd_vebo="VD24",
        vt_rst="VT17",
        r_rst_lim="R69",
        sch_unit=2,
        sch_pins=("5", "6", "7"),
        int_unit=1,
        int_pins=("3", "2", "1"),
        buf_unit=4,
        buf_pins=("12", "13", "14"),
        r_sch_fb="R57",
        r_sch_in="R63",
        r_freq_min="R62",
        r_freq_pot="R2",
        c_int="C24",
        tp_ref="TP3",
        c_dc="C26",
        vd_clamp="VD16",
        vt_buf="VT24",
        r_depth="R5",
        r_led="R76",
        vd_led="VD2",
        r_out="R77",
        xs_out="XS8",
    )

    b.section_box("DA1 POWER & SYNC CLOCK INPUTS", 15.24, 243.84, 152.40, 279.40)
    _place_opamp_power(b, "DA1", "C14", "C15", 50.80, 261.62)
    for idx, cname in enumerate(("QUARTER", "HALF")):
        hy = round(256.54 + idx * 10.16, 4)
        b.wire((101.60, hy), (124.46, hy))
        b.hierarchical_label(cname, 101.60, hy, shape="input", angle=180, justify="right")
        b.label(cname, 124.46, hy, justify="right bottom")

    b.write(out_dir / f"{base_name}_lfos.kicad_sch")


def _build_track_sheet(
    out_dir: Path,
    base_name: str,
    cfg: TrackRefs,
    parts_meta: dict[str, PartMetadata],
    top_uuid: str,
    sheet_uuid: str,
) -> None:
    """Sheets 4-7: One identical 16-bit cyclic shift-register Track (T1-T4)."""
    t = cfg.track_num
    da3_unit = t  # Track 1->u1, 2->u2, 3->u3, 4->u4
    b = HierarchicalSchematicBuilder(
        base_name,
        parts_meta,
        title=f"Drum Sequencer — Track {t} (Shift Reg, Gate & CV)",
        sheet_uuid=sheet_uuid,
        instance_path=f"/{top_uuid}/{sheet_uuid}",
        emit_sheet_instances=False,
        **_COMMON_META,
    )

    # --- Zone 1: Step Entry, Clear-Mode Logic & Clock/Length Switches ---
    b.section_box(f"1. TRACK {t} STEP ENTRY, CLEAR LOGIC & SWITCHES", 15.24, 15.24, 149.86, 279.40)

    # Hierarchical inputs
    in_specs = (
        (f"T{t}_TRIG_RAW", 35.56),
        ("CLEAR_MODE", 66.04),
        ("SIXTEENTH", 162.56),
        ("EIGHTH", 167.64),
    )
    for name, iy in in_specs:
        b.wire((30.48, iy), (43.18, iy))
        b.hierarchical_label(name, 30.48, iy, shape="input", angle=180, justify="right")
        b.label(name, 43.18, iy, justify="right bottom")

    # Debounce surge resistor + cap (R_deb, C_deb)
    b.place(cfg.r_deb, 58.42, 35.56, angle=90, ref_offset=(0.0, -2.54), val_offset=(0.0, 2.54))
    b.place(
        cfg.c_deb,
        68.58,
        45.72,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.wire((43.18, 35.56), b.pin(cfg.r_deb, "1"))
    b.wire(b.pin(cfg.r_deb, "2"), (88.90, 35.56))
    b.wire((68.58, 35.56), b.pin(cfg.c_deb, "1"))
    b.power("GND", *b.pin(cfg.c_deb, "2"))

    # Step-entry PNP gate (VT_entry, R_clr_pnp, R_pnp_pd, VD_entry)
    b.place(cfg.r_clr_pnp, 68.58, 66.04, angle=90, ref_offset=(0.0, -2.54), val_offset=(0.0, 2.54))
    b.place(
        cfg.r_pnp_pd,
        81.28,
        76.20,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.place(
        cfg.vt_entry,
        93.98,
        66.04,
        angle=0,
        mirror="x",
        ref_offset=(3.81, -2.54),
        val_offset=(3.81, 0.0),
        ref_justify="left",
        val_justify="left",
    )
    b.place(cfg.vd_entry, 114.30, 71.12, angle=180, ref_offset=(0.0, -2.54), val_offset=(0.0, 2.54))

    b.wire((43.18, 66.04), b.pin(cfg.r_clr_pnp, "1"))
    b.wire(b.pin(cfg.r_clr_pnp, "2"), b.pin(cfg.vt_entry, "1"))
    b.wire((81.28, 66.04), b.pin(cfg.r_pnp_pd, "1"))
    b.power("GND", *b.pin(cfg.r_pnp_pd, "2"))
    b.wire_hv((88.90, 35.56), b.pin(cfg.vt_entry, "2"))
    b.wire_vh(b.pin(cfg.vt_entry, "3"), b.pin(cfg.vd_entry, "2"))

    # Clear-mode feedback break (R_clr_npn, VT_clr, R_fb_pd, VT_fb, VD_fb, R_data_pd)
    b.place(cfg.r_clr_npn, 68.58, 99.06, angle=90, ref_offset=(0.0, -2.54), val_offset=(0.0, 2.54))
    b.place(
        cfg.vt_clr,
        88.90,
        99.06,
        angle=0,
        ref_offset=(3.81, -2.54),
        val_offset=(3.81, 0.0),
        ref_justify="left",
        val_justify="left",
    )
    b.place(
        cfg.r_fb_pd,
        96.52,
        119.38,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.place(
        cfg.vt_fb,
        111.76,
        111.76,
        angle=0,
        mirror="x",
        ref_offset=(3.81, -2.54),
        val_offset=(3.81, 0.0),
        ref_justify="left",
        val_justify="left",
    )
    b.place(cfg.vd_fb, 114.30, 93.98, angle=180, ref_offset=(0.0, -2.54), val_offset=(0.0, 2.54))
    b.place(
        cfg.r_data_pd,
        132.08,
        127.00,
        angle=0,
        ref_offset=(2.54, -1.27),
        val_offset=(2.54, 1.27),
        ref_justify="left",
        val_justify="left",
    )

    b.wire_vh((50.80, 66.04), b.pin(cfg.r_clr_npn, "1"))
    b.wire(b.pin(cfg.r_clr_npn, "2"), b.pin(cfg.vt_clr, "1"))
    b.wire((88.90, 35.56), (91.44, 35.56), (91.44, 88.90), b.pin(cfg.vt_clr, "3"))
    b.wire_vh(b.pin(cfg.vt_clr, "2"), b.pin(cfg.vt_fb, "1"))
    b.wire((96.52, 111.76), b.pin(cfg.r_fb_pd, "1"))
    b.power("GND", *b.pin(cfg.r_fb_pd, "2"))
    b.wire(b.pin(cfg.vd_fb, "2"), (101.60, 93.98))
    b.label(f"T{t}_FB_RAW", 101.60, 93.98, justify="left bottom")
    b.wire_hv(b.pin(cfg.vd_fb, "1"), b.pin(cfg.vt_fb, "2"))

    # DATA_IN bus
    b.wire(b.pin(cfg.vd_entry, "1"), (132.08, 71.12), (132.08, 116.84), b.pin(cfg.r_data_pd, "1"))
    b.wire_hv(b.pin(cfg.vt_fb, "3"), (132.08, 116.84))
    b.power("GND", *b.pin(cfg.r_data_pd, "2"))
    b.wire((132.08, 71.12), (144.78, 71.12))
    b.label(f"T{t}_DATA_IN", 144.78, 71.12, justify="right bottom")

    # HALF TIME switch (SW_half)
    b.place(cfg.sw_half, 78.74, 165.10, angle=180, ref_offset=(0.0, -5.08), val_offset=(0.0, 5.08))
    b.wire((43.18, 167.64), b.pin(cfg.sw_half, "1"))
    b.wire((43.18, 162.56), b.pin(cfg.sw_half, "3"))
    sw_out = b.pin(cfg.sw_half, "2")
    b.wire(sw_out, (104.14, sw_out[1]))
    b.label(f"T{t}_CLK", 104.14, sw_out[1], justify="right bottom")

    # LENGTH DPDT ON-ON-ON Type 1 (SW_len u1 + u2, .3<->.5 jumper)
    ly = 215.90
    b.place(
        cfg.sw_len, 78.74, ly, unit=1, angle=180, ref_offset=(0.0, -5.08), val_offset=(0.0, 5.08)
    )
    b.place(
        cfg.sw_len,
        78.74,
        round(ly + 17.78, 4),
        unit=2,
        angle=180,
        ref_offset=(0.0, -5.08),
        val_offset=(0.0, 5.08),
    )
    for pin_n, u, lbl in (
        ("1", 1, f"T{t}_STEP7"),
        ("4", 2, f"T{t}_STEP12"),
        ("6", 2, f"T{t}_STEP16"),
    ):
        pt = b.pin(cfg.sw_len, pin_n, unit=u)
        b.wire(pt, (45.72, pt[1]))
        b.label(lbl, 45.72, pt[1], justify="left bottom")
    p3 = b.pin(cfg.sw_len, "3", unit=1)
    p5 = b.pin(cfg.sw_len, "5", unit=2)
    b.wire(
        p3,
        (60.96, p3[1]),
        (60.96, round(ly + 8.89, 4)),
        (96.52, round(ly + 8.89, 4)),
        (96.52, p5[1]),
        p5,
    )
    fb_p = b.pin(cfg.sw_len, "2", unit=1)
    b.wire(fb_p, (104.14, fb_p[1]))
    b.label(f"T{t}_FB_RAW", 104.14, fb_p[1], justify="right bottom")

    # --- Zone 2: 16-Bit Cascaded Shift Registers (2x CD4015BM) ---
    b.section_box(
        f"2. TRACK {t} 16-BIT SHIFT REGISTERS ({cfg.dd_a}, {cfg.dd_b} CD4015BM)",
        157.48,
        15.24,
        292.10,
        279.40,
    )

    dd_positions = (
        (cfg.dd_a, 1, 195.58, 63.50),
        (cfg.dd_a, 2, 254.00, 63.50),
        (cfg.dd_b, 1, 195.58, 165.10),
        (cfg.dd_b, 2, 254.00, 165.10),
    )
    for dd_ref, unit, dx, dy in dd_positions:
        b.place(
            dd_ref,
            dx,
            dy,
            unit=unit,
            angle=0,
            ref_offset=(3.81, -12.70),
            val_offset=(3.81, 12.70),
            ref_justify="left",
            val_justify="left",
        )
        # Common u0 power pins on every unit
        vdd = b.pin(dd_ref, "16", unit=unit)
        vss = b.pin(dd_ref, "8", unit=unit)
        b.power("+12V", *vdd)
        b.power("GND", *vss)
        cp_pin = "9" if unit == 1 else "1"
        mr_pin = "6" if unit == 1 else "14"
        cp_pt = b.pin(dd_ref, cp_pin, unit=unit)
        b.wire(cp_pt, (round(cp_pt[0] - 10.16, 4), cp_pt[1]))
        b.label(f"T{t}_CLK", round(cp_pt[0] - 10.16, 4), cp_pt[1], justify="left bottom")
        mr_pt = b.pin(dd_ref, mr_pin, unit=unit)
        b.wire(mr_pt, (round(mr_pt[0] - 5.08, 4), mr_pt[1]))
        b.power("GND", round(mr_pt[0] - 5.08, 4), mr_pt[1])

    # Decoupling caps C_dec_a, C_dec_b
    for c_ref, cx in ((cfg.c_dec_a, 185.42), (cfg.c_dec_b, 226.06)):
        b.place(
            c_ref,
            cx,
            241.30,
            angle=0,
            ref_offset=(2.54, -1.27),
            val_offset=(2.54, 1.27),
            ref_justify="left",
            val_justify="left",
        )
        b.power("+12V", *b.pin(c_ref, "1"))
        b.power("GND", *b.pin(c_ref, "2"))

    # DD_A unit 1
    d_a1 = b.pin(cfg.dd_a, "7", unit=1)
    b.wire(d_a1, (round(d_a1[0] - 12.70, 4), d_a1[1]))
    b.label(f"T{t}_DATA_IN", round(d_a1[0] - 12.70, 4), d_a1[1], justify="left bottom")
    for pin_n, lbl in (("5", f"T{t}_STEP1"), ("3", f"T{t}_STEP3")):
        pt = b.pin(cfg.dd_a, pin_n, unit=1)
        b.wire(pt, (round(pt[0] + 10.16, 4), pt[1]))
        b.label(lbl, round(pt[0] + 10.16, 4), pt[1], justify="right bottom")
    b.no_connect(b.pin(cfg.dd_a, "4", unit=1))
    # Q4_A -> D_B (STEP4)
    q4_a1 = b.pin(cfg.dd_a, "10", unit=1)
    d_a2 = b.pin(cfg.dd_a, "15", unit=2)
    b.wire_hv(q4_a1, d_a2)
    b.label(f"T{t}_STEP4", round(q4_a1[0] + 10.16, 4), q4_a1[1], justify="bottom")

    # DD_A unit 2
    b.no_connect(b.pin(cfg.dd_a, "13", unit=2))
    for pin_n, lbl in (("12", f"T{t}_STEP6"), ("11", f"T{t}_STEP7"), ("2", f"T{t}_STEP8")):
        pt = b.pin(cfg.dd_a, pin_n, unit=2)
        b.wire(pt, (round(pt[0] + 10.16, 4), pt[1]))
        b.label(lbl, round(pt[0] + 10.16, 4), pt[1], justify="right bottom")

    # DD_B unit 1
    d_b1 = b.pin(cfg.dd_b, "7", unit=1)
    b.wire(d_b1, (round(d_b1[0] - 12.70, 4), d_b1[1]))
    b.label(f"T{t}_STEP8", round(d_b1[0] - 12.70, 4), d_b1[1], justify="left bottom")
    for pin_n in ("5", "4", "3"):
        b.no_connect(b.pin(cfg.dd_b, pin_n, unit=1))
    q4_b1 = b.pin(cfg.dd_b, "10", unit=1)
    d_b2 = b.pin(cfg.dd_b, "15", unit=2)
    b.wire_hv(q4_b1, d_b2)
    b.label(f"T{t}_STEP12", round(q4_b1[0] + 10.16, 4), q4_b1[1], justify="bottom")

    # DD_B unit 2
    for pin_n in ("13", "12", "11"):
        b.no_connect(b.pin(cfg.dd_b, pin_n, unit=2))
    q4_b2 = b.pin(cfg.dd_b, "2", unit=2)
    b.wire(q4_b2, (round(q4_b2[0] + 10.16, 4), q4_b2[1]))
    b.label(f"T{t}_STEP16", round(q4_b2[0] + 10.16, 4), q4_b2[1], justify="right bottom")

    # --- Zone 3: Clock-AND Gate Buffer (DA3), LED Driver & 4-Bit Weighted CV DAC ---
    b.section_box(f"3. TRACK {t} GATE OUT (DA3) & LED DRIVER", 299.72, 15.24, 403.86, 134.62)
    gy = 48.26
    in_p, in_n, out_p = (str(x) for x in cfg.da3_pins)
    b.place(
        cfg.r_and,
        320.04,
        round(gy - 2.54, 4),
        angle=270,
        ref_offset=(0.0, -2.54),
        val_offset=(0.0, 2.54),
    )
    b.place(
        cfg.vd_and,
        330.20,
        round(gy - 15.24, 4),
        angle=270,
        ref_offset=(2.54, -1.27),
        val_offset=(2.54, 1.27),
        ref_justify="left",
        val_justify="left",
    )
    b.place(
        "DA3", 345.44, gy, unit=da3_unit, angle=0, ref_offset=(0.0, -5.08), val_offset=(0.0, 5.08)
    )

    b.wire(b.pin(cfg.r_and, "2"), (304.80, round(gy - 2.54, 4)))
    b.label(f"T{t}_STEP1", 304.80, round(gy - 2.54, 4), justify="left bottom")
    b.wire(b.pin(cfg.r_and, "1"), b.pin("DA3", in_p, unit=da3_unit))
    b.wire((330.20, round(gy - 2.54, 4)), b.pin(cfg.vd_and, "2"))
    vk = b.pin(cfg.vd_and, "1")
    b.wire(vk, (vk[0], round(vk[1] - 5.08, 4)))
    b.label(f"T{t}_CLK", vk[0], round(vk[1] - 5.08, 4), justify="left bottom")

    fb = b.pin("DA3", in_n, unit=da3_unit)
    op = b.pin("DA3", out_p, unit=da3_unit)
    b.wire(
        fb,
        (fb[0], round(gy + 7.62, 4)),
        (round(op[0] + 5.08, 4), round(gy + 7.62, 4)),
        (round(op[0] + 5.08, 4), op[1]),
        op,
    )
    _place_output_jack(b, cfg.r_gate_out, cfg.xs_gate, (round(op[0] + 5.08, 4), op[1]), 391.16, gy)

    # In-button LED driver -> T*_LED_A hierarchical output
    ly = 99.06
    b.place(cfg.r_led_b, 325.12, ly, angle=90, ref_offset=(0.0, -2.54), val_offset=(0.0, 2.54))
    b.place(
        cfg.vt_led,
        342.90,
        ly,
        angle=0,
        ref_offset=(3.81, -2.54),
        val_offset=(3.81, 0.0),
        ref_justify="left",
        val_justify="left",
    )
    b.place(
        cfg.r_led_lim,
        360.68,
        round(ly + 5.08, 4),
        angle=90,
        ref_offset=(0.0, -2.54),
        val_offset=(0.0, 2.54),
    )
    b.wire(
        (round(op[0] + 5.08, 4), op[1]),
        (round(op[0] + 5.08, 4), 76.20),
        (312.42, 76.20),
        (312.42, ly),
        b.pin(cfg.r_led_b, "1"),
    )
    b.wire(b.pin(cfg.r_led_b, "2"), b.pin(cfg.vt_led, "1"))
    b.power("+12V", *b.pin(cfg.vt_led, "3"))
    b.wire_vh(b.pin(cfg.vt_led, "2"), b.pin(cfg.r_led_lim, "1"))
    b.wire(b.pin(cfg.r_led_lim, "2"), (381.00, round(ly + 5.08, 4)))
    b.hierarchical_label(
        f"T{t}_LED_A", 381.00, round(ly + 5.08, 4), shape="output", angle=0, justify="left"
    )

    # --- Zone 4: 4-Bit Weighted Stepped CV DAC ---
    b.section_box(f"4. TRACK {t} 4-BIT STEPPED CV DAC", 299.72, 142.24, 403.86, 241.30)
    dac_rows = (
        (cfg.r_dac_82k, f"T{t}_STEP6", 160.02),
        (cfg.r_dac_39k, f"T{t}_STEP4", 170.18),
        (cfg.r_dac_20k, f"T{t}_STEP3", 180.34),
        (cfg.r_dac_10k, f"T{t}_STEP1", 190.50),
    )
    sum_x = 335.28
    for r_ref, lbl, dy in dac_rows:
        b.place(r_ref, 322.58, dy, angle=90, ref_offset=(0.0, -2.54), val_offset=(0.0, 2.54))
        b.wire((304.80, dy), b.pin(r_ref, "1"))
        b.label(lbl, 304.80, dy, justify="left bottom")
        b.wire(b.pin(r_ref, "2"), (sum_x, dy))
    b.wire((sum_x, 160.02), (sum_x, 203.20))

    b.place(
        cfg.r_dac_pd,
        sum_x,
        210.82,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.wire((sum_x, 203.20), b.pin(cfg.r_dac_pd, "1"))
    b.power("GND", *b.pin(cfg.r_dac_pd, "2"))

    cv_y = 175.26
    b.place(
        cfg.vt_cv,
        353.06,
        cv_y,
        angle=0,
        ref_offset=(3.81, -2.54),
        val_offset=(3.81, 0.0),
        ref_justify="left",
        val_justify="left",
    )
    b.wire((sum_x, cv_y), b.pin(cfg.vt_cv, "1"))
    b.power("+12V", *b.pin(cfg.vt_cv, "3"))
    cv_e = b.pin(cfg.vt_cv, "2")
    b.place(
        cfg.r_cv_load,
        cv_e[0],
        round(cv_e[1] + 10.16, 4),
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.wire(cv_e, b.pin(cfg.r_cv_load, "1"))
    b.power("GND", *b.pin(cfg.r_cv_load, "2"))
    _place_output_jack(b, cfg.r_cv_out, cfg.xs_cv, cv_e, 391.16, round(cv_e[1] + 2.54, 4))

    b.write(out_dir / f"{base_name}_track_{t}.kicad_sch")


def build_drum_sequencer_schematic(out_dir: Path, base_name: str = "drum_sequencer") -> Path:
    """Generate the 7-sheet hierarchical KiCad 10 schematic for Drum Sequencer."""
    net_path = out_dir / f"{base_name}.net"
    parts_meta = load_netlist_parts_metadata(net_path)

    top_uuid = _det_uuid(f"root:{base_name}")
    sheet_uuids = {
        key: _det_uuid(f"sheet:{base_name}:{key}")
        for key in ("power_clock", "lfos", "track_1", "track_2", "track_3", "track_4")
    }

    root = HierarchicalSchematicBuilder(
        base_name,
        parts_meta,
        title="Drum Sequencer — 34 HP Module (Root Architecture)",
        sheet_uuid=top_uuid,
        **_COMMON_META,
    )

    # Left column: Power/Clock/Divider + Dual LFOs
    pc_pins = root.sheet(
        "Power, Riser & Clock/Divider",
        f"{base_name}_power_clock.kicad_sch",
        30.48,
        25.40,
        96.52,
        149.86,
        sheet_uuid=sheet_uuids["power_clock"],
        page="2",
        pins=[
            ("SIXTEENTH", "output", "right", 15.24),
            ("EIGHTH", "output", "right", 25.40),
            ("QUARTER", "output", "right", 35.56),
            ("HALF", "output", "right", 45.72),
            ("CLEAR_MODE", "output", "right", 55.88),
            ("T1_TRIG_RAW", "output", "right", 71.12),
            ("T1_LED_A", "input", "right", 81.28),
            ("T2_TRIG_RAW", "output", "right", 91.44),
            ("T2_LED_A", "input", "right", 101.60),
            ("T3_TRIG_RAW", "output", "right", 111.76),
            ("T3_LED_A", "input", "right", 121.92),
            ("T4_TRIG_RAW", "output", "right", 132.08),
            ("T4_LED_A", "input", "right", 142.24),
        ],
    )
    for name, pt in pc_pins.items():
        lx = round(pt[0] + 15.24, 4)
        root.wire(pt, (lx, pt[1]))
        root.label(name, lx, pt[1], justify="right bottom")

    lfo_pins = root.sheet(
        "Dual Syncable LFOs",
        f"{base_name}_lfos.kicad_sch",
        30.48,
        195.58,
        96.52,
        45.72,
        sheet_uuid=sheet_uuids["lfos"],
        page="3",
        pins=[
            ("QUARTER", "input", "right", 15.24),
            ("HALF", "input", "right", 30.48),
        ],
    )
    for name, pt in lfo_pins.items():
        lx = round(pt[0] + 15.24, 4)
        root.wire(pt, (lx, pt[1]))
        root.label(name, lx, pt[1], justify="right bottom")

    # Right column: Tracks 1-4
    for idx, cfg in enumerate(TRACK_CONFIGS):
        t = cfg.track_num
        ty = round(20.32 + idx * 58.42, 4)
        tpins = root.sheet(
            f"Track {t}",
            f"{base_name}_track_{t}.kicad_sch",
            203.20,
            ty,
            88.90,
            45.72,
            sheet_uuid=sheet_uuids[f"track_{t}"],
            page=str(4 + idx),
            pins=[
                ("SIXTEENTH", "input", "left", 7.62),
                ("EIGHTH", "input", "left", 15.24),
                ("CLEAR_MODE", "input", "left", 22.86),
                (f"T{t}_TRIG_RAW", "input", "left", 30.48),
                (f"T{t}_LED_A", "output", "left", 38.10),
            ],
        )
        for name, pt in tpins.items():
            lx = round(pt[0] - 15.24, 4)
            root.wire((lx, pt[1]), pt)
            root.label(name, lx, pt[1], justify="left bottom")

    # Write sub-sheets and root sheet
    _build_power_clock_sheet(out_dir, base_name, parts_meta, top_uuid, sheet_uuids["power_clock"])
    _build_lfos_sheet(out_dir, base_name, parts_meta, top_uuid, sheet_uuids["lfos"])
    for cfg in TRACK_CONFIGS:
        _build_track_sheet(
            out_dir,
            base_name,
            cfg,
            parts_meta,
            top_uuid,
            sheet_uuids[f"track_{cfg.track_num}"],
        )

    sch_path = out_dir / f"{base_name}.kicad_sch"
    root.write(sch_path)
    return sch_path


if __name__ == "__main__":
    from shared.circuits.env import configure_kicad_env

    configure_kicad_env()
    kicad_dir = Path(__file__).resolve().parent / "kicad"
    for stale in kicad_dir.glob("*.kicad_sch"):
        stale.unlink()
    sch = build_drum_sequencer_schematic(kicad_dir, "drum_sequencer")
    verify_schematic(sch, kicad_dir / "drum_sequencer.net")

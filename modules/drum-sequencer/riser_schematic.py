"""Deterministic KiCad 10 single-sheet A3 schematic generator for Drum Sequencer Cherry MX Riser."""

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
    SchematicBuilder,
    load_netlist_parts_metadata,
    load_skidl_parts_metadata,
    verify_schematic,
)

from shared.circuits.env import configure_kicad_env  # noqa: E402

configure_kicad_env()


def _place_switches(b: SchematicBuilder) -> dict[str, tuple[float, float]]:
    """Zone 1: SW9 (MODE) and SW10-SW13 (T1-T4 TRIG + integrated track LEDs)."""
    b.section_box("1. CHERRY MX PANEL SWITCHES & TRACK LEDS", 25.40, 25.40, 177.80, 236.22)

    sx = 96.52
    pwr_x = 76.20
    bus_exit_x = 165.10
    lbl_x = 132.08
    outputs: dict[str, tuple[float, float]] = {}

    # SW9: MODE momentary switch (+12V -> CLEAR_MODE)
    sw9_y = 53.34
    b.place(
        "SW9",
        sx,
        sw9_y,
        angle=0,
        ref_offset=(0.0, -7.62),
        val_offset=(0.0, 5.08),
        ref_justify="center",
        val_justify="center",
    )
    b.power("+12V", pwr_x, 45.72, angle=0)
    b.wire((pwr_x, 45.72), (pwr_x, sw9_y), b.pin("SW9", "1"))
    b.wire(b.pin("SW9", "2"), (bus_exit_x, sw9_y))
    b.label("CLEAR_MODE", lbl_x, sw9_y, justify="left bottom")
    outputs["CLEAR_MODE"] = (bus_exit_x, sw9_y)

    # SW10-SW13: T1-T4 TRIG momentary switches with integrated 3 mm THT LEDs
    track_switches = (
        ("SW10", "T1_TRIG", "T1_LED_A", 91.44),
        ("SW11", "T2_TRIG", "T2_LED_A", 129.54),
        ("SW12", "T3_TRIG", "T3_LED_A", 167.64),
        ("SW13", "T4_TRIG", "T4_LED_A", 205.74),
    )
    led_drop_x = 111.76
    for ref, trig_net, led_net, sy in track_switches:
        b.place(
            ref,
            sx,
            sy,
            angle=0,
            ref_offset=(0.0, -10.16),
            val_offset=(0.0, 6.35),
            ref_justify="center",
            val_justify="center",
        )
        p1 = b.pin(ref, "1")
        p2 = b.pin(ref, "2")
        p3 = b.pin(ref, "3")
        p4 = b.pin(ref, "4")

        vp_y = round(sy - 10.16, 4)
        gnd_y = round(sy + 7.62, 4)
        led_bus_y = round(sy + 7.62, 4)

        b.power("+12V", pwr_x, vp_y, angle=0)
        b.wire((pwr_x, vp_y), (pwr_x, p1[1]), p1)

        b.power("GND", pwr_x, gnd_y, angle=0)
        b.wire(p3, (pwr_x, p3[1]), (pwr_x, gnd_y))

        b.wire(p2, (bus_exit_x, p2[1]))
        b.label(trig_net, lbl_x, p2[1], justify="left bottom")
        outputs[trig_net] = (bus_exit_x, p2[1])

        b.wire(p4, (led_drop_x, p4[1]), (led_drop_x, led_bus_y), (bus_exit_x, led_bus_y))
        b.label(led_net, lbl_x, led_bus_y, justify="left bottom")
        outputs[led_net] = (bus_exit_x, led_bus_y)

    return outputs


def _place_interconnect(
    b: SchematicBuilder,
    outputs: dict[str, tuple[float, float]],
) -> None:
    """Zone 2: J_MX 1x12 vertical pin header mating to Drum Sequencer Main Board."""
    b.section_box("2. MAIN BOARD INTERCONNECT (1x12 HEADER)", 203.20, 25.40, 381.00, 236.22)

    b.place(
        "J_MX",
        325.12,
        132.08,
        angle=0,
        ref_offset=(5.08, -2.54),
        val_offset=(5.08, 2.54),
        ref_justify="left",
        val_justify="left",
    )

    # Power pins: Pin 1 (+12V) and Pins 11-12 (GND) with isolated PWR_FLAG taps
    pwr_x = 302.26
    p1 = b.pin("J_MX", "1")
    b.power("+12V", pwr_x, 99.06, angle=0, pwr_flag=True, pwr_flag_offset=(7.62, 0.0))
    b.wire(p1, (pwr_x, p1[1]), (pwr_x, 99.06))

    p11 = b.pin("J_MX", "11")
    p12 = b.pin("J_MX", "12")
    b.power("GND", pwr_x, 167.64, angle=0, pwr_flag=True, pwr_flag_offset=(7.62, 0.0))
    b.wire(p11, (pwr_x, p11[1]), (pwr_x, 167.64))
    b.wire(p12, (pwr_x, p12[1]))

    # Crossing-free symmetrical fan-in from Zone 1 switches to J_MX pins 2-10
    routes = (
        ("CLEAR_MODE", "2", 274.32),
        ("T1_TRIG", "3", 264.16),
        ("T1_LED_A", "4", 254.00),
        ("T2_TRIG", "5", 243.84),
        ("T2_LED_A", "6", 233.68),
        ("T3_TRIG", "7", 243.84),
        ("T3_LED_A", "8", 254.00),
        ("T4_TRIG", "9", 264.16),
        ("T4_LED_A", "10", 274.32),
    )
    for net_name, pin_num, turn_x in routes:
        src = outputs[net_name]
        dst = b.pin("J_MX", pin_num)
        b.wire(src, (turn_x, src[1]), (turn_x, dst[1]), dst)


def _place_notes(b: SchematicBuilder) -> None:
    """Zone 3: Bare THT riser assembly and interface notes."""
    b.section_box("3. RISER ASSEMBLY & INTERFACE NOTES", 25.40, 246.38, 281.94, 279.40)
    b.text(
        "Bare 2-layer THT Cherry MX Riser Daughterboard (hand-soldered; no SMD/PCBA).\n"
        "J_MX (1x12 2.54 mm vertical male pin header) mates to Main Board J_MX female socket.\n"
        "SW9 (MODE) & SW10-SW13 (T1-T4 TRIG): momentary switches to +12V; "
        "LED anodes driven via main-board 1k resistors.",
        30.48,
        264.16,
        size=1.524,
    )


def build_drum_sequencer_riser_schematic(
    out_dir: Path,
    base_name: str = "drum_sequencer_riser",
) -> Path:
    """Build the single-sheet A3 KiCad 10 schematic for Drum Sequencer Cherry MX Riser."""
    parts_meta = load_skidl_parts_metadata()
    if not parts_meta:
        parts_meta = load_netlist_parts_metadata(out_dir / f"{base_name}.net")

    b = SchematicBuilder(
        project_name=base_name,
        parts_meta=parts_meta,
        paper="A3",
        title="Konstruct-8 Drum Sequencer — Cherry MX Riser",
        date="2026-12-14",
        rev="v1.0",
        company="Konstruct-8 Rebuild",
        comments={
            1: "Bare 2-layer THT Daughterboard (SW9 MODE + SW10-SW13 T1-T4 TRIG w/ LEDs)",
            2: "1x12 2.54 mm Vertical Interconnect (J_MX) to Drum Sequencer Main Board",
        },
    )

    outputs = _place_switches(b)
    _place_interconnect(b, outputs)
    _place_notes(b)

    sch_path = out_dir / f"{base_name}.kicad_sch"
    b.write(sch_path)
    return sch_path


if __name__ == "__main__":
    kicad_dir = Path(__file__).resolve().parent / "kicad_riser"
    for stale in kicad_dir.glob("*.kicad_sch"):
        stale.unlink()
    sch = build_drum_sequencer_riser_schematic(kicad_dir, "drum_sequencer_riser")
    verify_schematic(sch, kicad_dir / "drum_sequencer_riser.net")

"""Deterministic KiCad 10 7-sheet hierarchical A3 schematic generator for Combined unit."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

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
    load_skidl_parts_metadata,
    verify_schematic,
)

from shared.circuits.hier_sch import (  # noqa: E402
    HierarchicalSchematicBuilder,
    ScopedSheetProxy,
)


def _load_module_schematic(module_dir_name: str, alias: str) -> ModuleType:
    """Import a standalone module's `schematic.py` under a unique module alias."""
    path = REPO_ROOT / "modules" / module_dir_name / "schematic.py"
    spec = importlib.util.spec_from_file_location(alias, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_KICK_SCH = _load_module_schematic("kick-drum", "_standalone_kick_sch")
_SNARE_SCH = _load_module_schematic("snare-drum", "_standalone_snare_sch")
_HHAT_SCH = _load_module_schematic("hi-hat", "_standalone_hhat_sch")
_FM_SCH = _load_module_schematic("fm-drum", "_standalone_fm_sch")
_MIXER_SCH = _load_module_schematic("output-mixer-2", "_standalone_mixer_sch")

_COMMON_META = {
    "paper": "A3",
    "rev": "v1.0",
    "company": "Konstruct-8 Rebuild",
    "comments": {
        1: "Konstruct-8 54 HP Combined Unit (Kick + Snare + Hi-Hat + FM Drum + Output Mixer 2)",
        2: "SS34 + 6x Star Rails | 8x TL074H + OPA1688IDR + CD40106BM | 73 Panel I/O",
    },
}


def _place_ic_power_unit(
    b: HierarchicalSchematicBuilder,
    ic_ref: str,
    unit: int,
    p_pin: str,
    n_pin: str,
    cp_ref: str,
    cn_ref: str,
    vp_lbl: str,
    vm_lbl: str,
    ix: float,
    iy: float,
) -> None:
    """Place an IC power unit with local 100nF +-12V decoupling caps and rail labels."""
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


def _build_power_sheet(
    out_dir: Path,
    base_name: str,
    parts_meta: dict[str, PartMetadata],
    top_uuid: str,
    sheet_uuid: str,
) -> Path:
    """Build Page 2: Shared J_PWR + SS34 + 100uF/35V entry and 6 star-branched RC filters."""
    b = HierarchicalSchematicBuilder(
        project_name=base_name,
        parts_meta=parts_meta,
        title="Konstruct-8 Combined Unit — Star Power Distribution",
        sheet_uuid=sheet_uuid,
        instance_path=f"/{top_uuid}/{sheet_uuid}",
        emit_sheet_instances=False,
        **_COMMON_META,
    )

    # Zone 1: Shared Power Entry, SS34 Schottkys, 100uF/35V Reservoirs & Raw/GND TPs
    b.section_box(
        "1. SHARED +-12V POWER ENTRY, SS34 PROTECTION & BULK RESERVOIRS",
        15.24,
        15.24,
        132.08,
        281.94,
    )
    b.place(
        "J_PWR",
        33.02,
        76.20,
        mirror="x",
        ref_offset=(0.0, -17.78),
        val_offset=(0.0, -15.24),
        ref_justify="center",
        val_justify="center",
    )
    b.wire(
        b.pin("J_PWR", "9"),
        (27.94, 63.50),
        (45.72, 63.50),
        (45.72, 71.12),
        b.pin("J_PWR", "10"),
    )
    b.wire(b.pin("J_PWR", "7"), (24.13, 73.66), (24.13, 101.60))
    b.wire(b.pin("J_PWR", "5"), (24.13, 76.20))
    b.wire(b.pin("J_PWR", "3"), (24.13, 78.74))
    b.wire(b.pin("J_PWR", "8"), (44.45, 73.66), (44.45, 96.52), (24.13, 96.52))
    b.wire(b.pin("J_PWR", "6"), (44.45, 76.20))
    b.wire(b.pin("J_PWR", "4"), (44.45, 78.74))
    b.power("GND", 24.13, 101.60, angle=0)

    b.wire(b.pin("J_PWR", "1"), (27.94, 88.90), (40.64, 88.90), b.pin("J_PWR", "2"))
    b.wire((40.64, 88.90), (40.64, 114.30))

    # +12V entry: VD_PWR_POS -> C_BULK_P, C_ENT_P, PWR_PROT_POS
    b.place(
        "VD_PWR_POS",
        58.42,
        55.88,
        angle=180,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((45.72, 63.50), (45.72, 55.88), b.pin("VD_PWR_POS", "2"))

    b.place(
        "C_BULK_P",
        74.93,
        66.04,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 74.93, 73.66, angle=0)
    b.wire(b.pin("VD_PWR_POS", "1"), (74.93, 55.88), b.pin("C_BULK_P", "1"))
    b.wire(b.pin("C_BULK_P", "2"), (74.93, 73.66))

    b.place("C_ENT_P", 88.90, 66.04, angle=0, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 88.90, 73.66, angle=0)
    b.wire((74.93, 55.88), (88.90, 55.88), b.pin("C_ENT_P", "1"))
    b.wire(b.pin("C_ENT_P", "2"), (88.90, 73.66))

    b.pwr_flag(102.87, 49.53, angle=0)
    b.wire((88.90, 55.88), (102.87, 55.88), (102.87, 49.53))
    b.wire((102.87, 55.88), (121.92, 55.88))
    b.label("PWR_PROT_POS", 121.92, 55.88, justify="right bottom")

    # -12V entry: VD_PWR_NEG -> C_BULK_N, C_ENT_N, PWR_PROT_NEG
    b.place(
        "VD_PWR_NEG",
        58.42,
        114.30,
        angle=0,
        ref_offset=(0.0, -3.81),
        val_offset=(0.0, 3.81),
        ref_justify="center",
        val_justify="center",
    )
    b.wire((40.64, 114.30), b.pin("VD_PWR_NEG", "1"))

    b.place(
        "C_BULK_N",
        74.93,
        104.14,
        angle=0,
        ref_offset=(-2.54, -1.27),
        val_offset=(-2.54, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.power("GND", 74.93, 96.52, angle=180)
    b.wire(b.pin("VD_PWR_NEG", "2"), (74.93, 114.30), b.pin("C_BULK_N", "2"))
    b.wire(b.pin("C_BULK_N", "1"), (74.93, 96.52))

    b.place("C_ENT_N", 88.90, 104.14, angle=180, ref_offset=(2.54, -1.27), val_offset=(2.54, 1.27))
    b.power("GND", 88.90, 96.52, angle=180)
    b.wire((74.93, 114.30), (88.90, 114.30), b.pin("C_ENT_N", "1"))
    b.wire(b.pin("C_ENT_N", "2"), (88.90, 96.52))

    b.pwr_flag(102.87, 120.65, angle=180)
    b.wire((88.90, 114.30), (102.87, 114.30), (102.87, 120.65))
    b.wire((102.87, 114.30), (121.92, 114.30))
    b.label("PWR_PROT_NEG", 121.92, 114.30, justify="right bottom")

    # Entry & distributed ground test points + single GND PWR_FLAG
    b.place(
        "TP_P12_RAW", 33.02, 154.94, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27)
    )
    b.wire((33.02, 162.56), b.pin("TP_P12_RAW", "1"))
    b.label("PWR_PROT_POS", 33.02, 162.56, justify="left bottom")

    b.place(
        "TP_N12_RAW", 33.02, 187.96, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27)
    )
    b.wire((33.02, 195.58), b.pin("TP_N12_RAW", "1"))
    b.label("PWR_PROT_NEG", 33.02, 195.58, justify="left bottom")

    b.place("TP_GND_L", 33.02, 223.52, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
    b.power("GND", 33.02, 231.14, angle=0, pwr_flag=True, pwr_flag_offset=(5.08, 0.0))
    b.wire(b.pin("TP_GND_L", "1"), (33.02, 231.14))

    b.place("TP_GND_R", 76.20, 223.52, angle=0, ref_offset=(2.54, -3.81), val_offset=(2.54, -1.27))
    b.power("GND", 76.20, 231.14, angle=0)
    b.wire(b.pin("TP_GND_R", "1"), (76.20, 231.14))

    # Zone 2: Six Star-Branched 10R + 47uF/35V RC Rail Domains (2 cols x 3 rows)
    b.section_box(
        "2. SIX STAR-BRANCHED 10R + 47uF/35V RC RAIL DOMAINS",
        139.70,
        15.24,
        403.86,
        243.84,
    )

    branch_grid = (
        ("K", "KICK", 147.32, 31.75),
        ("S", "SNARE", 147.32, 102.87),
        ("H", "HHAT", 147.32, 173.99),
        ("F", "FM", 276.86, 31.75),
        ("M", "MIX", 276.86, 102.87),
        ("HP", "HP", 276.86, 173.99),
    )
    for code, suffix, bx, by in branch_grid:
        rp_ref = f"R_PWR_{code}_P"
        rn_ref = f"R_PWR_{code}_N"
        cp_ref = f"C_PWR_{code}_P"
        cn_ref = f"C_PWR_{code}_N"
        cdp_ref = f"C_DEC_{code}_P"
        cdn_ref = f"C_DEC_{code}_N"
        tpp_ref = f"TP_P12_{suffix}"
        tpn_ref = f"TP_N12_{suffix}"
        vp_name = f"+12V_{suffix}"
        vm_name = f"-12V_{suffix}"

        yp = by
        yn = round(by + 40.64, 4)

        # Positive branch
        b.label("PWR_PROT_POS", bx, yp, justify="left bottom")
        b.place(
            rp_ref,
            round(bx + 17.78, 4),
            yp,
            angle=90,
            ref_offset=(0.0, -3.81),
            val_offset=(0.0, 3.81),
            ref_justify="center",
            val_justify="center",
        )
        b.wire((bx, yp), b.pin(rp_ref, "1"))

        cpx = round(bx + 35.56, 4)
        b.place(
            cp_ref,
            cpx,
            round(yp + 8.89, 4),
            angle=0,
            ref_offset=(-2.54, -1.27),
            val_offset=(-2.54, 1.27),
            ref_justify="right",
            val_justify="right",
        )
        b.power("GND", cpx, round(yp + 16.51, 4), angle=0)
        b.wire(b.pin(rp_ref, "2"), (cpx, yp), b.pin(cp_ref, "1"))
        b.wire(b.pin(cp_ref, "2"), (cpx, round(yp + 16.51, 4)))

        cdpx = round(bx + 52.07, 4)
        b.place(
            cdp_ref,
            cdpx,
            round(yp + 8.89, 4),
            angle=0,
            ref_offset=(2.54, -1.27),
            val_offset=(2.54, 1.27),
        )
        b.power("GND", cdpx, round(yp + 16.51, 4), angle=0)
        b.wire((cpx, yp), (cdpx, yp), b.pin(cdp_ref, "1"))
        b.wire(b.pin(cdp_ref, "2"), (cdpx, round(yp + 16.51, 4)))

        tppx = round(bx + 69.85, 4)
        b.place(
            tpp_ref,
            tppx,
            round(yp - 6.35, 4),
            angle=0,
            ref_offset=(2.54, -2.54),
            val_offset=(2.54, 0.0),
        )
        b.wire((cdpx, yp), (tppx, yp), b.pin(tpp_ref, "1"))

        flpx = round(bx + 80.01, 4)
        b.pwr_flag(flpx, round(yp - 6.35, 4), angle=0)
        b.wire((tppx, yp), (flpx, yp), (flpx, round(yp - 6.35, 4)))

        hpx = round(bx + 92.71, 4)
        b.wire((flpx, yp), (hpx, yp))
        b.hierarchical_label(vp_name, hpx, yp, shape="passive", angle=0, justify="left")

        # Negative branch
        b.label("PWR_PROT_NEG", bx, yn, justify="left bottom")
        b.place(
            rn_ref,
            round(bx + 17.78, 4),
            yn,
            angle=90,
            ref_offset=(0.0, -3.81),
            val_offset=(0.0, 3.81),
            ref_justify="center",
            val_justify="center",
        )
        b.wire((bx, yn), b.pin(rn_ref, "1"))

        b.place(
            cn_ref,
            cpx,
            round(yn - 8.89, 4),
            angle=0,
            ref_offset=(-2.54, -1.27),
            val_offset=(-2.54, 1.27),
            ref_justify="right",
            val_justify="right",
        )
        b.power("GND", cpx, round(yn - 16.51, 4), angle=180)
        b.wire(b.pin(rn_ref, "2"), (cpx, yn), b.pin(cn_ref, "2"))
        b.wire(b.pin(cn_ref, "1"), (cpx, round(yn - 16.51, 4)))

        b.place(
            cdn_ref,
            cdpx,
            round(yn - 8.89, 4),
            angle=180,
            ref_offset=(2.54, -1.27),
            val_offset=(2.54, 1.27),
        )
        b.power("GND", cdpx, round(yn - 16.51, 4), angle=180)
        b.wire((cpx, yn), (cdpx, yn), b.pin(cdn_ref, "1"))
        b.wire(b.pin(cdn_ref, "2"), (cdpx, round(yn - 16.51, 4)))

        b.place(
            tpn_ref,
            tppx,
            round(yn + 6.35, 4),
            angle=180,
            ref_offset=(2.54, 1.27),
            val_offset=(2.54, 3.81),
        )
        b.wire((cdpx, yn), (tppx, yn), b.pin(tpn_ref, "1"))

        b.pwr_flag(flpx, round(yn + 6.35, 4), angle=180)
        b.wire((tppx, yn), (flpx, yn), (flpx, round(yn + 6.35, 4)))

        b.wire((flpx, yn), (hpx, yn))
        b.hierarchical_label(vm_name, hpx, yn, shape="passive", angle=0, justify="left")

    sch_path = out_dir / "combined_power.kicad_sch"
    b.write(sch_path)
    return sch_path


def _build_kick_sheet(
    out_dir: Path,
    base_name: str,
    parts_meta: dict[str, PartMetadata],
    top_uuid: str,
    sheet_uuid: str,
) -> Path:
    """Build Page 3: Kick Drum Voice sub-sheet reusing standalone Kick zones."""
    b = HierarchicalSchematicBuilder(
        project_name=base_name,
        parts_meta=parts_meta,
        title="Konstruct-8 Combined Unit — Kick Drum",
        sheet_uuid=sheet_uuid,
        instance_path=f"/{top_uuid}/{sheet_uuid}",
        emit_sheet_instances=False,
        **_COMMON_META,
    )
    proxy = ScopedSheetProxy(
        b,
        ref_prefix="K_",
        tp_map={
            "TP1": None,
            "TP2": "TP_K_RES",
            "TP3": None,
            "TP4": None,
            "TP5": "TP_K_TRIG",
            "TP6": "TP_K_OUT",
        },
        rail_map={"+12V": "+12V_KICK", "-12V": "-12V_KICK"},
    )
    _KICK_SCH._place_zone_1_trigger_accent(proxy, acc_tip_label="KICK_ACC_T")
    _KICK_SCH._place_zone_2_pitch_envelope(proxy)
    _KICK_SCH._place_zone_3_resonator_decay(proxy)
    _KICK_SCH._place_zone_4_tone_distortion(proxy, audio_out_label="KICK_PRE_OUT")
    _KICK_SCH._place_zone_6_led_indicator(proxy)

    b.section_box("5. KICK IC POWER & DECOUPLING (+-12V_KICK)", 17.78, 160.02, 154.94, 276.86)
    b.hierarchical_label("+12V_KICK", 44.45, 195.58, shape="passive", angle=180, justify="right")
    b.wire((44.45, 195.58), (64.77, 195.58))
    b.label("+12V_KICK", 64.77, 195.58, justify="right bottom")

    b.hierarchical_label("-12V_KICK", 44.45, 220.98, shape="passive", angle=180, justify="right")
    b.wire((44.45, 220.98), (64.77, 220.98))
    b.label("-12V_KICK", 64.77, 220.98, justify="right bottom")

    _place_ic_power_unit(
        b, "K_U1", 5, "4", "11", "K_C6", "K_C7", "+12V_KICK", "-12V_KICK", 116.84, 208.28
    )

    sch_path = out_dir / "combined_kick.kicad_sch"
    b.write(sch_path)
    return sch_path


def _build_snare_sheet(
    out_dir: Path,
    base_name: str,
    parts_meta: dict[str, PartMetadata],
    top_uuid: str,
    sheet_uuid: str,
) -> Path:
    """Build Page 4: Snare Drum Voice sub-sheet reusing standalone Snare zones."""
    b = HierarchicalSchematicBuilder(
        project_name=base_name,
        parts_meta=parts_meta,
        title="Konstruct-8 Combined Unit — Snare Drum",
        sheet_uuid=sheet_uuid,
        instance_path=f"/{top_uuid}/{sheet_uuid}",
        emit_sheet_instances=False,
        **_COMMON_META,
    )
    proxy = ScopedSheetProxy(
        b,
        ref_prefix="S_",
        tp_map={
            "TP1": None,
            "TP2": None,
            "TP3": None,
            "TP4": "TP_S_NOISE",
            "TP5": "TP_S_TRIG",
            "TP6": None,
            "TP7": "TP_S_HPF",
        },
        rail_map={"+12V": "+12V_SNARE", "-12V": "-12V_SNARE"},
    )
    _SNARE_SCH._place_zone_1_trigger_accent_led(
        proxy,
        acc_norm_label="ACC_NORM_IN",
        acc_tip_label="SNARE_ACC_T",
    )
    _SNARE_SCH._place_zone_2_noise_vca_hpf(proxy)
    _SNARE_SCH._place_zone_3_body_decay_attack_tunecv(proxy)
    _SNARE_SCH._place_zone_5_output_mixer(proxy, audio_out_label="SNARE_PRE_OUT")

    b.section_box("4. SNARE IC POWER & DECOUPLING (+-12V_SNARE)", 17.78, 180.34, 152.40, 283.21)
    b.hierarchical_label("+12V_SNARE", 44.45, 212.09, shape="passive", angle=180, justify="right")
    b.wire((44.45, 212.09), (64.77, 212.09))
    b.label("+12V_SNARE", 64.77, 212.09, justify="right bottom")

    b.hierarchical_label("-12V_SNARE", 44.45, 237.49, shape="passive", angle=180, justify="right")
    b.wire((44.45, 237.49), (64.77, 237.49))
    b.label("-12V_SNARE", 64.77, 237.49, justify="right bottom")

    _place_ic_power_unit(
        b, "S_U1", 5, "4", "11", "S_C2", "S_C3", "+12V_SNARE", "-12V_SNARE", 99.06, 224.79
    )
    _place_ic_power_unit(
        b, "S_U2", 5, "4", "11", "S_C4", "S_C5", "+12V_SNARE", "-12V_SNARE", 137.16, 224.79
    )

    sch_path = out_dir / "combined_snare.kicad_sch"
    b.write(sch_path)
    return sch_path


def _build_hi_hat_sheet(
    out_dir: Path,
    base_name: str,
    parts_meta: dict[str, PartMetadata],
    top_uuid: str,
    sheet_uuid: str,
) -> Path:
    """Build Page 5: Hi-Hat Voice sub-sheet reusing standalone Hi-Hat zones."""
    b = HierarchicalSchematicBuilder(
        project_name=base_name,
        parts_meta=parts_meta,
        title="Konstruct-8 Combined Unit — Hi-Hat",
        sheet_uuid=sheet_uuid,
        instance_path=f"/{top_uuid}/{sheet_uuid}",
        emit_sheet_instances=False,
        **_COMMON_META,
    )
    proxy = ScopedSheetProxy(
        b,
        ref_prefix="H_",
        tp_map={
            "TP1": None,
            "TP2": None,
            "TP3": None,
            "TP4": "TP_H_TRIG",
            "TP5": "TP_H_VDD",
            "TP6": None,
            "TP7": "TP_H_OUT",
        },
        rail_map={"+12V": "+12V_HHAT", "-12V": "-12V_HHAT"},
    )
    _HHAT_SCH._place_zone_1_tune_and_oscillators(proxy)
    _HHAT_SCH._place_zone_2_bpf_vca_hpf(proxy, audio_out_label="HHAT_PRE_OUT")
    _HHAT_SCH._place_zone_3_trigger_accent_led(
        proxy,
        acc_norm_label="ACC_NORM_IN",
        acc_tip_label="HHAT_ACC_T",
    )
    _HHAT_SCH._place_zone_4_decay_envelope(proxy)

    b.section_box("5. HI-HAT IC POWER & DECOUPLING (+-12V_HHAT)", 292.10, 148.59, 403.86, 245.11)
    b.hierarchical_label("+12V_HHAT", 316.23, 181.61, shape="passive", angle=180, justify="right")
    b.wire((316.23, 181.61), (332.74, 181.61))
    b.label("+12V_HHAT", 332.74, 181.61, justify="right bottom")

    b.hierarchical_label("-12V_HHAT", 316.23, 207.01, shape="passive", angle=180, justify="right")
    b.wire((316.23, 207.01), (332.74, 207.01))
    b.label("-12V_HHAT", 332.74, 207.01, justify="right bottom")

    _place_ic_power_unit(
        b, "H_U1", 5, "4", "11", "H_C17", "H_C18", "+12V_HHAT", "-12V_HHAT", 367.03, 194.31
    )

    b.place(
        "H_DD1",
        393.70,
        194.31,
        unit=7,
        angle=0,
        ref_offset=(-6.35, -1.27),
        val_offset=(-6.35, 1.27),
        ref_justify="right",
        val_justify="right",
    )
    b.wire(b.pin("H_DD1", "14", unit=7), (393.70, 176.53))
    b.label("DD1_VDD", 393.70, 176.53, justify="right bottom")
    b.pwr_flag(397.51, 176.53, angle=0)
    b.wire((393.70, 176.53), (397.51, 176.53))
    b.power("GND", 393.70, 209.55, angle=0)
    b.wire(b.pin("H_DD1", "7", unit=7), (393.70, 209.55))

    sch_path = out_dir / "combined_hi_hat.kicad_sch"
    b.write(sch_path)
    return sch_path


def _build_fm_drum_sheet(
    out_dir: Path,
    base_name: str,
    parts_meta: dict[str, PartMetadata],
    top_uuid: str,
    sheet_uuid: str,
) -> Path:
    """Build Page 6: FM Drum Voice sub-sheet reusing standalone FM Drum zones."""
    b = HierarchicalSchematicBuilder(
        project_name=base_name,
        parts_meta=parts_meta,
        title="Konstruct-8 Combined Unit — FM Drum",
        sheet_uuid=sheet_uuid,
        instance_path=f"/{top_uuid}/{sheet_uuid}",
        emit_sheet_instances=False,
        **_COMMON_META,
    )
    proxy = ScopedSheetProxy(
        b,
        ref_prefix="F_",
        tp_map={
            "TP_TRIG": None,
            "TP_ACC": "TP_F_TRIG",
            "TP1": None,
            "TP2": None,
            "TP3": None,
            "TP4": "TP_F_VCO1",
            "TP5": None,
            "TP6": None,
            "TP7": "TP_F_ENV",
            "TP8": None,
            "TP9": None,
            "TP_VCA": "TP_F_VCA",
        },
        rail_map={"+12V": "+12V_FM", "-12V": "-12V_FM"},
    )
    _FM_SCH._place_zone_1_trigger_accent_led(proxy, acc_norm_label="ACC_NORM_IN")
    _FM_SCH._place_zone_2_pitch_and_vcos(proxy)
    _FM_SCH._place_zone_3_shaper_rm_hpf(proxy)
    _FM_SCH._place_zone_4_decay_vca_output(proxy, audio_out_label="FM_PRE_OUT")

    b.section_box("5. FM DRUM IC POWER & DECOUPLING (+-12V_FM)", 292.10, 148.59, 403.86, 245.11)
    b.hierarchical_label("+12V_FM", 312.42, 181.61, shape="passive", angle=180, justify="right")
    b.wire((312.42, 181.61), (326.39, 181.61))
    b.label("+12V_FM", 326.39, 181.61, justify="right bottom")

    b.hierarchical_label("-12V_FM", 312.42, 207.01, shape="passive", angle=180, justify="right")
    b.wire((312.42, 207.01), (326.39, 207.01))
    b.label("-12V_FM", 326.39, 207.01, justify="right bottom")

    _place_ic_power_unit(
        b, "F_U1", 5, "4", "11", "F_C9", "F_C10", "+12V_FM", "-12V_FM", 358.14, 194.31
    )
    _place_ic_power_unit(
        b, "F_U2", 5, "4", "11", "F_C12", "F_C13", "+12V_FM", "-12V_FM", 392.43, 194.31
    )

    sch_path = out_dir / "combined_fm_drum.kicad_sch"
    b.write(sch_path)
    return sch_path


def _build_mixer_sheet(
    out_dir: Path,
    base_name: str,
    parts_meta: dict[str, PartMetadata],
    top_uuid: str,
    sheet_uuid: str,
) -> Path:
    """Build Page 7: Output Mixer 2 sub-sheet reusing standalone Mixer zones."""
    b = HierarchicalSchematicBuilder(
        project_name=base_name,
        parts_meta=parts_meta,
        title="Konstruct-8 Combined Unit — Output Mixer 2",
        sheet_uuid=sheet_uuid,
        instance_path=f"/{top_uuid}/{sheet_uuid}",
        emit_sheet_instances=False,
        **_COMMON_META,
    )
    proxy = ScopedSheetProxy(
        b,
        ref_prefix="M_",
        tp_map={
            "TP1": "TP_M_DRY",
            "TP2": "TP_M_DRV",
            "TP_SEND": "TP_M_SEND",
            "TP_INS": None,
            "TP_POST": "TP_M_POST",
        },
        rail_map={
            "+12V_MIX": "+12V_MIX",
            "-12V_MIX": "-12V_MIX",
            "+12V_HP": "+12V_HP",
            "-12V_HP": "-12V_HP",
        },
    )
    _MIXER_SCH._place_zone_1_inputs(
        proxy,
        in_norm_labels=("IN1_NORM", "IN2_NORM", "IN3_NORM", "IN4_NORM"),
    )
    _MIXER_SCH._place_zone_2_summers_aux(proxy)
    _MIXER_SCH._place_zone_3_overdrive(proxy)
    _MIXER_SCH._place_zone_5_insert_led(proxy)
    _MIXER_SCH._place_zone_6_outputs(proxy)

    b.section_box(
        "4. MIXER IC POWER & DECOUPLING (+-12V_MIX / +-12V_HP)",
        15.24,
        168.91,
        162.56,
        281.94,
    )
    for lbl, hy in (
        ("+12V_MIX", 185.42),
        ("-12V_MIX", 210.82),
        ("+12V_HP", 240.03),
        ("-12V_HP", 265.43),
    ):
        b.hierarchical_label(lbl, 38.10, hy, shape="passive", angle=180, justify="right")
        b.wire((38.10, hy), (55.88, hy))
        b.label(lbl, 55.88, hy, justify="right bottom")

    _place_ic_power_unit(
        b, "M_U1", 5, "4", "11", "M_C5", "M_C6", "+12V_MIX", "-12V_MIX", 93.98, 198.12
    )
    _place_ic_power_unit(
        b, "M_U2", 5, "4", "11", "M_C7", "M_C8", "+12V_MIX", "-12V_MIX", 137.16, 198.12
    )
    _place_ic_power_unit(
        b, "M_U3", 3, "8", "4", "M_C9", "M_C10", "+12V_HP", "-12V_HP", 137.16, 252.73
    )

    sch_path = out_dir / "combined_mixer.kicad_sch"
    b.write(sch_path)
    return sch_path


def build_combined_unit_schematic(out_dir: Path, base_name: str = "combined_unit") -> Path:
    """Build and verify the 7-sheet hierarchical A3 KiCad 10 schematic for Combined unit."""
    parts_meta = load_skidl_parts_metadata()
    if not parts_meta:
        parts_meta = load_netlist_parts_metadata(out_dir / f"{base_name}.net")

    top_uuid = _det_uuid("combined_unit:root")
    sheet_uuids = {
        "power": _det_uuid("combined_unit:sheet:power"),
        "kick": _det_uuid("combined_unit:sheet:kick"),
        "snare": _det_uuid("combined_unit:sheet:snare"),
        "hi_hat": _det_uuid("combined_unit:sheet:hi_hat"),
        "fm_drum": _det_uuid("combined_unit:sheet:fm_drum"),
        "mixer": _det_uuid("combined_unit:sheet:mixer"),
    }

    root = HierarchicalSchematicBuilder(
        project_name=base_name,
        parts_meta=parts_meta,
        title="Konstruct-8 Combined Unit (54 HP) — System Architecture",
        sheet_uuid=top_uuid,
        instance_path=f"/{top_uuid}",
        emit_sheet_instances=True,
        **_COMMON_META,
    )

    root.section_box(
        "54 HP COMBINED UNIT — HIERARCHICAL ARCHITECTURE, STAR RAILS & SEMI-MODULAR PATCHBAY",
        15.24,
        15.24,
        403.86,
        246.38,
    )

    # 1. Power & Star Rail Distribution sheet (left column)
    pwr_pins = root.sheet(
        "Power & Star Rails",
        "combined_power.kicad_sch",
        20.32,
        25.40,
        66.04,
        213.36,
        sheet_uuid=sheet_uuids["power"],
        page="2",
        pins=[
            ("+12V_KICK", "passive", "right", 12.70),
            ("-12V_KICK", "passive", "right", 22.86),
            ("+12V_SNARE", "passive", "right", 45.72),
            ("-12V_SNARE", "passive", "right", 55.88),
            ("+12V_HHAT", "passive", "right", 78.74),
            ("-12V_HHAT", "passive", "right", 88.90),
            ("+12V_FM", "passive", "right", 111.76),
            ("-12V_FM", "passive", "right", 121.92),
            ("+12V_MIX", "passive", "right", 147.32),
            ("-12V_MIX", "passive", "right", 157.48),
            ("+12V_HP", "passive", "right", 177.80),
            ("-12V_HP", "passive", "right", 187.96),
        ],
    )
    for rail_name, pcoord in pwr_pins.items():
        end_x = round(pcoord[0] + 5.08, 4)
        root.wire(pcoord, (end_x, pcoord[1]))
        root.label(rail_name, end_x, pcoord[1], justify="left bottom")

    # 2. Four Voice sheets (center column)
    kick_pins = root.sheet(
        "Kick Drum",
        "combined_kick.kicad_sch",
        139.70,
        25.40,
        76.20,
        45.72,
        sheet_uuid=sheet_uuids["kick"],
        page="3",
        pins=[
            ("+12V_KICK", "passive", "left", 10.16),
            ("-12V_KICK", "passive", "left", 20.32),
            ("KICK_PRE_OUT", "output", "right", 10.16),
            ("KICK_ACC_T", "output", "right", 33.02),
        ],
    )
    snare_pins = root.sheet(
        "Snare Drum",
        "combined_snare.kicad_sch",
        139.70,
        83.82,
        76.20,
        45.72,
        sheet_uuid=sheet_uuids["snare"],
        page="4",
        pins=[
            ("+12V_SNARE", "passive", "left", 10.16),
            ("-12V_SNARE", "passive", "left", 20.32),
            ("ACC_NORM_IN", "input", "left", 33.02),
            ("SNARE_PRE_OUT", "output", "right", 10.16),
            ("SNARE_ACC_T", "output", "right", 33.02),
        ],
    )
    hhat_pins = root.sheet(
        "Hi-Hat",
        "combined_hi_hat.kicad_sch",
        139.70,
        142.24,
        76.20,
        45.72,
        sheet_uuid=sheet_uuids["hi_hat"],
        page="5",
        pins=[
            ("+12V_HHAT", "passive", "left", 10.16),
            ("-12V_HHAT", "passive", "left", 20.32),
            ("ACC_NORM_IN", "input", "left", 33.02),
            ("HHAT_PRE_OUT", "output", "right", 10.16),
            ("HHAT_ACC_T", "output", "right", 33.02),
        ],
    )
    fm_pins = root.sheet(
        "FM Drum",
        "combined_fm_drum.kicad_sch",
        139.70,
        200.66,
        76.20,
        40.64,
        sheet_uuid=sheet_uuids["fm_drum"],
        page="6",
        pins=[
            ("+12V_FM", "passive", "left", 10.16),
            ("-12V_FM", "passive", "left", 20.32),
            ("ACC_NORM_IN", "input", "left", 30.48),
            ("FM_PRE_OUT", "output", "right", 10.16),
        ],
    )

    for spin_dict, rails in (
        (kick_pins, ("+12V_KICK", "-12V_KICK")),
        (snare_pins, ("+12V_SNARE", "-12V_SNARE")),
        (hhat_pins, ("+12V_HHAT", "-12V_HHAT")),
        (fm_pins, ("+12V_FM", "-12V_FM")),
    ):
        for rname in rails:
            px, py = spin_dict[rname]
            lx = round(px - 5.08, 4)
            root.wire((lx, py), (px, py))
            root.label(rname, lx, py, justify="right bottom")

    # 3. Output Mixer 2 sheet (right column)
    mixer_pins = root.sheet(
        "Output Mixer 2",
        "combined_mixer.kicad_sch",
        304.80,
        35.56,
        88.90,
        162.56,
        sheet_uuid=sheet_uuids["mixer"],
        page="7",
        pins=[
            ("IN1_NORM", "input", "left", 15.24),
            ("IN2_NORM", "input", "left", 40.64),
            ("IN3_NORM", "input", "left", 66.04),
            ("IN4_NORM", "input", "left", 91.44),
            ("+12V_MIX", "passive", "left", 111.76),
            ("-12V_MIX", "passive", "left", 121.92),
            ("+12V_HP", "passive", "left", 137.16),
            ("-12V_HP", "passive", "left", 147.32),
        ],
    )
    for rname in ("+12V_MIX", "-12V_MIX", "+12V_HP", "-12V_HP"):
        px, py = mixer_pins[rname]
        lx = round(px - 5.08, 4)
        root.wire((lx, py), (px, py))
        root.label(rname, lx, py, justify="right bottom")

    # 4. Left-to-right passive ACC cascade (Kick -> Snare -> Hi-Hat -> FM Drum)
    acc_hops = (
        (kick_pins["KICK_ACC_T"], snare_pins["ACC_NORM_IN"], 77.47),
        (snare_pins["SNARE_ACC_T"], hhat_pins["ACC_NORM_IN"], 135.89),
        (hhat_pins["HHAT_ACC_T"], fm_pins["ACC_NORM_IN"], 194.31),
    )
    for src_pt, dst_pt, gap_y in acc_hops:
        root.wire(
            src_pt,
            (226.06, src_pt[1]),
            (226.06, gap_y),
            (119.38, gap_y),
            (119.38, dst_pt[1]),
            dst_pt,
        )

    # 5. Normalled Voice -> Mixer IN 1-4 feeds via 1k isolation resistors (R_NORM1..R_NORM4)
    norm_specs = (
        ("R_NORM1", kick_pins["KICK_PRE_OUT"], mixer_pins["IN1_NORM"], 284.48),
        ("R_NORM2", snare_pins["SNARE_PRE_OUT"], mixer_pins["IN2_NORM"], 279.40),
        ("R_NORM3", hhat_pins["HHAT_PRE_OUT"], mixer_pins["IN3_NORM"], 279.40),
        ("R_NORM4", fm_pins["FM_PRE_OUT"], mixer_pins["IN4_NORM"], 284.48),
    )
    for r_ref, src_pt, dst_pt, turn_x in norm_specs:
        ry = src_pt[1]
        root.place(
            r_ref,
            254.00,
            ry,
            angle=90,
            ref_offset=(0.0, -3.81),
            val_offset=(0.0, 3.81),
            ref_justify="center",
            val_justify="center",
        )
        root.wire(src_pt, root.pin(r_ref, "1"))
        root.wire(root.pin(r_ref, "2"), (turn_x, ry), (turn_x, dst_pt[1]), dst_pt)

    # Write all 7 sheets
    _build_power_sheet(out_dir, base_name, parts_meta, top_uuid, sheet_uuids["power"])
    _build_kick_sheet(out_dir, base_name, parts_meta, top_uuid, sheet_uuids["kick"])
    _build_snare_sheet(out_dir, base_name, parts_meta, top_uuid, sheet_uuids["snare"])
    _build_hi_hat_sheet(out_dir, base_name, parts_meta, top_uuid, sheet_uuids["hi_hat"])
    _build_fm_drum_sheet(out_dir, base_name, parts_meta, top_uuid, sheet_uuids["fm_drum"])
    _build_mixer_sheet(out_dir, base_name, parts_meta, top_uuid, sheet_uuids["mixer"])

    sch_path = out_dir / f"{base_name}.kicad_sch"
    root.write(sch_path)
    return sch_path


if __name__ == "__main__":
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))
    from shared.circuits.env import configure_kicad_env

    configure_kicad_env()
    kicad_dir = Path(__file__).resolve().parent / "kicad"
    sch = build_combined_unit_schematic(kicad_dir, "combined_unit")
    verify_schematic(sch, kicad_dir / "combined_unit.net")

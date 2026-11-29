"""SKiDL circuit definition and export entrypoint for the 54 HP Combined unit."""

from __future__ import annotations

import sys
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent
REPO_ROOT = MODULE_DIR.parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.circuits.env import configure_skidl_env, register_footprint_paths  # noqa: E402

configure_skidl_env(MODULE_DIR)

from skidl import POWER, Net, subcircuit  # noqa: E402

from shared.circuits.export import export_module  # noqa: E402
from shared.circuits.fm_drum import fm_drum_voice  # noqa: E402
from shared.circuits.hi_hat import hi_hat_voice  # noqa: E402
from shared.circuits.kick_drum import kick_drum_voice  # noqa: E402
from shared.circuits.output_mixer_2 import output_mixer_2  # noqa: E402
from shared.circuits.parts import (  # noqa: E402
    c_0603_x7r,
    c_elec_47u_35v,
    c_elec_100u_35v,
    d_schottky_ss34,
    power_header_2x5,
    r_0603,
    r_1206,
    r_1206_05w,
    test_point,
)
from shared.circuits.snare_drum import snare_drum_voice  # noqa: E402


@subcircuit
def combined_power_input(
    vp_kick: Net,
    vm_kick: Net,
    vp_snare: Net,
    vm_snare: Net,
    vp_hhat: Net,
    vm_hhat: Net,
    vp_fm: Net,
    vm_fm: Net,
    vp_mix: Net,
    vm_mix: Net,
    vp_hp: Net,
    vm_hp: Net,
    gnd: Net,
) -> None:
    """Shared +-12V entry (SS34 + 100uF/35V) feeding 6 star-branched 10R/47uF RC rail domains."""
    pwr_in_pos = Net("PWR_IN_POS")
    pwr_in_neg = Net("PWR_IN_NEG")
    pwr_prot_pos = Net("PWR_PROT_POS")
    pwr_prot_neg = Net("PWR_PROT_NEG")

    j_pwr = power_header_2x5(ref="J_PWR")
    pwr_in_neg += j_pwr[1, 2]
    gnd += j_pwr[3, 4, 5, 6, 7, 8]
    pwr_in_pos += j_pwr[9, 10]

    vd_pos = d_schottky_ss34(ref="VD_PWR_POS")
    vd_neg = d_schottky_ss34(ref="VD_PWR_NEG")
    pwr_in_pos += vd_pos["A"]
    pwr_prot_pos += vd_pos["K"]
    pwr_in_neg += vd_neg["K"]
    pwr_prot_neg += vd_neg["A"]

    c_bulk_p = c_elec_100u_35v(ref="C_BULK_P")
    c_bulk_p[1] += pwr_prot_pos
    c_bulk_p[2] += gnd

    c_bulk_n = c_elec_100u_35v(ref="C_BULK_N")
    c_bulk_n[1] += gnd
    c_bulk_n[2] += pwr_prot_neg

    c_ent_p = c_0603_x7r("100nF", ref="C_ENT_P")
    c_ent_p[1, 2] += pwr_prot_pos, gnd

    c_ent_n = c_0603_x7r("100nF", ref="C_ENT_N")
    c_ent_n[1, 2] += pwr_prot_neg, gnd

    tp_p12_raw = test_point("+12V_RAW", ref="TP_P12_RAW")
    tp_p12_raw[1] += pwr_prot_pos
    tp_n12_raw = test_point("-12V_RAW", ref="TP_N12_RAW")
    tp_n12_raw[1] += pwr_prot_neg
    tp_gnd_l = test_point("GND_L", ref="TP_GND_L")
    tp_gnd_l[1] += gnd
    tp_gnd_r = test_point("GND_R", ref="TP_GND_R")
    tp_gnd_r[1] += gnd

    star_branches = (
        ("K", "KICK", vp_kick, vm_kick, r_1206),
        ("S", "SNARE", vp_snare, vm_snare, r_1206),
        ("H", "HHAT", vp_hhat, vm_hhat, r_1206),
        ("F", "FM", vp_fm, vm_fm, r_1206),
        ("M", "MIX", vp_mix, vm_mix, r_1206_05w),
        ("HP", "HP", vp_hp, vm_hp, r_1206_05w),
    )

    for code, tp_suffix, vp_branch, vm_branch, r_builder in star_branches:
        r_p = r_builder("10R", ref=f"R_PWR_{code}_P")
        r_n = r_builder("10R", ref=f"R_PWR_{code}_N")
        c_p = c_elec_47u_35v(ref=f"C_PWR_{code}_P")
        c_n = c_elec_47u_35v(ref=f"C_PWR_{code}_N")
        c_dp = c_0603_x7r("100nF", ref=f"C_DEC_{code}_P")
        c_dn = c_0603_x7r("100nF", ref=f"C_DEC_{code}_N")

        r_p[1, 2] += pwr_prot_pos, vp_branch
        c_p[1] += vp_branch
        c_p[2] += gnd
        c_dp[1, 2] += vp_branch, gnd

        r_n[1, 2] += pwr_prot_neg, vm_branch
        c_n[1] += gnd
        c_n[2] += vm_branch
        c_dn[1, 2] += vm_branch, gnd

        tp_p = test_point(f"+12V_{tp_suffix}", ref=f"TP_P12_{tp_suffix}")
        tp_p[1] += vp_branch
        tp_n = test_point(f"-12V_{tp_suffix}", ref=f"TP_N12_{tp_suffix}")
        tp_n[1] += vm_branch

        vp_branch.drive = POWER
        vm_branch.drive = POWER
        vm_branch.stub = True

    gnd.drive = POWER
    pwr_prot_pos.drive = POWER
    pwr_prot_neg.drive = POWER
    pwr_prot_neg.stub = True


def main() -> None:
    """Build the Combined unit circuit, run ERC, export netlist/BOMs, and generate .kicad_sch."""
    register_footprint_paths()

    gnd = Net("GND")
    vp_kick, vm_kick = Net("+12V_KICK"), Net("-12V_KICK")
    vp_snare, vm_snare = Net("+12V_SNARE"), Net("-12V_SNARE")
    vp_hhat, vm_hhat = Net("+12V_HHAT"), Net("-12V_HHAT")
    vp_fm, vm_fm = Net("+12V_FM"), Net("-12V_FM")
    vp_mix, vm_mix = Net("+12V_MIX"), Net("-12V_MIX")
    vp_hp, vm_hp = Net("+12V_HP"), Net("-12V_HP")

    combined_power_input(
        vp_kick,
        vm_kick,
        vp_snare,
        vm_snare,
        vp_hhat,
        vm_hhat,
        vp_fm,
        vm_fm,
        vp_mix,
        vm_mix,
        vp_hp,
        vm_hp,
        gnd,
        tag="combined_power_input",
    )

    kick_acc_t = Net("KICK_ACC_T")
    snare_acc_t = Net("SNARE_ACC_T")
    hhat_acc_t = Net("HHAT_ACC_T")

    kick_pre_out = Net("KICK_PRE_OUT")
    snare_pre_out = Net("SNARE_PRE_OUT")
    hhat_pre_out = Net("HHAT_PRE_OUT")
    fm_pre_out = Net("FM_PRE_OUT")

    mix_in1_norm = Net("MIX_IN1_NORM")
    mix_in2_norm = Net("MIX_IN2_NORM")
    mix_in3_norm = Net("MIX_IN3_NORM")
    mix_in4_norm = Net("MIX_IN4_NORM")

    r_norm1 = r_0603("1k", ref="R_NORM1")
    r_norm2 = r_0603("1k", ref="R_NORM2")
    r_norm3 = r_0603("1k", ref="R_NORM3")
    r_norm4 = r_0603("1k", ref="R_NORM4")
    r_norm1[1, 2] += kick_pre_out, mix_in1_norm
    r_norm2[1, 2] += snare_pre_out, mix_in2_norm
    r_norm3[1, 2] += hhat_pre_out, mix_in3_norm
    r_norm4[1, 2] += fm_pre_out, mix_in4_norm

    kick_drum_voice(
        vp_kick,
        vm_kick,
        gnd,
        acc_norm_in=None,
        acc_tip_out=kick_acc_t,
        audio_out_pre=kick_pre_out,
        ref_prefix="K_",
        net_prefix="K_",
        test_points={
            "trig_pulse": "TP_K_TRIG",
            "res_out": "TP_K_RES",
            "dist_out": "TP_K_OUT",
        },
        tag="kick_drum_voice",
    )

    snare_drum_voice(
        vp_snare,
        vm_snare,
        gnd,
        acc_norm_in=kick_acc_t,
        acc_tip_out=snare_acc_t,
        audio_out_pre=snare_pre_out,
        ref_prefix="S_",
        net_prefix="S_",
        test_points={
            "trig_pulse": "TP_S_TRIG",
            "noise_amp": "TP_S_NOISE",
            "hpf_out": "TP_S_HPF",
        },
        tag="snare_drum_voice",
    )

    hi_hat_voice(
        vp_hhat,
        vm_hhat,
        gnd,
        acc_norm_in=snare_acc_t,
        acc_tip_out=hhat_acc_t,
        audio_out_pre=hhat_pre_out,
        ref_prefix="H_",
        net_prefix="H_",
        test_points={
            "trig_pulse": "TP_H_TRIG",
            "dd1_vdd": "TP_H_VDD",
            "hp_out": "TP_H_OUT",
        },
        tag="hi_hat_voice",
    )

    fm_drum_voice(
        vp_fm,
        vm_fm,
        gnd,
        acc_norm_in=hhat_acc_t,
        acc_tip_out=None,
        audio_out_pre=fm_pre_out,
        ref_prefix="F_",
        net_prefix="F_",
        test_points={
            "trig_acc": "TP_F_TRIG",
            "vco1_tri": "TP_F_VCO1",
            "decay_env_buf": "TP_F_ENV",
            "vca_out": "TP_F_VCA",
        },
        tag="fm_drum_voice",
    )

    output_mixer_2(
        vp_mix,
        vm_mix,
        vp_hp,
        vm_hp,
        gnd,
        in_norm_feeds=(mix_in1_norm, mix_in2_norm, mix_in3_norm, mix_in4_norm),
        ref_prefix="M_",
        net_prefix="M_",
        test_points={
            "drive_ccw": "TP_M_DRY",
            "drive_cw": "TP_M_DRV",
            "send": "TP_M_SEND",
            "post": "TP_M_POST",
        },
        tag="output_mixer_2",
    )

    from schematic import build_combined_unit_schematic

    export_module(
        MODULE_DIR / "kicad",
        "combined_unit",
        [
            vp_kick,
            vm_kick,
            vp_snare,
            vm_snare,
            vp_hhat,
            vm_hhat,
            vp_fm,
            vm_fm,
            vp_mix,
            vm_mix,
            vp_hp,
            vm_hp,
            gnd,
        ],
        schematic_builder=build_combined_unit_schematic,
    )


if __name__ == "__main__":
    main()

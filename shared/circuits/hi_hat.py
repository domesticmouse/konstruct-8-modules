"""Composable Hi-Hat SKiDL Voice @subcircuit for Standalone and Combined unit builds."""

import builtins

from skidl import POWER, Net, subcircuit

from .blocks import led_indicator, resolve_ref, resolve_tp_ref, scoped_net, trigger_accent
from .parts import (
    c_0603_x7r,
    c_0805_c0g,
    c_1206_c0g,
    c_1206_x7r,
    c_film_wima,
    d_1n4148w,
    d_bat54s,
    d_schottky_bat54ws,
    jack_mono_switched,
    pot_9mm,
    q_bc848b,
    q_bc858b,
    r_0603,
    test_point,
    u_cd40106bm,
    u_tl074h,
)

HIHAT_POWER_REFS: dict[str, str] = {
    "vd1": "VD2",
    "vd2": "VD3",
    "r14": "R27",
    "r15": "R28",
    "c1": "C12",
    "c2": "C13",
    "c3": "C14",
    "c4": "C15",
}

_HIHAT_TRIGGER_DEFAULTS: dict[str, str] = {
    "xs1": "XS4",
    "r8": "R25",
    "c5": "C10",
    "r10": "R30",
    "vd9": "VD4",
    "sw2": "SW1",
    "r32": "R48",
    "r33": "R49",
    "c5b": "C10B",
    "vd10": "VD9",
    "vd11": "VD10",
    "r11": "R32",
    "r9": "R31",
    "xs2": "XS1",
    "r34": "R50",
    "r12": "R34",
    "vd3": "VD5",
    "vt1": "VT3",
    "r16": "R37",
    "r13": "R35",
    "r17": "R38",
    "vt2": "VT4",
}

_HIHAT_LED_DEFAULTS: dict[str, str] = {
    "r35": "R_LED_CHG",
    "vt_buf": "VT8",
    "r_buf_e": "R_LED_BE",
    "r_buf_c": "R_LED_BC",
    "vd12": "VD11",
    "c14": "C_LED",
    "r36": "R_LED_DIS",
    "vt6": "VT7",
    "r37": "R_LED_E",
    "r38": "R_LED_C",
    "d_trig": "D_TRIG",
}


@subcircuit
def tune_oscillator_bank(
    vp: Net,
    gnd: Net,
    tune_diff_pos: Net,
    tune_diff_neg: Net,
    tune_diff_out: Net,
    osc_mix: Net,
    *,
    ref_prefix: str = "",
    net_prefix: str | None = None,
    refs: dict[str, str] | None = None,
    test_points: dict[str, str | None] | None = None,
) -> None:
    """Tune diff amp, clamped R11=51k variable VDD rail, and 6x CD40106BM oscillators."""
    np = ref_prefix if net_prefix is None else net_prefix

    def r(key: str, default_ref: str) -> str:
        return resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)

    tune_cv_in = scoped_net("TUNE_CV_IN", np)
    tune_cv_wiper = scoped_net("TUNE_CV_WIPER", np)
    tune_wiper = scoped_net("TUNE_WIPER", np)
    vdd_ctrl = scoped_net("VDD_CTRL", np)
    dd1_vdd = scoped_net("DD1_VDD", np)
    dd1_vdd.drive = POWER

    xs2 = jack_mono_switched("TUNE CV", ref=r("xs2", "XS2"))
    r2 = pot_9mm("B10k", "TUNE CV", ref=r("r2", "R2"), gnd=gnd)
    r1 = pot_9mm("B100k", "TUNE", ref=r("r1", "R1"), gnd=gnd)
    r19 = r_0603("100k", ref=r("r19", "R19"))
    r21 = r_0603("100k", ref=r("r21", "R21"))
    r18 = r_0603("100k", ref=r("r18", "R18"))
    r22 = r_0603("100k", ref=r("r22", "R22"))
    vd_tcv = d_bat54s(ref=r("vd_tcv", "VD_TCV"))
    vd1 = d_1n4148w(ref=r("vd1", "VD1"))
    r23 = r_0603("100k", ref=r("r23", "R23"))
    r11 = r_0603("51k", ref=r("r11", "R11"))
    vt1 = q_bc848b(ref=r("vt1", "VT1"))
    c8 = c_0603_x7r("100nF", ref=r("c8", "C8"))

    xs2["S"] += gnd
    xs2["TN"] += gnd
    xs2["T"] += tune_cv_in
    r2[3] += tune_cv_in
    r2[1] += gnd
    r2[2] += tune_cv_wiper

    r1[1] += vp
    r1[3] += gnd
    r1[2] += tune_wiper

    r19[1, 2] += tune_wiper, tune_diff_pos
    r21[1, 2] += tune_diff_pos, gnd
    r18[1, 2] += tune_cv_wiper, tune_diff_neg
    r22[1, 2] += tune_diff_neg, tune_diff_out

    vd_tcv["A"] += gnd
    vd_tcv["K"] += vp
    vd_tcv["COM"] += tune_diff_neg

    vd1["A"] += tune_diff_out
    vd1["K"] += vdd_ctrl
    r23[1, 2] += vp, vdd_ctrl
    r11[1, 2] += vdd_ctrl, gnd

    vt1["C"] += vp
    vt1["B"] += vdd_ctrl
    vt1["E"] += dd1_vdd
    c8[1, 2] += dd1_vdd, gnd

    tp5_ref = resolve_tp_ref("dd1_vdd", "TP5", ref_prefix=ref_prefix, test_points=test_points)
    if tp5_ref is not None:
        tp5 = test_point("DD1_VDD", ref=tp5_ref)
        tp5[1] += dd1_vdd

    dd1 = u_cd40106bm(ref=r("dd1", "DD1"))
    dd1[14] += dd1_vdd
    dd1[7] += gnd

    osc_specs = (
        (1, 1, 2, "c1", "C1", "r5", "R5", "47k", "r12", "R12"),
        (2, 3, 4, "c2", "C2", "r6", "R6", "51k", "r13", "R13"),
        (3, 5, 6, "c3", "C3", "r7", "R7", "56k", "r14", "R14"),
        (4, 9, 8, "c4", "C4", "r8", "R8", "68k", "r15", "R15"),
        (5, 11, 10, "c5", "C5", "r9", "R9", "82k", "r16", "R16"),
        (6, 13, 12, "c6", "C6", "r10", "R10", "100k", "r17", "R17"),
    )
    for (
        idx,
        pin_in,
        pin_out,
        c_key,
        c_def,
        r_t_key,
        r_t_def,
        r_t_val,
        r_m_key,
        r_m_def,
    ) in osc_specs:
        osc_in = scoped_net(f"OSC{idx}_IN", np)
        osc_out = scoped_net(f"OSC{idx}_OUT", np)
        cap = c_1206_c0g("100nF", ref=r(c_key, c_def))
        r_timing = r_0603(r_t_val, ref=r(r_t_key, r_t_def))
        r_mix = r_0603("100k", ref=r(r_m_key, r_m_def))

        dd1[pin_in] += osc_in
        dd1[pin_out] += osc_out
        cap[1, 2] += osc_in, gnd
        r_timing[1, 2] += osc_in, osc_out
        r_mix[1, 2] += osc_out, osc_mix

    r20 = r_0603("680R", ref=r("r20", "R20"))
    r20[1, 2] += osc_mix, gnd


@subcircuit
def bandpass_filter(
    gnd: Net,
    osc_mix: Net,
    bp_inv_in: Net,
    bp_out: Net,
    *,
    ref_prefix: str = "",
    net_prefix: str | None = None,
    refs: dict[str, str] | None = None,
    test_points: dict[str, str | None] | None = None,
) -> None:
    """Active MFB bandpass filter around U1A (production EDUHHAT2.sch values)."""
    np = ref_prefix if net_prefix is None else net_prefix

    def r(key: str, default_ref: str) -> str:
        return resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)

    bp_in_r = scoped_net("BP_IN_R", np)
    bp_mid = scoped_net("BP_MID", np)
    bp_tone_bot = scoped_net("BP_TONE_BOT", np)

    c7 = c_0805_c0g("100pF", ref=r("c7", "C7"))
    r24 = r_0603("100k", ref=r("r24", "R24"))
    c9 = c_0805_c0g("330pF", ref=r("c9", "C9"))
    c11 = c_0805_c0g("330pF", ref=r("c11", "C11"))
    r26 = r_0603("820k", ref=r("r26", "R26"))
    r3 = pot_9mm("B10k", "TONE", ref=r("r3", "R3"), gnd=gnd)
    r29 = r_0603("4.7k", ref=r("r29", "R29"))

    c7[1, 2] += osc_mix, bp_in_r
    r24[1, 2] += bp_in_r, bp_inv_in
    c9[1, 2] += bp_inv_in, bp_mid
    c11[1, 2] += bp_mid, bp_out
    r26[1, 2] += bp_inv_in, bp_out
    r3[3] += bp_mid
    r3[1] += bp_tone_bot
    r3[2] += bp_tone_bot
    r29[1, 2] += bp_tone_bot, gnd

    tp2_ref = resolve_tp_ref("bp_out", "TP2", ref_prefix=ref_prefix, test_points=test_points)
    if tp2_ref is not None:
        tp2 = test_point("BP_OUT", ref=tp2_ref)
        tp2[1] += bp_out


@subcircuit
def decay_envelope(
    vp: Net,
    gnd: Net,
    env_chg: Net,
    vca_out: Net,
    *,
    protect_bjt_vebo: bool = True,
    ref_prefix: str = "",
    net_prefix: str | None = None,
    refs: dict[str, str] | None = None,
    test_points: dict[str, str | None] | None = None,
) -> None:
    """Accented decay envelope with GND-normalled DECAY CV clamp and VT6 follower."""
    np = ref_prefix if net_prefix is None else net_prefix

    def r(key: str, default_ref: str) -> str:
        return resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)

    env_cap = scoped_net("ENV_CAP", np)
    decay_pot_bot = scoped_net("DECAY_POT_BOT", np)
    decay_emit = scoped_net("DECAY_EMIT", np)
    decay_cv_in = scoped_net("DECAY_CV_IN", np)
    decay_cv_base = scoped_net("DECAY_CV_BASE", np)
    env_buf_out = scoped_net("ENV_BUF_OUT", np)

    vd8 = d_1n4148w(ref=r("vd8", "VD8"))
    c22 = c_1206_x7r("470nF", ref=r("c22", "C22"))
    r40 = r_0603("470k", ref=r("r40", "R40"))
    r4 = pot_9mm("B250k", "DECAY", ref=r("r4", "R4"), gnd=gnd)
    r41 = r_0603("10k", ref=r("r41", "R41"))
    vt5 = q_bc858b(ref=r("vt5", "VT5"))
    xs3 = jack_mono_switched("DECAY CV", ref=r("xs3", "XS3"))
    r39 = r_0603("1k", ref=r("r39", "R39"))
    vd7 = d_bat54s(ref=r("vd7", "VD7"))
    vt6 = q_bc848b(ref=r("vt6", "VT6"))
    r42 = r_0603("33k", ref=r("r42", "R42"))

    vd8["A"] += env_chg
    vd8["K"] += env_cap
    c22[1, 2] += env_cap, gnd
    r40[1, 2] += env_cap, gnd

    r4[1] += env_cap
    r4[2] += decay_pot_bot
    r4[3] += decay_pot_bot
    if protect_bjt_vebo:
        decay_emit_r = scoped_net("DECAY_EMIT_R", np)
        vd15 = d_schottky_bat54ws(ref=r("vd15", "VD15"))
        r41[1, 2] += decay_pot_bot, decay_emit_r
        vd15["A"] += decay_emit_r
        vd15["K"] += decay_emit
    else:
        r41[1, 2] += decay_pot_bot, decay_emit
    vt5["E"] += decay_emit
    vt5["C"] += gnd
    vt5["B"] += decay_cv_base

    xs3["S"] += gnd
    xs3["TN"] += gnd
    xs3["T"] += decay_cv_in
    r39[1, 2] += decay_cv_in, decay_cv_base
    vd7["A"] += gnd
    vd7["K"] += vp
    vd7["COM"] += decay_cv_base

    vt6["C"] += vp
    vt6["B"] += env_cap
    vt6["E"] += env_buf_out

    tp6_ref = resolve_tp_ref("env_buf_out", "TP6", ref_prefix=ref_prefix, test_points=test_points)
    if tp6_ref is not None:
        tp6 = test_point("ENV_BUF_OUT", ref=tp6_ref)
        tp6[1] += env_buf_out

    r42[1, 2] += env_buf_out, vca_out


@subcircuit
def vca_output_hpf(
    vp: Net,
    gnd: Net,
    bp_out: Net,
    vca_out: Net,
    hp_pos_in: Net,
    hp_inv_in: Net,
    hp_out: Net,
    *,
    ref_prefix: str = "",
    net_prefix: str | None = None,
    refs: dict[str, str] | None = None,
    test_points: dict[str, str | None] | None = None,
) -> None:
    """Swing-type BJT VCA (C16 WIMA film), U1C Q=1.0 Sallen-Key HPF, and 1k OUT jack."""
    np = ref_prefix if net_prefix is None else net_prefix

    def r(key: str, default_ref: str) -> str:
        return resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)

    vca_base = scoped_net("VCA_BASE", np)
    vca_emit = scoped_net("VCA_EMIT", np)
    vca_col = scoped_net("VCA_COL", np)
    hp_mid = scoped_net("HP_MID", np)
    audio_out = scoped_net("AUDIO_OUT", np)

    c16 = c_film_wima(
        "1uF",
        ref=r("c16", "C16"),
        footprint="Capacitor_THT:C_Rect_L7.2mm_W5.5mm_P5.00mm_FKS2_FKP2_MKS2_MKP2",
        mpn="MKS2C041001F00JSSD",
    )
    r33 = r_0603("1M", ref=r("r33", "R33"))
    vt2 = q_bc848b(ref=r("vt2", "VT2"))
    r36 = r_0603("100R", ref=r("r36", "R36"))
    c21 = c_0805_c0g("2.2nF", ref=r("c21", "C21"))
    vd6 = d_1n4148w(ref=r("vd6", "VD6"))

    c16[1, 2] += bp_out, vca_base
    r33[1, 2] += vp, vca_base
    vt2["B"] += vca_base
    vt2["E"] += vca_emit
    vt2["C"] += vca_col
    r36[1, 2] += vca_emit, gnd
    c21[1, 2] += vca_col, gnd
    vd6["A"] += vca_out
    vd6["K"] += vca_col

    tp3_ref = resolve_tp_ref("vca_out", "TP3", ref_prefix=ref_prefix, test_points=test_points)
    if tp3_ref is not None:
        tp3 = test_point("VCA_OUT", ref=tp3_ref)
        tp3[1] += vca_out

    c23 = c_0805_c0g("1nF", ref=r("c23", "C23"))
    c24 = c_0805_c0g("1nF", ref=r("c24", "C24"))
    r46 = r_0603("47k", ref=r("r46", "R46"))
    r44 = r_0603("47k", ref=r("r44", "R44"))
    r43 = r_0603("100k", ref=r("r43", "R43"))
    r45 = r_0603("100k", ref=r("r45", "R45"))
    r47 = r_0603("1k", ref=r("r47", "R47"))
    xs5 = jack_mono_switched("OUT", ref=r("xs5", "XS5"))

    c23[1, 2] += vca_out, hp_mid
    c24[1, 2] += hp_mid, hp_pos_in
    r46[1, 2] += hp_mid, hp_out
    r44[1, 2] += hp_pos_in, gnd
    r43[1, 2] += hp_inv_in, gnd
    r45[1, 2] += hp_inv_in, hp_out

    tp7_ref = resolve_tp_ref("hp_out", "TP7", ref_prefix=ref_prefix, test_points=test_points)
    if tp7_ref is not None:
        tp7 = test_point("HP_OUT", ref=tp7_ref)
        tp7[1] += hp_out

    r47[1, 2] += hp_out, audio_out
    xs5["T"] += audio_out
    xs5["S"] += gnd
    xs5["TN"] += builtins.NC


@subcircuit
def hi_hat_voice(
    vp: Net,
    vm: Net,
    gnd: Net,
    *,
    acc_norm_in: Net | None = None,
    acc_tip_out: Net | None = None,
    audio_out_pre: Net | None = None,
    include_manual_button: bool = True,
    protect_bjt_vebo: bool = True,
    ref_prefix: str = "",
    net_prefix: str | None = None,
    refs: dict[str, str] | None = None,
    test_points: dict[str, str | None] | None = None,
) -> None:
    """Reusable Hi-Hat Voice @subcircuit with injected rails, ACC cascade, and pre-1k out."""
    np = ref_prefix if net_prefix is None else net_prefix

    def r(key: str, default_ref: str) -> str:
        return resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)

    trig_diff = scoped_net("TRIG_DIFF", np)
    trig_thresh = scoped_net("TRIG_THRESH", np)
    trig_comp_out = scoped_net("TRIG_COMP_OUT", np)
    trig_pulse = scoped_net("TRIG_PULSE", np)

    tune_diff_pos = scoped_net("TUNE_DIFF_POS", np)
    tune_diff_neg = scoped_net("TUNE_DIFF_NEG", np)
    tune_diff_out = scoped_net("TUNE_DIFF_OUT", np)
    osc_mix = scoped_net("OSC_MIX", np)

    bp_inv_in = scoped_net("BP_INV_IN", np)
    bp_out = scoped_net("BP_OUT", np)
    vca_out = scoped_net("VCA_OUT", np)

    hp_pos_in = scoped_net("HP_POS_IN", np)
    hp_inv_in = scoped_net("HP_INV_IN", np)
    hp_out = audio_out_pre if audio_out_pre is not None else scoped_net("HP_OUT", np)

    # U1 (TL074H): U1A MFB BPF, U1B Tune Diff Amp, U1C Sallen-Key HPF, U1D Trig Comparator
    u1 = u_tl074h(ref=r("u1", "U1"))
    u1[4] += vp
    u1[11] += vm
    u1[1] += bp_out
    u1[2] += bp_inv_in
    u1[3] += gnd
    u1[5] += tune_diff_pos
    u1[6] += tune_diff_neg
    u1[7] += tune_diff_out
    u1[8] += hp_out
    u1[9] += hp_inv_in
    u1[10] += hp_pos_in
    u1[12] += trig_diff
    u1[13] += trig_thresh
    u1[14] += trig_comp_out

    c17 = c_0603_x7r("100nF", ref=r("c17", "C17"))
    c18 = c_0603_x7r("100nF", ref=r("c18", "C18"))
    c17[1, 2] += vp, gnd
    c18[1, 2] += vm, gnd

    trigger_refs = {
        key: resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)
        for key, default_ref in _HIHAT_TRIGGER_DEFAULTS.items()
    }
    if test_points is None:
        trig_test_points: dict[str, str | None] = {
            "trig_comp": f"{ref_prefix}TP1",
            "trig_pulse": f"{ref_prefix}TP4",
        }
    else:
        trig_test_points = test_points

    trigger_accent(
        vp,
        gnd,
        trig_diff,
        trig_thresh,
        trig_comp_out,
        trig_pulse,
        acc_norm_in=acc_norm_in,
        acc_tip_out=acc_tip_out,
        include_manual_button=include_manual_button,
        protect_bjt_vebo=protect_bjt_vebo,
        ref_prefix=ref_prefix,
        net_prefix=np,
        refs=trigger_refs,
        test_points=trig_test_points,
        tag=f"{np}trigger_accent",
    )

    led_refs = {
        key: resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)
        for key, default_ref in _HIHAT_LED_DEFAULTS.items()
    }
    led_indicator(
        trig_pulse,
        vp,
        gnd,
        ref_prefix=ref_prefix,
        net_prefix=np,
        refs=led_refs,
        tag=f"{np}led_indicator",
    )

    tune_oscillator_bank(
        vp,
        gnd,
        tune_diff_pos,
        tune_diff_neg,
        tune_diff_out,
        osc_mix,
        ref_prefix=ref_prefix,
        net_prefix=np,
        refs=refs,
        test_points=test_points,
        tag=f"{np}tune_oscillator_bank",
    )

    bandpass_filter(
        gnd,
        osc_mix,
        bp_inv_in,
        bp_out,
        ref_prefix=ref_prefix,
        net_prefix=np,
        refs=refs,
        test_points=test_points,
        tag=f"{np}bandpass_filter",
    )

    decay_envelope(
        vp,
        gnd,
        trig_pulse,
        vca_out,
        protect_bjt_vebo=protect_bjt_vebo,
        ref_prefix=ref_prefix,
        net_prefix=np,
        refs=refs,
        test_points=test_points,
        tag=f"{np}decay_envelope",
    )

    vca_output_hpf(
        vp,
        gnd,
        bp_out,
        vca_out,
        hp_pos_in,
        hp_inv_in,
        hp_out,
        ref_prefix=ref_prefix,
        net_prefix=np,
        refs=refs,
        test_points=test_points,
        tag=f"{np}vca_output_hpf",
    )

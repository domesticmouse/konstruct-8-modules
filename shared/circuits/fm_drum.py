"""Composable FM Drum SKiDL Voice @subcircuit for Standalone and Combined unit builds."""

import builtins

from skidl import Net, subcircuit

from .blocks import led_indicator, resolve_ref, resolve_tp_ref, scoped_net
from .parts import (
    c_0603_x7r,
    c_0805_c0g,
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
    sw_tact_12mm,
    sw_toggle_spdt,
    test_point,
    trimmer_smd_3x3,
    u_tl074h,
)

FM_DRUM_POWER_REFS: dict[str, str] = {
    "vd1": "VD7",
    "vd2": "VD9",
    "r14": "R34",
    "r15": "R35",
    "c1": "C4",
    "c2": "C5",
    "c3": "C6",
    "c4": "C7",
}


@subcircuit
def fm_trigger_accent(
    vp: Net,
    gnd: Net,
    trig_diff: Net,
    trig_thresh: Net,
    trig_raw: Net,
    trig_acc_pulse: Net,
    *,
    acc_norm_in: Net | None = None,
    acc_tip_out: Net | None = None,
    include_manual_button: bool = True,
    protect_bjt_vebo: bool = True,
    ref_prefix: str = "",
    net_prefix: str | None = None,
    refs: dict[str, str] | None = None,
    test_points: dict[str, str | None] | None = None,
) -> None:
    """Trigger differentiator, manual TRIG OR button, BAT54S ACC clamp, and R22=3.3k shunt."""
    np = ref_prefix if net_prefix is None else net_prefix

    def r(key: str, default_ref: str) -> str:
        return resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)

    trig_in = scoped_net("TRIG_IN", np)
    acc_in = acc_tip_out if acc_tip_out is not None else scoped_net("ACC_IN", np)
    acc_base = scoped_net("ACC_BASE", np)
    acc_emit = scoped_net("ACC_EMIT", np)
    trig_level = scoped_net("TRIG_LEVEL", np)

    xs1 = jack_mono_switched("TRIG", ref=r("xs1", "XS1"))
    xs1["S"] += gnd
    xs1["TN"] += gnd
    xs1["T"] += trig_in

    r7 = r_0603("100k", ref=r("r7", "R7"))
    c1 = c_0805_c0g("10nF", ref=r("c1", "C1"))
    r10 = r_0603("39k", ref=r("r10", "R10"))
    vd1 = d_1n4148w(ref=r("vd1_trig", "VD1"))

    r7[1, 2] += trig_in, gnd
    c1[1, 2] += trig_in, trig_diff
    r10[1, 2] += trig_diff, gnd
    vd1["A"] += gnd
    vd1["K"] += trig_diff

    if include_manual_button:
        sw3_out = scoped_net("SW3_OUT", np)
        sw3_lim = scoped_net("SW3_LIM", np)
        sw3_diff = scoped_net("SW3_DIFF", np)

        sw3 = sw_tact_12mm("TRIG", ref=r("sw3", "SW3"))
        r62 = r_0603("1k", ref=r("r62", "R62"))
        r63 = r_0603("100k", ref=r("r63", "R63"))
        c1b = c_0805_c0g("10nF", ref=r("c1b", "C1B"))
        vd21 = d_1n4148w(ref=r("vd21", "VD21"))
        vd22 = d_1n4148w(ref=r("vd22", "VD22"))

        sw3[1, 2] += vp, sw3_out
        r62[1, 2] += sw3_out, sw3_lim
        r63[1, 2] += sw3_lim, gnd
        c1b[1, 2] += sw3_lim, sw3_diff
        vd21["A"] += gnd
        vd21["K"] += sw3_diff
        vd22["A"] += sw3_diff
        vd22["K"] += trig_diff

    r8 = r_0603("100k", ref=r("r8", "R8"))
    r9 = r_0603("33k", ref=r("r9", "R9"))
    r8[1, 2] += vp, trig_thresh
    r9[1, 2] += trig_thresh, gnd

    tp_trig_ref = resolve_tp_ref(
        "trig_raw", "TP_TRIG", ref_prefix=ref_prefix, test_points=test_points
    )
    if tp_trig_ref is not None:
        tp_trig = test_point("TRIG_RAW", ref=tp_trig_ref)
        tp_trig[1] += trig_raw

    xs2 = jack_mono_switched("ACC", ref=r("xs2", "XS2"))
    r15 = r_0603("1k", ref=r("r15_acc", "R15"))
    vd_acc = d_bat54s(ref=r("vd_acc", "VD_ACC"))
    vt4 = q_bc858b(ref=r("vt4", "VT4"))
    r22 = r_0603("3.3k", ref=r("r22", "R22"))

    xs2["S"] += gnd
    if acc_norm_in is None:
        acc_norm = scoped_net("ACC_NORM", np)
        r64 = r_0603("100k", ref=r("r64", "R64"))
        xs2["TN"] += acc_norm
        r64[1, 2] += acc_norm, vp
    else:
        xs2["TN"] += acc_norm_in
    xs2["T"] += acc_in

    r15[1, 2] += acc_in, acc_base
    vd_acc["A"] += gnd
    vd_acc["K"] += vp
    vd_acc["COM"] += acc_base
    vt4["B"] += acc_base
    vt4["C"] += gnd
    vt4["E"] += acc_emit
    if protect_bjt_vebo:
        acc_emit_r = scoped_net("ACC_EMIT_R", np)
        vd24 = d_schottky_bat54ws(ref=r("vd24", "VD24"))
        vd24["A"] += acc_emit_r
        vd24["K"] += acc_emit
        r22[1, 2] += acc_emit_r, trig_level
    else:
        r22[1, 2] += acc_emit, trig_level

    r20 = r_0603("10k", ref=r("r20", "R20"))
    vt6 = q_bc848b(ref=r("vt6", "VT6"))
    r27 = r_0603("100k", ref=r("r27", "R27"))

    r20[1, 2] += trig_raw, trig_level
    if protect_bjt_vebo:
        vd23 = d_1n4148w(ref=r("vd23", "VD23"))
        vd23["A"] += gnd
        vd23["K"] += trig_level
    vt6["B"] += trig_level
    vt6["C"] += vp
    vt6["E"] += trig_acc_pulse
    r27[1, 2] += trig_acc_pulse, gnd

    tp_acc_ref = resolve_tp_ref(
        "trig_acc", "TP_ACC", ref_prefix=ref_prefix, test_points=test_points
    )
    if tp_acc_ref is not None:
        tp_acc = test_point("TRIG_ACC_PULSE", ref=tp_acc_ref)
        tp_acc[1] += trig_acc_pulse


_FM_LED_DEFAULTS: dict[str, str] = {
    "r35": "R_LED_CHG",
    "r_buf_b2": "R_LED_BOT",
    "vt_buf": "VT15",
    "r_buf_e": "R_LED_BE",
    "r_buf_c": "R_LED_BC",
    "vd12": "VD_LED",
    "c14": "C_LED",
    "r36": "R_LED_DIS",
    "vt6": "VT14",
    "r37": "R_LED_E",
    "r38": "R_LED_C",
    "d_trig": "D_TRIG",
}


@subcircuit
def fm_led_driver(
    trig_acc_pulse: Net,
    vp: Net,
    gnd: Net,
    *,
    ref_prefix: str = "",
    net_prefix: str | None = None,
    refs: dict[str, str] | None = None,
) -> None:
    """Pre-buffered 2-BJT high-side Trigger/Accent LED stretcher (<0.4% TRIG_ACC_PULSE load)."""
    np = ref_prefix if net_prefix is None else net_prefix
    led_refs = {
        key: resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)
        for key, default_ref in _FM_LED_DEFAULTS.items()
    }
    led_indicator(
        trig_acc_pulse,
        vp,
        gnd,
        r_b1_val="10k",
        r_b2_val="22k",
        r_buf_e_val="100R",
        r_buf_c_val="560R",
        c_led_val="100nF",
        r_dis_val="1M",
        r_emit_val="1k",
        r_col_val="220R",
        ref_prefix=ref_prefix,
        net_prefix=np,
        refs=led_refs,
        tag=f"{np}led_indicator",
    )


@subcircuit
def pitch_control_and_envelope(
    vp: Net,
    vm: Net,
    gnd: Net,
    trig_raw: Net,
    tune2_wiper: Net,
    vco1_pitch_sum: Net,
    *,
    ref_prefix: str = "",
    net_prefix: str | None = None,
    refs: dict[str, str] | None = None,
    test_points: dict[str, str | None] | None = None,
) -> None:
    """Clamped TUNE CV floor (VT1/VT5), TUNE 1/TUNE 2 pots, and pitch-sweep envelope (C3)."""
    np = ref_prefix if net_prefix is None else net_prefix

    def r(key: str, default_ref: str) -> str:
        return resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)

    tune_cv_in = scoped_net("TUNE_CV_IN", np)
    tune_cv_clamp = scoped_net("TUNE_CV_CLAMP", np)
    tune_cv_wiper = scoped_net("TUNE_CV_WIPER", np)
    cv_floor = scoped_net("CV_FLOOR", np)
    tune2_bot = scoped_net("TUNE2_BOT", np)
    tune1_top = scoped_net("TUNE1_TOP", np)
    tune1_bot = scoped_net("TUNE1_BOT", np)
    tune1_wiper = scoped_net("TUNE1_WIPER", np)

    penv_chg = scoped_net("PENV_CHG", np)
    penv_cap = scoped_net("PENV_CAP", np)
    penv_decay_bot = scoped_net("PENV_DECAY_BOT", np)
    penv_depth_in = scoped_net("PENV_DEPTH_IN", np)
    penv_depth_out = scoped_net("PENV_DEPTH_OUT", np)

    xs3 = jack_mono_switched("TUNE CV", ref=r("xs3", "XS3"))
    r65 = r_0603("1k", ref=r("r65", "R65"))
    vd_tcv = d_bat54s(ref=r("vd_tcv", "VD_TCV"))
    r5 = pot_9mm("B100k", "TUNE CV", ref=r("r5", "R5"), gnd=gnd)

    xs3["S"] += gnd
    xs3["TN"] += gnd
    xs3["T"] += tune_cv_in
    r65[1, 2] += tune_cv_in, tune_cv_clamp
    vd_tcv["A"] += gnd
    vd_tcv["K"] += vp
    vd_tcv["COM"] += tune_cv_clamp
    r5[3] += tune_cv_clamp
    r5[1] += gnd
    r5[2] += tune_cv_wiper

    vd2 = d_1n4148w(ref=r("vd2", "VD2"))
    r16 = r_0603("1M", ref=r("r16", "R16"))
    vt1 = q_bc858b(ref=r("vt1", "VT1"))
    vt5 = q_bc858b(ref=r("vt5", "VT5"))

    vd2["A"] += tune_cv_wiper
    vd2["K"] += cv_floor
    r16[1, 2] += cv_floor, vm
    vt1["B"] += cv_floor
    vt1["C"] += gnd
    vt1["E"] += tune2_bot
    vt5["B"] += cv_floor
    vt5["C"] += gnd
    vt5["E"] += tune1_bot

    r2 = pot_9mm("A100k", "TUNE 2", ref=r("r2", "R2"), gnd=gnd)
    r23 = r_0603("33k", ref=r("r23", "R23"))
    r1 = pot_9mm("A100k", "TUNE 1", ref=r("r1", "R1"), gnd=gnd)
    r28 = r_0603("33k", ref=r("r28", "R28"))

    r2[3] += vp
    r2[1] += tune2_bot
    r2[2] += tune2_wiper
    r23[1, 2] += vp, tune1_top
    r1[3] += tune1_top
    r1[1] += tune1_bot
    r1[2] += tune1_wiper
    r28[1, 2] += tune1_wiper, vco1_pitch_sum

    r19 = r_0603("470R", ref=r("r19", "R19"))
    vd3 = d_1n4148w(ref=r("vd3", "VD3"))
    c3 = c_1206_x7r("470nF", ref=r("c3", "C3"))
    r4 = pot_9mm("B250k", "TUNE DECAY", ref=r("r4", "R4"), gnd=gnd)
    r25 = r_0603("1k", ref=r("r25", "R25"))
    vd5 = d_1n4148w(ref=r("vd5", "VD5"))
    r3 = pot_9mm("B1M", "TUNE DEPTH", ref=r("r3", "R3"), gnd=gnd)
    r30 = r_0603("47k", ref=r("r30", "R30"))

    r19[1, 2] += penv_chg, trig_raw
    vd3["A"] += penv_chg
    vd3["K"] += penv_cap
    c3[1, 2] += penv_cap, gnd

    tp1_ref = resolve_tp_ref("penv_cap", "TP1", ref_prefix=ref_prefix, test_points=test_points)
    if tp1_ref is not None:
        tp1 = test_point("PENV_CAP", ref=tp1_ref)
        tp1[1] += penv_cap

    r4[1] += penv_cap
    r4[2] += penv_decay_bot
    r4[3] += penv_decay_bot
    r25[1, 2] += penv_decay_bot, gnd
    vd5["A"] += penv_cap
    vd5["K"] += penv_depth_in
    r3[1] += penv_depth_in
    r3[2] += penv_depth_in
    r3[3] += penv_depth_out
    r30[1, 2] += penv_depth_out, vco1_pitch_sum


@subcircuit
def dual_hard_sync_vcos(
    gnd: Net,
    trig_raw: Net,
    tune2_wiper: Net,
    vco1_pitch_sum: Net,
    vco2_int_inv: Net,
    vco2_int_pos: Net,
    vco2_tri: Net,
    vco2_schmitt_pos: Net,
    vco2_sqr: Net,
    vco1_int_inv: Net,
    vco1_int_pos: Net,
    vco1_tri: Net,
    vco1_schmitt_pos: Net,
    vco1_sqr: Net,
    *,
    ref_prefix: str = "",
    net_prefix: str | None = None,
    refs: dict[str, str] | None = None,
    test_points: dict[str, str | None] | None = None,
) -> None:
    """Dual hard-synced triangle-core VCOs (VCO2 modulator -> SW1 FM -> VCO1 carrier)."""
    np = ref_prefix if net_prefix is None else net_prefix

    def r(key: str, default_ref: str) -> str:
        return resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)

    vco2_sw_col = scoped_net("VCO2_SW_COL", np)
    vco2_sw_base = scoped_net("VCO2_SW_BASE", np)
    vco2_sync_b = scoped_net("VCO2_SYNC_B", np)
    vco2_sync_e = scoped_net("VCO2_SYNC_E", np)
    fm_sw_out = scoped_net("FM_SW_OUT", np)
    vco1_pitch_pos = scoped_net("VCO1_PITCH_POS", np)
    vco1_sw_col = scoped_net("VCO1_SW_COL", np)
    vco1_sw_base = scoped_net("VCO1_SW_BASE", np)
    vco1_sync_b = scoped_net("VCO1_SYNC_B", np)
    vco1_sync_e = scoped_net("VCO1_SYNC_E", np)

    # VCO2 Modulator (U1C integrator + U1B Schmitt trigger)
    r12 = r_0603("100k", ref=r("r12", "R12"))
    r13 = r_0603("100k", ref=r("r13", "R13"))
    r18 = r_0603("100k", ref=r("r18", "R18"))
    r14 = r_0603("51k", ref=r("r14", "R14"))
    c2 = c_0805_c0g("2.2nF", ref=r("c2", "C2"))
    vt2 = q_bc848b(ref=r("vt2", "VT2"))
    r17 = r_0603("100k", ref=r("r17", "R17"))
    r11 = r_0603("1M", ref=r("r11", "R11"))
    vt3 = q_bc848b(ref=r("vt3", "VT3"))
    r21 = r_0603("10k", ref=r("r21", "R21"))
    r24 = r_0603("100k", ref=r("r24", "R24"))
    r26 = r_0603("100k", ref=r("r26", "R26"))

    r12[1, 2] += tune2_wiper, vco2_int_inv
    r13[1, 2] += tune2_wiper, vco2_int_pos
    r18[1, 2] += vco2_int_pos, gnd
    r14[1, 2] += vco2_int_inv, vco2_sw_col
    c2[1, 2] += vco2_int_inv, vco2_tri
    vt2["C"] += vco2_sw_col
    vt2["B"] += vco2_sw_base
    vt2["E"] += gnd
    r17[1, 2] += vco2_sw_base, vco2_sqr
    r11[1, 2] += trig_raw, vco2_sync_b
    vt3["B"] += vco2_sync_b
    vt3["C"] += vco2_int_inv
    vt3["E"] += vco2_sync_e
    r21[1, 2] += vco2_sync_e, vco2_tri
    r24[1, 2] += gnd, vco2_schmitt_pos
    r26[1, 2] += vco2_schmitt_pos, vco2_sqr

    tp2_ref = resolve_tp_ref("vco2_tri", "TP2", ref_prefix=ref_prefix, test_points=test_points)
    if tp2_ref is not None:
        tp2 = test_point("VCO2_TRI", ref=tp2_ref)
        tp2[1] += vco2_tri

    tp3_ref = resolve_tp_ref("vco2_sqr", "TP3", ref_prefix=ref_prefix, test_points=test_points)
    if tp3_ref is not None:
        tp3 = test_point("VCO2_SQR", ref=tp3_ref)
        tp3[1] += vco2_sqr

    # FM ON/OFF Switch & VCO1 Negative Clamp
    sw1 = sw_toggle_spdt("FM", ref=r("sw1", "SW1"))
    r29 = r_0603("100k", ref=r("r29", "R29"))
    vd6 = d_1n4148w(ref=r("vd6", "VD6"))

    sw1[1] += vco2_tri
    sw1[2] += fm_sw_out
    sw1[3] += gnd
    r29[1, 2] += fm_sw_out, vco1_pitch_sum
    vd6["A"] += vco1_pitch_sum
    vd6["K"] += vco1_pitch_pos

    # VCO1 Carrier (U1D integrator + U1A Schmitt trigger)
    r32 = r_0603("100k", ref=r("r32", "R32"))
    r33 = r_0603("100k", ref=r("r33", "R33"))
    r39 = r_0603("100k", ref=r("r39", "R39"))
    r36 = r_0603("51k", ref=r("r36", "R36"))
    c8 = c_0805_c0g("330pF", ref=r("c8", "C8"))
    vt7 = q_bc848b(ref=r("vt7", "VT7"))
    r37 = r_0603("100k", ref=r("r37", "R37"))
    r31 = r_0603("1M", ref=r("r31", "R31"))
    vt8 = q_bc848b(ref=r("vt8", "VT8"))
    r40 = r_0603("10k", ref=r("r40", "R40"))
    r42 = r_0603("68k", ref=r("r42", "R42"))
    r43 = r_0603("100k", ref=r("r43", "R43"))

    r32[1, 2] += vco1_pitch_pos, vco1_int_inv
    r33[1, 2] += vco1_pitch_pos, vco1_int_pos
    r39[1, 2] += vco1_int_pos, gnd
    r36[1, 2] += vco1_int_inv, vco1_sw_col
    c8[1, 2] += vco1_int_inv, vco1_tri
    vt7["C"] += vco1_sw_col
    vt7["B"] += vco1_sw_base
    vt7["E"] += gnd
    r37[1, 2] += vco1_sw_base, vco1_sqr
    r31[1, 2] += trig_raw, vco1_sync_b
    vt8["B"] += vco1_sync_b
    vt8["C"] += vco1_int_inv
    vt8["E"] += vco1_sync_e
    r40[1, 2] += vco1_sync_e, vco1_tri
    r42[1, 2] += gnd, vco1_schmitt_pos
    r43[1, 2] += vco1_schmitt_pos, vco1_sqr

    tp4_ref = resolve_tp_ref("vco1_tri", "TP4", ref_prefix=ref_prefix, test_points=test_points)
    if tp4_ref is not None:
        tp4 = test_point("VCO1_TRI", ref=tp4_ref)
        tp4[1] += vco1_tri

    tp8_ref = resolve_tp_ref("vco1_sqr", "TP8", ref_prefix=ref_prefix, test_points=test_points)
    if tp8_ref is not None:
        tp8 = test_point("VCO1_SQR", ref=tp8_ref)
        tp8[1] += vco1_sqr


@subcircuit
def sine_shaper_click(
    gnd: Net,
    trig_raw: Net,
    trig_acc_pulse: Net,
    vco1_tri: Net,
    sine_out: Net,
    *,
    ref_prefix: str = "",
    net_prefix: str | None = None,
    refs: dict[str, str] | None = None,
    test_points: dict[str, str | None] | None = None,
) -> None:
    """Dynamic diode-shaped sine shaper (VT10/C17/VD14-VD15) and attack click (VD16/R52)."""
    np = ref_prefix if net_prefix is None else net_prefix

    def r(key: str, default_ref: str) -> str:
        return resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)

    timbre_col = scoped_net("TIMBRE_COL", np)
    timbre_base = scoped_net("TIMBRE_BASE", np)
    timbre_env = scoped_net("TIMBRE_ENV", np)
    click_r_in = scoped_net("CLICK_R_IN", np)

    r44 = r_0603("10k", ref=r("r44", "R44"))
    r45 = r_0603("2k", ref=r("r45", "R45"))
    vt10 = q_bc848b(ref=r("vt10", "VT10"))
    r47 = r_0603("470k", ref=r("r47", "R47"))
    c17 = c_0805_c0g("5.6nF", ref=r("c17", "C17"))
    vd13 = d_1n4148w(ref=r("vd13", "VD13"))
    vd14 = d_1n4148w(ref=r("vd14", "VD14"))
    vd15 = d_1n4148w(ref=r("vd15", "VD15"))
    vd16 = d_1n4148w(ref=r("vd16", "VD16"))
    r52 = r_0603("39k", ref=r("r52", "R52"))

    r44[1, 2] += vco1_tri, sine_out
    r45[1, 2] += vco1_tri, timbre_col
    vt10["C"] += timbre_col
    vt10["B"] += timbre_base
    vt10["E"] += sine_out
    r47[1, 2] += timbre_base, timbre_env
    c17[1, 2] += timbre_env, gnd
    vd13["A"] += trig_acc_pulse
    vd13["K"] += timbre_env
    vd14["A"] += sine_out
    vd14["K"] += gnd
    vd15["A"] += gnd
    vd15["K"] += sine_out
    vd16["A"] += trig_raw
    vd16["K"] += click_r_in
    r52[1, 2] += click_r_in, sine_out

    tp5_ref = resolve_tp_ref("sine_out", "TP5", ref_prefix=ref_prefix, test_points=test_points)
    if tp5_ref is not None:
        tp5 = test_point("SINE_OUT", ref=tp5_ref)
        tp5[1] += sine_out


@subcircuit
def ring_mod_hpf(
    vp: Net,
    vm: Net,
    gnd: Net,
    vco2_sqr: Net,
    vco1_sqr: Net,
    pulse_out: Net,
    *,
    ref_prefix: str = "",
    net_prefix: str | None = None,
    refs: dict[str, str] | None = None,
    test_points: dict[str, str | None] | None = None,
) -> None:
    """XOR diode-bridge ring modulator (VT9) and VT11 Sallen-Key HPF (fc ~7.57 kHz)."""
    np = ref_prefix if net_prefix is None else net_prefix

    def r(key: str, default_ref: str) -> str:
        return resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)

    rm_top = scoped_net("RM_TOP", np)
    rm_bot = scoped_net("RM_BOT", np)
    rm_base = scoped_net("RM_BASE", np)
    rm_out = scoped_net("RM_OUT", np)
    hp_mid = scoped_net("HP_MID", np)
    hp_base = scoped_net("HP_BASE", np)
    hp_emit = scoped_net("HP_EMIT", np)
    hp_out = scoped_net("HP_OUT", np)

    vd8 = d_1n4148w(ref=r("vd8", "VD8"))
    vd10 = d_1n4148w(ref=r("vd10", "VD10"))
    vd11 = d_1n4148w(ref=r("vd11", "VD11"))
    vd12 = d_1n4148w(ref=r("vd12", "VD12"))
    r38 = r_0603("100k", ref=r("r38", "R38"))
    vt9 = q_bc858b(ref=r("vt9", "VT9"))
    r41 = r_0603("10k", ref=r("r41", "R41"))

    vd8["A"] += vco2_sqr
    vd8["K"] += rm_top
    vd10["A"] += vco1_sqr
    vd10["K"] += rm_top
    vd11["A"] += rm_bot
    vd11["K"] += vco2_sqr
    vd12["A"] += rm_bot
    vd12["K"] += vco1_sqr
    r38[1, 2] += rm_bot, rm_base
    vt9["E"] += rm_top
    vt9["B"] += rm_base
    vt9["C"] += rm_out
    r41[1, 2] += rm_out, vm

    tp9_ref = resolve_tp_ref("rm_out", "TP9", ref_prefix=ref_prefix, test_points=test_points)
    if tp9_ref is not None:
        tp9 = test_point("RM_OUT", ref=tp9_ref)
        tp9[1] += rm_out

    c11 = c_0805_c0g("470pF", ref=r("c11", "C11"))
    c16 = c_0805_c0g("470pF", ref=r("c16", "C16"))
    r46 = r_0603("10k", ref=r("r46", "R46"))
    r48 = r_0603("200k", ref=r("r48", "R48"))
    vt11 = q_bc848b(ref=r("vt11", "VT11"))
    r49 = r_0603("10k", ref=r("r49", "R49"))
    c18 = c_0805_c0g("15nF", ref=r("c18", "C18"))
    r50 = r_0603("18k", ref=r("r50", "R50"))

    c11[1, 2] += rm_out, hp_mid
    c16[1, 2] += hp_mid, hp_base
    r46[1, 2] += hp_mid, hp_emit
    r48[1, 2] += hp_base, gnd
    vt11["C"] += vp
    vt11["B"] += hp_base
    vt11["E"] += hp_emit
    r49[1, 2] += hp_emit, vm
    c18[1, 2] += hp_emit, hp_out

    tp6_ref = resolve_tp_ref("hp_out", "TP6", ref_prefix=ref_prefix, test_points=test_points)
    if tp6_ref is not None:
        tp6 = test_point("HP_OUT", ref=tp6_ref)
        tp6[1] += hp_out

    r50[1, 2] += pulse_out, hp_out


@subcircuit
def decay_vca_output(
    vp: Net,
    gnd: Net,
    trig_acc_pulse: Net,
    sine_out: Net,
    pulse_out: Net,
    decay_env: Net,
    decay_env_buf: Net,
    decay_inv_sum: Net,
    decay_env_inv: Net,
    vca_sum: Net,
    vca_out: Net,
    *,
    protect_bjt_vebo: bool = True,
    ref_prefix: str = "",
    net_prefix: str | None = None,
    refs: dict[str, str] | None = None,
    test_points: dict[str, str | None] | None = None,
) -> None:
    """Decay envelope (C19/R6/DECAY CV), bipolar +-DECAY_ENV_BUF null (R61), and VT12 VCA."""
    np = ref_prefix if net_prefix is None else net_prefix

    def r(key: str, default_ref: str) -> str:
        return resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)

    decay_disch = scoped_net("DECAY_DISCH", np)
    decay_emit = scoped_net("DECAY_EMIT", np)
    decay_cv_in = scoped_net("DECAY_CV_IN", np)
    decay_cv_base = scoped_net("DECAY_CV_BASE", np)
    vca_trim_wiper = scoped_net("VCA_TRIM_WIPER", np)
    shape_out = scoped_net("SHAPE_OUT", np)
    vca_in = scoped_net("VCA_IN", np)
    vca_base = scoped_net("VCA_BASE", np)
    audio_out = scoped_net("AUDIO_OUT", np)

    vd17 = d_1n4148w(ref=r("vd17", "VD17"))
    c19 = c_film_wima(
        "1uF",
        ref=r("c19", "C19"),
        footprint="Capacitor_THT:C_Rect_L7.2mm_W5.5mm_P5.00mm_FKS2_FKP2_MKS2_MKP2",
        mpn="MKS2C041001F00JSSD",
    )
    r6 = pot_9mm("A500k", "DECAY", ref=r("r6", "R6"), gnd=gnd)
    r55 = r_0603("470k", ref=r("r55", "R55"))
    r57 = r_0603("4.7k", ref=r("r57", "R57"))
    vt13 = q_bc858b(ref=r("vt13", "VT13"))
    xs4 = jack_mono_switched("DECAY CV", ref=r("xs4", "XS4"))
    r59 = r_0603("1k", ref=r("r59", "R59"))
    vd_dcv = d_bat54s(ref=r("vd_dcv", "VD_DCV"))

    vd17["A"] += trig_acc_pulse
    vd17["K"] += decay_env
    c19[1, 2] += decay_env, gnd
    r6[1] += decay_env
    r6[2] += decay_disch
    r6[3] += decay_disch
    r55[1, 2] += decay_disch, gnd
    if protect_bjt_vebo:
        decay_emit_r = scoped_net("DECAY_EMIT_R", np)
        vd25 = d_schottky_bat54ws(ref=r("vd25", "VD25"))
        r57[1, 2] += decay_disch, decay_emit_r
        vd25["A"] += decay_emit_r
        vd25["K"] += decay_emit
    else:
        r57[1, 2] += decay_disch, decay_emit
    vt13["E"] += decay_emit
    vt13["C"] += gnd
    vt13["B"] += decay_cv_base

    xs4["S"] += gnd
    xs4["TN"] += gnd
    xs4["T"] += decay_cv_in
    r59[1, 2] += decay_cv_in, decay_cv_base
    vd_dcv["A"] += gnd
    vd_dcv["K"] += vp
    vd_dcv["COM"] += decay_cv_base

    tp7_ref = resolve_tp_ref("decay_env_buf", "TP7", ref_prefix=ref_prefix, test_points=test_points)
    if tp7_ref is not None:
        tp7 = test_point("DECAY_ENV_BUF", ref=tp7_ref)
        tp7[1] += decay_env_buf

    r66 = r_0603("100k", ref=r("r66", "R66"))
    r67 = r_0603("100k", ref=r("r67", "R67"))
    r61 = trimmer_smd_3x3("100k", ref=r("r61", "R61"))
    r56 = r_0603("1M", ref=r("r56", "R56"))

    r66[1, 2] += decay_env_buf, decay_inv_sum
    r67[1, 2] += decay_inv_sum, decay_env_inv
    r61[1] += decay_env_buf
    r61[2] += vca_trim_wiper
    r61[3] += decay_env_inv
    r56[1, 2] += vca_sum, vca_trim_wiper

    sw2 = sw_toggle_spdt("SHAPE", ref=r("sw2", "SW2"))
    r51 = r_0603("2k", ref=r("r51", "R51"))
    r53 = r_0603("47R", ref=r("r53", "R53"))
    r54 = r_0603("470k", ref=r("r54", "R54"))
    vt12 = q_bc848b(ref=r("vt12", "VT12"))
    vt12.fields["Notes"] = (
        "!! MUST BE BC848B !! Explicit B gain bin (hFE 200-450 @ 2mA); "
        "never substitute unbinned BC848 or C bin"
    )
    r58 = r_0603("330k", ref=r("r58", "R58"))
    r60 = r_0603("1k", ref=r("r60", "R60"))
    xs5 = jack_mono_switched("OUT", ref=r("xs5", "XS5"))

    sw2[1] += sine_out
    sw2[2] += shape_out
    sw2[3] += pulse_out
    r51[1, 2] += shape_out, vca_in
    r53[1, 2] += vca_in, gnd
    r54[1, 2] += vca_base, decay_env
    vt12["C"] += vca_in
    vt12["B"] += vca_base
    vt12["E"] += vca_sum
    r58[1, 2] += vca_sum, vca_out

    tp_vca_ref = resolve_tp_ref("vca_out", "TP_VCA", ref_prefix=ref_prefix, test_points=test_points)
    if tp_vca_ref is not None:
        tp_vca = test_point("VCA_OUT", ref=tp_vca_ref)
        tp_vca[1] += vca_out

    r60[1, 2] += vca_out, audio_out
    xs5["T"] += audio_out
    xs5["S"] += gnd
    xs5["TN"] += builtins.NC


@subcircuit
def fm_drum_voice(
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
    """Reusable FM Drum Voice @subcircuit with injected rails, ACC cascade, and pre-1k out."""
    np = ref_prefix if net_prefix is None else net_prefix

    def r(key: str, default_ref: str) -> str:
        return resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)

    trig_diff = scoped_net("TRIG_DIFF", np)
    trig_thresh = scoped_net("TRIG_THRESH", np)
    trig_raw = scoped_net("TRIG_RAW", np)
    trig_acc_pulse = scoped_net("TRIG_ACC_PULSE", np)

    tune2_wiper = scoped_net("TUNE2_WIPER", np)
    vco1_pitch_sum = scoped_net("VCO1_PITCH_SUM", np)

    vco2_int_inv = scoped_net("VCO2_INT_INV", np)
    vco2_int_pos = scoped_net("VCO2_INT_POS", np)
    vco2_tri = scoped_net("VCO2_TRI", np)
    vco2_schmitt_pos = scoped_net("VCO2_SCHMITT_POS", np)
    vco2_sqr = scoped_net("VCO2_SQR", np)

    vco1_int_inv = scoped_net("VCO1_INT_INV", np)
    vco1_int_pos = scoped_net("VCO1_INT_POS", np)
    vco1_tri = scoped_net("VCO1_TRI", np)
    vco1_schmitt_pos = scoped_net("VCO1_SCHMITT_POS", np)
    vco1_sqr = scoped_net("VCO1_SQR", np)

    sine_out = scoped_net("SINE_OUT", np)
    pulse_out = scoped_net("PULSE_OUT", np)

    decay_env = scoped_net("DECAY_ENV", np)
    decay_env_buf = scoped_net("DECAY_ENV_BUF", np)
    decay_inv_sum = scoped_net("DECAY_INV_SUM", np)
    decay_env_inv = scoped_net("DECAY_ENV_INV", np)
    vca_sum = scoped_net("VCA_SUM", np)
    vca_out = audio_out_pre if audio_out_pre is not None else scoped_net("VCA_OUT", np)

    # U1 (TL074H): U1A VCO1 Schmitt, U1B VCO2 Schmitt, U1C VCO2 integrator, U1D VCO1 integrator
    u1 = u_tl074h(ref=r("u1", "U1"))
    u1[4] += vp
    u1[11] += vm
    u1[1] += vco1_sqr
    u1[2] += vco1_tri
    u1[3] += vco1_schmitt_pos
    u1[5] += vco2_schmitt_pos
    u1[6] += vco2_tri
    u1[7] += vco2_sqr
    u1[8] += vco2_tri
    u1[9] += vco2_int_inv
    u1[10] += vco2_int_pos
    u1[12] += vco1_int_pos
    u1[13] += vco1_int_inv
    u1[14] += vco1_tri

    c9 = c_0603_x7r("100nF", ref=r("c9", "C9"))
    c10 = c_0603_x7r("100nF", ref=r("c10", "C10"))
    c9[1, 2] += vp, gnd
    c10[1, 2] += vm, gnd

    # U2 (TL074H): U2A Trig comp, U2B +DECAY_ENV_BUF, U2C -DECAY_ENV_BUF, U2D VCA output amp
    u2 = u_tl074h(ref=r("u2", "U2"))
    u2[4] += vp
    u2[11] += vm
    u2[1] += trig_raw
    u2[2] += trig_thresh
    u2[3] += trig_diff
    u2[5] += decay_env
    u2[6] += decay_env_buf
    u2[7] += decay_env_buf
    u2[8] += decay_env_inv
    u2[9] += decay_inv_sum
    u2[10] += gnd
    u2[12] += gnd
    u2[13] += vca_sum
    u2[14] += vca_out

    c12 = c_0603_x7r("100nF", ref=r("c12", "C12"))
    c13 = c_0603_x7r("100nF", ref=r("c13", "C13"))
    c12[1, 2] += vp, gnd
    c13[1, 2] += vm, gnd

    fm_trigger_accent(
        vp,
        gnd,
        trig_diff,
        trig_thresh,
        trig_raw,
        trig_acc_pulse,
        acc_norm_in=acc_norm_in,
        acc_tip_out=acc_tip_out,
        include_manual_button=include_manual_button,
        protect_bjt_vebo=protect_bjt_vebo,
        ref_prefix=ref_prefix,
        net_prefix=np,
        refs=refs,
        test_points=test_points,
        tag=f"{np}fm_trigger_accent",
    )
    fm_led_driver(
        trig_acc_pulse,
        vp,
        gnd,
        ref_prefix=ref_prefix,
        net_prefix=np,
        refs=refs,
        tag=f"{np}fm_led_driver",
    )
    pitch_control_and_envelope(
        vp,
        vm,
        gnd,
        trig_raw,
        tune2_wiper,
        vco1_pitch_sum,
        ref_prefix=ref_prefix,
        net_prefix=np,
        refs=refs,
        test_points=test_points,
        tag=f"{np}pitch_control_and_envelope",
    )
    dual_hard_sync_vcos(
        gnd,
        trig_raw,
        tune2_wiper,
        vco1_pitch_sum,
        vco2_int_inv,
        vco2_int_pos,
        vco2_tri,
        vco2_schmitt_pos,
        vco2_sqr,
        vco1_int_inv,
        vco1_int_pos,
        vco1_tri,
        vco1_schmitt_pos,
        vco1_sqr,
        ref_prefix=ref_prefix,
        net_prefix=np,
        refs=refs,
        test_points=test_points,
        tag=f"{np}dual_hard_sync_vcos",
    )
    sine_shaper_click(
        gnd,
        trig_raw,
        trig_acc_pulse,
        vco1_tri,
        sine_out,
        ref_prefix=ref_prefix,
        net_prefix=np,
        refs=refs,
        test_points=test_points,
        tag=f"{np}sine_shaper_click",
    )
    ring_mod_hpf(
        vp,
        vm,
        gnd,
        vco2_sqr,
        vco1_sqr,
        pulse_out,
        ref_prefix=ref_prefix,
        net_prefix=np,
        refs=refs,
        test_points=test_points,
        tag=f"{np}ring_mod_hpf",
    )
    decay_vca_output(
        vp,
        gnd,
        trig_acc_pulse,
        sine_out,
        pulse_out,
        decay_env,
        decay_env_buf,
        decay_inv_sum,
        decay_env_inv,
        vca_sum,
        vca_out,
        protect_bjt_vebo=protect_bjt_vebo,
        ref_prefix=ref_prefix,
        net_prefix=np,
        refs=refs,
        test_points=test_points,
        tag=f"{np}decay_vca_output",
    )

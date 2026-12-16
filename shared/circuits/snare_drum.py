"""Composable Snare Drum SKiDL Voice @subcircuit for Standalone and Combined unit builds."""

import builtins

from skidl import Net, subcircuit

from .blocks import resolve_ref, resolve_tp_ref, scoped_net, trigger_accent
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
    led_3mm,
    pot_9mm,
    q_bc548_tht_dnp,
    q_bc848b,
    q_bc858b,
    r_0603,
    test_point,
    trimmer_smd_3x3,
    u_tl074h,
)

SNARE_POWER_REFS: dict[str, str] = {
    "r14": "R9",
    "r15": "R10",
    "c1": "C6",
    "c2": "C7",
    "c3": "C8",
    "c4": "C9",
}

_SNARE_TRIGGER_DEFAULTS: dict[str, str] = {
    "xs1": "XS4",
    "r8": "R6",
    "c5": "C1",
    "r10": "R7",
    "vd9": "VD3",
    "sw2": "SW1",
    "r32": "R43",
    "r33": "R44",
    "c5b": "C1B",
    "vd10": "VD10",
    "vd11": "VD11",
    "r11": "R11",
    "r9": "R8",
    "xs2": "XS1",
    "r34": "R45",
    "r12": "R12",
    "vd3": "VD4",
    "vt1": "VT1",
    "r16": "R14",
    "r13": "R13",
    "r17": "R16",
    "vt2": "VT3",
}


@subcircuit
def snare_led_driver(
    trig_pulse: Net,
    led_env: Net,
    led_fb: Net,
    led_drv_out: Net,
    gnd: Net,
    *,
    ref_prefix: str = "",
    net_prefix: str | None = None,
    refs: dict[str, str] | None = None,
) -> None:
    """U2B 5.7x non-inverting Trigger/Accent LED peak stretcher (1k/15nF/1M, <2.1% load)."""
    np = ref_prefix if net_prefix is None else net_prefix

    def r(key: str, default_ref: str) -> str:
        return resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)

    led_chg = scoped_net("LED_CHG", np)
    led_anode = scoped_net("LED_ANODE", np)

    r_led_chg = r_0603("1k", ref=r("r_led_chg", "R_LED_CHG"))
    vd9 = d_1n4148w(ref=r("vd9_led", "VD9"))
    c_led = c_0805_c0g("15nF", ref=r("c_led", "C_LED"))
    r_led_dis = r_0603("1M", ref=r("r_led_dis", "R_LED_DIS"))
    r_led_g = r_0603("10k", ref=r("r_led_g", "R_LED_G"))
    r_led_f = r_0603("47k", ref=r("r_led_f", "R_LED_F"))
    r_led = r_0603("1k", ref=r("r_led", "R_LED"))
    d_trig = led_3mm("TRIG", ref=r("d_trig", "D_TRIG"))

    r_led_chg[1, 2] += trig_pulse, led_chg
    vd9["A"] += led_chg
    vd9["K"] += led_env
    c_led[1, 2] += led_env, gnd
    r_led_dis[1, 2] += led_env, gnd
    r_led_g[1, 2] += led_fb, gnd
    r_led_f[1, 2] += led_fb, led_drv_out
    r_led[1, 2] += led_drv_out, led_anode
    d_trig["A"] += led_anode
    d_trig["K"] += gnd


@subcircuit
def avalanche_noise_preamp(
    vp: Net,
    gnd: Net,
    noise_in: Net,
    noise_fb: Net,
    noise_amp_out: Net,
    *,
    ref_prefix: str = "",
    net_prefix: str | None = None,
    refs: dict[str, str] | None = None,
    test_points: dict[str, str | None] | None = None,
) -> None:
    """Reverse-breakdown avalanche noise generator (SMD + DNP TO-92) and U1A preamp."""
    np = ref_prefix if net_prefix is None else net_prefix

    def r(key: str, default_ref: str) -> str:
        return resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)

    noise_raw = scoped_net("NOISE_RAW", np)
    noise_r18_trim = scoped_net("NOISE_R18_TRIM", np)

    r15 = r_0603("100k", ref=r("r15", "R15"))
    vt2 = q_bc848b(ref=r("vt2", "VT2"))
    vt2_tht = q_bc548_tht_dnp(ref=r("vt2_tht", "VT2_THT"))
    c10 = c_film_wima(
        "1uF",
        ref=r("c10", "C10"),
        footprint="Capacitor_THT:C_Rect_L7.2mm_W5.5mm_P5.00mm_FKS2_FKP2_MKS2_MKP2",
        mpn="MKS2C041001F00JSSD",
    )
    r17 = r_0603("100k", ref=r("r17", "R17"))
    r18a = r_0603("10k", ref=r("r18a", "R18A"))
    rv_noise = trimmer_smd_3x3("50k", ref=r("rv_noise", "RV_NOISE"))
    r20 = r_0603("1M", ref=r("r20", "R20"))

    r15[1, 2] += vp, noise_raw
    vt2["E"] += noise_raw
    vt2["B"] += gnd
    vt2["C"] += builtins.NC
    vt2_tht["E"] += noise_raw
    vt2_tht["B"] += gnd
    vt2_tht["C"] += builtins.NC

    c10[1, 2] += noise_raw, noise_in
    r17[1, 2] += noise_in, gnd

    r18a[1, 2] += noise_fb, noise_r18_trim
    rv_noise[3] += noise_r18_trim
    rv_noise[1] += gnd
    rv_noise[2] += gnd
    r20[1, 2] += noise_fb, noise_amp_out

    tp4_ref = resolve_tp_ref("noise_amp", "TP4", ref_prefix=ref_prefix, test_points=test_points)
    if tp4_ref is not None:
        tp4 = test_point("NOISE_AMP_OUT", ref=tp4_ref)
        tp4[1] += noise_amp_out


@subcircuit
def snappy_vca_hpf(
    vp: Net,
    gnd: Net,
    trig_pulse: Net,
    noise_amp_out: Net,
    hp_in: Net,
    hpf_out: Net,
    noise_out: Net,
    *,
    protect_bjt_vebo: bool = True,
    ref_prefix: str = "",
    net_prefix: str | None = None,
    refs: dict[str, str] | None = None,
    test_points: dict[str, str | None] | None = None,
) -> None:
    """Snappy envelope, SNAPPY CV clamp, BJT noise VCA, and U1B Sallen-Key HPF."""
    np = ref_prefix if net_prefix is None else net_prefix

    def r(key: str, default_ref: str) -> str:
        return resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)

    snappy_env = scoped_net("SNAPPY_ENV", np)
    snappy_emit = scoped_net("SNAPPY_EMIT", np)
    snappy_cv_in = scoped_net("SNAPPY_CV_IN", np)
    snappy_cv_norm = scoped_net("SNAPPY_CV_NORM", np)
    snappy_cv_base = scoped_net("SNAPPY_CV_BASE", np)
    noise_vca_base = scoped_net("NOISE_VCA_BASE", np)
    noise_vca_col = scoped_net("NOISE_VCA_COL", np)
    noise_vca_out = scoped_net("NOISE_VCA_OUT", np)
    hp_mid = scoped_net("HP_MID", np)

    vd5 = d_1n4148w(ref=r("vd5", "VD5"))
    c14 = c_1206_x7r("470nF", ref=r("c14", "C14"))
    r29 = r_0603("22k", ref=r("r29", "R29"))
    vt5 = q_bc858b(ref=r("vt5", "VT5"))
    xs3 = jack_mono_switched("SNAPPY CV", ref=r("xs3", "XS3"))
    r46 = r_0603("100k", ref=r("r46", "R46"))
    r26 = r_0603("1k", ref=r("r26", "R26"))
    vd6 = d_bat54s(ref=r("vd6", "VD6"))
    r5 = pot_9mm("A100k", "SNAPPY", ref=r("r5", "R5"), gnd=gnd)

    vd5["A"] += trig_pulse
    vd5["K"] += snappy_env
    c14[1, 2] += snappy_env, gnd

    tp6_ref = resolve_tp_ref("snappy_env", "TP6", ref_prefix=ref_prefix, test_points=test_points)
    if tp6_ref is not None:
        tp6 = test_point("SNAPPY_ENV", ref=tp6_ref)
        tp6[1] += snappy_env

    if protect_bjt_vebo:
        snappy_emit_r = scoped_net("SNAPPY_EMIT_R", np)
        vd15 = d_schottky_bat54ws(ref=r("vd15", "VD15"))
        r29[1, 2] += snappy_env, snappy_emit_r
        vd15["A"] += snappy_emit_r
        vd15["K"] += snappy_emit
    else:
        r29[1, 2] += snappy_env, snappy_emit
    vt5["E"] += snappy_emit
    vt5["C"] += gnd
    vt5["B"] += snappy_cv_base

    xs3["S"] += gnd
    xs3["TN"] += snappy_cv_norm
    xs3["T"] += snappy_cv_in
    r46[1, 2] += snappy_cv_norm, vp
    r26[1, 2] += snappy_cv_in, snappy_cv_base
    vd6["A"] += gnd
    vd6["K"] += vp
    vd6["COM"] += snappy_cv_base

    r5[1] += snappy_env
    r5[2] += noise_vca_out
    r5[3] += noise_vca_out

    c12 = c_1206_c0g("33nF", ref=r("c12", "C12"))
    r27 = r_0603("1M", ref=r("r27", "R27"))
    vt4 = q_bc848b(ref=r("vt4", "VT4"))
    c15 = c_0805_c0g("2.2nF", ref=r("c15", "C15"))
    vd7 = d_1n4148w(ref=r("vd7", "VD7"))
    c16 = c_0805_c0g("2.2nF", ref=r("c16", "C16"))

    c12[1, 2] += noise_amp_out, noise_vca_base
    r27[1, 2] += vp, noise_vca_base
    vt4["B"] += noise_vca_base
    vt4["E"] += gnd
    vt4["C"] += noise_vca_col
    c15[1, 2] += noise_vca_col, gnd
    vd7["A"] += noise_vca_out
    vd7["K"] += noise_vca_col
    c16[1, 2] += noise_vca_out, gnd

    c17 = c_0805_c0g("1nF", ref=r("c17", "C17"))
    c19 = c_0805_c0g("1nF", ref=r("c19", "C19"))
    r35 = r_0603("22k", ref=r("r35", "R35"))
    r37 = r_0603("100k", ref=r("r37", "R37"))
    c20 = c_0805_c0g("10nF", ref=r("c20", "C20"))

    c17[1, 2] += noise_vca_out, hp_mid
    c19[1, 2] += hp_mid, hp_in
    r35[1, 2] += hp_mid, hpf_out
    r37[1, 2] += hp_in, gnd

    tp7_ref = resolve_tp_ref("hpf_out", "TP7", ref_prefix=ref_prefix, test_points=test_points)
    if tp7_ref is not None:
        tp7 = test_point("HPF_OUT", ref=tp7_ref)
        tp7[1] += hpf_out

    c20[1, 2] += hpf_out, noise_out


@subcircuit
def body_resonator_pitch_decay(
    vp: Net,
    gnd: Net,
    trig_pulse: Net,
    body_trig_in: Net,
    body_inv_in: Net,
    body_out: Net,
    decay_inv_in: Net,
    decay_fb_out: Net,
    tune_cv_buf_in: Net,
    tune_cv_buf_inv: Net,
    tune_cv_buf_out: Net,
    *,
    ref_prefix: str = "",
    net_prefix: str | None = None,
    refs: dict[str, str] | None = None,
    test_points: dict[str, str | None] | None = None,
) -> None:
    """Bridged-T snare body resonator, decay feedback loop, attack transient, and Tune CV."""
    np = ref_prefix if net_prefix is None else net_prefix

    def r(key: str, default_ref: str) -> str:
        return resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)

    t_mid = scoped_net("T_MID", np)
    tune_node = scoped_net("TUNE_NODE", np)
    tune_bot = scoped_net("TUNE_BOT", np)
    attack_chg = scoped_net("ATTACK_CHG", np)
    attack_pot_cw = scoped_net("ATTACK_POT_CW", np)
    attack_env = scoped_net("ATTACK_ENV", np)
    tune_cv_in = scoped_net("TUNE_CV_IN", np)
    tune_cv_wiper = scoped_net("TUNE_CV_WIPER", np)
    vt6_base = scoped_net("VT6_BASE", np)

    r19 = r_0603("10k", ref=r("r19", "R19"))
    r21 = r_0603("1k", ref=r("r21", "R21"))
    r19[1, 2] += trig_pulse, body_trig_in
    r21[1, 2] += body_trig_in, gnd

    c11 = c_1206_c0g("33nF", ref=r("c11", "C11"))
    c13 = c_1206_c0g("33nF", ref=r("c13", "C13"))
    r22 = r_0603("910k", ref=r("r22", "R22"))
    r24 = r_0603("330R", ref=r("r24", "R24"))
    r1 = pot_9mm("B1k", "TUNE", ref=r("r1", "R1"), gnd=gnd)
    r25 = r_0603("470R", ref=r("r25", "R25"))

    c11[1, 2] += body_inv_in, t_mid
    c13[1, 2] += t_mid, body_out
    r22[1, 2] += body_inv_in, body_out
    r24[1, 2] += t_mid, tune_node
    r1[3] += tune_node
    r1[1] += tune_bot
    r1[2] += tune_bot
    r25[1, 2] += tune_bot, gnd

    tp2_ref = resolve_tp_ref("body_out", "TP2", ref_prefix=ref_prefix, test_points=test_points)
    if tp2_ref is not None:
        tp2 = test_point("BODY_OUT", ref=tp2_ref)
        tp2[1] += body_out

    r28 = r_0603("47k", ref=r("r28", "R28"))
    r30 = r_0603("47k", ref=r("r30", "R30"))
    r3 = pot_9mm("B250k", "DECAY", ref=r("r3", "R3"), gnd=gnd)
    r23 = r_0603("470k", ref=r("r23", "R23"))

    r28[1, 2] += body_out, decay_inv_in
    r30[1, 2] += decay_inv_in, decay_fb_out
    r3[2] += decay_inv_in
    r3[3] += decay_inv_in
    r3[1] += decay_fb_out

    tp3_ref = resolve_tp_ref("decay_fb", "TP3", ref_prefix=ref_prefix, test_points=test_points)
    if tp3_ref is not None:
        tp3 = test_point("DECAY_FB_OUT", ref=tp3_ref)
        tp3[1] += decay_fb_out

    r23[1, 2] += decay_fb_out, t_mid

    vd8 = d_1n4148w(ref=r("vd8", "VD8"))
    r33 = r_0603("1k", ref=r("r33", "R33"))
    r2 = pot_9mm("B5k", "ATTACK", ref=r("r2", "R2"), gnd=gnd)
    c18 = c_1206_x7r("470nF", ref=r("c18", "C18"))
    r32 = r_0603("27k", ref=r("r32", "R32"))
    vt6 = q_bc848b(ref=r("vt6", "VT6"))

    vd8["A"] += trig_pulse
    vd8["K"] += attack_chg
    r33[1, 2] += attack_chg, attack_pot_cw
    r2[3] += attack_pot_cw
    r2[1] += attack_env
    r2[2] += attack_env
    c18[1, 2] += attack_env, gnd
    r32[1, 2] += attack_env, vt6_base
    vt6["B"] += vt6_base
    vt6["C"] += tune_node
    vt6["E"] += gnd

    xs2 = jack_mono_switched("TUNE CV", ref=r("xs2", "XS2"))
    r4 = pot_9mm("B100k", "TUNE CV", ref=r("r4", "R4"), gnd=gnd)
    r36 = r_0603("1k", ref=r("r36", "R36"))
    vd_tcv = d_bat54s(ref=r("vd_tcv", "VD_TCV"))
    r34 = r_0603("1k", ref=r("r34", "R34"))
    r31 = r_0603("47k", ref=r("r31", "R31"))

    xs2["S"] += gnd
    xs2["TN"] += gnd
    xs2["T"] += tune_cv_in
    r4[3] += tune_cv_in
    r4[1] += gnd
    r4[2] += tune_cv_wiper
    r36[1, 2] += tune_cv_wiper, tune_cv_buf_in
    vd_tcv["A"] += gnd
    vd_tcv["K"] += vp
    vd_tcv["COM"] += tune_cv_buf_in
    r34[1, 2] += tune_cv_buf_out, tune_cv_buf_inv
    r31[1, 2] += tune_cv_buf_out, vt6_base


@subcircuit
def output_mixer(
    gnd: Net,
    noise_out: Net,
    body_out: Net,
    mix_sum: Net,
    mix_out: Net,
    *,
    ref_prefix: str = "",
    net_prefix: str | None = None,
    refs: dict[str, str] | None = None,
) -> None:
    """Inverting U1C summing mixer and 1k protected audio output jack."""
    np = ref_prefix if net_prefix is None else net_prefix

    def r(key: str, default_ref: str) -> str:
        return resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)

    audio_out = scoped_net("AUDIO_OUT", np)

    r39 = r_0603("10k", ref=r("r39", "R39"))
    r40 = r_0603("100k", ref=r("r40", "R40"))
    r41 = r_0603("33k", ref=r("r41", "R41"))
    r42 = r_0603("1k", ref=r("r42", "R42"))
    xs5 = jack_mono_switched("OUT", ref=r("xs5", "XS5"))

    r39[1, 2] += noise_out, mix_sum
    r40[1, 2] += body_out, mix_sum
    r41[1, 2] += mix_sum, mix_out
    r42[1, 2] += mix_out, audio_out
    xs5["T"] += audio_out
    xs5["S"] += gnd
    xs5["TN"] += builtins.NC


@subcircuit
def snare_drum_voice(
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
    """Reusable Snare Drum Voice @subcircuit with injected rails, ACC cascade, and pre-1k out."""
    np = ref_prefix if net_prefix is None else net_prefix

    def r(key: str, default_ref: str) -> str:
        return resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)

    trig_diff = scoped_net("TRIG_DIFF", np)
    trig_thresh = scoped_net("TRIG_THRESH", np)
    trig_comp_out = scoped_net("TRIG_COMP_OUT", np)
    trig_pulse = scoped_net("TRIG_PULSE", np)

    led_env = scoped_net("LED_ENV", np)
    led_fb = scoped_net("LED_FB", np)
    led_drv_out = scoped_net("LED_DRV_OUT", np)

    noise_in = scoped_net("NOISE_IN", np)
    noise_fb = scoped_net("NOISE_FB", np)
    noise_amp_out = scoped_net("NOISE_AMP_OUT", np)

    hp_in = scoped_net("HP_IN", np)
    hpf_out = scoped_net("HPF_OUT", np)
    noise_out = scoped_net("NOISE_OUT", np)

    body_trig_in = scoped_net("BODY_TRIG_IN", np)
    body_inv_in = scoped_net("BODY_INV_IN", np)
    body_out = scoped_net("BODY_OUT", np)
    decay_inv_in = scoped_net("DECAY_INV_IN", np)
    decay_fb_out = scoped_net("DECAY_FB_OUT", np)

    tune_cv_buf_in = scoped_net("TUNE_CV_BUF_IN", np)
    tune_cv_buf_inv = scoped_net("TUNE_CV_BUF_INV", np)
    tune_cv_buf_out = scoped_net("TUNE_CV_BUF_OUT", np)

    mix_sum = scoped_net("MIX_SUM", np)
    mix_out = audio_out_pre if audio_out_pre is not None else scoped_net("MIX_OUT", np)

    # U1: Clean Audio & CV (U1A noise preamp, U1B Sallen-Key HPF buffer, U1C mixer, U1D Tune CV)
    u1 = u_tl074h(ref=r("u1", "U1"))
    u1[4] += vp
    u1[11] += vm
    u1[1] += noise_amp_out
    u1[2] += noise_fb
    u1[3] += noise_in
    u1[5] += hp_in
    u1[6] += hpf_out
    u1[7] += hpf_out
    u1[8] += mix_out
    u1[9] += mix_sum
    u1[10] += gnd
    u1[12] += tune_cv_buf_in
    u1[13] += tune_cv_buf_inv
    u1[14] += tune_cv_buf_out

    c2 = c_0603_x7r("100nF", ref=r("c2", "C2"))
    c3 = c_0603_x7r("100nF", ref=r("c3", "C3"))
    c2[1, 2] += vp, gnd
    c3[1, 2] += vm, gnd

    # U2: Trigger, LED & Body (U2A trig comp, U2B LED driver, U2C bridged-T body, U2D decay inv)
    u2 = u_tl074h(ref=r("u2", "U2"))
    u2[4] += vp
    u2[11] += vm
    u2[1] += trig_comp_out
    u2[2] += trig_thresh
    u2[3] += trig_diff
    u2[5] += led_env
    u2[6] += led_fb
    u2[7] += led_drv_out
    u2[8] += body_out
    u2[9] += body_inv_in
    u2[10] += body_trig_in
    u2[12] += gnd
    u2[13] += decay_inv_in
    u2[14] += decay_fb_out

    c4 = c_0603_x7r("100nF", ref=r("c4", "C4"))
    c5 = c_0603_x7r("100nF", ref=r("c5", "C5"))
    c4[1, 2] += vp, gnd
    c5[1, 2] += vm, gnd

    trigger_refs = {
        key: resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)
        for key, default_ref in _SNARE_TRIGGER_DEFAULTS.items()
    }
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
        test_points=test_points,
        tag=f"{np}trigger_accent",
    )
    snare_led_driver(
        trig_pulse,
        led_env,
        led_fb,
        led_drv_out,
        gnd,
        ref_prefix=ref_prefix,
        net_prefix=np,
        refs=refs,
        tag=f"{np}snare_led_driver",
    )
    avalanche_noise_preamp(
        vp,
        gnd,
        noise_in,
        noise_fb,
        noise_amp_out,
        ref_prefix=ref_prefix,
        net_prefix=np,
        refs=refs,
        test_points=test_points,
        tag=f"{np}avalanche_noise_preamp",
    )
    snappy_vca_hpf(
        vp,
        gnd,
        trig_pulse,
        noise_amp_out,
        hp_in,
        hpf_out,
        noise_out,
        protect_bjt_vebo=protect_bjt_vebo,
        ref_prefix=ref_prefix,
        net_prefix=np,
        refs=refs,
        test_points=test_points,
        tag=f"{np}snappy_vca_hpf",
    )
    body_resonator_pitch_decay(
        vp,
        gnd,
        trig_pulse,
        body_trig_in,
        body_inv_in,
        body_out,
        decay_inv_in,
        decay_fb_out,
        tune_cv_buf_in,
        tune_cv_buf_inv,
        tune_cv_buf_out,
        ref_prefix=ref_prefix,
        net_prefix=np,
        refs=refs,
        test_points=test_points,
        tag=f"{np}body_resonator_pitch_decay",
    )
    output_mixer(
        gnd,
        noise_out,
        body_out,
        mix_sum,
        mix_out,
        ref_prefix=ref_prefix,
        net_prefix=np,
        refs=refs,
        tag=f"{np}output_mixer",
    )

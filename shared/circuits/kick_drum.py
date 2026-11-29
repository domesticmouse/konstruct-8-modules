"""Composable Kick Drum SKiDL Voice @subcircuit for Standalone and Combined unit builds."""

import builtins

from skidl import Net, subcircuit

from .blocks import led_indicator, resolve_ref, resolve_tp_ref, scoped_net, trigger_accent
from .parts import (
    c_0603_x7r,
    c_0805_c0g,
    c_film_wima,
    d_1n4148w,
    d_bat54s,
    d_schottky_b5819w,
    jack_mono_switched,
    pot_9mm,
    q_bc848b,
    q_bc858b,
    r_0603,
    sw_toggle_spdt,
    test_point,
    u_tl074h,
)


@subcircuit
def pitch_envelope(
    vp: Net,
    gnd: Net,
    trig_pulse: Net,
    t_mid: Net,
    *,
    protect_bjt_vebo: bool = False,
    ref_prefix: str = "",
    net_prefix: str | None = None,
    refs: dict[str, str] | None = None,
    test_points: dict[str, str | None] | None = None,
) -> None:
    """Pitch-sweep envelope, SWEEP range toggle, Pitch CV clamp, and beater-click transient."""
    np = ref_prefix if net_prefix is None else net_prefix

    def r(key: str, default_ref: str) -> str:
        return resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)

    pitch_env_cap = scoped_net("PITCH_ENV_CAP", np)
    c8b_sw = scoped_net("C8B_SW", np)
    tune_decay_top = scoped_net("TUNE_DECAY_TOP", np)
    tune_decay_bot = scoped_net("TUNE_DECAY_BOT", np)
    pitch_cv_in = scoped_net("PITCH_CV_IN", np)
    pitch_cv_pot = scoped_net("PITCH_CV_POT", np)
    pitch_cv_base = scoped_net("PITCH_CV_BASE", np)
    pitch_env_out = scoped_net("PITCH_ENV_OUT", np)
    click_node = scoped_net("CLICK_NODE", np)
    vt5_base = scoped_net("VT5_BASE", np)
    vt5_emit = scoped_net("VT5_EMIT", np)
    tune_depth_top = scoped_net("TUNE_DEPTH_TOP", np)

    vd4 = d_1n4148w(ref=r("vd4", "VD4"))
    c8a = c_film_wima("220nF", ref=r("c8a", "C8A"))
    c8b = c_film_wima("220nF", ref=r("c8b", "C8B"))
    sw1 = sw_toggle_spdt("SWEEP", ref=r("sw1", "SW1"))

    vd4["A"] += trig_pulse
    vd4["K"] += pitch_env_cap
    c8a[1, 2] += pitch_env_cap, gnd
    c8b[1, 2] += c8b_sw, gnd
    sw1[1] += gnd
    sw1[2] += c8b_sw
    sw1[3] += pitch_env_cap

    r18 = r_0603("10k", ref=r("r18", "R18"))
    r5 = pot_9mm("B100k", "TUNE DECAY", ref=r("r5", "R5"), gnd=gnd)
    vt3 = q_bc858b(ref=r("vt3", "VT3"))
    r18[1, 2] += pitch_env_cap, tune_decay_top
    r5[1] += tune_decay_top
    r5[2] += tune_decay_bot
    r5[3] += tune_decay_bot
    if protect_bjt_vebo:
        vt3_emit = scoped_net("VT3_EMIT", np)
        vd15 = d_schottky_b5819w(ref=r("vd15", "VD15"))
        vd15["A"] += tune_decay_bot
        vd15["K"] += vt3_emit
        vt3["E"] += vt3_emit
    else:
        vt3["E"] += tune_decay_bot
    vt3["C"] += gnd
    vt3["B"] += pitch_cv_base

    xs3 = jack_mono_switched("PITCH CV", ref=r("xs3", "XS3"))
    r20 = r_0603("1k", ref=r("r20", "R20"))
    vd5 = d_bat54s(ref=r("vd5", "VD5"))
    r3 = pot_9mm("B100k", "PITCH CV", ref=r("r3", "R3"), gnd=gnd)
    xs3["S"] += gnd
    xs3["TN"] += gnd
    xs3["T"] += pitch_cv_in
    r20[1, 2] += pitch_cv_in, pitch_cv_pot
    vd5["A"] += gnd
    vd5["K"] += vp
    vd5["COM"] += pitch_cv_pot
    r3[3] += pitch_cv_pot
    r3[1] += gnd
    r3[2] += pitch_cv_base

    vt4 = q_bc848b(ref=r("vt4", "VT4"))
    vt4["B"] += pitch_env_cap
    vt4["C"] += vp
    vt4["E"] += pitch_env_out

    tp4_ref = resolve_tp_ref("pitch_env", "TP4", ref_prefix=ref_prefix, test_points=test_points)
    if tp4_ref is not None:
        tp4 = test_point("PITCH_ENV", ref=tp4_ref)
        tp4[1] += pitch_env_out

    c9 = c_0805_c0g("5.6nF", ref=r("c9", "C9"))
    vd6 = d_1n4148w(ref=r("vd6", "VD6"))
    r23 = r_0603("1M", ref=r("r23", "R23"))
    c9[1, 2] += pitch_env_out, click_node
    vd6["A"] += click_node
    vd6["K"] += gnd
    r23[1, 2] += click_node, t_mid

    r19 = r_0603("100k", ref=r("r19", "R19"))
    vt5 = q_bc848b(ref=r("vt5", "VT5"))
    r24 = r_0603("2k", ref=r("r24", "R24"))
    r4 = pot_9mm("B10k", "TUNE DEPTH", ref=r("r4", "R4"), gnd=gnd)
    r19[1, 2] += pitch_env_out, vt5_base
    vt5["B"] += vt5_base
    vt5["C"] += t_mid
    vt5["E"] += vt5_emit
    r24[1, 2] += vt5_emit, tune_depth_top
    r4[1] += tune_depth_top
    r4[2] += tune_depth_top
    r4[3] += gnd


@subcircuit
def resonator_decay(
    gnd: Net,
    trig_pulse: Net,
    t_mid: Net,
    res_out: Net,
    res_inv_in: Net,
    res_trig_in: Net,
    decay_inv_in: Net,
    decay_fb_out: Net,
    *,
    ref_prefix: str = "",
    net_prefix: str | None = None,
    refs: dict[str, str] | None = None,
    test_points: dict[str, str | None] | None = None,
) -> None:
    """Bridged-T resonator tank and external inverting decay feedback loop."""
    np = ref_prefix if net_prefix is None else net_prefix

    def r(key: str, default_ref: str) -> str:
        return resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)

    pitch_bot = scoped_net("PITCH_BOT", np)

    r21 = r_0603("100k", ref=r("r21", "R21"))
    r22 = r_0603("14k", ref=r("r22", "R22"))
    r21[1, 2] += trig_pulse, res_trig_in
    r22[1, 2] += res_trig_in, gnd

    c10 = c_0805_c0g("15nF", ref=r("c10", "C10"))
    c11 = c_0805_c0g("15nF", ref=r("c11", "C11"))
    r25 = r_0603("1M", ref=r("r25", "R25"))
    r2 = pot_9mm("B250k", "PITCH", ref=r("r2", "R2"), gnd=gnd)
    r27 = r_0603("10k", ref=r("r27", "R27"))

    c10[1, 2] += res_inv_in, t_mid
    c11[1, 2] += t_mid, res_out
    r25[1, 2] += res_inv_in, res_out
    r2[1] += t_mid
    r2[2] += t_mid
    r2[3] += pitch_bot
    r27[1, 2] += pitch_bot, gnd

    tp2_ref = resolve_tp_ref("res_out", "TP2", ref_prefix=ref_prefix, test_points=test_points)
    if tp2_ref is not None:
        tp2 = test_point("RES_OUT", ref=tp2_ref)
        tp2[1] += res_out

    r29 = r_0603("47k", ref=r("r29", "R29"))
    r30 = r_0603("47k", ref=r("r30", "R30"))
    r1 = pot_9mm("B1M", "DECAY", ref=r("r1", "R1"), gnd=gnd)
    r28 = r_0603("470k", ref=r("r28", "R28"))

    r29[1, 2] += res_out, decay_inv_in
    r30[1, 2] += decay_inv_in, decay_fb_out
    r1[2] += decay_inv_in
    r1[3] += decay_inv_in
    r1[1] += decay_fb_out

    tp3_ref = resolve_tp_ref("decay_fb", "TP3", ref_prefix=ref_prefix, test_points=test_points)
    if tp3_ref is not None:
        tp3 = test_point("DECAY_FB_OUT", ref=tp3_ref)
        tp3[1] += decay_fb_out

    r28[1, 2] += decay_fb_out, t_mid


@subcircuit
def tone_distortion_output(
    gnd: Net,
    res_out: Net,
    tone_out: Net,
    dist_inv_in: Net,
    dist_out: Net,
    *,
    ref_prefix: str = "",
    net_prefix: str | None = None,
    refs: dict[str, str] | None = None,
    test_points: dict[str, str | None] | None = None,
) -> None:
    """Passive RC tone LPF, soft-clipping overdrive, and 1k protected audio output."""
    np = ref_prefix if net_prefix is None else net_prefix

    def r(key: str, default_ref: str) -> str:
        return resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)

    audio_out = scoped_net("AUDIO_OUT", np)

    r6 = pot_9mm("B50k", "TONE", ref=r("r6", "R6"), gnd=gnd)
    c12 = c_0805_c0g("15nF", ref=r("c12", "C12"))
    r6[1] += res_out
    r6[2] += res_out
    r6[3] += tone_out
    c12[1, 2] += tone_out, gnd

    r31 = r_0603("33k", ref=r("r31", "R31"))
    r7 = pot_9mm("A100k", "DISTORTION", ref=r("r7", "R7"), gnd=gnd)
    c13 = c_0805_c0g("3.3nF", ref=r("c13", "C13"))
    vd7 = d_1n4148w(ref=r("vd7", "VD7"))
    vd8 = d_1n4148w(ref=r("vd8", "VD8"))

    r31[1, 2] += dist_inv_in, gnd
    r7[1] += dist_inv_in
    r7[2] += dist_out
    r7[3] += dist_out
    c13[1, 2] += dist_inv_in, dist_out
    vd7["A"] += dist_inv_in
    vd7["K"] += dist_out
    vd8["A"] += dist_out
    vd8["K"] += dist_inv_in

    tp6_ref = resolve_tp_ref("dist_out", "TP6", ref_prefix=ref_prefix, test_points=test_points)
    if tp6_ref is not None:
        tp6 = test_point("DIST_OUT", ref=tp6_ref)
        tp6[1] += dist_out

    r26 = r_0603("1k", ref=r("r26", "R26"))
    xs4 = jack_mono_switched("OUT", ref=r("xs4", "XS4"))
    r26[1, 2] += dist_out, audio_out
    xs4["T"] += audio_out
    xs4["S"] += gnd
    xs4["TN"] += builtins.NC


@subcircuit
def kick_drum_voice(
    vp: Net,
    vm: Net,
    gnd: Net,
    *,
    acc_norm_in: Net | None = None,
    acc_tip_out: Net | None = None,
    audio_out_pre: Net | None = None,
    include_manual_button: bool = True,
    protect_bjt_vebo: bool = False,
    ref_prefix: str = "",
    net_prefix: str | None = None,
    refs: dict[str, str] | None = None,
    test_points: dict[str, str | None] | None = None,
) -> None:
    """Reusable Kick Drum Voice @subcircuit with injected rails, ACC cascade, and pre-1k out."""
    np = ref_prefix if net_prefix is None else net_prefix

    def r(key: str, default_ref: str) -> str:
        return resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)

    trig_diff = scoped_net("TRIG_DIFF", np)
    trig_thresh = scoped_net("TRIG_THRESH", np)
    trig_comp_out = scoped_net("TRIG_COMP_OUT", np)
    trig_pulse = scoped_net("TRIG_PULSE", np)
    t_mid = scoped_net("T_MID", np)
    res_out = scoped_net("RES_OUT", np)
    res_inv_in = scoped_net("RES_INV_IN", np)
    res_trig_in = scoped_net("RES_TRIG_IN", np)
    decay_inv_in = scoped_net("DECAY_INV_IN", np)
    decay_fb_out = scoped_net("DECAY_FB_OUT", np)
    tone_out = scoped_net("TONE_OUT", np)
    dist_inv_in = scoped_net("DIST_INV_IN", np)
    dist_out = audio_out_pre if audio_out_pre is not None else scoped_net("DIST_OUT", np)

    u1 = u_tl074h(ref=r("u1", "U1"))
    u1[4] += vp
    u1[11] += vm
    u1[1] += res_out
    u1[2] += res_inv_in
    u1[3] += res_trig_in
    u1[5] += gnd
    u1[6] += decay_inv_in
    u1[7] += decay_fb_out
    u1[8] += dist_out
    u1[9] += dist_inv_in
    u1[10] += tone_out
    u1[12] += trig_diff
    u1[13] += trig_thresh
    u1[14] += trig_comp_out

    c6 = c_0603_x7r("100nF", ref=r("c6", "C6"))
    c7 = c_0603_x7r("100nF", ref=r("c7", "C7"))
    c6[1, 2] += vp, gnd
    c7[1, 2] += vm, gnd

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
        refs=refs,
        test_points=test_points,
        tag=f"{np}trigger_accent",
    )
    led_indicator(
        trig_pulse,
        vp,
        gnd,
        ref_prefix=ref_prefix,
        net_prefix=np,
        refs=refs,
        tag=f"{np}led_indicator",
    )
    pitch_envelope(
        vp,
        gnd,
        trig_pulse,
        t_mid,
        protect_bjt_vebo=protect_bjt_vebo,
        ref_prefix=ref_prefix,
        net_prefix=np,
        refs=refs,
        test_points=test_points,
        tag=f"{np}pitch_envelope",
    )
    resonator_decay(
        gnd,
        trig_pulse,
        t_mid,
        res_out,
        res_inv_in,
        res_trig_in,
        decay_inv_in,
        decay_fb_out,
        ref_prefix=ref_prefix,
        net_prefix=np,
        refs=refs,
        test_points=test_points,
        tag=f"{np}resonator_decay",
    )
    tone_distortion_output(
        gnd,
        res_out,
        tone_out,
        dist_inv_in,
        dist_out,
        ref_prefix=ref_prefix,
        net_prefix=np,
        refs=refs,
        test_points=test_points,
        tag=f"{np}tone_distortion_output",
    )

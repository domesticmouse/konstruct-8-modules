"""SKiDL circuit and KiCad 10 schematic generator for the Kick Drum Standalone module."""

import builtins
from pathlib import Path

from shared.circuits.env import configure_skidl_env, register_footprint_paths

configure_skidl_env(Path(__file__).resolve().parent)

from skidl import Net, subcircuit  # noqa: E402

from shared.circuits.blocks import led_indicator, power_input, trigger_accent  # noqa: E402
from shared.circuits.export import export_module  # noqa: E402
from shared.circuits.parts import (  # noqa: E402
    c_0603_x7r,
    c_0805_c0g,
    c_film_wima,
    d_1n4148w,
    d_bat54s,
    jack_mono_switched,
    pot_9mm,
    q_bc848b,
    q_bc858b,
    r_0603,
    sw_toggle_spdt,
    test_point,
    u_tl074h,
)

register_footprint_paths()


@subcircuit
def pitch_envelope(vp: Net, gnd: Net, trig_pulse: Net, t_mid: Net) -> None:
    """Pitch-sweep envelope, SWEEP range toggle, Pitch CV clamp, and beater-click transient."""
    pitch_env_cap = Net("PITCH_ENV_CAP")
    c8b_sw = Net("C8B_SW")
    tune_decay_top = Net("TUNE_DECAY_TOP")
    tune_decay_bot = Net("TUNE_DECAY_BOT")
    pitch_cv_in = Net("PITCH_CV_IN")
    pitch_cv_pot = Net("PITCH_CV_POT")
    pitch_cv_base = Net("PITCH_CV_BASE")
    pitch_env_out = Net("PITCH_ENV_OUT")
    click_node = Net("CLICK_NODE")
    vt5_base = Net("VT5_BASE")
    vt5_emit = Net("VT5_EMIT")
    tune_depth_top = Net("TUNE_DEPTH_TOP")

    vd4 = d_1n4148w(ref="VD4")
    c8a = c_film_wima("220nF", ref="C8A")
    c8b = c_film_wima("220nF", ref="C8B")
    sw1 = sw_toggle_spdt("SWEEP", ref="SW1")

    vd4["A"] += trig_pulse
    vd4["K"] += pitch_env_cap
    c8a[1, 2] += pitch_env_cap, gnd
    c8b[1, 2] += c8b_sw, gnd
    sw1[1] += gnd
    sw1[2] += c8b_sw
    sw1[3] += pitch_env_cap

    r18 = r_0603("10k", ref="R18")
    r5 = pot_9mm("B100k", "TUNE DECAY", ref="R5")
    vt3 = q_bc858b(ref="VT3")
    r18[1, 2] += pitch_env_cap, tune_decay_top
    r5[1] += tune_decay_top
    r5[2] += tune_decay_bot
    r5[3] += tune_decay_bot
    vt3["E"] += tune_decay_bot
    vt3["C"] += gnd
    vt3["B"] += pitch_cv_base

    xs3 = jack_mono_switched("PITCH CV", ref="XS3")
    r20 = r_0603("1k", ref="R20")
    vd5 = d_bat54s(ref="VD5")
    r3 = pot_9mm("B100k", "PITCH CV", ref="R3")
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

    vt4 = q_bc848b(ref="VT4")
    tp4 = test_point("PITCH_ENV", ref="TP4")
    vt4["B"] += pitch_env_cap
    vt4["C"] += vp
    vt4["E"] += pitch_env_out
    tp4[1] += pitch_env_out

    c9 = c_0805_c0g("5.6nF", ref="C9")
    vd6 = d_1n4148w(ref="VD6")
    r23 = r_0603("1M", ref="R23")
    c9[1, 2] += pitch_env_out, click_node
    vd6["A"] += click_node
    vd6["K"] += gnd
    r23[1, 2] += click_node, t_mid

    r19 = r_0603("100k", ref="R19")
    vt5 = q_bc848b(ref="VT5")
    r24 = r_0603("2k", ref="R24")
    r4 = pot_9mm("B10k", "TUNE DEPTH", ref="R4")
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
) -> None:
    """Bridged-T resonator tank and external inverting decay feedback loop."""
    pitch_bot = Net("PITCH_BOT")

    r21 = r_0603("100k", ref="R21")
    r22 = r_0603("14k", ref="R22")
    r21[1, 2] += trig_pulse, res_trig_in
    r22[1, 2] += res_trig_in, gnd

    c10 = c_0805_c0g("15nF", ref="C10")
    c11 = c_0805_c0g("15nF", ref="C11")
    r25 = r_0603("1M", ref="R25")
    r2 = pot_9mm("B250k", "PITCH", ref="R2")
    r27 = r_0603("10k", ref="R27")
    tp2 = test_point("RES_OUT", ref="TP2")

    c10[1, 2] += res_inv_in, t_mid
    c11[1, 2] += t_mid, res_out
    r25[1, 2] += res_inv_in, res_out
    r2[1] += t_mid
    r2[2] += t_mid
    r2[3] += pitch_bot
    r27[1, 2] += pitch_bot, gnd
    tp2[1] += res_out

    r29 = r_0603("47k", ref="R29")
    r30 = r_0603("47k", ref="R30")
    r1 = pot_9mm("B1M", "DECAY", ref="R1")
    r28 = r_0603("470k", ref="R28")
    tp3 = test_point("DECAY_FB_OUT", ref="TP3")

    r29[1, 2] += res_out, decay_inv_in
    r30[1, 2] += decay_inv_in, decay_fb_out
    r1[2] += decay_inv_in
    r1[3] += decay_inv_in
    r1[1] += decay_fb_out
    tp3[1] += decay_fb_out
    r28[1, 2] += decay_fb_out, t_mid


@subcircuit
def tone_distortion_output(
    gnd: Net,
    res_out: Net,
    tone_out: Net,
    dist_inv_in: Net,
    dist_out: Net,
) -> None:
    """Passive RC tone LPF, soft-clipping overdrive, and 1k protected audio output."""
    audio_out = Net("AUDIO_OUT")

    r6 = pot_9mm("B50k", "TONE", ref="R6")
    c12 = c_0805_c0g("15nF", ref="C12")
    r6[1] += res_out
    r6[2] += tone_out
    r6[3] += tone_out
    c12[1, 2] += tone_out, gnd

    r31 = r_0603("33k", ref="R31")
    r7 = pot_9mm("A100k", "DISTORTION", ref="R7")
    c13 = c_0805_c0g("3.3nF", ref="C13")
    vd7 = d_1n4148w(ref="VD7")
    vd8 = d_1n4148w(ref="VD8")
    tp6 = test_point("DIST_OUT", ref="TP6")

    r31[1, 2] += dist_inv_in, gnd
    r7[1] += dist_inv_in
    r7[2] += dist_out
    r7[3] += dist_out
    c13[1, 2] += dist_inv_in, dist_out
    vd7["A"] += dist_inv_in
    vd7["K"] += dist_out
    vd8["A"] += dist_out
    vd8["K"] += dist_inv_in
    tp6[1] += dist_out

    r26 = r_0603("1k", ref="R26")
    xs4 = jack_mono_switched("OUT", ref="XS4")
    r26[1, 2] += dist_out, audio_out
    xs4["T"] += audio_out
    xs4["S"] += gnd
    xs4["TN"] += builtins.NC


def build_kick_drum() -> tuple[Net, Net, Net]:
    """Assemble the complete Kick Drum Standalone module circuit."""
    vp = Net("+12V")
    vm = Net("-12V")
    gnd = Net("GND")
    vm.stub = True

    trig_diff = Net("TRIG_DIFF")
    trig_thresh = Net("TRIG_THRESH")
    trig_comp_out = Net("TRIG_COMP_OUT")
    trig_pulse = Net("TRIG_PULSE")
    t_mid = Net("T_MID")
    res_out = Net("RES_OUT")
    res_inv_in = Net("RES_INV_IN")
    res_trig_in = Net("RES_TRIG_IN")
    decay_inv_in = Net("DECAY_INV_IN")
    decay_fb_out = Net("DECAY_FB_OUT")
    tone_out = Net("TONE_OUT")
    dist_inv_in = Net("DIST_INV_IN")
    dist_out = Net("DIST_OUT")

    u1 = u_tl074h(ref="U1")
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

    c6 = c_0603_x7r("100nF", ref="C6")
    c7 = c_0603_x7r("100nF", ref="C7")
    c6[1, 2] += vp, gnd
    c7[1, 2] += vm, gnd

    power_input(vp, vm, gnd, tag="power_input")
    trigger_accent(
        vp,
        gnd,
        trig_diff,
        trig_thresh,
        trig_comp_out,
        trig_pulse,
        include_manual_button=True,
        tag="trigger_accent",
    )
    led_indicator(trig_pulse, vp, gnd, tag="led_indicator")
    pitch_envelope(vp, gnd, trig_pulse, t_mid, tag="pitch_envelope")
    resonator_decay(
        gnd,
        trig_pulse,
        t_mid,
        res_out,
        res_inv_in,
        res_trig_in,
        decay_inv_in,
        decay_fb_out,
        tag="resonator_decay",
    )
    tone_distortion_output(
        gnd,
        res_out,
        tone_out,
        dist_inv_in,
        dist_out,
        tag="tone_distortion_output",
    )
    return vp, vm, gnd


if __name__ == "__main__":
    rails = build_kick_drum()
    export_module(
        Path(__file__).resolve().parent / "kicad",
        "kick_drum",
        rails,
    )

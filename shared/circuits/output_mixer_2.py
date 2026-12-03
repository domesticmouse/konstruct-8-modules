"""Composable Output Mixer 2 SKiDL @subcircuit for Standalone and Combined unit builds."""

from __future__ import annotations

import builtins
from collections.abc import Callable, Sequence

from skidl import POWER, Net, Part, subcircuit

from .blocks import resolve_ref, resolve_tp_ref, scoped_net
from .parts import (
    c_0603_x7r,
    c_0805_c0g,
    c_elec_47u_35v,
    c_film_wima,
    d_1n4148w,
    d_bat54s,
    d_schottky_b5819w,
    jack_mono_switched,
    jack_trs_non_switching,
    led_3mm_bipolar,
    pot_9mm,
    power_header_2x5,
    r_0603,
    r_1206_05w,
    test_point,
    u_opa1688,
    u_tl074h,
)


@subcircuit
def mixer_power_input(
    vp_mix: Net,
    vm_mix: Net,
    vp_hp: Net,
    vm_hp: Net,
    gnd: Net,
    *,
    ref_prefix: str = "",
    net_prefix: str | None = None,
    refs: dict[str, str] | None = None,
    test_points: dict[str, str | None] | None = None,
) -> None:
    """Shared +-12V Eurorack entry splitting post-Schottky into +-12V_MIX and +-12V_HP."""
    np = ref_prefix if net_prefix is None else net_prefix

    def r(key: str, default_ref: str) -> str:
        return resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)

    pwr_in_pos = scoped_net("PWR_IN_POS", np)
    pwr_prot_pos = scoped_net("PWR_PROT_POS", np)
    pwr_in_neg = scoped_net("PWR_IN_NEG", np)
    pwr_prot_neg = scoped_net("PWR_PROT_NEG", np)

    j_pwr = power_header_2x5(ref=r("j_pwr", "J_PWR"))
    pwr_in_neg += j_pwr[1, 2]
    gnd += j_pwr[3, 4, 5, 6, 7, 8]
    pwr_in_pos += j_pwr[9, 10]

    vd1 = d_schottky_b5819w(ref=r("vd1", "VD1"))
    vd2 = d_schottky_b5819w(ref=r("vd2", "VD2"))
    pwr_in_pos += vd1["A"]
    pwr_prot_pos += vd1["K"]
    pwr_in_neg += vd2["K"]
    pwr_prot_neg += vd2["A"]

    # Branch A: +-12V_MIX (U1, U2, VD_INS clamp)
    r11 = r_1206_05w("10R", ref=r("r11", "R11"))
    r12 = r_1206_05w("10R", ref=r("r12", "R12"))
    c1 = c_elec_47u_35v(ref=r("c1", "C1"))
    c2 = c_elec_47u_35v(ref=r("c2", "C2"))
    c3 = c_0603_x7r("100nF", ref=r("c3", "C3"))
    c4 = c_0603_x7r("100nF", ref=r("c4", "C4"))

    r11[1, 2] += pwr_prot_pos, vp_mix
    r12[1, 2] += pwr_prot_neg, vm_mix
    c1[1] += vp_mix
    c1[2] += gnd
    c2[1] += gnd
    c2[2] += vm_mix
    c3[1, 2] += vp_mix, gnd
    c4[1, 2] += vm_mix, gnd

    # Branch B: +-12V_HP (dedicated to U3 OPA1688IDR)
    r11b = r_1206_05w("10R", ref=r("r11b", "R11B"))
    r12b = r_1206_05w("10R", ref=r("r12b", "R12B"))
    c1b = c_elec_47u_35v(ref=r("c1b", "C1B"))
    c2b = c_elec_47u_35v(ref=r("c2b", "C2B"))

    r11b[1, 2] += pwr_prot_pos, vp_hp
    r12b[1, 2] += pwr_prot_neg, vm_hp
    c1b[1] += vp_hp
    c1b[2] += gnd
    c2b[1] += gnd
    c2b[2] += vm_hp

    tp_p12_ref = resolve_tp_ref("p12", "TP_P12", ref_prefix=ref_prefix, test_points=test_points)
    if tp_p12_ref is not None:
        tp_p12 = test_point("+12V_MIX", ref=tp_p12_ref)
        tp_p12[1] += vp_mix

    tp_n12_ref = resolve_tp_ref("n12", "TP_N12", ref_prefix=ref_prefix, test_points=test_points)
    if tp_n12_ref is not None:
        tp_n12 = test_point("-12V_MIX", ref=tp_n12_ref)
        tp_n12[1] += vm_mix

    tp_gnd_ref = resolve_tp_ref("gnd", "TP_GND", ref_prefix=ref_prefix, test_points=test_points)
    if tp_gnd_ref is not None:
        tp_gnd = test_point("GND", ref=tp_gnd_ref)
        tp_gnd[1] += gnd

    vp_mix.drive = POWER
    vm_mix.drive = POWER
    vp_hp.drive = POWER
    vm_hp.drive = POWER
    gnd.drive = POWER
    vm_mix.stub = True
    vm_hp.stub = True


@subcircuit
def output_mixer_2(
    vp_mix: Net,
    vm_mix: Net,
    vp_hp: Net,
    vm_hp: Net,
    gnd: Net,
    *,
    in_norm_feeds: Sequence[Net | None] | None = None,
    ref_prefix: str = "",
    net_prefix: str | None = None,
    refs: dict[str, str] | None = None,
    test_points: dict[str, str | None] | None = None,
    pot_factory: Callable[..., Part] = pot_9mm,
) -> None:
    """Reusable Output Mixer 2 @subcircuit with injected split rails and normalled inputs."""
    np = ref_prefix if net_prefix is None else net_prefix

    def r(key: str, default_ref: str) -> str:
        return resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)

    if in_norm_feeds is not None and len(in_norm_feeds) != 4:
        raise ValueError(f"Expected 4 in_norm_feeds entries, got {len(in_norm_feeds)}")

    norm_nets = [
        feed if (in_norm_feeds is not None and (feed := in_norm_feeds[i]) is not None) else gnd
        for i in range(4)
    ]

    # Internal audio & control nets
    return_fx_in = scoped_net("RETURN_FX_IN", np)
    return_fx_lvl = scoped_net("RETURN_FX_LVL", np)
    main_sum = scoped_net("MAIN_SUM", np)
    drive_ccw = scoped_net("DRIVE_CCW", np)
    clip_node = scoped_net("CLIP_NODE", np)
    drive_fb = scoped_net("DRIVE_FB", np)
    drive_cw = scoped_net("DRIVE_CW", np)
    drive_wiper = scoped_net("DRIVE", np)

    send_sum = scoped_net("SEND_SUM", np)
    send_inv1_out = scoped_net("SEND_INV1_OUT", np)
    send_inv2_in = scoped_net("SEND_INV2_IN", np)
    send_inv2_out = scoped_net("SEND_INV2_OUT", np)
    send_fx = scoped_net("SEND_FX", np)

    insert_fx_in_norm = scoped_net("INSERT_FX_IN_NORM", np)
    insert_fx_out = scoped_net("INSERT_FX_OUT", np)
    insert_fx_in = scoped_net("INSERT_FX_IN", np)
    post_ins_ac = scoped_net("POST_INS_AC", np)
    post_ins_clamp = scoped_net("POST_INS_CLAMP", np)
    post_ins_buf = scoped_net("POST_INS_BUF", np)
    sig_led_drv = scoped_net("SIG_LED_DRV", np)
    sig_led_anode = scoped_net("SIG_LED_ANODE", np)

    line_inv = scoped_net("LINE_INV", np)
    line_drv = scoped_net("LINE_DRV", np)
    line_out_tip = scoped_net("LINE_OUT_TIP", np)
    line_out_ring = scoped_net("LINE_OUT_RING", np)

    phones_tip_inv = scoped_net("PHONES_TIP_INV", np)
    phones_tip_drv = scoped_net("PHONES_TIP_DRV", np)
    phones_out_tip = scoped_net("PHONES_OUT_TIP", np)
    phones_ring_inv = scoped_net("PHONES_RING_INV", np)
    phones_ring_drv = scoped_net("PHONES_RING_DRV", np)
    phones_out_ring = scoped_net("PHONES_OUT_RING", np)

    # U1 (TL074H): U1A main 5-ch summer, U1B send summer, U1C send phase inverter, U1D drive makeup
    u1 = u_tl074h(ref=r("u1", "U1"))
    u1[4] += vp_mix
    u1[11] += vm_mix
    u1[3] += gnd
    u1[2] += main_sum
    u1[1] += drive_ccw
    u1[5] += gnd
    u1[6] += send_sum
    u1[7] += send_inv1_out
    u1[10] += gnd
    u1[9] += send_inv2_in
    u1[8] += send_inv2_out
    u1[12] += clip_node
    u1[13] += drive_fb
    u1[14] += drive_cw

    c5 = c_0603_x7r("100nF", ref=r("c5", "C5"))
    c6 = c_0603_x7r("100nF", ref=r("c6", "C6"))
    c5[1, 2] += vp_mix, gnd
    c6[1, 2] += vm_mix, gnd

    # U2 (TL074H): U2A SIG LED follower, U2B post-insert buf, U2C -0.33x line out, U2D DRIVE buf
    u2 = u_tl074h(ref=r("u2", "U2"))
    u2[4] += vp_mix
    u2[11] += vm_mix
    u2[3] += post_ins_buf
    u2[2] += sig_led_drv
    u2[1] += sig_led_drv
    u2[5] += post_ins_clamp
    u2[6] += post_ins_buf
    u2[7] += post_ins_buf
    u2[10] += gnd
    u2[9] += line_inv
    u2[8] += line_drv
    u2[12] += drive_wiper
    u2[13] += insert_fx_in_norm
    u2[14] += insert_fx_in_norm

    c7 = c_0603_x7r("100nF", ref=r("c7", "C7"))
    c8 = c_0603_x7r("100nF", ref=r("c8", "C8"))
    c7[1, 2] += vp_mix, gnd
    c8[1, 2] += vm_mix, gnd

    # U3 (OPA1688IDR): U3A Ring driver, U3B Tip driver on dedicated +-12V_HP
    u3 = u_opa1688(ref=r("u3", "U3"))
    u3[8] += vp_hp
    u3[4] += vm_hp
    u3[3] += gnd
    u3[2] += phones_ring_inv
    u3[1] += phones_ring_drv
    u3[5] += gnd
    u3[6] += phones_tip_inv
    u3[7] += phones_tip_drv

    c9 = c_0603_x7r("100nF", ref=r("c9", "C9"))
    c10 = c_0603_x7r("100nF", ref=r("c10", "C10"))
    c9[1, 2] += vp_hp, gnd
    c10[1, 2] += vm_hp, gnd

    # Channels 1-4: Jacks (XS1-XS4), Level pots (R1-R4), Send pots (R5-R8), Summing resistors
    channel_specs = (
        (1, "xs1", "XS1", "r1", "R1", "r5", "R5", "r14", "R14", "r18", "R18"),
        (2, "xs2", "XS2", "r2", "R2", "r6", "R6", "r15", "R15", "r19", "R19"),
        (3, "xs3", "XS3", "r3", "R3", "r7", "R7", "r16", "R16", "r20", "R20"),
        (4, "xs4", "XS4", "r4", "R4", "r8", "R8", "r17", "R17", "r21", "R21"),
    )
    for (
        ch,
        xs_k,
        xs_d,
        lvl_k,
        lvl_d,
        snd_k,
        snd_d,
        rm_k,
        rm_d,
        rs_k,
        rs_d,
    ) in channel_specs:
        in_net = scoped_net(f"IN{ch}", np)
        lvl_w = scoped_net(f"INPUT{ch}_LVL", np)
        snd_w = scoped_net(f"INPUT{ch}_SEND", np)

        xs = jack_mono_switched(f"IN {ch}", ref=r(xs_k, xs_d))
        r_lvl = pot_factory("A100k", f"LVL {ch}", ref=r(lvl_k, lvl_d), gnd=gnd)
        r_snd = pot_factory("A100k", f"SEND {ch}", ref=r(snd_k, snd_d), gnd=gnd)
        r_main = r_0603("100k", ref=r(rm_k, rm_d))
        r_send = r_0603("100k", ref=r(rs_k, rs_d))

        xs["S"] += gnd
        xs["TN"] += norm_nets[ch - 1]
        xs["T"] += in_net

        r_lvl[1] += gnd
        r_lvl[2] += lvl_w
        r_lvl[3] += in_net
        r_main[1, 2] += lvl_w, main_sum

        r_snd[1] += gnd
        r_snd[2] += snd_w
        r_snd[3] += in_net
        r_send[1, 2] += snd_w, send_sum

    # Aux Return FX input & level (XS7, R9, R13) + Main feedback (R22)
    xs7 = jack_mono_switched("RETURN", ref=r("xs7", "XS7"))
    r9 = pot_factory("A100k", "RETURN", ref=r("r9", "R9"), gnd=gnd)
    r13 = r_0603("100k", ref=r("r13", "R13"))
    r22 = r_0603("100k", ref=r("r22", "R22"))

    xs7["S"] += gnd
    xs7["TN"] += gnd
    xs7["T"] += return_fx_in
    r9[1] += gnd
    r9[2] += return_fx_lvl
    r9[3] += return_fx_in
    r13[1, 2] += return_fx_lvl, main_sum
    r22[1, 2] += main_sum, drive_ccw

    tp1_ref = resolve_tp_ref("drive_ccw", "TP1", ref_prefix=ref_prefix, test_points=test_points)
    if tp1_ref is not None:
        tp1 = test_point("DRIVE_CCW", ref=tp1_ref)
        tp1[1] += drive_ccw

    # Pre-fader Aux Send summing feedback, phase restoration & SEND jack (R23, R25, R26, R29, XS6)
    r23 = r_0603("100k", ref=r("r23", "R23"))
    r25 = r_0603("100k", ref=r("r25", "R25"))
    r26 = r_0603("100k", ref=r("r26", "R26"))
    r29 = r_0603("470R", ref=r("r29", "R29"))
    xs6 = jack_mono_switched("SEND", ref=r("xs6", "XS6"))

    r23[1, 2] += send_sum, send_inv1_out
    r25[1, 2] += send_inv1_out, send_inv2_in
    r26[1, 2] += send_inv2_in, send_inv2_out

    tp_send_ref = resolve_tp_ref("send", "TP_SEND", ref_prefix=ref_prefix, test_points=test_points)
    if tp_send_ref is not None:
        tp_send = test_point("SEND_INV2_OUT", ref=tp_send_ref)
        tp_send[1] += send_inv2_out

    r29[1, 2] += send_inv2_out, send_fx
    xs6["T"] += send_fx
    xs6["S"] += gnd
    xs6["TN"] += builtins.NC

    # Parallel diode overdrive + DRIVE crossfader (R24, VD3, VD4, R27, R28, R10)
    r24 = r_0603("15k", ref=r("r24", "R24"))
    vd3 = d_1n4148w(ref=r("vd3", "VD3"))
    vd4 = d_1n4148w(ref=r("vd4", "VD4"))
    r27 = r_0603("15k", ref=r("r27", "R27"))
    r28 = r_0603("100k", ref=r("r28", "R28"))
    r10 = pot_factory("B100k", "DRIVE", ref=r("r10", "R10"), gnd=gnd)

    r24[1, 2] += drive_ccw, clip_node
    vd3["A"] += clip_node
    vd3["K"] += gnd
    vd4["A"] += gnd
    vd4["K"] += clip_node
    r27[1, 2] += drive_fb, gnd
    r28[1, 2] += drive_fb, drive_cw

    tp2_ref = resolve_tp_ref("drive_cw", "TP2", ref_prefix=ref_prefix, test_points=test_points)
    if tp2_ref is not None:
        tp2 = test_point("DRIVE_CW", ref=tp2_ref)
        tp2[1] += drive_cw

    r10[1] += drive_ccw
    r10[2] += drive_wiper
    r10[3] += drive_cw

    tp_ins_ref = resolve_tp_ref("insert", "TP_INS", ref_prefix=ref_prefix, test_points=test_points)
    if tp_ins_ref is not None:
        tp_ins = test_point("INSERT_FX_IN_NORM", ref=tp_ins_ref)
        tp_ins[1] += insert_fx_in_norm

    # Normalled Insert FX loop, AC coupling, bipolar clamp & buffered SIG LED
    r31 = r_0603("470R", ref=r("r31", "R31"))
    xs8 = jack_mono_switched("INS OUT", ref=r("xs8", "XS8"))
    xs9 = jack_mono_switched("INS IN", ref=r("xs9", "XS9"))
    c11 = c_film_wima(
        "1uF",
        ref=r("c11", "C11"),
        footprint="Capacitor_THT:C_Rect_L7.2mm_W5.5mm_P5.00mm_FKS2_FKP2_MKS2_MKP2",
        mpn="MKS2C041001F00JSSD",
    )
    r30 = r_0603("100k", ref=r("r30", "R30"))
    r_ins_prot = r_0603("1k", ref=r("r_ins_prot", "R_INS_PROT"))
    vd_ins = d_bat54s(ref=r("vd_ins", "VD_INS"))
    r_led = r_0603("1k", ref=r("r_led", "R_LED"))
    d_sig = led_3mm_bipolar("SIG", ref=r("d_sig", "D_SIG"))

    r31[1, 2] += insert_fx_in_norm, insert_fx_out
    xs8["T"] += insert_fx_out
    xs8["S"] += gnd
    xs8["TN"] += builtins.NC

    xs9["S"] += gnd
    xs9["TN"] += insert_fx_in_norm
    xs9["T"] += insert_fx_in
    c11[1, 2] += insert_fx_in, post_ins_ac
    r30[1, 2] += post_ins_ac, gnd
    r_ins_prot[1, 2] += post_ins_ac, post_ins_clamp
    # CRITICAL: Bipolar audio clamp strictly to +-12V_MIX (never GND on pin 1)
    vd_ins["A"] += vm_mix
    vd_ins["K"] += vp_mix
    vd_ins["COM"] += post_ins_clamp

    tp_post_ref = resolve_tp_ref("post", "TP_POST", ref_prefix=ref_prefix, test_points=test_points)
    if tp_post_ref is not None:
        tp_post = test_point("POST_INS_BUF", ref=tp_post_ref)
        tp_post[1] += post_ins_buf

    r_led[1, 2] += sig_led_drv, sig_led_anode
    d_sig[2] += sig_led_anode  # Pin 2 (AK): anti-parallel bipolar R/G signal side
    d_sig[1] += gnd  # Pin 1 (KA): anti-parallel bipolar R/G ground return

    # Dual-mono Line Out (U2C -> R40/R41 -> XS10 TRS)
    r34 = r_0603("100k", ref=r("r34", "R34"))
    r37 = r_0603("33k", ref=r("r37", "R37"))
    c14 = c_0805_c0g("22pF", ref=r("c14", "C14"))
    r40 = r_0603("470R", ref=r("r40", "R40"))
    r41 = r_0603("470R", ref=r("r41", "R41"))
    xs10 = jack_trs_non_switching("LINE", ref=r("xs10", "XS10"))

    r34[1, 2] += post_ins_buf, line_inv
    r37[1, 2] += line_inv, line_drv
    c14[1, 2] += line_inv, line_drv
    r40[1, 2] += line_drv, line_out_tip
    r41[1, 2] += line_drv, line_out_ring
    xs10["T"] += line_out_tip
    xs10["R"] += line_out_ring
    xs10["S"] += gnd

    # Dual-mono Headphone Out (U3B Tip, U3A Ring -> R38/R39 -> XS5 TRS)
    r32 = r_0603("10k", ref=r("r32", "R32"))
    r35 = r_0603("3.3k", ref=r("r35", "R35"))
    c12 = c_0805_c0g("220pF", ref=r("c12", "C12"))
    r38 = r_1206_05w("10R", ref=r("r38", "R38"))

    r33 = r_0603("10k", ref=r("r33", "R33"))
    r36 = r_0603("3.3k", ref=r("r36", "R36"))
    c13 = c_0805_c0g("220pF", ref=r("c13", "C13"))
    r39 = r_1206_05w("10R", ref=r("r39", "R39"))
    xs5 = jack_trs_non_switching("PHONES", ref=r("xs5", "XS5"))

    r32[1, 2] += post_ins_buf, phones_tip_inv
    r35[1, 2] += phones_tip_inv, phones_tip_drv
    c12[1, 2] += phones_tip_inv, phones_tip_drv
    r38[1, 2] += phones_tip_drv, phones_out_tip

    r33[1, 2] += post_ins_buf, phones_ring_inv
    r36[1, 2] += phones_ring_inv, phones_ring_drv
    c13[1, 2] += phones_ring_inv, phones_ring_drv
    r39[1, 2] += phones_ring_drv, phones_out_ring

    xs5["T"] += phones_out_tip
    xs5["R"] += phones_out_ring
    xs5["S"] += gnd

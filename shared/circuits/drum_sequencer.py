"""Reusable SKiDL @subcircuit blocks for the 34 HP Drum Sequencer (EDUDRSQ3 + Option 3)."""

from __future__ import annotations

import builtins
from dataclasses import dataclass

from skidl import POWER, Net, Part, subcircuit

from .blocks import power_input
from .parts import (
    c_0603_x7r,
    c_1206_x7r,
    d_1n4148w,
    d_bat54s,
    jack_mono_switched,
    led_3mm,
    pin_header_1x12,
    pot_9mm,
    q_mmbt3904,
    q_mmbt3906,
    r_0603,
    sw_cherry_mx,
    sw_toggle_dpdt_on_on_on,
    sw_toggle_spdt,
    test_point,
    u_cd4015bm,
    u_cd4520bm,
    u_tl074h,
)


@dataclass(frozen=True)
class TrackRefs:
    """Reference designators for one of the four identical Sequencer Tracks."""

    track_num: int
    dd_a: str
    dd_b: str
    c_dec_a: str
    c_dec_b: str
    c_deb: str
    r_deb: str
    r_clr_pnp: str
    r_pnp_pd: str
    vt_entry: str
    vd_entry: str
    r_clr_npn: str
    vt_clr: str
    r_fb_pd: str
    vt_fb: str
    vd_fb: str
    r_data_pd: str
    sw_half: str
    sw_len: str
    vd_and: str
    r_and: str
    da3_pins: tuple[int, int, int]  # (in_pos, in_neg, out)
    r_gate_out: str
    xs_gate: str
    r_led_b: str
    vt_led: str
    r_led_lim: str
    r_dac_82k: str
    r_dac_39k: str
    r_dac_20k: str
    r_dac_10k: str
    r_dac_pd: str
    vt_cv: str
    r_cv_load: str
    r_cv_out: str
    xs_cv: str


TRACK_CONFIGS: tuple[TrackRefs, ...] = (
    TrackRefs(
        track_num=1,
        dd_a="DD1",
        dd_b="DD2",
        c_dec_a="C2",
        c_dec_b="C3",
        c_deb="C27",
        r_deb="R102",
        r_clr_pnp="R9",
        r_pnp_pd="R16",
        vt_entry="VT1",
        vd_entry="VD6",
        r_clr_npn="R11",
        vt_clr="VT2",
        r_fb_pd="R23",
        vt_fb="VT5",
        vd_fb="VD8",
        r_data_pd="R28",
        sw_half="SW1",
        sw_len="SW5",
        vd_and="VD12",
        r_and="R32",
        da3_pins=(3, 2, 1),
        r_gate_out="R46",
        xs_gate="XS3",
        r_led_b="R47",
        vt_led="VT14",
        r_led_lim="R55",
        r_dac_82k="R36",
        r_dac_39k="R37",
        r_dac_20k="R38",
        r_dac_10k="R39",
        r_dac_pd="R44",
        vt_cv="VT12",
        r_cv_load="R50",
        r_cv_out="R52",
        xs_cv="XS11",
    ),
    TrackRefs(
        track_num=2,
        dd_a="DD3",
        dd_b="DD4",
        c_dec_a="C10",
        c_dec_b="C12",
        c_deb="C29",
        r_deb="R103",
        r_clr_pnp="R65",
        r_pnp_pd="R70",
        vt_entry="VT18",
        vd_entry="VD14",
        r_clr_npn="R67",
        vt_clr="VT19",
        r_fb_pd="R72",
        vt_fb="VT22",
        vd_fb="VD17",
        r_data_pd="R74",
        sw_half="SW2",
        sw_len="SW6",
        vd_and="VD19",
        r_and="R78",
        da3_pins=(5, 6, 7),
        r_gate_out="R90",
        xs_gate="XS4",
        r_led_b="R91",
        vt_led="VT28",
        r_led_lim="R98",
        r_dac_82k="R80",
        r_dac_39k="R81",
        r_dac_20k="R82",
        r_dac_10k="R83",
        r_dac_pd="R88",
        vt_cv="VT26",
        r_cv_load="R94",
        r_cv_out="R96",
        xs_cv="XS12",
    ),
    TrackRefs(
        track_num=3,
        dd_a="DD5",
        dd_b="DD6",
        c_dec_a="C13",
        c_dec_b="C19",
        c_deb="C28",
        r_deb="R104",
        r_clr_pnp="R10",
        r_pnp_pd="R17",
        vt_entry="VT3",
        vd_entry="VD7",
        r_clr_npn="R12",
        vt_clr="VT4",
        r_fb_pd="R24",
        vt_fb="VT6",
        vd_fb="VD9",
        r_data_pd="R29",
        sw_half="SW3",
        sw_len="SW7",
        vd_and="VD13",
        r_and="R33",
        da3_pins=(10, 9, 8),
        r_gate_out="R48",
        xs_gate="XS5",
        r_led_b="R49",
        vt_led="VT15",
        r_led_lim="R56",
        r_dac_82k="R40",
        r_dac_39k="R41",
        r_dac_20k="R42",
        r_dac_10k="R43",
        r_dac_pd="R45",
        vt_cv="VT13",
        r_cv_load="R51",
        r_cv_out="R53",
        xs_cv="XS13",
    ),
    TrackRefs(
        track_num=4,
        dd_a="DD7",
        dd_b="DD8",
        c_dec_a="C22",
        c_dec_b="C23",
        c_deb="C30",
        r_deb="R105",
        r_clr_pnp="R66",
        r_pnp_pd="R71",
        vt_entry="VT20",
        vd_entry="VD15",
        r_clr_npn="R68",
        vt_clr="VT21",
        r_fb_pd="R73",
        vt_fb="VT23",
        vd_fb="VD18",
        r_data_pd="R75",
        sw_half="SW4",
        sw_len="SW8",
        vd_and="VD20",
        r_and="R79",
        da3_pins=(12, 13, 14),
        r_gate_out="R92",
        xs_gate="XS6",
        r_led_b="R93",
        vt_led="VT29",
        r_led_lim="R99",
        r_dac_82k="R84",
        r_dac_39k="R85",
        r_dac_20k="R86",
        r_dac_10k="R87",
        r_dac_pd="R89",
        vt_cv="VT27",
        r_cv_load="R95",
        r_cv_out="R97",
        xs_cv="XS14",
    ),
)


@subcircuit
def sequencer_power_input(vp: Net, vm: Net, gnd: Net) -> None:
    """Standardized +-12V Eurorack power entry preserving EDUDRSQ3 power designators."""
    power_input(
        vp,
        vm,
        gnd,
        refs={
            "j_pwr": "J_PWR",
            "vd1": "VD4",
            "vd2": "VD5",
            "r14": "R19",
            "r15": "R20",
            "c1": "C4",
            "c2": "C5",
            "c3": "C8",
            "c4": "C9",
        },
        test_points={
            "p12": "TP_P12",
            "n12": "TP_N12",
            "gnd": "TP_GND_L",
        },
        tag="power_entry",
    )
    tp_gnd_r = test_point("GND", ref="TP_GND_R")
    tp_gnd_r[1] += gnd


@subcircuit
def reset_in_stage(vp: Net, gnd: Net, div_reset: Net) -> None:
    """Option 3 divider-only rising-edge RESET IN jack and 2-BJT 0V/+12V level shifter."""
    reset_in = Net("RESET_IN")
    reset_diff = Net("RESET_DIFF")
    rst_q1_b = Net("RST_Q1_B")
    rst_q2_b = Net("RST_Q2_B")

    xs15 = jack_mono_switched("RST IN", ref="XS15")
    xs15["S"] += gnd
    xs15["TN"] += gnd
    xs15["T"] += reset_in

    r_pd = r_0603("100k", ref="R107")
    c_diff = c_0603_x7r("10nF", ref="C32")
    r_diff = r_0603("100k", ref="R108")
    vd_clamp = d_bat54s(ref="VD21", preferred=True)

    r_pd[1, 2] += reset_in, gnd
    c_diff[1, 2] += reset_in, reset_diff
    r_diff[1, 2] += reset_diff, gnd
    vd_clamp["A"] += gnd
    vd_clamp["K"] += vp
    vd_clamp["COM"] += reset_diff

    r_b1 = r_0603("100k", ref="R109")
    r_b1_pd = r_0603("47k", ref="R110")
    vt_rst1 = q_mmbt3904(ref="VT30")
    r_c1 = r_0603("22k", ref="R111")
    r_b2 = r_0603("10k", ref="R112")
    vt_rst2 = q_mmbt3906(ref="VT31")
    r_out_pd = r_0603("10k", ref="R113")

    r_b1[1, 2] += reset_diff, rst_q1_b
    r_b1_pd[1, 2] += rst_q1_b, gnd
    vt_rst1["B"] += rst_q1_b
    vt_rst1["E"] += gnd
    vt_rst1["C"] += r_c1[1]

    r_c1[2] += rst_q2_b
    r_b2[1, 2] += vp, rst_q2_b
    vt_rst2["B"] += rst_q2_b
    vt_rst2["E"] += vp
    vt_rst2["C"] += div_reset
    r_out_pd[1, 2] += div_reset, gnd

    tp_reset = test_point("DIV_RST", ref="TP_RESET")
    tp_reset[1] += div_reset


@subcircuit
def clock_and_divider(
    vp: Net,
    vm: Net,
    gnd: Net,
    da2: Part,
    div_reset: Net,
    sixteenth: Net,
    eighth: Net,
    quarter: Net,
    half: Net,
) -> None:
    """Internal clock oscillator, CLOCK IN comparator, CD4520BM divider, and DA5 buffers."""
    clk_osc_inv = Net("CLK_OSC_INV")
    clk_r15_node = Net("CLK_R15_NODE")
    clk_osc_pos = Net("CLK_OSC_POS")
    clk_osc_out = Net("CLK_OSC_OUT")
    clock_in_norm = Net("CLOCK_IN_NORM")
    clock_in_node = Net("CLOCK_IN_NODE")
    clk_cmp_pos = Net("CLK_CMP_POS")
    clk_cmp_ref = Net("CLK_CMP_REF")
    clk_cmp_out = Net("CLK_CMP_OUT")
    clk_vt8_b = Net("CLK_VT8_B")
    clk_vt9_b = Net("CLK_VT9_B")
    bar_div = Net("BAR")
    div32 = Net("DIV32")
    div64 = Net("DIV64")

    # Internal relaxation oscillator (DA2A)
    c1 = c_1206_x7r("1uF", ref="C1")
    r3 = pot_9mm("B250k", "TEMPO", ref="R3", gnd=gnd)
    r15 = r_0603("15k", ref="R15")
    r6 = r_0603("100k", ref="R6")
    r8 = r_0603("100k", ref="R8")

    c1[1, 2] += gnd, clk_osc_inv
    r3[1] += clk_osc_inv  # CCW
    r3[2] += clk_osc_inv  # W
    r3[3] += clk_r15_node  # CW
    r15[1, 2] += clk_r15_node, clk_osc_out
    r6[1, 2] += gnd, clk_osc_pos
    r8[1, 2] += clk_osc_pos, clk_osc_out
    da2[2] += clk_osc_inv
    da2[3] += clk_osc_pos
    da2[1] += clk_osc_out

    tp1 = test_point("CLK_OSC", ref="TP1")
    tp1[1] += clk_osc_out

    # Normalled CLOCK IN + BAT54S clamp + 100k pulldown + DA2B comparator
    r18 = r_0603("1k", ref="R18")
    xs1 = jack_mono_switched("CLK IN", ref="XS1")
    r_clk_pd = r_0603("100k", ref="R114")
    vd_clk_clamp = d_bat54s(ref="VD22", preferred=True)
    r22 = r_0603("10k", ref="R22")
    r21 = r_0603("100k", ref="R21")
    r26 = r_0603("27k", ref="R26")

    r18[1, 2] += clock_in_norm, clk_osc_out
    xs1["S"] += gnd
    xs1["TN"] += clock_in_norm
    xs1["T"] += clock_in_node
    r_clk_pd[1, 2] += clock_in_node, gnd
    vd_clk_clamp["A"] += gnd
    vd_clk_clamp["K"] += vp
    vd_clk_clamp["COM"] += clock_in_node
    r22[1, 2] += clock_in_node, clk_cmp_pos
    r21[1, 2] += vp, clk_cmp_ref
    r26[1, 2] += clk_cmp_ref, gnd
    da2[5] += clk_cmp_pos
    da2[6] += clk_cmp_ref
    da2[7] += clk_cmp_out

    # Push-pull 0V/+12V clock level shifter (VT8/VT9/VD11)
    r30 = r_0603("2k", ref="R30")
    r31 = r_0603("2k", ref="R31")
    vd11 = d_1n4148w(ref="VD11")
    vt8 = q_mmbt3904(ref="VT8")
    vt9 = q_mmbt3906(ref="VT9")

    r30[1, 2] += clk_cmp_out, clk_vt8_b
    r31[1, 2] += clk_cmp_out, clk_vt9_b
    vd11["A"] += gnd
    vd11["K"] += clk_vt8_b
    vt8["B"] += clk_vt8_b
    vt8["C"] += vp
    vt8["E"] += sixteenth
    vt9["B"] += clk_vt9_b
    vt9["C"] += gnd
    vt9["E"] += sixteenth

    tp_clk16 = test_point("CLK16", ref="TP_CLK16")
    tp_clk16[1] += sixteenth

    # Cascaded CD4520BM binary divider (DA4A -> DA4B)
    da4 = u_cd4520bm(ref="DA4")
    c18 = c_0603_x7r("100nF", ref="C18")
    da4[16] += vp
    da4[8] += gnd
    c18[1, 2] += vp, gnd

    da4[1] += sixteenth  # DA4A.CK
    da4[2] += vp  # DA4A.EN
    da4[3] += eighth  # /2
    da4[4] += quarter  # /4
    da4[5] += half  # /8
    da4[6] += bar_div  # /16
    da4[7] += div_reset  # DA4A.RES

    da4[9] += gnd  # DA4B.CK = GND (clocked on falling edge of EN)
    da4[10] += bar_div  # DA4B.EN <- DA4A.Q4 (/16)
    da4[11] += div32  # /32 (2-bar)
    da4[12] += div64  # /64 (4-bar)
    da4[13] += builtins.NC
    da4[14] += builtins.NC
    da4[15] += div_reset  # DA4B.RES

    tp_half = test_point("HALF", ref="TP_HALF")
    tp_half[1] += half
    tp_div32 = test_point("/32", ref="TP_DIV32")
    tp_div32[1] += div32
    tp_div64 = test_point("/64", ref="TP_DIV64")
    tp_div64[1] += div64

    # Tempo LED driver (VT16 + VD3)
    tempo_led_b = Net("TEMPO_LED_B")
    tempo_led_e = Net("TEMPO_LED_E")
    tempo_led_a = Net("TEMPO_LED_A")
    r54 = r_0603("10k", ref="R54")
    vt16 = q_mmbt3904(ref="VT16")
    r58 = r_0603("4.7k", ref="R58")
    vd3 = led_3mm("CLK", ref="VD3")

    r54[1, 2] += quarter, tempo_led_b
    vt16["B"] += tempo_led_b
    vt16["C"] += vp
    vt16["E"] += tempo_led_e
    r58[1, 2] += tempo_led_e, tempo_led_a
    vd3["A"] += tempo_led_a
    vd3["K"] += gnd

    # Option 3 DA5 (4th TL074H) buffering CLK / 1/8 / 1/4 / BAR outputs (1k series)
    da5 = u_tl074h(ref="DA5")
    c33 = c_0603_x7r("100nF", ref="C33")
    c34 = c_0603_x7r("100nF", ref="C34")
    da5[4] += vp
    da5[11] += vm
    c33[1, 2] += vp, gnd
    c34[1, 2] += vm, gnd

    for src_net, pins, r_ref, xs_ref, label, net_prefix in (
        (sixteenth, (3, 2, 1), "R59", "XS9", "CLK", "CLOCK"),
        (eighth, (5, 6, 7), "R60", "XS2", "1/8", "EIGHTH"),
        (quarter, (10, 9, 8), "R61", "XS10", "1/4", "QUARTER"),
        (bar_div, (12, 13, 14), "R115", "XS16", "BAR", "BAR"),
    ):
        buf_net = Net(f"{net_prefix}_BUF")
        out_net = Net(f"{net_prefix}_OUT")
        in_p, in_n, out_p = pins
        da5[in_p] += src_net
        da5[in_n] += buf_net
        da5[out_p] += buf_net
        r_out = r_0603("1k", ref=r_ref)
        xs = jack_mono_switched(label, ref=xs_ref)
        r_out[1, 2] += buf_net, out_net
        xs["T"] += out_net
        xs["S"] += gnd
        xs["TN"] += builtins.NC


@subcircuit
def sequencer_track(
    cfg: TrackRefs,
    vp: Net,
    gnd: Net,
    sixteenth: Net,
    eighth: Net,
    clear_mode: Net,
    trig_raw: Net,
    led_a_out: Net,
    da3: Part,
) -> None:
    """One of four identical 16-bit cyclic shift-register Tracks (T1-T4)."""
    p = f"T{cfg.track_num}"

    trig_net = Net(f"{p}_TRIG")
    vt_entry_b = Net(f"{p}_ENTRY_B")
    vt_entry_c = Net(f"{p}_ENTRY_C")
    vt_clr_b = Net(f"{p}_CLR_B")
    vt_fb_b = Net(f"{p}_FB_B")
    fb_raw = Net(f"{p}_FB_RAW")
    vt_fb_e = Net(f"{p}_FB_E")
    data_in = Net(f"{p}_DATA_IN")
    trk_clk = Net(f"{p}_CLK")
    len_link = Net(f"{p}_LEN_LINK")

    step1 = Net(f"{p}_STEP1")
    step3 = Net(f"{p}_STEP3")
    step4 = Net(f"{p}_STEP4")
    step6 = Net(f"{p}_STEP6")
    step7 = Net(f"{p}_STEP7")
    step8 = Net(f"{p}_STEP8")
    step12 = Net(f"{p}_STEP12")
    step16 = Net(f"{p}_STEP16")

    gate_in = Net(f"{p}_GATE_IN")
    gate_buf = Net(f"{p}_GATE_BUF")
    gate_out = Net(f"{p}_GATE_OUT")
    led_b = Net(f"{p}_LED_B")
    led_e = Net(f"{p}_LED_E")
    cv_sum = Net(f"{p}_CV_SUM")
    cv_buf = Net(f"{p}_CV_BUF")
    cv_out = Net(f"{p}_CV_OUT")

    # 100R debounce surge limiter + 100nF debounce cap
    r_deb = r_0603("100R", ref=cfg.r_deb)
    c_deb = c_0603_x7r("100nF", ref=cfg.c_deb)
    r_deb[1, 2] += trig_raw, trig_net
    c_deb[1, 2] += trig_net, gnd

    # Step-entry PNP gate & clear-mode feedback break
    r_clr_pnp = r_0603("10k", ref=cfg.r_clr_pnp)
    r_pnp_pd = r_0603("1M", ref=cfg.r_pnp_pd)
    vt_entry = q_mmbt3906(ref=cfg.vt_entry)
    vd_entry = d_1n4148w(ref=cfg.vd_entry)

    r_clr_pnp[1, 2] += clear_mode, vt_entry_b
    r_pnp_pd[1, 2] += vt_entry_b, gnd
    vt_entry["B"] += vt_entry_b
    vt_entry["E"] += trig_net
    vt_entry["C"] += vt_entry_c
    vd_entry["A"] += vt_entry_c
    vd_entry["K"] += data_in

    r_clr_npn = r_0603("100k", ref=cfg.r_clr_npn)
    vt_clr = q_mmbt3904(ref=cfg.vt_clr)
    r_fb_pd = r_0603("1M", ref=cfg.r_fb_pd)
    vt_fb = q_mmbt3906(ref=cfg.vt_fb)
    vd_fb = d_1n4148w(ref=cfg.vd_fb)
    r_data_pd = r_0603("100k", ref=cfg.r_data_pd)

    r_clr_npn[1, 2] += clear_mode, vt_clr_b
    vt_clr["B"] += vt_clr_b
    vt_clr["C"] += trig_net
    vt_clr["E"] += vt_fb_b
    r_fb_pd[1, 2] += vt_fb_b, gnd
    vt_fb["B"] += vt_fb_b
    vd_fb["A"] += fb_raw
    vd_fb["K"] += vt_fb_e
    vt_fb["E"] += vt_fb_e
    vt_fb["C"] += data_in
    r_data_pd[1, 2] += data_in, gnd

    # HALF TIME SPDT (UP = 1/2 EIGHTH, DOWN = 1/1 SIXTEENTH)
    sw_half = sw_toggle_spdt(f"HALF {cfg.track_num}", ref=cfg.sw_half)
    sw_half[1] += eighth
    sw_half[2] += trk_clk
    sw_half[3] += sixteenth

    # LENGTH DPDT ON-ON-ON Type 1 (.3<->.5 jumper: UP = 16, MID = 12, DOWN = 7)
    sw_len = sw_toggle_dpdt_on_on_on(f"LEN {cfg.track_num}", ref=cfg.sw_len)
    sw_len[1] += step7
    sw_len[2] += fb_raw
    sw_len[3] += len_link
    sw_len[4] += step12
    sw_len[5] += len_link
    sw_len[6] += step16

    # 16-bit cascaded shift registers (2x CD4015BM)
    dd_a = u_cd4015bm(ref=cfg.dd_a)
    dd_b = u_cd4015bm(ref=cfg.dd_b)
    c_dec_a = c_0603_x7r("100nF", ref=cfg.c_dec_a)
    c_dec_b = c_0603_x7r("100nF", ref=cfg.c_dec_b)

    for dd, c_dec in ((dd_a, c_dec_a), (dd_b, c_dec_b)):
        dd[16] += vp
        dd[8] += gnd
        c_dec[1, 2] += vp, gnd
        dd[6] += gnd  # MR_A
        dd[14] += gnd  # MR_B
        dd[9] += trk_clk  # CP_A
        dd[1] += trk_clk  # CP_B

    dd_a[7] += data_in  # D_A
    dd_a[5] += step1  # Q1_A
    dd_a[4] += builtins.NC  # Q2_A
    dd_a[3] += step3  # Q3_A
    dd_a[10] += step4  # Q4_A
    dd_a[15] += step4  # D_B
    dd_a[13] += builtins.NC  # Q1_B
    dd_a[12] += step6  # Q2_B
    dd_a[11] += step7  # Q3_B
    dd_a[2] += step8  # Q4_B

    dd_b[7] += step8  # D_A
    dd_b[5] += builtins.NC
    dd_b[4] += builtins.NC
    dd_b[3] += builtins.NC
    dd_b[10] += step12  # Q4_A
    dd_b[15] += step12  # D_B
    dd_b[13] += builtins.NC
    dd_b[12] += builtins.NC
    dd_b[11] += builtins.NC
    dd_b[2] += step16  # Q4_B

    # Clock-ANDed GATE OUT buffer (DA3) + 1k series + in-button LED driver
    r_and = r_0603("100k", ref=cfg.r_and)
    vd_and = d_1n4148w(ref=cfg.vd_and)
    in_p, in_n, out_p = cfg.da3_pins
    r_and[1, 2] += gate_in, step1
    vd_and["A"] += gate_in
    vd_and["K"] += trk_clk
    da3[in_p] += gate_in
    da3[in_n] += gate_buf
    da3[out_p] += gate_buf

    r_gate_out = r_0603("1k", ref=cfg.r_gate_out)
    xs_gate = jack_mono_switched(f"GATE {cfg.track_num}", ref=cfg.xs_gate)
    r_gate_out[1, 2] += gate_buf, gate_out
    xs_gate["T"] += gate_out
    xs_gate["S"] += gnd
    xs_gate["TN"] += builtins.NC

    r_led_b = r_0603("10k", ref=cfg.r_led_b)
    vt_led = q_mmbt3904(ref=cfg.vt_led)
    r_led_lim = r_0603("4.7k", ref=cfg.r_led_lim)
    r_led_b[1, 2] += gate_buf, led_b
    vt_led["B"] += led_b
    vt_led["C"] += vp
    vt_led["E"] += led_e
    r_led_lim[1, 2] += led_e, led_a_out

    # 4-bit binary-weighted stepped CV DAC (10k/20k/39k/82k + 15k) + emitter follower
    r_82k = r_0603("82k", ref=cfg.r_dac_82k)
    r_39k = r_0603("39k", ref=cfg.r_dac_39k)
    r_20k = r_0603("20k", ref=cfg.r_dac_20k)
    r_10k = r_0603("10k", ref=cfg.r_dac_10k)
    r_pd = r_0603("15k", ref=cfg.r_dac_pd)
    vt_cv = q_mmbt3904(ref=cfg.vt_cv)
    r_cv_load = r_0603("100k", ref=cfg.r_cv_load)
    r_cv_out = r_0603("1k", ref=cfg.r_cv_out)
    xs_cv = jack_mono_switched(f"CV {cfg.track_num}", ref=cfg.xs_cv)

    r_82k[1, 2] += step6, cv_sum
    r_39k[1, 2] += step4, cv_sum
    r_20k[1, 2] += step3, cv_sum
    r_10k[1, 2] += step1, cv_sum
    r_pd[1, 2] += cv_sum, gnd
    vt_cv["B"] += cv_sum
    vt_cv["C"] += vp
    vt_cv["E"] += cv_buf
    r_cv_load[1, 2] += cv_buf, gnd
    r_cv_out[1, 2] += cv_buf, cv_out
    xs_cv["T"] += cv_out
    xs_cv["S"] += gnd
    xs_cv["TN"] += builtins.NC


@subcircuit
def syncable_lfo(
    lfo_num: int,
    vp: Net,
    gnd: Net,
    quarter: Net,
    half: Net,
    da1: Part,
    da2: Part,
    *,
    schmitt_pins: tuple[int, int, int],  # (in_pos, in_neg, out)
    integ_pins: tuple[int, int, int],  # (in_pos, in_neg, out)
    out_buf_pins: tuple[int, int, int],  # (in_pos, in_neg, out) on DA2
    sw_sync_ref: str,
    c_sync_ref: str,
    r_sync_pd_ref: str,
    r_sync_b_ref: str,
    vd_vebo_ref: str,
    vt_rst_ref: str,
    r_rst_lim_ref: str,
    r_sch_fb_ref: str,
    r_sch_in_ref: str,
    r_freq_min_ref: str,
    r_freq_pot_ref: str,
    c_int_ref: str,
    tp_ref: str,
    c_dc_ref: str,
    vd_clamp_ref: str,
    vt_buf_ref: str,
    r_depth_pot_ref: str,
    r_led_ref: str,
    vd_led_ref: str,
    r_out_ref: str,
    xs_out_ref: str,
) -> None:
    """Clock-syncable triangle LFO with Option 3 V_EBO clamp and DA2C/D unity output buffer."""
    p = f"LFO{lfo_num}"
    sync_link = Net(f"{p}_SYNC_LINK")
    sync_in = Net(f"{p}_SYNC_IN")
    sync_diff = Net(f"{p}_SYNC_DIFF")
    vt_rst_b = Net(f"{p}_RST_B")
    vt_rst_c = Net(f"{p}_RST_C")
    sch_pos = Net(f"{p}_SCHMITT_POS")
    sq_out = Net(f"{p}_SQ")
    freq_node = Net(f"{p}_FREQ_NODE")
    int_in = Net(f"{p}_INT_IN")
    tri_out = Net(f"{p}_TRI")
    clamp_node = Net(f"{p}_CLAMP")
    vt_buf_e = Net(f"{p}_BUF_E")
    depth_w = Net(f"{p}_DEPTH_W")
    buf_out = Net(f"{p}_BUF_OUT")
    lfo_out = Net(f"{p}_OUT")
    led_a = Net(f"{p}_LED_A")

    # SYNC DPDT ON-ON-ON Type 1 (UP = 1/4, MID = 1/2, DOWN = OFF)
    sw_sync = sw_toggle_dpdt_on_on_on(f"LFO{lfo_num} SYNC", ref=sw_sync_ref)
    sw_sync[1] += quarter
    sw_sync[2] += sync_in
    sw_sync[3] += sync_link
    sw_sync[4] += half
    sw_sync[5] += sync_link
    sw_sync[6] += builtins.NC

    # Hard-sync differentiator (100nF + 1M) + VT reverse-V_EBO clamp
    c_sync = c_0603_x7r("100nF", ref=c_sync_ref)
    r_sync_pd = r_0603("1M", ref=r_sync_pd_ref)
    r_sync_b = r_0603("200k", ref=r_sync_b_ref)
    vd_vebo = d_1n4148w(ref=vd_vebo_ref)
    vt_rst = q_mmbt3904(ref=vt_rst_ref)
    r_rst_lim = r_0603("2k", ref=r_rst_lim_ref)

    c_sync[1, 2] += sync_in, sync_diff
    r_sync_pd[1, 2] += gnd, sync_diff
    r_sync_b[1, 2] += sync_diff, vt_rst_b
    vd_vebo["A"] += gnd
    vd_vebo["K"] += vt_rst_b
    vt_rst["B"] += vt_rst_b
    vt_rst["E"] += int_in
    vt_rst["C"] += vt_rst_c
    r_rst_lim[1, 2] += vt_rst_c, tri_out

    # Schmitt-integrator triangle core (DA1)
    s_p, s_n, s_o = schmitt_pins
    i_p, i_n, i_o = integ_pins
    r_sch_fb = r_0603("100k", ref=r_sch_fb_ref)
    r_sch_in = r_0603("51k", ref=r_sch_in_ref)
    r_freq_min = r_0603("39k", ref=r_freq_min_ref)
    r_freq_pot = pot_9mm("B1M", f"LFO{lfo_num} FREQ", ref=r_freq_pot_ref, gnd=gnd)
    c_int = c_1206_x7r("1uF", ref=c_int_ref)

    da1[s_p] += sch_pos
    da1[s_n] += gnd
    da1[s_o] += sq_out
    r_sch_fb[1, 2] += sch_pos, sq_out
    r_sch_in[1, 2] += sch_pos, tri_out

    r_freq_min[1, 2] += sq_out, freq_node
    r_freq_pot[1] += freq_node  # CCW + W -> CW = faster (reduces R as CW)
    r_freq_pot[2] += freq_node
    r_freq_pot[3] += int_in

    da1[i_p] += gnd
    da1[i_n] += int_in
    da1[i_o] += tri_out
    c_int[1, 2] += int_in, tri_out

    tp = test_point(f"LFO{lfo_num}_TRI", ref=tp_ref)
    tp[1] += tri_out

    # Unipolar DC restorer + DEPTH attenuator + DA2C/D unity buffer (replaces VT11/VT25)
    c_dc = c_1206_x7r("1uF", ref=c_dc_ref)
    vd_clamp = d_1n4148w(ref=vd_clamp_ref)
    vt_buf = q_mmbt3904(ref=vt_buf_ref)
    r_depth = pot_9mm("B100k", f"LFO{lfo_num} DEPTH", ref=r_depth_pot_ref, gnd=gnd)

    c_dc[1, 2] += tri_out, clamp_node
    vd_clamp["A"] += gnd
    vd_clamp["K"] += clamp_node
    vt_buf["B"] += clamp_node
    vt_buf["C"] += vp
    vt_buf["E"] += vt_buf_e
    r_depth[3] += vt_buf_e  # CW
    r_depth[1] += gnd  # CCW
    r_depth[2] += depth_w  # W

    b_p, b_n, b_o = out_buf_pins
    da2[b_p] += depth_w
    da2[b_n] += buf_out
    da2[b_o] += buf_out

    r_led = r_0603("4.7k", ref=r_led_ref)
    vd_led = led_3mm(f"LFO {lfo_num}", ref=vd_led_ref)
    r_out = r_0603("1k", ref=r_out_ref)
    xs_out = jack_mono_switched(f"LFO {lfo_num}", ref=xs_out_ref)

    r_led[1, 2] += buf_out, led_a
    vd_led["A"] += led_a
    vd_led["K"] += gnd
    r_out[1, 2] += buf_out, lfo_out
    xs_out["T"] += lfo_out
    xs_out["S"] += gnd
    xs_out["TN"] += builtins.NC


@subcircuit
def drum_sequencer(vp: Net, vm: Net, gnd: Net) -> None:
    """Complete 34 HP Drum Sequencer Main Board circuit (EDUDRSQ3 + Option 3)."""
    sixteenth = Net("SIXTEENTH")
    eighth = Net("EIGHTH")
    quarter = Net("QUARTER")
    half = Net("HALF")
    div_reset = Net("DIV_RESET")

    clear_mode_raw = Net("CLEAR_MODE_RAW")
    clear_mode = Net("CLEAR_MODE")
    t_trig_raw = [Net(f"T{i}_TRIG_RAW") for i in range(1, 5)]
    t_led_a = [Net(f"T{i}_LED_A") for i in range(1, 5)]

    # 1x12 direct-soldered header to bare THT Cherry MX Riser
    j_mx = pin_header_1x12("MX_RISER", ref="J_MX")
    j_mx[1] += vp
    j_mx[2] += clear_mode_raw
    j_mx[3] += t_trig_raw[0]
    j_mx[4] += t_led_a[0]
    j_mx[5] += t_trig_raw[1]
    j_mx[6] += t_led_a[1]
    j_mx[7] += t_trig_raw[2]
    j_mx[8] += t_led_a[2]
    j_mx[9] += t_trig_raw[3]
    j_mx[10] += t_led_a[3]
    j_mx[11] += gnd
    j_mx[12] += gnd

    # CLEAR_MODE debounce surge resistor (100R) + 100nF C31 + dedicated 100k pulldown + TP_CLEAR
    r_deb_clr = r_0603("100R", ref="R106")
    c31 = c_0603_x7r("100nF", ref="C31")
    r_clr_pd = r_0603("100k", ref="R116")
    r_deb_clr[1, 2] += clear_mode_raw, clear_mode
    c31[1, 2] += clear_mode, gnd
    r_clr_pd[1, 2] += clear_mode, gnd
    tp_clear = test_point("CLEAR", ref="TP_CLEAR")
    tp_clear[1] += clear_mode

    # Shared op-amps DA1 (LFO 1 & 2), DA2 (Clock + LFO1/2 buffers), DA3 (Track 1-4 Gate buffers)
    da1 = u_tl074h(ref="DA1")
    da2 = u_tl074h(ref="DA2")
    da3 = u_tl074h(ref="DA3")
    for ic, cp_ref, cm_ref in (
        (da1, "C14", "C15"),
        (da2, "C16", "C17"),
        (da3, "C20", "C21"),
    ):
        ic[4] += vp
        ic[11] += vm
        cp = c_0603_x7r("100nF", ref=cp_ref)
        cm = c_0603_x7r("100nF", ref=cm_ref)
        cp[1, 2] += vp, gnd
        cm[1, 2] += vm, gnd

    reset_in_stage(vp, gnd, div_reset, tag="reset_in")
    clock_and_divider(
        vp,
        vm,
        gnd,
        da2,
        div_reset,
        sixteenth,
        eighth,
        quarter,
        half,
        tag="clock_divider",
    )

    for idx, cfg in enumerate(TRACK_CONFIGS):
        sequencer_track(
            cfg,
            vp,
            gnd,
            sixteenth,
            eighth,
            clear_mode,
            t_trig_raw[idx],
            t_led_a[idx],
            da3,
            tag=f"track_{cfg.track_num}",
        )

    syncable_lfo(
        1,
        vp,
        gnd,
        quarter,
        half,
        da1,
        da2,
        schmitt_pins=(10, 9, 8),
        integ_pins=(12, 13, 14),
        out_buf_pins=(10, 9, 8),
        sw_sync_ref="SW14",
        c_sync_ref="C7",
        r_sync_pd_ref="R100",
        r_sync_b_ref="R25",
        vd_vebo_ref="VD23",
        vt_rst_ref="VT7",
        r_rst_lim_ref="R27",
        r_sch_fb_ref="R7",
        r_sch_in_ref="R14",
        r_freq_min_ref="R13",
        r_freq_pot_ref="R1",
        c_int_ref="C6",
        tp_ref="TP2",
        c_dc_ref="C11",
        vd_clamp_ref="VD10",
        vt_buf_ref="VT10",
        r_depth_pot_ref="R4",
        r_led_ref="R34",
        vd_led_ref="VD1",
        r_out_ref="R35",
        xs_out_ref="XS7",
        tag="lfo_1",
    )

    syncable_lfo(
        2,
        vp,
        gnd,
        quarter,
        half,
        da1,
        da2,
        schmitt_pins=(5, 6, 7),
        integ_pins=(3, 2, 1),
        out_buf_pins=(12, 13, 14),
        sw_sync_ref="SW15",
        c_sync_ref="C25",
        r_sync_pd_ref="R101",
        r_sync_b_ref="R64",
        vd_vebo_ref="VD24",
        vt_rst_ref="VT17",
        r_rst_lim_ref="R69",
        r_sch_fb_ref="R57",
        r_sch_in_ref="R63",
        r_freq_min_ref="R62",
        r_freq_pot_ref="R2",
        c_int_ref="C24",
        tp_ref="TP3",
        c_dc_ref="C26",
        vd_clamp_ref="VD16",
        vt_buf_ref="VT24",
        r_depth_pot_ref="R5",
        r_led_ref="R76",
        vd_led_ref="VD2",
        r_out_ref="R77",
        xs_out_ref="XS8",
        tag="lfo_2",
    )


@subcircuit
def cherry_mx_riser() -> tuple[Net, Net]:
    """Bare 2-layer THT Cherry MX Riser Daughterboard (SW9 MODE + SW10-SW13 TRIG w/ LEDs)."""
    vp = Net("+12V")
    gnd = Net("GND")
    clear_mode = Net("CLEAR_MODE")
    t_trig = [Net(f"T{i}_TRIG") for i in range(1, 5)]
    t_led_a = [Net(f"T{i}_LED_A") for i in range(1, 5)]

    j_mx = pin_header_1x12("MX_RISER", ref="J_MX")
    j_mx[1] += vp
    j_mx[2] += clear_mode
    j_mx[3] += t_trig[0]
    j_mx[4] += t_led_a[0]
    j_mx[5] += t_trig[1]
    j_mx[6] += t_led_a[1]
    j_mx[7] += t_trig[2]
    j_mx[8] += t_led_a[2]
    j_mx[9] += t_trig[3]
    j_mx[10] += t_led_a[3]
    j_mx[11] += gnd
    j_mx[12] += gnd

    sw9 = sw_cherry_mx("MODE", ref="SW9", with_led=False)
    sw9[1] += vp
    sw9[2] += clear_mode

    for idx, sw_ref in enumerate(("SW10", "SW11", "SW12", "SW13")):
        sw = sw_cherry_mx(f"T{idx + 1} TRIG", ref=sw_ref, with_led=True)
        sw[1] += vp
        sw[2] += t_trig[idx]
        sw[3] += gnd  # K (LED cathode)
        sw[4] += t_led_a[idx]  # A (LED anode)

    vp.drive = POWER
    gnd.drive = POWER
    return vp, gnd

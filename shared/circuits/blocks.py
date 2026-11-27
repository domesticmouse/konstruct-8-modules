"""Reusable hierarchical @subcircuit blocks shared across Konstruct-8 Voices."""

from skidl import POWER, Net, subcircuit

from .parts import (
    c_0805_c0g,
    c_0805_x7r,
    c_elec_47u_35v,
    d_1n4148w,
    d_bat54s,
    d_schottky_b5819w,
    jack_mono_switched,
    led_3mm,
    power_header_2x5,
    q_bc848b,
    q_bc858b,
    r_0603,
    r_1206,
    sw_tact_12mm,
    test_point,
)


@subcircuit
def power_input(
    vp_out: Net,
    vm_out: Net,
    gnd: Net,
    *,
    refs: dict[str, str] | None = None,
) -> None:
    """Shared +-12V Eurorack power entry with Schottky reverse protection and rail test points."""
    r = {
        "j_pwr": "J_PWR",
        "vd1": "VD1",
        "vd2": "VD2",
        "r14": "R14",
        "r15": "R15",
        "c1": "C1",
        "c2": "C2",
        "c3": "C3",
        "c4": "C4",
        "tp_p12": "TP_P12",
        "tp_n12": "TP_N12",
        "tp_gnd": "TP_GND",
    }
    if refs:
        r.update(refs)

    pwr_in_pos = Net("PWR_IN_POS")
    pwr_prot_pos = Net("PWR_PROT_POS")
    pwr_in_neg = Net("PWR_IN_NEG")
    pwr_prot_neg = Net("PWR_PROT_NEG")

    j_pwr = power_header_2x5(ref=r["j_pwr"])
    pwr_in_neg += j_pwr[1, 2]
    gnd += j_pwr[3, 4, 5, 6, 7, 8]
    pwr_in_pos += j_pwr[9, 10]

    vd1 = d_schottky_b5819w(ref=r["vd1"])
    r14 = r_1206("10R", ref=r["r14"])
    pwr_in_pos += vd1["A"]
    pwr_prot_pos += vd1["K"], r14[1]
    vp_out += r14[2]

    vd2 = d_schottky_b5819w(ref=r["vd2"])
    r15 = r_1206("10R", ref=r["r15"])
    pwr_in_neg += vd2["K"]
    pwr_prot_neg += vd2["A"], r15[1]
    vm_out += r15[2]

    c1 = c_elec_47u_35v(ref=r["c1"])
    c1[1] += vp_out
    c1[2] += gnd

    c2 = c_elec_47u_35v(ref=r["c2"])
    c2[1] += gnd
    c2[2] += vm_out

    c3 = c_0805_x7r("100nF", ref=r["c3"])
    c3[1, 2] += vp_out, gnd

    c4 = c_0805_x7r("100nF", ref=r["c4"])
    c4[1, 2] += vm_out, gnd

    tp_p12 = test_point("+12V", ref=r["tp_p12"])
    tp_n12 = test_point("-12V", ref=r["tp_n12"])
    tp_gnd = test_point("GND", ref=r["tp_gnd"])
    tp_p12[1] += vp_out
    tp_n12[1] += vm_out
    tp_gnd[1] += gnd

    vp_out.drive = POWER
    vm_out.drive = POWER
    gnd.drive = POWER
    vm_out.stub = True


@subcircuit
def trigger_accent(
    vp: Net,
    gnd: Net,
    trig_diff: Net,
    trig_thresh: Net,
    trig_comp_out: Net,
    trig_pulse_out: Net,
    *,
    include_manual_button: bool = True,
    refs: dict[str, str] | None = None,
) -> None:
    """Trigger differentiator, comparator, optional manual TRIG OR button, and ACC shunt."""
    r = {
        "xs1": "XS1",
        "r8": "R8",
        "c5": "C5",
        "r10": "R10",
        "vd9": "VD9",
        "sw2": "SW2",
        "r32": "R32",
        "r33": "R33",
        "c5b": "C5B",
        "vd10": "VD10",
        "vd11": "VD11",
        "r9": "R9",
        "r11": "R11",
        "tp1": "TP1",
        "xs2": "XS2",
        "r34": "R34",
        "r12": "R12",
        "vd3": "VD3",
        "vt1": "VT1",
        "r16": "R16",
        "r13": "R13",
        "r17": "R17",
        "vt2": "VT2",
        "tp5": "TP5",
    }
    if refs:
        r.update(refs)

    trig_in = Net("TRIG_IN")
    acc_norm = Net("ACC_NORM")
    acc_in = Net("ACC_IN")
    acc_base = Net("ACC_BASE")
    acc_emit = Net("ACC_EMIT")
    trig_level = Net("TRIG_LEVEL")

    xs1 = jack_mono_switched("TRIG", ref=r["xs1"])
    xs1["S"] += gnd
    xs1["TN"] += gnd
    xs1["T"] += trig_in

    r8 = r_0603("100k", ref=r["r8"])
    c5 = c_0805_c0g("10nF", ref=r["c5"])
    r10 = r_0603("39k", ref=r["r10"])
    vd9 = d_1n4148w(ref=r["vd9"])

    r8[1, 2] += trig_in, gnd
    c5[1, 2] += trig_in, trig_diff
    r10[1, 2] += trig_diff, gnd
    vd9["A"] += gnd
    vd9["K"] += trig_diff

    if include_manual_button:
        sw2_out = Net("SW2_OUT")
        sw2_lim = Net("SW2_LIM")
        sw2_diff = Net("SW2_DIFF")

        sw2 = sw_tact_12mm("TRIG", ref=r["sw2"])
        r32 = r_0603("1k", ref=r["r32"])
        r33 = r_0603("100k", ref=r["r33"])
        c5b = c_0805_c0g("10nF", ref=r["c5b"])
        vd10 = d_1n4148w(ref=r["vd10"])
        vd11 = d_1n4148w(ref=r["vd11"])

        sw2[1, 2] += vp, sw2_out
        r32[1, 2] += sw2_out, sw2_lim
        r33[1, 2] += sw2_lim, gnd
        c5b[1, 2] += sw2_lim, sw2_diff
        vd10["A"] += gnd
        vd10["K"] += sw2_diff
        vd11["A"] += sw2_diff
        vd11["K"] += trig_diff

    r11 = r_0603("100k", ref=r["r11"])
    r9 = r_0603("33k", ref=r["r9"])
    r11[1, 2] += vp, trig_thresh
    r9[1, 2] += trig_thresh, gnd

    tp1 = test_point("TRIG_COMP_OUT", ref=r["tp1"])
    tp1[1] += trig_comp_out

    xs2 = jack_mono_switched("ACC", ref=r["xs2"])
    r34 = r_0603("100k", ref=r["r34"])
    r12 = r_0603("1k", ref=r["r12"])
    vd3 = d_bat54s(ref=r["vd3"])
    vt1 = q_bc858b(ref=r["vt1"])
    r16 = r_0603("22k", ref=r["r16"])

    xs2["S"] += gnd
    xs2["TN"] += acc_norm
    r34[1, 2] += acc_norm, vp
    xs2["T"] += acc_in
    r12[1, 2] += acc_in, acc_base
    vd3["A"] += gnd
    vd3["K"] += vp
    vd3["COM"] += acc_base
    vt1["B"] += acc_base
    vt1["C"] += gnd
    vt1["E"] += acc_emit
    r16[1, 2] += acc_emit, trig_level

    r13 = r_0603("100k", ref=r["r13"])
    r17 = r_0603("120k", ref=r["r17"])
    vt2 = q_bc848b(ref=r["vt2"])

    r13[1, 2] += trig_comp_out, trig_level
    r17[1, 2] += trig_level, gnd
    vt2["B"] += trig_level
    vt2["C"] += vp
    vt2["E"] += trig_pulse_out

    tp5 = test_point("TRIG_PULSE", ref=r["tp5"])
    tp5[1] += trig_pulse_out


@subcircuit
def led_indicator(
    trig_pulse: Net,
    vp: Net,
    gnd: Net,
    *,
    refs: dict[str, str] | None = None,
) -> None:
    """Zero-load ~30 ms buffered Trigger/Accent LED indicator (brighter on accented hits)."""
    r = {
        "r35": "R35",
        "vd12": "VD12",
        "c14": "C14",
        "r36": "R36",
        "vt6": "VT6",
        "r37": "R37",
        "r38": "R38",
        "d_trig": "D_TRIG",
    }
    if refs:
        r.update(refs)

    led_chg = Net("LED_CHG")
    led_env = Net("LED_ENV")
    led_cath = Net("LED_CATH")
    led_emit = Net("LED_EMIT")
    led_anode = Net("LED_ANODE")

    r35 = r_0603("100R", ref=r["r35"])
    vd12 = d_1n4148w(ref=r["vd12"])
    c14 = c_0805_x7r("1uF", ref=r["c14"])
    r36 = r_0603("33k", ref=r["r36"])
    vt6 = q_bc848b(ref=r["vt6"])
    r37 = r_0603("470R", ref=r["r37"])
    r38 = r_0603("1k", ref=r["r38"])
    d_trig = led_3mm("TRIG", ref=r["d_trig"])

    r35[1, 2] += trig_pulse, led_chg
    vd12["A"] += led_chg
    vd12["K"] += led_env
    c14[1, 2] += led_env, gnd
    r36[1, 2] += led_env, gnd
    vt6["B"] += led_env
    vt6["E"] += led_emit
    r37[1, 2] += led_emit, gnd
    vt6["C"] += led_cath
    d_trig["K"] += led_cath
    d_trig["A"] += led_anode
    r38[1, 2] += led_anode, vp

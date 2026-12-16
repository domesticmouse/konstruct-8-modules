"""Reusable hierarchical @subcircuit blocks shared across Konstruct-8 Voices."""

from skidl import POWER, Net, subcircuit

from .parts import (
    c_0603_x7r,
    c_0805_c0g,
    c_0805_x7r,
    c_elec_47u_35v,
    d_1n4148w,
    d_bat54s,
    d_schottky_b5819w,
    d_schottky_bat54ws,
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


def resolve_ref(
    key: str,
    default_ref: str,
    *,
    ref_prefix: str = "",
    refs: dict[str, str] | None = None,
) -> str:
    """Resolve a component reference from explicit `refs` override or prefixed default."""
    if refs is not None and key in refs:
        return refs[key]
    return f"{ref_prefix}{default_ref}"


def resolve_tp_ref(
    slot: str,
    default_ref: str,
    *,
    ref_prefix: str = "",
    test_points: dict[str, str | None] | None = None,
) -> str | None:
    """Resolve an optional test-point reference (`None` disables the test point)."""
    if test_points is None:
        return f"{ref_prefix}{default_ref}"
    return test_points.get(slot)


def scoped_net(name: str, net_prefix: str = "") -> Net:
    """Create a Net optionally prefixed for collision-free multi-voice composition."""
    return Net(f"{net_prefix}{name}")


@subcircuit
def power_input(
    vp_out: Net,
    vm_out: Net,
    gnd: Net,
    *,
    ref_prefix: str = "",
    net_prefix: str | None = None,
    refs: dict[str, str] | None = None,
    test_points: dict[str, str | None] | None = None,
) -> None:
    """Shared +-12V Eurorack power entry with Schottky reverse protection and rail test points."""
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
    r14 = r_1206("10R", ref=r("r14", "R14"))
    pwr_in_pos += vd1["A"]
    pwr_prot_pos += vd1["K"], r14[1]
    vp_out += r14[2]

    vd2 = d_schottky_b5819w(ref=r("vd2", "VD2"))
    r15 = r_1206("10R", ref=r("r15", "R15"))
    pwr_in_neg += vd2["K"]
    pwr_prot_neg += vd2["A"], r15[1]
    vm_out += r15[2]

    c1 = c_elec_47u_35v(ref=r("c1", "C1"))
    c1[1] += vp_out
    c1[2] += gnd

    c2 = c_elec_47u_35v(ref=r("c2", "C2"))
    c2[1] += gnd
    c2[2] += vm_out

    c3 = c_0603_x7r("100nF", ref=r("c3", "C3"))
    c3[1, 2] += vp_out, gnd

    c4 = c_0603_x7r("100nF", ref=r("c4", "C4"))
    c4[1, 2] += vm_out, gnd

    tp_p12_ref = resolve_tp_ref("p12", "TP_P12", ref_prefix=ref_prefix, test_points=test_points)
    if tp_p12_ref is not None:
        tp_p12 = test_point("+12V", ref=tp_p12_ref)
        tp_p12[1] += vp_out

    tp_n12_ref = resolve_tp_ref("n12", "TP_N12", ref_prefix=ref_prefix, test_points=test_points)
    if tp_n12_ref is not None:
        tp_n12 = test_point("-12V", ref=tp_n12_ref)
        tp_n12[1] += vm_out

    tp_gnd_ref = resolve_tp_ref("gnd", "TP_GND", ref_prefix=ref_prefix, test_points=test_points)
    if tp_gnd_ref is not None:
        tp_gnd = test_point("GND", ref=tp_gnd_ref)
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
    acc_norm_in: Net | None = None,
    acc_tip_out: Net | None = None,
    include_manual_button: bool = True,
    protect_bjt_vebo: bool = True,
    ref_prefix: str = "",
    net_prefix: str | None = None,
    refs: dict[str, str] | None = None,
    test_points: dict[str, str | None] | None = None,
) -> None:
    """Trigger differentiator, comparator, optional manual TRIG OR button, and ACC shunt."""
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

    r8 = r_0603("100k", ref=r("r8", "R8"))
    c5 = c_0805_c0g("10nF", ref=r("c5", "C5"))
    r10 = r_0603("39k", ref=r("r10", "R10"))
    vd9 = d_1n4148w(ref=r("vd9", "VD9"))

    r8[1, 2] += trig_in, gnd
    c5[1, 2] += trig_in, trig_diff
    r10[1, 2] += trig_diff, gnd
    vd9["A"] += gnd
    vd9["K"] += trig_diff

    if include_manual_button:
        sw_ref = r("sw2", "SW2")
        sw_base = sw_ref.removeprefix(ref_prefix) if ref_prefix else sw_ref
        sw_out = scoped_net(f"{sw_base}_OUT", np)
        sw_lim = scoped_net(f"{sw_base}_LIM", np)
        sw_diff = scoped_net(f"{sw_base}_DIFF", np)

        sw2 = sw_tact_12mm("TRIG", ref=sw_ref)
        r32 = r_0603("1k", ref=r("r32", "R32"))
        r33 = r_0603("100k", ref=r("r33", "R33"))
        c5b = c_0805_c0g("10nF", ref=r("c5b", "C5B"))
        vd10 = d_1n4148w(ref=r("vd10", "VD10"))
        vd11 = d_1n4148w(ref=r("vd11", "VD11"))

        sw2[1, 2] += vp, sw_out
        r32[1, 2] += sw_out, sw_lim
        r33[1, 2] += sw_lim, gnd
        c5b[1, 2] += sw_lim, sw_diff
        vd10["A"] += gnd
        vd10["K"] += sw_diff
        vd11["A"] += sw_diff
        vd11["K"] += trig_diff

    r11 = r_0603("100k", ref=r("r11", "R11"))
    r9 = r_0603("33k", ref=r("r9", "R9"))
    r11[1, 2] += vp, trig_thresh
    r9[1, 2] += trig_thresh, gnd

    tp1_ref = resolve_tp_ref("trig_comp", "TP1", ref_prefix=ref_prefix, test_points=test_points)
    if tp1_ref is not None:
        tp1 = test_point("TRIG_COMP_OUT", ref=tp1_ref)
        tp1[1] += trig_comp_out

    xs2 = jack_mono_switched("ACC", ref=r("xs2", "XS2"))
    r12 = r_0603("1k", ref=r("r12", "R12"))
    vd3 = d_bat54s(ref=r("vd3", "VD3"))
    vt1 = q_bc858b(ref=r("vt1", "VT1"))
    r16 = r_0603("22k", ref=r("r16", "R16"))

    xs2["S"] += gnd
    if acc_norm_in is None:
        acc_norm = scoped_net("ACC_NORM", np)
        r34 = r_0603("100k", ref=r("r34", "R34"))
        xs2["TN"] += acc_norm
        r34[1, 2] += acc_norm, vp
    else:
        xs2["TN"] += acc_norm_in

    xs2["T"] += acc_in
    r12[1, 2] += acc_in, acc_base
    vd3["A"] += gnd
    vd3["K"] += vp
    vd3["COM"] += acc_base
    vt1["B"] += acc_base
    vt1["C"] += gnd
    vt1["E"] += acc_emit
    if protect_bjt_vebo:
        acc_emit_r = scoped_net("ACC_EMIT_R", np)
        vd14 = d_schottky_bat54ws(ref=r("vd14", "VD14"))
        vd14["A"] += acc_emit_r
        vd14["K"] += acc_emit
        r16[1, 2] += acc_emit_r, trig_level
    else:
        r16[1, 2] += acc_emit, trig_level

    r13 = r_0603("100k", ref=r("r13", "R13"))
    r17 = r_0603("120k", ref=r("r17", "R17"))
    vt2 = q_bc848b(ref=r("vt2", "VT2"))

    r13[1, 2] += trig_comp_out, trig_level
    r17[1, 2] += trig_level, gnd
    if protect_bjt_vebo:
        vd13 = d_1n4148w(ref=r("vd13", "VD13"))
        vd13["A"] += gnd
        vd13["K"] += trig_level
    vt2["B"] += trig_level
    vt2["C"] += vp
    vt2["E"] += trig_pulse_out

    tp5_ref = resolve_tp_ref("trig_pulse", "TP5", ref_prefix=ref_prefix, test_points=test_points)
    if tp5_ref is not None:
        tp5 = test_point("TRIG_PULSE", ref=tp5_ref)
        tp5[1] += trig_pulse_out


@subcircuit
def led_indicator(
    trig_pulse: Net,
    vp: Net,
    gnd: Net,
    *,
    r_b1_val: str = "4.7k",
    r_b2_val: str | None = None,
    r_buf_e_val: str = "47R",
    r_buf_c_val: str = "470R",
    c_led_val: str = "100nF",
    r_dis_val: str = "1M",
    r_emit_val: str = "1k",
    r_col_val: str = "220R",
    ref_prefix: str = "",
    net_prefix: str | None = None,
    refs: dict[str, str] | None = None,
) -> None:
    """Pre-buffered 2-BJT high-side Trigger/Accent LED stretcher (<2% TRIG_PULSE load)."""
    np = ref_prefix if net_prefix is None else net_prefix

    def r(key: str, default_ref: str) -> str:
        return resolve_ref(key, default_ref, ref_prefix=ref_prefix, refs=refs)

    led_buf_b = scoped_net("LED_BUF_B", np)
    led_buf_e = scoped_net("LED_BUF_E", np)
    led_buf_c = scoped_net("LED_BUF_C", np)
    led_env_hi = scoped_net("LED_ENV_HI", np)
    led_emit = scoped_net("LED_EMIT", np)
    led_col = scoped_net("LED_COL", np)
    led_anode = scoped_net("LED_ANODE", np)

    r35 = r_0603(r_b1_val, ref=r("r35", "R35"))
    vt_buf = q_bc848b(ref=r("vt_buf", "VT7"))
    r_buf_e = r_0603(r_buf_e_val, ref=r("r_buf_e", "R39"))
    r_buf_c = r_0603(r_buf_c_val, ref=r("r_buf_c", "R40"))
    vd12 = d_1n4148w(ref=r("vd12", "VD12"))
    c14 = c_0805_x7r(c_led_val, ref=r("c14", "C14"))
    r36 = r_0603(r_dis_val, ref=r("r36", "R36"))
    vt6 = q_bc858b(ref=r("vt6", "VT6"))
    r37 = r_0603(r_emit_val, ref=r("r37", "R37"))
    r38 = r_0603(r_col_val, ref=r("r38", "R38"))
    d_trig = led_3mm("TRIG", ref=r("d_trig", "D_TRIG"))

    r35[1, 2] += trig_pulse, led_buf_b
    if r_b2_val is not None:
        r_buf_b2 = r_0603(r_b2_val, ref=r("r_buf_b2", "R_LED_BOT"))
        r_buf_b2[1, 2] += led_buf_b, gnd
    vt_buf["B"] += led_buf_b
    vt_buf["E"] += led_buf_e
    vt_buf["C"] += led_buf_c
    r_buf_e[1, 2] += led_buf_e, gnd
    r_buf_c[1, 2] += vp, led_buf_c

    vd12["A"] += led_env_hi
    vd12["K"] += led_buf_c
    c14[1, 2] += vp, led_env_hi
    r36[1, 2] += vp, led_env_hi

    vt6["B"] += led_env_hi
    vt6["E"] += led_emit
    vt6["C"] += led_col
    r37[1, 2] += vp, led_emit
    r38[1, 2] += led_col, led_anode
    d_trig["A"] += led_anode
    d_trig["K"] += gnd

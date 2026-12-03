"""Generate bench verification diagrams for the Konstruct-8 Hi-Hat breadboard build."""

from __future__ import annotations

from pathlib import Path

import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT_DIR = Path(__file__).resolve().parent / "images"
DPI = 200

# Color palette (matches Kick Drum & Snare Drum verification docs)
BG = "#FAFBFD"
CARD_BG = "#FFFFFF"
BORDER = "#CBD5E1"
TEXT = "#0F172A"
MUTED = "#475569"

C_PWR_POS = "#DC2626"  # +12V red
C_PWR_NEG = "#0284C7"  # -12V blue
C_GND = "#334155"  # GND dark slate
C_S1 = "#1D4ED8"  # Stage 1 Tune/Oscs & MFB BPF (blue)
C_S2 = "#7C3AED"  # Stage 2 Trigger, SW1 & Accent (purple)
C_S3 = "#0F766E"  # Stage 3 Decay Envelope & DECAY CV (teal)
C_S4 = "#C2410C"  # Stage 4 Swing VCA & Sallen-Key HPF (amber/orange)
C_S5 = "#BE123C"  # Stage 5 Audit / Warnings (crimson)
C_OMIT = "#94A3B8"  # Omitted for breadboard (slate gray)
C_LABOR = "#15803D"  # Erica Synths Labor utilities (green)


def _setup_fig(
    width: float, height: float, title: str, subtitle: str
) -> tuple[plt.Figure, plt.Axes]:
    """Create a borderless full-canvas figure with consistent header styling."""
    fig = plt.figure(figsize=(width, height), dpi=DPI, facecolor=BG)
    ax = fig.add_axes((0.0, 0.0, 1.0, 1.0), facecolor=BG)
    ax.set_xlim(0.0, width)
    ax.set_ylim(0.0, height)
    ax.axis("off")

    ax.add_patch(patches.Rectangle((0.0, height - 0.85), width, 0.85, facecolor="#0F172A", lw=0))
    ax.text(
        0.35,
        height - 0.34,
        title,
        color="#FFFFFF",
        fontsize=15.0,
        fontweight="bold",
        va="center",
        family="DejaVu Sans",
    )
    ax.text(
        0.35,
        height - 0.64,
        subtitle,
        color="#CBD5E1",
        fontsize=9.6,
        va="center",
        family="DejaVu Sans",
    )
    ax.text(
        width - 0.35,
        height - 0.48,
        "Konstruct-8 Rebuild · Hi-Hat",
        color="#94A3B8",
        fontsize=9.3,
        ha="right",
        va="center",
        family="DejaVu Sans",
    )
    return fig, ax


def _card(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    title: str = "",
    accent: str = BORDER,
    fill: str = CARD_BG,
    lw: float = 1.4,
    dashed: bool = False,
    title_fontsize: float = 9.3,
) -> None:
    """Draw a rounded card with an optional colored header strip."""
    ls = "--" if dashed else "-"
    box = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.0,rounding_size=0.10",
        facecolor=fill,
        edgecolor=accent,
        linewidth=lw,
        linestyle=ls,
    )
    ax.add_patch(box)
    if title:
        hdr_h = 0.34
        ax.add_patch(
            FancyBboxPatch(
                (x, y + h - hdr_h),
                w,
                hdr_h,
                boxstyle="round,pad=0.0,rounding_size=0.08",
                facecolor=accent,
                edgecolor=accent,
                linewidth=0.5,
            )
        )
        ax.add_patch(patches.Rectangle((x, y + h - hdr_h), w, hdr_h * 0.4, facecolor=accent, lw=0))
        ax.text(
            x + 0.14,
            y + h - hdr_h / 2.0,
            title,
            color="#FFFFFF",
            fontsize=title_fontsize,
            fontweight="bold",
            va="center",
            family="DejaVu Sans",
        )


def _arrow(
    ax: plt.Axes,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    color: str = TEXT,
    lw: float = 1.6,
    ls: str = "-",
    rad: float = 0.0,
) -> None:
    """Draw a clean directional arrow between two canvas points."""
    arr = FancyArrowPatch(
        (x1, y1),
        (x2, y2),
        arrowstyle="-|>,head_length=5.5,head_width=3.2",
        color=color,
        linewidth=lw,
        linestyle=ls,
        connectionstyle=f"arc3,rad={rad}",
        shrinkA=2,
        shrinkB=2,
    )
    ax.add_patch(arr)


def _draw_opamp(
    ax: plt.Axes, x: float, y: float, label: str, color: str, *, flip_inputs: bool = False
) -> None:
    """Draw a compact op-amp triangle centered at (x, y)."""
    pts = np.array([[x - 0.30, y + 0.25], [x - 0.30, y - 0.25], [x + 0.30, y]])
    ax.add_patch(patches.Polygon(pts, closed=True, facecolor="#FFFFFF", edgecolor=color, lw=1.4))
    top_sign = "-" if flip_inputs else "+"
    bot_sign = "+" if flip_inputs else "-"
    ax.text(x - 0.24, y + 0.11, top_sign, fontsize=8.0, fontweight="bold", color=color, va="center")
    ax.text(x - 0.24, y - 0.11, bot_sign, fontsize=8.5, fontweight="bold", color=color, va="center")
    ax.text(
        x - 0.04, y, label, fontsize=6.6, fontweight="bold", color=TEXT, va="center", ha="center"
    )


def _draw_tp(ax: plt.Axes, x: float, y: float, label: str, color: str) -> None:
    """Draw a highlighted test-point badge."""
    ax.text(
        x,
        y,
        label,
        color="#FFFFFF",
        fontsize=6.5,
        fontweight="bold",
        ha="center",
        va="center",
        bbox={"boxstyle": "round,pad=0.14", "facecolor": color, "edgecolor": color},
    )


def build_01_roadmap() -> None:
    """Diagram 1: Incremental breadboard roadmap, signal flow, Labor mapping & omitted parts."""
    w, h = 12.8, 7.6
    fig, ax = _setup_fig(
        w,
        h,
        "1. Hi-Hat Verification Roadmap & Breadboard Signal Flow",
        "Build Stages 0->4 incrementally on the Erica Synths Labor, "
        "then run Stage 5A/5B/5C pre-fab audit experiments",
    )

    # Top row: Stage 0..4 cards
    stages = [
        (
            0.35,
            4.55,
            2.18,
            1.90,
            "STAGE 0 · Power",
            C_GND,
            "Labor +-12V & GND rails\n"
            "Insert U1 (TL074) & DD1\n"
            "(CD40106BE, NOT 74HC14!)\n"
            "C17/C18 100nF at U1.4/11\n"
            "DD1.14 = DD1_VDD later!",
        ),
        (
            2.73,
            4.55,
            2.42,
            1.90,
            "STAGE 1 · Oscs & BPF",
            C_S1,
            "FIRST SOUND! (R1, R2, R3)\n"
            "U1B diff -> VD1 -> VT1 ->\n"
            "DD1 (R5-R10, C1-C6, R11=51k)\n"
            "U1A MFB BPF (330pF, TONE)\n"
            "Probe TP5 & TP2 -> AMP",
        ),
        (
            5.35,
            4.55,
            2.25,
            1.90,
            "STAGE 2 · Trig & ACC",
            C_S2,
            "U1D Comp + SW1 OR\n"
            "Labor OSC -> XS4 (TRIG)\n"
            "R50 +12V ACC normal\n"
            "VT3 (BC558B) + VT4\n"
            "Probe TP1 & TP4",
        ),
        (
            7.80,
            4.55,
            2.25,
            1.90,
            "STAGE 3 · Decay Env",
            C_S3,
            "VD8 -> C22 (470nF)\n"
            "R40 (470k) || R4 (B250k)\n"
            "VT5 (BC558B) DECAY CV\n"
            "VT6 (BC548B) env buffer\n"
            "Probe TP6 (0V=choke)",
        ),
        (
            10.25,
            4.55,
            2.20,
            1.90,
            "STAGE 4 · VCA & HPF",
            C_S4,
            "C16 (1uF film) + R33 (1M)\n"
            "VT2 VCA + VD6 (K->VT2.C!)\n"
            "U1C Sallen-Key HPF (2x,\n"
            "fc=3.39 kHz, Q=1.0)\n"
            "TP3, TP7 (0V DC) -> AMP",
        ),
    ]
    for sx, sy, sw, sh, title, col, body in stages:
        _card(ax, sx, sy, sw, sh, title=title, accent=col, title_fontsize=8.8)
        ax.text(
            sx + 0.12,
            sy + 0.78,
            body,
            color=TEXT,
            fontsize=7.6,
            va="center",
            linespacing=1.35,
        )

    for x1, x2 in [(2.53, 2.73), (5.15, 5.35), (7.60, 7.80), (10.05, 10.25)]:
        _arrow(ax, x1, 5.50, x2, 5.50, color=TEXT, lw=1.8)

    # Middle row: Signal flow diagram
    _card(
        ax,
        0.35,
        2.35,
        12.10,
        1.92,
        title="Complete Breadboard Signal Flow & Key Test Points (TP1-TP7)",
        accent="#1E293B",
        title_fontsize=9.2,
    )

    flow_nodes = [
        (0.55, 3.22, 1.65, 0.62, "TUNE (R1 B100k)\n& TUNE CV (R2 B10k)", C_S1),
        (2.45, 3.22, 1.75, 0.62, "U1B -> VD1 -> VT1\nDD1_VDD [TP5]", C_S1),
        (4.45, 3.22, 1.80, 0.62, "6x CD40106BE Oscs\n& R12-17, R20 Mix", C_S1),
        (6.50, 3.22, 1.70, 0.62, "U1A MFB BPF\nTONE (R3) [TP2]", C_S1),
        (8.45, 3.22, 1.68, 0.62, "VT2 Swing VCA\nC16, VD6 [TP3]", C_S4),
        (10.38, 3.22, 1.85, 0.62, "U1C HPF (3.39kHz)\n[TP7] -> R47 -> AMP", C_S4),
    ]
    for fx, fy, fw, fh, ftxt, fcol in flow_nodes:
        ax.add_patch(
            FancyBboxPatch(
                (fx, fy),
                fw,
                fh,
                boxstyle="round,pad=0.0,rounding_size=0.07",
                facecolor="#F8FAFC",
                edgecolor=fcol,
                lw=1.3,
            )
        )
        ax.text(
            fx + fw / 2,
            fy + fh / 2,
            ftxt,
            color=TEXT,
            fontsize=7.3,
            fontweight="bold",
            ha="center",
            va="center",
            linespacing=1.24,
        )

    for x1, x2 in [
        (2.20, 2.45),
        (4.20, 4.45),
        (6.25, 6.50),
        (8.20, 8.45),
        (10.13, 10.38),
    ]:
        _arrow(ax, x1, 3.53, x2, 3.53, color=TEXT, lw=1.4)

    # Control path below main audio row
    ctrl_nodes = [
        (0.55, 2.48, 2.35, 0.54, "OSC / SW1 + ACC (R50)\n-> U1D [TP1] & VT3/VT4 [TP4]", C_S2),
        (
            3.15,
            2.48,
            3.05,
            0.54,
            "VD8 -> C22 / R40 / R4 (DECAY)\n& VT5 (DECAY CV) -> VT6 [TP6]",
            C_S3,
        ),
        (
            8.75,
            2.48,
            3.50,
            0.54,
            "STAGE 5A (Deferred): R_LED_CHG -> VD11\n-> C_LED / R_LED_DIS -> VT7 -> D_TRIG",
            C_S5,
        ),
    ]
    for cx, cy, cw, ch, ctxt, ccol in ctrl_nodes:
        ax.add_patch(
            FancyBboxPatch(
                (cx, cy),
                cw,
                ch,
                boxstyle="round,pad=0.0,rounding_size=0.07",
                facecolor="#FFF1F2" if ccol == C_S5 else "#F8FAFC",
                edgecolor=ccol,
                lw=1.3,
                linestyle="--" if ccol == C_S5 else "-",
            )
        )
        ax.text(
            cx + cw / 2,
            cy + ch / 2,
            ctxt,
            color=TEXT,
            fontsize=7.2,
            fontweight="bold",
            ha="center",
            va="center",
            linespacing=1.22,
        )
    _arrow(ax, 2.90, 2.75, 3.15, 2.75, color=C_S2, lw=1.4)
    _arrow(ax, 6.20, 2.86, 8.45, 3.35, color=C_S3, lw=1.5, rad=-0.08)
    _arrow(ax, 2.90, 2.55, 8.75, 2.55, color=C_S5, lw=1.2, ls="--")

    # Bottom row: Omitted vs Labor vs Stage 5 Audit
    _card(
        ax,
        0.35,
        0.35,
        3.85,
        1.75,
        title="OMITTED FOR CORE BREADBOARD",
        accent=C_OMIT,
        fill="#F8FAFC",
        dashed=True,
        title_fontsize=8.7,
    )
    ax.text(
        0.50,
        1.04,
        "• Power Entry: J_PWR, VD2/VD3 (B5819W),\n"
        "  R27/R28 (10R), C14/C15 (100nF).\n"
        "• BAT54S Input Clamps: VD_TCV (TUNE CV),\n"
        "  VD5 (ACC), VD7 (DECAY CV).\n"
        "  (Safe on Labor unipolar 0..+10V CV!)",
        color=MUTED,
        fontsize=7.5,
        va="center",
        linespacing=1.32,
    )

    _card(
        ax,
        4.40,
        0.35,
        3.95,
        1.75,
        title="ERICA SYNTHS LABOR UTILITIES",
        accent=C_LABOR,
        fill="#F0FDF4",
        title_fontsize=8.7,
    )
    ax.text(
        4.55,
        1.04,
        "• +-12V & GND Header -> Breadboard rails\n"
        "• OSC (LFO Sq ~1-2Hz) -> TRIG_IN (XS4.T)\n"
        "• CV (0..+10V) -> TUNE_CV / ACC / DECAY_CV\n"
        "• AMP / OUT -> Audio monitor (Start LOW!)\n"
        "• 16-Slot Bay -> R1-R4 pots & SW1 tact",
        color="#14532D",
        fontsize=7.5,
        va="center",
        linespacing=1.32,
    )

    _card(
        ax,
        8.55,
        0.35,
        3.90,
        1.75,
        title="STAGE 5 PRE-FAB AUDIT A/B TESTS",
        accent=C_S5,
        fill="#FFF1F2",
        title_fontsize=8.7,
    )
    ax.text(
        8.70,
        1.04,
        "• 5A (MEDIUM): C_LED 330nF @ 100R drops C22\n"
        "  peak -17..-25% & +3.3V unacc LED dark.\n"
        "• 5B (HIGH): VT5 V_EBO drone >+7.5V DECAY CV;\n"
        "  validate series blocking diode in DECAY_EMIT.\n"
        "• 5C (CRIT): VT3/VT4 V_EBO (-6.2V / 17.8V rev)\n"
        "  -> validate VD13 & VD14 protection.",
        color="#881337",
        fontsize=7.3,
        va="center",
        linespacing=1.28,
    )

    fig.savefig(OUT_DIR / "01_verification_roadmap_and_signal_flow.png", dpi=DPI)
    plt.close(fig)


def build_02_pinouts() -> None:
    """Diagram 2: U1 (TL074), DD1 (CD40106BE), BJTs, Diodes & LED pinout card."""
    w, h = 12.6, 7.6
    fig, ax = _setup_fig(
        w,
        h,
        "2. Component Pinouts Reference Card (TL074, CD40106BE, BJTs, Diodes)",
        "Double-check U1 & DD1 orientation (notch LEFT), DD1 Pin 14 = DD1_VDD (NOT +12V!), "
        "and BC548B/BC558B vs 2N3904/2N3906 pinout",
    )

    def _draw_dip14_card(
        cx: float,
        cy: float,
        cw: float,
        ch: float,
        title: str,
        accent: str,
        left_pins: list[tuple[int, str, str]],
        right_pins: list[tuple[int, str, str]],
        footer: str,
        *,
        footer_bg: str = "#F1F5F9",
        footer_edge: str = BORDER,
        footer_col: str = MUTED,
    ) -> None:
        _card(ax, cx, cy, cw, ch, title=title, accent=accent, title_fontsize=8.9)
        ic_x = cx + cw * 0.36
        ic_w = cw * 0.28
        ic_y = cy + 1.48
        ic_h = ch - 2.02
        ax.add_patch(
            patches.Rectangle(
                (ic_x, ic_y), ic_w, ic_h, facecolor="#1E293B", edgecolor="#0F172A", lw=1.4
            )
        )
        # Pin 1 notch at TOP-LEFT (standard vertical top view: pin 1 top-left, 14 top-right)
        ax.add_patch(
            patches.Wedge((ic_x + ic_w / 2, ic_y + ic_h), 0.14, 180, 360, facecolor="#475569")
        )
        ax.text(
            ic_x + ic_w / 2,
            ic_y + ic_h / 2,
            "TOP\nVIEW\n(Notch\nUp)",
            color="#CBD5E1",
            fontsize=6.9,
            ha="center",
            va="center",
        )
        ys = np.linspace(ic_y + ic_h - 0.26, ic_y + 0.26, 7)
        for y, (pnum, lbl, col) in zip(ys, left_pins, strict=True):
            ax.add_patch(
                patches.Rectangle((ic_x - 0.12, y - 0.08), 0.12, 0.16, facecolor="#94A3B8", lw=0)
            )
            ax.text(
                ic_x + 0.06,
                y,
                str(pnum),
                color="#FFFFFF",
                fontsize=6.9,
                fontweight="bold",
                va="center",
            )
            ax.text(
                ic_x - 0.17,
                y,
                lbl,
                color=col,
                fontsize=6.9,
                fontweight="bold",
                ha="right",
                va="center",
            )
        for y, (pnum, lbl, col) in zip(ys, right_pins, strict=True):
            ax.add_patch(
                patches.Rectangle((ic_x + ic_w, y - 0.08), 0.12, 0.16, facecolor="#94A3B8", lw=0)
            )
            ax.text(
                ic_x + ic_w - 0.06,
                y,
                str(pnum),
                color="#FFFFFF",
                fontsize=6.9,
                fontweight="bold",
                ha="right",
                va="center",
            )
            ax.text(
                ic_x + ic_w + 0.17,
                y,
                lbl,
                color=col,
                fontsize=6.9,
                fontweight="bold",
                ha="left",
                va="center",
            )
        ax.text(
            cx + cw / 2,
            cy + 0.68,
            footer,
            color=footer_col,
            fontsize=6.9,
            fontweight="bold" if footer_col == C_S5 else "normal",
            ha="center",
            va="center",
            linespacing=1.28,
            bbox={"boxstyle": "round,pad=0.16", "facecolor": footer_bg, "edgecolor": footer_edge},
        )

    u1_left = [
        (1, "BP_OUT (TP2)", C_S1),
        (2, "BP_INV [1IN-]", C_S1),
        (3, "GND [1IN+]", C_GND),
        (4, "+12V + C17", C_PWR_POS),
        (5, "TUNE_+ [2IN+]", C_S1),
        (6, "TUNE_- [2IN-]", C_S1),
        (7, "TUNE_OUT [2OUT]", C_S1),
    ]
    u1_right = [
        (14, "TRIG_COMP (TP1)", C_S2),
        (13, "THRESH [4IN-]", C_S2),
        (12, "TRIG_DIFF [4IN+]", C_S2),
        (11, "-12V + C18", C_PWR_NEG),
        (10, "HP_POS [3IN+]", C_S4),
        (9, "HP_INV [3IN-]", C_S4),
        (8, "HP_OUT (TP7)", C_S4),
    ]
    _draw_dip14_card(
        0.35,
        0.35,
        4.00,
        6.15,
        "U1 (TL074 DIP-14) — BPF, Tune, HPF, Trig",
        C_S1,
        u1_left,
        u1_right,
        "Stage 1 Note: Park U1C (10->GND, 9->8) &\n"
        "U1D (12->GND, 13->14) as unity buffers!\n"
        "2x TL072 Fallback: DA1=U1A/B, DA2=U1C/D.",
    )

    dd1_left = [
        (1, "OSC1_IN (C1,R5)", C_S1),
        (2, "OSC1_OUT (R12)", C_S1),
        (3, "OSC2_IN (C2,R6)", C_S1),
        (4, "OSC2_OUT (R13)", C_S1),
        (5, "OSC3_IN (C3,R7)", C_S1),
        (6, "OSC3_OUT (R14)", C_S1),
        (7, "VSS -> GND", C_GND),
    ]
    dd1_right = [
        (14, "DD1_VDD (VT1.E!)", C_S5),
        (13, "OSC6_IN (C6,R10)", C_S1),
        (12, "OSC6_OUT (R17)", C_S1),
        (11, "OSC5_IN (C5,R9)", C_S1),
        (10, "OSC5_OUT (R16)", C_S1),
        (9, "OSC4_IN (C4,R8)", C_S1),
        (8, "OSC4_OUT (R15)", C_S1),
    ]
    _draw_dip14_card(
        4.48,
        0.35,
        4.00,
        6.15,
        "DD1 (CD40106BE DIP-14) — 6x Oscs",
        C_S3,
        dd1_left,
        dd1_right,
        "CRITICAL: Pin 14 = DD1_VDD (TP5), NOT +12V!\n"
        "Use TI CD40106BE (3-18V). NEVER 74HC14 (6V max)!\n"
        "Watch pins 8-13: ODD=IN (9,11,13), EVEN=OUT!",
        footer_bg="#FFF1F2",
        footer_edge=C_S5,
        footer_col=C_S5,
    )

    # Panel C: BJTs
    _card(
        ax,
        8.62,
        3.35,
        3.63,
        3.15,
        title="BJTs (TO-92) — Flat Face Toward You",
        accent=C_S3,
        title_fontsize=8.8,
    )
    for bx, name, role, col in [
        (8.78, "BC548B (NPN)", "VT1, VT2, VT4,\nVT6, VT7 (5A)", C_S1),
        (10.56, "BC558B (PNP)", "VT3 (ACC),\nVT5 (DECAY CV)", C_S2),
    ]:
        ax.add_patch(
            patches.Rectangle(
                (bx + 0.25, 4.95), 0.88, 0.45, facecolor="#334155", edgecolor="#0F172A", lw=1.4
            )
        )
        ax.text(
            bx + 0.69,
            5.17,
            name.split()[0],
            color="#FFFFFF",
            fontsize=8.3,
            fontweight="bold",
            ha="center",
            va="center",
        )
        ax.text(
            bx + 0.69,
            5.72,
            f"{name}\n{role}",
            color=col,
            fontsize=7.3,
            fontweight="bold",
            ha="center",
            va="center",
            linespacing=1.18,
        )
        for lx, lbl in [(0.38, "1:C"), (0.69, "2:B"), (1.00, "3:E")]:
            ax.plot([bx + lx, bx + lx], [4.95, 4.55], color="#64748B", lw=2.6)
            ax.text(
                bx + lx,
                4.38,
                lbl,
                color=TEXT,
                fontsize=7.6,
                fontweight="bold",
                ha="center",
            )

    ax.text(
        10.43,
        3.82,
        "WARNING: North American 2N3904 / 2N3906\n"
        "are REVERSED (1:E, 2:B, 3:C)!\n"
        "Rotate 180 deg (flat face away) if substituted.",
        color=C_S5,
        fontsize=7.1,
        fontweight="bold",
        ha="center",
        va="center",
        linespacing=1.32,
        bbox={"boxstyle": "round,pad=0.16", "facecolor": "#FFF1F2", "edgecolor": C_S5, "lw": 1.1},
    )

    # Panel D: Diodes, Film/Elec Caps, LED & Switch
    _card(
        ax,
        8.62,
        0.35,
        3.63,
        2.82,
        title="Diodes, C16 Film, LED & SW1",
        accent=C_S4,
        title_fontsize=8.8,
    )
    ax.plot([8.78, 9.10], [2.42, 2.42], color="#64748B", lw=2)
    ax.add_patch(
        patches.Rectangle(
            (9.10, 2.31), 0.58, 0.22, facecolor="#FDBA74", edgecolor="#9A3412", lw=1.2
        )
    )
    ax.add_patch(patches.Rectangle((9.54, 2.31), 0.12, 0.22, facecolor="#0F172A", lw=0))
    ax.plot([9.68, 9.98], [2.42, 2.42], color="#64748B", lw=2)
    ax.text(9.10, 2.61, "A", color=TEXT, fontsize=7.6, ha="center")
    ax.text(9.60, 2.61, "K (Band)", color=TEXT, fontsize=7.6, ha="center")
    ax.text(
        10.08,
        2.42,
        "1N4148 (VD1, VD4, VD6, VD8-11)\nCheck VD6: Band (K) -> VT2.C!",
        color=TEXT,
        fontsize=7.2,
        va="center",
    )

    ax.text(
        8.76,
        1.36,
        "• C16 (1uF): Non-polar film (WIMA MKS2)\n"
        "• C1-C6 (100nF), C7 (100pF), C9/C11 (330pF),\n"
        "  C21 (2.2nF), C22 (470nF), C23/24 (1nF): Non-pol.\n"
        "• 47uF/35V Elec (opt): Long=(+), Stripe=(-)\n"
        "• D_TRIG 3mm LED (5A): Long=A, Flat=K\n"
        "• SW1 (tact): Verify NO legs with DMM",
        color=TEXT,
        fontsize=6.8,
        va="center",
        linespacing=1.36,
        bbox={"boxstyle": "round,pad=0.14", "facecolor": "#FFF7ED", "edgecolor": C_S4, "lw": 0.9},
    )

    fig.savefig(OUT_DIR / "02_component_pinouts_card.png", dpi=DPI)
    plt.close(fig)


def build_03_pots() -> None:
    """Diagram 3: Exact pin-by-pin potentiometer wiring guide for R1-R4."""
    w, h = 12.6, 7.6
    fig, ax = _setup_fig(
        w,
        h,
        "3. Potentiometer Wiring Guide (R1-R4 · All CW = MORE)",
        "Shaft facing you, pins pointing down: Pin 1 = Left (CCW), Pin 2 = Center (Wiper), "
        "Pin 3 = Right (CW)",
    )

    _card(ax, 0.35, 5.55, 11.90, 1.05, accent="#334155", fill="#F8FAFC")
    cx, cy = 1.25, 6.06
    ax.add_patch(
        patches.Circle((cx, cy + 0.14), 0.24, facecolor="#CBD5E1", edgecolor="#0F172A", lw=1.4)
    )
    ax.add_patch(
        patches.Circle((cx, cy + 0.14), 0.10, facecolor="#64748B", edgecolor="#0F172A", lw=1.0)
    )
    for lx, lbl in [(-0.22, "1\nCCW"), (0.0, "2\nW"), (0.22, "3\nCW")]:
        ax.plot([cx + lx, cx + lx], [cy - 0.10, cy - 0.25], color="#0F172A", lw=2.2)
        ax.text(
            cx + lx,
            cy - 0.38,
            lbl,
            color=TEXT,
            fontsize=7.5,
            fontweight="bold",
            ha="center",
            va="center",
        )
    ax.text(
        1.85,
        6.07,
        "PRE-WIRING 30-SECOND MULTIMETER CHECK (Labor pot daughterboards & loose pots):\n"
        "• Turn shaft FULL CCW -> measure R(1-2) ~ 0 Ohm, R(2-3) ~ Full Value.\n"
        "• Turn shaft FULL CW  -> measure R(2-3) ~ 0 Ohm, R(1-2) ~ Full Value. "
        "(Swap 1 & 3 if reversed!)",
        color=TEXT,
        fontsize=8.6,
        va="center",
        linespacing=1.42,
    )

    pots = [
        (
            "R1 · TUNE (B100k)",
            C_S1,
            "Stage 1A",
            "INVERTED VOLTAGE DIVIDER",
            "Pin 1 (CCW): +12V\nPin 2 (W): R19 (100k) -> U1.5\nPin 3 (CW): GND",
            "CCW: ~9.2-10.1V VDD (low pitch)\nCW: ~3.4V VDD (high pitch, R11=51k)",
        ),
        (
            "R2 · TUNE CV (B10k — Erratum Fixed!)",
            C_S4,
            "Stage 1A",
            "VOLTAGE DIVIDER (Use B10k, NOT B100k!)",
            "Pin 1 (CCW): GND\nPin 2 (W): R18 (100k) -> U1.6\nPin 3 (CW): TUNE_CV_IN (XS2.T)",
            "CCW: 0% CV (0V at R18.1)\nCW: 100% CV (+CV subtracts VDD -> higher)",
        ),
        (
            "R3 · TONE (B10k)",
            C_S1,
            "Stage 1B",
            "1+2 TIED (R drops CW)",
            "Pin 1+2: BP_TONE_BOT (R29 4.7k->GND)\nPin 3 (CW): BP_MID (C9 / C11)",
            "CCW: 14.7k shunt (fc ~ 4.39 kHz warm)\nCW: 4.7k shunt (fc ~ 7.77 kHz bright)",
        ),
        (
            "R4 · DECAY (B250k)",
            C_S3,
            "Stage 3",
            "2+3 TIED (R grows CW)",
            "Pin 1 (CCW): ENV_CAP (C22, R40, VT6.B)\nPin 2+3: R41 (10k) -> VT5.E",
            "CCW: 10k || 470k (tau ~ 4.6 ms closed)\nCW: 260k || 470k (tau ~ 79 ms med-open)",
        ),
    ]

    positions = [
        (0.35, 3.00, 5.80, 2.35),
        (6.45, 3.00, 5.80, 2.35),
        (0.35, 0.35, 5.80, 2.35),
        (6.45, 0.35, 5.80, 2.35),
    ]

    for (title, col, stage, mode, pins, behavior), (px, py, pw, ph) in zip(
        pots, positions, strict=True
    ):
        _card(ax, px, py, pw, ph, title=title, accent=col)
        ax.text(
            px + 0.16,
            py + ph - 0.56,
            f"{stage} · {mode}",
            color=col,
            fontsize=8.3,
            fontweight="bold",
        )
        gx = px + pw - 0.60
        gy = py + ph - 0.85
        ax.add_patch(
            patches.Circle((gx, gy + 0.12), 0.16, facecolor="#E2E8F0", edgecolor=col, lw=1.2)
        )
        for lx, ptxt in [(-0.15, "1"), (0.0, "2"), (0.15, "3")]:
            ax.plot([gx + lx, gx + lx], [gy - 0.04, gy - 0.16], color="#0F172A", lw=1.6)
            ax.text(
                gx + lx, gy - 0.27, ptxt, color=TEXT, fontsize=7.2, fontweight="bold", ha="center"
            )
        if "1+2" in mode:
            ax.plot([gx - 0.15, gx], [gy - 0.12, gy - 0.12], color=col, lw=2.3)
        elif "2+3" in mode:
            ax.plot([gx, gx + 0.15], [gy - 0.12, gy - 0.12], color=col, lw=2.3)

        ax.text(
            px + 0.16,
            py + 1.15,
            pins,
            color=TEXT,
            fontsize=8.6,
            va="center",
            linespacing=1.40,
            family="DejaVu Sans",
        )
        ax.text(
            px + 0.16,
            py + 0.36,
            behavior,
            color=MUTED,
            fontsize=8.1,
            va="center",
            linespacing=1.35,
            bbox={"boxstyle": "round,pad=0.20", "facecolor": "#F8FAFC", "edgecolor": BORDER},
        )

    fig.savefig(OUT_DIR / "03_potentiometer_wiring_guide.png", dpi=DPI)
    plt.close(fig)


def build_04_floorplan() -> None:
    """Diagram 4: Erica Synths Labor + 830-point breadboard layout housing DD1 and U1."""
    w, h = 12.6, 7.4
    fig, ax = _setup_fig(
        w,
        h,
        "4. Erica Synths Labor & 830-Point Breadboard Floorplan (DD1 + U1)",
        "Column zone layout for CD40106BE (DD1) + TL074 (U1), split power-rail bridge check, "
        "and Labor patch connections",
    )

    _card(ax, 0.35, 5.15, 11.90, 1.28, title="Erica Synths mki x es.EDU Labor Deck", accent=C_LABOR)
    labor_boxes = [
        (
            0.55,
            5.30,
            2.25,
            0.72,
            "POWER HEADER",
            "+12V -> Top (+)\nGND -> Top/Bot (-)\n-12V -> Bot (+)",
            C_PWR_POS,
        ),
        (
            2.95,
            5.30,
            2.20,
            0.72,
            "OSC (LFO SQUARE)",
            "1-2 Hz Square Out ->\nTRIG_IN (XS4.T)\nin Stage 2+",
            C_S2,
        ),
        (
            5.30,
            5.30,
            2.45,
            0.72,
            "CV / EG OUTPUTS",
            "CV (0..+5V) -> TUNE_CV\n(Stg 1), ACC (Stg 2),\nor DECAY_CV (Stg 3)",
            C_S3,
        ),
        (
            7.90,
            5.30,
            2.10,
            0.72,
            "AMP / AUDIO OUT",
            "TP2 (1k) in Stg 1B\nAUDIO_OUT in Stg 4\n(Start Gain LOW!)",
            C_S4,
        ),
        (
            10.15,
            5.30,
            1.92,
            0.72,
            "16-SLOT BAY",
            "Mount R1, R2, R3,\nR4 pots + SW1\ntactile switch",
            C_LABOR,
        ),
    ]
    for lx, ly, lw_b, lh, ltitle, lbody, lcol in labor_boxes:
        ax.add_patch(
            FancyBboxPatch(
                (lx, ly),
                lw_b,
                lh,
                boxstyle="round,pad=0.0,rounding_size=0.06",
                facecolor="#F8FAFC",
                edgecolor=lcol,
                lw=1.3,
            )
        )
        ax.text(
            lx + lw_b / 2,
            ly + lh - 0.14,
            ltitle,
            color=lcol,
            fontsize=7.3,
            fontweight="bold",
            ha="center",
        )
        ax.text(
            lx + lw_b / 2,
            ly + 0.27,
            lbody,
            color=TEXT,
            fontsize=6.9,
            ha="center",
            va="center",
            linespacing=1.18,
        )

    # Breadboard outer body
    bx, by, bw, bh = 0.35, 0.35, 11.90, 4.55
    ax.add_patch(
        FancyBboxPatch(
            (bx, by),
            bw,
            bh,
            boxstyle="round,pad=0.0,rounding_size=0.10",
            facecolor="#FFFFFF",
            edgecolor="#64748B",
            lw=1.8,
        )
    )

    # Top and bottom power bus rails
    for ry, lbl, col in [
        (by + bh - 0.25, "+12V (Top +)", C_PWR_POS),
        (by + bh - 0.48, "GND (Top -)", C_GND),
        (by + 0.44, "-12V (Bot +)", C_PWR_NEG),
        (by + 0.20, "GND (Bot -)", C_GND),
    ]:
        ax.plot([bx + 0.40, bx + bw - 0.40], [ry, ry], color=col, lw=2.2)
        ax.text(
            bx + 0.50,
            ry + 0.05,
            lbl,
            color=col,
            fontsize=7.0,
            fontweight="bold",
            va="bottom",
        )

    # Split power-rail bridge warning at middle
    mid_x = bx + bw / 2
    for ry in [by + bh - 0.25, by + bh - 0.48, by + 0.44, by + 0.20]:
        ax.plot([mid_x - 0.20, mid_x + 0.20], [ry, ry], color="#F59E0B", lw=4.5, alpha=0.85)
    ax.text(
        mid_x,
        by + bh - 0.36,
        "BRIDGE SPLIT RAILS HERE (Cols 30-32)!",
        color="#B45309",
        fontsize=7.3,
        fontweight="bold",
        ha="center",
        va="center",
        bbox={"boxstyle": "round,pad=0.14", "facecolor": "#FEF3C7", "edgecolor": "#D97706"},
    )

    # Center DIP trench
    trench_y = by + bh / 2 - 0.14
    ax.add_patch(
        patches.Rectangle(
            (bx + 0.40, trench_y), bw - 0.80, 0.28, facecolor="#E2E8F0", lw=0, zorder=1
        )
    )
    ax.text(
        bx + 3.65,
        trench_y + 0.14,
        "TRENCH",
        color=MUTED,
        fontsize=6.6,
        ha="center",
        va="center",
        zorder=2,
    )

    # DD1 and U1 across trench
    for ic_x, ic_w, ic_lbl, ic_sub in [
        (1.45, 1.65, "DD1 (CD40106BE)", "Cols 6-12 | Pin14=DD1_VDD"),
        (4.55, 1.75, "U1 (TL074)", "Cols 25-31 | C17/18 at 4/11"),
    ]:
        ax.add_patch(
            patches.Rectangle(
                (ic_x, trench_y - 0.18),
                ic_w,
                0.64,
                facecolor="#1E293B",
                edgecolor="#0F172A",
                lw=1.4,
                zorder=5,
            )
        )
        ax.add_patch(
            patches.Wedge((ic_x, trench_y + 0.14), 0.10, 270, 90, facecolor="#94A3B8", zorder=6)
        )
        ax.text(
            ic_x + ic_w / 2,
            trench_y + 0.21,
            ic_lbl,
            color="#FFFFFF",
            fontsize=7.2,
            fontweight="bold",
            ha="center",
            va="center",
            zorder=6,
        )
        ax.text(
            ic_x + ic_w / 2,
            trench_y + 0.01,
            ic_sub,
            color="#CBD5E1",
            fontsize=6.1,
            ha="center",
            va="center",
            zorder=6,
        )

    # Column zone overlays
    zones = [
        (
            0.55,
            2.98,
            3.35,
            1.15,
            "COLS 1-20 (Top) · 6x Oscs & Starve",
            C_S1,
            "R5-R10, C1-C6, R12-R17, R20\nVT1, C8, R11 (51k), R23, VD1",
        ),
        (
            0.55,
            1.02,
            3.35,
            1.18,
            "COLS 1-20 (Bot) · U1A BPF & U1B Diff",
            C_S1,
            "R18/R19/R21/R22 -> U1B\nC7, R24, C9/C11, R26, R29 -> U1A",
        ),
        (
            4.10,
            2.98,
            2.75,
            1.15,
            "COLS 22-36 (Top) · Trig & 5A LED",
            C_S2,
            "C10, R25, R30, VD4, R31/32->U1D\nVT3/VT4, R50 | 5A: VT7, D_TRIG",
        ),
        (
            7.05,
            2.98,
            2.50,
            1.15,
            "COLS 38-50 (Top) · Stage 4 HPF",
            C_S4,
            "U1C (8-10): C23/C24, R43-R46\nR47 (1k) -> OUT (TP7)",
        ),
        (
            7.05,
            1.02,
            2.50,
            1.18,
            "COLS 38-50 (Bot) · Stage 4 VCA",
            C_S4,
            "C16 (1uF film), R33 (1M)\nVT2, R36 (100R), C21, VD6 (TP3)",
        ),
        (
            9.75,
            2.98,
            2.30,
            1.15,
            "COLS 52-63 (Top) · Env & Buf",
            C_S3,
            "VD8 -> C22 (470nF), R40 (470k)\nVT6 (BC548B) -> TP6 -> R42 (33k)",
        ),
        (
            9.75,
            1.02,
            2.30,
            1.18,
            "COLS 52-63 (Bot) · DECAY CV",
            C_S3,
            "R4 (B250k) -> R41 (10k) -> VT5.E\nR39 (1k) -> VT5.B (5B diode here)",
        ),
    ]
    for zx, zy, zw, zh, ztitle, zcol, zbody in zones:
        ax.add_patch(
            FancyBboxPatch(
                (zx, zy),
                zw,
                zh,
                boxstyle="round,pad=0.0,rounding_size=0.08",
                facecolor="#F8FAFC",
                edgecolor=zcol,
                lw=1.3,
                alpha=0.95,
                zorder=2,
            )
        )
        ax.text(
            zx + 0.10,
            zy + zh - 0.14,
            ztitle,
            color=zcol,
            fontsize=7.1,
            fontweight="bold",
            va="top",
            zorder=3,
        )
        ax.text(
            zx + 0.10,
            zy + (zh - 0.24) / 2,
            zbody,
            color=TEXT,
            fontsize=6.8,
            va="center",
            linespacing=1.28,
            zorder=3,
        )

    fig.savefig(OUT_DIR / "04_labor_breadboard_floorplan.png", dpi=DPI)
    plt.close(fig)


def build_05_schematics() -> None:
    """Diagram 5: Compact one-page stage-by-stage breadboard cheat sheet."""
    w, h = 13.0, 8.2
    fig, ax = _setup_fig(
        w,
        h,
        "5. Stage-by-Stage Breadboard Schematic Cheat Sheet (Stages 1-5)",
        "Exact IC pin numbers, pot wirings, diode polarities & TP1-TP7 "
        "across U1 (TL074) and DD1 (CD40106BE)",
    )

    _card(
        ax,
        0.35,
        3.85,
        6.10,
        3.35,
        title="STAGE 1: Tune Diff (U1B), 6x CD40106BE Oscs (DD1) & MFB BPF (U1A)",
        accent=C_S1,
        title_fontsize=8.6,
    )
    _card(
        ax,
        6.60,
        3.85,
        6.05,
        3.35,
        title="STAGE 2 & 5A/5C: Trigger (U1D), SW1 OR, Accent (VT3/VT4) & LED (VT7)",
        accent=C_S2,
        title_fontsize=8.6,
    )
    _card(
        ax,
        0.35,
        0.35,
        6.10,
        3.30,
        title="STAGE 3 & 5B: Decay Envelope (VD8/C22/R4/VT5/VT6) & DECAY CV",
        accent=C_S3,
        title_fontsize=8.6,
    )
    _card(
        ax,
        6.60,
        0.35,
        6.05,
        3.30,
        title="STAGE 4: Swing VCA (C16/VT2/VD6) & Sallen-Key HPF (U1C) -> OUT",
        accent=C_S4,
        title_fontsize=8.6,
    )

    # --- STAGE 1 (Top-Left) ---
    _draw_opamp(ax, 2.82, 6.08, "U1B", C_S1, flip_inputs=True)
    ax.text(2.47, 6.20, "6", fontsize=6.8, color=C_S1, fontweight="bold", ha="right")
    ax.text(2.47, 5.96, "5", fontsize=6.8, color=C_S1, fontweight="bold", ha="right")
    ax.text(3.16, 6.08, "7", fontsize=6.8, color=C_S1, fontweight="bold", ha="left")
    ax.text(
        0.50,
        6.26,
        "TUNE_CV -> R2(B10k: 1=GND,3=IN)\n-> R18 100k -> U1.6 (R22 100k fb)",
        color=TEXT,
        fontsize=6.4,
        va="center",
    )
    ax.text(
        0.50,
        5.82,
        "R1(B100k: 1=+12V,3=GND) ->\nR19 100k -> U1.5 (R21 100k->GND)",
        color=TEXT,
        fontsize=6.4,
        va="center",
    )
    ax.plot([3.12, 3.50], [6.08, 6.08], color=C_S1, lw=1.3)
    ax.text(
        3.56,
        6.10,
        "VD1(A->K) -> VDD_CTRL\n(R23 100k->+12V, R11 51k->GND)\n-> VT1 (C=+12V, E=DD1_VDD + C8)",
        color=TEXT,
        fontsize=6.4,
        va="center",
        linespacing=1.25,
    )
    _draw_tp(ax, 6.08, 6.10, "TP5", C_S1)

    ax.text(
        0.52,
        5.12,
        "DD1 (CD40106BE, Pin14=DD1_VDD, Pin7=GND): C1-C6 (100nF)->GND\n"
        "• 1->2 (R5 47k, 261Hz)  • 3->4 (R6 51k, 240Hz)  • 5->6 (R7 56k, 219Hz)\n"
        "• 9->8 (R8 68k, 180Hz)  • 11->10 (R9 82k, 150Hz) • 13->12 (R10 100k, 123Hz)\n"
        "Each OUT -> R12-R17 (100k) -> OSC_MIX (R20 680R->GND)",
        color=TEXT,
        fontsize=6.5,
        va="center",
        linespacing=1.25,
        bbox={"boxstyle": "round,pad=0.12", "facecolor": "#EFF6FF", "edgecolor": C_S1},
    )

    _draw_opamp(ax, 2.55, 4.22, "U1A", C_S1, flip_inputs=True)
    ax.text(2.18, 4.34, "2", fontsize=6.8, color=C_S1, fontweight="bold", ha="right")
    ax.text(2.18, 4.10, "3", fontsize=6.8, color=C_S1, fontweight="bold", ha="right")
    ax.text(2.89, 4.22, "1", fontsize=6.8, color=C_S1, fontweight="bold", ha="left")
    ax.text(
        0.50,
        4.25,
        "OSC_MIX -> C7 100pF ->\nR24 100k -> U1.2 (U1.3=GND)",
        color=TEXT,
        fontsize=6.5,
        va="center",
    )
    ax.plot([2.85, 3.35], [4.22, 4.22], color=C_S1, lw=1.3)
    ax.text(
        3.40,
        4.22,
        "Fb: R26 820k || C9(330pF)-C11(330pF)\n"
        "Mid -> R3(B10k: 3, 1+2)->R29 4.7k->GND\n"
        "Stg 1B: TP2 -> 1k -> Labor AMP",
        color=TEXT,
        fontsize=6.4,
        va="center",
        linespacing=1.22,
    )
    _draw_tp(ax, 6.08, 4.42, "TP2", C_S1)

    # --- STAGE 2 & 5A/5C (Top-Right) ---
    _draw_opamp(ax, 9.52, 6.22, "U1D", C_S2, flip_inputs=False)
    ax.text(9.16, 6.34, "12", fontsize=6.8, color=C_S2, fontweight="bold", ha="right")
    ax.text(9.16, 6.10, "13", fontsize=6.8, color=C_S2, fontweight="bold", ha="right")
    ax.text(9.86, 6.22, "14", fontsize=6.8, color=C_S2, fontweight="bold", ha="left")
    ax.text(
        6.78,
        6.34,
        "TRIG_IN -> R25 100k, C10 10nF ->\nR30 39k + VD4(A=GND) -> U1.12",
        color=TEXT,
        fontsize=6.6,
        va="center",
    )
    ax.text(
        6.78,
        5.84,
        "SW1(+12V)->R48 1k->R49 100k/C10B 10nF\n"
        "->VD9(A=GND)->VD10(K=U1.12)\n"
        "U1.13: R32 100k(+12V)/R31 33k(GND)=2.98V",
        color=TEXT,
        fontsize=6.4,
        va="center",
        linespacing=1.20,
    )
    _draw_tp(ax, 9.95, 6.42, "TP1", C_S2)
    ax.text(
        10.22,
        6.20,
        "R35 100k -> TRIG_LEVEL\nR38 120k -> GND\n-> VT4 (C=+12V, E=TP4)",
        color=TEXT,
        fontsize=6.6,
        va="center",
        linespacing=1.24,
    )
    _draw_tp(ax, 12.25, 6.20, "TP4", C_S2)

    ax.text(
        6.78,
        5.05,
        "ACC_IN: R50 100k(+12V) -> R34 1k -> VT3.B (BC558B, C=GND, E->R37 22k->TRIG_LEVEL)\n"
        "[5C Audit] Add VD13 (A=GND, K=TRIG_LEVEL) + VD14 (A=R37.1, K=VT3.E)",
        color=TEXT,
        fontsize=6.5,
        va="center",
        linespacing=1.28,
        bbox={"boxstyle": "round,pad=0.12", "facecolor": "#FFF1F2", "edgecolor": C_S5},
    )
    ax.text(
        6.78,
        4.26,
        "[5A Audit] TRIG_PULSE -> R_LED_CHG (100R -> test 2.2k) -> VD11(A->K) ->\n"
        "C_LED (330nF -> test 100nF) || R_LED_DIS 330k -> "
        "VT7.B (E->470R->GND, C->D_TRIG.K, A->330R->+12V)",
        color="#881337",
        fontsize=6.4,
        va="center",
        linespacing=1.26,
        bbox={"boxstyle": "round,pad=0.12", "facecolor": "#FFF1F2", "edgecolor": C_S5, "ls": "--"},
    )

    # --- STAGE 3 & 5B (Bottom-Left) ---
    ax.text(
        0.52,
        2.62,
        "TRIG_PULSE (TP4) -> VD8 (A->K) -> ENV_CAP:\n"
        "  • C22 (470nF -> GND)  • R40 (470k -> GND)\n"
        "  • R4 (DECAY B250k: Pin 1 -> ENV_CAP, Pins 2+3 -> R41 10k -> VT5.E)\n"
        "  • VT6 (BC548B follower): B=ENV_CAP, C=+12V, E=ENV_BUF_OUT [TP6] -> R42 (33k) -> VCA_OUT",
        color=TEXT,
        fontsize=6.7,
        va="center",
        linespacing=1.36,
        bbox={"boxstyle": "round,pad=0.14", "facecolor": "#F0FDFA", "edgecolor": C_S3},
    )
    _draw_tp(ax, 5.95, 2.35, "TP6", C_S3)

    ax.text(
        0.52,
        1.15,
        "DECAY_CV_IN (XS3.T, GND when unpatched) -> R39 (1k) -> VT5.B (BC558B, C=GND):\n"
        "  • 0V / unpatched: VT5 clamps VT5.E ~ +0.65V -> fast R4+R41 discharge (closed hat)\n"
        "  • +5V CV: VT5 off -> C22 decays via R40 (470k) only (~221 ms open hat); 0V chokes!\n"
        "[5B Audit] >+7.5V (+10V) CV avalanches VT5 -> idle drone! "
        "Fix: 1N4148 in DECAY_EMIT (K->VT5.E)",
        color=TEXT,
        fontsize=6.6,
        va="center",
        linespacing=1.34,
        bbox={"boxstyle": "round,pad=0.14", "facecolor": "#FFF1F2", "edgecolor": C_S5},
    )

    # --- STAGE 4 (Bottom-Right) ---
    ax.text(
        6.78,
        2.68,
        "4A) Swing VCA (C16, VT2, VD6):\n"
        "  BP_OUT (TP2) -> C16 (1uF film!) -> VT2.B (R33 1M->+12V)\n"
        "  VT2.E -> R36 (100R -> GND) | VT2.C -> C21 (2.2nF->GND) & VD6.K (band!)\n"
        "  VD6.A + R42 (33k from TP6) = VCA_OUT [TP3]",
        color=TEXT,
        fontsize=6.6,
        va="center",
        linespacing=1.34,
        bbox={"boxstyle": "round,pad=0.12", "facecolor": "#FFF7ED", "edgecolor": C_S4},
    )
    _draw_tp(ax, 12.25, 2.52, "TP3", C_S4)

    _draw_opamp(ax, 9.65, 1.25, "U1C", C_S4, flip_inputs=False)
    ax.text(9.28, 1.37, "10", fontsize=6.8, color=C_S4, fontweight="bold", ha="right")
    ax.text(9.28, 1.13, "9", fontsize=6.8, color=C_S4, fontweight="bold", ha="right")
    ax.text(9.99, 1.25, "8", fontsize=6.8, color=C_S4, fontweight="bold", ha="left")
    ax.text(
        6.78,
        1.35,
        "VCA_OUT -> C23 1nF -> HP_MID\n"
        "-> C24 1nF -> U1.10 (R44 47k->GND)\n"
        "HP_MID <- R46 47k <- U1.8",
        color=TEXT,
        fontsize=6.5,
        va="center",
        linespacing=1.24,
    )
    ax.text(
        9.45,
        0.64,
        "U1.9: R43 100k->GND, R45 100k->U1.8 (Gain=2x, Q=1.0, fc=3.39kHz)",
        color=C_S4,
        fontsize=6.5,
        ha="center",
        va="center",
    )
    ax.plot([9.95, 10.75], [1.25, 1.25], color=C_S4, lw=1.4)
    _draw_tp(ax, 10.42, 1.50, "TP7", C_S4)
    ax.text(
        10.82,
        1.25,
        "R47 1k -> AUDIO_OUT\n-> Labor AMP (LOW!)\n(0V DC resting)",
        color=C_LABOR,
        fontsize=6.7,
        fontweight="bold",
        va="center",
        linespacing=1.25,
    )

    fig.savefig(OUT_DIR / "05_stage_by_stage_schematics.png", dpi=DPI)
    plt.close(fig)


def build_06_waveforms() -> None:
    """Diagram 6: Computed Hi-Hat DD1_VDD curve, BPF+HPF Bode, Decay+5A, & 5B/5C V_EBO curves."""
    w, h = 12.6, 7.8
    fig = plt.figure(figsize=(w, h), dpi=DPI, facecolor=BG)

    fig.text(
        0.03,
        0.955,
        "6. Expected Scope Waveforms, Filter Curves & Stage 5 Audit A/B",
        fontsize=15.0,
        fontweight="bold",
        color=TEXT,
    )
    fig.text(
        0.03,
        0.922,
        "Computed from Hi-Hat equations: DD1_VDD floor (A), MFB BPF + Sallen-Key HPF (B), "
        "Decay/Choke & 5A droop (C), and Stage 5B/5C V_EBO (D)",
        fontsize=9.4,
        color=MUTED,
    )

    gs = fig.add_gridspec(
        2, 2, left=0.065, right=0.97, top=0.87, bottom=0.08, wspace=0.22, hspace=0.35
    )

    # Panel A: DD1_VDD (TP5) vs R1 TUNE (% CW)
    ax1 = fig.add_subplot(gs[0, 0])
    cw_pct = np.linspace(0.0, 100.0, 250)
    alpha = cw_pct / 100.0
    v_rail_pcb = 11.5
    v_rail_labor = 12.0
    v_diff_pcb = v_rail_pcb * (1.0 - alpha)
    v_diff_lab = v_rail_labor * (1.0 - alpha)

    # Op-amp saturation limits: TL074H ~11.4V, classic TL074CN ~10.5V
    v_op_pcb = np.clip(v_diff_pcb, -11.4, 11.4)
    v_op_lab = np.clip(v_diff_lab, -10.5, 10.5)

    # R11=51k floor vs stock R11=39k floor
    v_floor_51k_pcb = v_rail_pcb * (51.0 / 151.0)
    v_floor_39k_pcb = v_rail_pcb * (39.0 / 139.0)
    v_floor_51k_lab = v_rail_labor * (51.0 / 151.0)

    dd1_vdd_pcb_51k = np.maximum(v_floor_51k_pcb, v_op_pcb - 0.65) - 0.65
    dd1_vdd_pcb_39k = np.maximum(v_floor_39k_pcb, v_op_pcb - 0.65) - 0.65
    dd1_vdd_lab_51k = np.maximum(v_floor_51k_lab, v_op_lab - 0.65) - 0.65
    # With +5V TUNE CV at R2=CW (subtracts 5V from diff amp)
    v_op_pcb_cv = np.clip(v_diff_pcb - 5.0, -11.4, 11.4)
    dd1_vdd_pcb_cv5 = np.maximum(v_floor_51k_pcb, v_op_pcb_cv - 0.65) - 0.65

    ax1.plot(cw_pct, dd1_vdd_pcb_51k, color=C_S1, lw=2.2, label="PCB (TL074H, R11=51k): >=3.23V")
    ax1.plot(
        cw_pct, dd1_vdd_lab_51k, color=C_LABOR, lw=1.7, ls="--", label="Labor (TL074CN, R11=51k)"
    )
    ax1.plot(
        cw_pct, dd1_vdd_pcb_39k, color=C_S5, lw=1.7, ls=":", label="Stock R11=39k (2.58V < 3V!)"
    )
    ax1.plot(cw_pct, dd1_vdd_pcb_cv5, color=C_S3, lw=1.6, label="PCB +5V TUNE CV (raises pitch)")
    ax1.axhline(3.0, color=C_S5, lw=1.2, ls="--")
    ax1.text(63.0, 2.16, "TI CD40106BM 3.0V min floor", color=C_S5, fontsize=7.2, fontweight="bold")
    ax1.set_title(
        "A. Stage 1A: DD1_VDD (TP5) vs TUNE (R1 % CW)", fontsize=10.1, fontweight="bold", color=TEXT
    )
    ax1.set_xlabel("R1 TUNE Rotation (% CW -> Higher Pitch)", fontsize=8.4)
    ax1.set_ylabel("DD1_VDD at TP5 (V)", fontsize=8.4)
    ax1.set_ylim(2.0, 11.2)
    ax1.grid(alpha=0.3)
    ax1.legend(fontsize=6.9, loc="upper right")

    # Panel B: Exact MFB BPF (U1A) + Sallen-Key HPF (U1C)
    ax2 = fig.add_subplot(gs[0, 1])
    freqs = np.logspace(2.0, 4.4, 600)
    s = 1j * 2.0 * np.pi * freqs
    c7, r24, r26 = 100e-12, 100e3, 820e3
    c9, c11 = 330e-12, 330e-12
    y_in = (s * c7) / (1.0 + s * r24 * c7)

    for r_shunt, col, lbl in [
        (14.7e3, C_S3, "MFB BPF R3 CCW (fc=4.39 kHz)"),
        (9.7e3, C_S1, "MFB BPF R3 50% (fc=5.41 kHz)"),
        (4.7e3, C_S4, "MFB BPF R3 CW (fc=7.77 kHz)"),
    ]:
        y_fb = (1.0 / r26) + (s**2 * c9 * c11 * r_shunt) / (1.0 + s * r_shunt * (c9 + c11))
        mag_bpf = 20.0 * np.log10(np.abs(-y_in / y_fb))
        ax2.semilogx(freqs, mag_bpf, color=col, lw=1.9, label=lbl)

    # Sallen-Key HPF (Gain=2x, Q=1.0, fc=3.39 kHz)
    w0_hp = 1.0 / (47e3 * 1e-9)
    h_hp = 2.0 * (s**2) / (s**2 + (w0_hp / 1.0) * s + w0_hp**2)
    ax2.semilogx(
        freqs,
        20.0 * np.log10(np.abs(h_hp)),
        color=C_S2,
        lw=2.0,
        ls="--",
        label="U1C HPF (fc=3.39kHz, 2x, Q=1)",
    )

    # Mark 6x oscillator fundamental band (123-261 Hz)
    ax2.axvspan(123.0, 261.0, color=C_OMIT, alpha=0.22)
    ax2.text(
        175.0,
        22.0,
        "6x Osc\n123-\n261Hz",
        color=MUTED,
        fontsize=6.9,
        ha="center",
        fontweight="bold",
    )
    ax2.set_title(
        "B. Stages 1B & 4: MFB BPF (TP2) & HPF (TP7)", fontsize=10.1, fontweight="bold", color=TEXT
    )
    ax2.set_xlabel("Frequency (Hz)", fontsize=8.4)
    ax2.set_ylabel("Magnitude (dB)", fontsize=8.4)
    ax2.set_ylim(-28.0, 30.0)
    ax2.grid(True, which="both", alpha=0.28)
    ax2.legend(fontsize=6.7, loc="lower right")

    # Panel C: Decay Envelope (TP6) + Choke + Stage 5A C_LED=330nF droop
    ax3 = fig.add_subplot(gs[1, 0])
    t = np.linspace(0.0, 160.0, 800)  # ms
    v_peak = 5.15  # Accented ENV_BUF_OUT (TP6)
    v_peak_5a = 4.10  # ~-20% droop with C_LED=330nF @ 100R (5V trig)
    v_closed = v_peak * np.exp(-t / 4.60)
    v_med_open = v_peak * np.exp(-t / 78.7)
    # Open hat (+5V DECAY CV -> tau=220.9ms) choked back to 0V at t=60ms
    t_choke = 60.0
    v_open_choke = np.where(
        t <= t_choke,
        v_peak * np.exp(-t / 220.9),
        (v_peak * np.exp(-t_choke / 220.9)) * np.exp(-(t - t_choke) / 4.60),
    )
    v_med_5a = v_peak_5a * np.exp(-t / 78.7)

    ax3.plot(t, v_closed, color=C_S3, lw=2.0, label="Closed (R4 CCW, tau=4.6ms)")
    ax3.plot(t, v_med_open, color=C_S1, lw=2.0, label="Med-Open (R4 CW, tau=79ms)")
    ax3.plot(t, v_open_choke, color=C_S4, lw=2.0, label="Open (+5V CV -> 0V Choke @ 60ms)")
    ax3.plot(t, v_med_5a, color=C_S5, lw=1.8, ls="--", label="Stage 5A C_LED=330nF droop (~-20%)")
    ax3.axvline(t_choke, color=C_S4, lw=1.0, ls=":")
    ax3.set_title(
        "C. Stages 3 & 5A: Decay (TP6), Choke & LED Droop",
        fontsize=10.1,
        fontweight="bold",
        color=TEXT,
    )
    ax3.set_xlabel("Time (ms)", fontsize=8.4)
    ax3.set_ylabel("ENV_BUF_OUT at TP6 (V)", fontsize=8.4)
    ax3.set_ylim(-0.2, 5.8)
    ax3.grid(alpha=0.3)
    ax3.legend(fontsize=6.8, loc="upper right")

    # Panel D: Stage 5B (VT5 V_EBO drone) & Stage 5C (VT3/VT4 TRIG_LEVEL)
    ax4 = fig.add_subplot(gs[1, 1])
    v_cv = np.linspace(0.0, 12.0, 240)
    # Stage 5B: VT5 reverse avalanche above ~7.5V DECAY CV -> TP6 idle leak up to ~2.5V
    v_tp6_unprot = np.where(v_cv <= 6.2, 0.0, np.minimum(2.55, (v_cv - 6.2) * (2.5 / 3.8)))
    v_tp6_fixed = np.zeros_like(v_cv)
    # Stage 5C: idle TRIG_LEVEL (unpatched/ACC sweep) unprotected vs VD13/VD14
    v_trig_unprot = np.clip(-6.22 + np.maximum(0.0, v_cv - 6.0) * (1.5 / 6.0), -6.22, -4.5)
    v_trig_prot = np.full_like(v_cv, -0.65)

    ax4.plot(
        v_cv, v_tp6_unprot, color=C_S5, lw=2.2, label="5B: Unprotected TP6 idle drone (>7.5V CV)"
    )
    ax4.plot(
        v_cv,
        v_tp6_fixed,
        color=C_LABOR,
        lw=2.0,
        ls="--",
        label="5B: Blocking diode in DECAY_EMIT (0.00V)",
    )
    ax4.plot(
        v_cv, v_trig_unprot, color=C_S4, lw=2.0, label="5C: Unprotected VT4.B (-6.22V > 6V max!)"
    )
    ax4.plot(v_cv, v_trig_prot, color=C_S1, lw=2.0, ls="--", label="5C: VD13/VD14 clamped (-0.65V)")
    ax4.axhline(-6.0, color=MUTED, lw=1.0, ls=":")
    ax4.fill_between(v_cv, 0.5, v_tp6_unprot, where=v_tp6_unprot > 0.5, color=C_S5, alpha=0.14)
    ax4.text(
        10.3,
        1.00,
        "Idle metallic\ndrone!",
        color=C_S5,
        fontsize=7.3,
        fontweight="bold",
        ha="center",
    )
    ax4.set_title(
        "D. Stage 5B & 5C Audits: VT5 Drone & VT3/VT4 V_EBO",
        fontsize=10.1,
        fontweight="bold",
        color=TEXT,
    )
    ax4.set_xlabel("CV Input Voltage: DECAY CV (5B) / ACC (5C) (V)", fontsize=8.3)
    ax4.set_ylabel("Idle Node Voltage (V)", fontsize=8.4)
    ax4.set_ylim(-7.0, 3.6)
    ax4.grid(alpha=0.3)
    ax4.legend(fontsize=6.6, loc="center left")

    fig.savefig(OUT_DIR / "06_expected_waveforms_and_audit_ab.png", dpi=DPI)
    plt.close(fig)


def main() -> None:
    """Generate all six Hi-Hat breadboard verification diagrams."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    build_01_roadmap()
    build_02_pinouts()
    build_03_pots()
    build_04_floorplan()
    build_05_schematics()
    build_06_waveforms()
    print(f"Generated 6 diagrams in {OUT_DIR}")


if __name__ == "__main__":
    main()

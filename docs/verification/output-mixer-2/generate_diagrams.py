"""Generate bench verification diagrams for the Konstruct-8 Output Mixer 2 breadboard build."""

from __future__ import annotations

from pathlib import Path

import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT_DIR = Path(__file__).resolve().parent / "images"
DPI = 200

# Color palette (matches Kick Drum, Snare Drum, Hi-Hat, and FM Drum verification docs)
BG = "#FAFBFD"
CARD_BG = "#FFFFFF"
BORDER = "#CBD5E1"
TEXT = "#0F172A"
MUTED = "#475569"

C_PWR_POS = "#DC2626"  # +12V red
C_PWR_NEG = "#0284C7"  # -12V blue
C_GND = "#334155"  # GND dark slate
C_S1 = "#1D4ED8"  # Stage 1 Inputs, 5-Ch Summer & Pre-Fader Aux Send (blue)
C_S2 = "#7C3AED"  # Stage 2 Diode Overdrive, DRIVE Crossfader & U2D (purple)
C_S3 = "#0F766E"  # Stage 3 Insert FX, 1.59 Hz AC Coupling & SIG LED (teal)
C_S4 = "#C2410C"  # Stage 4 Dual-Mono Line Out & Phones Out (amber/orange)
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
        "Konstruct-8 Rebuild · Output Mixer 2",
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
        x - 0.04, y, label, fontsize=6.5, fontweight="bold", color=TEXT, va="center", ha="center"
    )


def _draw_tp(ax: plt.Axes, x: float, y: float, label: str, color: str) -> None:
    """Draw a highlighted test-point badge."""
    ax.text(
        x,
        y,
        label,
        color="#FFFFFF",
        fontsize=6.4,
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
        "1. Output Mixer 2 Verification Roadmap & Breadboard Signal Flow",
        "Build Stages 0->4 incrementally on the Erica Synths Labor, "
        "then run Stage 5A/5B pre-fab audit experiments",
    )

    stages = [
        (
            0.35,
            4.55,
            2.20,
            1.90,
            "STAGE 0 · Power",
            C_GND,
            "Labor +-12V & GND rails\n"
            "U1 & U2 (TL074 DIP-14)\n"
            "U3 (OPA1688 / TL072)\n"
            "C5-C10 100nF at IC pins\n"
            "Park unused op-amps",
        ),
        (
            2.75,
            4.55,
            2.42,
            1.90,
            "STAGE 1 · Sum & Aux",
            C_S1,
            "FIRST SOUND! (Ch1-2+Ret)\n"
            "R1-R4/R9 A100k dividers\n"
            "U1A 5-ch sum (-1x, TP1)\n"
            "R5-R8 pre-fader Aux Send\n"
            "U1B+U1C (+1x, TP_SEND)",
        ),
        (
            5.37,
            4.55,
            2.25,
            1.90,
            "STAGE 2 · Overdrive",
            C_S2,
            "R24 (15k) + VD3/VD4 clip\n"
            "U1D 7.67x (-1x phase!)\n"
            "TP2 (DRIVE_CW) match\n"
            "R10 (B100k) crossfader\n"
            "U2D buffer (TP_INS)",
        ),
        (
            7.82,
            4.55,
            2.25,
            1.90,
            "STAGE 3 · Insert & LED",
            C_S3,
            "R31 (470R) -> XS8 mult\n"
            "XS9 normalling break\n"
            "C11 (1uF) + R30 (1.59Hz)\n"
            "U2B buf (TP_POST)\n"
            "U2A -> R_LED -> D_SIG",
        ),
        (
            10.27,
            4.55,
            2.18,
            1.90,
            "STAGE 4 · Line & HP",
            C_S4,
            "U2C -0.33x (+0.33x net)\n"
            "R40/41 470R -> XS10 LINE\n"
            "U3A/B -0.33x (219 kHz)\n"
            "R38/39 10R -> XS5 PHONES\n"
            "Start Labor AMP LOW!",
        ),
    ]
    for sx, sy, sw, sh, stitle, scol, sbody in stages:
        _card(ax, sx, sy, sw, sh, title=stitle, accent=scol, title_fontsize=8.7)
        ax.text(
            sx + 0.13,
            sy + sh - 0.50,
            sbody,
            fontsize=7.9,
            color=TEXT,
            va="top",
            linespacing=1.42,
            family="DejaVu Sans",
        )
    for idx in range(len(stages) - 1):
        x_a = stages[idx][0] + stages[idx][2] + 0.02
        x_b = stages[idx + 1][0] - 0.02
        _arrow(ax, x_a, 5.50, x_b, 5.50, color=MUTED, lw=1.8)

    # Signal flow diagram
    _card(
        ax,
        0.35,
        1.78,
        12.10,
        2.55,
        title="Complete Breadboard Signal Flow, Gains, Polarities & Test Points",
        accent=TEXT,
        title_fontsize=9.3,
    )

    flow_boxes = [
        (0.55, 3.05, 1.75, 0.78, "Inputs + Pots\nXS1-4, XS7\nR1-4, R9 (A100k)", "#EFF6FF", C_S1),
        (
            2.58,
            3.05,
            1.75,
            0.78,
            "5-Ch Main Sum\nU1A (-1x, 100k)\nTP1 (DRIVE_CCW)",
            "#EFF6FF",
            C_S1,
        ),
        (
            4.62,
            3.05,
            1.85,
            0.78,
            "Diode Overdrive\nVD3/4 + U1D (7.67x)\nTP2 (DRIVE_CW)",
            "#FAF5FF",
            C_S2,
        ),
        (
            6.75,
            3.05,
            1.75,
            0.78,
            "DRIVE + Buffer\nR10 (B100k) -> U2D\nTP_INS (0R norm)",
            "#FAF5FF",
            C_S2,
        ),
        (
            8.78,
            3.05,
            1.80,
            0.78,
            "Insert + 1.59Hz AC\nC11 (1uF) + R30 (100k)\nU2B -> TP_POST",
            "#F0FDFA",
            C_S3,
        ),
        (
            10.85,
            3.18,
            1.40,
            0.66,
            "LINE OUT (XS10)\nU2C (-0.33x, 470R)\nNet +0.33x",
            "#FFF7ED",
            C_S4,
        ),
    ]
    for bx, by, bw, bh, btxt, bfill, bcol in flow_boxes:
        _card(ax, bx, by, bw, bh, accent=bcol, fill=bfill, lw=1.3)
        ax.text(
            bx + bw / 2,
            by + bh / 2,
            btxt,
            ha="center",
            va="center",
            fontsize=7.35,
            fontweight="bold",
            color=TEXT,
            linespacing=1.28,
        )

    for i in range(len(flow_boxes) - 1):
        x1 = flow_boxes[i][0] + flow_boxes[i][2]
        y1 = flow_boxes[i][1] + flow_boxes[i][3] / 2
        x2 = flow_boxes[i + 1][0]
        y2 = flow_boxes[i + 1][1] + flow_boxes[i + 1][3] / 2
        _arrow(ax, x1, y1, x2, y2, color=TEXT, lw=1.5)

    # Secondary branches on bottom row of signal flow
    sub_boxes = [
        (
            0.55,
            1.98,
            1.75,
            0.72,
            "Labor OSC & CV\nAudio sine/sq -> IN1/2\nCV -> XS9 / R9 test",
            "#F0FDF4",
            C_LABOR,
        ),
        (
            2.58,
            1.98,
            2.10,
            0.72,
            "Pre-Fader Aux Send\nR5-R8 -> U1B (-1x)\n-> U1C (+1x) -> XS6",
            "#EFF6FF",
            C_S1,
        ),
        (
            4.98,
            1.98,
            1.80,
            0.72,
            "Insert Send (XS8)\nR31 (470R) -> XS8.T\nBuffered Post-Drive",
            "#F0FDFA",
            C_S3,
        ),
        (
            7.05,
            1.98,
            1.75,
            0.72,
            "VD_INS (Stage 5A)\nBAT54S +-12V_MIX\n(NEVER tie Pin 1 GND!)",
            "#FFF1F2",
            C_S5,
        ),
        (
            9.05,
            1.98,
            1.55,
            0.72,
            "SIG LED (U2A)\nR_LED 1k -> D_SIG\nBipolar Red/Green",
            "#F0FDFA",
            C_S3,
        ),
        (
            10.85,
            1.98,
            1.40,
            0.76,
            "PHONES (XS5)\nU3A/B (-0.33x, 10R)\nDedicated +-12V_HP",
            "#FFF7ED",
            C_S4,
        ),
    ]
    for bx, by, bw, bh, btxt, bfill, bcol in sub_boxes:
        _card(ax, bx, by, bw, bh, accent=bcol, fill=bfill, lw=1.2)
        ax.text(
            bx + bw / 2,
            by + bh / 2,
            btxt,
            ha="center",
            va="center",
            fontsize=7.2,
            fontweight="bold",
            color=TEXT,
            linespacing=1.26,
        )

    # Vertical/branch arrows
    _arrow(ax, 1.42, 2.70, 1.42, 3.05, color=C_LABOR, lw=1.5)
    _arrow(ax, 1.75, 3.05, 2.58, 2.34, color=C_S1, lw=1.3, rad=0.12)
    _arrow(ax, 3.45, 2.70, 2.30, 3.20, color=C_S1, lw=1.2, ls="--", rad=-0.12)
    _arrow(ax, 7.60, 3.05, 5.90, 2.70, color=C_S3, lw=1.3, rad=-0.08)
    _arrow(ax, 8.78, 3.12, 8.15, 2.70, color=C_S5, lw=1.3, ls="--")
    _arrow(ax, 9.82, 3.05, 9.82, 2.70, color=C_S3, lw=1.4)
    _arrow(ax, 10.58, 3.22, 10.85, 2.40, color=C_S4, lw=1.5)

    # Bottom strips: Omitted vs Stage 5 Pre-Fab Audits
    _card(
        ax,
        0.35,
        0.30,
        5.90,
        1.25,
        title="OMITTED in Stages 0-4 (Safe on Labor Bench)",
        accent=C_OMIT,
        fill="#F8FAFC",
        dashed=True,
        title_fontsize=8.8,
    )
    ax.text(
        0.50,
        1.08,
        "• Power Entry: J_PWR (2x5), VD1/VD2 (B5819W), R11/R12 (10R), C1/C2 (47uF), C3/C4.\n"
        "  Labor's overcurrent-protected +-12V & GND header feeds the rails directly.\n"
        "• Defer VD_INS (BAT54S) to Stage 5A & split R11B/R12B + C1B/C2B to Stage 5B.",
        fontsize=7.75,
        color=MUTED,
        va="top",
        linespacing=1.36,
    )

    _card(
        ax,
        6.50,
        0.30,
        5.95,
        1.25,
        title="STAGE 5 · Pre-Fab Audit A/B Verification Experiments",
        accent=C_S5,
        fill="#FFF1F2",
        title_fontsize=8.8,
    )
    ax.text(
        6.65,
        1.08,
        "• Stage 5A (VD_INS Clamp & Warm Leakage): Inject +-10V into XS9; confirm +-12V_MIX\n"
        "  passes both halves (vs -0.3V GND trap), then measure warm (50-60C) I_R offset at "
        "TP_POST.\n"
        "• Stage 5B (Split +-12V_HP): Compare shared vs dedicated R11B/C1B under 32R bass peaks.",
        fontsize=7.75,
        color=TEXT,
        va="top",
        linespacing=1.36,
    )

    fig.savefig(OUT_DIR / "01_verification_roadmap_and_signal_flow.png", dpi=DPI)
    plt.close(fig)


def _draw_dip14(
    ax: plt.Axes,
    cx: float,
    cy: float,
    title: str,
    subtitle: str,
    left_pins: list[tuple[int, str, str]],
    right_pins: list[tuple[int, str, str]],
    accent: str,
) -> None:
    """Draw a DIP-14 IC pinout diagram centered at (cx, cy)."""
    bw, bh = 1.15, 2.30
    ax.text(
        cx,
        cy + bh / 2 + 0.30,
        title,
        ha="center",
        va="center",
        fontsize=9.4,
        fontweight="bold",
        color=accent,
    )
    ax.text(
        cx,
        cy + bh / 2 + 0.12,
        subtitle,
        ha="center",
        va="center",
        fontsize=7.3,
        color=MUTED,
    )
    ax.add_patch(
        FancyBboxPatch(
            (cx - bw / 2, cy - bh / 2),
            bw,
            bh,
            boxstyle="round,pad=0.0,rounding_size=0.06",
            facecolor="#1E293B",
            edgecolor="#0F172A",
            lw=1.3,
        )
    )
    notch = patches.Wedge((cx, cy + bh / 2), 0.16, 180, 360, facecolor=BG, edgecolor="#94A3B8")
    ax.add_patch(notch)
    ax.add_patch(
        patches.Circle((cx - bw / 2 + 0.18, cy + bh / 2 - 0.22), 0.05, facecolor="#94A3B8")
    )

    ys = np.linspace(cy + bh / 2 - 0.22, cy - bh / 2 + 0.22, 7)
    for idx, (pin_num, fn, col) in enumerate(left_pins):
        py = ys[idx]
        ax.add_patch(
            patches.Rectangle(
                (cx - bw / 2 - 0.14, py - 0.055),
                0.14,
                0.11,
                facecolor="#CBD5E1",
                edgecolor="#475569",
                lw=0.7,
            )
        )
        ax.text(
            cx - bw / 2 + 0.08,
            py,
            str(pin_num),
            color="#F8FAFC",
            fontsize=7.0,
            va="center",
            ha="left",
        )
        ax.text(
            cx - bw / 2 - 0.20,
            py,
            fn,
            color=col,
            fontsize=7.0,
            fontweight="bold",
            va="center",
            ha="right",
        )

    for idx, (pin_num, fn, col) in enumerate(right_pins):
        py = ys[6 - idx]
        ax.add_patch(
            patches.Rectangle(
                (cx + bw / 2, py - 0.055),
                0.14,
                0.11,
                facecolor="#CBD5E1",
                edgecolor="#475569",
                lw=0.7,
            )
        )
        ax.text(
            cx + bw / 2 - 0.08,
            py,
            str(pin_num),
            color="#F8FAFC",
            fontsize=7.0,
            va="center",
            ha="right",
        )
        ax.text(
            cx + bw / 2 + 0.20,
            py,
            fn,
            color=col,
            fontsize=7.0,
            fontweight="bold",
            va="center",
            ha="left",
        )


def _draw_dip8(
    ax: plt.Axes,
    cx: float,
    cy: float,
    title: str,
    subtitle: str,
    left_pins: list[tuple[int, str, str]],
    right_pins: list[tuple[int, str, str]],
    accent: str,
) -> None:
    """Draw a DIP-8 / SOIC-8 IC pinout diagram centered at (cx, cy)."""
    bw, bh = 1.15, 1.45
    ax.text(
        cx,
        cy + bh / 2 + 0.30,
        title,
        ha="center",
        va="center",
        fontsize=9.4,
        fontweight="bold",
        color=accent,
    )
    ax.text(
        cx,
        cy + bh / 2 + 0.12,
        subtitle,
        ha="center",
        va="center",
        fontsize=7.3,
        color=MUTED,
    )
    ax.add_patch(
        FancyBboxPatch(
            (cx - bw / 2, cy - bh / 2),
            bw,
            bh,
            boxstyle="round,pad=0.0,rounding_size=0.06",
            facecolor="#1E293B",
            edgecolor="#0F172A",
            lw=1.3,
        )
    )
    notch = patches.Wedge((cx, cy + bh / 2), 0.16, 180, 360, facecolor=BG, edgecolor="#94A3B8")
    ax.add_patch(notch)
    ax.add_patch(
        patches.Circle((cx - bw / 2 + 0.18, cy + bh / 2 - 0.20), 0.05, facecolor="#94A3B8")
    )

    ys = np.linspace(cy + bh / 2 - 0.22, cy - bh / 2 + 0.22, 4)
    for idx, (pin_num, fn, col) in enumerate(left_pins):
        py = ys[idx]
        ax.add_patch(
            patches.Rectangle(
                (cx - bw / 2 - 0.14, py - 0.055),
                0.14,
                0.11,
                facecolor="#CBD5E1",
                edgecolor="#475569",
                lw=0.7,
            )
        )
        ax.text(
            cx - bw / 2 + 0.08,
            py,
            str(pin_num),
            color="#F8FAFC",
            fontsize=7.0,
            va="center",
            ha="left",
        )
        ax.text(
            cx - bw / 2 - 0.20,
            py,
            fn,
            color=col,
            fontsize=7.0,
            fontweight="bold",
            va="center",
            ha="right",
        )

    for idx, (pin_num, fn, col) in enumerate(right_pins):
        py = ys[3 - idx]
        ax.add_patch(
            patches.Rectangle(
                (cx + bw / 2, py - 0.055),
                0.14,
                0.11,
                facecolor="#CBD5E1",
                edgecolor="#475569",
                lw=0.7,
            )
        )
        ax.text(
            cx + bw / 2 - 0.08,
            py,
            str(pin_num),
            color="#F8FAFC",
            fontsize=7.0,
            va="center",
            ha="right",
        )
        ax.text(
            cx + bw / 2 + 0.20,
            py,
            fn,
            color=col,
            fontsize=7.0,
            fontweight="bold",
            va="center",
            ha="left",
        )


def build_02_pinouts() -> None:
    """Diagram 2: U1/U2 TL074, U3 OPA1688/TL072, diodes, D_SIG bipolar LED & WQP-PJ366ST TRS."""
    w, h = 13.0, 8.2
    fig, ax = _setup_fig(
        w,
        h,
        "2. Component Pinouts Workbench Card (Output Mixer 2)",
        "Top-view IC pinouts (U1, U2, U3), BAT54S bipolar clamp polarity, "
        "D_SIG bipolar LED, and WQP-PJ398SM vs. WQP-PJ366ST TRS jacks",
    )

    # Top card: U1, U2, U3 IC pinouts
    _card(
        ax,
        0.35,
        3.55,
        12.30,
        3.55,
        title="IC Pinouts (Top View — Notch Up, Pin 1 Top-Left)",
        accent=C_S1,
        title_fontsize=9.3,
    )

    u1_left = [
        (1, "1OUT DRIVE_CCW", C_S1),
        (2, "1IN- MAIN_SUM", C_S1),
        (3, "1IN+ GND", C_GND),
        (4, "VCC+ (+12V_MIX)", C_PWR_POS),
        (5, "2IN+ GND", C_GND),
        (6, "2IN- SEND_SUM", C_S1),
        (7, "2OUT SEND_INV1", C_S1),
    ]
    u1_right = [
        (8, "3OUT TP_SEND", C_S1),
        (9, "3IN- SEND_INV2", C_S1),
        (10, "3IN+ GND", C_GND),
        (11, "VCC- (-12V_MIX)", C_PWR_NEG),
        (12, "4IN+ CLIP_NODE", C_S2),
        (13, "4IN- DRIVE_FB", C_S2),
        (14, "4OUT TP2 (CW)", C_S2),
    ]
    _draw_dip14(
        ax,
        2.50,
        5.05,
        "U1 (TL074CN / TL074H)",
        "Main Sum, Aux Send & Overdrive",
        u1_left,
        u1_right,
        C_S1,
    )

    u2_left = [
        (1, "1OUT SIG_LED_DRV", C_S3),
        (2, "1IN- SIG_LED_DRV", C_S3),
        (3, "1IN+ POST_INS_BUF", C_S3),
        (4, "VCC+ (+12V_MIX)", C_PWR_POS),
        (5, "2IN+ CLAMP_NODE", C_S3),
        (6, "2IN- POST_INS_BUF", C_S3),
        (7, "2OUT TP_POST", C_S3),
    ]
    u2_right = [
        (8, "3OUT LINE_DRV", C_S4),
        (9, "3IN- LINE_INV", C_S4),
        (10, "3IN+ GND", C_GND),
        (11, "VCC- (-12V_MIX)", C_PWR_NEG),
        (12, "4IN+ DRIVE (R10)", C_S2),
        (13, "4IN- INS_NORM", C_S2),
        (14, "4OUT TP_INS", C_S2),
    ]
    _draw_dip14(
        ax,
        6.70,
        5.05,
        "U2 (TL074CN / TL074H)",
        "SIG LED, Insert Buf, Line & Drive Buf",
        u2_left,
        u2_right,
        C_S3,
    )

    u3_left = [
        (1, "1OUT PHONES_RING", C_S4),
        (2, "1IN- RING_INV", C_S4),
        (3, "1IN+ GND", C_GND),
        (4, "VEE- (-12V_HP)", C_PWR_NEG),
    ]
    u3_right = [
        (5, "2IN+ GND", C_GND),
        (6, "2IN- TIP_INV", C_S4),
        (7, "2OUT PHONES_TIP", C_S4),
        (8, "VCC+ (+12V_HP)", C_PWR_POS),
    ]
    _draw_dip8(
        ax,
        10.75,
        5.35,
        "U3 (OPA1688IDR)",
        "SOIC-8 Breakout / TL072 (High-Z)",
        u3_left,
        u3_right,
        C_S4,
    )
    ax.text(
        10.75,
        4.05,
        "Note: NJM4556AD DIP-8 matches\npinout (+-70mA); TL072/NE5532\n"
        "works for high-Z phones only.",
        ha="center",
        va="center",
        fontsize=7.3,
        color=TEXT,
        linespacing=1.30,
        bbox={"boxstyle": "round,pad=0.18", "facecolor": "#FFF7ED", "edgecolor": C_S4},
    )

    # Bottom-left card: Diodes & D_SIG bipolar LED
    _card(
        ax,
        0.35,
        0.35,
        6.00,
        2.95,
        title="Diodes, BAT54S Clamp Polarity & D_SIG Bipolar R/G LED",
        accent=C_S5,
        title_fontsize=9.1,
    )

    # VD3 / VD4 anti-parallel 1N4148
    ax.text(
        1.45, 2.74, "VD3 / VD4 (1N4148)", ha="center", fontsize=8.4, fontweight="bold", color=C_S2
    )
    ax.plot([0.75, 2.15], [2.42, 2.42], color=TEXT, lw=1.3)
    ax.add_patch(
        patches.Rectangle((1.02, 2.31), 0.86, 0.22, facecolor="#FED7AA", edgecolor=TEXT, lw=1.1)
    )
    ax.add_patch(patches.Rectangle((1.04, 2.31), 0.16, 0.22, facecolor="#0F172A", lw=0))
    ax.text(1.45, 2.08, "K (black band) <-> A", ha="center", fontsize=7.5, color=TEXT)
    ax.text(
        1.45,
        1.78,
        "Anti-parallel at CLIP_NODE:\nVD3: A=CLIP, K=GND\nVD4: A=GND, K=CLIP",
        ha="center",
        va="top",
        fontsize=7.25,
        color=MUTED,
        linespacing=1.28,
    )

    # D_SIG bipolar LED
    ax.text(
        3.45, 2.74, "D_SIG (Tayda A-1076)", ha="center", fontsize=8.4, fontweight="bold", color=C_S3
    )
    ax.add_patch(patches.Circle((3.45, 2.36), 0.18, facecolor="#FEF08A", edgecolor=C_S3, lw=1.4))
    ax.text(
        3.45, 2.36, "R/G", ha="center", va="center", fontsize=7.2, fontweight="bold", color=TEXT
    )
    ax.text(
        3.45,
        2.02,
        "PCB: 2-pin anti-parallel R/G LED\n(2=R_LED 1k, 1=GND).\n"
        "Breadboard: wire 1x Red + 1x\nGreen LED anti-parallel!",
        ha="center",
        va="top",
        fontsize=7.2,
        color=TEXT,
        linespacing=1.28,
    )

    # VD_INS BAT54S warning
    ax.add_patch(
        FancyBboxPatch(
            (4.55, 0.55),
            1.65,
            2.25,
            boxstyle="round,pad=0.0,rounding_size=0.08",
            facecolor="#FFF1F2",
            edgecolor=C_S5,
            lw=1.3,
        )
    )
    ax.text(
        5.37,
        2.62,
        "VD_INS (BAT54S)\nCRITICAL RULE",
        ha="center",
        va="top",
        fontsize=8.0,
        fontweight="bold",
        color=C_S5,
    )
    ax.text(
        5.37,
        2.05,
        "Pin 2 (K) -> +12V_MIX\nPin 3 (COM) -> U2.5\nPin 1 (A) -> -12V_MIX\n\n"
        "NEVER tie Pin 1 to GND!\nBipolar audio clamps at\n-0.3V if tied to GND.",
        ha="center",
        va="top",
        fontsize=7.1,
        color=TEXT,
        linespacing=1.26,
    )

    # Bottom-right card: Mono vs Stereo TRS Jack Pinout
    _card(
        ax,
        6.55,
        0.35,
        6.10,
        2.95,
        title="3.5 mm Jack Pinout Comparison (Mono Switched vs. TRS Non-Switching)",
        accent=C_GND,
        title_fontsize=9.1,
    )

    # Mono WQP-PJ398SM
    ax.text(
        8.05,
        2.72,
        "WQP-PJ398SM (XS1-4, XS6-9)",
        ha="center",
        fontsize=8.3,
        fontweight="bold",
        color=C_S1,
    )
    ax.add_patch(
        patches.Rectangle(
            (6.95, 1.55), 2.20, 1.00, facecolor="#FEF3C7", edgecolor="#92400E", lw=1.2
        )
    )
    ax.text(
        8.05,
        2.34,
        "Pin 1: Sleeve (S) = GND",
        ha="center",
        fontsize=7.3,
        fontweight="bold",
        color=C_GND,
    )
    ax.text(
        8.05,
        2.05,
        "Pin 2: Switch (TN) = Normalled",
        ha="center",
        fontsize=7.3,
        fontweight="bold",
        color=C_S3,
    )
    ax.text(
        8.05,
        1.76,
        "Pin 3: Tip (T) = Signal",
        ha="center",
        fontsize=7.3,
        fontweight="bold",
        color=C_S1,
    )
    ax.text(
        8.05,
        1.35,
        "XS1-4, XS7: TN -> GND\nXS9 (INS IN): TN -> U2D.14\nXS6, XS8 (OUT): TN = NC",
        ha="center",
        va="top",
        fontsize=7.3,
        color=MUTED,
        linespacing=1.30,
    )

    # Stereo WQP-PJ366ST
    ax.text(
        11.05,
        2.72,
        "WQP-PJ366ST (XS5, XS10 TRS)",
        ha="center",
        fontsize=8.3,
        fontweight="bold",
        color=C_S4,
    )
    ax.add_patch(
        patches.Rectangle((9.95, 1.55), 2.20, 1.00, facecolor="#FFEDD5", edgecolor=C_S4, lw=1.2)
    )
    ax.text(
        11.05,
        2.34,
        "Pin 1: Sleeve (S) = GND",
        ha="center",
        fontsize=7.3,
        fontweight="bold",
        color=C_GND,
    )
    ax.text(
        11.05,
        2.05,
        "Pin 2: Ring (R) = NOT TN!",
        ha="center",
        fontsize=7.3,
        fontweight="bold",
        color=C_S5,
    )
    ax.text(
        11.05,
        1.76,
        "Pin 3: Tip (T) = Dual-Mono",
        ha="center",
        fontsize=7.3,
        fontweight="bold",
        color=C_S4,
    )
    ax.text(
        11.05,
        1.35,
        "Manual p.4 erratum: non-switching\nTRS! XS10 (470R) is TS-cable safe;\n"
        "XS5 (10R) avoid mono-TS shorts.",
        ha="center",
        va="top",
        fontsize=7.3,
        color=TEXT,
        linespacing=1.30,
    )

    fig.savefig(OUT_DIR / "02_component_pinouts_card.png", dpi=DPI)
    plt.close(fig)


def _draw_pot_card(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    ref: str,
    label: str,
    val: str,
    mode: str,
    p1: str,
    p2: str,
    p3: str,
    behavior: str,
    accent: str,
) -> None:
    """Draw a visual potentiometer wiring card (shaft facing viewer, pins down)."""
    _card(ax, x, y, w, h, title=f"{ref} · {label} ({val})", accent=accent, title_fontsize=8.9)
    ax.text(x + 0.16, y + h - 0.50, mode, fontsize=8.0, fontweight="bold", color=accent, va="top")

    cx = x + w * 0.21
    cy = y + h * 0.54
    ax.add_patch(patches.Circle((cx, cy), 0.33, facecolor="#E2E8F0", edgecolor="#475569", lw=1.3))
    ax.add_patch(patches.Circle((cx, cy), 0.18, facecolor="#94A3B8", edgecolor="#334155", lw=1.1))
    ax.plot([cx, cx], [cy, cy + 0.17], color="#0F172A", lw=2.0)

    for idx, px in enumerate([cx - 0.30, cx, cx + 0.30], start=1):
        ax.add_patch(
            patches.Rectangle((px - 0.035, cy - 0.52), 0.07, 0.20, facecolor="#B45309", lw=0)
        )
        ax.text(
            px,
            cy - 0.56,
            str(idx),
            ha="center",
            va="top",
            fontsize=7.6,
            fontweight="bold",
            color=TEXT,
        )

    rx = x + w * 0.38
    ax.text(rx, cy + 0.22, f"Pin 1 (CCW): {p1}", fontsize=7.3, color=TEXT, va="center")
    ax.text(
        rx,
        cy - 0.02,
        f"Pin 2 (W):   {p2}",
        fontsize=7.3,
        fontweight="bold",
        color=accent,
        va="center",
    )
    ax.text(rx, cy - 0.26, f"Pin 3 (CW):  {p3}", fontsize=7.3, color=TEXT, va="center")

    ax.text(
        x + 0.16,
        y + 0.12,
        behavior,
        fontsize=7.35,
        color=MUTED,
        va="bottom",
        linespacing=1.25,
    )


def build_03_pots() -> None:
    """Diagram 3: Pre-wiring DMM check and wiring guide for all 10 Output Mixer 2 pots."""
    w, h = 12.6, 7.6
    fig, ax = _setup_fig(
        w,
        h,
        "3. Potentiometer Wiring Guide & 30-Second DMM Sanity Check",
        "Shaft facing you, pins DOWN: 1 = CCW (left), 2 = Wiper (center), 3 = CW (right) · "
        "All 10 pots wired CW = MORE",
    )

    _card(ax, 0.35, 5.75, 11.90, 0.80, accent=C_S5, fill="#FFF1F2", lw=1.4)
    ax.text(
        0.55,
        6.15,
        "30-SECOND MULTIMETER CHECK BEFORE WIRING ANY POT:\n"
        "• Full CCW: R(Pin 1 <-> Pin 2) ~ 0 Ohm, R(Pin 2 <-> Pin 3) ~ 100k  |  "
        "• Full CW: R(Pin 2 <-> Pin 3) ~ 0 Ohm, R(Pin 1 <-> Pin 2) ~ 100k\n"
        "• Erica Synths Labor 16-Slot Deck: Start with 6 pots "
        "(R1/R2 LVL, R5/R6 SEND, R9 RETURN, R10 DRIVE); add Ch 3-4 later.",
        fontsize=8.2,
        fontweight="bold",
        color=TEXT,
        va="center",
        linespacing=1.35,
    )

    _draw_pot_card(
        ax,
        0.35,
        3.08,
        5.80,
        2.45,
        "R1–R4",
        "IN 1–4 LVL",
        "A100k",
        "Audio-Taper Voltage Divider (Main Mix)",
        "GND",
        "INPUT{1..4}_LVL -> R14..17 (100k)",
        "IN{1..4} (XS1..4 Tip + R5..8 Pin 3)",
        "CCW: 0% (-inf dB) -> CW: 100% (-1x into U1A)\n"
        "Log taper gives smooth fader feel; B100k works for bench test.",
        C_S1,
    )

    _draw_pot_card(
        ax,
        6.45,
        3.08,
        5.80,
        2.45,
        "R5–R8",
        "FX 1–4 SEND",
        "A100k",
        "Pre-Fader Audio-Taper Voltage Divider",
        "GND",
        "INPUT{1..4}_SEND -> R18..21 (100k)",
        "IN{1..4} (tapped BEFORE R1..R4!)",
        "CCW: 0% -> CW: 100% (+1x net at XS6 SEND)\n"
        "Pre-fader tap: Aux Send remains active even with LVL at 0%!",
        C_S1,
    )

    _draw_pot_card(
        ax,
        0.35,
        0.38,
        5.80,
        2.45,
        "R9",
        "FX RETURN",
        "A100k",
        "Audio-Taper Voltage Divider (Aux Return)",
        "GND",
        "RETURN_FX_LVL -> R13 (100k)",
        "RETURN_FX_IN (XS7 Tip)",
        "CCW: 0% -> CW: 100% (-1x into U1A 5th input)\n"
        "Mixes external Aux FX cleanly in phase with dry channels.",
        C_S3,
    )

    _draw_pot_card(
        ax,
        6.45,
        0.38,
        5.80,
        2.45,
        "R10",
        "DRIVE",
        "B100k",
        "Linear Wet/Dry Crossfader (Same -1x Phase)",
        "DRIVE_CCW (U1A.1 / TP1)",
        "DRIVE -> U2D.12 (unity buffer)",
        "DRIVE_CW (U1D.14 / TP2, 7.67x clip)",
        "CCW: 100% clean dry -> Mid: 50/50 blend -> CW: 100% VD3/VD4\n"
        "Phase-coherent blend verified in EMIXDR1.sch & p.51 panel.",
        C_S2,
    )

    fig.savefig(OUT_DIR / "03_potentiometer_wiring_guide.png", dpi=DPI)
    plt.close(fig)


def build_04_floorplan() -> None:
    """Diagram 4: Erica Synths Labor utility strip + 830-point breadboard floorplan."""
    w, h = 13.0, 7.8
    fig, ax = _setup_fig(
        w,
        h,
        "4. Erica Synths Labor & 830-Point Breadboard Floorplan",
        "Left-to-right column zones keeping U1, U2, and U3 decoupled and tidy "
        "across the center trench",
    )

    _card(
        ax,
        0.35,
        5.55,
        12.30,
        1.18,
        title="Erica Synths mki x es.EDU Labor Utility Hookups",
        accent=C_LABOR,
        fill="#F0FDF4",
        title_fontsize=9.2,
    )
    labor_items = [
        (
            "Labor +-12V & GND",
            "Feeds top red (+12V),\nGND, bottom blue (-12V).\nShort-circuit protected!",
        ),
        ("Labor OSC (Audio)", "Set AUDIO range sine/sq\n(~200-440 Hz) -> IN 1,\nIN 2, or RETURN."),
        (
            "Labor CV (0..+10V)",
            "Sweep DC step into C11\n(1.59 Hz test) or +-10V\ninto VD_INS (Stage 5A).",
        ),
        ("Labor AMP / OUT", "Connect TP1 / XS10.\nSTART GAIN LOW!\n(Mixer outputs ~10 Vpp)."),
        (
            "16-Slot Deck + Aux",
            "Mount R1/2, R5/6, R9, R10\ninto Labor deck (or aux\nbreadboard + jumpers).",
        ),
    ]
    for idx, (ltitle, lbody) in enumerate(labor_items):
        lx = 0.52 + idx * 2.42
        _card(ax, lx, 5.66, 2.28, 0.68, accent=C_LABOR, fill="#FFFFFF", lw=1.1)
        ax.text(lx + 0.10, 6.23, ltitle, fontsize=7.8, fontweight="bold", color=C_LABOR, va="top")
        ax.text(
            lx + 0.10,
            6.04,
            lbody,
            fontsize=7.0,
            color=TEXT,
            va="top",
            linespacing=1.18,
        )

    # 830-point breadboard body
    bx, by, bw, bh = 0.35, 1.35, 12.30, 3.95
    _card(ax, bx, by, bw, bh, accent=BORDER, fill="#F8FAFC", lw=1.6)

    # Top and bottom power bus strips
    ax.add_patch(
        patches.Rectangle(
            (bx + 0.20, by + bh - 0.52),
            bw - 0.40,
            0.38,
            facecolor="#FFFFFF",
            edgecolor="#CBD5E1",
            lw=0.9,
        )
    )
    ax.plot([bx + 0.32, bx + bw - 0.32], [by + bh - 0.24, by + bh - 0.24], color=C_PWR_POS, lw=2.2)
    ax.plot([bx + 0.32, bx + bw - 0.32], [by + bh - 0.42, by + bh - 0.42], color=C_GND, lw=2.2)
    ax.text(
        bx + 0.36,
        by + bh - 0.16,
        "TOP + BUS: +12V_MIX (+12V_HP in Cols 50-63)",
        fontsize=7.5,
        fontweight="bold",
        color=C_PWR_POS,
    )
    ax.text(
        bx + 0.36,
        by + bh - 0.48,
        "TOP - BUS: GND (tie to bottom GND)",
        fontsize=7.3,
        fontweight="bold",
        color=C_GND,
        va="top",
    )

    ax.add_patch(
        patches.Rectangle(
            (bx + 0.20, by + 0.14),
            bw - 0.40,
            0.38,
            facecolor="#FFFFFF",
            edgecolor="#CBD5E1",
            lw=0.9,
        )
    )
    ax.plot([bx + 0.32, bx + bw - 0.32], [by + 0.42, by + 0.42], color=C_GND, lw=2.2)
    ax.plot([bx + 0.32, bx + bw - 0.32], [by + 0.24, by + 0.24], color=C_PWR_NEG, lw=2.2)
    ax.text(bx + 0.36, by + 0.46, "BOT - BUS: GND", fontsize=7.3, fontweight="bold", color=C_GND)
    ax.text(
        bx + 0.36,
        by + 0.16,
        "BOT + BUS: -12V_MIX (-12V_HP in Cols 50-63)",
        fontsize=7.5,
        fontweight="bold",
        color=C_PWR_NEG,
        va="top",
    )

    # Split-rail bridge callout at column 30-32
    mid_x = bx + bw * 0.50
    for ry in (by + bh - 0.33, by + 0.33):
        ax.add_patch(
            patches.Rectangle(
                (mid_x - 0.24, ry - 0.10), 0.48, 0.20, facecolor="#FEF2F2", edgecolor=C_S5, lw=1.2
            )
        )
        ax.text(
            mid_x,
            ry,
            "BRIDGE",
            ha="center",
            va="center",
            fontsize=6.0,
            fontweight="bold",
            color=C_S5,
        )

    # Center DIP trench placed in lower third of zone cards so bullets stay completely clear above
    trench_y = by + 1.05
    ax.add_patch(
        patches.Rectangle(
            (bx + 0.20, trench_y), bw - 0.40, 0.22, facecolor="#E2E8F0", edgecolor="#94A3B8", lw=0.8
        )
    )
    ax.text(
        bx + bw - 0.35,
        trench_y + 0.11,
        "CENTER IC TRENCH",
        ha="right",
        va="center",
        fontsize=7.0,
        fontweight="bold",
        color=MUTED,
    )

    # 4 Column zones
    zones = [
        (
            0.55,
            1.98,
            2.85,
            2.66,
            "COLS 1–16 · STAGE 1",
            C_S1,
            "#EFF6FF",
            "• U1 (TL074 DIP-14, Cols 8-14)\n"
            "• C5/C6 100nF at U1.4 & U1.11\n"
            "• R13-R21 (100k sum resistors)\n"
            "• U1A: R22 (100k) -> TP1\n"
            "• U1B/C: R23/25/26 -> R29 (XS6)",
        ),
        (
            3.55,
            1.98,
            2.55,
            2.66,
            "COLS 18–30 · STAGE 2",
            C_S2,
            "#FAF5FF",
            "• R24 (15k) from TP1\n"
            "• VD3 & VD4 (1N4148)\n"
            "  anti-parallel to GND\n"
            "• U1D: R27 (15k), R28 (100k)\n"
            "• R10 (DRIVE) -> U2D.12",
        ),
        (
            6.25,
            1.98,
            3.25,
            2.66,
            "COLS 32–48 · STAGES 3 & 4A",
            C_S3,
            "#F0FDFA",
            "• U2 (TL074 DIP-14, Cols 36-42)\n"
            "• C7/C8 100nF at U2.4 & U2.11\n"
            "• R31 -> XS8 | C11 (1uF) + R30 (100k)\n"
            "• R_INS_PROT (1k) + [5A: VD_INS]\n"
            "• U2A -> R_LED -> D_SIG | U2C -> XS10",
        ),
        (
            9.65,
            1.98,
            2.80,
            2.66,
            "COLS 50–63 · STAGES 4B & 5B",
            C_S4,
            "#FFF7ED",
            "• U3 (OPA1688 breakout / TL072)\n"
            "• C9/C10 100nF at U3.8 & U3.4\n"
            "• R32/R33 (10k), R35/R36 (3.3k)\n"
            "• C12/C13 (220pF), R38/39 (10R)\n"
            "• [5B: R11B/R12B + C1B/C2B]",
        ),
    ]
    for zx, zy, zw, zh, ztitle, zcol, zfill, zbody in zones:
        _card(ax, zx, zy, zw, zh, title=ztitle, accent=zcol, fill=zfill, lw=1.3, title_fontsize=8.3)
        ax.text(
            zx + 0.12,
            zy + zh - 0.44,
            zbody,
            fontsize=7.25,
            color=TEXT,
            va="top",
            linespacing=1.28,
        )

    # IC packages straddling center trench
    for icx, icw, ic_lbl, ic_col in [
        (1.90, 1.10, "U1 (TL074)", C_S1),
        (7.70, 1.10, "U2 (TL074)", C_S3),
        (10.85, 0.72, "U3 (8p)", C_S4),
    ]:
        ax.add_patch(
            FancyBboxPatch(
                (icx - icw / 2, trench_y - 0.08),
                icw,
                0.38,
                boxstyle="round,pad=0.0,rounding_size=0.04",
                facecolor="#1E293B",
                edgecolor=ic_col,
                lw=1.4,
            )
        )
        ax.text(
            icx,
            trench_y + 0.11,
            ic_lbl,
            ha="center",
            va="center",
            fontsize=6.7,
            fontweight="bold",
            color="#FFFFFF",
        )

    _card(ax, 0.35, 0.30, 12.30, 0.82, accent=C_S5, fill="#FFF1F2", lw=1.4)
    ax.text(
        0.55,
        0.71,
        "SPLIT POWER-RAIL WARNING (830-Point Breadboards): Many 830-point boards break "
        "top & bottom side buses at Cols 30–32.\n"
        "• Stages 0–4: Bridge Col 30->32 on +12V, -12V, and GND so U2 & U3 receive power! "
        "Check with DMM before power-on.\n"
        "• Stage 5B ONLY: Unbridge Col 30->32 on the +12V/-12V buses (keep GND bridged!) "
        "and span R11B/R12B (10R) across the gap + C1B/C2B.",
        fontsize=7.8,
        fontweight="bold",
        color=TEXT,
        va="center",
        linespacing=1.34,
    )

    fig.savefig(OUT_DIR / "04_labor_breadboard_floorplan.png", dpi=DPI)
    plt.close(fig)


def build_05_stage_schematics() -> None:
    """Diagram 5: Compact one-page stage-by-stage schematic cheat sheet."""
    w, h = 13.4, 8.6
    fig, ax = _setup_fig(
        w,
        h,
        "5. Output Mixer 2 Stage-by-Stage Breadboard Schematic Cheat Sheet",
        "Exact component values, IC pin numbers, pot orientations, "
        "and test points for bench reference",
    )

    # Panel 1: Stage 1 (Main Summer + Pre-Fader Aux Send)
    _card(
        ax,
        0.35,
        4.45,
        6.15,
        3.25,
        title="STAGE 1 · Inputs, 5-Ch Main Summer (U1A) & Pre-Fader Aux Send (U1B/C)",
        accent=C_S1,
        title_fontsize=8.9,
    )
    ax.text(
        0.55,
        7.05,
        "IN1..4 (XS1..4.T)\nRETURN (XS7.T)",
        fontsize=7.6,
        fontweight="bold",
        color=C_S1,
        va="center",
    )
    ax.text(
        2.05, 7.12, "R1..4, R9 (A100k)\n1=GND, 2=W, 3=IN", fontsize=7.3, color=TEXT, va="center"
    )
    ax.text(2.05, 6.62, "R13..17 = 100k", fontsize=7.4, color=TEXT, va="center")
    _arrow(ax, 1.65, 7.05, 2.00, 7.05, color=C_S1, lw=1.3)
    _arrow(ax, 3.15, 6.62, 3.60, 6.62, color=C_S1, lw=1.3)

    _draw_opamp(ax, 4.05, 6.52, "U1A", C_S1, flip_inputs=True)
    ax.text(3.70, 6.68, "2", fontsize=7.0, color=TEXT, ha="right")
    ax.text(3.70, 6.36, "3->GND", fontsize=6.8, color=C_GND, ha="right")
    ax.text(4.38, 6.58, "1", fontsize=7.0, color=TEXT)
    ax.text(
        4.05, 7.05, "R22 = 100k (2<->1)", ha="center", fontsize=7.2, fontweight="bold", color=C_S1
    )
    ax.plot([3.55, 3.55, 4.55, 4.55], [6.62, 6.92, 6.92, 6.52], color=C_S1, lw=1.1)
    _draw_tp(ax, 5.20, 6.52, "TP1 (DRIVE_CCW)", C_S1)
    _arrow(ax, 4.35, 6.52, 4.65, 6.52, color=C_S1, lw=1.4)

    # Aux Send row
    ax.text(
        0.55,
        5.30,
        "IN1..4 (pre-fader)\nR5..8 (A100k)",
        fontsize=7.3,
        fontweight="bold",
        color=C_S1,
        va="center",
    )
    ax.text(1.70, 5.30, "R18..21\n100k", fontsize=7.1, color=TEXT, va="center")
    _arrow(ax, 1.44, 5.30, 1.66, 5.30, color=C_S1, lw=1.2)
    _draw_opamp(ax, 2.75, 5.20, "U1B", C_S1, flip_inputs=True)
    ax.text(2.40, 5.35, "6", fontsize=7.0, ha="right")
    ax.text(2.40, 5.05, "5->GND", fontsize=6.7, color=C_GND, ha="right")
    ax.text(3.08, 5.26, "7", fontsize=7.0)
    ax.text(2.75, 5.72, "R23 = 100k", ha="center", fontsize=7.1, color=C_S1)
    ax.plot([2.40, 2.40, 3.10, 3.10], [5.30, 5.58, 5.58, 5.20], color=C_S1, lw=1.1)

    ax.text(3.52, 5.36, "R25\n100k", ha="center", fontsize=7.0, color=TEXT)
    _arrow(ax, 3.05, 5.20, 4.02, 5.20, color=C_S1, lw=1.2)
    _draw_opamp(ax, 4.38, 5.20, "U1C", C_S1, flip_inputs=True)
    ax.text(4.02, 5.35, "9", fontsize=7.0, ha="right")
    ax.text(4.02, 5.05, "10->GND", fontsize=6.6, color=C_GND, ha="right")
    ax.text(4.70, 5.26, "8", fontsize=7.0)
    ax.text(4.38, 5.72, "R26 = 100k", ha="center", fontsize=7.1, color=C_S1)
    ax.plot([4.03, 4.03, 4.73, 4.73], [5.30, 5.58, 5.58, 5.20], color=C_S1, lw=1.1)
    _draw_tp(ax, 5.45, 5.60, "TP_SEND (+1x)", C_S1)
    ax.text(
        5.72,
        5.05,
        "R29=470R -> XS6\n(1k -> Labor AMP\nfor Stage 1 test)",
        fontsize=7.0,
        color=C_LABOR,
        fontweight="bold",
        ha="center",
    )
    _arrow(ax, 4.68, 5.20, 5.15, 5.20, color=C_S1, lw=1.3)

    # Panel 2: Stage 2 (Overdrive, DRIVE Crossfader, U2D)
    _card(
        ax,
        6.75,
        4.45,
        6.30,
        3.25,
        title="STAGE 2 · Parallel Diode Overdrive (VD3/4, U1D), DRIVE (R10) & U2D",
        accent=C_S2,
        title_fontsize=8.9,
    )
    ax.text(6.95, 6.72, "TP1\nDRIVE_CCW", fontsize=7.4, fontweight="bold", color=C_S1, va="center")
    ax.text(8.00, 6.86, "R24 = 15k", fontsize=7.2, fontweight="bold", color=C_S2, ha="center")
    _arrow(ax, 7.65, 6.72, 8.50, 6.72, color=C_S2, lw=1.4)
    ax.text(
        8.05,
        6.02,
        "VD3 & VD4 (1N4148)\nanti-parallel to GND\n(~+-0.60V soft clip)",
        ha="center",
        va="top",
        fontsize=7.0,
        color=TEXT,
        bbox={"boxstyle": "round,pad=0.14", "facecolor": "#FAF5FF", "edgecolor": C_S2},
    )
    _arrow(ax, 8.20, 6.72, 8.20, 6.10, color=C_S2, lw=1.2)
    _draw_opamp(ax, 10.25, 6.62, "U1D", C_S2, flip_inputs=False)
    ax.text(9.88, 6.77, "12", fontsize=7.0, ha="right")
    ax.text(9.88, 6.47, "13", fontsize=7.0, ha="right")
    ax.text(10.58, 6.68, "14", fontsize=7.0)
    _arrow(ax, 8.50, 6.72, 9.95, 6.72, color=C_S2, lw=1.4)
    ax.text(
        10.25,
        5.90,
        "R28 = 100k (14<->13)\nR27 = 15k (13->GND)\nGain = 1 + 100/15 = 7.67x",
        ha="center",
        va="top",
        fontsize=7.0,
        color=C_S2,
        fontweight="bold",
    )
    _draw_tp(ax, 11.80, 6.62, "TP2 (DRIVE_CW)", C_S2)
    _arrow(ax, 10.55, 6.62, 11.12, 6.62, color=C_S2, lw=1.4)

    # R10 crossfader + U2D
    _card(ax, 7.05, 4.65, 2.75, 0.80, accent=C_S2, fill="#FAF5FF", lw=1.2)
    ax.text(
        8.42,
        5.05,
        "R10 DRIVE (B100k Crossfader)\nPin 1 = DRIVE_CCW (TP1)\nPin 3 = DRIVE_CW (TP2) | Pin 2 = W",
        ha="center",
        va="center",
        fontsize=7.2,
        fontweight="bold",
        color=TEXT,
        linespacing=1.25,
    )
    _draw_opamp(ax, 10.85, 5.05, "U2D", C_S2, flip_inputs=False)
    ax.text(10.50, 5.20, "12", fontsize=7.0, ha="right")
    ax.text(10.50, 4.90, "13<-14", fontsize=6.7, color=MUTED, ha="right")
    ax.text(11.18, 5.12, "14", fontsize=7.0)
    _arrow(ax, 9.80, 5.05, 10.55, 5.05, color=C_S2, lw=1.4)
    _draw_tp(ax, 12.25, 5.05, "TP_INS", C_S2)
    _arrow(ax, 11.15, 5.05, 11.80, 5.05, color=C_S2, lw=1.4)

    # Panel 3: Stage 3 (Insert FX, C11/R30, VD_INS, U2B, U2A/D_SIG)
    _card(
        ax,
        0.35,
        0.40,
        6.15,
        3.80,
        title="STAGE 3 & 5A · Insert FX, C11/R30 (1.59Hz), VD_INS & D_SIG LED",
        accent=C_S3,
        title_fontsize=8.9,
    )
    ax.text(
        0.55, 3.45, "TP_INS\n(U2D.14)", fontsize=7.4, fontweight="bold", color=C_S2, va="center"
    )
    ax.text(
        1.75,
        3.45,
        "R31 (470R) -> XS8 (INS OUT)\nXS9.TN normalled (0R)",
        fontsize=7.2,
        color=TEXT,
        va="center",
    )
    _arrow(ax, 1.15, 3.45, 1.68, 3.45, color=C_S3, lw=1.3)

    # Main insert path
    ax.text(0.55, 2.48, "XS9.T / TN", fontsize=7.4, fontweight="bold", color=C_S3, va="center")
    ax.text(1.85, 2.66, "C11 = 1uF film", fontsize=7.2, fontweight="bold", color=C_S3, ha="center")
    ax.text(2.58, 2.02, "R30 = 100k\nto GND\n(fc=1.59Hz)", fontsize=7.0, color=TEXT, ha="center")
    ax.text(3.32, 2.66, "R_INS_PROT\n1k", fontsize=7.0, color=TEXT, ha="center")
    _arrow(ax, 1.25, 2.48, 4.15, 2.48, color=C_S3, lw=1.4)
    ax.plot([2.58, 2.58], [2.48, 2.15], color=C_S3, lw=1.2)

    ax.text(
        3.95,
        1.85,
        "[5A] VD_INS BAT54S\n2(K)->+12V_MIX\n1(A)->-12V_MIX",
        ha="center",
        va="top",
        fontsize=6.9,
        fontweight="bold",
        color=C_S5,
        bbox={"boxstyle": "round,pad=0.14", "facecolor": "#FFF1F2", "edgecolor": C_S5},
    )
    _arrow(ax, 3.95, 2.48, 3.95, 1.92, color=C_S5, lw=1.2, ls="--")

    _draw_opamp(ax, 4.82, 2.48, "U2B", C_S3, flip_inputs=False)
    ax.text(4.48, 2.62, "5", fontsize=7.0, ha="right")
    ax.text(4.48, 2.34, "6<-7", fontsize=6.7, color=MUTED, ha="right")
    ax.text(5.15, 2.55, "7", fontsize=7.0)
    _draw_tp(ax, 5.90, 2.48, "TP_POST", C_S3)
    _arrow(ax, 5.12, 2.48, 5.45, 2.48, color=C_S3, lw=1.4)

    # U2A + D_SIG
    _draw_opamp(ax, 2.45, 0.98, "U2A", C_S3, flip_inputs=False)
    ax.text(0.55, 1.12, "POST_INS_BUF", fontsize=7.2, fontweight="bold", color=C_S3, va="center")
    ax.text(2.10, 1.12, "3", fontsize=7.0, ha="right")
    ax.text(2.10, 0.84, "2<-1", fontsize=6.7, color=MUTED, ha="right")
    ax.text(2.78, 1.05, "1", fontsize=7.0)
    _arrow(ax, 1.55, 1.12, 2.15, 1.12, color=C_S3, lw=1.3)
    ax.text(3.45, 1.15, "R_LED = 1k", ha="center", fontsize=7.2, color=TEXT)
    ax.text(
        5.15,
        0.98,
        "D_SIG (2=A, 1=K->GND)\n2x anti-parallel R/G LEDs",
        ha="center",
        va="center",
        fontsize=7.1,
        fontweight="bold",
        color=C_S3,
        bbox={"boxstyle": "round,pad=0.14", "facecolor": "#F0FDFA", "edgecolor": C_S3},
    )
    _arrow(ax, 2.75, 0.98, 4.18, 0.98, color=C_S3, lw=1.4)

    # Panel 4: Stage 4 & 5B (Line Out & Phones Out)
    _card(
        ax,
        6.75,
        0.40,
        6.30,
        3.80,
        title="STAGE 4 & 5B · Dual-Mono LINE OUT (U2C) & PHONES OUT (U3A/B)",
        accent=C_S4,
        title_fontsize=8.9,
    )

    # LINE OUT U2C
    ax.text(6.95, 3.25, "POST_INS_BUF", fontsize=7.2, fontweight="bold", color=C_S3, va="center")
    ax.text(8.18, 3.42, "R34 = 100k", fontsize=7.0, ha="center")
    _draw_opamp(ax, 9.25, 3.22, "U2C", C_S4, flip_inputs=True)
    ax.text(8.90, 3.36, "9", fontsize=7.0, ha="right")
    ax.text(8.90, 3.06, "10->GND", fontsize=6.7, color=C_GND, ha="right")
    ax.text(9.58, 3.28, "8", fontsize=7.0)
    ax.text(
        9.25,
        3.74,
        "R37=33k || C14=22pF (-0.33x, 219kHz)",
        ha="center",
        fontsize=7.1,
        fontweight="bold",
        color=C_S4,
    )
    ax.plot([8.90, 8.90, 9.60, 9.60], [3.30, 3.60, 3.60, 3.22], color=C_S4, lw=1.1)
    _arrow(ax, 7.85, 3.25, 8.95, 3.25, color=C_S4, lw=1.3)
    ax.text(
        11.45,
        3.25,
        "R40/41 (470R) -> XS10 (T/R)\nTS-safe (+0.33x net)",
        ha="center",
        va="center",
        fontsize=7.2,
        fontweight="bold",
        color=TEXT,
        bbox={"boxstyle": "round,pad=0.14", "facecolor": "#FFF7ED", "edgecolor": C_S4},
    )
    _arrow(ax, 9.55, 3.22, 10.28, 3.22, color=C_S4, lw=1.4)

    # PHONES OUT U3B & U3A
    ax.text(6.95, 1.85, "POST_INS_BUF", fontsize=7.2, fontweight="bold", color=C_S3, va="center")
    ax.text(8.18, 2.02, "R32=10k (Tip)\nR33=10k (Ring)", fontsize=6.9, ha="center")
    _draw_opamp(ax, 9.25, 1.80, "U3A/B", C_S4, flip_inputs=True)
    ax.text(8.90, 1.94, "6/2", fontsize=6.8, ha="right")
    ax.text(8.90, 1.64, "5/3->GND", fontsize=6.6, color=C_GND, ha="right")
    ax.text(9.58, 1.86, "7/1", fontsize=6.8)
    ax.text(
        9.25,
        2.34,
        "R35/36=3.3k || C12/13=220pF (219kHz)",
        ha="center",
        fontsize=7.0,
        fontweight="bold",
        color=C_S4,
    )
    ax.plot([8.90, 8.90, 9.60, 9.60], [1.88, 2.18, 2.18, 1.80], color=C_S4, lw=1.1)
    _arrow(ax, 7.85, 1.85, 8.95, 1.85, color=C_S4, lw=1.3)
    ax.text(
        11.45,
        1.80,
        "R38/39 (10R) -> XS5 (T/R)\nNO mono-TS plug in XS5!",
        ha="center",
        va="center",
        fontsize=7.2,
        fontweight="bold",
        color=TEXT,
        bbox={"boxstyle": "round,pad=0.14", "facecolor": "#FFF7ED", "edgecolor": C_S4},
    )
    _arrow(ax, 9.55, 1.80, 10.28, 1.80, color=C_S4, lw=1.4)

    _card(ax, 6.95, 0.56, 5.90, 0.72, accent=C_S5, fill="#FFF1F2", lw=1.2)
    ax.text(
        9.90,
        0.92,
        "[STAGE 5B] Split +-12V_HP Filter: U3 pins 8 & 4 fed via R11B/R12B (10R) + C1B/C2B (47uF)\n"
        "instead of shared +-12V_MIX -> keeps U1/U2 free of 32R sub-bass rail sag!",
        ha="center",
        va="center",
        fontsize=7.2,
        fontweight="bold",
        color=TEXT,
        linespacing=1.28,
    )

    fig.savefig(OUT_DIR / "05_stage_by_stage_schematics.png", dpi=DPI)
    plt.close(fig)


def _solve_diode_clip(v_in: np.ndarray, r_series: float = 15000.0) -> np.ndarray:
    """Solve R24 (15k) + anti-parallel 1N4148 Shockley clipping voltage numerically."""
    i_s = 2.52e-9
    n_vt = 1.752 * 0.02585
    v_clip = np.zeros_like(v_in)
    for idx, vin in enumerate(v_in):
        if abs(vin) < 1e-6:
            continue
        sgn = np.sign(vin)
        mag = abs(vin)
        lo, hi = 0.0, min(mag, 0.95)
        for _ in range(40):
            mid = 0.5 * (lo + hi)
            i_d = i_s * (np.exp(mid / n_vt) - np.exp(-mid / n_vt))
            f_val = mid + r_series * i_d - mag
            if f_val > 0.0:
                hi = mid
            else:
                lo = mid
        v_clip[idx] = sgn * 0.5 * (lo + hi)
    return v_clip


def build_06_waveforms() -> None:
    """Diagram 6: Computed waveforms, AC/HF frequency response & Stage 5A/5B audit curves."""
    fig = plt.figure(figsize=(13.2, 8.6), dpi=DPI, facecolor=BG)

    hdr_ax = fig.add_axes((0.0, 0.90, 1.0, 0.10), facecolor="#0F172A")
    hdr_ax.set_xlim(0.0, 1.0)
    hdr_ax.set_ylim(0.0, 1.0)
    hdr_ax.add_patch(patches.Rectangle((0.0, 0.0), 1.0, 1.0, facecolor="#0F172A", lw=0))
    hdr_ax.axis("off")
    fig.text(
        0.028,
        0.96,
        "6. Expected Waveforms, Filter Curves & Stage 5A/5B Audit Verification",
        color="#FFFFFF",
        fontsize=15.0,
        fontweight="bold",
        va="center",
        family="DejaVu Sans",
    )
    fig.text(
        0.028,
        0.925,
        "Computed directly from Output Mixer 2 component equations "
        "(1N4148 Shockley, 1.59 Hz / 219.2 kHz filters, BAT54S & 32R rail sag)",
        color="#CBD5E1",
        fontsize=9.5,
        va="center",
        family="DejaVu Sans",
    )
    fig.text(
        0.972,
        0.942,
        "Konstruct-8 Rebuild · Output Mixer 2",
        color="#94A3B8",
        fontsize=9.3,
        ha="right",
        va="center",
        family="DejaVu Sans",
    )

    # Panel A: Parallel Diode Overdrive & Crossfade
    ax1 = fig.add_axes((0.065, 0.53, 0.40, 0.31), facecolor=CARD_BG)
    t_ms = np.linspace(0.0, 2.0, 800)
    v_tp1 = -5.0 * np.sin(2.0 * np.pi * 1.0 * t_ms)
    v_clip = _solve_diode_clip(v_tp1, r_series=15000.0)
    v_tp2 = np.clip(v_clip * (1.0 + 100.0 / 15.0), -11.4, 11.4)
    v_mid = 0.5 * v_tp1 + 0.5 * v_tp2

    ax1.axhline(0.0, color="#CBD5E1", lw=0.8)
    ax1.plot(t_ms, v_tp1, color=C_S1, lw=1.8, label="TP1 DRIVE_CCW (+-5.0 V dry, -1x)")
    ax1.plot(t_ms, v_mid, color=C_S3, lw=1.6, ls="--", label="TP_INS DRIVE 50% (in-phase blend)")
    ax1.plot(t_ms, v_tp2, color=C_S2, lw=2.0, label="TP2 DRIVE_CW (7.67x VD3/4 soft-clip)")
    ax1.set_title(
        "A. Stage 2 Overdrive & DRIVE Crossfader (1 kHz, +-5 V In)",
        fontsize=9.8,
        fontweight="bold",
        color=TEXT,
        pad=7,
    )
    ax1.set_xlabel("Time (ms)", fontsize=8.4, color=MUTED)
    ax1.set_ylabel("Voltage (V)", fontsize=8.4, color=MUTED)
    ax1.set_ylim(-6.8, 7.6)
    ax1.grid(True, color="#E2E8F0", lw=0.6)
    ax1.tick_params(labelsize=7.8)
    ax1.legend(loc="upper right", fontsize=7.0, framealpha=0.95)
    ax1.text(
        0.04,
        -5.9,
        "Same -1x phase at TP1 & TP2 -> zero mid-sweep cancellation!",
        fontsize=7.3,
        color=C_S2,
        fontweight="bold",
        bbox={"boxstyle": "round,pad=0.2", "facecolor": "#FAF5FF", "edgecolor": C_S2},
    )

    # Panel B: Passband & AC-Coupling Frequency Response
    ax2 = fig.add_axes((0.56, 0.53, 0.40, 0.31), facecolor=CARD_BG)
    freqs = np.logspace(-1, 6, 800)
    s = 1j * 2.0 * np.pi * freqs
    h_hpf = (s * 0.1) / (1.0 + s * 0.1)  # C11=1uF, R30=100k -> tau = 0.1s (1.59 Hz)
    h_lpf = 1.0 / (1.0 + s * (33e3 * 22e-12))  # 219.2 kHz pole
    mag_db = 20.0 * np.log10(np.abs(h_hpf * h_lpf))
    gain_out_db = 20.0 * np.log10(0.33 * np.abs(h_hpf * h_lpf))

    ax2.semilogx(freqs, mag_db, color=C_S3, lw=2.0, label="POST_INS_BUF (0 dB passband)")
    ax2.semilogx(
        freqs, gain_out_db, color=C_S4, lw=1.9, ls="--", label="LINE / PHONES (-9.63 dB = 0.33x)"
    )
    ax2.axvline(1.5915, color=C_S3, lw=1.0, ls=":")
    ax2.axvline(219200.0, color=C_S4, lw=1.0, ls=":")
    ax2.text(2.1, -18.5, "C11/R30\nfc = 1.59 Hz", fontsize=7.3, fontweight="bold", color=C_S3)
    ax2.text(
        170000.0,
        -18.5,
        "C12-14\nfp = 219 kHz",
        ha="right",
        fontsize=7.3,
        fontweight="bold",
        color=C_S4,
    )
    ax2.axvspan(20.0, 20000.0, color="#F0FDF4", alpha=0.6)
    ax2.text(
        630.0,
        1.5,
        "20 Hz–20 kHz Audio Band (flat)",
        ha="center",
        fontsize=7.4,
        fontweight="bold",
        color=C_LABOR,
    )
    ax2.set_title(
        "B. Stage 3/4 Frequency Response (C11/R30 HPF & C12–14 LPF)",
        fontsize=9.8,
        fontweight="bold",
        color=TEXT,
        pad=7,
    )
    ax2.set_xlabel("Frequency (Hz)", fontsize=8.4, color=MUTED)
    ax2.set_ylabel("Magnitude (dB)", fontsize=8.4, color=MUTED)
    ax2.set_ylim(-24.0, 4.0)
    ax2.grid(True, which="both", color="#E2E8F0", lw=0.6)
    ax2.tick_params(labelsize=7.8)
    ax2.legend(loc="lower center", fontsize=7.2, framealpha=0.95)

    # Panel C: Stage 5A Audit — VD_INS Bipolar Clamp & Warm Leakage
    ax3 = fig.add_axes((0.065, 0.10, 0.40, 0.31), facecolor=CARD_BG)
    t_5a = np.linspace(0.0, 2.0, 600)
    v_in_10 = 10.0 * np.sin(2.0 * np.pi * 1.0 * t_5a)
    v_ok = v_in_10.copy()  # +-10V passes cleanly inside +-11.6V BAT54S rails
    v_bad_gnd = np.maximum(v_in_10, -0.32)  # Miswired Pin 1=GND clips negative half!

    ax3.axhline(0.0, color="#CBD5E1", lw=0.8)
    ax3.plot(t_5a, v_ok, color=C_LABOR, lw=2.0, label="Correct (+-12V_MIX): +-10V passes clean")
    ax3.plot(
        t_5a, v_bad_gnd, color=C_S5, lw=1.9, ls="--", label="WRONG (Pin 1=GND): -0.3V hard clip!"
    )
    ax3.set_title(
        "C. Stage 5A Audit: VD_INS (BAT54S) Polarity & Warm Leakage",
        fontsize=9.8,
        fontweight="bold",
        color=TEXT,
        pad=7,
    )
    ax3.set_xlabel("Time (ms)", fontsize=8.4, color=MUTED)
    ax3.set_ylabel("TP_POST Voltage (V)", fontsize=8.4, color=MUTED)
    ax3.set_ylim(-11.8, 12.2)
    ax3.grid(True, color="#E2E8F0", lw=0.6)
    ax3.tick_params(labelsize=7.8)
    ax3.legend(loc="upper right", fontsize=7.1, framealpha=0.95)
    ax3.text(
        0.80,
        -7.8,
        "Warm I_R check (50-60C):\n1-3 uA mismatch across 101k\n"
        "= ~100-300 mV DC at TP_POST\n(1N4148 < 5 mV control)",
        fontsize=7.1,
        color=TEXT,
        bbox={"boxstyle": "round,pad=0.22", "facecolor": "#FFF1F2", "edgecolor": C_S5},
    )

    # Panel D: Stage 5B Audit — Split +-12V_HP vs Shared Rail Sag under 32R Phones
    ax4 = fig.add_axes((0.56, 0.10, 0.40, 0.31), facecolor=CARD_BG)
    t_ms_50 = np.linspace(0.0, 40.0, 1200)
    # 50 Hz kick-bass sine driving 32R dual-mono headphones (+-5V in -> +-1.65V out -> 78.6mA pk)
    v_hp_drv = 1.65 * np.sin(2.0 * np.pi * 0.05 * t_ms_50)
    i_load_pos = np.maximum(v_hp_drv, 0.0) / 42.0 * 2.0  # dual-mono 10R + 32R = 42R/ch
    # RC filter tau = 10R * 47uF = 0.47ms (fast compared to 20ms 50Hz period)
    i_shared = 0.020 + i_load_pos
    v_rail_shared = (
        12.0 - (0.28 + 0.025 * np.log(np.maximum(i_shared, 1e-3) / 0.02)) - 10.0 * i_shared
    )
    v_rail_split_mix = np.full_like(t_ms_50, 12.0 - 0.28 - 10.0 * 0.008)
    i_hp_only = 0.0032 + i_load_pos
    v_rail_split_hp = 12.0 - 0.30 - 10.0 * i_hp_only

    ax4.plot(
        t_ms_50,
        v_rail_split_mix,
        color=C_LABOR,
        lw=2.2,
        label="+12V_MIX (Split R11/C1): ~+11.64 V steady",
    )
    ax4.plot(
        t_ms_50,
        v_rail_split_hp,
        color=C_S4,
        lw=1.7,
        ls=":",
        label="+12V_HP (R11B/C1B absorbs 32R peaks)",
    )
    ax4.plot(
        t_ms_50,
        v_rail_shared,
        color=C_S5,
        lw=1.9,
        ls="--",
        label="Shared Rail (no split): ~1.0 V sub-bass sag",
    )
    ax4.set_title(
        "D. Stage 5B Audit: Split +-12V_HP vs. Shared Rail (50 Hz, 32R Phones)",
        fontsize=9.8,
        fontweight="bold",
        color=TEXT,
        pad=7,
    )
    ax4.set_xlabel("Time (ms)", fontsize=8.4, color=MUTED)
    ax4.set_ylabel("+12V Rail Voltage (V)", fontsize=8.4, color=MUTED)
    ax4.set_ylim(10.3, 12.05)
    ax4.grid(True, color="#E2E8F0", lw=0.6)
    ax4.tick_params(labelsize=7.8)
    ax4.legend(loc="lower right", fontsize=7.0, framealpha=0.95)
    ax4.text(
        1.5,
        10.42,
        "Split R11B/C1B isolates U1/U2\n(LINE & SEND) from 32R rail droop",
        fontsize=7.2,
        fontweight="bold",
        color=C_LABOR,
        bbox={"boxstyle": "round,pad=0.2", "facecolor": "#F0FDF4", "edgecolor": C_LABOR},
    )

    fig.savefig(OUT_DIR / "06_expected_waveforms_and_audit_ab.png", dpi=DPI)
    plt.close(fig)


def main() -> None:
    """Generate all 6 Output Mixer 2 breadboard verification diagrams."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    build_01_roadmap()
    build_02_pinouts()
    build_03_pots()
    build_04_floorplan()
    build_05_stage_schematics()
    build_06_waveforms()
    print(f"Generated 6 diagrams in {OUT_DIR}")


if __name__ == "__main__":
    main()

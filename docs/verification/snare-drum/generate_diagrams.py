"""Generate bench verification diagrams for the Konstruct-8 Snare Drum breadboard build."""

from __future__ import annotations

from pathlib import Path

import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT_DIR = Path(__file__).resolve().parent / "images"
DPI = 200

# Color palette (matches Kick Drum verification docs)
BG = "#FAFBFD"
CARD_BG = "#FFFFFF"
BORDER = "#CBD5E1"
TEXT = "#0F172A"
MUTED = "#475569"

C_PWR_POS = "#DC2626"  # +12V red
C_PWR_NEG = "#0284C7"  # -12V blue
C_GND = "#334155"  # GND dark slate
C_S1 = "#1D4ED8"  # Stage 1 Body Resonator & Decay (blue)
C_S2 = "#7C3AED"  # Stage 2 Trigger & Accent (purple)
C_S3 = "#0F766E"  # Stage 3 Attack Env & Tune CV (teal)
C_S4 = "#C2410C"  # Stage 4 Noise, VCA, HPF & Mixer (amber/orange)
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
        "Konstruct-8 Rebuild · Snare Drum",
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


def build_01_roadmap() -> None:
    """Diagram 1: Verification roadmap, dual-path signal flow, and breadboard scope."""
    w, h = 12.2, 7.5
    fig, ax = _setup_fig(
        w,
        h,
        "1. Snare Drum Verification Roadmap & Breadboard Signal Flow",
        "Incremental bring-up on Erica Synths EDU Labor: 2x TL074, dual synthesis paths, "
        "and 3 pre-fab audit experiments",
    )

    phases = [
        (
            0.35,
            "PHASE 1: Core Breadboard (Stages 0-4)",
            C_S1,
            "Verify +-12V rails, U1 & U2 (2x TL074), 6 BJTs,\n"
            "bridged-T body, avalanche noise + VCA + HPF,\n"
            "SW1 (TRIG), 5 pots (R1-R5) + RV_NOISE trim.",
        ),
        (
            4.28,
            "PHASE 2: Audit A/B Experiments (Stage 5)",
            C_S5,
            "5A: Measure C_LED (1uF, 0R) droop & dim unacc LED.\n"
            "5B: Test R46 (+12V) -> VT5 V_EBO idle hiss bleed.\n"
            "5C: Test +10-12V ACC VT1/VT3 leak vs VD13/VD14.",
        ),
        (
            8.21,
            "PHASE 3: Post-Fab PCB Bench Bring-Up",
            C_LABOR,
            "Run Snare Drum Design Spec Bench Checks #1-#6\n"
            "via RH-5001 loops (TP_P12/N12, TP1-TP7),\n"
            "dial RV_NOISE at TP4, verify SW1 cap stack fit.",
        ),
    ]
    for px, ptitle, pcol, pbody in phases:
        _card(
            ax,
            px,
            5.38,
            3.64,
            1.12,
            title=ptitle,
            accent=pcol,
            fill="#FFFFFF",
            title_fontsize=9.1,
        )
        ax.text(px + 0.14, 5.77, pbody, color=TEXT, fontsize=8.1, va="center", linespacing=1.35)
    _arrow(ax, 4.01, 5.94, 4.26, 5.94, color=MUTED, lw=2.0)
    _arrow(ax, 7.94, 5.94, 8.19, 5.94, color=MUTED, lw=2.0)

    _card(
        ax,
        0.35,
        0.32,
        11.50,
        4.86,
        title="Signal Flow & Breadboard Scope (Stages 1 -> 4 + Stage 5 Audit Experiments)",
        accent="#334155",
        fill="#F8FAFC",
    )

    _card(
        ax,
        0.55,
        3.15,
        2.20,
        1.50,
        title="Labor Utilities",
        accent=C_LABOR,
        fill="#F0FDF4",
        title_fontsize=9.1,
    )
    ax.text(
        0.67,
        3.73,
        "• +-12V / GND -> Rails\n"
        "• OSC (LFO Sq) -> TRIG\n"
        "• CV (0..+5V) -> ACC / TUNE\n"
        "• AMP / OUT -> Monitor",
        color=TEXT,
        fontsize=8.1,
        va="center",
        linespacing=1.45,
    )

    _card(
        ax,
        0.55,
        0.52,
        2.20,
        2.42,
        title="Omitted / Deferred",
        accent=C_OMIT,
        fill="#F1F5F9",
        dashed=True,
        title_fontsize=9.1,
    )
    ax.text(
        0.67,
        1.56,
        "• J_PWR, VD1/2, R9/10, C8/9\n"
        "  (Handled by Labor PSU)\n"
        "• VD4, VD6, VD_TCV (BAT54S)\n"
        "  (Safe w/ 0-10V Labor CV)\n"
        "• U2B / D_TRIG -> Stage 5A\n"
        "• R46 (+12V) -> Stage 5B\n"
        "• VD13/14 V_EBO -> Stage 5C",
        color=MUTED,
        fontsize=7.8,
        va="center",
        linespacing=1.34,
    )

    _card(
        ax,
        3.08,
        2.82,
        2.62,
        1.83,
        title="Stage 2: Trigger & Accent",
        accent=C_S2,
        fill="#FAF5FF",
        title_fontsize=9.1,
    )
    ax.text(
        3.20,
        3.56,
        "• C1/R7/VD3 + U2A Comp\n"
        "• SW1 Manual TRIG OR\n"
        "  (R43/R44/C1B/VD10/11)\n"
        "• R45 (+12V ACC normal)\n"
        "• VT1 (BC558B) + VT3 (BC548B)\n"
        "• TPs: TP1 (U2.1), TP5 (VT3.E)",
        color=TEXT,
        fontsize=7.9,
        va="center",
        linespacing=1.32,
    )

    _card(
        ax,
        3.08,
        0.52,
        2.62,
        1.98,
        title="Stage 3: Attack & Tune CV",
        accent=C_S3,
        fill="#F0FDFA",
        title_fontsize=9.1,
    )
    ax.text(
        3.20,
        1.34,
        "• VD8 + R33 + R2 (ATTACK B5k)\n"
        "• C18 (470nF) + R32 (27k)\n"
        "• R4 (TUNE CV) -> R36 -> U1D\n"
        "  (U1D.14 sinks C18 discharge!)\n"
        "• R31 (47k) -> VT6.B (BC548B)\n"
        "• VT6.C -> TUNE_NODE chirp",
        color=TEXT,
        fontsize=7.85,
        va="center",
        linespacing=1.32,
    )

    _card(
        ax,
        6.04,
        0.52,
        2.72,
        1.98,
        title="Stage 1: Body & Decay (First!)",
        accent=C_S1,
        fill="#EFF6FF",
        title_fontsize=9.1,
    )
    ax.text(
        6.16,
        1.34,
        "• U2C Bridged-T (33nF x2,\n"
        "  R22=910k, R24=330R, R25=470R)\n"
        "• R1 (TUNE B1k): 119-179 Hz\n"
        "• U2D Decay Loop (R28/R30 47k,\n"
        "  R3 DECAY B250k, R23 470k)\n"
        "• TPs: TP2 (U2.8), TP3 (U2.14)",
        color=TEXT,
        fontsize=7.85,
        va="center",
        linespacing=1.32,
    )

    _card(
        ax,
        6.04,
        2.82,
        2.72,
        1.83,
        title="Stage 4A/4B: Noise, VCA, HPF",
        accent=C_S4,
        fill="#FFF7ED",
        title_fontsize=9.1,
    )
    ax.text(
        6.16,
        3.56,
        "• VT2_THT Avalanche (C=NC!)\n"
        "• C10 -> U1A + RV_NOISE (TP4)\n"
        "• VD5 + C14 (TP6) + VT5 + R5\n"
        "• C12 + VT4 + VD7 Swing VCA\n"
        "• U1B Sallen-Key HPF (3.39kHz)\n"
        "  -> TP7 (0V DC) -> C20",
        color=TEXT,
        fontsize=7.85,
        va="center",
        linespacing=1.32,
    )

    _card(
        ax,
        9.10,
        2.82,
        2.55,
        1.83,
        title="Stage 4C: Mixer & Output",
        accent=C_S4,
        fill="#FFF7ED",
        title_fontsize=9.1,
    )
    ax.text(
        9.22,
        3.56,
        "• U1C Inverting Mixer:\n"
        "  - Noise via R39 10k (-3.3x)\n"
        "  - Body via R40 100k (-0.33x)\n"
        "  - R41 33k feedback\n"
        "• R42 (1k) -> AUDIO_OUT\n"
        "• ~10 Vpp -> Labor AMP (LOW!)",
        color=TEXT,
        fontsize=7.9,
        va="center",
        linespacing=1.32,
    )

    _card(
        ax,
        9.10,
        0.52,
        2.55,
        1.98,
        title="Stage 5: Audit Experiments",
        accent=C_S5,
        fill="#FFF1F2",
        dashed=True,
        title_fontsize=9.1,
    )
    ax.text(
        9.22,
        1.34,
        "• 5A (U2B LED): C_LED=1uF load\n"
        "  vs 2.2k + 100nF/330k + ~3.8x\n"
        "• 5B (VT5): R46 +12V V_EBO\n"
        "  hiss bleed vs blocking diode\n"
        "• 5C (VT1/VT3): +10-12V ACC\n"
        "  leak vs VD13/VD14 protection",
        color=C_S5,
        fontsize=7.85,
        va="center",
        linespacing=1.34,
    )

    # Clean non-crossing arrows through the gutters
    _arrow(ax, 2.77, 3.85, 3.06, 3.85, color=C_LABOR, lw=1.8)
    _arrow(ax, 4.39, 2.80, 4.39, 2.52, color=C_S2, lw=1.7)
    _arrow(ax, 5.72, 3.70, 6.02, 3.70, color=C_S2, lw=1.7)
    _arrow(ax, 5.72, 3.25, 6.02, 2.20, color=C_S2, lw=1.6)
    _arrow(ax, 5.72, 1.48, 6.02, 1.48, color=C_S3, lw=1.7)
    _arrow(ax, 8.78, 3.75, 9.08, 3.75, color=C_S4, lw=1.8)
    _arrow(ax, 8.78, 2.22, 9.08, 3.12, color=C_S1, lw=1.7)
    # Routed through horizontal gutter (y=2.66) from Stage 2 -> Stage 5
    ax.plot([5.72, 5.88, 8.92], [2.95, 2.66, 2.66], color=C_S5, lw=1.4, ls="--")
    _arrow(ax, 8.92, 2.66, 9.10, 2.15, color=C_S5, lw=1.4, ls="--")

    fig.savefig(OUT_DIR / "01_verification_roadmap_and_signal_flow.png", dpi=DPI)
    plt.close(fig)


def build_02_pinouts() -> None:
    """Diagram 2: Dual TL074 DIP-14 pinout cards, BJT CBE warning, VT2 avalanche, diodes."""
    w, h = 12.6, 7.6
    fig, ax = _setup_fig(
        w,
        h,
        "2. Component Pinouts Card (2x TL074, BJTs, VT2 & Diodes)",
        "Verify U1 vs U2 TL074 pins, BC548B/558B vs 2N3904/3906 pinout, "
        "and VD7 polarity before power-on",
    )

    def _draw_tl074_card(
        cx: float,
        cy: float,
        cw: float,
        ch: float,
        title: str,
        accent: str,
        left_pins: list[tuple[int, str, str]],
        right_pins: list[tuple[int, str, str]],
        footer: str,
    ) -> None:
        _card(ax, cx, cy, cw, ch, title=title, accent=accent, title_fontsize=8.9)
        ic_w = 0.78
        ic_x = cx + cw * 0.50 - ic_w / 2.0
        ic_y = cy + 1.08
        ic_h = 3.72
        ax.add_patch(
            patches.Rectangle(
                (ic_x, ic_y), ic_w, ic_h, facecolor="#1E293B", edgecolor="#0F172A", lw=1.6
            )
        )
        ax.add_patch(
            patches.Arc(
                (ic_x + ic_w / 2, ic_y + ic_h),
                0.32,
                0.22,
                angle=0,
                theta1=180,
                theta2=360,
                color="#94A3B8",
                lw=2.0,
            )
        )
        ax.text(
            ic_x + ic_w / 2,
            ic_y + ic_h * 0.72,
            f"{title.split()[0]}\nTL074",
            color="#E2E8F0",
            fontsize=7.6,
            fontweight="bold",
            ha="center",
            va="center",
        )
        y_top = ic_y + ic_h - 0.30
        dy = 0.51
        for i, (pnum, plabel, pcol) in enumerate(left_pins):
            py = y_top - i * dy
            ax.add_patch(
                patches.Rectangle(
                    (ic_x - 0.16, py - 0.10), 0.16, 0.20, facecolor="#CBD5E1", edgecolor="#334155"
                )
            )
            ax.text(
                ic_x + 0.08,
                py,
                str(pnum),
                color="#FFFFFF",
                fontsize=7.6,
                fontweight="bold",
                ha="left",
                va="center",
            )
            ax.text(
                ic_x - 0.21,
                py,
                plabel,
                color=pcol,
                fontsize=7.0,
                fontweight="bold",
                ha="right",
                va="center",
            )
        for i, (pnum, plabel, pcol) in enumerate(right_pins):
            py = y_top - i * dy
            ax.add_patch(
                patches.Rectangle(
                    (ic_x + ic_w, py - 0.10), 0.16, 0.20, facecolor="#CBD5E1", edgecolor="#334155"
                )
            )
            ax.text(
                ic_x + ic_w - 0.08,
                py,
                str(pnum),
                color="#FFFFFF",
                fontsize=7.6,
                fontweight="bold",
                ha="right",
                va="center",
            )
            ax.text(
                ic_x + ic_w + 0.21,
                py,
                plabel,
                color=pcol,
                fontsize=7.0,
                fontweight="bold",
                ha="left",
                va="center",
            )
        ax.text(
            cx + cw / 2,
            cy + 0.50,
            footer,
            color=MUTED,
            fontsize=6.9,
            ha="center",
            va="center",
            linespacing=1.28,
            bbox={"boxstyle": "round,pad=0.16", "facecolor": "#F1F5F9", "edgecolor": BORDER},
        )

    u1_left = [
        (1, "NOISE_AMP (TP4)", C_S4),
        (2, "NOISE_FB [1IN-]", C_S4),
        (3, "NOISE_IN [1IN+]", C_S4),
        (4, "+12V + C2 100nF", C_PWR_POS),
        (5, "HP_IN [2IN+]", C_S4),
        (6, "HPF_OUT [2IN-]", C_S4),
        (7, "HPF_OUT (TP7)", C_S4),
    ]
    u1_right = [
        (14, "TUNE_CV_OUT [4OUT]", C_S3),
        (13, "TUNE_CV_INV [4IN-]", C_S3),
        (12, "TUNE_CV_IN [4IN+]", C_S3),
        (11, "-12V + C3 100nF", C_PWR_NEG),
        (10, "GND [3IN+]", C_GND),
        (9, "MIX_SUM [3IN-]", C_S4),
        (8, "MIX_OUT [3OUT]", C_S4),
    ]
    _draw_tl074_card(
        0.35,
        0.35,
        4.00,
        6.10,
        "U1 (TL074) — Clean Audio & CV",
        C_S4,
        u1_left,
        u1_right,
        "Stage 1 Note: Park U1A-D as buffers!\n"
        "Unwire U1D BEFORE Stage 3 (sinks C18).\n"
        "Unwire U1A/B/C BEFORE Stage 4.",
    )

    u2_left = [
        (1, "TRIG_COMP (TP1)", C_S2),
        (2, "TRIG_THRESH ~2.98V", C_S2),
        (3, "TRIG_DIFF [1IN+]", C_S2),
        (4, "+12V + C4 100nF", C_PWR_POS),
        (5, "LED_ENV [Stg 5A]", C_S5),
        (6, "LED_FB [Stg 5A]", C_S5),
        (7, "LED_DRV [Stg 5A]", C_S5),
    ]
    u2_right = [
        (14, "DECAY_FB (TP3)", C_S1),
        (13, "DECAY_INV [4IN-]", C_S1),
        (12, "GND [4IN+]", C_GND),
        (11, "-12V + C5 100nF", C_PWR_NEG),
        (10, "BODY_TRIG [3IN+]", C_S1),
        (9, "BODY_INV [3IN-]", C_S1),
        (8, "BODY_OUT (TP2)", C_S1),
    ]
    _draw_tl074_card(
        4.48,
        0.35,
        4.00,
        6.10,
        "U2 (TL074) — Trig, LED & Body",
        C_S1,
        u2_left,
        u2_right,
        "Stage 1 Note: Park U2A (3->GND, 2->1)\n"
        "& U2B (5->GND, 6->7) until Stage 2 / 5A.\n"
        "3x TL072: DA1=U1A/C, DA2=U2D/U1D, DA3=U2A/C",
    )

    # Panel C: BJTs & VT2 Avalanche
    _card(
        ax,
        8.62,
        3.32,
        3.63,
        3.13,
        title="BJTs (TO-92) — Flat Face Toward You",
        accent=C_S3,
        title_fontsize=8.8,
    )
    for bx, name, role, col in [
        (8.78, "BC548B (NPN)", "VT2*, VT3, VT4, VT6", C_S3),
        (10.56, "BC558B (PNP)", "VT1, VT5", C_S2),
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
            5.65,
            f"{name}\n{role}",
            color=col,
            fontsize=7.5,
            fontweight="bold",
            ha="center",
            va="center",
            linespacing=1.22,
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
        "*VT2 AVALANCHE NOISE: C (pin 1) = NC!\n"
        "  B (pin 2) -> GND | E (pin 3) -> R15 100k & C10\n"
        "WARNING: 2N3904/2N3906 are REVERSED (1:E, 2:B, 3:C)!",
        color=C_S5,
        fontsize=6.9,
        fontweight="bold",
        ha="center",
        va="center",
        linespacing=1.32,
        bbox={"boxstyle": "round,pad=0.16", "facecolor": "#FFF1F2", "edgecolor": C_S5, "lw": 1.1},
    )

    # Panel D: Diodes, Caps, LED & Switch
    _card(
        ax,
        8.62,
        0.35,
        3.63,
        2.80,
        title="Diodes, Film/Elec Caps, LED & SW1",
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
        "1N4148 (VD3, VD5, VD7-11)\nCheck VD7: K -> VT4.C!",
        color=TEXT,
        fontsize=7.3,
        va="center",
    )

    ax.text(
        8.76,
        1.38,
        "• 47uF/35V Elec (opt): Long=(+), Stripe=(-)\n"
        "• C10 (1uF), C11-13 (33nF), C14/C18 (470nF),\n"
        "  C17/C19 (1nF), C15/C16 (2.2nF): Non-polar\n"
        "• D_TRIG 3mm LED (5A): Long=A, Flat=K\n"
        "• SW1 (tact): Verify NO legs with DMM",
        color=TEXT,
        fontsize=7.1,
        va="center",
        linespacing=1.42,
        bbox={"boxstyle": "round,pad=0.14", "facecolor": "#FFF7ED", "edgecolor": C_S4, "lw": 0.9},
    )

    fig.savefig(OUT_DIR / "02_component_pinouts_card.png", dpi=DPI)
    plt.close(fig)


def build_03_pots() -> None:
    """Diagram 3: Exact pin-by-pin potentiometer wiring guide for R1-R5 + RV_NOISE."""
    w, h = 12.6, 7.8
    fig, ax = _setup_fig(
        w,
        h,
        "3. Potentiometer & Trimmer Wiring Guide (R1-R5 + RV_NOISE · CW = MORE)",
        "Shaft facing you, pins pointing down: Pin 1 = Left (CCW), Pin 2 = Center (Wiper), "
        "Pin 3 = Right (CW)",
    )

    _card(ax, 0.35, 5.75, 11.90, 1.05, accent="#334155", fill="#F8FAFC")
    cx, cy = 1.25, 6.26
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
        6.27,
        "PRE-WIRING MULTIMETER CHECK (Labor pot daughterboards & loose pots):\n"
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
            "R1 · TUNE (B1k)",
            C_S1,
            "Stage 1",
            "1+2 TIED (R drops CW)",
            "Pin 1+2: TUNE_BOT (R25 470R->GND)\nPin 3: TUNE_NODE (R24 330R, VT6.C)",
            "CCW: 1k (~119 Hz low body)\nCW: 0R (~179 Hz high body)",
        ),
        (
            "R3 · DECAY (B250k)",
            C_S1,
            "Stage 1",
            "2+3 TIED (R grows CW)",
            "Pin 1: DECAY_FB_OUT (U2.14)\nPin 2+3: DECAY_INV_IN (U2.13)",
            "CCW: 0R (tight short thump)\nCW: 250k || 47k (long sustain)",
        ),
        (
            "R2 · ATTACK (B5k)",
            C_S3,
            "Stage 3",
            "1+2 TIED (R drops CW)",
            "Pin 1+2: ATTACK_ENV (C18, R32)\nPin 3: ATTACK_POT_CW (R33 1k)",
            "CCW: 5k (tau=2.8ms gentle)\nCW: 0R (tau=0.47ms sharp snap)",
        ),
        (
            "R4 · TUNE CV (B100k)",
            C_S3,
            "Stage 3",
            "VOLTAGE DIVIDER",
            "Pin 1: GND\nPin 2: R36 (1k) -> U1.12\nPin 3: TUNE_CV_IN (XS2.T)",
            "CCW: 0% CV (0V at U1.12)\nCW: 100% CV (max pitch lift)",
        ),
        (
            "R5 · SNAPPY (A100k)",
            C_S4,
            "Stage 4",
            "2+3 TIED (R grows CW)",
            "Pin 1: SNAPPY_ENV (C14 / TP6)\nPin 2+3: NOISE_VCA_OUT (VD7.A)",
            "CCW: 0R (shorts VCA, dry body)\nCW: 100k (loud, long wire sizzle)",
        ),
        (
            "RV_NOISE · TRIM (50k)",
            C_S4,
            "Stage 4",
            "1+2 TIED (Gain grows CW)",
            "Pin 1+2: GND\nPin 3: R18A (10k) -> U1.2\n(Or temp 12k fixed resistor)",
            "CCW: 50k (Av = 17.7x)\n~76% CW (12k): 46.5x | CW: 101x",
        ),
    ]

    positions = [
        (0.35, 3.05, 3.80, 2.45),
        (4.40, 3.05, 3.80, 2.45),
        (8.45, 3.05, 3.80, 2.45),
        (0.35, 0.35, 3.80, 2.45),
        (4.40, 0.35, 3.80, 2.45),
        (8.45, 0.35, 3.80, 2.45),
    ]

    for (title, col, stage, mode, pins, behavior), (px, py, pw, ph) in zip(
        pots, positions, strict=True
    ):
        _card(ax, px, py, pw, ph, title=title, accent=col)
        ax.text(
            px + 0.14,
            py + ph - 0.56,
            f"{stage} · {mode}",
            color=col,
            fontsize=8.2,
            fontweight="bold",
        )
        gx = px + pw - 0.55
        gy = py + ph - 0.85
        ax.add_patch(
            patches.Circle((gx, gy + 0.12), 0.15, facecolor="#E2E8F0", edgecolor=col, lw=1.2)
        )
        for lx, ptxt in [(-0.14, "1"), (0.0, "2"), (0.14, "3")]:
            ax.plot([gx + lx, gx + lx], [gy - 0.03, gy - 0.15], color="#0F172A", lw=1.6)
            ax.text(
                gx + lx, gy - 0.25, ptxt, color=TEXT, fontsize=7.0, fontweight="bold", ha="center"
            )
        if "1+2" in mode:
            ax.plot([gx - 0.14, gx], [gy - 0.11, gy - 0.11], color=col, lw=2.2)
        elif "2+3" in mode:
            ax.plot([gx, gx + 0.14], [gy - 0.11, gy - 0.11], color=col, lw=2.2)

        ax.text(
            px + 0.14,
            py + 1.15,
            pins,
            color=TEXT,
            fontsize=8.2,
            va="center",
            linespacing=1.38,
            family="DejaVu Sans",
        )
        ax.text(
            px + 0.14,
            py + 0.38,
            behavior,
            color=MUTED,
            fontsize=7.9,
            va="center",
            linespacing=1.35,
            bbox={"boxstyle": "round,pad=0.20", "facecolor": "#F8FAFC", "edgecolor": BORDER},
        )

    fig.savefig(OUT_DIR / "03_potentiometer_wiring_guide.png", dpi=DPI)
    plt.close(fig)


def build_04_floorplan() -> None:
    """Diagram 4: Erica Synths Labor + 830-point breadboard layout housing U2 and U1."""
    w, h = 12.6, 7.4
    fig, ax = _setup_fig(
        w,
        h,
        "4. Erica Synths Labor & 830-Point Breadboard Floorplan (U2 + U1)",
        "Column zone layout for dual TL074 ICs, split power-rail bridge check, "
        "and Labor patch connections",
    )

    _card(ax, 0.35, 5.15, 11.90, 1.28, title="Erica Synths mki x es.EDU Labor Deck", accent=C_LABOR)
    labor_boxes = [
        (
            0.55,
            5.30,
            2.30,
            0.72,
            "POWER HEADER",
            "+12V -> Top (+)\nGND -> Top/Bot (-)\n-12V -> Bot (+)",
            C_PWR_POS,
        ),
        (
            3.02,
            5.30,
            2.25,
            0.72,
            "OSC (LFO SQUARE)",
            "1-2 Hz Square Out ->\nTRIG_IN (Stage 2)\n(or temp 10nF Stage 1)",
            C_S2,
        ),
        (
            5.44,
            5.30,
            2.30,
            0.72,
            "CV / EG OUTPUTS",
            "CV (0..+5V) -> ACC_IN,\nTUNE_CV_IN or\nSNAPPY_CV_IN tests",
            C_S3,
        ),
        (
            7.91,
            5.30,
            2.05,
            0.72,
            "AMP / AUDIO OUT",
            "R42 (1k) -> Labor\nAMP IN (Vol LOW!)\n~10 Vpp native out",
            C_S4,
        ),
        (
            10.13,
            5.30,
            1.92,
            0.72,
            "16-SLOT INTERFACE",
            "Mount R1-R5 + SW1\n+ RV_NOISE trimpot\non breadboard/deck",
            "#334155",
        ),
    ]
    for lx, ly, lw, lh, ltitle, lbody, lcol in labor_boxes:
        ax.add_patch(
            FancyBboxPatch(
                (lx, ly),
                lw,
                lh,
                boxstyle="round,pad=0.0,rounding_size=0.06",
                facecolor="#F8FAFC",
                edgecolor=lcol,
                lw=1.3,
            )
        )
        ax.text(lx + 0.10, ly + lh - 0.14, ltitle, color=lcol, fontsize=7.7, fontweight="bold")
        ax.text(
            lx + 0.10, ly + 0.25, lbody, color=TEXT, fontsize=7.3, va="center", linespacing=1.24
        )

    bx, by, bw, bh = 0.35, 0.40, 11.90, 4.55
    _card(ax, bx, by, bw, bh, accent="#475569", fill="#FFFFFF", lw=1.8)

    ax.add_patch(
        patches.Rectangle((0.60, 4.42), 11.40, 0.38, facecolor="#FEF2F2", edgecolor=C_PWR_POS, lw=1)
    )
    ax.add_patch(
        patches.Rectangle((0.60, 0.54), 11.40, 0.38, facecolor="#EFF6FF", edgecolor=C_PWR_NEG, lw=1)
    )

    ax.text(0.72, 4.66, "+12V Rail (+)", color=C_PWR_POS, fontsize=8.3, fontweight="bold")
    ax.text(0.72, 4.48, "GND Rail (-)", color=C_GND, fontsize=8.0, fontweight="bold")
    ax.text(0.72, 0.78, "-12V Rail (+)", color=C_PWR_NEG, fontsize=8.3, fontweight="bold")
    ax.text(0.72, 0.60, "GND Rail (-)", color=C_GND, fontsize=8.0, fontweight="bold")

    ax.plot([6.30, 6.30], [0.50, 4.86], color=C_S5, lw=1.5, ls="--", zorder=3)
    ax.text(
        6.30,
        4.74,
        "BRIDGE SPLIT RAILS HERE IF GAP!",
        color="#FFFFFF",
        fontsize=7.6,
        fontweight="bold",
        ha="center",
        va="center",
        zorder=10,
        bbox={"boxstyle": "round,pad=0.18", "facecolor": C_S5, "edgecolor": C_S5},
    )
    ax.text(
        6.30,
        0.62,
        "BRIDGE SPLIT RAILS HERE!",
        color="#FFFFFF",
        fontsize=7.6,
        fontweight="bold",
        ha="center",
        va="center",
        zorder=10,
        bbox={"boxstyle": "round,pad=0.18", "facecolor": C_S5, "edgecolor": C_S5},
    )

    zones = [
        (
            0.55,
            2.68,
            "STAGE 2: Trig/Acc (Cols 1-14)",
            C_S2,
            "• R6, C1, R7, VD3\n"
            "• R11 (100k), R8 (33k)\n"
            "• SW1 + R43/R44/C1B/VD10/11\n"
            "• R45 (+12V ACC normal)\n"
            "• VT1 (BC558B), R12, R14\n"
            "• R13, R16, VT3 (BC548B)\n"
            "• [Stage 5A: VD9/C_LED/D_TRIG]",
        ),
        (
            3.35,
            2.82,
            "STAGE 1: U2 & Body (Cols 16-28)",
            C_S1,
            "• U2 TL074 (Cols 18-24)!\n"
            "• C4/C5 100nF at pins 4, 11\n"
            "• R19/R21 -> U2.10\n"
            "• C11/C13 (33nF), R22 (910k)\n"
            "• R24, R1 (TUNE), R25\n"
            "• U2D (12-14), R28/R30, R3,\n"
            "  R23 (470k -> T_MID)",
        ),
        (
            6.29,
            2.75,
            "STAGE 3: Attack/CV (Cols 30-42)",
            C_S3,
            "• VD8, R33 (1k), R2 (ATTACK)\n"
            "• C18 (470nF), R32 (27k)\n"
            "• R4 (TUNE CV), R36 (1k)\n"
            "• U1D (12-14) + R34 (1k)\n"
            "  (U1 right half at Cols 38-44)\n"
            "• R31 (47k), VT6 -> TUNE_NODE",
        ),
        (
            9.16,
            2.90,
            "STAGE 4: Noise/VCA/Mix (Cols 44-63)",
            C_S4,
            "• U1 TL074 (Cols 38-44)!\n"
            "• C2/C3 100nF at pins 4, 11\n"
            "• R15, VT2 (C=NC!), C10, R17\n"
            "• R18A + RV_NOISE, R20 -> TP4\n"
            "• C12, R27, VT4, C15, VD7, C16\n"
            "• VD5, C14, R29, VT5, R5\n"
            "• C17/C19/R35/R37->U1B->C20->U1C",
        ),
    ]

    for zx, zw, ztitle, zcol, zbody in zones:
        _card(
            ax,
            zx,
            1.14,
            zw,
            3.12,
            title=ztitle,
            accent=zcol,
            fill="#F8FAFC",
            title_fontsize=7.9,
        )
        ax.text(zx + 0.11, 2.75, zbody, color=TEXT, fontsize=7.4, va="center", linespacing=1.34)

    # DIP-14 callout bars cleanly inside Stage 1 and spanning Stage 3/4 cleanly
    ax.add_patch(
        patches.Rectangle(
            (3.48, 1.20), 2.56, 0.28, facecolor="#1E293B", edgecolor=C_S1, lw=1.2, zorder=8
        )
    )
    ax.text(
        4.76,
        1.34,
        "U2 TL074 (Cols 18-24: 1-7 Bot / 8-14 Top)",
        color="#FFFFFF",
        fontsize=6.5,
        fontweight="bold",
        ha="center",
        va="center",
        zorder=9,
    )

    ax.add_patch(
        patches.Rectangle(
            (7.58, 1.20), 3.04, 0.28, facecolor="#1E293B", edgecolor=C_S4, lw=1.2, zorder=8
        )
    )
    ax.text(
        9.10,
        1.34,
        "U1 TL074 (Cols 38-44: 1-7 Bot / 8-14 Top)",
        color="#FFFFFF",
        fontsize=6.5,
        fontweight="bold",
        ha="center",
        va="center",
        zorder=9,
    )

    fig.savefig(OUT_DIR / "04_labor_breadboard_floorplan.png", dpi=DPI)
    plt.close(fig)


def _draw_opamp(
    ax: plt.Axes, cx: float, cy: float, label: str, col: str, *, flip_inputs: bool = False
) -> None:
    """Draw a right-facing op-amp triangle centered at (cx, cy)."""
    pts = np.array([[cx - 0.30, cy + 0.28], [cx - 0.30, cy - 0.28], [cx + 0.30, cy]])
    ax.add_patch(patches.Polygon(pts, closed=True, facecolor="#FFFFFF", edgecolor=col, lw=1.8))
    top_sym, bot_sym = ("-", "+") if flip_inputs else ("+", "-")
    ax.text(
        cx - 0.22,
        cy + 0.12,
        top_sym,
        color=col,
        fontsize=9.0 if flip_inputs else 8.5,
        fontweight="bold",
        va="center",
    )
    ax.text(
        cx - 0.22,
        cy - 0.12,
        bot_sym,
        color=col,
        fontsize=8.5 if flip_inputs else 9.5,
        fontweight="bold",
        va="center",
    )
    ax.text(
        cx - 0.03, cy, label, color=TEXT, fontsize=7.1, fontweight="bold", ha="center", va="center"
    )


def _draw_tp(ax: plt.Axes, x: float, y: float, label: str, col: str) -> None:
    """Draw a test-point loop callout."""
    ax.add_patch(patches.Circle((x, y), 0.07, facecolor="#FEF08A", edgecolor=col, lw=1.4, zorder=8))
    ax.text(
        x,
        y + 0.13,
        label,
        color=col,
        fontsize=6.9,
        fontweight="bold",
        ha="center",
        va="bottom",
        zorder=9,
    )


def build_05_schematics() -> None:
    """Diagram 5: Compact one-page stage-by-stage bench schematic cheat sheet."""
    w, h = 12.6, 8.2
    fig, ax = _setup_fig(
        w,
        h,
        "5. Snare Drum Stage-by-Stage Bench Cheat Sheet (Stages 1 -> 4 + Stage 5)",
        "Pin-numbered mini-schematics for rapid breadboard wiring & probing "
        "(BAT54S & power entry omitted)",
    )

    _card(
        ax, 0.35, 4.10, 5.85, 3.12, title="Stage 1: Bridged-T Body & Decay (U2C, U2D)", accent=C_S1
    )
    _card(
        ax,
        6.40,
        4.10,
        5.85,
        3.12,
        title="Stage 2: Trigger, SW1 & Accent (U2A, VT1, VT3)",
        accent=C_S2,
    )
    _card(
        ax,
        0.35,
        0.35,
        5.85,
        3.55,
        title="Stage 3: Attack Env & Tune CV (VD8, C18, U1D, VT6)",
        accent=C_S3,
    )
    _card(
        ax,
        6.40,
        0.35,
        5.85,
        3.55,
        title="Stage 4: Noise, Swing VCA, HPF & Mixer (U1A/B/C)",
        accent=C_S4,
    )

    # --- STAGE 1 (Top-Left) ---
    _draw_opamp(ax, 2.15, 5.42, "U2C", C_S1, flip_inputs=True)
    ax.text(1.78, 5.56, "9", fontsize=7.0, color=C_S1, fontweight="bold", ha="right")
    ax.text(1.78, 5.28, "10", fontsize=7.0, color=C_S1, fontweight="bold", ha="right")
    ax.text(2.49, 5.42, "8", fontsize=7.0, color=C_S1, fontweight="bold", ha="left")

    ax.plot([0.55, 1.85], [5.30, 5.30], color=C_S1, lw=1.4)
    ax.text(0.55, 5.42, "TRIG_PULSE\n-> R19 10k", color=TEXT, fontsize=6.9, va="bottom")
    ax.plot([1.32, 1.32], [5.30, 4.72], color=TEXT, lw=1.2)
    ax.text(1.32, 4.55, "R21 1k->GND", color=TEXT, fontsize=6.8, ha="center")

    ax.plot([1.50, 1.50, 2.75, 2.75], [5.55, 6.12, 6.12, 5.42], color=C_S1, lw=1.3)
    ax.plot([1.50, 1.85], [5.55, 5.55], color=C_S1, lw=1.3)
    ax.plot([1.50, 1.50, 2.75, 2.75], [5.55, 6.56, 6.56, 6.12], color=C_S1, lw=1.2)
    ax.text(1.80, 6.23, "C11 33nF", color=TEXT, fontsize=6.8, ha="center", fontweight="bold")
    ax.text(2.50, 6.23, "C13 33nF", color=TEXT, fontsize=6.8, ha="center", fontweight="bold")
    ax.text(2.15, 6.66, "R22 910k", color=C_S1, fontsize=7.0, fontweight="bold", ha="center")

    ax.plot([2.15, 2.15], [6.12, 4.82], color=C_S1, lw=1.2)
    ax.text(
        2.22,
        5.94,
        "T_MID",
        color=C_S1,
        fontsize=6.6,
        fontweight="bold",
        ha="left",
        bbox={"boxstyle": "round,pad=0.04", "facecolor": "#EFF6FF", "edgecolor": C_S1},
    )
    ax.text(
        2.15,
        4.48,
        "R24 330R -> TUNE_NODE\nR1 TUNE B1k (3->NODE, 1+2->R25 470R->GND)",
        color=C_S1,
        fontsize=6.7,
        fontweight="bold",
        ha="center",
        bbox={"boxstyle": "round,pad=0.08", "facecolor": "#FFFFFF", "edgecolor": BORDER},
    )

    ax.plot([2.45, 4.45], [5.42, 5.42], color=C_S1, lw=1.4)
    _draw_tp(ax, 3.05, 5.42, "TP2", C_S1)
    ax.text(3.75, 5.50, "R28 47k", color=TEXT, fontsize=6.8, ha="center")

    _draw_opamp(ax, 4.75, 5.30, "U2D", C_S1, flip_inputs=True)
    ax.text(4.38, 5.42, "13", fontsize=7.0, color=C_S1, fontweight="bold", ha="right")
    ax.text(4.38, 5.18, "12", fontsize=7.0, color=C_S1, fontweight="bold", ha="right")
    ax.text(5.10, 5.30, "14", fontsize=7.0, color=C_S1, fontweight="bold", ha="left")
    ax.plot([4.15, 4.45], [5.18, 5.18], color=TEXT, lw=1.2)
    ax.text(4.08, 5.14, "GND", color=MUTED, fontsize=6.7, ha="right")
    ax.plot([4.30, 4.30, 5.35, 5.35, 5.05], [5.42, 6.18, 6.18, 5.30, 5.30], color=C_S1, lw=1.2)
    ax.text(
        4.82,
        6.28,
        "R30 47k || R3 DECAY B250k\n(1->14, 2+3->13)",
        color=C_S1,
        fontsize=6.8,
        fontweight="bold",
        ha="center",
    )
    _draw_tp(ax, 5.62, 5.30, "TP3", C_S1)
    ax.plot([5.35, 5.35, 2.75], [5.30, 4.24, 4.24], color=C_S1, lw=1.2, ls="-.")
    ax.text(
        4.15,
        4.30,
        "R23 470k (DECAY_FB -> T_MID)",
        color=C_S1,
        fontsize=6.9,
        fontweight="bold",
        ha="center",
    )

    # --- STAGE 2 (Top-Right) ---
    _draw_opamp(ax, 9.10, 5.95, "U2A", C_S2, flip_inputs=False)
    ax.text(8.73, 6.08, "3", fontsize=7.0, color=C_S2, fontweight="bold", ha="right")
    ax.text(8.73, 5.82, "2", fontsize=7.0, color=C_S2, fontweight="bold", ha="right")
    ax.text(9.45, 5.95, "1", fontsize=7.0, color=C_S2, fontweight="bold", ha="left")

    ax.text(
        6.58,
        6.34,
        "TRIG_IN -> R6 100k->GND\nC1 10nF -> TRIG_DIFF (3)\nR7 39k + VD3 (A=GND,K=3)",
        color=TEXT,
        fontsize=6.8,
        va="center",
        linespacing=1.30,
    )
    ax.plot([8.28, 8.80], [6.08, 6.08], color=C_S2, lw=1.3)
    ax.text(
        6.58,
        5.30,
        "SW1 Manual TRIG (+12V->SW1):\nR43 1k -> R44 100k->GND\nC1B 10nF -> VD10->GND + VD11->3",
        color=TEXT,
        fontsize=6.8,
        va="center",
        linespacing=1.28,
        bbox={"boxstyle": "round,pad=0.12", "facecolor": "#FAF5FF", "edgecolor": C_S2},
    )
    ax.text(
        8.25,
        4.48,
        "Thresh (Pin 2): R11 100k (+12V) / R8 33k (GND) = ~2.98V",
        color=C_S2,
        fontsize=7.0,
        fontweight="bold",
        ha="center",
    )
    _draw_tp(ax, 9.66, 5.95, "TP1", C_S2)

    ax.text(
        9.86,
        5.60,
        "1 -> R13 100k -> TRIG_LEVEL\n"
        "R16 120k (TRIG_LEVEL -> GND)\n"
        "VT3 (BC548B): C=+12V, B=LEVEL\n"
        "  E = TRIG_PULSE (TP5)\n\n"
        "ACC: R45 100k (+12V normal)\n"
        "-> R12 1k -> VT1.B (BC558B, C=GND)\n"
        "VT1.E -> R14 22k -> TRIG_LEVEL",
        color=TEXT,
        fontsize=6.9,
        va="center",
        linespacing=1.32,
        bbox={"boxstyle": "round,pad=0.14", "facecolor": "#FFFFFF", "edgecolor": C_S2},
    )

    # --- STAGE 3 (Bottom-Left) ---
    ax.text(
        0.55,
        2.95,
        "1) Attack Pitch Transient (VD8, R2, C18):\n"
        "   TRIG_PULSE -> VD8(A->K) -> R33 1k -> R2 (B5k: 3=IN, 1+2=C18)\n"
        "   C18 470nF -> GND  |  ATTACK_ENV -> R32 27k -> VT6.B",
        color=TEXT,
        fontsize=7.1,
        va="center",
        linespacing=1.32,
    )
    _draw_opamp(ax, 2.75, 1.35, "U1D", C_S3, flip_inputs=False)
    ax.text(2.38, 1.48, "12", fontsize=7.0, color=C_S3, fontweight="bold", ha="right")
    ax.text(2.38, 1.22, "13", fontsize=7.0, color=C_S3, fontweight="bold", ha="right")
    ax.text(3.10, 1.35, "14", fontsize=7.0, color=C_S3, fontweight="bold", ha="left")
    ax.plot([2.25, 2.45], [1.48, 1.48], color=C_S3, lw=1.3)
    ax.text(
        0.55,
        1.48,
        "TUNE_CV -> R4 (B100k:\n1=GND, 3=IN, 2=W) -> R36 1k",
        color=TEXT,
        fontsize=6.9,
        va="center",
    )
    ax.plot([2.35, 2.35, 3.25, 3.25, 3.05], [1.22, 0.80, 0.80, 1.35, 1.35], color=C_S3, lw=1.2)
    ax.text(2.80, 0.65, "R34 1k (unity feedback)", color=C_S3, fontsize=6.8, ha="center")
    ax.plot([3.25, 3.85], [1.35, 1.35], color=C_S3, lw=1.3)
    ax.text(
        3.92,
        1.35,
        "R31 47k -> VT6.B (BC548B)\n"
        "VT6.E=GND, VT6.C=TUNE_NODE\n"
        "(C18 discharges via R32+R31->U1.14!)",
        color=TEXT,
        fontsize=6.9,
        va="center",
        linespacing=1.34,
        bbox={"boxstyle": "round,pad=0.14", "facecolor": "#F0FDFA", "edgecolor": C_S3},
    )

    # --- STAGE 4 (Bottom-Right) ---
    _draw_opamp(ax, 8.70, 2.86, "U1A", C_S4, flip_inputs=True)
    ax.text(8.34, 2.98, "2", fontsize=6.8, color=C_S4, fontweight="bold", ha="right")
    ax.text(8.34, 2.74, "3", fontsize=6.8, color=C_S4, fontweight="bold", ha="right")
    ax.text(9.04, 2.86, "1", fontsize=6.8, color=C_S4, fontweight="bold", ha="left")
    ax.text(
        6.55,
        2.86,
        "VT2_THT (+12V->R15->E,\nB=GND, C=NC!) -> C10 1uF\n-> R17 100k->GND -> U1.3",
        color=TEXT,
        fontsize=6.6,
        va="center",
    )
    ax.plot([8.22, 8.40], [2.74, 2.74], color=C_S4, lw=1.2)
    ax.text(
        9.18,
        2.86,
        "R20 1M (2->1) | R18A 10k\n+ RV_NOISE 50k -> GND",
        color=TEXT,
        fontsize=6.6,
        va="center",
    )
    _draw_tp(ax, 9.12, 3.05, "TP4", C_S4)

    ax.text(
        6.55,
        1.98,
        "4B) Swing VCA & Sallen-Key HPF (C12, VT4, VD7, VD5/C14/VT5/R5, U1B):\n"
        "   TP4 -> C12 33nF -> VT4.B (R27 1M->+12V, E=GND, C->C15 2.2nF & VD7.K)\n"
        "   VD7.A -> C16 2.2nF, R5 (A100k: 2+3, 1->C14/TP6), C17 1nF->C19 1nF->U1.5(+)\n"
        "   HPF: R35 22k (HP_MID->U1.7), R37 100k (U1.5->GND), U1.6->U1.7 (TP7) -> C20 10nF",
        color=TEXT,
        fontsize=6.7,
        va="center",
        linespacing=1.30,
        bbox={"boxstyle": "round,pad=0.12", "facecolor": "#FFF7ED", "edgecolor": C_S4},
    )

    _draw_opamp(ax, 9.35, 0.90, "U1C", C_S4, flip_inputs=True)
    ax.text(8.98, 1.02, "9", fontsize=6.8, color=C_S4, fontweight="bold", ha="right")
    ax.text(8.98, 0.78, "10", fontsize=6.8, color=C_S4, fontweight="bold", ha="right")
    ax.text(9.69, 0.90, "8", fontsize=6.8, color=C_S4, fontweight="bold", ha="left")
    ax.text(
        6.55,
        0.92,
        "NOISE_OUT -> R39 10k (-3.3x)\nBODY_OUT -> R40 100k (-0.33x)",
        color=TEXT,
        fontsize=6.7,
        va="center",
    )
    ax.plot([8.78, 9.05], [1.02, 1.02], color=C_S4, lw=1.2)
    ax.plot([8.78, 9.05], [0.78, 0.78], color=TEXT, lw=1.2)
    ax.text(8.72, 0.72, "GND", color=MUTED, fontsize=6.4, ha="right")
    ax.plot([9.65, 10.65], [0.90, 0.90], color=C_S4, lw=1.4)
    ax.text(10.18, 1.04, "R41 33k (9->8)\nR42 1k ->", color=TEXT, fontsize=6.6, ha="center")
    ax.text(
        10.72,
        0.90,
        "AUDIO_OUT ->\nLabor AMP LOW",
        color=C_LABOR,
        fontsize=6.8,
        fontweight="bold",
        va="center",
    )

    fig.savefig(OUT_DIR / "05_stage_by_stage_schematics.png", dpi=DPI)
    plt.close(fig)


def build_06_waveforms() -> None:
    """Diagram 6: Computed Snare Drum waveforms, HPF response & Stage 5A/5B/5C audit A/B curves."""
    w, h = 12.6, 7.8
    fig = plt.figure(figsize=(w, h), dpi=DPI, facecolor=BG)

    fig.text(
        0.03,
        0.955,
        "6. Expected Scope Waveforms, HPF Response & Stage 5 Audit Curves",
        fontsize=15.0,
        fontweight="bold",
        color=TEXT,
    )
    fig.text(
        0.03,
        0.922,
        "Computed from Snare Drum RC/gain equations: Trigger/Body (A), U1B HPF & U1A gain (B), "
        "Stage 5A C_LED droop (C), and Stage 5B/5C V_EBO breakdown (D)",
        fontsize=9.4,
        color=MUTED,
    )

    gs = fig.add_gridspec(
        2, 2, left=0.065, right=0.97, top=0.87, bottom=0.08, wspace=0.22, hspace=0.35
    )

    # Panel A: Stage 1 & 2 Trigger, Accent, and Body Chirp
    ax1 = fig.add_subplot(gs[0, 0])
    t1 = np.linspace(0, 60, 1200)
    f_body = 140.0 + 138.0 * np.exp(-t1 / 12.0)
    phase = 2.0 * np.pi * np.cumsum(f_body) * (t1[1] - t1[0]) / 1000.0
    body_acc = 4.2 * np.exp(-t1 / 28.0) * np.sin(phase)
    body_unacc = 1.3 * np.exp(-t1 / 28.0) * np.sin(phase)
    pulse_acc = np.where(t1 <= 0.4, 5.57, 0.0)
    ax1.plot(t1, body_acc, color=C_S1, lw=1.7, label="TP2 Body Accented (R1 mid, 278->140 Hz)")
    ax1.plot(t1, body_unacc, color=C_S3, lw=1.4, ls="--", label="TP2 Body Unaccented (ACC=0V)")
    ax1.plot(t1, pulse_acc, color=C_S2, lw=2.0, label="TP5 Accented Pulse (~5.57V)")
    ax1.axhline(0.0, color=C_GND, lw=0.7, ls=":")
    ax1.set_title(
        "A. Stages 1-3: Body Chirp (TP2) & Trig Pulse (TP5)",
        fontsize=10.2,
        fontweight="bold",
        color=TEXT,
    )
    ax1.set_xlabel("Time (ms)", fontsize=8.5)
    ax1.set_ylabel("Volts (V)", fontsize=8.5)
    ax1.set_ylim(-4.6, 6.2)
    ax1.grid(alpha=0.3)
    ax1.legend(fontsize=7.3, loc="upper right")

    # Panel B: U1B Sallen-Key HPF Frequency Response + RV_NOISE Gain Annotation
    ax2 = fig.add_subplot(gs[0, 1])
    freqs = np.logspace(2, 4.5, 500)
    s = 1j * 2.0 * np.pi * freqs
    c = 1e-9
    r35, r37 = 22e3, 100e3
    w0 = 1.0 / (c * np.sqrt(r35 * r37))
    q_hpf = 0.5 * np.sqrt(r37 / r35)
    h_sallen = (s**2) / (s**2 + (w0 / q_hpf) * s + w0**2)
    mag_db = 20.0 * np.log10(np.abs(h_sallen))

    ax2.semilogx(freqs, mag_db, color=C_S4, lw=2.2, label="U1B Sallen-Key HPF (Q=1.07)")
    ax2.axvline(
        3393.2, color=C_S1, lw=1.2, ls="--", label="fc = 3.39 kHz (+0.55 dB; -3 dB @ 2.58 kHz)"
    )
    ax2.axhline(0.0, color=C_GND, lw=0.8, ls=":")
    ax2.text(
        118,
        -7.5,
        "U1A Preamp (TP4) via RV_NOISE:\n"
        "• CCW (50k): 17.7x (+24.9 dB)\n"
        "• Stock (12k): 46.5x (+33.3 dB)\n"
        "• CW (0R): 101.0x (+40.1 dB)",
        fontsize=7.5,
        color=TEXT,
        va="center",
        bbox={"boxstyle": "round,pad=0.22", "facecolor": "#FFF7ED", "edgecolor": C_S4},
    )
    ax2.set_title(
        "B. Stage 4: U1B Sallen-Key HPF Response (TP7)",
        fontsize=10.2,
        fontweight="bold",
        color=TEXT,
    )
    ax2.set_xlabel("Frequency (Hz)", fontsize=8.5)
    ax2.set_ylabel("Magnitude (dB)", fontsize=8.5)
    ax2.set_ylim(-38.0, 4.0)
    ax2.grid(True, which="both", alpha=0.28)
    ax2.legend(fontsize=7.2, loc="lower right")

    # Panel C: Stage 5A Audit A/B (C_LED=1uF 0R loading on C14 TP6)
    ax3 = fig.add_subplot(gs[1, 0])
    labels = ["+5V Acc\n(202us pw)", "+3.3V Acc\n(40us pw)", "+5V Unacc\n(LED mA x10)"]
    x = np.arange(len(labels))
    bw = 0.25
    baseline = [5.07, 2.09, 0.0]
    bug_vals = [2.45, 0.75, 0.05]
    fix_vals = [4.88, 1.98, 2.50]

    b1 = ax3.bar(x - bw, baseline, width=bw, color=C_S1, label="Baseline (No LED)")
    b2 = ax3.bar(x, bug_vals, width=bw, color=C_S5, label="Current (1uF @ 0R, 2.5x)")
    b3 = ax3.bar(x + bw, fix_vals, width=bw, color=C_LABOR, label="Fix (2.2k+100nF, ~3.8x)")

    for idx_b, bars in enumerate((b1, b2, b3)):
        for i, bar in enumerate(bars):
            val = bar.get_height()
            if i < 2:
                txt = f"{val:.2f}V"
            elif idx_b == 0:
                txt = "N/A"
            elif idx_b == 1:
                txt = "~0mA"
            else:
                txt = "~2.5mA"
            ax3.text(
                bar.get_x() + bar.get_width() / 2.0,
                val + 0.10,
                txt,
                ha="center",
                va="bottom",
                fontsize=7.0,
                fontweight="bold",
                color=TEXT,
            )

    ax3.set_title(
        "C. Stage 5A Audit: C_LED Droop (TP6) & Unacc LED",
        fontsize=10.2,
        fontweight="bold",
        color=TEXT,
    )
    ax3.set_xticks(x)
    ax3.set_xticklabels(labels, fontsize=8.1)
    ax3.set_ylabel("TP6 Peak (V) / LED Indicator", fontsize=8.3)
    ax3.set_ylim(0.0, 6.2)
    ax3.grid(axis="y", alpha=0.3)
    ax3.legend(fontsize=7.2, loc="upper right")

    # Panel D: Stage 5C Reverse V_EBO Breakdown Audit
    ax4 = fig.add_subplot(gs[1, 1])
    v_acc = np.linspace(0.0, 12.0, 200)
    v_trig_unprot = np.maximum(-6.16, -6.16 + np.maximum(0.0, v_acc - 6.7) * (7.97 / 5.3))
    v_trig_prot = np.full_like(v_acc, -0.65)

    ax4.plot(v_acc, v_trig_unprot, color=C_S5, lw=2.2, label="Unprotected VT1/VT3 TRIG_LEVEL")
    ax4.plot(v_acc, v_trig_prot, color=C_LABOR, lw=2.2, label="Protected (VD13/VD14 = -0.65V)")
    ax4.axhline(0.65, color=C_S4, lw=1.2, ls="--", label="VT3 Turn-On (~+0.65V false trigger!)")
    ax4.axhline(-6.0, color=MUTED, lw=1.0, ls=":", label="BC848B |V_EBO| Max (-6.0V)")
    ax4.fill_between(v_acc, 0.65, np.maximum(v_trig_unprot, 0.65), color=C_S5, alpha=0.14)
    ax4.text(
        10.2,
        2.25,
        "Idle trigger!\n(+0.74..+1.81V)",
        color=C_S5,
        fontsize=7.3,
        fontweight="bold",
        ha="center",
    )

    ax4.set_title(
        "D. Stage 5C Audit: Idle TRIG_LEVEL vs ACC Voltage",
        fontsize=10.2,
        fontweight="bold",
        color=TEXT,
    )
    ax4.set_xlabel("ACC Input Voltage (V, unpatched = +11.45V via R45)", fontsize=8.3)
    ax4.set_ylabel("Idle TRIG_LEVEL at VT3.B (V)", fontsize=8.3)
    ax4.set_ylim(-7.2, 3.6)
    ax4.grid(alpha=0.3)
    ax4.legend(fontsize=7.0, loc="upper left")

    fig.savefig(OUT_DIR / "06_expected_waveforms_and_audit_ab.png", dpi=DPI)
    plt.close(fig)


def main() -> None:
    """Generate all six Snare Drum breadboard verification diagrams."""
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

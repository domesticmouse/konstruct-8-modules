"""Generate bench verification diagrams for the Konstruct-8 FM Drum breadboard build."""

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
C_S1 = "#1D4ED8"  # Stage 1 Dual VCOs & FM (blue)
C_S2 = "#7C3AED"  # Stage 2 Trigger, ACC, Sync & Pitch Env (purple)
C_S3 = "#0F766E"  # Stage 3 Sine Shaper, Ring Mod & HPF (teal)
C_S4 = "#C2410C"  # Stage 4 Decay Env, Bipolar Null & VCA (amber/orange)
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
        "Konstruct-8 Rebuild · FM Drum",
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
    """Diagram 1: Verification roadmap, dual-VCO signal flow, and breadboard scope."""
    w, h = 12.6, 7.6
    fig, ax = _setup_fig(
        w,
        h,
        "1. FM Drum Verification Roadmap & Breadboard Signal Flow",
        "Incremental bring-up on Erica Synths EDU Labor: 2x TL074, dual hard-synced VCOs, "
        "shaper/ring-mod, bipolar VCA null & 4 pre-fab audits",
    )

    phases = [
        (
            0.35,
            "PHASE 1: Core Breadboard (Stages 0-4)",
            C_S1,
            "Verify +-12V rails, U1 & U2 (2x TL074), 13 BJTs\n"
            "(VT12 MUST be BC548B B-bin!), dual VCOs + FM,\n"
            "SW1/SW2/SW3, 6 pots (R1-R6) & R61 bipolar null.",
        ),
        (
            4.41,
            "PHASE 2: Audit A/B Experiments (Stage 5)",
            C_S5,
            "5A: C_LED (1uF, 100R) droop & 3.3V unacc dropout.\n"
            "5B: VT4/VT6 idle V_EBO avalanche (22.8V stress!).\n"
            "5C: R56=1M vs 470k/330k null | 5D: VT13 >6.5V bleed.",
        ),
        (
            8.47,
            "PHASE 3: Post-Fab PCB Bench Bring-Up",
            C_LABOR,
            "Run FM Drum Design Spec Bench Checks #1-#7\n"
            "via 15x RH-5001 loops (TP_P12/N12, TP1-TP9, TP_VCA),\n"
            "null TP_VCA via R61, verify SW3 cap stack fit.",
        ),
    ]
    for px, ptitle, pcol, pbody in phases:
        _card(
            ax,
            px,
            5.48,
            3.78,
            1.12,
            title=ptitle,
            accent=pcol,
            fill="#FFFFFF",
            title_fontsize=9.0,
        )
        ax.text(px + 0.14, 5.87, pbody, color=TEXT, fontsize=8.0, va="center", linespacing=1.34)
    _arrow(ax, 4.15, 6.04, 4.39, 6.04, color=MUTED, lw=2.0)
    _arrow(ax, 8.21, 6.04, 8.45, 6.04, color=MUTED, lw=2.0)

    _card(
        ax,
        0.35,
        0.32,
        11.90,
        4.96,
        title="Signal Flow & Breadboard Scope (Stages 1 -> 4 + Stage 5 Audit Experiments)",
        accent="#334155",
        fill="#F8FAFC",
    )

    _card(
        ax,
        0.55,
        3.22,
        2.32,
        1.52,
        title="Labor Utilities",
        accent=C_LABOR,
        fill="#F0FDF4",
        title_fontsize=9.0,
    )
    ax.text(
        0.67,
        3.81,
        "• +-12V / GND -> Rails\n"
        "• OSC (LFO Sq) -> TRIG\n"
        "• CV (0..+10V) -> ACC / TUNE\n"
        "• AMP / OUT -> Monitor",
        color=TEXT,
        fontsize=8.0,
        va="center",
        linespacing=1.42,
    )

    _card(
        ax,
        0.55,
        0.52,
        2.32,
        2.52,
        title="Omitted / Deferred",
        accent=C_OMIT,
        fill="#F1F5F9",
        dashed=True,
        title_fontsize=9.0,
    )
    ax.text(
        0.67,
        1.62,
        "• J_PWR, VD7/9, R34/35, C6/7\n"
        "  (Covered by Labor PSU)\n"
        "• VD_ACC, VD_DCV, VD_TCV\n"
        "  (BAT54S; safe w/ 0-10V CV)\n"
        "• VT14 / D_TRIG -> Stage 5A\n"
        "• VT4/VT6 V_EBO -> Stage 5B\n"
        "• R56 & VT13 CV -> Stage 5C/D",
        color=MUTED,
        fontsize=7.7,
        va="center",
        linespacing=1.32,
    )

    _card(
        ax,
        3.16,
        2.90,
        2.76,
        1.84,
        title="Stage 1: Dual VCOs (First!)",
        accent=C_S1,
        fill="#EFF6FF",
        title_fontsize=8.9,
    )
    ax.text(
        3.28,
        3.64,
        "• VCO2 Mod: U1C/U1B + VT2\n"
        "  (C2=2.2nF, R2 TUNE 2 A100k)\n"
        "• SW1 (FM ON/OFF) -> R29 -> VD6\n"
        "• VCO1 Car: U1D/U1A + VT7\n"
        "  (C8=330pF, R1 TUNE 1 A100k)\n"
        "• TPs: TP2/3 (VCO2), TP4/8 (VCO1)",
        color=TEXT,
        fontsize=7.75,
        va="center",
        linespacing=1.30,
    )

    _card(
        ax,
        3.16,
        0.52,
        2.76,
        2.12,
        title="Stage 2A/2B: Trig, ACC & Pitch",
        accent=C_S2,
        fill="#FAF5FF",
        title_fontsize=8.9,
    )
    ax.text(
        3.28,
        1.41,
        "• C1/R7/VD1 + U2A + SW3 OR\n"
        "• R64 (+12V ACC) + VT4 + R22\n"
        "  (3.3k!) + VT6 -> TP_ACC\n"
        "• TUNE CV (R5) -> VT1/VT5\n"
        "• Pitch Env (C3, R4, R3 -> TP1)\n"
        "• VT3/VT8 Hard Sync on TRIG_RAW",
        color=TEXT,
        fontsize=7.75,
        va="center",
        linespacing=1.31,
    )

    _card(
        ax,
        6.24,
        2.90,
        2.78,
        1.84,
        title="Stage 3A/3B: Shaper, RM & HPF",
        accent=C_S3,
        fill="#F0FDFA",
        title_fontsize=8.9,
    )
    ax.text(
        6.36,
        3.64,
        "• 3A Sine Shaper: R44/45 + VT10\n"
        "  + C17 (5.6nF) + VD14/15 clip\n"
        "  + VD16/R52 click -> TP5\n"
        "• 3B XOR Ring Mod: VD8/10/11/12\n"
        "  + VT9 (BC558B) -> TP9\n"
        "• VT11 Sallen-Key HPF -> TP6",
        color=TEXT,
        fontsize=7.75,
        va="center",
        linespacing=1.30,
    )

    _card(
        ax,
        6.24,
        0.52,
        2.78,
        2.12,
        title="Stage 4: Decay, Null & VCA",
        accent=C_S4,
        fill="#FFF7ED",
        title_fontsize=8.9,
    )
    ax.text(
        6.36,
        1.41,
        "• VD17 -> C19 (1uF), R6 (A500k),\n"
        "  VT13 (DECAY CV=GND in Stg 4)\n"
        "• U2B (+BUF TP7) + U2C (-1x INV)\n"
        "  -> R61 (100k null) -> R56 (1M)\n"
        "• SW2 (SHAPE) -> VT12 (BC548B!)\n"
        "  -> U2D (TP_VCA) -> R60 -> OUT",
        color=TEXT,
        fontsize=7.75,
        va="center",
        linespacing=1.31,
    )

    _card(
        ax,
        9.34,
        0.52,
        2.72,
        4.22,
        title="Stage 5: Pre-Fab Audit A/B",
        accent=C_S5,
        fill="#FFF1F2",
        dashed=True,
        title_fontsize=8.9,
    )
    ax.text(
        9.46,
        2.44,
        "• 5A (VT14 / D_TRIG LED):\n"
        "  C_LED=1uF/100R drops C19\n"
        "  -10..-14.3%; +3.3V unacc dark.\n"
        "  Fix: 1-2.2k + 100nF + 330k\n\n"
        "• 5B (VT4/VT6 V_EBO — HIGH):\n"
        "  22.8V idle reverse avalanche!\n"
        "  Fix: 2x 1N4148 protect_bjt_vebo\n\n"
        "• 5C (R56 Null Range):\n"
        "  1M (+-10uA) clips V_os <= -2mV\n"
        "  Fix: 470k/330k (+-21..30uA)\n\n"
        "• 5D (VT13 DECAY CV > +6.5V):\n"
        "  Reverse avalanche idle bleed.",
        color=C_S5,
        fontsize=7.55,
        va="center",
        linespacing=1.28,
    )

    # Clean non-crossing arrows through gutters
    _arrow(ax, 2.89, 3.85, 3.14, 3.85, color=C_LABOR, lw=1.8)
    _arrow(ax, 2.89, 3.45, 3.14, 1.85, color=C_LABOR, lw=1.6)
    _arrow(ax, 4.54, 2.66, 4.54, 2.88, color=C_S2, lw=1.7)
    _arrow(ax, 5.94, 3.85, 6.22, 3.85, color=C_S1, lw=1.7)
    _arrow(ax, 5.94, 1.58, 6.22, 1.58, color=C_S2, lw=1.7)
    _arrow(ax, 7.63, 2.88, 7.63, 2.66, color=C_S3, lw=1.7)
    _arrow(ax, 9.04, 1.58, 9.32, 1.58, color=C_S5, lw=1.5, ls="--")
    _arrow(ax, 9.04, 3.80, 9.32, 3.80, color=C_S5, lw=1.5, ls="--")

    fig.savefig(OUT_DIR / "01_verification_roadmap_and_signal_flow.png", dpi=DPI)
    plt.close(fig)


def build_02_pinouts() -> None:
    """Diagram 2: Dual TL074 DIP-14 pinout cards, BJT CBE + VT12 B-bin warning, diodes/switches."""
    w, h = 12.8, 7.8
    fig, ax = _setup_fig(
        w,
        h,
        "2. Component Pinouts Card (2x TL074, 14 BJTs, Diodes & Switches)",
        "Verify U1 & U2 TL074 pins, BC548B/558B vs 2N3904/3906 pinout, "
        "VT12 explicit B-bin rule, and SW1/SW2/SW3 pins",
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
        _card(ax, cx, cy, cw, ch, title=title, accent=accent, title_fontsize=8.8)
        ic_w = 0.78
        ic_x = cx + cw * 0.50 - ic_w / 2.0
        ic_y = cy + 1.15
        ic_h = 3.80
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
        dy = 0.52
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
                fontsize=7.5,
                fontweight="bold",
                ha="left",
                va="center",
            )
            ax.text(
                ic_x - 0.21,
                py,
                plabel,
                color=pcol,
                fontsize=6.85,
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
                fontsize=7.5,
                fontweight="bold",
                ha="right",
                va="center",
            )
            ax.text(
                ic_x + ic_w + 0.21,
                py,
                plabel,
                color=pcol,
                fontsize=6.85,
                fontweight="bold",
                ha="left",
                va="center",
            )
        ax.text(
            cx + cw / 2,
            cy + 0.52,
            footer,
            color=MUTED,
            fontsize=6.85,
            ha="center",
            va="center",
            linespacing=1.28,
            bbox={"boxstyle": "round,pad=0.16", "facecolor": "#F1F5F9", "edgecolor": BORDER},
        )

    u1_left = [
        (1, "VCO1_SQR (TP8)", C_S1),
        (2, "VCO1_TRI [1IN-]", C_S1),
        (3, "VCO1_SCHM [1IN+]", C_S1),
        (4, "+12V + C9 100nF", C_PWR_POS),
        (5, "VCO2_SCHM [2IN+]", C_S1),
        (6, "VCO2_TRI [2IN-]", C_S1),
        (7, "VCO2_SQR (TP3)", C_S1),
    ]
    u1_right = [
        (14, "VCO1_TRI (TP4)", C_S1),
        (13, "VCO1_INV [4IN-]", C_S1),
        (12, "VCO1_POS [4IN+]", C_S1),
        (11, "-12V + C10 100nF", C_PWR_NEG),
        (10, "VCO2_POS [3IN+]", C_S1),
        (9, "VCO2_INV [3IN-]", C_S1),
        (8, "VCO2_TRI (TP2)", C_S1),
    ]
    _draw_tl074_card(
        0.35,
        0.35,
        4.10,
        6.25,
        "U1 (TL074) — Dual Hard-Synced VCOs",
        C_S1,
        u1_left,
        u1_right,
        "All 4 U1 sections active in Stage 1!\n"
        "VCO2 = U1C (8-10) + U1B (5-7).\n"
        "VCO1 = U1D (12-14) + U1A (1-3).",
    )

    u2_left = [
        (1, "TRIG_RAW (TP_TRIG)", C_S2),
        (2, "TRIG_THRESH ~2.98V", C_S2),
        (3, "TRIG_DIFF [1IN+]", C_S2),
        (4, "+12V + C12 100nF", C_PWR_POS),
        (5, "DECAY_ENV [2IN+]", C_S4),
        (6, "DECAY_BUF [2IN-]", C_S4),
        (7, "+DECAY_BUF (TP7)", C_S4),
    ]
    u2_right = [
        (14, "VCA_OUT (TP_VCA)", C_S4),
        (13, "VCA_SUM [4IN-]", C_S4),
        (12, "GND [4IN+]", C_GND),
        (11, "-12V + C13 100nF", C_PWR_NEG),
        (10, "GND [3IN+]", C_GND),
        (9, "DECAY_INV_SUM [3-]", C_S4),
        (8, "-DECAY_BUF [3OUT]", C_S4),
    ]
    _draw_tl074_card(
        4.58,
        0.35,
        4.10,
        6.25,
        "U2 (TL074) — Trig, Null & VCA",
        C_S4,
        u2_left,
        u2_right,
        "Stage 1 Note: Park all 4 U2 sections as buffers!\n"
        "Unwire U2A in Stage 2A; U2B/U2C/U2D in Stage 4.\n"
        "1x TL074 + 2x TL072 fallback: DA2=U2A/D, DA3=U2B/C",
    )

    # Panel C: BJTs & VT12 Critical B-Bin Warning
    _card(
        ax,
        8.82,
        3.40,
        3.63,
        3.20,
        title="BJTs (TO-92) — Flat Face Toward You",
        accent=C_S3,
        title_fontsize=8.7,
    )
    for bx, name, role, col in [
        (8.98, "BC548B (NPN)", "VT2,3,6,7,8,10,\nVT11, VT12*, VT14", C_S3),
        (10.76, "BC558B (PNP)", "VT1, VT4, VT5,\nVT9, VT13", C_S2),
    ]:
        ax.add_patch(
            patches.Rectangle(
                (bx + 0.25, 4.92), 0.88, 0.44, facecolor="#334155", edgecolor="#0F172A", lw=1.4
            )
        )
        ax.text(
            bx + 0.69,
            5.14,
            name.split()[0],
            color="#FFFFFF",
            fontsize=8.2,
            fontweight="bold",
            ha="center",
            va="center",
        )
        ax.text(
            bx + 0.69,
            5.75,
            f"{name}\n{role}",
            color=col,
            fontsize=7.2,
            fontweight="bold",
            ha="center",
            va="center",
            linespacing=1.20,
        )
        for lx, lbl in [(0.38, "1:C"), (0.69, "2:B"), (1.00, "3:E")]:
            ax.plot([bx + lx, bx + lx], [4.92, 4.54], color="#64748B", lw=2.6)
            ax.text(
                bx + lx,
                4.38,
                lbl,
                color=TEXT,
                fontsize=7.5,
                fontweight="bold",
                ha="center",
            )

    ax.text(
        10.63,
        3.86,
        "*VT12 MUST BE BC548B (B-BIN: hFE 200-450)!\n"
        "Never use unbinned BC548 or C-bin in VT12 VCA.\n"
        "WARNING: 2N3904/2N3906 are REVERSED (1:E, 2:B, 3:C)!",
        color=C_S5,
        fontsize=6.85,
        fontweight="bold",
        ha="center",
        va="center",
        linespacing=1.30,
        bbox={"boxstyle": "round,pad=0.15", "facecolor": "#FFF1F2", "edgecolor": C_S5, "lw": 1.1},
    )

    # Panel D: Diodes, Caps, LED & Switches
    _card(
        ax,
        8.82,
        0.35,
        3.63,
        2.88,
        title="Diodes, Caps, LED & SW1/SW2/SW3",
        accent=C_S4,
        title_fontsize=8.7,
    )
    ax.plot([8.98, 9.28], [2.52, 2.52], color="#64748B", lw=2)
    ax.add_patch(
        patches.Rectangle(
            (9.28, 2.41), 0.56, 0.22, facecolor="#FDBA74", edgecolor="#9A3412", lw=1.2
        )
    )
    ax.add_patch(patches.Rectangle((9.72, 2.41), 0.12, 0.22, facecolor="#0F172A", lw=0))
    ax.plot([9.86, 10.14], [2.52, 2.52], color="#64748B", lw=2)
    ax.text(9.28, 2.71, "A", color=TEXT, fontsize=7.5, ha="center")
    ax.text(9.78, 2.71, "K (Band)", color=TEXT, fontsize=7.5, ha="center")
    ax.text(
        10.22,
        2.52,
        "17x 1N4148 (VD1-17,21,22)\nWatch VD8/10 vs VD11/12!",
        color=TEXT,
        fontsize=7.2,
        va="center",
    )

    ax.text(
        8.96,
        1.34,
        "• C2 (2.2nF), C8 (330pF), C11/16 (470pF),\n"
        "  C17 (5.6nF), C18 (15nF), C1/1B (10nF),\n"
        "  C3 (470nF), C19 (1uF film): Non-polar\n"
        "• SW1 (FM) / SW2 (SHAPE): SPDT 1-COM(2)-3\n"
        "• SW3 (TRIG): Momentary NO (+12V -> R62)\n"
        "• D_TRIG 3mm LED (5A): Long=A, Flat=K",
        color=TEXT,
        fontsize=7.05,
        va="center",
        linespacing=1.38,
        bbox={"boxstyle": "round,pad=0.14", "facecolor": "#FFF7ED", "edgecolor": C_S4, "lw": 0.9},
    )

    fig.savefig(OUT_DIR / "02_component_pinouts_card.png", dpi=DPI)
    plt.close(fig)


def build_03_pots() -> None:
    """Diagram 3: Exact pin-by-pin potentiometer wiring guide for R1-R6 + R61 trimmer."""
    w, h = 12.8, 8.2
    fig, ax = _setup_fig(
        w,
        h,
        "3. Potentiometer & Trimmer Wiring Guide (R1-R6 + R61 · CW = MORE)",
        "Shaft facing you, pins pointing down: Pin 1 = Left (CCW), Pin 2 = Center (Wiper), "
        "Pin 3 = Right (CW)",
    )

    _card(ax, 0.35, 6.20, 12.10, 0.98, accent="#334155", fill="#F8FAFC")
    cx, cy = 1.25, 6.68
    ax.add_patch(
        patches.Circle((cx, cy + 0.14), 0.22, facecolor="#CBD5E1", edgecolor="#0F172A", lw=1.4)
    )
    ax.add_patch(
        patches.Circle((cx, cy + 0.14), 0.09, facecolor="#64748B", edgecolor="#0F172A", lw=1.0)
    )
    for lx, lbl in [(-0.22, "1\nCCW"), (0.0, "2\nW"), (0.22, "3\nCW")]:
        ax.plot([cx + lx, cx + lx], [cy - 0.08, cy - 0.22], color="#0F172A", lw=2.2)
        ax.text(
            cx + lx,
            cy - 0.35,
            lbl,
            color=TEXT,
            fontsize=7.3,
            fontweight="bold",
            ha="center",
            va="center",
        )
    ax.text(
        1.85,
        6.68,
        "PRE-WIRING MULTIMETER CHECK (Labor pot daughterboards & loose pots):\n"
        "• Turn shaft FULL CCW -> measure R(1-2) ~ 0 Ohm, R(2-3) ~ Full Value.\n"
        "• Turn shaft FULL CW  -> measure R(2-3) ~ 0 Ohm, R(1-2) ~ Full Value. "
        "(Swap 1 & 3 if reversed!)",
        color=TEXT,
        fontsize=8.5,
        va="center",
        linespacing=1.38,
    )

    pots = [
        (
            "R1 · TUNE 1 (A100k)",
            C_S1,
            "Stage 1",
            "VOLTAGE DIVIDER",
            "Pin 1: VT5.E (temp GND Stg 1)\nPin 2: R28 (33k) -> VD6\nPin 3: R23 (33k) -> +12V",
            "CCW: ~0V (VCO1 stalled <0.65V)\nCW: ~+8.6V (high carrier pitch)",
        ),
        (
            "R2 · TUNE 2 (A100k)",
            C_S1,
            "Stage 1",
            "VOLTAGE DIVIDER",
            "Pin 1: VT1.E (temp GND Stg 1)\nPin 2: R12 (100k), R13 (100k)\nPin 3: +12V",
            "CCW: ~0V (VCO2 stalled)\nCW: +12V (~1.13 kHz mod)",
        ),
        (
            "R3 · TUNE DEPTH (B1M)",
            C_S2,
            "Stage 2B",
            "1+2 TIED (R drops CW)",
            "Pin 1+2: PENV_DEPTH_IN (VD5.K)\nPin 3: R30 (47k) -> VCO1 sum",
            "CCW: 1M (shallow sweep)\nCW: 0R (max pitch-drop depth)",
        ),
        (
            "R4 · TUNE DECAY (B250k)",
            C_S2,
            "Stage 2B",
            "2+3 TIED (R grows CW)",
            "Pin 1: PENV_CAP (C3.1, TP1)\nPin 2+3: R25 (1k) -> GND",
            "CCW: 0R (tau = 0.47 ms zap)\nCW: 250k (tau ~ 118 ms sweep)",
        ),
        (
            "R5 · TUNE CV (B100k)",
            C_S2,
            "Stage 2B",
            "VOLTAGE DIVIDER",
            "Pin 1: GND\nPin 2: VD2.A -> VT1/VT5.B\nPin 3: R65 (1k) <- TUNE_CV_IN",
            "CCW: 0% CV (baseline pitch)\nCW: 100% CV (shared floor lift)",
        ),
        (
            "R6 · DECAY (A500k)",
            C_S4,
            "Stage 4",
            "2+3 TIED (R grows CW)",
            "Pin 1: DECAY_ENV (C19.1)\nPin 2+3: R55 (470k) & R57 (4.7k)",
            "CCW: 0R (tau ~ 4.7 ms blip)\nCW: 500k (long drum sustain)",
        ),
    ]

    positions = [
        (0.35, 3.85, 3.84, 2.18),
        (4.48, 3.85, 3.84, 2.18),
        (8.61, 3.85, 3.84, 2.18),
        (0.35, 1.48, 3.84, 2.18),
        (4.48, 1.48, 3.84, 2.18),
        (8.61, 1.48, 3.84, 2.18),
    ]

    for (title, col, stage, mode, pins, behavior), (px, py, pw, ph) in zip(
        pots, positions, strict=True
    ):
        _card(ax, px, py, pw, ph, title=title, accent=col, title_fontsize=9.0)
        ax.text(
            px + 0.14,
            py + ph - 0.53,
            f"{stage} · {mode}",
            color=col,
            fontsize=8.0,
            fontweight="bold",
        )
        gx = px + pw - 0.52
        gy = py + ph - 0.80
        ax.add_patch(
            patches.Circle((gx, gy + 0.11), 0.14, facecolor="#E2E8F0", edgecolor=col, lw=1.2)
        )
        for lx, ptxt in [(-0.13, "1"), (0.0, "2"), (0.13, "3")]:
            ax.plot([gx + lx, gx + lx], [gy - 0.03, gy - 0.14], color="#0F172A", lw=1.6)
            ax.text(
                gx + lx, gy - 0.24, ptxt, color=TEXT, fontsize=6.8, fontweight="bold", ha="center"
            )
        if "1+2" in mode:
            ax.plot([gx - 0.13, gx], [gy - 0.10, gy - 0.10], color=col, lw=2.2)
        elif "2+3" in mode:
            ax.plot([gx, gx + 0.13], [gy - 0.10, gy - 0.10], color=col, lw=2.2)

        ax.text(
            px + 0.14,
            py + 1.06,
            pins,
            color=TEXT,
            fontsize=7.9,
            va="center",
            linespacing=1.32,
        )
        ax.text(
            px + 0.14,
            py + 0.34,
            behavior,
            color=MUTED,
            fontsize=7.6,
            va="center",
            linespacing=1.28,
            bbox={"boxstyle": "round,pad=0.17", "facecolor": "#F8FAFC", "edgecolor": BORDER},
        )

    # Bottom wide card for R61 Bipolar VCA Offset Null Trimmer
    _card(
        ax,
        0.35,
        0.30,
        12.10,
        1.00,
        title="R61 · VCA OFFSET NULL TRIMMER (100k Linear Pot / Trimpot) — Stage 4",
        accent=C_S4,
        fill="#FFF7ED",
        title_fontsize=9.0,
    )
    ax.text(
        0.52,
        0.62,
        "• Pin 1 (CCW): +DECAY_ENV_BUF (U2.7)    • Pin 2 (Wiper): R56 (1M) -> U2.13 (VCA_SUM)    "
        "• Pin 3 (CW): -DECAY_ENV_BUF (U2.8)\n"
        "• Calibration: DC-couple scope to TP_VCA (U2.14) and trigger repeatedly. "
        "CW shifts envelope baseline POSITIVE; CCW shifts it NEGATIVE. Null to 0.00V!",
        color=TEXT,
        fontsize=8.2,
        va="center",
        linespacing=1.42,
    )

    fig.savefig(OUT_DIR / "03_potentiometer_wiring_guide.png", dpi=DPI)
    plt.close(fig)


def build_04_floorplan() -> None:
    """Diagram 4: Erica Synths Labor + dual-board breadboard floorplan housing U1 and U2."""
    w, h = 12.8, 8.2
    fig, ax = _setup_fig(
        w,
        h,
        "4. Erica Synths Labor & Dual-Breadboard Floorplan (U1 + U2)",
        "Two linked 830-pt boards (or 830 + 400 aux) keep all 14 BJTs & 17 diodes clean; "
        "always bridge split power rails!",
    )

    _card(ax, 0.35, 6.05, 12.10, 1.18, title="Erica Synths mki x es.EDU Labor Deck", accent=C_LABOR)
    labor_boxes = [
        (
            0.55,
            6.17,
            2.25,
            0.66,
            "POWER HEADER",
            "+12V -> Top (+) | -12V -> Bot (+)\nGND -> Top/Bot (-) & Board B",
            C_PWR_POS,
        ),
        (
            2.97,
            6.17,
            2.20,
            0.66,
            "OSC (LFO SQUARE)",
            "1-2 Hz Square Out ->\nTRIG_IN (Stage 2A+)",
            C_S2,
        ),
        (
            5.34,
            6.17,
            2.45,
            0.66,
            "CV / EG OUTPUTS",
            "CV (0..+10V) -> ACC_IN,\nTUNE_CV_IN, or DECAY_CV",
            C_S3,
        ),
        (
            7.96,
            6.17,
            2.15,
            0.66,
            "AMP / AUDIO OUT",
            "TP4/TP5/AUDIO_OUT ->\nAMP IN (START LOW!)",
            C_S4,
        ),
        (
            10.28,
            6.17,
            1.97,
            0.66,
            "16-SLOT INTERFACE",
            "R1-R6, SW1/SW2/SW3\n+ R61 100k null trimpot",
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
        ax.text(lx + 0.10, ly + lh - 0.15, ltitle, color=lcol, fontsize=7.6, fontweight="bold")
        ax.text(
            lx + 0.10, ly + 0.22, lbody, color=TEXT, fontsize=7.2, va="center", linespacing=1.22
        )

    def _draw_board(
        by: float,
        bh: float,
        bname: str,
        zones: list[tuple[float, float, str, str, str]],
        ic_bar: tuple[float, float, str, str],
    ) -> None:
        _card(ax, 0.35, by, 12.10, bh, accent="#475569", fill="#FFFFFF", lw=1.7)
        ax.add_patch(
            patches.Rectangle(
                (0.55, by + bh - 0.36),
                11.70,
                0.28,
                facecolor="#FEF2F2",
                edgecolor=C_PWR_POS,
                lw=0.9,
            )
        )
        ax.add_patch(
            patches.Rectangle(
                (0.55, by + 0.08), 11.70, 0.28, facecolor="#EFF6FF", edgecolor=C_PWR_NEG, lw=0.9
            )
        )
        ax.text(
            0.65,
            by + bh - 0.22,
            f"{bname} · Top: +12V (+) / GND (-)",
            color=C_PWR_POS,
            fontsize=7.6,
            fontweight="bold",
            va="center",
        )
        ax.text(
            0.65,
            by + 0.22,
            f"{bname} · Bot: -12V (+) / GND (-)",
            color=C_PWR_NEG,
            fontsize=7.6,
            fontweight="bold",
            va="center",
        )
        ax.plot(
            [6.40, 6.40], [by + bh - 0.39, by + bh - 0.04], color=C_S5, lw=1.4, ls="--", zorder=3
        )
        ax.plot([6.40, 6.40], [by + 0.04, by + 0.39], color=C_S5, lw=1.4, ls="--", zorder=3)
        ax.text(
            6.40,
            by + bh - 0.22,
            "BRIDGE SPLIT RAILS HERE!",
            color="#FFFFFF",
            fontsize=7.1,
            fontweight="bold",
            ha="center",
            va="center",
            zorder=10,
            bbox={"boxstyle": "round,pad=0.14", "facecolor": C_S5, "edgecolor": C_S5},
        )
        ax.text(
            6.40,
            by + 0.22,
            "BRIDGE SPLIT RAILS HERE!",
            color="#FFFFFF",
            fontsize=7.1,
            fontweight="bold",
            ha="center",
            va="center",
            zorder=10,
            bbox={"boxstyle": "round,pad=0.14", "facecolor": C_S5, "edgecolor": C_S5},
        )
        for zx, zw, ztitle, zcol, zbody in zones:
            _card(
                ax,
                zx,
                by + 0.44,
                zw,
                bh - 0.88,
                title=ztitle,
                accent=zcol,
                fill="#F8FAFC",
                title_fontsize=7.9,
            )
            ax.text(
                zx + 0.11,
                by + 0.44 + (bh - 1.18) / 2.0,
                zbody,
                color=TEXT,
                fontsize=7.2,
                va="center",
                linespacing=1.28,
            )
        ix, iw, ilbl, icol = ic_bar
        ax.add_patch(
            patches.Rectangle(
                (ix, by + 0.48), iw, 0.23, facecolor="#1E293B", edgecolor=icol, lw=1.1, zorder=8
            )
        )
        ax.text(
            ix + iw / 2,
            by + 0.595,
            ilbl,
            color="#FFFFFF",
            fontsize=6.5,
            fontweight="bold",
            ha="center",
            va="center",
            zorder=9,
        )

    board_a_zones = [
        (
            0.55,
            3.70,
            "STAGE 2A: Trigger, SW3 & ACC (Cols 1-20)",
            C_S2,
            "• R7/C1/R10/VD1 + SW3/R62/R63/C1B/VD21/22\n"
            "• R8 (100k), R9 (33k) thresh -> U2.2 (Board B)\n"
            "• R64 (+12V ACC), R15, VT4 (BC558B), R22 (3.3k)\n"
            "• R20, VT6 (BC548B), R27 -> TRIG_ACC_PULSE\n"
            "• [Stage 5A: R_LED_CHG..D_TRIG | 5B: V_EBO]",
        ),
        (
            4.40,
            3.75,
            "STAGE 2B: Tune CV & Pitch Env (Cols 22-40)",
            C_S2,
            "• R5 (TUNE CV), VD2, R16 (1M to -12V!)\n"
            "• VT1 (BC558B -> R2.1), VT5 (BC558B -> R1.1)\n"
            "• R19 (470R), VD3, C3 (470nF -> TP1)\n"
            "• R4 (TUNE DECAY), R25 (1k), VD5, R3, R30\n"
            "• SW1 (FM), R29 (100k), VD6 -> VCO1_PITCH_POS",
        ),
        (
            8.30,
            3.95,
            "STAGE 1: U1 Dual VCOs (Cols 42-63)",
            C_S1,
            "• U1 TL074 (Cols 48-54): C9/C10 100nF at 4 & 11!\n"
            "• VCO2 (U1C/B): R12/13/18, C2 (2.2nF), R14 (51k),\n"
            "  VT2, R17, R24/R26 + VT3/R11/R21 sync -> TP2/3\n"
            "• VCO1 (U1D/A): R32/33/39, C8 (330pF), R36 (51k),\n"
            "  VT7, R37, R42/R43 + VT8/R31/R40 sync -> TP4/8",
        ),
    ]
    _draw_board(
        3.22,
        2.68,
        "BOARD A (830-pt)",
        board_a_zones,
        (9.05, 2.85, "U1 TL074 (Cols 48-54: 1-7 Bot / 8-14 Top)", C_S1),
    )

    board_b_zones = [
        (
            0.55,
            3.75,
            "STAGE 3A: Sine Shaper & Click (Cols 1-20)",
            C_S3,
            "• VCO1_TRI (Board A) -> R44 (10k) -> SINE_OUT\n"
            "• R45 (2k) -> VT10 (BC548B) -> R47 (470k)\n"
            "• VD13 (TRIG_ACC_PULSE) -> C17 (5.6nF)\n"
            "• VD14 & VD15 antiparallel +-0.65V clip\n"
            "• VD16 (TRIG_RAW) -> R52 (39k) -> TP5",
        ),
        (
            4.45,
            3.75,
            "STAGE 3B: XOR Ring Mod & HPF (Cols 22-40)",
            C_S3,
            "• VCO2_SQR & VCO1_SQR -> VD8/10/11/12 bridge\n"
            "• R38 (100k), VT9 (BC558B), R41 (10k to -12V!)\n"
            "• C11/C16 (470pF), R46 (10k), R48 (200k) -> TP9\n"
            "• VT11 (BC548B C=+12V, E->R49 10k to -12V)\n"
            "• C18 (15nF -> TP6) -> R50 (18k) -> PULSE_OUT",
        ),
        (
            8.35,
            3.90,
            "STAGE 4: U2, Null & VCA (Cols 42-63)",
            C_S4,
            "• U2 TL074 (Cols 48-54): C12/C13 100nF at 4 & 11!\n"
            "• VD17 -> C19 (1uF), R6, R55, R57, VT13 (CV=GND)\n"
            "• U2B (+BUF TP7), U2C (R66/67), R61 (100k), R56\n"
            "• SW2 (SHAPE) -> R51 (2k) / R53 (47R)\n"
            "• VT12 (BC548B!), R54 -> U2D (R58 330k) -> R60",
        ),
    ]
    _draw_board(
        0.34,
        2.68,
        "BOARD B (830-pt)",
        board_b_zones,
        (9.10, 2.85, "U2 TL074 (Cols 48-54: 1-7 Bot / 8-14 Top)", C_S4),
    )

    fig.savefig(OUT_DIR / "04_labor_breadboard_floorplan.png", dpi=DPI)
    plt.close(fig)


def _draw_opamp(
    ax: plt.Axes, cx: float, cy: float, label: str, col: str, *, flip_inputs: bool = False
) -> None:
    """Draw a right-facing op-amp triangle centered at (cx, cy)."""
    pts = np.array([[cx - 0.28, cy + 0.25], [cx - 0.28, cy - 0.25], [cx + 0.28, cy]])
    ax.add_patch(patches.Polygon(pts, closed=True, facecolor="#FFFFFF", edgecolor=col, lw=1.7))
    top_sym, bot_sym = ("-", "+") if flip_inputs else ("+", "-")
    ax.text(cx - 0.21, cy + 0.10, top_sym, color=col, fontsize=8.5, fontweight="bold", va="center")
    ax.text(cx - 0.21, cy - 0.10, bot_sym, color=col, fontsize=8.5, fontweight="bold", va="center")
    ax.text(
        cx - 0.03, cy, label, color=TEXT, fontsize=6.9, fontweight="bold", ha="center", va="center"
    )


def _draw_tp(ax: plt.Axes, x: float, y: float, label: str, col: str) -> None:
    """Draw a test-point loop callout."""
    ax.add_patch(
        patches.Circle((x, y), 0.065, facecolor="#FEF08A", edgecolor=col, lw=1.3, zorder=8)
    )
    ax.text(
        x,
        y + 0.11,
        label,
        color=col,
        fontsize=6.7,
        fontweight="bold",
        ha="center",
        va="bottom",
        zorder=9,
    )


def build_05_schematics() -> None:
    """Diagram 5: Compact one-page stage-by-stage bench schematic cheat sheet."""
    w, h = 12.8, 8.4
    fig, ax = _setup_fig(
        w,
        h,
        "5. FM Drum Stage-by-Stage Bench Cheat Sheet (Stages 1 -> 4 + Stage 5)",
        "Pin-numbered mini-schematics for rapid breadboard wiring & probing "
        "(BAT54S & power entry omitted)",
    )

    _card(
        ax,
        0.35,
        4.25,
        5.92,
        3.15,
        title="Stage 1: Dual Hard-Synced VCOs & SW1 FM (U1A-D, VT2, VT7)",
        accent=C_S1,
    )
    _card(
        ax,
        6.53,
        4.25,
        5.92,
        3.15,
        title="Stage 2A/2B: Trig, ACC, Pitch Env & Tune CV (U2A, C3, VT1/4/5/6)",
        accent=C_S2,
    )
    _card(
        ax,
        0.35,
        0.35,
        5.92,
        3.68,
        title="Stage 3A/3B: Sine Shaper, Click, XOR Ring Mod & HPF (VT9-11)",
        accent=C_S3,
    )
    _card(
        ax,
        6.53,
        0.35,
        5.92,
        3.68,
        title="Stage 4: Decay Env, Bipolar Null (R61) & VT12 VCA (U2B-D)",
        accent=C_S4,
    )

    # --- STAGE 1 (Top-Left) ---
    ax.text(
        0.52,
        6.55,
        "VCO2 (Mod): R2 (TUNE 2) -> R12/R13 (100k)\n"
        "  U1C (9-, 10+ w/ R18 100k->GND, 8 OUT)\n"
        "  C2 = 2.2nF (9->8) | R14 = 51k -> VT2.C\n"
        "  VT2 (BC548B): E=GND, B<-R17 100k<-U1.7",
        color=TEXT,
        fontsize=7.0,
        va="center",
        linespacing=1.30,
    )
    _draw_opamp(ax, 4.18, 6.58, "U1C", C_S1, flip_inputs=True)
    _draw_tp(ax, 4.70, 6.58, "TP2", C_S1)
    _draw_opamp(ax, 5.45, 6.58, "U1B", C_S1, flip_inputs=False)
    ax.plot([4.46, 5.17], [6.58, 6.58], color=C_S1, lw=1.3)
    ax.text(
        5.45,
        6.12,
        "R24 100k->GND\nR26 100k (5->7)",
        color=MUTED,
        fontsize=6.5,
        ha="center",
    )
    _draw_tp(ax, 5.90, 6.58, "TP3", C_S1)

    ax.text(
        0.52,
        5.68,
        "FM & Carrier Sum: SW1 (1=TP2, 2=R29 100k, 3=GND)\n"
        "  R1 (TUNE 1) -> R28 33k -> VD6 (A->K) -> VCO1",
        color=C_S1,
        fontsize=7.0,
        fontweight="bold",
        va="center",
        linespacing=1.32,
        bbox={"boxstyle": "round,pad=0.10", "facecolor": "#EFF6FF", "edgecolor": C_S1},
    )

    ax.text(
        0.52,
        4.82,
        "VCO1 (Car): VD6.K -> R32/R33 (100k)\n"
        "  U1D (13-, 12+ w/ R39 100k->GND, 14 OUT)\n"
        "  C8 = 330pF (13->14) | R36 = 51k -> VT7.C\n"
        "  VT7: E=GND, B<-R37<-U1.1 | R42=68k, R43=100k",
        color=TEXT,
        fontsize=7.0,
        va="center",
        linespacing=1.30,
    )
    _draw_opamp(ax, 4.18, 4.86, "U1D", C_S1, flip_inputs=True)
    _draw_tp(ax, 4.70, 4.86, "TP4", C_S1)
    _draw_opamp(ax, 5.45, 4.86, "U1A", C_S1, flip_inputs=False)
    ax.plot([4.46, 5.17], [4.86, 4.86], color=C_S1, lw=1.3)
    _draw_tp(ax, 5.90, 4.86, "TP8", C_S1)

    # --- STAGE 2 (Top-Right) ---
    _draw_opamp(ax, 9.08, 6.45, "U2A", C_S2, flip_inputs=False)
    ax.text(8.74, 6.56, "3", fontsize=6.7, color=C_S2, fontweight="bold", ha="right")
    ax.text(8.74, 6.34, "2", fontsize=6.7, color=C_S2, fontweight="bold", ha="right")
    ax.text(9.40, 6.45, "1", fontsize=6.7, color=C_S2, fontweight="bold", ha="left")
    ax.text(
        6.72,
        6.52,
        "TRIG_IN->R7 100k, C1 10nF->U2.3\n"
        "R10 39k + VD1 (A=GND, K=3)\n"
        "SW3 (+12V)->R62 1k->C1B->VD22->3\n"
        "Thresh (2): R8 100k/R9 33k (~2.98V)",
        color=TEXT,
        fontsize=6.75,
        va="center",
        linespacing=1.28,
    )
    _draw_tp(ax, 9.58, 6.45, "TP_TRIG", C_S2)
    ax.text(
        10.12,
        6.42,
        "1 -> R20 10k -> TRIG_LEVEL\n"
        "R64 (+12V)->R15->VT4.B (C=GND)\n"
        "VT4.E -> R22 (3.3k!) -> LEVEL\n"
        "VT6 (C=+12V, E=TP_ACC, R27 100k)",
        color=TEXT,
        fontsize=6.75,
        va="center",
        linespacing=1.28,
        bbox={"boxstyle": "round,pad=0.10", "facecolor": "#FAF5FF", "edgecolor": C_S2},
    )
    ax.text(
        6.72,
        5.05,
        "Stage 2B — Tune CV Floor & Pitch Sweep Env:\n"
        "• R5 (TUNE CV) -> VD2 (A->K) -> R16 1M (-12V!) -> VT1.B & VT5.B (C=GND, E->R2.1/R1.1)\n"
        "• TRIG_RAW -> R19 470R -> VD3 -> C3 470nF (TP1) -> R4 (2+3)->R25 1k->GND\n"
        "• C3 -> VD5 -> R3 (B1M: 1+2->VD5.K, 3->R30 47k) -> VD6.A | VT3/VT8 hard-sync",
        color=TEXT,
        fontsize=6.85,
        va="center",
        linespacing=1.35,
        bbox={"boxstyle": "round,pad=0.12", "facecolor": "#FFFFFF", "edgecolor": C_S2},
    )

    # --- STAGE 3 (Bottom-Left) ---
    ax.text(
        0.52,
        3.02,
        "3A) Dynamic Sine Shaper & Click:\n"
        "• VCO1_TRI -> R44 (10k) -> SINE_OUT (TP5)\n"
        "• VCO1_TRI -> R45 (2k) -> VT10.C (BC548B, E=SINE_OUT)\n"
        "• TRIG_ACC_PULSE -> VD13 -> C17 (5.6nF) -> R47 (470k) -> VT10.B\n"
        "• VD14 & VD15 antiparallel to GND (+-0.65V soft clip)\n"
        "• Attack Click: TRIG_RAW -> VD16 (A->K) -> R52 (39k) -> SINE_OUT",
        color=TEXT,
        fontsize=6.9,
        va="center",
        linespacing=1.32,
        bbox={"boxstyle": "round,pad=0.12", "facecolor": "#F0FDFA", "edgecolor": C_S3},
    )
    ax.text(
        0.52,
        1.25,
        "3B) XOR Diode-Bridge Ring Mod & VT11 Sallen-Key HPF:\n"
        "• VD8 (VCO2->RM_TOP), VD10 (VCO1->RM_TOP) [K at RM_TOP!]\n"
        "• VD11 (RM_BOT->VCO2), VD12 (RM_BOT->VCO1) [A at RM_BOT!]\n"
        "• VT9 (BC558B PNP): E=RM_TOP, B<-R38 100k<-RM_BOT, C=RM_OUT (TP9)\n"
        "• R41 (10k): RM_OUT -> -12V!  |  C11 (470pF) -> C16 (470pF) -> VT11.B\n"
        "• R46 (10k): HP_MID->HP_EMIT | R48 (200k): VT11.B->GND | VT11: C=+12V, R49 10k->-12V\n"
        "• C18 (15nF) -> HP_OUT (TP6, fc=7.57 kHz) -> R50 (18k) -> PULSE_OUT (SW2.3)",
        color=TEXT,
        fontsize=6.8,
        va="center",
        linespacing=1.30,
        bbox={"boxstyle": "round,pad=0.12", "facecolor": "#FFFFFF", "edgecolor": C_S3},
    )

    # --- STAGE 4 (Bottom-Right) ---
    ax.text(
        6.72,
        3.08,
        "4A) Decay Env: TRIG_ACC_PULSE -> VD17 -> C19 (1uF) -> R6 (1, 2+3) -> R55 470k\n"
        "    R57 (4.7k) -> VT13.E (BC558B, C=GND, B=DECAY_CV=GND in Stg 4)\n"
        "4B) Bipolar Offset Null: DECAY_ENV -> U2B (5+, 6=7 TP7) -> R66 100k -> U2C (9-)\n"
        "    U2C (10+=GND, R67 100k 9->8) | R61 (100k): 1=+BUF, 3=-BUF, 2->R56 1M->U2.13",
        color=TEXT,
        fontsize=6.85,
        va="center",
        linespacing=1.33,
    )
    _draw_opamp(ax, 9.45, 1.85, "U2B", C_S4, flip_inputs=False)
    _draw_tp(ax, 9.95, 1.85, "TP7", C_S4)
    _draw_opamp(ax, 11.05, 1.85, "U2C", C_S4, flip_inputs=True)
    ax.plot([9.73, 10.77], [1.85, 1.85], color=C_S4, lw=1.2)
    ax.text(10.42, 1.66, "R66 100k", color=TEXT, fontsize=6.4, ha="center")
    ax.text(11.75, 1.85, "R61\n100k\n->R56", color=C_S4, fontsize=6.5, ha="center", va="center")

    _draw_opamp(ax, 10.65, 0.88, "U2D", C_S4, flip_inputs=True)
    _draw_tp(ax, 11.15, 0.88, "TP_VCA", C_S4)
    ax.text(
        6.72,
        0.92,
        "4C) VCA: SW2 (1=SINE, 3=PULSE, 2->R51 2k)\n"
        "    R53 47R->GND | VT12 (MUST BE BC548B!)\n"
        "    VT12.B <- R54 470k <- DECAY_ENV\n"
        "    U2D: 12+=GND, 13-=VT12.E+R56, R58=330k",
        color=TEXT,
        fontsize=6.85,
        va="center",
        linespacing=1.32,
        bbox={"boxstyle": "round,pad=0.10", "facecolor": "#FFF7ED", "edgecolor": C_S4},
    )
    ax.plot([10.93, 11.42], [0.88, 0.88], color=C_S4, lw=1.4)
    ax.text(
        11.48,
        0.88,
        "R60 1k ->\nAUDIO_OUT\n(AMP LOW!)",
        color=C_LABOR,
        fontsize=6.6,
        fontweight="bold",
        va="center",
    )

    fig.savefig(OUT_DIR / "05_stage_by_stage_schematics.png", dpi=DPI)
    plt.close(fig)


def build_06_waveforms() -> None:
    """Diagram 6: Computed FM Drum waveforms, HPF response & Stage 5A/5C audit A/B curves."""
    w, h = 12.8, 8.0
    fig = plt.figure(figsize=(w, h), dpi=DPI, facecolor=BG)

    fig.text(
        0.03,
        0.955,
        "6. Expected Scope Waveforms, Sallen-Key HPF & Stage 5 Audit Curves",
        fontsize=15.0,
        fontweight="bold",
        color=TEXT,
    )
    fig.text(
        0.03,
        0.922,
        "Computed from FM Drum equations: Dual VCOs + Pitch Env (A), VT11 HPF + Sine Shaper (B), "
        "Stage 5C R56 Null Range (C), and Stage 5A C_LED Droop (D)",
        fontsize=9.3,
        color=MUTED,
    )

    gs = fig.add_gridspec(
        2, 2, left=0.065, right=0.97, top=0.87, bottom=0.08, wspace=0.22, hspace=0.36
    )

    # Panel A: Pitch Envelope (TP1) + Hard-Synced VCO2/VCO1 FM
    ax1 = fig.add_subplot(gs[0, 0])
    t1 = np.linspace(0.0, 25.0, 1500)
    penv = 9.5 * np.exp(-t1 / 8.0)
    # VCO2 (~220 Hz mod) & VCO1 (~850 Hz + pitch env + linear FM)
    vco2_tri = 5.65 * (2.0 / np.pi) * np.arcsin(np.sin(2.0 * np.pi * 0.22 * t1))
    f_vco1 = 0.55 + 1.8 * np.exp(-t1 / 8.0) + 0.35 * np.maximum(0.0, vco2_tri / 5.65)
    phase1 = 2.0 * np.pi * np.cumsum(f_vco1) * (t1[1] - t1[0])
    vco1_tri = 4.57 * (2.0 / np.pi) * np.arcsin(np.sin(phase1))

    ax1.plot(t1, penv, color=C_S2, lw=1.9, label="TP1 Pitch Env (C3=470nF, R4 mid)")
    ax1.plot(t1, vco2_tri, color=C_S1, lw=1.4, ls="--", label="TP2 VCO2_TRI (+-5.65V, synced)")
    ax1.plot(t1, vco1_tri, color=C_S3, lw=1.2, alpha=0.88, label="TP4 VCO1_TRI (+-4.57V, FM+Sweep)")
    ax1.axhline(0.0, color=C_GND, lw=0.7, ls=":")
    ax1.set_title(
        "A. Stages 1-2B: Hard-Synced FM VCOs & Pitch Env",
        fontsize=10.1,
        fontweight="bold",
        color=TEXT,
    )
    ax1.set_xlabel("Time (ms)", fontsize=8.5)
    ax1.set_ylabel("Volts (V)", fontsize=8.5)
    ax1.set_ylim(-6.8, 11.2)
    ax1.grid(alpha=0.3)
    ax1.legend(fontsize=7.1, loc="upper right")

    # Panel B: VT11 Sallen-Key HPF Frequency Response (C11=C16=470pF, R46=10k, R48=200k)
    ax2 = fig.add_subplot(gs[0, 1])
    freqs = np.logspace(2.3, 4.7, 500)
    s = 1j * 2.0 * np.pi * freqs
    c_hp = 470e-12
    r46, r48 = 10e3, 200e3
    # Nodal response of unity-follower Sallen-Key HPF:
    vm_vb = 1.0 + 1.0 / (s * c_hp * r48)
    h_hp = 1.0 / (vm_vb + (vm_vb - 1.0) + (vm_vb - 1.0) / (s * c_hp * r46))
    mag_db = 20.0 * np.log10(np.abs(h_hp))

    ax2.semilogx(freqs, mag_db, color=C_S3, lw=2.2, label="VT11 Sallen-Key HPF (C=470pF)")
    ax2.axvline(7572.0, color=C_S4, lw=1.2, ls="--", label="fc = 7.57 kHz (ideal Q=2.24, +7.0 dB)")
    ax2.axhline(0.0, color=C_GND, lw=0.8, ls=":")
    ax2.text(
        245,
        -6.0,
        "TP5 SINE_OUT (Stage 3A):\n"
        "• VD14/15: +-0.65V soft clip\n"
        "• VT10/C17: 5.6nF harmonic swell\n"
        "• VD16/R52: +TRIG_RAW attack click",
        fontsize=7.3,
        color=TEXT,
        va="center",
        bbox={"boxstyle": "round,pad=0.20", "facecolor": "#F0FDFA", "edgecolor": C_S3},
    )
    ax2.set_title(
        "B. Stage 3B: VT11 Sallen-Key HPF Response (TP6)",
        fontsize=10.1,
        fontweight="bold",
        color=TEXT,
    )
    ax2.set_xlabel("Frequency (Hz)", fontsize=8.5)
    ax2.set_ylabel("Magnitude (dB)", fontsize=8.5)
    ax2.set_ylim(-36.0, 10.0)
    ax2.grid(True, which="both", alpha=0.28)
    ax2.legend(fontsize=7.1, loc="lower right")

    # Panel C: Stage 5C Bipolar VCA Null Range (R56 = 1M vs 470k vs 330k)
    ax3 = fig.add_subplot(gs[1, 0])
    vos_mv = np.linspace(-4.0, 4.0, 200)
    # Ebers-Moll VT12 baseline (+3.33 uA @ 0 mV, +10.11 uA @ -2 mV,
    # +13.64 uA @ -3 mV, +17.26 uA @ -4 mV)
    i_vca_ua = 3.33 - 3.35 * vos_mv + 0.032 * (vos_mv**2)
    r58 = 0.330  # MOhm -> uA * 0.330 = Volts
    thump_1m = np.where(
        np.abs(i_vca_ua) > 10.0, -(np.abs(i_vca_ua) - 10.0) * np.sign(i_vca_ua) * r58, 0.0
    )
    thump_470k = np.where(
        np.abs(i_vca_ua) > 21.28, -(np.abs(i_vca_ua) - 21.28) * np.sign(i_vca_ua) * r58, 0.0
    )
    thump_330k = np.where(
        np.abs(i_vca_ua) > 30.30, -(np.abs(i_vca_ua) - 30.30) * np.sign(i_vca_ua) * r58, 0.0
    )

    ax3.plot(vos_mv, thump_1m, color=C_S5, lw=2.2, label="Stock R56 = 1M (+-10uA: clips <=-2mV)")
    ax3.plot(vos_mv, thump_470k, color=C_S1, lw=2.0, ls="--", label="Fix R56 = 470k (+-21.3uA)")
    ax3.plot(vos_mv, thump_330k, color=C_LABOR, lw=2.0, ls=":", label="Fix R56 = 330k (+-30.3uA)")
    ax3.axvspan(-4.0, -2.0, color=C_S5, alpha=0.12)
    ax3.text(
        -3.05,
        -0.55,
        "Un-nullable\n(-2.4V thump\n@ -4 mV)",
        color=C_S5,
        fontsize=7.3,
        fontweight="bold",
        ha="center",
    )
    ax3.set_title(
        "C. Stage 5C Audit: Bipolar VCA Null vs U2D V_os",
        fontsize=10.1,
        fontweight="bold",
        color=TEXT,
    )
    ax3.set_xlabel("U2D Input Offset Voltage V_os (mV, TL074H max +-4 mV)", fontsize=8.3)
    ax3.set_ylabel("Residual TP_VCA Envelope Thump (V)", fontsize=8.3)
    ax3.set_ylim(-2.8, 0.5)
    ax3.grid(alpha=0.3)
    ax3.legend(fontsize=7.1, loc="lower right")

    # Panel D: Stage 5A C_LED Loading Droop & 3.3V Unaccented Dropout
    ax4 = fig.add_subplot(gs[1, 1])
    labels = [
        "+5V Acc\nV(C19) Peak",
        "+3.3V Acc\nV(C19) Peak",
        "+5V Unacc\nD_TRIG (mAx5)",
        "+3.3V Unacc\nD_TRIG (mAx5)",
    ]
    x = np.arange(len(labels))
    bw = 0.25
    baseline = [9.79, 6.87, 0.0, 0.0]
    bug_vals = [8.81, 5.89, 0.77 * 5.0, 0.0]
    fix_vals = [9.68, 6.75, 1.25 * 5.0, 0.90 * 5.0]

    b1 = ax4.bar(x - bw, baseline, width=bw, color=C_S1, label="Baseline (No LED)")
    b2 = ax4.bar(x, bug_vals, width=bw, color=C_S5, label="Current (1uF @ 100R)")
    b3 = ax4.bar(x + bw, fix_vals, width=bw, color=C_LABOR, label="Fix (1.5k + 100nF)")

    for idx_b, bars in enumerate((b1, b2, b3)):
        for i, bar in enumerate(bars):
            val = bar.get_height()
            if i < 2:
                txt = f"{val:.2f}V"
            elif idx_b == 0:
                txt = "N/A"
            elif idx_b == 1:
                txt = ".77mA" if i == 2 else "0mA!"
            else:
                txt = f"{val / 5.0:.1f}mA"
            ax4.text(
                bar.get_x() + bar.get_width() / 2.0,
                val + 0.14,
                txt,
                ha="center",
                va="bottom",
                fontsize=6.2,
                fontweight="bold",
                color=C_S5 if (idx_b == 1 and i == 3) else TEXT,
            )

    ax4.set_title(
        "D. Stage 5A Audit: C_LED Droop & 3.3V LED Dropout",
        fontsize=10.1,
        fontweight="bold",
        color=TEXT,
    )
    ax4.set_xticks(x)
    ax4.set_xticklabels(labels, fontsize=7.6)
    ax4.set_ylabel("C19 Peak (V) / LED Current (scaled x5)", fontsize=8.1)
    ax4.set_ylim(0.0, 11.4)
    ax4.grid(axis="y", alpha=0.3)
    ax4.legend(fontsize=7.0, loc="upper right")

    fig.savefig(OUT_DIR / "06_expected_waveforms_and_audit_ab.png", dpi=DPI)
    plt.close(fig)


def main() -> None:
    """Generate all six FM Drum breadboard verification diagrams."""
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

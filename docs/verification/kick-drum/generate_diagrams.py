"""Generate bench verification diagrams for the Konstruct-8 Kick Drum breadboard build."""

from __future__ import annotations

from pathlib import Path

import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT_DIR = Path(__file__).resolve().parent / "images"
DPI = 200

# Color palette
BG = "#FAFBFD"
CARD_BG = "#FFFFFF"
BORDER = "#CBD5E1"
TEXT = "#0F172A"
MUTED = "#475569"

C_PWR_POS = "#DC2626"  # +12V red
C_PWR_NEG = "#0284C7"  # -12V blue
C_GND = "#334155"  # GND dark slate
C_S1 = "#1D4ED8"  # Stage 1 Resonator & Decay (blue)
C_S2 = "#7C3AED"  # Stage 2 Trigger & Accent (purple)
C_S3 = "#0F766E"  # Stage 3 Pitch Env & Click (teal)
C_S4 = "#C2410C"  # Stage 4 Tone & Distortion (amber/orange)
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
        fontsize=16,
        fontweight="bold",
        va="center",
        family="DejaVu Sans",
    )
    ax.text(
        0.35,
        height - 0.64,
        subtitle,
        color="#CBD5E1",
        fontsize=10,
        va="center",
        family="DejaVu Sans",
    )
    ax.text(
        width - 0.35,
        height - 0.48,
        "Konstruct-8 Rebuild · Kick Drum",
        color="#94A3B8",
        fontsize=9.5,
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
    title_fontsize: float = 9.5,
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
    """Diagram 1: Verification roadmap, core signal flow, and breadboard scope."""
    w, h = 12.0, 7.2
    fig, ax = _setup_fig(
        w,
        h,
        "1. Kick Drum Verification Roadmap & Breadboard Signal Flow",
        "Incremental bring-up on Erica Synths EDU Labor: core voice + pot wiring first, "
        "optional protection omitted",
    )

    phases = [
        (
            0.35,
            "PHASE 1: Core Breadboard (Stages 0-4)",
            C_S1,
            "Verify ±12V rails, U1 (TL074), BJTs, core audio path,\n"
            "SW1 (SWEEP), SW2 (TRIG), and all 7 pots (R1-R7).\n"
            "Omit J_PWR, B5819W, 10R, BAT54S clamps & LED.",
        ),
        (
            4.20,
            "PHASE 2: Audit A/B Experiments (Stage 5)",
            C_S5,
            "Measure C14 (1uF) LED loading droop on TRIG_PULSE\n"
            "at +5V / +3.3V triggers; validate candidate LED fix.\n"
            "Test VD13-VD15 V_EBO clamping & leakage behavior.",
        ),
        (
            8.05,
            "PHASE 3: Post-Fab PCB Bench Bring-Up",
            C_LABOR,
            "Run Kick Drum Design Spec Bench Checks #1-#5 on\n"
            "assembled JLCPCB + Tayda board via RH-5001 loops:\n"
            "TP_P12, TP_N12, TP1-TP6, SW2, ACC & panel fit.",
        ),
    ]
    for px, ptitle, pcol, pbody in phases:
        _card(
            ax,
            px,
            5.10,
            3.60,
            1.10,
            title=ptitle,
            accent=pcol,
            fill="#FFFFFF",
            title_fontsize=9.2,
        )
        ax.text(px + 0.14, 5.48, pbody, color=TEXT, fontsize=8.4, va="center", linespacing=1.35)
    _arrow(ax, 3.97, 5.65, 4.18, 5.65, color=MUTED, lw=2.0)
    _arrow(ax, 7.82, 5.65, 8.03, 5.65, color=MUTED, lw=2.0)

    _card(
        ax,
        0.35,
        0.35,
        11.30,
        4.55,
        title="Signal Flow & Breadboard Scope (Stages 1 -> 4 + Stage 5 Experiments)",
        accent="#334155",
        fill="#F8FAFC",
    )

    _card(
        ax,
        0.55,
        2.90,
        2.15,
        1.45,
        title="Labor Utilities",
        accent=C_LABOR,
        fill="#F0FDF4",
        title_fontsize=9.2,
    )
    ax.text(
        0.67,
        3.50,
        "• ±12V / GND -> Rails\n"
        "• OSC (LFO Sq) -> TRIG\n"
        "• CV Knob -> PITCH CV / ACC\n"
        "• AMP / OUT -> Audio Monitor",
        color=TEXT,
        fontsize=8.2,
        va="center",
        linespacing=1.45,
    )

    _card(
        ax,
        0.55,
        0.55,
        2.15,
        2.10,
        title="Omitted (Core Build)",
        accent=C_OMIT,
        fill="#F1F5F9",
        dashed=True,
        title_fontsize=9.2,
    )
    ax.text(
        0.67,
        1.45,
        "• J_PWR, VD1/VD2, R14/15\n"
        "  (Handled by Labor PSU)\n"
        "• VD3 & VD5 (BAT54S)\n"
        "  (Safe w/ 0-10V Labor CV)\n"
        "• VD13-15 V_EBO (Stage 5B)\n"
        "• D_TRIG / VT6 (Stage 5A)",
        color=MUTED,
        fontsize=8.0,
        va="center",
        linespacing=1.40,
    )

    _card(
        ax,
        3.05,
        2.65,
        2.55,
        1.70,
        title="Stage 2: Trigger & Accent",
        accent=C_S2,
        fill="#FAF5FF",
        title_fontsize=9.2,
    )
    ax.text(
        3.17,
        3.35,
        "• C5/R10/VD9 + U1D Comp\n"
        "• SW2 Manual TRIG OR\n"
        "  (R32/R33/C5B/VD10/VD11)\n"
        "• R34 (+12V ACC normal)\n"
        "• VT1 (BC558B) + VT2 (BC548B)\n"
        "• TPs: TP1 (U1D.14), TP5 (VT2.E)",
        color=TEXT,
        fontsize=8.0,
        va="center",
        linespacing=1.35,
    )

    _card(
        ax,
        3.05,
        0.55,
        2.55,
        1.85,
        title="Stage 3: Pitch Env & Click",
        accent=C_S3,
        fill="#F0FDFA",
        title_fontsize=9.2,
    )
    ax.text(
        3.17,
        1.32,
        "• VD4 + C8A/B (220nF x2)\n"
        "• SW1 SWEEP (SHORT/LONG)\n"
        "• R5 (TUNE DECAY) + VT3 + R3\n"
        "• VT4 buf -> TP4 (PITCH_ENV)\n"
        "• C9/VD6/R23 Beater Click\n"
        "• VT5 + R4 (TUNE DEPTH)",
        color=TEXT,
        fontsize=8.0,
        va="center",
        linespacing=1.35,
    )

    _card(
        ax,
        6.00,
        2.45,
        2.65,
        1.90,
        title="Stage 1: Resonator & Decay",
        accent=C_S1,
        fill="#EFF6FF",
        title_fontsize=9.2,
    )
    ax.text(
        6.12,
        3.22,
        "• FIRST SOUND STAGE!\n"
        "• R21/R22 trig divider -> U1A.3\n"
        "• Bridged-T: C10/C11/R25/U1A\n"
        "• R2 (PITCH B250k) + R27 (10k)\n"
        "• Decay Loop: U1B + R1 (B1M)\n"
        "• TPs: TP2 (U1A.1), TP3 (U1B.7)",
        color=TEXT,
        fontsize=8.0,
        va="center",
        linespacing=1.35,
    )

    _card(
        ax,
        9.00,
        2.45,
        2.45,
        1.90,
        title="Stage 4: Tone & Drive",
        accent=C_S4,
        fill="#FFF7ED",
        title_fontsize=9.2,
    )
    ax.text(
        9.12,
        3.22,
        "• R6 (TONE B50k) + C12 (15nF)\n"
        "  [Flipped: CW = Bright!]\n"
        "• U1C Overdrive + R7 (A100k)\n"
        "• VD7/VD8 soft-clip + C13\n"
        "• R26 (1k) -> AUDIO_OUT\n"
        "• TP6 (U1C.8), 0V DC idle",
        color=TEXT,
        fontsize=8.0,
        va="center",
        linespacing=1.35,
    )

    _card(
        ax,
        6.00,
        0.55,
        5.45,
        1.65,
        title="Stage 5: Pre-Fab Audit Experiments (Before Ordering PCB)",
        accent=C_S5,
        fill="#FFF1F2",
        title_fontsize=9.2,
    )
    ax.text(
        6.14,
        1.20,
        "5A. D_TRIG Loading A/B: Add R35(100R)->VD12->C14(1uF)->VT6->D_TRIG on TP5.\n"
        "    Verify ~30-50% C8/TP5 droop & dark LED at +3.3V; test R35=2.2k / C14=100nF fix.\n"
        "5B. V_EBO & Leakage: Test VD13 (-0.65V idle on VT2.B), VD14 accent delta, and\n"
        "    VD15 leakage at +10V PITCH CV (1N5819 vs 1N4148 / small-signal Schottky).",
        color=TEXT,
        fontsize=7.8,
        va="center",
        linespacing=1.42,
    )

    _arrow(ax, 2.72, 3.65, 3.03, 3.65, color=C_LABOR, lw=2.0)
    _arrow(ax, 4.32, 2.63, 4.32, 2.42, color=C_S2, lw=1.8)
    _arrow(ax, 5.62, 3.55, 5.98, 3.55, color=C_S2, lw=1.8)
    _arrow(ax, 5.62, 1.75, 5.98, 2.75, color=C_S3, lw=1.8)
    _arrow(ax, 8.67, 3.45, 8.98, 3.45, color=C_S1, lw=1.8)
    _arrow(ax, 10.22, 4.37, 2.72, 4.10, color=C_S4, lw=1.5, ls="--", rad=0.14)
    ax.text(
        6.35,
        4.48,
        "AUDIO_OUT -> Labor AMP / OUT",
        color=C_S4,
        fontsize=8.2,
        fontweight="bold",
        ha="center",
        bbox={"boxstyle": "round,pad=0.18", "facecolor": "#FFF7ED", "edgecolor": C_S4, "lw": 0.8},
    )

    fig.savefig(OUT_DIR / "01_verification_roadmap_and_signal_flow.png", dpi=DPI)
    plt.close(fig)


def build_02_pinouts() -> None:
    """Diagram 2: Component pinouts workbench reference card."""
    w, h = 12.0, 7.2
    fig, ax = _setup_fig(
        w,
        h,
        "2. Component Pinouts Workbench Card (THT Equivalents)",
        "Verify orientation before power-on: TL074 DIP-14, BC548B/BC558B TO-92, diodes, "
        "caps, LED, and switches",
    )

    # Panel A: TL074 DIP-14
    _card(ax, 0.35, 0.40, 5.45, 5.80, title="TL074 (DIP-14) — Top View", accent=C_S1)
    ic_x, ic_y, ic_w, ic_h = 2.45, 1.48, 1.25, 4.00
    ax.add_patch(
        patches.Rectangle((ic_x, ic_y), ic_w, ic_h, facecolor="#1E293B", edgecolor="#0F172A", lw=2)
    )
    notch = patches.Wedge(
        (ic_x + ic_w / 2.0, ic_y + ic_h), 0.22, 180, 360, facecolor="#94A3B8", edgecolor="#0F172A"
    )
    ax.add_patch(notch)
    ax.text(
        ic_x + ic_w / 2.0,
        ic_y + ic_h / 2.0,
        "TL074\n(U1)\n\nTOP\nVIEW",
        color="#F8FAFC",
        fontsize=10,
        fontweight="bold",
        ha="center",
        va="center",
    )

    left_pins = [
        (1, "1OUT · RES_OUT (TP2)", C_S1),
        (2, "1IN- · RES_INV_IN", C_S1),
        (3, "1IN+ · RES_TRIG_IN", C_S1),
        (4, "VCC+ · +12V (+C6)", C_PWR_POS),
        (5, "2IN+ · GND", C_GND),
        (6, "2IN- · DECAY_INV_IN", C_S1),
        (7, "2OUT · DECAY_FB (TP3)", C_S1),
    ]
    right_pins = [
        (14, "4OUT · TRIG_COMP (TP1)", C_S2),
        (13, "4IN- · TRIG_THRESH", C_S2),
        (12, "4IN+ · TRIG_DIFF", C_S2),
        (11, "VCC- · -12V (+C7)", C_PWR_NEG),
        (10, "3IN+ · TONE_OUT", C_S4),
        (9, "3IN- · DIST_INV_IN", C_S4),
        (8, "3OUT · DIST_OUT (TP6)", C_S4),
    ]

    for i, (pnum, plabel, pcol) in enumerate(left_pins):
        py = ic_y + ic_h - 0.34 - i * 0.55
        ax.add_patch(
            patches.Rectangle(
                (ic_x - 0.22, py - 0.11), 0.22, 0.22, facecolor="#CBD5E1", edgecolor="#334155"
            )
        )
        ax.text(
            ic_x + 0.12,
            py,
            str(pnum),
            color="#FFFFFF",
            fontsize=8.5,
            fontweight="bold",
            va="center",
        )
        ax.text(
            ic_x - 0.30,
            py,
            plabel,
            color=pcol,
            fontsize=8.1,
            fontweight="bold",
            ha="right",
            va="center",
        )

    for i, (pnum, plabel, pcol) in enumerate(right_pins):
        py = ic_y + ic_h - 0.34 - i * 0.55
        ax.add_patch(
            patches.Rectangle(
                (ic_x + ic_w, py - 0.11), 0.22, 0.22, facecolor="#CBD5E1", edgecolor="#334155"
            )
        )
        ax.text(
            ic_x + ic_w - 0.12,
            py,
            str(pnum),
            color="#FFFFFF",
            fontsize=8.5,
            fontweight="bold",
            ha="right",
            va="center",
        )
        ax.text(
            ic_x + ic_w + 0.30,
            py,
            plabel,
            color=pcol,
            fontsize=8.1,
            fontweight="bold",
            ha="left",
            va="center",
        )

    ax.text(
        3.07,
        0.86,
        "2x TL072 Fallback: DA1 (U1A=1,2,3; U1B=7,6,5; V+=8, V-=4)\n"
        "+ DA2 (U1C=1,2,3; U1D=7,6,5; V+=8, V-=4).\n"
        "Stage 1 Note: Tie U1C (10->GND, 9->8) & U1D (12->GND, 13->14) as buffers!",
        color=MUTED,
        fontsize=7.3,
        ha="center",
        va="center",
        linespacing=1.32,
        bbox={"boxstyle": "round,pad=0.22", "facecolor": "#F1F5F9", "edgecolor": BORDER},
    )

    # Panel B: BJTs (BC548B & BC558B)
    _card(
        ax,
        6.05,
        3.40,
        5.60,
        2.80,
        title="BJTs (TO-92) — Flat Face Toward You, Legs Down",
        accent=C_S3,
    )

    for bx, name, role, col in [
        (6.65, "BC548B (NPN)", "VT2, VT4, VT5 (+VT6 Stage 5)", C_S3),
        (9.45, "BC558B (PNP)", "VT1, VT3", C_S2),
    ]:
        ax.add_patch(
            patches.Rectangle(
                (bx + 0.35, 4.82), 0.90, 0.50, facecolor="#334155", edgecolor="#0F172A", lw=1.5
            )
        )
        ax.text(
            bx + 0.80,
            5.07,
            name.split()[0],
            color="#FFFFFF",
            fontsize=9,
            fontweight="bold",
            ha="center",
            va="center",
        )
        ax.text(
            bx + 0.80,
            5.52,
            f"{name}\n{role}",
            color=col,
            fontsize=8.0,
            fontweight="bold",
            ha="center",
            va="center",
            linespacing=1.22,
        )
        for lx, lbl in [(0.50, "1: C"), (0.80, "2: B"), (1.10, "3: E")]:
            ax.plot([bx + lx, bx + lx], [4.82, 4.38], color="#64748B", lw=3)
            ax.text(
                bx + lx,
                4.22,
                lbl,
                color=TEXT,
                fontsize=8.3,
                fontweight="bold",
                ha="center",
            )

    ax.text(
        8.85,
        3.74,
        "WARNING: 2N3904 / 2N3906 have REVERSED pinout (1: E, 2: B, 3: C)!\n"
        "If substituting 2N3904/2N3906 on breadboard, rotate 180° (flat face away).",
        color=C_S5,
        fontsize=8.0,
        fontweight="bold",
        ha="center",
        va="center",
        bbox={"boxstyle": "round,pad=0.22", "facecolor": "#FFF1F2", "edgecolor": C_S5, "lw": 1.2},
    )

    # Panel C: Diodes, Caps, LED, Switches
    _card(
        ax,
        6.05,
        0.40,
        5.60,
        2.80,
        title="Diodes, Polarized Caps, LED & Switches",
        accent=C_S4,
    )

    ax.plot([6.30, 6.70], [2.45, 2.45], color="#64748B", lw=2)
    ax.add_patch(
        patches.Rectangle(
            (6.70, 2.33), 0.70, 0.24, facecolor="#FDBA74", edgecolor="#9A3412", lw=1.2
        )
    )
    ax.add_patch(patches.Rectangle((7.22, 2.33), 0.14, 0.24, facecolor="#0F172A", lw=0))
    ax.plot([7.40, 7.80], [2.45, 2.45], color="#64748B", lw=2)
    ax.text(6.70, 2.66, "A (Anode)", color=TEXT, fontsize=8, ha="center")
    ax.text(7.35, 2.66, "K (Band)", color=TEXT, fontsize=8, ha="center")
    ax.text(
        8.00,
        2.45,
        "1N4148 (VD4, VD6-11)\nBlack band = Cathode (K)",
        color=TEXT,
        fontsize=8.1,
        va="center",
    )

    ax.text(
        6.22,
        1.82,
        "• 47uF / 35V Electrolytic (C1, C2, optional): Long leg = (+), Stripe = (-)\n"
        "• WIMA MKS2 220nF Film (C8A, C8B) & C0G Ceramics: Non-polarized\n"
        "• 3mm LED (D_TRIG, Stage 5A): Long leg = Anode (+), Flat edge = Cathode (-)",
        color=TEXT,
        fontsize=7.9,
        va="center",
        linespacing=1.45,
    )

    ax.text(
        6.22,
        0.88,
        "• SW1 (SPDT ON-ON): Pin 2 (COM) -> C8B.1; Pin 1 -> GND; Pin 3 -> PITCH_ENV_CAP\n"
        "• SW2 (Tactile NO): Verify diagonally opposite legs with DMM (open idle, 0R pressed)",
        color=TEXT,
        fontsize=7.55,
        va="center",
        linespacing=1.42,
        bbox={"boxstyle": "round,pad=0.20", "facecolor": "#FFF7ED", "edgecolor": C_S4, "lw": 0.9},
    )

    fig.savefig(OUT_DIR / "02_component_pinouts_card.png", dpi=DPI)
    plt.close(fig)


def build_03_pots() -> None:
    """Diagram 3: Exact pin-by-pin potentiometer wiring guide for all 7 pots."""
    w, h = 12.6, 7.8
    fig, ax = _setup_fig(
        w,
        h,
        "3. Potentiometer Wiring Guide (All 7 Pots · CW = MORE)",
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
            "R1 · DECAY (B1M)",
            C_S1,
            "Stage 1",
            "2+3 TIED (R grows CW)",
            "Pin 1: DECAY_FB_OUT (U1B.7)\nPin 2+3: DECAY_INV_IN (U1B.6)",
            "CCW: 0R (tight thump)\nCW: 1M || 47k (long 808 boom)",
        ),
        (
            "R2 · PITCH (B250k)",
            C_S1,
            "Stage 1",
            "1+2 TIED (R drops CW)",
            "Pin 1+2: T_MID (C10/C11 mid)\nPin 3: R27 (10k -> GND)",
            "CCW: 250k (~21 Hz sub)\nCW: 0R (~106 Hz punch)",
        ),
        (
            "R3 · PITCH CV (B100k)",
            C_S3,
            "Stage 3",
            "VOLTAGE DIVIDER",
            "Pin 1: GND\nPin 2: VT3.B (PITCH_CV_BASE)\nPin 3: R20 (1k <- PITCH_CV_IN)",
            "CCW: 0% CV (0V floor)\nCW: 100% CV (raised floor)",
        ),
        (
            "R4 · TUNE DEPTH (B10k)",
            C_S3,
            "Stage 3",
            "1+2 TIED (R drops CW)",
            "Pin 1+2: R24 (2k <- VT5.E)\nPin 3: GND",
            "CCW: 10k (subtle sweep)\nCW: 0R (max laser sweep)",
        ),
        (
            "R5 · TUNE DECAY (B100k)",
            C_S3,
            "Stage 3",
            "2+3 TIED (R grows CW)",
            "Pin 1: R18 (10k <- C8A/B)\nPin 2+3: VT3.E (or VD15.A)",
            "CCW: 0R (~2.2 ms fast)\nCW: 100k (~24-48 ms slow)",
        ),
        (
            "R6 · TONE (B50k) [FLIPPED]",
            C_S4,
            "Stage 4",
            "1+2 TIED (CW = BRIGHT!)",
            "Pin 1+2: RES_OUT (U1A.1)\nPin 3: TONE_OUT (C12 & U1C.10)",
            "CCW: 50k (~212 Hz dark)\nCW: 0R (unfiltered bright)",
        ),
        (
            "R7 · DISTORTION (A100k)",
            C_S4,
            "Stage 4",
            "2+3 TIED (Gain grows CW)",
            "Pin 1: DIST_INV_IN (U1C.9)\nPin 2+3: DIST_OUT (U1C.8)",
            "CCW: 0R (1x clean sine)\nCW: 100k (~4x soft-clip)",
        ),
    ]

    positions = [
        (0.35, 3.05, 2.82, 2.45),
        (3.37, 3.05, 2.82, 2.45),
        (6.39, 3.05, 2.82, 2.45),
        (9.41, 3.05, 2.84, 2.45),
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
            fontsize=8.0,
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
            linespacing=1.4,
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
    """Diagram 4: Erica Synths Labor + 830-point breadboard layout floorplan."""
    w, h = 12.4, 7.2
    fig, ax = _setup_fig(
        w,
        h,
        "4. Erica Synths Labor & 830-Point Breadboard Floorplan",
        "Suggested zone allocation, split power-rail bridge check, and Labor patch hookup",
    )

    _card(ax, 0.35, 4.95, 11.70, 1.28, title="Erica Synths mki x es.EDU Labor Deck", accent=C_LABOR)
    labor_boxes = [
        (
            0.55,
            5.10,
            2.35,
            0.72,
            "POWER HEADER",
            "+12V -> Top (+)\nGND -> Top/Bot (-)\n-12V -> Bot (+)",
            C_PWR_POS,
        ),
        (
            3.10,
            5.10,
            2.25,
            0.72,
            "OSC (LFO SQUARE)",
            "1-2 Hz Square Out ->\nTRIG_IN (Stage 2)\n(or temp C5 Stage 1)",
            C_S2,
        ),
        (
            5.55,
            5.10,
            2.15,
            0.72,
            "CV / EG OUTPUTS",
            "CV (0..+5V) -> PITCH CV\n or ACC_IN test\nEG Gate -> ACC Gate",
            C_S3,
        ),
        (
            7.90,
            5.10,
            1.95,
            0.72,
            "AMP / AUDIO OUT",
            "R26 (1k) -> Labor\nAMP IN (Vol LOW!)\nHeadphones / Line",
            C_S4,
        ),
        (
            10.05,
            5.10,
            1.80,
            0.72,
            "16-SLOT INTERFACE",
            "Mount R1-R7 + SW1\n(+ extra breadboard\nfor overflow pots)",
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
        ax.text(lx + 0.10, ly + lh - 0.14, ltitle, color=lcol, fontsize=7.8, fontweight="bold")
        ax.text(
            lx + 0.10, ly + 0.25, lbody, color=TEXT, fontsize=7.4, va="center", linespacing=1.25
        )

    bx, by, bw, bh = 0.35, 0.45, 11.70, 4.25
    _card(ax, bx, by, bw, bh, accent="#475569", fill="#FFFFFF", lw=1.8)

    ax.add_patch(
        patches.Rectangle((0.60, 4.18), 11.20, 0.38, facecolor="#FEF2F2", edgecolor=C_PWR_POS, lw=1)
    )
    ax.add_patch(
        patches.Rectangle((0.60, 0.58), 11.20, 0.38, facecolor="#EFF6FF", edgecolor=C_PWR_NEG, lw=1)
    )

    ax.text(0.72, 4.42, "+12V Rail (+)", color=C_PWR_POS, fontsize=8.3, fontweight="bold")
    ax.text(0.72, 4.24, "GND Rail (-)", color=C_GND, fontsize=8.0, fontweight="bold")
    ax.text(0.72, 0.82, "-12V Rail (+)", color=C_PWR_NEG, fontsize=8.3, fontweight="bold")
    ax.text(0.72, 0.64, "GND Rail (-)", color=C_GND, fontsize=8.0, fontweight="bold")

    ax.plot([6.15, 6.15], [0.55, 4.60], color=C_S5, lw=1.5, ls="--", zorder=3)
    ax.text(
        6.15,
        4.48,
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
        6.15,
        0.66,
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
            0.60,
            2.65,
            "STAGE 2: Trigger (Cols 1-16)",
            C_S2,
            "• R8, C5, R10, VD9\n"
            "• R9, R11 (2.98V Thresh)\n"
            "• SW2 Manual TRIG OR\n"
            "  (R32/R33/C5B/VD10/11)\n"
            "• R34 (+12V ACC norm)\n"
            "• VT1 (BC558B), R12, R16\n"
            "• R13, R17, VT2 (BC548B)\n"
            "• [Stage 5A: VT6/D_TRIG]",
        ),
        (
            3.40,
            2.65,
            "STAGE 3: Pitch Env (Cols 18-32)",
            C_S3,
            "• VD4 -> PITCH_ENV_CAP\n"
            "• C8A (220nF) + C8B\n"
            "• SW1 SPDT (SHORT/LONG)\n"
            "• R18, R5 (TUNE DECAY)\n"
            "• VT3 (BC558B), R20, R3\n"
            "• VT4 (BC548B) -> TP4\n"
            "• C9, VD6, R23 (Click)\n"
            "• R19, VT5, R24, R4",
        ),
        (
            6.25,
            2.75,
            "STAGE 1: U1 & Tank (Cols 34-49)",
            C_S1,
            "• U1 TL074 straddles center\n"
            "  trench (Cols 38-44)!\n"
            "• C6/C7 100nF at pins 4,11\n"
            "• R21, R22 -> U1A.3\n"
            "• C10, C11 (15nF), R25 (1M)\n"
            "• R2 (PITCH), R27 (10k)\n"
            "• U1B (5,6,7), R29, R30,\n"
            "  R1 (DECAY), R28 (470k)",
        ),
        (
            9.15,
            2.65,
            "STAGE 4: Tone/Dist (Cols 51-63)",
            C_S4,
            "• R6 (TONE B50k, 1+2->RES)\n"
            "• C12 (15nF -> GND)\n"
            "• U1C (pins 8, 9, 10)\n"
            "• R31 (33k -> GND)\n"
            "• R7 (DIST A100k)\n"
            "• C13 (3.3nF), VD7 & VD8\n"
            "  anti-parallel 1N4148\n"
            "• R26 (1k) -> Labor AMP",
        ),
    ]

    for zx, zw, ztitle, zcol, zbody in zones:
        _card(
            ax,
            zx,
            1.12,
            zw,
            2.90,
            title=ztitle,
            accent=zcol,
            fill="#F8FAFC",
            title_fontsize=8.2,
        )
        ax.text(zx + 0.12, 2.52, zbody, color=TEXT, fontsize=7.9, va="center", linespacing=1.35)

    # Wide DIP-14 callout box cleanly inside Zone 3
    ax.add_patch(
        patches.Rectangle((6.45, 1.18), 2.35, 0.28, facecolor="#1E293B", edgecolor=C_S1, lw=1.2)
    )
    ax.text(
        7.62,
        1.32,
        "U1 TL074 (Pins 1-7 Bot / 8-14 Top)",
        color="#FFFFFF",
        fontsize=6.9,
        fontweight="bold",
        ha="center",
        va="center",
    )

    fig.savefig(OUT_DIR / "04_labor_breadboard_floorplan.png", dpi=DPI)
    plt.close(fig)


def _draw_opamp(ax: plt.Axes, cx: float, cy: float, label: str, col: str) -> None:
    """Draw a right-facing op-amp triangle centered at (cx, cy)."""
    pts = np.array([[cx - 0.32, cy + 0.30], [cx - 0.32, cy - 0.30], [cx + 0.32, cy]])
    ax.add_patch(patches.Polygon(pts, closed=True, facecolor="#FFFFFF", edgecolor=col, lw=1.8))
    ax.text(cx - 0.24, cy + 0.13, "+", color=col, fontsize=9, fontweight="bold", va="center")
    ax.text(cx - 0.24, cy - 0.13, "-", color=col, fontsize=10, fontweight="bold", va="center")
    ax.text(
        cx - 0.04, cy, label, color=TEXT, fontsize=7.5, fontweight="bold", ha="center", va="center"
    )


def _draw_tp(ax: plt.Axes, x: float, y: float, label: str, col: str) -> None:
    """Draw a test-point loop callout."""
    ax.add_patch(patches.Circle((x, y), 0.08, facecolor="#FEF08A", edgecolor=col, lw=1.5, zorder=8))
    ax.text(
        x,
        y + 0.13,
        label,
        color=col,
        fontsize=7.3,
        fontweight="bold",
        ha="center",
        va="bottom",
    )


def build_05_schematics() -> None:
    """Diagram 5: Clean stage-by-stage schematic sheets for breadboard assembly."""
    w, h = 12.6, 8.2
    fig, ax = _setup_fig(
        w,
        h,
        "5. Stage-by-Stage Breadboard Schematics (With Pin Numbers & Values)",
        "Build and verify Stages 1 -> 2 -> 3 -> 4 in order; "
        "dashed nodes mark optional Stage 5 tests",
    )

    quads = [
        (0.35, 3.85, 5.80, 3.30, "STAGE 1: Bridged-T Resonator (U1A) & Decay Loop (U1B)", C_S1),
        (6.45, 3.85, 5.80, 3.30, "STAGE 2: Trigger Comparator (U1D), SW2 & Accent (VT1/VT2)", C_S2),
        (0.35, 0.35, 5.80, 3.30, "STAGE 3: Pitch Envelope (VT3/4/5), SW1 SWEEP & Click", C_S3),
        (6.45, 0.35, 5.80, 3.30, "STAGE 4: Tone LPF (Flipped R6), Soft-Clip (U1C) & Output", C_S4),
    ]
    for qx, qy, qw, qh, qtitle, qcol in quads:
        _card(ax, qx, qy, qw, qh, title=qtitle, accent=qcol, title_fontsize=9.2)

    # --- STAGE 1 (Top-Left) ---
    _draw_opamp(ax, 2.85, 5.60, "U1A", C_S1)
    ax.text(2.47, 5.75, "3", fontsize=7.5, color=C_S1, fontweight="bold", ha="right")
    ax.text(2.47, 5.42, "2", fontsize=7.5, color=C_S1, fontweight="bold", ha="right")
    ax.text(3.22, 5.65, "1", fontsize=7.5, color=C_S1, fontweight="bold", ha="left")

    # Trigger input cleanly separated from R21 box
    ax.plot([1.05, 2.53], [5.72, 5.72], color=TEXT, lw=1.2)
    ax.text(
        0.52,
        6.08,
        "TRIG_PULSE\n(Temp: OSC->10nF)",
        color=C_S2,
        fontsize=7.0,
        fontweight="bold",
        va="center",
    )
    ax.plot([0.85, 1.05], [5.85, 5.72], color=C_S2, lw=1.2)
    ax.text(
        1.50,
        5.72,
        "R21 100k",
        color=TEXT,
        fontsize=7.2,
        ha="center",
        va="center",
        bbox={"boxstyle": "round,pad=0.12", "facecolor": "#EFF6FF", "edgecolor": C_S1},
    )
    ax.plot([2.02, 2.02], [5.72, 5.18], color=TEXT, lw=1.2)
    ax.text(1.94, 5.38, "R22\n14k (15k)", color=TEXT, fontsize=6.9, ha="right", va="center")
    ax.text(2.02, 5.02, "GND", color=C_GND, fontsize=7.2, fontweight="bold", ha="center")

    # Bridged-T loop around U1A
    ax.plot(
        [2.53, 2.25, 2.25, 3.55, 3.55, 3.17],
        [5.46, 5.46, 6.45, 6.45, 5.60, 5.60],
        color=C_S1,
        lw=1.3,
    )
    ax.text(
        2.90,
        6.53,
        "R25 1M (Pin 2 <-> Pin 1)",
        color=C_S1,
        fontsize=7.4,
        fontweight="bold",
        ha="center",
    )
    ax.plot([2.25, 3.55], [6.08, 6.08], color=TEXT, lw=1.3)
    ax.text(
        2.56,
        6.18,
        "C10 15nF",
        color=TEXT,
        fontsize=7.0,
        ha="center",
        bbox={"boxstyle": "round,pad=0.08", "facecolor": "#FFFFFF", "edgecolor": C_S1},
    )
    ax.text(
        3.24,
        6.18,
        "C11 15nF",
        color=TEXT,
        fontsize=7.0,
        ha="center",
        bbox={"boxstyle": "round,pad=0.08", "facecolor": "#FFFFFF", "edgecolor": C_S1},
    )

    # T_MID node going straight down to a clean junction bar at y=4.75
    ax.plot([2.90, 2.90], [6.08, 4.18], color=C_S1, lw=1.4)
    ax.text(
        2.90,
        5.94,
        "T_MID",
        color=C_S1,
        fontsize=7.2,
        fontweight="bold",
        ha="center",
        bbox={"boxstyle": "round,pad=0.08", "facecolor": "#EFF6FF", "edgecolor": C_S1},
    )
    # Place R2 and VT5 callouts cleanly to the left of the T_MID vertical line
    ax.text(
        2.78,
        4.80,
        "R2 PITCH (B250k):\n1+2->T_MID, 3->R27 10k->GND",
        color=TEXT,
        fontsize=6.9,
        ha="right",
        va="center",
        linespacing=1.25,
        bbox={"boxstyle": "round,pad=0.12", "facecolor": "#FFFFFF", "edgecolor": BORDER},
    )
    ax.plot([2.78, 2.90], [4.76, 4.76], color=TEXT, lw=1.0)
    ax.text(
        2.78,
        4.42,
        "<- From VT5.C & R23 (Stage 3)",
        color=C_S3,
        fontsize=7.0,
        fontweight="bold",
        ha="right",
        va="center",
    )
    ax.plot([2.78, 2.90], [4.42, 4.42], color=C_S3, lw=1.1)
    _draw_tp(ax, 3.72, 5.60, "TP2", C_S1)

    # U1B Decay Loop
    _draw_opamp(ax, 5.05, 5.20, "U1B", C_S1)
    ax.text(4.68, 5.33, "5 GND", fontsize=7.0, color=C_GND, fontweight="bold", ha="right")
    ax.text(4.68, 5.06, "6", fontsize=7.4, color=C_S1, fontweight="bold", ha="right")
    ax.text(5.42, 5.20, "7", fontsize=7.4, color=C_S1, fontweight="bold", ha="left")
    ax.plot([3.55, 4.73], [5.60, 5.07], color=TEXT, lw=1.2)
    ax.text(
        4.12,
        5.50,
        "R29 47k",
        color=TEXT,
        fontsize=7.0,
        ha="center",
        bbox={"boxstyle": "round,pad=0.08", "facecolor": "#FFFFFF", "edgecolor": BORDER},
    )
    ax.plot([4.64, 4.64, 5.55, 5.55, 5.37], [5.07, 5.90, 5.90, 5.20, 5.20], color=C_S1, lw=1.2)
    ax.text(
        5.10,
        6.00,
        "R30 47k || R1 DECAY B1M\n(1->7, 2+3->6)",
        color=C_S1,
        fontsize=7.0,
        fontweight="bold",
        ha="center",
    )
    _draw_tp(ax, 5.75, 5.20, "TP3", C_S1)
    ax.plot([5.55, 5.55, 2.90], [5.20, 4.18, 4.18], color=C_S1, lw=1.2, ls="-.")
    ax.text(
        4.25,
        4.26,
        "R28 470k (DECAY_FB -> T_MID)",
        color=C_S1,
        fontsize=7.2,
        fontweight="bold",
        ha="center",
    )

    # --- STAGE 2 (Top-Right) ---
    _draw_opamp(ax, 9.10, 5.90, "U1D", C_S2)
    ax.text(8.73, 6.03, "12", fontsize=7.2, color=C_S2, fontweight="bold", ha="right")
    ax.text(8.73, 5.77, "13", fontsize=7.2, color=C_S2, fontweight="bold", ha="right")
    ax.text(9.45, 5.98, "14", fontsize=7.2, color=C_S2, fontweight="bold", ha="left")

    ax.text(
        6.58,
        6.25,
        "TRIG_IN -> R8 100k->GND\nC5 10nF -> TRIG_DIFF (12)\nR10 39k + VD9 (A=GND,K=12)",
        color=TEXT,
        fontsize=6.9,
        va="center",
        linespacing=1.32,
    )
    ax.plot([8.28, 8.78], [6.03, 6.03], color=C_S2, lw=1.3)
    ax.text(
        6.58,
        5.22,
        "SW2 Manual TRIG (+12V->SW2):\nR32 1k -> R33 100k->GND\nC5B 10nF -> VD10->GND + VD11->12",
        color=TEXT,
        fontsize=7.0,
        va="center",
        linespacing=1.30,
        bbox={"boxstyle": "round,pad=0.14", "facecolor": "#FAF5FF", "edgecolor": C_S2},
    )
    ax.text(
        8.25,
        4.42,
        "Thresh (Pin 13): R11 100k (+12V) / R9 33k (GND) = ~2.98V",
        color=C_S2,
        fontsize=7.2,
        fontweight="bold",
        ha="center",
    )
    _draw_tp(ax, 9.65, 5.90, "TP1", C_S2)

    ax.text(
        9.86,
        5.55,
        "14 -> R13 100k -> TRIG_LEVEL\n"
        "R17 120k (TRIG_LEVEL -> GND)\n"
        "VT2 (BC548B): C=+12V, B=TRIG_LEVEL\n"
        "  E = TRIG_PULSE (TP5)\n\n"
        "ACC: R34 100k (+12V normal)\n"
        "-> R12 1k -> VT1.B (BC558B, C=GND)\n"
        "VT1.E -> R16 22k -> TRIG_LEVEL",
        color=TEXT,
        fontsize=7.1,
        va="center",
        linespacing=1.35,
        bbox={"boxstyle": "round,pad=0.16", "facecolor": "#FFFFFF", "edgecolor": C_S2},
    )

    # --- STAGE 3 (Bottom-Left) ---
    ax.text(
        0.55,
        2.05,
        "1) Charge & SW1 SWEEP:\n"
        "   TRIG_PULSE -> VD4 (A->K) -> PITCH_ENV_CAP\n"
        "   C8A 220nF -> GND\n"
        "   SW1 (2=C8B 220nF, 1=GND, 3=PITCH_ENV_CAP)\n\n"
        "2) Decay & PITCH CV Clamp:\n"
        "   CAP -> R18 10k -> R5 (TUNE DECAY B100k) -> VT3.E\n"
        "   VT3 (BC558B): C=GND, B=R3.2 (PITCH CV B100k)\n"
        "   R3.1=GND, R3.3=R20 1k <- PITCH_CV_IN\n\n"
        "3) Buffer, Click & Pitch Shunt:\n"
        "   CAP -> VT4.B (BC548B, C=+12V, E=TP4 PITCH_ENV)\n"
        "   Click: TP4 -> C9 5.6nF -> VD6(A,K=GND) -> R23 1M -> T_MID\n"
        "   Shunt: TP4 -> R19 100k -> VT5.B (C=T_MID)\n"
        "   VT5.E -> R24 2k -> R4 (TUNE DEPTH B10k) -> GND",
        color=TEXT,
        fontsize=7.4,
        va="center",
        linespacing=1.33,
    )

    # --- STAGE 4 (Bottom-Right) ---
    _draw_opamp(ax, 9.75, 1.95, "U1C", C_S4)
    ax.text(9.38, 2.12, "10", fontsize=7.2, color=C_S4, fontweight="bold", ha="right")
    ax.text(9.38, 1.78, "9", fontsize=7.2, color=C_S4, fontweight="bold", ha="right")
    ax.text(10.12, 1.95, "8", fontsize=7.2, color=C_S4, fontweight="bold", ha="left")

    ax.plot([7.25, 9.43], [2.08, 2.08], color=C_S4, lw=1.4)
    ax.text(
        6.62,
        2.08,
        "RES_OUT\n(U1A.1)",
        color=C_S1,
        fontsize=7.2,
        fontweight="bold",
        va="center",
    )
    ax.text(
        7.95,
        2.12,
        "R6 TONE B50k\n(1+2->RES, 3->10)",
        color=C_S4,
        fontsize=7.0,
        fontweight="bold",
        ha="center",
        va="center",
        bbox={"boxstyle": "round,pad=0.14", "facecolor": "#FFF7ED", "edgecolor": C_S4},
    )
    ax.plot([8.68, 8.68], [2.08, 1.48], color=TEXT, lw=1.2)
    ax.text(8.62, 1.32, "C12 15nF -> GND", color=TEXT, fontsize=7.0, ha="right")

    ax.plot([9.43, 9.10, 9.10], [1.82, 1.82, 1.00], color=TEXT, lw=1.2)
    ax.text(9.10, 0.84, "R31 33k -> GND", color=TEXT, fontsize=7.0, ha="center")

    ax.plot([9.22, 9.22, 10.35, 10.35, 10.07], [1.82, 2.82, 2.82, 1.95, 1.95], color=C_S4, lw=1.3)
    ax.text(
        9.78,
        2.93,
        "R7 DIST A100k (1->9, 2+3->8)\n|| C13 3.3nF || VD7 & VD8 (anti-parallel 1N4148)",
        color=C_S4,
        fontsize=7.0,
        fontweight="bold",
        ha="center",
    )
    _draw_tp(ax, 10.58, 1.95, "TP6", C_S4)
    ax.plot([10.35, 11.45], [1.95, 1.95], color=TEXT, lw=1.4)
    ax.text(
        11.08,
        2.08,
        "R26 1k",
        color=TEXT,
        fontsize=7.1,
        fontweight="bold",
        ha="center",
        bbox={"boxstyle": "round,pad=0.10", "facecolor": "#FFFFFF", "edgecolor": C_S4},
    )
    ax.text(
        11.45,
        1.76,
        "AUDIO_OUT ->\nLabor AMP/OUT",
        color=C_LABOR,
        fontsize=7.1,
        fontweight="bold",
        ha="center",
        va="top",
    )

    fig.savefig(OUT_DIR / "05_stage_by_stage_schematics.png", dpi=DPI)
    plt.close(fig)


def build_06_waveforms() -> None:
    """Diagram 6: Computed expected scope waveforms and Stage 5A audit A/B plot."""
    w, h = 12.4, 7.4
    fig = plt.figure(figsize=(w, h), dpi=DPI, facecolor=BG)

    fig.text(
        0.03,
        0.955,
        "6. Expected Scope Waveforms & Stage 5A Audit Verification Curves",
        fontsize=15.5,
        fontweight="bold",
        color=TEXT,
    )
    fig.text(
        0.03,
        0.922,
        "Reference plots for Labor Scope / bench oscilloscope: comparator, pitch envelope, "
        "bridged-T overdrive, and C14 loading",
        fontsize=9.8,
        color=MUTED,
    )

    gs = fig.add_gridspec(
        2, 2, left=0.065, right=0.97, top=0.87, bottom=0.08, wspace=0.22, hspace=0.34
    )

    # Panel A: Stage 2 Trigger & Accent
    ax1 = fig.add_subplot(gs[0, 0])
    t1 = np.linspace(-0.2, 1.2, 600)
    trig_diff = np.where(t1 >= 0, 5.0 * np.exp(-t1 / 0.39), 0.0)
    comp = np.where((t1 >= 0) & (trig_diff >= 2.98), 11.4, -11.4)
    pulse_acc = np.where((t1 >= 0) & (trig_diff >= 2.98), 5.8, 0.0)
    pulse_unacc = np.where((t1 >= 0) & (trig_diff >= 2.98), 1.45, 0.0)

    ax1.plot(t1, comp, color="#94A3B8", lw=1.4, ls="--", label="TP1: U1D.14 (±11.4V)")
    ax1.plot(t1, trig_diff, color=C_S2, lw=2.0, label="TRIG_DIFF (tau=0.39ms)")
    ax1.axhline(2.98, color=C_S5, lw=1.0, ls=":", label="Thresh 2.98V")
    ax1.plot(t1, pulse_acc, color=C_S1, lw=2.2, label="TP5 Accented (~5.8V)")
    ax1.plot(t1, pulse_unacc, color=C_S3, lw=2.0, label="TP5 Unaccented (~1.45V)")
    ax1.set_title(
        "A. Stage 2: Trigger & Accent (TP1, TP5)", fontsize=10.5, fontweight="bold", color=TEXT
    )
    ax1.set_xlabel("Time (ms)", fontsize=8.5)
    ax1.set_ylabel("Volts (V)", fontsize=8.5)
    ax1.set_ylim(-12.5, 13.0)
    ax1.grid(alpha=0.3)
    ax1.legend(fontsize=7.3, loc="lower right", ncol=2)

    # Panel B: Stage 3 Pitch Envelope
    ax2 = fig.add_subplot(gs[0, 1])
    t2 = np.linspace(0, 80, 500)
    v_short = 4.4 * np.exp(-t2 / 12.0)
    v_long = 4.4 * np.exp(-t2 / 24.0)
    v_cv = 2.6 + 1.8 * np.exp(-t2 / 12.0)

    ax2.plot(t2, v_short, color=C_S3, lw=2.2, label="SW1 SHORT (220nF)")
    ax2.plot(t2, v_long, color=C_S1, lw=2.2, label="SW1 LONG (440nF, 2x sweep)")
    ax2.plot(t2, v_cv, color=C_S4, lw=1.8, ls="--", label="PITCH CV +2V (+0.6V floor)")
    ax2.set_title(
        "B. Stage 3: Pitch Envelope Buffer (TP4 / VT4.E)",
        fontsize=10.5,
        fontweight="bold",
        color=TEXT,
    )
    ax2.set_xlabel("Time (ms)", fontsize=8.5)
    ax2.set_ylabel("Volts (V)", fontsize=8.5)
    ax2.set_ylim(-0.2, 5.2)
    ax2.grid(alpha=0.3)
    ax2.legend(fontsize=7.6, loc="upper right")

    # Panel C: Stage 1 & 4 Bridged-T vs Soft-Clip Output
    ax3 = fig.add_subplot(gs[1, 0])
    t3 = np.linspace(0, 140, 1400)
    freq_t = 48.0 + 140.0 * np.exp(-t3 / 15.0)
    phase = 2.0 * np.pi * np.cumsum(freq_t) * (t3[1] - t3[0]) / 1000.0
    res_out = 3.2 * np.exp(-t3 / 52.0) * np.sin(phase)
    raw_gain = 3.6 * res_out
    dist_out = (
        np.where(
            np.abs(raw_gain) > 1.2,
            np.sign(raw_gain) * (1.2 + 0.7 * np.tanh((np.abs(raw_gain) - 1.2) / 1.5)),
            raw_gain,
        )
        * 2.2
    )

    ax3.plot(t3, res_out, color=C_S1, lw=1.7, label="TP2: RES_OUT (Bridged-T Sine)")
    ax3.plot(t3, dist_out, color=C_S4, lw=1.5, alpha=0.9, label="TP6: DIST_OUT (R7 CW Soft-Clip)")
    ax3.axhline(0.0, color=C_GND, lw=0.8, ls=":")
    ax3.set_title(
        "C. Stages 1 & 4: Resonator vs Soft-Clip Out (TP2, TP6)",
        fontsize=10.5,
        fontweight="bold",
        color=TEXT,
    )
    ax3.set_xlabel("Time (ms)", fontsize=8.5)
    ax3.set_ylabel("Volts (V)", fontsize=8.5)
    ax3.set_ylim(-5.2, 5.2)
    ax3.grid(alpha=0.3)
    ax3.legend(fontsize=7.6, loc="upper right")

    # Panel D: Stage 5A Audit A/B (C14 loading on C8)
    ax4 = fig.add_subplot(gs[1, 1])
    labels = ["+5V Acc\n(SHORT)", "+5V Acc\n(LONG)", "+3.3V Acc\n(SHORT)"]
    x = np.arange(len(labels))
    bw = 0.25
    unloaded = [4.21, 4.10, 3.13]
    bug_c14 = [2.77, 2.31, 1.59]
    fix_rc = [4.08, 3.96, 3.01]

    b1 = ax4.bar(x - bw, unloaded, width=bw, color=C_S1, label="Baseline (No LED)")
    b2 = ax4.bar(x, bug_c14, width=bw, color=C_S5, label="Current blocks.py (100R + 1uF)")
    b3 = ax4.bar(x + bw, fix_rc, width=bw, color=C_LABOR, label="Candidate Fix (2.2k + 100nF)")

    for bars in (b1, b2, b3):
        for bar in bars:
            val = bar.get_height()
            ax4.text(
                bar.get_x() + bar.get_width() / 2.0,
                val + 0.08,
                f"{val:.2f}V",
                ha="center",
                va="bottom",
                fontsize=7.2,
                fontweight="bold",
                color=TEXT,
            )

    ax4.set_title(
        "D. Stage 5A Audit A/B: C8 Pitch Cap Peak (V_max)",
        fontsize=10.5,
        fontweight="bold",
        color=TEXT,
    )
    ax4.set_xticks(x)
    ax4.set_xticklabels(labels, fontsize=8.5)
    ax4.set_ylabel("Peak C8 Voltage (V)", fontsize=8.5)
    ax4.set_ylim(0.0, 5.7)
    ax4.grid(axis="y", alpha=0.3)
    ax4.legend(fontsize=7.3, loc="upper right")

    fig.savefig(OUT_DIR / "06_expected_waveforms_and_audit_ab.png", dpi=DPI)
    plt.close(fig)


def main() -> None:
    """Generate all six Kick Drum breadboard verification diagrams."""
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

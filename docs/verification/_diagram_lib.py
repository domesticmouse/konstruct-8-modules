"""Shared Matplotlib palette and drawing primitives for breadboard verification diagrams."""

from __future__ import annotations

import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

DPI = 200

# Shared verification palette
BG = "#FAFBFD"
CARD_BG = "#FFFFFF"
BORDER = "#CBD5E1"
TEXT = "#0F172A"
MUTED = "#475569"

C_PWR_POS = "#DC2626"  # +12V red
C_PWR_NEG = "#0284C7"  # -12V blue
C_GND = "#334155"  # GND dark slate
C_S1 = "#1D4ED8"  # Stage 1 (blue)
C_S2 = "#7C3AED"  # Stage 2 (purple)
C_S3 = "#0F766E"  # Stage 3 (teal)
C_S4 = "#C2410C"  # Stage 4 (amber/orange)
C_S5 = "#BE123C"  # Stage 5 Audit / Warnings (crimson)
C_OMIT = "#94A3B8"  # Omitted for breadboard (slate gray)
C_LABOR = "#15803D"  # Erica Synths Labor utilities (green)


def setup_fig(
    width: float,
    height: float,
    title: str,
    subtitle: str,
    *,
    module_name: str,
    title_fontsize: float = 15.0,
    subtitle_fontsize: float = 9.6,
    badge_fontsize: float = 9.3,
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
        fontsize=title_fontsize,
        fontweight="bold",
        va="center",
        family="DejaVu Sans",
    )
    ax.text(
        0.35,
        height - 0.64,
        subtitle,
        color="#CBD5E1",
        fontsize=subtitle_fontsize,
        va="center",
        family="DejaVu Sans",
    )
    ax.text(
        width - 0.35,
        height - 0.48,
        f"Konstruct-8 Rebuild · {module_name}",
        color="#94A3B8",
        fontsize=badge_fontsize,
        ha="right",
        va="center",
        family="DejaVu Sans",
    )
    return fig, ax


def card(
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


def arrow(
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


def draw_opamp(
    ax: plt.Axes,
    cx: float,
    cy: float,
    label: str,
    color: str,
    *,
    flip_inputs: bool = False,
    half_w: float = 0.30,
    half_h: float = 0.25,
    lw: float = 1.4,
    sign_dx: float = 0.24,
    sign_dy: float = 0.11,
    top_sign_fs: float = 8.0,
    bot_sign_fs: float = 8.5,
    label_dx: float = 0.04,
    label_fs: float = 6.6,
) -> None:
    """Draw a compact right-facing op-amp triangle centered at (cx, cy)."""
    pts = np.array([[cx - half_w, cy + half_h], [cx - half_w, cy - half_h], [cx + half_w, cy]])
    ax.add_patch(patches.Polygon(pts, closed=True, facecolor="#FFFFFF", edgecolor=color, lw=lw))
    top_sign = "-" if flip_inputs else "+"
    bot_sign = "+" if flip_inputs else "-"
    ax.text(
        cx - sign_dx,
        cy + sign_dy,
        top_sign,
        fontsize=top_sign_fs,
        fontweight="bold",
        color=color,
        va="center",
    )
    ax.text(
        cx - sign_dx,
        cy - sign_dy,
        bot_sign,
        fontsize=bot_sign_fs,
        fontweight="bold",
        color=color,
        va="center",
    )
    ax.text(
        cx - label_dx,
        cy,
        label,
        fontsize=label_fs,
        fontweight="bold",
        color=TEXT,
        va="center",
        ha="center",
    )


def draw_tp_circle(
    ax: plt.Axes,
    x: float,
    y: float,
    label: str,
    color: str,
    *,
    radius: float = 0.07,
    lw: float = 1.4,
    label_dy: float = 0.13,
    fontsize: float = 6.9,
    text_zorder: int | None = 9,
) -> None:
    """Draw a yellow circle test-point callout with an above label."""
    ax.add_patch(
        patches.Circle((x, y), radius, facecolor="#FEF08A", edgecolor=color, lw=lw, zorder=8)
    )
    text_kwargs: dict[str, object] = {}
    if text_zorder is not None:
        text_kwargs["zorder"] = text_zorder
    ax.text(
        x,
        y + label_dy,
        label,
        color=color,
        fontsize=fontsize,
        fontweight="bold",
        ha="center",
        va="bottom",
        **text_kwargs,
    )


def draw_tp_badge(
    ax: plt.Axes,
    x: float,
    y: float,
    label: str,
    color: str,
    *,
    fontsize: float = 6.5,
) -> None:
    """Draw a highlighted rounded pill test-point badge."""
    ax.text(
        x,
        y,
        label,
        color="#FFFFFF",
        fontsize=fontsize,
        fontweight="bold",
        ha="center",
        va="center",
        bbox={"boxstyle": "round,pad=0.14", "facecolor": color, "edgecolor": color},
    )

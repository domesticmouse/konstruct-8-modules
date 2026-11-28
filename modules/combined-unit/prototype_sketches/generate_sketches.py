#!/usr/bin/env python3
"""Generate Dark Techno / Brutalist 54 HP SVG sketches for Combined Unit Variants B and C."""

from __future__ import annotations

import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[3]
PROTO_HTML = REPO_ROOT / "modules" / "combined-unit" / "prototype_panel_feasibility.html"
SKETCH_ROOT = Path(__file__).resolve().parent

sys.path.insert(0, str(REPO_ROOT / ".agents" / "skills" / "eurorack-brutalist-panel" / "scripts"))
import vc_panel_lib as vpl  # noqa: E402

CAP_DIN_COND = 0.712
CAP_DIN_ALT = 0.720
CAP_MENLO = 0.728

OUT_IDS = {
    "K_XS4",
    "S_XS5",
    "H_XS5",
    "F_XS5",
    "M_XS6",
    "M_XS8",
    "M_XS10",
    "M_XS5",
}


def load_prototype_data() -> dict[str, Any]:
    html = PROTO_HTML.read_text(encoding="utf-8")
    m = re.search(
        r'<script id="variant-data" type="application/json">\s*(\{.*?\})\s*</script>',
        html,
        re.S,
    )
    if not m:
        raise RuntimeError(f"Could not find variant-data JSON in {PROTO_HTML}")
    return json.loads(m.group(1))


def build_panel_spec(constants: dict[str, Any], variant: dict[str, Any]) -> dict[str, Any]:
    """Create machine-readable panel_svg_spec.md JSON dict matching prototype coordinates."""
    slots = []
    idx = 1
    for hy in constants["m3_ys"]:
        for hx in variant["m3_xs"]:
            slots.append(
                {
                    "ref": f"H{idx}",
                    "local_x": float(hx),
                    "local_y": float(hy),
                    "width_mm": float(constants["m3_slot_w"]),
                    "height_mm": float(constants["m3_slot_h"]),
                }
            )
            idx += 1

    comps: list[dict[str, Any]] = []
    for el in variant["elements"]:
        t = el["type"]
        base = {
            "ref": el["id"],
            "label": el["label"],
            "section": el["section"],
            "local_x": float(el["x"]),
            "local_y": float(el["y"]),
        }
        if t == "pot":
            comps.append(
                {
                    **base,
                    "kind": "pot",
                    "drill_mm": 7.2,
                    "keepout_mm": 11.0,
                    "max_knob_mm": 14.0,
                    "grounded": True,
                }
            )
        elif t == "toggle":
            comps.append(
                {
                    **base,
                    "kind": "switch_submini",
                    "drill_mm": 5.2,
                    "keepout_mm": 8.2,
                    "grounded": True,
                }
            )
        elif t in ("jack", "trs"):
            comps.append(
                {
                    **base,
                    "kind": "jack",
                    "drill_mm": 6.2,
                    "keepout_mm": 9.5,
                    "grounded": True,
                }
            )
        elif t == "button":
            comps.append(
                {
                    **base,
                    "kind": "button",
                    "drill_mm": 12.5,
                    "keepout_mm": 13.0,
                    "grounded": False,
                }
            )
        elif t == "led":
            comps.append(
                {
                    **base,
                    "kind": "led",
                    "drill_mm": 3.2,
                    "keepout_mm": 4.0,
                    "grounded": False,
                }
            )
    for so in variant["standoffs"]:
        comps.append(
            {
                "ref": so["id"],
                "label": so["id"],
                "section": "MOUNT",
                "kind": "standoff",
                "local_x": float(so["x"]),
                "local_y": float(so["y"]),
                "drill_mm": 3.2,
                "keepout_mm": 6.5,
                "grounded": False,
            }
        )

    return {
        "module": f"combined-unit-{variant['key']}",
        "hp": 54,
        "canvas": {
            "width_mm": float(constants["panel_w"]),
            "height_mm": float(constants["panel_h"]),
            "rail_keepout_y_mm": {"top": [0.0, 7.5], "bottom": [121.0, 128.5]},
        },
        "fabrication_rules": {
            "copper_edge_pullback_mm": 0.60,
            "silk_edge_inset_mm": 0.50,
            "silk_to_mask_min_gap_mm": 0.20,
        },
        "mounting_slots": slots,
        "components": comps,
    }


def write_spec_md(spec: dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    body = (
        f"# {spec['module']} — Panel SVG Spec (Prototype)\n\n"
        "```json\n"
        f"{json.dumps(spec, indent=2)}\n"
        "```\n"
    )
    path.write_text(body, encoding="utf-8")


def draw_centered_text(
    sb: vpl.StepBuilder,
    cx: float,
    cy: float,
    text: str,
    size_mm: float,
    color: str,
    font: str = "DIN Condensed",
    style: str = "Bold",
    cap_ratio: float = CAP_DIN_COND,
    justify: str = "center",
    tracking: int | None = None,
) -> str:
    y_base = cy + 0.5 * cap_ratio * size_mm
    return sb.text_outlined(
        cx,
        y_base,
        text,
        font=font,
        style=style,
        size_mm=size_mm,
        color=color,
        justify=justify,
        tracking=tracking,
    )


def draw_inverted_pill(
    sb: vpl.StepBuilder,
    cx: float,
    cy: float,
    w_mm: float,
    h_mm: float,
    text: str,
    text_size_mm: float,
    fill_color: str,
    chamfer_tl: float = 0.0,
    chamfer_tr: float = 0.0,
    chamfer_br: float = 0.0,
    chamfer_bl: float = 0.0,
) -> None:
    pts = vpl.chamfer_rect_points(
        cx - w_mm / 2.0,
        cy - h_mm / 2.0,
        cx + w_mm / 2.0,
        cy + h_mm / 2.0,
        tl=chamfer_tl,
        tr=chamfer_tr,
        br=chamfer_br,
        bl=chamfer_bl,
    )
    pill_id = sb.polygon_fill(pts, fill_color)
    txt_id = draw_centered_text(
        sb,
        cx,
        cy,
        text,
        size_mm=text_size_mm,
        color=vpl.COLOR_BLACK,
        font="DIN Condensed",
        style="Bold",
        cap_ratio=CAP_DIN_COND,
    )
    sb.minus_front(pill_id, txt_id)


def draw_arrow_right(
    sb: vpl.StepBuilder, cx: float, cy: float, length_mm: float, color: str
) -> None:
    half = length_mm / 2.0
    sb.line_stroke_outlined(cx - half, cy, cx + half - 0.65, cy, 0.34, color, cap="butt")
    head = [
        (cx + half - 0.85, cy - 0.60),
        (cx + half, cy),
        (cx + half - 0.85, cy + 0.60),
    ]
    sb.polygon_fill(head, color)


def draw_arrow_down(
    sb: vpl.StepBuilder, cx: float, cy: float, length_mm: float, color: str
) -> None:
    half = length_mm / 2.0
    sb.line_stroke_outlined(cx, cy - half, cx, cy + half - 0.55, 0.32, color, cap="butt")
    head = [
        (cx - 0.55, cy + half - 0.72),
        (cx + 0.55, cy + half - 0.72),
        (cx, cy + half),
    ]
    sb.polygon_fill(head, color)


def draw_pot_ticks_and_label(
    sb: vpl.StepBuilder,
    layers: dict[str, str],
    cx: float,
    cy: float,
    label: str,
    label_size_mm: float = 1.95,
    label_offset_y: float = -8.75,
) -> None:
    # 11 ticks from -150 to +150 deg (0 deg = 12 o'clock)
    sb.set_current_layer(layers["silks"])
    for deg in range(-150, 150, 30):
        ang = math.radians(deg - 90.0)
        is_major = deg in (-150, 0)
        r0 = 6.32 if is_major else 6.48
        r1 = 7.45 if is_major else 7.22
        sw = 0.25 if is_major else 0.18
        sb.line_stroke_outlined(
            cx + r0 * math.cos(ang),
            cy + r0 * math.sin(ang),
            cx + r1 * math.cos(ang),
            cy + r1 * math.sin(ang),
            sw,
            vpl.COLOR_SILK_PREVIEW,
            cap="butt",
        )
    draw_centered_text(
        sb,
        cx,
        cy + label_offset_y,
        label,
        size_mm=label_size_mm,
        color=vpl.COLOR_SILK_PREVIEW,
        font="DIN Condensed",
        style="Bold",
        cap_ratio=CAP_DIN_COND,
    )

    # ENIG Gold +150 deg max-extreme wedge tick
    sb.set_current_layer(layers["mask"])
    ang_max = math.radians(150.0 - 90.0)
    sb.line_stroke_outlined(
        cx + 6.30 * math.cos(ang_max),
        cy + 6.30 * math.sin(ang_max),
        cx + 7.60 * math.cos(ang_max),
        cy + 7.60 * math.sin(ang_max),
        0.34,
        vpl.COLOR_MASK_GOLD,
        cap="butt",
    )


def draw_button_c_bracket(
    sb: vpl.StepBuilder,
    layers: dict[str, str],
    cx: float,
    cy: float,
    label_x: float,
    label_y: float,
    label_text: str,
    justify: str = "right",
) -> None:
    """Chamfered ENIG Gold open-right C-bracket clearing 6.75 mm NPTH pullback & right LED."""
    sb.set_current_layer(layers["mask"])
    r = 7.20
    pts: list[tuple[float, float]] = []
    # Open on the right (-42 deg to +42 deg omitted) -> draw from 48 deg around left to 312 deg
    for deg in range(52, 310, 12):
        rad = math.radians(deg)
        pts.append((cx + r * math.cos(rad), cy + r * math.sin(rad)))
    sb.polygon_stroke_outlined(
        pts,
        0.38,
        vpl.COLOR_MASK_GOLD,
        closed=False,
        align="center",
        join="miter",
        cap="butt",
    )
    sb.set_current_layer(layers["silks"])
    draw_centered_text(
        sb,
        label_x,
        label_y,
        label_text,
        size_mm=1.85,
        color=vpl.COLOR_SILK_PREVIEW,
        font="DIN Condensed",
        style="Bold",
        cap_ratio=CAP_DIN_COND,
        justify=justify,
    )


def draw_led_bezel(
    sb: vpl.StepBuilder, layers: dict[str, str], cx: float, cy: float, label: str | None = None
) -> None:
    sb.set_current_layer(layers["mask"])
    pts = vpl.regular_polygon_points(cx, cy, radius=2.52, sides=8, rot_deg=22.5)
    sb.polygon_stroke_outlined(
        pts,
        0.34,
        vpl.COLOR_MASK_GOLD,
        closed=True,
        align="center",
        join="miter",
    )
    if label:
        sb.set_current_layer(layers["silks"])
        draw_centered_text(
            sb,
            cx,
            cy + 3.65,
            label,
            size_mm=1.65,
            color=vpl.COLOR_SILK_PREVIEW,
            font="DIN Alternate",
            style="Bold",
            cap_ratio=CAP_DIN_ALT,
        )


def draw_top_and_bottom_chrome(
    sb: vpl.StepBuilder,
    layers: dict[str, str],
    variant_key: str,
    footer_tag: str,
) -> None:
    # Top rail left title slab (clear of X=7.50 and X=134.5/139.58 M3 washer sweeps)
    sb.set_current_layer(layers["mask"])
    slab_pts = vpl.chamfer_rect_points(14.5, 1.15, 125.0, 5.75, tr=1.2, bl=1.2)
    slab_id = sb.polygon_fill(slab_pts, vpl.COLOR_MASK_GOLD)
    title_id = draw_centered_text(
        sb,
        69.75,
        3.45,
        "KONSTRUCT-8 // ANALOG DRUM SYSTEM",
        size_mm=3.05,
        color=vpl.COLOR_BLACK,
        font="DIN Condensed",
        style="Bold",
        cap_ratio=CAP_DIN_COND,
        tracking=40,
    )
    sb.minus_front(slab_id, title_id)

    # Top rail right 4-Voice Hero Emblem (X = 148..258 mm, Y = 1.25..5.65 mm)
    # 1) Kick damped sweep bars
    for i, h in enumerate((4.0, 3.1, 2.2, 1.5, 1.0)):
        bx = 152.0 + i * 3.0
        sb.rect_fill(bx, 5.55 - h, 2.0, h, vpl.COLOR_MASK_GOLD)
    # 2) Snare stepped burst
    for i, h in enumerate((1.3, 3.7, 2.0, 4.1, 1.6, 3.0, 1.2)):
        bx = 174.0 + i * 2.3
        sb.rect_fill(bx, 5.55 - h, 1.4, h, vpl.COLOR_MASK_GOLD)
    # 3) Hi-Hat 6-oscillator comb
    for i in range(6):
        bx = 197.0 + i * 2.2
        sb.rect_fill(bx, 1.45, 1.1, 4.1, vpl.COLOR_MASK_GOLD)
    # 4) FM ring-mod chevron waves
    fm_pts = [
        (216.0, 5.3), (220.0, 1.6), (224.0, 5.3), (228.0, 1.6),
        (232.0, 5.3), (236.0, 1.6), (240.0, 5.3),
    ]
    sb.polygon_stroke_outlined(fm_pts, 0.48, vpl.COLOR_MASK_GOLD, closed=False, join="miter", cap="butt")
    # 5) Mixer summing frame glyph
    mix_pts = vpl.chamfer_rect_points(245.5, 1.45, 257.5, 5.55, tl=0.9, br=0.9)
    sb.polygon_stroke_outlined(mix_pts, 0.42, vpl.COLOR_MASK_GOLD, closed=True, align="inside")
    sb.rect_fill(247.5, 3.15, 8.0, 0.70, vpl.COLOR_MASK_GOLD)

    # Top rail hairline silkscreen rule (Y = 7.05 mm clears Y = 6.50 mm M3 washer sweep)
    sb.set_current_layer(layers["silks"])
    sb.line_stroke_outlined(2.0, 7.05, 272.0, 7.05, 0.22, vpl.COLOR_SILK_PREVIEW, cap="butt")

    # Bottom rail footer (clear of M3 washers at 7.50, 134.5/139.58, 266.58)
    sb.set_current_layer(layers["silks"])
    sb.line_stroke_outlined(2.0, 121.35, 272.0, 121.35, 0.22, vpl.COLOR_SILK_PREVIEW, cap="butt")
    draw_centered_text(
        sb,
        15.0,
        125.1,
        "4-VOICE ANALOG PERCUSSION + SUMMING MIXER // SEMI-MODULAR",
        size_mm=1.80,
        color=vpl.COLOR_SILK_PREVIEW,
        font="Menlo",
        style="Bold",
        cap_ratio=CAP_MENLO,
        justify="left",
    )
    draw_centered_text(
        sb,
        249.5,
        125.1,
        footer_tag,
        size_mm=2.05,
        color=vpl.COLOR_SILK_PREVIEW,
        font="Menlo",
        style="Bold",
        cap_ratio=CAP_MENLO,
        justify="right",
    )

    sb.set_current_layer(layers["mask"])
    reg_pts = vpl.chamfer_rect_points(252.0, 123.0, 256.4, 127.0, tr=0.9, bl=0.9)
    sb.polygon_fill(reg_pts, vpl.COLOR_MASK_GOLD)


def draw_variant_b(sb: vpl.StepBuilder, layers: dict[str, str], variant: dict[str, Any]) -> None:
    draw_top_and_bottom_chrome(sb, layers, "B", "DM // 54HP · B-COCKPIT")

    # Segmented ENIG Gold vertical edge rails
    sb.set_current_layer(layers["mask"])
    for x_rail in (1.05, 272.95):
        for y0, y1 in ((7.8, 69.5), (71.5, 85.8), (87.8, 120.4)):
            sb.line_stroke_outlined(x_rail, y0, x_rail, y1, 0.42, vpl.COLOR_MASK_GOLD, cap="butt")

    # 5 Upper Knob Deck section headers (Y = 8.4..10.8 mm)
    sections = [
        ("KICK", 3.2, 63.0),
        ("SNARE", 65.5, 104.0),
        ("HI-HAT", 106.5, 145.0),
        ("FM DRUM", 147.5, 192.0),
        ("MIXER", 194.5, 270.8),
    ]
    for title, x0, x1 in sections:
        sb.set_current_layer(layers["silks"])
        draw_centered_text(
            sb,
            x0 + 1.5,
            9.55,
            title,
            size_mm=2.20,
            color=vpl.COLOR_SILK_PREVIEW,
            font="DIN Condensed",
            style="Bold",
            cap_ratio=CAP_DIN_COND,
            justify="left",
        )
        sb.set_current_layer(layers["mask"])
        bar_x0 = x0 + 14.5
        if bar_x0 < x1 - 2.0:
            sb.line_stroke_outlined(bar_x0, 9.55, x1, 9.55, 0.42, vpl.COLOR_MASK_GOLD, cap="butt")

    # Subtle vertical bay hairlines between upper knob bays
    sb.set_current_layer(layers["silks"])
    for vx in (64.25, 105.25, 146.25, 193.25):
        sb.line_stroke_outlined(vx, 8.2, vx, 68.8, 0.20, vpl.COLOR_SILK_PREVIEW, cap="butt")

    # Two horizontal gold bus bars framing the Trigger Strip
    sb.set_current_layer(layers["mask"])
    sb.line_stroke_outlined(2.0, 70.1, 272.0, 70.1, 0.48, vpl.COLOR_MASK_GOLD, cap="butt")
    # Bus bar 2 at Y=86.65 broken around the 4 TRIG button C-brackets (cx ± 7.8)
    btn_xs = sorted(el["x"] for el in variant["elements"] if el["type"] == "button")
    cur_x = 2.0
    for bx in btn_xs:
        if bx - 7.8 > cur_x + 1.0:
            sb.line_stroke_outlined(cur_x, 86.65, bx - 7.8, 86.65, 0.48, vpl.COLOR_MASK_GOLD, cap="butt")
        cur_x = bx + 7.8
    sb.line_stroke_outlined(cur_x, 86.65, 272.0, 86.65, 0.48, vpl.COLOR_MASK_GOLD, cap="butt")

    # Output Bay Gold frame around LINE & PHONES TRS (X=242.5..270.0, Y=104.2..119.8)
    sb.set_current_layer(layers["mask"])
    out_frame = vpl.chamfer_rect_points(242.5, 104.2, 270.0, 119.8, tl=1.5, br=1.5)
    sb.polygon_stroke_outlined(out_frame, 0.45, vpl.COLOR_MASK_GOLD, closed=True, align="inside")
    sb.line_stroke_outlined(256.25, 104.65, 256.25, 119.35, 0.42, vpl.COLOR_MASK_GOLD, cap="butt")

    # Render all 73 elements
    for el in variant["elements"]:
        t = el["type"]
        cx, cy = float(el["x"]), float(el["y"])
        lbl = el["label"]
        if t == "pot":
            draw_pot_ticks_and_label(sb, layers, cx, cy, lbl, label_size_mm=1.95, label_offset_y=-8.65)
        elif t == "toggle":
            sb.set_current_layer(layers["silks"])
            if lbl == "SWEEP":
                up_t, dn_t = "LONG", "SHORT"
            elif lbl == "FM":
                up_t, dn_t = "FM ON", "OFF"
            else:
                up_t, dn_t = "PULSE", "SINE"
            draw_centered_text(sb, cx, cy - 5.2, up_t, 1.75, vpl.COLOR_SILK_PREVIEW)
            draw_centered_text(sb, cx, cy + 5.2, dn_t, 1.75, vpl.COLOR_SILK_PREVIEW)
        elif t == "button":
            tag = {"KICK": "K-TRIG", "SNARE": "S-TRIG", "HHAT": "H-TRIG", "FM": "FM-TRIG"}[el["section"]]
            draw_button_c_bracket(sb, layers, cx, cy, cx - 8.2, cy, tag, justify="right")
        elif t == "led":
            draw_led_bezel(sb, layers, cx, cy, label=("SIG" if lbl == "SIG" else None))
        elif t in ("jack", "trs"):
            is_row4 = cy < 100.0
            ly = 88.55 if is_row4 else 117.35
            if el["id"] in OUT_IDS:
                sb.set_current_layer(layers["silks"])
                draw_inverted_pill(
                    sb,
                    cx,
                    ly,
                    w_mm=9.4,
                    h_mm=2.55,
                    text=lbl,
                    text_size_mm=1.75,
                    fill_color=vpl.COLOR_SILK_PREVIEW,
                    chamfer_tl=0.5 if el["id"] == "M_XS5" else 0.0,
                    chamfer_tr=0.5 if el["id"] != "M_XS5" else 0.0,
                    chamfer_br=0.5 if el["id"] == "M_XS5" else 0.0,
                    chamfer_bl=0.5 if el["id"] != "M_XS5" else 0.0,
                )
            else:
                sb.set_current_layer(layers["silks"])
                draw_centered_text(sb, cx, ly, lbl, 1.75, vpl.COLOR_SILK_PREVIEW)

    # ACC cascade arrows in open gaps on Row 5 (17.0 mm inter-voice gap -> 7.5 mm between nuts!)
    sb.set_current_layer(layers["mask"])
    for ax in (48.0, 94.0, 140.0):
        draw_arrow_right(sb, ax, 110.5, 4.6, vpl.COLOR_MASK_GOLD)


def draw_variant_c(sb: vpl.StepBuilder, layers: dict[str, str], variant: dict[str, Any]) -> None:
    draw_top_and_bottom_chrome(sb, layers, "C", "DM // 54HP · C-MATRIX")

    # Segmented ENIG Gold vertical edge rails
    sb.set_current_layer(layers["mask"])
    for x_rail in (1.05, 272.95):
        ys = ((7.8, 34.5), (36.5, 59.5), (61.5, 84.5), (86.5, 120.2)) if x_rail < 10 else ((7.8, 52.5), (54.5, 120.2))
        for y0, y1 in ys:
            sb.line_stroke_outlined(x_rail, y0, x_rail, y1, 0.42, vpl.COLOR_MASK_GOLD, cap="butt")

    # Left 4 Horizontal Lane Dividers (ENIG Gold)
    sb.set_current_layer(layers["mask"])
    for ly in (35.5, 60.5, 85.5):
        sb.line_stroke_outlined(2.0, ly, 152.0, ly, 0.44, vpl.COLOR_MASK_GOLD, cap="butt")

    # L-frame separating Mixer & 4x8 Matrix from Left Voice Lanes
    sb.line_stroke_outlined(154.0, 53.3, 272.0, 53.3, 0.48, vpl.COLOR_MASK_GOLD, cap="butt")
    sb.line_stroke_outlined(153.5, 53.3, 153.5, 119.5, 0.48, vpl.COLOR_MASK_GOLD, cap="butt")

    # Top-right MIXER header (Y = 9.4 mm)
    sb.set_current_layer(layers["silks"])
    draw_centered_text(sb, 167.0, 9.45, "MIXER", 2.25, vpl.COLOR_SILK_PREVIEW, justify="left")
    sb.set_current_layer(layers["mask"])
    sb.line_stroke_outlined(179.0, 9.45, 270.0, 9.45, 0.42, vpl.COLOR_MASK_GOLD, cap="butt")

    # Left Lane Headers (above each TRIG button, clear of button NPTH 6.5 mm and rails)
    lane_headers = [
        ("01 // KICK", 13.7),
        ("02 // SNARE", 38.7),
        ("03 // HI-HAT", 63.7),
        ("04 // FM DRUM", 88.7),
    ]
    sb.set_current_layer(layers["silks"])
    for text, hy in lane_headers:
        draw_centered_text(sb, 3.2, hy, text, 2.05, vpl.COLOR_SILK_PREVIEW, justify="left")

    # Matrix Output Bay Frame around Col 8 LINE & PHONES (X=258.4..271.0, Y=84.4..116.5)
    sb.set_current_layer(layers["mask"])
    out_frame = vpl.chamfer_rect_points(258.4, 84.4, 271.0, 116.5, tl=1.3, br=1.3)
    sb.polygon_stroke_outlined(out_frame, 0.44, vpl.COLOR_MASK_GOLD, closed=True, align="inside")

    # Render all 73 elements
    for el in variant["elements"]:
        t = el["type"]
        cx, cy = float(el["x"]), float(el["y"])
        lbl = el["label"]
        if t == "pot":
            # In C, Lane 1 pots are 18.5 mm pitch -> keep label compact
            draw_pot_ticks_and_label(sb, layers, cx, cy, lbl, label_size_mm=1.80, label_offset_y=-8.65)
        elif t == "toggle":
            sb.set_current_layer(layers["silks"])
            if lbl == "SWEEP":
                draw_centered_text(sb, cx, cy - 5.3, "LONG", 1.70, vpl.COLOR_SILK_PREVIEW)
                draw_centered_text(sb, cx, cy + 5.3, "SHORT", 1.70, vpl.COLOR_SILK_PREVIEW)
            elif lbl == "FM":
                draw_centered_text(sb, cx - 5.1, cy, "FM", 1.60, vpl.COLOR_SILK_PREVIEW, justify="right")
                draw_centered_text(sb, cx + 5.0, cy, "ON", 1.60, vpl.COLOR_SILK_PREVIEW, justify="left")
            else:
                draw_centered_text(sb, cx - 5.1, cy, "SHP", 1.60, vpl.COLOR_SILK_PREVIEW, justify="right")
                draw_centered_text(sb, cx + 5.0, cy, "PLS", 1.60, vpl.COLOR_SILK_PREVIEW, justify="left")
        elif t == "button":
            # Button is at x=11.5; place compact TRIG tag below-left or above? Wait: lane header is at cy-9.3!
            # Place "TRIG" cleanly below the button C-bracket (bracket ends cy+7.39, lane rail cy+12.28)
            draw_button_c_bracket(sb, layers, cx, cy, cx, cy + 8.65, "TRIG", justify="center")
        elif t == "led":
            draw_led_bezel(sb, layers, cx, cy, label=("SIG" if lbl == "SIG" else None))
        elif t in ("jack", "trs"):
            # Label sits in the 6.0 mm gap just above each jack (y - 7.10)
            ly = cy - 7.10
            if el["id"] in OUT_IDS:
                sb.set_current_layer(layers["silks"])
                draw_inverted_pill(
                    sb,
                    cx,
                    ly,
                    w_mm=8.0,
                    h_mm=2.15,
                    text=lbl,
                    text_size_mm=1.60,
                    fill_color=vpl.COLOR_SILK_PREVIEW,
                    chamfer_tr=0.45,
                    chamfer_bl=0.45,
                )
            else:
                sb.set_current_layer(layers["silks"])
                draw_centered_text(sb, cx, ly, lbl, 1.55, vpl.COLOR_SILK_PREVIEW)

    # ENIG Gold normalling arrows inside 4x8 matrix:
    # 1) Horizontal OUT -> IN arrows between Col 5 (219.5) and Col 6 (234.0) -> cx = 226.75
    sb.set_current_layer(layers["mask"])
    for jy in (63.0, 78.5, 94.0, 109.5):
        draw_arrow_right(sb, 226.75, jy, 2.7, vpl.COLOR_MASK_GOLD)
    # 2) Vertical ACC cascade arrows in Col 2 (176.0), tucked right below each ACC nut (nut ends y+4.75, label starts y+15.5-7.1-0.6=y+7.8)
    for jy in (63.0, 78.5, 94.0):
        draw_arrow_down(sb, 176.0, jy + 5.75, 1.35, vpl.COLOR_MASK_GOLD)


def export_composite_sketch_svg(raw_svg_path: Path, out_svg_path: Path, w_mm: float, h_mm: float) -> None:
    """Convert VectorCraft pt-unit composite SVG into a crisp 1:1 mm Plain SVG for browser/viewer preview."""
    tree = ET.parse(raw_svg_path)
    root = tree.getroot()
    root.set("width", f"{w_mm:.3f}mm")
    root.set("height", f"{h_mm:.3f}mm")
    pt_w = vpl.pt(w_mm)
    pt_h = vpl.pt(h_mm)
    root.set("viewBox", f"0 0 {pt_w:.6f} {pt_h:.6f}")
    tree.write(out_svg_path, encoding="utf-8", xml_declaration=True)


def emit_variant(vkey: str, constants: dict[str, Any], variant: dict[str, Any]) -> None:
    out_dir = SKETCH_ROOT / f"variant_{vkey}"
    out_dir.mkdir(parents=True, exist_ok=True)
    spec = build_panel_spec(constants, variant)
    write_spec_md(spec, out_dir / "panel_svg_spec.md")

    sb = vpl.StepBuilder()
    layers = vpl.init_panel_document(sb, spec, title=f"Konstruct-8 Combined Unit Variant {vkey}")
    vpl.populate_mockup_layer(sb, layers["mockup"], spec)
    vpl.populate_registration_layer(sb, layers["reg"], spec)
    vpl.populate_keepout_layer(sb, layers["keepout"], spec)

    if vkey == "B":
        draw_variant_b(sb, layers, variant)
    elif vkey == "C":
        draw_variant_c(sb, layers, variant)
    else:
        raise ValueError(vkey)

    vpl.append_standard_exports(sb, layers, out_dir, vc_stem=f"combined_unit_{vkey}")

    # Extra export: composite Matte Black + ENIG Gold + White Silkscreen SVG sketch
    sb.set_layer_visible(layers["mockup"], True)
    sb.set_layer_visible(layers["mask"], True)
    sb.set_layer_visible(layers["silks"], True)
    sb.set_layer_visible(layers["reg"], False)
    sb.set_layer_visible(layers["keepout"], False)
    sb.add(
        "document.export",
        {
            "path": str(out_dir / "panel_sketch.raw.svg"),
            "format": "svg",
            "decimals": 4,
            "outlineText": True,
            "hiddenLayers": False,
        },
    )
    sb.write_commands(out_dir / "build_steps.json")
    print(f"Emitted Variant {vkey} ({len(sb.steps)} VectorCraft steps) -> {out_dir}")


def main() -> int:
    data = load_prototype_data()
    constants = data["constants"]
    if len(sys.argv) == 2 and sys.argv[1] == "--finalize-sketches":
        for vkey in ("B", "C"):
            out_dir = SKETCH_ROOT / f"variant_{vkey}"
            export_composite_sketch_svg(
                out_dir / "panel_sketch.raw.svg",
                out_dir / "panel_sketch.svg",
                float(constants["panel_w"]),
                float(constants["panel_h"]),
            )
            print(f"Finalized 1:1 mm composite sketch -> {out_dir / 'panel_sketch.svg'}")
        return 0

    for vkey in ("B", "C"):
        emit_variant(vkey, constants, data["variants"][vkey])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

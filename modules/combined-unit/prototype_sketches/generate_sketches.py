#!/usr/bin/env python3
"""Generate 3 Fighter Jet Avionics 54 HP Option C (C1) prototypes: hud, cockpit, hybrid.

Outputs per style under modules/combined-unit/prototype_sketches/<style>/:
  - panel_svg_spec.md
  - build_steps.json (VectorCraft CLI batch, removed after build)
  - combined_unit_C1_<style>.vectorcraft
  - front_silkscreen.{raw.svg,svg}
  - front_soldermask.{raw.svg,svg}
  - panel_sketch.{raw.svg,svg}
  - preview_clean.png, preview_keepouts.png
"""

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

# Exposed Silver HASL palette (preview hex + KiCad normalization fab hex)
COLOR_MASK_SILVER = "#C9D2DE"
COLOR_MASK_FAB_SILVER = "#C0C8D4"

OUT_IDS = {"K_XS4", "S_XS5", "H_XS5", "F_XS5", "M_XS6", "M_XS8", "M_XS10", "M_XS5"}
STYLES = ("hud", "cockpit", "hybrid")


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


def build_panel_spec(
    style: str, constants: dict[str, Any], variant: dict[str, Any]
) -> dict[str, Any]:
    """Create machine-readable panel_svg_spec.md JSON matching Option C (C1) coordinates."""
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
        "module": f"combined-unit-C1-{style}",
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


def init_avionics_document(sb: vpl.StepBuilder, spec: dict[str, Any], title: str) -> dict[str, str]:
    """Create a 1:1 mm VectorCraft document with Matte Black FR4 + Silver F.Mask + White F.SilkS."""
    canvas = spec["canvas"]
    width_mm = float(canvas["width_mm"])
    height_mm = float(canvas["height_mm"])
    sb.add(
        "file.new",
        {
            "title": title,
            "width": f"{width_mm} mm",
            "height": f"{height_mm} mm",
            "units": "Millimeters",
            "alignNewObjectsToPixelGrid": False,
            "colorMode": "rgb",
            "rasterEffectsPpi": 300,
        },
    )
    return {
        "mockup": sb.new_layer("00_Board_Mockup", "#3f444e"),
        "mask": sb.new_layer("01_F_Mask_Silver", "#c9d2de"),
        "silks": sb.new_layer("02_F_SilkS_White", "#ffffff"),
        "reg": sb.new_layer("03_Registration_Frame", "#00ff88"),
        "keepout": sb.new_layer("04_Hardware_Keepouts", "#00d4ff"),
    }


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
    chamfer: float = 0.0,
) -> None:
    pts = vpl.chamfer_rect_points(
        cx - w_mm / 2.0,
        cy - h_mm / 2.0,
        cx + w_mm / 2.0,
        cy + h_mm / 2.0,
        tl=chamfer,
        tr=chamfer,
        br=chamfer,
        bl=chamfer,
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


def draw_arc_polyline(
    sb: vpl.StepBuilder,
    cx: float,
    cy: float,
    r: float,
    deg0: float,
    deg1: float,
    step_deg: float,
    stroke_mm: float,
    color: str,
) -> None:
    """Clockwise arc measured from 12 o'clock (0 deg = top)."""
    pts: list[tuple[float, float]] = []
    d = deg0
    while d < deg1:
        a = math.radians(d - 90.0)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        d += step_deg
    a_end = math.radians(deg1 - 90.0)
    pts.append((cx + r * math.cos(a_end), cy + r * math.sin(a_end)))
    sb.polygon_stroke_outlined(pts, stroke_mm, color, closed=False, join="miter", cap="butt")


def draw_arrow_right(
    sb: vpl.StepBuilder, cx: float, cy: float, length_mm: float, color: str
) -> None:
    half = length_mm / 2.0
    sb.line_stroke_outlined(cx - half, cy, cx + half - 0.60, cy, 0.32, color, cap="butt")
    head = [(cx + half - 0.80, cy - 0.56), (cx + half, cy), (cx + half - 0.80, cy + 0.56)]
    sb.polygon_fill(head, color)


def draw_arrow_down(
    sb: vpl.StepBuilder, cx: float, cy: float, length_mm: float, color: str
) -> None:
    half = length_mm / 2.0
    sb.line_stroke_outlined(cx, cy - half, cx, cy + half - 0.50, 0.30, color, cap="butt")
    head = [(cx - 0.52, cy + half - 0.68), (cx + 0.52, cy + half - 0.68), (cx, cy + half)]
    sb.polygon_fill(head, color)


def draw_hazard_stripes(
    sb: vpl.StepBuilder,
    x: float,
    y: float,
    w: float,
    h: float,
    pitch: float,
    stroke_mm: float,
    color: str,
) -> None:
    """Clip-free analytical diagonal hazard stripes inside (x, y, w, h)."""
    u = 0.6
    u_max = w + h - 0.6
    while u <= u_max:
        pts: list[tuple[float, float]] = []
        if 0.0 <= u <= w:
            pts.append((x + u, y))
        if 0.0 <= u - h <= w:
            pts.append((x + u - h, y + h))
        if 0.0 < u < h:
            pts.append((x, y + u))
        if 0.0 < u - w < h:
            pts.append((x + w, y + u - w))
        if len(pts) >= 2:
            sb.line_stroke_outlined(
                pts[0][0], pts[0][1], pts[1][0], pts[1][1], stroke_mm, color, cap="butt"
            )
        u += pitch


def draw_heading_tape(
    sb: vpl.StepBuilder,
    layers: dict[str, str],
    x0: float,
    x1: float,
    y_base: float,
) -> None:
    """Fighter jet HUD heading tape with clean Silk/Mask separation around 015 lubber."""
    span = x1 - x0
    x_015 = x0 + 0.5 * span
    gap = 2.4

    # White baseline split around 015 + non-center ticks/labels
    sb.set_current_layer(layers["silks"])
    sb.line_stroke_outlined(
        x0, y_base, x_015 - gap, y_base, 0.22, vpl.COLOR_SILK_PREVIEW, cap="butt"
    )
    sb.line_stroke_outlined(
        x_015 + gap, y_base, x1, y_base, 0.22, vpl.COLOR_SILK_PREVIEW, cap="butt"
    )

    labels = {0: "330", 15: "345", 30: "N", 45: "015", 60: "030", 75: "045", 90: "060"}
    for step in range(0, 91, 3):
        tx = x0 + (step / 90.0) * span
        if any(abs(tx - mx) < 5.0 for mx in (7.50, 139.58, 266.58)):
            continue
        is_center = step == 45
        is_maj = step % 15 == 0
        h = 1.55 if is_maj else 0.85
        sb.set_current_layer(layers["mask"] if is_center else layers["silks"])
        col = COLOR_MASK_SILVER if is_center else vpl.COLOR_SILK_PREVIEW
        sb.line_stroke_outlined(
            tx, y_base, tx, y_base - h, 0.30 if is_maj else 0.18, col, cap="butt"
        )
        if step in labels:
            draw_centered_text(
                sb,
                tx,
                y_base - 2.65,
                labels[step],
                size_mm=1.60,
                color=col,
                font="Menlo",
                style="Bold",
                cap_ratio=CAP_MENLO,
            )

    # Silver HASL center lubber triangle cleanly below gap
    sb.set_current_layer(layers["mask"])
    tri = [(x_015, y_base - 0.10), (x_015 - 1.15, y_base + 1.45), (x_015 + 1.15, y_base + 1.45)]
    sb.polygon_fill(tri, COLOR_MASK_SILVER)


def draw_pitch_ladder_and_fpv(
    sb: vpl.StepBuilder,
    layers: dict[str, str],
    cx: float,
    cy: float,
    framed: bool,
) -> None:
    """HUD Pitch Ladder (+10 / 0 horizon / -10 dashed) in F.SilkS + FPV (-o-) in F.Mask."""
    sb.set_current_layer(layers["silks"])
    if framed:
        pts = vpl.chamfer_rect_points(
            cx - 11.8, cy - 9.2, cx + 11.8, cy + 9.2, tl=1.8, tr=1.8, br=1.8, bl=1.8
        )
        sb.polygon_stroke_outlined(pts, 0.26, vpl.COLOR_SILK_PREVIEW, closed=True, align="inside")

    y_top = cy - 5.2
    for sign in (-1, 1):
        pts = [(cx + sign * 3.1, y_top), (cx + sign * 8.2, y_top), (cx + sign * 8.2, y_top + 1.15)]
        sb.polygon_stroke_outlined(pts, 0.28, vpl.COLOR_SILK_PREVIEW, closed=False, cap="butt")
    draw_centered_text(
        sb,
        cx + 9.0,
        y_top,
        "10",
        1.35,
        vpl.COLOR_SILK_PREVIEW,
        font="Menlo",
        style="Bold",
        cap_ratio=CAP_MENLO,
        justify="left",
    )

    for sign in (-1, 1):
        sb.line_stroke_outlined(
            cx + sign * 4.55, cy, cx + sign * 10.0, cy, 0.30, vpl.COLOR_SILK_PREVIEW, cap="butt"
        )

    y_bot = cy + 5.2
    for sign in (-1, 1):
        xs = [3.1, 4.7, 6.4, 8.2]
        if sign < 0:
            sb.line_stroke_outlined(
                cx - xs[0], y_bot, cx - xs[1], y_bot, 0.26, vpl.COLOR_SILK_PREVIEW, cap="butt"
            )
            sb.line_stroke_outlined(
                cx - 5.4, y_bot, cx - 6.9, y_bot, 0.26, vpl.COLOR_SILK_PREVIEW, cap="butt"
            )
            sb.polygon_stroke_outlined(
                [(cx - 7.5, y_bot), (cx - xs[3], y_bot), (cx - xs[3], y_bot - 1.15)],
                0.26,
                vpl.COLOR_SILK_PREVIEW,
                closed=False,
                cap="butt",
            )
        else:
            sb.line_stroke_outlined(
                cx + xs[0], y_bot, cx + xs[1], y_bot, 0.26, vpl.COLOR_SILK_PREVIEW, cap="butt"
            )
            sb.line_stroke_outlined(
                cx + 5.4, y_bot, cx + 6.9, y_bot, 0.26, vpl.COLOR_SILK_PREVIEW, cap="butt"
            )
            sb.polygon_stroke_outlined(
                [(cx + 7.5, y_bot), (cx + xs[3], y_bot), (cx + xs[3], y_bot - 1.15)],
                0.26,
                vpl.COLOR_SILK_PREVIEW,
                closed=False,
                cap="butt",
            )
    draw_centered_text(
        sb,
        cx + 8.8,
        y_bot,
        "-10",
        1.35,
        vpl.COLOR_SILK_PREVIEW,
        font="Menlo",
        style="Bold",
        cap_ratio=CAP_MENLO,
        justify="left",
    )

    # Silver Flight Path Vector (-o-) clearing horizon by > 0.9 mm
    sb.set_current_layer(layers["mask"])
    r_fpv = 1.75
    draw_arc_polyline(sb, cx, cy, r_fpv, 0.0, 360.0, 15.0, 0.38, COLOR_MASK_SILVER)
    sb.line_stroke_outlined(
        cx, cy - r_fpv, cx, cy - r_fpv - 1.65, 0.38, COLOR_MASK_SILVER, cap="butt"
    )
    for sign in (-1, 1):
        sb.line_stroke_outlined(
            cx + sign * r_fpv,
            cy,
            cx + sign * (r_fpv + 1.85),
            cy,
            0.38,
            COLOR_MASK_SILVER,
            cap="butt",
        )
    roll_tri = [(cx, cy + 6.95), (cx - 0.85, cy + 8.05), (cx + 0.85, cy + 8.05)]
    sb.polygon_fill(roll_tri, COLOR_MASK_SILVER)


def draw_vertical_hud_tape(
    sb: vpl.StepBuilder,
    layers: dict[str, str],
    cx: float,
    y0: float,
    y1: float,
    accent_hazard: bool,
) -> None:
    """Vertical HUD level tape in open Col 8 (X=264.5) with clean Silk/Mask separation."""
    if accent_hazard:
        sb.set_current_layer(layers["mask"])
        draw_hazard_stripes(sb, cx - 5.2, y0 - 0.8, 10.4, 2.0, 1.8, 0.55, COLOR_MASK_SILVER)
        y0 += 2.6

    x_spine = cx + 2.8
    marks = [(0.05, "+12"), (0.35, "+06"), (0.65, "0dB"), (0.95, "-12")]
    y_0db = y0 + 0.65 * (y1 - y0)

    # White spine split +-1.4 mm around 0dB silver mark
    sb.set_current_layer(layers["silks"])
    sb.line_stroke_outlined(
        x_spine, y0, x_spine, y_0db - 1.45, 0.24, vpl.COLOR_SILK_PREVIEW, cap="butt"
    )
    sb.line_stroke_outlined(
        x_spine, y_0db + 1.45, x_spine, y1, 0.24, vpl.COLOR_SILK_PREVIEW, cap="butt"
    )

    for frac, txt in marks:
        ty = y0 + frac * (y1 - y0)
        is_zero = txt == "0dB"
        sb.set_current_layer(layers["mask"] if is_zero else layers["silks"])
        col = COLOR_MASK_SILVER if is_zero else vpl.COLOR_SILK_PREVIEW
        sb.line_stroke_outlined(
            x_spine - 1.8, ty, x_spine, ty, 0.30 if is_zero else 0.20, col, cap="butt"
        )
        draw_centered_text(
            sb,
            x_spine - 2.35,
            ty,
            txt,
            1.40,
            col,
            font="Menlo",
            style="Bold",
            cap_ratio=CAP_MENLO,
            justify="right",
        )

    sb.set_current_layer(layers["mask"])
    ptr = [(x_spine + 0.35, y_0db), (x_spine + 1.85, y_0db - 0.85), (x_spine + 1.85, y_0db + 0.85)]
    sb.polygon_fill(ptr, COLOR_MASK_SILVER)


def draw_interrupted_box(
    sb: vpl.StepBuilder,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    title_x: float,
    title_w: float,
    chamfer: float,
    stroke_mm: float,
    border_col: str,
    title_col: str,
    same_layer: bool = True,
    silks_layer: str | None = None,
    border_layer: str | None = None,
) -> None:
    """Sub-panel enclosure with interrupted top border leaving >= 1.6 mm gap around title."""
    x_tl = x + chamfer
    x_tr = x + w - chamfer
    gap0 = max(x_tl + 2.0, title_x - 1.8)
    gap1 = min(x_tr - 2.0, title_x + title_w + 1.8)

    pts: list[tuple[float, float]] = [(gap0, y)]
    if chamfer > 0.0:
        pts.extend(
            [
                (x_tl, y),
                (x, y + chamfer),
                (x, y + h - chamfer),
                (x + chamfer, y + h),
                (x_tr, y + h),
                (x + w, y + h - chamfer),
                (x + w, y + chamfer),
                (x_tr, y),
                (gap1, y),
            ]
        )
    else:
        pts.extend([(x, y), (x, y + h), (x + w, y + h), (x + w, y), (gap1, y)])

    if border_layer:
        sb.set_current_layer(border_layer)
    sb.polygon_stroke_outlined(pts, stroke_mm, border_col, closed=False, join="miter", cap="butt")

    if not same_layer and silks_layer:
        sb.set_current_layer(silks_layer)
    draw_centered_text(
        sb,
        title_x,
        y,
        title,
        1.95,
        title_col,
        font="DIN Condensed",
        style="Bold",
        cap_ratio=CAP_DIN_COND,
        justify="left",
        tracking=25,
    )


def draw_dzus_fastener(sb: vpl.StepBuilder, cx: float, cy: float, r: float) -> None:
    draw_arc_polyline(sb, cx, cy, r, 0.0, 360.0, 18.0, 0.26, COLOR_MASK_SILVER)
    d = r * 0.62
    sb.line_stroke_outlined(cx - d, cy - d, cx + d, cy + d, 0.28, COLOR_MASK_SILVER, cap="butt")


def draw_shared_controls(
    sb: vpl.StepBuilder, layers: dict[str, str], style: str, variant: dict[str, Any]
) -> None:
    """Render all 73 C1 controls + 2 standoff witness rings with strict clearance margins."""
    # Standoff witness rings (white only, R=3.70 mm clear of 3.25 mm silk keepout)
    sb.set_current_layer(layers["silks"])
    for so in variant["standoffs"]:
        sx, sy = float(so["x"]), float(so["y"])
        for a0 in (0, 90, 180, 270):
            draw_arc_polyline(
                sb, sx, sy, 3.70, a0 + 12, a0 + 78, 12.0, 0.20, vpl.COLOR_SILK_PREVIEW
            )

    for el in variant["elements"]:
        t = el["type"]
        cx, cy = float(el["x"]), float(el["y"])
        lbl = el["label"]

        if t == "pot":
            # Corner brackets (kept from SCH-PCB): c_r = 7.25 mm in F.SilkS
            sb.set_current_layer(layers["silks"])
            c_r = 7.25
            arm = 1.45 if style == "hud" else 1.25
            for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                bx, by = cx + sx * c_r, cy + sy * c_r
                pts = [(bx - sx * arm, by), (bx, by), (bx, by - sy * arm)]
                sb.polygon_stroke_outlined(
                    pts, 0.22, vpl.COLOR_SILK_PREVIEW, closed=False, join="miter", cap="butt"
                )

            if style == "hud":
                for d in (-120, -90, -60, -30, 30, 60, 90, 120):
                    a = math.radians(d - 90.0)
                    r0 = 6.35 if abs(d) == 90 else 6.60
                    sb.line_stroke_outlined(
                        cx + r0 * math.cos(a),
                        cy + r0 * math.sin(a),
                        cx + 7.20 * math.cos(a),
                        cy + 7.20 * math.sin(a),
                        0.20,
                        vpl.COLOR_SILK_PREVIEW,
                        cap="butt",
                    )
            elif style == "cockpit":
                draw_arc_polyline(
                    sb, cx, cy, 6.75, -135.0, -18.0, 9.0, 0.22, vpl.COLOR_SILK_PREVIEW
                )
                draw_arc_polyline(sb, cx, cy, 6.75, 18.0, 135.0, 9.0, 0.22, vpl.COLOR_SILK_PREVIEW)
                for d in (-135, -108, -81, -54, -27, 27, 54, 81, 108, 135):
                    a = math.radians(d - 90.0)
                    maj = abs(d) == 135
                    sb.line_stroke_outlined(
                        cx + 6.20 * math.cos(a),
                        cy + 6.20 * math.sin(a),
                        cx + (7.50 if maj else 7.15) * math.cos(a),
                        cy + (7.50 if maj else 7.15) * math.sin(a),
                        0.26 if maj else 0.18,
                        vpl.COLOR_SILK_PREVIEW,
                        cap="butt",
                    )
            else:  # hybrid
                draw_arc_polyline(
                    sb, cx, cy, 6.85, -120.0, -18.0, 10.0, 0.18, vpl.COLOR_SILK_PREVIEW
                )
                draw_arc_polyline(sb, cx, cy, 6.85, 18.0, 120.0, 10.0, 0.18, vpl.COLOR_SILK_PREVIEW)
                for d in (-120, -90, -45, 45, 90, 120):
                    a = math.radians(d - 90.0)
                    maj = abs(d) in (90, 120)
                    sb.line_stroke_outlined(
                        cx + 6.30 * math.cos(a),
                        cy + 6.30 * math.sin(a),
                        cx + (7.40 if maj else 7.15) * math.cos(a),
                        cy + (7.40 if maj else 7.15) * math.sin(a),
                        0.24 if maj else 0.18,
                        vpl.COLOR_SILK_PREVIEW,
                        cap="butt",
                    )

            draw_centered_text(
                sb,
                cx,
                cy - 8.65,
                lbl,
                1.80,
                vpl.COLOR_SILK_PREVIEW,
                font="DIN Condensed",
                style="Bold",
                cap_ratio=CAP_DIN_COND,
            )

            # 3 crisp silver HASL target pips (-150, 0, +150 deg)
            sb.set_current_layer(layers["mask"])
            for d in (-150, 0, 150):
                a = math.radians(d - 90.0)
                px, py = cx + 7.15 * math.cos(a), cy + 7.15 * math.sin(a)
                sb.rect_fill(px - 0.425, py - 0.425, 0.85, 0.85, COLOR_MASK_SILVER)

        elif t == "button":
            # Open-right arc clearing 6.75 mm NPTH + right LED at X=21.5
            if style == "cockpit":
                sb.set_current_layer(layers["silks"])
                draw_arc_polyline(
                    sb, cx, cy, 7.25, 142.0, 398.0, 12.0, 0.30, vpl.COLOR_SILK_PREVIEW
                )
            else:
                sb.set_current_layer(layers["mask"])
                draw_arc_polyline(sb, cx, cy, 7.25, 142.0, 398.0, 12.0, 0.36, COLOR_MASK_SILVER)
                if style == "hud":
                    sb.set_current_layer(layers["silks"])
                    for dx, dy in ((0.0, -1.0), (-1.0, 0.0)):
                        sb.line_stroke_outlined(
                            cx + dx * 7.85,
                            cy + dy * 7.85,
                            cx + dx * 8.55,
                            cy + dy * 8.55,
                            0.26,
                            vpl.COLOR_SILK_PREVIEW,
                            cap="butt",
                        )
            sb.set_current_layer(layers["silks"])
            draw_centered_text(
                sb,
                cx,
                cy + 8.75,
                "TRIG",
                1.75,
                vpl.COLOR_SILK_PREVIEW,
                font="DIN Condensed",
                style="Bold",
                cap_ratio=CAP_DIN_COND,
            )

        elif t == "led":
            sb.set_current_layer(layers["mask"])
            draw_arc_polyline(sb, cx, cy, 2.50, 0.0, 360.0, 18.0, 0.30, COLOR_MASK_SILVER)
            if lbl == "SIG":
                sb.set_current_layer(layers["silks"])
                draw_centered_text(
                    sb,
                    cx,
                    cy + 4.15,
                    "SIG",
                    1.60,
                    vpl.COLOR_SILK_PREVIEW,
                    font="DIN Alternate",
                    style="Bold",
                    cap_ratio=CAP_DIN_ALT,
                )

        elif t == "toggle":
            if style in ("cockpit", "hybrid"):
                sb.set_current_layer(layers["mask"])
                if lbl == "SWEEP":
                    for sx in (-1, 1):
                        pts = [
                            (cx + sx * 4.35, cy - 3.2),
                            (cx + sx * 4.85, cy - 3.2),
                            (cx + sx * 4.85, cy + 3.2),
                            (cx + sx * 4.35, cy + 3.2),
                        ]
                        sb.polygon_stroke_outlined(
                            pts, 0.28, COLOR_MASK_SILVER, closed=False, join="miter", cap="butt"
                        )
                else:
                    for sy in (-1, 1):
                        sb.line_stroke_outlined(
                            cx - 2.6,
                            cy + sy * 4.45,
                            cx + 2.6,
                            cy + sy * 4.45,
                            0.28,
                            COLOR_MASK_SILVER,
                            cap="butt",
                        )

            sb.set_current_layer(layers["silks"])
            if lbl == "SWEEP":
                draw_centered_text(sb, cx, cy - 5.35, "LONG", 1.65, vpl.COLOR_SILK_PREVIEW)
                draw_centered_text(sb, cx, cy + 5.35, "SHORT", 1.65, vpl.COLOR_SILK_PREVIEW)
            elif lbl == "FM":
                draw_centered_text(
                    sb, cx - 4.45, cy, "FM", 1.45, vpl.COLOR_SILK_PREVIEW, justify="right"
                )
                draw_centered_text(
                    sb, cx + 4.45, cy, "ON", 1.45, vpl.COLOR_SILK_PREVIEW, justify="left"
                )
            else:
                draw_centered_text(
                    sb, cx - 4.45, cy, "SHP", 1.45, vpl.COLOR_SILK_PREVIEW, justify="right"
                )
                draw_centered_text(
                    sb, cx + 4.45, cy, "PLS", 1.45, vpl.COLOR_SILK_PREVIEW, justify="left"
                )

        elif t in ("jack", "trs"):
            is_out = el["id"] in OUT_IDS
            if is_out:
                sb.set_current_layer(layers["mask"])
                if style == "hud":
                    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                        bx, by = cx + sx * 5.22, cy + sy * 5.22
                        sb.polygon_stroke_outlined(
                            [(bx - sx * 1.35, by), (bx, by), (bx, by - sy * 1.35)],
                            0.28,
                            COLOR_MASK_SILVER,
                            closed=False,
                            cap="butt",
                        )
                elif style == "cockpit":
                    sb.rect_stroke_outlined(
                        cx - 5.20,
                        cy - 5.20,
                        10.40,
                        10.40,
                        0.30,
                        COLOR_MASK_SILVER,
                        align="center",
                        join="miter",
                    )
                else:
                    pts = vpl.chamfer_rect_points(
                        cx - 5.20, cy - 5.20, cx + 5.20, cy + 5.20, tl=1.3, tr=1.3, br=1.3, bl=1.3
                    )
                    sb.polygon_stroke_outlined(
                        pts, 0.30, COLOR_MASK_SILVER, closed=True, align="center", join="miter"
                    )

            sb.set_current_layer(layers["silks"])
            ly = cy - 7.10
            if is_out:
                draw_inverted_pill(
                    sb,
                    cx,
                    ly,
                    8.0,
                    2.15,
                    lbl,
                    1.58,
                    vpl.COLOR_SILK_PREVIEW,
                    chamfer=(0.45 if style in ("hud", "hybrid") else 0.0),
                )
            else:
                draw_centered_text(sb, cx, ly, lbl, 1.55, vpl.COLOR_SILK_PREVIEW)


def draw_normalling_cues(sb: vpl.StepBuilder, layers: dict[str, str]) -> None:
    """Verified OUT -> IN horizontal arrows & ACC cascade arrows inside 4x8 C1 matrix."""
    sb.set_current_layer(layers["mask"])
    for jy in (63.0, 78.5, 94.0, 109.5):
        draw_arrow_right(sb, 226.75, jy, 2.45, COLOR_MASK_SILVER)
    for jy in (63.0, 78.5, 94.0):
        draw_arrow_down(sb, 176.0, jy + 5.85, 1.25, COLOR_MASK_SILVER)


def draw_hud_background(sb: vpl.StepBuilder, layers: dict[str, str]) -> None:
    draw_heading_tape(sb, layers, 20.0, 128.0, 5.2)

    sb.set_current_layer(layers["silks"])
    draw_centered_text(
        sb,
        150.0,
        3.85,
        "KONSTRUCT-8 // HUD-01",
        2.35,
        vpl.COLOR_SILK_PREVIEW,
        justify="left",
        tracking=25,
    )
    sb.set_current_layer(layers["mask"])
    draw_centered_text(
        sb,
        255.0,
        3.85,
        "C1-AVIONICS // 54HP",
        1.55,
        COLOR_MASK_SILVER,
        font="Menlo",
        style="Bold",
        cap_ratio=CAP_MENLO,
        justify="right",
    )

    # Corner tactical optical brackets inside top/bottom rail boundaries (clear of M3 washers)
    sb.set_current_layer(layers["mask"])
    for bx, by, sx, sy in (
        (2.4, 8.5, 1, 1),
        (271.6, 8.5, -1, 1),
        (2.4, 119.8, 1, -1),
        (271.6, 119.8, -1, -1),
    ):
        sb.polygon_stroke_outlined(
            [(bx + sx * 4.5, by), (bx, by), (bx, by + sy * 4.5)],
            0.30,
            COLOR_MASK_SILVER,
            closed=False,
            cap="butt",
        )

    # Inter-lane hairline optical datum lines in clean open gutters
    sb.set_current_layer(layers["silks"])
    for y in (35.5, 60.5, 85.5):
        for seg_x in range(4, 146, 6):
            sb.line_stroke_outlined(
                float(seg_x), y, float(seg_x + 3.2), y, 0.18, vpl.COLOR_SILK_PREVIEW, cap="butt"
            )

    # Left tactical callsigns
    sb.set_current_layer(layers["mask"])
    for tag, yy in (("V1 KCK", 13.7), ("V2 SNR", 38.7), ("V3 HHT", 63.7), ("V4 FMD", 88.7)):
        draw_centered_text(
            sb,
            3.2,
            yy,
            tag,
            1.65,
            COLOR_MASK_SILVER,
            font="Menlo",
            style="Bold",
            cap_ratio=CAP_MENLO,
            justify="left",
        )

    draw_centered_text(
        sb,
        206.0,
        11.4,
        "[ MIXER MASTER // SUM ]",
        1.60,
        COLOR_MASK_SILVER,
        font="Menlo",
        style="Bold",
        cap_ratio=CAP_MENLO,
    )

    # Clean silver gutter bus bars linking Voice lanes up to X=153.5
    # (0.9 mm clear of X=154.5 white divider)
    sb.set_current_layer(layers["mask"])
    sb.polygon_stroke_outlined(
        [(149.8, 48.0), (152.5, 48.0), (152.5, 78.5), (153.5, 78.5)],
        0.28,
        COLOR_MASK_SILVER,
        closed=False,
        cap="butt",
    )
    sb.polygon_stroke_outlined(
        [(6.0, 82.8), (151.0, 82.8), (153.0, 84.8), (153.0, 94.0), (153.5, 94.0)],
        0.28,
        COLOR_MASK_SILVER,
        closed=False,
        cap="butt",
    )
    sb.polygon_stroke_outlined(
        [(151.8, 98.0), (153.0, 98.0), (153.0, 109.5), (153.5, 109.5)],
        0.28,
        COLOR_MASK_SILVER,
        closed=False,
        cap="butt",
    )

    # Snare open bay telemetry
    sb.set_current_layer(layers["silks"])
    sb.polygon_stroke_outlined(
        [(126.2, 43.2), (124.2, 43.2), (124.2, 52.8), (126.2, 52.8)],
        0.26,
        vpl.COLOR_SILK_PREVIEW,
        closed=False,
        cap="butt",
    )
    sb.polygon_stroke_outlined(
        [(146.2, 43.2), (148.2, 43.2), (148.2, 52.8), (146.2, 52.8)],
        0.26,
        vpl.COLOR_SILK_PREVIEW,
        closed=False,
        cap="butt",
    )
    draw_centered_text(
        sb,
        136.2,
        50.4,
        "NOISE + BODY",
        1.32,
        vpl.COLOR_SILK_PREVIEW,
        font="Menlo",
        style="Bold",
        cap_ratio=CAP_MENLO,
    )
    sb.set_current_layer(layers["mask"])
    draw_centered_text(
        sb,
        136.2,
        46.4,
        "ATT // V2-SNR",
        1.45,
        COLOR_MASK_SILVER,
        font="Menlo",
        style="Bold",
        cap_ratio=CAP_MENLO,
    )

    draw_pitch_ladder_and_fpv(sb, layers, 136.5, 72.5, framed=False)

    # Patchbay HUD zone headers (Silk text + Silk underline)
    sb.set_current_layer(layers["silks"])
    sb.line_stroke_outlined(154.5, 51.4, 154.5, 116.8, 0.22, vpl.COLOR_SILK_PREVIEW, cap="butt")
    sb.line_stroke_outlined(154.5, 51.0, 271.2, 51.0, 0.22, vpl.COLOR_SILK_PREVIEW, cap="butt")
    for hdr, hx0, hx1 in (
        ("[ VOICE IN ]", 156.5, 211.0),
        ("[ OUT -> IN ]", 214.5, 254.5),
        ("[ MASTER ]", 257.5, 271.0),
    ):
        cxh = (hx0 + hx1) * 0.5
        draw_centered_text(
            sb,
            cxh,
            52.6,
            hdr,
            1.48,
            vpl.COLOR_SILK_PREVIEW,
            font="Menlo",
            style="Bold",
            cap_ratio=CAP_MENLO,
        )
        sb.line_stroke_outlined(hx0, 54.0, hx1, 54.0, 0.20, vpl.COLOR_SILK_PREVIEW, cap="butt")

    draw_vertical_hud_tape(sb, layers, 264.5, 57.5, 81.5, accent_hazard=False)

    # Bottom rail telemetry (clear of M3 washers at X=7.50, 139.58, 266.58)
    sb.set_current_layer(layers["silks"])
    draw_centered_text(
        sb,
        20.0,
        125.2,
        "OPTICAL HUD // 4-VOICE SYNTH + MATRIX",
        1.50,
        vpl.COLOR_SILK_PREVIEW,
        font="Menlo",
        style="Bold",
        cap_ratio=CAP_MENLO,
        justify="left",
    )
    sb.set_current_layer(layers["mask"])
    draw_centered_text(
        sb,
        255.0,
        125.2,
        "GND / +12V / -12V",
        1.50,
        COLOR_MASK_SILVER,
        font="Menlo",
        style="Bold",
        cap_ratio=CAP_MENLO,
        justify="right",
    )


def draw_cockpit_background(sb: vpl.StepBuilder, layers: dict[str, str]) -> None:
    # Top MIL-SPEC bar (clear of M3 washers)
    sb.set_current_layer(layers["mask"])
    draw_hazard_stripes(sb, 18.0, 1.5, 11.0, 4.3, 1.9, 0.55, COLOR_MASK_SILVER)
    draw_hazard_stripes(sb, 241.0, 1.5, 14.0, 4.3, 1.9, 0.55, COLOR_MASK_SILVER)
    for dx, dy in ((4.2, 9.5), (269.8, 9.5), (4.2, 119.0), (269.8, 119.0)):
        draw_dzus_fastener(sb, dx, dy, 1.15)

    sb.set_current_layer(layers["silks"])
    draw_centered_text(
        sb,
        32.0,
        3.8,
        "KONSTRUCT-8 // CONSOLE C1",
        2.40,
        vpl.COLOR_SILK_PREVIEW,
        justify="left",
        tracking=30,
    )
    sb.set_current_layer(layers["mask"])
    draw_centered_text(
        sb,
        151.0,
        3.8,
        "MIL-SPEC 4-CH DRUM SYNTH",
        1.60,
        COLOR_MASK_SILVER,
        font="Menlo",
        style="Bold",
        cap_ratio=CAP_MENLO,
        justify="left",
    )

    # Interrupted sub-panel boundary boxes
    # (clear of X=151.5 PLS label & X=156.75 TRIG jack keepouts)
    sb.set_current_layer(layers["silks"])
    draw_interrupted_box(
        sb,
        2.5,
        11.2,
        160.5,
        23.8,
        "01 KICK",
        8.0,
        11.5,
        0.0,
        0.28,
        vpl.COLOR_SILK_PREVIEW,
        vpl.COLOR_SILK_PREVIEW,
    )
    draw_interrupted_box(
        sb,
        2.5,
        36.2,
        150.2,
        23.6,
        "02 SNARE",
        8.0,
        13.5,
        0.0,
        0.28,
        vpl.COLOR_SILK_PREVIEW,
        vpl.COLOR_SILK_PREVIEW,
    )
    draw_interrupted_box(
        sb,
        2.5,
        61.2,
        150.2,
        23.6,
        "03 HI-HAT",
        8.0,
        14.5,
        0.0,
        0.28,
        vpl.COLOR_SILK_PREVIEW,
        vpl.COLOR_SILK_PREVIEW,
    )
    draw_interrupted_box(
        sb,
        2.5,
        86.2,
        150.2,
        27.6,
        "04 FM DRUM",
        8.0,
        16.5,
        0.0,
        0.28,
        vpl.COLOR_SILK_PREVIEW,
        vpl.COLOR_SILK_PREVIEW,
    )
    draw_interrupted_box(
        sb,
        164.0,
        11.2,
        107.5,
        39.4,
        "MIXER CONSOLE",
        172.0,
        22.5,
        0.0,
        0.28,
        vpl.COLOR_SILK_PREVIEW,
        vpl.COLOR_SILK_PREVIEW,
    )

    # Patch Matrix silver border + matching silver headers (no overlapping top title)
    sb.set_current_layer(layers["mask"])
    sb.rect_stroke_outlined(
        154.2, 51.4, 117.3, 65.9, 0.30, COLOR_MASK_SILVER, align="center", join="miter"
    )
    for hdr, hx0, hx1 in (
        ("VOICE IN", 156.5, 211.0),
        ("OUT -> IN", 214.5, 254.5),
        ("ARMED OUT", 257.5, 270.4),
    ):
        cxh = (hx0 + hx1) * 0.5
        draw_centered_text(sb, cxh, 52.8, hdr, 1.52, COLOR_MASK_SILVER)
        sb.line_stroke_outlined(hx0, 54.1, hx1, 54.1, 0.22, COLOR_MASK_SILVER, cap="butt")

    # Snare open bay placard: white box, inset >= 0.7 mm silver caution bars top & bottom
    sb.set_current_layer(layers["silks"])
    sb.rect_stroke_outlined(
        123.8, 40.2, 26.2, 16.5, 0.24, vpl.COLOR_SILK_PREVIEW, align="center", join="miter"
    )
    draw_centered_text(
        sb,
        136.9,
        46.8,
        "CH-02 // SNARE",
        1.50,
        vpl.COLOR_SILK_PREVIEW,
        font="Menlo",
        style="Bold",
        cap_ratio=CAP_MENLO,
    )
    draw_centered_text(
        sb,
        136.9,
        50.0,
        "DUAL-T + WHITE",
        1.32,
        vpl.COLOR_SILK_PREVIEW,
        font="Menlo",
        style="Bold",
        cap_ratio=CAP_MENLO,
    )
    sb.set_current_layer(layers["mask"])
    draw_hazard_stripes(sb, 124.8, 41.0, 24.2, 2.3, 1.8, 0.52, COLOR_MASK_SILVER)
    draw_hazard_stripes(sb, 124.8, 53.5, 24.2, 2.3, 1.8, 0.52, COLOR_MASK_SILVER)

    # Hi-Hat open bay placard: white box, inset silver rivet dots
    sb.set_current_layer(layers["silks"])
    sb.rect_stroke_outlined(
        124.2, 64.8, 25.4, 16.4, 0.26, vpl.COLOR_SILK_PREVIEW, align="center", join="miter"
    )
    draw_centered_text(
        sb,
        136.9,
        70.0,
        "AUX METALLIC",
        1.50,
        vpl.COLOR_SILK_PREVIEW,
        font="Menlo",
        style="Bold",
        cap_ratio=CAP_MENLO,
    )
    draw_centered_text(
        sb,
        136.9,
        73.1,
        "CH-03 // HAT",
        1.38,
        vpl.COLOR_SILK_PREVIEW,
        font="Menlo",
        style="Bold",
        cap_ratio=CAP_MENLO,
    )
    draw_centered_text(
        sb,
        136.9,
        76.2,
        "OPEN / CLOSED",
        1.25,
        vpl.COLOR_SILK_PREVIEW,
        font="Menlo",
        style="Bold",
        cap_ratio=CAP_MENLO,
    )
    sb.set_current_layer(layers["mask"])
    for px, py in ((125.6, 66.2), (148.2, 66.2), (125.6, 79.8), (148.2, 79.8)):
        sb.circle_fill(px, py, 0.90, COLOR_MASK_SILVER)

    # Col 8 open area above LINE & PHONES: silver frame + top/bottom hazard stripes + white text
    sb.set_current_layer(layers["mask"])
    sb.rect_stroke_outlined(
        258.0, 57.0, 12.2, 25.6, 0.26, COLOR_MASK_SILVER, align="center", join="miter"
    )
    draw_hazard_stripes(sb, 258.7, 57.7, 10.8, 3.8, 1.8, 0.56, COLOR_MASK_SILVER)
    draw_hazard_stripes(sb, 258.7, 78.1, 10.8, 3.8, 1.8, 0.56, COLOR_MASK_SILVER)
    sb.set_current_layer(layers["silks"])
    draw_centered_text(sb, 264.1, 66.2, "MASTER", 1.65, vpl.COLOR_SILK_PREVIEW)
    draw_centered_text(sb, 264.1, 69.7, "ARM", 1.65, vpl.COLOR_SILK_PREVIEW)
    draw_centered_text(
        sb,
        264.1,
        73.6,
        "MAIN / HP",
        1.25,
        vpl.COLOR_SILK_PREVIEW,
        font="Menlo",
        style="Bold",
        cap_ratio=CAP_MENLO,
    )

    # Footer
    sb.set_current_layer(layers["silks"])
    draw_centered_text(
        sb,
        20.0,
        125.2,
        "SERIAL // K8-C1-001 // EURORACK 54HP",
        1.50,
        vpl.COLOR_SILK_PREVIEW,
        font="Menlo",
        style="Bold",
        cap_ratio=CAP_MENLO,
        justify="left",
    )
    sb.set_current_layer(layers["mask"])
    draw_centered_text(
        sb,
        255.0,
        125.2,
        "CAUTION: +12V / -12V KEYED",
        1.50,
        COLOR_MASK_SILVER,
        font="Menlo",
        style="Bold",
        cap_ratio=CAP_MENLO,
        justify="right",
    )


def draw_hybrid_background(sb: vpl.StepBuilder, layers: dict[str, str]) -> None:
    sb.set_current_layer(layers["silks"])
    draw_centered_text(
        sb,
        18.0,
        3.8,
        "KONSTRUCT-8 // AVIONICS C1",
        2.40,
        vpl.COLOR_SILK_PREVIEW,
        justify="left",
        tracking=30,
    )
    draw_heading_tape(sb, layers, 150.0, 255.0, 5.2)

    # Chamfered MFD bezels with interrupted titles
    sb.set_current_layer(layers["silks"])
    draw_interrupted_box(
        sb,
        2.5,
        11.2,
        160.5,
        23.8,
        "01 KICK",
        8.0,
        11.5,
        1.6,
        0.28,
        vpl.COLOR_SILK_PREVIEW,
        vpl.COLOR_SILK_PREVIEW,
    )
    draw_interrupted_box(
        sb,
        2.5,
        36.2,
        150.2,
        23.6,
        "02 SNARE",
        8.0,
        13.5,
        1.6,
        0.28,
        vpl.COLOR_SILK_PREVIEW,
        vpl.COLOR_SILK_PREVIEW,
    )
    draw_interrupted_box(
        sb,
        2.5,
        61.2,
        150.2,
        23.6,
        "03 HI-HAT",
        8.0,
        14.5,
        1.6,
        0.28,
        vpl.COLOR_SILK_PREVIEW,
        vpl.COLOR_SILK_PREVIEW,
    )
    draw_interrupted_box(
        sb,
        2.5,
        86.2,
        150.2,
        27.6,
        "04 FM DRUM",
        8.0,
        16.5,
        1.6,
        0.28,
        vpl.COLOR_SILK_PREVIEW,
        vpl.COLOR_SILK_PREVIEW,
    )

    draw_interrupted_box(
        sb,
        163.6,
        11.2,
        108.6,
        39.7,
        "MIXER // SUM",
        172.0,
        20.5,
        1.1,
        0.28,
        vpl.COLOR_SILK_PREVIEW,
        vpl.COLOR_SILK_PREVIEW,
    )

    # Chamfered silver Patchbay bezel + clean inner headers
    sb.set_current_layer(layers["mask"])
    pb_pts = vpl.chamfer_rect_points(154.2, 51.4, 271.5, 117.3, tl=1.8, tr=1.8, br=1.8, bl=1.8)
    sb.polygon_stroke_outlined(
        pb_pts, 0.30, COLOR_MASK_SILVER, closed=True, align="center", join="miter"
    )

    for hdr, hx0, hx1 in (
        ("[ VOICE IN ]", 156.5, 211.0),
        ("[ OUT -> IN ]", 214.5, 254.5),
        ("ARMED OUT", 257.5, 270.4),
    ):
        cxh = (hx0 + hx1) * 0.5
        armed = "ARMED" in hdr
        sb.set_current_layer(layers["mask"] if armed else layers["silks"])
        col = COLOR_MASK_SILVER if armed else vpl.COLOR_SILK_PREVIEW
        draw_centered_text(
            sb, cxh, 52.8, hdr, 1.48, col, font="Menlo", style="Bold", cap_ratio=CAP_MENLO
        )
        sb.line_stroke_outlined(hx0, 54.1, hx1, 54.1, 0.20, col, cap="butt")

    # Snare open bay chamfered MFD box + inset hazard bar + white text
    sb.set_current_layer(layers["silks"])
    sn_pts = vpl.chamfer_rect_points(124.0, 41.0, 149.8, 55.6, tl=1.4, tr=1.4, br=1.4, bl=1.4)
    sb.polygon_stroke_outlined(
        sn_pts, 0.24, vpl.COLOR_SILK_PREVIEW, closed=True, align="center", join="miter"
    )
    draw_centered_text(
        sb,
        136.9,
        47.6,
        "ATT // SNR-02",
        1.45,
        vpl.COLOR_SILK_PREVIEW,
        font="Menlo",
        style="Bold",
        cap_ratio=CAP_MENLO,
    )
    draw_centered_text(
        sb,
        136.9,
        51.4,
        "RES + NOISE",
        1.30,
        vpl.COLOR_SILK_PREVIEW,
        font="Menlo",
        style="Bold",
        cap_ratio=CAP_MENLO,
    )
    sb.set_current_layer(layers["mask"])
    draw_hazard_stripes(sb, 125.6, 41.8, 22.6, 1.9, 1.8, 0.50, COLOR_MASK_SILVER)

    draw_pitch_ladder_and_fpv(sb, layers, 136.5, 72.5, framed=True)
    draw_vertical_hud_tape(sb, layers, 264.5, 57.2, 82.0, accent_hazard=True)

    sb.set_current_layer(layers["silks"])
    draw_centered_text(
        sb,
        20.0,
        125.2,
        "F-C1 HYBRID // MFD CONSOLE + HUD",
        1.50,
        vpl.COLOR_SILK_PREVIEW,
        font="Menlo",
        style="Bold",
        cap_ratio=CAP_MENLO,
        justify="left",
    )
    sb.set_current_layer(layers["mask"])
    draw_centered_text(
        sb,
        255.0,
        125.2,
        "54HP // 4-VOICE + 4x8",
        1.50,
        COLOR_MASK_SILVER,
        font="Menlo",
        style="Bold",
        cap_ratio=CAP_MENLO,
        justify="right",
    )


def export_composite_sketch_svg(
    raw_svg_path: Path, out_svg_path: Path, w_mm: float, h_mm: float
) -> None:
    """Convert VectorCraft pt-unit composite SVG into a crisp 1:1 mm Plain SVG."""
    tree = ET.parse(raw_svg_path)
    root = tree.getroot()
    root.set("width", f"{w_mm:.3f}mm")
    root.set("height", f"{h_mm:.3f}mm")
    root.set("viewBox", f"0 0 {vpl.pt(w_mm):.6f} {vpl.pt(h_mm):.6f}")
    tree.write(out_svg_path, encoding="utf-8", xml_declaration=True)


def emit_prototype(style: str, constants: dict[str, Any], variant: dict[str, Any]) -> None:
    out_dir = SKETCH_ROOT / style
    out_dir.mkdir(parents=True, exist_ok=True)
    spec = build_panel_spec(style, constants, variant)
    write_spec_md(spec, out_dir / "panel_svg_spec.md")

    sb = vpl.StepBuilder()
    layers = init_avionics_document(sb, spec, title=f"Konstruct-8 C1 Avionics ({style})")
    vpl.populate_mockup_layer(sb, layers["mockup"], spec)
    vpl.populate_registration_layer(sb, layers["reg"], spec)
    vpl.populate_keepout_layer(sb, layers["keepout"], spec)

    if style == "hud":
        draw_hud_background(sb, layers)
    elif style == "cockpit":
        draw_cockpit_background(sb, layers)
    elif style == "hybrid":
        draw_hybrid_background(sb, layers)
    else:
        raise ValueError(style)

    draw_normalling_cues(sb, layers)
    draw_shared_controls(sb, layers, style, variant)

    vpl.append_standard_exports(sb, layers, out_dir, vc_stem=f"combined_unit_C1_{style}")

    # Extra composite SVG mockup (Black FR4 + Silver HASL + White Silkscreen)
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
    print(f"Emitted C1 {style} ({len(sb.steps)} VectorCraft steps) -> {out_dir}")


def main() -> int:
    data = load_prototype_data()
    constants = data["constants"]
    variant = data["variants"]["C"]
    assert len(variant["elements"]) == 73, (
        f"Expected 73 C1 elements, got {len(variant['elements'])}"
    )

    if len(sys.argv) == 2 and sys.argv[1] == "--finalize-sketches":
        for style in STYLES:
            out_dir = SKETCH_ROOT / style
            export_composite_sketch_svg(
                out_dir / "panel_sketch.raw.svg",
                out_dir / "panel_sketch.svg",
                float(constants["panel_w"]),
                float(constants["panel_h"]),
            )
            print(f"Finalized 1:1 mm composite sketch -> {out_dir / 'panel_sketch.svg'}")
        return 0

    for style in STYLES:
        emit_prototype(style, constants, variant)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

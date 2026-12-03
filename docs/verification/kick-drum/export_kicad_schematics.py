"""Export targeted, annotated stage-by-stage KiCad 10 SVGs for Kick Drum verification."""

from __future__ import annotations

import contextlib
import copy
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)

VERIF_DIR = Path(__file__).resolve().parent
REPO_ROOT = VERIF_DIR.parents[2]
SCH_PATH = REPO_ROOT / "modules" / "kick-drum" / "kicad" / "kick_drum.kicad_sch"
OUT_DIR = VERIF_DIR / "schematics"
KICAD_CLI = Path("/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli")


@dataclass(frozen=True)
class HighlightBox:
    """Dashed highlight rectangle overlaid on a schematic crop."""

    x: float
    y: float
    w: float
    h: float
    stroke: str
    fill: str
    fill_opacity: float = 0.16


@dataclass(frozen=True)
class CalloutPill:
    """Compact rounded annotation pill placed in open whitespace inside a zone."""

    x: float
    y: float
    w: float
    h: float
    lines: tuple[str, ...]
    stroke: str
    fill: str
    text_color: str


@dataclass(frozen=True)
class StageCropSpec:
    """Crop box and bench-verification overlays for one schematic stage."""

    filename: str
    x0: float
    y0: float
    x1: float
    y1: float
    boxes: tuple[HighlightBox, ...] = ()
    pills: tuple[CalloutPill, ...] = ()


STAGE_SPECS: tuple[StageCropSpec, ...] = (
    StageCropSpec(
        filename="stage0_power_decoupling.svg",
        x0=17.78,
        y0=160.02,
        x1=154.94,
        y1=276.86,
        boxes=(
            HighlightBox(
                x=19.0,
                y=178.5,
                w=88.0,
                h=61.0,
                stroke="#64748B",
                fill="#94A3B8",
                fill_opacity=0.14,
            ),
            HighlightBox(
                x=110.5,
                y=181.5,
                w=32.5,
                h=55.0,
                stroke="#15803D",
                fill="#22C55E",
                fill_opacity=0.12,
            ),
        ),
        pills=(
            CalloutPill(
                x=20.0,
                y=167.5,
                w=68.0,
                h=8.8,
                lines=(
                    "OMIT ON BREADBOARD (J_PWR, VD1/2, R14/15, C3/4)",
                    "Use Erica Synths Labor +-12V & GND rails directly",
                ),
                stroke="#64748B",
                fill="#F1F5F9",
                text_color="#334155",
            ),
            CalloutPill(
                x=101.0,
                y=252.0,
                w=51.5,
                h=11.0,
                lines=(
                    "WIRE ON BREADBOARD:",
                    "U1 pins 4 (+12V) & 11 (-12V)",
                    "+ C6/C7 (100nF) to GND",
                ),
                stroke="#15803D",
                fill="#F0FDF4",
                text_color="#14532D",
            ),
        ),
    ),
    StageCropSpec(
        filename="stage1_resonator_decay.svg",
        x0=281.94,
        y0=17.78,
        x1=403.86,
        y1=156.50,
        pills=(
            CalloutPill(
                x=284.0,
                y=27.5,
                w=52.0,
                h=11.8,
                lines=(
                    "STAGE 1 TEMP EXCITATION:",
                    "Labor OSC (LFO Sq) -> 10nF -> R21",
                    "Monitor U1.1 (TP2) via 1k -> Labor AMP",
                ),
                stroke="#15803D",
                fill="#F0FDF4",
                text_color="#14532D",
            ),
            CalloutPill(
                x=351.0,
                y=137.0,
                w=50.5,
                h=9.0,
                lines=(
                    "BREADBOARD POT NOTE:",
                    "Pot MP pins not needed; tie R1 2+3, R2 1+2",
                ),
                stroke="#1D4ED8",
                fill="#EFF6FF",
                text_color="#1E3A8A",
            ),
        ),
    ),
    StageCropSpec(
        filename="stage2_trigger_accent.svg",
        x0=17.78,
        y0=17.78,
        x1=152.40,
        y1=154.94,
        boxes=(
            HighlightBox(
                x=55.0,
                y=121.0,
                w=21.0,
                h=27.0,
                stroke="#64748B",
                fill="#94A3B8",
                fill_opacity=0.16,
            ),
            HighlightBox(
                x=127.0,
                y=89.5,
                w=22.5,
                h=16.5,
                stroke="#BE123C",
                fill="#FB7185",
                fill_opacity=0.14,
            ),
            HighlightBox(
                x=88.5,
                y=122.5,
                w=14.5,
                h=13.0,
                stroke="#BE123C",
                fill="#FB7185",
                fill_opacity=0.14,
            ),
        ),
        pills=(
            CalloutPill(
                x=96.0,
                y=20.0,
                w=54.0,
                h=11.8,
                lines=(
                    "BREADBOARD INPUTS:",
                    "Labor OSC (LFO Sq) -> R8/C5 (TRIG_IN)",
                    "R34 (100k) pulls ACC_IN to +12V idle",
                ),
                stroke="#15803D",
                fill="#F0FDF4",
                text_color="#14532D",
            ),
            CalloutPill(
                x=19.5,
                y=99.0,
                w=42.5,
                h=8.5,
                lines=(
                    "GRAY (VD3 BAT54S): OMIT",
                    "Wire R12.2 straight to VT1.B",
                ),
                stroke="#64748B",
                fill="#F1F5F9",
                text_color="#334155",
            ),
            CalloutPill(
                x=90.5,
                y=142.0,
                w=59.0,
                h=9.0,
                lines=(
                    "ROSE (VD13, VD14): STAGE 5B Optional V_EBO",
                    "Omit in Stage 2 (wire VT1.E -> R16 directly)",
                ),
                stroke="#BE123C",
                fill="#FFF1F2",
                text_color="#881337",
            ),
        ),
    ),
    StageCropSpec(
        filename="stage3_pitch_envelope_click.svg",
        x0=157.48,
        y0=17.78,
        x1=280.00,
        y1=154.94,
        boxes=(
            HighlightBox(
                x=191.5,
                y=118.5,
                w=21.0,
                h=27.5,
                stroke="#64748B",
                fill="#94A3B8",
                fill_opacity=0.16,
            ),
            HighlightBox(
                x=213.0,
                y=86.8,
                w=16.8,
                h=10.2,
                stroke="#BE123C",
                fill="#FB7185",
                fill_opacity=0.14,
            ),
        ),
        pills=(
            CalloutPill(
                x=229.0,
                y=20.0,
                w=45.5,
                h=9.0,
                lines=(
                    "STAGE 3 NOTE:",
                    "SW1 switches C8B to GND or CAP",
                ),
                stroke="#0F766E",
                fill="#F0FDFA",
                text_color="#134E4A",
            ),
            CalloutPill(
                x=163.0,
                y=93.0,
                w=40.5,
                h=9.0,
                lines=(
                    "ROSE (VD15): STAGE 5B",
                    "Wire R5.2+3 -> VT3.E first",
                ),
                stroke="#BE123C",
                fill="#FFF1F2",
                text_color="#881337",
            ),
            CalloutPill(
                x=233.5,
                y=121.0,
                w=43.0,
                h=11.8,
                lines=(
                    "BREADBOARD PITCH CV:",
                    "Labor CV (0..+5V) -> R20",
                    "OMIT VD5 (R20.2 -> R3.3)",
                ),
                stroke="#15803D",
                fill="#F0FDF4",
                text_color="#14532D",
            ),
        ),
    ),
    StageCropSpec(
        filename="stage4_tone_distortion_output.svg",
        x0=266.70,
        y0=160.02,
        x1=403.86,
        y1=241.30,
        pills=(
            CalloutPill(
                x=269.0,
                y=169.0,
                w=42.5,
                h=11.8,
                lines=(
                    "REBUILD FIX (R6 TONE):",
                    "Pin 1+2 -> RES_OUT, Pin 3 -> C12",
                    "Full CW = brightest tone",
                ),
                stroke="#C2410C",
                fill="#FFF7ED",
                text_color="#7C2D12",
            ),
            CalloutPill(
                x=354.5,
                y=169.0,
                w=46.5,
                h=9.0,
                lines=(
                    "BREADBOARD OUTPUT:",
                    "R26 (1k) -> Labor AMP/OUT (Vol LOW)",
                ),
                stroke="#15803D",
                fill="#F0FDF4",
                text_color="#14532D",
            ),
        ),
    ),
    StageCropSpec(
        filename="stage5a_led_indicator.svg",
        x0=160.02,
        y0=160.02,
        x1=261.62,
        y1=276.86,
        boxes=(
            HighlightBox(
                x=176.5,
                y=219.0,
                w=52.0,
                h=36.5,
                stroke="#BE123C",
                fill="#FB7185",
                fill_opacity=0.12,
            ),
        ),
        pills=(
            CalloutPill(
                x=163.0,
                y=168.5,
                w=67.0,
                h=11.8,
                lines=(
                    "STAGE 5A AUDIT EXPERIMENT:",
                    "1) Measure TP4/TP5 droop with R35=100R, C14=1uF, R36=33k",
                    "2) Test fix: R35=2.2k, C14=100nF, R36=330k",
                ),
                stroke="#BE123C",
                fill="#FFF1F2",
                text_color="#881337",
            ),
        ),
    ),
)


def _run_kicad_export(tmp_dir: Path, *, exclude_sheet: bool) -> Path:
    """Invoke kicad-cli to export kick_drum.kicad_sch to SVG in `tmp_dir`."""
    cmd = [str(KICAD_CLI), "sch", "export", "svg", "-o", str(tmp_dir)]
    if exclude_sheet:
        cmd.append("--exclude-drawing-sheet")
    cmd.append(str(SCH_PATH))
    subprocess.run(cmd, check=True)
    svg_path = tmp_dir / "kick_drum.svg"
    if not svg_path.exists():
        raise FileNotFoundError(f"Expected KiCad SVG export at {svg_path}")
    return svg_path


def _extract_xy_pairs(el: ET.Element) -> list[tuple[float, float]]:
    """Extract (x, y) coordinate pairs from an SVG subtree."""
    pairs: list[tuple[float, float]] = []
    pair_re = re.compile(r"(-?\d+(?:\.\d+)?)[,\s]+(-?\d+(?:\.\d+)?)")
    for node in el.iter():
        a = node.attrib
        for xk, yk in (("x", "y"), ("cx", "cy"), ("x1", "y1"), ("x2", "y2")):
            if xk in a and yk in a:
                with contextlib.suppress(ValueError):
                    pairs.append((float(a[xk]), float(a[yk])))
        if "d" in a:
            d_str = re.sub(r"[A-Za-z]", " ", a["d"])
            for mx, my in pair_re.findall(d_str):
                pairs.append((float(mx), float(my)))
    return pairs


def _group_intersects(el: ET.Element, x0: float, y0: float, x1: float, y1: float) -> bool:
    """Conservatively check if any (x, y) pair in an SVG group lies near the crop box."""
    pairs = _extract_xy_pairs(el)
    if not pairs:
        return True
    # Margin accounts for text extent, rotated labels, and rect widths/heights.
    margin = 20.0
    return any(
        (x0 - margin) <= px <= (x1 + margin) and (y0 - margin) <= py <= (y1 + margin)
        for px, py in pairs
    )


def _svg_el(tag: str, attrib: dict[str, str] | None = None, text: str | None = None) -> ET.Element:
    """Create an SVG namespaced element."""
    el = ET.Element(f"{{{SVG_NS}}}{tag}", attrib or {})
    if text is not None:
        el.text = text
    return el


def _build_overlay_group(spec: StageCropSpec) -> ET.Element:
    """Build non-destructive highlight boxes and callout pills for a cropped stage SVG."""
    grp = _svg_el("g", {"id": "verification-overlays"})
    for box in spec.boxes:
        grp.append(
            _svg_el(
                "rect",
                {
                    "x": f"{box.x:.2f}",
                    "y": f"{box.y:.2f}",
                    "width": f"{box.w:.2f}",
                    "height": f"{box.h:.2f}",
                    "rx": "1.2",
                    "fill": box.fill,
                    "fill-opacity": f"{box.fill_opacity:.2f}",
                    "stroke": box.stroke,
                    "stroke-width": "0.45",
                    "stroke-dasharray": "1.4 0.9",
                },
            )
        )

    for pill in spec.pills:
        grp.append(
            _svg_el(
                "rect",
                {
                    "x": f"{pill.x:.2f}",
                    "y": f"{pill.y:.2f}",
                    "width": f"{pill.w:.2f}",
                    "height": f"{pill.h:.2f}",
                    "rx": "1.2",
                    "fill": pill.fill,
                    "fill-opacity": "0.95",
                    "stroke": pill.stroke,
                    "stroke-width": "0.35",
                },
            )
        )
        line_h = 2.6
        start_y = pill.y + 3.1
        for idx, line in enumerate(pill.lines):
            weight = "bold" if idx == 0 else "normal"
            grp.append(
                _svg_el(
                    "text",
                    {
                        "x": f"{pill.x + 1.5:.2f}",
                        "y": f"{start_y + idx * line_h:.2f}",
                        "fill": pill.text_color,
                        "font-family": "DejaVu Sans, Helvetica, Arial, sans-serif",
                        "font-size": "2.05",
                        "font-weight": weight,
                    },
                    text=line,
                )
            )
    return grp


def _write_full_svg(src_svg: Path, dest_svg: Path) -> None:
    """Normalize pixel dimensions on the full A3 KiCad schematic SVG for crisp web display."""
    tree = ET.parse(src_svg)
    root = tree.getroot()
    vb = root.attrib.get("viewBox", "0 0 419.9890 297.0022").split()
    vw, vh = float(vb[2]), float(vb[3])
    px_w = 1800
    px_h = round(px_w * (vh / vw))
    root.attrib["width"] = f"{px_w}px"
    root.attrib["height"] = f"{px_h}px"
    tree.write(dest_svg, encoding="unicode", xml_declaration=True)


def _write_stage_crop(src_svg: Path, spec: StageCropSpec, dest_svg: Path) -> None:
    """Crop sheetless KiCad SVG to a single zone, prune off-screen groups, and add overlays."""
    pad = 3.5
    vx = spec.x0 - pad
    vy = spec.y0 - pad
    vw = (spec.x1 - spec.x0) + 2.0 * pad
    vh = (spec.y1 - spec.y0) + 2.0 * pad

    for box in spec.boxes:
        assert vx <= box.x and box.x + box.w <= vx + vw, f"Box X out of bounds in {spec.filename}"
        assert vy <= box.y and box.y + box.h <= vy + vh, f"Box Y out of bounds in {spec.filename}"
    for pill in spec.pills:
        assert vx <= pill.x and pill.x + pill.w <= vx + vw, (
            f"Pill X out of bounds in {spec.filename}"
        )
        assert vy <= pill.y and pill.y + pill.h <= vy + vh, (
            f"Pill Y out of bounds in {spec.filename}"
        )

    tree = ET.parse(src_svg)
    root = copy.deepcopy(tree.getroot())

    px_w = 1600
    px_h = round(px_w * (vh / vw))
    root.attrib["width"] = f"{px_w}px"
    root.attrib["height"] = f"{px_h}px"
    root.attrib["viewBox"] = f"{vx:.4f} {vy:.4f} {vw:.4f} {vh:.4f}"

    # Collect kept children (drop distant groups to keep SVG crisp and lightweight).
    kept: list[ET.Element] = []
    for child in list(root):
        local_tag = child.tag.split("}")[-1]
        if local_tag in {"title", "desc"}:
            kept.append(child)
            continue
        if local_tag == "g" and not list(child):
            continue
        # Skip KiCad's full-page background rect; replace with exact crop rect below.
        raw = ET.tostring(child, encoding="unicode")
        if "#F5F4EF" in raw and "419.9890" in raw:
            continue
        if _group_intersects(child, vx, vy, vx + vw, vy + vh):
            kept.append(child)
        root.remove(child)

    # Clear any remaining children and rebuild inside a <clipPath>
    for child in list(root):
        root.remove(child)

    defs = _svg_el("defs")
    clip = _svg_el("clipPath", {"id": "zone-clip"})
    clip.append(
        _svg_el(
            "rect",
            {
                "x": f"{vx:.4f}",
                "y": f"{vy:.4f}",
                "width": f"{vw:.4f}",
                "height": f"{vh:.4f}",
            },
        )
    )
    defs.append(clip)
    root.append(defs)

    # Solid KiCad schematic cream background across the exact crop viewBox
    root.append(
        _svg_el(
            "rect",
            {
                "x": f"{vx:.4f}",
                "y": f"{vy:.4f}",
                "width": f"{vw:.4f}",
                "height": f"{vh:.4f}",
                "fill": "#F5F4EF",
            },
        )
    )

    clipped = _svg_el("g", {"clip-path": "url(#zone-clip)"})
    for child in kept:
        local_tag = child.tag.split("}")[-1]
        if local_tag in {"title", "desc"}:
            root.append(child)
        else:
            clipped.append(child)
    clipped.append(_build_overlay_group(spec))
    root.append(clipped)

    ET.ElementTree(root).write(dest_svg, encoding="unicode", xml_declaration=True)


def main() -> None:
    """Export full A3 and 6 targeted stage KiCad SVGs into schematics/."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp_full, tempfile.TemporaryDirectory() as tmp_clean:
        full_svg = _run_kicad_export(Path(tmp_full), exclude_sheet=False)
        clean_svg = _run_kicad_export(Path(tmp_clean), exclude_sheet=True)

        _write_full_svg(full_svg, OUT_DIR / "kick_drum_full.svg")
        for spec in STAGE_SPECS:
            _write_stage_crop(clean_svg, spec, OUT_DIR / spec.filename)

    print(f"Exported full + {len(STAGE_SPECS)} targeted KiCad SVGs to {OUT_DIR}")


if __name__ == "__main__":
    main()

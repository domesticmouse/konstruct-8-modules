"""Export targeted, annotated stage-by-stage KiCad 10 SVGs from a JSON config."""

from __future__ import annotations

import argparse
import contextlib
import copy
import json
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)

DEFAULT_KICAD_CLI = Path("/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli")


@dataclass(frozen=True)
class HighlightBox:
    """Dashed highlight rectangle overlaid on a schematic crop."""

    x: float
    y: float
    w: float
    h: float
    stroke: str
    fill: str
    fill_opacity: float = 0.14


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
    pad: float = 3.5
    boxes: tuple[HighlightBox, ...] = ()
    pills: tuple[CalloutPill, ...] = ()


def _load_config(config_path: Path, sch_path: Path) -> tuple[str, list[StageCropSpec]]:
    """Parse stage crop JSON configuration."""
    data = json.loads(config_path.read_text(encoding="utf-8"))
    full_name = data.get("full_filename", f"{sch_path.stem}_full.svg")
    specs: list[StageCropSpec] = []
    for raw in data["stages"]:
        boxes = tuple(HighlightBox(**b) for b in raw.get("boxes", []))
        pills = tuple(
            CalloutPill(
                x=p["x"],
                y=p["y"],
                w=p["w"],
                h=p["h"],
                lines=tuple(p["lines"]),
                stroke=p["stroke"],
                fill=p["fill"],
                text_color=p["text_color"],
            )
            for p in raw.get("pills", [])
        )
        specs.append(
            StageCropSpec(
                filename=raw["filename"],
                x0=float(raw["x0"]),
                y0=float(raw["y0"]),
                x1=float(raw["x1"]),
                y1=float(raw["y1"]),
                pad=float(raw.get("pad", 3.5)),
                boxes=boxes,
                pills=pills,
            )
        )
    return full_name, specs


def _run_kicad_export(
    kicad_cli: Path, sch_path: Path, tmp_dir: Path, *, exclude_sheet: bool
) -> Path:
    """Invoke kicad-cli to export `sch_path` to SVG in `tmp_dir`."""
    cmd = [str(kicad_cli), "sch", "export", "svg", "-o", str(tmp_dir)]
    if exclude_sheet:
        cmd.append("--exclude-drawing-sheet")
    cmd.append(str(sch_path))
    subprocess.run(cmd, check=True)
    svg_path = tmp_dir / f"{sch_path.stem}.svg"
    if not svg_path.exists():
        svgs = list(tmp_dir.glob("*.svg"))
        if len(svgs) != 1:
            raise FileNotFoundError(f"Expected KiCad SVG export in {tmp_dir}, found {svgs}")
        svg_path = svgs[0]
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
    """Normalize pixel dimensions on the full KiCad schematic SVG for crisp browser display."""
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
    pad = spec.pad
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
    full_vb = root.attrib.get("viewBox", "0 0 419.9890 297.0022").split()
    full_w_str = f"{float(full_vb[2]):.4f}"

    px_w = 1600
    px_h = round(px_w * (vh / vw))
    root.attrib["width"] = f"{px_w}px"
    root.attrib["height"] = f"{px_h}px"
    root.attrib["viewBox"] = f"{vx:.4f} {vy:.4f} {vw:.4f} {vh:.4f}"

    kept: list[ET.Element] = []
    for child in list(root):
        local_tag = child.tag.split("}")[-1]
        if local_tag in {"title", "desc"}:
            kept.append(child)
            continue
        if local_tag == "g" and not list(child):
            continue
        raw = ET.tostring(child, encoding="unicode")
        if "#F5F4EF" in raw and full_w_str in raw:
            continue
        if _group_intersects(child, vx, vy, vx + vw, vy + vh):
            kept.append(child)
        root.remove(child)

    for child in list(root):
        root.remove(child)

    defs = _svg_el("defs")
    clip = _svg_el("clipPath", {"id": "zone-clip"})
    clip.append(
        _svg_el(
            "rect",
            {"x": f"{vx:.4f}", "y": f"{vy:.4f}", "width": f"{vw:.4f}", "height": f"{vh:.4f}"},
        )
    )
    defs.append(clip)
    root.append(defs)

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


def _write_square_previews(svg_dir: Path, preview_dir: Path) -> None:
    """Write square-padded SVG wrappers so macOS qlmanage -t renders uncropped thumbnails."""
    src_dir = preview_dir / "src"
    src_dir.mkdir(parents=True, exist_ok=True)
    for svg_file in sorted(svg_dir.glob("*.svg")):
        tree = ET.parse(svg_file)
        root = tree.getroot()
        vx, vy, vw, vh = [float(v) for v in root.attrib["viewBox"].split()]
        side = max(vw, vh)
        root.attrib["viewBox"] = (
            f"{vx - (side - vw) / 2:.4f} {vy - (side - vh) / 2:.4f} {side:.4f} {side:.4f}"
        )
        root.attrib["width"] = "1600px"
        root.attrib["height"] = "1600px"
        tree.write(src_dir / svg_file.name, encoding="unicode", xml_declaration=True)


def main() -> None:
    """CLI entrypoint."""
    parser = argparse.ArgumentParser(
        description="Export full and cropped, annotated stage KiCad SVGs from a stages.json config."
    )
    parser.add_argument("--sch", type=Path, required=True, help="Path to .kicad_sch file")
    parser.add_argument("--config", type=Path, required=True, help="Path to stages.json")
    parser.add_argument("--out", type=Path, required=True, help="Output directory for SVGs")
    parser.add_argument(
        "--preview-dir",
        type=Path,
        default=None,
        help="Optional directory to emit square-padded src/*.svg wrappers for macOS qlmanage",
    )
    parser.add_argument(
        "--kicad-cli",
        type=Path,
        default=DEFAULT_KICAD_CLI,
        help=f"Path to kicad-cli (default: {DEFAULT_KICAD_CLI})",
    )
    args = parser.parse_args()

    sch_path = args.sch.resolve()
    config_path = args.config.resolve()
    out_dir = args.out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    full_name, specs = _load_config(config_path, sch_path)

    with tempfile.TemporaryDirectory() as tmp_full, tempfile.TemporaryDirectory() as tmp_clean:
        full_svg = _run_kicad_export(args.kicad_cli, sch_path, Path(tmp_full), exclude_sheet=False)
        clean_svg = _run_kicad_export(args.kicad_cli, sch_path, Path(tmp_clean), exclude_sheet=True)

        _write_full_svg(full_svg, out_dir / full_name)
        for spec in specs:
            _write_stage_crop(clean_svg, spec, out_dir / spec.filename)

    if args.preview_dir is not None:
        _write_square_previews(out_dir, args.preview_dir.resolve())

    print(f"Exported {full_name} + {len(specs)} stage SVG(s) to {out_dir}")


if __name__ == "__main__":
    main()

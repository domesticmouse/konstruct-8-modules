#!/usr/bin/env python3
"""Extract, crop, rotate, and verify vector schematics from PDF pages on macOS."""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path


def run_jxa(script: str) -> str:
    """Execute a JXA script via osascript and return stdout, ignoring XPC noise on stderr."""
    res = subprocess.run(
        ["osascript", "-l", "JavaScript", "-e", script],
        check=False,
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        raise RuntimeError(f"osascript failed ({res.returncode}): {res.stderr.strip()}")
    return res.stdout


def get_pdf_info_and_single_page(
    pdf_path: Path,
    page_num: int,
    single_pdf_out: Path,
    preview_out: Path | None = None,
    scale: float = 2.0,
) -> dict:
    """Inspect PDF page metadata, export single-page PDF, and optionally render PNG preview."""
    p_in = json.dumps(str(pdf_path.resolve()))
    p_single = json.dumps(str(single_pdf_out.resolve()))
    p_prev = json.dumps(str(preview_out.resolve())) if preview_out else "null"

    jxa = f"""
ObjC.import("PDFKit");
ObjC.import("AppKit");
ObjC.import("CoreGraphics");
ObjC.import("Foundation");

var url = $.NSURL.fileURLWithPath({p_in});
var doc = $.PDFDocument.alloc.initWithURL(url);
if (!doc) {{
  throw new Error("Could not open PDF: " + {p_in});
}}
var count = doc.pageCount;
var pageNum = {page_num};
if (pageNum < 1 || pageNum > count) {{
  throw new Error("Page " + pageNum + " out of range (1.." + count + ")");
}}
var idx = pageNum - 1;

var neighbors = [];
for (var offset = -1; offset <= 1; offset++) {{
  var ni = idx + offset;
  if (ni >= 0 && ni < count) {{
    var np = doc.pageAtIndex(ni);
    var nb = np.boundsForBox($.kPDFDisplayBoxMediaBox);
    var nlbl = np.label ? np.label.js : null;
    var nstr = np.string ? np.string.js.replace(/\\s+/g, " ").trim().substring(0, 140) : "";
    neighbors.push({{
      page: ni + 1,
      label: nlbl,
      width: nb.size.width,
      height: nb.size.height,
      rotation: np.rotation,
      snippet: nstr
    }});
  }}
}}

var page = doc.pageAtIndex(idx);
var bounds = page.boundsForBox($.kPDFDisplayBoxMediaBox);
var single = $.PDFDocument.alloc.init;
single.insertPageAtIndex(page, 0);
single.writeToFile({p_single});

var prevOut = {p_prev};
var previewInfo = null;
if (prevOut !== null) {{
  var rot = page.rotation;
  var pw = (rot === 90 || rot === 270) ? bounds.size.height : bounds.size.width;
  var ph = (rot === 90 || rot === 270) ? bounds.size.width : bounds.size.height;
  var scale = {scale};
  var w = Math.round(pw * scale);
  var h = Math.round(ph * scale);
  var rep = $.NSBitmapImageRep.alloc.initWithBitmapDataPlanesPixelsWidePixelsHighBitsPerSampleSamplesPerPixelHasAlphaIsPlanarColorSpaceNameBytesPerRowBitsPerPixel(
    null, w, h, 8, 4, true, false, $.NSCalibratedRGBColorSpace, 0, 0
  );
  $.NSGraphicsContext.saveGraphicsState;
  var ctx = $.NSGraphicsContext.graphicsContextWithBitmapImageRep(rep);
  $.NSGraphicsContext.setCurrentContext(ctx);
  var cg = ctx.CGContext;
  $.CGContextSetRGBFillColor(cg, 1, 1, 1, 1);
  $.CGContextFillRect(cg, $.CGRectMake(0, 0, w, h));
  $.CGContextScaleCTM(cg, scale, scale);
  page.drawWithBoxToContext($.kPDFDisplayBoxMediaBox, cg);
  $.NSGraphicsContext.restoreGraphicsState;
  var pngData = rep.representationUsingTypeProperties($.NSBitmapImageFileTypePNG, $({{}}));
  pngData.writeToFileAtomically(prevOut, true);
  previewInfo = {{ path: prevOut, width_px: w, height_px: h }};
}}

JSON.stringify({{
  page_count: Number(count),
  page: pageNum,
  label: page.label ? page.label.js : null,
  mediabox: [bounds.origin.x, bounds.origin.y, bounds.size.width, bounds.size.height],
  rotation: Number(page.rotation),
  neighbors: neighbors,
  preview: previewInfo
}});
"""
    out = run_jxa(jxa).strip().splitlines()[-1]
    return json.loads(out)


def render_page_png(
    pdf_path: Path, page_num: int, png_out: Path, scale: float = 2.0
) -> dict:
    """Render a PDF page to PNG at the given scale factor."""
    p_in = json.dumps(str(pdf_path.resolve()))
    p_out = json.dumps(str(png_out.resolve()))
    jxa = f"""
ObjC.import("PDFKit");
ObjC.import("AppKit");
ObjC.import("CoreGraphics");
ObjC.import("Foundation");

var url = $.NSURL.fileURLWithPath({p_in});
var doc = $.PDFDocument.alloc.initWithURL(url);
if (!doc) {{
  throw new Error("Could not open PDF: " + {p_in});
}}
var count = doc.pageCount;
var pageNum = {page_num};
if (pageNum < 1 || pageNum > count) {{
  throw new Error("Page " + pageNum + " out of range (1.." + count + ")");
}}
var page = doc.pageAtIndex(pageNum - 1);
var bounds = page.boundsForBox($.kPDFDisplayBoxMediaBox);
var rot = page.rotation;
var pw = (rot === 90 || rot === 270) ? bounds.size.height : bounds.size.width;
var ph = (rot === 90 || rot === 270) ? bounds.size.width : bounds.size.height;
var scale = {scale};
var w = Math.round(pw * scale);
var h = Math.round(ph * scale);
var rep = $.NSBitmapImageRep.alloc.initWithBitmapDataPlanesPixelsWidePixelsHighBitsPerSampleSamplesPerPixelHasAlphaIsPlanarColorSpaceNameBytesPerRowBitsPerPixel(
  null, w, h, 8, 4, true, false, $.NSCalibratedRGBColorSpace, 0, 0
);
$.NSGraphicsContext.saveGraphicsState;
var ctx = $.NSGraphicsContext.graphicsContextWithBitmapImageRep(rep);
$.NSGraphicsContext.setCurrentContext(ctx);
var cg = ctx.CGContext;
$.CGContextSetRGBFillColor(cg, 1, 1, 1, 1);
$.CGContextFillRect(cg, $.CGRectMake(0, 0, w, h));
$.CGContextScaleCTM(cg, scale, scale);
page.drawWithBoxToContext($.kPDFDisplayBoxMediaBox, cg);
$.NSGraphicsContext.restoreGraphicsState;
var pngData = rep.representationUsingTypeProperties($.NSBitmapImageFileTypePNG, $({{}}));
pngData.writeToFileAtomically({p_out}, true);
JSON.stringify({{ path: {p_out}, width_px: w, height_px: h }});
"""
    out = run_jxa(jxa).strip().splitlines()[-1]
    return json.loads(out)


def verify_pdf_metadata(pdf_path: Path) -> dict:
    """Return page count, MediaBox, rotation, file size, and /Subtype /Image audit."""
    p_in = json.dumps(str(pdf_path.resolve()))
    jxa = f"""
ObjC.import("PDFKit");
ObjC.import("Foundation");

var url = $.NSURL.fileURLWithPath({p_in});
var doc = $.PDFDocument.alloc.initWithURL(url);
if (!doc) {{
  throw new Error("Could not open PDF: " + {p_in});
}}
var page = doc.pageAtIndex(0);
var bounds = page.boundsForBox($.kPDFDisplayBoxMediaBox);
JSON.stringify({{
  page_count: Number(doc.pageCount),
  mediabox: [bounds.origin.x, bounds.origin.y, bounds.size.width, bounds.size.height],
  rotation: Number(page.rotation)
}});
"""
    info = json.loads(run_jxa(jxa).strip().splitlines()[-1])
    raw = pdf_path.read_bytes()
    info["size_bytes"] = len(raw)
    info["images"] = audit_images(raw)
    info["large_images"] = [
        img for img in info["images"] if max(img["width"], img["height"]) >= 500
    ]
    return info


def audit_images(pdf_bytes: bytes) -> list[dict]:
    """Find /Subtype /Image XObjects and their pixel dimensions."""
    images = []
    for m in re.finditer(rb"(\d+)\s+0\s+obj\s*<<(.*?)>>", pdf_bytes, re.DOTALL):
        body = m.group(2)
        if b"/Subtype /Image" in body or b"/Subtype/Image" in body:
            w = re.search(rb"/Width\s+(\d+)", body)
            h = re.search(rb"/Height\s+(\d+)", body)
            if w and h:
                images.append(
                    {
                        "obj": int(m.group(1)),
                        "width": int(w.group(1)),
                        "height": int(h.group(1)),
                    }
                )
    return images


def extract_content_streams(pdf_bytes: bytes) -> list[str]:
    """Decompress PDF page content streams, skipping images and TrueType font streams."""
    streams = []
    for m in re.finditer(
        rb"(\d+)\s+0\s+obj\s*<<(.*?)>>\s*stream\r?\n(.*?)\r?\nendstream",
        pdf_bytes,
        re.DOTALL,
    ):
        hdr = m.group(2)
        raw = m.group(3)
        if b"/Subtype /Image" in hdr or b"/Subtype/Image" in hdr:
            continue
        if b"/FlateDecode" in hdr:
            try:
                dec = zlib.decompress(raw)
            except zlib.error:
                continue
        else:
            dec = raw
        if dec.startswith((b"true\x00", b"\x00\x01\x00\x00")):
            continue
        streams.append(dec.decode("latin1", errors="ignore"))
    return streams


def detect_footer_max_y(streams: list[str]) -> float:
    """Estimate maximum Y of bottom footer logos/page numbers (within bottom 120 pt)."""
    max_y = 0.0
    for text in streams:
        for m in re.finditer(
            r"([-0-9.]+)\s+([-0-9.]+)\s+([-0-9.]+)\s+([-0-9.]+)\s+([-0-9.]+)\s+([-0-9.]+)\s+cm\s+/Im\S+\s+Do",
            text,
        ):
            d, f = float(m.group(4)), float(m.group(6))
            if 0 < f < 120 and 0 < d < 120 and (f + d) < 120:
                max_y = max(max_y, f + d)
        for bt in re.finditer(r"\bBT\b(.*?)\bET\b", text, re.DOTALL):
            block = bt.group(1)
            for tm in re.finditer(
                r"([-0-9.]+)\s+([-0-9.]+)\s+([-0-9.]+)\s+([-0-9.]+)\s+([-0-9.]+)\s+([-0-9.]+)\s+Tm",
                block,
            ):
                a, d, ty = float(tm.group(1)), float(tm.group(4)), float(tm.group(6))
                if 0 < ty < 120:
                    est_h = max(abs(a), abs(d), 14.0)
                    max_y = max(max_y, ty + est_h)
    return round(max_y, 3)


def detect_crop_box(
    pdf_bytes: bytes, page_w: float, page_h: float, margin: float = 18.0
) -> dict:
    """Auto-detect the schematic crop box (x, y, w, h) excluding bottom footers."""
    streams = extract_content_streams(pdf_bytes)
    footer_max_y = detect_footer_max_y(streams)

    # Pass 1: Look for an explicit page-coordinate sheet rectangle (e.g., KiCad A3 frame clip)
    sheet_candidates = []
    for text in streams:
        for m in re.finditer(
            r"([-0-9.]+)\s+([-0-9.]+)\s+([-0-9.]+)\s+([-0-9.]+)\s+re\b", text
        ):
            x, y, w, h = (
                float(m.group(1)),
                float(m.group(2)),
                float(m.group(3)),
                float(m.group(4)),
            )
            is_full_page = abs(w - page_w) <= 2.0 and abs(h - page_h) <= 2.0
            if (
                not is_full_page
                and x > 0
                and y > footer_max_y
                and w > 0.55 * page_w
                and h > 0.55 * page_h
                and (x + w) <= page_w + 1.0
                and (y + h) <= page_h + 1.0
            ):
                sheet_candidates.append((w * h, x, y, w, h))

    if sheet_candidates:
        sheet_candidates.sort(reverse=True)
        _, x, y, w, h = sheet_candidates[0]
        return {
            "crop": [round(x, 3), round(y, 3), round(w, 3), round(h, 3)],
            "method": "sheet-rect",
            "footer_max_y": footer_max_y,
        }

    # Pass 2: Compute tight bounding box of vector path vertices above footer_max_y
    xs: list[float] = []
    ys: list[float] = []
    y_floor = footer_max_y if footer_max_y > 0 else 0.0
    for text in streams:
        stripped = re.sub(r"\bBT\b.*?\bET\b", " ", text, flags=re.DOTALL)
        for m in re.finditer(r"([-0-9.]+)\s+([-0-9.]+)\s+(?:m|l)\b", stripped):
            vx, vy = float(m.group(1)), float(m.group(2))
            if 0.0 <= vx <= page_w and y_floor < vy <= page_h:
                xs.append(vx)
                ys.append(vy)
        for m in re.finditer(
            r"([-0-9.]+)\s+([-0-9.]+)\s+([-0-9.]+)\s+([-0-9.]+)\s+([-0-9.]+)\s+([-0-9.]+)\s+c\b",
            stripped,
        ):
            for idx in (1, 3, 5):
                vx, vy = float(m.group(idx)), float(m.group(idx + 1))
                if 0.0 <= vx <= page_w and y_floor < vy <= page_h:
                    xs.append(vx)
                    ys.append(vy)

    if xs and ys:
        x0 = max(0.0, min(xs) - margin)
        y0 = max(footer_max_y + 2.0 if footer_max_y > 0 else 0.0, min(ys) - margin)
        x1 = min(page_w, max(xs) + margin)
        y1 = min(page_h, max(ys) + margin)
        return {
            "crop": [round(x0, 3), round(y0, 3), round(x1 - x0, 3), round(y1 - y0, 3)],
            "method": "vector-bounds",
            "footer_max_y": footer_max_y,
        }

    return {
        "crop": [0.0, 0.0, round(page_w, 3), round(page_h, 3)],
        "method": "full-page",
        "footer_max_y": footer_max_y,
    }


def extract_via_coregraphics(
    src_pdf: Path, page_num: int, out_pdf: Path, crop: list[float], rotate_cw: int
) -> None:
    """Losslessly crop and rotate a PDF page via Swift CoreGraphics."""
    crop_x, crop_y, crop_w, crop_h = crop
    if rotate_cw in (90, -90, 270):
        out_w, out_h = crop_h, crop_w
    elif rotate_cw in (0, 180):
        out_w, out_h = crop_w, crop_h
    else:
        raise ValueError(
            f"Unsupported rotation {rotate_cw}; choose from 0, 90, -90, 180"
        )

    swift_code = """
import Foundation
import CoreGraphics

let env = ProcessInfo.processInfo.environment
guard
    let srcPath = env["EXTRACT_SRC_PDF"],
    let pageStr = env["EXTRACT_PAGE"], let pageNum = Int(pageStr),
    let outPath = env["EXTRACT_OUT_PDF"],
    let cxStr = env["EXTRACT_CROP_X"], let cropX = Double(cxStr),
    let cyStr = env["EXTRACT_CROP_Y"], let cropY = Double(cyStr),
    let cwStr = env["EXTRACT_CROP_W"], let cropW = Double(cwStr),
    let chStr = env["EXTRACT_CROP_H"], let cropH = Double(chStr),
    let owStr = env["EXTRACT_OUT_W"], let outW = Double(owStr),
    let ohStr = env["EXTRACT_OUT_H"], let outH = Double(ohStr),
    let rotStr = env["EXTRACT_ROTATE"], let rotCW = Int(rotStr)
else {
    fputs("Missing EXTRACT_* environment variables\\n", stderr)
    exit(1)
}

let srcUrl = URL(fileURLWithPath: srcPath) as CFURL
guard let srcDoc = CGPDFDocument(srcUrl), let page = srcDoc.page(at: pageNum) else {
    fputs("Failed to open source PDF or page \\(pageNum)\\n", stderr)
    exit(1)
}

let outUrl = URL(fileURLWithPath: outPath) as CFURL
var mediaBox = CGRect(x: 0, y: 0, width: outW, height: outH)
guard let ctx = CGContext(outUrl, mediaBox: &mediaBox, nil) else {
    fputs("Failed to create CGPDFContext\\n", stderr)
    exit(1)
}

ctx.beginPDFPage(nil)
ctx.clip(to: mediaBox)

switch rotCW {
case 90:
    ctx.translateBy(x: 0, y: CGFloat(outH))
    ctx.rotate(by: -.pi / 2)
case -90, 270:
    ctx.translateBy(x: CGFloat(outW), y: 0)
    ctx.rotate(by: .pi / 2)
case 180:
    ctx.translateBy(x: CGFloat(outW), y: CGFloat(outH))
    ctx.rotate(by: .pi)
default:
    break
}

ctx.translateBy(x: CGFloat(-cropX), y: CGFloat(-cropY))
ctx.drawPDFPage(page)
ctx.endPDFPage()
ctx.closePDF()
"""
    os.makedirs("/tmp/swift-cache", exist_ok=True)
    os.makedirs("/tmp/clang-cache", exist_ok=True)
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["CLANG_MODULE_CACHE_PATH"] = "/tmp/clang-cache"
    env["EXTRACT_SRC_PDF"] = str(src_pdf.resolve())
    env["EXTRACT_PAGE"] = str(page_num)
    env["EXTRACT_OUT_PDF"] = str(out_pdf.resolve())
    env["EXTRACT_CROP_X"] = f"{crop_x:.6f}"
    env["EXTRACT_CROP_Y"] = f"{crop_y:.6f}"
    env["EXTRACT_CROP_W"] = f"{crop_w:.6f}"
    env["EXTRACT_CROP_H"] = f"{crop_h:.6f}"
    env["EXTRACT_OUT_W"] = f"{out_w:.6f}"
    env["EXTRACT_OUT_H"] = f"{out_h:.6f}"
    env["EXTRACT_ROTATE"] = str(rotate_cw)

    cmd = ["swift", "-module-cache-path", "/tmp/swift-cache", "-e", swift_code]
    res = subprocess.run(cmd, check=False, capture_output=True, text=True, env=env)
    if res.returncode != 0:
        raise RuntimeError(
            f"swift extraction failed ({res.returncode}): {res.stderr.strip()}"
        )


def parse_crop_arg(crop_str: str) -> list[float]:
    parts = [float(x.strip()) for x in crop_str.split(",")]
    if len(parts) != 4 or parts[2] <= 0 or parts[3] <= 0:
        raise argparse.ArgumentTypeError(
            "Crop must be x,y,w,h with positive width and height"
        )
    return parts


def cmd_inspect(args: argparse.Namespace) -> int:
    pdf_path = Path(args.pdf)
    if not pdf_path.is_file():
        print(f"Error: PDF not found: {pdf_path}", file=sys.stderr)
        return 1
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tf:
        tmp_single = Path(tf.name)
    try:
        preview_path = Path(args.preview) if args.preview else None
        info = get_pdf_info_and_single_page(
            pdf_path, args.page, tmp_single, preview_path, args.scale
        )
        raw = tmp_single.read_bytes()
        crop_info = detect_crop_box(
            raw, info["mediabox"][2], info["mediabox"][3], args.margin
        )
        result = {
            "source": str(pdf_path),
            "page_count": info["page_count"],
            "page": info["page"],
            "label": info["label"],
            "mediabox": info["mediabox"],
            "rotation": info["rotation"],
            "single_page_bytes": len(raw),
            "images": audit_images(raw),
            "detected_crop": crop_info,
            "neighbors": info["neighbors"],
            "preview": info["preview"],
        }
        print(json.dumps(result, indent=2))
        return 0
    finally:
        tmp_single.unlink(missing_ok=True)


def cmd_extract(args: argparse.Namespace) -> int:
    pdf_path = Path(args.pdf)
    out_path = Path(args.output)
    if not pdf_path.is_file():
        print(f"Error: PDF not found: {pdf_path}", file=sys.stderr)
        return 1

    if args.crop:
        crop = args.crop
        crop_method = "manual"
        footer_max_y = None
    else:
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tf:
            tmp_single = Path(tf.name)
        try:
            info = get_pdf_info_and_single_page(pdf_path, args.page, tmp_single)
            raw = tmp_single.read_bytes()
            detected = detect_crop_box(
                raw, info["mediabox"][2], info["mediabox"][3], args.margin
            )
            crop = detected["crop"]
            crop_method = detected["method"]
            footer_max_y = detected["footer_max_y"]
        finally:
            tmp_single.unlink(missing_ok=True)

    extract_via_coregraphics(pdf_path, args.page, out_path, crop, args.rotate)
    verified = verify_pdf_metadata(out_path)
    preview_info = None
    if args.preview:
        preview_info = render_page_png(out_path, 1, Path(args.preview), args.scale)

    result = {
        "source": str(pdf_path),
        "page": args.page,
        "output": str(out_path),
        "rotate_cw": args.rotate,
        "crop": crop,
        "crop_method": crop_method,
        "footer_max_y": footer_max_y,
        "verified": verified,
        "preview": preview_info,
    }
    print(json.dumps(result, indent=2))

    if verified["page_count"] != 1 or verified["rotation"] != 0:
        print("Error: Extracted PDF failed page_count/rotation check", file=sys.stderr)
        return 1
    return 0


def cmd_render(args: argparse.Namespace) -> int:
    pdf_path = Path(args.pdf)
    if not pdf_path.is_file():
        print(f"Error: PDF not found: {pdf_path}", file=sys.stderr)
        return 1
    info = render_page_png(pdf_path, args.page, Path(args.output), args.scale)
    print(json.dumps(info, indent=2))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_ins = sub.add_parser(
        "inspect", help="Inspect a PDF page and detect its schematic crop box"
    )
    p_ins.add_argument("pdf", help="Source PDF path")
    p_ins.add_argument("--page", type=int, required=True, help="1-based page number")
    p_ins.add_argument(
        "--margin", type=float, default=18.0, help="Margin around vector bounds (pt)"
    )
    p_ins.add_argument("--preview", help="Optional output PNG preview path")
    p_ins.add_argument(
        "--scale",
        type=float,
        default=2.0,
        help="Preview render scale (default 2.0 = 144 DPI)",
    )
    p_ins.set_defaults(func=cmd_inspect)

    p_ext = sub.add_parser(
        "extract", help="Losslessly crop and rotate a PDF schematic page"
    )
    p_ext.add_argument("pdf", help="Source PDF path")
    p_ext.add_argument("--page", type=int, required=True, help="1-based page number")
    p_ext.add_argument("--output", required=True, help="Destination PDF path")
    p_ext.add_argument(
        "--rotate",
        type=int,
        default=90,
        choices=[0, 90, -90, 180, 270],
        help="Clockwise rotation in degrees (default: 90)",
    )
    p_ext.add_argument(
        "--crop", type=parse_crop_arg, help="Manual crop box x,y,w,h in source pt"
    )
    p_ext.add_argument(
        "--margin",
        type=float,
        default=18.0,
        help="Auto-crop margin around vector bounds (pt)",
    )
    p_ext.add_argument("--preview", help="Optional verification PNG preview path")
    p_ext.add_argument(
        "--scale", type=float, default=2.0, help="Preview render scale (default 2.0)"
    )
    p_ext.set_defaults(func=cmd_extract)

    p_ren = sub.add_parser("render", help="Render a PDF page to PNG")
    p_ren.add_argument("pdf", help="PDF path")
    p_ren.add_argument(
        "--page", type=int, default=1, help="1-based page number (default: 1)"
    )
    p_ren.add_argument("--output", required=True, help="Output PNG path")
    p_ren.add_argument(
        "--scale", type=float, default=2.0, help="Render scale (default 2.0)"
    )
    p_ren.set_defaults(func=cmd_render)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())

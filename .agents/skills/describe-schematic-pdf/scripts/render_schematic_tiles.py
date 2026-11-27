#!/usr/bin/env python3
"""Render high-resolution overlapping tiles, zoom crops, and manual searches from PDFs on macOS."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path


def _swift_env_and_cache() -> tuple[dict[str, str], str]:
    uid = os.getuid() if hasattr(os, "getuid") else 0
    tmp = tempfile.gettempdir()
    swift_cache = os.path.join(tmp, f"describe-schematic-pdf-swift-cache-{uid}")
    clang_cache = os.path.join(tmp, f"describe-schematic-pdf-clang-cache-{uid}")
    os.makedirs(swift_cache, exist_ok=True)
    os.makedirs(clang_cache, exist_ok=True)
    env = os.environ.copy()
    env["CLANG_MODULE_CACHE_PATH"] = clang_cache
    return env, swift_cache


def run_swift(swift_code: str, args: list[str]) -> str:
    """Execute inline Swift via /usr/bin/swift using user-scoped temp caches."""
    env, swift_cache = _swift_env_and_cache()
    cmd = ["swift", "-module-cache-path", swift_cache, "-e", swift_code, *args]
    res = subprocess.run(cmd, check=False, capture_output=True, text=True, env=env)
    if res.returncode != 0:
        raise RuntimeError(
            f"swift failed ({res.returncode}): {res.stderr.strip() or res.stdout.strip()}"
        )
    return res.stdout


def cmd_tile(args: argparse.Namespace) -> None:
    pdf_path = Path(args.pdf).resolve()
    if not pdf_path.is_file():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = args.stem or pdf_path.stem

    swift_code = r"""
import Foundation
import PDFKit
import AppKit

let args = CommandLine.arguments
let pdfPath = args[1]
let outDir = args[2]
let stem = args[3]
let pageNum = Int(args[4])!
let cols = Int(args[5])!
let rows = Int(args[6])!
let scale = CGFloat(Double(args[7])!)
let overlap = CGFloat(Double(args[8])!)

guard let doc = PDFDocument(url: URL(fileURLWithPath: pdfPath)) else {
    fputs("Failed to open PDF: \(pdfPath)\n", stderr)
    exit(1)
}
let pageCount = doc.pageCount
guard pageNum >= 1 && pageNum <= pageCount, let page = doc.page(at: pageNum - 1) else {
    fputs("Page \(pageNum) out of range (1..\(pageCount))\n", stderr)
    exit(1)
}

let bounds = page.bounds(for: .mediaBox)
let tileW = bounds.width / CGFloat(cols)
let tileH = bounds.height / CGFloat(rows)
var tiles: [[String: Any]] = []

for r in 0..<rows {
    for c in 0..<cols {
        let x0 = max(bounds.minX, bounds.minX + CGFloat(c) * tileW - overlap)
        let x1 = min(bounds.maxX, bounds.minX + CGFloat(c + 1) * tileW + overlap)
        let yTop = bounds.maxY - CGFloat(r) * tileH
        let yBot = bounds.maxY - CGFloat(r + 1) * tileH
        let y0 = max(bounds.minY, yBot - overlap)
        let y1 = min(bounds.maxY, yTop + overlap)
        let cropW = x1 - x0
        let cropH = y1 - y0
        let pxW = Int(ceil(cropW * scale))
        let pxH = Int(ceil(cropH * scale))

        guard let cs = CGColorSpace(name: CGColorSpace.sRGB),
              let ctx = CGContext(
                data: nil, width: pxW, height: pxH, bitsPerComponent: 8, bytesPerRow: 0,
                space: cs, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue
              ) else {
            fputs("Failed to allocate CGContext\n", stderr)
            exit(1)
        }
        ctx.setFillColor(CGColor(red: 1, green: 1, blue: 1, alpha: 1))
        ctx.fill(CGRect(x: 0, y: 0, width: pxW, height: pxH))
        ctx.scaleBy(x: scale, y: scale)
        ctx.translateBy(x: -x0, y: -y0)
        page.draw(with: .mediaBox, to: ctx)

        let outPath = "\(outDir)/\(stem)_r\(r)_c\(c).png"
        guard let cgImg = ctx.makeImage(),
              let png = NSBitmapImageRep(cgImage: cgImg).representation(using: .png, properties: [:]) else {
            fputs("Failed to encode PNG\n", stderr)
            exit(1)
        }
        try png.write(to: URL(fileURLWithPath: outPath))
        tiles.append([
            "row": r,
            "col": c,
            "pdf_rect": [Double(x0), Double(y0), Double(cropW), Double(cropH)],
            "width_px": pxW,
            "height_px": pxH,
            "path": outPath,
        ])
    }
}

let payload: [String: Any] = [
    "pdf": pdfPath,
    "page": pageNum,
    "page_count": pageCount,
    "mediabox": [Double(bounds.minX), Double(bounds.minY), Double(bounds.width), Double(bounds.height)],
    "scale": Double(scale),
    "tiles": tiles,
]
let data = try JSONSerialization.data(withJSONObject: payload, options: [.prettyPrinted, .sortedKeys])
print(String(data: data, encoding: .utf8)!)
"""
    out = run_swift(
        swift_code,
        [
            str(pdf_path),
            str(out_dir),
            stem,
            str(args.page),
            str(args.cols),
            str(args.rows),
            str(args.scale),
            str(args.overlap),
        ],
    )
    print(out.strip())


def cmd_crop(args: argparse.Namespace) -> None:
    pdf_path = Path(args.pdf).resolve()
    if not pdf_path.is_file():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    parts = [p.strip() for p in args.rect.split(",")]
    if len(parts) != 4:
        raise ValueError("--rect must be x,y,w,h in PDF points (origin bottom-left)")
    x, y, w, h = (float(v) for v in parts)
    if w <= 0 or h <= 0:
        raise ValueError("Crop width and height must be positive")

    out_path = Path(args.output).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    swift_code = r"""
import Foundation
import PDFKit
import AppKit

let args = CommandLine.arguments
let pdfPath = args[1]
let outPath = args[2]
let pageNum = Int(args[3])!
let rx = CGFloat(Double(args[4])!)
let ry = CGFloat(Double(args[5])!)
let rw = CGFloat(Double(args[6])!)
let rh = CGFloat(Double(args[7])!)
let scale = CGFloat(Double(args[8])!)

guard let doc = PDFDocument(url: URL(fileURLWithPath: pdfPath)) else {
    fputs("Failed to open PDF: \(pdfPath)\n", stderr)
    exit(1)
}
let pageCount = doc.pageCount
guard pageNum >= 1 && pageNum <= pageCount, let page = doc.page(at: pageNum - 1) else {
    fputs("Page \(pageNum) out of range (1..\(pageCount))\n", stderr)
    exit(1)
}

let pxW = Int(ceil(rw * scale))
let pxH = Int(ceil(rh * scale))
guard let cs = CGColorSpace(name: CGColorSpace.sRGB),
      let ctx = CGContext(
        data: nil, width: pxW, height: pxH, bitsPerComponent: 8, bytesPerRow: 0,
        space: cs, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue
      ) else {
    fputs("Failed to allocate CGContext\n", stderr)
    exit(1)
}
ctx.setFillColor(CGColor(red: 1, green: 1, blue: 1, alpha: 1))
ctx.fill(CGRect(x: 0, y: 0, width: pxW, height: pxH))
ctx.scaleBy(x: scale, y: scale)
ctx.translateBy(x: -rx, y: -ry)
page.draw(with: .mediaBox, to: ctx)

guard let cgImg = ctx.makeImage(),
      let png = NSBitmapImageRep(cgImage: cgImg).representation(using: .png, properties: [:]) else {
    fputs("Failed to encode PNG\n", stderr)
    exit(1)
}
try png.write(to: URL(fileURLWithPath: outPath))

let payload: [String: Any] = [
    "pdf": pdfPath,
    "page": pageNum,
    "rect": [Double(rx), Double(ry), Double(rw), Double(rh)],
    "scale": Double(scale),
    "width_px": pxW,
    "height_px": pxH,
    "output": outPath,
]
let data = try JSONSerialization.data(withJSONObject: payload, options: [.prettyPrinted, .sortedKeys])
print(String(data: data, encoding: .utf8)!)
"""
    out = run_swift(
        swift_code,
        [
            str(pdf_path),
            str(out_path),
            str(args.page),
            str(x),
            str(y),
            str(w),
            str(h),
            str(args.scale),
        ],
    )
    print(out.strip())


def cmd_search_manual(args: argparse.Namespace) -> None:
    pdf_path = Path(args.pdf).resolve()
    if not pdf_path.is_file():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    swift_code = r"""
import Foundation
import PDFKit

let args = CommandLine.arguments
let pdfPath = args[1]
let maxPerTerm = Int(args[2])!
let terms = Array(args[3...])

guard let doc = PDFDocument(url: URL(fileURLWithPath: pdfPath)) else {
    fputs("Failed to open PDF: \(pdfPath)\n", stderr)
    exit(1)
}
print("=== \(pdfPath) (\(doc.pageCount) pages) ===")
for i in 0..<doc.pageCount {
    guard let txt = doc.page(at: i)?.string else { continue }
    let lines = txt.components(separatedBy: .newlines)
    for t in terms {
        let hits = lines.filter { $0.localizedCaseInsensitiveContains(t) }
        for h in hits.prefix(maxPerTerm) {
            let trimmed = h.trimmingCharacters(in: .whitespacesAndNewlines)
            if !trimmed.isEmpty {
                print("p.\(i + 1) [\(t)]: \(trimmed)")
            }
        }
    }
}
"""
    out = run_swift(swift_code, [str(pdf_path), str(args.max_per_term), *args.terms])
    print(out.strip())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_tile = sub.add_parser(
        "tile", help="Render overlapping high-resolution tiles of a schematic PDF page"
    )
    p_tile.add_argument("pdf", help="Path to schematic PDF")
    p_tile.add_argument(
        "--out-dir", required=True, help="Directory for output PNG tiles"
    )
    p_tile.add_argument("--stem", help="Filename stem for tiles (default: PDF stem)")
    p_tile.add_argument(
        "--page", type=int, default=1, help="1-based PDF page number (default: 1)"
    )
    p_tile.add_argument("--cols", type=int, default=3, help="Grid columns (default: 3)")
    p_tile.add_argument("--rows", type=int, default=2, help="Grid rows (default: 2)")
    p_tile.add_argument(
        "--scale", type=float, default=4.5, help="Render scale factor (default: 4.5)"
    )
    p_tile.add_argument(
        "--overlap",
        type=float,
        default=35.0,
        help="Tile overlap in PDF points (default: 35)",
    )
    p_tile.set_defaults(func=cmd_tile)

    p_crop = sub.add_parser(
        "crop", help="Render a zoomed crop in PDF coordinates (origin bottom-left)"
    )
    p_crop.add_argument("pdf", help="Path to schematic PDF")
    p_crop.add_argument("--rect", required=True, help="Crop rect x,y,w,h in PDF points")
    p_crop.add_argument("--output", required=True, help="Output PNG path")
    p_crop.add_argument(
        "--page", type=int, default=1, help="1-based PDF page number (default: 1)"
    )
    p_crop.add_argument(
        "--scale", type=float, default=12.0, help="Render scale factor (default: 12.0)"
    )
    p_crop.set_defaults(func=cmd_crop)

    p_search = sub.add_parser(
        "search-manual", help="Search a manual PDF for BOM/calibration terms"
    )
    p_search.add_argument("pdf", help="Path to manual PDF")
    p_search.add_argument("terms", nargs="+", help="Case-insensitive search terms")
    p_search.add_argument(
        "--max-per-term",
        type=int,
        default=4,
        help="Max lines per page/term (default: 4)",
    )
    p_search.set_defaults(func=cmd_search_manual)

    args = parser.parse_args()
    try:
        args.func(args)
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

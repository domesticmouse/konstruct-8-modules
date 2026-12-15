"""JLCPCB mainboard Gerber, Excellon drill, BOM, and DNP-filtered CPL exporter."""

from __future__ import annotations

import csv
import pathlib
import re
import shutil
import subprocess
import tempfile
import zipfile
from typing import Any

from .bootstrap import KICAD_CLI, repo_root

_EXPECTED_BOM_HEADER = ["Comment", "Designator", "Footprint", "LCSC Part #"]

# KiCad -> JLCPCB/EasyEDA footprint rotation offsets (degrees CCW) verified
# against live EasyEDA footprint pad geometry (easyeda.com/api/products/<Cxxxxx>):
# - SOIC-*: EasyEDA *-BL (Pin 1 bottom-left, horizontal) vs KiCad vertical -> +270 deg
# - SOT-23: EasyEDA SOT-23-3_*-BR (Pin 1 bottom-right, Pin 3 left) vs KiCad -> +180 deg
_JLCPCB_FOOTPRINT_ROTATION_OFFSETS: tuple[tuple[re.Pattern[str], float], ...] = (
    (re.compile(r"^SOIC-"), 270.0),
    (re.compile(r"^SOT-23"), 180.0),
)


def jlcpcb_cpl_rotation(kicad_rotation: float, layer: str, footprint: str) -> float:
    """Convert a KiCad footprint rotation into JLCPCB CPL rotation (degrees in [0, 360)).

    Matches Bouni/kicad-jlcpcb-tools:
    - Bottom-layer components are mirrored on the Y-axis: ``(180 - rot) % 360``.
    - Package-specific KiCad-to-JLCPCB offsets (e.g. ``^SOIC-`` +270, ``^SOT-23`` -90)
      are then added modulo 360.
    """
    rot = float(kicad_rotation)
    rot = (180.0 - rot) % 360.0 if layer.strip().upper().startswith("B") else rot % 360.0
    fp = footprint.strip()
    for pattern, offset in _JLCPCB_FOOTPRINT_ROTATION_OFFSETS:
        if pattern.search(fp):
            rot = (rot + offset) % 360.0
            break
    return 0.0 if abs(rot) < 1e-9 or abs(rot - 360.0) < 1e-9 else rot


def _read_bom_footprints(bom_path: pathlib.Path) -> dict[str, str]:
    with bom_path.open("r", newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    ref_to_fp: dict[str, str] = {}
    for row in rows:
        fp = (row.get("Footprint") or "").strip()
        for tok in (row.get("Designator") or "").split(","):
            ref = tok.strip()
            if ref:
                ref_to_fp[ref] = fp
    return ref_to_fp


def _apply_jlcpcb_cpl_rotations(cpl_path: pathlib.Path, bom_path: pathlib.Path) -> int:
    """Rewrite Rotation column in ``cpl_path`` with JLCPCB bottom-mirror & package offsets."""
    ref_to_fp = _read_bom_footprints(bom_path)
    with cpl_path.open("r", newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        fieldnames = list(reader.fieldnames or [])
        rows = list(reader)
    if not rows or "Rotation" not in fieldnames:
        return 0
    adjusted = 0
    for row in rows:
        ref = (row.get("Designator") or "").strip()
        layer = (row.get("Layer") or "").strip()
        fp = ref_to_fp.get(ref, "")
        old_rot = float(row["Rotation"])
        new_rot = jlcpcb_cpl_rotation(old_rot, layer, fp)
        if abs((old_rot % 360.0) - new_rot) > 1e-6:
            adjusted += 1
        row["Rotation"] = f"{new_rot:.6f}"
    with cpl_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return adjusted


def _detect_gerber_layers(pcb_path: pathlib.Path) -> str:
    """Return comma-separated Gerber layers including any inner copper layers (In1.Cu, In2.Cu)."""
    text = pcb_path.read_text(encoding="utf-8")
    layers_block = re.search(r"\(layers\b(.*?)\n\t\)", text, re.S)
    inner: list[str] = []
    if layers_block:
        for name in re.findall(r'"(In\d+\.Cu)"', layers_block.group(1)):
            if name not in inner:
                inner.append(name)
    return ",".join(
        [
            "F.Cu",
            *inner,
            "B.Cu",
            "F.Paste",
            "B.Paste",
            "F.SilkS",
            "B.SilkS",
            "F.Mask",
            "B.Mask",
            "Edge.Cuts",
        ]
    )


def _run_checked(cmd: list[str], label: str) -> str:
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"{label} failed (exit {res.returncode}):\n{res.stdout}\n{res.stderr}")
    return res.stdout


def _read_bom_designators(bom_path: pathlib.Path) -> tuple[int, set[str]]:
    with bom_path.open("r", newline="", encoding="utf-8") as fh:
        rows = list(csv.reader(fh))
    if not rows:
        raise RuntimeError(f"BOM CSV is empty: {bom_path}")
    header = rows[0]
    if header != _EXPECTED_BOM_HEADER:
        raise RuntimeError(
            f"Unexpected BOM header in {bom_path}: {header!r} != {_EXPECTED_BOM_HEADER!r}"
        )
    refs: set[str] = set()
    for row in rows[1:]:
        if not row or len(row) < 2:
            continue
        for tok in row[1].split(","):
            ref = tok.strip()
            if ref:
                refs.add(ref)
    return len(rows) - 1, refs


def _read_cpl_designators(cpl_path: pathlib.Path) -> tuple[int, set[str]]:
    with cpl_path.open("r", newline="", encoding="utf-8") as fh:
        rows = list(csv.reader(fh))
    if not rows:
        raise RuntimeError(f"CPL CSV is empty: {cpl_path}")
    refs: set[str] = set()
    for row in rows[1:]:
        if not row or not row[0].strip():
            continue
        refs.add(row[0].strip())
    return len(rows) - 1, refs


def export_mainboard_production(
    pcb_path: pathlib.Path,
    bom_src_path: pathlib.Path,
    production_dir: pathlib.Path,
    base_name: str,
    *,
    smd_side: str = "back",
) -> dict[str, Any]:
    """Export Gerbers, Excellon drills, zip archive, JLCPCB BOM, and BOM-filtered CPL."""
    if not pcb_path.exists():
        raise FileNotFoundError(f"Missing PCB file: {pcb_path}")
    if not bom_src_path.exists():
        raise FileNotFoundError(f"Missing source JLCPCB BOM: {bom_src_path}")

    root = repo_root()
    venv_py = root / ".venv" / "bin" / "python"
    translator = root / ".agents" / "skills" / "bom" / "scripts" / "translate_bom_pnp.py"
    if not venv_py.exists():
        raise FileNotFoundError(f"Missing virtualenv python: {venv_py}")
    if not translator.exists():
        raise FileNotFoundError(f"Missing translate_bom_pnp.py: {translator}")

    production_dir.mkdir(parents=True, exist_ok=True)
    gerber_dir = production_dir / "gerbers"
    zip_path = production_dir / f"{base_name}_gerbers.zip"
    if gerber_dir.exists():
        shutil.rmtree(gerber_dir)
    if zip_path.exists():
        zip_path.unlink()
    gerber_dir.mkdir(parents=True, exist_ok=True)

    gerber_layers = _detect_gerber_layers(pcb_path)
    _run_checked(
        [
            str(KICAD_CLI),
            "pcb",
            "export",
            "gerbers",
            "--layers",
            gerber_layers,
            "--subtract-soldermask",
            "--use-drill-file-origin",
            "--check-zones",
            "--output",
            f"{gerber_dir}/",
            str(pcb_path),
        ],
        "kicad-cli pcb export gerbers",
    )

    _run_checked(
        [
            str(KICAD_CLI),
            "pcb",
            "export",
            "drill",
            "--format",
            "excellon",
            "--drill-origin",
            "plot",
            "--excellon-units",
            "mm",
            "--excellon-separate-th",
            "--excellon-oval-format",
            "route",
            "--generate-map",
            "--map-format",
            "gerberx2",
            "--output",
            f"{gerber_dir}/",
            str(pcb_path),
        ],
        "kicad-cli pcb export drill",
    )

    gerber_files = sorted(item.name for item in gerber_dir.iterdir() if item.is_file())
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for fname in gerber_files:
            zf.write(gerber_dir / fname, arcname=fname)

    bom_dst = production_dir / f"{base_name}_jlcpcb_bom.csv"
    shutil.copy2(bom_src_path, bom_dst)
    bom_rows, bom_refs = _read_bom_designators(bom_dst)

    cpl_dst = production_dir / f"{base_name}_jlcpcb_cpl.csv"
    with tempfile.NamedTemporaryFile("w", suffix=".csv", prefix="kicad_pos_", delete=False) as tf:
        tmp_pos_path = pathlib.Path(tf.name)
    try:
        _run_checked(
            [
                str(KICAD_CLI),
                "pcb",
                "export",
                "pos",
                "--format",
                "csv",
                "--units",
                "mm",
                "--side",
                smd_side,
                "--smd-only",
                "--exclude-dnp",
                "--use-drill-file-origin",
                "--output",
                str(tmp_pos_path),
                str(pcb_path),
            ],
            "kicad-cli pcb export pos",
        )
        _run_checked(
            [
                str(venv_py),
                str(translator),
                "pnp",
                str(tmp_pos_path),
                "-o",
                str(cpl_dst),
                "--units",
                "mm",
                "--bom",
                str(bom_dst),
            ],
            "translate_bom_pnp.py pnp",
        )
    finally:
        tmp_pos_path.unlink(missing_ok=True)

    _apply_jlcpcb_cpl_rotations(cpl_dst, bom_dst)

    cpl_rows, cpl_refs = _read_cpl_designators(cpl_dst)
    missing = sorted(bom_refs - cpl_refs)
    extra = sorted(cpl_refs - bom_refs)
    if missing or extra:
        raise RuntimeError(f"BOM/CPL designator mismatch: missing={missing}, extra={extra}")

    return {
        "gerber_files": gerber_files,
        "zip_path": zip_path,
        "bom_path": bom_dst,
        "cpl_path": cpl_dst,
        "bom_rows": bom_rows,
        "smd_parts": len(bom_refs),
        "cpl_rows": cpl_rows,
    }

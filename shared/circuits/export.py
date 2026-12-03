"""SKiDL export pipeline: ERC, netlist, BOMs, and optional KiCad 10 `.kicad_sch` emission."""

import builtins
import csv
import os
import re
from collections.abc import Callable, Sequence
from pathlib import Path

from skidl import ERC, Net, Part, generate_netlist, generate_schematic, generate_xml

from .env import repo_root


def _natural_ref_key(ref: str) -> tuple[tuple[int, int | str], ...]:
    """Sort designators naturally (e.g., R1, R2, R10 instead of R1, R10, R2)."""
    return tuple(
        (0, int(tok)) if tok.isdigit() else (1, tok)
        for tok in re.split(r"(\d+)", ref.strip())
        if tok
    )


def generate_jlcpcb_bom(file_: str | Path, *, include_tht: bool = False) -> None:
    """Export a grouped JLCPCB PCBA BOM CSV (`Comment,Designator,Footprint,LCSC Part #`)."""
    groups: dict[tuple[str, str, str], list[str]] = {}
    for part in builtins.default_circuit.parts:
        lcsc = part.fields.get("LCSC", "")
        jlc_class = part.fields.get("JLCPCB_Class", "")
        if not lcsc or getattr(part, "dnp", False) or getattr(part, "exclude_from_bom", False):
            continue
        if not include_tht and "THT" in jlc_class:
            continue

        comment = part.value_to_str()
        footprint = getattr(part, "footprint", "").split(":")[-1]
        key = (comment, footprint, lcsc)
        groups.setdefault(key, []).append(part.ref)

    with open(file_, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile, lineterminator="\n")
        writer.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        for (comment, footprint, lcsc), refs in groups.items():
            sorted_refs = sorted(refs, key=_natural_ref_key)
            writer.writerow([comment, ", ".join(sorted_refs), footprint, lcsc])


def _ensure_kicad_project_files(out_dir: Path, base_name: str) -> None:
    """Create a minimal .kicad_pro (if absent) and local fp-lib-table for Eurorack_Custom."""
    pro_path = out_dir / f"{base_name}.kicad_pro"
    if not pro_path.exists():
        pro_path.write_text("{}\n", encoding="utf-8")

    custom_pretty = repo_root() / "shared" / "footprints" / "Eurorack_Custom.pretty"
    rel_uri = Path(os.path.relpath(custom_pretty, out_dir)).as_posix()
    fp_table = (
        "(fp_lib_table\n"
        "  (version 7)\n"
        f'  (lib (name "Eurorack_Custom")(type "KiCad")(uri "${{KIPRJMOD}}/{rel_uri}")'
        '(options "")(descr "Konstruct-8 custom Eurorack footprints"))\n'
        ")\n"
    )
    (out_dir / "fp-lib-table").write_text(fp_table, encoding="utf-8")


def export_module(
    kicad_dir: str | Path,
    base_name: str,
    power_rails: Sequence[Net] = (),
    *,
    top_name: str | None = None,
    sch_mode: str = "labels",
    schematic_builder: Callable[[Path, str], Path | None] | None = None,
    emit_schematic: bool = False,
) -> None:
    """Run ERC, export netlist/BOMs cleanly, and optionally emit KiCad 10 `.kicad_sch`."""
    out_dir = Path(kicad_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    _ensure_kicad_project_files(out_dir, base_name)

    ERC()

    net_path = out_dir / f"{base_name}.net"
    xml_path = out_dir / f"{base_name}_bom.xml"
    csv_path = out_dir / f"{base_name}_jlcpcb_bom.csv"

    generate_netlist(file_=str(net_path))
    generate_xml(file_=str(xml_path))
    generate_jlcpcb_bom(csv_path)

    net_text = net_path.read_text(encoding="utf-8")
    xml_text = xml_path.read_text(encoding="utf-8")
    if '(lib "NO_LIB")' in net_text:
        raise RuntimeError(f'Found (lib "NO_LIB") in {net_path}; symbol library read failed.')
    if "PWR_FLAG" in net_text or "PWR_FLAG" in xml_text:
        raise RuntimeError("PWR_FLAG leaked into .net or _bom.xml output.")

    if schematic_builder is None and not emit_schematic:
        return

    for stale_sch in out_dir.glob("*.kicad_sch"):
        stale_sch.unlink()

    if schematic_builder is not None:
        schematic_builder(out_dir, base_name)
        return

    for idx, rail in enumerate(power_rails):
        flg = Part("power", "PWR_FLAG", tag=f"pwr_flag_{idx}_{rail.name}")
        rail += flg[1]

    if sch_mode == "labels":
        generate_schematic(
            filepath=str(out_dir),
            top_name=top_name or base_name,
            flatness=0.0,
            mode="labels",
        )
    else:
        generate_schematic(
            filepath=str(out_dir),
            top_name=top_name or base_name,
            flatness=0.0,
            auto_stub=True,
            retries=5,
            auto_stub_fallback="raise",
        )

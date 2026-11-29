#!/usr/bin/env python3
"""Extract Through-Hole (THT) hardware and Tayda SKUs from KiCad .net or .kicad_sch files."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

SExp = str | list["SExp"]

THT_FP_INDICATORS: tuple[str, ...] = (
    "_tht",
    ":tht",
    "capacitor_tht",
    "resistor_tht",
    "led_tht",
    "button_switch_tht",
    "connector_idc",
    "connector_pinheader",
    "connector_pinsocket",
    "connector_audio",
    "jack_3.5mm",
    "potentiometer_tht",
    "potentiometer_alpha",
    "sw_toggle",
    "sw_push-",
    "testpoint",
    "to-92",
    "dip-",
    "sip-",
    "axial",
    "radial",
    "d_do-",
)

SMD_FP_INDICATORS: tuple[str, ...] = (
    "_smd",
    ":smd",
    "package_so:",
    "package_to_sot_smd",
    "diode_smd",
    "resistor_smd",
    "capacitor_smd",
    "potentiometer_smd",
)

TAYDA_SKU_RE = re.compile(r"\bA-\d{2,5}\b")
NAT_SORT_RE = re.compile(r"(\d+)")


@dataclass
class Component:
    """Normalized component record extracted from a KiCad netlist or schematic."""

    ref: str
    value: str = ""
    footprint: str = ""
    description: str = ""
    mpn: str = ""
    manufacturer: str = ""
    tayda: str = ""
    jlcpcb_class: str = ""
    silkscreen: str = ""
    notes: str = ""
    dnp: bool = False
    fields: dict[str, str] = field(default_factory=dict)


def natural_sort_key(text: str) -> list[int | str]:
    """Return a key for natural alphanumeric sorting (e.g., R2 before R10)."""
    return [int(tok) if tok.isdigit() else tok.lower() for tok in NAT_SORT_RE.split(text)]


def tokenize_sexp(text: str) -> list[str]:
    """Tokenize KiCad S-expression text into parens, quoted strings, and bare atoms."""
    tokens: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch.isspace():
            i += 1
        elif ch in "()":
            tokens.append(ch)
            i += 1
        elif ch == '"':
            buf: list[str] = []
            i += 1
            while i < n:
                c = text[i]
                if c == "\\" and i + 1 < n:
                    nxt = text[i + 1]
                    if nxt == "n":
                        buf.append("\n")
                    elif nxt == "r":
                        buf.append("\r")
                    elif nxt == "t":
                        buf.append("\t")
                    else:
                        buf.append(nxt)
                    i += 2
                elif c == '"':
                    i += 1
                    break
                else:
                    buf.append(c)
                    i += 1
            tokens.append('"' + "".join(buf))
        else:
            start = i
            while i < n and not text[i].isspace() and text[i] not in '()"':
                i += 1
            tokens.append(text[start:i])
    return tokens


def parse_sexp(text: str) -> SExp:
    """Parse KiCad S-expression text into nested Python lists and strings."""
    tokens = tokenize_sexp(text)
    stack: list[list[SExp]] = [[]]
    for tok in tokens:
        if tok == "(":
            new_list: list[SExp] = []
            stack[-1].append(new_list)
            stack.append(new_list)
        elif tok == ")":
            if len(stack) > 1:
                stack.pop()
        elif tok.startswith('"'):
            stack[-1].append(tok[1:])
        else:
            stack[-1].append(tok)
    root = stack[0]
    return root[0] if len(root) == 1 else root


def _head(node: SExp) -> str | None:
    """Return the tag string of an S-expression list, or None."""
    if isinstance(node, list) and node and isinstance(node[0], str):
        return node[0]
    return None


def _children(node: SExp, tag: str) -> list[list[SExp]]:
    """Return all direct child lists starting with `tag`."""
    if not isinstance(node, list):
        return []
    return [c for c in node[1:] if isinstance(c, list) and _head(c) == tag]


def _child(node: SExp, tag: str) -> list[SExp] | None:
    """Return the first direct child list starting with `tag`, or None."""
    matches = _children(node, tag)
    return matches[0] if matches else None


def _scalar(node: list[SExp] | None) -> str:
    """Return the first string argument of a child node, or empty string."""
    if node and len(node) >= 2 and isinstance(node[1], str):
        return node[1]
    return ""


def _pick_field(fields: dict[str, str], *names: str) -> str:
    """Return the first non-empty field matching any candidate name (case-insensitive)."""
    lowered = {k.lower(): v for k, v in fields.items() if v}
    for name in names:
        if name.lower() in lowered:
            return lowered[name.lower()]
    return ""


def _build_component(
    ref: str,
    *,
    value: str,
    footprint: str,
    description: str,
    fields: dict[str, str],
    dnp_flag: bool,
) -> Component:
    """Build a normalized Component from parsed metadata and custom fields."""
    jlcpcb_class = _pick_field(fields, "JLCPCB_Class", "Assembly", "Mount")
    notes_parts = [
        _pick_field(fields, "Notes", "Note"),
        _pick_field(fields, "BOM Comments", "BOM_Comments", "BOM Notes", "Remarks", "Comment"),
    ]
    notes = "; ".join(p for p in dict.fromkeys(p.strip() for p in notes_parts if p.strip()))
    dnp = dnp_flag or ("dnp" in jlcpcb_class.lower())
    return Component(
        ref=ref,
        value=value,
        footprint=footprint,
        description=description,
        mpn=_pick_field(fields, "MPN", "PartNumber", "Mfr_Part"),
        manufacturer=_pick_field(fields, "Manufacturer", "Mfr", "MFG"),
        tayda=_pick_field(fields, "Tayda", "Tayda_PN", "Tayda_SKU", "Tayda SKU"),
        jlcpcb_class=jlcpcb_class,
        silkscreen=_pick_field(fields, "Silkscreen"),
        notes=notes,
        dnp=dnp,
        fields=fields,
    )


def parse_netlist(path: Path) -> list[Component]:
    """Extract all components from a KiCad .net S-expression netlist."""
    tree = parse_sexp(path.read_text(encoding="utf-8"))
    comps_block = _child(tree, "components")
    if comps_block is None:
        return []

    components: list[Component] = []
    for comp in _children(comps_block, "comp"):
        ref = _scalar(_child(comp, "ref"))
        if not ref:
            continue
        value = _scalar(_child(comp, "value"))
        footprint = _scalar(_child(comp, "footprint"))
        description = _scalar(_child(comp, "description"))

        fields: dict[str, str] = {}
        fields_block = _child(comp, "fields")
        if fields_block is not None:
            for fld in _children(fields_block, "field"):
                fname = _scalar(_child(fld, "name"))
                fval = fld[2] if len(fld) >= 3 and isinstance(fld[2], str) else ""
                if fname:
                    fields[fname] = fval

        dnp_flag = _child(comp, "dnp") is not None
        for prop in _children(comp, "property"):
            if _scalar(_child(prop, "name")).lower() == "dnp":
                dnp_flag = True

        components.append(
            _build_component(
                ref,
                value=value,
                footprint=footprint,
                description=description,
                fields=fields,
                dnp_flag=dnp_flag,
            )
        )
    return components


def _extract_sch_instance_ref(sym: list[SExp]) -> str:
    """Resolve reference from `(instances (project ... (path ... (reference "..."))))`."""
    instances = _child(sym, "instances")
    if instances is None:
        return ""
    for proj in _children(instances, "project"):
        for path_node in _children(proj, "path"):
            ref = _scalar(_child(path_node, "reference"))
            if ref:
                return ref
    return ""


def parse_schematic(path: Path) -> list[Component]:
    """Recursively extract and deduplicate components from a KiCad .kicad_sch hierarchy."""
    merged: dict[str, Component] = {}
    visited: set[Path] = set()

    def walk(sch_path: Path) -> None:
        resolved = sch_path.resolve()
        if resolved in visited or not resolved.exists():
            return
        visited.add(resolved)

        tree = parse_sexp(resolved.read_text(encoding="utf-8"))
        for sym in _children(tree, "symbol"):
            props: dict[str, str] = {}
            for prop in _children(sym, "property"):
                if len(prop) >= 3 and isinstance(prop[1], str) and isinstance(prop[2], str):
                    props[prop[1]] = prop[2]

            ref = _extract_sch_instance_ref(sym) or props.get("Reference", "")
            if not ref or ref.startswith("#"):
                continue

            in_bom = _scalar(_child(sym, "in_bom")).lower()
            dnp_attr = _scalar(_child(sym, "dnp")).lower()
            dnp_flag = dnp_attr == "yes" or in_bom == "no"

            standard_keys = {"Reference", "Value", "Footprint", "Description", "Datasheet"}
            custom_fields = {k: v for k, v in props.items() if k not in standard_keys}
            comp = _build_component(
                ref,
                value=props.get("Value", ""),
                footprint=props.get("Footprint", ""),
                description=props.get("Description", ""),
                fields=custom_fields,
                dnp_flag=dnp_flag,
            )

            if ref not in merged:
                merged[ref] = comp
            else:
                existing = merged[ref]
                for attr in (
                    "value",
                    "footprint",
                    "description",
                    "mpn",
                    "manufacturer",
                    "tayda",
                    "jlcpcb_class",
                    "silkscreen",
                    "notes",
                ):
                    if not getattr(existing, attr) and getattr(comp, attr):
                        setattr(existing, attr, getattr(comp, attr))
                existing.dnp = existing.dnp or comp.dnp
                for k, v in comp.fields.items():
                    if k not in existing.fields or (not existing.fields[k] and v):
                        existing.fields[k] = v

        for sheet in _children(tree, "sheet"):
            for prop in _children(sheet, "property"):
                if len(prop) >= 3 and prop[1] == "Sheetfile" and isinstance(prop[2], str):
                    walk(resolved.parent / prop[2])

    walk(path)
    return list(merged.values())


def is_tht(comp: Component) -> bool:
    """Return True if component is Through-Hole (THT) hardware."""
    if comp.tayda:
        return True
    mount_hint = " ".join(
        part for part in (comp.jlcpcb_class, _pick_field(comp.fields, "Assembly", "Mount")) if part
    ).lower()
    if "tht" in mount_hint:
        return True

    fp_low = comp.footprint.lower()
    if any(ind in fp_low for ind in SMD_FP_INDICATORS):
        return False
    return any(ind in fp_low for ind in THT_FP_INDICATORS)


def match_exclude(comp: Component, patterns: list[str]) -> str | None:
    """Return the first matching `--exclude` pattern (case-insensitive), or None."""
    haystack = " ".join([comp.ref, comp.mpn, comp.value, comp.tayda, comp.footprint]).lower()
    for pat in patterns:
        if pat.lower() in haystack:
            return pat
    return None


def group_components(comps: list[Component]) -> list[dict[str, Any]]:
    """Group THT components by SKU/MPN/footprint (including value when Tayda SKU is missing)."""
    buckets: dict[tuple[str, str, str, str], list[Component]] = {}
    for comp in comps:
        val_key = "" if comp.tayda else comp.value
        key = (comp.tayda, comp.mpn, val_key, comp.footprint)
        buckets.setdefault(key, []).append(comp)

    groups: list[dict[str, Any]] = []
    for (tayda, mpn, _, footprint), items in buckets.items():
        refs = sorted((c.ref for c in items), key=natural_sort_key)
        values = list(dict.fromkeys(c.value for c in items if c.value))
        manufacturers = list(dict.fromkeys(c.manufacturer for c in items if c.manufacturer))
        silks = list(dict.fromkeys(c.silkscreen for c in items if c.silkscreen))
        notes = list(dict.fromkeys(c.notes for c in items if c.notes))
        groups.append(
            {
                "qty": len(items),
                "refs": refs,
                "value": ", ".join(values),
                "mpn": mpn,
                "manufacturer": ", ".join(manufacturers),
                "tayda": tayda,
                "footprint": footprint,
                "dnp": any(c.dnp for c in items),
                "silkscreen_labels": silks,
                "notes": "; ".join(notes),
                "needs_sku_lookup": not bool(tayda),
            }
        )

    groups.sort(key=lambda g: (natural_sort_key(g["refs"][0]), g["tayda"], g["value"]))
    return groups


def extract_mating_skus(groups: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Extract secondary Tayda SKUs (`A-xxxx`) mentioned in notes/comments."""
    found: dict[str, dict[str, Any]] = {}
    for grp in groups:
        own_sku = grp["tayda"]
        notes = grp["notes"]
        if not notes:
            continue
        for sku in TAYDA_SKU_RE.findall(notes):
            if sku == own_sku:
                continue
            entry = found.setdefault(sku, {"sku": sku, "referenced_by": [], "contexts": []})
            for ref in grp["refs"]:
                if ref not in entry["referenced_by"]:
                    entry["referenced_by"].append(ref)
            if notes not in entry["contexts"]:
                entry["contexts"].append(notes)

    result = list(found.values())
    for entry in result:
        entry["referenced_by"].sort(key=natural_sort_key)
        entry["context"] = " | ".join(entry.pop("contexts"))
    result.sort(key=lambda e: natural_sort_key(e["sku"]))
    return result


def analyze(
    path: Path,
    *,
    excludes: list[str],
    exclude_dnp: bool,
) -> dict[str, Any]:
    """Parse `path` and return grouped THT BOM analysis payload."""
    suffix = path.suffix.lower()
    if suffix == ".net":
        components = parse_netlist(path)
    elif suffix == ".kicad_sch":
        components = parse_schematic(path)
    else:
        raise ValueError(f"Unsupported file type {path.suffix!r} (expected .net or .kicad_sch)")

    active_tht: list[Component] = []
    dnp_tht: list[Component] = []
    excluded_tht: list[dict[str, str]] = []
    non_tht_count = 0

    for comp in components:
        if not is_tht(comp):
            non_tht_count += 1
            continue
        matched = match_exclude(comp, excludes)
        if matched is not None:
            excluded_tht.append(
                {
                    "ref": comp.ref,
                    "value": comp.value,
                    "mpn": comp.mpn,
                    "tayda": comp.tayda,
                    "reason": f"matched --exclude {matched!r}",
                }
            )
            continue
        if comp.dnp:
            if exclude_dnp:
                excluded_tht.append(
                    {
                        "ref": comp.ref,
                        "value": comp.value,
                        "mpn": comp.mpn,
                        "tayda": comp.tayda,
                        "reason": "dnp (--exclude-dnp)",
                    }
                )
            else:
                dnp_tht.append(comp)
        else:
            active_tht.append(comp)

    core_groups = group_components(active_tht)
    dnp_groups = group_components(dnp_tht)
    excluded_tht.sort(key=lambda item: natural_sort_key(item["ref"]))
    mating_skus = extract_mating_skus(core_groups + dnp_groups)

    return {
        "summary": {
            "source": str(path),
            "total_components": len(components),
            "active_tht_components": len(active_tht),
            "dnp_tht_components": len(dnp_tht),
            "excluded_tht_components": len(excluded_tht),
            "non_tht_components": non_tht_count,
            "core_sku_groups": len(core_groups),
            "dnp_sku_groups": len(dnp_groups),
            "missing_sku_groups": sum(1 for g in core_groups if g["needs_sku_lookup"]),
            "referenced_mating_skus_count": len(mating_skus),
        },
        "core_groups": core_groups,
        "dnp_groups": dnp_groups,
        "referenced_mating_skus": mating_skus,
        "excluded": excluded_tht,
    }


def format_markdown(payload: dict[str, Any]) -> str:
    """Format analysis payload into concise terminal-readable Markdown."""
    s = payload["summary"]
    lines = [
        f"# THT Extraction: {s['source']}",
        "",
        (
            f"- Total: {s['total_components']} | Active THT: {s['active_tht_components']} | "
            f"DNP THT: {s['dnp_tht_components']} | Excluded THT: {s['excluded_tht_components']} | "
            f"Non-THT: {s['non_tht_components']}"
        ),
        (
            f"- Core SKU groups: {s['core_sku_groups']} "
            f"(missing Tayda SKU: {s['missing_sku_groups']}) | "
            f"Referenced mating SKUs: {s['referenced_mating_skus_count']}"
        ),
        "",
        "## Core THT Groups",
        "",
        "| Qty | Refs | Value | MPN | Tayda | Footprint | Notes |",
        "| :---: | --- | --- | --- | --- | --- | --- |",
    ]
    for g in payload["core_groups"]:
        refs = ", ".join(g["refs"])
        tayda = g["tayda"] or "MISSING"
        lines.append(
            f"| {g['qty']} | {refs} | {g['value']} | {g['mpn']} | {tayda} | "
            f"{g['footprint']} | {g['notes']} |"
        )

    if payload["dnp_groups"]:
        lines.extend(
            [
                "",
                "## DNP THT Groups",
                "",
                "| Qty | Refs | Value | MPN | Tayda | Notes |",
                "| :---: | --- | --- | --- | --- | --- |",
            ]
        )
        for g in payload["dnp_groups"]:
            refs = ", ".join(g["refs"])
            lines.append(
                f"| {g['qty']} | {refs} | {g['value']} | {g['mpn']} | "
                f"{g['tayda'] or 'MISSING'} | {g['notes']} |"
            )

    if payload["referenced_mating_skus"]:
        lines.extend(
            [
                "",
                "## Referenced Mating SKUs",
                "",
                "| Tayda SKU | Referenced By | Context |",
                "| --- | --- | --- |",
            ]
        )
        for m in payload["referenced_mating_skus"]:
            lines.append(f"| {m['sku']} | {', '.join(m['referenced_by'])} | {m['context']} |")

    if payload["excluded"]:
        lines.extend(["", "## Excluded THT Components", ""])
        for item in payload["excluded"]:
            lines.append(
                f"- `{item['ref']}` ({item['value']}, MPN `{item['mpn']}`): {item['reason']}"
            )

    return "\n".join(lines)


def main() -> int:
    """CLI entrypoint."""
    parser = argparse.ArgumentParser(
        description="Extract THT hardware and Tayda SKUs from a KiCad .net or .kicad_sch file."
    )
    parser.add_argument("path", type=Path, help="Path to KiCad .net or .kicad_sch file")
    parser.add_argument(
        "--exclude",
        action="append",
        default=[],
        metavar="PATTERN",
        help="Exclude THT parts matching substring against ref/mpn/value/tayda/footprint",
    )
    parser.add_argument(
        "--exclude-dnp",
        action="store_true",
        help="Move DNP THT components into the excluded list",
    )
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    if not args.path.exists():
        print(f"Error: file not found: {args.path}", file=sys.stderr)
        return 1

    try:
        payload = analyze(args.path, excludes=args.exclude, exclude_dnp=args.exclude_dnp)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(format_markdown(payload))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

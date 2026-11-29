"""KiCad .net netlist and unit-1 schematic UUID parsers (Python 3.9 compatible)."""

from __future__ import annotations

import pathlib


def parse_sexpr(text: str) -> list:
    """Parse a KiCad S-expression string into nested Python lists and strings."""
    tokens: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch.isspace():
            i += 1
        elif ch in ("(", ")"):
            tokens.append(ch)
            i += 1
        elif ch == '"':
            i += 1
            buf: list[str] = []
            while i < n:
                c = text[i]
                if c == "\\":
                    i += 1
                    if i < n:
                        esc = text[i]
                        buf.append({"n": "\n", "r": "\r", "t": "\t"}.get(esc, esc))
                        i += 1
                elif c == '"':
                    i += 1
                    break
                else:
                    buf.append(c)
                    i += 1
            tokens.append("".join(buf))
        else:
            j = i
            while j < n and not text[j].isspace() and text[j] not in ("(", ")"):
                j += 1
            tokens.append(text[i:j])
            i = j

    stack: list[list] = [[]]
    for tok in tokens:
        if tok == "(":
            new_list: list = []
            stack[-1].append(new_list)
            stack.append(new_list)
        elif tok == ")":
            stack.pop()
        else:
            stack[-1].append(tok)
    return stack[0][0]


def _find_child(node: list, tag: str) -> list | None:
    for item in node[1:]:
        if isinstance(item, list) and item and item[0] == tag:
            return item
    return None


def _find_children(node: list, tag: str) -> list[list]:
    return [item for item in node[1:] if isinstance(item, list) and item and item[0] == tag]


def parse_netlist(
    net_path: pathlib.Path, *, dnp_prefixes: tuple[str, ...] = ()
) -> tuple[dict[str, dict], list[dict]]:
    """Extract components (with fields & DNP/Manual-THT flags) and nets from a KiCad .net file."""
    tree = parse_sexpr(net_path.read_text(encoding="utf-8"))
    comps_node = _find_child(tree, "components")
    nets_node = _find_child(tree, "nets")
    if comps_node is None or nets_node is None:
        raise ValueError(f"Missing components or nets section in {net_path}")

    components: dict[str, dict] = {}
    for comp in _find_children(comps_node, "comp"):
        ref_node = _find_child(comp, "ref")
        val_node = _find_child(comp, "value")
        fp_node = _find_child(comp, "footprint")
        ts_node = _find_child(comp, "tstamp") or _find_child(comp, "tstamps")
        if not (ref_node and val_node and fp_node):
            raise ValueError(f"Malformed component entry in {net_path}: {comp}")
        ref = ref_node[1]
        value = val_node[1]
        footprint = fp_node[1]
        tstamp = ts_node[1] if ts_node else f"00000000-0000-0000-0000-{len(components):012d}"

        fields: dict[str, str] = {}
        fields_node = _find_child(comp, "fields")
        if fields_node:
            for fld in _find_children(fields_node, "field"):
                name_n = _find_child(fld, "name")
                if name_n and len(name_n) >= 2:
                    fname = name_n[1]
                    fval = fld[2] if len(fld) >= 3 and isinstance(fld[2], str) else ""
                    fields[fname] = fval

        dnp = False
        exclude_from_bom = False
        exclude_from_pos = False
        for prop in _find_children(comp, "property"):
            pname = _find_child(prop, "name")
            pval = _find_child(prop, "value")
            if pname and len(pname) >= 2:
                key = pname[1]
                key_l = key.lower()
                if pval and len(pval) >= 2:
                    val = pval[1]
                    fields[key] = val
                    val_l = val.strip().lower()
                    if key_l == "dnp" and val_l in ("", "1", "true", "yes", "dnp"):
                        dnp = True
                    elif key_l == "exclude_from_bom" and val_l in ("", "1", "true", "yes"):
                        exclude_from_bom = True
                    elif key_l == "exclude_from_pos_files" and val_l in ("", "1", "true", "yes"):
                        exclude_from_pos = True
                else:
                    if key_l == "dnp":
                        dnp = True
                    elif key_l == "exclude_from_bom":
                        exclude_from_bom = True
                    elif key_l == "exclude_from_pos_files":
                        exclude_from_pos = True

        if _find_child(comp, "dnp") is not None:
            dnp = True
        if _find_child(comp, "exclude_from_bom") is not None:
            exclude_from_bom = True
        if _find_child(comp, "exclude_from_pos_files") is not None:
            exclude_from_pos = True

        jlc_class = fields.get("JLCPCB_Class", "")
        if (
            "DNP" in jlc_class
            or "DNP" in fields.get("Notes", "")
            or (dnp_prefixes and ref.startswith(dnp_prefixes))
        ):
            dnp = True
        if "Manual THT" in jlc_class:
            exclude_from_pos = True

        components[ref] = {
            "ref": ref,
            "value": value,
            "footprint": footprint,
            "tstamp": tstamp,
            "fields": fields,
            "dnp": dnp,
            "exclude_from_bom": exclude_from_bom or dnp,
            "exclude_from_pos_files": exclude_from_pos or dnp,
        }

    nets: list[dict] = []
    for net_n in _find_children(nets_node, "net"):
        code_n = _find_child(net_n, "code")
        name_n = _find_child(net_n, "name")
        if not (code_n and name_n):
            continue
        nodes: list[tuple[str, str]] = []
        for nd in _find_children(net_n, "node"):
            r_n = _find_child(nd, "ref")
            p_n = _find_child(nd, "pin")
            if r_n and p_n:
                nodes.append((r_n[1], p_n[1]))
        nets.append({"code": int(code_n[1]), "name": name_n[1], "nodes": nodes})

    return components, nets


def _collect_unit1_uuids(sch_path: pathlib.Path, prefix: str, out: dict[str, str]) -> None:
    """Recursively collect unit-1 hierarchical path UUIDs from a KiCad schematic."""
    tree = parse_sexpr(sch_path.read_text(encoding="utf-8"))
    for sym in _find_children(tree, "symbol"):
        ref = None
        for prop in _find_children(sym, "property"):
            if len(prop) >= 3 and prop[1] == "Reference":
                ref = prop[2]
                break
        unit_n = _find_child(sym, "unit")
        uuid_n = _find_child(sym, "uuid")
        if ref and not ref.startswith("#") and unit_n and uuid_n and unit_n[1] == "1":
            out[ref] = f"{prefix}{uuid_n[1]}"

    for sheet in _find_children(tree, "sheet"):
        sheet_uuid_n = _find_child(sheet, "uuid")
        sheetfile = None
        for prop in _find_children(sheet, "property"):
            if len(prop) >= 3 and prop[1] == "Sheetfile":
                sheetfile = prop[2]
                break
        if sheet_uuid_n and sheetfile:
            sub_path = sch_path.parent / sheetfile
            if sub_path.exists():
                _collect_unit1_uuids(sub_path, f"{prefix}{sheet_uuid_n[1]}/", out)


def parse_schematic_unit1_uuids(sch_path: pathlib.Path) -> dict[str, str]:
    """Extract unit-1 symbol UUID paths from flat or hierarchical KiCad schematics."""
    uuids: dict[str, str] = {}
    _collect_unit1_uuids(sch_path, "", uuids)
    return uuids

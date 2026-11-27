#!/usr/bin/env python3
"""Inspect KiCad .net netlists / KiCad 10 .kicad_sym pinouts and verify .kicad_sch outputs."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

DEFAULT_SYMBOL_DIR = Path("/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols")
DEFAULT_KICAD_CLI = Path("/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli")


def _parse_sexp(text: str) -> list[Any]:
    """Parse a KiCad S-expression into nested Python lists and strings."""
    stack: list[list[Any]] = [[]]
    token: list[str] = []
    in_quote = False
    quote_buf: list[str] = []
    i = 0
    n = len(text)

    def flush() -> None:
        if token:
            stack[-1].append("".join(token))
            token.clear()

    while i < n:
        ch = text[i]
        if in_quote:
            if ch == "\\" and i + 1 < n:
                nxt = text[i + 1]
                if nxt in ('"', "\\"):
                    quote_buf.append(nxt)
                elif nxt == "n":
                    quote_buf.append("\n")
                else:
                    quote_buf.append(ch + nxt)
                i += 2
                continue
            if ch == '"':
                in_quote = False
                stack[-1].append("".join(quote_buf))
                quote_buf.clear()
                i += 1
                continue
            quote_buf.append(ch)
            i += 1
            continue

        if ch == '"':
            flush()
            in_quote = True
            quote_buf.clear()
        elif ch == "(":
            flush()
            new_list: list[Any] = []
            stack[-1].append(new_list)
            stack.append(new_list)
        elif ch == ")":
            flush()
            if len(stack) > 1:
                stack.pop()
        elif ch.isspace():
            flush()
        else:
            token.append(ch)
        i += 1

    flush()
    return stack[0]


def _find_child(node: list[Any], tag: str) -> list[Any] | None:
    """Return the first child list starting with `tag`."""
    for item in node[1:]:
        if isinstance(item, list) and item and item[0] == tag:
            return item
    return None


def _find_children(node: list[Any], tag: str) -> list[list[Any]]:
    """Return all child lists starting with `tag`."""
    return [item for item in node[1:] if isinstance(item, list) and item and item[0] == tag]


def _extract_symbol_node(lib_path: Path, sym_name: str) -> list[Any]:
    """Extract a top-level `(symbol "<sym_name>" ...)` S-expression from a `.kicad_sym` file."""
    text = lib_path.read_text(encoding="utf-8")
    target = f'(symbol "{sym_name}"'
    pos = 0
    idx = -1
    while True:
        found = text.find(target, pos)
        if found == -1:
            break
        if found > 0 and text[found - 1] in ("\t", "\n", " "):
            idx = found
            break
        pos = found + len(target)
    if idx == -1:
        raise KeyError(f"Symbol {sym_name!r} not found in {lib_path}")

    depth = 0
    in_quote = False
    i = idx
    n = len(text)
    while i < n:
        ch = text[i]
        if in_quote:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == '"':
                in_quote = False
        else:
            if ch == '"':
                in_quote = True
            elif ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    return _parse_sexp(text[idx : i + 1])[0]
        i += 1
    raise ValueError(f"Unterminated symbol {sym_name!r} in {lib_path}")


def _inspect_symbol(lib_name: str, sym_name: str, symbol_dir: Path) -> None:
    """Print resolved extends chain, pins, and graphic bounding box for a KiCad 10 symbol."""
    lib_path = symbol_dir / f"{lib_name}.kicad_sym"
    if not lib_path.exists():
        print(f"MISSING LIB: {lib_path}", file=sys.stderr)
        return

    chain: list[str] = []
    node = _extract_symbol_node(lib_path, sym_name)
    base_node = node
    while True:
        ext = _find_child(base_node, "extends")
        if not ext:
            break
        parent = str(ext[1])
        chain.append(parent)
        base_node = _extract_symbol_node(lib_path, parent)

    xs: list[float] = []
    ys: list[float] = []
    pins: list[tuple[int, str, str, str, float, float, float, float]] = []
    unit_re = re.compile(r"_(\d+)_(\d+)$")

    for sub in _find_children(base_node, "symbol"):
        m = unit_re.search(str(sub[1]))
        if not m:
            continue
        unit_idx, style_idx = int(m.group(1)), int(m.group(2))
        if style_idx not in (0, 1):
            continue
        for child in sub[2:]:
            if not isinstance(child, list) or not child:
                continue
            tag = child[0]
            if tag == "pin":
                ptype = str(child[1])
                at_n = _find_child(child, "at")
                name_n = _find_child(child, "name")
                num_n = _find_child(child, "number")
                len_n = _find_child(child, "length")
                if at_n and name_n and num_n:
                    px, py, pang = float(at_n[1]), float(at_n[2]), float(at_n[3])
                    plen = float(len_n[1]) if len_n else 0.0
                    pins.append(
                        (unit_idx, str(num_n[1]), str(name_n[1]), ptype, px, py, pang, plen)
                    )
                    xs.append(px)
                    ys.append(py)
            else:
                # Collect graphic coordinates for bbox estimation
                for item in child[1:]:
                    if isinstance(item, list) and item and item[0] == "pts":
                        for pt in _find_children(item, "xy"):
                            xs.append(float(pt[1]))
                            ys.append(float(pt[2]))
                    elif isinstance(item, list) and item and item[0] in ("start", "end", "center"):
                        xs.append(float(item[1]))
                        ys.append(float(item[2]))

    bbox = f"X=[{min(xs):.2f}, {max(xs):.2f}] Y=[{min(ys):.2f}, {max(ys):.2f}]" if xs else "empty"
    print(f"{lib_name}:{sym_name} extends={chain} bbox=({bbox})")
    for unit_idx, pnum, pname, ptype, px, py, pang, plen in sorted(
        pins, key=lambda p: (p[0], p[1])
    ):
        print(
            f"  u{unit_idx} pin {pnum:>3s} ({pname:6s}) {ptype:10s} "
            f"at=({px:6.2f}, {py:6.2f}) ang={pang:3.0f} len={plen:.3f}"
        )


def _parse_netlist(
    net_path: Path,
) -> tuple[dict[str, tuple[str, str, str]], dict[frozenset[tuple[str, str]], str]]:
    """Parse `.net` into `(comps_by_ref -> (val, lib_id, fp), pinsets -> net_name)`."""
    tree = _parse_sexp(net_path.read_text(encoding="utf-8"))[0]
    comps: dict[str, tuple[str, str, str]] = {}
    comps_node = _find_child(tree, "components")
    if comps_node:
        for comp in _find_children(comps_node, "comp"):
            ref_n = _find_child(comp, "ref")
            val_n = _find_child(comp, "value")
            fp_n = _find_child(comp, "footprint")
            ls_n = _find_child(comp, "libsource")
            if not ref_n or not val_n:
                continue
            ref = str(ref_n[1])
            if ref.startswith("#"):
                continue
            lib_id = ""
            if ls_n:
                lib_n = _find_child(ls_n, "lib")
                part_n = _find_child(ls_n, "part")
                if lib_n and part_n:
                    lib_id = f"{Path(str(lib_n[1])).stem}:{part_n[1]}"
            comps[ref] = (str(val_n[1]), lib_id, str(fp_n[1]) if fp_n else "")

    nets: dict[frozenset[tuple[str, str]], str] = {}
    nets_node = _find_child(tree, "nets")
    if nets_node:
        for net in _find_children(nets_node, "net"):
            name_n = _find_child(net, "name")
            name = str(name_n[1]) if name_n else ""
            if name.startswith("unconnected-("):
                continue
            pins = frozenset(
                (str(_find_child(nd, "ref")[1]), str(_find_child(nd, "pin")[1]))
                for nd in _find_children(net, "node")
                if not str(_find_child(nd, "ref")[1]).startswith("#")
            )
            if len(pins) >= 2:
                nets[pins] = name
    return comps, nets


def _print_netlist_summary(net_path: Path) -> set[str]:
    """Print components and nets from `.net` and return the unique `Lib:Sym` set."""
    comps, nets = _parse_netlist(net_path)
    lib_ids: set[str] = set()
    print(f"=== COMPONENTS ({len(comps)}) ===")
    for ref in sorted(comps):
        val, lib_id, fp = comps[ref]
        if lib_id:
            lib_ids.add(lib_id)
        print(f"  {ref:8s} | {val:18s} | {lib_id:34s} | {fp}")

    print(f"\n=== NETS ({len(nets)}) ===")
    for pinset, name in sorted(nets.items(), key=lambda kv: kv[1]):
        pins_str = ", ".join(f"{r}.{p}" for r, p in sorted(pinset))
        print(f"  {name:18s} ({len(pinset):2d}): {pins_str}")
    return lib_ids


def _verify_schematic(sch_path: Path, net_path: Path, kicad_cli: Path) -> int:
    """Run KiCad 10 ERC and compare schematic netlist against `.net`. Returns exit code."""
    env = os.environ.copy()
    env.setdefault("XDG_DATA_HOME", "/tmp/xdg_data")

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        erc_json = tmp / "erc.json"
        sch_net = tmp / "exported.net"

        erc_res = subprocess.run(
            [
                str(kicad_cli),
                "sch",
                "erc",
                "--severity-all",
                "--format",
                "json",
                "-o",
                str(erc_json),
                str(sch_path),
            ],
            capture_output=True,
            text=True,
            env=env,
        )
        if erc_res.returncode != 0:
            print(f"ERROR: kicad-cli sch erc failed: {erc_res.stderr}", file=sys.stderr)
            return 1

        erc_data = json.loads(erc_json.read_text(encoding="utf-8"))
        violations = [v for s in erc_data.get("sheets", []) for v in s.get("violations", [])]
        errors = [v for v in violations if v.get("severity") == "error"]
        warnings = [v for v in violations if v.get("severity") != "error"]
        lib_warns = [
            w for w in warnings if w.get("type") in ("lib_symbol_issues", "footprint_link_issues")
        ]
        other_warns = [
            w
            for w in warnings
            if w.get("type") not in ("lib_symbol_issues", "footprint_link_issues")
        ]

        if other_warns:
            print(f"ERC electrical/schematic warnings ({len(other_warns)}):")
            for w in other_warns:
                print(f"  [WARN] {w.get('type')}: {w.get('description')}")
        if errors:
            print(f"ERC errors ({len(errors)}):", file=sys.stderr)
            for e in errors:
                print(f"  [ERROR] {e.get('type')}: {e.get('description')}", file=sys.stderr)
            return 1

        net_res = subprocess.run(
            [
                str(kicad_cli),
                "sch",
                "export",
                "netlist",
                "--format",
                "kicadsexpr",
                "-o",
                str(sch_net),
                str(sch_path),
            ],
            capture_output=True,
            text=True,
            env=env,
        )
        if net_res.returncode != 0:
            print(f"ERROR: kicad-cli sch export netlist failed: {net_res.stderr}", file=sys.stderr)
            return 1

        exp_comps, exp_nets = _parse_netlist(net_path)
        got_comps, got_nets = _parse_netlist(sch_net)

        exp_simple = {r: (v, fp) for r, (v, _, fp) in exp_comps.items()}
        got_simple = {r: (v, fp) for r, (v, _, fp) in got_comps.items()}
        if exp_simple != got_simple:
            missing = sorted(set(exp_simple) - set(got_simple))
            extra = sorted(set(got_simple) - set(exp_simple))
            diff = {
                r: (exp_simple[r], got_simple[r])
                for r in sorted(set(exp_simple) & set(got_simple))
                if exp_simple[r] != got_simple[r]
            }
            print(
                f"ERROR: Component mismatch vs {net_path.name}: "
                f"missing={missing}, extra={extra}, diff={diff}",
                file=sys.stderr,
            )
            return 1

        exp_set = set(exp_nets.keys())
        got_set = set(got_nets.keys())
        if exp_set != got_set:
            print(f"ERROR: Netlist connectivity mismatch vs {net_path.name}:", file=sys.stderr)
            for k in sorted(exp_set - got_set, key=lambda x: exp_nets[x]):
                print(f"  Missing net {exp_nets[k]}: {sorted(k)}", file=sys.stderr)
            for k in sorted(got_set - exp_set, key=lambda x: got_nets[x]):
                print(f"  Unexpected net {got_nets[k]}: {sorted(k)}", file=sys.stderr)
            return 1

        print(
            f"PASS: {sch_path.name} -> 0 ERC errors ({len(other_warns)} warnings, "
            f"{len(lib_warns)} unconfigured-lib notices), "
            f"{len(got_simple)} components & {len(got_nets)} nets match {net_path.name} 100%."
        )
        return 1 if other_warns else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--net", type=Path, help="Path to authoritative KiCad .net netlist")
    parser.add_argument(
        "--symbols-from-net",
        action="store_true",
        help="Inspect KiCad 10 symbol pinouts for every symbol referenced in --net",
    )
    parser.add_argument(
        "--symbols",
        nargs="+",
        default=[],
        help="Explicit Lib:Symbol names to inspect (e.g. Device:R Transistor_BJT:BC848)",
    )
    parser.add_argument(
        "--symbol-dir",
        type=Path,
        default=DEFAULT_SYMBOL_DIR,
        help="Directory containing KiCad 10 .kicad_sym libraries",
    )
    parser.add_argument(
        "--verify",
        type=Path,
        help="Verify a .kicad_sch file via kicad-cli ERC and netlist diff against --net",
    )
    parser.add_argument(
        "--kicad-cli",
        type=Path,
        default=DEFAULT_KICAD_CLI if DEFAULT_KICAD_CLI.exists() else Path("kicad-cli"),
        help="Path to kicad-cli executable",
    )
    args = parser.parse_args()

    if args.verify:
        if not args.net:
            parser.error("--verify requires --net")
        return _verify_schematic(args.verify.resolve(), args.net.resolve(), args.kicad_cli)

    lib_ids = list(args.symbols)
    if args.net:
        net_lib_ids = _print_netlist_summary(args.net.resolve())
        if args.symbols_from_net:
            lib_ids.extend(sorted(net_lib_ids))

    if lib_ids:
        print("\n=== KICAD 10 SYMBOL PINOUTS ===")
        seen: set[str] = set()
        for item in lib_ids:
            if item in seen or ":" not in item:
                continue
            seen.add(item)
            lib_name, sym_name = item.split(":", 1)
            _inspect_symbol(lib_name, sym_name, args.symbol_dir)

    if not args.net and not lib_ids:
        parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Hierarchical KiCad 10 schematic builder extensions for multi-sheet designs."""

from __future__ import annotations

import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
_SCH_SCRIPTS_DIR = REPO_ROOT / ".agents" / "skills" / "kicad-schematic-layout" / "scripts"
if str(_SCH_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCH_SCRIPTS_DIR))

from sch_builder import (  # noqa: E402
    PartMetadata,
    PlacedSymbol,
    Quoted,
    SchematicBuilder,
    _det_uuid,
    _format_sexp,
    _make_effects,
    _pt_key,
    _snap_grid,
)


def _rewrite_instance_paths(node: Any, old_path: str, new_path: str) -> Any:
    """Recursively rewrite symbol instance `(path ...)` entries for hierarchical sub-sheets."""
    if isinstance(node, list):
        if (
            len(node) >= 2
            and node[0] == "path"
            and isinstance(node[1], str)
            and str(node[1]) == old_path
        ):
            return ["path", Quoted(new_path), *node[2:]]
        return [_rewrite_instance_paths(item, old_path, new_path) for item in node]
    return node


class HierarchicalSchematicBuilder(SchematicBuilder):
    """KiCad 10 SchematicBuilder supporting multi-sheet hierarchy and scoped sub-sheets."""

    def __init__(
        self,
        project_name: str,
        parts_meta: dict[str, PartMetadata],
        *,
        paper: str = "A3",
        title: str = "",
        date: str = "",
        rev: str = "",
        company: str = "",
        comments: dict[int, str] | None = None,
        symbol_dir: Path | None = None,
        sheet_uuid: str | None = None,
        instance_path: str | None = None,
        emit_sheet_instances: bool = True,
    ) -> None:
        super().__init__(
            project_name,
            parts_meta,
            paper=paper,
            title=title,
            date=date,
            rev=rev,
            company=company,
            comments=comments,
            symbol_dir=symbol_dir,
        )
        if sheet_uuid is not None:
            self.root_uuid = sheet_uuid
        self.instance_path = instance_path
        self.emit_sheet_instances = emit_sheet_instances
        self._sheets: list[list[Any]] = []

    def has_part(self, ref: str) -> bool:
        """Return True if `ref` exists in this schematic's parts metadata."""
        return ref in self.parts_meta

    def hierarchical_label(
        self,
        name: str,
        x: float,
        y: float,
        *,
        shape: str = "passive",
        angle: int = 0,
        justify: str = "left",
        size: float = 1.27,
    ) -> tuple[float, float]:
        """Place a KiCad 10 `(hierarchical_label ...)` at `(x, y)`."""
        sx = _snap_grid(x)
        sy = _snap_grid(y)
        self._pin_points.add(_pt_key((sx, sy)))
        effects = _make_effects(size=size, justify=justify)
        self._texts.append(
            [
                "hierarchical_label",
                Quoted(name),
                ["shape", shape],
                ["at", f"{sx:g}", f"{sy:g}", str(angle)],
                ["fields_autoplaced", "yes"],
                effects,
                ["uuid", _det_uuid(f"hlbl:{name}:{sx}:{sy}:{len(self._texts)}")],
            ]
        )
        return (sx, sy)

    def sheet(
        self,
        sheet_name: str,
        sheet_file: str,
        x: float,
        y: float,
        w: float,
        h: float,
        *,
        sheet_uuid: str,
        page: str,
        pins: Sequence[tuple[str, str, str, float]],
    ) -> dict[str, tuple[float, float]]:
        """Add a hierarchical `(sheet ...)` block and return `{pin_name: (px, py)}`."""
        sx = _snap_grid(x)
        sy = _snap_grid(y)
        rw = round(w, 4)
        rh = round(h, 4)

        pin_coords: dict[str, tuple[float, float]] = {}
        pin_nodes: list[list[Any]] = []
        for pname, pshape, side, offset in pins:
            if side == "left":
                px, py = sx, _snap_grid(sy + offset)
                p_ang, p_just = 180, "left"
            elif side == "right":
                px, py = round(sx + rw, 4), _snap_grid(sy + offset)
                p_ang, p_just = 0, "right"
            elif side == "top":
                px, py = _snap_grid(sx + offset), sy
                p_ang, p_just = 90, "right"
            elif side == "bottom":
                px, py = _snap_grid(sx + offset), round(sy + rh, 4)
                p_ang, p_just = 270, "left"
            else:
                raise ValueError(f"Unsupported sheet pin side {side!r}")

            pin_coords[pname] = (px, py)
            self._pin_points.add(_pt_key((px, py)))
            pin_nodes.append(
                [
                    "pin",
                    Quoted(pname),
                    pshape,
                    ["at", f"{px:g}", f"{py:g}", str(p_ang)],
                    _make_effects(size=1.27, justify=p_just),
                    ["uuid", _det_uuid(f"spin:{sheet_uuid}:{pname}")],
                ]
            )

        sheet_node: list[Any] = [
            "sheet",
            ["at", f"{sx:g}", f"{sy:g}"],
            ["size", f"{rw:g}", f"{rh:g}"],
            ["exclude_from_sim", "no"],
            ["in_bom", "yes"],
            ["on_board", "yes"],
            ["dnp", "no"],
            ["fields_autoplaced", "yes"],
            ["stroke", ["width", "0.1524"], ["type", "solid"]],
            ["fill", ["color", "255", "255", "255", "0"]],
            ["uuid", sheet_uuid],
            [
                "property",
                Quoted("Sheetname"),
                Quoted(sheet_name),
                ["at", f"{sx:g}", f"{round(sy - 1.27, 4):g}", "0"],
                _make_effects(size=1.524, bold=True, justify="left bottom"),
            ],
            [
                "property",
                Quoted("Sheetfile"),
                Quoted(sheet_file),
                ["at", f"{sx:g}", f"{round(sy + rh + 1.27, 4):g}", "0"],
                _make_effects(size=1.27, justify="left top"),
            ],
            *pin_nodes,
            [
                "instances",
                [
                    "project",
                    Quoted(self.project_name),
                    [
                        "path",
                        Quoted(f"/{self.root_uuid}"),
                        ["page", Quoted(page)],
                    ],
                ],
            ],
        ]
        self._sheets.append(sheet_node)
        return pin_coords

    def to_sexp_str(self) -> str:
        """Render the KiCad 10 `.kicad_sch` including hierarchical sheets and instance paths."""
        tb_entries: list[Any] = []
        if self.title:
            tb_entries.append(["title", Quoted(self.title)])
        if self.date:
            tb_entries.append(["date", Quoted(self.date)])
        if self.rev:
            tb_entries.append(["rev", Quoted(self.rev)])
        if self.company:
            tb_entries.append(["company", Quoted(self.company)])
        for cnum in sorted(self.comments):
            tb_entries.append(["comment", str(cnum), Quoted(self.comments[cnum])])

        lib_sym_list: list[Any] = ["lib_symbols"]
        for lib_id in sorted(self._lib_symbols):
            lib_sym_list.append(self._lib_symbols[lib_id][0])

        root: list[Any] = [
            "kicad_sch",
            ["version", "20251024"],
            ["generator", Quoted("eeschema")],
            ["generator_version", Quoted("10.0")],
            ["uuid", self.root_uuid],
            ["paper", Quoted(self.paper)],
        ]
        if tb_entries:
            root.append(["title_block", *tb_entries])
        root.append(lib_sym_list)

        for jx, jy in self._compute_junctions():
            root.append(
                [
                    "junction",
                    ["at", f"{jx:g}", f"{jy:g}"],
                    ["diameter", "0"],
                    ["color", "0", "0", "0", "0"],
                    ["uuid", _det_uuid(f"junc:{jx}:{jy}")],
                ]
            )

        for nx, ny in self._no_connects:
            root.append(
                [
                    "no_connect",
                    ["at", f"{nx:g}", f"{ny:g}"],
                    ["uuid", _det_uuid(f"nc:{nx}:{ny}")],
                ]
            )

        seen_wires: set[tuple[tuple[int, int], tuple[int, int]]] = set()
        for p1, p2 in self._wires:
            k1, k2 = _pt_key(p1), _pt_key(p2)
            canon = (min(k1, k2), max(k1, k2))
            if canon in seen_wires:
                continue
            seen_wires.add(canon)
            root.append(
                [
                    "wire",
                    [
                        "pts",
                        ["xy", f"{p1[0]:g}", f"{p1[1]:g}"],
                        ["xy", f"{p2[0]:g}", f"{p2[1]:g}"],
                    ],
                    ["stroke", ["width", "0"], ["type", "default"]],
                    ["uuid", _det_uuid(f"wire:{p1[0]}:{p1[1]}:{p2[0]}:{p2[1]}")],
                ]
            )

        root.extend(self._shapes)
        root.extend(self._texts)

        old_path = f"/{self.root_uuid}"
        if self.instance_path and self.instance_path != old_path:
            for sym in self._symbol_nodes:
                root.append(_rewrite_instance_paths(sym, old_path, self.instance_path))
        else:
            root.extend(self._symbol_nodes)

        root.extend(self._sheets)
        if self.emit_sheet_instances:
            root.append(["sheet_instances", ["path", Quoted("/"), ["page", Quoted("1")]]])
        root.append(["embedded_fonts", "no"])
        return _format_sexp(root) + "\n"


class ScopedSheetProxy:
    """Proxy wrapping a HierarchicalSchematicBuilder with ref prefix, TP map, and rail mapping."""

    def __init__(
        self,
        builder: HierarchicalSchematicBuilder,
        *,
        ref_prefix: str,
        tp_map: dict[str, str | None],
        rail_map: dict[str, str],
    ) -> None:
        self.builder = builder
        self.ref_prefix = ref_prefix
        self.tp_map = tp_map
        self.rail_map = rail_map

    def _resolve_ref(self, ref: str) -> str | None:
        if ref in self.tp_map:
            return self.tp_map[ref]
        return f"{self.ref_prefix}{ref}"

    def has_part(self, ref: str) -> bool:
        """Return True if the scoped/mapped component exists in the combined netlist."""
        resolved = self._resolve_ref(ref)
        return resolved is not None and self.builder.has_part(resolved)

    def place(self, ref: str, *args: Any, **kwargs: Any) -> PlacedSymbol:
        """Place a prefixed component (or mapped test point) onto the sub-sheet."""
        resolved = self._resolve_ref(ref)
        if resolved is None:
            raise KeyError(f"Component {ref!r} disabled on combined sub-sheet")
        return self.builder.place(resolved, *args, **kwargs)

    def pin(self, ref: str, pin_id: int | str, unit: int | None = None) -> tuple[float, float]:
        """Return the placed world coordinates of a prefixed component's pin."""
        resolved = self._resolve_ref(ref)
        if resolved is None:
            raise KeyError(f"Component {ref!r} disabled on combined sub-sheet")
        return self.builder.pin(resolved, pin_id, unit=unit)

    def power(
        self,
        rail: str,
        x: float,
        y: float,
        *,
        angle: int = 0,
        val_offset: tuple[float, float] | None = None,
        val_justify: str = "center",
        pwr_flag: bool = False,
        pwr_flag_offset: tuple[float, float] = (0.0, 0.0),
    ) -> tuple[float, float]:
        """Map section rails to local labels while keeping GND global without duplicate flag."""
        if rail in self.rail_map:
            justify = "top" if angle == 180 else "bottom"
            return self.builder.label(self.rail_map[rail], x, y, justify=justify, size=1.016)
        return self.builder.power(
            rail,
            x,
            y,
            angle=angle,
            val_offset=val_offset,
            val_justify=val_justify,
            pwr_flag=False,
            pwr_flag_offset=pwr_flag_offset,
        )

    def wire(self, *points: tuple[float, float]) -> None:
        self.builder.wire(*points)

    def wire_hv(self, p1: tuple[float, float], p2: tuple[float, float]) -> None:
        self.builder.wire_hv(p1, p2)

    def wire_vh(self, p1: tuple[float, float], p2: tuple[float, float]) -> None:
        self.builder.wire_vh(p1, p2)

    def no_connect(self, pt: tuple[float, float]) -> None:
        self.builder.no_connect(pt)

    def text(self, *args: Any, **kwargs: Any) -> None:
        self.builder.text(*args, **kwargs)

    def rectangle(self, *args: Any, **kwargs: Any) -> None:
        self.builder.rectangle(*args, **kwargs)

    def section_box(self, *args: Any, **kwargs: Any) -> None:
        self.builder.section_box(*args, **kwargs)

    def label(self, *args: Any, **kwargs: Any) -> tuple[float, float]:
        return self.builder.label(*args, **kwargs)

    def hierarchical_label(self, *args: Any, **kwargs: Any) -> tuple[float, float]:
        return self.builder.hierarchical_label(*args, **kwargs)

    def pwr_flag(self, *args: Any, **kwargs: Any) -> tuple[float, float]:
        return self.builder.pwr_flag(*args, **kwargs)

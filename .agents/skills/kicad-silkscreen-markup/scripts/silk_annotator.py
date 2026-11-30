#!/usr/bin/env python3
"""Silkscreen collision engine, exact KiCad text measurer, fab notes helper, and inspector CLI."""

from __future__ import annotations

import argparse
import math
import os
import pathlib
import re
import sys
from collections.abc import Sequence

KICAD_PYTHON = pathlib.Path(
    "/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3"
)

try:
    import pcbnew
except ModuleNotFoundError:
    if KICAD_PYTHON.exists():
        os.execv(str(KICAD_PYTHON), [str(KICAD_PYTHON), *sys.argv])
    raise

SILK_HEIGHT = 0.80
SILK_THICKNESS = 0.15
SILK_EDGE_CLEARANCE = 0.45
MAX_SMD_TETHER_MM = 3.5
MAX_THT_TETHER_MM = 6.0
MAX_PAIR_SPLIT_MM = 1.2
DENSE_THRESHOLD_PER_CM2 = 1.0


def is_fiducial_ref(ref: str) -> bool:
    """Return True if the reference designator belongs to a fiducial marker."""
    return ref.strip().upper().startswith("FID")


def is_mounting_hole(fp: pcbnew.FOOTPRINT) -> bool:
    """Return True for NPTH/no-pad mechanical mounting holes (H*/MH*)."""
    ref = fp.GetReference().strip().upper()
    if not re.match(r"^M?H\d+$", ref):
        return False
    return all(pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH for pad in fp.Pads())


def _strip_module_prefix(ref: str) -> str:
    """Strip an optional single-letter module prefix (e.g. 'S_R1' -> 'R1', 'H_VD8' -> 'VD8')."""
    clean = ref.strip().upper()
    m = re.match(
        r"^[A-Z]_((?:VD|VT|RV|TP|XS|SW|U|R|C|D|J|Q|L)(?:\d+[A-Z0-9_]*|_[A-Z0-9_]+))$",
        clean,
    )
    return m.group(1) if m else clean


def is_passive_ref(ref: str) -> bool:
    """Return True for fixed resistors/capacitors (R*/C*), excluding potentiometers (RV*)."""
    clean = ref.strip().upper()
    return not clean.startswith("RV") and bool(
        re.match(r"^[RC](?:\d+[A-Za-z0-9_]*|_[A-Za-z0-9_]+)$", clean)
    )


def is_passive_footprint(fp: pcbnew.FOOTPRINT) -> bool:
    """Return True for fixed passive footprints (R*/C*), excluding potentiometers/trimmers."""
    if not is_passive_ref(fp.GetReference()):
        return False
    fpid = fp.GetFPIDAsString().lower()
    return "potentiometer" not in fpid and "trimmer" not in fpid


def is_diode_footprint(fp: pcbnew.FOOTPRINT) -> bool:
    """Return True for diode footprints (2-pin D*/VD* and SOT-23 dual diodes), excluding LEDs."""
    fpid = fp.GetFPIDAsString().lower()
    if "led" in fpid:
        return False
    if any(
        tok in fpid
        for tok in (
            "diode",
            "d_sod",
            "d_sma",
            "d_smb",
            "d_smc",
            "d_do-",
            "d_mini",
            "d_melf",
        )
    ):
        return True
    base = _strip_module_prefix(fp.GetReference())
    return bool(re.match(r"^(?:VD|D)(?:\d+[A-Z0-9_]*|_[A-Z0-9_]+)$", base))


def is_panel_pot_footprint(fp: pcbnew.FOOTPRINT) -> bool:
    """Return True for front-mounted panel potentiometer footprints (excluding SMD trimmers)."""
    if fp.IsFlipped():
        return False
    fpid = fp.GetFPIDAsString().lower()
    return "potentiometer" in fpid and "trimmer" not in fpid and "tc33" not in fpid


def is_panel_jack_footprint(fp: pcbnew.FOOTPRINT) -> bool:
    """Return True for front-mounted panel jack footprints."""
    if fp.IsFlipped():
        return False
    fpid = fp.GetFPIDAsString().lower()
    return any(tok in fpid for tok in ("jack", "pj398", "pj366", "thonkiconn"))


def is_body_aligned_footprint(fp: pcbnew.FOOTPRINT) -> bool:
    """Return True for fixed passives (R*/C*) and diodes (D*/VD*) to align labels with body."""
    if is_diode_footprint(fp):
        return True
    if is_passive_footprint(fp):
        return True
    fpid = fp.GetFPIDAsString().lower()
    if "potentiometer" in fpid or "trimmer" in fpid:
        return False
    return is_passive_ref(_strip_module_prefix(fp.GetReference()))


def footprint_body_axis_deg(fp: pcbnew.FOOTPRINT) -> float | None:
    """Return 0.0 (horizontal) or 90.0 (vertical) matching footprint pad/body axis, or None."""
    pads = list(fp.Pads())
    if len(pads) == 2:
        p0, p1 = pads[0].GetPosition(), pads[1].GetPosition()
        dx = abs(pcbnew.ToMM(p1.x - p0.x))
        dy = abs(pcbnew.ToMM(p1.y - p0.y))
        if dx > dy + 0.05:
            return 0.0
        if dy > dx + 0.05:
            return 90.0

    fab_layer = pcbnew.B_Fab if fp.IsFlipped() else pcbnew.F_Fab
    xs: list[float] = []
    ys: list[float] = []
    for gi in fp.GraphicalItems():
        if hasattr(gi, "GetText") or gi.GetLayer() != fab_layer:
            continue
        bb = gi.GetBoundingBox()
        xs.extend((pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetRight())))
        ys.extend((pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetBottom())))
    if xs and ys:
        fw, fh = max(xs) - min(xs), max(ys) - min(ys)
        if fw > fh + 0.05:
            return 0.0
        if fh > fw + 0.05:
            return 90.0
    return None


def footprint_silk_bbox(
    fp: pcbnew.FOOTPRINT, side: int
) -> tuple[float, float, float, float] | None:
    """Return tight (x0, y0, x1, y1) mm bbox of non-text SilkS graphics on `side`, or None."""
    silk_layer = pcbnew.B_SilkS if side == 1 else pcbnew.F_SilkS
    xs: list[float] = []
    ys: list[float] = []
    for gi in fp.GraphicalItems():
        if hasattr(gi, "GetText") or gi.GetLayer() != silk_layer:
            continue
        bb = gi.GetBoundingBox()
        xs.extend((pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetRight())))
        ys.extend((pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetBottom())))
    if xs and ys:
        return (min(xs), min(ys), max(xs), max(ys))
    return None


def compact_passive_value(val_text: str) -> str:
    """Extract the concise primary value token for passives (e.g., '100k 0.1%' -> '100k')."""
    tokens = val_text.strip().split()
    return tokens[0] if tokens else ""


def is_smd_footprint(fp: pcbnew.FOOTPRINT) -> bool:
    """Return True if the footprint contains SMD pads."""
    return any(pad.GetAttribute() == pcbnew.PAD_ATTRIB_SMD for pad in fp.Pads())


def footprint_bbox(fp: pcbnew.FOOTPRINT) -> tuple[float, float, float, float]:
    """Return tight (x0, y0, x1, y1) mm bbox across pads and non-text Fab/SilkS graphics."""
    xs: list[float] = []
    ys: list[float] = []
    for pad in fp.Pads():
        _, _, x0, y0, x1, y1, _ = extract_pad_geometry(pad)
        xs.extend((x0, x1))
        ys.extend((y0, y1))
    body_layers = (pcbnew.F_Fab, pcbnew.B_Fab, pcbnew.F_SilkS, pcbnew.B_SilkS)
    for gi in fp.GraphicalItems():
        if hasattr(gi, "GetText") or gi.GetLayer() not in body_layers:
            continue
        bb = gi.GetBoundingBox()
        xs.extend((pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetRight())))
        ys.extend((pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetBottom())))
    if xs and ys:
        return (min(xs), min(ys), max(xs), max(ys))
    pos = fp.GetPosition()
    cx, cy = pcbnew.ToMM(pos.x), pcbnew.ToMM(pos.y)
    return (cx - 0.5, cy - 0.5, cx + 0.5, cy + 0.5)


def box_edge_distance(
    a: tuple[float, float, float, float],
    b: tuple[float, float, float, float],
) -> float:
    """Return Euclidean distance in mm between two axis-aligned boxes (0 if overlapping)."""
    dx = max(a[0] - b[2], 0.0, b[0] - a[2])
    dy = max(a[1] - b[3], 0.0, b[1] - a[3])
    return math.hypot(dx, dy)


def extract_pad_geometry(
    pad: pcbnew.PAD,
) -> tuple[float, float, float, float, float, float, set[int]]:
    """Return (cx, cy, x0, y0, x1, y1, copper_layers) in mm for a pad."""
    pos = pad.GetPosition()
    cx, cy = pcbnew.ToMM(pos.x), pcbnew.ToMM(pos.y)
    sz = pad.GetSize()
    w, h = pcbnew.ToMM(sz.x), pcbnew.ToMM(sz.y)
    rad = math.radians(pad.GetOrientation().AsDegrees())
    c, s = abs(math.cos(rad)), abs(math.sin(rad))
    bw, bh = w * c + h * s, w * s + h * c
    layers: set[int] = set()
    lset = pad.GetLayerSet()
    if lset.Contains(pcbnew.F_Cu):
        layers.add(0)
    if lset.Contains(pcbnew.B_Cu):
        layers.add(1)
    return cx, cy, cx - bw * 0.5, cy - bh * 0.5, cx + bw * 0.5, cy + bh * 0.5, layers


def board_edge_bounds(board: pcbnew.BOARD) -> tuple[float, float, float, float]:
    """Return board outline (x0, y0, x1, y1) in mm inset by Edge.Cuts half stroke width."""
    xs: list[int] = []
    ys: list[int] = []
    items: list[pcbnew.BOARD_ITEM] = list(board.GetDrawings())
    for fp in board.GetFootprints():
        items.extend(fp.GraphicalItems())
    for item in items:
        if item.GetLayer() != pcbnew.Edge_Cuts or hasattr(item, "GetText"):
            continue
        bb = item.GetBoundingBox()
        hw = item.GetWidth() // 2 if hasattr(item, "GetWidth") else 0
        left = bb.GetLeft() + hw
        right = bb.GetRight() - hw
        top = bb.GetTop() + hw
        bottom = bb.GetBottom() - hw
        if left <= right and top <= bottom:
            xs.extend((left, right))
            ys.extend((top, bottom))
        else:
            xs.extend((bb.GetLeft(), bb.GetRight()))
            ys.extend((bb.GetTop(), bb.GetBottom()))
    if xs and ys:
        return (
            pcbnew.ToMM(min(xs)),
            pcbnew.ToMM(min(ys)),
            pcbnew.ToMM(max(xs)),
            pcbnew.ToMM(max(ys)),
        )
    ebb = board.GetBoardEdgesBoundingBox()
    return (
        pcbnew.ToMM(ebb.GetLeft()),
        pcbnew.ToMM(ebb.GetTop()),
        pcbnew.ToMM(ebb.GetRight()),
        pcbnew.ToMM(ebb.GetBottom()),
    )


def _pad_mask_margin_mm(pad: pcbnew.PAD, mask_layer: int, default_margin: float = 0.05) -> float:
    """Return effective solder-mask expansion in mm for `pad` on `mask_layer`."""
    if hasattr(pad, "GetSolderMaskExpansion"):
        try:
            exp = pad.GetSolderMaskExpansion(mask_layer)
            if exp is not None:
                return max(0.0, pcbnew.ToMM(exp))
        except TypeError:
            pass
    local = pad.GetLocalSolderMaskMargin()
    if local is not None:
        return max(0.0, pcbnew.ToMM(local))
    return default_margin


def get_fp_silkscreen_field(fp: pcbnew.FOOTPRINT) -> tuple[str, str]:
    """Derive (full_label, secondary_value_or_func) from footprint `Silkscreen` field or Value."""
    ref = fp.GetReference().strip()
    passive = is_passive_footprint(fp)
    spec = ""
    for fld in fp.GetFields():
        if fld.GetName() == "Silkscreen":
            spec = fld.GetText().strip()
            break
    if spec:
        tokens = spec.split(None, 1)
        if tokens[0].upper() == ref.upper():
            rest = tokens[1] if len(tokens) > 1 else ""
            if passive:
                val = rest or fp.GetValue().strip()
                return (val, val)
            return (spec, rest)
        if passive:
            return (spec, spec)
        return (f"{ref} {spec}".strip(), spec)
    val = fp.GetValue().strip()
    if passive:
        return (val, val)
    return (f"{ref} {val}".strip(), val)


class SilkGrid:
    """Tracks pad/mask keepouts, footprint outlines, SMD/THT .Fab bodies, board margins, and placed silk."""

    def __init__(
        self,
        board: pcbnew.BOARD,
        footprints: dict[str, pcbnew.FOOTPRINT] | None = None,
        board_bounds: tuple[float, float, float, float] | None = None,
        edge_clearance: float = SILK_EDGE_CLEARANCE,
        block_smd_fab: bool = True,
        block_tht_fab: bool = True,
    ) -> None:
        self.board = board
        self.edge_clearance = edge_clearance
        self._text_cache: dict[tuple[str, float, float], tuple[float, float]] = {}
        self.placed: list[list[tuple[float, float, float, float]]] = [[], []]
        self.keepout: list[list[tuple[float, float, float, float]]] = [[], []]

        if board_bounds is None:
            self.board_x0, self.board_y0, self.board_x1, self.board_y1 = board_edge_bounds(board)
        else:
            self.board_x0, self.board_y0, self.board_x1, self.board_y1 = board_bounds

        fp_list = (
            list(footprints.values()) if footprints is not None else list(board.GetFootprints())
        )
        self.footprints = fp_list
        keepout_fps = list(fp_list)
        if footprints is not None:
            known_fids = {
                (
                    fp.GetReference().strip().upper(),
                    round(pcbnew.ToMM(fp.GetPosition().x), 3),
                    round(pcbnew.ToMM(fp.GetPosition().y), 3),
                )
                for fp in fp_list
                if is_fiducial_ref(fp.GetReference())
            }
            for bfp in board.GetFootprints():
                bref = bfp.GetReference().strip().upper()
                if is_fiducial_ref(bref):
                    bkey = (
                        bref,
                        round(pcbnew.ToMM(bfp.GetPosition().x), 3),
                        round(pcbnew.ToMM(bfp.GetPosition().y), 3),
                    )
                    if bkey not in known_fids:
                        keepout_fps.append(bfp)
                        known_fids.add(bkey)
        ds = board.GetDesignSettings()
        board_mask = (
            pcbnew.ToMM(ds.m_SolderMaskExpansion)
            if hasattr(ds, "m_SolderMaskExpansion") and ds.m_SolderMaskExpansion > 0
            else 0.05
        )
        pad_pad = 0.25
        silk_pad = 0.20
        for fp in keepout_fps:
            for pad in fp.Pads():
                _, _, x0, y0, x1, y1, layers = extract_pad_geometry(pad)
                lset = pad.GetLayerSet()
                if 0 in layers or lset.Contains(pcbnew.F_Mask):
                    exp0 = _pad_mask_margin_mm(pad, pcbnew.F_Mask, board_mask) + pad_pad
                    self.keepout[0].append((x0 - exp0, y0 - exp0, x1 + exp0, y1 + exp0))
                if 1 in layers or lset.Contains(pcbnew.B_Mask):
                    exp1 = _pad_mask_margin_mm(pad, pcbnew.B_Mask, board_mask) + pad_pad
                    self.keepout[1].append((x0 - exp1, y0 - exp1, x1 + exp1, y1 + exp1))
            for gi in fp.GraphicalItems():
                if hasattr(gi, "GetText"):
                    continue
                layer_id = gi.GetLayer()
                if layer_id not in (pcbnew.F_SilkS, pcbnew.B_SilkS):
                    continue
                side = 0 if layer_id == pcbnew.F_SilkS else 1
                bb = gi.GetBoundingBox()
                self.keepout[side].append(
                    (
                        pcbnew.ToMM(bb.GetLeft()) - silk_pad,
                        pcbnew.ToMM(bb.GetTop()) - silk_pad,
                        pcbnew.ToMM(bb.GetRight()) + silk_pad,
                        pcbnew.ToMM(bb.GetBottom()) + silk_pad,
                    )
                )
            if block_smd_fab or block_tht_fab:
                fp_side = 1 if fp.IsFlipped() else 0
                if is_fiducial_ref(fp.GetReference()):
                    pos = fp.GetPosition()
                    fx, fy = pcbnew.ToMM(pos.x), pcbnew.ToMM(pos.y)
                    self.keepout[fp_side].append((fx - 1.25, fy - 1.25, fx + 1.25, fy + 1.25))
                elif not is_mounting_hole(fp) and (
                    (block_smd_fab and is_smd_footprint(fp))
                    or (block_tht_fab and not is_smd_footprint(fp))
                ):
                    fp_fab_layer = pcbnew.B_Fab if fp_side == 1 else pcbnew.F_Fab
                    fab_xs: list[float] = []
                    fab_ys: list[float] = []
                    for gi in fp.GraphicalItems():
                        if hasattr(gi, "GetText"):
                            continue
                        if gi.GetLayer() == fp_fab_layer:
                            bb = gi.GetBoundingBox()
                            fab_xs.extend((pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetRight())))
                            fab_ys.extend((pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetBottom())))
                    if fab_xs and fab_ys:
                        self.keepout[fp_side].append(
                            (
                                min(fab_xs) - 0.05,
                                min(fab_ys) - 0.05,
                                max(fab_xs) + 0.05,
                                max(fab_ys) + 0.05,
                            )
                        )

    def is_dense(self, side: int, threshold_per_cm2: float = DENSE_THRESHOLD_PER_CM2) -> bool:
        """Return True when footprint density on `side` warrants value-only passive labels."""
        width = max(0.0, self.board_x1 - self.board_x0)
        height = max(0.0, self.board_y1 - self.board_y0)
        count = 0
        for fp in self.footprints:
            if is_fiducial_ref(fp.GetReference()) or is_mounting_hole(fp):
                continue
            fp_side = 1 if fp.IsFlipped() else 0
            if fp_side == side or not is_smd_footprint(fp):
                count += 1
        area_cm2 = (width * height) / 100.0
        if area_cm2 <= 0.0:
            return count >= 35
        return (count / area_cm2) >= threshold_per_cm2 or count >= 35

    def measure_text(
        self, text: str, height: float = SILK_HEIGHT, thickness: float = SILK_THICKNESS
    ) -> tuple[float, float]:
        """Return exact KiCad stroke-font (width, height) in mm + 0.06 mm padding."""
        key = (text, height, thickness)
        cached = self._text_cache.get(key)
        if cached is not None:
            return cached
        txt = pcbnew.PCB_TEXT(self.board)
        txt.SetText(text)
        txt.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(height), pcbnew.FromMM(height)))
        txt.SetTextThickness(pcbnew.FromMM(thickness))
        txt.SetTextAngleDegrees(0.0)
        bb = txt.GetBoundingBox()
        dims = (pcbnew.ToMM(bb.GetWidth()) + 0.06, pcbnew.ToMM(bb.GetHeight()) + 0.06)
        self._text_cache[key] = dims
        return dims

    def box_ok(
        self,
        side: int,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        check_placed: bool = True,
    ) -> bool:
        if (
            x0 < self.board_x0 + self.edge_clearance
            or x1 > self.board_x1 - self.edge_clearance
            or y0 < self.board_y0 + self.edge_clearance
            or y1 > self.board_y1 - self.edge_clearance
        ):
            return False
        for kx0, ky0, kx1, ky1 in self.keepout[side]:
            if not (x1 <= kx0 or x0 >= kx1 or y1 <= ky0 or y0 >= ky1):
                return False
        if check_placed:
            margin = 0.20
            for px0, py0, px1, py1 in self.placed[side]:
                if not (
                    x1 + margin <= px0
                    or x0 - margin >= px1
                    or y1 + margin <= py0
                    or y0 - margin >= py1
                ):
                    return False
        return True

    def reserve(self, side: int, x0: float, y0: float, x1: float, y1: float) -> None:
        self.placed[side].append((x0, y0, x1, y1))

    def reserve_keepout(self, side: int, x0: float, y0: float, x1: float, y1: float) -> None:
        """Register an additional keepout rectangle on `side` (0=F.SilkS, 1=B.SilkS)."""
        self.keepout[side].append((min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))


def add_silk_text(
    parent: pcbnew.BOARD | pcbnew.FOOTPRINT,
    layer_id: int,
    text: str,
    cx: float,
    cy: float,
    deg: float = 0.0,
    height: float = SILK_HEIGHT,
    thickness: float = SILK_THICKNESS,
    mirrored: bool = False,
) -> pcbnew.PCB_TEXT:
    """Create and add centered silkscreen or fab stroke text."""
    txt = pcbnew.PCB_TEXT(parent)
    txt.SetText(text)
    txt.SetLayer(layer_id)
    txt.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(cx), pcbnew.FromMM(cy)))
    txt.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(height), pcbnew.FromMM(height)))
    txt.SetTextThickness(pcbnew.FromMM(thickness))
    txt.SetTextAngleDegrees(deg)
    txt.SetMirrored(mirrored)
    txt.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
    txt.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    parent.Add(txt)
    return txt


def add_silk_rect(
    board: pcbnew.BOARD,
    layer_id: int,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    filled: bool = True,
    width: float = 0.15,
) -> None:
    """Draw a silkscreen rectangle (e.g. JLCPCB QR placeholder or stripe)."""
    shp = pcbnew.PCB_SHAPE(board)
    shp.SetShape(pcbnew.SHAPE_T_RECT)
    shp.SetLayer(layer_id)
    shp.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(x0), pcbnew.FromMM(y0)))
    shp.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(x1), pcbnew.FromMM(y1)))
    shp.SetWidth(pcbnew.FromMM(width))
    shp.SetFilled(filled)
    board.Add(shp)


def add_silk_dot(
    board: pcbnew.BOARD,
    layer_id: int,
    cx: float,
    cy: float,
    radius: float = 0.25,
    width: float = 0.15,
    filled: bool = True,
) -> None:
    """Draw a circular silkscreen dot or ring (e.g. Pin-1 marker)."""
    shp = pcbnew.PCB_SHAPE(board)
    shp.SetShape(pcbnew.SHAPE_T_CIRCLE)
    shp.SetLayer(layer_id)
    shp.SetCenter(pcbnew.VECTOR2I(pcbnew.FromMM(cx), pcbnew.FromMM(cy)))
    shp.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(cx + radius), pcbnew.FromMM(cy)))
    shp.SetWidth(pcbnew.FromMM(width))
    shp.SetFilled(filled)
    board.Add(shp)


def add_silk_seg(
    board: pcbnew.BOARD,
    layer_id: int,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    width: float = 0.25,
) -> None:
    """Draw a silkscreen line segment (e.g. diode cathode bar)."""
    shp = pcbnew.PCB_SHAPE(board)
    shp.SetShape(pcbnew.SHAPE_T_SEGMENT)
    shp.SetLayer(layer_id)
    shp.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(x0), pcbnew.FromMM(y0)))
    shp.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(x1), pcbnew.FromMM(y1)))
    shp.SetWidth(pcbnew.FromMM(width))
    board.Add(shp)


def place_silk_dot(
    grid: SilkGrid,
    board: pcbnew.BOARD,
    side: int,
    targets: tuple[float, float] | Sequence[tuple[float, float]],
    *,
    radius: float = 0.25,
    width: float = 0.15,
    max_search: float = 1.0,
    step: float = 0.15,
) -> tuple[float, float] | None:
    """Place a filled Pin-1 silkscreen dot verified clear in `grid` and reserve its bbox."""
    silk_layer = pcbnew.B_SilkS if side == 1 else pcbnew.F_SilkS
    if isinstance(targets, tuple) and len(targets) == 2 and isinstance(targets[0], (int, float)):
        target_list: list[tuple[float, float]] = [(float(targets[0]), float(targets[1]))]
    else:
        target_list = [(float(tx), float(ty)) for tx, ty in targets]

    half_bb = radius + width * 0.5
    r_steps = math.ceil(max_search / step) if step > 0 else 0
    for tx0, ty0 in target_list:
        candidates: list[tuple[float, float, float]] = []
        for iy in range(-r_steps, r_steps + 1):
            cy = ty0 + iy * step
            for ix in range(-r_steps, r_steps + 1):
                cx = tx0 + ix * step
                d2 = (cx - tx0) ** 2 + (cy - ty0) ** 2
                if d2 <= max_search * max_search + 1e-9:
                    candidates.append((d2, cx, cy))
        candidates.sort()
        for _, cx, cy in candidates:
            box = (cx - half_bb, cy - half_bb, cx + half_bb, cy + half_bb)
            if grid.box_ok(side, *box):
                add_silk_dot(board, silk_layer, cx, cy, radius=radius, width=width)
                grid.reserve(side, *box)
                return (cx, cy)
    return None


def place_silk_seg(
    grid: SilkGrid,
    board: pcbnew.BOARD,
    side: int,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    *,
    width: float = 0.25,
) -> bool:
    """Place a silkscreen line segment if clear in `grid` and reserve its bbox."""
    silk_layer = pcbnew.B_SilkS if side == 1 else pcbnew.F_SilkS
    hw = width * 0.5
    box = (min(x0, x1) - hw, min(y0, y1) - hw, max(x0, x1) + hw, max(y0, y1) + hw)
    if not grid.box_ok(side, *box):
        return False
    add_silk_seg(board, silk_layer, x0, y0, x1, y1, width=width)
    grid.reserve(side, *box)
    return True


def _rect_perimeter_boxes(
    rx0: float, ry0: float, rx1: float, ry1: float, hw: float
) -> tuple[tuple[float, float, float, float], ...]:
    """Return the 4 stroke edge bounding boxes of an unfilled axis-aligned rectangle."""
    return (
        (rx0 - hw, ry0 - hw, rx1 + hw, ry0 + hw),
        (rx0 - hw, ry1 - hw, rx1 + hw, ry1 + hw),
        (rx0 - hw, ry0 - hw, rx0 + hw, ry1 + hw),
        (rx1 - hw, ry0 - hw, rx1 + hw, ry1 + hw),
    )


def place_silk_rect(
    grid: SilkGrid,
    board: pcbnew.BOARD,
    side: int,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    *,
    filled: bool = True,
    width: float = 0.15,
    reserve_margin: float = 0.0,
) -> bool:
    """Place a silkscreen rectangle (e.g. JLCPCB QR placeholder) if clear in `grid`."""
    silk_layer = pcbnew.B_SilkS if side == 1 else pcbnew.F_SilkS
    hw = width * 0.5
    rx0, rx1 = min(x0, x1), max(x0, x1)
    ry0, ry1 = min(y0, y1), max(y0, y1)
    if filled:
        boxes: tuple[tuple[float, float, float, float], ...] = (
            (rx0 - hw, ry0 - hw, rx1 + hw, ry1 + hw),
        )
    else:
        boxes = _rect_perimeter_boxes(rx0, ry0, rx1, ry1, hw)
    if not all(grid.box_ok(side, *b) for b in boxes):
        return False
    add_silk_rect(board, silk_layer, rx0, ry0, rx1, ry1, filled=filled, width=width)
    for b in boxes:
        grid.reserve(
            side,
            b[0] - reserve_margin,
            b[1] - reserve_margin,
            b[2] + reserve_margin,
            b[3] + reserve_margin,
        )
    return True


def place_board_label(
    grid: SilkGrid,
    parent: pcbnew.BOARD | pcbnew.FOOTPRINT,
    side: int,
    text: str,
    *,
    fp: pcbnew.FOOTPRINT | None = None,
    target: tuple[float, float] | None = None,
    height: float = SILK_HEIGHT,
    thickness: float = SILK_THICKNESS,
    max_distance: float = 6.0,
    step: float = 0.25,
    rotations: tuple[float, ...] = (0.0, 90.0),
) -> tuple[float, float, float] | None:
    """Place a grid-checked auxiliary label near `fp`, near `target`, or on open board silk."""
    clean = text.strip()
    if not clean:
        return None
    silk_layer = pcbnew.B_SilkS if side == 1 else pcbnew.F_SilkS
    mirrored = side == 1
    tw, th = grid.measure_text(clean, height, thickness)
    candidates: list[
        tuple[float, float, int, float, float, float, tuple[float, float, float, float]]
    ] = []

    if target is not None:
        tx0, ty0 = target
        r_steps = math.ceil(max_distance / step) if step > 0 else 0
        for iy in range(-r_steps, r_steps + 1):
            ty = ty0 + iy * step
            for ix in range(-r_steps, r_steps + 1):
                tx = tx0 + ix * step
                d2 = (tx - tx0) ** 2 + (ty - ty0) ** 2
                if d2 <= max_distance * max_distance + 1e-9:
                    for deg_idx, deg in enumerate(rotations):
                        if deg not in (0.0, 90.0):
                            raise ValueError(f"Unsupported rotation {deg}; expected 0.0 or 90.0")
                        box = _make_box(tx, ty, tw, th, deg)
                        candidates.append((d2, abs(ty - ty0), deg_idx, tx, ty, deg, box))
    elif fp is not None:
        fp_box = footprint_bbox(fp)
        pos = fp.GetPosition()
        cx, cy = pcbnew.ToMM(pos.x), pcbnew.ToMM(pos.y)
        pad_margin = max(tw, th) * 0.5 + 0.25
        for dx, dy in _candidate_grid_points(cx, cy, fp_box, max_distance, step, pad_margin):
            tx, ty = cx + dx, cy + dy
            d2 = dx * dx + dy * dy
            for deg_idx, deg in enumerate(rotations):
                if deg not in (0.0, 90.0):
                    raise ValueError(f"Unsupported rotation {deg}; expected 0.0 or 90.0")
                box = _make_box(tx, ty, tw, th, deg)
                ed = box_edge_distance(fp_box, box)
                if ed <= max_distance:
                    candidates.append((round(ed, 4), d2, deg_idx, tx, ty, deg, box))
    else:
        cx_mid = (grid.board_x0 + grid.board_x1) * 0.5
        scan_step = max(step, 0.5)
        x_step = max(step * 4.0, 1.0)
        for deg_idx, deg in enumerate(rotations):
            if deg not in (0.0, 90.0):
                raise ValueError(f"Unsupported rotation {deg}; expected 0.0 or 90.0")
            bw, bh = (th, tw) if deg == 90.0 else (tw, th)
            y_start = grid.board_y0 + grid.edge_clearance + bh * 0.5
            y_end = grid.board_y1 - grid.edge_clearance - bh * 0.5
            x_min = grid.board_x0 + grid.edge_clearance + bw * 0.5
            x_max = grid.board_x1 - grid.edge_clearance - bw * 0.5
            if y_start > y_end + 1e-6 or x_min > x_max + 1e-6:
                continue
            max_x_off = max(0.0, (x_max - x_min) * 0.5)
            x_offsets = [0.0]
            k = 1
            while k * x_step <= max_x_off + 1e-6:
                off = k * x_step
                x_offsets.extend((-off, off))
                k += 1
            iy = 0
            while y_start + iy * scan_step <= y_end + 1e-6:
                ty = y_start + iy * scan_step
                for x_off in x_offsets:
                    tx = cx_mid + x_off
                    box = _make_box(tx, ty, tw, th, deg)
                    candidates.append((round(ty, 4), abs(x_off), deg_idx, tx, ty, deg, box))
                iy += 1

    candidates.sort()
    for _, _, _, tx, ty, deg, box in candidates:
        if grid.box_ok(side, *box):
            add_silk_text(parent, silk_layer, clean, tx, ty, deg, height, thickness, mirrored)
            grid.reserve(side, *box)
            return (tx, ty, deg)
    return None


_add_silk_text = add_silk_text
_add_silk_rect = add_silk_rect
_add_silk_dot = add_silk_dot
_add_silk_seg = add_silk_seg


def _configure_ref_field(
    ref_field: pcbnew.PCB_FIELD,
    layer_id: int,
    cx: float,
    cy: float,
    deg: float,
    height: float,
    thickness: float,
    mirrored: bool,
) -> None:
    ref_field.SetLayer(layer_id)
    ref_field.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(cx), pcbnew.FromMM(cy)))
    ref_field.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(height), pcbnew.FromMM(height)))
    ref_field.SetTextThickness(pcbnew.FromMM(thickness))
    ref_field.SetTextAngleDegrees(deg)
    ref_field.SetMirrored(mirrored)
    ref_field.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
    ref_field.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    ref_field.SetVisible(True)


def _resolve_fp_side_and_center(
    fp: pcbnew.FOOTPRINT,
    side: int | None,
    center: tuple[float, float] | None,
) -> tuple[int, int, int, bool, float, float, float]:
    if side is None:
        side = 1 if fp.IsFlipped() else 0
    silk_layer = pcbnew.B_SilkS if side == 1 else pcbnew.F_SilkS
    fab_layer = pcbnew.B_Fab if side == 1 else pcbnew.F_Fab
    mirrored = side == 1
    sign = -1.0 if side == 1 else 1.0
    if center is None:
        pos = fp.GetPosition()
        cx, cy = pcbnew.ToMM(pos.x), pcbnew.ToMM(pos.y)
    else:
        cx, cy = center
    return side, silk_layer, fab_layer, mirrored, sign, cx, cy


def _make_box(
    cx: float, cy: float, w: float, h: float, deg: float
) -> tuple[float, float, float, float]:
    rw, rh = (h, w) if deg == 90.0 else (w, h)
    return (cx - rw * 0.5, cy - rh * 0.5, cx + rw * 0.5, cy + rh * 0.5)


def _candidate_grid_points(
    cx: float,
    cy: float,
    fp_box: tuple[float, float, float, float],
    limit: float,
    step: float,
    pad_margin: float,
) -> list[tuple[float, float]]:
    x_min = min(cx, fp_box[0]) - limit - pad_margin
    x_max = max(cx, fp_box[2]) + limit + pad_margin
    y_min = min(cy, fp_box[1]) - limit - pad_margin
    y_max = max(cy, fp_box[3]) + limit + pad_margin
    ix0 = math.floor((x_min - cx) / step)
    ix1 = math.ceil((x_max - cx) / step)
    iy0 = math.floor((y_min - cy) / step)
    iy1 = math.ceil((y_max - cy) / step)
    return [(ix * step, iy * step) for iy in range(iy0, iy1 + 1) for ix in range(ix0, ix1 + 1)]


def _control_y_candidates(
    fp: pcbnew.FOOTPRINT,
    text_height_mm: float,
) -> tuple[float, list[float]] | None:
    """Return (silk_center_x, ordered_y_candidates) for front panel pots/jacks, or None."""
    is_pot = is_panel_pot_footprint(fp)
    is_jack = is_panel_jack_footprint(fp)
    if not (is_pot or is_jack):
        return None
    sbox = footprint_silk_bbox(fp, 0) or footprint_bbox(fp)
    scx = round((sbox[0] + sbox[2]) * 0.5, 2)
    above_y = round(sbox[1] - (text_height_mm * 0.5 + 0.41), 2)
    below_y = round(sbox[3] + (text_height_mm * 0.5 + 0.58), 2)
    if is_pot:
        ys = [round(above_y + off, 2) for off in (0.0, -0.10, 0.10, -0.20, -0.30, -0.50, -0.80)] + [
            round(below_y + off, 2) for off in (0.0, 0.10, -0.10, 0.20, 0.40)
        ]
    else:
        ys = [round(below_y + off, 2) for off in (0.0, -0.10, 0.10, -0.20, 0.20, -0.30)] + [
            round(above_y + off, 2) for off in (0.0, -0.10, 0.10, -0.20)
        ]
    return scx, ys


def _try_place_regularised_control(
    grid: SilkGrid,
    fp: pcbnew.FOOTPRINT,
    label: str,
    fp_box: tuple[float, float, float, float],
    vw: float,
    vh: float,
    side: int,
    silk_layer: int,
    height: float,
    thickness: float,
    mirrored: bool,
    limit: float,
    rotations: tuple[float, ...],
) -> tuple[float, float, float] | None:
    """Place centered horizontal label above front panel pots or below front panel jacks."""
    if side != 0 or 0.0 not in rotations:
        return None
    ctrl = _control_y_candidates(fp, vh)
    if ctrl is None:
        return None
    scx, y_cands = ctrl
    for ty in y_cands:
        vbox = _make_box(scx, ty, vw, vh, 0.0)
        if box_edge_distance(fp_box, vbox) <= limit and grid.box_ok(side, *vbox):
            add_silk_text(
                fp,
                silk_layer,
                label,
                scx,
                ty,
                0.0,
                height,
                thickness,
                mirrored,
            )
            grid.reserve(side, *vbox)
            return (scx, ty, 0.0)
    return None


def _try_place_regularised_control_pair(
    grid: SilkGrid,
    fp: pcbnew.FOOTPRINT,
    val_clean: str,
    fp_box: tuple[float, float, float, float],
    rw: float,
    rh: float,
    vw: float,
    vh: float,
    gap: float,
    sign: float,
    side: int,
    silk_layer: int,
    height: float,
    thickness: float,
    mirrored: bool,
    limit: float,
    rotations: tuple[float, ...],
) -> tuple[float, float, float] | None:
    """Place centered horizontal <REF> <VAL> pair above front panel pots or below front jacks."""
    if side != 0 or 0.0 not in rotations:
        return None
    ctrl = _control_y_candidates(fp, max(rh, vh))
    if ctrl is None:
        return None
    scx, y_cands = ctrl
    for ty in y_cands:
        ref_cx = round(scx - sign * (vw + gap) * 0.5, 2)
        val_cx = round(scx + sign * (rw + gap) * 0.5, 2)
        rbox = _make_box(ref_cx, ty, rw, rh, 0.0)
        vbox = _make_box(val_cx, ty, vw, vh, 0.0)
        ed = max(box_edge_distance(fp_box, rbox), box_edge_distance(fp_box, vbox))
        if ed <= limit and grid.box_ok(side, *rbox) and grid.box_ok(side, *vbox):
            _configure_ref_field(
                fp.Reference(),
                silk_layer,
                ref_cx,
                ty,
                0.0,
                height,
                thickness,
                mirrored,
            )
            add_silk_text(
                fp,
                silk_layer,
                val_clean,
                val_cx,
                ty,
                0.0,
                height,
                thickness,
                mirrored,
            )
            grid.reserve(side, *rbox)
            grid.reserve(side, *vbox)
            return (scx, ty, 0.0)
    return None


def place_val_only(
    grid: SilkGrid,
    fp: pcbnew.FOOTPRINT,
    val_text: str,
    *,
    side: int | None = None,
    center: tuple[float, float] | None = None,
    height: float = SILK_HEIGHT,
    thickness: float = SILK_THICKNESS,
    step: float = 0.30,
    max_edge_distance: float | None = None,
    compact: bool = True,
    rotations: tuple[float, ...] = (0.0, 90.0),
    align_to_body: bool = True,
    regularise_controls: bool = True,
) -> tuple[float, float, float] | None:
    """Place a single concise value token on SilkS within local tether distance, hiding Ref & Value on .Fab."""
    side, silk_layer, fab_layer, mirrored, _, cx, cy = _resolve_fp_side_and_center(fp, side, center)
    fp.Reference().SetLayer(fab_layer)
    fp.Reference().SetVisible(False)
    fp.Value().SetLayer(fab_layer)
    fp.Value().SetVisible(False)

    val_clean = val_text.strip()
    if is_fiducial_ref(fp.GetReference()) or not val_clean:
        return None

    label = compact_passive_value(val_clean) if compact and is_passive_footprint(fp) else val_clean
    if not label:
        return None

    fp_box = footprint_bbox(fp)
    limit = (
        max_edge_distance
        if max_edge_distance is not None
        else (MAX_SMD_TETHER_MM if is_smd_footprint(fp) else MAX_THT_TETHER_MM)
    )
    vw, vh = grid.measure_text(label, height, thickness)

    if regularise_controls:
        ctrl_placed = _try_place_regularised_control(
            grid,
            fp,
            label,
            fp_box,
            vw,
            vh,
            side,
            silk_layer,
            height,
            thickness,
            mirrored,
            limit,
            rotations,
        )
        if ctrl_placed is not None:
            return ctrl_placed

    preferred_deg = (
        footprint_body_axis_deg(fp) if (align_to_body and is_body_aligned_footprint(fp)) else None
    )
    fcx = (fp_box[0] + fp_box[2]) * 0.5
    fcy = (fp_box[1] + fp_box[3]) * 0.5
    pad_margin = max(vw, vh) * 0.5 + 0.2

    candidates: list[
        tuple[
            int,
            float,
            float,
            float,
            float,
            int,
            float,
            float,
            float,
            tuple[float, float, float, float],
        ]
    ] = []
    for dx, dy in _candidate_grid_points(cx, cy, fp_box, limit, step, pad_margin):
        tx, ty = cx + dx, cy + dy
        dist2 = dx * dx + dy * dy
        for deg_idx, deg in enumerate(rotations):
            if deg not in (0.0, 90.0):
                raise ValueError(f"Unsupported rotation {deg}; expected 0.0 or 90.0")
            vbox = _make_box(tx, ty, vw, vh, deg)
            ed = box_edge_distance(fp_box, vbox)
            if ed <= limit:
                rot_mismatch = 0 if (preferred_deg is None or deg == preferred_deg) else 1
                if preferred_deg is not None:
                    axis_off = abs(ty - fcy) if deg == 90.0 else abs(tx - fcx)
                    candidates.append(
                        (
                            rot_mismatch,
                            round(ed, 4),
                            round(axis_off, 4),
                            dist2,
                            abs(dy) if deg == 0.0 else abs(dx),
                            deg_idx,
                            tx,
                            ty,
                            deg,
                            vbox,
                        )
                    )
                else:
                    candidates.append(
                        (
                            0,
                            round(ed, 4),
                            dist2,
                            abs(dy),
                            abs(dx),
                            deg_idx,
                            tx,
                            ty,
                            deg,
                            vbox,
                        )
                    )

    candidates.sort()
    for _, _, _, _, _, _, tx, ty, deg, vbox in candidates:
        if grid.box_ok(side, *vbox):
            add_silk_text(
                fp,
                silk_layer,
                label,
                tx,
                ty,
                deg,
                height,
                thickness,
                mirrored,
            )
            grid.reserve(side, *vbox)
            return (tx, ty, deg)

    return None


def place_ref_val_pair(
    grid: SilkGrid,
    fp: pcbnew.FOOTPRINT,
    val_text: str,
    *,
    side: int | None = None,
    center: tuple[float, float] | None = None,
    height: float = SILK_HEIGHT,
    thickness: float = SILK_THICKNESS,
    gap: float = 0.35,
    step: float = 0.50,
    max_radius: float = 6.0,
    max_edge_distance: float | None = None,
    max_pair_split: float = MAX_PAIR_SPLIT_MM,
    val_only: bool | str = "auto",
    compact_passives: bool = True,
    allow_stacked: bool = True,
    rotations: tuple[float, ...] = (0.0, 90.0),
    align_to_body: bool = True,
    regularise_controls: bool = True,
) -> tuple[float, float, float] | None:
    """Place local Reference + Value (or value-only for passives on dense boards) on SilkS.

    `val_only` controls value-only placement: `"auto"` (default, value-only for
    fixed passives on dense sides), `"all"` (value-only for all footprints with
    non-empty `val_text`), `True` (always value-only), or `False` (always REF+VAL).
    Keeps fp.Value() hidden on .Fab, accounts for B.SilkS mirroring so <REF> <VAL>
    always reads left-to-right, and strictly enforces local tether bounds without
    board-wide drift. Returns (cx, cy, deg) on success, or None if no local slot fits.
    """
    side, silk_layer, fab_layer, mirrored, sign, cx, cy = _resolve_fp_side_and_center(
        fp, side, center
    )
    fp.Value().SetLayer(fab_layer)
    fp.Value().SetVisible(False)

    ref_str = fp.GetReference()
    if is_fiducial_ref(ref_str):
        fp.Reference().SetLayer(fab_layer)
        fp.Reference().SetVisible(False)
        return (cx, cy, 0.0)

    is_passive = is_passive_footprint(fp)
    val_clean = val_text.strip()
    base_limit = (
        max_edge_distance
        if max_edge_distance is not None
        else (MAX_SMD_TETHER_MM if is_smd_footprint(fp) else MAX_THT_TETHER_MM)
    )
    limit = min(base_limit, max_radius) if max_edge_distance is None else base_limit

    if (
        val_only is True
        or (val_only == "all" and bool(val_clean))
        or (val_only == "auto" and is_passive and bool(val_clean) and grid.is_dense(side))
    ):
        return place_val_only(
            grid,
            fp,
            val_clean,
            side=side,
            center=(cx, cy),
            height=height,
            thickness=thickness,
            step=min(step, 0.35),
            max_edge_distance=limit,
            compact=compact_passives,
            rotations=rotations,
            align_to_body=align_to_body,
            regularise_controls=regularise_controls,
        )

    fp_box = footprint_bbox(fp)
    preferred_deg = (
        footprint_body_axis_deg(fp) if (align_to_body and is_body_aligned_footprint(fp)) else None
    )
    fcx = (fp_box[0] + fp_box[2]) * 0.5
    fcy = (fp_box[1] + fp_box[3]) * 0.5

    rw, rh = grid.measure_text(ref_str, height, thickness)
    vw, vh = grid.measure_text(val_clean, height, thickness) if val_clean else (0.0, 0.0)
    pad_margin = max(rw + vw + gap, rh + vh + gap) * 0.5 + 0.2

    grid_pts = _candidate_grid_points(cx, cy, fp_box, limit, step, pad_margin)

    if not val_clean:
        if regularise_controls:
            ctrl_ref = _try_place_regularised_control(
                grid,
                fp,
                ref_str,
                fp_box,
                rw,
                rh,
                side,
                silk_layer,
                height,
                thickness,
                mirrored,
                limit,
                rotations,
            )
            if ctrl_ref is not None:
                # Replace the PCB_TEXT created above with fp.Reference() at the exact same slot.
                to_del = [
                    gi
                    for gi in fp.GraphicalItems()
                    if hasattr(gi, "GetText")
                    and gi.GetLayer() == silk_layer
                    and gi.GetText() == ref_str
                ]
                for item in to_del[-1:]:
                    fp.Delete(item)
                _configure_ref_field(
                    fp.Reference(),
                    silk_layer,
                    ctrl_ref[0],
                    ctrl_ref[1],
                    ctrl_ref[2],
                    height,
                    thickness,
                    mirrored,
                )
                return ctrl_ref

        ref_candidates: list[
            tuple[
                int,
                float,
                float,
                float,
                float,
                int,
                float,
                float,
                float,
                tuple[float, float, float, float],
            ]
        ] = []
        for dx, dy in grid_pts:
            tx, ty = cx + dx, cy + dy
            dist2 = dx * dx + dy * dy
            for deg_idx, deg in enumerate(rotations):
                if deg not in (0.0, 90.0):
                    raise ValueError(f"Unsupported rotation {deg}; expected 0.0 or 90.0")
                rbox = _make_box(tx, ty, rw, rh, deg)
                ed = box_edge_distance(fp_box, rbox)
                if ed <= limit:
                    rot_mismatch = 0 if (preferred_deg is None or deg == preferred_deg) else 1
                    axis_off = (
                        (abs(ty - fcy) if deg == 90.0 else abs(tx - fcx))
                        if preferred_deg is not None
                        else abs(dy)
                    )
                    ref_candidates.append(
                        (
                            rot_mismatch,
                            round(ed, 4),
                            round(axis_off, 4),
                            dist2,
                            abs(dx) if preferred_deg is None else abs(dy),
                            deg_idx,
                            tx,
                            ty,
                            deg,
                            rbox,
                        )
                    )
        ref_candidates.sort()
        for _, _, _, _, _, _, tx, ty, deg, rbox in ref_candidates:
            if grid.box_ok(side, *rbox):
                _configure_ref_field(
                    fp.Reference(),
                    silk_layer,
                    tx,
                    ty,
                    deg,
                    height,
                    thickness,
                    mirrored,
                )
                grid.reserve(side, *rbox)
                return (tx, ty, deg)
        return None

    if regularise_controls:
        ctrl_pair = _try_place_regularised_control_pair(
            grid,
            fp,
            val_clean,
            fp_box,
            rw,
            rh,
            vw,
            vh,
            gap,
            sign,
            side,
            silk_layer,
            height,
            thickness,
            mirrored,
            limit,
            rotations,
        )
        if ctrl_pair is not None:
            return ctrl_pair

    pair_candidates: list[
        tuple[
            int,
            float,
            float,
            int,
            int,
            float,
            float,
            float,
            float,
            float,
            float,
            float,
            float,
            float,
            tuple[float, float, float, float],
            tuple[float, float, float, float],
        ]
    ] = []
    styles = (0, 1) if allow_stacked else (0,)
    for dx, dy in grid_pts:
        tx, ty = cx + dx, cy + dy
        dist2 = dx * dx + dy * dy
        for deg_idx, deg in enumerate(rotations):
            if deg not in (0.0, 90.0):
                raise ValueError(f"Unsupported rotation {deg}; expected 0.0 or 90.0")
            for style_idx in styles:
                if style_idx == 0:
                    if deg == 0.0:
                        ref_cx, ref_cy = tx - sign * (vw + gap) * 0.5, ty
                        val_cx, val_cy = tx + sign * (rw + gap) * 0.5, ty
                    else:
                        ref_cx, ref_cy = tx, ty + sign * (vw + gap) * 0.5
                        val_cx, val_cy = tx, ty - sign * (rw + gap) * 0.5
                else:
                    if deg == 0.0:
                        ref_cx, ref_cy = tx, ty - (vh + gap) * 0.5
                        val_cx, val_cy = tx, ty + (rh + gap) * 0.5
                    else:
                        ref_cx, ref_cy = tx - (vh + gap) * 0.5, ty
                        val_cx, val_cy = tx + (rh + gap) * 0.5, ty

                rbox = _make_box(ref_cx, ref_cy, rw, rh, deg)
                vbox = _make_box(val_cx, val_cy, vw, vh, deg)
                ed = max(
                    box_edge_distance(fp_box, rbox),
                    box_edge_distance(fp_box, vbox),
                )
                if ed <= limit:
                    rot_mismatch = 0 if (preferred_deg is None or deg == preferred_deg) else 1
                    pair_candidates.append(
                        (
                            rot_mismatch,
                            round(ed, 4),
                            dist2,
                            style_idx,
                            deg_idx,
                            abs(dy),
                            abs(dx),
                            tx,
                            ty,
                            deg,
                            ref_cx,
                            ref_cy,
                            val_cx,
                            val_cy,
                            rbox,
                            vbox,
                        )
                    )

    pair_candidates.sort()
    for (
        _,
        _,
        _,
        _,
        _,
        _,
        _,
        tx,
        ty,
        deg,
        ref_cx,
        ref_cy,
        val_cx,
        val_cy,
        rbox,
        vbox,
    ) in pair_candidates:
        if grid.box_ok(side, *rbox) and grid.box_ok(side, *vbox):
            _configure_ref_field(
                fp.Reference(),
                silk_layer,
                ref_cx,
                ref_cy,
                deg,
                height,
                thickness,
                mirrored,
            )
            add_silk_text(
                fp,
                silk_layer,
                val_clean,
                val_cx,
                val_cy,
                deg,
                height,
                thickness,
                mirrored,
            )
            grid.reserve(side, *rbox)
            grid.reserve(side, *vbox)
            return (tx, ty, deg)

    if allow_stacked:
        val_slots: list[
            tuple[
                int,
                float,
                float,
                int,
                float,
                float,
                float,
                tuple[float, float, float, float],
            ]
        ] = []
        for dx, dy in grid_pts:
            vx, vy = cx + dx, cy + dy
            dist2 = dx * dx + dy * dy
            for deg_idx, deg in enumerate(rotations):
                vbox = _make_box(vx, vy, vw, vh, deg)
                ved = box_edge_distance(fp_box, vbox)
                if ved <= limit and grid.box_ok(side, *vbox):
                    rot_mismatch = 0 if (preferred_deg is None or deg == preferred_deg) else 1
                    val_slots.append(
                        (rot_mismatch, round(ved, 4), dist2, deg_idx, vx, vy, deg, vbox)
                    )
        val_slots.sort()

        rstep = min(step, 0.25)
        min_clear = min(0.20, gap)
        shifted_candidates: list[
            tuple[
                int,
                float,
                int,
                float,
                float,
                int,
                float,
                float,
                float,
                float,
                float,
                tuple[float, float, float, float],
                tuple[float, float, float, float],
            ]
        ] = []
        best_tier: tuple[int, float] | None = None
        for rot_mismatch, ved, _, deg_idx, vx, vy, deg, vbox in val_slots[:200]:
            if best_tier is not None and (rot_mismatch, ved) > best_tier:
                break
            rw_rot, rh_rot = (rh, rw) if deg == 90.0 else (rw, rh)
            rx_min = vbox[0] - max_pair_split - rw_rot * 0.5
            rx_max = vbox[2] + max_pair_split + rw_rot * 0.5
            ry_min = vbox[1] - max_pair_split - rh_rot * 0.5
            ry_max = vbox[3] + max_pair_split + rh_rot * 0.5

            probe_pts: set[tuple[float, float]] = set()
            ix0 = math.floor((rx_min - vx) / rstep)
            ix1 = math.ceil((rx_max - vx) / rstep)
            iy0 = math.floor((ry_min - vy) / rstep)
            iy1 = math.ceil((ry_max - vy) / rstep)
            for iy in range(iy0, iy1 + 1):
                for ix in range(ix0, ix1 + 1):
                    probe_pts.add((round(vx + ix * rstep, 4), round(vy + iy * rstep, 4)))
            if deg == 0.0:
                stack_dy = (rh + vh) * 0.5 + gap
                for ix in range(ix0, ix1 + 1):
                    for y_off in (-stack_dy, stack_dy):
                        probe_pts.add((round(vx + ix * rstep, 4), round(vy + y_off, 4)))
            else:
                stack_dx = (rh + vh) * 0.5 + gap
                for iy in range(iy0, iy1 + 1):
                    for x_off in (-stack_dx, stack_dx):
                        probe_pts.add((round(vx + x_off, 4), round(vy + iy * rstep, 4)))

            for rx, ry in probe_pts:
                rbox = _make_box(rx, ry, rw, rh, deg)
                if not (
                    rbox[2] + min_clear <= vbox[0]
                    or rbox[0] - min_clear >= vbox[2]
                    or rbox[3] + min_clear <= vbox[1]
                    or rbox[1] - min_clear >= vbox[3]
                ):
                    continue
                pair_gap = box_edge_distance(rbox, vbox)
                if pair_gap > max_pair_split:
                    continue
                red = box_edge_distance(fp_box, rbox)
                if red <= limit and grid.box_ok(side, *rbox):
                    cand_ed = round(max(ved, red), 4)
                    if deg == 0.0:
                        natural = (ry < vy - 1e-4) or (
                            abs(ry - vy) <= (rh + vh) * 0.5 and (vx - rx) * sign > 1e-4
                        )
                    else:
                        natural = (rx < vx - 1e-4) or (
                            abs(rx - vx) <= (rh + vh) * 0.5 and (ry - vy) * sign > 1e-4
                        )
                    order_pen = 0 if natural else 1
                    tier = (rot_mismatch, cand_ed)
                    best_tier = tier if best_tier is None else min(best_tier, tier)
                    shifted_candidates.append(
                        (
                            rot_mismatch,
                            cand_ed,
                            order_pen,
                            round(pair_gap, 4),
                            (rx - vx) ** 2 + (ry - vy) ** 2,
                            deg_idx,
                            rx,
                            ry,
                            vx,
                            vy,
                            deg,
                            rbox,
                            vbox,
                        )
                    )

        shifted_candidates.sort()
        for (
            _,
            _,
            _,
            _,
            _,
            _,
            ref_cx,
            ref_cy,
            val_cx,
            val_cy,
            deg,
            rbox,
            vbox,
        ) in shifted_candidates:
            _configure_ref_field(
                fp.Reference(),
                silk_layer,
                ref_cx,
                ref_cy,
                deg,
                height,
                thickness,
                mirrored,
            )
            add_silk_text(
                fp,
                silk_layer,
                val_clean,
                val_cx,
                val_cy,
                deg,
                height,
                thickness,
                mirrored,
            )
            grid.reserve(side, *rbox)
            grid.reserve(side, *vbox)
            return ((ref_cx + val_cx) * 0.5, (ref_cy + val_cy) * 0.5, deg)

    if val_only == "auto" and is_passive:
        return place_val_only(
            grid,
            fp,
            val_clean,
            side=side,
            center=(cx, cy),
            height=height,
            thickness=thickness,
            step=min(step, 0.35),
            max_edge_distance=limit,
            compact=compact_passives,
            rotations=rotations,
            align_to_body=align_to_body,
            regularise_controls=regularise_controls,
        )

    return None


def add_standard_fab_notes(board: pcbnew.BOARD, cx: float, y_start: float) -> None:
    """Place complete B.Fab fabrication notes satisfying analyze_pcb.py fab_notes_completeness."""
    lines = [
        "FAB NOTES: 2L FR4 | THICKNESS: 1.6mm | 1oz CU",
        "FINISH: ENIG / HASL-LF | IPC-6012 CLASS 2",
        "SOLDER MASK: BLACK | SILK: WHITE | MIN TR/SP: 0.127mm",
        "DRILL TOL: +/-0.08mm | NO EDGE CUT",
    ]
    for idx, line in enumerate(lines):
        add_silk_text(board, pcbnew.B_Fab, line, cx, y_start + idx * 2.2, 0.0, 0.80, 0.15, True)


def _bbox_tuple(item: pcbnew.BOARD_ITEM) -> tuple[float, float, float, float]:
    bb = item.GetBoundingBox()
    return (
        pcbnew.ToMM(bb.GetLeft()),
        pcbnew.ToMM(bb.GetTop()),
        pcbnew.ToMM(bb.GetRight()),
        pcbnew.ToMM(bb.GetBottom()),
    )


def _boxes_overlap(
    a: tuple[float, float, float, float],
    b: tuple[float, float, float, float],
    eps: float = 1e-4,
) -> bool:
    return not (
        a[2] <= b[0] + eps or b[2] <= a[0] + eps or a[3] <= b[1] + eps or b[3] <= a[1] + eps
    )


def _segment_intersects_box(
    ax: float,
    ay: float,
    bx: float,
    by: float,
    box: tuple[float, float, float, float],
) -> bool:
    """Return True if segment (ax, ay)-(bx, by) intersects axis-aligned `box`."""
    x0, y0, x1, y1 = box
    dx, dy = bx - ax, by - ay
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, ax - x0), (dx, x1 - ax), (-dy, ay - y0), (dy, y1 - ay)):
        if abs(p) <= 1e-12:
            if q < 0.0:
                return False
        else:
            r = q / p
            if p < 0.0:
                if r > t1:
                    return False
                t0 = max(t0, r)
            else:
                if r < t0:
                    return False
                t1 = min(t1, r)
    return t0 <= t1


def _shape_check_boxes(
    dr: pcbnew.BOARD_ITEM, sbox: tuple[float, float, float, float]
) -> tuple[tuple[float, float, float, float], ...]:
    """Return perimeter edge boxes for unfilled rectangles, or `(sbox,)` otherwise."""
    if (
        hasattr(dr, "GetShape")
        and dr.GetShape() == pcbnew.SHAPE_T_RECT
        and hasattr(dr, "GetFillMode")
        and dr.GetFillMode() != pcbnew.FILL_T_FILLED_SHAPE
    ):
        hw = pcbnew.ToMM(dr.GetWidth()) * 0.5 if hasattr(dr, "GetWidth") else 0.0
        rx0, ry0, rx1, ry1 = sbox[0] + hw, sbox[1] + hw, sbox[2] - hw, sbox[3] - hw
        if rx0 <= rx1 and ry0 <= ry1:
            return _rect_perimeter_boxes(rx0, ry0, rx1, ry1, hw)
    return (sbox,)


def _is_qr_placeholder(dr: pcbnew.BOARD_ITEM, sbox: tuple[float, float, float, float]) -> bool:
    """Return True if `dr` is a filled ~5x5 mm silkscreen square QR placeholder."""
    if not hasattr(dr, "GetShape") or dr.GetShape() != pcbnew.SHAPE_T_RECT:
        return False
    if not (hasattr(dr, "GetFillMode") and dr.GetFillMode() == pcbnew.FILL_T_FILLED_SHAPE):
        return False
    w = sbox[2] - sbox[0]
    h = sbox[3] - sbox[1]
    return 4.0 <= w <= 8.0 and 4.0 <= h <= 8.0 and abs(w - h) <= 0.5


def inspect_board_silk(
    pcb_path: pathlib.Path,
    *,
    max_smd_tether: float = MAX_SMD_TETHER_MM,
    max_tht_tether: float = MAX_THT_TETHER_MM,
    max_pair_split: float = MAX_PAIR_SPLIT_MM,
    check_orientation: bool = False,
) -> bool:
    """Inspect silkscreen labels, graphics, keepouts, QR zones, tethers, pairs, and orientations."""
    board = pcbnew.LoadBoard(str(pcb_path))
    grid = SilkGrid(board)
    footprints = list(board.GetFootprints())
    non_fid = [
        fp
        for fp in footprints
        if not is_fiducial_ref(fp.GetReference()) and not is_mounting_hole(fp)
    ]

    refs_visible = 0
    vals_on_silk = 0
    labeled = 0
    unlabeled = 0
    val_only_passives = 0
    val_only_other = 0
    tether_violations = 0
    split_pair_violations = 0
    orientation_mismatches = 0

    silk_items: dict[int, list[tuple[str, tuple[float, float, float, float]]]] = {
        0: [],
        1: [],
    }
    silk_shapes: dict[
        int, list[tuple[str, tuple[float, float, float, float], pcbnew.BOARD_ITEM]]
    ] = {
        0: [],
        1: [],
    }
    silk_layers = (pcbnew.F_SilkS, pcbnew.B_SilkS)

    for fp in footprints:
        ref = fp.GetReference()
        is_fid = is_fiducial_ref(ref)
        fp_box = footprint_bbox(fp)
        limit = max_smd_tether if is_smd_footprint(fp) else max_tht_tether

        has_ref = False
        ref_side = -1
        ref_box: tuple[float, float, float, float] | None = None
        fp_texts: list[tuple[str, int, tuple[float, float, float, float]]] = []
        user_texts: list[tuple[str, int, tuple[float, float, float, float]]] = []
        fp_text_items: list[tuple[str, int, pcbnew.BOARD_ITEM]] = []

        ref_field = fp.Reference()
        if ref_field.IsVisible() and ref_field.GetLayer() in silk_layers:
            has_ref = True
            ref_side = 0 if ref_field.GetLayer() == pcbnew.F_SilkS else 1
            ref_box = _bbox_tuple(ref_field)
            silk_items[ref_side].append((f"{ref}:REF", ref_box))
            fp_texts.append(("REF", ref_side, ref_box))
            fp_text_items.append(("REF", ref_side, ref_field))

        val_field = fp.Value()
        if val_field.IsVisible() and val_field.GetLayer() in silk_layers:
            vals_on_silk += 1
            vside = 0 if val_field.GetLayer() == pcbnew.F_SilkS else 1
            vbox = _bbox_tuple(val_field)
            silk_items[vside].append((f"{ref}:VAL", vbox))
            fp_texts.append(("VAL", vside, vbox))
            fp_text_items.append(("VAL", vside, val_field))

        for gi in fp.GraphicalItems():
            if (
                hasattr(gi, "GetText")
                and (not hasattr(gi, "IsVisible") or gi.IsVisible())
                and gi.GetLayer() in silk_layers
            ):
                gside = 0 if gi.GetLayer() == pcbnew.F_SilkS else 1
                gbox = _bbox_tuple(gi)
                gtext = gi.GetText()
                silk_items[gside].append((f"{ref}:{gtext}", gbox))
                fp_texts.append((gtext, gside, gbox))
                user_texts.append((gtext, gside, gbox))
                fp_text_items.append((gtext, gside, gi))

        if is_fid:
            if fp_texts:
                print(f"  WARNING: Fiducial {ref} has visible silkscreen text")
            continue
        if is_mounting_hole(fp):
            continue

        if has_ref:
            refs_visible += 1
        if has_ref or user_texts:
            labeled += 1
            if not has_ref and user_texts:
                if is_passive_footprint(fp):
                    val_only_passives += 1
                else:
                    val_only_other += 1
        else:
            unlabeled += 1
            pos = fp.GetPosition()
            print(f"  UNLABELED: {ref} at ({pcbnew.ToMM(pos.x):.2f}, {pcbnew.ToMM(pos.y):.2f})")

        for lbl, tside, tbox in fp_texts:
            ed = box_edge_distance(fp_box, tbox)
            if ed > limit:
                tether_violations += 1
                print(
                    f"  TETHER DRIFT side={tside}: {ref}:{lbl} is {ed:.2f} mm "
                    f"from {ref} (max {limit:.1f} mm)"
                )

        if is_body_aligned_footprint(fp):
            expected_deg = footprint_body_axis_deg(fp)
            if expected_deg is not None:
                polarity_tokens = {"+", "-", "1", "K", "A"}
                for lbl, tside, titem in fp_text_items:
                    if lbl.strip().upper() in polarity_tokens:
                        continue
                    t_deg = float(titem.GetTextAngleDegrees()) % 180.0
                    t_axis = 0.0 if (t_deg < 45.0 or t_deg > 135.0) else 90.0
                    if t_axis != expected_deg:
                        orientation_mismatches += 1
                        if check_orientation:
                            print(
                                f"  ORIENTATION MISMATCH side={tside}: {ref}:{lbl} "
                                f"is {t_axis:.0f}° (body is {expected_deg:.0f}°)"
                            )

        if has_ref and ref_box is not None and user_texts:
            polarity_tokens = {"+", "-", "1", "K", "A"}
            same_side_uts = [
                ut_box
                for ut_text, ut_side, ut_box in user_texts
                if ut_side == ref_side and ut_text.strip().upper() not in polarity_tokens
            ]
            if same_side_uts:
                pair_gap = min(box_edge_distance(ref_box, ut_box) for ut_box in same_side_uts)
                if pair_gap > max_pair_split:
                    split_pair_violations += 1
                    print(
                        f"  SPLIT PAIR side={ref_side}: {ref} REF and VAL separated "
                        f"by {pair_gap:.2f} mm (max {max_pair_split:.1f} mm)"
                    )

    for dr in board.GetDrawings():
        if dr.GetLayer() not in silk_layers:
            continue
        side = 0 if dr.GetLayer() == pcbnew.F_SilkS else 1
        if hasattr(dr, "GetText"):
            if not hasattr(dr, "IsVisible") or dr.IsVisible():
                silk_items[side].append((f"BOARD:{dr.GetText()}", _bbox_tuple(dr)))
        else:
            shape_lbl = dr.GetShapeStr() if hasattr(dr, "GetShapeStr") else type(dr).__name__
            silk_shapes[side].append((f"BOARD_SHAPE:{shape_lbl}", _bbox_tuple(dr), dr))

    overlaps = 0
    keepout_hits = 0
    oob_hits = 0
    qr_copper_hits = 0
    eps = 1e-4
    has_edges = grid.board_x1 > grid.board_x0 and grid.board_y1 > grid.board_y0
    all_tracks = list(board.GetTracks())

    for side in (0, 1):
        items = silk_items[side]
        shapes = silk_shapes[side]
        for i in range(len(items)):
            n1, b1 = items[i]
            for j in range(i + 1, len(items)):
                n2, b2 = items[j]
                if _boxes_overlap(b1, b2, eps):
                    overlaps += 1
                    print(f"  OVERLAP side={side}: {n1} {b1} vs {n2} {b2}")

        for sname, sbox, dr in shapes:
            cboxes = _shape_check_boxes(dr, sbox)
            for tname, tbox in items:
                if any(_boxes_overlap(cb, tbox, eps) for cb in cboxes):
                    overlaps += 1
                    print(f"  SHAPE/TEXT OVERLAP side={side}: {sname} {sbox} vs {tname} {tbox}")

        check_entries: list[
            tuple[
                str,
                tuple[float, float, float, float],
                tuple[tuple[float, float, float, float], ...],
            ]
        ] = [(name, tbox, (tbox,)) for name, tbox in items] + [
            (sn, sb, _shape_check_boxes(dr, sb)) for sn, sb, dr in shapes
        ]
        for name, (x0, y0, x1, y1), cboxes in check_entries:
            for kx0, ky0, kx1, ky1 in grid.keepout[side]:
                if any(_boxes_overlap(cb, (kx0, ky0, kx1, ky1), eps) for cb in cboxes):
                    keepout_hits += 1
                    print(
                        f"  KEEPOUT HIT side={side}: {name} {(x0, y0, x1, y1)} "
                        f"vs {(kx0, ky0, kx1, ky1)}"
                    )
                    break
            if has_edges and (
                x0 < grid.board_x0 + grid.edge_clearance - eps
                or x1 > grid.board_x1 - grid.edge_clearance + eps
                or y0 < grid.board_y0 + grid.edge_clearance - eps
                or y1 > grid.board_y1 - grid.edge_clearance + eps
            ):
                oob_hits += 1
                print(f"  OUT OF BOUNDS side={side}: {name} {(x0, y0, x1, y1)}")

        cu_layer = pcbnew.B_Cu if side == 1 else pcbnew.F_Cu
        for sname, sbox, dr in shapes:
            if not _is_qr_placeholder(dr, sbox):
                continue
            for tr in all_tracks:
                if isinstance(tr, pcbnew.PCB_VIA):
                    if hasattr(tr, "IsOnLayer") and not tr.IsOnLayer(cu_layer):
                        continue
                    pos = tr.GetPosition()
                    vx, vy = pcbnew.ToMM(pos.x), pcbnew.ToMM(pos.y)
                    vr = pcbnew.ToMM(tr.GetWidth(cu_layer)) * 0.5
                    dx = max(sbox[0] - vx, 0.0, vx - sbox[2])
                    dy = max(sbox[1] - vy, 0.0, vy - sbox[3])
                    if math.hypot(dx, dy) < vr - eps:
                        qr_copper_hits += 1
                        print(
                            f"  QR VIA HIT side={side}: via at ({vx:.2f}, {vy:.2f}) r={vr:.2f} inside {sname} {sbox}"
                        )
                elif tr.GetLayer() == cu_layer:
                    if hasattr(pcbnew, "PCB_ARC") and isinstance(tr, pcbnew.PCB_ARC):
                        if _boxes_overlap(_bbox_tuple(tr), sbox, eps):
                            qr_copper_hits += 1
                            print(
                                f"  QR TRACK HIT side={side}: arc {_bbox_tuple(tr)} inside {sname} {sbox}"
                            )
                    else:
                        sp = tr.GetStart()
                        ep = tr.GetEnd()
                        hw = max(0.0, pcbnew.ToMM(tr.GetWidth()) * 0.5 - eps)
                        exp_box = (
                            sbox[0] - hw,
                            sbox[1] - hw,
                            sbox[2] + hw,
                            sbox[3] + hw,
                        )
                        if _segment_intersects_box(
                            pcbnew.ToMM(sp.x),
                            pcbnew.ToMM(sp.y),
                            pcbnew.ToMM(ep.x),
                            pcbnew.ToMM(ep.y),
                            exp_box,
                        ):
                            qr_copper_hits += 1
                            print(
                                f"  QR TRACK HIT side={side}: track ({pcbnew.ToMM(sp.x):.2f},{pcbnew.ToMM(sp.y):.2f})->({pcbnew.ToMM(ep.x):.2f},{pcbnew.ToMM(ep.y):.2f}) inside {sname} {sbox}"
                            )

    print(f"Silkscreen Inspection: {pcb_path.name}")
    print(f"  Footprints:         {len(footprints)} ({len(non_fid)} non-fiducial)")
    val_only_other_suffix = f", {val_only_other} value-only other" if val_only_other else ""
    print(
        f"  Labeled on SilkS:   {labeled}/{len(non_fid)} "
        f"({refs_visible} with REF, {val_only_passives} value-only passives{val_only_other_suffix})"
    )
    print(f"  Unlabeled parts:    {unlabeled}")
    print(f"  Raw Values on Silk: {vals_on_silk}")
    print(f"  F.SilkS texts:      {len(silk_items[0])} | B.SilkS texts: {len(silk_items[1])}")
    print(f"  F.SilkS shapes:     {len(silk_shapes[0])} | B.SilkS shapes: {len(silk_shapes[1])}")
    print(f"  Text/shape overlaps: {overlaps}")
    print(f"  Keepout/pad hits:   {keepout_hits}")
    print(f"  Out-of-bounds:      {oob_hits}")
    print(f"  QR via/track hits:  {qr_copper_hits}")
    print(f"  Tether drift hits:  {tether_violations}")
    print(f"  Split pair hits:    {split_pair_violations}")
    print(f"  Orientation mismatches: {orientation_mismatches} (passives & diodes)")

    failures: list[str] = []
    if unlabeled:
        failures.append(f"{unlabeled} unlabeled")
    if vals_on_silk:
        failures.append(f"{vals_on_silk} raw values on silk")
    if overlaps:
        failures.append(f"{overlaps} overlaps")
    if keepout_hits:
        failures.append(f"{keepout_hits} keepout hits")
    if oob_hits:
        failures.append(f"{oob_hits} out-of-bounds")
    if qr_copper_hits:
        failures.append(f"{qr_copper_hits} QR via/track hits")
    if tether_violations:
        failures.append(f"{tether_violations} tether drift")
    if split_pair_violations:
        failures.append(f"{split_pair_violations} split pairs")
    if check_orientation and orientation_mismatches:
        failures.append(f"{orientation_mismatches} orientation mismatches")

    if failures:
        print(f"  RESULT: FAIL ({', '.join(failures)})")
        return False
    print("  RESULT: PASS")
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect silkscreen markup on a KiCad .kicad_pcb.")
    parser.add_argument(
        "--inspect", type=pathlib.Path, required=True, help="Path to .kicad_pcb file"
    )
    parser.add_argument(
        "--max-smd-tether",
        type=float,
        default=MAX_SMD_TETHER_MM,
        help=f"Max mm from SMD footprint edge to its silkscreen text (default: {MAX_SMD_TETHER_MM})",
    )
    parser.add_argument(
        "--max-tht-tether",
        type=float,
        default=MAX_THT_TETHER_MM,
        help=f"Max mm from THT footprint edge to its silkscreen text (default: {MAX_THT_TETHER_MM})",
    )
    parser.add_argument(
        "--max-pair-split",
        type=float,
        default=MAX_PAIR_SPLIT_MM,
        help=f"Max mm between REF and VAL texts in a pair (default: {MAX_PAIR_SPLIT_MM})",
    )
    parser.add_argument(
        "--check-orientation",
        action="store_true",
        help="Fail inspection if passive (R*/C*) or diode (D*/VD*) labels do not match body axis.",
    )
    parser.add_argument(
        "--no-fail",
        action="store_true",
        help="Always exit 0 even when silkscreen inspection finds violations.",
    )
    args = parser.parse_args()
    ok = inspect_board_silk(
        args.inspect,
        max_smd_tether=args.max_smd_tether,
        max_tht_tether=args.max_tht_tether,
        max_pair_split=args.max_pair_split,
        check_orientation=args.check_orientation,
    )
    if not ok and not args.no_fail:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

"""KiCad 10 pcbnew board initialization, footprint loading, and net assignment helpers."""

from __future__ import annotations

import pathlib
import tempfile
from collections.abc import Sequence

import pcbnew

from .bootstrap import FP_DIR


def load_footprint(
    lib: str,
    fp_name: str,
    *,
    custom_fp_dirs: Sequence[pathlib.Path | str] = (),
    fp_dir: pathlib.Path = FP_DIR,
) -> pcbnew.FOOTPRINT:
    """Load a footprint from custom project libraries first, falling back to stock libs."""
    for base_dir in (*custom_fp_dirs, fp_dir):
        lib_path = pathlib.Path(base_dir) / f"{lib}.pretty"
        if lib_path.exists():
            fp = pcbnew.FootprintLoad(str(lib_path), fp_name)
            if fp is not None:
                return fp
    raise RuntimeError(f"Failed to load footprint {lib}:{fp_name}")


def create_base_board(
    out_path: pathlib.Path,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    *,
    title: str = "PROJECT PCB",
    revision: str = "Rev 1.0",
    date: str = "2026-11",
    company: str = "",
    paper: str = "A4",
    track_width: float = 0.25,
    clearance: float = 0.20,
    via_diam: float = 0.60,
    via_drill: float = 0.30,
    edge_clearance: float = 0.40,
    set_board_origin: bool = True,
    copper_layers: int = 2,
) -> pcbnew.BOARD:
    """Create a fresh KiCad 10 PCB via LoadBoard() shell with rectangular Edge.Cuts outline."""
    if copper_layers not in (2, 4):
        raise ValueError(f"Unsupported copper_layers={copper_layers}; expected 2 or 4")
    inner_layers = '\t\t(4 "In1.Cu" power)\n\t\t(6 "In2.Cu" signal)\n' if copper_layers == 4 else ""
    minimal_pcb = f"""(kicad_pcb
\t(version 20240108)
\t(generator "pcbnew")
\t(generator_version "10.0")
\t(general
\t\t(thickness 1.6)
\t\t(legacy_teardrops no)
\t)
\t(paper "{paper}")
\t(layers
\t\t(0 "F.Cu" signal)
{inner_layers}\t\t(2 "B.Cu" signal)
\t\t(9 "F.Adhes" user "F.Adhesive")
\t\t(11 "B.Adhes" user "B.Adhesive")
\t\t(13 "F.Paste" user)
\t\t(15 "B.Paste" user)
\t\t(5 "F.SilkS" user "F.Silkscreen")
\t\t(7 "B.SilkS" user "B.Silkscreen")
\t\t(1 "F.Mask" user)
\t\t(3 "B.Mask" user)
\t\t(17 "Dwgs.User" user "User.Drawings")
\t\t(19 "Cmts.User" user "User.Comments")
\t\t(21 "Eco1.User" user "User.Eco1")
\t\t(23 "Eco2.User" user "User.Eco2")
\t\t(25 "Edge.Cuts" user)
\t\t(27 "Margin" user)
\t\t(31 "F.CrtYd" user "F.Courtyard")
\t\t(29 "B.CrtYd" user "B.Courtyard")
\t\t(35 "F.Fab" user)
\t\t(33 "B.Fab" user)
\t)
\t(setup
\t\t(pad_to_mask_clearance 0.05)
\t\t(allow_soldermask_bridges_in_footprints no)
\t\t(pcbplotparams
\t\t\t(layerselection 0x00010fc_ffffffff)
\t\t\t(plot_on_all_layers_selection 0x0000000_00000000)
\t\t\t(tent_vias yes)
\t\t)
\t)
\t(net 0 "")
)
"""
    with tempfile.NamedTemporaryFile("w", suffix=".kicad_pcb", delete=False) as tf:
        tf.write(minimal_pcb)
        tmp_path = tf.name
    try:
        board = pcbnew.LoadBoard(tmp_path)
    finally:
        pathlib.Path(tmp_path).unlink(missing_ok=True)

    board.SetFileName(str(out_path))
    tb = board.GetTitleBlock()
    tb.SetTitle(title)
    tb.SetRevision(revision)
    tb.SetDate(date)
    if company:
        tb.SetCompany(company)

    ds = board.GetDesignSettings()
    origin = (
        pcbnew.VECTOR2I(pcbnew.FromMM(x0), pcbnew.FromMM(y0))
        if set_board_origin
        else pcbnew.VECTOR2I(0, 0)
    )
    ds.SetGridOrigin(origin)
    ds.SetAuxOrigin(origin)
    ds.SetTrackWidthIndex(0)
    ds.m_TrackMinWidth = pcbnew.FromMM(0.127)
    ds.m_ViasMinSize = pcbnew.FromMM(0.45)
    ds.m_ViasMinDrill = pcbnew.FromMM(0.20)
    ds.m_CopperEdgeClearance = pcbnew.FromMM(edge_clearance)
    ds.m_SilkClearance = pcbnew.FromMM(0.15)
    ds.m_TentViasFront = True
    ds.m_TentViasBack = True

    netclass = ds.m_NetSettings.GetDefaultNetclass()
    netclass.SetClearance(pcbnew.FromMM(clearance))
    netclass.SetTrackWidth(pcbnew.FromMM(track_width))
    netclass.SetViaDiameter(pcbnew.FromMM(via_diam))
    netclass.SetViaDrill(pcbnew.FromMM(via_drill))

    edge_rect = pcbnew.PCB_SHAPE(board)
    edge_rect.SetShape(pcbnew.SHAPE_T_RECT)
    edge_rect.SetLayer(pcbnew.Edge_Cuts)
    edge_rect.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(x0), pcbnew.FromMM(y0)))
    edge_rect.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(x1), pcbnew.FromMM(y1)))
    edge_rect.SetWidth(pcbnew.FromMM(0.10))
    edge_rect.SetFilled(False)
    board.Add(edge_rect)

    return board


def get_footprint_field(fp: pcbnew.FOOTPRINT, field_name: str) -> str:
    """Return trimmed text of custom footprint field `field_name`, or empty string."""
    for fld in fp.GetFields():
        if fld.GetName() == field_name:
            return fld.GetText().strip()
    return ""


def populate_footprints(
    board: pcbnew.BOARD,
    components: dict[str, dict],
    placements: dict[str, tuple[float, float, float, bool]],
    fp_dir: pathlib.Path = FP_DIR,
    *,
    custom_fp_dirs: Sequence[pathlib.Path | str] = (),
    sch_uuids: dict[str, str] | None = None,
) -> dict[str, pcbnew.FOOTPRINT]:
    """Load, add, position, flip (for B.Cu), orient, and configure fields on all footprints."""
    if set(placements) != set(components):
        raise ValueError(
            f"Placement mismatch: extra={set(placements) - set(components)}, "
            f"missing={set(components) - set(placements)}"
        )

    footprints: dict[str, pcbnew.FOOTPRINT] = {}
    for ref, (x, y, rot, is_back) in placements.items():
        comp = components[ref]
        lib, fp_name = comp["footprint"].split(":", 1)
        fp = load_footprint(lib, fp_name, custom_fp_dirs=custom_fp_dirs, fp_dir=fp_dir)
        board.Add(fp)

        fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)))
        if is_back:
            fp.Flip(fp.GetPosition(), False)
        fp.SetOrientationDegrees(rot)
        fp.SetReference(ref)
        fp.SetValue(comp["value"])
        inst_uuid = sch_uuids.get(ref, comp["tstamp"]) if sch_uuids else comp["tstamp"]
        fp.SetPath(pcbnew.KIID_PATH(f"/{inst_uuid}"))

        for k, v in comp["fields"].items():
            if k.lower() not in ("dnp", "exclude_from_bom", "exclude_from_pos_files"):
                fp.SetField(k, v)
        for fld in fp.GetFields():
            fld.SetVisible(False)
        fp.Value().SetVisible(False)
        fp.Reference().SetVisible(True)

        is_fid = ref.strip().upper().startswith("FID")
        if comp["dnp"] or is_fid:
            fp.SetDNP(True)
            fp.SetExcludedFromBOM(True)
            fp.SetExcludedFromPosFiles(True)
        else:
            if comp.get("exclude_from_bom"):
                fp.SetExcludedFromBOM(True)
            if comp.get("exclude_from_pos_files"):
                fp.SetExcludedFromPosFiles(True)

        if is_fid:
            fab_layer = pcbnew.B_Fab if is_back else pcbnew.F_Fab
            fp.Reference().SetLayer(fab_layer)
            fp.Reference().SetVisible(False)
            fp.Value().SetLayer(fab_layer)
            fp.Value().SetVisible(False)

        footprints[ref] = fp

    return footprints


def add_fiducials(
    board: pcbnew.BOARD,
    fiducials: dict[str, tuple[float, float]],
    *,
    is_back: bool = True,
    fp_name: str = "Fiducial_1mm_Mask2mm",
    fp_dir: pathlib.Path = FP_DIR,
) -> dict[str, pcbnew.FOOTPRINT]:
    """Load and place optical fiducials (not in netlist) with DNP/BOM/Pos exclusions."""
    fids: dict[str, pcbnew.FOOTPRINT] = {}
    lib_path = str(fp_dir / "Fiducial.pretty")
    fab_layer = pcbnew.B_Fab if is_back else pcbnew.F_Fab
    for ref, (fx, fy) in fiducials.items():
        fp = pcbnew.FootprintLoad(lib_path, fp_name)
        if fp is None:
            raise RuntimeError(f"Failed to load Fiducial:{fp_name} from {lib_path}")
        board.Add(fp)
        fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(fx), pcbnew.FromMM(fy)))
        if is_back:
            fp.Flip(fp.GetPosition(), False)
        fp.SetOrientationDegrees(0.0)
        fp.SetReference(ref)
        fp.SetValue("Fiducial")
        if hasattr(fp, "SetBoardOnly"):
            fp.SetBoardOnly(True)
        fp.SetDNP(True)
        fp.SetExcludedFromBOM(True)
        fp.SetExcludedFromPosFiles(True)
        for fld in fp.GetFields():
            fld.SetVisible(False)
        fp.Reference().SetLayer(fab_layer)
        fp.Reference().SetVisible(False)
        fp.Value().SetLayer(fab_layer)
        fp.Value().SetVisible(False)
        for pad in fp.Pads():
            pad.SetNetCode(0)
        fids[ref] = fp
    return fids


def add_mounting_holes(
    board: pcbnew.BOARD,
    mounting_holes: dict[str, tuple[float, float]],
    *,
    fp_name: str = "MountingHole_3.2mm_M3",
    fp_dir: pathlib.Path = FP_DIR,
) -> dict[str, pcbnew.FOOTPRINT]:
    """Load and place board-only M3 mounting holes (not in netlist) with DNP/BOM/Pos exclusions."""
    holes: dict[str, pcbnew.FOOTPRINT] = {}
    lib_path = str(fp_dir / "MountingHole.pretty")
    for ref, (mx, my) in mounting_holes.items():
        fp = pcbnew.FootprintLoad(lib_path, fp_name)
        if fp is None:
            raise RuntimeError(f"Failed to load MountingHole:{fp_name} from {lib_path}")
        board.Add(fp)
        fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(mx), pcbnew.FromMM(my)))
        fp.SetOrientationDegrees(0.0)
        fp.SetReference(ref)
        fp.SetValue("M3 Standoff")
        if hasattr(fp, "SetBoardOnly"):
            fp.SetBoardOnly(True)
        fp.SetDNP(True)
        fp.SetExcludedFromBOM(True)
        fp.SetExcludedFromPosFiles(True)
        for fld in fp.GetFields():
            fld.SetVisible(False)
        fp.Reference().SetLayer(pcbnew.F_Fab)
        fp.Reference().SetVisible(False)
        fp.Value().SetLayer(pcbnew.F_Fab)
        fp.Value().SetVisible(False)
        for pad in fp.Pads():
            pad.SetNetCode(0)
        holes[ref] = fp
    return holes


def assign_nets(
    board: pcbnew.BOARD,
    footprints: dict[str, pcbnew.FOOTPRINT],
    nets: list[dict],
) -> tuple[dict[str, pcbnew.NETINFO_ITEM], dict[tuple[str, str], str]]:
    """Register board nets and assign every pad to its matching net."""
    net_items: dict[str, pcbnew.NETINFO_ITEM] = {}
    pad_to_net: dict[tuple[str, str], str] = {}

    for net_def in nets:
        name = net_def["name"]
        ni = pcbnew.NETINFO_ITEM(board, name)
        board.Add(ni)
        net_items[name] = ni
        for ref, pin in net_def["nodes"]:
            pad_to_net[(ref, pin)] = name

    for ref, fp in footprints.items():
        for pad in fp.Pads():
            net_name = pad_to_net.get((ref, pad.GetNumber()))
            if net_name is not None:
                pad.SetNet(net_items[net_name])
            else:
                pad.SetNetCode(0)

    for ref, pin in pad_to_net:
        fp = footprints[ref]
        if not any(p.GetNumber() == pin for p in fp.Pads()):
            raise RuntimeError(f"Pad ({ref}, {pin}) missing from {fp.GetFPIDAsString()}")

    return net_items, pad_to_net


def add_keepout_guides(
    board: pcbnew.BOARD,
    x0: float,
    y0: float,
    keepouts: dict[str, dict],
) -> None:
    """Draw non-DRC Cmts.User keepout guide rectangles and labels for Stage 1 GUI review."""
    for name, rect in keepouts.items():
        kx0 = x0 + float(rect["x0"])
        ky0 = y0 + float(rect["y0"])
        kx1 = x0 + float(rect["x1"])
        ky1 = y0 + float(rect["y1"])

        shape = pcbnew.PCB_SHAPE(board)
        shape.SetShape(pcbnew.SHAPE_T_RECT)
        shape.SetLayer(pcbnew.Cmts_User)
        shape.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(kx0), pcbnew.FromMM(ky0)))
        shape.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(kx1), pcbnew.FromMM(ky1)))
        shape.SetWidth(pcbnew.FromMM(0.12))
        shape.SetFilled(False)
        board.Add(shape)

        txt = pcbnew.PCB_TEXT(board)
        txt.SetLayer(pcbnew.Cmts_User)
        txt.SetText(name)
        txt.SetPosition(
            pcbnew.VECTOR2I(pcbnew.FromMM((kx0 + kx1) * 0.5), pcbnew.FromMM((ky0 + ky1) * 0.5))
        )
        txt.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(0.8), pcbnew.FromMM(0.8)))
        txt.SetTextThickness(pcbnew.FromMM(0.12))
        txt.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
        txt.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
        board.Add(txt)

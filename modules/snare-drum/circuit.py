"""SKiDL circuit definition and export entrypoint for the Snare Drum Standalone module."""

from __future__ import annotations

import sys
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent
REPO_ROOT = MODULE_DIR.parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.circuits.env import configure_skidl_env, register_footprint_paths  # noqa: E402

configure_skidl_env(MODULE_DIR)

from schematic import build_snare_drum_schematic  # noqa: E402
from skidl import Net  # noqa: E402

from shared.circuits.blocks import power_input  # noqa: E402
from shared.circuits.export import export_module  # noqa: E402
from shared.circuits.snare_drum import SNARE_POWER_REFS, snare_drum_voice  # noqa: E402


def main() -> None:
    """Build the Snare Drum circuit, run ERC, export netlist/BOMs, and generate .kicad_sch."""
    register_footprint_paths()

    vp = Net("+12V")
    vm = Net("-12V")
    gnd = Net("GND")

    power_input(vp, vm, gnd, refs=SNARE_POWER_REFS, tag="power_input")
    snare_drum_voice(vp, vm, gnd, tag="snare_drum_voice")

    export_module(
        MODULE_DIR / "kicad",
        "snare_drum",
        [vp, vm, gnd],
        schematic_builder=build_snare_drum_schematic,
    )


if __name__ == "__main__":
    main()

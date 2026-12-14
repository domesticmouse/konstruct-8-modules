"""SKiDL circuit definition and export entrypoint for the 34 HP Drum Sequencer Main Board."""

from __future__ import annotations

import sys
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent
REPO_ROOT = MODULE_DIR.parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.circuits.env import configure_skidl_env, register_footprint_paths  # noqa: E402

configure_skidl_env(MODULE_DIR)

from skidl import Net  # noqa: E402

from shared.circuits.drum_sequencer import drum_sequencer, sequencer_power_input  # noqa: E402
from shared.circuits.export import export_module  # noqa: E402


def main() -> None:
    """Build the Drum Sequencer Main Board circuit, run ERC, and export netlist/BOMs."""
    register_footprint_paths()

    vp = Net("+12V")
    vm = Net("-12V")
    gnd = Net("GND")

    sequencer_power_input(vp, vm, gnd, tag="sequencer_power_input")
    drum_sequencer(vp, vm, gnd, tag="drum_sequencer")

    export_module(
        MODULE_DIR / "kicad",
        "drum_sequencer",
        [vp, vm, gnd],
        emit_schematic=True,
        sch_mode="labels",
    )


if __name__ == "__main__":
    main()

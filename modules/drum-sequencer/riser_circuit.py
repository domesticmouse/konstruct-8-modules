"""SKiDL circuit definition and export entrypoint for the Drum Sequencer Cherry MX Riser PCB."""

from __future__ import annotations

import sys
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent
REPO_ROOT = MODULE_DIR.parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.circuits.env import configure_skidl_env, register_footprint_paths  # noqa: E402

configure_skidl_env(MODULE_DIR)

from shared.circuits.drum_sequencer import cherry_mx_riser  # noqa: E402
from shared.circuits.export import export_module  # noqa: E402


def main() -> None:
    """Build the bare THT Cherry MX Riser daughterboard circuit, run ERC, and export netlist."""
    register_footprint_paths()

    vp, gnd = cherry_mx_riser(tag="cherry_mx_riser")

    export_module(
        MODULE_DIR / "kicad_riser",
        "drum_sequencer_riser",
        [vp, gnd],
        emit_schematic=True,
        sch_mode="auto",
    )


if __name__ == "__main__":
    main()

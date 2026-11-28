"""SKiDL circuit definition and export entrypoint for the Hi-Hat Standalone module."""

from __future__ import annotations

import sys
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent
REPO_ROOT = MODULE_DIR.parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.circuits.env import configure_skidl_env, register_footprint_paths  # noqa: E402

configure_skidl_env(MODULE_DIR)

from schematic import build_hi_hat_schematic  # noqa: E402
from skidl import Net  # noqa: E402

from shared.circuits.blocks import power_input  # noqa: E402
from shared.circuits.export import export_module  # noqa: E402
from shared.circuits.hi_hat import HIHAT_POWER_REFS, hi_hat_voice  # noqa: E402


def main() -> None:
    """Build the Hi-Hat circuit, run ERC, export netlist/BOMs, and generate .kicad_sch."""
    register_footprint_paths()

    vp = Net("+12V")
    vm = Net("-12V")
    gnd = Net("GND")

    power_input(vp, vm, gnd, refs=HIHAT_POWER_REFS, tag="power_input")
    hi_hat_voice(vp, vm, gnd, tag="hi_hat_voice")

    export_module(
        MODULE_DIR / "kicad",
        "hi_hat",
        [vp, vm, gnd],
        schematic_builder=build_hi_hat_schematic,
    )


if __name__ == "__main__":
    main()

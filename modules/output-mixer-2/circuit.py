"""SKiDL circuit definition and export entrypoint for the Output Mixer 2 Standalone module."""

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

from shared.circuits.export import export_module  # noqa: E402
from shared.circuits.output_mixer_2 import mixer_power_input, output_mixer_2  # noqa: E402
from shared.circuits.parts import pot_9mm_trimmer  # noqa: E402


def main() -> None:
    """Build the Output Mixer 2 circuit, run ERC, export netlist/BOMs, and generate .kicad_sch."""
    register_footprint_paths()

    vp_mix = Net("+12V_MIX")
    vm_mix = Net("-12V_MIX")
    vp_hp = Net("+12V_HP")
    vm_hp = Net("-12V_HP")
    gnd = Net("GND")

    mixer_power_input(vp_mix, vm_mix, vp_hp, vm_hp, gnd, tag="mixer_power_input")
    output_mixer_2(
        vp_mix,
        vm_mix,
        vp_hp,
        vm_hp,
        gnd,
        tag="output_mixer_2",
        pot_factory=pot_9mm_trimmer,
    )

    from schematic import build_output_mixer_2_schematic

    export_module(
        MODULE_DIR / "kicad",
        "output_mixer_2",
        [vp_mix, vm_mix, vp_hp, vm_hp, gnd],
        schematic_builder=build_output_mixer_2_schematic,
    )


if __name__ == "__main__":
    main()

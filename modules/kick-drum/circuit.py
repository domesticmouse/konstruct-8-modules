"""Standalone Kick Drum SKiDL entrypoint and KiCad 10 schematic generator."""

import sys
from pathlib import Path

from shared.circuits.env import configure_skidl_env, register_footprint_paths

_MODULE_DIR = Path(__file__).resolve().parent
if str(_MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(_MODULE_DIR))

configure_skidl_env(_MODULE_DIR)

from schematic import generate_kick_drum_schematic  # noqa: E402
from skidl import Net  # noqa: E402

from shared.circuits.blocks import power_input  # noqa: E402
from shared.circuits.export import export_module  # noqa: E402
from shared.circuits.kick_drum import kick_drum_voice  # noqa: E402

register_footprint_paths()


def build_kick_drum() -> tuple[Net, Net, Net]:
    """Assemble the complete Kick Drum Standalone module circuit."""
    vp = Net("+12V")
    vm = Net("-12V")
    gnd = Net("GND")
    vm.stub = True

    power_input(vp, vm, gnd, tag="power_input")
    kick_drum_voice(vp, vm, gnd, tag="kick_drum_voice")
    return vp, vm, gnd


if __name__ == "__main__":
    rails = build_kick_drum()
    export_module(
        Path(__file__).resolve().parent / "kicad",
        "kick_drum",
        rails,
        schematic_builder=generate_kick_drum_schematic,
    )

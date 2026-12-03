"""Unit tests for shared layout/circuit helpers and Python 3.9 compatibility."""

from __future__ import annotations

import ast
import unittest
from pathlib import Path

from shared.circuits.env import repo_root as circuit_repo_root
from shared.layout.bootstrap import custom_fp_dirs
from shared.layout.bootstrap import repo_root as layout_repo_root
from shared.layout.standalone import StandaloneBoardConfig

REPO_ROOT = Path(__file__).resolve().parents[1]


class TestLayoutHelpers(unittest.TestCase):
    def test_repo_root_and_custom_footprints(self) -> None:
        self.assertEqual(layout_repo_root(), REPO_ROOT)
        self.assertEqual(circuit_repo_root(), REPO_ROOT)
        fp_dirs = custom_fp_dirs()
        self.assertEqual(len(fp_dirs), 1)
        self.assertTrue((fp_dirs[0] / "Eurorack_Custom.pretty").is_dir())

    def test_standalone_board_config_paths_and_titles(self) -> None:
        mod_dir = REPO_ROOT / "modules" / "kick-drum"
        cfg = StandaloneBoardConfig(
            module_dir=mod_dir,
            stem="kick_drum",
            title="Konstruct-8 Kick Drum",
        )
        self.assertEqual(cfg.net_path, mod_dir / "kicad" / "kick_drum.net")
        self.assertEqual(cfg.sch_path, mod_dir / "kicad" / "kick_drum.kicad_sch")
        self.assertEqual(cfg.pcb_path, mod_dir / "kicad" / "kick_drum.kicad_pcb")
        self.assertEqual(cfg.bom_src_path, mod_dir / "kicad" / "kick_drum_jlcpcb_bom.csv")
        self.assertEqual(cfg.placement_path, mod_dir / "placement.json")
        self.assertEqual(cfg.silk_layout_path, mod_dir / "silk_layout.json")
        self.assertEqual(cfg.resolved_board_title, "Konstruct-8 Kick Drum v1.0")

        override = StandaloneBoardConfig(
            module_dir=REPO_ROOT / "modules" / "hi-hat",
            stem="hi_hat",
            title="Konstruct-8 Hi-Hat",
            board_title="Hi-Hat v1.0",
        )
        self.assertEqual(override.resolved_board_title, "Hi-Hat v1.0")

    def test_pcbnew_scripts_are_python_39_compatible(self) -> None:
        """KiCad 10 bundles Python 3.9; layout scripts must avoid 3.10+ syntax."""
        layout_files = sorted((REPO_ROOT / "shared" / "layout").glob("*.py"))
        layout_files.extend(sorted((REPO_ROOT / "modules").glob("*/layout.py")))
        self.assertGreaterEqual(len(layout_files), 10)

        for path in layout_files:
            source = path.read_text(encoding="utf-8")
            with self.subTest(file=str(path.relative_to(REPO_ROOT))):
                tree = ast.parse(source, filename=str(path), feature_version=(3, 9))
                for node in ast.walk(tree):
                    if (
                        isinstance(node, ast.Call)
                        and isinstance(node.func, ast.Name)
                        and node.func.id in {"isinstance", "issubclass"}
                        and len(node.args) >= 2
                        and isinstance(node.args[1], ast.BinOp)
                        and isinstance(node.args[1].op, ast.BitOr)
                    ):
                        self.fail(
                            f"{path.relative_to(REPO_ROOT)}:{node.lineno} uses Python 3.10+ "
                            f"union syntax in {node.func.id}()"
                        )


if __name__ == "__main__":
    unittest.main()

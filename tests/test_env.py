"""Unit tests for cross-platform KiCad environment resolution in shared.circuits.env."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from shared.circuits import env as kicad_env

_ENV_KEYS = (
    "KICAD10_SYMBOL_DIR",
    "KICAD9_SYMBOL_DIR",
    "KICAD8_SYMBOL_DIR",
    "KICAD7_SYMBOL_DIR",
    "KICAD6_SYMBOL_DIR",
    "KICAD_SYMBOL_DIR",
    "KICAD10_FOOTPRINT_DIR",
    "KICAD9_FOOTPRINT_DIR",
    "KICAD8_FOOTPRINT_DIR",
    "KICAD_FOOTPRINT_DIR",
    "KICAD_CLI",
    "KICAD_BIN_DIR",
    "XDG_DATA_HOME",
    "MPLCONFIGDIR",
    "PROGRAMFILES",
    "LOCALAPPDATA",
    "PATH",
)


def _clean_env(**overrides: str) -> dict[str, str]:
    base = {k: v for k, v in os.environ.items() if k not in _ENV_KEYS}
    base.update(overrides)
    return base


class TestCircuitsEnv(unittest.TestCase):
    def test_explicit_env_overrides_are_honored(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sym_dir = root / "custom_symbols"
            fp_dir = root / "custom_footprints"
            bin_dir = root / "custom_bin"
            bin_dir.mkdir()
            cli_path = bin_dir / "kicad-cli"
            cli_path.write_text("", encoding="utf-8")

            with patch.dict(
                os.environ,
                _clean_env(
                    KICAD10_SYMBOL_DIR=str(sym_dir),
                    KICAD10_FOOTPRINT_DIR=str(fp_dir),
                    KICAD_CLI=str(cli_path),
                ),
                clear=True,
            ):
                self.assertEqual(kicad_env.resolve_kicad_symbol_dir(), sym_dir)
                self.assertEqual(kicad_env.resolve_kicad_footprint_dir(), fp_dir)
                self.assertEqual(kicad_env.resolve_kicad_bin_dir(), bin_dir)

            with patch.dict(
                os.environ,
                _clean_env(
                    KICAD_SYMBOL_DIR=str(sym_dir),
                    KICAD_FOOTPRINT_DIR=str(fp_dir),
                    KICAD_BIN_DIR=str(bin_dir),
                ),
                clear=True,
            ):
                self.assertEqual(kicad_env.resolve_kicad_symbol_dir(), sym_dir)
                self.assertEqual(kicad_env.resolve_kicad_footprint_dir(), fp_dir)
                self.assertEqual(kicad_env.resolve_kicad_bin_dir(), bin_dir)

    def test_platform_fallback_discovery_and_missing_paths(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            win_root = root / "ProgramFiles" / "KiCad" / "10.0"
            win_sym = win_root / "share" / "kicad" / "symbols"
            win_fp = win_root / "share" / "kicad" / "footprints"
            win_bin = win_root / "bin"
            win_sym.mkdir(parents=True)
            win_fp.mkdir(parents=True)
            win_bin.mkdir(parents=True)

            with (
                patch.dict(
                    os.environ,
                    _clean_env(PROGRAMFILES=str(root / "ProgramFiles")),
                    clear=True,
                ),
                patch.object(
                    kicad_env,
                    "_support_dir_candidates",
                    side_effect=lambda sub: [win_root / "share" / "kicad" / sub],
                ),
                patch("shared.circuits.env.shutil.which", return_value=None),
                patch.object(kicad_env, "KICAD_MACOS_BIN", str(root / "missing_macos_bin")),
                patch("shared.circuits.env.Path.is_file", return_value=False),
            ):
                self.assertEqual(kicad_env.resolve_kicad_symbol_dir(), win_sym)
                self.assertEqual(kicad_env.resolve_kicad_footprint_dir(), win_fp)
                self.assertEqual(kicad_env.resolve_kicad_bin_dir(), win_bin)

            with (
                patch.dict(os.environ, _clean_env(), clear=True),
                patch.object(kicad_env, "_support_dir_candidates", return_value=[root / "nope"]),
                patch("shared.circuits.env.shutil.which", return_value=None),
                patch.object(kicad_env, "KICAD_MACOS_BIN", str(root / "missing_macos_bin")),
                patch("shared.circuits.env.Path.is_file", return_value=False),
            ):
                self.assertIsNone(kicad_env.resolve_kicad_symbol_dir())
                self.assertIsNone(kicad_env.resolve_kicad_footprint_dir())
                self.assertIsNone(kicad_env.resolve_kicad_bin_dir())

    def test_configure_kicad_env_sets_defaults_without_clobbering(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sym_dir = root / "symbols"
            fp_dir = root / "footprints"
            bin_dir = root / "bin"
            sym_dir.mkdir()
            fp_dir.mkdir()
            bin_dir.mkdir()

            with (
                patch.dict(
                    os.environ,
                    _clean_env(
                        KICAD_SYMBOL_DIR=str(sym_dir),
                        KICAD10_SYMBOL_DIR="/custom/kicad10/symbols",
                        KICAD_FOOTPRINT_DIR=str(fp_dir),
                        KICAD_BIN_DIR=str(bin_dir),
                        XDG_DATA_HOME="/custom/xdg",
                        PATH="/usr/bin",
                    ),
                    clear=True,
                ),
            ):
                kicad_env.configure_kicad_env()

                self.assertEqual(os.environ["XDG_DATA_HOME"], "/custom/xdg")
                self.assertTrue(os.environ["MPLCONFIGDIR"].endswith("mpl_config"))
                self.assertEqual(os.environ["KICAD10_SYMBOL_DIR"], "/custom/kicad10/symbols")
                self.assertEqual(os.environ["KICAD_SYMBOL_DIR"], str(sym_dir))
                self.assertEqual(os.environ["KICAD9_SYMBOL_DIR"], "/custom/kicad10/symbols")
                self.assertEqual(os.environ["KICAD10_FOOTPRINT_DIR"], str(fp_dir))
                self.assertEqual(os.environ["KICAD_FOOTPRINT_DIR"], str(fp_dir))
                self.assertEqual(os.environ["PATH"].split(os.pathsep)[0], str(bin_dir))


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Staged 2-layer KiCad 10 PCB generator for the Konstruct-8 Hi-Hat Standalone module."""

from __future__ import annotations

import pathlib
import sys
from typing import Any

MODULE_DIR = pathlib.Path(__file__).resolve().parent
REPO_ROOT = MODULE_DIR.parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.layout.bootstrap import ensure_kicad_python  # noqa: E402

ensure_kicad_python()

from shared.layout import (  # noqa: E402
    StandaloneBoardConfig,
    build_standalone_board,
    run_standalone_cli,
)

CONFIG = StandaloneBoardConfig(
    module_dir=MODULE_DIR,
    stem="hi_hat",
    title="Konstruct-8 Hi-Hat",
    board_title="Hi-Hat v1.0",
)


def build_board(place_only: bool = False) -> tuple[Any, dict[str, Any], list[str]]:
    """Build Hi-Hat PCB from hi_hat.net + placement.json, optionally routing & pouring."""
    return build_standalone_board(CONFIG, place_only=place_only)


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for Stage 1/2 build, Stage 3 silkscreen hooks, and production export."""
    return run_standalone_cli(CONFIG, argv)


if __name__ == "__main__":
    raise SystemExit(main())

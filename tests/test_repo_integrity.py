"""Repository-wide integrity tests (Markdown links, JSON configs, shared datasheets)."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
BOARDS = ("kick-drum", "snare-drum", "hi-hat", "fm-drum", "output-mixer-2", "combined-unit")
STANDALONE_BOARDS = ("kick-drum", "snare-drum", "hi-hat", "fm-drum", "output-mixer-2")
MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


class TestRepoIntegrity(unittest.TestCase):
    def test_no_broken_local_markdown_links(self) -> None:
        md_files = (
            sorted(REPO_ROOT.glob("*.md"))
            + sorted((REPO_ROOT / "docs").rglob("*.md"))
            + sorted((REPO_ROOT / "schematics").glob("*.md"))
        )
        broken: list[str] = []
        for md in md_files:
            text = md.read_text(encoding="utf-8")
            for match in MD_LINK_RE.finditer(text):
                raw_target = match.group(1).strip().split()[0]
                if raw_target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                target_path = raw_target.split("#")[0]
                if not target_path:
                    continue
                resolved = (md.parent / target_path).resolve()
                if not resolved.exists():
                    rel_md = md.relative_to(REPO_ROOT).as_posix()
                    broken.append(f"{rel_md}: {raw_target}")

        self.assertEqual(broken, [], "Broken local Markdown links:\n" + "\n".join(broken))

    def test_board_json_configs_are_valid(self) -> None:
        for board in BOARDS:
            mod_dir = REPO_ROOT / "modules" / board
            placement = json.loads((mod_dir / "placement.json").read_text(encoding="utf-8"))
            self.assertIn("board_origin_mm", placement, f"{board}/placement.json")
            self.assertIn("board_size_mm", placement, f"{board}/placement.json")
            self.assertIn("parts", placement, f"{board}/placement.json")

            silk = json.loads((mod_dir / "silk_layout.json").read_text(encoding="utf-8"))
            self.assertIsInstance(silk, dict, f"{board}/silk_layout.json")

        for board in STANDALONE_BOARDS:
            stages_path = REPO_ROOT / "docs" / "verification" / board / "stages.json"
            self.assertTrue(stages_path.is_file(), f"Missing {stages_path}")
            stages_cfg = json.loads(stages_path.read_text(encoding="utf-8"))
            self.assertIn("full_filename", stages_cfg)
            self.assertTrue(stages_cfg.get("stages"), f"Empty stages in {board}/stages.json")
            sch_dir = stages_path.parent / "schematics"
            self.assertTrue((sch_dir / stages_cfg["full_filename"]).is_file())
            for stage in stages_cfg["stages"]:
                self.assertTrue(
                    (sch_dir / stage["filename"]).is_file(),
                    f"Missing exported stage SVG {board}/schematics/{stage['filename']}",
                )

    def test_shared_datasheets_deduplicated_and_ascii(self) -> None:
        ds_dir = REPO_ROOT / "modules" / "datasheets"
        manifest_path = ds_dir / "manifest.json"
        self.assertTrue(manifest_path.is_file())
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        parts = manifest.get("parts", {})
        self.assertGreater(len(parts), 50)

        for board in BOARDS:
            legacy_dir = REPO_ROOT / "modules" / board / "kicad" / "datasheets"
            self.assertFalse(
                legacy_dir.exists() or legacy_dir.is_symlink(),
                f"Legacy per-board datasheets dir should be removed: {legacy_dir}",
            )

        referenced_pdfs: set[str] = set()
        for mpn, entry in parts.items():
            fname = entry.get("file")
            if not fname:
                continue
            self.assertTrue(fname.isascii(), f"Non-ASCII datasheet filename for {mpn}: {fname}")
            pdf_path = ds_dir / fname
            self.assertTrue(pdf_path.is_file(), f"Missing PDF {fname} for {mpn}")
            self.assertEqual(pdf_path.read_bytes()[:5], b"%PDF-", f"Corrupt PDF {fname}")
            referenced_pdfs.add(fname)

        actual_pdfs = {p.name for p in ds_dir.glob("*.pdf")}
        self.assertEqual(actual_pdfs, referenced_pdfs, "Orphaned PDFs in modules/datasheets/")

    def test_vendored_skill_scripts_exist(self) -> None:
        skills_dir = REPO_ROOT / ".agents" / "skills"
        expected_scripts = (
            skills_dir / "kicad" / "scripts" / "analyze_schematic.py",
            skills_dir / "kicad" / "scripts" / "analyze_pcb.py",
            skills_dir / "kicad" / "scripts" / "analyze_gerbers.py",
            skills_dir / "kicad" / "scripts" / "cross_analysis.py",
            skills_dir / "kicad" / "scripts" / "analyze_thermal.py",
            skills_dir / "kicad-schematic-layout" / "scripts" / "sch_builder.py",
            skills_dir / "kicad-silkscreen-markup" / "scripts" / "render_silk_preview.py",
            skills_dir / "kicad-silkscreen-markup" / "scripts" / "silk_annotator.py",
            skills_dir / "kicad-silkscreen-markup" / "scripts" / "silk_layout.py",
            skills_dir / "bom" / "scripts" / "translate_bom_pnp.py",
            skills_dir / "breadboard-verification" / "scripts" / "export_stage_svgs.py",
        )
        for script in expected_scripts:
            self.assertTrue(script.is_file(), f"Missing vendored skill script: {script}")

        self.assertFalse(
            (REPO_ROOT / "shared" / "circuits" / "sch_builder.py").exists(),
            "Stale duplicate shared/circuits/sch_builder.py should stay removed",
        )


if __name__ == "__main__":
    unittest.main()

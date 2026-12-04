"""End-to-end tests for the docs/verification static site builder."""

from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
BUILD_SITE_PATH = REPO_ROOT / "docs" / "verification" / "build_site.py"


def _load_build_site():
    spec = importlib.util.spec_from_file_location("verification_build_site", BUILD_SITE_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TestBuildSite(unittest.TestCase):
    def test_build_site_outputs_pages_nav_labels_and_excludes_json(self) -> None:
        mod = _load_build_site()
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "_site"
            mod.build_site(out_dir)

            self.assertTrue((out_dir / ".nojekyll").is_file())
            index_html = (out_dir / "index.html").read_text(encoding="utf-8")
            self.assertIn(">Hi-Hat<", index_html)
            self.assertNotIn(">Hi Hat<", index_html)
            self.assertIn(">FM Drum<", index_html)

            for board in ("kick-drum", "snare-drum", "hi-hat", "fm-drum", "output-mixer-2"):
                page = out_dir / board / "index.html"
                self.assertTrue(page.is_file(), f"Missing generated page for {board}")
                html_text = page.read_text(encoding="utf-8")
                self.assertIn("figure class=\"diagram\"", html_text)
                self.assertIn("bench-check", html_text)
                self.assertIn("reset-checklist-btn", html_text)

            leaked = [
                p.relative_to(out_dir).as_posix()
                for p in out_dir.rglob("*")
                if p.is_file() and p.suffix in {".py", ".pyc", ".json"}
            ]
            self.assertEqual(leaked, [], f"Build leaked non-web files into _site: {leaked}")
            self.assertFalse((out_dir / "_diagram_lib.py").exists())


if __name__ == "__main__":
    unittest.main()

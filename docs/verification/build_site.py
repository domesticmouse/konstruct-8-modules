"""Static HTML site builder publishing docs/verification/ for GitHub Pages."""

from __future__ import annotations

import argparse
import html
import os
import posixpath
import re
import shutil
from pathlib import Path

from markdown_it import MarkdownIt

SITE_ROOT = Path(__file__).resolve().parent
REPO_ROOT = SITE_ROOT.parents[1]
GITHUB_REPO = "https://github.com/domesticmouse/konstruct-8-modules"

ALERT_META: dict[str, tuple[str, str]] = {
    "NOTE": ("Note", "note"),
    "TIP": ("Tip", "tip"),
    "IMPORTANT": ("Important", "important"),
    "WARNING": ("Warning", "warning"),
    "CAUTION": ("Caution", "caution"),
}

NAV_LABELS: dict[str, str] = {
    "fm-drum": "FM Drum",
    "hi-hat": "Hi-Hat",
}

CSS = """\
:root {
  --bg: #fafbfd;
  --surface: #ffffff;
  --header: #0f172a;
  --text: #0f172a;
  --muted: #475569;
  --border: #cbd5e1;
  --accent: #1d4ed8;
  --accent-soft: #eff6ff;
  --code-bg: #f1f5f9;
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  background: var(--bg);
  color: var(--text);
  line-height: 1.65;
}
.topbar {
  background: var(--header);
  color: #ffffff;
  border-bottom: 3px solid var(--accent);
  position: sticky;
  top: 0;
  z-index: 50;
}
.topbar-inner {
  max-width: 1080px;
  margin: 0 auto;
  padding: 0.75rem 1.25rem;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
}
.brand {
  font-weight: 700;
  font-size: 1rem;
  color: #ffffff;
  text-decoration: none;
  letter-spacing: -0.01em;
}
.brand span {
  color: #94a3b8;
  font-weight: 500;
}
.nav {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem;
}
.nav a {
  color: #cbd5e1;
  text-decoration: none;
  font-size: 0.9rem;
  font-weight: 500;
  padding: 0.3rem 0.65rem;
  border-radius: 6px;
  transition: background 0.15s, color 0.15s;
}
.nav a:hover {
  background: rgba(255, 255, 255, 0.12);
  color: #ffffff;
}
.nav a.active {
  background: var(--accent);
  color: #ffffff;
}
.container {
  max-width: 1080px;
  margin: 1.5rem auto 3rem;
  padding: 0 1.25rem;
}
.doc-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 2rem 2.25rem;
  box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
}
h1, h2, h3, h4 {
  color: var(--text);
  line-height: 1.28;
  margin-top: 1.75rem;
  margin-bottom: 0.65rem;
}
h1 {
  margin-top: 0;
  font-size: 1.85rem;
  border-bottom: 2px solid var(--border);
  padding-bottom: 0.55rem;
}
h2 {
  font-size: 1.38rem;
  border-bottom: 1px solid #e2e8f0;
  padding-bottom: 0.35rem;
}
h3 { font-size: 1.12rem; }
h4 { font-size: 1rem; color: #1e293b; }
a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }
p { margin: 0.65rem 0; }
ul, ol { padding-left: 1.5rem; margin: 0.55rem 0; }
li { margin: 0.28rem 0; }
code {
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-size: 0.87em;
  background: var(--code-bg);
  padding: 0.12rem 0.35rem;
  border-radius: 4px;
}
pre code { display: block; padding: 0.9rem 1rem; overflow-x: auto; }
hr { border: 0; border-top: 1px solid #e2e8f0; margin: 1.75rem 0; }
blockquote {
  margin: 0.9rem 0;
  padding: 0.65rem 1rem;
  border-left: 4px solid var(--border);
  background: #f8fafc;
  color: var(--muted);
  border-radius: 0 6px 6px 0;
}
blockquote > p:first-child { margin-top: 0; }
blockquote > p:last-child { margin-bottom: 0; }
.alert {
  margin: 1rem 0;
  padding: 0.8rem 1rem;
  border-radius: 8px;
  border-left: 4px solid;
}
.alert-title {
  font-weight: 700;
  font-size: 0.86rem;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  margin-bottom: 0.3rem;
}
.alert p:last-child { margin-bottom: 0; }
.alert-note { background: #eff6ff; border-color: #1d4ed8; }
.alert-note .alert-title { color: #1d4ed8; }
.alert-tip { background: #f0fdf4; border-color: #15803d; }
.alert-tip .alert-title { color: #15803d; }
.alert-important { background: #faf5ff; border-color: #7c3aed; }
.alert-important .alert-title { color: #7c3aed; }
.alert-warning { background: #fff7ed; border-color: #c2410c; }
.alert-warning .alert-title { color: #c2410c; }
.alert-caution { background: #fff1f2; border-color: #be123c; }
.alert-caution .alert-title { color: #be123c; }
.table-wrap {
  width: 100%;
  overflow-x: auto;
  margin: 1rem 0;
}
table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.92rem;
}
th, td {
  border: 1px solid var(--border);
  padding: 0.5rem 0.65rem;
  text-align: left;
  vertical-align: top;
}
th {
  background: #f1f5f9;
  font-weight: 600;
  color: var(--text);
}
tr:nth-child(even) td { background: #fafbfd; }
figure.diagram {
  margin: 1.25rem 0;
  padding: 0.65rem;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: #ffffff;
  text-align: center;
}
figure.diagram img {
  max-width: 100%;
  height: auto;
  display: block;
  margin: 0 auto;
  border-radius: 4px;
}
figure.diagram figcaption {
  margin-top: 0.5rem;
  font-size: 0.85rem;
  color: var(--muted);
}
.bench-check {
  width: 1.15rem;
  height: 1.15rem;
  accent-color: var(--accent);
  cursor: pointer;
}
.checklist-bar {
  display: flex;
  justify-content: flex-end;
  margin-top: 0.75rem;
}
.reset-btn {
  background: #f1f5f9;
  border: 1px solid var(--border);
  color: var(--text);
  font-size: 0.84rem;
  font-weight: 600;
  padding: 0.35rem 0.75rem;
  border-radius: 6px;
  cursor: pointer;
}
.reset-btn:hover { background: #e2e8f0; }
footer {
  max-width: 1080px;
  margin: 1rem auto 2rem;
  padding: 0 1.25rem;
  font-size: 0.84rem;
  color: var(--muted);
  text-align: center;
}
@media (max-width: 680px) {
  .doc-card { padding: 1.2rem 1rem; }
  h1 { font-size: 1.45rem; }
}
@media print {
  .topbar, .checklist-bar, footer { display: none; }
  body { background: #ffffff; }
  .container { max-width: 100%; margin: 0; padding: 0; }
  .doc-card { border: 0; box-shadow: none; padding: 0; }
  figure.diagram { break-inside: avoid; }
}
"""

CHECKLIST_JS = """\
<script>
(function () {
  var checks = document.querySelectorAll('input.bench-check[data-key]');
  if (!checks.length) return;
  checks.forEach(function (cb) {
    var key = 'k8-bench:' + cb.dataset.key;
    try {
      cb.checked = localStorage.getItem(key) === '1';
      cb.addEventListener('change', function () {
        localStorage.setItem(key, cb.checked ? '1' : '0');
      });
    } catch (e) {}
  });
  var btn = document.getElementById('reset-checklist-btn');
  if (btn) {
    btn.addEventListener('click', function () {
      checks.forEach(function (cb) {
        cb.checked = false;
        try { localStorage.removeItem('k8-bench:' + cb.dataset.key); } catch (e) {}
      });
    });
  }
})();
</script>
"""


def _slugify(text: str, seen: dict[str, int]) -> str:
    """Create a GitHub-style unique HTML anchor slug from heading text."""
    plain = re.sub(r"<[^>]+>", "", text)
    plain = html.unescape(plain).strip().lower()
    slug = re.sub(r"[^a-z0-9\s-]", "", plain)
    slug = re.sub(r"\s+", "-", slug).strip("-") or "section"
    count = seen.get(slug, 0)
    seen[slug] = count + 1
    return slug if count == 0 else f"{slug}-{count}"


def _add_heading_ids(rendered: str) -> str:
    """Inject id attributes onto h2-h4 tags."""
    seen: dict[str, int] = {}

    def repl(match: re.Match[str]) -> str:
        tag, body = match.group(1), match.group(2)
        slug = _slugify(body, seen)
        return f'<{tag} id="{slug}">{body}</{tag}>'

    return re.sub(r"<(h[2-4])>(.*?)</\1>", repl, rendered, flags=re.DOTALL)


def _convert_alerts(rendered: str) -> str:
    """Convert GitHub-style [!NOTE|TIP|IMPORTANT|WARNING|CAUTION] blockquotes to alert divs."""
    pattern = re.compile(
        r"<blockquote>\s*<p>\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*(?:<br\s*/?>)?\s*(.*?)</blockquote>",
        flags=re.DOTALL,
    )

    def repl(match: re.Match[str]) -> str:
        kind = match.group(1)
        body = match.group(2).strip()
        label, css_cls = ALERT_META[kind]
        return (
            f'<div class="alert alert-{css_cls}">'
            f'<div class="alert-title">{label}</div>'
            f"<p>{body}"
            f"</div>"
        )

    return pattern.sub(repl, rendered)


def _wrap_diagrams(rendered: str) -> str:
    """Wrap standalone image paragraphs in clickable <figure class='diagram'> blocks."""
    p_img = re.compile(r'<p>(<img\s+[^>]*src="([^"]+)"[^>]*>)</p>')

    def repl(match: re.Match[str]) -> str:
        img_tag, src = match.group(1), match.group(2)
        alt_match = re.search(r'alt="([^"]*)"', img_tag)
        alt = alt_match.group(1) if alt_match else ""
        lazy_img = img_tag[:-1] + ' loading="lazy">'
        caption = f"<figcaption>{alt} (click to open full resolution)</figcaption>" if alt else ""
        return (
            f'<figure class="diagram">'
            f'<a href="{src}" target="_blank" rel="noopener">{lazy_img}</a>'
            f"{caption}</figure>"
        )

    return p_img.sub(repl, rendered)


def _wrap_tables(rendered: str) -> str:
    """Wrap tables in horizontally scrollable containers."""
    rendered = rendered.replace("<table>", '<div class="table-wrap"><table>')
    return rendered.replace("</table>", "</table></div>")


def _replace_checkboxes(rendered: str, page_key: str) -> tuple[str, bool]:
    """Turn literal ballot-box characters in table cells into persistent interactive checkboxes."""
    idx = 0

    def repl(_: re.Match[str]) -> str:
        nonlocal idx
        idx += 1
        key = html.escape(f"{page_key}:{idx}")
        return (
            f'<input type="checkbox" class="bench-check" '
            f'data-key="{key}" aria-label="Bench check {idx}">'
        )

    updated = re.sub(r"☐", repl, rendered)
    return updated, idx > 0


def _rewrite_href(href: str, src_md: Path) -> tuple[str, bool]:
    """Rewrite relative Markdown links for GitHub Pages and external repo files.

    Returns (new_href, is_external).
    """
    if href.startswith(("http://", "https://", "mailto:", "#")):
        return href, href.startswith(("http://", "https://"))

    path_part, sep, frag = href.partition("#")
    anchor = f"#{frag}" if sep else ""
    if not path_part:
        return href, False

    resolved = (src_md.parent / path_part).resolve()
    try:
        inside_rel = resolved.relative_to(SITE_ROOT)
    except ValueError:
        # Target escapes docs/verification/ -> link directly to GitHub blob/tree on main
        try:
            repo_rel = resolved.relative_to(REPO_ROOT).as_posix()
        except ValueError:
            return href, False
        kind = "tree" if resolved.is_dir() else "blob"
        return f"{GITHUB_REPO}/{kind}/main/{repo_rel}{anchor}", True

    # Target stays inside docs/verification/
    rel_from_src_dir = os.path.relpath(resolved, src_md.parent)
    posix_rel = Path(rel_from_src_dir).as_posix()

    if resolved.is_dir():
        if not posix_rel.endswith("/"):
            posix_rel += "/"
        return f"{posix_rel}{anchor}", False

    if posix_rel.endswith("README.md"):
        base = posix_rel[: -len("README.md")]
        return f"{base or './'}{anchor}", False

    if posix_rel.endswith(".md"):
        return f"{posix_rel[:-3]}.html{anchor}", False

    # Static assets such as images/*.png stay relative
    _ = inside_rel
    return f"{posix_rel}{anchor}", False


def _rewrite_links(rendered: str, src_md: Path) -> str:
    """Rewrite all <a href="..."> attributes in rendered HTML."""
    href_re = re.compile(r'<a\s+href="([^"]+)">')

    def repl(match: re.Match[str]) -> str:
        orig = match.group(1)
        new_href, is_ext = _rewrite_href(orig, src_md)
        esc = html.escape(new_href, quote=True)
        if is_ext:
            return f'<a href="{esc}" target="_blank" rel="noopener">'
        return f'<a href="{esc}">'

    return href_re.sub(repl, rendered)


def _extract_title(md_text: str, fallback: str) -> str:
    """Extract the first level-1 Markdown heading for <title>."""
    for line in md_text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return fallback


def _discover_nav_items() -> list[tuple[str, str]]:
    """Build relative nav items (`(label, path_from_site_root)`) from docs/verification/."""
    items: list[tuple[str, str]] = [("Overview", "index.html")]
    for subdir in sorted(SITE_ROOT.iterdir()):
        if (
            not subdir.is_dir()
            or subdir.name.startswith(".")
            or subdir.name in {"_site", "__pycache__"}
        ):
            continue
        if (subdir / "README.md").is_file():
            label = NAV_LABELS.get(subdir.name, subdir.name.replace("-", " ").title())
            items.append((label, f"{subdir.name}/"))
    return items


def _render_page(src_md: Path, rel_out_html: Path, nav_items: list[tuple[str, str]]) -> str:
    """Render a single Markdown document into a complete HTML page."""
    raw = src_md.read_text(encoding="utf-8")
    md = MarkdownIt("commonmark").enable(["table", "strikethrough"])
    body = md.render(raw)
    body = _convert_alerts(body)
    body = _add_heading_ids(body)
    body = _rewrite_links(body, src_md)
    body = _wrap_diagrams(body)
    body = _wrap_tables(body)
    page_key = rel_out_html.as_posix()
    body, has_checks = _replace_checkboxes(body, page_key)

    if has_checks:
        body += (
            '<div class="checklist-bar">'
            '<button type="button" class="reset-btn" id="reset-checklist-btn">'
            "Reset bench checklist</button></div>"
        )

    depth = len(rel_out_html.parent.parts)
    root_prefix = "./" if depth == 0 else "../" * depth
    current_dir_href = (
        "index.html"
        if rel_out_html.as_posix() == "index.html"
        else f"{rel_out_html.parent.as_posix()}/"
    )

    nav_links: list[str] = []
    for label, target in nav_items:
        href = posixpath.normpath(f"{root_prefix}{target}")
        if target.endswith("/") and not href.endswith("/"):
            href += "/"
        if target == "index.html" and depth > 0:
            href = root_prefix
        active = ' class="active"' if target == current_dir_href else ""
        nav_links.append(
            f'<a href="{html.escape(href, quote=True)}"{active}>{html.escape(label)}</a>'
        )

    nav_links.append(
        f'<a href="{GITHUB_REPO}" target="_blank" rel="noopener">GitHub Repo &#8599;</a>'
    )

    page_title = _extract_title(raw, "Konstruct-8 Modules · Verification")
    brand_href = "./" if depth == 0 else root_prefix

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(page_title)} · Konstruct-8 Modules · Verification</title>
  <style>
{CSS}  </style>
</head>
<body>
  <header class="topbar">
    <div class="topbar-inner">
      <a class="brand" href="{html.escape(brand_href, quote=True)}">
        Konstruct-8 Modules <span>· Verification</span>
      </a>
      <nav class="nav" aria-label="Verification sections">
        {"".join(nav_links)}
      </nav>
    </div>
  </header>
  <main class="container">
    <article class="doc-card">
{body}
    </article>
  </main>
  <footer>
    Generated from <code>docs/verification/</code> ·
    <a href="{GITHUB_REPO}" target="_blank" rel="noopener">domesticmouse/konstruct-8-modules</a>
  </footer>
  {CHECKLIST_JS if has_checks else ""}
</body>
</html>
"""


def build_site(out_dir: Path) -> None:
    """Build the complete static verification site into `out_dir`."""
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / ".nojekyll").write_text("", encoding="utf-8")

    nav_items = _discover_nav_items()
    skip_dirs = {"_site", "__pycache__"}
    skip_suffixes = {".py", ".pyc", ".json"}

    md_count = 0
    asset_count = 0

    for root, dirs, files in os.walk(SITE_ROOT):
        dirs[:] = sorted(d for d in dirs if d not in skip_dirs and not d.startswith("."))
        root_path = Path(root)
        rel_dir = root_path.relative_to(SITE_ROOT)

        for fname in sorted(files):
            if fname.startswith(".") or Path(fname).suffix in skip_suffixes:
                continue
            src = root_path / fname

            if fname.endswith(".md"):
                out_name = "index.html" if fname == "README.md" else f"{Path(fname).stem}.html"
                rel_out = rel_dir / out_name
                dest = out_dir / rel_out
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(_render_page(src, rel_out, nav_items), encoding="utf-8")
                md_count += 1
            else:
                dest = out_dir / rel_dir / fname
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dest)
                asset_count += 1

    print(f"Built {md_count} HTML page(s) and copied {asset_count} asset(s) into {out_dir}")


def main() -> None:
    """CLI entrypoint."""
    parser = argparse.ArgumentParser(description="Build docs/verification static site.")
    parser.add_argument(
        "--out",
        type=Path,
        default=REPO_ROOT / "_site",
        help="Output directory (default: <repo_root>/_site)",
    )
    args = parser.parse_args()
    build_site(args.out.resolve())


if __name__ == "__main__":
    main()

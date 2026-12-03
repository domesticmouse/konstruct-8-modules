# Visual Assets, `stages.json` Schema & Audit Rules

## 1. Targeted KiCad Stage SVGs (`stages.json` Schema)

`scripts/export_stage_svgs.py` reads a JSON file describing the full export and each stage crop:

```json
{
  "full_filename": "kick_drum_full.svg",
  "stages": [
    {
      "filename": "stage0_power_decoupling.svg",
      "x0": 17.78,
      "y0": 160.02,
      "x1": 154.94,
      "y1": 276.86,
      "pad": 3.5,
      "boxes": [
        {
          "x": 19.0,
          "y": 178.5,
          "w": 88.0,
          "h": 61.0,
          "stroke": "#64748B",
          "fill": "#94A3B8",
          "fill_opacity": 0.14
        }
      ],
      "pills": [
        {
          "x": 20.0,
          "y": 167.5,
          "w": 68.0,
          "h": 8.8,
          "lines": [
            "OMIT ON BREADBOARD (J_PWR, VD1/2, R14/15, C3/4)",
            "Use Erica Synths Labor +-12V & GND rails directly"
          ],
          "stroke": "#64748B",
          "fill": "#F1F5F9",
          "text_color": "#334155"
        }
      ]
    }
  ]
}
```

### Overlay Color Semantics

| Meaning | `stroke` | `fill` | `text_color` |
| --- | --- | --- | --- |
| **Omitted on Breadboard** (`J_PWR`, `BAT54S`) | `#64748B` | `#94A3B8` (box) / `#F1F5F9` (pill) | `#334155` |
| **Stage 5 Optional / Audit** (`VD13–15`, `D_TRIG`) | `#BE123C` | `#FB7185` (box) / `#FFF1F2` (pill) | `#881337` |
| **Wire / Labor Bench Hookup** | `#15803D` | `#22C55E` (box) / `#F0FDF4` (pill) | `#14532D` |
| **Rebuild Fix Callout** (e.g., flipped `TONE`) | `#C2410C` | `#FFF7ED` (pill) | `#7C2D12` |
| **Stage Note** (Stage 1 blue / Stage 3 teal) | `#1D4ED8` / `#0F766E` | `#EFF6FF` / `#F0FDFA` | `#1E3A8A` / `#134E4A` |

### macOS `qlmanage` Square-Crop Gotcha

`qlmanage -t -s 1600` crops non-square SVGs to `1:1` unless given a square `viewBox`. Pass `--preview-dir /tmp/<module>_sch_preview` to `export_stage_svgs.py` so it writes square-padded `1600×1600` wrappers into `/tmp/<module>_sch_preview/src/`. Then run:

```bash
/usr/bin/qlmanage -t -s 1600 -o /tmp/<module>_sch_preview /tmp/<module>_sch_preview/src/*.svg
```

*(Run `qlmanage` with `BypassSandbox: true` on macOS, then inspect **every** `*.svg.png` via `read_file`.)*

## 2. Matplotlib 200-DPI Workbench Diagrams (`01`–`06`)

Always invoke with `MPLCONFIGDIR=/tmp/matplotlib .venv/bin/python docs/verification/<module>/generate_diagrams.py`. Match the Kick Drum palette (`#0F172A` header, `#FAFBFD` canvas, `#1D4ED8` Stage 1, `#7C3AED` Stage 2, `#0F766E` Stage 3, `#C2410C` Stage 4, `#BE123C` Stage 5, `#15803D` Labor, `#94A3B8` Omitted) and inspect all 6 PNGs via `read_file` to verify zero overlapping labels, legend collisions, or clipped text.

## 3. Local `_site/` Verification Snippet

After running `.venv/bin/python docs/verification/build_site.py --out _site`, verify all pages and assets:

```bash
.venv/bin/python -c "
import pathlib, re
site = pathlib.Path('_site')
assert (site / '.nojekyll').exists()
for html_file in sorted(site.rglob('*.html')):
    text = html_file.read_text()
    for m in ['[!NOTE]', '[!TIP]', '[!IMPORTANT]', '[!WARNING]', '[!CAUTION]']:
        assert m not in text, f'Unconverted {m} in {html_file}'
    refs = re.findall(r'href=\"([^\"]+)\"', text) + re.findall(r'src=\"([^\"]+)\"', text)
    for r in refs:
        assert not r.startswith('/'), f'Root-absolute {r} in {html_file}'
        if r.startswith(('http://', 'https://', '#')):
            continue
        assert (html_file.parent / r.split('#')[0]).resolve().exists(), f'Missing {r} in {html_file}'
print('All _site checks passed!')
"
```

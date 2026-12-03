---
name: breadboard-verification
description: >-
  Create incremental breadboard verification plans, supporting Matplotlib diagrams,
  targeted KiCad stage SVGs, and GitHub Pages verification docs for Konstruct-8 modules
  (Erica Synths EDU Labor bring-up, pot wiring verification, pre-fab audit A/B tests).
  Use when creating or updating a breadboard verification guide under docs/verification/.
---

# Breadboard Verification Plan

Build an incremental breadboard verification guide under `docs/verification/<module>/` paired with targeted KiCad stage SVGs and 200-DPI workbench diagrams. Use `docs/verification/kick-drum/` as the canonical reference example.

## Step 1: Audit Primary Sources & Lock Scope

Read `GLOSSARY.md`, `shared/circuits/<module>.py`, `modules/<module>/kicad/<module>.net`, `modules/<module>/schematic.py`, `docs/specs/<module>.md`, and the module's section in `docs/research/standalone-modules-vs-reference-schematics.md` (or `combined-unit-vs-reference-schematics.md`).

1. Partition components into **Core Breadboard (Stages 0–4)**, **Omitted Nice-to-Haves** (Eurorack power header/Schottkys/10 Ω series resistors, `BAT54S` rail clamps), and **Stage 5 Pre-Fab Audit Experiments** (Category 2 findings such as LED loading or `V_EBO` protection).
2. Verify every IC pin, BJT pinout, and potentiometer `1=CCW / 2=W / 3=CW` connection against `.net` and its KiCad footprint (`pot_9mm` vs `pot_9mm_trimmer`).
3. Map inputs, triggers, CVs, and audio monitoring to the **Erica Synths mki x es.EDU Labor** (`±12V/GND`, `OSC` LFO square, `EG`, `CV`, `AMP/OUT`, 16-slot interface + overflow breadboard).

- **Done when**: Every net, IC pin, pot rotation direction, THT substitution, and Stage 5 experiment is verified against `.net` with zero assumptions.

## Step 2: Export & Visually Audit Targeted KiCad Stage SVGs

Consult [visual-audit.md](./references/visual-audit.md) for the `stages.json` schema and overlay colors.

1. Extract exact `section_box` coordinates from `modules/<module>/schematic.py` and write `docs/verification/<module>/stages.json` with non-overlapping highlight boxes and bench callout pills.
2. Run [export_stage_svgs.py](./scripts/export_stage_svgs.py):
   ```bash
   .venv/bin/python .agents/skills/breadboard-verification/scripts/export_stage_svgs.py \
     --sch modules/<module>/kicad/<module>.kicad_sch \
     --config docs/verification/<module>/stages.json \
     --out docs/verification/<module>/schematics \
     --preview-dir /tmp/<module>_sch_preview
   ```
3. Render uncropped PNG thumbnails via `/usr/bin/qlmanage -t -s 1600 -o /tmp/<module>_sch_preview /tmp/<module>_sch_preview/src/*.svg` (`BypassSandbox: true`) and inspect **every** PNG with `read_file`. Adjust `stages.json` coordinates until zero overlays clip symbols, wires, or labels.

- **Done when**: Full A3 SVG + all stage SVGs pass visual inspection via `read_file` with zero overlaps or clipped borders.

## Step 3: Generate & Visually Audit Supporting Diagrams

Consult [visual-audit.md](./references/visual-audit.md) and `docs/verification/kick-drum/generate_diagrams.py` to create `docs/verification/<module>/generate_diagrams.py` producing 6 crisp 200-DPI PNGs in `docs/verification/<module>/images/`:

- `01_verification_roadmap_and_signal_flow.png`
- `02_component_pinouts_card.png`
- `03_potentiometer_wiring_guide.png`
- `04_labor_breadboard_floorplan.png`
- `05_stage_by_stage_schematics.png`
- `06_expected_waveforms_and_audit_ab.png` (computed from the circuit's actual RC/gain/clip equations)

Run with `MPLCONFIGDIR=/tmp/matplotlib .venv/bin/python docs/verification/<module>/generate_diagrams.py` and inspect **all 6 PNGs** with `read_file`, fixing any text collisions or clipped boxes.

- **Done when**: All 6 PNGs are generated cleanly and visually verified via `read_file`.

## Step 4: Write the Guide & Update the Verification Index

Follow [guide-template.md](./references/guide-template.md) to write `docs/verification/<module>/README.md`:

- Link `schematics/<module>_full.svg` near the top.
- Embed `images/01`–`06` and embed each targeted `schematics/stage*.svg` inline inside its corresponding build stage (`Stage 0`..`Stage 5A`).
- Include exact DMM pre-wiring checks, breadboard THT substitutions, pinout warnings, troubleshooting table, and a fillable `☐` Bench Sign-Off Checklist.
- Update the module row in `docs/verification/README.md` to link `<module>/README.md`.

- **Done when**: All 7 sections, tables, relative image/SVG embeds, and source links are complete and verified.

## Step 5: Lint, Build Pages Locally & Verify Links

1. Run `.venv/bin/ruff format`, `.venv/bin/ruff check`, and `.venv/bin/ruff format --check` on `docs/verification/<module>/generate_diagrams.py` (and any new `.py` scripts).
2. Run `.venv/bin/python docs/verification/build_site.py --out _site` and confirm every generated HTML page, alert box, interactive `bench-check`, SVG, PNG, and relative/GitHub link in `_site/` resolves with 0 errors.
3. Remove `_site/` and `/tmp/<module>_sch_preview`. Commit and push only if the user asks to publish to GitHub Pages.

- **Done when**: Ruff passes with 0 errors, `_site/` validates cleanly with 0 broken links, and temporary build/preview directories are removed.

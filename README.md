# Konstruct-8 Rebuild

Rebuilding the [MKI](https://www.youtube.com/@MoritzKlein0)
[Konstruct-8](https://www.ericasynths.lv/edu-diy-drum-system-konstrukt-8/) Eurorack drum voices and mixer using SKiDL, KiCad 10, and JLCPCB-ready SMT + THT layouts.

## Modules

| Module | HP | Manual | Reference Schematic | Circuit Description | Rebuild Schematic | Board / Production |
| --- | --- | --- | --- | --- | --- | --- |
| [EDU DIY Kick Drum](https://www.ericasynths.lv/edu-diy-kick-drum-2714/) | 10 HP | [Manual](manuals/KICKDRUM_MANUAL_5wVQsEK.pdf) | [Schematic (v2.0)](schematics/kick-drum.pdf) | [Circuit Description](schematics/kick-drum.md) | [PDF](modules/kick-drum/kicad/kick_drum.pdf) | [Module](modules/kick-drum/) · [Production](modules/kick-drum/production/) |
| [EDU DIY Snare Drum](https://www.ericasynths.lv/edu-diy-snare-drum-2984/) | 10 HP | [Manual](manuals/snare.pdf) | [Schematic (v2.1)](schematics/snare-drum.pdf) | [Circuit Description](schematics/snare-drum.md) | [PDF](modules/snare-drum/kicad/snare_drum.pdf) | [Module](modules/snare-drum/) · [Production](modules/snare-drum/production/) |
| [EDU DIY Hi-Hat](https://www.ericasynths.lv/edu-diy-hi-hat-2845/) | 8 HP | [Manual](manuals/HIHAT_MANUAL_1.pdf) | [Schematic (v2.1)](schematics/hi-hat.pdf) | [Circuit Description](schematics/hi-hat.md) | [PDF](modules/hi-hat/kicad/hi_hat.pdf) | [Module](modules/hi-hat/) · [Production](modules/hi-hat/production/) |
| [EDU DIY FM Drum](https://www.ericasynths.lv/edu-diy-fm-drum-3458/) | 16 HP | [Manual](manuals/FM_DRUM_MANUAL_v2.pdf) | [Schematic (v2.0)](schematics/fm-drum.pdf) | [Circuit Description](schematics/fm-drum.md) | [PDF](modules/fm-drum/kicad/fm_drum.pdf) | [Module](modules/fm-drum/) · [Production](modules/fm-drum/production/) |
| [EDU DIY Output Mixer 2](https://www.ericasynths.lv/edu-diy-drum-mixer-3695/) | 12 HP | [Manual](manuals/OUTPUT_MIXER2_MANUAL_v2.pdf) | [Schematic (v1.0)](schematics/output-mixer-2.pdf) | [Circuit Description](schematics/output-mixer-2.md) | [PDF](modules/output-mixer-2/kicad/output_mixer_2.pdf) | [Module](modules/output-mixer-2/) · [Production](modules/output-mixer-2/production/) |
| Combined Unit | 54 HP | — | — | — | [PDF](modules/combined-unit/kicad/combined_unit.pdf) | [Module](modules/combined-unit/) · [Production](modules/combined-unit/production/) |

## Building with Make

### Prerequisites

- **KiCad 10** (`KICAD_CLI` and `KICAD_PYTHON` default to `/Applications/KiCad/KiCad.app/...` on macOS and can be overridden on the `make` command line).
- **Python virtualenv** at `.venv/` (with `skidl`, analyzer, and Pillow dependencies; overridable via `VENV_PYTHON`).

### Common Commands

Run from the repository root (`Makefile` recurses across all modules in `BOARDS`):

- `make` (or `make all`): Rebuild any stale circuit netlists/BOMs, schematics/PDFs, routed PCBs, JLCPCB production packages, and analysis artifacts across all 6 boards.
- `make circuit`: Regenerate `.net` netlists, XML BOMs, and JLCPCB BOM CSVs from each board's `circuit.py`.
- `make schematic`: Regenerate `.kicad_sch` files and `.pdf` schematic exports.
- `make pcb`: Run Stage 1/2 PCB placement, routing, zone fills, and silkscreen application.
- `make production`: Export JLCPCB Gerbers, Excellon drills, zip archives, BOMs, and BOM-filtered CPLs into each module's `production/` directory.
- `make analysis`: Run ERC, DRC, CPL export check, schematic/PCB/Gerber/cross/thermal analyzers, and full-board PNG previews into each module's `analysis/` directory.
- `make check`: Run strict KiCad DRC (`--exit-code-violations`) and `layout.py --check-silk` across all boards.
- `make clean-analysis` / `make clean-production` / `make clean`: Remove generated analysis, production, or all build artifacts while preserving curated source files (`*.py`, `placement.json`, `silk_layout.json`, `kicad/*.kicad_pro`, `kicad/datasheets/`, `production/tayda_tht_bom.md`, `analysis/manifest.json`, and `analysis/*_review.md`).
- `make help`: Print all root targets and variables.

### Per-Board Targets

- `make <board>`: Run `all` for a single board (e.g. `make fm-drum`, `make combined-unit`).
- `make <target>-<board>`: Run a specific stage for one board (e.g. `make analysis-hi-hat`, `make check-kick-drum`).
- `make BOARDS="fm-drum hi-hat" <target>`: Restrict a recursive target to a subset of boards.
- `make -C modules/<board> place` / `make -C modules/<board> silk`: Run `--place-only` or `--silk-only` inside a module directory (`make -C modules/<board> help` lists all module targets).

## Repository Layout

- `Makefile`: Root recursive build orchestrator across all 6 boards.
- [shared/](shared/): Reusable SKiDL circuit blocks (`circuits/`), PCB placement/routing/production modules (`layout/`), custom footprints (`footprints/`), and shared build rules ([module.mk](shared/module.mk)).
- [modules/](modules/): Per-board sources, KiCad projects, production packages, and analysis outputs.
- [manuals/](manuals/) & [schematics/](schematics/): Original Erica Synths × Moritz Klein manuals, reference schematics, and rebuild circuit descriptions.
- [docs/](docs/): Project documentation, standards, and ADRs.

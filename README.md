# Konstruct-8 Modules

An open-source, code-generated Eurorack hardware rebuild of the [Moritz Klein](https://www.youtube.com/@MoritzKlein0) × [Erica Synths](https://www.ericasynths.lv/edu-diy-drum-system-konstrukt-8/) **EDU DIY Konstruct-8** analog drum **Voices** (Kick Drum, Snare Drum, Hi-Hat, FM Drum), **Output Mixer 2**, and **Drum Sequencer**. Built programmatically in Python (SKiDL + KiCad 10 `pcbnew`) for single-sided JLCPCB SMT assembly (`B.Cu`) paired with off-the-shelf Tayda Electronics THT panel hardware (`F.Cu`), available both as **six Standalone modules (`90 HP` total: `56 HP` Voices + Mixer and `34 HP` Sequencer)** and as a **single 54 HP semi-modular Combined unit** (Voices + Mixer).

[Status](#project-status) · [Modules](#modules) · [What Changed](#what-changed-vs-the-original-kits) · [Ordering & Building](#ordering--building-overview) · [Verification](docs/verification/README.md) · [Rebuilding from Source](#rebuilding-from-source) · [Repository Layout](#repository-layout) · [Credits & License](#credits--license)

---

![Konstruct-8 54 HP Combined unit front-panel concept sketch (cockpit style with mechanical keepouts)](modules/combined-unit/prototype_sketches/cockpit/preview_keepouts.png)

*Concept sketch (`cockpit` style with mechanical keepout overlays) for the 54 HP Combined unit front panel — also explore the clean [`cockpit`](modules/combined-unit/prototype_sketches/cockpit/preview_clean.png), [`hybrid`](modules/combined-unit/prototype_sketches/hybrid/preview_clean.png), and [`hud`](modules/combined-unit/prototype_sketches/hud/preview_clean.png) concept variants.*

<table>
  <tr>
    <td width="50%" align="center">
      <a href="modules/combined-unit/analysis/routed_top.png">
        <img src="modules/combined-unit/analysis/routed_top.png" alt="Combined unit PCB top view (F.Cu)" />
      </a>
      <br />
      <sub><em>Combined unit PCB — Top (<code>F.Cu</code> panel controls, 73 panel elements)</em></sub>
    </td>
    <td width="50%" align="center">
      <a href="modules/combined-unit/analysis/routed_bottom.png">
        <img src="modules/combined-unit/analysis/routed_bottom.png" alt="Combined unit PCB bottom view (B.Cu)" />
      </a>
      <br />
      <sub><em>Combined unit PCB — Bottom (<code>B.Cu</code> single-sided SMT)</em></sub>
    </td>
  </tr>
</table>

---

## Project Status

> [!WARNING]
> **Pre-fabrication work in progress — do not order PCBs yet.** The boards have not been fabricated or bench-tested, and open electrical audit findings must be resolved before ordering prototypes.

- **Done**: All 6 Voice/Mixer boards compile from Python sources to KiCad 10 schematics and PDFs, routed PCBs (`0` KiCad DRC violations across all 6 boards), JLCPCB Gerber/BOM/CPL production archives, live-verified Tayda Electronics THT BOMs, and stage-by-stage Erica Synths Labor [breadboard verification guides](docs/verification/README.md) (published via GitHub Pages). The **34 HP Drum Sequencer** has a locked [Design spec](docs/specs/drum-sequencer.md) and compiles from SKiDL to Main Board + Cherry MX Riser netlists, KiCad 10 schematics, PDFs, and a 3-Extended-IC JLCPCB SMT BOM (`0` ERC errors).
- **Open before fabrication**: Exhaustive schematic audits ([Standalone audit](docs/research/standalone-modules-vs-reference-schematics.md) and [Combined unit audit](docs/research/combined-unit-vs-reference-schematics.md)) identified open analog/electrical issues — including missing BJT reverse-`V_EBO` protection across Voices and the shared `ACC` cascade, as well as `TRIG_PULSE` capacitive loading from LED pulse stretchers — that are being resolved before prototype fabrication.
- **Not yet done**: Drum Sequencer PCB layout (`layout.py`) and production exports, physical PCB fabrication, hardware bench bring-up/verification, and finalized production front-panel Gerbers (currently only 54 HP concept sketches exist in [`modules/combined-unit/prototype_sketches/`](modules/combined-unit/prototype_sketches/)).

Follow ongoing design fixes and bring-up progress in [GitHub Issues](https://github.com/domesticmouse/konstruct-8-modules/issues).

---

## Modules

This repository supports two ways to build the system:

- **Six Standalone modules** (`10 + 10 + 8 + 16 + 12 = 56 HP` Voices + Mixer, plus **`34 HP` Drum Sequencer** = `90 HP` total, 2-layer sandwich PCBs) — build only the individual **Voices**, **Mixer**, or **Sequencer** you want.
- **Combined unit** (`54 HP`, 4-layer monolithic `270 × 108 mm` PCB) — integrates all four **Voices** and **Output Mixer 2** with all 73 panel controls preserved, non-breaking `Voice OUT` jacks normalled into `Mixer IN 1–4`, and a left-to-right cascaded `ACC` bus.

<table>
  <tr>
    <td width="18%" align="center">
      <a href="modules/kick-drum/">
        <img src="modules/kick-drum/analysis/routed_top.png" alt="Kick Drum 10 HP routed PCB top" />
      </a>
      <br />
      <sub><a href="modules/kick-drum/">Kick Drum</a> (10 HP)</sub>
    </td>
    <td width="18%" align="center">
      <a href="modules/snare-drum/">
        <img src="modules/snare-drum/analysis/routed_top.png" alt="Snare Drum 10 HP routed PCB top" />
      </a>
      <br />
      <sub><a href="modules/snare-drum/">Snare Drum</a> (10 HP)</sub>
    </td>
    <td width="15%" align="center">
      <a href="modules/hi-hat/">
        <img src="modules/hi-hat/analysis/routed_top.png" alt="Hi-Hat 8 HP routed PCB top" />
      </a>
      <br />
      <sub><a href="modules/hi-hat/">Hi-Hat</a> (8 HP)</sub>
    </td>
    <td width="28%" align="center">
      <a href="modules/fm-drum/">
        <img src="modules/fm-drum/analysis/routed_top.png" alt="FM Drum 16 HP routed PCB top" />
      </a>
      <br />
      <sub><a href="modules/fm-drum/">FM Drum</a> (16 HP)</sub>
    </td>
    <td width="21%" align="center">
      <a href="modules/output-mixer-2/">
        <img src="modules/output-mixer-2/analysis/routed_top.png" alt="Output Mixer 2 12 HP routed PCB top" />
      </a>
      <br />
      <sub><a href="modules/output-mixer-2/">Output Mixer 2</a> (12 HP)</sub>
    </td>
  </tr>
</table>

| Module | Width / Layers | Highlights | Docs & Schematic | Production |
| --- | --- | --- | --- | --- |
| [EDU DIY Kick Drum](https://www.ericasynths.lv/edu-diy-kick-drum-2714/) | 10&nbsp;HP<br>2&nbsp;Layer | Bridged-T kick, `SWEEP` toggle (`SHORT`/`LONG`), CW-bright `TONE`, soft-clip drive, manual `TRIG` | [Spec](docs/specs/kick-drum.md) · [Ref Notes](schematics/kick-drum.md) · [PDF](modules/kick-drum/kicad/kick_drum.pdf) | [Module](modules/kick-drum/) · [JLCPCB](modules/kick-drum/production/) · [Tayda BOM](modules/kick-drum/production/tayda_tht_bom.md) |
| [EDU DIY Snare Drum](https://www.ericasynths.lv/edu-diy-snare-drum-2984/) | 10&nbsp;HP<br>2&nbsp;Layer | Bridged-T body + avalanche white noise (`TO-92` fallback), Sallen-Key HPF, snappy VCA | [Spec](docs/specs/snare-drum.md) · [Ref Notes](schematics/snare-drum.md) · [PDF](modules/snare-drum/kicad/snare_drum.pdf) | [Module](modules/snare-drum/) · [JLCPCB](modules/snare-drum/production/) · [Tayda BOM](modules/snare-drum/production/tayda_tht_bom.md) |
| [EDU DIY Hi-Hat](https://www.ericasynths.lv/edu-diy-hi-hat-2845/) | 8&nbsp;HP<br>2&nbsp;Layer | 6-oscillator `CD40106BM` metallic cluster, variable-`VDD` pitch/CV, resonant BPF + HPF | [Spec](docs/specs/hi-hat.md) · [Ref Notes](schematics/hi-hat.md) · [PDF](modules/hi-hat/kicad/hi_hat.pdf) | [Module](modules/hi-hat/) · [JLCPCB](modules/hi-hat/production/) · [Tayda BOM](modules/hi-hat/production/tayda_tht_bom.md) |
| [EDU DIY FM Drum](https://www.ericasynths.lv/edu-diy-fm-drum-3458/) | 16&nbsp;HP<br>2&nbsp;Layer | Hard-synced dual triangle VCOs, diode sine shaper, XOR ring mod, bipolar-nulled VCA | [Spec](docs/specs/fm-drum.md) · [Ref Notes](schematics/fm-drum.md) · [PDF](modules/fm-drum/kicad/fm_drum.pdf) | [Module](modules/fm-drum/) · [JLCPCB](modules/fm-drum/production/) · [Tayda BOM](modules/fm-drum/production/tayda_tht_bom.md) |
| [EDU DIY Output Mixer 2](https://www.ericasynths.lv/edu-diy-drum-mixer-3695/) | 12&nbsp;HP<br>2&nbsp;Layer | 4-ch summing, pre-fader Aux Send/Return, diode Drive, Insert FX, `OPA1688` phones + Line TRS | [Spec](docs/specs/output-mixer-2.md) · [Ref Notes](schematics/output-mixer-2.md) · [PDF](modules/output-mixer-2/kicad/output_mixer_2.pdf) | [Module](modules/output-mixer-2/) · [JLCPCB](modules/output-mixer-2/production/) · [Tayda BOM](modules/output-mixer-2/production/tayda_tht_bom.md) |
| **EDU DIY Drum Sequencer** | 34&nbsp;HP<br>2&nbsp;Layer<br>*(+ MX Riser)* | Pure CMOS 4-Track 16-bit shift-register sequencer (`8× CD4015BM`, `CD4520BM`, `4× TL074H`), `BAR OUT`, divider-only `RESET IN`, 2× syncable LFOs, 5× Cherry MX keys | [Spec](docs/specs/drum-sequencer.md) · [Ref Notes](schematics/drum-sequencer.md) · [PDF](modules/drum-sequencer/kicad/drum_sequencer.pdf) · [Riser PDF](modules/drum-sequencer/kicad_riser/drum_sequencer_riser.pdf) | [Module](modules/drum-sequencer/) · *(PCB layout in progress)* |
| **Combined Unit** | 54&nbsp;HP<br>4&nbsp;Layer | All 4 Voices + Mixer on one `270 × 108 mm` board; normalled `OUT→IN`, cascaded `ACC`, 6-branch star power | [Spec](docs/specs/combined-unit.md) · [PDF](modules/combined-unit/kicad/combined_unit.pdf) · [Panel Concepts](modules/combined-unit/prototype_sketches/) | [Module](modules/combined-unit/) · [JLCPCB](modules/combined-unit/production/) · [Tayda BOM](modules/combined-unit/production/tayda_tht_bom.md) |

> Official Erica Synths manuals and **Reference schematic** PDFs are available on each linked product page (and are intentionally gitignored locally under `manuals/` and `schematics/*.pdf`).

---

## What Changed vs. the Original Kits

Every board preserves the core analog synthesis and summing topologies of the **Reference schematics** while modernizing assembly, protection, and playability:

- **Single-sided SMT + THT sandwich**: Populates passives and semiconductors on `B.Cu` for JLCPCB PCBA (`0603` 1% resistors, `C0G`/`NP0` audio/filter/timing capacitors, `TL074H` op-amps, and explicit `B`-bin `BC848B`/`BC858B` transistors), leaving only panel controls, `35 V` radial bulk electrolytics, WIMA MKS2 film caps, and the power header for manual THT soldering.
- **Hardened power & I/O**: Adds keyed, shrouded `2×5` power headers with a prominent `-12V / RED STRIPE` silkscreen callout, Schottky reverse-polarity protection (`B5819W` / `SS34`), `35 V` bulk reservoirs, `BAT54S` dual-rail CV/Accent clamping, and `+12V` normalling on `ACC` inputs.
- **Playability & bench ergonomics**: Adds manual `TRIG` pushbuttons and `3 mm` `TRIG` LEDs on every **Voice**, a bipolar Red/Green `SIG` LED and `OPA1688IDR` headphone driver on Output Mixer 2, a Kick `SWEEP` toggle and CW-bright `TONE` taper, rear `B.Cu` `RH-5001` test-point footprints (DNP), and a `TO-92` `BC548B` avalanche-noise fallback footprint on Snare (`VT2_THT`).
- **34 HP Drum Sequencer Option 3 upgrades**: Cascades the unused `CD4520BM` half (`DA4B`) for a buffered `BAR OUT` (`/16`) panel jack plus rear `/32` and `/64` test points, adds a divider-only rising-edge `RESET IN` jack (preserves **Track** patterns), scales op-amps to `4× TL074H` with zero unused sections (`LFO 1/2` and all 4 clock/divider outputs buffered), optimizes the `B.Cu` SMT BOM to strictly 3 Extended ICs (`$9` feeder fees), fixes the Dailywell `2MD6` Type 1 `LENGTH` jumper wiring, and mounts all 5 Cherry MX keys on a bare 2-layer THT riser daughterboard for standard `14.0 × 14.0 mm` panel snap-in cutouts.
- **Semi-modular 54 HP Combined unit**: Reclaims inter-module margins to fit all 73 panel controls into `54 HP`, adding non-breaking `Voice OUT` jacks normalled into `Mixer IN 1–4`, a left-to-right cascaded `ACC` bus, and 6 star-filtered rail domains (`±12V_KICK`, `±12V_SNARE`, `±12V_HHAT`, `±12V_FM`, `±12V_MIX`, `±12V_HP`).
- **Reproducible code-first pipeline**: Schematics, PCB placement, routing, silkscreens, Gerbers, and BOMs are generated from Python (`circuit.py`, `schematic.py`, `layout.py`) and verified with KiCad ERC/DRC and automated hardware analyzers.

For full engineering rules and circuit-level diffs, see [Shared Module Standards](docs/standards/shared-module-standards.md), the [Standalone Audit](docs/research/standalone-modules-vs-reference-schematics.md), and the [Combined Unit Audit](docs/research/combined-unit-vs-reference-schematics.md).

---

## Ordering & Building (Overview)

> Reminder: wait until the open [audit findings](#project-status) are closed before sending boards to fabrication.

1. **JLCPCB (PCB + `B.Cu` SMT assembly)**: Upload `*_gerbers.zip`, `*_jlcpcb_bom.csv`, and `*_jlcpcb_cpl.csv` from `modules/<board>/production/` (2-layer for Standalone modules; 4-layer for the Combined unit).
2. **Tayda Electronics (Manual THT & panel hardware)**: Order the consolidated SKUs in each module's `production/tayda_tht_bom.md` (Alpha 9 mm pots or tall trimmers, QingPu 3.5 mm jacks + nuts, Dailywell toggles, `TS-1112F` tact switches + red caps, 3 mm LEDs, WIMA MKS2 film caps, 35 V radial electrolytics, shrouded `2×5` power header, plus non-BOM knobs, standoffs, ribbon cable, and M3 rack screws).
3. **Front Panel**: Production panel Gerbers are not yet finalized; 54 HP front-panel concept artwork and SVG specifications live in [`modules/combined-unit/prototype_sketches/`](modules/combined-unit/prototype_sketches/).

---

## Rebuilding from Source

### Prerequisites

- **KiCad 10** (`KICAD_CLI` and `KICAD_PYTHON` auto-detect macOS `/Applications/KiCad/KiCad.app/...` or fall back to `kicad-cli`/`python3` on `PATH` and standard Linux/Windows locations, and can be overridden via environment variables or `make` arguments alongside `KICAD10_SYMBOL_DIR`/`KICAD10_FOOTPRINT_DIR`).
- **Python 3.14+ virtualenv** at `.venv/` (with `skidl`, analyzer, and Pillow dependencies; overridable via `VENV_PYTHON`).
- **Vendored skill toolchains** under `.agents/skills/` (pinned in [`skills-lock.json`](skills-lock.json)) provide the schematic builder (`kicad-schematic-layout`), schematic/PCB/Gerber/thermal analyzers (`kicad`), silkscreen renderer/inspector (`kicad-silkscreen-markup`), JLCPCB BOM/CPL translator (`bom`), and verification SVG exporter (`breadboard-verification`), overridable via [`shared/module.mk`](shared/module.mk).

### Common Commands

> [!WARNING]
> **Hand-tuned traces on the Drum Sequencer main board and Kick Drum:** [`modules/drum-sequencer/kicad/drum_sequencer.kicad_pcb`](modules/drum-sequencer/kicad/drum_sequencer.kicad_pcb) and [`modules/kick-drum/kicad/kick_drum.kicad_pcb`](modules/kick-drum/kicad/kick_drum.kicad_pcb) have hand-tuned traces and teardrops edited directly in KiCad. Re-making either PCB (`make`, `make pcb`, `make <board>`, `make pcb-<board>`, `make clean`, or running `layout.py`) will regenerate the board from scratch and **lose all hand-tuned traces**. Silkscreen label edits are preserved in each module's `silk_layout.json` ([`drum-sequencer`](modules/drum-sequencer/silk_layout.json), [`kick-drum`](modules/kick-drum/silk_layout.json)), and read-only/export targets (`layout.py --export-production`, `layout.py --check-silk`, or `make production-<board>` / `make analysis-<board>` / `make check-<board>` when the `.kicad_pcb` is not stale) are safe to run as long as the `.kicad_pcb` is not rebuilt.

Run from the repository root ([`Makefile`](Makefile) recurses across all modules in `BOARDS`):

- `make` (or `make all`): Rebuild any stale circuit netlists/BOMs, schematics/PDFs, routed PCBs, JLCPCB production packages, analysis artifacts, and verification SVGs/diagrams across all 7 boards.
- `make circuit`: Regenerate `.net` netlists, XML BOMs, and JLCPCB BOM CSVs from each board's `circuit.py`.
- `make schematic`: Regenerate `.kicad_sch` files and `.pdf` schematic exports.
- `make pcb`: Run Stage 1/2 PCB placement, routing, zone fills, and silkscreen application.
- `make production`: Export JLCPCB Gerbers, Excellon drills, zip archives, BOMs, and BOM-filtered CPLs into each module's `production/` directory.
- `make analysis`: Run ERC, DRC, CPL export check, schematic/PCB/Gerber/cross/thermal analyzers, and full-board PNG previews into each module's `analysis/` directory.
- `make verification`: Regenerate targeted KiCad stage SVGs and Matplotlib workbench diagrams under [`docs/verification/`](docs/verification/README.md).
- `make check`: Run strict KiCad ERC and DRC (`--exit-code-violations`) plus `layout.py --check-silk` across all boards.
- `make clean-analysis` / `make clean-production` / `make clean`: Remove generated analysis, production, or all build artifacts while preserving curated source files (`*.py`, `placement.json`, `silk_layout.json`, `kicad/*.kicad_pro`, `modules/datasheets/`, `production/tayda_tht_bom.md`, `analysis/manifest.json`, and `analysis/*_review.md`).
- `make help`: Print all root targets and variables.

### Per-Board Targets

- `make <board>`: Run `all` for a single board (e.g. `make fm-drum`, `make drum-sequencer`, `make combined-unit`).
- `make <target>-<board>`: Run a specific stage for one board (e.g. `make schematic-drum-sequencer`, `make analysis-hi-hat`, `make check-kick-drum`).
- `make BOARDS="fm-drum hi-hat" <target>`: Restrict a recursive target to a subset of boards.
- `make -C modules/<board> place` / `make -C modules/<board> silk`: Run `--place-only` or `--silk-only` inside a module directory (`make -C modules/<board> help` lists all module targets).

---

## Repository Layout

- [`modules/`](modules/): Per-board SKiDL/pcbnew sources (`circuit.py`, `schematic.py`, `layout.py`), placement/silkscreen configs, KiCad projects/PDFs, JLCPCB + Tayda production outputs, analyzer reports/renders, and deduplicated shared component datasheets ([`modules/datasheets/`](modules/datasheets/)).
- [`shared/`](shared/): Reusable SKiDL `@subcircuit` blocks (`circuits/`), PCB placement/routing/silkscreen/production helpers (`layout/`), custom footprints (`footprints/`), and shared build rules ([`module.mk`](shared/module.mk) invoking lockfile-pinned `.agents/skills/` scripts).
- [`schematics/`](schematics/): Extracted Markdown circuit descriptions for the **Reference schematics** (original PDFs in `manuals/` and `schematics/*.pdf` are gitignored and not tracked).
- [`docs/`](docs/): Locked module **Design specs** ([`docs/specs/`](docs/specs/)), cross-module standards ([`docs/standards/`](docs/standards/shared-module-standards.md)), comparison audits ([`docs/research/`](docs/research/)), and Erica Synths Labor breadboard verification guides + GitHub Pages builder ([`docs/verification/`](docs/verification/README.md)).
- [`tests/`](tests/): Automated unit and repository-integrity tests (`python -m unittest discover -s tests`).
- [`assets/`](assets/): Project banners and visual assets.
- [`GLOSSARY.md`](GLOSSARY.md): Canonical project terminology (**Voice**, **Mixer**, **Sequencer**, **Track**, **Reference schematic**, **Standalone module**, **Combined unit**, **Design spec**).
- [`Makefile`](Makefile) & [`pyproject.toml`](pyproject.toml): Root recursive build orchestrator and Python project configuration.

---

## Credits & License

This project builds on the open educational hardware designs and manuals by **Moritz Klein** and **Erica Synths** for the [EDU DIY Konstruct-8](https://www.ericasynths.lv/edu-diy-drum-system-konstrukt-8/) series. If you want a ready-to-solder kit and the full printed educational build guides, please support them directly via Erica Synths.

This repository is an independent community hardware rebuild and is not affiliated with or endorsed by Erica Synths or Moritz Klein.

This is not an officially supported Google product.

Licensed under the [Apache License 2.0](LICENSE).

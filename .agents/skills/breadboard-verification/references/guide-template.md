# Verification Guide Template & Bench Conventions

Use `docs/verification/kick-drum/README.md` as the structural reference when authoring a new module guide at `docs/verification/<module>/README.md`.

## Canonical 7-Section Outline

1. **Header Block**: Goal, primary source links (`shared/circuits/<module>.py`, `shared/circuits/blocks.py`, `modules/<module>/kicad/<module>.net`, `docs/specs/<module>.md`, audit doc), and link to [`schematics/<module>_full.svg`](schematics/<module>_full.svg).
2. **Section 1 — Verification Strategy & Breadboard Scope**: Embed `images/01_verification_roadmap_and_signal_flow.png` and include a table classifying **Included (Stages 1–4)** vs. **Omitted (Power entry, `BAT54S` clamps)** vs. **Deferred to Stage 5**. Clarify if any schematic part name is commonly misread (e.g., `BAT54S`).
3. **Section 2 — Breadboard BOM & Erica Synths Labor Prep**: Stage-grouped THT BOM table with practical breadboard substitutions (`E96 → E24` resistors, film/ceramic alternatives) and explicit Labor utility mapping:
   - **`±12V` / `GND` header**: Feeds breadboard rails (Labor PSU is short-circuit/overcurrent protected).
   - **`OSC` (LFO square ~1–2 Hz)**: Hands-free trigger clock while probing.
   - **`EG` / `CV` (`0V..+10V`)**: Accent gate and CV sweep tests.
   - **`AMP` / `OUT`**: Output monitoring (always warn to start gain **LOW**, since Eurorack outputs `8–12 Vpp`).
   - **16-slot interface + overflow**: Mount pots/switches that fit the Labor bay and wire remaining pots onto an auxiliary breadboard or solid-core leads.
4. **Section 3 — Component Pinouts & Potentiometer Wiring Reference**: Embed `images/02_component_pinouts_card.png` and `images/03_potentiometer_wiring_guide.png`, full IC pinout table (`TL074` DIP-14 / `CD40106BE` / `OPA1688` + DIP-8 fallback if helpful), and complete pot table (`1=CCW`, `2=W`, `3=CW`). Include the 30-second DMM check (`R(1-2) ≈ 0 Ω` full CCW, `R(2-3) ≈ 0 Ω` full CW).
5. **Section 4 — Breadboard Floorplan**: Embed `images/04_labor_breadboard_floorplan.png`, list column zones across an 830-point breadboard, and include the **Split Power-Rail Bridge Warning** (many 830-point boards break side bus continuity around columns 30–32).
6. **Section 5 — Incremental Build & Test Steps**: Embed `images/05_stage_by_stage_schematics.png` (compact cheat sheet) and `images/06_expected_waveforms_and_audit_ab.png` at the top, followed by `Stage 0` (power/decoupling) → `Stage 1` (first sound! park unused op-amp sections as unity buffers) → `Stage 2`..`Stage 4` → `Stage 5` (pre-fab audit experiments). Embed each targeted `schematics/stage*.svg` inside its stage.
7. **Section 6 — Troubleshooting Matrix** & **Section 7 — Bench Sign-Off Checklist**: Use literal `☐` in the `Pass` column of the Sign-Off table so `docs/verification/build_site.py` converts them into `localStorage`-persisted interactive checkboxes on GitHub Pages.

## Cross-Module THT Substitution & Pinout Reference

- **NPN/PNP BJTs (`BC848B` / `BC858B` SOT-23 → `BC548B` / `BC558B` TO-92)**: Flat face toward you, legs down = **`1: C, 2: B, 3: E`**. Always warn that North American **`2N3904` / `2N3906` are REVERSED (`1: E, 2: B, 3: C`)** — rotate `180°` if substituted.
- **Op-Amps (`TL074H` SOIC-14)**: Use `TL074CN`/`TL074IN` DIP-14 (identical 14-pin pinout). Note `TL074H` is rail-to-rail output (`~±11.4V`), whereas classic `TL074` saturates ~`±10.5V`.
- **CMOS Schmitt Trigger (Hi-Hat `CD40106BM`)**: Use `CD40106BE` DIP-14 (never `74HC14`, which has a `6V` max `VDD`).
- **Headphone Driver (Output Mixer 2 `OPA1688IDR`)**: Breadboard with a DIP-8 dual audio op-amp (`NE5532` or `TL072` for high-Z headphones only) and note that high-current `±75 mA` drive is specific to `OPA1688`.
- **Potentiometer Wiring Rules (Looking at Shaft, Pins Down)**:
  - **Rheostat growing CW** (`2+3` tied): Pin `1` = node A, Pins `2+3` = node B (`R ≈ 0 Ω` CCW → `R_max` CW).
  - **Rheostat shrinking CW** (`1+2` tied): Pins `1+2` = node A, Pin `3` = node B (`R_max` CCW → `0 Ω` CW).
  - **Voltage divider**: Pin `1` = `GND`, Pin `2` = output (`W`), Pin `3` = input (`CW`).
  - Verify every `pot_9mm` / `pot_9mm_trimmer` pin against `.net` — never assume without checking whether the Design spec intentionally flipped a pot (like Kick Drum `R6` `TONE`).

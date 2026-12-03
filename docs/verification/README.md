# Hardware Verification Guide

> **Scope**: End-to-end bench verification path for the Konstruct-8 **Voices** and **Mixer** — starting with breadboard bring-up on the **Erica Synths mki x es.EDU DIY Labor**, followed by pre-fabrication audit A/B experiments, and concluding with post-fabrication PCB bench sign-off.
> **Terminology**: Follows [`GLOSSARY.md`](../../GLOSSARY.md) (**Voice**, **Mixer**, **Reference schematic**, **Standalone module**, **Combined unit**, **Design spec**).

---

## Three-Phase Verification Path

Because the rebuilt PCBs consolidate op-amps (`2× TL072 → 1× TL074H`), upgrade input normalling (`ACC` normalled to `+12V`), reverse non-standard pot directions (`TONE` CW-bright), and add manual `TRIG` and `SWEEP` hardware, verifying each **Voice** follows three deliberate phases:

1. **Phase 1 — Core Breadboard Bring-Up on Erica Synths Labor** *(start here)*:
   - Build the core analog synthesis path, op-amp consolidation (`1× TL074` DIP-14), switches, and all panel potentiometers in incremental, testable stages on an 830-point breadboard powered by your **Erica Synths EDU DIY Labor**.
   - **Omitted for speed & simplicity**: Power-entry hardware (`J_PWR`, reverse-polarity Schottky diodes, `10 Ω` series resistors) and dual-rail `BAT54S` input clamps (`VD3`/`VD5`), which are safely covered by the Labor's protected `±12V` rails and `0–+10V` unipolar CV/OSC/EG blocks during breadboard testing.
2. **Phase 2 — Pre-Fab Audit & Fix Validation on Breadboard**:
   - Before sending Gerbers/CPL to JLCPCB, empirically reproduce and validate candidate fixes for open Category 2 findings from [`docs/research/standalone-modules-vs-reference-schematics.md`](../research/standalone-modules-vs-reference-schematics.md) (starting with the `D_TRIG` `C14` capacitive loading issue and optional `V_EBO` protection diodes).
3. **Phase 3 — Post-Fab PCB Bench Bring-Up**:
   - Once prototype PCBs arrive, run the numbered Bench Bring-Up Checks in each module's **Design spec** via the rear `B.Cu` `RH-5001` test-point loops (`TP_P12`, `TP_N12`, `TP_GND`, `TP1`–`TP6`) and verify mechanical panel stack clearance.

---

## Module Verification Guides

| Module | Type | Design Spec | Breadboard Guide | Status |
| --- | --- | --- | --- | --- |
| **Kick Drum** | **Voice** (10 HP) | [`docs/specs/kick-drum.md`](../specs/kick-drum.md) | [`kick-drum/README.md`](kick-drum/README.md) | **Ready (Start Here)** |
| **Snare Drum** | **Voice** (10 HP) | [`docs/specs/snare-drum.md`](../specs/snare-drum.md) | [`snare-drum/README.md`](snare-drum/README.md) | **Ready** |
| **Hi-Hat** | **Voice** (8 HP) | [`docs/specs/hi-hat.md`](../specs/hi-hat.md) | [`hi-hat/README.md`](hi-hat/README.md) | **Ready** |
| **FM Drum** | **Voice** (16 HP) | [`docs/specs/fm-drum.md`](../specs/fm-drum.md) | [`fm-drum/README.md`](fm-drum/README.md) | **Ready** |
| **Output Mixer 2** | **Mixer** (12 HP) | [`docs/specs/output-mixer-2.md`](../specs/output-mixer-2.md) | [`output-mixer-2/README.md`](output-mixer-2/README.md) | **Ready** |
| **Combined Unit** | Integrated (54 HP) | [`docs/specs/combined-unit.md`](../specs/combined-unit.md) | *(post-voice sign-off)* | Pending all 5 standalone modules |

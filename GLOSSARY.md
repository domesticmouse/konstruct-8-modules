# Konstruct-8 Rebuild

Domain vocabulary for rebuilding the four Moritz Klein × Erica Synths EDU DIY Konstruct-8 drum voices as modernized Eurorack hardware.

## Language

**Voice**:
One of the four analog drum synthesis circuits in scope for this rebuild: Kick Drum, Snare Drum, Hi-Hat, and FM Drum.
_Avoid_: Drum circuit, channel, synth

**Reference schematic**:
The original Moritz Klein × Erica Synths EDU DIY schematic PDF and extracted circuit description stored under `schematics/` for a **Voice**.
_Avoid_: Original schematic, source PDF, old circuit

**Standalone module**:
An individual 3U Eurorack module implementing a single **Voice** on its own 2-layer sandwich PCB and mated FR4 front panel.
_Avoid_: Single module, individual board

**Combined unit**:
A single multi-voice Eurorack unit integrating all four **Voices** into shared hardware and a unified front panel.
_Avoid_: All-in-one, drum machine, combo module

**Design spec**:
The reviewed engineering specification for a **Voice** (or the **Combined unit**) that locks in circuit improvements, component and SMD decisions, control surface, I/O, HP target, and verification criteria before SKiDL implementation.
_Avoid_: Spec sheet, RFC, PRD

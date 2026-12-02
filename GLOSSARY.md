# Konstruct-8 Rebuild

Domain vocabulary for rebuilding the four Moritz Klein × Erica Synths EDU DIY Konstruct-8 drum **Voices** and the **Mixer** as modernized Eurorack hardware.

## Language

**Voice**:
One of the four analog drum synthesis circuits in scope for this rebuild: Kick Drum, Snare Drum, Hi-Hat, and FM Drum.
_Avoid_: Drum circuit, channel, synth

**Mixer**:
The Moritz Klein × Erica Synths EDU DIY Output Mixer 2 circuit (`EMIXDR1.sch`) in scope alongside the four **Voices**, providing 4-channel summing, pre-fader Aux Send/Return, parallel diode overdrive, normalled Insert FX, and dual-mono Line and Headphone outputs.
_Avoid_: Output module, drum mixer, utility board

**Reference schematic**:
The original Moritz Klein × Erica Synths EDU DIY schematic (kept locally as gitignored PDFs, not committed) and its extracted Markdown circuit description stored under `schematics/` for a **Voice** or the **Mixer**.
_Avoid_: Original schematic, source PDF, old circuit

**Standalone module**:
An individual 3U Eurorack module implementing a single **Voice** or the **Mixer** on its own 2-layer sandwich PCB and mated FR4 front panel.
_Avoid_: Single module, individual board

**Combined unit**:
A single multi-voice Eurorack unit integrating all four **Voices** and the **Mixer** into shared hardware and a unified 54 HP front panel.
_Avoid_: All-in-one, drum machine, combo module

**Design spec**:
The reviewed engineering specification for a **Voice**, the **Mixer**, or the **Combined unit** that locks in circuit improvements, component and SMD decisions, control surface, I/O, HP target, and verification criteria before SKiDL implementation.
_Avoid_: Spec sheet, RFC, PRD

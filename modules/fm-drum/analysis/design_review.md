# Konstruct-8 FM Drum (`fm_drum`) Design Review

**Project:** Konstruct-8 FM Drum (`v1.0`, KiCad `10.0.1`, 1 A3 sheet, 2-layer PCB `78.90 × 108.00 mm`)  
**Date:** 2026-11-30 (`16 HP Option B 2-layer staged PCB layout + /kicad review`)  
**Analyzers:** `analyze_schematic.py`, `analyze_pcb.py --full --proximity --schematic` (`pcb_analysis.json`, KiCad 10 format), `cross_analysis.py`, `analyze_thermal.py`, `silk_annotator.py --inspect`, plus `kicad-cli` DRC ([drc.json](file:///Users/brett/Documents/GitHub/konstruct-8-rebuild/modules/fm-drum/analysis/drc.json)).

---

## Overview

The **Konstruct-8 FM Drum** is a 2-layer (`F.Cu` / `B.Cu`, `1.6 mm` FR-4, `1 oz` copper) analog Eurorack dual-VCO FM percussion synthesizer module (`78.90 × 108.00 mm` rear PCB behind a **`16 HP`** / `80.90 × 128.50 mm` 3U Option B panel). Fifteen panel-mounted controls (`R1`–`R6` 9 mm pots, `SW1`/`SW2` SPDT sub-mini toggles, `SW3` `12 mm` trigger pushbutton, `D_TRIG` `3 mm` indicator LED, and `XS1`–`XS5` 3.5 mm jacks) mount on `F.Cu`, while the shrouded `2×5` Eurorack power header `J_PWR`, `15` `RH-5001` test points (`TP1`–`TP9`, `TP_P12`, `TP_N12`, `TP_GND`, `TP_TRIG`, `TP_ACC`, `TP_VCA`), `C19` (`1 µF` WIMA MKS2 box film), two quad op-amps (`U1`, `U2` `TL074H`), fourteen populated SOT-23 BJTs (`9× BC848B` incl. explicit `B`-bin VCA `VT12`, `5× BC858B`), three dual-rail Schottky clamp pairs (`BAT54S`), two reverse-polarity Schottky diodes (`B5819W`), nineteen fast signal diodes (`1N4148WS`), a `100 kΩ` SMD VCA offset-null trimmer (`R61`), and SMD passives mount on `B.Cu`.

---

## Critical Findings

Zero **CRITICAL** fabrication blockers, swapped IC/transistor pinouts, DRC errors, unconnected items, missing MPNs (`100%` MPN lock across `56` unique schematic parts), or schematic-to-PCB net mismatches exist (`0` DRC violations, `0` unconnected items, `0` parity errors). Two non-blocking `WARNING`-level analyzer observations are documented below:

| Severity | Issue | Evidence Basis | Notes |
| --- | --- | --- | --- |
| **WARNING** | `PM-002`: `TP_TRIG` is `0.65 mm` from the left board edge | **Raw-file + DRC verified** | Clears `0.40 mm` DRC copper-edge rule with `0` DRC violations. |
| **WARNING** | `TE-001`: Automated ICT test-point coverage (`13/88` non-power nets, `15%`) | **Analyzer-derived** | `15× RH-5001` THT loops (`TP_P12`, `TP_N12`, `TP_GND`, `TP_TRIG`, `TP_ACC`, `TP1`–`TP9`, `TP_VCA`) cover all rails and key analog nodes. |

---

## Component Summary

- **Schematic & Netlist Totals:** `154` components (`56` unique parts, `0` missing MPNs, `0` missing footprints), `90` nets routed on PCB (`91` schematic nets), `3` power rails (`+12V`, `-12V`, `GND`).
- **PCB & CPL Totals:** `157` PCB footprints (`15` `F.Cu` panel controls + `142` `B.Cu` footprints = `125` SMD incl. `3` `FID*` + `32` THT = `17` `Manual THT` + `15` `DNP THT`).
- **CPL Parity (`--side back --smd-only --exclude-dnp`):** [cpl_check.csv](file:///Users/brett/Documents/GitHub/konstruct-8-rebuild/modules/fm-drum/analysis/cpl_check.csv) exports **`122` SMD rows**, matching **`122/122`** populated SMD parts in [fm_drum_jlcpcb_bom.csv](file:///Users/brett/Documents/GitHub/konstruct-8-rebuild/modules/fm-drum/kicad/fm_drum_jlcpcb_bom.csv) (`0` missing, `0` extra, `0` `C19`/`J_PWR`/`R1`–`R6`/`XS1`–`XS5`/`SW1`–`SW3`/`D_TRIG`/`TP*`/`FID*` rows).

---

## Power Tree & Layout Verification

```text
Eurorack Bus (J_PWR, IDC2.54-2*5PZ, B.Cu)
  ├─ Pins 9,10 (PWR_IN_POS, 0.80mm) ─▶ VD7 (B5819W) ─▶ R34 (10Ω 1206, 0.80mm) ─▶ +12V (0.50mm, 307.02mm)
  │     ├─ Bulk & Entry: C4 (47µF/35V elec) || C6 (100nF 0603)
  │     ├─ IC Bypass: C9 (100nF 0603, 2.97mm to U1) & C12 (100nF 0603, 3.03mm to U2)
  │     └─ Probe: TP_P12 (+12V)
  ├─ Pins 3..8 (GND Return) ──────────▶ F.Cu (80.6%, 6744.63mm²) & B.Cu (72.2%, 6046.74mm²) GND Zones (79 GND vias) + TP_GND
  └─ Pins 1,2  (PWR_IN_NEG, 0.80mm) ◀─ VD9 (B5819W) ◀─ R35 (10Ω 1206, 0.80mm) ◀─ -12V (0.50mm, 131.38mm)
        ├─ Bulk & Entry: C5 (47µF/35V elec) || C7 (100nF 0603)
        ├─ IC Bypass: C10 (100nF 0603, 2.97mm to U1) & C13 (100nF 0603, 2.97mm to U2)
        └─ Probe: TP_N12 (-12V)
```

| Check | Result | Notes |
| --- | --- | --- |
| **KiCad DRC (`--severity-all --refill-zones`)** | **PASS (`0` violations)** | `0` violations, `0` unconnected items, `0` schematic parity issues ([drc.json](file:///Users/brett/Documents/GitHub/konstruct-8-rebuild/modules/fm-drum/analysis/drc.json)) |
| **Silkscreen (`silk_annotator.py --inspect`)** | **PASS (`154/154`)** | `0` overlaps, `0` keepout/pad hits, `0` out-of-bounds, `0` QR via/track hits, `0` tether drift, `0` split pairs |
| **PCB Analyzer (`analyze_pcb.py`)** | **PASS (`90/90` nets)** | `routing_complete: true`, `1,467` segments (`3,410.92 mm`), `254` tented `0.6/0.3 mm` vias (`79` `GND`), `0` errors, `0` `VP-001` |
| **Netlist-to-PCB Pad Parity** | **PASS (`154/154`)** | `0` pin/net mismatches across all `154` components |
| **Cross-Domain & Thermal** | **PASS** | `cross_analysis.py` `0` errors/warnings (`1` info `XV-003`); `analyze_thermal.py` `0` findings |
| **Visual 3D Renders** | **PASS** | [routed_top.png](file:///Users/brett/Documents/GitHub/konstruct-8-rebuild/modules/fm-drum/analysis/routed_top.png), [routed_bottom.png](file:///Users/brett/Documents/GitHub/konstruct-8-rebuild/modules/fm-drum/analysis/routed_bottom.png) |

---

## Notes for #35 (16 HP Front Panel)

- Target **16 HP Option B** (`80.90 × 128.50 mm` 3U panel, no Sound Guide explainer box; design reference [option_b_performance_corner.svg](file:///Users/brett/Documents/GitHub/konstruct-8-rebuild/modules/fm-drum/analysis/layouts_16hp/option_b_performance_corner.svg)).
- `SW3` (`Button_Switch_THT:SW_PUSH-12mm`) uses a **`12.0 mm` NPTH** cutout for the Tayda `A-4819` round tactile cap (`Ø11.5 mm` upper OD / `Ø12.8 mm` captive retention flange).
- Filter out `B.Cu` SMD trimmer `R61` (`Potentiometer_Bourns_TC33X_Vertical`) when running `eurorack-panel` so it is not treated as a front-panel potentiometer drill.

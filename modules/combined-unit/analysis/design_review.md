# Konstruct-8 Combined Unit (`combined_unit`) Design Review

**Project:** Konstruct-8 Combined Unit (`v1.0`, KiCad `10.0.1`, 7 hierarchical A3 sheets, 4-layer PCB `270.0 × 108.0 mm`, `54 HP` Eurorack)  
**Date:** 2026-11-30 (`Stage 3 interactive silkscreen markup + JLCPCB 4-layer production export + /kicad pre-fab review`)  
**Analyzers:** `analyze_schematic.py` (`2026-11-30_0643/schematic.json`), `analyze_pcb.py --full --proximity --schematic` (`2026-11-30_0643/pcb.json`, KiCad 10 format, full signal + copper-connectivity mode), `cross_analysis.py` (`2026-11-30_0643/cross_analysis.json`), `analyze_gerbers.py --full` (`2026-11-30_0643/gerber.json`), `analyze_thermal.py` (`2026-11-30_0643/thermal.json`), `diff_analysis.py` (vs. `modules/combined-unit/analysis/pcb.json`), `silk_annotator.py --inspect`, `kicad-cli sch erc --severity-all` (`0` violations), and `kicad-cli pcb drc --severity-all --refill-zones` ([drc.json](file:///Users/brett/Documents/GitHub/konstruct-8-rebuild/modules/combined-unit/analysis/drc.json)).

---

## Overview

The **Konstruct-8 Combined Unit** integrates all four analog drum **Voices** (Kick Drum, Snare Drum, Hi-Hat, FM Drum) and Output Mixer 2 onto a single monolithic 4-layer (`F.Cu` / `In1.Cu` / `In2.Cu` / `B.Cu`, `1.6 mm` FR-4) PCB (`270.0 × 108.0 mm`, `291.6 cm²`) behind a `54 HP` (`274.00 × 128.50 mm`) Eurorack front panel. Seventy-three panel controls (`32` Alpha 9 mm vertical pots, `3` Dailywell `2MS1` toggles, `4` `TS-1112F` `TRIG` pushbuttons, `5` `3 mm` PCB-mounted indicator LEDs, `27` `WQP-PJ398SM` mono switched jacks, and `2` `WQP-PJ366ST` stereo TRS jacks) plus `2×` mid-span `M3` standoffs (`SO1`, `SO2`) mount on `F.Cu`, while `423` populated SMD parts (`B.Cu` single-sided JLCPCB PCBA), `J_PWR` (`2×5` shrouded Eurorack power header), `6×` WIMA MKS2 THT box film capacitors, `33×` DNP `RH-5001` test points, `1×` DNP `S_VT2_THT` fallback (`BC548B`), and `3×` optical fiducials (`FID1`–`FID3`) mount on `B.Cu`. Power enters right-of-center via dual `SS34` (`3A` `SMA`) Schottkys (`PWR_PROT_POS` / `PWR_PROT_NEG`, `100µF/35V` bulk reservoirs) feeding six star-branched `10Ω` + `47µF/35V` RC domains (`±12V_KICK`, `±12V_SNARE`, `±12V_HHAT`, `±12V_FM`, `±12V_MIX`, `±12V_HP`).

---

## Previous Review Delta

Comparing the Stage 2 PCB review ([pcb.json](file:///Users/brett/Documents/GitHub/konstruct-8-rebuild/modules/combined-unit/analysis/pcb.json) + prior `design_review.md`) against this Stage 3 interactive silkscreen & 4-layer JLCPCB production export (`2026-11-30_0643/*.json`):

| Status | Count | Notes |
| --- | --- | --- |
| Fixed since last review | 2 | Resolved Stage 3 silkscreen & fabrication documentation (`B.Fab` stackup notes `0/6 -> 6/6` / `100% pass` with `4L FR4`, `board_text_count` `1 -> 7` adding `Konstruct-8 Combined Unit v1.0` + `KICK | SNARE | HI-HAT | FM DRUM | MIXER` section headers on `F.SilkS` alongside `github.com/domesticmouse/konstruct-8-rebuild` on `B.SilkS`; updated `S_RV_NOISE` to `"NOISE 50k"` + `"CW+"`, `F_R61` to `"R61 100k"` + `"0V NULL"`, `S_VT2_THT` to `"VT2_THT"` + `"DNP BC548B"`, and disambiguated `33×` `RH-5001` TP labels); implemented `silk_layout.json` + Stage 3 CLI hooks (`--silk-only`, `--restamp-fab-notes`, `--sync-silk`, `--show-silk`, `--check-silk`, `--export-production`) and exported `production/` 4-layer Gerbers (`11` Gerber layers incl. `In1_Cu.g1`/`In2_Cu.g2`), Excellon drills, `combined_unit_gerbers.zip` (`16` files), BOM (`63` rows), and BOM-filtered CPL (`423/423` SMD parity). |
| Still open | 2 | `PM-002` (`C_PWR_K_N`, `C_PWR_K_P`, `C_PWR_M_N`, `C_PWR_M_P` `0.25 mm` courtyard-to-edge / `3.05 mm` pad-to-edge proximity; `0` DRC violations) and `TE-001` (`25/291` non-power nets ICT coverage warning, `9%`; intentional, `33` `RH-5001` loops cover rails + calibration/signal nodes). |
| New findings | 1 | `GR-004` (`warning`, heuristic): `B.Paste` has `1,007` flashes vs. `2,547` `B.Cu` copper flashes (`40%`) — **dismissed as expected** (`1,007/1,007` populated `B.Cu` SMD pads receive paste; remaining `1,540` copper features are `3` fiducials + `340` THT holes + `1,197` vias). |

`diff_analysis.py` comparing `modules/combined-unit/analysis/pcb.json` against `2026-11-30_0643/pcb.json` reported `0` structural copper/netlist regressions (`0` added/removed footprints or nets).

---

## Critical Findings

Zero **CRITICAL** fabrication blockers, swapped IC/transistor pinouts, ERC/DRC errors, unconnected nets, missing MPNs (`100%` MPN lock), or schematic-to-PCB/Gerber parity defects exist (`0` ERC violations across `7` sheets, `0` DRC violations, `0` unconnected items, `0` parity errors). **Two `WARNING`-level items** remain (plus one dismissed `GR-004` Gerber heuristic and one overridden `RP-002` outer-layer heuristic):

| Severity | Issue | Evidence Basis | Section |
| --- | --- | --- | --- |
| **WARNING** | `C_PWR_K_N`, `C_PWR_K_P`, `C_PWR_M_N`, `C_PWR_M_P` `CP_Elec_6.3x5.4` courtyards sit `0.25 mm` from the `Y = 50.0 mm` top edge (`3.05 mm` pad-to-edge); `6` outer passives sit `0.52–0.80 mm` from board edges (`PM-002`) | **Analyzer-derived + Raw-file verified** (`0` DRC violations; tab-routed milling recommended) | [PCB Layout Analysis](#pcb-layout-analysis) |
| **WARNING** | Low automated ICT test-point coverage (`TE-001`: `25/291` non-power nets, `9%`) — `33×` `RH-5001` loops cover power rails and calibration/bring-up nodes while leaving high-Z nodes unprobed | **Analyzer-derived** | [Test Coverage](#test-coverage) |

---

## Component Summary

**Counts (`2026-11-30_0643/schematic.json`, `2026-11-30_0643/pcb.json`, `combined_unit_jlcpcb_bom.csv`, `combined_unit_jlcpcb_cpl.csv`, `tayda_tht_bom.md`):**

- **Schematic Totals:** `537` schematic components (`99` unique parts, `306` schematic nets including power-symbol nodes, `1,817` wires, `8` intentional no-connects, `7` hierarchical A3 sheets, `100%` MPN coverage `99/99` unique parts / `missing_mpn: []` / `missing_footprint: []`).
- **PCB & CPL Totals:** `542` footprints on `combined_unit.kicad_pcb` (`75` `F.Cu`, `467` `B.Cu`; `426` SMD including `423` populated BOM SMDs + `3` fiducials `FID1`–`FID3`; `114` THT; `2` `F.Cu` M3 standoffs `SO1`–`SO2`). `kicad-cli pcb export pos --side back --smd-only --exclude-dnp` yields **`423` SMD rows**, matching **`423/423`** populated SMD parts in `combined_unit_jlcpcb_bom.csv` (`63` grouped rows; `0` missing, `0` extra, `0` THT/`TP_*`/`S_VT2_THT`/`SO1`/`SO2`/`FID*` rows).
- **Verified Critical BOM MPNs (`combined_unit_jlcpcb_bom.csv`):**
  - `M_U3`: `OPA1688IDR` (`SOIC-8_3.9x4.9mm_P1.27mm`, LCSC `C206212`)
  - `H_DD1`: `CD40106BM` (`SOIC-14_3.9x8.7mm_P1.27mm`, LCSC `C38184`)
  - `22×` NPNs (`F_VT*`, `H_VT*`, `K_VT*`, `S_VT*`): `B`-bin `BC848B` (`SOT-23`, LCSC `C181142`)
  - `8×` PNPs: `BC858B` (`SOT-23`, LCSC `C181148`)
  - `8×` Op-Amps (`K_U1`, `S_U1/2`, `H_U1`, `F_U1/2`, `M_U1/2`): `TL074H` (`SOIC-14_3.9x8.7mm_P1.27mm`, LCSC `C2878713`)
  - `2×` Entry Schottkys (`VD_PWR_POS`, `VD_PWR_NEG`): `SS34` (`D_SMA`, LCSC `C8678`)
  - `10×` Clamps: `BAT54S` (`SOT-23`, LCSC `C19726`); `41×` signal diodes: `1N4148WS` (`D_SOD-323`, LCSC `C2128`)
  - `2×` Trimmers: `S_RV_NOISE` (`50k`, `C48997890`), `F_R61` (`100k`, `C719186`)
  - `80` active manual THT parts (`32` pots, `3` toggles, `4` tact switches + `A-4819` red caps, `5` LEDs, `27` mono jacks, `2` TRS jacks, `6` WIMA film caps, `J_PWR`) + `1` optional DNP `S_VT2_THT` (`BC548B` `A-141`) documented in [tayda_tht_bom.md](../production/tayda_tht_bom.md); `33×` `RH-5001` (`C5199801`) test points marked DNP.

---

## Power Tree

```text
Eurorack Bus (J_PWR, IDC2.54-2*5PZ, B.Cu, right-of-center)
  ├─ Pins 9,10 (PWR_IN_POS, 0.80mm) ─▶ VD_PWR_POS (SS34, 3A SMA) ─▶ PWR_PROT_POS (0.80mm) + C_BULK_P (100µF/35V) + C_ENT_P (100nF) + TP_P12_RAW
  │     ├─ R_PWR_K_P  (10Ω 1206 0.25W) ─▶ +12V_KICK  (0.50mm, 47µF/35V + 100nF + TP_P12_KICK)  ─▶ K_U1 (TL074H)
  │     ├─ R_PWR_S_P  (10Ω 1206 0.25W) ─▶ +12V_SNARE (0.50mm, 47µF/35V + 100nF + TP_P12_SNARE) ─▶ S_U1, S_U2, S_VT2 avalanche
  │     ├─ R_PWR_H_P  (10Ω 1206 0.25W) ─▶ +12V_HHAT  (0.50mm, 47µF/35V + 100nF + TP_P12_HHAT)  ─▶ H_U1, H_DD1 (CD40106BM via R11=51k)
  │     ├─ R_PWR_F_P  (10Ω 1206 0.25W) ─▶ +12V_FM    (0.50mm, 47µF/35V + 100nF + TP_P12_FM)    ─▶ F_U1, F_U2
  │     ├─ R_PWR_M_P  (10Ω 1206 0.50W) ─▶ +12V_MIX   (0.50mm, 47µF/35V + 100nF + TP_P12_MIX)   ─▶ M_U1, M_U2, M_VD_INS clamp
  │     └─ R_PWR_HP_P (10Ω 1206 0.50W) ─▶ +12V_HP    (0.50mm, 47µF/35V + 100nF + TP_P12_HP)    ─▶ M_U3 (OPA1688IDR)
  ├─ Pins 3..8 (GND Return) ───────────▶ 4-Layer GND Pours (In1.Cu 91.4% solid plane + F.Cu/In2.Cu/B.Cu + 505 GND vias) + TP_GND_L / TP_GND_R
  └─ Pins 1,2  (PWR_IN_NEG, 0.80mm) ◀─ VD_PWR_NEG (SS34, 3A SMA) ◀─ PWR_PROT_NEG (0.80mm) + C_BULK_N (100µF/35V) + C_ENT_N (100nF) + TP_N12_RAW
        └─ 6× matching R_PWR_*_N (10Ω 1206) + C_PWR_*_N (47µF/35V) + C_DEC_*_N (100nF) + TP_N12_* ─▶ -12V_KICK / SNARE / HHAT / FM / MIX / HP
```

---

## Analyzer Verification

- **Schematic vs. Raw `.kicad_sch` (`analyze_schematic.py` & `kicad-cli sch erc`):** **Raw-file verified** (`537` schematic components, `306` schematic nets, `7` hierarchical sheets, `0` ERC violations under `kicad-cli sch erc --severity-all`, `0` schematic analyzer errors/warnings).
- **PCB vs. Schematic / Netlist (`2026-11-30_0643/pcb.json` & `cross_analysis.json`):** **Raw-file verified** (`542` footprints = `537` schematic parts + `3` PCB-only fiducials `FID1`–`FID3` + `2` PCB-only M3 standoffs `SO1`–`SO2`; `298/298` nets routed; `0` `XV-004` MPN mismatches across `411/411` MPN-bearing parts).
- **Datasheet Coverage:** **Datasheet-verified** against `38` synced LCSC PDFs in `modules/combined-unit/kicad/datasheets/` (detailed pinout & polarity table in [schematic_review.md](schematic_review.md)), covering `TL074HIDR` (`SLOS080W`), `OPA1688IDR` (`SBOS855E`), `CD40106BM96`, `SS34`, `BAT54SLT1G`, `1N4148WS`, `BC848B`, `BC858B`, `RVE100UF35V67RV0072`, `RVT47UF35V67RV0039`, `SR1206JR-7W10RL`, `1206W4F100JT5E`, `TC33X-2-104E`, `JER33X-1-54`, `IDC2.54-2*5PZ`, and `RH-5001`.
- **Gerber Verification (`2026-11-30_0643/gerber.json`):** **Raw-file verified** `layer_count = 4`, `completeness.complete = true` (`11/11` Gerber layers including `In1.Cu`/`In2.Cu` + `PTH`/`NPTH` drills), `alignment.aligned = true` (`issues: []`), `270.0 × 108.0 mm` `Edge.Cuts` (`270.1 × 108.1 mm` `gbrjob` incl. `0.10 mm` stroke).

---

## Signal & Power Analysis Review

- **Per-Section Op-Amp & Rail Isolation:** All `8× TL074H` (`K_U1`, `S_U1/S_U2`, `H_U1`, `F_U1/F_U2`, `M_U1/M_U2`), `H_DD1` (`CD40106BM`), and `M_U3` (`OPA1688IDR`) remain strictly inside their own `±12V_<SECTION>` RC domain with local `0603` `100nF` decoupling (`C14663`).
- **Semi-Modular Patchbay & `ACC` Cascade:** `R_NORM1`–`R_NORM4` (`1k` `0603`) feed dry normalled voice outputs (`KICK_PRE_OUT`..`FM_PRE_OUT`) to `M_XS1`–`M_XS4` switch pins (`IN 1–4.TN`), while `K_XS4`/`S_XS5`/`H_XS5`/`F_XS5` (`OUT`) remain non-breaking (`TN = NC`). `ACC` cascades left-to-right (`K_XS2.T` → `S_XS1.TN` → `H_XS1.TN` → `F_XS2.TN`) with `+12V_KICK / 100k` pull-up at `K_XS2.TN` and per-voice `1k` + `BAT54S` clamping.
- **Power Budget & Rail Routing (`docs/specs/combined-unit.md` + `pcb.json`):**
  - Spec estimate: `~45 mA / ~39 mA` idle (`+12V / -12V`), `~96 mA / ~59 mA` active line, `~173 mA / ~136 mA` peak (`32Ω` headphones).
  - Entry buses (`PWR_IN_POS`, `PWR_IN_NEG`, `PWR_PROT_POS`, `PWR_PROT_NEG`) route at **`0.80 mm`** (`185` segments); all `12` branch rails (`±12V_KICK`..`±12V_HP`) route at **`0.50 mm`** (`758` segments); signal nets and local `GND` links route at **`0.25 mm`** (`5,252` segments).

---

## PCB Layout Analysis

### Board Overview & Copper Stackup (`2026-11-30_0643/pcb.json`)

| Layer | Type / Role | Routed Tracks | Routed Length (mm) | GND Zone Fill Area (mm²) | Fill Ratio | Polygons / Notes |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `F.Cu` | Signal + THT Controls + GND Pour | `1,250` | `5,503.26` | `21,880.65` | `75.8%` | `20` pours |
| `In1.Cu` | Solid Unbroken `GND` Plane | `0` | `0.00` | `26,381.70` | `91.4%` | `1` continuous polygon (THT anti-pads only) |
| `In2.Cu` | Signal + `±12V` Power + GND Pour | `916` | `3,187.29` | `24,855.08` | `86.1%` | `12` pours (`ZONE_CONNECTION_FULL`) |
| `B.Cu` | 423 SMDs + Local Escapes + GND Pour | `4,029` | `7,158.52` | `18,951.32` | `65.7%` | `38` pours (`25.0 mm²` QR keepout cut out cleanly) |
| **Total** | **4 Layers (`1.6 mm` FR-4)** | **`6,195`** | **`15,849.08`** | — | — | **`1,197` through vias** (`0.60/0.30 mm`, `0.15 mm` annular ring) |

### Placement, Edge Clearance, DFM & Silkscreen

- **Placement & Edge Clearances (`PM-002`):** `C_PWR_K_N`, `C_PWR_K_P`, `C_PWR_M_N`, `C_PWR_M_P` sit at `0.25 mm` courtyard-to-edge (`3.05 mm` pad-to-edge) along the top `Y = 50.0 mm` rail (`0` DRC violations); `F_C_LED`, `F_R12`, `F_R13`, `F_R18`, `F_R36`, and `H_R_LED_C` sit `0.52–0.80 mm` from edges (`>= 0.30 mm` JLCPCB copper pullback met). **Use tab-routed (no V-score) single-board milling** at JLCPCB.
- **DFM (`dfm_summary`):** JLCPCB Standard Tier compliant (`0.25 mm` min track, `0.309 mm` approx min spacing, `0.30 mm` min drill, `0.15 mm` min annular ring). Zero `VP-001` (via-in-pad), zero `BV-001`, zero `KO-001`, and zero `SK-001` findings.
- **Stage 3 Interactive Silkscreen & `B.Fab` Notes (`silk_annotator.py --inspect` & `pcb.json`):**
  - **`silk_annotator.py --inspect`:** **`RESULT: PASS`** — `539/539` non-fiducials labeled (`0` unlabeled, `0` raw values on silk, `81` `F.SilkS` texts, `468` `B.SilkS` texts, `2` `B.SilkS` filled shapes, `0` overlaps, `0` keepout/pad hits, `0` out-of-bounds, `0` QR via/track hits, `0` tether drift hits, `0` split pairs).
  - **Mandatory & Calibration Markings Verified:** `5.0 × 5.0 mm` filled `B.SilkS` JLCPCB QR square (`(141.0, 56.5)..(146.0, 61.5)` board-local) over an explicit `25.0 mm²` `B.Cu` keepout rule area (`[171.0, 106.5, 176.0, 111.5]` global); `github.com/domesticmouse/konstruct-8-rebuild` on `B.SilkS`; `0.80 mm` `-12V / RED STRIPE` bar + text below `J_PWR`; `Konstruct-8 Combined Unit v1.0` + `KICK | SNARE | HI-HAT | FM DRUM | MIXER` section headers on `F.SilkS`; `S_RV_NOISE` `"NOISE 50k"` + `"CW+"`; `F_R61` `"R61 100k"` + `"0V NULL"`; `S_VT2_THT` `"VT2_THT"` + `"DNP BC548B"`; functional labels on all `33×` `RH-5001` test points (`TP_P12_RAW`, `TP_N12_RAW`, `TP_GND_L/R`, `12×` rail TPs, `17×` signal/calibration TPs).
  - **`B.Fab` Fabrication Notes:** **`6/6` (`100% pass`)** below `Edge.Cuts` (`FAB NOTES: 4L FR4 | THICKNESS: 1.6mm | 1oz CU`, `FINISH: ENIG / HASL-LF | IPC-6012 CLASS 2`, `SOLDER MASK: BLACK | SILK: WHITE | MIN TR/SP: 0.127mm`, `DRILL TOL: +/-0.08mm | NO EDGE CUT`). Visually inspected `silk_top.png`, `silk_bottom.png`, and zoomed previews (`J_PWR`, `S_RV_NOISE`, `S_VT2_THT`, `F_R61`, `M_U3`).

---

## Gerber Analysis

**Analyzer (`2026-11-30_0643/gerber.json`, `analyze_gerbers.py --full`):**

- **Layer Completeness (`100%` complete):** All `11/11` required 4-layer Gerber layers (`F.Cu`, `In1.Cu`, `In2.Cu`, `B.Cu`, `F.Paste`, `B.Paste`, `F.SilkS`, `B.SilkS`, `F.Mask`, `B.Mask`, `Edge.Cuts`) plus `PTH` and `NPTH` Excellon drills, `gerberx2` drill maps, and `combined_unit-job.gbrjob` (`16` files packaged in `production/combined_unit_gerbers.zip`; `0` missing, `0` extra, `0` `GR-001`/`GR-002`/`GR-003`/`GR-005` errors).
- **Board Dimensions & Alignment:** `Edge.Cuts` extent `270.0 × 108.0 mm` (`gbrjob` `270.1 × 108.1 mm` incl. `0.10 mm` stroke); `aligned: true`, `issues: []`; copper extents `269.199 × 107.199 mm` (`0.40 mm` edge pullback across all 4 copper layers).
- **Drill Classification (`1,539` total holes):** `1,197` vias (`0.30 mm` drill), `340` component PTH holes (`0.75–1.80 mm` across `10` tools), and `2` NPTH mounting holes (`3.20 mm` `SO1`/`SO2` standoffs).
- **Pad Summary:** `1,010` X2 SMD apertures (`1,007` populated `B.Cu` SMD pads + `3` fiducials), `4,788` via apertures (`1,197 × 4` layers), `340` THT holes, and `1,007` `B.Paste` flashes (`1,007/1,007 = 100%` populated `B.Cu` SMD pad coverage).

---

## Thermal, EMC & Cross-Domain Analysis

- **Thermal (`2026-11-30_0643/thermal.json`):** `0` findings (`thermal_score: null`, skipped automated calculation because `datasheets/extracted/` structured JSON cache was not populated). Under spec peak load (`~173 mA` `+12V` / `~136 mA` `-12V` driving `32Ω` headphones) across a `291.6 cm²` 4-layer board with `In1.Cu` solid `GND` and `1,197` vias, self-heating remains low (**Inference-only**).
- **Cross-Domain (`2026-11-30_0643/cross_analysis.json`):** `3` findings (`0` errors, `1` overridden `RP-002` warning on `H_OSC4_IN`, `2` infos `XV-001`/`XV-003`), **`0` `XV-004` MPN mismatches** (`100%` BOM lock), and `0` `CC-001`/`EG-001`/`DA-001`/`NR-001`/`PS-002`/`VS-002` failures.
- **Automated `analyze_emc.py`:** Not run (`emc` skill not installed). Unbroken `In1.Cu` `GND` plane (`91.4%`), local `0603` decoupling, star `10Ω` + `47µF` rail filters, and `1k` + `BAT54S`/`1N4148WS` input clamps provide strong EMI/ESD containment.

---

## Quality, Manufacturing & Test Coverage

### Assembly Complexity & BOM Optimization (`schematic.json`)

- **Assembly Complexity:** Score **`33/100`** (`Low assembly complexity` for hand THT follow-up), single-sided `B.Cu` SMT reflow (`423` SMDs across `63` BOM rows, min pitch `1.27 mm` SOIC, smallest `0603`/`SOD-323`) with `3` optical fiducials (`FID1`–`FID3`).
- **Test Coverage (`TE-001`):** `25/291` (`9%`) automated ICT coverage warning; `33×` `RH-5001` loops cover raw/branch power rails (`16×`) and voice/mixer bring-up/calibration nodes (`17×`), while high-Z summing/avalanche nodes stay unprobed to prevent `10 MΩ / 15 pF` probe detuning.

### Ordering Notes & Panel Handoff (`#39`)

- **JLCPCB 4-Layer + Single-Side `B.Cu` PCBA:**
  - **Gerbers & Drills:** [`modules/combined-unit/production/combined_unit_gerbers.zip`](../production/combined_unit_gerbers.zip) (`16` files from [`production/gerbers/`](../production/gerbers/)). Order **`4`-layer**, **`1.6 mm`** FR-4, **`1 oz`** outer / `0.5 oz` inner copper, **Matte Black** solder mask, **White** silkscreen, **ENIG** finish, **tab-routed (no V-score)** milling (`PM-002` top-edge bulk cap clearance).
  - **JLCPCB BOM & CPL:** [`combined_unit_jlcpcb_bom.csv`](../production/combined_unit_jlcpcb_bom.csv) (`63` grouped rows, `423` SMDs, `100%` LCSC/MPN lock incl. `OPA1688IDR` `C206212`, `CD40106BM` `C38184`, `BC848B` `C181142`) and [`combined_unit_jlcpcb_cpl.csv`](../production/combined_unit_jlcpcb_cpl.csv) (`423` rows, `0` orphans, all THT/`TP_*`/`S_VT2_THT`/`SO1`/`SO2`/`FID*` excluded). Verify IC, SOT-23, SOD-123/323, electrolytic, and `S_RV_NOISE`/`F_R61` orientations in JLCPCB's interactive placement viewer before checkout.
- **Manual THT & Panel Hardware:** Documented in [`tayda_tht_bom.md`](../production/tayda_tht_bom.md) (`80` active THT parts + `29×` jack nuts + `4×` `A-4819` red tact caps + optional DNP `S_VT2_THT` `A-141`).
- **Front Panel Handoff (`#39`):** Explicitly lock **`54 HP`** (`274.00 × 128.50 mm`) rather than `53 HP` auto-width, include `2×` mid-span `M3` standoff holes (`SO1`, `SO2`) + `12.0 mm` `A-4812`/`A-4819` tact cutouts, and exclude `S_RV_NOISE` / `F_R61` (SMD `B.Cu` trimmers) from front-panel pot drills.

---

## False Positives / Reviewer Overrides

| Analyzer Finding | Reviewer Assessment | Reasoning |
| --- | --- | --- |
| **`GR-004` (`B.Paste`: `1,007` flashes vs `2,547` copper pads, `40%`)** | **Dismissed (False Positive)** | Raw-file verified: `1,007/1,007` (`100%`) populated `B.Cu` SMD pads receive `B.Paste` flashes; the remaining `1,540` `B.Cu` copper flashes are non-paste features (`3` fiducials + `340` THT pads + `1,197` vias, `1,007 + 3 + 340 + 1,197 = 2,547`). |
| **`PM-002` (`C_PWR_K_N/P`, `C_PWR_M_N/P` `0.25 mm`; 6 passives `0.52–0.80 mm`)** | **Overridden (Tab-Routed Milling)** | Copper pads maintain `3.05 mm` (top bulk caps) and `>= 0.52 mm` edge clearance with `0` DRC violations; tab-routed single-board milling avoids V-score edge stress. |
| **`RP-002` (`H_OSC4_IN`: `71%` outer-layer reference coverage)** | **Dismissed (4-Layer Stackup)** | Analyzer checks outer-layer (`F.Cu` vs `B.Cu`) opposite copper; `In1.Cu` provides an unbroken `91.4%` solid `GND` plane beneath all outer traces. |
| **`CP-002` (133 info findings: no opposite-layer copper)** | **Dismissed (False Positive)** | Expected THT anti-pad/annular clearances across 4 layers; `505` `GND` vias stitch all pours with `0` DRC unconnected items. |
| **`missing_switch_labels` (`S_*` designators)** | **Dismissed (False Positive)** | Heuristic regex matches Snare `S_` component prefix (`S_R*`, `S_C*`, `S_U*`) as switches; real switches (`K_SW1`, `K_SW2`, `S_SW1`, `H_SW1`, `F_SW1`–`F_SW3`) are verified labeled on `F.SilkS`. |
| **`silkscreen_completeness` `ref_designators_visible = false` / `polarity_markers = false`** | **Overridden (Intentional Standard)** | Dense-board value-only passive silkscreen + explicit `B.SilkS` polarity bars/dots (`silk_annotator.py --inspect` `PASS`, `539/539`, `0` violations) per `docs/standards/shared-module-standards.md`. |
| **`XV-001` (`SO1`, `SO2`) & `XV-003` (`537` library prefixes)** | **Overridden (Intentional / Headless Artifact)** | `SO1`/`SO2` are intentional PCB-only M3 standoffs; `XV-003` is a benign artifact of headless `FootprintLoad()`, and `537/537` netlist-to-PCB pins match `100%`. |

---

## Not Performed / Review Limits

- **SPICE simulation not performed:** Neither `ngspice`, `ltspice`, nor `xyce` is installed on `PATH`.
- **Automated EMC script (`analyze_emc.py`) not performed:** `emc` skill is not installed in `.agents/skills/`.
- **Component lifecycle audit (`lifecycle_audit.py`) not performed:** Skipped in this offline review (`TL074HIDR`, `OPA1688IDR`, `CD40106BM96` datasheets verified in `kicad/datasheets/`).
- **Thermal score skipped (`thermal_score: null`):** Structured `datasheets/extracted/` JSON cache not generated; manual thermal assessment substituted (**Inference-only**).

---

## Final Verdict / Readiness

**Status: PASS — Fabrication-Ready Mainboard Package Exported (`#38`); Ready for Front Panel (`#39`)**

1. **Zero Electrical, ERC, DRC, or Connectivity Defects:** `kicad-cli sch erc --severity-all` (`0` violations across `7` sheets) and `kicad-cli pcb drc --severity-all --refill-zones` (`0` violations, `0` unconnected items, `0` parity errors) confirm `298/298` routed nets across `4` layers (`6,195` segments / `15,849.08 mm`, `1,197` vias, `0` `VP-001`, `0` `KO-001`).
2. **Verified Silkscreen & Fabrication Deliverables:** `silk_annotator.py --inspect` passes (`539/539`, `0` overlaps/keepout/OOB/QR/tether/split hits), `fab_notes_completeness` passes `6/6` (`100%`, `4L FR4`), `analyze_gerbers.py` confirms `11/11` Gerber layers + `PTH`/`NPTH` drills aligned in `production/combined_unit_gerbers.zip` (`16` files), and `production/combined_unit_jlcpcb_cpl.csv` matches `production/combined_unit_jlcpcb_bom.csv` at `423/423` SMD parity (`63` grouped rows, `0` orphans, `100%` MPN lock).

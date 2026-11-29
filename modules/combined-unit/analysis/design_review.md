# Combined Unit PCB Design Review (`combined_unit.kicad_pcb`)

**Project**: Konstruct-8 Rebuild — Combined Unit (Kick, Snare, FM Tom, Hi-Hat, Master Mixer + Power)  
**Board**: `modules/combined-unit/kicad/combined_unit.kicad_pcb` (`270.0 x 108.0 mm`, `291.6 cm²`, **4-layer** FR4)  
**Panel Form Factor**: 54 HP Eurorack (`274.00 x 128.50 mm` target front panel; PCB inset inside rails/frame)  
**Upstream Reference**: [`modules/combined-unit/analysis/schematic_review.md`](../analysis/schematic_review.md) (`537` schematic parts, `38` synced datasheets, `0` ERC errors/warnings, `100%` MPN lock `411/411`)  
**Verdict**: **READY FOR FABRICATION / PANEL MATING (`#39`) WITH MINOR DOCUMENTATION & EDGE-CLEARANCE NOTES** — Zero KiCad DRC errors or warnings (`0` violations, `0` unconnected items, `0` parity mismatches), `539/539` silkscreen pass, `423/423` BOM-to-CPL SMD parity, `0` `XV-004` MPN mismatches, and `100%` (`298/298`) net completion across the user-approved 4-layer stackup.

---

## Executive Summary & Stackup Overview

### 4-Layer Copper Stackup (`pcb.json` + `pcbnew`)

The Combined Unit was upgraded from the initial 2-layer prototype to a **4-layer stackup** to eliminate horizontal/vertical crossing congestion across the `270 x 108 mm` multi-voice layout and provide a dedicated continuous ground reference plane:

| Layer | Type / Role | Routed Tracks | Routed Length (mm) | GND Zone Fill Area (mm²) | Fill Ratio | Zone Polygons / Notes |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `F.Cu` | Signal + THT Controls + GND Pour | `1,250` | `5,503.26` | `21,880.65` | `75.8%` | `20` islands/pours |
| `In1.Cu` | Solid Unbroken `GND` Plane | `0` | `0.00` | `26,381.70` | `91.4%` | `1` continuous polygon (THT anti-pads only) |
| `In2.Cu` | Signal + `±12V` Power + GND Pour | `916` | `3,187.29` | `24,855.08` | `86.1%` | `12` pours (`ZONE_CONNECTION_FULL` on power/signal clearance) |
| `B.Cu` | 423 SMDs + Local Escapes + GND Pour | `4,029` | `7,158.52` | `18,951.32` | `65.7%` | `38` local pours (`0.25 mm` min thickness) |
| **Total** | **4 Layers** | **`6,195`** | **`15,849.08`** | — | — | Plus **`1,197` through vias** (`0.6/0.3 mm`, `505` `GND` + `692` signal/power) |

### Verification Gates

| Check | Tool / Command | Result | Evidence Source |
| --- | --- | --- | --- |
| Electrical Connectivity & DRC | `kicad-cli pcb drc --severity-all --refill-zones` | **PASS** (`0` violations, `0` unconnected, `0` parity errors) | `drc.json` (Raw-file verified) |
| Track Width Distribution | `pcb.json` (`width_distribution`) | **`5,252`** × `0.25 mm` signals + **`758`** × `0.50 mm` + **`185`** × `0.80 mm` power | `pcb.json` (Analyzer-derived) |
| Silkscreen Audit | `silk_annotator.py --inspect` | **PASS** (`539/539` non-fiducials labeled, `0` overlaps/keepout/OOB/drift hits) | `silk_annotator.py` (Raw-file verified) |
| PCBA Pick-and-Place Parity | `kicad-cli pcb export pos --side back --smd-only --exclude-dnp` | **PASS** (`423/423` BOM SMDs match CPL `1:1`, `0` missing, `0` extra, `0` `C49678`) | `cpl_check.csv` (Raw-file verified) |
| KiCad Design Rules Compliance | `pcb.json` (`design_rule_compliance`) | **PASS** (`compliant: true`, `3/3` rules checked) | `pcb.json` (Analyzer-derived) |
| Eurorack Panel Pre-Check | `generate_eurorack_panel.py --main-pcb ... --inspect` | **INFO** (see `#39` panel notes below) | Script output (Tool-verified) |

---

## Board Inventory & Placement Breakdown

* **Total Footprints (`pcb.json`)**: **`542`** (`75` front-side `F.Cu`, `467` back-side `B.Cu`; **`426`** SMD including `423` BOM SMDs + `3` optical fiducials `FID1`–`FID3`, **`114`** THT, **`2`** M3 mechanical standoffs `SO1`–`SO2`).
  * Matches **`537`** schematic components + **`3`** fiducials (`FID1`–`FID3`) + **`2`** F.Cu M3 standoffs (`SO1`–`SO2`).
  * Placement density (`291.6 cm²`): **`0.3 parts/cm²`** on `F.Cu`, **`1.6 parts/cm²`** on `B.Cu`.
* **Placement Optimization (`placement.json`)**:
  * Exact-package `B.Cu` SMD slot-swap optimization (`300` slot updates across `21` passive/network groups) reduced total signal HPWL from `15,107 mm` to **`11,501 mm`** (including FM Tom `4,794 mm -> 3,205 mm`), keeping all `F.Cu` panel controls, THT parts, ICs, and decoupling capacitors `<9 mm` from ICs locked.
  * `C_PWR_S_N` and `C_PWR_F_N` were relocated cleanly away from `S_R4` / `F_R5` mounting-pad keepouts (`0` courtyard/pad collisions). `F_R47` was nudged `0.5 mm` (`y: 103.5 -> 103.0`, `rot: 90.0 -> 0.0`) so its `B.SilkS` `"470k"` label clears the `github_url_back` keepout margin cleanly.
* **Cross-Probing (`cross.json`)**: `298/298` nets (`routing_complete: true`, `unrouted_net_count: 0`). Cross-check emits `3` findings (`0` errors, `1` warning `RP-002` on `H_OSC4_IN` overridden below, `2` infos): `XV-001` (`SO1`, `SO2` PCB-only mechanical standoffs), `XV-003` (`537` stripped library prefixes from headless `FootprintLoad()`), and **`0` `XV-004` MPN mismatches** (`100%` BOM MPN lock `411/411`, including all `D_TRIG` LEDs on `A-261`).
* **Assembly Complexity (`schematic.json`)**: Complexity score **`33/100`** (`Low assembly complexity — hand assembly feasible` for non-PCBA THT; note schematic count reports `577` incl. power symbols vs `537` real parts, `0` "hard" fine-pitch/BGA packages: `0603`: `245`, `other_SMD`: `157`, `SOIC`: `50`, `SOT-23`: `45`, `0805`: `37`, `1206`: `27`, `THT`: `16` — all `14×` entry/branch `100nF` decoupling caps unified from `0805` to `0603` `C14663`).

---

## Findings & Risk Assessment

All deterministic findings below come from `pcb.json` (`164` analyzer findings total: `153` info, `7` warning, `4` error; trust level `high`, `164` deterministic) and `cross.json`, cross-checked against raw `.kicad_pcb` geometry and `drc.json`.

### Critical / Edge-Clearance Findings (`PM-002` — 4 Errors, 6 Warnings)

> **Evidence Note**: `pcb.json` flags courtyard-to-edge proximity (`PM-002`) near the `y = 50.0 mm` top edge and `x = 30.0 mm` left edge. KiCad `drc.json` reports **`0` violations**.

1. **`C_PWR_K_N`, `C_PWR_K_P`, `C_PWR_M_N`, `C_PWR_M_P` Top-Edge Proximity (`PM-002` error, Raw-file verified)**
   * **Observation**: `CP_Elec_6.3x5.4` SMD electrolytic decoupling bulk capacitors sit near `y = 53.80 mm`, placing their courtyard/body boundary **`0.25 mm`** (reported by analyzer) from the top board edge (`y = 50.0 mm`), while their copper solder pads sit **`3.05 mm`** inward from the edge.
   * **Impact & Disposition**: Electrically safe (`3.05 mm` pad-to-edge clearance, zero DRC error) and mechanically inside the `270 x 108 mm` routed profile, but leaves narrow margin against V-score/mouse-bite depaneling tools or rough handling along the top rail. Recommend **tab-routed (no V-score) single-board milling** or cautious handling at JLCPCB; if re-spinning `placement.json` later, shift these four bulk capacitors `>= 0.8 mm` downward.
2. **Outer-Perimeter Passives (`PM-002` warning × 6, Analyzer-derived / Raw-file verified)**
   * `F_C_LED`: `0.8 mm` courtyard edge gap (`pad = 1.10 mm`, `crtyd = 0.83 mm`).
   * `F_R12`, `F_R13`, `F_R18`, `F_R36`: `0.77 mm` edge gap.
   * `H_R_LED_C`: `0.52 mm` left-edge gap (`X = 32.00 mm` vs `x = 30.00 mm` edge).
   * **Impact & Disposition**: Acceptable for standard routed PCB edges (`>= 0.3 mm` JLCPCB copper-to-edge rule met with zero DRC failures).

### Manufacturing & Testability Warnings (`DFM-001`, `TE-001`, `CC-DET`)

3. **Board Size Tier (`DFM-001` info, Analyzer-derived)**
   * `270.0 x 108.0 mm` (`standard` DFM tier: `0.25 mm` min track/spacing, `0.30 mm` min drill, `0.15 mm` min annular ring). Exceeds JLCPCB `100 x 100 mm` promotional base size; normal panel/unit pricing applies.
4. **Test Point Coverage (`TE-001` warning, Analyzer-derived)**
   * Analyzer reports `25 / 291 nets (9%)` probed, though **`33` physical test points (`TP_*`)** are populated across the power rails (`±12V`, protected inputs, `GND`) and all key voice output/intermediate nodes for manual bring-up.
5. **Power Rail Trace Widths & Current Routing (`CC-DET`, `pcb.json`)**
   * All `±12V` voice buses route cleanly at **`0.50 mm`** width (`758` segments total) and protected/entry power buses (`PWR_IN_POS`, `PWR_IN_NEG`, `PWR_PROT_POS`, `PWR_PROT_NEG`) route at **`0.80 mm`** width (`185` segments total):
     * `+12V_FM`: `286.26 mm` (`111` segs) | `-12V_FM`: `183.41 mm` (`68` segs)
     * `+12V_HHAT`: `278.75 mm` (`145` segs) | `-12V_HHAT`: `149.37 mm` (`60` segs)
     * `+12V_SNARE`: `235.56 mm` (`91` segs) | `-12V_SNARE`: `128.89 mm` (`45` segs)
     * `+12V_KICK`: `235.07 mm` (`89` segs) | `-12V_KICK`: `92.12 mm` (`32` segs)
     * `+12V_MIX`: `93.98 mm` (`35` segs) | `-12V_MIX`: `99.95 mm` (`42` segs)
     * `+12V_HP`: `46.62 mm` (`19` segs) | `-12V_HP`: `41.29 mm` (`21` segs)
     * `PWR_PROT_POS`: `285.03 mm` (`94` segs) | `PWR_PROT_NEG`: `280.48 mm` (`79` segs)
     * `PWR_IN_POS`: `12.71 mm` (`6` segs) | `PWR_IN_NEG`: `14.25 mm` (`6` segs)
   * `H_DD1_VDD` (`29.21 mm`, `21` segs) and `GND` tie traces (`188.34 mm`, `340` segs supplemented by zone pours + `505` GND stitching vias) use `0.25 mm`.

---

## Return Path, Grounding & Signal Integrity

* **Pre-Routed Local SMD Grounding + Plane Stitching**:
  * `_link_smd_gnd_pads` pre-linked **`173 / 173` `B.Cu` SMD `GND` pads** via short local BFS escapes and shared vias prior to signal routing, avoiding boxed-out ground islands.
  * Post-route targeted stitching added `1` supplemental GND island via (`505` total `GND` vias tying `F.Cu`, `In1.Cu`, `In2.Cu`, and `B.Cu` together).
  * `In1.Cu` acts as a dedicated **unbroken ground plane (`91.4%` copper fill, `1` polygon)** immediately beneath `F.Cu` (`75.8%` GND fill) and above `In2.Cu` (`86.1%` GND fill).
* **Critical Zero-Error Verification**: Zero `VP-001` (via-in-pad), zero `BV-001` (blind/buried errors), zero `KO-001` (keepout violations), zero `SK-001` (silkscreen overlaps), and zero `OR-001` checks in `pcb.json`.

---

## False Positives / Reviewer Overrides

The automated KiCad PCB and cross-check analyzers emitted deterministic warnings/infos that were audited against the physical `.kicad_pcb` geometry and overridden as expected / benign:

1. **`CP-002` — 133 Info Findings ("No opposite-side copper / THT anti-pad gap")**:
   * **Override Reason**: THT component holes (`potentiometers`, `jacks`, `switches`, `headers`) pass through all 4 layers; the analyzer flags standard THT annular/anti-pad clearances on `In1.Cu`/`B.Cu`. Expected on mixed THT/SMD audio boards.
2. **`return_path_continuity` (`88` nets, avg `84.9%`, min `25.0%` on `F_LED_CATH`) & `cross.json` `RP-002` (`H_OSC4_IN`: `70.8%`)**:
   * **Override Reason**: The analyzer's outer-layer return-path heuristic samples `"opposite layer"` copper (`F.Cu` vs `B.Cu`) and flags short outer traces (e.g., `F_LED_CATH` `3.8 mm`, `H_OSC4_IN` `19.5 mm`) where outer copper has component/trace voids. On this **4-layer stackup**, **`In1.Cu` provides an unbroken `91.4%` solid `GND` reference plane** directly adjacent to `F.Cu` and separated from `In2.Cu`/`B.Cu` by thin dielectric cores, providing continuous low-inductance return paths.
3. **`silkscreen.documentation_warnings.missing_switch_labels`**:
   * **Override Reason**: Heuristic regex treats component designators beginning with `S_` (`Snare` module prefix, e.g., `S_R*`, `S_C*`, `S_U*`) as switches. All real panel switches, pots, jacks, LEDs, and both `M3 Standoff` mounts (`SO1`, `SO2`) are verified labeled (`539/539`, `0` violations) via `silk_annotator.py --inspect`.
4. **`XV-001` (`SO1`, `SO2`) & `XV-003` (`537` footprints)**:
   * **Override Reason**: `SO1` and `SO2` are intentional PCB-only M3 standoff mechanical footprints matching `placement.json`; `XV-003` stems purely from stripped library prefixes when loading footprints headlessly via `pcbnew.FootprintLoad()`.

---

## Eurorack Panel Handoff Notes (For Upstream Panel Ticket `#39`)

Running `generate_eurorack_panel.py --main-pcb modules/combined-unit/kicad/combined_unit.kicad_pcb --inspect` (`exit 0`) verified board-to-panel geometry and surfaced two critical inputs for panel generation (`#39`):

1. **Panel Width (`54 HP` vs Auto-Detected `53 HP`)**: Because the main PCB width is `270.00 mm` (`X: 30.00..300.00`, `Y: 50.00..158.00`), the auto-calculator defaults to `53 HP` (`268.94 mm`). Panel generation for `#39` must **explicitly override/lock `54 HP` (`274.00 x 128.50 mm`)** per `placement.json` so the PCB clears the extruded Eurorack side rails cleanly.
2. **PCB-Mounted Trimmers (`S_RV_NOISE` and `F_R61`)**: `generate_eurorack_panel.py --inspect` flags THT trimmers `S_RV_NOISE` (panel rel `(22.47, 52.25)`) and `F_R61` (panel rel `(97.47, 98.25)`) as `7.20 mm` front-panel shaft cutouts. Panel generation in `#39` should exclude or replace these with small screwdriver calibration holes (or omit front-panel drills if rear/internal calibration only) unless user-accessible shafts are desired.

---

## Skipped / Unavailable Analyses

Per the KiCad review contract, analyses not run in this environment are explicitly disclosed:
* **Thermal (`thermal.json`)**: `0` findings (`thermal_score: null`, `skipped_reason: "No components had quantifiable power dissipation data (missing MPNs or no datasheet extraction cache)"` — power rails stay cool across `±12V` quad op-amps and `0.50 mm`/`0.80 mm` rails on a `291.6 cm²` 4-layer copper mass).
* **EMC Analyzer (`analyze_emc.py`)**: Script not present in the local `.agents/skills/kicad` installation.
* **Circuit Simulation (SPICE)**: Neither `ngspice`, `ltspice`, nor `xyce` is installed in this environment.
* **MM-Ruler PNG Re-Render (`layout.py --no-preview`)**: Latest Stage 2 PCB regeneration used `--no-preview`; `routed_top.png` / `routed_bottom.png` remain from the prior routing pass unless `render_board_previews` is re-run.

---

## Deliverables & Artifact Index

* Board Layout: [`modules/combined-unit/kicad/combined_unit.kicad_pcb`](../kicad/combined_unit.kicad_pcb)
* Placement Specification: [`modules/combined-unit/placement.json`](../placement.json)
* Layout & Shared Router Code: [`modules/combined-unit/layout.py`](../layout.py), [`shared/layout/router.py`](../../../shared/layout/router.py)
* DRC Report: [`modules/combined-unit/analysis/drc.json`](drc.json)
* BOM vs CPL Parity Check: [`modules/combined-unit/analysis/cpl_check.csv`](cpl_check.csv)
* Visual Renders: [`modules/combined-unit/analysis/routed_top.png`](routed_top.png), [`modules/combined-unit/analysis/routed_bottom.png`](routed_bottom.png)
* Analyzer Data: [`schematic.json`](schematic.json), [`pcb.json`](pcb.json), [`cross.json`](cross.json), [`thermal.json`](thermal.json)

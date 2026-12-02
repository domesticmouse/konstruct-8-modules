# Standalone Modules (`modules/*/kicad/*.pdf`) vs. Reference Schematics (`schematics/`) — Exhaustive Comparison

> **Scope**: Primary-source comparison of all five Moritz Klein × Erica Synths **Reference schematics** in [`schematics/`](../../schematics/) (`kick-drum.pdf` / `EDUKICK2.sch` v2.0, `snare-drum.pdf` / `EDUSNAR2.sch` v2.1, `hi-hat.pdf` / `EDUHHAT2.sch` v2.1, `fm-drum.pdf` / `EDUFMD2.sch` v2.0, `output-mixer-2.pdf` / `EMIXDR1.sch` v1.0, plus their extracted `schematics/*.md` descriptions) against the five rebuilt **Standalone module** schematic PDFs ([`modules/kick-drum/kicad/kick_drum.pdf`](../../modules/kick-drum/kicad/kick_drum.pdf), [`modules/snare-drum/kicad/snare_drum.pdf`](../../modules/snare-drum/kicad/snare_drum.pdf), [`modules/hi-hat/kicad/hi_hat.pdf`](../../modules/hi-hat/kicad/hi_hat.pdf), [`modules/fm-drum/kicad/fm_drum.pdf`](../../modules/fm-drum/kicad/fm_drum.pdf), and [`modules/output-mixer-2/kicad/output_mixer_2.pdf`](../../modules/output-mixer-2/kicad/output_mixer_2.pdf)), cross-verified against each module's `.kicad_sch`, `.net`, JLCPCB BOM/CPL CSVs, `analysis/erc.json`, `analysis/schematic.json`, and locked **Design spec**.
> **Terminology**: Follows [`GLOSSARY.md`](../../GLOSSARY.md) (**Voice**, **Mixer**, **Reference schematic**, **Standalone module**, **Combined unit**, **Design spec**).
> **Companion Audit**: See [`docs/research/combined-unit-vs-reference-schematics.md`](combined-unit-vs-reference-schematics.md) for the **Combined unit** comparison.

---

## Classification Taxonomy

Every difference documented below is tagged with one of two categories:

- **[Cat 1] Intentional Rebuild / Design-Spec Improvement & Errata Resolution**: Per-module modernization locked in each **Design spec** and [`docs/standards/shared-module-standards.md`](../standards/shared-module-standards.md) (`B.Cu` SMD baseline, `TL074H` consolidation, `OPA1688IDR` headphone driver, `CD40106BM`, `35 V` THT radial bulk electrolytics, WIMA MKS2 box film caps, `C0G`/`NP0` audio/filter ceramics, `BAT54S` dual-rail clamps, manual `TRIG` buttons, `D_TRIG`/`D_SIG` LEDs, grounded pot `MP` brackets, `RH-5001` DNP test points, and **Reference schematic** errata fixes).
- **[Cat 2] Undocumented, Subtle, or Potentially Hazardous Differences**: Unintended regressions vs. locked **Design specs**, electrical hazards (such as reverse `V_EBO` breakdown or capacitive trigger loading), subtle BOM/design nuances, **Reference schematic** PDF-vs-`.md` discrepancies, rebuilt PDF visual/presentation glitches, and stale companion analysis docs.

---

## 1. Executive Summary & High-Level Totals

### 1.1 Component Count & Parity Reconciliation

| Module | Reference Schematic (`schematics/*.pdf`) | Rebuilt Standalone (`*.net` / `.kicad_sch` / `.pdf`) | Rebuilt Breakdown (`SMD` + `Manual THT` + `DNP THT`) | JLCPCB BOM / CPL Parity | ERC & Netlist Parity |
| --- | :---: | :---: | :---: | :---: | --- |
| **Kick Drum** | **106** (`67` active + `39` TP/proto) | **93** *(+3 PCB fiducials `FID1–FID3`)* | `65` SMD + `19` Manual THT + `9` DNP THT | `65/65` SMD BOM/CPL parity | `0` ERC violations; `50/50` nets + `XS4.TN` NC (**100%**) |
| **Snare Drum** | **92** (`88` BOM + `4` TPs) | **111** | `84` SMD (`30` rows: `59` Basic + `25` Ext) + `16` Manual THT + `11` DNP THT | `84/84` SMD BOM/CPL parity | `0` ERC violations; `61/61` pin-groups + `3` NC (**100%**) |
| **Hi-Hat** | **97** (`94` BOM + `3` TPs) | **117** | `92` SMD (`38` rows: `63` Basic + `29` Ext) + `15` Manual THT + `10` DNP THT | `92/92` SMD BOM/CPL parity | `0` ERC violations; `66/66` pin-groups + `XS5.TN` NC (**100%**) |
| **FM Drum** | **130** (`121` BOM + `9` TPs) | **154** | `120` SMD (`39` rows: `91` Basic + `29` Ext) + `19` Manual THT + `15` DNP THT | `120/120` SMD BOM/CPL parity | `0` ERC violations; `90/90` nets + `XS5.TN` NC (**100%**) |
| **Output Mixer 2** | **81** (`73` core + `4` B2B + `2` TP + `2` pads) | **89** | `54` SMD (`17` rows: `43` Basic + `11` Ext) + `27` Manual THT + `8` DNP THT | `54/54` SMD BOM/CPL parity | `0` ERC violations; `52/52` PCB nets + `2` NC (**100%**) |
| **Totals** | **506** | **564** | **415** SMD + **96** Manual THT + **53** DNP THT | **100% BOM/CPL parity** | **0 ERC violations; 100% `.kicad_sch` ↔ `.net` ↔ `.pdf`** |

> [!NOTE]
> Every `.kicad_sch` ↔ `.net` comparison reports **0 `PWR_FLAG` leaks** into BOMs/netlists, and all DNP test points (`TP*`, plus Snare `VT2_THT`) carry `(dnp yes)` and `(in_bom no)` in `.kicad_sch` and are properly excluded from JLCPCB BOM and CPL CSVs.

### 1.2 Core Synthesis & Summing Verdict

Across all four **Voices** and the **Mixer**, **zero unintended passive-value, op-amp `+`/`-` input polarity, BJT E/B/C pinout, diode polarity, electrolytic polarity, or potentiometer CW/CCW wiring errors** were found in the core synthesis or summing stages. Every rebuilt `.pdf` matches its `.kicad_sch` and `.net` 100%.

### 1.3 Priority Category 2 Findings Summary

| Severity | Module | Scope | Summary of Issue | Root Cause / Reference |
| :---: | --- | --- | --- | --- |
| **CRITICAL** | **Kick Drum** | `R35` (`100Ω`), `VD12`, `C14` (`1 µF`), `VT2.E`, `C8A/B`, `D_TRIG` | **Unbuffered `C14` (`1 µF`) LED stretcher loads `TRIG_PULSE` directly**: `C14` sits *upstream* of buffer `VT6`, increasing direct capacitive load on `VT2.E` `5.5×–6.5×` (`220 nF → 1.22–1.44 µF`). Drops `+5 V` accented `C8` peak **`-34%..-51%`**, collapses Accent contrast (`+9.4 dB → +4.7 dB`), and leaves **`D_TRIG` completely dark (`0 mA`) on `+3.3 V` triggers**. | `shared/circuits/blocks.py` (`led_indicator`) |
| **CRITICAL** | **Snare Drum** | `VT5` (`BC858B`), `R46` (`100k`), `R29`, `C14` | **Continuous `~11 V` reverse `V_EBO` breakdown on `VT5` risks idle white-noise hiss**: New `+12 V` normalling `R46` holds `VT5.B` at `+11.45 V` against `C14 ≈ 0 V` at idle with no series blocking diode (`|V_EBO|_max = 5 V`). Reverse avalanche (`~35 µA` unpatched, `122–209 µA` at `+10–12 V` CV) charges `C14` / feeds `VD7`/`VT4` → continuous noise bleed. | `shared/circuits/snare_drum.py` (`R46`, `VT5`) |
| **CRITICAL** | **Hi-Hat** | `VT3` (`BC858B`), `VT4` (`BC848B`), `R50` (`100k`), `U1D` | **Missing `protect_bjt_vebo` diodes (`VD13`/`VD14`) cause continuous `V_EBO` avalanche**: `shared/circuits/hi_hat.py` leaves `protect_bjt_vebo=False`. Rail-to-rail `U1D` (`-11.4 V`) pulls `TRIG_LEVEL` to `-6.22 V` (`> 6.0 V` `VT4` abs max) while `R50` holds `VT3.B` at `+11.5 V` (**`17.77 V` open-circuit reverse bias**, `~60 µA` avalanche unpatched, `~119 µA` at `+10 V` `ACC`). | `shared/circuits/hi_hat.py`, `shared/circuits/blocks.py` |
| **HIGH** | **Snare Drum** | `VT1` (`BC858B`), `VT3` (`BC848B`), `R45` (`100k`), `U2A` | **Missing `protect_bjt_vebo` diodes + false idle triggering on `+10–12 V` `ACC`**: `VT3` sees `-6.16..-6.25 V > 6.0 V` abs max; `VT1` sees `17.7 V` reverse bias unpatched (`~60 µA` avalanche); patching `+10–12 V` `ACC` pulls `TRIG_LEVEL` to `+0.74..+1.81 V`, turning `VT3` ON continuously at idle. | `shared/circuits/snare_drum.py`, `shared/circuits/blocks.py` |
| **HIGH** | **Snare Drum** | `VD9`, `C_LED` (`1 µF`), `VT3.E`, `U2B`, `D_TRIG` | **`C_LED` (`1 µF`) direct on `TRIG_PULSE` (`0 Ω` series) + dim unaccented `D_TRIG`**: Triples direct load on `VT3.E` (`470 nF → 1.47 µF`), starving `+5 V` (`40–53%`) and `+3.3 V` (`~0.75 V`) triggers. Also **(MED-HIGH)**: unaccented `U2B.7` reaches only `1.5–2.23 V` (`0–0.13 mA` in `D_TRIG`). | `shared/circuits/snare_drum.py` (`snare_led_driver`) |
| **HIGH** | **Hi-Hat** | `VT5` (`BC858B`), `VD7` (`BAT54S`), `R41`, `R4`, `C22` | **Unprotected `VT5` reverse `V_EBO` causes idle hi-hat drone above `~7.5 V` `DECAY CV`**: Inherited from `EDUHHAT2.sch`; `VD7` clamps at `+11.85 V`, allowing `+10 V` `DECAY CV` with short `DECAY` to charge `C22` to `~+3.1 V` continuously. | `shared/circuits/hi_hat.py` |
| **HIGH** | **FM Drum** | `VT4` (`BC858B`), `VT6` (`BC848B`), `R64` (`100k`), `U2A` | **Missing `V_EBO` protection on `ACC`/`TRIG`**: Idle `U2A.1 = -11.3 V` vs. `R64` `+11.5 V` creates **`22.8 V` open-circuit reverse bias** across `VT4` (`~301 µA` unpatched, `0.61–0.94 mA` with `+5–10 V` `ACC`) and pulls `VT6.B` to `-8.29 V > 6 V` abs max. | `shared/circuits/fm_drum.py` (`fm_trigger_accent`) |
| **HIGH** *(Ref Erratum)* | **Output Mixer 2** | [`schematics/output-mixer-2.pdf`](../../schematics/output-mixer-2.pdf) vs. `.md` & `C11` | **Undocumented `EMIXDR1.sch` PDF bug & `.md` mis-transcription on `C11` (`1 µF`)**: Reference PDF draws `C11` between `DRIVE` (`R10` wiper) and `DA2D.12` (`+`) with **no DC bias resistor to `GND`** (floating JFET input bug) and DC-couples `INSERT_FX_IN` straight to `R30`/`DA2B.5`. Both `output-mixer-2.md` and rebuilt `output_mixer_2.pdf` place `C11` between `INSERT_FX_IN` and `R30`/`U2B.5` (fixing the bug silently). | `schematics/output-mixer-2.pdf`, `schematics/output-mixer-2.md` |
| **MEDIUM** | **Kick Drum** | `VD15` (`B5819W`), `VD14` (`1N4148WS`), `VT1`, `VT3` | **`VD15` leakage defeats DC blocking + `VD14` narrows Accent range**: `B5819W` (`8–100 µA` `I_R` @ `25–75 °C`) pulls `VT3.E` into reverse avalanche on positive `PITCH CV` (thermal pitch-floor drift). `VD14` (`~0.60 V`) raises unaccented `TRIG_PULSE` `+30%` (`1.42 V → 1.85 V`, `-2.3 dB` contrast). | `shared/circuits/kick_drum.py`, `shared/circuits/blocks.py` |
| **MEDIUM** | **Hi-Hat / FM Drum** | `C_LED` (`330 nF` / `1 µF`), `R_LED_CHG` (`100R`), `D_TRIG` | **`C_LED` attack-phase loading & `+3.3 V` unaccented LED dropout**: Drops accented `C22` (Hi-Hat) `-17%..-25%` and `C19` (FM) `-10%..-14.3%`; `+3.3 V` unaccented triggers leave `D_TRIG` dark (`0 mA`) on both. | `shared/circuits/blocks.py`, `shared/circuits/hi_hat.py`, `shared/circuits/fm_drum.py` |
| **MEDIUM** | **FM Drum** | `U2B`, `U2C`, `U2D`, `R61` (`100k`), `R56` (`1 MΩ`), `VT12` | **Bipolar VCA offset-null range runs out for `U2D` `V_os ≤ -2 mV`**: `±10.0 µA` limit through `R56 = 1 MΩ` plus `+3.3 µA` baseline `VT12` current leaves `V_os = -2..-4 mV` (within `TL074H` `±4 mV` spec) un-nullable (up to `-2.4 V` thump). | `shared/circuits/fm_drum.py` (`R56`) |
| **MEDIUM** | **FM Drum** | `VT13`, `VT2`, `VT7`, `VT3`, `VT8`, `VT5` | **Inherited reverse `V_EBO` stress** (aggravated `+1.1–1.5 V` by `TL074H` `±11.3 V` rails): `VT13` (`DECAY CV > ~7 V` → idle VCA bleed/drone), `VT2`/`VT7` (`-11.3 V` 50% duty), `VT3`/`VT8` (`16–17 V` peaks), `VT5`. | `shared/circuits/fm_drum.py` |

---

## 2. Per-Module Detailed Comparisons

### 2.1 Kick Drum — `EDUKICK2.sch` ([`schematics/kick-drum.pdf`](../../schematics/kick-drum.pdf)) vs. [`modules/kick-drum/kicad/kick_drum.pdf`](../../modules/kick-drum/kicad/kick_drum.pdf)

#### Component Count & Allocation

| Category | Reference (`EDUKICK2.sch`) | Rebuilt (`kick_drum.net` / `.kicad_sch`) | Delta / Notes |
| --- | :---: | :---: | --- |
| **Op-Amp ICs** | `2` (`DA1`, `DA2` `TL072`) | `1` (`U1` `TL074H`, SOIC-14, 5 units) | Consolidated (`4` op-amp channels preserved) |
| **BJTs** | `5` (`3× BC548`, `2× BC558`) | `6` (`4× BC848B`, `2× BC858B`, SOT-23) | `+VT6` LED driver; explicit `B`-bin |
| **Diodes** | `9` (`2× 1N5819`, `7× 1N4148`) | `15` (`3× B5819W`, `2× BAT54S`, `10× 1N4148WS`) | `+VD10/11` manual TRIG, `+VD12` LED, `+VD13/14/15` `V_EBO` |
| **Fixed Resistors** | `24` (`R8–R31`) | `31` (`29× 0603`, `2× 1206` `R14`/`R15`) | All `R8–R31` values identical; `+R32–R38` |
| **Potentiometers** | `7` (`R1–R7`) | `7` (`R1–R7`, Alpha `RD901F`, `MP→GND`) | Exact values & tapers (`B1M, B250k, B100k×2, B10k, B50k, A100k`) |
| **Capacitors** | `15` (`2` elec, `6` `0.1µF`, `7` signal/timing) | `16` (`2` THT elec, `2` THT WIMA film, `4` `0603`, `8` `0805`) | `-C15`; `C8`→`C8A+C8B`; `+C5B`; `C14` reused as `1µF` LED cap |
| **Connectors / Panel** | `5` (`XP1`, `XS1–XS4`) | `8` (`J_PWR`, `XS1–XS4`, `SW1`, `SW2`, `D_TRIG`) | `+SW1` (`SWEEP`), `+SW2` (`TRIG`), `+D_TRIG` (`3 mm` LED) |
| **Test Points / Proto** | `39` (`TP1–TP3` + `36` proto/rail pads) | `9` (`TP1–TP6`, `TP_P12`, `TP_N12`, `TP_GND` DNP) | Proto grid stripped; `9× RH-5001` marked `(dnp yes)` |
| **Total Schematic Parts** | **106** (`67` active + `39` TP/proto) | **93** (`65` SMD + `19` Manual THT + `9` DNP THT) | `+3` PCB fiducials (`FID1–FID3`) = `96` PCB footprints; `65/65` BOM/CPL parity |

#### Core Pin-to-Pin Verification
- **Power Supply**: `XP1` → `J_PWR` (`1,2=-12V`, `3..8=GND`, `9,10=+12V`); `VD1` (`2/A=PWR_IN_POS`, `1/K=PWR_PROT_POS`) → `R14` (`10R 1206 0.25W`) → `+12V`; `VD2` (`1/K=PWR_IN_NEG`, `2/A=PWR_PROT_NEG`) → `R15` (`10R 1206 0.25W`) → `-12V`; `C1` (`1/+=+12V`, `2/-=GND`) and `C2` (`1/+=GND`, `2/-=-12V`) upgraded `47µF/16V → 47µF/35V` THT radial (`A-6764`); `C3`/`C4`/`C6`/`C7` `100nF 50V X7R 0603`.
- **Op-Amp Mapping (`2× TL072 → 1× TL074H`)**: `DA1A (1,2,3) → U1A (1=RES_OUT, 2(-)=RES_INV_IN, 3(+)=RES_TRIG_IN)`; `DA1B (7,6,5) → U1B (7=DECAY_FB_OUT, 6(-)=DECAY_INV_IN, 5(+)=GND)`; `DA2A (1,2,3) → U1C (8=DIST_OUT, 9(-)=DIST_INV_IN, 10(+)=TONE_OUT)` (symmetric non-inverting soft-clipper); `DA2B (7,6,5) → U1D (14=TRIG_COMP_OUT, 13(-)=TRIG_THRESH, 12(+)=TRIG_DIFF)`; `U1E (4=+12V, 11=-12V)`.
- **Pots, Switches & Jacks**: Alpha `RD901F` (`1=CCW, 2=W, 3=CW, MP=GND`): `R1–R5, R7` match `EDUKICK2.sch` **100%**; `R6` (`TONE`) intentionally flipped (`1+2=RES_OUT`, `3=TONE_OUT`). `SW1` (`Dailywell 2MS1`, `2=COM, 1=GND, 3=PITCH_ENV_CAP`) switches `C8B`; `SW2` (`TS-1112F`) pinout verified. `XS1` (`TRIG`: `TN=GND`), `XS3` (`PITCH CV`: `TN=GND`), `XS4` (`OUT`: `TN=NC`) match reference; `XS2` (`ACC`) upgraded from `TN=NC` to `TN=+12V` via `R34` (`100k`).

#### Category 1: Intentional Rebuild Improvements & Errata Fixes
Verified against [`docs/specs/kick-drum.md`](../specs/kick-drum.md) and [`docs/standards/shared-module-standards.md`](../standards/shared-module-standards.md):
1. **Power Entry Hardening & Op-Amp Consolidation**: `47 µF/35 V` THT bulk caps (`C1`/`C2`), `10R 1206`, `B5819W` Schottkys, shrouded `J_PWR`, and `2× TL072 → 1× TL074H` (retiring `C15`).
2. **`C8` Dual-Value Resolution (`SW1` `SWEEP`)**: Permanent `C8A` (`220 nF` WIMA MKS2) + SPDT `SW1` switching `C8B` (`220 nF` WIMA MKS2) between `GND` (`SHORT = 220 nF`) and `PITCH_ENV_CAP` (`LONG = 440 nF`, `-6.4%` vs. `470 nF` alt).
3. **`C9` (`5.6 nF`) Retained + `C0G`/`NP0` Upgrade**: Resolves manual BOM omission of `C9`; upgrades all `≤ 15 nF` timing/tank/filter caps (`C5`, `C5B`, `C9–C13`) to `0805 50 V 5%` `C0G`/`NP0`.
4. **`R6` (`TONE`) Rotation Reversed to CW-Bright**: `R6` rewired so full CCW = `50 kΩ` (`~212 Hz` dark) and full CW = `0 Ω` (bright).
5. **Manual `TRIG` Push-Button (`SW2`)**: Dedicated parallel differentiator (`R32=1k`, `R33=100k`, `C5B=10nF`, `VD10`) diode-OR'd via `VD11` into `TRIG_DIFF` (zero diode drop on external `XS1`; 1:1 `C5B`/`C5` divider delivers `+5.32 V` peak `>> 2.84 V` threshold when `XS1` is unpatched).
6. **`ACC` Normalling & Dual-Rail `BAT54S` Clamps**: `XS2.TN` pulled to `+12 V` via `R34` (`100k`); `VD3` and `VD5` upgraded to `BAT54S` (`A1=GND, K2=+12V, COM=signal`), with `VD5` moved upstream of `R3` onto `PITCH_CV_POT`.
7. **`VT2` `V_EBO` Protection (`VD13`)**: `1N4148WS` (`A=GND, K=TRIG_LEVEL`) clamps idle `TRIG_LEVEL` at `~-0.6 V` instead of `-6.0 V`.
8. **Test Points & Pot Grounding**: `36` proto pads stripped to `9×` DNP `RH-5001` loops; all `7` pot `MP` pins grounded; `XS1` renamed `TRIGG → TRIG`.

#### Category 2: Undocumented, Subtle, or Potentially Hazardous Findings
1. **[CRITICAL] Unbuffered `C14` (`1 µF`) + `R35` (`100 Ω`) LED Stretcher Loads `TRIG_PULSE` (`VT2.E`) Directly** (`shared/circuits/blocks.py:260-306`):
   - Contrary to `docs/specs/kick-drum.md` ("zero load touches `C8` or the resonator excitation path"), `C14` (`1 µF`) sits **upstream** of `VT6` behind only `R35 = 100 Ω`, increasing direct capacitance on `VT2.E` `5.5×–6.5×` (`220 nF → 1.22–1.44 µF`; `τ_charge` shifts from `~41 µs` to `~330–490 µs` across `BC848B` `h_FE = 200–290`).
   - **Transient ODE simulation (`V_rail = ±11.45 V`, `V_th = 2.84 V`)**:
     - **`+5 V` Accented, `SHORT` (`220 µs`)**: `TRIG_PULSE` peak drops `4.84 V → 3.41 V` (`-30%`); `C8` peak drops `4.21 V → 2.77 V` (`-34%`); `C14` reaches `1.99 V` (`D_TRIG` `2.85 mA`).
     - **`+5 V` Accented, `LONG` (`220 µs`, `h_FE=290/200`)**: `TRIG_PULSE` drops to `3.20 / 2.73 V`; `C8` drops to `2.55 / 2.07 V` (`-39%..-51%`).
     - **`+5 V` Unaccented, `SHORT`**: `TRIG_PULSE` `1.42 V` (ref) → `1.72 V` (rebuilt); `C14` peaks at `0.86 V` (`D_TRIG` dim `0.46 mA`, `< 9 ms`).
     - **`+3.3 V` Accented (`58 µs`)**: `C8` drops `3.13 V → 1.78 / 1.40 V` (`-43%..-55%`); **`C14` peaks at `0.54 / 0.42 V < V_BE` (`0.65 V`), leaving `D_TRIG` completely OFF (`0.00 mA`)** and failing Bench Check #2.
     - **`+10 V` Accented, `SHORT` (`491 µs`)**: `C8` drops `4.24 V → 3.59 V` (`-15%`).
   - Collapses Accent/Unaccented dynamic ratio on `+5 V` triggers from `2.96×` (`+9.4 dB`) to `1.72×` (`+4.7 dB`).
2. **[MEDIUM] `VD15` (`B5819W`) High Reverse Leakage Defeats DC `V_EBO` Blocking on `VT3`** (`shared/circuits/kick_drum.py:78-84`): `B5819W` `I_R` is `~8–10 µA` typ @ `25 °C` (`~80–100 µA` @ `75 °C`, `1 mA` max @ `40 V`) — `1,000×–10,000×` higher than `VT3`'s (`BC858B`) B-E leakage. At idle under positive `PITCH CV` (`+5..+12 V`), `VD15` pulls `VT3_EMIT` down into reverse `V_EBO` breakdown (`~5–7 V`), leaking `8–100 µA` into `C8A` (`PITCH_ENV_CAP`) and causing thermal pitch-floor drift. Replace with small-signal `BAT54` (`I_R ≈ 0.05 µA`).
3. **[MEDIUM] `VD14` (`1N4148WS`) Adds `~0.60 V` to Accent Shunt** (`shared/circuits/blocks.py:230-235`): Raises unaccented `ACC_EMIT_R` from `0.65 V` to `1.25 V`, boosting unaccented `TRIG_PULSE` `+30%` (`1.42 V → 1.85 V`, compressing Accent dynamic range by `~2.3 dB`). A `BAT54` cuts this shift by `~3×`.
4. **[LOW] `SW2` Contact Bounce & Stale Docs**: `SW2` (`TS-1112F`) lacks Schmitt/debounce (`R33·C5B = 1.0 ms`; slow bounce `>1.5 ms` can double-trigger `U1D`). `docs/specs/kick-drum.md:158` omits `C1`/`C2` from its CPL-exclusion summary; `analysis/design_review.md` (Nov 30) cites stale `67` SMDs, blank `D_TRIG` MPN, and mislabels `U1C` as "asymmetric"/"inverting".

#### Rebuilt PDF Visual Glitches ([`kick_drum.pdf`](../../modules/kick-drum/kicad/kick_drum.pdf))
Verified against `.kicad_sch` coordinates:
1. **Zone 1 (`R16` / `R9` `GND`)**: `R9` `GND` text `(111.76, 127.00)` collides directly with `R16.Reference` `(111.76, 125.73)`.
2. **Zone 2 (`TP4` / `C9` wire)**: Vertical wire `(237.49, 58.42)→(237.49, 40.64)` slices through `TP4` and `PITCH_ENV` text.
3. **Zone 4 (`R6` `B50k`)**: Wiper jumper crosses directly through `R6.Value` (`B50k` at `(284.48, 209.55)`).
4. **Zone 4 (`C13` / `R7.MP` `GND`)**: Horizontal wire `(313.69, 182.88)→(323.85, 182.88)` slices through `#PWR041` `GND` text.
5. **Zone 1 cramped baselines**: `R13` and `VT2` `BC848B` share baseline under `TP1` (`TRIG_COMP_OUT`); `VT1` and `VD14` `1N4148WS` sit side-by-side on the same baseline.
6. **Title block**: `Date:` field is blank.

---

### 2.2 Snare Drum — `EDUSNAR2.sch` ([`schematics/snare-drum.pdf`](../../schematics/snare-drum.pdf)) vs. [`modules/snare-drum/kicad/snare_drum.pdf`](../../modules/snare-drum/kicad/snare_drum.pdf)

#### Component Count & Allocation

| Category | Reference (`EDUSNAR2.sch`) | Rebuilt (`snare_drum.net` / `.kicad_sch`) | Delta & Breakdown |
| --- | :---: | :---: | --- |
| **Op-Amp ICs** | `3` (`DA1–DA3` `TL072`, 6 ch) | `2` (`U1–U2` `TL074H`, 8 ch) | `-1` IC (`+2` ch used for `U1B` HPF, `U2B` LED) |
| **Transistors (`VT*`)** | `7` (`5× BC548`, `2× BC558`) | `7` (`4× BC848B`, `2× BC858B`, `1× BC548B` DNP) | `0` (`-VT7`, `+VT2_THT` DNP TO-92) |
| **Diodes (`VD*`)** | `8` (`2× 1N5819`, `6× 1N4148`) | `12` (`2× B5819W`, `3× BAT54S`, `7× 1N4148WS`) | `+4` (`+VD9–VD11`, `+VD_TCV`; `VD4/VD6` → `BAT54S`) |
| **Fixed Resistors** | `37` (`R6–R42`) | `44` (`42× 0603`, `2× 1206` `R9`/`R10`) | `+7` (`-R18,-R38`, `+R18A,+R43–R46,+R_LED* ×4`) |
| **Pots / Trimmers** | `5` (`R1–R5`) | `6` (`5×` 9 mm THT `R1–R5`, `1×` SMD `RV_NOISE`) | `+1` (`RV_NOISE` `50k` 3×3 mm trimmer) |
| **Capacitors** | `22` (`C1–C22`) | `22` (`2×` THT elec, `1×` THT film, `19×` SMD) | `0` (`-C21,-C22`, `+C1B,+C_LED`) |
| **Connectors / Panel** | `6` (`XP1`, `XS1–XS5`) | `8` (`J_PWR`, `XS1–XS5`, `SW1`, `D_TRIG`) | `+2` (`+SW1`, `+D_TRIG`) |
| **Test Points (`TP*`)** | `4` (`TP1–TP4` `A–D`) | `10` (`TP1–TP7`, `TP_P12`, `TP_N12`, `TP_GND` DNP) | `+6` (`+TP5–TP7`, `+3` rail TPs) |
| **Total Unique Parts** | **92** (`88` BOM + `4` TPs) | **111** (`84` SMD + `16` Manual THT + `11` DNP THT) | **+19** (`30` SMD rows; `84` CPL rows; `16` THT: `C6,C7,C10,D_TRIG,J_PWR,R1–R5,SW1,XS1–XS5`) |

#### Core Pin-to-Pin Verification
- Every analog stage — bridged-T body (`U2C`/`C11`/`C13`/`R22`/`R1`/`R24`/`R25`), decay feedback inverter (`U2D`/`R28`/`R30`/`R3`/`R23`), attack pitch transient & Tune CV buffer (`VD8`/`R33`/`R2`/`C18`/`R32`/`VT6`/`U1D`/`R4`/`XS2`), avalanche noise (`VT2`/`R15`/`C10`/`U1A`), BJT swing VCA (`C12`/`R27`/`VT4`/`C15`/`VD7`/`C16`/`R5`/`C14`/`R29`/`VT5`), Sallen-Key HPF (`C17`/`C19`/`R35`/`R37`/`C20`, buffered by `U1B`), and inverting mixer (`U1C`/`R39–R42`/`XS5`) — matches `EDUSNAR2.sch` pin-for-pin (**61/61** pin-groups + `3` explicit NCs `VT2.3`, `VT2_THT.1`, `XS5.TN`).
- `RV_NOISE` verified `3=R18A, 1+2=GND` (CW = higher noise gain); `VD8.A` verified on `TRIG_PULSE` (`VT3.E`) per `EDUSNAR2.sch`.

#### Category 1: Intentional Rebuild Improvements & Errata Fixes
Verified against [`docs/specs/snare-drum.md`](../specs/snare-drum.md) and [`docs/standards/shared-module-standards.md`](../standards/shared-module-standards.md):
1. **Power Entry Hardening**: `J_PWR`, `B5819W` (`VD1`/`VD2`), `10R 1206 0.25 W` (`R9`/`R10`), `47 µF/35 V` THT radial (`C6`/`C7`, `A-6764`), `6× 100 nF 0603` decoupling (`C2–C5`, `C8`, `C9`; `C21`/`C22` dropped with `DA3`).
2. **`2× TL074H` Op-Amp Consolidation (`U1`, `U2`, all 8 channels used)**: `U1A`=noise preamp, `U1B`=Sallen-Key HPF unity buffer (replaces `VT7` + `R38` `22k` to `-12V`, removing `-0.65 V` DC offset and `-12V` static draw), `U1C`=mixer, `U1D`=Tune CV buffer, `U2A`=trigger comparator, `U2B`=`2.5×` LED driver, `U2C`=bridged-T body, `U2D`=decay inverter.
3. **Avalanche Noise Mitigation (`VT2`, `VT2_THT`, `R18A`, `RV_NOISE`)**: Populated `BC848B` (`SOT-23`) + parallel DNP `VT2_THT` (`BC548B` `TO-92`); `R18` (`22k`) replaced by `R18A` (`10k`) + `RV_NOISE` (`50k` `JER33X-1-54`, `A_v = 17.7×` CCW → `101×` CW).
4. **Manual `TRIG` Push-Button (`SW1`)**: Dedicated parallel differentiator (`R43=1k`, `R44=100k`, `C1B=10nF`, `VD10`, `VD11`) delivering `+5.35 V` peak (`> 2.84 V` threshold) with zero diode drop on `XS4`.
5. **Input Clamping & Normalling Upgrades**: `BAT54S` (`VD4`, `VD6`, `VD_TCV`); `XS1.TN` (`ACC`) and `XS3.TN` (`SNAPPY CV`) pulled to `+12 V` via `R45`/`R46` (`100k`); `XS4` (`TRIG`) & `XS2` (`TUNE CV`) `TN=GND`; `XS5` `TN=NC`.
6. **Dielectrics & Pot Grounding**: `C10` (`1 µF`) WIMA MKS2; `C11–C13` (`33 nF`) `1206` `C0G`; `C1, C1B, C15–C17, C19, C20` `0805` `C0G`; `C14, C18` (`470 nF`) `1206` X7R; `R1–R5` (`B1k, B5k, B250k, B100k, A100k`) `MP→GND`.

#### Category 2: Undocumented, Subtle, or Potentially Hazardous Findings
1. **[CRITICAL] `VT5` (`BC858B`) Continuous Reverse `V_EBO` Breakdown & Idle White-Noise Bleed** (`shared/circuits/snare_drum.py`):
   - `R46` (`100k` to `+12 V`) holds `VT5.B` (`SNAPPY_CV_BASE`) continuously at `+11.45 V` while `C14` (`SNAPPY_ENV`) sits near `0–0.7 V` at idle (`~10.8–11.45 V` reverse `V_BE > 5.0 V` abs max). Unlike `EDUSNAR2.sch` (where `XS3.SW = NC`), `VT5` enters continuous E-B reverse avalanche (`V_(BR)EBO ≈ 6.5–8.0 V`), injecting `~34.6 µA` unpatched (and `122–209 µA` with `+10–12 V` CV patched) into `C14` / `VD7` / `VT4` → **continuous audible white-noise hiss bleed at idle** and chronic `hFE` degradation. Fix: add a series blocking diode in `SNAPPY_EMIT` (like Kick's `VD15`).
2. **[HIGH] `VT1` (`BC858B`) & `VT3` (`BC848B`) Reverse `V_EBO` Breakdown + False Idle Triggering on `+10–12 V` `ACC`** (`shared/circuits/snare_drum.py:519`):
   - `protect_bjt_vebo` is left `False`. At idle, rail-to-rail `U2A.1` (`~-11.3 V`) pulls `TRIG_LEVEL` (`VT3.B`) to `-6.16..-6.25 V` (`> 6.0 V` `VT3` abs max).
   - Unpatched `VT1.B = +11.45 V` (`R45`) creates `17.7 V` reverse bias (`~60 µA` avalanche).
   - **Patched with `+10 V` to `+12 V` `ACC`**: `VT1` reverse avalanche (`V_(BR)EBO ≈ 6.5–7.0 V`) pulls `VT1.E` to `+3.0..+5.0 V`, driving `TRIG_LEVEL` to **`+0.74 V` (at `+10 V` `ACC`) and `+1.81 V` (at `+12 V` `ACC`)** — turning `VT3` **ON continuously at idle** (`TRIG_PULSE ≈ +1.16 V` DC) and bleeding charge into `C14`, `C18`, and `C_LED`. Fix: set `protect_bjt_vebo=True`.
3. **[HIGH] `C_LED` (`1 µF`) Direct Capacitive Load on `TRIG_PULSE` (`0 Ω` Series)** (`shared/circuits/snare_drum.py`):
   - `VD9` + `C_LED` (`1 µF`) connect directly to `VT3.E` with zero series resistor, tripling load (`470 nF → 1.47 µF`; `τ` slows from `85 µs` to `268 µs` typ / `400 µs` at `h_FE=200`).
   - **`+5 V` trigger (`202 µs`)**: `C14` & `TRIG_PULSE` reach only **`40–53%`** (vs. `91%` stock).
   - **`+3.3 V` trigger (`40 µs`)**: `1 - e^(-40/268) = 14%` → **`C14` & `TRIG_PULSE` peak at `~0.75 V`** (vs. `~2.0 V` stock), barely above `VD7`'s `0.65 V` drop — Snappy noise and body/attack collapse. Fix: scale `C_LED` down (`47–100 nF` + `330 kΩ`) behind `1–2.2 kΩ` series resistance.
4. **[MEDIUM-HIGH] Unaccented `D_TRIG` LED Barely Glows / Dark**: At `ACC = 0 V`, `TRIG_PULSE ≤ 1.57 V`; subtracting `VD9` (`~0.68 V`) leaves `LED_ENV ≤ 0.89 V` (`~0.6–0.8 V` on `200 µs` `+5 V`), so `U2B.7` (`2.5×`) reaches `1.5–2.23 V` against `D_TRIG` `V_F = 2.0–2.2 V` → **`I_LED = 0–0.13 mA`** (contradicting spec's `~1.2 mA`). Fix: Schottky `VD9` + higher `U2B` gain (`~3.5–4×`).
5. **[LOW] Stale Docs, HPF `Q` Typo & Naming**: `analysis/design_review.md` & `schematic_review.md` (Nov 30) quote `86` SMDs / `31` rows and misstate `RV_NOISE` pins (`1=R18A, 2=GND, 3=GND` vs. actual `3=R18A, 1+2=GND`). Docs quote HPF `Q ≈ 0.47`, whereas true `Q = 0.5·√(100k/22k) = 1.07` (`0.47` is damping ratio `ζ`). `SW1` internal nets are named `SW2_*`.

#### Rebuilt PDF Visual Glitches ([`snare_drum.pdf`](../../modules/snare-drum/kicad/snare_drum.pdf))
1. **Zone 2 (`VT2` & `VT2_THT`)**: `NOISE_RAW` wire (`Y=45.72`) runs straight through both `"VT2"` and `"VT2_THT"` labels; DNP `×` crosses `VT2_THT` `"BC548B"`.
2. **Zone 2 (`VT4`)**: Vertical `NOISE_VCA_COL` wire (`X=302.26`) cuts through `"BC848B"`, crowding `C15`.
3. **Zone 3 (`VT6`)**: Vertical `VT6_BASE` wire (`X=353.06`) cuts through `"BC848B"`.
4. **Zones 2–3 (`R1–R5` `MP`/`GND`, `VD4`/`VD6`/`VD_TCV`)**: Upward `GND` symbols on `R2.MP`/`R3.MP` sit between ref and value (`B5k`/`B250k`), crowding `"ATTACK"`/`"DECAY"` headers; `"Mounting"` and `BAT54S` pin labels (`A1`/`K`/`COM`) crowd wires.
5. **Minor border/wire touch-ups**: `T_MID` skims top of `U2C` (`Y=167.64`); `±12V` `PWR_FLAG`s sit on Zone 4 right border (`X=152.40`); blank `Date:`; omitted pot rotation/dielectric/explicit `"DNP"` text labels.

---

### 2.3 Hi-Hat — `EDUHHAT2.sch` ([`schematics/hi-hat.pdf`](../../schematics/hi-hat.pdf)) vs. [`modules/hi-hat/kicad/hi_hat.pdf`](../../modules/hi-hat/kicad/hi_hat.pdf)

#### Component Count & Allocation

| Category | Reference (`EDUHHAT2.sch`) | Rebuilt (`hi_hat.net` / `.kicad_sch`) | Delta |
| --- | :---: | :---: | --- |
| **Total Parts** | **97** (`94` active/passive + `3` TPs `TP1–TP3`) | **117** (`92` SMD + `15` Manual THT + `10` DNP TPs) | `+20` (`-5` retired, `+25` added) |
| **SMD (`B.Cu`)** | `0` | **92** (`63` Basic + `29` Extended; `38` BOM rows; `92` CPL rows) | `+92` |
| **Manual THT** | `94` | **15** (`C12`, `C13`, `C16`, `D_TRIG`, `J_PWR`, `R1–R4`, `SW1`, `XS1–XS5`) | `-79` |
| **DNP THT** | `0` (`TP1–TP3` pads) | **10** (`TP1–TP7`, `TP_P12`, `TP_N12`, `TP_GND` `RH-5001`) | `+10` |
| **Connected Nets** | `57` (+ `2` NC: `XS1.SW`, `XS5.SW`) | `66` (+ `1` NC: `XS5.TN`) | `+9` |

Retired (`5`): `DA1`, `DA2`, `C19`, `C20`, `XP1`. Added (`25`): `U1`, `J_PWR`, `VD_TCV`, `SW1`, `R48`, `R49`, `C10B`, `VD9`, `VD10`, `R50`, `R_LED_CHG`, `VD11`, `C_LED`, `R_LED_DIS`, `VT7`, `R_LED_E`, `R_LED_C`, `D_TRIG`, `TP4–TP7`, `TP_P12`, `TP_N12`, `TP_GND`.

#### Core Pin-to-Pin Verification
- Every connection across all 6 `CD40106BM` oscillators (`DD1A–F`, `R5–R10`, `C1–C6`, `R12–R17`, `R20`), op-amps (`U1A=DA1A` MFB BPF, `U1B=DA1B` Tune diff/starve, `U1C=DA2A` Sallen-Key HPF, `U1D=DA2B` trigger comp), MFB BPF (`C7=100pF, R24=100k, C9=C11=330pF, R26=820k, R3=B10k, R29=4.7k`), BJT VCA (`C16, R33, VT2, R36, C21, VD6`), decay envelope (`VD8, C22, R40, R4, R41, VT5, VT6, R42`), HPF (`C23, C24, R43–R47, XS5`), pot `1=CCW/2=W/3=CW`, BJT E/B/C, diode polarities, and `C12`/`C13` electrolytic polarities matches `EDUHHAT2.sch` with **zero core errors**. (Hi-Hat uses `XS3` `DECAY CV` for choke/open-hat, matching the reference.)

#### Category 1: Intentional Rebuild Improvements & Errata Fixes
Verified against [`docs/specs/hi-hat.md`](../specs/hi-hat.md) and [`docs/standards/shared-module-standards.md`](../standards/shared-module-standards.md):
1. **`R2` (`TUNE CV`) Erratum Locked to `B10k`**: Resolves boxed note on `EDUHHAT2.sch` (`Ignore Silkscreen that says B100k !!!`); production MFB BPF values preserved.
2. **TI `CD40106BM` Lock & `R11` Raised `39k → 51k`**: Locks `DD1` to TI `CD40106BM96` (`C38184`); `R11 = 51k` keeps `DD1_VDD_min ≈ 3.17 V ≥ 3.0 V` TI floor (`VDD_CTRL_min ≈ 3.88 V` open-circuit).
3. **Op-Amp Consolidation (`2× TL072 → 1× TL074H`)**: Retires `C19`/`C20`; rail-to-rail output extends `DD1_VDD_max` from `~8.7 V` to `~10.1 V`.
4. **Power Entry & Dielectrics**: Shrouded `J_PWR`, `B5819W` (`VD2`/`VD3`), `10R 1206` (`R27`/`R28`), `47 µF/35 V` THT radial (`C12`/`C13`), `100 nF 0603` (`C8, C14, C15, C17, C18`), `C1–C6` `1206 C0G`, `C16` (`1 µF`) WIMA MKS2, `C22` (`470 nF`) `1206` X7R.
5. **Manual `TRIG`, Normalling, `BAT54S` Clamps, `D_TRIG`, TPs**: `SW1` parallel differentiator (`R48/R49/C10B/VD9/VD10`); `XS1.TN` (`ACC`) pulled to `+12 V` via `R50` (`100k`); `VD5`/`VD7`/`VD_TCV` `BAT54S`; `VT7`/`D_TRIG` current-sink LED; `R1–R4.MP → GND`; `10×` DNP `RH-5001` TPs.

#### Category 2: Undocumented, Subtle, or Potentially Hazardous Findings
1. **[CRITICAL] Missing `protect_bjt_vebo` (`VD13`/`VD14`) Causes Continuous Reverse `V_EBO` Avalanche on `VT3` & Overstress on `VT4`** (`shared/circuits/hi_hat.py:460`):
   - `U1D` (`-11.4 V` idle) pulls `TRIG_LEVEL` (`VT4.B`) to `-6.22..-6.27 V` (`> 6.0 V` `VT4` abs max).
   - Adding `R50` (`100k` to `+12 V` on `XS1.TN`) pulls `VT3.B` (`BC858B`, `|V_EBO|_max = 5.0 V`) to `+11.5 V` unpatched (**`17.77 V` open-circuit reverse `V_EB`**, `3.5×` abs max; `11.27 V` at `+5 V` `ACC`; `6.27 V` at `0 V` `ACC`), causing continuous E-B avalanche (`~60 µA` unpatched, pulling `ACC_BASE` to `~+5.4 V`; `~119 µA` at `+10 V` `ACC`). Fix: pass `protect_bjt_vebo=True`.
2. **[HIGH] Unprotected Reverse `V_EBO` on `VT5` (`BC858B`, `DECAY CV` Clamp) Causes Idle Drone Above `~7.5 V` CV** (`shared/circuits/hi_hat.py:266-292`): Inherited from `EDUHHAT2.sch`; `VD7` (`BAT54S`) clamps `VT5.B` at `+11.85 V`, not `≤ +5 V`. With `C22 = 0 V` at idle and `+10 V` on `XS3` (`R4` CCW), `VT5` avalanches and charges `C22` continuously to `~+3.1 V` (`ENV_BUF_OUT ≈ +2.5 V`), opening `VT2` into a continuous metallic drone.
3. **[MEDIUM] `D_TRIG` LED Stretcher (`R_LED_CHG=100R`, `C_LED=330nF`) Loads `TRIG_PULSE` (`-17%..-25%` Peak `C22`) & Under-Drives Unaccented Flashes** (`shared/circuits/blocks.py:260-306`):
   - During the short trigger pulse (`219 µs` @ `5 V`, `57 µs` @ `3.3 V`), `C_LED` (`+70%` transient capacitance on `VT4.E`) drops accented `C22` peak by **`-16.8%..-21.9%`** (`5 V` trig) and **`-23.7%..-25.3%`** (`3.3 V` trig).
   - Unaccented (`ACC = 0 V`), three silicon drops cap `C_LED` at `~0.90–0.95 V`, yielding only `0.45–0.64 mA` on `5–10 V` triggers (spec claims `1.4 mA`) and **`0.00 mA` (dark)** on `3.3 V` unaccented triggers.
4. **[LOW] Stale Docs, Symbol Filter & Datasheet Filename**: Nov 30 `schematic_review.md`/`design_review.md` still cite `94` SMDs / `39` rows; `docs/specs/hi-hat.md:160` omits `C12`/`C13` from its CPL-exclusion summary; `DD1` inherits KiCad `4xxx:40106` `DIP?14*` filter and `HEF40106B` URL (`CD40106BM96`/`C38184` in BOM are correct).

#### Rebuilt PDF Visual Glitches ([`hi_hat.pdf`](../../modules/hi-hat/kicad/hi_hat.pdf))
Zero text-to-text overlaps, but **6 wire-through-text crossings** and minor nits:
1. **Block 5 (`J_PWR`)**: `"Eurorack_Power_2x5"` crosses vertical `PWR_IN_NEG` wire (`x = 312.42`).
2. **Blocks 1, 3, 4 (`VD_TCV`, `VD5`, `VD7`)**: Vertical `+12V` wires pass through rotated `BAT54S` labels.
3. **Block 1 (`TP5`)**: `"DD1_VDD"` crosses/grazes vertical `DD1_VDD` wire (`x = 144.78`).
4. **Block 3 (`R35`)**: `"100k"` grazes horizontal `TRIG_LEVEL` wire (`y = 203.2`).
5. **Title block / Misc**: Blank `Date:`; `U1D` splits `Ref`/`Val` unlike `U1A–U1C`; pots omit `CW`/`CCW` notes; oscillators omit `261–123 Hz` labels.

---

### 2.4 FM Drum — `EDUFMD2.sch` ([`schematics/fm-drum.pdf`](../../schematics/fm-drum.pdf)) vs. [`modules/fm-drum/kicad/fm_drum.pdf`](../../modules/fm-drum/kicad/fm_drum.pdf)

#### Component Count & Allocation

- **Reference (`EDUFMD2.sch`)**: **130** total RefDes (`121` circuit parts + `9` TPs `TP1–TP9`; `C14`/`C15` skipped; `77` nets incl. `NC`).
- **Rebuilt (`fm_drum.net` / `.kicad_sch`)**: **154** unique parts (**`120` SMD** = `91` Basic + `29` Extended across `39` BOM rows, `120/120` in `cpl_check.csv`; **`19` Manual THT** = `C4, C5, C19, J_PWR, R1–R6, XS1–XS5, SW1–SW3, D_TRIG`; **`15` DNP THT** = `TP1–TP9, TP_P12, TP_N12, TP_GND, TP_TRIG, TP_ACC, TP_VCA`), **`90` routed nets** + `XS5.TN` NC (`0` ERC violations).

#### Core Pin-to-Pin Verification
- **100% pin-to-pin functional match** across dual hard-synced VCOs, pitch CV floor + pitch envelope, diode sine shaper + dynamic timbre + click, XOR diode-bridge ring mod + Sallen-Key HPF, decay envelope, `BC848B` VCA (`VT12`), and output stage.
- **Op-Amp Consolidation (`TL074 + TL072 → 2× TL074H`, `U1`, `U2`)**: `U1A–D` match `DA1A–D` pin-for-pin; `U2A = DA2A` (trigger comp); `U2B` (`+DECAY_ENV_BUF`, feeds `TP7`) + `U2C` (`-1×` inverter via `R66=R67=100k 1%`, `DECAY_ENV_INV`); `U2D = DA2B` (transimpedance VCA).
- **Pot & Trimmer Verification**: Alpha `RD901F` (`R1–R6`, `A100k, A100k, B1M, B250k, B100k, A500k`, `MP→GND`) match `EDUFMD2.sch`; `TC33X-2-104E` trimmer `R61` (`1=CCW=+DECAY_ENV_BUF, 2=W, 3=CW=-DECAY_ENV_BUF`) inverts through `U2D` so CW shifts `VCA_OUT` positive as specified.

#### Category 1: Intentional Rebuild Improvements & Errata Fixes
Verified against [`docs/specs/fm-drum.md`](../specs/fm-drum.md) and [`docs/standards/shared-module-standards.md`](../standards/shared-module-standards.md):
1. **Power Entry Hardening**: Shrouded `J_PWR`, `B5819W` (`VD7`/`VD9`), `10R 1206 0.25 W` (`R34`/`R35`), `47 µF/35 V` THT radial (`C4`/`C5`, `A-6764`), `6× 100 nF 0603` (`C6/C7/C9/C10/C12/C13`), plus `TP_P12`/`TP_N12`/`TP_GND`.
2. **Bipolar VCA DC-Offset Null**: Replaced unipolar `2 MΩ` `R61` (which loaded `C19` and only cancelled one polarity) with `U2B`/`U2C` bipolar buffers spanning `R61` (`100k` `TC33X`) → `R56` (`1 MΩ`) → `U2D.13`.
3. **Manual `TRIG` (`SW3`)**: Parallel differentiator (`R62=1k`, `R63=100k`, `C1B=10nF`, `VD21`, `VD22`) driving `TRIG_DIFF` to `+5.35 V` peak (`pw ≈ 491 µs`) with `0 V` drop on external `XS1`.
4. **Input Clamps, `ACC` Normalling & LED**: `XS2.TN` pulled to `+12 V` via `R64` (`100k`); `VD_ACC`, `VD_DCV`, and `R65` (`1k`) + `VD_TCV` (`BAT54S`); `R_LED_CHG` (`100R`) → `VD_LED` → `C_LED` (`1 µF`) → `10k`/`22k` divider → `VT14` (`BC848B`, `R_LED_E=560R`, `R_LED_C=220R`, `D_TRIG`).
5. **Passives, `B`-Bin BJTs & TPs**: Explicit `B`-bin `9× BC848B` + `5× BC858B` (`VT12` verified `BC848B`), `17× 1N4148WS`, `0805 C0G` for `≤ 15 nF`, `1206` X7R for `C3` (`470 nF`), WIMA MKS2 `1 µF` for `C19`, `1%` `0603` resistors, `R22 = 3.3k` locked, `15×` DNP `RH-5001` TPs (`TP7` moved to buffered `U2B.7`).

#### Category 2: Undocumented, Subtle, or Potentially Hazardous Findings
1. **[HIGH] Continuous Idle Reverse `V_EBO` Avalanche on `VT4` (`BC858B`) & `VT6` (`BC848B`)** (`shared/circuits/fm_drum.py`):
   - `fm_trigger_accent` lacks `protect_bjt_vebo` diodes (`blocks.py` already has them). Idle `U2A.1 = -11.3 V` (`TL074H`) vs. `R64` `+11.5 V` puts **`22.8 V` open-circuit reverse bias** across `VT4` (`V_EBO(max) = -5 V`): unpatched `VT4` avalanches (`~301 µA` continuous, pulling `TRIG_LEVEL` to `-8.29 V > 6 V` `VT6` abs max and avalanching `VT6` too); patched `+5–10 V` `ACC` forces `~0.61–0.94 mA` continuous reverse avalanche (`99%` duty cycle); patched `0 V` `ACC` forces `~300 µA`.
2. **[MEDIUM] `C_LED` (`1 µF` via `100 Ω`) Capacitive Loading on `TRIG_ACC_PULSE` & `3.3 V` Unaccented LED Dropout**:
   - Contrary to `docs/specs/fm-drum.md` ("zero loading on `C17` or `C19`"), `C_LED` in parallel with unballasted `C19` (`1 µF`) during the trigger pulse drops `V(C19)` peak by **`-10.0%`** (`9.79 V → 8.81 V` on `5 V` accented `219 µs`) and **`-14.3%`** (`6.87 V → 5.89 V` on `3.3 V` accented `57 µs`).
   - On **`3.3 V` unaccented triggers**, `V(C_LED)` reaches only `0.62 V` (`VT14.B = 0.43 V < V_BE`) → **`D_TRIG` stays dark (`0 mA`)**; on `5 V` unaccented triggers, `I_LED ≈ 0.77 mA` (below spec's `~1.0 mA`). Peak transient `I_C(VT6)` reaches `~209 mA` (near `BC848B` `200 mA` pulse limit).
3. **[MEDIUM] Bipolar VCA Offset-Null Range (`R56 = 1 MΩ`) Insufficient for `U2D` `V_os ≤ -2 mV`**:
   - `±10 V` across `R56 = 1 MΩ` delivers at most **`±10.0 µA`** to `U2D.13`. Because `VT12` injects `+3.33 µA` baseline current at `V_os = 0 mV`, solving Ebers-Moll across `TL074H` `V_os` (`±1 mV` typ, **`±4 mV` max**) gives `I_E = +10.11 µA` at `V_os = -2 mV`, `+13.64 µA` at `-3 mV`, and `+17.26 µA` at `-4 mV` (**cannot null**, leaving up to `-2.40 V` thump). Lowering `R56` to `470 kΩ` (`±21 µA`) or `330 kΩ` (`±30 µA`) covers the full `±4 mV` spec.
4. **[MEDIUM] Inherited Reverse `V_EBO` Stress on `VT13`, `VT2`, `VT7`, `VT3`, `VT8`, `VT5`**:
   - `VT13` (`BC858B`, `DECAY CV > ~6.5–7 V` at idle with short `DECAY`) avalanches into `C19`, causing **continuous idle VCA bleed/drone**; `VT2`/`VT7` see `-11.3 V` (50% duty); `VT3`/`VT8` see `16–17 V` peaks; `VT5` sees `6–7 V` when `TUNE 1` is CCW under `+11.5 V` `TUNE CV`.
5. **[LOW] Stale Docs, Blank `Date:`, & `BAT54S` Filename**: Nov 30 `schematic_review.md`/`design_review.md` still report `122` SMD / `32` THT (pre-Dec 2 `C4`/`C5` THT migration); blank `Date:` in title block; cached `BAT54SLT1G_..._SOT-323.pdf` filename says `SOT-323` (`C19726` and PDF content are `SOT-23`).

#### Rebuilt PDF Visual Glitches ([`fm_drum.pdf`](../../modules/fm-drum/kicad/fm_drum.pdf))
1. **Zone 2 (`R36`/`GND`, `R31`/`TRIG_RAW`)**: `R36` `51k` overlaps `GND` beneath `U1D`; `R31` `1M` and `TRIG_RAW` crowd upper wire.
2. **Zone 1 (`R27`/`TP_ACC`)**: `R27` `100k` overlaps `TP_ACC`/`TRIG_ACC_PULSE` below `VT6`.
3. **Zone 2 (`R1`/`R28`)**: `R28` `33k` overlaps `R1` `A100k`/`TUNE 1` and wiper wire.
4. **Zone 3 (`VD13`/`C17`, `R38`/`VT9`)**: `VD13` `1N4148WS` overlaps `C17` `5.6nF`; `R38` fuses visually with `VT9` `BC858B`.
5. **Zones 2–3 (`VT3`, `VT8`, `VT10`)**: `BC848B` labels cross transistor bodies/wires.
6. **Zone 1 Header**: `+12V` above `SW3` clips `"1."` of section header.
7. **Misc**: `TRIG_ACC_PULSE` touches `R_LED_CHG`; pot `MP` pins overlap `GND` symbols; `-12V` on `R16` clips `VT1`; `J_PWR` `Eurorack_Power_2x5` crosses box bottom; blank `Date:`.

---

### 2.5 Output Mixer 2 — `EMIXDR1.sch` ([`schematics/output-mixer-2.pdf`](../../schematics/output-mixer-2.pdf)) vs. [`modules/output-mixer-2/kicad/output_mixer_2.pdf`](../../modules/output-mixer-2/kicad/output_mixer_2.pdf)

#### Component Count & Allocation

| Category | Reference (`EMIXDR1.sch`) | Rebuilt (`output_mixer_2.net` / `.kicad_sch`) | Delta & Notes |
| --- | :---: | :---: | --- |
| **ICs** | `3` (`2× TL074`, `1× NJM4556AD`) | `3` (`2× TL074H` SOIC-14, `1× OPA1688IDR` SOIC-8) | `0` (`DA1–DA3 → U1–U3`) |
| **Diodes** | `4` (`VD1–2` `1N5819`, `VD3–4` `1N4148`) | `5` (`VD1–2` `B5819W`, `VD3–4` `1N4148WS`, `VD_INS` `BAT54S`) | `+1` (`VD_INS`) |
| **Fixed Resistors** | `31` (`R11–R41`) | `35` (`29× 0603`, `4× 1206 0.5 W`, `2× 1206 0.25 W`) | `+4` (`R11B`, `R12B`, `R_INS_PROT`, `R_LED`) |
| **Capacitors** | `14` (`C1–C14`) | `16` (`4× 47µF/35V` THT, `1× 1µF` WIMA THT, `3× C0G` `0805`, `8× 100nF` `0603`) | `+2` (`C1B`, `C2B`) |
| **Potentiometers** | `10` (`R1–R9` `A100k`, `R10` `B100k`) | `10` (`R1–R9` `A100k` `A-7784`, `R10` `B100k` `A-7791`, `RV9012NO`) | `0` (all `MP→GND`) |
| **Jacks / Power / LED** | `11` (`8×` mono, `2×` TRS, `XP1`) | `12` (`8× WQP-PJ398SM`, `2× WQP-PJ366ST`, `J_PWR`, `D_SIG`) | `+1` (`D_SIG` `Tayda_A-1076` bipolar R/G) |
| **Test Points / B2B / Pads** | `8` (`TP1–2`, `XP2/XS11`, `XP3/XS12`, `X1–2`) | `8` (`TP_P12, TP_N12, TP_GND, TP1, TP2, TP_SEND, TP_INS, TP_POST` DNP) | B2B headers & chassis pads removed |
| **Total Parts** | **81** (`73` core + `4` B2B + `2` TP + `2` pads) | **89** (`54` SMD + `27` Manual THT + `8` DNP THT) | **+8** (`17` BOM rows; `54` CPL rows; `27` THT in `tayda_tht_bom.md`) |

#### Core Pin-to-Pin Verification
- Every stage — split rails (`±12V_MIX`, `±12V_HP`), inputs & pots (`XS1–XS4`, `XS7`, `R1–R9` `1=CCW/2=W/3=CW`, `MP=GND` verified against `RV9012NO` footprint), 5-ch main summer (`U1A`, `-1×`), pre-fader aux send (`U1B`/`U1C`, `+1×`), parallel diode overdrive (`U1D`, `R24`, `VD3`/`VD4`, `R27`/`R28`, `+7.67×`), crossfade (`R10`, `U2D`), normalled Insert FX + clamp (`XS8`, `XS9`, `C11`, `R30`, `R_INS_PROT`, `VD_INS`, `U2B`), repurposed `SIG` LED buffer (`U2A`, `R_LED`, `D_SIG`), dual-mono line out (`U2C`, `XS10`, `+0.33×`), and dual-mono headphone driver (`U3A/B` `OPA1688IDR`, `XS5`, `-0.33×`) — passes with **0 CRITICAL / 0 HIGH / 0 MEDIUM circuit bugs**.
- **`C11` (`1 µF`) Placement**: Rebuilt `output_mixer_2.pdf` places `C11` at `XS9.T → C11 → POST_INS_AC (R30 to GND) → R_INS_PROT (1k) → POST_INS_CLAMP (VD_INS) → U2B.5`, matching `schematics/output-mixer-2.md` and Manual p. 19 and fixing the floating-input bug in `schematics/output-mixer-2.pdf` (see Section 3).

#### Category 1: Intentional Rebuild Improvements & Errata Fixes
Verified against [`docs/specs/output-mixer-2.md`](../specs/output-mixer-2.md) and [`docs/standards/shared-module-standards.md`](../standards/shared-module-standards.md):
1. **Single-PCB Consolidation**: Eliminates `XP2`/`XS11` (`1×16`), `XP3`/`XS12` (`1×20`), `*_C` aliases, and `X1`/`X2` chassis pads.
2. **Split Post-Schottky Headphone Rails**: Shared `VD1`/`VD2` (`B5819W`) feeding `±12V_MIX` (`R11`/`R12` `10R 1206 0.5 W`, `C1`/`C2` `47 µF/35 V` THT `A-6764`, `C3`/`C4` `100 nF`) and `±12V_HP` (`R11B`/`R12B` `10R 1206 0.5 W`, `C1B`/`C2B` `47 µF/35 V` THT `A-6764`).
3. **Op-Amp & Headphone Driver Modernization**: `2× TL074 → 2× TL074H`; `NJM4556AD` (`300 mW` `DMP-8` thermal trap) → `OPA1688IDR` (`SOIC-8`, `C206212`, `±75 mA`, `1.08 W`); `R38`/`R39` (`10R`) upgraded to `1206 0.25 W`.
4. **Repurposed `U2A` `SIG` LED & `VD_INS` Clamp**: Unused `DA2A` becomes unity buffer driving bipolar `D_SIG` (`Tayda_A-1076`) via `R_LED = 1k`; `R_INS_PROT` (`1k`) + `VD_INS` (`BAT54S` to `±12V_MIX`).
5. **Dielectrics, Tall-Trimmer Pots, TRS Jacks & TPs**: `C11` WIMA MKS2; `C12–C14` `0805 C0G`; `R1–R10` `RV9012NO-PA25B7.0` (`MP→GND`); `XS5`/`XS10` `WQP-PJ366ST`; `8×` DNP `RH-5001` TPs.

#### Category 2: Undocumented, Subtle, or Potentially Hazardous Findings (`LOW` Only)
1. **`D_SIG` Drawn with Unipolar `Device:LED` Symbol** *(LOW)*: `Tayda_A-1076` is bipolar R/G (`3ARG4HWC`), but schematic uses single-arrow `Device:LED` (`2/A → 1/K`) without documenting Red/Green polarity.
2. **`VD_INS` (`BAT54S`) Warm Reverse Leakage on `101 kΩ` `POST_INS_CLAMP`** *(LOW)*: Schottky `I_R` (`≤ 2 µA` @ `25 °C`, rising to `~10–20 µA` @ `55–60 °C`) across `R30 + R_INS_PROT = 101 kΩ` means a `1–3 µA` D1/D2 mismatch can shift `POST_INS_BUF` by `~100–300 mV` DC (`~33–100 mV` DC at `PHONES`).
3. **`±12V_HP` Rail & Symbol/BOM Nits** *(LOW)*: `±12V_HP` has no dedicated `TP*` or separate entry ceramics (relies on `C9`/`C10` at `U3`, electrically fine); `U3` (`OPA1688IDR`) instantiates pin-identical `OPA1678` symbol; `10R 1206` uses two MPNs (`C874067` `0.5 W` vs. `0.25 W` on `R38`/`R39`); schematic uses abbreviated labels (`LVL 1–4`, `LINE`, `PHONES`) vs. panel manifest.
4. **Stale Pre-THT Docs** *(LOW)*: Nov 30 `schematic_review.md`/`design_review.md` cite `58` SMDs / `18` rows, stale pot tapers (`R5–R8 B100k`, `R10 A100k`, `RD901F`), typo `C11 -> R24/VD_INS`, and `72.34 kHz` instead of `219.2 kHz` (`R35`/`C12`).

#### Rebuilt PDF Visual Glitches ([`output_mixer_2.pdf`](../../modules/output-mixer-2/kicad/output_mixer_2.pdf))
1. **Zone 4 (`C1B`/`C2B` `GND`)**: `#PWR039` and `#PWR040` stack two `"GND"` labels at exact coordinate `(74.93, 228.60)`.
2. **Zone 4 (`U3C` `OPA1688IDR`)**: Text crosses Zone 4 right border (`x = 162.56`).
3. **Zone 3 (`VD4` `1N4148WS`)**: Crosses vertical feedback wire `(327.66, 45.72)–(327.66, 59.69)`.
4. **Zone 4 (`J_PWR`)**: `"J_PWR"` sits on pin 9–10 wire; `"Eurorack_Power_2x5"` crosses pin 1–2 and `GND` wires.
5. **Zone 4 (`TP_P12` & `PWR_FLAG`s)**: `"+12V_MIX"` crosses hidden-label `PWR_FLAG` stub; all 5 `PWR_FLAG`s hide ref/value.
6. **Misc**: `C14` nearly touches Zone 6 header; blank `Date:` in title block; unipolar `LED` graphic for `D_SIG`.

---

## 3. Reference PDF (`schematics/*.pdf`) vs. `schematics/*.md` Discrepancies

| Reference Pair | Severity | Discrepancies Found |
| --- | :---: | --- |
| [`output-mixer-2.pdf`](../../schematics/output-mixer-2.pdf) vs. [`output-mixer-2.md`](../../schematics/output-mixer-2.md) | **HIGH** | **Mis-transcribes `C11` (`1 µF`) placement (directly verified on PDF):** `EMIXDR1.sch` PDF draws `C11` between `DRIVE` (`R10` wiper) and `DA2D.12` (`+`) with **no DC bias resistor to `GND`** (floating JFET input bug) and DC-couples `INSERT_FX_IN` straight to `R30` (`100 kΩ`) + `DA2B.5`. `output-mixer-2.md` (and rebuilt `output_mixer_2.pdf`) instead place `C11` between `INSERT_FX_IN` and `R30`/`U2B.5` — silently fixing the floating-input bug, though undocumented as a PDF erratum. |
| [`kick-drum.pdf`](../../schematics/kick-drum.pdf) vs. [`kick-drum.md`](../../schematics/kick-drum.md) | **MEDIUM** | BOM (`106` items) & netlist (`38` nets + `NC`) are 100% accurate, but 3 prose errors exist: line 104 claims `R6` (`TONE`) `50 kΩ` (`212 Hz`) is at CCW (it is at **CW** in the PDF); line 97 says `VD6` clamps negative-going recovery (PDF shows `VD6.A=CLICK_NODE, VD6.K=GND`, clamping **positive** edges); line 90 retains an unedited self-correction (*"—wait: VT1 is a PNP..."*). |
| [`fm-drum.pdf`](../../schematics/fm-drum.pdf) vs. [`fm-drum.md`](../../schematics/fm-drum.md) | **LOW** | BOM (`130`) & netlist (`77`) are 100% accurate; 2 prose inaccuracies: line 124 reverses `VT9` (PNP) ring-mod current direction (conventional current enters `VT9.E` and exits `VT9.B`); line 129 reverses `VT12` thump polarity into inverting `DA2B`. |
| [`snare-drum.pdf`](../../schematics/snare-drum.pdf) vs. [`snare-drum.md`](../../schematics/snare-drum.md) | **TRIVIAL** | Zero electrical errors; PDF misspells `"33nF,Flim"` on `C12`/`C13` (cleaned in `.md`); `XS5.SW` lacks red `×` NC marker on PDF; line 103 calls `BODY_OUT` "higher-impedance" (low-Z op-amp out, higher voltage); PDF visually confirms `VD8.A` taps `TRIG_PULSE` (`VT3.E`). |
| [`hi-hat.pdf`](../../schematics/hi-hat.pdf) vs. [`hi-hat.md`](../../schematics/hi-hat.md) | **NONE** | Zero electrical or netlist discrepancies across all `97` BOM items and `58` nets. |

---

## 4. Cross-Module Tooling & Companion Documentation Drift

1. **Stale Pre-Dec-2 Analysis Reviews**: All five `modules/*/analysis/schematic_review.md` and `design_review.md` files (dated `2026-11-30`) predate the Dec 2 THT radial electrolytic migration (`47 µF/35 V` `A-6764`) and still quote older SMD part counts (`67` Kick, `86` Snare, `94` Hi-Hat, `122` FM Drum, `58` Output Mixer 2).
2. **`analysis/schematic.json` `dnp_parts: 0` Rollup Bug**: All modules report `statistics.dnp_parts: 0` in `analysis/schematic.json` even though every DNP test point (and Snare `VT2_THT`) has `dnp: true` in `components[]` and `(dnp yes)`/`(in_bom no)` in `.kicad_sch`.
3. **Cached `BAT54SLT1G` Datasheet Filename**: `modules/*/kicad/datasheets/BAT54SLT1G_..._SOT-323.pdf` carries `SOT-323` in its filename (from KiCad's symbol description), though both BOM `C19726` (`BAT54SLT1G`) and PDF contents are standard `SOT-23` matching the PCB footprints.

---

## 5. Recommended Follow-Up Actions

1. **[P0 — Electrical Fixes for `V_EBO` Protection]**
   - Pass `protect_bjt_vebo=True` (or default to `True`) in `snare_drum_voice` and `hi_hat_voice`, and add matching blocking/clamping diodes to `fm_trigger_accent` (`VT4`/`VT6`) and Snare `VT5` (`SNAPPY_EMIT` series blocking diode) to eliminate continuous reverse `V_EBO` avalanche, Snare idle noise hiss, and `+10–12 V` `ACC` false triggering.
   - Replace Kick Drum `VD15` (`B5819W`) with small-signal `BAT54` to stop thermal `PITCH CV` leakage drift, and consider `BAT54` for `VD14` to recover Accent dynamic range.
2. **[P1 — Decouple `C_LED` Stretchers from `TRIG_PULSE` & Fix LED Margin]**
   - Move `C14` (`1 µF`) downstream of buffer `VT6` on Kick Drum, add series isolation + scale down `C_LED` (`47–100 nF` + `330 kΩ`) on Snare (`U2B`), Hi-Hat (`VT7`), and FM Drum (`VT14`) so `+5 V` and `+3.3 V` triggers are not starved and `D_TRIG` lights reliably on unaccented and `+3.3 V` triggers.
   - Lower FM Drum `R56` from `1 MΩ` to `470 kΩ` or `330 kΩ` so `U2D` VCA offset null covers the full `±4 mV` `TL074H` `V_os` range.
3. **[P2 — Bench Verification, Schematic Layout & Documentation Hygiene]**
   - Bench-check Output Mixer 2 warm DC offset at `TP_POST`/`XS5` (`VD_INS` leakage) and FM Drum `VT13`/Hi-Hat `VT5` behavior under `+10 V` `DECAY CV`.
   - Document the `schematics/output-mixer-2.pdf` `C11` erratum in `schematics/output-mixer-2.md` and `docs/specs/output-mixer-2.md`; fix prose inaccuracies in `schematics/kick-drum.md` and `schematics/fm-drum.md`; clean up schematic label/wire collisions and blank `Date:` fields across `modules/*/schematic.py`; refresh stale `analysis/*_review.md` files.

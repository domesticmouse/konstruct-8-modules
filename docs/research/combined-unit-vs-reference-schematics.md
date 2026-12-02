# Combined Unit (`combined_unit.pdf`) vs. Reference Schematics (`schematics/`) — Exhaustive Comparison

> **Scope**: Primary-source comparison of all five Moritz Klein × Erica Synths **Reference schematics** in [`schematics/`](../../schematics/) (`kick-drum.pdf` / `EDUKICK2.sch` v2.0, `snare-drum.pdf` / `EDUSNAR2.sch` v2.1, `hi-hat.pdf` / `EDUHHAT2.sch` v2.1, `fm-drum.pdf` / `EDUFMD2.sch` v2.0, `output-mixer-2.pdf` / `EMIXDR1.sch` v1.0, plus their extracted `schematics/*.md` descriptions) against [`modules/combined-unit/kicad/combined_unit.pdf`](../../modules/combined-unit/kicad/combined_unit.pdf) (7-sheet A3 hierarchical KiCad 10.0.1 export, matching `HEAD` `.kicad_sch`, `combined_unit.net`, and `modules/combined-unit/analysis/schematic.json` 100%).
> **Terminology**: Follows [`GLOSSARY.md`](../../GLOSSARY.md) (**Voice**, **Mixer**, **Reference schematic**, **Standalone module**, **Combined unit**, **Design spec**).

---

## Classification Taxonomy

Every difference documented below is tagged with one of three categories:

- **[Cat 1] Combined-Unit Architectural Integration**: Consolidation of five **Standalone modules** onto a single 54 HP monolithic board (`1× J_PWR` + `SS34` entry, 6-branch star power rails, semi-modular `R_NORM1–R_NORM4` Voice-to-**Mixer** audio feeds, passive left-to-right `ACC` cascade, `K_`/`S_`/`H_`/`F_`/`M_` RefDes scoping, and the curated 33-`RH-5001` test-point manifest per [`docs/specs/combined-unit.md`](../specs/combined-unit.md)).
- **[Cat 2] Intentional Rebuild / Design-Spec Improvement & Errata Resolution**: Per-module modernization locked in the five **Design specs** and [`docs/standards/shared-module-standards.md`](../standards/shared-module-standards.md) (`B.Cu` SMD baseline, `8× TL074H`, `OPA1688IDR`, `CD40106BM`, `35 V` THT bulk/branch electrolytics, WIMA MKS2 box film caps, `C0G`/`NP0` audio/filter ceramics, `BAT54S` rail clamps, manual `TRIG` buttons, buffered `D_TRIG` / bipolar `D_SIG` LEDs, grounded pot `MP` brackets, and **Reference schematic** errata fixes).
- **[Cat 3] Undocumented, Subtle, or Potentially Hazardous Differences**: Unintended regressions vs. locked **Design specs**, electrical hazards introduced or amplified by **Combined unit** integration, subtle mechanical/ergonomic/BOM deltas, **Reference schematic** PDF-vs-`.md` transcription errors, and stale companion documentation.

---

## 1. Executive Summary & High-Level Totals

### 1.1 Component Count Reconciliation

| Scope / Sheet | Reference Schematic (`schematics/*.pdf`) | Combined Unit (`combined_unit.pdf` / `.net`) | Breakdown / Notes |
| --- | --- | --- | --- |
| **Root Sheet (`1/7`)** — `combined_unit.kicad_sch` | — | **4** | `R_NORM1`–`R_NORM4` (`1k` `0603` normalled Voice→**Mixer** isolation) |
| **Power & Star Rails (`2/7`)** — `combined_power.kicad_sch` | *(distributed across 5× `XP1`, 10× `1N5819`, 10× `10Ω`, 10× `47µF/16V`, 10× `100nF`)* | **59** (`43` power + `16` TPs) | `J_PWR`, `2× SS34`, `2× 100µF/35V`, `2× 100nF`, `12× 10Ω` (`8× 0.25W` + `4× 0.5W`), `12× 47µF/35V`, `12× 100nF`, `16× RH-5001` (`DNP`) |
| **Kick Drum (`3/7`)** — `combined_kick.kicad_sch` | **106** (`67` BOM + `39` TPs/proto pads) | **75** (`72` `K_*` + `3` `TP_K_*`) | +8 Kick branch parts on Sheet 2 + `R_NORM1` on Sheet 1 = **84** Kick-associated parts |
| **Snare Drum (`4/7`)** — `combined_snare.kicad_sch` | **92** (`88` BOM + `4` TPs) | **94** (`91` `S_*` + `3` `TP_S_*`) | Includes `1` `DNP` `S_VT2_THT`; +8 Snare branch parts on Sheet 2 + `R_NORM2` on Sheet 1 = **103** Snare-associated parts |
| **Hi-Hat (`5/7`)** — `combined_hi_hat.kicad_sch` | **97** (`94` BOM + `3` TPs) | **100** (`97` `H_*` + `3` `TP_H_*`) | +8 Hi-Hat branch parts on Sheet 2 + `R_NORM3` on Sheet 1 = **109** Hi-Hat-associated parts |
| **FM Drum (`6/7`)** — `combined_fm_drum.kicad_sch` | **130** (`121` BOM + `9` TPs) | **133** (`129` `F_*` + `4` `TP_F_*`) | +8 FM branch parts on Sheet 2 + `R_NORM4` on Sheet 1 = **142** FM-associated parts |
| **Output Mixer 2 (`7/7`)** — `combined_mixer.kicad_sch` | **81** (`79` BOM + `2` TPs) | **72** (`68` `M_*` + `4` `TP_M_*`) | +16 `MIX`/`HP` branch parts on Sheet 2 + `R_NORM1–R_NORM4` on Sheet 1 |
| **Total Physical Components** | **506** (`449` BOM + `57` TPs/proto) | **537** (`409` SMD + `94` Manual THT + `34` DNP THT) | `298` multi-pin nets (`306` analyzer nets), `0` ERC violations (`erc.json`) |

> [!NOTE]
> The `94` non-DNP manual THT components in `combined_unit.net` comprise `73` panel controls (`32` Alpha 9 mm pots, `3` Dailywell `2MS1` toggles, `4` `TS-1112F` pushbuttons, `5` `3 mm` LEDs, `27` mono switched jacks, `2` stereo TRS jacks), `6` WIMA MKS2 box film capacitors (`K_C8A/B`, `S_C10`, `H_C16`, `F_C19`, `M_C11`), `14` THT radial electrolytics (`2× 100µF/35V` `A-987` + `12× 47µF/35V` `A-6764`), and `1` `J_PWR` header. The `34` `DNP` THT parts are `33× RH-5001` test points + `1× S_VT2_THT`. The JLCPCB SMD BOM (`combined_unit_jlcpcb_bom.csv`) contains **61 unique rows / 409 SMD parts**.

### 1.2 Core Synthesis Verdict

Across all four **Voices** and the **Mixer**, **zero unintended passive-value, diode-polarity, op-amp input polarity, transistor pinout, or potentiometer CW/CCW wiring errors** were found in the synthesis or summing cores. `combined_unit.pdf` (`combined_unit.kicad_sch` + 6 sub-sheets) matches `combined_unit.net` 100% (`0` KiCad ERC violations in `modules/combined-unit/analysis/erc.json`).

### 1.3 Priority Category 3 Findings Summary

| Priority | Scope | Summary of Issue | Root Cause / Reference |
| --- | --- | --- | --- |
| **CRITICAL** | All 4 **Voices** (`K_VT1/2`, `S_VT1/3`, `H_VT3/4`, `F_VT4/6`) | **Missing BJT `V_EBO` protection collapses the unpatched shared `ACC` cascade (`KICK_ACC_T` → `SNARE_ACC_T` → `HHAT_ACC_T` → `F_XS2`)**: Standalone Kick added `VD13`/`VD14`/`VD15` (`protect_bjt_vebo=True`, commit `5879b4a`), but `modules/combined-unit/circuit.py` omits `protect_bjt_vebo=True` on Kick, Snare/Hi-Hat leave it `False`, and FM Drum lacks it altogether. At idle, rail-to-rail `TL074H` comparators sit at `~-11.3 V..-11.5 V`, pulling `F_VT4.E` to `-11.3 V` via `13.3 kΩ` (`F_R20+F_R22`) while `K_R34` (`100 kΩ`) pulls all 4 `BC858B` (`V_(BR)EBO_min = 5 V`) bases to `+11.5 V` (`~17.8 V–22.3 V` reverse bias). `F_VT4` reverse-avalanche breakdown overwhelms `K_R34`, **dragging the entire unpatched `ACC` cascade down toward `~0 V` (`-0.35 V` clamp)** whenever FM Drum is idle—degrading all 4 unpatched **Voices** from accented punch to soft/unaccented hits and stressing `K_VT2`/`S_VT3`/`H_VT4`/`F_VT6` (`BC848B`, `V_EBO_max = 6 V`). | `shared/circuits/blocks.py`, `shared/circuits/fm_drum.py`, `modules/combined-unit/circuit.py` |
| **CRITICAL** | Snare Drum (`S_VT5`, `S_R46`) | **Continuous `11.5 V` reverse `V_EBO` on `S_VT5` (`BC858B`) via `S_R46` (`SNAPPY CV` `+12V_SNARE / 100k` normalling) risks idle white-noise hiss**: With `S_C14 = 0 V` at idle, `S_R46` pulls `S_VT5.B` to `+11.5 V` without a series emitter blocking diode (unlike Kick's standalone `VD15`). Reverse breakdown (`~28–45 µA`) can leak into `S_C14` and develop `~3–4.5 V` across `S_R5` (`100 kΩ`) + `S_VD7`, potentially bleeding noise through the Snappy VCA at idle. | `shared/circuits/snare_drum.py` (`S_R46`, `S_VT5`) |
| **HIGH** | Snare (`S_C_LED`), Kick (`K_C14`) | **Heavy capacitive loading of `TRIG_PULSE` by `1 µF` LED stretchers**: Snare `S_VD9` ties `S_C_LED` (`1 µF`) directly to `S_VT3.E` with **zero series resistor**, tripling load (`470 nF → 1.47 µF`; requires `253–385 µs` at `21–32 mA` peak vs. `219 µs` on `5 V` triggers and `57 µs` on `3.3 V` triggers). Kick `K_R35 = 100R` + `K_C14 = 1 µF` increases load `5.5×` (`220 nF → 1.22 µF`), deviating from `docs/specs/kick-drum.md` prose (`10k/1µF` or `100k/330nF`). Additionally, Snare `S_U2B` unaccented LED drive has marginal brightness (`~0.15–0.50 mA`). | `shared/circuits/snare_drum.py`, `shared/circuits/blocks.py` |
| **HIGH** | **Mixer** (`schematics/output-mixer-2.pdf` vs. `.md` & `M_C11`) | **Undocumented `EMIXDR1.sch` PDF bug & `.md` mis-transcription on `C11` (`1 µF`)**: `output-mixer-2.pdf` draws `C11` between `DRIVE` (`R10` wiper) and `DA2D.12` (`+`) with **no DC bias resistor to `GND`** (floating JFET input bug), while `INSERT_FX_IN` connects DC-coupled to `R30` (`100 kΩ`) + `DA2B.5`. `schematics/output-mixer-2.md` silently transcribed `C11` onto `INSERT_FX_IN` instead, and `combined_mixer` (`M_C11`) matches `.md` / Manual p. 19—which **fixes the floating-input bug** and AC-couples `INSERT FX IN` (`1.59 Hz`), though undocumented as a PDF erratum. | `schematics/output-mixer-2.pdf`, `schematics/output-mixer-2.md`, `shared/circuits/output_mixer_2.py` |

---

## 2. System-Level & Power Architecture Differences (Sheets 1–2)

### 2.1 Shared Power Entry & 6-Branch Star Rail Distribution (`combined_power.kicad_sch`)

Instead of five duplicate `XP1` headers, ten `1N5819` (`1 A`) diodes, and five single-rail `10 Ω` + `47 µF / 16 V` RC filters across the **Reference schematics**, Sheet 2 implements:

1. **Single Shrouded Power Entry (`J_PWR`) [Cat 1 + Cat 2]**: One keyed `2×5` `2.54 mm` IDC header (`IDC2.54-2*5PZ`, Tayda `A-2939` / LCSC `C53207560`; pins `1–2 = PWR_IN_NEG`, `3–8 = GND`, `9–10 = PWR_IN_POS`).
2. **Upgraded `3 A` Reverse-Polarity Schottkys & Entry Bulk Reservoirs [Cat 1 + Cat 2]**: `VD_PWR_POS` and `VD_PWR_NEG` upgraded from `1N5819` (`1 A` THT) to **`SS34`** (`3 A`, `40 V`, `SMA`, `C8678`), feeding shared `PWR_PROT_POS` / `PWR_PROT_NEG` bypassed by **`C_BULK_P` / `C_BULK_N`** (`100 µF / 35 V` THT radial aluminum electrolytic, JB Capacitors `JRB1V101M02500630120000B`, Tayda `A-987`) and **`C_ENT_P` / `C_ENT_N`** (`100 nF` `0603` X7R, `C14663`).
3. **Six Star-Branched Local RC Rail Domains [Cat 1 + Cat 2]**: Each branch connects `PWR_PROT_POS` / `PWR_PROT_NEG` through a `10 Ω` `1206` resistor (`R_PWR_*_P/N`) to local `47 µF / 35 V` THT radial electrolytics (`C_PWR_*_P/N`, AISHI `EWH1VM470D11OT`, Tayda `A-6764`, upgraded from `16 V` in all five **Reference schematics**) plus `100 nF` `0603` X7R (`C_DEC_*_P/N`):
   - `±12V_KICK` (`R_PWR_K_P/N`: `10R` `0.25 W` `1206`, `C17903`) → `K_U1` & Kick loads
   - `±12V_SNARE` (`R_PWR_S_P/N`: `10R` `0.25 W` `1206`, `C17903`) → `S_U1`, `S_U2` & Snare loads
   - `±12V_HHAT` (`R_PWR_H_P/N`: `10R` `0.25 W` `1206`, `C17903`) → `H_U1`, `H_DD1` (via `VT1`) & Hi-Hat loads
   - `±12V_FM` (`R_PWR_F_P/N`: `10R` `0.25 W` `1206`, `C17903`) → `F_U1`, `F_U2` & FM loads
   - `±12V_MIX` (`R_PWR_M_P/N`: `10R` **`0.5 W` surge-rated** `1206`, `SR1206JR-7W10RL`, `C874067`) → `M_U1`, `M_U2`, `M_VD_INS`
   - `±12V_HP` (`R_PWR_HP_P/N`: `10R` **`0.5 W` surge-rated** `1206`, `SR1206JR-7W10RL`, `C874067`) → `M_U3` (`OPA1688IDR`)

### 2.2 Semi-Modular Patchbay & Cross-Board Interconnect (`combined_unit.kicad_sch`)

- **Normalled Audio Bus (`R_NORM1`–`R_NORM4`) [Cat 1]**: Each **Voice**'s pre-jack op-amp output (`KICK_PRE_OUT`, `SNARE_PRE_OUT`, `HHAT_PRE_OUT`, `FM_PRE_OUT`) splits between its non-breaking `OUT` jack (`1 kΩ` series resistor, `TN = NC`) and a dedicated `1 kΩ` `0603` resistor (`R_NORM1–R_NORM4`) on Sheet 1 feeding **Mixer** `M_XS1.TN`–`M_XS4.TN` (`IN1_NORM`–`IN4_NORM`). Note **[Cat 3 minor calculation note]**: [`docs/specs/combined-unit.md`](../specs/combined-unit.md) line 64 estimates `-0.17 dB` insertion loss assuming a `50 kΩ` pot load (`LVL 100k || SEND 100k`); when both `LVL` and `SEND` pots are at full CW, `M_R14–17` (`100 kΩ`) and `M_R18–21` (`100 kΩ`) sit in parallel too (`25 kΩ` total load), giving `25k / 26k = -0.34 dB` worst-case attenuation (completely benign).
- **Passive Left-to-Right `ACC` Cascade [Cat 1]**: `K_R34` (`100 kΩ` to `+12V_KICK`) → `K_XS2.TN` → `K_XS2.T` (`KICK_ACC_T`) → `S_XS1.TN` → `S_XS1.T` (`SNARE_ACC_T`) → `H_XS1.TN` → `H_XS1.T` (`HHAT_ACC_T`) → `F_XS2.TN`. (See Critical Category 3 finding in §1.3 & §3.3/§3.4/§3.5/§3.6.)
- **Curated `33× RH-5001` Test-Point Manifest [Cat 1 + Cat 2]**: Consolidates `57` test points/proto pads across the **Reference schematics** (including 36 proto/rail pads on Kick) down to `33` `B.Cu` `DNP` `RH-5001` (`C5199801`) loops (`16` power/ground on Sheet 2, `3` Kick, `3` Snare, `3` Hi-Hat, `4` FM Drum, `4` **Mixer**).

### 2.3 Cross-Module Mechanical, Panel & Semiconductor Standards **[Cat 2]**

- **Panel Hardware (`F.Cu`, `94` Manual THT)**: All 32 potentiometers standardized on Alpha `RD901F-40-15R1-*` (`pot_9mm`) with mounting brackets (`MP`) tied to `GND` (`1=CCW`, `2=W`, `3=CW`); `27×` QingPu `WQP-PJ398SM` mono jacks (`TRIGG` label standardized to `TRIG`); `2×` `WQP-PJ366ST` stereo TRS jacks; `3×` Dailywell `2MS1` SPDT toggles; `4×` Tayda `A-4812` (`TS-1112F`) manual `TRIG` switches + `A-4819` caps; `4×` `3 mm` unipolar `D_TRIG` LEDs (`A-261`) + `1×` `3 mm` bipolar `Tayda_A-1076` `M_D_SIG` LED.
- **SMD Semiconductors (`B.Cu`)**: All `TL072`/`TL074` consolidated into **`8× TL074H`** (`TL074HIDR` `SOIC-14`, `C2878713`); `BC548`/`BC558` → explicit `B`-bin **`BC848B`** (`C181142`) / **`BC858B`** (`C181148`); `1N4148` → **`1N4148WS`** (`SOD-323`, `C2128`); input negative clamps → dual-rail **`BAT54S`** (`SOT-23`, `C19726`).
- **Passive Dielectrics**: Timing/audio/filter caps `<= 33 nF` (plus Hi-Hat `C1–C6` `100 nF`) upgraded to `50 V 5%` `C0G`/`NP0` (`0805`/`1206`); `470 nF` DC-only envelope caps → `1206` `50 V` X7R; `1 µF` audio/envelope caps and Kick `2× 220 nF` pitch sweep caps kept as `WIMA MKS2` `5.0 mm` THT box film on `B.Cu`; general resistors `0603` `1%`.

---

## 3. Per-Module Detailed Comparisons

### 3.1 Kick Drum — `EDUKICK2.sch` (`schematics/kick-drum.pdf`) vs. Sheet 3 (`combined_kick.kicad_sch`)

- **Totals**: Reference `106` (`67` BOM + `39` TPs/proto pads) → Combined Unit `75` on Sheet 3 (`72` `K_*` + `3` `TP_K_*`) + `8` Kick power parts on Sheet 2 + `R_NORM1` on Sheet 1 = `84` Kick-associated parts.
- **Op-Amp Consolidation (`2× TL072` → `1× TL074H`, `K_U1`) [Cat 2]**:
  - `DA1A (1,2,3)` → `K_U1A (1,2,3)` (Bridged-T resonator)
  - `DA1B (7,6,5)` → `K_U1B (7,6,5)` (Decay feedback inverter)
  - `DA2A (1,2,3)` → `K_U1C (8,9,10)` (Soft-clip distortion)
  - `DA2B (7,6,5)` → `K_U1D (14,13,12)` (Trigger comparator)
  - `K_U1E`: pin `4 = +12V_KICK`, pin `11 = -12V_KICK` (retired `DA2C` decoupling `C14`, `C15`).
- **Exact RefDes Mapping (`EDUKICK2.sch` → Combined Unit)**:

| Reference (`EDUKICK2.sch`) | Combined Unit | Value / Change | Cat |
| --- | --- | --- | :---: |
| `XP1`, `VD1`/`VD2`, `R14`/`R15`, `C1`/`C2`, `C3`/`C4` | `J_PWR`, `VD_PWR_POS/NEG`, `R_PWR_K_P/N`, `C_PWR_K_P/N`, `C_DEC_K_P/N` | Shared entry + `SS34`; Kick star branch `10R 0.25W` + `47uF/35V` + `100nF` | 1, 2 |
| `DA1`, `DA2` (`2× TL072`) | `K_U1` (`1× TL074H`) | Consolidated quad op-amp; `C14`, `C15` (`DA2C` decoupling) removed | 2 |
| `C5`, `C9`, `C10–C12`, `C13` | `K_C5`, `K_C9`, `K_C10–K_C12`, `K_C13` | Exact values (`10nF`, `5.6nF`, `3× 15nF`, `3.3nF`), upgraded to `0805` `C0G` | 2 |
| `C6`, `C7` | `K_C6`, `K_C7` | `100nF` `0603` X7R on `K_U1` pins 4/11 | 2 |
| `C8` (`220nF/470nF`) | `K_C8A` + `K_C8B` + `K_SW1` | `2× 220nF` WIMA MKS2 (`SHORT = 220nF`, `LONG = 440nF`, `-6.4%` vs `470nF`) | 2 |
| `R1`–`R5`, `R7` (pots) | `K_R1`–`K_R5`, `K_R7` | Exact tapers & CW/CCW wiring (`B1M`, `B250k`, `B100k`, `B10k`, `B100k`, `A100k`), `MP→GND` | 2 |
| `R6` (`TONE`, `B50k`) | `K_R6` (`B50k`) | **Direction intentionally reversed**: `1+2=K_RES_OUT`, `3=K_TONE_OUT` (CCW dark → CW bright) | 2 |
| `R8–R13`, `R16–R31` (22×) | `K_R8–K_R13`, `K_R16–K_R31` | **100% value parity** (`0603` `1%` SMD) | 2 |
| `VD4`, `VD6`, `VD7`, `VD8`, `VD9` | `K_VD4`, `K_VD6`, `K_VD7`, `K_VD8`, `K_VD9` | `1N4148WS` `SOD-323`; exact polarities (`K_VD6.A=CLICK_NODE`, `K=GND`) | 2 |
| `VD3`, `VD5` | `K_VD3`, `K_VD5` | `BAT54S` dual-rail clamps (`1=GND`, `2=+12V_KICK`, `3=COM`); **`K_VD5` moved upstream of `K_R3`** | 2, 3 |
| `VT1`, `VT3` (`BC558`); `VT2`, `VT4`, `VT5` (`BC548`) | `K_VT1`, `K_VT3` (`BC858B`); `K_VT2`, `K_VT4`, `K_VT5` (`BC848B`) | Explicit `B`-bin `SOT-23` (`1=B, 2=E, 3=C`) | 2 |
| `XS1` (`TRIGG`), `XS3` (`PITCH CV`) | `K_XS1` (`TRIG`), `K_XS3` (`PITCH CV`) | `WQP-PJ398SM`, `TN=GND` | 2 |
| `XS2` (`ACC`, `SW=NC`) | `K_XS2` (`ACC`) | `TN` pulled to `+12V_KICK` via `K_R34` (`100k`); `T` exports `KICK_ACC_T` → `S_XS1.TN` | 1, 2 |
| `XS4` (`OUT`, `SW=NC`) | `K_XS4` (`OUT`) | Non-breaking (`TN=NC`); pre-`K_R26` feeds `R_NORM1` (`1k`) → Mixer `IN 1` | 1, 2 |
| `TP2` (`B`) | `TP_K_RES` (`RES_OUT`) | `RH-5001` (`DNP`) | 1, 2 |
| `TP1` (`A`), `TP3` (`C`), `TP5–TP8`, `TP11–TP42` (`38×`) | *(Removed)* | 36 proto/rail pads stripped; `TP1`/`TP3` dropped in 33-TP manifest | 1, 2 |

- **Added Kick Components (`21` parts)**:
  - Manual `TRIG` button & diode-OR **[Cat 2]**: `K_SW2` (`TS-1112F`), `K_R32` (`1k`), `K_R33` (`100k`), `K_C5B` (`10nF` C0G), `K_VD10`, `K_VD11` (`1N4148WS`).
  - `ACC` pull-up **[Cat 1 + 2]**: `K_R34` (`100k` to `+12V_KICK`).
  - Stretched LED driver **[Cat 2 / Cat 3]**: `K_R35` (`100R`), `K_VD12` (`1N4148WS`), `K_C14` (`1uF` `0805` X7R), `K_R36` (`33k`), `K_VT6` (`BC848B`), `K_R37` (`470R`), `K_R38` (`1k`), `K_D_TRIG` (`LED_3mm`).
  - Curated TPs + Mixer feed **[Cat 1]**: `TP_K_TRIG` (`K_TRIG_PULSE`), `TP_K_OUT` (`KICK_PRE_OUT`), `TP_P12_KICK`, `TP_N12_KICK`, `R_NORM1`.
- **Category 3 Findings (Kick Drum)**:
  1. **Missing `K_VD13`, `K_VD14`, `K_VD15` (`protect_bjt_vebo=False` regression vs. [`docs/specs/kick-drum.md`](../specs/kick-drum.md))**: Standalone [`modules/kick-drum/circuit.py`](../../modules/kick-drum/circuit.py) passes `protect_bjt_vebo=True`, whereas [`modules/combined-unit/circuit.py`](../../modules/combined-unit/circuit.py) omits it. Without them, `K_VT1` sees `~17.8 V` reverse `V_EB` at idle (`K_XS2.TN` pulled to `+11.5 V`, `K_TRIG_LEVEL = -6.27 V`), `K_VT2` sits at `V_EB ≈ 6.27 V` (`> 6 V` abs max), and `K_VT3` sees up to `~11.5 V` reverse bias on positive `PITCH CV`.
  2. **`K_R35` (`100R`) / `K_C14` (`1 µF`) Loading of `K_TRIG_PULSE`**: Deviates from `docs/specs/kick-drum.md` (`10k/1µF` or `100k/330nF`). Increases capacitive load on `K_VT2.E` by `5.5×` (`220 nF → 1.22 µF`, `τ_chg ≈ 318 µs` vs. `219 µs` on `5 V` triggers and `57 µs` on `3.3 V` triggers).
  3. **`K_VD5` Relocation & `K_C14` RefDes Reuse**: `K_VD5` moved upstream of `K_R3` (electrically better: `1 kΩ` `K_R20` limits clamp current directly); `K_C14` reuses the retired `DA2C` decoupling RefDes for the LED stretcher cap.

---

### 3.2 Snare Drum — `EDUSNAR2.sch` (`schematics/snare-drum.pdf`) vs. Sheet 4 (`combined_snare.kicad_sch`)

- **Totals**: Reference `92` (`88` BOM + `4` TPs) → Combined Unit `94` on Sheet 4 (`91` `S_*` + `3` `TP_S_*`) + `8` Snare power parts on Sheet 2 + `R_NORM2` on Sheet 1 = `103` Snare-associated parts.
- **Op-Amp Consolidation (`3× TL072` → `2× TL074H`, `S_U1` & `S_U2`) [Cat 2]**:
  - `DA1A (1,2,3)` → `S_U1A (1,2,3)` (Avalanche noise preamp)
  - `VT7 + R38` (BJT HPF follower) → `S_U1B (7,6,5)` (Unity-gain op-amp HPF buffer)
  - `DA1B (7,6,5)` → `S_U1C (8,9,10)` (Snare output mixer)
  - `DA2B (7,6,5)` → `S_U1D (14,13,12)` (Tune CV buffer)
  - `DA3A (1,2,3)` → `S_U2A (1,2,3)` (Trigger comparator)
  - *(new)* → `S_U2B (7,6,5)` (`2.5×` `D_TRIG` LED driver)
  - `DA3B (7,6,5)` → `S_U2C (8,9,10)` (Bridged-T body resonator)
  - `DA2A (1,2,3)` → `S_U2D (14,13,12)` (Decay feedback inverter)
  - `DA3C` decoupling (`C21`, `C22`) retired; `S_U1E`/`S_U2E` powered on `±12V_SNARE` (pins 4/11).
- **Exact RefDes Mapping (`EDUSNAR2.sch` → Combined Unit)**:

| Reference (`EDUSNAR2.sch`) | Combined Unit | Value / Change | Cat |
| --- | --- | --- | :---: |
| `XP1`, `VD1`/`VD2`, `R9`/`R10`, `C6`/`C7`, `C8`/`C9` | `J_PWR`, `VD_PWR_POS/NEG`, `R_PWR_S_P/N`, `C_PWR_S_P/N`, `C_DEC_S_P/N` | Shared entry + `SS34`; Snare star branch `10R 0.25W` + `47uF/35V` + `100nF` | 1, 2 |
| `DA1`, `DA2`, `DA3` (`3× TL072`) | `S_U1`, `S_U2` (`2× TL074H`) | Consolidated to 2 quad ICs; `C21`, `C22` removed | 2 |
| `C1`, `C15/16`, `C17/19`, `C20` | `S_C1`, `S_C15/16`, `S_C17/19`, `S_C20` | Exact values (`10nF`, `2.2nF`, `1nF`, `10nF`), `0805` `C0G` (`S_C20` retained) | 2 |
| `C2–C5` | `S_C2–S_C5` | `100nF` `0603` X7R on `S_U1`/`S_U2` | 2 |
| `C10` (`1uF Film`) | `S_C10` | `1uF` WIMA MKS2 `5.0 mm` THT box film (`MKS2C041001F00JSSD`, `A-933`) | 2 |
| `C11`, `C12`, `C13` (`33nF Film`) | `S_C11`, `S_C12`, `S_C13` | `33nF` `1206` `50 V 5%` `C0G` (`C97930`) | 2 |
| `C14`, `C18` (`470nF`) | `S_C14`, `S_C18` | `470nF` `1206` `50 V 10%` X7R (`C97963`) | 2 |
| `R1–R5` (pots) | `S_R1–S_R5` | Exact tapers & CW/CCW wiring (`B1k`, `B5k`, `B250k`, `B100k`, `A100k`), `MP→GND` | 2 |
| `R18` (`22k` fixed) | `S_R18A` (`10k`) + `S_RV_NOISE` (`50k` trim) | Gain adjustable `17.7×–101×` (`CW` = higher gain, Bourns/JEC `TC33X` `JER33X-1-54`) | 2 |
| `R38` (`22k` to `-12V`) | *(Removed)* | Eliminated with `VT7 → S_U1B` | 2 |
| `R6–R8`, `R11–R17`, `R19–R37`, `R39–R42` (33×) | `S_R6–S_R8`, `S_R11–S_R17`, `S_R19–S_R37`, `S_R39–S_R42` | **100% value parity** (`0603` `1%` SMD) | 2 |
| `VD3`, `VD5`, `VD7`, `VD8` | `S_VD3`, `S_VD5`, `S_VD7`, `S_VD8` | `1N4148WS` `SOD-323`; **`S_VD8.A` verified on `S_TRIG_PULSE`** | 2 |
| `VD4`, `VD6` | `S_VD4`, `S_VD6` | `BAT54S` dual-rail clamps (`1=GND`, `2=+12V_SNARE`, `3=COM`) | 2 |
| `VT2` (`BC548`, `C=NC`) | `S_VT2` (`BC848B`) + `S_VT2_THT` (`BC548B` `DNP`) | Both `E=S_NOISE_RAW`, `B=GND`, `C=NC` | 2 |
| `VT1`, `VT5` (`BC558`); `VT3`, `VT4`, `VT6` (`BC548`) | `S_VT1`, `S_VT5` (`BC858B`); `S_VT3`, `S_VT4`, `S_VT6` (`BC848B`) | Explicit `B`-bin `SOT-23` (`1=B, 2=E, 3=C`) | 2 |
| `VT7` (`BC548`) | `S_U1B` (`TL074H` follower) | Replaces BJT emitter follower | 2 |
| `XS1` (`ACC`, `SW=NC`) | `S_XS1` (`ACC`) | `TN ← KICK_ACC_T`; `T → SNARE_ACC_T` → `H_XS1.TN` | 1 |
| `XS2` (`TUNE CV`), `XS4` (`TRIGG`) | `S_XS2` (`TUNE CV`), `S_XS4` (`TRIG`) | `WQP-PJ398SM`, `TN=GND` (`TRIGG → TRIG`) | 2 |
| `XS3` (`SNAPPY CV`, `SW=NC`) | `S_XS3` (`SNAPPY CV`) | `TN` pulled to `+12V_SNARE` via `S_R46` (`100k`) | 2, 3 |
| `XS5` (`OUT`, `SW=NC`) | `S_XS5` (`OUT`) | Non-breaking (`TN=NC`); pre-`S_R42` feeds `R_NORM2` (`1k`) → Mixer `IN 2` | 1, 2 |
| `TP4` (`D`, `NOISE_AMP_OUT`) | `TP_S_NOISE` | `RH-5001` (`DNP`) | 1, 2 |
| `TP1` (`A`), `TP2` (`B`), `TP3` (`C`) | *(Removed)* | Dropped in Combined-Unit 33-TP manifest | 1 |

- **Added Snare Components (`20` parts)**:
  - Manual `TRIG` button & diode-OR **[Cat 2]**: `S_SW1` (`TS-1112F`), `S_R43` (`1k`), `S_R44` (`100k`), `S_C1B` (`10nF` C0G), `S_VD10`, `S_VD11` (`1N4148WS`).
  - LED stretcher & op-amp driver **[Cat 2 / Cat 3]**: `S_VD9` (`1N4148WS`), `S_C_LED` (`1uF` `0805` X7R), `S_R_LED_DIS` (`33k`), `S_R_LED_G` (`10k`), `S_R_LED_F` (`15k`), `S_R_LED` (`1k`), `S_D_TRIG` (`LED_3mm`).
  - Calibration, clamping & normalling **[Cat 2 / Cat 3]**: `S_VT2_THT` (`BC548B` `DNP`), `S_R18A` (`10k`), `S_RV_NOISE` (`50k` trim), `S_R46` (`100k`), `S_VD_TCV` (`BAT54S` at `S_TUNE_CV_BUF_IN`).
  - Curated TPs + Mixer feed **[Cat 1]**: `TP_S_TRIG`, `TP_S_HPF`, `TP_P12_SNARE`, `TP_N12_SNARE`, `R_NORM2`.
- **Category 3 Findings (Snare Drum)**:
  1. **Unprotected `S_VT1` / `S_VT3` `V_EBO`**: Same missing `protect_bjt_vebo` protection (`S_VT1` sees `~17.8 V` reverse `V_EB` at idle; `S_VT3` sees `6.27 V`).
  2. **`S_R46` (`SNAPPY CV` `+12V / 100k` pull-up) Reverse-Biases `S_VT5` at `11.5 V`**: Continuous reverse breakdown at idle (`~28–45 µA`) can charge `S_C14` and leak white noise through `S_VT4` whenever `SNAPPY` (`S_R5`) is turned up.
  3. **`S_C_LED` (`1 µF`) Direct on `S_VT3.E` (`0 Ω` series)**: Triples capacitive load on `S_TRIG_PULSE` (`470 nF → 1.47 µF`), starving short `3.3 V–5 V` triggers and contradicting `docs/specs/snare-drum.md` ("zero loading").
  4. **Marginal Unaccented LED Current (`S_U2B`)**: At `ACC = 0 V`, `S_TRIG_PULSE ≈ 1.46–1.60 V`, leaving `S_U2B` output at `~2.15–2.50 V`, yielding only `~0.15–0.50 mA` into a `2.0–2.2 V` LED + `1 kΩ` `S_R_LED`.
  5. **Minor Cosmetic / BOM**: `blocks.py` names `S_SW1`'s internal nets `S_SW2_*`; `S_R24` (`330R`) uses Extended LCSC `C105881` despite `parts.py` noting Basic `C23138`; `S_C10` uses full MPN `MKS2C041001F00JSSD` while `H_C16`/`F_C19`/`M_C11` use `MKS2C041001F00`.

---

### 3.3 Hi-Hat — `EDUHHAT2.sch` (`schematics/hi-hat.pdf`) vs. Sheet 5 (`combined_hi_hat.kicad_sch`)

- **Totals**: Reference `97` (`94` BOM + `3` TPs) → Combined Unit `100` on Sheet 5 (`97` `H_*` + `3` `TP_H_*`) + `8` Hi-Hat power parts on Sheet 2 + `R_NORM3` on Sheet 1 = `109` Hi-Hat-associated parts.
- **Op-Amp & Logic Mapping (`2× TL072 + CD40106BE` → `1× TL074H + CD40106BM`) [Cat 2]**:
  - `DA1A (1,2,3)` → `H_U1A (1,2,3)` (MFB Active Bandpass Filter)
  - `DA1B (7,6,5)` → `H_U1B (7,6,5)` (Tune Diff Amp / variable `VDD` driver)
  - `DA2A (1,2,3)` → `H_U1C (8,9,10)` (`2×` Sallen-Key HPF)
  - `DA2B (7,6,5)` → `H_U1D (14,13,12)` (Trigger comparator)
  - `DD1` (`CD40106BE` DIP-14) → `H_DD1` (TI `CD40106BM96` SOIC-14, `C38184`; `74HC14` prohibited). `DA2C` decoupling (`C19`, `C20`) retired.
- **Exact RefDes Mapping (`EDUHHAT2.sch` → Combined Unit)**:

| Reference (`EDUHHAT2.sch`) | Combined Unit | Value / Change | Cat |
| --- | --- | --- | :---: |
| `XP1`, `VD2`/`VD3`, `R27`/`R28`, `C12`/`C13`, `C14`/`C15` | `J_PWR`, `VD_PWR_POS/NEG`, `R_PWR_H_P/N`, `C_PWR_H_P/N`, `C_DEC_H_P/N` | Shared entry + `SS34`; Hi-Hat star branch `10R 0.25W` + `47uF/35V` + `100nF` | 1, 2 |
| `DA1`, `DA2` (`2× TL072`) | `H_U1` (`1× TL074H`) | Consolidated quad op-amp; `C19`, `C20` removed | 2 |
| `DD1` (`CD40106BE`) | `H_DD1` (`CD40106BM96`) | TI SOIC-14 (`C38184`) | 2 |
| `C1–C6` (`0.1uF`) | `H_C1–H_C6` | `100nF` **`1206` `50 V 5%` `C0G`/`NP0`** (`C170182`) | 2 |
| `C7`, `C9/11`, `C10`, `C21`, `C23/24` | `H_C7`, `H_C9/11`, `H_C10`, `H_C21`, `H_C23/24` | Exact values (`100pF`, `330pF`, `10nF`, `2.2nF`, `1nF`), `0805` `C0G` | 2 |
| `C8`, `C17`, `C18` | `H_C8`, `H_C17`, `H_C18` | `100nF` `0603` X7R (`H_DD1_VDD` & `H_U1`) | 2 |
| `C16` (`1uF`) | `H_C16` | `1uF` WIMA MKS2 `5.0 mm` THT box film (`A-933`) | 2 |
| `C22` (`470nF`) | `H_C22` | `470nF` `1206` `50 V` X7R (`C97963`) | 2 |
| `R1`–`R4` (pots) | `H_R1`–`H_R4` | Exact tapers & CW/CCW wiring (`B100k`, `B10k` erratum locked, `B10k`, `B250k`), `MP→GND` | 2 |
| `R11` (`39k`) | `H_R11` (`51k`, `C23196`) | Raises `DD1_VDD_min` from `~2.58 V` to `~3.23 V` (`>= 3.0 V` TI `CD40106BM` floor) | 2 |
| `R5–R10`, `R12–R26`, `R29–R47` (40×) | `H_R5–H_R10`, `H_R12–H_R26`, `H_R29–H_R47` | **100% value parity** (`0603` `1%` SMD) | 2 |
| `VD1`, `VD4`, `VD6`, `VD8` | `H_VD1`, `H_VD4`, `H_VD6`, `H_VD8` | `1N4148WS` `SOD-323`; exact polarities | 2 |
| `VD5`, `VD7` | `H_VD5`, `H_VD7` | `BAT54S` dual-rail clamps (`1=GND`, `2=+12V_HHAT`, `3=COM`) | 2 |
| `VT1,VT2,VT4,VT6` (`BC548`); `VT3,VT5` (`BC558`) | `H_VT1,H_VT2,H_VT4,H_VT6` (`BC848B`); `H_VT3,H_VT5` (`BC858B`) | Explicit `B`-bin `SOT-23` (`1=B, 2=E, 3=C`) | 2 |
| `XS1` (`ACC`, `SW=NC`) | `H_XS1` (`ACC`) | `TN ← SNARE_ACC_T`; `T → HHAT_ACC_T` → `F_XS2.TN` | 1 |
| `XS2` (`TUNE CV`), `XS3` (`DECAY CV`), `XS4` (`TRIGG`) | `H_XS2`, `H_XS3`, `H_XS4` (`TRIG`) | `WQP-PJ398SM`, `TN=GND` (`TRIGG → TRIG`) | 2 |
| `XS5` (`OUT`, `SW=NC`) | `H_XS5` (`OUT`) | Non-breaking (`TN=NC`); pre-`H_R47` feeds `R_NORM3` (`1k`) → Mixer `IN 3` | 1, 2 |
| `TP1` (`A`), `TP2` (`B`), `TP3` (`C`) | *(Removed)* | Replaced by curated `TP_H_TRIG`, `TP_H_VDD`, `TP_H_OUT` | 1 |

- **Added Hi-Hat Components (`20` parts)**:
  - Manual `TRIG` button & diode-OR **[Cat 2]**: `H_SW1` (`TS-1112F`), `H_R48` (`1k`), `H_R49` (`100k`), `H_C10B` (`10nF` C0G), `H_VD9`, `H_VD10` (`1N4148WS`).
  - `TUNE CV` clamp **[Cat 2]**: `H_VD_TCV` (`BAT54S` at `H_U1.6` behind `H_R18=100k`).
  - Current-sink LED driver **[Cat 2]**: `H_R_LED_CHG` (`100R`), `H_VD11` (`1N4148WS`), `H_C_LED` (`330nF` `0805` X7R), `H_R_LED_DIS` (`330k`), `H_VT7` (`BC848B`), `H_R_LED_E` (`470R`), `H_R_LED_C` (`330R`), `H_D_TRIG` (`LED_3mm`).
  - Curated TPs + Mixer feed **[Cat 1]**: `TP_H_TRIG`, `TP_H_VDD`, `TP_H_OUT`, `TP_P12_HHAT`, `TP_N12_HHAT`, `R_NORM3`.
- **Category 3 Findings (Hi-Hat)**:
  1. **Unprotected `H_VT3` / `H_VT4` `V_EBO` & `ACC` Cascade Interaction**: `H_VT3` sees `~17.8 V` reverse `V_EB` at idle; `H_VT4` sits at `6.27 V`; `H_VT5` (`DECAY CV` clamp) also exceeds `5 V` `V_EBO` if `>+5 V` `DECAY CV` arrives while `H_C22 = 0 V` (inherited from `EDUHHAT2.sch`).
  2. **Symbol/BOM/Cosmetic Notes**: `H_DD1` inherits KiCad's default `4xxx:40106` `Datasheet` URL (`HEF40106B.pdf`—contradicting `docs/specs/hi-hat.md`, though `MPN` `CD40106BM96` / `C38184` are correct); `H_R_LED_C` (`330R`) uses Extended LCSC `C105881` instead of Basic `C23138`; `H_SW1`'s internal nets are named `H_SW2_*`; `H_U1D` rail-to-rail `±11.4 V` swing raises accented `H_TRIG_PULSE` slightly (`~5.6 V` vs. `~4.8 V`).

---

### 3.4 FM Drum — `EDUFMD2.sch` (`schematics/fm-drum.pdf`) vs. Sheet 6 (`combined_fm_drum.kicad_sch`)

- **Totals**: Reference `130` (`121` BOM + `9` TPs) → Combined Unit `133` on Sheet 6 (`129` `F_*` + `4` `TP_F_*`) + `8` FM power parts on Sheet 2 + `R_NORM4` on Sheet 1 = `142` FM-associated parts.
- **Op-Amp Consolidation (`1× TL074 + 1× TL072` → `2× TL074H`, `F_U1` & `F_U2`) [Cat 2]**:
  - `DA1A–DA1D` (`TL074`) → `F_U1A–F_U1D` (`TL074H`, identical unit & pin assignments).
  - `DA2A (1,2,3)` (`TL072`) → `F_U2A (1,2,3)` (Trigger comparator).
  - *(new)* → `F_U2B (7,6,5)` (`+DECAY_ENV_BUF` unity follower) & `F_U2C (8,9,10)` (`-DECAY_ENV_BUF` unity inverter via `F_R66`, `F_R67` `100k`).
  - `DA2B (7,6,5)` (`TL072`) → `F_U2D (14,13,12)` (Transimpedance VCA).
- **Exact RefDes Mapping (`EDUFMD2.sch` → Combined Unit)**:

| Reference (`EDUFMD2.sch`) | Combined Unit | Value / Change | Cat |
| --- | --- | --- | :---: |
| `XP1`, `VD7`/`VD9`, `R34`/`R35`, `C4`/`C5`, `C6`/`C7` | `J_PWR`, `VD_PWR_POS/NEG`, `R_PWR_F_P/N`, `C_PWR_F_P/N`, `C_DEC_F_P/N` | Shared entry + `SS34`; FM star branch `10R 0.25W` + `47uF/35V` + `100nF` | 1, 2 |
| `DA1` (`TL074`), `DA2` (`TL072`) | `F_U1` (`TL074H`), `F_U2` (`TL074H`) | `DA2` expanded to `TL074H` to add bipolar VCA offset-null buffers `F_U2B`/`F_U2C` | 2 |
| `C1`, `C2`, `C8`, `C11/16`, `C17`, `C18` | `F_C1`, `F_C2`, `F_C8`, `F_C11/16`, `F_C17`, `F_C18` | Exact values (`10nF`, `2.2nF`, `330pF`, `470pF`, `5.6nF`, `15nF`), `0805` `C0G` | 2 |
| `C3` (`470nF`) | `F_C3` | `470nF` `1206` `50 V` X7R (`C97963`) | 2 |
| `C9`, `C10`, `C12`, `C13` | `F_C9`, `F_C10`, `F_C12`, `F_C13` | `100nF` `0603` X7R on `F_U1`/`F_U2` | 2 |
| `C19` (`1uF Film`) | `F_C19` | `1uF` WIMA MKS2 `5.0 mm` THT box film (`A-933`) | 2 |
| `R1–R6` (pots) | `F_R1–F_R6` | Exact tapers & CW/CCW wiring (`A100k`, `A100k`, `B1M`, `B250k`, `B100k`, `A500k`), `MP→GND` | 2 |
| `R7–R33`, `R36–R60` (52×) | `F_R7–F_R33`, `F_R36–F_R60` | **100% value parity** (`0603` `1%` SMD, incl. `1%` VCO cores & `F_R53 = 47R`) | 2 |
| `R61` (`2M` W205 trim) | `F_R61` (`100k` `TC33X` SMD trim) | Redesigned from unipolar `2M` rheostat to bipolar `100k` divider (`1=+BUF`, `3=-BUF`, `2=W→F_R56`; CW shifts `FM_PRE_OUT` positive) | 2 |
| `SW1` (`FM ON/OFF`), `SW2` (`SHAPE`) | `F_SW1` (`FM`), `F_SW2` (`SHAPE`) | `2MS1` (`A-6087`), exact pin connections `1/2/3` (see Cat 3 lever note below) | 2, 3 |
| `VD1–3,5,6,8,10–17` (14×) | `F_VD1–3,5,6,8,10–17` | `1N4148WS` `SOD-323`; **all 14 polarities match 100%** | 2 |
| `VD4 + VD19`, `VD18 + VD20` | `F_VD_ACC`, `F_VD_DCV` | Consolidated `1N4148` clamp pairs into `BAT54S` (`1=GND`, `2=+12V_FM`, `3=COM`) | 2 |
| `VT2,3,6–8,10–12` (`BC548B`); `VT1,4,5,9,13` (`BC558`) | `F_VT2,3,6–8,10–12` (`BC848B`); `F_VT1,4,5,9,13` (`BC858B`) | Explicit `B`-bin `SOT-23` (`F_VT12` = VCA); pinouts verified | 2 |
| `XS1`, `XS3`, `XS4`, `XS5` | `F_XS1`, `F_XS3`, `F_XS4`, `F_XS5` | `WQP-PJ398SM`; `XS1/3/4 TN=GND`, `XS5 TN=NC` (pre-`F_R60` → `R_NORM4` → Mixer `IN 4`) | 1, 2 |
| `XS2` (`ACC`, `SW=NC`) | `F_XS2` (`ACC`) | `TN ← HHAT_ACC_T` (end of passive `ACC` cascade) | 1, 3 |
| `TP4` (`B`, `VCO1_TRI`), `TP7` (`G`, `DECAY_ENV`) | `TP_F_VCO1`, `TP_F_ENV` (`DECAY_ENV_BUF`) | `TP_F_ENV` moved from unbuffered `C19` to `F_U2B.7` (`RH-5001` `DNP`) | 1, 2 |
| `TP1`, `TP2`, `TP3`, `TP5`, `TP6`, `TP8`, `TP9` (`7×`) | *(Removed)* | Dropped in Combined-Unit 33-TP manifest | 1 |

- **Added FM Drum Components (`24` parts)**:
  - Manual `TRIG` button & diode-OR **[Cat 2]**: `F_SW3` (`TS-1112F`), `F_R62` (`1k`), `F_R63` (`100k`), `F_C1B` (`10nF` C0G), `F_VD21`, `F_VD22` (`1N4148WS`).
  - Stretched LED driver **[Cat 2]**: `F_R_LED_CHG` (`100R`), `F_VD_LED` (`1N4148WS`), `F_C_LED` (`1uF` `0805` X7R), `F_R_LED_TOP` (`10k`), `F_R_LED_BOT` (`22k`), `F_VT14` (`BC848B`), `F_R_LED_E` (`560R`), `F_R_LED_C` (`220R`), `F_D_TRIG` (`LED_3mm`).
  - `TUNE CV` clamp **[Cat 2]**: `F_R65` (`1k`), `F_VD_TCV` (`BAT54S`).
  - Bipolar VCA null inverter **[Cat 2]**: `F_R66`, `F_R67` (`100k` `1%`).
  - Curated TPs + Mixer feed **[Cat 1]**: `TP_F_TRIG`, `TP_F_VCA`, `TP_P12_FM`, `TP_N12_FM`, `R_NORM4`.
- **Category 3 Findings (FM Drum)**:
  1. **Unprotected `F_VT4` (`BC858B`) & `F_VT6` (`BC848B`) Collapse the Shared `ACC` Cascade**: `F_R20 (10k) + F_R22 (3.3k) = 13.3 kΩ` pulls `F_VT4.E` directly toward `-11.3 V` (`F_U2A.1` idle), while `K_R34 (100 kΩ)` pulls `F_VT4.B` to `+11.5 V` (`~22.3 V` reverse bias across `F_VT4`, `4.4×` `V_EBO_max = 5 V`). Reverse-avalanche breakdown in `F_VT4` through `13.3 kΩ` easily drags the entire shared `ACC` cascade (`KICK_ACC_T` / `SNARE_ACC_T` / `HHAT_ACC_T`) down toward `~0 V` (`-0.35 V` clamp) whenever FM Drum sits idle, forcing all 4 unpatched **Voices** into the unaccented state. `F_VT6` also sees `~-10.8 V` on its base (`> 6 V` `V_EBO`) at idle.
  2. **`F_SW1` (`FM`) & `F_SW2` (`SHAPE`) Toggle Lever Direction (`rot=0°`)**: In `SW_Toggle_SPDT_Dailywell_2MS1` (`rot=0°` in `combined_unit.kicad_pcb`), Pad `1` is UP and Pad `3` is DOWN. Because a toggle lever pivots opposite its internal contact, **UP** closes `2↔3` (**`FM OFF`** / **`PULSE`**) and **DOWN** closes `2↔1` (**`FM ON`** / **`SINE`**)—counter-intuitive for `FM` unless rotated `180°` or explicitly silkscreened UP=`OFF`/`PULSE`.
  3. **Spec / BOM / Datasheet Hygiene**: `F_C19` carries truncated MPN `MKS2C041001F00` (vs. `S_C10`'s `MKS2C041001F00JSSD`); `modules/combined-unit/kicad/datasheets/manifest.json` cached mismatched `BC848B` (`C53477867`, flagged `"wrong"`) and `BC858B` (`C7461206`) PDFs vs. BOM `C181142`/`C181148`; `docs/specs/fm-drum.md` line 48 inaccurately describes `F_VD_TCV` as protecting against negative CV (`F_VD2` already blocks negative voltages—`F_VD_TCV` clamps `>+12 V` hot CV); `TL074H` `±11.3 V` swing shifts VCO pitch `~10%` down (documented) and drives `F_VT2`/`F_VT7`/`F_VT9` `~10%` harder.

---

### 3.5 Output Mixer 2 — `EMIXDR1.sch` (`schematics/output-mixer-2.pdf`) vs. Sheet 7 (`combined_mixer.kicad_sch`)

- **Totals**: Reference `81` (`79` BOM + `2` TPs) → Combined Unit `72` on Sheet 7 (`68` `M_*` + `4` `TP_M_*`) + `16` `MIX`/`HP` power parts on Sheet 2 + `R_NORM1–R_NORM4` on Sheet 1.
- **Op-Amp & Power Consolidation (`2× TL074 + NJM4556AD` → `2× TL074H + OPA1688IDR`) [Cat 2]**:
  - `DA1` (`TL074`) → `M_U1` (`TL074H`, `±12V_MIX`, identical pins `U1A–U1D`).
  - `DA2` (`TL074`) → `M_U2` (`TL074H`, `±12V_MIX`, `U2B–U2D` identical pins; unused `DA2A` repurposed as `M_U2A` `SIG` LED unity buffer).
  - `DA3` (`NJM4556AD` DIP-8) → `M_U3` (`OPA1688IDR` SOIC-8, `C206212`, dedicated `±12V_HP`, pins `U3A`/`U3B` identical).
- **Exact RefDes Mapping (`EMIXDR1.sch` → Combined Unit)**:

| Reference (`EMIXDR1.sch`) | Combined Unit | Value / Change | Cat |
| --- | --- | --- | :---: |
| `XP1`, `VD1`/`VD2` | `J_PWR`, `VD_PWR_POS/NEG` (`SS34`) | Shared Combined-Unit entry | 1, 2 |
| `R11`, `R12` (`10R`), `C1`, `C2` (`47uF/16V`), `C3`, `C4` (`0.1uF`) | `R_PWR_M_P/N` + `R_PWR_HP_P/N` (`10R 0.5W`), `C_PWR_M/HP_P/N` (`47uF/35V`), `C_DEC_M/HP_P/N` (`100nF`) | Split into 2 surge-rated `0.5 W` `1206` star branches (`±12V_MIX` & `±12V_HP`); `16 V → 35 V` | 1, 2 |
| `DA1`, `DA2` (`TL074`), `DA3` (`NJM4556AD`) | `M_U1`, `M_U2` (`TL074H`), `M_U3` (`OPA1688IDR`) | `M_U2A` drives `SIG` LED; `M_U3` replaces `NJM4556` on `±12V_HP` | 2 |
| `C5–C10` (`0.1uF`) | `M_C5–M_C10` (`100nF` `0603` X7R) | Local decoupling for `M_U1–M_U3` | 2 |
| `C11` (`1uF`) | `M_C11` (`1uF` WIMA MKS2 film, `A-933`) | **Relocated from `DRIVE→DA2D.12` (PDF) to `M_XS9.T→M_POST_INS_AC`** (`M_R30`/`M_U2B.5`) | 2, 3 |
| `C12`, `C13` (`220pF`), `C14` (`22pF`) | `M_C12`, `M_C13`, `M_C14` | Exact values (`220pF`, `22pF`), `0805` `C0G` (`f_-3dB ≈ 219 kHz`) | 2 |
| `R1–R9` (`A100k`), `R10` (`B100k`) | `M_R1–M_R9` (`A100k`), `M_R10` (`B100k`) | Alpha `pot_9mm` (`RD901F`, `MP→GND`); exact tapers & `1=CCW/2=W/3=CW` (Standalone uses tall trimmers) | 1, 2, 3 |
| `R13–R41` (29×) | `M_R13–M_R41` | **100% value parity** (`0603` `1%`, except `M_R38`/`M_R39` `10R` `1206` `0.25 W`) | 2 |
| `VD3`, `VD4` (`1N4148`) | `M_VD3`, `M_VD4` (`1N4148WS`) | Anti-parallel clippers, exact polarities | 2 |
| `XS1–XS4` (`INPUT 1–4`, `SW=GND`) | `M_XS1–M_XS4` (`IN 1–4`) | **`TN` changed `GND → MIX_IN1_NORM..4`** from `R_NORM1–R_NORM4` | 1 |
| `XS5` (`PHONES`), `XS10` (`LINE`) | `M_XS5`, `M_XS10` | `WQP-PJ366ST` custom `10.0 mm` TRS footprint (`A-7897`), exact `T/R/S` | 2 |
| `XS6` (`SEND`), `XS7` (`RETURN`), `XS8` (`INS OUT`), `XS9` (`INS IN`) | `M_XS6`–`M_XS9` | `WQP-PJ398SM`, exact normalling (`XS7.TN=GND`, `XS6/8.TN=NC`, `XS9.TN=INSERT_FX_IN_NORM`) | 1, 2 |
| `XP2/XS11` (`1×16`), `XP3/XS12` (`1×20`), `X1/X2` | *(Removed)* | Single-PCB consolidation eliminates inter-board headers & chassis pads | 2 |
| `TP1` (`A`), `TP2` (`B`) | `TP_M_DRY`, `TP_M_DRV` | `RH-5001` (`DNP`) on `DRIVE_CCW` & `DRIVE_CW` | 1, 2 |

- **Added Mixer Components**: `M_R_INS_PROT` (`1k` `0603`) + `M_VD_INS` (`BAT54S` to `±12V_MIX`), `M_R_LED` (`1k` `0603`) + `M_D_SIG` (`Tayda_A-1076` bipolar R/G LED), `TP_M_SEND`, `TP_M_POST`, `TP_P12_MIX`, `TP_N12_MIX`, `TP_P12_HP`, `TP_N12_HP`, `C_DEC_HP_P/N`, and Root `R_NORM1–R_NORM4`.
- **Category 3 Findings (**Mixer**)**:
  1. **`C11` (`1 µF`) Placement vs. `EMIXDR1.sch` PDF**: `combined_mixer` (`M_C11`) fixes a floating JFET input (`DA2D.12`) in `schematics/output-mixer-2.pdf` and correctly AC-couples `INSERT FX IN` (`1.59 Hz`), matching `schematics/output-mixer-2.md` and `manuals/OUTPUT_MIXER2_MANUAL_v2.pdf` p. 19—previously undocumented as a PDF erratum.
  2. **`M_U3` Symbol Reuse**: `M_U3` (`OPA1688IDR`, `C206212`) instantiates KiCad's `Amplifier_Operational:OPA1678` symbol (100% pin-compatible `SOIC-8`; only hidden `Datasheet` URL references `opa1678.pdf`).

---

## 4. Discrepancies Between `schematics/*.pdf` and `schematics/*.md`

Direct visual inspection of all five PDFs in [`schematics/`](../../schematics/) identified the following discrepancies in the extracted `.md` files:

| File | Severity | Discrepancy Found |
| --- | :---: | --- |
| [`schematics/output-mixer-2.md`](../../schematics/output-mixer-2.md) vs. [`output-mixer-2.pdf`](../../schematics/output-mixer-2.pdf) | **HIGH** | **Mis-transcribes `C11` (`1 µF`) placement**: `.pdf` (`EMIXDR1.sch` Zones 5A–6A & 6C) wires `C11` from `DRIVE` (`XS12.17`) → `DA2D.12` (with no bias resistor to `GND`!) and wires `INSERT_FX_IN` (`XS12.13`) directly to `R30` (`100 kΩ`) + `DA2B.5`. `.md` (lines 39, 126, 276, 282–283) instead places `C11` between `INSERT_FX_IN` and `R30`/`DA2B.5`. Also minor: `.pdf` prints `RETURN FX LVL` beneath jack `XS7` while `.md` correctly assigns `RETURN FX` to `XS7` and `RETURN FX LVL` to `R9`. |
| [`schematics/kick-drum.md`](../../schematics/kick-drum.md) vs. [`kick-drum.pdf`](../../schematics/kick-drum.pdf) | **MED** | 1. **Line 104 `R6` (`TONE`) contradiction**: Line 63 & PDF wire `R6` so `50 kΩ` (`212 Hz` dark) is at **CW**, whereas Line 104 prose says *"fully CCW (`50k`), `f_c ≈ 212 Hz`"*.<br>2. **Line 97 `VD6` polarity prose backwards**: Netlist & PDF have `VD6.A = CLICK_NODE`, `VD6.K = GND` (positive-going clamp), whereas Line 97 prose says *"clamps negative-going recovery to `GND`"*.<br>3. **Line 90 unedited draft self-correction**: Contains *"—wait: VT1 is a PNP..."* mid-paragraph.<br>4. **`R6` symbol notation**: PDF draws `R6` with numeric `1/2/3` pins (`1=RES_OUT`, `2+3=TONE_OUT`) rather than `CW/CCW`. |
| [`schematics/fm-drum.md`](../../schematics/fm-drum.md) vs. [`fm-drum.pdf`](../../schematics/fm-drum.pdf) | **LOW** | **Section 6 line 124 ring-modulator current direction inverted**: Prose states current flows into `VT9.B` (`R38`) and out `VT9.E` (`RM_TOP`). Because `VT9` is PNP (`BC558`) and `VD8.K`/`VD10.K` tie to `VT9.E`, conventional current actually flows **into `VT9.E` and out `VT9.B`** (`.md` netlist table is correct; all 130 BOM items & 77 nets match PDF 100%). |
| [`schematics/snare-drum.md`](../../schematics/snare-drum.md) vs. [`snare-drum.pdf`](../../schematics/snare-drum.pdf) | **LOW** | 1. PDF prints literal typo `33nF,Flim` on `C12` (normalized to `Film` in `.md`).<br>2. Line 100 calls the Sallen-Key HPF *"Equal-component"* (strictly equal-capacitor `1nF`/`1nF`, unequal-resistor `22k`/`100k`).<br>3. **Verification note**: PDF visually confirms `VD8.A` connects to `VT3.E` (`TRIG_PULSE`), matching `.md` and `docs/specs/snare-drum.md` (correcting an erroneous claim in `docs/research/cross-voice-schematic-audit.md` that `VD8` tapped `DA3A.1`). |
| [`schematics/hi-hat.md`](../../schematics/hi-hat.md) vs. [`hi-hat.pdf`](../../schematics/hi-hat.pdf) | **NONE** | Zero electrical or netlist discrepancies (`.md` only fills in inferred ceramic dielectrics and DIP-8/14 power pin numbers omitted on PDF boxes). |

---

## 5. PDF Visual & Companion-Documentation Drift Notes

- **Visual Inspection of `modules/combined-unit/kicad/combined_unit.pdf`**:
  - All 7 A3 sheets render cleanly (`0` overlapping wires, `0` ERC violations), with KiCad 10 red `X` DNP markers displayed on all `33` `RH-5001` test points and `S_VT2_THT`.
  - Minor cosmetic text crowding appears in dense clusters—Sheet 3 (`K_R13` / `K_VT2` and `+12V_KICK` near `K_R17`), Sheet 4 (`S_VT2` / `S_VT2_THT` and `S_VD4` / `S_VT1`), and Sheet 6 (`F_VT4` / `F_VD_ACC`)—with zero connectivity or netlist impact.
- **Companion Documentation Drift Observed During Audit**:
  - [`modules/combined-unit/analysis/schematic_review.md`](../../modules/combined-unit/analysis/schematic_review.md) and [`modules/combined-unit/analysis/design_review.md`](../../modules/combined-unit/analysis/design_review.md) (`2026-11-30`) still reference SMD electrolytics (`423` SMD parts, `C2836437`/`C2836440`), whereas current `combined_unit.pdf` / `.net` / BOM (since commits `22f6118` and `f251769`) use THT radial electrolytics (`409` SMD + `94` manual THT, `Tayda A-987`/`A-6764`).
  - [`docs/specs/combined-unit.md`](../specs/combined-unit.md) still cites a **2-layer** PCB (`combined_unit.kicad_pcb` / `design_review.md` is **4-layer**), lists Hi-Hat standalone as `10 HP` (locked `8 HP` in [`docs/specs/hi-hat.md`](../specs/hi-hat.md)) and FM Drum standalone as `12 HP` (locked `16 HP` in [`docs/specs/fm-drum.md`](../specs/fm-drum.md)), and sums standalone HP to `58 HP` (line 12) vs. `60 HP` (line 37).
  - [`docs/specs/snare-drum.md`](../specs/snare-drum.md) (lines 11, 55) and [`docs/research/cross-voice-schematic-audit.md`](cross-voice-schematic-audit.md) (line 73) quote HPF `Q ≈ 0.47` (`C17=C19=1nF, R35=22k, R37=100k`); actual `Q = 0.5·√(100k/22k) = 1.066` (`0.469` is damping ratio `ζ = 1/(2Q)`).

---

## 6. Recommended Follow-Up Actions

1. **[P0 — Electrical Fix] Add `V_EBO` protection across all four Voices' `ACC` shunts and Snare `S_VT5`**:
   - Pass `protect_bjt_vebo=True` (or make `True` default) in `kick_drum_voice`, `snare_drum_voice`, and `hi_hat_voice` inside `modules/combined-unit/circuit.py` / `shared/circuits/blocks.py`.
   - Add equivalent blocking/clamping protection on FM Drum (`F_VT4` / `F_VT6` in `shared/circuits/fm_drum.py`) and Snare `S_VT5` (`S_R46` `SNAPPY CV` normalling in `shared/circuits/snare_drum.py`) so idle comparators and `+12 V` pull-ups cannot reverse-breakdown `BC858B`/`BC848B` junctions, collapse the shared `ACC` cascade, or leak noise at idle.
2. **[P1 — Trigger Loading & LED Margin] Decouple `1 µF` LED stretchers from `TRIG_PULSE`**:
   - Isolate Snare `S_C_LED` (`1 µF`, currently `0 Ω` series) and Kick `K_C14` (`1 µF`, currently `100 Ω` series) from `VT*.E` (e.g., series isolation resistor / smaller timing cap + higher discharge R, or tapping `TRIG_COMP_OUT` before the emitter follower) and increase Snare `S_U2B` unaccented LED current margin.
3. **[P2 — Mechanical & Documentation Hygiene]**:
   - Confirm `F_SW1` (`FM`) and `F_SW2` (`SHAPE`) toggle lever orientation (`rot=180°` vs. explicit panel silkscreen labels for UP=`OFF`/`PULSE`).
   - Document the `schematics/output-mixer-2.pdf` `C11` erratum in `schematics/output-mixer-2.md` and `docs/specs/output-mixer-2.md`; fix prose typos in `schematics/kick-drum.md` and `schematics/fm-drum.md`; refresh stale stackup/HP/electrolytic counts in `docs/specs/combined-unit.md`, `schematic_review.md`, and `design_review.md`.

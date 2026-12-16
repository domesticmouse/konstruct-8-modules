# FM Drum — Design Spec

> **Status**: Locked  
> **Terminology**: Follows [`GLOSSARY.md`](../../GLOSSARY.md) (**Voice**, **Reference schematic**, **Standalone module**, **Combined unit**, **Design spec**) and [`docs/standards/shared-module-standards.md`](../standards/shared-module-standards.md).  
> **Wayfinder Ticket**: [Review improvements and lock design spec: FM Drum](https://github.com/domesticmouse/konstruct-8-modules/issues/8)

---

## Summary & HP Target

The FM Drum **Standalone module** is an all-analog 3U Eurorack dual-VCO FM percussion synthesizer rebuilding Moritz Klein × Erica Synths `EDUFMD2.sch` (`v2.0`). It preserves the **Reference schematic**'s signature synthesis core—hard-synced modulator (`U1C`/`U1B`, `VT2`/`VT3`) and carrier (`U1D`/`U1A`, `VT7`/`VT8`) triangle-core VCOs with `SW1` (`FM` `ON`/`OFF`), shared unipolar `TUNE CV` floor (`VT1`/`VT5`) and pitch-sweep envelope (`C3`/`R4`/`R3`), dynamic diode-shaped sine shaper + attack click (`VT10`/`C17`/`VD13`–`VD16`/`R52`), XOR diode-bridge ring modulator (`VD8`/`VD10`–`VD12`/`VT9`) feeding a BJT emitter-follower Sallen-Key high-pass filter (`VT11`, `f_c ≈ 7.57 kHz`, `Q ≈ 0.22`), `SW2` (`SHAPE` `SINE`/`PULSE`) selector, and current-controlled `BC848B` transimpedance VCA (`VT12`/`U2D`) gated by the accented decay envelope (`C19`/`R6`/`VT13`)—while consolidating op-amps to `2× TL074H`, fixing the VCA DC-offset bug with a `U2B`/`U2C` bipolar `±DECAY_ENV_BUF` null, resolving manual-vs-schematic errata, and modernizing power, CV/accent clamping, manual auditioning, and panel ergonomics.

- **Target Width**: **16 HP (`80.90 mm` × `128.50 mm` 3U panel; centered `78.90 mm` × `108.00 mm` 2-layer sandwich PCB)**
- **Width Rationale**: Matches the original 16 HP `mki × es.edu` FM Drum faceplate slot while expanding `B.Cu` area to `~8,521 mm²` for `~154` parts, housing two large hero `TUNE 1`/`TUNE 2` knobs (`37.90 mm` pitch), a 4-across modulation/decay row (`18.50 mm` pitch), a left `TRIG` button + `D_TRIG` LED audition zone paired with right-hand `FM`/`SHAPE` toggles, and a unified 5-jack bottom I/O bay (`15.00 mm` pitch).

---

## Reference Schematic & Errata Resolution

- **Primary Sources**: [`schematics/fm-drum.md`](../../schematics/fm-drum.md), `schematics/fm-drum.pdf` (`EDUFMD2.sch` v2.0, 2025-02-24), `manuals/FM_DRUM_MANUAL_v2.pdf`, and [`docs/research/cross-voice-schematic-audit.md`](../research/cross-voice-schematic-audit.md).

| Item / Discrepancy | Source Observation | Locked Disposition |
| --- | --- | --- |
| **`!! MUST BE BC548B !!` on `VT12` (and all 8 NPNs)** | `EDUFMD2.sch` flags `!! MUST BE BC548B !!` on VCA transistor `VT12` and specifies `BC548B` for all 8 NPNs (`VT2, VT3, VT6–VT8, VT10–VT12`). | **Lock `VT12` (and all NPNs) to explicit `B` gain bin `BC848B` (`SOT-23`)**: Same silicon die as `BC548B` (`hFE = 200–450` @ `2 mA`); no `TO-92` fallback footprint needed. |
| **VCA DC-offset flaw & `R61` (`2M` W205) unipolar workaround** | `FM_DRUM_MANUAL_v2.pdf` pp. 14–17, 72 notes `VT12`/`DA2B` produces an envelope-dependent DC offset whose polarity depends on the individual `TL072` (`DA2`); stock `R61` (`2M`) + `R56` (`1M`) on `+DECAY_ENV` only cancels **positive** offsets, forcing `TL072` chip-swapping or omitting `R61` when negative. | **Replace with `U2B`/`U2C` bipolar `±DECAY_ENV_BUF` offset null**: Buffer `DECAY_ENV` with `U2B`, invert with `U2C` (`-1×`), and span a standard **`100k` `B.Cu` SMD trimmer (`R61`)** across `+DECAY_ENV_BUF` and `-DECAY_ENV_BUF` into `R56` (`1M`) → `U2D.13` (`VCA_SUM`). Delivers symmetric `±10 µA` cancellation with zero idle DC offset, zero loading on `C19`, and zero chip-swapping. |
| **Manual BOM vs. schematic resistor mismatch (`5k6` vs. `R22 = 3.3k`)** | `FM_DRUM_MANUAL_v2.pdf` p. 4 BOM lists `5k6 ×1` and zero `3.3k`, whereas `EDUFMD2.sch` specifies `R22 = 3.3k` in the accent shunt divider and zero `5.6k`. | **Lock `R22 = 3.3k` per `EDUFMD2.sch`**: Preserves the `~2.2V` unaccented vs. `~10.5V` accented (`~4.8:1`) trigger buffer step. |
| **Manual BOM vs. schematic decoupling caps (`4×` vs. `6× 100nF`)** | `FM_DRUM_MANUAL_v2.pdf` p. 5 BOM lists `100 nF ×4` (15 caps total), whereas `EDUFMD2.sch` has `6× 0.1µF` (`C6/C7` entry, `C9/C10` `DA1E`, `C12/C13` `DA2C`). | **Retain all `6× 100nF` decoupling caps**: `C6/C7` at power entry, `C9/C10` at `U1` pins 4/11, and `C12/C13` at `U2` pins 4/11. |
| **Precision `1%` VCO triangle-core resistors** | `EDUFMD2.sch` marks 8 resistors `1%` across both VCO cores (`R12, R13, R18` `100k 1%` + `R14` `51k 1%` on VCO2; `R32, R33, R39` `100k 1%` + `R36` `51k 1%` on VCO1). | **Populate as `0603` `1%` SMD**: Keep `100k` ×6 and `51k` ×2 (`51k` preserves intentional compensation for `VT2`/`VT7` `V_CE(sat)`). |
| **Explicit `,Film` capacitors (`C2, C8, C11, C16–C19`) & `C3` (`470nF`)** | `EDUFMD2.sch` marks `,Film` on `C2` (`2.2nF`), `C8` (`330pF`), `C11`/`C16` (`470pF`), `C17` (`5.6nF`), `C18` (`15nF`), and `C19` (`1µF`), leaving `C3` (`470nF`) unmarked. | **Tiered C0G / X7R / WIMA rule**: `0805` `50V` `5%` C0G/NP0 for `<= 15 nF`, `1206` `50V` X7R for DC-only `C3` (`470nF`), and **THT `5.0 mm` WIMA MKS2 `1µF` box film** (`C19`, `B.Cu`). |
| **Skipped designators `C14`, `C15` & rotated `GND` symbols on PDF** | `EDUFMD2.sch` skips `C14`/`C15` and renders 90°-rotated `GND` symbols on `R9` and `XS1`–`XS4`. | **Documented**: Preserve stock `C1–C13, C16–C19` numbering; SKiDL schematic uses standard upright `GND` symbols. |

---

## Circuit Improvements

All improvements remain strictly within the preservation envelope—both hard-synced triangle-core VCOs (`SW1` `FM`), sine shaper + dynamic timbre + click (`VT10`/`VD13`–`VD16`/`C17`/`R52`), XOR diode-bridge ring modulator (`VD8`/`VD10`–`VD12`/`VT9`), `VT11` emitter-follower Sallen-Key HPF (`C11`/`C16` `470pF`, `C18` `15nF`, `f_c ≈ 7.57 kHz`), `SW2` (`SHAPE`), and the `BC848B` transimpedance VCA topology remain electrically faithful to `EDUFMD2.sch`.

1. **Standardized `±12V` Power Entry (`J_PWR` / `XP1`)**:
   - Shrouded, keyed `2×5` (`2.54 mm`) `B.Cu` IDC header with mandatory `B.SilkS` **`-12V` / `RED STRIPE`** keepout strip (`0.8 mm` bar).
   - Series `SS14` / `B5819W` (`SOD-123`) Schottky reverse-polarity diodes (`VD7`, `VD9`), `10Ω` `1206` (`0.25 W`) series filter/sacrificial resistors (`R34`, `R35`), upgraded **`47µF / 35V`** THT radial aluminum electrolytic bulk caps (`C4`, `C5`, Tayda `A-6764`), `100nF` entry decoupling (`C6`, `C7`), and local `100nF` decoupling at `U1` (`C9`, `C10`) and `U2` (`C12`, `C13`) pins 4 and 11.
2. **Trigger Input (`XS1`) & Manual `TRIG` Push-Button (`SW3`)**:
   - External `TRIG` jack (`XS1`, normalled `GND`) retains the stock `100k` pull-down (`R7`), `10nF` (`C1`) / `39k` (`R10`) differentiator (`τ = 0.39 ms`), `1N4148W` negative clamp (`VD1`), and `~2.98V` comparator threshold (`R8 = 100k`, `R9 = 33k` into `U2A`).
   - Manual `TRIG` momentary button (`SW3`, Tayda `A-4812`) drives a **dedicated parallel differentiator and diode-OR** directly into `TRIG_DIFF` (`U2A.3`): `+12V` → `SW3` (NO) → `1k` current-limit (`R62`) → `100k` discharge pull-down (`R63` to `GND`) + `10nF` differentiator (`C1B`) → `1N4148W` negative recovery clamp (`VD21` to `GND`) → `1N4148W` OR diode (`VD22`, anode at `C1B`/`VD21`, cathode to `TRIG_DIFF`).
   - **Why dedicated OR at `TRIG_DIFF`**: Adds **zero** diode drop to the external `TRIG` jack (preserving `3.3V` trigger margin), fires even if an external cable sits at `0V`, and holding `SW3` never blocks incoming external triggers.
3. **`ACC` (`XS2`), `DECAY CV` (`XS4`) & `TUNE CV` (`XS3`) Input Hardening**:
   - **`ACC` (`XS2`)**: Normal `XS2.TN` to **`+12V` via `100k` (`R64`)** and consolidate `VD4`/`VD19` into a **`BAT54S` (`SOT-23`) dual-rail Schottky clamp** (`VD_ACC`, `+12V` / `GND`) after `R15` (`1k`). Holds PNP shunt `VT4` (`BC858B`) cleanly off when unpatched (**unpatched = full/accented punch**, `~10.5V` `TRIG_ACC_PULSE`); `0V` patched turns `VT4` on (soft hit, `~2.2V`); `+5V..+12V` patched restores full accented punch.
   - **`DECAY CV` (`XS4`)**: Keep `XS4.TN` normalled to **`GND`** (required for unpatched `DECAY` knob control via `VT13`) and consolidate `VD18`/`VD20` into a **`BAT54S` (`SOT-23`) dual-rail Schottky clamp** (`VD_DCV`, `+12V` / `GND`) after `R59` (`1k`).
   - **`TUNE CV` (`XS3`)**: Keep `XS3.TN` normalled to **`GND`** and insert **`1k` series (`R65`) + `BAT54S` (`VD_TCV`, `+12V` / `GND`)** ahead of `R5` (`B100k`, `~1%` attenuation). Clamps `>+12V` hot CV / ESD excursions to `+12V` (while `VD2` already blocks negative CV from reaching `VT1`/`VT5`) and clamps negative excursions at the `R5` top lug to `-0.3V`, preserving the full `0V..+12V` unipolar pitch floor range.
4. **Op-Amp Consolidation (`2× TL074H`, `SOIC-14`) Utilizing All 8 Channels**:
   - Consolidate `DA1` (`TL074`) + `DA2` (`TL072`) into **`2× TL074H` (`SOIC-14`)**—putting all four **Voices** on one shared op-amp BOM line (`TL074` pin-compatible fallback):
     - **`U1` (Dual Hard-Synced Triangle-Core VCOs — exact match to stock `DA1`)**:
       - `U1A` (`pins 1–3`): VCO1 carrier Schmitt trigger (stock `DA1A`)
       - `U1B` (`pins 5–7`): VCO2 modulator Schmitt trigger (stock `DA1B`)
       - `U1C` (`pins 8–10`): VCO2 modulator integrator (stock `DA1C`)
       - `U1D` (`pins 12–14`): VCO1 carrier integrator (stock `DA1D`)
       - *Note*: `TL074H`'s rail-to-rail output (`~±11.3V` vs. classic `TL074` `~±10.2V`) widens triangle swing `~10%` (shifting base pitch `~10%` downward, well inside `TUNE 1`/`TUNE 2` range) while eliminating phase-reversal risk.
     - **`U2` (Trigger, Bipolar Offset Null & VCA)**:
       - `U2A` (`pins 1–3`): Trigger comparator (stock `DA2A`)
       - `U2B` (`pins 5–7`): `DECAY_ENV` unity-gain buffer (`+DECAY_ENV_BUF`, zero loading on `C19`, feeds `TP7`)
       - `U2C` (`pins 8–10`): `-1×` inverter (`R66 = R67 = 100k 1%`, generating `-DECAY_ENV_BUF`)
       - `U2D` (`pins 12–14`): `VT12` VCA transimpedance output amp (stock `DA2B`, `R58 = 330k` feedback)
5. **Bipolar Envelope-Tracking VCA DC-Offset Null (`R61`, `R56`, `VT12`, `U2D`)**:
   - Replace stock unipolar `2M` W205 trimmer with a standard **`100k` `B.Cu` SMD trimmer (`R61`, e.g., Bourns `TC33X-2-104E`)** connected across `+DECAY_ENV_BUF` (`U2B.7`) and `-DECAY_ENV_BUF` (`U2C.8`), with its wiper feeding `R56` (`1M`) into `VCA_SUM` (`U2D.13`).
   - Delivers symmetric `±10 µA` offset cancellation strictly proportional to `DECAY_ENV`, `0V` idle DC offset (both ends of `R61` sit at `0V` when `DECAY_ENV = 0V`), zero loading on `C19`, clean `0V` nulling for both positive and negative `U2D`/`VT12` offset polarities without swapping op-amps, and identical `VT12` (`BC848B`) VCA tone.
6. **Buffered Trigger / Accent Panel LED (`D_TRIG` via `VT15`/`VT14`)**:
   - Tap `TRIG_ACC_PULSE` (`VT6.E`, `~2.2V` unaccented / `~10.5V` accented) through a pre-buffered 2-BJT high-side peak detector: `R_LED_CHG` (`10k`) / `R_LED_BOT` (`22k` to `GND`) → `VT15` (`BC848B` degenerated-CE pre-buffer, `R_LED_BE = 100Ω`, `R_LED_BC = 560Ω` to `+12V`) → `VD_LED` (`1N4148WS`) → high-side stretcher (`C_LED = 100nF` Basic `0805` X7R `||` `R_LED_DIS = 1M` to `+12V`). Keeps `C19` peak attenuation `< 0.4%` across `+3.3 V`/`+5 V`/`+10 V` triggers and keeps peak `VT6` collector current well within rating (`0 mA` idle, zero reverse-`V_EBO` stress).
   - Drive `D_TRIG` (`3 mm` diffused THT LED to `GND`) from `+12V` through **`VT14` (`BC858B` PNP current source)** (`R_LED_E = 1k` to `+12V`, `R_LED_C = 220Ω` to `D_TRIG.A`), delivering `~0.8–1.8 mA` soft visible flash on `+3.3 V` unaccented hits (`~2.4–3.8 mA` at `+5 V`) and `~6.1–7.0 mA` bright flash (`~30–47 ms` visible decay) on accented hits across both `TL074H` and classic `TL074`.
7. **Output Stage (`XS5`)**:
   - Preserve `U2D` transimpedance VCA amp (`R58 = 330k` feedback) and `R60 = 1k` series output protection (`XS5` `OUT`, `TN` `NC`). Native audio output is centered at `0V` DC after `R61` nulling, `~8–12 Vpp` depending on `SHAPE` and `ACC`.

---

## Component & SMD Strategy

- **Active Semiconductors (`B.Cu`, JLCPCB SMD PCBA)**:
  - **Op-Amps (`U1`, `U2`)**: `2× TL074H` (`SOIC-14`, TI `TL074HCDR` / `TL074HIDR`; standard `TL074` pin-compatible fallback).
  - **NPN Transistors (`VT2`, `VT3`, `VT6`–`VT8`, `VT10`–`VT12`, `VT15`)**: `9×` **`BC848B`** (`SOT-23`, explicit `B` gain bin, e.g., Nexperia `BC848B,215` / ONSemi `BC848BLT1G`). *Explicitly flag `VT12` (`!! MUST BE BC548B !!` in `EDUFMD2.sch`): never substitute unbinned `BC848` or `C` bin.*
  - **PNP Transistors (`VT1`, `VT4`, `VT5`, `VT9`, `VT13`, `VT14`)**: `6×` **`BC858B`** (`SOT-23`, explicit `B` gain bin).
  - **Diodes**: `SS14` / `B5819W` (`SOD-123`) for `VD7`, `VD9`; `BAT54S` (`SOT-23`) for `VD_ACC`, `VD_DCV`, `VD_TCV`; `1N4148W` (`SOD-323`) for `VD1`–`VD3`, `VD5`, `VD6`, `VD8`, `VD10`–`VD17`, `VD21`, `VD22`, `VD_LED`.
- **Capacitors**:
  - **VCO Cores / HPF / Sine Shaper / Differentiators (`<= 15 nF`)**: **`0805` `50V` `5%` C0G/NP0** SMD MLCCs for `C8` (`330pF`), `C11` (`470pF`), `C16` (`470pF`), `C2` (`2.2nF`), `C17` (`5.6nF`), `C1` (`10nF`), `C1B` (`10nF`), and `C18` (`15nF`) — eliminates DC-bias collapse, drift, and piezoelectric microphonics.
  - **Pitch-Sweep Envelope Timing (`C3`)**: **`1206` `50V` X7R** `470nF` SMD MLCC (DC-only path with negligible bias loss on `50V` `1206` dielectric).
  - **Main VCA Decay Envelope (`C19`)**: **`1× 1µF` THT `5.0 mm` box film (`WIMA MKS2 1µF 63V 5%`, Tayda `A-933` / alt `A-3290`)** mounted on `B.Cu` (marked `DNP` in JLCPCB CPL).
  - **Power Reservoirs (`C4`, `C5`)**: `47µF / 35V` THT radial aluminum electrolytic (`B.Cu`, Tayda `A-6764`, `5 × 11 mm`, `2.0 mm` pitch).
  - **Decoupling & LED Stretcher**: `0603` `100nF 50V X7R` (`C6`, `C7`, `C9`, `C10`, `C12`, `C13`) and `0805` `100nF 50V X7R` (`C_LED`, LCSC `C49678` Basic).
- **Resistors & Trimmer**:
  - **General & `1%` VCO Cores**: `0603` `1%` thick-film SMD (JLCPCB Basic preferred, including VCO core `100k`/`51k`, `R22 = 3.3k`, and `U2C` `100k`/`100k`).
  - **Power Series (`R34`, `R35`)**: `1206` `10Ω` `0.25 W` SMD.
  - **VCA Offset Trimmer (`R61`)**: `100k` SMD trimmer (`3×3 mm`, e.g., Bourns `TC33X-2-104E` or JLCPCB equivalent) on `B.Cu`.
- **Panel Hardware (`F.Cu`, THT — all marked `DNP` in JLCPCB CPL)**:
  - **Jacks (`XS1`–`XS5`)**: `5×` QingPu `WQP-WQP518MA` (`WQP-PJ398SM`, Tayda `A-7896` + nut `A-7899`/`A-7900`) vertical 3.5 mm mono switched (`6.2 mm` PTH GND drill, `9.5 mm` keepout).
  - **Potentiometers (`R1`–`R6`)**: `6×` `pot_9mm` (Alpha `RD901F-40-15R1-*`, M7×0.75 metal bushing, `10.0 mm` body height, `15 mm` round shaft, `Eurorack_Custom:Potentiometer_Alpha_RD901F-40-00D_Single_Vertical_CircularHoles_MP` with `MP` grounded to `GND`, `7.2 mm` PTH GND drill, `11.0 mm` keepout) preserving **all 6 original tapers** via Tayda SKUs: `A100k ×2` (`A-1855`, `R1`, `R2`), `B1M` (`A-1882`, `R3`), `B250k` (`A-1843`, `R4`), `B100k` (`A-1848`, `R5`), and `A500k` (`A-1661`, `R6`).
  - **Toggles (`SW1`, `SW2`)**: `2×` `10-48` SPDT `ON-ON` sub-miniature toggles (`Dailywell 2MS1` / Tayda `A-6087`, `5.2 mm` PTH GND drill, `8.2 mm` keepout). Both footprints are placed at **`rot = 180°`** (Pad `1` at `(0, +2.54 mm)` DOWN, Pad `3` at `(0, -2.54 mm)` UP) while preserving 100% `EDUFMD2.sch` pin numbering (`SW1.1 = VCO2_TRI`, `SW1.3 = GND`; `SW2.1 = SINE_OUT`, `SW2.3 = PULSE_OUT`) so flipping the bat **UP** closes `2 ↔ 1` (**`FM ON`** / **`SINE`**) and **DOWN** closes `2 ↔ 3` (**`FM OFF`** / **`PULSE`**).
  - **Manual `TRIG` Push-Button (`SW3`)**: `1×` Tayda `A-4812` (`TS-1112F`, `12×12×7.3 mm` THT tactile switch, `3.8 × 3.8 mm` square stem, `Button_Switch_THT:SW_PUSH-12mm`) + snap-on Round Tactile Cap (Tayda `A-4819` red; series datasheet `A-4814.pdf`: `Ø11.5 mm` upper button OD, `Ø12.8 mm` bottom retention flange OD, `7.6 mm` cap height). Tighten front-panel cutout to **`12.0 mm` NPTH** for `0.25 mm` radial clearance around the `Ø11.5 mm` button while keeping the `Ø12.8 mm` flange captive behind the panel, and physically test-fit assembled height (`~11.9–12.5 mm`) against the `10.5 mm + 1.6 mm = 12.1 mm` PCB-to-panel stack before freezing panel Gerbers.
  - **Indicator LED (`D_TRIG`)**: `1×` `3 mm` diffused THT LED (Tayda `A-261`, `LED_THT:LED_D3.0mm`, `3.2 mm` NPTH drill, `4.0 mm` keepout). **No bezel**: PCB-mounted proud through the `3.2 mm` NPTH faceplate hole sized for the `Ø3.0 mm` LED body, restrained from behind by the LED's rear body flange (dry-fit panel before soldering leads).
- **Test Points (`B.Cu`, THT `RH-5001`, marked `DNP` in SMD CPL)**:
  - **`15×` Ronghe `RH-5001` miniature loop test points** (`LCSC C5199801` — optional DNP, not stocked at Tayda; unstuffed `1.0 mm` PTH holes or wire loops work as bench alternatives, `TestPoint:TestPoint_Keystone_5000-5004_Miniature`, `1.0 mm` PTH drill, `2.0 mm` pad, placed clear of `F.Cu` panel controls). *(Note: `TP3`, `TP8`, and `TP9` are designated as first optional cuts only if Stage 1 placement proves tight.)*
    - **Power & Trigger (`5×`)**: `TP_P12` (`+12V` post-filter), `TP_N12` (`-12V` post-filter), `TP_GND` (`GND` scope clip), `TP_TRIG` (`TRIG_RAW`, `U2A.1`), `TP_ACC` (`TRIG_ACC_PULSE`, `VT6.E`).
    - **Stock `TP1–TP9` (`9×`, preserving manual numbering)**: `TP1` (`PENV_CAP` `C3.1`), `TP2` (`VCO2_TRI` `U1C.8`), `TP3` (`VCO2_SQR` `U1B.7`), `TP4` (`VCO1_TRI` `U1D.14`), `TP5` (`SINE_OUT`), `TP6` (`HP_OUT` `C18.2`), `TP7` (`DECAY_ENV_BUF` — moved to **`U2B.7` buffered output** with zero loading on `C19`), `TP8` (`VCO1_SQR` `U1A.1`), `TP9` (`RM_OUT`).
    - **VCA Calibration (`1×`)**: `TP_VCA` (`VCA_OUT`, `U2D.14` pre-`R60`, for `R61` `0V` DC-offset nulling).

---

## Control Surface & I/O

### Panel Manifest (15 Elements)

| Ref | Panel Label | Hardware | Taper / Type | Normalling / Function |
| --- | --- | --- | --- | --- |
| `R1` | `TUNE 1` | 9 mm vertical pot | `A100k` | Carrier VCO1 base pitch |
| `R2` | `TUNE 2` | 9 mm vertical pot | `A100k` | Modulator VCO2 base pitch |
| `SW1` | `FM` (**UP: `ON`** / **DOWN: `OFF`**) | `10-48` SPDT toggle (`A-6087`, `rot = 180°`) | `ON-ON` | Connects (UP) or mutes (DOWN) VCO2 triangle linear FM into VCO1 |
| `R3` | `TUNE DEPTH` | 9 mm vertical pot | `B1M` | Pitch-sweep envelope depth into VCO1 |
| `R4` | `TUNE DECAY` | 9 mm vertical pot | `B250k` | Pitch-sweep envelope decay time |
| `SW2` | `SHAPE` (**UP: `SINE`** / **DOWN: `PULSE`**) | `10-48` SPDT toggle (`A-6087`, `rot = 180°`) | `ON-ON` | Selects sine-shaped VCO1 (UP: `SINE`) or high-passed ring-mod (DOWN: `PULSE`) |
| `R5` | `TUNE CV` | 9 mm vertical pot | `B100k` | Attenuator for `TUNE CV` input |
| `D_TRIG` | *(LED)* | `3 mm` diffused THT LED | Unipolar | Trigger / Accent visual indicator (`~29 ms` buffered current-sink stretch) |
| `R6` | `DECAY` | 9 mm vertical pot | `A500k` | Amplitude VCA decay envelope time |
| `SW3` | `TRIG` | `12×12×7.3 mm` tact (`A-4812`, `TS-1112F`) + red cap (`A-4819`) | Momentary NO | Manual trigger audition button |
| `XS3` | `TUNE CV` | `WQP-PJ398SM` jack | Input | Shared unipolar Tune CV floor (`0..+12V`); `TN` normalled to `GND` |
| `XS4` | `DECAY CV` | `WQP-PJ398SM` jack | Input | Decay CV clamp (`0V` = short, `+CV` = long); `TN` normalled to `GND` |
| `XS1` | `TRIG` | `WQP-PJ398SM` jack | Input | Trigger input; `TN` normalled to `GND` |
| `XS2` | `ACC` | `WQP-PJ398SM` jack | Input | Accent gate (`0V` = soft, `+5V..+12V` = loud); `TN` normalled to **`+12V` via `100k`** |
| `XS5` | `OUT` | `WQP-PJ398SM` jack | Output | Audio output (`1k` series impedance, `~8–12 Vpp`, `0V` DC); `TN` `NC` |

### 16 HP Panel Layout (`80.90 mm` × `128.50 mm`, Option B)

Centered `78.90 × 108.00 mm` PCB (`1.00 mm` left/right and `10.25 mm` top/bottom margin) with no front-panel explainer box:

- **Row 1 (VCO Hero Pitch, `panel_y = 32.50 mm`, `37.90 mm` pitch)**: `TUNE 1` (`R1`, `X = 21.50 mm`) | `TUNE 2` (`R2`, `X = 59.40 mm`)
- **Row 2 (Modulation & Decay, `panel_y = 63.00 mm`, `18.50 mm` pitch)**: `TUNE DEPTH` (`R3`, `12.70 mm`) | `TUNE DECAY` (`R4`, `31.20 mm`) | `TUNE CV` (`R5`, `49.70 mm`) | `DECAY` (`R6`, `68.20 mm`)
- **Row 3 (Left Audition + Right Mode Toggles)**: `D_TRIG` `3 mm` LED (`15.50, 76.80 mm`) above `TRIG` button (`SW3`, `15.50, 87.20 mm`) on the left; `FM` toggle (`SW1`, `43.00, 86.00 mm`) and `SHAPE` toggle (`SW2`, `65.00, 86.00 mm`) on the right
- **Row 4 (Unified I/O Bay, `panel_y = 109.25 mm`, `15.00 mm` pitch)**: `TRIG` (`XS1`, `10.45 mm`) | `ACC` (`XS2`, `25.45 mm`) | `TUNE CV` (`XS3`, `40.45 mm`) | `DECAY CV` (`XS4`, `55.45 mm`) | `OUT` (`XS5`, `70.45 mm`)

### Panel Fabrication & Mandatory Markings

- Generated via `eurorack-panel --blank-front --spec-md kicad/panel_svg_spec.md` + custom 1:1 mm `panel_art/` Plain SVGs (`front_silkscreen.svg` → `F.SilkS`, `front_soldermask.svg` → `F.Mask`).
- Finish: **`1.6 mm` Matte Black FR4**, **White silkscreen**, **ENIG gold** finish, solid grounded `F.Cu`/`B.Cu` `GND` shield planes.
- **Mandatory markings on BOTH mainboard (`B.SilkS`) and front panel (`B.SilkS`)**:
  - `5.0 × 5.0 mm` solid white JLCPCB QR square (with copper/via/track keepout beneath).
  - `github.com/domesticmouse/konstruct-8-modules` (plus mirrored `FM DRUM`, rev, and `16 HP` on panel `B.SilkS`).

---

## Power & Rail Estimates

| Rail | Idle Draw | Peak Draw (`29 ms` Accented Trig + LED) | Worst-Case Budget |
| --- | --- | --- | --- |
| **`+12V`** | `~11 mA` | `~26 mA` | `38 mA` |
| **`-12V`** | `~10 mA` | `~14 mA` | `22 mA` |

*(Internal rails sit at `~±11.5V` after `SS14`/`B5819W` + `10Ω` series filtering.)*

---

## Verification Criteria

### Automated Checks (Required Before Sign-Off)

1. **SKiDL & Schematic**: `ERC()` returns `0` errors; `.kicad_sch` generated with `flatness=0.0, auto_stub=True` (`.stub = True` on `-12V`) passes `kicad-cli sch erc` with `0` errors and contains zero `PWR_FLAG` leaks in `.net` or BOM XML.
2. **Mainboard PCB & Silkscreen**: `kicad-cli pcb drc --severity-all --refill-zones` returns `0` errors and `0` unconnected items; `analyze_pcb.py` clean; `silk_annotator.py --inspect` reports `0` overlaps/tether drift; `-12V / RED STRIPE` callout, `5.0 × 5.0 mm` QR square, and GitHub URL verified on 3D mm-ruler renders.
3. **BOM / CPL & Gerbers**: `C4`, `C5`, `C19`, `J_PWR`, `R1–R6`, `XS1–XS5`, `SW1–SW3`, `D_TRIG`, and all `15×` `TP*` (`TP_P12`, `TP_N12`, `TP_GND`, `TP_TRIG`, `TP_ACC`, `TP1–TP9`, `TP_VCA`) are cleanly marked `DNP` / excluded from the SMD CPL; all NPNs (explicitly `VT12`) specify `B`-bin `BC848B` MPNs; `analyze_gerbers.py` clean.
4. **Front Panel**: Panel DRC returns `0` errors; front/back 3D renders confirm SVG artwork clearance around all cutouts, `M3` slots, and `B.SilkS` QR/URL/metadata; physical fit of Tayda `A-4812` + red round cap (`A-4819`) checked against the locked `12.0 mm` NPTH cutout (`Ø11.5 mm` upper OD / `Ø12.8 mm` captive retention flange) and `12.1 mm` PCB-to-panel stack height.
5. **Code Quality**: `ruff check` and `ruff format --check` pass on all project Python files.

### Bench Bring-Up Checks

1. Verify `~±11.5V` internal rails at `TP_P12` and `TP_N12` (referenced to `TP_GND`) and at `U1`/`U2` pins 4 and 11 with zero abnormal heating on `R34`/`R35`.
2. Probe `TP_TRIG` (`TRIG_RAW`) and `TP_ACC` (`TRIG_ACC_PULSE`): confirm `TP_TRIG` swings `~±11V` cleanly on both external `3.3V` triggers (`XS1`) and manual `SW3` presses (both unpatched and with a cable holding `0V` at `XS1`), confirm holding `SW3` does not block incoming triggers at `XS1`, and confirm `TP_ACC` steps cleanly between unaccented (`~2.2V` + `~1.0 mA` dim `D_TRIG` flash) and accented (`~10.5V` + `~10.4 mA` bright `D_TRIG` flash) across unpatched, `0V`, and `+5V` `ACC` states.
3. Probe `TP2` (`VCO2_TRI`), `TP3` (`VCO2_SQR`), `TP4` (`VCO1_TRI`), and `TP8` (`VCO1_SQR`): confirm symmetrical triangle waves, clean trigger-edge hard sync on both VCOs, `TUNE 1` / `TUNE 2` sweeps, and linear FM depth switching cleanly via `SW1` (`FM`).
4. Probe `TP1` (`PENV_CAP`) while sweeping `TUNE DEPTH` (`R3`), `TUNE DECAY` (`R4`), and `0..+10V` `TUNE CV` (`XS3` / `R5`): confirm smooth pitch-sweep decay and protected unipolar CV floor.
5. Probe `TP5` (`SINE_OUT`), `TP9` (`RM_OUT`), and `TP6` (`HP_OUT`) while toggling `SW2` (`SHAPE`): confirm dynamic harmonic saturation + click in `SINE` mode and `~7.57 kHz` high-passed metallic clang in `PULSE` mode.
6. Probe `TP7` (`DECAY_ENV_BUF`, `+DECAY_ENV_BUF` at `U2B.7`) and verify `DECAY` (`R6`) / `DECAY CV` (`XS4`): confirm `0V` resting baseline and smooth `DECAY_ENV` elongation under positive `DECAY CV`.
7. DC-couple an oscilloscope to `TP_VCA` (and `OUT` `XS5`), trigger repeatedly across both `SINE` and `PULSE` modes, and adjust `R61` (`100k` SMD trimmer) (CW shifts the envelope baseline positive; CCW shifts it negative) until the decaying envelope baseline sits cleanly centered at `0V` DC with zero positive or negative envelope thump.

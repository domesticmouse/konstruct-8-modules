# Hi-Hat — Design Spec

> **Status**: Locked  
> **Terminology**: Follows [`GLOSSARY.md`](../../GLOSSARY.md) (**Voice**, **Reference schematic**, **Standalone module**, **Combined unit**, **Design spec**) and [`docs/standards/shared-module-standards.md`](../standards/shared-module-standards.md).  
> **Wayfinder Ticket**: [Review improvements and lock design spec: Hi-Hat](https://github.com/domesticmouse/konstruct-8-rebuild/issues/7)

---

## Summary & HP Target

The Hi-Hat **Standalone module** is an all-analog 3U Eurorack metallic percussion synthesizer rebuilding Moritz Klein × Erica Synths `EDUHHAT2.sch` (`v2.1`). It preserves the **Reference schematic**'s signature synthesis core—a six-oscillator variable-`VDD` CMOS square-wave cluster (`DD1` TI `CD40106BM` tuned via `U1B` / `VT1`), passive six-channel summing (`R12–R17`, `R20`), multiple-feedback active bandpass filter (`U1A` / `R3` `TONE`), Roland 606/808 swing-type BJT VCA (`VT2` / `VD6` / `R36`), accented decay envelope with `DECAY CV` open-hat/choke clamp (`C22` / `R4` / `VT5` / `VT6`), and resonant 2nd-order Sallen-Key high-pass filter (`U1C`, `f_c ≈ 3.39 kHz`, `Gain = 2×`, `Q = 1.0`)—while permanently resolving the `R2` (`B10k`) erratum, protecting `CD40106BM`'s `>= 3.0V` minimum supply floor, upgrading oscillator/filter capacitors to C0G/film, consolidating op-amps to `1× TL074H`, and modernizing power, CV/accent clamping, manual auditioning, and panel ergonomics.

- **Target Width**: **8 HP (`40.30 mm` × `128.50 mm` 3U panel; centered `38.30 mm` × `108.00 mm` 2-layer sandwich PCB)**
- **Width Rationale**: Matches [`docs/standards/shared-module-standards.md`](../standards/shared-module-standards.md) (`8–10 HP`) using **Option A** geometry (`20.0 × 22.0 mm` pot grid retaining all `4×` stock Alpha `RD901F` pots with zero BOM change, center-aligned `D_TRIG` LED at `panel_x = 20.15 mm`, `12.7 mm` bottom `2 + 3` jack bay, and `J_PWR` in Row 3 Right), giving clean `B.Cu` routing and pour room for all `117` parts including `CD40106BM` + `6× 1206` C0G oscillator island, `1× TL074H`, `C16` WIMA box film, shrouded `J_PWR`, and `10×` `RH-5001` THT test points clear of `F.Cu` panel controls.

---

## Reference Schematic & Errata Resolution

- **Primary Sources**: [`schematics/hi-hat.md`](../../schematics/hi-hat.md), [`schematics/hi-hat.pdf`](../../schematics/hi-hat.pdf) (`EDUHHAT2.sch` v2.1, 2023-12-04), `manuals/HIHAT_MANUAL_1.pdf`, and [`docs/research/cross-voice-schematic-audit.md`](../research/cross-voice-schematic-audit.md).

| Item / Discrepancy | Source Observation | Locked Disposition |
| --- | --- | --- |
| **`R2` (`TUNE CV LVL`) silkscreen erratum (`B10k` vs. `B100k`)** | `EDUHHAT2.sch` carries a boxed note: `* R2 — Value change to B10k. Ignore Silkscreen that says B100k !!!`; manual BOM (p. 5) confirms `10k (B103) ×2` (`R2`, `R3`). | **Lock `R2 = B10k` permanently**: Minimizes loading nonlinearity against `R18` (`100k`) in the `U1B` differential amplifier; all silkscreen, BOM, and SKiDL metadata specify `B10k`. |
| **Manual prose vs. production schematic Bandpass Filter mismatch** | `HIHAT_MANUAL_1.pdf` pp. 14–16 describes `3.3nF` caps, `470Ω`, and a `1k` `TONE` pot, whereas production `EDUHHAT2.sch` uses `C9 = C11 = 330pF`, `R29 = 4.7k`, `R3 = B10k`, and `R26 = 820k`. | **Preserve production `EDUHHAT2.sch` values**: `C9 = C11 = 330pF` (`0805` C0G), `R29 = 4.7k`, `R3 = B10k`, `R26 = 820k`, `C7 = 100pF`, `R24 = 100k`. |
| **`DD1` (`CD40106BE`) variable-`VDD` floor below `3.0V`** | With our `~+11.5V` post-Schottky/`10Ω` internal rail, stock `R23 = 100k` / `R11 = 39k` puts `VDD_CTRL_min ≈ 3.23V` and `DD1_VDD_min ≈ 2.58V` (`−0.65V` `V_BE`), below TI `CD40106BM`'s `3.0V` guaranteed minimum. | **Lock TI `CD40106BM` (`SOIC-14`) & bump `R11` to `51k`**: Raises `VDD_CTRL_min ≈ 3.88V` and `DD1_VDD_min ≈ 3.23V` (`>= 3.0V` across rail tolerance and temperature) while preserving almost the entire high-pitch range. Prohibit `74HC14`; flag `HEF40106BT`. |
| **`XS3` (`DECAY CV`) normalling (`GND` vs. Snare `SNAPPY CV`)** | `EDUHHAT2.sch` ties `XS3.SW` to `GND`. Because `R4` (`DECAY`) + `R41` (`10k`) discharge `C22` *through* `VT5.E`, `0V` unpatched is required for the `DECAY` knob to sweep closed-to-open while `+5V` CV cuts off `VT5` for full `470k` open-hat sustain. | **Keep `XS3.TN` normalled to `GND`**: Preserves full unpatched `DECAY` knob control and gated open-hat/choke behavior; upgrade `VD7` to a dual-rail `BAT54S` clamp after `R39` (`1k`). |
| **Manual BOM capacitor dielectrics (p. 4, p. 53)** | Manual lists only `C16` (`1µF`) as `(foil)` and all other 21 non-electrolytic caps (including `C1–C6` `0.1µF`, `C9/C11` `330pF`, `C23/C24` `1nF`) as ceramic. | **Tiered C0G / Film / X7R upgrade**: `1206` `50V` C0G/NP0 for `C1–C6` (`0.1µF`), `0805` C0G/NP0 for `<= 10nF`, **THT `5.0 mm` WIMA MKS2 `1µF` box film** (`C16`, `B.Cu`), and `1206` `50V` X7R for DC-only `C22` (`470nF`). |
| **Manual Assembly Appendix refdes typos (p. 48)** | Prose mislabels `VD2`/`VD3` as `VD1`/`VD2`, `R27`/`R28` as `R5`/`R6`, and `C14`/`C15` as `C4`/`C5`. | **Documented**: `EDUHHAT2.sch` netlist and this **Design spec** are authoritative. |

---

## Circuit Improvements

All improvements stay strictly within the preservation envelope—the six-oscillator `CD40106` cluster (`R5–R10`, `C1–C6`, `R12–R17`, `R20`), active MFB bandpass filter (`U1A`/`C7`/`R24`/`C9`/`C11`/`R26`/`R3`/`R29`), swing-type BJT VCA (`VT2`/`VD6`/`C16`/`R33`/`R36`/`C21`), accented decay envelope (`C22`/`R4`/`R40`/`R41`/`VT5`/`VT6`/`R42`), and `Q = 1.0` Sallen-Key HPF (`U1C`/`C23`/`C24`/`R43–R46`) remain electrically faithful to `EDUHHAT2.sch`.

1. **Standardized `±12V` Power Entry (`J_PWR` / `XP1`)**:
   - Shrouded, keyed `2×5` (`2.54 mm`) `B.Cu` IDC header with mandatory `B.SilkS` **`-12V` / `RED STRIPE`** keepout strip (`0.8 mm` bar).
   - Series `SS14` / `B5819W` (`SOD-123`) Schottky reverse-polarity diodes (`VD2`, `VD3`), `10Ω` `1206` (`0.25 W`) series filter/sacrificial resistors (`R27`, `R28`), upgraded **`47µF / 35V`** THT radial aluminum electrolytic bulk caps (`C12`, `C13`, Tayda `A-6764`), `100nF` entry decoupling (`C14`, `C15`), local `100nF` decoupling at `U1` pins 4 and 11 (`C17`, `C18`; stock `C19`/`C20` retired with `DA2`), and `C8` (`100nF`) decoupling on variable `DD1_VDD` (`DD1.14`).
2. **Trigger Input (`XS4`) & Manual `TRIG` Push-Button (`SW1`)**:
   - External `TRIG` jack (`XS4`, normalled `GND`) retains the stock `100k` pull-down (`R25`), `10nF` (`C10`) / `39k` (`R30`) differentiator (`τ = 0.39 ms`), `1N4148W` negative clamp (`VD4`), and `~2.98V` comparator threshold (`R31 = 33k`, `R32 = 100k` into `U1D`).
   - Manual `TRIG` momentary button (`SW1`, Tayda `A-4812`) drives a **dedicated parallel differentiator and diode-OR** directly into `TRIG_DIFF` (`U1D.12`): `+12V` → `SW1` (NO) → `1k` current-limit (`R48`) → `100k` discharge pull-down (`R49` to `GND`) + `10nF` differentiator (`C10B`) → `1N4148W` negative recovery clamp (`VD9` to `GND`) → `1N4148W` OR diode (`VD10`, anode at `C10B`/`VD9`, cathode to `TRIG_DIFF`).
   - **Why dedicated OR at `TRIG_DIFF`**: Adds **zero** diode drop to the external `TRIG` jack (preserving `3.3V` trigger margin), fires even if an external cable sits at `0V`, and holding `SW1` never blocks incoming external triggers.
3. **`ACC` (`XS1`), `DECAY CV` (`XS3`) & `TUNE CV` (`XS2`) Input Hardening**:
   - **`ACC` (`XS1`)**: Normal `XS1.TN` to **`+12V` via `100k` (`R50`)** and upgrade `VD5` to a **`BAT54S` (`SOT-23`) dual-rail Schottky clamp** (`+12V` / `GND`) after `R34` (`1k`). Holds PNP shunt `VT3` (`BC858B`) cleanly off when unpatched (**unpatched = full/accented punch**); `0V` patched turns `VT3` on (soft/unaccented hit); `+5V..+12V` patched restores full accented punch.
   - **`DECAY CV` (`XS3`)**: Keep `XS3.TN` normalled to **`GND`** (required for unpatched `DECAY` knob control via `VT5`) and upgrade `VD7` to a **`BAT54S` (`SOT-23`) dual-rail Schottky clamp** (`+12V` / `GND`) after `R39` (`1k`).
   - **`TUNE CV` (`XS2`)**: Keep `XS2.TN` normalled to **`GND`** and add a **`BAT54S` (`SOT-23`) dual-rail Schottky clamp** (`VD_TCV`) at `TUNE_DIFF_NEG` (`U1B.6`, behind `R18 = 100k`). Protects `U1B` cleanly with **zero attenuation** on `R2` (`B10k`) and **zero clipping** on bipolar `±5V..±10V` LFOs (since `TUNE_DIFF_NEG` tracks `TUNE_DIFF_POS = 0..+5.75V` in linear operation).
4. **Variable-`VDD` Oscillator Hardening (`DD1`, `R11`)**:
   - Lock `DD1` to **TI `CD40106BM` (`SOIC-14`)** (same TI CMOS family as DIP `CD40106BE`; no DIP-14 fallback footprint needed; strictly prohibit `74HC14` and warn against `HEF40106BT`).
   - Raise **`R11` from `39k` to `51k`** (`R23 = 100k` unchanged), setting `VDD_CTRL_min ≈ 3.88V` and `DD1_VDD_min ≈ 3.23V` on a `~11.5V` rail (`>= 3.0V` guaranteed across supply and temperature tolerances).
   - Keep exact stock oscillator timing resistors `R5–R10` (`47k, 51k, 56k, 68k, 82k, 100k`) paired with `1206` `50V` C0G/NP0 `0.1µF` capacitors (`C1–C6`) for rock-solid thermal stability and zero microphonics.
5. **Op-Amp Consolidation (`1× TL074H`, `SOIC-14`)**:
   - Consolidate `DA1` + `DA2` (`2× TL072`) into a single **`TL074H` (`SOIC-14`)**—keeping Kick Drum, Snare Drum, and Hi-Hat on a single op-amp BOM line (`TL074` pin-compatible fallback):
     - `U1A` (`pins 1–3`): Active MFB bandpass filter (stock `DA1A`)
     - `U1B` (`pins 5–7`): `TUNE` / `TUNE CV` differential amplifier (stock `DA1B`; rail-to-rail output extends `DD1_VDD_max` to `~10.1V` vs. `~8.7V`, widening the low-pitch end well inside `CD40106BM`'s `18V` max)
     - `U1C` (`pins 8–10`): 2nd-order Sallen-Key output HPF (`C23=C24=1nF`, `R44=R46=47k`, `R43=R45=100k`, `f_c ≈ 3.39 kHz`, `Gain = 2×`, `Q = 1.0`, stock `DA2A`)
     - `U1D` (`pins 12–14`): Trigger comparator (stock `DA2B`; drives `100k` `R35` `~115 µA` with `C17`/`C18` local decoupling right on pins 4 & 11)
6. **Buffered Trigger / Accent Panel LED (`D_TRIG` via `VT7`)**:
   - Tap `ENV_CHG` (`VT4.E`, `~1.8V` unaccented / `~5.8V` accented) through `R_LED_CHG` (`100Ω`) and `VD11` (`1N4148W`) into a fast-charge / `~30 ms`-decay pulse stretcher (`C_LED = 330nF` X7R || `R_LED_DIS = 330k` to `GND`; `τ_chg ≈ 33 µs` captures short `0.2 ms` `5V` triggers cleanly without loading `C22`).
   - Drive `D_TRIG` (`3 mm` diffused THT LED) from `+12V` through `R_LED_C` (`330Ω`) into **`VT7` (`BC848B`) configured as an emitter-degenerated current sink** (`R_LED_E = 470Ω` to `GND`, input impedance `~120k`, effective decay `τ_dis ≈ 29 ms`).
   - **Why common-emitter current sink instead of a simple emitter follower**: Guarantees both unaccented (`V_C ≈ 1.25V` → `I_LED ≈ 1.4 mA` soft visible flash) and accented (`V_C ≈ 5.15V` → `I_LED ≈ 9.7 mA` bright flash) hits light `D_TRIG` cleanly regardless of LED `V_F`, with zero op-amp channels and zero load on `C22`.
7. **Output Stage (`XS5`)**:
   - Preserve `U1C` 2nd-order Sallen-Key HPF (`Q = 1.0`, `f_c ≈ 3.39 kHz`) and `R47 = 1k` series output protection (`XS5` `OUT`, `TN` `NC`). Native audio output is AC-coupled by the HPF, centered at `0V` DC, `~6–10 Vpp` depending on `ACC` and `TONE`.

---

## Component & SMD Strategy

- **Active Semiconductors (`B.Cu`, JLCPCB SMD PCBA)**:
  - **Op-Amp (`U1`)**: `1× TL074H` (`SOIC-14`, TI `TL074HCDR` / `TL074HIDR`; standard `TL074` pin-compatible fallback).
  - **Hex Schmitt Inverter (`DD1`)**: `1×` **TI `CD40106BM`** (`SOIC-14`, e.g., `CD40106BM` / `CD40106BM96`; explicitly prohibit `74HC14` and avoid unverified third-party hysteresis substitutes).
  - **NPN Transistors (`VT1`, `VT2`, `VT4`, `VT6`, `VT7`)**: `BC848B` (`SOT-23`, explicit `B` gain bin, e.g., `BC848B,215` / `BC848BLT1G`).
  - **PNP Transistors (`VT3`, `VT5`)**: `BC858B` (`SOT-23`, explicit `B` gain bin).
  - **Diodes**: `SS14` / `B5819W` (`SOD-123`) for `VD2`, `VD3`; `BAT54S` (`SOT-23`) for `VD5`, `VD7`, `VD_TCV`; `1N4148W` (`SOD-323`) for `VD1`, `VD4`, `VD6`, `VD8`–`VD11`.
- **Capacitors**:
  - **6× CMOS Oscillator Timing (`C1–C6`)**: **`1206` `50V` C0G/NP0 (`5%`)** `0.1µF` (`100nF`) SMD MLCCs (preserves exact stock `R5–R10` values while eliminating X7R drift and microphonics).
  - **Filter / VCA HF / Differentiator (`<= 10 nF`)**: **`0805` C0G/NP0 (`50V`, `5%`)** SMD MLCCs for `C7` (`100pF`), `C9` (`330pF`), `C11` (`330pF`), `C23` (`1nF`), `C24` (`1nF`), `C21` (`2.2nF`), `C10` (`10nF`), and `C10B` (`10nF`).
  - **VCA Audio Coupling (`C16`)**: **`1× 1µF` THT `5.0 mm` box film (`WIMA MKS2 1µF 63V 5%`, Tayda `A-933` / alt `A-3290`)** mounted on `B.Cu` (matches the manual's sole foil capacitor; marked `DNP` in JLCPCB CPL).
  - **Decay Envelope Timing (`C22`)**: **`1206` `50V` X7R** `470nF` SMD MLCC (DC-only `0–5.2V` envelope path with negligible bias loss on `50V` `1206` dielectric).
  - **Power Reservoirs (`C12`, `C13`)**: `47µF / 35V` THT radial aluminum electrolytic (`B.Cu`, Tayda `A-6764`, `5 × 11 mm`, `2.0 mm` pitch).
  - **Decoupling & LED Stretcher**: `0603` `100nF 50V X7R` (`C8`, `C14`, `C15`, `C17`, `C18`) and `0805` `330nF 25V/50V X7R` (`C_LED`).
- **Resistors**:
  - **General**: `0603` `1%` thick-film SMD (JLCPCB Basic preferred; includes `R11 = 51k`, `R5–R10`, `R12–R26`, `R29–R50`, `R_LED_*`).
  - **Power Series (`R27`, `R28`)**: `1206` `10Ω` `0.25 W` SMD.
- **Panel Hardware (`F.Cu`, THT — all marked `DNP` in JLCPCB CPL)**:
  - **Jacks (`XS1`–`XS5`)**: `5×` QingPu `WQP-WQP518MA` (`WQP-PJ398SM`, Tayda `A-7896` + nut `A-7899`/`A-7900`) vertical 3.5 mm mono switched (`6.2 mm` PTH GND drill, `9.5 mm` keepout).
  - **Potentiometers (`R1`–`R4`)**: `4×` `pot_9mm` (Alpha `RD901F-40-15R1-*`, M7×0.75 metal bushing, `10.0 mm` body height, `15 mm` round shaft, `Eurorack_Custom:Potentiometer_Alpha_RD901F-40-00D_Single_Vertical_CircularHoles_MP` with `MP` grounded to `GND`, `7.2 mm` PTH GND drill, `11.0 mm` keepout) preserving **all 4 stock tapers** via Tayda SKUs: `B100k` (`A-1848`), `B10k ×2` (`A-1847` non-detented, with `R2` permanently locked to `B10k`), and `B250k` (`A-1843`).
  - **Manual `TRIG` Push-Button (`SW1`)**: `1×` Tayda `A-4812` (`TS-1112F`, `12×12×7.3 mm` THT tactile switch, `3.8 × 3.8 mm` square stem, `Button_Switch_THT:SW_PUSH-12mm`) + snap-on Round Tactile Cap (Tayda `A-4819` red; series datasheet `A-4814.pdf`: `Ø11.5 mm` upper button OD, `Ø12.8 mm` bottom retention flange OD, `7.6 mm` cap height). Tighten front-panel cutout to **`12.0 mm` NPTH** for `0.25 mm` radial clearance around the `Ø11.5 mm` button while keeping the `Ø12.8 mm` flange captive behind the panel, and physically test-fit assembled height (`~11.9–12.5 mm`) against the `10.5 mm + 1.6 mm = 12.1 mm` PCB-to-panel stack before freezing panel Gerbers.
  - **Indicator LED (`D_TRIG`)**: `1×` `3 mm` diffused THT LED (Tayda `A-261`, `LED_THT:LED_D3.0mm`, `3.2 mm` NPTH drill, `4.0 mm` keepout). **No bezel**: PCB-mounted proud through the `3.2 mm` NPTH faceplate hole sized for the `Ø3.0 mm` LED body, restrained from behind by the LED's rear body flange (dry-fit panel before soldering leads).
- **Test Points (`B.Cu`, THT `RH-5001`, marked `DNP` in SMD CPL)**:
  - `10×` Ronghe **`RH-5001`** miniature loop test points (`LCSC C5199801` — optional DNP, not stocked at Tayda; unstuffed `1.0 mm` PTH holes or wire loops work as bench alternatives, `TestPoint:TestPoint_Keystone_5000-5004_Miniature`, `1.0 mm` PTH drill, `2.0 mm` pad, placed clear of `F.Cu` panel controls):
    - `TP_P12` (`+12V` post-filter rail)
    - `TP_N12` (`-12V` post-filter rail)
    - `TP_GND` (`GND` scope ground clip)
    - `TP1` (`TRIG_COMP_OUT` — `U1D` comparator output)
    - `TP2` (`BP_OUT` — `U1A` active MFB bandpass filter output)
    - `TP3` (`VCA_OUT` — `VD6.A` / `C23.1` VCA output entering Sallen-Key HPF)
    - `TP4` (`TRIG_PULSE` / `ENV_CHG` — `VT4.E` accent-scaled trigger follower; verifies `ACC` switching `~1.8V` vs. `~5.8V`)
    - `TP5` (`DD1_VDD` — `VT1.E` variable `CD40106BM` supply rail; verifies `TUNE`, `TUNE CV`, and `>= 3.2V` minimum floor)
    - `TP6` (`ENV_BUF_OUT` — `VT6.E` buffered decay envelope; verifies `DECAY` knob & `DECAY CV` open-hat switching without loading `C22`)
    - `TP7` (`HP_OUT` — `U1C` Sallen-Key HPF output pre-`R47`; verifies `~3.39 kHz` resonant sizzle and `0V` DC offset)

---

## Control Surface & I/O

### Panel Manifest (11 Elements)

| Ref | Panel Label | Hardware | Taper / Type | Normalling / Function |
| --- | --- | --- | --- | --- |
| `R1` | `TUNE` | 9 mm vertical pot | `B100k` | Global metallic oscillator cluster pitch via `DD1_VDD` (`CW` = lower `VDD` = higher pitch) |
| `R4` | `DECAY` | 9 mm vertical pot | `B250k` | Decay envelope time (`CCW` tight closed hat, `CW` medium-open hat) |
| `R3` | `TONE` | 9 mm vertical pot | `B10k` | Active MFB bandpass filter center frequency (`CW` = brighter metallic overtones) |
| `R2` | `TUNE CV` | 9 mm vertical pot | `B10k` | Attenuator for `TUNE CV` input *(erratum fixed from `B100k`)* |
| `SW1` | `TRIG` | `12×12×7.3 mm` tact (`A-4812`, `TS-1112F`) + red cap (`A-4819`) | Momentary NO | Manual trigger audition button |
| `D_TRIG` | *(LED)* | `3 mm` diffused THT LED | Unipolar | Trigger / Accent visual indicator (`~29 ms` buffered current-sink stretch) |
| `XS2` | `TUNE CV` | `WQP-PJ398SM` jack | Input | Bipolar metallic pitch CV input (`+CV` raises pitch); `TN` normalled to `GND` |
| `XS3` | `DECAY CV` | `WQP-PJ398SM` jack | Input | Open-hat / choke CV (`0V` = closed/knob control, `+5V` = full `470k` open hat); `TN` normalled to `GND` |
| `XS4` | `TRIG` | `WQP-PJ398SM` jack | Input | Trigger input; `TN` normalled to `GND` |
| `XS1` | `ACC` | `WQP-PJ398SM` jack | Input | Accent gate (`0V` = soft, `+5V..+12V` = loud); `TN` normalled to **`+12V` via `100k`** |
| `XS5` | `OUT` | `WQP-PJ398SM` jack | Output | Audio output (`1k` series impedance, `~6–10 Vpp`, `0V` DC); `TN` `NC` |

### 8 HP Panel Layout (`40.30 mm` × `128.50 mm`)

Centered `38.30 × 108.00 mm` PCB (`10.25 mm` top/bottom rail overhang, `1.00 mm` side clearance) in 5-row geometry (`20.0 × 22.0 mm` pot grid, `12.7 mm` bottom jack pitch, `J_PWR` in Row 3 Right):

- **Row 1 (Pitch & Decay)**: `TUNE` (`R1`, left) | `DECAY` (`R4`, right)
- **Row 2 (Filter & CV Atten)**: `TONE` (`R3`, left) | `TUNE CV` pot (`R2`, right)
- **Row 3 (Audition & Status)**: `TRIG` button (`SW1`, left) | `D_TRIG` `3 mm` LED (center, `panel_x = 20.15 mm`)
- **Row 4 (CV Jacks)**: `TUNE CV` (`XS2`, left) | `DECAY CV` (`XS3`, right)
- **Row 5 (Core I/O Jacks, `12.7 mm` pitch)**: `TRIG` (`XS4`) | `ACC` (`XS1`) | `OUT` (`XS5`)

### Panel Fabrication & Mandatory Markings

- Generated via `eurorack-panel --blank-front --spec-md kicad/panel_svg_spec.md` + custom 1:1 mm `panel_art/` Plain SVGs (`front_silkscreen.svg` → `F.SilkS`, `front_soldermask.svg` → `F.Mask`).
- Finish: **`1.6 mm` Matte Black FR4**, **White silkscreen**, **ENIG gold** finish, solid grounded `F.Cu`/`B.Cu` `GND` shield planes.
- **Mandatory markings on BOTH mainboard (`B.SilkS`) and front panel (`B.SilkS`)**:
  - `5.0 × 5.0 mm` solid white JLCPCB QR square (with copper/via/track keepout beneath).
  - `github.com/domesticmouse/konstruct-8-rebuild` (plus mirrored `HI-HAT`, rev, and `8 HP` on panel `B.SilkS`).

---

## Power & Rail Estimates

| Rail | Idle Draw | Peak Draw (`~30 ms` Accented Trig + LED) | Worst-Case Budget |
| --- | --- | --- | --- |
| **`+12V`** | `~8 mA` | `~19 mA` | `28 mA` |
| **`-12V`** | `~5 mA` | `~8 mA` | `14 mA` |

*(Internal rails sit at `~±11.5V` after `SS14`/`B5819W` + `10Ω` series filtering; `DD1` `CD40106BM` draws `~2–4 mA` from `+12V` via `VT1`.)*

---

## Verification Criteria

### Automated Checks (Required Before Sign-Off)

1. **SKiDL & Schematic**: `ERC()` returns `0` errors; `.kicad_sch` generated with `flatness=0.0, auto_stub=True` (`.stub = True` on `-12V`) passes `kicad-cli sch erc` with `0` errors and contains zero `PWR_FLAG` leaks in `.net` or BOM XML.
2. **Mainboard PCB & Silkscreen**: `kicad-cli pcb drc --severity-all --refill-zones` returns `0` errors and `0` unconnected items; `analyze_pcb.py` clean; `silk_annotator.py --inspect` reports `0` overlaps/tether drift; `-12V / RED STRIPE` callout, `5.0 × 5.0 mm` QR square, and GitHub URL verified on 3D mm-ruler renders.
3. **BOM / CPL & Gerbers**: `C16`, `J_PWR`, `R1–R4`, `XS1–XS5`, `SW1`, `D_TRIG`, and `TP1–TP7`, `TP_P12`, `TP_N12`, `TP_GND` are cleanly marked `DNP` / excluded from the SMD CPL; `DD1` MPN is verified as TI `CD40106BM` (never `74HC14`); `analyze_gerbers.py` clean.
4. **Front Panel**: Panel DRC returns `0` errors; front/back 3D renders confirm SVG artwork clearance around all cutouts, `M3` slots, and `B.SilkS` QR/URL/metadata; physical fit of Tayda `A-4812` + red round cap (`A-4819`) checked against the locked `12.0 mm` NPTH cutout (`Ø11.5 mm` upper OD / `Ø12.8 mm` captive retention flange) and `12.1 mm` PCB-to-panel stack height.
5. **Code Quality**: `ruff check` and `ruff format --check` pass on all project Python files.

### Bench Bring-Up Checks

1. Verify `~±11.5V` internal rails at `TP_P12` and `TP_N12` (referenced to `TP_GND`) and at `U1` pins 4 and 11 with zero abnormal heating on `R27`/`R28`.
2. Probe `TP5` (`DD1_VDD`): sweep `TUNE` (`R1`) and apply `±5V` `TUNE CV` (`XS2`) with `TUNE CV` (`R2`) at full CW; confirm `DD1_VDD` stays strictly `>= 3.0V` (`~3.2V` min) at full CW `TUNE` + `+5V` CV, reaches `~10V` max at full CCW `TUNE`, and all six `CD40106BM` oscillators run continuously with zero stalls across the full range.
3. Probe `TP1` (`TRIG_COMP_OUT`) and `TP4` (`TRIG_PULSE`): confirm `TP1` swings `~±11V` cleanly on both external `3.3V` triggers (`XS4`) and manual `SW1` presses (both unpatched and with a cable holding `0V` at `XS4`), confirm holding `SW1` does not block incoming triggers at `XS4`, and confirm `TP4` steps cleanly between unaccented (`~1.8V`) and accented (`~5.8V`) levels.
4. Verify `ACC` (`XS1`) and `D_TRIG`: unpatched produces full punch + bright `D_TRIG` flash (`~9.7 mA`); `0V` patched produces soft hit + dimmer visible flash (`~1.4 mA`); `+5V` patched restores full accented punch + bright flash.
5. Probe `TP6` (`ENV_BUF_OUT`) and verify `DECAY` (`R4`) / `DECAY CV` (`XS3`): unpatched sweeps smoothly from tight closed hat (`CCW`) to medium-open (`CW`); patching `+5V` into `DECAY CV` extends sustain to full `470k` open hat, and returning `DECAY CV` to `0V` chokes immediately.
6. Probe `TP2` (`BP_OUT`), `TP3` (`VCA_OUT`), and `TP7` (`HP_OUT`) while sweeping `TONE` (`R3`), `TUNE` (`R1`), `DECAY` (`R4`), and `ACC`: verify crisp `~3.39 kHz` resonant sizzle with zero DC offset (`0V` resting at `TP7` and `OUT` `XS5`), clean VCA shutoff with no bleed between hits, and `~6–10 Vpp` output swing.

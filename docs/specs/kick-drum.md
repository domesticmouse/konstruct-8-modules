# Kick Drum — Design Spec

> **Status**: Locked  
> **Terminology**: Follows [`GLOSSARY.md`](../../GLOSSARY.md) (**Voice**, **Reference schematic**, **Standalone module**, **Combined unit**, **Design spec**) and [`docs/standards/shared-module-standards.md`](../standards/shared-module-standards.md).  
> **Wayfinder Ticket**: [Review improvements and lock design spec: Kick Drum](https://github.com/domesticmouse/konstruct-8-modules/issues/5)

---

## Summary & HP Target

The Kick Drum **Standalone module** is an all-analog 3U Eurorack bass drum synthesizer rebuilding Moritz Klein × Erica Synths `EDUKICK2.sch` (`v2.0`). It preserves the **Reference schematic**'s signature synthesis core—a bridged-T bandpass resonator (`U1A`), external inverting decay feedback loop (`U1B`), transient pitch-sweep envelope (`VT2`–`VT5`) with beater-click differentiator (`C9`/`VD6`/`R23`), passive RC tone low-pass filter (`R6`/`C12`), and diode soft-clipping overdrive (`U1C`)—while modernizing power protection, CV/accent clamping, op-amp consolidation (`1× TL074H`), and panel usability.

- **Target Width**: **10 HP (`50.50 mm` × `128.50 mm` 3U panel; centered `48.5 mm` × `108.0 mm` 2-layer sandwich PCB)**
- **Width Rationale**: Matches the original EDU kit width (`10 HP`) and Snare Drum / Hi-Hat's `48.5 × 108.0 mm` PCB footprint (`10–12 HP` range in [`docs/standards/shared-module-standards.md`](../standards/shared-module-standards.md)) using **10 HP Option A**: `25.0 mm` pot column pitch and `22.0 / 22.0 / 21.0 mm` vertical row pitch (`22.0 mm` Rows 1→2 and 2→3, `21.0 mm` Row 3→4) give comfortable full-size `13–15 mm` knobs on all 7 potentiometers, the `SWEEP` range toggle (`SW1`) staggers cleanly at the center (`16.65 mm` diagonal clearance), Row 4 pairs the manual `TRIG` push-button (`SW2`), buffered Trigger/Accent LED (`D_TRIG`), and `PITCH CV` pot (`R3`), and Row 5 packs all 4 jacks cleanly at the `12.70 mm` standard minimum pitch.

---

## Reference Schematic & Errata Resolution

- **Primary Sources**: [`schematics/kick-drum.md`](../../schematics/kick-drum.md), `schematics/kick-drum.pdf` (`EDUKICK2.sch` v2.0, 2023-06-09), `manuals/KICKDRUM_MANUAL_5wVQsEK.pdf`, and [`docs/research/cross-voice-schematic-audit.md`](../research/cross-voice-schematic-audit.md).

| Item / Discrepancy | Source Observation | Locked Disposition |
| --- | --- | --- |
| **`C8` dual-value annotation (`220nF/470nF`)** | `EDUKICK2.sch` labels `C8` as `220nF/470nF`; manual BOM (p. 3) and Ch. 6 (p. 21) specify `220nF (foil)`, with `470nF` noted as an optional longer-sweep alt. | **Resolved via front-panel `SW1` (`SWEEP`, `SHORT` / `LONG`)**: `C8A` (`220nF` film) is permanently in circuit; `SW1` switches `C8B` (`220nF` film) in parallel to `GND`, selecting `220nF` (`2.2–24 ms` stock RC range) or `440nF` (`4.4–48 ms` long tom/laser sweep) with zero open-circuit switching glitch. |
| **Manual BOM omission of `C9` (`5.6nF`)** | Manual BOM (p. 3) lists 14 capacitors and omits `C9`, whereas `EDUKICK2.sch` includes `C9` (`5.6nF` beater-click differentiator) and manual p. 25 explicitly references it. | **Retain `C9` (`5.6nF`)**: Populated as `0805` C0G/NP0 (`50V`, `5%`) per `EDUKICK2.sch`. |
| **Prototyping header & unused `TP*` designators** | `EDUKICK2.sch` skips `TP4`, `TP9`, `TP10` and includes 36 breadboard/rail proto pads (`TP5–TP8`, `TP11–TP42`). | **Strip breadboard grid; standardize `9×` `B.Cu` THT `RH-5001` loops**: Keep `TP1` (`TRIG_COMP_OUT`), `TP2` (`RES_OUT`), `TP3` (`DECAY_FB_OUT`), plus `TP4` (`PITCH_ENV`, buffered at `VT4.E`), `TP5` (`TRIG_PULSE`), `TP6` (`DIST_OUT`), `TP_P12` (`+12V`), `TP_N12` (`-12V`), and `TP_GND` (`GND`). |
| **Manual assembly appendix refdes typos (p. 49)** | Manual prose mislabels `10Ω` (`R14/R15`), `47µF` (`C1/C2`), `0.1µF` (`C3/C4`), and `VD1`. | **Documented**: `EDUKICK2.sch` netlist and this **Design spec** are authoritative. |
| **Rotated `GND` symbols on PDF** | `XS1`/`XS3` show 90°-rotated `GND` symbols on KiCad PDF export. | **Clarified**: Electrically tied to `GND`; SKiDL schematic uses standard upright `GND` symbols. |
| **`R6` (`TONE`) rotation direction** | `EDUKICK2.sch` wires `R6` `1` (`CCW`) → `RES_OUT` and `2+3` (`W+CW`) → `TONE_OUT` (`C12`), making full CW `50kΩ` (`~212 Hz`, darkest). | **Aligned to synth standard (`CCW` dark → `CW` bright)**: Wired `1+2` (`CCW+W`) → `RES_OUT` and `3` (`CW`) → `TONE_OUT` (`C12`) so full CCW is `~212 Hz` dark and full CW is unfiltered bright, matching the Control Surface table. |

---

## Circuit Improvements

All improvements stay strictly inside the preservation envelope—the bridged-T tank (`C10`/`C11`/`R25`/`R2`/`R27`), decay feedback loop (`U1B`/`R1`/`R28`–`R30`), pitch envelope & click (`VT3`–`VT5`/`C9`/`VD6`/`R23`), tone LPF (`R6`/`C12`), and soft-clip overdrive (`U1C`/`VD7`/`VD8`/`C13`) remain electrically faithful to `EDUKICK2.sch`.

1. **Standardized `±12V` Power Entry (`J_PWR` / `XP1`)**:
   - Shrouded, keyed `2×5` (`2.54 mm`) `B.Cu` IDC header with mandatory `B.SilkS` **`-12V` / `RED STRIPE`** keepout strip (`0.8 mm` bar).
   - Series `SS14` / `B5819W` (`SOD-123`) Schottky reverse-polarity diodes (`VD1`, `VD2`), `10Ω` `1206` (`0.25 W`) series filter/sacrificial resistors (`R14`, `R15`), upgraded **`47µF / 35V`** THT radial aluminum electrolytic bulk caps (`C1`, `C2`, Tayda `A-6764`), `100nF` entry decoupling (`C3`, `C4`), and `100nF` local decoupling at `U1` pins 4 and 11 (`C6`, `C7`).
2. **Trigger Input (`XS1`) & Manual `TRIG` Push-Button (`SW2`)**:
   - External `TRIG` jack (`XS1`, normalled `GND`) retains the stock `100k` pull-down (`R8`), `10nF` (`C5`) / `39k` (`R10`) differentiator (`τ = 0.39 ms`), `1N4148W` negative clamp (`VD9`), and `~2.98V` comparator threshold (`R9 = 33k`, `R11 = 100k`).
   - Manual `TRIG` momentary button (`SW2`, Tayda `A-4812`) drives a **dedicated parallel differentiator and diode-OR** directly into `TRIG_DIFF` (`U1D.12`): `+12V` → `SW2` (NO) → `1k` current-limit (`R32`) → `100k` discharge pull-down (`R33` to `GND`) + `10nF` differentiator (`C5B`) → `1N4148W` negative recovery clamp (`VD10` to `GND`) → `1N4148W` OR diode (`VD11`, anode at `C5B`/`VD10`, cathode to `TRIG_DIFF`).
   - **Why dedicated OR at `TRIG_DIFF`**: Adds **zero** diode drop to the external `TRIG` jack (so `3.3V` triggers still clear the `2.98V` threshold cleanly), fires even if an external cable is patched and sitting at `0V`, and holding `SW2` down never blocks incoming external triggers.
   - **Trigger / Accent `VEBO` Protection (`VD13`, `VD14`)**: `1N4148WS` (`SOD-323`) clamp `VD13` (`A → GND`, `K → TRIG_LEVEL`) holds idle `TRIG_LEVEL >= -0.7 V` so `VT2` (`BC848B`, `VEBO = 6 V`) never sees reverse breakdown when `U1D` rails to `-11.5 V`; series `1N4148WS` `VD14` (`A → ACC_EMIT_R` / `R16`, `K → VT1.E`) blocks the `+11.5 V` unpatched `R34` pull-up from reverse-biasing `VT1` (`BC858B`, `VEBO = -5 V`).
3. **Accent (`XS2`) & Pitch CV (`XS3`) Input Hardening**:
   - **`ACC` (`XS2`) normalling**: Normal `XS2.TN` to **`+12V` via `100k` (`R34`)** (never `GND`). Because PNP shunt `VT1` (`BC858B`) cuts off when its base is high, unpatched `ACC` holds `VT1` cleanly off (**unpatched = full/accented punch**) without floating noise pickup; patching `0V` turns `VT1` on (soft/unaccented hit), and patching `+5V`–`+12V` cuts `VT1` off again (accented hit).
   - **Dual-rail `BAT54S` clamps & `VT3` `VEBO` protection (`VD15`)**: Replace single negative `1N4148` clamps on `ACC` (`VD3`) and `PITCH CV` (`VD5`) with **`BAT54S` (`SOT-23`) dual-rail Schottky clamps** (`+12V` / `GND`) after `1k` series resistors (`R12`, `R20`). `PITCH CV` (`XS3.TN`) remains normalled to `GND`. Add series Schottky **`VD15`** (`B5819W`, `SOD-123`, `A → TUNE_DECAY_BOT` / `R5`, `K → VT3.E`) to block up to `40 V` reverse `V_BE` on `VT3` (`BC858B`, `VEBO = -5 V`) when positive `PITCH CV` is patched at idle, while its low `~0.18 V` end-of-decay drop keeps `VT4.E <= 0.2 V` so `VT5` stays cut off at rest.
4. **Buffered Trigger / Accent Panel LED (`D_TRIG`)**:
   - Tap `TRIG_PULSE` (`VT2.E`) through a pre-buffered 2-BJT high-side peak detector: `R35` (`4.7k`) → `VT7` (`BC848B` degenerated-CE pre-buffer, `R39 = 47Ω`, `R40 = 470Ω` to `+12V`) → `VD12` (`1N4148WS`) → high-side stretcher (`C14 = 100nF` Basic `0805` X7R `||` `R36 = 1M` to `+12V`) → `VT6` (`BC858B` PNP current source, `R37 = 1k` to `+12V`, `R38 = 220Ω` to `D_TRIG` → `GND`). Keeps `C8` peak attenuation `< 2.2%` across `+3.3 V`/`+5 V`/`+10 V` triggers (`0 mA` idle, zero reverse-`V_EBO` stress) while flashing cleanly unaccented (`~1.2–2.9 mA` at `+3.3 V`) and noticeably brighter accented (`~7.6 mA`, `~30–50 ms` visible decay), including under classic `TL074` fallback.
5. **`SWEEP` Pitch-Envelope Range Switch (`SW1`)**:
   - `SW1` (`10-48` SPDT `ON-ON` toggle, `Dailywell 2MS1` / Tayda `A-6087`) connects `C8B` (`220nF` film) in parallel with permanent `C8A` (`220nF` film) to `GND` (`SHORT = 220nF`, `LONG = 440nF`).
6. **Op-Amp Consolidation (`1× TL074H`, `SOIC-14`)**:
   - Consolidate `DA1` + `DA2` (`2× TL072`) into a single **`TL074H` (`SOIC-14`)**:
     - `U1A` (`pins 1–3`): Bridged-T resonator (stock `DA1A`)
     - `U1B` (`pins 5–7`): Decay feedback inverter (stock `DA1B`)
     - `U1C` (`pins 8–10`): Soft-clipping overdrive (stock `DA2A`)
     - `U1D` (`pins 12–14`): Trigger comparator (stock `DA2B`)
   - Because comparator `U1D` drives a `100k` load (`~120 µA`) with `100nF` decoupling (`C6`/`C7`) directly at `U1` supply pins 4 and 11, switching transients do not meaningfully bleed into `U1A`. `TL074H` improves offset, quiescent draw, phase-reversal immunity, and retains pin-compatible `TL074` fallback.
7. **Output Stage (`XS4`)**:
   - Preserve `U1C` soft-clip (`R31 = 33k`, `R7 = A100k`, anti-parallel `VD7`/`VD8` `1N4148W`, `C13 = 3.3nF`) and `R26 = 1k` output series protection (`XS4` `OUT`, normalled `NC`). Native audio output is `~8–12 Vpp` depending on `DISTORTION` and `DECAY`, centered at `0V` DC.

---

## Component & SMD Strategy

- **Active Semiconductors (`B.Cu`, JLCPCB SMD PCBA)**:
  - **Op-Amp (`U1`)**: `1× TL074H` (`SOIC-14`, TI `TL074HCDR` / `TL074HIDR`; standard `TL074` pin-compatible fallback).
  - **NPN Transistors (`VT2`, `VT4`, `VT5`, `VT7`)**: `BC848B` (`SOT-23`, explicit `B` gain bin, e.g., `BC848B,215` / `BC848BLT1G`).
  - **PNP Transistors (`VT1`, `VT3`, `VT6`)**: `BC858B` (`SOT-23`, explicit `B` gain bin).
  - **Diodes**: `SS14` / `B5819W` (`SOD-123`) for `VD1`, `VD2`, `VD15`; `BAT54S` (`SOT-23`) for `VD3`, `VD5`; `1N4148WS` (`SOD-323`) for `VD4`, `VD6`–`VD14`.
- **Capacitors**:
  - **Audio / Tank / Filter / Differentiator (`<= 15 nF`)**: **`0805` C0G/NP0 (`50V`, `5%`)** SMD MLCCs for `C5` (`10nF`), `C5B` (`10nF`), `C9` (`5.6nF`), `C10` (`15nF`), `C11` (`15nF`), `C12` (`15nF`), and `C13` (`3.3nF`) — eliminates DC-bias collapse and piezoelectric microphonics.
  - **Pitch-Envelope Timing (`C8A`, `C8B`)**: **`2× 220nF` THT `5.0 mm` box film (`WIMA MKS2 220nF 63V 5%`, MPN `MKS2-.22/63/5T` / `MKS2C032201B00`, Tayda `A-934`, `7.2 × 3.0 × 7.5 mm`)** mounted on `B.Cu` (fits `7.2 × 4.5 mm` footprint and clears `~9 mm` shrouded `J_PWR` Tayda `A-2939` / ULO `BHD10PHZT` / LCSC `C53207560`; prevents X7R DC-bias drift on the pitch-sweep curve; marked `DNP` in JLCPCB CPL).
  - **Power Reservoirs (`C1`, `C2`)**: `47µF / 35V` THT radial aluminum electrolytic (`B.Cu`, Tayda `A-6764`, `5 × 11 mm`, `2.0 mm` pitch).
  - **Decoupling & Pulse Stretch**: Unified **`0603` `100nF 50V X7R`** (`C3`, `C4`, `C6`, `C7`, LCSC `C14663` Basic) and **`0805` `100nF 50V X7R`** (`C14`, LCSC `C49678` Basic) for the high-side LED pulse stretcher.
- **Resistors**:
  - **General**: `0603` `1%` thick-film SMD (JLCPCB Basic preferred).
  - **Power Series (`R14`, `R15`)**: `1206` `10Ω` `0.25 W` SMD.
- **Panel Hardware (`F.Cu`, THT — all marked `DNP` in JLCPCB CPL)**:
  - **Jacks (`XS1`–`XS4`)**: `4×` QingPu `WQP-WQP518MA` (`WQP-PJ398SM`, Tayda `A-7896`, **sold without nut** — pair with `4×` Tayda `A-7899` `W-QP-NUT-H` hex or `A-7900` `W-QP-NUT-K` knurled) vertical 3.5 mm mono switched (`6.2 mm` PTH GND drill, `9.5 mm` keepout).
  - **Potentiometers (`R1`–`R7`)**: `7×` `pot_9mm` (Alpha `RD901F-40-15R1-*`, M7×0.75 metal bushing with **nut & washer included**, `10.0 mm` body height, `15 mm` length **`6.35 mm` (1/4") smooth round metal shaft** requiring `7×` `6.35 mm` set-screw knobs at `13–15 mm` skirt OD, `Eurorack_Custom:Potentiometer_Alpha_RD901F-40-00D_Single_Vertical_CircularHoles_MP` with `MP` grounded to `GND`, `7.2 mm` PTH GND drill vs `7.5 mm` listed by Tayda, `11.0 mm` keepout) preserving **all 7 original tapers** via Tayda SKUs: `B1M` (`A-1882`), `B250k` (`A-1843`), `B100k ×2` (`A-1848`, confirmed `00D` non-detented), `B50k` (`A-1858`), `B10k` (`A-1847`, confirmed non-detented), and `A100k` (`A-1855`). *Note: keeping `B1M` on `DECAY` (`R1 || R30 = 47k`) preserves the characteristic rapid-rise / smooth-near-oscillation feedback law.*
  - **`SWEEP` Toggle (`SW1`)**: `1×` Tayda `A-6087` (`Dailywell 2MS1T1B1M2QES`, `10-48 UNS-2A` bushing with **nuts & washers included**, SPDT `ON-ON`, `4.95 mm` mounting hole → `5.2 mm` PTH GND drill, `8.2 mm` keepout).
  - **Manual `TRIG` Push-Button (`SW2`)**: `1×` Tayda `A-4812` (`TS-1112F`, `12×12×7.3 mm` THT tactile switch — `4.3 mm` body + `3.0 mm` square stem, `Button_Switch_THT:SW_PUSH-12mm`) + snap-on Round Tactile Cap (**selected: Tayda `A-4819` Red**; alternatives: `A-4814` black / `A-4817` white; per `A-4814.pdf`, **`Ø11.5 mm` upper button OD**, **`Ø12.8 mm` bottom retention flange OD**, **`7.6 mm` cap height**). Uses a **`12.0 mm` NPTH** panel cutout (`0.25 mm` radial button clearance with `0.40 mm` per-side captive flange overlap behind the panel); physically test-fit assembled height (`~11.9–12.5 mm` vs `10.5 mm + 1.6 mm = 12.1 mm` stack, optionally spacing switch `~1.5 mm` off `F.Cu` during soldering for proud button travel) before panel Gerber freeze.
  - **Indicator LED (`D_TRIG`)**: `1×` `3 mm` **Red Diffuse** THT LED (Tayda `A-261`, `Vf = 2.0–2.2 V @ 20 mA`, `4,000–6,000 mcd`; water-clear alt `A-705`; `LED_THT:LED_D3.0mm`, `3.2 mm` NPTH drill, `4.0 mm` keepout). **No bezel**: PCB-mounted proud through the `3.2 mm` NPTH faceplate hole sized for the `Ø3.0 mm` LED body, restrained from behind by the LED's rear body flange (dry-fit panel before soldering leads).
- **Test Points (`B.Cu`, THT `RH-5001`, marked `DNP` in SMD CPL)**:
  - `9×` Ronghe **`RH-5001`** miniature loop test points (`LCSC C5199801` - plenty of stock on hand, `TestPoint:TestPoint_Keystone_5000-5004_Miniature`, `1.0 mm` PTH drill, `2.0 mm` pad, placed clear of `F.Cu` panel controls):
    - `TP_P12` (`+12V` post-filter rail)
    - `TP_N12` (`-12V` post-filter rail)
    - `TP_GND` (`GND` scope ground clip)
    - `TP1` (`TRIG_COMP_OUT` — `U1D` comparator output)
    - `TP2` (`RES_OUT` — `U1A` bridged-T resonator output)
    - `TP3` (`DECAY_FB_OUT` — `U1B` decay feedback inverter output)
    - `TP4` (`PITCH_ENV` — `VT4.E` buffered pitch-sweep envelope; verifies `SW1` `SWEEP` / `TUNE DECAY` / `PITCH CV` without loading `C8A`/`C8B`)
    - `TP5` (`TRIG_PULSE` — `VT2.E` accent-scaled trigger emitter follower; verifies `ACC` switching `~1.8V` vs. `~5.8V`)
    - `TP6` (`DIST_OUT` — `U1C` overdrive output pre-`R26`; verifies `TONE` & `DISTORTION` clipping and `0V` DC offset)
- **THT Ordering BOM**: Live-verified (`2026-11-29`) in [`modules/kick-drum/production/tayda_tht_bom.md`](../../modules/kick-drum/production/tayda_tht_bom.md) — all 12 core SKUs + 5 mating SKUs are **In Stock** at MOQ 1 (`$12.73` per board with selected `A-4819` red cap, excluding `RH-5001`, shipping, and non-BOM knobs, power ribbon cable, and M3 rack screws).

---

## Control Surface & I/O

### Panel Manifest (14 Elements)

| Ref | Panel Label | Hardware | Taper / Type | Normalling / Function |
| --- | --- | --- | --- | --- |
| `R2` | `PITCH` | 9 mm vertical pot | `B250k` | Base bridged-T resonator pitch |
| `R1` | `DECAY` | 9 mm vertical pot | `B1M` | External decay feedback (`CW` approaches self-oscillation) |
| `R4` | `TUNE DEPTH` | 9 mm vertical pot | `B10k` | Pitch-sweep modulation depth |
| `R5` | `TUNE DECAY` | 9 mm vertical pot | `B100k` | Pitch-envelope decay time |
| `SW1` | `SWEEP` (`SHORT`/`LONG`) | `10-48` SPDT toggle (`A-6087`) | `ON-ON` | Switches `C8` between `220nF` (`SHORT`) and `440nF` (`LONG`) |
| `R6` | `TONE` | 9 mm vertical pot | `B50k` | Passive RC low-pass filter (`CCW` dark, `CW` bright) |
| `R7` | `DISTORTION` | 9 mm vertical pot | `A100k` | Soft-clipping overdrive gain (`1×–4×`) |
| `SW2` | `TRIG` | `12×12×7.3 mm` tact + cap (`A-4812`) | Momentary NO | Manual trigger audition button |
| `D_TRIG` | *(LED)* | `3 mm` diffused THT LED | Unipolar | Trigger / Accent visual indicator (`~30 ms` buffered stretch) |
| `R3` | `PITCH CV` | 9 mm vertical pot | `B100k` | Attenuator for `PITCH CV` input |
| `XS1` | `TRIG` | `WQP-PJ398SM` jack | Input | Trigger input; `TN` normalled to `GND` |
| `XS2` | `ACC` | `WQP-PJ398SM` jack | Input | Accent gate (`0V` = soft, `+5V..+12V` = loud); `TN` normalled to **`+12V` via `100k`** |
| `XS3` | `PITCH CV` | `WQP-PJ398SM` jack | Input | Pitch CV floor input; `TN` normalled to `GND` |
| `XS4` | `OUT` | `WQP-PJ398SM` jack | Output | Audio output (`1k` series impedance); `TN` `NC` |

### 10 HP Panel Layout (`50.50 mm` × `128.50 mm`)

Centered `48.5 × 108.0 mm` PCB (`1.00 mm` left/right panel margin, `10.25 mm` top/bottom rail clearance) with `25.0 mm` pot column pitch, `22.0 / 22.0 / 21.0 mm` vertical row pitch, and `12.70 mm` bottom jack pitch:

- **Row 1 (Core Voice)**: `PITCH` (`R2`, left) | `DECAY` (`R1`, right)
- **Row 2 (Pitch Sweep)**: `TUNE DEPTH` (`R4`, left) | `TUNE DECAY` (`R5`, right) — `SWEEP` toggle (`SW1`) staggered center-lower between Rows 2 and 3 (`16.65 mm` diagonal clearance to `R4`, `R5`, `R6`, `R7`)
- **Row 3 (Tone & Drive)**: `TONE` (`R6`, left) | `DISTORTION` (`R7`, right)
- **Row 4 (Trigger & CV)**: `TRIG` button (`SW2`, left) | `D_TRIG` `3 mm` LED (center) | `PITCH CV` pot (`R3`, right)
- **Row 5 (Bottom Jacks, `12.70 mm` pitch)**: `TRIG` (`XS1`) | `ACC` (`XS2`) | `PITCH CV` (`XS3`) | `OUT` (`XS4`)

### Panel Fabrication & Mandatory Markings

- Generated via `eurorack-panel --blank-front --spec-md kicad/panel_svg_spec.md` + custom 1:1 mm `panel_art/` Plain SVGs (`front_silkscreen.svg` → `F.SilkS`, `front_soldermask.svg` → `F.Mask`).
- Finish: **`1.6 mm` Matte Black FR4**, **White silkscreen**, **ENIG gold** finish, solid grounded `F.Cu`/`B.Cu` `GND` shield planes.
- **Mandatory markings on BOTH mainboard (`B.SilkS`) and front panel (`B.SilkS`)**:
  - `5.0 × 5.0 mm` solid white JLCPCB QR square (with copper/via/track keepout beneath).
  - `github.com/domesticmouse/konstruct-8-modules` (plus mirrored `KICK`, rev, and `10 HP` on panel `B.SilkS`).

---

## Power & Rail Estimates

| Rail | Idle Draw | Peak Draw (`30 ms` Trig + Accented LED) | Worst-Case Budget |
| --- | --- | --- | --- |
| **`+12V`** | `~6 mA` | `~15 mA` | `25 mA` |
| **`-12V`** | `~5 mA` | `~8 mA` | `12 mA` |

*(Internal rails sit at `~±11.5V` after `SS14`/`B5819W` + `10Ω` series filtering.)*

---

## Verification Criteria

### Automated Checks (Required Before Sign-Off)

1. **SKiDL & Schematic**: `ERC()` returns `0` errors; deterministic single-sheet A3 `.kicad_sch` generated by `modules/kick-drum/schematic.py` (`verify_schematic`) matches `kick_drum.net` `100%`, passes `kicad-cli sch erc` with `0` errors (`0` real warnings), and contains zero `PWR_FLAG` leaks in `.net` or BOM XML.
2. **Mainboard PCB & Silkscreen**: `kicad-cli pcb drc --severity-all --refill-zones` returns `0` errors and `0` unconnected items; `analyze_pcb.py` clean; `silk_annotator.py --inspect` reports `0` overlaps/tether drift; `-12V / RED STRIPE` callout, `5.0 × 5.0 mm` QR square, and GitHub URL verified on 3D mm-ruler renders.
3. **BOM / CPL & Gerbers**: `C1`, `C2`, `C8A`, `C8B`, `J_PWR`, `R1–R7`, `XS1–XS4`, `SW1`, `SW2`, `D_TRIG`, and `TP1–TP6`, `TP_P12`, `TP_N12`, `TP_GND` are cleanly marked `DNP` / excluded from the SMD CPL; `analyze_gerbers.py` clean.
4. **Front Panel**: Panel DRC returns `0` errors; front/back 3D renders confirm SVG artwork clearance around all cutouts, `M3` slots, and `B.SilkS` QR/URL/metadata; physical fit of Tayda `A-4812` + round cap (`Ø11.5 mm` upper button / `Ø12.8 mm` flange) checked against `12.0 mm` NPTH panel cutout and `12.1 mm` PCB-to-panel stack protrusion.
5. **Code Quality**: `ruff check` and `ruff format --check` pass on all project Python files.

### Bench Bring-Up Checks

1. Verify `~±11.5V` internal rails at `TP_P12` and `TP_N12` (referenced to `TP_GND`) and at `U1` pins 4 and 11 with zero abnormal heating on `R14`/`R15`.
2. Probe `TP1` (`TRIG_COMP_OUT`) and `TP5` (`TRIG_PULSE`): confirm `TP1` swings `~±11V` cleanly on both external `3.3V` triggers (`XS1`) and manual `SW2` presses (both unpatched and with a cable holding `0V` at `XS1`), confirm holding `SW2` does not block incoming triggers at `XS1`, and confirm `TP5` steps cleanly between unaccented (`~1.8V`) and accented (`~5.8V`) levels.
3. Verify `ACC` (`XS2`): unpatched produces full punch + brighter `D_TRIG` flash; `0V` patched produces soft hit + dimmer flash; `+5V` patched restores full accented punch + brighter flash.
4. Probe `TP4` (`PITCH_ENV`) and verify `SW1` (`SWEEP`): `SHORT` (`220nF`) vs. `LONG` (`440nF`) doubles pitch-sweep length cleanly without clicks or envelope dropouts.
5. Probe `TP2` (`RES_OUT`), `TP3` (`DECAY_FB_OUT`), and `TP6` (`DIST_OUT`) while sweeping `PITCH`, `PITCH CV`, `TUNE DEPTH`, `TUNE DECAY`, `DECAY` (approaching self-oscillation near full CW), `TONE`, and `DISTORTION` across full travel, and confirm `0V` DC resting level at `TP6` and `OUT` (`XS4`).

# DIY EDU FM Drum — Circuit Description

## Metadata

| Field | Value |
| --- | --- |
| **Module Title** | DIY EDU FM DRUM |
| **Source PDF** | `fm-drum.pdf` (local reference PDF, gitignored) |
| **Schematic File** | `EDUFMD2.sch` |
| **Revision** | `v2.0` |
| **Date** | `2025-02-24` |
| **Author** | `mki x es` (Moritz Klein × Erica Synths) |
| **KiCad Version** | `KiCad E.D.A. eeschema 5.1.5` |
| **Sheet Size** | `User` |
| **Power Supply** | `±12V` Eurorack 10-pin IDC header (`XP1`) |
| **Schematic Notes / Errata** | `!! MUST BE BC548B !!` on `VT12` (and `BC548B` specified for all 8 NPN transistors `VT2`, `VT3`, `VT6`–`VT8`, `VT10`–`VT12`). Trimmer `R61` (`2M`, W205) sets VCA DC offset alignment at `DA2B.6`. Precision `1%` resistors are required for both VCO triangle cores (`R12`–`R14`, `R18`, `R32`, `R33`, `R36`, `R39`). Film capacitors are specified for `C2`, `C8`, `C11`, `C16`–`C19`. Designators `C14` and `C15` are unused. |

---

## Overview & Signal Flow

The DIY EDU FM Drum is a dual-oscillator linear/audio-rate **FM percussion synthesizer**. Two hard-synced triangle-core VCOs—modulator **VCO2** (`DA1C`/`DA1B`) and carrier **VCO1** (`DA1D`/`DA1A`)—are controlled by a shared **TUNE CV floor** (`VT1`, `VT5`) and a **pitch-sweep envelope** (`C3`, `R4`, `R3`). VCO1's triangle feeds a **dynamic diode-shaped sine shaper** (`VT10`, `VD14`–`VD15`) with an attack transient click (`VD16`/`R52`), while the two VCO square waves feed an **XOR diode-bridge ring modulator** (`VD8`, `VD10`–`VD12`, `VT9`) and **Sallen-Key high-pass filter** (`VT11`) to generate a metallic pulse/clang voice. Switch `SW2` (`SHAPE`) selects either `sine` or `pulse` into a **current-controlled BC548B VCA** (`VT12`, `DA2B`) gated by an **accented decay envelope** (`C19`, `R6`, `VT13`).

```mermaid
flowchart LR
    TRIG["TRIGGER Jack (XS1)"] --> COMP["Trigger Comparator (DA2A)"]
    ACC["ACC Jack (XS2)"] --> ACCSW["Accent Switch (VT4)"]
    COMP --> TRIGBUF["Trigger Buffer (VT6)"]
    ACCSW --> TRIGBUF
    COMP -->|"Hard Sync"| VCO2["VCO2 Modulator (DA1C/DA1B)"]
    COMP -->|"Hard Sync"| VCO1["VCO1 Carrier (DA1D/DA1A)"]
    COMP --> PENV["Pitch Envelope (C3, R4, R3)"]
    TCV["TUNE CV Jack (XS3) & LVL (R5)"] --> PCTL["Pitch Control (VT1, VT5, R1, R2)"]
    PCTL --> VCO2
    PCTL --> VCO1
    PENV --> VCO1
    VCO2 -->|"Tri via SW1 (FM ON/OFF)"| VCO1
    VCO1 -->|"Tri"| SINE["Sine Shaper & Attack Timbre (VT10, VD14/15)"]
    VCO2 -->|"Sqr"| RM["Diode Ring Mod (VD8, VD10-12, VT9)"]
    VCO1 -->|"Sqr"| RM
    RM --> HPF["Sallen-Key HPF (VT11)"]
    SINE -->|"SW2 (sine)"| VCA["BC548B VCA (VT12, DA2B, R61 Trim)"]
    HPF -->|"SW2 (pulse)"| VCA
    TRIGBUF -->|"Decay Env (VD17, C19, R6)"| VCA
    DCV["DECAY CV Jack (XS4)"] --> DCVCLAMP["Decay CV Clamp (VT13)"]
    DCVCLAMP --> VCA
    TRIGBUF -->|"Timbre Env (VD13, C17)"| SINE
    VCA --> OUT["OUTPUT Jack (XS5)"]
```

---

## Panel I/O, Controls & Test Points

### Jacks

| Ref | Label | Type | Direction | Tip | Sleeve | Switch (Normalling) |
| --- | --- | --- | --- | --- | --- | --- |
| `XS1` | `TRIGGER` | 3.5mm mono switched | Input | `TRIG_IN` | `GND` | `GND` (grounded when unpatched) |
| `XS2` | `ACC` | 3.5mm mono switched | Input | `ACC_IN` | `GND` | `NC` (unconnected) |
| `XS3` | `TUNE CV` | 3.5mm mono switched | Input | `TUNE_CV_IN` | `GND` | `GND` (grounded when unpatched) |
| `XS4` | `DECAY CV` | 3.5mm mono switched | Input | `DECAY_CV_IN` | `GND` | `GND` (grounded when unpatched) |
| `XS5` | `OUTPUT` | 3.5mm mono switched | Output | `AUDIO_OUT` | `GND` | `NC` (unconnected) |

### Controls

| Ref | Label | Value / Type | Wiring | Function |
| --- | --- | --- | --- | --- |
| `R1` | `TUNE 1` | `A100k` Audio/Log Potentiometer | `CW` to `R23` (`33k` from `+12V`); `CCW` to `VT5.E`; `W` to `R28` (`33k`) | Sets carrier VCO1 base pitch |
| `R2` | `TUNE 2` | `A100k` Audio/Log Potentiometer | `CW` to `+12V`; `CCW` to `VT1.E`; `W` to `R12`/`R13` | Sets modulator VCO2 base pitch |
| `R3` | `TUNE DEPTH` | `B1M` Linear Potentiometer | `CCW`+`W` to `VD5.K`; `CW` to `R30` (`47k`) | Controls pitch-envelope modulation depth into VCO1 |
| `R4` | `TUNE DECAY` | `B250k` Linear Potentiometer | `CCW` to `PENV_CAP` (`C3`); `CW`+`W` to `R25` (`1k` to `GND`) | Controls pitch-sweep decay time constant |
| `R5` | `TUNE CV LVL` | `B100k` Linear Potentiometer | `CW` to `XS3.T`; `CCW` to `GND`; `W` to `VD2.A` | Attenuates external Tune CV driving both VCOs |
| `R6` | `DECAY` | `A500k` Audio/Log Potentiometer | `CCW` to `DECAY_ENV` (`C19`); `CW`+`W` to `DECAY_DISCH` (`R55`/`R57`) | Controls amplitude envelope decay time |
| `R61` | *(Internal)* | `2M` Trimmer Potentiometer (W205) | `CCW` to `R56` (`1M` to `DA2B.6`); `CW`+`W` to `DECAY_ENV` (`TP7`) | Calibrates VCA DC offset cancellation at `DA2B.6` to center output around `0V` |
| `SW1` | `FM ON/OFF` | SPDT Toggle (`ON-ON`) | `.1` (`on`) to `VCO2_TRI` (`DA1C.8`); `.3` (`off`) to `GND`; `.2` (common) to `R29` (`100k`) | Enables or mutes linear FM from VCO2 triangle to VCO1 |
| `SW2` | `SHAPE` | SPDT Toggle (`ON-ON`) | `.1` (`sine`) to `SINE_OUT` (`TP5`); `.3` (`pulse`) to `R50` (`18k`); `.2` (common) to `R51` (`2k`) | Selects waveshaped VCO1 sine or high-passed ring-mod pulse |

### Test Points

| Ref | Silkscreen Label | Net | Signal Description |
| --- | --- | --- | --- |
| `TP1` | `F` | `PENV_CAP` | Pitch-sweep envelope voltage across `C3` |
| `TP2` | `A` | `VCO2_TRI` | VCO2 modulator triangle wave (`DA1C.8`) |
| `TP3` | `C` | `VCO2_SQR` | VCO2 modulator square wave (`DA1B.7`) |
| `TP4` | `B` | `VCO1_TRI` | VCO1 carrier triangle wave (`DA1D.14`) |
| `TP5` | `D` | `SINE_OUT` | Diode-shaped VCO1 sine wave |
| `TP6` | `E` | `HP_OUT` | High-pass-filtered ring-modulator output (`pulse` voice) |
| `TP7` | `G` | `DECAY_ENV` | Main amplitude VCA envelope across `C19` |
| `TP8` | `H` | `VCO1_SQR` | VCO1 carrier square wave (`DA1A.1`) |
| `TP9` | `J` | `RM_OUT` | Raw XOR diode-bridge ring-modulator output |

---

## Functional Circuit Blocks

### 1. Power Supply & Decoupling (`XP1`, `VD7`, `VD9`, `R34`, `R35`, `C4`–`C7`, `C9`, `C10`, `C12`, `C13`)
- **Connector**: 10-pin Eurorack header `XP1` (`+12V` pins 9–10, `GND` pins 3–8, `-12V` pins 1–2).
- **Protection & Filtering**: `1N5819` Schottky diodes (`VD7`, `VD9`), `10Ω` resistors (`R34`, `R35`), `47µF / 16V` electrolytic caps (`C4`, `C5`), and `0.1µF` ceramic decoupling caps (`C6`, `C7` at entry; `C9`, `C10` at `DA1E` pins 4/11; `C12`, `C13` at `DA2C` pins 8/4).

### 2. Trigger Comparator & Accent Buffer (`XS1`, `XS2`, `DA2A`, `VT4`, `VT6`)
- **Comparator (`DA2A`)**: `XS1` (`R7` `100k`) is differentiated (`C1` `10nF`, `R10` `39k`, `VD1` negative clamp) into `DA2A.3` and compared against `~2.98V` (`R8` `100k` / `R9` `33k` divider). Output `DA2A.1` (`TRIG_RAW`) simultaneously drives hard-sync resets (`R11`, `R31`), the pitch envelope (`R19`), the sine-shaper click (`VD16`), and the accented trigger buffer.
- **Accent Buffer (`XS2`, `VT4`, `VT6`)**: `DA2A.1` drives `VT6` (`BC548B` emitter follower) via `R20` (`10k`). When `ACC` (`XS2`, `R15` `1k`, `VD19`/`VD4` rail clamps) is `0V`/unpatched, PNP `VT4` (`BC558`) shunts `R22` (`3.3k`) to `GND`, dividing down the base drive to `VT6`. A positive `ACC` gate turns off `VT4`, outputting a full-amplitude accented pulse at `VT6.E` (`TRIG_ACC_PULSE`, `R27` `100k` pull-down).

### 3. Shared Pitch Control & Pitch Envelope (`XS3`, `R1`–`R5`, `VT1`, `VT5`, `VD2`, `VD3`, `VD5`, `C3`)
- **Tune CV Floor (`XS3`, `R5`, `VT1`, `VT5`)**: `TUNE CV` (`XS3`) is attenuated by `R5` (`B100k`), shifted by `VD2` (`1N4148` with `R16` `1M` pull-down to `-12V`), and applied to the bases of PNP emitter followers `VT1` and `VT5` (`BC558`). This establishes a voltage-controlled lower rail for the `TUNE 2` (`R2`) and `TUNE 1` (`R1`) potentiometers (`R23` `33k` limits `TUNE 1` top voltage to leave headroom for FM and pitch-sweep summing).
- **Pitch Envelope (`C3`, `R4`, `R3`)**: `TRIG_RAW` charges `C3` (`470nF`, `TP1`) via `R19` (`470Ω`) and `VD3` (`1N4148`), decaying through `R4` (`TUNE DECAY`, `B250k`) + `R25` (`1k`) to `GND`. `VD5` and `R3` (`TUNE DEPTH`, `B1M`) + `R30` (`47k`) sum the decaying envelope into `VCO1_PITCH_SUM`.

### 4. Dual Hard-Synced Triangle-Core VCOs (`DA1`, `VT2`, `VT3`, `VT7`, `VT8`, `SW1`)
- **VCO2 Modulator (`DA1C`, `DA1B`, `VT2`, `VT3`, `C2`)**:
  - `DA1C` is a switched-current integrator (`C2` `2.2nF, Film`) using matched `1%` resistors (`R12 = R13 = R18 = 100k`, `R14 = 51k`). When `VT2` (`BC548B`, driven by `DA1B.7` via `R17` `100k`) is off, `R12` charges `C2` downward; when `VT2` is saturated on, `R14` (`~R12/2`) pulls double current through the inverting node, reversing integration upward at the same rate to produce a symmetrical triangle wave (`TP2`).
  - `DA1B` is a non-inverting Schmitt trigger (`R24` `100k`, `R26` `100k`) toggling `VT2` (`TP3`).
  - **Hard Sync (`VT3`)**: On every trigger, `TRIG_RAW` pulses `VT3.B` via `R11` (`1M`), shorting `C2` to `VCO2_TRI` via `R21` (`10k`) to reset VCO2's phase cleanly for repeatable drum attacks.
- **FM Switch (`SW1`) & VCO1 Carrier (`DA1D`, `DA1A`, `VT7`, `VT8`, `C8`)**:
  - `SW1` (`FM ON/OFF`) routes either `VCO2_TRI` (`on`) or `GND` (`off`) through `R29` (`100k`) to sum with `TUNE 1` (`R28` `33k`) and `PITCH ENVELOPE` (`R30` `47k`). Diode `VD6` (`1N4148`) clamps negative CV excursions so VCO1 never stalls or inverts polarity.
  - `DA1D` (`C8` `330pF, Film`, `1%` resistors `R32 = R33 = R39 = 100k`, `R36 = 51k`) and Schmitt trigger `DA1A` (`R42` `68k`, `R43` `100k`) form the higher-frequency carrier triangle (`TP4`) and square (`TP8`) core, hard-synced on trigger by `VT8` (`R31` `1M`, `R40` `10k`).

### 5. Sine Shaper, Dynamic Timbre & Click (`VT10`, `VD13`–`VD16`, `C17`, `R44`, `R45`, `R47`, `R52`)
- **Diode Sine Shaper**: `VCO1_TRI` (`TP4`) drives anti-parallel clipping diodes `VD14` and `VD15` (`1N4148` to `GND`) through `R44` (`10k`), rounding the triangle peaks into a pseudo-sine wave (`TP5`).
- **Dynamic Timbre (`VT10`, `C17`, `VD13`)**: `TRIG_ACC_PULSE` charges `C17` (`5.6nF, Film`) via `VD13`, turning on `VT10` (`BC548B`) via `R47` (`470k`) to bypass `R44` (`10k`) with `R45` (`2k`). During the attack transient, the diode shaper is driven harder into saturation, producing extra harmonics that quickly mellow into a pure sine as `C17` discharges.
- **Transient Click**: `TRIG_RAW` injects a brief pulse via `VD16` and `R52` (`39k`) directly into `SINE_OUT` (`TP5`).

### 6. XOR Diode Ring Modulator & High-Pass Filter (`VD8`, `VD10`–`VD12`, `VT9`, `VT11`, `C11`, `C16`, `C18`)
- **Diode-Bridge XOR Ring Modulator**: Four `1N4148` diodes (`VD8`, `VD10`–`VD12`) bridge `VCO2_SQR` (`DA1B.7`) and `VCO1_SQR` (`DA1A.1`). Whenever the two square waves are at opposite logic levels, conventional current flows from the high square wave through `VD8`/`VD10` into `VT9.E` (`RM_TOP`) and exits `VT9.B` (`R38` `100k`) through `VD11`/`VD12` into the low square wave, turning PNP `VT9` (`BC558`, `R41` `10k` to `-12V`) on/off to generate an XOR metallic pulse train (`TP9`) rich in sum/difference sidebands.
- **Sallen-Key High-Pass Filter (`VT11`)**: `RM_OUT` feeds a 2nd-order Sallen-Key HPF (`C11 = C16 = 470pF, Film`, `R46 = 10k`, `R48 = 200k`, `VT11` emitter follower with `R49` `10k` to `-12V`; `f_c ≈ 7.6 kHz`), removing DC/low-end mud (`C18` `15nF, Film` output coupling to `TP6`) and feeding `SW2` (`pulse`) through `R50` (`18k`).

### 7. Decay Envelope, `BC548B` VCA & Offset Calibration (`SW2`, `VT12`, `VT13`, `C19`, `R6`, `R51`–`R61`, `DA2B`, `XS4`, `XS5`)
- **Decay Envelope (`C19`, `R6`, `VT13`)**: `TRIG_ACC_PULSE` charges `C19` (`1µF, Film`, `TP7`) through `VD17`. `C19` discharges through `R6` (`DECAY`, `A500k`) into `R55` (`470k` to `GND`) and `R57` (`4.7k`) into PNP `VT13` (`BC558`). `DECAY CV` (`XS4`, `R59` `1k`, `VD18`/`VD20` rail clamps) controls `VT13.B`, clamping or releasing the discharge floor just like the Hi-Hat and Snare circuits.
- **`BC548B` VCA & Trimmer (`VT12`, `DA2B`, `R61`)**: `SW2` (`SHAPE`) feeds the selected audio signal through `R51` (`2k`) / `R53` (`47Ω`) attenuator (`÷43.6`, keeping signal small for linear VCA operation) into `VT12.C` (`!! MUST BE BC548B !!`). Envelope voltage `DECAY_ENV` drives `VT12.B` via `R54` (`470k`), steering collector-to-emitter current into the virtual ground summing node `DA2B.6` (`R58` `330k` feedback). Because base current flowing out of `VT12.E` into inverting summing node `DA2B.6` drives `DA2B.7` **negative** (a negative-going envelope thump at `DA2B.7`; positive-going if `U2D`/`VT12` offset pulls current out of `DA2B.6`), `DECAY_ENV` is simultaneously summed into `DA2B.6` via `R61` (`2M` trimmer) + `R56` (`1M`) to partially compensate op-amp/VCA DC bleed (unipolar cancellation in the stock circuit; replaced by a bipolar `±DECAY_ENV_BUF` null in the rebuild). `R60` (`1k`) protects `OUTPUT` jack `XS5`.

---

## Bill of Materials (BOM)

| Ref | Value / Part | Category / Spec | Block | Notes |
| --- | --- | --- | --- | --- |
| `C1` | `10nF` | Capacitor | Trigger | Trigger differentiator |
| `C2` | `2.2nF, Film` | Capacitor, Film | VCO2 | Modulator integrator capacitor |
| `C3` | `470nF` | Capacitor | Pitch Envelope | Pitch-sweep timing capacitor |
| `C4` | `47uFx16V` | Capacitor, Electrolytic | Power | `+12V` bulk reservoir |
| `C5` | `47uFx16V` | Capacitor, Electrolytic | Power | `-12V` bulk reservoir |
| `C6` | `0.1uF` | Capacitor, Ceramic | Power | `+12V` entry decoupling |
| `C7` | `0.1uF` | Capacitor, Ceramic | Power | `-12V` entry decoupling |
| `C8` | `330pF, Film` | Capacitor, Film | VCO1 | Carrier integrator capacitor |
| `C9` | `0.1uF` | Capacitor, Ceramic | Power | `DA1E` `+12V` decoupling |
| `C10` | `0.1uF` | Capacitor, Ceramic | Power | `DA1E` `-12V` decoupling |
| `C11` | `470pF, Film` | Capacitor, Film | Ring Mod HPF | Sallen-Key HPF capacitor |
| `C12` | `0.1uF` | Capacitor, Ceramic | Power | `DA2C` `+12V` decoupling |
| `C13` | `0.1uF` | Capacitor, Ceramic | Power | `DA2C` `-12V` decoupling |
| `C16` | `470pF, Film` | Capacitor, Film | Ring Mod HPF | Sallen-Key HPF capacitor |
| `C17` | `5.6nF, Film` | Capacitor, Film | Sine Shaper | Dynamic timbre envelope cap |
| `C18` | `15nF, Film` | Capacitor, Film | Ring Mod HPF | HPF output DC blocking |
| `C19` | `1uF, Film` | Capacitor, Film | Decay Envelope | Main VCA envelope timing cap |
| `DA1` | `TL074` | IC, Quad JFET Op-Amp | VCO1 / VCO2 | `DA1A` VCO1 Schmitt, `DA1B` VCO2 Schmitt, `DA1C` VCO2 int, `DA1D` VCO1 int, `DA1E` power |
| `DA2` | `TL072` | IC, Dual JFET Op-Amp | Trigger / Output | `DA2A` trigger comparator, `DA2B` VCA output amp, `DA2C` power |
| `R1` | `A100k` | Potentiometer, Audio/Log | Pitch Control | `TUNE 1` (VCO1 carrier pitch) |
| `R2` | `A100k` | Potentiometer, Audio/Log | Pitch Control | `TUNE 2` (VCO2 modulator pitch) |
| `R3` | `B1M` | Potentiometer, Linear | Pitch Envelope | `TUNE DEPTH` panel control |
| `R4` | `B250k` | Potentiometer, Linear | Pitch Envelope | `TUNE DECAY` panel control |
| `R5` | `B100k` | Potentiometer, Linear | Pitch Control | `TUNE CV LVL` attenuator |
| `R6` | `A500k` | Potentiometer, Audio/Log | Decay Envelope | `DECAY` panel control |
| `R7` | `100k` | Resistor | Trigger | `TRIGGER` input pull-down |
| `R8` | `100k` | Resistor | Trigger | Comparator threshold top leg |
| `R9` | `33k` | Resistor | Trigger | Comparator threshold bottom leg |
| `R10` | `39k` | Resistor | Trigger | Differentiator load |
| `R11` | `1M` | Resistor | VCO2 | Hard-sync base drive |
| `R12` | `100k, 1%` | Resistor, 1% Precision | VCO2 | Integrator input resistor |
| `R13` | `100k, 1%` | Resistor, 1% Precision | VCO2 | Non-inverting divider top leg |
| `R14` | `51k, 1%` | Resistor, 1% Precision | VCO2 | Integrator switched sink resistor |
| `R15` | `1k` | Resistor | Accent | `ACC` input protection |
| `R16` | `1M` | Resistor | Pitch Control | `CV_FLOOR` pull-down to `-12V` |
| `R17` | `100k` | Resistor | VCO2 | `VT2` direction switch base drive |
| `R18` | `100k, 1%` | Resistor, 1% Precision | VCO2 | Non-inverting divider bottom leg |
| `R19` | `470` | Resistor | Pitch Envelope | `C3` charging current limiter |
| `R20` | `10k` | Resistor | Trigger | Comparator output to `VT6.B` |
| `R21` | `10k` | Resistor | VCO2 | Hard-sync reset damping resistor |
| `R22` | `3.3k` | Resistor | Accent | `VT4` shunt resistor |
| `R23` | `33k` | Resistor | Pitch Control | `TUNE 1` top limit resistor |
| `R24` | `100k` | Resistor | VCO2 | Schmitt trigger ground resistor |
| `R25` | `1k` | Resistor | Pitch Envelope | Minimum pitch decay resistor |
| `R26` | `100k` | Resistor | VCO2 | Schmitt trigger hysteresis feedback |
| `R27` | `100k` | Resistor | Trigger | `VT6.E` pull-down |
| `R28` | `33k` | Resistor | VCO1 | `TUNE 1` summing resistor |
| `R29` | `100k` | Resistor | VCO1 | `FM ON/OFF` summing resistor |
| `R30` | `47k` | Resistor | VCO1 | Pitch envelope summing resistor |
| `R31` | `1M` | Resistor | VCO1 | Hard-sync base drive |
| `R32` | `100k, 1%` | Resistor, 1% Precision | VCO1 | Integrator input resistor |
| `R33` | `100k, 1%` | Resistor, 1% Precision | VCO1 | Non-inverting divider top leg |
| `R34` | `10R` | Resistor | Power | `+12V` series filter |
| `R35` | `10R` | Resistor | Power | `-12V` series filter |
| `R36` | `51k, 1%` | Resistor, 1% Precision | VCO1 | Integrator switched sink resistor |
| `R37` | `100k` | Resistor | VCO1 | `VT7` direction switch base drive |
| `R38` | `100k` | Resistor | Ring Mod | Bridge output to `VT9.B` |
| `R39` | `100k, 1%` | Resistor, 1% Precision | VCO1 | Non-inverting divider bottom leg |
| `R40` | `10k` | Resistor | VCO1 | Hard-sync reset damping resistor |
| `R41` | `10k` | Resistor | Ring Mod | `VT9` collector load to `-12V` |
| `R42` | `68k` | Resistor | VCO1 | Schmitt trigger ground resistor |
| `R43` | `100k` | Resistor | VCO1 | Schmitt trigger hysteresis feedback |
| `R44` | `10k` | Resistor | Sine Shaper | Shaper steady-state drive resistor |
| `R45` | `2k` | Resistor | Sine Shaper | Dynamic timbre attack drive resistor |
| `R46` | `10k` | Resistor | Ring Mod HPF | Sallen-Key HPF feedback resistor |
| `R47` | `470k` | Resistor | Sine Shaper | `VT10.B` envelope drive resistor |
| `R48` | `200k` | Resistor | Ring Mod HPF | Sallen-Key HPF base bias to `GND` |
| `R49` | `10k` | Resistor | Ring Mod HPF | `VT11` emitter bias to `-12V` |
| `R50` | `18k` | Resistor | Ring Mod HPF | `pulse` voice level matching resistor |
| `R51` | `2k` | Resistor | VCA | Audio input divider top leg |
| `R52` | `39k` | Resistor | Sine Shaper | Click transient injection resistor |
| `R53` | `47R` | Resistor | VCA | Audio input divider bottom leg |
| `R54` | `470k` | Resistor | VCA | `VT12.B` envelope drive resistor |
| `R55` | `470k` | Resistor | Decay Envelope | Maximum decay bleed resistor |
| `R56` | `1M` | Resistor | VCA | DC offset compensation baseline resistor |
| `R57` | `4.7k` | Resistor | Decay Envelope | Minimum decay discharge resistor |
| `R58` | `330k` | Resistor | VCA | `DA2B` transimpedance feedback resistor |
| `R59` | `1k` | Resistor | Decay CV | `DECAY CV` input protection |
| `R60` | `1k` | Resistor | Output | Output protection resistor |
| `R61` | `2M` | Trimmer Potentiometer (W205) | VCA | VCA DC offset calibration trimmer |
| `SW1` | `ON-ON` | Switch, SPDT Toggle | VCO1 | `FM ON/OFF` (`1`=on, `2`=com, `3`=off) |
| `SW2` | `ON-ON` | Switch, SPDT Toggle | Shape / VCA | `SHAPE` (`1`=sine, `2`=com, `3`=pulse) |
| `TP1` | `TP1 (F)` | Test Point | Pitch Envelope | Pitch envelope across `C3` |
| `TP2` | `TP2 (A)` | Test Point | VCO2 | Modulator triangle wave |
| `TP3` | `TP3 (C)` | Test Point | VCO2 | Modulator square wave |
| `TP4` | `TP4 (B)` | Test Point | VCO1 | Carrier triangle wave |
| `TP5` | `TP5 (D)` | Test Point | Sine Shaper | Shaped sine output |
| `TP6` | `TP6 (E)` | Test Point | Ring Mod HPF | High-passed ring-mod output |
| `TP7` | `TP7 (G)` | Test Point | Decay Envelope | VCA decay envelope across `C19` |
| `TP8` | `TP8 (H)` | Test Point | VCO1 | Carrier square wave |
| `TP9` | `TP9 (J)` | Test Point | Ring Mod | Raw ring-modulator output |
| `VD1` | `1N4148` | Diode, Switching | Trigger | Differentiator negative clamp |
| `VD2` | `1N4148` | Diode, Switching | Pitch Control | Tune CV voltage shift diode |
| `VD3` | `1N4148` | Diode, Switching | Pitch Envelope | `C3` charging diode |
| `VD4` | `1N4148` | Diode, Switching | Accent | `ACC` positive rail clamp |
| `VD5` | `1N4148` | Diode, Switching | Pitch Envelope | Envelope isolation diode |
| `VD6` | `1N4148` | Diode, Switching | VCO1 | Negative CV clamp diode |
| `VD7` | `1N5819` | Diode, Schottky | Power | `+12V` reverse-polarity protection |
| `VD8` | `1N4148` | Diode, Switching | Ring Mod | Diode bridge leg |
| `VD9` | `1N5819` | Diode, Schottky | Power | `-12V` reverse-polarity protection |
| `VD10` | `1N4148` | Diode, Switching | Ring Mod | Diode bridge leg |
| `VD11` | `1N4148` | Diode, Switching | Ring Mod | Diode bridge leg |
| `VD12` | `1N4148` | Diode, Switching | Ring Mod | Diode bridge leg |
| `VD13` | `1N4148` | Diode, Switching | Sine Shaper | Dynamic timbre charging diode |
| `VD14` | `1N4148` | Diode, Switching | Sine Shaper | Positive sine-shaping diode |
| `VD15` | `1N4148` | Diode, Switching | Sine Shaper | Negative sine-shaping diode |
| `VD16` | `1N4148` | Diode, Switching | Sine Shaper | Attack click diode |
| `VD17` | `1N4148` | Diode, Switching | Decay Envelope | `C19` charging diode |
| `VD18` | `1N4148` | Diode, Switching | Decay CV | `DECAY CV` positive rail clamp |
| `VD19` | `1N4148` | Diode, Switching | Accent | `ACC` negative rail clamp |
| `VD20` | `1N4148` | Diode, Switching | Decay CV | `DECAY CV` negative rail clamp |
| `VT1` | `BC558` | Transistor, PNP | Pitch Control | `TUNE 2` CV floor follower |
| `VT2` | `BC548B` | Transistor, NPN | VCO2 | Triangle integrator direction switch |
| `VT3` | `BC548B` | Transistor, NPN | VCO2 | Hard-sync reset switch |
| `VT4` | `BC558` | Transistor, PNP | Accent | Accent shunt switch |
| `VT5` | `BC558` | Transistor, PNP | Pitch Control | `TUNE 1` CV floor follower |
| `VT6` | `BC548B` | Transistor, NPN | Trigger | Accented trigger emitter follower |
| `VT7` | `BC548B` | Transistor, NPN | VCO1 | Triangle integrator direction switch |
| `VT8` | `BC548B` | Transistor, NPN | VCO1 | Hard-sync reset switch |
| `VT9` | `BC558` | Transistor, PNP | Ring Mod | XOR bridge output transistor |
| `VT10` | `BC548B` | Transistor, NPN | Sine Shaper | Dynamic timbre attack switch |
| `VT11` | `BC548B` | Transistor, NPN | Ring Mod HPF | Sallen-Key HPF emitter follower |
| `VT12` | `BC548B` | Transistor, NPN | VCA | `!! MUST BE BC548B !!` VCA transistor |
| `VT13` | `BC558` | Transistor, PNP | Decay CV | Decay CV floor clamp |
| `XP1` | `2x5 Eurorack Power` | Connector, 10-pin IDC | Power | `+12V` (9–10), `GND` (3–8), `-12V` (1–2) |
| `XS1` | `TRIGGER` | Jack, 3.5mm Mono Switched | Panel I/O | Trigger input |
| `XS2` | `ACC` | Jack, 3.5mm Mono Switched | Panel I/O | Accent input |
| `XS3` | `TUNE CV` | Jack, 3.5mm Mono Switched | Panel I/O | Tune CV input |
| `XS4` | `DECAY CV` | Jack, 3.5mm Mono Switched | Panel I/O | Decay CV input |
| `XS5` | `OUTPUT` | Jack, 3.5mm Mono Switched | Panel I/O | Audio output |

---

## Pin-to-Pin Netlist

**Pin Naming Convention**:
- Symmetric 2-pin passives (`R*`, non-polarized `C*`): `.1`, `.2`
- Polarized electrolytic capacitors (`C4`, `C5`): `.+`, `.-`
- Diodes (`VD*`): `.A` (anode), `.K` (cathode)
- BJTs (`VT*`): `.B` (base), `.C` (collector), `.E` (emitter)
- Quad op-amp (`DA1` `TL074`): IC pins `.1`–`.14`
- Dual op-amp (`DA2` `TL072`): IC pins `.1`–`.8`
- Potentiometers & trimmer (`R1`–`R6`, `R61`): `.CCW`, `.W` (wiper), `.CW`
- SPDT switches (`SW1`, `SW2`): `.1`, `.2` (common), `.3`
- Jacks (`XS*`): `.T` (tip), `.S` (sleeve), `.SW` (normalled switch)
- Eurorack power header (`XP1`): `.1`–`.10`
- Test points (`TP*`): `.1`

| Net | Connected Pins | Description |
| --- | --- | --- |
| `PWR_IN_POS` | `XP1.9`, `XP1.10`, `VD7.A` | Unprotected `+12V` power header input |
| `PWR_PROT_POS` | `VD7.K`, `R34.1` | Post-Schottky `+12V` rail |
| `+12V` | `R34.2`, `C4.+`, `C6.1`, `C9.1`, `C12.1`, `DA1.4`, `DA2.8`, `R2.CW`, `R23.1`, `R8.1`, `VT6.C`, `VD4.K`, `VT11.C`, `VD18.K` | Filtered `+12V` supply rail |
| `PWR_IN_NEG` | `XP1.1`, `XP1.2`, `VD9.K` | Unprotected `-12V` power header input |
| `PWR_PROT_NEG` | `VD9.A`, `R35.1` | Post-Schottky `-12V` rail |
| `-12V` | `R35.2`, `C5.-`, `C7.1`, `C10.1`, `C13.1`, `DA1.11`, `DA2.4`, `R16.2`, `R41.2`, `R49.2` | Filtered `-12V` supply rail |
| `GND` | `XP1.3`, `XP1.4`, `XP1.5`, `XP1.6`, `XP1.7`, `XP1.8`, `C4.-`, `C5.+`, `C6.2`, `C7.2`, `C9.2`, `C10.2`, `C12.2`, `C13.2`, `XS3.S`, `XS3.SW`, `R5.CCW`, `VT1.C`, `VT5.C`, `R18.2`, `VT2.E`, `R24.1`, `SW1.3`, `C3.2`, `R25.2`, `XS1.S`, `XS1.SW`, `R7.2`, `R10.2`, `VD1.A`, `R9.1`, `XS2.S`, `VD19.A`, `VT4.C`, `R27.2`, `R39.2`, `VT7.E`, `R42.1`, `VD14.K`, `VD15.A`, `C17.2`, `R48.2`, `R53.2`, `C19.2`, `R55.2`, `VT13.C`, `VD20.A`, `XS4.S`, `XS4.SW`, `DA2.5`, `XS5.S` | Ground reference |
| `TRIG_IN` | `XS1.T`, `R7.1`, `C1.1` | Trigger jack input |
| `TRIG_DIFF` | `C1.2`, `R10.1`, `VD1.K`, `DA2.3` | Differentiated trigger pulse to `DA2A` `+` |
| `TRIG_THRESH` | `R8.2`, `R9.2`, `DA2.2` | Comparator threshold (`~2.98V`) |
| `TRIG_RAW` | `DA2.1`, `R20.1`, `R19.2`, `R11.1`, `R31.1`, `VD16.A` | Raw comparator trigger pulse |
| `ACC_IN` | `XS2.T`, `R15.1` | Accent jack input |
| `ACC_BASE` | `R15.2`, `VD19.K`, `VD4.A`, `VT4.B` | Clamped accent base drive |
| `ACC_EMIT` | `VT4.E`, `R22.2` | Accent shunt emitter node |
| `TRIG_LEVEL` | `R20.2`, `R22.1`, `VT6.B` | Accent-scaled trigger base voltage |
| `TRIG_ACC_PULSE` | `VT6.E`, `R27.1`, `VD13.A`, `VD17.A` | Accented trigger pulse |
| `TUNE_CV_IN` | `XS3.T`, `R5.CW` | Tune CV jack input |
| `TUNE_CV_WIPER` | `R5.W`, `VD2.A` | Attenuated Tune CV wiper |
| `CV_FLOOR` | `VD2.K`, `R16.1`, `VT1.B`, `VT5.B` | Shifted Tune CV base reference |
| `TUNE2_BOT` | `VT1.E`, `R2.CCW` | `TUNE 2` lower floor node |
| `TUNE1_TOP` | `R23.2`, `R1.CW` | `TUNE 1` upper limit node |
| `TUNE1_BOT` | `VT5.E`, `R1.CCW` | `TUNE 1` lower floor node |
| `TUNE1_WIPER` | `R1.W`, `R28.1` | `TUNE 1` potentiometer wiper |
| `TUNE2_WIPER` | `R2.W`, `R12.1`, `R13.1` | `TUNE 2` pitch CV into VCO2 |
| `VCO2_SYNC_B` | `R11.2`, `VT3.B` | VCO2 hard-sync transistor base |
| `VCO2_SYNC_E` | `VT3.E`, `R21.1` | VCO2 hard-sync emitter |
| `VCO2_INT_INV` | `R12.2`, `R14.1`, `C2.1`, `VT3.C`, `DA1.9` | VCO2 integrator inverting node |
| `VCO2_INT_POS` | `R13.2`, `R18.1`, `DA1.10` | VCO2 integrator non-inverting bias |
| `VCO2_SW_COL` | `R14.2`, `VT2.C` | VCO2 direction switch collector |
| `VCO2_SW_BASE` | `R17.1`, `VT2.B` | VCO2 direction switch base |
| `VCO2_TRI` | `DA1.8`, `C2.2`, `R21.2`, `TP2.1`, `DA1.6`, `SW1.1` | VCO2 triangle output (`TP2`) |
| `VCO2_SCHMITT_POS` | `R24.2`, `R26.1`, `DA1.5` | VCO2 Schmitt trigger `+` input |
| `VCO2_SQR` | `DA1.7`, `TP3.1`, `R26.2`, `R17.2`, `VD8.A`, `VD11.K` | VCO2 square output (`TP3`) |
| `FM_SW_OUT` | `SW1.2`, `R29.1` | Switched FM signal to `R29` |
| `PENV_CHG` | `R19.1`, `VD3.A` | Pitch envelope charge resistor node |
| `PENV_CAP` | `VD3.K`, `C3.1`, `TP1.1`, `R4.CCW`, `VD5.A` | Pitch envelope capacitor node (`TP1`) |
| `PENV_DECAY_BOT` | `R4.CW`, `R4.W`, `R25.1` | Pitch decay pot lower node |
| `PENV_DEPTH_IN` | `VD5.K`, `R3.CCW`, `R3.W` | Pitch depth pot input |
| `PENV_DEPTH_OUT` | `R3.CW`, `R30.1` | Attenuated pitch envelope to `R30` |
| `VCO1_PITCH_SUM` | `R28.2`, `R29.2`, `R30.2`, `VD6.A` | VCO1 pitch/FM/envelope summing node |
| `VCO1_PITCH_POS` | `VD6.K`, `R32.1`, `R33.1` | Clamped VCO1 control voltage |
| `VCO1_SYNC_B` | `R31.2`, `VT8.B` | VCO1 hard-sync transistor base |
| `VCO1_SYNC_E` | `VT8.E`, `R40.1` | VCO1 hard-sync emitter |
| `VCO1_INT_INV` | `R32.2`, `R36.1`, `C8.1`, `VT8.C`, `DA1.13` | VCO1 integrator inverting node |
| `VCO1_INT_POS` | `R33.2`, `R39.1`, `DA1.12` | VCO1 integrator non-inverting bias |
| `VCO1_SW_COL` | `R36.2`, `VT7.C` | VCO1 direction switch collector |
| `VCO1_SW_BASE` | `R37.1`, `VT7.B` | VCO1 direction switch base |
| `VCO1_TRI` | `DA1.14`, `C8.2`, `R40.2`, `TP4.1`, `DA1.2`, `R44.1`, `R45.1` | VCO1 triangle output (`TP4`) |
| `VCO1_SCHMITT_POS` | `R42.2`, `R43.1`, `DA1.3` | VCO1 Schmitt trigger `+` input |
| `VCO1_SQR` | `DA1.1`, `TP8.1`, `R43.2`, `R37.2`, `VD10.A`, `VD12.K` | VCO1 square output (`TP8`) |
| `TIMBRE_COL` | `R45.2`, `VT10.C` | Dynamic timbre shunt collector |
| `TIMBRE_BASE` | `VT10.B`, `R47.1` | Dynamic timbre transistor base |
| `TIMBRE_ENV` | `R47.2`, `C17.1`, `VD13.K` | Dynamic timbre envelope node |
| `CLICK_R_IN` | `VD16.K`, `R52.1` | Click pulse resistor input |
| `SINE_OUT` | `R44.2`, `VT10.E`, `TP5.1`, `VD14.A`, `VD15.K`, `R52.2`, `SW2.1` | Waveshaped sine output (`TP5`) |
| `RM_TOP` | `VD8.K`, `VD10.K`, `VT9.E` | Ring modulator bridge top node |
| `RM_BOT` | `VD11.A`, `VD12.A`, `R38.1` | Ring modulator bridge bottom node |
| `RM_BASE` | `R38.2`, `VT9.B` | Ring modulator transistor base |
| `RM_OUT` | `VT9.C`, `R41.1`, `TP9.1`, `C11.1` | Raw ring modulator output (`TP9`) |
| `HP_MID` | `C11.2`, `C16.1`, `R46.1` | Sallen-Key HPF midpoint |
| `HP_BASE` | `C16.2`, `R48.1`, `VT11.B` | Sallen-Key HPF `VT11` base |
| `HP_EMIT` | `VT11.E`, `R46.2`, `R49.1`, `C18.1` | Sallen-Key HPF emitter output |
| `HP_OUT` | `C18.2`, `TP6.1`, `R50.2` | AC-coupled HPF output (`TP6`) |
| `PULSE_OUT` | `R50.1`, `SW2.3` | Attenuated pulse voice to `SW2` |
| `SHAPE_OUT` | `SW2.2`, `R51.1` | Selected waveform (`SW2` common) |
| `VCA_IN` | `R51.2`, `R53.1`, `VT12.C` | Divided audio signal at `VT12.C` |
| `VCA_BASE` | `VT12.B`, `R54.1` | VCA envelope base drive |
| `DECAY_ENV` | `VD17.K`, `C19.1`, `R54.2`, `R61.CW`, `R61.W`, `TP7.1`, `R6.CCW` | Main VCA decay envelope (`TP7`) |
| `VCA_TRIM_MID` | `R61.CCW`, `R56.2` | Offset trimmer series node |
| `VCA_SUM` | `VT12.E`, `R56.1`, `DA2.6`, `R58.1` | VCA output inverting summing node |
| `VCA_OUT` | `DA2.7`, `R58.2`, `R60.1` | Output op-amp audio node |
| `AUDIO_OUT` | `R60.2`, `XS5.T` | Protected audio output to `OUTPUT` jack |
| `DECAY_DISCH` | `R6.CW`, `R6.W`, `R55.1`, `R57.1` | Decay potentiometer discharge node |
| `DECAY_EMIT` | `R57.2`, `VT13.E` | Decay clamp emitter |
| `DECAY_CV_IN` | `XS4.T`, `R59.1` | Decay CV jack input |
| `DECAY_CV_BASE` | `R59.2`, `VD20.K`, `VD18.A`, `VT13.B` | Clamped Decay CV base voltage |
| `NC` | `XS2.SW`, `XS5.SW` | Intentionally unconnected jack switches |

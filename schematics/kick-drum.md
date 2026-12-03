# DIY EDU Kick Drum — Circuit Description

## Metadata

| Field | Value |
| --- | --- |
| **Module Title** | DIY EDU KICK DRUM |
| **Source PDF** | `kick-drum.pdf` (local reference PDF, gitignored) |
| **Schematic File** | `EDUKICK2.sch` |
| **Revision** | `v2.0` |
| **Date** | `2023-06-09` |
| **Author** | `mki x es` (Moritz Klein × Erica Synths) |
| **KiCad Version** | `KiCad E.D.A. eeschema 5.1.5` |
| **Sheet Size** | `A3` |
| **Power Supply** | `±12V` Eurorack 10-pin IDC header (`XP1`) |
| **Schematic Notes / Errata** | `C8` is labeled `220nF/470nF` on the schematic (manual BOM specifies `220nF` film/foil; `470nF` is an alternate value for a longer pitch sweep). PCB includes a prototyping breadboard header area (`TP5`–`TP8`, `TP11`–`TP42`); designators `TP4`, `TP9`, `TP10` are unused. |

---

## Overview & Signal Flow

The DIY EDU Kick Drum is an all-analog Eurorack bass drum synthesizer built around a **bridged-T bandpass resonator** (`DA1A`) with an external **inverting feedback loop** (`DA1B`) for decay control, a **transient pitch-sweep envelope** (`VT2`–`VT5`) that dynamically lowers the resonator's center frequency after the initial attack, a **passive RC tone filter** (`R6`/`C12`), and a **soft-clipping overdrive stage** (`DA2A`).

```mermaid
flowchart LR
    TRIG["TRIGG Jack (XS1)"] --> COMP["Trigger Comparator (DA2B)"]
    ACC["ACC Jack (XS2)"] --> ACCSW["Accent Switch (VT1)"]
    COMP --> TRIGBUF["Trigger Buffer (VT2)"]
    ACCSW --> TRIGBUF
    TRIGBUF -->|"Excitation Pulse (R21/R22)"| RES["Bridged-T Resonator (DA1A)"]
    TRIGBUF -->|"Envelope Charge (VD4/C8)"| PENV["Pitch Envelope & CV Clamp (VT3/VT4)"]
    PCV["PITCH CV Jack (XS3)"] --> PENV
    PENV -->|"Click Transient (C9/VD6/R23)"| RES
    PENV -->|"Pitch Shunt (VT5)"| RES
    RES <-->|"Decay Feedback (DA1B, R1)"| RES
    RES --> TONE["Tone LPF (R6, C12)"]
    TONE --> DIST["Soft-Clip Drive (DA2A, VD7/VD8)"]
    DIST --> OUT["OUT Jack (XS4)"]
```

---

## Panel I/O, Controls & Test Points

### Jacks

| Ref | Label | Type | Direction | Tip | Sleeve | Switch (Normalling) |
| --- | --- | --- | --- | --- | --- | --- |
| `XS1` | `TRIGG` | 3.5mm mono switched | Input | `TRIG_IN` | `GND` | `GND` (grounded when unpatched) |
| `XS2` | `ACC` | 3.5mm mono switched | Input | `ACC_IN` | `GND` | `NC` (unconnected) |
| `XS3` | `PITCH CV` | 3.5mm mono switched | Input | `PITCH_CV_IN` | `GND` | `GND` (grounded when unpatched) |
| `XS4` | `OUT` | 3.5mm mono switched | Output | `AUDIO_OUT` | `GND` | `NC` (unconnected) |

### Controls

| Ref | Label | Value / Type | Wiring | Function |
| --- | --- | --- | --- | --- |
| `R1` | `DECAY` | `B1M` Linear Potentiometer | `CW`+`W` to `DECAY_INV_IN` (`DA1B.6`); `CCW` to `DECAY_FB_OUT` (`DA1B.7`), parallel with `R30` (`47k`) | Controls `DA1B` inverting gain; turning CW increases feedback resistance and extends drum decay |
| `R2` | `PITCH` | `B250k` Linear Potentiometer | `CCW`+`W` to `T_MID`; `CW` to `R27` (`10k` to `GND`) | Sets base resonant pitch by varying the bridged-T shunt resistance to `GND` |
| `R3` | `PITCH CV` | `B100k` Linear Potentiometer | `CW` to `R20` (`1k`); `CCW` to `GND`; `W` to `VT3.B` | Attenuates external Pitch CV feeding the pitch-envelope floor clamp |
| `R4` | `TUNE DEPTH` | `B10k` Linear Potentiometer | `CCW`+`W` to `R24` (`2k` from `VT5.E`); `CW` to `GND` | Controls emitter degeneration of `VT5`, setting pitch-sweep modulation depth |
| `R5` | `TUNE DECAY` | `B100k` Linear Potentiometer | `CCW` to `R18` (`10k`); `CW`+`W` to `VT3.E` | Controls discharge rate of pitch-envelope capacitor `C8` |
| `R6` | `TONE` | `B50k` Linear Potentiometer | `CCW` to `RES_OUT`; `CW`+`W` to `TONE_OUT` (`C12` `15nF` to `GND`) | Variable series resistor of low-pass tone filter; turning CW increases resistance (`0 Ω` CCW to `50 kΩ` CW) for darker tone |
| `R7` | `DISTORTION` | `A100k` Audio/Log Potentiometer | `CCW` to `DIST_INV_IN` (`DA2A.2`); `CW`+`W` to `DIST_OUT` (`DA2A.1`) | Adjusts non-inverting gain and clipping drive of output stage `DA2A` |

### Test Points

| Ref | Silkscreen Label | Net | Signal Description |
| --- | --- | --- | --- |
| `TP1` | `A` | `TRIG_COMP_OUT` | Trigger comparator `DA2B` output (`±12V` square pulse) |
| `TP2` | `B` | `RES_OUT` | Bridged-T resonator `DA1A` output (pre-tone/distortion kick waveform) |
| `TP3` | `C` | `DECAY_FB_OUT` | Inverted decay feedback buffer `DA1B` output |
| `TP5`–`TP8` | `GND` | `GND` | Prototyping area ground test points |
| `TP11`–`TP12` | `+12V` | `+12V` | Prototyping area positive rail test points |
| `TP14`–`TP15` | `GND` | `GND` | Prototyping area ground test points |
| `TP17`–`TP18` | `-12V` | `-12V` | Prototyping area negative rail test points |
| `TP13`, `TP16`, `TP19`–`TP42` | *(none)* | `NC` | 26 unconnected prototyping breadboard pads |

---

## Functional Circuit Blocks

### 1. Power Supply & Conditioning (`XP1`, `VD1`, `VD2`, `R14`, `R15`, `C1`–`C4`, `C6`, `C7`, `C14`, `C15`)
- **Connector**: Standard 10-pin (2×5) Eurorack power header `XP1` (`+12V` on pins 9–10, `GND` on pins 3–8, `-12V` on pins 1–2).
- **Protection & Filtering**: Series `1N5819` Schottky diodes (`VD1` forward on `+12V`, `VD2` reverse on `-12V`) prevent damage from reversed power cables, followed by `10Ω` current-limiting/filter resistors (`R14`, `R15`), `47µF / 16V` electrolytic bulk reservoirs (`C1`, `C2`), and `0.1µF` ceramic decoupling capacitors (`C3`, `C4` at entry; `C6`, `C7`, `C14`, `C15` directly at `DA1C` and `DA2C` supply pins 8 and 4).

### 2. Trigger Input & Accent Control (`XS1`, `XS2`, `DA2B`, `VT1`, `VT2`)
- **Edge-to-Pulse Conditioning**: Incoming triggers at `XS1` (`R8` `100k` pull-down) are differentiated by high-pass network `C5` (`10nF`) and `R10` (`39k`) (`τ = 0.39 ms`). `VD9` (`1N4148`) clamps negative-going edges to `-0.7V`.
- **Comparator (`DA2B`)**: Non-inverting comparator compares `TRIG_DIFF` (pin 5) against a fixed threshold at pin 6 set by `R9` (`33k`) and `R11` (`100k`) from `+12V`: `V_th = 12V × 33k / (33k + 100k) ≈ 2.98V`. Output `DA2B.7` (`TP1`) swings between `-12V` and `+12V`.
- **Accent Switching (`XS2`, `VT1`)**: `DA2B.7` drives `VT2` (`BC548` emitter follower) through voltage divider `R13` (`100k`) and `R17` (`120k`). PNP `VT1` (`BC558`, collector at `GND`, emitter wired via `R16` `22k` to `VT2.B`, base fed from `XS2` via `R12` `1k` and negative clamp `VD3`) controls the divider attenuation. When `XS2` is at `0V` (or unpatched with `VT1.B` near `0V`), `VT1` conducts whenever `VT1.E` exceeds `~0.6V`, pulling `R16` (`22k`) toward `GND` in parallel with `R17` (`120k`) and lowering the base drive to `VT2` (normal/non-accented level). When a positive Accent gate (`+5V` to `+12V`) is applied to `XS2`, `VT1` cuts off, removing the `R16` shunt so `VT2` receives full base drive (`+6.5V` peak), yielding a louder, punchier accented trigger pulse at `VT2.E` (`TRIG_PULSE`).
- **Excitation Attenuator**: `VT2.E` feeds `DA1A.3` through divider `R21` (`100k`) and `R22` (`14k`), scaling the trigger impulse by `14k / 114k ≈ 0.123` to avoid saturating the resonator.

### 3. Pitch-Sweep Envelope & Click Transient (`VT3`, `VT4`, `VT5`, `VD4`–`VD6`, `C8`, `C9`, `R3`–`R5`, `R18`–`R20`, `R23`, `R24`)
- **Charge/Discharge Envelope**: `VT2.E` charges `C8` (`220nF/470nF`) rapidly through `VD4` (`1N4148`). `C8` discharges through `R18` (`10k`) + `R5` (`TUNE DECAY`, `B100k`) into the emitter of PNP `VT3` (`BC558`).
- **Pitch CV Floor Clamp (`XS3`, `R3`, `VT3`)**: `XS3` (`PITCH CV`) passes through `R20` (`1k`) and `R3` (`B100k`) to `VT3.B` (negative clamp `VD5`). Because `VT3` is a PNP emitter follower to `GND`, `C8` cannot discharge below `V(VT3.B) + 0.6V`. Raising `PITCH CV` holds a higher DC floor on `C8`, raising the resting pitch of the drum.
- **Buffer & Pitch Shunt (`VT4`, `VT5`)**: `VT4` (`BC548`) buffers `C8` with high input impedance and drives `VT5.B` via `R19` (`100k`). `VT5` acts as a voltage-controlled variable shunt resistor from the bridged-T midpoint `T_MID` through emitter resistor `R24` (`2k`) and `R4` (`TUNE DEPTH`, `B10k`) to `GND`. At the start of the trigger, `VT5` conducts strongly, pulling more current from `T_MID` and raising the resonator frequency; as `C8` decays, the resonant frequency sweeps downward to the base `PITCH` setting.
- **Attack Click Injection (`C9`, `VD6`, `R23`)**: `VT4.E` also differentiates the envelope's rising edge through `C9` (`5.6nF`). `VD6` (`VD6.A = CLICK_NODE`, `VD6.K = GND`) clamps positive-going attack edges to `+0.7V` (while letting the falling edge pass negative into `R23` `1M` / `T_MID`), injecting a crisp beater transient into the resonator.

### 4. Bridged-T Resonator & Decay Feedback (`DA1A`, `DA1B`, `C10`, `C11`, `R1`, `R2`, `R25`, `R27`–`R30`)
- **Resonator (`DA1A`)**: Classic bridged-T bandpass filter in inverting configuration with `C10 = C11 = 15nF`, feedback resistor `R25` (`1M`), and shunt path to `GND` via `R2` (`PITCH`, `B250k`) + `R27` (`10k`) in parallel with `VT5`. Trigger impulses enter the non-inverting input `DA1A.3`. Without external feedback, the high-Q bridged-T naturally rings with a damped sinusoid.
- **External Decay Loop (`DA1B`, `R1`)**: To extend sustain beyond the passive bridged-T Q limit, `RES_OUT` (`DA1A.1`, `TP2`) feeds inverting amplifier `DA1B` via `R29` (`47k`), with feedback set by `R30` (`47k`) in parallel with `R1` (`DECAY`, `B1M`). `DA1B.7` (`TP3`) injects inverted feedback back into `T_MID` through `R28` (`470k`), compensating for losses in the tank. Setting `R1` near maximum (CW) approaches self-oscillation for long 808-style booms.

### 5. Tone Low-Pass Filter & Soft-Clip Distortion (`R6`, `C12`, `DA2A`, `R7`, `R26`, `R31`, `C13`, `VD7`, `VD8`, `XS4`)
- **Tone Filter (`R6`, `C12`)**: Variable first-order passive RC low-pass filter between `RES_OUT` and `DA2A.3`. In `EDUKICK2.sch` (`R6` wired `1/CCW = RES_OUT`, `2+3/CW = TONE_OUT`), turning `R6` (`B50k`) fully **CW** puts the full `50k` in series (`f_c = 1 / (2π × 50kΩ × 15nF) ≈ 212 Hz`), rounding off the click and upper harmonics; turning CCW bypasses `R6` (`0 Ω`) for the brightest tone.
- **Soft-Clip Overdrive (`DA2A`)**: Non-inverting amplifier with ground resistor `R31` (`33k`) and feedback `R7` (`DISTORTION`, `A100k`), giving linear gain `1 + R7 / 33k` from `1×` to `~4×`. Anti-parallel diodes `VD7` and `VD8` (`1N4148`) across the feedback loop softly limit peaks above `±0.6V` relative to `DA2A.2`, while `C13` (`3.3nF`) rolls off harsh high-frequency clipping harmonics (`f_c ≈ 480 Hz` at max `R7`).
- **Output (`R26`, `XS4`)**: `1k` output impedance protection resistor `R26` feeds the `OUT` jack `XS4`.

---

## Bill of Materials (BOM)

| Ref | Value / Part | Category / Spec | Block | Notes |
| --- | --- | --- | --- | --- |
| `C1` | `47uFx16V` | Capacitor, Electrolytic | Power | `+12V` bulk reservoir |
| `C2` | `47uFx16V` | Capacitor, Electrolytic | Power | `-12V` bulk reservoir |
| `C3` | `0.1uF` | Capacitor, Ceramic | Power | `+12V` entry decoupling |
| `C4` | `0.1uF` | Capacitor, Ceramic | Power | `-12V` entry decoupling |
| `C5` | `10nF` | Capacitor | Trigger | Trigger differentiator |
| `C6` | `0.1uF` | Capacitor, Ceramic | Power | `DA1C` `+12V` decoupling |
| `C7` | `0.1uF` | Capacitor, Ceramic | Power | `DA1C` `-12V` decoupling |
| `C8` | `220nF/470nF` | Capacitor, Film/Foil | Pitch Envelope | Manual BOM uses `220nF`; `470nF` alt for longer sweep |
| `C9` | `5.6nF` | Capacitor | Pitch Envelope | Beater click differentiator |
| `C10` | `15nF` | Capacitor | Resonator | Bridged-T tank capacitor |
| `C11` | `15nF` | Capacitor | Resonator | Bridged-T tank capacitor |
| `C12` | `15nF` | Capacitor | Tone Filter | Passive LPF to ground |
| `C13` | `3.3nF` | Capacitor | Distortion | Feedback HF roll-off |
| `C14` | `0.1uF` | Capacitor, Ceramic | Power | `DA2C` `+12V` decoupling |
| `C15` | `0.1uF` | Capacitor, Ceramic | Power | `DA2C` `-12V` decoupling |
| `DA1` | `TL072` | IC, Dual JFET Op-Amp | Resonator / Decay | `DA1A` resonator, `DA1B` decay inv, `DA1C` power |
| `DA2` | `TL072` | IC, Dual JFET Op-Amp | Trigger / Distortion | `DA2A` distortion, `DA2B` comparator, `DA2C` power |
| `R1` | `B1M` | Potentiometer, Linear | Decay | `DECAY` panel control |
| `R2` | `B250k` | Potentiometer, Linear | Resonator | `PITCH` panel control |
| `R3` | `B100k` | Potentiometer, Linear | Pitch Envelope | `PITCH CV` attenuator |
| `R4` | `B10k` | Potentiometer, Linear | Pitch Envelope | `TUNE DEPTH` panel control |
| `R5` | `B100k` | Potentiometer, Linear | Pitch Envelope | `TUNE DECAY` panel control |
| `R6` | `B50k` | Potentiometer, Linear | Tone Filter | `TONE` panel control |
| `R7` | `A100k` | Potentiometer, Audio/Log | Distortion | `DISTORTION` panel control |
| `R8` | `100k` | Resistor | Trigger | `TRIGG` input pull-down |
| `R9` | `33k` | Resistor | Trigger | Comparator threshold bottom leg |
| `R10` | `39k` | Resistor | Trigger | Trigger differentiator load |
| `R11` | `100k` | Resistor | Trigger | Comparator threshold top leg |
| `R12` | `1k` | Resistor | Accent | `ACC` input protection |
| `R13` | `100k` | Resistor | Trigger | Comparator output to `VT2.B` |
| `R14` | `10` | Resistor | Power | `+12V` series filter |
| `R15` | `10` | Resistor | Power | `-12V` series filter |
| `R16` | `22k` | Resistor | Accent | `VT1` shunt resistor |
| `R17` | `120k` | Resistor | Trigger | `VT2.B` pull-down |
| `R18` | `10k` | Resistor | Pitch Envelope | Minimum discharge series resistor |
| `R19` | `100k` | Resistor | Pitch Envelope | `VT4.E` to `VT5.B` drive |
| `R20` | `1k` | Resistor | Pitch CV | `PITCH CV` input protection |
| `R21` | `100k` | Resistor | Resonator | Trigger impulse series divider |
| `R22` | `14k` | Resistor | Resonator | Trigger impulse shunt divider |
| `R23` | `1M` | Resistor | Pitch Envelope | Click injection to `T_MID` |
| `R24` | `2k` | Resistor | Pitch Envelope | `VT5` minimum emitter resistor |
| `R25` | `1M` | Resistor | Resonator | Bridged-T feedback resistor |
| `R26` | `1k` | Resistor | Output | Output protection resistor |
| `R27` | `10k` | Resistor | Resonator | Maximum pitch limit resistor |
| `R28` | `470k` | Resistor | Decay | Decay feedback injection to `T_MID` |
| `R29` | `47k` | Resistor | Decay | `DA1B` inverting input resistor |
| `R30` | `47k` | Resistor | Decay | `DA1B` minimum feedback resistor |
| `R31` | `33k` | Resistor | Distortion | `DA2A` non-inverting gain bottom resistor |
| `TP1` | `TP1 (A)` | Test Point | Trigger | Comparator output |
| `TP2` | `TP2 (B)` | Test Point | Resonator | Resonator output |
| `TP3` | `TP3 (C)` | Test Point | Decay | Decay feedback output |
| `TP5` | `TP5 (GND)` | Test Point | Prototyping | Ground header pad |
| `TP6` | `TP6 (GND)` | Test Point | Prototyping | Ground header pad |
| `TP7` | `TP7 (GND)` | Test Point | Prototyping | Ground header pad |
| `TP8` | `TP8 (GND)` | Test Point | Prototyping | Ground header pad |
| `TP11` | `TP11 (+12V)` | Test Point | Prototyping | `+12V` header pad |
| `TP12` | `TP12 (+12V)` | Test Point | Prototyping | `+12V` header pad |
| `TP13` | `TP13` | Test Point | Prototyping | Unconnected proto pad |
| `TP14` | `TP14 (GND)` | Test Point | Prototyping | Ground header pad |
| `TP15` | `TP15 (GND)` | Test Point | Prototyping | Ground header pad |
| `TP16` | `TP16` | Test Point | Prototyping | Unconnected proto pad |
| `TP17` | `TP17 (-12V)` | Test Point | Prototyping | `-12V` header pad |
| `TP18` | `TP18 (-12V)` | Test Point | Prototyping | `-12V` header pad |
| `TP19` | `TP19` | Test Point | Prototyping | Unconnected proto pad |
| `TP20` | `TP20` | Test Point | Prototyping | Unconnected proto pad |
| `TP21` | `TP21` | Test Point | Prototyping | Unconnected proto pad |
| `TP22` | `TP22` | Test Point | Prototyping | Unconnected proto pad |
| `TP23` | `TP23` | Test Point | Prototyping | Unconnected proto pad |
| `TP24` | `TP24` | Test Point | Prototyping | Unconnected proto pad |
| `TP25` | `TP25` | Test Point | Prototyping | Unconnected proto pad |
| `TP26` | `TP26` | Test Point | Prototyping | Unconnected proto pad |
| `TP27` | `TP27` | Test Point | Prototyping | Unconnected proto pad |
| `TP28` | `TP28` | Test Point | Prototyping | Unconnected proto pad |
| `TP29` | `TP29` | Test Point | Prototyping | Unconnected proto pad |
| `TP30` | `TP30` | Test Point | Prototyping | Unconnected proto pad |
| `TP31` | `TP31` | Test Point | Prototyping | Unconnected proto pad |
| `TP32` | `TP32` | Test Point | Prototyping | Unconnected proto pad |
| `TP33` | `TP33` | Test Point | Prototyping | Unconnected proto pad |
| `TP34` | `TP34` | Test Point | Prototyping | Unconnected proto pad |
| `TP35` | `TP35` | Test Point | Prototyping | Unconnected proto pad |
| `TP36` | `TP36` | Test Point | Prototyping | Unconnected proto pad |
| `TP37` | `TP37` | Test Point | Prototyping | Unconnected proto pad |
| `TP38` | `TP38` | Test Point | Prototyping | Unconnected proto pad |
| `TP39` | `TP39` | Test Point | Prototyping | Unconnected proto pad |
| `TP40` | `TP40` | Test Point | Prototyping | Unconnected proto pad |
| `TP41` | `TP41` | Test Point | Prototyping | Unconnected proto pad |
| `TP42` | `TP42` | Test Point | Prototyping | Unconnected proto pad |
| `VD1` | `1N5819` | Diode, Schottky | Power | `+12V` reverse-polarity protection |
| `VD2` | `1N5819` | Diode, Schottky | Power | `-12V` reverse-polarity protection |
| `VD3` | `1N4148` | Diode, Switching | Accent | `ACC` negative voltage clamp |
| `VD4` | `1N4148` | Diode, Switching | Pitch Envelope | Envelope capacitor `C8` charging diode |
| `VD5` | `1N4148` | Diode, Switching | Pitch CV | `PITCH CV` negative voltage clamp |
| `VD6` | `1N4148` | Diode, Switching | Pitch Envelope | Click differentiator discharge clamp |
| `VD7` | `1N4148` | Diode, Switching | Distortion | Positive soft-clipping diode |
| `VD8` | `1N4148` | Diode, Switching | Distortion | Negative soft-clipping diode |
| `VD9` | `1N4148` | Diode, Switching | Trigger | Trigger differentiator negative clamp |
| `VT1` | `BC558` | Transistor, PNP | Accent | Accent shunt switch |
| `VT2` | `BC548` | Transistor, NPN | Trigger | Accented trigger emitter follower |
| `VT3` | `BC558` | Transistor, PNP | Pitch Envelope | Pitch CV floor clamp |
| `VT4` | `BC548` | Transistor, NPN | Pitch Envelope | Envelope follower buffer |
| `VT5` | `BC548` | Transistor, NPN | Pitch Envelope | Bridged-T pitch modulation shunt |
| `XP1` | `2x5 Eurorack Power` | Connector, 10-pin IDC | Power | `+12V` (9–10), `GND` (3–8), `-12V` (1–2) |
| `XS1` | `TRIGG` | Jack, 3.5mm Mono Switched | Panel I/O | Trigger input |
| `XS2` | `ACC` | Jack, 3.5mm Mono Switched | Panel I/O | Accent input |
| `XS3` | `PITCH CV` | Jack, 3.5mm Mono Switched | Panel I/O | Pitch CV input |
| `XS4` | `OUT` | Jack, 3.5mm Mono Switched | Panel I/O | Audio output |

---

## Pin-to-Pin Netlist

**Pin Naming Convention**:
- Symmetric 2-pin passives (`R*`, non-polarized `C*`): `.1`, `.2`
- Polarized electrolytic capacitors (`C1`, `C2`): `.+`, `.-`
- Diodes (`VD*`): `.A` (anode), `.K` (cathode)
- BJTs (`VT*`): `.B` (base), `.C` (collector), `.E` (emitter)
- Op-amps (`DA1`, `DA2` `TL072`): IC pins `.1`–`.8`
- Potentiometers (`R1`–`R7`): `.CCW`, `.W` (wiper), `.CW`
- Jacks (`XS*`): `.T` (tip), `.S` (sleeve), `.SW` (normalled switch)
- Eurorack power header (`XP1`): `.1`–`.10`
- Test points (`TP*`): `.1`

| Net | Connected Pins | Description |
| --- | --- | --- |
| `PWR_IN_POS` | `XP1.9`, `XP1.10`, `VD1.A` | Unprotected `+12V` power header input |
| `PWR_PROT_POS` | `VD1.K`, `R14.1` | Post-Schottky `+12V` rail |
| `+12V` | `R14.2`, `C1.+`, `C3.1`, `C6.1`, `C14.1`, `DA1.8`, `DA2.8`, `R11.2`, `VT2.C`, `VT4.C`, `TP11.1`, `TP12.1` | Filtered `+12V` supply rail |
| `PWR_IN_NEG` | `XP1.1`, `XP1.2`, `VD2.K` | Unprotected `-12V` power header input |
| `PWR_PROT_NEG` | `VD2.A`, `R15.1` | Post-Schottky `-12V` rail |
| `-12V` | `R15.2`, `C2.-`, `C4.1`, `C7.1`, `C15.1`, `DA1.4`, `DA2.4`, `TP17.1`, `TP18.1` | Filtered `-12V` supply rail |
| `GND` | `XP1.3`, `XP1.4`, `XP1.5`, `XP1.6`, `XP1.7`, `XP1.8`, `C1.-`, `C2.+`, `C3.2`, `C4.2`, `C6.2`, `C7.2`, `C14.2`, `C15.2`, `XS1.S`, `XS1.SW`, `R8.2`, `R10.2`, `VD9.A`, `R9.1`, `XS2.S`, `VD3.A`, `VT1.C`, `R17.2`, `C8.2`, `VT3.C`, `VD5.A`, `R3.CCW`, `XS3.S`, `XS3.SW`, `VD6.K`, `R4.CW`, `R27.2`, `R22.2`, `DA1.5`, `C12.2`, `R31.1`, `XS4.S`, `TP5.1`, `TP6.1`, `TP7.1`, `TP8.1`, `TP14.1`, `TP15.1` | Ground reference |
| `TRIG_IN` | `XS1.T`, `R8.1`, `C5.1` | Trigger jack input |
| `TRIG_DIFF` | `C5.2`, `R10.1`, `VD9.K`, `DA2.5` | Differentiated trigger pulse to comparator `+` |
| `TRIG_THRESH` | `R9.2`, `R11.1`, `DA2.6` | Comparator threshold (`~2.98V`) |
| `TRIG_COMP_OUT` | `DA2.7`, `TP1.1`, `R13.1` | Comparator square trigger output |
| `ACC_IN` | `XS2.T`, `R12.1` | Accent jack input |
| `ACC_BASE` | `R12.2`, `VD3.K`, `VT1.B` | Clamped accent base drive |
| `ACC_EMIT` | `VT1.E`, `R16.2` | Accent PNP shunt emitter node |
| `TRIG_LEVEL` | `R13.2`, `R16.1`, `R17.1`, `VT2.B` | Accent-scaled trigger base voltage |
| `TRIG_PULSE` | `VT2.E`, `VD4.A`, `R21.1` | Buffered trigger pulse |
| `PITCH_ENV_CAP` | `VD4.K`, `C8.1`, `R18.1`, `VT4.B` | Pitch envelope timing capacitor node |
| `TUNE_DECAY_TOP` | `R18.2`, `R5.CCW` | Pitch decay series node |
| `TUNE_DECAY_BOT` | `R5.CW`, `R5.W`, `VT3.E` | Pitch decay wiper to clamp emitter |
| `PITCH_CV_IN` | `XS3.T`, `R20.1` | Pitch CV jack input |
| `PITCH_CV_POT` | `R20.2`, `R3.CW` | Pitch CV attenuator top |
| `PITCH_CV_BASE` | `R3.W`, `VD5.K`, `VT3.B` | Clamped pitch CV floor reference |
| `PITCH_ENV_OUT` | `VT4.E`, `C9.1`, `R19.1` | Buffered pitch envelope output |
| `CLICK_NODE` | `C9.2`, `VD6.A`, `R23.1` | Differentiated beater click transient |
| `VT5_BASE` | `R19.2`, `VT5.B` | Pitch shunt transistor base |
| `VT5_EMIT` | `VT5.E`, `R24.1` | Pitch shunt emitter |
| `TUNE_DEPTH_TOP` | `R24.2`, `R4.CCW`, `R4.W` | Tune depth potentiometer node |
| `RES_TRIG_IN` | `R21.2`, `R22.1`, `DA1.3` | Scaled trigger impulse to resonator `+` |
| `RES_INV_IN` | `DA1.2`, `C10.1`, `R25.1` | Bridged-T inverting summing junction |
| `T_MID` | `C10.2`, `C11.1`, `R23.2`, `R28.1`, `VT5.C`, `R2.CCW`, `R2.W` | Bridged-T center shunt node |
| `PITCH_BOT` | `R2.CW`, `R27.1` | Base pitch resistor series node |
| `RES_OUT` | `DA1.1`, `R25.2`, `C11.2`, `R29.1`, `TP2.1`, `R6.CCW` | Resonator output (`TP2`) |
| `DECAY_INV_IN` | `R29.2`, `R30.1`, `R1.CW`, `R1.W`, `DA1.6` | Decay inverter summing node |
| `DECAY_FB_OUT` | `DA1.7`, `R30.2`, `R1.CCW`, `TP3.1`, `R28.2` | Decay feedback output (`TP3`) |
| `TONE_OUT` | `R6.CW`, `R6.W`, `C12.1`, `DA2.3` | Tone LPF output to distortion `+` |
| `DIST_INV_IN` | `R31.2`, `DA2.2`, `R7.CCW`, `C13.1`, `VD8.K`, `VD7.A` | Distortion inverting feedback node |
| `DIST_OUT` | `DA2.1`, `R7.CW`, `R7.W`, `C13.2`, `VD8.A`, `VD7.K`, `R26.1` | Overdriven audio output |
| `AUDIO_OUT` | `R26.2`, `XS4.T` | Protected audio output to `OUT` jack |
| `NC` | `XS2.SW`, `XS4.SW`, `TP13.1`, `TP16.1`, `TP19.1`, `TP20.1`, `TP21.1`, `TP22.1`, `TP23.1`, `TP24.1`, `TP25.1`, `TP26.1`, `TP27.1`, `TP28.1`, `TP29.1`, `TP30.1`, `TP31.1`, `TP32.1`, `TP33.1`, `TP34.1`, `TP35.1`, `TP36.1`, `TP37.1`, `TP38.1`, `TP39.1`, `TP40.1`, `TP41.1`, `TP42.1` | Intentionally unconnected jack switches and prototyping pads |

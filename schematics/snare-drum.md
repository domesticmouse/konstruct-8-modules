# DIY EDU Snare Drum — Circuit Description

## Metadata

| Field | Value |
| --- | --- |
| **Module Title** | DIY EDU SNARE DRUM |
| **Source PDF** | `snare-drum.pdf` (local reference PDF, gitignored) |
| **Schematic File** | `EDUSNAR2.sch` |
| **Revision** | `v2.1` |
| **Date** | `2024-04-08` |
| **Author** | `mki x es` (Moritz Klein × Erica Synths) |
| **KiCad Version** | `KiCad E.D.A. eeschema 5.1.5` |
| **Sheet Size** | `A3` |
| **Power Supply** | `±12V` Eurorack 10-pin IDC header (`XP1`) |
| **Schematic Notes / Errata** | `VT2` (`BC548`) operates in reverse-breakdown avalanche noise mode with its collector explicitly left unconnected (`NC`). Film capacitors are specified for `C10`, `C11`, `C12`, `C13`, `C17`, `C19`, `C20`. |

---

## Overview & Signal Flow

The DIY EDU Snare Drum pairs a **tunable bridged-T drum-body resonator** (`DA3B`)—including an attack pitch-bend transient (`VT6`, `R2`) and extended decay feedback loop (`DA2A`, `R3`)—with an **analog avalanche white-noise generator** (`VT2`, `DA1A`) gated by a **single-transistor VCA** (`VT4`), shaped by a **2nd-order Sallen-Key high-pass filter** (`VT7`), and summed into an **inverting output mixer** (`DA1B`).

```mermaid
flowchart LR
    TRIG["TRIGG Jack (XS4)"] --> COMP["Trigger Comparator (DA3A)"]
    ACC["ACC Jack (XS1)"] --> ACCSW["Accent Switch (VT1)"]
    COMP --> TRIGBUF["Trigger Buffer (VT3)"]
    ACCSW --> TRIGBUF
    TRIGBUF -->|"Excitation (R19/R21)"| BODY["Bridged-T Body (DA3B)"]
    TRIGBUF -->|"Attack Env (VD8/R2/C18)"| PMOD["Pitch Mod & CV Buf (DA2B, VT6)"]
    TCV["TUNE CV Jack (XS2)"] --> PMOD
    PMOD --> BODY
    BODY <-->|"Decay Feedback (DA2A, R3)"| BODY
    NOISE["Avalanche Noise (VT2)"] --> NAMP["Noise Preamp (DA1A)"]
    NAMP --> NVCA["Noise VCA (VT4, VD7)"]
    TRIGBUF -->|"Snappy Env (VD5/C14)"| SENV["Snappy Env & CV Clamp (VT5, R5)"]
    SCV["SNAPPY CV Jack (XS3)"] --> SENV
    SENV --> NVCA
    NVCA --> HPF["Sallen-Key HPF (VT7)"]
    BODY -->|"R40 (100k)"| MIX["Output Mixer (DA1B)"]
    HPF -->|"R39 (10k)"| MIX
    MIX --> OUT["OUT Jack (XS5)"]
```

---

## Panel I/O, Controls & Test Points

### Jacks

| Ref | Label | Type | Direction | Tip | Sleeve | Switch (Normalling) |
| --- | --- | --- | --- | --- | --- | --- |
| `XS1` | `ACC` | 3.5mm mono switched | Input | `ACC_IN` | `GND` | `NC` (unconnected) |
| `XS2` | `TUNE CV` | 3.5mm mono switched | Input | `TUNE_CV_IN` | `GND` | `GND` (grounded when unpatched) |
| `XS3` | `SNAPPY CV` | 3.5mm mono switched | Input | `SNAPPY_CV_IN` | `GND` | `NC` (unconnected) |
| `XS4` | `TRIGG` | 3.5mm mono switched | Input | `TRIG_IN` | `GND` | `GND` (grounded when unpatched) |
| `XS5` | `OUT` | 3.5mm mono switched | Output | `AUDIO_OUT` | `GND` | `NC` (unconnected) |

### Controls

| Ref | Label | Value / Type | Wiring | Function |
| --- | --- | --- | --- | --- |
| `R1` | `TUNE` (`high`/`low`) | `B1k` Linear Potentiometer | `CW` (`high`) to `TUNE_NODE`; `CCW`+`W` (`low`) to `R25` (`470` to `GND`) | Sets base resonant pitch of the bridged-T body (`CW` = lower shunt resistance = higher pitch) |
| `R2` | `ATTACK` (`gentle`/`intense`) | `B5k` Linear Potentiometer | `CCW`+`W` (`gentle`) to `ATTACK_ENV`; `CW` (`intense`) to `R33` (`1k`) | Controls charging time constant of `C18` (`470nF`), varying the initial pitch transient |
| `R3` | `DECAY` (`long`/`short`) | `B250k` Linear Potentiometer | `CW`+`W` (`long`) to `DECAY_INV_IN` (`DA2A.2`); `CCW` (`short`) to `DECAY_FB_OUT` (`DA2A.1`), parallel with `R30` (`47k`) | Sets inverting feedback gain of `DA2A`, extending snare body decay (`CW` = longer) |
| `R4` | `TUNE CV LVL` | `B100k` Linear Potentiometer | `CW` to `XS2.T`; `CCW` to `GND`; `W` to `R36` (`1k`) | Attenuates external Tune CV before buffer `DA2B` |
| `R5` | `SNAPPY` | `A100k` Audio/Log Potentiometer | `CCW` to `SNAPPY_ENV`; `CW`+`W` to `NOISE_VCA_OUT` | Controls current through `VD7`/`VT4` to adjust snare wire noise level and decay |

### Test Points

| Ref | Silkscreen Label | Net | Signal Description |
| --- | --- | --- | --- |
| `TP1` | `A` | `TRIG_COMP_OUT` | Trigger comparator `DA3A` output (`±12V` square pulse) |
| `TP2` | `B` | `BODY_OUT` | Bridged-T body resonator `DA3B` output |
| `TP3` | `C` | `DECAY_FB_OUT` | Inverted decay feedback `DA2A` output |
| `TP4` | `D` | `NOISE_AMP_OUT` | Amplified white noise output from `DA1A` |

---

## Functional Circuit Blocks

### 1. Power Supply & Decoupling (`XP1`, `VD1`, `VD2`, `R9`, `R10`, `C2`–`C9`, `C21`, `C22`)
- **Connector**: 10-pin Eurorack header `XP1` (`+12V` pins 9–10, `GND` pins 3–8, `-12V` pins 1–2).
- **Protection & Filtering**: `1N5819` Schottky diodes (`VD1`, `VD2`) protect against reversed power, followed by `10Ω` resistors (`R9`, `R10`), `47µF / 16V` electrolytic reservoirs (`C6`, `C7`), entry ceramics (`C8`, `C9`), and local `0.1µF` decoupling capacitors (`C2`–`C5`, `C21`, `C22`) across `DA1C`, `DA2C`, and `DA3C` (pins 8 and 4).

### 2. Trigger Input & Accent Control (`XS4`, `XS1`, `DA3A`, `VT1`, `VT3`)
- **Trigger Comparator (`DA3A`)**: `XS4` (`R6` `100k` pull-down) feeds high-pass differentiator `C1` (`10nF`) / `R7` (`39k`), with `VD3` (`1N4148`) clamping negative transients. `DA3A` compares `TRIG_DIFF` (pin 3) against `~2.98V` at pin 2 (`R8` `33k` / `R11` `100k` divider from `+12V`).
- **Accent Switch (`XS1`, `VT1`, `VT3`)**: `DA3A.1` (`TP1`) drives `VT3` (`BC548` emitter follower) via `R13` (`100k`) / `R16` (`120k`). PNP `VT1` (`BC558`, `R12` `1k` input, `VD4` negative clamp) shunts `R14` (`22k`) to `GND` when `ACC` (`XS1`) is low/unpatched, reducing trigger amplitude. A positive `ACC` gate cuts off `VT1`, delivering full-amplitude trigger pulses at `VT3.E` (`TRIG_PULSE`).

### 3. Drum Body Resonator, Pitch Transient & Decay (`DA3B`, `DA2A`, `DA2B`, `VT6`, `R1`–`R4`, `C11`, `C13`, `C18`)
- **Bridged-T Resonator (`DA3B`)**: Uses `C11 = C13 = 33nF (Film)` and `R22` (`910k`) in the inverting loop, excited at `DA3B.5` via `R19` (`10k`) / `R21` (`1k`) (`÷11` divider). The shunt branch from `T_MID` to `GND` consists of `R24` (`330Ω`) + `R1` (`TUNE`, `B1k`) + `R25` (`470Ω`).
- **Decay Loop (`DA2A`)**: `BODY_OUT` (`DA3B.7`, `TP2`) is inverted by `DA2A` (`R28` `47k` input, `R30` `47k` || `R3` `B250k` feedback) and fed back to `T_MID` via `R23` (`470k`) to sustain the shell resonance.
- **Attack Transient & Tune CV (`VT6`, `DA2B`, `R2`, `R4`, `C18`)**: `VT3.E` charges `C18` (`470nF`) through `VD8`, `R33` (`1k`), and `R2` (`ATTACK`, `B5k`), creating a sharp pitch-up transient via `R32` (`27k`) into `VT6.B`. `VT6` (`BC548`) shunts `TUNE_NODE` directly to `GND`, momentarily raising the body pitch on attack. `TUNE CV` (`XS2`, attenuated by `R4` `B100k`) is buffered by `DA2B` (unity gain with `R34` `1k` feedback) and summed into `VT6.B` via `R31` (`47k`) for static or envelope-modulated pitch control.

### 4. White Noise Source, VCA & High-Pass Filter (`VT2`, `DA1A`, `VT4`, `VT5`, `VT7`, `R5`, `C10`, `C12`, `C14`–`C17`, `C19`, `C20`)
- **Avalanche Noise & Preamp (`VT2`, `DA1A`)**: `VT2` (`BC548`) has its emitter pulled to `+12V` through `R15` (`100k`), base grounded, and collector `NC`. Reverse emitter-base breakdown (`~7–9V`) generates wideband white noise, AC-coupled via `C10` (`1µF, Film`, `R17` `100k` bias) into non-inverting amplifier `DA1A` (`gain = 1 + R20/R18 = 1 + 1M/22k ≈ 46.5×`, `TP4`).
- **Snappy Envelope & CV Clamp (`VD5`, `C14`, `VT5`, `R5`)**: `TRIG_PULSE` charges `C14` (`470nF`) through `VD5`, discharging through `R29` (`22k`) into PNP `VT5` (`BC558`) and through `R5` (`SNAPPY`, `A100k`). `SNAPPY CV` (`XS3`, `R26` `1k`, `VD6` clamp) sets `VT5.B` to hold open a variable DC floor on `C14` (allowing sustained drone/gated noise textures).
- **Diode/Transistor Noise VCA (`VT4`, `VD7`)**: `DA1A.1` AC-couples via `C12` (`33nF, Film`) into `VT4.B` (biased from `+12V` via `R27` `1M`, emitter grounded). `VD7` (`1N4148`) conducts envelope current from `NOISE_VCA_OUT` into `VT4.C` (`C15` `2.2nF`, `C16` `2.2nF` to `GND`), modulating the AC signal amplitude across `VT4` with minimal CV thump.
- **Sallen-Key High-Pass Filter (`VT7`, `C17`, `C19`, `R35`, `R37`, `C20`)**: Equal-capacitor, unequal-resistor 2nd-order Sallen-Key HPF (`C17 = C19 = 1nF, Film`, `R35 = 22k` feedback, `R37 = 100k` shunt to `GND`, buffered by `VT7` emitter follower with `R38` `22k` to `-12V`; `f_c ≈ 3.40 kHz`, `Q = 0.5·√(100k/22k) ≈ 1.07`, damping ratio `ζ ≈ 0.47`) strips low-frequency thump and leaves crisp high-frequency snare wire hiss, coupled out via `C20` (`10nF, Film`).

### 5. Output Mixer (`DA1B`, `R39`–`R42`, `XS5`)
- **Inverting Summing Stage (`DA1B`)**: Sums `NOISE_OUT` through `R39` (`10k`, gain `R41/R39 = 33k/10k = -3.3×`) and `BODY_OUT` through `R40` (`100k`, gain `33k/100k = -0.33×`), balancing the higher-amplitude (low-impedance op-amp) body signal with the lower-level high-pass-filtered noise burst.
- **Output (`R42`, `XS5`)**: `1k` output protection resistor `R42` drives the `OUT` jack `XS5`.

---

## Bill of Materials (BOM)

| Ref | Value / Part | Category / Spec | Block | Notes |
| --- | --- | --- | --- | --- |
| `C1` | `10nF` | Capacitor | Trigger | Trigger differentiator |
| `C2` | `0.1uF` | Capacitor, Ceramic | Power | `DA1C` `+12V` decoupling |
| `C3` | `0.1uF` | Capacitor, Ceramic | Power | `DA1C` `-12V` decoupling |
| `C4` | `0.1uF` | Capacitor, Ceramic | Power | `DA2C` `+12V` decoupling |
| `C5` | `0.1uF` | Capacitor, Ceramic | Power | `DA2C` `-12V` decoupling |
| `C6` | `47uFx16V` | Capacitor, Electrolytic | Power | `+12V` bulk reservoir |
| `C7` | `47uFx16V` | Capacitor, Electrolytic | Power | `-12V` bulk reservoir |
| `C8` | `0.1uF` | Capacitor, Ceramic | Power | `+12V` entry decoupling |
| `C9` | `0.1uF` | Capacitor, Ceramic | Power | `-12V` entry decoupling |
| `C10` | `1uF, Film` | Capacitor, Film | Noise | Avalanche noise AC coupling |
| `C11` | `33nF, Film` | Capacitor, Film | Body Resonator | Bridged-T tank capacitor |
| `C12` | `33nF, Film` | Capacitor, Film | Noise VCA | Preamp to `VT4.B` AC coupling |
| `C13` | `33nF, Film` | Capacitor, Film | Body Resonator | Bridged-T tank capacitor |
| `C14` | `470nF` | Capacitor | Snappy Envelope | Noise envelope timing capacitor |
| `C15` | `2.2nF` | Capacitor | Noise VCA | VCA collector HF bypass |
| `C16` | `2.2nF` | Capacitor | Noise VCA | VCA output HF bypass |
| `C17` | `1nF, Film` | Capacitor, Film | Noise HPF | Sallen-Key HPF input capacitor |
| `C18` | `470nF` | Capacitor | Attack Envelope | Pitch transient timing capacitor |
| `C19` | `1nF, Film` | Capacitor, Film | Noise HPF | Sallen-Key HPF second stage capacitor |
| `C20` | `10nF, Film` | Capacitor, Film | Noise HPF | HPF output DC blocking |
| `C21` | `0.1uF` | Capacitor, Ceramic | Power | `DA3C` `+12V` decoupling |
| `C22` | `0.1uF` | Capacitor, Ceramic | Power | `DA3C` `-12V` decoupling |
| `DA1` | `TL072` | IC, Dual JFET Op-Amp | Noise / Mixer | `DA1A` noise amp, `DA1B` output mixer, `DA1C` power |
| `DA2` | `TL072` | IC, Dual JFET Op-Amp | Decay / Tune CV | `DA2A` decay inv, `DA2B` CV buffer, `DA2C` power |
| `DA3` | `TL072` | IC, Dual JFET Op-Amp | Trigger / Body | `DA3A` comparator, `DA3B` resonator, `DA3C` power |
| `R1` | `B1k` | Potentiometer, Linear | Body Resonator | `TUNE` (`high`/`low`) |
| `R2` | `B5k` | Potentiometer, Linear | Attack Envelope | `ATTACK` (`gentle`/`intense`) |
| `R3` | `B250k` | Potentiometer, Linear | Decay | `DECAY` (`long`/`short`) |
| `R4` | `B100k` | Potentiometer, Linear | Tune CV | `TUNE CV LVL` attenuator |
| `R5` | `A100k` | Potentiometer, Audio/Log | Noise VCA | `SNAPPY` level & decay |
| `R6` | `100k` | Resistor | Trigger | `TRIGG` input pull-down |
| `R7` | `39k` | Resistor | Trigger | Differentiator load |
| `R8` | `33k` | Resistor | Trigger | Comparator threshold bottom leg |
| `R9` | `10` | Resistor | Power | `+12V` series filter |
| `R10` | `10` | Resistor | Power | `-12V` series filter |
| `R11` | `100k` | Resistor | Trigger | Comparator threshold top leg |
| `R12` | `1k` | Resistor | Accent | `ACC` input protection |
| `R13` | `100k` | Resistor | Trigger | Comparator output to `VT3.B` |
| `R14` | `22k` | Resistor | Accent | `VT1` shunt resistor |
| `R15` | `100k` | Resistor | Noise | Avalanche breakdown current limit |
| `R16` | `120k` | Resistor | Trigger | `VT3.B` pull-down |
| `R17` | `100k` | Resistor | Noise | `DA1A.3` ground reference |
| `R18` | `22k` | Resistor | Noise | `DA1A` inverting gain bottom resistor |
| `R19` | `10k` | Resistor | Body Resonator | Trigger impulse series divider |
| `R20` | `1M` | Resistor | Noise | `DA1A` feedback resistor |
| `R21` | `1k` | Resistor | Body Resonator | Trigger impulse shunt divider |
| `R22` | `910k` | Resistor | Body Resonator | Bridged-T feedback resistor |
| `R23` | `470k` | Resistor | Decay | Decay feedback injection to `T_MID` |
| `R24` | `330` | Resistor | Body Resonator | Bridged-T upper shunt resistor |
| `R25` | `470` | Resistor | Body Resonator | Bridged-T lower shunt limit |
| `R26` | `1k` | Resistor | Snappy CV | `SNAPPY CV` input protection |
| `R27` | `1M` | Resistor | Noise VCA | `VT4.B` base bias from `+12V` |
| `R28` | `47k` | Resistor | Decay | `DA2A` inverting input resistor |
| `R29` | `22k` | Resistor | Snappy Envelope | `C14` discharge to `VT5.E` |
| `R30` | `47k` | Resistor | Decay | `DA2A` minimum feedback resistor |
| `R31` | `47k` | Resistor | Pitch Mod | Tune CV sum to `VT6.B` |
| `R32` | `27k` | Resistor | Attack Envelope | Attack envelope sum to `VT6.B` |
| `R33` | `1k` | Resistor | Attack Envelope | Minimum attack charge resistor |
| `R34` | `1k` | Resistor | Tune CV | `DA2B` unity feedback resistor |
| `R35` | `22k` | Resistor | Noise HPF | Sallen-Key HPF feedback resistor |
| `R36` | `1k` | Resistor | Tune CV | `TUNE CV` wiper to `DA2B.5` |
| `R37` | `100k` | Resistor | Noise HPF | Sallen-Key HPF base bias to `GND` |
| `R38` | `22k` | Resistor | Noise HPF | `VT7` emitter bias to `-12V` |
| `R39` | `10k` | Resistor | Mixer | Noise channel summing resistor |
| `R40` | `100k` | Resistor | Mixer | Body channel summing resistor |
| `R41` | `33k` | Resistor | Mixer | `DA1B` feedback resistor |
| `R42` | `1k` | Resistor | Output | Output protection resistor |
| `TP1` | `TP1 (A)` | Test Point | Trigger | Comparator output |
| `TP2` | `TP2 (B)` | Test Point | Body Resonator | Bridged-T body output |
| `TP3` | `TP3 (C)` | Test Point | Decay | Decay feedback output |
| `TP4` | `TP4 (D)` | Test Point | Noise | Amplified white noise output |
| `VD1` | `1N5819` | Diode, Schottky | Power | `+12V` reverse-polarity protection |
| `VD2` | `1N5819` | Diode, Schottky | Power | `-12V` reverse-polarity protection |
| `VD3` | `1N4148` | Diode, Switching | Trigger | Differentiator negative clamp |
| `VD4` | `1N4148` | Diode, Switching | Accent | `ACC` negative voltage clamp |
| `VD5` | `1N4148` | Diode, Switching | Snappy Envelope | `C14` charging diode |
| `VD6` | `1N4148` | Diode, Switching | Snappy CV | `SNAPPY CV` negative clamp |
| `VD7` | `1N4148` | Diode, Switching | Noise VCA | VCA current-steering diode |
| `VD8` | `1N4148` | Diode, Switching | Attack Envelope | `C18` charging diode |
| `VT1` | `BC558` | Transistor, PNP | Accent | Accent shunt switch |
| `VT2` | `BC548` | Transistor, NPN | Noise | Reverse-biased avalanche noise diode (`C` NC) |
| `VT3` | `BC548` | Transistor, NPN | Trigger | Accented trigger emitter follower |
| `VT4` | `BC548` | Transistor, NPN | Noise VCA | Noise VCA shunt transistor |
| `VT5` | `BC558` | Transistor, PNP | Snappy Envelope | Snappy CV floor clamp |
| `VT6` | `BC548` | Transistor, NPN | Pitch Mod | Body pitch-bend shunt transistor |
| `VT7` | `BC548` | Transistor, NPN | Noise HPF | Sallen-Key HPF emitter follower |
| `XP1` | `2x5 Eurorack Power` | Connector, 10-pin IDC | Power | `+12V` (9–10), `GND` (3–8), `-12V` (1–2) |
| `XS1` | `ACC` | Jack, 3.5mm Mono Switched | Panel I/O | Accent input |
| `XS2` | `TUNE CV` | Jack, 3.5mm Mono Switched | Panel I/O | Tune CV input |
| `XS3` | `SNAPPY CV` | Jack, 3.5mm Mono Switched | Panel I/O | Snappy CV input |
| `XS4` | `TRIGG` | Jack, 3.5mm Mono Switched | Panel I/O | Trigger input |
| `XS5` | `OUT` | Jack, 3.5mm Mono Switched | Panel I/O | Audio output |

---

## Pin-to-Pin Netlist

**Pin Naming Convention**:
- Symmetric 2-pin passives (`R*`, non-polarized `C*`): `.1`, `.2`
- Polarized electrolytic capacitors (`C6`, `C7`): `.+`, `.-`
- Diodes (`VD*`): `.A` (anode), `.K` (cathode)
- BJTs (`VT*`): `.B` (base), `.C` (collector), `.E` (emitter)
- Op-amps (`DA1`–`DA3` `TL072`): IC pins `.1`–`.8`
- Potentiometers (`R1`–`R5`): `.CCW`, `.W` (wiper), `.CW`
- Jacks (`XS*`): `.T` (tip), `.S` (sleeve), `.SW` (normalled switch)
- Eurorack power header (`XP1`): `.1`–`.10`
- Test points (`TP*`): `.1`

| Net | Connected Pins | Description |
| --- | --- | --- |
| `PWR_IN_POS` | `XP1.9`, `XP1.10`, `VD1.A` | Unprotected `+12V` power header input |
| `PWR_PROT_POS` | `VD1.K`, `R9.1` | Post-Schottky `+12V` rail |
| `+12V` | `R9.2`, `C6.+`, `C8.1`, `C2.1`, `C4.1`, `C21.1`, `DA1.8`, `DA2.8`, `DA3.8`, `R15.1`, `R27.1`, `VT7.C`, `R11.2`, `VT3.C` | Filtered `+12V` supply rail |
| `PWR_IN_NEG` | `XP1.1`, `XP1.2`, `VD2.K` | Unprotected `-12V` power header input |
| `PWR_PROT_NEG` | `VD2.A`, `R10.1` | Post-Schottky `-12V` rail |
| `-12V` | `R10.2`, `C7.-`, `C9.1`, `C3.1`, `C5.1`, `C22.1`, `DA1.4`, `DA2.4`, `DA3.4`, `R38.2` | Filtered `-12V` supply rail |
| `GND` | `XP1.3`, `XP1.4`, `XP1.5`, `XP1.6`, `XP1.7`, `XP1.8`, `C6.-`, `C7.+`, `C8.2`, `C9.2`, `C2.2`, `C3.2`, `C4.2`, `C5.2`, `C21.2`, `C22.2`, `VT2.B`, `R17.2`, `R18.2`, `VT4.E`, `C15.2`, `C14.2`, `XS3.S`, `VD6.A`, `VT5.C`, `C16.2`, `R37.2`, `XS4.S`, `XS4.SW`, `R6.2`, `R7.2`, `VD3.A`, `R8.1`, `XS1.S`, `VD4.A`, `VT1.C`, `R16.2`, `R21.2`, `R25.2`, `VT6.E`, `C18.2`, `DA2.3`, `XS2.S`, `XS2.SW`, `R4.CCW`, `DA1.5`, `XS5.S` | Ground reference |
| `TRIG_IN` | `XS4.T`, `R6.1`, `C1.1` | Trigger jack input |
| `TRIG_DIFF` | `C1.2`, `R7.1`, `VD3.K`, `DA3.3` | Differentiated trigger pulse to `DA3A` `+` |
| `TRIG_THRESH` | `R8.2`, `R11.1`, `DA3.2` | Comparator threshold (`~2.98V`) |
| `TRIG_COMP_OUT` | `DA3.1`, `TP1.1`, `R13.1` | Trigger comparator output (`TP1`) |
| `ACC_IN` | `XS1.T`, `R12.1` | Accent jack input |
| `ACC_BASE` | `R12.2`, `VD4.K`, `VT1.B` | Clamped accent base drive |
| `ACC_EMIT` | `VT1.E`, `R14.2` | Accent shunt emitter node |
| `TRIG_LEVEL` | `R13.2`, `R14.1`, `R16.1`, `VT3.B` | Accent-scaled trigger base voltage |
| `TRIG_PULSE` | `VT3.E`, `VD5.A`, `R19.1`, `VD8.A` | Buffered trigger pulse |
| `NOISE_RAW` | `R15.2`, `VT2.E`, `C10.1` | Avalanche white noise node |
| `NOISE_IN` | `C10.2`, `R17.1`, `DA1.3` | AC-coupled noise to `DA1A` `+` |
| `NOISE_FB` | `R18.1`, `R20.1`, `DA1.2` | `DA1A` inverting gain node |
| `NOISE_AMP_OUT` | `DA1.1`, `R20.2`, `TP4.1`, `C12.1` | Amplified noise output (`TP4`) |
| `NOISE_VCA_BASE` | `C12.2`, `R27.2`, `VT4.B` | Biased noise signal at `VT4.B` |
| `NOISE_VCA_COL` | `VT4.C`, `C15.1`, `VD7.K` | `VT4` VCA collector node |
| `SNAPPY_ENV` | `VD5.K`, `C14.1`, `R29.1`, `R5.CCW` | Snappy envelope capacitor node |
| `SNAPPY_EMIT` | `R29.2`, `VT5.E` | Snappy envelope discharge emitter |
| `SNAPPY_CV_IN` | `XS3.T`, `R26.1` | Snappy CV jack input |
| `SNAPPY_CV_BASE` | `R26.2`, `VD6.K`, `VT5.B` | Clamped Snappy CV base voltage |
| `NOISE_VCA_OUT` | `R5.CW`, `R5.W`, `C16.1`, `VD7.A`, `C17.1` | Gated noise output to HPF |
| `HP_MID` | `C17.2`, `C19.1`, `R35.1` | Sallen-Key HPF intermediate node |
| `HP_BASE` | `C19.2`, `R37.1`, `VT7.B` | Sallen-Key HPF `VT7` base |
| `HP_EMIT` | `VT7.E`, `R35.2`, `R38.1`, `C20.1` | Sallen-Key HPF emitter output |
| `NOISE_OUT` | `C20.2`, `R39.1` | AC-coupled HPF noise to mixer |
| `BODY_TRIG_IN` | `R19.2`, `R21.1`, `DA3.5` | Scaled trigger impulse to `DA3B` `+` |
| `BODY_INV_IN` | `DA3.6`, `C11.1`, `R22.1` | Bridged-T inverting summing node |
| `T_MID` | `C11.2`, `C13.1`, `R23.2`, `R24.1` | Bridged-T center shunt node |
| `TUNE_NODE` | `R24.2`, `R1.CW`, `VT6.C` | Tune pot top and pitch shunt collector |
| `TUNE_BOT` | `R1.CCW`, `R1.W`, `R25.1` | Tune pot bottom series node |
| `BODY_OUT` | `DA3.7`, `R22.2`, `C13.2`, `R28.1`, `TP2.1`, `R40.2` | Body resonator output (`TP2`) |
| `DECAY_INV_IN` | `R28.2`, `R30.1`, `R3.CW`, `R3.W`, `DA2.2` | Decay inverter summing node |
| `DECAY_FB_OUT` | `DA2.1`, `R30.2`, `R3.CCW`, `TP3.1`, `R23.1` | Decay feedback output (`TP3`) |
| `TUNE_CV_IN` | `XS2.T`, `R4.CW` | Tune CV jack input |
| `TUNE_CV_WIPER` | `R4.W`, `R36.1` | Attenuated Tune CV wiper |
| `TUNE_CV_BUF_IN` | `R36.2`, `DA2.5` | `DA2B` buffer non-inverting input |
| `TUNE_CV_BUF_INV` | `DA2.6`, `R34.2` | `DA2B` unity feedback input |
| `TUNE_CV_BUF_OUT` | `DA2.7`, `R34.1`, `R31.2` | Buffered Tune CV output |
| `ATTACK_CHG` | `VD8.K`, `R33.2` | Attack diode to `R33` |
| `ATTACK_POT_CW` | `R33.1`, `R2.CW` | Attack pot `CW` terminal |
| `ATTACK_ENV` | `R2.CCW`, `R2.W`, `C18.1`, `R32.2` | Attack envelope capacitor node |
| `VT6_BASE` | `R31.1`, `R32.1`, `VT6.B` | Summed pitch modulation base |
| `MIX_SUM` | `R39.2`, `R40.1`, `R41.1`, `DA1.6` | Output mixer summing junction |
| `MIX_OUT` | `DA1.7`, `R41.2`, `R42.1` | Output mixer op-amp output |
| `AUDIO_OUT` | `R42.2`, `XS5.T` | Protected audio output to `OUT` jack |
| `NC` | `VT2.C`, `XS1.SW`, `XS3.SW`, `XS5.SW` | Intentionally unconnected avalanche collector and jack switches |

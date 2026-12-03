# DIY EDU Hi-Hat — Circuit Description

## Metadata

| Field | Value |
| --- | --- |
| **Module Title** | HI-HAT |
| **Source PDF** | `hi-hat.pdf` (local reference PDF, gitignored) |
| **Schematic File** | `EDUHHAT2.sch` |
| **Revision** | `v2.1` |
| **Date** | `2023-12-04` |
| **Author** | `mki x es` (Moritz Klein × Erica Synths) |
| **KiCad Version** | `KiCad E.D.A. eeschema 5.1.5` |
| **Sheet Size** | `A3` |
| **Power Supply** | `±12V` Eurorack 10-pin IDC header (`XP1`) |
| **Schematic Notes / Errata** | `* R2 — Value change to B10k. Ignore Silkscreen that says B100k !!!` (`TUNE CV LVL` potentiometer must be `B10k`, not `B100k`). |

---

## Overview & Signal Flow

The DIY EDU Hi-Hat generates classic metallic percussion using a **six-oscillator CMOS square-wave cluster** (`DD1A`–`DD1F`, `CD40106BE`) whose pitch is globally modulated by varying its `VDD` supply voltage via `DA1B` and `VT1`. The summed metallic spectrum is shaped by an **active bandpass filter** (`DA1A`), amplitude-gated through a **single-transistor VCA** (`VT2`, `VD6`) driven by an **accented decay envelope** (`DA2B`, `VT3`–`VT6`), and finalized through a **2nd-order Sallen-Key high-pass filter** (`DA2A`).

```mermaid
flowchart LR
    TUNE["TUNE Pot (R1)"] --> DIFF["Tune Diff Amp (DA1B)"]
    TCV["TUNE CV Jack (XS2) & LVL (R2)"] --> DIFF
    DIFF -->|"VD1, VT1"| VDD["Variable DD1 VDD"]
    VDD --> OSC["6x CD40106BE Oscs (DD1A-DD1F)"]
    OSC -->|"Summed (R12-R17, R20)"| BPF["Active Bandpass Filter (DA1A, R3)"]
    BPF --> VCA["Transistor VCA (VT2, VD6)"]
    TRIG["TRIGG Jack (XS4)"] --> COMP["Trigger Comparator (DA2B)"]
    ACC["ACC Jack (XS1)"] --> ACCSW["Accent Switch (VT3)"]
    COMP --> ENV["Envelope Generator (VT4, C22, R4)"]
    ACCSW --> ENV
    DCV["DECAY CV Jack (XS3)"] --> DCVCLAMP["Decay CV Clamp (VT5)"]
    DCVCLAMP --> ENV
    ENV -->|"Buffer (VT6, R42)"| VCA
    VCA --> HPF["Sallen-Key HPF (DA2A)"]
    HPF --> OUT["OUT Jack (XS5)"]
```

---

## Panel I/O, Controls & Test Points

### Jacks

| Ref | Label | Type | Direction | Tip | Sleeve | Switch (Normalling) |
| --- | --- | --- | --- | --- | --- | --- |
| `XS1` | `ACC` | 3.5mm mono switched | Input | `ACC_IN` | `GND` | `NC` (unconnected) |
| `XS2` | `TUNE CV` | 3.5mm mono switched | Input | `TUNE_CV_IN` | `GND` | `GND` (grounded when unpatched) |
| `XS3` | `DECAY CV` | 3.5mm mono switched | Input | `DECAY_CV_IN` | `GND` | `GND` (grounded when unpatched) |
| `XS4` | `TRIGG` | 3.5mm mono switched | Input | `TRIG_IN` | `GND` | `GND` (grounded when unpatched) |
| `XS5` | `OUT` | 3.5mm mono switched | Output | `AUDIO_OUT` | `GND` | `NC` (unconnected) |

### Controls

| Ref | Label | Value / Type | Wiring | Function |
| --- | --- | --- | --- | --- |
| `R1` | `TUNE` | `B100k` Linear Potentiometer | `CCW` to `+12V`; `CW` to `GND`; `W` to `R19` (`100k`) | Adjusts `DD1` supply voltage via `DA1B`/`VT1`; turning CW lowers `VDD`, increasing oscillator frequencies |
| `R2` | `TUNE CV LVL` | `B10k *` Linear Potentiometer *(silkscreen says B100k)* | `CW` to `XS2.T`; `CCW` to `GND`; `W` to `R18` (`100k`) | Attenuates external Tune CV sent to `DA1B` inverting input |
| `R3` | `TONE` | `B10k` Linear Potentiometer | `CW` to `BP_MID` (`C9`/`C11`); `CCW`+`W` to `R29` (`4.7k` to `GND`) | Tunes the bridged-T/multiple-feedback bandpass filter center frequency |
| `R4` | `DECAY` | `B250k` Linear Potentiometer | `CCW` to `ENV_CAP` (`C22`); `CW`+`W` to `R41` (`10k`) | Sets discharge rate of envelope capacitor `C22` (closed-hat to open-hat decay) |

### Test Points

| Ref | Silkscreen Label | Net | Signal Description |
| --- | --- | --- | --- |
| `TP1` | `A` | `TRIG_COMP_OUT` | Trigger comparator `DA2B` output (`±12V` square pulse) |
| `TP2` | `B` | `BP_OUT` | Bandpass-filtered metallic oscillator mix (`DA1A` output) |
| `TP3` | `C` | `VCA_OUT` | Amplitude-modulated hi-hat signal entering the output HPF |

---

## Functional Circuit Blocks

### 1. Power Supply & Decoupling (`XP1`, `VD2`, `VD3`, `R27`, `R28`, `C12`–`C15`, `C17`–`C20`)
- **Connector**: 10-pin Eurorack header `XP1` (`+12V` pins 9–10, `GND` pins 3–8, `-12V` pins 1–2).
- **Protection & Filtering**: Reverse-polarity `1N5819` Schottky diodes (`VD2`, `VD3`), `10Ω` series resistors (`R27`, `R28`), `47µF / 16V` electrolytic reservoirs (`C12`, `C13`), and `0.1µF` ceramic decoupling caps (`C14`, `C15` at entry; `C17`–`C20` at `DA1C` and `DA2C` pins 8 and 4).

### 2. Voltage-Controlled Metallic Oscillator Bank (`R1`, `R2`, `DA1B`, `VD1`, `VT1`, `DD1A`–`DD1G`, `C1`–`C8`, `R5`–`R20`, `R21`–`R23`)
- **Variable `VDD` Tuning (`DA1B`, `VT1`)**: `DA1B` is configured as a unity-gain differential amplifier (`R18`=`R19`=`R21`=`R22`=`100k`) computing `V(TUNE_WIPER) − V(TUNE_CV_WIPER)`. With `R1` wired `+12V` (`CCW`) to `GND` (`CW`), turning `TUNE` CW lowers `DA1B.7` (or positive `TUNE CV` subtracts from it). `VD1` (`1N4148`) isolates negative op-amp swings, and a `100k`/`39k` divider (`R23`/`R11`) from `+12V` sets a minimum bias floor (`~3.37V`) at `VT1.B` so `DD1` never drops below its minimum operating voltage (`~2.7V` at `DD1.14`, decoupled by `C8` `0.1µF`).
- **6× Relaxation Oscillators (`DD1A`–`DD1F`)**: Each Schmitt-trigger inverter in the `CD40106BE` oscillates with `C1`–`C6` (`0.1µF`) and an individual timing resistor (`R5` `47k` → `261 Hz`, `R6` `51k` → `240 Hz`, `R7` `56k` → `219 Hz`, `R8` `68k` → `180 Hz`, `R9` `82k` → `150 Hz`, `R10` `100k` → `123 Hz`). Because CMOS Schmitt-trigger thresholds scale with `VDD` while output swing changes nonlinearly relative to input threshold hysteresis and transistor on-resistance, lowering `VDD` speeds up oscillation, raising the entire inharmonic cluster in pitch.
- **Passive Summing (`R12`–`R17`, `R20`)**: The six square waves are passively mixed through `100k` resistors (`R12`–`R17`) across `680Ω` load `R20` (`OSC_MIX`).

### 3. Active Bandpass Filter (`DA1A`, `C7`, `R24`, `C9`, `C11`, `R26`, `R3`, `R29`)
- **Topology**: Multiple-feedback bandpass filter around `DA1A`. Input passes through `C7` (`100pF`) and `R24` (`100k`). Feedback uses `R26` (`820k`) in parallel with a `C9`/`C11` (`330pF` + `330pF`) capacitive tee shunted to `GND` via `R3` (`TONE`, `B10k`) + `R29` (`4.7k`). Turning `TONE` CW reduces the shunt resistance to `GND`, shifting the resonant bandpass peak upward for crisper, brighter cymbal overtones (`TP2`).

### 4. Trigger, Accent & Decay Envelope (`XS4`, `XS1`, `XS3`, `DA2B`, `VT3`, `VT4`, `VT5`, `VT6`, `C10`, `C22`, `R4`)
- **Trigger & Accent (`DA2B`, `VT3`, `VT4`)**: `XS4` (`R25` `100k`) is differentiated (`C10` `10nF`, `R30` `39k`, `VD4` clamp) and compared against `~2.98V` (`R31` `33k` / `R32` `100k`) by `DA2B` (`TP1`). `DA2B.7` drives `VT4` (`BC548`) via `R35` (`100k`) / `R38` (`120k`), with PNP `VT3` (`BC558`, `XS1` `ACC`, `R34` `1k`, `VD5` clamp) shunting `R37` (`22k`) to `GND` when unaccented.
- **Envelope Charging & Decay CV (`VT4`, `VD8`, `C22`, `R4`, `VT5`, `VT6`)**: `VT4.E` charges `C22` (`470nF`) via `VD8` (`1N4148`). `C22` discharges slowly through `R40` (`470k`) to `GND` and through `R4` (`DECAY`, `B250k`) + `R41` (`10k`) into the emitter of PNP `VT5` (`BC558`). When `DECAY CV` (`XS3`, `R39` `1k`, `VD7` clamp) is `0V`/unpatched, `VT5` clamps its emitter near `0.6V`, giving fast discharge (closed hat); applying positive `DECAY CV` raises `VT5.E` or cuts off `VT5`, leaving only `R40` (`470k`) to sustain an open hi-hat decay. `VT6` (`BC548`) buffers `C22` to drive the VCA through `R42` (`33k`).

### 5. Transistor VCA & Sallen-Key High-Pass Output (`VT2`, `VD6`, `C16`, `C21`, `DA2A`, `C23`, `C24`, `R43`–`R47`, `XS5`)
- **Single-Transistor VCA (`VT2`, `VD6`)**: `BP_OUT` (`TP2`) AC-couples via `C16` (`1µF`) to `VT2.B` (biased from `+12V` through `R33` `1M`, emitter degenerated by `R36` `100Ω`). `VT6.E` pushes envelope current through `R42` (`33k`) and `VD6` (`1N4148`) into `VT2.C` (`C21` `2.2nF` to `GND`). As envelope current rises, `VT2` modulates the collector node impedance/current, gating the metallic audio signal at `VCA_OUT` (`TP3`) with minimal CV thump.
- **Sallen-Key High-Pass Filter (`DA2A`, `XS5`)**: Non-inverting 2nd-order Sallen-Key HPF (`C23 = C24 = 1nF`, `R44 = R46 = 47k`, `f_c = 1 / (2π × 47kΩ × 1nF) ≈ 3.39 kHz`) with `DA2A` gain set to `1 + R45/R43 = 1 + 100k/100k = 2×` (`Q = 1 / (3 - A) = 1.0`, slight resonant peak for crisp sizzle). `R47` (`1k`) protects the `OUT` jack `XS5`.

---

## Bill of Materials (BOM)

| Ref | Value / Part | Category / Spec | Block | Notes |
| --- | --- | --- | --- | --- |
| `C1` | `0.1uF` | Capacitor | Oscillator 1 | `DD1A` timing cap (`261 Hz`) |
| `C2` | `0.1uF` | Capacitor | Oscillator 2 | `DD1B` timing cap (`240 Hz`) |
| `C3` | `0.1uF` | Capacitor | Oscillator 3 | `DD1C` timing cap (`219 Hz`) |
| `C4` | `0.1uF` | Capacitor | Oscillator 4 | `DD1D` timing cap (`180 Hz`) |
| `C5` | `0.1uF` | Capacitor | Oscillator 5 | `DD1E` timing cap (`150 Hz`) |
| `C6` | `0.1uF` | Capacitor | Oscillator 6 | `DD1F` timing cap (`123 Hz`) |
| `C7` | `100pF` | Capacitor | Bandpass Filter | Coupling from `OSC_MIX` |
| `C8` | `0.1uF` | Capacitor, Ceramic | Oscillator Power | Variable `DD1_VDD` decoupling |
| `C9` | `330pF` | Capacitor | Bandpass Filter | Bridged-T BP capacitor |
| `C10` | `10nF` | Capacitor | Trigger | Trigger differentiator |
| `C11` | `330pF` | Capacitor | Bandpass Filter | Bridged-T BP capacitor |
| `C12` | `47uFx16V` | Capacitor, Electrolytic | Power | `+12V` bulk reservoir |
| `C13` | `47uFx16V` | Capacitor, Electrolytic | Power | `-12V` bulk reservoir |
| `C14` | `0.1uF` | Capacitor, Ceramic | Power | `+12V` entry decoupling |
| `C15` | `0.1uF` | Capacitor, Ceramic | Power | `-12V` entry decoupling |
| `C16` | `1uF` | Capacitor | VCA | `BP_OUT` AC coupling to `VT2.B` |
| `C17` | `0.1uF` | Capacitor, Ceramic | Power | `DA1C` `+12V` decoupling |
| `C18` | `0.1uF` | Capacitor, Ceramic | Power | `DA1C` `-12V` decoupling |
| `C19` | `0.1uF` | Capacitor, Ceramic | Power | `DA2C` `+12V` decoupling |
| `C20` | `0.1uF` | Capacitor, Ceramic | Power | `DA2C` `-12V` decoupling |
| `C21` | `2.2nF` | Capacitor | VCA | `VT2.C` HF bypass |
| `C22` | `470nF` | Capacitor | Envelope | Decay timing capacitor |
| `C23` | `1nF` | Capacitor | Output HPF | Sallen-Key HPF capacitor |
| `C24` | `1nF` | Capacitor | Output HPF | Sallen-Key HPF capacitor |
| `DA1` | `TL072` | IC, Dual JFET Op-Amp | Bandpass / Tune | `DA1A` BP filter, `DA1B` diff amp, `DA1C` power |
| `DA2` | `TL072` | IC, Dual JFET Op-Amp | Trigger / HPF | `DA2A` Sallen-Key HPF, `DA2B` comparator, `DA2C` power |
| `DD1` | `CD40106BE` | IC, Hex Schmitt Inverter | Oscillator Bank | `DD1A`–`DD1F` oscillators, `DD1G` power (14/7) |
| `R1` | `B100k` | Potentiometer, Linear | Tune | `TUNE` panel control |
| `R2` | `B10k *` | Potentiometer, Linear | Tune CV | `TUNE CV LVL` *(Value changed from B100k)* |
| `R3` | `B10k` | Potentiometer, Linear | Bandpass Filter | `TONE` panel control |
| `R4` | `B250k` | Potentiometer, Linear | Envelope | `DECAY` panel control |
| `R5` | `47k` | Resistor | Oscillator 1 | `261 Hz` timing resistor |
| `R6` | `51k` | Resistor | Oscillator 2 | `240 Hz` timing resistor |
| `R7` | `56k` | Resistor | Oscillator 3 | `219 Hz` timing resistor |
| `R8` | `68k` | Resistor | Oscillator 4 | `180 Hz` timing resistor |
| `R9` | `82k` | Resistor | Oscillator 5 | `150 Hz` timing resistor |
| `R10` | `100k` | Resistor | Oscillator 6 | `123 Hz` timing resistor |
| `R11` | `39k` | Resistor | Tune | Minimum `VDD_CTRL` divider bottom leg |
| `R12` | `100k` | Resistor | Oscillator Mix | `DD1A` mixing resistor |
| `R13` | `100k` | Resistor | Oscillator Mix | `DD1B` mixing resistor |
| `R14` | `100k` | Resistor | Oscillator Mix | `DD1C` mixing resistor |
| `R15` | `100k` | Resistor | Oscillator Mix | `DD1D` mixing resistor |
| `R16` | `100k` | Resistor | Oscillator Mix | `DD1E` mixing resistor |
| `R17` | `100k` | Resistor | Oscillator Mix | `DD1F` mixing resistor |
| `R18` | `100k` | Resistor | Tune | `DA1B` inverting input resistor |
| `R19` | `100k` | Resistor | Tune | `DA1B` non-inverting input resistor |
| `R20` | `680` | Resistor | Oscillator Mix | Summing node ground load |
| `R21` | `100k` | Resistor | Tune | `DA1B` non-inverting ground resistor |
| `R22` | `100k` | Resistor | Tune | `DA1B` feedback resistor |
| `R23` | `100k` | Resistor | Tune | Minimum `VDD_CTRL` divider top leg |
| `R24` | `100k` | Resistor | Bandpass Filter | `DA1A` input resistor |
| `R25` | `100k` | Resistor | Trigger | `TRIGG` input pull-down |
| `R26` | `820k` | Resistor | Bandpass Filter | `DA1A` feedback resistor |
| `R27` | `10` | Resistor | Power | `+12V` series filter |
| `R28` | `10` | Resistor | Power | `-12V` series filter |
| `R29` | `4.7k` | Resistor | Bandpass Filter | Minimum `TONE` shunt resistor |
| `R30` | `39k` | Resistor | Trigger | Differentiator load |
| `R31` | `33k` | Resistor | Trigger | Comparator threshold bottom leg |
| `R32` | `100k` | Resistor | Trigger | Comparator threshold top leg |
| `R33` | `1M` | Resistor | VCA | `VT2.B` base bias from `+12V` |
| `R34` | `1k` | Resistor | Accent | `ACC` input protection |
| `R35` | `100k` | Resistor | Trigger | Comparator output to `VT4.B` |
| `R36` | `100` | Resistor | VCA | `VT2` emitter degeneration |
| `R37` | `22k` | Resistor | Accent | `VT3` shunt resistor |
| `R38` | `120k` | Resistor | Trigger | `VT4.B` pull-down |
| `R39` | `1k` | Resistor | Decay CV | `DECAY CV` input protection |
| `R40` | `470k` | Resistor | Envelope | Maximum decay bleed resistor |
| `R41` | `10k` | Resistor | Envelope | Minimum decay discharge resistor |
| `R42` | `33k` | Resistor | VCA | Envelope current-feed resistor |
| `R43` | `100k` | Resistor | Output HPF | `DA2A` inverting ground resistor |
| `R44` | `47k` | Resistor | Output HPF | Sallen-Key HPF shunt resistor |
| `R45` | `100k` | Resistor | Output HPF | `DA2A` gain feedback resistor |
| `R46` | `47k` | Resistor | Output HPF | Sallen-Key HPF feedback resistor |
| `R47` | `1k` | Resistor | Output | Output protection resistor |
| `TP1` | `TP1 (A)` | Test Point | Trigger | Comparator output |
| `TP2` | `TP2 (B)` | Test Point | Bandpass Filter | Bandpass output |
| `TP3` | `TP3 (C)` | Test Point | VCA | VCA output to HPF |
| `VD1` | `1N4148` | Diode, Switching | Tune | `DA1B` output isolating diode |
| `VD2` | `1N5819` | Diode, Schottky | Power | `+12V` reverse-polarity protection |
| `VD3` | `1N5819` | Diode, Schottky | Power | `-12V` reverse-polarity protection |
| `VD4` | `1N4148` | Diode, Switching | Trigger | Differentiator negative clamp |
| `VD5` | `1N4148` | Diode, Switching | Accent | `ACC` negative clamp |
| `VD6` | `1N4148` | Diode, Switching | VCA | VCA current-steering diode |
| `VD7` | `1N4148` | Diode, Switching | Decay CV | `DECAY CV` negative clamp |
| `VD8` | `1N4148` | Diode, Switching | Envelope | `C22` charging diode |
| `VT1` | `BC548` | Transistor, NPN | Tune | Variable `VDD` emitter follower |
| `VT2` | `BC548` | Transistor, NPN | VCA | Audio VCA shunt transistor |
| `VT3` | `BC558` | Transistor, PNP | Accent | Accent shunt switch |
| `VT4` | `BC548` | Transistor, NPN | Envelope | Accented trigger emitter follower |
| `VT5` | `BC558` | Transistor, PNP | Decay CV | Decay CV floor clamp |
| `VT6` | `BC548` | Transistor, NPN | Envelope | Envelope follower buffer |
| `XP1` | `2x5 Eurorack Power` | Connector, 10-pin IDC | Power | `+12V` (9–10), `GND` (3–8), `-12V` (1–2) |
| `XS1` | `ACC` | Jack, 3.5mm Mono Switched | Panel I/O | Accent input |
| `XS2` | `TUNE CV` | Jack, 3.5mm Mono Switched | Panel I/O | Tune CV input |
| `XS3` | `DECAY CV` | Jack, 3.5mm Mono Switched | Panel I/O | Decay CV input |
| `XS4` | `TRIGG` | Jack, 3.5mm Mono Switched | Panel I/O | Trigger input |
| `XS5` | `OUT` | Jack, 3.5mm Mono Switched | Panel I/O | Audio output |

---

## Pin-to-Pin Netlist

**Pin Naming Convention**:
- Symmetric 2-pin passives (`R*`, non-polarized `C*`): `.1`, `.2`
- Polarized electrolytic capacitors (`C12`, `C13`): `.+`, `.-`
- Diodes (`VD*`): `.A` (anode), `.K` (cathode)
- BJTs (`VT*`): `.B` (base), `.C` (collector), `.E` (emitter)
- Op-amps (`DA1`, `DA2` `TL072`): IC pins `.1`–`.8`
- Hex Schmitt inverter (`DD1` `CD40106BE`): IC pins `.1`–`.14`
- Potentiometers (`R1`–`R4`): `.CCW`, `.W` (wiper), `.CW`
- Jacks (`XS*`): `.T` (tip), `.S` (sleeve), `.SW` (normalled switch)
- Eurorack power header (`XP1`): `.1`–`.10`
- Test points (`TP*`): `.1`

| Net | Connected Pins | Description |
| --- | --- | --- |
| `PWR_IN_POS` | `XP1.9`, `XP1.10`, `VD2.A` | Unprotected `+12V` power header input |
| `PWR_PROT_POS` | `VD2.K`, `R27.1` | Post-Schottky `+12V` rail |
| `+12V` | `R27.2`, `C12.+`, `C14.1`, `C17.1`, `C19.1`, `DA1.8`, `DA2.8`, `R1.CCW`, `R23.1`, `VT1.C`, `R32.2`, `VT4.C`, `VT6.C`, `R33.1` | Filtered `+12V` supply rail |
| `PWR_IN_NEG` | `XP1.1`, `XP1.2`, `VD3.K` | Unprotected `-12V` power header input |
| `PWR_PROT_NEG` | `VD3.A`, `R28.1` | Post-Schottky `-12V` rail |
| `-12V` | `R28.2`, `C13.-`, `C15.1`, `C18.1`, `C20.1`, `DA1.4`, `DA2.4` | Filtered `-12V` supply rail |
| `GND` | `XP1.3`, `XP1.4`, `XP1.5`, `XP1.6`, `XP1.7`, `XP1.8`, `C12.-`, `C13.+`, `C14.2`, `C15.2`, `C17.2`, `C18.2`, `C19.2`, `C20.2`, `XS2.S`, `XS2.SW`, `R2.CCW`, `R1.CW`, `R21.2`, `R11.2`, `DD1.7`, `C8.2`, `C1.2`, `C2.2`, `C3.2`, `C4.2`, `C5.2`, `C6.2`, `R20.2`, `R29.2`, `DA1.3`, `R36.2`, `C21.2`, `XS4.S`, `XS4.SW`, `R25.2`, `R30.2`, `VD4.A`, `R31.1`, `XS1.S`, `VD5.A`, `VT3.C`, `R38.2`, `C22.2`, `R40.2`, `XS3.S`, `XS3.SW`, `VD7.A`, `VT5.C`, `R43.1`, `R44.2`, `XS5.S` | Ground reference |
| `TUNE_CV_IN` | `XS2.T`, `R2.CW` | Tune CV jack input |
| `TUNE_CV_WIPER` | `R2.W`, `R18.1` | Attenuated Tune CV wiper |
| `TUNE_WIPER` | `R1.W`, `R19.1` | Tune potentiometer wiper |
| `TUNE_DIFF_POS` | `R19.2`, `R21.1`, `DA1.5` | `DA1B` non-inverting voltage divider |
| `TUNE_DIFF_NEG` | `R18.2`, `R22.1`, `DA1.6` | `DA1B` inverting summing junction |
| `TUNE_DIFF_OUT` | `DA1.7`, `R22.2`, `VD1.A` | Tune differential output |
| `VDD_CTRL` | `VD1.K`, `R23.2`, `R11.1`, `VT1.B` | Clamped `DD1` supply control voltage |
| `DD1_VDD` | `VT1.E`, `DD1.14`, `C8.1` | Variable `VDD` power rail for `CD40106BE` |
| `OSC1_IN` | `DD1.1`, `C1.1`, `R5.1` | Oscillator 1 (`261 Hz`) RC input |
| `OSC1_OUT` | `DD1.2`, `R5.2`, `R12.1` | Oscillator 1 square output |
| `OSC2_IN` | `DD1.3`, `C2.1`, `R6.1` | Oscillator 2 (`240 Hz`) RC input |
| `OSC2_OUT` | `DD1.4`, `R6.2`, `R13.1` | Oscillator 2 square output |
| `OSC3_IN` | `DD1.5`, `C3.1`, `R7.1` | Oscillator 3 (`219 Hz`) RC input |
| `OSC3_OUT` | `DD1.6`, `R7.2`, `R14.1` | Oscillator 3 square output |
| `OSC4_IN` | `DD1.9`, `C4.1`, `R8.1` | Oscillator 4 (`180 Hz`) RC input |
| `OSC4_OUT` | `DD1.8`, `R8.2`, `R15.1` | Oscillator 4 square output |
| `OSC5_IN` | `DD1.11`, `C5.1`, `R9.1` | Oscillator 5 (`150 Hz`) RC input |
| `OSC5_OUT` | `DD1.10`, `R9.2`, `R16.1` | Oscillator 5 square output |
| `OSC6_IN` | `DD1.13`, `C6.1`, `R10.1` | Oscillator 6 (`123 Hz`) RC input |
| `OSC6_OUT` | `DD1.12`, `R10.2`, `R17.1` | Oscillator 6 square output |
| `OSC_MIX` | `R12.2`, `R13.2`, `R14.2`, `R15.2`, `R16.2`, `R17.2`, `R20.1`, `C7.1` | Passive 6-oscillator summing node |
| `BP_IN_R` | `C7.2`, `R24.1` | Bandpass filter series input |
| `BP_INV_IN` | `R24.2`, `C9.1`, `R26.1`, `DA1.2` | Bandpass filter inverting node |
| `BP_MID` | `C9.2`, `C11.1`, `R3.CW` | Bandpass capacitive tee midpoint |
| `BP_TONE_BOT` | `R3.CCW`, `R3.W`, `R29.1` | Tone potentiometer lower node |
| `BP_OUT` | `DA1.1`, `C11.2`, `R26.2`, `TP2.1`, `C16.1` | Bandpass filter output (`TP2`) |
| `VCA_BASE` | `C16.2`, `R33.2`, `VT2.B` | Biased audio signal at `VT2.B` |
| `VCA_EMIT` | `VT2.E`, `R36.1` | VCA emitter degeneration node |
| `VCA_COL` | `VT2.C`, `C21.1`, `VD6.K` | VCA collector shunt node |
| `TRIG_IN` | `XS4.T`, `R25.1`, `C10.1` | Trigger jack input |
| `TRIG_DIFF` | `C10.2`, `R30.1`, `VD4.K`, `DA2.5` | Differentiated trigger pulse |
| `TRIG_THRESH` | `R31.2`, `R32.1`, `DA2.6` | Comparator threshold (`~2.98V`) |
| `TRIG_COMP_OUT` | `DA2.7`, `TP1.1`, `R35.1` | Trigger comparator output (`TP1`) |
| `ACC_IN` | `XS1.T`, `R34.1` | Accent jack input |
| `ACC_BASE` | `R34.2`, `VD5.K`, `VT3.B` | Clamped accent base drive |
| `ACC_EMIT` | `VT3.E`, `R37.2` | Accent shunt emitter node |
| `TRIG_LEVEL` | `R35.2`, `R37.1`, `R38.1`, `VT4.B` | Accent-scaled trigger base voltage |
| `ENV_CHG` | `VT4.E`, `VD8.A` | Trigger follower to charging diode |
| `ENV_CAP` | `VD8.K`, `C22.1`, `R40.1`, `R4.CCW`, `VT6.B` | Envelope timing capacitor node |
| `DECAY_POT_BOT` | `R4.CW`, `R4.W`, `R41.1` | Decay pot lower series node |
| `DECAY_EMIT` | `R41.2`, `VT5.E` | Decay clamp emitter |
| `DECAY_CV_IN` | `XS3.T`, `R39.1` | Decay CV jack input |
| `DECAY_CV_BASE` | `R39.2`, `VD7.K`, `VT5.B` | Clamped Decay CV base voltage |
| `ENV_BUF_OUT` | `VT6.E`, `R42.1` | Buffered envelope output |
| `VCA_OUT` | `R42.2`, `VD6.A`, `TP3.1`, `C23.1` | VCA audio output (`TP3`) to HPF |
| `HP_MID` | `C23.2`, `C24.1`, `R46.1` | Sallen-Key HPF intermediate node |
| `HP_POS_IN` | `C24.2`, `R44.1`, `DA2.3` | Sallen-Key HPF non-inverting input |
| `HP_INV_IN` | `R43.2`, `R45.1`, `DA2.2` | Sallen-Key HPF gain divider |
| `HP_OUT` | `DA2.1`, `R45.2`, `R46.2`, `R47.1` | Sallen-Key HPF op-amp output |
| `AUDIO_OUT` | `R47.2`, `XS5.T` | Protected audio output to `OUT` jack |
| `NC` | `XS1.SW`, `XS5.SW` | Intentionally unconnected jack switches |

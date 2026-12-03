# DIY EDU Output Mixer 2 — Circuit Description

## Metadata

| Field | Value |
| --- | --- |
| **Module Title** | DIY EDU DRUM MIXER *(EDU DIY Output Mixer 2)* |
| **Source PDF** | `output-mixer-2.pdf` (local reference PDF, gitignored) |
| **Schematic File** | `EMIXDR1.sch` |
| **Boards / Project** | `EMIXDR1M & EMIXDR1C` (Main PCB `EMIXDR1M` + Control PCB `EMIXDR1C`) |
| **Revision** | `v1.0` |
| **Date** | `2025-10-07` |
| **Author** | `mki x es` (Moritz Klein × Erica Synths) |
| **KiCad Version** | `KiCad E.D.A. eeschema 5.1.5` |
| **Sheet Size** | `A3` |
| **Power Supply** | `±12V` Eurorack 10-pin IDC header (`XP1`) |
| **Schematic Notes / Errata** | Two-board sandwich connected via 1×16 (`XP2`↔`XS11`) and 1×20 (`XP3`↔`XS12`) headers with `GND` shield pins interleaved between audio signals (`*_C` labels on Control PCB `EMIXDR1C`, non-`_C` labels on Main PCB `EMIXDR1M`). Headphone driver `DA3` is labeled `NJM4556AD` / `NJM4556ADD`. Unused op-amp `DA2A` (`TL074`) is terminated as a grounded unity-gain follower. `X1` and `X2` are grounded mounting/chassis pads. **`C11` (`1µF`) PDF Erratum (`EMIXDR1.sch` v1.0)**: `output-mixer-2.pdf` (Zones 5A–6A & 6C) mistakenly wires `C11` between `DRIVE` (`XS12.17`) and `DA2D.12` (`+`) with **no DC bias resistor to `GND`** (floating JFET input bug) while leaving `INSERT_FX_IN` (`XS12.13`) DC-coupled directly to `R30` (`100k`) + `DA2B.5`. Following `OUTPUT_MIXER2_MANUAL_v2.pdf` p. 19 (and the Konstruct-8 rebuild), this document and netlist below place `C11` on `INSERT_FX_IN` ahead of `R30`/`DA2B.5` (`f_c ≈ 1.59 Hz`) so `DA2D.12` sees `R10`'s DC return and `INSERT FX IN` is AC-coupled. *(Minor PDF silkscreen nit: `output-mixer-2.pdf` prints `RETURN FX LVL` beneath jack `XS7`; `XS7` is the `RETURN FX` jack and `R9` is the `RETURN FX LVL` pot.)* |

---

## Overview & Signal Flow

The DIY EDU Drum Mixer (`EDU DIY Output Mixer 2`) is a 4-channel Eurorack drum mixer with **pre-fader Aux Send/Return**, **parallel diode-clipped overdrive (`DRIVE`)**, a **normalled pre-output Insert FX loop**, and simultaneous **TRS stereo-wired dual-mono Line Out** and **high-current NJM4556AD Headphone Out** stages.

```mermaid
flowchart LR
    IN["Inputs 1-4 (XS1-XS4)"] --> LVL["Channel Level Pots (R1-R4)"]
    RET["RETURN FX Jack (XS7) & Pot (R9)"] --> MAINSUM["Main Inverting Summer (DA1A)"]
    LVL --> MAINSUM
    IN --> SENDPOTS["Send Pots (R5-R8)"]
    SENDPOTS --> SENDSUM["Send Inverting Summer (DA1B)"]
    SENDSUM --> SENDINV["Phase Inverter (DA1C)"]
    SENDINV --> SENDJACK["SEND FX Jack (XS6)"]
    MAINSUM -->|"Clean (DRIVE_CCW)"| DRIVEPOT["DRIVE Crossfader (R10)"]
    MAINSUM -->|"Diode Clip (VD3/VD4) + Makeup (DA1D)"| DRIVEPOT
    DRIVEPOT --> DRIVEBUF["Drive Buffer (DA2D)"]
    DRIVEBUF --> INSOUT["INSERT FX OUT Jack (XS8)"]
    DRIVEBUF -->|"Normalled Switch (XS9.SW)"| INSIN["INSERT FX IN Jack (XS9)"]
    INSIN -->|"AC Coupled (C11/R30)"| POSTBUF["Post-Insert Buffer (DA2B)"]
    POSTBUF --> PHONES["Headphone Drivers (DA3B Tip, DA3A Ring)"]
    POSTBUF --> LINE["Line Driver (DA2C)"]
    PHONES --> PHJACK["PHONES OUT TRS (XS5)"]
    LINE --> LINEJACK["LINE OUT TRS (XS10)"]
```

---

## Panel I/O, Controls & Test Points

### Jacks

| Ref | Label | Type | Direction | Tip | Ring / Switch | Sleeve |
| --- | --- | --- | --- | --- | --- | --- |
| `XS1` | `INPUT 1` | 3.5mm mono switched | Input | `IN1` (`R1.CW`, `R5.CW`) | `.SW`=`GND` (normalled) | `GND` |
| `XS2` | `INPUT 2` | 3.5mm mono switched | Input | `IN2` (`R2.CW`, `R6.CW`) | `.SW`=`GND` (normalled) | `GND` |
| `XS3` | `INPUT 3` | 3.5mm mono switched | Input | `IN3` (`R3.CW`, `R7.CW`) | `.SW`=`GND` (normalled) | `GND` |
| `XS4` | `INPUT 4` | 3.5mm mono switched | Input | `IN4` (`R4.CW`, `R8.CW`) | `.SW`=`GND` (normalled) | `GND` |
| `XS5` | `PHONES OUT` | 3.5mm TRS stereo | Output | `PHONES_OUT_TIP_C` | `.R`=`PHONES_OUT_RING_C` | `GND` |
| `XS6` | `SEND FX` | 3.5mm mono switched | Output | `SEND_FX_C` | `.SW`=`NC` | `GND` |
| `XS7` | `RETURN FX` | 3.5mm mono switched | Input | `RETURN_FX_IN` | `.SW`=`GND` (normalled) | `GND` |
| `XS8` | `INSERT FX OUT` | 3.5mm mono switched | Output | `INSERT_FX_OUT_C` | `.SW`=`NC` | `GND` |
| `XS9` | `INSERT FX IN` | 3.5mm mono switched | Input | `INSERT_FX_IN_C` | `.SW`=`INSERT_FX_IN_NORM_C` (normalled to `DA2D.14`) | `GND` |
| `XS10` | `LINE OUT` | 3.5mm TRS stereo | Output | `LINE_OUT_TIP_C` | `.R`=`LINE_OUT_RING_C` | `GND` |

### Controls

| Ref | Label | Value / Type | Wiring | Function |
| --- | --- | --- | --- | --- |
| `R1` | `INPUT 1 LVL` | `R0904N-A100K-L-25KQ/LWS` (`A100k` Audio/Log) | `CW`=`IN1`; `CCW`=`GND`; `W`=`INPUT1_LVL_C` | Main mix level for Input 1 |
| `R2` | `INPUT 2 LVL` | `R0904N-A100K-L-25KQ/LWS` (`A100k` Audio/Log) | `CW`=`IN2`; `CCW`=`GND`; `W`=`INPUT2_LVL_C` | Main mix level for Input 2 |
| `R3` | `INPUT 3 LVL` | `R0904N-A100K-L-25KQ/LWS` (`A100k` Audio/Log) | `CW`=`IN3`; `CCW`=`GND`; `W`=`INPUT3_LVL_C` | Main mix level for Input 3 |
| `R4` | `INPUT 4 LVL` | `R0904N-A100K-L-25KQ/LWS` (`A100k` Audio/Log) | `CW`=`IN4`; `CCW`=`GND`; `W`=`INPUT4_LVL_C` | Main mix level for Input 4 |
| `R5` | `INPUT 1 SEND` | `R0904N-A100K-L-25KQ/LWS` (`A100k` Audio/Log) | `CW`=`IN1`; `CCW`=`GND`; `W`=`INPUT1_SEND_C` | Pre-fader aux send level for Input 1 |
| `R6` | `INPUT 2 SEND` | `R0904N-A100K-L-25KQ/LWS` (`A100k` Audio/Log) | `CW`=`IN2`; `CCW`=`GND`; `W`=`INPUT2_SEND_C` | Pre-fader aux send level for Input 2 |
| `R7` | `INPUT 3 SEND` | `R0904N-A100K-L-25KQ/LWS` (`A100k` Audio/Log) | `CW`=`IN3`; `CCW`=`GND`; `W`=`INPUT3_SEND_C` | Pre-fader aux send level for Input 3 |
| `R8` | `INPUT 4 SEND` | `R0904N-A100K-L-25KQ/LWS` (`A100k` Audio/Log) | `CW`=`IN4`; `CCW`=`GND`; `W`=`INPUT4_SEND_C` | Pre-fader aux send level for Input 4 |
| `R9` | `RETURN FX LVL` | `R0904N-A100K-L-25KQ/LWS` (`A100k` Audio/Log) | `CW`=`RETURN_FX_IN`; `CCW`=`GND`; `W`=`RETURN_FX_LVL_C` | Aux Return FX level into main mix |
| `R10` | `DRIVE` (`min`/`max`) | `R0904N-B100K-L-25KQ/LWS` (`B100k` Linear) | `CCW` (`min`)=`DRIVE_CCW_C`; `CW` (`max`)=`DRIVE_CW_C`; `W`=`DRIVE_C` | Morphs/crossfades between clean main mix (`CCW`) and diode-clipped overdrive (`CW`) |

### Test Points & Mounting Pads

| Ref | Silkscreen Label | Net | Signal Description |
| --- | --- | --- | --- |
| `TP1` | `A` | `DRIVE_CCW` | Main 5-channel inverting summer `DA1A.1` clean mix output |
| `TP2` | `B` | `DRIVE_CW` | Overdrive clipping & makeup-gain stage `DA1D.14` output |
| `X1` | `X1` | `GND` | Grounded mounting/chassis pad |
| `X2` | `X2` | `GND` | Grounded mounting/chassis pad |

---

## Functional Circuit Blocks

### 1. Power Supply & Decoupling (`XP1`, `VD1`, `VD2`, `R11`, `R12`, `C1`–`C10`)
- **Connector**: Standard 10-pin (2×5) Eurorack power header `XP1` (`+12V` pins 9–10, `GND` pins 3–8, `-12V` pins 1–2).
- **Protection & Filtering**: Series `1N5819` Schottky diodes (`VD1`, `VD2`) prevent reverse-polarity damage, followed by `10Ω` current-limiting resistors (`R11`, `R12`), `47µF / 16V` electrolytic bulk capacitors (`C1`, `C2`), entry ceramics (`C3`, `C4`), and local `0.1µF` decoupling pairs at `DA1E` (`C5`/`C6`, pins 4/11), `DA2E` (`C7`/`C8`, pins 4/11), and `DA3C` (`C9`/`C10`, pins 8/4).

### 2. Two-Board Sandwich Interconnect (`XP2`↔`XS11`, `XP3`↔`XS12`)
The panel jacks (`XS1`–`XS10`) and potentiometers (`R1`–`R10`) live on Control PCB `EMIXDR1C`, while the op-amps and power supply live on Main PCB `EMIXDR1M`. Two pin-header/socket pairs carry signals between them, interleaving `GND` pins to minimize crosstalk:

| 16-Pin (`XP2`↔`XS11`) | Signal | 20-Pin (`XP3`↔`XS12`) | Signal |
| --- | --- | --- | --- |
| Pin 1, 3, 5, 7, 9, 11, 13, 15 | `GND` | Pin 1 | `RETURN_FX_LVL_C` ↔ `RETURN_FX_LVL` |
| Pin 2 | `INPUT1_LVL_C` ↔ `INPUT1_LVL` | Pin 2, 5, 7, 10, 12, 14, 16, 18 | `GND` |
| Pin 4 | `INPUT2_LVL_C` ↔ `INPUT2_LVL` | Pin 3 | `DRIVE_CW_C` ↔ `DRIVE_CW` |
| Pin 6 | `INPUT3_LVL_C` ↔ `INPUT3_LVL` | Pin 4 | `DRIVE_CCW_C` ↔ `DRIVE_CCW` |
| Pin 8 | `INPUT4_LVL_C` ↔ `INPUT4_LVL` | Pin 6 | `SEND_FX_C` ↔ `SEND_FX` |
| Pin 10 | `INPUT1_SEND_C` ↔ `INPUT1_SEND` | Pin 8 | `PHONES_OUT_RING_C` ↔ `PHONES_OUT_RING` |
| Pin 12 | `INPUT2_SEND_C` ↔ `INPUT2_SEND` | Pin 9 | `PHONES_OUT_TIP_C` ↔ `PHONES_OUT_TIP` |
| Pin 14 | `INPUT3_SEND_C` ↔ `INPUT3_SEND` | Pin 11 | `INSERT_FX_OUT_C` ↔ `INSERT_FX_OUT` |
| Pin 16 | `INPUT4_SEND_C` ↔ `INPUT4_SEND` | Pin 13 | `INSERT_FX_IN_C` ↔ `INSERT_FX_IN` |
| | | Pin 15 | `INSERT_FX_IN_NORM_C` ↔ `INSERT_FX_IN_NORM` |
| | | Pin 17 | `DRIVE_C` ↔ `DRIVE` |
| | | Pin 19 | `LINE_OUT_TIP_C` ↔ `LINE_OUT_TIP` |
| | | Pin 20 | `LINE_OUT_RING_C` ↔ `LINE_OUT_RING` |

### 3. Main 5-Channel Mixer & Pre-Fader Aux Send (`DA1A`, `DA1B`, `DA1C`)
- **Main Mix Summer (`DA1A`)**: Inputs `XS1`–`XS4` (attenuated by `R1`–`R4`) and `RETURN FX` `XS7` (attenuated by `R9`) sum through `100k` input resistors (`R13`–`R17`) into inverting op-amp `DA1A` (`R22` `100k` feedback, unity inverting gain `-1×`). Clean mix output appears at `TP1` (`DRIVE_CCW`).
- **Pre-Fader Aux Send (`DA1B`, `DA1C`)**: Each input `XS1`–`XS4` feeds an independent pre-fader send pot (`R5`–`R8`). The wipers sum through `100k` resistors (`R18`–`R21`) into inverting summer `DA1B` (`R23` `100k`, gain `-1×`) followed by a second unity inverter `DA1C` (`R25` `100k` / `R26` `100k`, gain `-1×`) to restore non-inverted phase. `R29` (`470Ω`) protects the `SEND FX` jack `XS6`.

### 4. Parallel Diode Overdrive & Crossfader (`R24`, `VD3`, `VD4`, `DA1D`, `R10`, `DA2D`)
- **Soft-Clipper & Makeup Amplifier (`DA1D`)**: Clean mix `DRIVE_CCW` feeds anti-parallel `1N4148` clipping diodes `VD3` and `VD4` to `GND` through `R24` (`15k`), symmetrically rounding waveform peaks at `~±0.6V`. Non-inverting op-amp `DA1D` (`R27` `15k` to `GND`, `R28` `100k` feedback) amplifies the clipped signal by `1 + 100k/15k ≈ 7.67×` (`TP2`, `DRIVE_CW`), matching its perceived loudness to the unclipped mix.
- **Dry/Wet Blend & Buffer (`R10`, `DA2D`)**: Linear pot `R10` (`DRIVE`, `B100k`) crossfades directly between `DRIVE_CCW` (`min`) and `DRIVE_CW` (`max`). Unity-gain voltage follower `DA2D` buffers the wiper without loading `R10`. (Unused section `DA2A` is tied to `GND` as a unity follower to prevent oscillation.)

### 5. Normalled Insert FX Loop & AC Coupling (`XS8`, `XS9`, `R31`, `C11`, `R30`, `DA2B`)
- **Insert Send/Return (`XS8`, `XS9`)**: `DA2D.14` drives `INSERT FX OUT` (`XS8`) via `R31` (`470Ω`) and simultaneously feeds the normalled switch terminal `XS9.SW` (`INSERT_FX_IN_NORM`). When nothing is plugged into `INSERT FX IN` (`XS9`), the post-drive mix flows seamlessly onward; patching an external effect breaks the normalled path and returns the processed signal via `XS9.T`.
- **DC-Blocking Buffer (`C11`, `R30`, `DA2B`)**: Returning audio passes through high-pass coupling network `C11` (`1µF`) and `R30` (`100k` to `GND`, `f_c ≈ 1.59 Hz`) to eliminate DC offset (especially before driving headphones) and enters unity-gain buffer `DA2B`.

### 6. Dual-Mono Line Out & NJM4556AD Headphone Amplifier (`DA2C`, `DA3A`, `DA3B`, `XS5`, `XS10`)
- **Line Output (`DA2C`, `XS10`)**: `DA2B.7` drives inverting amplifier `DA2C` (`R34` `100k` input, `R37` `33k` feedback, gain `-0.33×` to attenuate `±10V` Eurorack levels to line level; `C14` `22pF` feedback compensation for capacitive cable stability). `DA2C.8` feeds both Tip and Ring of `LINE OUT` (`XS10`) through separate `470Ω` resistors (`R40`, `R41`) for dual-mono stereo compatibility.
- **Headphone Output (`DA3A`, `DA3B`, `XS5`)**: `DA2B.7` drives two parallel inverting channels of the high-current `NJM4556AD` dual power op-amp (`DA3B` for Tip, `DA3A` for Ring), each using `10k` input (`R32`, `R33`), `3.3k` feedback (`R35`, `R36`, gain `-0.33×`), `220pF` compensation (`C12`, `C13`), and `10Ω` output isolation resistors (`R38`, `R39`) into `PHONES OUT` (`XS5`). Using independent op-amp channels with low `10Ω` output impedance prevents L/R crosstalk and drives low-impedance headphones cleanly.

---

## Bill of Materials (BOM)

| Ref | Value / Part | Category / Spec | Block | Notes |
| --- | --- | --- | --- | --- |
| `C1` | `47uFx16V` | Capacitor, Electrolytic | Power | `+12V` bulk reservoir |
| `C2` | `47uFx16V` | Capacitor, Electrolytic | Power | `-12V` bulk reservoir |
| `C3` | `0.1uF` | Capacitor, Ceramic | Power | `+12V` entry decoupling |
| `C4` | `0.1uF` | Capacitor, Ceramic | Power | `-12V` entry decoupling |
| `C5` | `0.1uF` | Capacitor, Ceramic | Power | `DA1E` `+12V` decoupling |
| `C6` | `0.1uF` | Capacitor, Ceramic | Power | `DA1E` `-12V` decoupling |
| `C7` | `0.1uF` | Capacitor, Ceramic | Power | `DA2E` `+12V` decoupling |
| `C8` | `0.1uF` | Capacitor, Ceramic | Power | `DA2E` `-12V` decoupling |
| `C9` | `0.1uF` | Capacitor, Ceramic | Power | `DA3C` `+12V` decoupling |
| `C10` | `0.1uF` | Capacitor, Ceramic | Power | `DA3C` `-12V` decoupling |
| `C11` | `1uF` | Capacitor | Insert / Buffer | Post-insert DC-blocking capacitor |
| `C12` | `220pF` | Capacitor | Phones Out | `DA3B` (Tip) HF stability cap |
| `C13` | `220pF` | Capacitor | Phones Out | `DA3A` (Ring) HF stability cap |
| `C14` | `22pF` | Capacitor | Line Out | `DA2C` HF stability cap |
| `DA1` | `TL074` | IC, Quad JFET Op-Amp | Mix / Send / Drive | `DA1A` main sum, `DA1B` send sum, `DA1C` send inv, `DA1D` drive makeup, `DA1E` power |
| `DA2` | `TL074` | IC, Quad JFET Op-Amp | Insert / Line Out | `DA2A` unused follower, `DA2B` post-insert buf, `DA2C` line out, `DA2D` drive buf, `DA2E` power |
| `DA3` | `NJM4556AD` | IC, Dual Power Op-Amp | Phones Out | Also marked `NJM4556ADD`; `DA3A` Ring driver, `DA3B` Tip driver, `DA3C` power |
| `R1` | `R0904N-A100K-L-25KQ/LWS` (`A100k`) | Potentiometer, Audio/Log | Main Mix | `INPUT 1 LVL` |
| `R2` | `R0904N-A100K-L-25KQ/LWS` (`A100k`) | Potentiometer, Audio/Log | Main Mix | `INPUT 2 LVL` |
| `R3` | `R0904N-A100K-L-25KQ/LWS` (`A100k`) | Potentiometer, Audio/Log | Main Mix | `INPUT 3 LVL` |
| `R4` | `R0904N-A100K-L-25KQ/LWS` (`A100k`) | Potentiometer, Audio/Log | Main Mix | `INPUT 4 LVL` |
| `R5` | `R0904N-A100K-L-25KQ/LWS` (`A100k`) | Potentiometer, Audio/Log | Aux Send | `INPUT 1 SEND` |
| `R6` | `R0904N-A100K-L-25KQ/LWS` (`A100k`) | Potentiometer, Audio/Log | Aux Send | `INPUT 2 SEND` |
| `R7` | `R0904N-A100K-L-25KQ/LWS` (`A100k`) | Potentiometer, Audio/Log | Aux Send | `INPUT 3 SEND` |
| `R8` | `R0904N-A100K-L-25KQ/LWS` (`A100k`) | Potentiometer, Audio/Log | Aux Send | `INPUT 4 SEND` |
| `R9` | `R0904N-A100K-L-25KQ/LWS` (`A100k`) | Potentiometer, Audio/Log | Aux Return | `RETURN FX LVL` |
| `R10` | `R0904N-B100K-L-25KQ/LWS` (`B100k`) | Potentiometer, Linear | Overdrive | `DRIVE` clean/wet crossfader |
| `R11` | `10R` | Resistor | Power | `+12V` series filter |
| `R12` | `10R` | Resistor | Power | `-12V` series filter |
| `R13` | `100k` | Resistor | Main Mix | `RETURN FX` summing resistor |
| `R14` | `100k` | Resistor | Main Mix | `INPUT 1` summing resistor |
| `R15` | `100k` | Resistor | Main Mix | `INPUT 2` summing resistor |
| `R16` | `100k` | Resistor | Main Mix | `INPUT 3` summing resistor |
| `R17` | `100k` | Resistor | Main Mix | `INPUT 4` summing resistor |
| `R18` | `100k` | Resistor | Aux Send | `INPUT 1 SEND` summing resistor |
| `R19` | `100k` | Resistor | Aux Send | `INPUT 2 SEND` summing resistor |
| `R20` | `100k` | Resistor | Aux Send | `INPUT 3 SEND` summing resistor |
| `R21` | `100k` | Resistor | Aux Send | `INPUT 4 SEND` summing resistor |
| `R22` | `100k` | Resistor | Main Mix | `DA1A` feedback resistor |
| `R23` | `100k` | Resistor | Aux Send | `DA1B` feedback resistor |
| `R24` | `15k` | Resistor | Overdrive | Diode clipper series resistor |
| `R25` | `100k` | Resistor | Aux Send | `DA1C` phase inverter input |
| `R26` | `100k` | Resistor | Aux Send | `DA1C` phase inverter feedback |
| `R27` | `15k` | Resistor | Overdrive | `DA1D` makeup gain bottom resistor |
| `R28` | `100k` | Resistor | Overdrive | `DA1D` makeup gain feedback (`~7.67×`) |
| `R29` | `470` | Resistor | Aux Send | `SEND FX` output protection |
| `R30` | `100k` | Resistor | Insert / Buffer | `C11` AC-coupling ground bias |
| `R31` | `470` | Resistor | Insert | `INSERT FX OUT` output protection |
| `R32` | `10k` | Resistor | Phones Out | `DA3B` (Tip) inverting input |
| `R33` | `10k` | Resistor | Phones Out | `DA3A` (Ring) inverting input |
| `R34` | `100k` | Resistor | Line Out | `DA2C` inverting input |
| `R35` | `3.3k` | Resistor | Phones Out | `DA3B` (Tip) feedback (`-0.33×`) |
| `R36` | `3.3k` | Resistor | Phones Out | `DA3A` (Ring) feedback (`-0.33×`) |
| `R37` | `33k` | Resistor | Line Out | `DA2C` feedback (`-0.33×`) |
| `R38` | `10R` | Resistor | Phones Out | `PHONES OUT` Tip isolation |
| `R39` | `10R` | Resistor | Phones Out | `PHONES OUT` Ring isolation |
| `R40` | `470` | Resistor | Line Out | `LINE OUT` Tip isolation |
| `R41` | `470` | Resistor | Line Out | `LINE OUT` Ring isolation |
| `TP1` | `TP1 (A)` | Test Point | Main Mix | Clean mix output (`DRIVE_CCW`) |
| `TP2` | `TP2 (B)` | Test Point | Overdrive | Overdrive makeup output (`DRIVE_CW`) |
| `VD1` | `1N5819` | Diode, Schottky | Power | `+12V` reverse-polarity protection |
| `VD2` | `1N5819` | Diode, Schottky | Power | `-12V` reverse-polarity protection |
| `VD3` | `1N4148` | Diode, Switching | Overdrive | Positive soft-clipping diode to `GND` |
| `VD4` | `1N4148` | Diode, Switching | Overdrive | Negative soft-clipping diode to `GND` |
| `X1` | `X1` | Mounting / Ground Pad | Mechanical | Grounded PCB pad |
| `X2` | `X2` | Mounting / Ground Pad | Mechanical | Grounded PCB pad |
| `XP1` | `2x5 Eurorack Power` | Connector, 10-pin IDC | Power | `+12V` (9–10), `GND` (3–8), `-12V` (1–2) |
| `XP2` | `1x16 Pin Header` | Connector, Board-to-Board | Interconnect | Control PCB (`EMIXDR1C`) ↔ `XS11` |
| `XP3` | `1x20 Pin Header` | Connector, Board-to-Board | Interconnect | Control PCB (`EMIXDR1C`) ↔ `XS12` |
| `XS1` | `INPUT 1` | Jack, 3.5mm Mono Switched | Panel I/O | Channel 1 input |
| `XS2` | `INPUT 2` | Jack, 3.5mm Mono Switched | Panel I/O | Channel 2 input |
| `XS3` | `INPUT 3` | Jack, 3.5mm Mono Switched | Panel I/O | Channel 3 input |
| `XS4` | `INPUT 4` | Jack, 3.5mm Mono Switched | Panel I/O | Channel 4 input |
| `XS5` | `PHONES OUT` | Jack, 3.5mm TRS Stereo | Panel I/O | Dual-mono headphone output |
| `XS6` | `SEND FX` | Jack, 3.5mm Mono Switched | Panel I/O | Pre-fader Aux Send output |
| `XS7` | `RETURN FX` | Jack, 3.5mm Mono Switched | Panel I/O | Aux Return input |
| `XS8` | `INSERT FX OUT` | Jack, 3.5mm Mono Switched | Panel I/O | Main mix Insert Send output |
| `XS9` | `INSERT FX IN` | Jack, 3.5mm Mono Switched | Panel I/O | Main mix Insert Return (normalled) |
| `XS10` | `LINE OUT` | Jack, 3.5mm TRS Stereo | Panel I/O | Dual-mono line output |
| `XS11` | `1x16 Socket` | Connector, Board-to-Board | Interconnect | Main PCB (`EMIXDR1M`) ↔ `XP2` |
| `XS12` | `1x20 Socket` | Connector, Board-to-Board | Interconnect | Main PCB (`EMIXDR1M`) ↔ `XP3` |

---

## Pin-to-Pin Netlist

**Pin Naming Convention**:
- Symmetric 2-pin passives (`R11`–`R41`, non-polarized `C3`–`C14`): `.1`, `.2`
- Polarized electrolytic capacitors (`C1`, `C2`): `.+`, `.-`
- Diodes (`VD1`–`VD4`): `.A` (anode), `.K` (cathode)
- Quad op-amps (`DA1`, `DA2` `TL074`): IC pins `.1`–`.14`
- Dual power op-amp (`DA3` `NJM4556AD`): IC pins `.1`–`.8`
- Potentiometers (`R1`–`R10`): `.CCW`, `.W` (wiper), `.CW`
- Mono switched jacks (`XS1`–`XS4`, `XS6`–`XS9`): `.T` (tip), `.S` (sleeve), `.SW` (normalled switch)
- Stereo TRS jacks (`XS5`, `XS10`): `.T` (tip), `.R` (ring), `.S` (sleeve)
- Power & board-to-board headers (`XP1` .1–.10; `XP2`/`XS11` .1–.16; `XP3`/`XS12` .1–.20)
- Single-pin test points & pads (`TP1`, `TP2`, `X1`, `X2`): `.1`

| Net | Connected Pins | Description |
| --- | --- | --- |
| `PWR_IN_POS` | `XP1.9`, `XP1.10`, `VD1.A` | Unprotected `+12V` power header input |
| `PWR_PROT_POS` | `VD1.K`, `R11.1` | Post-Schottky `+12V` rail |
| `+12V` | `R11.2`, `C1.+`, `C3.1`, `C5.1`, `C7.1`, `C9.1`, `DA1.4`, `DA2.4`, `DA3.8` | Filtered `+12V` supply rail |
| `PWR_IN_NEG` | `XP1.1`, `XP1.2`, `VD2.K` | Unprotected `-12V` power header input |
| `PWR_PROT_NEG` | `VD2.A`, `R12.1` | Post-Schottky `-12V` rail |
| `-12V` | `R12.2`, `C2.-`, `C4.1`, `C6.1`, `C8.1`, `C10.1`, `DA1.11`, `DA2.11`, `DA3.4` | Filtered `-12V` supply rail |
| `GND` | `XP1.3`, `XP1.4`, `XP1.5`, `XP1.6`, `XP1.7`, `XP1.8`, `C1.-`, `C2.+`, `C3.2`, `C4.2`, `C5.2`, `C6.2`, `C7.2`, `C8.2`, `C9.2`, `C10.2`, `XS7.S`, `XS7.SW`, `R9.CCW`, `XS1.S`, `XS1.SW`, `R1.CCW`, `XS2.S`, `XS2.SW`, `R2.CCW`, `XS3.S`, `XS3.SW`, `R3.CCW`, `XS4.S`, `XS4.SW`, `R4.CCW`, `R5.CCW`, `R6.CCW`, `R7.CCW`, `R8.CCW`, `DA1.3`, `DA1.5`, `DA1.10`, `VD3.K`, `VD4.A`, `R27.2`, `XS9.S`, `R30.2`, `XS8.S`, `XS6.S`, `DA3.5`, `DA3.3`, `XS5.S`, `DA2.10`, `DA2.3`, `XS10.S`, `X1.1`, `X2.1`, `XP2.1`, `XP2.3`, `XP2.5`, `XP2.7`, `XP2.9`, `XP2.11`, `XP2.13`, `XP2.15`, `XS11.1`, `XS11.3`, `XS11.5`, `XS11.7`, `XS11.9`, `XS11.11`, `XS11.13`, `XS11.15`, `XS12.2`, `XS12.5`, `XS12.7`, `XS12.10`, `XS12.12`, `XS12.14`, `XS12.16`, `XS12.18`, `XP3.2`, `XP3.5`, `XP3.7`, `XP3.10`, `XP3.12`, `XP3.14`, `XP3.16`, `XP3.18` | Ground reference & interleaved PCB shields |
| `RETURN_FX_IN` | `XS7.T`, `R9.CW` | Return FX jack input |
| `RETURN_FX_LVL_C` | `R9.W`, `XP3.1` | Return FX wiper (Control PCB) |
| `RETURN_FX_LVL` | `XS12.1`, `R13.1` | Return FX level (Main PCB) |
| `IN1` | `XS1.T`, `R1.CW`, `R5.CW` | Input 1 jack to level & send pots |
| `IN2` | `XS2.T`, `R2.CW`, `R6.CW` | Input 2 jack to level & send pots |
| `IN3` | `XS3.T`, `R3.CW`, `R7.CW` | Input 3 jack to level & send pots |
| `IN4` | `XS4.T`, `R4.CW`, `R8.CW` | Input 4 jack to level & send pots |
| `INPUT1_LVL_C` | `R1.W`, `XP2.2` | Input 1 level wiper (Control PCB) |
| `INPUT2_LVL_C` | `R2.W`, `XP2.4` | Input 2 level wiper (Control PCB) |
| `INPUT3_LVL_C` | `R3.W`, `XP2.6` | Input 3 level wiper (Control PCB) |
| `INPUT4_LVL_C` | `R4.W`, `XP2.8` | Input 4 level wiper (Control PCB) |
| `INPUT1_SEND_C` | `R5.W`, `XP2.10` | Input 1 send wiper (Control PCB) |
| `INPUT2_SEND_C` | `R6.W`, `XP2.12` | Input 2 send wiper (Control PCB) |
| `INPUT3_SEND_C` | `R7.W`, `XP2.14` | Input 3 send wiper (Control PCB) |
| `INPUT4_SEND_C` | `R8.W`, `XP2.16` | Input 4 send wiper (Control PCB) |
| `INPUT1_LVL` | `XS11.2`, `R14.1` | Input 1 level (Main PCB) |
| `INPUT2_LVL` | `XS11.4`, `R15.1` | Input 2 level (Main PCB) |
| `INPUT3_LVL` | `XS11.6`, `R16.1` | Input 3 level (Main PCB) |
| `INPUT4_LVL` | `XS11.8`, `R17.1` | Input 4 level (Main PCB) |
| `INPUT1_SEND` | `XS11.10`, `R18.1` | Input 1 send (Main PCB) |
| `INPUT2_SEND` | `XS11.12`, `R19.1` | Input 2 send (Main PCB) |
| `INPUT3_SEND` | `XS11.14`, `R20.1` | Input 3 send (Main PCB) |
| `INPUT4_SEND` | `XS11.16`, `R21.1` | Input 4 send (Main PCB) |
| `MAIN_SUM` | `R13.2`, `R14.2`, `R15.2`, `R16.2`, `R17.2`, `R22.1`, `DA1.2` | Main 5-channel inverting summing node |
| `DRIVE_CCW` | `DA1.1`, `R22.2`, `TP1.1`, `R24.1`, `XS12.4` | Clean mix output (`TP1`, Main PCB) |
| `DRIVE_CCW_C` | `XP3.4`, `R10.CCW` | Clean mix to `DRIVE` CCW (Control PCB) |
| `CLIP_NODE` | `R24.2`, `VD3.A`, `VD4.K`, `DA1.12` | Diode-clipped signal into `DA1D` `+` |
| `DRIVE_FB` | `R27.1`, `R28.1`, `DA1.13` | Overdrive makeup gain feedback divider |
| `DRIVE_CW` | `DA1.14`, `R28.2`, `TP2.1`, `XS12.3` | Overdrive output (`TP2`, Main PCB) |
| `DRIVE_CW_C` | `XP3.3`, `R10.CW` | Overdrive to `DRIVE` CW (Control PCB) |
| `DRIVE_C` | `R10.W`, `XP3.17` | `DRIVE` pot wiper (Control PCB) |
| `DRIVE` | `XS12.17`, `DA2.12` | Blended dry/wet signal to `DA2D` `+` |
| `INSERT_FX_IN_NORM` | `DA2.14`, `DA2.13`, `R31.1`, `XS12.15` | Buffered post-drive output & insert normal |
| `INSERT_FX_IN_NORM_C` | `XP3.15`, `XS9.SW` | Normalled insert path (Control PCB) |
| `INSERT_FX_OUT` | `R31.2`, `XS12.11` | Protected Insert FX Out (Main PCB) |
| `INSERT_FX_OUT_C` | `XP3.11`, `XS8.T` | Insert FX Out jack tip (Control PCB) |
| `INSERT_FX_IN_C` | `XS9.T`, `XP3.13` | Insert FX In jack tip (Control PCB) |
| `INSERT_FX_IN` | `XS12.13`, `C11.1` | Insert FX return (Main PCB) |
| `POST_INS_AC` | `C11.2`, `R30.1`, `DA2.5` | AC-coupled signal to `DA2B` `+` |
| `POST_INS_BUF` | `DA2.7`, `DA2.6`, `R32.1`, `R33.1`, `R34.1` | Buffered master signal to output amps |
| `SEND_SUM` | `R18.2`, `R19.2`, `R20.2`, `R21.2`, `R23.1`, `DA1.6` | Pre-fader send summing node |
| `SEND_INV1_OUT` | `DA1.7`, `R23.2`, `R25.1` | Inverted aux send bus |
| `SEND_INV2_IN` | `R25.2`, `R26.1`, `DA1.9` | Send phase-restore summing node |
| `SEND_INV2_OUT` | `DA1.8`, `R26.2`, `R29.1` | Non-inverted aux send output |
| `SEND_FX` | `R29.2`, `XS12.6` | Protected Send FX output (Main PCB) |
| `SEND_FX_C` | `XP3.6`, `XS6.T` | Send FX jack tip (Control PCB) |
| `PHONES_TIP_INV` | `R32.2`, `R35.1`, `C12.1`, `DA3.6` | `DA3B` headphone Tip inverting node |
| `PHONES_TIP_DRV` | `DA3.7`, `R35.2`, `C12.2`, `R38.1` | `DA3B` headphone Tip driver output |
| `PHONES_OUT_TIP` | `R38.2`, `XS12.9` | Headphone Tip output (Main PCB) |
| `PHONES_OUT_TIP_C` | `XP3.9`, `XS5.T` | Headphone jack Tip (Control PCB) |
| `PHONES_RING_INV` | `R33.2`, `R36.1`, `C13.1`, `DA3.2` | `DA3A` headphone Ring inverting node |
| `PHONES_RING_DRV` | `DA3.1`, `R36.2`, `C13.2`, `R39.1` | `DA3A` headphone Ring driver output |
| `PHONES_OUT_RING` | `R39.2`, `XS12.8` | Headphone Ring output (Main PCB) |
| `PHONES_OUT_RING_C` | `XP3.8`, `XS5.R` | Headphone jack Ring (Control PCB) |
| `LINE_INV` | `R34.2`, `R37.1`, `C14.1`, `DA2.9` | `DA2C` line out inverting node |
| `LINE_DRV` | `DA2.8`, `R37.2`, `C14.2`, `R40.1`, `R41.1` | `DA2C` line out driver output |
| `LINE_OUT_TIP` | `R40.2`, `XS12.19` | Line Out Tip (Main PCB) |
| `LINE_OUT_TIP_C` | `XP3.19`, `XS10.T` | Line Out jack Tip (Control PCB) |
| `LINE_OUT_RING` | `R41.2`, `XS12.20` | Line Out Ring (Main PCB) |
| `LINE_OUT_RING_C` | `XP3.20`, `XS10.R` | Line Out jack Ring (Control PCB) |
| `DA2A_UNUSED_OUT` | `DA2.1`, `DA2.2` | Unused `DA2A` unity-gain termination |
| `NC` | `XS6.SW`, `XS8.SW` | Intentionally unconnected jack switches |

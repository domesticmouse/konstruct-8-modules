# DIY EDU Drum Sequencer — Circuit Description

## Metadata

| Field | Value |
| --- | --- |
| **Module Title** | DIY EDU Drum Sequencer |
| **Source PDF** | `drum-sequencer.pdf` (local reference PDF, gitignored) |
| **Schematic File** | `EDUDRSQ3.sch` |
| **Boards / Project** | `EDUDRSQ3` |
| **Revision** | `v3.0` |
| **Date** | `2025-09-02` |
| **Author** | `mki x es` (Moritz Klein × Erica Synths) |
| **KiCad Version** | `KiCad E.D.A. eeschema 5.1.5` |
| **Sheet Size** | `User` |
| **Power Supply** | `±12V` Eurorack 10-pin IDC header (`XP1`) |
| **Schematic Notes / Errata** | Pure CMOS/analog 4-channel shift-register drum sequencer (`8× CD4015BE`, `1× CD4520BE`, `2× TL074`, `1× TL072`) with internal/external clock, clock divider outputs (`CLOCK OUT` 16th, `EIGHTH OUT`, `QUARTER OUT`), per-voice `GATE OUT` + 4-bit stepped `CV OUT`, and two syncable triangle LFOs (`LFO 1`, `LFO 2`). **Schematic label typos (`EDUDRSQ3.sch` v3.0)**: in the `LFO 2` block, potentiometer `R5` is printed `LFO1 DEPTH` (actually `LFO2 DEPTH`) and jack `XS8` is printed `LFO1 OUT` (actually `LFO2 OUT`). **Unused/skipped designators**: `VD21`–`VD109` are unused (`VD110`–`VD113` denote the four `1.8mm` red Gate LEDs mounted inside the Cherry MX `TRIG` buttons `SW10`–`SW13`); all other series (`R1`–`R101`, `C1`–`C31`, `VT1`–`VT29`, `DA1`–`DA4`, `DD1`–`DD8`, `SW1`–`SW15`, `XS1`–`XS14`) are contiguous. **4-pin Clear button (`SW9`)**: `KS01-BV` pushbutton is drawn with 4 pins (`1`–`2` tied together to `+12V`; `3`–`4` tied together to `CLEAR_MODE`); represented as 2-pin SPST (`SW9.1`, `SW9.2`) in the netlist below. Unused `CD4520BE` half `DA4B` ties `CLK` (`9`) and `RES` (`15`) to `GND` and leaves `EN` (`10`) and `Q0`–`Q3` (`11`–`14`) unconnected (`NC`). `X1` and `X2` are grounded mounting/chassis pads. Shift registers may power up with random bits (expected; clear by holding `MODE` + `TRIG`). |

---

## Overview & Signal Flow

The DIY EDU Drum Sequencer is an all-analog/CMOS 4-voice cyclic shift-register drum sequencer with two clock-syncable triangle LFOs. An internal `TL072` relaxation oscillator (`DA2A`, `TEMPO` `R3`) is normalled through the `CLOCK IN` jack (`XS1`) into a `+2.55V` comparator (`DA2B`) and complementary push-pull level shifter (`VT8`/`VT9`) that generates a `0V/+12V` `SIXTEENTH` master clock and drives a `CD4520BE` binary counter (`DA4A`) for `EIGHTH`, `QUARTER`, and `HALF` divisions. Each of the four identical Voices cascades four 4-bit shift-register stages (`2× CD4015BE`, 16 bits total) with selectable loop length (`7`, `12`, or `16` steps via DPDT `ON-ON-ON` switch), `HALF TIME` clock selection (`EIGHTH` vs `SIXTEENTH`), live `TRIG` step entry and `MODE`+`TRIG` step clearing, a clock-gated `GATE OUT` (`DA3` + `1N4148` diode AND), an in-button `GATE LED`, and a 4-bit weighted-resistor (`10k`/`20k`/`39k`/`82k`) stepped `CV OUT`. Two independent Schmitt-integrator triangle LFOs (`DA1`, `LFO 1` & `LFO 2`) can hard-reset on `QUARTER` or `HALF` clock edges (`VT7`/`VT17`) and pass through a diode DC restorer (`VD10`/`VD16`) and `DEPTH` attenuator (`R4`/`R5`) to produce unipolar `0V..+11V` modulation outputs.

```mermaid
flowchart LR
    OSC["Internal Clock (DA2A, TEMPO R3)"] -->|"Normalled (XS1.SW)"| CLKIN["CLOCK IN (XS1)"]
    CLKIN --> CMP["Comparator + Push-Pull Shifter (DA2B, VT8, VT9)"]
    CMP -->|"SIXTEENTH"| CLKOUT["CLOCK OUT (XS9)"]
    CMP -->|"SIXTEENTH"| DIV["Clock Divider (DA4A CD4520BE)"]
    DIV -->|"EIGHTH"| EOUT["EIGHTH OUT (XS2)"]
    DIV -->|"QUARTER"| QOUT["QUARTER OUT (XS10) & TEMPO LED (VD3)"]
    CMP -->|"SIXTEENTH"| VCLK["Voice 1-4 HALF TIME (SW1-SW4)"]
    DIV -->|"EIGHTH"| VCLK
    MODE["CLEAR MODE (SW9)"] --> VLOGIC["Voice 1-4 Entry/Clear Logic (SW10-SW13)"]
    VCLK --> SR["Voice 1-4 16-Bit Shift Registers (DD1-DD8 CD4015BE)"]
    VLOGIC --> SR
    SR -->|"LENGTH 7/12/16 (SW5-SW8)"| VLOGIC
    SR -->|"Q1_A AND CLK"| GBUF["Gate Buffers (DA3A-D) & GATE OUT (XS3-XS6)"]
    GBUF --> GLED["In-Button Gate LEDs (VD110-VD113)"]
    SR -->|"4-Bit Weighted DAC"| CVOUT["CV Buffers (VT12/13/26/27) & CV OUT (XS11-XS14)"]
    DIV -->|"QUARTER / HALF"| LSYNC["LFO 1 & 2 SYNC (SW14-SW15)"]
    LSYNC --> LFOCORE["LFO 1 & 2 Triangle Cores (DA1A-D, VT7, VT17)"]
    LFOCORE -->|"DC Restore + DEPTH (R4, R5)"| LFOOUT["LFO 1 & 2 OUT (XS7, XS8) & LEDs (VD1, VD2)"]
```

---

## Panel I/O, Controls & Test Points

### Jacks

| Ref | Label | Type | Direction | Tip | Sleeve | Switch (Normalling) |
| --- | --- | --- | --- | --- | --- | --- |
| `XS1` | `CLOCK IN` | 3.5mm mono switched | Input | `CLOCK_IN_NODE` (`R22.1`) | `GND` | `CLOCK_IN_NORM` (`R18.1`, normalled to internal clock `DA2A.1`) |
| `XS2` | `EIGHTH OUT` | 3.5mm mono switched | Output | `EIGHTH_OUT` (`R60.2`) | `GND` | `NC` |
| `XS3` | `GATE OUT` *(Voice 1)* | 3.5mm mono switched | Output | `V1_GATE_OUT` (`R46.2`) | `GND` | `NC` |
| `XS4` | `GATE OUT` *(Voice 2)* | 3.5mm mono switched | Output | `V2_GATE_OUT` (`R90.2`) | `GND` | `NC` |
| `XS5` | `GATE OUT` *(Voice 3)* | 3.5mm mono switched | Output | `V3_GATE_OUT` (`R48.2`) | `GND` | `NC` |
| `XS6` | `GATE OUT` *(Voice 4)* | 3.5mm mono switched | Output | `V4_GATE_OUT` (`R92.2`) | `GND` | `NC` |
| `XS7` | `LFO1 OUT` | 3.5mm mono switched | Output | `LFO1_OUT` (`R35.2`) | `GND` | `NC` |
| `XS8` | `LFO2 OUT` *(labeled `LFO1 OUT` typo on schematic)* | 3.5mm mono switched | Output | `LFO2_OUT` (`R77.2`) | `GND` | `NC` |
| `XS9` | `CLOCK OUT` | 3.5mm mono switched | Output | `CLOCK_OUT` (`R59.2`) | `GND` | `NC` |
| `XS10` | `QUARTER OUT` | 3.5mm mono switched | Output | `QUARTER_OUT` (`R61.2`) | `GND` | `NC` |
| `XS11` | `CV OUT` *(Voice 1)* | 3.5mm mono switched | Output | `V1_CV_OUT` (`R52.2`) | `GND` | `NC` |
| `XS12` | `CV OUT` *(Voice 2)* | 3.5mm mono switched | Output | `V2_CV_OUT` (`R96.2`) | `GND` | `NC` |
| `XS13` | `CV OUT` *(Voice 3)* | 3.5mm mono switched | Output | `V3_CV_OUT` (`R53.2`) | `GND` | `NC` |
| `XS14` | `CV OUT` *(Voice 4)* | 3.5mm mono switched | Output | `V4_CV_OUT` (`R97.2`) | `GND` | `NC` |

### Controls

| Ref | Label | Value / Type | Wiring | Function |
| --- | --- | --- | --- | --- |
| `R1` | `LFO1 FREQ` | `B1M` Linear Potentiometer (`B105`) | `CCW`+`W`=`LFO1_R13_NODE`; `CW`=`LFO1_INT_IN` | LFO 1 integrator rate rheostat (CW = faster) |
| `R2` | `LFO2 FREQ` | `B1M` Linear Potentiometer (`B105`) | `CW`=`LFO2_R62_NODE`; `CCW`+`W`=`LFO2_INT_IN` | LFO 2 integrator rate rheostat (CW = faster) |
| `R3` | `TEMPO` | `B250k` Linear Potentiometer (`B254`) | `CCW`+`W`=`CLK_OSC_INV`; `CW`=`CLK_R15_NODE` | Internal clock oscillator tempo rheostat (CW = faster) |
| `R4` | `LFO1 DEPTH` | `B100k` Linear Potentiometer (`B104`) | `CW`=`LFO1_VT10_E`; `CCW`=`GND`; `W`=`LFO1_DEPTH_W` | LFO 1 output amplitude attenuator |
| `R5` | `LFO2 DEPTH` *(labeled `LFO1 DEPTH` typo on schematic)* | `B100k` Linear Potentiometer (`B104`) | `CW`=`LFO2_VT24_E`; `CCW`=`GND`; `W`=`LFO2_DEPTH_W` | LFO 2 output amplitude attenuator |
| `SW1` | `HALF TIME` *(Voice 1)* | SPDT `ON-ON` Toggle | `.1` (`on`)=`EIGHTH`; `.2`=`V1_CLK`; `.3` (`off`)=`SIXTEENTH` | Selects 8th-note or 16th-note clock for Voice 1 |
| `SW2` | `HALF TIME` *(Voice 2)* | SPDT `ON-ON` Toggle | `.1` (`on`)=`EIGHTH`; `.2`=`V2_CLK`; `.3` (`off`)=`SIXTEENTH` | Selects 8th-note or 16th-note clock for Voice 2 |
| `SW3` | `HALF TIME` *(Voice 3)* | SPDT `ON-ON` Toggle | `.1` (`on`)=`EIGHTH`; `.2`=`V3_CLK`; `.3` (`off`)=`SIXTEENTH` | Selects 8th-note or 16th-note clock for Voice 3 |
| `SW4` | `HALF TIME` *(Voice 4)* | SPDT `ON-ON` Toggle | `.1` (`on`)=`EIGHTH`; `.2`=`V4_CLK`; `.3` (`off`)=`SIXTEENTH` | Selects 8th-note or 16th-note clock for Voice 4 |
| `SW5` | `LENGTH` *(Voice 1)* | DPDT `ON-ON-ON` Toggle | `.2`=`V1_FB_RAW`; `.1`↔`.5`=`V1_LEN_LINK`; `.4`=`V1_STEP7`; `.6`=`V1_STEP12`; `.3`=`V1_STEP16` | Selects 7, 12, or 16 step loop length for Voice 1 |
| `SW6` | `LENGTH` *(Voice 2)* | DPDT `ON-ON-ON` Toggle | `.2`=`V2_FB_RAW`; `.1`↔`.5`=`V2_LEN_LINK`; `.4`=`V2_STEP7`; `.6`=`V2_STEP12`; `.3`=`V2_STEP16` | Selects 7, 12, or 16 step loop length for Voice 2 |
| `SW7` | `LENGTH` *(Voice 3)* | DPDT `ON-ON-ON` Toggle | `.2`=`V3_FB_RAW`; `.1`↔`.5`=`V3_LEN_LINK`; `.4`=`V3_STEP7`; `.6`=`V3_STEP12`; `.3`=`V3_STEP16` | Selects 7, 12, or 16 step loop length for Voice 3 |
| `SW8` | `LENGTH` *(Voice 4)* | DPDT `ON-ON-ON` Toggle | `.2`=`V4_FB_RAW`; `.1`↔`.5`=`V4_LEN_LINK`; `.4`=`V4_STEP7`; `.6`=`V4_STEP12`; `.3`=`V4_STEP16` | Selects 7, 12, or 16 step loop length for Voice 4 |
| `SW9` | `MODE` *(Clear Mode)* | SPST Momentary Pushbutton (`KS01-BV`, 4-pin dual-lead) | `.1`=`+12V`; `.2`=`CLEAR_MODE` | Hold with any Voice `TRIG` button to clear steps from its shift register |
| `SW10` | `TRIG` *(Voice 1)* | SPST Momentary Pushbutton (`Cherry MX`) | `.1`=`+12V`; `.2`=`V1_TRIG` | Enters (or clears, when `MODE` held) steps into Voice 1; houses `VD110` |
| `SW11` | `TRIG` *(Voice 2)* | SPST Momentary Pushbutton (`Cherry MX`) | `.1`=`+12V`; `.2`=`V2_TRIG` | Enters (or clears, when `MODE` held) steps into Voice 2; houses `VD111` |
| `SW12` | `TRIG` *(Voice 3)* | SPST Momentary Pushbutton (`Cherry MX`) | `.1`=`+12V`; `.2`=`V3_TRIG` | Enters (or clears, when `MODE` held) steps into Voice 3; houses `VD112` |
| `SW13` | `TRIG` *(Voice 4)* | SPST Momentary Pushbutton (`Cherry MX`) | `.1`=`+12V`; `.2`=`V4_TRIG` | Enters (or clears, when `MODE` held) steps into Voice 4; houses `VD113` |
| `SW14` | `LFO1 SYNC` | DPDT `ON-ON-ON` Toggle | `.2`=`LFO1_SYNC_IN`; `.1`=`QUARTER`; `.3`↔`.5`=`LFO1_SYNC_LINK`; `.4`=`HALF`; `.6`=`NC` (`OFF`) | Selects LFO 1 hard-reset source (`QUARTER`, `HALF`, or `OFF`) |
| `SW15` | `LFO2 SYNC` | DPDT `ON-ON-ON` Toggle | `.2`=`LFO2_SYNC_IN`; `.1`=`QUARTER`; `.3`↔`.5`=`LFO2_SYNC_LINK`; `.4`=`HALF`; `.6`=`NC` (`OFF`) | Selects LFO 2 hard-reset source (`QUARTER`, `HALF`, or `OFF`) |

### Test Points & Mounting Pads

| Ref | Silkscreen Label | Net | Signal Description |
| --- | --- | --- | --- |
| `TP1` | `C` | `CLK_OSC_OUT` | Internal clock generator `DA2A.1` square wave (~`24 Vpp`, `±12V`) |
| `TP2` | `A` | `LFO1_TRI` | LFO 1 triangle core `DA1D.14` output (~`12 Vpp`, `±6V`, resets to `0V` when synced) |
| `TP3` | `B` | `LFO2_TRI` | LFO 2 triangle core `DA1A.1` output (~`12 Vpp`, `±6V`, resets to `0V` when synced) |
| `X1` | `X1` | `GND` | Grounded mounting/chassis pad |
| `X2` | `X2` | `GND` | Grounded mounting/chassis pad |

---

## Functional Circuit Blocks

### 1. Power Supply & Decoupling (`XP1`, `VD4`, `VD5`, `R19`, `R20`, `C2`–`C5`, `C8`–`C10`, `C12`–`C23`)
- **Connector**: Standard 10-pin (2×5) Eurorack power header `XP1` (`+12V` pins 9–10, `GND` pins 3–8, `-12V` pins 1–2).
- **Protection & Bulk Filtering**: Series `1N5819` Schottky diodes (`VD4` anode on `+12V_RAW`, `VD5` cathode on `-12V_RAW`) block reverse polarity, followed by `10Ω` current-limiting resistors (`R19`, `R20`), `47µF / 16V` electrolytic reservoirs (`C4`, `C5`), and `0.1µF` entry bypass capacitors (`C8`, `C9`).
- **Local IC Decoupling**:
  - Dual-rail op-amps (`DA1E` `TL074`, `DA2C` `TL072`, `DA3E` `TL074`): three `±12V` `0.1µF` pairs (`C14`/`C15`, `C16`/`C17`, `C20`/`C21`).
  - Single-rail `+12V` CMOS logic: `C18` (`0.1µF`) at `DA4C` (`CD4520BE` pins `16`/`8`), plus eight dedicated `0.1µF` decoupling capacitors (`C2`, `C3`, `C10`, `C12`, `C13`, `C19`, `C22`, `C23`) across `VDD`/`VSS` (pins `16`/`8`) of shift registers `DD1C`–`DD8C` (`CD4015BE`).

### 2. Internal Clock, External Clock Input & Divider (`DA2`, `R3`, `R6`, `R8`, `R15`, `R18`, `R21`, `R22`, `R26`, `R30`, `R31`, `VD11`, `VT8`, `VT9`, `DA4`, `VT16`, `VD3`, `XS1`, `XS2`, `XS9`, `XS10`)
- **Relaxation Oscillator (`DA2A`)**: Classic op-amp Schmitt-trigger relaxation oscillator using `R6`/`R8` (`100k`/`100k`, hysteresis `±V_sat/2 ≈ ±5.5V`), timing capacitor `C1` (`1µF`), and series timing resistance `R15` (`15k`) + `R3` (`B250k` `TEMPO` rheostat). Produces a `±11V` (~`24 Vpp`) square wave at `TP1` (`C`).
- **Normalled Clock Input & Comparator (`XS1`, `DA2B`)**: `DA2A.1` feeds `XS1.SW` through `R18` (`1k`); plugging an external clock into `XS1` breaks the normalling connection. `DA2B` compares the signal (via `R22` `10k`) against a fixed `+2.55V` reference set by `R21` (`100k` to `+12V`) and `R26` (`27k` to `GND`).
- **0V/+12V Push-Pull Clock Driver (`VT8`, `VT9`, `VD11`)**: `DA2B.7` (`±11V`) drives a complementary emitter-follower stage (`VT8` `BC548` NPN collector at `+12V`, `VT9` `BC558` PNP collector at `GND`) via `R30`/`R31` (`2k` each). Clamp diode `VD11` (`1N4148`, anode to `GND`) prevents `VT8.B` from dropping below `-0.7V` on negative op-amp swings, protecting `VT8` against reverse `V_EBO` breakdown while `VT9` pulls `SIXTEENTH` cleanly to `~0V` (outputs `0V..+12V` square wave on `SIXTEENTH` and `XS9` `CLOCK OUT` via `R59` `470Ω`).
- **Binary Clock Divider & Tempo LED (`DA4A`, `VT16`, `VD3`)**: `CD4520BE` counter `DA4A` (`EN` tied to `+12V`, `RES` tied to `GND`) divides `SIXTEENTH` by 2 (`Q0` = `EIGHTH` → `R60` `470Ω` → `XS2`), by 4 (`Q1` = `QUARTER` → `R61` `470Ω` → `XS10`), and by 8 (`Q2` = `HALF`, routed to LFO sync switches). `QUARTER` also drives emitter-follower `VT16` (`BC548`, via `R54` `10k`) and `R58` (`4.7k`) to blink the red `3mm` `TEMPO LED` (`VD3`). Unused counter `DA4B` has `CLK` (`9`) and `RES` (`15`) grounded, with `EN` (`10`) and `Q0`–`Q3` (`11`–`14`) left `NC`.

### 3. Four Identical Shift-Register Sequencer Voices (Voices 1–4)
All four Voices share identical circuit topology and global `CLEAR_MODE` bus (`SW9` + `C31` `0.1µF` debounce/bypass to `GND`), differing only in component designators:

| Function | Voice 1 | Voice 2 | Voice 3 | Voice 4 |
| --- | --- | --- | --- | --- |
| `TRIG` Button / Debounce Cap | `SW10` / `C27` | `SW11` / `C29` | `SW12` / `C28` | `SW13` / `C30` |
| Step-Entry PNP Gate | `R9`, `R16`, `VT1`, `VD6` | `R65`, `R70`, `VT18`, `VD14` | `R10`, `R17`, `VT3`, `VD7` | `R66`, `R71`, `VT20`, `VD15` |
| Clear-Mode Feedback Break | `R11`, `VT2`, `R23`, `VT5`, `VD8` | `R67`, `VT19`, `R72`, `VT22`, `VD17` | `R12`, `VT4`, `R24`, `VT6`, `VD9` | `R68`, `VT21`, `R73`, `VT23`, `VD18` |
| Data Pulldown (`100k`) | `R28` | `R74` | `R29` | `R75` |
| 16-Bit Shift Registers (`2× CD4015BE`) | `DD1`, `DD2` | `DD3`, `DD4` | `DD5`, `DD6` | `DD7`, `DD8` |
| `HALF TIME` / `LENGTH` Switches | `SW1` / `SW5` | `SW2` / `SW6` | `SW3` / `SW7` | `SW4` / `SW8` |
| Gate Clock-AND & Buffer (`DA3`) | `VD12`, `R32`, `DA3A`, `R46`, `XS3` | `VD19`, `R78`, `DA3B`, `R90`, `XS4` | `VD13`, `R33`, `DA3C`, `R48`, `XS5` | `VD20`, `R79`, `DA3D`, `R92`, `XS6` |
| In-Button `GATE LED` Driver | `R47`, `VT14`, `R55`, `VD110` | `R91`, `VT28`, `R98`, `VD111` | `R49`, `VT15`, `R56`, `VD112` | `R93`, `VT29`, `R99`, `VD113` |
| 4-Bit Weighted DAC (`82k`/`39k`/`20k`/`10k`) | `R36`–`R39`, `R44` | `R80`–`R83`, `R88` | `R40`–`R43`, `R45` | `R84`–`R87`, `R89` |
| `CV OUT` Buffer & Jack | `VT12`, `R50`, `R52`, `XS11` | `VT26`, `R94`, `R96`, `XS12` | `VT13`, `R51`, `R53`, `XS13` | `VT27`, `R95`, `R97`, `XS14` |

- **Step Entry & Clear Logic**:
  - **Normal (`SW9` released)**: `CLEAR_MODE` floats low, `1M` base pulldown (`R16`) biases PNP `VT1` ON when `TRIG` (`SW10`) supplies `+12V` to `VT1.E`, injecting a logic `1` through `VD6` into `DD1A.7` (`DATA_A`). Meanwhile `VT2` is OFF, `1M` pulldown `R23` keeps PNP `VT5` ON, and feedback from the `LENGTH` switch recirculates through `VD8` and `VT5` into `DATA_A`.
  - **Clear (`SW9` held + `TRIG` pressed)**: `CLEAR_MODE` (`+12V`) pulls `VT1.B` high via `10k` (`R9`), turning `VT1` OFF so `TRIG` cannot write a `1`. Simultaneously `100k` (`R11`) biases NPN `VT2` ON while `TRIG` supplies `+12V` to `VT2.C` (debounced by `0.1µF` `C27`), pulling `VT5.B` high and cutting off `VT5`. With both `VT1` and `VT5` off, `100k` pulldown `R28` holds `DATA_A` at `0V`, erasing steps on each clock edge.
- **16-Bit Cascaded Shift Register & Loop Length**: Four 4-bit stages (`DD1A`→`DD1B`→`DD2A`→`DD2B`) share the voice clock (`SW1` selects `EIGHTH` or `SIXTEENTH`) and have all `RESET` pins grounded. The DPDT `ON-ON-ON` `LENGTH` switch (`SW5`) taps step 7 (`DD1B.11` `Q3_B`), step 12 (`DD2A.10` `Q4_A`), or step 16 (`DD2B.2` `Q4_B`) back to `VD8`.
- **Clock-Gated `GATE OUT` & In-Button `GATE LED`**: `Q1_A` (`DD1A.5`) feeds unity-gain buffer `DA3A` through `100k` (`R32`). Diode `VD12` (`1N4148`, cathode to `V1_CLK`) pulls `DA3A.3` low whenever the voice clock is low, turning consecutive `1`s into discrete 50% duty-cycle `0V/+12V` trigger/gate pulses at `XS3` (via `R46` `470Ω`). `DA3A.1` also drives `VT14` (`BC548`, via `R47` `10k`) and `R55` (`4.7k`) to light the `1.8mm` red LED `VD110` embedded inside Cherry MX button `SW10`.
- **4-Bit Weighted-Resistor Stepped `CV OUT`**: Four taps (`Q1_A` via `10k`, `Q3_A` via `20k`, `Q4_A` via `39k`, `Q2_B` via `82k`) sum into a `15k` pulldown (`R44`) to form a 4-bit binary-weighted pseudo-random DAC (up to ~`8V` across 14–16 discrete levels as the rhythm pattern shifts), buffered by emitter follower `VT12` (`BC548`, `100k` emitter load `R50`, `470Ω` output resistor `R52`) to `XS11`.

### 4. Dual Clock-Syncable Triangle LFOs (`LFO 1` & `LFO 2`)
Both LFOs share `DA1` (`TL074`) and have identical topologies (`LFO 1` uses `DA1C`/`DA1D`; `LFO 2` uses `DA1B`/`DA1A`):
- **Triangle Oscillator Core**: Inverting integrator (`DA1D` with `C6` `1µF` in LFO 1; `DA1A` with `C24` `1µF` in LFO 2) feeds a non-inverting Schmitt trigger (`DA1C` with `R7` `100k` / `R14` `51k`; `DA1B` with `R57` `100k` / `R63` `51k`, switching thresholds `±V_sat × (51k/100k) ≈ ±5.6V`, giving `~12 Vpp` triangle waves at `TP2` `A` and `TP3` `B`). The Schmitt output drives the integrator through `39k` (`R13`/`R62`) in series with the `B1M` `FREQ` rheostat (`R1`/`R2`).
- **Hard-Sync Reset**: DPDT `ON-ON-ON` switch (`SW14`/`SW15`) selects `QUARTER`, `HALF`, or `OFF` (`NC`). Rising edges differentiate through `0.1µF` (`C7`/`C25`) + `2.2M` (`R100`/`R101`) and drive `BC548` reset transistor `VT7`/`VT17` via `200k` (`R25`/`R64`), briefly discharging the integrator cap through `2k` (`R27`/`R69`) to snap the triangle wave back to `0V`.
- **Unipolar DC Restorer, Depth & LED Buffer**: Output capacitor `C11`/`C26` (`1µF`) and shunt clamp diode `VD10`/`VD16` (`1N4148`, anode to `GND`) shift the `±6V` triangle up so its negative peaks sit near `-0.6V` (`~0V..+11.4V`). Emitter follower `VT10`/`VT24` buffers the clamped signal into the `B100k` `DEPTH` attenuator (`R4`/`R5`), followed by output emitter follower `VT11`/`VT25` driving `XS7`/`XS8` via `470Ω` (`R35`/`R77`) and the `3mm` red LFO LED (`VD1`/`VD2`) via `4.7k` (`R34`/`R76`).

---

## Bill of Materials (BOM)

| Ref | Value / Part | Category / Spec | Block | Notes |
| --- | --- | --- | --- | --- |
| `C1` | `1uF` | Film / Ceramic Capacitor | Clock | Relaxation oscillator timing cap |
| `C2` | `0.1uF` | Ceramic Capacitor (`100nF`) | Power | `DD1` (`CD4015BE`) `+12V` decoupling |
| `C3` | `0.1uF` | Ceramic Capacitor (`100nF`) | Power | `DD2` (`CD4015BE`) `+12V` decoupling |
| `C4` | `47uF / 16V` | Electrolytic Capacitor | Power | `+12V` rail bulk reservoir |
| `C5` | `47uF / 16V` | Electrolytic Capacitor | Power | `-12V` rail bulk reservoir |
| `C6` | `1uF` | Film / Ceramic Capacitor | LFO 1 | `DA1D` integrator capacitor |
| `C7` | `0.1uF` | Ceramic Capacitor (`100nF`) | LFO 1 | LFO 1 sync edge differentiator |
| `C8` | `0.1uF` | Ceramic Capacitor (`100nF`) | Power | `+12V` rail entry bypass |
| `C9` | `0.1uF` | Ceramic Capacitor (`100nF`) | Power | `-12V` rail entry bypass |
| `C10` | `0.1uF` | Ceramic Capacitor (`100nF`) | Power | `DD3` (`CD4015BE`) `+12V` decoupling |
| `C11` | `1uF` | Film / Ceramic Capacitor | LFO 1 | LFO 1 DC-restorer coupling cap |
| `C12` | `0.1uF` | Ceramic Capacitor (`100nF`) | Power | `DD4` (`CD4015BE`) `+12V` decoupling |
| `C13` | `0.1uF` | Ceramic Capacitor (`100nF`) | Power | `DD5` (`CD4015BE`) `+12V` decoupling |
| `C14` | `0.1uF` | Ceramic Capacitor (`100nF`) | Power | Op-amp `+12V` decoupling (`DA1`) |
| `C15` | `0.1uF` | Ceramic Capacitor (`100nF`) | Power | Op-amp `-12V` decoupling (`DA1`) |
| `C16` | `0.1uF` | Ceramic Capacitor (`100nF`) | Power | Op-amp `+12V` decoupling (`DA2`) |
| `C17` | `0.1uF` | Ceramic Capacitor (`100nF`) | Power | Op-amp `-12V` decoupling (`DA2`) |
| `C18` | `0.1uF` | Ceramic Capacitor (`100nF`) | Clock | `DA4` (`CD4520BE`) `+12V` decoupling |
| `C19` | `0.1uF` | Ceramic Capacitor (`100nF`) | Power | `DD6` (`CD4015BE`) `+12V` decoupling |
| `C20` | `0.1uF` | Ceramic Capacitor (`100nF`) | Power | Op-amp `+12V` decoupling (`DA3`) |
| `C21` | `0.1uF` | Ceramic Capacitor (`100nF`) | Power | Op-amp `-12V` decoupling (`DA3`) |
| `C22` | `0.1uF` | Ceramic Capacitor (`100nF`) | Power | `DD7` (`CD4015BE`) `+12V` decoupling |
| `C23` | `0.1uF` | Ceramic Capacitor (`100nF`) | Power | `DD8` (`CD4015BE`) `+12V` decoupling |
| `C24` | `1uF` | Film / Ceramic Capacitor | LFO 2 | `DA1A` integrator capacitor |
| `C25` | `0.1uF` | Ceramic Capacitor (`100nF`) | LFO 2 | LFO 2 sync edge differentiator |
| `C26` | `1uF` | Film / Ceramic Capacitor | LFO 2 | LFO 2 DC-restorer coupling cap |
| `C27` | `0.1uF` | Ceramic Capacitor (`100nF`) | Voice 1 | `SW10` `TRIG` button debounce |
| `C28` | `0.1uF` | Ceramic Capacitor (`100nF`) | Voice 3 | `SW12` `TRIG` button debounce |
| `C29` | `0.1uF` | Ceramic Capacitor (`100nF`) | Voice 2 | `SW11` `TRIG` button debounce |
| `C30` | `0.1uF` | Ceramic Capacitor (`100nF`) | Voice 4 | `SW13` `TRIG` button debounce |
| `C31` | `0.1uF` | Ceramic Capacitor (`100nF`) | Clear Mode | `SW9` `CLEAR_MODE` bus debounce/bypass |
| `DA1` | `TL074` | Quad JFET Op-Amp (`14-pin`) | LFO 1 & 2 | `DA1C`/`DA1D` (LFO 1), `DA1A`/`DA1B` (LFO 2) |
| `DA2` | `TL072` | Dual JFET Op-Amp (`8-pin`) | Clock | `DA2A` (Clock osc), `DA2B` (Clock comparator) |
| `DA3` | `TL074` | Quad JFET Op-Amp (`14-pin`) | Voices 1–4 | `DA3A`–`DA3D` unity-gain `GATE OUT` buffers |
| `DA4` | `CD4520BE` | Dual 4-Bit Binary Counter (`16-pin`) | Clock | `DA4A` divides `SIXTEENTH` → `EIGHTH`/`QUARTER`/`HALF`; `DA4B` unused |
| `DD1` | `CD4015BE` | Dual 4-Bit Static Shift Register (`16-pin`) | Voice 1 | Steps 1–8 (`DD1A`, `DD1B`) |
| `DD2` | `CD4015BE` | Dual 4-Bit Static Shift Register (`16-pin`) | Voice 1 | Steps 9–16 (`DD2A`, `DD2B`) |
| `DD3` | `CD4015BE` | Dual 4-Bit Static Shift Register (`16-pin`) | Voice 2 | Steps 1–8 (`DD3A`, `DD3B`) |
| `DD4` | `CD4015BE` | Dual 4-Bit Static Shift Register (`16-pin`) | Voice 2 | Steps 9–16 (`DD4A`, `DD4B`) |
| `DD5` | `CD4015BE` | Dual 4-Bit Static Shift Register (`16-pin`) | Voice 3 | Steps 1–8 (`DD5A`, `DD5B`) |
| `DD6` | `CD4015BE` | Dual 4-Bit Static Shift Register (`16-pin`) | Voice 3 | Steps 9–16 (`DD6A`, `DD6B`) |
| `DD7` | `CD4015BE` | Dual 4-Bit Static Shift Register (`16-pin`) | Voice 4 | Steps 1–8 (`DD7A`, `DD7B`) |
| `DD8` | `CD4015BE` | Dual 4-Bit Static Shift Register (`16-pin`) | Voice 4 | Steps 9–16 (`DD8A`, `DD8B`) |
| `R1` | `B1M` (`B105`) | Linear Potentiometer | LFO 1 | `LFO1 FREQ` |
| `R2` | `B1M` (`B105`) | Linear Potentiometer | LFO 2 | `LFO2 FREQ` |
| `R3` | `B250k` (`B254`) | Linear Potentiometer | Clock | `TEMPO` |
| `R4` | `B100k` (`B104`) | Linear Potentiometer | LFO 1 | `LFO1 DEPTH` |
| `R5` | `B100k` (`B104`) | Linear Potentiometer | LFO 2 | `LFO2 DEPTH` *(labeled `LFO1 DEPTH` typo on schematic)* |
| `R6` | `100k` | Resistor | Clock | `DA2A` Schmitt trigger lower divider |
| `R7` | `100k` | Resistor | LFO 1 | `DA1C` Schmitt trigger feedback |
| `R8` | `100k` | Resistor | Clock | `DA2A` Schmitt trigger positive feedback |
| `R9` | `10k` | Resistor | Voice 1 | `CLEAR_MODE` pull-up to `VT1.B` |
| `R10` | `10k` | Resistor | Voice 3 | `CLEAR_MODE` pull-up to `VT3.B` |
| `R11` | `100k` | Resistor | Voice 1 | `CLEAR_MODE` base drive to `VT2.B` |
| `R12` | `100k` | Resistor | Voice 3 | `CLEAR_MODE` base drive to `VT4.B` |
| `R13` | `39k` | Resistor | LFO 1 | `LFO1 FREQ` minimum resistance |
| `R14` | `51k` | Resistor | LFO 1 | `DA1C` Schmitt trigger input from `DA1D.14` |
| `R15` | `15k` | Resistor | Clock | `TEMPO` minimum resistance |
| `R16` | `1M` | Resistor | Voice 1 | `VT1.B` pulldown to `GND` |
| `R17` | `1M` | Resistor | Voice 3 | `VT3.B` pulldown to `GND` |
| `R18` | `1k` | Resistor | Clock | Internal clock normalling series resistor to `XS1.SW` |
| `R19` | `10` | Resistor | Power | `+12V` rail series current-limiting/RC filter |
| `R20` | `10` | Resistor | Power | `-12V` rail series current-limiting/RC filter |
| `R21` | `100k` | Resistor | Clock | `DA2B` comparator threshold upper divider |
| `R22` | `10k` | Resistor | Clock | `CLOCK IN` input protection resistor |
| `R23` | `1M` | Resistor | Voice 1 | `VT5.B` pulldown to `GND` |
| `R24` | `1M` | Resistor | Voice 3 | `VT6.B` pulldown to `GND` |
| `R25` | `200k` | Resistor | LFO 1 | `VT7.B` sync pulse base resistor |
| `R26` | `27k` | Resistor | Clock | `DA2B` comparator threshold lower divider (`+2.55V`) |
| `R27` | `2k` | Resistor | LFO 1 | `VT7.C` integrator discharge current limiter |
| `R28` | `100k` | Resistor | Voice 1 | `DD1A.7` (`DATA_A`) pulldown |
| `R29` | `100k` | Resistor | Voice 3 | `DD5A.7` (`DATA_A`) pulldown |
| `R30` | `2k` | Resistor | Clock | `VT8.B` push-pull driver base resistor |
| `R31` | `2k` | Resistor | Clock | `VT9.B` push-pull driver base resistor |
| `R32` | `100k` | Resistor | Voice 1 | `Q1_A` to `DA3A.3` gate AND series resistor |
| `R33` | `100k` | Resistor | Voice 3 | `Q1_A` to `DA3C.10` gate AND series resistor |
| `R34` | `4.7k` | Resistor | LFO 1 | `VD1` (`LFO1 LED`) current limiter |
| `R35` | `470` | Resistor | LFO 1 | `XS7` (`LFO1 OUT`) output protection |
| `R36` | `82k` | Resistor | Voice 1 | 4-bit DAC bit-3 (`Q2_B`) resistor |
| `R37` | `39k` | Resistor | Voice 1 | 4-bit DAC bit-2 (`Q4_A`) resistor |
| `R38` | `20k` | Resistor | Voice 1 | 4-bit DAC bit-1 (`Q3_A`) resistor |
| `R39` | `10k` | Resistor | Voice 1 | 4-bit DAC bit-0 (`Q1_A`) resistor |
| `R40` | `82k` | Resistor | Voice 3 | 4-bit DAC bit-3 (`Q2_B`) resistor |
| `R41` | `39k` | Resistor | Voice 3 | 4-bit DAC bit-2 (`Q4_A`) resistor |
| `R42` | `20k` | Resistor | Voice 3 | 4-bit DAC bit-1 (`Q3_A`) resistor |
| `R43` | `10k` | Resistor | Voice 3 | 4-bit DAC bit-0 (`Q1_A`) resistor |
| `R44` | `15k` | Resistor | Voice 1 | 4-bit DAC summing pulldown |
| `R45` | `15k` | Resistor | Voice 3 | 4-bit DAC summing pulldown |
| `R46` | `470` | Resistor | Voice 1 | `XS3` (`GATE OUT`) output protection |
| `R47` | `10k` | Resistor | Voice 1 | `VT14.B` Gate LED driver base resistor |
| `R48` | `470` | Resistor | Voice 3 | `XS5` (`GATE OUT`) output protection |
| `R49` | `10k` | Resistor | Voice 3 | `VT15.B` Gate LED driver base resistor |
| `R50` | `100k` | Resistor | Voice 1 | `VT12.E` CV buffer emitter load |
| `R51` | `100k` | Resistor | Voice 3 | `VT13.E` CV buffer emitter load |
| `R52` | `470` | Resistor | Voice 1 | `XS11` (`CV OUT`) output protection |
| `R53` | `470` | Resistor | Voice 3 | `XS13` (`CV OUT`) output protection |
| `R54` | `10k` | Resistor | Clock | `VT16.B` Tempo LED driver base resistor |
| `R55` | `4.7k` | Resistor | Voice 1 | `VD110` Gate LED current limiter |
| `R56` | `4.7k` | Resistor | Voice 3 | `VD112` Gate LED current limiter |
| `R57` | `100k` | Resistor | LFO 2 | `DA1B` Schmitt trigger feedback |
| `R58` | `4.7k` | Resistor | Clock | `VD3` (`TEMPO LED`) current limiter |
| `R59` | `470` | Resistor | Clock | `XS9` (`CLOCK OUT`) output protection |
| `R60` | `470` | Resistor | Clock | `XS2` (`EIGHTH OUT`) output protection |
| `R61` | `470` | Resistor | Clock | `XS10` (`QUARTER OUT`) output protection |
| `R62` | `39k` | Resistor | LFO 2 | `LFO2 FREQ` minimum resistance |
| `R63` | `51k` | Resistor | LFO 2 | `DA1B` Schmitt trigger input from `DA1A.1` |
| `R64` | `200k` | Resistor | LFO 2 | `VT17.B` sync pulse base resistor |
| `R65` | `10k` | Resistor | Voice 2 | `CLEAR_MODE` pull-up to `VT18.B` |
| `R66` | `10k` | Resistor | Voice 4 | `CLEAR_MODE` pull-up to `VT20.B` |
| `R67` | `100k` | Resistor | Voice 2 | `CLEAR_MODE` base drive to `VT19.B` |
| `R68` | `100k` | Resistor | Voice 4 | `CLEAR_MODE` base drive to `VT21.B` |
| `R69` | `2k` | Resistor | LFO 2 | `VT17.C` integrator discharge current limiter |
| `R70` | `1M` | Resistor | Voice 2 | `VT18.B` pulldown to `GND` |
| `R71` | `1M` | Resistor | Voice 4 | `VT20.B` pulldown to `GND` |
| `R72` | `1M` | Resistor | Voice 2 | `VT22.B` pulldown to `GND` |
| `R73` | `1M` | Resistor | Voice 4 | `VT23.B` pulldown to `GND` |
| `R74` | `100k` | Resistor | Voice 2 | `DD3A.7` (`DATA_A`) pulldown |
| `R75` | `100k` | Resistor | Voice 4 | `DD7A.7` (`DATA_A`) pulldown |
| `R76` | `4.7k` | Resistor | LFO 2 | `VD2` (`LFO2 LED`) current limiter |
| `R77` | `470` | Resistor | LFO 2 | `XS8` (`LFO2 OUT`) output protection |
| `R78` | `100k` | Resistor | Voice 2 | `Q1_A` to `DA3B.5` gate AND series resistor |
| `R79` | `100k` | Resistor | Voice 4 | `Q1_A` to `DA3D.12` gate AND series resistor |
| `R80` | `82k` | Resistor | Voice 2 | 4-bit DAC bit-3 (`Q2_B`) resistor |
| `R81` | `39k` | Resistor | Voice 2 | 4-bit DAC bit-2 (`Q4_A`) resistor |
| `R82` | `20k` | Resistor | Voice 2 | 4-bit DAC bit-1 (`Q3_A`) resistor |
| `R83` | `10k` | Resistor | Voice 2 | 4-bit DAC bit-0 (`Q1_A`) resistor |
| `R84` | `82k` | Resistor | Voice 4 | 4-bit DAC bit-3 (`Q2_B`) resistor |
| `R85` | `39k` | Resistor | Voice 4 | 4-bit DAC bit-2 (`Q4_A`) resistor |
| `R86` | `20k` | Resistor | Voice 4 | 4-bit DAC bit-1 (`Q3_A`) resistor |
| `R87` | `10k` | Resistor | Voice 4 | 4-bit DAC bit-0 (`Q1_A`) resistor |
| `R88` | `15k` | Resistor | Voice 2 | 4-bit DAC summing pulldown |
| `R89` | `15k` | Resistor | Voice 4 | 4-bit DAC summing pulldown |
| `R90` | `470` | Resistor | Voice 2 | `XS4` (`GATE OUT`) output protection |
| `R91` | `10k` | Resistor | Voice 2 | `VT28.B` Gate LED driver base resistor |
| `R92` | `470` | Resistor | Voice 4 | `XS6` (`GATE OUT`) output protection |
| `R93` | `10k` | Resistor | Voice 4 | `VT29.B` Gate LED driver base resistor |
| `R94` | `100k` | Resistor | Voice 2 | `VT26.E` CV buffer emitter load |
| `R95` | `100k` | Resistor | Voice 4 | `VT27.E` CV buffer emitter load |
| `R96` | `470` | Resistor | Voice 2 | `XS12` (`CV OUT`) output protection |
| `R97` | `470` | Resistor | Voice 4 | `XS14` (`CV OUT`) output protection |
| `R98` | `4.7k` | Resistor | Voice 2 | `VD111` Gate LED current limiter |
| `R99` | `4.7k` | Resistor | Voice 4 | `VD113` Gate LED current limiter |
| `R100` | `2.2M` | Resistor | LFO 1 | Sync differentiator pulldown (`C7`) |
| `R101` | `2.2M` | Resistor | LFO 2 | Sync differentiator pulldown (`C25`) |
| `SW1` | `ON-ON` | SPDT Toggle Switch | Voice 1 | `HALF TIME` (`EIGHTH` / `SIXTEENTH`) |
| `SW2` | `ON-ON` | SPDT Toggle Switch | Voice 2 | `HALF TIME` (`EIGHTH` / `SIXTEENTH`) |
| `SW3` | `ON-ON` | SPDT Toggle Switch | Voice 3 | `HALF TIME` (`EIGHTH` / `SIXTEENTH`) |
| `SW4` | `ON-ON` | SPDT Toggle Switch | Voice 4 | `HALF TIME` (`EIGHTH` / `SIXTEENTH`) |
| `SW5` | `ON-ON-ON` | DPDT Toggle Switch | Voice 1 | `LENGTH` (`7` / `12` / `16`) |
| `SW6` | `ON-ON-ON` | DPDT Toggle Switch | Voice 2 | `LENGTH` (`7` / `12` / `16`) |
| `SW7` | `ON-ON-ON` | DPDT Toggle Switch | Voice 3 | `LENGTH` (`7` / `12` / `16`) |
| `SW8` | `ON-ON-ON` | DPDT Toggle Switch | Voice 4 | `LENGTH` (`7` / `12` / `16`) |
| `SW9` | `KS01-BV` | SPST Momentary Pushbutton | Clear Mode | `MODE` (4-pin dual-lead: pins 1–2 tied, pins 3–4 tied) |
| `SW10` | `Cherry MX` | SPST Momentary Pushbutton | Voice 1 | `TRIG` (houses `VD110`) |
| `SW11` | `Cherry MX` | SPST Momentary Pushbutton | Voice 2 | `TRIG` (houses `VD111`) |
| `SW12` | `Cherry MX` | SPST Momentary Pushbutton | Voice 3 | `TRIG` (houses `VD112`) |
| `SW13` | `Cherry MX` | SPST Momentary Pushbutton | Voice 4 | `TRIG` (houses `VD113`) |
| `SW14` | `ON-ON-ON` | DPDT Toggle Switch | LFO 1 | `LFO1 SYNC` (`QUARTER` / `HALF` / `OFF`) |
| `SW15` | `ON-ON-ON` | DPDT Toggle Switch | LFO 2 | `LFO2 SYNC` (`QUARTER` / `HALF` / `OFF`) |
| `TP1` | `C` | Test Point | Clock | Internal clock generator `DA2A.1` |
| `TP2` | `A` | Test Point | LFO 1 | LFO 1 triangle core `DA1D.14` |
| `TP3` | `B` | Test Point | LFO 2 | LFO 2 triangle core `DA1A.1` |
| `VD1` | `Red LED (3mm)` | LED | LFO 1 | `LFO1 LED` |
| `VD2` | `Red LED (3mm)` | LED | LFO 2 | `LFO2 LED` |
| `VD3` | `Red LED (3mm)` | LED | Clock | `TEMPO LED` |
| `VD4` | `1N5819` | Schottky Diode | Power | `+12V` reverse-polarity protection |
| `VD5` | `1N5819` | Schottky Diode | Power | `-12V` reverse-polarity protection |
| `VD6` | `1N4148` | Signal Diode | Voice 1 | Step-entry OR diode from `VT1.C` |
| `VD7` | `1N4148` | Signal Diode | Voice 3 | Step-entry OR diode from `VT3.C` |
| `VD8` | `1N4148` | Signal Diode | Voice 1 | Feedback isolation diode into `VT5.E` |
| `VD9` | `1N4148` | Signal Diode | Voice 3 | Feedback isolation diode into `VT6.E` |
| `VD10` | `1N4148` | Signal Diode | LFO 1 | DC-restorer negative clamp |
| `VD11` | `1N4148` | Signal Diode | Clock | `VT8.B` reverse-`V_EBO` negative clamp |
| `VD12` | `1N4148` | Signal Diode | Voice 1 | Gate clock-AND diode to `V1_CLK` |
| `VD13` | `1N4148` | Signal Diode | Voice 3 | Gate clock-AND diode to `V3_CLK` |
| `VD14` | `1N4148` | Signal Diode | Voice 2 | Step-entry OR diode from `VT18.C` |
| `VD15` | `1N4148` | Signal Diode | Voice 4 | Step-entry OR diode from `VT20.C` |
| `VD16` | `1N4148` | Signal Diode | LFO 2 | DC-restorer negative clamp |
| `VD17` | `1N4148` | Signal Diode | Voice 2 | Feedback isolation diode into `VT22.E` |
| `VD18` | `1N4148` | Signal Diode | Voice 4 | Feedback isolation diode into `VT23.E` |
| `VD19` | `1N4148` | Signal Diode | Voice 2 | Gate clock-AND diode to `V2_CLK` |
| `VD20` | `1N4148` | Signal Diode | Voice 4 | Gate clock-AND diode to `V4_CLK` |
| `VD110` | `Red LED (1.8mm)` | LED | Voice 1 | `GATE LED` (in `SW10` trigger button) |
| `VD111` | `Red LED (1.8mm)` | LED | Voice 2 | `GATE LED` (in `SW11` trigger button) |
| `VD112` | `Red LED (1.8mm)` | LED | Voice 3 | `GATE LED` (in `SW12` trigger button) |
| `VD113` | `Red LED (1.8mm)` | LED | Voice 4 | `GATE LED` (in `SW13` trigger button) |
| `VT1` | `BC558` | PNP BJT | Voice 1 | Step-entry pass gate |
| `VT2` | `BC548` | NPN BJT | Voice 1 | Clear-mode inhibit driver |
| `VT3` | `BC558` | PNP BJT | Voice 3 | Step-entry pass gate |
| `VT4` | `BC548` | NPN BJT | Voice 3 | Clear-mode inhibit driver |
| `VT5` | `BC558` | PNP BJT | Voice 1 | Feedback loop pass/break switch |
| `VT6` | `BC558` | PNP BJT | Voice 3 | Feedback loop pass/break switch |
| `VT7` | `BC548` | NPN BJT | LFO 1 | Hard-sync integrator reset switch |
| `VT8` | `BC548` | NPN BJT | Clock | `SIXTEENTH` push-pull high-side follower |
| `VT9` | `BC558` | PNP BJT | Clock | `SIXTEENTH` push-pull low-side follower |
| `VT10` | `BC548` | NPN BJT | LFO 1 | DC-restored triangle buffer |
| `VT11` | `BC548` | NPN BJT | LFO 1 | `LFO1 OUT` & LED emitter follower |
| `VT12` | `BC548` | NPN BJT | Voice 1 | `CV OUT` emitter follower |
| `VT13` | `BC548` | NPN BJT | Voice 3 | `CV OUT` emitter follower |
| `VT14` | `BC548` | NPN BJT | Voice 1 | `VD110` Gate LED driver |
| `VT15` | `BC548` | NPN BJT | Voice 3 | `VD112` Gate LED driver |
| `VT16` | `BC548` | NPN BJT | Clock | `VD3` Tempo LED driver |
| `VT17` | `BC548` | NPN BJT | LFO 2 | Hard-sync integrator reset switch |
| `VT18` | `BC558` | PNP BJT | Voice 2 | Step-entry pass gate |
| `VT19` | `BC548` | NPN BJT | Voice 2 | Clear-mode inhibit driver |
| `VT20` | `BC558` | PNP BJT | Voice 4 | Step-entry pass gate |
| `VT21` | `BC548` | NPN BJT | Voice 4 | Clear-mode inhibit driver |
| `VT22` | `BC558` | PNP BJT | Voice 2 | Feedback loop pass/break switch |
| `VT23` | `BC558` | PNP BJT | Voice 4 | Feedback loop pass/break switch |
| `VT24` | `BC548` | NPN BJT | LFO 2 | DC-restored triangle buffer |
| `VT25` | `BC548` | NPN BJT | LFO 2 | `LFO2 OUT` & LED emitter follower |
| `VT26` | `BC548` | NPN BJT | Voice 2 | `CV OUT` emitter follower |
| `VT27` | `BC548` | NPN BJT | Voice 4 | `CV OUT` emitter follower |
| `VT28` | `BC548` | NPN BJT | Voice 2 | `VD111` Gate LED driver |
| `VT29` | `BC548` | NPN BJT | Voice 4 | `VD113` Gate LED driver |
| `X1` | `Mounting Pad` | Grounded Pad | Mechanical | Grounded chassis/mounting pad |
| `X2` | `Mounting Pad` | Grounded Pad | Mechanical | Grounded chassis/mounting pad |
| `XP1` | `Eurorack 10-pin` | 2x5 IDC Male Header | Power | `±12V` Eurorack power input |
| `XS1` | `3.5mm Mono Jack` | Switched Mono Jack | Clock | `CLOCK IN` (normalled to internal clock) |
| `XS2` | `3.5mm Mono Jack` | Switched Mono Jack | Clock | `EIGHTH OUT` |
| `XS3` | `3.5mm Mono Jack` | Switched Mono Jack | Voice 1 | `GATE OUT` |
| `XS4` | `3.5mm Mono Jack` | Switched Mono Jack | Voice 2 | `GATE OUT` |
| `XS5` | `3.5mm Mono Jack` | Switched Mono Jack | Voice 3 | `GATE OUT` |
| `XS6` | `3.5mm Mono Jack` | Switched Mono Jack | Voice 4 | `GATE OUT` |
| `XS7` | `3.5mm Mono Jack` | Switched Mono Jack | LFO 1 | `LFO1 OUT` |
| `XS8` | `3.5mm Mono Jack` | Switched Mono Jack | LFO 2 | `LFO2 OUT` *(labeled `LFO1 OUT` typo on schematic)* |
| `XS9` | `3.5mm Mono Jack` | Switched Mono Jack | Clock | `CLOCK OUT` |
| `XS10` | `3.5mm Mono Jack` | Switched Mono Jack | Clock | `QUARTER OUT` |
| `XS11` | `3.5mm Mono Jack` | Switched Mono Jack | Voice 1 | `CV OUT` |
| `XS12` | `3.5mm Mono Jack` | Switched Mono Jack | Voice 2 | `CV OUT` |
| `XS13` | `3.5mm Mono Jack` | Switched Mono Jack | Voice 3 | `CV OUT` |
| `XS14` | `3.5mm Mono Jack` | Switched Mono Jack | Voice 4 | `CV OUT` |

---

## Pin-to-Pin Netlist

### Pin Naming Convention

- **2-pin passives** (`R6`–`R101`, non-polarized `C*`): `.1`, `.2`
- **Polarized electrolytics** (`C4`, `C5`): `.+`, `.-`
- **Diodes & LEDs** (`VD*`): `.A` (anode), `.K` (cathode)
- **BJTs** (`VT*`): `.B` (base), `.C` (collector), `.E` (emitter)
- **Potentiometers** (`R1`–`R5`): `.CCW`, `.W` (wiper), `.CW`
- **Switches** (`SW*`): `.1`, `.2` (SPST `SW9`–`SW13`); `.1`, `.2`, `.3` (SPDT `SW1`–`SW4`); `.1`–`.6` (DPDT `SW5`–`SW8`, `SW14`–`SW15`)
- **Mono switched jacks** (`XS1`–`XS14`): `.T` (tip), `.S` (sleeve), `.SW` (normalled switch)
- **ICs** (`DA1`–`DA4`, `DD1`–`DD8`) & **Power Header** (`XP1`): pin numbers `.1`–`.N`
- **Test points & mounting pads** (`TP1`–`TP3`, `X1`–`X2`): `.1`

| Net | Connected Pins | Description |
| --- | --- | --- |
| `+12V_RAW` | `XP1.9`, `XP1.10`, `VD4.A` | Unprotected `+12V` power header input |
| `-12V_RAW` | `XP1.1`, `XP1.2`, `VD5.K` | Unprotected `-12V` power header input |
| `POWER_POS_PROT` | `VD4.K`, `R19.1` | Post-Schottky `+12V` rail |
| `POWER_NEG_PROT` | `VD5.A`, `R20.1` | Post-Schottky `-12V` rail |
| `+12V` | `R19.2`, `C4.+`, `C8.1`, `C14.1`, `C16.1`, `C20.1`, `DA1.4`, `DA2.8`, `DA3.4`, `C2.1`, `DD1.16`, `C3.1`, `DD2.16`, `C10.1`, `DD3.16`, `C12.1`, `DD4.16`, `C13.1`, `DD5.16`, `C19.1`, `DD6.16`, `C22.1`, `DD7.16`, `C23.1`, `DD8.16`, `C18.1`, `DA4.16`, `DA4.2`, `R21.1`, `VT8.C`, `VT16.C`, `VT10.C`, `VT11.C`, `VT24.C`, `VT25.C`, `SW9.1`, `SW10.1`, `SW11.1`, `SW12.1`, `SW13.1`, `VT12.C`, `VT13.C`, `VT14.C`, `VT15.C`, `VT26.C`, `VT27.C`, `VT28.C`, `VT29.C` | Regulated/filtered `+12V` supply bus |
| `-12V` | `R20.2`, `C5.-`, `C9.1`, `C15.1`, `C17.1`, `C21.1`, `DA1.11`, `DA2.4`, `DA3.11` | Regulated/filtered `-12V` supply bus |
| `GND` | `XP1.3`, `XP1.4`, `XP1.5`, `XP1.6`, `XP1.7`, `XP1.8`, `C4.-`, `C8.2`, `C5.+`, `C9.2`, `C14.2`, `C15.2`, `C16.2`, `C17.2`, `C20.2`, `C21.2`, `C2.2`, `DD1.8`, `C3.2`, `DD2.8`, `C10.2`, `DD3.8`, `C12.2`, `DD4.8`, `C13.2`, `DD5.8`, `C19.2`, `DD6.8`, `C22.2`, `DD7.8`, `C23.2`, `DD8.8`, `X1.1`, `X2.1`, `C31.2`, `C1.1`, `R6.1`, `XS1.S`, `R26.2`, `VD11.A`, `VT9.C`, `DA4.7`, `C18.2`, `DA4.8`, `DA4.9`, `DA4.15`, `XS9.S`, `XS2.S`, `XS10.S`, `VD3.K`, `R100.1`, `DA1.9`, `DA1.12`, `VD10.A`, `R4.CCW`, `VD1.K`, `XS7.S`, `R101.1`, `DA1.6`, `DA1.3`, `VD16.A`, `R5.CCW`, `VD2.K`, `XS8.S`, `C27.2`, `R16.2`, `R23.2`, `R28.2`, `DD1.6`, `DD1.14`, `DD2.6`, `DD2.14`, `R44.2`, `R50.2`, `XS3.S`, `VD110.K`, `XS11.S`, `C29.2`, `R70.2`, `R72.2`, `R74.2`, `DD3.6`, `DD3.14`, `DD4.6`, `DD4.14`, `R88.2`, `R94.2`, `XS4.S`, `VD111.K`, `XS12.S`, `C28.2`, `R17.2`, `R24.2`, `R29.2`, `DD5.6`, `DD5.14`, `DD6.6`, `DD6.14`, `R45.2`, `R51.2`, `XS5.S`, `VD112.K`, `XS13.S`, `C30.2`, `R71.2`, `R73.2`, `R75.2`, `DD7.6`, `DD7.14`, `DD8.6`, `DD8.14`, `R89.2`, `R95.2`, `XS6.S`, `VD113.K`, `XS14.S` | Ground reference |
| `CLEAR_MODE` | `SW9.2`, `C31.1`, `R9.1`, `R11.1`, `R10.1`, `R12.1`, `R65.1`, `R67.1`, `R66.1`, `R68.1` | Global Clear Mode bus (`+12V` when `SW9` held) |
| `CLK_OSC_INV` | `C1.2`, `DA2.2`, `R3.CCW`, `R3.W` | Internal clock oscillator timing cap node |
| `CLK_R15_NODE` | `R3.CW`, `R15.1` | `TEMPO` rheostat to `R15` series node |
| `CLK_OSC_POS` | `R6.2`, `R8.1`, `DA2.3` | `DA2A` Schmitt trigger positive-feedback node |
| `CLK_OSC_OUT` | `DA2.1`, `R8.2`, `R15.2`, `TP1.1`, `R18.2` | Internal clock square-wave output (`TP1` `C`) |
| `CLOCK_IN_NORM` | `R18.1`, `XS1.SW` | Internal clock normalled to `CLOCK IN` switch |
| `CLOCK_IN_NODE` | `XS1.T`, `R22.1` | `CLOCK IN` jack tip |
| `CLK_CMP_POS` | `R22.2`, `DA2.5` | `DA2B` comparator non-inverting input |
| `CLK_CMP_REF` | `R21.2`, `R26.1`, `DA2.6` | `DA2B` comparator `+2.55V` reference |
| `CLK_CMP_OUT` | `DA2.7`, `R30.1`, `R31.1` | `DA2B` comparator output |
| `CLK_VT8_B` | `R30.2`, `VD11.K`, `VT8.B` | Clamped NPN push-pull base drive |
| `CLK_VT9_B` | `R31.2`, `VT9.B` | PNP push-pull base drive |
| `SIXTEENTH` | `VT8.E`, `VT9.E`, `DA4.1`, `R59.1`, `SW1.3`, `SW2.3`, `SW3.3`, `SW4.3` | Master `0V/+12V` 16th-note clock bus |
| `CLOCK_OUT` | `R59.2`, `XS9.T` | `CLOCK OUT` jack tip |
| `EIGHTH` | `DA4.3`, `R60.1`, `SW1.1`, `SW2.1`, `SW3.1`, `SW4.1` | Divided 8th-note clock bus (`DA4A.Q0`) |
| `EIGHTH_OUT` | `R60.2`, `XS2.T` | `EIGHTH OUT` jack tip |
| `QUARTER` | `DA4.4`, `R61.1`, `R54.1`, `SW14.1`, `SW15.1` | Divided quarter-note clock bus (`DA4A.Q1`) |
| `QUARTER_OUT` | `R61.2`, `XS10.T` | `QUARTER OUT` jack tip |
| `HALF` | `DA4.5`, `SW14.4`, `SW15.4` | Divided half-note clock bus (`DA4A.Q2`) |
| `TEMPO_LED_B` | `R54.2`, `VT16.B` | Tempo LED driver base |
| `TEMPO_LED_E` | `VT16.E`, `R58.1` | Tempo LED driver emitter |
| `TEMPO_LED_A` | `R58.2`, `VD3.A` | Tempo LED anode |
| `V1_TRIG` | `SW10.2`, `C27.1`, `VT1.E`, `VT2.C` | Voice 1 `TRIG` button node |
| `V1_VT1_B` | `R9.2`, `R16.1`, `VT1.B` | Voice 1 step-entry PNP base |
| `V1_VT1_C` | `VT1.C`, `VD6.A` | Voice 1 step-entry diode anode |
| `V1_VT2_B` | `R11.2`, `VT2.B` | Voice 1 clear-mode NPN base |
| `V1_VT5_B` | `VT2.E`, `R23.1`, `VT5.B` | Voice 1 feedback-break PNP base |
| `V1_FB_RAW` | `SW5.2`, `VD8.A` | Voice 1 selected feedback tap |
| `V1_VT5_E` | `VD8.K`, `VT5.E` | Voice 1 feedback PNP emitter |
| `V1_DATA_IN` | `VD6.K`, `VT5.C`, `R28.1`, `DD1.7` | Voice 1 shift-register `DATA_A` input |
| `V1_CLK` | `SW1.2`, `VD12.K`, `DD1.9`, `DD1.1`, `DD2.9`, `DD2.1` | Voice 1 clock bus |
| `V1_LEN_LINK` | `SW5.1`, `SW5.5` | Voice 1 `LENGTH` DPDT internal jumper |
| `V1_STEP1` | `DD1.5`, `R32.2`, `R39.1` | Voice 1 step 1 (`Q1_A`) |
| `V1_STEP3` | `DD1.3`, `R38.1` | Voice 1 step 3 (`Q3_A`) |
| `V1_STEP4` | `DD1.10`, `DD1.15`, `R37.1` | Voice 1 step 4 (`Q4_A` → `DATA_B`) |
| `V1_STEP6` | `DD1.12`, `R36.1` | Voice 1 step 6 (`Q2_B`) |
| `V1_STEP7` | `DD1.11`, `SW5.4` | Voice 1 step 7 (`Q3_B` → `LENGTH 7`) |
| `V1_STEP8` | `DD1.2`, `DD2.7` | Voice 1 step 8 (`Q4_B` → `DD2A.DATA_A`) |
| `V1_STEP12` | `DD2.10`, `DD2.15`, `SW5.6` | Voice 1 step 12 (`Q4_A` → `DATA_B` & `LENGTH 12`) |
| `V1_STEP16` | `DD2.2`, `SW5.3` | Voice 1 step 16 (`Q4_B` → `LENGTH 16`) |
| `V1_GATE_IN` | `R32.1`, `VD12.A`, `DA3.3` | Voice 1 clock-gated buffer input |
| `V1_GATE_BUF` | `DA3.1`, `DA3.2`, `R46.1`, `R47.1` | Voice 1 gate buffer output |
| `V1_GATE_OUT` | `R46.2`, `XS3.T` | Voice 1 `GATE OUT` jack tip |
| `V1_LED_B` | `R47.2`, `VT14.B` | Voice 1 Gate LED driver base |
| `V1_LED_E` | `VT14.E`, `R55.1` | Voice 1 Gate LED driver emitter |
| `V1_LED_A` | `R55.2`, `VD110.A` | Voice 1 Gate LED anode |
| `V1_CV_SUM` | `R36.2`, `R37.2`, `R38.2`, `R39.2`, `R44.1`, `VT12.B` | Voice 1 4-bit DAC summing node |
| `V1_CV_BUF` | `VT12.E`, `R50.1`, `R52.1` | Voice 1 CV buffer emitter |
| `V1_CV_OUT` | `R52.2`, `XS11.T` | Voice 1 `CV OUT` jack tip |
| `V2_TRIG` | `SW11.2`, `C29.1`, `VT18.E`, `VT19.C` | Voice 2 `TRIG` button node |
| `V2_VT18_B` | `R65.2`, `R70.1`, `VT18.B` | Voice 2 step-entry PNP base |
| `V2_VT18_C` | `VT18.C`, `VD14.A` | Voice 2 step-entry diode anode |
| `V2_VT19_B` | `R67.2`, `VT19.B` | Voice 2 clear-mode NPN base |
| `V2_VT22_B` | `VT19.E`, `R72.1`, `VT22.B` | Voice 2 feedback-break PNP base |
| `V2_FB_RAW` | `SW6.2`, `VD17.A` | Voice 2 selected feedback tap |
| `V2_VT22_E` | `VD17.K`, `VT22.E` | Voice 2 feedback PNP emitter |
| `V2_DATA_IN` | `VD14.K`, `VT22.C`, `R74.1`, `DD3.7` | Voice 2 shift-register `DATA_A` input |
| `V2_CLK` | `SW2.2`, `VD19.K`, `DD3.9`, `DD3.1`, `DD4.9`, `DD4.1` | Voice 2 clock bus |
| `V2_LEN_LINK` | `SW6.1`, `SW6.5` | Voice 2 `LENGTH` DPDT internal jumper |
| `V2_STEP1` | `DD3.5`, `R78.2`, `R83.1` | Voice 2 step 1 (`Q1_A`) |
| `V2_STEP3` | `DD3.3`, `R82.1` | Voice 2 step 3 (`Q3_A`) |
| `V2_STEP4` | `DD3.10`, `DD3.15`, `R81.1` | Voice 2 step 4 (`Q4_A` → `DATA_B`) |
| `V2_STEP6` | `DD3.12`, `R80.1` | Voice 2 step 6 (`Q2_B`) |
| `V2_STEP7` | `DD3.11`, `SW6.4` | Voice 2 step 7 (`Q3_B` → `LENGTH 7`) |
| `V2_STEP8` | `DD3.2`, `DD4.7` | Voice 2 step 8 (`Q4_B` → `DD4A.DATA_A`) |
| `V2_STEP12` | `DD4.10`, `DD4.15`, `SW6.6` | Voice 2 step 12 (`Q4_A` → `DATA_B` & `LENGTH 12`) |
| `V2_STEP16` | `DD4.2`, `SW6.3` | Voice 2 step 16 (`Q4_B` → `LENGTH 16`) |
| `V2_GATE_IN` | `R78.1`, `VD19.A`, `DA3.5` | Voice 2 clock-gated buffer input |
| `V2_GATE_BUF` | `DA3.7`, `DA3.6`, `R90.1`, `R91.1` | Voice 2 gate buffer output |
| `V2_GATE_OUT` | `R90.2`, `XS4.T` | Voice 2 `GATE OUT` jack tip |
| `V2_LED_B` | `R91.2`, `VT28.B` | Voice 2 Gate LED driver base |
| `V2_LED_E` | `VT28.E`, `R98.1` | Voice 2 Gate LED driver emitter |
| `V2_LED_A` | `R98.2`, `VD111.A` | Voice 2 Gate LED anode |
| `V2_CV_SUM` | `R80.2`, `R81.2`, `R82.2`, `R83.2`, `R88.1`, `VT26.B` | Voice 2 4-bit DAC summing node |
| `V2_CV_BUF` | `VT26.E`, `R94.1`, `R96.1` | Voice 2 CV buffer emitter |
| `V2_CV_OUT` | `R96.2`, `XS12.T` | Voice 2 `CV OUT` jack tip |
| `V3_TRIG` | `SW12.2`, `C28.1`, `VT3.E`, `VT4.C` | Voice 3 `TRIG` button node |
| `V3_VT3_B` | `R10.2`, `R17.1`, `VT3.B` | Voice 3 step-entry PNP base |
| `V3_VT3_C` | `VT3.C`, `VD7.A` | Voice 3 step-entry diode anode |
| `V3_VT4_B` | `R12.2`, `VT4.B` | Voice 3 clear-mode NPN base |
| `V3_VT6_B` | `VT4.E`, `R24.1`, `VT6.B` | Voice 3 feedback-break PNP base |
| `V3_FB_RAW` | `SW7.2`, `VD9.A` | Voice 3 selected feedback tap |
| `V3_VT6_E` | `VD9.K`, `VT6.E` | Voice 3 feedback PNP emitter |
| `V3_DATA_IN` | `VD7.K`, `VT6.C`, `R29.1`, `DD5.7` | Voice 3 shift-register `DATA_A` input |
| `V3_CLK` | `SW3.2`, `VD13.K`, `DD5.9`, `DD5.1`, `DD6.9`, `DD6.1` | Voice 3 clock bus |
| `V3_LEN_LINK` | `SW7.1`, `SW7.5` | Voice 3 `LENGTH` DPDT internal jumper |
| `V3_STEP1` | `DD5.5`, `R33.2`, `R43.1` | Voice 3 step 1 (`Q1_A`) |
| `V3_STEP3` | `DD5.3`, `R42.1` | Voice 3 step 3 (`Q3_A`) |
| `V3_STEP4` | `DD5.10`, `DD5.15`, `R41.1` | Voice 3 step 4 (`Q4_A` → `DATA_B`) |
| `V3_STEP6` | `DD5.12`, `R40.1` | Voice 3 step 6 (`Q2_B`) |
| `V3_STEP7` | `DD5.11`, `SW7.4` | Voice 3 step 7 (`Q3_B` → `LENGTH 7`) |
| `V3_STEP8` | `DD5.2`, `DD6.7` | Voice 3 step 8 (`Q4_B` → `DD6A.DATA_A`) |
| `V3_STEP12` | `DD6.10`, `DD6.15`, `SW7.6` | Voice 3 step 12 (`Q4_A` → `DATA_B` & `LENGTH 12`) |
| `V3_STEP16` | `DD6.2`, `SW7.3` | Voice 3 step 16 (`Q4_B` → `LENGTH 16`) |
| `V3_GATE_IN` | `R33.1`, `VD13.A`, `DA3.10` | Voice 3 clock-gated buffer input |
| `V3_GATE_BUF` | `DA3.8`, `DA3.9`, `R48.1`, `R49.1` | Voice 3 gate buffer output |
| `V3_GATE_OUT` | `R48.2`, `XS5.T` | Voice 3 `GATE OUT` jack tip |
| `V3_LED_B` | `R49.2`, `VT15.B` | Voice 3 Gate LED driver base |
| `V3_LED_E` | `VT15.E`, `R56.1` | Voice 3 Gate LED driver emitter |
| `V3_LED_A` | `R56.2`, `VD112.A` | Voice 3 Gate LED anode |
| `V3_CV_SUM` | `R40.2`, `R41.2`, `R42.2`, `R43.2`, `R45.1`, `VT13.B` | Voice 3 4-bit DAC summing node |
| `V3_CV_BUF` | `VT13.E`, `R51.1`, `R53.1` | Voice 3 CV buffer emitter |
| `V3_CV_OUT` | `R53.2`, `XS13.T` | Voice 3 `CV OUT` jack tip |
| `V4_TRIG` | `SW13.2`, `C30.1`, `VT20.E`, `VT21.C` | Voice 4 `TRIG` button node |
| `V4_VT20_B` | `R66.2`, `R71.1`, `VT20.B` | Voice 4 step-entry PNP base |
| `V4_VT20_C` | `VT20.C`, `VD15.A` | Voice 4 step-entry diode anode |
| `V4_VT21_B` | `R68.2`, `VT21.B` | Voice 4 clear-mode NPN base |
| `V4_VT23_B` | `VT21.E`, `R73.1`, `VT23.B` | Voice 4 feedback-break PNP base |
| `V4_FB_RAW` | `SW8.2`, `VD18.A` | Voice 4 selected feedback tap |
| `V4_VT23_E` | `VD18.K`, `VT23.E` | Voice 4 feedback PNP emitter |
| `V4_DATA_IN` | `VD15.K`, `VT23.C`, `R75.1`, `DD7.7` | Voice 4 shift-register `DATA_A` input |
| `V4_CLK` | `SW4.2`, `VD20.K`, `DD7.9`, `DD7.1`, `DD8.9`, `DD8.1` | Voice 4 clock bus |
| `V4_LEN_LINK` | `SW8.1`, `SW8.5` | Voice 4 `LENGTH` DPDT internal jumper |
| `V4_STEP1` | `DD7.5`, `R79.2`, `R87.1` | Voice 4 step 1 (`Q1_A`) |
| `V4_STEP3` | `DD7.3`, `R86.1` | Voice 4 step 3 (`Q3_A`) |
| `V4_STEP4` | `DD7.10`, `DD7.15`, `R85.1` | Voice 4 step 4 (`Q4_A` → `DATA_B`) |
| `V4_STEP6` | `DD7.12`, `R84.1` | Voice 4 step 6 (`Q2_B`) |
| `V4_STEP7` | `DD7.11`, `SW8.4` | Voice 4 step 7 (`Q3_B` → `LENGTH 7`) |
| `V4_STEP8` | `DD7.2`, `DD8.7` | Voice 4 step 8 (`Q4_B` → `DD8A.DATA_A`) |
| `V4_STEP12` | `DD8.10`, `DD8.15`, `SW8.6` | Voice 4 step 12 (`Q4_A` → `DATA_B` & `LENGTH 12`) |
| `V4_STEP16` | `DD8.2`, `SW8.3` | Voice 4 step 16 (`Q4_B` → `LENGTH 16`) |
| `V4_GATE_IN` | `R79.1`, `VD20.A`, `DA3.12` | Voice 4 clock-gated buffer input |
| `V4_GATE_BUF` | `DA3.14`, `DA3.13`, `R92.1`, `R93.1` | Voice 4 gate buffer output |
| `V4_GATE_OUT` | `R92.2`, `XS6.T` | Voice 4 `GATE OUT` jack tip |
| `V4_LED_B` | `R93.2`, `VT29.B` | Voice 4 Gate LED driver base |
| `V4_LED_E` | `VT29.E`, `R99.1` | Voice 4 Gate LED driver emitter |
| `V4_LED_A` | `R99.2`, `VD113.A` | Voice 4 Gate LED anode |
| `V4_CV_SUM` | `R84.2`, `R85.2`, `R86.2`, `R87.2`, `R89.1`, `VT27.B` | Voice 4 4-bit DAC summing node |
| `V4_CV_BUF` | `VT27.E`, `R95.1`, `R97.1` | Voice 4 CV buffer emitter |
| `V4_CV_OUT` | `R97.2`, `XS14.T` | Voice 4 `CV OUT` jack tip |
| `LFO1_SYNC_LINK` | `SW14.3`, `SW14.5` | LFO 1 `SYNC` DPDT internal jumper |
| `LFO1_SYNC_IN` | `SW14.2`, `C7.1` | LFO 1 selected sync clock |
| `LFO1_SYNC_DIFF` | `C7.2`, `R100.2`, `R25.1` | LFO 1 differentiated sync pulse |
| `LFO1_VT7_B` | `R25.2`, `VT7.B` | LFO 1 reset transistor base |
| `LFO1_VT7_C` | `VT7.C`, `R27.1` | LFO 1 reset discharge resistor node |
| `LFO1_SCHMITT_POS` | `DA1.10`, `R7.1`, `R14.1` | LFO 1 `DA1C` Schmitt trigger `+` input |
| `LFO1_SQ` | `DA1.8`, `R7.2`, `R13.1` | LFO 1 `DA1C` Schmitt square output |
| `LFO1_R13_NODE` | `R13.2`, `R1.CCW`, `R1.W` | LFO 1 `R13` to `LFO1 FREQ` rheostat |
| `LFO1_INT_IN` | `R1.CW`, `DA1.13`, `C6.1`, `VT7.E` | LFO 1 `DA1D` integrator virtual ground |
| `LFO1_TRI` | `DA1.14`, `C6.2`, `R27.2`, `TP2.1`, `R14.2`, `C11.1` | LFO 1 triangle core output (`TP2` `A`) |
| `LFO1_CLAMP` | `C11.2`, `VD10.K`, `VT10.B` | LFO 1 DC-restored unipolar triangle |
| `LFO1_VT10_E` | `VT10.E`, `R4.CW` | LFO 1 buffer emitter to `LFO1 DEPTH` top |
| `LFO1_DEPTH_W` | `R4.W`, `VT11.B` | LFO 1 `DEPTH` wiper to output follower |
| `LFO1_BUF_OUT` | `VT11.E`, `R35.1`, `R34.1` | LFO 1 output follower emitter |
| `LFO1_OUT` | `R35.2`, `XS7.T` | `LFO1 OUT` jack tip |
| `LFO1_LED_A` | `R34.2`, `VD1.A` | `LFO1 LED` anode |
| `LFO2_SYNC_LINK` | `SW15.3`, `SW15.5` | LFO 2 `SYNC` DPDT internal jumper |
| `LFO2_SYNC_IN` | `SW15.2`, `C25.1` | LFO 2 selected sync clock |
| `LFO2_SYNC_DIFF` | `C25.2`, `R101.2`, `R64.1` | LFO 2 differentiated sync pulse |
| `LFO2_VT17_B` | `R64.2`, `VT17.B` | LFO 2 reset transistor base |
| `LFO2_VT17_C` | `VT17.C`, `R69.1` | LFO 2 reset discharge resistor node |
| `LFO2_SCHMITT_POS` | `DA1.5`, `R57.1`, `R63.1` | LFO 2 `DA1B` Schmitt trigger `+` input |
| `LFO2_SQ` | `DA1.7`, `R57.2`, `R62.1` | LFO 2 `DA1B` Schmitt square output |
| `LFO2_R62_NODE` | `R62.2`, `R2.CW` | LFO 2 `R62` to `LFO2 FREQ` rheostat |
| `LFO2_INT_IN` | `R2.CCW`, `R2.W`, `DA1.2`, `C24.1`, `VT17.E` | LFO 2 `DA1A` integrator virtual ground |
| `LFO2_TRI` | `DA1.1`, `C24.2`, `R69.2`, `TP3.1`, `R63.2`, `C26.1` | LFO 2 triangle core output (`TP3` `B`) |
| `LFO2_CLAMP` | `C26.2`, `VD16.K`, `VT24.B` | LFO 2 DC-restored unipolar triangle |
| `LFO2_VT24_E` | `VT24.E`, `R5.CW` | LFO 2 buffer emitter to `LFO2 DEPTH` top |
| `LFO2_DEPTH_W` | `R5.W`, `VT25.B` | LFO 2 `DEPTH` wiper to output follower |
| `LFO2_BUF_OUT` | `VT25.E`, `R77.1`, `R76.1` | LFO 2 output follower emitter |
| `LFO2_OUT` | `R77.2`, `XS8.T` | `LFO2 OUT` jack tip |
| `LFO2_LED_A` | `R76.2`, `VD2.A` | `LFO2 LED` anode |
| `NC` | `DA4.6`, `DA4.10`, `DA4.11`, `DA4.12`, `DA4.13`, `DA4.14`, `DD1.4`, `DD1.13`, `DD2.5`, `DD2.4`, `DD2.3`, `DD2.13`, `DD2.12`, `DD2.11`, `DD3.4`, `DD3.13`, `DD4.5`, `DD4.4`, `DD4.3`, `DD4.13`, `DD4.12`, `DD4.11`, `DD5.4`, `DD5.13`, `DD6.5`, `DD6.4`, `DD6.3`, `DD6.13`, `DD6.12`, `DD6.11`, `DD7.4`, `DD7.13`, `DD8.5`, `DD8.4`, `DD8.3`, `DD8.13`, `DD8.12`, `DD8.11`, `SW14.6`, `SW15.6`, `XS2.SW`, `XS3.SW`, `XS4.SW`, `XS5.SW`, `XS6.SW`, `XS7.SW`, `XS8.SW`, `XS9.SW`, `XS10.SW`, `XS11.SW`, `XS12.SW`, `XS13.SW`, `XS14.SW` | Intentionally unconnected IC outputs, `LFO SYNC OFF` switch throws, and output jack switch contacts |

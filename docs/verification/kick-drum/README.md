# Kick Drum — Breadboard Verification Guide (Erica Synths EDU Labor)

> **Goal**: Verify the rebuilt Konstruct-8 **Kick Drum** **Voice** (`modules/kick-drum/`) on a solderless breadboard using your **Erica Synths mki x es.EDU DIY Labor (Assembled)**, loose potentiometers, and standard through-hole parts — confirming the core synthesis topology, `1× TL074` op-amp consolidation, `SW1` (`SWEEP`), `SW2` (manual `TRIG` OR), `+12V` `ACC` normalling, and all 7 potentiometer wirings (including the flipped CW-bright `TONE` pot) before ordering prototype PCBs.  
> **Primary Sources**: [`shared/circuits/kick_drum.py`](../../../shared/circuits/kick_drum.py), [`shared/circuits/blocks.py`](../../../shared/circuits/blocks.py), [`modules/kick-drum/kicad/kick_drum.net`](../../../modules/kick-drum/kicad/kick_drum.net), [`docs/specs/kick-drum.md`](../../specs/kick-drum.md), and [`docs/research/standalone-modules-vs-reference-schematics.md`](../../research/standalone-modules-vs-reference-schematics.md).  
> **Full KiCad Schematic (A3 Vector SVG)**: [`schematics/kick_drum_full.svg`](schematics/kick_drum_full.svg) *(plus stage-by-stage annotated KiCad crops embedded inside Stages 0–5A below)*.

---

## 1. Verification Strategy & Breadboard Scope

![Kick Drum Verification Roadmap and Breadboard Signal Flow](images/01_verification_roadmap_and_signal_flow.png)

Instead of wiring all ~93 parts at once, this guide builds the Kick Drum in **four incremental, testable stages** (starting with the resonator so you hear a clean kick boom on Stage 1), followed by an optional **Stage 5** to empirically validate open pre-fabrication audit findings on your bench.

### Included vs. Omitted for Core Breadboard Bring-Up

| Subsystem / Parts | Breadboard Status | Rationale |
| --- | --- | --- |
| **Power Entry** (`J_PWR`, `VD1`/`VD2` `B5819W`, `R14`/`R15` `10Ω`, `C3`/`C4`) | **Omitted** | Handled by the Labor's built-in overcurrent-protected `±12V` & `GND` supply. Keep `C6`/`C7` (`100nF`) right at `U1` supply pins 4 & 11 (and optionally `C1`/`C2` `47µF / 35V` on the rails). |
| **Dual-Rail Input Clamps** (`VD3` `ACC`, `VD5` `PITCH CV`) | **Omitted** | Note: the schematic part is **`BAT54S`** (dual series Schottky to `+12V`/`GND`, not `BAT45S`). Safe to omit when feeding inputs from the Labor's `0V..+10V` unipolar `CV`/`EG`/`OSC` outputs. *(If patching bipolar external Eurorack CV later, add a temporary `1N4148` with anode to `GND` and cathode to the signal node.)* |
| **Core Analog Voice** (`U1` `TL074`, `VT1`–`VT5`, `VD4`, `VD6`–`VD9`, `R8`–`R31`, `C5`, `C8A`/`C8B`, `C9`–`C13`) | **Included (Stages 1–4)** | Verifies the bridged-T resonator, decay loop, pitch-sweep envelope, beater click, tone LPF, and diode soft-clipper. |
| **All 7 Potentiometers & Switches** (`R1`–`R7`, `SW1` `SWEEP`, `SW2` `TRIG` + `R32`/`R33`/`C5B`/`VD10`/`VD11`, `R34` `100k` `ACC` normal) | **Included (Stages 1–4)** | Verifies every pot rotation (`CW = MORE`), the flipped CW-bright `R6` (`TONE`) wiring, `SW1` parallel `C8B` switching, and `SW2` diode-OR trigger behavior. |
| **Buffered Trigger LED** (`R35`–`R38`, `VD12`, `C14`, `VT6`, `D_TRIG`) | **Deferred to Stage 5A** | Omitted in Stages 1–4 so baseline `TRIG_PULSE` (`TP5`) and `C8` are completely unloaded; explicitly A/B tested in Stage 5A to reproduce and validate the fix for the CRITICAL `C14` loading audit issue. |
| **Reverse `V_EBO` Protection** (`VD13`, `VD14`, `VD15`) | **Deferred to Stage 5B** | Omitted in Stages 1–4 core bring-up; tested in Stage 5B before PCB fabrication. |

---

## 2. Breadboard BOM & Erica Synths Labor Prep

### 2.1 Through-Hole (THT) Parts Checklist

> [!TIP]
> **Breadboard-Friendly Substitutions**: You do not need exact 1% SMD values to verify the core circuit topology. Standard 5% E12/E24 THT resistors and film/ceramic capacitors work great for the values noted below.

| Stage | Qty | Schematic Ref(s) | Exact Spec (PCB) | Breadboard THT Equivalent / Notes |
| :---: | :---: | --- | --- | --- |
| **0** | 1 | `U1` | `TL074H` (`SOIC-14`) | **`1× TL074CN` / `TL074IN` (`DIP-14`)** *(or `2× TL072` `DIP-8` using the pin map in Section 3)* |
| **0** | 2 | `C6`, `C7` | `100nF` (`0603` X7R) | **`2× 100nF` (`104`) ceramic** across `U1` pins 4 & 11 to `GND` |
| **0** | *(opt 2)* | `C1`, `C2` | `47µF / 35V` elec | `2× 47µF` (`>=16V`) electrolytic on breadboard rails (optional; Labor already filters rails) |
| **1** | 2 | `C10`, `C11` | `15nF` (`0805` C0G) | **`2× 15nF` (`153`) film or C0G/NP0 ceramic** (avoid low-grade Z5U/Y5V if possible; `10nF` works in a pinch with higher pitch) |
| **1** | 1 | `R25` | `1M` | `1× 1M` (`1/4W` THT) |
| **1** | 1 | `R2` | `B250k` pot (`PITCH`) | **`B250k` linear pot** (or `B100k`/`B500k` for functional test; shifts base pitch floor) |
| **1** | 1 | `R27` | `10k` | `1× 10k` |
| **1** | 2 | `R29`, `R30` | `47k` | `2× 47k` |
| **1** | 1 | `R1` | `B1M` pot (`DECAY`) | **`B1M` linear pot** |
| **1** | 1 | `R28` | `470k` | `1× 470k` |
| **1** | 1 | `R21` | `100k` | `1× 100k` |
| **1** | 1 | `R22` | `14k` | `1× 14k` *(or **`15k` E12/E24** — `+6%` resonator drive, completely fine)* |
| **2** | 4 | `R8`, `R11`, `R13`, `R33`, `R34` | `100k` | **`5× 100k`** (`R8`, `R11`, `R13`, `R33`, `R34`) |
| **2** | 1 | `R9` | `33k` | `1× 33k` |
| **2** | 1 | `R10` | `39k` | `1× 39k` |
| **2** | 2 | `C5`, `C5B` | `10nF` (`0805` C0G) | `2× 10nF` (`103`) film or ceramic |
| **2** | 3 | `VD9`, `VD10`, `VD11` | `1N4148WS` | `3× 1N4148` (`DO-35`) |
| **2** | 2 | `R12`, `R32` | `1k` | `2× 1k` |
| **2** | 1 | `R16` | `22k` | `1× 22k` |
| **2** | 1 | `R17` | `120k` | `1× 120k` |
| **2** | 1 | `VT1` | `BC858B` (PNP) | **`1× BC558B`** (`TO-92` PNP — see `2N3906` pinout warning in Section 3!) |
| **2** | 1 | `VT2` | `BC848B` (NPN) | **`1× BC548B`** (`TO-92` NPN — see `2N3904` pinout warning in Section 3!) |
| **2** | 1 | `SW2` | `TS-1112F` tact NO | Momentary push-button (or tactile switch on breadboard) |
| **3** | 2 | `C8A`, `C8B` | `220nF` WIMA MKS2 | **`2× 220nF` (`224`) film** (film preferred over ceramic so capacitance stays linear across `0–6V`) |
| **3** | 1 | `SW1` | `2MS1` SPDT `ON-ON` | `1×` SPDT toggle switch (or jumper wire between `GND` and `PITCH_ENV_CAP` during breadboard test) |
| **3** | 2 | `VD4`, `VD6` | `1N4148WS` | `2× 1N4148` (`DO-35`) |
| **3** | 1 | `R18` | `10k` | `1× 10k` |
| **3** | 1 | `R5` | `B100k` pot (`TUNE DECAY`) | `B100k` linear pot |
| **3** | 1 | `VT3` | `BC858B` (PNP) | `1× BC558B` (`TO-92` PNP) |
| **3** | 1 | `R20` | `1k` | `1× 1k` |
| **3** | 1 | `R3` | `B100k` pot (`PITCH CV`) | `B100k` linear pot |
| **3** | 2 | `VT4`, `VT5` | `BC848B` (NPN) | `2× BC548B` (`TO-92` NPN) |
| **3** | 1 | `C9` | `5.6nF` (`0805` C0G) | `1× 5.6nF` (`562`, or `4.7nF` for slightly snappier click) |
| **3** | 2 | `R23`, `R19` | `1M`, `100k` | `1× 1M` (`R23`), `1× 100k` (`R19`) |
| **3** | 1 | `R24` | `2k` | `1× 2k` *(or **`2.2k` E12/E24**)* |
| **3** | 1 | `R4` | `B10k` pot (`TUNE DEPTH`) | `B10k` linear pot |
| **4** | 1 | `R6` | `B50k` pot (`TONE`) | `B50k` linear pot |
| **4** | 1 | `C12` | `15nF` (`0805` C0G) | `1× 15nF` (`153`) film or ceramic |
| **4** | 1 | `R31` | `33k` | `1× 33k` |
| **4** | 1 | `R7` | `A100k` pot (`DISTORTION`) | `A100k` log/audio pot *(or `B100k` for functional test — sweep feels steeper near CCW)* |
| **4** | 1 | `C13` | `3.3nF` (`0805` C0G) | `1× 3.3nF` (`332`) film or ceramic |
| **4** | 2 | `VD7`, `VD8` | `1N4148WS` | `2× 1N4148` (`DO-35`) |
| **4** | 1 | `R26` | `1k` | `1× 1k` (output protection resistor) |
| **5A** | *(opt)* | `R35`–`R38`, `VD12`, `C14`, `VT6`, `D_TRIG` | `100R`, `33k`, `470R`, `1k`, `1N4148`, `1µF`, `BC848B`, `3mm LED` | Plus candidate fix parts (`2.2k` resistor, `100nF` cap, `330k` resistor) |
| **5B** | *(opt)* | `VD13`, `VD14`, `VD15` | `1N4148WS` ×2, `B5819W` ×1 | `2× 1N4148`, `1× 1N5819` (or `1N4148` for low-leakage comparison) |

### 2.2 Mapping the Erica Synths Labor Utilities

Your assembled **Erica Synths mki x es.EDU Labor** eliminates all external lab gear for core bring-up:

1. **Power Supply (`+12V`, `GND`, `-12V`)**: Use the Labor's short-circuit-protected power header to feed your breadboard rails. Always power **OFF** before inserting `U1` or moving components.
2. **Hands-Free Clock (`OSC`)**: Set the Labor's built-in oscillator (`OSC`) to **LFO range, square/pulse output (~1–2 Hz)** and jumper it into `TRIG_IN` (or temporary `C5` in Stage 1). That gives you a steady kick pulse every half-second while keeping both hands free for probing and turning pots!
3. **Manual Gate / CV (`EG` / `CV`)**: Use the Labor's buffered **`CV`** pot (`0V..+10V`) to sweep `PITCH_CV_IN` in Stage 3 and test `+5V` accented vs `0V` unaccented switching on `ACC_IN` in Stage 2.
4. **Audio Monitoring (`AMP` / `OUT`)**: Connect `AUDIO_OUT` (after the `1k` resistor `R26` — or after temporary `1k` on `TP2` in Stage 1) to the Labor's **`AMP` / `OUT` input**. **Start with the Labor `AMP` volume turned low**, because the Kick Drum outputs `~8–12 Vpp` natively.
5. **16-Slot Interfacing Deck + Overflow Pots**: The Labor interfacing bay holds modular pots/jacks/switches on pin headers. Because the Kick Drum uses **7 pots + 2 switches**, mount what fits comfortably in the Labor's interface slots and wire the remaining pots into a small secondary breadboard or via solid-core jumper leads (soldered/crimped to the pot lugs).
6. **Oscilloscope / Labor Scope (if fitted)**: If you have a bench scope or Labor Scope, clip its ground lead to `GND` and probe `TP1`–`TP6` directly (`1×` or `10×` probe). Note: avoid probing `T_MID` (`R2` wiper) directly with a `1×` probe, as probe capacitance detunes the bridged-T tank.

---

## 3. Component Pinouts & Potentiometer Wiring Reference

### 3.1 IC, BJT & Diode Pinouts

![Kick Drum Component Pinouts Workbench Card](images/02_component_pinouts_card.png)

> [!CAUTION]
> **Check Your Transistor Part Numbers Before Power-On!**  
> `BC548B` (NPN) and `BC558B` (PNP) have **`1=Collector, 2=Base, 3=Emitter`** when looking at the **flat face with legs pointing down**.  
> Common North American substitutes **`2N3904` (NPN) and `2N3906` (PNP) are REVERSED (`1=Emitter, 2=Base, 3=Collector`)**! If you substitute `2N3904`/`2N3906`, rotate the package `180°` (flat face away from you) so `C`, `B`, and `E` land in the right rows.

#### `U1` (`TL074` DIP-14) Pin Assignment Table

| Pin | TL074 Function | Kick Drum Net | Stage | Fallback (`2× TL072` DIP-8) |
| :---: | --- | --- | :---: | --- |
| **1** | `1OUT` | `RES_OUT` (**`TP2`**) | Stage 1 | `DA1` Pin 1 |
| **2** | `1IN-` | `RES_INV_IN` (`C10.1`, `R25.1`) | Stage 1 | `DA1` Pin 2 |
| **3** | `1IN+` | `RES_TRIG_IN` (`R21.2`, `R22.1`) | Stage 1 | `DA1` Pin 3 |
| **4** | `VCC+` | **`+12V`** (+ `C6` `100nF` to `GND`) | Stage 0 | `DA1` & `DA2` Pin 8 |
| **5** | `2IN+` | `GND` | Stage 1 | `DA1` Pin 5 |
| **6** | `2IN-` | `DECAY_INV_IN` (`R29.2`, `R30.1`, `R1.2+3`) | Stage 1 | `DA1` Pin 6 |
| **7** | `2OUT` | `DECAY_FB_OUT` (**`TP3`**, `R30.2`, `R1.1`, `R28.1`) | Stage 1 | `DA1` Pin 7 |
| **8** | `3OUT` | `DIST_OUT` (**`TP6`**, `R7.2+3`, `C13.2`, `VD7.K`, `VD8.A`, `R26.1`) | Stage 4 | `DA2` Pin 1 |
| **9** | `3IN-` | `DIST_INV_IN` (`R31.1`, `R7.1`, `C13.1`, `VD7.A`, `VD8.K`) | Stage 4 | `DA2` Pin 2 |
| **10** | `3IN+` | `TONE_OUT` (`R6.3`, `C12.1`) | Stage 4 | `DA2` Pin 3 |
| **11** | `VCC-` | **`-12V`** (+ `C7` `100nF` to `GND`) | Stage 0 | `DA1` & `DA2` Pin 4 |
| **12** | `4IN+` | `TRIG_DIFF` (`C5.2`, `R10.1`, `VD9.K`, `VD11.K`) | Stage 2 | `DA2` Pin 5 |
| **13** | `4IN-` | `TRIG_THRESH` (`R11.2`, `R9.1`, `~2.98V`) | Stage 2 | `DA2` Pin 6 |
| **14** | `4OUT` | `TRIG_COMP_OUT` (**`TP1`**, `R13.1`) | Stage 2 | `DA2` Pin 7 |

### 3.2 Potentiometer Wiring & Pre-Wiring Multimeter Check

![Kick Drum Potentiometer Wiring Guide](images/03_potentiometer_wiring_guide.png)

> [!IMPORTANT]
> **Pre-Wiring Multimeter Sanity Check (Takes 30 Seconds, Saves Hours)**  
> Whether using Erica Synths Labor pot daughterboards or loose 9 mm pots, orient the pot **shaft facing you, pins pointing DOWN**:
> - **Pin 1** = Left (`CCW` end)
> - **Pin 2** = Center (`W`, wiper)
> - **Pin 3** = Right (`CW` end)
>
> Confirm with your multimeter in Ω mode *before* plugging wires:
> 1. Turn shaft **full CCW**: `R(Pin 1 ↔ Pin 2)` should read `~0 Ω`; `R(Pin 2 ↔ Pin 3)` should read full rated value.
> 2. Turn shaft **full CW**: `R(Pin 2 ↔ Pin 3)` should read `~0 Ω`; `R(Pin 1 ↔ Pin 2)` should read full rated value.

Every potentiometer below is wired so **CW = MORE** (more decay, higher pitch, more CV, deeper sweep, longer sweep, brighter tone, more distortion):

| Ref | Panel Label | Taper / Value | Wiring Mode | Pin 1 (`CCW`) | Pin 2 (`Wiper`) | Pin 3 (`CW`) | Full CCW → Full CW Behavior |
| :---: | --- | :---: | --- | --- | --- | --- | --- |
| **`R1`** | `DECAY` | `B1M` | Rheostat (`2+3` tied) | `DECAY_FB_OUT` (`U1B.7`) | `DECAY_INV_IN` (`U1B.6`) | *(tied to Pin 2)* | `0 Ω` (short thump) → `1 MΩ` (`\|\| 47k`, near self-oscillation) |
| **`R2`** | `PITCH` | `B250k` | Rheostat (`1+2` tied) | `T_MID` (`C10`/`C11` mid) | *(tied to Pin 1)* | `PITCH_BOT` (`R27` `10k` to `GND`) | `250 kΩ` (`~21 Hz` low) → `0 Ω` (`~106 Hz` high) |
| **`R3`** | `PITCH CV` | `B100k` | Voltage Divider | `GND` | `PITCH_CV_BASE` (`VT3.B`) | `PITCH_CV_POT` (`R20` `1k` from `PITCH_CV_IN`) | `0%` CV → `100%` CV floor |
| **`R4`** | `TUNE DEPTH` | `B10k` | Rheostat (`1+2` tied) | `TUNE_DEPTH_TOP` (`R24` `2k` from `VT5.E`) | *(tied to Pin 1)* | `GND` | `10 kΩ` (minimal drop) → `0 Ω` (max pitch sweep) |
| **`R5`** | `TUNE DECAY` | `B100k` | Rheostat (`2+3` tied) | `TUNE_DECAY_TOP` (`R18` `10k` from `C8A/B`) | `TUNE_DECAY_BOT` (`VT3.E`, or `VD15.A` in Stage 5B) | *(tied to Pin 2)* | `0 Ω` (`~2.2 ms` fast) → `100 kΩ` (`~24 ms` SHORT / `~48 ms` LONG) |
| **`R6`** | `TONE` *(Flipped!)* | `B50k` | Rheostat (`1+2` tied) | `RES_OUT` (`U1A.1`) | *(tied to Pin 1)* | `TONE_OUT` (`C12` `15nF` to `GND`, `U1C.10`) | `50 kΩ` (`f_c ≈ 212 Hz` darkest) → `0 Ω` (bright, **intentional rebuild fix vs. `EDUKICK2.sch`**) |
| **`R7`** | `DISTORTION` | `A100k` | Rheostat (`2+3` tied) | `DIST_INV_IN` (`U1C.9`) | `DIST_OUT` (`U1C.8`) | *(tied to Pin 2)* | `0 Ω` (`1×` clean) → `100 kΩ` (`~4×` soft-clipped) |

---

## 4. Breadboard Floorplan

![Erica Synths Labor and 830-Point Breadboard Floorplan](images/04_labor_breadboard_floorplan.png)

Assigning fixed column bands across a standard 830-point breadboard keeps signal flow left-to-right and leaves room around `U1` for clean jumper routing:

- **Top Power Bus**: `+` strip = **`+12V`**, `-` strip = **`GND`**.
- **Bottom Power Bus**: `+` strip = **`-12V`**, `-` strip = **`GND`**.
- **Columns 1–16**: Stage 2 (Trigger comparator components, `SW2` manual `TRIG` OR, `VT1`, `VT2`).
- **Columns 18–32**: Stage 3 (Pitch envelope `VD4`, `C8A`/`C8B`, `SW1`, `VT3`, `VT4`, click `C9`/`VD6`/`R23`, pitch shunt `VT5`).
- **Columns 34–49**: Stage 1 (`U1` `TL074` straddling center trench at columns ~38–44, `C6`/`C7` right next to pins 4 & 11, bridged-T `C10`/`C11`/`R25`, decay loop `R28`–`R30`, `R21`/`R22`).
- **Columns 51–63**: Stage 4 (`R6` connection, `C12`, `R31`, `C13`, `VD7`/`VD8`, `R26` output).

> [!WARNING]
> **Check for Split Breadboard Power Rails!**  
> Many 830-point breadboards have a break in the middle of the red/blue side buses (around columns 30–32, where the colored stripe breaks). Test continuity end-to-end with your multimeter and **bridge the middle gap** on all four bus strips before wiring `U1`!

---

## 5. Incremental Build & Test Steps

![Compact One-Page Stage-by-Stage Breadboard Cheat Sheet](images/05_stage_by_stage_schematics.png)

![Expected Scope Waveforms and Stage 5A Audit Verification Curves](images/06_expected_waveforms_and_audit_ab.png)

> [!TIP]
> **Reading the Embedded KiCad Schematics Below**: Each build stage embeds a cropped, 1:1 vector export from `kick_drum.kicad_sch`. **Gray dashed boxes** mark PCB protection/power-entry parts you can omit on the breadboard (`J_PWR`, `BAT54S`), **rose dashed boxes** mark optional Stage 5B `V_EBO` diodes (`VD13`–`VD15`), and **green/amber/crimson pills** show exact Erica Synths Labor hookups.

### Stage 0: Labor Setup & Power Rail Check

![KiCad Schematic — Stage 0 Power Rails and U1E Decoupling](schematics/stage0_power_decoupling.svg)

1. Power **OFF** the Erica Synths Labor.
2. Bridge any split middle gaps on your breadboard's top and bottom power buses, then tie the top `-` bus and bottom `-` bus together with a black jumper (`GND`).
3. Wire `+12V`, `GND`, and `-12V` from the Labor power header to the breadboard rails:
   - Labor `+12V` → Top `+` rail (red)
   - Labor `GND` → Top `-` rail (black)
   - Labor `-12V` → Bottom `+` rail (blue)
4. *(Optional)* Insert `C1` (`47µF`, `+` to `+12V`, `-` to `GND`) and `C2` (`47µF`, `+` to `GND`, `-` to `-12V`) near the power entry wires.
5. **Power ON** and measure with your multimeter referenced to `GND`:
   - Top `+` rail = **`+11.9V` to `+12.1V`**
   - Bottom `+` rail = **`-11.9V` to `-12.1V`**
6. **Power OFF**. Insert `U1` (`TL074` DIP-14) straddling the center trench with Pin 1 facing bottom-left (notch left).
7. Place **`C6` (`100nF`)** directly from `U1` Pin 4 (`+12V`) to `GND`, and **`C7` (`100nF`)** directly from `U1` Pin 11 (`-12V`) to `GND`.
8. Wire `U1` Pin 4 → `+12V` and `U1` Pin 11 → `-12V`.

---

### Stage 1: Bridged-T Resonator & Decay Loop (`U1A`, `U1B`, `R2`, `R1`) — First Sound!

![KiCad Schematic — Stage 1 Bridged-T Resonator and Decay Feedback Loop](schematics/stage1_resonator_decay.svg)

1. **Park unused op-amps safely**: Temporarily wire `U1C` and `U1D` as unity buffers so they cannot oscillate:
   - `U1` Pin 10 (`+`) → `GND`, `U1` Pin 9 (`-`) → `U1` Pin 8 (`OUT`)
   - `U1` Pin 12 (`+`) → `GND`, `U1` Pin 13 (`-`) → `U1` Pin 14 (`OUT`)
2. **Wire `U1A` Bridged-T Resonator**:
   - `R21` (`100k`): temporary `RES_TRIG_NODE` → `U1.3` (`RES_TRIG_IN`)
   - `R22` (`14k` or `15k`): `U1.3` → `GND`
   - `C10` (`15nF`): `U1.2` (`RES_INV_IN`) → `T_MID` (pick a dedicated 5-hole strip for `T_MID`)
   - `C11` (`15nF`): `T_MID` → `U1.1` (`RES_OUT`, **`TP2`**)
   - `R25` (`1M`): `U1.2` → `U1.1`
   - **`R2` (`PITCH`, `B250k`)**: Tie Pins `1 + 2` → `T_MID`; Pin `3` → `R27` (`10k`) → `GND`
3. **Wire `U1B` Decay Feedback Loop**:
   - `U1.5` (`+`) → `GND`
   - `R29` (`47k`): `U1.1` (`RES_OUT`) → `U1.6` (`DECAY_INV_IN`)
   - `R30` (`47k`): `U1.6` → `U1.7` (`DECAY_FB_OUT`, **`TP3`**)
   - **`R1` (`DECAY`, `B1M`)**: Pin `1` → `U1.7`; tie Pins `2 + 3` → `U1.6`
   - `R28` (`470k`): `U1.7` → `T_MID`
4. **Temporary Excitation & Audio Monitor**:
   - Set Labor `OSC` to **LFO (~1–2 Hz) Square Wave** and patch `OSC` → temporary `10nF` cap → `R21` input (`RES_TRIG_NODE`).
   - Connect `U1.1` (`TP2`) → temporary `1k` resistor → Labor `AMP / OUT` input. Set `AMP` gain **LOW**.
5. **Power ON & Verify Stage 1**:
   - **Audio check**: You should hear a clean, round analog sine kick every pulse!
   - **`R2` (`PITCH`)**: Turning **CW** raises the pitch (`~21 Hz` sub thump CCW → `~106 Hz` punch CW).
   - **`R1` (`DECAY`)**: Turning **CW** extends sustain smoothly, approaching continuous sine self-oscillation near full CW. (Back `R1` down slightly from full CW to exit self-oscillation.)
   - **Scope check** *(if available)*: `TP2` (`U1.1`) shows a clean damped sine wave centered at `0V`; `TP3` (`U1.7`) shows the inverted/scaled feedback signal (`180°` out of phase with `TP2`).

---

### Stage 2: Trigger Comparator, Manual `TRIG` OR (`SW2`) & Accent (`U1D`, `VT1`, `VT2`)

![KiCad Schematic — Stage 2 Trigger Comparator, Manual TRIG, and Accent Shunt](schematics/stage2_trigger_accent.svg)

1. **Power OFF**. Remove the temporary `U1D` unity-follower jumpers (`12→GND`, `13→14`) and remove the temporary `OSC → 10nF → R21` connection.
2. **External Trigger Differentiator & Comparator (`U1D`)**:
   - `R8` (`100k`): `TRIG_IN` → `GND`
   - `C5` (`10nF`): `TRIG_IN` → `U1.12` (`TRIG_DIFF`)
   - `R10` (`39k`): `U1.12` → `GND`
   - `VD9` (`1N4148`): Anode → `GND`, Cathode (band) → `U1.12`
   - `R11` (`100k`): `+12V` → `U1.13` (`TRIG_THRESH`)
   - `R9` (`33k`): `U1.13` → `GND`
3. **Manual `TRIG` Parallel Differentiator & Diode-OR (`SW2`)**:
   - `SW2` (momentary NO): Pin `1` → `+12V`, Pin `2` → `SW2_OUT`
   - `R32` (`1k`): `SW2_OUT` → `SW2_LIM`
   - `R33` (`100k`): `SW2_LIM` → `GND`
   - `C5B` (`10nF`): `SW2_LIM` → `SW2_DIFF`
   - `VD10` (`1N4148`): Anode → `GND`, Cathode (band) → `SW2_DIFF`
   - `VD11` (`1N4148`): Anode → `SW2_DIFF`, Cathode (band) → `U1.12` (`TRIG_DIFF`)
4. **Accent Shunt & Trigger Buffer (`VT1`, `VT2`)**:
   - `R34` (`100k`, `ACC` `+12V` normalling): `+12V` → `ACC_IN` *(on the PCB this sits behind `XS2.TN`; on the breadboard, leave a jumper slot so you can pull `ACC_IN` to `GND` or `+5V` to test normalling vs. patched)*
   - `R12` (`1k`): `ACC_IN` → `VT1.B` (`BC558B` pin 2)
   - `VT1` (`BC558B` PNP): Collector (pin 1) → `GND`, Emitter (pin 3) → `R16` (`22k`) → `TRIG_LEVEL`
   - `R13` (`100k`): `U1.14` (`TRIG_COMP_OUT`, **`TP1`**) → `TRIG_LEVEL`
   - `R17` (`120k`): `TRIG_LEVEL` → `GND`
   - `VT2` (`BC548B` NPN): Collector (pin 1) → `+12V`, Base (pin 2) → `TRIG_LEVEL`, Emitter (pin 3) → `TRIG_PULSE` (**`TP5`**) → `R21` (`100k`)
5. **Patch & Verify Stage 2**:
   - Patch Labor `OSC` (LFO square ~1–2 Hz) → `TRIG_IN`. Power **ON**.
   - **Threshold DMM check**: `U1.13` (`TRIG_THRESH`) measures **`~+2.98V` DC**.
   - **Comparator (`TP1` / `U1.14`)**: Idles at `~-11.4V` and snaps to `~+11.4V` (`~0.4 ms` pulse) on every `OSC` rising edge and every `SW2` press.
   - **Manual `SW2` Isolation Checks**:
     1. Jumper `TRIG_IN` straight to `GND` (simulating a patched sequencer sitting at `0V`) and press `SW2` → **kick still triggers cleanly**!
     2. Hold `SW2` down continuously while `OSC` is running → **`OSC` triggers still pass unblocked**!
   - **Accent (`ACC_IN`) Checks**:
     1. **Unpatched (`R34` pulling `ACC_IN` to `+12V`)**: Loud, full-punch kick; `TP5` peaks around **`+5.5V–+5.8V`**.
     2. **Jumper `ACC_IN` to `GND` (`0V` patched)**: Noticeably softer kick; `TP5` drops to **`~+1.4V`**.
     3. **Patch Labor `CV` set to `+5V` into `ACC_IN`** (remove temporary `R34` pull-up or plug over it just like the jack switch): Full accented punch returns (`TP5 ≈ +5.5V–+5.8V`).

---

### Stage 3: Pitch-Sweep Envelope, `SWEEP` (`SW1`), Click & `PITCH CV` (`VT3`–`VT5`)

![KiCad Schematic — Stage 3 Pitch-Sweep Envelope, SWEEP Range, and Beater Click](schematics/stage3_pitch_envelope_click.svg)

1. **Power OFF**.
2. **Envelope Charging & `SW1` (`SWEEP`)**:
   - `VD4` (`1N4148`): Anode → `TRIG_PULSE` (`VT2.E` / `TP5`), Cathode (band) → `PITCH_ENV_CAP`
   - `C8A` (`220nF` film): `PITCH_ENV_CAP` → `GND`
   - `C8B` (`220nF` film): `C8B_SW` → `GND`
   - `SW1` (SPDT `ON-ON`): Pin `1` → `GND`, Pin `2` (center COM) → `C8B_SW`, Pin `3` → `PITCH_ENV_CAP`
3. **Discharge & `PITCH CV` Floor Clamp (`R5`, `VT3`, `R3`)**:
   - `R18` (`10k`): `PITCH_ENV_CAP` → `R5` Pin `1`
   - **`R5` (`TUNE DECAY`, `B100k`)**: Pin `1` ← `R18`; tie Pins `2 + 3` → `VT3.E` (`BC558B` pin 3)
   - `VT3` (`BC558B` PNP): Collector (pin 1) → `GND`, Base (pin 2) → `R3` Pin `2` (`PITCH_CV_BASE`)
   - **`R3` (`PITCH CV`, `B100k`)**: Pin `1` → `GND`, Pin `2` → `VT3.B`, Pin `3` → `R20` (`1k`) ← `PITCH_CV_IN`
4. **Buffer (`VT4`), Beater Click (`C9`/`VD6`/`R23`) & Pitch Shunt (`VT5`, `R4`)**:
   - `VT4` (`BC548B` NPN): Collector (pin 1) → `+12V`, Base (pin 2) → `PITCH_ENV_CAP`, Emitter (pin 3) → `PITCH_ENV_OUT` (**`TP4`**)
   - `C9` (`5.6nF`): `PITCH_ENV_OUT` → `CLICK_NODE`
   - `VD6` (`1N4148`): Anode → `CLICK_NODE`, Cathode (band) → `GND`
   - `R23` (`1M`): `CLICK_NODE` → `T_MID`
   - `R19` (`100k`): `PITCH_ENV_OUT` → `VT5.B` (`BC548B` pin 2)
   - `VT5` (`BC548B` NPN): Collector (pin 1) → `T_MID`, Emitter (pin 3) → `R24` (`2k`) → `R4` Pins `1 + 2`
   - **`R4` (`TUNE DEPTH`, `B10k`)**: Tie Pins `1 + 2` ← `R24`; Pin `3` → `GND`
5. **Power ON & Verify Stage 3**:
   - **Envelope (`TP4` / `VT4.E`)**: Jumps to `~4.2–5.0V` on accented triggers and decays smoothly back to `~0V` (with `PITCH CV` at `0V`).
   - **`R5` (`TUNE DECAY`)**: CCW = snappy transient (`~2 ms`); CW = slow laser/tom sweep (`~24 ms` SHORT).
   - **`SW1` (`SWEEP`)**: Flipping from `SHORT` (`220nF`) to `LONG` (`440nF`) visibly **doubles the sweep decay time** at `TP4` with zero clicks or dropouts.
   - **`R4` (`TUNE DEPTH`)**: CCW = nearly flat pitch; CW = deep aggressive pitch drop.
   - **Beater Click (`C9`/`VD6`/`R23`)**: Momentarily lift one leg of `R23` (`1M`) — you will immediately hear the sharp attack transient disappear; reconnect it to restore the punchy beater click.
   - **`PITCH CV` (`R3`)**: Patch Labor `CV` (`+2V` to `+5V`) into `PITCH_CV_IN` and sweep `R3` CW — `TP4` resting floor rises (`V_CV + ~0.6V`) and the drum's tail pitch rises accordingly.

---

### Stage 4: Tone LPF (Flipped CW-Bright `R6`), Soft-Clip Distortion (`U1C`, `R7`) & Output

![KiCad Schematic — Stage 4 Tone Low-Pass Filter, Soft-Clip Overdrive, and 1k Output](schematics/stage4_tone_distortion_output.svg)

1. **Power OFF**. Remove the temporary `U1C` unity-follower jumpers (`10→GND`, `9→8`) and move the temporary `1k` monitor wire off `TP2` (`U1.1`).
2. **Passive RC Tone Filter (`R6`, `C12`)**:
   - **`R6` (`TONE`, `B50k`, Flipped CW-Bright)**: Tie Pins `1 + 2` → `U1.1` (`RES_OUT`), Pin `3` → `U1.10` (`TONE_OUT`)
   - `C12` (`15nF`): `U1.10` → `GND`
3. **Soft-Clipping Overdrive (`U1C`, `R7`) & `1k` Output**:
   - `R31` (`33k`): `U1.9` (`DIST_INV_IN`) → `GND`
   - **`R7` (`DISTORTION`, `A100k`)**: Pin `1` → `U1.9`, tie Pins `2 + 3` → `U1.8` (`DIST_OUT`, **`TP6`**)
   - `C13` (`3.3nF`): `U1.9` → `U1.8`
   - `VD7` (`1N4148`): Anode → `U1.9`, Cathode (band) → `U1.8`
   - `VD8` (`1N4148`): Anode → `U1.8`, Cathode (band) → `U1.9` *(anti-parallel with `VD7`!)*
   - `R26` (`1k`): `U1.8` → `AUDIO_OUT` → Labor `AMP / OUT` input
4. **Power ON & Verify Stage 4**:
   - **`R6` (`TONE`) Rotation Check**: Confirm **full CCW = darkest / muffled** (`f_c ≈ 212 Hz`, beater click rolled off) and **full CW = brightest** (`0 Ω`, crisp click + overdrive harmonics). This explicitly verifies the rebuild's CW-bright fix!
   - **`R7` (`DISTORTION`) Check**: Full CCW = `1×` clean sine boom; turning CW drives `U1C` into smooth symmetric `VD7`/`VD8` soft-clipping (`~4×` linear gain, `~8–12 Vpp` compressed peaks).
   - **DC Offset Check**: With no trigger active, measure `TP6` (`U1.8`) and `AUDIO_OUT` with a DMM on mV DC — should settle cleanly at **`0.00V ± 15 mV`**.

---

### Stage 5 (Optional, High-Value): Pre-Fab Audit Verification Experiments

Before freezing the PCB revision, use this working breadboard to empirically validate two open Category 2 findings from [`docs/research/standalone-modules-vs-reference-schematics.md`](../../research/standalone-modules-vs-reference-schematics.md):

#### 5A. `D_TRIG` LED Stretcher Loading A/B Test (CRITICAL Audit Finding)

![KiCad Schematic — Stage 5A Buffered Trigger LED Stretcher Audit Experiment](schematics/stage5a_led_indicator.svg)

1. **Record Unloaded Baseline**: Measure peak voltage at `TP5` (`TRIG_PULSE`) and `TP4` (`PITCH_ENV`) with `OSC` set to `+5V` (and `+3.3V` via a `10k`/`18k` divider if testing 3.3V triggers), `ACC_IN` unpatched (`+12V` via `R34`), and `SW1` in both `SHORT` and `LONG`.
2. **Add Current `blocks.py` LED Circuit**:
   - `R35` (`100 Ω`): `TP5` (`TRIG_PULSE`) → `LED_CHG`
   - `VD12` (`1N4148`): Anode → `LED_CHG`, Cathode → `LED_ENV`
   - `C14` (`1µF` ceramic/film) + `R36` (`33k`): both from `LED_ENV` → `GND`
   - `VT6` (`BC548B` NPN): Base → `LED_ENV`, Emitter → `R37` (`470 Ω`) → `GND`, Collector → `D_TRIG` Cathode (flat)
   - `D_TRIG` (`3mm` red LED): Anode (long leg) → `R38` (`1k`) → `+12V`
3. **Observe the Bug**: Measure `TP5` and `TP4` peaks again — `C14` (`1 µF` behind `100 Ω`) loads `VT2.E` directly, dropping `C8` peak by **~30–50%** and leaving `D_TRIG` **dark on `+3.3V` triggers**.
4. **Validate Candidate Fix**: Swap **`R35` → `2.2k`** (or `4.7k`), **`C14` → `100nF`**, and **`R36` → `330k`** (same `τ = 33 ms`, `10×` smaller `C14` + `22×` higher isolation), *or* move `VD12`/`C14` behind an emitter follower / tap `TRIG_COMP_OUT` (`TP1`). Confirm `TP4`/`TP5` recover to within `~3–5%` of unloaded baseline and `D_TRIG` flashes crisply on both accented and unaccented triggers!

#### 5B. Reverse `V_EBO` Protection Check (`VD13`, `VD14`, `VD15`)

1. **`VD13` (`1N4148`, Anode → `GND`, Cathode → `TRIG_LEVEL` / `VT2.B`)**: Verify idle `VT2.B` clamps safely at `~-0.65V` instead of `-6.0V` with zero audio impact.
2. **`VD14` (`1N4148`, Anode → `R16`, Cathode → `VT1.E`)**: Confirm `VD14` raises unaccented `TP5` slightly (`~1.4V → ~1.85V`); optionally compare against a small-signal Schottky (`BAT54` / `BAT85`).
3. **`VD15` (`1N5819` vs. `1N4148` / small-signal Schottky, Anode → `R5.2+3`, Cathode → `VT3.E`)**: Patch `+10V` into `PITCH_CV_IN` (`R3` full CW, `R5` full CCW) at idle and watch `TP4` (`PITCH_ENV`) — confirm whether a `1N5819` (`B5819W`) leaks `TP4` upward vs. a low-leakage `1N4148` or `BAT54`.

---

## 6. Troubleshooting Matrix

| Symptom | Most Likely Cause | Fix |
| --- | --- | --- |
| **No sound, `U1` gets warm, or rails collapse** | `U1` inserted backwards, or `+12V`/`-12V` swapped | Power OFF immediately. Verify Pin 1 notch orientation, Pin 4 = `+12V`, Pin 11 = `-12V`. |
| **Stage 1 dead or only buzzes** | Split breadboard power rail gap unbridged (`U1` unpowered on right half), or `U1C`/`U1D` left floating | Check `+12V`/`-12V`/`GND` continuity at `U1` pins 4, 5, 11; bridge split bus rails; tie unused op-amps as buffers. |
| **Stage 1 continuous loud sine howl** | `R1` (`DECAY`) wired backwards or turned full CW (`1 MΩ` self-oscillation) | Turn `R1` CCW; verify `R1` Pin 1 → `U1B.7` and Pins `2+3` → `U1B.6`. |
| **No trigger, or kick only fires once / stays stuck** | `VT1`/`VT2` pinout reversed (`2N3904`/`2N3906` vs `BC548B`/`BC558B`), or `VD9` backwards | Check TO-92 pinout (`BC548B/558B` = `C-B-E`, `2N3904/3906` = `E-B-C`). Verify `VD9` band faces `U1.12`. |
| **Kick fires soft even with `ACC` unpatched** | Missing `R34` (`100k` pull-up to `+12V` on `ACC_IN`) or `VT1` collector/emitter swapped | Install `R34` from `ACC_IN` to `+12V`; verify `VT1.C` → `GND` and `VT1.E` → `R16`. |
| **No pitch sweep (`TP4` stays at `0V` or flat)** | `VD4` backwards, `C8A` missing `GND`, or `VT4`/`VT5` pinout reversed | Verify `VD4` band faces `C8A` (`PITCH_ENV_CAP`); confirm `SW1` connects `C8A` or `C8A+C8B` to `GND`. |
| **`TONE` (`R6`) gets darker when turned CW** | Pins 1 and 3 swapped on `R6` (using old `EDUKICK2.sch` direction) | Wire `R6` Pins `1+2` → `RES_OUT` (`U1A.1`) and Pin `3` → `TONE_OUT` (`C12`/`U1C.10`). |
| **Harsh clipping even with `R7` full CCW** | Labor `AMP` input gain set too high (`Kick` is `~8–12 Vpp`) | Lower Labor `AMP` gain; confirm `R26` (`1k`) is in series before `AMP IN`. |

---

## 7. Bench Sign-Off Checklist

Record measured values on your breadboard before moving to Stage 5 / PCB fabrication:

| Check | Test Point / Control | Expected Result | Measured | Pass |
| --- | --- | --- | --- | :---: |
| **0.1** | Breadboard `+` / `-` rails | `+12.0V ± 0.2V` and `-12.0V ± 0.2V` (relative to `GND`) | | ☐ |
| **1.1** | `TP2` (`U1.1`), `TP3` (`U1.7`) | Clean damped sine (`TP3` inverted); `R2` CW raises pitch; `R1` CW extends decay | | ☐ |
| **2.1** | `U1.13` (`TRIG_THRESH`) | `~+2.98V` DC (`R9`/`R11` divider) | | ☐ |
| **2.2** | `TP1` (`U1.14`) & `SW2` | Swings `~±11.4V` on `OSC` & `SW2`; `SW2` works with `TRIG_IN=0V`; holding `SW2` doesn't block `OSC` | | ☐ |
| **2.3** | `TP5` (`VT2.E`) & `ACC` | Unpatched (`R34`): `~+5.5–5.8V` loud; `0V` patched: `~+1.4V` soft; `+5V` patched: `~+5.5–5.8V` loud | | ☐ |
| **3.1** | `TP4` (`VT4.E`) & `SW1` | `~4.2–5.0V` peak; `SW1` `LONG` (`440nF`) ≈ `2×` `SHORT` (`220nF`) decay time | | ☐ |
| **3.2** | `R4`, `R5`, `R3`, `C9`/`R23` | `R4` CW = deeper sweep; `R5` CW = longer sweep; `R3`+`CV` raises pitch floor; `R23` toggles click | | ☐ |
| **4.1** | `R6` (`TONE`) & `R7` (`DIST`) | `R6` **CW = brighter** (`CCW` dark); `R7` CW = smooth `VD7`/`VD8` soft-clip | | ☐ |
| **4.2** | `TP6` (`U1.8`) & `AUDIO_OUT` | Idle DC offset `0.00V ± 15 mV` | | ☐ |
| **5.1** | *(Opt)* `D_TRIG` LED A/B | Reproduced `C14=1µF` droop vs. validated fix (`R35=2.2k`/`C14=100nF`/`R36=330k`) | | ☐ |
| **5.2** | *(Opt)* `VD13`–`VD15` | Confirmed `VD13` `-0.65V` clamp, `VD14` accent delta, `VD15` `+10V` CV leakage behavior | | ☐ |

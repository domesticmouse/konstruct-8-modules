# Snare Drum — Breadboard Verification Guide (Erica Synths EDU Labor)

> **Goal**: Verify the rebuilt Konstruct-8 **Snare Drum** **Voice** (`modules/snare-drum/`) on a solderless breadboard using your **Erica Synths mki x es.EDU DIY Labor (Assembled)**, loose potentiometers, and standard through-hole parts — confirming the dual-`TL074` consolidation (`U1` + `U2`), bridged-T body & decay loop, `VT2_THT` avalanche white-noise generator + `RV_NOISE` gain trim, `U1B` Sallen-Key HPF replacement for `VT7`, `SW1` (manual `TRIG` OR), `+12V` `ACC` normalling, and all 5 panel potentiometer wirings (`R1`–`R5`, all `CW = MORE`) before ordering prototype PCBs.  
> **Primary Sources**: [`shared/circuits/snare_drum.py`](../../../shared/circuits/snare_drum.py), [`shared/circuits/blocks.py`](../../../shared/circuits/blocks.py), [`modules/snare-drum/kicad/snare_drum.net`](../../../modules/snare-drum/kicad/snare_drum.net), [`docs/specs/snare-drum.md`](../../specs/snare-drum.md), and [`docs/research/standalone-modules-vs-reference-schematics.md`](../../research/standalone-modules-vs-reference-schematics.md).  
> **Full KiCad Schematic (A3 Vector SVG)**: [`schematics/snare_drum_full.svg`](schematics/snare_drum_full.svg) *(plus stage-by-stage annotated KiCad crops embedded inside Stages 0–5A below)*.

---

## 1. Verification Strategy & Breadboard Scope

![Snare Drum Verification Roadmap and Breadboard Signal Flow](images/01_verification_roadmap_and_signal_flow.png)

Instead of wiring all ~111 schematic parts at once, this guide builds the Snare Drum in **four incremental, testable stages** (starting with the bridged-T drum body so you hear a clean resonant thump in Stage 1), followed by **Stage 5** to empirically reproduce and validate three open Category 2 pre-fabrication audit findings on your bench.

### Included vs. Omitted for Core Breadboard Bring-Up

| Subsystem / Parts | Breadboard Status | Rationale |
| --- | --- | --- |
| **Power Entry** (`J_PWR`, `VD1`/`VD2` `B5819W`, `R9`/`R10` `10Ω`, `C8`/`C9`) | **Omitted** | Handled by the Labor's built-in overcurrent-protected `±12V` & `GND` supply. Keep `C2`–`C5` (`100nF`) right at `U1` and `U2` pins 4 & 11 (and optionally `C6`/`C7` `47µF / 35V` on the rails). |
| **Dual-Rail Input Clamps** (`VD4` `ACC`, `VD6` `SNAPPY CV`, `VD_TCV` `TUNE CV`) | **Omitted** | Note: the schematic part is **`BAT54S`** (dual series Schottky to `+12V`/`GND`, not `BAT45S`). Safe to omit when feeding inputs from the Labor's `0V..+10V` unipolar `CV`/`EG`/`OSC` outputs. *(If patching bipolar external Eurorack CV later, add a temporary `1N4148` with anode to `GND` and cathode to the signal node.)* |
| **Core Analog Voice** (`U1`/`U2` `TL074`, `VT1`–`VT6`, `VD3`, `VD5`, `VD7`, `VD8`, `R6`–`R42`, `C1`, `C10`–`C20`) | **Included (Stages 1–4)** | Verifies the bridged-T body (`U2C`), decay loop (`U2D`), attack transient & `TUNE CV` (`VT6`/`U1D`), avalanche white noise (`VT2`/`U1A`), swing VCA (`VT4`/`VD7`/`VT5`), Sallen-Key HPF (`U1B`), and summing mixer (`U1C`). |
| **All 5 Pots, Trimmer & Manual `TRIG`** (`R1`–`R5`, `RV_NOISE`, `SW1` + `R43`/`R44`/`C1B`/`VD10`/`VD11`, `R45` `100k` `ACC` normal) | **Included (Stages 1–4)** | Verifies every pot rotation (`CW = MORE`), `RV_NOISE` gain range (`17.7×–101×`), `SW1` diode-OR trigger isolation, and `+12V` `ACC` normalling. |
| **Buffered Trigger LED** (`VD9`, `C_LED`, `R_LED_DIS`, `R_LED_G`, `R_LED_F`, `R_LED`, `U2B`, `D_TRIG`) | **Deferred to Stage 5A** | Omitted in Stages 1–4 so baseline `TRIG_PULSE` (`TP5`) and `C14` (`TP6`) are completely unloaded; explicitly A/B tested in Stage 5A to reproduce the `C_LED = 1µF` (`0Ω`) loading droop and dim unaccented LED flash. |
| **`SNAPPY CV` `+12V` Normalling (`R46` `100k`)** | **Deferred to Stage 5B** | Left disconnected (floating/bench `CV` controlled) in Stage 4 so the idle noise floor is clean; connected in Stage 5B to verify the CRITICAL `VT5` reverse `V_EBO` breakdown hiss bleed and validate a series blocking diode fix. |
| **`ACC`/`TRIG` Reverse `V_EBO` Protection (`VD13`/`VD14`)** | **Deferred to Stage 5C** | `protect_bjt_vebo` is currently `False` in `snare_drum.py`. Stage 5C reproduces the `+10–12V` `ACC` false idle trigger on `VT1`/`VT3` and verifies `VD13`/`VD14` clamping. |

---

## 2. Breadboard BOM & Erica Synths Labor Prep

### 2.1 Through-Hole (THT) Parts Checklist

> [!TIP]
> **Breadboard-Friendly Substitutions & Extra `BC548B` Spares**: Standard 5% E12/E24 THT resistors and film/ceramic capacitors work great for breadboard verification. Grab **3–5 spare `BC548B` transistors** for `VT2` — reverse-breakdown avalanche noise amplitude varies from transistor to transistor, and having spares makes it easy to pick a lively unit (or verify why `RV_NOISE` is on the PCB!).

| Stage | Qty | Schematic Ref(s) | Exact Spec (PCB) | Breadboard THT Equivalent / Notes |
| :---: | :---: | --- | --- | --- |
| **0** | 2 | `U1`, `U2` | `TL074H` (`SOIC-14`) | **`2× TL074CN` / `TL074IN` (`DIP-14`)** *(or `3× TL072` `DIP-8` using the map in Section 3; note `TL074CN` swings `~±10.5V` vs `TL074H` `~±11.4V`)* |
| **0** | 4 | `C2`–`C5` | `100nF` (`0603` X7R) | **`4× 100nF` (`104`) ceramic** across `U1` and `U2` pins 4 & 11 to `GND` |
| **0** | *(opt 2)* | `C6`, `C7` | `47µF / 35V` elec | `2× 47µF` (`>=16V`) electrolytic on breadboard rails (optional; Labor already filters rails) |
| **1** | 2 | `C11`, `C13` | `33nF` (`1206` C0G) | **`2× 33nF` (`333`) film or C0G/NP0 ceramic** (bridged-T tank) |
| **1** | 1 | `R22` | `910k` | `1× 910k` *(or **`1M` E12/E24** — lowers body pitch ~4.6% and boosts Q slightly, completely fine for breadboard)* |
| **1** | 1 | `R24` | `330R` | `1× 330 Ω` |
| **1** | 1 | `R25` | `470R` | `1× 470 Ω` |
| **1** | 1 | `R1` | `B1k` pot (`TUNE`) | **`B1k` linear pot** |
| **1** | 1 | `R19` | `10k` | `1× 10k` |
| **1** | 1 | `R21` | `1k` | `1× 1k` |
| **1** | 2 | `R28`, `R30` | `47k` | `2× 47k` |
| **1** | 1 | `R3` | `B250k` pot (`DECAY`) | **`B250k` linear pot** *(or `B220k`/`B500k` for functional test)* |
| **1** | 1 | `R23` | `470k` | `1× 470k` |
| **2** | 5 | `R6`, `R11`, `R13`, `R44`, `R45` | `100k` | **`5× 100k`** (`R6`, `R11`, `R13`, `R44`, `R45`) |
| **2** | 1 | `R8` | `33k` | `1× 33k` |
| **2** | 1 | `R7` | `39k` | `1× 39k` |
| **2** | 2 | `C1`, `C1B` | `10nF` (`0805` C0G) | `2× 10nF` (`103`) film or ceramic |
| **2** | 3 | `VD3`, `VD10`, `VD11` | `1N4148WS` | `3× 1N4148` (`DO-35`) |
| **2** | 2 | `R12`, `R43` | `1k` | `2× 1k` |
| **2** | 1 | `R14` | `22k` | `1× 22k` |
| **2** | 1 | `R16` | `120k` | `1× 120k` |
| **2** | 1 | `VT1` | `BC858B` (PNP) | **`1× BC558B`** (`TO-92` PNP — see `2N3906` pinout warning in Section 3!) |
| **2** | 1 | `VT3` | `BC848B` (NPN) | **`1× BC548B`** (`TO-92` NPN — see `2N3904` pinout warning in Section 3!) |
| **2** | 1 | `SW1` | `TS-1112F` tact NO | Momentary push-button (or tactile switch on breadboard) |
| **3** | 1 | `VD8` | `1N4148WS` | `1× 1N4148` (`DO-35`) |
| **3** | 3 | `R33`, `R34`, `R36` | `1k` | `3× 1k` |
| **3** | 1 | `R2` | `B5k` pot (`ATTACK`) | **`B5k` linear pot** *(or `B10k` for functional test)* |
| **3** | 1 | `C18` | `470nF` (`1206` X7R) | **`1× 470nF` (`474`) film or ceramic** |
| **3** | 1 | `R32` | `27k` | `1× 27k` |
| **3** | 1 | `R4` | `B100k` pot (`TUNE CV`) | **`B100k` linear pot** |
| **3** | 1 | `R31` | `47k` | `1× 47k` |
| **3** | 1 | `VT6` | `BC848B` (NPN) | `1× BC548B` (`TO-92` NPN) |
| **4** | 3 | `R15`, `R17`, `R37` | `100k` | `3× 100k` (`R15`, `R17`, `R37`) |
| **4** | 1 | `VT2` (`VT2_THT`) | `BC848B` (`BC548B` DNP) | **`1× BC548B`** (`TO-92` NPN — keep 3–5 spares for avalanche selection; **`C` = `NC`**!) |
| **4** | 1 | `C10` | `1µF` WIMA MKS2 | **`1× 1µF` (`105`) film** (non-polarized preferred ahead of `U1A`) |
| **4** | 2 | `R18A`, `R39` | `10k` | `2× 10k` (`R18A`, `R39`) |
| **4** | 1 | `RV_NOISE` | `50k` SMD trimmer | **`50k` (`B50k`) trimpot or pot** *(or temporary **`12k`** fixed resistor for stock `46.5×` gain)* |
| **4** | 2 | `R20`, `R27` | `1M` | `2× 1M` (`R20`, `R27`) |
| **4** | 1 | `C12` | `33nF` (`1206` C0G) | `1× 33nF` (`333`) film or C0G ceramic |
| **4** | 1 | `VT4` | `BC848B` (NPN) | `1× BC548B` (`TO-92` NPN) |
| **4** | 2 | `C15`, `C16` | `2.2nF` (`0805` C0G) | `2× 2.2nF` (`222`) film or ceramic |
| **4** | 2 | `VD5`, `VD7` | `1N4148WS` | `2× 1N4148` (`DO-35`) |
| **4** | 1 | `C14` | `470nF` (`1206` X7R) | `1× 470nF` (`474`) film or ceramic |
| **4** | 2 | `R29`, `R35` | `22k` | `2× 22k` (`R29`, `R35`) |
| **4** | 1 | `R26` | `1k` | `1× 1k` (`SNAPPY CV` input series resistor) |
| **4** | 1 | `VT5` | `BC858B` (PNP) | `1× BC558B` (`TO-92` PNP) |
| **4** | 1 | `R5` | `A100k` pot (`SNAPPY`) | **`A100k` log/audio pot** *(or `B100k` for functional test)* |
| **4** | 2 | `C17`, `C19` | `1nF` (`0805` C0G) | `2× 1nF` (`102`) film or C0G ceramic |
| **4** | 1 | `C20` | `10nF` (`0805` C0G) | `1× 10nF` (`103`) film or ceramic |
| **4** | 2 | `R40`, `R41`, `R42` | `100k`, `33k`, `1k` | `1× 100k` (`R40`), `1× 33k` (`R41`), `1× 1k` (`R42` output protection) |
| **5A** | *(opt)* | `VD9`, `C_LED`, `R_LED*`, `D_TRIG` | `1N4148WS`, `1µF`, `33k/10k/15k/1k`, `3mm LED` | Plus candidate fix parts (`1k–2.2k` resistor, `100nF` cap, `330k` resistor, `1N5819`/`BAT85`, `27k` feedback) |
| **5B** | *(opt)* | `R46` + blocking diode | `100k` + `1N4148` | `1× 100k` (`+12V` `SNAPPY CV` normal) + `1× 1N4148` or `1N5819` test diode for `VT5` |
| **5C** | *(opt)* | `VD13`, `VD14` | `2× 1N4148WS` | `2× 1N4148` (`DO-35`) to test `VT1`/`VT3` `V_EBO` protection |

### 2.2 Mapping the Erica Synths Labor Utilities

Your assembled **Erica Synths mki x es.EDU Labor** covers all signal generation, power, and audio monitoring for core bring-up:

1. **Power Supply (`+12V`, `GND`, `-12V`)**: Feed the breadboard rails from the Labor's short-circuit-protected power header. Always power **OFF** before inserting `U1`/`U2` or moving parts.
2. **Hands-Free Clock (`OSC`)**: Set the Labor **`OSC`** to **LFO range, square/pulse output (~1–2 Hz)** and patch into `TRIG_IN` (or temporary `10nF` cap into `R19` in Stage 1). Gives a steady snare hit every half-second while keeping both hands free for probing and turning pots.
3. **Manual Gate / CV (`EG` / `CV`)**: Use the Labor's buffered **`CV`** knob (`0V..+10V`) to sweep `TUNE_CV_IN` (`XS2.T`) in Stage 3, `SNAPPY_CV_IN` (`XS3.T`) in Stage 4B, and `+5V` / `+10V` `ACC_IN` (`XS1.T`) tests in Stages 2 & 5C.
4. **Audio Monitoring (`AMP` / `OUT`)**: Connect `AUDIO_OUT` (after `1k` `R42` — or after a temporary `1k` on `TP2` in Stage 1) to the Labor's **`AMP` / `OUT` input**. **Start with the Labor `AMP` volume turned LOW**, because the Snare Drum outputs `~10 Vpp` natively.
5. **16-Slot Interfacing Deck + Overflow**: Mount the 5 panel pots (`R1`–`R5`) and `SW1` into the Labor's 16-slot interface bay (or onto an auxiliary breadboard / solid-core jumper leads), plus `RV_NOISE` (trimpot) right on the main breadboard near `U1A`.
6. **Oscilloscope / Labor Scope (if fitted)**: Clip ground to `GND` and probe `TP1`–`TP7` (`1×` or `10×` probe). Avoid probing `T_MID` (`R24`/`C11`/`C13`) directly with a `1×` probe (`~100 pF` detunes the `33nF` tank slightly).

---

## 3. Component Pinouts & Potentiometer Wiring Reference

### 3.1 IC, BJT & Diode Pinouts

![Snare Drum Component Pinouts Card](images/02_component_pinouts_card.png)

> [!CAUTION]
> **Check Your Transistor Part Numbers & `VT2` Avalanche Orientation Before Power-On!**  
> `BC548B` (NPN) and `BC558B` (PNP) have **`1=Collector, 2=Base, 3=Emitter`** when looking at the **flat face with legs pointing down**.  
> Common North American substitutes **`2N3904` (NPN) and `2N3906` (PNP) are REVERSED (`1=Emitter, 2=Base, 3=Collector`)**! Rotate `2N3904`/`2N3906` `180°` (flat face away from you) if substituted.  
> **Special `VT2` Avalanche Note**: Pin `1` (`Collector`) is **left unconnected (`NC`)**, Pin `2` (`Base`) goes to **`GND`**, and Pin `3` (`Emitter`) connects to `R15` (`100k` from `+12V`) and `C10`. Reverse E-B breakdown produces the white noise!

#### `U1` (`TL074` DIP-14 — Clean Audio & CV) Pin Assignment Table

| Pin | TL074 Function | Snare Drum Net | Stage | Fallback (`3× TL072` DIP-8) |
| :---: | --- | --- | :---: | --- |
| **1** | `1OUT` | `NOISE_AMP_OUT` (**`TP4`**, `R20.2`, `C12.1`) | Stage 4A | `DA1` Pin 1 |
| **2** | `1IN-` | `NOISE_FB` (`R18A.1`, `R20.1`) | Stage 4A | `DA1` Pin 2 |
| **3** | `1IN+` | `NOISE_IN` (`C10.2`, `R17.1`) | Stage 4A | `DA1` Pin 3 |
| **4** | `VCC+` | **`+12V`** (+ `C2` `100nF` to `GND`) | Stage 0 | `DA1` & `DA2` Pin 8 |
| **5** | `2IN+` | `HP_IN` (`C19.2`, `R37.1`) | Stage 4B | *(replaces `VT7`)* |
| **6** | `2IN-` | `HPF_OUT` (jumpered to Pin 7) | Stage 4B | *(replaces `VT7`)* |
| **7** | `2OUT` | `HPF_OUT` (**`TP7`**, `R35.2`, `C20.1`) | Stage 4B | *(replaces `VT7`)* |
| **8** | `3OUT` | `MIX_OUT` (`R41.2`, `R42.1`) | Stage 4C | `DA1` Pin 7 |
| **9** | `3IN-` | `MIX_SUM` (`R39.2`, `R40.2`, `R41.1`) | Stage 4C | `DA1` Pin 6 |
| **10** | `3IN+` | `GND` | Stage 4C | `DA1` Pin 5 |
| **11** | `VCC-` | **`-12V`** (+ `C3` `100nF` to `GND`) | Stage 0 | `DA1` & `DA2` Pin 4 |
| **12** | `4IN+` | `TUNE_CV_BUF_IN` (`R36.2`) | Stage 3 | `DA2` Pin 5 |
| **13** | `4IN-` | `TUNE_CV_BUF_INV` (`R34.2`) | Stage 3 | `DA2` Pin 6 |
| **14** | `4OUT` | `TUNE_CV_BUF_OUT` (`R34.1`, `R31.1`) | Stage 3 | `DA2` Pin 7 |

#### `U2` (`TL074` DIP-14 — Trigger, LED & Body) Pin Assignment Table

| Pin | TL074 Function | Snare Drum Net | Stage | Fallback (`3× TL072` DIP-8) |
| :---: | --- | --- | :---: | --- |
| **1** | `1OUT` | `TRIG_COMP_OUT` (**`TP1`**, `R13.1`) | Stage 2 | `DA3` Pin 1 |
| **2** | `1IN-` | `TRIG_THRESH` (`R11.2`, `R8.1`, `~2.98V`) | Stage 2 | `DA3` Pin 2 |
| **3** | `1IN+` | `TRIG_DIFF` (`C1.2`, `R7.1`, `VD3.K`, `VD11.K`) | Stage 2 | `DA3` Pin 3 |
| **4** | `VCC+` | **`+12V`** (+ `C4` `100nF` to `GND`) | Stage 0 | `DA3` Pin 8 |
| **5** | `2IN+` | `LED_ENV` (`VD9.K`, `C_LED.1`, `R_LED_DIS.1`) | Stage 5A | *(new `U2B` LED driver)* |
| **6** | `2IN-` | `LED_FB` (`R_LED_G.1`, `R_LED_F.1`) | Stage 5A | *(new `U2B` LED driver)* |
| **7** | `2OUT` | `LED_DRV_OUT` (`R_LED_F.2`, `R_LED.1`) | Stage 5A | *(new `U2B` LED driver)* |
| **8** | `3OUT` | `BODY_OUT` (**`TP2`**, `C13.2`, `R22.2`, `R28.1`, `R40.1`) | Stage 1 | `DA3` Pin 7 |
| **9** | `3IN-` | `BODY_INV_IN` (`C11.1`, `R22.1`) | Stage 1 | `DA3` Pin 6 |
| **10** | `3IN+` | `BODY_TRIG_IN` (`R19.2`, `R21.1`) | Stage 1 | `DA3` Pin 5 |
| **11** | `VCC-` | **`-12V`** (+ `C5` `100nF` to `GND`) | Stage 0 | `DA3` Pin 4 |
| **12** | `4IN+` | `GND` | Stage 1 | `DA2` Pin 3 |
| **13** | `4IN-` | `DECAY_INV_IN` (`R28.2`, `R30.1`, `R3.2+3`) | Stage 1 | `DA2` Pin 2 |
| **14** | `4OUT` | `DECAY_FB_OUT` (**`TP3`**, `R30.2`, `R3.1`, `R23.1`) | Stage 1 | `DA2` Pin 1 |

### 3.2 Potentiometer & Trimmer Wiring + Pre-Wiring Multimeter Check

![Snare Drum Potentiometer and Trimmer Wiring Guide](images/03_potentiometer_wiring_guide.png)

> [!IMPORTANT]
> **Pre-Wiring Multimeter Sanity Check (Takes 30 Seconds, Saves Hours)**  
> Whether using Erica Synths Labor pot daughterboards or loose 9 mm pots, orient the pot **shaft facing you, pins pointing DOWN**:
> - **Pin 1** = Left (`CCW` end) · **Pin 2** = Center (`W`, wiper) · **Pin 3** = Right (`CW` end)
>
> Confirm with your multimeter in Ω mode *before* plugging wires:
> 1. Turn shaft **full CCW**: `R(Pin 1 ↔ Pin 2)` reads `~0 Ω`; `R(Pin 2 ↔ Pin 3)` reads full rated value.
> 2. Turn shaft **full CW**: `R(Pin 2 ↔ Pin 3)` reads `~0 Ω`; `R(Pin 1 ↔ Pin 2)` reads full rated value.

Every potentiometer below is wired so **CW = MORE** (higher pitch, sharper attack, longer decay, more Tune CV, louder/longer snappy wires, higher noise preamp gain):

| Ref | Panel Label | Taper / Value | Wiring Mode | Pin 1 (`CCW`) | Pin 2 (`Wiper`) | Pin 3 (`CW`) | Full CCW → Full CW Behavior |
| :---: | --- | :---: | --- | --- | --- | --- | --- |
| **`R1`** | `TUNE` | `B1k` | Rheostat (`1+2` tied) | `TUNE_BOT` (`R25` `470R` to `GND`) | *(tied to Pin 1)* | `TUNE_NODE` (`R24` `330R`, `VT6.C`) | `1 kΩ` (`~119 Hz` low) → `0 Ω` (`~179 Hz` high) |
| **`R2`** | `ATTACK` | `B5k` | Rheostat (`1+2` tied) | `ATTACK_ENV` (`C18`, `R32`) | *(tied to Pin 1)* | `ATTACK_POT_CW` (`R33` `1k`) | `5 kΩ` (`τ_chg=2.8 ms` gentle) → `0 Ω` (`τ_chg=0.47 ms` intense snap) |
| **`R3`** | `DECAY` | `B250k` | Rheostat (`2+3` tied) | `DECAY_FB_OUT` (`U2.14`) | `DECAY_INV_IN` (`U2.13`) | *(tied to Pin 2)* | `0 Ω` (tight thump) → `250 kΩ` (`\|\| 47k`, long sustain) |
| **`R4`** | `TUNE CV` | `B100k` | Voltage Divider | `GND` | `R36` (`1k` → `U1.12`) | `TUNE_CV_IN` (`XS2.T`) | `0%` CV → `100%` CV pitch lift |
| **`R5`** | `SNAPPY` | `A100k` | Rheostat (`2+3` tied) | `SNAPPY_ENV` (`C14` / `TP6`) | `NOISE_VCA_OUT` (`VD7.A`, `C16`, `C17`) | *(tied to Pin 2)* | `0 Ω` (dry body) → `100 kΩ` (loud, long snare wire sizzle) |
| **`RV_NOISE`** | `NOISE TRIM` | `50k` trimmer | Rheostat (`1+2` tied) | `GND` | *(tied to Pin 1)* | `R18A` (`10k` → `U1.2`) | `50 kΩ` (`17.7×`) → `0 Ω` (`101×`); stock `46.5×` at `~12 kΩ` (~76% CW) |

---

## 4. Breadboard Floorplan

![Erica Synths Labor and 830-Point Breadboard Floorplan](images/04_labor_breadboard_floorplan.png)

Assigning fixed column bands across a standard 830-point breadboard keeps signal flow organized across both `U2` and `U1`:

- **Top Power Bus**: `+` strip = **`+12V`**, `-` strip = **`GND`**.
- **Bottom Power Bus**: `+` strip = **`-12V`**, `-` strip = **`GND`**.
- **Columns 1–14**: Stage 2 (Trigger differentiator/clamp, `R11`/`R8` threshold divider, `SW1` manual `TRIG` OR, `R45`, `VT1`, `VT3`; plus Stage 5A `VD9`/`C_LED`/`D_TRIG`).
- **Columns 16–28**: Stage 1 (`U2` `TL074` straddling center trench at columns ~18–24, `C4`/`C5` right at pins 4 & 11, bridged-T `C11`/`C13`/`R22`/`R24`/`R25`, decay loop `R28`/`R30`/`R23`).
- **Columns 30–42**: Stage 3 (`VD8`, `R33`, `C18`, `R32`, `R36`, `U1D` on the right end of `U1`, `R34`, `R31`, `VT6`).
- **Columns 44–63**: Stage 4 (`U1` `TL074` straddling center trench at columns ~38–44 with `C2`/`C3` at pins 4 & 11, avalanche `R15`/`VT2`/`C10`/`R17`/`R18A`/`RV_NOISE`/`R20`, swing VCA `C12`/`R27`/`VT4`/`C15`/`VD7`/`C16`, `VD5`/`C14`/`R29`/`VT5`, HPF `C17`/`C19`/`R35`/`R37`/`C20`, mixer `R39`–`R42`).

> [!WARNING]
> **Check for Split Breadboard Power Rails!**  
> Many 830-point breadboards break red/blue side bus continuity in the middle (around columns 30–32, right between `U2` and `U1`!). Test end-to-end continuity with your multimeter and **bridge the middle gap** on all four bus strips before wiring `U1` and `U2`!

---

## 5. Incremental Build & Test Steps

![Compact One-Page Stage-by-Stage Breadboard Cheat Sheet](images/05_stage_by_stage_schematics.png)

![Expected Scope Waveforms, HPF Response and Stage 5 Audit Curves](images/06_expected_waveforms_and_audit_ab.png)

> [!TIP]
> **Reading the Embedded KiCad Schematics Below**: Each build stage embeds a cropped, 1:1 vector export from `snare_drum.kicad_sch`. **Gray dashed boxes** mark omitted PCB protection/power-entry parts (`J_PWR`, `BAT54S`), **rose dashed boxes** mark Stage 5A/5B/5C audit experiments, and **green/blue/teal/amber pills** show exact Erica Synths Labor hookups.

### Stage 0: Labor Setup & Power Rail Check

![KiCad Schematic — Stage 0 Power Rails and U1E/U2E Decoupling](schematics/stage0_power_decoupling.svg)

1. Power **OFF** the Erica Synths Labor.
2. Bridge any split middle gaps on your breadboard's top and bottom power buses, then tie the top `-` bus and bottom `-` bus together with a black jumper (`GND`).
3. Wire `+12V`, `GND`, and `-12V` from the Labor power header to the breadboard rails:
   - Labor `+12V` → Top `+` rail (red)
   - Labor `GND` → Top `-` rail (black)
   - Labor `-12V` → Bottom `+` rail (blue)
4. *(Optional)* Insert `C6` (`47µF`, `+` to `+12V`, `-` to `GND`) and `C7` (`47µF`, `+` to `GND`, `-` to `-12V`) near the power entry wires.
5. **Power ON** and measure with your multimeter referenced to `GND`:
   - Top `+` rail = **`+11.9V` to `+12.1V`**
   - Bottom `+` rail = **`-11.9V` to `-12.1V`**
6. **Power OFF**. Insert **`U2`** (`TL074` DIP-14, columns ~18–24) and **`U1`** (`TL074` DIP-14, columns ~38–44) straddling the center trench, both oriented with Pin 1 bottom-left (notch left).
7. Place **`C4`/`C5` (`100nF`)** right at `U2` pins 4 & 11 to `GND`, and **`C2`/`C3` (`100nF`)** right at `U1` pins 4 & 11 to `GND`.
8. Wire `U1` & `U2` Pin 4 → `+12V` and Pin 11 → `-12V`.

---

### Stage 1: Bridged-T Drum Body & Decay Loop (`U2C`, `U2D`, `R1`, `R3`) — First Sound!

![KiCad Schematic — Stage 1 Bridged-T Body and Decay Loop](schematics/stage1_body_decay.svg)

1. **Park all unused op-amp sections safely as unity buffers** so none can float or oscillate:
   - `U2A`: Pin 3 → `GND`, Pin 2 → Pin 1
   - `U2B`: Pin 5 → `GND`, Pin 6 → Pin 7
   - `U1A`: Pin 3 → `GND`, Pin 2 → Pin 1
   - `U1B`: Pin 5 → `GND`, Pin 6 → Pin 7
   - `U1C`: Pin 10 → `GND`, Pin 9 → Pin 8
   - `U1D`: Pin 12 → `GND`, Pin 13 → Pin 14
2. **Wire `U2C` Bridged-T Body Resonator**:
   - `R19` (`10k`): temporary `BODY_TRIG_NODE` → `U2.10` (`BODY_TRIG_IN`)
   - `R21` (`1k`): `U2.10` → `GND`
   - `C11` (`33nF`): `U2.9` (`BODY_INV_IN`) → `T_MID` (pick a dedicated 5-hole strip for `T_MID`)
   - `C13` (`33nF`): `T_MID` → `U2.8` (`BODY_OUT`, **`TP2`**)
   - `R22` (`910k` or `1M`): `U2.9` → `U2.8`
   - `R24` (`330 Ω`): `T_MID` → `TUNE_NODE`
   - **`R1` (`TUNE`, `B1k`)**: Pin `3` → `TUNE_NODE`; tie Pins `1 + 2` → `R25` (`470 Ω`) → `GND`
3. **Wire `U2D` Decay Feedback Loop**:
   - `U2.12` (`+`) → `GND`
   - `R28` (`47k`): `U2.8` (`BODY_OUT`) → `U2.13` (`DECAY_INV_IN`)
   - `R30` (`47k`): `U2.13` → `U2.14` (`DECAY_FB_OUT`, **`TP3`**)
   - **`R3` (`DECAY`, `B250k`)**: Pin `1` → `U2.14`; tie Pins `2 + 3` → `U2.13`
   - `R23` (`470k`): `U2.14` → `T_MID`
4. **Temporary Excitation & Audio Monitor**:
   - Set Labor `OSC` to **LFO (~1–2 Hz) Square Wave** and patch `OSC` → temporary `10nF` cap → `R19` input (`BODY_TRIG_NODE`).
   - Connect `U2.8` (`TP2`) → temporary `1k` resistor → Labor `AMP / OUT` input. Set `AMP` gain **LOW**.
5. **Power ON & Verify Stage 1**:
   - **Audio check**: You should hear a punchy, dry analog snare drum body thump every pulse!
   - **`R1` (`TUNE`)**: Turning **CW** smoothly raises pitch (`~119 Hz` CCW → `~179 Hz` CW with `R22 = 910k`).
   - **`R3` (`DECAY`)**: Turning **CW** extends body sustain smoothly (turning near full CW approaches long ring/self-oscillation; back off slightly if continuous).
   - **Scope check** *(if available)*: `TP2` (`U2.8`) shows a clean damped sine centered at `0V`; `TP3` (`U2.14`) shows the `180°`-inverted feedback waveform.

---

### Stage 2: Trigger Comparator, Manual `TRIG` OR (`SW1`) & Accent (`U2A`, `VT1`, `VT3`)

![KiCad Schematic — Stage 2 Trigger Comparator, Manual TRIG, and Accent Shunt](schematics/stage2_trigger_accent.svg)

1. **Power OFF**. Remove the temporary `U2A` unity-follower jumpers (`3→GND`, `2→1`) and remove the temporary `OSC → 10nF → R19` connection.
2. **External Trigger Differentiator & Comparator (`U2A`)**:
   - `R6` (`100k`): `TRIG_IN` → `GND`
   - `C1` (`10nF`): `TRIG_IN` → `U2.3` (`TRIG_DIFF`)
   - `R7` (`39k`): `U2.3` → `GND`
   - `VD3` (`1N4148`): Anode → `GND`, Cathode (band) → `U2.3`
   - `R11` (`100k`): `+12V` → `U2.2` (`TRIG_THRESH`)
   - `R8` (`33k`): `U2.2` → `GND`
3. **Manual `TRIG` Parallel Differentiator & Diode-OR (`SW1`)**:
   - `SW1` (momentary NO): Pin `1` → `+12V`, Pin `2` → `SW2_OUT`
   - `R43` (`1k`): `SW2_OUT` → `SW2_LIM`
   - `R44` (`100k`): `SW2_LIM` → `GND`
   - `C1B` (`10nF`): `SW2_LIM` → `SW2_DIFF`
   - `VD10` (`1N4148`): Anode → `GND`, Cathode (band) → `SW2_DIFF`
   - `VD11` (`1N4148`): Anode → `SW2_DIFF`, Cathode (band) → `U2.3` (`TRIG_DIFF`)
4. **Accent Shunt & Trigger Buffer (`VT1`, `VT3`)**:
   - `R45` (`100k`, `ACC` `+12V` normalling): `+12V` → `ACC_IN` *(on the PCB this sits behind `XS1.TN`; leave a breadboard jumper slot so you can test `ACC_IN` unpatched vs `GND` vs `+5V`)*
   - `R12` (`1k`): `ACC_IN` → `VT1.B` (`BC558B` pin 2)
   - `VT1` (`BC558B` PNP): Collector (pin 1) → `GND`, Emitter (pin 3) → `R14` (`22k`) → `TRIG_LEVEL`
   - `R13` (`100k`): `U2.1` (`TRIG_COMP_OUT`, **`TP1`**) → `TRIG_LEVEL`
   - `R16` (`120k`): `TRIG_LEVEL` → `GND`
   - `VT3` (`BC548B` NPN): Collector (pin 1) → `+12V`, Base (pin 2) → `TRIG_LEVEL`, Emitter (pin 3) → `TRIG_PULSE` (**`TP5`**) → `R19` (`10k`)
5. **Patch & Verify Stage 2**:
   - Patch Labor `OSC` (LFO square ~1–2 Hz) → `TRIG_IN`. Power **ON**.
   - **Threshold DMM check**: `U2.2` (`TRIG_THRESH`) measures **`~+2.98V` DC**.
   - **Comparator (`TP1` / `U2.1`)**: Idles near `-10.5V` (`TL074CN`) or `-11.4V` (`TL074H`) and snaps positive (`~0.4 ms` pulse) on every `OSC` rising edge and every `SW1` press.
   - **Manual `SW1` Isolation Checks**:
     1. Jumper `TRIG_IN` straight to `GND` (simulating a patched sequencer sitting at `0V`) and press `SW1` → **drum body still triggers cleanly**!
     2. Hold `SW1` down continuously while `OSC` is running → **`OSC` triggers still pass unblocked**!
   - **Accent (`ACC_IN`) Checks**:
     1. **Unpatched (`R45` pulling `ACC_IN` to `+12V`)**: Loud body hit; `TP5` peaks around **`+5.1V–+5.6V`** (depending on `TL074` vs `TL074H`).
     2. **Jumper `ACC_IN` to `GND` (`0V` patched)**: Noticeably softer body hit; `TP5` drops to **`~+1.45V–+1.60V`**.
     3. **Patch Labor `CV` set to `+5V` into `ACC_IN`** (replacing `R45`): Full accented punch returns (`TP5 ≈ +5.1V–+5.6V`).

---

### Stage 3: Attack Pitch Transient & `TUNE CV` Buffer (`VD8`, `R2`, `C18`, `U1D`, `VT6`, `R4`)

![KiCad Schematic — Stage 3 Attack Transient and Tune CV Buffer](schematics/stage3_attack_tunecv.svg)

> [!IMPORTANT]
> **`C18` Discharge Return Path Quirk**: `C18` (`470nF`) has **no resistor directly to `GND`** — it discharges through `R32` (`27k`) + `R31` (`47k`) into **`U1.14` (`TUNE_CV_BUF_OUT`)**, which sits at `0V` when `TUNE CV` is unpatched. Make sure you remove the temporary `U1D` buffer jumpers (`12→GND`, `13→14`) and wire `U1D` completely in this stage so `ATTACK` decays cleanly!

1. **Power OFF**. Remove the temporary `U1D` unity-follower jumpers (`12→GND`, `13→14`).
2. **Wire `U1D` `TUNE CV` Buffer & `R4`**:
   - **`R4` (`TUNE CV`, `B100k`)**: Pin `1` → `GND`, Pin `2` → `R36` (`1k`) → `U1.12` (`TUNE_CV_BUF_IN`), Pin `3` → `TUNE_CV_IN` *(tie `TUNE_CV_IN` to `GND` when unpatched, just like `XS2.TN`)*
   - `R34` (`1k`): `U1.14` (`TUNE_CV_BUF_OUT`) → `U1.13` (`TUNE_CV_BUF_INV`)
   - `R31` (`47k`): `U1.14` → `VT6_BASE`
3. **Wire Attack Transient & Shunt Transistor (`VT6`)**:
   - `VD8` (`1N4148`): Anode → `TRIG_PULSE` (`TP5`), Cathode (band) → `ATTACK_CHG`
   - `R33` (`1k`): `ATTACK_CHG` → `R2` Pin `3`
   - **`R2` (`ATTACK`, `B5k`)**: Pin `3` ← `R33`; tie Pins `1 + 2` → `ATTACK_ENV`
   - `C18` (`470nF`): `ATTACK_ENV` → `GND`
   - `R32` (`27k`): `ATTACK_ENV` → `VT6_BASE`
   - `VT6` (`BC548B` NPN): Collector (pin 1) → `TUNE_NODE` (`R1.3` / `R24.2`), Base (pin 2) → `VT6_BASE`, Emitter (pin 3) → `GND`
4. **Power ON & Verify Stage 3**:
   - **`R2` (`ATTACK`)**: Full CCW = gentle, rounded thud; turning **CW** adds an aggressive upward pitch snap (`~278 Hz` chirp) at the start of every hit!
   - **`TUNE CV` (`R4`)**: Patch Labor `CV` (`0V..+5V`) into `TUNE_CV_IN` and sweep `R4` CW — the drum body pitch smoothly shifts upward (acting as a manual pitch-offset or external envelope/LFO pitch mod). Returning `CV` to `0V` (or `R4` CCW) restores the baseline pitch.

---

### Stage 4: Avalanche Noise, Swing VCA, Sallen-Key HPF & Output Mixer (`U1A`, `U1B`, `U1C`)

![KiCad Schematic — Stage 4A/4B Avalanche White Noise, Swing VCA, and Sallen-Key HPF](schematics/stage4a_noise_vca_hpf.svg)

![KiCad Schematic — Stage 4C Inverting Output Mixer and 1k Output](schematics/stage4b_output_mixer.svg)

1. **Power OFF**. Remove the temporary `U1A`, `U1B`, and `U1C` unity-follower jumpers, and move your temporary `1k` monitor lead off `TP2` (`U2.8`).
2. **Stage 4A — Avalanche Noise & `U1A` Preamp (`VT2`, `C10`, `RV_NOISE`)**:
   - `R15` (`100k`): `+12V` → `NOISE_RAW`
   - `VT2` (`BC548B` NPN): **Collector (pin 1) = `NC` (leave open!)**, Base (pin 2) → `GND`, Emitter (pin 3) → `NOISE_RAW`
   - `C10` (`1µF` film): `NOISE_RAW` → `U1.3` (`NOISE_IN`)
   - `R17` (`100k`): `U1.3` → `GND`
   - `R18A` (`10k`): `U1.2` (`NOISE_FB`) → `RV_NOISE` Pin `3`
   - **`RV_NOISE` (`50k` trimpot)**: Pin `3` ← `R18A`; tie Pins `1 + 2` → `GND` *(or substitute a `12k` fixed resistor to `GND`)*
   - `R20` (`1M`): `U1.2` → `U1.1` (`NOISE_AMP_OUT`, **`TP4`**)
   - **Quick Stage 4A Power-On Check**: Power ON briefly and measure DC voltage at `NOISE_RAW` (`VT2.E`): should read **`~+7.0V` to `+9.5V` DC** (avalanche breakdown). Listen to `TP4` through a temporary `1k` resistor (or probe with scope) — you should hear rich white noise, and turning `RV_NOISE` **CW** smoothly increases noise gain (`17.7×` CCW → `101×` CW; set around `~12k` / `~76% CW` for stock `46.5×`). If `VT2.E` sits near `+12V` with no noise, swap in another `BC548B` spare! Power **OFF**.
3. **Stage 4B — Snappy Envelope, Swing VCA & `U1B` Sallen-Key HPF**:
   - `VD5` (`1N4148`): Anode → `TRIG_PULSE` (`TP5`), Cathode (band) → `SNAPPY_ENV` (**`TP6`**)
   - `C14` (`470nF`): `SNAPPY_ENV` → `GND`
   - `R29` (`22k`): `SNAPPY_ENV` → `VT5.E` (`BC558B` pin 3)
   - `VT5` (`BC558B` PNP): Collector (pin 1) → `GND`, Emitter (pin 3) ← `R29`, Base (pin 2) → `R26` (`1k`) ← `SNAPPY_CV_IN`
   - *(Leave `R46` `+12V` normalling **disconnected** in Stage 4! Either tie `SNAPPY_CV_IN` to `+3V..+5V` from Labor `CV` to hold `VT5` off, or connect Labor `CV` (`0V..+5V`) to test `SNAPPY CV` decay shaping safely without `V_EBO` breakdown; `R46` is tested directly in Stage 5B.)*
   - `C12` (`33nF`): `TP4` (`U1.1`) → `NOISE_VCA_BASE` (`VT4.B`)
   - `R27` (`1M`): `+12V` → `NOISE_VCA_BASE`
   - `VT4` (`BC548B` NPN): Base (pin 2) → `NOISE_VCA_BASE`, Emitter (pin 3) → `GND`, Collector (pin 1) → `NOISE_VCA_COL`
   - `C15` (`2.2nF`): `NOISE_VCA_COL` → `GND`
   - `VD7` (`1N4148`): **Anode → `NOISE_VCA_OUT`**, **Cathode (band) → `NOISE_VCA_COL` (`VT4.C`)** *(double-check orientation!)*
   - `C16` (`2.2nF`): `NOISE_VCA_OUT` → `GND`
   - **`R5` (`SNAPPY`, `A100k`)**: Pin `1` → `SNAPPY_ENV` (`TP6`), tie Pins `2 + 3` → `NOISE_VCA_OUT`
   - `C17` (`1nF`): `NOISE_VCA_OUT` → `HP_MID`
   - `C19` (`1nF`): `HP_MID` → `U1.5` (`HP_IN`)
   - `R37` (`100k`): `U1.5` → `GND`
   - `R35` (`22k`): `HP_MID` → `U1.7` (`HPF_OUT`, **`TP7`**)
   - Jumper `U1.6` → `U1.7` (unity-gain Sallen-Key buffer!)
   - `C20` (`10nF`): `U1.7` → `NOISE_OUT`
4. **Stage 4C — `U1C` Inverting Output Mixer & `1k` Output**:
   - `R39` (`10k`): `NOISE_OUT` → `U1.9` (`MIX_SUM`)
   - `R40` (`100k`): `U2.8` (`BODY_OUT` / `TP2`) → `U1.9`
   - `U1.10` (`+`) → `GND`
   - `R41` (`33k`): `U1.9` → `U1.8` (`MIX_OUT`)
   - `R42` (`1k`): `U1.8` → `AUDIO_OUT` → Labor `AMP / OUT` input (gain **LOW**!)
5. **Power ON & Verify Complete Core Snare Drum**:
   - **Audio check**: You should hear a punchy, crisp analog snare drum combining pitched body thump and sizzly high-pass snare wires!
   - **`R5` (`SNAPPY`)**: Full CCW = dry body-only kick/tom; turning **CW** brings in crisp, longer snare wire burst (`f_c ≈ 3.39 kHz` HPF).
   - **`SNAPPY CV`**: Patch Labor `CV` to `SNAPPY_CV_IN` — `0V` tightens the wires short (`VT5` dumps `C14` fast via `R29`); `+5V` restores full `R5` sustain.
   - **DC Offset Check**: Measure `TP7` (`U1.7`), `U1.8`, and `AUDIO_OUT` with a DMM on mV DC (no trigger active) — all should settle cleanly at **`0.00V ± 15 mV`** (confirming `U1B` eliminates the stock `VT7` `-0.65V` DC offset!).

---

### Stage 5 (Critical Pre-Fab Audit Verification Experiments)

Before freezing the Snare Drum PCB revision, use this working breadboard to empirically reproduce and validate **all three** Category 2 findings from [`docs/research/standalone-modules-vs-reference-schematics.md`](../../research/standalone-modules-vs-reference-schematics.md):

#### 5A. `D_TRIG` LED Loading & Unaccented Dimness A/B Test (HIGH / MED-HIGH Audit Finding)

![KiCad Schematic — Stage 5A Buffered Trigger LED Driver Audit Experiment](schematics/stage5a_led_driver.svg)

1. **Record Unloaded Baseline**: Measure peak voltage at `TP5` (`TRIG_PULSE`) and `TP6` (`SNAPPY_ENV`) with `OSC` set to `+5V` (and optionally `+3.3V` via a `10k`/`18k` divider) and `ACC_IN` unpatched (`+12V` via `R45`).
2. **Add Current `snare_drum.py` LED Circuit**: Remove the temporary `U2B` unity-follower jumpers (`5→GND`, `6→7`) and wire:
   - `VD9` (`1N4148`): Anode → `TP5` (`TRIG_PULSE`), Cathode → `LED_ENV` (`U2.5`)
   - `C_LED` (`1µF`) + `R_LED_DIS` (`33k`): both from `LED_ENV` → `GND`
   - `R_LED_G` (`10k`): `U2.6` → `GND`; `R_LED_F` (`15k`): `U2.6` → `U2.7`
   - `R_LED` (`1k`): `U2.7` → `D_TRIG` Anode (long leg); `D_TRIG` Cathode (flat) → `GND`
3. **Observe Both Bugs**:
   - `C_LED` (`1µF` @ `0 Ω`) loads `VT3.E`, drooping `TP5`/`TP6` peaks by **`~40–53%`** on `+5V` triggers (and collapsing `+3.3V` triggers to `~0.75V`, starving snare wires & body!).
   - Jumper `ACC_IN` to `GND` (`0V` unaccented): `U2.7` (`2.5×`) peaks below `D_TRIG`'s `~2.0V` forward voltage, leaving `D_TRIG` **dark or barely flickering (`~0–0.1 mA`)**!
4. **Validate Candidate Fix**: Insert **`1k–2.2k` in series before `VD9`** (or swap `VD9` to a Schottky like `1N5819`/`BAT85`), scale **`C_LED` → `100nF`** + **`R_LED_DIS` → `330k`**, and raise `U2B` gain (`R_LED_F` → `27k`, `3.7×`). Confirm `TP5`/`TP6` recover to within `~5%` of unloaded baseline and `D_TRIG` flashes visibly on unaccented hits while flashing brightly on accented hits!

#### 5B. `VT5` Continuous Reverse `V_EBO` Idle White-Noise Hiss Audit (CRITICAL Audit Finding)

1. **Test Current PCB Normalling (`R46 = 100k` to `+12V`)**: With triggers stopped (idle), connect `R46` (`100k`) from `+12V` → `SNAPPY_CV_IN` (`R26` → `VT5.B`), turn `R5` (`SNAPPY`) full CW, and turn Labor `AMP` volume up slightly.
2. **Observe the Leak**: Measure `TP6` (`SNAPPY_ENV`) with your DMM — `VT5` (`BC558B`, `|V_EBO|_max = 5V`) enters continuous reverse emitter-base avalanche (`~35 µA` unpatched, `~122–209 µA` at `+10–12V` `SNAPPY CV`), pulling `TP6` positive and causing **continuous idle white-noise hiss bleed** at `AUDIO_OUT`!
3. **Validate Fix**: Add a small-signal series blocking diode (`1N4148` or `BAT54`) in `SNAPPY_EMIT` (**Anode → `R29.2`, Cathode (band) → `VT5.E`**, matching normal `C14` discharge flow while blocking reverse breakdown from `VT5.B`). Confirm `TP6` drops to `0.00V` and idle hiss disappears completely across `0V..+12V` `SNAPPY CV`!

#### 5C. `VT1` / `VT3` Reverse `V_EBO` & False Idle Triggering Audit (HIGH Audit Finding)

1. **Observe Unprotected Behavior**: With triggers stopped (`U2.1` idle at `-10.5..-11.4V`), measure `TRIG_LEVEL` (`VT3.B`) with your DMM:
   - With `ACC_IN` unpatched (`R45` to `+12V`): `VT3.B` sits around **`-6.2V`** (exceeding `BC848B` `6.0V` `|V_EBO|_max`), while `VT1` experiences `~17.7V` reverse bias (`~60 µA` avalanche).
   - Patch `+10V` to `+12V` from Labor `CV` directly into `ACC_IN`: `VT1` avalanche pulls `TRIG_LEVEL` positive (**`~+0.74V` to `+1.81V`**), turning `VT3` **ON continuously at idle** (`TRIG_PULSE ≈ +1.1V` DC)!
2. **Validate `protect_bjt_vebo` Fix (`VD13` & `VD14`)**:
   - Add **`VD13` (`1N4148`)**: Anode → `GND`, Cathode → `TRIG_LEVEL` (`VT3.B`).
   - Add **`VD14` (`1N4148`)**: Anode → `R14` (`22k`), Cathode → `VT1.E`.
   - Re-test `ACC_IN` at `0V`, unpatched, and `+10–12V`: confirm `TRIG_LEVEL` clamps cleanly at **`~-0.65V`** with zero false idle triggering and zero avalanche current!

---

## 6. Troubleshooting Matrix

| Symptom | Most Likely Cause | Fix |
| --- | --- | --- |
| **No sound, `U1`/`U2` get warm, or rails collapse** | `U1` or `U2` inserted backwards, or `+12V`/`-12V` swapped | Power OFF immediately. Verify Pin 1 notches, Pin 4 = `+12V`, Pin 11 = `-12V` on both ICs. |
| **Stage 1 dead or `U1`/`U2` buzzes** | Split breadboard power rail gap unbridged (`U1` unpowered on right half!), or unused op-amps floating | Test `+12V`/`-12V`/`GND` at both `U2` and `U1` pins 4 & 11; bridge split bus rails; park unused sections as buffers. |
| **Stage 1 continuous loud sine howl** | `R3` (`DECAY`) wired backwards or turned full CW (`250k \|\| 47k` near self-oscillation) | Turn `R3` CCW; verify `R3` Pin 1 → `U2.14` and Pins `2+3` → `U2.13`. |
| **No trigger, or drum fires only once / stays stuck** | `VT1`/`VT3` pinout reversed (`2N3904`/`2N3906` vs `BC548B`/`BC558B`), or `VD3` backwards | Check TO-92 pinout (`BC548B/558B` = `C-B-E`, `2N3904/3906` = `E-B-C`). Verify `VD3` band faces `U2.3`. |
| **Body pitch stuck super high / doesn't decay in Stage 3** | `U1D` (`pins 12–14`) still parked or unwired, leaving `C18` with no DC discharge path | Unwire temporary `U1D` park jumpers and connect `R4`, `R36`, `U1D`, `R34`, `R31`. |
| **No white noise at `TP4` (`NOISE_RAW ≈ +12V`)** | `VT2` `BC548B` unit has `V_(BR)EBO > 11.5V`, or `VT2` pin `C` grounded instead of `B` | Verify `VT2` **Pin 1 (`C`) = `NC`**, **Pin 2 (`B`) = `GND`**, **Pin 3 (`E`) = `R15` (`100k`)**. Swap in another `BC548B` spare! |
| **Noise works at `TP4` but silent at `TP7`/`OUT`** | `VD7` installed backwards, or `R5` (`SNAPPY`) turned full CCW | Verify `VD7` **band (`K`) faces `VT4.C`**, and turn `R5` CW (`100k`). |
| **Continuous background hiss even with no triggers** | `R46` (`+12V` on `VT5.B`) causing `VT5` reverse `V_EBO` breakdown (`Stage 5B` bug!) | Disconnect `R46` during Stage 4 (or add the Stage 5B blocking diode). |

---

## 7. Bench Sign-Off Checklist

Record measured values on your breadboard before moving to PCB revision / fabrication:

| Check | Test Point / Control | Expected Result | Measured | Pass |
| --- | --- | --- | --- | :---: |
| **0.1** | Breadboard `+` / `-` rails | `+12.0V ± 0.2V` and `-12.0V ± 0.2V` (relative to `GND`, bridged across center!) | | ☐ |
| **1.1** | `TP2` (`U2.8`), `TP3` (`U2.14`) | Clean damped sine (`TP3` inverted); `R1` CW raises pitch (`~119→179 Hz`); `R3` CW extends decay | | ☐ |
| **2.1** | `U2.2` (`TRIG_THRESH`) | `~+2.98V` DC (`R8`/`R11` divider) | | ☐ |
| **2.2** | `TP1` (`U2.1`) & `SW1` | Snaps positive (`~0.4 ms`) on `OSC` & `SW1`; `SW1` works with `TRIG_IN=0V`; holding `SW1` doesn't block `OSC` | | ☐ |
| **2.3** | `TP5` (`VT3.E`) & `ACC` | Unpatched (`R45`): `~+5.1–5.6V` loud; `0V` patched: `~+1.45–1.60V` soft; `+5V` patched: `~+5.1–5.6V` loud | | ☐ |
| **3.1** | `R2` (`ATTACK`) & `R4` (`TUNE CV`) | `R2` CW adds `~278 Hz` pitch snap & decays cleanly via `U1D`; `R4` + Labor `CV` raises pitch | | ☐ |
| **4.1** | `NOISE_RAW` & `TP4` (`U1.1`) | `VT2.E` sits at `~+7–9.5V` DC; wideband white noise at `TP4`; `RV_NOISE` CW raises gain (`17.7×→101×`) | | ☐ |
| **4.2** | `TP6` (`C14`), `R5`, `TP7` (`U1.7`) | `R5` CW adds crisp `~3.4 kHz` snare wires; `SNAPPY CV=0V` tightens decay; `TP7` & `AUDIO_OUT` idle at `0.00V ± 15 mV` | | ☐ |
| **5.1** | *(Audit 5A)* `D_TRIG` LED A/B | Reproduced `C_LED=1µF` (`0Ω`) droop & dark unaccented LED vs. fixed (`1–2.2k` + `100nF`/`330k` + `~3.7×`) | | ☐ |
| **5.2** | *(Audit 5B)* `VT5` `V_EBO` Hiss | Reproduced `R46` `+12V` idle hiss bleed at `TP6` vs. zero bleed with blocking diode | | ☐ |
| **5.3** | *(Audit 5C)* `VT1`/`VT3` `V_EBO` | Reproduced `+10–12V` `ACC` false idle trigger vs. `-0.65V` clamp with `VD13`/`VD14` | | ☐ |

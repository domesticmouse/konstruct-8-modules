# FM Drum — Breadboard Verification Guide (Erica Synths EDU Labor)

> **Goal**: Verify the rebuilt Konstruct-8 **FM Drum** **Voice** (`modules/fm-drum/`) on solderless breadboards using your **Erica Synths mki x es.EDU DIY Labor (Assembled)**, loose potentiometers/switches, and standard through-hole parts — confirming the dual-`TL074` consolidation (`U1` + `U2`), hard-synced modulator (`VCO2`) and carrier (`VCO1`) triangle-core VCOs with `SW1` (`FM`), `TUNE CV` floor (`VT1`/`VT5`) & pitch-sweep envelope (`C3`), dynamic diode sine shaper + attack click (`VT10`/`VD13`–`VD16`), XOR diode-bridge ring modulator + `VT11` Sallen-Key HPF (`SW2` `SHAPE`), `U2B`/`U2C` bipolar `±DECAY_ENV_BUF` VCA offset null (`R61`), `VT12` (`!! MUST BE BC548B !!`) transimpedance VCA, `SW3` manual `TRIG` OR, `+12V` `ACC` normalling (`R22 = 3.3k`), and all 6 panel potentiometer wirings (`R1`–`R6`, all `CW = MORE`) before ordering prototype PCBs.  
> **Primary Sources**: [`shared/circuits/fm_drum.py`](../../../shared/circuits/fm_drum.py), [`shared/circuits/blocks.py`](../../../shared/circuits/blocks.py), [`modules/fm-drum/kicad/fm_drum.net`](../../../modules/fm-drum/kicad/fm_drum.net), [`docs/specs/fm-drum.md`](../../specs/fm-drum.md), and [`docs/research/standalone-modules-vs-reference-schematics.md`](../../research/standalone-modules-vs-reference-schematics.md).  
> **Full KiCad Schematic (A3 Vector SVG)**: [`schematics/fm_drum_full.svg`](schematics/fm_drum_full.svg) *(plus stage-by-stage annotated KiCad crops embedded inside Stages 0–5A below)*.

---

## 1. Verification Strategy & Breadboard Scope

![FM Drum Verification Roadmap and Breadboard Signal Flow](images/01_verification_roadmap_and_signal_flow.png)

Instead of wiring all `154` schematic parts at once, this guide builds the FM Drum in **four incremental, testable stages** (starting with the dual hard-synced triangle-core VCOs on `U1` so you hear raw carrier/FM tones in Stage 1), followed by **Stage 5** to empirically reproduce and validate four Category 2 pre-fabrication audit findings on your bench.

### Included vs. Omitted for Core Breadboard Bring-Up

| Subsystem / Parts | Breadboard Status | Rationale |
| --- | --- | --- |
| **Power Entry** (`J_PWR`, `VD7`/`VD9` `B5819W`, `R34`/`R35` `10Ω`, `C6`/`C7`) | **Omitted** | Handled by the Labor's built-in overcurrent-protected `±12V` & `GND` supply. Keep `C9`/`C10` and `C12`/`C13` (`100nF`) right at `U1` and `U2` pins 4 & 11 (and optionally `C4`/`C5` `47µF / 35V` on the rails). |
| **Dual-Rail Input Clamps** (`VD_ACC` `ACC`, `VD_DCV` `DECAY CV`, `VD_TCV` `TUNE CV`) | **Omitted** | Note: the schematic part is **`BAT54S`** (dual series Schottky to `+12V`/`GND`, not `BAT45S`). Safe to omit when feeding inputs from the Labor's `0V..+10V` unipolar `CV`/`EG`/`OSC` outputs. *(If patching bipolar external Eurorack CV later, add a temporary `1N4148` with anode to `GND` and cathode to the signal node.)* |
| **Core Analog Voice** (`U1`/`U2` `TL074`, `VT1`–`VT13`, `VD1`–`VD3`, `VD5`–`VD6`, `VD8`, `VD10`–`VD17`, `VD21`–`VD22`, `R7`–`R33`, `R36`–`R60`, `R62`–`R67`, `C1`–`C3`, `C1B`, `C8`, `C11`, `C16`–`C19`) | **Included (Stages 1–4)** | Verifies both triangle-core VCOs (`U1`), hard sync (`VT3`/`VT8`), trigger comparator & manual `SW3` OR (`U2A`), `+12V` `ACC` normalling (`VT4`/`VT6`, `R22=3.3k`), `TUNE CV` floor (`VT1`/`VT5`), pitch env (`C3`), sine shaper + click (`VT10`), XOR ring mod (`VT9`) + HPF (`VT11`), decay env (`C19`/`VT13`), bipolar `±DECAY_ENV_BUF` null (`U2B`/`U2C`), and `VT12`/`U2D` VCA. |
| **All 6 Pots, Null Trimmer & Switches** (`R1`–`R6`, `R61`, `SW1` `FM`, `SW2` `SHAPE`, `SW3` `TRIG`) | **Included (Stages 1–4)** | Verifies every pot rotation (`CW = MORE`), `R61` symmetric `±DECAY_ENV_BUF` nulling (`CW = +`, `CCW = -`), `SW1`/`SW2` toggles, and `SW3` isolation. |
| **Buffered Trigger LED** (`R_LED_CHG`, `VD_LED`, `C_LED`, `R_LED_TOP`, `R_LED_BOT`, `VT14`, `R_LED_E`, `R_LED_C`, `D_TRIG`) | **Deferred to Stage 5A** | Omitted in Stages 1–4 so baseline `TRIG_ACC_PULSE` (`TP_ACC`) and `C19` (`DECAY_ENV`) are completely unloaded; explicitly A/B tested in Stage 5A to reproduce the `C_LED = 1µF` (`100Ω`) loading droop and `+3.3V` unaccented LED dropout. |
| **`ACC`/`TRIG` Reverse `V_EBO` Protection (`VT4`/`VT6`)** | **Deferred to Stage 5B** | `fm_trigger_accent` lacks `protect_bjt_vebo` diodes (`22.8V` open-circuit idle reverse bias across `VT4`, pulling `VT6.B` to `-8.29V`). Stage 5B measures this idle avalanche directly and validates the 2-diode `1N4148` fix. |
| **Bipolar VCA Null Range (`R56 = 1M` vs `470k`/`330k`)** | **Deferred to Stage 5C** | `±10V` through `R56 = 1M` yields at most `±10.0 µA` — insufficient if `U2D` has `V_os <= -2 mV`. Stage 5C tests swapping `R56` to `470k` (`±21.3 µA`) or `330k` (`±30.3 µA`). |
| **`VT13` `DECAY CV` Reverse `V_EBO` Idle VCA Bleed** | **Deferred to Stage 5D** | `DECAY_CV` is tied to `GND` in Stage 4; Stage 5D sweeps Labor `CV` past `+6.5V..+10V` to observe `VT13` reverse avalanche pulling `C19` up into continuous idle drone, and validates a series blocking diode. |

---

## 2. Breadboard BOM & Erica Synths Labor Prep

### 2.1 Through-Hole (THT) Parts Checklist

> [!TIP]
> **Breadboard-Friendly Substitutions & Mandatory `VT12` Gain Bin**: Standard 5% E12/E24 THT resistors and film/ceramic capacitors work great on the breadboard (`47k` works fine as a bench stand-in for `51k` on `R14`/`R36`, or series `47k + 3.9k`; `220k` or `2× 100k` in series works for `R48 = 200k`; `5.6nF` = `4.7nF + 1nF` in parallel if needed; `470pF` = `471`; `330pF` = `331`). **However, `VT12` (the VCA transistor) MUST be a binned `BC548B`** (`hFE = 200–450 @ 2 mA`, matching `!! MUST BE BC548B !!` on the schematic) — do not use an unbinned `BC548` or `C`-bin transistor in `VT12`.

| Stage | Qty | Schematic Ref(s) | Exact Spec (PCB) | Breadboard THT Equivalent / Notes |
| :---: | :---: | --- | --- | --- |
| **0** | 2 | `U1`, `U2` | `TL074H` (`SOIC-14`) | **`2× TL074CN` / `TL074IN` (`DIP-14`)** *(or `1× TL074 + 2× TL072` using Section 3 map; note `TL074CN` saturates ~`±10.5V` vs `TL074H` ~`±11.3V`)* |
| **0** | 4 | `C9`, `C10`, `C12`, `C13` | `100nF` (`0603` X7R) | **`4× 100nF` (`104`) ceramic** across `U1` and `U2` pins 4 & 11 to `GND` |
| **0** | *(opt 2)* | `C4`, `C5` | `47µF / 35V` elec | `2× 47µF` (`>=16V`) electrolytic on breadboard rails (optional; Labor already filters rails) |
| **1** | 12 | `R12`, `R13`, `R17`, `R18`, `R24`, `R26`, `R29`, `R32`, `R33`, `R37`, `R39`, `R43` | `100k` (`1%` VCO cores) | **`12× 100k`** (`1%` metal-film preferred for VCO symmetry: `R12, R13, R17, R18, R24, R26, R29, R32, R33, R37, R39, R43`) |
| **1** | 2 | `R14`, `R36` | `51k` (`1%`) | `2× 51k` *(or `47k` E12/E24 for bench bring-up)* |
| **1** | 2 | `R23`, `R28` | `33k` | `2× 33k` |
| **1** | 1 | `R42` | `68k` | `1× 68k` |
| **1** | 1 | `C2` | `2.2nF` (`0805` C0G) | **`1× 2.2nF` (`222`) film or C0G/NP0 ceramic** (VCO2 integrator cap) |
| **1** | 1 | `C8` | `330pF` (`0805` C0G) | **`1× 330pF` (`331`) C0G/NP0 ceramic** (VCO1 integrator cap) |
| **1** | 1 | `VD6` | `1N4148WS` | `1× 1N4148` (`DO-35`) |
| **1** | 2 | `VT2`, `VT7` | `BC848B` (NPN) | **`2× BC548B`** (`TO-92` NPN — see `2N3904` pinout warning in Section 3!) |
| **1** | 2 | `R1` (`TUNE 1`), `R2` (`TUNE 2`) | `A100k` pot | **`2× A100k` log/audio pots** *(or `B100k` for functional test)* |
| **1** | 1 | `SW1` (`FM`) | `10-48` SPDT `ON-ON` | `1×` SPDT toggle switch (or 3-pin jumper on breadboard) |
| **2A** | 5 | `R7`, `R8`, `R27`, `R63`, `R64` | `100k` | **`5× 100k`** (`R7`, `R8`, `R27`, `R63`, `R64`) |
| **2A** | 1 | `R9` | `33k` | `1× 33k` |
| **2A** | 1 | `R10` | `39k` | `1× 39k` |
| **2A** | 2 | `R15`, `R62` | `1k` | `2× 1k` |
| **2A** | 3 | `R20`, `R21`, `R40` | `10k` | `3× 10k` |
| **2A** | 1 | `R22` | `3.3k` | **`1× 3.3k`** *(locked per `EDUFMD2.sch`, not `5.6k`!)* |
| **2A** | 2 | `R11`, `R31` | `1M` | `2× 1M` (hard-sync base resistors) |
| **2A** | 2 | `C1`, `C1B` | `10nF` (`0805` C0G) | `2× 10nF` (`103`) film or ceramic |
| **2A** | 3 | `VD1`, `VD21`, `VD22` | `1N4148WS` | `3× 1N4148` (`DO-35`) |
| **2A** | 1 | `VT4` | `BC858B` (PNP) | **`1× BC558B`** (`TO-92` PNP — see `2N3906` pinout warning!) |
| **2A** | 3 | `VT3`, `VT6`, `VT8` | `BC848B` (NPN) | `3× BC548B` (`TO-92` NPN) |
| **2A** | 1 | `SW3` (`TRIG`) | `TS-1112F` tact NO | Momentary NO push-button on breadboard |
| **2B** | 2 | `R25`, `R65` | `1k` | `2× 1k` |
| **2B** | 1 | `R16` | `1M` | `1× 1M` (to `-12V`) |
| **2B** | 1 | `R19` | `470R` | `1× 470 Ω` |
| **2B** | 1 | `R30` | `47k` | `1× 47k` |
| **2B** | 1 | `C3` | `470nF` (`1206` X7R) | `1× 470nF` (`474`) film or ceramic |
| **2B** | 3 | `VD2`, `VD3`, `VD5` | `1N4148WS` | `3× 1N4148` (`DO-35`) |
| **2B** | 2 | `VT1`, `VT5` | `BC858B` (PNP) | `2× BC558B` (`TO-92` PNP) |
| **2B** | 1 | `R3` (`TUNE DEPTH`) | `B1M` pot | **`1× B1M` linear pot** |
| **2B** | 1 | `R4` (`TUNE DECAY`) | `B250k` pot | **`1× B250k` linear pot** *(or `B220k`/`B500k` for functional test)* |
| **2B** | 1 | `R5` (`TUNE CV`) | `B100k` pot | **`1× B100k` linear pot** |
| **3** | 4 | `R41`, `R44`, `R46`, `R49` | `10k` | `4× 10k` |
| **3** | 1 | `R45` | `2k` | `1× 2k` *(or `2.2k` E12/E24)* |
| **3** | 1 | `R47` | `470k` | `1× 470k` |
| **3** | 1 | `R52` | `39k` | `1× 39k` |
| **3** | 1 | `R38` | `100k` | `1× 100k` |
| **3** | 1 | `R48` | `200k` | `1× 200k` *(or `2× 100k` in series / `220k` E24)* |
| **3** | 1 | `R50` | `18k` | `1× 18k` |
| **3** | 1 | `C17` | `5.6nF` (`0805` C0G) | `1× 5.6nF` (`562`) film/C0G *(or `4.7nF \|\| 1nF`)* |
| **3** | 2 | `C11`, `C16` | `470pF` (`0805` C0G) | **`2× 470pF` (`471`) C0G/NP0 ceramic** |
| **3** | 1 | `C18` | `15nF` (`0805` C0G) | `1× 15nF` (`153`) film or ceramic |
| **3** | 8 | `VD8`, `VD10`–`VD16` | `1N4148WS` | `8× 1N4148` (`DO-35`) |
| **3** | 2 | `VT10`, `VT11` | `BC848B` (NPN) | `2× BC548B` (`TO-92` NPN) |
| **3** | 1 | `VT9` | `BC858B` (PNP) | `1× BC558B` (`TO-92` PNP) |
| **4** | 1 | `VD17` | `1N4148WS` | `1× 1N4148` (`DO-35`) |
| **4** | 1 | `C19` | `1µF` WIMA MKS2 | **`1× 1µF` (`105`) box film** (non-polarized) |
| **4** | 1 | `R6` (`DECAY`) | `A500k` pot | **`1× A500k` log/audio pot** *(or `B500k` for functional test)* |
| **4** | 2 | `R54`, `R55` | `470k` | `2× 470k` |
| **4** | 1 | `R57` | `4.7k` | `1× 4.7k` |
| **4** | 2 | `R59`, `R60` | `1k` | `2× 1k` (`R59` `DECAY CV` in, `R60` `OUT` protection) |
| **4** | 2 | `R66`, `R67` | `100k` (`1%`) | **`2× 100k`** (`1%` matched pair for `U2C` `-1×` inverter) |
| **4** | 1 | `R61` (`VCA NULL`) | `100k` `TC33X` trimmer | **`1× 100k` (`B100k`) trimpot or pot** |
| **4** | 1 | `R56` | `1M` | `1× 1M` |
| **4** | 1 | `R51` | `2k` | `1× 2k` *(or `2.2k` E12/E24)* |
| **4** | 1 | `R53` | `47R` | `1× 47 Ω` |
| **4** | 1 | `R58` | `330k` | `1× 330k` |
| **4** | 1 | `VT13` | `BC858B` (PNP) | `1× BC558B` (`TO-92` PNP) |
| **4** | 1 | `VT12` | **`BC848B` (NPN)** | **`1× BC548B` (`TO-92` NPN, MUST BE `B`-BIN!)** |
| **4** | 1 | `SW2` (`SHAPE`) | `10-48` SPDT `ON-ON` | `1×` SPDT toggle switch (or 3-pin jumper on breadboard) |
| **5A–5D** | *(opt)* | `R_LED*`, `VD_LED`, `C_LED`, `VT14`, `D_TRIG`, audit fixes | `100R, 220R, 560R, 10k, 22k`, `1µF`, `BC548B`, `3mm LED` | Plus Stage 5 fix parts: `1k–2.2k`, `100nF`, `330k`, `470k`/`330k` (`R56` test), and `3× 1N4148` (`V_EBO` fixes) |

### 2.2 Mapping the Erica Synths Labor Utilities

Your assembled **Erica Synths mki x es.EDU Labor** covers all signal generation, power, and audio monitoring for core bring-up:

1. **Power Supply (`+12V`, `GND`, `-12V`)**: Feed both breadboards from the Labor's short-circuit-protected power header. Always power **OFF** before inserting `U1`/`U2` or moving parts.
2. **Hands-Free Clock (`OSC`)**: Set the Labor **`OSC`** to **LFO range, square/pulse output (~1–2 Hz)** and patch into `TRIG_IN` (`XS1.T` node) starting in Stage 2A. Fires a rhythmic FM drum hit every half-second while leaving both hands free to turn `TUNE 1`/`TUNE 2`/`DECAY` and probe test points.
3. **Manual Gate / CV (`EG` / `CV`)**: Use the Labor's buffered **`CV`** knob (`0V..+10V`) for `ACC_IN` (`0V` soft vs `+5V` loud), `TUNE_CV_IN` (`0..+10V` pitch floor sweep in Stage 2B), and `DECAY_CV_IN` (`0V..+10V` elongation in Stage 4 and `V_EBO` leak testing in Stage 5D).
4. **Audio Monitoring (`AMP` / `OUT`)**: Connect `AUDIO_OUT` (after `1k` `R60` — or via a temporary `1k` resistor on `TP2`/`TP4` in Stage 1 and `TP5`/`TP6` in Stage 3) to the Labor's **`AMP` / `OUT` input**. **Start with the Labor `AMP` volume turned LOW**, because raw VCOs swing `~9–11 Vpp` and the final FM Drum outputs `~8–12 Vpp`.
5. **16-Slot Interfacing Deck + Overflow**: Mount the 6 panel pots (`R1`–`R6`) and switches (`SW1`–`SW3`) in the Labor's 16-slot interface bay (or on solid-core jumper leads), with `R61` (`100k` null trimpot) right on **Board B** next to `U2`.
6. **Oscilloscope / Labor Scope (if fitted)**: Clip ground to `GND` and probe `TP_TRIG`, `TP_ACC`, `TP1`–`TP9`, and `TP_VCA`. Keep `TP_VCA` DC-coupled during Stage 4 `R61` calibration.

---

## 3. Component Pinouts & Potentiometer Wiring Reference

### 3.1 IC, BJT, Diode & Switch Pinouts

![FM Drum Component Pinouts Card](images/02_component_pinouts_card.png)

> [!CAUTION]
> **Check Your Transistor Part Numbers & `VT12` Gain Bin Before Power-On!**  
> `BC548B` (NPN) and `BC558B` (PNP) have **`1=Collector, 2=Base, 3=Emitter`** when looking at the **flat face with legs pointing down**.  
> Common North American substitutes **`2N3904` (NPN) and `2N3906` (PNP) are REVERSED (`1=Emitter, 2=Base, 3=Collector`)**! Rotate `2N3904`/`2N3906` `180°` (flat face away from you) if substituted.  
> **Critical VCA Rule (`VT12`)**: The **Reference schematic** flags **`!! MUST BE BC548B !!`** on `VT12` (`hFE = 200–450 @ 2 mA`). Never substitute an unbinned `BC548` or high-gain `C`-bin part in `VT12`, as its saturation and reverse-alpha characteristics set the VCA gain and DC offset thump.

#### `U1` (`TL074` DIP-14 — Dual Hard-Synced Triangle-Core VCOs) Pin Assignment Table

| Pin | TL074 Function | FM Drum Net | Stage | Fallback (`1× TL074 + 2× TL072`) |
| :---: | --- | --- | :---: | --- |
| **1** | `1OUT` | `VCO1_SQR` (**`TP8`**, `R37.2`, `R43.2`, `VD10.A`, `VD12.K`) | Stage 1 | `DA1` (`TL074`) Pin 1 |
| **2** | `1IN-` | `VCO1_TRI` (`U1.14`, `C8.2`, `R40.2`, `R44.1`, `R45.1`) | Stage 1 | `DA1` (`TL074`) Pin 2 |
| **3** | `1IN+` | `VCO1_SCHMITT_POS` (`R42.2` `68k`, `R43.1` `100k`) | Stage 1 | `DA1` (`TL074`) Pin 3 |
| **4** | `VCC+` | **`+12V`** (+ `C9` `100nF` to `GND`) | Stage 0 | `DA1` Pin 4 |
| **5** | `2IN+` | `VCO2_SCHMITT_POS` (`R24.2` `100k`, `R26.1` `100k`) | Stage 1 | `DA1` (`TL074`) Pin 5 |
| **6** | `2IN-` | `VCO2_TRI` (`U1.8`, `C2.2`, `R21.2`, `SW1.1`) | Stage 1 | `DA1` (`TL074`) Pin 6 |
| **7** | `2OUT` | `VCO2_SQR` (**`TP3`**, `R17.2`, `R26.2`, `VD8.A`, `VD11.K`) | Stage 1 | `DA1` (`TL074`) Pin 7 |
| **8** | `3OUT` | `VCO2_TRI` (**`TP2`**) | Stage 1 | `DA1` (`TL074`) Pin 8 |
| **9** | `3IN-` | `VCO2_INT_INV` (`R12.2`, `R14.1`, `C2.1`, `VT3.C`) | Stage 1 | `DA1` (`TL074`) Pin 9 |
| **10** | `3IN+` | `VCO2_INT_POS` (`R13.2`, `R18.1` `100k` to `GND`) | Stage 1 | `DA1` (`TL074`) Pin 10 |
| **11** | `VCC-` | **`-12V`** (+ `C10` `100nF` to `GND`) | Stage 0 | `DA1` Pin 11 |
| **12** | `4IN+` | `VCO1_INT_POS` (`R33.2`, `R39.1` `100k` to `GND`) | Stage 1 | `DA1` (`TL074`) Pin 12 |
| **13** | `4IN-` | `VCO1_INT_INV` (`R32.2`, `R36.1`, `C8.1`, `VT8.C`) | Stage 1 | `DA1` (`TL074`) Pin 13 |
| **14** | `4OUT` | `VCO1_TRI` (**`TP4`**) | Stage 1 | `DA1` (`TL074`) Pin 14 |

#### `U2` (`TL074` DIP-14 — Trigger Comparator, Bipolar Decay Buffer/Inverter & VCA Amp) Pin Assignment Table

| Pin | TL074 Function | FM Drum Net | Stage | Fallback (`1× TL074 + 2× TL072`) |
| :---: | --- | --- | :---: | --- |
| **1** | `1OUT` | `TRIG_RAW` (**`TP_TRIG`**, `R20.1`, `R19.2`, `R11.1`, `R31.1`, `VD16.A`) | Stage 2A | `DA2` (`TL072`) Pin 1 |
| **2** | `1IN-` | `TRIG_THRESH` (`R8.2` `100k`, `R9.1` `33k`, `~+2.98V`) | Stage 2A | `DA2` (`TL072`) Pin 2 |
| **3** | `1IN+` | `TRIG_DIFF` (`C1.2`, `R10.1`, `VD1.K`, `VD22.K`) | Stage 2A | `DA2` (`TL072`) Pin 3 |
| **4** | `VCC+` | **`+12V`** (+ `C12` `100nF` to `GND`) | Stage 0 | `DA2` & `DA3` Pin 8 |
| **5** | `2IN+` | `DECAY_ENV` (`VD17.K`, `C19.1`, `R6.1`, `R54.2`) | Stage 4 | `DA3` (`TL072`) Pin 3 |
| **6** | `2IN-` | `DECAY_ENV_BUF` (jumpered to Pin 7) | Stage 4 | `DA3` (`TL072`) Pin 2 |
| **7** | `2OUT` | `DECAY_ENV_BUF` (**`TP7`**, `R66.1`, `R61.1`) | Stage 4 | `DA3` (`TL072`) Pin 1 |
| **8** | `3OUT` | `DECAY_ENV_INV` (`R67.2`, `R61.3`) | Stage 4 | `DA3` (`TL072`) Pin 7 |
| **9** | `3IN-` | `DECAY_INV_SUM` (`R66.2` `100k`, `R67.1` `100k`) | Stage 4 | `DA3` (`TL072`) Pin 6 |
| **10** | `3IN+` | `GND` | Stage 4 | `DA3` (`TL072`) Pin 5 |
| **11** | `VCC-` | **`-12V`** (+ `C13` `100nF` to `GND`) | Stage 0 | `DA2` & `DA3` Pin 4 |
| **12** | `4IN+` | `GND` | Stage 4 | `DA2` (`TL072`) Pin 5 |
| **13** | `4IN-` | `VCA_SUM` (`VT12.E`, `R56.1` `1M`, `R58.1` `330k`) | Stage 4 | `DA2` (`TL072`) Pin 6 |
| **14** | `4OUT` | `VCA_OUT` (**`TP_VCA`**, `R58.2`, `R60.1` `1k`) | Stage 4 | `DA2` (`TL072`) Pin 7 |

### 3.2 Potentiometer & Trimmer Wiring + Pre-Wiring Multimeter Check

![FM Drum Potentiometer and Trimmer Wiring Guide](images/03_potentiometer_wiring_guide.png)

> [!IMPORTANT]
> **Pre-Wiring Multimeter Sanity Check (Takes 30 Seconds, Saves Hours)**  
> Whether using Erica Synths Labor pot daughterboards or loose 9 mm pots, orient the pot **shaft facing you, pins pointing DOWN**:
> - **Pin 1** = Left (`CCW` end) · **Pin 2** = Center (`W`, wiper) · **Pin 3** = Right (`CW` end)
>
> Confirm with your multimeter in Ω mode *before* plugging wires:
> 1. Turn shaft **full CCW**: `R(Pin 1 ↔ Pin 2)` reads `~0 Ω`; `R(Pin 2 ↔ Pin 3)` reads full rated value.
> 2. Turn shaft **full CW**: `R(Pin 2 ↔ Pin 3)` reads `~0 Ω`; `R(Pin 1 ↔ Pin 2)` reads full rated value.

Every panel potentiometer below is wired so **CW = MORE** (higher pitch, deeper pitch sweep, longer pitch decay, more Tune CV, longer drum decay):

| Ref | Panel Label | Taper / Value | Wiring Mode | Pin 1 (`CCW`) | Pin 2 (`Wiper`) | Pin 3 (`CW`) | Full CCW → Full CW Behavior |
| :---: | --- | :---: | --- | --- | --- | --- | --- |
| **`R1`** | `TUNE 1` | `A100k` | Voltage Divider | `TUNE1_BOT` (`VT5.E`; temp `GND` in Stg 1) | `TUNE1_WIPER` (`R28` `33k` → `VD6`) | `TUNE1_TOP` (`R23` `33k` → `+12V`) | `~0V` (stalled below `VD6` `0.65V` knee) → `~+8.6V` high carrier |
| **`R2`** | `TUNE 2` | `A100k` | Voltage Divider | `TUNE2_BOT` (`VT1.E`; temp `GND` in Stg 1) | `TUNE2_WIPER` (`R12`/`R13` `100k`) | `+12V` | `~0V` (VCO2 stalled) → `+12V` (`~1.13 kHz` modulator) |
| **`R3`** | `TUNE DEPTH` | `B1M` | Rheostat (`1+2` tied) | `PENV_DEPTH_IN` (`VD5.K`) | *(tied to Pin 1)* | `PENV_DEPTH_OUT` (`R30` `47k`) | `1 MΩ` (shallow sweep) → `0 Ω` (max pitch drop) |
| **`R4`** | `TUNE DECAY` | `B250k` | Rheostat (`2+3` tied) | `PENV_CAP` (`C3.1`, `TP1`) | `PENV_DECAY_BOT` (`R25` `1k` to `GND`) | *(tied to Pin 2)* | `0 Ω` (`τ = 0.47 ms` fast zap) → `250 kΩ` (`τ ≈ 118 ms` sweep) |
| **`R5`** | `TUNE CV` | `B100k` | Voltage Divider | `GND` | `TUNE_CV_WIPER` (`VD2.A`) | `TUNE_CV_IN` (`R65` `1k` from input) | `0%` CV → `100%` CV (lifts both `VCO1` & `VCO2` floor) |
| **`R6`** | `DECAY` | `A500k` | Rheostat (`2+3` tied) | `DECAY_ENV` (`C19.1`) | `DECAY_DISCH` (`R55` `470k` + `R57` `4.7k`) | *(tied to Pin 2)* | `0 Ω` (`τ ≈ 4.7 ms` blip) → `500 kΩ` (`τ ≈ 505–970 ms` sustain) |
| **`R61`** | `VCA NULL` | `100k` trimmer | Bipolar Divider | `+DECAY_ENV_BUF` (`U2.7`) | `VCA_TRIM_WIPER` (`R56` `1M` → `U2.13`) | `-DECAY_ENV_BUF` (`U2.8`) | **CW shifts `TP_VCA` baseline positive; CCW shifts negative** |

---

## 4. Breadboard Floorplan

![Erica Synths Labor and Dual-Breadboard Floorplan](images/04_labor_breadboard_floorplan.png)

Because FM Drum uses `2× TL074`, `14` transistors, `17+` diodes, `6` pots, and `3` switches, splitting cleanly across **two linked 830-point breadboards** (or an 830-point Board A + 400-point Board B) prevents cramped jumper nests and makes probing effortless:

- **Power Buses (Both Boards)**: Top `+` = **`+12V`**, Top `-` = **`GND`**, Bottom `+` = **`-12V`**, Bottom `-` = **`GND`**. Tie Board A's `+12V`, `-12V`, and `GND` rails solidly across to Board B with short heavy jumpers.
- **Board A — Columns 1–20 (`Stage 2A`)**: Trigger differentiator/clamp, `SW3` manual `TRIG` OR, `R8`/`R9` threshold divider, `R64` `+12V` `ACC` normal, `VT4`, `R22` (`3.3k`), `VT6` (`TP_ACC`), plus Stage 5A LED driver / Stage 5B `V_EBO` audit.
- **Board A — Columns 22–40 (`Stage 2B`)**: `TUNE CV` floor (`R5`, `VD2`, `R16` to `-12V`, `VT1`, `VT5`), pitch-sweep envelope (`R19`, `VD3`, `C3` at `TP1`, `R4`, `R25`, `VD5`, `R3`, `R30`), and `SW1` (`FM`) + `R29` + `VD6`.
- **Board A — Columns 42–63 (`Stage 1`)**: **`U1`** (`TL074` DIP-14 straddling center trench at columns ~48–54, `C9`/`C10` right at pins 4 & 11), `VCO2` (`U1C`/`U1B`/`VT2`/`VT3`), and `VCO1` (`U1D`/`U1A`/`VT7`/`VT8`).
- **Board B — Columns 1–20 (`Stage 3A`)**: Dynamic diode sine shaper (`R44`, `R45`, `VT10`, `R47`, `C17`, `VD13`, `VD14`, `VD15`) and attack click (`VD16`, `R52` → `TP5`).
- **Board B — Columns 22–40 (`Stage 3B`)**: XOR diode bridge (`VD8`/`VD10`/`VD11`/`VD12`), `VT9` (`BC558B`), `R38`, `R41` (to `-12V`), and `VT11` Sallen-Key HPF (`C11`, `C16`, `R46`, `R48`, `R49` to `-12V`, `C18` → `TP6`, `R50`).
- **Board B — Columns 42–63 (`Stage 4`)**: **`U2`** (`TL074` DIP-14 straddling center trench at columns ~48–54, `C12`/`C13` right at pins 4 & 11), decay envelope (`VD17`, `C19`, `R6`, `R55`, `R57`, `VT13`), bipolar null (`U2B`, `U2C`, `R66`/`R67`, `R61`, `R56`), `SW2` (`SHAPE`), and `VT12` (`BC548B`) / `U2D` VCA (`R51`, `R53`, `R54`, `R58`, `R60`).

> [!WARNING]
> **Check for Split Breadboard Power Rails on BOTH Boards!**  
> Many 830-point breadboards break red/blue side bus continuity around columns 30–32 (right between Stages 2A/2B/3A/3B and `U1`/`U2`!). Test end-to-end continuity with your multimeter and **bridge the middle gap** on all four bus strips on both Board A and Board B before wiring `U1` and `U2`!

---

## 5. Incremental Build & Test Steps

![Compact One-Page Stage-by-Stage Bench Cheat Sheet](images/05_stage_by_stage_schematics.png)

![Expected Scope Waveforms, Sallen-Key HPF and Stage 5 Audit Curves](images/06_expected_waveforms_and_audit_ab.png)

> [!TIP]
> **Reading the Embedded KiCad Schematics Below**: Each build stage embeds a cropped, 1:1 vector export from `fm_drum.kicad_sch`. **Gray dashed boxes** mark omitted PCB power-entry/`BAT54S` parts (or deferred sync BJTs in Stage 1), **rose dashed boxes** mark Stage 5 audit experiments, and **green/blue/teal/amber pills** show exact Erica Synths Labor hookups.

### Stage 0: Labor Setup & Power Rail Check

![KiCad Schematic — Stage 0 Power Rails and U1E/U2E Decoupling](schematics/stage0_power_decoupling.svg)

1. Power **OFF** the Erica Synths Labor.
2. Bridge any split middle gaps on **both** Board A and Board B's top and bottom power buses, tie each board's top `-` bus to its bottom `-` bus (`GND`), and link `+12V`, `GND`, and `-12V` cleanly from Board A to Board B.
3. Wire `+12V`, `GND`, and `-12V` from the Labor power header to Board A's rails:
   - Labor `+12V` → Top `+` rail (red)
   - Labor `GND` → Top `-` rail (black)
   - Labor `-12V` → Bottom `+` rail (blue)
4. *(Optional)* Insert `C4` (`47µF`, `+` to `+12V`, `-` to `GND`) and `C5` (`47µF`, `+` to `GND`, `-` to `-12V`) near the power entry wires.
5. **Power ON** and measure with your multimeter referenced to `GND` on **both** Board A and Board B (far right end):
   - Top `+` rail = **`+11.9V` to `+12.1V`**
   - Bottom `+` rail = **`-11.9V` to `-12.1V`**
6. **Power OFF**. Insert **`U1`** (`TL074` DIP-14, Board A columns ~48–54) and **`U2`** (`TL074` DIP-14, Board B columns ~48–54) straddling the center trench, both oriented with Pin 1 bottom-left (notch left).
7. Place **`C9`/`C10` (`100nF`)** right at `U1` pins 4 & 11 to `GND`, and **`C12`/`C13` (`100nF`)** right at `U2` pins 4 & 11 to `GND`.
8. Wire `U1` & `U2` Pin 4 → `+12V` and Pin 11 → `-12V`.

---

### Stage 1: Dual Triangle-Core VCOs & `SW1` (`FM`) (`U1A`–`U1D`, `VT2`, `VT7`, `R1`, `R2`) — First Sound!

![KiCad Schematic — Stage 1 Dual Hard-Synced VCOs and FM Switch](schematics/stage1_dual_vcos.svg)

1. **Park all 4 unused `U2` op-amp sections safely as unity buffers** on Board B so none can float or oscillate:
   - `U2A`: Pin 3 → `GND`, Pin 2 → Pin 1
   - `U2B`: Pin 5 → `GND`, Pin 6 → Pin 7
   - `U2C`: Pin 10 → `GND`, Pin 9 → Pin 8
   - `U2D`: Pin 12 → `GND`, Pin 13 → Pin 14
2. **Wire `VCO2` Modulator (`U1C` integrator + `U1B` Schmitt trigger, `VT2`)**:
   - **`R2` (`TUNE 2`, `A100k`)**: Pin `3` → `+12V`, Pin `1` → **temporary `GND`** (until `VT1` is added in Stage 2B), Pin `2` → `TUNE2_WIPER`.
   - `R12` (`100k`): `TUNE2_WIPER` → `U1.9` (`VCO2_INT_INV`)
   - `R13` (`100k`): `TUNE2_WIPER` → `U1.10` (`VCO2_INT_POS`)
   - `R18` (`100k`): `U1.10` → `GND`
   - `C2` (`2.2nF`): `U1.9` → `U1.8` (`VCO2_TRI`, **`TP2`**)
   - `R14` (`51k` or `47k`): `U1.9` → `VT2.C` (`BC548B` pin 1)
   - `VT2` (`BC548B` NPN): Collector (pin 1) ← `R14`, Base (pin 2) ← `R17` (`100k`) ← `U1.7` (`VCO2_SQR`), Emitter (pin 3) → `GND`
   - `R24` (`100k`): `U1.5` (`VCO2_SCHMITT_POS`) → `GND`
   - `R26` (`100k`): `U1.5` → `U1.7` (**`TP3`**)
   - Jumper `U1.6` → `U1.8` (`VCO2_TRI`)
   - *(Leave `VT3`/`R11`/`R21` hard-sync off until Stage 2A.)*
3. **Wire `SW1` (`FM`) & `VD6` Clamp**:
   - **`SW1` (`FM`, SPDT)**: Pin `1` (`ON`) → `U1.8` (`VCO2_TRI` / `TP2`), Pin `2` (`COM`) → `R29` (`100k`) → `VCO1_PITCH_SUM`, Pin `3` (`OFF`) → `GND`.
   - `VD6` (`1N4148`): Anode → `VCO1_PITCH_SUM`, Cathode (band) → `VCO1_PITCH_POS`.
4. **Wire `VCO1` Carrier (`U1D` integrator + `U1A` Schmitt trigger, `VT7`)**:
   - **`R1` (`TUNE 1`, `A100k`)**: Pin `3` → `R23` (`33k`) → `+12V`, Pin `1` → **temporary `GND`** (until `VT5` is added in Stage 2B), Pin `2` → `R28` (`33k`) → `VCO1_PITCH_SUM`.
   - `R32` (`100k`): `VCO1_PITCH_POS` → `U1.13` (`VCO1_INT_INV`)
   - `R33` (`100k`): `VCO1_PITCH_POS` → `U1.12` (`VCO1_INT_POS`)
   - `R39` (`100k`): `U1.12` → `GND`
   - `C8` (`330pF`): `U1.13` → `U1.14` (`VCO1_TRI`, **`TP4`**)
   - `R36` (`51k` or `47k`): `U1.13` → `VT7.C` (`BC548B` pin 1)
   - `VT7` (`BC548B` NPN): Collector (pin 1) ← `R36`, Base (pin 2) ← `R37` (`100k`) ← `U1.1` (`VCO1_SQR`), Emitter (pin 3) → `GND`
   - `R42` (`68k`): `U1.3` (`VCO1_SCHMITT_POS`) → `GND`
   - `R43` (`100k`): `U1.3` → `U1.1` (**`TP8`**)
   - Jumper `U1.2` → `U1.14` (`VCO1_TRI`)
   - *(Leave `VT8`/`R31`/`R40` hard-sync off until Stage 2A.)*
5. **Temporary Audio Monitor**:
   - Connect `TP4` (`U1.14`, `VCO1_TRI`) → temporary `1k` resistor → Labor `AMP / OUT` input. Set `AMP` gain **LOW**!
6. **Power ON & Verify Stage 1**:
   - Turn **`R1` (`TUNE 1`)** past ~20% CW (needed to clear `VD6`'s `~0.65V` diode drop): you should hear a clean, bright carrier triangle tone! Sweeping `R1` CW raises pitch smoothly (`~800 Hz` to `~7+ kHz`).
   - Flip **`SW1` (`FM`)** to Pin `1` (`ON`) and turn **`R2` (`TUNE 2`)** CW (`~100 Hz` to `~1.13 kHz`): you should hear classic analog linear FM timbres (`VD6` rectifies negative FM swings into one-sided harmonic modulation). Flipping `SW1` to `OFF` restores pure carrier tone.
   - **Scope check** *(if available)*: `TP2` (`VCO2_TRI`) swings `±5.65V` (`TL074H`) / `±5.25V` (`TL074CN`); `TP4` (`VCO1_TRI`) swings `±4.57V` / `±4.25V`; `TP3` & `TP8` are clean rail-to-rail square waves.

---

### Stage 2A: Trigger Comparator, Manual `TRIG` (`SW3`), Accent (`VT4`/`VT6`) & Hard Sync (`VT3`/`VT8`)

![KiCad Schematic — Stage 2A Trigger Comparator, Manual TRIG, Accent Shunt and Hard Sync](schematics/stage2a_trigger_accent.svg)

1. **Power OFF**. Remove the temporary `U2A` unity-follower jumpers (`3→GND`, `2→1`) on Board B (keep `U2B`, `U2C`, `U2D` parked for now).
2. **External Trigger Differentiator & Comparator (`U2A`)**:
   - `R7` (`100k`): `TRIG_IN` → `GND`
   - `C1` (`10nF`): `TRIG_IN` → `U2.3` (`TRIG_DIFF`)
   - `R10` (`39k`): `U2.3` → `GND`
   - `VD1` (`1N4148`): Anode → `GND`, Cathode (band) → `U2.3`
   - `R8` (`100k`): `+12V` → `U2.2` (`TRIG_THRESH`)
   - `R9` (`33k`): `U2.2` → `GND`
3. **Manual `TRIG` Parallel Differentiator & Diode-OR (`SW3`)**:
   - `SW3` (momentary NO): Pin `1` → `+12V`, Pin `2` → `SW3_OUT`
   - `R62` (`1k`): `SW3_OUT` → `SW3_LIM`
   - `R63` (`100k`): `SW3_LIM` → `GND`
   - `C1B` (`10nF`): `SW3_LIM` → `SW3_DIFF`
   - `VD21` (`1N4148`): Anode → `GND`, Cathode (band) → `SW3_DIFF`
   - `VD22` (`1N4148`): Anode → `SW3_DIFF`, Cathode (band) → `U2.3` (`TRIG_DIFF`)
4. **Accent Shunt & Trigger Buffer (`VT4`, `VT6`, `R22 = 3.3k`)**:
   - `R64` (`100k`, `ACC` `+12V` normalling): `+12V` → `ACC_IN` *(leave a jumper slot so you can test `ACC_IN` unpatched vs `GND` vs `+5V`)*
   - `R15` (`1k`): `ACC_IN` → `VT4.B` (`BC558B` pin 2)
   - `VT4` (`BC558B` PNP): Collector (pin 1) → `GND`, Emitter (pin 3) → `R22` (`3.3k`) → `TRIG_LEVEL`
   - `R20` (`10k`): `U2.1` (`TRIG_RAW`, **`TP_TRIG`**) → `TRIG_LEVEL`
   - `VT6` (`BC548B` NPN): Collector (pin 1) → `+12V`, Base (pin 2) → `TRIG_LEVEL`, Emitter (pin 3) → `TRIG_ACC_PULSE` (**`TP_ACC`**)
   - `R27` (`100k`): `TP_ACC` → `GND`
5. **Hard-Sync Transistors (`VT3` on `VCO2`, `VT8` on `VCO1`)**:
   - `R11` (`1M`): `TP_TRIG` (`U2.1`) → `VT3.B` (`BC548B` pin 2)
   - `VT3` (`BC548B` NPN): Collector (pin 1) → `U1.9` (`VCO2_INT_INV`), Emitter (pin 3) → `R21` (`10k`) → `TP2` (`U1.8`)
   - `R31` (`1M`): `TP_TRIG` (`U2.1`) → `VT8.B` (`BC548B` pin 2)
   - `VT8` (`BC548B` NPN): Collector (pin 1) → `U1.13` (`VCO1_INT_INV`), Emitter (pin 3) → `R40` (`10k`) → `TP4` (`U1.14`)
6. **Patch & Verify Stage 2A**:
   - Patch Labor `OSC` (LFO square ~1–2 Hz) → `TRIG_IN`. Power **ON**.
   - **Threshold DMM check**: `U2.2` (`TRIG_THRESH`) measures **`~+2.98V` DC**.
   - **Comparator (`TP_TRIG` / `U2.1`)**: Idles near `-10.5V` (`TL074CN`) or `-11.3V` (`TL074H`) and snaps positive (`~0.4 ms` pulse) on every `OSC` rising edge and every `SW3` press, resetting both VCOs cleanly to phase `0` (audible click/reset on `TP4`).
   - **Manual `SW3` Isolation Checks**:
     1. Jumper `TRIG_IN` straight to `GND` (`0V`) and press `SW3` → **both VCOs still hard-sync cleanly**!
     2. Hold `SW3` down continuously while `OSC` is running → **`OSC` triggers still pass unblocked**!
   - **Accent (`ACC_IN`) Checks on `TP_ACC` (`VT6.E`)**:
     1. **Unpatched (`R64` pulling `ACC_IN` to `+12V`)**: `TP_ACC` peaks near **`~+10.0V–+10.5V`**.
     2. **Jumper `ACC_IN` to `GND` (`0V` patched)**: `VT4` shunts `TRIG_LEVEL` via `R22 = 3.3k` and `TP_ACC` drops to **`~+2.0V–+2.4V`**.
     3. **Patch Labor `CV` set to `+5V` into `ACC_IN`** (replacing `R64`): Full **`~+10.0V–+10.5V`** pulse returns!

---

### Stage 2B: `TUNE CV` Floor (`VT1`/`VT5`) & Pitch-Sweep Envelope (`C3`, `R3`, `R4`, `R5`)

![KiCad Schematic — Stage 2B Tune CV Floor and Pitch-Sweep Envelope](schematics/stage2b_pitch_env_tunecv.svg)

1. **Power OFF**. Rewire `R1` Pin `1` and `R2` Pin `1` off temporary `GND` onto `VT5.E` and `VT1.E` below:
2. **Shared Unipolar `TUNE CV` Floor (`R5`, `VD2`, `R16`, `VT1`, `VT5`)**:
   - **`R5` (`TUNE CV`, `B100k`)**: Pin `1` → `GND`, Pin `3` → `R65` (`1k`) ← `TUNE_CV_IN` *(tie `TUNE_CV_IN` to `GND` when unpatched)*, Pin `2` → `VD2.A` (`1N4148`).
   - `VD2`: Cathode (band) → `CV_FLOOR`
   - `R16` (`1M`): `CV_FLOOR` → **`-12V`** *(ensures `VT1`/`VT5` pull all the way to `~0V` when `TUNE CV = 0V`!)*
   - `VT1` (`BC558B` PNP): Collector (pin 1) → `GND`, Base (pin 2) → `CV_FLOOR`, Emitter (pin 3) → **`R2` Pin `1`** (`TUNE2_BOT`)
   - `VT5` (`BC558B` PNP): Collector (pin 1) → `GND`, Base (pin 2) → `CV_FLOOR`, Emitter (pin 3) → **`R1` Pin `1`** (`TUNE1_BOT`)
3. **Pitch-Sweep Envelope (`C3`, `R4`, `R3`)**:
   - `R19` (`470 Ω`): `TP_TRIG` (`U2.1`) → `VD3.A` (`1N4148`)
   - `VD3`: Cathode (band) → `PENV_CAP` (**`TP1`**)
   - `C3` (`470nF`): `PENV_CAP` → `GND`
   - **`R4` (`TUNE DECAY`, `B250k`)**: Pin `1` → `PENV_CAP`, tie Pins `2 + 3` → `R25` (`1k`) → `GND`
   - `VD5` (`1N4148`): Anode → `PENV_CAP`, Cathode (band) → `PENV_DEPTH_IN`
   - **`R3` (`TUNE DEPTH`, `B1M`)**: tie Pins `1 + 2` → `PENV_DEPTH_IN`, Pin `3` → `R30` (`47k`) → `VCO1_PITCH_SUM` (node between `R28`, `R29`, and `VD6.A`)
4. **Power ON & Verify Stage 2B**:
   - **`R3` (`TUNE DEPTH`) + `R4` (`TUNE DECAY`)**: Turning both **CW** creates an aggressive downward FM drum pitch sweep (`~9–10V` peak at `TP1` decaying smoothly over `0.47 ms` to `~118 ms`) on every `OSC` or `SW3` trigger!
   - **`R5` (`TUNE CV`)**: Patch Labor `CV` (`0V..+10V`) into `TUNE_CV_IN` and turn `R5` **CW** — both `VCO1` and `VCO2` rise cleanly together (tracking pitch while preserving FM ratio!). Return `TUNE_CV_IN` to `GND` when done.

---

### Stage 3: Sine Shaper + Click (`3A`) & XOR Ring Mod + Sallen-Key HPF (`3B`)

![KiCad Schematic — Stage 3 Sine Shaper, Click, XOR Ring Modulator and Sallen-Key HPF](schematics/stage3_shaper_rm_hpf.svg)

1. **Power OFF**. Move your temporary `1k` monitor lead off `TP4` (`U1.14`).
2. **Stage 3A — Dynamic Diode Sine Shaper & Attack Click (Board B Left)**:
   - `R44` (`10k`): `VCO1_TRI` (`TP4` on Board A) → `SINE_OUT` (**`TP5`**)
   - `R45` (`2k`): `VCO1_TRI` → `VT10.C` (`BC548B` pin 1)
   - `VT10` (`BC548B` NPN): Collector (pin 1) ← `R45`, Emitter (pin 3) → `SINE_OUT` (`TP5`), Base (pin 2) → `R47` (`470k`) → `TIMBRE_ENV`
   - `VD13` (`1N4148`): Anode → `TP_ACC` (`VT6.E`), Cathode (band) → `TIMBRE_ENV`
   - `C17` (`5.6nF`): `TIMBRE_ENV` → `GND`
   - `VD14` (`1N4148`): Anode → `SINE_OUT`, Cathode (band) → `GND`
   - `VD15` (`1N4148`): Anode → `GND`, Cathode (band) → `SINE_OUT` *(antiparallel `±0.65V` diode soft clipper)*
   - `VD16` (`1N4148`): Anode → `TP_TRIG` (`U2.1`), Cathode (band) → `R52` (`39k`) → `SINE_OUT` *(attack click)*
   - **Quick Stage 3A Check**: Listen to `TP5` via your temporary `1k` resistor (`AMP` LOW) — `VCO1` now sounds warm and rounded (`±0.65V` soft-clipped sine) with a snappy attack harmonic swell (`VT10`/`C17`) and transient click (`VD16`) on every hit! Power **OFF**.
3. **Stage 3B — XOR Diode-Bridge Ring Modulator & `VT11` Sallen-Key HPF (Board B Middle)**:
   - Double-check all four bridge diode bands (`K`):
     - `VD8` (`1N4148`): Anode → `VCO2_SQR` (`TP3`), **Cathode (band) → `RM_TOP`**
     - `VD10` (`1N4148`): Anode → `VCO1_SQR` (`TP8`), **Cathode (band) → `RM_TOP`**
     - `VD11` (`1N4148`): **Anode → `RM_BOT`**, Cathode (band) → `VCO2_SQR` (`TP3`)
     - `VD12` (`1N4148`): **Anode → `RM_BOT`**, Cathode (band) → `VCO1_SQR` (`TP8`)
   - `R38` (`100k`): `RM_BOT` → `VT9.B` (`BC558B` pin 2)
   - `VT9` (`BC558B` PNP): Emitter (pin 3) → `RM_TOP`, Base (pin 2) ← `R38`, Collector (pin 1) → `RM_OUT` (**`TP9`**)
   - `R41` (`10k`): `RM_OUT` → **`-12V`**
   - `C11` (`470pF`): `RM_OUT` → `HP_MID`
   - `C16` (`470pF`): `HP_MID` → `VT11.B` (`BC548B` pin 2)
   - `R48` (`200k` or `2× 100k` series): `VT11.B` → `GND`
   - `VT11` (`BC548B` NPN): Collector (pin 1) → **`+12V`**, Base (pin 2) ← `C16`/`R48`, Emitter (pin 3) → `HP_EMIT`
   - `R46` (`10k`): `HP_MID` → `HP_EMIT` *(Sallen-Key feedback)*
   - `R49` (`10k`): `HP_EMIT` → **`-12V`**
   - `C18` (`15nF`): `HP_EMIT` → `HP_OUT` (**`TP6`**)
   - `R50` (`18k`): `TP6` → `PULSE_OUT`
   - **Quick Stage 3B Check**: Listen to `TP9` (raw XOR metallic buzz) and `TP6` / `PULSE_OUT` via your temporary `1k` resistor (`AMP` LOW) — `TP6` should sound crisp, bright, and high-passed (`f_c ≈ 7.57 kHz`), transforming dramatically as you sweep `TUNE 1` and `TUNE 2`! Power **OFF**.

---

### Stage 4: Decay Env, Bipolar Offset Null (`U2B`/`U2C`/`R61`), `VT12` VCA & `OUT`

![KiCad Schematic — Stage 4 Decay Envelope, Bipolar VCA Offset Null and Output](schematics/stage4_decay_vca_output.svg)

1. **Power OFF**. Remove the temporary `U2B`, `U2C`, and `U2D` unity-follower jumpers on Board B, and remove your temporary `1k` monitor resistor from `TP6`.
2. **Decay Envelope (`VD17`, `C19`, `R6`, `VT13`)**:
   - `VD17` (`1N4148`): Anode → `TP_ACC` (`VT6.E`), Cathode (band) → `DECAY_ENV`
   - `C19` (`1µF` box film): `DECAY_ENV` → `GND`
   - **`R6` (`DECAY`, `A500k`)**: Pin `1` → `DECAY_ENV`, tie Pins `2 + 3` → `DECAY_DISCH`
   - `R55` (`470k`): `DECAY_DISCH` → `GND`
   - `R57` (`4.7k`): `DECAY_DISCH` → `VT13.E` (`BC558B` pin 3)
   - `VT13` (`BC558B` PNP): Collector (pin 1) → `GND`, Emitter (pin 3) ← `R57`, Base (pin 2) → `R59` (`1k`) ← `DECAY_CV_IN`
   - **Tie `DECAY_CV_IN` to `GND`** for Stage 4 (just like `XS4.TN`; `+10V` `DECAY CV` bleed is audited separately in Stage 5D).
3. **Bipolar `±DECAY_ENV_BUF` Null (`U2B`, `U2C`, `R61`, `R56`)**:
   - `U2B` unity buffer: `U2.5` (`+`) ← `DECAY_ENV`, jumper `U2.6` (`-`) → `U2.7` (`+DECAY_ENV_BUF`, **`TP7`**)
   - `U2C` `-1×` inverter: `R66` (`100k`) from `U2.7` → `U2.9` (`-`); `R67` (`100k`) from `U2.9` → `U2.8` (`-DECAY_ENV_BUF`); `U2.10` (`+`) → `GND`
   - **`R61` (`100k` trimpot/pot)**: Pin `1` (`CCW`) → `U2.7` (`+DECAY_ENV_BUF`), Pin `3` (`CW`) → `U2.8` (`-DECAY_ENV_BUF`), Pin `2` (`W`) → `R56` (`1M`) → `U2.13` (`VCA_SUM`)
4. **`SW2` (`SHAPE`), `VT12` (`!! MUST BE BC548B !!`) VCA & `U2D` Output**:
   - **`SW2` (`SHAPE`, SPDT)**: Pin `1` (`SINE`) → `SINE_OUT` (`TP5`), Pin `3` (`PULSE`) → `PULSE_OUT` (`R50.1`), Pin `2` (`COM`) → `R51` (`2k`) → `VCA_IN`
   - `R53` (`47 Ω`): `VCA_IN` → `GND`
   - **`VT12` (`BC548B` NPN, explicit `B`-bin!)**: Collector (pin 1) → `VCA_IN`, Base (pin 2) ← `R54` (`470k`) ← `DECAY_ENV`, Emitter (pin 3) → `U2.13` (`VCA_SUM`)
   - `U2D` transimpedance amp: `U2.12` (`+`) → `GND`, `R58` (`330k`) from `U2.13` (`-`) → `U2.14` (`VCA_OUT`, **`TP_VCA`**)
   - `R60` (`1k`): `TP_VCA` (`U2.14`) → `AUDIO_OUT` → Labor `AMP / OUT` input (**start `AMP` gain LOW!**)
5. **Power ON, Null `R61` & Verify Complete Core FM Drum**:
   - **Audio check**: You should hear the full Konstruct-8 FM Drum! Toggle `SW2` (`SINE` warm bass/tom/bongo vs `PULSE` metallic hi-hat/clang/bell), toggle `SW1` (`FM`), sweep `R1`–`R6`, and test `ACC_IN` (`0V` soft vs unpatched `+12V` loud)!
   - **Bipolar `R61` Null Calibration**: DC-couple your oscilloscope to **`TP_VCA` (`U2.14`)**, trigger continuously with Labor `OSC`, and watch the envelope baseline jump above or below `0V`. Adjust `R61` (**CW shifts the baseline positive; CCW shifts it negative**) until the decaying drum waveform sits symmetrically centered at **`0.00V` DC** with zero DC thump in both `SINE` and `PULSE` modes!
   - **Decaying `DECAY_ENV` Check (`TP7`)**: Confirm `TP7` (`U2.7`) idles at `0.00V` DC, peaks around `~9–10V` when accented (`~1.5–2V` when `ACC=0V`), and stretches smoothly when patching `+2V..+5V` from Labor `CV` into `DECAY_CV_IN` (return `DECAY_CV_IN` to `GND` afterward).

---

### Stage 5 (Critical Pre-Fab Audit Verification Experiments)

Before freezing the FM Drum PCB revision, use this working breadboard to empirically reproduce and validate **all four** Category 2 findings from [`docs/research/standalone-modules-vs-reference-schematics.md`](../../research/standalone-modules-vs-reference-schematics.md):

#### 5A. `D_TRIG` LED Loading (`C_LED = 1µF`) & `+3.3V` Unaccented Dropout A/B Test (MEDIUM Audit Finding)

![KiCad Schematic — Stage 5A Buffered Current-Sink LED Driver Audit Experiment](schematics/stage5a_led_driver.svg)

1. **Record Unloaded Baseline**: With `OSC` set to `+5V` (and optionally `+3.3V` via a `10k`/`18k` divider) and `ACC_IN` unpatched (`+12V` via `R64`), measure peak voltage at `TP_ACC` (`VT6.E`) and `TP7` (`U2B.7`, tracking `C19`).
2. **Add Current `fm_drum.py` LED Sink**: Wire on Board A:
   - `R_LED_CHG` (`100 Ω`): `TP_ACC` → `VD_LED` (`1N4148`, Anode → `R_LED_CHG`, Cathode → `LED_ENV`)
   - `C_LED` (`1µF`): `LED_ENV` → `GND`
   - `R_LED_TOP` (`10k`): `LED_ENV` → `LED_BASE`; `R_LED_BOT` (`22k`): `LED_BASE` → `GND`
   - `VT14` (`BC548B` NPN): Base (pin 2) → `LED_BASE`, Emitter (pin 3) → `R_LED_E` (`560 Ω`) → `GND`, Collector (pin 1) → `D_TRIG.K` (flat edge)
   - `D_TRIG` (`3mm` LED): Anode (long leg) → `R_LED_C` (`220 Ω`) → `+12V`
3. **Observe Both Bugs**:
   - `C_LED` (`1µF` via `100 Ω`) loads `VT6.E` in parallel with `C19`, dropping `V(C19)` / `TP7` peak by **`~10%`** on `+5V` triggers (`9.79V → 8.81V`) and **`~14%`** on `+3.3V` triggers (`6.87V → 5.89V`).
   - Jumper `ACC_IN` to `GND` (`0V` unaccented) with a `+3.3V` trigger: `V(C_LED)` reaches only `~0.62V` (`LED_BASE ≈ 0.43V < V_BE`) → **`D_TRIG` stays dark (`0 mA`)**!
4. **Validate Candidate Fix**: Increase `R_LED_CHG` to **`1k–2.2k`**, scale `C_LED` → **`100nF`** + `R_LED_TOP`/`R_LED_BOT` → **`100k`/`220k`** (or `330k`), and adjust `R_LED_E` if needed so `TP7` recovers within `<1–2%` of baseline while `D_TRIG` flashes cleanly on unaccented `+3.3V` and `+5V` hits.

#### 5B. `VT4` / `VT6` Continuous Idle Reverse `V_EBO` Avalanche (HIGH Audit Finding)

1. **Observe Unprotected Behavior**: Stop triggers (`OSC` unplugged; `U2.1` idles at `~-10.5..-11.3V`). With `ACC_IN` unpatched (`R64` pulling to `+12V`), measure `ACC_EMIT` (`VT4.E`) and `TRIG_LEVEL` (`VT6.B`) with your DMM:
   - `VT4` sees **`~22.8V` open-circuit reverse bias** (`V_EBO(max) = -5V`) and avalanches continuously (`~300 µA`), pulling `VT6.B` to **`~-8.3V`** (exceeding `BC848B` `6.0V` `|V_EBO|_max`!).
   - Patch `+5V..+10V` from Labor `CV` directly into `ACC_IN` (`R15`) and watch reverse avalanche current rise (`~0.61–0.94 mA`).
2. **Validate `protect_bjt_vebo` Fix (`2× 1N4148`)**:
   - Add **`1N4148` #1**: Anode → `GND`, Cathode → `TRIG_LEVEL` (`VT6.B`).
   - Add **`1N4148` #2**: Anode → `R22` (`3.3k`), Cathode → `VT4.E`.
   - Re-test `ACC_IN` unpatched, `0V`, and `+10V`: confirm `TRIG_LEVEL` clamps cleanly at **`~-0.65V`** with zero reverse avalanche across both transistors!

#### 5C. Bipolar VCA Null Range (`R56 = 1M` vs `470k`/`330k`) (MEDIUM Audit Finding)

1. **Test Stock `R56 = 1M`**: Temporarily inject a simulated `-3 mV` to `-4 mV` `V_os` (within `TL074H` max spec) or observe how close `R61` is to its CCW/CW end stop when nulling `TP_VCA` across multiple `TL074` chips. At `1M`, `R61` delivers at most `±10.0 µA`, leaving up to `-2.4V` thump if `U2D` has `V_os = -4 mV`.
2. **Validate Lower `R56`**: Swap `R56` from `1M` to **`470k`** (`±21.3 µA`) or **`330k`** (`±30.3 µA`), and verify `R61` nulls `TP_VCA` cleanly to `0.00V` closer to mid-travel with generous margin on both sides!

#### 5D. `VT13` `DECAY CV > +6.5V` Reverse `V_EBO` Idle VCA Bleed (MEDIUM Audit Finding)

1. **Observe the Bleed**: With triggers stopped, turn `R6` (`DECAY`) full CCW (`0 Ω`), turn `SW1` (`FM`) `OFF` (`VCO1` audible drone if VCA opens), and slowly sweep Labor `CV` into `DECAY_CV_IN` (`R59`) from `0V` up to `+10V`.
2. **Watch `TP7` (`DECAY_ENV_BUF`)**: Above `~+6.5V–+7.0V` on `DECAY_CV_IN`, `VT13` (`BC558B`, `|V_EBO|_max = 5V`) enters reverse breakdown and leaks DC current into `C19`, lifting `TP7` positive and causing **continuous idle VCO1 bleed/drone at `AUDIO_OUT`**!
3. **Validate Series Blocking Diode Fix**: Insert a `1N4148` in `DECAY_EMIT` (**Anode → `R57` (`4.7k`), Cathode (band) → `VT13.E`**). Sweep `DECAY_CV_IN` across `0V..+10V` again — confirm `TP7` stays at `0.00V` with zero idle drone while positive `DECAY CV` still stretches `R6` decay cleanly!

---

## 6. Troubleshooting Matrix

| Symptom | Most Likely Cause | Fix |
| --- | --- | --- |
| **No sound, `U1`/`U2` get warm, or rails collapse** | `U1` or `U2` inserted backwards, or `+12V`/`-12V` swapped | Power OFF immediately. Verify Pin 1 notches, Pin 4 = `+12V`, Pin 11 = `-12V` on both ICs. |
| **Stage 1 VCO1 silent when `TUNE 1` is CCW** | `TUNE 1` wiper below `VD6` `~0.65V` silicon knee (`R1` near full CCW stalls VCO1) | Turn `R1` (`TUNE 1`) past `~20%` CW; check `TP8` and `TP4` on scope. |
| **Stage 1/4 dead or `U1`/`U2` buzzes** | Split breadboard power rail gap unbridged, or `U2` sections left floating | Check `+12V`/`-12V`/`GND` at far ends of both boards; bridge middle gaps; park unused op-amps as buffers. |
| **No trigger, or `ACC` stuck soft/loud** | `VT4`/`VT6` pinout reversed (`2N3904`/`2N3906` vs `BC548B`/`BC558B`), or `R22` wrong value | Check TO-92 pinout (`BC548B/558B` = `C-B-E`, `2N3904/3906` = `E-B-C`). Verify `R22 = 3.3k` and `R64 = 100k` to `+12V`. |
| **`PULSE` mode silent (`TP9` / `TP6` dead)** | One of `VD8`/`VD10`/`VD11`/`VD12` ring-mod diodes backwards, or `R41`/`R49` missing `-12V` | Verify `VD8`/`VD10` bands (`K`) face `VT9.E`, `VD11`/`VD12` anodes face `R38`; verify `R41` & `R49` go to **`-12V`** (not `GND`). |
| **Heavy VCA click/thump or distorted output in Stage 4** | Wrong BJT bin in `VT12` (`C`-bin or `2N3904`), or `R61` not nulled | Verify **`VT12` is `BC548B` (`1=C, 2=B, 3=E`)**; DC-couple scope to `TP_VCA` and adjust `R61` to `0.00V` baseline (`Stage 5C` if `R61` hits end stop). |
| **Continuous VCO1 drone at idle in Stage 4/5** | `DECAY_CV_IN` above `+6.5V` driving `VT13` into reverse `V_EBO` breakdown (`Stage 5D`) | Tie `DECAY_CV_IN` to `GND` in Stage 4 (or add the Stage 5D series blocking diode at `VT13.E`). |

---

## 7. Bench Sign-Off Checklist

Record measured values on your breadboards before moving to PCB revision / fabrication:

| Check | Test Point / Control | Expected Result | Measured | Pass |
| --- | --- | --- | --- | :---: |
| **0.1** | Board A & B `+` / `-` rails | `+12.0V ± 0.2V` and `-12.0V ± 0.2V` (relative to `GND`, bridged across center on both boards!) | | ☐ |
| **1.1** | `TP2`/`TP3` (`VCO2`) & `TP4`/`TP8` (`VCO1`) | Symmetrical triangles (`±5.65V` / `±4.57V` `TL074H`); `R1`/`R2` CW raise pitch; `SW1` switches linear FM cleanly | | ☐ |
| **2.1** | `TP_TRIG` (`U2.1`), `TP_ACC` (`VT6.E`), `SW3` | `U2.2 ≈ +2.98V`; hard syncs VCOs on `OSC` & `SW3`; `TP_ACC` steps `~2.2V` (`0V` ACC) ↔ `~10.5V` (unpatched/`+5V`) | | ☐ |
| **2.2** | `TP1` (`C3`) & `R3`/`R4`/`R5` | `R3` & `R4` CW deepen/lengthen pitch sweep; `R5` + Labor `CV` (`0..+10V`) shifts `VCO1` & `VCO2` floor together | | ☐ |
| **3.1** | `TP5` (`SINE_OUT`), `TP9` (`RM_OUT`), `TP6` (`HP_OUT`) | Warm `±0.65V` clipped sine + click (`TP5`); metallic `~7.57 kHz` high-passed ring-mod clang (`TP6`) | | ☐ |
| **4.1** | `TP7` (`U2B.7`), `SW2` (`SHAPE`), `TP_VCA` (`R61`) | `TP7` idles `0.00V` & stretches with `DECAY` (`R6`); `VT12` (`BC548B`) VCA + `R61` null centers `TP_VCA` at `0.00V` DC | | ☐ |
| **5.1** | *(Audit 5A)* `D_TRIG` LED A/B | Reproduced `C_LED=1µF/100R` droop (`-10..-14%`) & `+3.3V` unacc `0 mA` dropout vs fixed (`1–2.2k` + `100nF`) | | ☐ |
| **5.2** | *(Audit 5B)* `VT4`/`VT6` `V_EBO` | Reproduced idle `~-8.3V` at `VT6.B` & `VT4` avalanche vs `-0.65V` clamp with 2× `1N4148` fix | | ☐ |
| **5.3** | *(Audit 5C)* `R56` Null Range | Verified `R56 = 1M` (`±10 µA`) vs `470k`/`330k` (`±21..30 µA`) margin on `R61` | | ☐ |
| **5.4** | *(Audit 5D)* `VT13` `DECAY CV` | Reproduced `>+6.5V` `DECAY CV` idle VCA drone at `TP7`/`OUT` vs zero bleed with series blocking diode | | ☐ |

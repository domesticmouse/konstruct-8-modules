# Hi-Hat — Breadboard Verification Guide (Erica Synths EDU Labor)

> **Goal**: Verify the rebuilt Konstruct-8 **Hi-Hat** **Voice** (`modules/hi-hat/`) on a solderless breadboard using your **Erica Synths mki x es.EDU DIY Labor (Assembled)**, loose potentiometers, and standard through-hole parts — confirming the `1× TL074` op-amp consolidation (`U1`), TI `CD40106BE` variable-`VDD` six-oscillator cluster (`DD1`) with `R11 = 51k` (`DD1_VDD >= 3.0V` floor), `R2 = B10k` `TUNE CV` erratum fix, production MFB bandpass filter (`U1A` / `R3` `TONE`), `SW1` (manual `TRIG` diode-OR), `+12V` `ACC` normalling, `DECAY CV` open-hat/choke clamp (`VT5`), swing BJT VCA (`VT2` / `VD6`), and `U1C` `Q = 1.0` Sallen-Key HPF (`3.39 kHz`) before ordering prototype PCBs.  
> **Primary Sources**: [`shared/circuits/hi_hat.py`](../../../shared/circuits/hi_hat.py), [`shared/circuits/blocks.py`](../../../shared/circuits/blocks.py), [`modules/hi-hat/kicad/hi_hat.net`](../../../modules/hi-hat/kicad/hi_hat.net), [`docs/specs/hi-hat.md`](../../specs/hi-hat.md), and [`docs/research/standalone-modules-vs-reference-schematics.md`](../../research/standalone-modules-vs-reference-schematics.md).  
> **Full KiCad Schematic (A3 Vector SVG)**: [`schematics/hi_hat_full.svg`](schematics/hi_hat_full.svg) *(plus stage-by-stage annotated KiCad crops embedded inside Stages 0–5A below)*.

---

## 1. Verification Strategy & Breadboard Scope

![Hi-Hat Verification Roadmap and Breadboard Signal Flow](images/01_verification_roadmap_and_signal_flow.png)

Instead of wiring all 117 schematic parts at once, this guide builds the Hi-Hat in **four incremental, testable stages** (starting with the `TUNE` variable-`VDD` oscillator bank and active MFB bandpass filter so you hear continuous metallic cymbal textures in Stage 1), followed by **Stage 5** to empirically reproduce and validate three open Category 2 pre-fabrication audit findings on your bench.

### Included vs. Omitted for Core Breadboard Bring-Up

| Subsystem / Parts | Breadboard Status | Rationale |
| --- | --- | --- |
| **Power Entry** (`J_PWR`, `VD2`/`VD3` `B5819W`, `R27`/`R28` `10Ω`, `C14`/`C15` `100nF`) | **Omitted** | Handled by the Labor's built-in overcurrent-protected `±12V` & `GND` supply. Keep `C17`/`C18` (`100nF`) right at `U1` pins 4 & 11, `C8` (`100nF`) at `DD1` pin 14 (`DD1_VDD`), and optionally `C12`/`C13` (`47µF / 35V`) on the rails. |
| **Dual-Rail Input Clamps** (`VD_TCV` `TUNE CV`, `VD5` `ACC`, `VD7` `DECAY CV`) | **Omitted** | Note: the schematic part is **`BAT54S`** (dual series Schottky to `+12V`/`GND`, not `BAT45S`). Safe to omit when feeding inputs from the Labor's `0V..+10V` unipolar `CV`/`EG`/`OSC` outputs. *(If patching bipolar external Eurorack CV later, add a temporary `1N4148` with anode to `GND` and cathode to the signal node.)* |
| **Core Analog Voice** (`U1` `TL074`, `DD1` `CD40106BE`, `VT1`–`VT6`, `VD1`, `VD4`, `VD6`, `VD8`, `R5`–`R47`, `C1`–`C11`, `C16`, `C21`–`C24`) | **Included (Stages 1–4)** | Verifies the `U1B` differential pitch amp, `R11 = 51k` supply floor (`>= 3.0V`), 6× CMOS square oscillators, `U1A` MFB bandpass filter, `U1D` trigger comparator, `VT3`/`VT4` accent, `C22`/`VT5`/`VT6` decay envelope, swing VCA (`VT2`/`VD6`/`C16`), and `U1C` Sallen-Key HPF. |
| **All 4 Pots & Manual `TRIG`** (`R1`–`R4`, `SW1` + `R48`/`R49`/`C10B`/`VD9`/`VD10`, `R50` `100k` `ACC` normal) | **Included (Stages 1–4)** | Verifies every pot rotation (`CW = MORE`, including inverted `R1`), the `R2 = B10k` erratum fix, `SW1` diode-OR trigger isolation, and `+12V` `ACC` normalling. |
| **Buffered Trigger LED** (`R_LED_CHG`, `VD11`, `C_LED`, `R_LED_DIS`, `VT7`, `R_LED_E`, `R_LED_C`, `D_TRIG`) | **Deferred to Stage 5A** | Omitted in Stages 1–4 so baseline `TRIG_PULSE` (`TP4`) and `C22` (`TP6`) are completely unloaded; explicitly A/B tested in Stage 5A to reproduce the `C_LED = 330nF` (`100 Ω`) peak droop (`-17%..-25%`) and dim/dark unaccented flash. |
| **`VT5` High-Voltage `DECAY CV` Drone Audit (`> +7.5V`)** | **Deferred to Stage 5B** | Stage 3 restricts `DECAY_CV_IN` to `0V..+5V` (`0V` choke, `+5V` full open hat); Stage 5B applies `+10V` to reproduce `VT5` (`BC858B`) reverse `V_EBO` avalanche drone and validate a series blocking diode in `DECAY_EMIT`. |
| **`ACC`/`TRIG` Reverse `V_EBO` Protection (`VD13`/`VD14`)** | **Deferred to Stage 5C** | `protect_bjt_vebo` is currently `False` in `hi_hat.py`. Stage 5C measures idle `TRIG_LEVEL` (`-6.22V` across `VT4`) and `VT3` (`17.77V` open-circuit reverse `V_EB`), then validates `VD13`/`VD14` clamping. |

---

## 2. Breadboard BOM & Erica Synths Labor Prep

### 2.1 Through-Hole (THT) Parts Checklist

> [!CAUTION]
> **Mandatory `CD40106BE` (Never `74HC14`) & Production MFB Filter Values!**  
> 1. Use a TI **`CD40106BE`** (`DIP-14`, rated `3V–18V` `VDD`) for `DD1`. **Never substitute `74HC14`**, which has a `6V` maximum `VDD` rating and will be damaged by the `~9–10V` variable `DD1_VDD` supply!  
> 2. Use the production `EDUHHAT2.sch` bandpass filter values (`C9 = C11 = 330pF`, `R26 = 820k`, `R29 = 4.7k`, `R3 = B10k`), **not** the manual prose typo (`3.3nF` / `470 Ω` / `1k`).

> [!TIP]
> **Breadboard-Friendly Substitutions**: Standard 5% E12/E24 THT resistors and film/C0G/ceramic capacitors work well for breadboard verification. Notice `C16` (`1µF`) is the **only film capacitor** in the audio VCA path (`MKS2` on the PCB); a standard `1µF` (`105`) film capacitor is strongly preferred over electrolytic here.

| Stage | Qty | Schematic Ref(s) | Exact Spec (PCB) | Breadboard THT Equivalent / Notes |
| :---: | :---: | --- | --- | --- |
| **0** | 1 | `U1` | `TL074H` (`SOIC-14`) | **`1× TL074CN` / `TL074IN` (`DIP-14`)** *(or `2× TL072` `DIP-8` using the map in Section 3; note `TL074CN` swings `~±10.5V` vs `TL074H` `~±11.4V`)* |
| **0** | 1 | `DD1` | `CD40106BM` (`SOIC-14`) | **`1× TI CD40106BE` (`DIP-14`)** — **NEVER `74HC14`**! |
| **0** | 3 | `C8`, `C17`, `C18` | `100nF` (`0603` X7R) | **`3× 100nF` (`104`) ceramic** (`C17`/`C18` right at `U1` pins 4 & 11; `C8` at `DD1` pin 14 in Stage 1A) |
| **0** | *(opt 2)* | `C12`, `C13` | `47µF / 35V` elec | `2× 47µF` (`>=16V`) electrolytic on breadboard rails (optional; Labor already filters rails) |
| **1A** | 1 | `R1` | `B100k` pot (`TUNE`) | **`B100k` linear pot** (note inverted divider wiring: Pin `1 = +12V`, Pin `3 = GND`!) |
| **1A** | 1 | `R2` | `B10k` pot (`TUNE CV`) | **`B10k` linear pot** *(permanently fixed from `B100k` erratum!)* |
| **1A** | 1 | `R11` | `51k` | `1× 51k` *(or `47k + 3.9k` in series — raises `DD1_VDD_min >= 3.23V`)* |
| **1A** | 1 | `VT1` | `BC848B` (NPN) | **`1× BC548B`** (`TO-92` NPN — see `2N3904` pinout warning in Section 3!) |
| **1A** | 1 | `VD1` | `1N4148WS` | `1× 1N4148` (`DO-35`) |
| **1A** | 12 | `R10`, `R12`–`R19`, `R21`–`R23` | `100k` | **`12× 100k`** (`R18/R19/R21/R22` diff amp, `R23` pull-up, `R10` Osc 6, `R12–R17` mixer) |
| **1A** | 6 | `C1`–`C6` | `100nF` (`1206` C0G) | **`6× 100nF` (`104`) film or C0G/ceramic** (oscillator timing caps) |
| **1A** | 5 | `R5`, `R6`, `R7`, `R8`, `R9` | `47k`, `51k`, `56k`, `68k`, `82k` | `1× 47k` (`R5`), `1× 51k` (`R6`), `1× 56k` (`R7`), `1× 68k` (`R8`), `1× 82k` (`R9`) |
| **1A** | 1 | `R20` | `680R` | `1× 680 Ω` (passive oscillator summing load to `GND`) |
| **1B** | 1 | `C7` | `100pF` (`0805` C0G) | `1× 100pF` (`101`) ceramic |
| **1B** | 1 | `R24` | `100k` | `1× 100k` (MFB bandpass input resistor) |
| **1B** | 2 | `C9`, `C11` | `330pF` (`0805` C0G) | **`2× 330pF` (`331`) ceramic or film** (production `EDUHHAT2.sch` values) |
| **1B** | 1 | `R26` | `820k` | `1× 820k` *(or `820k` E24; `1M` lowers peak frequency ~9% if substituting)* |
| **1B** | 1 | `R3` | `B10k` pot (`TONE`) | **`B10k` linear pot** |
| **1B** | 1 | `R29` | `4.7k` | `1× 4.7k` |
| **2** | 4 | `R25`, `R32`, `R49`, `R50` | `100k` | **`4× 100k`** (`R25` trig pull-down, `R32` thresh, `R49` `SW1` pull-down, `R50` `ACC` `+12V` norm) |
| **2** | 1 | `R30` | `39k` | `1× 39k` (trigger differentiator resistor) |
| **2** | 1 | `R31` | `33k` | `1× 33k` (trigger threshold lower resistor) |
| **2** | 2 | `C10`, `C10B` | `10nF` (`0805` C0G) | `2× 10nF` (`103`) film or ceramic |
| **2** | 3 | `VD4`, `VD9`, `VD10` | `1N4148WS` | `3× 1N4148` (`DO-35`) |
| **2** | 2 | `R34`, `R48` | `1k` | `2× 1k` (`R34` `ACC` limit, `R48` `SW1` limit) |
| **2** | 1 | `R35` | `100k` | `1× 100k` (`U1.14` → `TRIG_LEVEL`) |
| **2** | 1 | `R37` | `22k` | `1× 22k` (`VT3.E` → `TRIG_LEVEL`) |
| **2** | 1 | `R38` | `120k` | `1× 120k` (`TRIG_LEVEL` → `GND`) |
| **2** | 1 | `VT3` | `BC858B` (PNP) | **`1× BC558B`** (`TO-92` PNP — see `2N3906` pinout warning in Section 3!) |
| **2** | 1 | `VT4` | `BC848B` (NPN) | **`1× BC548B`** (`TO-92` NPN) |
| **2** | 1 | `SW1` | `TS-1112F` tact NO | Momentary push-button (or tactile switch on breadboard) |
| **3** | 1 | `VD8` | `1N4148WS` | `1× 1N4148` (`DO-35`) |
| **3** | 1 | `C22` | `470nF` (`1206` X7R) | **`1× 470nF` (`474`) film or ceramic** |
| **3** | 1 | `R40` | `470k` | `1× 470k` |
| **3** | 1 | `R4` | `B250k` pot (`DECAY`) | **`B250k` linear pot** *(or `B220k`/`B500k` for functional test)* |
| **3** | 1 | `R41` | `10k` | `1× 10k` |
| **3** | 1 | `R39` | `1k` | `1× 1k` (`DECAY CV` input series resistor) |
| **3** | 1 | `VT5` | `BC858B` (PNP) | `1× BC558B` (`TO-92` PNP) |
| **3** | 1 | `VT6` | `BC848B` (NPN) | `1× BC548B` (`TO-92` NPN) |
| **3** | 1 | `R42` | `33k` | `1× 33k` (`ENV_BUF_OUT` → `VCA_OUT`) |
| **4** | 1 | `C16` | `1µF` WIMA MKS2 | **`1× 1µF` (`105`) film** (non-polarized preferred ahead of `VT2.B`) |
| **4** | 1 | `R33` | `1M` | `1× 1M` (`VT2.B` bias to `+12V`) |
| **4** | 1 | `VT2` | `BC848B` (NPN) | `1× BC548B` (`TO-92` NPN) |
| **4** | 1 | `R36` | `100R` | `1× 100 Ω` (`VT2.E` degeneration to `GND`) |
| **4** | 1 | `C21` | `2.2nF` (`0805` C0G) | `1× 2.2nF` (`222`) film or ceramic |
| **4** | 1 | `VD6` | `1N4148WS` | `1× 1N4148` (`DO-35`) — **check cathode band faces `VT2.C`!** |
| **4** | 2 | `C23`, `C24` | `1nF` (`0805` C0G) | `2× 1nF` (`102`) film or C0G ceramic (Sallen-Key HPF) |
| **4** | 2 | `R44`, `R46` | `47k` | `2× 47k` (Sallen-Key HPF) |
| **4** | 2 | `R43`, `R45` | `100k` | `2× 100k` (Sallen-Key HPF `2×` gain) |
| **4** | 1 | `R47` | `1k` | `1× 1k` (`HP_OUT` → `AUDIO_OUT` protection) |
| **5A** | *(opt)* | `R_LED_CHG`, `VD11`, `C_LED`, `R_LED_DIS`, `VT7`, `R_LED_E`, `R_LED_C`, `D_TRIG` | `100R`, `1N4148WS`, `330nF`, `330k`, `BC848B`, `470R`, `330R`, `3mm LED` | Plus candidate fix parts (`1k–2.2k` `R_LED_CHG`, `47nF–100nF` `C_LED`, optional `1N5819`/`BAT85` `VD11`, `220–330 Ω` `R_LED_E`) |
| **5B** | *(opt)* | `DECAY_EMIT` diode | `1N4148` / `BAT54` | `1× 1N4148` (`DO-35`) or `BAT85`/`1N5819` in series between `R41.2` and `VT5.E` |
| **5C** | *(opt)* | `VD13`, `VD14` | `2× 1N4148WS` | `2× 1N4148` (`DO-35`) to test `VT3`/`VT4` `V_EBO` protection |

### 2.2 Mapping the Erica Synths Labor Utilities

Your assembled **Erica Synths mki x es.EDU Labor** covers all signal generation, power, and audio monitoring for core bring-up:

1. **Power Supply (`+12V`, `GND`, `-12V`)**: Feed the breadboard rails from the Labor's short-circuit-protected power header. Always power **OFF** before inserting `U1`/`DD1` or moving parts.
2. **Hands-Free Clock (`OSC`)**: Set the Labor **`OSC`** to **LFO range, square/pulse output (~1–2 Hz)** and patch into `TRIG_IN` (`XS4.T`) starting in Stage 2. Gives a steady hi-hat trigger every half-second while keeping both hands free for probing and turning pots. *(Stage 1 uses the continuously running `CD40106BE` oscillator cluster directly, so no trigger clock is needed to hear Stage 1B!)*
3. **Manual Gate / CV (`EG` / `CV`)**: Use the Labor's buffered **`CV`** knob (`0V..+10V`) to sweep `TUNE_CV_IN` (`XS2.T`, `0..+5V`) in Stage 1A, test `ACC_IN` (`XS1.T`, `0V` vs `+5V`) in Stage 2, sweep `DECAY_CV_IN` (`XS3.T`, `0V..+5V`) in Stage 3, and run the `+10V` Stage 5B/5C audits.
4. **Audio Monitoring (`AMP` / `OUT`)**: Connect `TP2` via a temporary `1k` resistor in Stage 1B — and `AUDIO_OUT` (after `1k` `R47`) in Stage 4 — to the Labor's **`AMP` / `OUT` input**. **Start with the Labor `AMP` volume turned LOW**, because Stage 1B and Stage 4 output up to `~6–10 Vpp` natively.
5. **16-Slot Interfacing Deck + Overflow**: Mount all 4 panel pots (`R1`–`R4`) and `SW1` into the Labor's 16-slot interface bay (or onto an auxiliary breadboard / solid-core jumper leads).
6. **Oscilloscope / Labor Scope (if fitted)**: Clip ground to `GND` and probe `TP1`–`TP7` (`1×` or `10×` probe). Avoid probing `C22` (`ENV_CAP`) or `BP_MID` (`C9`/`C11`) directly with a `1×` probe (`~100 pF` detunes the `330pF` MFB filter); probe the buffered `TP2` (`U1.1`) and `TP6` (`VT6.E`) instead.

---

## 3. Component Pinouts & Potentiometer Wiring Reference

### 3.1 IC, BJT & Diode Pinouts

![Hi-Hat Component Pinouts Card](images/02_component_pinouts_card.png)

> [!CAUTION]
> **Three Critical Pinout Warnings Before Power-On!**  
> 1. **`DD1` Pin 14 is `DD1_VDD` (`VT1.E`), NOT `+12V`!** Tying `DD1.14` directly to `+12V` bypasses `R1`/`R2`/`U1B`/`VT1` completely (no `TUNE` control) and leaves `DD1` locked at one fixed pitch. Also watch **`DD1` pins 8–13**: on the right side of a `CD40106BE`, **odd pins (`9, 11, 13`) are INPUTS** and **even pins (`8, 10, 12`) are OUTPUTS** — the reverse of pins 1–6!  
> 2. **Never use `74HC14` for `DD1`!** `74HC14` has a `6V` max `VDD` rating; only TI **`CD40106BE`** (`3V–18V`) survives `~10V` `DD1_VDD`.  
> 3. **Check Your BJT Part Numbers!** `BC548B` (NPN) and `BC558B` (PNP) have **`1=Collector, 2=Base, 3=Emitter`** when looking at the **flat face with legs pointing down**. Common North American substitutes **`2N3904` (NPN) and `2N3906` (PNP) are REVERSED (`1=Emitter, 2=Base, 3=Collector`)** — rotate `180°` (flat face away from you) if substituted.

#### `U1` (`TL074` DIP-14 — BPF, Tune Diff, HPF & Trigger Comparator) Pin Assignment Table

| Pin | TL074 Function | Hi-Hat Net | Stage | Fallback (`2× TL072` DIP-8) |
| :---: | --- | --- | :---: | --- |
| **1** | `1OUT` | `BP_OUT` (**`TP2`**, `C11.2`, `R26.2`, `C16.1`) | Stage 1B | `DA1` Pin 1 |
| **2** | `1IN-` | `BP_INV_IN` (`R24.2`, `C9.1`, `R26.1`) | Stage 1B | `DA1` Pin 2 |
| **3** | `1IN+` | `GND` | Stage 1B | `DA1` Pin 3 |
| **4** | `VCC+` | **`+12V`** (+ `C17` `100nF` to `GND`) | Stage 0 | `DA1` & `DA2` Pin 8 |
| **5** | `2IN+` | `TUNE_DIFF_POS` (`R19.2`, `R21.1`) | Stage 1A | `DA1` Pin 5 |
| **6** | `2IN-` | `TUNE_DIFF_NEG` (`R18.2`, `R22.1`) | Stage 1A | `DA1` Pin 6 |
| **7** | `2OUT` | `TUNE_DIFF_OUT` (`R22.2`, `VD1.A`) | Stage 1A | `DA1` Pin 7 |
| **8** | `3OUT` | `HP_OUT` (**`TP7`**, `R45.2`, `R46.2`, `R47.1`) | Stage 4 | `DA2` Pin 1 |
| **9** | `3IN-` | `HP_INV_IN` (`R43.1`, `R45.1`) | Stage 4 | `DA2` Pin 2 |
| **10** | `3IN+` | `HP_POS_IN` (`C24.2`, `R44.1`) | Stage 4 | `DA2` Pin 3 |
| **11** | `VCC-` | **`-12V`** (+ `C18` `100nF` to `GND`) | Stage 0 | `DA1` & `DA2` Pin 4 |
| **12** | `4IN+` | `TRIG_DIFF` (`C10.2`, `R30.1`, `VD4.K`, `VD10.K`) | Stage 2 | `DA2` Pin 5 |
| **13** | `4IN-` | `TRIG_THRESH` (`R32.2`, `R31.1`, `~2.98V`) | Stage 2 | `DA2` Pin 6 |
| **14** | `4OUT` | `TRIG_COMP_OUT` (**`TP1`**, `R35.1`) | Stage 2 | `DA2` Pin 7 |

#### `DD1` (`CD40106BE` DIP-14 — Variable-`VDD` Hex Schmitt Oscillator Bank) Pin Assignment Table

| Pin | Function | Oscillator / Net | Timing Cap (`→ GND`) | Timing Resistor (`IN ↔ OUT`) | Mix Resistor (`→ OSC_MIX`) |
| :---: | --- | --- | :---: | :---: | :---: |
| **1** | `1A` (IN) | `OSC1_IN` | `C1` (`100nF`) | `R5` (`47k`, `~261 Hz` nom) | — |
| **2** | `1Y` (OUT) | `OSC1_OUT` | — | `R5` | `R12` (`100k`) |
| **3** | `2A` (IN) | `OSC2_IN` | `C2` (`100nF`) | `R6` (`51k`, `~240 Hz` nom) | — |
| **4** | `2Y` (OUT) | `OSC2_OUT` | — | `R6` | `R13` (`100k`) |
| **5** | `3A` (IN) | `OSC3_IN` | `C3` (`100nF`) | `R7` (`56k`, `~219 Hz` nom) | — |
| **6** | `3Y` (OUT) | `OSC3_OUT` | — | `R7` | `R14` (`100k`) |
| **7** | `VSS` | **`GND`** | — | — | — |
| **8** | `4Y` (OUT) | `OSC4_OUT` *(EVEN = OUT!)* | — | `R8` | `R15` (`100k`) |
| **9** | `4A` (IN) | `OSC4_IN` *(ODD = IN!)* | `C4` (`100nF`) | `R8` (`68k`, `~180 Hz` nom) | — |
| **10** | `5Y` (OUT) | `OSC5_OUT` *(EVEN = OUT!)* | — | `R9` | `R16` (`100k`) |
| **11** | `5A` (IN) | `OSC5_IN` *(ODD = IN!)* | `C5` (`100nF`) | `R9` (`82k`, `~150 Hz` nom) | — |
| **12** | `6Y` (OUT) | `OSC6_OUT` *(EVEN = OUT!)* | — | `R10` | `R17` (`100k`) |
| **13** | `6A` (IN) | `OSC6_IN` *(ODD = IN!)* | `C6` (`100nF`) | `R10` (`100k`, `~123 Hz` nom) | — |
| **14** | `VDD` | **`DD1_VDD`** (**`TP5`**, `VT1.E`, `C8.1`) | — | — | — |

### 3.2 Potentiometer Wiring & Pre-Wiring Multimeter Check

![Hi-Hat Potentiometer Wiring Guide](images/03_potentiometer_wiring_guide.png)

> [!IMPORTANT]
> **Pre-Wiring Multimeter Sanity Check (Takes 30 Seconds, Saves Hours)**  
> Whether using Erica Synths Labor pot daughterboards or loose 9 mm pots, orient the pot **shaft facing you, pins pointing DOWN**:
> - **Pin 1** = Left (`CCW` end) · **Pin 2** = Center (`W`, wiper) · **Pin 3** = Right (`CW` end)
>
> Confirm with your multimeter in Ω mode *before* plugging wires:
> 1. Turn shaft **full CCW**: `R(Pin 1 ↔ Pin 2)` reads `~0 Ω`; `R(Pin 2 ↔ Pin 3)` reads full rated value.
> 2. Turn shaft **full CW**: `R(Pin 2 ↔ Pin 3)` reads `~0 Ω`; `R(Pin 1 ↔ Pin 2)` reads full rated value.

Every potentiometer below is wired so **CW = MORE** (higher pitch, more Tune CV depth, brighter overtones, longer decay):

| Ref | Panel Label | Taper / Value | Wiring Mode | Pin 1 (`CCW`) | Pin 2 (`Wiper`) | Pin 3 (`CW`) | Full CCW → Full CW Behavior |
| :---: | --- | :---: | --- | --- | --- | --- | --- |
| **`R1`** | `TUNE` | `B100k` | **Inverted** Voltage Divider | **`+12V`** | `R19` (`100k` → `U1.5`) | **`GND`** | `DD1_VDD ≈ 9.2–10.1V` (low pitch) → `~3.40V` (`R11 = 51k`, high pitch) |
| **`R2`** | `TUNE CV` | **`B10k`** *(erratum fixed!)* | Voltage Divider | `GND` | `R18` (`100k` → `U1.6`) | `TUNE_CV_IN` (`XS2.T`) | `0%` CV → `100%` CV (`+CV` lowers `DD1_VDD`, raising pitch) |
| **`R3`** | `TONE` | `B10k` | Rheostat (`1+2` tied) | `BP_TONE_BOT` (`R29` `4.7k` → `GND`) | *(tied to Pin 1)* | `BP_MID` (`C9`/`C11`) | `14.7 kΩ` shunt (`f_c ≈ 4.39 kHz` warm) → `4.7 kΩ` shunt (`f_c ≈ 7.77 kHz` bright) |
| **`R4`** | `DECAY` | `B250k` | Rheostat (`2+3` tied) | `ENV_CAP` (`C22`, `R40`, `VT6.B`) | `R41` (`10k` → `VT5.E`) | *(tied to Pin 2)* | `10 kΩ \|\| 470 kΩ` (`τ ≈ 4.6 ms` closed) → `260 kΩ \|\| 470 kΩ` (`τ ≈ 79 ms` med-open) |

---

## 4. Breadboard Floorplan

![Erica Synths Labor and 830-Point Breadboard Floorplan](images/04_labor_breadboard_floorplan.png)

Assigning fixed column bands across a standard 830-point breadboard keeps the digital CMOS oscillator cluster cleanly separated from the analog envelope and filter stages:

- **Top Power Bus**: `+` strip = **`+12V`**, `-` strip = **`GND`**.
- **Bottom Power Bus**: `+` strip = **`-12V`**, `-` strip = **`GND`**.
- **Columns 1–20 (Top & Bottom)**: Stage 1 (`DD1` `CD40106BE` straddling center trench at columns ~6–12 with `C1`–`C6`, `R5`–`R10`, `R12`–`R17`, `R20`, plus `VT1`/`C8`/`R11`/`R23`/`VD1` at top; `U1B` diff amp `R18`/`R19`/`R21`/`R22` and `U1A` MFB BPF `C7`/`R24`/`C9`/`C11`/`R26`/`R29` at bottom).
- **Columns 22–36 (Top)**: `U1` (`TL074` straddling center trench at columns ~25–31 with `C17`/`C18` right at pins 4 & 11) + Stage 2 (`C10`, `R25`, `R30`, `VD4`, `R31`/`R32`, `SW1` parallel differentiator, `R50`, `VT3`, `VT4`, `R35`, `R37`, `R38`; plus Stage 5A `VT7`/`D_TRIG`).
- **Columns 38–50 (Top & Bottom)**: Stage 4 (`U1C` Sallen-Key HPF `C23`/`C24`/`R43`–`R46` + `R47` at top; swing VCA `C16`/`R33`/`VT2`/`R36`/`C21`/`VD6` at bottom).
- **Columns 52–63 (Top & Bottom)**: Stage 3 (`VD8`, `C22`, `R40`, `VT6`, `R42` at top; `R4`, `R41`, `R39`, `VT5` + Stage 5B diode at bottom).

> [!WARNING]
> **Check for Split Breadboard Power Rails!**  
> Many 830-point breadboards break red/blue side bus continuity in the middle (around columns 30–32, right between `U1` and Stage 4!). Test end-to-end continuity with your multimeter and **bridge the middle gap** on all four bus strips before wiring `DD1` and `U1`!

---

## 5. Incremental Build & Test Steps

![Compact One-Page Stage-by-Stage Breadboard Cheat Sheet](images/05_stage_by_stage_schematics.png)

![Expected Scope Waveforms, Filter Curves and Stage 5 Audit A/B](images/06_expected_waveforms_and_audit_ab.png)

> [!TIP]
> **Reading the Embedded KiCad Schematics Below**: Each build stage embeds a cropped, 1:1 vector export from `hi_hat.kicad_sch`. **Gray dashed boxes** mark omitted PCB protection/power-entry parts (`J_PWR`, `BAT54S`), **rose dashed boxes** mark Stage 5A/5B/5C audit experiments, and **green/blue/teal/orange pills** show exact Erica Synths Labor hookups.

### Stage 0: Labor Setup & Power Rail Check

![KiCad Schematic — Stage 0 Power Rails, U1E and DD1G Decoupling](schematics/stage0_power_decoupling.svg)

1. Power **OFF** the Erica Synths Labor.
2. Bridge any split middle gaps on your breadboard's top and bottom power buses, then tie the top `-` bus and bottom `-` bus together with a black jumper (`GND`).
3. Wire `+12V`, `GND`, and `-12V` from the Labor power header to the breadboard rails:
   - Labor `+12V` → Top `+` rail (red)
   - Labor `GND` → Top `-` rail (black)
   - Labor `-12V` → Bottom `+` rail (blue)
4. *(Optional)* Insert `C12` (`47µF`, `+` to `+12V`, `-` to `GND`) and `C13` (`47µF`, `+` to `GND`, `-` to `-12V`) near the power entry wires.
5. **Power ON** and measure with your multimeter referenced to `GND`:
   - Top `+` rail = **`+11.9V` to `+12.1V`**
   - Bottom `+` rail = **`-11.9V` to `-12.1V`**
6. **Power OFF**. Insert **`DD1`** (`CD40106BE` DIP-14, columns ~6–12) and **`U1`** (`TL074` DIP-14, columns ~25–31) straddling the center trench, both oriented with Pin 1 bottom-left (notch left).
7. Place **`C17`/`C18` (`100nF`)** right at `U1` pins 4 & 11 to `GND`.
8. Wire `U1` Pin 4 → `+12V`, `U1` Pin 11 → `-12V`, and `DD1` Pin 7 → `GND`. **Leave `DD1` Pin 14 (`DD1_VDD`) unwired for now** — it connects to `VT1.E` in Stage 1A, never `+12V`!

---

### Stage 1: Variable-`VDD` Oscillator Bank & Active MFB Bandpass Filter (`U1B`, `DD1`, `U1A`) — First Sound!

In Stage 1 you build both the metallic six-oscillator cluster (`Stage 1A`) and the active MFB bandpass filter (`Stage 1B`). Because `DD1` runs continuously whenever powered, you will hear real-time metallic cymbal textures immediately on `TP2`!

#### Stage 1A — `TUNE` Diff Amp, `R11 = 51k` Floor & 6× `CD40106BE` Oscillators

![KiCad Schematic — Stage 1A Tune Diff Amp, Variable VDD, and 6x Oscillators](schematics/stage1a_tune_oscillators.svg)

1. **Park unused op-amp sections `U1C` and `U1D` safely as unity buffers** so neither can float or oscillate:
   - `U1C`: Pin `10` → `GND`, Pin `9` → Pin `8`
   - `U1D`: Pin `12` → `GND`, Pin `13` → Pin `14`
2. **Wire `R1`, `R2` & `U1B` Differential Pitch Amplifier**:
   - **`R1` (`TUNE`, `B100k`, inverted!)**: Pin `1` (`CCW`) → **`+12V`**, Pin `3` (`CW`) → **`GND`**, Pin `2` (`W`) → `R19` (`100k`) → `U1.5` (`TUNE_DIFF_POS`).
   - `R21` (`100k`): `U1.5` → `GND`.
   - **`R2` (`TUNE CV`, `B10k` — erratum fixed!)**: Pin `1` (`CCW`) → `GND`, Pin `3` (`CW`) → `TUNE_CV_IN` *(tie `TUNE_CV_IN` to `GND` when unpatched, just like `XS2.TN`)*, Pin `2` (`W`) → `R18` (`100k`) → `U1.6` (`TUNE_DIFF_NEG`).
   - `R22` (`100k`): `U1.6` → `U1.7` (`TUNE_DIFF_OUT`).
3. **Wire `VD1`, `R11 = 51k` Floor & `VT1` Variable `DD1_VDD` Regulator**:
   - `VD1` (`1N4148`): Anode → `U1.7`, Cathode (band) → `VDD_CTRL`.
   - `R23` (`100k`): `+12V` → `VDD_CTRL`; `R11` (`51k`): `VDD_CTRL` → `GND`.
   - `VT1` (`BC548B` NPN): Collector (pin 1) → `+12V`, Base (pin 2) → `VDD_CTRL`, Emitter (pin 3) → `DD1_VDD` (**`TP5`**) → **`DD1` Pin 14**.
   - `C8` (`100nF`): `DD1_VDD` (`DD1.14`) → `GND`.
4. **Quick `DD1_VDD` (`TP5`) Sanity Check Before Wiring Oscillators** *(optional but quick)*: Power ON briefly and probe `TP5` (`DD1.14`) with your DMM while turning `R1` (`TUNE`) from CCW to CW — confirm `DD1_VDD` sweeps from **`~9.2V`** (`TL074CN` ceiling; `~10.1V` on `TL074H`) down to **`~3.40V`** (`>= 3.0V` guaranteed floor!). Power **OFF**.
5. **Wire the 6× `CD40106BE` Relaxation Oscillators & Passive Summing Bus**:
   - `C1`–`C6` (`100nF` ×6): wire each from its `DD1` input pin (`1, 3, 5, 9, 11, 13`) to `GND`.
   - `R5`–`R10` (`47k, 51k, 56k, 68k, 82k, 100k`): wire each across its inverter (`1↔2`, `3↔4`, `5↔6`, **`9↔8`**, **`11↔10`**, **`13↔12`**).
   - `R12`–`R17` (`100k` ×6): wire each from its inverter output (`2, 4, 6, 8, 10, 12`) to a shared `OSC_MIX` strip.
   - `R20` (`680 Ω`): `OSC_MIX` → `GND`.

#### Stage 1B — `U1A` Active MFB Bandpass Filter & First Sound

![KiCad Schematic — Stage 1B Active MFB Bandpass Filter](schematics/stage1b_bandpass_filter.svg)

1. **Wire `U1A` Active Multiple-Feedback Bandpass Filter**:
   - `U1.3` (`+`) → `GND`.
   - `C7` (`100pF`): `OSC_MIX` → `BP_IN_R`; `R24` (`100k`): `BP_IN_R` → `U1.2` (`BP_INV_IN`).
   - `C9` (`330pF`): `U1.2` → `BP_MID`; `C11` (`330pF`): `BP_MID` → `U1.1` (`BP_OUT`, **`TP2`**).
   - `R26` (`820k`): `U1.2` → `U1.1`.
   - **`R3` (`TONE`, `B10k`)**: Pin `3` (`CW`) → `BP_MID`; tie Pins `1 + 2` → `R29` (`4.7k`) → `GND`.
2. **Temporary Audio Monitor**:
   - Connect `TP2` (`U1.1`) → temporary `1k` resistor → Labor `AMP / OUT` input. Set `AMP` gain **LOW**.
3. **Power ON & Verify Stage 1**:
   - **Audio check**: You should immediately hear a continuous, dense metallic oscillator drone!
   - **`R1` (`TUNE`)**: Turning **CW** lowers `DD1_VDD` (`~9.2V → ~3.40V` at `TP5`) and **raises the pitch** smoothly across the entire cluster with zero stalls at full CW!
   - **`R2` (`TUNE CV`)**: Patch Labor `CV` (`0V..+5V`) to `TUNE_CV_IN` and sweep `R2` CW — positive `CV` lowers `DD1_VDD` further (and never drops below `~3.40V`), raising pitch; remove `CV` and return `TUNE_CV_IN` to `GND`.
   - **`R3` (`TONE`)**: Turning **CW** shifts the bandpass peak upward (`~4.39 kHz` CCW → `~7.77 kHz` CW), making the metallic timbre noticeably brighter and crisper.

---

### Stage 2: Trigger Comparator, Manual `TRIG` OR (`SW1`) & Accent (`U1D`, `VT3`, `VT4`)

![KiCad Schematic — Stage 2 Trigger Comparator, Manual TRIG, and Accent Shunt](schematics/stage2_trigger_accent.svg)

1. **Power OFF**. Remove the temporary `U1D` unity-follower jumpers (`12→GND`, `13→14`).
2. **External Trigger Differentiator & Comparator (`U1D`)**:
   - `R25` (`100k`): `TRIG_IN` → `GND`
   - `C10` (`10nF`): `TRIG_IN` → `U1.12` (`TRIG_DIFF`)
   - `R30` (`39k`): `U1.12` → `GND`
   - `VD4` (`1N4148`): Anode → `GND`, Cathode (band) → `U1.12`
   - `R32` (`100k`): `+12V` → `U1.13` (`TRIG_THRESH`)
   - `R31` (`33k`): `U1.13` → `GND`
3. **Manual `TRIG` Parallel Differentiator & Diode-OR (`SW1`)**:
   - `SW1` (momentary NO): Pin `1` → `+12V`, Pin `2` → `SW1_OUT`
   - `R48` (`1k`): `SW1_OUT` → `SW1_LIM`
   - `R49` (`100k`): `SW1_LIM` → `GND`
   - `C10B` (`10nF`): `SW1_LIM` → `SW1_DIFF`
   - `VD9` (`1N4148`): Anode → `GND`, Cathode (band) → `SW1_DIFF`
   - `VD10` (`1N4148`): Anode → `SW1_DIFF`, Cathode (band) → `U1.12` (`TRIG_DIFF`)
4. **Accent Shunt & Trigger Buffer (`VT3`, `VT4`)**:
   - `R50` (`100k`, `ACC` `+12V` normalling): `+12V` → `ACC_IN` *(leave a breadboard jumper slot so you can test `ACC_IN` unpatched vs `GND` vs `+5V`)*
   - `R34` (`1k`): `ACC_IN` → `VT3.B` (`BC558B` pin 2)
   - `VT3` (`BC558B` PNP): Collector (pin 1) → `GND`, Emitter (pin 3) → `R37` (`22k`) → `TRIG_LEVEL`
   - `R35` (`100k`): `U1.14` (`TRIG_COMP_OUT`, **`TP1`**) → `TRIG_LEVEL`
   - `R38` (`120k`): `TRIG_LEVEL` → `GND`
   - `VT4` (`BC548B` NPN): Collector (pin 1) → `+12V`, Base (pin 2) → `TRIG_LEVEL`, Emitter (pin 3) → `TRIG_PULSE` (**`TP4`**)
5. **Patch & Verify Stage 2**:
   - Patch Labor `OSC` (LFO square ~1–2 Hz) → `TRIG_IN`. Power **ON**.
   - **Threshold DMM check**: `U1.13` (`TRIG_THRESH`) measures **`~+2.98V` DC**.
   - **Comparator (`TP1` / `U1.14`)**: Idles near `-10.5V` (`TL074CN`) or `-11.4V` (`TL074H`) and snaps positive (`~0.4 ms` pulse) on every `OSC` rising edge and every `SW1` press.
   - **Manual `SW1` Isolation Checks**:
     1. Jumper `TRIG_IN` straight to `GND` (simulating a patched sequencer sitting at `0V`) and press `SW1` → **`TP1`/`TP4` still pulse cleanly**!
     2. Hold `SW1` down continuously while `OSC` is running → **`OSC` triggers still pass unblocked**!
   - **Accent (`ACC_IN`) Checks**:
     1. **Unpatched (`R50` pulling `ACC_IN` to `+12V`)**: `TP4` (`TRIG_PULSE`) peaks around **`+5.3V–+5.8V`**.
     2. **Jumper `ACC_IN` to `GND` (`0V` patched)**: `TP4` drops to **`~+1.6V–+1.8V`**.
     3. **Patch Labor `CV` set to `+5V` into `ACC_IN`** (replacing `R50`): Full accented pulse (`~+5.3V–+5.8V`) returns!

---

### Stage 3: Decay Envelope & `DECAY CV` Choke/Open-Hat Clamp (`VD8`, `C22`, `R4`, `VT5`, `VT6`)

![KiCad Schematic — Stage 3 Decay Envelope and DECAY CV Clamp](schematics/stage3_decay_envelope.svg)

1. **Power OFF**.
2. **Wire Charging Diode, Decay Tank & `VT6` Buffer**:
   - `VD8` (`1N4148`): Anode → `TRIG_PULSE` (**`TP4`**), Cathode (band) → `ENV_CAP`.
   - `C22` (`470nF`): `ENV_CAP` → `GND`.
   - `R40` (`470k`): `ENV_CAP` → `GND`.
   - **`R4` (`DECAY`, `B250k`)**: Pin `1` (`CCW`) → `ENV_CAP`; tie Pins `2 + 3` → `R41` (`10k`) → `VT5.E` (`BC558B` pin 3).
   - `VT6` (`BC548B` NPN): Collector (pin 1) → `+12V`, Base (pin 2) → `ENV_CAP`, Emitter (pin 3) → `ENV_BUF_OUT` (**`TP6`**).
3. **Wire `VT5` `DECAY CV` Clamp**:
   - `VT5` (`BC558B` PNP): Collector (pin 1) → `GND`, Emitter (pin 3) ← `R41`, Base (pin 2) ← `R39` (`1k`) ← `DECAY_CV_IN`.
   - *(In Stage 3, tie `DECAY_CV_IN` to `GND` for unpatched tests, or connect Labor `CV` limited to **`0V..+5V`**; voltages `> +7.5V` are tested intentionally in Stage 5B.)*
4. **Power ON & Verify Stage 3 (Scope or DMM at `TP6`)**:
   - **`R4` (`DECAY`)**: With `DECAY_CV_IN = 0V`, `TP6` peaks at `~5.1V` (accented) and decays sharply at full CCW (`τ ≈ 4.6 ms`) vs. much longer at full CW (`τ ≈ 79 ms`).
   - **`DECAY CV` (`0V` ↔ `+5V`)**: Patch Labor `CV` set to `+5V` into `DECAY_CV_IN` — `VT5` cuts off and `TP6` sustains through `R40` (`470k`, `τ ≈ 221 ms`, full open hat) regardless of `R4`; dropping `CV` back to `0V` immediately chokes the envelope!

---

### Stage 4: Swing BJT VCA & `U1C` Sallen-Key HPF Output (`VT2`, `VD6`, `U1C`, `R47`)

![KiCad Schematic — Stage 4 Swing BJT VCA and Sallen-Key HPF Output](schematics/stage4_vca_output_hpf.svg)

1. **Power OFF**. Remove the temporary `U1C` unity-follower jumpers (`10→GND`, `9→8`) and move your temporary `1k` monitor lead off `TP2` (`U1.1`).
2. **Wire Swing BJT VCA (`C16`, `R33`, `VT2`, `R36`, `C21`, `VD6`, `R42`)**:
   - `C16` (`1µF` film): `TP2` (`BP_OUT`) → `VCA_BASE`.
   - `R33` (`1M`): `+12V` → `VCA_BASE`.
   - `VT2` (`BC548B` NPN): Base (pin 2) → `VCA_BASE`, Emitter (pin 3) → `R36` (`100 Ω`) → `GND`, Collector (pin 1) → `VCA_COL`.
   - `C21` (`2.2nF`): `VCA_COL` → `GND`.
   - **`VD6` (`1N4148`)**: **Anode → `VCA_OUT` (**`TP3`**)**, **Cathode (band) → `VCA_COL` (`VT2.C`)** *(double-check orientation!)*
   - `R42` (`33k`): `TP6` (`ENV_BUF_OUT`) → `VCA_OUT` (`TP3`).
3. **Wire `U1C` Sallen-Key High-Pass Filter & `1k` Output**:
   - `C23` (`1nF`): `VCA_OUT` (`TP3`) → `HP_MID`.
   - `C24` (`1nF`): `HP_MID` → `U1.10` (`HP_POS_IN`).
   - `R44` (`47k`): `U1.10` → `GND`.
   - `R46` (`47k`): `HP_MID` → `U1.8` (`HP_OUT`, **`TP7`**).
   - `R43` (`100k`): `U1.9` (`HP_INV_IN`) → `GND`.
   - `R45` (`100k`): `U1.9` → `U1.8` (sets Gain = `2×`, `Q = 1.0`, `f_c ≈ 3.39 kHz`).
   - `R47` (`1k`): `TP7` (`U1.8`) → `AUDIO_OUT` → Labor `AMP / OUT` input (gain **LOW**!).
4. **Power ON & Verify Complete Core Hi-Hat**:
   - **Audio check**: You should hear crisp, punchy analog hi-hats with silent gaps between hits (zero oscillator bleed at idle!).
   - **Closed / Open / Choke**: Turn `R4` CCW for tight closed hats, CW for medium-open hats, and patch `+5V` into `DECAY_CV_IN` for long open hats that choke immediately when returning to `0V`.
   - **`TUNE` (`R1`) & `TONE` (`R3`)**: Sweeping `R1` CW raises metallic pitch; sweeping `R3` CW sharpens sizzle above `~3.4 kHz`.
   - **`ACC` (`XS1`)**: Unpatched (`R50`) or `+5V` = loud, bright hit (`~6–10 Vpp`); `0V` patched = soft ghost hit.
   - **DC Offset Check**: Measure `TP7` (`U1.8`) and `AUDIO_OUT` with a DMM on mV DC (no trigger active) — both settle cleanly at **`0.00V ± 15 mV`**.

---

### Stage 5 (Pre-Fab Audit Verification Experiments)

Before freezing the Hi-Hat PCB revision, use this working breadboard to empirically reproduce and validate **all three** Category 2 findings from [`docs/research/standalone-modules-vs-reference-schematics.md`](../../research/standalone-modules-vs-reference-schematics.md):

#### 5A. `D_TRIG` LED Loading & `+3.3V` Unaccented Dropout A/B Test (MEDIUM Audit Finding)

![KiCad Schematic — Stage 5A Buffered Trigger LED Driver Audit Experiment](schematics/stage5a_led_driver.svg)

1. **Record Unloaded Baseline**: Measure peak voltage at `TP4` (`TRIG_PULSE`) and `TP6` (`ENV_BUF_OUT`) with `OSC` set to `+5V` (and optionally `+3.3V` via a `10k`/`18k` divider) and `ACC_IN` unpatched (`+12V` via `R50`).
2. **Add Current `hi_hat.py` LED Circuit**:
   - `R_LED_CHG` (`100 Ω`): `TP4` (`TRIG_PULSE`) → `VD11` Anode; `VD11` (`1N4148`) Cathode → `LED_ENV`.
   - `C_LED` (`330nF`) + `R_LED_DIS` (`330k`): both from `LED_ENV` → `GND`.
   - `VT7` (`BC548B` NPN): Base (pin 2) → `LED_ENV`, Emitter (pin 3) → `R_LED_E` (`470 Ω`) → `GND`, Collector (pin 1) → `D_TRIG` Cathode (flat).
   - `D_TRIG` (`3mm` LED): Anode (long leg) → `R_LED_C` (`330 Ω`) → `+12V`.
3. **Observe Both Bugs**:
   - `C_LED` (`330nF` behind `100 Ω`) loads the short `~0.2 ms` `VT4.E` pulse, drooping `TP6` (`C22`) peak by **`~17%–25%`**.
   - Jumper `ACC_IN` to `GND` (`0V` unaccented): with `+5V` triggers, `D_TRIG` flashes weakly (`~0.5 mA`); with `+3.3V` unaccented triggers, `D_TRIG` stays **dark (`0 mA`)**!
4. **Validate Candidate Fix**: Raise **`R_LED_CHG` to `1k–2.2k`**, scale **`C_LED` down to `47nF–100nF`** (keeping `R_LED_DIS = 330k`), and optionally swap `VD11` to a Schottky (`1N5819`/`BAT85`) + lower `R_LED_E` (`220–330 Ω`). Confirm `TP6` recovers close to baseline and `D_TRIG` flashes reliably on both accented and unaccented triggers!

#### 5B. `VT5` Reverse `V_EBO` Idle Hi-Hat Drone Audit (HIGH Audit Finding)

1. **Test High `DECAY CV` (`> +7.5V`)**: With triggers stopped (idle), turn `R4` (`DECAY`) full CCW (`0 Ω`), turn Labor `AMP` volume up slightly, and sweep Labor **`CV`** patched into `DECAY_CV_IN` from `+5V` up to **`+10V`**.
2. **Observe the Drone**: Above `~7.5V`, measure `TP6` (`ENV_BUF_OUT`) with your DMM — `VT5` (`BC858B`, `|V_EBO|_max = 5V`) enters reverse emitter-base avalanche, charging `C22` continuously up to `~+3.1V` (`TP6 ≈ +2.5V`) and opening `VT2` into a **continuous metallic idle drone**!
3. **Validate Fix**: Insert a series blocking diode (`1N4148` or `BAT54`) in `DECAY_EMIT` (**Anode → `R41.2`, Cathode (band) → `VT5.E`**, matching normal `C22` discharge flow while blocking reverse breakdown from `VT5.B`). Confirm `TP6` stays at `0.00V` with **zero drone** all the way up to `+12V` `DECAY CV`, while `0V` choke still works cleanly!

#### 5C. `VT3` / `VT4` Continuous Reverse `V_EBO` Audit (CRITICAL Audit Finding)

1. **Observe Unprotected Behavior**: With triggers stopped (`U1.14` idle at `-10.5..-11.4V`), measure `TRIG_LEVEL` (`VT4.B`) and `ACC_BASE` (`VT3.B`) with your DMM:
   - `TRIG_LEVEL` sits around **`-6.2V`** (exceeding `BC848B` `6.0V` `|V_EBO|_max`!).
   - With `ACC_IN` unpatched (`R50` to `+12V`), `VT3` experiences `~17.8V` open-circuit reverse `V_EB` (`3.5×` abs max), avalanching `~60 µA` and pulling `ACC_BASE` down from `+12V` to `~+5.4V`! Patching `+10V` into `ACC_IN` drives `~119 µA` continuous avalanche.
2. **Validate `protect_bjt_vebo` Fix (`VD13` & `VD14`)**:
   - Add **`VD13` (`1N4148`)**: Anode → `GND`, Cathode → `TRIG_LEVEL` (`VT4.B`).
   - Add **`VD14` (`1N4148`)**: Anode → `R37` (`22k`), Cathode → `VT3.E`.
   - Re-measure `TRIG_LEVEL` (`~-0.65V`) and `ACC_BASE` (`~+12V` unpatched, `+10.0V` at `+10V` `ACC`): zero avalanche current and zero `V_EBO` overstress!

---

## 6. Troubleshooting Matrix

| Symptom | Most Likely Cause | Fix |
| --- | --- | --- |
| **No sound, `U1` or `DD1` gets hot, or rails collapse** | IC inserted backwards, `+12V`/`-12V` swapped, or **`74HC14` used instead of `CD40106BE`** | Power OFF immediately. Verify Pin 1 notches, `U1` Pin 4 = `+12V` / Pin 11 = `-12V`, `DD1` Pin 14 = `DD1_VDD` (never `74HC14`!). |
| **Stage 1 pitch stuck high/unchanged when turning `R1` (`TUNE`)** | `DD1` Pin 14 wired directly to `+12V` instead of `VT1.E`, or `R1` (`B100k`) pins `1`/`3` swapped | Move `DD1.14` to `VT1.E` (`TP5`). Verify `R1` Pin `1` (`CCW`) = `+12V`, Pin `3` (`CW`) = `GND`, and `TP5` sweeps `~9.2V → ~3.4V`. |
| **Oscillators 4–6 (`pins 8–13`) silent or hot** | `DD1` pins `8–13` wired as `even=IN, odd=OUT` like pins `1–6` | On `CD40106BE` right side, **odd pins (`9, 11, 13`) are INPUTS** (`C4–C6` to `GND`) and **even pins (`8, 10, 12`) are OUTPUTS** (`R15–R17`). |
| **Stage 1 sounds faint, distorted, or `U1` buzzes** | Split breadboard power rail gap unbridged (`U1` unpowered!), or `U1C`/`U1D` left floating | Test `+12V`/`-12V`/`GND` at `U1` pins 4 & 11; bridge split bus rails; park `U1C`/`U1D` as unity buffers. |
| **No trigger, or hits stay stuck bright/soft** | `VT3`/`VT4` pinout reversed (`2N3904`/`2N3906` vs `BC548B`/`BC558B`), or `VD4`/`VD10` backwards | Check TO-92 pinout (`BC548B/558B` = `C-B-E`, `2N3904/3906` = `E-B-C`). Verify `VD4`/`VD10` bands face `U1.12`. |
| **Stage 1B works at `TP2`, but Stage 4 is silent at `TP7`/`OUT`** | **`VD6` installed backwards**, `C16` open, or `TP6` envelope stuck at `0V` | Check **`VD6` cathode band faces `VT2.C` (`C21`)**! Verify `TP6` pulses `+1.6–5.1V` on triggers and `U1.10`/`U1.8` HPF wiring. |
| **Continuous metallic drone at idle even without triggers** | `DECAY_CV_IN > +7.5V` (`Stage 5B` `VT5` `V_EBO` breakdown!), or `VD6` shorted | Keep `DECAY_CV_IN` `<= +5V` in Stage 3/4, or add the Stage 5B blocking diode in `DECAY_EMIT`. |

---

## 7. Bench Sign-Off Checklist

Record measured values on your breadboard before moving to PCB revision / fabrication:

| Check | Test Point / Control | Expected Result | Measured | Pass |
| --- | --- | --- | --- | :---: |
| **0.1** | Breadboard `+` / `-` rails | `+12.0V ± 0.2V` and `-12.0V ± 0.2V` (relative to `GND`, bridged across center!) | | ☐ |
| **1.1** | `TP5` (`DD1_VDD`) & `R1` (`TUNE`) | Sweeps smoothly `~9.2–10.1V` (CCW) → `~3.40V` (CW, `R11=51k`, `>= 3.0V`); all 6 oscs run cleanly | | ☐ |
| **1.2** | `R2` (`TUNE CV`, `B10k`) | Patching `+5V` CV + sweeping `R2` CW lowers `DD1_VDD` (floor `>= 3.40V`) and raises pitch | | ☐ |
| **1.3** | `TP2` (`U1.1`) & `R3` (`TONE`) | Metallic cluster at `TP2`; `R3` CW shifts resonant peak brighter (`~4.39 → ~7.77 kHz`) | | ☐ |
| **2.1** | `U1.13` (`TRIG_THRESH`) | `~+2.98V` DC (`R31`/`R32` divider) | | ☐ |
| **2.2** | `TP1` (`U1.14`) & `SW1` | Snaps positive (`~0.4 ms`) on `OSC` & `SW1`; `SW1` works with `TRIG_IN=0V`; holding `SW1` doesn't block `OSC` | | ☐ |
| **2.3** | `TP4` (`VT4.E`) & `ACC` | Unpatched (`R50`): `~+5.3–5.8V` loud; `0V` patched: `~+1.6–1.8V` soft; `+5V` patched: `~+5.3–5.8V` loud | | ☐ |
| **3.1** | `TP6` (`VT6.E`), `R4` & `DECAY CV` | `R4` CW extends decay (`~4.6 → 79 ms`); `+5V` `DECAY CV` extends to `~221 ms`, `0V` chokes immediately | | ☐ |
| **4.1** | `TP3`, `TP7` (`U1.8`) & `AUDIO_OUT` | Crisp hi-hat with silent idle (no bleed); `TP7` & `AUDIO_OUT` idle at `0.00V ± 15 mV` DC; `~6–10 Vpp` hit | | ☐ |
| **5.1** | *(Audit 5A)* `D_TRIG` LED A/B | Reproduced `C_LED=330nF` (`100 Ω`) `TP6` droop (`-17..-25%`) & dark `+3.3V` unacc vs. fixed (`1–2.2k` + `47–100nF`) | | ☐ |
| **5.2** | *(Audit 5B)* `VT5` `V_EBO` Drone | Reproduced `> +7.5V` `DECAY CV` idle drone at `TP6` vs. `0.00V` no-drone with blocking diode in `DECAY_EMIT` | | ☐ |
| **5.3** | *(Audit 5C)* `VT3`/`VT4` `V_EBO` | Reproduced `-6.2V` `VT4.B` / `17.8V` `VT3` avalanche vs. `-0.65V` clamp & `~+12V` `ACC_BASE` with `VD13`/`VD14` | | ☐ |

# Output Mixer 2 — Breadboard Verification Guide (Erica Synths EDU Labor)

> **Goal**: Verify the rebuilt Konstruct-8 **Output Mixer 2** **Mixer** (`modules/output-mixer-2/`) on a solderless breadboard using your **Erica Synths mki x es.EDU DIY Labor (Assembled)**, loose potentiometers, and standard through-hole parts — confirming the single-PCB `2× TL074` + `OPA1688IDR` architecture, `5`-channel inverting main summer (`U1A`), pre-fader `4`-channel Aux Send (`U1B`+`U1C`), parallel `1N4148` diode overdrive (`VD3`/`VD4` + `U1D` `7.67×` makeup + `DRIVE` crossfader `R10`), `1.59 Hz` AC-coupled normalled Insert FX (`C11`/`R30` fixing the `EMIXDR1.sch` PDF floating-input erratum), repurposed `U2A` bipolar `SIG` LED driver (`D_SIG`), and `-0.33×` dual-mono `LINE OUT` and `PHONES OUT` before ordering prototype PCBs.  
> **Primary Sources**: [`shared/circuits/output_mixer_2.py`](../../../shared/circuits/output_mixer_2.py), [`shared/circuits/parts.py`](../../../shared/circuits/parts.py), [`modules/output-mixer-2/kicad/output_mixer_2.net`](../../../modules/output-mixer-2/kicad/output_mixer_2.net), [`docs/specs/output-mixer-2.md`](../../specs/output-mixer-2.md), [`docs/research/standalone-modules-vs-reference-schematics.md`](../../research/standalone-modules-vs-reference-schematics.md), and [`docs/research/output-mixer-2-schematic-audit.md`](../../research/output-mixer-2-schematic-audit.md).  
> **Full KiCad Schematic (A3 Vector SVG)**: [`schematics/output_mixer_2_full.svg`](schematics/output_mixer_2_full.svg) *(plus stage-by-stage annotated KiCad crops embedded inside Stages 0–5B below)*.

---

## 1. Verification Strategy & Breadboard Scope

![Output Mixer 2 Verification Roadmap and Breadboard Signal Flow](images/01_verification_roadmap_and_signal_flow.png)

Instead of wiring all 89 schematic parts at once, this guide builds the **Mixer** in **four incremental, testable stages** (starting with Channel 1–2 + `FX RETURN` and the `U1A` main summer so you hear clean summed audio on Stage 1), followed by **Stage 5** to empirically validate two Category 2 pre-fabrication audit experiments (`VD_INS` bipolar `BAT54S` clamping/leakage and split `±12V_HP` headphone rail isolation) on your bench.

### Included vs. Omitted for Core Breadboard Bring-Up

| Subsystem / Parts | Breadboard Status | Rationale |
| --- | --- | --- |
| **Power Entry** (`J_PWR`, `VD1`/`VD2` `B5819W`, `R11`/`R12` `10Ω`, `C1`/`C2` `47µF`, `C3`/`C4` `100nF`) | **Omitted (Stages 0–4)** | Handled by the Labor's built-in overcurrent-protected `±12V` & `GND` supply. Keep `C5`–`C10` (`100nF`) right at `U1`, `U2`, and `U3` supply pins. |
| **Split `±12V_HP` Filter** (`R11B`/`R12B` `10Ω`, `C1B`/`C2B` `47µF / 35V`) | **Deferred to Stage 5B** | In Stages 0–4, feed `U3` pins `8` and `4` directly from the breadboard `±12V` rails; Stage 5B adds `R11B`/`R12B` + `C1B`/`C2B` (alongside `R11`/`R12` + `C1`/`C2`) to measure rail-sag isolation under `32Ω` headphone peaks. |
| **Bipolar Insert Input Clamp** (`VD_INS` `BAT54S`) | **Deferred to Stage 5A** | Note: the schematic part is **`BAT54S`** (dual series Schottky to **`+12V_MIX`** and **`-12V_MIX`**, **not** `GND` and not `BAT45S`). Safe to omit in Stage 3 when feeding `0V..+10V` or `±5V` bench signals; Stage 5A explicitly tests `±10V` bipolar pass-through and warm reverse-leakage (`I_R`) DC offset at `TP_POST`. |
| **Core Analog Mixer** (`U1` & `U2` `TL074`, `U3` `OPA1688` breakout or `DIP-8` dual op-amp, `VD3`/`VD4`, `R13`–`R41`, `R_INS_PROT`, `R_LED`, `C11` `1µF` film, `C12`–`C14`, `D_SIG` R/G LED) | **Included (Stages 1–4)** | Verifies `-1×` 5-ch summing, `+1×` pre-fader Aux Send, `7.67×` soft-clipping overdrive, `1.59 Hz` AC coupling (`C11`/`R30` erratum fix vs. `EMIXDR1.sch` PDF), `U2A` `SIG` LED, `-0.33×` `LINE OUT`, and `-0.33×` `PHONES OUT`. |
| **All 10 Potentiometers & Normalling** (`R1`–`R9` `A100k`, `R10` `B100k`, `XS9` insert normalling jumper) | **Included (Stages 1–4)** | Start with `6` core pots (Ch 1–2 `LVL`/`SEND`, `FX RETURN`, `DRIVE`); optionally add Ch 3–4 (`R3`/`R4`, `R7`/`R8`) once Stage 1 passes. Verifies `WQP-PJ366ST` non-switching `T/R/S` pinout vs. `WQP-PJ398SM` mono `T/TN/S`. |

---

## 2. Breadboard BOM & Erica Synths Labor Prep

### 2.1 Through-Hole (THT) Parts Checklist

> [!TIP]
> **Minimum 2-Channel vs. Full 4-Channel Build**: Every channel (`IN 1–4`) is electrically identical (`1× A100k LVL`, `1× A100k SEND`, `2× 100k` summing resistors). To save Labor interface slots and pots during initial bring-up, populate **Channels 1 & 2 (`R1`, `R2`, `R5`, `R6`, `R14`, `R15`, `R18`, `R19`) + `FX RETURN` (`R9`, `R13`) + `DRIVE` (`R10`)** (`6` pots total) first, then add Channels 3 & 4 if you want to verify all 4 summing inputs simultaneously.

> [!NOTE]
> **Reference Schematic Errata Already Resolved Here**:
> - `EMIXDR1.sch` PDF draws `C11` (`1µF`) floating between `DRIVE` (`R10.2`) and `DA2D.12` while DC-coupling `INSERT FX IN`; both `schematics/output-mixer-2.md` and our rebuilt `output_mixer_2.net` place `C11` at `XS9.T → C11 → R30 (100k to GND)` (`f_c = 1.59 Hz`), eliminating the floating-input bug.
> - `OUTPUT_MIXER2_MANUAL_v2.pdf` p. 4 mislabels `XS5`/`XS10` (`WQP-PJ366ST`) as *"Switched stereo"* and draws `TL072` icons next to `TL074 ×2`; use `TL074` (`DIP-14`) for `U1`/`U2` and treat `XS5`/`XS10` Pin 2 strictly as **`Ring`**, never a switched normal (`TN`).

| Stage | Qty | Schematic Ref(s) | Exact Spec (PCB) | Breadboard THT Equivalent / Notes |
| :---: | :---: | --- | --- | --- |
| **0** | 2 | `U1`, `U2` | `TL074H` (`SOIC-14`) | **`2× TL074CN` / `TL074IN` (`DIP-14`)** *(note `TL074CN` saturates at `~±10.5V` vs. `TL074H` `~±11.4V`)* |
| **0** | 1 | `U3` | `OPA1688IDR` (`SOIC-8`) | **`1× OPA1688IDR` on SOIC-8→DIP-8 adapter** *(or `NJM4556AD` DIP-8 for full `±70 mA` `32Ω` phone drive; `NE5532` / `TL072` DIP-8 works for high-Z headphones only)* |
| **0** | 6 | `C5`–`C10` | `100nF` (`0603` X7R) | **`6× 100nF` (`104`) ceramic** right across `U1` (`4`/`11`), `U2` (`4`/`11`), and `U3` (`8`/`4`) to `GND` |
| **1** | 5–9 | `R1`–`R4`, `R5`–`R8`, `R9` | `A100k` `RV9012NO` | **`5×` (`Ch1–2 + Ret`) to `9×` (`Ch1–4 + Ret`) `A100k` log pots** *(`B100k` linear works for functional gain checks)* |
| **1** | 10–14 | `R13`–`R23`, `R25`, `R26` | `100k` (`0603` 1%) | **`10×` (`2 ch`) to `14×` (`4 ch`) `100k` (`1/4W` THT)** |
| **1** | 1 | `R29` | `470R` (`0603` 1%) | `1× 470 Ω` (`SEND FX` output isolation) |
| **2** | 2 | `R24`, `R27` | `15k` (`0603` 1%) | `2× 15k` (`1/4W` THT) |
| **2** | 2 | `VD3`, `VD4` | `1N4148WS` (`SOD-323`) | `2× 1N4148` (`DO-35`) anti-parallel at `CLIP_NODE` |
| **2** | 1 | `R28` | `100k` (`0603` 1%) | `1× 100k` (`U1D` `7.67×` feedback) |
| **2** | 1 | `R10` | `B100k` `RV9012NO` (`DRIVE`) | **`1× B100k` linear pot** |
| **3** | 1 | `R31` | `470R` (`0603` 1%) | `1× 470 Ω` (`INS FX OUT` isolation) |
| **3** | 1 | `C11` | `1µF` WIMA MKS2 film | **`1× 1µF` (`105`) box/polyester film** (non-polarized preferred) |
| **3** | 1 | `R30` | `100k` (`0603` 1%) | `1× 100k` (`1.59 Hz` HPF bias to `GND`) |
| **3** | 2 | `R_INS_PROT`, `R_LED` | `1k` (`0603` 1%) | `2× 1k` (`1/4W` THT) |
| **3** | 1 | `D_SIG` | `Tayda A-1076` (2-pin R/G LED) | **`1×` 2-pin bipolar R/G LED** *(or **`1×` Red `3mm` + `1×` Green `3mm` LED wired anti-parallel**)* |
| **4** | 1 | `R34` | `100k` (`0603` 1%) | `1× 100k` (`LINE OUT` input) |
| **4** | 1 | `R37` | `33k` (`0603` 1%) | `1× 33k` (`LINE OUT` `-0.33×` feedback) |
| **4** | 1 | `C14` | `22pF` (`0805` C0G) | `1× 22pF` (`22`) ceramic (`219.2 kHz` compensation) |
| **4** | 2 | `R40`, `R41` | `470R` (`0603` 1%) | `2× 470 Ω` (`LINE OUT` TRS Tip & Ring) |
| **4** | 2 | `R32`, `R33` | `10k` (`0603` 1%) | `2× 10k` (`PHONES OUT` Tip & Ring inputs) |
| **4** | 2 | `R35`, `R36` | `3.3k` (`0603` 1%) | `2× 3.3k` (`PHONES OUT` `-0.33×` feedback) |
| **4** | 2 | `C12`, `C13` | `220pF` (`0805` C0G) | `2× 220pF` (`221`) ceramic (`219.2 kHz` compensation) |
| **4** | 2 | `R38`, `R39` | `10R` (`1206` `0.25 W`) | `2× 10 Ω` (`PHONES OUT` TRS Tip & Ring) |
| **5A** | *(opt)* | `VD_INS` | `BAT54S` (`SOT-23`) | `1× BAT54S` on SOT-23 breakout (or `2× 1N5819`/`BAT85` + `2× 1N4148` control pair) |
| **5B** | *(opt)* | `R11`/`R12`, `R11B`/`R12B`, `C1`/`C2`, `C1B`/`C2B` | `4× 10R` (`1206 0.5 W`), `4× 47µF / 35V` | `4× 10 Ω` (`1/2 W` THT), `4× 47µF` (`>=16V`) radial electrolytic |

### 2.2 Mapping the Erica Synths Labor Utilities

Your assembled **Erica Synths mki x es.EDU Labor** covers all power, signal generation, and output monitoring for core bring-up:

1. **Power Supply (`+12V`, `GND`, `-12V`)**: Feed the breadboard rails from the Labor's short-circuit-protected power header. Always power **OFF** before inserting `U1`–`U3` or moving parts.
2. **Audio Test Sources (`OSC` & External Voice)**: Set the Labor **`OSC`** to **AUDIO range (`~200–440 Hz` sine or square)** and patch into `IN 1` (and optionally `IN 2` / `RETURN` via a `10k` splitter or second synth/audio source) to verify channel summing, phase polarity, and `DRIVE` saturation.
3. **DC / Bipolar Clamp Sweep (`CV` / `EG`)**: Use the Labor **`CV`** pot (`0V..+10V`) in Stage 3 to test `C11`/`R30` DC-offset blocking (applying a sudden `+5V` DC step settles exponentially back to `0V` with `τ = 100 ms`), and in Stage 5A to verify `VD_INS` clamping.
4. **Audio Monitoring (`AMP` / `OUT`)**: Connect `TP1` (via a temporary `1k` resistor in Stage 1), `XS6` (`SEND`), or `XS10` (`LINE OUT`) to the Labor's **`AMP` / `OUT` input**. **Start with the Labor `AMP` volume turned LOW**, because internal nodes (`TP1`, `TP2`, `TP_INS`, `TP_SEND`) swing up to `~10–21 Vpp`!
5. **16-Slot Interfacing Deck + Overflow**: Mount your 6 core pots (`R1`, `R2`, `R5`, `R6`, `R9`, `R10`) and test jacks in the Labor interface deck (or onto an auxiliary breadboard / solid-core jumper leads). For `PHONES OUT` (`XS5`), wire a stereo `3.5 mm` TRS jack (never plug a mono TS cable into `XS5`!) and test with `32Ω` headphones at low `IN 1 LVL` first.
6. **Oscilloscope / Labor Scope (if fitted)**: Clip ground to `GND` and probe `TP1`, `TP2`, `TP_SEND`, `TP_INS`, and `TP_POST` directly (`1×` or `10×` probe). Avoid probing high-Z summing nodes (`MAIN_SUM`, `SEND_SUM`, `CLIP_NODE`, `POST_INS_AC`) directly with a `1×` probe.

---

## 3. Component Pinouts & Potentiometer Wiring Reference

### 3.1 IC, Diode, Bipolar LED & Jack Pinouts

![Output Mixer 2 Component Pinouts Card](images/02_component_pinouts_card.png)

> [!CAUTION]
> **Three Critical Pinout & Polarity Rules Before Power-On!**  
> 1. **`VD_INS` (`BAT54S`) Clamps to `±12V_MIX` — NEVER `GND`!** Pin `2` (Cathode) → **`+12V_MIX`**, Pin `1` (Anode) → **`-12V_MIX`**, Pin `3` (Common) → `POST_INS_CLAMP` (`U2.5`). Tying Pin `1` to `GND` (like the unipolar CV inputs on the four **Voices**) clips all negative audio half-cycles at `-0.3V`!  
> 2. **`WQP-PJ366ST` (`XS5`, `XS10`) Pin 2 is `Ring`, NOT `TN`!** Unlike the `8` mono `WQP-PJ398SM` jacks, `XS5` and `XS10` are **non-switching TRS** jacks. Do **not** plug a mono TS plug into `XS5` (`PHONES OUT`), as the TS sleeve shorts `U3A` (`Ring`, `10 Ω` `R39`) straight to `GND`.  
> 3. **`U3` (`OPA1688IDR` SOIC-8) Breadboard Substitution**: If using `TL072` or `NE5532` (`DIP-8`) instead of an `OPA1688IDR` breakout or `NJM4556AD` (`DIP-8`), test `XS5` only into high-Z headphones/line load (`>= 300 Ω`) — `TL072` current-limits around `±20–30 mA` into `32 Ω`.

#### `U1` (`TL074` DIP-14) Pin Assignment Table

| Pin | TL074 Function | Output Mixer 2 Net | Stage |
| :---: | --- | --- | :---: |
| **1** | `1OUT` | `DRIVE_CCW` (**`TP1`**, `R22.2`, `R24.1`, `R10.1`) | Stage 1 |
| **2** | `1IN-` | `MAIN_SUM` (`R13–R17`, `R22.1`) | Stage 1 |
| **3** | `1IN+` | `GND` | Stage 1 |
| **4** | `VCC+` | **`+12V_MIX`** (`+ C5 100nF` to `GND`) | Stage 0 |
| **5** | `2IN+` | `GND` | Stage 1 |
| **6** | `2IN-` | `SEND_SUM` (`R18–R21`, `R23.1`) | Stage 1 |
| **7** | `2OUT` | `SEND_INV1_OUT` (`R23.2`, `R25.1`) | Stage 1 |
| **8** | `3OUT` | `SEND_INV2_OUT` (**`TP_SEND`**, `R26.2`, `R29.1`) | Stage 1 |
| **9** | `3IN-` | `SEND_INV2_IN` (`R25.2`, `R26.1`) | Stage 1 |
| **10** | `3IN+` | `GND` | Stage 1 |
| **11** | `VCC-` | **`-12V_MIX`** (`+ C6 100nF` to `GND`) | Stage 0 |
| **12** | `4IN+` | `CLIP_NODE` (`R24.2`, `VD3.A`, `VD4.K`) | Stage 2 |
| **13** | `4IN-` | `DRIVE_FB` (`R27.1` to `GND`, `R28.1`) | Stage 2 |
| **14** | `4OUT` | `DRIVE_CW` (**`TP2`**, `R28.2`, `R10.3`) | Stage 2 |

#### `U2` (`TL074` DIP-14) Pin Assignment Table

| Pin | TL074 Function | Output Mixer 2 Net | Stage |
| :---: | --- | --- | :---: |
| **1** | `1OUT` | `SIG_LED_DRV` (`U2.2`, `R_LED.1`) | Stage 3 |
| **2** | `1IN-` | `SIG_LED_DRV` (`U2.1`) | Stage 3 |
| **3** | `1IN+` | `POST_INS_BUF` (`U2.7`) | Stage 3 |
| **4** | `VCC+` | **`+12V_MIX`** (`+ C7 100nF` to `GND`) | Stage 0 |
| **5** | `2IN+` | `POST_INS_CLAMP` (`R_INS_PROT.2`, `[5A: VD_INS.3]`) | Stage 3 |
| **6** | `2IN-` | `POST_INS_BUF` (`U2.7`) | Stage 3 |
| **7** | `2OUT` | `POST_INS_BUF` (**`TP_POST`**, `U2.3`, `U2.6`, `R32`–`R34`) | Stage 3 |
| **8** | `3OUT` | `LINE_DRV` (`R37.2`, `C14.2`, `R40.1`, `R41.1`) | Stage 4 |
| **9** | `3IN-` | `LINE_INV` (`R34.2`, `R37.1`, `C14.1`) | Stage 4 |
| **10** | `3IN+` | `GND` | Stage 4 |
| **11** | `VCC-` | **`-12V_MIX`** (`+ C8 100nF` to `GND`) | Stage 0 |
| **12** | `4IN+` | `DRIVE` (`R10.2` wiper) | Stage 2 |
| **13** | `4IN-` | `INSERT_FX_IN_NORM` (`U2.14`) | Stage 2 |
| **14** | `4OUT` | `INSERT_FX_IN_NORM` (**`TP_INS`**, `R31.1`, `XS9.TN`) | Stage 2 |

#### `U3` (`OPA1688IDR` / `NJM4556AD` / `TL072` DIP-8) Pin Assignment Table

| Pin | Dual Op-Amp Function | Output Mixer 2 Net | Stage |
| :---: | --- | --- | :---: |
| **1** | `1OUT` (`U3A`) | `PHONES_RING_DRV` (`R36.2`, `C13.2`, `R39.1` → `XS5.R`) | Stage 4 |
| **2** | `1IN-` (`U3A`) | `PHONES_RING_INV` (`R33.2`, `R36.1`, `C13.1`) | Stage 4 |
| **3** | `1IN+` (`U3A`) | `GND` | Stage 4 |
| **4** | `VEE-` | **`-12V_HP`** (`+ C10 100nF` to `GND`) | Stage 0 / 5B |
| **5** | `2IN+` (`U3B`) | `GND` | Stage 4 |
| **6** | `2IN-` (`U3B`) | `PHONES_TIP_INV` (`R32.2`, `R35.1`, `C12.1`) | Stage 4 |
| **7** | `2OUT` (`U3B`) | `PHONES_TIP_DRV` (`R35.2`, `C12.2`, `R38.1` → `XS5.T`) | Stage 4 |
| **8** | `VCC+` | **`+12V_HP`** (`+ C9 100nF` to `GND`) | Stage 0 / 5B |

### 3.2 Potentiometer Wiring & Pre-Wiring Multimeter Check

![Output Mixer 2 Potentiometer Wiring Guide](images/03_potentiometer_wiring_guide.png)

> [!IMPORTANT]
> **Pre-Wiring Multimeter Sanity Check (Takes 30 Seconds, Saves Hours)**  
> Orient every potentiometer with the **shaft facing you and pins pointing DOWN**:
> - **Pin 1** = Left (`CCW` end)
> - **Pin 2** = Center (`W`, wiper)
> - **Pin 3** = Right (`CW` end)
>
> Confirm with your multimeter in Ω mode *before* plugging wires:
> 1. Turn shaft **full CCW**: `R(Pin 1 ↔ Pin 2)` should read `~0 Ω`; `R(Pin 2 ↔ Pin 3)` should read `~100 kΩ`.
> 2. Turn shaft **full CW**: `R(Pin 2 ↔ Pin 3)` should read `~0 Ω`; `R(Pin 1 ↔ Pin 2)` should read `~100 kΩ`.

Every potentiometer in Output Mixer 2 (`R1–R10`, `MP → GND` on PCB) is wired so **CW = MORE**:

| Ref | Panel Label | Taper / Value | Wiring Mode | Pin 1 (`CCW`) | Pin 2 (`Wiper`) | Pin 3 (`CW`) | Full CCW → Full CW Behavior |
| :---: | --- | :---: | --- | --- | --- | --- | --- |
| **`R1`–`R4`** | `IN 1–4 LVL` | `A100k` | Voltage Divider | `GND` | `INPUT{1..4}_LVL` (`R14–R17` `100k`) | `IN{1..4}` (`XS1–XS4.T`) | `0%` (`-∞ dB`) → `100%` (`-1×` into `U1A`) |
| **`R5`–`R8`** | `FX 1–4 SEND` | `A100k` | Pre-Fader Divider | `GND` | `INPUT{1..4}_SEND` (`R18–R21` `100k`) | `IN{1..4}` *(before `R1–R4`!)* | `0%` → `100%` (`+1×` net at `XS6 SEND`) |
| **`R9`** | `FX RETURN` | `A100k` | Voltage Divider | `GND` | `RETURN_FX_LVL` (`R13` `100k`) | `RETURN_FX_IN` (`XS7.T`) | `0%` → `100%` (`-1×` into `U1A` 5th input) |
| **`R10`** | `DRIVE` | `B100k` | Crossfader | `DRIVE_CCW` (`U1A.1` / `TP1`) | `DRIVE` (`U2D.12`) | `DRIVE_CW` (`U1D.14` / `TP2`) | `100%` dry → `50/50` blend → `100%` clipped |

---

## 4. Breadboard Floorplan

![Erica Synths Labor and 830-Point Breadboard Floorplan](images/04_labor_breadboard_floorplan.png)

Assigning fixed column bands across a standard 830-point breadboard keeps signal flow left-to-right and leaves room around `U1`, `U2`, and `U3` for clean decoupling and jumper routing:

- **Top Power Bus**: `+` strip = **`+12V_MIX`** (`+12V_HP` across cols `50–63`), `-` strip = **`GND`**.
- **Bottom Power Bus**: `+` strip = **`-12V_MIX`** (`-12V_HP` across cols `50–63`), `-` strip = **`GND`**.
- **Columns 1–16 (Stage 1)**: `U1` (`TL074` DIP-14 straddling center trench around cols `8–14`, `C5`/`C6` right at pins `4` & `11`), summing resistors `R13–R21`, `U1A` feedback `R22` (`TP1`), and `U1B`/`U1C` Aux Send (`R23`, `R25`, `R26`, `R29`).
- **Columns 18–30 (Stage 2)**: `R24` (`15k`), anti-parallel `VD3`/`VD4` (`1N4148` to `GND`), `U1D` feedback `R27`/`R28` (`TP2`), and `R10` (`DRIVE`) return jumper to `U2D.12`.
- **Columns 32–48 (Stages 3 & 4A)**: `U2` (`TL074` DIP-14 around cols `36–42`, `C7`/`C8` right at pins `4` & `11`), `R31`, `XS8`/`XS9` normalling jumper, `C11` (`1µF` film) + `R30` (`100k`), `R_INS_PROT` (`1k`), `[Stage 5A: VD_INS]`, `U2A` + `R_LED` + `D_SIG`, and `U2C` `LINE OUT` (`R34`, `R37`, `C14`, `R40`/`R41`).
- **Columns 50–63 (Stages 4B & 5B)**: `U3` (`OPA1688` breakout or `DIP-8` dual op-amp, `C9`/`C10` right at pins `8` & `4`), `R32`/`R33` (`10k`), `R35`/`R36` (`3.3k`), `C12`/`C13` (`220pF`), `R38`/`R39` (`10Ω`), and `[Stage 5B: R11B/R12B + C1B/C2B]`.

> [!WARNING]
> **Check for Split Breadboard Power Rails!**  
> Many 830-point breadboards have a break in the middle of the red/blue side buses (around columns 30–32, where the colored stripe breaks).  
> - **Stages 0–4**: Test continuity end-to-end with your multimeter and **bridge the middle gap** on all four bus strips before wiring `U1`–`U3`!  
> - **Stage 5B ONLY**: Keep `GND` bridged end-to-end, remove the `+12V`/`-12V` middle jumpers, and span `R11B`/`R12B` (`10 Ω`) across the column 30–32 gap into `C1B`/`C2B` (`47 µF`) feeding `U3`!

---

## 5. Incremental Build & Test Steps

![Compact One-Page Stage-by-Stage Breadboard Cheat Sheet](images/05_stage_by_stage_schematics.png)

![Expected Waveforms, Filter Curves and Stage 5A/5B Audit Verification](images/06_expected_waveforms_and_audit_ab.png)

> [!TIP]
> **Reading the Embedded KiCad Schematics Below**: Each build stage embeds a cropped, 1:1 vector export from `output_mixer_2.kicad_sch`. **Gray dashed boxes** mark PCB power-entry parts omitted on the breadboard (`J_PWR`, `VD1`/`VD2`, `R11`/`R12`, `C1–C4`), **rose dashed boxes** mark Stage 5A/5B audit parts (`VD_INS`, `R11B`/`R12B`, `C1B`/`C2B`), and **green/blue/purple/teal/amber pills** show exact Erica Synths Labor hookups and polarity rules.

### Stage 0: Labor Setup, Power Rails & Op-Amp Parking

![KiCad Schematic — Stage 0 Split Power Entry and U1E/U2E/U3C Decoupling](schematics/stage0_power_decoupling.svg)

1. Power **OFF** the Erica Synths Labor.
2. Bridge any split middle gaps on your breadboard's top and bottom power buses, then tie the top `-` bus and bottom `-` bus together with a black jumper (`GND`).
3. Wire `+12V`, `GND`, and `-12V` from the Labor power header to the breadboard rails:
   - Labor `+12V` → Top `+` rail (red)
   - Labor `GND` → Top `-` rail (black)
   - Labor `-12V` → Bottom `+` rail (blue)
4. **Power ON** and measure with your multimeter referenced to `GND`:
   - Top `+` rail = **`+11.9V` to `+12.1V`**
   - Bottom `+` rail = **`-11.9V` to `-12.1V`**
5. **Power OFF**. Insert **`U1` (`TL074`)**, **`U2` (`TL074`)**, and **`U3` (`OPA1688` breakout or `DIP-8` fallback)** straddling the center trench with Pin 1 facing bottom-left (notch left).
6. Place local `100nF` decoupling ceramics directly at the IC supply pins to `GND`:
   - `C5` (`U1.4` → `GND`), `C6` (`U1.11` → `GND`)
   - `C7` (`U2.4` → `GND`), `C8` (`U2.11` → `GND`)
   - `C9` (`U3.8` → `GND`), `C10` (`U3.4` → `GND`)
7. Wire `U1.4`, `U2.4`, `U3.8` → `+12V` and `U1.11`, `U2.11`, `U3.4` → `-12V`.
8. **Park all unused op-amp sections as unity buffers** until their stage is wired so nothing can oscillate:
   - `U1D`: `12 → GND`, `13 → 14`
   - `U2A`: `3 → GND`, `2 → 1`; `U2B`: `5 → GND`, `6 → 7`; `U2C`: `10 → GND`, `9 → 8`; `U2D`: `12 → GND`, `13 → 14`
   - `U3A`: `3 → GND`, `2 → 1`; `U3B`: `5 → GND`, `6 → 7`

---

### Stage 1: Inputs, 5-Ch Main Summer (`U1A`) & Pre-Fader Aux Send (`U1B`/`U1C`) — First Sound!

![KiCad Schematic — Stage 1A Channel Inputs and Level/Send Pots](schematics/stage1a_inputs_pots.svg)

![KiCad Schematic — Stage 1B Main 5-Ch Summer and Pre-Fader Aux Send](schematics/stage1b_summers_aux.svg)

1. **Power OFF**. Wire your Channel 1–2 + `FX RETURN` pots (`R1`, `R2`, `R5`, `R6`, `R9` `A100k` — add `R3`, `R4`, `R7`, `R8` for full 4-ch test if desired):
   - **`R1` (`IN 1 LVL`, `A100k`)**: Pin `1` → `GND`, Pin `2` → `R14` (`100k`) → `MAIN_SUM` (`U1.2`), Pin `3` → `IN1`
   - **`R2` (`IN 2 LVL`, `A100k`)**: Pin `1` → `GND`, Pin `2` → `R15` (`100k`) → `MAIN_SUM` (`U1.2`), Pin `3` → `IN2`
   - **`R9` (`FX RETURN`, `A100k`)**: Pin `1` → `GND`, Pin `2` → `R13` (`100k`) → `MAIN_SUM` (`U1.2`), Pin `3` → `RETURN_FX_IN`
   - **`R5` (`FX 1 SEND`, `A100k`)**: Pin `1` → `GND`, Pin `2` → `R18` (`100k`) → `SEND_SUM` (`U1.6`), Pin `3` → `IN1` *(tapped BEFORE `R1`!)*
   - **`R6` (`FX 2 SEND`, `A100k`)**: Pin `1` → `GND`, Pin `2` → `R19` (`100k`) → `SEND_SUM` (`U1.6`), Pin `3` → `IN2` *(tapped BEFORE `R2`!)*
   - *(Optional `Ch 3–4`: repeat the exact `LVL`/`SEND` divider + `100k` pattern with `R3`/`R4`/`R7`/`R8` + `R16`/`R17`/`R20`/`R21`.)*
2. **Wire `U1A` 5-Ch Main Inverting Summer**:
   - `U1.3` (`+`) → `GND`
   - `R22` (`100k`): `U1.2` (`MAIN_SUM`) → `U1.1` (`DRIVE_CCW`, **`TP1`**)
3. **Wire `U1B` + `U1C` Pre-Fader Aux Send**:
   - `U1.5` (`+`) → `GND`, `R23` (`100k`): `U1.6` (`SEND_SUM`) → `U1.7` (`SEND_INV1_OUT`)
   - `R25` (`100k`): `U1.7` → `U1.9` (`SEND_INV2_IN`)
   - `U1.10` (`+`) → `GND`, `R26` (`100k`): `U1.9` → `U1.8` (`SEND_INV2_OUT`, **`TP_SEND`**)
   - `R29` (`470 Ω`): `U1.8` → `SEND_FX` (to `XS6.T` if wired)
4. **Excite & Monitor Stage 1**:
   - Patch Labor `OSC` (**AUDIO range sine/square**) → `IN1` (tie `IN2` and `RETURN_FX_IN` to `GND` or jumper `OSC` across them to test each pot individually).
   - Connect **`TP1` (`U1.1`)** → temporary `1k` resistor → Labor **`AMP / OUT`** (volume **LOW**!).
5. **Power ON & Verify Stage 1**:
   - **Audio & DC check**: Clean, undistorted `OSC` tone controlled smoothly by `R1` (`IN 1 LVL`) CW; idle DC offset at `TP1` (`U1.1`) and `TP_SEND` (`U1.8`) = **`0.00V ± 15 mV`**.
   - **Scope / Phase check**: With `R1` full CW, `TP1` (`U1.1`) is **`-1×` inverted** relative to `IN1`; `TP_SEND` (`U1.8`) is **`+1×` non-inverted** (`U1B` `-1×` × `U1C` `-1×`).
   - **Pre-fader test**: Turn `R1` (`IN 1 LVL`) **full CCW** (`TP1 = 0V`) and sweep `R5` (`FX 1 SEND`) CW — `TP_SEND` still outputs full `+1×` signal! Then jumper `SEND_FX` (`XS6.T`) straight into `RETURN_FX_IN` (`R9.3`, with `R1` full CCW) and sweep `R9` CW to verify Aux Return sums cleanly into `TP1`. *(Remove that loopback jumper before Stage 2.)*

---

### Stage 2: Parallel Diode Overdrive (`VD3`/`VD4`, `U1D`), `DRIVE` (`R10`) & `U2D` Buffer

![KiCad Schematic — Stage 2 Parallel Diode Overdrive, DRIVE Crossfader, and U2D](schematics/stage2_overdrive_drive.svg)

1. **Power OFF**. Remove the temporary unity-follower jumpers on `U1D` (`12→GND`, `13→14`) and `U2D` (`12→GND`, `13→14`), and move the temporary `1k` monitor wire off `TP1`.
2. **Parallel Diode Clipper (`R24`, `VD3`, `VD4`) & `7.67×` Makeup (`U1D`)**:
   - `R24` (`15k`): `DRIVE_CCW` (`U1.1` / `TP1`) → `CLIP_NODE` (`U1.12`)
   - `VD3` (`1N4148`): Anode → `CLIP_NODE` (`U1.12`), Cathode (band) → `GND`
   - `VD4` (`1N4148`): Anode → `GND`, Cathode (band) → `CLIP_NODE` (`U1.12`) *(anti-parallel with `VD3`!)*
   - `R27` (`15k`): `DRIVE_FB` (`U1.13`) → `GND`
   - `R28` (`100k`): `DRIVE_FB` (`U1.13`) → `DRIVE_CW` (`U1.14`, **`TP2`**)
3. **`DRIVE` Crossfader (`R10` `B100k`) & `U2D` Unity Buffer**:
   - **`R10` (`DRIVE`, `B100k`)**: Pin `1` → `DRIVE_CCW` (`U1.1`), Pin `2` → `DRIVE` (`U2.12`), Pin `3` → `DRIVE_CW` (`U1.14`)
   - `U2.13` → `U2.14` (`INSERT_FX_IN_NORM`, **`TP_INS`**)
   - Connect **`TP_INS` (`U2.14`)** → temporary `1k` resistor → Labor `AMP / OUT`.
4. **Power ON & Verify Stage 2**:
   - **`TP2` (`U1.14`) vs. `TP1` (`U1.1`)**: On a `±5V` sine at `IN1`, `CLIP_NODE` (`U1.12`) soft-clips around `~±0.55–0.65V` and `TP2` amplifies it by **`+7.67×`** (`~±4.0–5.0V` warm rounded square, **same `-1×` phase as `TP1`**).
   - **`R10` (`DRIVE`) sweep**: Turn smoothly from full CCW (clean dry) through 12 o'clock (parallel blend, **zero mid-sweep phase cancellation**) to full CW (saturated `VD3`/`VD4` crunch).

---

### Stage 3: Normalled Insert FX, `1.59 Hz` AC Coupling (`C11`/`R30`) & `SIG` LED (`U2A`)

![KiCad Schematic — Stage 3 Normalled Insert FX, Bipolar Clamp, and SIG LED](schematics/stage3_insert_led.svg)

1. **Power OFF**. Remove the temporary unity-follower jumpers on `U2B` (`5→GND`, `6→7`) and `U2A` (`3→GND`, `2→1`), and move the temporary `1k` monitor wire off `TP_INS`.
2. **Insert FX Send (`XS8`) & Normalling Return (`XS9`)**:
   - `R31` (`470 Ω`): `TP_INS` (`U2.14`) → `INSERT_FX_OUT` (`XS8.T`)
   - On the breadboard, place a removable **normalling jumper** from `U2.14` (`INSERT_FX_IN_NORM`) → `INSERT_FX_IN` (representing `XS9.TN → XS9.T` when no cable is plugged into `XS9`).
3. **`1.59 Hz` AC Coupling (`C11`/`R30`) & `U2B` Post-Insert Buffer**:
   - `C11` (`1µF` film): `INSERT_FX_IN` → `POST_INS_AC`
   - `R30` (`100k`): `POST_INS_AC` → `GND`
   - `R_INS_PROT` (`1k`): `POST_INS_AC` → `POST_INS_CLAMP` (`U2.5`) *(leave `VD_INS` omitted until Stage 5A)*
   - `U2.6` → `U2.7` (`POST_INS_BUF`, **`TP_POST`**)
4. **Repurposed `U2A` Bipolar `SIG` LED Driver (`D_SIG`)**:
   - `U2.3` (`+`) → `POST_INS_BUF` (`U2.7`)
   - `U2.2` (`-`) → `U2.1` (`SIG_LED_DRV`)
   - `R_LED` (`1k`): `U2.1` → `SIG_LED_ANODE`
   - **`D_SIG`**: Wire `Tayda A-1076` (pin `2` → `R_LED`, pin `1` → `GND`), **or** wire `1×` Red `3mm` LED (`A` → `R_LED`, `K` → `GND`) + `1×` Green `3mm` LED (`K` → `R_LED`, `A` → `GND`) in anti-parallel.
   - Connect **`TP_POST` (`U2.7`)** → temporary `1k` → Labor `AMP / OUT`.
5. **Power ON & Verify Stage 3**:
   - **Normalled pass-through**: With the `U2.14 → C11` jumper in place, audio passes cleanly to `TP_POST` (`1×` unity).
   - **Insert Send & AC-coupling check (`C11`/`R30`)**: Pull the `U2.14 → C11` normalling jumper (breaking the insert loop) and feed Labor **`CV` (`+5V` DC)** onto `C11.1` — `TP_POST` steps briefly and decays back to **`0.00V ± 15 mV` within `~0.5 s`** (`τ = 100 ms`), proving `C11`/`R30` blocks external DC offset (confirming the `EMIXDR1.sch` PDF bug fix!). Reconnect the `U2.14 → C11` jumper.
   - **`D_SIG` indicator check**: Dark when `R1` is full CCW (`< ±2.0V`), softly lit (`~2.9 mA` red+green glow) on a `±5V` mix, and bright on `DRIVE` CW / hot `±10V` peaks.

---

### Stage 4: Dual-Mono `LINE OUT` (`U2C` → `XS10`) & `PHONES OUT` (`U3A`/`U3B` → `XS5`)

![KiCad Schematic — Stage 4 Dual-Mono Line Out and OPA1688 Headphone Driver](schematics/stage4_line_phones_outputs.svg)

1. **Power OFF**. Remove the temporary unity-follower jumpers on `U2C` (`10→GND`, `9→8`), `U3A` (`3→GND`, `2→1`), and `U3B` (`5→GND`, `6→7`), and disconnect the temporary `1k` monitor wire from `TP_POST`.
2. **Dual-Mono `LINE OUT` (`U2C` → `XS10` TRS)**:
   - `R34` (`100k`): `POST_INS_BUF` (`U2.7`) → `U2.9` (`LINE_INV`)
   - `U2.10` (`+`) → `GND`
   - `R37` (`33k`) **in parallel with** `C14` (`22pF`): `U2.9` → `U2.8` (`LINE_DRV`)
   - `R40` (`470 Ω`): `U2.8` → `XS10.T` (`LINE_OUT_TIP`)
   - `R41` (`470 Ω`): `U2.8` → `XS10.R` (`LINE_OUT_RING`)
   - `XS10.S` → `GND`
3. **Dual-Mono `PHONES OUT` (`U3B` Tip, `U3A` Ring → `XS5` TRS)**:
   - **Tip (`U3B`)**: `R32` (`10k`) from `POST_INS_BUF` (`U2.7`) → `U3.6`; `U3.5` (`+`) → `GND`; `R35` (`3.3k`) **in parallel with** `C12` (`220pF`) from `U3.6` → `U3.7`; `R38` (`10 Ω`) from `U3.7` → `XS5.T`
   - **Ring (`U3A`)**: `R33` (`10k`) from `POST_INS_BUF` (`U2.7`) → `U3.2`; `U3.3` (`+`) → `GND`; `R36` (`3.3k`) **in parallel with** `C13` (`220pF`) from `U3.2` → `U3.1`; `R39` (`10 Ω`) from `U3.1` → `XS5.R`
   - `XS5.S` → `GND`
4. **Power ON & Verify Stage 4**:
   - **`LINE OUT` (`XS10`)**: Patch `XS10.T` to Labor `AMP / OUT` (volume LOW). Confirm **`-0.33×` (`+0.33×` non-inverting net from `IN1`)** — a `±5V` (`10 Vpp`) mix at `TP_POST` measures **`±1.65V` (`~3.3 Vpp`)** on both Tip and Ring, and stays clean even if `XS10.R` is shorted to `GND` (simulating a mono TS cable).
   - **`PHONES OUT` (`XS5`)**: Plug **stereo TRS** `32Ω` headphones into `XS5` (with `R1` starting CCW!) and slowly raise `R1` — verify crisp, balanced dual-mono audio in both ears (`~3.3 Vpp` @ `±5V` mix) and `0.00V ± 15 mV` resting DC offset at Tip and Ring.

---

### Stage 5 (High-Value): Pre-Fab Audit Verification Experiments

Before freezing the PCB layout, use your working breadboard to empirically verify the two Category 2 findings noted in [`docs/research/standalone-modules-vs-reference-schematics.md`](../../research/standalone-modules-vs-reference-schematics.md) §2.5 & §5:

#### 5A. `VD_INS` (`BAT54S`) Bipolar Clamp Polarity & Warm Reverse Leakage Audit

1. **Wire `VD_INS` (`BAT54S`) correctly**: Pull the `U2.14 → C11` normalling jumper, insert `VD_INS` at `POST_INS_CLAMP` (`U2.5`) with **Pin `2` (K) → `+12V_MIX`**, **Pin `1` (A) → `-12V_MIX`**, and **Pin `3` (COM) → `U2.5`**.
2. **Bipolar Swing Pass-Through Check**: Inject a `±10V` (`20 Vpp`) bipolar sine (or `±9V` from a Eurorack voice/LFO) into `C11.1` (`XS9.T`) and probe `TP_POST` (`U2.7`):
   - Confirm **both positive and negative half-cycles pass cleanly** with zero `-0.3V` clipping. *(Briefly touching `VD_INS` Pin `1` to `GND` instead of `-12V_MIX` immediately demonstrates why the `±12V_MIX` polarity rule in `output_mixer_2.py` is mandatory!)*
3. **Warm Schottky Leakage (`I_R`) Check**: Measure resting DC offset at `TP_POST` (`U2.7`) and `XS5` at room temperature (`~25°C`), then gently warm `VD_INS` with a finger or warm air (`~50–60°C`):
   - Observe how `1–3 µA` diode mismatch across `R30 + R_INS_PROT = 101 kΩ` shifts `TP_POST` by `~100–300 mV` DC (`~33–100 mV` at `XS5`), compared against `< 5 mV` if `VD_INS` is swapped for a `1N4148` pair. Decide whether `BAT54S` offset at `TP_POST` is acceptable for `C11`/`R30` and headphone listening.

#### 5B. Split `±12V_HP` Headphone Rail Isolation A/B Test

1. **Baseline (Shared `10 Ω` / `47 µF` Rail)**: Remove the column `30–32` `+12V`/`-12V` bridge jumpers temporarily and insert `R11` (`10 Ω`) + `C1` (`47 µF`) on `+12V` and `R12` (`10 Ω`) + `C2` (`47 µF`) on `-12V` *before* `U1`, `U2`, and `U3` (shared rail). Feed a **`50 Hz` sine** at `±5V` (`10 Vpp`) into `IN1` driving **`32Ω` stereo headphones** on `XS5` (`OPA1688IDR` or `NJM4556AD` fitted in `U3`). Probe the shared `+12V_MIX` node at `U1.4` on a scope (AC-coupled) — observe the `~0.8–1.0 V` sub-bass rail droop at `50 Hz`.
2. **Split Filter (`R11B`/`R12B` + `C1B`/`C2B`)**: Restore `U3.8`/`U3.4` onto their own separate `R11B` (`10 Ω`) + `C1B` (`47 µF`) and `R12B` (`10 Ω`) + `C2B` (`47 µF`) fed directly from the Labor `±12V` entry ahead of `R11`/`R12`:
   - Confirm **`+12V_MIX` (`U1.4`, `U2.4`) drops to `< 20 mV` ripple (`~+11.6V` steady)** while `+12V_HP` absorbs the `32Ω` headphone half-cycle peaks cleanly!

---

## 6. Troubleshooting Matrix

| Symptom | Most Likely Cause | Fix |
| --- | --- | --- |
| **No sound, IC gets hot, or Labor PSU trips** | `U1`/`U2`/`U3` inserted backwards, or `+12V`/`-12V` swapped | Power OFF immediately. Verify Pin 1 notch left, `U1`/`U2` Pin `4`=`+12V` / Pin `11`=`-12V`, `U3` Pin `8`=`+12V` / Pin `4`=`-12V`. |
| **Stage 1 dead or `U2`/`U3` silent in Stages 2–4** | Split breadboard power rail gap at cols `30–32` unbridged, or unused op-amp pins left floating | Check `±12V`/`GND` right at `U1`, `U2`, and `U3` supply pins; bridge col `30–32` gap; tie all unused op-amps as unity buffers. |
| **Signal gets quieter or cancels near `DRIVE` (`R10`) 12 o'clock** | `U1D` wired inverting instead of non-inverting, or `TP1`/`TP2` out of phase | Verify `U1D.12` (`+`) receives `CLIP_NODE`, `U1D.13` (`-`) has `R27` (`15k`) to `GND` + `R28` (`100k`) to `U1D.14`. Both `TP1` and `TP2` must share `-1×` phase! |
| **`TP_POST` clips flat at `-0.3V` on negative half-cycles** | `VD_INS` (`BAT54S`) Pin `1` tied to `GND` instead of `-12V_MIX` | Move `VD_INS` Pin `1` (Anode) strictly to **`-12V_MIX`** (`Pin 2` to `+12V_MIX`, `Pin 3` to `U2.5`). |
| **`TP_POST` drifts to a rail or hums wildly when unpatched** | Missing `R30` (`100k` to `GND`) after `C11`, or normalling jumper missing | Verify `R30` (`100k`) sits from the `C11.2`/`R_INS_PROT.1` junction (`POST_INS_AC`) to `GND`, and `U2.14` jumpers to `C11.1` when `XS9` is unpatched. |
| **Channel level or send works backwards (loud CCW, silent CW)** | Pot Pins `1` and `3` swapped on `R1`–`R9` | Facing shaft with pins down: Pin `1` (left) = `GND`, Pin `2` (center) = wiper to `100k` resistor, Pin `3` (right) = input signal. |
| **Distorted/quiet `32Ω` headphone output in Stage 4** | `TL072` substituted for `OPA1688IDR` / `NJM4556AD` (`TL072` hits `~25 mA` current limit), or mono TS plug inserted in `XS5` | Use `OPA1688IDR` (SOIC-8 adapter) or `NJM4556AD` (`DIP-8`) for `32Ω` loads; use a stereo TRS plug in `XS5` only. |
| **Harsh clipping in Labor `AMP`** | Labor `AMP` gain too high for `10 Vpp` internal nodes | Lower Labor `AMP` gain; monitor from `XS10` (`LINE OUT`, `~3.3 Vpp`) or through a `1k` series resistor. |

---

## 7. Bench Sign-Off Checklist

Record measured values on your breadboard before moving to PCB fabrication:

| Check | Test Point / Control | Expected Result | Measured | Pass |
| --- | --- | --- | --- | :---: |
| **0.1** | Breadboard `+` / `-` rails & `C5–C10` | `+12.0V ± 0.2V` and `-12.0V ± 0.2V` (relative to `GND`) at `U1`, `U2`, `U3` | | ☐ |
| **1.1** | `TP1` (`U1.1`) & `R1`–`R4`, `R9` | `-1×` clean main sum; `0.00V ± 15 mV` idle DC; smooth `A100k` CW fade | | ☐ |
| **1.2** | `TP_SEND` (`U1.8`) & `R5`–`R8` | `+1×` non-inverted Aux Send; remains active when `R1` (`LVL`) is full CCW | | ☐ |
| **2.1** | `TP2` (`U1.14`), `R10`, `TP_INS` (`U2.14`) | `7.67×` soft-clipped `-1×` wave at `TP2`; smooth phase-coherent `R10` blend | | ☐ |
| **3.1** | `XS8` (`R31`) & `XS9` normalling + `C11`/`R30` | Normalled unity at `TP_POST`; `+5V` DC step on `C11.1` decays to `0V` (`τ ≈ 100 ms`) | | ☐ |
| **3.2** | `D_SIG` (`U2A.1` → `R_LED` `1k`) | Dark `< ±2.0V`; soft R/G glow at `±5V` mix; bright R/G on `±10V` peaks | | ☐ |
| **4.1** | `XS10` (`LINE OUT`, `U2C`) | `-0.33×` (`+0.33×` net, `~3.3 Vpp` @ `±5V` mix) on Tip & Ring; TS-cable safe | | ☐ |
| **4.2** | `XS5` (`PHONES OUT`, `U3A`/`U3B`) | `-0.33×` (`+0.33×` net) dual-mono in both ears; `0.00V ± 15 mV` resting DC | | ☐ |
| **5.1** | *(Opt)* `VD_INS` (`BAT54S`) Stage 5A | `±10V` passes clean on `±12V_MIX`; recorded warm `50–60°C` `I_R` DC offset at `TP_POST` | | ☐ |
| **5.2** | *(Opt)* Split `±12V_HP` Stage 5B | `R11B`/`C1B` isolates `+12V_MIX` (`< 20 mV` ripple) during `50 Hz` `32Ω` phone peaks | | ☐ |

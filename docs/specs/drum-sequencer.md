# Drum Sequencer — Design Spec

> **Status**: Locked  
> **Terminology**: Follows [`GLOSSARY.md`](../../GLOSSARY.md) (**Sequencer**, **Track**, **Voice**, **Reference schematic**, **Standalone module**, **Design spec**) and [`docs/standards/shared-module-standards.md`](../standards/shared-module-standards.md).  
> **Wayfinder Map**: [Drum Sequencer — 34 HP SMT Design Spec](https://github.com/domesticmouse/konstruct-8-modules/issues/63)  
> **Wayfinder Ticket**: [Synthesize and lock Sequencer Design spec (docs/specs/drum-sequencer.md)](https://github.com/domesticmouse/konstruct-8-modules/issues/72)

---

## Summary & HP Target

The **Sequencer** **Standalone module** is a pure CMOS/analog 3U Eurorack 4-**Track** cyclic shift-register drum sequencer rebuilding Moritz Klein × Erica Synths `EDUDRSQ3.sch` (`v3.0`, `2025-09-02`). It preserves the **Reference schematic**'s complete CMOS and analog architecture—internal `TEMPO` relaxation oscillator normalled into `CLOCK IN`, `+2.55V` comparator + `0V/+12V` push-pull clock shifter, `CD4520BM` binary clock divider, four identical 16-bit cyclic shift-register **Tracks** (`8× CD4015BM`, selectable `7`/`12`/`16`-step `LENGTH`, `1/2` vs. `1/1` `HALF TIME`, live `TRIG` entry and `MODE`+`TRIG` clear, clock-ANDed 50%-duty `GATE OUT` with in-button `1.8 mm` red LEDs, and 4-bit binary-weighted stepped `CV OUT`), and two clock-syncable triangle LFOs (`LFO 1` & `LFO 2`, `±6V` cores DC-restored to unipolar `~0V..+11V`)—while modernizing the build with:

- **Option 3 pure-CMOS/analog enhancements**: cascading the unused `DA4B` counter to expose a new `BAR OUT` (`/16`) panel jack plus rear `B.Cu` `/32` and `/64` test points; adding a divider-only rising-edge `RESET IN` jack (realigns all clock divisions and LFO sync to beat 1 without erasing programmed **Track** patterns); scaling op-amps to `4× TL074H` (`DA2` upgraded from `TL072` to buffer `LFO1/2 OUT` replacing discrete `VT11`/`VT25`, plus a new `DA5` buffering all four clock/divider outputs — zero unused op-amp sections); and resolving all **Reference schematic** errata and input/output hardening gaps.
- **Single-sided `B.Cu` JLCPCB Economic PCBA**: 100% of SMT components on Main Board `B.Cu`, optimized to strictly **3 Extended IC part types (`$9.00` total feeder fees)** with `$0`-fee Basic / Preferred Extended BJTs, clamps, resistors, and capacitors.
- **Bare 2-layer THT Cherry MX riser daughterboard**: elevates the five Cherry MX performance switches (`SW9` `MODE`, `SW10`–`SW13` `TRIG` with north-facing `1.8 mm` red LEDs `VD110`–`VD113`) to exact `5.00 mm` plate spacing (`Z = 5.50 mm` riser `F.Cu`, `3.90 mm` board-to-board gap) for standard `14.0 × 14.0 mm` faceplate snap-in cutouts with zero second PCBA job.

- **Target Width**: **`34 HP` (`172.38 mm × 128.50 mm` 3U panel; centered `170.38 mm × 108.00 mm` Main PCB at `10.50 mm` standoff; `~97.8 × 25.0 mm` bare THT Cherry MX riser PCB)**
- **Width & Ergonomics Rationale**: Adopting **Layout D (Knobs Left / Keys Right, Top-Patched EDU Split)** for 6U bottom-row placement below the drum **Voices**, all `16` jacks sit in the top `2 × 8` patchbay (`Y ≈ 25.5 / 39.5 mm`) so patch cables route cleanly upward, leaving all `5` potentiometers, `10` toggle switches, and `5` Cherry MX performance keys (`19.2 mm` horizontal pitch) 100% cable-free.

---

## Reference Schematic & Errata Resolution

- **Primary Sources**: [`schematics/drum-sequencer.md`](../../schematics/drum-sequencer.md), `schematics/drum-sequencer.pdf` (`EDUDRSQ3.sch` v3.0, 2025-09-02), [`docs/research/sequencer-lcsc-smt-bom.md`](../research/sequencer-lcsc-smt-bom.md), and [`docs/research/sequencer-cherry-mx-toggles.md`](../research/sequencer-cherry-mx-toggles.md).
- **Upstream Wayfinder Decisions**: [Verify LCSC/JLCPCB stock and Basic/Extended status for Sequencer SMT BOM](https://github.com/domesticmouse/konstruct-8-modules/issues/64), [Verify Cherry MX stack geometry and Tayda/distributor sourcing for ON-ON-ON toggles & switches](https://github.com/domesticmouse/konstruct-8-modules/issues/65), [Lock Option 3 circuit enhancements: DA4B divisions, RESET IN, and spare TL074H buffers](https://github.com/domesticmouse/konstruct-8-modules/issues/66), [Decide Cherry MX mounting: direct on Main Board vs. THT riser daughterboard](https://github.com/domesticmouse/konstruct-8-modules/issues/67), [Lock Main Board SMT BOM, 1uF/47uF dielectric choices, and JLCPCB Basic/Extended trade-offs](https://github.com/domesticmouse/konstruct-8-modules/issues/68), [Design 34 HP front-panel control layout, ergonomics, and F.SilkS labeling](https://github.com/domesticmouse/konstruct-8-modules/issues/69), and [Lock power rail budget, RH-5001 test-point manifest, and verification criteria](https://github.com/domesticmouse/konstruct-8-modules/issues/70).

| Item / Discrepancy | Source Observation (`EDUDRSQ3.sch` v3.0) | Locked Disposition |
| --- | --- | --- |
| **`LFO 2` schematic label typos (`R5`, `XS8`)** | In the `LFO 2` block, `R5` is printed `LFO1 DEPTH` and `XS8` is printed `LFO1 OUT`. | **Fix labels**: `R5` = **`LFO2 DEPTH`**, `XS8` = **`LFO2 OUT`**. |
| **Floating CMOS input on unused `DA4B` (`CD4520BE`)** | `DA4B.CLK` (`pin 9`) and `DA4B.RES` (`pin 15`) tie to `GND`, while `DA4B.EN` (`pin 10`) is left floating (`NC`). | **Cascade `DA4A.Q3` → `DA4B.EN` (`DA4B.CLK = GND`)**: Eliminates the floating CMOS input, exposes `/16` **`BAR OUT`** (`DA4A.Q3`, 1-bar) on a new panel jack (`XS16`), exposes `/32` (`DA4B.Q0`, 2-bar) and `/64` (`DA4B.Q1`, 4-bar) on rear `B.Cu` test points (`TP_DIV32`, `TP_DIV64`), and leaves `DA4B.Q2`/`Q3` `NC`. |
| **Critical DPDT `ON-ON-ON` `LENGTH` (`SW5`–`SW8`) jumper bug** | `SW5`–`SW8` use a `.1↔.5` jumper while `SW14`–`SW15` use `.3↔.5`. Dailywell `2MD6` (`Tayda A-7695`) is **Type 1** (Center = `2-3, 5-4`), making `STEP12` (`.6`) **completely unreachable** with `.1↔.5` (rotating 180° preserves the `2-3/5-4` diagonal). | **Standardize all 6 DPDT switches on Dailywell `2MD6` Type 1 with `.3↔.5` jumper**: Wire `SW5`–`SW8` as `.2 = T*_FB_RAW`, `.1 = T*_STEP7` (**DOWN**), **`.3↔.5` = `T*_LEN_LINK`**, `.4 = T*_STEP12` (**MID**), `.6 = T*_STEP16` (**UP**). `SW14`–`SW15` keep `.3↔.5` (`UP = 1/4`, `MID = 1/2`, `DOWN = OFF`). |
| **`SW9` (`MODE`) 4-pin `KS01-BV` & floating `CLEAR_MODE`** | `SW9` is a 4-pin `KS01-BV` pushbutton (`1–2` = `+12V`, `3–4` = `CLEAR_MODE`) with `C31` (`100nF`) to `GND` and no explicit pulldown resistor on `CLEAR_MODE`. | **Replace `SW9` with Cherry MX / Gateron switch on bare THT riser** (`SW9.1 = +12V`, `SW9.2 = CLEAR_MODE`, red opaque DSA keycap) and **add a dedicated `100k` pulldown to `GND` on `CLEAR_MODE`** so `C31` discharges cleanly when `MODE` is released. |
| **Switch debounce cap discharge surges (`C27`–`C31`)** | `SW9`–`SW13` connect `+12V` directly into `100nF` caps `C27`–`C31` with zero series current limiting. | **Add `5× 100Ω` (`0603` Basic) surge-limiting resistors** in series with `SW9`–`SW13` / `C27`–`C31`. |
| **LFO hard-sync `VT7`/`VT17` reverse-`V_EBO` stress** | `C7`/`C25` (`100nF`) drive `VT7`/`VT17` bases with negative pulses on falling sync edges without base-emitter reverse clamping. | **Add `2× 1N4148W` reverse-`V_EBO` clamp diodes** (anode `GND`, cathode base) on `VT7` and `VT17`. |
| **LFO sync pulldown resistors (`R100`, `R101` = `2.2M`)** | `2.2M` is non-Basic / non-standard relative to the Konstruct-8 `0603` Basic catalog. | **Change `R100`/`R101` from `2.2M` to `1M`** (`0603` Basic `C22935`, `τ = 100 ms`). |
| **Output jack series resistors (`470Ω`)** | All `12` stock output jacks use `470Ω` series resistors. | **Upgrade all `14×` output jack series resistors** (`CLOCK`, `EIGHTH`, `QUARTER`, `BAR`, `GATE 1–4`, `CV 1–4`, `LFO 1–2`) to **`1k`** (`0603` Basic) per `shared-module-standards.md` §5.1. |
| **Unprotected `CLOCK IN` (`XS1`)** | `XS1.T` feeds `R22` (`10k`) → `DA2B.5` with no input clamp or pulldown when unpatched/floating. | **Add `BAT54S` dual-rail clamp (`+12V`/`GND`) + `100k` pulldown to `GND`** on `CLOCK IN` (`XS1.T`) ahead of `R22` (`10k`). |
| **Bulk electrolytic voltage rating (`C4`, `C5` = `47µF / 16V`)** | `16V` rating leaves minimal margin on `±12V` rails. | **Upgrade `C4`, `C5` to `47µF / 35V`** manual THT radial (`Tayda A-6764`, `5 × 11 mm`, `2.0 mm` pitch, `~3×` derating) on `B.Cu` per `shared-module-standards.md` §4. |
| **Skipped designators (`VD21`–`VD109`), `X1`/`X2` pads, random power-up state** | `VD21`–`VD109` unused; `VD110`–`VD113` are in-button LEDs; `X1`/`X2` are grounded chassis pads; CMOS shift registers power up in random states. | **Retain `VD110`–`VD113`** for **Reference schematic** traceability; **retire `X1`/`X2`** (replaced by solid grounded `F.Cu`/`B.Cu` planes and `4× M3` riser spacers); document random power-up state as expected (clear via `MODE`+`TRIG`). |
| **Domain terminology (`Voice 1–4` → `Track 1–4`)** | **Reference schematic** names shift-register lanes `Voice 1`–`Voice 4` (`V1_*`–`V4_*`). | **Use `Track 1`–`Track 4` (`T1_*`–`T4_*`)** throughout spec, SKiDL nets, riser header, and silkscreen per [`GLOSSARY.md`](../../GLOSSARY.md). |

---

## Circuit Improvements

All improvements remain strictly within the pure CMOS/analog preservation envelope—preserving the **Reference schematic**'s clock oscillator, 4-**Track** 16-bit shift-register step entry/clear behavior, 50%-duty clock-ANDed `GATE OUT`, 4-bit binary-weighted stepped `CV OUT`, and dual clock-syncable triangle LFOs.

1. **Standardized `±12V` Power Entry (`J_PWR` / `XP1`)**:
   - Shrouded, keyed `2×5` (`2.54 mm`) `B.Cu` IDC header with mandatory `B.SilkS` **`-12V` / `RED STRIPE`** keepout strip (`0.8 mm` bar).
   - Reverse-polarity protection via `2× B5819W` (`SOD-123`, Basic `C8598`, `VD4`/`VD5`), followed by `2× 10Ω` (`1206`, `0.25W`, Basic `C17903`, `R19`/`R20`), `2× 47µF / 35V` THT bulk electrolytics (`Tayda A-6764`, `C4`/`C5`), `2× 100nF` entry bypass (`C8`/`C9`), and local `100nF` decoupling on every IC (`4× TL074H` dual-rail pairs = `8×`, `1× CD4520BM` = `1×`, `8× CD4015BM` = `8×`; `19×` power ceramics total + `7×` sync/debounce `100nF` = `26×` `100nF` `0603` total).
2. **Cascaded `DA4B` (`CD4520BM`) Clock Divider & `BAR OUT`**:
   - Wire `DA4A.Q3` (`/16`, 1-bar / whole note) into `DA4B.EN` (`pin 10`, falling-edge clock) with `DA4B.CLK` (`pin 9`) tied to `GND`.
   - Route `DA4A.Q3` (`/16`) through unity buffer `DA5D` and `1k` series resistor to new front-panel jack **`BAR OUT` (`XS16`)**.
   - Route `DA4B.Q0` (`/32`, 2-bar) to rear `B.Cu` test point **`TP_DIV32`** and `DA4B.Q1` (`/64`, 4-bar) to **`TP_DIV64`**; leave `DA4B.Q2`/`Q3` `NC`.
   - Keep `LFO1/2 SYNC` (`SW14`/`SW15`) unchanged at `QUARTER` (`/4`) / `HALF` (`/8`) / `OFF` (`NC`).
3. **Divider-Only Rising-Edge `RESET IN` (`XS15`)**:
   - Standalone 3.5 mm input jack (`XS15`, `TN = GND`; no manual reset button and no `CLOCK IN` normalling interaction).
   - Input conditioning: `100k` pulldown to `GND` → `10nF` (`0603` X7R `C57112`) / `100k` (`τ = 1 ms`) rising-edge differentiator + `BAT54S` (`C7420333`) dual-rail clamp (`+12V`/`GND`) → 2-BJT (`MMBT3904` + `MMBT3906`) level shifter (`~1.5V–2.0V` threshold → crisp `0V/+12V` `DIV_RESET` pulse, `0 mA` idle draw, `$0` extra JLCPCB feeder fees).
   - Drives **`DA4A.RES` (`pin 7`) + `DA4B.RES` (`pin 15`) only** — never `DD1`–`DD8` — preserving all programmed **Track** shift-register patterns while realigning `EIGHTH`, `QUARTER`, `HALF`, `BAR`, and `LFO SYNC` to beat 1.
4. **Quad `TL074H` Op-Amp Scaling (`4× TL074H` — Zero Unused Sections)**:
   - **`DA1` (`TL074H`)**: Unchanged — `DA1C`/`DA1D` (`LFO 1` triangle core) and `DA1B`/`DA1A` (`LFO 2` triangle core).
   - **`DA2` (`TL072` → `TL074H`)**: `DA2A` (internal clock relaxation oscillator), `DA2B` (`+2.55V` clock comparator), plus spare sections **`DA2C` (`LFO1 OUT` unity buffer)** and **`DA2D` (`LFO2 OUT` unity buffer)** replacing discrete NPN emitter followers `VT11` and `VT25` (eliminates `~0.65V` `V_BE` deadzone, adds active push-pull drive and op-amp short-circuit protection).
   - **`DA3` (`TL074H`)**: Unchanged — `DA3A`–`DA3D` unity-gain `GATE OUT` buffers for **Tracks 1–4**.
   - **`DA5` (new 4th `TL074H`, `$0` extra Extended feeder fee, `+~3.8 mA` quiescent)**: Unity-gain buffers for all four clock/divider outputs — **`DA5A` (`CLOCK OUT`)**, **`DA5B` (`EIGHTH OUT`)**, **`DA5C` (`QUARTER OUT`)**, and **`DA5D` (`BAR OUT`)** — completely isolating the internal `SIXTEENTH`/`EIGHTH`/`QUARTER`/`HALF` CMOS buses from external shorts or heavy passive mults.
   - Retain the four `CV OUT` NPN emitter followers (`VT12`, `VT13`, `VT26`, `VT27`) intact.
5. **Electrical Hardening**:
   - `1N4148W` reverse-`V_EBO` base clamps on `VT7`/`VT17` (anode `GND`, cathode base).
   - All `14×` output jack series resistors upgraded from `470Ω` to **`1k`**.
   - `R100`/`R101` LFO sync differentiator pulldowns standardized from `2.2M` to **`1M`**.
   - `CLOCK IN` (`XS1`) protected by `BAT54S` (`+12V`/`GND`) + `100k` pulldown ahead of `R22` (`10k`).
   - Dedicated `100k` pulldown on `CLEAR_MODE` (`SW9` bus).
   - `5× 100Ω` surge-limiting resistors in series with `SW9`–`SW13` debounce caps (`C27`–`C31`).
6. **Bare 2-Layer THT Cherry MX Riser Daughterboard (`Z = 5.50 mm`)**:
   - `1.6 mm` FR4 bare THT daughterboard (`~97.8 × 25.0 mm`, `0` SMD parts, `~$2` for 5 bare PCBs at JLCPCB) mounted `3.90 mm` above Main Board `F.Cu` (`Z = 5.50 mm` riser `F.Cu` → exact `5.00 mm` PCB-to-plate spacing behind the `Z = 10.50 mm` faceplate `B.Cu`), leaving `2.70 mm` pin clearance for Gateron `2.80 mm` pins (`2.20 mm` for Cherry `3.30 mm` pins) above bare Main `F.Cu`.
   - Mechanically supported by **`4× M3` `4.0 mm` corner spacers** (matching M3 holes on Main Board and Riser) plus faceplate snap-in retention in `14.0 × 14.0 mm` cutouts (`0.6 mm` CNC corner reliefs).
   - **Board-to-Board Interconnect**: Direct-soldered **`1×12` straight `2.54 mm` male pin header** (`2.54 mm` insulator + `1.36 mm` exposed span = `3.90 mm`, soldered permanently to Main `F.Cu` and Riser `B.Cu`, keeping Main `B.Cu` SMT 100% rear-accessible):

| Pin | Signal | Source / Destination |
| :---: | --- | --- |
| `1` | `+12V` | Common to `SW9.1`–`SW13.1` |
| `2` | `CLEAR_MODE` | `SW9.2` (`MODE` switch) |
| `3` | `T1_TRIG` | `SW10.2` (**Track 1** `TRIG`) |
| `4` | `T1_LED_A` | `VD110.A` (**Track 1** `1.8 mm` LED anode) |
| `5` | `T2_TRIG` | `SW11.2` (**Track 2** `TRIG`) |
| `6` | `T2_LED_A` | `VD111.A` (**Track 2** `1.8 mm` LED anode) |
| `7` | `T3_TRIG` | `SW12.2` (**Track 3** `TRIG`) |
| `8` | `T3_LED_A` | `VD112.A` (**Track 3** `1.8 mm` LED anode) |
| `9` | `T4_TRIG` | `SW13.2` (**Track 4** `TRIG`) |
| `10` | `T4_LED_A` | `VD113.A` (**Track 4** `1.8 mm` LED anode) |
| `11` | `GND` | Common to `VD110.K`–`VD113.K` |
| `12` | `GND` | Redundant ground return |

---

## Component & SMD Strategy

### Main Board (`B.Cu`) SMT BOM & Manual THT Exceptions

Locked at strictly **3 JLCPCB Extended part types (`$9.00` total feeder fees)** for single-sided `B.Cu` JLCPCB Economic PCBA:

| Category | Qty | Locked Part | LCSC / Tayda | Package | JLCPCB Class | Feeder Fee |
| --- | :---: | --- | --- | --- | --- | ---: |
| Shift Register (`DD1`–`DD8`) | `8×` | TI `CD4015BM96` *(fallback: Nexperia `HEF4015BT,653` `C79999`)* | `C2870719` | `SOIC-16` | **Extended** | `$3.00` |
| Binary Counter (`DA4`) | `1×` | TI `CD4520BM96` | `C2653014` | `SOIC-16` | **Extended** | `$3.00` |
| Quad Op-Amp (`DA1`, `DA2`, `DA3`, `DA5`) | `4×` | TI `TL074HIDR` *(fallback: TI `TL074CDR` `C12594`)* | `C2878713` | `SOIC-14` | **Extended** | `$3.00` |
| NPN BJT (`VT*` + `RESET IN` level shifter) | `19×` | JSCJ `MMBT3904` | `C20526` | `SOT-23` | **Basic** | `$0.00` |
| PNP BJT (`VT*` + `RESET IN` level shifter) | `10×` | R+O `MMBT3906` | `C7420354` | `SOT-23` | **Preferred Ext.** | `$0.00` |
| Input Clamps (`CLOCK IN`, `RESET IN`) | `2×` | R+O `BAT54S` *(fallback: onsemi `BAT54SLT1G` `C19726`)* | `C7420333` | `SOT-23` | **Preferred Ext.** | `$0.00` |
| Signal & Power Diodes | `17×` / `2×` | `1N4148WS` / `B5819W` | `C2128` / `C8598` | `SOD-323` / `SOD-123` | **Basic** | `$0.00` |
| `0603` `1%` Resistors (incl. `4×` `20k` DAC, `1M` sync, `100Ω` surge) | all | UNI-ROYAL `0603WAF*` (`20k` = `C4184`, `1M` = `C22935`) | Basic catalog | `0603` | **Basic** | `$0.00` |
| `1206` Rail Series Resistors (`R19`, `R20`) | `2×` | UNI-ROYAL `10Ω 0.25W` | `C17903` | `1206` | **Basic** | `$0.00` |
| `10nF` (`RESET IN` differentiator) | `1×` | FH `0603B103K500NT` (`50V` X7R) | `C57112` | `0603` | **Basic** | `$0.00` |
| `100nF` Decoupling, Sync & Debounce | `26×` | YAGEO `CC0603KRX7R9BB104` (`50V` X7R) | `C14663` | `0603` | **Basic** | `$0.00` |
| `1µF` Clock / LFO (`C1`, `C6`, `C11`, `C24`, `C26`) | `5×` | Samsung `CL31B105KBHNNNE` (`50V` X7R) | `C1848` | `1206` | **Basic** | `$0.00` |
| `47µF / 35V` Rail Bulk (`C4`, `C5`) | `2×` | AISHI `EWH1VM470D11OT` (`c_elec_47u_35v`) | `Tayda A-6764` | `THT D5×11` | **Manual THT** | `$0.00` |

- **Analog-Sensitive Dielectric Rationale (`1µF` `1206` X7R)**: Standardizing all `5× 1µF` sites (`C1` clock osc, `C6`/`C24` LFO integrators, `C11`/`C26` LFO DC restorers) on `1206` `50V` X7R (`C1848`, Basic) exhibits only `~1–3%` DC-bias capacitance drop at `±5.6V`, imperceptible on modulation LFOs while eliminating manual `B.Cu` THT film caps.
- **Exact `20k` DAC Resistors**: Retain exact `20k` (`0603` Basic `C4184`) in the `10k`/`20k`/`39k`/`82k` 4-bit weighted DACs (no `22k` consolidation).
- **SKiDL `shared/circuits/parts.py` Additions Required**: Add `u_cd4015bm`, `u_cd4520bm`, `q_mmbt3904`, `q_mmbt3906`, `R_0603_CATALOG["20k"]` (`C4184`), `C_0603_X7R_CATALOG["10nF"]` (`C57112`), `C_1206_X7R_CATALOG["1uF"]` (`C1848`), and Preferred Extended `BAT54S` (`C7420333`).

### Main Board `F.Cu` Panel Hardware (Manual THT — Excluded from SMD CPL)

- **Potentiometers (`5×`, `pot_9mm`)**: Alpha `RD901F-40-15R1-*` (`Eurorack_Custom:Potentiometer_Alpha_RD901F-40-00D_Single_Vertical_CircularHoles_MP`, `7.2 mm` PTH GND drill, `11.0 mm` keepout): `2× B1M` (`Tayda A-1882`, `R1`/`R2`), `1× B250k` (`Tayda A-1843`, `R3`), `2× B100k` (`Tayda A-1848`, `R4`/`R5`).
- **3.5 mm Mono Switched Jacks (`16×`)**: QingPu `WQP-WQP518MA` (`WQP-PJ398SM`, `Tayda A-7896` + nuts `A-7899`/`A-7900`, `Connector_Audio:Jack_3.5mm_QingPu_WQP-PJ398SM_Vertical_CircularHoles`, `(0.00, +6.48 mm)` bushing offset, `6.2 mm` PTH GND drill, `9.5 mm` keepout).
- **SPDT `ON-ON` Toggles (`4×`, `SW1`–`SW4`)**: Dailywell `2MS1T1B1M2QES` (`Tayda A-6087`, `10-48` bushing, `Eurorack_Custom:SW_Toggle_SPDT_Dailywell_2MS1`, `5.2 mm` PTH GND drill, `8.2 mm` keepout).
- **DPDT `ON-ON-ON` Toggles (`6×`, `SW5`–`SW8`, `SW14`–`SW15`)**: Dailywell **`2MD6-T1-B1-M2-Q-E-S`** Type 1 (`Tayda A-7695`, identical `10-48` `B1` bushing & `T1` lever to `A-6087`, `5.2 mm` PTH GND drill, `8.2 mm` keepout; create matching `Eurorack_Custom:SW_Toggle_DPDT_Dailywell_2MD6` footprint).
- **`3 mm` Panel LEDs (`3×`, `VD1`–`VD3`)**: `Tayda A-261` (`3 mm` diffused red, `LED_THT:LED_D3.0mm`, `3.2 mm` NPTH drill, `4.0 mm` keepout; bezel-free proud PCB mount restrained by rear LED flange).
- **Power Header (`J_PWR` / `XP1`)**: `2×5` `2.54 mm` shrouded IDC box header (`Tayda A-2939`, `B.Cu`).

### Cherry MX Riser Daughterboard BOM (Manual THT — Zero SMD Parts)

- **Switches (`5×`, `SW9`–`SW13`)**: **Gateron Milky Yellow Pro** (`Tayda A-8765`, `KS-3Y10B050NW-D11`, 5-pin PCB/Plate Linear `50 gf`, factory-lubed, milky translucent housing for even LED diffusion); genuine-Cherry drop-in alt: **Cherry `MX2A-L1NW`** (`Mouser 540-MX2A-L1NW`, 5-pin Red Linear `45 cN`).
- **Keycaps (`5×`, DSA profile)**: `4×` **Adafruit `4956`** Translucent White/Frosted DSA (`DigiKey 4956-ND` / `Mouser 485-4956`) for `SW10`–`SW13` (`TRIG`); `1×` **Adafruit `5011`** Red Opaque DSA (`DigiKey 1528-5011-ND` / `Mouser 485-5011`) for `SW9` (`MODE`).
- **`1.8 mm` Red LEDs (`4×`, `VD110`–`VD113`)**: **SunLED `XLMDK61D`** (`DigiKey XLMDK61D`, `1.8 mm` round red diffused, `630 nm`, `Vf ≈ 1.95V`, `2.54 mm` pitch; second-source alt: **Bivar `1.8RD`**, `DigiKey 1.8RD-ND` / `Mouser 749-1.8RD`).
- **KiCad Footprints**: Custom **`Eurorack_Custom:SW_Cherry_MX_1.00u_PCB_LED`** for `SW10`–`SW13` (adds `Ø1.00 mm` PTH LED pads at `(-1.27, +5.08 mm)` and `(+1.27, +5.08 mm)` from switch center, north-facing — DSA caps have zero north-facing skirt interference); stock `Button_Switch_Keyboard:SW_Cherry_MX_1.00u_PCB` for `SW9` (`MODE`, no LED).
- **Interconnect & Hardware**: `1×` `1×12` straight `2.54 mm` male pin header (direct-soldered across `3.90 mm` gap) + `4× M3` `4.0 mm` corner spacers.

### Rear `B.Cu` `RH-5001` Test-Point Manifest (13 Loops, `LCSC C5199801`, `DNP`)

Mounted on Main Board `B.Cu` (`TestPoint:TestPoint_Keystone_5000-5004_Miniature`, `1.0 mm` PTH drill, `2.0 mm` pad, clear of all `F.Cu` panel controls and excluded from the SMD CPL), with dual ground loops (`TP_GND_L` / `TP_GND_R`) on opposite sides of the `170.38 mm` board:

| Ref | `B.SilkS` Label | Net / Source | Purpose |
| --- | --- | --- | --- |
| `TP_P12` | `+12V` | `+12V` post-filter rail | Mandatory rail check (`~+11.3V`) |
| `TP_N12` | `-12V` | `-12V` post-filter rail | Mandatory rail check (`~-11.4V`) |
| `TP_GND_L` | `GND` | `GND` (left clock/LFO/power half) | Left-side scope ground-clip loop |
| `TP_GND_R` | `GND` | `GND` (right **Track**/divider half) | Right-side scope ground-clip loop |
| `TP1` | `CLK_OSC` | `CLK_OSC_OUT` (`DA2A.1`) | Reference `TP1` (`C`): internal clock `±11V` square |
| `TP2` | `LFO1_TRI` | `LFO1_TRI` (`DA1D.14`) | Reference `TP2` (`A`): LFO 1 `±6V` triangle core |
| `TP3` | `LFO2_TRI` | `LFO2_TRI` (`DA1A.1`) | Reference `TP3` (`B`): LFO 2 `±6V` triangle core |
| `TP_CLK16` | `CLK16` | `SIXTEENTH` (`VT8.E`/`VT9.E`) | Master `0V/+12V` clock bus pre-`DA5A` |
| `TP_HALF` | `HALF` | `HALF` (`DA4A.Q2`, `/8`) | Divider `/8` bus feeding `LFO1/2 SYNC` (no panel jack) |
| `TP_DIV32` | `/32` | `DA4B.Q0` (`/32`, 2-bar) | Option 3 extended divider tap |
| `TP_DIV64` | `/64` | `DA4B.Q1` (`/64`, 4-bar) | Option 3 extended divider tap |
| `TP_RESET` | `DIV_RST` | `DIV_RESET` (`DA4A/B.RES`) | Option 3 `RESET IN` `0V/+12V` rising-edge pulse |
| `TP_CLEAR` | `CLEAR` | `CLEAR_MODE` (`SW9` bus) | Global clear bus (`+12V` held / `0V` via `100k` pulldown) |

*(High-impedance nodes — `CLK_OSC_INV`, LFO integrator summing nodes, `VT7`/`VT17` bases, shift-register `DATA_A`, and pre-buffer DAC summing nodes — remain deliberately unprobed.)*

---

## Control Surface & I/O

### Panel Manifest (39 Elements)

| Ref | Panel Label | Hardware | Taper / Type | Normalling / Function |
| --- | --- | --- | --- | --- |
| `XS1` | `CLK IN` | `WQP-PJ398SM` jack | Mono Input | External clock input (`BAT54S` + `100k`); `TN` normalled to internal clock `DA2A.1` via `R18` (`1k`) |
| `XS15` | `RST IN` | `WQP-PJ398SM` jack | Mono Input | Divider-only rising-edge reset (`DA4A/B.RES`, preserves **Track** patterns); `TN = GND` |
| `XS9` | `CLK` | `WQP-PJ398SM` jack | Mono Output | Buffered `1/16` master clock (`0V/+12V`, `DA5A` + `1k`); `TN = NC` |
| `XS2` | `1/8` | `WQP-PJ398SM` jack | Mono Output | Buffered `/2` eighth-note clock (`0V/+12V`, `DA5B` + `1k`); `TN = NC` |
| `XS10` | `1/4` | `WQP-PJ398SM` jack | Mono Output | Buffered `/4` quarter-note clock (`0V/+12V`, `DA5C` + `1k`); `TN = NC` |
| `XS16` | `BAR` | `WQP-PJ398SM` jack | Mono Output | Buffered `/16` 1-bar clock (`0V/+12V`, `DA5D` + `1k`); `TN = NC` |
| `XS7` | `LFO 1` | `WQP-PJ398SM` jack | Mono Output | Buffered unipolar `~0V..+11V` triangle LFO 1 (`DA2C` + `1k`); `TN = NC` |
| `XS8` | `LFO 2` | `WQP-PJ398SM` jack | Mono Output | Buffered unipolar `~0V..+11V` triangle LFO 2 (`DA2D` + `1k`); `TN = NC` |
| `XS3`–`XS6` | `GATE 1–4` | `4× WQP-PJ398SM` | Mono Output | **Tracks 1–4** clock-ANDed 50%-duty `0V/+12V` gates (`DA3A`–`DA3D` + `1k`); `TN = NC` |
| `XS11`–`XS14` | `CV 1–4` | `4× WQP-PJ398SM` | Mono Output | **Tracks 1–4** 4-bit stepped CV (`~0V..+8V`, 16 levels, `VT12/26/13/27` + `1k`); `TN = NC` |
| `R3` | `TEMPO` | Alpha `RD901F` pot | `B250k` | Internal clock relaxation oscillator rate (CW = faster) |
| `R1` / `R2` | `LFO 1/2 FREQ` | `2×` Alpha `RD901F` | `B1M` | LFO 1 & LFO 2 integrator rate (CW = faster) |
| `R4` / `R5` | `LFO 1/2 DEPTH` | `2×` Alpha `RD901F` | `B100k` | LFO 1 & LFO 2 output amplitude attenuators |
| `SW14` / `SW15` | `LFO 1/2 SYNC` | `2×` Dailywell `2MD6` | DPDT `ON-ON-ON` | Hard-reset source: **UP = `1/4`** (`QUARTER`) · **MID = `1/2`** (`HALF`) · **DOWN = `OFF`** (`NC`) |
| `SW5`–`SW8` | `LENGTH 1–4` | `4×` Dailywell `2MD6` | DPDT `ON-ON-ON` | **Tracks 1–4** loop length (Type 1 `.3↔.5`): **UP = `16`** · **MID = `12`** · **DOWN = `7`** |
| `SW1`–`SW4` | `HALF 1–4` | `4×` Dailywell `2MS1` | SPDT `ON-ON` | **Tracks 1–4** clock rate: **UP = `1/2`** (8th-note half-time) · **DOWN = `1/1`** (16th-note normal) |
| `SW9` | `MODE` / `CLEAR` | Gateron / Cherry MX | SPST Mom. (Riser) | Red opaque DSA cap; hold with any `TRIG` key to clear steps |
| `SW10`–`SW13` | `T1`–`T4` `TRIG` | `4×` Gateron / Cherry MX | SPST Mom. (Riser) | Frosted DSA caps; live step entry (or clear when `MODE` held); house `VD110`–`VD113` |
| `VD110`–`VD113` | *(in-key)* | `4×` `1.8 mm` red LED | North-facing (Riser) | **Tracks 1–4** live gate illumination inside `SW10`–`SW13` |
| `VD3` | `CLK` LED | `3 mm` red LED (`A-261`) | Unipolar (`F.Cu`) | Quarter-note tempo blink (`QUARTER` via `VT16` + `4.7k`) |
| `VD1` / `VD2` | `LFO 1/2` LED | `2×` `3 mm` red LED (`A-261`) | Unipolar (`F.Cu`) | LFO 1 & LFO 2 amplitude indicators (`DA2C`/`DA2D` + `4.7k`) |

### 34 HP Layout D Ergonomics (`172.38 × 128.50 mm` Panel; `170.38 × 108.00 mm` Main PCB)

- **Top `2 × 8` Patchbay (`panel_y ≈ 25.5 mm` & `39.5 mm`)**:
  - **Left Clock / Divider (`2 × 3`, `X ≈ 12.0, 26.5, 41.0 mm`)**: Row 1 = `CLK IN` (`XS1`), `RST IN` (`XS15`), `CLK` (`XS9`); Row 2 = `1/8` (`XS2`), `1/4` (`XS10`), `BAR` (`XS16`).
  - **Mid-Left Dual LFO (`2 × 1`, `X ≈ 61.2 mm`)**: Row 1 = `LFO 1` (`XS7`); Row 2 = `LFO 2` (`XS8`).
  - **Right Tracks 1–4 (`2 × 4`, `X ≈ 100.2, 119.4, 138.6, 157.8 mm`, `19.2 mm` pitch)**: Row 1 = `GATE 1–4` (`XS3`–`XS6`); Row 2 = `CV 1–4` (`XS11`–`XS14`).
- **Left Half — Knobs & Modulation (`X ≈ 4..67 mm`, `Y ≈ 51..117.5 mm`)**:
  - **Clock sub-zone**: `TEMPO` pot (`R3`, `B250k`) + `CLK` `3 mm` LED (`VD3`).
  - **Dual LFO sub-zone**: Stacked `LFO 1` (upper, `Y ≈ 88.5 mm`) & `LFO 2` (lower, `Y ≈ 108.5 mm`, `20.0 mm` vertical pot pitch), each with `FREQ` (`R1`/`R2`), `DEPTH` (`R4`/`R5`), `SYNC` toggle (`SW14`/`SW15`), and `3 mm` LED (`VD1`/`VD2`).
- **Right Half — 4-Track Drum Matrix (`X ≈ 70..168.4 mm`, `Y ≈ 51..117.5 mm`)**:
  - `4` straight vertical **Track** columns (`19.2 mm` pitch) aligned directly under `GATE 1–4` / `CV 1–4`:
    - `LENGTH 1–4` (`SW5`–`SW8`, `Y ≈ 61.5 mm`)
    - `HALF 1–4` (`SW1`–`SW4`, `Y ≈ 79.0 mm`)
    - **Bottom-Edge 5-Key Cherry MX Riser (`Y ≈ 104.2 mm`)**: `SW9` (`MODE`/`CLEAR`, red opaque DSA cap, `X ≈ 81.0 mm`) + `SW10`–`SW13` (`T1`–`T4` `TRIG`, frosted DSA caps + north-facing `1.8 mm` LEDs `VD110`–`VD113`, `X ≈ 100.2, 119.4, 138.6, 157.8 mm`).
  - **Riser PCB Envelope**: `~97.8 × 25.0 mm` (`X = 70.5..168.3 mm`, `Y = 91.5..116.5 mm`, clear of `108.00 mm` Main PCB bottom edge at `Y = 118.25 mm`), with `4× M3` `4.0 mm` corner spacers and the horizontal `1×12` `2.54 mm` header along its upper/lower keepout band clear of MX contact & north-facing LED pads.

### Panel Fabrication, Brutalist Baseline & Mandatory Markings

- **Aesthetic & Finish**: `eurorack-brutalist-panel` — **`1.6 mm` Matte Black FR4**, **ENIG gold** `F.Mask` accents (`>= 0.60 mm` edge pullback, `>= 0.20 mm` `F.SilkS` clearance), **White `F.SilkS`** (`DIN Condensed Bold` / `DIN Alternate Bold` / `Menlo Bold`), **`SEQUENCER`** title slab, `DM // R1.0` footer, inverted knocked-out white output pills vs. plain white input labels, octagonal gold `3 mm` LED bezels, `11`-tick `300°` radial pot scales, and MX keycap legends placed cleanly above the `18.6 mm` DSA keycap envelope.
- **Faceplate Cutouts**: `5× 14.0 × 14.0 mm` Cherry MX snap-in cutouts with **`0.6 mm` CNC corner reliefs**; `16× 6.2 mm` PTH GND jack holes; `5× 7.2 mm` PTH GND pot holes; `10× 5.2 mm` PTH GND toggle holes; `3× 3.2 mm` NPTH bezel-free LED holes; Doepfer A-100 `5.50 × 3.20 mm` NPTH M3 mounting slots at `Y = 3.00 / 125.50 mm`.
- **Mandatory Markings on Mainboard (`F.SilkS`) and Faceplate (`B.SilkS`)** (never on faceplate front):
  - Mirrored `SEQUENCER v1.0 // 34 HP` (panel `B.SilkS`) / `Sequencer v1.0` (mainboard `F.SilkS`).
  - `github.com/domesticmouse/konstruct-8-modules`.
  - `5.0 × 5.0 mm` solid white JLCPCB QR square (with copper/via/track keepout beneath).
- **Brutalist Visual Exploration Follow-Up**: Deeper visual motif and framing polish is tracked separately in [Explore Brutalist front-panel visual design and artwork for 34 HP Sequencer](https://github.com/domesticmouse/konstruct-8-modules/issues/71).

---

## Power & Rail Estimates

### Rail Current Budget (`TL074H` Primary)

| Rail | Breakdown | Typical | Worst-Case Operating | Recommended PSU Budget |
| --- | --- | :---: | :---: | :---: |
| **`+12V`** | `4× TL074H` (`15.0 mA` typ / `18.0 mA` max) + `8× CD4015BM` & `1× CD4520BM` + 4× weighted DACs (`~2.0–3.5 mA`) + 7 LEDs @ `4.7k` (`~6 mA` typ / `14 mA` all-ON) + 29 BJTs & `100k`/`10k` external loads (`~5–15 mA`) | `~28 mA` | `~50 mA` | **`65 mA`** *(footnote: `80 mA` if `TL074CDR` fallback is stuffed)* |
| **`-12V`** | `4× TL074H` (`15.0 mA` typ / `18.0 mA` max) + `DA2B` negative half-cycle into `R30`/`R31` `2k` (`~5.3 mA` avg / `10.6 mA` peak) + `DA1`/`DA2A` swings (`~1.5 mA`) | `~22 mA` | `~32 mA` | **`45 mA`** *(footnote: `60 mA` if `TL074CDR` fallback is stuffed)* |

- **Internal Rail Voltages & `10Ω` (`1206`, `0.25W`) Headroom**: Through `B5819W` Schottky diodes + `10Ω` (`1206`, `0.25W`, `C17903`) series resistors, internal rails sit at **`~+11.3V / -11.4V`** typical. At `50 mA` worst-case, `+12V` `R19` dissipates **`25 mW`** (`10%` of `0.25W`, `0.50V` drop); even with multiple dead-shorted outputs (`~85 mA`), dissipation stays at **`~72 mW`** (`29%` of rating).

---

## Verification Criteria

- **Pre-Fab Breadboarding**: **Optional** (not a hard pre-fab gate; optional quick SPICE or breadboard check on the `RESET IN` 2-BJT threshold if desired).

### Automated Pre-Fab Gates (Required Before Ordering)

1. **SKiDL & Schematic**: `ERC()` returns `0` errors; `.kicad_sch` (`flatness=0.0, auto_stub=True`, `.stub=True` on `-12V`) passes `kicad-cli sch erc` with `0` errors and zero `PWR_FLAG` leaks in `.net` or BOM XML.
2. **Main Board PCB & Silkscreen**: `kicad-cli pcb drc --severity-all --refill-zones` returns `0` errors and `0` unconnected items; `analyze_pcb.py` clean; `silk_annotator.py --inspect` reports `0` overlaps/tether drift; `-12V / RED STRIPE`, `5.0 × 5.0 mm` QR square, and GitHub URL verified on 3D mm-ruler renders.
3. **Cherry MX Riser PCB**: DRC returns `0` errors; `1×12` `2.54 mm` header pin-order parity (`+12V`, `CLEAR_MODE`, `T1..T4_TRIG`, `T1..T4_LED_A`, `2× GND`), `4× M3` mounting holes, `19.2 mm` switch pitch, and north-facing `1.8 mm` LED polarity verified 1:1 against Main Board mating coordinates.
4. **BOM / CPL & Gerbers**: Single-sided `B.Cu` SMD CPL contains **only** Main Board SMT parts with strictly **3 Extended ICs** (`C2870719`, `C2653014`, `C2878713`, `$9.00` total feeder fees); all THT parts (`J_PWR`, `47µF` caps, pots, jacks, toggles, `3 mm` LEDs, `1×12` header, and all `13×` `RH-5001` test points) excluded from SMD CPL; `analyze_gerbers.py` clean across Main Board, Riser PCB, and Front Panel.
5. **34 HP Brutalist Front Panel**: Panel DRC returns `0` errors; `40 px/mm` `F.SilkS`/`F.Mask` clearance audit passes; `5× 14.0 × 14.0 mm` cutouts with `0.6 mm` CNC corner reliefs verified; `B.SilkS` metadata/URL/QR verified on 3D renders.
6. **Code Quality**: `ruff check` and `ruff format --check` pass on all Python files.

### PCB Bench Bring-Up Checks

1. **Mechanical Dry-Fit (Pre-Solder)**: Confirm `10.50 mm` Main Board standoff, `5.50 mm` riser `F.Cu` (`3.90 mm` gap, `4× M3` `4.0 mm` spacers), clean snap-in of all `5` Cherry MX switches into `14.0 × 14.0 mm` cutouts with zero keycap binding, and proud bezel-free fit of `3× 3 mm` LEDs.
2. **Power & Thermal**: Verify `~+11.3V / -11.4V` at `TP_P12` / `TP_N12` (referenced to `TP_GND_L`/`TP_GND_R`), idle draw `~28 mA` (`+12V`) / `~22 mA` (`-12V`), and zero abnormal heating on `10Ω` rail resistors.
3. **Clock, Divider & `RESET IN`**: Verify `TP1` (`±11V` clock + `TEMPO` sweep), `TP_CLK16` (`0V/+12V`), `TP_HALF`, `TP_DIV32`, `TP_DIV64`, and buffered `CLK`/`1/8`/`1/4`/`BAR` outputs; confirm `CLK IN` breaks normalling cleanly; confirm a `+5V` trigger on `RST IN` produces a `~1 ms` `0V/+12V` pulse at `TP_RESET` that realigns `DA4A`/`DA4B` to beat 1 without erasing **Track** patterns.
4. **All 4 Tracks**: Verify `TRIG` entry (`SW10`–`SW13`) and `MODE`+`TRIG` clear (`TP_CLEAR` drops cleanly to `0V` on release); confirm Type-1 `ON-ON-ON` `LENGTH` throws (`SW5`–`SW8`, `.3↔.5` jumper) cycle at **`16` (UP) / `12` (MID) / `7` (DOWN)**; confirm `HALF` (`1/2` UP / `1/1` DOWN); verify `50%`-duty `0V/+12V` `GATE 1–4` + in-button `1.8 mm` LEDs; verify monotonic 4-bit stepped `CV 1–4` (`~0V..+8V`, 16 levels) on all 4 **Tracks**.
5. **Dual LFOs & Hard Sync**: Verify `TP2`/`TP3` (`±6V` triangles), `LFO 1/2 FREQ` & `DEPTH` sweeps, unipolar `~0V..+11V` `LFO 1/2` outputs via `DA2C`/`DA2D` (zero `V_BE` deadzone), `LFO 1/2 SYNC` (`1/4` UP / `1/2` MID / `OFF` DOWN) resetting cleanly to `0V`, and `VT7`/`VT17` base clamping (`>= -0.7V`).

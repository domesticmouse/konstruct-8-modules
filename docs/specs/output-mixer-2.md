# Output Mixer 2 — Design Spec

> **Status**: Locked  
> **Terminology**: Follows [`GLOSSARY.md`](../../GLOSSARY.md) (**Mixer**, **Voice**, **Reference schematic**, **Standalone module**, **Combined unit**, **Design spec**) and [`docs/standards/shared-module-standards.md`](../standards/shared-module-standards.md).  
> **Wayfinder Ticket**: [Review improvements and lock design spec: Output Mixer 2](https://github.com/domesticmouse/konstruct-8-modules/issues/16)

---

## Summary & HP Target

The Output Mixer 2 **Standalone module** is an all-analog 3U Eurorack 4-channel summing mixer rebuilding Moritz Klein × Erica Synths `EMIXDR1.sch` (`v1.0`, `DIY EDU DRUM MIXER` / `Output Mixer 2`). It preserves the **Reference schematic**'s complete analog signal architecture—5-channel inverting main summer (`U1A`: `IN 1–4` + `RETURN FX`), pre-fader 4-channel Aux Send (`U1B` + `U1C` phase-restoring inverter → `SEND FX`), parallel `1N4148W` soft-clipping overdrive (`VD3`/`VD4` + `U1D` `7.67×` makeup + `DRIVE` `B100k` crossfader + `U2D` buffer), normalled pre-output Insert FX loop (`XS8`/`XS9`), `1.59 Hz` AC-coupled post-insert buffer (`C11`/`R30` + `U2B`), `-0.33×` dual-mono `LINE OUT` (`U2C` → `XS10`), and dedicated dual-channel `-0.33×` `PHONES OUT` (`U3` → `XS5`)—while consolidating the 2-board sandwich (`EMIXDR1M` + `EMIXDR1C`, eliminating 36 header pins) onto a single 2-layer `108.0 mm` PCB, upgrading op-amps to `2× TL074H` (`SOIC-14`) plus TI `OPA1688IDR` (`SOIC-8`, LCSC `C206212`) on a split post-Schottky headphone rail filter, repurposing unused `DA2A` (`U2A`) to drive one `3 mm` `Tayda A-1076` bipolar Red/Green `SIG` LED off `POST_INS_BUF`, adding bipolar `1k` + `BAT54S` protection on `INSERT FX IN`, and adopting the classic 5-row Moritz Klein × Erica Synths `12 HP` front-panel ergonomics using bushingless `25 mm` tall-trimmer potentiometers.

- **Target Width**: **12 HP (`60.60 mm` × `128.50 mm` 3U panel; centered `58.60 mm` × `108.00 mm` 2-layer sandwich PCB)**
- **Width Rationale**: `12 HP` matches the original Erica Synths `Output Mixer 2` panel footprint by replacing metal-bushing `RD901F` + `13–15 mm` knobs with **bushingless `25 mm` 9 mm vertical tall-trimmer potentiometers** (`Tayda RV9012NO-PA25B7.0`: `A-7784` `A100k`, `A-7791` `B100k`; `Ø6.0 mm` plastic shaft protruding `~12.9 mm` above the `12.1 mm` PCB-to-panel-front stack, no nuts or knobs). The 4-channel columns (`IN 1–4`, `IN 1–4 LVL`, `FX 1–4 SEND`) sit on **`14.50 mm` horizontal pitch** (`1.80 mm` courtyard clearance between `12.70 mm`-wide `RV09AF` footprints), Row 4 centers `PHONES OUT` (`XS5` TRS) with `D_SIG` directly above (`Y = 77.5 mm`) flanked by `FX RETURN` (`R9`) and `DRIVE` (`R10`), and the 5-jack Row 5 output/FX bay sits on **`11.50 mm` horizontal pitch** (clearing `10.0 mm`-wide `WQP-PJ366ST` TRS jack `XS10` by `1.0 mm` courtyard / `2.0 mm` body gap). Together with the four locked **Voices** (`10 + 10 + 8 + 16 = 44 HP`), the five-module standalone set sums to **`56 HP`**. *(In the `54 HP` **Combined unit**, reclaiming inter-module side margins and duplicate power headers keeps the full 73-element **Combined unit** comfortably inside `54 HP` — see `docs/specs/combined-unit.md`.)*

---

## Reference Schematic & Errata Resolution

- **Primary Sources**: [`schematics/output-mixer-2.md`](../../schematics/output-mixer-2.md), `schematics/output-mixer-2.pdf` (`EMIXDR1.sch` v1.0, 2025-10-07), `manuals/OUTPUT_MIXER2_MANUAL_v2.pdf`, and [`docs/research/output-mixer-2-schematic-audit.md`](../research/output-mixer-2-schematic-audit.md).

| Item / Discrepancy | Source Observation | Locked Disposition |
| --- | --- | --- |
| **Manual p. 40 diode refdes typos (`VD4`/`VD5`)** | Assembly Appendix calls power Schottkys `VD4` (`+12V`) and `VD5` (`-12V`). | **`EMIXDR1.sch` `VD1`/`VD2` authoritative**: `VD1` (`+12V`) and `VD2` (`-12V`) are Schottky diodes; `VD3`/`VD4` are `1N4148W` clippers; no `VD5` exists. |
| **Manual p. 40 resistor/cap refdes typos (`R34`/`R35`, `C6`/`C7`)** | Assembly Appendix pairs `C1`/`C2` with `R34`/`R35` and calls RF entry ceramics `C6`/`C7`. | **`EMIXDR1.sch` `R11`/`R12` (`10Ω`) & `C3`/`C4` (`100nF`) authoritative**: (`R34`=`100k`, `R35`=`3.3k`, `C6`/`C7` are IC decoupling). |
| **Manual p. 41 decoupling cap count (`C5–C9`, omitting `C10`)** | Assembly Appendix lists `C5–C9` and omits `C10`. | **Retain all `6×` per-IC decoupling caps (`C5–C10`, `8×` total with `C3`/`C4`)**: `C5`/`C6` at `U1`, `C7`/`C8` at `U2`, and `C9`/`C10` at `U3`. |
| **Bulk electrolytic voltage rating (`25V` vs. `16V`)** | Manual p. 3 illustration shows `47µF 25V`; `EMIXDR1.sch` and silkscreen specify `47uFx16V`. | **Upgrade to `47µF / 35V`** THT radial aluminum electrolytic (`Tayda A-6764`, `5 × 11 mm`, `2.0 mm` pitch) on both split rail branches (`C1`/`C2` and `C1B`/`C2B`) per `shared-module-standards.md` §4. |
| **Misleading BOM illustrations (`15nF` film / `TL072` art)** | Manual p. 3 draws `0,015/100` (`15nF`) next to `1µF`; p. 4 draws two 8-pin `TL072` chips next to `TL074 ×2`. | **Ignore legacy artwork**: `C11` is `1µF` THT WIMA box film (`B.Cu`); `U1` and `U2` are `TL074H` (`SOIC-14`). |
| **Stereo jack switching description (`WQP-PJ366ST` / `WQP419GR`)** | Manual p. 4 lists `Switched stereo (green) x2`; p. 49 claims pinout is *"identical to mono sockets"*. `EMIXDR1.sch` wires `T`/`R`/`S` (no `.SW`). | **Clarify non-switching TRS (`T/R/S`) & build custom footprint**: `WQP-PJ366ST` (`WQP419GR`) has a `10.0 mm` wide body (`1 mm` wider than `WQP-PJ398SM`) with Pin 2 as `Ring`; create `Eurorack_Custom:Jack_3.5mm_QingPu_WQP-PJ366ST_Vertical`. |
| **Swapped board-to-board header gender & `X1`/`X2` pads** | Manual pp. 48–49 swaps male/female headers vs. `EMIXDR1.sch` (`XP2`/`XP3` ↔ `XS11`/`XS12`). `X1`/`X2` are grounded chassis pads. | **Obsoleted by single-PCB consolidation**: Eliminate `XP2`/`XP3`/`XS11`/`XS12` (36 pins) and all `*_C` duplicate net aliases; retire `X1`/`X2`. |
| **Photo mismatch (`EDUMIX1`) & `DRIVE` (`B100k`) naming** | Manual p. 47 shows `EDUMIX1`; Ch. 4 names pot `DISTORTION` (`250k`). Production panel (p. 51) & `EMIXDR1.sch` label `R10` `DRIVE` (`B100k`). | **Lock `DRIVE` (`B100k`)** per `EMIXDR1.sch` and production panel (p. 51). |
| **`DA3` `NJM4556AD` → SMD `NJM4556AM` (`DMP-8` / `300 mW`) trap** | `NJM4556AM` (`DMP-8`, `5.0 × 6.8 mm`) does not fit JEDEC `SOIC-8_3.9x4.9mm`, and its `300 mW` thermal limit is `69–92%` consumed at idle (`207–276 mW` @ `±11.5V`). | **Upgrade `U3` (`DA3`) to TI `OPA1688IDR` (`SOIC-8` JEDEC, LCSC `C206212`)**: `±18V`, `±75 mA`, `3.2 mA` total idle (`74 mW`), `1.08 W` max dissipation (`T_j = 150°C`), built-in thermal shutdown and continuous short-circuit protection. |
| **Unused op-amp `DA2A` (`U2A`)** | `EMIXDR1.sch` ties `DA2A` (`pins 1–3`) as a grounded unity-gain follower. | **Repurpose `U2A` as buffered `SIG` LED driver**: Tap `POST_INS_BUF` (`U2B.7`) into `U2A` unity follower driving `D_SIG` (`3 mm` `Tayda A-1076` bipolar R/G LED, `Device:LED_Dual_Bidirectional`) via `1k` to `GND`. |
| **`EMIXDR1.sch` v1.0 PDF `C11` (`1µF`) floating-input bug** | `schematics/output-mixer-2.pdf` (Zones 5A–6A & 6C) wires `C11` between `DRIVE` (`XS12.17`) and `DA2D.12` (`+`) with **no DC bias resistor to `GND`**, leaving `INSERT_FX_IN` DC-coupled straight to `R30`/`DA2B.5`. | **Fix per Manual p. 19**: Wire `C11` (`1µF` WIMA `MKS2C041001F00JSSD`) between `XS9.T` (`INSERT_FX_IN`) and `R30`/`U2B.5` (`f_c ≈ 1.59 Hz`) so `U2D.12` retains its DC return through `R10` and `INSERT FX IN` is AC-coupled. |

---

## Circuit Improvements

All improvements remain strictly within the preservation envelope—the 5-channel inverting main sum, pre-fader 4-channel Aux Send, parallel `1N4148W` soft-clipping `DRIVE`, normalled `INSERT FX`, `1.59 Hz` AC-coupled post-insert buffer, and `-0.33×` dual-mono `LINE OUT` and `PHONES OUT` topology remain electrically faithful to `EMIXDR1.sch`.

1. **Standardized `±12V` Power Entry (`J_PWR` / `XP1`) & Split `DA3` Headphone Rail Filtering**:
   - Shrouded, keyed `2×5` (`2.54 mm`) `B.Cu` IDC header with mandatory `B.SilkS` **`-12V` / `RED STRIPE`** keepout strip (`0.8 mm` bar).
   - Shared reverse-polarity protection via `SS14` / `B5819W` (`SOD-123`) Schottky diodes (`VD1` on `+12V`, `VD2` on `-12V`), feeding `PWR_PROT_POS` and `PWR_PROT_NEG`.
   - **Branch A (`±12V_MIX` for `U1`, `U2`, and `VD_INS` clamp)**: `R11`/`R12` (`10Ω` `1206` `0.5 W` surge-rated), `C1`/`C2` (`47µF / 35V` THT radial aluminum electrolytic, Tayda `A-6764`), `C3`/`C4` (`100nF` entry ceramic), plus local `100nF` decoupling at `U1` (`C5`, `C6`) and `U2` (`C7`, `C8`) pins 4 and 11.
   - **Branch B (`±12V_HP` dedicated to `U3` `OPA1688IDR`)**: Tapped directly from `PWR_PROT_POS`/`PWR_PROT_NEG` through dedicated `R11B`/`R12B` (`10Ω` `1206` `0.5 W` surge-rated), `C1B`/`C2B` (`47µF / 35V` THT radial aluminum electrolytic, Tayda `A-6764`), plus local `100nF` decoupling at `U3` (`C9` pin 8, `C10` pin 4). Isolates `U1`/`U2` (`LINE OUT` and `SEND FX`) from `~1.0–1.5 V` sub-bass kick-drum rail sag during heavy `16Ω`/`32Ω` headphone playback and splits load/fault power across both branches.
2. **Op-Amp & Headphone Driver Modernization (`2× TL074H` + `1× OPA1688IDR`)**:
   - **`U1` (`DA1`, `TL074H` `SOIC-14`)**: `U1A` main 5-ch inverting summer (`-1×`), `U1B` pre-fader Aux Send summer (`-1×`), `U1C` Aux Send phase-restoring inverter (`-1×`, net `+1×` into `R29 = 470Ω` → `XS6`), `U1D` `DRIVE` soft-clipper makeup amplifier (`VD3`/`VD4` `1N4148W` after `R24 = 15k`; `1 + 100k/15k = 7.67×` non-inverting, matching `DRIVE_CCW` `-1×` phase).
   - **`U2` (`DA2`, `TL074H` `SOIC-14`)**: `U2A` buffered `SIG` LED follower, `U2B` post-insert unity buffer (`POST_INS_BUF`), `U2C` `-0.33×` dual-mono `LINE OUT` inverting amplifier (`R34 = 100k`, `R37 = 33k`, `C14 = 22pF` → dual `470Ω` `R40`/`R41` → `XS10` Tip/Ring), `U2D` `DRIVE` pot wiper unity buffer (`INSERT_FX_IN_NORM`). *(Standard `TL074` remains a pin-compatible fallback; `TL074H` cuts `U1`/`U2` idle draw and eliminates negative-rail phase reversal.)*
   - **`U3` (`DA3`, TI `OPA1688IDR` `SOIC-8`, LCSC `C206212`)**: `U3B` (`Tip`) and `U3A` (`Ring`) dual-mono `-0.33×` inverting headphone drivers (`R32`/`R33 = 10k`, `R35`/`R36 = 3.3k`, `C12`/`C13 = 220pF`). Keep stock **`R38`/`R39 = 10Ω` (`1206` `0.5 W` surge-rated, LCSC `C874067`, unified with `R11`/`R12`/`R11B`/`R12B`)** output isolation into `XS5` (`PHONES OUT`), preserving full stock loudness while `OPA1688IDR`'s internal `±75 mA` short-circuit limit and thermal shutdown cap accidental mono-TS-plug `Ring` short dissipation in `R39` at `~56 mW` (`< 12%` of `0.5 W`).
3. **Buffered Bipolar Signal LED (`D_SIG` via `U2A`)**:
   - Tap `POST_INS_BUF` (`U2B.7`) into `U2A.3` (`+`) wired as a unity follower (`U2A.2` tied to `U2A.1` `SIG_LED_DRV`), driving `D_SIG` (`3 mm` `Tayda A-1076` anti-parallel Red/Green diffused LED) through **`R_LED = 1k` (`0603` `1%`)** to `GND`.
   - Adds zero load to the master audio bus, stays dark below `~±2.0V` noise floor, illuminates softly (`~2.9 mA`) on nominal `±5V` mixes, and flashes brightly (`~8.3 mA`) on hot `±10.5V` peaks across both signal polarities.
4. **Bipolar Audio Input Hardening on `INSERT FX IN` (`XS9`)**:
   - `XS1–XS4` (`INPUT 1–4`, `TN = GND`) and `XS7` (`RETURN FX`, `TN = GND`) already sit behind `100k` pots (`R1–R4`, `R9`). `XS9.SW` remains normalled directly to `U2D.14` (`INSERT_FX_IN_NORM`), and `C11` (`1µF`) + `R30` (`100k` to `GND`, `f_c ≈ 1.59 Hz`) blocks external DC offset.
   - Insert **`R_INS_PROT = 1k` (`0603`)** + **`VD_INS` (`BAT54S` `SOT-23`)** between the `C11`/`R30` junction (`POST_INS_AC`) and `U2B.5`, clamping **`U2B.5` to `+12V_MIX` (pin 2 cathode) and `-12V_MIX` (pin 1 anode)** (pin 3 common to `U2B.5`).
   - **Critical polarity rule**: `VD_INS` must clamp to **`±12V_MIX`** (never `GND`) because `INSERT FX IN` carries **bipolar AC audio** (`±10.5V`); clamping pin 1 to `GND` would clip negative half-cycles at `-0.3V`. Limits hot-plug `±15V`/ESD transients into `U2B` with `< 0.1 dB` audio attenuation.
5. **Single-PCB Consolidation & Preserved Gain/Output Staging**:
   - Merging `EMIXDR1M` + `EMIXDR1C` onto one 2-layer `108.0 mm` PCB removes `XP2`/`XP3`/`XS11`/`XS12` (72 THT solder joints and `*_C` net aliases), yielding a compact `B.Cu` layout (`~48` SMD/THT parts) woven cleanly clear of the `21` `F.Cu` panel footprints.
   - Preserves exact `EMIXDR1.sch` signal polarity (`+1×` at `SEND FX` and `INSERT FX OUT`; `+0.33×` non-inverting net polarity at `LINE OUT` and `PHONES OUT`; `f_-3dB ≈ 219 kHz` compensation across `C12–C14`).

---

## Component & SMD Strategy

- **Active Semiconductors (`B.Cu`, JLCPCB SMD PCBA)**:
  - **Main & Insert/Line Op-Amps (`U1`, `U2`)**: `2× TL074H` (`SOIC-14`, TI `TL074HCDR` / `TL074HIDR`; classic `TL074` pin-compatible fallback).
  - **Headphone Driver (`U3`)**: `1×` **TI `OPA1688IDR`** (`SOIC-8` JEDEC `3.9 × 4.9 mm`, LCSC **`C206212`**). *(Do not substitute `NJM4556AM` `DMP-8` onto a `SOIC-8` footprint.)*
  - **Diodes**: `SS14` / `B5819W` (`SOD-123`) for `VD1`, `VD2`; `1N4148W` (`SOD-323`) for `VD3`, `VD4`; **`BAT54S`** (`SOT-23`) for `VD_INS` (`+12V_MIX` / `-12V_MIX` bipolar clamp).
- **Capacitors**:
  - **Post-Insert DC-Blocking (`C11`)**: **`1× 1µF` THT `5.0 mm` box film (`WIMA MKS2 1µF 63V 5%`, `MKS2C041001F00JSSD`, Tayda `A-933` / alt `A-3290`)** mounted on `B.Cu` (`DNP` in SMD CPL) — avoids MLCC piezoelectric microphonics and DC-bias capacitance shift on `1.59 Hz` corner, matching Snare (`C10`), Hi-Hat (`C16`), and FM Drum (`C19`).
  - **Feedback HF Compensation (`C12`, `C13` `220pF`; `C14` `22pF`)**: **`0805` `50V` `5%` C0G/NP0** SMD MLCCs (zero voltage coefficient, zero audio distortion).
  - **Split Power Reservoirs (`C1`, `C2`, `C1B`, `C2B`)**: `4×` **`47µF / 35V`** THT radial aluminum electrolytic (`B.Cu`, Tayda `A-6764`, `5 × 11 mm`, `2.0 mm` pitch).
  - **Decoupling (`C3`–`C10`)**: `8×` `0603` `100nF 50V X7R` (`C3`/`C4` entry, `C5`/`C6` `U1`, `C7`/`C8` `U2`, `C9`/`C10` `U3`).
- **Resistors**:
  - **General & Audio Signal (`R13`–`R37`, `R40`–`R41`, `R_INS_PROT`, `R_LED`)**: `0603` `1%` thick-film SMD (JLCPCB Basic preferred).
  - **Power Rail Filters & Headphone Output Isolation (`R11`, `R12`, `R11B`, `R12B`, `R38`, `R39`)**: `6×` **`1206` `10Ω` `0.5 W` surge-rated** SMD resistors (`SR1206JR-7W10RL`, LCSC `C874067`, unified to a single `10Ω` `1206` BOM line).
- **Panel Hardware (`F.Cu`, THT — all marked `DNP` in JLCPCB CPL)**:
  - **Potentiometers (`R1`–`R10`)**: `10×` `pot_9mm_trimmer` (Tayda **`RV9012NO-PA25B7.0`** bushingless `25 mm` black 40T plastic tall-trimmer pot, `Ø6.0 mm` shaft protruding `~12.9 mm` above the `12.1 mm` PCB-to-panel-front stack, `Ø6.8–7.0 mm` NPTH panel hole, no nut or knob required; KiCad footprint `Eurorack_Custom:Potentiometer_RV09AF_40_Single_Vertical_CircularHoles_MP` with `(+7.00, +2.50 mm)` shaft offset and `MP` grounded to `GND`) preserving all stock tapers via Tayda SKUs: `9× A100k` (`A-7784`, `R1`–`R9`) and `1× B100k` (`A-7791`, `R10` `DRIVE`).
  - **Mono Switched Jacks (`XS1`–`XS4`, `XS6`–`XS9`)**: `8×` QingPu `WQP-WQP518MA` (`WQP-PJ398SM`, Tayda `A-7896` + nut `A-7899`/`A-7900`, `Connector_Audio:Jack_3.5mm_QingPu_WQP-PJ398SM_Vertical_CircularHoles`, `(0.00, +6.48 mm)` bushing offset, `6.2 mm` PTH GND drill, `9.5 mm` keepout).
  - **Stereo TRS Non-Switching Jacks (`XS5`, `XS10`)**: `2×` QingPu **`WQP-WQP419GR` (`WQP-PJ366ST`, Tayda `A-7897` + nut `A-7899`/`A-7900`)** vertical 3.5 mm TRS (`T/R/S`) on custom footprint **`Eurorack_Custom:Jack_3.5mm_QingPu_WQP-PJ366ST_Vertical`** (`10.0 mm` body width `[±5.0 mm]`, `11.0 mm` courtyard `[±5.5 mm]`, `(0.00, +6.48 mm)` bushing offset, `6.2 mm` PTH GND drill, `T/R/S` pads matching `S=(0,0)`, `R=(0,3.1)`, `T=(0,11.4)`).
  - **Signal Indicator LED (`D_SIG`)**: `1×` **Tayda `A-1076`** (Kento `3ARG4HWC` 2-pin anti-parallel bipolar Red/Green `3 mm` diffused LED, `LED_THT:LED_D3.0mm`, `3.2 mm` NPTH drill, `4.0 mm` keepout). **No bezel**: PCB-mounted proud through the `3.2 mm` NPTH faceplate hole sized for the `Ø3.0 mm` LED body, restrained from behind by the LED's rear body flange (dry-fit panel before soldering leads).
- **Test Points (`B.Cu`, THT `RH-5001`, marked `DNP` in SMD CPL)**:
  - **`8×` Ronghe `RH-5001` miniature loop test points** (`LCSC C5199801` — plenty of stock on hand, `TestPoint:TestPoint_Keystone_5000-5004_Miniature`, `1.0 mm` PTH drill, `2.0 mm` pad, placed clear of all `F.Cu` panel footprints; high-Z summing/clipping nodes `MAIN_SUM`, `SEND_SUM`, `CLIP_NODE`, and `POST_INS_AC` deliberately left probe-free):
    - **Power & Reference (`3×`)**: `TP_P12` (`+12V_MIX`), `TP_N12` (`-12V_MIX`), `TP_GND` (`GND` scope clip).
    - **Stock Reference Nodes (`2×`)**: `TP1` (`DRIVE_CCW` at `U1A.1`), `TP2` (`DRIVE_CW` at `U1D.14`).
    - **Signal Verification Nodes (`3×`)**: `TP_SEND` (`SEND_INV2_OUT` at `U1C.8`), `TP_INS` (`INSERT_FX_IN_NORM` at `U2D.14`), `TP_POST` (`POST_INS_BUF` at `U2B.7`).

---

## Control Surface & I/O

### Panel Manifest (21 Elements)

| Ref | Panel Label | Hardware | Taper / Type | Normalling / Function |
| --- | --- | --- | --- | --- |
| `R1` | `IN 1 LVL` | 9 mm tall trimmer (`RV9012NO`) | `A100k` | Channel 1 main mix level |
| `R2` | `IN 2 LVL` | 9 mm tall trimmer (`RV9012NO`) | `A100k` | Channel 2 main mix level |
| `R3` | `IN 3 LVL` | 9 mm tall trimmer (`RV9012NO`) | `A100k` | Channel 3 main mix level |
| `R4` | `IN 4 LVL` | 9 mm tall trimmer (`RV9012NO`) | `A100k` | Channel 4 main mix level |
| `R5` | `FX 1 SEND` | 9 mm tall trimmer (`RV9012NO`) | `A100k` | Channel 1 pre-fader Aux Send level |
| `R6` | `FX 2 SEND` | 9 mm tall trimmer (`RV9012NO`) | `A100k` | Channel 2 pre-fader Aux Send level |
| `R7` | `FX 3 SEND` | 9 mm tall trimmer (`RV9012NO`) | `A100k` | Channel 3 pre-fader Aux Send level |
| `R8` | `FX 4 SEND` | 9 mm tall trimmer (`RV9012NO`) | `A100k` | Channel 4 pre-fader Aux Send level |
| `R9` | `FX RETURN` | 9 mm tall trimmer (`RV9012NO`) | `A100k` | Aux Return FX level into main mix |
| `D_SIG` | `SIG` | `3 mm` Tayda `A-1076` LED | Bipolar R/G | Buffered master signal / peak indicator (`POST_INS_BUF`, centered above `PHONES OUT`) |
| `R10` | `DRIVE` | 9 mm tall trimmer (`RV9012NO`) | `B100k` | Dry (`CCW`) to diode-clipped overdrive (`CW`) crossfader |
| `XS1` | `IN 1` | `WQP-PJ398SM` jack | Mono Input | Channel 1 input; `TN` normalled to `GND` |
| `XS2` | `IN 2` | `WQP-PJ398SM` jack | Mono Input | Channel 2 input; `TN` normalled to `GND` |
| `XS3` | `IN 3` | `WQP-PJ398SM` jack | Mono Input | Channel 3 input; `TN` normalled to `GND` |
| `XS4` | `IN 4` | `WQP-PJ398SM` jack | Mono Input | Channel 4 input; `TN` normalled to `GND` |
| `XS7` | `FX RETURN` | `WQP-PJ398SM` jack | Mono Input | Aux Return FX input; `TN` normalled to `GND` |
| `XS6` | `FX SEND` | `WQP-PJ398SM` jack | Mono Output | Pre-fader Aux Send (`+1×`, `470Ω`); `TN` `NC` |
| `XS8` | `INS FX OUT` | `WQP-PJ398SM` jack | Mono Output | Post-`DRIVE` Insert Send (`+1×` inv/net, `470Ω`); `TN` `NC` |
| `XS9` | `INS FX IN` | `WQP-PJ398SM` jack | Mono Input | Insert Return (`1.59 Hz` AC-coupled, `BAT54S` `±12V_MIX` clamp); `TN` normalled to `U2D.14` |
| `XS10` | `LINE OUT` | `WQP-PJ366ST` jack | TRS Output | Dual-mono Line Out (`-0.33×` / `+0.33×` net, `470Ω` Tip & Ring, `~3.3 Vpp` @ `±5V` mix) |
| `XS5` | `PHONES OUT` | `WQP-PJ366ST` jack | TRS Output | Dual-mono Headphone Out (`-0.33×` / `+0.33×` net, `10Ω` Tip & Ring via `OPA1688IDR`) |

### 12 HP Panel Layout (`60.60 mm` × `128.50 mm`)

Centered `58.60 × 108.00 mm` PCB (`10.25 mm` top/bottom rail clearance) following the classic 5-row Moritz Klein × Erica Synths `OUTPUT MIXER 2` signal flow:

- **Row 1 (`Y = 21.5 mm`, `14.5 mm` pitch — Channel Inputs)**: `IN 1` (`XS1`) | `IN 2` (`XS2`) | `IN 3` (`XS3`) | `IN 4` (`XS4`)
- **Row 2 (`Y = 45.0 mm`, `14.5 mm` pitch — Channel Levels)**: `IN 1 LVL` (`R1`) | `IN 2 LVL` (`R2`) | `IN 3 LVL` (`R3`) | `IN 4 LVL` (`R4`)
- **Row 3 (`Y = 66.0 mm`, `14.5 mm` pitch — FX Sends)**: `FX 1 SEND` (`R5`) | `FX 2 SEND` (`R6`) | `FX 3 SEND` (`R7`) | `FX 4 SEND` (`R8`)
- **Row 4 (`Y = 89.5 mm`, Master / Phones / Drive)**: `FX RETURN` (`R9`, left) | **`SIG` `3 mm` `A-1076` LED (`D_SIG`, centered above `PHONES OUT` at `Y = 77.5 mm`)** + `PHONES OUT` (`XS5` TRS, center) | `DRIVE` (`R10`, right)
- **Row 5 (`Y = 109.5 mm`, `11.5 mm` pitch — FX Loop & Outputs)**: `FX SEND` (`XS6`) | `FX RETURN` (`XS7`) | `INS FX OUT` (`XS8`) | `INS FX IN` (`XS9`) | `LINE OUT` (`XS10`, TRS)

### Panel Fabrication & Mandatory Markings

- **Panel Title**: **`MIXER`** (unified `KONSTRUCT-8` series typography).
- Generated via `eurorack-panel --blank-front --spec-md kicad/panel_svg_spec.md` + custom 1:1 mm `panel_art/` Plain SVGs (`front_silkscreen.svg` → `F.SilkS`, `front_soldermask.svg` → `F.Mask`).
- Finish: **`1.6 mm` Matte Black FR4**, **White silkscreen**, **ENIG gold** finish, solid grounded `F.Cu`/`B.Cu` `GND` shield planes.
- **Mandatory markings on BOTH mainboard (`B.SilkS`) and front panel (`B.SilkS`)**:
  - `5.0 × 5.0 mm` solid white JLCPCB QR square (with copper/via/track keepout beneath).
  - `github.com/domesticmouse/konstruct-8-modules` (plus mirrored `MIXER`, rev, and `12 HP` on panel `B.SilkS`).

---

## Power & Rail Estimates

| Operating Mode | `+12V` Draw | `-12V` Draw | Notes |
| --- | --- | --- | --- |
| **Idle (Unplugged / Silence)** | `~11 mA` | `~11 mA` | `2× TL074H` (`~7.5 mA`) + `OPA1688IDR` (`~3.2 mA`); rails sit at `~±11.61 V` |
| **Active Line + `D_SIG` (`±5V` Mix)** | `~18 mA` | `~18 mA` | Includes `LINE OUT`, `SEND FX`, and `D_SIG` (`~2.9 mA` avg/peak bipolar flash) |
| **Nominal Dual-Mono `32Ω` Phones Peak** | `~95 mA` pk (`~55 mA` RMS) | `~95 mA` pk (`~55 mA` RMS) | `U3` split branch absorbs headphone half-cycle peaks cleanly |
| **Worst-Case Budget (Hot Mix / `16Ω` / Fault)** | `165 mA` pk | `165 mA` pk | Bounded by `OPA1688IDR` `±75 mA/ch` (`150 mA` dual-mono limit) + `U1`/`U2`/`D_SIG` |

---

## Verification Criteria

### Automated Checks (Required Before Sign-Off)

1. **SKiDL & Schematic**: `ERC()` returns `0` errors; `.kicad_sch` generated with `flatness=0.0, auto_stub=True` (`.stub = True` on `-12V_MIX` and `-12V_HP` as needed) passes `kicad-cli sch erc` with `0` errors and contains zero `PWR_FLAG` leaks in `.net` or BOM XML.
2. **Mainboard PCB & Silkscreen**: `kicad-cli pcb drc --severity-all --refill-zones` returns `0` errors and `0` unconnected items; `analyze_pcb.py` clean; `silk_annotator.py --inspect` reports `0` overlaps/tether drift; `-12V / RED STRIPE` callout, `5.0 × 5.0 mm` QR square, and GitHub URL verified on 3D mm-ruler renders.
3. **BOM / CPL & Custom Footprints**: `C1`, `C2`, `C1B`, `C2B`, `C11`, `J_PWR`, `R1–R10`, `XS1–XS10`, `D_SIG`, and all `8× TP*` (`TP_P12`, `TP_N12`, `TP_GND`, `TP1`, `TP2`, `TP_SEND`, `TP_INS`, `TP_POST`) are cleanly marked `DNP` / excluded from the SMD CPL; `U3` specifies `OPA1688IDR` (`C206212`); `R1–R10` specify `Eurorack_Custom:Potentiometer_RV09AF_40_Single_Vertical_CircularHoles_MP` (`RV9012NO-PA25B7.0`, `A-7784`/`A-7791`) on `14.50 mm` pitch; `Eurorack_Custom:Jack_3.5mm_QingPu_WQP-PJ366ST_Vertical` (`10.0 mm` body width, `6.2 mm` drill, `(0.00, +6.48 mm)` bushing offset) clears adjacent `11.50 mm` Row 5 jacks (`1.0 mm` courtyard / `2.0 mm` body gap next to `XS9`) and exports cleanly in `analyze_gerbers.py`.
4. **Front Panel**: Panel DRC returns `0` errors; front/back 3D renders confirm SVG artwork clearance around all `21` cutouts (`10` `Ø6.8–7.0 mm` NPTH tall-trimmer holes, `10` jacks, `1` `3.2 mm` NPTH `D_SIG` hole), `M3` slots, and `B.SilkS` QR/URL/metadata (`MIXER`, `12 HP`).
5. **Code Quality**: `ruff check` and `ruff format --check` pass on all project Python files.

### Bench Bring-Up Checks

1. Verify `~±11.6 V` internal rails at `TP_P12` (`+12V_MIX`), `TP_N12` (`-12V_MIX`), and across `U3` decoupling caps `C9`/`C10` (`±12V_HP`) referenced to `TP_GND`.
2. Patch a signal into `IN 1–4` (`XS1–XS4`) and `RETURN` (`XS7`): verify `-1×` main summing at `TP1` (`DRIVE_CCW`) and `+1×` non-inverted pre-fader Aux Send at `TP_SEND` and `SEND` (`XS6`).
3. Sweep `DRIVE` (`R10`): verify symmetrical diode clipping + `7.67×` makeup at `TP2` (`DRIVE_CW`) and smooth, phase-coherent crossfade at `TP_INS` (`U2D.14`).
4. Test `INS OUT` (`XS8`) as a mult and `INS IN` (`XS9`) normalling break; confirm `1.59 Hz` DC-blocking across `C11`/`R30` at `TP_POST` (`U2B.7`) and inject a `±10V` bipolar sine into `XS9` to confirm `VD_INS` (`BAT54S` clamped to `±12V_MIX`) passes both positive and negative half-cycles cleanly with zero `-0.3V` rectification.
5. Observe `SIG` (`D_SIG`, `Tayda A-1076`) across quiet (`< ±2V` dark), nominal (`±5V` soft R/G glow), and clipped (`±10.5V` bright R/G) mixes.
6. Verify `-0.33×` (`+0.33×` net) dual-mono `LINE` (`XS10`) with both TRS and mono TS cables, and verify `PHONES` (`XS5`) driving `32Ω` headphones at high drum-transient levels while probing `TP_P12`/`TP_N12` to confirm negligible rail sag on `±12V_MIX` and safe current-limited shutdown if a mono TS plug is briefly inserted into `XS5`.

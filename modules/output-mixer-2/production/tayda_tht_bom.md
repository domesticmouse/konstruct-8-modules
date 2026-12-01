# Output Mixer 2 — Tayda THT Hardware BOM

- **Sources**: [`modules/output-mixer-2/kicad/output_mixer_2.net`](../kicad/output_mixer_2.net), [`docs/specs/output-mixer-2.md`](../../../docs/specs/output-mixer-2.md), [`shared/circuits/parts.py`](../../../shared/circuits/parts.py)
- **Live Verification Date**: `2026-12-01` (`A-6764`; prior panel hardware `2026-11-30`, `taydaelectronics.com`, MOQ = 1 on all SKUs; re-check live stock and pricing before placing an order)
- **Scope**: 27 active manual THT components per board (8 core SKUs + 2 mating hardware options: 10× jack nuts — hex primary or knurled alt), excluding the 8× DNP `RH-5001` test points (`TP1`, `TP2`, `TP_GND`, `TP_INS`, `TP_N12`, `TP_P12`, `TP_POST`, `TP_SEND`).

## Core THT Hardware (Per Board)

| Refs | Qty/Board | Part / Function | MPN | Tayda SKU | Stock | Unit (USD) | Ext. (USD) | Notes |
| --- | :---: | --- | --- | --- | --- | ---: | ---: | --- |
| `C1`, `C1B`, `C2`, `C2B` | 4 | `47µF` 35V 105°C radial electrolytic cap (`5 × 11 mm`, `2.0 mm` pitch) | `EWH1VM470D11OT` | [A-6764](https://www.taydaelectronics.com/47uf-35v-105c-aluminum-radial-electrolytic-capacitor-aishi.html) | In Stock (398,878; `2026-12-01`) | $0.06 | $0.24 | AISHI `WH Series`; `0.5 mm` leads fit `CP_Radial_D5.0mm_P2.00mm` (`0.8 mm` PTH drills) on `B.Cu` |
| `C11` | 1 | `1µF` 63V 5% WIMA MKS2 film cap (`5.0 mm` pitch) | `MKS2C041001F00JSSD` | [A-933](https://www.taydaelectronics.com/wima-mks2-1uf-63v-5-polyester-film-box-type-capacitor.html) | In Stock (2,707) | $0.69 | $0.69 | `7.2 × 5.0 × 10.0 mm`; fits `7.2 × 5.5 mm` footprint on `B.Cu` (netlist MPN prefix `MKS2C041001F00`; in-stock 63V 5% `7.2 × 5.0 × 10.0 mm` alts: [A-8409](https://www.taydaelectronics.com/1uf-63v-5-kemet-polyester-film-box-type-capacitor-faratonic.html) $0.25, [A-4755](https://www.taydaelectronics.com/1uf-63v-5-kemet-polyester-film-box-type-capacitor.html) $0.30) |
| `D_SIG` | 1 | `SIG` — `3 mm` Bi-color Red/Green diffused LED | `3ARG4HWC` | [A-1076](https://www.taydaelectronics.com/bi-color-led-3mm-red-green.html) | In Stock (398,864) | $0.04 | $0.04 | Kento; 2-pin anti-parallel Red/Green (`640/570 nm`), white diffused lens, `2.0–2.2V` Vf @ `20 mA`, `50/30 mcd`, `50°` angle; **no bezel** (`3.2 mm` NPTH) |
| `J_PWR` | 1 | `2×5` (`10-pin`) `2.54 mm` shrouded IDC box header | `BHD10PHZT` | [A-2939](https://www.taydaelectronics.com/10-pin-box-header-connector-2-54mm.html) | In Stock (97,639) | $0.14 | $0.14 | ULO Group; keyed/shrouded (`20.30 × 9.1 × 9.0 mm`), `B.Cu` Eurorack power entry (netlist MPN `IDC2.54-2*5PZ`) |
| `R1`–`R9` | 9 | `IN 1–4 LVL`, `FX 1–4 SEND`, `FX RETURN` — Tayda 9 mm vertical tall trimmer `A100k` | `RV9012NO-PA25B7.0-A100K-000-W3.0` | [A-7784](https://www.taydaelectronics.com/potentiometer-variable-resistors/rotary-potentiometer/tayda-100k-ohm-logarithmic-taper-potentiometer-spline-shaft-pcb-mount-black.html) | In Stock (705) | $0.59 | $5.31 | Log/audio taper, bushingless `25 mm` black 40T plastic shaft (`Ø6.0 mm`, `28.8 mm` above PCB, `~12.9 mm` above `12.1 mm` panel face); no nut or knob |
| `R10` | 1 | `DRIVE` — Tayda 9 mm vertical tall trimmer `B100k` | `RV9012NO-PA25B7.0-B100K-000-W3.0` | [A-7791](https://www.taydaelectronics.com/potentiometer-variable-resistors/rotary-potentiometer/tayda-100k-ohm-linear-taper-potentiometer-spline-shaft-pcb-mount-black.html) | In Stock (1,739) | $0.59 | $0.59 | Linear taper, bushingless `25 mm` black 40T plastic shaft (`Ø6.0 mm`, `28.8 mm` above PCB, `~12.9 mm` above `12.1 mm` panel face); no nut or knob |
| `XS1`–`XS4`, `XS6`–`XS9` | 8 | `IN 1–4`, `FX SEND`, `FX RETURN`, `INS FX OUT`, `INS FX IN` — `3.5 mm` mono switched jack (`WQP-PJ398SM`) | `WQP-WQP518MA` | [A-7896](https://www.taydaelectronics.com/wqp-wqp518ma-3-5mm-mono-phone-jack-without-nut.html) | In Stock (13,229) | $0.39 | $3.12 | QingPu; `9.0 × 10.5 × 9.0 mm`, `Ø6 mm` bushing; **sold without nut** — order 8× nuts below |
| `XS5`, `XS10` | 2 | `PHONES OUT`, `LINE OUT` — `3.5 mm` stereo TRS non-switching jack (`WQP-PJ366ST`) | `WQP-WQP419GR` | [A-7897](https://www.taydaelectronics.com/wqp-wqp419gr-3-5mm-stereo-phone-jack-without-nut.html) | In Stock (1,949) | $0.42 | $0.84 | QingPu; stereo TRS 3-pin non-switching, `10.0 × 10.5 × 9.0 mm`, `Ø6 mm` bushing (`4.5 mm` thread); **sold without nut** — order 2× nuts below |

## Required Mating Hardware (Choose One Jack Nut Style)

| For | Qty/Board | Part | MPN | Tayda SKU | Stock (2026-11-30) | Unit (USD) | Ext. (USD) | Notes |
| --- | :---: | --- | --- | --- | --- | ---: | ---: | --- |
| `XS1`–`XS10` | 10 | Hex nut for `3.5 mm` jack | `W-QP-NUT-H` | [A-7899](https://www.taydaelectronics.com/hex-nut-for-3-5mm-phone-jack.html) | In Stock (3,499) | $0.04 | $0.40 | Standard hex nut (8× `A-7896` + 2× `A-7897`; choose hex **or** knurled) |
| `XS1`–`XS10` | *(alt 10)* | Knurled nut for `3.5 mm` jack | `W-QP-NUT-K` | [A-7900](https://www.taydaelectronics.com/knurled-nut-for-3-5mm-phone-jack.html) | In Stock (6,990) | $0.04 | $0.40 | Alternative knurled nut (explicitly pairs with `A-7896` / `A-7897`) |

## Cost Summary

| Configuration | Core THT | Mating Hardware | 1-Board Total | 5-Board Batch (No Spares) |
| --- | ---: | ---: | ---: | ---: |
| **Standard (WIMA `A-933` + 10× Jack Nuts)** | $10.97 | $0.40 | **$11.37** | **$56.85** |

*All SKUs have MOQ = 1. Using alternate `1µF` film cap `A-8409` (`$0.25`) reduces totals by `$0.44`/board (`$10.93` / `$54.65`), or `A-4755` (`$0.30`) reduces totals by `$0.39`/board (`$10.98` / `$54.90`). Totals exclude shipping and non-BOM items below.*

## Excluded & Non-BOM Items

- **Excluded (DNP / Not Stocked at Tayda)**: 8× Ronghe `RH-5001` miniature loop test points (`TP1`, `TP2`, `TP_GND`, `TP_INS`, `TP_N12`, `TP_P12`, `TP_POST`, `TP_SEND`; `LCSC C5199801`, optional DNP — unstuffed `1.0 mm` PTH holes or wire loops work as bench alternatives). No tactile or toggle switches are used on Output Mixer 2.
- **Non-BOM Items (Source Alongside or Separately)**:
  - 1× 10-to-16 pin Eurorack IDC ribbon power cable.
  - 4× M3 rack mounting screws + nylon washers.

## Mechanical & Sourcing Notes

- **Tall-Trimmer Potentiometers (`R1`–`R9` `A-7784`, `R10` `A-7791`) & `12 HP` Pitch**: Tayda `RV9012NO-PA25B7.0` bushingless `9 mm` vertical pots feature a `25.0 mm` black `Ø6.0 mm` 40-tooth knurled plastic shaft (`28.8 mm` total height above PCB), protruding **`~12.9 mm`** proud above the `12.1 mm` PCB-to-panel-front stack (`10.5 mm` standoff + `1.6 mm` FR4 panel) with **no mounting nuts or knobs required** (`Ø6.8–7.0 mm` NPTH panel hole). At `14.50 mm` horizontal pitch on Rows 2–3 (`Y = 45.0 mm` / `66.0 mm`), adjacent `12.70 mm`-wide `RV09AF` footprints clear each other cleanly (`1.80 mm` courtyard gap) and leave generous finger-turn space around each `Ø6.0 mm` shaft.
- **Stereo TRS Jacks (`XS5`, `XS10`, `A-7897`) & `12 HP` Row 5 Pitch Clearance**: QingPu `WQP-WQP419GR` (`WQP-PJ366ST`, 3-pin non-switching TRS) measures **`10.0 mm W × 10.5 mm L × 9.0 mm H`** with a `Ø6 mm` bushing (`4.5 mm` thread) and `(0.00, +6.48 mm)` bushing offset — `1.0 mm` wider than the `9.0 mm`-wide `A-7896` mono jack (`WQP-WQP518MA`). Verified against [`Jack_3.5mm_QingPu_WQP-PJ366ST_Vertical.kicad_mod`](../../../shared/footprints/Eurorack_Custom.pretty/Jack_3.5mm_QingPu_WQP-PJ366ST_Vertical.kicad_mod) (`±5.0 mm` body, `±5.5 mm` `F.CrtYd` courtyard, `S=(0,0)`, `R=(0,3.1)`, `T=(0,11.4)`): in Row 5 (`Y = 109.5 mm`) on `11.50 mm` horizontal pitch (`XS6` `FX SEND`, `XS7` `FX RETURN`, `XS8` `INS FX OUT`, `XS9` `INS FX IN`, `XS10` `LINE OUT`), the `10.0 mm`-wide `XS10` body clears adjacent `9.0 mm`-wide `XS9` by **`2.0 mm` body-to-body (`1.0 mm` courtyard-to-courtyard)** while hex nuts (`~8.0 mm` across flats) clear by `≥ 3.0 mm`.
- **Jack Nut Exclusion (`A-7896` & `A-7897`)**: Both `A-7896` (`8×` mono) and `A-7897` (`2×` TRS) are explicitly **sold without mounting nuts** and must be paired with **10×** `A-7899` (`W-QP-NUT-H` hex, primary) or `A-7900` (`W-QP-NUT-K` knurled, alt).
- **`C11` (`A-933`) Box Film Capacitor Clearance & In-Stock Alternates**: Primary WIMA `A-933` (`1µF 63V 5%`, `MKS2C041001F00JSSD`, `7.2 × 5.0 × 10.0 mm`, `5.0 mm` pitch) is **In Stock (2,707)** and fits the `7.2 × 5.5 mm` KiCad footprint on `B.Cu` (`10.0 mm` height sits only `1.0 mm` taller than `J_PWR`'s `20.30 × 9.1 × 9.0 mm` shroud). In-stock drop-in `5.0 mm`-pitch `1µF 63V ±5%` `7.2 × 5.0 × 10.0 mm` substitutes are [A-8409](https://www.taydaelectronics.com/1uf-63v-5-kemet-polyester-film-box-type-capacitor-faratonic.html) (Faratronic `C241J105J2SA201`, In Stock 398,848, `$0.25`) and [A-4755](https://www.taydaelectronics.com/1uf-63v-5-kemet-polyester-film-box-type-capacitor.html) (KEMET `R82DC4100DQ60J`, In Stock 1,217, `$0.30`).
- **Indicator LED (`D_SIG`, `A-1076`) Bezel-Free Proud Mounting**: `A-1076` (Kento `3ARG4HWC` 2-pin anti-parallel Red/Green `3 mm` white-diffused LED) is mounted **without a bezel** directly on the main PCB (`F.Cu`) with its `Ø3.0 mm` dome protruding proud through the `3.2 mm` NPTH faceplate hole centered above `PHONES OUT` (`Y = 77.5 mm`), restrained from behind by the LED's integral rear body flange (`~Ø3.8–4.0 mm`, within the `4.0 mm` keepout); dry-fit the panel across the `10.5 mm` standoff before soldering leads.
- **Bulk Electrolytics (`C1`, `C1B`, `C2`, `C2B`, `A-6764`)**: AISHI `EWH1VM470D11OT` (`47µF / 35V`, `105°C`, `5 × 11 mm`, `2.0 mm` pitch, `0.5 mm` leads) mounts on `B.Cu` using `CP_Radial_D5.0mm_P2.00mm` (`0.8 mm` PTH drills); `11.0 mm` body height extends `2.0 mm` taller than `J_PWR`'s `9.0 mm` shroud.

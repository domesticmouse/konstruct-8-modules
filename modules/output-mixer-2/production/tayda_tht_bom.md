# Output Mixer 2 — Tayda THT Hardware BOM

- **Sources**: [`modules/output-mixer-2/kicad/output_mixer_2.net`](../kicad/output_mixer_2.net), [`docs/specs/output-mixer-2.md`](../../../docs/specs/output-mixer-2.md), [`shared/circuits/parts.py`](../../../shared/circuits/parts.py)
- **Live Verification Date**: `2026-11-30` (`taydaelectronics.com`, MOQ = 1 on all SKUs; re-check live stock and pricing before placing an order)
- **Scope**: 23 active manual THT components per board (7 core SKUs + 2 mating hardware options: 10× jack nuts — hex primary or knurled alt), excluding the 8× DNP `RH-5001` test points (`TP1`, `TP2`, `TP_GND`, `TP_INS`, `TP_N12`, `TP_P12`, `TP_POST`, `TP_SEND`).

## Core THT Hardware (Per Board)

| Refs | Qty/Board | Part / Function | MPN | Tayda SKU | Stock (2026-11-30) | Unit (USD) | Ext. (USD) | Notes |
| --- | :---: | --- | --- | --- | --- | ---: | ---: | --- |
| `C11` | 1 | `1µF` 63V 5% WIMA MKS2 film cap (`5.0 mm` pitch) | `MKS2C041001F00JSSD` | [A-933](https://www.taydaelectronics.com/wima-mks2-1uf-63v-5-polyester-film-box-type-capacitor.html) | In Stock (2,707) | $0.69 | $0.69 | `7.2 × 5.0 × 10.0 mm`; fits `7.2 × 5.5 mm` footprint on `B.Cu` (netlist MPN prefix `MKS2C041001F00`; in-stock 63V 5% `7.2 × 5.0 × 10.0 mm` alts: [A-8409](https://www.taydaelectronics.com/1uf-63v-5-kemet-polyester-film-box-type-capacitor-faratonic.html) $0.25, [A-4755](https://www.taydaelectronics.com/1uf-63v-5-kemet-polyester-film-box-type-capacitor.html) $0.30) |
| `D_SIG` | 1 | `SIG` — `3 mm` Bi-color Red/Green diffused LED | `3ARG4HWC` | [A-1076](https://www.taydaelectronics.com/bi-color-led-3mm-red-green.html) | In Stock (398,864) | $0.04 | $0.04 | Kento; 2-pin anti-parallel Red/Green (`640/570 nm`), white diffused lens, `2.0–2.2V` Vf @ `20 mA`, `50/30 mcd`, `50°` angle; **no bezel** (`3.2 mm` NPTH) |
| `J_PWR` | 1 | `2×5` (`10-pin`) `2.54 mm` shrouded IDC box header | `BHD10PHZT` | [A-2939](https://www.taydaelectronics.com/10-pin-box-header-connector-2-54mm.html) | In Stock (97,639) | $0.14 | $0.14 | ULO Group; keyed/shrouded (`20.30 × 9.1 × 9.0 mm`), `B.Cu` Eurorack power entry (netlist MPN `IDC2.54-2*5PZ`) |
| `R1`–`R9` | 9 | `LVL 1–4`, `SEND 1–4`, `RETURN` — Alpha 9 mm vertical pot `A100k` | `RD901F-40-15R1-A100K` | [A-1855](https://www.taydaelectronics.com/100k-ohm-logarithmic-taper-potentiometer-round-shaft-pcb-9mm.html) | In Stock (1,312) | $1.29 | $11.61 | Log/audio taper, `6.35 mm` smooth round shaft (`15 mm`), non-detent, `M7×0.75`; nut & washer included |
| `R10` | 1 | `DRIVE` — Alpha 9 mm vertical pot `B100k` | `RD901F-40-15R1-B100K-00D` | [A-1848](https://www.taydaelectronics.com/100k-ohm-linear-taper-potentiometer-round-shaft-pcb-9mm.html) | In Stock (3,166) | $1.29 | $1.29 | Linear taper, non-detent (`00D`), `6.35 mm` smooth round shaft (`15 mm`), `M7×0.75`; nut & washer included |
| `XS1`–`XS4`, `XS6`–`XS9` | 8 | `IN 1–4`, `SEND`, `RETURN`, `INS OUT`, `INS IN` — `3.5 mm` mono switched jack (`WQP-PJ398SM`) | `WQP-WQP518MA` | [A-7896](https://www.taydaelectronics.com/wqp-wqp518ma-3-5mm-mono-phone-jack-without-nut.html) | In Stock (13,229) | $0.39 | $3.12 | QingPu; `9.0 × 10.5 × 9.0 mm`, `Ø6 mm` bushing; **sold without nut** — order 8× nuts below |
| `XS5`, `XS10` | 2 | `PHONES`, `LINE` — `3.5 mm` stereo TRS non-switching jack (`WQP-PJ366ST`) | `WQP-WQP419GR` | [A-7897](https://www.taydaelectronics.com/wqp-wqp419gr-3-5mm-stereo-phone-jack-without-nut.html) | In Stock (1,949) | $0.42 | $0.84 | QingPu; stereo TRS 3-pin non-switching, `10.0 × 10.5 × 9.0 mm`, `Ø6 mm` bushing (`4.5 mm` thread); **sold without nut** — order 2× nuts below |

## Required Mating Hardware (Choose One Jack Nut Style)

| For | Qty/Board | Part | MPN | Tayda SKU | Stock (2026-11-30) | Unit (USD) | Ext. (USD) | Notes |
| --- | :---: | --- | --- | --- | --- | ---: | ---: | --- |
| `XS1`–`XS10` | 10 | Hex nut for `3.5 mm` jack | `W-QP-NUT-H` | [A-7899](https://www.taydaelectronics.com/hex-nut-for-3-5mm-phone-jack.html) | In Stock (3,499) | $0.04 | $0.40 | Standard hex nut (8× `A-7896` + 2× `A-7897`; choose hex **or** knurled) |
| `XS1`–`XS10` | *(alt 10)* | Knurled nut for `3.5 mm` jack | `W-QP-NUT-K` | [A-7900](https://www.taydaelectronics.com/knurled-nut-for-3-5mm-phone-jack.html) | In Stock (6,990) | $0.04 | $0.40 | Alternative knurled nut (explicitly pairs with `A-7896` / `A-7897`) |

## Cost Summary

| Configuration | Core THT | Mating Hardware | 1-Board Total | 5-Board Batch (No Spares) |
| --- | ---: | ---: | ---: | ---: |
| **Standard (WIMA `A-933` + 10× Jack Nuts)** | $17.73 | $0.40 | **$18.13** | **$90.65** |

*All SKUs have MOQ = 1. Using alternate `1µF` film cap `A-8409` (`$0.25`) reduces totals by `$0.44`/board (`$17.69` / `$88.45`), or `A-4755` (`$0.30`) reduces totals by `$0.39`/board (`$17.74` / `$88.70`). Totals exclude shipping and non-BOM items below.*

## Excluded & Non-BOM Items

- **Excluded (DNP / Not Stocked at Tayda)**: 8× Ronghe `RH-5001` miniature loop test points (`TP1`, `TP2`, `TP_GND`, `TP_INS`, `TP_N12`, `TP_P12`, `TP_POST`, `TP_SEND`; `LCSC C5199801`, optional DNP — unstuffed `1.0 mm` PTH holes or wire loops work as bench alternatives). No tactile or toggle switches are used on Output Mixer 2.
- **Non-BOM Items (Source Alongside or Separately)**:
  - 10× set-screw knobs sized for **`6.35 mm` (`1/4"`) smooth round shafts** (`13–15 mm` skirt OD to fit the `19.37 mm` pot pitch across Rows 1–2 and `21.0 mm` vertical row spacing).
  - 1× 10-to-16 pin Eurorack IDC ribbon power cable.
  - 4× M3 rack mounting screws + nylon washers.

## Mechanical & Sourcing Notes

- **Stereo TRS Jacks (`XS5`, `XS10`, `A-7897`) & Bottom-Bay Pitch Clearance**: QingPu `WQP-WQP419GR` (`WQP-PJ366ST`, 3-pin non-switching TRS) measures **`10.0 mm W × 10.5 mm L × 9.0 mm H`** with a `Ø6 mm` bushing (`4.5 mm` thread) and `(0.00, +6.48 mm)` bushing offset — `1.0 mm` wider than the `9.0 mm`-wide `A-7896` mono jack (`WQP-WQP518MA`). Verified against [`Jack_3.5mm_QingPu_WQP-PJ366ST_Vertical.kicad_mod`](../../../shared/footprints/Eurorack_Custom.pretty/Jack_3.5mm_QingPu_WQP-PJ366ST_Vertical.kicad_mod) (`±5.0 mm` silkscreen/`F.Fab` body, `±5.5 mm` `F.CrtYd` courtyard, `S=(0,0)`, `R=(0,3.1)`, `T=(0,11.4)`): on the `15.0 mm` horizontal bottom-bay jack pitch (Row 4 `XS1`–`XS4`, `XS7`; Row 5 `XS6`, `XS8`, `XS9`, `XS10`, `XS5`) and `18.0 mm` row spacing (`Y ≈ 91 mm` / `109 mm`), adjacent jacks clear each other by `≥ 5.0 mm` horizontally (`5.0 mm` between the `XS10`/`XS5` TRS pair and `5.5 mm` next to `XS9` mono) and pair cleanly with `6.2 mm` PTH GND panel drills.
- **Jack Nut Exclusion (`A-7896` & `A-7897`)**: Both `A-7896` (`8×` mono) and `A-7897` (`2×` TRS) are explicitly **sold without mounting nuts** and must be paired with **10×** `A-7899` (`W-QP-NUT-H` hex, primary) or `A-7900` (`W-QP-NUT-K` knurled, alt).
- **Potentiometer Shafts, Pitch & Hardware Inclusion (`R1`–`R9` `A-1855`, `R10` `A-1848`)**: All 10 Alpha `RD901F-40-15R1-*` vertical pots use **`6.35 mm` (`1/4"`) smooth round shafts** (`15 mm` shaft length), non-detent rotation, and `M7×0.75` bushings (`7.2 mm` PTH GND panel drill, `11.0 mm` keepout), with **nut and washer included** on both SKUs. The `19.37 mm` pot pitch on Rows 1–2 (`Y ≈ 26 mm` / `47 mm`, `21.0 mm` vertical spacing) comfortably fits `13–15 mm` skirt OD set-screw knobs (`≥ 4.37 mm` inter-knob gap).
- **`C11` (`A-933`) Box Film Capacitor Clearance & In-Stock Alternates**: Primary WIMA `A-933` (`1µF 63V 5%`, `MKS2C041001F00JSSD`, `7.2 × 5.0 × 10.0 mm`, `5.0 mm` pitch) is **In Stock (2,707)** and fits the `7.2 × 5.5 mm` KiCad footprint on `B.Cu` (`10.0 mm` height sits only `1.0 mm` taller than `J_PWR`'s `20.30 × 9.1 × 9.0 mm` shroud). In-stock drop-in `5.0 mm`-pitch `1µF 63V ±5%` `7.2 × 5.0 × 10.0 mm` substitutes are [A-8409](https://www.taydaelectronics.com/1uf-63v-5-kemet-polyester-film-box-type-capacitor-faratonic.html) (Faratronic `C241J105J2SA201`, In Stock 398,848, `$0.25`) and [A-4755](https://www.taydaelectronics.com/1uf-63v-5-kemet-polyester-film-box-type-capacitor.html) (KEMET `R82DC4100DQ60J`, In Stock 1,217, `$0.30`).
- **Indicator LED (`D_SIG`, `A-1076`) Bezel-Free Proud Mounting**: `A-1076` (Kento `3ARG4HWC` 2-pin anti-parallel Red/Green `3 mm` white-diffused LED) is mounted **without a bezel** directly on the main PCB (`F.Cu`) with its `Ø3.0 mm` dome protruding proud through the `3.2 mm` NPTH faceplate hole sized for the LED body, restrained from behind by the LED's integral rear body flange (`~Ø3.8–4.0 mm`, within the `4.0 mm` keepout); dry-fit the panel across the `10.5 mm` standoff before soldering leads.

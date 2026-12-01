# FM Drum — Tayda THT Hardware BOM

- **Sources**: [`modules/fm-drum/kicad/fm_drum.net`](../kicad/fm_drum.net), [`docs/specs/fm-drum.md`](../../../docs/specs/fm-drum.md), [`shared/circuits/parts.py`](../../../shared/circuits/parts.py)
- **Live Verification Date**: `2026-12-01` (`A-6764`; prior panel hardware `2026-11-30`, `taydaelectronics.com`, MOQ = 1 on all SKUs; re-check live stock and pricing before placing an order)
- **Scope**: 19 active manual THT components per board (12 core SKUs + 2 required mating hardware items: 5× jack nuts + 1× `A-4819` red tact cap), excluding the 15× DNP `RH-5001` test points (`TP1`–`TP9`, `TP_ACC`, `TP_GND`, `TP_N12`, `TP_P12`, `TP_TRIG`, `TP_VCA`).

## Core THT Hardware (Per Board)

| Refs | Qty/Board | Part / Function | MPN | Tayda SKU | Stock | Unit (USD) | Ext. (USD) | Notes |
| --- | :---: | --- | --- | --- | --- | ---: | ---: | --- |
| `C4`, `C5` | 2 | `47µF` 35V 105°C radial electrolytic cap (`5 × 11 mm`, `2.0 mm` pitch) | `EWH1VM470D11OT` | [A-6764](https://www.taydaelectronics.com/47uf-35v-105c-aluminum-radial-electrolytic-capacitor-aishi.html) | In Stock (398,878; `2026-12-01`) | $0.06 | $0.12 | AISHI `WH Series`; `0.5 mm` leads fit `CP_Radial_D5.0mm_P2.00mm` (`0.8 mm` PTH drills) on `B.Cu` |
| `C19` | 1 | `1µF` 63V 5% WIMA MKS2 film cap (`5.0 mm` pitch) | `MKS2C041001F00JSSD` | [A-933](https://www.taydaelectronics.com/wima-mks2-1uf-63v-5-polyester-film-box-type-capacitor.html) | In Stock (2,707) | $0.69 | $0.69 | `7.2 × 5.0 × 10.0 mm`; fits `7.2 × 5.5 mm` footprint on `B.Cu` (netlist MPN `MKS2C041001F00`; in-stock 63V 5% `7.2 × 5.0 × 10.0 mm` alts: `A-8409` $0.25, `A-4755` $0.30) |
| `D_TRIG` | 1 | `3 mm` Red Diffused LED (`TRIG`) | — | [A-261](https://www.taydaelectronics.com/led-3mm-red.html) | In Stock (3,988,415) | $0.02 | $0.02 | Red Diffuse `3 mm` (`2.0–2.2V` Vf @ `20 mA`, `4,000–6,000 mcd`); bezel-free PCB mount |
| `J_PWR` | 1 | `2×5` (`10-pin`) `2.54 mm` shrouded IDC box header | `BHD10PHZT` | [A-2939](https://www.taydaelectronics.com/10-pin-box-header-connector-2-54mm.html) | In Stock (97,639) | $0.14 | $0.14 | ULO Group; keyed/shrouded (`20.30 × 9.1 × 9.0 mm` shroud), `B.Cu` Eurorack power entry |
| `R1`, `R2` | 2 | `TUNE 1`, `TUNE 2` — Alpha 9 mm vertical pot `A100k` | `RD901F-40-15R1-A100K` | [A-1855](https://www.taydaelectronics.com/100k-ohm-logarithmic-taper-potentiometer-round-shaft-pcb-9mm.html) | In Stock (1,312) | $1.29 | $2.58 | Log/audio taper, `6.35 mm` smooth round shaft (`15 mm`), non-detent, `M7×0.75`; nut & washer included |
| `R3` | 1 | `TUNE DEPTH` — Alpha 9 mm vertical pot `B1M` | `RD901F-40-15R1-B1M` | [A-1882](https://www.taydaelectronics.com/1m-ohm-linear-taper-potentiometer-round-shaft-pcb-9mm.html) | In Stock (1,074) | $1.29 | $1.29 | Linear taper, `6.35 mm` smooth round shaft (`15 mm`), non-detent, `M7×0.75`; nut & washer included |
| `R4` | 1 | `TUNE DECAY` — Alpha 9 mm vertical pot `B250k` | `RD901F-40-15R1-B250K` | [A-1843](https://www.taydaelectronics.com/250k-ohm-linear-taper-potentiometer-round-shaft-pcb-9mm.html) | In Stock (975) | $1.29 | $1.29 | Linear taper, `6.35 mm` smooth round shaft (`15 mm`), non-detent, `M7×0.75`; nut & washer included |
| `R5` | 1 | `TUNE CV` — Alpha 9 mm vertical pot `B100k` | `RD901F-40-15R1-B100K-00D` | [A-1848](https://www.taydaelectronics.com/100k-ohm-linear-taper-potentiometer-round-shaft-pcb-9mm.html) | In Stock (3,166) | $1.29 | $1.29 | Linear taper, non-detent (`00D`), `6.35 mm` smooth round shaft (`15 mm`), `M7×0.75`; nut & washer included |
| `R6` | 1 | `DECAY` — Alpha 9 mm vertical pot `A500k` | `RD901F-40-15R1-A500K` | [A-1661](https://www.taydaelectronics.com/500k-ohm-logarithmic-taper-potentiometer-round-shaft-pcb-9mm.html) | In Stock (307) | $1.29 | $1.29 | Log/audio taper, `6.35 mm` smooth round shaft (`15 mm`), non-detent, `M7×0.75`; nut & washer included (**lower stock: 307**, restock Apr 2027) |
| `SW1`, `SW2` | 2 | `FM`, `SHAPE` — Sub-mini SPDT `ON-ON` toggle (`10-48`) | `2MS1T1B1M2QES` | [A-6087](https://www.taydaelectronics.com/sub-mini-toggle-switch-2m-series-spdt-on-on-pcb-pins.html) | In Stock (660) | $0.87 | $1.74 | Dailywell 2M series; `10/48 UNS-2A` bushing (`4.95 mm` mounting hole → `5.2 mm` drill), nuts & washers included |
| `SW3` | 1 | `TRIG` — `12×12×7.3 mm` tact switch (SPST-NO) | `TS-1112F` | [A-4812](https://www.taydaelectronics.com/tact-switch-12-12mm-7-3mm-through-hole-spst-no-4-pins.html) | In Stock (398,888) | $0.09 | $0.09 | `4.3 mm` body + `3.0 mm` stem (`3.8 × 3.8 mm` square stem); requires snap-on cap below |
| `XS1`–`XS5` | 5 | `3.5 mm` mono switched jack (`WQP-PJ398SM`) | `WQP-WQP518MA` | [A-7896](https://www.taydaelectronics.com/wqp-wqp518ma-3-5mm-mono-phone-jack-without-nut.html) | In Stock (13,229) | $0.39 | $1.95 | `9.0 × 10.5 × 9.0 mm`, `Ø6 mm` bushing; **sold without nut** — order 5× nuts below |

## Required Mating Hardware (Choose One Jack Nut Style; Red Tact Cap Locked)

| For | Qty/Board | Part | MPN | Tayda SKU | Stock (2026-11-30) | Unit (USD) | Ext. (USD) | Notes |
| --- | :---: | --- | --- | --- | --- | ---: | ---: | --- |
| `XS1`–`XS5` | 5 | Hex nut for `3.5 mm` jack | `W-QP-NUT-H` | [A-7899](https://www.taydaelectronics.com/hex-nut-for-3-5mm-phone-jack.html) | In Stock (3,499) | $0.04 | $0.20 | Standard hex nut (choose hex **or** knurled) |
| `XS1`–`XS5` | *(alt 5)* | Knurled nut for `3.5 mm` jack | `W-QP-NUT-K` | [A-7900](https://www.taydaelectronics.com/knurled-nut-for-3-5mm-phone-jack.html) | In Stock (6,990) | $0.04 | $0.20 | Alternative knurled nut |
| `SW3` | 1 | Round tact cap — **Red** | — | [A-4819](https://www.taydaelectronics.com/round-tactile-push-button-cap-red-color.html) | In Stock (3,999,998) | $0.08 | $0.08 | `Ø12.8 mm` retention flange / `Ø11.5 mm` upper OD / `7.6 mm` height (standardized, datasheet `A-4814.pdf`) |

## Cost Summary

| Configuration | Core THT | Mating Hardware | 1-Board Total | 5-Board Batch (No Spares) |
| --- | ---: | ---: | ---: | ---: |
| **Standard (`A-4819` Red Cap + 5× Jack Nuts)** | $12.49 | $0.28 | **$12.77** | **$63.85** |

*All SKUs have MOQ = 1. Totals exclude shipping and non-BOM items below.*

## Excluded & Non-BOM Items

- **Excluded (DNP / Not Stocked at Tayda)**: 15× Ronghe `RH-5001` miniature loop test points (`TP1`–`TP9`, `TP_ACC`, `TP_GND`, `TP_N12`, `TP_P12`, `TP_TRIG`, `TP_VCA`; `LCSC C5199801`, optional DNP — unstuffed `1.0 mm` PTH holes or wire loops work as bench alternatives).
- **Non-BOM Items (Source Alongside or Separately)**:
  - 6× set-screw knobs sized for **`6.35 mm` (`1/4"`) smooth round shafts** (`13–15 mm` skirt OD to fit `30.6 mm` pot column pitch and `~18.6 mm` diagonal clearance to center-staggered `FM`/`SHAPE` toggles).
  - 1× 10-to-16 pin Eurorack IDC ribbon power cable.
  - 4× M3 rack mounting screws + nylon washers.

## Mechanical & Sourcing Notes

- **`SW3` (`A-4812` + `A-4819` red cap) Cutout & Stack Height**: Tayda's series cap datasheet (`A-4814.pdf`) lists **`Ø11.5 mm` upper button OD**, **`Ø12.8 mm` bottom retention flange OD**, and **`7.6 mm` cap height**.
  - The locked **`12.0 mm` NPTH** faceplate cutout provides `0.25 mm` radial clearance around the `Ø11.5 mm` button while keeping the `Ø12.8 mm` retention flange reliably captive behind the panel.
  - Assembled switch + cap height (`4.3 mm` body + `3.0 mm` stem + `7.6 mm` cap minus stem engagement ≈ `11.9–12.5 mm`) sits close to the `10.5 mm standoff + 1.6 mm panel = 12.1 mm` PCB-to-panel stack — physically test-fit before freezing panel Gerbers.
- **`R6` (`A-1661`, `A500k`) Lower Stock Warning**: Tayda currently shows **`In Stock (307)`** for `A-1661` (`RD901F-40-15R1-A500K`) with next restock listed as **Apr 2027**. Stock is sufficient for 1-board and 5-board builds, but verify live inventory early before ordering larger batches.
- **`C19` (`A-933`) Footprint, Height & Alternates**: Primary WIMA `A-933` (`1µF 63V 5%`, `7.2 × 5.0 × 10.0 mm`, `5.0 mm` pitch) fits the `7.2 × 5.5 mm` KiCad footprint on `B.Cu` (`10.0 mm` height sits only `1.0 mm` taller than `J_PWR`'s `9.0 mm` shroud). In-stock drop-in `5.0 mm`-pitch `1µF 63V 5%` `7.2 × 5.0 × 10.0 mm` box film substitutes at Tayda are [A-8409](https://www.taydaelectronics.com/1uf-63v-5-kemet-polyester-film-box-type-capacitor-faratonic.html) (Faratronic `C241J105J2SA201`, In Stock 398,848, `$0.25`) and [A-4755](https://www.taydaelectronics.com/1uf-63v-5-kemet-polyester-film-box-type-capacitor.html) (KEMET `R82DC4100DQ60J`, In Stock 1,217, `$0.30`).
- **Potentiometer Shafts & Toggle Hardware**: All 6 Alpha `RD901F-40-15R1-*` SKUs (`A-1855`, `A-1882`, `A-1843`, `A-1848`, `A-1661`) use **`6.35 mm` (`1/4"`) smooth round metal shafts** (`15 mm` total length), non-detent rotation, and `M7×0.75` bushings (`7.2 mm` PTH GND drill, `11.0 mm` keepout) with nut and washer included. Both Dailywell `2MS1T1B1M2QES` toggles (`SW1`, `SW2`, `A-6087`) use **`10/48 UNS-2A`** bushings (`4.95 mm` mounting hole → `5.2 mm` PTH GND drill, `8.2 mm` keepout) and include nuts and washers.
- **Indicator LED (`D_TRIG`, `A-261`) Mounting — No Bezel**: **No LED bezel** is used — `D_TRIG` is mounted directly on the main PCB (`F.Cu`) with its `Ø3.0 mm` dome protruding proud through the **`3.2 mm` NPTH** faceplate hole sized for the LED body, restrained from behind by the LED's integral rear body flange (`~Ø3.8–4.0 mm`, within the `4.0 mm` keepout); dry-fit the panel across the `10.5 mm` standoff before soldering leads.
- **Hardware Inclusion Summary**: Potentiometers (`A-1855`, `A-1882`, `A-1843`, `A-1848`, `A-1661`) and toggles (`A-6087`) include nuts and washers; mono jacks (`A-7896`) **exclude nuts** and must be paired with `A-7899` (hex) or `A-7900` (knurled).
- **Bulk Electrolytics (`C4`, `C5`, `A-6764`)**: AISHI `EWH1VM470D11OT` (`47µF / 35V`, `105°C`, `5 × 11 mm`, `2.0 mm` pitch, `0.5 mm` leads) mounts on `B.Cu` using `CP_Radial_D5.0mm_P2.00mm` (`0.8 mm` PTH drills); `11.0 mm` body height extends `2.0 mm` taller than `J_PWR`'s `9.0 mm` shroud.

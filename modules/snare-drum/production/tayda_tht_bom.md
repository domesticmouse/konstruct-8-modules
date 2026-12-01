# Snare Drum — Tayda THT Hardware BOM

- **Sources**: [`modules/snare-drum/kicad/snare_drum.net`](../kicad/snare_drum.net), [`docs/specs/snare-drum.md`](../../../docs/specs/snare-drum.md), [`shared/circuits/parts.py`](../../../shared/circuits/parts.py)
- **Live Verification Date**: `2026-12-01` (`A-6764`; prior panel hardware `2026-11-29`, `taydaelectronics.com`, MOQ = 1 on all in-stock SKUs; re-check live stock and pricing before placing an order)
- **Scope**: 16 active manual THT components per board (11 core SKUs + 2 required mating hardware items: 5× jack nuts + 1× `A-4819` red tact cap), plus 1 optional DNP avalanche fallback (`VT2_THT`, `A-141`), excluding the 10× DNP `RH-5001` test points (`TP1`–`TP7`, `TP_P12`, `TP_N12`, `TP_GND`).

## Core THT Hardware (Per Board)

| Refs | Qty/Board | Part / Function | MPN | Tayda SKU | Stock | Unit (USD) | Ext. (USD) | Notes |
| --- | :---: | --- | --- | --- | --- | ---: | ---: | --- |
| `C6`, `C7` | 2 | `47µF` 35V 105°C radial electrolytic cap (`5 × 11 mm`, `2.0 mm` pitch) | `EWH1VM470D11OT` | [A-6764](https://www.taydaelectronics.com/47uf-35v-105c-aluminum-radial-electrolytic-capacitor-aishi.html) | In Stock (398,878; `2026-12-01`) | $0.06 | $0.12 | AISHI `WH Series`; `0.5 mm` leads fit `CP_Radial_D5.0mm_P2.00mm` (`0.8 mm` PTH drills) on `B.Cu` |
| `C10` | 1 | `1µF` 63V 5% WIMA MKS2 film cap (`5.0 mm` pitch) | `MKS2C041001F00JSSD` | [A-933](https://www.taydaelectronics.com/wima-mks2-1uf-63v-5-polyester-film-box-type-capacitor.html) | In Stock (2,727) | $0.69 | $0.69 | `7.2 × 5.0 × 10.0 mm`; fits `7.2 × 5.5 mm` footprint on `B.Cu` (netlist alt `A-3290` is **Out of Stock**; in-stock 63V 5% `7.2 × 5.0 × 10.0 mm` alts: `A-8409` $0.25, `A-4755` $0.30) |
| `D_TRIG` | 1 | `3 mm` Red Diffused LED (`TRIG`) | — | [A-261](https://www.taydaelectronics.com/led-3mm-red.html) | In Stock (3,988,415) | $0.02 | $0.02 | Confirmed Red Diffuse (`2.0–2.2V` Vf, `4,000–6,000 mcd`) |
| `J_PWR` | 1 | `2×5` (`10-pin`) `2.54 mm` shrouded IDC box header | `BHD10PHZT` | [A-2939](https://www.taydaelectronics.com/10-pin-box-header-connector-2-54mm.html) | In Stock (97,664) | $0.14 | $0.14 | ULO Group; keyed/shrouded (`9.0 mm` height), `B.Cu` Eurorack power entry |
| `R1` | 1 | `TUNE` — Alpha 9 mm vertical pot `B1k` | `RD901F-40-15R1-B1K` | [A-1841](https://www.taydaelectronics.com/1k-ohm-linear-taper-potentiometer-round-shaft-pcb-9mm.html) | In Stock (652) | $1.29 | $1.29 | `6.35 mm` round shaft (`15 mm`), non-detent, `M7×0.75`; nut & washer included |
| `R2` | 1 | `ATTACK` — Alpha 9 mm vertical pot `B5k` | `RD901F-40-15R1-B5K` | [A-1859](https://www.taydaelectronics.com/5k-ohm-linear-taper-potentiometer-round-shaft-pcb-9mm.html) | In Stock (824) | $1.29 | $1.29 | `6.35 mm` round shaft (`15 mm`), non-detent, `M7×0.75`; nut & washer included |
| `R3` | 1 | `DECAY` — Alpha 9 mm vertical pot `B250k` | `RD901F-40-15R1-B250K` | [A-1843](https://www.taydaelectronics.com/250k-ohm-linear-taper-potentiometer-round-shaft-pcb-9mm.html) | In Stock (975) | $1.29 | $1.29 | `6.35 mm` round shaft (`15 mm`), non-detent, `M7×0.75`; nut & washer included |
| `R4` | 1 | `TUNE CV` — Alpha 9 mm vertical pot `B100k` | `RD901F-40-15R1-B100K-00D` | [A-1848](https://www.taydaelectronics.com/100k-ohm-linear-taper-potentiometer-round-shaft-pcb-9mm.html) | In Stock (3,168) | $1.29 | $1.29 | Non-detent (`00D`), `6.35 mm` round shaft, `M7×0.75`; nut & washer included |
| `R5` | 1 | `SNAPPY` — Alpha 9 mm vertical pot `A100k` | `RD901F-40-15R1-A100K` | [A-1855](https://www.taydaelectronics.com/100k-ohm-logarithmic-taper-potentiometer-round-shaft-pcb-9mm.html) | In Stock (1,312) | $1.29 | $1.29 | Log/audio taper, `6.35 mm` round shaft, non-detent, `M7×0.75`; nut & washer included |
| `SW1` | 1 | `TRIG` — `12×12×7.3 mm` tact switch | `TS-1112F` | [A-4812](https://www.taydaelectronics.com/tact-switch-12-12mm-7-3mm-through-hole-spst-no-4-pins.html) | In Stock (398,888) | $0.09 | $0.09 | `3.8 × 3.8 mm` square stem; requires snap-on cap below |
| `XS1`–`XS5` | 5 | `3.5 mm` mono switched jack (`WQP-PJ398SM`) | `WQP-WQP518MA` | [A-7896](https://www.taydaelectronics.com/wqp-wqp518ma-3-5mm-mono-phone-jack-without-nut.html) | In Stock (13,229) | $0.39 | $1.95 | **Sold without nut** — order 5× nuts below |

## Required Mating Hardware (Choose One Jack Nut Style; Red Tact Cap Locked)

| For | Qty/Board | Part | MPN | Tayda SKU | Stock (2026-11-29) | Unit (USD) | Ext. (USD) | Notes |
| --- | :---: | --- | --- | --- | --- | ---: | ---: | --- |
| `XS1`–`XS5` | 5 | Hex nut for `3.5 mm` jack | `W-QP-NUT-H` | [A-7899](https://www.taydaelectronics.com/hex-nut-for-3-5mm-phone-jack.html) | In Stock (3,499) | $0.04 | $0.20 | Standard hex nut (choose hex **or** knurled) |
| `XS1`–`XS5` | *(alt 5)* | Knurled nut for `3.5 mm` jack | `W-QP-NUT-K` | [A-7900](https://www.taydaelectronics.com/knurled-nut-for-3-5mm-phone-jack.html) | In Stock (6,990) | $0.04 | $0.20 | Alternative knurled nut |
| `SW1` | 1 | Round tact cap — **Red** | — | [A-4819](https://www.taydaelectronics.com/round-tactile-push-button-cap-red-color.html) | In Stock (3,999,998) | $0.08 | $0.08 | `Ø12.8 mm` flange / `Ø11.5 mm` upper / `7.6 mm` height (standardized) |

## Optional DNP Hardware (Bench Fallback)

| Refs | Qty/Board | Part / Function | MPN | Tayda SKU | Stock (2026-11-29) | Unit (USD) | Ext. (USD) | Notes |
| --- | :---: | --- | --- | --- | --- | ---: | ---: | --- |
| `VT2_THT` | *(opt 1)* | `BC548B` TO-92 NPN (`B.Cu` avalanche fallback) | `BC548B` | [A-141](https://www.taydaelectronics.com/bc548-transistor-npn-30v-0-1a.html) | In Stock (3,988,883) | $0.04 | $0.04 | KEC; `TO-92` `1=C (NC), 2=B (GND), 3=E (NOISE_RAW)`; populate only if SMD `VT2` (`BC848B`) fails avalanche breakdown |

## Cost Summary

| Configuration | Core THT | Mating Hardware | 1-Board Total | 5-Board Batch (No Spares) |
| --- | ---: | ---: | ---: | ---: |
| **Standard (`A-4819` Red Cap + 5× Jack Nuts)** | $9.46 | $0.28 | **$9.74** | **$48.70** |

*All SKUs have MOQ = 1. Adding optional DNP fallback `VT2_THT` (`A-141`) adds `$0.04`/board (`$0.20` for 5 boards: `$9.78`/`$48.90`). Totals exclude shipping and non-BOM items below.*

## Excluded & Non-BOM Items

- **Excluded (DNP / Not Stocked at Tayda)**: 10× Ronghe `RH-5001` miniature loop test points (`TP1`–`TP7`, `TP_P12`, `TP_N12`, `TP_GND`; `LCSC C5199801`, optional DNP — unstuffed `1.0 mm` PTH holes or wire loops work as bench alternatives).
- **Non-BOM Items (Source Alongside or Separately)**:
  - 5× set-screw knobs sized for **`6.35 mm` (`1/4"`) smooth round shafts** (`13–15 mm` skirt OD to fit `25.0 mm` column / `22.0 mm` row pitch).
  - 1× 10-to-16 pin Eurorack IDC ribbon power cable.
  - 4× M3 rack mounting screws + nylon washers.

## Mechanical & Sourcing Notes

- **`SW1` (`A-4812` + `A-4819` red cap) Cutout & Stack Height**: Tayda's series cap datasheet (`A-4814.pdf`) lists **`Ø11.5 mm` upper button OD**, **`Ø12.8 mm` bottom retention flange OD**, and **`7.6 mm` cap height**.
  - `docs/specs/snare-drum.md` has been updated from the initial `~12.5 mm` draft to **`12.0 mm` NPTH** for `0.25 mm` radial clearance around the `Ø11.5 mm` button while keeping the `Ø12.8 mm` flange reliably captive behind the panel.
  - Assembled height (`4.3 mm` body + `3.0 mm` stem + `7.6 mm` cap minus stem engagement ≈ `11.9–12.5 mm`) sits close to the `10.5 mm standoff + 1.6 mm panel = 12.1 mm` stack — physically test-fit before freezing panel Gerbers.
- **`C10` (`A-933`) & OOS Netlist Alternate (`A-3290`)**: Primary WIMA `A-933` (`1µF 63V 5%`, `7.2 × 5.0 × 10.0 mm`, `5.0 mm` pitch) is **In Stock (2,727)** and fits the `7.2 × 5.5 mm` KiCad footprint on `B.Cu` (`10.0 mm` height sits only `1.0 mm` taller than `J_PWR`'s `9.0 mm` shroud). Referenced alternate `A-3290` (`1µF 50V 10%`) is currently **Out of Stock**; if `A-933` sells out, Tayda stocks drop-in `5.0 mm`-pitch `1µF 63V 5%` `7.2 × 5.0 × 10.0 mm` box film substitutes [A-8409](https://www.taydaelectronics.com/1uf-63v-5-kemet-polyester-film-box-type-capacitor-faratonic.html) (Faratronic `C241J105J2SA201`, In Stock 398,879, `$0.25`) and [A-4755](https://www.taydaelectronics.com/1uf-63v-5-kemet-polyester-film-box-type-capacitor.html) (KEMET `R82DC4100DQ60J`, In Stock 1,267, `$0.30`).
- **Potentiometer Shaft & Mounting Drill**: All 5 Alpha `RD901F-40-15R1-*` SKUs (`A-1841`, `A-1859`, `A-1843`, `A-1848`, `A-1855`) use **`6.35 mm` (`1/4"`) smooth round metal shafts** (`15 mm` total `L = 10 mm shaft + 5 mm bushing`), non-detent rotation, and `M7×0.75` bushings (`7.2 mm` PCB/panel drill in spec vs `7.5 mm` listed on Tayda; `M7` clears `7.2 mm`). All include 1× nut and 1× washer per datasheet drawing.
- **Indicator LED (`D_TRIG`, `A-261`) Mounting — No Bezel**: Mount directly on the main PCB (`F.Cu`) without a panel bezel so the `Ø3.0 mm` dome protrudes proud through the faceplate. Keep the **`3.2 mm` NPTH** faceplate hole sized closely for the `Ø3.0 mm` LED body; the LED's integral rear body flange (`~Ø3.8–4.0 mm`, within the `4.0 mm` keepout) restrains it behind the panel. Dry-fit the panel across the `10.5 mm` standoff before soldering leads.
- **Avalanche Fallback (`VT2_THT`, `A-141`) Pinout — Build Notes & THT Purchase List**: KEC `BC548B` (`A-141.pdf`) flat-face pinout `1=C, 2=B, 3=E` matches `snare_drum.net` (`1=NC, 2=GND, 3=NOISE_RAW` on `TO-92_Inline`). **Include `A-141` on the THT purchase list** as `$0.04` bench-fallback insurance and **call it out in the build notes** (leave unstuffed by default; test SMD `VT2` avalanche noise at `TP4` first, and only remove `VT2` and populate `VT2_THT` if the SMD batch fails breakdown).
- **Hardware Inclusion Summary**: Potentiometers (`A-1841`–`A-1855`) include nuts/washers; mono jacks (`A-7896`) **exclude nuts** and must be paired with `A-7899` or `A-7900`.
- **Bulk Electrolytics (`C6`, `C7`, `A-6764`)**: AISHI `EWH1VM470D11OT` (`47µF / 35V`, `105°C`, `5 × 11 mm`, `2.0 mm` pitch, `0.5 mm` leads) mounts on `B.Cu` using `CP_Radial_D5.0mm_P2.00mm` (`0.8 mm` PTH drills); `11.0 mm` body height extends `2.0 mm` taller than `J_PWR`'s `9.0 mm` shroud.

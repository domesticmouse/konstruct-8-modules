# Kick Drum — Tayda THT Hardware BOM

- **Sources**: [`modules/kick-drum/kicad/kick_drum.net`](../kicad/kick_drum.net), [`docs/specs/kick-drum.md`](../../../docs/specs/kick-drum.md), [`shared/circuits/parts.py`](../../../shared/circuits/parts.py)
- **Live Verification Date**: `2026-12-01` (`A-6764`; prior panel hardware `2026-11-29`, `taydaelectronics.com`, MOQ = 1 on all SKUs; re-check live stock and pricing before placing an order)
- **Scope**: All 19 active manual THT components per board (13 core SKUs + 5 required mating hardware/cap options), excluding the 9× `RH-5001` test points (`TP1`–`TP6`, `TP_P12`, `TP_N12`, `TP_GND`) already on hand.

## Core THT Hardware (Per Board)

| Refs | Qty/Board | Part / Function | MPN | Tayda SKU | Stock | Unit (USD) | Ext. (USD) | Notes |
| --- | :---: | --- | --- | --- | --- | ---: | ---: | --- |
| `C1`, `C2` | 2 | `47µF` 35V 105°C radial electrolytic cap (`5 × 11 mm`, `2.0 mm` pitch) | `EWH1VM470D11OT` | [A-6764](https://www.taydaelectronics.com/47uf-35v-105c-aluminum-radial-electrolytic-capacitor-aishi.html) | In Stock (398,878; `2026-12-01`) | $0.06 | $0.12 | AISHI `WH Series`; `0.5 mm` leads fit `CP_Radial_D5.0mm_P2.00mm` (`0.8 mm` PTH drills) on `B.Cu` |
| `C8A`, `C8B` | 2 | `220nF` 63V 5% WIMA MKS2 film cap (`5.0 mm` pitch) | `MKS2-.22/63/5T` (`MKS2C032201B00`) | [A-934](https://www.taydaelectronics.com/wima-mks2-0-22uf-63v-5-polyester-film-box-type-capacitor.html) | In Stock (2,297) | $0.39 | $0.78 | `7.2 × 3.0 × 7.5 mm`; fits `7.2 × 4.5 mm` footprint, clears `J_PWR` height |
| `D_TRIG` | 1 | `3 mm` Red Diffused LED (`TRIG`) | — | [A-261](https://www.taydaelectronics.com/led-3mm-red.html) | In Stock (3,988,415) | $0.02 | $0.02 | Confirmed Red Diffuse (`2.0–2.2V`, `4,000–6,000 mcd`); clear alt: `A-705` |
| `J_PWR` | 1 | `2×5` (`10-pin`) `2.54 mm` shrouded IDC box header | `BHD10PHZT` | [A-2939](https://www.taydaelectronics.com/10-pin-box-header-connector-2-54mm.html) | In Stock (97,664) | $0.14 | $0.14 | ULO Group; `B.Cu` Eurorack power entry |
| `R1` | 1 | `DECAY` — Alpha 9 mm vertical pot `B1M` | `RD901F-40-15R1-B1M` | [A-1882](https://www.taydaelectronics.com/1m-ohm-linear-taper-potentiometer-round-shaft-pcb-9mm.html) | In Stock (1,077) | $1.29 | $1.29 | 6.35 mm round shaft, M7×0.75; nut & washer included |
| `R2` | 1 | `PITCH` — Alpha 9 mm vertical pot `B250k` | `RD901F-40-15R1-B250K` | [A-1843](https://www.taydaelectronics.com/250k-ohm-linear-taper-potentiometer-round-shaft-pcb-9mm.html) | In Stock (975) | $1.29 | $1.29 | 6.35 mm round shaft, M7×0.75; nut & washer included |
| `R3`, `R5` | 2 | `PITCH CV`, `TUNE DECAY` — Alpha 9 mm pot `B100k` | `RD901F-40-15R1-B100K-00D` | [A-1848](https://www.taydaelectronics.com/100k-ohm-linear-taper-potentiometer-round-shaft-pcb-9mm.html) | In Stock (3,168) | $1.29 | $2.58 | Non-detent (`00D`), 6.35 mm round shaft; nut & washer included |
| `R4` | 1 | `TUNE DEPTH` — Alpha 9 mm vertical pot `B10k` | `RD901F-40-15R1-B10K` | [A-1847](https://www.taydaelectronics.com/10k-ohm-linear-taper-potentiometer-round-shaft-pcb-9mm.html) | In Stock (3,967) | $1.29 | $1.29 | Non-detent (center-detent sibling is `A-8401`); nut & washer included |
| `R6` | 1 | `TONE` — Alpha 9 mm vertical pot `B50k` | `RD901F-40-15R1-B50K` | [A-1858](https://www.taydaelectronics.com/50k-ohm-linear-taper-potentiometer-round-shaft-pcb-9mm.html) | In Stock (1,509) | $1.29 | $1.29 | 6.35 mm round shaft, M7×0.75; nut & washer included |
| `R7` | 1 | `DISTORTION` — Alpha 9 mm vertical pot `A100k` | `RD901F-40-15R1-A100K` | [A-1855](https://www.taydaelectronics.com/100k-ohm-logarithmic-taper-potentiometer-round-shaft-pcb-9mm.html) | In Stock (1,312) | $1.29 | $1.29 | Log/audio taper, 6.35 mm round shaft; nut & washer included |
| `SW1` | 1 | `SWEEP` — Dailywell `2MS1` SPDT `ON-ON` toggle | `2MS1T1B1M2QES` | [A-6087](https://www.taydaelectronics.com/sub-mini-toggle-switch-2m-series-spdt-on-on-pcb-pins.html) | In Stock (660) | $0.87 | $0.87 | 10-48 UNS-2A bushing (4.95 mm hole); nuts & washers included |
| `SW2` | 1 | `TRIG` — `12×12×7.3 mm` tact switch | `TS-1112F` | [A-4812](https://www.taydaelectronics.com/tact-switch-12-12mm-7-3mm-through-hole-spst-no-4-pins.html) | In Stock (398,888) | $0.09 | $0.09 | 3.8×3.8 mm square stem; pair with **Red Cap `A-4819`** below |
| `XS1`–`XS4` | 4 | `3.5 mm` mono switched jack (`WQP-PJ398SM`) | `WQP-WQP518MA` | [A-7896](https://www.taydaelectronics.com/wqp-wqp518ma-3-5mm-mono-phone-jack-without-nut.html) | In Stock (13,229) | $0.39 | $1.56 | **Sold without nut** — order 4× nuts below |

## Required Mating Hardware (Selected & Alternative Options)

| For | Qty/Board | Part | MPN | Tayda SKU | Stock (2026-11-29) | Unit (USD) | Ext. (USD) | Notes |
| --- | :---: | --- | --- | --- | --- | ---: | ---: | --- |
| `XS1`–`XS4` | 4 | Hex nut for `3.5 mm` jack | `W-QP-NUT-H` | [A-7899](https://www.taydaelectronics.com/hex-nut-for-3-5mm-phone-jack.html) | In Stock (3,499) | $0.04 | $0.16 | Standard hex nut (choose hex **or** knurled) |
| `XS1`–`XS4` | *(alt 4)* | Knurled nut for `3.5 mm` jack | `W-QP-NUT-K` | [A-7900](https://www.taydaelectronics.com/knurled-nut-for-3-5mm-phone-jack.html) | In Stock (6,990) | $0.04 | $0.16 | Alternative knurled nut |
| `SW2` | **1** | **Round tact cap — Red *(Selected)*** | — | [A-4819](https://www.taydaelectronics.com/round-tactile-push-button-cap-red-color.html) | In Stock (3,999,998) | $0.08 | $0.08 | **Selected**; Ø12.8 mm flange / Ø11.5 mm upper / 7.6 mm height |
| `SW2` | *(alt 1)* | Round tact cap — Black | — | [A-4814](https://www.taydaelectronics.com/42069-dup-tact-switch-smd-12-12mm-7-3mm-through-hole-spst-no-4-pins.html) | In Stock (398,888) | $0.06 | $0.06 | Alternative color |
| `SW2` | *(alt 1)* | Round tact cap — White | — | [A-4817](https://www.taydaelectronics.com/round-tactile-push-button-cap-white-color.html) | In Stock (398,888) | $0.08 | $0.08 | Alternative color |

## Cost Summary

| Configuration | Core THT | Mating Hardware | 1-Board Total | 5-Board Batch (No Spares) |
| --- | ---: | ---: | ---: | ---: |
| **Selected: Red Tact Cap (`A-4819`)** | $12.61 | $0.24 | **$12.85** | **$64.25** |
| **Alt: Black Tact Cap (`A-4814`)** | $12.61 | $0.22 | **$12.83** | **$64.15** |
| **Alt: White Tact Cap (`A-4817`)** | $12.61 | $0.24 | **$12.85** | **$64.25** |

*All SKUs have MOQ = 1. Totals exclude shipping and non-BOM items below.*

## Excluded & Non-BOM Items

- **Excluded (On Hand)**: 9× Ronghe `RH-5001` miniature loop test points (`TP1`–`TP6`, `TP_P12`, `TP_N12`, `TP_GND`).
- **Non-BOM Items (Source Alongside or Separately)**:
  - 7× set-screw knobs sized for **6.35 mm (1/4") smooth round shafts** (`13–15 mm` skirt OD to fit `25.0 mm` column / `22.0 mm` row pitch).
  - 1× 10-to-16 pin Eurorack IDC ribbon power cable.
  - 4× M3 rack mounting screws + nylon washers.

## Mechanical & Sourcing Notes

- **`SW2` (`A-4812` + `A-4814`/`A-4817`/`A-4819`) Cutout & Stack Height**: Tayda's cap datasheet (`A-4814.pdf`) lists **`Ø11.5 mm` upper button OD**, **`Ø12.8 mm` bottom flange OD**, and **`7.6 mm` cap height**.
  - Tighten the front-panel cutout from `12.5 mm` to **`12.0 mm`** for `0.25 mm` radial clearance around the `Ø11.5 mm` button while keeping the `Ø12.8 mm` flange captive behind the panel.
  - Assembled height (`4.3 mm` body + `3.0 mm` stem + `7.6 mm` cap minus stem engagement ≈ `11.9–12.5 mm`) is close to the `10.5 mm standoff + 1.6 mm panel = 12.1 mm` stack — physically test-fit before freezing panel Gerbers.
- **Potentiometer Shaft & Mounting Drill**: All 6 Alpha `RD901F-40-15R1-*` SKUs use **6.35 mm (1/4") smooth round metal shafts** (require set-screw knobs, not 6.0 mm or T18 knurled) and M7×0.75 bushings (`7.2 mm` PCB/panel drill in spec vs `7.5 mm` listed on Tayda). All include nut & washer.
- **Indicator LED (`D_TRIG`, `A-261`) Mounting — No Bezel**: Mount directly on the main PCB (`F.Cu`) without a panel bezel so the `Ø3.0 mm` dome protrudes proud through the faceplate. Keep the **`3.2 mm` NPTH** faceplate hole sized closely for the `Ø3.0 mm` LED body; the LED's integral rear body flange (`~Ø3.8–4.0 mm`, within the `4.0 mm` keepout) restrains it behind the panel. Dry-fit the panel across the `10.5 mm` standoff before soldering leads.
- **Hardware Inclusion Summary**: Potentiometers (`A-1882`–`A-1855`) and toggle (`A-6087`) include nuts/washers; mono jacks (`A-7896`) **exclude nuts** and must be paired with `A-7899` or `A-7900`.
- **Bulk Electrolytics (`C1`, `C2`, `A-6764`)**: AISHI `EWH1VM470D11OT` (`47µF / 35V`, `105°C`, `5 × 11 mm`, `2.0 mm` pitch, `0.5 mm` leads) mounts on `B.Cu` using `CP_Radial_D5.0mm_P2.00mm` (`0.8 mm` PTH drills); `11.0 mm` body height extends `2.0 mm` taller than `J_PWR`'s `9.0 mm` shroud (well clear inside standard Eurorack skiffs).

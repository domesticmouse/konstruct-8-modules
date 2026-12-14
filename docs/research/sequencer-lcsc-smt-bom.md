# Sequencer Main Board (`B.Cu`) SMT BOM — LCSC / JLCPCB Stock, Pricing & Classification Audit

**Ticket:** `domesticmouse/konstruct-8-modules#64`  
**Map:** `domesticmouse/konstruct-8-modules#63` (*Drum Sequencer — 34 HP SMT Design Spec*)  
**Branch:** `research/sequencer-lcsc-smt-bom`  
**Primary Sources Queried:**
- JLCPCB assembly inventory & classification: `https://jlcsearch.tscircuit.com/api/search` (live query, 2026-12-14)
- LCSC direct product detail, stock, price ladders & datasheet PDFs: `https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=<Cxxxxx>` (live query, 2026-12-14)
- Repository BOM baseline & schematic: [`shared/circuits/parts.py`](../../shared/circuits/parts.py), [`schematics/drum-sequencer.md`](../../schematics/drum-sequencer.md), [`docs/standards/shared-module-standards.md`](../standards/shared-module-standards.md)
- JLCPCB Economic PCBA feeder fee policy: **Basic** = `$0`, **Preferred Extended** = `$0`, **Extended** = `$3.00` per unique part type per assembly job.

---

## Executive Summary & Recommended SMT BOM

With **only 3 Extended IC parts** (`CD4015BM96`, `CD4520BM96`, `TL074HIDR`), the entire **Sequencer** `B.Cu` SMT BOM incurs just **`$9.00` total JLCPCB Extended feeder fees** per PCBA order (saving `$6.00` on BJTs, `$3.00` on `1µF` caps, `$3.00` on `47µF` bulk electrolytics, and `$0` on `20k` / `2.2M` resistors):

| # | Role | Qty / Board | Recommended Part | LCSC # | Package | JLCPCB Class | Feeder Fee | JLCPCB Stock | Unit Price (JLCPCB) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1a | Dual 4-Bit Shift Register (`DD1`–`DD8`) | `8×` | TI `CD4015BM96` | `C2870719` | `SOIC-16` | **Extended** | `$3.00` | `11,316` | `$0.5016` |
| 1b | Dual 4-Bit Binary Counter (`DA4`) | `1×` | TI `CD4520BM96` | `C2653014` | `SOIC-16` | **Extended** | `$3.00` | `1,306` | `$0.6622` |
| 2 | Quad Op-Amp (`DA1`–`DA3`, unified quad) | `3×` | TI `TL074HIDR` | `C2878713` | `SOIC-14` | **Extended** | `$3.00` | `2,386` | `$0.2562` |
| 3a | General-Purpose NPN BJT (`VT*`) | `20×` | JSCJ `MMBT3904` | `C20526` | `SOT-23` | **Basic** | `$0.00` | `3,491,157` | `$0.0117` |
| 3b | General-Purpose PNP BJT (`VT*`) | `9×` | R+O `MMBT3906` | `C7420354` | `SOT-23` | **Preferred Ext.** | `$0.00` | `452,204` | `$0.0118` |
| 4a | 4-Bit DAC Bit-1 Resistor (`20k 1%`) | `4×` | UNI-ROYAL `0603WAF2002T5E` | `C4184` | `0603` | **Basic** | `$0.00` | `2,807,100`* | `$0.0022` |
| 4b | LFO Sync Pulldown (`2.2M 1%`, bonus) | `2×` | UNI-ROYAL `0603WAF2204T5E` | `C22938` | `0603` | **Preferred Ext.** | `$0.00` | `122,546` | `$0.0024` |
| 5 | `1µF / 50V` X7R MLCC (`C1,C6,C11,C24,C26`) | `5×` | Samsung `CL31B105KBHNNNE` | `C1848` | `1206` | **Basic** | `$0.00` | `784,538` | `$0.0492` |
| 6 | `47µF / 35V` Rail Bulk Cap (`C4`, `C5`) | `2×` | **Manual THT** AISHI `EWH1VM470D11OT` | `Tayda A-6764` | `THT D5×11` | **Manual THT** | `$0.00` | Repo standard | `~$0.06`–`$0.10` |

*\*`jlcsearch` general search omits numeric `stock` on `C4184`; value shown is live LCSC warehouse stock from `wmsc.lcsc.com`.*

---

## 1. CMOS Shift Registers & Clock Divider (`CD4015BM`, `CD4520BM`, `CD4040BM`)

No `CD4015`, `CD4520`, or `CD4040` variant is JLCPCB Basic or Preferred Extended; all are **Extended (`$3.00` feeder fee)**.

| Part | Manufacturer | LCSC # | Package | Class | JLCPCB Stock | LCSC Stock | JLCPCB Price | LCSC Price Ladder | Supply Range | Datasheet |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **`CD4015BM96`** | Texas Instruments | **`C2870719`** | `SOIC-16` | Extended | **`11,316`** | `10,153` | `$0.5016` | `$0.4666` (1+) / `$0.3657` (10+) | `3V–18V` | [PDF](https://datasheet.lcsc.com/datasheet/pdf/cf5a6a7b89d7af4be89ee0785cbf815d.pdf?productCode=C2870719) |
| `HEF4015BT,653` | Nexperia | `C79999` | `SOIC-16` | Extended | `2,546` | `2,536` | `$0.3743` | `$0.4401` (1+) / `$0.3475` (10+) | `4.5V–15.5V` | [PDF](https://datasheet.lcsc.com/datasheet/pdf/835cb3a65b3b1db4f2a3d553e65501a0.pdf?productCode=C79999) |
| `CD4015BM(LX)` | lingxingic | `C22390235` | `SOP-16` | Extended | `3,991` | `3,990` | `$0.2462` | `$0.2603` (5+) / `$0.2053` (50+) | `3V–18V` | [PDF](https://datasheet.lcsc.com/datasheet/pdf/9268378c8873f752e503f34a7d7fea42.pdf?productCode=C22390235) |
| **`CD4520BM96`** | Texas Instruments | **`C2653014`** | `SOIC-16` | Extended | **`1,306`** | `1,306` | `$0.6622` | `$0.7255` (1+) / `$0.6214` (10+) | `3V–18V` | [PDF](https://datasheet.lcsc.com/datasheet/pdf/2f80f6a9ebd55d9edef55f0e08483cd4.pdf?productCode=C2653014) |
| `CD4520BM(LX)` | lingxingic | `C24833637` | `SOP-16` | Extended | `54` | — | `$0.1885` | — | — | Low stock; avoid |
| `CD4040BM96` *(fallback)* | Texas Instruments | `C353974` | `SOIC-16` | Extended | `4,434` | `4,271` | `$0.7029` | `$0.7420` (1+) / `$0.6118` (10+) | `3V–18V` | [PDF](https://datasheet.lcsc.com/datasheet/pdf/3e892d9011f381bbc0f556c488cb3081.pdf?productCode=C353974) |
| `CD4040BM` *(tube)* | Texas Instruments | `C44240` | `SOIC-16` | Extended | `12` | `12` | `$0.7131` | `$0.8210` (1+) | `3V–18V` | Avoid (low stock) |

### Findings & Recommendation
- **`CD4015BM` (`8×`/board):** TI **`CD4015BM96` (`C2870719`)** is deeply stocked (`11,316` pcs at JLCPCB) at `$0.5016` (`~$4.01`/board). Nexperia **`HEF4015BT,653` (`C79999`)** is a pin-compatible Tier-1 second source (`2,546` pcs, `$0.3743`, saving `~$1.02`/board while rated `4.5V–15.5V`, fully compatible with `+12V` single-rail logic).
- **`CD4520BM` (`1×`/board):** TI **`CD4520BM96` (`C2653014`)** is **in stock (`1,306` pcs)** at `$0.6622` — no shortage risk for prototype or small-batch production. Note that `HEF4520BT` has `0` hits in JLCPCB/jlcsearch.
- **`CD4040BM` Fallback:** TI **`CD4040BM96` (`C353974`)** has strong stock (`4,434` pcs, `$0.7029`), **but is NOT pin-compatible** with `CD4520BM` (`CD4040` is a 12-stage falling-edge ripple counter vs. `CD4520`'s dual 4-bit synchronous rising-edge counter). Because `CD4520BM96` (`C2653014`) has `1,306` pcs in stock, design directly for `CD4520BM96` and keep `CD4040BM96` (`C353974`) documented strictly as a future PCB re-spin contingency.

---

## 2. Quad Op-Amp (`TL074HIDR` vs. `TL074IDR` / `TL074CDR`)

All `SOIC-14` `TL074` variants are **Extended (`$3.00` feeder fee)**. Using `3×` quad `TL074H` (replacing the Reference schematic's `2× TL074 + 1× TL072`) follows [`docs/standards/shared-module-standards.md`](../standards/shared-module-standards.md) §5.2 and avoids a second `$3.00` Extended fee for a `TL072`.

| Part | Manufacturer | LCSC # | Package | Class | JLCPCB Stock | LCSC Stock | JLCPCB Price | LCSC Price (5+) | Temp Range / Notes | Datasheet |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **`TL074HIDR`** *(repo std)* | Texas Instruments | **`C2878713`** | `SOIC-14` | Extended | **`2,386`** | `2,190` | **`$0.2562`** | `$0.2779` | `-40°C..+125°C`, `±20V` max, `20 V/µs`, `1 mV` Vos, no phase inversion | [PDF](https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=C2878713) |
| `TL074CDR` *(fallback)* | Texas Instruments | `C12594` | `SOIC-14` | Extended | **`155,345`** | `155,170` | `$0.2762` | `$0.2056` | `0°C..+70°C`, classic JFET `±15V` | [PDF](https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=C12594) |
| `TL074IDR` | Texas Instruments | `C6964` | `SOIC-14` | Extended | `1,647` | `1,615` | `$1.1189` | `$0.1753` | `-40°C..+85°C`; heavy JLCPCB PCBA markup (`4.4×` `TL074HIDR`) | [PDF](https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=C6964) |
| `TL074CDT` | STMicroelectronics | `C6963` | `SOIC-14` | Extended | `55,016` | `54,975` | `$0.2408` | `$0.2011` | `0°C..+70°C`, classic JFET | [PDF](https://datasheet.lcsc.com/datasheet/pdf/475e19052269534af7d6332d06248e5f.pdf?productCode=C6963) |
| `TL074IDT` | STMicroelectronics | `C107644` | `SOIC-14` | Extended | `10,713` | `10,710` | `$0.3620` | `$0.2927` | `-40°C..+125°C`, classic JFET | [PDF](https://datasheet.lcsc.com/datasheet/pdf/475e19052269534af7d6332d06248e5f.pdf?productCode=C107644) |

### Findings & Recommendation
- **Keep repo standard TI `TL074HIDR` (`C2878713`)**: It is in healthy stock (`2,386` pcs), is **cheaper** on JLCPCB PCBA (`$0.2562`) than both `TL074CDR` (`$0.2762`) and `TL074IDR` (`$1.1189`), and eliminates JFET phase-inversion risk on the clock comparator (`DA2B`) and LFO Schmitt triggers (`DA1B`/`DA1C`).
- **Fallback:** TI `TL074CDR` (`C12594`, `155,345` pcs) is the highest-stock pin-compatible drop-in fallback. Avoid `TL074IDR` (`C6964`) on JLCPCB PCBA due to its `$1.1189` assembly price.

---

## 3. `SOT-23` NPN / PNP Transistor Pairs (`MMBT3904`/`MMBT3906` vs. `BC847B`/`BC857B` vs. `BC848B`/`BC858B`)

In the **Sequencer** (`EDUDRSQ3.sch`), all 29 BJTs (`VT1`–`VT29`) operate as digital switches (step-entry/clear gates, LFO hard-sync reset), LED drivers, or emitter-follower buffers (`0V..+12V` or clamped `±6V`). None are matched differential pairs or avalanche noise sources, and all candidates share the standard `SOT-23` pinout (`1=B, 2=E, 3=C`).

| Pair / Part | Polarity | Manufacturer | LCSC # | JLCPCB Class | Feeder Fee | JLCPCB Stock | LCSC Stock | JLCPCB Price | Specs (`V_CEO`, `I_C`, `hFE`) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **`MMBT3904`** | NPN | JSCJ | **`C20526`** | **Basic** | **`$0.00`** | **`3,491,157`** | `2,996,250` | `$0.0117` | `40V`, `200 mA`, `hFE 100–300` |
| `MMBT3904` | NPN | R+O | `C7420353` | **Preferred Ext.** | **`$0.00`** | `6,883,599` | `6,875,200` | `$0.0162` | `40V`, `200 mA`, `hFE 100–300` |
| **`MMBT3906`** | PNP | R+O | **`C7420354`** | **Preferred Ext.** | **`$0.00`** | **`452,204`** | `433,050` | `$0.0118` | `40V`, `200 mA`, `hFE 100–300` |
| `MMBT3906` | PNP | JSCJ | `C2143` | Extended | `$3.00` | `230,448` | `226,750` | `$0.0116` | `40V`, `200 mA`, `hFE 100–300` |
| `BC847B` | NPN | R+O | `C20069135` | **Preferred Ext.** | `$0.00` | `91,132` | `91,100` | `$0.0133` | `45V`, `100 mA`, `B` bin (`200–450`) |
| `BC847B,215` | NPN | Nexperia | `C57668` | Extended | `$3.00` | `507,137` | `499,850` | `$0.0086` | `45V`, `100 mA`, `B` bin (`200–450`) |
| `BC857B,215` | PNP | Nexperia | `C59205` | Extended | `$3.00` | `46,926` | `45,850` | `$0.0246` | `45V`, `100 mA`, `B` bin (`220–475`) |
| `BC847C` / `BC857C` *(alt)* | NPN / PNP | R+O | `C7420337` / `C20069137` | **Preferred Ext.** | **`$0.00` pair** | `283,803` / `28,025` | — | `$0.0127` / `$0.0141` | `45V`, `100 mA`, `C` bin (`420–800`) |
| `BC848B` *(repo std)* | NPN | Hottech | `C181142` | Extended | `$3.00` | `4,696` | `4,650` | `$0.0132` | `30V`, `100 mA`, `B` bin (`200–450`) |
| `BC848B,215` | NPN | Nexperia | `C88013` | Extended | `$3.00` | `310,579` | `310,550` | `$0.0187` | `30V`, `100 mA`, `B` bin (`200–450`) |
| `BC858B` *(repo std)* | PNP | Hottech | `C181148` | Extended | `$3.00` | `1,694` | `1,650` | `$0.0157` | `30V`, `100 mA`, `B` bin (`220–475`) |
| `BC858B` | PNP | BORN | `C7461206` | Extended | `$3.00` | `18,102` | `17,250` | `$0.0120` | `30V`, `100 mA`, `B` bin (`220–475`) |
| `SS8050` / `SS8550` *(strict Basic)* | NPN / PNP | JSCJ | `C2150` / `C8542` | **Basic** | **`$0.00` pair** | `2.71M` / `1.10M` | — | `$0.0155` / `$0.0157` | `25V`, `1.5A`, `hFE 200–350` |

### Findings & Recommendation
- **Critical finding on `MMBT3906`:** There is **no JLCPCB Basic `MMBT3906`** (`C2143` is Extended), **but R+O `MMBT3906` (`C7420354`) is Preferred Extended**, which carries a **`$0.00` feeder fee** on JLCPCB Economic PCBA and has `452,204` pcs in stock.
- **Recommended Pair:** **`MMBT3904` (`C20526`, Basic, `$0` fee) + `MMBT3906` (`C7420354`, Preferred Extended, `$0` fee)** (or matched R+O Preferred pair `C7420353` + `C7420354`, both `$0` fee). This delivers `40V` `V_CEO` headroom, `452k–6.88M` stock, and **`$0.00` total feeder fees** — saving **`$6.00`** vs. the repo `BC848B`/`BC858B` pair (`C181142`/`C181148`) and **`$3.00`** vs. `BC847B`/`BC857B` (`C20069135`/`C59205`, since no Basic or Preferred `BC857B` exists).
- **Note on `BC847C`/`BC857C`:** If `BC`-series `45V` / high-`hFE` (`C` bin) parts are ever preferred, R+O `C7420337` + `C20069137` are both Preferred Extended (`$0` fee). If strict Basic-only status without Preferred Extended is ever required, `SS8050` (`C2150`) + `SS8550` (`C8542`) are both Basic, though limited to `25V` `V_CEO`.

---

## 4. `0603` `20k` `1%` Resistor (`C4184` Basic Status vs. Consolidating to `22k`)

The **Sequencer** uses `20k` in four positions (`R38`, `R42`, `R82`, `R86` — bit-1 of each **Track**'s 4-bit binary-weighted stepped-CV DAC: `10k` / `20k` / `39k` / `82k`).

| Value | MPN | Manufacturer | LCSC # | Package | JLCPCB Class | Feeder Fee | LCSC Stock | JLCPCB Price | LCSC Price (100+) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **`20kΩ ±1%`** | **`0603WAF2002T5E`** | UNI-ROYAL | **`C4184`** | `0603` | **Basic** | **`$0.00`** | **`2,807,100`** | `$0.0022` | `$0.0017` |
| `22kΩ ±1%` *(in `parts.py`)* | `0603WAF2202T5E` | UNI-ROYAL | `C31850` | `0603` | **Basic** | `$0.00` | `1,038,300` | `$0.0042` | `$0.0021` |
| `2.2MΩ ±1%` *(bonus: `R100`/`R101`)* | `0603WAF2204T5E` | UNI-ROYAL | `C22938` | `0603` | **Preferred Ext.** | **`$0.00`** | `122,546` *(JLCPCB)* | `$0.0024` | — |

### Findings & Recommendation
- **`C4184` (`20kΩ ±1%`) is confirmed JLCPCB Basic (`$0.00` fee)** with `2.81M` pcs in LCSC stock and is actually cheaper per resistor than `C31850` (`22kΩ`).
- **Do NOT consolidate to `22k`:** Consolidating `20k` → `22k` saves `$0.00` in feeder fees while introducing a `+10%` weighting error on bit-1 of all four **Track** stepped-CV DACs. Add `"20k": CatalogSpec("C4184", "0603WAF2002T5E", "UNI-ROYAL", "Basic")` (and `"2.2M": CatalogSpec("C22938", "0603WAF2204T5E", "UNI-ROYAL", "Preferred Extended")` for `R100`/`R101`) to `R_0603_CATALOG` in [`shared/circuits/parts.py`](../../shared/circuits/parts.py).

---

## 5. `1206` `1µF / 50V` X7R MLCC vs. Manual THT `WIMA MKS2` (LFO Linearity on `C6`/`C24`)

The **Sequencer** uses `5×` `1µF` capacitors: `C1` (internal clock relaxation oscillator), `C6`/`C24` (`LFO 1` & `LFO 2` inverting integrator caps, swinging `±5.6V` / `~±6V`), and `C11`/`C26` (`LFO 1` & `LFO 2` unipolar DC-restorer coupling caps).

| Part | Manufacturer | LCSC # | Package | Spec | JLCPCB Class | Feeder Fee | JLCPCB Stock | LCSC Stock | JLCPCB Price | Datasheet |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **`CL31B105KBHNNNE`** | Samsung Electro-Mechanics | **`C1848`** | `1206` | `1µF 50V X7R ±10%` | **Basic** | **`$0.00`** | **`784,538`** | `224,970` | `$0.0492` | [PDF](https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C1848) |
| `1206B105K500NT` | FH | `C90539` | `1206` | `1µF 50V X7R ±10%` | Extended | `$3.00` | `808,141` | `792,120` | `$0.0515` | [PDF](https://datasheet.lcsc.com/datasheet/pdf/09fe2daf22580a99fa7fea93ccb20fb7.pdf?productCode=C90539) |
| `CC1206JKX7R9BB105` | YAGEO | `C527273` | `1206` | `1µF 50V X7R ±5%` | Extended | `$3.00` | `2,015` | `2,010` | `$0.0464` | [PDF](https://datasheet.lcsc.com/datasheet/pdf/23ccee80ee542e7cf156a772bb589942.pdf?productCode=C527273) |
| `MKS2` `1µF / 63V` *(THT)* | WIMA | `Tayda A-933` | `THT P5.0mm` | `1µF 63V PET ±5%` | Manual THT | `$0.00` | Repo standard | — | `~$0.45`–`$0.60` | — |

### DC-Bias & LFO Triangle Linearity Analysis (`C6` / `C24`)
- **Non-critical sites (`C1`, `C11`, `C26`):** Neither the relaxation clock oscillator (`C1`) nor the diode DC-restorer coupling caps (`C11`, `C26`) depend on zero voltage coefficient. **`C1848` (`CL31B105KBHNNNE`, Basic, `$0` fee) is an unambiguous win.**
- **LFO integrator sites (`C6`, `C24`):**
  - Across `±5.6V` (`~±6V`), a `50V`-rated `1206` (`1.6 mm` thick) Samsung X7R MLCC operates at only `~12%` of its rated voltage. In this low-field region, `CL31B105KBHNNNE` exhibits only **`~1%–3%` capacitance drop at `6V` DC bias** (effective `C ≈ 0.97–0.99 µF`; severe X7R roll-off of `30%–50%` only occurs above `20V–30V`).
  - Because `dV/dt = I / C(V)`, a `1%–3%` capacitance dip near the `±5.6V` peaks produces at most a **`1%–3%` ramp-slope acceleration** at the triangle tips — completely imperceptible on a modulation LFO driving drum CV inputs, with zero microphonic audio path involved.
  - Compared against manual THT `WIMA MKS2` (`Tayda A-933`), `C1848` saves `~$1.00`/board in Tayda film cap cost, eliminates `2×` manual `B.Cu` THT parts (`7.2 × 4.5 mm` each), and adds **`$0.00`** JLCPCB feeder fee (reusing the same Basic reel as `C1`/`C11`/`C26`).
- **Recommendation:** Standardize all five `1µF` sites (`C1`, `C6`, `C11`, `C24`, `C26`) on **`C1848` (`CL31B105KBHNNNE`, `1206` `1µF / 50V` X7R, JLCPCB Basic, `$0` fee)** and add `"1uF"` to `C_1206_X7R_CATALOG` in `shared/circuits/parts.py`. (Optionally document `WIMA MKS2` `Tayda A-933` only as a note if a builder ever wants zero-VC film caps on `C6`/`C24`.)

---

## 6. SMD Aluminum Electrolytic `47µF / 35V` vs. Manual THT `Tayda A-6764` (`C4`, `C5`)

**No JLCPCB Basic or Preferred Extended `47µF / 35V` SMD aluminum electrolytic exists.** Every SMD option incurs a **`$3.00` Extended feeder fee**.

| Part | Manufacturer | LCSC # | Package | Temp / Life | JLCPCB Class | Feeder Fee | JLCPCB Stock | LCSC Stock | JLCPCB Price | Datasheet |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `RVT47UF35V67RV0039` | KNSCHA | `C2836440` | `SMD D6.3×L5.4mm` | `105°C / 2000h` | Extended | `$3.00` | `239,853` | `225,260` | `$0.0343` | [PDF](https://datasheet.lcsc.com/datasheet/pdf/debcdf4d223094869e826280eda8fffc.pdf?productCode=C2836440) |
| `RVT1V470M0605` | ROQANG | `C72522` | `SMD D6.3×L5.4mm` | `105°C / 2000h` | Extended | `$3.00` | `122,882` | `122,820` | `$0.0302` | [PDF](https://datasheet.lcsc.com/datasheet/pdf/28b7f65130241c48e650f325ce318c84.pdf?productCode=C72522) |
| `VEJ470M1VTR-0607` | Lelon | `C122665` | `SMD D6.3×L7.7mm` | `105°C / 2000h` | Extended | `$3.00` | `11,911` | `11,900` | `$0.0751` | [PDF](https://datasheet.lcsc.com/datasheet/pdf/5b4e26d071080c3c77f4a525e7e5d72e.pdf?productCode=C122665) |
| `RYRVT35V47UF6*7` | Honor Elec | `C48970784` | `SMD D6.3×L7.7mm` | `105°C / 2000h` | Extended | `$3.00` | `3,050` | `2,900` | `$0.0241` | [PDF](https://datasheet.lcsc.com/datasheet/pdf/7405830559aa8767551ce61289c1bd03.pdf?productCode=C48970784) |
| **`EWH1VM470D11OT`** *(repo std)* | **AISHI** | **`Tayda A-6764`** | `THT D5.0×L11mm, P2.0` | `105°C` | **Manual THT** | **`$0.00`** | Repo standard | — | `~$0.06`–`$0.10` | — |

### Findings & Recommendation
- **Keep repo standard manual THT `Tayda A-6764` (`c_elec_47u_35v`):** Because no Basic or Preferred `47µF / 35V` SMD electrolytic exists, switching `C4`/`C5` to SMD adds a **`$3.00` Extended feeder fee** to save soldering just 2 radial caps that sit directly next to the manual THT `J_PWR` `2×5` IDC header (on a board that already has ~40+ manual THT panel parts). Keeping `Tayda A-6764` preserves `100%` parity with [`docs/standards/shared-module-standards.md`](../standards/shared-module-standards.md) §4 and [`shared/circuits/parts.py`](../../shared/circuits/parts.py) (`c_elec_47u_35v`), with a smaller `Ø5.0 mm` footprint than `6.3 × 6.6 mm` SMD cans.
- **If SMD is ever preferred despite the `$3.00` fee:** Use KNSCHA **`C2836440`** (`6.3×5.4 mm`, `239,853` stock, `$0.0343`) for lowest profile and deepest stock, or Lelon **`C122665`** (`6.3×7.7 mm`, `11,911` stock, `$0.0751`) for a Tier-2 Taiwanese electrolytic brand.

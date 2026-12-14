# Sequencer Cherry MX Stack Geometry & Toggle Switch Sourcing Audit

> **Ticket**: [domesticmouse/konstruct-8-modules#65](https://github.com/domesticmouse/konstruct-8-modules/issues/65) (Map: [#63 — Drum Sequencer — 34 HP SMT Design Spec](https://github.com/domesticmouse/konstruct-8-modules/issues/63); unblocks [#67](https://github.com/domesticmouse/konstruct-8-modules/issues/67))  
> **Scope**: Mechanical stack-up analysis for 5× Cherry MX switches (`SW9` `MODE`, `SW10`–`SW13` `TRIG` with internal `1.8 mm` LEDs `VD110`–`VD113`), live distributor sourcing for switches, keycaps, and `1.8 mm` red LEDs, and Tayda / Dailywell `10-48` sub-miniature DPDT `ON-ON-ON` toggle verification (`SW5`–`SW8` `LENGTH`, `SW14`–`SW15` `LFO SYNC`) for the 34 HP **Sequencer** **Standalone module**.  
> **Primary Sources**: Dailywell `2MD6T1B1M2QES.pdf` & `2MS1T1B1M2QES.pdf` (hosted on Tayda), Gateron `KS-3Y10B050NW-D11` (`Milky_Yellow_Pro1.pdf`), KiCad 10 `Button_Switch_Keyboard:SW_Cherry_MX_1.00u_PCB.kicad_mod` (derived from Cherry `mx_cat.pdf`), `docs/standards/shared-module-standards.md`, `schematics/drum-sequencer.md`, live Tayda catalog inspection (`2026-12-14`), LCSC `jlcsearch` API, and DigiKey / Mouser listings.

---

## Executive Summary

1. **Cherry MX Direct Main Board Mounting vs. Bare THT Riser Daughterboard (Decisive for [#67](https://github.com/domesticmouse/konstruct-8-modules/issues/67))**:
   - Mounting Cherry MX switches **directly on Main Board `F.Cu`** at the Konstruct-8 `10.5 mm` standoff (`12.1 mm` faceplate front face) is **mechanically incompatible with standard `14.0 × 14.0 mm` panel cutouts**: the switch's `15.6 × 15.6 mm` snap-in flange sits `5.5 mm` below the panel, the upper housing stops `0.5 mm` below the front face (`11.6 mm` vs. `12.1 mm`), and a standard `18.0 × 18.0 mm` keycap skirt (`Z ≈ 8.8–9.4 mm` at rest) collides with the faceplate `~3 mm` before seating on the stem. Direct mounting only works if the faceplate uses oversized `~19.5 × 19.5 mm` square holes (leaving a `~0.75 mm` perimeter gap, zero panel retention, and DSA caps bottoming out nearly flush at `0.3 mm` proud).
   - Mounting the 5 switches and 4 LEDs on a **small bare THT Cherry MX riser daughterboard** (`Z = 5.5 mm` riser `F.Cu`, `3.9 mm` board-to-board gap above bare Main Board `F.Cu`) achieves exact `5.0 mm` PCB-to-plate spacing, snaps directly into standard `14.0 × 14.0 mm` faceplate cutouts, leaves `2.2–2.7 mm` vertical clearance between riser solder pins and Main `F.Cu`, requires **zero SMD parts** (no second PCBA job; `~$2` for 5 bare PCBs at JLCPCB), and links to the Main Board via a single `1×12` or `2×6` `2.54 mm` header (11 signals).
2. **Switch, Keycap & `1.8 mm` LED Sourcing**:
   - **Tayda** stocks **5-pin MX-compatible Gateron switches** (e.g., `A-8765` Milky Yellow Pro Linear `$0.29`, `A-8767` Baby Kangaroo 2.0 Tactile `$0.69`), but stocks **0 genuine Cherry MX**, **0 MX keycaps**, and **0 `1.8 mm` LEDs**. **LCSC** similarly carries neither Cherry MX switches nor `1.8 mm` THT red LEDs.
   - **DigiKey / Mouser** are the verified primary sources for genuine **Cherry MX2A** switches (`MX2A-L1NW` Red linear, `MX2A-G1NW` Brown tactile), **Adafruit DSA MX keycap packs** (`4956` translucent or `5068` clear for LED-lit `TRIG` + `5011` red or `4997` black for `MODE`), and **`1.8 mm` red diffused THT LEDs** (SunLED `XLMDK61D`, Bivar `1.8RD`).
3. **Dailywell `10-48` DPDT `ON-ON-ON` Toggles & Critical Netlist Erratum**:
   - **Tayda `A-7695`** (`2MD6-T1-B1-M2-Q-E-S`, `$1.49`, 473 in stock) is the exact DPDT `ON-ON-ON` mechanical sibling of Konstruct-8's standard SPDT toggle **`A-6087`** (`2MS1T1B1M2QES`), sharing the identical `8.64 mm` body height, `5.59 mm` `10-48 UNS-2A` `B1` bushing (`14.23 mm` total → `2.13 mm` thread proud above `12.1 mm` faceplate), `9.40 mm` `T1` lever, and `5.2 mm` PTH GND panel drill.
   - **Critical Circuit Finding**: Dailywell `2MD6` is a **Type 1** `ON-ON-ON` switch (Center = **`2-3` & `5-4`**). Cross-checking against `schematics/drum-sequencer.md` proves that `SW14`–`SW15` (`LFO SYNC`, `.3↔.5` jumper) works correctly (`QUARTER` / `HALF` / `OFF`), whereas **`SW5`–`SW8` (`LENGTH`, `.1↔.5` jumper) FAILS**: `STEP12` (pin `.6`) is **unreachable** and `STEP16` (pin `.3`) appears in both POS.1 and POS.2! Because rotating a Type 1 switch 180° preserves the `2-3 / 5-4` diagonal, **all 6 DPDT switches must use the `.3↔.5` jumper** in SKiDL (`SW5`–`SW8`: `.2` = `V*_FB_RAW`, `.1` = `V*_STEP7`, `.3↔.5` = `V*_LEN_LINK`, `.4` = `V*_STEP12` [center], `.6` = `V*_STEP16`).

---

## 1. Cherry MX Mechanical Stack-Up & Mounting Analysis (`SW9`–`SW13`)

### 1.1 Verified Cherry MX / MX-Compatible Dimensions

Dimensions below are cross-verified from Cherry's MX mechanical specification (`mx_cat.pdf`, reflected in KiCad 10 `Button_Switch_Keyboard:SW_Cherry_MX_1.00u_PCB.kicad_mod`) and the Gateron `KS-3Y10B050NW-D11` engineering drawing (`Milky_Yellow_Pro1.pdf`, mechanically interchangeable with Cherry `MX1A` / `MX2A`):

| Parameter | Cherry `MX1A` / `MX2A` Spec | Gateron `KS-3` (`A-8765`) Spec | Notes & Tolerance |
| --- | --- | --- | --- |
| **PCB-to-Plate Height** | **`5.00 mm`** nominal | **`5.00 mm`** | From PCB `F.Cu` seating plane to underside of mounting plate |
| **Recommended Plate Thickness** | **`1.50 ± 0.10 mm`** (`1.40–1.60 mm`) | **`1.50 +0.01 / -0.05 mm`** | Konstruct-8 **`1.6 mm` FR4** sits at the exact upper limit (`1.60 mm`) of Cherry's clip spec |
| **Panel Cutout** | **`14.00 ± 0.05 mm`** (`14.0 +0.1/-0.0 mm`) | **`14.00 +0.05 / -0.02 mm`** | Square cutout; see corner-radius routing note below |
| **Outer Flange Width** | **`15.60 × 15.60 mm`** | **`15.60 × 15.80 mm`** (over clips) | Seats on top of mounting plate (`Z = 5.00 mm` above PCB) |
| **PCB-to-Housing-Top Height** | **`11.60 mm`** | **`11.60 mm`** | Top of upper switch cover above PCB `F.Cu` |
| **PCB-to-Stem-Top Height (Rest)** | **`15.20 mm`** | **`15.20 mm`** | `11.60 mm` housing + `3.60 mm` exposed cross stem |
| **Total Travel / Pretravel** | **`4.0 mm`** (`-0.4/+0.0`) / **`2.0 ± 0.6 mm`** | **`4.0 mm` max** / **`2.0 ± 0.6 mm`** | Stem top drops from `15.20 mm` to **`11.20 mm`** at bottom-out |
| **Pin & Peg Length Below PCB** | **`3.30 mm`** below `F.Cu` | **`2.80 mm`** below `F.Cu` | On a `1.6 mm` PCB: protrudes **`1.70 mm`** (Cherry) or **`1.20 mm`** (Gateron) below `B.Cu` |
| **Key Pitch (`1u`)** | **`19.05 mm`** (`0.75"`) | **`19.05 mm`** (`0.75"`) | Minimum center-to-center spacing for standard `18.0–18.6 mm` `1u` keycaps |

#### PCB Footprint & Internal `1.8 mm` LED (`VD110`–`VD113`) Geometry

From KiCad 10 `SW_Cherry_MX_1.00u_PCB.kicad_mod` and `Milky_Yellow_Pro1.pdf` (referenced to switch center `(0, 0)` on `1.27 mm` grid):

| Feature | Coordinates from Switch Center | Drill / Type | Notes |
| --- | --- | --- | --- |
| **Center Guide Post** | `(0.00, 0.00 mm)` | `Ø4.00 ± 0.10 mm` NPTH | Present on both 3-pin (`-NN`) and 5-pin (`-NW`) switches |
| **PCB-Mount Fixation Pegs** | `(-5.08, 0.00 mm)`, `(+5.08, 0.00 mm)` | `Ø1.70 ± 0.05 mm` NPTH | 5-pin PCB-mount (`-NW`) only; `10.16 mm` spacing |
| **Electrical Contact Pin 1** | `(+2.54, -5.08 mm)` | `Ø1.50 ± 0.05 mm` PTH (`2.2 mm` pad) | Standard MX asymmetrical contact pinout |
| **Electrical Contact Pin 2** | `(-3.81, -2.54 mm)` | `Ø1.50 ± 0.05 mm` PTH (`2.2 mm` pad) | Standard MX asymmetrical contact pinout |
| **Internal `1.8 mm` LED (`VD110`–`VD113`)** | `(-1.27, +5.08 mm)`, `(+1.27, +5.08 mm)` | `Ø1.00 mm` PTH (`2.54 mm` pitch) | **Omitted from KiCad's stock `SW_Cherry_MX_1.00u_PCB`** — requires a custom footprint or paired `LED_D1.8mm` footprint offset `+5.08 mm` from switch center on the LED-slot side |

- **Internal `1.8 mm` LED Clearance**: Standard `3 mm` THT LEDs have a `~3.8–4.0 mm` rear flange that jams inside the Cherry MX LED pocket or interferes with the keycap wall. Flangeless / sub-miniature **`1.8 mm` round** THT LEDs (`~1.8 mm` dome, `~2.1–2.3 mm` base, `2.54 mm` lead pitch) drop cleanly into the molded LED slot in the Cherry MX / Gateron top housing and clear DSA, OEM, and translucent keycaps throughout the full `4.0 mm` keystroke.
- **FR4 Cutout Corner-Radius Note**: Standard JLCPCB internal PCB routing uses a `Ø1.0–1.2 mm` end mill (`0.5–0.6 mm` inside corner radius), whereas Cherry MX expects `≤ 0.3 mm` corner radius on a `14.00 × 14.00 mm` cutout. When fabricating a `1.6 mm` FR4 faceplate with snap-in MX cutouts, add `0.6 mm` dog-bone corner reliefs (or size cutouts `14.1 × 14.1 mm` with corner reliefs) so the square switch corners seat flush without binding.

### 1.2 Keycap Profile Heights & Skirt Clearance

| Keycap Profile | Cap Total Height | Base Footprint | Stem Top to Cap Top (approx.) | Skirt Bottom Above PCB (at Rest) | Skirt Bottom Above PCB (Pressed `4.0 mm`) |
| --- | :---: | :---: | :---: | :---: | :---: |
| **DSA (Uniform, e.g. SP / Adafruit `4956`/`5068`/`5011`)** | `~7.4–7.6 mm` *(Adafruit spec: `6.4–9.0 mm`)* | `18.0–18.6 mm` sq. | `~1.2–1.5 mm` | **`~8.8–9.4 mm`** | **`~4.8–5.4 mm`** |
| **Cherry Profile (Sculpted R1–R4)** | `~9.4 mm` | `18.0 mm` sq. | `~2.0–3.0 mm` | **`~8.0–9.0 mm`** | **`~4.0–5.0 mm`** *(north-facing LED interference risk)* |
| **OEM Profile (Sculpted R1–R4)** | `~11.9 mm` | `18.0 mm` sq. | `~4.0–5.0 mm` | **`~8.0–9.0 mm`** | **`~4.0–5.0 mm`** |

*(On a standard `5.0 mm` PCB-to-plate + `1.5 mm` plate keyboard where plate top = `6.5 mm`, a keycap skirt sits `~2.0–3.0 mm` above the plate at rest and `~1.0–1.5 mm` clear of the plate at full `4.0 mm` bottom-out.)*

### 1.3 Stack-Up Fit Against Konstruct-8 `10.5 mm` Standoff + `1.6 mm` FR4 Faceplate

Datum: Main Board `F.Cu` = **`Z = 0.00 mm`**, Faceplate `B.Cu` = **`Z = 10.50 mm`**, Faceplate `F.Cu` (front surface) = **`Z = 12.10 mm`**.

| Vertical Metric (Relative to Main Board `F.Cu` = `0.00 mm`) | Option A: Direct on Main Board `F.Cu` (`Z = 0.00 mm`) | Option B: Bare THT Riser PCB (`Z = 5.50 mm`) |
| --- | --- | --- |
| **Switch PCB Seating Plane** | `0.00 mm` | **`5.50 mm`** (`10.50 - 5.00 mm`) |
| **Riser `B.Cu` (`1.6 mm` PCB) Above Main `F.Cu`** | N/A | **`3.90 mm`** (`5.50 - 1.60 mm`) |
| **Switch Pin Tips Above Main `F.Cu`** | N/A (protrude below Main `B.Cu`) | **`2.20 mm`** (Cherry `3.3 mm` pins) / **`2.70 mm`** (Gateron `2.8 mm` pins) — **clears bare Main `F.Cu` cleanly** |
| **Switch Plate Flange (`+5.00 mm`)** | `5.00 mm` (**`5.50 mm` below faceplate `B.Cu`** — zero panel retention) | **`10.50 mm`** (**flush against faceplate `B.Cu`** — full snap-in retention) |
| **Switch Upper Housing Top (`+11.60 mm`)** | `11.60 mm` (**`0.50 mm` below faceplate front**) | **`17.10 mm`** (`5.00 mm` above faceplate front) |
| **Switch Stem Top — Rest (`+15.20 mm`)** | `15.20 mm` (`3.10 mm` above faceplate front) | **`20.70 mm`** (`8.60 mm` above faceplate front) |
| **DSA Keycap Skirt — Rest (`+9.0 mm`)** | **`9.00 mm` (`3.10 mm` BELOW faceplate front — COLLIDES with `14 × 14 mm` cutout!)** | **`14.50 mm`** (`2.40 mm` above faceplate front — **clears `14 × 14 mm` cutout**) |
| **DSA Keycap Top — Rest / Bottom-Out** | `16.4 mm` (`+4.3 mm` proud) / **`12.4 mm` (`+0.3 mm` — nearly flush with panel!)** | **`21.9 mm` (`+9.8 mm` proud) / `17.9 mm` (`+5.8 mm` proud)** |
| **OEM Keycap Top — Rest / Bottom-Out** | `~19.5 mm` (`+7.4 mm` proud) / `~15.5 mm` (`+3.4 mm` proud) *(still requires `19.5 mm` hole)* | **`~25.0 mm` (`+12.9 mm` proud) / `~21.0 mm` (`+8.9 mm` proud)** |
| **Required Faceplate Cutout** | **Cannot use `14 × 14 mm`**; requires oversized **`19.5 × 19.5 mm`** hole so keycap plunges through panel | Standard **`14.0 × 14.0 mm`** MX plate cutout (with `0.6 mm` CNC corner reliefs) |
| **Mechanical Stability** | PCB-only (must use 5-pin `-NW`; all press force goes into solder joints) | **Plate-retained + PCB-mounted** (works with 3-pin `-NN` or 5-pin `-NW`) |
| **Extra PCB / PCBA Cost** | `$0` | **`~$2` for 5 bare 2-layer PCBs** at JLCPCB (0 SMD parts; hand-soldered THT) |

#### Riser Interconnect & Assembly Detail (Option B)

- **Signal count on riser**: `11` signals total — `+12V` (common to `SW9.1`–`SW13.1`), `CLEAR_MODE` (`SW9.2`), `V1_TRIG`–`V4_TRIG` (`SW10.2`–`SW13.2`), `V1_LED_A`–`V4_LED_A` (`VD110.A`–`VD113.A`), and `GND` (common to `VD110.K`–`VD113.K`).
- **Header fit inside `3.90 mm` gap**: A standard `2.54 mm` female socket (`8.5 mm` tall) will **not** fit in `3.90 mm`. Instead, use either:
  1. **Direct-soldered `1×12` or `2×6` `2.54 mm` straight male pin header** (`2.54 mm` insulator + `1.36 mm` exposed pin gap = `3.90 mm`, soldered permanently to both Main `F.Cu` and Riser `B.Cu` with `4.0 mm` temporary/permanent M3 spacers during assembly; `~$0.05`), or
  2. **Low-profile `3.5 mm` `2.54 mm` female receptacle** (e.g., Samtec `SLW` series) if detachability is required.
- **Recommendation for [#67](https://github.com/domesticmouse/konstruct-8-modules/issues/67)**: **Option B (Bare THT Cherry MX Riser Daughterboard)** is strongly recommended. Direct `F.Cu` mounting is incompatible with `14 × 14 mm` cutouts and degrades ergonomics/aesthetics with oversized `19.5 × 19.5 mm` holes.

---

## 2. Verified Distributor Sourcing — Switches, Keycaps & `1.8 mm` Red LEDs

> **Live Verification Date**: `2026-12-14` (Tayda verified directly via browser; LCSC queried via `jlcsearch` API; DigiKey / Mouser verified via catalog listings; re-check live stock and pricing prior to ordering).

### 2.1 Mechanical Switches (5× `SW9`–`SW13`)

- **Tayda Electronics**: **0 genuine Cherry MX** stocked. Stocks **5-pin MX-compatible Gateron switches** (exact mechanical/footprint drop-in; `2.80 mm` pin length, MOQ = 1).
- **LCSC**: **0 matches** for `Cherry MX`, `MX1A`, `MX2A`, or `Kailh` via `jlcsearch`.
- **Mouser / DigiKey**: Stock genuine **Cherry MX2A** (factory-lubed, 100M-cycle successor to `MX1A`) in both 5-pin PCB-mount (`-NW`) and 3-pin plate-mount (`-NN`).

| Distributor | SKU / Part # | MPN | Type & Force | Mount / Pins | Stock (`2026-12-14`) | Unit (USD) | 5× Ext. (USD) | Notes & Direct URL |
| --- | --- | --- | --- | --- | :---: | ---: | ---: | --- |
| **Tayda** *(budget MX-compat)* | [A-8765](https://www.taydaelectronics.com/milky-yellow-pro-linear-switch-gateron.html) | Gateron `KS-3Y10B050NW-D11` (Milky Yellow Pro) | **Linear**, `50 ± 15 gf` | **5-pin** PCB/Plate | In Stock (`80`) | `$0.29` | `$1.45` | Milky translucent housing (great LED diffusion for `VD110`–`VD113`); pre-lubed; `2.80 mm` pins; [PDF](https://www.taydaelectronics.com/datasheets/files/Milky_Yellow_Pro1.pdf) |
| **Tayda** *(tactile MX-compat)* | [A-8767](https://www.taydaelectronics.com/baby-kangaroo-2-tactile-switch-gateron.html) | Gateron `KS-9LKA10B059NW-D110` (Baby Kangaroo 2.0) | **Tactile**, `59 ± 8 gf` | **5-pin** PCB/Plate | In Stock (`273`) | `$0.69` | `$3.45` | Transparent top housing; `3.4 mm` total travel; pre-lubed; [PDF](https://www.taydaelectronics.com/datasheets/files/Baby_Kangaroo_2.0.pdf) |
| **Tayda** *(black linear alt)* | [A-8766](https://www.taydaelectronics.com/oil-king-black-linear-mechanical-keyboard-switches-gateron.html) | Gateron `KS-8A10B055NW-D53` (Oil King Black) | **Linear**, `55 ± 5 gf` | **5-pin** PCB/Plate | In Stock (`290`) | `$0.79` | `$3.95` | Opaque black housing (still has THT LED slot); pre-lubed; [PDF](https://www.taydaelectronics.com/datasheets/files/Oil_King_Switch.pdf) |
| **Mouser** *(genuine Cherry)* | `540-MX2A-L1NW` | Cherry `MX2A-L1NW` (MX2A Red) | **Linear**, `45 cN` | **5-pin** PCB/Plate | In Stock (`~317–375`) | `~$1.31` | `~$6.55` | Genuine Cherry MX2A Red; `3.30 mm` pins; black opaque housing with THT LED slot |
| **Mouser** *(genuine Cherry)* | `540-MX2A-G1NW` | Cherry `MX2A-G1NW` (MX2A Brown) | **Tactile**, `55 cN` | **5-pin** PCB/Plate | In Stock (`~269`) | `~$1.70` | `~$8.50` | Genuine Cherry MX2A Brown; `3.30 mm` pins; black opaque housing with THT LED slot |
| **DigiKey / Mouser** *(3-pin alt)* | `MX2A-L1NN` / `MX2A-G1NN` | Cherry `MX2A-L1NN` (Red) / `MX2A-G1NN` (Brown) | Linear `45 cN` / Tactile `55 cN` | **3-pin** Plate-mount | Stocked | `~$1.30–$1.75` | `~$6.50–$8.75` | Only usable with **Option B (Riser + `14 × 14 mm` plate)**; lacks 2 PCB alignment pegs |

*(Avoid Tayda `A-8770` KS-33 low-profile — non-standard pinout — and `A-8771`/`A-8772` Magnetic Jade — Hall-effect switches with no electrical contacts.)*

### 2.2 Compatible Keycaps (4× Matching LED-Lit `TRIG` + 1× Distinct Color `MODE`)

- **Tayda Electronics**: **0 MX keycaps stocked** (only keycap puller tool `A-8773`).
- **LCSC**: **0 MX keycaps stocked**.
- **Illumination requirement**: Because `VD110`–`VD113` sit **inside** `SW10`–`SW13` (`TRIG`), the 4 `TRIG` keycaps **must** be translucent, frosted, clear, or LED-windowed. `SW9` (`MODE`) has no internal LED and should use a distinct opaque color (e.g., Red or Black) for instant visual separation.
- **Note**: Adafruit `5112` (Black Windowed Lamp R4 Keycap, DigiKey `1528-5112-ND` / Mouser `485-5112`) is **End of Life / Discontinued** — do not design around it.

| Role | Distributor | Distributor SKU | MPN | Description | Pack Qty | Pack Price (USD) | Notes |
| --- | --- | --- | --- | --- | :---: | ---: | --- |
| **4× `TRIG` (`SW10`–`SW13`)** *(primary)* | DigiKey / Mouser | `4956-ND` / `485-4956` | Adafruit `4956` | Translucent White/Frosted DSA-style Keycaps for MX | 10-pack | `~$4.95` | Diffuses internal `1.8 mm` red LED evenly across keycap; `~18.0 × 18.0 mm` base |
| **4× `TRIG` (`SW10`–`SW13`)** *(alt)* | DigiKey / Mouser | `5068-ND` / `485-5068` | Adafruit `5068` | Clear DSA Profile Keycaps for MX | 12-pack | `~$6.95` | Crystal-clear DSA cap; maximum `1.8 mm` LED visibility (also allows printed paper legend underneath) |
| **1× `MODE` (`SW9`)** *(primary — Red)* | DigiKey / Mouser | `1528-5011-ND` / `485-5011` | Adafruit `5011` | Red Opaque DSA Keycaps for MX | 10-pack | `~$4.95` | Matches `KONSTRUCT-8` red accent aesthetic; clear visual distinction for `CLEAR MODE` |
| **1× `MODE` (`SW9`)** *(alt — Black)* | DigiKey / Mouser | `1528-4997-ND` / `485-4997` | Adafruit `4997` | Black Opaque DSA Keycaps for MX | 10-pack | `~$4.95` | Matches Matte Black FR4 faceplate (`5005` Blue also available: `1528-5005-ND` / `485-5005`) |

*(One `4956` translucent 10-pack + one `5011` red 10-pack covers two complete Sequencer builds with spares for `~$9.90` total.)*

### 2.3 `1.8 mm` Red LEDs (`VD110`–`VD113`)

- **Tayda Electronics**: **0 `1.8 mm` LEDs stocked** (smallest round THT LEDs on Tayda are `3 mm`, which will **not** fit cleanly inside a Cherry MX LED slot without filing the rear flange).
- **LCSC**: **0 `1.8 mm` THT red LEDs** returned by `jlcsearch` (only SMD 0603/2835).
- **DigiKey / Mouser**: Active stock of sub-miniature `1.8 mm` round red diffused THT LEDs:

| Distributor | Distributor SKU | MPN | Manufacturer | Lens / Wavelength / `Vf` | Stock (`2026-12-14`) | Unit (USD) | 4× Ext. (USD) | Notes |
| --- | --- | --- | --- | --- | :---: | ---: | ---: | --- |
| **DigiKey** *(primary)* | `XLMDK61D` | `XLMDK61D` | SunLED | `1.8 mm` Round Red Diffused, `630 nm`, `Vf ≈ 1.95 V` | In Stock (`~567`) | `~$0.31` | `~$1.24` | Active status; `2.54 mm` lead pitch; fits Cherry MX / Gateron LED cavity directly |
| **DigiKey / Mouser** *(alt)* | `1.8RD-ND` / `749-1.8RD` | `1.8RD` | Bivar | `1.8 mm` Round Red Diffused, THT | Active | `~$0.39` | `~$1.56` | Direct second-source equivalent |

*(Note: Legacy Kingbright `WP424SRDT` and `WP424HD` are **Obsolete / NRND** — avoid.)*

---

## 3. Dailywell `10-48` Sub-Miniature DPDT `ON-ON-ON` Toggles (`SW5`–`SW8`, `SW14`–`SW15`)

### 3.1 Live-Verified Tayda Electronics SKUs

Tayda stocks **two in-stock vertical PCB-mount `10-48 UNS-2A` Dailywell `2M` series DPDT `ON-ON-ON` toggles** (`A-7695` standard lever and `A-6677` short lever), plus spare `10-48` nuts (`A-7232`):

| Refs / Role | Tayda SKU | MPN | Exact Product Title | Stock (`2026-12-14`) | Unit (USD) | 6× Ext. (USD) | Lever (`T*`) | Bushing (`B1`) | Hardware & Datasheet |
| --- | --- | --- | --- | :---: | ---: | ---: | --- | --- | --- |
| **`SW5`–`SW8`, `SW14`–`SW15`** *(Primary)* | [A-7695](https://www.taydaelectronics.com/sub-mini-toggle-switch-2m-series-dpdt-on-on-on-pcb.html) | `2MD6-T1-B1-M2-Q-E-S` | Sub Mini Toggle Switch DPDT On-On-On PCB Pin | In Stock (`473`, +200 incoming) | `$1.49` | **`$8.94`** | **Standard `9.40 mm`** (`T1`, `Ø2.54 mm`) | `10-48 UNS-2A`, `5.59 mm` H | Matches `A-6087` SPDT lever height exactly; [2MD6T1B1M2QES.pdf](https://www.taydaelectronics.com/datasheets/files/2MD6T1B1M2QES.pdf) |
| **`SW5`–`SW8`, `SW14`–`SW15`** *(Short-lever alt)* | [A-6677](https://www.taydaelectronics.com/sub-mini-toggle-switch-2m-series-dpdt-on-on-on-short-lever-pcb-pins.html) | `2MD6T2B1M2QES` | Sub Mini Toggle Switch 2M Series DPDT On-On-On Short Lever PCB Pins | In Stock (`803`) | `$1.69` | `$10.14` | Short `5.33 mm` (`T2`, `Ø2.54 mm`) | `10-48 UNS-2A`, `5.59 mm` H | Datasheet explicitly lists 2× `MNU-2M01` nuts + 1× `MNU-2M03` lockwasher; [2MD6T2B1M2QES-5.pdf](https://www.taydaelectronics.com/datasheets/files/2MD6T2B1M2QES-5.pdf) |
| **Reference SPDT (`SW1`–`SW4`)** | [A-6087](https://www.taydaelectronics.com/sub-mini-toggle-switch-2m-series-spdt-on-on-pcb-pins.html) | `2MS1T1B1M2QES` | Sub Mini Toggle Switch 2M Series SPDT On-On PCB | In Stock (`227`, +2000 incoming) | `$0.87` | `$3.48` *(4×)* | **Standard `9.40 mm`** (`T1`, `Ø2.54 mm`) | `10-48 UNS-2A`, `5.59 mm` H | Existing Konstruct-8 standard SPDT; [2MS1T1B1M2QES.pdf](https://www.taydaelectronics.com/datasheets/files/2MS1T1B1M2QES.pdf) |
| **Spare `10-48` Nut** | [A-7232](https://www.taydaelectronics.com/nut-10-48-uns-2a-for-sub-mini-toggle-switch.html) | `MNU-2M01` | Nut 10-48 UNS-2A for Sub Mini Toggle Switch | In Stock (`1,792`) | `$0.04` | — | — | `10-48 UNS-2A` steel | Optional spare/dress nut (`8.00 mm` AF × `1.50 mm` thick) |

*(Note: `A-8048` `2MD6-T2-B4-V2N-Q-E-S` is out of stock and unthreaded `B4`. Tayda also stocks `1/4-40` `1M` series DPDT `ON-ON-ON` toggles such as `A-6838` / `A-7202`, which require a larger `6.2–6.35 mm` panel drill and `12.7 × 11.43 mm` body — unnecessary since `10-48` `A-7695` is in stock and matches `A-6087`.)*

### 3.2 Mechanical Compatibility with `10.5 mm` Standoff & Custom Footprint Spec

Directly verified from `2MD6T1B1M2QES.pdf` and `2MS1T1B1M2QES.pdf`:

- **Vertical stack-up (identical to `A-6087` SPDT)**:
  - Body height (PCB `F.Cu` to bushing shoulder): **`8.64 mm`** (`.340"`) → leaves `1.86 mm` below faceplate `B.Cu` (`10.50 mm`) for the rear `1.50 mm` jam nut (optional `0.50 mm` lockwasher).
  - Threaded `B1` bushing (`10-48 UNS-2A`, `4.40 mm` flat): **`5.59 mm`** (`.220"`) → top of bushing sits at `8.64 + 5.59 =` **`14.23 mm`**, protruding **`2.13 mm`** above the `12.10 mm` faceplate front face (full engagement for the `1.50 mm` thick `8.00 mm` AF front hex nut).
  - Actuator lever (`T1`): **`9.40 mm`** (`.370"`) — matches `SW1`–`SW4` (`A-6087`) visually across the panel.
- **Panel drill & keepout**: Datasheet recommends `Ø4.95 mm` (`.195"`) → uses the exact Konstruct-8 standard **`5.2 mm` PTH GND drill** and **`8.2 mm` keepout OD** (`shared-module-standards.md` §6.2).
- **New KiCad footprint required (`Eurorack_Custom:SW_Toggle_DPDT_Dailywell_2MD6`)**:
  - Body outline (`F.Fab`): `9.14 mm` (across poles) × `8.13 mm` (along throw axis), centered at `(0, 0)`.
  - 6× PTH pads: `Ø1.09 mm` datasheet drill (`1.10 mm` drill, `1.90 mm` pad matching `SW_Toggle_SPDT_Dailywell_2MS1.kicad_mod`), **`2.54 mm`** pin pitch along each pole (`Y = -2.54, 0, +2.54 mm`), **`5.08 mm`** row-to-row pitch (`X = -2.54 mm` for Pole 1 pins `1, 2, 3`; `X = +2.54 mm` for Pole 2 pins `4, 5, 6`), `3.30 mm` pin length.

### 3.3 Exact `2MD6` Truth Table & Critical Netlist Audit (`schematics/drum-sequencer.md`)

Directly verified from the **SWITCH FUNCTION** table on `2MD6T1B1M2QES.pdf`:

- **Pin numbering (bottom / PCB view)**: Pole 1 = `1, 2 (Comm), 3`; Pole 2 = `4, 5 (Comm), 6` (`1` opposite `4`, `2` opposite `5`, `3` opposite `6`).
- **Switch Type**: **Type 1** DPDT `ON-ON-ON`:

| Actuator Position | Pole 1 (`Comm = 2`) | Pole 2 (`Comm = 5`) | Connected Pairs |
| --- | :---: | :---: | :---: |
| **POS.1** (tilted toward pins `1`/`4` side) | `2 ↔ 3` | `5 ↔ 6` | **`2-3, 5-6`** |
| **POS.2 (CENTER)** | `2 ↔ 3` | `5 ↔ 4` | **`2-3, 5-4`** |
| **POS.3** (tilted toward pins `3`/`6` side) | `2 ↔ 1` | `5 ↔ 4` | **`2-1, 5-4`** |

#### Cross-Check Against `schematics/drum-sequencer.md`

1. **`SW14`–`SW15` (`LFO SYNC`)** — Netlist: `.2` = `LFO*_SYNC_IN`, `.1` = `QUARTER`, **`.3` ↔ `.5`** = `LFO*_SYNC_LINK`, `.4` = `HALF`, `.6` = `NC` (`OFF`):
   - **POS.1 (`2-3, 5-6`)**: `.2 → .3 = .5 → .6` = **`NC` (`OFF`)** ✅
   - **POS.2 Center (`2-3, 5-4`)**: `.2 → .3 = .5 → .4` = **`HALF`** ✅
   - **POS.3 (`2-1, 5-4`)**: `.2 → .1` = **`QUARTER`** ✅
   - **Verdict**: **PASSES** with Dailywell `2MD6` (Type 1).

2. **`SW5`–`SW8` (`LENGTH`, Tracks 1–4)** — Netlist *as written* in `schematics/drum-sequencer.md`: `.2` = `V*_FB_RAW`, **`.1` ↔ `.5`** = `V*_LEN_LINK`, `.4` = `V*_STEP7`, `.6` = `V*_STEP12`, `.3` = `V*_STEP16`:
   - **POS.1 (`2-3, 5-6`)**: `.2 → .3` = **`V*_STEP16`**
   - **POS.2 Center (`2-3, 5-4`)**: `.2 → .3` = **`V*_STEP16` (DUPLICATE!)** ❌
   - **POS.3 (`2-1, 5-4`)**: `.2 → .1 = .5 → .4` = **`V*_STEP7`**
   - **Verdict**: **FAILS** with Dailywell `2MD6` (Type 1) — **`V*_STEP12` (pin `.6`) is completely unreachable!**

#### Why Physical Rotation Cannot Fix This (and the Required Fix)

- Because a Type 1 switch's center state (`2-3, 5-4`) is diagonally symmetric, rotating the switch `180°` in the PCB plane maps `(1,2,3) ↔ (6,5,4)`, which turns `2-3` into `5-4` and `5-4` into `2-3` — the **exact same** Type 1 center connectivity.
- Satisfying `.1↔.5` (with output on `.2`) requires a **Type 2** DPDT `ON-ON-ON` (Center = `2-1, 5-6`), which contradicts `SW14`–`SW15` (`.3↔.5`, Type 1).
- **Required SKiDL / Design Spec Correction for `SW5`–`SW8` (`LENGTH`)**: Standardize all 6 DPDT `ON-ON-ON` switches (`SW5`–`SW8`, `SW14`–`SW15`) on Dailywell **`2MD6`** (Type 1, Tayda `A-7695`) and wire `SW5`–`SW8` with the **`.3↔.5` jumper**:
  - `.2` = `V*_FB_RAW` (selected feedback output to `VD8` / `VD17` / `VD9` / `VD18`)
  - `.1` = `V*_STEP7` *(selected in **POS.3** via `2-1`)*
  - **`.3` ↔ `.5`** = `V*_LEN_LINK` *(internal jumper)*
  - `.4` = `V*_STEP12` *(selected in **POS.2 Center** via `2-3` → `5-4`)*
  - `.6` = `V*_STEP16` *(selected in **POS.1** via `2-3` → `5-6`)*
  *(Swapping `.1` and `.6` simply reverses which end-throw selects `7` vs. `16` steps while keeping `12` steps in the center position.)*

---

## 4. Recommended Sourcing Summary (Per Sequencer Board)

| Category | Qty | Primary Choice | Distributor & SKU | Est. Cost / Board | Notes |
| --- | :---: | --- | --- | ---: | --- |
| **SPDT `ON-ON` Toggles (`SW1`–`SW4`)** | 4 | Dailywell `2MS1T1B1M2QES` | Tayda [`A-6087`](https://www.taydaelectronics.com/sub-mini-toggle-switch-2m-series-spdt-on-on-pcb-pins.html) | `$3.48` | Existing Konstruct-8 standard |
| **DPDT `ON-ON-ON` Toggles (`SW5`–`SW8`, `SW14`–`SW15`)** | 6 | Dailywell `2MD6-T1-B1-M2-Q-E-S` (Type 1) | Tayda [`A-7695`](https://www.taydaelectronics.com/sub-mini-toggle-switch-2m-series-dpdt-on-on-on-pcb.html) | `$8.94` | Exact `T1`/`B1` match to `A-6087`; use `.3↔.5` jumper on all 6 |
| **Cherry MX Switches (`SW9`–`SW13`)** | 5 | Gateron Milky Yellow Pro (5-pin) *or* Cherry `MX2A-L1NW` | Tayda [`A-8765`](https://www.taydaelectronics.com/milky-yellow-pro-linear-switch-gateron.html) *or* Mouser `540-MX2A-L1NW` | `$1.45` *(Gateron)* / `~$6.55` *(Cherry)* | 5-pin `-NW` recommended; milky Gateron diffuses internal LED well |
| **MX Keycaps (4× `TRIG` + 1× `MODE`)** | 5 | 4× Adafruit `4956` Translucent + 1× Adafruit `5011` Red DSA | DigiKey `4956-ND` + `1528-5011-ND` (or Mouser `485-4956` + `485-5011`) | `~$2.48` *(amortized from 10-packs; `$9.90` upfront)* | Translucent for `VD110`–`VD113` visibility; Red opaque for `MODE` |
| **`1.8 mm` Red LEDs (`VD110`–`VD113`)** | 4 | SunLED `XLMDK61D` (alt: Bivar `1.8RD`) | DigiKey `XLMDK61D` (alt: `1.8RD-ND` / Mouser `749-1.8RD`) | `~$1.24` | Fits Cherry MX / Gateron LED cavity cleanly |
| **Bare THT Riser PCB** *(if Option B chosen in [#67](https://github.com/domesticmouse/konstruct-8-modules/issues/67))* | 1 | `~100 × 28 mm` 2-layer `1.6 mm` FR4 + `1×12` `2.54 mm` header | JLCPCB bare PCB (5 pcs ≈ `$2`) + Tayda pin header | `~$0.45` | Zero SMD parts; enables standard `14 × 14 mm` cutouts |

# Snare Drum — Design Spec

> **Status**: Locked  
> **Terminology**: Follows [`GLOSSARY.md`](../../GLOSSARY.md) (**Voice**, **Reference schematic**, **Standalone module**, **Combined unit**, **Design spec**) and [`docs/standards/shared-module-standards.md`](../standards/shared-module-standards.md).  
> **Wayfinder Ticket**: [Review improvements and lock design spec: Snare Drum](https://github.com/domesticmouse/konstruct-8-modules/issues/6)

---

## Summary & HP Target

The Snare Drum **Standalone module** is an all-analog 3U Eurorack snare drum synthesizer rebuilding Moritz Klein × Erica Synths `EDUSNAR2.sch` (`v2.1`). It preserves the **Reference schematic**'s dual-component synthesis core—a tunable bridged-T drum-body resonator (`U2C`) with external inverting decay feedback loop (`U2D`) and attack pitch-transient/Tune CV modulation (`VT6`/`U1D`), paired with a reverse-breakdown avalanche white-noise generator (`VT2`/`U1A`), Roland 606/808 swing-type BJT noise VCA (`VT4`/`VD7`) with Snappy envelope & CV clamp (`C14`/`VT5`/`R5`), equal-capacitor/unequal-resistor 2nd-order Sallen-Key high-pass filter (`U1B`, `f_c ≈ 3.40 kHz`, `Q ≈ 1.07`, damping ratio `ζ ≈ 0.47`), and inverting output mixer (`U1C`)—while modernizing power protection, CV/accent clamping, avalanche-noise trim/fallback, `2× TL074H` op-amp consolidation, and panel ergonomics.

- **Target Width**: **10 HP (`50.50 mm` × `128.50 mm` 3U panel; centered `~48.5 mm` × `108.0 mm` 2-layer sandwich PCB)**
- **Width Rationale**: Matches [`docs/standards/shared-module-standards.md`](../standards/shared-module-standards.md) (`10 HP`), comfortably housing all 5 full-size potentiometers (`25.0 mm` column pitch, `22.0 mm` row pitch, leaving an `11.66 mm` central spine for `J_PWR`), the manual `TRIG` push-button (`SW1`), buffered Trigger/Accent LED (`D_TRIG`), and a clean `2 + 3` bottom jack bay (`14.5 mm` bottom jack pitch, since 5 jacks in one row would drop below the `12.7 mm` minimum pitch even at `12 HP`).

---

## Reference Schematic & Errata Resolution

- **Primary Sources**: [`schematics/snare-drum.md`](../../schematics/snare-drum.md), `schematics/snare-drum.pdf` (`EDUSNAR2.sch` v2.1, 2024-04-08), `manuals/snare.pdf`, and [`docs/research/cross-voice-schematic-audit.md`](../research/cross-voice-schematic-audit.md).

| Item / Discrepancy | Source Observation | Locked Disposition |
| --- | --- | --- |
| **`VT2` (`BC548`) reverse-breakdown avalanche noise (`C` = `NC`)** | `EDUSNAR2.sch` pulls `VT2.E` to `+12V` via `R15` (`100k`) with `VT2.B` grounded and `VT2.C` `NC`; `V_(BR)EBO` is only guaranteed `>= 6V`, creating SMD `BC848B` lot variance and zero-noise risk if `V_(BR)EBO > 11.5V`. | **Dual footprint + preamp trim**: Populate SMD `BC848B` (`SOT-23`) by default **plus** a parallel DNP `TO-92` 3-pin footprint (`VT2_THT`, `C`=`NC`) on `B.Cu` for THT `BC548`/`2N3904` fallback; replace fixed `R18` (`22k`) with `R18A` (`10k`) + `RV_NOISE` (`50k` `B.Cu` SMD trimmer, `~17.7×–101×` gain verified at `TP4`). |
| **`VD8` (Attack envelope) tap point (audit correction)** | `cross-voice-schematic-audit.md` noted `VD8` tapped `DA3A.1` (`TRIG_COMP_OUT`), whereas `schematics/snare-drum.pdf` and `schematics/snare-drum.md` show `VD8.A` connected to `VT3.E` (`TRIG_PULSE`, accent-scaled). | **Preserve `EDUSNAR2.sch` (`TRIG_PULSE`)**: Connect `VD8.A` to `VT3.E` (`TRIG_PULSE`) per `schematics/snare-drum.pdf` and `schematics/snare-drum.md`. |
| **`XS3.SW` (`SNAPPY CV`) normalling (audit correction)** | `EDUSNAR2.sch` leaves `XS3.SW` `NC` (unlike `XS2.SW` → `GND`); `manuals/snare.pdf` p. 25 explains `VT5` (`BC558` PNP) discharges `C14` fast via `R29` (`22k`) at `0V` CV and cuts off as CV rises. Pulling `XS3` to `GND` when unpatched would hold `VT5` on and cripple the unpatched `SNAPPY` knob range. | **Normal `XS3.TN` to `+12V` via `100k`**: Holds `VT5` cleanly cut off when unpatched for full stock `SNAPPY` range with zero floating-base noise pickup, disconnecting on plug insertion. |
| **Attack envelope (`C18`) discharge path quirk** | `C18` (`470nF`) has no direct resistor to `GND`; it discharges through `R32` (`27k`) + `R31` (`47k`) into `DA2B.7` (`TUNE_CV_BUF_OUT`, sitting at `0V` when `TUNE CV` is unpatched). | **Preserved intact**: `C18` discharges via `R32` + `R31` into `U1D` (`TUNE_CV_BUF_OUT`) exactly as in `EDUSNAR2.sch`. |
| **Explicit `,Film` capacitor markings (`C10–C13, C17, C19, C20`)** | `EDUSNAR2.sch` specifies `,Film` on 7 capacitors (`1µF ×1`, `33nF ×3`, `1nF ×2`, `10nF ×1`) and leaves `C14`/`C18` (`470nF`) unmarked. | **Tiered SMD/THT rule**: `0805` C0G/NP0 (`<= 10nF`), `1206` C0G/NP0 (`33nF`), **THT `5.0 mm` WIMA MKS2 `1µF` box film** (`C10`, `B.Cu`), and `1206` `50V` X7R for DC-only `C14`/`C18` (`470nF`). |
| **Manual `snare.pdf` copy-paste typos (p. 42 & p. 54)** | `snare.pdf` p. 42 swaps `47µF` (`C6/C7`) with `0.1µF` (`C8/C9`), and p. 54 copy-pastes *"kick drum"* in the final test paragraph. | **Documented**: `EDUSNAR2.sch` netlist and this **Design spec** are authoritative. |

---

## Circuit Improvements

All improvements remain strictly inside the preservation envelope—the bridged-T body (`U2C`/`C11`/`C13`/`R22`/`R1`/`R24`/`R25`), decay feedback (`U2D`/`R3`/`R28`/`R30`), pitch-transient & Tune CV summing (`VT6`/`C18`/`R2`/`U1D`), avalanche noise (`VT2`/`U1A`), swing-type BJT VCA (`VT4`/`VD7`/`C14`/`VT5`/`R5`), Sallen-Key HPF (`C17`/`C19`/`R35`/`R37`/`C20`), and inverting mixer (`U1C`/`R39`–`R42`) retain the voice's signature analog character.

1. **Standardized `±12V` Power Entry (`J_PWR` / `XP1`)**:
   - Shrouded, keyed `2×5` (`2.54 mm`) `B.Cu` IDC header (Tayda `A-2939`, ULO Group `BHD10PHZT`, `9.0 mm` shroud height) with mandatory `B.SilkS` **`-12V` / `RED STRIPE`** keepout strip (`0.8 mm` bar).
   - Series `SS14` / `B5819W` (`SOD-123`) Schottky reverse-polarity diodes (`VD1`, `VD2`), `10Ω` `1206` (`0.25 W`) series filter/sacrificial resistors (`R9`, `R10`), upgraded **`47µF / 35V`** THT radial aluminum electrolytic bulk caps (`C6`, `C7`, Tayda `A-6764`), `100nF` entry decoupling (`C8`, `C9`), and local `100nF` decoupling at `U1` (`C2`, `C3`) and `U2` (`C4`, `C5`) pins 4 and 11.
2. **Trigger Input (`XS4`) & Manual `TRIG` Push-Button (`SW1`)**:
   - External `TRIG` jack (`XS4`, normalled `GND`) retains the stock `100k` pull-down (`R6`), `10nF` (`C1`) / `39k` (`R7`) differentiator (`τ = 0.39 ms`), `1N4148W` negative clamp (`VD3`), and `~2.98V` comparator threshold (`R8 = 33k`, `R11 = 100k` into `U2A`).
   - Manual `TRIG` momentary button (`SW1`, Tayda `A-4812`) drives a **dedicated parallel differentiator and diode-OR** directly into `TRIG_DIFF` (`U2A.3`): `+12V` → `SW1` (NO) → `1k` current-limit (`R43`) → `100k` discharge pull-down (`R44` to `GND`) + `10nF` differentiator (`C1B`) → `1N4148W` negative recovery clamp (`VD10` to `GND`) → `1N4148W` OR diode (`VD11`, anode at `C1B`/`VD10`, cathode to `TRIG_DIFF`).
   - **Why dedicated OR at `TRIG_DIFF`**: Adds **zero** diode drop to the external `TRIG` jack (preserving `3.3V` trigger margin), fires even if an external cable sits at `0V`, and holding `SW1` never blocks incoming external triggers.
3. **`ACC` (`XS1`), `SNAPPY CV` (`XS3`) & `TUNE CV` (`XS2`) Input Hardening**:
   - **`ACC` (`XS1`)**: Normal `XS1.TN` to **`+12V` via `100k` (`R45`)** and upgrade `VD4` to a **`BAT54S` (`SOT-23`) dual-rail Schottky clamp** (`+12V` / `GND`) after `R12` (`1k`). Holds `VT1` (`BC858B`) cleanly off when unpatched (**unpatched = full/accented punch**).
   - **`SNAPPY CV` (`XS3`)**: Normal `XS3.TN` to **`+12V` via `100k` (`R46`)** and upgrade `VD6` to a **`BAT54S` (`SOT-23`) dual-rail Schottky clamp** (`+12V` / `GND`) after `R26` (`1k`). Holds `VT5` (`BC858B`) cleanly off when unpatched for full stock `SNAPPY` knob travel without floating noise pickup; `0V` patched shortens snare wires, and positive CV extends them.
   - **`TUNE CV` (`XS2`)**: Keep `XS2.TN` normalled to **`GND`** and add a **`BAT54S` (`SOT-23`) dual-rail Schottky clamp** (`VD_TCV`) at `TUNE_CV_BUF_IN` (`U1D.12`) after `R36` (`1k`).
4. **Avalanche Noise (`VT2`) Dual-Footprint & Adjustable Preamp Gain (`U1A`)**:
   - Populate SMD **`BC848B` (`SOT-23`)** by default alongside a **parallel DNP `TO-92` 3-pin footprint (`VT2_THT`, `C`=`NC`)** on `B.Cu` for drop-in THT `BC548`/`2N3904` fallback if a reel exhibits weak or absent breakdown.
   - Replace fixed `R18` (`22k`) with **`R18A` (`10k` `0603`) in series with `RV_NOISE` (`50k` `B.Cu` SMD trimmer)** (`A_v = 1 + 1M / (10k..60k) ≈ 17.7×–101×`; nominal `46.5×` at `12k` trim), allowing calibration at `TP4` (`NOISE_AMP_OUT`) without resistor swaps.
5. **Op-Amp Consolidation (`2× TL074H`, `SOIC-14`) Utilizing All 8 Channels**:
   - Consolidate `DA1`–`DA3` (`3× TL072`) into **`2× TL074H` (`SOIC-14`)**—matching Kick Drum's single op-amp BOM line (`TL074` pin-compatible fallback)—while isolating clean audio/CV (`U1`) from trigger/LED/body (`U2`):
     - **`U1` (Clean Audio & CV)**:
       - `U1A` (`pins 1–3`): Avalanche white-noise preamp (stock `DA1A`)
       - `U1B` (`pins 5–7`): **Sallen-Key HPF unity-gain buffer** — replaces `VT7` (`BC548`) and `R38` (`22k` to `-12V`) while keeping `C17 = C19 = 1nF`, `R35 = 22k`, `R37 = 100k`, and `C20 = 10nF` (equal-capacitor, unequal-resistor 2nd-order HPF; `f_c ≈ 3.40 kHz`, `Q = 0.5·√(100k/22k) ≈ 1.07`, damping ratio `ζ ≈ 0.47`), eliminating `V_BE` offset and `-12V` static emitter bias current
       - `U1C` (`pins 8–10`): Inverting output mixer (stock `DA1B`)
       - `U1D` (`pins 12–14`): `TUNE CV` unity-gain buffer (stock `DA2B`)
     - **`U2` (Trigger, LED & Body)**:
       - `U2A` (`pins 1–3`): Trigger comparator (stock `DA3A`)
       - `U2B` (`pins 5–7`): `D_TRIG` Trigger/Accent LED buffer/driver (see item 6)
       - `U2C` (`pins 8–10`): Bridged-T drum body resonator (stock `DA3B`)
       - `U2D` (`pins 12–14`): Decay feedback inverter (stock `DA2A`)
6. **Buffered Trigger / Accent Panel LED (`D_TRIG` via `U2B`)**:
   - Tap `TRIG_PULSE` (`VT3.E`) through `R_LED_CHG` (`1k`) and `VD9` (`1N4148WS`) into a low-load RC peak stretcher (`C_LED = 15nF` `0805` C0G `||` `R_LED_DIS = 1M` to `GND`) feeding `U2B` (`+` input, `< 2.1%` attenuation on `C14` across `+3.3 V` and `+5 V` triggers).
   - Configure `U2B` for `5.7×` non-inverting gain (`R_LED_F = 47k`, `R_LED_G = 10k`) driving `D_TRIG` (`3 mm` diffused THT LED) through `R_LED` (`1k`) to `GND`. Delivers `~1.2–1.9 mA` visible soft flash on `+3.3 V` unaccented hits (including classic `TL074` fallback) and `~9.2 mA` bright flash (`~30 ms` visible decay) on accented hits, eliminating an extra discrete transistor while keeping LED current off `U1`.
7. **Output Stage (`XS5`)**:
   - Preserve `U1C` inverting summing mixer (`R39 = 10k` noise `-3.3×`, `R40 = 100k` body `-0.33×`, `R41 = 33k` feedback) and `R42 = 1k` series output protection (`XS5` `OUT`, `TN` `NC`). Native audio output is `~10 Vpp` centered at `0V` DC.

---

## Component & SMD Strategy

- **Active Semiconductors (`B.Cu`, JLCPCB SMD PCBA)**:
  - **Op-Amps (`U1`, `U2`)**: `2× TL074H` (`SOIC-14`, TI `TL074HCDR` / `TL074HIDR`; standard `TL074` pin-compatible fallback).
  - **NPN Transistors (`VT2`, `VT3`, `VT4`, `VT6`)**: `BC848B` (`SOT-23`, explicit `B` gain bin, e.g., `BC848B,215` / `BC848BLT1G`).
  - **Avalanche Fallback (`VT2_THT`)**: Parallel DNP `TO-92` 3-pin footprint (`C`=`NC`, KEC `BC548B` Tayda `A-141`, datasheet-verified flat-face pinout `1=C [NC], 2=B [GND], 3=E [NOISE_RAW]` matching `TO-92_Inline`) wired in parallel with `VT2` (`E` to `NOISE_RAW`, `B` to `GND`; excluded from SMD CPL). **Must be called out in the build notes** (leave unstuffed by default; test SMD `VT2` avalanche noise at `TP4` first, and only remove `VT2` and install `VT2_THT` if the SMD batch fails breakdown) and **included on the THT purchase list** as cheap (`$0.04`) bench-fallback insurance.
  - **PNP Transistors (`VT1`, `VT5`)**: `BC858B` (`SOT-23`, explicit `B` gain bin).
  - **Diodes**: `SS14` / `B5819W` (`SOD-123`) for `VD1`, `VD2`; `BAT54S` (`SOT-23`) for `VD4`, `VD6`, `VD_TCV`; `1N4148W` (`SOD-323`) for `VD3`, `VD5`, `VD7`–`VD11`.
- **Capacitors**:
  - **Audio / VCA HF / HPF / Differentiator (`<= 10 nF`)**: **`0805` C0G/NP0 (`50V`, `5%`)** SMD MLCCs for `C1` (`10nF`), `C1B` (`10nF`), `C15` (`2.2nF`), `C16` (`2.2nF`), `C17` (`1nF`), `C19` (`1nF`), and `C20` (`10nF`).
  - **Bridged-T Tank & VCA Coupling (`33 nF`)**: **`1206` C0G/NP0 (`50V`, `5%`)** SMD MLCCs for `C11` (`33nF`), `C12` (`33nF`), and `C13` (`33nF`) — zero microphonics or DC-bias drift under full JLCPCB PCBA.
  - **Avalanche Noise Preamp Coupling (`C10`)**: **`1× 1µF` THT `5.0 mm` box film (`WIMA MKS2 1µF 63V 5%`, `MKS2C041001F00JSSD`, `7.2 × 5.0 × 10.0 mm`, Tayda `A-933`)** mounted on `B.Cu` (fits `7.2 × 5.5 mm` footprint; eliminates microphonics ahead of `U1A`; marked `DNP` in JLCPCB CPL). Legacy alt `A-3290` (`50V 10%`) is OOS on Tayda; verified in-stock `63V 5%` `7.2 × 5.0 × 10.0 mm` Tayda alternates are `A-8409` (Faratronic `C241J105J2SA201`) and `A-4755` (KEMET `R82DC4100DQ60J`).
  - **Envelope Timing (`C14`, `C18`)**: **`1206` `50V` X7R** SMD MLCCs for `C14` (`470nF` Snappy env) and `C18` (`470nF` Attack env) — DC-only paths (`0–5.5V` swing) with negligible bias loss on a `50V` `1206` dielectric.
  - **Power Reservoirs (`C6`, `C7`)**: `47µF / 35V` THT radial aluminum electrolytic (`B.Cu`, Tayda `A-6764`, `5 × 11 mm`, `2.0 mm` pitch).
  - **Decoupling & LED Stretcher**: `0603` `100nF 50V X7R` (`C2`–`C5`, `C8`, `C9`) and `0805` `15nF 50V C0G` (`C_LED`).
- **Resistors & Trimmer**:
  - **General**: `0603` `1%` thick-film SMD (JLCPCB Basic preferred).
  - **Power Series (`R9`, `R10`)**: `1206` `10Ω` `0.25 W` SMD.
  - **Noise Preamp Trimmer (`RV_NOISE`)**: `50k` SMD trimmer (`3×3 mm`, e.g., Bourns `TC33X-2-503E` / `JER33X-1-54` `C48997890`) on `B.Cu` in series with `R18A` (`10k`), wired **`CW` = higher gain** (`17.7×` CCW → `101×` CW).
- **Panel Hardware (`F.Cu`, THT — all marked `DNP` in JLCPCB CPL; ordering BOM: [`modules/snare-drum/production/tayda_tht_bom.md`](../../modules/snare-drum/production/tayda_tht_bom.md))**:
  - **Jacks (`XS1`–`XS5`)**: `5×` QingPu `WQP-WQP518MA` (`WQP-PJ398SM`, Tayda `A-7896`, **sold without nuts** — pair with `5×` mating Tayda `A-7899` hex or `A-7900` knurled nuts) vertical 3.5 mm mono switched (`6.2 mm` PTH GND drill, `9.5 mm` keepout).
  - **Potentiometers (`R1`–`R5`)**: `5×` `pot_9mm` (Alpha `RD901F-40-15R1-*`, M7×0.75 metal bushing with nut & washer included, `10.0 mm` body height, `15 mm` total `L = 10 mm shaft + 5 mm bushing`, **`6.35 mm` (`1/4"`) smooth round metal shaft** requiring set-screw knobs with `13–15 mm` skirt OD, non-detent across all 5 SKUs, `Eurorack_Custom:Potentiometer_Alpha_RD901F-40-00D_Single_Vertical_CircularHoles_MP` with `MP` grounded to `GND`, `7.2 mm` PTH GND drill, `11.0 mm` keepout) preserving **all 5 original tapers** via Tayda SKUs: `B1k` (`A-1841`), `B5k` (`A-1859`), `B250k` (`A-1843`), `B100k` (`A-1848`), and `A100k` (`A-1855`).
  - **Manual `TRIG` Push-Button (`SW1`)**: `1×` Tayda `A-4812` (`TS-1112F`, `12×12×7.3 mm` THT tactile switch, `3.8 × 3.8 mm` square stem, `Button_Switch_THT:SW_PUSH-12mm`) + snap-on Round Tactile Cap (Tayda `A-4819` red; series datasheet `A-4814.pdf`: `Ø11.5 mm` upper button OD, `Ø12.8 mm` bottom retention flange OD, `7.6 mm` cap height). Tighten front-panel cutout to **`12.0 mm` NPTH** for `0.25 mm` radial clearance around the `Ø11.5 mm` button while keeping the `Ø12.8 mm` flange captive behind the panel, and physically test-fit assembled height (`~11.9–12.5 mm`) against the `10.5 mm + 1.6 mm = 12.1 mm` PCB-to-panel stack before freezing panel Gerbers.
  - **Indicator LED (`D_TRIG`)**: `1×` `3 mm` red diffused THT LED (Tayda `A-261`, `2.0–2.2V` Vf, `4,000–6,000 mcd`, `LED_THT:LED_D3.0mm`, `3.2 mm` NPTH drill, `4.0 mm` keepout). **No bezel**: PCB-mounted proud through the `3.2 mm` NPTH faceplate hole sized for the `Ø3.0 mm` LED body, restrained from behind by the LED's rear body flange (dry-fit panel before soldering leads).
- **Test Points (`B.Cu`, THT `RH-5001`, marked `DNP` in SMD CPL)**:
  - `10×` Ronghe **`RH-5001`** miniature loop test points (`LCSC C5199801` — optional DNP, not stocked at Tayda; unstuffed `1.0 mm` PTH holes or wire loops work as bench alternatives, `TestPoint:TestPoint_Keystone_5000-5004_Miniature`, `1.0 mm` PTH drill, `2.0 mm` pad, placed clear of `F.Cu` panel controls):
    - `TP_P12` (`+12V` post-filter rail)
    - `TP_N12` (`-12V` post-filter rail)
    - `TP_GND` (`GND` scope ground clip)
    - `TP1` (`TRIG_COMP_OUT` — `U2A` comparator output)
    - `TP2` (`BODY_OUT` — `U2C` bridged-T body resonator output)
    - `TP3` (`DECAY_FB_OUT` — `U2D` decay feedback inverter output)
    - `TP4` (`NOISE_AMP_OUT` — `U1A` avalanche noise preamp output, calibration point for `RV_NOISE`)
    - `TP5` (`TRIG_PULSE` — `VT3.E` accent-scaled trigger emitter follower; verifies `ACC` switching `~1.8V` vs. `~5.8V`)
    - `TP6` (`SNAPPY_ENV` — `C14` Snappy envelope node; verifies `SNAPPY CV` floor & `R5` discharge)
    - `TP7` (`HPF_OUT` — `U1B` Sallen-Key HPF unity-buffer output pre-`C20`; verifies `~3.4 kHz` snare sizzle & `0V` DC bias)

---

## Control Surface & I/O

### Panel Manifest (12 Elements)

| Ref | Panel Label | Hardware | Taper / Type | Normalling / Function |
| --- | --- | --- | --- | --- |
| `R1` | `TUNE` | 9 mm vertical pot | `B1k` | Base bridged-T body resonator pitch (`CW` = higher) |
| `R3` | `DECAY` | 9 mm vertical pot | `B250k` | External body decay feedback (`CW` = longer) |
| `R2` | `ATTACK` | 9 mm vertical pot | `B5k` | Body pitch-transient charge rate (`CW` = sharper attack) |
| `R5` | `SNAPPY` | 9 mm vertical pot | `A100k` | Snare wire noise VCA level and decay |
| `SW1` | `TRIG` | `12×12×7.3 mm` tact (`A-4812`, `TS-1112F`) + red cap (`A-4819`) | Momentary NO | Manual trigger audition button |
| `D_TRIG` | *(LED)* | `3 mm` diffused THT LED | Unipolar | Trigger / Accent visual indicator (`~33 ms` buffered stretch) |
| `R4` | `TUNE CV` | 9 mm vertical pot | `B100k` | Attenuator for `TUNE CV` input |
| `XS2` | `TUNE CV` | `WQP-PJ398SM` jack | Input | Body pitch CV input; `TN` normalled to `GND` |
| `XS3` | `SNAPPY CV` | `WQP-PJ398SM` jack | Input | Snappy decay CV floor (`0V` = short, `+CV` = long); `TN` normalled to **`+12V` via `100k`** |
| `XS4` | `TRIG` | `WQP-PJ398SM` jack | Input | Trigger input; `TN` normalled to `GND` |
| `XS1` | `ACC` | `WQP-PJ398SM` jack | Input | Accent gate (`0V` = soft, `+5V..+12V` = loud); `TN` normalled to **`+12V` via `100k`** |
| `XS5` | `OUT` | `WQP-PJ398SM` jack | Output | Audio output (`1k` series impedance, `~10 Vpp`); `TN` `NC` |

### 10 HP Panel Layout (`50.50 mm` × `128.50 mm`)

Centered `108.0 mm` PCB (`10.25 mm` top/bottom rail clearance) with `25.0 mm` pot column pitch, `22.0 mm` pot row pitch, and `14.5 mm` bottom jack pitch:

- **Row 1 (Body)**: `TUNE` (`R1`, left) | `DECAY` (`R3`, right)
- **Row 2 (Attack & Wires)**: `ATTACK` (`R2`, left) | `SNAPPY` (`R5`, right)
- **Row 3 (Audition & CV Atten)**: `TRIG` button (`SW1`, left) | `D_TRIG` `3 mm` LED (center) | `TUNE CV` pot (`R4`, right)
- **Row 4 (CV Jacks)**: `TUNE CV` (`XS2`, left) | `SNAPPY CV` (`XS3`, right)
- **Row 5 (Core I/O Jacks, `14.5 mm` pitch)**: `TRIG` (`XS4`) | `ACC` (`XS1`) | `OUT` (`XS5`)

### Panel Fabrication & Mandatory Markings

- Generated via `eurorack-panel --blank-front --spec-md kicad/panel_svg_spec.md` + custom 1:1 mm `panel_art/` Plain SVGs (`front_silkscreen.svg` → `F.SilkS`, `front_soldermask.svg` → `F.Mask`).
- Finish: **`1.6 mm` Matte Black FR4**, **White silkscreen**, **ENIG gold** finish, solid grounded `F.Cu`/`B.Cu` `GND` shield planes.
- **Mandatory markings on BOTH mainboard (`B.SilkS`) and front panel (`B.SilkS`)**:
  - `5.0 × 5.0 mm` solid white JLCPCB QR square (with copper/via/track keepout beneath).
  - `github.com/domesticmouse/konstruct-8-modules` (plus mirrored `SNARE`, rev, and `10 HP` on panel `B.SilkS`).

---

## Power & Rail Estimates

| Rail | Idle Draw | Peak Draw (`33 ms` Accented Trig + LED) | Worst-Case Budget |
| --- | --- | --- | --- |
| **`+12V`** | `~9 mA` | `~18 mA` | `28 mA` |
| **`-12V`** | `~8 mA` | `~11 mA` | `16 mA` |

*(Internal rails sit at `~±11.5V` after `SS14`/`B5819W` + `10Ω` series filtering.)*

---

## Verification Criteria

### Automated Checks (Required Before Sign-Off)

1. **SKiDL & Schematic**: `ERC()` returns `0` errors; `.kicad_sch` generated with `flatness=0.0, auto_stub=True` (`.stub = True` on `-12V`) passes `kicad-cli sch erc` with `0` errors and contains zero `PWR_FLAG` leaks in `.net` or BOM XML.
2. **Mainboard PCB & Silkscreen**: `kicad-cli pcb drc --severity-all --refill-zones` returns `0` errors and `0` unconnected items; `analyze_pcb.py` clean; `silk_annotator.py --inspect` reports `0` overlaps/tether drift; `-12V / RED STRIPE` callout, `5.0 × 5.0 mm` QR square, and GitHub URL verified on 3D mm-ruler renders.
3. **BOM / CPL & Gerbers**: `C6`, `C7`, `C10`, `VT2_THT`, `J_PWR`, `R1–R5`, `XS1–XS5`, `SW1`, `D_TRIG`, and `TP1–TP7`, `TP_P12`, `TP_N12`, `TP_GND` are cleanly marked `DNP` / excluded from the SMD CPL; `analyze_gerbers.py` clean.
4. **Front Panel**: Panel DRC returns `0` errors; front/back 3D renders confirm SVG artwork clearance around all cutouts, `M3` slots, and `B.SilkS` QR/URL/metadata; physical fit of Tayda `A-4812` + red round cap (`A-4819`) checked against the locked `12.0 mm` NPTH cutout (`Ø11.5 mm` upper OD / `Ø12.8 mm` captive retention flange) and `12.1 mm` PCB-to-panel stack height.
5. **Code Quality**: `ruff check` and `ruff format --check` pass on all project Python files.

### Bench Bring-Up Checks

1. Verify `~±11.5V` internal rails at `TP_P12` and `TP_N12` (referenced to `TP_GND`) and at `U1`/`U2` pins 4 and 11 with zero abnormal heating on `R9`/`R10`.
2. Probe `TP1` (`TRIG_COMP_OUT`) and `TP5` (`TRIG_PULSE`): confirm `TP1` swings `~±11V` cleanly on both external `3.3V` triggers (`XS4`) and manual `SW1` presses (both unpatched and with a cable holding `0V` at `XS4`), confirm holding `SW1` does not block incoming triggers at `XS4`, and confirm `TP5` steps cleanly between unaccented (`~1.8V`) and accented (`~5.8V`) levels.
3. Verify `ACC` (`XS1`): unpatched produces full punch + brighter `D_TRIG` flash; `0V` patched produces soft hit + dimmer flash; `+5V` patched restores full accented punch + brighter flash.
4. Probe `TP4` (`NOISE_AMP_OUT`): verify SMD `VT2` (`BC848B`) avalanche breakdown produces wideband white noise and dial `RV_NOISE` to match stock `46.5×` / balanced snare wire level (falling back to `VT2_THT` only if SMD reel fails breakdown).
5. Probe `TP6` (`SNAPPY_ENV`) and verify `SNAPPY CV` (`XS3`): unpatched retains full stock `SNAPPY` (`R5`) knob travel; `0V` patched shortens noise decay; positive CV lengthens snare wire sustain.
6. Probe `TP2` (`BODY_OUT`), `TP3` (`DECAY_FB_OUT`), and `TP7` (`HPF_OUT`) to verify `U1B` Sallen-Key HPF (`C17`/`C19`/`R35`/`R37`/`C20`) delivers crisp `~3.4 kHz` snare sizzle with zero DC offset, verify `TUNE`, `TUNE CV`, `ATTACK`, `DECAY`, and `SNAPPY` across full travel, and confirm `~10 Vpp` audio centered at `0V` DC at `OUT` (`XS5`).

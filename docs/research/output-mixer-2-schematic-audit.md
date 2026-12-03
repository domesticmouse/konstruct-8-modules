# Output Mixer 2 Schematic Audit: Moritz Klein × Erica Synths EDU DIY Output Mixer 2

> **Scope**: Primary-source engineering audit of the **Mixer** **Reference schematic** (`EMIXDR1.sch` v1.0, `schematics/output-mixer-2.pdf`), its extracted circuit description and pin-to-pin netlist ([`schematics/output-mixer-2.md`](../../schematics/output-mixer-2.md)), and the published build manual (`manuals/OUTPUT_MIXER2_MANUAL_v2.pdf`), evaluated against [`docs/standards/shared-module-standards.md`](../standards/shared-module-standards.md) and the four locked **Voice** **Design specs**.  
> **Terminology**: Follows [`GLOSSARY.md`](../../GLOSSARY.md) (**Voice**, **Mixer**, **Reference schematic**, **Standalone module**, **Combined unit**, **Design spec**).  
> **Wayfinder Ticket**: [Audit Output Mixer 2 reference schematic for errata, shared blocks, and SMD/hardware risks](https://github.com/domesticmouse/konstruct-8-modules/issues/15)

---

## Executive Summary

The **Mixer** (`EMIXDR1.sch`, `DIY EDU DRUM MIXER` / `Output Mixer 2`) is an all-analog 4-channel summing mixer with pre-fader Aux Send/Return (`DA1B`/`DA1C`), parallel `1N4148` diode overdrive (`VD3`/`VD4` + `DA1D`), normalled pre-output Insert FX (`XS8`/`XS9`), AC-coupled output buffering (`C11`/`R30` + `DA2B`), dual-mono Line Out (`DA2C` → `XS10`), and a dedicated dual-channel `NJM4556AD` Headphone Out (`DA3` → `XS5`). Unlike the four **Voices**, the **Mixer** contains no trigger/accent circuitry, toggles, LEDs, or trimmers, and its 20 panel elements (`10` potentiometers, `8` mono jacks, `2` TRS stereo jacks) originally spanned a **2-board sandwich** (`EMIXDR1M` + `EMIXDR1C`) connected by 36 board-to-board header pins (`XP2`/`XS11` 1×16, `XP3`/`XS12` 1×20).

Auditing the circuit against primary-source datasheets, KiCad 10 footprints, and [`docs/standards/shared-module-standards.md`](../standards/shared-module-standards.md) reveals **five critical engineering findings** that must be resolved before locking the **Mixer** **Design spec**:

1. **Power-Entry & `DA3` (`NJM4556AM`) Thermal / Rail-Sag Risk**: `NJM4556A` draws `9 mA` typ (`12 mA` max) quiescent (`~207–276 mW` at `±11.5V` rails before any audio load), whereas Nisshinbo's SMD **`NJM4556AM` (`DMP-8`)** package is rated at only **`300 mW`** (`T_a = 25°C`, `T_j(max) = 125°C`) vs. **`700 mW`** for `DIP-8` (`NJM4556AD`). Driving dual-mono `32Ω` or `16Ω` headphones simultaneously pushes `DA3` well past `300 mW`, sags the shared internal `±11.5V` rails by `~1.0–2.0 V` across the `10Ω` (`R11`/`R12`) series resistors, and leaves zero short-circuit margin if a TS mono plug is inserted into `PHONES OUT` (`XS5`).
2. **DMP-8 Package Footprint Trap & `OPA1688IDR` Alternative**: `NJM4556AM` uses Nisshinbo's **`5.0 × 6.8 mm` `DMP-8`** package (`~6.0–6.4 mm` span), **not** JEDEC `3.9 × 4.9 mm` `SOIC-8`. Placing it on `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm` leaves only a `3.00 mm` inner pad gap under a `5.0 mm` body. Conversely, **TI `OPA1688IDR`** fits standard JEDEC `SOIC-8_3.9x4.9mm_P1.27mm`, handles `±18V` (`36V`) and `±75 mA`, cuts idle current to `3.2 mA` total (`74 mW`), and offers `1.08 W` thermal headroom (`R_θJA = 116.1 °C/W`, `T_j(max) = 150°C`).
3. **TRS Stereo Jack (`WQP-PJ366ST` / `WQP419GR`) Body Width & KiCad Footprint Gap**: KiCad 10 ships `Jack_3.5mm_QingPu_WQP-PJ398SM_Vertical_CircularHoles` (mono switched `T/TN/S`), which matches the `10.0–10.5 mm` PCB-to-panel stack height and `3-pin` coordinate grid of `WQP-PJ366ST` (`WQP419GR`), **but** `WQP-PJ366ST` is `~10.0 mm` wide (`1 mm` wider than `9.0 mm` `WQP-PJ398SM`) and wires Pin 2 (`TN` coordinate) as `Ring` rather than a normalled switch.
4. **HP Sizing Conflict (`10–12 HP` vs. `14–16 HP` Standalone & `54 HP` Combined Unit)**: Packing 10 pots + 10 jacks onto a single-PCB **Standalone module** at `10 HP` violates both our `>= 18 mm` pot pitch and `>= 12.7 mm` jack pitch standards. Even `12 HP` (the original Erica Synths width) forces `~14–15 mm` 4-column pot pitch and `~12.4 mm` bottom jack pitch. Ergonomic standalone compliance favors **`14–16 HP`**, while the **`54 HP` Combined unit** (`44 HP` from the four locked **Voices** + `10 HP` remaining) requires reclaiming `4–6 HP` by normalling `Voices 1–4` directly into the **Mixer** and sharing one power-entry block.
5. **Manual-vs-Schematic Errata**: `manuals/OUTPUT_MIXER2_MANUAL_v2.pdf` contains multiple refdes typos in its Assembly Appendix (pp. 40–41 mislabel `VD1`/`VD2` as `VD4`/`VD5`, `R11`/`R12` as `R34`/`R35`, `C3`/`C4` as `C6`/`C7`, and omit `C10`), swaps male/female header instructions between `EMIXDR1M` and `EMIXDR1C` (pp. 48–49), mislabels non-switching `WQP-PJ366ST` jacks as *"Switched stereo"* (p. 4), and diverges on `C1`/`C2` voltage rating (`25V` drawn on p. 3 vs. `16V` in `EMIXDR1.sch`) and `DRIVE` naming (`DISTORTION` `250k` in Labor Ch. 4 vs. `DRIVE` `B100k` on panel).

---

## 1. Shared `±12V` Power Entry & Rail Current Analysis

### 1.1 Power-Entry Topology & Quiescent Baseline

In `EMIXDR1.sch`, power enters via `XP1` (`2×5` shrouded Eurorack IDC: pins `1–2` = `-12V`, `3–8` = `GND`, `9–10` = `+12V`), through `VD1`/`VD2` (`1N5819`), `R11`/`R12` (`10Ω`), `C1`/`C2` (`47µF / 16V` bulk), `C3`/`C4` (`0.1µF` entry ceramic), and per-IC `0.1µF` decoupling pairs `C5`/`C6` (`DA1`), `C7`/`C8` (`DA2`), and `C9`/`C10` (`DA3`). Under [`docs/standards/shared-module-standards.md`](../standards/shared-module-standards.md) §4, these map directly to `J_PWR`, `SS14`/`B5819W` (`SOD-123`), `10Ω` `1206` (`0.25 W`), **`47µF / 35V`** SMD aluminum electrolytics, and `100nF` (`0805` `50V` X7R) ceramics.

| Device / Rail Consumer | Count | Idle Current (`+12V` / `-12V`) | Max Idle / Spec | Primary Source |
| --- | --- | --- | --- | --- |
| `DA1` + `DA2` (`TL074` classic) | 8 ch | `~11.2 mA` typ (`1.4 mA/ch`) | `20.0 mA` (`2.5 mA/ch`) | TI `TL074` datasheet |
| *Alternative: `TL074H` (`U1` + `U2`)* | *8 ch* | *`~7.5 mA` typ (`0.94 mA/ch`)* | *~`11–12 mA`* | TI `TL074H` datasheet |
| `DA3` (`NJM4556AD` / `NJM4556AM`) | 2 ch (1 pkg) | `~8.5–9.0 mA` typ (`9 mA` @ `±15V`) | `12.0 mA` | Nisshinbo `NJM4556A` datasheet |
| Passive DC dividers / bias | — | `< 0.1 mA` | `< 0.2 mA` | `EMIXDR1.sch` (`DA1`–`DA2` audio AC/0V rest) |
| **Total Idle Draw (Stock `TL074` + `NJM4556A`)** | **3 ICs** | **`~20.2 mA`** | **`~32.0 mA`** | *(Erica Synths spec: `25 mA` `+12V` / `20 mA` `-12V`)* |
| **Total Idle Draw (`TL074H` + `OPA1688IDR`)** | **3 ICs** | **`~10.7 mA`** | **`~16.0 mA`** | TI `TL074H` + `OPA1688` (`1.6 mA/ch`) datasheets |

*Note*: Erica Synths' published spec for `Output Mixer 2` is **`25 mA` @ `+12V`**, **`20 mA` @ `-12V`**, `12 HP`, `35 mm` depth (Erica Synths product listing / Found Sound retail spec). That `20–25 mA` figure reflects quiescent / light-signal operation—it does **not** capture peak dual-channel headphone current into `16Ω` or `32Ω` loads.

### 1.2 Headphone Load Currents (`DA3`) & Interaction with `SS14`/`B5819W` + `10Ω` (`0.25W`)

Both `DA3B` (Tip) and `DA3A` (Ring) run as inverting amplifiers (`R32`/`R33 = 10k`, `R35`/`R36 = 3.3k`, gain `-0.33×`) followed by `R38`/`R39 = 10Ω` series isolation into `PHONES OUT` (`XS5`). Because `XS5` is driven **dual-mono in phase**, both `DA3A` and `DA3B` draw peak current from the **same rail simultaneously** on each waveform half-cycle:

- **Internal Rail Baseline (Idle, `20 mA`)**: `B5819W` (`~0.30 V` @ `20 mA`) + `10Ω × 20 mA` (`0.20 V`) = **`0.50 V` drop → `±11.50 V` internal rails**.
- **Nominal Eurorack Mix (`±5 V` / `10 Vpp` at `POST_INS_BUF`)**: `DA3` outputs swing `±1.65 V` (`3.30 Vpp`), driving `R_total = 10Ω + R_load`.
- **Saturated / Multi-Voice / `DRIVE` Peak (`±10.5 V` / `21 Vpp` at `POST_INS_BUF`, when 4 hot voices sum into rail clipping or `DRIVE` pushes `DA1D` toward rails)**: `DA3` attempts `±3.47 V` swing, hitting `NJM4556A`'s `±70 mA/ch` capability (`~140 mA` dual-mono load + `20 mA` idle).

| Operating Scenario (Dual-Mono `XS5`) | `V_drv` Peak | Load Current (`2× ch` Peak) | Total Peak Rail Current (`+I_idle`) | `B5819W` `V_F` + `10Ω` Drop | Sagging Internal Rail | `R11`/`R12` RMS Power (`10Ω`, `0.25W` cap) | `DA3` Total Dissipation (`NJM4556AM` `300 mW` limit) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Idle (No Signal / Unplugged)** | `0 V` | `0 mA` | `~20 mA` | `0.30 V + 0.20 V` | `±11.50 V` | `4 mW` (1.6%) | **`~207 mW` typ / `276 mW` max** |
| **Nominal Sine (`±5V` in, `32Ω` phones)** | `±1.65 V` | `78.6 mA` (`39.3 mA/ch`) | `~99 mA` | `0.38 V + 0.99 V` | `±10.63 V` | `~30 mW` (12%) | **`~719 mW`** *(exceeds `300 mW`!)* |
| **Nominal Sine (`±5V` in, `16Ω` IEMs)** | `±1.65 V` | `127.0 mA` (`63.5 mA/ch`) | `~147 mA` | `0.40 V + 1.47 V` | `±10.13 V` | `~74 mW` (30%) | **`~990 mW`** *(far exceeds `300 mW`!)* |
| **Worst-Case Clipped Square (`±10.5V` in, `32Ω`/`16Ω`)** | `±3.47 V` | `~140–165 mA` *(chip limit)* | `~160–185 mA` | `0.42 V + 1.60 V` | **`~±9.98 V`** | **`~130 mW`** (52% of `0.25W`) | **`> 1.2 W` continuous** *(thermal hazard)* |
| **Fault: Mono TS Plug in `XS5` (`Ring` shorted to `GND`)** | `±1.65–3.47 V` | `~70–100+ mA` (1 ch shorted) | `~110–140+ mA` | `0.40 V + 1.20 V` | `~±10.40 V` | `~100–200 mW` | **`> 1.0 W` in `DA3A` alone** |

*Derivation notes*: For a half-wave-rectified sine of peak `I_pk` riding on DC quiescent `I_Q` per rail, `I_RMS = sqrt(I_Q^2 + 2·I_Q·(I_pk/π) + (I_pk/2)^2)`. For a 50%-duty square wave (`I_Q + I_pk` active, `I_Q` idle), `I_RMS = sqrt(0.5·(I_Q + I_pk)^2 + 0.5·I_Q^2)`. For `B5819W` (`SOD-123`), `V_F` scales logarithmically from `~0.30 V` (`20 mA`) to `~0.42 V` (`0.2 A`) per MDD/Sangdest `B5819W` typical forward characteristics (`0.60 V` max @ `1 A`).

### 1.3 Key Power-Rail Conclusions

1. **`10Ω` `1206` (`0.25 W`) Wattage Margin**: Continuous `0.25 W` ceiling in `10Ω` is `I_RMS = 158.1 mA` (`111.8 mA` at 50% derating). Normal percussive drum transients (high crest factor) keep `P_R11`/`P_R12` well under `~30–60 mW`, **but** sustained bass-heavy / distorted `DRIVE` loops into `16Ω` headphones or a `TS`-plug short on `XS5` push `R11`/`R12` into the `130–200 mW` range (noticeably warm/hot, eroding the sacrificial-fuse margin). Upgrading `R11`/`R12` to **`0.5 W` `1206` surge-rated** (or `2× 20Ω` `1206` in parallel) OR reducing idle/load current improves margin without breaking the `10Ω` RC filter standard.
2. **Audio-Rate Rail Sag & Shared-Rail Coupling**: `R11`/`R12` (`10Ω`) + `C1`/`C2` (`47µF`) have a time constant `τ = 470 µs` (`f_c ≈ 339 Hz`). A `50 Hz` kick transient has a `10 ms` half-cycle (`21×` longer than `τ`), so `DA3`'s current pulses pass straight through `R11`/`R12`, modulating the **shared** internal `±12V` rails by **`~1.0–1.6 V`** (`±11.5V` → `~±10.0V`). That bounce reduces `DA1`/`DA2` headroom during simultaneous Kick + Headphone peaks and relies solely on `DA1`/`DA2` PSRR to stay out of `LINE OUT` (`XS10`) and `SEND FX` (`XS6`). Separating `DA3`'s power filter or bumping `C1`/`C2` to `100µF–220µF` (if height allows) reduces sub-bass rail droop.
3. **`DA3` (`NJM4556AM` `DMP-8`) Thermal Bottleneck**: At `±11.5 V`, quiescent dissipation alone (`~207 mW` typ, `276 mW` max) consumes **69%–92%** of `NJM4556AM`'s **`300 mW`** (`T_a = 25°C`, `T_j(max) = 125°C`) rating before headphones are even plugged in! In a warm closed Eurorack skiff (`40–50°C` ambient), `NJM4556AM` has virtually **zero** thermal margin under continuous `16Ω`–`32Ω` playback.

---

## 2. Manual-vs-Schematic Errata, BOM Discrepancies & Electrical Quirks

### 2.1 Reference Schematic Quirks & Electrical Behavior (`EMIXDR1.sch`)

1. **Unused Op-Amp Termination (`DA2A`, `TL074`)**:
   - `DA2A` (`pins 1, 2, 3`) has pin 3 (`+`) tied to `GND` and pin 2 (`-`) tied to pin 1 (`DA2A_UNUSED_OUT`). This is the textbook unity-gain grounded follower termination preventing open-input oscillation or rail clamping.
2. **Test Points (`TP1`, `TP2`) & Grounded Pads (`X1`, `X2`)**:
   - `EMIXDR1.sch` exposes only two signal test points—`TP1` (silkscreen `A`, `DRIVE_CCW` at `DA1A.1`) and `TP2` (silkscreen `B`, `DRIVE_CW` at `DA1D.14`)—leaving `+12V`, `-12V`, `GND`, `SEND_FX`, `INSERT_FX_OUT`, and `POST_INS_BUF` without dedicated PCB test pads.
   - `X1` and `X2` are single-pin `GND`-connected mechanical/chassis pads on `EMIXDR1.sch` (`GND` net). Manual p. 43/44/50 shows one M3 spacer hole connecting `EMIXDR1C` and `EMIXDR1M` via an `11 mm` spacer.
3. **AC-Coupling High-Pass Filter (`C11` / `R30`) & `EMIXDR1.sch` PDF Erratum**:
   - `C11` (`1µF`) + `R30` (`100k` to `GND`) sets `f_c = 1 / (2π × 100kΩ × 1µF) ≈ 1.59 Hz` (manual p. 19: *"around 1.6 Hz"*). Sitting directly behind `INSERT FX IN` (`XS9`), `C11` strips DC offset introduced by `DA1A`, `DA1D`, `DA2D`, or external insert pedals/modules before feeding unity buffer `DA2B` → `PHONES OUT` & `LINE OUT`.
   - **`EMIXDR1.sch` v1.0 PDF Erratum**: Direct inspection of `schematics/output-mixer-2.pdf` (Zones 5A–6A & 6C) reveals a schematic bug in the published PDF: `C11` is wired between `DRIVE` (`XS12.17`) and `DA2D.12` (`+`) with **no DC bias resistor to `GND`** (floating JFET input), while `INSERT_FX_IN` (`XS12.13`) connects DC-coupled directly to `R30` (`100k`) + `DA2B.5`. Placing `C11` on `INSERT_FX_IN` ahead of `R30`/`DA2B.5` (per `OUTPUT_MIXER2_MANUAL_v2.pdf` p. 19, `schematics/output-mixer-2.md`, and the rebuild) fixes the floating-input bug and AC-couples `INSERT FX IN`.
   - *Quirk*: `SEND FX` (`XS6`) and `INSERT FX OUT` (`XS8`) are **DC-coupled**, so any DC offset on `IN1`–`IN4` passes out to external FX. (All four rebuilt **Voices** rest at `0V` DC once FM Drum's `VT12` VCA offset is nulled.)
4. **Gain Staging, Phase Polarity & Output Impedances**:
   - **Main Summer (`DA1A`)**: 5× `100k` inputs (`R13–R17`) + `100k` feedback (`R22`) → **`-1×`** inverting gain per channel.
   - **Pre-Fader Aux Send (`DA1B` + `DA1C`)**: `R5–R8` (`A100k`) tap `IN1–IN4` *before* `R1–R4` level faders (`pre-fader` send). `DA1B` sums at `-1×` (`R18–R21`, `R23 = 100k`), and `DA1C` inverts again (`R25 = R26 = 100k`) for net **`+1×` non-inverted** polarity out through `R29 = 470Ω` (`XS6`). Returning via `XS7` (`RETURN FX`) into `DA1A` (`-1×`) keeps Aux Return in phase with dry channels at `DA1A.1` (assuming the external FX does not invert).
   - **Parallel Diode Overdrive (`VD3`/`VD4` + `DA1D` + `R10`)**: `R24` (`15k`) drives anti-parallel `1N4148` diodes `VD3`/`VD4` to `GND` (soft-clipping around `~±0.55–0.65 V`), followed by `DA1D` non-inverting makeup gain **`1 + 100k/15k = 7.67×`** (`+17.69 dB`). Both `DRIVE_CCW` (`DA1A.1`) and `DRIVE_CW` (`DA1D.14`) share the **same `-1×` phase**, preventing phase cancellation across `R10` (`B100k`). *Quirk*: For a `±5V` dry signal, `±0.65V × 7.67 ≈ ±5.0V` matches dry loudness; however, if `DA1A.1` exceeds `±1.5V`, `VD3`/`VD4` forward voltage rises above `0.7V` and `DA1D` approaches op-amp rail clipping (`~±10.5V`), making `DRIVE` full CW noticeably louder than CCW.
   - **`INSERT FX` Normalling (`XS8`/`XS9`)**: `DA2D.14` drives `XS9.SW` directly (`0Ω` series, zero attenuation when unpatched) and drives `XS8.T` via `R31 = 470Ω`. Plugging only into `XS8` (`INSERT FX OUT`) acts as a buffered post-drive mult without breaking the internal path; plugging into `XS9` (`INSERT FX IN`) breaks `XS9.SW`.
   - **Dual-Mono Outputs (`DA2C` `LINE OUT`, `DA3` `PHONES OUT`)**:
     - Both apply **`-0.33×`** inverting gain (`-9.63 dB`: `33k/100k` on `DA2C`, `3.3k/10k` on `DA3A`/`DA3B`), bringing a `±5 V` (`10 Vpp`) Eurorack mix down to `±1.65 V` (`3.30 Vpp` / `1.17 V_RMS` / `+3.57 dBu` line level; manual p. 20 rounds to *"3.5 V peak-to-peak"*).
     - Net module polarity from `IN1–4` to `LINE OUT` / `PHONES OUT` is **`+0.33×` (non-inverting)** (`DA1A` `-1×` × `DA2C`/`DA3` `-0.33×`).
     - Both output stages share an identical **`f_-3dB ≈ 219 kHz`** feedback compensation pole (`1 / (2π × 33k × 22pF)` on `DA2C`; `1 / (2π × 3.3k × 220pF)` on `DA3A`/`DA3B`).
     - `LINE OUT` (`XS10`) uses **`470Ω`** resistors (`R40`, `R41`) from one `DA2C` output; plugging a mono TS cable shorts `Ring` (`R41`) to `GND` (`~3.5 mA` load — harmless to `TL074`) while `Tip` remains active. `PHONES OUT` (`XS5`) uses **`10Ω`** resistors (`R38`, `R39`) from separate `DA3B`/`DA3A` outputs—safe for stereo TRS headphones, **but vulnerable to `DA3A` short-circuit current if a mono TS plug is inserted**!

### 2.2 Manual-vs-Schematic Errata & BOM Discrepancies

| Item | Manual Source (`OUTPUT_MIXER2_MANUAL_v2.pdf`) | Production Schematic (`EMIXDR1.sch`) | Severity & Disposition |
| --- | --- | --- | --- |
| **1. Assembly Appendix diode refdes typos** | p. 40: calls power Schottkys **`VD4`** (`+12V`) and **`VD5`** (`-12V`). | `VD1` (`+12V`), `VD2` (`-12V`) are `1N5819`; `VD3`/`VD4` are `1N4148` clippers; no `VD5` exists. | **Erratum (doc typo)**: `EMIXDR1.sch` `VD1`/`VD2` authoritative. |
| **2. Assembly Appendix resistor/cap refdes typos** | p. 40: pairs `C1`/`C2` with **`R34 and R35`**, and calls RF entry ceramics **`C6 and C7`**. | `10Ω` filter resistors are **`R11`/`R12`** (`R34`=`100k`, `R35`=`3.3k`); entry ceramics are **`C3`/`C4`**. | **Erratum (doc typo)**: `EMIXDR1.sch` `R11`/`R12` and `C3`/`C4` authoritative. |
| **3. Assembly Appendix decoupling cap count** | p. 41: *"Capacitors **C5 – C9** are additional decoupling capacitors."* | `EMIXDR1.sch` has **6** local decoupling caps: **`C5–C10`** (`C9`/`C10` on `DA3C`). | **Erratum (omission)**: Retain all 6 (`C5–C10`) per `EMIXDR1.sch` and p. 3 BOM (`100 nF ×8`). |
| **4. Bulk electrolytic voltage rating** | p. 3 BOM omits voltage; p. 3 illustration shows **`47µF 25V`**. | `EMIXDR1.sch` and p. 44/47 silkscreen specify **`47uFx16V`**. | **Standardize to `47µF / 35V`** per `shared-module-standards.md` §4. |
| **5. Misleading BOM illustrations** | p. 3 draws **`0,015/100`** (`15nF`) film cap next to `1 µF`; p. 4 draws two 8-pin **`TL072`** chips next to `TL074 ×2` text. | `C11` is **`1µF`**; `DA1` & `DA2` are **`TL074`** (`14-pin`). | **Erratum (copy-paste art)**: Ignore legacy Kick/2-op-amp artwork. |
| **6. Stereo jack switching description** | p. 4 BOM lists **`Switched stereo (green) x2`**; p. 40 cites only `WQP-PJ301M-12`; p. 49 says *"pinout is identical to mono sockets"*. | p. 43 silkscreen specifies **`WQP-PJ366ST`** for `XS5`, `XS10`; `EMIXDR1.sch` wires `T`, `R`, `S` (no `.SW` pins). | **Clarify**: `WQP-PJ366ST` (`WQP419GR`) is **non-switching TRS**; Pin 2 (`TN` pad pos.) is `Ring`, not `SW`. |
| **7. Swapped board-to-board header gender** | p. 48 instructs soldering **male** headers on Main PCB; p. 49 instructs soldering **female** headers on Controls PCB. | `EMIXDR1.sch` and pp. 43–44 place `XP2`/`XP3` (`PLS-*_MALE`) on `EMIXDR1C` and `XS11`/`XS12` (`PBS-*_FEMALE`) on `EMIXDR1M`. | **Obsoleted**: Single-PCB consolidation eliminates `XP2`/`XP3`/`XS11`/`XS12`. |
| **8. Photo mismatch & `DRIVE` vs. `DISTORTION`** | p. 47 photo shows **`EDUMIX1`** (*Grit Mixer v1.0*); Ch. 4 (pp. 15–18) names pot **`DISTORTION`** (`250k` on Labor). | Production panel (p. 51) & `EMIXDR1.sch` label `R10` as **`DRIVE`** (`B100k`). | **Lock `DRIVE` (`B100k`)** per `EMIXDR1.sch` and p. 51 panel. |
| **9. `C11` (`1µF`) floating-input PDF bug** | p. 19 places the `1µF`/`100k` (`1.6 Hz`) AC-coupling network ahead of the output buffer (`INSERT FX IN`). | `output-mixer-2.pdf` (`EMIXDR1.sch` v1.0) draws `C11` between `DRIVE` (`XS12.17`) and `DA2D.12` with **no DC bias resistor to `GND`**, leaving `INSERT_FX_IN` DC-coupled to `R30`/`DA2B.5`. | **Fix in rebuild**: Place `C11` on `INSERT_FX_IN` ahead of `R30`/`U2B.5` (eliminates floating `DA2D.12` JFET input and AC-couples `INSERT FX IN` at `1.59 Hz`). |

---

## 3. Panel Inventory & Mechanical / Single-PCB Consolidation

### 3.1 Complete Control, Jack & BOM Inventory

Verified directly against `EMIXDR1.sch` (`schematics/output-mixer-2.md` & `schematics/output-mixer-2.pdf`) and `OUTPUT_MIXER2_MANUAL_v2.pdf` pp. 3–4, 43–44, 51:

| Category | Count | Details / Values |
| --- | --- | --- |
| **Potentiometers** | **10** | `9×` **`A100k`** (`R1–R4` `INPUT 1–4 LVL`, `R5–R8` `INPUT 1–4 SEND`, `R9` `RETURN FX LVL`), `1×` **`B100k`** (`R10` `DRIVE`) — original PNs `R0904N-A100K/B100K-L-25KQ/LWS` |
| **Mono Switched Jacks (`3.5 mm`)** | **8** | `XS1–XS4` (`INPUT 1–4`, `SW=GND`), `XS6` (`SEND FX`, `SW=NC`), `XS7` (`RETURN FX`, `SW=GND`), `XS8` (`INSERT FX OUT`, `SW=NC`), `XS9` (`INSERT FX IN`, `SW=INSERT_FX_IN_NORM`) |
| **Stereo TRS Jacks (`3.5 mm`)** | **2** | `XS5` (`PHONES OUT`), `XS10` (`LINE OUT`) — `WQP-PJ366ST` / `WQP419GR` |
| **Toggle Switches** | **0** | None in Reference schematic |
| **Panel LEDs** | **0** | None in Reference schematic |
| **Total Panel Elements** | **20** | **`10` pots + `8` mono jacks + `2` TRS jacks** *(for comparison: Kick=11 stock/14 rebuilt, Snare=10/12, Hi-Hat=9/11, FM Drum=13/15)* |
| **ICs** | **3** | `2× TL074` (8 op-amp channels: 7 active + `DA2A` terminated), `1× NJM4556AD` (2 high-current channels) |
| **Diodes** | **4** | `2× 1N5819` (`VD1`, `VD2`), `2× 1N4148` (`VD3`, `VD4`) |
| **Fixed Resistors** | **31** | `16× 100k`, `1× 33k`, `2× 15k`, `2× 10k`, `2× 3.3k`, `4× 470Ω`, `4× 10Ω` |
| **Capacitors** | **14** | `2× 47µF` elec, `1× 1µF` (`C11`), `8× 100nF` (`C3–C10`), `2× 220pF` (`C12`, `C13`), `1× 22pF` (`C14`) |
| **Power Header** | **1** | `XP1` (`2×5` Eurorack IDC power header) |
| **Test Points / Pads** | **4** | `TP1 (A)`, `TP2 (B)`, `X1 (GND)`, `X2 (GND)` |
| **Board-to-Board Connectors** | **4 (36 pins)** | `XP2`/`XS11` (`1×16`), `XP3`/`XS12` (`1×20`) — **eliminated in single-PCB rebuild** |
| **Total Electronic BOM (excl. TPs/pads/B2B headers)** | **73** | `20` panel parts + `53` PCB electronic parts (`3` ICs + `4` diodes + `31` resistors + `14` caps + `1` `XP1`; `81` total schematic RefDes incl. `4` B2B headers + `2` TPs + `2` chassis pads) |

### 3.2 Single-PCB Consolidation (`EMIXDR1M` + `EMIXDR1C` → 2-Layer Sandwich)

Eliminating the 36-pin `XP2`/`XS11` (`1×16`) and `XP3`/`XS12` (`1×20`) interconnect offers major mechanical and routing wins—at the cost of a single layout constraint:

- **Routing & Reliability Gains**: Removes 72 THT solder joints, eliminates the `11 mm` spacer height stack tolerance and connector-mating stress, removes all `*_C` duplicate net aliases, and cuts `B.Cu` active/passive part count to only **53 SMD/THT components** (`2× SOIC-14`, `1× SOIC-8/DMP-8`, `4× SMD diodes`, `31× resistors`, `14× caps`, `1× J_PWR`, plus `RH-5001` test points).
- **Keepout & Clearance Constraint**: Because all **20 panel elements** mount on `F.Cu` of the single `108.0 mm` PCB and their THT pads (`S`/`T`/`TN` on jacks; pins `1–3` + `2× MP` mounting tabs on 9 mm pots) punch through to `B.Cu`, `B.Cu` routing and SMD placement must weave around 20 THT footprints rather than enjoying an uninterrupted `EMIXDR1M` back board. Specifically:
  - Reserve an unobstructed **`B.Cu` zone (`~18 × 28 mm`)** for `J_PWR` (`2×5` shrouded header + `-12V / RED STRIPE` silkscreen keepout) plus `5 × 5 mm` JLCPCB QR square and GitHub URL.
  - Because `53` `B.Cu` parts are relatively sparse compared to Hi-Hat (`~85`) or FM Drum (`~105`)—provided the board is **wide enough (`>= 12–14 HP`)**—routing all `53` parts cleanly on `B.Cu` between pot/jack rows is straightforward, especially since the `36` interleaved `GND` header pins disappear into a continuous `F.Cu`/`B.Cu` `GND` copper pour.

### 3.3 Standalone HP Sizing (`10–12 HP` vs. `14–16 HP`)

[`docs/standards/shared-module-standards.md`](../standards/shared-module-standards.md) §6.1 tentatively lists Output Mixer 2 as **`10–12 HP`** while enforcing **`>= 18 mm` pot pitch** and **`>= 12.7 mm` jack pitch**. Evaluating actual geometry across `10–16 HP` on a centered `108.0 mm` PCB (`10.25 mm` top/bottom rail margins; M3 slots at `Y = 3.00 mm` and `125.50 mm`):

| Target Width | Panel / PCB Width | 4-Column Pot Pitch (`IN 1–4`) | 5-Jack Row Pitch (`XS6–XS10`) | Vertical Row Fit (`108 mm` PCB) | Standards Verdict |
| --- | --- | --- | --- | --- | --- |
| **10 HP** | `50.50 mm` / `48.5 mm` | `~12.5–13.5 mm` (4-col) or `22.0 mm` (2-col × 5 rows) | `~10.6 mm` *(physically collides with `10 mm` `PJ366ST` / `9.5 mm` nuts!)* | 2-col × 5 pot rows = `~100 mm`, leaving zero room for 10 jacks | **Infeasible** — fails jack width, jack pitch, and pot pitch. |
| **12 HP** *(Erica stock)* | `60.60 mm` / `58.6 mm` | `~14.2–15.0 mm` (4-col, requires slim `10–11 mm` knobs) | `~12.4 mm` (`(60.6 - 11)/4`) — **below `12.7 mm` min** (`4 + 4 + 2` or `5 + 5` tight) | Tight 5-row vertical stack (`XS1–4`, `R1–4`, `R5–8`, `R9/XS5/R10`, `XS6–10`), `~19–20 mm` row pitch | **Compromised** — matches stock kit width, but violates `>= 18 mm` pot pitch and `>= 12.7 mm` 5-jack pitch. |
| **14 HP** | `70.80 mm` / `68.8 mm` | `~16.7 mm` (4-col) or `~22.0 mm` (3-col, `3+3+4` breaks channel symmetry) | **`13.0–13.5 mm`** (`>= 12.7 mm` met!) | Comfortable 5-row stack (`~20–21 mm` vertical pitch) + room on `B.Cu` for `J_PWR` | **Viable compromise** — meets `>= 12.7 mm` jack pitch and fits 4 columns cleanly with `11–12 mm` knobs, slightly under `18 mm` pot pitch. |
| **16 HP** | `80.90 mm` / `78.9 mm` | **`19.3 mm`** (`(80.9 - 22.9)/3`) — **meets `>= 18 mm` pot pitch!** | **`15.0 mm`** (`>= 12.7 mm` met with generous nut/plug clearance!) | Generous 5-row stack (`IN 1–4` jacks, `LVL 1–4`, `SEND 1–4`, `RETURN` / `DRIVE` / `PHONES` or `3` + `2`, bottom `5` FX/OUT jacks) | **Ergonomic Ideal** — only width that simultaneously preserves 4 aligned channel strips AND satisfies every `shared-module-standards.md` pitch rule. |

**Recommendation for Standalone Design Spec**: Choose **`14 HP`** (if compact rack parity with `12/10/10/12` Voices is prioritized and `11–12 mm` slim knobs + `16.7 mm` 4-column pitch are explicitly accepted in the spec) or **`16 HP`** (if strict `>= 18 mm` full-size knob pitch on 4 channel strips is enforced). **Do not attempt `10 HP`**, and avoid `12 HP` unless replicating the original kit's cramped `~14 mm` knobs and `< 12.7 mm` bottom jack row.

### 3.4 Fit Within the `54 HP` Combined Unit

The four locked **Voice** **Design specs** sum to exactly **`44 HP`**:
- **Kick Drum** (`docs/specs/kick-drum.md`): **`12 HP`** (`4` jacks, `7` pots, `1` toggle, `1` button, `1` LED = `14` elements)
- **Snare Drum** (`docs/specs/snare-drum.md`): **`10 HP`** (`5` jacks, `5` pots, `1` button, `1` LED = `12` elements)
- **Hi-Hat** (`docs/specs/hi-hat.md`): **`10 HP`** (`5` jacks, `4` pots, `1` button, `1` LED = `11` elements)
- **FM Drum** (`docs/specs/fm-drum.md`): **`12 HP`** (`5` jacks, `6` pots, `2` toggles, `1` button, `1` LED = `15` elements)
- **Subtotal**: **`44 HP`** (`52` panel elements), leaving **`10 HP` (`50.50 mm`)** inside the **`54 HP` (`274.00 mm`)** **Combined unit** target.

How the **Mixer** fits into that **`10 HP` net delta** in the **Combined unit**:
1. **Eliminated Duplicate Panel I/O (`-8` jacks!)**: In a unified **Combined unit**, each **Voice**'s `OUT` jack (`4` jacks) and each **Mixer** `INPUT 1–4` jack (`4` jacks) become internal PCB traces (or optionally `4` normalled break-jacks if per-voice direct outs/external mix ins are kept). Removing the `8` redundant internal patch jacks reduces **Combined unit** total panel elements from `52 + 20 = 72` down to **`64`** (or `68` with break-jacks), and eliminates the entire top `IN 1–4` jack row (`XS1–XS4`) from the **Mixer** section!
2. **Eliminated Duplicate Power Entry (`-3` `J_PWR` headers)**: One shared `±12V` power bus feeds all four **Voices** and the **Mixer** (using per-section `10Ω` isolation resistors or a higher-wattage main rail entry), reclaiming PCB area behind the **Mixer** controls.
3. **Combined Panel Allocation (`54 HP`)**: With `4` fewer jacks in the **Voices** (`-1` jack per Voice) and `4` fewer input jacks in the **Mixer**, the **Mixer** section easily fits in **`10–12 HP`** (e.g., `2` columns × `5` pots or `4` columns × `2` pot rows + `RETURN`/`DRIVE` + `6` FX/OUT jacks `SEND, RETURN, INS OUT, INS IN, LINE, PHONES` in a `3+3` bottom bay) while reclaiming `0–2 HP` across the **Voices** if needed (e.g., `11+9+9+11` continuous internal layout + `14 HP` Mixer = `54 HP`, since internal sections on one unified panel don't require integer per-section Eurorack HP boundaries!).

---

## 4. SMD / JLCPCB / Hardware Conversion Risks & Candidate Improvements

### 4.1 High-Risk SMD / JLCPCB Conversion Catalog

| Component / Ref | Original (`EMIXDR1.sch`) | Conversion Risk | Primary-Source Mitigation / BOM Lock |
| --- | --- | --- | --- |
| **`DA3` (`NJM4556AD` → SMD)** | `NJM4556AD` (`DIP-8`, `700 mW`) | **1. Package mismatch**: `NJM4556AM` (`DMP-8`, `LCSC C4366085`) is **`5.0 × 6.8 mm`** (`~6.0–6.4 mm` lead span), NOT JEDEC `3.9 × 4.9 mm` `SOIC-8` (which has only `3.00 mm` inner pad gap). `NJM4556AV` (`SSOP-8`, `0.65 mm` pitch) is only **`250 mW`**. <br>**2. Thermal limit**: `DMP-8` is rated **`300 mW`** (`T_a = 25°C`, `T_j = 125°C`), while `NJM4556A` burns `207–276 mW` at idle! <br>**3. Stock**: `C4366085` is JLCPCB Extended / intermittent stock. | **Preferred Upgrade**: **TI `OPA1688IDR` (`SOIC-8` JEDEC `3.9×4.9mm`)** — `±18V` supply, `±75 mA` short-circuit current, `1.6 mA/ch` (`74 mW` idle), `R_θJA = 116.1 °C/W`, `T_j = 150°C` (`1.08 W` max dissipation), thermal shutdown, pin-compatible dual op-amp! *(Note: check `AD8397ARZ` cautiously—max supply is `±12.0V` exact [`24V` abs limit], leaving zero headroom for `±12V` PSU tolerance!)*<br>**Heritage Fallback**: If locking `NJM4556AM`, generate a **dedicated `5.0 mm` `DMP-8` KiCad footprint** (never `SOIC-8_3.9x4.9mm`) with generous `F.Cu`/`B.Cu` thermal copper pours on pins 4 (`-12V`) & 8 (`+12V`). |
| **`XS5`, `XS10` (`WQP-PJ366ST` / `WQP419GR`)** | `WQP-PJ366ST` (`3.5 mm` TRS vertical) | KiCad 10 has `Jack_3.5mm_QingPu_WQP-PJ398SM_Vertical_CircularHoles`, **no** `PJ366ST`/`WQP419GR` footprint. `WQP-PJ366ST` (`WQP419GR`) shares the `10.0–10.5 mm` standoff height and `3-pin` (`S` at `(0,0)`, `R`/`TN` at `(0, 3.1)`, `T` at `(0, 11.4)`, bushing `(0, 6.48)`, `6.2 mm` drill) coordinates, **but its plastic body is `~10.0 mm` wide** (`±5.0 mm` vs. `±4.5 mm` on `PJ398SM`) and Pin 2 is **`Ring`**, not `TN`. | Create custom footprint `Eurorack_Custom:Jack_3.5mm_QingPu_WQP-PJ366ST_Vertical` derived from `WQP-PJ398SM`: widen `F.SilkS`/`F.Fab` body to `10.0 mm` (`±5.0 mm`), courtyard to `11.0 mm` (`±5.5 mm`), keep `(0.00, +6.48 mm)` bushing offset so `eurorack-panel` aligns `6.2 mm` drills automatically, and map symbol `AudioJack3` (`T`, `R`, `S`). Sourced at Thonk / Exploding Shed / QingPu (`WQP419GR`). |
| **`C11` (`1µF` AC coupling)** | `1µF` (post-Insert DC block before `DA2B`) | Replacing with an `0805`/`1206` X7R/X5R MLCC introduces **piezoelectric microphonics** (panel/knob taps ring into master mix) and DC-bias capacitance collapse if an external Insert FX carries DC offset (`5V` bias cuts X7R capacitance, shifting `1.59 Hz` corner + causing nonlinear distortion at LF). | Keep **THT `5.0 mm` box film (`WIMA MKS2 1µF 50V/63V`)** mounted on `B.Cu` (`DNP` in SMD CPL), matching the `1µF` film rule across Snare (`C10`), Hi-Hat (`C16`), and FM Drum (`C19`). |
| **`C12`, `C13` (`220pF`), `C14` (`22pF`)** | `220pF ×2`, `22pF ×1` (HF stability caps across `DA3A`/`DA3B`/`DA2C` feedback) | Class-II ceramics (`X7R`) add harmonic distortion in op-amp feedback loops and drift with voltage/temp. | Use **`0805` `50V` `5%` C0G/NP0** SMD MLCCs (JLCPCB Basic/abundant, zero distortion, `±30 ppm/°C`). |
| **`R1–R9` (`A100k`), `R10` (`B100k`)** | `R0904N-A100K/B100K-L-25KQ/LWS` (`9 mm` vertical) | `R0904N` is a `25 mm` knurled plastic-shaft pot; our `shared-module-standards.md` §6.2 standardizes on **Alpha `RV09AF-40` / `RD901F-40`** (`Potentiometer_Alps_RK09K_Single_Vertical`, `7.0 mm` shaft-centerline height, `(+2.50, -7.00 mm)` offset from Pad 1, `7.2 mm` panel drill, `11.0 mm` keepout). | Lock `A100k` (`×9`) and `B100k` (`×1`) in **Alpha `RV09AF-40` / `RD901F-40`** (`A100k` and `B100k` are the most widely stocked 9 mm vertical tapers at Tayda/Mouser/Thonk—no RC rescaling needed!). Verify exact `fp_circle` shaft offset (`(+7.5, +2.5)` in `RK09K` raw coords depending on rotation). |
| **`DA1`, `DA2` (`TL074`)** | `2× TL074` (`DIP-14`) | Classic `TL074` suffers phase reversal if driven near `-12V` and draws `1.4 mA/ch` typ (`2.5 mA/ch` max). | Upgrade to **`2× TL074H` (`SOIC-14`)** (`TL074HCDR`/`TL074HIDR`, matching all 4 **Voices**' single op-amp BOM line; `TL074` remains pin-compatible fallback). |

### 4.2 Candidate Circuit Improvements (Within the Preservation Envelope)

All candidate improvements preserve the exact topology and musical character of `EMIXDR1.sch` (inverting 5-ch main sum, pre-fader 4-ch Aux Send, parallel `1N4148` soft-clipping `DRIVE`, normalled `INSERT FX`, `-0.33×` dual-mono Line & Phones outputs):

1. **Upgrade `DA3` from `NJM4556AM` (`DMP-8`) to TI `OPA1688IDR` (`SOIC-8`)** *(or add thermal copper + dedicated `DMP-8` footprint if keeping `NJM4556AM`)*:
   - Eliminates the `300 mW` `DMP-8` thermal bottleneck (`1.08 W` max dissipation vs. `300 mW`), cuts idle draw by `~5.8 mA` per rail, protects against `TS`-plug shorts via internal thermal shutdown + `±75 mA` current limit, and fits standard `SOIC-8_3.9x4.9mm_P1.27mm`.
2. **Protect `PHONES OUT` (`XS5`) Against Accidental Mono TS Cable Shorts**:
   - Increasing `R38`/`R39` slightly from `10Ω` to **`22Ω` or `33Ω`** (`1206` `0.25W`) reduces peak short-circuit fault dissipation if a mono TS cable grounds `Ring` (`DA3A`), while still keeping output impedance well below `100Ω` (IEC 61938 headphone standard is `<= 120Ω`; note `33Ω` reduces level into `32Ω` headphones by `~3 dB`, whereas `10Ω` preserves stock loudness). Alternatively, keep `10Ω` (`0.25W`) and rely on **`OPA1688IDR`**'s built-in continuous short-circuit & thermal protection!
3. **Standardize Power Entry (`J_PWR`) & Decoupling (`shared-module-standards.md` §4)**:
   - Keyed shrouded `2×5` `J_PWR` on `B.Cu` with `-12V / RED STRIPE` silkscreen bar, `SS14`/`B5819W` Schottkys (`VD1`, `VD2`), `10Ω` `1206` series resistors (`R11`, `R12` — consider **`0.5 W` pulse-rated `1206`** given headphone peak currents), **`47µF / 35V`** SMD electrolytics (`C1`, `C2`), `100nF` entry ceramics (`C3`, `C4`), and `100nF` per-IC ceramics (`C5–C10`).
4. **Input ESD / Overvoltage Hardening (`XS1–XS4`, `XS7`, `XS9`)**:
   - `XS1–XS4` (`INPUT 1–4`) and `XS7` (`RETURN FX`) feed `100k` pots directly; `XS9` (`INSERT FX IN`) feeds `C11` (`1µF`) + `R30` (`100k`) into `DA2B.5`. `DA2B.5` sees `100k` series impedance on steady DC, though a fast `±15V` hot-plug transient passes through `C11` directly into `DA2B.5`! Adding a **`1k` series resistor + `BAT54S` dual-rail clamp** (or `1k` after `C11` before `DA2B.5`) protects `DA2B` against hot-plugged ±12V/ESD spikes on `INSERT FX IN` with `< 0.1 dB` loss.
5. **Standardized `RH-5001` Test Points (`B.Cu`, THT `DNP`)**:
   Following [`docs/standards/shared-module-standards.md`](../standards/shared-module-standards.md) §6.4 (`RH-5001`, `LCSC C5199801`, `TestPoint:TestPoint_Keystone_5000-5004_Miniature`), populate **`8×` low-impedance test loops** (avoiding high-Z summing nodes `MAIN_SUM` / `SEND_SUM` / `CLIP_NODE` / `POST_INS_AC` where a `10 MΩ / 15 pF` probe adds noise or shifts bias):
   - **Mandatory Power & Reference (`3×`)**: `TP_P12` (`+12V` post-filter), `TP_N12` (`-12V` post-filter), `TP_GND` (`GND` scope ground clip).
   - **Stock Reference Nodes (`2×`)**: `TP1` (`DRIVE_CCW` at `DA1A.1` clean mix out), `TP2` (`DRIVE_CW` at `DA1D.14` clipped overdrive out).
   - **Added Low-Z Signal Verification Nodes (`3×`)**:
     - `TP_SEND` (`SEND_INV2_OUT` at `DA1C.8` pre-`R29`, verifies pre-fader Aux Send summing & phase restoration).
     - `TP_INS` (`INSERT_FX_IN_NORM` at `DA2D.14`, verifies `DRIVE` crossfader buffer output).
     - `TP_POST` (`POST_INS_BUF` at `DA2B.7`, verifies post-insert AC-coupled buffer output & `0V` DC bias before `DA2C`/`DA3`).

---

## References (Primary Sources)

1. **Moritz Klein × Erica Synths `EMIXDR1.sch` (v1.0, 2025-10-07)**: `schematics/output-mixer-2.pdf` and [`schematics/output-mixer-2.md`](../../schematics/output-mixer-2.md).
2. **Erica Synths / Moritz Klein Build Manual**: `manuals/OUTPUT_MIXER2_MANUAL_v2.pdf` (pp. 1–58: BOM pp. 3–4, Labor Ch. 1–6 pp. 7–23, Assembly Appendix pp. 40–51, Troubleshooting pp. 55–58).
3. **Erica Synths Official Product Specs (`Output Mixer 2`, 12 HP, 35 mm, +25 mA / -20 mA)**: <https://www.ericasynths.lv> / Found Sound specification listing.
4. **Nisshinbo Micro Devices (JRC) `NJM4556A` Datasheet (`NJM4556A_E.pdf`)**: `DIP8` (`700 mW`), `DMP8` (`300 mW`, `5.0 × 6.8 mm`, `1.27 mm` pitch), `SSOP8` (`250 mW`), `T_j(max) = 125°C`, `I_CC = 9 mA` typ / `12 mA` max, `I_O = ±70 mA`; LCSC `C4366085` (`NJM4556AM-TE1`).
5. **Texas Instruments `OPA1688` Datasheet & `TL074H` Datasheet**: `OPA1688IDR` (`SOIC-8` JEDEC `3.9 × 4.9 mm`, `4.5–36 V`, `I_SC = ±75 mA`, `I_Q = 1.6 mA/ch`, `R_θJA = 116.1 °C/W`, `T_j(max) = 150°C`); `TL074H` (`I_Q = 0.94 mA/ch` typ vs. `TL074` `1.4 mA/ch` typ / `2.5 mA/ch` max).
6. **Analog Devices `AD8397` Datasheet**: Max supply `24 V` (`±12.0 V` dual supply limit).
7. **Wenzhou QingPu Electronics `WQP-PJ398SM` (`WQP518MA`) & `WQP-PJ366ST` (`WQP419GR`)**: Exploding Shed / Thonk / QingPu mechanical specs (`10.0 mm` effective standoff body height, `4.5 mm` M6×0.5 bushing, `~10.0 mm` `PJ366ST` width vs. `9.0 mm` `PJ398SM`, non-switching TRS pinout) & KiCad 10 `Connector_Audio.pretty/Jack_3.5mm_QingPu_WQP-PJ398SM_Vertical_CircularHoles.kicad_mod`.
8. **Song Huei `R0904N` & Taiwan Alpha `RV09AF-40` / Alps `RK09K` Footprints**: KiCad 10 `Potentiometer_THT.pretty/Potentiometer_Alps_RK09K_Single_Vertical.kicad_mod` and [`eurorack_mechanical_spec.md`](../../.agents/skills/eurorack-panel/references/eurorack_mechanical_spec.md).
9. **B5819W / SS14 Schottky Diode Datasheet**: `SOD-123` / `SMA` `40V` `1A` (`V_F <= 0.60 V` @ `1 A`, `~0.30–0.42 V` @ `20–200 mA`).
10. **Project Standards & Locked Voice Specs**: [`docs/standards/shared-module-standards.md`](../standards/shared-module-standards.md), [`docs/research/cross-voice-schematic-audit.md`](cross-voice-schematic-audit.md), [`docs/specs/kick-drum.md`](../specs/kick-drum.md), [`docs/specs/snare-drum.md`](../specs/snare-drum.md), [`docs/specs/hi-hat.md`](../specs/hi-hat.md), [`docs/specs/fm-drum.md`](../specs/fm-drum.md).

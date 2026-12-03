# Combined Unit — Architectural Design Spec

> **Status**: Locked *(Architectural — panel title and visual design intentionally `TBD`)*  
> **Terminology**: Follows [`GLOSSARY.md`](../../GLOSSARY.md) (**Voice**, **Mixer**, **Reference schematic**, **Standalone module**, **Combined unit**, **Design spec**) and [`docs/standards/shared-module-standards.md`](../standards/shared-module-standards.md).  
> **Wayfinder Ticket**: [Lock architectural design spec: Combined unit](https://github.com/domesticmouse/konstruct-8-modules/issues/13)  
> **Downstream Feasibility Prototype**: [Prototype Combined unit HP and panel layout feasibility](https://github.com/domesticmouse/konstruct-8-modules/issues/14)

---

## Summary & HP Target

The **Combined unit** is a unified all-analog 3U Eurorack percussion instrument integrating all four locked **Voices** ([Kick Drum](kick-drum.md), [Snare Drum](snare-drum.md), [Hi-Hat](hi-hat.md), [FM Drum](fm-drum.md)) and the **Mixer** ([Output Mixer 2](output-mixer-2.md)) onto a single monolithic 4-layer (`F.Cu` / `In1.Cu` / `In2.Cu` / `B.Cu`, upgraded from the initial 2-layer estimate during PCB layout) sandwich PCB behind a unified `54 HP` front panel. Whereas the five locked **Standalone modules** total **`56 HP`** (`10 + 10 + 8 + 16 + 12`) across `73` panel elements, reclaiming redundant inter-module side margins and consolidating duplicate power headers compresses the complete 5-module architecture into **`54 HP`** while retaining **all `73` panel elements** (`0` jacks dropped) in a full semi-modular patchbay—giving zero compromises to synthesis topology, knob size, feature parity, or external sidechain/insert patching.

- **Target Width**: **54 HP (`274.00 mm` × `128.50 mm` 3U panel; centered `270.0 mm` × `108.0 mm` single monolithic 4-layer sandwich PCB, `29,160 mm²`)**
- **Macro-Layout**: Dedicated right-hand **Mixer** bay (**`KICK | SNARE | HI-HAT | FM DRUM | MIXER`**) spanning `12` potentiometer columns at `~21–22 mm` average pitch (`>= 18 mm` standard), allocating `~193–198 mm` (`~38–39 HP`) across the four **Voices** and `~76–81 mm` (`~15–16 HP`) to the full `21`-element **Mixer** bay.
- **Panel Title & Visual Theme (`TBD`)**: Both the **Combined unit**'s front-panel title and overall visual/aesthetic identity are **intentionally `TBD`**. Although built directly on the Konstruct-8 **Voices** and **Mixer**, this **Combined unit** is conceived as a distinct instrument whose visual design will be brought in from another module during panel artwork.
- **Effort Scope**: Per [`Konstruct-8 Rebuild Map`](https://github.com/domesticmouse/konstruct-8-modules/issues/1), this effort delivers this architectural **Design spec** and the downstream `54 HP` panel/layout feasibility prototype ([Prototype Combined unit HP and panel layout feasibility](https://github.com/domesticmouse/konstruct-8-modules/issues/14)); full SKiDL implementation, PCB routing, silkscreen markup, and fabrication export for the **Combined unit** are deferred to a separate follow-on effort if pursued.

---

## Reference Schematic & Errata Resolution

The **Combined unit** inherits 100% of the resolved errata, circuit topologies, and analog-sensitive mitigations locked across all five constituent **Design specs**:

| Constituent Module | Standalone HP / Refs | Inherited Errata Resolutions & Analog Mitigations |
| --- | --- | --- |
| **Kick Drum** ([`docs/specs/kick-drum.md`](kick-drum.md)) | `10 HP` (`1× TL074H`) | Retains `C9` (`5.6nF` `0805` C0G); resolves `C8` (`220nF/470nF`) via `SWEEP` toggle (`SW1`, `2× 220nF` THT WIMA MKS2 film); strips 36 proto pads; dedicated parallel differentiator/diode-OR manual `TRIG` button (`SW2`); `+12V/100k` `ACC` normalling + `BAT54S` clamps; `BC848B` `D_TRIG` LED buffer. |
| **Snare Drum** ([`docs/specs/snare-drum.md`](snare-drum.md)) | `10 HP` (`2× TL074H`) | `VT2` avalanche noise uses SMD `BC848B` + parallel DNP `TO-92` `VT2_THT` (`C`=`NC`) + `R18A` (`10k`) / `RV_NOISE` (`50k` `B.Cu` SMD trimmer); `VD8` tapped from `TRIG_PULSE`; `SNAPPY CV` & `ACC` normalled `+12V` via `100k` + `BAT54S`; `U1B` op-amp Sallen-Key HPF replacing `VT7`; `U2B` `D_TRIG` LED driver; `C10` (`1µF` WIMA film) + `1206` C0G `33nF`. |
| **Hi-Hat** ([`docs/specs/hi-hat.md`](hi-hat.md)) | `8 HP` (`1× TL074H` + `CD40106BM`) | `R2` (`TUNE CV`) permanently `B10k`; production `EDUHHAT2.sch` BPF values (`C9`/`C11` `330pF`, `R26` `820k`, `R3` `B10k`); TI `CD40106BM` (`SOIC-14`) with `R11 = 51k` (`>= 3.23V` min `VDD` floor; `74HC14` prohibited); `1206` `50V` C0G `0.1µF` osc caps (`C1–C6`); `C16` (`1µF` WIMA film); `BC848B` `D_TRIG` current-sink LED; `DECAY CV` normalled `GND` + `BAT54S`. |
| **FM Drum** ([`docs/specs/fm-drum.md`](fm-drum.md)) | `16 HP` (`2× TL074H`) | `VT12` (and all NPNs) locked to explicit `B`-bin `BC848B`; `U2B`/`U2C` bipolar `±DECAY_ENV_BUF` VCA offset null with `100k` `B.Cu` trimmer (`R61`) replacing unipolar `2M`; `R22 = 3.3k`; all `6× 100nF` decoupling caps; `1%` VCO core resistors; `C19` (`1µF` WIMA film); `BC848B` `D_TRIG` current-sink LED; `ACC` `+12V/100k` + `BAT54S`. |
| **Output Mixer 2** ([`docs/specs/output-mixer-2.md`](output-mixer-2.md)) | `12 HP` (`2× TL074H` + `OPA1688IDR`) | Single-PCB consolidation; TI `OPA1688IDR` (`SOIC-8`, `C206212`) replacing `NJM4556AM` (`DMP-8` `300 mW` thermal/footprint trap); split `±12V_HP` branch; `U2A` driving `3 mm` `Tayda A-1076` bipolar `SIG` LED; `INSERT FX IN` `1k`/`BAT54S` clamped strictly to `±12V_MIX`; `C11` (`1µF` WIMA film) + `0805` C0G; `WQP-PJ366ST` `10.0 mm` TRS custom footprint; `DRIVE` (`B100k`). |

### Combined-Unit Architectural Reconciliation

| Architectural Conflict / Integration Issue | Root Cause Analysis | Locked Disposition |
| --- | --- | --- |
| **56 HP standalone sum vs. 54 HP envelope (`73` elements)** | Five locked standalone panels sum to `56 HP` (`10 + 10 + 8 + 16 + 12 = 282.8 mm`) with `10` separate side margins and `5×` `J_PWR` power-entry headers (and full-size `RD901F` knobs on the **Combined unit** **Mixer** instead of `12 HP` tall trimmers). | Use a **monolithic 4-layer `270.0 × 108.0 mm` PCB** (`F.Cu` / `In1.Cu` / `In2.Cu` / `B.Cu`), reclaim inter-module side margins and `4×` redundant `J_PWR` headers, and retain **all `73` panel elements**—fitting the full `21`-element **Mixer** in `~15–16 HP` with `5`-jack bottom rows at `14.0–15.0 mm` pitch (`>= 12.7 mm`). |
| **Single `10Ω` entry resistor overload** | Combined draw reaches `~173 mA / ~136 mA` peak (`32Ω` phones) and `~284 mA / ~229 mA` worst-case; a single `10Ω` resistor drops `~1.73 V` and burns up to `0.81 W`, inducing rail sag and cross-**Voice** ducking. | Use **1 shared `J_PWR` + `SS34` (`3A` `SMA`) Schottkys + `100µF / 35V` entry reservoirs** feeding **6 star-branched local `10Ω` + `47µF / 35V` RC filters** (`KICK`, `SNARE`, `HHAT`, `FM`, `MIX`, `HP`), keeping every **Voice** at `~±11.5V` with zero recalibration. |
| **`270 mm` 4-layer PCB stiffness & return-path crosstalk** | A `270 mm` span flexes under jack insertion without mid-span support; far-left `J_PWR` would drag `95–165 mA` headphone return currents under Snare's `46.5×` avalanche preamp. | Add **`2×` mid-span `10.5 mm` `M3` panel-to-PCB standoffs** plus **`6×` Doepfer `M3` rail slots**; place `J_PWR` **right-of-center** near the FM/**Mixer** boundary; route on a **4-layer stackup** (`F.Cu` / `In1.Cu` solid `GND` plane / `In2.Cu` star rails & buses / `B.Cu`) separating upper star power trunks from a **`GND`-guarded lower audio bus corridor**. |
| **`52×` standalone test-point PTH bloat** | Carrying all `52` `RH-5001` loops verbatim creates `52` `1.0 mm` PTH holes spanning `F.Cu`/`B.Cu` under dense controls. | Standardize on a curated **`33×` `B.Cu` `RH-5001` manifest** preserving entry, all `6` star rail branches, and every calibration/bring-up node while eliminating redundant duplicate test loops. |

---

## Circuit Improvements

All architectural integration choices preserve 100% of each **Voice**'s and the **Mixer**'s locked analog circuitry while guaranteeing clean power isolation, zero crosstalk, and full semi-modular patching:

1. **Shared `±12V` Power Entry & 6-Branch Star Rail Isolation**:
   - **Entry (`J_PWR`)**: Single shrouded, keyed `2×5` (`2.54 mm`) `B.Cu` IDC header placed **right-of-center near the FM Drum / Mixer boundary**, with mandatory `B.SilkS` **`-12V / RED STRIPE`** keepout strip (`0.8 mm` bar).
   - **Main Reverse-Polarity Protection & Bulk Entry**: Upgrade series Schottkys to **`SS34` (`3A`, `40V`, `SMA`)** (`VD_PWR_POS`, `VD_PWR_NEG`) feeding shared `PWR_PROT_POS` / `PWR_PROT_NEG` rails bypassed by **`100µF / 35V`** THT radial aluminum electrolytic bulk caps (`Tayda A-987`, `6.3 × 11 mm`, `2.5 mm` pitch) + `100nF` (`0603` X7R) ceramics (`V_F ≈ 0.28–0.35 V` across normal load).
   - **6 Star-Branched Local RC Filters**: Branch directly from `PWR_PROT_POS` / `PWR_PROT_NEG` to six isolated rail domains, each with local `10Ω` (`1206`) series resistors + `47µF / 35V` THT radial aluminum electrolytics (`Tayda A-6764`, `5 × 11 mm`, `2.0 mm` pitch) + `100nF` entry ceramics:
     1. **`±12V_KICK`** (`10Ω` `1206` `0.25W`) — Kick Drum (`U_K1`)
     2. **`±12V_SNARE`** (`10Ω` `1206` `0.25W`) — Snare Drum (`U_S1`, `U_S2`, `VT2` avalanche)
     3. **`±12V_HHAT`** (`10Ω` `1206` `0.25W`) — Hi-Hat (`U_H1`, `DD1` `CD40106BM`)
     4. **`±12V_FM`** (`10Ω` `1206` `0.25W`) — FM Drum (`U_F1`, `U_F2`)
     5. **`±12V_MIX`** (`10Ω` `1206` **`0.5W` surge-rated**) — **Mixer** (`U_M1`, `U_M2`, `VD_INS` clamp)
     6. **`±12V_HP`** (`10Ω` `1206` **`0.5W` surge-rated**) — **Mixer** Headphone Driver (`U_M3` `OPA1688IDR`)
   - **Why Star RC Filtering**: Keeps every **Voice**'s internal rails at the exact **`~±11.5V`** standalone operating point (requiring zero recalibration of Snare `VT2`, Hi-Hat `R11` `>= 3.23V` floor, or `2.98V` comparators) while isolating `OPA1688IDR` sub-bass current spikes and `CD40106BM` digital switching noise from adjacent analog stages.
2. **Strict Per-Section Op-Amp Domain Isolation (`8× TL074H`)**:
   - Retain all **`8× TL074H` (`SOIC-14`)** (`1` Kick, `2` Snare, `1` Hi-Hat, `2` FM Drum, `2` **Mixer**; standard `TL074` pin-compatible fallback) strictly within their own section's `±12V_<SECTION>` domain with local `100nF` pins-4/11 decoupling. Zero op-amp channels are shared across **Voice** boundaries.
3. **Full Semi-Modular Patchbay (`4×` Non-Breaking `Voice OUT` + `4×` Normalled `Mixer IN 1–4`)**:
   - Each **Voice**'s pre-jack op-amp output (`DIST_OUT` on Kick, `SNARE_MIX_OUT` on Snare, `HP_OUT` on Hi-Hat, `VCA_OUT` on FM Drum) splits into **two independent `1k`-isolated paths**:
     1. **Non-Breaking `OUT` Jack**: `R_out` (`1k`) → `XS_OUT.T` (`TN = NC`), providing a protected direct **Voice** output that never disconnects the internal **Mixer** when patched (even shorting `OUT` to `GND` cannot pull down the op-amp or internal **Mixer** bus).
     2. **Normalled `Mixer IN 1–4` Feed**: Dedicated `1k` (`0603`) isolation resistor (`R_NORM1–R_NORM4`) → corresponding **Mixer** `XS_IN.TN` (`IN 1–4`, feeding `LVL N` `A100k` || `SEND N` `A100k` = `50k` nominal load → `-0.17 dB`, or `25k` worst-case load when both `LVL` and `SEND` sit at full CW with `M_R14–17` `100k` || `M_R18–21` `100k` → `25k / 26k = -0.34 dB` worst-case attenuation; `0V` DC resting level after FM `R61` nulling).
   - **Supported Semi-Modular Workflows**:
     - **Unpatched**: All four **Voices** normal cleanly into **Mixer** `IN 1–4` (`LVL 1–4` and pre-fader `SEND 1–4`).
     - **Sidechain / Envelope-Follower Tap**: Patching `KICK OUT` → Envelope Follower taps Kick as a free mult while Kick remains active in `IN 1`.
     - **Per-Voice External Ducking / FX Insert**: Patching `KICK OUT` → external ducking VCA / FX → **`MIXER IN 1`** breaks Kick's dry normal at `IN 1.TN` without glitching `KICK OUT`, replacing dry Kick directly on `LVL 1` / `SEND 1` (leaving `RETURN FX` free for global Aux FX).
     - **External Audio Injection**: Patching any external Eurorack source into `IN 1–4` replaces that **Voice** cleanly inside the **Mixer**.
4. **Independent `TRIG` & Left-to-Right Cascaded `ACC` Normalling**:
   - **`TRIG`**: Retain **`4×` independent `TRIG` jacks** (`TN` normalled to `GND`), plus each **Voice**'s dedicated Tayda `A-4812` manual `TRIG` push-button (parallel differentiator + diode-OR) and buffered `3 mm` `D_TRIG` LED.
   - **`ACC` Cascade**: Wire the `4×` `ACC` jacks (`WQP-PJ398SM`) in a **left-to-right passive normalled chain**:
     - `KICK ACC.TN` ← **`+12V_KICK` via `100k`** (preserves `unpatched = full/accented punch` across all four **Voices**)
     - `SNARE ACC.TN` ← `KICK ACC.T`
     - `HI-HAT ACC.TN` ← `SNARE ACC.T`
     - `FM ACC.TN` ← `HI-HAT ACC.T`
     - Each **Voice** retains its own local `1k` series resistor + `BAT54S` dual-rail clamp (`+12V_<VOICE>` / `GND`) between its `ACC.T` node and its PNP accent shunt (`BC858B`).
   - **Electrical Verification**: Combined PNP accent base current across all four **Voices** at `0V` accent is `< 6 µA` (`< 6 mV` drop across a `1k` external trigger source), requiring zero active distribution buffers. Patching a single accent gate into `KICK ACC` drives the entire kit; patching any downstream `ACC` jack breaks the cascade cleanly for independent per-**Voice** accent dynamics.
5. **100% Output Mixer 2 Feature Parity**:
   - Retains `IN 1–4`, `LVL 1–4`, pre-fader `SEND 1–4`, `RETURN` pot + `RETURN`/`SEND` jacks (`+1×` pre-fader send), parallel `1N4148W` `DRIVE` crossfader (`B100k`), normalled `INS OUT` / `INS IN` (`1.59 Hz` `C11` film + `1k`/`BAT54S` clamped strictly to `±12V_MIX`), `U_M2A` → `1k` → `3 mm` `Tayda A-1076` bipolar `SIG` LED, `-0.33×` dual-mono `LINE` TRS (`470Ω`), and `-0.33×` dual-mono `PHONES` TRS (`OPA1688IDR` + `10Ω 0.5W`).
6. **4-Layer Signal Integrity, Grounding & Cross-Board Bus Routing**:
   - **Right-of-Center `J_PWR` Placement**: Keeps `95–165 mA` `±12V_HP` `OPA1688IDR` return loops `< 30 mm` and completely clear of Kick/Snare/Hi-Hat ground planes.
   - **Continuous Stitched `GND` Planes (`In1.Cu` + Outer Pours) & Zone Isolation**: Solid `In1.Cu` `GND` reference plane stitched to `F.Cu` / `B.Cu` `GND` copper pours with dense stitching vias (no split-ground moat slots that create loop antennas), combined with strict physical component zoning so Snare's `46.5×` avalanche preamp (`VT2`/`U_S1A`) sits well clear of Hi-Hat's `CD40106BM` and `OPA1688IDR` high-di/dt loops.
   - **Dedicated `GND`-Guarded Lower Audio Bus Corridor**: Route the `4×` `Voice_out (via 1k) → Mixer IN 1–4.TN` internal normalled audio lines along a quiet lower-board routing corridor flanked by stitched `GND` guard pours, physically separated from the upper `±12V` star power distribution trunk (`In2.Cu`) and Hi-Hat's CMOS oscillator cluster.
   - **Short Bottom-Bay `ACC` Links**: Route the `3×` cascaded `ACC.T → ACC.TN` hops directly along the bottom jack row.

---

## Component & SMD Strategy

All active/passive SMD parts populate **`B.Cu` (single-sided JLCPCB SMD PCBA)** on a monolithic `270.0 × 108.0 mm` 4-layer (`F.Cu` / `In1.Cu` / `In2.Cu` / `B.Cu`) PCB (`F.Cu` THT panel controls + `2×` mid-span `M3` standoffs), with all THT parts marked **`DNP` / excluded from the SMD CPL**:

- **Active Semiconductors (`B.Cu`, JLCPCB SMD PCBA)**:
  - **Op-Amps (`8×`)**: `8×` TI **`TL074H`** (`SOIC-14`, `TL074HCDR` / `TL074HIDR`; standard `TL074` pin-compatible fallback), isolated strictly per section (`1` Kick, `2` Snare, `1` Hi-Hat, `2` FM Drum, `2` **Mixer**).
  - **Headphone Driver (`1×`)**: `1×` TI **`OPA1688IDR`** (`SOIC-8` JEDEC `3.9 × 4.9 mm`, LCSC `C206212`).
  - **Hex Schmitt Inverter (`1×`)**: `1×` TI **`CD40106BM`** (`SOIC-14`, `74HC14` strictly prohibited).
  - **Transistors**: Explicit `B`-bin **`BC848B`** (`SOT-23`) for all NPNs (including FM `VT12` and Snare `VT2` + parallel DNP `TO-92` `S_VT2_THT` fallback, KEC `BC548B` Tayda `A-141` — **must be called out in the build notes** [leave unstuffed by default; test SMD `S_VT2` at `TP_S_NOISE` first, and only remove `S_VT2` and install `S_VT2_THT` if the SMD batch fails breakdown] and **included on the THT purchase list** as cheap `$0.04` bench-fallback insurance) and explicit `B`-bin **`BC858B`** (`SOT-23`) for all PNPs.
  - **Diodes**: **`SS34` (`3A`, `SMA`)** (`2×` main `J_PWR` reverse-polarity Schottkys), **`BAT54S` (`SOT-23`)** (per-**Voice** `ACC` and CV clamps + **Mixer** `INSERT FX IN` bipolar `±12V_MIX` clamp), **`1N4148W` (`SOD-323`)** (clippers, differentiators, envelope/OR diodes).
- **Capacitors (`B.Cu` SMD + `20×` `B.Cu` THT `DNP`)**:
  - **Shared Entry Bulk Reservoirs (`2×`)**: **`100µF / 35V`** THT radial aluminum electrolytic (`B.Cu`, Tayda `A-987`, `6.3 × 11 mm`, `2.5 mm` pitch) on `PWR_PROT_POS` / `PWR_PROT_NEG`.
  - **Per-Branch Rail Reservoirs (`12×`)**: **`47µF / 35V`** THT radial aluminum electrolytic (`B.Cu`, Tayda `A-6764`, `5 × 11 mm`, `2.0 mm` pitch) across all `6` star rail domains (`KICK`, `SNARE`, `HHAT`, `FM`, `MIX`, `HP`).
  - **Audio / Resonator / Filter / Differentiator (`<= 33 nF`)**: `0805` (`<= 15 nF`) and `1206` (`33 nF`, Snare tank/VCA) **`50V` `5%` C0G/NP0** SMD MLCCs, plus **`1206` `50V` `5%` C0G/NP0** for Hi-Hat `C1–C6` (`0.1µF`).
  - **DC-Only `470nF` Envelopes (`4×`)**: `1206` `50V` X7R (Snare `C14`/`C18`, Hi-Hat `C22`, FM `C3`).
  - **THT `5.0 mm` Box Film (`6×`, `B.Cu`, `DNP`)**: **`WIMA MKS2`** `2× 220nF` (`63V 5%`, Tayda `A-934`, Kick `C8A`/`C8B`) and `4× 1µF` (`63V 5%`, `MKS2C041001F00JSSD`, Tayda `A-933` / alt `A-3290`, Snare `C10`, Hi-Hat `C16`, FM `C19`, **Mixer** `C11`).
  - **Decoupling & LED Stretchers**: `0603` `100nF 50V X7R` entry & per-IC pins; `0805` `330nF`/`1µF` X7R for LED stretchers.
- **Resistors & Trimmers (`B.Cu` SMD)**:
  - **General & `1%` VCO Cores**: `0603` `1%` thick-film SMD (JLCPCB Basic preferred; includes the `4× 1k` internal normal-path isolation resistors feeding `Mixer IN 1–4.TN`).
  - **Star Rail Filters (`12×`)**: `8×` `1206` `10Ω` `0.25W` (`KICK`, `SNARE`, `HHAT`, `FM`) + `4×` `1206` `10Ω` **`0.5W` surge-rated** (`MIX`, `HP`).
  - **Headphone Output Isolation (`2×`)**: `1206` `10Ω` **`0.5W` surge-rated** (`PHONES OUT` Tip/Ring, `M_R38`/`M_R39`, LCSC `C874067`, unified with `MIX`/`HP` rail filters).
  - **Calibration Trimmers (`2×`, `B.Cu` `3×3 mm` SMD)**: `50k` (`RV_NOISE`, Snare avalanche preamp, `CW` = higher gain) and `100k` (`R61`, FM Drum bipolar VCA DC-offset null).
- **Panel Hardware (`F.Cu`, THT — all marked `DNP` in JLCPCB CPL)**:
  - **Potentiometers (`32×`)**: `pot_9mm` (Alpha `RD901F-40-15R1-*`, M7×0.75 metal bushing, `10.0 mm` body height, `15 mm` round shaft, `Eurorack_Custom:Potentiometer_Alpha_RD901F-40-00D_Single_Vertical_CircularHoles_MP` with `MP` grounded to `GND`, `7.2 mm` PTH GND drill, `11.0 mm` keepout) preserving every stock taper via Tayda SKUs: `13× A100k` (`A-1855`), `6× B100k` (`A-1848`), `4× B250k` (`A-1843`), `3× B10k` (`A-1847` non-detented), `2× B1M` (`A-1882`), `1× B50k` (`A-1858`), `1× B5k` (`A-1859`), `1× B1k` (`A-1841`), `1× A500k` (`A-1661`).
  - **Toggle Switches (`3×`)**: Dailywell `2MS1` / Tayda `A-6087` `10-48` SPDT `ON-ON` (`5.2 mm` PTH GND drill, `8.2 mm` keepout — Kick `K_SW1` `SWEEP` at `rot = 0°`: bat **UP = `LONG`**, **DOWN = `SHORT`**; FM `F_SW1` `FM` & `F_SW2` `SHAPE` at **`rot = 180°`** preserving `EDUFMD2.sch` pinout: bat **UP = `ON` / `SINE`**, **DOWN = `OFF` / `PULSE`**).
  - **Manual `TRIG` Push-Buttons (`4×`)**: Tayda `A-4812` (`TS-1112F`, `12×12×7.3 mm`, `SW_PUSH-12mm`) + snap-on Red Round Tactile Cap (`Tayda A-4819`; series datasheet `A-4814.pdf`: `Ø11.5 mm` upper OD / `Ø12.8 mm` captive retention flange / `7.6 mm` height; `12.0 mm` NPTH panel cutout).
  - **Indicator LEDs (`5×`)**: `4×` `3 mm` unipolar diffused THT (`D_TRIG`, Tayda `A-261`) + `1×` `3 mm` `Tayda A-1076` bipolar Red/Green (`D_SIG`) (`3.2 mm` NPTH drill, `4.0 mm` keepout). **No bezel**: all 5 LEDs are PCB-mounted proud through `3.2 mm` NPTH faceplate holes sized for the `Ø3.0 mm` LED body, restrained from behind by each LED's rear body flange (dry-fit panel before soldering leads).
  - **Mono Switched Jacks (`27×`)**: QingPu `WQP-WQP518MA` (`WQP-PJ398SM`, Tayda `A-7896` + nut `A-7899`/`A-7900`, `6.2 mm` PTH GND drill, `9.5 mm` keepout, `(0.00, +6.48 mm)` bushing offset — `19` across the four **Voices** + `8` on the **Mixer**).
  - **Stereo TRS Non-Switching Jacks (`2×`)**: QingPu `WQP-WQP419GR` (`WQP-PJ366ST`, Tayda `A-7897` + nut `A-7899`/`A-7900`, `Eurorack_Custom:Jack_3.5mm_QingPu_WQP-PJ366ST_Vertical`, `10.0 mm` body width, `6.2 mm` drill, `(0.00, +6.48 mm)` bushing offset).
  - **Mid-Span Mechanical Standoffs (`2×`)**: `10.5 mm` `M3` female-female brass/steel standoffs (panel-to-PCB structural stiffening across the `270.0 mm` span; mounting pattern finalized in [#14](https://github.com/domesticmouse/konstruct-8-modules/issues/14)).
- **Curated Test Points (`33×` `B.Cu`, THT `RH-5001` `LCSC C5199801`, `DNP` — optional, not stocked at Tayda)**:
  - **Power Entry & Distributed Ground (`4×`)**: `TP_P12_RAW` (`PWR_PROT_POS`), `TP_N12_RAW` (`PWR_PROT_NEG`), `TP_GND_L` (Kick/Snare ground clip), `TP_GND_R` (FM/**Mixer** ground clip).
  - **Per-Branch Filtered Rails (`12×`)**: `TP_P12_KICK` / `TP_N12_KICK`, `TP_P12_SNARE` / `TP_N12_SNARE`, `TP_P12_HHAT` / `TP_N12_HHAT`, `TP_P12_FM` / `TP_N12_FM`, `TP_P12_MIX` / `TP_N12_MIX`, `TP_P12_HP` / `TP_N12_HP` (verifies every `10Ω` branch resistor directly).
  - **Essential Signal & Calibration Nodes (`17×`, high-Z summing/avalanche nodes left probe-free)**:
    - **Kick (`3×`)**: `TP_K_TRIG` (`TRIG_PULSE`), `TP_K_RES` (`RES_OUT`), `TP_K_OUT` (`DIST_OUT` pre-`1k`)
    - **Snare (`3×`)**: `TP_S_TRIG` (`TRIG_PULSE`), `TP_S_NOISE` (`NOISE_AMP_OUT`, calibration node for `RV_NOISE`), `TP_S_HPF` (`HPF_OUT`)
    - **Hi-Hat (`3×`)**: `TP_H_TRIG` (`TRIG_PULSE`), `TP_H_VDD` (`DD1_VDD`, verifies `>= 3.2V` floor), `TP_H_OUT` (`HP_OUT` pre-`1k`)
    - **FM Drum (`4×`)**: `TP_F_TRIG` (`TRIG_ACC_PULSE`), `TP_F_VCO1` (`VCO1_TRI`), `TP_F_ENV` (`+DECAY_ENV_BUF`), `TP_F_VCA` (`VCA_OUT` pre-`1k`, calibration node for `R61` `0V` null)
    - **Mixer (`4×`)**: `TP_M_DRY` (`DRIVE_CCW`), `TP_M_DRV` (`DRIVE_CW`), `TP_M_SEND` (`SEND_INV2_OUT`), `TP_M_POST` (`POST_INS_BUF`)

---

## Control Surface & I/O

### Combined Panel Manifest (73 Elements)

| Section | Pots (`32`) | Toggles (`3`) | Buttons (`4`) | LEDs (`5`) | Jacks (`29`: `27` Mono + `2` TRS) | Normalling & Section Function |
| --- | --- | --- | --- | --- | --- | --- |
| **Kick Drum** (`14`) | `PITCH` (`B250k`), `DECAY` (`B1M`), `TUNE DEPTH` (`B10k`), `TUNE DECAY` (`B100k`), `TONE` (`B50k`), `DISTORTION` (`A100k`), `PITCH CV` (`B100k`) | `SWEEP` (UP: `LONG` / DOWN: `SHORT`) | `TRIG` (`A-4812` + `A-4819`) | `D_TRIG` (`3 mm`) | `TRIG`, `ACC`, `PITCH CV`, `OUT` (`4×` mono) | `TRIG`/`PITCH CV` `TN=GND`; **`ACC` `TN=+12V/100k`** (cascade head); **`OUT` `TN=NC`** (non-breaking direct out; op-amp output also normals via `1k` to **Mixer** `IN 1`) |
| **Snare Drum** (`12`) | `TUNE` (`B1k`), `DECAY` (`B250k`), `ATTACK` (`B5k`), `SNAPPY` (`A100k`), `TUNE CV` (`B100k`) | — | `TRIG` (`A-4812` + `A-4819`) | `D_TRIG` (`3 mm`) | `TUNE CV`, `SNAPPY CV`, `TRIG`, `ACC`, `OUT` (`5×` mono) | `TRIG`/`TUNE CV` `TN=GND`; `SNAPPY CV` `TN=+12V/100k`; **`ACC` `TN ← KICK ACC.T`**; **`OUT` `TN=NC`** (non-breaking; also normals via `1k` to **Mixer** `IN 2`) |
| **Hi-Hat** (`11`) | `TUNE` (`B100k`), `DECAY` (`B250k`), `TONE` (`B10k`), `TUNE CV` (`B10k`) | — | `TRIG` (`A-4812` + `A-4819`) | `D_TRIG` (`3 mm`) | `TUNE CV`, `DECAY CV`, `TRIG`, `ACC`, `OUT` (`5×` mono) | `TRIG`/`TUNE CV`/`DECAY CV` `TN=GND`; **`ACC` `TN ← SNARE ACC.T`**; **`OUT` `TN=NC`** (non-breaking; also normals via `1k` to **Mixer** `IN 3`) |
| **FM Drum** (`15`) | `TUNE 1` (`A100k`), `TUNE 2` (`A100k`), `TUNE DEPTH` (`B1M`), `TUNE DECAY` (`B250k`), `TUNE CV` (`B100k`), `DECAY` (`A500k`) | `FM` (UP: `ON` / DOWN: `OFF`), `SHAPE` (UP: `SINE` / DOWN: `PULSE`) | `TRIG` (`A-4812` + `A-4819`) | `D_TRIG` (`3 mm`) | `TUNE CV`, `DECAY CV`, `TRIG`, `ACC`, `OUT` (`5×` mono) | `TRIG`/`TUNE CV`/`DECAY CV` `TN=GND`; **`ACC` `TN ← HI-HAT ACC.T`**; **`OUT` `TN=NC`** (non-breaking; also normals via `1k` to **Mixer** `IN 4`) |
| **Mixer** (`21`) | `LVL 1–4` (`4× A100k`), `SEND 1–4` (`4× A100k`), `RETURN` (`A100k`), `DRIVE` (`B100k`) | — | — | `D_SIG` (`A-1076`) | `IN 1–4`, `RETURN`, `SEND`, `INS OUT`, `INS IN` (`8×` mono); `LINE`, `PHONES` (`2×` TRS) | **`IN 1–4` `TN ←` Voices `1–4` (via `1k`, breaks on plug insertion)**; `RETURN` `TN=GND`; `INS IN` `TN=U_M2D.14` (`±12V_MIX` clamp); `LINE`/`PHONES` dual-mono TRS |

### 54 HP Panel Macro-Layout & Mounting (`274.00 mm` × `128.50 mm`)

- **Vertical Architecture**: Preserves the `108.00 mm` centered PCB (`10.25 mm` top/bottom rail margins) and 5-row vertical ergonomics across all five bays (`~21–22 mm` row pitch), keeping all patch jacks in the bottom rows so cables drape downward clear of knobs.
- **Horizontal Zoning (`~21–22 mm` pot column pitch across `12` columns)**:
  - **Left-to-Right Order**: `KICK` (`~2–3` cols) | `SNARE` (`2` cols) | `HI-HAT` (`2` cols) | `FM DRUM` (`2` cols + center-staggered toggles) | `MIXER` (`4` pot cols + full `2 × 5`-jack bottom bay: Row 4 `IN 1–4 | RETURN`, Row 5 `SEND | INS OUT | INS IN | LINE | PHONES` at `14.0–15.0 mm` pitch `>= 12.7 mm`).
  - Exact XY grid, jack pitch (`>= 12.7 mm` across `WQP-PJ398SM` and `10.0 mm` `WQP-PJ366ST` TRS bodies), `12.0 mm` `A-4812` / `A-4819` tactile-cap clearances, and standoff coordinates are validated in [Prototype Combined unit HP and panel layout feasibility](https://github.com/domesticmouse/konstruct-8-modules/issues/14).
- **Rail Mounting & Standoffs**:
  - **`6×` Doepfer A-100 `M3` Mounting Slots** (`5.50 × 3.20 mm` NPTH at `Y = 3.00 mm` and `Y = 125.50 mm`): left, center (aligned on the `5.08 mm` HP rail grid), and right.
  - **`2×` Mid-Span `10.5 mm` `M3` Standoffs**: Coupling panel to main PCB near the 1/3 and 2/3 span points to eliminate flex during jack patching.

### Panel Identity, Artwork & Mandatory Markings

- **Panel Title & Aesthetic Identity (`TBD`)**: Front-panel title and overall visual design/colorway/finish are intentionally left **`TBD`** for future design transfer from another module.
- **Functional Section Headers & Normalling Legends**: Preserve five clear section groupings (`KICK`, `SNARE`, `HI-HAT`, `FM DRUM`, `MIXER`) and subtle front-panel silkscreen normalling cues:
  - **`IN 1–4` Source-Normalling Legends**: Subtle labels on **Mixer** `IN 1–4` (`KICK ➔ IN 1`, `SNARE ➔ IN 2`, `HHAT ➔ IN 3`, `FM ➔ IN 4`) indicating the dry internal feed that breaks on plug insertion (while each **Voice**'s `OUT` jack remains a non-breaking direct output).
  - **`ACC ➔` Cascade Arrows**: Arrows between `KICK ACC` → `SNARE ACC` → `HI-HAT ACC` → `FM ACC` indicating left-to-right normalling.
- **Fabrication Pipeline & Mandatory `B.SilkS` Markings**:
  - Generated via `eurorack-panel --blank-front --spec-md` + custom 1:1 mm `panel_art/` Plain SVGs (`front_silkscreen.svg` → `F.SilkS`, `front_soldermask.svg` → `F.Mask`) on `1.6 mm` FR4 with solid grounded `F.Cu`/`B.Cu` `GND` shield planes (surface finish/colorway finalized with the `TBD` visual theme; `shared-module-standards.md` §8 Matte Black / White / ENIG baseline unless overridden).
  - **Mandatory `B.SilkS` markings on BOTH mainboard and front panel**:
    - `5.0 × 5.0 mm` solid white JLCPCB QR square (with copper/via/track keepout beneath).
    - `github.com/domesticmouse/konstruct-8-modules` (plus `-12V / RED STRIPE` bar beside `J_PWR` on mainboard `B.SilkS`, and mirrored `<TBD Title>`, rev, and `54 HP` on panel `B.SilkS`).

---

## Power & Rail Estimates

### Per-Section & Combined Rail Budget

| Section / Scenario | `+12V` Idle | `-12V` Idle | `+12V` Active / Peak | `-12V` Active / Peak | `+12V` Worst-Case | `-12V` Worst-Case |
| --- | --- | --- | --- | --- | --- | --- |
| **Kick Drum** (`±12V_KICK`) | `~6 mA` | `~5 mA` | `~15 mA` | `~8 mA` | `25 mA` | `12 mA` |
| **Snare Drum** (`±12V_SNARE`) | `~9 mA` | `~8 mA` | `~18 mA` | `~11 mA` | `28 mA` | `16 mA` |
| **Hi-Hat** (`±12V_HHAT`) | `~8 mA` | `~5 mA` | `~19 mA` | `~8 mA` | `28 mA` | `14 mA` |
| **FM Drum** (`±12V_FM`) | `~11 mA` | `~10 mA` | `~26 mA` | `~14 mA` | `38 mA` | `22 mA` |
| **Mixer** (`±12V_MIX` + `±12V_HP`) | `~11 mA` | `~11 mA` | `~18 mA` *(Line)* / `~95 mA` *(`32Ω` Phones pk)* | `~18 mA` *(Line)* / `~95 mA` *(`32Ω` Phones pk)* | `165 mA` pk | `165 mA` pk |
| **Combined Total (Active Line + 4 Trigs)** | **`~45 mA`** | **`~39 mA`** | **`~96 mA`** | **`~59 mA`** | — | — |
| **Combined Total (`32Ω` Phones Peak + 4 Trigs)** | **`~45 mA`** | **`~39 mA`** | **`~173 mA` pk** (`~115 mA` RMS) | **`~136 mA` pk** (`~95 mA` RMS) | **`~284 mA` pk** | **`~229 mA` pk** |

### Rail Drop & Thermal Margin Check

- **Main Entry (`SS34` `3A` `SMA`)**: At `~173 mA` peak (`~115 mA` RMS), `SS34` drops `~0.32 V` (`P_diss ≈ 37 mW` RMS; `< 290 mA` worst-case vs. `3.0 A` continuous rating).
- **Per-Branch `10Ω` RC Drops**: Each **Voice** sees only its own `~6–26 mA` current across its local `10Ω` filter (`0.06–0.26 V` drop → internal **Voice** rails sit at **`~±11.42 V` to `±11.62 V`**, matching standalone specs within `~0.1 V`). Only `±12V_HP` (`10Ω` `0.5W` surge-rated) absorbs headphone pulse sags, completely decoupling them from all four **Voices** and `±12V_MIX`.

---

## Verification Criteria

### Phase 1 — In-Map Feasibility Prototype ([Issue #14](https://github.com/domesticmouse/konstruct-8-modules/issues/14))

1. **54 HP Envelope Fit**: Confirm all **`73` panel elements** (`32` pots, `3` toggles, `4` buttons, `5` LEDs, `27` mono jacks, `2` TRS jacks) fit cleanly inside `274.00 mm × 128.50 mm` (`~270.0 mm × 108.0 mm` PCB) with `>= 18.0 mm` pot column pitch, `>= 12.7 mm` jack pitch across the `2 × 5`-jack **Mixer** bottom bay (explicitly clearing `10.0 mm` `WQP-PJ366ST` TRS bodies and `12.0 mm` `A-4812` / `A-4819` tactile cap cutouts), and `10.25 mm` top/bottom rail margins.
2. **Mounting & Standoff Clearances**: Confirm `6×` Doepfer A-100 `M3` rail slots (`5.08 mm` HP grid) and `2×` mid-span `10.5 mm` `M3` panel-to-PCB standoffs clear all `F.Cu` panel hardware and `B.Cu` keepout zones.
3. **Internal `B.Cu` Zone Budget**: Confirm space on `B.Cu` for right-of-center `J_PWR` + `-12V / RED STRIPE` strip, `SS34` + `100µF/35V` entry caps, `6×` star RC filter banks, `6×` THT WIMA box films, DNP `VT2_THT`, `2×` SMD trimmers (`RV_NOISE`, `R61`), `33×` `RH-5001` test points clear of `F.Cu` controls, lower `GND`-guarded audio bus corridor, `5.0 × 5.0 mm` QR square, and GitHub URL.

### Phase 2 — Future Implementation & Bring-Up Criteria (Follow-On Build Effort)

1. **Automated SKiDL / KiCad 10 Gates**: `ERC()` `0` errors; `.kicad_sch` (`flatness=0.0, auto_stub=True`, `.stub = True` on all negative rails) `kicad-cli sch erc` `0` errors; `kicad-cli pcb drc --severity-all --refill-zones` `0` errors / `0` unconnected; `analyze_pcb.py` & `analyze_gerbers.py` clean; `silk_annotator.py --inspect` `0` overlaps; all THT/test-point parts excluded from SMD CPL; panel DRC `0` errors; `ruff check` & `ruff format --check` clean.
2. **Star Rail & Crosstalk Verification**: Probe `TP_P12_*` / `TP_N12_*` across all `6` star branches while driving `32Ω` headphones at full `DRIVE` kick peaks; confirm `±12V_HP` transients do not droop or inject audible bleed into Snare (`TP_S_NOISE` / `TP_S_HPF`), Hi-Hat, or `LINE OUT`.
3. **Semi-Modular Normalling & Calibration Bring-Up**:
   - Confirm unpatched **Voices** `1–4` sum cleanly into **Mixer** `IN 1–4` (`LVL 1–4` and `SEND 1–4`).
   - Confirm patching `Voice OUT` (including deliberately shorting `OUT` to `GND`) leaves that **Voice** active and unaffected at **Mixer** `IN 1–4`.
   - Confirm plugging into **Mixer** `IN 1–4` cleanly breaks the internal dry normal without glitching `Voice OUT`, and verify a full `KICK OUT → external ducking VCA / FX → MIXER IN 1` round-trip while an envelope follower sidechains off `KICK OUT`.
   - Confirm `ACC` cascade: unpatched gives full accented punch across all four **Voices**, patching `KICK ACC` drives all four **Voices** in lockstep, and patching any downstream `ACC` jack overrides only that **Voice** and downstream chain.
   - Calibrate Snare `RV_NOISE` at `TP_S_NOISE` (verify `VT2` avalanche breakdown), verify Hi-Hat `TP_H_VDD >= 3.2V` across `TUNE` + `+5V` `TUNE CV`, calibrate FM Drum `R61` at `TP_F_VCA` for `0V` DC resting baseline, and verify `~±11.5V` rails, `DRIVE`, `INSERT FX` bipolar `±12V_MIX` clamping, and `PHONES` `OPA1688IDR` short protection.

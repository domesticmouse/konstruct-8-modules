# Cross-Voice Schematic Audit: Moritz Klein × Erica Synths EDU DIY Konstruct-8

> **Scope**: Primary-source engineering audit of all four **Reference schematics** (`EDUKICK2.sch`, `EDUSNAR2.sch`, `EDUHHAT2.sch`, `EDUFMD2.sch`), their extracted netlists/descriptions in `schematics/`, and the four published build manuals in `manuals/`.
> **Terminology**: Follows [`GLOSSARY.md`](../../GLOSSARY.md) (**Voice**, **Reference schematic**, **Standalone module**, **Combined unit**, **Design spec**).

---

## Executive Summary

Across all four **Voices** (Kick Drum, Snare Drum, Hi-Hat, FM Drum), Moritz Klein and Erica Synths share a highly modular analog architecture built from `TL072`/`TL074` JFET op-amps, `BC548`/`BC558` BJTs, `1N4148` diodes, and an identical `±12V` power-entry topology. However, the **Reference schematics** exhibit **meaningful cross-Voice inconsistencies, manual-vs-schematic BOM discrepancies, undocumented errata, and high-risk SMD conversion points**—most notably Snare `VT2` reverse-breakdown avalanche noise, FM Drum `VT12` (`!! MUST BE BC548B !!`) + `R61` (`2M`) VCA DC-offset calibration workaround, Hi-Hat `CD40106BE` variable-`VDD` supply modulation (`~2.7V` lower clamp), and film capacitors in audio/timing/filter paths.

---

## 1. Shared Circuit Blocks Across the 4 Voices

### 1.1 Power Entry, Polarity Protection & Decoupling

All four **Voices** implement an identical **Series-Schottky + `10Ω` RC Filter + Local `0.1µF` Decoupling** network fed from a 10-pin (`2×5`) keyed Eurorack IDC header (`XP1`: pins `1–2` = `-12V`, `3–8` = `GND`, `9–10` = `+12V`).

| Parameter | Kick Drum (`EDUKICK2.sch` v2.0) | Snare Drum (`EDUSNAR2.sch` v2.1) | Hi-Hat (`EDUHHAT2.sch` v2.1) | FM Drum (`EDUFMD2.sch` v2.0) |
| --- | --- | --- | --- | --- |
| **Header** | `XP1` (10-pin IDC) | `XP1` (10-pin IDC) | `XP1` (10-pin IDC) | `XP1` (10-pin IDC) |
| **Reverse-Polarity Diodes** | `VD1` (`+12V`), `VD2` (`-12V`) — `1N5819` | `VD1` (`+12V`), `VD2` (`-12V`) — `1N5819` | `VD2` (`+12V`), `VD3` (`-12V`) — `1N5819` | `VD7` (`+12V`), `VD9` (`-12V`) — `1N5819` |
| **Series Rail Resistors ("slow fuses")** | `R14`, `R15` (`10Ω`) | `R9`, `R10` (`10Ω`) | `R27`, `R28` (`10Ω`) | `R34`, `R35` (`10Ω`) |
| **Bulk Reservoirs** | `C1`, `C2` (`47µF / 16V` elec) | `C6`, `C7` (`47µF / 16V` elec) | `C12`, `C13` (`47µF / 16V` elec) | `C4`, `C5` (`47µF / 16V` elec) |
| **Entry Ceramic Caps** | `C3`, `C4` (`0.1µF`) | `C8`, `C9` (`0.1µF`) | `C14`, `C15` (`0.1µF`) | `C6`, `C7` (`0.1µF`) |
| **Per-IC Local Decoupling (`0.1µF`)** | `C6/C7` (`DA1`), `C14/C15` (`DA2`) | `C2/C3` (`DA1`), `C4/C5` (`DA2`), `C21/C22` (`DA3`) | `C17/C18` (`DA1`), `C19/C20` (`DA2`), `C8` (`DD1` var. `VDD`) | `C9/C10` (`DA1`), `C12/C13` (`DA2`) |

- **Primary source notes**: All four manuals (Kick p. 49, Snare p. 42, Hi-Hat p. 48, FM Drum p. 62) explain that the `10Ω` series resistors double as RC low-pass filters and slow "sacrificial fuses" if an IC is inserted backwards.
- **Electrical observation**: Series `1N5819` + `10Ω` drops the internal rails by `~0.35–0.45V` under load (`~±11.5V` internal rails) and increases supply source impedance at audio frequencies if current draw pulses sharply. Notice `C1–C7` electrolytic voltage rating is `16V` (marginal on `12V` rails; `25V–35V` is safer for longevity).

---

### 1.2 Trigger Comparator, Accent Switch & Trigger Buffer

Every **Voice** uses the exact same **gate-to-trigger differentiator + `~2.98V` comparator** (`V_th = 12V × 33k / (100k + 33k) ≈ 2.98V`), followed by a **PNP shunt Accent gate** and **NPN emitter-follower trigger buffer**. However, FM Drum modifies the Accent/Buffer stage and clamping:

| Sub-Block / Parameter | Kick Drum | Snare Drum | Hi-Hat | FM Drum |
| --- | --- | --- | --- | --- |
| **Trigger Jack & Pull-Down** | `XS1` (`TRIGG`, norm. `GND`), `R8` (`100k`) | `XS4` (`TRIGG`, norm. `GND`), `R6` (`100k`) | `XS4` (`TRIGG`, norm. `GND`), `R25` (`100k`) | `XS1` (`TRIGGER`, norm. `GND`), `R7` (`100k`) |
| **Differentiator + Neg. Clamp** | `C5` (`10nF`), `R10` (`39k`), `VD9` (`1N4148`), `τ = 0.39 ms` | `C1` (`10nF`), `R7` (`39k`), `VD3` (`1N4148`), `τ = 0.39 ms` | `C10` (`10nF`), `R30` (`39k`), `VD4` (`1N4148`), `τ = 0.39 ms` | `C1` (`10nF`), `R10` (`39k`), `VD1` (`1N4148`), `τ = 0.39 ms` |
| **Comparator (`~2.98V` ref)** | `DA2B` (`TL072`), `R9` (`33k`) / `R11` (`100k`), `TP1` (`A`) | `DA3A` (`TL072`), `R8` (`33k`) / `R11` (`100k`), `TP1` (`A`) | `DA2B` (`TL072`), `R31` (`33k`) / `R32` (`100k`), `TP1` (`A`) | `DA2A` (`TL072`), `R9` (`33k`) / `R8` (`100k`) *(no TP)* |
| **Accent Jack & Input Clamp** | `XS2` (`ACC`, norm. `NC`), `R12` (`1k`), `VD3` (neg `GND` only) | `XS1` (`ACC`, norm. `NC`), `R12` (`1k`), `VD4` (neg `GND` only) | `XS1` (`ACC`, norm. `NC`), `R34` (`1k`), `VD5` (neg `GND` only) | `XS2` (`ACC`, norm. `NC`), `R15` (`1k`), **`VD19` (`GND`) + `VD4` (`+12V`)** |
| **Accent Shunt Divider** | `R13` (`100k`), `R17` (`120k`), `VT1` (`BC558`) + `R16` (`22k`) | `R13` (`100k`), `R16` (`120k`), `VT1` (`BC558`) + `R14` (`22k`) | `R35` (`100k`), `R38` (`120k`), `VT3` (`BC558`) + `R37` (`22k`) | **`R20` (`10k`), no shunt-to-GND resistor, `VT4` (`BC558`) + `R22` (`3.3k`)** |
| **Trigger Buffer (`NPN`)** | `VT2` (`BC548`), no emitter pull-down | `VT3` (`BC548`), no emitter pull-down | `VT4` (`BC548`), no emitter pull-down | `VT6` (`BC548B`), **`R27` (`100k`) emitter pull-down** |
| **Unaccented vs. Accented Pulse** | `~1.8V` unacc. / `~5.8V` acc. *(at `VT2.E`)* | `~1.8V` unacc. / `~5.8V` acc. *(at `VT3.E`, feeding body, Snappy, and Attack `VD8`)* | `~1.8V` unacc. / `~5.8V` acc. | `~2.2V` unacc. / `~10.5V` acc. *(plus raw `DA2A.1` for sync/pitch/click)* |

- **Key behavioral insight**:
  - In **Kick / Snare / Hi-Hat**, `ACC` only clamps negative inputs (`VD*` to `GND`); a `> +12V` hot gate on `ACC` relies solely on `1k` + `BC558` base-collector reverse junction. **FM Drum** upgrades `ACC` (and `DECAY CV`) with **dual Schottky/1N4148 rail clamps** (`VD19`/`VD4`, `VD20`/`VD18`) to `+12V` and `GND`.
  - In **Kick / Snare / Hi-Hat**, the unaccented `VT*` base divider (`100k`/`120k` + `22k` shunt) gives `~2.4V` base (`~1.8V` emitter), whereas accented gives `~6.5V` base (`~5.8V` emitter). In **FM Drum**, `R20` (`10k`) + `R22` (`3.3k`) drops base to `~2.9V` unaccented (`12V × 3.3/13.3`, `~2.2V` emitter) and swings all the way to `+11.2V` (`~10.5V` emitter) when `VT4` cuts off—needed to drive the `BC548B` transimpedance VCA (`VT12`) cleanly.
  - Note that **Snare** taps accent-scaled `TRIG_PULSE` (`VT3.E`) for its Pitch Attack envelope (`VD8`, `C18`, verified directly on `schematics/snare-drum.pdf`), whereas **FM Drum** taps raw `DA2A.1` (`±12V`) for VCO1/VCO2 hard-sync (`VT3`, `VT8`), Pitch Envelope (`C3`), and Sine Click (`VD16`), so FM pitch attack and oscillator phase reset remain invariant to Accent!

---

### 1.3 Voltage-Controlled Amplifiers (VCAs)

Three distinct VCA strategies appear across the four **Voices**:

| Voice | VCA Topology | Active / Steering Parts | Audio Coupling & Attenuation | CV Feed & HF Suppression | Key Characteristic |
| --- | --- | --- | --- | --- | --- |
| **Kick Drum** | *None* | — | Direct `RES_OUT` → `TONE` → `DA2A` soft-clip | Envelope modulates resonator pitch, not amplitude | Decaying resonator directly sets amplitude envelope |
| **Snare Drum** | **Roland 606/808 "Swing-Type" BJT VCA** | `VT4` (`BC548`), `VD7` (`1N4148`) | `C12` (`33nF Film`), `R27` (`1M` bias to `+12V`), **grounded emitter (`0Ω`)** | `R5` (`SNAPPY`, `A100k`) → `VD7` → `VT4.C`; `C15`, `C16` (`2.2nF` to `GND`) | Intentionally saturates/clips for gritty snare hiss; `VD7` blocks bleed at `0V` CV |
| **Hi-Hat** | **Roland 606/808 "Swing-Type" BJT VCA** | `VT2` (`BC548`), `VD6` (`1N4148`) | `C16` (`1µF Film`), `R33` (`1M` bias to `+12V`), **`R36` (`100Ω` emitter degen.)** | `VT6.E` → `R42` (`33k`) → `VD6` → `VT2.C`; `C21` (`2.2nF` to `GND`) | `100Ω` emitter resistor + `680Ω` (`R20`) pre-BPF pad tame extreme clipping |
| **FM Drum** | **Current-Controlled Transimpedance VCA** | `VT12` (**`!! MUST BE BC548B !!`**), `DA2B` (`TL072`) | `SW2` → `R51` (`2k`) / `R53` (`47Ω`) (`÷43.6` pad to `VT12.C`) | `DECAY_ENV` → `R54` (`470k`) → `VT12.B`; `R58` (`330k` fb) + `R56` (`1M`) + `R61` (`2M` trim) | Clean linear gain with minimal distortion, **but suffers from base-current DC thump** |

---

### 1.4 Filters (Active Bandpass, Passive Tone & 2nd-Order Sallen-Key HPFs)

| Voice | Filter 1 | Filter 2 |
| --- | --- | --- |
| **Kick Drum** | **Passive 1st-Order RC Tone LPF**: `R6` (`B50k` series) + `C12` (`15nF` to `GND`), `f_c ≈ 212 Hz` at CW (`50k` in `EDUKICK2.sch`), rolling off click transient. | **Feedback HF Roll-off (`DA2A`)**: `C13` (`3.3nF`) across `R7` (`A100k`) + `VD7`/`VD8` anti-parallel soft-clippers (`f_c ≈ 482 Hz` at max `100k`). |
| **Snare Drum** | — *(Raw noise preamp `DA1A` is broadband)* — | **BJT Emitter-Follower Sallen-Key HPF (`VT7`)**: Equal-capacitor, unequal-resistor (`C17=C19=1nF (Film)`, `R35=22k` feedback, `R37=100k` shunt to `GND`, `VT7` `BC548`, `R38=22k` to `-12V`, `C20=10nF (Film)` AC out); `f_c ≈ 3.40 kHz` (`Q = 0.5·√(100k/22k) ≈ 1.07`, damping ratio `ζ ≈ 0.47`). |
| **Hi-Hat** | **Inverting Bridged-T / MFB Active BPF (`DA1A`)**: `C7` (`100pF`), `R24` (`100k`), `R26` (`820k`), `C9=C11=330pF`, `R3` (`TONE`, `B10k`) + `R29` (`4.7k`). | **Op-Amp Sallen-Key HPF (`DA2A`)**: `C23=C24=1nF`, `R44=R46=47k` (`f_c ≈ 3.39 kHz`), `R43=R45=100k` (`Gain = 2×`, `Q = 1.0` resonant peak). |
| **FM Drum** | — *(Sine shaper uses diode clipping `VD14`/`VD15`, no filter)* — | **BJT Emitter-Follower Sallen-Key HPF (`VT11`)**: Equal-capacitor, unequal-resistor (`C11=C16=470pF (Film)`, `R46=10k` feedback, `R48=200k` shunt to `GND`, `VT11` `BC548B`, `R49=10k` to `-12V`, `C18=15nF (Film)` AC out); `f_c ≈ 7.57 kHz` (`Q = 0.5·√(200k/10k) ≈ 2.24`, damping ratio `ζ ≈ 0.22`). |

- **Design comparison**: Snare and FM Drum use **1-transistor NPN emitter-follower Sallen-Key HPFs** biased to `-12V` (saving an op-amp channel, using unequal-resistor ratios `R_shunt/R_fb` to achieve resonant peaking `Q ≈ 1.07` on Snare and `Q ≈ 2.24` on FM Drum even at unity gain, with AC output coupling caps `C20` / `C18`). Hi-Hat uses a dedicated **`TL072` stage (`DA2A`) with `2×` gain** and equal resistors (`47k`/`47k`) to achieve **`Q = 1.0`** resonant sizzle at `~3.4 kHz` (Hi-Hat manual pp. 22–24).

---

### 1.5 Bridged-T Resonators

Three **Voices** (Kick, Snare, Hi-Hat) use a bridged-T network around an inverting `TL072` stage:

| Parameter | Kick Drum (`DA1A` + `DA1B`) | Snare Drum (`DA3B` + `DA2A`) | Hi-Hat (`DA1A`, no decay loop) |
| --- | --- | --- | --- |
| **Tank Capacitors** | `C10 = C11 = 15nF` | `C11 = C13 = 33nF (Film)` | `C9 = C11 = 330pF` |
| **Bridge Feedback Resistor** | `R25` (`1M`) | `R22` (`910k`) | `R26` (`820k`) |
| **Shunt to `GND` (Pitch/Tone)** | `R2` (`B250k`) + `R27` (`10k`) \|\| `VT5` | `R24` (`330Ω`) + (`R1` `B1k` + `R25` `470Ω` \|\| `VT6`) | `R3` (`B10k`) + `R29` (`4.7k`) |
| **Excitation Divider** | `R21` (`100k`) / `R22` (`14k`) (`÷8.14`) | `R19` (`10k`) / `R21` (`1k`) (`÷11`) | `C7` (`100pF`) + `R24` (`100k`) *(AC audio)* |
| **External Decay Loop** | `DA1B`: `R29` (`47k`), `R30` (`47k` \|\| `R1` `B1M`), inj. `R28` (`470k`) | `DA2A`: `R28` (`47k`), `R30` (`47k` \|\| `R3` `B250k`), inj. `R23` (`470k`) | *None* (resonant BPF only) |
| **Base Frequency Range** | `~20 Hz – 106 Hz` *(approx. tank)* | `~112 Hz – 184 Hz` *(body pitch)* | `~4.0 kHz – 7.0 kHz` *(BPF peak)* |

---

### 1.6 Envelope Generators

All envelope generators are **single-diode peak-charged RC decay envelopes** with two CV-floor architectures:

| Envelope | Voice | Charge Path | Timing Cap | Discharge Path | CV Floor / Buffer |
| --- | --- | --- | --- | --- | --- |
| **Pitch Env** | Kick | `TRIG_PULSE` → `VD4` (`1N4148`) | `C8` (`220nF/470nF`) | `R18` (`10k`) + `R5` (`B100k`) | `VT3` (`BC558` PNP clamp via `R3` `B100k`), `VT4` (`BC548` buf) |
| **Attack Env** | Snare | `TRIG_PULSE` (`VT3.E`) → `VD8` → `R33` (`1k`) + `R2` (`B5k`) | `C18` (`470nF`) | `R32` (`27k`) + `R31` (`47k`) into `DA2B.7` (`TUNE_CV_BUF_OUT`) | `DA2B` (`TL072` unity buffer from `XS2`/`R4`) |
| **Snappy Env** | Snare | `TRIG_PULSE` → `VD5` (`1N4148`) | `C14` (`470nF`) | `R29` (`22k` to `VT5.E`) + `R5` (`A100k` to VCA) | `VT5` (`BC558` PNP clamp via `XS3`/`R26`, `VD6` neg clamp) |
| **Decay Env** | Hi-Hat | `ENV_CHG` → `VD8` (`1N4148`) | `C22` (`470nF`) | `R40` (`470k` to `GND`) \|\| (`R4` `B250k` + `R41` `10k` to `VT5.E`) | `VT5` (`BC558` PNP clamp via `XS3`/`R39`, `VD7` neg clamp), `VT6` (`BC548` buf) |
| **Pitch Env** | FM Drum | `TRIG_RAW` → `R19` (`470Ω`) → `VD3` | `C3` (`470nF`) | `R4` (`B250k`) + `R25` (`1k` to `GND`) | `VD5` + `R3` (`B1M`) + `R30` (`47k`) to `VCO1_PITCH_SUM` |
| **Timbre Env** | FM Drum | `TRIG_ACC_PULSE` → `VD13` | `C17` (`5.6nF Film`) | `R47` (`470k`) into `VT10.B` | Direct BJT base discharge (transient burst only) |
| **Main Decay Env** | FM Drum | `TRIG_ACC_PULSE` → `VD17` | `C19` (`1µF Film`) | `R55` (`470k` to `GND`) \|\| (`R6` `A500k` + `R57` `4.7k` to `VT13.E`) | `VT13` (`BC558` PNP clamp via `XS4`/`R59`, **`VD18`/`VD20` rail clamps**) |

---

## 2. Complete Errata, Schematic Notes & BOM/Value Quirks

Every discrepancy found across `schematics/*.md`, `schematics/*.pdf`, and `manuals/*.pdf` is documented below:

### 2.1 Kick Drum (`EDUKICK2.sch` v2.0 & `KICKDRUM_MANUAL_5wVQsEK.pdf`)
1. **`C8` dual-value annotation (`220nF/470nF`)**: `kick-drum.pdf` labels `C8` as `220nF/470nF`. The manual BOM (p. 3) and Chapter 6 text (p. 21) specify `220nF (foil)`; `470nF` is an undocumented/optional longer pitch-sweep alternative.
2. **Manual BOM omits `C9` (`5.6nF`)**: `KICKDRUM_MANUAL_5wVQsEK.pdf` p. 3 lists only 14 capacitors (`47µF ×2`, `220nF ×1`, `100nF ×6`, `15n ×3`, `10nF ×1`, `3n3 ×1`), completely omitting `C9` (`5.6nF` beater-click differentiator), even though `EDUKICK2.sch` includes `C9 5.6nF` and manual p. 25 explicitly discusses *"give the 5.6 nF capacitor a little push"*.
3. **Film/foil vs. unspecified dielectric**: Manual BOM p. 3 specifies `(foil)` for `220nF` (`C8`), `15n ×3` (`C10, C11, C12`), `10nF` (`C5`), and `3n3` (`C13`), whereas `EDUKICK2.sch` only flags `C8` as film/foil implicitly.
4. **Unused test points & proto grid**: `TP4`, `TP9`, and `TP10` are skipped/unused on `EDUKICK2.sch`. `TP5–TP8`, `TP11–TP12`, `TP14–TP15`, `TP17–TP18` are rail pads (`GND`, `+12V`, `-12V`), and 26 pads (`TP13`, `TP16`, `TP19–TP42`) are unconnected prototyping breadboard pads.
5. **Manual Assembly Appendix refdes typos (p. 49)**: Refers to `10Ω` resistors as *"R5 and R6"* (actually `R14`, `R15`), `47µF` caps as *"C2 and C3"* (actually `C1`, `C2`), and `0.1µF` entry caps as *"C4 and C5"* (actually `C3`, `C4`), plus writes *"anode of VD2"* where it means `VD1`.

### 2.2 Snare Drum (`EDUSNAR2.sch` v2.1 & `snare.pdf`)
1. **`VT2` (`BC548`) reverse-breakdown avalanche noise**: `VT2` has `E` pulled to `+12V` via `R15` (`100k`), `B` tied to `GND`, and `C` explicitly marked `NC` (`×` on `EDUSNAR2.sch`). Note `snare.pdf` p. 4 BOM specifies generic `BC548 (NPN) ×5` (not `BC548B`), unlike FM Drum.
2. **Explicit Film capacitors on schematic**: `EDUSNAR2.sch` annotates `,Film` on seven capacitors: `C10` (`1µF`), `C11`, `C12`, `C13` (`33nF ×3`), `C17`, `C19` (`1nF ×2`), and `C20` (`10nF`).
3. **Snare Attack envelope discharge path quirk**: `R2` (`ATTACK`, `B5k`) + `R33` (`1k`) sit in the *charge* path of `C18` (`470nF`). `C18` has no resistor directly to `GND`; instead, `C18` discharges through `R32` (`27k`) + `R31` (`47k`) into op-amp buffer output `DA2B.7` (`TUNE_CV_BUF_OUT`), which sits at `0V` when `TUNE CV` (`XS2`) is unpatched (`XS2.SW` → `GND`), pulling `C18` fully below `VT6`'s `V_BE` turn-on threshold (`~0.6V`).
4. **Manual copy-paste errors**:
   - `snare.pdf` p. 54 final test paragraph says *"You should hear the kick drum sound... desired kick drum pattern"* (copied from Kick manual).
   - `snare.pdf` p. 42 swaps `47µF` (`C6/C7`) with `0.1µF` (`C8/C9`), calling `C8/C9` the `47µF` pair and `C6/C7` the ceramic pair.

### 2.3 Hi-Hat (`EDUHHAT2.sch` v2.1 & `HIHAT_MANUAL_1.pdf`)
1. **Documented silkscreen erratum on `R2` (`TUNE CV LVL`)**: Boxed note on `EDUHHAT2.sch`:
   > `* R2 — Value change to B10k. Ignore Silkscreen that says B100k !!!`
   Manual BOM p. 5 confirms `10k (B103) ×2` (`R2`, `R3`) and `100k (B104) ×1` (`R1`). (In `DA1B` differential amp, `R18`=`R19`=`R21`=`R22`=`100k`; a `B100k` pot at `R2` loaded by `100k` `R18` creates strong middle-position sag/nonlinearity, whereas `B10k` minimizes loading error.)
2. **Manual prose vs. production schematic Bandpass Filter mismatch**: `HIHAT_MANUAL_1.pdf` pp. 14–16 describes replacing `2.2nF` with two `3.3nF` caps (`C9/C11`), a `470Ω` resistor, and a `1k` `TONE` pot (`4 kHz – 7 kHz`), and p. 14 footnote mentions swapping `.22n` for `.33n`. Production `EDUHHAT2.sch` instead uses `C9 = C11 = 330pF`, `R29 = 4.7k`, `R3 = B10k` (`TONE`), and `R26 = 820k`.
3. **Capacitor dielectrics in manual BOM (p. 4, p. 53)**: Only `C16` (`1µF`) is `(foil)`; ALL other 21 non-electrolytic capacitors—including oscillator timing caps `C1–C6` (`0.1µF`), BPF `C9/C11` (`330pF`), and Sallen-Key `C23/C24` (`1nF`)—are listed as `(ceramic)` in the kit BOM (yellow ceramics for `470nF, 0.1µF, 10nF, 330pF`; blue ceramics for `100pF, 1nF, 2.2nF`).
4. **Manual Assembly Appendix typos (p. 48)**: Refers to `VD1`/`VD2` instead of `VD2`/`VD3`, *"R5 and R6"* instead of `R27`/`R28`, and *"C4 and C5"* instead of `C14`/`C15`.

### 2.4 FM Drum (`EDUFMD2.sch` v2.0 & `FM_DRUM_MANUAL_v2.pdf`)
1. **`!! MUST BE BC548B !!` on `VT12` (and all 8 NPNs)**: `EDUFMD2.sch` calls out `!! MUST BE BC548B !!` on VCA transistor `VT12`, and specifies `BC548B` for all 8 NPNs (`VT2, VT3, VT6–VT8, VT10–VT12`). Manual BOM p. 5 confirms `BC548B (NPN) ×8`.
2. **VCA DC-offset design bug & `R61` (`2M` W205) calibration workaround**: `FM_DRUM_MANUAL_v2.pdf` pp. 15–17 and p. 72 explicitly document a late-discovered design flaw: `VT12` base current flowing into `DA2B.6` produces an envelope-dependent DC offset whose polarity varies with the individual `TL072` (`DA2`) chip!
   - If offset is **positive**: calibrate `R61` (`2M` trimmer) + `R56` (`1M`) to null `0V` on an oscilloscope.
   - If offset is **negative**: manual instructs builders to **swap `TL072` chips** or **omit `R61`/`R56` entirely** (accepting residual low-frequency thump).
3. **Manual BOM vs. schematic resistor mismatch (`5k6` vs. `3.3k`)**: `FM_DRUM_MANUAL_v2.pdf` p. 4 BOM lists `5k6 ×1` and has **zero `3.3k`**, whereas `EDUFMD2.sch` has **`R22 = 3.3k`** (verified directly on `fm-drum.pdf` accent shunt) and **zero `5.6k`** resistors!
4. **Manual BOM vs. schematic decoupling cap mismatch (`100 nF ×4` vs. `×6`)**: `FM_DRUM_MANUAL_v2.pdf` p. 5 BOM lists `100 nF ×4` (15 caps total), whereas `EDUFMD2.sch` has **6× `0.1µF`** (`C6, C7` entry; `C9, C10` at `DA1E`; `C12, C13` at `DA2C`), totaling 17 capacitors (`C1–C13, C16–C19`).
5. **Precision `1%` VCO resistors**: `EDUFMD2.sch` explicitly marks **8 resistors** as `1%` across both triangle-core VCOs (`R12, R13, R18` `100k 1%` and `R14` `51k 1%` on VCO2; `R32, R33, R39` `100k 1%` and `R36` `51k 1%` on VCO1). Manual p. 66 notes *"There are six 100k 1% accuracy resistors in the BOM, but because all resistors in the FM Drum kit are 1% accuracy, so you can just solder them all."*
6. **Film capacitors & unused designators**: `EDUFMD2.sch` specifies `,Film` on 7 capacitors (`C2` `2.2nF`, `C8` `330pF`, `C11` `470pF`, `C16` `470pF`, `C17` `5.6nF`, `C18` `15nF`, `C19` `1µF`). Designators `C14` and `C15` are skipped/unused.
7. **Cosmetic rotated `GND` symbols on KiCad PDFs**: `R9.1`, `XS1.S/SW`, `XS2.S`, `XS3.S/SW`, `XS4.S/SW` (and `XS1/XS3` in Kick) use 90°-rotated `power:GND` symbols (`┤`), which look like open terminal bars on PDF renders though electrically tied to `GND`.

---

## 3. Per-Voice Control, I/O & Complexity Inventory

All counts below are verified against the schematic BOMs in `schematics/*.md` and cross-checked with `schematics/*.pdf`. **Note**: None of the four manuals publish current draw (`mA`) or Eurorack `HP` width figures; current draw estimates below are derived analytically from `TL072`/`TL074` quiescent specs (`~1.4 mA/ch` typ, `2.5 mA/ch` max), `CD40106B` audio-rate CMOS switching, and static BJT/divider bias paths.

| Metric | Kick Drum | Snare Drum | Hi-Hat | FM Drum | 4-Voice Total |
| --- | --- | --- | --- | --- | --- |
| **Jacks (`3.5mm` mono sw.)** | **4** (`TRIGG`, `ACC`, `PITCH CV`, `OUT`) | **5** (`TRIGG`, `ACC`, `TUNE CV`, `SNAPPY CV`, `OUT`) | **5** (`TRIGG`, `ACC`, `TUNE CV`, `DECAY CV`, `OUT`) | **5** (`TRIGGER`, `ACC`, `TUNE CV`, `DECAY CV`, `OUTPUT`) | **19** |
| **Potentiometers (Panel)** | **7** (`B1M`, `B250k`, `B100k×2`, `B50k`, `B10k`, `A100k`) | **5** (`B1k`, `B5k`, `B250k`, `B100k`, `A100k`) | **4** (`B100k`, `B10k×2`*, `B250k`) | **6** (`A100k×2`, `B1M`, `B250k`, `B100k`, `A500k`) | **22** |
| **Switches (Toggle)** | **0** | **0** | **0** | **2** (`SW1` `FM ON/OFF`, `SW2` `SHAPE` — SPDT `ON-ON`) | **2** |
| **Trimmers (Internal)** | **0** | **0** | **0** | **1** (`R61` `2M` `W205`) | **1** |
| **LEDs** | **0** | **0** | **0** | **0** | **0** |
| **Total Panel Controls/Jacks** | **11** (4 jacks, 7 pots) | **10** (5 jacks, 5 pots) | **9** (5 jacks, 4 pots) | **13** (5 jacks, 6 pots, 2 toggles) | **43** |
| **Op-Amp ICs (Channels)** | **2** (`TL072 ×2` = 4 ch) | **3** (`TL072 ×3` = 6 ch) | **2** (`TL072 ×2` = 4 ch) | **2** (`TL074 ×1` + `TL072 ×1` = 6 ch) | **9** (20 ch) |
| **Other ICs** | **0** | **0** | **1** (`CD40106BE` hex Schmitt) | **0** | **1** |
| **Transistors (NPN / PNP)** | **5** (3 `BC548`, 2 `BC558`) | **7** (5 `BC548`, 2 `BC558`) | **6** (4 `BC548`, 2 `BC558`) | **13** (8 `BC548B`, 5 `BC558`) | **31** (20 NPN, 11 PNP) |
| **Diodes (`1N5819` / `1N4148`)** | **9** (2 / 7) | **8** (2 / 6) | **8** (2 / 6) | **20** (2 / 18) | **45** (8 / 37) |
| **Fixed Resistors (`1%` marked)** | **24** (0) | **37** (0) | **43** (0) | **54** (8 marked; kit all `1%`) | **158** |
| **Capacitors (Elec/Film/Cer+Unspec)** | **15** (2 / 1+6? / 6+6)* | **22** (2 / 7 / 8+5) | **24** (2 / 0[1] / 7+15) | **17** (2 / 7 / 6+2) | **78** (8 elec, ~16 film, ~54 cer) |
| **Test Points (Signal / Proto)** | **39** (3 sig + 36 proto) | **4** (4 sig) | **3** (3 sig) | **9** (9 sig) | **55** (19 sig) |
| **Total BOM Parts (excl. TPs)** | **67** | **88** | **94** | **121** | **370** |
| **Est. Current Draw (`+12V` / `-12V`)** | `~7–12 mA` / `~6–10 mA` | `~10–16 mA` / `~9–15 mA` | `~8–15 mA` / `~6–11 mA` | `~12–20 mA` / `~11–18 mA` | `~37–63 mA` / `~32–54 mA` |
| **Suggested Standalone HP** | **10–12 HP** (7 pots + 4 jacks) | **8–10 HP** (5 pots + 5 jacks) | **8–10 HP** (4 pots + 5 jacks) | **12–14 HP** (6 pots + 2 sw + 5 jacks) | **~36–44 HP** standalone; **~32–38 HP** combined |

*\*Notes: Hi-Hat `R2` is `B10k` per schematic erratum. Kick schematic marks only `C8` as film/foil while manual BOM marks 6 foil caps (omitting `C9`). Hi-Hat schematic marks 0 film caps while manual BOM marks `C16` (`1µF`) as foil.*

---

## 4. High-Risk SMD / JLCPCB Conversion Catalog

When migrating to a **2-layer sandwich PCB** (`B.Cu` JLCPCB SMD assembly + `F.Cu` THT panel hardware), the following components carry high analog or mechanical risk:

| Risk Area | Affected Voice(s) & Refs | Root Cause / Failure Mode | SMD / JLCPCB Mitigation Strategy |
| --- | --- | --- | --- |
| **1. Reverse-Breakdown Avalanche Noise** | **Snare** `VT2` (`BC548`, `C`=`NC`) | Reverse `V_(BR)EBO` breakdown is an unguaranteed datasheet *minimum* (`6V` spec on `BC548`/`BC848`); actual `V_Z` (`~7–9V`) and noise spectrum/amplitude vary by silicon die/fab. On `+12V` via `R15` (`100k`), `I_E ≈ (11.5V - V_Z)/100k ≈ 25–45 µA`. An SMD `BC848` batch with `V_(BR)EBO > 11V` will produce **zero noise**; lower `V_Z` shifts noise level. | Populate `BC848B/C` (`SOT-23`) by default **plus** place a **parallel DNP `TO-92` 3-pin socket footprint** (`C`=`NC`) for drop-in `BC548` fallback, or provide a gain-trim resistor option on `DA1A` (`R20`/`R18`) and pre-qualify the JLCPCB `BC848` reel. |
| **2. `!! MUST BE BC548B !!` VCA & `hFE` Binning** | **FM Drum** `VT12` (critical), `VT2, VT3, VT6–VT8, VT10–VT11` | `VT12` requires **`B` gain bin** (`hFE = 200–450` @ `2 mA`). Unbinned `BC847`/`BC848` or `C` bin (`420–800`) changes base current `I_B = I_C / hFE` by `2–4×`, shifting the `VT12.E` DC bleed into `DA2B.6` outside `R61` (`2M`) trim range and altering VCA linearity. Also `TL072` input bias/offset polarity can invert the `VT12` offset (manual p. 15/72). | Specify **`BC848B` (`SOT-23`, explicit `B` bin MPN, e.g. Nexperia `BC848B,215` or ONSemi `BC848BLT1G`)** on BOM—never generic `BC848`. Better yet, fix the VCA offset circuit (Section 5.4) so calibration isn't `TL072`-lot dependent. |
| **3. Variable-`VDD` `CD40106BE` Oscillators** | **Hi-Hat** `DD1` (`CD40106BE`) | Pitch tuning varies `DD1_VDD` down to `~2.7V` (`3.37V` `R11/R23` divider minus `V_BE` of `VT1`), which is **below the `3.0V` guaranteed `VDD` minimum** of standard 4000-series CMOS. Furthermore, Schmitt hysteresis (`V_T+`, `V_T-`, `V_H`) and output `R_ON` differ strongly across vendors (TI `CD40106BM` vs. Nexperia `HEF40106BT` vs. `MC14584B`); **`74HC14` will fail/destroy at `12V`**. | Explicitly lock BOM to **TI `CD40106BM` (`SOIC-14`)** (closest silicon match to DIP `CD40106BE`), raise `R11/R23` minimum `VDD` floor slightly (`~3.2–3.5V` emitter via `R11 = 47k` or `51k`) if needed to guarantee oscillation across temp/process, and prohibit `74HC14` substitutions. |
| **4. Film Capacitors vs. Class-II MLCCs** | **Snare** `C10–C13, C17, C19, C20`<br>**FM** `C2, C8, C11, C16–C19`<br>**Kick** `C8, C5, C9–C13`<br>**Hi-Hat** `C1–C6, C9, C11, C16, C23, C24` | Substituting `X7R`/`X5R` MLCCs in VCO integrators (`C2`, `C8`), bridged-T tanks (`15nF`, `33nF`), Sallen-Key HPFs (`470pF`, `1nF`), or audio coupling (`10nF`–`1µF`) causes **severe DC-bias capacitance collapse, piezoelectric microphonics (panel taps ring into audio), THD distortion, and `±15%` temp drift**. Conversely, `1µF` C0G does not exist cleanly in SMD, and SMD stacked PPS/PEN film (`1206`/`1812`) has limited JLCPCB basic stock and `260°C` reflow delamination risk. | **Tiered replacement rule**:<br>• **`≤ 33nF`** (`330pF`–`33nF`, plus Hi-Hat `100nF` osc caps `C1–C6`): use **`0805`/`1206` C0G/NP0 (`50V`, `5%`)** SMD MLCCs (zero microphonics, `±30 ppm/°C`).<br>• **`220nF / 470nF` envelope caps** (DC-only, non-audio path): `1206`/`1210` `X7R` (`50V`) is acceptable if derated (voltage stays `0–8V`, `<20%` DC bias loss), OR keep THT `5mm` WIMA MKS2 film for `C8` Kick.<br>• **`1µF` audio/envelope film** (`C10` Snare, `C16` Hi-Hat, `C19` FM): keep **THT `5.0mm` pitch box film** (e.g. WIMA MKS2 `1µF 50V/63V`) or use parallel `1206` C0G/film if space permits. |
| **5. `1%` VCO Resistors & `2M` Trimmer** | **FM Drum** `R12–R14, R18, R32, R33, R36, R39`; `R61` (`2M` W205) | VCO triangle symmetry requires `R_sink = R_in / 2` (`100k` vs `51k` gives intentional ~2% margin; poor matching causes duty/amplitude asymmetry). `2M` SMD trimmers (`W205` vertical THT) have sparse JLCPCB SMD inventory and need screwdriver access on `B.Cu` or edge. | SMD `0603`/`0805` **`1%` (or `0.1%` thin-film) resistors** are cheap JLCPCB basic/extended parts (`100k`, `51k` or `49.9k`). Keep `R61` as a **THT or accessible top/bottom-entry `3296W`/`3362P` multi-turn or `PV36`/`TC33X` SMD trimmer** facing outward for calibration—or replace the trimmer entirely with a proper bipolar/AC-coupled VCA fix. |
| **6. Eurorack Panel Hardware (`F.Cu`)** | All 4 **Voices** | Manuals specify `WQP-PJ301M-12` jacks and tall shaft pots; our modernized stack uses **`WQP-PJ398SM`** (`(0, +6.48 mm)` bushing offset from Pad `S`), **9mm vertical pots** (`RV09AF-40` / `RK09K`), and **toggles** (`10-48` `5.2 mm` vs `1/4-40` `6.2 mm` drill). **`B1M`, `A500k`, `B250k`, `B5k`, `B1k` tapers** can have lead-time/stock gaps in 9mm vertical pots compared to `B100k`/`A100k`/`B10k`. Shrouded `2×5` `XP1` header needs `~9 mm` clearance; unshrouded headers invite reverse insertion. | Standardize on **`WQP-PJ398SM`**, **9mm Alpha/Alps vertical pots** (verify `B1M`, `A500k`, `B250k`, `B5k`, `B1k` availability early; if `B1M`/`A500k` is scarce, rescale `R_discharge`/`C_env` e.g. `B100k`/`B250k` + `2.2µF`!), **`10-48` Dailywell `2MS1` (`5.2 mm`) toggles**, and **shrouded `2×5` keyed `XP1` header** on `B.Cu`. |

---

## 5. Top Candidate Improvements (Preservation Envelope)

Improvements are constrained to preserve each **Voice**'s signature Moritz Klein × Erica Synths analog character while hardening electrical reliability, manufacturability, and panel usability.

### 5.1 Cross-Voice Standards (Feeding Shared Standards `#4`)
1. **Standardized Power Entry & Rail Hardening**: Keep keyed shrouded `2×5` `XP1` + `1N5819` (or `SS14`/`B140` SMD) Schottky reverse-polarity protection + `10Ω` (`0805`/`1206` `0.25W`) series resistors + **`25V` or `35V` `47µF` bulk caps** (upgraded from `16V`) + `0.1µF` (`0805` X7R) local decoupling at every IC power pin.
2. **Input/Output Protection & Impedance Normalization**:
   - Upgrade **all CV/Accent inputs** (`ACC`, `PITCH/TUNE CV`, `SNAPPY/DECAY CV`) to **dual-rail diode clamping** (`BAT54S` dual Schottky to `+12V`/`GND` + `1k` series resistor, adopting FM Drum's `VD4/VD19` & `VD18/VD20` pattern across Kick, Snare, and Hi-Hat).
   - Add **`100k` pull-downs** on normalling switches / inputs where `XS*` switch is `NC` (`ACC`, Snare `SNAPPY CV`) so floating/half-plugged cables don't pick up hum.
   - Standardize output impedance to `1k` (`R26`/`R42`/`R47`/`R60`, already `1k` across all 4!) and document peak-to-peak output levels (`±5V` Eurorack audio standard vs. Kick/FM rail swings).
3. **Trigger / Accent Visual Feedback**: Add a **`3mm` panel LED** (or bi-color red/green LED for Trigger vs. Accent) driven via a simple transistor buffer from `TRIG_COMP_OUT` / `TRIG_PULSE` so zero loading hits the envelope capacitors.

### 5.2 Per-Voice Candidate Improvements

| Voice | Top Candidate Improvements (Preservation Envelope) |
| --- | --- |
| **Kick Drum** | 1. **Include `C9` (`5.6nF`) explicitly** (fixing manual BOM omission) and resolve `C8` (`220nF` default vs. optional `470nF` jumper/switch or `330nF` compromise).<br>2. **Strip the 36 breadboard `TP*` proto pads** on the production SMD layout while retaining `TP1–TP3` (plus `PITCH_ENV_CAP`) as `1.0mm` SMD test pads.<br>3. **Add dual-rail input clamps (`BAT54S`)** to `ACC` (`XS2`) and `PITCH CV` (`XS3`) and a `100k` pull-down on `ACC` (`XS2` is `NC`). |
| **Snare Drum** | 1. **Dual-footprint `VT2` avalanche noise**: SMD `BC848B/C` + parallel DNP `TO-92` socket footprint (`C`=`NC`) + optional `R20` (`1M`) noise preamp gain trim pad in case SMD `BC848` output differs from THT `BC548`.<br>2. **Add `BAT54S` positive clamps** to `ACC` (`XS1`) and `SNAPPY CV` (`XS3`) + `100k` pull-down on `SNAPPY CV` (`XS3` switch is `NC`, unlike Hi-Hat/FM Drum where `DECAY CV` normals to `GND`).<br>3. **Keep `C10` (`1µF`) as film / non-microphonic** and `C11–C13, C17, C19, C20` as `C0G`/`Film`. |
| **Hi-Hat** | 1. **Lock `R2` (`TUNE CV LVL`) to `B10k`** (fixing the `B100k` silkscreen erratum permanently) and fix `R26`/`C9`/`C11` values in docs (`330pF` / `820k` / `B10k`).<br>2. **Protect `DD1` (`CD40106BM`) minimum `VDD`**: raise `R11` slightly (e.g. `39k` → `47k`/`51k`) or verify `VDD >= 3.0V` at full CW `TUNE` + `+5V` `TUNE CV` so the TI `CD40106BM` never stalls below `3.0V`.<br>3. **Use `C0G/NP0` MLCCs for `C1–C6` (`0.1µF`), `C9/C11` (`330pF`), and `C23/C24` (`1nF`)** to eliminate thermal pitch drift and X7R microphonics. |
| **FM Drum** | 1. **Fix the `VT12` / `DA2B` VCA DC-offset bug properly**: instead of relying on `R61` (`2M` trimmer) + `TL072` chip-swapping when offset goes negative, either AC-couple `DA2B` output (`1µF–10µF` non-polarized film/bipolar + `100k` bleed before `R60`) *or* make `R61` a **bipolar offset null** (`+12V`/`-12V` via `R61` + `1M` into `DA2B.6` or `DA2B.5`) so any `BC848B`/`TL072` unit trims cleanly to `0V`.<br>2. **Fix manual BOM discrepancy** (`R22 = 3.3k`, not `5.6k`; `6× 0.1µF`, not `4×`).<br>3. **Specify `BC848B` (`B` bin) and `0.1%/1%` thin-film SMD resistors** for `R12–R14, R18, R32, R33, R36, R39`.<br>4. **Add `100k` pull-down on `ACC` (`XS2`)** and keep `SW1`/`SW2` as `10-48` sub-miniature `ON-ON` toggles (`5.2 mm` drill). |

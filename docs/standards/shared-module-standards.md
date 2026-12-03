# Shared Module Standards & Repository Layout

> **Scope**: Canonical cross-module engineering, mechanical, schematic, PCB layout, and front-panel standards governing all five **Standalone modules** (the four **Voices** — Kick Drum, Snare Drum, Hi-Hat, FM Drum — plus the **Mixer**: Output Mixer 2) and informing the 54 HP **Combined unit** design spec.  
> **Terminology**: Follows [`GLOSSARY.md`](../../GLOSSARY.md) (**Voice**, **Mixer**, **Reference schematic**, **Standalone module**, **Combined unit**, **Design spec**).  
> **Primary Inputs**: [Cross-Voice Schematic Audit](../research/cross-voice-schematic-audit.md), [SKiDL 3 KiCad 10 Schematic Generation](../research/skidl-kicad10-schematics.md), and [Define shared module standards and repository layout](https://github.com/domesticmouse/konstruct-8-modules/issues/4).

---

## 1. Repository Directory Layout

```text
konstruct-8-modules/
├── pyproject.toml                       # Root Python 3.14 project (.venv, skidl, ruff)
├── GLOSSARY.md                          # Canonical domain vocabulary
├── docs/
│   ├── standards/
│   │   └── shared-module-standards.md   # This document
│   ├── specs/
│   │   ├── kick-drum.md                 # Reviewed Design spec per Voice / Mixer
│   │   ├── snare-drum.md
│   │   ├── hi-hat.md
│   │   ├── fm-drum.md
│   │   ├── output-mixer-2.md
│   │   └── combined-unit.md             # Architectural Design spec for Combined unit
│   └── research/                        # Cross-voice audit & SKiDL KiCad 10 verification
├── shared/                              # Reusable Python package (importable via pyproject.toml)
│   ├── circuits/                        # Reusable SKiDL @subcircuit blocks & LCSC part templates
│   ├── layout/                          # Shared pcbnew placement/routing/silkscreen helpers
│   └── panel/                           # Shared panel/SVG import helpers & mechanical constants
└── modules/
    └── <module>/                        # kick-drum | snare-drum | hi-hat | fm-drum | output-mixer-2
        ├── circuit.py                   # SKiDL circuit -> .net, BOM XML, .kicad_sch
        ├── layout.py                    # Staged pcbnew generator (--place-only / route / silk)
        ├── placement.json               # Human-guided major component coordinates
        ├── silk_layout.json             # Pinned board-local mm silkscreen & QR/URL markings
        ├── panel_art/                   # front_silkscreen.svg, front_soldermask.svg, import_svgs_to_kicad.py
        ├── kicad/                       # .net, .kicad_sch, .kicad_pcb, *_panel.kicad_pcb, panel_svg_spec.md
        ├── production/                  # Gerbers, Excellon drills, JLCPCB BOM, CPL, panel zip
        └── analysis/                    # ERC/DRC/analyzer JSON reports & 3D renders
```

---

## 2. Design Spec Template

Every **Voice** and **Mixer** **Design spec** under `docs/specs/<module>.md` (and `combined-unit.md`) uses these fixed top-level sections:

```markdown
# <Voice Name> — Design Spec

## Summary & HP Target

## Reference Schematic & Errata Resolution

## Circuit Improvements

## Component & SMD Strategy

## Control Surface & I/O

## Power & Rail Estimates

## Verification Criteria
```

- **Summary & HP Target**: Core synthesis identity, target Eurorack width (even HP), and key deviations from the **Reference schematic**.
- **Reference Schematic & Errata Resolution**: Source schematic/manual references and explicit disposition of every erratum, BOM discrepancy, or unused test point/proto pad.
- **Circuit Improvements**: All electrical/usability improvements strictly bounded by the preservation envelope (preserving core analog topology and musical character).
- **Component & SMD Strategy**: BOM mapping to the SMD baseline, explicitly flagging every analog-sensitive part (e.g., avalanche-noise transistors, binned `hFE` transistors, variable-`VDD` CMOS, film/C0G capacitors, precision resistors, trimmers) and its mitigation/fallback.
- **Control Surface & I/O**: Complete jack, potentiometer, toggle, and LED manifest, tapers/substitutions, normalling, and native output levels.
- **Power & Rail Estimates**: Estimated and worst-case `+12V` / `-12V` current draw (`mA`).
- **Verification Criteria**: ERC, DRC, analyzer, CPL, Gerber, and analog/bench check criteria required before closing the build.

---

## 3. SKiDL & KiCad 10 `.kicad_sch` Conventions

Follow the verified rules in [SKiDL 3 KiCad 10 Schematic Generation](../research/skidl-kicad10-schematics.md):

1. **Hierarchical `@subcircuit` partitioning**: Group each **Voice** into logical `@subcircuit` blocks of ~5–15 parts (`power_input`, `trigger_accent`, voice-specific synthesis blocks, `output_stage`) connected by named `Net`s.
2. **Schematic generation defaults**:
   - Export with `generate_schematic(filepath=..., top_name=..., flatness=0.0, auto_stub=True, retries=5)`.
   - Explicitly set `.stub = True` on negative rails (`-12V`) so `schematizer` pre-stubs them cleanly.
   - **Never** pass `flatness > 0` (e.g., `flatness=1.0`) on a `@subcircuit` design (triggers dangling-wire disconnection on decoupling capacitors).
   - Fall back to `mode="labels"` only if a dense sheet fails routing.
3. **Export order & `.net` source of truth**:
   - Always run `ERC()`, `generate_netlist()`, and `generate_xml()` **first**, before adding virtual `power:PWR_FLAG` symbols.
   - Attach `Part("power", "PWR_FLAG")` to `+12V`, `-12V`, and `GND` only immediately prior to `generate_schematic()` so `PWR_FLAG` never breaks `generate_netlist()` or leaks into the BOM.
   - Keep the SKiDL `.net` file as the authoritative source of truth for `pcbnew` layout and JLCPCB BOM export.
4. **SKiDL scripting hygiene**:
   - Configure `XDG_DATA_HOME`, `MPLCONFIGDIR`, `KICAD_SYMBOL_DIR`, `KICAD6..10_SYMBOL_DIR`, `KICAD10_FOOTPRINT_DIR`, and `os.chdir(Path(__file__).resolve().parent)` before importing `skidl`; execute outside the macOS sandbox when reading `/Applications/KiCad/...`.
   - Use singular `value=[...]` (never `values=[...]`), explicit `tag="..."` on parts and `@subcircuit`s, and `import builtins; builtins.NC`.
   - Store catalog/layout metadata (`LCSC`, `MPN`, `Manufacturer`, `Silkscreen`, `Notes`) in `part.fields[...]` rather than bare Python attributes.

---

## 4. Shared Power Entry & Protection (`±12V`)

Every **Standalone module** shares an identical `±12V` power-entry `@subcircuit`:

- **Connector (`J_PWR` / `XP1`)**: Shrouded, keyed `2×5` (`2.54 mm`) Eurorack IDC box header mounted on `B.Cu`:
  - Pins `1–2`: `-12V`
  - Pins `3–8`: `GND`
  - Pins `9–10`: `+12V`
- **Mandatory `-12V` Silkscreen Clearance**: Reserve explicit keepout space alongside `J_PWR` on `B.SilkS` during Stage 1 placement for a prominent **`-12V` indicator strip** (`0.8 mm` bar) and **`-12V` / `RED STRIPE`** polarity callout so reverse-cable orientation is unmistakable behind the rack.
- **Reverse-Polarity Protection**: Series SMD Schottky diodes (`SS14` / `B5819W`, JLCPCB Basic) in-line with `+12V` and `-12V`.
- **Rail Filtering & Overcurrent**: Series `10Ω` (`1206`, `0.25 W`, JLCPCB Basic) resistors on both rails, preserving the **Reference schematic** RC low-pass filter and sacrificial-fuse behavior.
- **Bulk & Local Decoupling**:
  - Bulk reservoirs: **`47µF / 35V`** THT radial aluminum electrolytic capacitors (`Tayda A-6764`, AISHI `EWH1VM470D11OT`, `5 × 11 mm`, `2.0 mm` pitch, `Capacitor_THT:CP_Radial_D5.0mm_P2.00mm`, manual THT on `B.Cu`; upgraded from `16V` for `~3×` voltage derating) on `+12V` and `-12V`.
  - Entry ceramics: `100nF` (`0603`, `50V`, X7R) at power entry on both rails.
  - Per-IC decoupling: `100nF` (`0603`, `50V`, X7R) adjacent to every IC `+12V` / `-12V` / `VDD` supply pin.

---

## 5. I/O Electrical Conventions, Op-Amps & LEDs

### 5.1 Panel I/O & Protection

| Signal | Standardized Label | Normalling (Switch Pin `TN`) | Input / Output Conditioning & Protection |
| --- | --- | --- | --- |
| **Trigger Input** | `TRIG` | `GND` (grounded when unpatched) | `100k` pull-down to `GND` → `10nF` / `39k` differentiator (`τ = 0.39 ms`) → `1N4148W` negative clamp → `TL074H` comparator (`33k`/`100k` divider from `+12V`, `V_th ≈ 2.98V`). |
| **Accent Input** | `ACC` | **`+12V` via `100k`** (never `GND`) | `1k` series resistor + dual-rail **`BAT54S`** clamp (`+12V`/`GND`) feeding the PNP accent shunt base. **Why never pull down to `GND`:** the PNP accent shunt (`BC858B`) conducts when its base is low (`0V` patched = soft/unaccented), so unpatched **must** hold the PNP cut off (`unpatched = full/accented`). Normalling `TN` to `+12V` via `100k` holds the base cleanly off without floating noise pickup when unpatched and disconnects immediately when a plug is inserted. |
| **CV Inputs** | Per-**Voice** (`PITCH CV`, `TUNE CV`, `SNAPPY CV`, `DECAY CV`) | Preserve **Reference schematic** (`GND` vs. `NC`) | Upgrade all CV inputs to dual-rail **`BAT54S`** clamping (`+12V`/`GND`) + series current limiting (`1k` on direct/BJT-base paths; `100k` pot/summing impedance on op-amp paths). |
| **Audio Output** | `OUT` | `NC` (unconnected) | `1k` series output protection resistor (`R_out`); native peak-to-peak levels and clipping character documented in each **Voice**'s **Design spec**. |

### 5.2 Op-Amps (`TL074H` Standard)

- Standardize exclusively on quad **`TL074H` (`SOIC-14`, TI `TL074HIDR`, LCSC `C2878713`; pin-compatible fallbacks `TL074CDR` `C12594` / `TL074IDR` `C6964`)** across all **Voices** and the **Mixer**—do **not** mix `TL072` (`SOIC-8`) and `TL074` (`SOIC-14`), which adds an extra $3 JLCPCB PCBA extended-part fee.
- Put spare quad sections to useful work wherever practical (e.g., buffering outputs, LEDs, or reference/offset-null rails). Any genuinely unused section must be properly terminated as a unity-gain voltage follower with its non-inverting input tied to `GND` (never left floating).

### 5.3 Panel LEDs

- **Trigger / Accent Indicator**: Every **Standalone module** includes **one buffered `3 mm` THT diffused LED** (`LED_THT:LED_D3.0mm`, `3.2 mm` NPTH drill) tapped off `TRIG_PULSE` through a dedicated BJT buffer and `~30 ms` RC pulse stretcher so **zero load hits any timing/envelope capacitor**. The buffered pulse flashes visibly on every trigger and noticeably brighter on accented hits.
- **Bipolar Red/Green Option (`Tayda A-1076`)**: Where negative-voltage or bipolar polarity indication is useful, use **Tayda `A-1076`** (Kento `3ARG4HWC` 2-pin anti-parallel bipolar Red/Green `3 mm` diffused LED, matching the `LED_THT:LED_D3.0mm` footprint and `3.2 mm` NPTH drill).
- **Bezel-Free Direct PCB Mounting**: Do **not** use panel LED bezels or holders. Mount every `3 mm` THT LED directly on the main PCB (`F.Cu`) with leads left long during assembly so the `Ø3.0 mm` dome sits **proud through the faceplate**. Keep the **`3.2 mm` NPTH** panel hole sized closely for the `Ø3.0 mm` LED body (`0.10 mm` radial clearance); the LED's integral rear body flange (`~Ø3.8–4.0 mm`, inside the `4.0 mm` panel keepout) seats against the back of the faceplate to restrain protrusion depth. Dry-fit the faceplate across the `10.5 mm` standoff before soldering the LED leads.

---

## 6. Mechanical Stack, SMD Baseline & HP Width Policy

### 6.1 2-Layer Sandwich Geometry & HP Policy

- **Front Panel**: `128.50 mm` (3U) height, Doepfer A-100 standard width with `5.50 × 3.20 mm` `NPTH` oval M3 mounting slots at `Y = 3.00 mm` and `Y = 125.50 mm`.
- **Main PCB**: Centered **`108.00 mm`** height (`10.25 mm` top and bottom rail clearance behind `~7.5 mm` Eurorack rail lips), `~10.5 mm` board-to-panel standoff (`F.Cu` of main PCB to `B.Cu` of panel).
- **HP Width Policy**: Voice-fitted even HP widths sized ergonomically for comfortable knob spacing (`~13–15 mm` knobs, `>= 18 mm` pot pitch) and bottom-band jack grouping (`>= 12.7 mm` jack pitch):
  - Kick Drum: **10–12 HP**
  - Snare Drum: **10 HP**
  - Hi-Hat: **8–10 HP**
  - FM Drum: **16 HP** *(locked in `docs/specs/fm-drum.md` to fit the 16 HP `mki × es.edu` slot)*
  - Output Mixer 2: **12 HP** *(locked in `docs/specs/output-mixer-2.md` using bushingless `25 mm` tall-trimmer pots on `14.5 mm` pitch; `~15–16 HP` dedicated bay inside the 54 HP Combined unit with full-size pots — see `docs/specs/combined-unit.md`)*
  - Final HP width is locked in each **Voice**'s / **Mixer**'s **Design spec**.

### 6.2 Standardized `F.Cu` Panel Hardware

| Component | Standard Part / MPN | KiCad Footprint | Bushing / Shaft Offset (`rot=0`) | Panel Drill | Keepout OD |
| --- | --- | --- | --- | --- | --- |
| **3.5mm Mono Jack** | QingPu `WQP-WQP518MA` (`WQP-PJ398SM`, Tayda `A-7896` + nut `A-7899`/`A-7900`) | `Connector_Audio:Jack_3.5mm_QingPu_WQP-PJ398SM_Vertical_CircularHoles` | `(0.00, +6.48 mm)` from Pad `S` | `6.2 mm` (PTH GND) | `9.5 mm` |
| **9mm Vertical Pot (`pot_9mm`)** | Alpha `RD901F-40-15R1-*` *(M7×0.75 metal bushing, `10.0 mm` body height, `15 mm` round shaft, Tayda `A-1841`..`A-1882`)* | `Eurorack_Custom:Potentiometer_Alpha_RD901F-40-00D_Single_Vertical_CircularHoles_MP` *(`9.6 mm` c-to-c `1.8 mm` `MP` drills grounded to `GND` via `Device:R_Potentiometer_MountingPin`)* | `(+7.50, +2.50 mm)` (`(+2.50, -7.50 mm)` at `rot=90°`, per `fp_circle`) | `7.2 mm` (PTH GND) | `11.0 mm` |
| **9mm Vertical Tall Trimmer (`pot_9mm_trimmer`)** | Tayda `RV9012NO-PA25B7.0-*` *(bushingless, `25 mm` black 40T plastic shaft, `~12.9 mm` protrusion above `12.1 mm` panel, `A-7784` `A100k`, `A-7791` `B100k`; no nut or knob)* | `Eurorack_Custom:Potentiometer_RV09AF_40_Single_Vertical_CircularHoles_MP` *(`8.8 mm` c-to-c `2.1 mm` `MP` drills grounded to `GND` via `Device:R_Potentiometer_MountingPin`)* | `(+7.00, +2.50 mm)` (`(+2.50, -7.00 mm)` at `rot=90°`, per `fp_circle`) | `6.8–7.0 mm` (NPTH) | `8.5 mm` |
| **Sub-Mini Toggle (`10-48`)** | Dailywell `2MS1T1B1M2QES` / Tayda `A-6087` | `Eurorack_Custom:SW_Toggle_SPDT_Dailywell_2MS1` | `(0.00, 0.00 mm)` | `5.2 mm` (PTH GND) | `8.2 mm` |
| **3mm THT LED** | Tayda `A-261` (`3 mm` diffused) or Tayda `A-1076` (2-pin R/G) | `LED_THT:LED_D3.0mm` | `(+1.27, 0.00 mm)` | `3.2 mm` (NPTH, body clearance; no bezel, restrained by rear LED flange) | `4.0 mm` |

- **Verified Tayda Electronics THT Sourcing Table** (all manual THT parts except `RH-5001` test points):
  - **9 mm Pots (`pot_9mm`, `RD901F-40-15R1-*`)**: `B1k` (`A-1841`, `RD901F-40-15R1-B1K`), `B5k` (`A-1859`, `RD901F-40-15R1-B5K`), `B10k` (`A-1847`, `RD901F-40-15R1-B10K` — non-detented; `A-8401` is the `-0CD` center-detent sibling), `B50k` (`A-1858`, `RD901F-40-15R1-B50K`), `B100k` (`A-1848`, `RD901F-40-15R1-B100K-00D`), `A100k` (`A-1855`, `RD901F-40-15R1-A100K`), `B250k` (`A-1843`, `RD901F-40-15R1-B250K`), `A500k` (`A-1661`, `RD901F-40-15R1-A500K`), `B1M` (`A-1882`, `RD901F-40-15R1-B1M`).
  - **9 mm Tall Trimmers (`pot_9mm_trimmer`, `RV9012NO-PA25B7.0-*`)**: `A100k` (`A-7784`, `RV9012NO-PA25B7.0-A100K-000-W3.0`), `B100k` (`A-7791`, `RV9012NO-PA25B7.0-B100K-000-W3.0`) — bushingless `25 mm` black 40T plastic shaft (`Ø6.0 mm`), no nut or knob required (`6.8–7.0 mm` NPTH panel hole).
  - **Jacks & Hardware**: Mono switched `WQP-WQP518MA` (`WQP-PJ398SM`, Tayda `A-7896`), Stereo TRS `WQP-WQP419GR` (`WQP-PJ366ST`, Tayda `A-7897`) — both sold without nuts, pair with Tayda `A-7899` (hex) or `A-7900` (knurled).
  - **Switches & LEDs**: SPDT `10-48` toggle (`A-6087`), `12×12×7.3 mm` tact (`A-4812`, `TS-1112F`) + red round cap (`A-4819`), `3 mm` unipolar diffused LED (`A-261`), `3 mm` bipolar R/G LED (`A-1076`).
  - **B.Cu THT Film Caps, Bulk Electrolytics, Power Header & Fallback**: `47µF / 35V` radial aluminum electrolytic (`A-6764`, AISHI `EWH1VM470D11OT`, `5 × 11 mm`, `2.0 mm` pitch, `105°C`), `100µF / 35V` radial aluminum electrolytic (`A-987`, JB Capacitors `JRB1V101M02500630120000B`, `6.3 × 11 mm`, `2.5 mm` pitch, `105°C`; Combined unit shared entry), `WIMA MKS2` `1µF` (`A-933` `63V 5%` / alts `A-8409`, `A-4755` `63V 5%`), `WIMA MKS2` `220nF` (`A-934` `63V 5%`), `2×5` `2.54 mm` shrouded IDC box header (`A-2939`, LCSC alt `C53207560`), KEC `BC548B` TO-92 (`A-141`, DNP Snare avalanche fallback).
  - **Test Points (`RH-5001`)**: Ronghe `RH-5001` (`LCSC C5199801`) / Keystone `5001` are **not stocked at Tayda** (optional DNP; unstuffed `1.0 mm` PTH holes or Tayda wire/pin loops work as bench alternatives).
- **Potentiometer Taper Substitution Rule**: If a scarce 9 mm vertical taper (`B1M`, `A500k`, `B250k`) lacks reliable stock, the **Voice**'s **Design spec** may authorize equivalent RC rescaling (e.g., scaling pot resistance down while scaling the paired timing capacitor up) to preserve the original time constants.

### 6.3 `B.Cu` SMD Baseline & Analog-Sensitive Exceptions

- **General Passives**: `0603` `1%` thick-film (or thin-film where `1%` precision is marked) resistors and `0603` X7R decoupling/non-critical capacitors; prefer JLCPCB Basic parts for single-sided `B.Cu` PCBA.
- **Power Resistors**: `1206` `0.25 W` for `10Ω` rail series resistors.
- **Audio, Filter & Timing Capacitors**:
  - `<= 33 nF` (plus Hi-Hat `100 nF` oscillator caps if C0G-feasible): **`0805`/`1206` C0G/NP0 (`50V`, `5%`)** SMD MLCCs to eliminate Class-II DC-bias collapse, drift, and piezoelectric microphonics.
  - `220 nF – 470 nF` DC-only envelope caps: `1206`/`1210` `50V` X7R (or THT `5.0 mm` film where noted in the **Design spec**).
  - `1 µF` audio/envelope film capacitors: keep **THT `5.0 mm` box film** (e.g., WIMA MKS2 `50V/63V`) on `B.Cu`/`F.Cu` or document validated alternatives in the **Design spec**.
- **Semiconductors**: `SOIC-14` (`TL074H`, fallback `TL074`), `SOT-23` (`BC848B`/`BC858B` — explicit `B` bin MPNs), `SOD-323` (`1N4148W`), `SOT-23` (`BAT54S`), `SOD-123` (`B5819W`/`SS14`). Analog-sensitive parts (`VT2` Snare avalanche noise, `VT12` FM Drum VCA, `CD40106BM` Hi-Hat) receive explicit per-**Voice** mitigations/fallbacks in their **Design spec**.

### 6.4 Test Points (`RH-5001` / Keystone `5001` THT Loops)

- **Standard Part**: Ronghe **`RH-5001`** (LCSC **`C5199801`**, black nylon base + silver-plated phosphor bronze loop; direct Keystone `5001` form-fit-function equivalent; optional Keystone `5000–5004` color variants share the same footprint).
- **KiCad Footprint**: `TestPoint:TestPoint_Keystone_5000-5004_Miniature` (`2.0 mm` circular pad, `1.0 mm` PTH drill, `2.80 mm` silk OD, `3.30 mm` courtyard OD, `~4.7 mm` height above PCB — clears `~9 mm` shrouded `J_PWR`).
- **Mounting & CPL**: Mounted on **`B.Cu`** (rear-accessible in a powered Eurorack skiff for oscilloscope probe hooks) and marked **`DNP` / excluded from the JLCPCB SMD CPL** (THT; even left unstuffed, the `1.0 mm` PTH hole remains probeable).
- **Placement & Silkscreen**: Because the `1.0 mm` PTH pad spans both copper layers, place every `RH-5001` footprint clear of `F.Cu` panel controls (jacks, pots, switches, LEDs) during Stage 1 placement. Label every test point on `B.SilkS` with its functional signal name (`+12V`, `-12V`, `GND`, `TRIG`, `BODY`, `NOISE`, etc.).
- **Mandatory Baseline & Placement Sanity Rule**: Every **Standalone module** includes `RH-5001` loops on:
  - **Power & Reference**: **`TP_P12`** (`+12V` post-filter rail), **`TP_N12`** (`-12V` post-filter rail), and **`TP_GND`** (`GND` dedicated scope ground-clip loop).
  - **Shared Trigger / Accent Path**: **`TP1`** (`TRIG_COMP_OUT`) and **`TRIG_PULSE`** (accent-scaled trigger buffer output).
  - **Voice-Specific Signal Nodes**: Preserve the **Reference schematic**'s `TP1`–`TPn` numbering for traceability and add `RH-5001` loops on low-impedance op-amp outputs, buffered envelopes, filter outputs, and calibration nodes wherever mechanically sane. **Avoid** placing test points directly on high-impedance sensitive nodes (such as bridged-T summing nodes `T_MID` / `*_INV_IN` or the raw `VT2` avalanche emitter) where a `10 MΩ / 15 pF` scope probe loads or detunes the circuit.

---

## 7. Staged Interactive PCB Layout, Silkscreen Adaptation & Mandatory Markings

Following and extending the workflow proven in `EnvelopeFollowerWithSkewLimiter`, every **Standalone module** `layout.py` implements a **three-stage interactive PCB workflow**:

1. **Stage 1 — Placement (`--place-only` & `placement.json`)**:
   - Place the `108.0 mm` board outline, `F.Cu` panel controls (aligned to front-panel ergonomics) with reserved `F.SilkS` zones for the module name/revision, `5.0 × 5.0 mm` JLCPCB QR code square, and GitHub URL, and major `B.Cu` parts (`J_PWR` with reserved `B.SilkS` **`-12V` indicator strip** clearance, bulk electrolytics, ICs, THT film caps, trimmers, and `B.Cu` THT `RH-5001` test points clear of `F.Cu` controls).
   - Render top and bottom **mm-ruler previews** for human inspection and guidance **before** running trace routing.
   - Support `--sync-placement` to pull manual KiCad GUI adjustments back into `placement.json`.
2. **Stage 2 — Route & Pour (Full Build)**:
   - Once major placement is approved, run automated trace routing, immediate `GND` stitching vias, `F.Cu`/`B.Cu` `GND` copper pours, and KiCad DRC (`--severity-all --refill-zones`), plus `analyze_pcb.py` and CPL DNP exclusion checks.
3. **Stage 3 — Interactive Silkscreen Adaptation (`silk_layout.json`)**:
   - Adopt the `EnvelopeFollowerWithSkewLimiter` `edit-silkscreen` pattern using board-local mm coordinates in `silk_layout.json`:
     - `--silk-only`: fast (~1 s) in-place silkscreen restamp preserving copper, zones, and vias.
     - `--sync-silk`: capture manual KiCad GUI label moves back into `silk_layout.json` before re-running generators.
     - `--show-silk <REF>` and `--check-silk`: targeted inspection and strict tether/overlap/keepout checks (`silk_annotator.py --inspect`).
     - Zoomed cropped and full-side **mm-ruler 3D previews** on `F.SilkS` and `B.SilkS`.

### Mandatory Markings on Mainboard `F.SilkS` and Faceplate `B.SilkS`

Every **Standalone module** must include all three of the following markings on the **mainboard front silkscreen (`F.SilkS`)** and mirrored on the **back of the faceplate (`B.SilkS`)** (never placing the URL or QR code square on the faceplate front):

1. **Module Name & Revision**: e.g., `Kick Drum v1.0` on mainboard `F.SilkS`, and mirrored module name + revision + HP width on faceplate `B.SilkS`.
2. **`5.0 × 5.0 mm` Solid White JLCPCB QR Code Square** (`qr_rects` filled white silkscreen square with copper/via/track keepout beneath), replacing legacy `JLCJLCJLCJLC` text.
3. **GitHub Repository URL**: `github.com/domesticmouse/konstruct-8-modules`.

---

## 8. Front Panel Artwork & Fabrication Convention

All five **Standalone modules** standardize on the custom SVG faceplate pipeline from `EnvelopeFollowerWithSkewLimiter`:

- **Blank-Front + Spec Generation**: Invoke `eurorack-panel` with `--blank-front` and `--spec-md kicad/panel_svg_spec.md` so the panel PCB starts with zero `F.SilkS` clutter while generating a 1:1 mm coordinate and keepout specification.
- **Front Faceplate Artwork (`panel_art/` 1:1 mm Plain SVGs)**:
  - The front of the faceplate (`F.SilkS` / `F.Mask`) carries **only** the face of the faceplate (user-facing artwork and labels — never the GitHub URL or JLCPCB QR code square):
  - `front_silkscreen.svg` → `F.SilkS` (unified `KONSTRUCT-8` series styling; faceplate module titles `KICK`, `SNARE`, `HI-HAT`, `FM DRUM`, `MIXER`; `TRIG` / `ACC` / `OUT` I/O labels; dial ticks; polarity markers).
  - `front_soldermask.svg` → `F.Mask` (exposed ENIG gold copper accents obeying `>= 0.60 mm` edge pullback and `>= 0.20 mm` `F.SilkS` clearance).
  - Imported deterministically into `*_panel.kicad_pcb` at Scale `1.0` via `panel_art/import_svgs_to_kicad.py` (paths-only Plain SVG with `(0, 0) → (panel_w, 128.50)` registration frame, ungrouped and deleted before zone refill and DRC).
- **Finish & Shielding**: **`1.6 mm` Matte Black FR4**, **White silkscreen**, **ENIG gold** surface finish, solid grounded `F.Cu`/`B.Cu` `GND` shield planes, tented `F.Mask` front over jack/pot/switch cutouts, and exposed `B.Mask` annular grounding rings on the rear.
- **Back-Face Metadata (`B.SilkS`)**: Mirrored module name, revision + HP width, `github.com/domesticmouse/konstruct-8-modules`, and the `5.0 × 5.0 mm` solid white JLCPCB QR square sit on the **back** of the faceplate (`B.SilkS`), all clear of `B.Mask` pads, M3 slots, and edges.

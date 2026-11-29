# Konstruct-8 Snare Drum (`snare_drum`) Schematic Verification Review

**Project:** Konstruct-8 Snare Drum (`v1.0`, KiCad `10.0.1`, 1 A3 sheet)  
**Scope:** Schematic-stage `/kicad` verification for Wayfinder ticket `#20` (pre-PCB layout; PCB/Gerber/EMC/thermal checks run after [#25](https://github.com/domesticmouse/konstruct-8-rebuild/issues/25))  
**Analyzers Run:** `analyze_schematic.py` (`--analysis-dir modules/snare-drum/analysis/`), `inspect_schematic_inputs.py --verify`, `kicad-cli sch erc --severity-all`, SKiDL `ERC()`, and LCSC datasheet sync (`sync_datasheets_lcsc.py`).

---

## Summary & Verdict

**PASS (Schematic Stage Ready for PCB Layout `#25`)** — `0` errors and `0` warnings across SKiDL `ERC()`, `kicad-cli sch erc --severity-all`, and `analyze_schematic.py` (`57` info findings, `98.2%` provenance coverage, run `2026-11-30_0618`). All `111` unique components (`115` non-power schematic symbol instances) and `61` netlist pin-groups (`64` schematic nets including power, `370` wires) match `snare_drum.net` at **100% parity**, with `0` `PWR_FLAG` leaks in `.net` / `_bom.xml` / `_jlcpcb_bom.csv`.

---

## Component & BOM Verification

- **Raw `.kicad_sch` Symbol Count:** `115` non-power `(symbol (lib_id ...))` instances + `75` power/flag symbols (`#PWR*` / `#FLG*`) = `111` unique components (`U1` and `U2` expand across op-amp/power units).
- **JLCPCB SMT BOM (`snare_drum_jlcpcb_bom.csv`):** `31` grouped SMD rows (`86` SMD parts, with `C2`–`C5`, `C8`, `C9` `100nF 50V X7R` unified on `C_0603_1608Metric` / `C14663`). All `25` THT/panel/DNP components (`C10`, `VT2_THT`, `J_PWR`, `R1–R5`, `XS1–XS5`, `SW1`, `D_TRIG`, and `10× TP*` `RH-5001`) are excluded from the SMD CPL (`exclude_from_pos_files = True`); `VT2_THT` and all `10× TP*` carry `dnp = True` and `exclude_from_bom = True`.
- **MPN & Datasheet Sync:** `45/45` unique parts (`100.0%` MPN coverage, `100/100` BOM components locked) carry MPNs, including `C10` (`MKS2C041001F00JSSD`, Tayda `A-933`, alts `A-8409`/`A-4755`), `SW1` (`TS-1112F`, Tayda `A-4812` + `A-4819` red cap), `D_TRIG` (`A-261`), `R1–R5` (`Alpha RD901F-40-15R1-*`), and `XS1–XS5` (`WQP-WQP518MA` / `WQP-PJ398SM`, Tayda `A-7896`); `33` LCSC datasheets are synced to `modules/snare-drum/kicad/datasheets/`.

---

## Pinout, Polarity & Connectivity Cross-Verification

All active semiconductors, power header, trimmer, and polarized capacitors were cross-checked directly against the synced LCSC PDFs and `snare_drum.kicad_sch`:

| Ref | Part / MPN | Datasheet Cited | Verified Pin-to-Net Mapping | Status |
| --- | --- | --- | --- | --- |
| `U1`, `U2` | `TL074H` / `TL074HIDR` | TI `SLOS080W` (`datasheets/TL074HIDR_*.pdf`) | `4=VCC+ (+12V)`, `11=VCC- (-12V)`, `U1A–U1D` & `U2A–U2D` match `docs/specs/snare-drum.md` | **Verified (datasheet + raw)** |
| `VT1`, `VT5` | `BC858B` (`SOT-23`) | Fairchild `BC856-BC860` Rev B (`datasheets/BC858B_*.pdf`) | `1=B`, `2=E`, `3=C` (`VT1`: `B=ACC_BASE`, `E=ACC_EMIT`, `C=GND`; `VT5`: `B=SNAPPY_CV_BASE`, `E=SNAPPY_EMIT`, `C=GND`) | **Verified (datasheet + raw)** |
| `VT2`, `VT3`, `VT4`, `VT6` | `BC848B` (`SOT-23`) | Hottech `BC848` (`datasheets/BC848B_*.pdf`) | `1=B`, `2=E`, `3=C` (`VT2` reverse-breakdown: `B=GND`, `E=NOISE_RAW`, `C=NC` intentional) | **Verified (datasheet + raw)** |
| `VT2_THT` | `BC548B` (`TO-92_Inline`, DNP) | `Transistor_BJT:BC548` (`extends Q_NPN_CBE`) | `1=C (NC)`, `2=B (GND)`, `3=E (NOISE_RAW)` parallel fallback | **Verified (raw)** |
| `VD4`, `VD6`, `VD_TCV` | `BAT54S` / `BAT54SLT1G` (`SOT-23`) | Diodes Inc `DS11005` Rev 35-2 (`datasheets/BAT54SLT1G_*.pdf`) | `1=A1 (GND)`, `2=K2 (+12V)`, `3=COM` (`ACC_BASE`, `SNAPPY_CV_BASE`, `TUNE_CV_BUF_IN`) | **Verified (datasheet + raw)** |
| `VD1`, `VD2` | `B5819W` (`SOD-123`) | JCET `B5819W` (`datasheets/B5819W_*.pdf`) | `VD1`: `2=A (PWR_IN_POS)`, `1=K (PWR_PROT_POS)`; `VD2`: `1=K (PWR_IN_NEG)`, `2=A (PWR_PROT_NEG)` | **Verified (datasheet + raw)** |
| `VD3`, `VD5`, `VD7`–`VD11` | `1N4148WS` (`SOD-323`) | JCET `1N4148WS` (`datasheets/1N4148WS_*.pdf`) | `1=K`, `2=A` across differentiators, clamps, envelopes, VCA, and LED stretcher | **Verified (datasheet + raw)** |
| `RV_NOISE` | `50k` / `JER33X-1-54` (`TC33X`) | JIERR `33X series` (`datasheets/JER33X-1-54_*.pdf`) | `3=NOISE_R18_TRIM` (via `R18A` `10k`), `1,2=GND` (`60k–10k` rheostat, `17.7×–101×`, CW = higher gain) | **Verified (datasheet + raw)** |
| `J_PWR` | `IDC2.54-2*5PZ` (`2×5`) | JXTCONN `IDC2.54-2*NPZ` (`datasheets/IDC2.54-2_5PZ_*.pdf`) | `1,2=PWR_IN_NEG`, `3..8=GND`, `9,10=PWR_IN_POS` | **Verified (datasheet + raw)** |
| `C6`, `C7` | `47uF/35V` (`CP_Elec_6.3x5.4`) | Polarized net check (raw `.kicad_sch`) | `C6.1 (+)=+12V`, `C6.2 (-)=GND`; `C7.1 (+)=GND`, `C7.2 (-)=-12V` | **Verified (raw)** |

---

## Intentional Analog Notes & Skipped Analyses

- **Avalanche Breakdown (`VT2` / `VT2_THT`) & Accent `VEBO`:** `VT2` intentionally operates in reverse emitter-base avalanche breakdown (`+12V` via `R15 = 100k`, `C=NC`) with parallel DNP `TO-92` site `VT2_THT` and `RV_NOISE` gain trim per `docs/specs/snare-drum.md`.
- **Skipped Downstream Analyses (Expected at Schematic Stage):**
  - **PCB / Cross-Analysis / EMC / Thermal / Gerber (`analyze_pcb.py`, `cross_analysis.py`, `analyze_emc.py`, `analyze_thermal.py`, `analyze_gerbers.py`):** Deferred until Snare Drum PCB layout (`#25`) and fabrication export (`#30`).
  - **SPICE Simulation:** Skipped (`ngspice` / `ltspice` / `xyce` not installed in environment).
  - **Lifecycle Audit (`--lifecycle`):** Not run at schematic stage (`LC-007`).

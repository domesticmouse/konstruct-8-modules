# Konstruct-8 Hi-Hat (`hi_hat`) Schematic Verification Review

**Project:** Konstruct-8 Hi-Hat (`v1.0`, KiCad `10.0.1`, 1 A3 sheet)  
**Scope:** Schematic-stage `/kicad` verification for Wayfinder ticket `#21` (pre-PCB layout; PCB/Gerber/EMC/thermal checks run after [#26](https://github.com/domesticmouse/konstruct-8-rebuild/issues/26))  
**Analyzers Run:** `analyze_schematic.py` (`--analysis-dir modules/hi-hat/analysis/`), `inspect_schematic_inputs.py --verify`, `kicad-cli sch erc --severity-all`, SKiDL `ERC()`, and LCSC datasheet sync (`sync_datasheets_lcsc.py`).

---

## Summary & Verdict

**PASS (Schematic Stage Ready for PCB Layout `#26`)** — `0` errors and `0` warnings across SKiDL `ERC()`, `kicad-cli sch erc --severity-all`, and `analyze_schematic.py` (run `2026-11-30_0634`: `61` info findings, `98.4%` provenance coverage). All `117` unique components (`127` raw non-power schematic symbol instances; `204` total symbols including `77` `power:*` instances; `361` wires) and `66` netlist pin-groups (`67` schematic nets including `NC`) match `hi_hat.net` at **100% parity**, with `0` `PWR_FLAG` leaks in `.net` / `_bom.xml` / `_jlcpcb_bom.csv`.

---

## Component & BOM Verification

- **Raw `.kicad_sch` Symbol Count:** `127` non-power `(lib_id ...)` instances + `77` power symbols (`#PWR*` / `#FLG*`) = `117` unique components (`U1` expands to `5` units: `4` op-amp units + `1` power unit; `DD1` expands to `7` units: `6` Schmitt inverter units + `1` power unit; `117 + 4 + 6 = 127`).
- **JLCPCB SMT BOM (`hi_hat_jlcpcb_bom.csv`):** `39` grouped SMD rows (`94` SMD parts); all `100nF 50V X7R` entry and IC decoupling caps (`C8, C14, C15, C17, C18`) are unified on `0603` (`C14663`, `CC0603KRX7R9BB104`), while `C1–C6` remain `1206` `50V` C0G `100nF`. All `23` THT/panel/DNP components (`C16`, `J_PWR`, `R1–R4`, `XS1–XS5`, `SW1`, `D_TRIG`, and `10× TP*` `RH-5001`) are excluded from the SMD CPL (`exclude_from_pos_files = True`); all `10× TP*` (`TP1–TP7`, `TP_P12`, `TP_N12`, `TP_GND`) carry `dnp = True` (`(dnp yes)` in `.kicad_sch`) and `exclude_from_bom = True` (`(in_bom no)` in `.kicad_sch`).
- **MPN & Datasheet Sync:** `51/51` unique parts (`100%`, `missing_mpn: []`, `107/107` BOM lock) carry MPNs, including `D_TRIG` (`A-261`), `SW1` (`TS-1112F` / Tayda `A-4812` paired with `A-4819` red round cap, `12.0 mm` NPTH cutout), and Alpha `RD901F-40-15R1-*` pots; `41` LCSC datasheets were synced to `modules/hi-hat/kicad/datasheets/`, with manual THT film/panel parts (`MKS2C041001F00`, `A-261`, `3× Alpha RD901F-40-15R1-*` pots, `TS-1112F`, `WQP-PJ398SM`) covered by `shared/circuits/parts.py` catalog specs.
- **TI `CD40106BM` Lock:** `DD1` is locked to Texas Instruments `CD40106BM96` (`LCSC C38184`, `SOIC-14`), with `R11 = 51k` guaranteeing `DD1_VDD_min >= 3.23 V` (inside the TI `CD40106B` `3 V – 18 V` datasheet operating range; `74HC14` prohibited). Note that the inherited KiCad stock symbol `4xxx:40106` carries a default `Datasheet` property URL pointing to Nexperia `HEF40106B.pdf`, while the authoritative BOM fields (`LCSC=C38184`, `MPN=CD40106BM96`, `Manufacturer=Texas Instruments`) and synced datasheet (`datasheets/CD40106BM96_*.pdf`) enforce the TI `CD40106BM` family.

---

## Pinout, Polarity & Connectivity Cross-Verification

All active semiconductors, power header, and polarized capacitors were cross-checked directly against the synced datasheets and `hi_hat.kicad_sch` / `schematic.json`:

| Ref | Part / MPN | Datasheet Cited | Verified Pin-to-Net Mapping | Status |
| --- | --- | --- | --- | --- |
| `DD1` | `CD40106BM` / `CD40106BM96` (`SOIC-14`) | TI `SCHS097D` (`datasheets/CD40106BM96_*.pdf`) | `14=VDD (DD1_VDD)`, `7=VSS (GND)`, `1/2`, `3/4`, `5/6`, `9/8`, `11/10`, `13/12` match `Osc 1–6` | **Verified (datasheet + raw)** |
| `U1` | `TL074H` / `TL074HIDR` (`SOIC-14`) | `datasheets/TL074HIDR_*.pdf` | `4=V+ (+12V)`, `11=V- (-12V)`, `U1A` (`1–3` MFB BPF), `U1B` (`5–7` Tune Diff), `U1C` (`8–10` HPF), `U1D` (`12–14` Trig Comp) | **Verified (datasheet + raw)** |
| `VT1`, `VT2`, `VT4`, `VT6`, `VT7` | `BC848B` (`SOT-23`) | Hottech `BC848B` (`datasheets/BC848B_*.pdf`) | `1=B`, `2=E`, `3=C` (`VT1` `DD1_VDD` follower, `VT2` VCA, `VT4` `TRIG_PULSE`, `VT6` `ENV_BUF_OUT`, `VT7` `D_TRIG` current sink) | **Verified (datasheet + raw)** |
| `VT3`, `VT5` | `BC858B` (`SOT-23`) | `datasheets/BC858B_*.pdf` | `1=B`, `2=E`, `3=C` (`VT3`: `B=ACC_BASE`, `E=ACC_EMIT`, `C=GND`; `VT5`: `B=DECAY_CV_BASE`, `E=DECAY_EMIT`, `C=GND`) | **Verified (datasheet + raw)** |
| `VD5`, `VD7`, `VD_TCV` | `BAT54S` / `BAT54SLT1G` (`SOT-23`) | `datasheets/BAT54SLT1G_*.pdf` | `1=A1 (GND)`, `2=K2 (+12V)`, `3=COM` (`ACC_BASE`, `DECAY_CV_BASE`, `TUNE_DIFF_NEG`) | **Verified (datasheet + raw)** |
| `VD2`, `VD3` | `B5819W SL` (`SOD-123`) | `datasheets/B5819W_SL_*.pdf` | `VD2`: `2=A (PWR_IN_POS)`, `1=K (PWR_PROT_POS)`; `VD3`: `1=K (PWR_IN_NEG)`, `2=A (PWR_PROT_NEG)` | **Verified (datasheet + raw)** |
| `VD1`, `VD4`, `VD6`, `VD8–VD11` | `1N4148WS` (`SOD-323`) | `datasheets/1N4148WS_*.pdf` | `1=K`, `2=A` across `VDD_CTRL` clamp, differentiators/OR, VCA (`VD6.K=VCA_COL`, `VD6.A=VCA_OUT`), envelope, LED stretcher | **Verified (datasheet + raw)** |
| `J_PWR` | `IDC2.54-2*5PZ` (`2×5`) | `datasheets/IDC2.54-2_5PZ_*.pdf` | `1,2=PWR_IN_NEG`, `3..8=GND`, `9,10=PWR_IN_POS` | **Verified (datasheet + raw)** |
| `C12`, `C13` | `47uF/35V` (`CP_Elec_6.3x5.4`) | Polarized net check (`schematic.json` + raw `.kicad_sch`) | `C12.1 (+)=+12V`, `C12.2 (-)=GND`; `C13.1 (+)=GND`, `C13.2 (-)=-12V` | **Verified (raw)** |

---

## Errata, Combined-Unit Reuse & Skipped Analyses

- **Locked Errata & Spec Compliance:** `R2` (`TUNE CV`) permanently set to `B10k`; production `EDUHHAT2.sch` BPF values (`C9=C11=330pF`, `R26=820k`, `R3=B10k`) preserved; `R11=51k` (`DD1_VDD_min >= 3.23V`); `1206` `50V` C0G `100nF` oscillator caps (`C1–C6`); `C16` `1µF` THT WIMA MKS2 box film (`MKS2C041001F00`); `ACC` normalled to `+12V` via `R50=100k`; `DECAY CV` and `TUNE CV` normalled to `GND`.
- **Combined-Unit Smoke Test (`hi_hat_voice`):** Verified in-memory with `ref_prefix="H_"`, `acc_norm_in`, `acc_tip_out`, `audio_out_pre`, and `test_points={"trig_pulse": "TP_H_TRIG", "dd1_vdd": "TP_H_VDD", "hp_out": "TP_H_OUT"}` (`100` parts, SKiDL `ERC()` `0` errors / `0` warnings).
- **Skipped Downstream Analyses (Expected at Schematic Stage):**
  - **PCB / Cross-Analysis / EMC / Thermal / Gerber (`analyze_pcb.py`, `cross_analysis.py`, `analyze_emc.py`, `analyze_thermal.py`, `analyze_gerbers.py`):** Deferred until Hi-Hat PCB layout (`#26`) and fabrication export (`#32`).
  - **SPICE Simulation:** Skipped (`ngspice` / `ltspice` / `xyce` not installed in environment).
  - **Lifecycle Audit (`--lifecycle`):** Not run at schematic stage.

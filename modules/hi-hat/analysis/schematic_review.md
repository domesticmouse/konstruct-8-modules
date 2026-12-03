# Konstruct-8 Hi-Hat (`hi_hat`) Schematic Verification Review

**Project:** Konstruct-8 Hi-Hat (`v1.0`, KiCad `10.0.1`, 1 A3 sheet)  
**Scope:** Schematic-stage `/kicad` verification for Wayfinder ticket `#18` (pre-PCB layout; PCB/Gerber/EMC/thermal checks run after [#23](https://github.com/domesticmouse/konstruct-8-modules/issues/23))  
**Analyzers Run:** `analyze_schematic.py` (`--analysis-dir modules/hi-hat/analysis/`), `inspect_schematic_inputs.py --verify`, `kicad-cli sch erc --severity-all`, SKiDL `ERC()`, and LCSC datasheet sync (`sync_datasheets_lcsc.py`).

---

## Summary & Verdict

**PASS (Schematic Stage Ready for PCB Layout `#23`)** — `0` errors and `0` warnings across SKiDL `ERC()`, `kicad-cli sch erc --severity-all`, and `analyze_schematic.py` (`61` info findings, `10` DNP parts, `0` footprint-filter warnings). All `117` unique components (`127` raw non-power schematic symbol instances; `204` total symbols including `77` `power:*` instances; `361` wires) and `66` netlist pin-groups (`67` schematic nets including `NC`) match `hi_hat.net` at **100% parity**, with `0` `PWR_FLAG` leaks in `.net` / `_bom.xml` / `_jlcpcb_bom.csv`.

---

## Component & BOM Verification

- **Raw `.kicad_sch` Symbol Count:** `127` non-power `(lib_id ...)` instances + `77` power symbols (`#PWR*` / `#FLG*`) = `117` unique components (`U1` expands to `5` units: `4` op-amp units + `1` power unit; `DD1` expands to `7` units: `6` Schmitt inverter units + `1` power unit; `117 + 4 + 6 = 127`).
- **JLCPCB SMT BOM (`hi_hat_jlcpcb_bom.csv`):** `38` grouped SMD rows (`92` SMD parts); all `100nF 50V X7R` entry and IC decoupling caps (`C8, C14, C15, C17, C18`) are unified on `0603` (`C14663`, `CC0603KRX7R9BB104`), `R_LED_C` `330R` uses JLCPCB Basic `0603WAF3300T5E` (`C23138`), while `C1–C6` remain `1206` `50V` C0G `100nF`. All `25` THT/panel/DNP components (`C12`, `C13` THT radial `47µF/35V` `CP_Radial_D5.0mm_P2.00mm`, `C16`, `J_PWR`, `R1–R4`, `XS1–XS5`, `SW1`, `D_TRIG`, and `10× TP*` `RH-5001`) are excluded from the SMD CPL (`exclude_from_pos_files = True`); all `10× TP*` (`TP1–TP7`, `TP_P12`, `TP_N12`, `TP_GND`) carry `dnp = True` (`(dnp yes)` in `.kicad_sch`) and `exclude_from_bom = True` (`(in_bom no)` in `.kicad_sch`).
- **MPN & Datasheet Sync:** `51/51` unique parts (`100%`, `missing_mpn: []`, `107/107` BOM lock) carry MPNs, including `C12`/`C13` (`47uF/35V` THT radial, Tayda `A-6764`), `C16` (`MKS2C041001F00JSSD`), `D_TRIG` (`A-261`), `SW1` (`TS-1112F` / Tayda `A-4812` paired with `A-4819` red round cap, `12.0 mm` NPTH cutout), and Alpha `RD901F-40-15R1-*` pots; shared component datasheets are indexed in `modules/datasheets/manifest.json`, with manual THT film/panel parts (`MKS2C041001F00JSSD`, `A-261`, `3× Alpha RD901F-40-15R1-*` pots, `TS-1112F`, `WQP-PJ398SM`) covered by `shared/circuits/parts.py` catalog specs.
- **TI `CD40106BM` Lock:** `DD1` is locked to Texas Instruments `CD40106BM96` (`LCSC C38184`, `SOIC-14`), with `R11 = 51k` guaranteeing `DD1_VDD_min >= 3.23 V` (inside the TI `CD40106B` `3 V – 18 V` datasheet operating range; `74HC14` prohibited). `DD1`'s `Datasheet` property points directly to `https://www.ti.com/lit/ds/symlink/cd40106b.pdf`, the embedded `4xxx:40106` symbol matches KiCad 10's `4xxx.kicad_sym` verbatim (`0` ERC `lib_symbol_mismatch` warnings under `--severity-all`, with only a benign `DIP?14*` vs. `SOIC-14` `footprint_filter_warnings` advisory in `analyze_schematic.py`), and the shared cache (`modules/datasheets/TI_CD40106BM_Hex_Schmitt_Trigger.pdf`) holds TI `SCHS097D`.

---

## Pinout, Polarity & Connectivity Cross-Verification

All active semiconductors, power header, and polarized capacitors were cross-checked directly against the shared datasheets in `modules/datasheets/` and `hi_hat.kicad_sch` / `schematic.json`:

| Ref | Part / MPN | Datasheet Cited | Verified Pin-to-Net Mapping | Status |
| --- | --- | --- | --- | --- |
| `DD1` | `CD40106BM` / `CD40106BM96` (`SOIC-14`) | TI `SCHS097D` (`modules/datasheets/TI_CD40106BM_Hex_Schmitt_Trigger.pdf`) | `14=VDD (DD1_VDD)`, `7=VSS (GND)`, `1/2`, `3/4`, `5/6`, `9/8`, `11/10`, `13/12` match `Osc 1–6` | **Verified (datasheet + raw)** |
| `U1` | `TL074H` / `TL074HIDR` (`SOIC-14`) | TI `SLOS080W` (`modules/datasheets/TI_TL074H_Quad_OpAmp.pdf`) | `4=V+ (+12V)`, `11=V- (-12V)`, `U1A` (`1–3` MFB BPF), `U1B` (`5–7` Tune Diff), `U1C` (`8–10` HPF), `U1D` (`12–14` Trig Comp) | **Verified (datasheet + raw)** |
| `VT1`, `VT2`, `VT4`, `VT6`, `VT7` | `BC848B` (`SOT-23`) | Hottech `BC848B` (`modules/datasheets/Hottech_BC848B_NPN_SOT-23.pdf`) | `1=B`, `2=E`, `3=C` (`VT1` `DD1_VDD` follower, `VT2` VCA, `VT4` `TRIG_PULSE`, `VT6` `ENV_BUF_OUT`, `VT7` `D_TRIG` current sink) | **Verified (datasheet + raw)** |
| `VT3`, `VT5` | `BC858B` (`SOT-23`) | Changjiang `BC858B` (`modules/datasheets/Changjiang_BC858B_PNP_SOT-23.pdf`) | `1=B`, `2=E`, `3=C` (`VT3`: `B=ACC_BASE`, `E=ACC_EMIT`, `C=GND`; `VT5`: `B=DECAY_CV_BASE`, `E=DECAY_EMIT`, `C=GND`) | **Verified (datasheet + raw)** |
| `VD5`, `VD7`, `VD_TCV` | `BAT54S` / `BAT54SLT1G` (`SOT-23`) | Diodes Inc `DS11005` (`modules/datasheets/DiodesInc_BAT54S_Dual_Schottky.pdf`) | `1=A1 (GND)`, `2=K2 (+12V)`, `3=COM` (`ACC_BASE`, `DECAY_CV_BASE`, `TUNE_DIFF_NEG`) | **Verified (datasheet + raw)** |
| `VD2`, `VD3` | `B5819W` (`SOD-123`) | JCET `B5819W` (`modules/datasheets/JCET_B5819W_Schottky_SOD-123.pdf`) | `VD2`: `2=A (PWR_IN_POS)`, `1=K (PWR_PROT_POS)`; `VD3`: `1=K (PWR_IN_NEG)`, `2=A (PWR_PROT_NEG)` | **Verified (datasheet + raw)** |
| `VD1`, `VD4`, `VD6`, `VD8–VD11` | `1N4148WS` (`SOD-323`) | JCET `1N4148WS` (`modules/datasheets/JCET_1N4148WS_Switching_Diode_SOD-323.pdf`) | `1=K`, `2=A` across `VDD_CTRL` clamp, differentiators/OR, VCA (`VD6.K=VCA_COL`, `VD6.A=VCA_OUT`), envelope, LED stretcher | **Verified (datasheet + raw)** |
| `J_PWR` | `IDC2.54-2*5PZ` (`2×5`) | JXTCONN `IDC2.54-2*NPZ` (`modules/datasheets/JXTCONN_IDC2.54-2x5PZ_Power_Header.pdf`) | `1,2=PWR_IN_NEG`, `3..8=GND`, `9,10=PWR_IN_POS` | **Verified (datasheet + raw)** |
| `C12`, `C13` | `47uF/35V` (`CP_Radial_D5.0mm_P2.00mm`, Manual THT) | Polarized net check (`schematic.json` + raw `.kicad_sch`) | `C12.1 (+)=+12V`, `C12.2 (-)=GND`; `C13.1 (+)=GND`, `C13.2 (-)=-12V` | **Verified (raw)** |

---

## Errata, Combined-Unit Reuse & Skipped Analyses

- **Locked Errata & Spec Compliance:** `R2` (`TUNE CV`) permanently set to `B10k`; production `EDUHHAT2.sch` BPF values (`C9=C11=330pF`, `R26=820k`, `R3=B10k`) preserved; `R11=51k` (`DD1_VDD_min >= 3.23V`); `1206` `50V` C0G `100nF` oscillator caps (`C1–C6`); `C16` `1µF` THT WIMA MKS2 box film (`MKS2C041001F00JSSD`); `ACC` normalled to `+12V` via `R50=100k`; `DECAY CV` and `TUNE CV` normalled to `GND`.
- **Combined-Unit Smoke Test (`hi_hat_voice`):** Verified in-memory with `ref_prefix="H_"`, `acc_norm_in`, `acc_tip_out`, `audio_out_pre`, and `test_points={"trig_pulse": "TP_H_TRIG", "dd1_vdd": "TP_H_VDD", "hp_out": "TP_H_OUT"}` (`100` parts, SKiDL `ERC()` `0` errors / `0` warnings).
- **Skipped Downstream Analyses (Expected at Schematic Stage):**
  - **PCB / Cross-Analysis / EMC / Thermal / Gerber (`analyze_pcb.py`, `cross_analysis.py`, `analyze_emc.py`, `analyze_thermal.py`, `analyze_gerbers.py`):** Deferred until Hi-Hat PCB layout (`#23`) and fabrication export (`#29`).
  - **SPICE Simulation:** Skipped (`ngspice` / `ltspice` / `xyce` not installed in environment).
  - **Lifecycle Audit (`--lifecycle`):** Not run at schematic stage.

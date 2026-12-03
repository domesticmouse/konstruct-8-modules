# Konstruct-8 FM Drum (`fm_drum`) Schematic Verification Review

**Project:** Konstruct-8 FM Drum (`v1.0`, KiCad `10.0.1`, 1 A3 sheet)  
**Scope:** Schematic-stage `/kicad` verification for Wayfinder ticket `#19` (pre-PCB layout; PCB/Gerber/EMC/thermal checks run after [#24](https://github.com/domesticmouse/konstruct-8-modules/issues/24))  
**Analyzers Run:** `analyze_schematic.py` (`--analysis-dir modules/fm-drum/analysis/`), `inspect_schematic_inputs.py --verify`, `kicad-cli sch erc --severity-all`, SKiDL `ERC()`, and LCSC datasheet sync (`sync_datasheets_lcsc.py`).

---

## Summary & Verdict

**PASS (Schematic Stage Ready for PCB Layout `#24`)** — `0` errors across SKiDL `ERC()`, `kicad-cli sch erc --severity-all` (verified with global KiCad 10 library tables accessible: `0` violations total, `0` `lib_symbol_mismatch` warnings), `inspect_schematic_inputs.py --verify`, and `analyze_schematic.py` (`79` findings total — `78` info findings, `15` DNP parts, `0` footprint-filter warnings, and `1` expected heuristic warning `LR-001` on `D_TRIG` current-sink driver; see note below). All `154` unique components (`162` raw non-power schematic symbol instances; `243` total symbols including `81` `power:*` instances; `468` wires) and `90` netlist pin-groups (`91` schematic nets) match `fm_drum.net` at **100% parity**, with `0` `PWR_FLAG` leaks in `fm_drum.net`, `fm_drum_bom.xml`, or `fm_drum_jlcpcb_bom.csv`.

- **Expected Heuristic Note (`LR-001`):** `analyze_schematic.py` flags `D_TRIG` (`~45 mA` through `R_LED_C = 220R` from `+12V`) because its heuristic assumes a direct LED-to-ground connection (`(12V - 2V) / 220R`), whereas `D_TRIG` is actually driven by `VT14` (`BC848B`) configured as an emitter-degenerated current sink (`R_LED_E = 560R`, `R_LED_TOP = 10k` / `R_LED_BOT = 22k` divider), capping LED current at `~1.0 mA` unaccented and `~10.4 mA` accented per [`docs/specs/fm-drum.md`](../../../docs/specs/fm-drum.md).

---

## Component & BOM Verification

- **Raw `.kicad_sch` Symbol Count:** `162` non-power `(lib_id ...)` instances + `81` power symbols (`#PWR*` / `#FLG*`) = `154` unique components (`U1` and `U2` each expand to `5` units: `4` op-amp units + `1` power unit; `154 + 4 + 4 = 162`).
- **JLCPCB SMT BOM (`fm_drum_jlcpcb_bom.csv`):** `39` grouped SMD rows (`120` SMD parts); all `6×` `100nF 50V X7R` entry and IC decoupling caps (`C6, C7, C9, C10, C12, C13`) are unified on `0603` (`C14663`, `CC0603KRX7R9BB104`). All `34` THT/panel/DNP components (`C4`, `C5` THT radial `47µF/35V` `CP_Radial_D5.0mm_P2.00mm`, `C19`, `J_PWR`, `R1–R6`, `XS1–XS5`, `SW1–SW3`, `D_TRIG`, and `15× TP*` `RH-5001`) carry `exclude_from_pos_files = True` and are excluded from the SMD CPL; all `15× TP*` (`TP_P12`, `TP_N12`, `TP_GND`, `TP_TRIG`, `TP_ACC`, `TP1–TP9`, `TP_VCA`) carry `dnp = True` (`(dnp yes)` in `.kicad_sch`) and `exclude_from_bom = True` (`(in_bom no)` in `.kicad_sch`).
- **MPN & Datasheet Sync:** `56/56` unique parts (`100%`, `missing_mpn: []`, `139/139` BOM lock) carry MPNs, including `C4`/`C5` (`47uF/35V` THT radial, Tayda `A-6764`), `C19` (`MKS2C041001F00JSSD`), `D_TRIG` (`A-261`), `SW3` (`TS-1112F` / Tayda `A-4812` paired with `A-4819` red round cap, `12.0 mm` NPTH cutout), and Alpha `RD901F-40-15R1-*` pots; shared component datasheets are indexed in `modules/datasheets/manifest.json`, with manual THT film/panel hardware (`MKS2C041001F00JSSD`, `A-261`, `5× RD901F-40-15R1-*` pots, `2MS1T1B1M2QES`, `TS-1112F`, `WQP-PJ398SM`) covered by `shared/circuits/parts.py` catalog specs.
- **Explicit `B`-Bin `BC848B` & Trimmer `R61`:** All `9` NPN transistors (`VT2`, `VT3`, `VT6–VT8`, `VT10–VT12`, `VT14`) specify `BC848B` (`LCSC C181142`, Hottech, `SOT-23`), with `VT12` explicitly annotated `!! MUST BE BC848B !! Explicit B gain bin (hFE 200-450 @ 2mA)`. All `5` PNP transistors (`VT1`, `VT4`, `VT5`, `VT9`, `VT13`) specify `BC858B` (`LCSC C181148`, `SOT-23`). `R61` specifies Bourns `TC33X-2-104E` (`LCSC C719186`, `100k` `3×3 mm` SMD cermet trimmer).

---

## Pinout, Polarity & Connectivity Cross-Verification

All active semiconductors, power header, trimmer, and polarized capacitors were cross-checked directly against the shared datasheets in `modules/datasheets/` and `fm_drum.net` / `fm_drum.kicad_sch`:

| Ref | Part / MPN | Datasheet Cited | Verified Pin-to-Net Mapping | Status |
| --- | --- | --- | --- | --- |
| `U1` | `TL074H` / `TL074HIDR` (`SOIC-14`) | `modules/datasheets/TI_TL074H_Quad_OpAmp.pdf` | `4=+12V`, `11=-12V`; `U1A` (`1=VCO1_SQR`, `2=VCO1_TRI`, `3=VCO1_SCHMITT_POS`); `U1B` (`5=VCO2_SCHMITT_POS`, `6=VCO2_TRI`, `7=VCO2_SQR`); `U1C` (`8=VCO2_TRI`, `9=VCO2_INT_INV`, `10=VCO2_INT_POS`); `U1D` (`12=VCO1_INT_POS`, `13=VCO1_INT_INV`, `14=VCO1_TRI`) | **Verified (datasheet + netlist)** |
| `U2` | `TL074H` / `TL074HIDR` (`SOIC-14`) | `modules/datasheets/TI_TL074H_Quad_OpAmp.pdf` | `4=+12V`, `11=-12V`; `U2A` (`1=TRIG_RAW`, `2=TRIG_THRESH`, `3=TRIG_DIFF`); `U2B` (`5=DECAY_ENV`, `6=7=DECAY_ENV_BUF`); `U2C` (`8=DECAY_ENV_INV`, `9=DECAY_INV_SUM`, `10=GND`); `U2D` (`12=GND`, `13=VCA_SUM`, `14=VCA_OUT`) | **Verified (datasheet + netlist)** |
| `VT2, VT3, VT6–VT8, VT10–VT12, VT14` | `BC848B` (`SOT-23`) | `modules/datasheets/Hottech_BC848B_NPN_SOT-23.pdf` | `1=B`, `2=E`, `3=C`; `VT12` (`B=VCA_BASE`, `C=VCA_IN`, `E=VCA_SUM`); `VT14` (`B=LED_BASE`, `E=LED_EMIT`, `C=LED_CATH`) | **Verified (datasheet + netlist)** |
| `VT1, VT4, VT5, VT9, VT13` | `BC858B` (`SOT-23`) | `modules/datasheets/Changjiang_BC858B_PNP_SOT-23.pdf` | `1=B`, `2=E`, `3=C`; `VT1/VT5` (`C=GND`), `VT4` (`B=ACC_BASE`, `E=ACC_EMIT`, `C=GND`), `VT9` (`B=RM_BASE`, `E=RM_TOP`, `C=RM_OUT`), `VT13` (`B=DECAY_CV_BASE`, `E=DECAY_EMIT`, `C=GND`) | **Verified (datasheet + netlist)** |
| `VD_ACC`, `VD_DCV`, `VD_TCV` | `BAT54S` / `BAT54SLT1G` (`SOT-23`) | `modules/datasheets/DiodesInc_BAT54S_Dual_Schottky.pdf` | `1=A1 (GND)`, `2=K2 (+12V)`, `3=COM` (`ACC_BASE`, `DECAY_CV_BASE`, `TUNE_CV_CLAMP`) | **Verified (datasheet + netlist)** |
| `VD7`, `VD9` | `B5819W` (`SOD-123`) | `modules/datasheets/JCET_B5819W_Schottky_SOD-123.pdf` | `VD7`: `2=A (PWR_IN_POS)`, `1=K (PWR_PROT_POS)`; `VD9`: `1=K (PWR_IN_NEG)`, `2=A (PWR_PROT_NEG)` | **Verified (datasheet + netlist)** |
| `VD1–VD3, VD5, VD6, VD8, VD10–VD17, VD21, VD22, VD_LED` | `1N4148WS` (`SOD-323`) | `modules/datasheets/JCET_1N4148WS_Switching_Diode_SOD-323.pdf` | `1=K`, `2=A` across differentiators/OR (`VD1`, `VD21`, `VD22`), shaper/click (`VD13–VD16`), ring-mod bridge (`VD8`, `VD10–VD12`), envelopes/clamps (`VD2`, `VD3`, `VD5`, `VD6`, `VD17`, `VD_LED`) | **Verified (datasheet + netlist)** |
| `R61` | `TC33X-2-104E` (`100k`) | `modules/datasheets/Bourns_TC33_Trimmer_100k.pdf` | `1=DECAY_ENV_BUF`, `2=VCA_TRIM_WIPER` (`R56.2`), `3=DECAY_ENV_INV` | **Verified (datasheet + netlist)** |
| `J_PWR` | `IDC2.54-2*5PZ` (`2×5`) | `modules/datasheets/JXTCONN_IDC2.54-2x5PZ_Power_Header.pdf` | `1,2=PWR_IN_NEG`, `3..8=GND`, `9,10=PWR_IN_POS` | **Verified (datasheet + netlist)** |
| `C4`, `C5` | `47uF/35V` (`CP_Radial_D5.0mm_P2.00mm`, Manual THT) | Polarized net check (`fm_drum.net`) | `C4.1 (+)=+12V`, `C4.2 (-)=GND`; `C5.1 (+)=GND`, `C5.2 (-)=-12V` | **Verified (netlist)** |

---

## Errata, Combined-Unit Reuse & Skipped Analyses

- **Locked Errata & Spec Compliance:** `R22 = 3.3k` (`EDUFMD2.sch` value); all `6× 100nF` decoupling caps (`C6`, `C7`, `C9`, `C10`, `C12`, `C13`); `1%` `0603` VCO core resistors (`100k ×6`, `51k ×2`); `U2B`/`U2C` bipolar `±DECAY_ENV_BUF` VCA offset null with `100k` `B.Cu` SMD trimmer (`R61`) into `R56` (`1M`); `0805` C0G (`<= 15 nF`), `C3` `1206` `50V` X7R `470nF`, `C19` `1µF` WIMA MKS2 THT film (`MKS2C041001F00JSSD`); `ACC` normalled to `+12V` via `R64 = 100k`; `TUNE CV` (`R65 = 1k` + `VD_TCV`) and `DECAY CV` (`R59 = 1k` + `VD_DCV`) normalled to `GND`; `TP7` at buffered `U2B.7`; `TP_VCA` at `U2D.14`.
- **Combined-Unit Smoke Test (`fm_drum_voice`):** Verified in-memory with `ref_prefix="F_"`, `acc_norm_in`, `acc_tip_out`, `audio_out_pre`, and `test_points={"trig_acc": "TP_F_TRIG", "vco1_tri": "TP_F_VCO1", "decay_env_buf": "TP_F_ENV", "vca_out": "TP_F_VCA"}` (`133` parts, SKiDL `ERC()` `0` errors / `1` expected single-pin warning on stub net `HHAT_ACC_T`).
- **Skipped Downstream Analyses (Expected at Schematic Stage):**
  - **PCB / Cross-Analysis / EMC / Thermal / Gerber (`analyze_pcb.py`, `cross_analysis.py`, `analyze_emc.py`, `analyze_thermal.py`, `analyze_gerbers.py`):** Deferred until FM Drum PCB layout (`#24`) and fabrication export (`#31`).
  - **SPICE Simulation:** Skipped (`ngspice` / `ltspice` / `xyce` not installed in environment).
  - **Lifecycle Audit (`--lifecycle`):** Not run at schematic stage.

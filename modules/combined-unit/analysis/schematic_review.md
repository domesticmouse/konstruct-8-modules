# Combined Unit (54 HP) — Schematic Review & Verification

## Summary & Verdict

**Verdict:** **VERIFIED** (SKiDL circuit & 7-sheet hierarchical KiCad 10 schematic complete; 2-layer PCB layout and routing deferred to [Lay out, route, and copper-pour Combined unit 2-layer PCB (staged placement to DRC)](https://github.com/domesticmouse/konstruct-8-modules/issues/26)).

- **Circuit & Netlist (`circuit.py`):** Composes the five existing `@subcircuit` builders (`kick_drum_voice`, `snare_drum_voice`, `hi_hat_voice`, `fm_drum_voice`, `output_mixer_2`) with zero duplicated synthesis logic plus `combined_power_input` and `4×` `1k` `0603` internal normal-path isolation resistors (`R_NORM1–R_NORM4`). Generates **537** components across **298** multi-pin nets (`0` single-pin nets) with **0** SKiDL `ERC()` errors and **0** warnings, **0** `(lib "NO_LIB")` fallbacks, and **0** `PWR_FLAG` leaks in `combined_unit.net`, `combined_unit_bom.xml`, or `combined_unit_jlcpcb_bom.csv`.
- **KiCad 10 Schematic (`schematic.py`):** 7-sheet hierarchical A3 schematic (`combined_unit.kicad_sch` root + `combined_power`, `combined_kick`, `combined_snare`, `combined_hi_hat`, `combined_fm_drum`, `combined_mixer`) passes `inspect_schematic_inputs.py --verify` with **100% netlist parity** (**537** components, **298** nets) and **0** ERC errors / **0** warnings. `kicad-cli sch erc --severity-all --exit-code-violations` confirms **0** violations (`0` `lib_symbol_mismatch`, `0` `power_pin_not_driven`, `0` `unconnected_wire_endpoint`). Visual inspection of rendered pages from `combined_unit.pdf` confirms zero overlapping labels, wires, or title-block overflows.
- **KiCad Skill Analyzer (`analyze_schematic.py`, run `2026-11-30_0643`):** **0** errors, **0** warnings, **107** info notes across **537** components (**99** unique parts, **306** schematic nets including power-symbol nodes, **1819** wires, **8** no-connects), with **99.1%** provenance coverage (`high` trust level), **100%** MPN coverage (`missing_mpn: []`, `411/411` BOM lock), and `missing_footprint: []`.
- **Standalone Zero-Regression Check:** All five standalone `schematic.py` scripts (`kick-drum`, `snare-drum`, `hi-hat`, `fm-drum`, `output-mixer-2`) were re-executed after adding minimal backwards-compatible hooks and passed `verify_schematic()` with **0** ERC errors, **0** warnings, and **100%** netlist parity against their standalone `.net` files.

## Component & BOM Verification

- **Component Breakdown (537 total):**
  - **423 SMD assembled parts** grouped into **63 rows** in `combined_unit_jlcpcb_bom.csv`, every row carrying verified `Footprint` and `LCSC Part #` values:
    - Shared entry & star power: `VD_PWR_POS`, `VD_PWR_NEG` (`SS34`, `C8678` Basic `D_SMA`), `C_BULK_P`, `C_BULK_N` (`100uF/35V`, `C2836437` `CP_Elec_6.3x7.7`), `8×` `10R` `0.25W` `1206` (`C17903`, `K/S/H/F`), `4×` `10R` `0.5W` surge-rated `1206` (`C874067`, `MIX/HP`), `12×` `47uF/35V` electrolytics (`C2836440` `CP_Elec_6.3x5.4`), `14×` entry/branch `100nF` `0603` X7R (`C14663`, unifying all `33×` `100nF` X7R decoupling capacitors on `0603` `C14663`).
    - Active ICs (`10×`): `8×` `TL074H` (`TL074HIDR`, `C2878713`), `1×` `OPA1688IDR` (`M_U3`, `C206212`), `1×` `CD40106BM` (`H_DD1`, `CD40106BM96`, `C38184`).
    - Discrete semiconductors, trimmers & passives: `22×` `BC848B` (`C181142`), `8×` `BC858B` (`C181148`), `10×` `BAT54S` (`C19726`), `41×` `1N4148WS` (`C2128`), `S_RV_NOISE` (`50k`, `C48997890`), `F_R61` (`100k`, `C719186`), `4×` `R_NORM1–R_NORM4` (`1k` `0603`, `C21190`), plus all section C0G/X7R capacitors and `0603`/`1206` resistors.
  - **80 manual THT / panel components** excluded from JLCPCB SMT BOM/CPL (`exclude_from_pos_files=True`):
    - **73 panel elements**: `32×` Alpha 9 mm pots (`13× A100k`, `6× B100k`, `4× B250k`, `3× B10k`, `2× B1M`, `1× B50k`, `1× B5k`, `1× B1k`, `1× A500k`), `3×` Dailywell `2MS1` toggles (`K_SW1`, `F_SW1`, `F_SW2`), `4×` Tayda `A-4812` (`TS-1112F`) tactile push-buttons paired with `A-4819` snap-on red round caps (`12.0 mm` NPTH cutout; `K_SW2`, `S_SW1`, `H_SW1`, `F_SW3`), `4×` `3 mm` unipolar `D_TRIG` LEDs (`MPN=A-261`), `1×` `3 mm` bipolar `Tayda_A-1076` `M_D_SIG` LED (`3ARG4HWC`), `27×` `WQP-PJ398SM` mono switched jacks, and `2×` `WQP-PJ366ST` TRS non-switching jacks (`M_XS5`, `M_XS10`).
    - **`6×` WIMA MKS2 box film caps**: `K_C8A`, `K_C8B` (`220nF`), `S_C10`, `H_C16`, `F_C19`, `M_C11` (`1uF`).
    - **`1×` `J_PWR`**: `2×5` shrouded Eurorack power header (`IDC2.54-2*5PZ`, `C53207560`).
  - **34 DNP THT parts** marked `dnp=True` and `in_bom=no`:
    - **`1×` `S_VT2_THT`**: `BC548B` `TO-92_Inline` parallel avalanche-noise fallback (`C=NC`).
    - **`33×` `RH-5001` (`C5199801`) test points**: `TP_P12_RAW`, `TP_N12_RAW`, `TP_GND_L`, `TP_GND_R`, `12×` `TP_P12_*`/`TP_N12_*`, `TP_K_TRIG`, `TP_K_RES`, `TP_K_OUT`, `TP_S_TRIG`, `TP_S_NOISE`, `TP_S_HPF`, `TP_H_TRIG`, `TP_H_VDD`, `TP_H_OUT`, `TP_F_TRIG`, `TP_F_VCO1`, `TP_F_ENV`, `TP_F_VCA`, `TP_M_DRY`, `TP_M_DRV`, `TP_M_SEND`, `TP_M_POST`.
- **Datasheet Coverage:** `sync_datasheets_lcsc.py` downloaded **38** PDFs into `modules/combined-unit/kicad/datasheets/` (covering all critical ICs `TL074HIDR`/`OPA1688IDR`/`CD40106BM96`, `SS34`, `BAT54SLT1G`, `1N4148WS`, `BC848B`/`BC858B`, `RVE100UF35V67RV0072`, `RVT47UF35V67RV0039`, `SR1206JR-7W10RL`, `1206W4F100JT5E`, `TC33X-2-104E`, `JER33X-1-54`, `IDC2.54-2*5PZ`, `RH-5001`, and key C0G/X7R/0603 passives). The `11` unindexed manual THT parts (Alpha pots, QingPu jacks, Dailywell toggle, WIMA films, Kento bipolar LED) and `28` standard resistor/MLCC MPNs with no direct LCSC datasheet PDF are covered by the verified `shared/circuits/parts.py` catalog specs.

## Pinout, Polarity & Interconnect Cross-Verification

All power-entry, star-rail, op-amp domain, semiconductor polarity, and semi-modular interconnect nets were verified directly from `modules/combined-unit/kicad/combined_unit.net` against the downloaded datasheets:

| Ref / Path | Part / Spec | Source | Verified Pinout / Polarity in `combined_unit.net` |
| --- | --- | --- | --- |
| `J_PWR` | `Eurorack_Power_2x5` | Eurorack standard / `IDC2.54-2*5PZ` | Pins `1,2` = `PWR_IN_NEG`, `3..8` = `GND`, `9,10` = `PWR_IN_POS`. |
| `VD_PWR_POS`, `VD_PWR_NEG` | `SS34` (`SMA`, `C8678`) | `SS34` datasheet (SMA) | `VD_PWR_POS`: `2(A)=PWR_IN_POS`, `1(K)=PWR_PROT_POS`. `VD_PWR_NEG`: `1(K)=PWR_IN_NEG`, `2(A)=PWR_PROT_NEG`. |
| `C_BULK_P`, `C_BULK_N` | `100uF/35V` (`CP_Elec_6.3x7.7`) | `RVE100UF35V67RV0072` | `C_BULK_P`: `1(+)=PWR_PROT_POS`, `2(-)=GND`. `C_BULK_N`: `1(+)=GND`, `2(-)=PWR_PROT_NEG`. |
| Star RC Branches (`6×`) | `10R` `0.25W` (`K/S/H/F`) & `0.5W` (`M/HP`) + `47uF/35V` | `SR1206JR-7W10RL` / `RVT47UF35V67RV0039` | Positive: `R_PWR_*_P` (`PWR_PROT_POS` → `+12V_*`), `C_PWR_*_P` (`1(+)=+12V_*`, `2(-)=GND`). Negative: `R_PWR_*_N` (`PWR_PROT_NEG` → `-12V_*`), `C_PWR_*_N` (`1(+)=GND`, `2(-)=-12V_*`). |
| `8× TL074H` | `TL074HIDR` (`SOIC-14`) | `SLOS080W` (`TL074HIDR` PDF) | Strict section isolation (`4=VCC+`, `11=VCC-`): `K_U1` (`±12V_KICK`), `S_U1/S_U2` (`±12V_SNARE`), `H_U1` (`±12V_HHAT`), `F_U1/F_U2` (`±12V_FM`), `M_U1/M_U2` (`±12V_MIX`). |
| `M_U3` | `OPA1688IDR` (`SOIC-8`, `C206212`) | `SBOS855E` (`OPA1688IDR` PDF) | `8(V+)=+12V_HP`, `4(V-)=-12V_HP`; Ch A (`1..3`) Ring, Ch B (`5..7`) Tip. |
| `H_DD1` | `CD40106BM96` (`SOIC-14`, `C38184`) | `CD40106BM96` PDF | `14(VDD)=H_DD1_VDD`, `7(VSS)=GND`, `H_R11=51k` (`>= 3.2V` floor). |
| `S_VT2`, `S_VT2_THT` | `BC848B` / DNP `BC548B` | `BC848B` PDF | `S_VT2`: `1(B)=GND`, `2(E)=S_NOISE_RAW`, `3(C)=NC`. `S_VT2_THT`: `2(B)=GND`, `3(E)=S_NOISE_RAW`, `1(C)=NC` (`dnp=True`). |
| `F_VT12` | `BC848B` (`SOT-23`, `C181142`) | `BC848B` PDF | `1(B)=F_VCA_BASE`, `2(E)=F_VCA_SUM`, `3(C)=F_VCA_IN`; null trimmer `F_R61` (`100k`). |
| `M_VD_INS` | `BAT54S` (`SOT-23`, `C19726`) | `BAT54SLT1G` PDF | `1(A1)=-12V_MIX`, `2(K2)=+12V_MIX`, `3(COM)=M_POST_INS_CLAMP`. |
| Normalled Audio Bus (`4×`) | `R_NORM1–R_NORM4` (`1k` `0603`) | `combined_unit.net` | `KICK_PRE_OUT` (`K_U1.8`) → `R_NORM1` → `MIX_IN1_NORM` (`M_XS1.TN`); `SNARE_PRE_OUT` (`S_U1.8`) → `R_NORM2` → `MIX_IN2_NORM` (`M_XS2.TN`); `HHAT_PRE_OUT` (`H_U1.8`) → `R_NORM3` → `MIX_IN3_NORM` (`M_XS3.TN`); `FM_PRE_OUT` (`F_U2.14`) → `R_NORM4` → `MIX_IN4_NORM` (`M_XS4.TN`). Voice `OUT` jacks (`K_XS4`, `S_XS5`, `H_XS5`, `F_XS5`) retain `TN=NC`. |
| Passive `ACC` Cascade | `K_XS2` → `S_XS1` → `H_XS1` → `F_XS2` | `combined_unit.net` | `K_XS2.TN` ← `+12V_KICK` via `K_R34` (`100k`); `K_XS2.T` (`KICK_ACC_T`) → `S_XS1.TN`; `S_XS1.T` (`SNARE_ACC_T`) → `H_XS1.TN`; `H_XS1.T` (`HHAT_ACC_T`) → `F_XS2.TN`. |

## Analyzer Triage & Skipped Analyses

- **Analyzer Observations (`analyze_schematic.py`):** `0` errors, `0` warnings. All `107` findings are `info`-level detections, including `3× LB-001` notes on the hierarchical `ACC` cascade nets where child `ACC_NORM_IN` pins connect to upstream `KICK_ACC_T`/`SNARE_ACC_T`/`HHAT_ACC_T` nets across sheets (intentional design). Note that `kicad-happy` heuristically classifies `H_*` (`Hi-Hat`) and `F_*` (`FM Drum`) refdes prefixes as mounting holes/fuses in `component_types`, which caused `sync_datasheets_lcsc.py` to skip shared BOM rows whose first reference began with `H_` until supplemented via `--mpn-list`.
- **Skipped Analyses:** PCB layout (`analyze_pcb.py`), cross-domain, EMC, thermal, SPICE, and component lifecycle checks are deferred to [Lay out, route, and copper-pour Combined unit 2-layer PCB (staged placement to DRC)](https://github.com/domesticmouse/konstruct-8-modules/issues/26).

# SKiDL 3 KiCad 10 `.kicad_sch` Schematic Generation for Eurorack Analog Circuits

**Ticket:** `domesticmouse/konstruct-8-modules#2`  
**Branch:** `research/skidl-kicad10-schematics`  
**Environment verified:** `skidl==3.0.0`, `schematizer==0.2.0`, `simp-sexp==0.3.2`, Python `3.14.10`, `kicad-cli` `10.0.1` (macOS).

---

## Executive Verdict

**Yes — with specific flags and structuring rules, but NOT with bare `generate_schematic()` defaults.**

- Calling `generate_schematic()` with default arguments (`auto_stub=False`, `flatness=0.0`, `retries=2`) **raises `skidl.errors.RoutingFailure`** on both flat and hierarchical Eurorack analog circuits (`GlobalRoutingFailure` on flat circuits; `SwitchboxRoutingFailure` inside `@subcircuit` sheets).
- **Reliable paths for KiCad 10 `.kicad_sch` output:**
  1. **Hierarchical routed/stubbed schematics (recommended for visual review):** Group the circuit into `@subcircuit` blocks (5–15 parts each) and call `generate_schematic(flatness=0.0, auto_stub=True)` while explicitly setting `.stub = True` on negative power rails (`-12V`, `-5V`).
  2. **Deterministic labels-only schematics (guaranteed never to raise `RoutingFailure`):** Call `generate_schematic(mode="labels")`, which bypasses placement optimization and wire routing entirely via `schematizer.engine.labels.write_labels_schematic`.
  3. **Single-sheet routed schematic:** Keep all parts at the top level (no `@subcircuit` children) and pass `auto_stub=True`. **Never** use `flatness=1.0` on a `@subcircuit` design (see Bug 1 below).
- **PCB source-of-truth rule:** Keep `generate_netlist()` as the authoritative netlist for KiCad PCB layout (`pcbnew` / `kinet2pcb`) and JLCPCB BOM generation. Do **not** inject `power:PWR_FLAG` symbols before `generate_netlist()` / BOM export, because `PWR_FLAG` has no PCB footprint.

---

## 1. How SKiDL 3 Generates KiCad 10 Schematics (Primary Source Analysis)

| Component | Source File & Entry Point | Behavior Observed |
|---|---|---|
| SKiDL schematic API | `skidl/circuit.py`: `Circuit.generate_schematic()` | Merges net names/nets (`merge_net_names()`, `merge_nets()`), sets a temporary dummy `empty_footprint_handler` (`":"`), and calls `skidl.tools.kicad10.gen_sch()`. |
| KiCad 10 wrapper | `skidl/tools/kicad10/gen_sch.py`: `gen_sch()` | Serializes the circuit via `skidl/schematic_netlist.py:build_generic_netlist()` (`skidl-generic-netlist` schema v1) and passes it to `schematizer.render(netlist, tool="kicad10", **kwargs)`. Unlike `skidl/tools/kicad10/gen_svg.py` (which calls `kwargs.setdefault("auto_stub", True)`), `gen_sch()` leaves `auto_stub` unset (`False`). |
| `schematizer` renderer | `schematizer/render.py`: `render()` | Supports `tool="kicad10"`, `format` in `("kicad", "svg")`, and `mode` in `("normal", "labels")`. |
| S-expression writer | `schematizer/engine/sexp_schematic.py` | Sets `FILE_VERSIONS = {"kicad9": 20250114, "kicad10": 20250114}` (emitting KiCad 9's schema `20250114`, which `kicad-cli 10.0.1` reads natively). Multi-unit symbols (`TL072`, `TL074`) share one base `Reference` (e.g., `U1`) across `(unit 1)`, `(unit 2)`, `(unit 3)` via `SchPartUnit` and `base_ref = getattr(getattr(part, "parent", None), "ref", None) or part.ref`. |
| Labels-only writer | `schematizer/engine/labels.py`: `write_labels_schematic()` | Invoked when `mode="labels"`. Shelf-packs unrotated units on a `1.27 mm` grid with `2.54 mm` stubs ending in `power:*` symbols, `label` (single-sheet nets), `global_label` (multi-sheet nets), or `no_connect` flags. |
| Placement/routing engine | `schematizer/engine/gen_schematic.py`: `gen_schematic()` | Defaults: `flatness=0.0`, `retries=2`, `auto_stub=False`, `auto_stub_fanout=5` (code default in `auto_stub_nets`, though docstring says `3`), `auto_stub_max_wire_pins=3`, `auto_stub_max_wire_dist=2000` mils, `auto_stub_fallback="labels"`, `erc_max_iterations=3`. |

---

## 2. Test Circuits & Observed Results

Tested in an isolated temporary directory (`/tmp/skidl_research_test`) against KiCad `10.0.1` stock symbol libraries under `/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols`.

### 2.1 Verified KiCad 10 Eurorack Library Symbols

Verified via `skidl.search()` and `skidl.show()` against KiCad `10.0.1`:

| Role | KiCad 10 `lib:symbol` | Pins / Units | Notes |
|---|---|---|---|
| Dual op-amp | `Amplifier_Operational:TL072` | Pins `1`–`8` across 3 units (A, B, power `V+`/`V-`) | Multi-unit instances emit `(unit 1..3)` sharing `Reference "U1"`. |
| Quad op-amp | `Amplifier_Operational:TL074` | Pins `1`–`14` across 5 units (A–D, power) | Tested in 25-part mixer test (`dense_autostub`, `dense_labels`). |
| NPN BJT | `Transistor_BJT:BC548` or `Transistor_BJT:Q_NPN_BEC` | `1=C`, `2=B`, `3=E` | **Trap:** `Device:Q_NPN_BEC` does **not** exist in KiCad 10's `Device.kicad_sym` (`ERROR: Unable to find part Q_NPN_BEC`). Use `Transistor_BJT:Q_NPN_BEC`, `Transistor_BJT:BC548`, or `Device:Q_NPN`. |
| Potentiometer | `Device:R_Potentiometer` | `1`, `2` (wiper), `3` | Single-unit passive symbol. |
| Switched mono jack | `Connector_Audio:AudioJack2_SwitchT` | `S` (sleeve), `T` (tip), `TN` (tip-normal switch) | Attach unused `TN` on outputs to `builtins.NC` (emits KiCad `(no_connect ...)`). |
| 10-pin Eurorack power header | `Connector_Generic:Conn_02x05_Odd_Even` | `1`–`10`, all `PASSIVE` | Pins `1,2` = `-12V`; `3..8` = `GND`; `9,10` = `+12V`. |

### 2.2 Matrix of Test Runs (`test_eurorack.py` & `dense` TL074 Mixer)

Every generated `.kicad_sch` was checked with `/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli sch erc --severity-all`, `kicad-cli sch export netlist`, `kicad-cli sch export svg`, and `kicad-cli sch export pdf`.

| Case | Circuit & Options | SKiDL Result | KiCad 10 ERC (`kicad-cli sch erc --severity-all`) | KiCad Exported Netlist vs SKiDL `.net` |
|---|---|---|---|---|
| `01_flat_default` | 13-part flat, defaults (`auto_stub=False, retries=2`) | **FAILED:** `RoutingFailure` (`GlobalRoutingFailure` on `OUT_SIG`) | — | — |
| `flat_retries5` | 13-part flat, `auto_stub=False, retries=5` | OK | 3 errors (`power_pin_not_driven`), 15 `lib_symbol_mismatch` warnings | — |
| `02_flat_autostub` | 13-part flat, `auto_stub=True` | OK | 3 errors (`power_pin_not_driven`), 16 `lib_symbol_mismatch` warnings | **100% match** (+ `unconnected-(J3-PadTN)` for `NC`) |
| `03_flat_labels` | 13-part flat, `mode="labels"` | OK | 3 errors (`power_pin_not_driven`), 16 `lib_symbol_mismatch` warnings | **100% match** (+ `NC`) |
| `04_flat_svg` | 13-part flat, `generate_svg()` | OK (`04_flat_svg.svg`) | N/A | N/A |
| `05_hier_default` | 13-part `@subcircuit` (`pwr`, `io`, `gain`), `flatness=0.0, auto_stub=False, retries=2` | **FAILED:** `RoutingFailure` (`SwitchboxRoutingFailure`) | — | — |
| `hier_retries5` | `@subcircuit`, `flatness=0.0, auto_stub=False, retries=5` | OK | **13 errors:** 4× sheet `pin_not_connected`, 4× `label_dangling`, 2× `pin_not_connected`, 3× `power_pin_not_driven` | Broken cross-sheet wiring |
| `hier_stub_pwr` | `@subcircuit`, `flatness=0.0, auto_stub=False`, manual `stub=True` on rails | OK | **11 errors:** 4× sheet `pin_not_connected`, 4× `label_dangling`, 3× `power_pin_not_driven` | Broken cross-sheet wiring |
| `06_hier_autostub` | `@subcircuit`, `flatness=0.0, auto_stub=True` | OK (4 `.kicad_sch` sheets) | 3 errors (`power_pin_not_driven`), 16 `lib_symbol_mismatch` warnings | **100% match** (+ `NC`) |
| `07_hier_flat1` | `@subcircuit`, `flatness=1.0, auto_stub=True` | OK (single sheet, `wire count: 0`) | **4 errors:** `pin_not_connected` on `C1` Pin 1 + 3× `power_pin_not_driven` | **MISMATCH:** `C1` Pin 1 disconnected from `+12V` (`unconnected-(C1-Pad1)`) |
| `08_hier_labels` | `@subcircuit`, `mode="labels"` | OK (4 `.kicad_sch` sheets) | 3 errors (`power_pin_not_driven`), 16 `lib_symbol_mismatch` warnings | **100% match** (+ `NC`) |
| `09_hier_svg` | `@subcircuit`, `generate_svg(flatness=0.0)` | OK (4 `.svg` sheets) | N/A | N/A |
| `pwrflag_flat` / `pwrflag_hier` / `pwrflag_labels` | Same as `02`/`06`/`08` + `Part("power", "PWR_FLAG")` on `+12V`, `-12V`, `GND` | OK | **0 errors**, 19 `lib_symbol_mismatch` warnings | **100% match** (plus `#FLG*` virtual symbols) |
| `dense_default` | 25-part `TL074` mixer + 3 pots + 4 jacks + `Conn_02x05_Odd_Even`, `auto_stub=False` | **FAILED:** `RoutingFailure` | — | — |
| `dense_autostub` / `dense_labels` | 25-part `TL074` mixer with `auto_stub=True` / `mode="labels"` + `PWR_FLAG` | OK (4 `.kicad_sch` sheets; PDF/SVG export OK) | 0 power/connectivity errors (`1` intentional `pin_to_pin` error from test tying two op-amp outputs) | Validated |

---

## 3. Bugs & Subtle Traps Discovered in `skidl==3.0.0` / `schematizer==0.2.0`

1. **Bug 1 — `flatness=1.0` silently disconnects flattened decoupling capacitors (`07_hier_flat1`):**
   - **Root cause:** In `schematizer/engine/sexp_schematic.py:node_to_sexp_schematic()` (lines 1179–1518), when a `@subcircuit` child has `node.flattened == True`, it emits its wires (including `snap_two_pin_parts()`'s `_power_cap_wires`) into `elements` and returns them to the parent node (line 1518). The parent node then runs the dangling-wire purge (lines 1469–1514) using `_anchor_pts` built **only from `node.parts`** (which excludes parts inside flattened children). Because `root.parts` is empty when all components live inside `@subcircuit`s, the parent deletes every wire returned by flattened children — while `C1` Pin 1's `+12V` power symbol remains suppressed (`_power_cap_suppressed_pins`), silently disconnecting `C1` Pin 1 (`unconnected-(C1-Pad1)`).
   - **Rule:** Never pass `flatness > 0` (e.g., `flatness=1.0`) when using `@subcircuit`. Use `flatness=0.0` for `@subcircuit` designs, or put all parts at top level for single-sheet schematics.

2. **Bug 2 — Hierarchical non-`auto_stub` schematics leave dangling sheet pins & labels (`hier_retries5`, `hier_stub_pwr`):**
   - **Root cause:** In `sexp_schematic.py` (lines 1024–1056 and 1558–1570), non-stubbed boundary nets create `(pin ...)` entries on the parent `(sheet ...)` block and `(hierarchical_label ...)` items stacked at `(5.0, 10.0 + 2.54*i)` on the child sheet, **with no wires connecting them to any part or `NetTerminal`**.
   - **Rule:** Always pass `auto_stub=True` (or `mode="labels"`) whenever using `@subcircuit` hierarchy. With `auto_stub=True`, cross-sheet nets become `global_label` / `power:*` symbols and wire-check cleanly.

3. **Bug 3 — Negative power rails (`-12V`, `-5V`) are NOT matched by `_POWER_NET_RE`:**
   - **Root cause:** `schematizer/engine/gen_schematic.py:61-64` and `schematizer/engine/snap.py:44-47` define:
     ```python
     _POWER_NET_RE = re.compile(
         r"^(\+\d[\d.]*V[\d]*|GND|AGND|DGND|PGND|VCC|VDD|VSS|VEE|VBUS|VBAT|AVCC|AVDD|DVCC|DVDD)$",
         re.IGNORECASE,
     )
     ```
     and check `net.name.startswith("+") or _POWER_NET_RE.match(net.name)`. Verified directly: `"-12V"` returns `_POWER_NET_RE=False, _is_power_net=False`. Consequently, `auto_stub_nets()` will not pre-stub `-12V` if its pin count is below `auto_stub_fanout` (`5`), and `snap_two_pin_parts()` will not treat `-12V`-to-`GND` capacitors as `both_power` decoupling caps.
   - **Rule:** Explicitly set `vm.stub = True` on negative rails (`-12V`, `-5V`, `-15V`).

4. **Trap 4 — `auto_stub_fallback` silently falls back to `"labels"`:**
   - `schematizer/engine/gen_schematic.py:433` defaults `auto_stub_fallback="labels"`. Pass `auto_stub_fallback="raise"` in verification scripts if you want routing failures to error loudly instead of silently degrading to labels-only.

5. **Trap 5 — KiCad 10 `power_pin_not_driven` ERC errors without `PWR_FLAG`:**
   - Setting `vp.drive = POWER` in SKiDL satisfies SKiDL's `ERC()`, **but** `schematizer` does not synthesize `power:PWR_FLAG` symbols. Because a Eurorack `Conn_02x05_Odd_Even` header has `PASSIVE` pins, KiCad 10 ERC flags `[power_pin_not_driven]` on `TL072` `V+`, `V-`, and any input pin tied to `GND` (3 errors).
   - Attaching `Part("power", "PWR_FLAG")` to `+12V`, `-12V`, and `GND` eliminates all 3 errors (`0 errors` in KiCad 10 ERC), **but** `generate_netlist()` raises `ERROR: No footprint for PWR_FLAG/#FLG*` if `PWR_FLAG` is in the circuit during netlist generation.
   - **Rule:** Run `ERC()`, `generate_netlist()`, and BOM export **first**; only attach `Part("power", "PWR_FLAG")` right before calling `generate_schematic()` (or in a schematic-only export step).

6. **Trap 6 — Benign `[lib_symbol_mismatch]` warnings in KiCad 10 ERC:**
   - `sexp_schematic.py:part_to_lib_symbol_definition()` synthesizes KiCad 9-era `lib_symbols` headers (missing KiCad 10 tokens such as `(in_pos_files yes)`, `(duplicate_pin_numbers_are_jumpers no)`, `(show_name no)`, `(do_not_autoplace no)`). KiCad 10 ERC emits one `[lib_symbol_mismatch]` warning per symbol instance, but `0` errors; `kicad-cli sch erc` exits `0` (unless `--exit-code-violations` is passed), and netlist/SVG/PDF export succeed.

7. **Trap 7 — `Part.__call__` uses `value=[...]`, NOT `values=[...]`:**
   - Verified in `skidl==3.0.0`: `r_t(2, value=["10k", "20k"])` sets `10k`, `20k`, whereas `r_t(2, values=["10k", "20k"])` is silently ignored and leaves `Value = "R"` on all copies.

---

## 4. Structuring Rules for Voice SKiDL Scripts

1. **Pre-import environment setup & sandbox execution:**
   - Set `XDG_DATA_HOME`, `MPLCONFIGDIR`, `KICAD_SYMBOL_DIR`, `KICAD6_SYMBOL_DIR`..`KICAD10_SYMBOL_DIR`, and `KICAD10_FOOTPRINT_DIR` before importing `skidl`.
   - Execute outside the macOS sandbox (`BypassSandbox: true`) so `.kicad_sym` reads under `/Applications/KiCad/...` succeed.
   - Ensure `/Applications/KiCad/KiCad.app/Contents/MacOS` is on `PATH` so `schematizer` can invoke `kicad-cli` during `auto_stub=True`.
   - Use `import builtins` and `builtins.NC` (never `from skidl import NC`).
2. **Use verified KiCad 10 symbol IDs and singular `value=`:**
   - Op-amps: `Amplifier_Operational:TL072` / `TL074`; BJTs: `Transistor_BJT:BC548` or `Transistor_BJT:Q_NPN_BEC`; pots: `Device:R_Potentiometer`; jacks: `Connector_Audio:AudioJack2_SwitchT`; power header: `Connector_Generic:Conn_02x05_Odd_Even`.
   - Pass `value=[...]` (never `values=[...]`) to template calls, and pass explicit `tag="..."` on parts and `@subcircuit` calls.
3. **Structure circuits into `@subcircuit` blocks of ~5–15 parts:**
   - Partition each voice into logical `@subcircuit` sheets (e.g., `power_input`, `vco_core`, `vcf_core`, `vca`, `panel_io`) with named inter-sheet signal `Net`s.
   - Explicitly stub negative rails (`vm.stub = True` on `-12V`).
4. **Export order (PCB netlist first, optional schematic second):**
   ```python
   ERC()
   generate_netlist(file_="voice.net")
   generate_xml(file_="voice_bom.xml")
   # Optional KiCad 10 schematic output:
   for rail in (vp, vm, gnd):
       pf = Part("power", "PWR_FLAG", tag=f"pwr_flag_{rail.name}")
       pf[1] += rail
   generate_schematic(
       filepath="schematic_out",
       top_name="voice",
       flatness=0.0,
       auto_stub=True,
       retries=5,
   )
   ```
   If any dense subcircuit still struggles or pure deterministic pin-level clarity is preferred over routed wires, use `generate_schematic(filepath="schematic_out", top_name="voice", mode="labels")`.

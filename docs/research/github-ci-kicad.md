# GitHub Actions CI for KiCad 10 in `konstruct-8-modules`

**Repository:** `domesticmouse/konstruct-8-modules`  
**Local baseline verified:** `kicad-cli` `10.0.1` (macOS), Python `3.14` ([pyproject.toml](../../pyproject.toml)), existing CI in [.github/workflows/ci.yml](../../.github/workflows/ci.yml)

---

## Executive Verdict

**Use the official `kicad/kicad:10.0.1` Docker image in a dedicated GitHub Actions `container:` job calling `kicad-cli` directly**, running in a single loop over the repository's 8 KiCad projects rather than an 8-way runner matrix.

Key decisions grounded in primary sources and empirical tests against this repository:

1. **Official `kicad/kicad` container over Ubuntu PPA or KiBot:** `kicad/kicad:10.0.1` pins the exact KiCad 10 patch version used locally without paying `apt` install overhead on every run, and avoids third-party wrapper lag (such as community KiCad Actions or KiBot) because `konstruct-8-modules` already owns its BOM/CPL/Gerber/analyzer pipeline in [shared/module.mk](../../shared/module.mk).
2. **Use `kicad/kicad:10.0.1` (not `-full`) for ERC/DRC, unless 3D renders are enabled:** The `-full` variant bundles `kicad-packages3d` (multi-gigabyte 3D models). Only pull `-full` if you add `kicad-cli pcb render` artifacts. Verify global `sym-lib-table` / `fp-lib-table` resolution under `$HOME` inside the container (see Section 2.1 and Section 3.3).
3. **Pass only root `.kicad_sch` files to `kicad-cli sch erc`:** Two modules (`combined-unit` and `drum-sequencer`) use multi-sheet hierarchical schematics (7 `.kicad_sch` files each). Passing child subsheets to `sch erc` triggers false-positive hierarchical label/pin errors.
4. **Do NOT pass `--schematic-parity` to `kicad-cli pcb drc`:** Verified empirically on `modules/fm-drum/kicad/fm_drum.kicad_pcb`: `pcb drc` reports `0` violations and `0` unconnected items, whereas adding `--schematic-parity` produces **359 false-positive warnings** (`160` `footprint_symbol_mismatch` + `199` `net_conflict`) due to SKiDL-to-`pcbnew` footprint naming and Eeschema anonymous net names. Cross-sheet/PCB parity is already checked by `cross_analysis.py` in [shared/module.mk](../../shared/module.mk).
5. **Keep `kicad-cli` checks separate from `pcbnew` Python checks:** In KiCad 10, the new `kicad-python` IPC API still requires a running GUI instance (headless IPC via `kicad-cli` is a KiCad 11 feature), so `layout.py --check-silk` and `riser_layout.py --verify-mating` still rely on legacy SWIG `pcbnew` inside KiCad's bundled Python.

---

## 1. Repository Context & KiCad 10 Inventory

### 1.1 Existing CI & Build Infrastructure

- **[.github/workflows/ci.yml](../../.github/workflows/ci.yml):** Currently runs a single `lint-and-test` job on `ubuntu-latest` with Python `3.14` (`ruff check .`, `python -m unittest discover -s tests -v`, and `python docs/verification/build_site.py --out _site`). No KiCad binary is installed or invoked in CI today.
- **[Makefile](../../Makefile) & [shared/module.mk](../../shared/module.mk):** Define 7 boards (`BOARDS ?= fm-drum kick-drum snare-drum hi-hat output-mixer-2 combined-unit drum-sequencer`). The `make check` target already invokes:
  - `kicad-cli sch erc --severity-all --exit-code-violations --format json --output analysis/erc.json kicad/<stem>.kicad_sch`
  - `kicad-cli pcb drc --severity-all --refill-zones --exit-code-violations --format json --output analysis/drc.json kicad/<stem>.kicad_pcb`
  - `$(KICAD_PYTHON) layout.py --check-silk` (plus `check-riser` and `verify-mating` in [modules/drum-sequencer/Makefile](../../modules/drum-sequencer/Makefile)).
- **KiCad 10 File Format:** Every schematic and PCB in the repository uses KiCad 10 (`(version 20251024)` / `(generator_version "10.0")` for `.kicad_sch`; `(version 20260206)` / `(generator_version "10.0")` for `.kicad_pcb`). Older KiCad 8/9 containers cannot parse these files.

### 1.2 Complete KiCad Project Inventory (8 Projects Across 7 Modules)

| # | Module / Directory | Root Schematic (pass to `sch erc`) | Total `.kicad_sch` Files | PCB (pass to `pcb drc`) | Project-Local Tables |
|---|---|---|---|---|---|
| 1 | `modules/fm-drum/kicad` | `fm_drum.kicad_sch` | 1 (flat) | `fm_drum.kicad_pcb` | `fp-lib-table` only |
| 2 | `modules/kick-drum/kicad` | `kick_drum.kicad_sch` | 1 (flat) | `kick_drum.kicad_pcb` | `fp-lib-table` only |
| 3 | `modules/snare-drum/kicad` | `snare_drum.kicad_sch` | 1 (flat) | `snare_drum.kicad_pcb` | `fp-lib-table` only |
| 4 | `modules/hi-hat/kicad` | `hi_hat.kicad_sch` | 1 (flat) | `hi_hat.kicad_pcb` | `fp-lib-table` only |
| 5 | `modules/output-mixer-2/kicad` | `output_mixer_2.kicad_sch` | 1 (flat) | `output_mixer_2.kicad_pcb` | `fp-lib-table` only |
| 6 | `modules/combined-unit/kicad` | `combined_unit.kicad_sch` | **7 (hierarchical)** (`combined_power`, `combined_kick`, `combined_snare`, `combined_hi_hat`, `combined_fm_drum`, `combined_mixer`) | `combined_unit.kicad_pcb` | `fp-lib-table` only |
| 7 | `modules/drum-sequencer/kicad` | `drum_sequencer.kicad_sch` | **7 (hierarchical)** (`drum_sequencer_power_clock`, `drum_sequencer_lfos`, `drum_sequencer_track_1..4`) | `drum_sequencer.kicad_pcb` | `fp-lib-table` only |
| 8 | `modules/drum-sequencer/kicad_riser` | `drum_sequencer_riser.kicad_sch` | 1 (flat) | `drum_sequencer_riser.kicad_pcb` | `fp-lib-table` only |

**Additional inventory notes:**

- **Custom footprints:** All 8 projects contain a project-local `fp-lib-table` mapping `Eurorack_Custom` to `${KIPRJMOD}/../../../shared/footprints/Eurorack_Custom.pretty`. No project-local `sym-lib-table` exists; all schematics rely on KiCad 10's stock symbol libraries.
- **Panel PCBs:** No Eurorack front-panel `.kicad_pcb` files are committed yet. If standalone panel PCBs are added later (e.g., via the repo's `eurorack-panel` skill), they will have a `.kicad_pcb` with no matching `.kicad_sch`—another reason to keep DRC independent of `--schematic-parity` and to allow PCB-only entries in the CI target list.

---

## 2. Running KiCad 10 in GitHub Actions

### 2.1 Option A: Official `kicad/kicad` Docker Container (Recommended)

The official KiCad container images are built from [gitlab.com/kicad/packaging/kicad-docker](https://gitlab.com/kicad/packaging/kicad-docker) and published to Docker Hub under [`kicad/kicad`](https://hub.docker.com/r/kicad/kicad/tags).

- **Available KiCad 10 tags:**
  - Rolling minor tags: `kicad/kicad:10.0` (standard) and `kicad/kicad:10.0-full` (includes `kicad-packages3d` and full asset bundle).
  - Pinned patch tags: `kicad/kicad:10.0.1` and `kicad/kicad:10.0.1-full` (plus architecture-specific variants such as `10.0.1-amd64-full`).
- **Standard vs `-full`:** KiCad splits distribution packages into core binaries (`kicad`), symbol/footprint libraries (`kicad-symbols`, `kicad-footprints`), and multi-gigabyte 3D models (`kicad-packages3d`). For ERC, DRC, Gerber, drill, CPL, and PDF/SVG exports, avoid pulling `kicad-packages3d` if possible; use `-full` only when generating 3D renders (`kicad-cli pcb render`) or STEP exports that require stock 3D models.
- **GitHub Actions `container:` syntax and gotchas** (per [GitHub Actions: Running jobs in a container](https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/run-jobs-in-a-container)):
  1. **User / UID and `$HOME` mismatch:** The official `kicad-docker` image defines a non-root `kicad` user (UID 1000) with pre-initialized config under `/home/kicad/.config/kicad/10.0/`. GitHub Actions `container:` jobs override `$HOME` to `/github/home` and run container steps as `root` by default (unless `options: --user ...` is passed). If `$HOME/.config/kicad/10.0/` is empty or lacks global `sym-lib-table` and `fp-lib-table`, `kicad-cli sch erc --severity-all` emits hundreds of false-positive `lib_symbol_issues` and `footprint_link_issues` warnings (verified empirically in Section 3.3).
  2. **Mitigation:** In a `container:` job, either set `HOME: /home/kicad` (or copy `/home/kicad/.config/kicad` into `$HOME/.config/kicad` before running `kicad-cli`) so KiCad finds its global library tables while keeping write permissions to the checked-out workspace (`/__w/konstruct-8-modules/konstruct-8-modules`). Alternatively, if invoking `docker run` from a standard `ubuntu-latest` step, pass `--user "$(id -u):$(id -g)"` and `-e HOME=/home/kicad` (or mount a writable config copy) so generated artifacts match the host runner UID.
  3. **Unsupported `container.options`:** GitHub Actions maps `jobs.<id>.container.options` to `docker create` flags, excluding `--network` and `--entrypoint`.

### 2.2 Option B: KiCad 10 PPA on `ubuntu-latest` (Ubuntu 24.04)

KiCad publishes official Ubuntu packages via `ppa:kicad/kicad-10.0-releases`, which supports Ubuntu 24.04 LTS (`noble`, the OS behind `ubuntu-latest`) ([KiCad Ubuntu Downloads](https://www.kicad.org/download/ubuntu/)):

```bash
sudo add-apt-repository --yes ppa:kicad/kicad-10.0-releases
sudo apt-get update
sudo apt-get install --yes --no-install-recommends kicad kicad-symbols kicad-footprints
```

- **Pros:** Runs directly on the host runner alongside `actions/setup-python@v5` (Python 3.14), no Docker user/workspace remapping, and `--no-install-recommends` skips `kicad-packages3d` to save time and disk.
- **Cons:** Re-downloads and unpacks `.deb` packages on every cold runner (slower than Docker layer pulls or cached images), and tracks the moving tip of `10.0.x` in the PPA rather than pinning an immutable tag like `kicad/kicad:10.0.1`.

### 2.3 Option C: Third-Party Wrappers (`KiBot`, `KiKit`, Community Actions)

| Tool / Primary Repo | KiCad 10 Status | Strengths | Fit for `konstruct-8-modules` |
|---|---|---|---|
| **Official `kicad/kicad` + `kicad-cli`** ([kicad-docker](https://gitlab.com/kicad/packaging/kicad-docker), [KiCad 10 CLI docs](https://docs.kicad.org/10.0/en/cli/cli.html)) | First-party, day-one support (`10.0`, `10.0.1`) | Zero wrapper lag, exact match to local `Makefile` commands, minimal moving parts | **Best fit.** Matches [shared/module.mk](../../shared/module.mk) verbatim. |
| **KiBot** ([INTI-CMNB/KiBot](https://github.com/INTI-CMNB/KiBot)) | Active KiCad 10 support (native variants, `kicad-cli` 3D rendering, `kicad_auto_full` `dev_k10` images) | Declarative YAML pipelines for multi-fab BOM/CPL/Gerber/PDF/assembly docs & preflight checks | **Overkill here.** This repo already generates JLCPCB BOM/CPL/Gerbers via `shared/layout/production.py` and runs custom analyzers in `.agents/skills/kicad/scripts/`. Adding KiBot would duplicate build logic and pull a heavier container. |
| **KiKit** ([yaqwsx/KiKit](https://github.com/yaqwsx/KiKit)) | Supported from v1.8.0+ (uses `kicad-cli` for DRC) | Automated panelization, v-cuts/mousebites, fab export bundles | **Not needed for CI ERC/DRC.** Only relevant if panelizing boards later. |
| **Community GitHub Actions** (e.g., `actions-for-kicad/kicad-actions`) | Often lag major KiCad releases (many pinned to KiCad 8/9) | One-line YAML for simple single-board repos | **Avoid.** Extra supply-chain dependency and poor fit for an 8-project monorepo with custom hierarchical rules. |

---

## 3. Core CI Checks with `kicad-cli` (KiCad 10 Verified)

All flags below were verified directly against `kicad-cli 10.0.1 --help` and the official [KiCad 10.0 Command-Line Interface Documentation](https://docs.kicad.org/10.0/en/cli/cli.html).

### 3.1 Schematic ERC (`kicad-cli sch erc`)

```bash
kicad-cli sch erc \
  --severity-all \
  --exit-code-violations \
  --format json \
  --output erc.json \
  <root_schematic.kicad_sch>
```

Verified KiCad 10.0.1 flags:
- `-o, --output <file>`: Output report path.
- `--format <json|report>`: Output format (default `report`). Use `json` in CI for machine parsing into `$GITHUB_STEP_SUMMARY`.
- `--units <in|mm|mils>`: Report coordinate units (default `mm`).
- `--severity-all`: Equivalent to combining `--severity-error`, `--severity-warning`, and `--severity-exclusions`.
- `--severity-error`, `--severity-warning`, `--severity-exclusions`: Granular severity filters (combinable).
- `--exit-code-violations`: Returns exit code **`5`** if any reported violations exist, or **`0`** when clean (per official KiCad CLI docs).
- `-D, --define-var KEY=VALUE`: Override/inject project text variables (repeatable).

**Hierarchical schematic rule:** Only pass the **root** `.kicad_sch` (`combined_unit.kicad_sch`, `drum_sequencer.kicad_sch`). KiCad traverses all child sheets automatically and reports violations per sheet in the JSON `sheets[]` array. Passing a child subsheet directly evaluates it out of hierarchy and fails on hierarchical labels/pins.

### 3.2 PCB DRC (`kicad-cli pcb drc`)

```bash
kicad-cli pcb drc \
  --severity-all \
  --refill-zones \
  --exit-code-violations \
  --format json \
  --output drc.json \
  <board.kicad_pcb>
```

Verified KiCad 10.0.1 flags:
- `-o, --output <file>`, `--format <json|report>`, `--units <in|mm|mils>`, `-D, --define-var KEY=VALUE`.
- `--severity-all`, `--severity-error`, `--severity-warning`, `--severity-exclusions`, `--exit-code-violations` (exit code **`0`** = clean, **`5`** = violations found).
- `--refill-zones`: Refills copper zones before running DRC (important in CI so stale or unpoured zones do not mask clearance/unconnected errors).
- `--save-board`: Saves the board after DRC (must be combined with `--refill-zones`; leave off in read-only CI checks).
- `--all-track-errors`: Reports every violation on a track instead of stopping at the first error per track.
- `--schematic-parity`: Checks footprint/net parity against the matching `.kicad_sch`. **Do NOT enable for `konstruct-8-modules`** (see Section 3.4).

### 3.3 KiCad 10 CLI Additions, Libraries & `pcbnew` Python Bindings

- **Jobsets (`kicad-cli jobset run`):** KiCad 9/10 include native `.kicad_jobset` files executable via `kicad-cli jobset run` for bundling ERC, DRC, Gerbers, drills, PDFs, and BOMs into one declarative command ([KiCad 10 CLI docs](https://docs.kicad.org/10.0/en/cli/cli.html)). Useful if the repo later wants GUI-editable release packages, though [shared/module.mk](../../shared/module.mk) already orchestrates this cleanly.
- **Global library tables (`sym-lib-table` / `fp-lib-table`) in CI:**
  - When `kicad-cli sch erc` runs without a populated global `sym-lib-table` / `fp-lib-table` in `$HOME/.config/kicad/10.0/`, it emits warning-level `lib_symbol_issues` (`"The current configuration does not include the symbol library 'power'"`) and `footprint_link_issues` (`"The current configuration does not include the footprint library 'Button_Switch_THT'"`) for every component.
  - Empirically verified on `modules/fm-drum/kicad/fm_drum.kicad_sch`: an unconfigured KiCad config dir produced **253 `lib_symbol_issues`** and **160 `footprint_link_issues`** warnings, causing `--severity-all --exit-code-violations` to exit `5`.
  - Meanwhile, project-local `fp-lib-table` (`${KIPRJMOD}/../../../shared/footprints/Eurorack_Custom.pretty`) resolves automatically as long as `actions/checkout` clones the full repository.
  - If Python scripts (`circuit.py`, `schematic.py`) ever run in CI, [shared/circuits/env.py](../../shared/circuits/env.py) already probes `/usr/share/kicad/{symbols,footprints}` and sets `KICAD10_SYMBOL_DIR` and `KICAD10_FOOTPRINT_DIR`.
- **`pcbnew` SWIG vs `kicad-python` IPC API:**
  - Per the [KiCad Developer Documentation](https://dev-docs.kicad.org/en/apis-and-binding/ipc-api/), legacy in-process SWIG Python bindings (`import pcbnew`) were **deprecated in KiCad 9.0** and targeted for removal in **KiCad 11.0**, replaced by the Protobuf/NNG **IPC API** and official [`kicad-python`](https://gitlab.com/kicad/code/kicad-python) client.
  - **Critical KiCad 10 constraint:** In KiCad 9 and KiCad 10, the IPC API **only communicates with a running KiCad GUI instance**—headless IPC execution via `kicad-cli` is a KiCad 11 addition. Therefore, in KiCad 10 CI:
    - Prefer `kicad-cli` for all ERC, DRC, and standard exports.
    - Any existing headless `pcbnew` scripts (`layout.py --check-silk`, `riser_layout.py --verify-mating`) must continue using KiCad's bundled Python (`python3` inside `kicad/kicad:10.0.1`, where `pcbnew` is installed on system `PYTHONPATH`) until migrating to KiCad 11's headless IPC API.

### 3.4 Empirical Gotcha: Why `--schematic-parity` Fails on This Repo

Running `kicad-cli 10.0.1` locally against `modules/fm-drum/kicad/fm_drum.kicad_pcb` produced:

| Command | Exit Code | DRC Violations | Unconnected | Schematic Parity Issues |
|---|---:|---:|---:|---:|
| `kicad-cli pcb drc --severity-all --refill-zones --exit-code-violations` | `0` | `0` | `0` | `0` (not checked) |
| Same command **+ `--schematic-parity`** | `5` | `0` | `0` | **359** (`160` `footprint_symbol_mismatch`, `199` `net_conflict`) |

**Root causes observed in the JSON report:**
1. `footprint_symbol_mismatch` (`160` warnings): `layout.py` loads footprints into `pcbnew` by footprint name (`C_0805_2012Metric`), whereas the schematic symbol's `Footprint` field includes the library prefix (`Capacitor_SMD:C_0805_2012Metric`).
2. `net_conflict` (`199` warnings): `pcbnew` imports explicit SKiDL net names (`TRIG_IN`), whereas unlabelled two-pin wires in `sch_builder.py`'s `.kicad_sch` receive Eeschema auto-generated names (`Net-(C1-Pad1)`).

**Recommendation:** Omit `--schematic-parity` in `kicad-cli pcb drc` (matching [shared/module.mk](../../shared/module.mk#L207)) and rely on the repo's existing `cross_analysis.py` for schematic-to-PCB net/component verification.

---

## 4. Optional / Nice-to-Have CI Capabilities

### 4.1 `$GITHUB_STEP_SUMMARY` Tables, PR Annotations & Artifacts

- **Step Summary:** Append a Markdown table to `$GITHUB_STEP_SUMMARY` ([GitHub Actions Workflow Commands](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands#adding-a-job-summary)) summarizing ERC violations, DRC violations, and unconnected items per project by parsing the generated `erc.json` / `drc.json` with Python's standard `json` module.
- **PR Annotations:** On any violation, emit `::error file=<path>::<rule_type>: <description>` so failures surface inline in the GitHub Actions UI without digging through raw JSON.
- **Artifact Uploads:** Upload all `erc.json` and `drc.json` reports via `actions/upload-artifact@v4` with `if: always()` and `retention-days: 14` so failed runs preserve the full diagnostic reports.

### 4.2 Fabrication & Review Artifacts (PDFs, Gerbers, 3D Renders)

- **Schematic PDFs & Gerbers/Drills:** `kicad-cli sch export pdf`, `kicad-cli pcb export gerbers`, `kicad-cli pcb export drill`, and `kicad-cli pcb export pos` run completely headlessly inside `kicad/kicad:10.0.1` with no display server.
- **3D PCB Renders (`kicad-cli pcb render`):** Generates raytraced PNG/JPEG views (`--side top|bottom`, `--quality basic|high`, `--background transparent|opaque`). **Headless Docker caveats:**
  1. Requires `kicad/kicad:10.0.1-full` (or installed `kicad-packages3d`) for component 3D models to appear.
  2. On headless Linux CI containers without a GPU or `DISPLAY`, KiCad's 3D/OpenGL context initialization can fail unless wrapped with a virtual framebuffer (`xvfb-run -a kicad-cli pcb render ...`) and software Mesa/EGL libraries. Keep 3D rendering in an optional/manual (`workflow_dispatch`) or release job rather than blocking every PR.

### 4.3 Visual Diffing (`kiri` vs `kicad-cli` SVG Exports)

- **KiRi ([leoheck/kiri](https://github.com/leoheck/kiri)):** Generates interactive HTML visual diffs across Git revisions using `kicad-cli` SVG exports, but requires a KiCad-10-matched container and extra setup.
- **Lightweight alternative:** Export SVGs (`kicad-cli sch export svg` / `kicad-cli pcb export svg`) on PRs and upload them via `actions/upload-artifact@v4`, or defer visual diffing until PR review volume justifies maintaining a separate `kiri` image.

### 4.4 Path Filtering & Matrix vs Single-Job Loop

- **Single container job vs 8-way matrix:** Running `kicad-cli sch erc` and `kicad-cli pcb drc` across all 8 projects takes only a few seconds per board, whereas pulling `kicad/kicad:10.0.1` on 8 separate cold runners multiplies image pull time and runner minutes by 8x. **Prefer a single `kicad-checks` job that loops over all 8 projects** (and accumulates failures so one broken board doesn't hide errors in the other 7).
- **Path filtering:**
  - Simple workflow-level filter: trigger the KiCad job only when `modules/**`, `shared/footprints/**`, or `.github/workflows/**` change (or always run on `main`).
  - Per-module filtering on PRs: use [`dorny/paths-filter@v3`](https://github.com/dorny/paths-filter) (note: requires `pull-requests: read` permission on PR triggers) to skip untouched modules while running all 8 projects whenever `shared/**` or `.github/workflows/**` changes. For 8 fast boards, looping over all 8 projects unconditionally on hardware changes is usually simpler and avoids false-green skipped-check issues with branch protection.

---

## 5. Proposed GitHub Actions Job for `konstruct-8-modules`

Add the following `kicad-erc-drc` job directly to [.github/workflows/ci.yml](../../.github/workflows/ci.yml) alongside `lint-and-test` (or place it in a separate `.github/workflows/kicad.yml` if you want `paths:` filtering).

```yaml
  kicad-erc-drc:
    name: KiCad 10 ERC & DRC
    runs-on: ubuntu-latest
    container:
      image: kicad/kicad:10.0.1
      env:
        # Preserve the image's pre-populated ~/.config/kicad/10.0 global sym/fp-lib-tables
        # instead of GitHub Actions' empty /github/home.
        HOME: /home/kicad
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Verify KiCad CLI version and library tables
        run: |
          kicad-cli --version
          ls -la "$HOME/.config/kicad/10.0/" || true

      - name: Run ERC and DRC across all 8 KiCad projects
        id: kicad_check
        run: |
          python3 - <<'PY'
          import json
          import os
          import subprocess
          import sys
          from pathlib import Path

          # Explicit (name, root_sch_or_None, pcb) list so hierarchical child sheets
          # are never passed to `sch erc` and future panel PCBs can set sch=None.
          PROJECTS = [
              ("fm-drum", "modules/fm-drum/kicad/fm_drum.kicad_sch", "modules/fm-drum/kicad/fm_drum.kicad_pcb"),
              ("kick-drum", "modules/kick-drum/kicad/kick_drum.kicad_sch", "modules/kick-drum/kicad/kick_drum.kicad_pcb"),
              ("snare-drum", "modules/snare-drum/kicad/snare_drum.kicad_sch", "modules/snare-drum/kicad/snare_drum.kicad_pcb"),
              ("hi-hat", "modules/hi-hat/kicad/hi_hat.kicad_sch", "modules/hi-hat/kicad/hi_hat.kicad_pcb"),
              ("output-mixer-2", "modules/output-mixer-2/kicad/output_mixer_2.kicad_sch", "modules/output-mixer-2/kicad/output_mixer_2.kicad_pcb"),
              ("combined-unit", "modules/combined-unit/kicad/combined_unit.kicad_sch", "modules/combined-unit/kicad/combined_unit.kicad_pcb"),
              ("drum-sequencer", "modules/drum-sequencer/kicad/drum_sequencer.kicad_sch", "modules/drum-sequencer/kicad/drum_sequencer.kicad_pcb"),
              ("drum-sequencer-riser", "modules/drum-sequencer/kicad_riser/drum_sequencer_riser.kicad_sch", "modules/drum-sequencer/kicad_riser/drum_sequencer_riser.kicad_pcb"),
          ]

          out_dir = Path("ci-kicad-reports")
          out_dir.mkdir(exist_ok=True)

          rows = [
              "## KiCad 10 ERC & DRC Summary",
              "",
              "| Project | ERC Violations | DRC Violations | Unconnected | Status |",
              "|---|---:|---:|---:|---|",
          ]
          failed = False

          for name, sch, pcb in PROJECTS:
              erc_count = "N/A"
              erc_ok = True
              if sch:
                  erc_out = out_dir / f"{name}_erc.json"
                  res = subprocess.run(
                      [
                          "kicad-cli", "sch", "erc",
                          "--severity-all",
                          "--exit-code-violations",
                          "--format", "json",
                          "--output", str(erc_out),
                          sch,
                      ],
                      capture_output=True,
                      text=True,
                  )
                  if res.returncode != 0:
                      erc_ok = False
                      failed = True
                  if erc_out.is_file():
                      data = json.loads(erc_out.read_text(encoding="utf-8"))
                      violations = [v for s in data.get("sheets", []) for v in s.get("violations", [])]
                      erc_count = str(len(violations))
                      for v in violations[:10]:
                          print(f"::error file={sch}::ERC [{v.get('severity')}] {v.get('type')}: {v.get('description')}")
                  else:
                      erc_count = f"err({res.returncode})"
                      print(f"::error file={sch}::kicad-cli sch erc failed: {res.stderr.strip()}")

              drc_out = out_dir / f"{name}_drc.json"
              res = subprocess.run(
                  [
                      "kicad-cli", "pcb", "drc",
                      "--severity-all",
                      "--refill-zones",
                      "--exit-code-violations",
                      "--format", "json",
                      "--output", str(drc_out),
                      pcb,
                  ],
                  capture_output=True,
                  text=True,
              )
              drc_ok = res.returncode == 0
              if not drc_ok:
                  failed = True
              if drc_out.is_file():
                  data = json.loads(drc_out.read_text(encoding="utf-8"))
                  v_list = data.get("violations", [])
                  u_list = data.get("unconnected_items", [])
                  drc_count = str(len(v_list))
                  unconn_count = str(len(u_list))
                  for v in v_list[:10]:
                      print(f"::error file={pcb}::DRC [{v.get('severity')}] {v.get('type')}: {v.get('description')}")
                  for u in u_list[:10]:
                      print(f"::error file={pcb}::DRC unconnected: {u.get('description')}")
              else:
                  drc_count = f"err({res.returncode})"
                  unconn_count = "-"
                  print(f"::error file={pcb}::kicad-cli pcb drc failed: {res.stderr.strip()}")

              status = "PASS" if (erc_ok and drc_ok) else "FAIL"
              rows.append(f"| `{name}` | {erc_count} | {drc_count} | {unconn_count} | **{status}** |")

          summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
          if summary_path:
              with open(summary_path, "a", encoding="utf-8") as fh:
                  fh.write("\n".join(rows) + "\n")

          sys.exit(1 if failed else 0)
          PY

      - name: Upload ERC/DRC JSON reports
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: kicad-erc-drc-reports
          path: ci-kicad-reports/
          retention-days: 14
```

### Rollout Notes for First PR

1. **Verify `/home/kicad/.config/kicad/10.0/` on the first CI run:** If `kicad/kicad:10.0.1` does not pre-populate `sym-lib-table`/`fp-lib-table` or lacks `kicad-symbols`/`kicad-footprints`, switch the image to `kicad/kicad:10.0.1-full` or seed the tables from `/usr/share/kicad/template/{sym,fp}-lib-table` before running `sch erc`.
2. **Optional next step — silkscreen & mating checks:** Once `kicad-erc-drc` is green, you can add a second step in the same container running `python3 modules/<board>/layout.py --check-silk` and `python3 modules/drum-sequencer/riser_layout.py --verify-mating` using the container's bundled `pcbnew` Python.

---

## References

1. **KiCad 10.0 Command-Line Interface Documentation** (`sch erc`, `pcb drc`, `pcb render`, `jobset`, `--exit-code-violations` exit code `5`): https://docs.kicad.org/10.0/en/cli/cli.html
2. **Official KiCad Docker Packaging Repository (`kicad-docker`)**: https://gitlab.com/kicad/packaging/kicad-docker
3. **Official `kicad/kicad` Docker Hub Tags (`10.0`, `10.0.1`, `10.0-full`)**: https://hub.docker.com/r/kicad/kicad/tags
4. **KiCad Ubuntu Official Downloads & PPA (`ppa:kicad/kicad-10.0-releases`)**: https://www.kicad.org/download/ubuntu/
5. **KiCad Developer Documentation — IPC API & SWIG Deprecation / Headless Support**: https://dev-docs.kicad.org/en/apis-and-binding/ipc-api/
6. **Official `kicad-python` IPC Client Repository**: https://gitlab.com/kicad/code/kicad-python
7. **GitHub Actions — Running Jobs in a Container (`container:` / `options:`)**: https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/run-jobs-in-a-container
8. **GitHub Actions — Workflow Commands (`GITHUB_STEP_SUMMARY`, annotations)**: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands
9. **GitHub Actions — `actions/upload-artifact`**: https://github.com/actions/upload-artifact
10. **KiBot (`INTI-CMNB/KiBot`)**: https://github.com/INTI-CMNB/KiBot
11. **KiKit (`yaqwsx/KiKit`)**: https://github.com/yaqwsx/KiKit
12. **KiRi (`leoheck/kiri`)**: https://github.com/leoheck/kiri
13. **Paths Filter Action (`dorny/paths-filter`)**: https://github.com/dorny/paths-filter

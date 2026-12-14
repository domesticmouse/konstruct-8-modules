# Shared GNU Make 3.81 rules for Konstruct-8 Eurorack hardware modules.
# Included by modules/<board>/Makefile after defining:
#   STEM            - base filename stem (e.g. fm_drum, kick_drum)
#   CIRCUIT_DEPS    - board-specific shared/circuits/*.py dependencies
#   SCH_DEPS        - optional extra schematic-only dependencies (e.g. hier_sch.py)
#   EXTRA_SCH_FILES - optional extra hierarchical .kicad_sch outputs

REPO_ROOT := $(abspath ../..)

VENV_PYTHON ?= $(REPO_ROOT)/.venv/bin/python
ifeq ($(wildcard /Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli),)
KICAD_PYTHON ?= python3
KICAD_CLI ?= kicad-cli
else
KICAD_PYTHON ?= /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
KICAD_CLI ?= /Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
endif

# Vendored skill toolchains pinned in skills-lock.json (override via make vars if needed).
KICAD_SCRIPTS ?= $(REPO_ROOT)/.agents/skills/kicad/scripts
SCH_BUILDER ?= $(REPO_ROOT)/.agents/skills/kicad-schematic-layout/scripts/sch_builder.py
SILK_PREVIEW ?= $(REPO_ROOT)/.agents/skills/kicad-silkscreen-markup/scripts/render_silk_preview.py
VERIF_EXPORT_SCRIPT ?= $(REPO_ROOT)/.agents/skills/breadboard-verification/scripts/export_stage_svgs.py

SHARED_CIRCUIT_COMMON := \
	$(REPO_ROOT)/shared/circuits/blocks.py \
	$(REPO_ROOT)/shared/circuits/env.py \
	$(REPO_ROOT)/shared/circuits/export.py \
	$(REPO_ROOT)/shared/circuits/parts.py

SHARED_LAYOUT_FILES := $(wildcard $(REPO_ROOT)/shared/layout/*.py)
SHARED_FOOTPRINTS := $(wildcard $(REPO_ROOT)/shared/footprints/Eurorack_Custom.pretty/*.kicad_mod)

NET_FILE := kicad/$(STEM).net
BOM_XML := kicad/$(STEM)_bom.xml
KICAD_BOM_CSV := kicad/$(STEM)_jlcpcb_bom.csv
SCH_FILE := kicad/$(STEM).kicad_sch
SCH_PDF := kicad/$(STEM).pdf
PCB_FILE := kicad/$(STEM).kicad_pcb

GERBERS_ZIP := production/$(STEM)_gerbers.zip
PROD_BOM_CSV := production/$(STEM)_jlcpcb_bom.csv
PROD_CPL_CSV := production/$(STEM)_jlcpcb_cpl.csv

ERC_JSON := analysis/erc.json
DRC_JSON := analysis/drc.json
CPL_CHECK_CSV := analysis/cpl_check.csv
SCHEMATIC_JSON := analysis/schematic.json
PCB_JSON := analysis/pcb.json
GERBER_JSON := analysis/gerber.json
CROSS_JSON := analysis/cross_analysis.json
THERMAL_JSON := analysis/thermal.json
ROUTED_TOP_PNG := analysis/routed_top.png
ROUTED_BOTTOM_PNG := analysis/routed_bottom.png

ANALYSIS_FILES := \
	$(ERC_JSON) \
	$(DRC_JSON) \
	$(CPL_CHECK_CSV) \
	$(SCHEMATIC_JSON) \
	$(PCB_JSON) \
	$(GERBER_JSON) \
	$(CROSS_JSON) \
	$(THERMAL_JSON) \
	$(ROUTED_TOP_PNG) \
	$(ROUTED_BOTTOM_PNG)

.PHONY: all circuit schematic pcb production analysis verification place silk check clean clean-analysis clean-production help

ALL_TARGETS := circuit schematic
ifneq ($(wildcard layout.py),)
ALL_TARGETS += pcb production analysis
endif
ALL_TARGETS += verification

all: $(ALL_TARGETS)

circuit: $(NET_FILE) $(BOM_XML) $(KICAD_BOM_CSV)

schematic: $(SCH_FILE) $(EXTRA_SCH_FILES) $(SCH_PDF)

pcb: $(PCB_FILE)

production: $(GERBERS_ZIP) $(PROD_BOM_CSV) $(PROD_CPL_CSV)

analysis: $(ANALYSIS_FILES)

BOARD_DIR := $(notdir $(CURDIR))
VERIF_DIR := $(REPO_ROOT)/docs/verification/$(BOARD_DIR)
VERIF_SCH_DIR := $(VERIF_DIR)/schematics
VERIF_IMG_DIR := $(VERIF_DIR)/images
VERIF_STAGES_JSON := $(wildcard $(VERIF_DIR)/stages.json)
VERIF_GEN_DIAGRAMS := $(wildcard $(VERIF_DIR)/generate_diagrams.py)
VERIF_FULL_SVG := $(VERIF_SCH_DIR)/$(STEM)_full.svg
VERIF_DIAGRAM_MARKER := $(VERIF_IMG_DIR)/01_verification_roadmap_and_signal_flow.png

VERIF_TARGETS :=
ifneq ($(VERIF_STAGES_JSON),)
VERIF_TARGETS += $(VERIF_FULL_SVG)
endif
ifneq ($(VERIF_GEN_DIAGRAMS),)
VERIF_TARGETS += $(VERIF_DIAGRAM_MARKER)
endif

verification: $(VERIF_TARGETS)

# --- Stage 0: SKiDL netlist/BOMs (circuit.py) and .kicad_sch generation (schematic.py) ---

$(NET_FILE): circuit.py $(SHARED_CIRCUIT_COMMON) $(CIRCUIT_DEPS) $(SHARED_FOOTPRINTS)
	$(VENV_PYTHON) circuit.py

$(BOM_XML) $(KICAD_BOM_CSV): $(NET_FILE)
	@if [ ! -f "$@" ]; then rm -f "$(NET_FILE)" && $(MAKE) "$(NET_FILE)"; fi

ifneq ($(wildcard schematic.py),)
$(SCH_FILE): schematic.py $(SCH_DEPS) $(NET_FILE) $(SCH_BUILDER) $(REPO_ROOT)/shared/circuits/env.py
	$(VENV_PYTHON) schematic.py
else
$(SCH_FILE): $(NET_FILE)
	@if [ ! -f "$@" ]; then rm -f "$(NET_FILE)" && $(MAKE) "$(NET_FILE)"; fi
endif

$(EXTRA_SCH_FILES): $(SCH_FILE)
	@if [ ! -f "$@" ]; then rm -f "$(SCH_FILE)" && $(MAKE) "$(SCH_FILE)"; fi

$(SCH_PDF): $(SCH_FILE) $(EXTRA_SCH_FILES)
	$(KICAD_CLI) sch export pdf --output "$@" "$(SCH_FILE)"

# --- Stage 1/2: PCB placement, routing, zone fill, silkscreen ---

$(PCB_FILE): layout.py placement.json silk_layout.json $(NET_FILE) $(SHARED_LAYOUT_FILES) $(SHARED_FOOTPRINTS)
	$(KICAD_PYTHON) layout.py

# --- Production exports (Gerbers, drills, zip, JLCPCB BOM & CPL) ---

$(GERBERS_ZIP): $(PCB_FILE) $(KICAD_BOM_CSV) $(REPO_ROOT)/shared/layout/production.py
	$(KICAD_PYTHON) layout.py --export-production

$(PROD_BOM_CSV) $(PROD_CPL_CSV): $(GERBERS_ZIP)
	@if [ ! -f "$@" ]; then rm -f "$(GERBERS_ZIP)" && $(MAKE) "$(GERBERS_ZIP)"; fi

# --- Analysis & preview outputs ---

$(ERC_JSON): $(SCH_FILE) $(EXTRA_SCH_FILES)
	@mkdir -p analysis
	$(KICAD_CLI) sch erc --severity-all --format json --output "$@" "$(SCH_FILE)"

$(DRC_JSON): $(PCB_FILE)
	@mkdir -p analysis
	$(KICAD_CLI) pcb drc --severity-all --refill-zones --format json --output "$@" "$(PCB_FILE)"

$(CPL_CHECK_CSV): $(PCB_FILE)
	@mkdir -p analysis
	$(KICAD_CLI) pcb export pos --format csv --units mm --side back --output "$@" "$(PCB_FILE)"

$(ROUTED_TOP_PNG): $(PCB_FILE) silk_layout.json
	@mkdir -p analysis
	$(VENV_PYTHON) $(SILK_PREVIEW) --pcb "$(PCB_FILE)" --silk-layout silk_layout.json --side top --full --output "$@"

$(ROUTED_BOTTOM_PNG): $(PCB_FILE) silk_layout.json
	@mkdir -p analysis
	$(VENV_PYTHON) $(SILK_PREVIEW) --pcb "$(PCB_FILE)" --silk-layout silk_layout.json --side bottom --full --output "$@"

$(SCHEMATIC_JSON): $(SCH_FILE) $(EXTRA_SCH_FILES)
	@mkdir -p analysis
	$(VENV_PYTHON) $(KICAD_SCRIPTS)/analyze_schematic.py "$(SCH_FILE)" --output "$@"

$(PCB_JSON): $(PCB_FILE) $(SCHEMATIC_JSON)
	@mkdir -p analysis
	$(VENV_PYTHON) $(KICAD_SCRIPTS)/analyze_pcb.py "$(PCB_FILE)" --full --schematic "$(SCHEMATIC_JSON)" --output "$@"

$(GERBER_JSON): $(GERBERS_ZIP)
	@mkdir -p analysis
	$(VENV_PYTHON) $(KICAD_SCRIPTS)/analyze_gerbers.py production/gerbers --output "$@"

$(CROSS_JSON): $(SCHEMATIC_JSON) $(PCB_JSON)
	@mkdir -p analysis
	$(VENV_PYTHON) $(KICAD_SCRIPTS)/cross_analysis.py --schematic "$(SCHEMATIC_JSON)" --pcb "$(PCB_JSON)" --output "$@"

$(THERMAL_JSON): $(SCHEMATIC_JSON) $(PCB_JSON)
	@mkdir -p analysis
	$(VENV_PYTHON) $(KICAD_SCRIPTS)/analyze_thermal.py --schematic "$(SCHEMATIC_JSON)" --pcb "$(PCB_JSON)" --output "$@"

# --- Verification docs (KiCad stage SVGs & Matplotlib workbench diagrams) ---

ifneq ($(VERIF_STAGES_JSON),)
$(VERIF_FULL_SVG): $(SCH_FILE) $(EXTRA_SCH_FILES) $(VERIF_STAGES_JSON) $(VERIF_EXPORT_SCRIPT)
	$(VENV_PYTHON) "$(VERIF_EXPORT_SCRIPT)" --sch "$(SCH_FILE)" --config "$(VERIF_STAGES_JSON)" --out "$(VERIF_SCH_DIR)" --kicad-cli "$(KICAD_CLI)"
endif

ifneq ($(VERIF_GEN_DIAGRAMS),)
$(VERIF_DIAGRAM_MARKER): $(VERIF_GEN_DIAGRAMS) $(REPO_ROOT)/docs/verification/_diagram_lib.py
	MPLCONFIGDIR=/tmp/matplotlib $(VENV_PYTHON) "$(VERIF_GEN_DIAGRAMS)"
endif

# --- Interactive / verification targets ---

place:
	$(KICAD_PYTHON) layout.py --place-only

silk:
	$(KICAD_PYTHON) layout.py --silk-only

check: $(SCH_FILE) $(EXTRA_SCH_FILES) $(PCB_FILE)
	@mkdir -p analysis
	$(KICAD_CLI) sch erc --severity-all --exit-code-violations --format json --output "$(ERC_JSON)" "$(SCH_FILE)"
	$(KICAD_CLI) pcb drc --severity-all --refill-zones --exit-code-violations --format json --output "$(DRC_JSON)" "$(PCB_FILE)"
	$(KICAD_PYTHON) layout.py --check-silk

# --- Clean targets (preserve curated sources, placement/silk JSONs, reviews, manifests, Tayda BOMs, datasheets) ---

clean-analysis:
	rm -f $(ANALYSIS_FILES) analysis/silk_top.png analysis/silk_bottom.png analysis/silk_zoom_*.png analysis/placement_top.png analysis/placement_bottom.png

clean-production:
	rm -rf production/gerbers
	rm -f $(GERBERS_ZIP) $(PROD_BOM_CSV) $(PROD_CPL_CSV)

clean: clean-analysis clean-production
	rm -f $(NET_FILE) $(BOM_XML) $(KICAD_BOM_CSV) $(SCH_FILE) $(EXTRA_SCH_FILES) $(SCH_PDF) $(PCB_FILE) kicad/fp-lib-table circuit_sklib.py circuit.erc circuit.log

help:
	@echo "Module targets ($(STEM)):"
	@echo "  all              Build circuit, schematic, pcb, production, analysis, and verification (default)"
	@echo "  circuit          Generate .net netlist, XML BOM, and JLCPCB BOM from circuit.py"
	@echo "  schematic        Generate .kicad_sch and schematic PDF"
	@echo "  pcb              Run Stage 1/2 PCB placement, routing, zones, and silkscreen"
	@echo "  production       Export JLCPCB Gerbers, drills, zip, BOM, and CPL"
	@echo "  analysis         Run ERC, DRC, CPL check, analyzers, and silk previews"
	@echo "  verification     Export docs/verification SVGs and workbench diagrams (when present)"
	@echo "  place            Run Stage 1 --place-only placement and preview"
	@echo "  silk             Restamp silk_layout.json in place (--silk-only)"
	@echo "  check            Run strict ERC/DRC (--exit-code-violations) and --check-silk"
	@echo "  clean-analysis   Remove generated analysis/*.json, CSV, and PNG artifacts"
	@echo "  clean-production Remove generated production/gerbers and JLCPCB zip/BOM/CPL"
	@echo "  clean            Remove all generated circuit, schematic, PCB, production, and analysis files"

STEM := drum_sequencer
CIRCUIT_DEPS := ../../shared/circuits/drum_sequencer.py
SCH_DEPS := ../../shared/circuits/hier_sch.py ../../shared/circuits/drum_sequencer.py
EXTRA_SCH_FILES := \
	kicad/drum_sequencer_power_clock.kicad_sch \
	kicad/drum_sequencer_lfos.kicad_sch \
	kicad/drum_sequencer_track_1.kicad_sch \
	kicad/drum_sequencer_track_2.kicad_sch \
	kicad/drum_sequencer_track_3.kicad_sch \
	kicad/drum_sequencer_track_4.kicad_sch

RISER_NET := kicad_riser/drum_sequencer_riser.net
RISER_SCH := kicad_riser/drum_sequencer_riser.kicad_sch
RISER_PDF := kicad_riser/drum_sequencer_riser.pdf
RISER_PCB := kicad_riser/drum_sequencer_riser.kicad_pcb
RISER_GERBERS_ZIP := production_riser/drum_sequencer_riser_gerbers.zip
RISER_ERC_JSON := analysis_riser/erc.json
RISER_DRC_JSON := analysis_riser/drc.json
RISER_SCHEMATIC_JSON := analysis_riser/schematic.json
RISER_PCB_JSON := analysis_riser/pcb.json
RISER_GERBER_JSON := analysis_riser/gerber.json

include ../../shared/module.mk

circuit: $(RISER_NET)
schematic: $(RISER_SCH) $(RISER_PDF)
pcb: $(RISER_PCB)
production: $(RISER_GERBERS_ZIP)
analysis: $(RISER_ERC_JSON) $(RISER_DRC_JSON) $(RISER_SCHEMATIC_JSON) $(RISER_PCB_JSON) $(RISER_GERBER_JSON)

$(RISER_NET): riser_circuit.py $(SHARED_CIRCUIT_COMMON) $(CIRCUIT_DEPS) $(SHARED_FOOTPRINTS)
	$(VENV_PYTHON) riser_circuit.py

$(RISER_SCH): riser_schematic.py $(RISER_NET) $(SCH_BUILDER) $(REPO_ROOT)/shared/circuits/env.py
	$(VENV_PYTHON) riser_schematic.py

$(RISER_PDF): $(RISER_SCH)
	$(KICAD_CLI) sch export pdf --output "$@" "$(RISER_SCH)"

$(RISER_PCB): riser_layout.py riser_placement.json $(RISER_NET) $(SHARED_LAYOUT_FILES) $(SHARED_FOOTPRINTS)
	$(KICAD_PYTHON) riser_layout.py

$(RISER_GERBERS_ZIP): $(RISER_PCB) $(REPO_ROOT)/shared/layout/production.py
	$(KICAD_PYTHON) riser_layout.py --export-production

$(RISER_ERC_JSON): $(RISER_SCH)
	@mkdir -p analysis_riser
	$(KICAD_CLI) sch erc --severity-all --format json --output "$@" "$(RISER_SCH)"

$(RISER_DRC_JSON): $(RISER_PCB)
	@mkdir -p analysis_riser
	$(KICAD_CLI) pcb drc --severity-all --refill-zones --format json --output "$@" "$(RISER_PCB)"

$(RISER_SCHEMATIC_JSON): $(RISER_SCH)
	@mkdir -p analysis_riser
	$(VENV_PYTHON) $(KICAD_SCRIPTS)/analyze_schematic.py "$(RISER_SCH)" --output "$@"

$(RISER_PCB_JSON): $(RISER_PCB) $(RISER_SCHEMATIC_JSON)
	@mkdir -p analysis_riser
	$(VENV_PYTHON) $(KICAD_SCRIPTS)/analyze_pcb.py "$(RISER_PCB)" --full --schematic "$(RISER_SCHEMATIC_JSON)" --output "$@"

$(RISER_GERBER_JSON): $(RISER_GERBERS_ZIP)
	@mkdir -p analysis_riser
	$(VENV_PYTHON) $(KICAD_SCRIPTS)/analyze_gerbers.py production_riser/gerbers --output "$@"

place: place-riser verify-mating

check: check-riser verify-mating

clean: clean-riser

.PHONY: place-riser verify-mating check-riser clean-riser
place-riser:
	$(KICAD_PYTHON) riser_layout.py --place-only

verify-mating:
	$(KICAD_PYTHON) riser_layout.py --verify-mating

check-riser: $(RISER_SCH) $(RISER_PCB)
	@mkdir -p analysis_riser
	$(KICAD_CLI) sch erc --severity-all --exit-code-violations --format json --output "$(RISER_ERC_JSON)" "$(RISER_SCH)"
	$(KICAD_CLI) pcb drc --severity-all --refill-zones --exit-code-violations --format json --output "$(RISER_DRC_JSON)" "$(RISER_PCB)"
	$(KICAD_PYTHON) riser_layout.py --check-silk

clean-riser:
	rm -rf production_riser/gerbers
	rm -f $(RISER_NET) kicad_riser/drum_sequencer_riser_bom.xml kicad_riser/drum_sequencer_riser_jlcpcb_bom.csv $(RISER_SCH) $(RISER_PDF) $(RISER_PCB) kicad_riser/fp-lib-table riser_circuit_sklib.py riser_circuit.erc riser_circuit.log $(RISER_GERBERS_ZIP) production_riser/drum_sequencer_riser_jlcpcb_bom.csv production_riser/drum_sequencer_riser_jlcpcb_cpl.csv $(RISER_ERC_JSON) $(RISER_DRC_JSON) $(RISER_SCHEMATIC_JSON) $(RISER_PCB_JSON) $(RISER_GERBER_JSON) analysis_riser/placement_top.png analysis_riser/placement_bottom.png analysis_riser/routed_top.png analysis_riser/routed_bottom.png analysis_riser/silk_top.png analysis_riser/silk_bottom.png

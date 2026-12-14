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

include ../../shared/module.mk

circuit: $(RISER_NET)
schematic: $(RISER_SCH) $(RISER_PDF)

$(RISER_NET): riser_circuit.py $(SHARED_CIRCUIT_COMMON) $(CIRCUIT_DEPS) $(SHARED_FOOTPRINTS)
	$(VENV_PYTHON) riser_circuit.py

$(RISER_SCH): riser_schematic.py $(RISER_NET) $(SCH_BUILDER) $(REPO_ROOT)/shared/circuits/env.py
	$(VENV_PYTHON) riser_schematic.py

$(RISER_PDF): $(RISER_SCH)
	$(KICAD_CLI) sch export pdf --output "$@" "$(RISER_SCH)"

clean: clean-riser

.PHONY: clean-riser
clean-riser:
	rm -f $(RISER_NET) kicad_riser/drum_sequencer_riser_bom.xml kicad_riser/drum_sequencer_riser_jlcpcb_bom.csv $(RISER_SCH) $(RISER_PDF) kicad_riser/fp-lib-table riser_circuit_sklib.py riser_circuit.erc riser_circuit.log

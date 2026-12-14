BOARDS ?= fm-drum kick-drum snare-drum hi-hat output-mixer-2 combined-unit drum-sequencer

RECURSIVE_TARGETS := \
	all \
	circuit \
	schematic \
	pcb \
	production \
	analysis \
	verification \
	check \
	clean \
	clean-analysis \
	clean-production

.DEFAULT_GOAL := all

.PHONY: $(RECURSIVE_TARGETS) $(BOARDS) help

all: $(addprefix all-,$(BOARDS))

$(BOARDS): %: all-%

define BOARD_TARGET_RULE
.PHONY: $(1) $(addprefix $(1)-,$(BOARDS))
$(1): $(addprefix $(1)-,$(BOARDS))
$(addprefix $(1)-,$(BOARDS)): $(1)-%:
	$$(MAKE) -C modules/$$* $(1)
endef

$(foreach t,$(RECURSIVE_TARGETS),$(eval $(call BOARD_TARGET_RULE,$(t))))

help:
	@echo "Konstruct-8 Rebuild — Root Makefile"
	@echo ""
	@echo "Usage:"
	@echo "  make [target] [BOARDS=\"...\"]"
	@echo ""
	@echo "Recursive targets (runs across all BOARDS):"
	@echo "  all              Rebuild stale circuit, schematic, PCB, production, analysis, and verification outputs (default)"
	@echo "  circuit          Regenerate .net netlists and BOM CSVs from circuit.py"
	@echo "  schematic        Regenerate .kicad_sch and .pdf schematics"
	@echo "  pcb              Run Stage 1/2 PCB placement, routing, zone fill, and silkscreen"
	@echo "  production       Export JLCPCB Gerbers, drills, zip, BOM, and CPL"
	@echo "  analysis         Run ERC, DRC, CPL check, schematic/PCB/gerber/cross/thermal analyzers, and PNGs"
	@echo "  verification     Regenerate docs/verification KiCad SVGs and workbench PNG diagrams"
	@echo "  check            Run strict ERC/DRC (--exit-code-violations) and silkscreen inspection"
	@echo "  clean-analysis   Remove generated analysis outputs"
	@echo "  clean-production Remove generated Gerber/BOM/CPL outputs"
	@echo "  clean            Remove all generated intermediary, production, and analysis files"
	@echo ""
	@echo "Per-board shorthands:"
	@echo "  make <board>             Build everything for <board> (e.g. make fm-drum)"
	@echo "  make <target>-<board>    Run <target> on <board> (e.g. make analysis-hi-hat)"
	@echo ""
	@echo "BOARDS=$(BOARDS)"

---
name: tayda-tht-bom
description: >-
  Check Tayda Electronics live stock, pricing, and mechanical specs for a circuit's THT
  and panel hardware, resolve missing SKUs or out-of-stock substitutes, and write an
  order-ready Markdown BOM to disk. Use when reviewing THT parts at Tayda, sourcing panel
  hardware from taydaelectronics.com, or generating a Tayda ordering BOM for a KiCad netlist
  or schematic.
---

# Tayda THT Hardware BOM

Extract every THT component from a KiCad `.net` netlist or `.kicad_sch` schematic, verify live availability, pricing, and mechanical fit on `taydaelectronics.com`, and write an order-ready Markdown BOM to disk.

## Step 1: Extract THT Parts from the Circuit

Run [extract_tht_bom.py](./scripts/extract_tht_bom.py) against the circuit file (prefer `.net` when present; pass `--exclude` for any parts the user already stocks or excludes):

```bash
python3 <skill-path>/scripts/extract_tht_bom.py <circuit.net|circuit.kicad_sch> --json [--exclude <pattern>...]
```

- Pass `--exclude-dnp` only when the user wants DNP THT parts omitted from review; otherwise keep `dnp_groups` visible so optional parts are accounted for explicitly.
- **Done when**: `active_tht_components + dnp_tht_components + excluded_tht_components + non_tht_components == total_components`, and every `core_groups`, `dnp_groups`, `missing_sku_groups`, `referenced_mating_skus`, and `excluded` entry is captured.

## Step 2: Verify Live Availability & Specs on Tayda

Read [bom-template.md](./references/bom-template.md) for the **Tayda Mechanical & Sourcing Verification Checklist**, then delegate a single `browser` subagent (`Model: "flash"`) to check `https://www.taydaelectronics.com/` for:

1. Every SKU in `core_groups` (and `dnp_groups` if kept in scope).
2. Every SKU in `referenced_mating_skus` (e.g., separate jack nuts or snap-on tact caps).
3. Direct catalog searches for any `missing_sku_groups` or Out-of-Stock substitutes.

- **Done when**: `BROWSER_HOST_FACTS` confirms `https://www.taydaelectronics.com` was visited without origin blocks, and every in-scope item has live stock status, unit price (USD), MOQ, exact product title, direct product URL, and verified mechanical specs.

## Step 3: Audit Mechanical Fit & Pricing

Cross-check the verified Tayda dimensions, shaft types, bushing threads, and nut/washer inclusions against the circuit's design spec (e.g., `docs/specs/<module>.md`) and KiCad footprints.

- Flag any cutout/flange overlaps, stack-height clearances, shaft-diameter mismatches (e.g., `6.35 mm` vs `6.0 mm` knobs), or missing hardware.
- Compute exact per-board `Ext. (USD)` (`qty * unit`), core subtotal, mating hardware subtotal, 1-board total, and target batch total.
- **Done when**: Every line's extended price and total matches exact arithmetic and every mechanical delta is documented.

## Step 4: Write & Verify the Ordering BOM

Write the final Markdown BOM using the **Markdown Output Template** in [bom-template.md](./references/bom-template.md):

- **Default output path**:
  - Multi-module repo with `modules/<module>/`: `modules/<module>/production/tayda_tht_bom.md`
  - Standalone circuit directory: `<circuit-dir>/tayda_tht_bom.md`
  - Or the explicit path requested by the user.
- Re-read the written file to confirm every table row, direct Tayda URL, and cost sum is complete and accurate.
- **Done when**: The saved file passes read-back verification and its clickable path plus key sourcing or mechanical callouts are reported to the user.

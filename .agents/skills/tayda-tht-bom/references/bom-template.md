# Tayda THT BOM Template & Verification Checklist

## Markdown Output Template

Use this structure when writing `tayda_tht_bom.md`:

```markdown
# <Circuit Name> — Tayda THT Hardware BOM

- **Sources**: [<netlist_or_sch>](<rel_path>), [<spec_if_any>](<rel_path>)
- **Live Verification Date**: `<YYYY-MM-DD>` (`taydaelectronics.com`, MOQ = 1 unless noted; re-check live stock and pricing before placing an order)
- **Scope**: <N> active THT components (<M> core SKUs + <K> mating hardware/cap options), excluding <explicit exclusions or "none">.

## Core THT Hardware (Per Board)

| Refs | Qty/Board | Part / Function | MPN | Tayda SKU | Stock (<YYYY-MM-DD>) | Unit (USD) | Ext. (USD) | Notes |
| --- | :---: | --- | --- | --- | --- | ---: | ---: | --- |
| `<refs>` | `<qty>` | `<description>` | `<mpn>` | [<sku>](<direct_url>) | In Stock (<count>) | $<unit> | $<ext> | <mechanical & inclusion notes> |

## Required Mating Hardware

*(Include this section when any core part requires separate nuts, washers, or switch caps.)*

| For | Qty/Board | Part | MPN | Tayda SKU | Stock (<YYYY-MM-DD>) | Unit (USD) | Ext. (USD) | Notes |
| --- | :---: | --- | --- | --- | --- | ---: | ---: | --- |
| `<refs>` | `<qty>` | `<part>` | `<mpn>` | [<sku>](<direct_url>) | In Stock (<count>) | $<unit> | $<ext> | <primary vs *(alt)* choice> |

## Cost Summary

| Configuration | Core THT | Mating Hardware | 1-Board Total | <N>-Board Batch (No Spares) |
| --- | ---: | ---: | ---: | ---: |
| **<Option>** | $<core> | $<mating> | **$<total_1>** | **$<total_n>** |

*All SKUs have MOQ = 1 unless noted. Totals exclude shipping and non-BOM items below.*

## Excluded & Non-BOM Items

- **Excluded**: <User-excluded parts and/or DNP THT parts with reason>.
- **Non-BOM Items (Source Alongside or Separately)**:
  - <Knobs matched to verified pot shaft diameter/type and skirt OD>.
  - <Power ribbon cable, mounting screws, etc.>.

## Mechanical & Sourcing Notes

- <Cutout/flange clearances, PCB-to-panel stack height, shaft diameter/detent, nuts/washers included vs excluded, and any OOS substitute deltas>.
```

## Tayda Mechanical & Sourcing Verification Checklist

Inspect each product page (and linked Tayda datasheet PDF where present) on `https://www.taydaelectronics.com/` for:

- **Every SKU**:
  - Live stock status (`In Stock` + available qty, or `Out of Stock`)
  - Unit price (USD) and any minimum order quantity (MOQ)
  - Exact product title and direct canonical product URL
- **3.5 mm Jacks** (e.g., QingPu `A-7896`, `A-7897`):
  - Confirm whether mounting nut is included or explicitly excluded (`A-7896` excludes nut → check mating `A-7899` hex / `A-7900` knurled).
- **Potentiometers** (e.g., Alpha `RD901F` 9 mm vertical):
  - Shaft diameter (`6.35 mm` vs `6.0 mm`) and profile (round vs knurled/D-shaft)
  - Taper (`A` log, `B` linear, `C` rev-log) and detent (`00D` non-detent vs `0CD` center-detent)
  - Mounting bushing thread/hole (`M7×0.75`) and nut/washer inclusion
- **Tactile Switches & Caps** (e.g., `A-4812` + `A-4814`/`A-4817`/`A-4819`):
  - Switch body + plunger height and stem dimensions (`3.8 × 3.8 mm`)
  - Cap upper OD, retention flange OD, and cap height; check flange overlap vs panel cutout and assembled height vs PCB-to-panel stack
- **Toggle Switches** (e.g., Dailywell `A-6087`):
  - Bushing thread (`10-48` vs `1/4-40`), switching action (`ON-ON`, `ON-OFF-ON`, etc.), and nuts/washers inclusion
- **LEDs**:
  - Lens finish (`Diffused` vs `Water Clear`), diameter (`3 mm` / `5 mm`), and `Vf` / luminous intensity
- **Film Capacitors & Pin/Box Headers**:
  - Body `L × W × H`, lead pitch (`5.0 mm`, `2.54 mm`), and voltage/tolerance rating against KiCad footprint and nearby tall parts
- **Missing SKUs & Out-of-Stock Substitutes**:
  - Search `taydaelectronics.com` for the closest in-stock mechanical + electrical drop-in; record SKU, title, price, stock, and any footprint, drill, or taper differences.

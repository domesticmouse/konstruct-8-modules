# KiCanvas MCP App Throwaway Prototype (#55)

> **THROWAWAY PROTOTYPE — DO NOT MERGE TO `main`.**
> Captured as a primary source for [domesticmouse/konstruct-8-rebuild#55](https://github.com/domesticmouse/konstruct-8-rebuild/issues/55) on throwaway branch `prototype/kicanvas-mcp-app-proof`.

## Purpose

Validate offline KiCanvas (`theacodes/kicanvas@b031159`) WebGL2 rendering of `konstruct-8-rebuild`'s KiCad 10 fixtures inside an Antigravity `aux_pane` under strict default `default-src 'none'` CSP before locking `docs/specs/kicanvas-mcp-app.md`.

## Contents

- `src/server.ts` — Bare MCP stdio server (`open_kicanvas_proto` entrypoint + `proto_read_file_chunk` app-only `384 KiB` gzip+base64 chunk reader).
- `src/app.ts` — Single-file MCP App UI (`@modelcontextprotocol/ext-apps`, `DecompressionStream("gzip")`, concurrency-4 chunk pool, `LocalFileSystem`, telemetry HUD).
- `kicanvas-patches.diff` — Unified diff against `theacodes/kicanvas@b031159` (`src/`) covering:
  - Inline Material Symbols + `sprites.svg` icons (`icon.ts`, `sprites.ts`)
  - Opaque-origin `LocalStorage` fallback (`local-storage.ts`)
  - WebGL2 `canvas_size.set(...)` + `canvas { display: block }` (`renderer.ts`, `common/viewer.ts`, `kc-board/viewer.ts`)
  - `project.ts:274` root schematic page preservation
  - KiCad 10 string-only `(net "<name>")` PCB net synthesis (`common.ts`, `board.ts`)
  - Programmatic `load_vfs()`, `dispose()`, `.kicad_pro` typo fix, and Google Fonts `<link>` removal (`kicanvas-embed.ts`)
- `scripts/gen-icons.mjs`, `scripts/build.mjs`, `scripts/smoke-test.mjs` — Icon generator, esbuild single-file HTML/CJS bundler (`1,177,920 B` / `1.12 MiB` `app.html`), and stdio JSON-RPC SHA-256 smoke test.
- `plugin/` — `plugin.json` and `mcp_config.json` installed to `~/.gemini/config/plugins/kicanvas-proto/`.

## Reproducing the Build

```bash
git clone https://github.com/theacodes/kicanvas.git kicanvas-upstream
git -C kicanvas-upstream checkout b031159
cp -R kicanvas-upstream/src kicanvas-upstream/third_party kicanvas-upstream/tsconfig.json ./kicanvas/
patch -p4 -d kicanvas/src < kicanvas-patches.diff
npm install
node scripts/build.mjs
```

## Validated HITL Results

1. **Single-sheet schematic (`kick_drum.kicad_sch`):** `47 ms` total (`12 ms` fetch, `3 ms` gunzip, `28 ms` KiCanvas; 1 chunk, `43.3 KiB gz -> 319.2 KiB raw`); all inline SVG icons & sprites crisp; `lsFallback=false`.
2. **Pan/zoom & selection:** Smooth interaction; `kicanvas:select` fires cleanly; offline Symbols & Properties panels work.
3. **7-sheet hierarchy (`combined_unit.kicad_sch`):** `131 ms` total (`20 ms` fetch, `12 ms` gunzip, `97 ms` KiCanvas; 8 chunks, `250.0 KiB gz -> 1.76 MiB raw`); `1: Root` defaulted cleanly and all 7 sheets switch.
4. **13 MiB KiCad 10 PCB (`combined_unit.kicad_pcb`):** `541 ms` initial / `514 ms` steady-state across reloads (`65–73 ms` fetch across 9 chunks, `44–50 ms` gunzip, `401–417 ms` KiCanvas; `2.71 MiB gz -> 12.54 MiB raw`); `pcb.nets=299` populated, pad net labels and click-to-highlight net work.
5. **Resize & reload stability:** `canvas` scales proportionally (`canvas ≈ css × dpr`) across pane widths with stable `~514 ms` reloads.

## Gaps Discovered for v1 Spec

1. **Upstream PR #200 (bridged filled-zone holes) is required:** Zoomed-in `F.Cu`/`B.Cu` inspection showed jagged diagonal `earcut` triangulation slivers across trace clearance voids inside filled copper zones.
2. **Narrow Project panel truncation & download buttons:** `kc-project-panel` ignores `controlslist="nodownload"` and renders per-row Download icons (`URL.createObjectURL`), truncating sheet names (`1 R…`, `2 P…`) in a `~630 px` `aux_pane`.
3. **Zod v4 CSP probe:** Fires a single non-fatal `CSP: 1: script-src: eval` on boot under `default-src 'none'`.
4. **`ResizeObserver` loop notice:** Wrapping chrome sharing a flex column with the viewer host triggered `ResizeObserver loop completed with undelivered notifications.` — v1 chrome should be fixed-height or `rAF`-debounced.
5. **Dark-theme token pairing:** `--color-background-info` is a dark translucent tint in Antigravity dark mode; pairing it with `--color-text-inverse` makes selected buttons unreadable. Pair with `--color-text-info` or `--color-text-primary`.

# KiCanvas KiCad 10 Format and Multi-Sheet Compatibility

**Ticket:** Wayfinder #42 (`domesticmouse/konstruct-8-modules`)  
**Branch:** `research/kicanvas-kicad10-compat`  
**Primary Sources Audited:**
- [`theacodes/kicanvas`](https://github.com/theacodes/kicanvas) (`HEAD` `b031159`, 2026-04-28), built and executed locally in `/tmp/kicanvas` against `konstruct-8-modules`'s KiCad 10 files (Node `v26.13.1`, `esbuild` `0.27.1`, `tsc` `5.9.3`).
- [`Huaqiu-Electronics/ecad-viewer`](https://github.com/Huaqiu-Electronics/ecad-viewer) (`HEAD` `47ea654`, 2026-12-01).
- [`LuYanFCP/dsh-kicad`](https://github.com/LuYanFCP/dsh-kicad) (`scripts/vendor-kicanvas.mjs`).
- Repo KiCad 10 fixtures: `modules/kick-drum/kicad/` (`kick_drum.kicad_pcb`, `kick_drum.kicad_sch`) and `modules/combined-unit/kicad/` (`combined_unit.kicad_pro`, `combined_unit.kicad_sch` + 6 child `.kicad_sch` sheets, `13 MiB` `combined_unit.kicad_pcb`).

---

## Executive Verdict

1. **Schematics (KiCad 10 `version 20251024`):** Upstream `theacodes/kicanvas` (`b031159`) **parses and paints** both `kick_drum.kicad_sch` and all 7 sheets of `combined_unit` with **0 exceptions** (`988a4f3` / PR #182 already added KiCad 10 `(property ... (hide yes))` handling). Minor KiCad 10 `(sheet ...)` flags (`in_bom`, `on_board`, `dnp`, `exclude_from_sim`) log non-fatal parser warnings and are ignored.
2. **PCBs (KiCad 10 `version 20260206`):** Upstream **parses and renders copper/pads/zones without crashing**, including the `13 MiB` `combined_unit.kicad_pcb` (`485.5 ms` total project parse + `101.7 ms` `NullRenderer` paint + `694.4 ms` `earcut`), **but has two substantive KiCad 10 / large-board defects**:
   - **KiCad 10 `(net "<name>")` regression (`pcb.nets.length === 0`):** KiCad 10 removed top-level `(net <num> "<name>")` declarations and serializes pads, segments, arcs, vias, and zones with string-only `(net "GND")` instead of numeric IDs. KiCanvas's `board.ts` and `common.ts` strictly expect numeric net IDs, leaving `pcb.nets` empty and breaking the Nets panel, pad net-name overlays, and click-to-highlight net filtering.
   - **Bridged filled-zone holes:** `50` of `107` `filled_polygon` entries in `combined_unit.kicad_pcb` (up to `70,910` vertices) use opposite-edge keyhole bridges; upstream `main` passes bridged rings straight to `earcut`, which can mis-fill zone holes as solid copper (fixed in open upstream [PR #200](https://github.com/theacodes/kicanvas/pull/200)).
3. **Offline `default-src 'none'` & Embed Integration:** Vanilla `kicanvas.js` is **477,451 bytes** (`112,947 bytes` gzipped), MIT-licensed, and uses **zero Web Workers and zero WASM**, **but cannot run offline under `default-src 'none'` unmodified** because `kicanvas-embed.ts` injects a Google Fonts `<link>`, `icon.ts` relies on Material Symbols font ligatures and `blob:` SVG sprites (and `sprites_url` is unset in `kicanvas-embed`), and two viewer shadow DOMs emit inline `<style>` tags.
4. **Multi-File Loading & Host JS APIs:** `LocalFileSystem` (`vfs.ts`) loads multi-file projects in memory without `fetch()`, **but** `<kicanvas-embed>` keeps `#project` private, `<kicanvas-source>` has a `.kicad_prj` vs `.kicad_pro` extension typo, `Project.#determine_schematic_hierarchy()` has a bug that can set `root_schematic_page` to the `.kicad_pcb`, and `KiCanvasSelectEvent` is dispatched only on the internal `Viewer` `EventTarget` (never re-dispatched onto `<kicanvas-embed>`).

---

## 1. KiCad 10 Format & Multi-Sheet Compatibility

### 1.1 Empirical Parse & Paint Results on `konstruct-8-modules` Files

All KiCad 10 files in `modules/kick-drum/kicad/` and `modules/combined-unit/kicad/` were loaded through upstream `theacodes/kicanvas` (`b031159`) `LocalFileSystem` -> `Project.load()` and painted through `SchematicPainter` / `BoardPainter` (`NullRenderer`):

| Project | Parse Time | Pages Resolved | Schematic Counts | PCB Counts | Errors | Parser Warnings |
|---|---|---|---|---|---|---|
| `kick-drum` (`kick_drum.*`) | `84.0 ms` | 2 (`kick_drum.kicad_pcb`, `kick_drum.kicad_sch`) | `version 20251024`, `eeschema@10.0`, 20 lib symbols, 158 symbols, 286 wires, 70 junctions, 11 labels, 1 NC | `version 20260206`, `pcbnew@10.0`, 20 layers, **0 nets**, 96 footprints, 1,186 segments, 138 vias, 3 zones (15 filled polys), 236 pads | **0** | 353 |
| `combined-unit` (`combined_unit.*` + 6 sub-sheets) | `485.5 ms` | 8 (`combined_unit.kicad_pcb`, Root `"1"`, Power `"2"`, Kick `"3"`, Snare `"4"`, Hi-Hat `"5"`, FM Drum `"6"`, Output Mixer 2 `"7"`) | `version 20251024`, `eeschema@10.0`, 7 sheets total, 80 lib symbols, 852 symbols, 1,817 wires, 367 junctions, 192 labels, 38 hierarchical labels, 8 NC | `version 20260206`, `pcbnew@10.0`, 22 layers, **0 nets**, 542 footprints, 9,354 segments, 1,247 vias, 5 zones (107 filled polys), 1,352 pads | **0** | 2,324 |

`NullRenderer` paint timings: `kick_drum.kicad_pcb` `28.0 ms`, `kick_drum.kicad_sch` `19.0 ms`; `combined_unit.kicad_pcb` `101.7 ms`, 7 schematic sheets `3.1–15.7 ms` each, **0 paint errors or paint warnings**. `earcut` triangulation across all `107` filled polygons (`283,923` vertices, max `70,910` vertices in one polygon) took `694.4 ms` in Node.

### 1.2 KiCad 9/10 Token Audit (Repo Fixtures vs. KiCanvas Parser)

| Token / Feature in Repo Files | Source Location in Repo | KiCanvas Handling (`theacodes/kicanvas` `b031159`) | Impact |
|---|---|---|---|
| `(property "..." "..." (at ...) (hide yes))` | `kick_drum.kicad_sch`, `combined_*.kicad_sch`, `*.kicad_pcb` | Supported in `schematic.ts:1082,1092-1101` (added in [PR #182](https://github.com/theacodes/kicanvas/pull/182)); `board.ts:1107` uses `P.atom("hide")`. | Works on our files (`(hide no)` is absent; note `P.atom` would misread `(hide no)` as `true` if ever emitted). |
| `(embedded_fonts no)` | `*.kicad_sch`, `*.kicad_pcb` | Parsed by `P.pair("embedded_fonts", T.boolean)` in `schematic.ts:146,919`, `board.ts:105,936`. | Cleanly parsed. |
| `(sheet ... (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no))` | `combined_unit.kicad_sch:670-673` (6 sheets) | Missing from `SchematicSheet` (`schematic.ts:1645-1687`); `parser.ts:396-401` warns and skips. | Non-fatal; 24 warnings on `combined_unit`, no visual loss. |
| `(property ... (show_name no) (do_not_autoplace no))` | `kick_drum.kicad_sch:20-21`, `combined_unit.kicad_sch:24-25` | `Property` (`schematic.ts:1085-1086`) uses `P.atom("show_name")` / `P.atom("do_not_autoplace")` instead of `P.pair(..., T.boolean)`. | Evaluates `["show_name", "no"]` as `true`, harmless because neither flag is read during rendering. |
| **PCB single-arg `(net "<name>")` & no top-level `(net <n> "<name>")`** | `kick_drum.kicad_pcb:483,906,45353`, `combined_unit.kicad_pcb:32994` | `KicadPCB` (`board.ts:87`) expects `(net <num> "<name>")`; `LineSegment` (`208`), `ArcSegment` (`260`), `Via` (`305`), `Zone` (`357`) use `P.pair("net", T.number)`; `Pad` (`1698`) uses `Net` (`common.ts:450-466`) expecting `(net <num> "<name>")`. | **Breaking for net features:** `pcb.nets` is `[]`, all `segment/via/zone/pad` net refs are `undefined`; Nets panel is empty, pad net names are blank, and click-to-highlight net ([PR #185](https://github.com/theacodes/kicanvas/pull/185)) cannot filter nets. |
| `(zone (filled_polygon ...))` bridged hole contours | `combined_unit.kicad_pcb` (50 of 107 polygons have keyhole bridges) | `PolygonSet` (`src/graphics/webgl/vector.ts`) triangulates raw rings via `earcut` without splitting bridges. | Visual risk: zone holes can render as solid copper. Fixed in open upstream [PR #200](https://github.com/theacodes/kicanvas/pull/200) (`split_bridged_polygon` + WebGL2 stencil). |
| `(setup (tenting ...) (covering ...) (plugging ...) (capping no) (filling no))` | `kick_drum.kicad_pcb:40-56` | Missing from `Setup` (`board.ts:505-522`); warns & skips. | Non-fatal (fab-house via tenting/plugging flags). |
| `(footprint ... (duplicate_pad_numbers_are_jumpers no))` | `kick_drum.kicad_pcb:251` (96×), `combined_unit.kicad_pcb` (542×) | Missing on `Footprint` in `main` (added in open PR #200). | Non-fatal warnings; `LibSymbol` (`schematic.ts:902`) already has it. |
| `(text ... (exclude_from_sim no))` | `kick_drum.kicad_sch:3454` (13×), `combined_*.kicad_sch` (64×) | Missing from `Text` (`schematic.ts:644-652`); `SchematicSheet` (`1645-1687`) also lacks it (6× in `combined_unit.kicad_sch`). | Non-fatal warnings; skipped cleanly. |
| `(footprint ... (placement (enabled no) (sheetname "")))` | `kick_drum.kicad_pcb:551` (5×), `combined_unit.kicad_pcb` (30×) | Missing from `Footprint` (`board.ts:886-938`). | Non-fatal (KiCad auto-placement metadata). |
| `(footprint ... (point (at ...) (size 2) (layer "F.Fab") (uuid ...)))` | `kick_drum.kicad_pcb:894-899` (1×), `combined_unit.kicad_pcb` (5×) | Missing from `Footprint` (`board.ts:927-938`) and `KicadPCB` (`board.ts:97-104`). | Dropped `PCB_POINT` anchor/marker graphic on `F.Fab`. |
| `(footprint ... (attr ... dnp))` | `kick_drum.kicad_pcb:6416` (12×), `combined_unit.kicad_pcb:10835` (39×) | `Footprint.attr` (`board.ts:914-925`) lacks `P.atom("dnp")`. | Warns `Bare element dnp is undefined`; `fp.attr.dnp` is not parsed. |
| `(pad ... (teardrops ...))` | `kick_drum.kicad_pcb:907` (221×), `combined_unit.kicad_pcb` (1,615×) | Missing from `Pad` (`board.ts:1661-1712`). | Non-fatal warnings; pad teardrop metadata ignored. |
| Leading-dot decimals e.g. `(size .8 .8)` | **0 matches** in our files (verified via `rg`) | `tokenizer.ts:109` throws `Unexpected character` ([Issue #205](https://github.com/theacodes/kicanvas/issues/205), open). | Not triggered by KiCad 10 / SKiDL output in our repo, but a known parser trap if hand-edited footprints use `.8`. |

### 1.3 Upstream & Fork Status

- **Upstream [`theacodes/kicanvas`](https://github.com/theacodes/kicanvas)** is still receiving merges in 2026 (`988a4f3` KiCad 10 property `hide`, `2890714` click-to-highlight nets, `b031159` URL-encoded paths). [PR #200](https://github.com/theacodes/kicanvas/pull/200) (open) adds `Blob` streaming (`KicadPCB.from_blob`), `duplicate_pad_numbers_are_jumpers`, and stencil-buffer filled-zone hole rendering, plus warning deduplication.
- **Active fork [`Huaqiu-Electronics/ecad-viewer`](https://github.com/Huaqiu-Electronics/ecad-viewer)** (MIT license, pushed `2026-12-01`) fixed leading-dot decimals (`47ea654`, 2026-12-01) and hierarchical sheet instance designators (`465ae94`, `d946e04`, 2026-11-27), **but** inspecting `packages/kicad-parser/src/board_parser.ts` (`parseNet`, `parseNetReference`) confirms it still requires `(net <number> <name>)` and has not yet implemented KiCad 10's `(net "<name>")` board format either.
- **Offline embed reference [`LuYanFCP/dsh-kicad`](https://github.com/LuYanFCP/dsh-kicad)** (`scripts/vendor-kicanvas.mjs`) pins upstream `b031159` and patches it at bundle time for offline/CSP use (Section 3).

### 1.4 Multi-Sheet Hierarchy Bug in `Project.#determine_schematic_hierarchy()`

In `src/kicanvas/project.ts`:
- `#load_doc()` (`lines 133-145`) immediately inserts each `.kicad_pcb` page into `this.#pages_by_path` **before** `#determine_schematic_hierarchy()` inserts the schematic pages (`lines 250-252`).
- `#determine_schematic_hierarchy()` sets `this.#root_schematic_page` to the `"Root"` schematic at `line 222`, **but `line 274` unconditionally overwrites it**:
  ```ts
  this.#root_schematic_page = first(this.#pages_by_path.values());
  ```
- Whenever a `.kicad_pcb` file loads before schematic files (for example, alphabetically `combined_unit.kicad_pcb` precedes `combined_unit.kicad_sch`), `project.root_schematic_page` resolves to the **PCB page** instead of Sheet 1 (`Root`), and `<kicanvas-embed>` (`kicanvas-embed.ts:173`) opens on the board instead of the schematic.

---

## 2. Build Process, License, and Output Artifacts

| Item | Verified Primary-Source Detail |
|---|---|
| **License** | **MIT** ([`LICENSE.md`](https://github.com/theacodes/kicanvas/blob/main/LICENSE.md), © 2022 Alethea Katherine Flowers). Bundled third-party code: `earcut` (ISC, `third_party/earcut/LICENSE`), Newstroke glyphs (CC0 1.0 / MIT-like / SIL OFL 1.1, `third_party/newstroke/`). UI fonts (external in upstream): Material Symbols (Apache-2.0), Nunito & Bellota (SIL OFL; Bellota is unused in `src/`). |
| **Build command** | `npm ci && npm run build` (`package.json`), which runs `tsc -p tsconfig.json && node scripts/build.js` (`esbuild` `0.27.1`). |
| **Bundler config** | `scripts/bundle.js`: `entryPoints: ["src/index.ts"]`, `bundle: true`, `format: "esm"`, `target: "es2022"`, `keepNames: true`, `minify: true`, `sourcemap: false`, `define: { DEBUG: "false" }`, loaders `.glsl`/`.svg`/`.kicad_wks` as `text`, `.css` minified via `CSSMinifyPlugin`. |
| **Output artifacts** | `build/kicanvas.js`: **477,451 bytes** (`~466.3 KiB` raw; **112,947 bytes** / `~110.3 KiB` gzipped) + `build/esbuild-meta.json` (`66 KiB`). |
| **Asset pre-generators** | `npm run build:font` (`scripts/build-font.js` -> `src/kicad/text/newstroke-glyphs.ts`, strips CJK `0x4E00`–`0x9FFF`) and `npm run build:sprites` (`scripts/build-sprites.js` -> `src/kicanvas/icons/sprites.svg`). Both generated outputs are already committed in `src/`. |
| **Embed-only bundle gotcha** | `src/index.ts` imports `kicanvas-shell`, `kicanvas-embed`, and `livereload` (tree-shaken when `DEBUG=false`). If bundling `kicanvas-embed.ts` without `kicanvas-shell.ts`, `kicanvas-embed.ts:25-26` only uses `import type` for `KCBoardAppElement` and `KCSchematicAppElement`, so a custom embed entrypoint **must** explicitly import `./src/kicanvas/elements/kc-schematic/app` and `./src/kicanvas/elements/kc-board/app` (and wire `KCUIIconElement.sprites_url`). |

---

## 3. External Runtime Dependencies & Offline `default-src 'none'` CSP

Audit of all network, font, worker, WASM, image, CSS, and `blob:` references across `/tmp/kicanvas/src/`:

| Dependency | Where Used | Default Behavior | Offline `default-src 'none'` Fix |
|---|---|---|---|
| **Google Fonts stylesheet (`Material Symbols Outlined` + `Nunito`)** | `src/kicanvas/elements/kicanvas-embed.ts:329-334`, `debug/style.css:1-2` | Module evaluation appends `<link rel="stylesheet" href="https://fonts.googleapis.com/css2?...">` to `document.body`. | **Must remove** the `<link>` injection. `Nunito` (`kicanvas-embed.ts:47-50`) already falls back to system rounded/sans-serif fonts. |
| **Material Symbols icon font** | `src/kc-ui/icon.ts:20` | `kc-ui-icon` renders ligature text (`folder`, `settings`, `interests`, `layers`, etc.) using `"Material Symbols Outlined"`. Offline/blocked, buttons show raw words instead of icons. | Inline SVG paths directly inside `KCUIIconElement.render()` (e.g., from `@material-symbols/svg-400`, Apache-2.0, as done in `LuYanFCP/dsh-kicad/scripts/vendor-kicanvas.mjs`), or self-host/base64-inline a subsetted WOFF2 under `font-src data:`. |
| **Bellota font** | `LICENSE.md:37` only | Zero references in `src/` or `debug/`. | No action needed. |
| **Newstroke stroke font** | `src/kicad/text/newstroke-glyphs.ts`, `stroke-font.ts` | **Already inlined** in `kicanvas.js` as JS data (`build-font.js` strips `0x4E00`–`0x9FFF` CJK glyphs). Used for all schematic & PCB canvas text. | Works 100% offline with zero CSP exceptions. |
| **SVG icon sprites (`sprites.svg`)** | `src/kicanvas/icons/sprites.ts:9-11`, `src/kc-ui/icon.ts:47-53`, `kicanvas-shell.ts:27` | `sprites.svg` is bundled as text, then turned into `URL.createObjectURL(new Blob(...))` and referenced via `<use xlink:href="blob:...#name" />`. Also, `kicanvas-embed.ts` never sets `KCUIIconElement.sprites_url`. | Blocked by `default-src 'none'` unless `img-src blob:` is added **or** `KCUIIconElement` renders the 4 sprite `<svg>` definitions inline (eliminating `blob:` URLs). |
| **Web Workers / WASM** | None | **0 Web Workers, 0 WASM binaries.** All parsing, Canvas2D, and WebGL2 run on the main thread. | Works 100% offline. |
| **WebGL2 GLSL shaders** | `src/graphics/webgl/*.glsl`, `helpers.ts:140-145` | Bundled inline as strings via `esbuild` `text` loader (`fetch()` branch in `helpers.ts` only runs for `URL` instances, unused in bundle). | Works 100% offline. |
| **Shadow DOM inline `<style>` tags** | `src/kicanvas/elements/common/viewer.ts:85-97`, `kc-board/viewer.ts:44-57` | While `css.ts` uses constructable `CSSStyleSheet.replaceSync()`, these two viewer elements emit `<style>` inside their Shadow DOM `render()`. | Either include `style-src 'unsafe-inline'` in CSP or move those two `<style>` blocks to `static override styles = [...]` constructable stylesheets. |
| **LiveReload `EventSource("/esbuild")`** | `src/base/livereload.js:9-12` | Guarded by `if (DEBUG)`; eliminated by `DEBUG: "false"` in production build. | None in production bundle. |
| **Static `<img>` tags** | `kicanvas-shell.ts:175,240` | References `images/kicanvas.png` and `images/github-mark-white.svg` (only in `<kc-kicanvas-shell>`, not `<kicanvas-embed>`). | Omit `kicanvas-shell.ts` in embed builds. |
| **Download button** | `src/base/dom/download.ts:19` | Creates a temporary `blob:` URL on `<a download>` click. | Hide download (`controlslist="nodownload"`) or allow `blob:` for downloads. |
| **VFS `fetch()` clients** | `FetchFileSystem` (`vfs.ts:291`), `github.ts`, `codeberg.ts` | Only called when `src` URL attributes or `?repo=`/`?github=` shell queries are used. | Bypassed when using inline `<kicanvas-source>` or `LocalFileSystem`. |

**Bottom line for CSP:** Once the Google Fonts `<link>` is removed, icons/sprites are inlined as `<svg>`, and the two viewer `<style>` blocks are moved to `static styles` (or `style-src 'unsafe-inline'` is permitted), the embedded viewer operates strictly offline under `default-src 'none'; script-src 'self';` (or `'unsafe-inline'` / hash if single-file HTML).

---

## 4. Multi-File Project Loading Without `fetch()`

KiCanvas's `Project.load(vfs)` (`src/kicanvas/project.ts:37-101`) enumerates `vfs.list()`, loads `.kicad_pro`, `.kicad_sch`, and `.kicad_pcb` files, recursively resolves child `(sheet (property "Sheetfile" "..."))` paths via `vfs.has()`/`vfs.get()`, and builds the sheet hierarchy. Two paths avoid `fetch()` completely:

### 4.1 Path A — Declarative `<kicanvas-source>` Inside `<kicanvas-embed>`

In `src/kicanvas/elements/kicanvas-embed.ts:109-160` and `221-324`:
- `<kicanvas-source>` elements without a `src` attribute and with `Node.TEXT_NODE` children are read via `load_inline_source()`, wrapped into in-memory `File` objects, and passed to `new LocalFileSystem(inline_file)` (`src/kicanvas/services/vfs.ts:420-424`), which never calls `fetch()`.
- **Critical constraints for multi-file inline loading:**
  1. **Always set `name="..."` on every `<kicanvas-source>`:** Sub-sheet linking matches `sheet.sheetfile` against `vfs` keys (`project.ts:69,173-174`). Without `name="combined_power.kicad_sch"`, KiCanvas auto-names the file `inline_1.kicad_sch` and drops the hierarchy link.
  2. **Explicitly set `name="<project>.kicad_pro"` on project JSON:** `KiCanvasSourceElement.get_file_ext()` (`kicanvas-embed.ts:310`) has a bug returning `".kicad_prj"` instead of `".kicad_pro"`, while `FileSystemBase.is_kicad_file()` (`vfs.ts:120`) and `Project.#load_file()` (`project.ts:112`) require `.kicad_pro`.
  3. **Put `.kicad_sch` sources before `.kicad_pcb` (until `project.ts:274` is patched):** Avoids triggering the `root_schematic_page` overwrite bug (Section 1.4).
  4. **HTML parser hazard:** Raw inline text inside `<kicanvas-source>` must be HTML-escaped (`&`, `<`) or assigned via JS `sourceEl.textContent = ...` before `<kicanvas-embed>` is connected to the DOM (because `initialContentCallback()` schedules `#load_src()` once via `later()`).

### 4.2 Path B — Programmatic `LocalFileSystem` / `IFileSystem` (Recommended for `13 MiB` PCB)

- `LocalFileSystem` (`src/kicanvas/services/vfs.ts:420-424`) takes `File[]` directly (`new LocalFileSystem([new File([proText], "combined_unit.kicad_pro"), ...])`), avoiding 13+ MiB DOM text nodes.
- **Upstream encapsulation gap:** On `<kicanvas-embed>`, `#project` (`line 72`) and `#setup_project(vfs)` (`line 162`) are ECMAScript `#private` members, so there is **no public `loadVFS(vfs)` method** in upstream `kicanvas-embed.ts`.
  - *Recommended 4-line patch to `kicanvas-embed.ts`:* Add `public get project() { return this.#project; }` and `public async load_vfs(vfs: IFileSystem) { return this.#setup_project(vfs); }` (and guard `#load_src()` if already loaded via `load_vfs`).
  - *Unpatched alternative:* Build `<kc-ui-app>` + `<kc-schematic-app>` / `<kc-board-app>` directly and provide `Project` via `provideContext(host, "project", project)` (`src/base/web-components/context.ts:75`), or create `<kicanvas-embed>` + `<kicanvas-source name="...">` nodes in JS before inserting into `document`.

---

## 5. DOM Events and JS APIs for Selection & Sheet Switching

### 5.1 What Actually Exists vs. Docs

Although `docs/docs/embedding.md:167-180` lists `kicanvas:click`, `kicanvas:documentchange`, `kicanvas:error`, `kicanvas:load`, `kicanvas:loadstart`, and `kicanvas:select` under a `⚠️ Not yet implemented` banner, **actual implementation in `src/` is much narrower**:

| Event / API | Where Dispatched / Defined | Bubbles to `<kicanvas-embed>`? | Payload / Behavior |
|---|---|---|---|
| `kicanvas:load` (`KiCanvasLoadEvent`) | Dispatched on `Viewer` (`src/viewers/base/viewer.ts:131`) and re-dispatched on `<kc-schematic-viewer>` / `<kc-board-viewer>` (`common/viewer.ts:43`) | **No** (`bubbles = false` in `events.ts:17`). | `detail: null` |
| `kicanvas:select` (`KiCanvasSelectEvent`) | Dispatched **only on `Viewer`** (`EventTarget`, not a DOM node) at `viewer.ts:207-212`. | **No** (`KCViewerElement` does not re-dispatch it to the DOM). | `detail: { item: unknown, previous: unknown }`, where `item` is `BBox.context`. |
| `kicanvas:mousemove` (`KiCanvasMouseMoveEvent`) | Dispatched **only on `Viewer`** (`viewer.ts:122`). | **No** | `detail: Vec2` (world mm coordinates). |
| `Project` `"load"` / `"change"` | Dispatched on `Project` (`EventTarget`) at `project.ts:96,363`. | **No** | `detail: Project` (`project.active_page` holds the newly active `ProjectPage`). |

### 5.2 Inspecting Selection and Switching Sheets Programmatically

Even without patching events onto `<kicanvas-embed>`, `<kicanvas-embed>` uses **open Shadow DOM** (`src/base/web-components/custom-element.ts:110`), and `KCViewerAppElement` exposes public `.project` (`common/app.ts:47`) and `.viewer` (`common/app.ts:55`) properties on `<kc-schematic-app>` and `<kc-board-app>`:

- **Inspecting current selection:**
  - Attach `app.viewer.addEventListener("kicanvas:select", (e) => ...)` or read `app.viewer.selected?.context`:
  - **In `SchematicViewer`:** `item` is either a `SchematicSymbol` (`item.reference`, `item.value`, `item.footprint`, `item.uuid`, `item.unit`, `item.lib_id`, `item.properties`) or a `SchematicSheet` (`item.sheetname`, `item.sheetfile`, `item.uuid`, `item.path`). **Wires, net labels, and power symbols are NOT selectable** (`viewers/schematic/layers.ts:62-65`, `painters/symbol.ts:90`).
  - **In `BoardViewer` (`src/viewers/board/viewer.ts:58-92`):** `item` is a `Footprint` (`item.reference`, `item.value`, `item.unique_id`, `item.layer`, `item.pads`, `item.properties`). Clicking a net-bearing trace/via/pad triggers `highlight_net()` **without** dispatching `kicanvas:select` (`board/viewer.ts:86-92`).
- **Switching sheets or switching schematic ↔ PCB programmatically:**
  - Read `Array.from(project.pages())` to get each `ProjectPage` (`project_path`, `type`, `filename`, `sheet_path`, `name`, `page`).
  - Call `project.set_active_page(project_path)` (e.g. `"combined_kick.kicad_sch:/11dffb01-870d-52b3-beb7-19c82546351d/cf17fc4a-67ce-5c1d-aa90-61c7af4c2335"` or `"combined_unit.kicad_pcb"`). `Project` fires `"change"`, causing `KCSchematicAppElement` and `KCBoardAppElement` (`common/app.ts:86-93`) to swap visibility and load the target page.
- **Selecting / focusing a component programmatically:**
  - `schematicViewer.select("U1")` (refdes or UUID) + `schematicViewer.zoom_to_selection()` (`viewers/schematic/viewer.ts:62-79`, `base/viewer.ts:246-252`).
  - `boardViewer.select("U1")` (refdes or UUID) + `boardViewer.zoom_to_selection()` (`viewers/board/viewer.ts:94-106`).
- **Recommended host-bridge patches if embedding in an app:** Forward `kicanvas:select`, `kicanvas:load`, and `project` `"change"` as bubbling `CustomEvent`s on `<kicanvas-embed>`, and expose `project`, `activeViewer`, `setActivePage()`, and `loadVFS()` directly on `KiCanvasEmbedElement`.

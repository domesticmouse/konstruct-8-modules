# Large-File Transport, CSP, Bundle Budget, and WebGL2 Sizing in Antigravity MCP Apps

**Ticket:** `domesticmouse/konstruct-8-modules#43`  
**Branch:** `research/mcp-app-large-file-csp`  
**Primary sources inspected:**
- `modelcontextprotocol/ext-apps` @ [`87bcdc8`](https://github.com/modelcontextprotocol/ext-apps/tree/87bcdc8cb626d214917f7485595169d1540db61d) (`specification/2026-01-26/apps.mdx`, `specification/draft/apps.mdx`, `src/app.ts`, `src/app-bridge.ts`, `src/message-transport.ts`, `docs/patterns.md`, `examples/pdf-server/`, `examples/threejs-server/`, `examples/video-resource-server/`) and published npm package `@modelcontextprotocol/ext-apps@2.0.4`
- `@modelcontextprotocol/sdk@1.29.0` (`dist/esm/shared/protocol.js`, `dist/esm/shared/stdio.js`, `dist/esm/server/stdio.js`) & `@modelcontextprotocol/client@2.0.0` (`modelcontextprotocol/typescript-sdk`)
- `theacodes/kicanvas` @ [`b031159`](https://github.com/theacodes/kicanvas/tree/b031159eb74aaa7eef2b026fd85d35bc05ff2095) (`src/kicanvas/elements/kicanvas-embed.ts`, `src/kicanvas/services/vfs.ts`, `src/kicanvas/project.ts`, `src/kicanvas/preferences.ts`, `src/base/local-storage.ts`, `src/graphics/webgl/renderer.ts`, `src/viewers/base/viewport.ts`, `src/viewers/base/document-viewer.ts`, `scripts/bundle.js`)
- Antigravity `mcp-app-development` skill (`/Users/brett/.gemini/antigravity/builtin/skills/mcp-app-development/SKILL.md`)
- [W3C Content Security Policy Level 3](https://www.w3.org/TR/CSP3/) & [WHATWG HTML Standard — Posting messages](https://html.spec.whatwg.org/multipage/web-messaging.html#posting-messages)

---

## Executive Summary

1. **`13 MiB` `app.callServerTool()` transport:** Neither `@modelcontextprotocol/ext-apps` (`PostMessageTransport` / `App.callServerTool`) nor `@modelcontextprotocol/sdk` (`StdioServerTransport` / `ReadBuffer`) enforces a hard payload byte cap, and V8 parses/serializes `combined_unit.kicad_pcb` (`13,181,759 bytes` = `12.57 MiB`; `14,766,043 bytes` = `14.08 MiB` as JSON) in ~32 ms. However, Antigravity caps trajectory-stored `CallToolResult` at `1 MiB` (requiring an app-only tool), `ext-apps` warns that host platforms often cap single `tools/call` responses (`examples/pdf-server` chunks at `512 KiB`), and Antigravity's closed-source host/language-server proxy (`exa.language_server_pb.LanguageServerService`) may enforce an internal RPC/gRPC ceiling (commonly 4 MiB or 10 MiB). **Recommendation:** Transfer `combined_unit.kicad_pcb` via a `visibility: ["app"]` tool as **gzip + base64** (`3,797,360 bytes` = `3.62 MiB` measured) — or **chunked gzip/base64** (`<= 512 KiB` per call, `<= 4` concurrent in flight) — and decompress in-browser via `DecompressionStream("gzip")`.
2. **CSP (`default-src 'none'`) with `<kicanvas-source>` vs `blob:`:** Under Antigravity's `default-src 'none'` CSP (`connect-src` implicitly `'none'`), **`blob:` URLs in `<kicanvas-source src="blob:...">` fail** because KiCanvas routes `src` through `FetchFileSystem.load_file()`, which calls `fetch()` — blocked by CSP Level 3 (`blob:` never matches `'self'` or `*`, and Antigravity's `connectDomains` drops schemes/keywords). By contrast, **inline `<kicanvas-source>` text** uses `LocalFileSystem` (`new File([new Blob([content])], name)` + `File.text()`) with **zero `fetch()` calls** and zero CSP violations. Four additional KiCanvas CSP/origin hazards were found in source (`fonts.googleapis.com` `<link>` injection, unguarded `localStorage` access on opaque origins, missing/blob `sprites_url`, and single-run `initialContentCallback`).
3. **`10 MiB` `ui://` HTML cap & bundle headroom:** Bundling `@modelcontextprotocol/ext-apps@2.0.4` (`app-with-deps.js`, `541,828 bytes`) + full `kicanvas` (`src/index.ts`, `479,686 bytes` minified with `--keep-names`, which **already includes** `newstroke-glyphs.ts` at `146,886 bytes` minified) measures **`1,110,569 bytes` (`1.06 MiB`)** (`1,067,584 bytes` / `1.02 MiB` without `--keep-names`). With inlined variable `Nunito` (~51 KB base64) and a **subsetted** `Material Symbols Outlined` WOFF2 for KiCanvas's ~18 used ligatures (~27–40 KB base64), total single-file HTML is **~1.15 MiB**, leaving **~8.85 MiB (~88.5%) headroom** under the `10 MiB` cap. (Inlining the full unsubsetted 4 MB Material Symbols variable font adds ~5.3 MB base64 and should be avoided.)
4. **Sizing & WebGL2 interaction:** `<kicanvas-embed>` defaults to `width: 100%; max-height: 100%; aspect-ratio: 1.414` without explicit `height`, while `App` defaults to `autoResize: true` (`ResizeObserver` temporarily setting `html.style.height = "max-content"`). In Antigravity **inline** mode (150–800 px), `height: 100%` without `aspect-ratio` or `min-height` collapses to `0 px` during `max-content` measurement (stranding `Viewport.ready` forever), whereas unguarded `canvas` sizing triggers DPR/scrollbar `ResizeObserver` loops. In **`aux_pane` / `global`**, `aspect-ratio: 1.414` underfills tall containers unless overridden via `containerDimensions` detection. Also, KiCanvas `WebGL2Renderer.update_canvas_size()` has an upstream bug where `this.canvas_size` is never updated, causing WebGL2 buffer reallocation on every frame.

---

## 1. Transport Analysis: `13 MiB` Payload via `app.callServerTool()`

### 1.1 Measured Sizes of `modules/combined-unit/kicad/combined_unit.kicad_pcb`

Measured directly on `modules/combined-unit/kicad/combined_unit.kicad_pcb` (Node.js V8 and Python 3):

| Representation | Exact Size (bytes) | Size (MiB) | Notes |
|---|---:|---:|---|
| Raw `.kicad_pcb` UTF-8 text | `13,181,759` | `12.57 MiB` | Baseline file on disk |
| Single JSON string (`JSON.stringify({ content: [{ type: "text", text }] })`) | `14,766,043` | `14.08 MiB` | `+12.0%` overhead from escaping `\n` and `"` in S-expressions |
| Duplicated in `content` + `structuredContent` | `29,532,112` | `28.16 MiB` | Avoid putting raw file in both fields |
| `gzip` (level 6) binary | `2,848,020` | `2.72 MiB` | `4.63x` compression ratio |
| `gzip` (level 6) + Base64 in JSON | `3,797,360` | `3.62 MiB` | Safe margin below `4 MiB` and `10 MiB` |

V8 benchmark on the same host (`node` single run): `JSON.stringify` on the full duplicated JSON object took `32.45 ms`, `JSON.parse` took `31.55 ms`, and `zlib.gzipSync` + `.toString("base64")` took `219.82 ms`.

### 1.2 Layer-by-Layer Transport & Bottleneck Audit

1. **`App.callServerTool()` (`@modelcontextprotocol/ext-apps`):**
   - In [`src/app.ts:1567-1589`](https://github.com/modelcontextprotocol/ext-apps/blob/87bcdc8cb626d214917f7485595169d1540db61d/src/app.ts#L1567-L1589), `callServerTool(params, options)` delegates to `this.request({ method: "tools/call", params }, { onprogress: () => {}, resetTimeoutOnProgress: true, ...options })`.
   - It imposes **no payload size check or chunking**.
   - **Timeout:** `App` extends `Protocol` from `@modelcontextprotocol/client` (`@modelcontextprotocol/sdk@1.29.0` `dist/esm/shared/protocol.js:8,712`; `@modelcontextprotocol/client@2.0.0` `dist/src-ohtppAR3.cjs:5548,6254`), where **`DEFAULT_REQUEST_TIMEOUT_MSEC = 60000` (60 seconds)**. Because `callServerTool()` enables `resetTimeoutOnProgress: true`, server `notifications/progress` heartbeats reset the 60 s timer, or callers can pass `{ timeout }` in `options`.
   - **Host bridge forwarding:** [`AppBridge.connect`](https://github.com/modelcontextprotocol/ext-apps/blob/87bcdc8cb626d214917f7485595169d1540db61d/src/app-bridge.ts#L2016-L2021) forwards `tools/call` via `this._client!.request({ method: "tools/call", params }, { signal: extra.mcpReq.signal })` (also 60 s default on the MCP client unless the host overrides `timeout`).

2. **`PostMessageTransport` (`window.postMessage` & Zod validation):**
   - [`src/message-transport.ts:124-131`](https://github.com/modelcontextprotocol/ext-apps/blob/87bcdc8cb626d214917f7485595169d1540db61d/src/message-transport.ts#L124-L131) sends the JS object directly via `this.eventTarget.postMessage(message, "*")`, invoking the [HTML Structured Clone](https://html.spec.whatwg.org/multipage/web-messaging.html#posting-messages) algorithm (`SerializedScriptValue`), which avoids a second JSON stringify/parse inside the iframe boundary.
   - In Chromium cross-process iframes (OOPIF), Mojo IPC enforces `IPC::Channel::kMaximumMessageSize` (`128 MB`), which is ~9x larger than `14.08 MiB`.
   - On receipt, [`src/message-transport.ts:80-83`](https://github.com/modelcontextprotocol/ext-apps/blob/87bcdc8cb626d214917f7485595169d1540db61d/src/message-transport.ts#L80-L83) runs `JSONRPCMessageSchema.safeParse(event.data)` (`zod/v4` with `config({ jitless: true })` set in [`src/app.ts:592-594`](https://github.com/modelcontextprotocol/ext-apps/blob/87bcdc8cb626d214917f7485595169d1540db61d/src/app.ts#L592-L594) to avoid `eval`/`new Function` under CSP).
   - **DevTools memory hazard:** [`src/message-transport.ts:82,128`](https://github.com/modelcontextprotocol/ext-apps/blob/87bcdc8cb626d214917f7485595169d1540db61d/src/message-transport.ts#L82) calls `console.debug("Sending message", message)` and `console.debug("Parsed message", parsed.data)` on every non-partial RPC — retaining references to the 13 MiB payload in the DevTools console buffer when DevTools is open.

3. **MCP `stdio` Transport (`@modelcontextprotocol/sdk`):**
   - [`dist/esm/shared/stdio.js:5-30`](https://github.com/modelcontextprotocol/typescript-sdk) and `dist/esm/server/stdio.js:8-74` frame messages as newline-delimited JSON (`JSON.stringify(message) + '\n'`).
   - `ReadBuffer.append(chunk)` concatenates incoming chunks using `Buffer.concat([this._buffer, chunk])` until `\n` (`indexOf('\n')`), then parses with `JSONRPCMessageSchema.parse(JSON.parse(line))`.
   - **No hardcoded size limit** exists in `ReadBuffer` or `StdioServerTransport` (only V8's max string length ~512 MiB and Buffer max 4 GiB). However, repeated `Buffer.concat` on ~64 KiB OS pipe chunks up to `14.08 MiB` incurs $O(N^2/\text{chunk})$ total byte copies (~1.5 GB transient allocations across ~225 chunks).

4. **Antigravity Host Constraints & Unverified Proxy Ceiling:**
   - Per `/Users/brett/.gemini/antigravity/builtin/skills/mcp-app-development/SKILL.md`:
     - **Line 88–90, 275:** `CallToolResult` stored on a trajectory step is **capped at `1 MiB`**; above `1 MiB`, the app only receives the tool *input*, and the skill explicitly prescribes: *"return large data from an app-only tool instead"* (`"visibility": ["app"]` via `app.callServerTool()`).
     - **Line 156:** `app.callServerTool()` allows **at most 4 calls in flight per app**, and in-flight calls are aborted when the view closes or reloads.
     - **Line 31:** `ui://` HTML resource is capped at **`10 MiB`**.
   - **Open host risk:** `ext-apps` explicitly documents in [`docs/patterns.md:105-108`](https://github.com/modelcontextprotocol/ext-apps/blob/87bcdc8cb626d214917f7485595169d1540db61d/docs/patterns.md#L105-L108) and [`examples/pdf-server/README.md:48-50`](https://github.com/modelcontextprotocol/ext-apps/blob/87bcdc8cb626d214917f7485595169d1540db61d/examples/pdf-server/README.md#L48-L50) that *"Some host platforms have size limits on tool call responses"* (their reference [`pdf-server/server.ts:74`](https://github.com/modelcontextprotocol/ext-apps/blob/87bcdc8cb626d214917f7485595169d1540db61d/examples/pdf-server/server.ts#L74) sets `MAX_CHUNK_BYTES = 512 * 1024`). Because Antigravity's language-server / webview RPC bridge (`exa.language_server_pb.LanguageServerService` in `SKILL.md:261`) is closed-source, whether Antigravity enforces an internal ceiling (e.g., gRPC's 4 MiB default or 10 MiB matching `ui://`) on `app.callServerTool()` responses is **not verifiable from public source**.

### 1.3 Verdict for `13 MiB` Transport

- Returning `14.08 MiB` raw JSON in one `callServerTool()` call works through `ext-apps` and Node `stdio`, **but is fragile against potential 4 MiB / 10 MiB host IPC caps**.
- **Recommended protocol:** An app-only tool (`"visibility": ["app"]`) returning **gzip-compressed + base64** chunks (`<= 512 KiB`–`1 MiB` per chunk, e.g., `4–8` chunks for the `2.72 MiB` gzipped PCB, fetched with concurrency `<= 4` to respect Antigravity's in-flight limit), with `content` kept to a brief status string and `structuredContent` carrying `{ dataB64, offset, totalBytes, encoding: "gzip+base64" }`. The view reassembles and inflates via native `new Response(bytes.stream().pipeThrough(new DecompressionStream("gzip"))).text()` — zero dependencies and works offline under `default-src 'none'`.

---

## 2. CSP (`default-src 'none'`) & `<kicanvas-source>` vs `blob:` URLs

### 2.1 Antigravity vs SEP-1865 CSP Rules

| Directive / Feature | SEP-1865 Restrictive Default (`apps.mdx:286-294`) | Antigravity Default (`SKILL.md:208-218`) |
|---|---|---|
| Base fallback | `default-src 'none'` | `default-src 'none'` |
| `script-src` | `'self' 'unsafe-inline'` | Inline scripts allowed (no external domains unless `resourceDomains`) |
| `style-src` | `'self' 'unsafe-inline'` | Inline styles allowed (no external domains unless `resourceDomains`) |
| `img-src` / `media-src` | `'self' data:` | `data:` and `blob:` allowed |
| `font-src` | Inherits `default-src 'none'` unless widened | `data:` and `blob:` fonts allowed |
| `connect-src` | `'none'` | **Blocked** (`fetch`, XHR, WebSocket blocked unless `connectDomains` lists bare `http(s)`/`ws(s)` origins) |
| Custom `csp` syntax | `connectDomains`, `resourceDomains`, `frameDomains`, `baseUriDomains` | Bare `http(s)`/`ws(s)` origins only; **paths, keywords, and quotes are silently dropped** |

Under **W3C CSP Level 3** ([§ 6.1 `connect-src`](https://www.w3.org/TR/CSP3/#directive-connect-src) and [§ 2.2.2 Source Expression Matching](https://www.w3.org/TR/CSP3/#match-url-to-source-expression)):
- `fetch()` and `XMLHttpRequest` check `connect-src`, falling back to `default-src` (`'none'`) when omitted.
- Schemes `blob:` and `data:` **never** match `'self'` or `*`; fetching a `blob:` URL requires the literal `blob:` scheme-source in `connect-src`.
- Because Antigravity drops non-origin keywords/schemes in `connectDomains` (`SKILL.md:217-218`), **`fetch("blob:...")` cannot even be whitelisted via `_meta.ui.csp.connectDomains`** and is unconditionally blocked.

### 2.2 KiCanvas `<kicanvas-source>` vs `blob:` Source Code Behavior

In [`src/kicanvas/elements/kicanvas-embed.ts:109-158`](https://github.com/theacodes/kicanvas/blob/b031159eb74aaa7eef2b026fd85d35bc05ff2095/src/kicanvas/elements/kicanvas-embed.ts#L109-L158):
- **If `src="blob:..."` is passed** (on `<kicanvas-embed src="blob:...">` or `<kicanvas-source src="blob:...">`):
  `src_elm.src` is truthy (`lines 122–124`), so KiCanvas instantiates `new FetchFileSystem(url_src, this.custom_resolver)` (`line 148`). [`FetchFileSystem.load_file()`](https://github.com/theacodes/kicanvas/blob/b031159eb74aaa7eef2b026fd85d35bc05ff2095/src/kicanvas/services/vfs.ts#L283-L302) executes `await fetch(new Request(url, { method: "GET" }))` (`line 291`), **which fails under `default-src 'none'`**.
- **If inline `<kicanvas-source>` text is used** (no `src` attribute, text child node):
  `src_elm.is_inline_source()` returns `true` (`lines 233–235`). [`load_inline_source()`](https://github.com/theacodes/kicanvas/blob/b031159eb74aaa7eef2b026fd85d35bc05ff2095/src/kicanvas/elements/kicanvas-embed.ts#L237-L282) reads `Node.TEXT_NODE` children, creates `new File([new Blob([content], { type: "text/plain" })], file_name)` in memory (no object URL, no `fetch`), and wraps it in `new LocalFileSystem(inline_file)` (`line 151`). [`Project.#get_file_text()`](https://github.com/theacodes/kicanvas/blob/b031159eb74aaa7eef2b026fd85d35bc05ff2095/src/kicanvas/project.ts#L156-L158) reads `(await this.#fs.get(filename)).text()` directly in memory — **zero CSP violations**.
- **Dynamic mounting caveat:** `KiCanvasEmbedElement.initialContentCallback()` calls `this.#load_src()` **only once** on mount (`kicanvas-embed.ts:100-105`). Because the 13 MiB PCB arrives asynchronously from `app.callServerTool()`, `<kicanvas-embed>` + `<kicanvas-source>` must be created and populated *after* the tool call completes before appending `<kicanvas-embed>` to the DOM (or better: pass `LocalFileSystem([new File([pcbText], "board.kicad_pcb")])` directly to `Project.load()` / `<kc-board-app>`, avoiding a 13 MiB DOM `Text` node).

### 2.3 Additional KiCanvas CSP & Sandbox Hazards Found in Source

1. **Unconditional Google Fonts `<link>` injection (`kicanvas-embed.ts:329-334`):**
   At module evaluation time, `kicanvas-embed.ts` executes `document.body.appendChild(html\`<link rel="stylesheet" href="https://fonts.googleapis.com/css2?..." />\`)`. Under default CSP (`resourceDomains` empty), this triggers a CSP violation on every load. **Fix:** Patch out lines 329–334 when bundling for MCP Apps and inline `@font-face` rules with `data:font/woff2;base64,...` in `<style>` (allowed by Antigravity CSP `SKILL.md:208-209`).
2. **Unguarded `window.localStorage` at module import (`src/base/local-storage.ts` & `src/kicanvas/preferences.ts:39`):**
   `Preferences.INSTANCE.load()` executes synchronously at module top level (`preferences.ts:39`) and calls `window.localStorage.getItem(...)` (`local-storage.ts:31`) **without `try/catch`**. Per `SKILL.md:203-206`, when Antigravity falls back to an opaque origin (`sandbox="allow-scripts"` without `allow-same-origin`), reading `window.localStorage` throws `DOMException: SecurityError`, aborting module execution and causing a blank iframe. **Fix:** Wrap `LocalStorage` methods in `try/catch` with in-memory fallback.
3. **Icon sprites `blob:` `<use>` & unset `sprites_url` (`src/kicanvas/icons/sprites.ts:9-11`, `src/kc-ui/icon.ts:50-53`):**
   `sprites.ts` creates `URL.createObjectURL(new Blob([sprites_src], { type: "image/svg+xml" }))`, which `kicanvas-shell.ts:27` assigns to `KCUIIconElement.sprites_url` — whereas `kicanvas-embed.ts` never assigns it (leaving `<use xlink:href="#zoom_page">` broken). Prefer inline `<svg>` or `data:image/svg+xml` rather than `blob:` `<use>` references on opaque origins.
4. **Constructable Stylesheets (`src/base/web-components/css.ts:18-19`):**
   `new CSSStyleSheet().replaceSync(...)` + `adoptedStyleSheets` operates via CSSOM (not HTML markup parsing), so it is permitted without requiring `'unsafe-inline'`, and inline `<style>` tags are also permitted by Antigravity (`SKILL.md:208`).
5. **Dev live-reload (`src/base/livereload.js:9-12`):**
   Opens `new EventSource("/esbuild")` only when `if (DEBUG)` is truthy; building with `--define:DEBUG=false` (as in `scripts/bundle.js:29`) tree-shakes it out completely.

---

## 3. `10 MiB` `ui://` HTML Cap & Bundle Headroom

Measured directly with `esbuild 0.28.2` (`--bundle --minify --format=esm --target=es2022 --define:DEBUG=false`) against `@modelcontextprotocol/ext-apps@2.0.4` and `theacodes/kicanvas` @ `b031159`:

| Component | Exact / Estimated Size | Notes |
|---|---:|---|
| `@modelcontextprotocol/ext-apps@2.0.4` (`dist/src/app-with-deps.js`) | `541,828 B` (`529.1 KiB`) | Standalone bundle including `zod/v4`, `@modelcontextprotocol/client`, `@modelcontextprotocol/core` |
| `kicanvas` full (`src/index.ts`, with `--keep-names`) | `479,686 B` (`468.4 KiB`) | Already includes `newstroke-glyphs.ts`, `sprites.svg` (`5,751 B`), `kc-ui.css` (`8,791 B`), WebGL2 GLSL shaders (`1,931 B` raw) |
| `newstroke-glyphs.ts` portion inside `kicanvas` | `146,886 B` (`143.4 KiB`) | Measured via `esbuild --metafile`; **already counted inside `kicanvas` above** |
| **Combined JS (`App` + `KiCanvas`, `--keep-names`)** | **`1,110,569 B` (`1.06 MiB`)** | `1,067,584 B` (`1.02 MiB`) without `--keep-names` |
| `Nunito` font (`@font-face` `data:font/woff2;base64`) | ~`51 KB` (variable) / ~`107 KB` (5 static weights) | Latin WOFF2 (~38 KB variable, ~80 KB for weights 300–700) × 1.333 base64 |
| `Material Symbols Outlined` (`@font-face` `data:font/woff2;base64`) | ~`27–40 KB` (subsetted) vs ~`5.3 MB` (full variable) | KiCanvas only uses ~18 ligatures (`check`, `close`, `question-mark`, `interests`, `list`, `info`, `search`, `folder`, `settings`, `help`, `download`, `flip`, `visibility`, `visibility_off`, `layers`, `category`, `memory`, `hub`) |
| **Total single-file `ui://` HTML (recommended subsetted fonts)** | **~`1.20 MB` (`~1.15 MiB`)** | Leaves **~`8.85 MiB` (`88.5%`) headroom** below `10 MiB` (`10,485,760 B`) |

**Bundling trap verified:** Importing `src/kicanvas/elements/kicanvas-embed.ts` alone produces only `137,887 B` (`134.7 KiB`) because lines 25–26 use `import type` for `KCBoardAppElement` and `KCSchematicAppElement` — omitting the actual board/schematic custom element registrations unless `kc-board/app` (or `src/index.ts`) is also imported.

---

## 4. Sizing & WebGL2 Interaction (`inline` vs `aux_pane` / `global`)

### 4.1 Antigravity vs `App.setupSizeChangedNotifications()` Mechanics

- **Antigravity (`SKILL.md:161, 179-181`):**
  - **Inline:** Starts at `150 px` height; `autoResize` grows the frame up to `containerDimensions.maxHeight` (`800 px`).
  - **`aux_pane` / `global`:** Frame fills its container and ignores `ui/notifications/size-changed`.
- **`@modelcontextprotocol/ext-apps` (`src/app.ts:584, 2178-2226`):**
  - `autoResize: true` by default. `setupSizeChangedNotifications()` observes `document.documentElement` and `document.body` via `ResizeObserver`, and in `requestAnimationFrame` executes:
    ```ts
    const originalHeight = html.style.height;
    html.style.height = "max-content";
    const height = Math.ceil(html.getBoundingClientRect().height);
    html.style.height = originalHeight;
    const width = Math.ceil(window.innerWidth);
    ```
    sending `ui/notifications/size-changed` whenever `(width, height)` changes.
- **KiCanvas WebGL2 pipeline (`kicanvas-embed.ts:38-64`, `kc-board/viewer.ts:45-56`, `viewers/base/viewport.ts:41-73`, `graphics/webgl/renderer.ts:71-102`):**
  - `KiCanvasEmbedElement` sets `:host { display: flex; width: 100%; max-height: 100%; aspect-ratio: 1.414; contain: layout paint; }` (no explicit `height`).
  - `KCBoardViewerElement` sets `:host { display: block; width: 100%; height: 100%; }` and `canvas { width: 100%; height: 100%; }`.
  - `Viewport` observes `<canvas>` with `SizeObserver` (`ResizeObserver`); `this.ready.open()` **only resolves when `canvas.clientWidth > 0 && canvas.clientHeight > 0`**. `DocumentViewer.load()` awaits `this.viewport.ready` before zooming/drawing (`document-viewer.ts:70-86`).
  - `WebGL2Renderer.update_canvas_size()` sets `this.canvas.width = Math.round(rect.width * dpr); this.canvas.height = Math.round(rect.height * dpr);` and updates `gl.viewport` and `projection_matrix`.

### 4.2 Sizing Pitfalls & Mitigations

1. **Zero-height deadlock in inline mode:** If CSS overrides `<kicanvas-embed>` to `aspect-ratio: auto; height: 100%` (intending to fill an `aux_pane`) without a fixed/minimum height, `App`'s `html.style.height = "max-content"` probe turns percentage `height: 100%` into indefinite `auto` -> `0 px`. `canvas.clientHeight` stays `0`, `Viewport.ready` **never resolves**, and the canvas remains blank.
2. **Underfilled `aux_pane` / `global` container:** Keeping KiCanvas's default `aspect-ratio: 1.414` in a tall narrow `aux_pane` (e.g., `500 × 900 px`) caps the viewer at `354 px` tall instead of filling `900 px`.
   - **Fix (per SEP-1865 [`apps.mdx:691-714`](https://github.com/modelcontextprotocol/ext-apps/blob/87bcdc8cb626d214917f7485595169d1540db61d/specification/2026-01-26/apps.mdx#L691-L714)):** Inspect `app.getHostContext()?.containerDimensions` (and `onhostcontextchanged`): when `"height" in containerDimensions` (or no `maxHeight` — fixed `aux_pane`/`global`), apply `html, body { height: 100%; margin: 0; overflow: hidden; }` and `<kicanvas-embed>` `height: 100%; aspect-ratio: auto`. When inline (`maxHeight` present, e.g. `800`), either disable `autoResize: false` and call `app.sendSizeChanged({ height: Math.min(560, maxHeight ?? 800) })` explicitly (matching `examples/threejs-server` and `examples/pdf-server`), or give the viewer container a concrete pixel height (e.g. `min(560px, maxHeight)`) with `overflow: hidden`.
3. **DPR & scrollbar `ResizeObserver` feedback loops:**
   - Ensure `canvas { display: block; width: 100%; height: 100%; }` (KiCanvas `kc-board/viewer.ts:53-56` omits `display: block`). Without CSS `height: 100%`, `WebGL2Renderer` writing `canvas.height = rect.height * dpr` doubles CSS height every frame on HiDPI (`dpr = 2`), causing an exponential resize loop.
   - Ensure `html, body { overflow: hidden; margin: 0; }` in inline mode so `aspect-ratio: 1.414` height changes never toggle a vertical scrollbar that changes `window.innerWidth` and oscillates `size-changed`.
4. **KiCanvas `WebGL2Renderer.update_canvas_size()` per-frame buffer reallocation bug:**
   In [`src/graphics/webgl/renderer.ts:84-90`](https://github.com/theacodes/kicanvas/blob/b031159eb74aaa7eef2b026fd85d35bc05ff2095/src/graphics/webgl/renderer.ts#L84-L90), `update_canvas_size()` checks `if (this.canvas_size.x == pixel_w && this.canvas_size.y == pixel_h) return;` — **but never assigns `this.canvas_size`**. Because `this.canvas_size` remains `(0, 0)`, every `clear_canvas()` call reassigns `canvas.width` and `canvas.height`, reallocating and clearing the WebGL2 drawing buffer on every frame. Patch `this.canvas_size.set(pixel_w, pixel_h)` in the bundled KiCanvas build.

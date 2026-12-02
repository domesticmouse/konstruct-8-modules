import { readFile, writeFile } from "node:fs/promises";
import { execFileSync } from "node:child_process";
import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import esbuild from "esbuild";

const __dirname = dirname(fileURLToPath(import.meta.url));
const root = resolve(__dirname, "..");

execFileSync(process.execPath, [resolve(__dirname, "gen-icons.mjs")], {
    stdio: "inherit",
});

const CSSMinifyPlugin = {
    name: "css-minify",
    setup(build) {
        build.onLoad({ filter: /\.css$/ }, async (args) => {
            const raw = await readFile(args.path);
            const css = await esbuild.transform(raw, {
                loader: "css",
                minify: true,
            });
            return { loader: "text", contents: css.code };
        });
    },
};

const appResult = await esbuild.build({
    entryPoints: [resolve(root, "src/app.ts")],
    bundle: true,
    write: false,
    format: "esm",
    target: "es2022",
    keepNames: true,
    minify: true,
    sourcemap: false,
    tsconfig: resolve(root, "tsconfig.kicanvas.json"),
    define: {
        DEBUG: "false",
    },
    loader: {
        ".js": "ts",
        ".glsl": "text",
        ".css": "text",
        ".svg": "text",
        ".kicad_wks": "text",
    },
    plugins: [CSSMinifyPlugin],
});

const appBundle = appResult.outputFiles[0].text.replace(/<\/script/gi, "<\\/script");

const html = `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>KiCanvas Proto (#55)</title>
<style>
  *, *::before, *::after { box-sizing: border-box; }
  html, body {
    margin: 0;
    padding: 0;
    width: 100%;
    height: 100%;
    overflow: hidden;
    background: var(--color-background-primary, #1a1b26);
    color: var(--color-text-primary, #e2e8f0);
    font-family: var(--font-sans, system-ui, -apple-system, sans-serif);
    font-size: 12px;
  }
  #root {
    display: flex;
    flex-direction: column;
    width: 100%;
    height: 100%;
    overflow: hidden;
  }
  #toolbar {
    flex: 0 0 auto;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
    padding: 6px 8px;
    background: var(--color-background-secondary, #24283b);
    border-bottom: 1px solid var(--color-border-primary, #3b4261);
  }
  .proto-badge {
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 0.04em;
    padding: 2px 6px;
    border-radius: 4px;
    background: var(--color-background-warning, #78350f);
    color: var(--color-text-warning, #fef3c7);
    border: 1px solid var(--color-border-warning, #d97706);
    user-select: none;
  }
  #fixture-bar {
    display: flex;
    flex-wrap: wrap;
    gap: 4px;
  }
  .btn, .select {
    font-family: inherit;
    font-size: 11px;
    line-height: 1.2;
    padding: 4px 8px;
    border-radius: 4px;
    border: 1px solid var(--color-border-primary, #414868);
    background: var(--color-background-tertiary, #1f2335);
    color: var(--color-text-primary, #e2e8f0);
    cursor: pointer;
  }
  .btn:hover:not(:disabled) {
    border-color: var(--color-ring-primary, #7aa2f7);
  }
  .btn:disabled, .select:disabled {
    opacity: 0.5;
    cursor: default;
  }
  .btn-active {
    background: var(--color-background-info, #1d4ed8);
    color: var(--color-text-inverse, #ffffff);
    border-color: var(--color-border-info, #60a5fa);
    font-weight: 600;
  }
  .spacer { flex: 1 1 auto; }
  #status-line {
    font-size: 11px;
    color: var(--color-text-secondary, #94a3b8);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    max-width: 260px;
  }
  #metrics-panel {
    flex: 0 0 auto;
    display: flex;
    flex-wrap: wrap;
    gap: 4px 10px;
    padding: 4px 8px;
    background: var(--color-background-tertiary, #16161e);
    border-bottom: 1px solid var(--color-border-primary, #3b4261);
    font-size: 11px;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  }
  #metrics-panel[hidden] { display: none; }
  .metric-chip { white-space: nowrap; }
  .metric-k { color: var(--color-text-secondary, #94a3b8); }
  .metric-v { color: var(--color-text-primary, #e2e8f0); }
  #viewer-host {
    flex: 1 1 auto;
    min-height: 0;
    position: relative;
    overflow: hidden;
  }
</style>
</head>
<body>
<div id="root">
  <div id="toolbar">
    <span class="proto-badge">THROWAWAY PROTOTYPE #55</span>
    <div id="fixture-bar"></div>
    <select id="page-select" class="select" disabled title="Select schematic sheet or PCB"></select>
    <button id="reload-btn" class="btn" type="button">Reload</button>
    <button id="metrics-toggle" class="btn" type="button">Hide Metrics</button>
    <div class="spacer"></div>
    <span id="status-line">Initializing...</span>
  </div>
  <div id="metrics-panel"></div>
  <div id="viewer-host"></div>
</div>
<script type="module">
${appBundle}
</script>
</body>
</html>
`;

const appHtmlPath = resolve(root, "dist/app.html");
await writeFile(appHtmlPath, html, "utf8");

const serverOutPath = resolve(root, "dist/server.cjs");
await esbuild.build({
    entryPoints: [resolve(root, "src/server.ts")],
    bundle: true,
    outfile: serverOutPath,
    platform: "node",
    format: "cjs",
    target: "node22",
    sourcemap: false,
    minify: false,
});

const appStat = await readFile(appHtmlPath);
const srvStat = await readFile(serverOutPath);
console.log(`Built ${appHtmlPath}: ${appStat.length} bytes (${(appStat.length / (1024 * 1024)).toFixed(2)} MiB)`);
console.log(`Built ${serverOutPath}: ${srvStat.length} bytes (${(srvStat.length / 1024).toFixed(1)} KiB)`);

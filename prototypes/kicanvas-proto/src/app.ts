import {
    App,
    applyDocumentTheme,
    applyHostStyleVariables,
} from "@modelcontextprotocol/ext-apps";
import {
    KiCanvasEmbedElement,
    LocalFileSystem,
} from "../kicanvas/src/kicanvas/elements/kicanvas-embed.ts";
import { localStorageFallbackUsed } from "../kicanvas/src/base/local-storage.ts";

interface FixtureFileMeta {
    filename: string;
    rawBytes: number;
    gzipBytes: number;
    totalChunks: number;
    chunkBytes: number;
}

interface FixtureMeta {
    id: string;
    label: string;
    files: FixtureFileMeta[];
}

interface OpenResultPayload {
    activeFixture: string;
    fixtures: FixtureMeta[];
}

interface ChunkResultPayload {
    fixture: string;
    filename: string;
    chunkIndex: number;
    totalChunks: number;
    rawBytes: number;
    gzipBytes: number;
    dataB64: string;
}

const cspViolations: string[] = [];
const runtimeErrors: string[] = [];

window.addEventListener("securitypolicyviolation", (e) => {
    cspViolations.push(`${e.violatedDirective}: ${e.blockedURI || "(inline)"}`);
    renderHud();
});

window.addEventListener("error", (e) => {
    runtimeErrors.push(e.message || String(e.error || "Unknown error"));
    renderHud();
});

window.addEventListener("unhandledrejection", (e) => {
    runtimeErrors.push(
        e.reason instanceof Error ? e.reason.message : String(e.reason),
    );
    renderHud();
});

const app = new App(
    { name: "KiCanvas Proto", version: "0.1.0" },
    {},
    { autoResize: false },
);

const rootEl = document.getElementById("root")!;
const fixtureBarEl = document.getElementById("fixture-bar")!;
const pageSelectEl = document.getElementById("page-select") as HTMLSelectElement;
const reloadBtnEl = document.getElementById("reload-btn") as HTMLButtonElement;
const metricsToggleEl = document.getElementById(
    "metrics-toggle",
) as HTMLButtonElement;
const metricsPanelEl = document.getElementById("metrics-panel")!;
const statusLineEl = document.getElementById("status-line")!;
const viewerHostEl = document.getElementById("viewer-host")!;

let fixtures: FixtureMeta[] = [];
let activeFixtureId = "kick_drum_sch";
let currentEmbed: KiCanvasEmbedElement | null = null;
let loadSeq = 0;
let reloadCount = 0;
let metricsExpanded = true;
let statusText = "Connecting to host...";
let lastSelectText = "none";
let activeTiming = {
    fetchMs: 0,
    decompressMs: 0,
    vfsLoadMs: 0,
    totalMs: 0,
    chunks: 0,
    gzipBytes: 0,
    rawBytes: 0,
    pages: 0,
    pcbNets: "n/a",
};

function formatBytes(bytes: number): string {
    if (bytes >= 1024 * 1024) {
        return `${(bytes / (1024 * 1024)).toFixed(2)} MiB`;
    }
    if (bytes >= 1024) {
        return `${(bytes / 1024).toFixed(1)} KiB`;
    }
    return `${bytes} B`;
}

function getActiveCanvas(): HTMLCanvasElement | null {
    if (!currentEmbed?.shadowRoot) {
        return null;
    }
    const apps = currentEmbed.shadowRoot.querySelectorAll(
        "kc-board-app, kc-schematic-app",
    );
    for (const a of apps) {
        const el = a as HTMLElement;
        if (el.hidden) {
            continue;
        }
        const viewerEl = el.shadowRoot?.querySelector(
            "kc-board-viewer, kc-schematic-viewer",
        );
        const canvas = viewerEl?.shadowRoot?.querySelector("canvas");
        if (canvas) {
            return canvas;
        }
    }
    return null;
}

function renderHud() {
    const ctx = app.getHostContext();
    const caps = app.getHostCapabilities();
    const hostRect = viewerHostEl.getBoundingClientRect();
    const canvas = getActiveCanvas();
    const dpr = window.devicePixelRatio || 1;
    const canvasStr = canvas
        ? `${canvas.width}×${canvas.height} (css ${Math.round(canvas.clientWidth)}×${Math.round(canvas.clientHeight)}, dpr ${dpr})`
        : "none";
    const capKeys = caps ? Object.keys(caps).join(", ") || "none" : "pending";
    const cspColor = cspViolations.length === 0 ? "#16a34a" : "#dc2626";
    const errColor = runtimeErrors.length === 0 ? "#16a34a" : "#dc2626";

    statusLineEl.textContent = statusText;
    metricsPanelEl.hidden = !metricsExpanded;
    metricsPanelEl.innerHTML = "";

    const rows: [string, string, string?][] = [
        ["Status", statusText],
        [
            "Timings",
            `fetch ${activeTiming.fetchMs} ms | gunzip ${activeTiming.decompressMs} ms | kicanvas ${activeTiming.vfsLoadMs} ms | total ${activeTiming.totalMs} ms`,
        ],
        [
            "Payload",
            `${activeTiming.chunks} chunks | ${formatBytes(activeTiming.gzipBytes)} gz -> ${formatBytes(activeTiming.rawBytes)} raw`,
        ],
        [
            "Viewport",
            `host ${Math.round(hostRect.width)}×${Math.round(hostRect.height)} | canvas ${canvasStr}`,
        ],
        [
            "Host",
            `theme=${ctx?.theme ?? "?"} | caps=[${capKeys}] | lsFallback=${localStorageFallbackUsed} | reloads=${reloadCount}`,
        ],
        [
            "Model",
            `pages=${activeTiming.pages} | pcb.nets=${activeTiming.pcbNets} | selected=${lastSelectText}`,
        ],
        [
            "CSP",
            cspViolations.length === 0
                ? "0 violations"
                : `${cspViolations.length}: ${cspViolations.slice(-2).join("; ")}`,
            cspColor,
        ],
        [
            "Errors",
            runtimeErrors.length === 0
                ? "0 errors"
                : `${runtimeErrors.length}: ${runtimeErrors.slice(-2).join("; ")}`,
            errColor,
        ],
    ];

    for (const [label, value, color] of rows) {
        const chip = document.createElement("div");
        chip.className = "metric-chip";
        const k = document.createElement("span");
        k.className = "metric-k";
        k.textContent = `${label}: `;
        const v = document.createElement("span");
        v.className = "metric-v";
        v.textContent = value;
        if (color) {
            v.style.color = color;
            v.style.fontWeight = "600";
        }
        chip.append(k, v);
        metricsPanelEl.appendChild(chip);
    }
}

function applySizing(ctx: ReturnType<typeof app.getHostContext>) {
    const dims = ctx?.containerDimensions as
        | { maxHeight?: number; height?: number }
        | undefined;
    if (dims && "maxHeight" in dims && !("height" in dims)) {
        const target = Math.min(600, dims.maxHeight ?? 600);
        document.documentElement.style.height = `${target}px`;
        document.body.style.height = `${target}px`;
        rootEl.style.height = `${target}px`;
        app.sendSizeChanged({ height: target });
    } else {
        document.documentElement.style.height = "100%";
        document.body.style.height = "100%";
        rootEl.style.height = "100%";
    }
}

function renderFixtureButtons() {
    fixtureBarEl.innerHTML = "";
    for (const fx of fixtures) {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className =
            fx.id === activeFixtureId ? "btn btn-active" : "btn";
        btn.textContent = fx.label;
        btn.onclick = () => {
            if (fx.id !== activeFixtureId) {
                activeFixtureId = fx.id;
                renderFixtureButtons();
                void loadFixture(fx.id, false);
            }
        };
        fixtureBarEl.appendChild(btn);
    }
}

function b64ToBytes(b64: string): Uint8Array {
    const bin = atob(b64);
    const out = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) {
        out[i] = bin.charCodeAt(i);
    }
    return out;
}

async function gunzipBytes(chunks: Uint8Array[]): Promise<string> {
    const blob = new Blob(chunks as BlobPart[]);
    const decompressed = blob
        .stream()
        .pipeThrough(new DecompressionStream("gzip"));
    return await new Response(decompressed).text();
}

async function runPool<T>(
    tasks: Array<() => Promise<T>>,
    limit: number,
): Promise<T[]> {
    const results: T[] = new Array(tasks.length);
    let nextIdx = 0;
    async function worker() {
        while (nextIdx < tasks.length) {
            const idx = nextIdx++;
            results[idx] = await tasks[idx]!();
        }
    }
    const workers = Array.from(
        { length: Math.min(limit, tasks.length) },
        () => worker(),
    );
    await Promise.all(workers);
    return results;
}

function attachViewerHooks(embed: KiCanvasEmbedElement, seq: number) {
    const hookSelect = async () => {
        if (seq !== loadSeq) {
            return;
        }
        const apps = embed.shadowRoot?.querySelectorAll(
            "kc-board-app, kc-schematic-app",
        );
        if (apps) {
            for (const a of apps) {
                const viewerApp = a as unknown as {
                    viewerReady?: Promise<boolean>;
                    viewer?: EventTarget;
                };
                if (viewerApp.viewerReady) {
                    await viewerApp.viewerReady;
                }
                if (seq !== loadSeq) {
                    return;
                }
                const viewer = viewerApp.viewer;
                if (viewer && !(viewer as { __protoHooked?: boolean }).__protoHooked) {
                    (viewer as { __protoHooked?: boolean }).__protoHooked = true;
                    viewer.addEventListener("kicanvas:select", (ev: Event) => {
                        const detail = (ev as CustomEvent).detail as {
                            item?: Record<string, unknown>;
                        };
                        const item = detail?.item;
                        if (!item) {
                            lastSelectText = "none";
                        } else if ("reference" in item) {
                            lastSelectText = `${String(item["reference"])} (${String(item["value"] ?? "")})`;
                        } else if ("sheetname" in item) {
                            lastSelectText = `sheet: ${String(item["sheetname"])}`;
                        } else {
                            lastSelectText = item.constructor?.name ?? "item";
                        }
                        renderHud();
                    });
                }
            }
        }
        renderHud();
    };

    embed.project.addEventListener("change", () => {
        if (seq !== loadSeq) {
            return;
        }
        const activePath = embed.project.active_page?.project_path ?? "";
        if (pageSelectEl.value !== activePath) {
            pageSelectEl.value = activePath;
        }
        setTimeout(() => void hookSelect(), 50);
    });

    setTimeout(() => void hookSelect(), 80);
}

async function loadFixture(fixtureId: string, isReload: boolean) {
    const fx = fixtures.find((f) => f.id === fixtureId);
    if (!fx) {
        statusText = `Unknown fixture: ${fixtureId}`;
        renderHud();
        return;
    }

    const seq = ++loadSeq;
    if (isReload) {
        reloadCount += 1;
    }

    const tStart = performance.now();
    lastSelectText = "none";
    pageSelectEl.innerHTML = "";
    pageSelectEl.disabled = true;

    const totalChunks = fx.files.reduce((acc, f) => acc + f.totalChunks, 0);
    const totalGzipBytes = fx.files.reduce((acc, f) => acc + f.gzipBytes, 0);
    const totalRawBytes = fx.files.reduce((acc, f) => acc + f.rawBytes, 0);

    let completedChunks = 0;
    statusText = `Fetching ${fx.label} (0/${totalChunks} chunks)...`;
    renderHud();

    try {
        const chunkSlots = new Map<string, Uint8Array[]>();
        const tasks: Array<() => Promise<void>> = [];

        for (const f of fx.files) {
            const arr = new Array<Uint8Array>(f.totalChunks);
            chunkSlots.set(f.filename, arr);
            for (let idx = 0; idx < f.totalChunks; idx++) {
                tasks.push(async () => {
                    if (seq !== loadSeq) {
                        return;
                    }
                    const res = await app.callServerTool({
                        name: "proto_read_file_chunk",
                        arguments: {
                            fixture: fx.id,
                            filename: f.filename,
                            chunkIndex: idx,
                        },
                    });
                    if (seq !== loadSeq) {
                        return;
                    }
                    if (res.isError) {
                        throw new Error(
                            `Chunk error for ${f.filename}#${idx}: ${JSON.stringify(res.content)}`,
                        );
                    }
                    const sc = res.structuredContent as unknown as ChunkResultPayload;
                    arr[idx] = b64ToBytes(sc.dataB64);
                    completedChunks += 1;
                    statusText = `Fetching ${fx.label} (${completedChunks}/${totalChunks} chunks)...`;
                    renderHud();
                });
            }
        }

        const tFetchStart = performance.now();
        await runPool(tasks, 4);
        if (seq !== loadSeq) {
            return;
        }
        const fetchMs = Math.round(performance.now() - tFetchStart);

        statusText = `Decompressing ${fx.label}...`;
        renderHud();

        const tDecompStart = performance.now();
        const files: File[] = [];
        for (const f of fx.files) {
            const parts = chunkSlots.get(f.filename)!;
            const text = await gunzipBytes(parts);
            if (seq !== loadSeq) {
                return;
            }
            files.push(new File([text], f.filename, { type: "text/plain" }));
        }
        const decompressMs = Math.round(performance.now() - tDecompStart);

        statusText = `Parsing & rendering ${fx.label}...`;
        renderHud();

        if (currentEmbed) {
            currentEmbed.dispose();
            currentEmbed.remove();
            currentEmbed = null;
        }

        const embed = document.createElement(
            "kicanvas-embed",
        ) as KiCanvasEmbedElement;
        embed.setAttribute("controls", "full");
        embed.setAttribute("controlslist", "nodownload nooverlay");
        embed.style.width = "100%";
        embed.style.height = "100%";
        viewerHostEl.appendChild(embed);
        currentEmbed = embed;

        const tLoadStart = performance.now();
        await embed.load_vfs(new LocalFileSystem(files));
        if (seq !== loadSeq) {
            embed.dispose();
            embed.remove();
            return;
        }
        const vfsLoadMs = Math.round(performance.now() - tLoadStart);

        const pages = Array.from(embed.project.pages());
        pageSelectEl.innerHTML = "";
        for (const p of pages) {
            const opt = document.createElement("option");
            opt.value = p.project_path;
            opt.textContent = p.page ? `${p.page}: ${p.name}` : (p.name || p.filename);
            pageSelectEl.appendChild(opt);
        }
        pageSelectEl.value = embed.project.active_page?.project_path ?? "";
        pageSelectEl.disabled = pages.length <= 1;

        const boards = Array.from(embed.project.boards());
        const pcbNets =
            boards.length > 0 ? String(boards[0]!.nets.length) : "n/a";

        activeTiming = {
            fetchMs,
            decompressMs,
            vfsLoadMs,
            totalMs: Math.round(performance.now() - tStart),
            chunks: totalChunks,
            gzipBytes: totalGzipBytes,
            rawBytes: totalRawBytes,
            pages: pages.length,
            pcbNets,
        };
        statusText = `Ready: ${fx.label}`;
        attachViewerHooks(embed, seq);
        renderHud();
    } catch (err) {
        if (seq !== loadSeq) {
            return;
        }
        const msg = err instanceof Error ? err.message : String(err);
        runtimeErrors.push(msg);
        statusText = `Failed: ${msg}`;
        renderHud();
    }
}

pageSelectEl.onchange = () => {
    if (currentEmbed && pageSelectEl.value) {
        currentEmbed.project.set_active_page(pageSelectEl.value);
    }
};

reloadBtnEl.onclick = () => {
    void loadFixture(activeFixtureId, true);
};

metricsToggleEl.onclick = () => {
    metricsExpanded = !metricsExpanded;
    metricsToggleEl.textContent = metricsExpanded ? "Hide Metrics" : "Metrics";
    renderHud();
};

const resizeObserver = new ResizeObserver(() => {
    renderHud();
});
resizeObserver.observe(viewerHostEl);

app.ontoolinput = ({ arguments: args }) => {
    const requested = (args as { fixture?: string } | undefined)?.fixture;
    if (requested) {
        activeFixtureId = requested;
        renderFixtureButtons();
    }
    statusText = `Waiting for server manifest (${requested ?? "default"})...`;
    renderHud();
};

app.ontoolresult = (result) => {
    const sc = result.structuredContent as unknown as
        | OpenResultPayload
        | undefined;
    if (!sc || !Array.isArray(sc.fixtures)) {
        statusText = "Tool returned no fixture manifest";
        renderHud();
        return;
    }
    fixtures = sc.fixtures;
    activeFixtureId = sc.activeFixture || fixtures[0]?.id || "kick_drum_sch";
    renderFixtureButtons();
    void loadFixture(activeFixtureId, false);
};

app.onhostcontextchanged = (ctx) => {
    if (ctx.theme) {
        applyDocumentTheme(ctx.theme);
    }
    if (ctx.styles?.variables) {
        applyHostStyleVariables(ctx.styles.variables);
    }
    applySizing(app.getHostContext());
    renderHud();
};

await app.connect();
const initialCtx = app.getHostContext();
if (initialCtx?.theme) {
    applyDocumentTheme(initialCtx.theme);
}
if (initialCtx?.styles?.variables) {
    applyHostStyleVariables(initialCtx.styles.variables);
}
applySizing(initialCtx);
statusText = "Connected; awaiting tool result...";
renderHud();

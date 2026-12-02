import fs from "node:fs";
import path from "node:path";
import zlib from "node:zlib";
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import {
    registerAppResource,
    registerAppTool,
} from "@modelcontextprotocol/ext-apps/server";
import { z } from "zod";

const REPO_ROOT =
    process.env.KICANVAS_PROTO_REPO ||
    "/Users/brett/Documents/GitHub/konstruct-8-rebuild";
const HTML_PATH =
    process.env.KICANVAS_PROTO_HTML ||
    path.resolve(__dirname, "../dist/app.html");
const RESOURCE_URI = "ui://kicanvas-proto/viewer.html";
const CHUNK_BYTES = 384 * 1024; // 384 KiB raw gzip -> <= 512 KiB base64

const FIXTURES = {
    kick_drum_sch: {
        id: "kick_drum_sch",
        label: "1. Kick Drum (.kicad_sch)",
        paths: ["modules/kick-drum/kicad/kick_drum.kicad_sch"],
    },
    combined_unit_sch: {
        id: "combined_unit_sch",
        label: "2. Combined Unit (7-sheet)",
        paths: [
            "modules/combined-unit/kicad/combined_unit.kicad_pro",
            "modules/combined-unit/kicad/combined_unit.kicad_sch",
            "modules/combined-unit/kicad/combined_power.kicad_sch",
            "modules/combined-unit/kicad/combined_kick.kicad_sch",
            "modules/combined-unit/kicad/combined_snare.kicad_sch",
            "modules/combined-unit/kicad/combined_hi_hat.kicad_sch",
            "modules/combined-unit/kicad/combined_fm_drum.kicad_sch",
            "modules/combined-unit/kicad/combined_mixer.kicad_sch",
        ],
    },
    combined_unit_pcb: {
        id: "combined_unit_pcb",
        label: "3. Combined Unit PCB (13 MiB)",
        paths: [
            "modules/combined-unit/kicad/combined_unit.kicad_pro",
            "modules/combined-unit/kicad/combined_unit.kicad_pcb",
        ],
    },
} as const;

type FixtureId = keyof typeof FIXTURES;

interface CachedFile {
    filename: string;
    absPath: string;
    mtimeMs: number;
    rawBytes: number;
    gzipBuf: Buffer;
}

const gzipCache = new Map<string, CachedFile>();

function getCompressedFile(fixtureId: FixtureId, filename: string): CachedFile {
    const fixture = FIXTURES[fixtureId];
    const relPath = fixture.paths.find((p) => path.basename(p) === filename);
    if (!relPath) {
        throw new Error(
            `File ${filename} is not part of fixture ${fixtureId}`,
        );
    }

    const absPath = path.resolve(REPO_ROOT, relPath);
    const stat = fs.statSync(absPath);
    const cacheKey = `${fixtureId}:${filename}`;
    const existing = gzipCache.get(cacheKey);
    if (
        existing &&
        existing.mtimeMs === stat.mtimeMs &&
        existing.rawBytes === stat.size
    ) {
        return existing;
    }

    const rawBuf = fs.readFileSync(absPath);
    const gzipBuf = zlib.gzipSync(rawBuf, { level: 6 });
    const entry: CachedFile = {
        filename,
        absPath,
        mtimeMs: stat.mtimeMs,
        rawBytes: rawBuf.length,
        gzipBuf,
    };
    gzipCache.set(cacheKey, entry);
    return entry;
}

function buildManifest() {
    return (Object.keys(FIXTURES) as FixtureId[]).map((id) => {
        const fx = FIXTURES[id];
        const files = fx.paths.map((relPath) => {
            const filename = path.basename(relPath);
            const cached = getCompressedFile(id, filename);
            const totalChunks = Math.max(
                1,
                Math.ceil(cached.gzipBuf.length / CHUNK_BYTES),
            );
            return {
                filename,
                rawBytes: cached.rawBytes,
                gzipBytes: cached.gzipBuf.length,
                totalChunks,
                chunkBytes: CHUNK_BYTES,
            };
        });
        return {
            id: fx.id,
            label: fx.label,
            files,
        };
    });
}

const server = new McpServer(
    { name: "kicanvas-proto", version: "0.1.0" },
    {
        capabilities: {
            resources: { listChanged: true },
            tools: { listChanged: true },
        },
    },
);

registerAppResource(
    server,
    "KiCanvas Proto Viewer",
    RESOURCE_URI,
    {
        description:
            "Throwaway prototype (#55) offline KiCanvas viewer for KiCad 10 files.",
        _meta: {
            ui: {
                prefersBorder: false,
            },
        },
    },
    async (uri) => {
        const html = fs.readFileSync(HTML_PATH, "utf8");
        return {
            contents: [
                {
                    uri: uri.href,
                    mimeType: "text/html;profile=mcp-app",
                    text: html,
                    _meta: {
                        ui: {
                            prefersBorder: false,
                        },
                    },
                },
            ],
        };
    },
);

registerAppTool(
    server,
    "open_kicanvas_proto",
    {
        title: "KiCanvas Proto",
        description:
            "Open the throwaway KiCanvas prototype (#55) for KiCad 10 verification in Antigravity.",
        inputSchema: {
            fixture: z
                .enum([
                    "kick_drum_sch",
                    "combined_unit_sch",
                    "combined_unit_pcb",
                ])
                .optional(),
        },
        _meta: {
            ui: {
                resourceUri: RESOURCE_URI,
            },
            "com.google.antigravity/ui": {
                entrypoints: [
                    { type: "aux_pane", title: "KiCanvas Proto" },
                    { type: "global", title: "KiCanvas Proto" },
                ],
            },
        },
    },
    async (args) => {
        const activeFixture: FixtureId = args?.fixture ?? "kick_drum_sch";
        const fixtures = buildManifest();
        return {
            content: [
                {
                    type: "text",
                    text: `Opened KiCanvas Proto (#55) on fixture "${activeFixture}".`,
                },
            ],
            structuredContent: {
                activeFixture,
                fixtures,
            },
        };
    },
);

server.registerTool(
    "proto_read_file_chunk",
    {
        title: "Read prototype fixture file chunk",
        description:
            "App-only chunked gzip+base64 reader for KiCanvas prototype (#55).",
        inputSchema: {
            fixture: z.enum([
                "kick_drum_sch",
                "combined_unit_sch",
                "combined_unit_pcb",
            ]),
            filename: z.string(),
            chunkIndex: z.number().int().min(0),
        },
        _meta: {
            ui: {
                visibility: ["app"],
            },
        },
    },
    async ({ fixture, filename, chunkIndex }) => {
        const cached = getCompressedFile(fixture, filename);
        const totalChunks = Math.max(
            1,
            Math.ceil(cached.gzipBuf.length / CHUNK_BYTES),
        );
        if (chunkIndex >= totalChunks) {
            throw new Error(
                `chunkIndex ${chunkIndex} out of range (totalChunks=${totalChunks})`,
            );
        }
        const start = chunkIndex * CHUNK_BYTES;
        const end = Math.min(cached.gzipBuf.length, start + CHUNK_BYTES);
        const slice = cached.gzipBuf.subarray(start, end);
        const dataB64 = slice.toString("base64");

        return {
            content: [
                {
                    type: "text",
                    text: `${filename} chunk ${chunkIndex + 1}/${totalChunks} (${slice.length} gz bytes)`,
                },
            ],
            structuredContent: {
                fixture,
                filename,
                chunkIndex,
                totalChunks,
                rawBytes: cached.rawBytes,
                gzipBytes: cached.gzipBuf.length,
                dataB64,
            },
        };
    },
);

async function main() {
    const transport = new StdioServerTransport();
    await server.connect(transport);
}

main().catch((err) => {
    console.error("kicanvas-proto server failed:", err);
    process.exit(1);
});

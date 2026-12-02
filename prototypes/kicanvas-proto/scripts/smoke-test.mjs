import assert from "node:assert/strict";
import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import zlib from "node:zlib";
import { spawn } from "node:child_process";

const HOME = process.env.HOME;
const SERVER_PATH = path.join(
    HOME,
    ".gemini/config/plugins/kicanvas-proto/bin/server.cjs",
);
const HTML_PATH = path.join(
    HOME,
    ".gemini/config/plugins/kicanvas-proto/dist/app.html",
);
const REPO_ROOT = "/Users/brett/Documents/GitHub/konstruct-8-rebuild";

const proc = spawn("/opt/homebrew/bin/node", [SERVER_PATH], {
    env: {
        ...process.env,
        KICANVAS_PROTO_REPO: REPO_ROOT,
        KICANVAS_PROTO_HTML: HTML_PATH,
    },
    stdio: ["pipe", "pipe", "pipe"],
});

proc.stderr.on("data", (d) => {
    process.stderr.write(`[server stderr] ${d}`);
});

let buf = "";
const pending = new Map();
let nextId = 1;

proc.stdout.on("data", (chunk) => {
    buf += chunk.toString("utf8");
    let nl;
    while ((nl = buf.indexOf("\n")) !== -1) {
        const line = buf.slice(0, nl).trim();
        buf = buf.slice(nl + 1);
        if (!line) continue;
        const msg = JSON.parse(line);
        if (msg.id !== undefined && pending.has(msg.id)) {
            const { resolve, reject } = pending.get(msg.id);
            pending.delete(msg.id);
            if (msg.error) reject(new Error(JSON.stringify(msg.error)));
            else resolve(msg.result);
        }
    }
});

function rpc(method, params = {}) {
    const id = nextId++;
    return new Promise((resolve, reject) => {
        pending.set(id, { resolve, reject });
        proc.stdin.write(
            JSON.stringify({ jsonrpc: "2.0", id, method, params }) + "\n",
        );
    });
}

function notify(method, params = {}) {
    proc.stdin.write(
        JSON.stringify({ jsonrpc: "2.0", method, params }) + "\n",
    );
}

try {
    const init = await rpc("initialize", {
        protocolVersion: "2024-11-05",
        capabilities: {},
        clientInfo: { name: "smoke-test", version: "1.0.0" },
    });
    assert.ok(init.capabilities?.resources, "resources capability missing");
    assert.ok(init.capabilities?.tools, "tools capability missing");
    notify("notifications/initialized");

    const toolsRes = await rpc("tools/list");
    const openTool = toolsRes.tools.find(
        (t) => t.name === "open_kicanvas_proto",
    );
    const chunkTool = toolsRes.tools.find(
        (t) => t.name === "proto_read_file_chunk",
    );
    assert.ok(openTool, "open_kicanvas_proto missing");
    assert.ok(chunkTool, "proto_read_file_chunk missing");
    assert.equal(
        openTool._meta?.ui?.resourceUri,
        "ui://kicanvas-proto/viewer.html",
        "resourceUri mismatch",
    );
    assert.deepEqual(
        openTool._meta?.["com.google.antigravity/ui"]?.entrypoints,
        [
            { type: "aux_pane", title: "KiCanvas Proto" },
            { type: "global", title: "KiCanvas Proto" },
        ],
    );
    assert.deepEqual(chunkTool._meta?.ui?.visibility, ["app"]);

    const listRes = await rpc("resources/list");
    const viewerResMeta = listRes.resources.find(
        (r) => r.uri === "ui://kicanvas-proto/viewer.html",
    );
    assert.ok(viewerResMeta, "ui:// resource missing from resources/list");
    assert.equal(viewerResMeta.mimeType, "text/html;profile=mcp-app");
    assert.equal(viewerResMeta._meta?.ui?.prefersBorder, false);

    const readRes = await rpc("resources/read", {
        uri: "ui://kicanvas-proto/viewer.html",
    });
    assert.equal(readRes.contents.length, 1);
    assert.equal(readRes.contents[0].mimeType, "text/html;profile=mcp-app");
    assert.equal(readRes.contents[0]._meta?.ui?.prefersBorder, false);
    const htmlBytes = Buffer.byteLength(readRes.contents[0].text, "utf8");
    assert.ok(htmlBytes > 100_000 && htmlBytes < 10 * 1024 * 1024);

    const openRes = await rpc("tools/call", {
        name: "open_kicanvas_proto",
        arguments: {},
    });
    const manifest = openRes.structuredContent;
    assert.equal(manifest.activeFixture, "kick_drum_sch");
    assert.equal(manifest.fixtures.length, 3);
    const combinedSch = manifest.fixtures.find(
        (f) => f.id === "combined_unit_sch",
    );
    const combinedPcb = manifest.fixtures.find(
        (f) => f.id === "combined_unit_pcb",
    );
    assert.equal(combinedSch.files.length, 8);
    assert.equal(combinedPcb.files.length, 2);

    const pcbMeta = combinedPcb.files.find(
        (f) => f.filename === "combined_unit.kicad_pcb",
    );
    assert.ok(pcbMeta, "combined_unit.kicad_pcb missing from manifest");

    const chunkBufs = [];
    for (let i = 0; i < pcbMeta.totalChunks; i++) {
        const chunkRes = await rpc("tools/call", {
            name: "proto_read_file_chunk",
            arguments: {
                fixture: "combined_unit_pcb",
                filename: "combined_unit.kicad_pcb",
                chunkIndex: i,
            },
        });
        assert.ok(!chunkRes.isError, `chunk ${i} returned isError`);
        chunkBufs.push(
            Buffer.from(chunkRes.structuredContent.dataB64, "base64"),
        );
    }

    const reassembledGz = Buffer.concat(chunkBufs);
    assert.equal(reassembledGz.length, pcbMeta.gzipBytes);
    const gunzipped = zlib.gunzipSync(reassembledGz);
    const diskBytes = fs.readFileSync(
        path.join(REPO_ROOT, "modules/combined-unit/kicad/combined_unit.kicad_pcb"),
    );
    const shaActual = crypto.createHash("sha256").update(gunzipped).digest("hex");
    const shaExpected = crypto.createHash("sha256").update(diskBytes).digest("hex");
    assert.equal(shaActual, shaExpected, "PCB SHA-256 mismatch after chunking + gunzip");

    console.log(
        JSON.stringify(
            {
                ok: true,
                htmlBytes,
                pcbRawBytes: diskBytes.length,
                pcbGzipBytes: reassembledGz.length,
                pcbChunks: pcbMeta.totalChunks,
                sha256: shaActual,
            },
            null,
            2,
        ),
    );
} finally {
    proc.kill();
}

#!/usr/bin/env bun
/**
 * Outlaw Type Foundry — Local live type-tester & Bezier inspector server.
 *
 * Usage:
 *   bun run tools/tester/server.ts [--port 4390] [--watch] [--family display]
 */

import { existsSync, readdirSync, readFileSync, statSync, watch as fsWatch } from "node:fs";
import { extname, join, normalize, resolve } from "node:path";

const REPO_ROOT = resolve(import.meta.dir, "..", "..");
const PUBLIC_DIR = resolve(import.meta.dir, "public");
const BUILD_DIR = resolve(REPO_ROOT, "build");
const PROOFS_DIR = resolve(REPO_ROOT, "proofs");

const args = process.argv.slice(2);
const flagIndex = (name: string) => args.indexOf(name);
const portIdx = flagIndex("--port");
const famIdx = flagIndex("--family");
const PORT = portIdx >= 0 ? Number(args[portIdx + 1]) : Number(process.env.PORT || 4390);
const FAMILY = famIdx >= 0 ? args[famIdx + 1] : "display";
const WATCH_MODE = args.includes("--watch");

const MIME: Record<string, string> = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "application/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".pdf": "application/pdf",
  ".woff2": "font/woff2",
  ".ttf": "font/ttf",
  ".otf": "font/otf",
};

const clients = new Set<ReadableStreamDefaultController<Uint8Array>>();
const encoder = new TextEncoder();

function broadcastReload(reason = "build") {
  const msg = encoder.encode(`event: reload\ndata: ${JSON.stringify({ reason, ts: Date.now() })}\n\n`);
  for (const ctrl of clients) {
    try {
      ctrl.enqueue(msg);
    } catch {
      clients.delete(ctrl);
    }
  }
}

let watcherProc: ReturnType<typeof Bun.spawn> | null = null;
if (WATCH_MODE) {
  watcherProc = Bun.spawn(["uv", "run", "python", "scripts/watch.py", "--family", FAMILY], {
    cwd: REPO_ROOT,
    stdout: "inherit",
    stderr: "inherit",
  });
  process.on("SIGINT", () => {
    watcherProc?.kill();
    process.exit(0);
  });
  process.on("SIGTERM", () => {
    watcherProc?.kill();
    process.exit(0);
  });
}

// Watch build/.reload for font updates
if (existsSync(BUILD_DIR)) {
  let lastMtime = 0;
  try {
    fsWatch(BUILD_DIR, (_event, filename) => {
      if (!filename || filename === ".reload" || filename.endsWith(".json")) {
        const marker = join(BUILD_DIR, ".reload");
        const mtime = existsSync(marker) ? statSync(marker).mtimeMs : Date.now();
        if (mtime !== lastMtime) {
          lastMtime = mtime;
          broadcastReload(filename || "build");
        }
      }
    });
  } catch {
    // Polling fallback not needed when build dir isn't ready yet
  }
}

function listFamilies() {
  if (!existsSync(BUILD_DIR)) return [];
  const results = [];
  for (const entry of readdirSync(BUILD_DIR, { withFileTypes: true })) {
    if (!entry.isDirectory()) continue;
    const manifestPath = join(BUILD_DIR, entry.name, "manifest.json");
    if (existsSync(manifestPath)) {
      try {
        results.push(JSON.parse(readFileSync(manifestPath, "utf-8")));
      } catch {
        // skip malformed manifest mid-write
      }
    }
  }
  return results;
}

function safeFile(baseDir: string, relPath: string): Response | null {
  const clean = normalize(relPath).replace(/^(\.\.(\/|\\|$))+/, "");
  const full = resolve(baseDir, clean);
  if (!full.startsWith(baseDir) || !existsSync(full) || statSync(full).isDirectory()) {
    return null;
  }
  const ext = extname(full).toLowerCase();
  return new Response(Bun.file(full), {
    headers: {
      "Content-Type": MIME[ext] || "application/octet-stream",
      "Cache-Control": "no-store",
    },
  });
}

const server = Bun.serve({
  hostname: "127.0.0.1",
  port: PORT,
  idleTimeout: 0,
  fetch(req) {
    const url = new URL(req.url);
    const { pathname } = url;

    if (pathname === "/api/families") {
      return Response.json(
        { defaultFamily: FAMILY, families: listFamilies() },
        { headers: { "Cache-Control": "no-store" } }
      );
    }

    if (pathname === "/api/events") {
      let controllerRef: ReadableStreamDefaultController<Uint8Array> | null = null;
      const stream = new ReadableStream<Uint8Array>({
        start(controller) {
          controllerRef = controller;
          clients.add(controller);
          controller.enqueue(encoder.encode(`event: ready\ndata: {"ok":true}\n\n`));
        },
        cancel() {
          if (controllerRef) clients.delete(controllerRef);
        },
      });
      return new Response(stream, {
        headers: {
          "Content-Type": "text/event-stream",
          "Cache-Control": "no-cache",
          Connection: "keep-alive",
        },
      });
    }

    if (pathname.startsWith("/build/")) {
      const resp = safeFile(BUILD_DIR, pathname.slice("/build/".length));
      if (resp) return resp;
      return new Response("Not found", { status: 404 });
    }

    if (pathname.startsWith("/proofs/")) {
      const resp = safeFile(PROOFS_DIR, pathname.slice("/proofs/".length));
      if (resp) return resp;
      return new Response("Not found", { status: 404 });
    }

    const rel = pathname === "/" ? "index.html" : pathname.slice(1);
    const resp = safeFile(PUBLIC_DIR, rel);
    if (resp) return resp;

    return new Response("Not found", { status: 404 });
  },
});

console.log(`Outlaw Type Foundry tester running at http://127.0.0.1:${server.port} (family=${FAMILY}, watch=${WATCH_MODE})`);

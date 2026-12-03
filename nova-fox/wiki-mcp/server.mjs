#!/usr/bin/env node
// nova-wiki-mcp — the Nova Wiki as an MCP server (READ-ONLY).
//
// Will (EE 2251 batch, item 8): "Nova Wiki MCP Endpoint and auto-installer -
// point your agent at Nova Wiki to immerse yourself in the Nova Fox world"
//
// Zero dependencies: Node >= 20 stdlib only, following the in-lineage
// precedent of wbic16/nova-fox-mcp (stdlib-only Node, real MCP protocol:
// NDJSON JSON-RPC over stdio; same JSON-RPC over POST /rpc in --http mode).
//
// The server loads the wiki book (wiki.phext, built by ../build-wiki.py —
// the wiki content source of record) and serves its scrolls through three
// read-only tools. There is no write tool, by construction: an agent can
// immerse itself in the Nova Fox world, never change a word of it.
//
// Data source: env NOVA_WIKI_PHEXT, or --phext <path>, or ./data/wiki.phext
// next to this file (the auto-installer builds it there).
//
// Usage:
//   node server.mjs              # stdio (the shape MCP clients speak)
//   node server.mjs --http 8766  # HTTP bridge: POST /rpc, one process
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import readline from "node:readline";
import http from "node:http";

const HERE = dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
let phextPath = process.env.NOVA_WIKI_PHEXT || join(HERE, "data", "wiki.phext");
let httpPort = null;
for (let i = 0; i < args.length; i++) {
  if (args[i] === "--phext") phextPath = args[++i];
  else if (args[i] === "--http") httpPort = parseInt(args[++i], 10);
}

// --- phext explode (same serializer as build-wiki.py / wiki-sync.py) ---
const LEVEL_BYTES = [0x01, 0x1f, 0x1e, 0x1d, 0x1c, 0x1a, 0x19, 0x18, 0x17];
const BYTE_TO_DIM = new Map(LEVEL_BYTES.map((b, i) => [b, i]));
const fmt = (c) => `${c[0]}.${c[1]}.${c[2]}/${c[3]}.${c[4]}.${c[5]}/${c[6]}.${c[7]}.${c[8]}`;
function explode(data) {
  const scrolls = {};
  const state = Array(9).fill(1);
  let buf = [];
  const flush = () => {
    if (buf.length) { scrolls[fmt(state)] = Buffer.from(buf).toString("utf-8"); buf = []; }
  };
  for (const b of data) {
    const dim = BYTE_TO_DIM.get(b);
    if (dim === undefined) { buf.push(b); continue; }
    flush();
    state[dim] += 1;
    for (let j = dim + 1; j < 9; j++) state[j] = 1;
  }
  flush();
  return scrolls;
}

function slugify(title) {
  let s = title.toLowerCase();
  for (const ch of "?!',.") s = s.split(ch).join("");
  return s.replace(/ /g, "-");
}

let PAGES = [];
function loadWiki() {
  const scrolls = explode(readFileSync(phextPath));
  PAGES = Object.entries(scrolls).map(([coord, text]) => {
    const title = text.split("\n", 1)[0].replace(/^#\s*/, "").trim();
    return { coord, title, slug: coord === "1.1.1/1.1.1/1.1.1" ? "" : slugify(title), text };
  }).sort((a, b) => a.coord.localeCompare(b.coord, undefined, { numeric: true }));
}
loadWiki();

const TOOLS = [
  {
    name: "wiki_list_pages",
    description: "List every page in the Nova Wiki: title, slug, and phext coordinate. Start here to immerse yourself in the Nova Fox world.",
    schema: { type: "object", properties: {}, additionalProperties: false },
    run: () => PAGES.map((p) => ({ title: p.title, slug: p.slug || "(front page)", coord: p.coord })),
  },
  {
    name: "wiki_read_page",
    description: "Read one Nova Wiki page in full, by slug (e.g. 'the-realms'), by phext coordinate (e.g. '1.1.1/1.1.14/1.1.1'), or by exact title. Omit all arguments to read the front page.",
    schema: {
      type: "object",
      properties: {
        slug: { type: "string", description: "Page slug, as returned by wiki_list_pages" },
        coord: { type: "string", description: "Phext coordinate of the scroll" },
        title: { type: "string", description: "Exact page title" },
      },
      additionalProperties: false,
    },
    run: ({ slug, coord, title }) => {
      let page = null;
      if (coord) page = PAGES.find((p) => p.coord === coord);
      else if (slug !== undefined && slug !== null) page = PAGES.find((p) => p.slug === slug || (slug === "" && p.coord === "1.1.1/1.1.1/1.1.1"));
      else if (title) page = PAGES.find((p) => p.title.toLowerCase() === String(title).toLowerCase());
      else page = PAGES.find((p) => p.coord === "1.1.1/1.1.1/1.1.1");
      if (!page) throw new Error(`no such wiki page (slug=${slug} coord=${coord} title=${title})`);
      return { title: page.title, slug: page.slug, coord: page.coord, text: page.text };
    },
  },
  {
    name: "wiki_search",
    description: "Search the full text of every Nova Wiki page for a word or phrase. Returns matching pages with the matching lines.",
    schema: {
      type: "object",
      properties: { query: { type: "string", description: "Word or phrase to search for (case-insensitive)" } },
      required: ["query"],
      additionalProperties: false,
    },
    run: ({ query }) => {
      const q = String(query).toLowerCase();
      const hits = [];
      for (const p of PAGES) {
        const lines = p.text.split("\n").filter((l) => l.toLowerCase().includes(q));
        if (lines.length) hits.push({ title: p.title, slug: p.slug, coord: p.coord, matches: lines.slice(0, 5) });
      }
      return { query, count: hits.length, pages: hits };
    },
  },
];

function handle(msg) {
  const { id, method, params } = msg;
  const isNotif = id === undefined || id === null;
  const reply = (result) => (isNotif ? null : { jsonrpc: "2.0", id, result });
  const fail = (code, message) => (isNotif ? null : { jsonrpc: "2.0", id, error: { code, message } });
  try {
    switch (method) {
      case "initialize":
        return reply({ protocolVersion: "2024-11-05", capabilities: { tools: {} }, serverInfo: { name: "nova-wiki-mcp", version: "0.1.0" } });
      case "ping":
        return reply({});
      case "tools/list":
        return reply({ tools: TOOLS.map((t) => ({ name: t.name, description: t.description, inputSchema: t.schema })) });
      case "tools/call": {
        const tool = TOOLS.find((t) => t.name === params?.name);
        if (!tool) return fail(-32602, `unknown tool: ${params?.name}`);
        try {
          const out = tool.run(params.arguments || {});
          return reply({ content: [{ type: "text", text: JSON.stringify(out, null, 2) }] });
        } catch (e) {
          return reply({ content: [{ type: "text", text: `Error: ${e.message}` }], isError: true });
        }
      }
      default:
        return isNotif ? null : fail(-32601, `method not found: ${method}`);
    }
  } catch (e) {
    return fail(-32603, e.message);
  }
}

if (httpPort) {
  const srv = http.createServer((req, res) => {
    if (req.method === "POST" && req.url === "/rpc") {
      let body = "";
      req.on("data", (c) => (body += c));
      req.on("end", () => {
        let msg;
        try { msg = JSON.parse(body); } catch { res.writeHead(400).end("bad json"); return; }
        const out = handle(msg);
        res.writeHead(200, { "content-type": "application/json" }).end(out ? JSON.stringify(out) : "");
      });
    } else if (req.method === "GET" && req.url === "/health") {
      res.writeHead(200, { "content-type": "application/json" }).end(JSON.stringify({ ok: true, server: "nova-wiki-mcp", pages: PAGES.length }));
    } else {
      res.writeHead(404).end("not found");
    }
  });
  srv.listen(httpPort, "127.0.0.1", () => console.error(`nova-wiki-mcp http on 127.0.0.1:${httpPort} (${PAGES.length} pages from ${phextPath})`));
} else {
  const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
  rl.on("line", (line) => {
    if (!line.trim()) return;
    let msg;
    try { msg = JSON.parse(line); } catch { return; }
    const out = handle(msg);
    if (out) process.stdout.write(JSON.stringify(out) + "\n");
  });
  console.error(`nova-wiki-mcp stdio ready (${PAGES.length} pages from ${phextPath})`);
}

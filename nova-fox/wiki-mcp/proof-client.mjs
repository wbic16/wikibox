#!/usr/bin/env node
// proof-client.mjs — connects to nova-wiki-mcp as a REAL MCP client over
// stdio (NDJSON JSON-RPC, the protocol itself — no internal imports),
// runs initialize + tools/list + one call of each tool, and records the
// full transcript as evidence.
//
// Usage: node proof-client.mjs [transcriptOut.json]
import { spawn } from "node:child_process";
import { writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import readline from "node:readline";

const HERE = dirname(fileURLToPath(import.meta.url));
const OUT = process.argv[2] || join(HERE, "evidence", "proof-transcript.json");
const calls = [];
let seq = 0;
const pend = new Map();
const proc = spawn("node", [join(HERE, "server.mjs")], { stdio: ["pipe", "pipe", "inherit"] });
const rl = readline.createInterface({ input: proc.stdout, crlfDelay: Infinity });
rl.on("line", (line) => {
  let m; try { m = JSON.parse(line); } catch { return; }
  if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); }
});
function send(method, params) {
  const id = ++seq;
  return new Promise((res, rej) => {
    const tm = setTimeout(() => rej(new Error("timeout " + method)), 30000);
    pend.set(id, (m) => { clearTimeout(tm); calls.push({ method, params, result: m.result ?? null, error: m.error ?? null }); res(m); });
    proc.stdin.write(JSON.stringify({ jsonrpc: "2.0", id, method, params }) + "\n");
  });
}
const call = (name, args) => send("tools/call", { name, arguments: args });

await send("initialize", { protocolVersion: "2024-11-05", capabilities: {}, clientInfo: { name: "nova-wiki-proof-client", version: "0.1.0" } });
proc.stdin.write(JSON.stringify({ jsonrpc: "2.0", method: "notifications/initialized" }) + "\n");
await send("tools/list", {});
const list = await call("wiki_list_pages", {});
const pages = JSON.parse(list.result.content[0].text);
console.log(`wiki_list_pages -> ${pages.length} pages`);
const target = pages.find((p) => p.slug === "waypoints-and-bosses") || pages[1];
const read = await call("wiki_read_page", { slug: target.slug });
const page = JSON.parse(read.result.content[0].text);
console.log(`wiki_read_page(${target.slug}) -> "${page.title}" @ ${page.coord}, ${page.text.length} chars`);
const search = await call("wiki_search", { query: "eleven pieces" });
const hits = JSON.parse(search.result.content[0].text);
console.log(`wiki_search("eleven pieces") -> ${hits.count} pages`);
proc.stdin.end();
writeFileSync(OUT, JSON.stringify({ server: "nova-wiki-mcp", transport: "stdio NDJSON JSON-RPC", calls }, null, 2));
console.log(`transcript -> ${OUT}`);

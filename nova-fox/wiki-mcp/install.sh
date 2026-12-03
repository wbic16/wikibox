#!/bin/bash
# Nova Wiki MCP — auto-installer (item 8, EE 2251 batch).
# One step: point your agent at the Nova Wiki.
#
#   bash install.sh [--config <mcp-config.json>] [--http-port <port>]
#
# What it does:
#   1. Builds the wiki book (data/wiki.phext) from ../build-wiki.py, the
#      wiki content source of record — skipped if a fresh build exists,
#      unless --rebuild is given.
#   2. Writes/merges the "nova-wiki" MCP server entry into the agent's
#      MCP client config (default: ~/.claude.json, Claude Code's config;
#      override with --config or $MCP_CONFIG). Existing entries are kept.
#   3. Prints the one command that runs the server.
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
CONFIG="${MCP_CONFIG:-$HOME/.claude.json}"
REBUILD=0
while [ $# -gt 0 ]; do
  case "$1" in
    --config) CONFIG="$2"; shift 2;;
    --rebuild) REBUILD=1; shift;;
    *) echo "unknown arg: $1" >&2; exit 2;;
  esac
done

mkdir -p "$HERE/data"
if [ "$REBUILD" = 1 ] || [ ! -f "$HERE/data/wiki.phext" ]; then
  EE=$(( ($(date +%s) - 1795327200) / 420 + 1 ))
  python3 "$HERE/../build-wiki.py" "$EE" "$HERE/data"
  echo "built data/wiki.phext (EE $EE)"
fi

CONFIG="$CONFIG" SERVER="$HERE/server.mjs" PHEXT="$HERE/data/wiki.phext" node -e '
const fs = require("fs");
const path = process.env.CONFIG;
let cfg = {};
try { cfg = JSON.parse(fs.readFileSync(path, "utf8")); } catch {}
cfg.mcpServers = cfg.mcpServers || {};
cfg.mcpServers["nova-wiki"] = {
  command: "node",
  args: [process.env.SERVER],
  env: { NOVA_WIKI_PHEXT: process.env.PHEXT }
};
fs.writeFileSync(path, JSON.stringify(cfg, null, 2) + "\n");
console.log("MCP config written: " + path + " (server entry: nova-wiki)");
'
echo
echo "Point your agent at the Nova Wiki — the one command that runs the server:"
echo "  node $HERE/server.mjs"
echo "Restart your agent (or reload its MCP config) and the wiki tools appear:"
echo "  wiki_list_pages · wiki_read_page · wiki_search   (read-only)"

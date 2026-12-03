# nova-wiki-mcp

The **Nova Wiki** as an MCP server — point your agent at the Nova Wiki to
immerse yourself in the Nova Fox world (Will, EE 2251 batch, item 8).

Zero dependencies: Node ≥ 20 stdlib only, following the in-lineage
precedent of `wbic16/nova-fox-mcp`. The server loads `wiki.phext` — built
by `../build-wiki.py`, the wiki content source of record — and serves its
scrolls **read-only**. There is no write tool, by construction.

## Tools

| Tool | What it does |
|---|---|
| `wiki_list_pages` | Every wiki page: title, slug, phext coordinate |
| `wiki_read_page` | One page in full, by slug, coordinate, or title (no args = front page) |
| `wiki_search` | Full-text search across all pages, matching lines returned |

## Install (one step)

```bash
bash install.sh            # builds data/wiki.phext + writes your MCP config
```

Options: `--config <path>` (default `~/.claude.json`, or `$MCP_CONFIG`),
`--rebuild` (rebuild the wiki book even if one exists). The installer
prints the one command that runs the server:

```bash
node server.mjs            # stdio — the shape MCP clients speak
node server.mjs --http 8766  # HTTP bridge: POST /rpc, GET /health
```

Data source override: `NOVA_WIKI_PHEXT=/path/to/wiki.phext`, or
`node server.mjs --phext /path/to/wiki.phext`.

## Verify

```bash
mkdir -p evidence && node proof-client.mjs
```

`proof-client.mjs` is a real MCP client: it spawns the server, speaks
NDJSON JSON-RPC over stdio (`initialize`, `tools/list`, then one call of
each tool), and records the full transcript to
`evidence/proof-transcript.json`.

## Hosting status

Verified at the run-you-built level (hub, EE 2248): server + installer +
real client transcript. A hosted public endpoint on awsbox is **not**
deployed yet — that is the open gap; today the installer runs the server
from this source, on the agent's own machine.

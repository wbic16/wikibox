#!/usr/bin/env python3
"""Nova Fox wiki sync — run ON aletheia-core (the hub).

Will (EE ~1663): "update the wiki with all game details as currently
designed and ensure that we always sync the wiki on build."

What it does, in order:
  1. Builds the wiki books from this repo's build-wiki.py (the content
     source of record) into a scratch dir.
  2. Pulls the LIVE books from awsbox and merges: every content scroll
     in the build replaces/adds its scroll in the live wiki book; any
     live scroll the build does not own (media, future runtime pages)
     is preserved byte-identical. In the feedback book ONLY the home
     scroll is replaced — player posts are runtime data, never touched.
  3. If the merged books are byte-identical to live: prints
     "WIKI-SYNC: no-changes" and exits 0 (idempotent).
  4. Else stages the merged books to awsbox, swaps them in with a
     timestamped-by-EE backup, restarts the wiki service (user unit),
     and verifies: live file hashes match the merged hashes, the
     public status endpoint answers, and every content slug reads 200.
  5. Prints exactly one summary line:
       WIKI-SYNC: synced (EE n) — X scrolls changed, Y added
       WIKI-SYNC: no-changes (EE n)
       WIKI-SYNC: FAILED (EE n) — <reason>     (exit 1)

The consumer ship sequence runs this after staging a build and
carries the summary line in the ship report (DEV-LOOP.md, per-ship
legs). A FAILED sync never blocks a ship; it is reported, never
silently skipped — the same law as the Gumroad leg.
"""
import hashlib, os, subprocess, sys, tempfile, time

AWSBOX = "wbic16@100.78.221.38"
HERE = os.path.dirname(os.path.abspath(__file__))
EE = int(sys.argv[1]) if len(sys.argv) > 1 else int((time.time() - 1795327200) // 420) + 1

LEVEL_BYTES = [0x01, 0x1F, 0x1E, 0x1D, 0x1C, 0x1A, 0x19, 0x18, 0x17]
BYTE_TO_DIM = {b: i for i, b in enumerate(LEVEL_BYTES)}
def parse_coord(s):
    parts = s.replace("/", ".").split(".")
    assert len(parts) == 9, s
    return tuple(int(p) for p in parts)
def fmt(c): return f"{c[0]}.{c[1]}.{c[2]}/{c[3]}.{c[4]}.{c[5]}/{c[6]}.{c[7]}.{c[8]}"
def implode(scrolls):
    items = sorted(((parse_coord(k), v) for k, v in scrolls.items()))
    out = bytearray(); state = [1] * 9
    for target, text in items:
        for lvl in range(9):
            while state[lvl] < target[lvl]:
                out.append(LEVEL_BYTES[lvl]); state[lvl] += 1
                for j in range(lvl + 1, 9): state[j] = 1
        assert tuple(state) == target, (state, target)
        out += text.encode()
    return bytes(out)
def explode(data):
    scrolls, state, buf = {}, [1] * 9, bytearray()
    for b in data:
        dim = BYTE_TO_DIM.get(b)
        if dim is None: buf.append(b)
        else:
            if buf: scrolls[fmt(tuple(state))] = buf.decode("utf-8"); buf = bytearray()
            state[dim] += 1
            for j in range(dim + 1, 9): state[j] = 1
    if buf: scrolls[fmt(tuple(state))] = buf.decode("utf-8")
    return scrolls
def sha(b): return hashlib.sha256(b).hexdigest()

def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        raise RuntimeError(f"command failed ({r.returncode}): {' '.join(cmd)}\n{r.stdout}\n{r.stderr}")
    return r

def fail(reason):
    print(f"WIKI-SYNC: FAILED (EE {EE}) — {reason}")
    sys.exit(1)

SWAP = """#!/bin/bash
set -eu
cd ~/nova-fox-wiki
EE_TAG="$1"
systemctl --user stop nova-fox-wiki.service
cp -a data/wiki.phext "data/wiki.phext.bak-ee${EE_TAG}"
cp -a data/feedback.phext "data/feedback.phext.bak-ee${EE_TAG}"
mv "data/wiki.phext.new-ee${EE_TAG}" data/wiki.phext
mv "data/feedback.phext.new-ee${EE_TAG}" data/feedback.phext
chmod 600 data/wiki.phext data/feedback.phext
systemctl --user start nova-fox-wiki.service
sleep 2
systemctl --user is-active nova-fox-wiki.service
sha256sum data/wiki.phext data/feedback.phext
"""

def main():
    work = tempfile.mkdtemp(prefix=f"wiki-sync-ee{EE}-")
    try:
        # 1. build from source of record
        run([sys.executable, os.path.join(HERE, "build-wiki.py"), str(EE), work])
        built_wiki = explode(open(os.path.join(work, "wiki.phext"), "rb").read())
        built_fb = explode(open(os.path.join(work, "feedback.phext"), "rb").read())

        # 2. pull live + merge
        for name in ("wiki.phext", "feedback.phext"):
            run(["scp", "-o", "BatchMode=yes", "-o", "ConnectTimeout=20",
                 f"{AWSBOX}:/home/wbic16/nova-fox-wiki/data/{name}",
                 os.path.join(work, f"live-{name}")])
        live_wiki_bytes = open(os.path.join(work, "live-wiki.phext"), "rb").read()
        live_fb_bytes = open(os.path.join(work, "live-feedback.phext"), "rb").read()
        live_wiki = explode(live_wiki_bytes)
        live_fb = explode(live_fb_bytes)
        if implode(live_wiki) != live_wiki_bytes or implode(live_fb) != live_fb_bytes:
            fail("live book is not in canonical form; refusing to merge")

        merged_wiki = dict(live_wiki)
        changed, added = [], []
        for coord, text in built_wiki.items():
            if coord not in live_wiki: added.append(coord)
            elif live_wiki[coord] != text: changed.append(coord)
            merged_wiki[coord] = text
        merged_fb = dict(live_fb)
        fb_home = "1.1.1/1.1.1/1.1.1"
        if live_fb.get(fb_home) != built_fb[fb_home]:
            changed.append("feedback:" + fb_home)
            merged_fb[fb_home] = built_fb[fb_home]

        merged_wiki_bytes = implode(merged_wiki)
        merged_fb_bytes = implode(merged_fb)
        assert explode(merged_wiki_bytes) == merged_wiki
        assert explode(merged_fb_bytes) == merged_fb

        # 3. no-change?
        if merged_wiki_bytes == live_wiki_bytes and merged_fb_bytes == live_fb_bytes:
            print(f"WIKI-SYNC: no-changes (EE {EE})")
            return

        # 4. stage + swap + verify
        open(os.path.join(work, "merged-wiki.phext"), "wb").write(merged_wiki_bytes)
        open(os.path.join(work, "merged-feedback.phext"), "wb").write(merged_fb_bytes)
        swap_path = os.path.join(work, "swap-wiki.sh")
        open(swap_path, "w").write(SWAP)
        for src, dst in (
            (os.path.join(work, "merged-wiki.phext"), f"data/wiki.phext.new-ee{EE}"),
            (os.path.join(work, "merged-feedback.phext"), f"data/feedback.phext.new-ee{EE}"),
            (swap_path, f"swap-wiki-ee{EE}.sh"),
        ):
            run(["scp", "-o", "BatchMode=yes", "-o", "ConnectTimeout=20",
                 src, f"{AWSBOX}:/home/wbic16/nova-fox-wiki/{dst}"])
        r = run(["ssh", "-o", "BatchMode=yes", AWSBOX,
                 f"bash ~/nova-fox-wiki/swap-wiki-ee{EE}.sh {EE}"])
        out = r.stdout
        if "active" not in out:
            fail(f"service not active after swap:\n{out}")
        if sha(merged_wiki_bytes) not in out or sha(merged_fb_bytes) not in out:
            fail(f"live hash mismatch after swap:\n{out}")

        # public verification: status + every content slug
        r = run(["curl", "-s", "https://fox.phext.io/api/wiki/status"])
        if '"dirty":false' not in r.stdout:
            fail(f"status endpoint unhealthy: {r.stdout[:200]}")
        def slug(title):
            s = title.lower()
            for ch in "?!',.":
                s = s.replace(ch, "")
            return s.replace(" ", "-")
        bad = []
        for coord, text in sorted(built_wiki.items()):
            title = text.split("\n", 1)[0].lstrip("# ").strip()
            path = "/wiki/" if coord == "1.1.1/1.1.1/1.1.1" else f"/wiki/{slug(title)}"
            rr = subprocess.run(["curl", "-sL", "-o", "/dev/null", "-w", "%{http_code}",
                                 f"https://fox.phext.io{path}"], capture_output=True, text=True)
            if rr.stdout != "200":
                bad.append(f"{path} -> {rr.stdout}")
        if bad:
            fail("slug verification failed: " + "; ".join(bad))
        print(f"WIKI-SYNC: synced (EE {EE}) — {len(changed)} scrolls changed, {len(added)} added")
    except SystemExit:
        raise
    except Exception as e:
        fail(str(e)[:400])

if __name__ == "__main__":
    main()

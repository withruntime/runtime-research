#!/bin/bash
# The checks on ourselves, after the count, on ten projects: is every file back the moment "again" ends, their authors' own lockfiles, a slower network. As root, after run.sh.
set -e -o pipefail
cd "$(dirname "$0")"; export R=${R:-/srv/pm} LANES=1; O=$R/out
ten=$(python3 -I - "$R/draw/draw.json" "$O/first-pass.jsonl" <<'P'
import json, sys
f = {}
for l in open(sys.argv[2]):
    r = json.loads(l)
    if r["kind"] == "fill": f[r["project"], r["with"]] = r["rc"] == 0 and not r["not_there"]
print(*[d["name"] for d in json.load(open(sys.argv[1])) if d["why"] == "kept" and all(f.get((d["name"], w)) for w in ("npm", "pnpm", "Yarn", "Bun"))][:10])   # the first ten of the lot that all four can install
P
)
echo "TEN: $ten"; rm -f $O/look.jsonl $O/own-lockfile*.jsonl $O/slow-network.jsonl
export RATE=1gbit RTT_MS=10; bash setup.sh | tail -1; KEEP=look python3 -I drive.py count 1 1 look $ten
KEEP=1 python3 -I drive.py count 1 1 own-lockfile-uncounted $ten; KEEP=1 python3 -I drive.py count 3 1 own-lockfile $ten
export RATE=100mbit RTT_MS=40; bash setup.sh | tail -1; python3 -I drive.py count 3 1 slow-network $ten
echo "CHECKS DONE"

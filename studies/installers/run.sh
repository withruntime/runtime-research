#!/bin/bash
# Runs the race again with one command: the draw, the first pass, the count, and again every run that had to wait for the real registry. On an empty Ubuntu 24.04 machine with 16 processors, 32 GB of memory and 80 GB of free disk:
#   sudo bash run.sh            all 100 projects, about 9 hours
#   sudo bash run.sh OWNER/NAME...   only these
# Then, if you want the checks on the page too: sudo bash checks.sh, and sudo bash again.sh.
# Use a machine you can throw away: it installs strangers' packages, though none of their programs is started.
set -eu
cd "$(dirname "$0")"; HERE=$PWD; export R=${R:-/srv/pm} RATE=${RATE:-1gbit} RTT_MS=${RTT_MS:-10}; LANES=${LANES:-1}; mkdir -p "$R"
has() { local c; for c; do command -v $c >/dev/null || return 1; done; }
has git python3 curl xz || { apt-get update -qq; apt-get install -y -qq git python3 curl xz-utils; }
[ -e "$R/draw/draw.json" ] || { mkdir -p "$R/draw"; cp data/draw.json data/population.json "$R/draw/"; }; python3 -I fetch.py data/draw.json "$R/projects" "$@"
LANES=$LANES bash setup.sh
python3 -I drive.py fill 3 "$LANES" first-pass "$@"
seen=$(wc -l < "$R/log/access.log"); python3 -I drive.py count 3 "$LANES" count "$@"
python3 -I went_out.py "$R/log/access.log" "$R/out/count.jsonl" "$seen" > "$R/draw/went-out.jsonl"; seen=$(wc -l < "$R/log/access.log")
for w in npm pnpm Yarn Bun; do
  late=$(python3 -I -c 'import json, sys; print(*sorted({r[0] for r in map(json.loads, open(sys.argv[1])) if r[1] == sys.argv[2] and r[2] == "ci"}))' "$R/draw/went-out.jsonl" $w)
  [ -z "$late" ] || KEEP=ci ONLY=$w python3 -I drive.py count 9 "$LANES" "count-again-$w" $late  # pnpm asks after other packages in each run, so a new mirror needs a few; the count takes the first that found everything
done
rm -f "$R/draw/count-again.jsonl"; for f in "$R"/out/count-again-*.jsonl; do [ ! -e "$f" ] || cat "$f" >> "$R/draw/count-again.jsonl"; done
[ ! -e "$R/draw/count-again.jsonl" ] || python3 -I went_out.py "$R/log/access.log" "$R/draw/count-again.jsonl" "$seen" > "$R/draw/count-again-went-out.jsonl"
cat "$R/out/first-pass.jsonl" "$R/out/count.jsonl" > "$R/out/raw.jsonl"; python3 -I count.py "$R/out/raw.jsonl" "$R/draw/draw.json" > "$R/out/results.json"
echo "DONE: $R/out/results.json"

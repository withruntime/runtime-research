"""Which counted runs made the mirror go to the real registry: by the method they are thrown out and run again. One JSON list a line: project, installer, case, rep, files.

  python3 -I went_out.py access.log RUNS.jsonl [SKIP_LINES [LOG_LINES_OUT]]

With LOG_LINES_OUT, the log lines themselves are kept there too, each after its run.
"""
import bisect, collections, json, sys
skip = int(sys.argv[3]) if len(sys.argv) > 3 else 0; runs = [json.loads(l) for l in open(sys.argv[2])]; runs = sorted((r for r in runs if r["kind"] == "run"), key=lambda r: r["at"]); ends = [r["at"] for r in runs]; c = collections.Counter(); kept = open(sys.argv[4], "w") if len(sys.argv) > 4 else None
for i, l in enumerate(open(sys.argv[1], errors="replace")):
    f = l.split(" ")
    if i < skip or f[3] in ("HIT", "-"): continue
    j = bisect.bisect_left(ends, float(f[0]))
    if j < len(runs) and runs[j]["at"] - runs[j]["s"] - .1 <= float(f[0]):
        run = tuple(runs[j][k] for k in ("project", "with", "case", "rep")); c[run] += 1
        if kept: kept.write(json.dumps([*run, l.rstrip("\n")]) + "\n")
for k, v in sorted(c.items()): print(json.dumps([*k, v]))

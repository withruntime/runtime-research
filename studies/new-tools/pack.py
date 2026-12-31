"""The raw lines made small, to bring them back from a machine as text; and back again, every value as it was.

  python3 -I pack.py RAW.jsonl            prints them packed
  python3 -I pack.py --open SAID > RAW.jsonl
"""
import base64, json, lzma, sys
if sys.argv[1] == "--open":
    b = open(sys.argv[2]).read().split("PACKED ")[1].split()[0]; t = lzma.decompress(base64.b85decode(b)).decode(); rows, runs = json.loads(t); at = 0
    for r in rows:
        if isinstance(r, dict): print(json.dumps(r, ensure_ascii=False))
        else:
            for x in runs[at:at + r]: print(json.dumps({"kind": "run", **dict(zip(("name", "way", "who", "rep", "rc", "s", "cpu_s", "mem_mb"), x[:8])), **(x[8] if len(x) > 8 else {})}, ensure_ascii=False))
            at += r
else:
    rows, runs = [], []
    for r in map(json.loads, open(sys.argv[1])):
        if r["kind"] != "run": rows.append(r); continue
        rest = {k: v for k, v in r.items() if k not in ("kind", "name", "way", "who", "rep", "rc", "s", "cpu_s", "mem_mb")}
        runs.append([r["name"], r["way"], r["who"], r["rep"], r["rc"], r["s"], r["cpu_s"], r["mem_mb"], *([rest] if rest else [])])
        if rows and isinstance(rows[-1], int): rows[-1] += 1
        else: rows.append(1)
    b = base64.b85encode(lzma.compress(json.dumps([rows, runs], ensure_ascii=False, separators=(",", ":")).encode(), preset=9 | lzma.PRESET_EXTREME)).decode()
    print("PACKED " + b); print(f"{len(rows) - sum(isinstance(r, int) for r in rows)} looks, {len(runs)} runs, {len(b)} letters")

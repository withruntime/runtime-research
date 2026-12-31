"""May these runs be counted?   python3 -I check.py RAW.jsonl     Ends with an error when anything is wrong."""
import collections, json, statistics as st, sys
wrong, chips, pairs, all_raw = [], collections.Counter(), 0, collections.defaultdict(list); began = collections.Counter()
times = collections.defaultdict(list)
for r in map(json.loads, open(sys.argv[1])):
    r.setdefault("piece", "one"); all_raw[r["name"]].append(r)  # a long pair is split over several pieces
    if r["kind"] == "look": chips[r.get("chip", "a chip not named")] += 1
    if r["kind"] == "run": times[r["piece"], r["name"]].append(r["s"])
for (_, n), v in times.items(): began[n, tuple(v)] += 1  # the same times twice are one piece, copied
for name, raw in all_raw.items():
    t = collections.defaultdict(list); on = {}
    for r in raw:
        if r["kind"] == "look": on[r["name"], r["way"]] = r["on"]
        if r["kind"] == "run": t[r["name"], r["way"], r["who"]].append(r)
    for p in [r for r in raw if r["kind"] == "pair"][:1]:
        n = p["name"]; pairs += 1; mid = lambda who: st.median(x["s"] for x in t[n, "self", who]); itself = 1 if p.get("ways") and "self" not in p["ways"] else mid("old") / mid("new"); bad = []  # one beside the rest has no self check of its own: the same two commands had theirs on the one file
        if abs(itself - 1) > .02: bad.append(f"against itself {itself:.3f}")
        for (m, w, who), v in t.items():
            if m != n: continue
            busy = st.median(x["cpu_s"] / x["s"] for x in v)
            if len(v) != 30: bad.append(f"{w} {who}: {len(v)} runs")
            if any(x["rc"] for x in v): bad.append(f"{w} {who}: ended with an error {sum(x['rc'] != 0 for x in v)} times")
            if busy > 1.15 * on[n, w]: bad.append(f"{w} {who}: {busy:.1f} processors busy, {on[n, w]} given")
        ratios = collections.defaultdict(list)  # one lead per way and piece: pieces from different servers must say the same
        for w in {w for m, w, who in t if m == n and (n, w, "old") in t and (n, w, "new") in t}:
            for piece in sorted({x["piece"] for x in t[n, w, "old"]}):
                o, e = ([x["s"] for x in t[n, w, who] if x["piece"] == piece] for who in ("old", "new"))
                if o and e: ratios[w].append(st.median(o) / st.median(e))
        far = {w: max(v) / min(v) - 1 for w, v in ratios.items() if len(v) > 1}
        bad += [f"{w}: its pieces are {d:.1%} apart" for w, d in far.items() if d > .05]
        bad += [f"{r['way']}: another answer" for r in raw if r["kind"] == "same" and r["name"] == n and not r["same"] and r["way"] not in ("A", "C", "less", "less-one") and not p.get("apart")]  # "less" with another answer is not counted (count.py); a pair apart makes another kind of answer, see METHOD.md
        wrong += [f"{n}: {b}" for b in bad]; print(f"{n}: {'timed beside the rest' if itself == 1 else f'against itself {itself:.4f}'}{f', pieces at most {max(far.values()):.1%} apart' if far else ''}{'; ' + '; '.join(bad) if bad else ''}")
wrong += [f"{n}: one piece is here {k} times" for (n, _), k in began.items() if k > 1]
if len(chips) > 1: wrong.append(f"more than one chip: {dict(chips)}")
print(f"{pairs} pairs on {', '.join(chips)}; {len(wrong)} wrong"); sys.exit(bool(wrong))

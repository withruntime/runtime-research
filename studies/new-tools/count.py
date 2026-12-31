"""From the raw lines to every number of the page.   python3 -I count.py RAW.jsonl > results.json"""
import collections, json, math, random, statistics as st, sys
raw = [json.loads(l) for l in open(sys.argv[1])]; t = collections.defaultdict(list); bad = collections.Counter(); out = {"pairs": {}}; SURE = 1.02  # an old command against itself may be 2% off, so no smaller lead is claimed
void = {(r["name"], r["way"]) for r in raw if r["kind"] == "same" and not r["same"] and r["way"].startswith("less")}  # the old one was not told to leave out the same after all
for r in raw:
    if r["kind"] == "run" and (r["name"], r["way"]) not in void: t[r["name"], r["way"], r["who"]].append(r["s"]); bad[r["name"], r["way"], r["who"]] += r["rc"] not in (0,)


def lead(n, w):
    """How many times as fast the new one is, and the range that holds 95% of 10,000 redraws of the runs."""
    a, b = t[n, w, "old"], t[n, w, "new"]; g = random.Random(1); d = sorted(st.median(g.choices(a, k=len(a))) / st.median(g.choices(b, k=len(b))) for _ in range(10_000))
    return {"old_ms": round(st.median(a) * 1e3, 2), "new_ms": round(st.median(b) * 1e3, 2), "times": st.median(a) / st.median(b), "range": [d[250], d[9749]], "runs": len(a), "ended_with_an_error": [bad[n, w, "old"], bad[n, w, "new"]]}


timed = {p["name"]: p for p in raw if p["kind"] == "pair" and p.get("ways")}; newest = {n: p for n, p in timed.items() if p["size"] == "newest old"}  # the newest release of each old command: the same pairs, as typed and doing the same work, counted by themselves
beside = {n: p for n, p in timed.items() if n not in newest}  # only as typed, and beside the rest: never in the headline
for p in (r for r in raw if r["kind"] == "pair" and r["name"] not in timed):
    n = p["name"]; L = {w: lead(n, w) for w in dict.fromkeys(w for m, w, _ in t if m == n)}; A, B, C, D = (L[w]["times"] for w in "ABCD")
    # With the same command under A and B no files are left out by design, and what lies between the two is chance. Else: files left out and processors help each other, so each is worked out by both paths. The three parts multiply back to A.
    files, procs = ((A / B, C / D), (B / D, A / C)) if p.get("same", p["new"]) != p["new"] else ((1, 1), (A / D, A / D)); mid = lambda x: math.sqrt(x[0] * x[1]); look = {(r["way"], r["who"]): r for r in raw if r["kind"] == "look" and r["name"] == n}
    out["pairs"][n] = {"cpus": p["cpus"], "for": p.get("for"), "size": p.get("size", "large"), "apart": bool(p.get("apart")), "old": p["old"], "new": p["new"], "same_files": p.get("same", p["new"]), "ways": L, "from": {"files": mid(files), "files_by_each_path": files, "processors": mid(procs), "processors_by_each_path": procs, "program": D},
        "ahead_as_typed": L["A"]["range"][0] > SURE, "still_ahead": L["D"]["range"][0] > SURE, "kept_its_lead": L["A"]["range"][0] > SURE and L["D"]["times"] >= math.sqrt(A), "itself": L["self"]["times"], "measuring_is_right": abs(L["self"]["times"] - 1) <= .02, "left_its_processors": sorted({f"{r['way']} {r['who']}" for r in look.values() if r["cpu_s"] > 1.15 * r["on"] * r["s"]}),
        "same_answer": {r["way"]: r["same"] for r in raw if r["kind"] == "same" and r["name"] == n}, "found": {f"{w} {o}": x["found"] for (w, o), x in look.items()}, "threads": {f"{w} {o}": x["threads"] for (w, o), x in look.items()}}
    assert abs(mid(files) * mid(procs) * D / A - 1) < 1e-9
apart = {r["name"] for r in raw if r["kind"] == "pair" and (r.get("apart") or r.get("size"))}; P = [x for n, x in out["pairs"].items() if n not in apart]
out["headline"] = {"pairs": len(P), "ahead_as_typed": sum(x["ahead_as_typed"] for x in P), "still_ahead": sum(x["still_ahead"] for x in P), "behind_as_typed": sum(x["ways"]["A"]["range"][1] < 1 / SURE for x in P), "behind_same_work": sum(x["ways"]["D"]["range"][1] < 1 / SURE for x in P), "kept_its_lead": sum(x["kept_its_lead"] for x in P), "measuring_wrong_in": [n for n, x in out["pairs"].items() if not x["measuring_is_right"]]}
out["sure"] = SURE
out["beside"] = {n: {"old": p["old"], "new": p["new"], "for": p["for"], "cpus": p["cpus"], **lead(n, "A"), "same_answer": all(r["same"] for r in raw if r["kind"] == "same" and r["name"] == n)} for n, p in beside.items()}
if newest:
    out["newest"] = {n.removesuffix("-newest"): {"old": p["old"], "new": p["new"], "for": p["for"], "cpus": p["cpus"], "ways": {w: lead(n, w) for w in p["ways"]}, "same_answer": {r["way"]: r["same"] for r in raw if r["kind"] == "same" and r["name"] == n}} for n, p in newest.items()}
    now = {n: out["newest"][n]["ways"] if n in out["newest"] else x["ways"] for n, x in out["pairs"].items() if n not in apart}  # bzip2 in Ubuntu 24.04 is already the newest, so its two pairs stand as they are
    out["headline_newest"] = {"pairs": len(now), "measured_anew": sum(n in out["newest"] for n in now), "ahead_as_typed": sum(x["A"]["range"][0] > SURE for x in now.values()), "behind_as_typed": sum(x["A"]["range"][1] < 1 / SURE for x in now.values()), "still_ahead": sum(x["D"]["range"][0] > SURE for x in now.values()), "behind_same_work": sum(x["D"]["range"][1] < 1 / SURE for x in now.values()),
        "kept_its_lead": sum(x["A"]["range"][0] > SURE and x["D"]["times"] >= math.sqrt(x["A"]["times"]) for x in now.values()), "measuring_wrong_in": [n for n, x in now.items() if abs(x["self"]["times"] - 1) > .02]}
if beside:  # what the first count would be with each maker's own better way: sd on a named file, uutils' main build
    own = {"sd": "sd-in-place", **{n: f"{n}-main" for n in out["pairs"] if f"{n}-main" in beside}}; best = {n: out["beside"][own[n]] if n in own and own[n] in beside else x["ways"]["A"] for n, x in out["pairs"].items() if n not in apart}
    out["headline_other_ways"] = {"changed": sorted(own), "ahead_as_typed": sum(x["range"][0] > SURE for x in best.values()), "behind_as_typed": sum(x["range"][1] < 1 / SURE for x in best.values())}
json.dump(out, sys.stdout, indent=1)

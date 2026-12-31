"""Counts the raw lines into results.json, the one file that every number on the page comes from. Python 3 alone.

  python3 -I count.py RAW.jsonl DRAW.json > results.json
"""
import collections, json, math, os, random, re, statistics as st, sys
WHO, CASES, TIE = ["npm", "pnpm", "Yarn", "Bun"], ["first", "ci", "again", "add", "later"], 1.05
raw = [json.loads(l) for l in open(sys.argv[1]) if l.startswith("{")]; draw = [d for d in json.load(open(sys.argv[2])) if d["why"] == "kept"]
runs = [r for r in raw if r.get("kind") == "run"]; fill = {(r["project"], r["with"]): r for r in raw if r.get("kind") == "fill"}; locked = {(r["project"], r["with"]): r for r in raw if r.get("kind") == "fill-locked"}
here = os.path.dirname(os.path.abspath(sys.argv[2])); also = lambda f: [json.loads(l) for l in open(f"{here}/{f}.jsonl")] if os.path.exists(f"{here}/{f}.jsonl") else []
# A run that made the mirror go to the real registry is thrown out, and one of the runs done again takes its place (method, 18).
gone = {tuple(x[:4]) for x in also("went-out")}; anew = {tuple(x[:4]) for x in also("count-again-went-out")}; key = lambda r: (r["project"], r["with"], r["case"], r["rep"]); before = len(runs)
runs = [r for r in runs if key(r) not in gone]; need = collections.Counter(k[:3] for k in gone); placed = 0
for r in also("count-again"):
    if r["kind"] == "run" and need[key(r)[:3]] > 0 and key(r) not in anew: need[key(r)[:3]] -= 1; runs.append(r); placed += 1
# Yarn kept a cache inside three projects that we had not cleared: all its runs there are thrown out, and the whole set done again takes their place (method, 34).
cold = [r for r in also("yarn-no-cache") if r["kind"] == "run"]; redone = {(r["project"], r["with"]) for r in cold}; runs = [r for r in runs if (r["project"], r["with"]) not in redone] + cold
thrown = {"thrown_out": before - len(runs) + placed, "run_again": placed, "not_replaced": sum(need.values())}
# Yarn's "again" with its own note of what it installed kept, beside the same without it, in turn. 5% faster or more, and the page's times are divided by that (method, 42 and 48).
late = {tuple(x[:4]) for x in also("yarn-state-went-out")}; note = {}; measured = runs; tried = {r["project"] for r in also("yarn-state") if r.get("case") in ("again", "again-with-state")}
for r in also("yarn-state"):
    if r["kind"] == "run" and r["case"].startswith("again") and not r["rc"] and key(r) not in late: note.setdefault(r["project"], {}).setdefault(r["case"], []).append(r)
note = {p: x for p, x in note.items() if len(x) == 2}; m_ = lambda x: st.median(r["s"] for r in x); kept_note = None
if note:
    gain = math.exp(st.mean(math.log(m_(x["again"]) / m_(x["again-with-state"])) for x in note.values())); kept_note = {"projects": len(note), "without_s": round(st.median(m_(x["again"]) for x in note.values()), 3), "with_s": round(st.median(m_(x["again-with-state"]) for x in note.values()), 3), "times_as_fast_with": round(gain, 3), "used": gain >= 1.05, "by_project": [round(f(m_(x["again"]) / m_(x["again-with-state"]) for x in note.values()), 2) for f in (min, max)], "slower_with_it_on": sum(m_(x["again"]) < m_(x["again-with-state"]) for x in note.values())}
    if kept_note["used"]: runs = [r | {"s": r["s"] / gain, "as_measured": r["s"]} if (r["with"], r["case"]) == ("Yarn", "again") else r for r in runs]  # by the ratio, not the new seconds: the machine was slower on that day than for the other three
for r in runs:
    if r["case"] == "add" and r["rep"]: r["case"] = "later"  # three different packages one after the other are no repeats of one run: the first alone, the other two together

# These ask for a package from GitHub or SheetJS's site, which our mirror does not hold: that they install is counted, how fast is not.
OUTSIDE = {"Budibase/budibase", "KunAgent/Kun", "brianpetro/obsidian-smart-connections", "markedjs/marked", "mbrevda/react-image", "software-mansion/TypeGPU", "thelounge/thelounge"}
left = {(r["project"], r["with"]): r for r in raw if r.get("kind") == "as-left"}; owner = {d["name"]: d["lockfile_of"] for d in draw}
WHY = [("asks for code from outside npm, which this installer refuses unless told", r"EALLOWGIT|EALLOWREMOTE|YN0080|EXOTIC_SUBDEP"), ("written for another installer", r"EUNSUPPORTEDPROTOCOL|YN0082|Workspace not found(?! \")|workspace: ?protocol"),
       ("two packages want different versions of a third", r"ERESOLVE|PEER_DEP_ISSUES"), ("a package was too new for its waiting time", r"quarantined|MINIMUM_RELEASE_AGE"), ("needs an older Node.js than ours", r"UNSUPPORTED_ENGINE"),
       ("the project refers to something that is missing, double or not used", r"NO_MATCHING_VERSION|does not exist|already exists|Duplicate workspace|FETCH_404|ENOENT|Workspace not found|WORKSPACE_PKG_NOT_FOUND|UNUSED_PATCH|failed to resolve")]

# These ask for a folder of their own by its plain name and version, as npm and Bun link it. pnpm links such a folder only when asked with "workspace:", and looks for it in the public registry instead (method, 43).
INNER = {("KunAgent/Kun", "pnpm"): "@kun/extension-api", ("Mentra-Community/MentraOS", "pnpm"): "@mentra/cloud-protocol"}
YARN_1 = {"excalidraw/excalidraw-libraries", "mantou132/Spotify-Lyrics", "pinterest/querybook", "thelounge/thelounge"}  # their yarn.lock says "yarn lockfile v1"


def answer(p, w):
    """What happened, and why: (installed | only part | failed), reason."""
    f = fill.get((p, w))
    if not f: return "not run", ""
    foreign = w not in owner[p]
    if f["rc"]:
        if f["rc"] == -9: return "failed", "took more than five minutes"
        if INNER.get((p, w), "\0") in f["says"]: return "failed", WHY[1][0]
        for name, pat in WHY:
            if re.search(pat, f["says"], re.I) and (foreign or name != WHY[1][0] or "EUNSUPPORTEDPROTOCOL" in f["says"]): return "failed", name
        return "failed", "another reason"
    if f["not_there"]:  # another installer's way of joining folders leaves out what the inner folders ask for; a package missing at the top has another cause
        return "only part", "some packages cannot be found" if not foreign else WHY[1][0] if any(not x.startswith(".: ") for x in f["such_as"]) else WHY[5][0]
    if locked.get((p, w), {"rc": 0})["rc"] and (p, w, "ci") not in good: return "failed", "refused the lockfile it had just written"
    return "installed", ""


good = {}
for r in runs:
    if r["rc"] == 0 and r["project"] not in OUTSIDE: good.setdefault((r["project"], r["with"], r["case"]), []).append(r)
names = [d["name"] for d in draw if any((d["name"], w) in fill for w in WHO)]; both = {p: {w: answer(p, w) for w in WHO} for p in names}; said = {p: {w: both[p][w][0] for w in WHO} for p in names}
med = lambda p, w, c, k="s": st.median(x[k] for x in good[p, w, c])
out = {"projects": len(names), "runs": len(runs), "worked": {w: {a: sum(said[p][w] == a for p in names) for a in ("installed", "only part", "failed")} | {"why": dict(collections.Counter(both[p][w][1] for p in names if said[p][w] != "installed").most_common()), "as_left": {"tried": sum((p, w) in left for p in names), "worked": sum((p, w) in left and not left[p, w]["rc"] and not left[p, w]["not_there"] for p in names)},
    "on_projects_kept_with_it": {"projects": sum(w in owner[p] for p in names), "installed": sum(w in owner[p] and said[p][w] == "installed" for p in names)}} for w in WHO}, "cases": {}, "each": []}
for c in CASES:
    ps = [p for p in names if all(said[p][w] == "installed" and (p, w, c) in good for w in WHO)]
    if not ps: continue
    t = {w: [med(p, w, c) for p in ps] for w in WHO}; best = [min(t[w][i] for w in WHO) for i in range(len(ps))]; o = {"projects": len(ps)}; rng = random.Random(1)
    draws = [[rng.randrange(len(ps)) for _ in ps] for _ in range(10_000 if len(ps) > 1 else 1)]
    for w in WHO:
        lg = [math.log(t["npm"][i] / t[w][i]) for i in range(len(ps))]; b = sorted(sum(lg[i] for i in d) / len(ps) for d in draws)
        o[w] = {"fastest_on": sum(t[w][i] <= best[i] * TIE for i in range(len(ps))), "strictly_fastest_on": sum(t[w][i] == best[i] for i in range(len(ps))), "median_s": round(st.median(t[w]), 3), "all_s": round(sum(t[w]), 1), "times_npm": round(math.exp(sum(lg) / len(lg)), 4),
                "times_npm_95": [round(math.exp(b[int(len(b) * q)]), 4) for q in (.025, .975)], "spread": None if c == "add" else round(st.median((max(x["s"] for x in good[p, w, c]) - min(x["s"] for x in good[p, w, c])) / med(p, w, c) for p in ps), 3),
                **{k: round(st.median(med(p, w, c, k) for p in ps), 2) for k in ("cpu_s", "mem_mb")}, "down_mb": round(st.median(med(p, w, c, "down") for p in ps) / 1e6, 2)}
        d = [[x for x in good[p, w, c] if "disk_all" in x] for p in ps]
        if all(d): o[w] |= {"modules_mb": round(st.median(x[0]["disk_modules"] for x in d) / 1e6, 1), "with_cache_mb": round(st.median(x[0]["disk_all"] for x in d) / 1e6, 1)}
    out["cases"][c] = o
# Two against each other, on every project that both could install: far more projects than all four share, so a check on them.
out["pairs"] = {c: {f"{a} and {b}": {"projects": len(ps), a: sum(med(p, a, c) <= med(p, b, c) * TIE for p in ps), b: sum(med(p, b, c) <= med(p, a, c) * TIE for p in ps),
                                     f"times {b} to {a}": round(math.exp(st.mean(math.log(med(p, a, c) / med(p, b, c)) for p in ps)), 2)}
                    for i, a in enumerate(WHO) for b in WHO[i + 1:] if (ps := [p for p in names if all(said[p][w] == "installed" and (p, w, c) in good for w in (a, b))])} for c in CASES}
four = [p for p in names if all(said[p][w] == "installed" for w in WHO)]; many = lambda ps: sum(fill[p, "npm"]["folders"] > 1 for p in ps)
if tried and set(four) - tried: sys.exit(f"stopped: Yarn with its own note was tried on {len(set(four) & tried)} of {len(four)} projects; finish that run, or take its file away")
if kept_note: kept_note["tried"] = len(tried); kept_note["gave_no_time"] = sorted(tried - set(note))
out["more_than_one_folder"] = {"of_all": many(names), "of_the_four_way": many(four), "four_way": len(four)}
out["no_speed_compared"] = sorted(OUTSIDE & set(names)); out["installed_once_never_when_counted"] = [[p, w] for p in names for w in WHO if said[p][w] == "installed" and p not in OUTSIDE and (p, w, "first") not in good]
out["pin_removed"] = {"projects": sum(any(fill[p, w]["unpinned"] for w in WHO) for p in names), "kept_with_pnpm": sum(any(fill[p, w]["unpinned"] for w in WHO) for p in names if owner[p] == ["pnpm"])}
# Every named package is there, yet one installer put far less on the disk: said by name.
out["far_fewer_packages"] = [[p, {w: fill[p, w]["packages"] for w in WHO}] for p in four if min(fill[p, w]["packages"] for w in WHO) < .7 * max(fill[p, w]["packages"] for w in WHO)]
# Can a project move? Each was kept with one installer by its authors; how many of those does each of the four install without the lockfile?
alone = [p for p in names if len(owner[p]) == 1]; one = lambda ps: [p for p in ps if fill[p, "npm"]["folders"] == 1]; whole = lambda ps: {"projects": len(ps)} | {w: sum(said[p][w] == "installed" for p in ps) for w in WHO}
out["switch"] = {"kept_with": {o: whole(k := [p for p in alone if owner[p] == [o]]) | {"one_folder": whole(one(k))} for o in WHO}, "kept_with_more_than_one": len(names) - len(alone), "all_with_one_folder": whole(one(names))}
two = [p for p in names if all(said[p][w] == "installed" for w in ("pnpm", "Bun"))]
# Sets that are the same for all four: the projects with one folder (fixed by the project, not by who fails), and those where no installer met another's own features.
free = [p for p in names if not any(both[p][w][1] == WHY[1][0] for w in WHO)]; out["free_of_others_features"] = whole(free); out["kept_with_yarn_1"] = sum(p in YARN_1 for p in alone if owner[p] == ["Yarn"])
again = {(r["project"], r["kind"]): r["rc"] == 0 and not r.get("not_there") for r in also("npm-legacy") if r["kind"] in ("fill", "fill-locked")}; told = [p for p, k in again if k == "fill"]; went = [p for p in told if again[p, "fill"] and again.get((p, "fill-locked"))]  # installed by the same rule as in the main count: its own lockfile too
stopped = {p for p in names if both[p]["npm"][1] == "two packages want different versions of a third"}
if told and (set(told) != stopped or any(again[p, "fill"] and (p, "fill-locked") not in again for p in told)): print(f"left out, not finished: npm with --legacy-peer-deps was tried on {len(told)} of {len(stopped)} projects", file=sys.stderr); told = []
if told: out["npm_told_to_go_on"] = {"switch": "--legacy-peer-deps", "projects": len(told), "installed": len(went), "of_one_folder": sum(p in one(names) for p in went), "which": sorted(went), "first_install_only": sorted(p for p in told if again[p, "fill"] and p not in went)}
out["bun_and_pnpm_by_folders"] = {n: {c: {"projects": len(ps := [p for p in g if all((p, w, c) in good for w in ("pnpm", "Bun"))]), "times": round(math.exp(st.mean(math.log(med(p, "pnpm", c) / med(p, "Bun", c)) for p in ps)), 2) if ps else None, "pnpm_faster_on": sum(med(p, "pnpm", c) < med(p, "Bun", c) for p in ps)} for c in ("first", "ci", "again")}
                                  for n, g in (("one", one(two)), ("many", [p for p in two if p not in one(two)]))}
out["worked_as_left_not_without_its_lockfile"] = [[p, w] for p in names for w in WHO if said[p][w] != "installed" and (p, w) in left and not left[p, w]["rc"] and not left[p, w]["not_there"]]
for d in draw:
    p = d["name"]
    if p in said: out["each"].append({"project": p, "commit": d["commit"], "stars": d["stars"], "lockfile_of": d["lockfile_of"], "folders": fill[p, "npm"]["folders"], "answer": said[p], "why": {w: {"reason": both[p][w][1], "says": (fill[p, w]["says"] or locked.get((p, w), {}).get("says", ""))[-600:] or fill[p, w]["such_as"]} for w in WHO if said[p][w] != "installed"},
                                      "as_left": {w: "worked" if not left[p, w]["rc"] and not left[p, w]["not_there"] else "only part" if not left[p, w]["rc"] else "failed" for w in WHO if (p, w) in left},
                                      "packages": {w: fill[p, w]["packages"] for w in WHO}, "s": {c: {w: round(med(p, w, c), 3) for w in WHO if (p, w, c) in good} for c in CASES}})
ours = {(p, w) for p in four for w in WHO}; busy = [r for r in runs if (r["project"], r["with"]) in ours and r["rc"] == 0 and r["steal"] / 100 > .01 * 16 * r["s"]]
out["taken_by_others"] = {"runs": len(busy), "longest_s": max([r["s"] for r in busy], default=0), "which": [[r["project"], r["with"], r["case"], r["rep"]] for r in busy],
                          "winner_changes": sum(min(WHO, key=lambda w: st.median([x["s"] for x in good[p, w, c] if x not in busy] or [med(p, w, c)])) != min(WHO, key=lambda w: med(p, w, c)) for p in four for c in CASES if all((p, w, c) in good for w in WHO))}
fewer = lambda t: {str(n): k for n, k in sorted(collections.Counter(len(v) for v in t).items()) if n < 3}
out["went_to_the_real_registry"] = thrown | {"by": dict(collections.Counter(x[1] for x in also("went-out")).most_common()), "in_the_race_medians_of_fewer_than_three": fewer(good[p, w, c] for p in four for w in WHO for c in ("first", "ci", "again"))}; out["yarn_with_its_note"] = kept_note


def small(rs, c):
    """A check of a few projects: who was fastest, and how many times as fast as npm."""
    t = collections.defaultdict(list)
    for r in rs:
        if r["kind"] == "run" and r["case"] == c and not r["rc"]: t[r["project"], r["with"]].append(r["s"])
    m = {k: st.median(v) for k, v in t.items()}; ps = sorted(p for p in {p for p, _ in m} if all((p, w) in m for w in WHO))
    return ps and {"projects": len(ps), **{w: {"median_s": round(st.median(m[p, w] for p in ps), 3), "fastest_on": sum(m[p, w] <= TIE * min(m[p, x] for x in WHO) for p in ps), "times_npm": round(math.exp(st.mean(math.log(m[p, "npm"] / m[p, w]) for p in ps)), 4)} for w in WHO}}


def moments(rs):
    for r in rs:
        if r.get("case") == "add" and r["rep"]: r["case"] = "later"
    return rs


out_slow = {tuple(x[:4]) for x in also("slow-network-went-out")}; slow, drive, look = moments([r for r in also("slow-network") if r["kind"] != "run" or key(r) not in out_slow]), also("stopped-run-on-a-drive"), [r for r in also("look") if r["kind"] == "look"]; own = small(also("own-lockfile"), "own-lockfile")
out["checks"] = {}
if slow: out["checks"]["slow_network"] = {c: {"slow": small(slow, c), "ours": small([r for r in measured if r["project"] in {x.get("project") for x in slow}], c)} for c in CASES}
if slow:  # the warm install downloads almost nothing, so its time says how fast the machine itself was that day
    warm = lambda rs: {k: st.median(v) for k in {(r["project"], r["with"]) for r in rs} if (v := [r["s"] for r in rs if (r["project"], r["with"]) == k])}
    held = warm([r for r in measured if r["case"] == "again" and not r["rc"]]); there = [r for r in slow if r["kind"] == "run" and r["case"] == "again" and not r["rc"]]; first_at = {}
    for r in there: first_at[r["project"]] = min(first_at.get(r["project"], 9e9), r["at"])
    w_ = warm(there); part = lambda ps: {"projects": len(ps), **{w: round(st.median(w_[p, w] / held[p, w] for p in ps), 2) for w in WHO}}; NIGHT = 1798632000  # 30 December 2026, 12:00 UTC
    out["checks"]["slow_network_warm_against_main"] = {"before": part([p for p in first_at if first_at[p] < NIGHT]), "after": part([p for p in first_at if first_at[p] >= NIGHT])}
    t_ = collections.defaultdict(list)
    for r in slow:
        if r["kind"] == "run" and not r["rc"] and r["case"] in ("first", "ci", "again"): t_[r["project"], r["with"], r["case"]].append(r)
    out["checks"]["slow_network_thrown_out"] = {"runs": len(out_slow), "by": dict(collections.Counter(f"{x[1]} {x[2]}" for x in out_slow)), "medians_of_fewer_than_three": fewer(t_.values())}
if slow:  # by project: who was ahead of whom, for the two that are close
    def by_project(c, a, b):
        t = collections.defaultdict(list)
        for r in slow:
            if r["kind"] == "run" and r["case"] == c and not r["rc"]: t[r["project"], r["with"]].append(r["s"])
        m = {k: st.median(v) for k, v in t.items()}; ps = sorted(p for p in {p for p, _ in m} if all((p, w) in m for w in WHO))
        return {"projects": len(ps), f"{a}_lower": [p for p in ps if m[p, a] < m[p, b]], f"{b}_lower": [p for p in ps if m[p, b] < m[p, a]]}
    out["checks"]["slow_network_close"] = {c: by_project(c, "Bun", "pnpm") for c in ("first", "ci")}
if own:
    rs = [r for r in also("own-lockfile") if r["kind"] == "run" and not r["rc"]]; npms = sorted({r["project"] for r in rs if owner[r["project"]] == ["npm"]})
    out["checks"]["own_lockfile"] = own | {"npm_kept": {"projects": len(npms), "mb_with_and_without": {w: [round(st.median(st.median(r["down"] for r in rs if (r["project"], r["with"]) == (p, w)) for p in npms) / 1e6, 1), round(st.median(med(p, w, "first", "down") for p in npms) / 1e6, 1)] for w in WHO}}}
if drive:
    out["checks"]["real_drive"] = {}
    for c in ("first", "ci", "again"):
        d = small(drive, c); t = collections.defaultdict(set)
        for r in drive:
            if r.get("kind") == "run" and r["case"] == c and not r["rc"]: t[r["project"]].add(r["with"])
        out["checks"]["real_drive"][c] = {"drive": d, "ours": small([r for r in measured if len(t[r["project"]]) == 4], c)}
if look: out["checks"]["is_it_all_back"] = {w: {"projects": len(x), "files": sum(r["files_after_again"] for r in x), "missing": sum(r["missing"] for r in x), "other_content": sum(r["other_content"] for r in x), "changed_later": sum(r["changed_in_3_s"] for r in x), "still_running": sum(len(r["still_running"]) for r in x)} for w in WHO if (x := [r for r in look if r["with"] == w])}
un = collections.defaultdict(list)
for r in also("pnpm-without-its-check"):
    if r["kind"] == "run" and r["case"] == "ci" and not r["rc"]: un[r["project"]].append(r)
if un:
    ps = [p for p in un if (p, "pnpm", "ci") in good and (p, "Bun", "ci") in good]
    out["checks"]["pnpm_without_its_check"] = {"projects": len(ps), "ci_time_without": round(math.exp(st.mean(math.log(st.median(r["s"] for r in un[p]) / med(p, "pnpm", "ci")) for p in ps)), 2),
        "ci_mb_with": round(st.median(med(p, "pnpm", "ci", "down") for p in ps) / 1e6, 1), "ci_mb_without": round(st.median(st.median(r["down"] for r in un[p]) for p in ps) / 1e6, 1), "bun_still_faster_on": sum(med(p, "Bun", "ci") < st.median(r["s"] for r in un[p]) for p in ps)}
json.dump(out, sys.stdout, indent=1, ensure_ascii=False)

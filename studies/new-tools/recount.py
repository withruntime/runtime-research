"""Second, blind count. Written from METHOD.md alone.
python3 -I recount.py RAWDIR OUT.json   (reads only *.jsonl directly in RAWDIR)"""
import json, math, os, random, statistics, sys
from collections import Counter, defaultdict

RUNS, REDRAWS, MARGIN, SELF_OFF, PIECE_OFF = 30, 10_000, 1.02, 0.02, 0.05
MAIN = ("A", "B", "C", "D", "self")
CPU_SLACK = 1.01  # clock error allowed on "processors kept busy"
# The 21 pairs METHOD.md closed on 30 December; b3sum is apart.
LISTED = {"rg", "ugrep", "ag", "ack", "fd", "eza", "lsd", "uutils-ls", "dust", "uutils-du", "sd", "bat", "choose",
          "uutils-sort", "uutils-wc", "uutils-sha256sum", "gojq", "pigz", "lbzip2", "pbzip2", "pixz"}


def read(rawdir):
    """Every pair line starts a piece; the lines under it belong to it."""
    pieces, wrong = [], []
    for f in sorted(os.listdir(rawdir)):
        path = os.path.join(rawdir, f)
        if not f.endswith(".jsonl") or not os.path.isfile(path):
            continue
        cur = None
        with open(path, encoding="utf-8") as h:
            for n, line in enumerate(h, 1):
                if not line.strip():
                    continue
                try:
                    d = json.loads(line)
                    kind, name = d["kind"], d["name"]
                except (ValueError, KeyError, TypeError):
                    wrong.append(f"{f} line {n} cannot be read.")
                    continue
                if kind == "pair":
                    cur = {"file": f, "pair": d, "look": {}, "same": {}, "runs": []}
                    pieces.append(cur)
                elif cur is None or cur["pair"]["name"] != name:
                    wrong.append(f"{f} line {n} is about {name}, but stands under another pair; not counted.")
                elif kind == "look":
                    cur["look"][d["way"], d["who"]] = d
                elif kind == "same":
                    cur["same"][d["way"]] = d
                elif kind == "run":
                    cur["runs"].append(d)
                else:
                    wrong.append(f"{f} line {n} is of an unknown kind, {kind}.")
    return pieces, wrong


def lead(old, new):
    return statistics.median(old) / statistics.median(new)


def spread(old, new, seed):
    """95% of the redraws: each side redrawn by itself, with replacement, over all its runs."""
    r = random.Random(seed)
    got = sorted(lead(r.choices(old, k=len(old)), r.choices(new, k=len(new))) for _ in range(REDRAWS))
    at = lambda q: got[min(REDRAWS - 1, max(0, round(q * (REDRAWS - 1))))]
    return at(0.025), at(0.975)


def verdict(lo, hi):
    return "ahead" if lo > MARGIN else "slower" if hi < 1 / MARGIN else "no clear difference"


def factors(t):
    """Two paths from A to D; the middle of both, and how far apart they are."""
    a, b, c, d = (t[w] for w in "ABCD")
    files, cpus = (a / b, c / d), (b / d, a / c)
    f, p = math.sqrt(files[0] * files[1]), math.sqrt(cpus[0] * cpus[1])
    return {"files_left_out": f, "processors": p, "program": d, "product": f * p * d,
            "files_by_path": list(files), "processors_by_path": list(cpus), "paths_apart": max(files) / min(files)}


def tidy(x):
    if isinstance(x, float):
        return round(x, 5)
    if isinstance(x, dict):
        return {k: tidy(v) for k, v in x.items()}
    return [tidy(v) for v in x] if isinstance(x, (list, tuple)) else x


def main(rawdir, out):
    pieces, wrong = read(rawdir)

    # A piece counted twice: the same measurements under two names. Counted once.
    seen, kept = {}, []
    for p in pieces:
        keys = [(r["way"], r["who"], r["rep"], r["s"], r["cpu_s"]) for r in p["runs"]]
        name = p["pair"]["name"]
        again = Counter(seen[name, k] for k in keys if (name, k) in seen)
        if keys and sum(again.values()) > len(keys) / 2:
            wrong.append(f"{name}: the piece in {p['file']} is the one already in {again.most_common(1)[0][0]}; counted once.")
            continue
        for k in keys:
            seen[name, k] = p["file"]
        twice = [k for k, n in Counter((r["way"], r["who"], r["rep"]) for r in p["runs"]).items() if n > 1]
        if twice:
            wrong.append(f"{name}: {p['file']} holds {len(twice)} run numbers more than once.")
        kept.append(p)

    groups = defaultdict(list)
    for p in kept:
        groups[p["pair"]["name"]].append(p)

    pairs, beside, fit = {}, {}, []
    for name, ps in groups.items():
        head = ps[0]["pair"]
        alone, apart, small = "ways" in head, bool(head.get("apart")), head.get("size") == "small"
        bad = []  # reasons to leave the pair out of the headline
        strip = lambda q: {k: v for k, v in q.items() if k != "at"}
        if any(strip(p["pair"]) != strip(head) for p in ps):
            wrong.append(f"{name}: its pieces do not describe the same pair.")
            bad.append("pieces differ")

        ways, res, off_by_ways = [], {}, defaultdict(list)
        for p in ps:
            for r in p["runs"]:
                if r["way"] not in ways:
                    ways.append(r["way"])
        ways.sort(key=lambda w: (MAIN.index(w) if w in MAIN else 9, w))
        for w in ways:
            side = {k: [r for p in ps for r in p["runs"] if r["way"] == w and r["who"] == k] for k in ("old", "new")}
            n = {k: len(v) for k, v in side.items()}
            if not n["old"] or not n["new"]:
                wrong.append(f"{name} {w}: only one side was run.")
                bad.append("one side")
                continue
            s = {k: [r["s"] for r in v] for k, v in side.items()}
            t = lead(s["old"], s["new"])
            lo, hi = spread(s["old"], s["new"], f"{name}/{w}")
            looks = [p["look"].get((w, k)) for p in ps for k in ("old", "new")]
            on = next((l["on"] for l in looks if l), None)
            busy = {k: max(r["cpu_s"] / r["s"] for r in v) for k, v in side.items()}
            threads = {k: max((p["look"][w, k].get("threads", 0) for p in ps if (w, k) in p["look"]), default=None) for k in side}
            res[w] = {"times": t, "range": [lo, hi], "old_ms": statistics.median(s["old"]) * 1e3,
                      "new_ms": statistics.median(s["new"]) * 1e3, "runs": min(n.values()), "verdict": verdict(lo, hi),
                      "on": on, "most_processors_busy": busy, "threads": threads}
            off_by_ways[tuple(sorted(n.items())) if n["old"] != n["new"] or n["old"] != RUNS else None].append(w)

            fails = sum(r["rc"] != 0 for v in side.values() for r in v)
            if fails:
                wrong.append(f"{name} {w}: {fails} runs ended with an error code.")
            # Processors
            for k in side:
                if on and busy[k] > on * CPU_SLACK:
                    wrong.append(f"{name} {w}: the {k} tool kept {busy[k]:.2f} processors busy, given {on}.")
                    bad.append("too many processors")
            if any(l is None for l in looks):
                wrong.append(f"{name} {w}: no first look, so its processors and command are not known.")
            want = {"A": 8, "B": 8, "C": 1, "D": 1, "self": 1, "less": 8, "less-one": 1, "D-own-switch": 1, "on-2": 2, "on-4": 4}.get(w)
            if on and want and {l["on"] for l in looks if l} != {want}:
                wrong.append(f"{name} {w}: ran on {on} processors, not on {want}.")
                bad.append("wrong processors")
            # Commands
            full = head.get("same", head["new"])
            typed = {"A": (head["old"], head["new"]), "B": (head["old"], full), "C": (head["old"], head["new"]),
                     "D": (head["old"], full), "self": (head["old"], head["old"])}.get(w)
            for p in ps:
                for k, i in (("old", 0), ("new", 1)):
                    l = p["look"].get((w, k))
                    if typed and l and l["cmd"] != typed[i]:
                        wrong.append(f"{name} {w} in {p['file']}: the {k} command is not the one of the pair: {l['cmd']}")
                        bad.append("command")
            # Answers: may differ only in A and C, and only where the pair has a way to leave nothing out.
            says = [p["same"][w]["same"] for p in ps if w in p["same"]]
            res[w]["same_answer"] = all(says) if says else None
            if len(says) < len(ps):
                wrong.append(f"{name} {w}: the answers were not compared in every piece.")
            if says and not all(says) and not apart and not (w in "AC" and "same" in head):
                found = [f"{p['look'][w, 'old']['found']} against {p['look'][w, 'new']['found']}" for p in ps if (w, "old") in p["look"] and (w, "new") in p["look"]]
                note = "; METHOD.md says these runs are not counted" if w.startswith("less") else ""
                wrong.append(f"{name} {w}: the answers differ where the files should be the same ({', '.join(found)}){note}.")
                res[w]["not_counted"] = True
                if w in MAIN:
                    bad.append("answer")
            # Pieces agree
            if len(ps) > 1:
                by = []
                for p in ps:
                    o, e = ([r["s"] for r in p["runs"] if r["way"] == w and r["who"] == k] for k in ("old", "new"))
                    if o and e:
                        by.append(lead(o, e))
                res[w]["by_piece"] = by
                if by and max(by) / min(by) > 1 + PIECE_OFF:
                    wrong.append(f"{name} {w}: its pieces are {100 * (max(by) / min(by) - 1):.1f}% apart, 5% is allowed.")
                    bad.append("pieces apart")
        for n, ws in off_by_ways.items():
            if n:
                n = dict(n)
                wrong.append(f"{name}: {n['old']} runs of the old and {n['new']} of the new, not {RUNS}, in {', '.join(ws)}.")
                if set(ws) & set(MAIN) and min(n.values()) < RUNS:
                    bad.append("fewer than 30 runs")
        if not alone:
            missing = [w for w in MAIN if w not in res]
            if missing:
                wrong.append(f"{name}: not run in {', '.join(missing)}.")
                bad.append("ways missing")
        if "self" in res and abs(res["self"]["times"] - 1) > SELF_OFF:
            wrong.append(f"{name}: the old command is {100 * (res['self']['times'] - 1):+.1f}% off against itself; 2% is allowed.")
            bad.append("self")

        if all(w in res for w in "ABCD"):
            res["factors"] = factors({w: res[w]["times"] for w in "ABCD"})
        res["extra_ways"] = {w: res.pop(w) for w in list(res) if w not in MAIN and w != "factors"}
        res["pieces"] = [p["file"] for p in ps]
        main_pair = not (alone or apart or small)
        res["group"] = "beside (ways)" if alone else "apart" if apart else "small" if small else "headline"
        if main_pair and name not in LISTED:
            wrong.append(f"{name}: not one of the 21 pairs METHOD.md closed; left out of the headline.")
            bad.append("not listed")
        if bad:
            res["left_out_because"] = sorted(set(bad))
        (beside if alone else pairs)[name] = res
        if main_pair and not bad:
            fit.append(name)

    for name in sorted(LISTED - set(fit)):
        wrong.append(f"{name}: one of the 21 pairs, " + ("not measured." if name not in pairs else
                     f"not in the headline's counts ({', '.join(pairs[name].get('left_out_because', ['?']))})."))

    ahead = [n for n in fit if pairs[n]["A"]["verdict"] == "ahead"]
    still = [n for n in fit if pairs[n]["D"]["verdict"] == "ahead"]
    keeps = [n for n in ahead if math.log(pairs[n]["D"]["times"]) >= math.log(pairs[n]["A"]["times"]) / 2]
    result = {"pairs": pairs, "beside": beside,
              "headline": {"pairs": len(fit), "ahead_as_typed": len(ahead), "still_ahead": len(still), "kept_its_lead": len(keeps)},
              "headline_names": {"pairs": sorted(fit), "ahead_as_typed": sorted(ahead), "still_ahead": sorted(still), "kept_its_lead": sorted(keeps)},
              "wrong": wrong}
    with open(out, "w", encoding="utf-8") as h:
        json.dump(tidy(result), h, indent=1)
        h.write("\n")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

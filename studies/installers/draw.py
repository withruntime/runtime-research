"""Draws the projects by lot. Python 3 alone, no login.

1. The hat: every public GitHub repository written mostly in TypeScript or JavaScript, with 1,000 stars or more, changed since SINCE, neither
   archived nor a fork. Written to population.json.
2. The order: by sha256(SEED + " " + name). Anyone can compute it; nobody can steer it.
3. The rule: walk down that order and keep a project if its top folder has a package.json that asks for at least one package, and a lockfile of npm,
   pnpm, Yarn or Bun. Stop at N. Everything looked at, kept or not, is in draw.json with the reason and the exact commit.

  python3 -I draw.py N OUT_DIR PROJECTS_DIR
"""
import hashlib, json, os, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
SEED, SINCE, STARS = "Which installer is fastest? 28 December 2026", "2026-09-28", 1000
LOCKS = {"package-lock.json": "npm", "npm-shrinkwrap.json": "npm", "pnpm-lock.yaml": "pnpm", "yarn.lock": "Yarn", "bun.lock": "Bun", "bun.lockb": "Bun"}
N, OUT, INTO = int(sys.argv[1]), sys.argv[2], sys.argv[3]
os.makedirs(INTO, exist_ok=True); os.makedirs(OUT, exist_ok=True)


def ask(q, page=1, per=100):
    u = "https://api.github.com/search/repositories?" + urllib.parse.urlencode({"q": q, "per_page": per, "page": page, "sort": "stars"})
    for _ in range(20):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "installer-study"}), timeout=30)); time.sleep(6.3); return r
        except urllib.error.HTTPError as e:
            if e.code not in (403, 429): raise
            time.sleep(20)
    raise SystemExit("GitHub would not answer")


def hat():
    seen = {}
    for lang in ("TypeScript", "JavaScript"):
        spans = [(STARS, 10 ** 7)]
        while spans:
            lo, hi = spans.pop(); q = f"language:{lang} stars:{lo}..{hi} pushed:>={SINCE} archived:false fork:false"; r = ask(q); n = r["total_count"]
            if n > 1000 and hi > lo:                       # GitHub shows 1,000 at most, so halve the stars until each piece fits
                top = r["items"][-1]["stargazers_count"]; mid = min(max(lo, (lo + min(hi, 4 * lo)) // 2), hi - 1); spans += [(lo, mid), (mid + 1, hi)]; continue
            got = r["items"]
            for p in range(2, (min(n, 1000) + 99) // 100 + 1): got += ask(q, p)["items"]
            for i in got: seen[i["full_name"]] = {"name": i["full_name"], "stars": i["stargazers_count"], "language": lang}
            print(f"{lang} {lo}-{hi}: {n} said, {len(got)} read, {len(seen)} in all", flush=True)
    return sorted(seen.values(), key=lambda r: r["name"].lower())


f = OUT + "/population.json"
if not os.path.exists(f): json.dump({"seed": SEED, "since": SINCE, "stars": STARS, "read_at": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "repositories": hat()}, open(f, "w"))
pop = json.load(open(f))["repositories"]
order = sorted(pop, key=lambda r: hashlib.sha256(f"{SEED} {r['name']}".encode()).hexdigest())
g = OUT + "/draw.json"; looked = json.load(open(g)) if os.path.exists(g) else []


def look(r):
    d = f"{INTO}/{r['name'].replace('/', '__')}"; subprocess.run(["rm", "-rf", d])
    try: p = subprocess.run(["git", "clone", "-q", "--depth", "1", f"https://github.com/{r['name']}", d], capture_output=True, text=True, timeout=240, env={**os.environ, "GIT_LFS_SKIP_SMUDGE": "1", "GIT_TERMINAL_PROMPT": "0"})
    except subprocess.TimeoutExpired: return "could not be downloaded in 4 minutes", {}
    if p.returncode: return "could not be downloaded", {}
    commit = subprocess.run(["git", "-C", d, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(); more = {"commit": commit}
    try: j = json.load(open(d + "/package.json"))
    except FileNotFoundError: return "no package.json in the top folder", more
    except Exception: return "package.json is not valid JSON", more
    if not (j.get("dependencies") or j.get("devDependencies")): return "asks for no package", more
    locks = sorted({w for l, w in LOCKS.items() if os.path.exists(f"{d}/{l}")})
    if not locks: return "no lockfile in the top folder", more
    more |= {"lockfile_of": locks, "workspace": bool(j.get("workspaces")) or os.path.exists(d + "/pnpm-workspace.yaml")}
    subprocess.run(["rm", "-rf", d + "/.git"]); return "kept", more


for r in order[len(looked):]:
    if sum(x["why"] == "kept" for x in looked) >= N: break
    why, more = look(r); looked.append({**r, "why": why, **more}); json.dump(looked, open(g, "w"), indent=1)
    if why != "kept": subprocess.run(["rm", "-rf", f"{INTO}/{r['name'].replace('/', '__')}"])
    print(len(looked), r["name"], why, more.get("lockfile_of", ""), flush=True)
print("DRAWN", sum(x["why"] == "kept" for x in looked), "of", len(looked), "looked at, from", len(pop), flush=True)

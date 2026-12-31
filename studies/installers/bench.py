"""One lane of the study, inside its closed room: installs each project with each installer, case by case, and writes one line a run.

  python3 -I bench.py fill|count RUNS PROJECT...
fill: each installer once, not timed for the record; it brings into the mirror every package that will be asked for, and shows who fails.
"""
import glob, hashlib, json, os, random, re, resource, shutil, subprocess, sys, time

MODE, RUNS, NAMES = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
KEEP = os.environ.get("KEEP") == "1"  # a check on ourselves: the authors' own lockfile stays
LOOK = os.environ.get("KEEP") == "look"  # another: is every file back the moment "again" ends, and does anything work on after it?
CI_ONLY = os.environ.get("KEEP") == "ci"  # to run thrown-out CI runs again: "first" once, for the lockfile, then "ci"
HOME, W, LIMIT = "/lane/home", "/lane/w", 300
NODE = "/tools/node/bin/node"
BIN = {"npm": [NODE, "/tools/npm/node_modules/npm/bin/npm-cli.js"], "pnpm": None, "Yarn": [NODE, "/tools/yarn/node_modules/@yarnpkg/cli-dist/bin/yarn.js"], "Bun": ["/tools/bun/node_modules/@oven/bun-linux-x64/bin/bun"]}
p = json.load(open("/tools/pnpm/node_modules/pnpm/package.json"))["bin"]; p = "/tools/pnpm/node_modules/pnpm/" + (p if isinstance(p, str) else p["pnpm"])
BIN["pnpm"] = [NODE, p] if open(p, "rb").read(80).startswith(b"#!/usr/bin/env node") or p.endswith(("js", "mjs", "cjs")) else [p]
ENV = {"PATH": "/lane/bin:/tools/node/bin:/usr/bin:/bin", "HOME": HOME, "CI": "1", "LANG": "C.UTF-8", "NODE_EXTRA_CA_CERTS": "/etc/ca.pem", "SSL_CERT_FILE": "/etc/ssl/certs/ca-certificates.crt",
       "YARN_NODE_LINKER": "node-modules", "YARN_IGNORE_PATH": "1", "YARN_ENABLE_TELEMETRY": "0", "YARN_HTTPS_CA_FILE_PATH": "/etc/ssl/certs/ca-certificates.crt"}
if os.environ.get("KEEP") == "trust": ENV |= {"pnpm_config_trust_lockfile": "true", "PNPM_CONFIG_TRUST_LOCKFILE": "true"}  # to find out why: pnpm without its check of every line of the lockfile
LEGACY = os.environ.get("KEEP") == "legacy"  # npm once more where it stopped at a version conflict, with the switch its own message names, set for every command (method, 35 and 41)
STATE = os.environ.get("KEEP") == "state"  # another check: "again" with and without Yarn's own note of what it installed, .yarn/install-state.gz (method, 42)
FIRST = {"npm": ["install", "--ignore-scripts"], "pnpm": ["install", "--no-frozen-lockfile", "--ignore-scripts"], "Yarn": ["install", "--no-immutable", "--mode=skip-build"], "Bun": ["install", "--ignore-scripts"]}
if LEGACY: ENV |= {"npm_config_legacy_peer_deps": "true"}
LOCKED = {"npm": ["ci", "--ignore-scripts"], "pnpm": ["install", "--frozen-lockfile", "--ignore-scripts"], "Yarn": ["install", "--immutable", "--mode=skip-build"], "Bun": ["install", "--frozen-lockfile", "--ignore-scripts"]}
ADD = {"npm": ["install", "--ignore-scripts"], "pnpm": ["add", "--ignore-workspace-root-check", "--ignore-scripts"], "Yarn": ["add", "--mode=skip-build"], "Bun": ["add", "--ignore-scripts"]}
SMALL = ["left-pad@1.3.0", "right-pad@1.0.1", "repeat-string@1.6.1", "number-is-nan@2.0.0", "pinkie@2.0.4", "is-windows@1.0.2", "array-uniq@2.1.0"]  # each a package that needs no other
LOCKS = {"npm": "package-lock.json", "pnpm": "pnpm-lock.yaml", "Yarn": "yarn.lock", "Bun": "bun.lock"}
ALL_LOCKS = ("package-lock.json", "npm-shrinkwrap.json", "pnpm-lock.yaml", "yarn.lock", "bun.lock", "bun.lockb")
say = lambda **k: print(json.dumps(k, ensure_ascii=False), flush=True)
rmrf = lambda *a: subprocess.run(["rm", "-rf", *a])


def net():
    for l in open("/proc/net/dev"):
        if "eth0:" in l: f = l.split(":")[1].split(); return int(f[0]), int(f[8])
def steal(): return int(open("/proc/stat").readline().split()[8])


def run(cmd, d):
    """The command alone is timed: from its start to its end, its children included."""
    fd = os.open(d, os.O_RDONLY); os.sync(); os.close(fd)
    out = open("/lane/out.txt", "w+b"); n, s = net(), steal(); t = time.perf_counter()
    c = subprocess.Popen(cmd, cwd=d, env=ENV, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT, start_new_session=True); dead = t + LIMIT; rc = None
    import threading; kill = threading.Timer(LIMIT, lambda: os.killpg(c.pid, 9)); kill.start()
    _, st, u = os.wait4(c.pid, 0); t = time.perf_counter() - t; kill.cancel(); c.returncode = 0; m = net()
    out.seek(0); text = out.read().decode(errors="replace"); out.close()
    return {"rc": os.waitstatus_to_exitcode(st), "s": round(t, 4), "cpu_s": round(u.ru_utime + u.ru_stime, 3), "mem_mb": round(u.ru_maxrss / 1024, 1), "down": m[0] - n[0], "up": m[1] - n[1], "steal": steal() - s, "at": round(time.time(), 3)}, text


def workspaces(d, by):
    """Every package.json that is part of the project, as the installer its authors use would read it: pnpm by pnpm-workspace.yaml, the others by "workspaces"."""
    j = json.load(open(d + "/package.json")); w = (j.get("workspaces") or []) if by != ["pnpm"] else []; w = list(w.get("packages", []) if isinstance(w, dict) else w); f = d + "/pnpm-workspace.yaml"
    if "pnpm" in by and os.path.exists(f):
        on = False
        if re.search(r"^recursiveInstall:\s*false", open(f).read(), re.M): return [d]  # its authors tell pnpm to install the top folder alone
        for l in open(f):
            if re.match(r"packages\s*:", l): on = True
            elif on and re.match(r"\s*-\s*", l): w.append(re.sub(r"\s+#.*", "", re.sub(r"^\s*-\s*", "", l)).strip().strip("'\""))
            elif on and l.strip() and not l.lstrip().startswith("#"): on = False
    found, out = set(), set()
    for g in w:
        neg = g.startswith("!"); g = g.lstrip("!").removeprefix("./").rstrip("/")
        for at in glob.glob(f"{d}/{g}/package.json", recursive=True):
            if "/node_modules/" not in at: (out if neg else found).add(os.path.dirname(at))
    return [d, *sorted(found - out - {d})]


def there(dirs):
    """Of the packages the project's own files ask for by name, how many can be found from where they are asked for."""
    want = miss = 0; gone = []
    for w in dirs:
        try: j = json.load(open(w + "/package.json"))
        except Exception: continue
        for n in {**(j.get("dependencies") or {}), **(j.get("devDependencies") or {})}:
            if n in (j.get("optionalDependencies") or {}): continue
            want += 1; at = w
            while not os.path.lexists(f"{at}/node_modules/{n}"):  # a link to a folder that only a later build makes counts as there
                if at in (W, "/"): miss += 1; gone.append(f"{os.path.relpath(w, W)}: {n}"); break
                at = os.path.dirname(at)
    return want, miss, gone[:5]


def count(d):
    """Packages on the disk, by name and version, and the space they take (a file linked twice counts once)."""
    got = set()
    for at, dirs, files in os.walk(d):
        if "package.json" in files and re.search(r"node_modules/(@[^/]+/)?[^/]+$", at) and not os.path.islink(at):
            try: j = json.load(open(at + "/package.json")); got.add(f"{j['name']}@{j['version']}")
            except Exception: pass
    return got
def files(d):
    """Every file and link below the project's node_modules folders, with what is in it."""
    got = {}
    for at, dirs, fs in os.walk(d):
        if "/node_modules" not in at + "/": dirs[:] = [x for x in dirs if x != ".git"]; continue
        for n in fs + [x for x in dirs if os.path.islink(f"{at}/{x}")]:
            f = f"{at}/{n}"; got[f[len(d) + 1:]] = "-> " + os.readlink(f) if os.path.islink(f) else hashlib.file_digest(open(f, "rb"), "sha256").hexdigest()
    return got
def alive(): return {int(p): open(f"/proc/{p}/cmdline").read().replace("\0", " ")[:200] for p in os.listdir("/proc") if p.isdigit() and os.path.exists(f"/proc/{p}/cmdline")}
size = lambda *a: int(subprocess.run(["du", "-sc", "--block-size=1", *a], capture_output=True, text=True).stdout.split()[-2] or 0)


def fresh(name, who):
    """The project as its authors left it, less three things: every lockfile, the pin on one installer, and node_modules."""
    global W; rmrf(W); shutil.copytree("/projects/" + name, W, symlinks=True)
    for l in ALL_LOCKS if not KEEP else ():
        if os.path.exists(f"{W}/{l}"): os.remove(f"{W}/{l}")
    f = W + "/package.json"; j = json.load(open(f)); cut = [k for k in ("packageManager", "devEngines") if j.pop(k, None) is not None]
    for k in ("npm", "pnpm", "yarn", "bun"):
        if isinstance(j.get("engines"), dict) and j["engines"].pop(k, None) is not None: cut.append("engines." + k)
    json.dump(j, open(f, "w"), indent=2, ensure_ascii=False); return cut
def nothing():
    rmrf(HOME); os.makedirs(HOME); open(HOME + "/.npmrc", "w").write("cafile=/etc/ssl/certs/ca-certificates.crt\n")
    for f in (".yarn/cache", ".yarn/unplugged"):  # three projects tell Yarn to keep its cache inside the project (method, 34)
        if not os.path.exists(f"/projects/{name}/{f}"): rmrf(f"{W}/{f}")
def modules(state=False):
    subprocess.run(["find", W, "-name", "node_modules", "-prune", "-exec", "rm", "-rf", "{}", "+"])
    for f in (".pnp.cjs", ".pnp.loader.mjs", ".yarn/install-state.gz"):
        if os.path.exists(f"{W}/{f}") and not (state and "state" in f): os.remove(f"{W}/{f}")
def tail(t):
    t = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", t).strip(); return t if len(t) < 2600 else t[:1000] + "\n[...]\n" + t[-1500:]
OWNER = {"package-lock.json": "npm", "npm-shrinkwrap.json": "npm", "pnpm-lock.yaml": "pnpm", "yarn.lock": "Yarn", "bun.lock": "Bun", "bun.lockb": "Bun"}


for name in NAMES:
    name, _, some = name.partition("="); some = some.split(",") if some else list(BIN)
    by = sorted({OWNER[l] for l in ALL_LOCKS if os.path.exists(f"/projects/{name}/{l}")})
    if MODE == "fill":
        for who in by if not LEGACY else ():  # as its authors left it, by the installer whose lockfile they keep: does it work at all here?
            rmrf(W); shutil.copytree("/projects/" + name, W, symlinks=True); nothing(); ws = workspaces(W, by); r, text = run(BIN[who] + LOCKED[who], W); want, miss, gone = there(ws)
            say(project=name.replace("__", "/"), **{"with": who}, kind="as-left", **r, asked_for=want, not_there=miss, such_as=gone, says="" if r["rc"] == 0 else tail(text))
    who_first = sorted(some, key=lambda w: hashlib.sha256(f"{name} {w} {MODE}".encode()).digest())
    for who in who_first:
        cut = fresh(name, who); ws = workspaces(W, by); base = {"project": name.replace("__", "/"), "with": who}; b = BIN[who]
        if MODE == "fill":
            for attempt in (1, 2):
                nothing(); modules(); r, text = run(b + FIRST[who], W)
                if r["rc"] == 0: break
            want, miss, gone = there(ws); pk = count(W) if r["rc"] == 0 else set(); lock = r["rc"] == 0 and os.path.exists(f"{W}/{LOCKS[who]}")
            say(**base, kind="fill", **r, attempts=attempt, unpinned=cut, folders=len(ws), asked_for=want, not_there=miss, such_as=gone, packages=len(pk), wrote_lock=lock, says="" if r["rc"] == 0 else tail(text))
            if r["rc"] == 0:
                modules(); r2, text = run(b + LOCKED[who], W); say(**base, kind="fill-locked", **r2, says="" if r2["rc"] == 0 else tail(text))
                small = [s for s in SMALL if not any(q.startswith(s.rsplit("@", 1)[0] + "@") for q in pk)][:max(RUNS, 3)]; json.dump(small, open("/lane/small.json", "w"))
                for s in small: r3, text = run(b + ADD[who] + [s], W)
                say(**base, kind="fill-add", **r3, small=small, says="" if r3["rc"] == 0 else tail(text))
            continue
        # counted
        def do(case, rep, cmd, prep, look=False):
            for go in range(12):
                prep(); r, text = run(cmd, W)
                if r["steal"] <= max(1, 16 * r["s"]) or case == "add": break  # more than 1% of the CPU time was lost to steal: thrown out, and run again when it is quieter (method, 37)
                say(**base, kind="disturbed", case=case, rep=rep, go=go, **r); time.sleep(min(20 * (go + 1), 120))
            if look: r |= {"disk_modules": size(W) - bare, "disk_all": size(W, HOME) - bare}
            if case == "first" and rep == 0 and r["rc"] == 0: want, miss, gone = there(ws); r |= {"asked_for": want, "not_there": miss, "such_as": gone, "packages": len(count(W))}
            say(**base, kind="run", case=case, rep=rep, **r, **({"says": tail(text)} if r["rc"] else {})); return r["rc"] == 0
        bare = size(W); lock = f"{W}/{LOCKS[who]}"
        if KEEP:
            for i in range(RUNS): do("own-lockfile", i, b + FIRST[who], lambda: (fresh(name, who), nothing()))
            continue
        def clean(): nothing(); modules(); os.path.exists(lock) and os.remove(lock)
        ok = all([do("first", i, b + FIRST[who], clean, i == 0) for i in range(1 if CI_ONLY or STATE else RUNS)])
        if not ok: continue
        [do("ci", i, b + LOCKED[who], lambda: (nothing(), modules()), i == 0) for i in range(1 if STATE else RUNS)]
        if CI_ONLY: continue
        if STATE:
            for i in range(RUNS): [do(c, i, b + LOCKED[who], lambda: modules(c == "again-with-state")) for c in (("again", "again-with-state") if i % 2 else ("again-with-state", "again"))]
            continue
        if LOOK:
            was = files(W); modules(); left = len(files(W)); before = alive(); r, text = run(b + LOCKED[who], W); on = [c for p, c in alive().items() if p not in before]; a = files(W); time.sleep(3); z = files(W)
            odd = sorted(k for k in {*was, *a} if was.get(k) != a.get(k))
            say(**base, kind="look", **r, files_after_ci=len(was), files_after_removing=left, files_after_again=len(a), missing=len(was.keys() - a.keys()), other_content=len([k for k in was.keys() & a.keys() if was[k] != a[k]]), such_as=odd[:5], changed_in_3_s=len([k for k in {*a, *z} if a.get(k) != z.get(k)]), still_running=on)
            continue
        [do("again", i, b + LOCKED[who], modules, i == 0) for i in range(RUNS)]
        pk = count(W); small = [s for s in SMALL if not any(q.startswith(s.rsplit("@", 1)[0] + "@") for q in pk)][:RUNS]
        for i, s in enumerate(small): do("add", i, b + ADD[who] + [s], lambda: None)
    rmrf(W)
say(kind="lane-done", lane=os.environ.get("LANE"), versions={w: subprocess.run(BIN[w] + ["--version"], capture_output=True, text=True, env=ENV, cwd="/lane").stdout.strip() for w in BIN})

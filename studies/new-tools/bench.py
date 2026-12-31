"""Times pairs of an old and a new command four ways (METHOD.md): every processor or one, each tool's own choice of files or the same files. One JSON line a run.

  python3 -I bench.py PAIRS.json OUT.jsonl [RUNS] [NAME...]

A pair: {"name", "in": folder, "old", "new", "same": the new one told to leave nothing out, "less": the old one told to leave the same out, "one": the new one's own switch for
one thread, "ways": only these of the ways, "fresh": [a file, its copy], made anew before each run and not timed, for commands that change a file in place, "answer": lines | paths | names | size | text | unpack:COMMAND}. All but name, in, old, new and answer may be missing.
"""
import ctypes, hashlib, json, os, random, re, shutil, struct, subprocess, sys, threading, time
PAIRS = json.load(open(sys.argv[1])); OUT = open(sys.argv[2], "a"); RUNS = int(sys.argv[3]) if len(sys.argv) > 3 else 30; ONLY = sys.argv[4:]
CPUS = sorted(os.sched_getaffinity(0)); ENV = {"PATH": os.environ["PATH"], "HOME": "/tmp", "LC_ALL": "C.UTF-8"}; TO = os.environ.get("TO", "/dev/shm/answer")
def say(**k): OUT.write(json.dumps(k, ensure_ascii=False) + "\n"); OUT.flush()


LIBC = ctypes.CDLL(None, use_errno=True); RULE = ctypes.create_string_buffer(b"".join(struct.pack("HBBI", *x) for x in ((0x20, 0, 0, 0), (0x15, 0, 1, 203), (6, 0, 0, 0x50000 | 22), (6, 0, 0, 0x7FFF0000))))
def hold(cpus):
    """On these processors and no others. Some tools choose their own; as in a container with fewer processors, the system then says no (EINVAL to sched_setaffinity, number 203)."""
    os.sched_setaffinity(0, cpus); prog = ctypes.create_string_buffer(struct.pack("HP", 4, ctypes.addressof(RULE)))
    if LIBC.prctl(38, 1, 0, 0, 0) or LIBC.prctl(22, 2, prog, 0, 0): raise OSError(ctypes.get_errno(), "the rule was not taken")


def run(cmd, at, cpus, watch=False):
    """One command from start to end, its output in a real file, held to CPUS by the system. With watch: also the most threads it had, asked while it runs, so never in a timed run."""
    most, over = [0], threading.Event()
    with open(TO, "wb") as f:
        t = time.perf_counter(); p = subprocess.Popen(["bash", "-c", "exec " + cmd], cwd=at, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.PIPE, env=ENV, preexec_fn=lambda: hold(cpus))
        if watch:
            def look():
                while not over.is_set():
                    try: most[0] = max(most[0], len(os.listdir(f"/proc/{p.pid}/task")))
                    except OSError: return
            w = threading.Thread(target=look); w.start()
        err = p.stderr.read(); _, code, u = os.wait4(p.pid, 0); s = time.perf_counter() - t; p.returncode = os.waitstatus_to_exitcode(code); over.set()
    return {"rc": p.returncode, "s": round(s, 6), "cpu_s": round(u.ru_utime + u.ru_stime, 6), "mem_mb": round(u.ru_maxrss / 1024, 1), **({"threads": most[0]} if watch else {}), **({"says": err.decode(errors="replace")[-300:]} if p.returncode else {})}


def answer(how):
    """What the last command wrote, in a form in which two tools can be compared, and how much it was."""
    b = open(TO, "rb").read()
    if how.startswith("unpack:"): u = subprocess.run(["bash", "-c", how[7:]], stdin=open(TO, "rb"), capture_output=True).stdout; return hashlib.sha256(u).hexdigest(), len(b), []
    if how == "text": return hashlib.sha256(b.strip()).hexdigest(), len(b), []
    if how == "size": n = re.search(rb"\d+", b); return n and n[0].decode(), len(b), []
    l = [x.removeprefix(b"./") for x in b.splitlines()]
    if how == "paths": l = [x.rstrip(b"/") for x in l]
    if how == "names": l = [x for x in (re.split(rb" -> | \xe2\x87\x92 ", y)[0].strip(b"'").rstrip(b":") for y in l) if x not in (b"", b".")]  # a list of a folder: some add where a link leads, or name the first folder
    l = sorted(l); return hashlib.sha256(b"\n".join(l)).hexdigest(), len(l), l


if os.path.isdir("small") and not os.path.isdir("/dev/shm/nt/small"): shutil.copytree("small", "/dev/shm/nt/small", symlinks=True)
if os.path.isfile("larger-file"): shutil.copy("larger-file", "/dev/shm/nt/")


def fresh(p):
    if p.get("fresh"): shutil.copyfile(*(os.path.join(p["in"], f) for f in p["fresh"]))


for p in PAIRS:
    if ONLY and p["name"] not in ONLY: continue
    old, new, at = p["old"], p["new"], p["in"]; same, less, one = p.get("same", new), p.get("less"), p.get("one")
    ways = {"A": (CPUS, old, new), "B": (CPUS, old, same), "C": (CPUS[:1], old, new), "D": (CPUS[:1], old, same), "self": (CPUS[:1], old, old)}
    if less: ways |= {"less": (CPUS, less, new), "less-one": (CPUS[:1], less, new)}
    if one: ways["D-own-switch"] = (CPUS[:1], old, one)
    if p.get("scales"): ways |= {f"on-{n}": (CPUS[:n], old, same) for n in (2, 4, 8) if n < len(CPUS)}
    if p.get("ways"): ways = {w: ways[w] for w in p["ways"]}
    say(kind="pair", at=time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), cpus=len(CPUS), **p); first = {}
    for way, (cpus, a, b) in ways.items():  # once each, not timed: brings the files into memory, and says whether both do the same
        got = []
        for who, c in (("old", a), ("new", b)):
            fresh(p); r = run(c, at, cpus, watch=True)
            if p.get("fresh"): shutil.copyfile(os.path.join(at, p["fresh"][1]), TO)
            h, n, l = answer(p["answer"]); got.append((h, l)); say(kind="look", name=p["name"], way=way, who=who, cmd=c, on=len(cpus), found=n, **r)
        x, y = (set(l) for _, l in got); say(kind="same", name=p["name"], way=way, same=got[0][0] == got[1][0], only_old=[v.decode(errors="replace")[:200] for v in sorted(x - y)[:5]], only_new=[v.decode(errors="replace")[:200] for v in sorted(y - x)[:5]])
    todo = [(w, who) for w in ways for who in ("old", "new")]; rng = random.Random(p["name"])
    for rep in range(RUNS):
        rng.shuffle(todo)
        for way, who in todo: fresh(p); cpus, a, b = ways[way]; say(kind="run", name=p["name"], way=way, who=who, rep=rep, **run(a if who == "old" else b, at, cpus))
print("DONE")

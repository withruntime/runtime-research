"""Sends the drawn projects through the lanes, one room at a time in each, and keeps every line. Carries on where it stopped.

  python3 -I drive.py fill|count RUNS LANES [OUT] [PROJECT...]      as root, after setup.sh
"""
import json, os, platform, queue, subprocess, sys, threading, time
R = os.environ.get("R", "/srv/pm"); MODE, RUNS, LANES = sys.argv[1], sys.argv[2], int(sys.argv[3]); OUT = f"{R}/out/{sys.argv[4] if len(sys.argv) > 4 else MODE}.jsonl"
names = sys.argv[5:] or [d["name"] for d in json.load(open(R + "/draw/draw.json")) if d["why"] == "kept"]
only = {}
if MODE == "count":  # who ended without an error in the first pass is timed; projects that all four could install go first
    for l in open(os.environ.get("FIRST", R + "/out/first-pass.jsonl")):
        r = json.loads(l)
        if r["kind"] == "fill": only.setdefault(r["project"], {})[r["with"]] = r["rc"] == 0
    asked = os.environ.get("ONLY", "npm pnpm Yarn Bun").split(); only = {p: [w for w in v if v[w] and w in asked] for p, v in only.items()}; names = sorted((n for n in names if only.get(n)), key=lambda n: -len(only[n]))
import shutil
used = lambda: shutil.disk_usage(R).used / 1e9
START, MORE = used(), float(os.environ.get("MORE_GB", 10))  # the drive may grow by this much and no more
done = {json.loads(l)["project"] for l in open(OUT) if '"room-done"' in l} if os.path.exists(OUT) else set()
q = queue.Queue(); [q.put(n) for n in names if n not in done]; lock = threading.Lock(); f = open(OUT, "a"); total = q.qsize(); t0 = time.time(); n = 0
cpu = [l.split(":")[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")]
f.write(json.dumps({"kind": "machine", "at": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "cpu": cpu[0], "cpus": os.cpu_count(), "kernel": platform.release(), "memory_gb": round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 2 ** 30, 1), "lanes": LANES, "network": {k: os.environ.get(k) for k in ("RATE", "RTT_MS")}}) + "\n")


def lane(i):
    global n
    while True:
        if used() > START + MORE: print(f"STOPPED: the drive grew by {used() - START:.0f} GB", flush=True); return
        try: name = q.get_nowait()
        except queue.Empty: return
        t = time.time(); p = subprocess.run([R + "/room.sh", str(i), "python3", "-I", "/study/bench.py", MODE, RUNS, name.replace("/", "__") + ("=" + ",".join(only[name]) if name in only else "")], capture_output=True, text=True)
        lines = [json.loads(l) for l in p.stdout.splitlines() if l.startswith("{")]
        with lock:
            for l in lines: f.write(json.dumps({**l, "lane": i}, ensure_ascii=False) + "\n")
            f.write(json.dumps({"kind": "room-done", "project": name, "lane": i, "rc": p.returncode, "s": round(time.time() - t, 1), "says": p.stderr[-800:]}) + "\n"); f.flush(); n += 1
            print(f"{n}/{total} {time.time() - t0:.0f}s {name} (drive {used() - START:+.1f} GB)", " ".join(f"{l['with']}:{'ok' if not l['rc'] else 'FAIL'}{'' if not l.get('not_there') else '-' + str(l['not_there'])}:{l['s']}" for l in lines if l["kind"] == "fill" or (l["kind"] == "run" and l["case"] == "first" and l["rep"] == 0)), p.stderr[-200:].replace("\n", " "), flush=True)


ts = [threading.Thread(target=lane, args=(i,)) for i in range(LANES)]; [t.start() for t in ts]; [t.join() for t in ts]; print("ALL DONE", flush=True)

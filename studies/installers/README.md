# Which package manager is fastest?

npm, pnpm, Yarn and Bun on 100 open source projects picked at random. A study by Runtime, a cloud company, 29 to 31 December 2026.

| File | What it is |
|---|---|
| [METHOD.md](METHOD.md) | What we did and why, written before the first counted run, with every later change |
| `draw.py`, `fetch.py`, `data/population.json`, `data/draw.json` | The population of 6,848 projects, the random order, and the 133 looked at, each with its commit and the reason |
| `setup.sh`, `versions.env` | The machine: the four package managers, the npm registry mirror, the sandboxes |
| `bench.py`, `drive.py` | What runs in one sandbox, and the scheduling of projects over the sandboxes |
| `data/first-pass.jsonl`, `data/first-pass-again.jsonl`, `data/count.jsonl` | Every single run, one line each, failures with what the package manager said |
| `checks.sh` | The checks on ourselves: is every file back, the projects' own lockfiles, a slower network |
| `data/look.jsonl`, `data/own-lockfile.jsonl`, `data/slow-network.jsonl`, `data/slow-network-went-out.jsonl` | What those checks said (`own-lockfile-uncounted` filled the mirror first) |
| `went_out.py`, `data/went-out.jsonl`, `data/went-out-log.jsonl.xz`, `data/count-again.jsonl` | The runs that waited for the real registry, thrown out, the mirror's own log lines that prove it for each of the 150, and the runs done again in their place |
| `data/count-again-went-out.jsonl` | Which of those runs waited for the real registry a second time |
| `data/playwriter-again.jsonl` | One project fetched again with every part it points to; all four still fail (method, change 15) |
| `data/pnpm-without-its-check.jsonl` | Ten projects with pnpm's check of the lockfile turned off, to see what it costs |
| `again.sh`, `data/yarn-no-cache.jsonl`, `data/npm-legacy.jsonl`, `data/slow-network.jsonl` | What two AI reviewers asked for, which had not seen our view: Yarn on three projects with its cache inside the project cleared too, npm with `--legacy-peer-deps`, and a slower network on all 51 |
| `data/stopped-cpu-steal.jsonl` | Runs stopped because more than 1% of CPU time was lost to steal; see change 37 |
| `data/stopped-run-on-a-drive.jsonl` | The first count, stopped after 19 projects; see change 8 in the method |
| `data/yarn-state.jsonl`, `data/npm-legacy-first-install-only.jsonl` | Yarn's warm install with and without its state file; `--legacy-peer-deps` as we first tried it, on one command of three (method, 41, 42 and 48). `count.py` divides Yarn’s warm install times by that ratio and keeps each time as measured in the raw data |
| `count.py`, `data/results.json` | From the raw lines to every number on the page |
| `page/` | The page, made from `results.json`, and its Markdown twin, made from the page |

Three things were changed in the raw lines by hand. In a message of npm, a person's email address now reads `[address]`. The kernel's version is shortened to `6.18`. And in `data/yarn-no-cache.jsonl`, the 12 runs of drl990114/MarkFlowy that a later set replaced are marked `"kind": "replaced"` (method, change 34).

## Run it again

```
sudo bash run.sh
```

An empty Ubuntu 24.04 machine with 16 vCPUs, 32 GB and 80 GB of free disk. About nine hours. The installs run on a RAM disk, so they do not wear yours. To count our raw numbers again without a machine:

```
cat data/first-pass.jsonl data/first-pass-again.jsonl data/count.jsonl > raw.jsonl && python3 -I count.py raw.jsonl data/draw.json
```

`page/build.py` also needs a folder with the page's fonts, which are not here; the counting does not.

Your times will differ with your CPU and disk. Newer packages will have come out, so some projects will install other versions than ours.

## What this study cannot show

- **Other machines.** Linux on one kind of server. No macOS, no Windows, where file handling differs.
- **Private code,** and projects with fewer than 1,000 stars.
- **Whether a project then works.** Installed means exit code 0 and every package named in `dependencies` and `devDependencies` present in `node_modules`. We started none of them.
- **Install scripts.** All were skipped. A project that builds something during its install takes longer than shown.
- **Each package manager at its best.** Each ran on its defaults, but for the settings the method names. Yarn's own default layout was not tried; it may be faster.
- **Yarn 1.** Many projects still use it. We ran the newest Yarn, which refuses to use an old Yarn 1 lockfile unchanged.
- **Projects one of the four could not install.** Speed is compared only on those that all four could.

## Licence

Code: MIT. Numbers, text and pictures: CC BY 4.0, "Runtime Research". The projects and packages belong to their makers, and their code is not in this folder, except short pieces quoted in the output and errors of the package managers. Those stay under their makers' licences.

## Mistakes

Found one? We correct it in the open: what was wrong, since when, and what it changes.

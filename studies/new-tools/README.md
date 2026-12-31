# Are the new tools really faster?

21 new command-line tools against the classic ones they replace, each timed four ways. A study by Runtime, a cloud company, 30 December 2026.

| File | What it is |
|---|---|
| [METHOD.md](METHOD.md) | What we did and why, written before the first counted run, with every later change |
| `list.py`, `versions.json` | How the tools were found, and the release of each |
| `pairs.json`, `pairs-small.json` | Every command, old and new, on the large set and in the small project |
| `pairs-larger.json` | Runs with other options or versions: a larger file for `pixz`, `sd` in place, `uutils`' main build, `grep` told what to skip |
| `newest.sh`, `pairs-newest.json`, `versions-newest.json` | The same tools against the newest release of each classic tool |
| `files.sh`, `rig.sh`, `larger.sh` | Everything the study runs on, made into one pack: Ubuntu 24.04, the tools, the files |
| `bench.py` | The timing: one line for each run |
| `pack.py` | Compresses the raw lines |
| `check.py` | Whether the pieces may be counted |
| `data/raw.jsonl.xz` | Every counted run, with the piece it came in and the chip it ran on |
| `data/first-tenth.jsonl.xz` | The trial before the count |
| `data/refused-*.jsonl.xz` | Runs that failed our own checks, and are not counted |
| `count.py`, `data/results.json` | From the raw lines to every number on the page |
| [RECOUNT.md](RECOUNT.md), `recount.py` | The second count, written by an AI agent that saw neither our count nor our numbers |
| `page/` | The page, made from `results.json` |

## Run it again

As root on Ubuntu 24.04, with 16 GB of memory or more and nothing else at work. `run.sh` limits each command to one thread per core, as we did.

```
apt-get install -y git curl python3 xz-utils build-essential zlib1g-dev libzstd-dev
mkdir -p /srv/nt && echo 7.4 > /srv/nt/linux-version
bash rig.sh .
bash run.sh rig.tar.gz mine.jsonl pairs 30
bash run.sh rig.tar.gz mine-small.jsonl pairs-small 30
```

It needs about 9 GB of free disk. The second line takes the Linux we searched; without it, the newest of the day is taken.

For the runs with other options, `bash larger.sh rig.tar.gz larger.tar.gz` and then `bash run.sh larger.tar.gz mine-larger.jsonl pairs-larger 30`. For the newest classic tools, `bash newest.sh larger.tar.gz newest.tar.gz` and then `bash run.sh newest.tar.gz mine-newest.jsonl pairs-newest 30`. `newest.sh` takes the newest releases of the day; ours are in `versions-newest.json`.

To count our own runs again, without a machine for it:

```
xz -dc data/raw.jsonl.xz > raw.jsonl && python3 -I check.py raw.jsonl && python3 -I count.py raw.jsonl > results.json
```

`page/build.py` also needs a folder with the page's fonts, which are not here; the counting does not.

Your times will differ with your CPU. We ran on servers with an AMD Ryzen 7 9700X, 8 cores.

## What this study cannot show

- **Other machines.** Linux on one kind of server. No macOS, no Windows.
- **Cold reads from an SSD.** Our files were in memory.
- **Other work.** Each tool did one job here, and most can do many.
- **Whether a tool is nicer to use.** Many are, and that was not measured.
- **Much about commands that end within 5 ms.** There, process startup is most of the time.

## Licence

Code: MIT. Numbers, text and pictures: CC BY 4.0, "Runtime Research". The tools, the source of Linux and the small project belong to their makers, and their code is not in this folder, except short lines quoted in the tools' output. Those stay under their makers' licences.

## Mistakes

Found one? We correct it in the open: what was wrong, since when, and what it changes.

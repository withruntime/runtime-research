# Method: the new tool is ten times faster. Is it doing the same work?

**The wording was changed on 31 December** to the usual technical terms (CPU cores, package manager, median, flaky and the like). No rule, number or date changed with it.

Written 29 December 2026, before any counted run. Nothing had run but a small trial on a virtual machine, whose numbers are not used. Changes after the first counted run are listed at the end, each with its
date and reason.

**The question.** New commands promise to be many times as fast as the ones every Linux has. How much of that is a better program, how much is leaving files out, and how
much is using every core?

**Who asks.** Runtime, a cloud company. None of these tools is ours, and nobody paid us.

## The pairs

A list made by two rules, not by what we expect to find:

1. From the public list [modern-unix](https://github.com/ibraheemdev/modern-unix): every tool that says it replaces a command of a usual Linux and ends by itself with an answer that can be compared. So no
   editors, prompts or viewers of a running machine.
2. Every drop-in for `grep`, `find`, `sed`, `sort`, `du`, `ls`, `wc`, `gzip`, `bzip2`, `xz`, `sha256sum` or `jq` that Ubuntu 24.04 packages, or that has 5,000 stars or more on GitHub.

The final list, with every tool left out and the reason, is written here **before** the first counted run, and is then closed. Newest stable release of each on that day, as its maker ships it. The old command is
the one of Ubuntu 24.04, and also the newest release of it where that is another.

**Closed on 30 December 2026, 15:45 UTC, before any counted run.** Versions are the newest release that day, read from each maker's page; stars were read the evening before. `list.py` finds Ubuntu's packages.

| For | In | Why |
|---|---|---|
| `grep` | `rg` 16.0.0, `ugrep` 7.8.5, `ag` 2.2.0, `ack` 3.10.0 | Rule 1 (`rg`); Ubuntu packages all four |
| `find` | `fd` 10.5.2 | Rules 1 and 2 |
| `ls` | `eza` 0.23.5, `lsd` 1.2.0, uutils 0.13.0 | Rule 1; uutils by its 24,583 stars |
| `du` | `dust` 1.2.8, uutils 0.13.0 | Rule 1; stars |
| `sed` | `sd` 1.1.0 | Rules 1 and 2 |
| `cat` | `bat` 0.27.0 | Rule 1: "a cat clone" |
| `cut` | `choose` 1.3.7 | Rule 1: "alternative to cut" |
| `sort`, `wc`, `sha256sum` | uutils 0.13.0 | Stars |
| `jq` | `gojq` 0.12.21 | Ubuntu packages it |
| `gzip` | `pigz` 2.8 | Ubuntu packages it |
| `bzip2` | `lbzip2` 2.5, `pbzip2` 1.1.13 | Ubuntu packages them |
| `xz` | `pixz` 1.0.7 | Ubuntu packages it |

`versions.json` holds every version, read from the measured package itself. `sd` calls itself 1.0.0 there; its file is, byte for byte, the one its maker released as 1.1.0.

That is 21 pairs. **Apart, never in the headline:** `b3sum` 1.8.9 against `sha256sum`, as it makes another kind of checksum.

**Looked at and left out:** `jaq` (3,897 stars, not in Ubuntu 24.04, so by our own rule out, though it claims speed). `zopfli` packs harder on purpose and its levels cannot be matched. `bzip3` and `zstd` write other
formats. `pcregrep` offers another pattern language, not a faster `grep`. `xgrep`, `bbe`, `pyp`, `only`: other work. `duf`, `procs`, `bottom`, `glances`, `gtop`: they show a running machine, whose answer changes from run to run.
`httpie`, `curlie`, `xh`, `doggo`, `gping`: most of their time is another machine's. `delta`, `broot`, `fzf`, `mcfly`, `zoxide`, `lazygit`, `cheat`, `tldr`, `hyperfine`, `jq`: they replace no command, or wait for a person.

## Four ways to run each pair

The trial changed two things at once, so it could not say which one mattered. Now each is changed alone:

| | Its own choice of files | The same files on both sides |
|---|---|---|
| **Every core** | A: as people type it | B |
| **One core** | C | D: the same work |

- **Same files:** the new tool is told to leave nothing out, by its own documented options. Where the old one can leave out the same files instead, that is run too: both ways of being fair.
- **One core:** both are held to the same single core by the system. Some tools count the machine's cores and ignore that, and would then run 16 threads on one. So the number of threads
  is recorded, and where it is not one, the maker's own option for one thread is run too and both are shown.
- **The old side is not assumed to use one core.** Newer releases of `xz` use many by themselves. It is recorded for both sides.
- **Where a tool cannot leave files out, or cannot use more cores,** B or C is checked once and shown as equal by design.
- **For pairs that use many cores:** also 2 and 4, beside 1 and 8, so the page can answer "how fast on my machine?".
- A pair in which the tools do different work by design (another kind of checksum, another format) is shown apart and never in the headline.

## Three sizes

Closed on 30 December, before any counted run. Files are in memory.

- **Large:** a clone of Linux 7.4's source (its newest stable release that day), without its history.
- **Small:** cyntler/hamburger-react, the first project in the random order of study 1, Which package manager is fastest?, with its packages installed from its own lockfile. This is where leaving out what a project does not keep matters most.
- **One big file:** 30 MB of Linux's drivers, joined in the order of their names. For `choose` and `gojq` a made table and made records, as `rig.sh` writes them.

The headline counts each pair once, on the large project or the big file. The small project stands beside it, for the pairs that go through folders. Not done: the first draft also wanted one more run from the disk.

## What is measured

- **Time** from start to end, 30 runs each, the order drawn anew each round. Under 5 ms the start of a program is most of the time, so such pairs get a larger input or are marked.
- **CPU time**, so that "faster" and "less work" can be told apart.
- **The answer.** Each pair has its own written way to compare, made before its first counted run: lines sorted for searches, paths and sizes for lists, and for compressors the unpacked bytes, with the packed
  size beside the time and the levels matched. A pair whose answers differ is shown as such, with the first lines that differ.
- **Where the output goes:** the same real file for all. Some commands stop at the first match when nobody reads them. The language setting is `C.UTF-8` for all, as it changes `grep` and `sort` a lot.

## How it is counted

- The median of 30. How many times as fast, with the range that holds 95% of 10,000 redraws.
- **"Still ahead"** means that the whole 95% range under D is above 1.0. **"Kept its lead"** means that under D at least half of the lead under A is left, counted in doublings (from 16× to at least 4×).
- **The headline** is three counts, never a percentage: in how many pairs the new tool is ahead as people type it (the whole 95% range under A above 1.0), in how many it is still ahead under D, and in how many of the
  first it kept its lead. The first count was added on 30 December, before any counted run, as the first look showed that some new tools have no lead to keep.
- **Where the lead comes from:** the lead under A is split in three factors that multiply back to it exactly: files left out, cores, and the program itself (D). Leaving files out also changes how much the
  cores help, so the first two are worked out by both paths, A to B to D and A to C to D. The page shows the middle of the two (geometric mean) and how far apart they are.

## What we expect, and what would prove us wrong

We expect most of the lead to come from files left out and from cores. **If the lead is as large under D as under A in most pairs, the new tools are simply better, and that is the headline.** For
`rg` against `grep` others find exactly that on the source of Linux, so this may well happen.

## We also check ourselves

- The old command against itself, as if it were a pair: it must come out within 2% of 1.0. If not, the measuring is wrong, and nothing counts until it is mended.
- A tenth first: three pairs, one size. One that leaves files out (`rg`), one that uses many cores (`pigz`), one expected to do neither (`sd` or `jaq`). For the last, four equal ways are a finding, not a fault.
- Someone who has not seen our numbers counts them again from the raw file. (It was an AI agent. No person outside Runtime has reviewed the study.)
- Every pair's page part has one plain sentence, a table, the versions, the exact commands and the raw file, so that anyone can quote it and repeat it.
- Leaving files out and using every core is good design, and the page says so. It shows where the speed comes from; it blames nobody.

## Where it runs

On a server of ours with nothing else on it. A first try was on a shared virtual machine, where processors are shared as in any cloud: one `grep`, held to one core, took from 1.35 to 2.8 seconds. That is too wide a spread to tell two tools apart, so none of those runs is used. (These two sentences are clearer since 31 December, 04:30 UTC. Until then they read: a virtual machine beside others, and no number of runs makes that good enough.)
The two sides may use 8 cores: one thread of each of the 8 cores of one chip, the other thread left idle. All groups run on servers with the same chip (AMD Ryzen 7 9700X). (Before the first tenth this said 16; the servers
have 8 cores.) A server runs one test at a time and nothing else. Everything runs in a clean Ubuntu 24.04 with every tool in it, made by `rig.sh`, run by `run.sh`.

**Which build of a tool.** The one its maker ships for Ubuntu's own C library, where there are two. `ugrep` ships none for Linux and is built as its page says. `ag`, `pigz`, `lbzip2`, `pbzip2` and `pixz` are Ubuntu's own packages:
their makers ship source only.

**Every pair was looked at once before any counted run,** on 30 December, to see that both sides do the same. What that changed:

- **Some tools leave the cores they are given.** `ugrep` and `ag` choose theirs themselves. The system now refuses that, as a container with fewer cores does (`hold` in `bench.py`), for every command alike.
- **What counts as the same answer.** `./x` and `x` are one path. `eza` and `lsd` add where a link leads, and that is left out. For `dust` the total is compared, in the same unit as `du`'s. With the same files on both sides, all
  pairs give the same answer.
- **What is searched for.** `TODO` in Linux, `React` in the small project, whose own files hold no `TODO`; and files that end in `.h` there and in `.js` here.
- **uutils' main build does not start on Ubuntu 24.04** (it asks for a newer C library), so its other build is used, and the page says so.

## The first tenth

Written before it ran. `rg`, `pigz` and `sd`, 30 runs each: `rg` on a clone of Linux 7.4's source, the other two on 30 MB of that source as one file. What is typed: `first-tenth.json`. It shows whether the measuring is
right; none of its numbers goes on the page.

**A try with two runs each, before it, changed three things.** `grep` was told to leave out every folder whose name begins with a dot, and so left out `.`, where it starts: now `.git` alone. `list.py` minded
capitals and missed `pigz` and `pixz`. And `sd` took about six times as long as `sed` on one big file, with both of its maker's builds. The reason was looked for before it was believed: `sd` writes each line by itself, 91,219 writes for 3 MB.

**What it said, 30 December.** Against themselves, `gzip` came out at 1.0001, `sed` at 0.9995 and `grep` at 0.9995, where 2% off was allowed. So the measuring is right, and the full set began at 17:14 UTC, unchanged.
A first start of the tenth was cut off, as the server was needed for something else, and gave no number. Since then the pairs run in short pieces, on two servers at most.

## Changes after the first counted run

- **30 December, 17:25 UTC: every tool is really held to its cores.** At first `ugrep` and `ag` had their own option for one core, and nothing for 2, 4 or 8. The first piece of the full set showed `ugrep` keeping 11.5
  cores busy where all others had 8, and just as many when it was given 2. So its lead was too large. Now the system itself holds all of them, both sides alike. Tried on six tools: none kept more busy than it was given,
  and each gave the same answer as before. **The full set began again from the start,** and nothing measured before is used. `count.py` marks any side that uses more than it was given.
- **30 December, 17:43 UTC: long pairs are split over several shorter starts.** Within a start both tools run equally often on the same server, in mixed order, and
  the 30 runs of a pair are counted together. All servers have the same chip; `check.py` refuses the numbers if one has not. A piece that was cut off is run again from its start, and nothing of the first try is used.
- **30 December, 18:16 UTC: the pieces of a split pair must agree.** In each way of running, the lead (old time over new) of one piece may be at most 5% from that of another, or `check.py` refuses the pair and we look for the
  reason. The limit was set after seeing the pieces of `ack` and `ag`, and before those of any other pair.
- **30 December, 18:21 UTC: no lead smaller than our own error is claimed.** We let an old command be 2% off against itself. So "ahead" now means that the whole 95% range is above 1.02, no longer above 1.0, and
  slower means that it is below 1 / 1.02. All between is "no clear difference". Set after seeing `rg`, `ugrep`, `ag`, `ack`, `pigz` and `b3sum`, and before any other pair. In the three counts of the headline it changes none of these six.
- **30 December, 18:41 UTC: `pixz` also gets a larger file.** Its first piece was as fast on two cores as on eight. The reason is our file, not the tool: `pixz` cuts its input into blocks of about 16 MB and packs each on its own core, so 30 MB
  makes two. A trial on 120 MB made eight, and there it was several times further ahead. So `pixz` is timed once more on the first 120 MB of the same source, as typed, 30 runs. That stands beside its result on the 30 MB file and is not in the headline, which
  counts what was chosen before. The other packers cut much smaller blocks, under 1 MB, and gain from every core on the 30 MB file.
- **30 December, 18:46 UTC: `sd` is also timed editing a file in place.** Reading standard input it took 6.6 times as long as `sed`, because there it writes each line by itself. In a trial on a named file, which `sd` changes in place unless told otherwise, it was about
  level with `sed -i`. So that too is timed, 30 runs, each on a fresh copy, which is not in the time. It stands beside the first result and is not in the headline.
- **30 December, 18:50 UTC: `uutils`' main build is also timed.** It asks for a newer C library than Ubuntu 24.04 has. In a trial with the one of Ubuntu 26.04 it was clearly faster than the build that runs on 24.04 in `ls`, `du` and `sort`. So the five pairs are timed once
  more, as typed, 30 runs, with that library in a folder of its own, beside the first result and not in the headline.
- **30 December, 18:51 UTC: one of our own commands was wrong.** In the small project the old `grep`, told to leave out what `rg` leaves out, was only told of `.git`, and still searched the installed packages. The check of the answers refused it: 14,571 lines against 73.
  Those runs are not counted. A `grep` told to skip `node_modules` and hidden folders is timed in their place, 30 runs, after checking that both find the same lines.
- **30 December, 18:52 UTC: `lsd` in the small project is measured again.** `ls` against itself came out 2.2% apart there, and we allow 2%. It takes 4 ms, and the runs differ by a few percent. None of that pair's runs count; the whole pair runs once more, and the refused runs are
  kept beside the counted ones. Any other pair that fails this check gets the same.
- **30 December, 19:07 UTC: the last 18 runs of `pixz` go in six pieces of three,** no longer three of six, for the same reason. It is the same 30 runs, and the pieces must agree as before.
- **30 December, 19:27 UTC: pieces of one pair repeat the same order.** The order is randomised again each round, but where the 30 runs of a pair go in pieces, every piece draws the same orders again. The second counter, an AI agent, saw it. In the six pairs that go in
  pieces, the place of a run in its round, or the run before it, moves the time by 0.07% at most, and we count a lead only from 2%. So nothing is measured again for it, and nothing in the count changes.
- **30 December, 19:40 UTC: `lsd` in the small project is left out.** Measured again as a whole, `ls` against itself came out 2.5% apart, the other way this time. `ls` ends in 4 ms there and its median time moves by about 5% between two
  sets of 30 runs, so passing 2% would be luck. Measuring until it passes would be choosing. So the pair is not counted and the page says so. Both sets are in `data/refused-*`; they agree on the tool itself, 6.0 times as long as `ls` both times.
- **30 December, 20:00 UTC: every run is in.** `check.py` finds nothing wrong in 39 pairs, and the second count differs by 0.17% at most. Each line to quote for `sd`, `pixz`, `uutils` and `bat` now carries its other side in the same line, because a line
  is copied alone.

**30 December 2026, 20:11 UTC, after the count.** An AI agent that did not know our view computed the numbers again from the raw lines with code of its own (all 203 ratios agree) and named what to mend. What needs new runs is written
here **before** they run:

- **The newest release of each old command was promised above and never timed,** and this list did not say so. It is now: `grep`, `find`, `ls`, `du`, `cat`, `cut`, `sort`, `wc`, `sha256sum`, `sed`, `gzip`, `xz` and `jq`, each the newest stable release of
  30 December 2026, built by `newest.sh` with its maker's own settings (`bzip2` in Ubuntu is already the newest). Against each, the same new tool as before: as typed, and with the same files and one core, 30 runs. Newer `xz` uses many cores by itself, so we
  expect `pixz`'s lead as typed to shrink or go. For the others we expect little change. The page shows both sets, and says in its first sentence which one the count is about.
- **The language setting.** All runs had `C.UTF-8`. `sort` and `grep` depend on it, and uutils `sort` leads by 4% only. So both are also timed with plain `C`.
- **What our search missed.** `list.py` reads the one-line description of every package of Ubuntu 24.04. It wants a command's name and a word such as "alternative", "parallel" or "fast". `bfs` calls itself a "breadth-first version of find", and "version" was not among our words. `busybox` and `isal` (which has `igzip`) name no command there. The list stays as it was closed; the page names one of them and says what it searched.
- **How the self check ran:** on one core only. In the small project `eza` and uutils `ls` stand beside the same `ls` of 4 ms that `lsd` was left out for; there they passed (0.4% and 0.3% off), but those runs spread by about 5%, so a small difference there means little.
- **What the runs of 20:11 UTC and after said.** As typed, 10 of 21 are ahead of the newest old commands, not 11; at the same work 6, not 7. Out go uutils `sort` (as typed, now level with the newest `sort`) and `pigz` (at the same work, now level with the newest `gzip`). Our guess on `pixz` held: on the 120 MB file its lead falls from
  4.5 times to 1.3, as the newest `xz` uses many cores by itself. Our guess that little would change for the others did not hold: the newest `cut`, `wc`, `gzip` and `xz` are faster than Ubuntu's, so `choose` falls further behind and uutils `wc`, `pigz` and `pixz` lead by less; the newest `sort` is slower on one core, so uutils `sort`'s lead there grows from 1.08 to 1.26 times; the newest `jq` is slower (445 ms against 352), so `gojq` falls behind by less.
- **With plain `C`** the old `sort` is faster than uutils' (79 ms against 90), the other way round than with `C.UTF-8`. Its line to quote now says so. For `rg` the language changes nothing.
- **The page's first sentence now gives both counts,** the one against Ubuntu's commands and the one against the newest.

**30 December 2026, 21:34 UTC. A second reviewer,** also an AI agent we started, which saw only the page and these files, computed 362 values again with code of its own. All agreed. What it found wrong is mended or said here:

- **Runs that are not here.** The first tenth's are in `data/first-tenth.jsonl.xz`. The few pieces measured between 17:14 and 17:25 UTC, before the set began again, were overwritten and are lost. Not kept either: the small trial on a virtual machine and the try with two runs each, both before the first counted run. Pieces that were cut off gave us nothing to keep.
- **What two of our own choices do to the count.** With `sd` on a named file, which is how it works by default, and uutils' main build, 13 are faster as typed and 8 slower, not 11 and 9. With the first rule for "ahead" (above 1.0, not 1.02) the count against the newest old commands would be 11 and 7, not 10 and 6. That rule was
  changed at 18:21 UTC, before those runs.
- **More threads than cores.** The machine showed its 16 threads to every tool and let it use 8. `pigz`, `lbzip2`, `pbzip2` and `pixz` start one for each they see, so they ran 18 to 20 as typed. That may cost them a little.
- **The old command told to skip the same files** was promised for every pair where it can, and done for `rg` alone, on the large project and the small.
- **Files left out, where nothing can be left out.** Where the same command runs with and without "the same files", the page now shows exactly 1. It showed chance before, 1.01 at most. Under "more cores" some chance is left for tools that use one: 1.02 at most.
- **31 December, 02:20 UTC: a third AI reviewer read the new wording against the code and the data.** Every count, median and range agreed. It named eight wrong sentences, all mended: a tool's option for one thread still leaves it a thread or two of its own, so the page says "one worker thread"; the last part of the lead is "same work, one core", as it holds the cost of starting many threads there, and the count with one worker thread stands beside it (8 faster, 10 slower); `pixz` against the newest `xz` on one core is told of the 30 MB file, before the 120 MB one; the rule for the list names its 12 commands; the shuffled orders repeat in pieces; the two parts worked out by two paths differ by at most 15%; `uutils`' "main" build is its glibc build, run with Ubuntu 26.04's C library, and the other its musl build. The newest release of an old command is now named in a quoted line when it moves the lead by a tenth, not a quarter.
- **31 December, 05:42 UTC: three sentences on split and cut-off pieces are shorter.** They told how the machines were shared out over the day. They are in the entry of 30 December, 17:43 UTC, and under "Runs that are not here". No rule, run or number changed.

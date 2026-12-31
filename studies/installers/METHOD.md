# Method: which package manager is fastest?

**The wording was changed on 31 December** to the usual technical terms (CPU cores, package manager, median, flaky and the like). No rule, number or date changed with it. The page says "cold install" for "first time" here, "CI install" for "CI run", "warm install" for "again" and "add a package" and "add another" for "one more".

Written 28 December 2026, before the first counted run. Changes after that are listed at the end, each with its date and reason.

**The question.** A JavaScript project is installed by npm, pnpm, Yarn or Bun. On real projects, not chosen ones, which is fastest, in the four
moments people meet, and which projects does each fail?

**Who asks.** Runtime, a cloud company. We work on making installs faster on our own cloud. Nothing of ours is among the four, and none of them paid us.

## The projects

100, picked at random by `draw.py`.

1. **The population:** every public GitHub repository written mostly in TypeScript or JavaScript, with 1,000 stars or more, changed since 28 September 2026,
   neither archived nor a fork.
2. **The order:** by `sha256("Which installer is fastest? 28 December 2026 " + name)`. Fixed before we saw the list.
3. **The rule:** go down the list and keep a project if its top folder has a `package.json` that asks for at least one package, and a lockfile of any of
   the four. Stop at 100. All that were looked at are listed with the reason, and the exact commit.

No project is swapped for another because a package manager fails on it. That it fails is a result.

## The package managers

The newest stable release of each on 28 December 2026: npm 12.2.3, pnpm 12.31.0, Yarn 4.19.0, Bun 1.5.0. The first three run on Node.js 26.15.1, the newest
long-term release. Each runs with its own defaults, except:

- **`node_modules` for all.** Yarn's own default is a different layout, which many tools cannot read. It is set to write `node_modules` like the others.
- **No install scripts.** They run strangers' programs whose time is not the package manager's. All four are told to skip them.
- **`CI=1`** is set for all, so none draws moving progress bars.

## Whose lockfile

A lockfile is written by one package manager, and the others read it by translation or not at all. A test on the project's own lockfile favours whoever wrote it. So:

- **We remove every lockfile.** Each package manager works out the versions from the same `package.json`, against the same copy of the registry, and writes its
  own. The later cases use the one it wrote itself.
- **We remove the pin.** Many projects name the one package manager they allow (`packageManager`, `devEngines`, and the package manager's entry in `engines`). With it, the
  other three refuse. Only that is removed, and for each project we list what it was.
- Pictures, films and other files over 1 MB that no package manager reads are left out of our copies. One project holds 6 GB of them.
- All else stays as its authors left it, also what suits one package manager more. A project written for pnpm's own features may then fail in npm. That
  is **not** npm's fault, and the page says so: such projects stand apart, as *written for another package manager*.

## The four cases

| Case | On the machine before | Command |
|---|---|---|
| **First time** | Nothing: no lockfile, no cache | install |
| **CI run** | The lockfile, no cache | install exactly what the lockfile says |
| **Again** | The lockfile, everything downloaded, `node_modules` removed | the same |
| **One more** | Everything installed | add one small package that needs no other, not downloaded before |

Three runs of each. *(Changed: two for "another package added", see 11.)* The order of the package managers is randomised again for each project.

## What is measured

- **Time:** from the start of the command to its end.
- **CPU time,** of the command and all it starts.
- **Memory:** the most held by its largest process.
- **Network:** bytes in and out.
- **Disk:** what is added on the disk, counting a file that is linked twice once: the project alone, and with the package manager's cache.
- **Does it work as its authors left it?** Each project is first tried once with nothing changed, by the package manager whose lockfile it keeps. If that works and
  the same package manager fails after we took the lockfile away, the cause is ours or the age of the project, and it is listed as such.
- **Did it work?** Three answers. *Installed*: it ended without an error and every package that the project's own files ask for can be found. Which
  folders belong to the project is read the way its authors' own package manager reads it. *Only part*: it said it
  was done, but some cannot be found. *Failed*: it ended with an error, twice.

## The machine and the network

- A virtual machine at Runtime: 16 vCPUs (AMD EPYC), 32 GB, a local disk with ext4 *(changed: on a RAM disk, see 8)*, Ubuntu 24.04. **Four vCPUs for each package manager**, as on a common CI
  runner. Up to three projects are installed at once, each on vCPUs of its own. *(Changed: one at a time, see 9.)*
- **The registry is a copy.** A mirror on the same machine holds every file asked for, fetched once from npm's registry, then never again. It answers under the registry's
  own names over HTTPS and HTTP/2, so no package manager knows. All four see the same registry, stopped at the same moment.
- **The network is set:** 1 gigabit a second, 10 ms there and back. GitHub and SheetJS's download site, which seven
  projects ask for a package from, are reached through the mirror as they are, and no speed is compared on those projects. Nothing else can be reached.
- The check for known weaknesses that npm makes after an install is answered by the mirror with "none".
- Each package manager runs as an ordinary user in a sandbox without any secret.
- Before each run, everything waiting to be written goes to the disk. Files stay in the machine's memory, as on a machine in use.

## How it is counted

- Speed is compared only on projects that all four installed whole. The rest are in the table of failures.
- For each project, package manager and case: the median of three runs.
- **The headline** is how many projects each package manager was fastest on. Within 5% of the fastest is a tie, and both get it.
- Beside it: the median time, and how many times faster than npm (geometric mean), with the range that holds 95% of 10,000 redraws of the projects.
- A run is thrown out only if the mirror had to go to the real registry during it, or if more than 1% of the machine's CPU time was lost to steal while it ran. It is then run again, and both are published.

## What we expect, and what would prove us wrong

We expect Bun to be fastest in most projects in all four cases, and npm slowest. If either is not so in any case, that is the finding, and the page leads with it.

**We also check ourselves:**

- Ten projects are run again with nothing else running on the machine. If the order changes, all are run again that way. *(Not needed after 9: nothing else ran in the whole count.)*
- Ten projects are run on a slower network (100 megabits, 40 ms), to see whether the winner depends on ours.
- Ten projects are run with the lockfile their authors committed, to see how much our choice about lockfiles matters.
- A project's newest packages can be held back by a package manager's own waiting time (Yarn and pnpm wait about a day). So a later run may choose newer versions.
  Where that made the mirror fetch something new, the run is thrown out and run again.
- Someone who has not seen our numbers counts them again from the raw file. (It was an AI agent. No person outside Runtime has reviewed the study.)

## Changes

**29 December 2026, before the first counted run** (all times here are UTC), after one uncounted pass over all 100:

1. The sandbox could not reach GitHub or SheetJS's site, so seven projects could not be installed whole. That was our fault. Both can now be reached.
2. "Which folders belong to the project" was read from npm's and pnpm's files together. It is now read as the authors' own package manager reads it.
3. Failures because a project is written for another package manager are shown apart. Counting them against npm or Yarn would be unfair.
4. Added: each project is first tried as its authors left it.

**29 December 2026, 03:41 UTC, after counting had begun.** None of these was decided by a measured time. They change only which projects count as installed:

5. "Only part" was wrong for two projects with pnpm. leon-ai/leon tells pnpm to leave its desktop part out. dotansimha/graphql-code-generator links to
   folders that exist only after a build, and we took such a link for a missing package. The check now knows both, and is run again for all.
6. Projects that keep parts of themselves in other repositories (git submodules) were fetched without those parts. They are fetched with them now, and tried and
   counted again.
7. GitHub's answers were longer than our mirror accepted for one project (markedjs/marked). Mended, and it is tried again.

**29 December 2026, 04:09 UTC. The first count was stopped after 19 projects, and all are counted again from the start.**

8. The installs wrote so much to the drive (242 GB in 25 minutes) that the drive could have disturbed the runs. They now run on an ext4 disk
   held in the machine's memory, 13 GB large, made empty at the start. This takes the drive's speed out of the comparison. The 19 projects already counted on the real
   drive are kept in `data/stopped-run-on-a-drive.jsonl`, to show how much that changes.
9. One project is installed at a time, not three. This also removes the check "ten projects alone".
10. A package manager that failed on a project in the first pass is not timed on it. Projects that all four can install are counted first.

**29 December 2026.** Written after seeing times. Each says what it changes:

11. 06:15 UTC, after the first 42 projects: "one package added" is shown as two numbers for every package manager, the first addition and the later two, never as one median of
    three. The three runs add three different packages one after the other, so they are not repeats of one run. On the 50 projects of the comparison, pnpm's first
    addition downloaded up to 98 MB (median 9 MB), its later ones about 0.01 MB. Our order of the cases may play a part: the addition follows an install from the lockfile
    with a cache that was empty before it. *(This point first said 1 to 47 MB, from fewer projects. Corrected at 08:20 UTC.)*

The next ones follow a recount of the raw lines at 08:17 UTC by an AI agent that had not seen our numbers or our way of counting. It found the same
order and, once point 12 was settled, the same numbers.

12. In the first pass, Yarn once refused the lockfile it had just written for imba/imba and margelo/react-native-vision-camera, and we counted both as failed. In all three
    counted runs of each it accepted it. The counted runs now decide. Yarn: 69 projects, not 67. All four: 51, not 50.
13. Not said before: a package manager is stopped after five minutes. That happened once, to Yarn on WordPress/gutenberg.
14. The rule "thrown out if more than 1% of CPU time was lost to steal" cannot work for the shortest runs: the machine reports that time in steps of 10 ms. Such
    runs are kept, and `count.py` says how many there are and what changes without them.
15. remorses/playwriter keeps parts in another repository. We fetched them again, with parts of parts. All four still fail, at a folder that is in none of what we fetched,
    while its authors' own lockfile works. It stays among the failures, listed as caused by our taking the lockfile away.
16. Added as a check: every pair of package managers is also compared on all projects that both could install. That is far more than the 51, among which are few projects of many
    folders (6 of 51, against 43 of all 100).
17. Added as a check: on ten projects, whether every file is back at the moment "again" ends, and whether anything works on after it.
18. 08:55 UTC, from the mirror's own log, read after the count: in a CI run, pnpm asks for the public record of every package in the lockfile, before it downloads any. Our
    first pass had not brought all of those into the mirror, so in most projects the first of pnpm's three CI runs waited for the real registry. By the rule above these
    runs are thrown out and run again. `went_out.py` finds them; the thrown-out runs stay in the data. This can only have made pnpm look slower than it is.
    *Done, 10:57 UTC: 150 runs thrown out, 148 of them pnpm's; 147 replaced, and for three the other two runs are used. pnpm's median CI time went
    from 1.21 to 1.23 seconds, so waiting for the real registry had not made it look slower after all.*
19. Added, to find out why pnpm downloads more than the lockfile needs: ten projects with pnpm's setting `trustLockfile` on, which leaves out its check of the lockfile. It explains part of the
    extra time and download, not all of it. This is not one of the compared numbers; pnpm is compared as it comes.

**30 December 2026, 05:30 UTC.** Written after seeing times and counts. No total changes by any of these:

20. "Written for another package manager" was given too easily. A package missing in a project's top folder has another cause than the way inner folders are joined. One reason changes:
    mihomo-party-org/clash-party with npm, which names a folder by a Windows path. Read by hand, the other 18 of the 19 "only part" answers are right.
21. Added from the same recorded runs: **can a project move?** Of the projects kept with one package manager, how many does each of the four install once the lockfile is gone. The idea came after
    the count, so it was not among what we expected beforehand. Projects with one folder are shown by themselves, because many folders are joined in a way that belongs to one package manager.
22. The slower network now has the ten projects promised above. The first five ran on 29 December, the other five on 30 December, on the same machine and the same stopped copy of the registry.
23. Every sentence meant to be quoted names its network, with the slower one beside it. On the slower one the lead is much smaller, and a sentence without it would mislead.

**30 December 2026, 05:45 UTC.** After an AI agent, asked to find everything wrong with the study, went through the raw lines and the page. The order, the medians, the 51 and the table of moves stay as they were:

24. The page said that every package is there. What we check is that every package named in the project's own files can be found, not what those packages ask for in turn. The page now says that.
    One project of the 51 shows why it matters: on injaneity/pi-computer-use Yarn put 7 packages on the disk and the others 126. The page names it.
25. Speed on the seven projects that also fetch from GitHub or SheetJS was still compared in "two at a time" and in the long table, against our own rule. It is left out now: pnpm and Bun meet
    on 86 projects, not 89, Yarn and Bun on 65, not 67. Bun was faster on every one before and after. None of the seven is among the 51.
26. Two of Bun's failures were called "written for another package manager". Bun names a folder that is really missing there, so they move to "refers to something that is missing": 0 and 4, not 2 and 2.
27. On the page now, only in this file before: Yarn uses node_modules and not its own default layout; which moments have three runs, two or one; the package manager's pin was taken out of 46 projects; pnpm's
    first addition downloads about 9 MB, maybe because of our order; the run on a real drive had three projects at once; and vercel-labs/json-render with Yarn has no time, because after its
    first pass our 13 GB disk was too small for it, three times.
28. The authors' lockfile helped npm and Bun, not pnpm and Yarn: eight of those ten projects have npm's lockfile alone, and the two downloaded as much as without it. The page says so.
29. "Again" also removes Yarn's own note of what it installed (`.yarn/install-state.gz`), which stands outside `node_modules`. raycast/extensions was left out of the draw because it could not be
    downloaded within four minutes, a limit this method had not named.

**30 December 2026, 06:30 UTC.** The slower network's other five projects are in:

30. All 240 new runs worked. Three of them, each Yarn's first, had to wait for the real registry and are thrown out by point 18; the other two runs of each are used (`data/slow-network-went-out.jsonl`).
    With ten projects Bun is fastest or tied on 8 the first time, pnpm on 5, and the medians are 7.7 and 8.1 seconds. With five it had been 4 of 5, and 4.8 and 5.0.

**30 December 2026, 15:32 UTC.** The one command, tried on a new and empty Ubuntu 24.04 machine (16 vCPUs, 88 GB free) with the first project in the random order kept with npm, with pnpm and with Yarn that all
four can install. No number on the page changes:

31. It stopped twice, and both are mended. Node.js needs a system library (`libatomic1`) that a bare Ubuntu lacks and our own machine had; and the last step, the counting, could not count so few projects.
    `count.py` gives the same `results.json` as before from the 100, byte for byte, and now counts any one project by itself.
32. On that other machine the package managers came in the same order on all three projects. First run of the first time, in seconds, with the page's middle of three in brackets:

    | | Bun | pnpm | Yarn | npm |
    |---|---|---|---|---|
    | cyntler/hamburger-react | 0.61 (0.63) | 0.80 (0.87) | 4.0 (4.3) | 5.1 (5.6) |
    | colbyfayock/next-wordpress-starter | 1.6 (1.6) | 2.0 (2.2) | 7.5 (8.3) | 8.5 (8.7) |
    | mantou132/Spotify-Lyrics | 0.99 (1.0) | 1.7 (1.8) | 10.7 (10.1) | 14.6 (15.7) |

    The whole nine hours were not run again. After both were mended, the one command ran to its end by itself on a second empty machine, with the first of the three.

**30 December 2026, evening, after the page was out:**

33. The page did not keep rule 3 to the end. It showed the projects written for another package manager apart, but the number beside each package manager still counted them against it, and the list of all projects called them "failed". Now the
    number is out of the projects not written for another package manager: npm 55 of 75, pnpm 91 of 99, Yarn 69 of 79, Bun 96 of 100, and the list says "for another package manager". The page also says that npm stops on purpose where two
    packages want different versions of a third: in all 15 such projects its own message names an option to go on, `--legacy-peer-deps`, and we did not use it. No run, time or winner changes. The makers were not asked.

**30 December 2026, 20:09 UTC.** Two AI agents that did not know our view read the page, this method and the raw lines. What needs new runs is written here **before** they run:

34. **"No cache" was not true for Yarn on three projects.** SBoudrias/Inquirer.js, drl990114/MarkFlowy and graphile/worker tell Yarn to keep its cache inside the project (`enableGlobalCache: false`), and we cleared only the one in the
    home folder. So their second and third "first time" and their CI runs found packages there. All three are run again with Yarn, all moments, with that folder cleared too; the old runs are thrown out and kept. None is among the 51.
    *21:37 UTC: done for all three, and the fault was real. In CI runs Yarn had downloaded nothing; now it downloads 54 to 445 MB, and its median time goes from 3.4 to 13.7 seconds, 17.7 to 58.0 and 5.8 to 12.7. These runs are a day later than the
    other package managers' on the same projects. "Again", which this fault did not touch, came out 10% slower than the day before on two of them and 35% faster on the third, so read these three projects with that in mind. drl990114/MarkFlowy is run
    once more after the slower network: until 21:21:44 UTC another job of ours was fetching files on the same machine, and CPU steal was higher than usual. The later set is used, whatever it says. Its numbers are in change 50.*
35. **npm's option, measured.** On each of the 15 projects where npm stopped at two packages that want different versions of a third, it is run again with `--legacy-peer-deps`, the option its own message names. We count how many it then installs.
    This is shown beside the main count, not in it: everyone else runs with their own defaults.
36. **The slower network on all 51,** not ten. The other 41 run in the same way on the same machine and the same stopped copy of the registry: 100 megabits, 40 ms, three runs. Whatever comes out replaces the ten on the page, also in its first sentence.
    **What we expect:** Bun and pnpm about even the first time, as with ten, each fastest or tied on about half or more.
37. **Disturbed runs are now repeated at once.** Of the first 12 new runs, from 20:09 UTC, 8 lost more than 1% of their CPU time to steal, and Yarn needed half as long again as before. The rule above throws such runs out, but only a reader of the
    raw lines would have seen it. Now `bench.py` looks after each timed run, keeps a disturbed one apart (`"kind": "disturbed"`) and runs it again when it is quieter. The first project's new runs are thrown out whole (`data/stopped-cpu-steal.jsonl`). In the count of 29 December one
    of 3,244 such runs was disturbed: a CI run of Bun on graphile/worker, which is not among the 51 and so in no comparison.
    *Added on 31 December:* on the slower network 58 runs were kept apart this way and repeated and one in the check of change 42. All are in the raw files.
38. **Exceptions from "each on its defaults" that this method had not named.** Beside the three settings above, Yarn ran with its usage reports off (`YARN_ENABLE_TELEMETRY=0`) and was told not to start another Yarn a project brings along (`YARN_IGNORE_PATH=1`),
    as the study is about the newest release. All four were told which certificate our copy of the registry has. The order of the four was randomised once for each project, not for each run.
39. **Change 33 is taken back.** Its four numbers had four different bases, and which project counted depended on what came out. The page now gives each package manager's number out of the same 100, and beside it one that is the same for all: the projects with
    one folder. *(This point first named another set, the projects that need no feature of only one package manager. That one depends on which package managers failed, so the page does not use it. It stands in `data/results.json`: `free_of_others_features`.)*
40. **What we cannot prove.** That this method was written before the runs is shown only by our own history, which nobody outside could see until this repository opened. From now on it is open.

**31 December 2026, 01:01 UTC.** Another AI agent that did not know our view counted the raw lines again with a program of its own and tried to break the page. Its medians and its numbers of installed projects are ours. What it found:

41. **npm's option was tried on one command of three.** Change 35 gave `--legacy-peer-deps` to the first install only, and counted that alone: 11 of 15. But "installed" in the main count also asks that npm accepts the lockfile it has just written, and there, without the
    switch, npm refused 10 of the 11. The fault was ours: someone who chooses the option sets it for the project, so for every command. All 15 are run again with it set that way, and counted by the main count's own rule. The first try is kept in
    `data/npm-legacy-first-install-only.jsonl`. **Result, 31 December, 03:07 UTC: 11 of 15 again, now under the main count's own rule.** The four others fail for other reasons: two use `workspace:`, one fetches a package from a plain address, and one leaves out packages of its own folders. The count
    refuses this check while any of the 15 is missing.
42. **"Again" removed one file too many for Yarn.** With `node_modules` we also removed `.yarn/install-state.gz`, Yarn's own note of what it had installed. Someone who deletes `node_modules` keeps it. Yarn's "again" is timed with and without that file, in turn, three times each on
    all 51 projects. **If keeping it makes Yarn faster by 5% or more, the page's Yarn numbers for "again" become the ones with the file.** Either way the page says what came out.
43. **Two of pnpm's failures had the wrong name.** KunAgent/Kun and Mentra-Community/MentraOS ask for a folder of their own by its plain name and version. npm and Bun link that folder; pnpm does so only when asked with `workspace:`, and looked for it in the public registry. They were listed as projects that refer
    to something missing. They now count as written for another package manager: pnpm has 3 of those and 3 of the others, not 1 and 5. The 91 does not change.
44. **Said on the page now, and not before:** 4 of the 9 projects kept with Yarn use Yarn 1, while we ran Yarn 4; the refusals of code from outside npm and of packages a few days old are safety defaults; 3 of the 4 pnpm projects that pnpm did not install worked with their authors' lockfile; both counts of every
    pair; the CI run on the slower network, and Yarn's on a real drive; the 33 projects skipped in the random order; why "One more" has 50 projects.
45. **`run.sh` left a step out.** It counted without looking for runs that had waited for the real registry. Now it finds them, runs them again and counts as we did. On a new and empty machine three runs again were not enough: in each CI run pnpm asks for the records of slightly other packages, so the first ones still met some the mirror did
    not hold (114, 19 and 8, then 5, 1 and 1). So `run.sh` runs them nine times, and the first that found everything are counted, whatever they say. The checks are two scripts of their own.
46. **31 December, 02:25 UTC: a fourth AI reviewer read the new wording against the code and the data.** The speeds, medians and counts it compared agreed. What it found in the words is mended: each line to quote now says that Yarn ran with `nodeLinker: node-modules`, that install scripts were off and which projects the 100 were picked from; the SSD run had three projects at once and the RAM disk one, so the page no longer lays the whole difference on the disk; default checks that a setting can change, and not a fault, stopped all 6 of npm's failures on projects that use npm, and 4 of Yarn's 6; "installed" is told as what `bench.py` looks at; one reason was named after only one of its four kinds; and the Markdown copy now has the counts and sentences that stood beside drawings.
47. **31 December, 02:35 UTC: the live page's words were changed, not its numbers.** The page first published used our own words ("installer", "drawn by lot", "the first time"). It now uses the usual ones (package manager, picked at random, cold install). Every one of its 16,428 figures and every tag is the same and in the same order, which a script checked. The corrections of this list (from the fair count to the slower network) are not in it yet: they come with the corrected page.
48. **31 December, 03:28 UTC, with 21 of 51 projects of change 42 run: how Yarn's gain is used has changed.** Change 42 would have put the new seconds on the page. But the machine was slower on that day: Yarn's warm install without the file took 1.24 times as long as in the main run on the same 16 projects, with more CPU steal.
    New seconds for Yarn beside old ones for the other three would count that day against Yarn alone. The two ways were timed in turn, so their ratio is fair. **If the file makes Yarn 5% faster or more, Yarn's warm install times of the main run are divided by that ratio,** one ratio for all projects. The page says so, and the data keep the times
    as measured. The checks on an SSD and on the slower network ran without the file and are compared without it. The first 16 projects gave 1.11 when this was written.
49. **31 December, 03:50 UTC: what the last runs said (changes 34, 36, 41, 42 and 48).** Yarn with the project's own cache cleared too: the median cold install went from 9.8 to 16.8 s on SBoudrias/Inquirer.js, from 65.5 to 83.1 s on drl990114/MarkFlowy and from 21.2 to 22.7 s on graphile/worker; none of the three is among the 51. The slower network on all 51:
    a cold install took 8.2 s with pnpm, 8.3 s with Bun, 15.1 s with Yarn and 21.9 s with npm (medians), and Bun was fastest or tied on 43, pnpm on 37. npm with `--legacy-peer-deps`: 11 of 15. **Yarn's warm install is 1.09 times as fast with its state file as without it,** so the page's times are divided by 1.09: 2.7 s becomes 2.5 s.
    All 51 projects were tried with that file and 50 gave times. On imba/imba Yarn refused the lockfile it had just written, as once before (change 12), and we did not run it again until it passed. Without the file Yarn took 1.21 times as long on that day as in the main run, which is why the ratio is used and not the seconds. Bun leads as before.
50. **31 December, 04:35 UTC: a fifth AI reviewer counted again with its own code,** from these files alone, just before they were opened. It had read `count.py` before, and did not check how the package managers behave or whether the raw runs are genuine. Winners, medians and install counts agreed. It found these faults of ours, all now mended on the page:
    - **The slower network was compared with the fast one, though the machine itself was slower on 41 of the 51 projects.** Their warm installs, which download almost nothing, took 1.14 to 1.22 times as long as in the main run, by package manager, at the median of the projects; for the first ten it was 0.95 to 1.03. The CPU time of their cold installs rose more, to 1.30 to 1.52 times. We had seen the same with Yarn (change 48) and not
      thought of it here. The four ran in turn, so their order holds. The page no longer sets the times of the two networks side by side.
    - **15 runs on the slower network were thrown out because they waited for the real registry,** 11 cold installs of Yarn and 4 CI installs of pnpm, not only the 3 that change 30 names. Against the rule above they were not run again. 13 medians there rest on two runs and one on a single run. With the 15 put back,
      Yarn's cold median would be 15.4 seconds and not 15.1, and who is fastest or tied stays the same.
    - **Two figures were rounded twice.** Bun's CI install is 8.0 times as fast as npm's, not 8.1; on the SSD its cold install is 8.5 times as fast, not 8.4. Some ends of ranges moved by 0.1.
    - **Change 34 kept old numbers for drl990114/MarkFlowy.** In the later set, which is the one used, its CI install takes 58.8 seconds and not 58.0, and its warm install is 23% slower than in the main run, not 10%.
    - **Three sentences said too much:** that npm "would have" 66 projects with its flag, tried only where it had stopped; that Yarn's gain is in every one of its warm times; and that only a setting stood between npm and all six projects it did not install.
    - **Then it looked at our corrections and found that we had reworded dated entries of this list without saying so.** They are as they were again. Where one was wrong it is corrected.
51. **31 December, 05:42 UTC: the sentences on CPU steal are shorter, and no longer describe the servers under our machines.** They are in "How it is counted" and in changes 8, 14, 34, 37, 48 and 50. Two of them gave shares of CPU time, one of which was wrong and had been corrected an hour before; they now give none. No rule, run, count or result
    changed. What was lost to steal in each run stands beside it in the data as `steal`, in hundredths of a second over all CPUs, also for every run thrown out.

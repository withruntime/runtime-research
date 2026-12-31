# Runtime Research

Tests we run ourselves and publish whole: the question, the method, the code, every single run, and what went wrong. By Runtime, a cloud company. None of the tools tested is ours, and nobody paid us.

| Study | The question |
|---|---|
| [package managers](studies/installers) | Which package manager is fastest: npm, pnpm, Yarn or Bun? 100 open source projects, picked at random |
| [new-tools](studies/new-tools) | Are the new command-line tools really faster? 21 of them, each doing the same work as the old command |

## How we work

1. **The method is written before the first counted run.** Every later change is listed in it, with the hour and the reason. The proof of the order was our own private history until this repository opened; from now on it is this one.
2. **Every counted run is here,** and those that failed or were thrown out, with the reason. Where some are missing, the method says which and why.
3. **We check ourselves first.** Where leads are small, as between command-line tools, a command timed against itself must come out equal. A second count, written without seeing the first, must agree. Then reviewers who do not know our view try to break the study. So far these counters and reviewers are AI agents that we start; no person outside Runtime has reviewed a study yet. You could be the first.
4. **What speaks against a finding stands beside it,** in the same line when that line may be copied alone.
5. **Leads smaller than our own error are not claimed.**

## Found a mistake?

Open an issue. If you are right, we correct the page and this repository in the open: what was wrong, since when, and what it changes. That holds for the makers of the tools too: if we ran yours in a way that is unfair to it, say how it should be run, and we run it again.

## Licence

Code: [MIT](LICENSE). Numbers, text and pictures: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Name "Runtime Research" and link to the study.

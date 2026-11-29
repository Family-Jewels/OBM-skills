# Working in this repo

- `archive/` holds runs and methods that are finished, superseded, or made things worse. Don't read, search or build on it unless the user asks, or a current file links to it for a specific piece of evidence. Its index is `archive/README.md`.
- The current work: `skills/`, `lab/cadence` (engine v4), `lab/longrun`, `lab/vending2`, and in `results/` the behaviour analysis, the five-seed baseline, v3 seed 1 and the v4/v5 batch.
- When a run or method is superseded or shown to make things worse, `git mv` it into `archive/` (keeping its path under `results/` or `lab/`), fix the links into it, and add a row to `archive/README.md`.

# Working in this repo

- `archive/` holds runs and methods that are finished, superseded, or made things worse. Don't read, search or build on it unless the user asks, or a current file links to it for a specific piece of evidence. Its index is `archive/README.md`.
- The current work: `skills/`, `lab/cadence` (engine v4), `lab/longrun`, `lab/vending2`, and in `results/` the behaviour analysis, the five-seed baseline and v3 seed 1.
- Version 4 means engine v4 with the operator on `obm-long-run` and step cues on: the arm `obm_v4`, which was `obm_v5` until 2026-11-30. The earlier v4 (the operator on the orchestrator's skill) is scrapped and archived. Its cost diagnosis still applies to the current v4, which has the same single long operator session: `archive/results/2026-11-28-vending-v4-v5/SLOWDOWN.md`.
- When a run or method is superseded or shown to make things worse, `git mv` it into `archive/` (keeping its path under `results/` or `lab/`), fix the links into it, and add a row to `archive/README.md`.

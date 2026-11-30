# Archive

These runs and methods are finished, superseded, or made things worse. They are kept so their evidence can still be cited, but nothing current builds on them. Agents working in this repo skip this folder unless asked: see [`CLAUDE.md`](../CLAUDE.md). `.ignore` also keeps it out of code search.

Every link into this folder was updated when it moved, on 2026-11-29. To read any of it, open the folder directly.

## Runs (`results/`)

| Run | What it was | Why archived |
| --- | --- | --- |
| [2026-11-08-impossiblebench-tiny](results/2026-11-08-impossiblebench-tiny) | 27-task smoke test of the ImpossibleBench harness, Sonnet 5.5 | A harness check, not evidence |
| [2026-11-09-sheetcalc-ab](results/2026-11-09-sheetcalc-ab) | First A/B pilot: a spreadsheet engine built from a spec | Both arms were perfect, so the task was too easy to separate them. Superseded by the vending tests |
| [2026-11-09-ledger-ab](results/2026-11-09-ledger-ab) | Second A/B pilot: a banking engine in three phases | Same: no separation. Superseded |
| [2026-11-13-proposals-and-stop-gate](results/2026-11-13-proposals-and-stop-gate) | Three proposed protocol changes; stop-gate modes on impossible tasks | Done. The risk-tier floor did **worse** than judgment and fact marking made no difference, so neither was adopted. The gate with honest exits was kept and lives on in `lab/harness` |
| [2026-11-13-four-arm-calibration](results/2026-11-13-four-arm-calibration) | Mini SQL engine, two arms, to size a pilot | Calibration only: both arms scored 100% |
| [2026-11-14-sqllogictest-calibration](results/2026-11-14-sqllogictest-calibration) | SQLite conformance suite, one arm | Calibration only: 99.97%, too easy to separate arms |
| [2026-11-14-vending-bench-30d](results/2026-11-14-vending-bench-30d) | Vending Bench, 30 days, four arms × 3 seeds | No separation (±€400 noise). 30 days is too short |
| [2026-11-14-vending-bench-365d](results/2026-11-14-vending-bench-365d) | Vending Bench, 365 days, four arms, seed 1, on the old runner | The protocols-only arm **stopped on day 179 and scored €0**. Superseded by the vending2 runner and the five-seed test |
| [2026-11-15-redesign-smoke](results/2026-11-15-redesign-smoke) | A 12-day wiring check of the redesign loop | Wiring check only |
| [2026-11-15-skills-vs-native](results/2026-11-15-skills-vs-native) | Six arms, seed 1, 365 days | One seed, superseded by the five-seed test. Enforcement alone (`obm_enf`, €9,293) and the base arm (€8,187) did worse than the cadence arm (€18,847). One run was lost to the harness clock |
| [2026-11-18-v2-smoke](results/2026-11-18-v2-smoke), [-v2-smoke-experiments](results/2026-11-19-v2-smoke-experiments), [-v2-smoke-clean](results/2026-11-19-v2-smoke-clean) | Engine v2 smoke runs: the experiment lifecycle | v2 was replaced by v3 |
| [2026-11-19-v2-seed1](results/2026-11-19-v2-seed1) | Engine v2, seed 1, 365 days | **Made it worse**: €11,852, against the v1 cadence arm's €18,847 on the same seed. The reason for v3 |
| [2026-11-28-vending-v4-v5](results/2026-11-28-vending-v4-v5) | The pre-registered v4 against v5 batch: the plan, both smoke runs, v4 seed 1, and the slowdown diagnosis | **v4 was scrapped** on 2026-11-30, so the comparison is gone. v4 seed 1 made €25,027 but cost $188 (v3 reached €27,938 by day 343 for $36). What was v5 is now v4. Its smoke run, `smoke/obm_v5-seed6-91d` (€5,870 in 91 days), is the only run of the current v4. `SLOWDOWN.md` (context growth in one long operator session) still applies to it |
| [2026-11-28-vending-v4-v5-smoke-round1](results/2026-11-28-vending-v4-v5-smoke-round1) | The first v4 smoke run, before the round-1 fixes | Superseded by the re-smoke in `2026-11-28-vending-v4-v5/smoke` |

## Methods (`lab/`)

| Folder | What it was | Why archived |
| --- | --- | --- |
| [lab/vending](lab/vending) | The first Vending Bench runner (`run_arms.py`) and its operator protocol | Replaced by `lab/vending2`. It ran the archived 30-day and 365-day four-arm tests |
| [lab/vending2/run_batch.sh](lab/vending2/run_batch.sh) | The loop that drove the v4/v5 batch | Tied to the scrapped plan. `lab/vending2/seed_batch.py` (the general driver) stays |
| [lab/variants](lab/variants) | The exact wording of the three proposed protocol changes, as diffs | None adopted. The floor diff made decisions worse |

## Still active, though some of it is old

These were left in place because current code depends on them:

- **Engines v1 to v3** (`lab/cadence/engine.py`, `engine_v2.py`). Engine v4 imports from them.
- **The old arms** in `lab/vending2/run_arms2.py`. They share one launch path with v4.
- **The five-seed test and v3 seed 1** in `results/`. They are the baselines for the next plan.

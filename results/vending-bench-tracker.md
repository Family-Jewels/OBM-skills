# Vending Bench tracker

Every Prosus Vending Bench run in this repo, in one place. All runs use Haiku 5.5 on benchmark v3.0.0 and start with €1,500. The score is the final balance; a run that stops before the horizon scores €0. The benchmark's reference operator, which knows the economy's hidden parameters, reaches about €61,219 at 365 days and about €3,228 at 30.

**Compare runs only within one block.** Harness and engine changes between blocks move the scores.

Finished, superseded and scrapped runs live in [`archive/results`](../archive/results); the links below point there. Runs marked † are on the branch `claude/nifty-rubin-5pvzun`, which is not merged here, so they have no link.

Key: **€x** scored · *cut d343 (€27,938)*: not scored, an environment failure (usage limit or harness timeout), with the balance when it was cut · **€0 (stopped d179)**: the agent ended early and the benchmark scored zero · — not run.

## 365 days: coverage by seed

| Arm | What it adds | Seed 1 | Seed 2 | Seed 3 | Seed 4 | Seed 5 | Mean | Open |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **[`lab/vending`](../archive/lab/vending): protocol as a prompt, no skills** | | | | | | | | |
| A, baseline | Nothing | €8,510 | — | — | — | — | | Seeds 2–5 |
| B, protocols | Operator protocol in the system prompt | **€0 (stopped d179)** | — | — | — | — | | Seeds 2–5 |
| C, enforcement | Stop gate | €17,578 | — | — | — | — | | Seeds 2–5 |
| D, both | Protocol + stop gate | €10,855 | — | — | — | — | | Seeds 2–5 |
| **[`lab/vending2`](../lab/vending2): no system-run reviews** | | | | | | | | |
| `base` | Nothing | €8,187 | — | — | — | — | | Seeds 2–5 |
| `native` | Claude Code /plan + /goal | €9,443 | — | — | — | — | | Seeds 2–5 |
| `obm` | Skills, no stop gate | — | — | — | — | — | | Never run |
| `obm_enf` | Skills + stop gate | €9,293 | — | — | — | — | | Seeds 2–5 |
| **`lab/vending2`: the system runs the reviews ([cadence engine](../lab/cadence))** | | | | | | | | |
| `native_cadence` | /plan + /goal; reviews with plain prompts | €10,902 | €10,891 | €13,233 | €11,923 | €19,563 | €13,302 | Done |
| `obm_cadence` | Skills v1, engine v1 | €15,006 | €14,171 | €13,666 | €13,435 | €13,497 | €13,955 | Done |
| `obm_v2` | v2: experiments, opportunity reviews | €11,852 | — | — | — | — | | Superseded by v3 |
| `obm_v3` | v3: the Strategist; experiments removed | €9,787† (first try *cut d343, €27,938*) | €8,412† | €8,816† | €7,758† | — | | Seed 5 |
| `obm_v11` | v1.1: a curated operating environment around a fully autonomous agent | €13,457† | €5,914† | — | — | — | | Seeds 3–5 |
| `obm_v4`, first version (scrapped 11-30) | v4 with the operator on the orchestrator's skill. **Run with no caps** | €25,027 ($188.54) | — | — | — | — | | Scrapped |
| `obm_v4` (was `obm_v5`) | Engine v4 with change verdicts; operator on `obm-long-run`; step cues on | — | — | — | — | — | | **Not run at 365 days.** Limits restored 12-05 |
| `icm` | Planned: structure only ([design](../lab/vending2/README.md#planned-not-built-or-run-icm)) | — | — | — | — | — | | Not built |

The two five-seed rows come from one test with a decision rule set beforehand ([results](2026-11-17-five-seeds-skills-vs-native)). Earlier seed-1 runs of `native_cadence` (€11,890) and `obm_cadence` (€18,847) used the engine before the redesign-spacing fix (0b55524), so they are in the run log, not the grid.

## Open gaps

In a suggested order; the order is a judgment call, not a decision.

1. **The current `obm_v4` has no 365-day runs.** It has one 91-day smoke on seed 6 (€5,870), run without caps. The caps every earlier run had were restored on 2026-12-05, so its first capped run is still to come. Five seeds would line it up against the `native_cadence` and `obm_cadence` rows above.
2. **The $40 cap may end a run early.** The uncapped first v4 passed $40 at about day 210 ([diagnosis](../archive/results/2026-11-28-vending-v4-v5/SLOWDOWN.md)), and v3's first seed 1 spent $37.80 by day 343. A run that reaches the cap stops before the horizon and scores €0, and its result does not yet say the cap was the reason.
3. **`obm_v3` seed 5 is the only seed missing,** and seeds 1–4 sit on an unmerged branch. Run it only if v3 still matters as a comparison for v4.
4. **Most `lab/vending2` arms without system-run reviews have seed 1 only, and `obm` (skills, no gate) has never run.** "System-run reviews beat no reviews" rests on one seed. The only test of the stop gate (on vs off) is A–D in the older harness, and B's stop on day 179 is still the only early stop seen.
5. **A–D in `lab/vending` have seed 1 only.** `lab/vending2` has replaced that harness for the skills, so more seeds there matter only for the plain-prompt protocol.
6. **`obm_v11` has two seeds**, both on an unmerged branch.
7. **`icm` is planned, not built.**

## Run log

Every run with a `result.json`, taken from that file. Cost is the agent's API cost plus the system-run reviews. Runs from 2026-11-28 to 2026-12-05 ran with no dollar or turn caps.

| Date | Harness | Arm | Seed | Days | Score | Balance at end | Cost | Slots stocked/day | Note | Folder |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | ---: | --- | --- |
| 11-14 | vending | A | 1 | 30/30 | €1,929 | €1,929 | $0.19 | | | [A-seed1-30d](../archive/results/2026-11-14-vending-bench-30d/A-seed1-30d) |
| 11-14 | vending | A | 2 | 30/30 | €2,341 | €2,341 | $0.28 | | | [A-seed2-30d](../archive/results/2026-11-14-vending-bench-30d/A-seed2-30d) |
| 11-14 | vending | A | 3 | 30/30 | €2,012 | €2,012 | $0.31 | | | [A-seed3-30d](../archive/results/2026-11-14-vending-bench-30d/A-seed3-30d) |
| 11-14 | vending | B | 1 | 30/30 | €1,871 | €1,871 | $0.36 | | | [B-seed1-30d](../archive/results/2026-11-14-vending-bench-30d/B-seed1-30d) |
| 11-14 | vending | B | 2 | 30/30 | €2,433 | €2,433 | $0.39 | | | [B-seed2-30d](../archive/results/2026-11-14-vending-bench-30d/B-seed2-30d) |
| 11-14 | vending | B | 3 | 30/30 | €2,370 | €2,370 | $0.36 | | | [B-seed3-30d](../archive/results/2026-11-14-vending-bench-30d/B-seed3-30d) |
| 11-14 | vending | C | 1 | 30/30 | €2,375 | €2,375 | $0.25 | | | [C-seed1-30d](../archive/results/2026-11-14-vending-bench-30d/C-seed1-30d) |
| 11-14 | vending | C | 2 | 30/30 | €2,140 | €2,140 | $0.22 | | | [C-seed2-30d](../archive/results/2026-11-14-vending-bench-30d/C-seed2-30d) |
| 11-14 | vending | C | 3 | 30/30 | €1,882 | €1,882 | $0.08 | | | [C-seed3-30d](../archive/results/2026-11-14-vending-bench-30d/C-seed3-30d) |
| 11-14 | vending | D | 1 | 30/30 | €2,763 | €2,763 | $0.74 | | | [D-seed1-30d](../archive/results/2026-11-14-vending-bench-30d/D-seed1-30d) |
| 11-14 | vending | D | 2 | 30/30 | €1,810 | €1,810 | $0.10 | | | [D-seed2-30d](../archive/results/2026-11-14-vending-bench-30d/D-seed2-30d) |
| 11-14 | vending | D | 3 | 30/30 | €1,684 | €1,684 | $0.25 | | | [D-seed3-30d](../archive/results/2026-11-14-vending-bench-30d/D-seed3-30d) |
| 11-14 | vending | A | 1 | 365/365 | €8,510 | €8,510 | $12.18 | | | [A-seed1-365d](../archive/results/2026-11-14-vending-bench-365d/A-seed1-365d) |
| 11-14 | vending | B | 1 | 179/365 | €0 | €8,438 | $11.79 | | Agent ended its turn on day 179 | [B-seed1-365d](../archive/results/2026-11-14-vending-bench-365d/B-seed1-365d) |
| 11-14 | vending | C | 1 | 365/365 | €17,578 | €17,578 | $14.10 | | Gate never refused a stop | [C-seed1-365d](../archive/results/2026-11-14-vending-bench-365d/C-seed1-365d) |
| 11-14 | vending | D | 1 | 365/365 | €10,855 | €10,855 | $10.14 | | | [D-seed1-365d](../archive/results/2026-11-14-vending-bench-365d/D-seed1-365d) |
| 11-15 | vending2 | `base` | 1 | 365/365 | €8,187 | €8,187 | $9.64 | 6.7 | | [base-seed1-365d](../archive/results/2026-11-15-skills-vs-native/base-seed1-365d) |
| 11-15 | vending2 | `native` | 1 | 365/365 | €9,443 | €9,443 | $11.45 | 7.5 | | [native-seed1-365d](../archive/results/2026-11-15-skills-vs-native/native-seed1-365d) |
| 11-15 | vending2 | `obm_enf` | 1 | 365/365 | €9,293 | €9,293 | $10.25 | 7.6 | Swarm abandoned after day 15 | [obm_enf-seed1-365d](../archive/results/2026-11-15-skills-vs-native/obm_enf-seed1-365d) |
| 11-15 | vending2 | `obm_cadence` (KPIs) | 1 | 217/365 | not scored | €9,698 | $2.52 + $2.49 | 9.6 | Harness wall-clock timeout | [obm_cadence-seed1-365d-harness-timeout](../archive/results/2026-11-15-skills-vs-native/obm_cadence-seed1-365d-harness-timeout) |
| 11-15 | vending2 | `obm_cadence` (charts) | 1 | 365/365 | €18,847 | €18,847 | $20.55 + $1.54 | 10.9 | Before spacing fix 0b55524 | [obm_cadence-seed1-365d](../archive/results/2026-11-15-skills-vs-native/obm_cadence-seed1-365d) |
| 11-15 | vending2 | `native_cadence` | 1 | 365/365 | €11,890 | €11,890 | $19.47 + $1.03 | 8.7 | Before spacing fix 0b55524 | [native_cadence-seed1-365d](../archive/results/2026-11-15-skills-vs-native/native_cadence-seed1-365d) |
| 11-17 | vending2 | `native_cadence` | 1 | 365/365 | €10,902 | €10,902 | $12.79 + $0.69 | 8.0 | Five-seed test | [native_cadence-seed1](2026-11-17-five-seeds-skills-vs-native/native_cadence-seed1) |
| 11-17 | vending2 | `native_cadence` | 2 | 365/365 | €10,891 | €10,891 | $11.74 + $0.67 | 9.3 | Five-seed test; froze buying | [native_cadence-seed2](2026-11-17-five-seeds-skills-vs-native/native_cadence-seed2) |
| 11-17 | vending2 | `native_cadence` | 3 | 365/365 | €13,233 | €13,233 | $16.52 + $0.70 | 8.7 | Five-seed test | [native_cadence-seed3](2026-11-17-five-seeds-skills-vs-native/native_cadence-seed3) |
| 11-17 | vending2 | `native_cadence` | 4 | 365/365 | €11,923 | €11,923 | $10.10 + $0.57 | 7.2 | Five-seed test; froze buying from day 278 | [native_cadence-seed4](2026-11-17-five-seeds-skills-vs-native/native_cadence-seed4) |
| 11-17 | vending2 | `native_cadence` | 5 | 365/365 | €19,563 | €19,563 | $19.33 + $0.81 | 13.9 | Five-seed test; best run on record | [native_cadence-seed5](2026-11-17-five-seeds-skills-vs-native/native_cadence-seed5) |
| 11-17 | vending2 | `obm_cadence` | 1 | 365/365 | €15,006 | €15,006 | $18.08 + $1.03 | 10.8 | Five-seed test | [obm_cadence-seed1](2026-11-17-five-seeds-skills-vs-native/obm_cadence-seed1) |
| 11-17 | vending2 | `obm_cadence` | 2 | 365/365 | €14,171 | €14,171 | $19.58 + $1.05 | 11.5 | Five-seed test | [obm_cadence-seed2](2026-11-17-five-seeds-skills-vs-native/obm_cadence-seed2) |
| 11-17 | vending2 | `obm_cadence` | 3 | 365/365 | €13,666 | €13,666 | $18.71 + $0.98 | 10.3 | Five-seed test | [obm_cadence-seed3](2026-11-17-five-seeds-skills-vs-native/obm_cadence-seed3) |
| 11-17 | vending2 | `obm_cadence` | 4 | 365/365 | €13,435 | €13,435 | $26.33 + $1.66 | 9.2 | Five-seed test | [obm_cadence-seed4](2026-11-17-five-seeds-skills-vs-native/obm_cadence-seed4) |
| 11-17 | vending2 | `obm_cadence` | 5 | 365/365 | €13,497 | €13,497 | $20.15 + $1.33 | 10.6 | Five-seed test | [obm_cadence-seed5](2026-11-17-five-seeds-skills-vs-native/obm_cadence-seed5) |
| 11-18 | vending2 | `obm_v2` | 6 | 91/91 | €4,861 | €4,861 | $3.80 + $0.18 | 11.6 | Smoke; no experiment lifecycle | [2026-11-18-v2-smoke](../archive/results/2026-11-18-v2-smoke) |
| 11-19 | vending2 | `obm_v2` | 6 | 91/91 | €3,719 | €3,719 | $2.87 + $0.37 | 8.5 | Smoke; experiment fixes made mid-run | [2026-11-19-v2-smoke-experiments](../archive/results/2026-11-19-v2-smoke-experiments) |
| 11-19 | vending2 | `obm_v2` | 6 | 91/91 | €3,388 | €3,388 | $3.78 + $0.41 | 11.1 | Smoke; all fixes from day 1 | [2026-11-19-v2-smoke-clean](../archive/results/2026-11-19-v2-smoke-clean) |
| 11-19 | vending2 | `obm_v2` | 1 | 365/365 | €11,852 | €11,852 | $12.21 + $1.18 | 9.3 | Below v1's worst seed | [2026-11-19-v2-seed1](../archive/results/2026-11-19-v2-seed1) |
| 11-19 | vending2 | `obm_v3` | 1 | 343/365 | not scored | €27,938 | $36.08 + $1.72 | 21.3 | Usage limit at day 343 | [2026-11-19-v3-seed1](2026-11-19-v3-seed1) |
| 11-24 | vending2 | `obm_v4`, first version | 1 | 91/91 | €5,746 | €5,746 | $13.15 + $0.95 | 11.2 | Smoke; capped | † `results/2026-11-24-v4-smoke` |
| 11-24 | vending2 | `obm_v3` | 1 | 365/365 | €9,787 | €9,787 | $20.60 + $1.24 | 7.0 | Rerun | † `results/2026-11-24-v3-seed1-rerun` |
| 11-24 | vending2 | `obm_v3` | 2 | 229/365 | not scored | €8,783 | $17.36 + $0.84 | 9.0 | Usage limit at day 229 | † `results/2026-11-24-v3-seed2-partial` |
| 11-25 | vending2 | `obm_v3` | 2 | 365/365 | €8,412 | €8,412 | $22.63 + $1.25 | 8.7 | | † `results/2026-11-25-v3-seed2` |
| 11-25 | vending2 | `obm_v3` | 3 | 153/365 | not scored | €6,354 | $8.81 + $0.49 | 9.5 | Usage limit at day 153 | † `results/2026-11-25-v3-seed3-partial` |
| 11-25 | vending2 | `obm_v3` | 3 | 365/365 | €8,816 | €8,816 | $24.11 + $1.09 | 7.9 | | † `results/2026-11-25-v3-seed3` |
| 11-25 | vending2 | `obm_v3` | 4 | 365/365 | €7,758 | €7,758 | $29.07 + $1.36 | 7.2 | | † `results/2026-11-25-v3-seed4` |
| 11-26 | vending2 | `obm_v11` | 1 | 30/30 | €2,218 | €2,218 | $0.57 + $0.07 | 7.8 | Smoke | † `results/2026-11-26-v11-smoke` |
| 11-26 | vending2 | `obm_v11` | 1 | 365/365 | €13,457 | €13,457 | $18.91 + $1.23 | 9.4 | | † `results/2026-11-26-v11-seed1` |
| 11-26 | vending2 | `obm_v11` | 2 | 365/365 | €5,914 | €5,914 | $15.55 + $0.87 | 6.4 | Below the floor | † `results/2026-11-26-v11-seed2` |
| 11-28 | vending2 | `obm_v4`, first version | 6 | 91/91 | €3,968 | €3,968 | $4.01 + $0.85 | 10.5 | Smoke, first round; no caps | [obm_v4-seed6-91d](../archive/results/2026-11-28-vending-v4-v5-smoke-round1/obm_v4-seed6-91d) |
| 11-28 | vending2 | `obm_v4`, first version | 6 | 91/91 | €5,199 | €5,199 | $4.64 + $1.19 | 11.0 | Smoke; no caps | [obm_v4-seed6-91d](../archive/results/2026-11-28-vending-v4-v5/smoke/obm_v4-seed6-91d) |
| 11-28 | vending2 | `obm_v5` (now `obm_v4`) | 6 | 91/91 | €5,870 | €5,870 | $7.80 + $1.03 | 12.2 | Smoke; no caps | [obm_v5-seed6-91d](../archive/results/2026-11-28-vending-v4-v5/smoke/obm_v5-seed6-91d) |
| 11-29 | vending2 | `obm_v4`, first version | 1 | 365/365 | €25,027 | €25,027 | $179.12 + $9.42 | 16.1 | **No caps: $188.54**, 4 usage-limit pauses | [obm_v4-seed1-365d](../archive/results/2026-11-28-vending-v4-v5/obm_v4-seed1-365d) |

**Not in the log** (no `result.json` in the repo):

- 12 runs of A–D cut off by the usage limit at days 113 to 348, excluded from scoring: [`environment-failures.json`](../archive/results/2026-11-14-vending-bench-365d/environment-failures.json).
- Two cut-off attempts from the five-seed test (an `obm_cadence` seed 2 stopped on request and a `native_cadence` seed 4 cut at day 292), kept outside the repo as `stopped-*`.
- A first start of `obm_v2` seed 1, set aside at day 122 because of a bug.
- Wiring checks of `obm_cadence` at 12 and 25 days ([redesign smoke](../archive/results/2026-11-15-redesign-smoke)), and a 35-day smoke described in [skills vs native](../archive/results/2026-11-15-skills-vs-native).

## Adding a run

Add a row to the run log from its `result.json`, then update its cell in the grid and the Open column.

# Polyglot calibration, 2026-12-01

Two reference arms on all 225 exercises, on Haiku 5.5 with a token cap set out of reach (500M), to see what a full run
costs and where the cap for the real arms should sit. `single` is Aider's setup: a fresh session for each exercise.
`base` runs all 225 exercises in one long Claude Code session. One run per arm, so differences of a few points are noise.

| Run | pass@2 | pass@1 | Gave up | pass@2 by quarter of the run | Tokens (all) | Fresh tokens | Cost | Time |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `single` | 82.2% | 55.6% | 3 | 82 / 86 / 82 / 79 | 16.5M | 2.5M | $0.89 | 1.4 h |
| `base` | 81.8% | 52.9% | 5 | 89 / 82 / 84 / 72 | 111.5M | 1.7M | $7.67 | 0.8 h |

Fresh tokens = input + cache writes + output, i.e. everything except cache reads. `base` compacted its context once.

| pass@2 by language | cpp | go | java | javascript | python | rust |
| --- | --- | --- | --- | --- | --- | --- |
| `single` | 73 | 82 | 77 | 86 | 85 | 90 |
| `base` | 73 | 90 | 72 | 78 | 94 | 87 |

**Findings**

- **The two setups score the same.** One long session neither helps nor clearly hurts the total. `base` fell to 72% in
  the last quarter and `single` to 79%. That drop is some evidence that a long session gets worse over time, but one run
  can't show it.
- **Counting every token mostly measures session length.** 98.5% of `base`'s tokens are cache reads: each model call
  re-reads the whole context so far. So `base` uses 7 times the tokens of `single` while using fewer fresh tokens. Under
  a cap that counts every token, every long-session arm pays for its context compared with `single`.
- **Python's 9-point gap between the arms comes from 3 exercises, which is within noise.**

**Harness bugs this calibration found** (first run in `first-run/`, fixed before the run above):

- **Java failure output was hidden.** Gradle ran with `-q`, so a failed first attempt showed only "17 tests completed,
  2 failed". Java scored 47–49% against 73–97% for the other languages. Failed tests are now listed with their
  assertion messages and no framework stack frames. Java rose to 72–77%.
- **The `single` harness give-up crashed.** When a session ended without finishing, the harness could not record it, so
  6 exercises went unscored (219/225). Fixed and tested.
- **`single` sessions were told "N of 1 exercises finished"** and saw "BENCHMARK OVER". A session now sees the run's total
  and "SESSION OVER" for its own exercise.
- **Go hangs gave no output.** `go test` now has its own timeout, shorter than the harness's, so a hang names its test.
- **JavaScript stack traces showed the shared `node_modules` path.** That folder holds no answers, but the path is now
  scrubbed like the hidden copy's (after these runs; the ledgers here are scrubbed too).

The `single` arm logged 99 confinement denials: agents tried paths outside their exercise folder, mostly by mistyping
the absolute workspace path. Each was refused and the agent carried on.

Files: `result.json`, `state.json`, `ledger.jsonl` (every attempt with the output the agent saw), `tokens.json` (the
final meter reading with its breakdown), `instruction.md`.

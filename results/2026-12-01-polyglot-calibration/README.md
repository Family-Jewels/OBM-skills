# Polyglot calibration, 2026-12-01

Two reference arms on all 225 exercises, on Haiku 5.5 with token limits set out of reach, to see what a full run
costs and where the cap for the real arms should sit. `single` is Aider's setup: a fresh session for each exercise.
`base` runs all 225 exercises in one long Claude Code session. One run per arm, so differences of a few points are noise.

| Workflow | Exercises solved | Individual tests passed | Total tokens | Uncached input + output |
| --- | ---: | ---: | ---: | ---: |
| Single · fresh session per exercise (Aider's protocol) | 185/225 | 3,606/3,980 | 16,454,729 | 832,751 |
| Base · one long session | 184/225 | 3,651/3,980 | 111,514,467 | 570,126 |

Individual tests passed were counted after these runs (`lab/polyglot/recount.py`), from each unsolved exercise's final files.
`base` edited `cpp/diamond` after its final attempt had failed, so that file is not what was graded; it scores 0 tests here
(it would pass 5). The server now counts tests on every attempt, so later runs need no recount.

**On the 219-exercise kit.** Six exercises' untouched stubs pass their tests: `go/counter` (Exercism grades it by running
the solver's own tests against faulty versions, which plain `go test` does not do) and five refactoring exercises (`ledger`
in Go, Java and JavaScript, `java/tree-building`, `go/markdown`). Both arms passed all six. They are dropped from the kit
for the comparison runs, and these runs rescored without them, for comparison with those:

| Workflow | Exercises solved | Individual tests passed |
| --- | ---: | ---: |
| Single · fresh session per exercise (Aider's protocol) | 179/219 | 3,539/3,913 |
| Base · one long session | 178/219 | 3,584/3,913 |

| Run | pass@2 | pass@1 | Gave up | pass@2 by quarter of the run | Cost | Time |
| --- | --- | --- | --- | --- | --- | --- |
| `single` | 82.2% | 55.6% | 3 | 82 / 86 / 82 / 79 | $0.89 | 1.4 h |
| `base` | 81.8% | 52.9% | 5 | 89 / 82 / 84 / 72 | $7.67 | 0.8 h |

Tokens, by kind (counted separately and never summed, as the harness now does):

| Run | Uncached input | Cache writes | Cache reads | Output |
| --- | --- | --- | --- | --- |
| `single` | 2,904 | 1,676,427 | 13,945,551 | 829,847 |
| `base` | 526 | 1,092,011 | 109,852,330 | 569,600 |

`base` compacted its context once.

| pass@2 by language | cpp | go | java | javascript | python | rust |
| --- | --- | --- | --- | --- | --- | --- |
| `single` | 73 | 82 | 77 | 86 | 85 | 90 |
| `base` | 73 | 90 | 72 | 78 | 94 | 87 |

**Findings**

- **The two setups score the same.** One long session neither helps nor clearly hurts the total. `base` fell to 72% in
  the last quarter and `single` to 79%. That drop is some evidence that a long session gets worse over time, but one run
  can't show it.
- **Tokens must be counted by kind.** `base` read 8 times as much from the cache as `single`, because each model call
  in a long session re-reads the context so far, yet it used fewer tokens of every other kind. A single total, 98.5% cache
  reads for `base`, would mostly measure session length. The harness now counts and caps each kind separately; the default
  caps are about twice the most either arm used here ([`lab/polyglot/README.md`](../../lab/polyglot/README.md)).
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
final meter reading, by kind), `instruction.md`.

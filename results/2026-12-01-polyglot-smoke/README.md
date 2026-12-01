# Polyglot harness smoke test, 2026-12-01

The harness's first live runs ([`lab/polyglot`](../../lab/polyglot)), on Haiku 5.5: `base` on the first 3 exercises of the
seed-1 run order and `obm_v4` on the first 4 (one exercise a batch, so the cadence engine fires). These test the harness,
not the arms. Four exercises say nothing about which arm is better.

| Run | pass@2 | pass@1 | Cost | Time |
| --- | --- | --- | --- | --- |
| `base`, 3 exercises | 3/3 | 2/3 | $0.01 | 1 min |
| `obm_v4`, 4 exercises | 4/4 | 4/4 | $0.03 | 2 min |

**Oracle.** All 225 reference solutions pass the hidden tests, and the untouched stubs fail them (`oracle-validation.json`).

**What the first runs found, all fixed before the runs recorded here:**

- **Shared test dependencies lost.** The runner strips `PG_*` variables from the agent's environment, which also removed the
  location of the shared JavaScript `node_modules`, so every JavaScript submit errored. The agent gave up on that exercise
  with an accurate reason rather than claiming a pass. The location now travels in the kit's manifest.
- **A path leak.** The server's error message carried a Python traceback naming the harness folder, and the `obm_v4` agent
  then tried to Glob it. `confine.py` blocked it. The agent now gets a generic error; the traceback goes only to the
  private ledger.
- **Missing read-only files.** `go/react` needs `interfaces.go`, which Exercism shows to solvers read-only. The kit had hidden
  it, so the agent redeclared the types. 19 exercises have such files (types, interfaces, exceptions) and now get them;
  test data such as Go's `cases_test.go` stays hidden.
- **Submits not counted.** The auditor flagged that the Facts table showed no submit calls: the submit that closes a batch
  was counted in the next batch, where it got no cost. Each tool call now costs one unit in its own batch.
- **Skills unreadable.** `confine.py` blocked the OBM agent from reading its own installed skill files. It now allows
  read-only access to the run's skills folder.

The `obm_v4` run here predates the last fix: it shows two confinement denials for skill files.

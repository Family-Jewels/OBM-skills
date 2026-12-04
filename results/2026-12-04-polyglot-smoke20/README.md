# Polyglot test runs, 2026-12-04

The four arms not yet run at length, on the first 20 exercises of the 219-exercise kit, on Haiku 5.5. Each run's token caps
were the full-run defaults scaled to 20/219, so each arm had the same budget per exercise as a full run. These runs test the
harness; 20 exercises say nothing about which arm is better.

| Workflow | Exercises solved | Individual tests passed | Total tokens | Uncached input + output |
| --- | ---: | ---: | ---: | ---: |
| Native · plan mode, then /goal | 19/20 | 290/294 | 6,076,811 | 68,438 |
| OBM · skills | 19/20 | 286/294 | 2,458,403 | 55,816 |
| OBM · skills + stop gate | 18/20 | 289/294 | 6,619,738 | 70,341 |
| OBM · skills + cadence engine v4 | 18/20 | 291/294 | 10,603,050 | 159,935 |

Every arm finished all 20 exercises with no errors and no give-ups. The stop gate refused nothing.

**`obm_v4` reached its cache-write cap (103%) after the benchmark was over.** Its last submit returned BENCHMARK OVER, and
the cap stopped the session while it was wrapping up, so the score is unaffected. The CLI reports cost and turns only
when a session ends by itself, so this run shows $0.09 and 0 turns. The cadence engine's reviews used 215k cache writes:
59% of the cap, and more than the whole `native` run. Each review is a fresh session that writes its prompt to the cache.

Projected to 219 exercises, `obm_v4` would use about 4.3M cache writes against the 4M default cap. The engine stops starting
reviews at 97%, but the worker would then run out of cache writes soon after, so the cap would likely stop `obm_v4` before
the last exercises.

Other observations:

- No arm started a sub-agent. The OBM arms invoked their skills 2–4 times.
- The `obm_v4` auditor flagged that the "batch 0" row's `solved_in_batch` (0) conflicted with its cumulative `solved` (1).
  It was right. That row is written at the first submit, before any batch has closed, and the running totals included
  the batch in progress. Fixed after these runs: every measure now covers closed batches only (all of them once the run is
  over).

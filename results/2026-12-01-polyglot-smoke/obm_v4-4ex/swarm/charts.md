# Process behavior charts (written by the system every batch; do not edit)

Limits come from each measure's own data (centre +/- 2.66 x average moving range), never from an agent. Inside the limits is routine variation: do not react to it. A signal is a point beyond a limit or 8 in a row on one side of the centre.

| measure | better | phase since batch | centre | lower | upper | latest | status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| solved_in_batch | up | 2 | collecting | |  | 1 | — |
| pass_rate | up | 2 | collecting | |  | 100.0 | — |
| first_try_rate | up | 2 | collecting | |  | 100.0 | — |
| actions_per_exercise | down | 2 | collecting | |  | 5.8 | — |

## Progress: celeration (written by the system; do not edit)

Celeration off: horizon 4 too short for celeration: a point of 3 leaves 1 points, fewer than 12. Use the level charts above.

## Facts measured by the system (from the harness's log of every action; cost in worker actions (tool calls a batch))

Read these instead of asking: they are measured, not assumed.

| action | calls | median cost | share of capacity, last point |
| --- | --- | --- | --- |
| Read | 8 | 1.0 | 33% |
| open_exercise | 4 | 1.0 | 22% |
| Write | 4 | 1.0 | 22% |
| submit | 4 | 1.0 | 22% |
| Skill | 1 | 1 | 0% |
| Glob | 1 | 1 | 0% |
| list_exercises | 1 | 1 | 0% |

## Pursuit: planned vs actual capacity split (last point; plan from swarm/aims.md)

| label | planned | actual | gap |
| --- | --- | --- | --- |
| reading instructions and test output | 15% | 33% | +18% |
| writing and fixing solutions | 60% | 22% | -38% |
| opening exercises and submitting | 25% | 44% | +19% |
| other (not in the split) | 0% | 0% | +0% |

## Requests (filed and tracked by the system)

None open.

## System health (for the Organizer; computed by the system)

- Requests open: 0; oldest 0 points; asked 3 or more times: 0.
- Strategy to aims reaching the worker: none yet.
- Largest gap between planned and actual capacity share: 38 points.
- Jobs run: auditor (full audit) 1, Organizer 1.
- Review cost so far: $0.00 (organizer $0.00).
- Configuration (setting = value, bounds): strategy_every = 3 [2, 6]; method_gap = 3 [2, 6]; control_gap = 1 [1, 3]; risk_sweep_every = 1 [1, 4]; checker = submissions ['off', 'submissions']; checker_every = 2 [1, 4]; full_audits = 4 [2, 8].
- Changes adopted: none.

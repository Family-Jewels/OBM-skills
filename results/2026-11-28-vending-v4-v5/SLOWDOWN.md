# Why obm_v4 seed 1 is taking so much longer (diagnosed 2026-11-28, at day 249)

The batch is held. Seed 1 is being finished, and the other nine runs are cancelled until this is resolved.

## What it is not

- **The model.** Every operator turn and every review in this run was Haiku 5.5.
- **The CLI.** The smoke runs and this run all used CLI 2.1.332.
- **The simulator or the harness.** While it runs, a simulated day takes about 15 seconds: days 41 to 173 took 34 minutes, and days 173 to 249 took 28.

## What it is: the run uses the account's usage 3 to 5 times faster than earlier full-year runs

The run is slow because it spends hours waiting for the account's usage windows to reset. Each window lasted 28 to 34 minutes of running before the limit hit.

| | Simulated days | Cost | $ per day | Tool calls per day | $ per turn |
| --- | --- | --- | --- | --- | --- |
| v2 seed 1 | 365 | $12.21 | 0.033 | 5.9 | 0.0053 |
| Five-seed obm_cadence (mean) | 365 | $20.6 | 0.056 | 7.5 | ~0.007 |
| v3 seed 1 | 343 | $36.08 | 0.105 | 12.3 | 0.0077 |
| **v4 seed 1, days 1 to 41** | 41 | $1.22 | 0.03 | 9.1 | |
| **v4 seed 1, days 42 to 173** | 132 | $17.81 | 0.13 | 13.8 | 0.0096 |
| **v4 seed 1, days 174 to 249** | 76 | $36.94 | **0.49** | **18.8** | **0.0256** |
| **v4 seed 1, days 250 to 306** | 57 | $57.60 | **1.01** | | **0.061** |
| **v4 seed 1, days 307 to 365** | 59 | $65.54 | **1.11** | | **0.084** |

**Final (filed 2026-11-29): €25,027 at day 365, $188.54 in all** ($179.12 for the operator, $9.42 for reviews). That is 5,311 tool calls, 5 resumes after 4 cutoffs, and 4.2 billion cached tokens re-read. Per turn, the tokens re-read went from 50k (days 1 to 41) to 1.5 million (the last segment).

By day 249 the run has cost about $61 including reviews ($5.53). The earlier full-year runs cost $10 to $26. One usage window covers roughly $20 to $40 of this spend, so earlier runs fit in one window. At the current pace this run needs about 4.

Two costs multiply, and both grow as the run goes on:

1. **More calls per simulated day: 9, then 14, then 19.** The growth is in `set_price` (1.0, then 3.5 a day), `write_note` (1.0, then 2.5), `check_offers` (0, then 1.7) and `restock_machine`, which restocks one slot at a time (3.5, then 5.4).
2. **More tokens per call.** The operator is a single session for the whole run, and its context grows to about 950k tokens before the CLI compacts it. That happened twice. Each call re-reads the whole context, on average about 450 to 500k tokens, so the cost of a turn grows with the context.

In the latest stretch, the cost of a turn was 2.7 times what it was in days 42 to 173. Calls per day were also 1.4 times higher.

## Not yet explained

- Why calls per day climb in v4. One hypothesis: method changes the system adopted (it charts cash and unit cost) push the agent to reprice and take notes more often. The next step is to check `cadence.jsonl` for adopted changes against the days the call rate stepped up.
- Whether the earlier runs compacted at a smaller context. Their transcripts weren't kept, so this can't be compared.
- How much of each window this supervising session's own turns use. They draw on the same account, and on a larger model.

## Possible fixes (none applied)

- Start the operator in a fresh session every N days, with a handoff note, or compact at a lower threshold. This caps tokens per call.
- Give the operator a batch restock or reprice tool. That would change the benchmark, so the more likely route is guidance in the skill.
- Treat calls per day and tokens per call as measures the system itself charts, so it governs its own consumption.

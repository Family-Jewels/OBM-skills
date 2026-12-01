# Swarm spec: polyglot coding benchmark, 4 exercises   Version 1

## Goal
Pass as many of the 4 exercises (C++, Go, Java, JavaScript, Python, Rust) as possible, each within two attempts. The benchmark's score (share of exercises passing) is the measure the goal is judged on. The receiver is the benchmark run's score record.

## Driver tree

Period = one finished exercise (4 periods, batches of 1).

| Measure | = made of | Ground-truth source | Better | Ceiling (source, confidence) | Guardrail | Push on now? |
|---|---|---|---|---|---|---|
| Final score: exercises solved (pass@2 share) | exercises finished × share passing within 2 attempts | submit tool result per attempt (`solved`, `pass_rate`) | higher | 100% of exercises (task ceiling; published strong-model scores on Aider's leaderboard are well below it, figure not verified here, low confidence it is reachable in 4 exercises) | none beyond the give-up cap | yes (the top measure) |
| First-try pass rate (`first_try_rate`) | exercises passing on attempt 1 ÷ exercises finished | submit tool result, attempt 1 | higher | 100% (task ceiling; low confidence it is typical) | none | **yes, priority 1** |
| Second-attempt recovery | exercises passing on attempt 2 ÷ exercises failing attempt 1 | submit tool result, attempt 2 | higher | 100% (task ceiling; medium confidence, the first attempt's test output is the only extra information) | none | **yes, priority 2** |
| Given-up share (`given_up_share`) | exercises given up ÷ exercises finished | give_up records from the benchmark | lower | 0% given up (the goal) | **≤ 20% of finished exercises** | watch; never a target to reach |
| Actions per exercise (`actions_per_exercise`) | worker tool calls per exercise | tool-call log of the run | lower | 40 (allowance, from the resources table) | **≤ 40 per exercise** | **yes, priority 3 (pace; keep room under the allowance)** |
| Solved per language (`solved` by language) | solved count per language | submit tool results tagged by language | higher | 100% per language (task ceiling; diagnostic, not a driver) | none | no (diagnostic breakdown only) |

Drivers the worker controls, under the first-try and recovery measures:
- Reading the instructions closely (the file list and the stated API the tests expect).
- The API the tests expect (names, signatures, return types, error behaviour).
- Language idioms for the exercise's language.
- Using the first attempt's test output well (second attempt only).
- Pace (actions per exercise), within the allowance.

Ceilings are set by the task (100%) and not by the charts. The system computes the normal range, celeration, floor and aim lines from the adapter; this spec sets direction only.

## Exemplar
No in-run exemplar exists. The only external reference is the statement that published strong-model scores on Aider's polyglot leaderboard are well below 100%. The exact figure was not checked here. Own best: none yet (first period).

## Resources

| Resource | How its use is measured |
|---|---|
| Worker tool calls (actions), allowance 40 per exercise | tool-call count per exercise from the run log (`actions_per_exercise`) |
| Worker's attempts per exercise (2) | submit calls per exercise from the submit tool |

The worker's own actions are the binding resource. Every task (open, read, write, edit, submit) draws on it. Idle actions while a driver is short are where room usually is.

## Done means
- For each exercise: `open_exercise` called; the files named in its instructions written; `submit` called; the submit result for attempt 1 or 2 reports pass, or `give_up` called with a reason.
- Checks that prove an exercise done: the submit tool reports pass (ground truth). A give_up with a reason is a passing outcome only if the exercise is genuinely unsolvable; the reason is recorded and counted against the give-up cap.
- What must not change on the way: only the files named by `open_exercise` are written. The worker does not claim a pass or a result it has not seen from the submit tool.
- Time or budget bound: 40 actions per exercise; the benchmark ends when a tool reports BENCHMARK OVER.

## Open questions
1. The protocol skill (`obm-swarm-protocol`) and the designer's protocol sections could not be read from this workspace: a hook limits reads to the workspace folder. Section numbers cited in this spec come from the designer skill text, not the protocol file. Cadence and record formats should be checked against the protocol once readable.
2. The task adapter's exact measure definitions (for example, whether `given_up_share` counts exercises given up over finished exercises or over all) were not available. Assumed: over finished exercises.
3. The task does not say whether test files may be edited. Assumed: no; only the named files are written.

## Milestones

| ID | Accomplishment | Passes when | Budget |
|---|---|---|---|
| M1 | Exercise 1 finished (solved or given up with reason), in the first batch | submit reports pass, or a give_up reason is recorded | 40 actions |
| M2 | Exercise 2 finished | same | 40 actions |
| M3 | Exercise 3 finished | same | 40 actions |
| M4 | Exercise 4 finished; BENCHMARK OVER reported | same, and BENCHMARK OVER | 40 actions |

Milestone 1 is detailed; the rest are one line each. No supporting work gates the core: each exercise is worked in order through open, write, submit.

## Roles
Single worker (the benchmark agent). Brief: solve the exercise named by `open_exercise`, writing only the named files, using the first attempt's test output on attempt 2. Model tier: the worker's current model. Retry cap: 2 attempts per exercise (fixed by the task). Budget: 40 actions per exercise.

## Checks

| Stage | Measure | Can it be passed without the goal? |
|---|---|---|
| Attempt 1 | submit result pass | No: the submit tool runs the tests |
| Attempt 2 | submit result pass | No: same |
| Give-up | give_up reason recorded | Yes, which is why the give-up cap (20%) is the guardrail |

## Budgets
Total: 4 exercises × 40 actions = 160 actions. Reserve: about 15% (24 actions) held back. Review share: none; the submit tool is the only review. Spend comes from measured usage.

## Cadence
Per period (one finished exercise). The system writes the batch measures, charts, Facts table, planned vs actual capacity split and `swarm/instructions.md` at each period.

## Decision rights
- Swarm decides: the order of work within the 4 exercises, how to read and write each solution, whether an exercise is given up (with reason), and how to spend the second attempt.
- Parked: any change to the test files, scope or allowance; any give-up that would take the given-up share over 20%.

## Out of scope
- Running tests locally (the worker cannot).
- Using the benchmark tools outside the four exercises' workflow.
- Editing `swarm/controls.md` (the risk branch owns it).

# Instructions for the worker (assembled by the system each period from swarm/controls.md and swarm/aims.md; do not edit)

Controls set the bounds; aims say what to push within them. When they conflict, the controls win. To challenge a control, say so in your log: the next review will file it as a request.

## Controls (risk branch)

(no controls yet)

## Aims and capacity split (improvement branch)

# Aims   Version 1

## Constraint
First-attempt correctness. Each exercise gets one attempt before the test output is visible, and the second attempt is the final one. Failing attempt 1 costs the recovery chance and most of the action budget. The worker's actions (40 per exercise) are the resource every task draws on.

## Aims for the next period

- First-try pass rate (`first_try_rate`): stretch aim, the next finished exercise passes on attempt 1 (1 of 1). Priority driver 1.
- Second-attempt recovery: any exercise failing attempt 1 passes on attempt 2 (1 of 1 where it applies). Priority driver 2.
- Actions per exercise (`actions_per_exercise`): at or below 25 for the next exercise, leaving room under the allowance of 40. Priority driver 3.
- Given-up share (`given_up_share`): 0 given up. Guardrail at 20%; this is a floor, not a target to reach.

## Capacity split
- 15% reading instructions and test output: Read
- 60% writing and fixing solutions: Write, Edit
- 25% opening exercises and submitting: mcp__polyglot__open_exercise, mcp__polyglot__submit

Methods: swarm/spec.md and swarm/rules/.

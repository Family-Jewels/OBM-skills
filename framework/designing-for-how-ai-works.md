# Designing for how AI works

A proposal to change the approach, from the evidence of the runs so far. Nothing here is built or tested yet.

## Why step back

Each version so far asked: how would a well-run human organization handle this? The answers were people-shaped: a director who reviews, a strategist who sets aims, a controls owner, a manager of managers, requests between them with escalation when they go unanswered, feedback ratios, cadences of meetings. The skills now run to eight roles, and a 3,000-word protocol copied into each.

The records show where that breaks. In the v3 run, the reviews kept finding the right problems, and the fixes kept not reaching the work:

- **The worker did not follow the rules it was given.** At least 13 of the 112 records in the run's `audits/` folder say a rule was skipped or not followed: fills stopped at 16:10 against a 16:30 rule on five days running, the order step missed its 10:00 deadline, the quote re-read was skipped "under cut pressure", aims went unfollowed for whole points. Each finding produced another rule or aim in prose. In v2 the same thing happened to the one fix that mattered: "it went into the rules, but nothing checked that rules were followed."
- **A one-call question took about 240 simulated days.** On day 42 (S-002) the Strategist asked whether one restock call can fill more than one slot, and it repeated its restock request in every strategy to S-017 with no reply. The question was closed only from the worker's own receipts of days 285–286. One trial call would have settled it on day 42.
- **The worker's account of the state was wrong.** Its daily lines reported 45–55 slots stocked; the system counted 27 (spec, open question 8).
- **The coordination machinery grew to fix coordination failures the role split created.** v3 ended with 15 diagnoses and 14 design requests queued. v4 answered with two more roles, a request ledger and an escalation file.

None of these are failures of judgment. They are failures of a human-shaped system run by something that is not human.

## What is different about an AI performer

Each property below comes with what the current design assumes, what the runs show, and the design rule it implies.

**1. Behavior is set by what is in context at the moment of action, not by consequences.** A person who is corrected changes next week. A model changes only if the correction is in front of it when it acts. The framework already says agents do not learn across runs, but the design kept building ways to deliver consequences to the performer: feedback ratios, PIP, reviews addressed to the worker. In a 4,691-turn session, a rule written on day 180 into a 1,672-word rules file competes with everything else the worker has read.
*Rule: a behavior that matters must be either done by code, or placed in the context at the decision it governs. A rule that lives only in a file read earlier is a hope.*

**2. More instruction is not more compliance.** Attention is finite and uneven across a long context. The v3 worker carried about 6,000 words of spec, rules and aims, on the smallest model. The rules that were broken were not hard; they were among many.
*Rule: give each decision an instruction budget, and spend it on the few things that decide the outcome. Shorter and closer to the action beats complete.*

**3. A role is a context, not a person.** The same model plays every role. What a separate role really buys is a fresh context (no anchoring on its own earlier reasoning), a narrow instruction set, and independence for checking. Job titles, reporting lines and departments buy nothing, and every handoff is a place where a message can be lost, as the Strategist's unanswered question shows.
*Rule: design calls, not roles. Each call has a trigger, an input bundle assembled by code, a model, a typed output and a check on that output. Use as few handoffs as the work allows.*

**4. Trying is cheap.** A person asks a colleague because an experiment is slow and risky. An agent can make one tool call and read the result. The current design routes factual questions about the environment through the chain of roles.
*Rule: whoever has a factual question about the environment answers it by probing, in the same turn, within a small probe budget. Questions go to another call only when they need judgment.*

**5. Code is the most reliable thing an AI produces; thousands of repeated steps are the least.** The v3 worker made 4,216 tool calls. Its lapses were all lapses of routine: a slot stocked but not priced, a deadline missed, a check skipped. A program does not forget step 3 on day 179. The benchmark's scripted reference operator reaches €61,219 against €27,938 for the best run here; part of that gap is hidden knowledge the script has, but the v3 gain itself came from executing the routine more consistently (21 slots stocked a day against v1's 11).
*Rule: the agent compiles its routine into a program, or where it cannot run code, into a checklist computed each step from the current state, and spends its own attention on the exceptions and on improving the program. This is for routine and facts, not judgment: in the proposal tests, a computable risk-tier floor did worse than the designer's judgment.*

**6. Outputs are samples; variance is a resource.** A human organization gets one plan from one strategist. A model can be asked eight times for eight different plans, in parallel. In the five-seed test, the plain arm's spread (€10,891 to €19,563) held the best run of all, and its edge was one idea ("idle cash is a loss, not a reserve"). The skills arm was steadier and never found it.
*Rule: for rare, high-value decisions (strategy, a redesign), sample several candidates independently, score them against data, and choose. Keep one-sample judgment for routine calls.*

**7. Models over-comply with the latest critique.** A person pushes back on a bad review; a model tends to do what the last reviewer said, literally. Plain reviewers froze buying in two of five seeds, in one until the end. The skills' guardrails against over-control worked, but as prose.
*Rule: reviews change bounded parameters, not the worker's instructions. A review's output is a typed change (this limit, from this value to that, within these bounds), which code applies and can refuse.*

**8. Models cannot see their own state or cost, and they end turns early.** A producer estimated 25k tokens against 92k measured. One arm ended its turn on day 179 and scored zero.
*Rule (already followed here): never ask a model what a read can tell you. Measure spend, read state from ground truth, and let the harness decide when the run may stop.*

**9. Cost is tokens, and it sits in the loop.** In v3 the worker cost $36.08 and every review together $1.72: 95% of the spend is the routine. The management layer is cheap; the worker's context is not.
*Rule: optimize the loop's tokens (stable cached prefix, short standing instructions, code doing the routine), and spend freely on the rare calls where a better model or several samples can change the result.*

**10. There is no fatigue and no calendar.** Cadences exist for human attention. Here they became delay: aim updates reached the worker 3 to 7 simulated days late, and redesigns waited 20 periods. Code can evaluate every period for free.
*Rule: compute every period; call a model only when the computation says a judgment is needed. Keep the statistics that separate a signal from noise, but hand the model the verdict and the few numbers behind it, not a chart made for human eyes.*

What survives from OBM is its first rule, and it gets stronger: fix the environment, not the performer. For an AI, the environment is almost everything: the context at the decision, the tools and the code around it. Its consequence machinery does not carry over.

## The design that follows

Four layers. Only the third uses a model's judgment.

| Layer | What it holds | Who writes it |
| --- | --- | --- |
| **Truth** | State read from ground truth; measures, statistics, facts; spend | The harness (exists: adapters, `charts.py`, `progress.py`, `facts.py`) |
| **Routine** | The work as a program or a computed per-step checklist, with its own tests | The agent writes it; the harness runs it, or the worker follows it step by step |
| **Judgment calls** | A few calls, each with a trigger, a code-built input bundle, a model, a typed output and a check | Fresh model contexts |
| **Enforcement** | Stop gate, protected paths, budgets, guardrails checked before a tool runs | The harness (exists, extend) |

The judgment calls, replacing the eight roles:

| Call | Trigger | Output | Checked by |
| --- | --- | --- | --- |
| **Author** | Start; a change to the routine is approved | The routine (program or checklist rules) and its tests | Tests pass; a replay on recorded state shows no guardrail crossed |
| **Exception** | The routine meets a case it does not cover | The action for this case, and whether the routine should cover it | Guardrail check before the action runs |
| **Change** (diagnose and propose, sampled N times) | A signal in the wrong direction; a guardrail crossed; the top measure below its floor | One change to the routine or a parameter, with a prediction | A fresh **Selector** call picks among the N; code checks bounds |
| **Verify** | Work submitted; a sample drawn by the harness | Pass or fail per criterion, with its own evidence | Kept as the checker is today |

The diagnostician, designer, controls owner and Strategist become one Change call run several times in parallel, because separating them cost a queue and lost requests, while the bias they guarded against (a proposer anchoring on fixes it can make) is better handled by independent samples and a separate selector. The auditor's honesty checks become Verify samples and harness checks. The organizer goes: its job (are requests answered, is review cost in proportion) is a table code can compute.

## Keep, cut, change

| | Item |
| --- | --- |
| **Keep** | Ground-truth measurement and measured spend; the stop gate with honest exits; files as the only state; independent verification by evidence, never by report; guardrails against over-control; the adapter interface |
| **Cut** | Roles as personas and the org chart; the request ledger and escalations; the shared protocol copied into every skill; feedback ratios and praise; fixed review cadences |
| **Change** | Rules in prose → code, tool-time checks, or text injected at the decision; one-sample strategy → N samples and a selector; reviews that rewrite instructions → typed, bounded parameter changes; questions about the environment → probes |

## Optimizations to build and measure

1. **Inject at the decision.** A hook adds the one relevant rule to the tool result of the action it governs (after a restock: "price this slot now"; before an order: the cash floor and the best quote seen). Measure compliance with and without.
2. **Check before the tool runs.** Guardrails a machine can check (cash after an order, never below unit cost) become pre-tool checks that refuse with a reason, so they cost no attention.
3. **A computed checklist each step.** Code turns the routine and today's state into the next few actions. The worker executes and handles exceptions.
4. **Probe budget.** Each call may spend a few tool calls testing an assumption before it asks anyone or writes it down as open.
5. **Instruction budget.** A word cap on the worker's standing instructions; anything over it must replace something.
6. **Context resets from truth.** At a token threshold, the worker restarts with a handoff built by code from ground truth, not a model's summary of itself.
7. **Model routing.** The worker on the small model; Author, Change and Selector on a stronger one, because they are rare and decide most of the outcome.
8. **Best-of-N with replay.** Candidate changes are scored on recorded state before any goes live, where the task allows a replay.

## How to test it

The standard stays: a decision rule set before the runs.

1. **Save and mine the worker transcripts first.** The runner writes `stream.jsonl` for every run, but none is in this repo. Without them we can see what the worker produced, not what it read or when it lapsed. Questions to answer from v1–v3: what share of each turn's context is instructions; where in the run rules stop being followed; which lapses repeat. This is cheap and should shape everything after it.
2. **Decision-point injection, alone** (optimizations 1 and 2 on the v3 design). Measure rule compliance per day from the action log, and score. It isolates the biggest claim here: that placement, not wording, decides compliance.
3. **The routine as a checklist computed by code** (optimization 3) against v3 and the plain arm, three seeds first, five if it separates.
4. **The full redesign** against the best of those, five seeds, rule set in advance.

## Decisions for Jules

1. **Can the worker run code?** Today the Vending Bench worker has no shell. A routine as a program needs one, or a harness that runs the agent's policy. Giving it to one arm only changes what is being compared; giving it to every arm keeps the comparison fair but changes the baseline.
2. **Is Vending Bench still the testbed?** Its binding constraint is simulated worker minutes, which favors routine execution. A second task with a different constraint (a long software build, a research task) would show whether the design generalizes.
3. **v4 is built but unrun.** Run it once as the last human-shaped baseline, or set it aside and go straight to experiments 1 and 2.

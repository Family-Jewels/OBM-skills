# OBM skills vs Claude Code's native /plan and /goal, on Prosus Vending Bench

Every arm gets the benchmark's briefing, its 22 business tools and the same extra tools: a private workspace folder (Read, Write, Edit, Glob, Grep), sub-agents (Agent) and skills (Skill). Same model (Haiku 5.5) and seed. **No session has a dollar cap unless `--budget` is given**: not the operator, the designer's set-up, native's planning session, or (engine v4) any review, which has no turn cap either. The system governs its own cost: it measures every review's cost and the auditor and Organizer judge it. The account's usage limits still apply, and a cutoff is tagged as an environment failure, never as an agent stop. What remains are guards, not caps: the harness clock (for a hung run), the engine's review timeout (it stops waiting for a review that never returns) and the stop gate's 40-attempt honest exit.

**Nested agents get a whitelisted environment** (`clean_env`): the network proxy, CA files and model access, and nothing else. A run launched from inside a hosted session would otherwise inherit that session's ids, messaging channel and extra directories, and could see files outside its workspace.

| Arm | Adds |
| --- | --- |
| `base` | Nothing |
| `native` | A planning session in Claude Code's plan mode, then the same session resumed with `/goal`: met only when a tool reports SIMULATION OVER. Plan mode blocks the benchmark's look-up tools, so the plan is made from the briefing alone |
| `native_cadence` | `native`, with the system running the same reviews as the cadence arms, with plain prompts and no OBM skills |
| `obm` | The OBM swarm skills installed; told to run the business as a one-agent OBM swarm |
| `obm_enf` | `obm` plus `vb_stop_gate2.py`, a Stop hook that reads the simulator's own state and refuses to stop before the last day |
| `obm_cadence` | The system runs the review cadence (engine v1), with the stop gate |
| `obm_v2`, `obm_v3` | Engines v2 (experiments, opportunity reviews) and v3 (the Strategist) |
| `obm_v4` | Engine v4: separate risk and improvement branches, the fact register from every action, the request ledger, the Organizer, and change verdicts judged by the system ([`../longrun/verify.py`](../longrun/verify.py)). The operator uses the [`obm-long-run`](../../skills/obm-long-run/SKILL.md) skill (the orchestrator's is not installed, so the model has one way to run the work), and the system's step cues are on. Until 2026-11-30 this arm was `obm_v5`. The earlier `obm_v4`, with the operator on the orchestrator's skill and no cues, was scrapped ([archive](../../archive/results/2026-11-28-vending-v4-v5))

## Flags

| Flag | Default | What it does |
| --- | --- | --- |
| `--budget USD` | none | A dollar cap on the run's sessions. Without it, only the usage limits bound spend |
| `--timeout S` | 21600 | The harness's wall clock, for a hung run. A year at v3's pace takes about 7,000 s |
| `--steps observe\|cue\|off` | `cue` for `obm_v4`, else `observe` | Every arm's tool calls are recorded to `<out>/steps.jsonl` by [`../longrun/steps_hook.py`](../longrun/steps_hook.py), and `result.json` gets the behaviour summary. `cue` also hands the agent the step cues, so it is an intervention |

`result.json` also records `budget_usd`, `steps_mode`, the step summary (`steps`) and, for engine v4, the change verdicts (`change_verdicts`: judged, as predicted, expected by chance, the wrong way, could not judge).

## Before a run

The runner and the hooks run from copies on the run machine: the repo's `lab/` at `/home/claude/obm-lab` and its `skills/` at `/home/claude/obm-skills/skills`. Copy both before every batch. The preflight then refuses to start, before creating anything, if the copy lacks what the arm needs. That covers the hook scripts, the engine, the verifier (engine v4 is imported to check it can load it) and each skill the arm installs. Otherwise those failures are silent: the engine would run without verdicts, and a missing hook file errors without stopping the run.

```bash
python3 -I test_run_arms2.py      # every arm's launch, dry: no simulator, no model, no spend
```

The dry run imports this runner and fakes only the simulator and the Claude CLI. It checks each arm's flags, skills, hooks and engine configuration, runs each step hook command as written, and checks that the preflight refuses a broken copy.

## History

The first smoke test (5 simulated days) had four arms, all of which completed: the OBM arms loaded the skills and built `swarm/`, and the native arm planned and then ran under `/goal`. Each run also records stocked slots per day (to catch targets acting as a ceiling) and revenue by quarter (to catch drift).

Every run so far, by arm and seed, with the gaps: [`results/vending-bench-tracker.md`](../../results/vending-bench-tracker.md).

## Planned, not built or run: `icm`

Logged 2026-12-05, to come back to once the current arms are finished. Not in `run_arms2.py`.

[Interpretable Context Methodology](https://arxiv.org/abs/2603.16021) (Van Clief & McDermott, 2026) claims that folder structure can replace multi-agent orchestration: numbered folders give the order, the folder hierarchy decides what each step loads, and markdown files hold the state. One agent reads the right files at each step. [icm-architect](https://github.com/RinDig/icm-architect) is a skill that builds such a workspace.

**The arm:** one agent, plus a workspace built by icm-architect from the briefing. No roles, no checker or auditor, no charts, no consequences, no stop gate. It tests structure alone. Next to `base`, `obm` and `obm_enf`, it separates three things: good structure, structure plus management, and both plus enforcement. That directly tests "folders are enough" against this project's hypothesis. Its result is worth reading alongside the [365-day run](../../archive/results/2026-11-14-vending-bench-365d) in `lab/vending`: arm B (the protocol as instructions, no stop gate) ended its turn on day 179 and scored €0. That was one seed, and the only premature stop seen.

ICM says itself that it is built for sequential, checked, repeatable work, and that automated branching needs code. A 365-day operation with event-triggered reviews is outside that, so a weak result here would be expected, not a refutation of ICM.

**ICM ideas worth adopting, tested as their own change (an `obm` variant), not bundled into the arm above:**

1. **A contract for each role, with explicit inputs.** The protocol's cadence table says what each role writes but not what it reads. Give each role a list of the exact files it loads, a "do not load" list and a context budget (ICM uses about 8,000 tokens per step; the shared protocol alone is about 3,000 words).
2. **The walk test, as a check that a session can resume.** An agent with no memory must say where it is, the current status and the next action from the files alone, within a few reads. Script it in `lab/` and run it after context resets.
3. **One home per fact, generated rather than hand-kept.** The protocol is kept in 10 hand-synced copies, one bundled with each skill so it can be uploaded on its own (all identical as of this note). Generate the copies with a script instead. The top-level README has already drifted: it says "five skills" and lists six roles, while `skills/` has nine folders.

**Not to adopt:** one agent playing every role in one context (the protocol says never check work in the context that produced it), a person as the default check, and a fixed line of stage gates as the way the system is controlled.

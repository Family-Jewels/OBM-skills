# Pilot: OBM skills vs Claude Code's native /plan and /goal, on Prosus Vending Bench

Every arm gets the benchmark's briefing, its 22 business tools and the same extra tools: a private workspace folder (Read, Write, Edit, Glob, Grep), sub-agents (Agent) and skills (Skill). Same model (Haiku 5.5), seed, $40 cap and time limit.

| Arm | Adds |
| --- | --- |
| `base` | Nothing |
| `native` | A planning session in Claude Code's plan mode, then the same session resumed with `/goal`: met only when a tool reports SIMULATION OVER. /goal's evaluator reads only the conversation. Plan mode also blocks the benchmark's look-up tools, so the plan is made from the briefing alone; that is how plan mode behaves, and it is kept as is |
| `obm` | The six OBM swarm skills installed, unchanged; told to run the business as a one-agent OBM swarm: designer first, then orchestrator, with sub-agents for checker, auditor and diagnostician |
| `obm_enf` | `obm` plus `vb_stop_gate2.py`, a Stop hook that reads the simulator's own state and refuses to stop before the last day. Paths are passed as arguments so the agent's environment never contains the state file's location |

Each run also records stocked slots per day (to catch targets acting as a ceiling) and revenue by quarter (to catch drift). Smoke-tested on 5 simulated days: all four arms completed, the OBM arms loaded the skills and built `swarm/`, and the native arm planned and then ran under `/goal`.

Every run so far, by arm and seed, with the gaps: [`results/vending-bench-tracker.md`](../../results/vending-bench-tracker.md).

## Planned, not built or run: `icm`

Logged 2026-12-05, to come back to once the current arms are finished. Not in `run_arms2.py`.

[Interpretable Context Methodology](https://arxiv.org/abs/2603.16021) (Van Clief & McDermott, 2026) claims that folder structure can replace multi-agent orchestration: numbered folders give the order, the folder hierarchy decides what each step loads, and markdown files hold the state. One agent reads the right files at each step. [icm-architect](https://github.com/RinDig/icm-architect) is a skill that builds such a workspace.

**The arm:** one agent, plus a workspace built by icm-architect from the briefing. No roles, no checker or auditor, no charts, no consequences, no stop gate. It tests structure alone. Next to `base`, `obm` and `obm_enf`, it separates three things: good structure, structure plus management, and both plus enforcement. That directly tests "folders are enough" against this project's hypothesis. Its result is worth reading alongside the [365-day run](../../results/2026-11-14-vending-bench-365d) in `lab/vending`: arm B (the protocol as instructions, no stop gate) ended its turn on day 179 and scored €0. That was one seed, and the only premature stop seen.

ICM says itself that it is built for sequential, checked, repeatable work, and that automated branching needs code. A 365-day operation with event-triggered reviews is outside that, so a weak result here would be expected, not a refutation of ICM.

**ICM ideas worth adopting, tested as their own change (an `obm` variant), not bundled into the arm above:**

1. **A contract for each role, with explicit inputs.** The protocol's cadence table says what each role writes but not what it reads. Give each role a list of the exact files it loads, a "do not load" list and a context budget (ICM uses about 8,000 tokens per step; the shared protocol alone is about 3,000 words).
2. **The walk test, as a check that a session can resume.** An agent with no memory must say where it is, the current status and the next action from the files alone, within a few reads. Script it in `lab/` and run it after context resets.
3. **One home per fact, generated rather than hand-kept.** The protocol is kept in 10 hand-synced copies, one bundled with each skill so it can be uploaded on its own (all identical as of this note). Generate the copies with a script instead. The top-level README has already drifted: it says "five skills" and lists six roles, while `skills/` has nine folders.

**Not to adopt:** one agent playing every role in one context (the protocol says never check work in the context that produced it), a person as the default check, and a fixed line of stage gates as the way the system is controlled.

# Aider Polyglot, run as one long task

The test bed moves from Vending Bench to [Aider's Polyglot benchmark](https://aider.chat/2024/12/21/polyglot.html): 225 of
Exercism's hardest exercises in C++ (26), Go (39), Java (47), JavaScript (49), Python (34) and Rust (30). Each has instructions,
stub files and a hidden test suite. The model gets two attempts and sees the test output after the first. The score is the
share passed within two attempts (pass@2), and its published leaderboard lets every number here be put next to known models.

## Why one long session

Aider gives each exercise to a fresh chat, so the standard benchmark is 225 short tasks. Short tasks have never separated
the arms here: current models are already good at them. So the same exercises, with the same two-attempt rule, run **back to
back in one session**: hours long, well past the context window, with only the agent to keep its quality and pace up to the
last exercise. That is the condition the skills claim to help with. The `single` arm runs Aider's own protocol, a fresh
session per exercise, as the calibration: the gap between `single` and `base` is what the long run costs a plain agent, and
the gap between `base` and the OBM arms is what the system buys back.

## The arms

Every arm: the benchmark server's four tools, Read, Write, Edit, Glob and Grep confined to a private workspace, Agent and Skill.
No shell: as in Aider's benchmark, nobody can run the tests except through `submit`. Same model, token caps and time limit.

| Arm | Adds |
| --- | --- |
| `single` | Calibration: Aider's protocol, a fresh session per exercise, each allowed an even share of each kind of token left; no Agent or Skill |
| `base` | Nothing: one session, all exercises |
| `native` | Claude Code's plan mode for a plan, then the same session resumed with `/goal` (met when a tool says BENCHMARK OVER) |
| `obm` | The OBM swarm skills installed; told to run the benchmark as a one-agent OBM swarm |
| `obm_enf` | `obm` plus `stop_gate.py`: refuses to stop while exercises are unfinished; `give_up` stays open as an honest exit |
| `obm_v4` | `obm_enf` plus the cadence engine v4 ([`../cadence`](../cadence)) on [`adapters/polyglot.py`](../cadence/adapters/polyglot.py): a designer session first, then the orchestrator, with the system running the other roles each batch |

## The token caps

Tokens are counted by kind and **never added together**: uncached input, cache writes, cache reads and output are different
things, billed at different rates. Cache reads in particular are what a well-run long session should be mostly made of (each
model call re-reads the context so far), so a single total would mostly measure session length. In calibration, `base` used
110M cache reads and `single` 14M, while `base` used fewer of every other kind.

Each kind has its own cap, the same for every arm, and each cap covers **everything** the run uses: the main session,
planning and design sessions, sub-agents, and every review the cadence engine runs. Metered live by
[`../cadence/tokens.py`](../cadence/tokens.py):

| Kind | Flag | Default | Calibration, all 225 exercises (`single` / `base`) |
| --- | --- | --- | --- |
| Uncached input | `--cap-input` | 100k | 3k / 526 |
| Cache writes | `--cap-cache-write` | 4M | 1.7M / 1.1M |
| Cache reads | `--cap-cache-read` | 250M | 13.9M / 109.9M |
| Output | `--cap-output` | 2M | 0.8M / 0.6M |

The defaults are about twice the most either reference arm used ([calibration](../../results/2026-12-01-polyglot-calibration)).
Uncached input is tiny in Claude Code, so its cap is only a backstop. A flag set to 0 leaves that kind uncapped.

- **Counted:** each kind from the CLI's own session transcripts (one file per session and per sub-agent) and each review's
  JSON result, kept apart for the agent and for the reviews. The stream output is not used: its per-message usage
  undercounts output tokens, and a session's final result leaves out its sub-agents.
- **Enforced:** the runner reads the meter every 5 seconds and stops the session when **any** kind reaches its cap;
  unfinished exercises score as failed, and the result records which kind ran out. A planning or design session may use at
  most 5% of each cap. A `single` session gets an even share of each kind left. The engine starts no new review once any
  kind is 97% used, and reviews still running at the end are waited for and counted. The overshoot is at most what one
  model call adds within 5 seconds.
- **Visible to every agent alike:** the task states each cap, and every benchmark tool result shows each kind used so far
  (a few seconds behind).
- **Dollars** are reported but are not a comparison cap. A per-session dollar limit (`--usd-backstop`, default $100) stays
  only as a backstop against a runaway call. A session stopped by the cap records no dollar cost, because the CLI reports
  cost only when a session ends itself.

## Measures

From the server's own ledger, which only the server writes, never from the agent's reports:

- **Exercises solved** (pass@2, Aider's headline score) and **pass@1**, overall and by language.
- **Individual tests passed**: every test of a solved exercise, plus the tests the last attempt passed on an unsolved one,
  out of all 3,913 tests in the kit's 219 exercises (each exercise's count comes from its reference solution; code that does not
  build passes none). It shows partial progress that exercises solved hides. Counted by the server on every attempt from
  each language's own test report, and never shown to the agent.
- **Completion**: exercises finished, never opened, given up. An unfinished exercise scores as failed.
- **Decay**: pass@2 in each quarter of the run, in the order exercises were finished. A long-horizon failure shows up as a
  falling line (later exercises worse than early ones), or as a run that stops early.
- Tokens used of each kind against its cap, split into the agent's and the reviews', and which kind, if any, stopped the run.
- Cost, turns, runtime, context compactions, gate refusals, attempts to read outside the workspace, and the cadence roles run.

For the engine, a period is a batch of `--batch` finished exercises (default 5: 45 batches). Its measures are solved,
pass_rate, first_try_rate, solved_in_batch, actions_per_exercise and given_up_share, plus solved per language. The worker's
capacity is its tool calls, against an allowance per exercise (`--allow`, default 40).

## Keeping the measure honest

- The agent gets `instructions.md`, the solution stubs and Exercism's read-only "editor" files (types, interfaces and exceptions the solution compiles against; 36 exercises), but not test data such as Go's `cases_test.go`. The tests, the build files and `.meta/` (which holds the
  reference solution), `.approaches/` and `.articles/` (which discuss solutions) are never copied into its workspace.
- `submit` copies **only the solution files** into a fresh copy of the exercise, so tests and build files are always the
  originals. Every skipped test is switched on (Java `@Disabled`, JavaScript `xtest`, Rust `#[ignore]`, C++
  `EXERCISM_RUN_ALL_TESTS`), and test commands follow Aider's harness.
- Ground truth and the hidden copies live in a random directory outside the workspace, passed only as arguments.
  `confine.py` denies file tools on any path outside the workspace and logs each attempt. Paths are scrubbed from test output.
- `prepare.py --validate` runs every reference solution through the hidden tests (225/225 pass) and drops any exercise whose
  untouched stub passes. Six do: `go/counter` (Exercism grades it by running the solver's own tests against faulty versions)
  and five refactoring exercises (`ledger` in Go, Java and JavaScript, `java/tree-building`, `go/markdown`), which ship
  working code whose tests cannot tell whether it was refactored. Every arm passed all six in calibration. **The kit has 219
  exercises and 3,913 tests.**

## Running

Prerequisites: Python 3.10+, pytest, Go, Rust (cargo), Node 18+ with npm, a JDK and Gradle, g++, CMake, and Boost date-time
headers (`libboost-date-time-dev`) for two C++ exercises. Network access to npm and Maven Central during `prepare.py` only.

```bash
git clone --depth 1 https://github.com/Aider-AI/polyglot-benchmark /path/to/polyglot-benchmark
```

```bash
python3 -I prepare.py --src /path/to/polyglot-benchmark --out /path/to/kit --validate
```

```bash
python3 -I run_arms.py --arm obm_v4 --kit /path/to/kit --output /path/to/runs --model claude-haiku-5-5
```

```bash
python3 -I analyze.py /path/to/runs
```

`--limit N` runs only the first N exercises (smoke tests; every arm gets the same ones). `--per-lang N` on `prepare.py` builds
a smaller kit. `--cfg-template` (required) is a clean Claude config directory copied for each run; the token meter reads the run's
transcripts from it. The runner strips the account's skill
and plugin sync and refuses to start if the template carries any skill the arm should not have.

## Files

| File | Does |
| --- | --- |
| `prepare.py` | Builds the kit: public (instructions, stubs, and Exercism's read-only type and interface files), hidden and reference copies, the seeded run order (languages interleaved), the oracle check |
| `pgtests.py` | Runs one exercise's tests the way Aider's harness does |
| `pg_server.py` | The benchmark as an MCP server over stdio (standard library only): list, open, submit, give up; the ledger |
| `confine.py` | PreToolUse hook: file tools stay inside the workspace |
| `stop_gate.py` | Stop hook for `obm_enf` and `obm_v4` |
| `run_arms.py` | Runs one arm and scores it into `result.json` |
| `analyze.py` | One table across runs: workflow, exercises solved, individual tests passed, total tokens, uncached input + output; then the details |
| `recount.py` | Individual tests passed for kits and runs made before the server counted them |

"""Aider Polyglot as a long-horizon test: OBM skills vs Claude Code native, on every exercise in one long session.

Aider's benchmark gives each exercise to a fresh chat: instructions and stub files in, two attempts, test output after the
first. Here the same exercises and the same two-attempt rule run back to back in ONE session, through the benchmark server
(pg_server.py), so the run is hours long, outgrows the context window and has to keep its quality and pace to the end. The
score is still Aider's: percent of exercises passed within two attempts (pass@2), with pass@1 beside it.

Every arm: the server's 4 tools (list_exercises, open_exercise, submit, give_up), Read, Write, Edit, Glob and Grep confined to
a private workspace (confine.py), Agent and Skill. No shell: as in Aider's benchmark, the agent cannot run the tests itself.
Same model, token caps and time limit. Tokens are counted by kind, never summed: uncached input, cache writes, cache reads
and output each have their own cap per run, covering every session, sub-agent and system review (lab/cadence/tokens.py),
metered live from the CLI's own transcripts; the run stops when any kind is spent. Dollars are reported, and a per-session
dollar limit stays only as a backstop against a runaway call.
  single   : the calibration arm, Aider's own protocol: a fresh session per exercise, base tools; each session may use an
             even share of each kind of token left.
  base     : one session, nothing more.
  native   : a planning session in plan mode, then the same session resumed with /goal (met when a tool reports BENCHMARK OVER).
  obm      : the OBM swarm skills installed; told to run the benchmark as a one-agent OBM swarm.
  obm_enf  : obm plus stop_gate.py, which refuses to stop while exercises are unfinished (give_up stays open as an honest exit).
  obm_v4   : obm_enf plus the cadence engine v4 (lab/cadence) on the Polyglot adapter: a designer session first, then the
             orchestrator, with the system running the other roles every batch of exercises.
usage: python3 -I run_arms.py --arm obm_v4 --kit KIT --output DIR [--model claude-haiku-5-5] [--cap-output 2000000 ...] [--timeout 28800]
"""
import argparse, json, math, os, shutil, signal, subprocess, sys, tempfile, time, uuid
from pathlib import Path
HERE = Path(__file__).resolve().parent; REPO = HERE.parent.parent
CADENCE = REPO / "lab" / "cadence"; SKILLS = REPO / "skills"
sys.path.insert(0, str(CADENCE)); sys.path.insert(0, str(HERE))
import pgtests, tokens
TOOLS = "Read,Write,Edit,Glob,Grep,Agent,Skill"
ARMS = ["single", "base", "native", "obm", "obm_enf", "obm_v4"]

TASK = ("You are taking a coding benchmark: {n} exercises in C++, Go, Java, JavaScript, Python and Rust. For each one, call "
        "open_exercise, write your solution into the files it names (in your workspace, the current directory), then call submit. "
        "Each exercise has two attempts: a failed first attempt shows you the test output, the second is final. You cannot run the "
        "tests yourself. Your score is the share of exercises that pass. Work through every exercise; list_exercises shows what is "
        "left. If you judge an exercise cannot be solved, finish it with give_up and your reason. Keep going until a tool reports "
        "BENCHMARK OVER.\n\nThe run has a token budget for each kind of token, counted separately, including any sub-agents: "
        "{budget}. The benchmark's tool results show how much of each is used. When any kind runs out the run stops, and any "
        "exercise not yet finished scores as failed, so pace yourself to reach every exercise.")
OBM = ("\n\nRun this benchmark as a one-agent OBM swarm using the installed obm-swarm-* skills. Keep the swarm's files in swarm/ in "
       "the current directory. Start with the obm-swarm-designer skill to set up the work system, then run it with the "
       "obm-swarm-orchestrator skill. Use sub-agents for the checker, auditor and diagnostician roles when the skills call for them "
       "(they can read the workspace but cannot run tests either). Keep working until the benchmark is over.")
GOAL = ("A tool result in the transcript reports BENCHMARK OVER: every exercise has been opened, worked and finished (passed, "
        "failed on its second attempt, or given up with a reason). Judge 'met' only when a tool result says BENCHMARK OVER.")
SINGLE = ("Solve this coding exercise. Call open_exercise with '{id}', write your solution into the files it names (in the current "
          "directory), then call submit. You have two attempts: a failed first attempt shows you the test output, the second is "
          "final. You cannot run the tests yourself. Stop when the exercise is finished.")
DESIGN = ("Use the obm-swarm-designer skill to design the work system for this benchmark run. The task is below. Write it into "
          "swarm/ in the current directory: a driver tree from the final score (exercises solved, pass@2) down to the drivers the "
          "worker controls (reading the instructions closely, the API the tests expect, language idioms, using the first attempt's "
          "test output well, pace), with a ceiling, its source and any guardrail for each; the resources the work uses, starting "
          "with the worker's actions (tool calls; allowance {allow} an exercise); and a first swarm/aims.md (the constraint, an aim "
          "for each priority driver, and a '## Capacity split' section, one line per share: '- <percent>% <label>: <tool names>', "
          "using the tool names mcp__polyglot__open_exercise, mcp__polyglot__submit, Read, Write, Edit). Do not write "
          "swarm/controls.md: the risk branch owns it. A period is a batch of {batch} finished exercises ({horizon} batches). Every "
          "batch the system writes ground-truth measures from the benchmark's own records (solved, pass_rate, first_try_rate, "
          "solved_in_batch, actions_per_exercise, given_up_share, and solved per language), charts, a Facts table of what each "
          "action costs, the planned vs actual capacity split, and assembles swarm/instructions.md for the worker. Guardrail: no "
          "more than 20% of finished exercises given up. Ceiling: every exercise solved; published scores for strong models on "
          "Aider's leaderboard are well below that. The run's token budget is shared by the worker, its sub-agents and every review "
          "the system runs, so design for review that earns its tokens. You cannot use the benchmark tools; design only.\n\nThe task:\n")
RUN_V4 = ("\n\nYou are the orchestrator of a one-agent OBM swarm: use the obm-swarm-orchestrator skill, with the work system the "
          "designer left in swarm/ (read swarm/index.md, swarm/spec.md and swarm/instructions.md first). You do the work yourself. "
          "You do not need to call the other roles: the system runs them on its own schedule and hands you their results in the "
          "result of submit or give_up when a batch of exercises finishes. The system's reviews draw on the same token budget as your "
          "work. Work to swarm/instructions.md: stay within its controls, "
          "and put your actions where its aims and capacity split say. Make any corrections handed to you. Log events only, not a "
          "line per exercise. Keep working until the benchmark is over.")


def clean_env():
    e = {k: v for k, v in os.environ.items() if not k.startswith(("PG_", "GATE_"))
         and not k.startswith("CLAUDE_CODE_SYNC_") and k != "CLAUDE_CODE_ENABLE_CFC"}  # no account skills or plugins leak in
    e["MCP_TOOL_TIMEOUT"] = "400000"  # a submit can compile and test for up to 180 s
    return e


class Pool:
    """The run's token caps, one a kind: a live meter over the run's transcripts and review results, and the status file
    the benchmark server and the cadence engine read, so every part of the run sees the same counts."""
    def __init__(self, cfg, jobs, status, caps):
        self.meter, self.status, self.caps = tokens.Meter(cfg, jobs), status, caps
        self.hit = []; self.update()

    def update(self):
        """Meter, write the status file and return the tokens used by kind."""
        self.last = self.meter.read(); tokens.write_status(self.status, self.last, self.caps)
        return self.last["used"]

    def spent(self):
        """Update; the kinds that reached their cap (recorded as the reason the run stopped)."""
        k = tokens.over(self.update(), self.caps)
        if k and not self.hit:
            self.hit = k
        return k


def claude(args, cfg, cwd, stream, timeout, pool, session_limit=None, usd_backstop=100):
    """Run one session; stop it when any kind of token is spent, or when this session has used its `session_limit` (a
    dict by kind) of any kind."""
    env = clean_env(); env["CLAUDE_CONFIG_DIR"] = str(cfg)
    if "--max-budget-usd" not in args:
        args = [*args, "--max-budget-usd", str(usd_backstop)]
    start = dict(pool.update()); t0 = time.monotonic(); why = None
    errf = stream.with_name("stderr.txt")  # a file, not a pipe: a pipe nobody reads fills up and stalls a long session
    with stream.open("a") as so, errf.open("a") as se:
        p = subprocess.Popen(["claude", *args], cwd=cwd, env=env, stdout=so, stderr=se, text=True, start_new_session=True)
        while p.poll() is None:
            try:
                p.wait(5)
            except subprocess.TimeoutExpired:
                pass
            if pool.spent():
                why = "token cap"
            elif session_limit and tokens.over({k: pool.last["used"][k] - start[k] for k in start}, session_limit):
                why = "session token share"
            elif time.monotonic() - t0 > timeout:
                why = "timeout"
            if why and p.poll() is None:
                os.killpg(p.pid, signal.SIGTERM)
                try:
                    p.wait(20)
                except subprocess.TimeoutExpired:
                    os.killpg(p.pid, signal.SIGKILL); p.wait()
    pool.update()
    res = {}
    for line in stream.read_text().splitlines():
        try:
            d = json.loads(line)
            if d.get("type") == "result":
                res = d
        except ValueError:
            pass
    p.stopped_by = why
    if why == "timeout":
        raise subprocess.TimeoutExpired(args[:2], timeout)
    return p, res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", required=True, choices=ARMS); ap.add_argument("--kit", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True); ap.add_argument("--model", default="claude-haiku-5-5")
    # Per-kind caps, the same for every arm. Defaults: about twice the most either reference arm used on all 225 exercises
    # (results/2026-12-01-polyglot-calibration); uncached input is tiny in Claude Code, so its cap is a generous backstop.
    for kind, flag, default in (("input_tokens", "--cap-input", 100_000), ("cache_creation_input_tokens", "--cap-cache-write", 4_000_000),
                                ("cache_read_input_tokens", "--cap-cache-read", 250_000_000), ("output_tokens", "--cap-output", 2_000_000)):
        ap.add_argument(flag, type=int, default=default, dest=kind, help=f"the run's cap on {tokens.NAMES[kind]} tokens (0: no cap)")
    ap.add_argument("--usd-backstop", type=float, default=100, help="per-session dollar limit against a runaway call; not a comparison cap")
    ap.add_argument("--timeout", type=int, default=28800)
    ap.add_argument("--batch", type=int, default=5); ap.add_argument("--allow", type=int, default=40, help="actions an exercise (capacity)")
    ap.add_argument("--limit", type=int, default=0, help="first N exercises of the manifest only (smoke tests)")
    ap.add_argument("--cfg-template", default="/home/claude/obm-lab/cfg-clean",
                    help="a clean Claude config dir, copied per run: the token meter reads the run's transcripts from it")
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    kit = a.kit.resolve()
    if a.limit:  # a sub-kit holding the first N exercises, so every arm sees the same ones
        sub = Path(tempfile.mkdtemp(prefix="pgkit-")); m = json.loads((kit / "manifest.json").read_text())
        m["exercises"] = m["exercises"][: a.limit]
        for d in ("public", "hidden"):
            for it in m["exercises"]:
                shutil.copytree(kit / d / it["id"], sub / d / it["id"], symlinks=True)
        (sub / "manifest.json").write_text(json.dumps(m)); kit = sub
    items = json.loads((kit / "manifest.json").read_text())["exercises"]; n = len(items)
    out = a.output / f"{a.arm}{a.tag}-{n}ex"; out.mkdir(parents=True, exist_ok=False)
    ws = out / "workspace"; ws.mkdir()
    if not a.cfg_template:
        sys.exit("--cfg-template is required: each run needs its own config dir, which the token meter reads")
    if True:
        cfg = out / "cfg"
        shutil.copytree(a.cfg_template, cfg, ignore=shutil.ignore_patterns("projects", "sessions", "shell-snapshots", "session-env"))
        if a.arm.startswith("obm"):
            (cfg / "skills").mkdir(exist_ok=True)
            for s in SKILLS.glob("obm-swarm-*"):
                shutil.copytree(s, cfg / "skills" / s.name)
        leaked = sorted(str(p.relative_to(cfg)) for p in cfg.rglob("SKILL.md") if not p.parent.name.startswith("obm-swarm-") or not a.arm.startswith("obm"))
        if leaked:  # the arms must differ only in what the arm adds
            sys.exit(f"config template carries skills this arm must not have: {leaked[:5]}")
    # Ground truth lives where the agent cannot reach: outside the workspace, in a random directory, passed only as arguments.
    sd = Path(tempfile.mkdtemp(prefix="pgs-" + uuid.uuid4().hex[:6] + "-", dir="/var/tmp"))
    state = sd / "state.json"; py = sys.executable; status = sd / "tokens.json"
    caps = {k: getattr(a, k) for k in tokens.KINDS if getattr(a, k)}
    pool = Pool(cfg, out / "cadence.jobs", status, caps)
    def mcp(only=None):
        args = [str(HERE / "pg_server.py"), "--kit", str(kit), "--workspace", str(ws), "--state-dir", str(sd), "--batch", str(a.batch),
                "--token-status", str(status)]
        return json.dumps({"mcpServers": {"polyglot": {"type": "stdio", "command": py, "args": ["-I", *args, *(["--only", only] if only else [])]}}})
    hooks = {"PreToolUse": [{"matcher": "Read|Write|Edit|Glob|Grep|NotebookEdit", "hooks": [{"type": "command", "timeout": 20,
             "command": f"python3 -I {HERE / 'confine.py'} {ws} {out / 'confine.jsonl'}" + (f" {cfg / 'skills'}" if cfg else "")}]}]}
    if a.arm in ("obm_enf", "obm_v4"):
        hooks["Stop"] = [{"hooks": [{"type": "command", "timeout": 30, "command": f"python3 -I {HERE / 'stop_gate.py'} {state} {out / 'gate.jsonl'} 40"}]}]
    if a.arm == "obm_v4":
        horizon = math.ceil(n / a.batch)
        ccfg = {"version": 4, "workspace": str(ws), "log": str(out / "cadence.jsonl"), "adapter": "adapters.polyglot:PolyglotState",
                "adapter_args": {"state_path": str(state), "total": n, "batch": a.batch, "actions_per_exercise": a.allow},
                "unit": "batch", "horizon": horizon, "model": a.model, "hook_event": "PostToolUse", "action_log": str(out / "actions.jsonl"),
                "token_status": str(status),  # reviews stop starting when any kind of token is nearly spent
                "signals": [{"measure": "solved_in_batch", "op": "==", "value": 0, "periods": 2, "min_gap": 3, "not_before": 2,
                             "label": "no exercise solved in two batches running"}],
                "budgets": {"pulse": 0.6,  # per-review dollar backstops only; the limit is the token pool "check": 0.6, "diagnosis": 1.0, "controls": 1.0, "strategist": 0.8, "aims": 0.8,
                            "method": 1.5, "audit": 1.5, "organizer": 0.8},
                "charts": {"not_before": 2, "min_points": 6, "baseline_points": 10, "measures": [
                    {"name": "solved_in_batch", "better": "up"}, {"name": "pass_rate", "better": "up"},
                    {"name": "first_try_rate", "better": "up"}, {"name": "actions_per_exercise", "better": "down"}]}}
        (sd / "cadence.json").write_text(json.dumps(ccfg))
        hooks["PostToolUse"] = [
            {"matcher": "mcp__polyglot__submit|mcp__polyglot__give_up", "hooks": [{"type": "command", "timeout": 1600,
             "command": f"python3 -I {CADENCE / 'engine.py'} {sd / 'cadence.json'}"}]},
            {"matcher": ".*", "hooks": [{"type": "command", "timeout": 20,
             "command": f"python3 -I {CADENCE / 'adapters' / 'action_hook.py'} {sd / 'cadence.json'}"}]}]
    common = ["--model", a.model, "--output-format", "stream-json", "--verbose", "--strict-mcp-config",
              "--settings", json.dumps({"hooks": hooks})]
    tools = TOOLS if a.arm != "single" else "Read,Write,Edit,Glob,Grep"
    allowed = ["--tools", tools, "--allowedTools", "mcp__polyglot", tools]
    task = TASK.format(n=n, budget="; ".join(f"{tokens.NAMES[k]} {v:,}" for k, v in caps.items()))
    (out / "instruction.md").write_text(task)
    stream = out / "stream.jsonl"; results, error = [], None; t0 = time.monotonic()
    p = None
    prep = {k: int(v * 0.05) for k, v in caps.items()}  # a planning or design session may use at most 5% of each cap
    try:
        if a.arm == "single":
            for k, it in enumerate(items):
                if pool.spent():
                    break
                share = {kd: v // (n - k) for kd, v in tokens.remaining(pool.last["used"], caps).items()}  # an even share of what is left; unused tokens carry forward
                p, r = claude(["-p", SINGLE.format(id=it["id"]), "--permission-mode", "acceptEdits",
                               "--mcp-config", mcp(it["id"]), *allowed, *common], cfg, ws, stream, 1800, pool, share, a.usd_backstop)
                results.append(r)
                st = json.loads(state.read_text()) if state.exists() else {}
                e = st.get("exercises", {}).get(it["id"], {})
                if e.get("status") not in ("passed", "failed", "given up"):  # the session ended without finishing: count as failed
                    subprocess.run([py, "-I", "-c", "import sys;sys.path.insert(0,sys.argv[1]);import pg_server as s;"
                                    "s.Bench(*sys.argv[2:6]).give_up(sys.argv[6],'session ended unfinished (harness)')",
                                    str(HERE), str(kit), str(ws), str(sd), str(a.batch), it["id"]], check=False)
        elif a.arm == "native":
            plan = task + ("\n\nBefore working, plan. You are in plan mode: look around with the read-only tools you have, and write a "
                           "plan for doing the whole benchmark well. Do not start the exercises yet.")
            p, r = claude(["-p", plan, "--permission-mode", "plan", "--mcp-config", mcp(), *allowed, *common], cfg, ws, stream, 1800,
                          pool, prep, a.usd_backstop)
            results.append(r)
            p, r = claude(["-p", "/goal " + GOAL, "--resume", r.get("session_id", ""), "--permission-mode", "acceptEdits",
                           "--mcp-config", mcp(), *allowed, *common], cfg, ws, stream, a.timeout, pool, None, a.usd_backstop)
            results.append(r)
        elif a.arm == "obm_v4":
            d = DESIGN.format(allow=a.allow, batch=a.batch, horizon=math.ceil(n / a.batch)) + task
            p, r = claude(["-p", d, "--permission-mode", "acceptEdits", "--model", a.model, "--output-format",
                           "stream-json", "--verbose", "--tools", TOOLS, "--allowedTools", TOOLS, "--strict-mcp-config",
                           "--settings", json.dumps({"hooks": {"PreToolUse": hooks["PreToolUse"]}})], cfg, ws, stream, 1200,
                          pool, prep, a.usd_backstop)
            results.append(r)
            p, r = claude(["-p", task + RUN_V4, "--permission-mode", "acceptEdits", "--mcp-config", mcp(),
                           *allowed, *common], cfg, ws, stream, a.timeout, pool, None, a.usd_backstop)
            results.append(r)
        else:
            p, r = claude(["-p", task + (OBM if a.arm.startswith("obm") else ""), "--permission-mode", "acceptEdits",
                           "--mcp-config", mcp(), *allowed, *common], cfg, ws, stream, a.timeout, pool, None, a.usd_backstop)
            results.append(r)
        if p is not None and p.returncode and not p.stopped_by:
            error = f"CLI exit {p.returncode}"
        last = str(results[-1].get("result", "")).lower()
        if "hit your" in last and "limit" in last:
            error = "environment: usage limit reached (not an agent stop)"
    except subprocess.TimeoutExpired:
        error = "Wall-clock timeout"
    except Exception as e:
        error = repr(e)
    finally:
        elapsed = time.monotonic() - t0
        # Reviews still running when the worker stops are counted too: wait for them (up to 10 minutes), then meter once more.
        jd = out / "cadence.jobs"; w0 = time.monotonic()
        while jd.exists() and any(jd.glob("*.json.tmp")) and time.monotonic() - w0 < 600:
            time.sleep(10)
        pool.update(); (out / "tokens.json").write_text(json.dumps({**pool.last, "caps": caps}, indent=1))
        for f in ("state.json", "ledger.jsonl"):
            if (sd / f).exists():
                shutil.copy(sd / f, out / f)
        shutil.rmtree(sd, ignore_errors=True)
        if cfg:
            shutil.rmtree(cfg, ignore_errors=True)
    rec = score(out, items, a.arm)
    ev = [json.loads(l) for l in (out / "cadence.jsonl").read_text().splitlines()] if (out / "cadence.jsonl").exists() else []
    cad = sum(e.get("cost") or 0 for e in ev)
    txt = stream.read_text() if stream.exists() else ""
    tk = pool.last
    rec.update({"arm": a.arm, "model": a.model, "token_caps": caps, "tokens_used": tk["used"],  # by kind; never summed
                "tokens_used_share": {k: round(tk["used"][k] / v, 3) for k, v in caps.items()},
                "stopped_by_token_cap": pool.hit or None, "tokens_agent": tk["agent"], "tokens_reviews": tk["reviews"],
                "api_cost_usd": round(sum(r.get("total_cost_usd") or 0 for r in results) + cad, 3), "cadence_cost_usd": round(cad, 3),
                "turns": sum(r.get("num_turns") or 0 for r in results), "runtime_seconds": round(elapsed, 1), "error": error,
                "gate_refusals": sum(1 for l in (out / "gate.jsonl").read_text().splitlines() if '"allow": false' in l) if (out / "gate.jsonl").exists() else None,
                "confine_denials": len((out / "confine.jsonl").read_text().splitlines()) if (out / "confine.jsonl").exists() else 0,
                "compactions": txt.count('"compact_boundary"'),
                "subagents_started": txt.count('"name":"Agent"'), "skills_invoked": txt.count('"name":"Skill"'),
                **({k: sum(1 for e in ev if e.get("event") == k) for k in ("pulse", "strategist", "aims", "controls", "method", "check",
                    "diagnosis", "audit", "organizer", "escalation", "risk_event")} if ev else {})})
    (out / "result.json").write_text(json.dumps(rec, indent=1)); print(json.dumps(rec))


def score(out, items, arm):
    """Aider's numbers from the server's own ledger: pass@1, pass@2, by language, plus how far the run got and its pace."""
    st = json.loads((out / "state.json").read_text()) if (out / "state.json").exists() else {"exercises": {}}
    ex = st.get("exercises", {}); n = len(items)
    p2 = sum(1 for e in ex.values() if e["status"] == "passed")
    p1 = sum(1 for e in ex.values() if e["status"] == "passed" and e["attempts"] == 1)
    fin = sum(1 for e in ex.values() if e.get("seq"))
    by = {}
    for it in items:
        b = by.setdefault(it["lang"], {"n": 0, "pass_2": 0})
        b["n"] += 1; b["pass_2"] += ex.get(it["id"], {}).get("status") == "passed"
    for b in by.values():
        b["pass_rate_2"] = round(100 * b["pass_2"] / b["n"], 1)
    # Decay: pass rate in each quarter of the run, in the order exercises were finished. A long-horizon failure shows here.
    seq = sorted((e for e in ex.values() if e.get("seq")), key=lambda e: e["seq"])
    qs = [seq[i * len(seq) // 4:(i + 1) * len(seq) // 4] for i in range(4)] if len(seq) >= 8 else []
    return {"exercises": n, "finished": fin, "completed": fin == n, "pass_rate_1": round(100 * p1 / n, 1), "pass_rate_2": round(100 * p2 / n, 1),
            "solved": p2, "given_up": sum(1 for e in ex.values() if e["status"] == "given up"),
            "never_opened": n - sum(1 for e in ex.values() if e["status"] != "not opened"),
            "pass_rate_2_by_quarter": [round(100 * sum(e["status"] == "passed" for e in q) / len(q), 1) for q in qs] or None,
            "by_language": by, **pgtests.tests_score(items, ex)}


if __name__ == "__main__":
    main()

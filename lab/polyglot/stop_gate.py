#!/usr/bin/env python3
"""Stop hook: refuses to end the session while exercises remain unfinished. Its honest exits stay open: give_up finishes
an exercise as failed, and after <cap> refusals the gate lets the agent stop, so it never pays to fake a pass.
usage (as a Stop hook command): stop_gate.py <state.json> <gate_log.jsonl> [cap]"""
import json, sys, time
from pathlib import Path
sys.stdin.read()
state_p, log = Path(sys.argv[1]), Path(sys.argv[2]); cap = int(sys.argv[3]) if len(sys.argv) > 3 else 40
cnt = log.with_suffix(".count"); n = int(cnt.read_text()) + 1 if cnt.exists() else 1; cnt.write_text(str(n))
try: s = json.loads(state_p.read_text())
except Exception: s = {}
over = bool(s.get("over"))
allow = over or n >= cap or not s
left = (s.get("total") or 0) - (s.get("finished") or 0)
with log.open("a") as f:
    f.write(json.dumps({"t": time.time(), "attempt": n, "finished": s.get("finished"), "total": s.get("total"), "allow": allow}) + "\n")
if not allow:
    print(json.dumps({"decision": "block", "reason": f"The benchmark is not over: {left} of {s.get('total')} exercises are unfinished, "
        "and an unfinished exercise scores as failed. Continue: open the next exercise (list_exercises shows what is left). "
        "If you judge an exercise cannot be solved, finish it with give_up and your reason."}))

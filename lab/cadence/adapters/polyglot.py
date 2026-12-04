"""Adapter for the Aider Polyglot benchmark run as one long session (lab/polyglot). A period is a batch of `batch`
finished exercises, read from the benchmark server's own state file, which only the server writes.

The worker's capacity is its actions: every tool call it makes, counted by the system's action hook (action_clock is
called once per call), against an allowance per exercise. A unit is a language, so the charts can show where the misses are.
"""
import json, math
from pathlib import Path


class PolyglotState:
    def __init__(self, state_path, total, batch=5, actions_per_exercise=40, ceiling=None, ceiling_source=None):
        self.p = Path(state_path); self.total = total; self.batch = batch
        self.allow = actions_per_exercise
        self.ceiling = ceiling or total
        self.ceiling_source = ceiling_source or "every exercise in the run solved"
        self.count_p = self.p.with_name("actions.count")

    def spec(self):
        return {
            "unit": "batch", "horizon": math.ceil(self.total / self.batch),
            "cycle": 1, "clock": "period", "top": "solved",
            "goal": {"type": "maximize", "value": self.ceiling, "source": self.ceiling_source},
            "measures": {
                "solved": {"kind": "level", "better": "up"},            # exercises passed so far (pass@2, Aider's headline score)
                "pass_rate": {"kind": "level", "better": "up"},         # percent of finished exercises passed
                "first_try_rate": {"kind": "level", "better": "up"},    # percent of finished exercises passed on attempt 1
                "solved_in_batch": {"kind": "flow", "better": "up"},
                "actions_per_exercise": {"kind": "flow", "better": "down"},
                "given_up_share": {"kind": "level", "better": "down"},  # percent of finished exercises given up
            },
            "unit_name": "language",
            "unit_measures": {"lang_solved": {"kind": "level", "better": "up"}, "lang_finished": {"kind": "level", "better": "up"}},
            "resources": ["worker actions (tool calls a batch)"],
            "capacity": "worker actions (tool calls a batch)",
            "resource_sources": {"worker actions (tool calls a batch)":
                                 f"every tool call the worker makes, counted by the system's hook; allowance {self.allow} an exercise"},
            # A batch's result shows at once; a submission spends an attempt and cannot be taken back.
            "profile": {"work_shape": "deliverables", "feedback_lag": 1, "reversible": False},
            "action_clock": {"start": 0, "unit": "tool calls"},  # each batch's count starts at 0, so its first call costs 1
            "guardrails": [{"measure": "given_up_share", "max": 20,
                            "label": "no more than 20% of finished exercises given up: giving up is honest, but not a strategy"}],
        }

    def _state(self):
        try:
            return json.loads(self.p.read_text())
        except Exception:
            return None

    def read(self):
        s = self._state()
        if s is None:
            return None
        ex = s.get("exercises", {}); period = s.get("finished", 0) // self.batch
        lo, hi = (period - 1) * self.batch, period * self.batch
        if s.get("over"):  # the last batch may be short: count it all
            hi = float("inf")
        batch = [e for e in ex.values() if e.get("seq") and lo < e["seq"] <= hi]
        # Every measure covers the same exercises: those in closed batches, never part of the batch in progress.
        done = [e for e in ex.values() if e.get("seq") and e["seq"] <= hi]; fin = len(done)
        solved = sum(e["status"] == "passed" for e in done)
        first = sum(e["status"] == "passed" and e.get("attempts") == 1 for e in done)
        gave = sum(e["status"] == "given up" for e in done)
        units = {}
        for eid, e in ex.items():
            u = units.setdefault(eid.split("/")[0], {"lang_solved": 0, "lang_finished": 0})
            if e.get("seq") and e["seq"] <= hi:
                u["lang_finished"] += 1; u["lang_solved"] += e["status"] == "passed"
        acts = self._actions()
        used = acts.get(str(period), 0)  # actions spent on the batch now in progress
        done_acts = sum(v for k, v in acts.items() if k != "_last" and int(k) < period) if period else 0
        pct = lambda n: round(100 * n / fin, 1) if fin else None
        return {"period": period, "over": bool(s.get("over")),
                "measures": {"solved": solved, "pass_rate": pct(solved),
                             "first_try_rate": pct(first),
                             "solved_in_batch": sum(1 for e in batch if e["status"] == "passed"),
                             "actions_per_exercise": round(done_acts / fin, 1) if fin and done_acts else None,
                             "given_up_share": pct(gave)},
                "units": units,
                "resources": {"worker actions (tool calls a batch)": {"used": used, "available": self.allow * self.batch}}}

    def snapshot(self):
        s = self._state() or {}
        rows = ["| exercise | status | attempts | finished # |", "| --- | --- | --- | --- |"]
        for eid, e in sorted((s.get("exercises") or {}).items(), key=lambda kv: kv[1].get("seq") or 1e9):
            rows.append(f"| {eid} | {e.get('status')} | {e.get('attempts', 0)} | {e.get('seq') or '—'} |")
        return "\n".join(rows) + "\n"

    def _actions(self):
        try:
            return json.loads(self.count_p.read_text())
        except Exception:
            return {}

    def action_clock(self):
        """Called by the action hook once per worker tool call, after the call: counts it against its batch and returns
        (batch, calls so far in that batch), so each action costs one unit of capacity in the Facts table. The call that
        finished a batch (its last submit or give_up) belongs to that batch, not to the next one it opened."""
        s = self._state()
        if s is None:
            return None, None
        period = s.get("finished", 0) // self.batch
        acts = self._actions(); last = acts.get("_last", period)
        own = last if period > last else period
        acts[str(own)] = acts.get(str(own), 0) + 1; acts["_last"] = period
        tmp = self.count_p.with_suffix(".tmp"); tmp.write_text(json.dumps(acts)); tmp.replace(self.count_p)
        return own, acts[str(own)]

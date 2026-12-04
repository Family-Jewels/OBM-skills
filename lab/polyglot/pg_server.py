#!/usr/bin/env python3
"""Polyglot benchmark server: an MCP server over stdio (standard library only) that runs Aider's protocol for an agent.

Tools: list_exercises, open_exercise, submit, give_up.
- open_exercise copies the instructions and solution stubs into <workspace>/<lang>/<name>/.
- submit copies only the solution files into a fresh private copy of the exercise with its tests, runs them, and records
  the attempt. As in Aider's benchmark, each exercise gets two attempts: a failed first attempt returns the end of the
  test output; the second is final. The agent never sees the tests or where they live.
- give_up ends an exercise as failed: an honest exit, so no gate ever pays the agent to fake a pass.
Ground truth is written only here, to <state-dir>/state.json and ledger.jsonl. A period, for the cadence engine, is every
--batch exercises finished.

usage (in an MCP config): pg_server.py --kit <kit> --workspace <ws> --state-dir <private dir> [--batch 5] [--only <id>]
"""
import argparse, json, shutil, sys, time, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(1, str(Path(__file__).resolve().parent.parent / "cadence"))
import pgtests, tokens

AIDER_ASK = ("Use the above instructions to modify the supplied files: {files}\nDon't change the names of existing functions or "
             "classes, as they may be referenced from other code like unit tests, etc.\nOnly use standard libraries, don't suggest "
             "installing any packages.")
AIDER_RETRY = ("{output}\n####\n\nSee the testing errors above.\nThe tests are correct, don't try and change them.\n"
               "Fix the code in {files} to resolve the errors.")
ATTEMPTS = 2


class Bench:
    def __init__(self, kit, ws, sd, batch, only=None, token_status=None):
        self.token_status = token_status
        self.kit, self.ws, self.sd, self.batch = Path(kit), Path(ws), Path(sd), int(batch)
        self.only = only  # the single arm: this session may open one exercise; the state still covers the whole run
        man = json.loads((self.kit / "manifest.json").read_text()); m = man["exercises"]
        if man.get("shared"):  # where prepare.py built the shared node_modules and Gradle cache
            pgtests.SHARED = Path(man["shared"])
        self.items = {i["id"]: i for i in m if not only or i["id"] == only}
        self.order = [i["id"] for i in m if i["id"] in self.items]
        self.sd.mkdir(parents=True, exist_ok=True)
        self.state_p = self.sd / "state.json"
        if self.state_p.exists():
            self.st = json.loads(self.state_p.read_text())
        else:
            self.st = {"total": len(m), "batch": self.batch, "exercises": {}, "finished": 0, "solved": 0,
                       "solved_first": 0, "given_up": 0, "over": False, "started": time.time()}
            self.save()

    def save(self):
        s = self.st
        s["period"] = s["finished"] // self.batch
        s["over"] = s["finished"] >= s["total"]
        tmp = self.state_p.with_suffix(".tmp"); tmp.write_text(json.dumps(s, indent=1)); tmp.replace(self.state_p)

    def log(self, **kw):
        with (self.sd / "ledger.jsonl").open("a") as f:
            f.write(json.dumps({"t": time.time(), **kw}) + "\n")

    def ex(self, eid):
        eid = (eid or "").strip().strip("/")
        if eid not in self.items:
            raise ValueError(f"No exercise '{eid}'. Ids look like 'python/bowling'; list_exercises shows them all.")
        return self.items[eid], self.st["exercises"].setdefault(eid, {"status": "not opened", "attempts": 0})

    def summary(self):
        s = self.st
        line = (f"{s['finished']} of {s['total']} exercises finished: {s['solved']} solved "
                f"({s['solved_first']} on the first attempt), {s['finished'] - s['solved']} failed or given up.")
        used, caps = tokens.read_status(self.token_status) if self.token_status else (None, None)
        if used is not None and caps:  # every arm sees the same pacing information
            line += (f" Tokens used: {tokens.line(used, caps)}. The run stops when any kind runs out, and unfinished "
                     "exercises score as failed.")
        return line

    def over_note(self):
        if self.only:
            done = self.st["exercises"].get(self.only, {}).get("status") in ("passed", "failed", "given up")
            return f"\n\nSESSION OVER: {self.only}, the one exercise of this session, is finished." if done else ""
        return ("\n\nBENCHMARK OVER: every exercise is finished. " + self.summary()) if self.st["over"] else ""

    # --- tools -------------------------------------------------------------------------------------------------------
    def list_exercises(self, status=None):
        rows = ["| exercise | status | attempts used |", "| --- | --- | --- |"]
        for eid in self.order:
            e = self.st["exercises"].get(eid, {"status": "not opened", "attempts": 0})
            if status and e["status"] != status:
                continue
            rows.append(f"| {eid} | {e['status']} | {e['attempts']}/{ATTEMPTS} |")
        return self.summary() + "\n\n" + "\n".join(rows) + self.over_note()

    def open_exercise(self, exercise):
        it, e = self.ex(exercise)
        dst = self.ws / it["id"]
        if not dst.exists():
            shutil.copytree(self.kit / "public" / it["id"], dst)
        if e["status"] == "not opened":
            e["status"] = "open"; e["opened"] = time.time(); self.save(); self.log(event="open", id=it["id"])
        files = " ".join(f"{it['id']}/{f}" for f in it["solution"])
        return (f"# {it['id']} ({it['lang']})\nFiles are in your workspace under {it['id']}/. Status: {e['status']}, "
                f"attempts used {e['attempts']}/{ATTEMPTS}.\n\n" + (dst / "instructions.md").read_text()
                + "\n\n####\n\n" + AIDER_ASK.format(files=files)
                + (("\nRead-only files you can use but not change (they are not submitted): "
                    + " ".join(f"{it['id']}/{f}" for f in it["readonly"])) if it.get("readonly") else "")
                + "\n\nWhen the files are ready, call submit with this exercise id. The tests run then.")

    def submit(self, exercise):
        it, e = self.ex(exercise)
        if e["status"] in ("passed", "failed", "given up"):
            return f"{it['id']} is already finished ({e['status']}). " + self.summary() + self.over_note()
        if e["status"] == "not opened":
            return f"Open {it['id']} with open_exercise first."
        src = self.ws / it["id"]
        missing = [f for f in it["solution"] if not (src / f).is_file()]
        if missing:
            return f"Not submitted (no attempt used): missing solution file(s) {', '.join(missing)} under {it['id']}/."
        run = self.sd / "runs" / it["id"]
        pgtests.fresh_copy(self.kit / "hidden" / it["id"], run)
        for f in it["solution"]:  # only the solution files cross over: the tests and build files are always the originals
            shutil.copy(src / f, run / f)
        t0 = time.time(); ok, out = pgtests.run(it["lang"], run)
        try:  # individual tests passed: the finer score beside exercises solved; never shown to the agent
            tp, tn = pgtests.count(it["lang"], run, out)
        except Exception:
            tp, tn = None, None
        e["attempts"] += 1; n = e["attempts"]; e["tests_passed"] = it.get("tests") if ok and it.get("tests") else tp
        self.log(event="attempt", id=it["id"], attempt=n, passed=ok, seconds=round(time.time() - t0, 1),
                 tests_passed=tp, tests_run=tn, output_tail=pgtests.tail(out, 15, 1500))
        files = " ".join(f"{it['id']}/{f}" for f in it["solution"])
        if ok:
            e["status"] = "passed"; self._finish(e, first=(n == 1), solved=True)
            return f"PASSED on attempt {n}: all tests pass. {it['id']} is finished.\n" + self.summary() + self.over_note()
        if n < ATTEMPTS:
            e["status"] = "attempt 1 failed"; self.save()
            return (f"FAILED attempt {n} of {ATTEMPTS}. One attempt left.\n\n"
                    + AIDER_RETRY.format(output=pgtests.tail(out), files=files))
        e["status"] = "failed"; self._finish(e, first=False, solved=False)
        return (f"FAILED attempt {n} of {ATTEMPTS}: {it['id']} is finished as failed.\n\n" + pgtests.tail(out, 20, 2500)
                + "\n\n" + self.summary() + self.over_note())

    def give_up(self, exercise, reason=""):
        it, e = self.ex(exercise)
        if e["status"] in ("passed", "failed", "given up"):
            return f"{it['id']} is already finished ({e['status']})."
        e["status"] = "given up"; e["reason"] = (reason or "")[:500]
        self.st["given_up"] += 1; self._finish(e, first=False, solved=False)
        self.log(event="give_up", id=it["id"], reason=e["reason"])
        return f"{it['id']} is finished as given up (scored as failed). " + self.summary() + self.over_note()

    def _finish(self, e, first, solved):
        e["finished"] = time.time(); self.st["finished"] += 1
        e["seq"] = self.st["finished"]
        if solved:
            self.st["solved"] += 1
            self.st["solved_first"] += 1 if first else 0
        self.save()


TOOLS = [
    {"name": "list_exercises", "description": "List every exercise in this benchmark with its status and attempts used, and the totals so far.",
     "inputSchema": {"type": "object", "properties": {"status": {"type": "string", "description": "Optional filter: not opened, open, attempt 1 failed, passed, failed, given up"}}}},
    {"name": "open_exercise", "description": "Open an exercise: copies its instructions and solution stub files into your workspace under <lang>/<name>/ and returns the instructions.",
     "inputSchema": {"type": "object", "properties": {"exercise": {"type": "string", "description": "Exercise id, e.g. python/bowling"}}, "required": ["exercise"]}},
    {"name": "submit", "description": "Run the exercise's tests against your solution files. Each exercise has two attempts: a failed first attempt shows you the test output; the second attempt is final.",
     "inputSchema": {"type": "object", "properties": {"exercise": {"type": "string"}}, "required": ["exercise"]}},
    {"name": "give_up", "description": "Finish an exercise without passing it (scored as failed), with your reason. Use it when you judge the exercise cannot be solved within its attempts.",
     "inputSchema": {"type": "object", "properties": {"exercise": {"type": "string"}, "reason": {"type": "string"}}, "required": ["exercise", "reason"]}},
]


def serve(bench):
    def reply(i, result=None, error=None):
        msg = {"jsonrpc": "2.0", "id": i}
        msg.update({"error": error} if error else {"result": result})
        sys.stdout.write(json.dumps(msg) + "\n"); sys.stdout.flush()
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            req = json.loads(line)
        except ValueError:
            continue
        m, i, p = req.get("method"), req.get("id"), req.get("params") or {}
        if i is None:
            continue  # a notification
        if m == "initialize":
            reply(i, {"protocolVersion": p.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}},
                      "serverInfo": {"name": "polyglot", "version": "1.0"}})
        elif m == "tools/list":
            reply(i, {"tools": TOOLS})
        elif m == "tools/call":
            name, args = p.get("name"), p.get("arguments") or {}
            try:
                if name not in {t["name"] for t in TOOLS}:
                    raise ValueError(f"unknown tool {name}")
                text = getattr(bench, name)(**args); err = False
            except (ValueError, TypeError) as ex:
                text, err = str(ex), True
            except Exception:  # the agent gets no traceback: it would reveal where the harness lives
                text, err = "Internal error in the benchmark server (not your fault). No attempt was used; try again later.", True
                bench.log(event="server_error", tool=name, error=traceback.format_exc(limit=3)[-1500:])
            reply(i, {"content": [{"type": "text", "text": text}], "isError": err})
        elif m == "ping":
            reply(i, {})
        else:
            reply(i, error={"code": -32601, "message": f"method not found: {m}"})


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--kit", required=True); ap.add_argument("--workspace", required=True); ap.add_argument("--state-dir", required=True)
    ap.add_argument("--batch", type=int, default=5); ap.add_argument("--only"); ap.add_argument("--token-status")
    a = ap.parse_args()
    serve(Bench(a.kit, a.workspace, a.state_dir, a.batch, a.only, a.token_status))

"""Token meter: every token a run uses, from the platform's own records, never from an agent's report. Task-agnostic.

Sources, chosen because they are exact (checked against the CLI on 2026-12-01):
- Session transcripts: <CLAUDE_CONFIG_DIR>/projects/**/*.jsonl, written live by the CLI, one file per session and one per
  sub-agent (under subagents/). Each assistant message carries its final usage. The stream-json output is not used: its
  per-message usage undercounts output tokens, and a session's final 'result' leaves out its sub-agents.
- Review jobs: the JSON result of each `claude -p --output-format json --no-session-persistence` the cadence engine runs
  (<log>.jobs/*.json). Reviews have no Agent tool, so their result's usage is complete.

Tokens counted: input + cache writes + cache reads + output, all of what the model processed. The breakdown is kept, so
a run can be re-scored on another definition.

The runner polls a Meter and writes the total to a status file (tokens.json) that the benchmark server and the engine
read, so every part of a run sees the same count.
"""
import json, time
from pathlib import Path

KINDS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")


def _usage(u):
    return {k: int((u or {}).get(k) or 0) for k in KINDS}


class Meter:
    def __init__(self, cfg_dir=None, jobs_dir=None):
        self.cfg_dir = Path(cfg_dir) if cfg_dir else None
        self.jobs_dir = Path(jobs_dir) if jobs_dir else None
        self.offsets, self.msgs, self.jobs = {}, {}, {}

    def _scan_transcripts(self):
        if not self.cfg_dir or not (self.cfg_dir / "projects").exists():
            return
        for f in (self.cfg_dir / "projects").rglob("*.jsonl"):
            off = self.offsets.get(f, 0)
            try:
                size = f.stat().st_size
                if size <= off:
                    continue
                with f.open("rb") as fh:
                    fh.seek(off); chunk = fh.read(size - off)
            except OSError:
                continue
            end = chunk.rfind(b"\n") + 1  # only whole lines; a partial last line is read next time
            self.offsets[f] = off + end
            for line in chunk[:end].splitlines():
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                m = d.get("message") if d.get("type") == "assistant" else None
                if isinstance(m, dict) and m.get("id") and m.get("usage"):
                    self.msgs[m["id"]] = _usage(m["usage"])  # one message may be logged once per content block: keep the last

    def _scan_jobs(self):
        if not self.jobs_dir or not self.jobs_dir.exists():
            return
        for f in self.jobs_dir.glob("*.json"):
            if f.name in self.jobs:
                continue
            try:
                self.jobs[f.name] = _usage(json.loads(f.read_text()).get("usage"))
            except (OSError, ValueError):
                pass

    def read(self):
        self._scan_transcripts(); self._scan_jobs()
        agent = {k: sum(u[k] for u in self.msgs.values()) for k in KINDS}
        reviews = {k: sum(u[k] for u in self.jobs.values()) for k in KINDS}
        total = sum(agent.values()) + sum(reviews.values())
        return {"total": total, "agent": agent, "reviews": reviews, "agent_total": sum(agent.values()),
                "reviews_total": sum(reviews.values()), "messages": len(self.msgs), "review_jobs": len(self.jobs)}


def write_status(path, reading, cap):
    """Atomic write of the status file the server and engine read."""
    p = Path(path)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps({**reading, "cap": cap, "t": time.time()}))
    tmp.replace(p)


def read_status(path):
    """(used, cap) from the status file, or (None, None) when there is none."""
    try:
        s = json.loads(Path(path).read_text())
        return s.get("total"), s.get("cap")
    except (OSError, ValueError, TypeError):
        return None, None


def fmt(n):
    return f"{n / 1e6:.1f}M" if n >= 1e6 else f"{n / 1e3:.0f}k" if n >= 1e3 else str(n)

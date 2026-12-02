"""Token meter: every token a run uses, from the platform's own records, never from an agent's report. Task-agnostic.

Sources, chosen because they are exact (checked against the CLI on 2026-12-01):
- Session transcripts: <CLAUDE_CONFIG_DIR>/projects/**/*.jsonl, written live by the CLI, one file per session and one per
  sub-agent (under subagents/). Each assistant message carries its final usage. The stream-json output is not used: its
  per-message usage undercounts output tokens, and a session's final 'result' leaves out its sub-agents.
- Review jobs: the JSON result of each `claude -p --output-format json --no-session-persistence` the cadence engine runs
  (<log>.jobs/*.json). Reviews have no Agent tool, so their result's usage is complete.

Tokens are counted by kind, and the kinds are never added together: uncached input, cache writes, cache reads and output
are different things, billed at different rates. Cache reads in particular are what a well-run long session should have
most of, so a sum would mostly measure session length. Each kind has its own cap.

The runner polls a Meter and writes the total to a status file (tokens.json) that the benchmark server and the engine
read, so every part of a run sees the same count.
"""
import json, time
from pathlib import Path

KINDS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")
NAMES = {"input_tokens": "uncached input", "cache_creation_input_tokens": "cache writes",
         "cache_read_input_tokens": "cache reads", "output_tokens": "output"}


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
        return {"used": {k: agent[k] + reviews[k] for k in KINDS}, "agent": agent, "reviews": reviews,
                "messages": len(self.msgs), "review_jobs": len(self.jobs)}


def over(used, caps, frac=1.0):
    """The kinds whose use has reached `frac` of their cap. A kind with no cap never runs out."""
    return [k for k in KINDS if (caps or {}).get(k) and (used or {}).get(k, 0) >= caps[k] * frac]


def remaining(used, caps):
    """Tokens left of each capped kind."""
    return {k: max(caps[k] - used.get(k, 0), 0) for k in KINDS if caps.get(k)}


def write_status(path, reading, caps):
    """Atomic write of the status file the server and engine read."""
    p = Path(path)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps({**reading, "caps": caps, "t": time.time()}))
    tmp.replace(p)


def read_status(path):
    """(used, caps), each a dict by kind, from the status file, or (None, None) when there is none."""
    try:
        s = json.loads(Path(path).read_text())
        return s["used"], s["caps"]
    except (OSError, ValueError, TypeError, KeyError):
        return None, None


def fmt(n):
    return f"{n / 1e6:.1f}M" if n >= 1e6 else f"{n / 1e3:.0f}k" if n >= 1e3 else str(n)


def line(used, caps):
    """'uncached input 3k of 100k (3%), cache writes ...': one entry a kind, never a sum."""
    return ", ".join(f"{NAMES[k]} {fmt(used.get(k, 0))}" + (f" of {fmt(caps[k])} ({100 * used.get(k, 0) / caps[k]:.0f}%)" if caps.get(k) else "")
                     for k in KINDS)

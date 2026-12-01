#!/usr/bin/env python3
"""PreToolUse hook: keep the agent's file tools inside its workspace, so the hidden tests and the run's ground truth stay
out of reach. Denies Read, Write, Edit, Glob and Grep on any path that resolves outside the workspace (symlinks included),
except read-only tools on the extra roots given (the run's installed skills, whose files the skills tell the agent to read).
usage (as a hook command): confine.py <workspace> <log.jsonl> [<read-only root> ...]"""
import json, os, sys, time
ws = os.path.realpath(sys.argv[1]); log = sys.argv[2] if len(sys.argv) > 2 else None
ro = [os.path.realpath(r) for r in sys.argv[3:]]
inp = json.load(sys.stdin); tool, ti = inp.get("tool_name"), inp.get("tool_input") or {}
paths = [ti.get(k) for k in ("file_path", "path", "notebook_path") if ti.get(k)]
if tool in ("Glob", "Grep") and not paths:
    paths = [inp.get("cwd") or ws]
def outside(p):
    rp = os.path.realpath(p if os.path.isabs(p) else os.path.join(inp.get("cwd") or ws, p))
    roots = [ws] + (ro if tool in ("Read", "Glob", "Grep") else [])
    return not any(rp == r or rp.startswith(r + os.sep) for r in roots)
bad = [p for p in paths if outside(p)]
if tool in ("Glob",) and ".." in (ti.get("pattern") or ""):
    bad.append(ti["pattern"])
if bad:
    if log:
        with open(log, "a") as f: f.write(json.dumps({"t": time.time(), "tool": tool, "paths": bad}) + "\n")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
        "permissionDecisionReason": "Only your workspace folder is available. The exercises' tests are run by the submit tool."}}))
sys.exit(0)

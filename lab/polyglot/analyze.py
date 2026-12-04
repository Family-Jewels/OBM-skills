"""One table across Polyglot runs: every result.json under the given folders, grouped by arm.
usage: python3 -I analyze.py <runs dir> [<runs dir> ...]"""
import json, statistics, sys
ARMS = ["single", "base", "native", "obm", "obm_enf", "obm_v4"]
from pathlib import Path

rows = []
for d in sys.argv[1:]:
    for f in sorted(Path(d).rglob("result.json")):
        r = json.loads(f.read_text()); r["_dir"] = f.parent.name; rows.append(r)
if not rows:
    sys.exit("no result.json found")
langs = sorted({l for r in rows for l in (r.get("by_language") or {})})
K = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")


def used(r):
    """Tokens by kind; runs from before per-kind caps kept the same breakdown under other names."""
    if isinstance(r.get("tokens_used"), dict):
        return r["tokens_used"]
    a, v = r.get("tokens_breakdown") or {}, r.get("tokens_reviews_breakdown") or {}
    return {k: a.get(k, 0) + v.get(k, 0) for k in K}


WORKFLOW = {"single": "Single · fresh session per exercise (Aider's protocol)", "base": "Base · one long session",
            "native": "Native · plan mode, then /goal", "obm": "OBM · skills", "obm_enf": "OBM · skills + stop gate",
            "obm_v4": "OBM · skills + cadence engine v4"}
N = lambda x: f"{x:,}"
print("| Workflow | Exercises solved | Individual tests passed | Total tokens | Uncached input + output |")
print("| --- | ---: | ---: | ---: | ---: |")
for r in sorted(rows, key=lambda r: (ARMS.index(r["arm"]) if r["arm"] in ARMS else 99, r["_dir"])):
    u = used(r); tag = r["_dir"].split("-")[0][len(r["arm"]):]
    tests = f"{N(r['tests_passed'])}/{N(r['tests_total'])}" if r.get("tests_total") else "—"
    print(f"| {WORKFLOW.get(r['arm'], r['arm'])}{f' ({tag})' if tag else ''} | {r['solved']}/{r['exercises']} | {tests} | "
          f"{N(sum(u.get(k, 0) for k in K))} | {N(u.get('input_tokens', 0) + u.get('output_tokens', 0))} |")
print("\nDetails. Tokens by kind: used, with the cap after the slash when the run had one.\n")
M = lambda x: f"{x / 1e6:.1f}M" if x >= 1e5 else f"{x / 1e3:.0f}k" if x >= 1e3 else str(x)
print("| run | arm | pass@2 | pass@1 | finished | given up | quarters (pass@2) | uncached input | cache writes | cache reads | output | cap hit | hours | compactions | error |")
print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
for r in sorted(rows, key=lambda r: (r["arm"], r["_dir"])):
    q = "/".join(f"{x:.0f}" for x in r.get("pass_rate_2_by_quarter") or []) or "—"
    u, caps = used(r), r.get("token_caps") or {}
    tk = " | ".join(M(u.get(k, 0)) + (f" / {M(caps[k])}" if caps.get(k) else "") for k in K)
    hit = r.get("stopped_by_token_cap")
    print(f"| {r['_dir']} | {r['arm']} | {r['pass_rate_2']} | {r['pass_rate_1']} | {r['finished']}/{r['exercises']} | {r['given_up']} | "
          f"{q} | {tk} | {', '.join(hit) if isinstance(hit, list) else 'yes' if hit else 'no'} | {round((r.get('runtime_seconds') or 0) / 3600, 2)} | {r.get('compactions')} | {r.get('error') or ''} |")
print("\n| arm | runs | mean pass@2 | sd | " + " | ".join(langs) + " |")
print("| --- | --- | --- | --- | " + " | ".join("---" for _ in langs) + " |")
for arm in sorted({r["arm"] for r in rows}):
    rs = [r for r in rows if r["arm"] == arm]; v = [r["pass_rate_2"] for r in rs]
    per = [[r["by_language"][l]["pass_rate_2"] for r in rs if l in r.get("by_language", {})] for l in langs]
    print(f"| {arm} | {len(rs)} | {statistics.mean(v):.1f} | {statistics.stdev(v) if len(v) > 1 else 0:.1f} | "
          + " | ".join(f"{statistics.mean(x):.0f}" if x else "—" for x in per) + " |")

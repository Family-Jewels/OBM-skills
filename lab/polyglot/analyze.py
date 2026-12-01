"""One table across Polyglot runs: every result.json under the given folders, grouped by arm.
usage: python3 -I analyze.py <runs dir> [<runs dir> ...]"""
import json, statistics, sys
from pathlib import Path

rows = []
for d in sys.argv[1:]:
    for f in sorted(Path(d).rglob("result.json")):
        r = json.loads(f.read_text()); r["_dir"] = f.parent.name; rows.append(r)
if not rows:
    sys.exit("no result.json found")
langs = sorted({l for r in rows for l in (r.get("by_language") or {})})
print("| run | arm | pass@2 | pass@1 | finished | given up | quarters (pass@2) | tokens used / cap | of which reviews | cap hit | hours | compactions | error |")
print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
M = lambda x: f"{x / 1e6:.1f}M" if x else "—"
for r in sorted(rows, key=lambda r: (r["arm"], r["_dir"])):
    q = "/".join(f"{x:.0f}" for x in r.get("pass_rate_2_by_quarter") or []) or "—"
    print(f"| {r['_dir']} | {r['arm']} | {r['pass_rate_2']} | {r['pass_rate_1']} | {r['finished']}/{r['exercises']} | {r['given_up']} | "
          f"{q} | {M(r.get('tokens_used'))} / {M(r.get('token_cap'))} | {M(r.get('tokens_reviews'))} | {'yes' if r.get('stopped_by_token_cap') else 'no'} | {round((r.get('runtime_seconds') or 0) / 3600, 2)} | {r.get('compactions')} | {r.get('error') or ''} |")
print("\n| arm | runs | mean pass@2 | sd | " + " | ".join(langs) + " |")
print("| --- | --- | --- | --- | " + " | ".join("---" for _ in langs) + " |")
for arm in sorted({r["arm"] for r in rows}):
    rs = [r for r in rows if r["arm"] == arm]; v = [r["pass_rate_2"] for r in rs]
    per = [[r["by_language"][l]["pass_rate_2"] for r in rs if l in r.get("by_language", {})] for l in langs]
    print(f"| {arm} | {len(rs)} | {statistics.mean(v):.1f} | {statistics.stdev(v) if len(v) > 1 else 0:.1f} | "
          + " | ".join(f"{statistics.mean(x):.0f}" if x else "—" for x in per) + " |")

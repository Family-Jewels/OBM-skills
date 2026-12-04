"""Individual tests passed, for kits and runs made before the server counted them.
usage: python3 -I recount.py totals <kit>        each exercise's test count from its reference, written into the manifest
       python3 -I recount.py run <kit> <run dir>  tests passed by each unsolved exercise's final files in the run's workspace,
                                                  written into the run's state.json and result.json
A run's workspace holds what the agent last wrote. That is what it last submitted unless it edited the files after the
exercise finished; such an exercise (file newer than the finish) scores 0. The server records the count itself on every attempt from now on."""
import json, shutil, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pgtests

FINISHED = ("passed", "failed", "given up")


def run_tests(kit, it, files_from):
    with tempfile.TemporaryDirectory() as t:
        d = Path(t) / it["name"]
        pgtests.fresh_copy(kit / "hidden" / it["id"], d)
        for f in files_from(it):
            dst = d / f[0]; dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy(f[1], dst)
        ok, out = pgtests.run(it["lang"], d)
        return ok, pgtests.count(it["lang"], d, out)


def totals(kit):
    man = json.loads((kit / "manifest.json").read_text()); pgtests.SHARED = Path(man["shared"])
    ref = lambda it: [(f.relative_to(kit / "reference" / it["id"]), f) for f in (kit / "reference" / it["id"]).rglob("*") if f.is_file()]
    with ThreadPoolExecutor(6) as ex:
        res = list(ex.map(lambda it: run_tests(kit, it, ref), man["exercises"]))
    bad = [it["id"] for it, (ok, (p, n)) in zip(man["exercises"], res) if not ok or p != n]
    for it, (_, (p, n)) in zip(man["exercises"], res):
        if not n:
            print(f"note: {it['id']} has no tests the harness can count")
    if bad:
        sys.exit(f"references that do not pass every counted test: {bad}")
    for it, (_, (p, n)) in zip(man["exercises"], res):
        it["tests"] = n
    (kit / "manifest.json").write_text(json.dumps(man, indent=1))
    print(f"{sum(it['tests'] for it in man['exercises'])} tests in {len(res)} exercises")


def run(kit, rd):
    man = json.loads((kit / "manifest.json").read_text()); pgtests.SHARED = Path(man["shared"])
    st = json.loads((rd / "state.json").read_text()); ex = st["exercises"]
    todo = [it for it in man["exercises"] if ex.get(it["id"], {}).get("status") in FINISHED and ex[it["id"]]["status"] != "passed"
            and ex[it["id"]].get("attempts")]
    ws = lambda it: [(f, rd / "workspace" / it["id"] / f) for f in it["solution"] if (rd / "workspace" / it["id"] / f).is_file()]
    # A file written after its exercise finished is not what was graded: score that exercise 0 rather than guess.
    edited = [it["id"] for it in todo if any(f.stat().st_mtime > ex[it["id"]]["finished"] + 1 for _, f in ws(it))]
    todo = [it for it in todo if it["id"] not in edited]
    with ThreadPoolExecutor(6) as pool:
        res = dict(zip((it["id"] for it in todo), pool.map(lambda it: run_tests(kit, it, ws), todo)))
    for i, (ok, (p, n)) in res.items():
        ex[i]["tests_passed"] = p
    for i in edited:
        ex[i]["tests_passed"] = 0; ex[i]["tests_recount"] = "edited after it finished: scored 0"
    (rd / "state.json").write_text(json.dumps(st, indent=1))
    r = json.loads((rd / "result.json").read_text())
    r.update(pgtests.tests_score(man["exercises"], ex))
    r["tests_recounted"] = f"from the final workspace files, after the run; {len(edited)} exercise(s) edited after finishing scored 0: {edited}"
    (rd / "result.json").write_text(json.dumps(r, indent=1))
    print(rd.name, r["tests_passed"], "/", r["tests_total"], f"({len(res)} unsolved exercises rerun; edited after finishing, scored 0: {edited})")


if __name__ == "__main__":
    if sys.argv[1] == "totals":
        totals(Path(sys.argv[2]).resolve())
    else:
        run(Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve())

"""Build a Polyglot run kit from a checkout of github.com/Aider-AI/polyglot-benchmark.

For each exercise it writes three copies:
  public/<lang>/<name>/     what the agent gets: instructions.md and the solution stub files. No tests, no .meta (which
                            holds the reference solution), no .approaches or .articles (which discuss solutions).
  hidden/<lang>/<name>/     the exercise with tests and build files, every skipped test switched on. Never shown to the agent.
  reference/<lang>/<name>/  the reference solution, mapped onto the solution file names, for the oracle check.
and manifest.json: the exercises in run order (seeded shuffle, interleaving the languages so no stretch is one language).

usage: python3 -I prepare.py --src <polyglot-benchmark checkout> --out <kit dir> [--per-lang N] [--seed 1] [--validate] [--jobs 8]
--validate runs every reference solution through the hidden tests and drops any exercise whose reference fails here
(a toolchain gap, not the agent's fault) or whose untouched stub passes (go/counter: Exercism grades it by running the
solver's own tests against faulty versions), recording why in validation.json.
"""
import argparse, json, random, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pgtests

LANGS = ["cpp", "go", "java", "javascript", "python", "rust"]
HIDE = {".meta", ".approaches", ".articles", ".docs", ".exercism"}


def instructions(ex):
    d = ex / ".docs"; parts = []
    for n in ("introduction.md", "instructions.md", "introduction.append.md", "instructions.append.md"):
        if (d / n).exists():
            parts.append((d / n).read_text().strip())
    return "\n\n".join(parts) + "\n"


def map_reference(cfg, ex):
    """Example files -> solution paths: same basename first, then same extension, else beside the first solution file."""
    sol = list(cfg["files"]["solution"]); used = set(); pairs = []
    for e in cfg["files"].get("example", []):
        name = Path(e).name
        s = next((x for x in sol if Path(x).name == name and x not in used), None)
        if s is None and Path(e).name.startswith(("example", "proof")):
            s = next((x for x in sol if Path(x).suffix == Path(e).suffix and x not in used), None)
        if s is None:
            s = str(Path(sol[0]).parent / name)
        used.add(s); pairs.append((ex / e, s))
    if (ex / ".meta/Cargo-example.toml").exists():  # Rust: the reference's own dependencies
        pairs.append((ex / ".meta/Cargo-example.toml", "Cargo.toml"))
    return pairs


def setup_shared(src):
    """One node_modules for every JavaScript exercise and a warm Gradle cache, as Aider's Docker image does."""
    shared = pgtests.SHARED; (shared / "node").mkdir(parents=True, exist_ok=True)
    if not (shared / "node" / "node_modules" / "jest").exists():
        pj = json.loads(next((src / "javascript/exercises/practice").glob("*/package.json")).read_text())
        (shared / "node" / "package.json").write_text(json.dumps({"name": "pg-shared", "private": True, "devDependencies": pj["devDependencies"]}))
        shutil.copy(next((src / "javascript/exercises/practice").glob("*/babel.config.js")), shared / "node" / "babel.config.js")
        subprocess.run(["npm", "install", "--no-audit", "--no-fund", "--silent"], cwd=shared / "node", check=True)
    gh = shared / "gradle"; env = {**__import__("os").environ, "GRADLE_USER_HOME": str(gh)}
    seen = set()  # one online test run per distinct build.gradle fills the cache; every later run is --offline
    for java in sorted((src / "java/exercises/practice").iterdir()):
        bg = (java / "build.gradle").read_text()
        if bg in seen:
            continue
        seen.add(bg)
        with tempfile.TemporaryDirectory() as t:
            shutil.copytree(java, Path(t) / "x", ignore=shutil.ignore_patterns(*HIDE))
            pgtests.unskip("java", Path(t) / "x")
            subprocess.run(["gradle", "test", "-q"], cwd=Path(t) / "x", env=env, capture_output=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", type=Path, required=True); ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--per-lang", type=int, default=0, help="0 = every exercise (225)")
    ap.add_argument("--seed", type=int, default=1); ap.add_argument("--validate", action="store_true")
    ap.add_argument("--jobs", type=int, default=6); ap.add_argument("--langs", default=",".join(LANGS))
    a = ap.parse_args()
    out = a.out; out.mkdir(parents=True, exist_ok=False)
    rng = random.Random(a.seed); per = {}
    for lang in a.langs.split(","):
        exs = sorted(p for p in (a.src / lang / "exercises/practice").iterdir() if p.is_dir())
        rng.shuffle(exs)
        per[lang] = exs[: a.per_lang] if a.per_lang else exs
    items = []
    for lang, exs in per.items():
        for ex in exs:
            cfg = json.loads((ex / ".meta/config.json").read_text())
            eid = f"{lang}/{ex.name}"
            pub, hid, ref = out / "public" / eid, out / "hidden" / eid, out / "reference" / eid
            shutil.copytree(ex, hid, ignore=shutil.ignore_patterns(*HIDE, "node_modules", "build", "target"))
            pgtests.unskip(lang, hid)
            pub.mkdir(parents=True)
            (pub / "instructions.md").write_text(instructions(ex))
            # Exercism's read-only "editor" files (types, interfaces, exceptions the solution compiles against) are shown,
            # except test data such as Go's cases_test.go, which stays hidden with the tests.
            readonly = [f for f in cfg["files"].get("editor", []) if "_test." not in f and not f.startswith("test")]
            for s in cfg["files"]["solution"] + readonly:
                (pub / s).parent.mkdir(parents=True, exist_ok=True); shutil.copy(ex / s, pub / s)
            for e, s in map_reference(cfg, ex):
                (ref / s).parent.mkdir(parents=True, exist_ok=True); shutil.copy(e, ref / s)
            items.append({"id": eid, "lang": lang, "name": ex.name, "solution": cfg["files"]["solution"],
                          "readonly": readonly, "test": cfg["files"].get("test", []), "blurb": cfg.get("blurb", "")})
    # Interleave the languages in a seeded order, so a run never spends a long stretch on one language.
    order = []
    queues = {l: [i for i in items if i["lang"] == l] for l in per}
    while any(queues.values()):
        ls = [l for l in queues if queues[l]]; rng.shuffle(ls)
        for l in ls:
            order.append(queues[l].pop(0))
    if a.validate:
        setup_shared(a.src)
        def check(it):
            with tempfile.TemporaryDirectory() as t:
                d = Path(t) / it["name"]
                pgtests.fresh_copy(out / "hidden" / it["id"], d)
                for f in (out / "reference" / it["id"]).rglob("*"):
                    if f.is_file():
                        dst = d / f.relative_to(out / "reference" / it["id"]); dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy(f, dst)
                ok, o = pgtests.run(it["lang"], d)
                it["tests"] = pgtests.count(it["lang"], d, o)[1]  # for the score in individual tests passed
                if ok:  # the untouched stub must fail, or the exercise is a free point for every arm
                    pgtests.fresh_copy(out / "hidden" / it["id"], d)
                    if pgtests.run(it["lang"], d)[0]:
                        return it["id"], False, "the untouched stub passes the tests"
                return it["id"], ok, pgtests.tail(o, 25)
        with ThreadPoolExecutor(a.jobs) as pool:
            res = list(pool.map(check, order))
        bad = {i: o for i, ok, o in res if not ok}
        (out / "validation.json").write_text(json.dumps({"checked": len(res), "failed": bad}, indent=1))
        order = [i for i in order if i["id"] not in bad]
        print(f"oracle: {len(res) - len(bad)}/{len(res)} exercises valid (reference passes, stub fails); dropped: {sorted(bad) or 'none'}")
    (out / "manifest.json").write_text(json.dumps({"source": str(a.src), "seed": a.seed, "shared": str(pgtests.SHARED.resolve()), "exercises": order}, indent=1))
    shutil.rmtree(out / "reference") if not a.validate else None
    print(f"{len(order)} exercises -> {out}")


if __name__ == "__main__":
    main()

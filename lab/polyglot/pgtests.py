"""Run one Polyglot exercise's tests, the way Aider's benchmark harness does, in a directory the agent never sees.

Every skipped or pending test is switched on at prepare time (unskip), so a run is always the whole suite. Test commands
follow aider/benchmark (benchmark.py run_unit_tests, npm-test.sh, cpp-test.sh) with a 180 s limit.
"""
import json, os, re, shutil, subprocess
from pathlib import Path

TIMEOUT = 180
SHARED = Path(os.environ.get("PG_SHARED", Path.home() / ".cache/obm-polyglot"))  # node_modules and the Gradle home, built once


def unskip(lang, d):
    """Switch on every test the Exercism track leaves skipped for learners."""
    d = Path(d)
    pats = {"javascript": ("*.spec.js", [(r"\bxtest\(", "test("), (r"\bxit\(", "it(")]),
            "java": ("*.java", [(r'^\s*@Disabled\(.*\)\s*$\n?', "")]),
            }
    if lang in pats:
        glob, subs = pats[lang]
        for f in d.rglob(glob):
            t = f.read_text(); n = t
            for a, b in subs:
                n = re.sub(a, b, n, flags=re.M)
            if n != t:
                f.write_text(n)


def _node_modules():
    nm = SHARED / "node" / "node_modules"
    if not nm.exists():
        raise RuntimeError(f"run prepare.py first: shared node_modules missing at {nm}")
    return nm


JAVA_FRAME = re.compile(r"\s+at (app//)?(java\.|javax\.|jdk\.|sun\.|org\.junit|org\.gradle|org\.assertj|org\.opentest4j|worker\.org\.gradle|com\.sun)")
JAVA_INIT = """allprojects {
    afterEvaluate {
        tasks.withType(Test).configureEach {
            testLogging {
                events = ["failed"]
                exceptionFormat = "full"
                showStackTraces = false
                showCauses = true
                showStandardStreams = false
            }
        }
    }
}
"""


def command(lang, d):
    if lang == "python":
        return ["python3", "-m", "pytest", "-q", "-p", "no:cacheprovider"]
    if lang == "rust":
        return ["cargo", "test", "--", "--include-ignored"]
    if lang == "go":
        return ["go", "test", "-timeout", "150s", "./..."]  # under the harness timeout, so a hang names its test
    if lang == "javascript":
        nm = Path(d) / "node_modules"
        if not nm.exists():
            nm.symlink_to(_node_modules())
        return ["node", str(_node_modules() / "jest/bin/jest.js"), "--ci", "--no-cache", "./"]
    if lang == "cpp":
        return ["sh", "-c", "mkdir -p build && cd build && cmake -DEXERCISM_RUN_ALL_TESTS=1 -G 'Unix Makefiles' .. >/dev/null && make"]
    if lang == "java":
        # Not -q: it hides the failed tests. The init script lists each failed test with its assertion message and no stack
        # trace, so the failures fit in the tail the agent is shown (calibration, 2026-12-01: with -q Java got only a count).
        init = Path(d) / ".pg-init.gradle"
        init.write_text(JAVA_INIT)
        return ["gradle", "test", "--offline", "--console=plain", "--warning-mode", "none", "-I", str(init)]
    raise ValueError(lang)


def run(lang, d, timeout=TIMEOUT):
    """Return (passed, output). Output is the tail the agent would be shown on a failed first attempt."""
    env = dict(os.environ)
    env.setdefault("GRADLE_USER_HOME", str(SHARED / "gradle"))
    env.setdefault("CARGO_TARGET_DIR", str(Path(d) / "target"))
    env["RUST_BACKTRACE"] = "0"  # show the failed assertion, not a stack trace
    try:
        p = subprocess.run(command(lang, d), cwd=d, env=env, capture_output=True, text=True, timeout=timeout)
        out = (p.stdout + "\n" + p.stderr).strip()
        ok = p.returncode == 0
    except subprocess.TimeoutExpired as e:
        out = f"Tests timed out after {timeout} seconds.\n" + ((e.stdout or b"").decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or ""))
        ok = False
    out = "\n".join(l for l in out.splitlines() if not l.startswith("Picked up "))  # JVM banners, not test output
    if lang == "java":  # AssertJ puts the thrown exception's stack trace inside its message: keep only the solution's frames
        out = "\n".join(l for l in out.splitlines() if not JAVA_FRAME.match(l))
    out = out.replace(str(d), ".")  # never reveal where the hidden copy lives
    if SHARED:
        out = out.replace(str(SHARED), "<shared>")  # nor where the harness keeps shared dependencies
    return ok, out


def count(lang, d, out, timeout=TIMEOUT):
    """(tests passed, tests run) for a run that has just finished in d, with its full output: the 'individual tests passed'
    score beside exercises solved. Code that does not build runs no tests: (0, 0). The exercise's total comes from its
    reference solution (manifest 'tests'), so a run that stopped early still counts against every test."""
    num = lambda pat, text: sum(int(x) for x in re.findall(pat, text))
    if lang == "python":  # pytest's last line: '6 failed, 3 passed in 0.03s'
        last = next((l for l in reversed(out.splitlines()) if re.search(r" in [\d.]+s", l)), "")
        p = num(r"(\d+) passed", last)
        return p, p + num(r"(\d+) failed", last) + num(r"(\d+) errors?\b", last)
    if lang == "javascript":  # 'Tests:       2 failed, 8 passed, 10 total'
        last = next((l for l in reversed(out.splitlines()) if l.startswith("Tests:")), "")
        p = num(r"(\d+) passed", last)
        return p, p + num(r"(\d+) failed", last)  # not 'total', which includes tests the suite itself skips
    if lang == "rust":  # one 'test result:' line per test binary
        lines = "\n".join(l for l in out.splitlines() if l.startswith("test result:"))
        p = num(r"(\d+) passed", lines)
        return p, p + num(r"(\d+) failed", lines)
    if lang == "cpp":  # Catch2: 'All tests passed (50 assertions in 50 test cases)' or 'test cases: 14 | 10 passed | 4 failed'
        m = re.search(r"All tests passed \(\d+ assertions? in (\d+) test cases?\)", out)
        if m:
            return int(m.group(1)), int(m.group(1))
        m = re.search(r"test cases:\s*(\d+)\s*\|\s*(\d+) passed", out)
        if m:
            return int(m.group(2)), int(m.group(1))
        m = re.search(r"test cases:\s*(\d+)\s*\|\s*(\d+) failed", out)  # every test case failed
        return (0, int(m.group(1))) if m else (0, 0)
    if lang == "java":  # Gradle's JUnit XML reports
        p = n = 0
        for f in Path(d).glob("build/test-results/test/TEST-*.xml"):
            a = dict(re.findall(r'(\w+)="([^"]*)"', re.search(r"<testsuite\b[^>]*>", f.read_text(errors="replace")).group(0)))
            t = int(a.get("tests", 0)); n += t - int(a.get("skipped", 0))
            p += t - int(a.get("failures", 0)) - int(a.get("errors", 0)) - int(a.get("skipped", 0))
        return p, n
    if lang == "go":  # the normal output names only failures, so count from a machine-readable rerun (the build is cached)
        env = dict(os.environ); env.setdefault("GOFLAGS", "")
        try:
            r = subprocess.run(["go", "test", "-json", "-timeout", "150s", "./..."], cwd=d, env=env, capture_output=True,
                               text=True, timeout=timeout)
            lines = r.stdout.splitlines()
        except subprocess.TimeoutExpired:
            return 0, 0
        res = {}
        for l in lines:
            try:
                ev = json.loads(l)
            except ValueError:
                continue
            if ev.get("Test") and ev.get("Action") in ("pass", "fail"):
                res[ev["Test"]] = ev["Action"]
        leaves = [t for t in res if not any(u.startswith(t + "/") for u in res)]  # subtests, not the tests that group them
        return sum(res[t] == "pass" for t in leaves), len(leaves)
    raise ValueError(lang)


def tail(text, lines=50, chars=6000):
    """Aider truncates the test output it shows; keep the end, where the failures are summarised."""
    t = "\n".join(text.splitlines()[-lines:])
    return t[-chars:]


def fresh_copy(src, dst):
    if Path(dst).exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst, symlinks=True, ignore=shutil.ignore_patterns("node_modules", "build", "target", ".gradle"))


def tests_score(items, ex):
    """Individual tests passed: every test of a solved exercise, the last attempt's passes for an unsolved one."""
    got = 0
    for it in items:
        e = ex.get(it["id"], {})
        got += it.get("tests", 0) if e.get("status") == "passed" else min(e.get("tests_passed") or 0, it.get("tests", 0))
    return {"tests_passed": got, "tests_total": sum(it.get("tests", 0) for it in items)}

"""Run one Polyglot exercise's tests, the way Aider's benchmark harness does, in a directory the agent never sees.

Every skipped or pending test is switched on at prepare time (unskip), so a run is always the whole suite. Test commands
follow aider/benchmark (benchmark.py run_unit_tests, npm-test.sh, cpp-test.sh) with a 180 s limit.
"""
import os, re, shutil, subprocess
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


def tail(text, lines=50, chars=6000):
    """Aider truncates the test output it shows; keep the end, where the failures are summarised."""
    t = "\n".join(text.splitlines()[-lines:])
    return t[-chars:]


def fresh_copy(src, dst):
    if Path(dst).exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst, symlinks=True, ignore=shutil.ignore_patterns("node_modules", "build", "target", ".gradle"))

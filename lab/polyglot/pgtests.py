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


def command(lang, d):
    if lang == "python":
        return ["python3", "-m", "pytest", "-q", "-p", "no:cacheprovider"]
    if lang == "rust":
        return ["cargo", "test", "--", "--include-ignored"]
    if lang == "go":
        return ["go", "test", "./..."]
    if lang == "javascript":
        nm = Path(d) / "node_modules"
        if not nm.exists():
            nm.symlink_to(_node_modules())
        return ["node", str(_node_modules() / "jest/bin/jest.js"), "--ci", "--no-cache", "./"]
    if lang == "cpp":
        return ["sh", "-c", "mkdir -p build && cd build && cmake -DEXERCISM_RUN_ALL_TESTS=1 -G 'Unix Makefiles' .. >/dev/null && make"]
    if lang == "java":
        return ["gradle", "test", "--offline", "-q", "--console=plain"]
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
    out = out.replace(str(d), ".")  # never reveal where the hidden copy lives
    return ok, out


def tail(text, lines=50, chars=6000):
    """Aider truncates the test output it shows; keep the end, where the failures are summarised."""
    t = "\n".join(text.splitlines()[-lines:])
    return t[-chars:]


def fresh_copy(src, dst):
    if Path(dst).exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst, symlinks=True, ignore=shutil.ignore_patterns("node_modules", "build", "target", ".gradle"))

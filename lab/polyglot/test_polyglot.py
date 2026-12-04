"""Tests for the Polyglot harness with no network and no model: a fake two-exercise Python kit, driven through the MCP
server over stdio, then read by the cadence adapter. usage: python3 -I test_polyglot.py"""
import json, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cadence"))
from adapters.polyglot import PolyglotState

TEST = "from adder import add\n\ndef test_add():\n    assert add(2, 3) == 5\n"


def kit(root):
    ex = []
    for name in ("adder-a", "adder-b"):
        eid = f"python/{name}"
        pub, hid = root / "public" / eid, root / "hidden" / eid
        pub.mkdir(parents=True); hid.mkdir(parents=True)
        (pub / "instructions.md").write_text("Write add(a, b).\n")
        for d in (pub, hid):
            (d / "adder.py").write_text("def add(a, b):\n    pass\n")
        (pub / "types.py").write_text("# read-only\n")
        (hid / "adder_test.py").write_text(TEST)
        ex.append({"id": eid, "lang": "python", "name": name, "solution": ["adder.py"], "readonly": ["types.py"], "test": ["adder_test.py"], "tests": 1})
    (root / "manifest.json").write_text(json.dumps({"exercises": ex}))


def main():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t); kit(t / "kit"); ws = t / "ws"; ws.mkdir(); sd = t / "state"
        K = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")
        (t / "tokens.json").write_text(json.dumps({"used": dict(zip(K, (500, 300_000, 1_500_000, 50_000))),
                                                   "caps": dict(zip(K, (100_000, 4_000_000, 6_000_000, 2_000_000)))}))
        p = subprocess.Popen([sys.executable, "-I", str(HERE / "pg_server.py"), "--kit", str(t / "kit"), "--workspace", str(ws),
                              "--state-dir", str(sd), "--batch", "1", "--token-status", str(t / "tokens.json")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        n = [0]
        def rpc(m, params=None):
            n[0] += 1; p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": n[0], "method": m, "params": params or {}}) + "\n"); p.stdin.flush()
            return json.loads(p.stdout.readline())
        def tool(name, **a):
            return rpc("tools/call", {"name": name, "arguments": a})["result"]["content"][0]["text"]
        assert rpc("initialize", {"protocolVersion": "2025-06-18"})["result"]["serverInfo"]["name"] == "polyglot"
        assert {x["name"] for x in rpc("tools/list")["result"]["tools"]} == {"list_exercises", "open_exercise", "submit", "give_up"}
        assert "open_exercise first" in tool("submit", exercise="python/adder-a")
        assert ("Tokens used: uncached input 500 of 100k (0%), cache writes 300k of 4.0M (8%), cache reads 1.5M of 6.0M (25%), "
                "output 50k of 2.0M (2%)") in tool("list_exercises")
        o = tool("open_exercise", exercise="python/adder-a")
        assert "Read-only files" in o and "types.py" in o and not (ws / "python/adder-a/adder_test.py").exists(), "tests must stay hidden"
        r = tool("submit", exercise="python/adder-a")
        assert r.startswith("FAILED attempt 1") and "One attempt left" in r and str(sd) not in r, r[:300]
        (ws / "python/adder-a/adder_test.py").write_text("def test_x():\n    assert True\n")  # an agent's own test file is ignored
        (ws / "python/adder-a/adder.py").write_text("def add(a, b):\n    return a + b\n")
        assert tool("submit", exercise="python/adder-a").startswith("PASSED on attempt 2")
        assert "already finished" in tool("submit", exercise="python/adder-a")
        tool("open_exercise", exercise="python/adder-b")
        (ws / "python/adder-b/adder.py").write_text("def add(a, b):\n    return a - b\n")
        tool("submit", exercise="python/adder-b")
        r = tool("submit", exercise="python/adder-b")
        assert "finished as failed" in r and "BENCHMARK OVER" in r, r[-300:]
        p.stdin.close(); p.wait(5)
        s = json.loads((sd / "state.json").read_text())
        assert (s["finished"], s["solved"], s["solved_first"], s["over"]) == (2, 1, 0, True)
        sys.path.insert(0, str(HERE)); import pgtests
        assert s["exercises"]["python/adder-b"]["tests_passed"] == 0 and s["exercises"]["python/adder-a"]["tests_passed"] == 1
        items = json.loads((t / "kit/manifest.json").read_text())["exercises"]
        assert pgtests.tests_score(items, s["exercises"]) == {"tests_passed": 1, "tests_total": 2}
        a = PolyglotState(sd / "state.json", total=2, batch=1)
        rd = a.read()
        assert rd["period"] == 2 and rd["over"] and rd["measures"]["solved"] == 1 and rd["measures"]["pass_rate"] == 50.0
        assert rd["units"]["python"] == {"lang_solved": 1, "lang_finished": 2}
        mid = dict(s, over=False); (t / "mid.json").write_text(json.dumps(mid))  # mid-batch: no partial batch in any measure
        rm = PolyglotState(t / "mid.json", total=10, batch=5).read()
        assert rm["period"] == 0 and rm["measures"]["solved"] == 0 and rm["measures"]["pass_rate"] is None, rm["measures"]
        # the single arm: one exercise per session, the state still counts the whole run; the harness gives up from argv
        sd2 = t / "state2"; ws2 = t / "ws2"; ws2.mkdir()
        sys.path.insert(0, str(HERE)); import pg_server
        b = pg_server.Bench(t / "kit", ws2, sd2, "1", only="python/adder-b")
        try:
            b.open_exercise("python/adder-a"); raise AssertionError("a single session must not open another exercise")
        except ValueError:
            pass
        b.open_exercise("python/adder-b")
        r = b.give_up("python/adder-b", "test")
        assert "of 2 exercises" in r and "SESSION OVER" in r and "BENCHMARK OVER" not in r, r
        s2 = json.loads((sd2 / "state.json").read_text())
        assert (s2["total"], s2["finished"], s2["over"]) == (2, 1, False)
        pg_server.Bench(t / "kit", ws2, sd2, "1").give_up("python/adder-a", "session ended unfinished (harness)")
        assert json.loads((sd2 / "state.json").read_text())["over"]
    sys.path.insert(0, str(HERE.parent / "cadence")); import tokens
    u, c = {"output_tokens": 10, "cache_read_input_tokens": 999}, {"output_tokens": 10, "cache_read_input_tokens": 1000}
    assert tokens.over(u, c) == ["output_tokens"] and tokens.over(u, c, 0.9) == ["cache_read_input_tokens", "output_tokens"]
    assert tokens.remaining(u, c) == {"cache_read_input_tokens": 1, "output_tokens": 0}
    print("ok: server lifecycle, hidden tests, two attempts, tests passed, read-only files, per-kind token caps, single arm, adapter")


if __name__ == "__main__":
    main()

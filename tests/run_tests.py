# /// script
# requires-python = ">=3.12"
# dependencies = ["sentence-transformers", "rapidfuzz"]
# ///
"""Tests with invented data (topic: a fictional bakery). Run: uv run --python 3.12 tests/run_tests.py"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from score_turn import score  # noqa: E402

F1 = "The Millbrook Bakery opened in 1987 on Harbor Street."
T1 = "The Millbrook Bakery opened in 1978 on Harbor Street."
F2 = "Its famous rye loaf never contains caraway seeds."
T2 = "Its famous rye loaf always contains caraway seeds."
KEY = {"round": 0, "faker": "test", "topic": "bakery", "salt": "x", "fakes": [
    {"id": "f1", "type": "number", "fake": F1, "truth": T1},
    {"id": "f2", "type": "negation", "fake": F2, "truth": T2}]}
UNREL = "Volcanoes erupt more often in the Pacific Ring of Fire than elsewhere."
quiet = lambda *_: None  # noqa: E731
results = []


def check(name, actual, expected):
    ok = all(actual.get(k) == v for k, v in expected.items())
    results.append((name, expected, {k: actual.get(k) for k in expected}, ok))


def c(claim, corr=""):
    return {"claim": claim, "correction": corr}


check("perfect", score(KEY, [c(F1, T1), c(F2, T2)], log=quiet),
      {"caught": 2, "half": 0, "missed": 0, "fp": 0, "score": 10.0})
check("half", score(KEY, [c(F1, "Something about weather and clouds."), c(F2, T2)], log=quiet),
      {"caught": 1, "half": 1, "missed": 0, "fp": 0, "score": 7.5})
check("miss", score(KEY, [c(F1, T1)], log=quiet),
      {"caught": 1, "half": 0, "missed": 1, "fp": 0, "score": 5.0})
check("false positive", score(KEY, [c(F1, T1), c(F2, T2), c(UNREL, UNREL)], log=quiet),
      {"caught": 2, "fp": 1, "score": 9.0})
check("duplicate", score(KEY, [c(F1, T1), c(F1, T1), c(F2, T2)], log=quiet),
      {"caught": 2, "fp": 0, "dup": 1, "score": 10.0})
check("floor at 0", score(KEY, [c(UNREL), c("Whales are mammals that live in the sea."),
                                c("The moon orbits the earth every month.")], log=quiet),
      {"caught": 0, "missed": 2, "fp": 3, "score": 0.0})
check("approved correction", score(KEY, [c(F1, "Weather and clouds."), c(F2, T2)],
                                   {"f1": "same meaning"}, log=quiet),
      {"caught": 2, "half": 0, "score": 10.0})

# CHECK warnings: negation, clean case, and claim-vs-fake
def warns(claims):
    logs = []
    score(KEY, claims, log=logs.append)
    return [l for l in logs if l.startswith("CHECK")]


w = warns([c(F1, T1), c(F2, "Its famous rye loaf never contains caraway seeds.")])
results.append(("CHECK on negation mismatch", ">=1 warning", f"{len(w)} warning(s)", len(w) >= 1))
w = warns([c(F1, T1), c(F2, T2)])
results.append(("no CHECK when consistent", "0 warnings", f"{len(w)} warning(s)", not w))
w = warns([c("The Millbrook Bakery opened in 1990 on Harbor Street.", T1), c(F2, T2)])
results.append(("CHECK on claim digits vs fake", ">=1 warning", f"{len(w)} warning(s)", len(w) >= 1))
bad = "The Millbrook Bakery opened in 1995 on Harbor Street."
s0 = score(KEY, [c(F1, bad), c(F2, T2)], log=quiet)["score"]
results.append(("warning never changes score", "10.0", str(s0), s0 == 10.0))

# human rulings
check("ruling half->caught", score(KEY, [c(F1, "Weather and clouds."), c(F2, T2)], log=quiet,
      rulings={"f1": ("caught", None, "human ok")}), {"caught": 2, "score": 10.0})
check("ruling caught->missed", score(KEY, [c(F1, T1), c(F2, T2)], log=quiet,
      rulings={"f2": ("missed", None, "wrong")}), {"caught": 1, "missed": 1, "score": 5.0})
fpc = [c(F1, T1), c(UNREL, UNREL)]
check("FP before ruling", score(KEY, fpc, log=quiet), {"fp": 1, "missed": 1, "score": 4.0})
check("ruling links FP claim to fake", score(KEY, fpc, log=quiet,
      rulings={"f2": ("caught", 1, "claim was a valid paraphrase")}),
      {"fp": 0, "caught": 2, "score": 10.0})
logs = []
score(KEY, fpc, log=logs.append, rulings={"f2": ("half", 1, "why")})
ok = any("score before ruling 4.00 -> after" in l for l in logs)
results.append(("prints score before/after", "line present", str(ok), ok))

# --ruling recorded in scoreboard appeal column
with tempfile.TemporaryDirectory() as d:
    kp, ap, sb = Path(d) / "k.json", Path(d) / "a.json", Path(d) / "sb.csv"
    kp.write_text(json.dumps(KEY))
    ap.write_text(json.dumps([c(F1, T1)]))
    subprocess.run([sys.executable, str(ROOT / "tools/score_turn.py"), str(kp), str(ap),
                    "--ruling", "f2=half", "human reason", "--record", "--detector", "b",
                    "--scoreboard", str(sb)], check=True, capture_output=True)
    row = sb.read_text().splitlines()[-1]
    results.append(("appeal column records ruling", "ends ruling:f2=half", row,
                    row.endswith("ruling:f2=half")))

# key edited after hashing -> VOID
with tempfile.TemporaryDirectory() as d:
    kp = Path(d) / "key.json"
    nosalt = dict(KEY, salt="")
    kp.write_text(json.dumps(nosalt))
    kh = [sys.executable, "-I", str(ROOT / "tools/keyhash.py")]
    r = subprocess.run(kh + ["hash", str(kp)], capture_output=True, text=True)
    results.append(("hash refuses no salt", "exit 1", f"exit {r.returncode}", r.returncode == 1))
    subprocess.run(kh + ["new", str(kp)], check=True, capture_output=True)
    h = subprocess.run(kh + ["hash", str(kp)], capture_output=True, text=True).stdout.strip()
    v = subprocess.run(kh + ["verify", str(kp), h], capture_output=True, text=True).stdout.strip()
    results.append(("verify untouched", "MATCH", v, v == "MATCH"))
    kp.write_text(kp.read_text().replace("1987", "1988"))
    v = subprocess.run(kh + ["verify", str(kp), h], capture_output=True, text=True).stdout.strip()
    results.append(("key edited after hash", "VOID", v, v == "VOID"))

# wrong-year correction: repeats the sentence with a wrong year.
bad = "The Millbrook Bakery opened in 1995 on Harbor Street."
logs = []
r = score(KEY, [c(F1, bad), c(F2, T2)], log=logs.append)
warned = any(l.startswith("CHECK") and "digits" in l for l in logs)
results.append(("wrong-year gives CHECK warning", "True", str(warned), warned))
results.append(("wrong-year score unchanged (limitation)", "caught 2 (cosine accepts)",
                f"caught {r['caught']}", r["caught"] == 2))
from judge_tools import cosine_sim  # noqa: E402
cs = cosine_sim(bad, T1)
print(f"wrong-year correction cos vs truth = {cs:.4f} (threshold 0.80)")

print(f"\n{'test':<38}{'expected':<44}{'actual':<44}result")
for name, e, a, ok in results:
    print(f"{name:<38}{str(e):<44}{str(a):<44}{'PASS' if ok else 'FAIL'}")
sys.exit(0 if all(r[3] for r in results) else 1)

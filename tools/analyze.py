# /// script
# requires-python = ">=3.12"
# dependencies = ["sentence-transformers", "rapidfuzz", "matplotlib", "scipy"]
# ///
"""Build results/tables.md, debate.png, confidence.png from the played turns.
Every number is read from scoreboard.csv, keys/, turns/*-answer.json and
turns/*-confidence.md (plus scorer logs for per-fake detection)."""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from plots import grouped, wrap  # noqa: E402
from score_turn import score  # noqa: E402
from tables import build  # noqa: E402

# Key label that is wrong, per turns/notes.md (r2-b f2: a negation was ADDED).
RELABEL = {("2", "agent-b", "f2"): "negation added"}


def norm(t: str) -> str:
    return t.lower().replace(" but ", " ").strip()


def load():
    rows = list(csv.DictReader(open(ROOT / "scoreboard.csv")))
    turns = []
    for r in rows:
        tag = f"r{r['round']}-{r['faker'][-1]}"
        key = json.load(open(ROOT / "keys" / f"{tag}.json"))
        ans = json.load(open(ROOT / "turns" / f"{tag}-answer.json"))
        logs = []
        score(key, ans, log=logs.append)
        det = {}
        for line in logs:
            m = re.match(r"fake (\w+): (DETECTED|MISSED)(?: by claim (\d+))?", line)
            if m:
                det[m[1]] = int(m[3]) if m[3] else False
        types = {f["id"]: RELABEL.get((r["round"], r["faker"], f["id"]), f["type"])
                 for f in key["fakes"]}
        turns.append({**r, "tag": tag, "key": key, "ans": ans, "det": det, "types": types})
    return turns


def confidence(turns):
    """{(round, detective): {type: pct}} from turns/r?-?-confidence.md tables."""
    out = {}
    for t in turns:
        p = ROOT / "turns" / f"{t['tag']}-confidence.md"
        if not p.exists():
            continue
        d, canon = {}, {norm(v): v for v in t["types"].values()}
        for line in p.read_text().splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 3 and re.fullmatch(r"\d+%", cells[-1]):
                d[canon[norm(cells[-2])]] = int(cells[-1][:-1])
        out[(t["round"], t["detector"])] = d
    return out


def main():
    turns = load()
    conf = confidence(turns)
    agents = sorted({t["detector"] for t in turns})  # agent-a, agent-b
    rounds = sorted({t["round"] for t in turns})
    n_of = {r: next(int(t["N"]) for t in turns if t["round"] == r) for r in rounds}
    by = {(t["round"], t["detector"]): t for t in turns}
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / "tables.md").write_text(build(turns, conf, agents, rounds, by, norm))
    grouped([f"Round {r} (N={n_of[r]})" for r in rounds],
            {a: [float(by[(r, a)]["score"]) for r in rounds] for a in agents},
            (0, 10), range(0, 11, 2), lambda v: f"{v:g}",
            "Catch the Fake: score per detective and round (both detectives scored 10 in every round)",
            "Score (0-10)", "Round (N = number of planted fakes)", ROOT / "debate.png")
    c3 = {a: conf[("3", a)] for a in agents if ("3", a) in conf}
    types = sorted(next(iter(c3.values())), key=lambda t: sum(c[t] for c in c3.values()))
    grouped([wrap(t) for t in types], {a: [c3[a][t] for t in types] for a in c3},
            (0, 100), range(0, 101, 20), lambda v: f"{v:g}%",
            "Detector confidence per fake type, round 3 only (confidence was recorded only in round 3)",
            "Confidence reported before scoring (%)", "Fake type (sorted by mean confidence, lowest first)",
            ROOT / "confidence.png")


if __name__ == "__main__":
    main()

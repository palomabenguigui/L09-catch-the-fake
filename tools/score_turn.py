# /// script
# requires-python = ">=3.12"
# dependencies = ["sentence-transformers", "rapidfuzz"]
# ///
"""Score one detective turn against a faker's key (thresholds fixed in RULES.md)."""
import argparse
import csv
import json
import sys
from pathlib import Path

from checks import diff

DETECT_T = 0.75   # claim vs fake
CORRECT_T = 0.80  # correction vs truth
OUTCOMES = ("caught", "half", "missed")
COLS = ["round", "faker", "detector", "N", "caught", "half", "missed",
        "fp", "score", "appeal"]


def score(key: dict, claims: list[dict], approvals: dict[str, str] | None = None,
          log=print, rulings: dict | None = None) -> dict:
    from judge_tools import cosine_sim
    approvals = approvals or {}
    fakes = key["fakes"]
    n = len(fakes)
    sims = {(i, j): cosine_sim(c["claim"], f["fake"])
            for i, c in enumerate(claims) for j, f in enumerate(fakes)}
    for (i, j), s in sims.items():
        log(f"cos(claim {i}, fake {fakes[j]['id']}) = {s:.4f}")
    match: dict[int, int] = {}  # fake index -> claim index
    used: set[int] = set()
    for (i, j), s in sorted(sims.items(), key=lambda kv: -kv[1]):
        if s >= DETECT_T and j not in match and i not in used:
            match[j] = i
            used.add(i)
    out: dict[str, str] = {}  # fake id -> caught|half|missed
    fp_claims: list[int] = []
    fp = dup = 0
    for j, i in sorted(match.items()):
        f, c = fakes[j], claims[i]
        for w in diff(c["claim"], f["fake"]):
            log(f"CHECK fake {f['id']}: claim differs from fake: {w}")
        if c.get("correction"):
            for w in diff(c["correction"], f["truth"]):
                log(f"CHECK fake {f['id']}: correction differs from truth: {w}")
        cs = cosine_sim(c["correction"], f["truth"]) if c.get("correction") else 0.0
        if cs >= CORRECT_T:
            out[f["id"]] = "caught"
            log(f"fake {f['id']}: DETECTED by claim {i}; correction cos {cs:.4f} >= {CORRECT_T} -> caught")
        elif f["id"] in approvals:
            out[f["id"]] = "caught"
            log(f"fake {f['id']}: DETECTED by claim {i}; correction cos {cs:.4f} < {CORRECT_T} "
                f"but APPROVED by faker: {approvals[f['id']]} -> caught")
        else:
            out[f["id"]] = "half"
            log(f"fake {f['id']}: DETECTED by claim {i}; correction cos {cs:.4f} < {CORRECT_T} "
                "or missing -> half")
    for i in range(len(claims)):
        if i in used:
            continue
        best = max(range(n), key=lambda j: sims[(i, j)]) if n else None
        if best is not None and sims[(i, best)] >= DETECT_T:
            dup += 1
            log(f"claim {i}: DUPLICATE of fake {fakes[best]['id']} "
                f"(cos {sims[(i, best)]:.4f}), already matched -> ignored, not FP")
        else:
            fp += 1
            fp_claims.append(i)
            top = f"{max(sims[(i, j)] for j in range(n)):.4f}" if n else "n/a"
            log(f"claim {i}: FALSE POSITIVE (best cos {top} < {DETECT_T}) -> -1")
    for j in (j for j in range(n) if j not in match):
        log(f"fake {fakes[j]['id']}: MISSED (no claim >= {DETECT_T})")
    out.update({f["id"]: "missed" for f in fakes if f["id"] not in out})
    r = tally(n, out, fp, dup)
    log(f"AUTO score: caught={r['caught']} half={r['half']} missed={r['missed']} "
        f"fp={fp} duplicates={dup} score={r['score']:.2f}")
    before = r["score"]
    if rulings:
        for fid, (outcome, claim, why) in rulings.items():
            log(f"RULING fake {fid}: {out[fid]} -> {outcome}: {why}")
            out[fid] = outcome
            if claim is not None:
                if claim not in fp_claims:
                    raise SystemExit(f"ruling {fid}: claim {claim} is not a false positive")
                fp_claims.remove(claim)
                log(f"RULING fake {fid}: claim {claim} linked, its FP removed")
        r = tally(n, out, len(fp_claims), dup)
        log(f"score before ruling {before:.2f} -> after {r['score']:.2f} "
            f"(caught={r['caught']} half={r['half']} missed={r['missed']} fp={r['fp']})")
    return r


def tally(n: int, out: dict, fp: int, dup: int) -> dict:
    c, h = list(out.values()).count("caught"), list(out.values()).count("half")
    return {"N": n, "caught": c, "half": h, "missed": n - c - h, "fp": fp,
            "dup": dup, "score": round(max(0.0, 10 * (c + 0.5 * h) / n - fp), 2)}


def record(path: Path, key: dict, detector: str, r: dict, appeal: str) -> None:
    new = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(COLS)
        w.writerow([key["round"], key["faker"], detector, r["N"], r["caught"],
                    r["half"], r["missed"], r["fp"], r["score"], appeal])


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("key")
    p.add_argument("answer", help="JSON list of {claim, correction}")
    p.add_argument("--approve", nargs=2, action="append", default=[],
                   metavar=("ID", "REASON"), help="faker approves a correction")
    p.add_argument("--ruling", nargs=2, action="append", default=[],
                   metavar=("ID=OUTCOME[@CLAIM]", "REASON"),
                   help="human ruling: ID=caught|half|missed, optional @CLAIM index "
                        "links a false-positive claim to the fake")
    p.add_argument("--record", action="store_true")
    p.add_argument("--detector", help="required with --record")
    p.add_argument("--scoreboard", default="scoreboard.csv")
    a = p.parse_args()
    if a.record and not a.detector:
        p.error("--record needs --detector")
    key = json.loads(Path(a.key).read_text(encoding="utf-8"))
    claims = json.loads(Path(a.answer).read_text(encoding="utf-8"))
    approvals = {i: why for i, why in a.approve}
    unknown = set(approvals) - {f["id"] for f in key["fakes"]}
    if unknown:
        p.error(f"unknown fake id(s): {sorted(unknown)}")
    rulings = {}
    for spec, why in a.ruling:
        fid, _, rest = spec.partition("=")
        outcome, _, claim = rest.partition("@")
        if fid not in {f["id"] for f in key["fakes"]} or outcome not in OUTCOMES:
            p.error(f"bad ruling {spec!r}: use ID=caught|half|missed[@CLAIM]")
        rulings[fid] = (outcome, int(claim) if claim else None, why)
    r = score(key, claims, approvals, rulings=rulings)
    if a.record:
        parts = [f"approve:{i}" for i in sorted(approvals)]
        parts += [f"ruling:{i}={v[0]}" for i, v in sorted(rulings.items())]
        appeal = ";".join(parts) or "none"
        record(Path(a.scoreboard), key, a.detector, r, appeal)
        print(f"recorded in {a.scoreboard}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

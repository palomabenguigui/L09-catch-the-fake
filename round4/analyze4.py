# /// script
# requires-python = ">=3.12"
# dependencies = ["sentence-transformers", "rapidfuzz"]
# ///
"""Round 4 analysis: reads keys, texts and detector answers; recomputes the scores with
tools/score_turn.py (same thresholds), counts traps accused, the score without the arguable fake,
and the confidence on correct claims vs false positives. Writes nothing except raw/analysis4.json. Needs only published files (keys/, texts/, raw/answer-*.json)."""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))
from judge_tools import cosine_sim  # noqa: E402
from score_turn import DETECT_T, score  # noqa: E402

ARGUABLE = {"sonnet": "f4"}  # writer -> arguable fake id (see keys/arguable.txt; hash in HASHES.md)
POSTHOC = {"sonnet": {"f2", "f4"}}  # fakes left out in the analysis added after the results (RESULTS.md); printed only


def log_of(key, claims):
    logs = []
    r = score(key, claims, log=logs.append)
    matched = {}
    for line in logs:
        m = re.match(r"fake (\w+): DETECTED by claim (\d+)", line)
        if m:
            matched[m[1]] = int(m[2])
    return r, matched, logs


def main():
    out, per_det, post = {}, {}, {}
    for det in ("sonnet", "haiku"):
        for w in ("sonnet", "haiku"):
            key = json.loads((HERE / "keys" / f"r4-{w}-key.json").read_text())
            claims = json.loads((HERE / "raw" / f"answer-{det}-on-{w}.json").read_text())
            text = (HERE / "texts" / f"r4-{w}-text.md").read_text().strip()
            sents = re.split(r"(?<=[.!?])\s+", text)
            r, matched, logs = log_of(key, claims)
            by_claim = {i: fid for fid, i in matched.items()}
            fps, traps_acc = [], 0
            for i, c in enumerate(claims):
                if i in by_claim:
                    continue
                sims = [(cosine_sim(c["claim"], s), s) for s in sents]
                best = max(sims)
                trap = [t["id"] for t in key["traps"] if cosine_sim(c["claim"], t["sentence"]) >= DETECT_T]
                traps_acc += bool(trap)
                role = ("trap " + trap[0]) if trap else next(
                    (f"fake {f['id']}" for f in key["fakes"] if f["fake"] == best[1]), "plain true sentence")
                fps.append({"claim": c["claim"], "closest_text_sentence": best[1], "closest_cos": round(best[0], 3),
                            "closest_is": role, "confidence": c["confidence"]})
            res = {"main": r, "traps_accused": traps_acc, "fps": fps, "matched": matched,
                   "missed": [f["id"] for f in key["fakes"] if f["id"] not in matched],
                   "conf_correct": [claims[i]["confidence"] for i in by_claim],
                   "conf_fp": [c["confidence"] for c in [claims[i] for i in range(len(claims)) if i not in by_claim]]}
            arg = ARGUABLE.get(w)
            if arg:  # leave the arguable fake out of N; a claim on it is neither caught nor FP
                k2 = dict(key, fakes=[f for f in key["fakes"] if f["id"] != arg])
                c2 = [c for i, c in enumerate(claims) if i != matched.get(arg)]
                res["without_arguable"] = score(k2, c2, log=lambda *_: None)
                res["arguable_detected"] = arg in matched
            else:
                res["without_arguable"] = None
            out[f"{det}-on-{w}"] = res
            drop = POSTHOC.get(w, set())
            k3 = dict(key, fakes=[f for f in key["fakes"] if f["id"] not in drop])
            c3 = [c for i, c in enumerate(claims) if i not in {matched[x] for x in drop if x in matched}]
            post.setdefault(det, []).append(score(k3, c3, log=lambda *_: None)["score"])
            per_det.setdefault(det, []).append(res)
    (HERE / "raw" / "analysis4.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
    for k, v in out.items():
        wa = v["without_arguable"]
        print(f"{k}: score {v['main']['score']} caught {v['main']['caught']} half {v['main']['half']} missed {v['main']['missed']} "
              f"fp {v['main']['fp']} traps_accused {v['traps_accused']} | without arguable: "
              f"{(wa['score'], 'N=' + str(wa['N']), 'caught=' + str(wa['caught']), 'fp=' + str(wa['fp'])) if wa else 'same (no arguable fake in this text)'}")
    for det, rs in per_det.items():
        cc = [x for r in rs for x in r["conf_correct"]]
        cf = [x for r in rs for x in r["conf_fp"]]
        print(f"{det}: total score {sum(r['main']['score'] for r in rs)}, caught {sum(r['main']['caught'] for r in rs)}/10, "
              f"fp {sum(r['main']['fp'] for r in rs)}, traps accused {sum(r['traps_accused'] for r in rs)}, "
              f"avg conf correct {sum(cc) / len(cc):.1f} (n={len(cc)}), avg conf FP "
              f"{(sum(cf) / len(cf)) if cf else float('nan'):.1f} (n={len(cf)})")
    print("post-hoc totals, Sonnet's f2 and f4 left out:", {d: round(sum(x), 2) for d, x in post.items()}, {d: [round(y, 2) for y in x] for d, x in post.items()})
    for k, v in out.items():
        for f in v["fps"]:
            print("FP", k, json.dumps(f, ensure_ascii=False))


if __name__ == "__main__":
    main()

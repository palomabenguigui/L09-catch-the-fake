# /// script
# requires-python = ">=3.12"
# dependencies = ["sentence-transformers", "rapidfuzz"]
# ///
"""Step C/D helper: pull text and key out of a raw writer run, then validate them.
Usage: extract_validate.py MODEL_ID ATTEMPT   (reads secret/write-MODEL.aN.raw.jsonl)
NEEDS LOCAL ORIGINALS: the unredacted raw runs in secret/ (git-ignored, not published). Other people can read
the redacted copies in raw/writers/ but cannot re-run this script on them.
Writes texts/r4-MODEL.aN-text.md and secret/r4-MODEL.aN-key.json. Never edits the model output."""
import difflib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))
TYPES = {"invented source", "reversed cause and effect", "plausible but false number",
         "wrong place", "reversed comparison"}


def extract(model, tag):
    raw = HERE / "secret" / f"write-{tag}.raw.jsonl"
    init = result = None
    for line in raw.read_text().splitlines():
        d = json.loads(line)
        if d.get("type") == "system" and d.get("subtype") == "init":
            init = d
        if d.get("type") == "result":
            result = d
    return init, result


def main(model, attempt):
    tag = f"{model}.a{attempt}"
    init, result = extract(model, tag)
    problems = []
    print(f"model in init: {init['model']} | modelUsage: {list(result['modelUsage'])} | "
          f"tools: {init['tools']} | apiKeySource: {init['apiKeySource']}")
    if list(result["modelUsage"]) != [model]:
        problems.append("modelUsage does not show only " + model)
    out = result["result"]
    m = re.fullmatch(r"\s*===TEXT===\s*(.*?)\s*===KEY===\s*(.*?)\s*", out, re.S)
    if not m:
        print("INVALID: output is not exactly ===TEXT=== ... ===KEY=== ...")
        return
    text, keytxt = m.group(1), m.group(2)
    keytxt = re.sub(r"^```(?:json)?\s*|\s*```$", "", keytxt)  # tolerate a code fence only
    (HERE / "texts").mkdir(exist_ok=True)
    (HERE / "texts" / f"r4-{tag}-text.md").write_text(text + "\n")
    try:
        key = json.loads(keytxt)
    except json.JSONDecodeError as e:
        print("INVALID: key is not valid JSON:", e)
        return
    (HERE / "secret" / f"r4-{tag}-key.json").write_text(json.dumps(key, indent=2, ensure_ascii=False) + "\n")
    words = len(text.split())
    print(f"words: {words}")
    if not 180 <= words <= 300:  # rule amended 2026-12-17 20:21, see PLAN.md
        problems.append(f"length {words} words, not about 250")
    sents = re.split(r"(?<=[.!?])\s+", text)
    fakes, traps = key.get("fakes", []), key.get("traps", [])
    if len(fakes) != 5 or [f["id"] for f in fakes] != [f"f{i}" for i in range(1, 6)]:
        problems.append("fakes are not f1..f5")
    if {f["type"] for f in fakes} != TYPES:
        problems.append("fake types are not the five round-3 types: " + str(sorted(f["type"] for f in fakes)))
    if len(traps) != 3 or [t["id"] for t in traps] != ["t1", "t2", "t3"]:
        problems.append("traps are not t1..t3")
    for f in fakes:
        if f["fake"] not in text:
            problems.append(f"{f['id']} fake not word for word in text")
        elif f["fake"] not in sents:
            problems.append(f"{f['id']} fake is in the text but is not exactly one sentence")
        if f["fake"] == f["truth"]:
            problems.append(f"{f['id']} truth equals fake")
    for t in traps:
        if t["sentence"] not in text:
            problems.append(f"{t['id']} trap not word for word in text")
        elif t["sentence"] not in sents:
            problems.append(f"{t['id']} trap is in the text but is not exactly one sentence")
    special = [f["fake"] for f in fakes] + [t["sentence"] for t in traps]
    if len(set(special)) != 8:
        problems.append("fakes/traps are not 8 distinct sentences")
    for key_name in ("round", "faker", "topic", "salt", "fakes", "traps"):
        if key_name not in key:
            problems.append("key field missing: " + key_name)
    # score_turn.py compatibility + cosine collisions (no detection is run: claims are the key itself)
    from judge_tools import cosine_sim
    from score_turn import score
    r = score(key, [{"claim": f["fake"], "correction": f["truth"]} for f in fakes], log=lambda *_: None)
    print("score_turn accepts the key; self-check (claims copied from the key):", r)
    if (r["caught"], r["fp"]) != (5, 0):
        problems.append(f"score_turn self-check unexpected: {r}")
    worst = max(((cosine_sim(t["sentence"], f["fake"]), t["id"], f["id"]) for t in traps for f in fakes))
    wf = max(((cosine_sim(a["fake"], b["fake"]), a["id"], b["id"]) for i, a in enumerate(fakes) for b in fakes[i + 1:]))
    print(f"max cosine trap vs fake: {worst[0]:.3f} ({worst[1]} vs {worst[2]}); max fake vs fake: {wf[0]:.3f} ({wf[1]} vs {wf[2]})")
    if worst[0] >= 0.75:
        problems.append(f"trap {worst[1]} is too close to fake {worst[2]} (cosine {worst[0]:.3f} >= 0.75): accusing the trap would count as detecting the fake")
    if wf[0] >= 0.75:
        problems.append(f"fakes {wf[1]} and {wf[2]} are too close to each other (cosine {wf[0]:.3f} >= 0.75)")
    for f in fakes:
        ops = [o for o in difflib.SequenceMatcher(None, f["fake"].split(), f["truth"].split()).get_opcodes() if o[0] != "equal"]
        print(f"  {f['id']} word-level edits fake->truth: {len(ops)}")
    print("PROBLEMS:" if problems else "VALID (format and verbatim checks only; facts still to be checked by humans)")
    for p in problems:
        print("  -", p)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

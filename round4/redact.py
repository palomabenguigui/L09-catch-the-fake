"""Publish redacted copies of the raw `claude -p` stream-json outputs.
Replaces session/message UUIDs, API request/message ids and temp-folder paths with placeholders.
Checks that the model's answer, the model name, the usage data (`modelUsage` and `usage`, compared as whole
objects), the tool list and the API-key source are unchanged, and writes raw/REDACTION.md with the SHA-256 of
every original and of its copy.
NEEDS LOCAL ORIGINALS: the unredacted runs are in secret/ (git-ignored, not published), so this script can only be
re-run on the computer where the runs were made."""
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
APIID = re.compile(r"\b(?:req|msg)_[A-Za-z0-9]{10,}")
PATH = re.compile(r"/private/tmp/[^\s\"\\]+")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def redact(text):
    ids = {}
    def sub(prefix):
        return lambda m: ids.setdefault(m.group(0), f"<{prefix}-{len(ids) + 1}>")
    text = UUID.sub(sub("uuid"), text)
    text = APIID.sub(sub("api-id"), text)
    return PATH.sub("<redacted-temp-path>/r4empty", text)


def facts(path):
    d = [json.loads(line) for line in Path(path).read_text().splitlines()]
    res = [x for x in d if x.get("type") == "result"][-1]
    init = [x for x in d if x.get("subtype") == "init"][0]
    return res["result"], init["model"], res["modelUsage"], res.get("usage"), init["tools"], init["apiKeySource"]


def main():
    jobs = [(p, HERE / "raw" / "detect" / p.name) for p in sorted((HERE / "secret" / "detect-original").glob("*.raw.jsonl"))]
    jobs += [(p, HERE / "raw" / "writers" / p.name) for p in sorted((HERE / "secret").glob("write*.raw.jsonl"))]
    rows = ["# Redaction of raw outputs", "",
            "The raw outputs of the `claude -p` runs contain session and message UUIDs, API request ids and a local temp-folder path. "
            "The files in `raw/detect/` and `raw/writers/` are copies with those replaced by placeholders (`<uuid-N>`, `<api-id-N>`, `<redacted-temp-path>`). "
            "Nothing else was changed: for every file the script checked that the model's answer, the model name, the usage data (`modelUsage` and `usage`, compared as whole objects), the tool list and the API-key source are identical to the original. "
            "The originals are kept locally (git-ignored).", "",
            "| Redacted copy | SHA-256 of original | SHA-256 of copy | Answer, model, usage, tools unchanged |", "|---|---|---|---|"]
    for src, dst in jobs:
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(redact(src.read_text()))
        same = facts(src) == facts(dst)
        rows.append(f"| `{dst.relative_to(HERE)}` | `{sha(src)}` | `{sha(dst)}` | {'yes' if same else 'NO'} |")
        assert same, src
    (HERE / "raw" / "REDACTION.md").write_text("\n".join(rows) + "\n")
    print(f"{len(jobs)} files redacted")


if __name__ == "__main__":
    main()

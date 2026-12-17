# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Key file tools: new (add salt), hash (SHA-256 of exact bytes), verify."""
import argparse
import hashlib
import json
import secrets
import sys
from pathlib import Path


def load(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def sha256(path: str) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def cmd_new(path: str) -> int:
    key = load(path)
    if key.get("salt"):
        print("REFUSED: key already has a salt.", file=sys.stderr)
        return 1
    key["salt"] = secrets.token_hex(16)
    Path(path).write_text(json.dumps(key, indent=2, ensure_ascii=False) + "\n",
                          encoding="utf-8")
    print(f"salt added to {path}")
    return 0


def cmd_hash(path: str) -> int:
    if not load(path).get("salt"):
        print("REFUSED: key has no salt; run 'new' first.", file=sys.stderr)
        return 1
    print(sha256(path))
    return 0


def cmd_verify(path: str, expected: str) -> int:
    ok = sha256(path) == expected.strip().lower()
    print("MATCH" if ok else "VOID")
    return 0 if ok else 2


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("new").add_argument("key")
    sub.add_parser("hash").add_argument("key")
    v = sub.add_parser("verify")
    v.add_argument("key")
    v.add_argument("hash")
    a = p.parse_args()
    if a.cmd == "new":
        return cmd_new(a.key)
    if a.cmd == "hash":
        return cmd_hash(a.key)
    return cmd_verify(a.key, a.hash)


if __name__ == "__main__":
    sys.exit(main())

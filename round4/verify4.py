"""Verify every hash published in HASHES.md (commit 931dcd3, before any detection) against the files
in this folder. Keys are checked with tools/keyhash.py verify; everything else with SHA-256."""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ROWS = re.findall(r"^\| (.+?) \| ([0-9a-f]{64}) \|$", (HERE / "HASHES.md").read_text(), re.M)
FILES = {"Sonnet's key": "keys/r4-sonnet-key.json", "Haiku's key": "keys/r4-haiku-key.json",
         "Private note": "keys/arguable.txt"}


def main():
    bad = 0
    for name, h in ROWS:
        key = next((v for k, v in FILES.items() if name.startswith(k)), None)
        path = HERE / (key or name)
        if name.startswith(("Sonnet's key", "Haiku's key")):
            r = subprocess.run([sys.executable, str(ROOT / "tools" / "keyhash.py"), "verify", str(path), h],
                               capture_output=True, text=True)
            ok = "MATCH" in r.stdout
        else:
            ok = hashlib.sha256(path.read_bytes()).hexdigest() == h
        bad += not ok
        print(f"{'MATCH' if ok else 'VOID '} {path.relative_to(HERE)}  {h[:16]}...")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()

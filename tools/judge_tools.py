# /// script
# requires-python = ">=3.12"
# dependencies = ["sentence-transformers", "rapidfuzz"]
# ///
"""Similarity metrics for the judge: Levenshtein and embedding cosine."""
import argparse
import json
import sys
from functools import lru_cache
from pathlib import Path

from rapidfuzz.distance import Levenshtein

MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"
MAX_TOKENS = 128  # the embedding model truncates beyond this
MAX_WORDS = 75    # project rule: test texts are 60-75 words

ORIG = "Dr. Cohen did not approve the budget for 2025, because the report arrived late."
R1 = "Dr. Cohen did not approve the 2025 budget because the report came late."
R3 = "Dr. Kahn approved the budget for 2025, although the report arrived late."


@lru_cache(maxsize=1)
def _model():
    from sentence_transformers import SentenceTransformer
    # CPU only: torch's MPS backend crashes on this macOS version.
    return SentenceTransformer(MODEL_NAME, device="cpu")


def warn_if_long(text: str, label: str = "text") -> None:
    """Warn on stderr when a text exceeds the word or token limit."""
    words = len(text.split())
    tokens = len(_model().tokenizer(text)["input_ids"])
    if words > MAX_WORDS or tokens > MAX_TOKENS:
        print(f"WARNING: {label} has {words} words / {tokens} tokens "
              f"(limit {MAX_WORDS} words / {MAX_TOKENS} tokens); "
              "the embedding will be truncated.", file=sys.stderr)


def levenshtein_sim(a: str, b: str) -> float:
    """1 - edit distance / length of the longer string."""
    longest = max(len(a), len(b))
    if longest == 0:
        return 1.0
    return 1 - Levenshtein.distance(a, b) / longest


def cosine_sim(a: str, b: str) -> float:
    """Dot product of the normalized sentence embeddings."""
    va, vb = _model().encode([a, b], normalize_embeddings=True)
    return float(va @ vb)


def cosine_dist(a: str, b: str) -> float:
    return 1 - cosine_sim(a, b)


def metrics(a: str, b: str) -> dict[str, float]:
    cs = cosine_sim(a, b)
    return {"levenshtein_sim": levenshtein_sim(a, b),
            "cosine_sim": cs, "cosine_dist": 1 - cs}


def selftest() -> None:
    pairs = [("ORIG vs R1", ORIG, R1), ("ORIG vs R3", ORIG, R3)]
    print(f"{'pair':<12} {'levenshtein_sim':>16} {'cosine_sim':>11} {'cosine_dist':>12}")
    for name, a, b in pairs:
        m = metrics(a, b)
        print(f"{name:<12} {m['levenshtein_sim']:>16.4f} "
              f"{m['cosine_sim']:>11.4f} {m['cosine_dist']:>12.4f}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file_a", nargs="?")
    p.add_argument("file_b", nargs="?")
    p.add_argument("--selftest", action="store_true")
    args = p.parse_args()
    if args.selftest:
        return selftest()
    if not (args.file_a and args.file_b):
        p.error("give FILE_A and FILE_B, or use --selftest")
    a = Path(args.file_a).read_text(encoding="utf-8").strip()
    b = Path(args.file_b).read_text(encoding="utf-8").strip()
    warn_if_long(a, args.file_a)
    warn_if_long(b, args.file_b)
    print(json.dumps(metrics(a, b), indent=2))


if __name__ == "__main__":
    main()

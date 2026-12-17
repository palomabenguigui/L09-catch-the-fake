"""CHECK warnings: digits and negation words must agree. Never changes a score."""
import re

NEG = {"not", "no", "never", "none", "nobody", "nothing", "neither", "nor",
       "without", "cannot", "n't"}


def features(text: str) -> tuple[list[str], list[str]]:
    t = text.lower().replace("n't", " n't")
    nums = sorted(re.findall(r"\d+(?:[.,]\d+)*", t))
    negs = sorted(w for w in re.findall(r"n't|[a-z]+", t) if w in NEG)
    return nums, negs


def diff(a: str, b: str) -> list[str]:
    """Differences between two texts, as readable strings (empty if none)."""
    (na, ga), (nb, gb) = features(a), features(b)
    out = []
    if na != nb:
        out.append(f"digits {na} vs {nb}")
    if ga != gb:
        out.append(f"negations {ga} vs {gb}")
    return out

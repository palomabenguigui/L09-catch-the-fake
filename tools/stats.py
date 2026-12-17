"""Statistics quoted in README.md, debate.md and round4/RESULTS.md. Standard library only.
Reads the counts from scoreboard.csv, round4/scoreboard.csv and round4/raw/analysis4.json.
Run: python3 tools/stats.py   (prints the result and writes results/stats.md)"""
import csv
import json
import math
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parent.parent
OUT = []


def say(line=""):
    OUT.append(line)


def pmf(k, n, p):
    return math.comb(n, k) * p**k * (1 - p) ** (n - k)


def clopper_pearson(k, n, alpha=0.05):
    """Exact two-sided CI: bisection on the binomial tail probabilities."""
    def bisect(f):
        lo, hi = 0.0, 1.0
        for _ in range(200):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if f(mid) else (lo, mid)
        return lo
    low = 0.0 if k == 0 else bisect(lambda p: sum(pmf(i, n, p) for i in range(k, n + 1)) < alpha / 2)
    up = 1.0 if k == n else bisect(lambda p: sum(pmf(i, n, p) for i in range(0, k + 1)) > alpha / 2)
    return low, up


def fisher(a, b, c, d):
    """Two-sided Fisher exact test on [[a, b], [c, d]] (sum of tables no more likely than the observed one)."""
    r1, c1, n = a + b, a + c, a + b + c + d
    prob = lambda x: math.comb(c1, x) * math.comb(n - c1, r1 - x) / math.comb(n, r1)
    obs = prob(a)
    return min(1.0, sum(prob(x) for x in range(max(0, r1 - (n - c1)), min(r1, c1) + 1) if prob(x) <= obs * (1 + 1e-9)))


def mcnemar_exact(only1, only2):
    n = only1 + only2
    return min(1.0, 2 * sum(pmf(i, n, 0.5) for i in range(0, min(only1, only2) + 1)))


def rows(path):
    return list(csv.DictReader(open(ROOT / path)))


def totals(path, who):
    r = [x for x in rows(path) if x["detector"] == who]
    return sum(int(x["caught"]) + 0 for x in r), sum(int(x["N"]) for x in r), len(r)


def main():
    say("# Statistics\n")
    say("Made by `tools/stats.py`. Standard library only. Counts are read from `scoreboard.csv`, `round4/scoreboard.csv` and `round4/raw/analysis4.json`.\n")
    ca, na, rounds = totals("scoreboard.csv", "agent-a")
    cb, nb, _ = totals("scoreboard.csv", "agent-b")
    say("## 1. Exact 95% confidence interval for a perfect detective (rounds 1 to 3)\n")
    lo, up = clopper_pearson(ca, na)
    say(f"- Method: Clopper-Pearson exact interval, two-sided, alpha = 0.05 (for k = n the lower limit is (alpha/2)^(1/n)).")
    say(f"- Input: agent-a caught {ca} of {na} fakes.")
    say(f"- Result: **{lo:.1%} to {up:.1%}**. (Check: 0.025^(1/{na}) = {0.025 ** (1 / na):.4f}.)\n")
    say("## 2. Fisher's exact test, agent-a against agent-b (rounds 1 to 3)\n")
    say("- Method: two-sided Fisher exact test on the table [[caught, missed], [caught, missed]].")
    say(f"- Input: agent-a {ca} of {na}, agent-b {cb} of {nb}.")
    say(f"- Result: **p = {fisher(ca, na - ca, cb, nb - cb):.3f}**\n")
    say("## 3. Sign test (hypothetical)\n")
    say("- Method: two-sided sign test, p = 2 x (1/2)^n when one agent wins all n rounds. This is a hypothetical: in the real game every round was a tie.")
    say(f"- Input: n = {rounds} rounds (number of rows per detective in `scoreboard.csv`), all won by the same agent.")
    say(f"- Result: **p = {min(1.0, 2 * 0.5 ** rounds):.2f}**\n")
    say("## 4. Sample size to tell a 90% detective from a 70% one\n")
    p1, p2, alpha, power = 0.9, 0.7, 0.05, 0.8
    za, zb, pb = NormalDist().inv_cdf(1 - alpha / 2), NormalDist().inv_cdf(power), (p1 + p2) / 2
    n = (za * math.sqrt(2 * pb * (1 - pb)) + zb * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2 / (p1 - p2) ** 2
    say("- Method: normal approximation for two proportions, n per group = (z(1-alpha/2) x sqrt(2 x pbar x (1-pbar)) + z(power) x sqrt(p1 x (1-p1) + p2 x (1-p2)))^2 / (p1 - p2)^2.")
    say(f"- Inputs (chosen, not measured): p1 = {p1}, p2 = {p2}, alpha = {alpha}, power = {power}; z(1-alpha/2) = {za:.4f}, z(power) = {zb:.4f}, pbar = {pb}.")
    say(f"- Result: n = {n:.1f}, so **{math.ceil(n)} fakes per detective**.\n")
    cs, ns, _ = totals("round4/scoreboard.csv", "claude-sonnet-5-5")
    ch, nh, _ = totals("round4/scoreboard.csv", "claude-haiku-5-5")
    say("## 5. Fisher's exact test, round 4 (Sonnet against Haiku)\n")
    say("- Method: two-sided Fisher exact test on [[caught, missed], [caught, missed]]. It treats the 10 fakes of each detective as independent, which they are not (the same detective model saw both texts, and some fakes are the same type).")
    say(f"- Input: Sonnet {cs} of {ns}, Haiku {ch} of {nh}.")
    say(f"- Result: **p = {fisher(cs, ns - cs, ch, nh - ch):.3f}**\n")
    a = json.loads((ROOT / "round4/raw/analysis4.json").read_text())
    pairs = []
    for w in ("sonnet", "haiku"):
        for f in ("f1", "f2", "f3", "f4", "f5"):
            pairs.append((w, f, f in a[f"sonnet-on-{w}"]["matched"], f in a[f"haiku-on-{w}"]["matched"]))
    only_s = sum(1 for p in pairs if p[2] and not p[3])
    only_h = sum(1 for p in pairs if p[3] and not p[2])
    both = sum(1 for p in pairs if p[2] and p[3])
    say("## 6. Exact McNemar test, round 4 (paired fakes)\n")
    say("- Method: both detective models judged the same 10 fakes (5 in each text), so the data are paired. Exact McNemar test: only the fakes caught by one model and not the other count. Two-sided p = 2 x P(X <= min(b, c)) with X ~ Binomial(b + c, 1/2).")
    say(f"- Input (from `round4/raw/analysis4.json`): caught by both {both}, only by Sonnet {only_s}, only by Haiku {only_h}, by neither {10 - both - only_s - only_h}.")
    say(f"- Result: **p = {mcnemar_exact(only_s, only_h):.3f}**. The conclusion does not change: 4 against 0 is the strongest possible result with 4 disagreements, and it is still not significant at 0.05.\n")
    Path(ROOT / "results" / "stats.md").write_text("\n".join(OUT), encoding="utf-8")
    print("\n".join(OUT))


if __name__ == "__main__":
    main()

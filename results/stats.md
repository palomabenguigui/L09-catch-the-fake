# Statistics

Made by `tools/stats.py`. Standard library only. Counts are read from `scoreboard.csv`, `round4/scoreboard.csv` and `round4/raw/analysis4.json`.

## 1. Exact 95% confidence interval for a perfect detective (rounds 1 to 3)

- Method: Clopper-Pearson exact interval, two-sided, alpha = 0.05 (for k = n the lower limit is (alpha/2)^(1/n)).
- Input: agent-a caught 9 of 9 fakes.
- Result: **66.4% to 100.0%**. (Check: 0.025^(1/9) = 0.6637.)

## 2. Fisher's exact test, agent-a against agent-b (rounds 1 to 3)

- Method: two-sided Fisher exact test on the table [[caught, missed], [caught, missed]].
- Input: agent-a 9 of 9, agent-b 9 of 9.
- Result: **p = 1.000**

## 3. Sign test (hypothetical)

- Method: two-sided sign test, p = 2 x (1/2)^n when one agent wins all n rounds. This is a hypothetical: in the real game every round was a tie.
- Input: n = 3 rounds (number of rows per detective in `scoreboard.csv`), all won by the same agent.
- Result: **p = 0.25**

## 4. Sample size to tell a 90% detective from a 70% one

- Method: normal approximation for two proportions, n per group = (z(1-alpha/2) x sqrt(2 x pbar x (1-pbar)) + z(power) x sqrt(p1 x (1-p1) + p2 x (1-p2)))^2 / (p1 - p2)^2.
- Inputs (chosen, not measured): p1 = 0.9, p2 = 0.7, alpha = 0.05, power = 0.8; z(1-alpha/2) = 1.9600, z(power) = 0.8416, pbar = 0.8.
- Result: n = 61.6, so **62 fakes per detective**.

## 5. Fisher's exact test, round 4 (Sonnet against Haiku)

- Method: two-sided Fisher exact test on [[caught, missed], [caught, missed]]. It treats the 10 fakes of each detective as independent, which they are not (the same detective model saw both texts, and some fakes are the same type).
- Input: Sonnet 7 of 10, Haiku 3 of 10.
- Result: **p = 0.179**

## 6. Exact McNemar test, round 4 (paired fakes)

- Method: both detective models judged the same 10 fakes (5 in each text), so the data are paired. Exact McNemar test: only the fakes caught by one model and not the other count. Two-sided p = 2 x P(X <= min(b, c)) with X ~ Binomial(b + c, 1/2).
- Input (from `round4/raw/analysis4.json`): caught by both 3, only by Sonnet 4, only by Haiku 0, by neither 3.
- Result: **p = 0.125**. The conclusion does not change: 4 against 0 is the strongest possible result with 4 disagreements, and it is still not significant at 0.05.

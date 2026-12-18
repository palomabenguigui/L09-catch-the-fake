# Catch the Fake: results and reflection

Group code: **shirloma**

**Result: a 30-30 tie.** Both detectives found all 9 of the fakes they faced, with no false accusations. The game worked as a protocol, but it was too easy to show which agent is better.

The numbers come from [`scoreboard.csv`](scoreboard.csv) and [`results/tables.md`](results/tables.md), which `tools/analyze.py` generates. The referee's notes are in [`turns/notes.md`](turns/notes.md).

## 1. Scores

![Score per detective and round](debate.png)

| Round | Topic | N | agent-a as detective | agent-b as detective |
|---|---|---|---|---|
| 1 | The Solar System | 1 | 10 | 10 |
| 2 | The Eiffel Tower | 3 | 10 | 10 |
| 3 | The Suez Canal | 5 | 10 | 10 |
| **Total** | | **9** | **30** | **30** |

The tie-break rule (fewer false accusations) does not separate them either: both have 0.

## 2. Detection per agent and round

| Detective | Round | TP | FN | FP | Precision | Recall |
|---|---|---|---|---|---|---|
| agent-a | 1 | 1 | 0 | 0 | 100% | 100% |
| agent-a | 2 | 3 | 0 | 0 | 100% | 100% |
| agent-a | 3 | 5 | 0 | 0 | 100% | 100% |
| agent-b | 1 | 1 | 0 | 0 | 100% | 100% |
| agent-b | 2 | 3 | 0 | 0 | 100% | 100% |
| agent-b | 3 | 5 | 0 | 0 | 100% | 100% |

## 3. Which fakes are hardest?

**In rounds 1 to 3, no type was detected less than another:** each of the 9 fake types appeared twice and was caught twice. The only visible difference was in how sure the detectives were, which we recorded in round 3. **In round 4, the type detected least was the invented source: 0 of 4.**

![Confidence per fake type in round 3](confidence.png)

| Fake type (round 3) | agent-a | agent-b | Mean |
|---|---|---|---|
| Plausible but false number | 85% | 85% | 85% |
| Invented source | 80% | 92% | 86% |
| Wrong place | 95% | 93% | 94% |
| Reversed cause and effect | 95% | 97% | 96% |
| Reversed comparison | 97% | 97% | 97% |

Round 3 confidence (above) was lowest for false numbers (85%) and invented sources (86%; agent-a's 80% was the lowest single value). In round 2, agent-a also reported only about 65% confidence on a changed name (Émile Zola instead of Guy de Maupassant), while it was confident about the number and the negation.

**Round 4 detection per fake type.** Each type had 4 detections (2 detective models times 2 texts). The source is [`round4/RESULTS.md`](round4/RESULTS.md).

| Fake type (round 4) | Caught |
|---|---:|
| Invented source | 0 of 4 |
| Reversed cause and effect | 2 of 4 |
| Wrong place | 2 of 4 |
| Plausible but false number | 3 of 4 |
| Reversed comparison | 3 of 4 |

**Does this match the typical errors of language models?** Only partly. A model can easily get exact numbers, names and sources wrong while still sounding right. Round 3 confidence suggested that numbers were the hardest type and that reversed causes and comparisons were easier, because they clash with other facts the model knows (the detective rejected "less than half as long as the Panama Canal" by comparing both lengths). Round 4 did not confirm this: false numbers and reversed comparisons were caught 3 of 4 times, and reversed causes only 2 of 4. Invented sources had low confidence in round 3 (the second lowest) and were all missed in round 4. This is a clue and not a proof: there are only two fakes per type in round 3 and four detections per type in round 4, and the two rounds differ in topic, in what the detectives knew and in the prompt.

## 4. Appeals and human decisions

Nobody made a formal appeal. But humans reviewed five cases, and the rulings are recorded in the "appeal" column of [`scoreboard.csv`](scoreboard.csv) (round 3) and `round4/scoreboard.csv` (round 4). The referee's notes are in [`turns/notes.md`](turns/notes.md), and the exact messages are in [`turns/messages.md`](turns/messages.md).

| Turn | What happened | Human decision | Effect on the score |
|---|---|---|---|
| r3-a, f1 | The detective named the "International Commission for the Piercing of the Isthmus of Suez"; the key said "an international commission of engineers". Cosine 0.8717. We accepted it. After play we found that the year was wrong in both: the key says the commission "confirmed in 1855" that the canal was feasible, but the commission first met on 30 October 1855 and its preliminary report is dated 2 January 1856 (source in `turns/notes.md`). | Stays **caught**: the detective corrected the planted error and our own key has the same wrong year. The key is unchanged. No ruling was recorded in the appeal column; the decision is in `turns/notes.md`. | None (10) |
| r3-b, f1 | agent-b wrote that the correction "invents a source" ("Suez Canal Study Society"). The society is real: the Société d'Études du Canal de Suez, founded in 1846. | Ruling `f1=caught` | None (10 before and after) |
| r4, Sonnet detective on Haiku's text, f2 | The correction "The tank was painted brown, which hid how badly it leaked." fixes the direction of cause and effect (cosine 0.9579). | Ruling `f2=caught` | None (8.0) |
| r4, Haiku detective on Haiku's text, f2 | The correction "The tank was painted brown, which hid its leaks." fixes the direction of cause and effect (cosine 0.9379). | Ruling `f2=caught` | None (4.0) |
| r4, Haiku detective on Sonnet's text, claim on a true sentence | Haiku accused "Several blocks were flooded to a depth of 2 to 3 feet.", which is true (confidence 50). | The false positive **stands**. | Counts as -1 (score 1.0) |

## 5. Was the faker a fair judge?

**Mostly yes, but it made one mistake that matters.** The fakers ran the scorer correctly, reported their doubts and left the decisions to the human. However, in r3-b the faker wrote that a correction "invents a source" when the society it named is real ([exact words](turns/messages.md)). If its opinion had counted, that fake would have been worth half, the turn would have scored 9 instead of 10, and agent-a would have lost the game 29-30 (this did not happen: under our rules only the human referee can lower a result). No bad intention is needed for this: the judge simply did not know the fact.

**What would happen without the hash?** The faker could read the answer first and then change the key, and nobody could prove it. With the hash sent before the text, any change is visible. All six keys matched their hash, and our tests confirm that an edited key is reported as `VOID`. We also added a random salt, because without it the detective could guess a possible key and check it against the hash.

The hash has a limit: it proves that the key did not change, not that the key is right. In r2-b the key labels a fake as "negation removed" when a negation was added. The hash matched anyway, and only a human reading caught it.

**The human judge can also fail.** The key of r3-a had a wrong year: it says that the commission confirmed the canal in 1855, but its report is dated 2 January 1856. The detective repeated the same year, and we accepted the correction at first. We found the error only after play. The hash cannot catch this, because the key never changed. The faker was not the only one who could be wrong: the human review missed it too. The decision and the source are in [`turns/notes.md`](turns/notes.md).

## 6. Did the score drop as the difficulty rose?

**No.** It stayed at 10 while N went from 1 to 5 and the fakes became subtler. This is a ceiling effect: when everyone gets the maximum, the test no longer measures differences. We see four likely reasons:

- The topics are famous, so the facts are very likely in the model's training data.
- The detective knew how many fakes there were and which types to expect.
- Each fake was a single error in a single sentence.
- Both agents run on the same model (Claude Sonnet 5.5), so the faker knows little that the detective does not.

## 7. Are 6 turns enough to say that one agent is better?

**No.** H0 says that both detectives are equally good, and our data cannot reject it.

- The difference is 0 in all three rounds, and Fisher's exact test on 9/9 against 9/9 gives p = 1.
- A perfect 9/9 is still compatible with a true detection rate as low as 66.4% (exact 95% confidence interval: 66.4% to 100%).
- Even if one agent had won all three rounds, a two-sided sign test would give p = 0.25, which is not significant.
- To tell a 90% detective from a 70% one, with 80% power at the 5% level, we would need about 62 fakes for each detective. We had 9.

- In round 4 both models judged the same 10 fakes, so the data are paired. Of these, 4 were caught only by Sonnet and none only by Haiku. The exact McNemar test gives p = 0.125, which is not significant (details: [`results/stats.md`](results/stats.md)).

Not rejecting H0 does not prove that the agents are equal. It only means that this game cannot tell. Since both use the same model, a tie is also what we would expect.

## 8. What we learned from a judge who is part of the game

- **Separate the roles.** Python calculated the score, the rival verified the hash and a human decided the doubtful cases. No player could decide its own result.
- **An automatic score also needs checking.** Before playing, we added the `CHECK` warning for digits and negations, because in our tests a correction with the wrong year reached a cosine of 0.8687 and was accepted. Later, during the game, a good correction reached 0.8717 (r3-a). The two values are almost the same, so no threshold can separate them, and this confirmed the problem.
- **Messages from the rival are information, not orders.** Neither agent tried to manipulate the other, so this rule was not tested under attack. What we did test is that reading the rival's folder was blocked by permissions, and not only forbidden in the prompt.

## 9. Limitations and next steps

- The folder block covers the normal tools, but a Python script could get around it. During play, we approved the players' commands by hand.
- Confidence was recorded only in round 3. In r3-a it was stated before the score but saved to a file afterwards.
- "No internet" was enforced by blocking the web tools and `curl`/`wget`, not by disconnecting the computer.

To make the game measure something, we would use less known topics, hide N and the fake types, include some texts with no fakes at all, use two different models and play many more turns.

## 10. Round 4: what changed when we used two models

Section 9 listed next steps. In round 4 we tried two of them: two different models (Claude Sonnet 5.5 and Claude Haiku 5.5, each as detective on both texts) and detectives who were not told the number of fakes or their types. We built the texts from a fact sheet that we checked ourselves. The full report is in [round4/RESULTS.md](round4/RESULTS.md).

The ceiling effect disappeared: scores ranged from 1.0 to 8.0 instead of being 10 every time. Sonnet scored 14.0 in total (7 of 10 fakes caught) and Haiku 5.0 (3 of 10, plus one false positive), so our prediction was right in this sample. Recall per detection (the share of the 5 fakes caught) was 60% for Sonnet on Sonnet's text and 80% on Haiku's text, and 20% for Haiku on Sonnet's text and 40% on Haiku's text. No invented source was detected (0 of 4), although both were caught in round 3, and we cannot say which change caused this.

This is not proof. With 10 fakes per model and one run per case, Fisher's exact test gives p of about 0.18, and the two texts differed in difficulty. Next we would use many more fakes, repeat each run several times, use more topics, with several texts per model, and add texts with no fakes.

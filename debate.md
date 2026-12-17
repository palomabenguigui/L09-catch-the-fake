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

By detection rate, none: each of the 9 fake types appeared twice and was caught twice. The only visible difference is in how sure the detectives were, which we recorded in round 3.

![Confidence per fake type in round 3](confidence.png)

| Fake type (round 3) | agent-a | agent-b | Mean |
|---|---|---|---|
| Plausible but false number | 85% | 85% | 85% |
| Invented source | 80% | 92% | 86% |
| Wrong place | 95% | 93% | 94% |
| Reversed cause and effect | 95% | 97% | 96% |
| Reversed comparison | 97% | 97% | 97% |

In round 2, agent-a also reported only about 65% confidence on a changed name (Émile Zola instead of Guy de Maupassant), while it was confident about the number and the negation.

**Does this match the typical errors of language models?** It points that way. Exact numbers, names and sources are details that a model can easily get wrong while still sounding right. Reversed causes and comparisons were easier, because they clash with other facts the model knows: the detective rejected "less than half as long as the Panama Canal" by comparing both lengths. With only two fakes per type, this is a clue and not a proof.

## 4. Appeals and human decisions

There was no formal appeal. We reviewed two corrections by hand, both of the type "invented source".

| Turn | What happened | Human decision | Effect on the score |
|---|---|---|---|
| r3-a, f1 | The detective named the "International Commission for the Piercing of the Isthmus of Suez"; the key said "an international commission of engineers". Cosine 0.8717. | Accepted as correct, no ruling needed | None |
| r3-b, f1 | The faker said that the source in the correction, the "Suez Canal Study Society", was invented. It is real: the Société d'Études du Canal de Suez, founded in 1846. | Ruling: stays **caught** | None (10 before and after) |

## 5. Was the faker a fair judge?

**Mostly yes, but it made one mistake that matters.** The fakers ran the scorer correctly, reported their doubts and left the decisions to the human. However, in r3-b the faker called a real society invented. If its opinion had counted, that fake would have been worth half, the turn would have scored 9 instead of 10, and agent-a would have lost the game 29-30. No bad intention is needed for this: the judge simply did not know the fact.

**What would happen without the hash?** The faker could read the answer first and then change the key, and nobody could prove it. With the hash sent before the text, any change is visible. All six keys matched their hash, and our tests confirm that an edited key is reported as `VOID`. We also added a random salt, because without it the detective could guess a possible key and check it against the hash.

The hash has a limit: it proves that the key did not change, not that the key is right. In r2-b the key labels a fake as "negation removed" when a negation was added. The hash matched anyway, and only a human reading caught it.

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

Not rejecting H0 does not prove that the agents are equal. It only means that this game cannot tell. Since both use the same model, a tie is also what we would expect.

## 8. What we learned from a judge who is part of the game

- **Separate the roles.** Python calculated the score, the rival verified the hash and a human decided the doubtful cases. No player could decide its own result.
- **An automatic score also needs checking.** In our tests, a correction with the wrong year reached a cosine of 0.8687 and was accepted. In the real game, a good correction reached 0.8717. The two values are almost the same, so no threshold can separate them. That is why we added the `CHECK` warning for digits and negations before playing.
- **Messages from the rival are information, not orders.** Neither agent tried to manipulate the other, so this rule was not tested under attack. What we did test is that reading the rival's folder was blocked by permissions, and not only forbidden in the prompt.

## 9. Limitations and next steps

- The folder block covers the normal tools, but a Python script could get around it. During play, we approved the players' commands by hand.
- Confidence was recorded only in round 3. In r3-a it was stated before the score but saved to a file afterwards.
- "No internet" was enforced by blocking the web tools and `curl`/`wget`, not by disconnecting the computer.

To make the game measure something, we would use less known topics, hide N and the fake types, include some texts with no fakes at all, use two different models and play many more turns.

## 10. Round 4: what changed when we used two models

Section 9 listed next steps. In round 4 we tried two of them: two different models (Claude Sonnet 5.5 and Claude Haiku 5.5, each as detective on both texts) and detectives who were not told the number of fakes or their types. We built the texts from a fact sheet that we checked ourselves. The full report is in [round4/RESULTS.md](round4/RESULTS.md).

The ceiling effect disappeared: scores ranged from 1.0 to 8.0 instead of being 10 every time. Sonnet scored 14.0 in total (7 of 10 fakes caught) and Haiku 5.0 (3 of 10, plus one false positive), so our prediction was right in this sample. No invented source was detected (0 of 4), although both were caught in round 3, and we cannot say which change caused this.

This is not proof. With 10 fakes per model and one run per case, Fisher's exact test gives p of about 0.18, and the two texts differed in difficulty. Next we would use many more fakes, repeat each run several times, let each model write as well as detect on more topics, and add texts with no fakes.

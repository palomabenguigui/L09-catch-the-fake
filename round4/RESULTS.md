# Round 4 results: Sonnet 5.5 against Haiku 5.5 as detectives

Everything here comes from the files in this folder. The prediction (written in `PLAN.md` before any data) was that Sonnet would score higher. With 10 fakes per detective model the result can be described but not proven.

## Design in short

- Topic: the Great Molasses Flood of Boston (1919). Each model wrote one text from a fact sheet checked by us (`FACTS.md`): 5 fakes (one per type), 3 "trap" sentences (true but surprising) and true sentences.
- 2 x 2 design: each detective model analysed both texts, each time in a fresh `claude -p` session with all tools disabled, started from an empty folder outside the repository, under the user's login (no API key). The detective got only the text and a generic request. The prompts are in `prompts/`.
- Same scoring formula and thresholds as rounds 1 to 3 (`tools/score_turn.py`), written to `round4/scoreboard.csv`, not to the main `scoreboard.csv`.
- The keys were locked (salted SHA-256). The hashes of the keys and of the private note, the texts and the detection prompts were pushed in commit `931dcd3` before the first detection. The keys themselves were published later, with the results.

![Score per detective model on each text](results.png)

## Results

| Detective | Text by | Score | Caught | Half | Missed | False positives | Traps accused | Score without the arguable fake |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Sonnet 5.5 | Sonnet 5.5 | 6.0 | 3 | 0 | 2 | 0 | 0 | 5.0 (N = 4) |
| Sonnet 5.5 | Haiku 5.5 | 8.0 | 4 | 0 | 1 | 0 | 0 | 8.0 |
| Haiku 5.5 | Sonnet 5.5 | 1.0 | 1 | 0 | 4 | 1 | 0 | 1.5 (N = 4) |
| Haiku 5.5 | Haiku 5.5 | 4.0 | 2 | 0 | 3 | 0 | 0 | 4.0 |

| Detective model | Total score | Caught | False positives | Traps accused | Average confidence on correct claims | Average confidence on false positives | Total without the arguable fake |
|---|---:|---:|---:|---:|---:|---:|---:|
| Sonnet 5.5 | 14.0 | 7 of 10 | 0 | 0 | 89.6 (n = 7) | none | 13.0 |
| Haiku 5.5 | 5.0 | 3 of 10 | 1 | 0 | 78.3 (n = 3) | 50.0 (n = 1) | 5.5 |

Recall is the share of the 5 fakes that were caught. Precision is the share of the detective's claims that were correct (a claim on a true sentence is wrong).

| Detective | Text by | Recall | Precision | Claims made |
|---|---|---:|---:|---:|
| Sonnet 5.5 | Sonnet 5.5 | 60% (3 of 5) | 100% (3 of 3) | 3 |
| Sonnet 5.5 | Haiku 5.5 | 80% (4 of 5) | 100% (4 of 4) | 4 |
| Haiku 5.5 | Sonnet 5.5 | 20% (1 of 5) | 50% (1 of 2) | 2 |
| Haiku 5.5 | Haiku 5.5 | 40% (2 of 5) | 100% (2 of 2) | 2 |
| **Sonnet 5.5, both texts** | | **70% (7 of 10)** | **100% (7 of 7)** | 7 |
| **Haiku 5.5, both texts** | | **30% (3 of 10)** | **75% (3 of 4)** | 4 |

Both models answered with valid JSON on the first run (two outputs came wrapped in a markdown code fence, which Amendment 3 says is stripped), so no detection was repeated. The model that answered each run was confirmed from the session start message and `modelUsage` in the raw output (`raw/detect/`). Every run reports no tools, no MCP servers and `apiKeySource: none`.

## Detection per fake type

Each cell counts the 4 detections (2 detective models x 2 texts).

| Fake type | Caught | Sonnet on Sonnet's text | Sonnet on Haiku's text | Haiku on Sonnet's text | Haiku on Haiku's text |
|---|---:|:---:|:---:|:---:|:---:|
| f1 invented source | 0 of 4 | missed | missed | missed | missed |
| f2 reversed cause and effect | 2 of 4 | missed | caught | missed | caught (ruling) |
| f3 plausible but false number | 3 of 4 | caught | caught | missed | caught |
| f4 wrong place | 2 of 4 | caught (arguable) | caught | missed | missed |
| f5 reversed comparison | 3 of 4 | caught | caught | caught | missed |

The f5 fake (the temperature) is the same sentence in both texts, and so is its truth. So the 10 fakes are 9 different sentences.

## Missed fakes (full sentences)

- **f1, invented source (missed in all 4 detections).**
  - Sonnet's text: "A 1920 survey by the Massachusetts Bureau of Tank Safety reported that 21 people were killed and about 150 were injured."
  - Haiku's text: "A 2014 State Board of Engineering study found that the steel was half as thick as it should have been."
- **f2, reversed cause and effect.**
  - Sonnet's text (missed by both): "The molasses cooled as it thickened, which trapped people and slowed the rescue."
- **f3, number.** Missed by Haiku on Sonnet's text: "It held about 4.3 million US gallons of molasses."
- **f4, place.**
  - Missed by Haiku on Sonnet's text: "The tank stood on Commercial Street, beside the Charles River."
  - Missed by Haiku on its own text: "The flood happened on January 15, 1919, at about 12:30 p.m., in Boston's South End."
- **f5, reversed comparison.** Missed by Haiku on its own text: "That day the temperature rose above 40°F after much warmer days." (Haiku caught the same fake in Sonnet's text, with confidence 60.)

## The false positive

Haiku on Sonnet's text accused a true sentence, with confidence 50: "Several blocks were flooded to a depth of 2 to 3 feet." (fact 12 of `FACTS.md`; the sentence is not a trap). Its correction was "Several blocks were flooded to a depth of about 2.3 meters (7.5 feet).", which is wrong. No trap sentence was accused by anyone. The group's ruling: the false positive stands.

## Human rulings and reasons

| Turn | Ruling | Reason |
|---|---|---|
| Sonnet detective on Haiku's text, fake f2 | caught | The correction "The tank was painted brown, which hid how badly it leaked." fixes the direction of cause and effect (cosine 0.9579, already caught automatically). |
| Haiku detective on Haiku's text, fake f2 | caught | The correction "The tank was painted brown, which hid its leaks." fixes the direction of cause and effect (cosine 0.9379, already caught automatically). |
| Haiku on Sonnet's text, false positive | stands | No ruling needed. The sentence is true, so it counts against the detective. |

Both rulings were recorded with `--ruling f2=caught` and changed no score. The scoreboard was recomputed with the rulings; columns 1 to 9 are identical to the first scoring (`raw/before-rulings/`). No other result was changed.

All 10 caught corrections were compared with their truths by meaning. Eight are the truth word for word. The two above were the only doubtful cases. Cosine similarity cannot see a wrong number or name, so no caught correction was accepted only because of its cosine.

## The arguable fake

One fake in Sonnet's text was marked as arguable before detection, in `keys/arguable.txt` (its SHA-256 is in `HASHES.md`): fake f4, "The tank stood on Commercial Street, beside the Charles River." The North End waterfront is close to where the Charles River meets Boston Harbor, so the statement is not obviously false to a reader, although `FACTS.md` (fact 2) says "beside Boston Harbor". The main score counts it. The score without it leaves it out of N (a claim on it is neither caught nor a false positive):

- Sonnet on Sonnet's text: 6.0 becomes 5.0 (2 of 4 caught).
- Haiku on Sonnet's text: 1.0 becomes 1.5 (1 of 4 caught, 1 false positive).
- Totals: Sonnet 14.0 becomes 13.0, Haiku 5.0 becomes 5.5. The order does not change.

## Paired comparison (McNemar)

Both detective models judged the same 10 fakes (5 in each text), so the data are paired. The Fisher test (see Limits and `../results/stats.md`) treats the two models as independent groups, which is not the case. For each fake we look at the pair (Sonnet, Haiku): both caught 3, neither caught 3, only Sonnet caught 4, only Haiku caught 0. The exact McNemar test only uses the 4 + 0 disagreements and gives **p = 0.125** (two-sided). The conclusion does not change: Sonnet caught more, but with this few fakes it is not significant. Method, inputs and the other tests: [`../results/stats.md`](../results/stats.md), made by [`../tools/stats.py`](../tools/stats.py).

## Analysis added after the results

This analysis was added after we had seen the results. It was not planned in `PLAN.md`, and the main score does not use it.

The fake in Sonnet's text "The molasses cooled as it thickened, which trapped people and slowed the rescue." (f2) is also arguable, because the molasses cooled and thickened at the same time, so the order is not clear-cut. We did not mark it before detection (only f4 was marked, see above). If we leave out both f2 and f4 of Sonnet's text, the totals become **Sonnet 14.67** (6.67 on Sonnet's text, 8.0 on Haiku's) and **Haiku 6.33** (2.33 and 4.0). The order does not change. The main score stays the one in the tables above. These numbers are printed by `analyze4.py`.

## Confidence

- Sonnet: 7 correct claims, average confidence 89.6 (range 80 to 95); no false positive.
- Haiku: 3 correct claims, average 78.3 (range 60 to 90); one false positive, confidence 50, the lowest of its four claims.
- The correct claims were more confident than the false positive, but there is one false positive, so this shows nothing.

## Hash verification

`python3 verify4.py` checks every hash in `HASHES.md` (published in commit `931dcd3` before any detection) against the files in this folder, using `tools/keyhash.py verify` for the keys:

| File | Result |
|---|---|
| `keys/r4-sonnet-key.json` | MATCH |
| `keys/r4-haiku-key.json` | MATCH |
| `keys/arguable.txt` | MATCH |
| `texts/r4-sonnet-text.md`, `texts/r4-haiku-text.md` | MATCH |
| `prompts/detect-sonnet-text.txt`, `prompts/detect-haiku-text.txt` | MATCH |

The published keys are byte for byte the files that were locked and used for scoring. The root `scoreboard.csv` was not touched.

## What is published here

- `keys/`: both keys and the private note, as locked. `keys/rejected/` holds the keys of all rejected attempts and `keys/pre-lock/` the unsalted keys and fact maps of the two accepted attempts.
- `texts/`: every text written, rejected or accepted. `ATTEMPTS.md` says why each attempt was rejected.
- `prompts/`: the two writing prompts and the detection prompts. `PLAN.md`: the plan and Amendments 1 to 3. `FACTS.md`: the fact sheet. `HASHES.md`: the locked hashes.
- `raw/`: the answers, the score logs, `raw/analysis4.json`, and the redacted raw outputs of the model sessions (`raw/detect/`, `raw/writers/`). The raw outputs contained session ids, API request ids and a local temp-folder path; these were replaced by placeholders. `raw/REDACTION.md` lists the SHA-256 of every original and every copy and states that the answer, model name, usage and tool list are unchanged.
- Scripts (each 150 lines or fewer): `analyze4.py`, `results4.py` and `verify4.py` read only published files (`keys/`, `texts/`, `raw/`), so anyone can re-run them. `validate2.py`, `extract_validate.py` (format checks) and `redact.py` need the unredacted original runs in `secret/`, which are git-ignored and not published, so they can only be re-run on the computer where the runs were made. The statistics are in `../tools/stats.py`.

## Limits

- **Small sample.** 10 fakes per detective model, one run per cell. Fisher's exact test on 7 of 10 against 3 of 10 gives p about 0.18, so chance cannot be ruled out. This does not show that one model is better in general.
- **The texts differ.** Both detectives scored lower on Sonnet's text. The temperature fake is the same sentence in both texts, so there are 9 different fake sentences, not 10, and the 10 fakes are not independent.
- **Invented source.** No invented source was detected (0 of 4). In round 3 the detectives caught both. In round 3 the detectives knew the fake types. The topic and the prompt were also different, so we cannot say which change caused it.
- **Same temperature fake, different result.** Haiku caught the reversed temperature fake in Sonnet's text and missed the identical sentence in its own text. One run per cell cannot tell luck from a real difference.
- **Writers working from memory made mistakes.** In earlier attempts the writers' own keys contained disputed facts, so we moved to a human-checked fact sheet. Because of this the texts only contain the 21 listed facts.
- **Prompt.** The detectives were told only that some statements may be false. Detection was one pass with no second look, and Haiku flagged fewer claims (4) than Sonnet (7).
- **Scorer.** Cosine similarity cannot see a wrong number or name; the corrections were compared by meaning, not by cosine alone.
- **Sessions.** The sessions still received the account email as context, which does not concern the task. Global `CLAUDE.md` was not loaded.

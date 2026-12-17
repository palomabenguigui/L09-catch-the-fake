# Round 4 plan (our own experiment)

Written and pushed **before any text or key exists**.

## Question
Do two different models detect fakes equally well?

## Prediction (made before the data)
Claude Sonnet 5.5 will score higher than Claude Haiku 5.5, because it is the more capable model.

## Design
- **Topic:** the Great Molasses Flood of Boston (1919).
- **Models:** Claude Sonnet 5.5 (`claude-sonnet-5-5`) and Claude Haiku 5.5 (`claude-haiku-5-5`).
- **Writing:** each model writes one text, in its own fresh session with the same prompt.
- **Each text:** about 250 words, 5 fakes of the same five types as round 3 (invented source, reversed cause and effect, plausible but false number, wrong place, reversed comparison) and 3 *traps*: true, verifiable sentences that sound false.
- **Detection:** both models analyse both texts, so 2 x 2 = 4 detections. Each detection runs in a fresh session that has never seen a key, with all tools disabled (no internet).
- **What the detectives are told:** only the text. Not how many fakes there are, not their types, and not that traps exist.
- **Detective output:** a JSON list of `{claim, correction, confidence}`, with confidence from 0 to 100.
- **Key format:** our existing format plus a `traps` list. Each key is locked with the usual salted SHA-256 hash before any detection is run.
- **Scoring:** same formula and thresholds as rounds 1-3, unchanged: `score = max(0, 10 * (caught + 0.5 * half) / N - FP)`, detection at cosine >= 0.75, correction at cosine >= 0.80. Accusing any true sentence, including a trap, is a false positive.
- **Untouched:** rounds 1-3, `RULES.md`, `scoreboard.csv`, the existing tools and the thresholds. Everything for this experiment lives in `round4/`.

## How we will measure it
For each of the 4 detections, and then per detective model:
1. **Score** (0-10, formula above).
2. **Recall:** fakes detected out of 5.
3. **False positives:** claims that match no fake.
4. **Traps accused:** how many of the 3 traps were accused. These are a subset of the false positives, reported separately.
5. **Confidence:** the reported confidence on correct claims and on false positives, to see whether it tells them apart.

We will also report the effect of the writer: the same detective on the other model's text.

## Limit
With 10 fakes per detective model (5 per text, 2 texts), we can **describe** the result but **not prove** which model is better. A difference of one or two fakes is well inside chance. The two texts also differ in difficulty, and each model's text is written by a single sample. The result is an observation, not a test of the prediction.

## Amendments before play

Amendment 1, made on 2026-12-17 at 20:21 (IST, UTC+2). No detection had been run and no key had been locked when it was made.

1. **Length rule changed.** The text length rule is now **180 to 300 words** for both models. The original plan said "about 250 words"; the check we used before this amendment was 200 to 300 words. **Reason:** Haiku 5.5 wrote 185, 194 and 194 words in three attempts with the same prompt, so the 200-word limit would have excluded it every time; the prompt is the same for both models and was not changed.
2. **New validity rule.** A text is **invalid** if a truth sentence, a trap, or any unmarked sentence is false or disputed. This is judged by the humans before locking. It does not depend on the score.
3. **Attempt order.** For each model, the first attempt that passes all checks is used. A text is never chosen because it looks easier or harder. Every attempt, valid or not, is kept and recorded.

The original plan above is unchanged.

Amendment 2, made on 2026-12-17 at 20:36 (IST, UTC+2). No detection had been run and no key had been locked when it was made.

1. **Method change.** Writers must now use only a fact sheet checked by the humans (`FACTS.md`, with its sources), not their own memory. The writing prompt is changed accordingly and is identical for both models: true sentences, traps and truths use only the listed facts; each fake changes exactly one listed fact; each truth restates that fact in one full sentence; each trap is a listed fact that sounds surprising. Unchanged: the same five fake types, 3 traps and 180-300 words.
2. **Reason.** Every candidate so far was rejected at the human fact check because it contained a disputed or unsupported fact written from memory. The fact sheet removes that source of error.
3. **Attempts rejected so far, per model, with the original prompt:** Sonnet 5.5: 3 (one failed an automatic check, two were rejected by the humans). Haiku 5.5: 2 rejected by the humans, plus 1 never examined. All are kept and recorded.
4. **New attempts.** From this point at most 3 attempts per model with the new prompt; the first attempt that passes the format checks and a sentence-by-sentence comparison with `FACTS.md` is used.
5. The validity rule of Amendment 1 still applies. The original plan and Amendment 1 above are unchanged.

Amendment 3, made on 2026-12-17 at 20:46 IST (UTC+2), before any detection was run.

1. **Human check.** Both texts passed the human check against `FACTS.md` and its two sources. The texts are `texts/r4-sonnet-text.md` and `texts/r4-haiku-text.md`.
2. **One fake may be arguable.** One fake in Sonnet's text may be arguable. The main score counts all fakes. We will also report the score without that fake (it is left out of N, and a claim on it is neither caught nor a false positive). The ID of that fake, and why, are recorded in a private note (`round4/secret/arguable.txt`, salted) whose SHA-256 is published in `HASHES.md`.
3. **Locked.** Both keys have been salted and hashed with `tools/keyhash.py`. The hashes of the keys, the private note, the texts and the detection prompts are in `HASHES.md`.
4. **Detection prompt.** Identical for the four runs except for the text: `prompts/detect-template.txt` (the two filled prompts are `prompts/detect-sonnet-text.txt` and `prompts/detect-haiku-text.txt`). It gives only the text. It does not mention the number of fakes, the types, traps, the key, the writer or the game.
5. **Repeat rule.** If a detection output is not valid JSON, that detection is run once more and both outputs are kept. A markdown code fence around otherwise valid JSON is stripped before parsing and does not count as invalid. No other repeats.
6. **Scoring.** `tools/score_turn.py` with the unchanged thresholds, writing to `round4/scoreboard.csv`, never to `scoreboard.csv`. Humans decide any ruling.

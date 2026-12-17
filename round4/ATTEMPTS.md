# Round 4: writing attempts

*Note written before play: "Do not push this file before play: it names key content." That was the rule then. The file is published now, after the detections, because the keys have been revealed.*

Same prompt for every attempt: `prompts/write.txt` (sha256 `368595c8eafd0a6dafd5df4e4bb20a318d74e3ffcfecb105cedc0b76c8844f29`, unchanged). Each attempt is a fresh `claude -p` session run from an empty folder outside the repository, with all tools disabled (`--tools ""`), no MCP servers, `--restricted`, under the user's login (apiKeySource "none"). The init message and `modelUsage` of every raw run confirm the model. Texts are in `texts/`. *Note written before play: the raw outputs and keys were only in the git-ignored `secret/` folder. Now published: the keys of all attempts in `keys/rejected/` and `keys/pre-lock/`, and redacted copies of the raw outputs in `raw/writers/` (see `raw/REDACTION.md`). The unredacted originals stay in `secret/`.*

Automatic checks (`extract_validate.py`): output is exactly `===TEXT===` + `===KEY===`; key is valid JSON in our format plus `traps`; 5 fakes f1-f5 of the five round-3 types; 3 traps t1-t3; every fake and trap is one full sentence appearing word for word in the text; 8 distinct sentences; truth differs from fake; `score_turn.py` accepts the key; no trap or fake has cosine >= 0.75 with a fake. Length was 200-300 words until Amendment 1 (2026-12-17 20:21 IST, pushed in `PLAN.md`), and is 180-300 words since. Facts are checked by the humans, not by the script.

Rule since Amendment 1: a text is invalid if a truth, a trap or any unmarked sentence is false or disputed.

| Model | Attempt | Words | Verdict | Reason |
|---|---|---|---|---|
| claude-sonnet-5-5 | 1 | 230 | **rejected by humans** | Trap t1 ("about 40°F, up from about 2°F the day before"): sources disagree on whether the 2°F reading was the day before or earlier that week, so it is not a safe trap. |
| claude-haiku-5-5 | 1 | 194 | **rejected by humans** | Fake f1: the truth says the tank was "poorly maintained", but sources describe poor construction and insufficient testing. |
| claude-haiku-5-5 | 2 | 185 | **rejected by humans** | Truths of f1 (S3) and f2 (S5) are unsupported or disputed. |
| claude-haiku-5-5 | 3 | 194 | never examined | Reserve. Not looked at for facts; abandoned when the method changed (Amendment 2). |
| claude-sonnet-5-5 | 2 | 212 | **invalid (automatic check)** | Fake f5 is identical to its truth ("The temperature that day was well above the frigid readings of the previous days."): the sentence is not false, so it is not a fake. |
| claude-sonnet-5-5 | 3 | 250 | **rejected by humans** | The wave height differs between sources, and the Prohibition sentence is loose. |

Note: `PLAN.md`, Amendment 2, says every candidate was rejected at the human fact check. The table is more exact: of the 6 texts, 4 were rejected by the humans, 1 failed an automatic check and 1 was never examined.

Attempts are used in order and the first one that passes is taken; no text is chosen because it looks easier or harder. Every attempt is kept.

## Method change (Amendment 2)

After these attempts the humans changed the method: writers must use only a fact sheet checked by humans (`FACTS.md`), not their memory. Attempts above used the original prompt `prompts/write.txt`. The new attempts use `prompts/write2.txt` and are recorded below.

### Attempts with the fact sheet (prompt `prompts/write2.txt`, sha256 `ee5720febf8b2e1e07b9396658d9064aeee7700fa723d6991a0e5bfce4665742`)

Pushed before generation: `FACTS.md` and Amendment 2 (commit `f2f9b70`, 2026-12-17 20:36 IST). Maximum 3 attempts per model; the first attempt that passes is used. "Passes" = automatic checks (`validate2.py`: format, verbatim fakes/traps, map covers every sentence, fact numbers 1-21, five different facts, `score_turn.py` accepts the key, 180-300 words) + a sentence-by-sentence comparison with `FACTS.md`.

| Model | Attempt | Words | Verdict | Comparison with FACTS.md |
|---|---|---|---|---|
| claude-sonnet-5-5 | 1 | 249 | accepted: passed the automatic checks and the human check (both texts approved by the group, then locked) | All 13 unmarked sentences and the 3 traps are word for word a listed fact; every truth is the listed fact word for word; each fake changes one fact. All 21 facts used. |
| claude-haiku-5-5 | 1 | 231 | accepted: passed the automatic checks and the human check (both texts approved by the group, then locked) | All 12 unmarked sentences and the 3 traps are word for word a listed fact; every truth is the listed fact word for word; each fake changes one fact. Fact 10 unused. |

*Note written before play: "No detection has been run and no key is locked." That was true when this was written. The keys were locked and pushed in commit `931dcd3`, and the detections were run after that.*

Final outcome: both v2 attempt 1 texts were approved by the group and used (`texts/r4-sonnet-text.md`, `texts/r4-haiku-text.md`, identical to the `r4v2-*.a1` texts). This file was published after the detections, because it names key content.

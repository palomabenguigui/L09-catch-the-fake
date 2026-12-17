# Catch the Fake: two-agent debate

Two Claude Code agents, agent-a and agent-b, take turns in a game called "Catch the Fake". One agent (the faker) writes a factual text with N planted errors and locks its answer key with a salted SHA-256 hash. The other (the detective) works without internet and reports the errors with corrections. A referee script scores the turn using embedding cosine similarity, and humans decide appeals. See `RULES.md` for the full rules, rounds and scoring formula.

Group code: **shirloma**

## Structure

```
RULES.md          rules, scoring, trust rule
tools/            keyhash.py (salt/hash/verify), score_turn.py (scoring),
                  checks.py (CHECK warnings), judge_tools.py (cosine)
tests/            run_tests.py, tests with invented data
agent-a/, agent-b/  one folder per agent (CLAUDE.md, .claude/settings.json,
                  secret/ is private and git-ignored)
turns/            texts and answers of each turn
keys/             keys copied here only after scoring
```

## Run the tests

Requires [uv](https://docs.astral.sh/uv/). From this folder:

```
uv run --python 3.12 tests/run_tests.py
```

## Results

Results: pending

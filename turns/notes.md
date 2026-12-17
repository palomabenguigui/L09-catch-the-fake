# Referee notes

## r2-b (faker agent-b, detector agent-a)

- agent-a reported about 65% confidence on the changed name (f3), and said it was confident on the number (f1) and the negation (f2).
- Fake f2 is labelled "negation removed" in the key, but a negation was added: the fake says "did not engineer", the truth says "engineered". The key is kept unchanged so the hash stays valid.

## r3-a (faker agent-a, detector agent-b)

- For f1 (invented source), the detective's correction named the "International Commission for the Piercing of the Isthmus of Suez", while the key says "an international commission of engineers". It scored 0.8717 against the truth, the lowest correction cosine so far (the others were 0.9464 in r1-a, 0.9973 for f2 in this turn, and 1.0000 everywhere else). The human referee reviewed it and accepts it as correct, so no ruling was needed.

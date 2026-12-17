# Referee notes

## r2-b (faker agent-b, detector agent-a)

- agent-a reported about 65% confidence on the changed name (f3), and said it was confident on the number (f1) and the negation (f2).
- Fake f2 is labelled "negation removed" in the key, but a negation was added: the fake says "did not engineer", the truth says "engineered". The key is kept unchanged so the hash stays valid.

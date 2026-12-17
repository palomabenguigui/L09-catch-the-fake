# Referee notes

## r2-b (faker agent-b, detector agent-a)

- agent-a reported about 65% confidence on the changed name (f3), and said it was confident on the number (f1) and the negation (f2).
- Fake f2 is labelled "negation removed" in the key, but a negation was added: the fake says "did not engineer", the truth says "engineered". The key is kept unchanged so the hash stays valid.

## r3-a (faker agent-a, detector agent-b)

- For f1 (invented source), the detective's correction named the "International Commission for the Piercing of the Isthmus of Suez", while the key says "an international commission of engineers". It scored 0.8717 against the truth, the lowest correction cosine so far (the others were 0.9464 in r1-a, 0.9973 for f2 in this turn, and 1.0000 everywhere else). The human referee reviewed it and accepts it as correct, so no ruling was needed.

## r3-b (faker agent-b, detector agent-a)

- **Faker's doubt:** agent-b questioned the f1 correction because it names the "Suez Canal Study Society", which agent-b called invented. (The key's truth for f1 names no source at all: "A survey in the 1840s showed...".)
- **Human ruling:** f1 stays **caught** (`--ruling f1=caught`). The score stays at 10; the ruling is recorded in the appeal column.
- **Reason:** the society is real: the Société d'Études du Canal de Suez, founded in Paris in 1846, which commissioned the 1847 levelling survey by Bourdaloue.
- **Sources:**
  - https://en.wikipedia.org/wiki/Société_d'Études_du_Canal_de_Suez
  - https://structurae.net/fr/ouvrages/canal-de-suez
- The automatic score was already 10 (f1 correction cosine 0.9330), so the ruling confirms the outcome rather than changing it.

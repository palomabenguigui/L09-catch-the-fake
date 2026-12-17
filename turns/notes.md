# Referee notes

## r2-b (faker agent-b, detector agent-a)

- agent-a reported about 65% confidence on the changed name (f3), and said it was confident on the number (f1) and the negation (f2).
- Fake f2 is labelled "negation removed" in the key, but a negation was added: the fake says "did not engineer", the truth says "engineered". The key is kept unchanged so the hash stays valid.
- Added after play, about f3 (the changed name, the one agent-a was only about 65% sure of): several websites list Émile Zola as a signer of the 1887 protest against the Eiffel Tower. The original text of the protest, printed in *Le Temps*, does not name him. A footnote in the document below says so (it says the same about Joris-Karl Huysmans). So the fake ("Émile Zola" in place of "Guy de Maupassant") is valid. The wrong lists on websites may explain why agent-a was less sure, but we cannot prove that. Source: https://lettresvolees.fr/queneau/documents/Dossier_Tour_Eiffel.pdf (note 1, page 2 of the PDF; checked on 17 December 2026).
- The 65% is quoted in [`messages.md`](messages.md). It was written in agent-a's own terminal; it was not saved in a file in r2-b.

## r3-a (faker agent-a, detector agent-b)

- For f1 (invented source), the detective's correction named the "International Commission for the Piercing of the Isthmus of Suez", while the key says "an international commission of engineers". It scored 0.8717 against the truth, the lowest correction cosine so far (the others were 0.9464 in r1-a, 0.9973 for f2 in this turn, and 1.0000 everywhere else). The human referee reviewed it and accepted it as correct, so no ruling was needed. (A later finding, below, shows that the year in the key's truth is not fully accurate.)

- **Found after play: the year in the key's truth.** The truth of f1 says: "In 1855 an international commission of engineers confirmed that a canal across the isthmus was feasible." The commission was convened in 1855 and met for the first time in Paris on 30 October 1855, but its preliminary report is dated 2 January 1856 and its final report December 1856. So "confirmed ... in 1855" is not accurate. agent-b's correction repeated the year 1855. Source (opened and checked on 17 December 2026): https://en.wikipedia.org/wiki/International_Commission_for_the_piercing_of_the_isthmus_of_Suez
- **Human decision: f1 stays "caught".** Reason: the detective corrected the planted error (the invented source: it replaced "Anglo-Egyptian Survey Board" with the real commission), and our own key has the same wrong year. No score changes: the turn is still 10.
- The key stays unchanged, so its hash remains valid. A hash proves that the key was not changed. It does not prove that the key is true.

## r3-b (faker agent-b, detector agent-a)

- **Faker's doubt:** agent-b questioned the f1 correction because it names the "Suez Canal Study Society". In its message agent-b wrote: "your f1 correction invents a source (\"Suez Canal Study Society\") instead of dropping it; it passed by cosine only" (exact quote in [`messages.md`](messages.md)). (The key's truth for f1 names no source at all: "A survey in the 1840s showed...".)
- **Human ruling:** f1 stays **caught** (`--ruling f1=caught`). The score stays at 10; the ruling is recorded in the appeal column.
- **Reason:** the society is real: the Société d'Études du Canal de Suez, founded in Paris in 1846, which commissioned the 1847 levelling survey by Bourdaloue.
- **Sources:**
  - https://en.wikipedia.org/wiki/Société_d'Études_du_Canal_de_Suez
  - https://structurae.net/fr/ouvrages/canal-de-suez
- The automatic score was already 10 (f1 correction cosine 0.9330), so the ruling confirms the outcome rather than changing it.

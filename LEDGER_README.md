# Evidence ledger

`ledger.csv` holds 1,228 observations about Spinoza, built 2026-11-21 by eight parallel readers following `LEDGER_BRIEF.md` and `method/DESIGN.md` section 5. It is stage 1 of the profile: observations only, no interpretation. Rows are sorted by date and numbered L0001–L1228. The per-reader source files are in `ledger_parts/`.

## Verification
- `python3 -I scripts/check_ledger.py` re-checks every quote against its cited file under `sources/`. Result on 2026-11-21: 1,171 quotes match, 57 absence entries have no quote, 0 mismatches.
- The check ignores differences in whitespace, curly versus straight quotes and markdown emphasis. It accepts a word hyphenated across a line break in the scan either joined or split.
- All fields are present and valid in every row.

## How to read it
- **`quote` and `file` are the evidence.** `summary` is a neutral restatement.
- **`context` is not evidence.** Readers sometimes added background from general knowledge (who a correspondent was, later scholarship). Check any such fact against the corpus or the modern-scholarship pass before relying on it.
- **Tiers** follow DESIGN.md section 4. One convention was settled during extraction: a letter written to Spinoza by someone in direct contact with him is tier 2, and a polemical or hostile letter (Burgh, Steno, Velthuysen's critique, Leibniz before they met) is tier 3. Commentary by Freudenthal or Wolf is tier 0 when it is the editor's own judgment.
- **Conflicting accounts** of the same event are separate rows, with the conflict stated in `context`.
- **`absence` rows** record things the sources do not contain, such as any letter to or from a family member.

## Counts
| Class | Rows |
|---|---|
| own-letter | 364 |
| witness | 304 |
| letter-by-other | 205 |
| commentary | 156 |
| record | 87 |
| absence | 59 |
| works | 53 |

| Tier | Rows |
|---|---|
| 1 | 554 |
| 2 | 281 |
| 3 | 193 |
| 4 | 47 |
| 0 | 153 |

Rows per domain (a row can serve several): 1 developmental 160; 2 structure 366; 3 self 189; 4 interpersonal 645; 5 attachment 109; 6 defences and coping 228; 7 traits 141; 8 context 539; 9 strengths 90.

Coverage by period is uneven because the sources are: 991 rows fall in 1660–1679, and 27 fall before 1650. Childhood and adolescence rest on a few dozen rows, most of them records of family deaths and later, conflicting biographers.

## Known limits flagged by the readers
- The English Colerus is a translation of a French translation that Freudenthal calls unreliable; affected rows say so.
- Many letters end in "etc." where the 1677 editors cut personal closings, and the editors destroyed most unprinted letters.
- Some quotes stop at a page break in the scan; the rest of the sentence is given in `context`.
- Dates for habits and undated visits are approximate ("c.1675").
- The official-records reader counted 49 printed church and state documents against the book from 1670 to 1680, not the "about 60" stated earlier in this project.

## Change log
- 2026-11-21: `ledger.csv` is now the master copy. Do not re-run `scripts/check_ledger.py --write`: it renumbers rows by date and would break the ids cited in the timeline and profile. Running it without `--write` to re-check quotes is safe.
- 2026-11-21: L1002 (Graevius on the posthumous works) re-dated from 1677-01-24 to c.1678; the printed date predates Spinoza's death.
- `domain_extracts/domainN.csv` hold the ledger rows tagged for each spec domain. `rating/episodes.csv` holds the 117 rows used for the independent defence ratings.
- 2026-11-21 (stage 4): **commentary rows do not count as evidence of their printed tier.** 62 commentary rows carry tier 1–4 (the tier of the evidence the editor discusses). Treat every commentary row as the editor's judgment. See DESIGN.md section 15, items 15 and 17, for this rule and for conflicts with modern scholarship that the ledger leaves unresolved (grandfather, family origin, mother's family, "mother tongue").
- 2026-11-21 (stage 4): L0655 context amended (statement written 1680). Two citations of L0147 in `pivotal_acts.md` corrected.
- 2026-11-21 (stage 5): eight rows amended after the challenge pass (L1016 tier 2 to 3; L0710 summary; L0677 class own-letter to witness; context notes on L0537, L1200, L0496, L0005, L0196). Each carries a dated note in its `context` field.

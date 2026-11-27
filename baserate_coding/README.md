# Base-rate coding set: every passage of every letter, Spinoza's and his correspondents'

Built 2026-11-22 to answer the reviewer objection that the 22% belittling rate in his own letters (80 of 362 passages, `../linecoding_results.md`) has no base rate. This folder holds a full census of the Wolf 1928 correspondence, cut into passages the same size as the original 362. Spinoza's passages and his correspondents' passages are shuffled together. Nothing has been coded yet.

## Files

| File | What it is | Coders may open? |
|---|---|---|
| `lines_masked_baserate.csv` | 2,130 passages, columns `code, quote`, codes B0001 to B2130, in shuffled order | yes |
| `CODER_BRIEF.md` | byte-identical copy of `../CODER_BRIEF.md` | yes |
| `_key_baserate_DO_NOT_OPEN.json` | code → file, letter, date, author, recipient, unit type, in_existing_362, original X-code, ledger_id, ledger class and tier, overlapping and other-translation ledger ids, word count, whether masking changed the text, and the unmasked text | no |
| `_build_log_DO_NOT_OPEN.json` | per-letter cleaning log and every dropped fragment or anomaly | no |
| `build_baserate.py` | the script that built the set. It reads only local files and is deterministic (shuffle seed 20261122) | not needed |
| `README.md` | this file | no (it gives per-author counts) |

## How the original 362 were cut (checked against the files)

- **Unit.** Each original passage is one ledger row's `quote` field, word for word. All 362 `lines_masked.csv` quotes are identical to the ledger quotes. The ledger readers chose the passages. They usually ran one to three sentences, but sometimes started or stopped mid-sentence where the OCR text broke (for example L0119 ends at "back in England"). Length is 15 to 80 words, median 40, mean 40.8.
- **Selection.** The original set is every tier 1 `own-letter` ledger row: 363 rows, minus L0678, which is tier 3. Two of the 362 (L0897, L0898) quote Ep. 84 in the Elwes 1891 translation, not Wolf.
- **Masking: none.** No names, places or dates were removed from the original 362. `linecoding_results.md` says so: "Masking removed the summary, context and correspondent labels, not the words themselves." Many of the 362 contain "Mr. Boyle", "Descartes", "Casearius", "Rhynsburg" and so on. The brief asked for masking "exactly as the original did", and that would mean no masking. But the passages here mix authors, and an unmasked "my Spinoza" or "Dordrecht" would tell the coder who wrote a passage. So this set applies a uniform name, place and date mask (described below) to every passage, the 362 included. It is the main difference from the original run. See "Differences".

## What was done

1. **Letters.** All 86 files in `sources/en/letters_wolf1928/` (`_index.csv`). 49 are by Spinoza and 37 by others. Ep. 42 is Velthuysen's letter to Ostens, not to Spinoza. It is included as a letter by another writer, with recipient Ostens.
2. **Cleaning each letter.** HTML comments were removed. These paragraphs were dropped:
   - OCR debris with no lowercase word: page numbers, running heads such as "TO OLDENBURG 1665", and signatures in capitals.
   - editorial lines wholly in brackets, such as "[The Hague, September 1674.]" and "[Reply to the Preceding.]".
   - the opening address block: "LETTER …", "To the Very …", "Reply to …", and any leading paragraph under 12 words, which includes the salutation.
   - trailing paragraphs under 12 words: signature, date, place and postal address.
   - two manual drops: Fabritius' title line in Ep. 47 and Steno's heading in Ep. 67A.

   Paragraphs that the OCR had split mid-sentence were joined back together. Closing formulas that sit inside a sentence ("… that I am Your well-disposed Friend") stay in. Free-standing ones ("Farewell.") were dropped as fragments under 5 words. All drops are listed in the build log.
3. **Footnotes.**
   - Wolf's editorial and citation notes were dropped: "See Ethics …", "So the Latin version", "From the Latin version", "The Dutch original misquotes", and the Psalm citation.
   - Authors' own footnotes became separate passages attributed to the letter's author: Ep. 6 (×3), 13, 63 and 64.
   - Spinoza's marginal note on Velthuysen's letter (Ep. 42, "Note by B. d. S. …", ledger L0578, one of the 362) is attributed to Spinoza.
4. **Ep. 48a.** Only Bayle's fragment (2), the actual letter text (L0678), is kept. Fragment (1) is Hallmann's third-person report of the letter, not Spinoza's words, so it was dropped.
5. **Ledger rows are kept as units.** Every `own-letter` and `letter-by-other` ledger row whose quote is found in the cleaned text was cut out as its own passage, word for word, the same as in the original. This makes the selection-matched comparison exact.
   - Matching ignored curly versus straight quotes and line breaks. 563 rows matched, all of them character-identical after that normalisation.
   - The matches are 360 of the 362 originals, plus L0678 and 202 of the 205 `letter-by-other` rows (172 tier 2, 30 tier 3).
   - L0392 and L0393 overlap in Ep. 26. Both are kept, as in the original, so a few words appear twice.
6. **Everything else became census chunks.**
   - The text between ledger units was split into sentences. The splitter does not break after "Mr.", initials and similar abbreviations.
   - Sentences were grouped greedily into chunks: a chunk closes once it reaches 30 words, or when the next sentence would push it past 80.
   - A sentence over 80 words was split at ";", ":" or "," boundaries, so that no chunk exceeds 80. That is the original maximum.
   - A last chunk under 15 words was merged backward when the total stayed within 80. Fragments under 5 words were dropped; there were 21, almost all "Farewell." or date lines, and all are listed in the log.
   - A duplicated-sentence check found no repeated OCR blocks.
7. **Rows quoted from another translation.** These have no verbatim match, so they were linked to the nearest Wolf passage in the same letter, in the key field `same_content_other_translation_ledger_ids`:
   - L0897 and L0898 (Elwes, Ep. 84) map to two Spinoza passages in Ep. 84.
   - L0724 to L0726 (Freudenthal's translation of the Dutch Boxel letter) map to three Boxel passages in Wolf Ep. 53. The ledger locator says "Ep. 55", but the text is Wolf's Ep. 53.
   - L0725's match is weak, with 0.38 word overlap: Wolf's wording differs ("ghosts" against "spirits").
8. **Census chunks that partly overlap a ledger quote** without being one: 5 chunks, listed in `overlapping_ledger_ids`.
9. **Masking.** The same mask was applied to every passage:
   - personal names of post-classical people, including Spinoza, every correspondent, Descartes, Boyle, Huygens, Bacon, Hobbes, Serrarius and the like, become `[name]`. Initials such as "B. d. S.", "L. M." and "J. R." are included.
   - town, country and street names become `[place]`.
   - English, Dutch, French and other nationality words become `[nation]`.
   - "Royal Society" and "Society" become `[institution]`.
   - years, day-and-month dates and month names become `[date]`.

   Biblical and classical names were left (God, Christ, Adam, Paul, Plato, Socrates, Pliny, Suetonius and so on), because they do not identify a letter or its author. So were religious and group words such as Jews, Turks, Roman Church and Theologians, because the brief needs them to code `group` targets. Titles of books were left, including Tractatus Theologico-Politicus and Ethics.

   Counts: 301 `[name]`, 104 `[place]`, 51 `[date]`, 29 `[nation]`, 15 `[institution]`. 330 passages were changed, 75 of them among the 362.
10. **Shuffle.** All 2,130 passages were shuffled together with seed 20261122 and numbered B0001 to B2130.

## Counts

| Author | Letters | Passages (census) | of which ledger-row units | of which among the original 362 | linked via other translation | footnote passages | words |
|---|---|---|---|---|---|---|---|
| **Spinoza** | 49 (+ his note in Ep. 42) | **1,128** | 361 | **360** | 2 (L0897, L0898) | 6 | 48,995 |
| Oldenburg | 17 | 268 | 82 | n/a | 0 | 0 | 11,044 |
| Blijenbergh | 4 | 259 | 38 | n/a | 0 | 0 | 12,029 |
| Velthuysen (to Ostens) | 1 | 103 | 11 | n/a | 0 | 0 | 5,240 |
| Burgh | 1 | 91 | 11 | n/a | 0 | 0 | 4,571 |
| Steno | 1 | 67 | 8 | n/a | 0 | 0 | 3,346 |
| Boxel | 3 | 65 | 13 | n/a | 3 (L0724–L0726) | 0 | 2,724 |
| Tschirnhaus | 5 | 60 | 9 | n/a | 0 | 0 | 2,733 |
| Schuller | 2 | 40 | 11 | n/a | 0 | 1 | 1,637 |
| De Vries | 1 | 33 | 11 | n/a | 0 | 0 | 1,270 |
| Leibniz | 1 | 9 | 3 | n/a | 0 | 0 | 402 |
| Fabritius | 1 | 7 | 5 | n/a | 0 | 0 | 238 |
| **All others** | 37 | **1,002** | 202 | n/a | 3 | 1 | 45,234 |
| **Total** | 86 | **2,130** | 563 | 360 | 5 | 7 | 94,229 |

Meyer, Hudde, Jelles, Bouwmeester, Balling, Graevius, Van der Meer and Ostens have no surviving letters to Spinoza in Wolf, so they do not appear as authors.

Passage length, in words:

| Set | n | min | median | mean | max | under 15 |
|---|---|---|---|---|---|---|
| Spinoza ledger units | 361 | 15 | 40 | 40.8 | 80 | 0 |
| Spinoza census chunks | 767 | 5 | 43 | 44.7 | 80 | 30 |
| Others ledger units | 202 | 15 | 37 | 38.0 | 76 | 0 |
| Others census chunks | 800 | 5 | 46 | 47.0 | 80 | 24 |

## Comparisons this supports

Each comparison is filtered on the key file.

- **Census against census.** All 1,128 Spinoza passages against all 1,002 others' passages, overall and by correspondent. This is the base rate, free of the ledger readers' selection.
- **Selection against selection.** Spinoza's 360 (`in_existing_362`) against the 202 others' rows with `ledger_class == letter-by-other`. Here both sides went through the same ledger selection. The others' rows are tier 2 or 3 rather than tier 1, and the readers' selection rules for the two classes may differ, so check `../../LEDGER_BRIEF.md`.
- **Selection bias.** Within each author, ledger units against census chunks. This shows how much the ledger's choice of passages inflated or deflated the rate.
- **Recoding check.** The 360 recoded here can be compared, code by code, with the original K1–K3 codes via `original_code`. A difference shows the combined effect of masking, of a 2,130-item run, and of the mixed context.

## Differences from the original 362 run

1. **Masking.** The original had none. Here names, places, dates, nationalities and the Royal Society are masked in every passage, the 362 included. 75 of the 360 read differently from the original run, so an exact recoding match is not expected for those.
2. **Mixed authors.** The original set was one writer, and the brief says so ("one 17th-century writer's letters"). This set has twelve. The brief was copied unchanged as instructed. Coders will therefore believe all passages share one author, which keeps them blind to authorship but is not literally true.
3. **Size.** There are 2,130 passages against 362, about six times the work per coder.
4. **Unit boundaries.** Census chunks follow sentence boundaries, at 30 to 80 words. Ledger units follow the readers' choices, which are sometimes mid-sentence. Census chunks run slightly longer: median 43 to 46 words against 37 to 40.
5. **Ep. 84.** The two original passages from Elwes' translation are not in the set. Wolf's Ep. 84 text appears instead, linked to them.
6. **L0229.** The text here lacks the leading "* " footnote marker of the original quote.

## Before running coders: the brief's hard-coded details

`CODER_BRIEF.md` is unchanged, so it still says:

- 362 passages;
- read `analysis/linecoding/lines_masked.csv`;
- do not open `_key_DO_NOT_OPEN.json`;
- write `analysis/linecoding/<CODER>_codes.jsonl`.

The assignment message for each coder must override all four:

- 2,130 passages;
- read `analysis/linecoding/baserate/lines_masked_baserate.csv`;
- do not open anything in `baserate/` except the CSV and the brief;
- write to `analysis/linecoding/baserate/<CODER>_codes.jsonl`. Use new coder ids, not K1–K3.

Without the last override a coder would overwrite the original `K1_codes.jsonl`.

## Known problems

- **OCR noise** stays in the text: "our- selves", "Theologico-Voliticus", "taugft", garbled formulas in Ep. 36. This is the same as in the original 362.
- **Residual identity cues** survive masking:
  - book titles such as "Tractatus Theologico-Politicus" and "Ethics";
  - subject matter: Boyle's nitre experiments, Boxel's ghosts, Burgh's Catholicism;
  - role words, such as "the Author" in Velthuysen's letter.

  A coder can often guess the author. The test is blind to labels, not to content.
- **Courtesy fragments.** A few short census chunks are mostly closing formulas ("Most distinguished Sir, Your most friendly and devoted servant The [place], [date]."). They will code `none`.
- **Overlap.** L0392 and L0393 overlap, as they did in the original set.

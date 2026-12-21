# Evidence companion to *To Understand, Not to Mock: The Life and Mind of Spinoza*

This deposit holds the evidence behind the printed notes of the book by Matthew H. Maxwell. Archived on Zenodo with a DOI (see the repository's releases).

## Contents

| File | What it is |
|---|---|
| `notes_to_evidence.csv` | One row per note as first drafted. `chapter` and `note` give the printed chapter and note number; `note_as_drafted_number` the number before notes were merged; `ledger_ids` the evidence-ledger entries the note relied on; `evidence_grades` any grade attached to modern scholarship; `project_files` the source files read; `note_as_drafted` the full note before it was shortened for print. Chapter 0 is the Introduction. |
| `notes_discussion/chNN.md` | Longer discussion removed from printed notes (scholarly disputes, reasoning, translation comparisons), filed under the printed note number. |
| `ledger.csv` | The evidence ledger: 1,228 entries, each a quotation or fact from a primary or early source, with source, date, tier (1 = Spinoza's own words … 4 = later report) and notes. |
| `LEDGER_README.md`, `LEDGER_BRIEF.md` | How the ledger was built, tiered and checked. Paths in them refer to the author's working project and are kept for the record. |
| `evidence_by_chapter.md` | The full Part III.4 of the book: for each chapter, its main claims, the evidence for each (letters, documents and ledger entries by L-number), source tiers, modern scholarship with its status, a firmness rating, and what cannot be known. The printed book keeps only the last of these. |
| `timeline.md` | The full Part III.5: 137 dated rows, each with its source and the kind of evidence that carries it. The printed book gives a short chronology. |
| `CHECKS_2026-12.md` | Notes first left unchecked, checked against primary sources in December 2026, with results and sources. Rows of `notes_to_evidence.csv` affected are tagged. |
| `baserate_coding/` | The blind coding of all of Spinoza's letters and his correspondents' letters reported in the Introduction, Chapter 18 and Part III. |

## How to trace a printed note

Find the chapter and note number in `notes_to_evidence.csv`. Several drafted notes may map to one printed note where notes were merged. Read `ledger_ids` against `ledger.csv`, and the note's entry in `notes_discussion/` for any longer discussion.

## Licence

Creative Commons Attribution 4.0 International (CC BY 4.0).

# Masked line-coding brief

You are one of three independent coders. You will code 362 short passages from one 17th-century writer's letters (in an English translation). You are NOT told who he was writing to, when, or what the letter was about, and you must not try to find out: do not open any other file in this project, and in particular do not open `analysis/ledger.csv`, anything under `analysis/rating/`, `profile/`, or the file `_key_DO_NOT_OPEN.json`. Use only this brief and `<project root>/analysis/linecoding/lines_masked.csv` (columns: code, quote).

Code each passage ON ITS OWN WORDS ONLY, applying the same standard to every passage whoever you guess the addressee to be. The purpose is to count, with one fixed standard, how often the writer's wording belittles a person, as opposed to disagreeing with an argument.

For each passage give:
- `code`: the passage code (X001 …).
- `act`: exactly one of
  - `none` — no evaluation of any person or of any person's views (narrative, logistics, courtesy formula, exposition of his own view, request, report).
  - `argument` — rejects, corrects or criticises a claim, argument, book or doctrine, without disparaging the person who holds it.
  - `returned` — throws back the other party's own words or charge, or answers a stated accusation in kind, without adding disparagement beyond what he is answering.
  - `belittle` — disparages a person or group: their intelligence, attention, honesty, motives, character, piety or worth (e.g. says they did not read carefully, are led by prejudice or superstition, are unworthy of reply, are ignorant, slavish, foolish; mockery of the person).
  - `affirm` — praises, thanks, or expresses regard or affection for a person.
  - `self` — speaks about himself (his aims, habits, feelings, circumstances, fears) without evaluating others.
  If a passage does two things, choose `belittle` if any part of it disparages a person or group; otherwise choose the act that takes most of the words.
- `target` (only when act is `belittle`, `returned`, `argument` or `affirm`): `addressee` (the "you" of the passage), `third-party-person` (a named or identifiable individual who is not "you"), `group` (a class of people: theologians, the common people, a sect, a nation, a church, "philosophers", critics in general), or `unclear`.
- `strength` (only when act is `belittle`): `mild` (a reproach or slighting phrase) or `marked` (open contempt, insult or mockery).
- `confidence`: `low`, `moderate` or `high`.
- `note`: at most 12 words, only if needed.

Work through all 362 passages; do not skip. Period style is not a reason to change a code: code what the words do. Do not let one passage influence another.

Write one file: `<project root>/analysis/linecoding/<CODER>_codes.jsonl` (your coder id is in your assignment), one JSON object per passage, all 362 codes once, in the order of lines_masked.csv. Validate that it parses and that every code is present once. Use scratch files with your coder id in the name only.

Final reply: the path; counts by act; for `belittle`, counts by target and by strength; and the five passages you found hardest to code.

# Assignment for base-rate coders (overrides the file names and counts in CODER_BRIEF.md)

Follow `CODER_BRIEF.md` in this folder for the coding rules (act, target, strength) exactly, with these changes:

- The passages are from **several writers' letters**, mixed together; do not try to work out who wrote any passage. Apply one fixed standard to every passage. In `target`, "addressee" still means the "you" of the passage.
- Personal names, places and dates have been replaced by placeholders such as [PERSON], [PLACE], [DATE]. Code the words that remain.
- Your input file is the chunk named in your assignment: `analysis/linecoding/baserate/chunkN.csv` (columns code, quote). Code every passage in it once, in order.
- Your output file is `analysis/linecoding/baserate/codes_<CODER>_chunkN.jsonl`, one JSON object per passage (fields code, act, target, strength, confidence, optional note). Never write anywhere else; never touch `analysis/linecoding/K1_codes.jsonl` or any other existing file.
- Do not open any other file in the project (in particular not `_key_baserate_DO_NOT_OPEN.json`, `_build_log_DO_NOT_OPEN.json`, `build_baserate.py`, `README.md`, the ledger, or anything outside this folder except the brief).
- Work through the chunk in batches (e.g. 50 passages at a time, reading the CSV with Python and appending to your output). Validate at the end that the file parses and every code in your chunk appears exactly once.
- Final reply: the path, the number of passages coded, counts by act, and for `belittle` counts by target and strength.

# HMDA FTL sheets: pilot sample

30 sheets published on HMDA's lakes portal (https://lakes.hmda.gov.in/), fetched 3 Dec 2026 with
`python scripts/fetch_hmda_sheets.py`. The PDFs sit in `sheets/` and are git-ignored.

- `manifest.csv`: register row, source URL, size, sha256, fetch time. `group` = `named` (9 lakes from
  `configs/lakes.yaml`) or `random` (14 final + 7 preliminary, fixed seed). Any rate must come from the random
  group only; the named lakes were picked by us. `match = assumed` still needs a check on the map.
- `inventory.csv`: what each sheet prints in its "Lake details" box. **First reading only.** `second_reader` is empty
  until another person reads the sheet. Blank = not printed; `nil` = the sheet says Nil.

A sheet is the document on the portal, with its register status (final or preliminary). Most title blocks still say
"Draft Copy". Nothing here is an input to the pipeline, and no sheet counts toward the published error rate until its
vertex table is transcribed, read twice and passes the gates uncorrected.

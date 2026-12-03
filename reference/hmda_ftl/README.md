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

## Coordinates and audit (3 Dec 2026)

- `vertices/<id>.csv`: 1,153 points from all 30 sheets, **as printed, mistakes included**. `read_by` says how each was read:
  `ocr` (macOS text recognition, 796 points), `eye` (read from the enlarged scan, 332), or a look-alike digit such as 5/6 or
  3/8 settled by the printed side length (25, each change written out). Where sides are printed, they act as a checksum.
  Two tables have no sides to check against: 4809 and 2749.
- `python scripts/audit_hmda_sheets.py` writes `audit.csv` (does each sheet agree with itself), `gaps.csv` and `gaps.png`
  (our line against the sheet's shore, 7 lakes). Gaps run along the tabulated shore only: the dam side has no coordinates.
- A sheet is flagged only if it fails with **both** ways of closing the dam side. That rule was written after looking at this
  pilot, so it must be frozen before the main sample.
- Still to do: a second person reads every sheet (`second_reader` in `inventory.csv`).

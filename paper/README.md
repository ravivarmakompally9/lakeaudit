# Paper draft (6 Dec 2026)

**Main version: `Design_and_Implementation_FTL_Reconstruction_System.pdf`**, IEEE conference template (LaTeX), 9 pages, titled and structured like the reference paper the team was given, built from `latex/main.tex`
with `tectonic -X compile main.tex` (run inside `latex/`; figures are read from `figures/`). It can also be uploaded to Overleaf
with the `figures/` folder. The Word file below is the earlier, superseded version.

- `HMDA_FTL_satellite_evaluation_draft.docx`: the draft, two-column IEEE-style layout. Built from `final.md` with
  `node build_docx.js final.md HMDA_FTL_satellite_evaluation_draft.docx` (needs `npm install docx@9`).
- `numbers.json` (from `make_numbers.py`): every number quoted, with its source file. `register_counts.json`: the portal counts.
- `references.md`: verified references with how each was checked, and what could not be verified.
- `figures/`: figures and captions, with the scripts that made them in this folder. `fig6_cadastral.py` needs the scanned
  cadastral map rendered first (steps in its docstring).

Before submission: second reading of all 30 sheets by a co-author, guide review, confirm [14]-style author order in references.md notes.
Nothing in the paper is a legal determination; HMDA's notified line is the reference throughout.

`frequency/`: the base paper's water-frequency computation (scripts only). Its full run was stopped on 6 Dec 2026 because it is slow on a laptop; the paper says these results are pending.

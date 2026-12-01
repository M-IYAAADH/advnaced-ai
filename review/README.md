# Paper (MF-106; previously the MF-70 literature review)

- `flood_literature_review.docx`: the paper in the coursework template, about 6.6 pages before the references in LibreOffice (limit: 6, at most 7; student instruction of 1 Dec 2026, MF-109): abstract, introduction, literature review (pages 1 to 4), experiments for both parts (where and when) and conclusions, then 33 references (31 journal articles) and a source-code appendix. References and appendix are outside the page count (confirm with the lecturer, MF-91). The longer 56-reference version is in git history (commit 6e519f6).
- `review_content.py`: the text, with `*italic*` markup. Rebuild with the two commands below. Rebuilding overwrites the .docx, so stop using the script once you edit in Word.
  1. `python review/paper_figures.py` (project environment): writes `paper_map.png` and `paper_power.png` from the derived data and the saved notebook output.
  2. `soffice --headless --convert-to docx "COURSEWORK  SUBMISSION TEMPLATE _RESEARCH PAPER TEMPLATE .doc" --outdir <tmp>` then `python review/build_full_review.py <tmp>/<converted>.docx review/flood_literature_review.docx` (needs python-docx).
- Numbers in the Experimentation section are typed from the saved outputs of `notebooks/flood_model_comparison.ipynb` (mean average precision: from `scripts/daily_flood_models.py` evaluation). Re-check them after any rerun.
- `fig2_framework.*`, `render_fig2.py`, `flood_review_draft.*` and `build_review.py` belong to the earlier drafts and are not used by the paper.

## Before submission

1. **Read the sources.** Articles added in the second search round (1 Dec 2026) were read as abstracts only. Every claim was limited to what was read in an abstract, or in full text for Mobley, Ploton, Hawker 2022 and part of Bentivoglio. Check each claim against the PDF, using `../research/lit_review_relevance.md`.
2. **Verification log:** `../research/lit_review_verification.md` lists corrections and which claims are still abstract-only. Wadey 2017 is now cited from its abstract; Fu 2022 is still out until read. The log also covers sources since cut from the paper.
3. **Search method (section 2).** It records an assistant-run second round; make it match what you actually did. If you add database searches (Scopus, Web of Science), update the numbers screened and retained.
4. **Name and student number** go in the title block.
5. **Check in Microsoft Word:** page count (references should start on page 7 at the latest, or page 8 at the very limit), table and figure placement, fonts. Save as .doc if the lecturer requires it.
6. **Check references** against Cite Them Right Online: DOI format, article-number journals, and the group author in Wisz *et al.*
7. **AI use:** follow the module's AI policy and declare the assistance if required.
8. **Lecturer questions (MF-91):** whether the experiments count inside the six pages (the paper now puts them outside), whether the appendix is required, and the file format.
9. **RF071** and several other records have not been checked against their source articles (MF-11).

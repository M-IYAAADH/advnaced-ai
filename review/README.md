# Paper (MF-106; previously the MF-70 literature review)

- `flood_literature_review.docx`: the paper in the coursework template, 6 pages in LibreOffice including the references (student instruction of 6 Dec 2026): abstract, introduction, literature review, experiments for both parts (where and when) and conclusions, then 16 references (2020 to 2025, all journal articles; Hollmann *et al.* 2025 added for TabPFN, MF-110). The experiments compare classical models with two advanced AI models, a neural network and TabPFN. Result tables are screenshots cropped from `notebooks/flood_model_comparison.pdf` (export: `jupyter nbconvert --to html`, add `@page { size: A4 landscape; margin: 10mm; }`, print to PDF with headless Chrome); result graphs are `paper_power.png` and `paper_results.png`. No code appendix: a placeholder Google Drive link sits under the name placeholder. The longer 33-reference version is in git history (commit 2900328).
- `review_content.py`: the text, with `*italic*` markup. Rebuild with the two commands below. Rebuilding overwrites the .docx, so stop using the script once you edit in Word.
  1. `python review/paper_figures.py` (project environment): writes `paper_map.png`, `paper_power.png`, `paper_results.png`, `paper_table_a.png` and `paper_table_b.png` from the derived data and the saved notebook output.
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

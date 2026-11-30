# Literature review (MF-70 draft)

- `flood_literature_review.docx`: full draft in the coursework template. In LibreOffice the body ends on page 6 and the references follow, which are not counted.
- `review_content.py`: the text, with `*italic*` markup. `build_full_review.py` rebuilds the .docx from it, `refs.json` and the figures. Rebuilding overwrites the .docx, so stop using the script once you edit in Word.
- `fig2_framework.svg/png`: Figure 2. Figure 1 is `../derived/male_wards_map.png`. `render_fig2.py` re-renders the PNG from the SVG at print resolution (1280 px, tagged 300 dpi; needs Edge or Chrome). The .docx still embeds the older 640 px PNG until the figure is re-inserted or the .docx rebuilt.
- `flood_review_draft.docx`: the earlier skeleton with writing notes (MF-40).

## Before submission

1. **Read the sources.** Every claim was limited to what was read in an abstract, or in full text for Mobley, Ploton, Valavi (preprint), both Hawker papers and part of Bentivoglio. Check each claim against the PDF, using `../research/lit_review_relevance.md`.
2. **Verification log:** `../research/lit_review_verification.md` lists corrections and which claims are still abstract-only. Wadey 2017 is now cited from its abstract; Fu 2022 is still out until read.
3. **Search method (section 1).** Make it match what you actually did. If you add database searches (Scopus, Web of Science), update the numbers screened and retained.
4. **Name and student number** go in the title block.
5. **Check in Microsoft Word:** page count (six pages before References), table and figure placement, fonts. Save as .doc if the lecturer requires it.
6. **Check references** against Cite Them Right Online: DOI format, article-number journals, and the group author in Wisz *et al.*
7. **AI use:** follow the module's AI policy and declare the assistance if required.
8. **Project numbers.** "About 11 of 75 cells" and the FABDEM median of 5 m and maximum of 15 m come from this project. Re-check them if the data change.

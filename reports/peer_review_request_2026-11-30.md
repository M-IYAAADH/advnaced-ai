# Peer review request: MF-51, MF-52, MF-54, MF-60, MF-84, MF-87 (30 Nov 2026)

All of these tasks are in **Review** in `sprint.md`. CLAUDE.md §7 says someone other than the author must move each one to **Done**. The author is M1 (Iyaadh, with Claude). MF-51 and MF-54 were Aslan's (M2) rows, but the author did them, so **Aslan or Gaanith should review** them.

Reviewing doesn't mean redoing the work. Check that each acceptance check in `sprint.md` is met, try to break the claims, and write down what you find.

## Setup (about 5 minutes)
```
git pull
python3.12 -m venv .venv && source .venv/bin/activate   # or use your existing environment
pip install -r requirements.txt
python scripts/rank_grid_cells.py        # Part A: where
python scripts/daily_flood_models.py     # Part B: when
python scripts/rebuild_all.py --check-only
```
Then open `notebooks/flood_model_comparison.ipynb` in VS Code or Jupyter and run all cells (Kernel → Restart & Run All). It should finish with **0 errors**, and its numbers should match the tables below.

## What to check

### MF-51: spatial folds (`scripts/rank_grid_cells.py`, `out_of_fold`)
- [ ] The folds are the six MF-26 blocks from `derived/grid_blocks.csv`, with 57 cells: land fraction >= 0.25, plus G333600_461800.
- [ ] No held-out cell is used in training (there is an assert in `out_of_fold`).
- [ ] Each location group sits in one cell, so it sits in one block. Check the `location_groups` column in `derived/grid_evidence.csv`.

### MF-54: leakage checks
- [ ] The scaler is fitted on training rows only. Both scripts assert `StandardScaler.mean_` equals the training mean.
- [ ] The rank-sum uses no training data, only ranks within the scored cells.
- [ ] Part B: training stops 7 days before each test year, and no storm group sits on both sides (`folds` in `daily_flood_models.py`).
- [ ] Known gap: the acceptance check asks for "a test". The checks are asserts inside the scripts, not a separate test file. Decide whether that's enough.

### MF-52: ranking model (Part A)
- [ ] The design in the docstring was fixed before results were seen, and the code matches it.
- [ ] `derived/mf52/ranking_map.png` is labelled as exploratory, not a flood-risk map.

### MF-60: Part A evaluation (`derived/mf60/evaluation.csv`, `reports/mf60_ranking_results.md`)
- [ ] Recall@k counts hits per held-out block and sums them. Scores are never pooled across folds.
- [ ] No accuracy, F1 or AUC is scored against unknown cells.
- [ ] Results are shown with pump-site records (version b) and without them (version a), and with the construction-confounded cells relabelled as background (version c; MF-108 also drops them, notebook C2b).
- [ ] Spot-check: logistic, version a, top 20% = **4 of 11, p ≈ 0.06**.

### MF-84: notebook Part A (`notebooks/flood_model_comparison.ipynb`)
- [ ] It compares eight models plus random: rank-sum, logistic, road density only, random forest, gradient boosting, RBF SVM, k-NN, one-class SVM.
- [ ] Spot-check: gradient boosting, version a, top 20% = **5 of 11, p ≈ 0.008**. Version c finds **1 of 6**.
- [ ] The conclusions say no model beats random after correcting for 72 tests. Do you agree?

### MF-87: notebook Part B and `scripts/daily_flood_models.py`
- [ ] Labels: v003 accepted rain events with single-day dates. Overnight, uncertain, coastal and mixed days are masked, not counted as negatives. Expect **26 flood days, 21 masked days, 1,366 others**, from 2023 to 13 Nov 2026.
- [ ] ERA5 daily = local hours 00-23 (decision TA002-01). Incomplete days are dropped, not filled.
- [ ] Same-day and next-day results are kept separate. Next-day is described as a hindcast, not a forecast.
- [ ] Spot-check, same day: logistic (all) = **13 of 21** flood days caught in the top 5% of days, p = 0.0001. Next day: **5 of 21**.
- [ ] Check the label dates against `male_flood_ai_data/03_reviewed/events/flood_events.csv` for a few events, e.g. EVT0028 (3 Jan 2025) and EVT0038 (30 Jul 2026, RF071).

## Ask yourself
- Does any sentence in the conclusions claim more than the outputs show? For example "predicts floods", "risk map", or "accuracy" without "reported".
- Is "label 0" described as **no report**, never as dry?
- Would you be able to defend the numbers if the lecturer asked?

## When you finish
1. `git pull`.
2. Write your findings at the end of this file under your name, one line each: OK, fixed, or an issue with what to change.
3. If everything passes, set the task's Status to **Done** in `sprint.md`. If not, leave it in Review and list the issues.
4. Commit (`MF-xx: Done after review`) and push.

## Reviewer findings
_(add below)_

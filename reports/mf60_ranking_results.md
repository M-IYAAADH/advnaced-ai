# MF-51, MF-52, MF-54, MF-60: exploratory area ranking and its spatial evaluation

30 Nov 2026. The student reports that the lecturer requires an experiment with results (recorded in `agent.md` §3), so this is the experiment. Built by `scripts/rank_grid_cells.py` (also a step in `scripts/rebuild_all.py`). All numbers below come from `derived/mf60/evaluation.csv`, `derived/mf60/boyce.csv`, `derived/mf52/coefficients.csv` and `derived/mf52/cell_ranking.csv`.

## Question
Do the open covariates rank the reported-flooding cells above other cells in **blocks the model has not seen**? The output is a ranking, not a flood probability. Evidence is positive-only: unknown cells are background, never dry.

## Design (declared in the script docstring before results were seen)
- **Cells:** 57. These are the 56 cells with land fraction >= 0.25, plus the MF-26 exception G333600_461800 (West Park/STO).
- **Folds (MF-51):** leave one block out over the six MF-26 blocks (A to F). Each location group lies in a single cell, so it also lies in a single block.
- **Positive versions:** (a) stated flooding, 11 cells; (b) (a) plus pumping-only, 16 cells; (c) (a) with the 5 RF071 construction-confounded cells relabelled as background, 6 positives. The cells stay in the grid (correction, MF-108).
- **Models (MF-52):**
  - *ranksum*: no fitting. Low FABDEM 10th percentile and high building coverage, ranked within the scored cells.
  - *logistic*: presence-background L2 logistic regression (C = 1, balanced class weights) on FABDEM p10, building coverage (Google >= 0.75) and distance to the coast.
  - *bias_only*: the same logistic regression on vehicular road density alone. It is a reporting-bias proxy, because main roads are over-reported.
  - *random*: expected hits under a random ranking within each block, plus a permutation p-value (9,999 permutations, seed 0).
- **Leakage checks (MF-54):** the script asserts that no held-out cell is in training, and that the scaler's mean equals the training-fold mean. The rank-sum uses no training data.
- **Metric (MF-60):** recall@k. In each held-out block, flag the top 10%, 20% or 30% of cells, then sum hits over blocks; scores are never pooled across folds. The continuous Boyce index, computed on within-block percentile ranks, is indicative only. No AUC against unknown cells, no accuracy and no F1.

## Results: hits on held-out blocks (permutation p in brackets)

| Version (positives) | Model | Top 10% | Top 20% | Top 30% |
|---|---|---|---|---|
| a (11) | ranksum | 2 (0.41) | 2 (0.60) | 3 (0.69) |
| a (11) | logistic | 3 (0.11) | 4 (0.06) | 4 (0.40) |
| a (11) | bias_only | 1 (0.82) | 1 (0.91) | 2 (0.91) |
| b (16) | ranksum | 2 (0.64) | 3 (0.53) | 4 (0.80) |
| b (16) | logistic | 2 (0.64) | 5 (0.07) | 7 (0.12) |
| b (16) | bias_only | 2 (0.64) | 3 (0.54) | 6 (0.30) |
| c (6) | ranksum | 1 (0.55) | 1 (0.69) | 2 (0.57) |
| c (6) | logistic | 0 (1.00) | 0 (1.00) | 1 (0.88) |
| c (6) | bias_only | 2 (0.15) | 2 (0.26) | 3 (0.22) |

A random ranking would find about 17% of positives in the top 20% of cells. That is 1.8 hits under version (a), 2.7 under (b) and 1.0 under (c).

**Coefficients for the logistic model fitted on all cells (standardised):**

| Version | FABDEM p10 | Building coverage | Distance to coast |
|---|---|---|---|
| a | +0.33 | -0.08 | -0.97 |
| b | -0.05 | +0.19 | -1.03 |
| c | -0.54 | -0.23 | +0.14 |

## Findings
1. **No model ranks unseen blocks reliably better than random.** The best result is logistic regression at the top 20%: 4 of 11 positives under (a), p = 0.06, and 5 of 16 under (b), p = 0.07. No result reaches p < 0.05. Nine model-and-version pairs at three shares were tested, so even p = 0.06 would not survive a multiple-comparison correction.
2. **The logistic model's signal is distance to the coast.** It disappears when the construction-confounded cells are relabelled as background. Under (a) and (b), positives sit near the shore (coefficient about -1). Under (c) it finds 0 of 6 at the top 20%, and the coast coefficient flips sign; that flip is partly from the labelling (see the MF-108 correction below). The near-shore pattern is driven largely by the RF071 cells on Boduthakurufaanu Magu, the road along the north shore, plus the coastal pump sites. The map (`derived/mf52/ranking_map.png`) shows a ring of high scores around the coast.
3. **Elevation does not behave consistently.** The FABDEM coefficient changes sign across versions. This fits FABDEM's known limits on Malé: it is a 30 m model, not a surveyed DEM, and has a high zero-share at the coast.
4. **The physically motivated rank-sum is no better than random.** On this evidence, low ground and dense buildings do not separate reported cells from unreported ones.
5. **The reporting-bias proxy is no better than random either,** except in version (c), with 2 of 6 at the top 20% (p = 0.26). So the evidence neither shows nor rules out reporting bias toward main roads.
6. **The Boyce index is unstable,** ranging from -0.39 to 0.81 across models and versions with no consistent order. With 6 to 16 positives it cannot be interpreted.

## Correction and extra check (MF-108, 1 Dec 2026, post hoc)
Source: `robustness.shared_record_check`, shown in notebook section C2b. Top 20% of cells.
- Version (c) never removed the RF071 cells. With them dropped instead (52 cells, 6 positives), the best of the 8 MF-84 models find 2 of 6 and the logistic coast coefficient is -0.05, not +0.14.
- RF071 spans blocks A and C, so leave-one-block-out trains and tests on one report. With it left out of training, logistic regression falls from 4 to 2 of 11 and k-NN from 2 to 0. Gradient boosting stays at 5 of 11, but 3 of those hits are RF071 cells, so its p-value overstates the evidence.
- The conclusion is unchanged: no model ranks unseen blocks reliably better than chance.

## What this supports in the write-up
- The experiment is a reproducible, spatially validated test that returns a **negative result**. With 6 to 16 positive-only cells and open 30 m covariates, area susceptibility cannot be ranked better than chance in unseen blocks.
- It supports the MF-50 draft recommendation: the main result stays descriptive (the evidence map). The ranking map is an exploratory figure, labelled as such.
- It is evidence for the review's data-gap argument. Observed-dry records, a surveyed DEM and drainage or pump locations (agency requests MF-17, MF-23) are what would make the model informative.
- Do not describe the ranking map as a flood-risk or susceptibility map, or name cells as "high risk" from it.

## Limits
- There are only 6 to 16 positives, and blocks hold 0 to 5 each. Results swing by a single cell.
- The design was fixed in advance, but the covariate choice drew on the MF-30 descriptive comparison of the same cells. A truly independent test needs new events.
- Recall@k uses rounded counts per block (top 20% of a 7-cell block is 1 cell). The permutation null uses the same rounding.
- The OSM wards and FABDEM caveats in `CLAUDE.md` §3 apply.

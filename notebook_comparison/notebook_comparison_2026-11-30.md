# Notebook comparison: main vs experimental (30 Nov 2026)

Compares `notebooks/flood_model_comparison.ipynb` (MF-84 Part A, MF-87 Part B; "main") with `notebooks/experimental_models.ipynb` (MF-89; "experimental"). Both were re-run on the merged `main` branch (`feee5cf`) with the pinned `requirements.txt`; both finished with 0 errors. All numbers below come from the saved notebook outputs.

## Verdict

- **Main is the stronger notebook and should be the submitted model comparison.** It answers both parts of the where-and-when question with the stricter evaluation design.
- **Keep the experimental notebook's Part A.** It adds the model families common in the flood-susceptibility literature, and its results support the main conclusion that the limit is the data, not the algorithm.
- **Drop or rebuild the experimental notebook's Part B.** It repeats main's Part B with a weaker design.

## Part A: which areas flood (200 m cells)

Both notebooks use the same 57 cells, six spatial blocks, three positive versions and leave-one-block-out recall@k, so the results compare directly. Random expected hits at the top 20% are 1.8 (version a), 2.7 (b) and 1.0 (c).

| | Main (MF-84) | Experimental (MF-89) |
|---|---|---|
| Models | rank-sum, logistic, road density, random forest, gradient boosting, RBF SVM, k-NN, one-class SVM | frequency ratio, MaxEnt-style, Gaussian NB, PU bagging, Mahalanobis envelope, isolation forest, spatial kernel (+ rank-sum and logistic re-run) |
| Best at top 20%, version a | gradient boosting 5 of 11, p = 0.008 | MaxEnt-style 4 of 11, p = 0.067 |
| Version c (RF071 cells relabelled as background, not removed; corrected 1 Dec 2026, MF-108) | fitted models at most 1 of 6; road density 2 of 6 | five models reach 2 of 6 (p ≈ 0.26) |
| Training vs held-out recall@20%, version a | large gaps: random forest and k-NN 0.64 vs 0.18; gradient boosting 0.64 vs 0.45 | MaxEnt-style 0.36 vs 0.36, frequency ratio 0.36 vs 0.27; PU bagging 0.55 vs 0.27 |
| Multiple-testing note | 72 tests, Bonferroni threshold ≈ 0.0007 | 81 tests, no correction applied |

**Findings**
1. **Neither notebook finds an area model that beats random.** No result passes a multiple-testing correction.
2. **Main's best number is probably chance.** Gradient boosting's 5 of 11 drops to 1 of 6 under version c, it scores much better on training cells than held-out ones, and its Boyce index is negative (−0.21 a, −0.90 c).
3. **The experimental constrained models are more stable but find little.** MaxEnt-style and frequency ratio show almost no training/held-out gap and hold 2 of 6 under version c.
4. **Different model families agree with each other and still miss held-out cells.** Logistic, MaxEnt-style and Gaussian NB correlate at 0.81 to 0.83 (Spearman). This supports the shared conclusion that the open covariates and positive-only labels, not the algorithm, limit Part A.
5. The isolation forest is the only model in either notebook with a positive Boyce index in all three versions (0.50, 0.87, 0.44). With 6 to 16 positives this is noise-level evidence only.

## Part B: which days flood (daily, ERA5)

The two designs differ, so these numbers are indicative rather than directly comparable.

| | Main (MF-87) | Experimental (MF-89) |
|---|---|---|
| Period | 2023 to 13 Nov 2026 | 2020 to 13 Nov 2026 |
| Days, positives, masked | 1,372 eligible; 26 positives; 21 masked | 2,483 kept; 27 positives; 20 masked |
| Test-year positives (2024, 2025, 2026) | 9, 6, 6 | 9, 6, 6 |
| Features | rain, wettest hour, previous 3 days, modelled sea level, season | rain, 1 h and 3 h peaks, rain hours, previous day, 3- and 7-day totals |
| Leakage guards | 7-day embargo; storm groups kept on one side | yearly folds only |
| Experiments | same-day and next-day, kept separate | same-day only |
| Significance | permutation p-values, Bonferroni (16 tests) | none |
| Same-day hits in top 5% of days (of 21) | logistic (all) 13; logistic (rain) 12; rank by daily rain 10 | gradient boosting 11; rain total 10; logistic 10 |
| Same-day mean average precision | rank by daily rain 0.32; logistic (all) 0.29 | rain total 0.30; random forest 0.26; logistic 0.17 |
| Next-day | best 5 of 21 (p ≈ 0.003) | not run |

**Findings**
1. **Both agree that daily rainfall total is the score to beat.** On mean average precision it is the best or level with the best in both notebooks; fitted models beat it on hits by at most 1 to 3 days.
2. **Main's design is stronger:** the embargo, storm grouping, the separate next-day hindcast and the corrected p-values are all missing from the experimental version.
3. **Label counts differ slightly** (26 vs 27 positives, 21 vs 20 masked). The test-year counts match, so the difference is in the training years (the experimental notebook includes a 2022 event). Worth reconciling before both are cited.
4. **The experimental logistic model does worse than raw rain** (mean average precision 0.17 vs 0.30), probably because of its many correlated rainfall features. Main's leaner feature set does not have this problem.

## Reproducibility check

Re-running main on Windows reproduced every output except Part B's random forest: next-day hits 2 of 21 (p = 0.29) against 3 of 21 (p = 0.08) in the saved run, and 2025 same-day average precision 0.307 against 0.319. Every other model matched exactly. The conclusions do not depend on this model, but the cross-machine difference should be noted in the MF-87 review. The experimental notebook reproduced exactly.

## Recommendations

1. Submit main as the model-comparison notebook.
2. Cite the experimental Part A as a robustness check: literature-standard families, same folds, same negative result.
3. Either remove the experimental Part B or rebuild it on `scripts/daily_flood_models.py` so its folds, labels and p-values match main's.
4. Apply a multiple-testing correction in the experimental Part A findings, as main does.
5. Reconcile the 26 vs 27 positive-day count.

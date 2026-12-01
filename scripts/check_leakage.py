"""MF-105: leakage and statistics self-check for Parts A and B. Run from the project root: python scripts/check_leakage.py

Fails loudly (AssertionError) if a held-out cell or day leaks into training, if the embargo or storm rule breaks,
or if the exact p-value / Holm helpers disagree with hand-computed values.
"""
import sys
from pathlib import Path

import numpy as np
from scipy.stats import hypergeom

sys.path.insert(0, str(Path(__file__).resolve().parent))
import daily_flood_models as DM  # noqa: E402
import rank_grid_cells as R  # noqa: E402
import robustness as X  # noqa: E402

# Part A: every block is held out once, never in its own training set; the scaler assert inside R.fitted runs too.
df = R.load()
s = R.out_of_fold(df, R.logistic(R.FEATURES), "a")
assert s.notna().all() and set(df.block_id) == set("ABCDEF")
s = R.out_of_fold(df, X.target_group_logistic(), "a")
assert s.notna().all()

# MF-108: purging the shared RF071 record changes the logistic result; dropping its cells still leaves no hits.
q = X.shared_record_check(df, {"logistic": R.logistic(R.FEATURES)}, shares=(0.2,)).set_index("case")
assert q.hits.to_dict() == {"a, as run": 4, "a, purged": 2, "c, as run": 0, "c, dropped": 0}
assert q.cells.to_dict()["c, dropped"] == 52

# Part B: training ends at least EMBARGO_DAYS before the test year, and no storm group spans both sides.
t = DM.daily_table()
for exp in ("same_day", "next_day"):
    for year, train, test in DM.folds(DM.design(t, exp)):
        assert (test.index.min() - train.index.max()).days > DM.EMBARGO_DAYS
        assert not (set(train.storm) & set(test.storm)) - {""}
        assert (test.index.year == year).all()
    DM.sk(DM.LogisticRegression(max_iter=2000), DM.FEATURES)(train, test)  # asserts the scaler saw training days only

# Statistics helpers.
assert np.allclose(X.holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])
assert np.isclose(X.exact_p([(10, 2, 3)], 1), hypergeom.sf(0, 10, 3, 2))
assert np.isclose(X.exact_p([(10, 2, 0), (7, 1, 2)], 1), 2 / 7)
print("leakage and statistics checks passed")

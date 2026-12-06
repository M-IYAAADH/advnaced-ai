"""MF-87: which DAYS does Malé report rain flooding? Model comparison with chronological (forward-in-time) folds.

The "when" half of the two-part question (CLAUDE.md §1, decided 30 Nov 2026). Label 0 means "no accepted report",
not a dry day, so scores measure agreement with reports, not true accuracy.

Predeclared design (fixed before any result was seen; change it only with a new run id):
  labels    male_flood_ai_data/03_reviewed/events/flood_events.csv (v003). Positive = event_start_date of an accepted
            rain event with date_certainty single_day or single_day_with_persistence. Masked (never negative): days of
            overnight windows, the day after a "with persistence" event, and all days of uncertain, coastal or mixed events.
  period    2023-01-01 to 2026-11-13 (reporting before 2023 is too sparse: 2 accepted rain events in 2020-2022)
  features  ERA5 via male-flood-basis/data/male_reanalysis_hourly_2020-2026.csv, labels local UTC+5 (TA002-01); daily
            day D = sum of labels 00-23. rain (mm), max_hour (mm), prev3 (mm, D-3..D-1), sea (daily max modelled sea
            level, m; phase offset unresolved, TA002-05), sin/cos day of year. Incomplete days are dropped, not filled.
  experiments  same_day: features of day D (explains reported days; not a forecast)
               next_day: features of day D-1 only (a retrospective hindcast; ERA5 was not available in real time)
  folds     expanding yearly: test 2024 | train 2023; test 2025 | train 2023-24; test 2026 | train 2023-25.
            Training stops 7 days before the test year (embargo); a storm group never spans train and test.
  models    random ranking (seeded), rank by daily rain (no fitting), logistic (rain only; all), random forest,
            gradient boosting, RBF SVM, k-NN, neural network (MLP), TabPFN (pretrained transformer; MF-110); hyperparameters fixed, not tuned
  metrics   per fold: average precision (random = prevalence) and recall@5% (flag the top 5% of test days);
            hits summed over folds, permutation p from random flagging within each fold.
          MF-108 renamed 'Rain threshold' to 'Rank by daily rain': its fitted cut-off never changed the ranking.
Outputs: derived/daily_models/evaluation.csv, derived/daily_models/daily_table.csv
Run from the project root: python scripts/daily_flood_models.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

import tabpfn_cache

ROOT = Path(__file__).resolve().parents[1]
EVENTS = ROOT / "male_flood_ai_data/03_reviewed/events/flood_events.csv"
ERA5 = ROOT / "male-flood-basis/data/male_reanalysis_hourly_2020-2026.csv"
SEA = ROOT / "male-flood-basis/data/male_sea_level_waves_hourly_2022-2026.csv"
OUT = ROOT / "derived/daily_models"
START, END = "2023-01-01", "2026-11-13"
FEATURES = ["rain", "max_hour", "prev3", "sea", "sin", "cos"]
RAIN = ["rain", "max_hour", "prev3"]
TEST_YEARS = (2024, 2025, 2026)
ALERT_SHARE, EMBARGO_DAYS, N_PERM, SEED = 0.05, 7, 9999, 0


def labels(idx):
    e = pd.read_csv(EVENTS, parse_dates=["event_start_date", "event_end_date"])
    y = pd.Series(0.0, index=idx)
    group = pd.Series("", index=idx)
    mask = set()
    good = (e.review_status == "accepted") & (e.flood_type == "rain")
    for _, r in e.iterrows():
        days = set(pd.date_range(r.event_start_date, r.event_end_date))
        if good[_] and r.date_certainty in ("single_day", "single_day_with_persistence"):
            if r.event_start_date in y.index:
                y[r.event_start_date] = 1
                group[r.event_start_date] = r.storm_group_id
            if r.date_certainty == "single_day_with_persistence":
                mask.add(r.event_start_date + pd.Timedelta(days=1))
        else:
            mask |= days  # overnight windows, uncertain, coastal and mixed events
    mask = [d for d in mask if d in y.index and y[d] != 1]
    y[mask] = np.nan
    return y, group


def daily_table():
    h = pd.read_csv(ERA5, usecols=["time_local", "precipitation_mm"], parse_dates=["time_local"]).set_index("time_local")
    s = pd.read_csv(SEA, usecols=["time_local", "sea_level_height_msl_m"], parse_dates=["time_local"]).set_index("time_local")
    idx = pd.date_range("2022-12-20", END, freq="D")  # a few lead-in days for prev3 and next_day
    r = h.precipitation_mm.resample("D").agg(["sum", "max", "count"]).reindex(idx)
    r.loc[r["count"] != 24, ["sum", "max"]] = np.nan
    sea = s.sea_level_height_msl_m.resample("D").agg(["max", "count"]).reindex(idx)
    sea.loc[sea["count"] != 24, "max"] = np.nan
    t = pd.DataFrame(index=idx)
    t["rain"], t["max_hour"], t["sea"] = r["sum"], r["max"], sea["max"]
    t["prev3"] = t.rain.shift(1).rolling(3, min_periods=3).sum()
    t["sin"], t["cos"] = np.sin(2 * np.pi * idx.dayofyear / 365.25), np.cos(2 * np.pi * idx.dayofyear / 365.25)
    t["y"], t["storm"] = labels(idx)
    return t


def design(t, experiment):
    X = t[FEATURES].shift(1 if experiment == "next_day" else 0)
    d = X.join(t[["y", "storm"]]).loc[START:END]
    return d[d.y.notna() & d[FEATURES].notna().all(axis=1)]


def folds(d):
    for year in TEST_YEARS:
        start = pd.Timestamp(f"{year}-01-01")
        test = d[d.index.year == year]
        train = d[d.index < start - pd.Timedelta(days=EMBARGO_DAYS)]
        train = train[~train.storm.isin(set(test.storm) - {""})]
        assert train.index.max() < test.index.min()  # forward in time only
        yield year, train, test


def sk(estimator, cols):
    def fit_score(train, test):
        m = make_pipeline(StandardScaler(), estimator)
        m.fit(train[cols], train.y.astype(int))
        assert np.allclose(m[0].mean_, train[cols].mean())  # scaler fitted on training days only
        return m.decision_function(test[cols]) if hasattr(m, "decision_function") else m.predict_proba(test[cols])[:, 1]
    return fit_score


MODELS = {
    # a constant score would tie-break by date and flag early-January days, so the baseline is a seeded random ranking
    "Random ranking": lambda train, test: np.random.default_rng(SEED).random(len(test)),
    "Rank by daily rain": lambda train, test: test.rain.to_numpy(),  # nothing is fitted
    "Logistic (rain only)": sk(LogisticRegression(C=0.1, class_weight="balanced", max_iter=2000), RAIN),
    "Logistic (all)": sk(LogisticRegression(C=0.1, class_weight="balanced", max_iter=2000), FEATURES),
    "Random forest": sk(RandomForestClassifier(n_estimators=500, min_samples_leaf=5, class_weight="balanced_subsample", random_state=SEED), FEATURES),
    "Gradient boosting": sk(GradientBoostingClassifier(n_estimators=100, max_depth=2, learning_rate=0.05, random_state=SEED), FEATURES),
    "RBF SVM": sk(SVC(C=1.0, gamma="scale", class_weight="balanced"), FEATURES),
    "k-NN": sk(KNeighborsClassifier(n_neighbors=15, weights="distance"), FEATURES),
    # last, so the permutation streams of the models above are unchanged for same_day; strong L2 (alpha) for ~30 positives
    "Neural network (MLP)": sk(MLPClassifier(hidden_layer_sizes=(16, 8), solver="lbfgs", alpha=1.0, max_iter=5000, random_state=SEED), FEATURES),
    # pretrained tabular foundation model: in-context prediction, no gradient training on these data; scores cached
    "TabPFN (transformer)": lambda train, test: tabpfn_cache.scores(train[FEATURES], train.y.astype(int), test[FEATURES]),
}


def evaluate(t, models=MODELS, rng=None):
    rng = rng or np.random.default_rng(SEED)
    rows = []
    for exp in ("same_day", "next_day"):
        d = design(t, exp)
        for name, fs in models.items():
            hits = pos = 0
            null = np.zeros(N_PERM)
            for year, train, test in folds(d):
                s = fs(train, test)
                y = test.y.to_numpy().astype(int)
                k = int(round(ALERT_SHARE * len(test)))
                order = np.lexsort((np.arange(len(s)), -s))  # stable, deterministic ties
                h = int(y[order[:k]].sum())
                hits, pos = hits + h, pos + int(y.sum())
                null += np.array([y[rng.permutation(len(y))[:k]].sum() for _ in range(N_PERM)])
                rows.append(dict(experiment=exp, model=name, fold=year, train_days=len(train), train_pos=int(train.y.sum()),
                                 test_days=len(test), test_pos=int(y.sum()), prevalence=y.mean(),
                                 avg_precision=average_precision_score(y, s) if np.ptp(s) else y.mean(),
                                 alerts=k, hits=h))
            rows.append(dict(experiment=exp, model=name, fold="all", test_pos=pos, hits=hits, recall_at_5pct=hits / pos,
                             perm_p=(1 + (null >= hits).sum()) / (N_PERM + 1)))
    return pd.DataFrame(rows)


def main():
    t = daily_table()
    OUT.mkdir(parents=True, exist_ok=True)
    t.loc[START:END].to_csv(OUT / "daily_table.csv", index_label="date", float_format="%.4f")
    ev = evaluate(t)
    ev.to_csv(OUT / "evaluation.csv", index=False, float_format="%.4f")
    print(ev[ev.fold == "all"][["experiment", "model", "test_pos", "hits", "recall_at_5pct", "perm_p"]].to_string(index=False))
    print(ev[ev.fold != "all"].pivot_table(index="model", columns=["experiment", "fold"], values="avg_precision").round(3).to_string())


if __name__ == "__main__":
    main()

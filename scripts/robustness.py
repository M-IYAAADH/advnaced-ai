"""MF-93 to MF-99: robustness, power and baseline checks for Part A (where) and Part B (when).

Added 30 Nov 2026 AFTER the MF-60/MF-87 results were seen, so everything here is a post-hoc check of the predeclared
runs, not a replacement for them. The predeclared tables in notebooks/flood_model_comparison.ipynb stay the main result.

  MF-93  target-group background (Part A): logistic whose background cells are weighted by road density, the
         reporting-bias proxy (Phillips et al. 2009). MF-89 already covers PU bagging and a MaxEnt-style model.
  MF-94  area of applicability (Part A): dissimilarity index of held-out cells (Meyer and Pebesma 2021), unweighted.
  MF-95  forecasting baselines (Part B): climatology (season only) and persistence (yesterday's report).
  MF-96  gauge rainfall (Part B): Hulhule SYNOP 6 h blocks against ERA5 over the same 05:00-05:00 local window.
  MF-97  event-level scoring (Part B): a storm counts as caught if any of its reported days is flagged.
  MF-98  power simulation (Part A).
  MF-99  exact hypergeometric p-values, Holm correction, bootstrap intervals, precision and sensitivity (both parts).
  MF-108 the RF071 shared record (Part A): purged from training, and dropped instead of relabelled (added 1 Dec 2026).
Nothing is written to disk; the notebook calls these functions.
"""
import numpy as np
import pandas as pd
from scipy.stats import hypergeom
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

import daily_flood_models as DM
import rank_grid_cells as R

SYNOP = DM.ROOT / "male_flood_ai_data/02_interim/weather_aligned/noaa_synop_6h_blocks_2020-2025_v002.csv"


# ---------- shared statistics ----------

def holm(p):
    """Holm step-down adjusted p-values (controls the family-wise error rate)."""
    p = np.asarray(p, float)
    order = np.argsort(p)
    adj = np.maximum.accumulate((len(p) - np.arange(len(p))) * p[order]).clip(max=1)
    out = np.empty_like(adj)
    out[order] = adj
    return out


def exact_p(blocks, hits):
    """P(random within-block flagging gets >= hits). blocks = [(n_cells, n_flagged, n_pos), ...]; sums of hypergeometrics."""
    dist = np.array([1.0])
    for n, m, k in blocks:
        dist = np.convolve(dist, hypergeom.pmf(np.arange(min(m, k) + 1), n, k, m))
    return float(dist[int(hits):].sum())


def cluster_ci(flags, groups, n_boot=5000, seed=0):
    """95% percentile bootstrap interval for the share of flagged positives, resampling whole groups (storms or blocks)."""
    f = pd.Series(np.asarray(flags, float)).groupby(np.asarray(groups)).agg(["sum", "count"]).to_numpy()
    idx = np.random.default_rng(seed).integers(0, len(f), (n_boot, len(f)))
    s = f[idx].sum(axis=1)
    return tuple(np.percentile(s[:, 0] / s[:, 1], [2.5, 97.5]))


# ---------- Part A ----------

def flagged_positives(df, s, y, share):
    """Per positive cell: was it in the top share of its held-out block? (same tie rule as R.recall_at_k)"""
    rows = []
    for blk, g in df.groupby("block_id"):
        top = R.flagged(s[g.index].to_numpy(), g.cell_id.tolist(), int(round(share * len(g))))
        rows += [dict(cell_id=g.cell_id.iloc[i], block_id=blk, flagged=i in top) for i in range(len(g)) if g[y].iloc[i]]
    return pd.DataFrame(rows)


def recall_table(df, s, y, share):
    """Hits, exact p and a block-bootstrap interval for one model and version."""
    f = flagged_positives(df, s, y, share)
    blocks = [(len(g), int(round(share * len(g))), int(g[y].sum())) for _, g in df.groupby("block_id")]
    hits = int(f.flagged.sum())
    lo, hi = cluster_ci(f.flagged, f.block_id)
    return dict(positives=len(f), hits=hits, recall=hits / len(f), ci_low=lo, ci_high=hi, exact_p=exact_p(blocks, hits))


def target_group_logistic(cols=R.FEATURES, bias=R.BIAS[0]):
    """Presence-background logistic; background cells weighted by road density so the background shares the reports' bias."""
    def fit_score(train, test, y):
        m = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=1000))
        w = np.where(train[y] == 1, 1.0, train[bias] / train.loc[train[y] == 0, bias].mean())
        w[train[y] == 1] *= w[train[y] == 0].sum() / (train[y] == 1).sum()  # balance the two classes' total weight
        m.fit(train[cols], train[y], logisticregression__sample_weight=w)
        assert np.allclose(m[0].mean_, train[cols].mean()), "scaler not fitted on training cells only"  # MF-54
        return m.decision_function(test[cols]), m
    return fit_score


def shared_record_check(df, models, shares=R.SHARES):
    """MF-108: RF071, one road report, gives version-a positives in two blocks, so leave-one-block-out trains and tests on it.

    Version c does not remove those cells; it relabels them as background. Rows per model and share:
      a, as run     the predeclared run
      a, purged     when the test block holds an RF071 cell, every RF071 cell is left out of training
      c, as run     the predeclared run (RF071 cells in the grid as background)
      c, dropped    RF071 cells left out of the grid altogether
    """
    rf = (df.a == 1) & (df.c == 0)  # in this cell set, version c differs from a only by the RF071 cells
    assert rf.sum() == 5 and df[rf].block_id.nunique() == 2, "RF071 cells changed"
    shared = set(df[rf].cell_id)

    def purged(fs):
        if fs is None:  # the rank-sum does not train
            return None

        def fit_score(train, test, y):
            if shared & set(test.cell_id):
                train = train[~train.cell_id.isin(shared)]
            return fs(train, test, y)
        return fit_score

    dropped = df[~rf].reset_index(drop=True)
    rows = []
    for name, fs in models.items():
        for case, d, f, y in (("a, as run", df, fs, "a"), ("a, purged", df, purged(fs), "a"),
                              ("c, as run", df, fs, "c"), ("c, dropped", dropped, fs, "c")):
            s = R.out_of_fold(d, f, y)
            for share in shares:
                flags = flagged_positives(d, s, y, share)
                expected = sum(g[y].sum() * round(share * len(g)) / len(g) for _, g in d.groupby("block_id"))
                rows.append(dict(model=name, case=case, share=share, cells=len(d), random_expected=expected,
                                 rf071_hits=int(flags[flags.cell_id.isin(shared)].flagged.sum()),
                                 **recall_table(d, s, y, share)))
    return pd.DataFrame(rows)


def area_of_applicability(df, cols=R.FEATURES):
    """Per held-out cell: dissimilarity index to its training blocks and whether it lies inside the area of applicability.

    DI = distance to the nearest training cell in training-standardised covariate space / mean pairwise training distance.
    Threshold = upper whisker (Q3 + 1.5 IQR) of the training cells' own DI, each computed against other training blocks.
    shortcut: covariates are unweighted (Meyer and Pebesma weight by importance); upgrade if a stable importance exists.
    """
    out = []
    for blk, test in df.groupby("block_id"):
        train = df[df.block_id != blk]
        sc = StandardScaler().fit(train[cols])
        Xtr, Xte = sc.transform(train[cols]), sc.transform(test[cols])
        d_tr = np.linalg.norm(Xtr[:, None] - Xtr[None], axis=2)
        mean_d = d_tr[np.triu_indices(len(Xtr), 1)].mean()
        same = train.block_id.to_numpy()[:, None] == train.block_id.to_numpy()[None]
        di_tr = np.where(same, np.inf, d_tr).min(axis=1) / mean_d
        q1, q3 = np.percentile(di_tr, [25, 75])
        thr = q3 + 1.5 * (q3 - q1)
        di = np.linalg.norm(Xte[:, None] - Xtr[None], axis=2).min(axis=1) / mean_d
        out.append(pd.DataFrame(dict(cell_id=test.cell_id, block_id=blk, di=di, threshold=thr, inside=di <= thr, a=test.a)))
    return pd.concat(out)


def simulate_power(df, effects=(0, 0.5, 1, 1.5, 2, 3), n_pos=(6, 11, 16, 30), n_sim=200, share=0.2, seed=0):
    """Power of the leave-one-block-out recall@20% test when a TRUE susceptibility surface exists.

    Truth: z = standardised(-FABDEM p10 + building coverage - coast distance) over the 57 cells, so the covariates carry
    the whole signal. A cell is reported with odds proportional to exp(effect * z) * road density (the reporting bias),
    drawing exactly n_pos cells. 'effect' is the log odds ratio per SD of z. Two rankers are scored: the MF-84 logistic
    (has to learn the direction) and an oracle that ranks by z itself (the ceiling the labels allow).
    Power = share of simulations with exact one-sided p < 0.05.
    """
    rng = np.random.default_rng(seed)
    X = (df[R.FEATURES] - df[R.FEATURES].mean()) / df[R.FEATURES].std()
    z = (-X.iloc[:, 0] + X.iloc[:, 1] - X.iloc[:, 2]).to_numpy()
    z = (z - z.mean()) / z.std()
    bias = (df[R.BIAS[0]] / df[R.BIAS[0]].mean()).to_numpy()
    logit = R.logistic(R.FEATURES)
    rows = []
    for n in n_pos:
        for e in effects:
            sig = {"logistic": 0, "oracle": 0}
            for _ in range(n_sim):
                w = np.exp(e * z) * bias
                d = df.copy()
                d["sim"] = 0
                d.loc[rng.choice(len(d), n, replace=False, p=w / w.sum()), "sim"] = 1
                blocks = [(len(g), int(round(share * len(g))), int(g.sim.sum())) for _, g in d.groupby("block_id")]
                try:
                    s_log = R.out_of_fold(d, logit, "sim")
                except ValueError:  # every positive in one block: its training folds hold no positive, count as a miss
                    s_log = pd.Series(0.0, index=d.index)
                for name, s in (("logistic", s_log), ("oracle", pd.Series(z, index=d.index))):
                    hits = sum(int(d.loc[g.index, "sim"].to_numpy()[list(R.flagged(s[g.index].to_numpy(), g.cell_id.tolist(),
                               int(round(share * len(g)))))].sum()) for _, g in d.groupby("block_id"))
                    sig[name] += exact_p(blocks, hits) < 0.05
            rows += [dict(n_pos=n, effect=e, odds_ratio_per_sd=np.exp(e), ranker=k, power=v / n_sim) for k, v in sig.items()]
    return pd.DataFrame(rows)


# ---------- Part B ----------

def baseline_models(t):
    """Climatology (season only) and persistence (a report yesterday). Both use only information available on day D-1."""
    prev = t.y.shift(1).fillna(0)  # masked or unreported yesterday counts as no report
    jitter = pd.Series(np.random.default_rng(DM.SEED).random(len(t)) * 1e-3, index=t.index)  # seeded tie-break
    return {
        "Climatology (season)": DM.sk(LogisticRegression(C=0.1, class_weight="balanced", max_iter=2000), ["sin", "cos"]),
        "Persistence (report yesterday)": lambda train, test: (prev + jitter).loc[test.index].to_numpy(),
    }


def flagged_days(t, experiment, model):
    """Per reported flood day in the test years: flagged in the top ALERT_SHARE of its year? Includes storm group."""
    rows = []
    for yr, a, b in DM.folds(DM.design(t, experiment)):
        s = model(a, b)
        top = set(b.index[np.lexsort((np.arange(len(s)), -s))[: int(round(DM.ALERT_SHARE * len(b)))]])
        rows += [dict(date=d, year=yr, storm=b.storm[d] or str(d.date()), flagged=d in top) for d in b.index[b.y == 1]]
    return pd.DataFrame(rows)


def day_and_event_recall(t, experiment, model):
    f = flagged_days(t, experiment, model)
    ev = f.groupby("storm").flagged.any()
    lo, hi = cluster_ci(f.flagged, f.storm)
    return dict(days=len(f), days_caught=int(f.flagged.sum()), day_recall=f.flagged.mean(), ci_low=lo, ci_high=hi,
                storms=len(ev), storms_caught=int(ev.sum()), storm_recall=ev.mean())


def gauge_vs_era5(t):
    """Rank days by Hulhule SYNOP rain or by ERA5 rain over the same 05:00-05:00 local window; no fitting, so no folds.

    Only days with all four SYNOP 6 h blocks and 24 ERA5 hours are kept (2023-01-01 to 2025-08-23). Day D's window is
    05:00 D to 05:00 D+1, which covers the daytime of D, when most reported floods start.
    """
    b = pd.read_csv(SYNOP, parse_dates=["block_start_local"])
    b["day"] = (b.block_start_local - pd.Timedelta(hours=5)).dt.floor("D")
    g = b.groupby("day").precipitation_mm.agg(["sum", "count"])
    gauge = g["sum"].where(g["count"] == 4)  # count ignores missing blocks
    h = pd.read_csv(DM.ERA5, usecols=["time_local", "precipitation_mm"], parse_dates=["time_local"]).set_index("time_local")
    e = h.precipitation_mm.shift(-6, freq="h").resample("D").agg(["sum", "count"])  # labels 06:00 D .. 05:00 D+1 -> day D
    era5 = e["sum"].where(e["count"] == 24)
    d = pd.DataFrame(dict(gauge=gauge, era5=era5)).join(t[["y", "storm"]], how="inner").loc[DM.START:]
    d = d[d.y.notna()].dropna()
    k = int(round(DM.ALERT_SHARE * len(d)))
    rows = []
    for col in ("gauge", "era5"):
        top = d.index[np.lexsort((np.arange(len(d)), -d[col].to_numpy()))[:k]]
        rows.append(dict(rain_source=col, days=len(d), flood_days=int(d.y.sum()), alerts=k, hits=int(d.loc[top, "y"].sum()),
                         recall_at_5pct=d.loc[top, "y"].sum() / d.y.sum(), avg_precision=average_precision_score(d.y, d[col])))
    return pd.DataFrame(rows), d

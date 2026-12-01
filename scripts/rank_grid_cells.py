"""MF-51, MF-52, MF-54, MF-60: positive-only ranking of 200 m grid cells, evaluated by leave-one-block-out.

Evidence is positive-only: a cell without a report is background (unknown), never dry. Scores are ranks, not
probabilities, and no accuracy, F1, calibration or AUC against unknown cells is reported (reports/mf50_decision_record.md).

Predeclared design (fixed before any result was seen; change it only with a new run id):
  cells     56 cells with land fraction >= 0.25 plus the MF-26 exception G333600_461800 (57 cells)
  folds     the MF-26 k = 6 blocks (derived/grid_blocks.csv block_id); each location group sits in one cell, so in one block
  positives version a (stated flooding), b (a + pumping only), c (a with the RF071 construction-confounded cells relabelled as
            background; they stay in the grid. Dropping them is a post-hoc check, robustness.shared_record_check, MF-108)
  models    random      expected hits under a random ranking within each block (analytic) and a permutation p-value
            ranksum     transparent, no fitting: rank(low FABDEM p10) + rank(high building coverage) within the scored cells
            logistic    presence-background L2 logistic (C = 1, balanced weights) on FABDEM p10, building coverage, coast distance;
                        scaler and model fitted on the training blocks only (MF-54)
            bias_only   the same logistic on vehicular road density alone, a reporting-bias proxy (main roads are over-reported)
  metric    recall@k: in each held-out block flag the top round(share * n) cells; hits are summed over blocks (scores never pooled)
            continuous Boyce index on within-block percentile ranks, indicative only at this sample size

Outputs: derived/mf60/evaluation.csv, derived/mf60/boyce.csv, derived/mf52/coefficients.csv,
  derived/mf52/cell_ranking.csv (all-cell fit, version a), derived/mf52/ranking_map.png/.pdf
Run from the project root: python scripts/rank_grid_cells.py
"""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch, Polygon
from scipy.stats import spearmanr
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_area_evidence_map import EXCEPTION, INK, ISLAND, SEA, rings, xy  # noqa: E402

D = Path("derived")
FEATURES = ["fabdem_p10_m", "building_coverage_google075", "dist_land_centroid_to_coast_m"]
RANKSUM = {"fabdem_p10_m": -1, "building_coverage_google075": 1}  # direction: +1 means higher value ranks higher
BIAS = ["road_density_vehicular_m_per_km2"]
SHARES = (0.1, 0.2, 0.3)
VERSIONS = ("a", "b", "c")
N_PERM, SEED = 9999, 0


def load():
    b = pd.read_csv(D / "grid_blocks.csv")
    a = pd.read_csv(D / "grid_attributes.csv").drop(columns=["ward", "land_fraction"])
    df = b[(b.kept_lf025 == "yes") | (b.cell_id == EXCEPTION)].merge(a, on="cell_id", validate="1:1")
    assert len(df) == 57 and df[FEATURES + BIAS].notna().all().all(), "cell set or attributes changed"
    for v in VERSIONS:
        df[v] = (df[f"positive_{v}"] == "yes").astype(int)
    return df.sort_values("cell_id").reset_index(drop=True)


def ranksum(test):
    return sum(d * test[c].rank(method="average") for c, d in RANKSUM.items()).to_numpy()


def fitted(estimator, cols, positives_only=False):
    """Wrap an unfitted sklearn estimator as fit_score(train, test, y) -> (scores, fitted pipeline)."""
    def fit_score(train, test, y):
        m = make_pipeline(StandardScaler(), estimator)
        fit_rows = train[train[y] == 1] if positives_only else train
        m.fit(fit_rows[cols], fit_rows[y])
        assert np.allclose(m[0].mean_, fit_rows[cols].mean()), "scaler not fitted on training cells only"  # MF-54
        s = m.decision_function(test[cols]) if hasattr(m, "decision_function") else m.predict_proba(test[cols])[:, 1]
        return s, m
    return fit_score


def logistic(cols):
    return fitted(LogisticRegression(C=1.0, class_weight="balanced", max_iter=1000), cols)


MODELS = {"ranksum": None, "logistic": logistic(FEATURES), "bias_only": logistic(BIAS)}


def out_of_fold(df, fit_score, y):
    """Score each block with a model fitted on the other blocks; fit_score None means the rank-sum."""
    s = pd.Series(np.nan, index=df.index)
    for blk, test in df.groupby("block_id"):
        train = df[df.block_id != blk]
        assert not set(train.cell_id) & set(test.cell_id)  # MF-54: no held-out cell in training
        s[test.index] = ranksum(test) if fit_score is None else fit_score(train, test, y)[0]
    return s


def flagged(scores, ids, m):
    # stable sort; cell_id breaks ties so the run is deterministic
    order = sorted(range(len(scores)), key=lambda i: (-scores[i], ids[i]))
    return set(order[:m])


def recall_at_k(df, s, y, share, rng):
    hits = expect = 0
    null = np.zeros(N_PERM)
    for _, g in df.groupby("block_id"):
        m = int(round(share * len(g)))
        pos = g[y].to_numpy()
        hits += sum(pos[i] for i in flagged(s[g.index].to_numpy(), g.cell_id.tolist(), m))
        expect += pos.sum() * m / len(g)
        null += np.array([pos[rng.permutation(len(g))[:m]].sum() for _ in range(N_PERM)])
    n_pos = int(df[y].sum())
    p = (1 + (null >= hits).sum()) / (N_PERM + 1)
    return dict(positives=n_pos, hits=int(hits), recall=hits / n_pos, random_expected_recall=expect / n_pos, perm_p=p)


def boyce(df, s, y, width=0.2):
    pct = s.groupby(df.block_id).rank(pct=True)
    mids = np.round(np.arange(width / 2, 1 - width / 2 + 1e-9, 0.05), 3)
    rows = []
    for c in mids:
        inwin = (pct >= c - width / 2) & (pct <= c + width / 2)
        P, E = df.loc[inwin, y].sum() / df[y].sum(), inwin.mean()
        rows.append(dict(mid=c, P=P, E=E, PE=P / E if E else np.nan))
    t = pd.DataFrame(rows).dropna()
    return spearmanr(t.mid, t.PE).statistic, t


def ranking_map(df, path):
    island = [xy(*p) for p in json.loads(ISLAND.read_text())["features"][0]["geometry"]["coordinates"][0]]
    grid = {f["properties"]["cell_id"]: f for f in json.loads((D / "male_grid_200m.geojson").read_text())["features"]}
    wards = json.loads((D / "male_wards_osm.geojson").read_text())["features"]
    cmap = plt.get_cmap("YlOrRd")
    fig, ax = plt.subplots(figsize=(9, 6.2))
    fig.patch.set_facecolor(SEA)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Polygon(island, closed=True, fc="#faf9f6", ec="none"))
    kept = df.set_index("cell_id")
    for cid, f in grid.items():
        pts = [xy(*q) for q in rings(f["geometry"])[0]]
        if cid in kept.index:
            ax.add_patch(Polygon(pts, closed=True, fc=cmap(kept.loc[cid, "rank_pct"]), ec="#9a9a9a", lw=0.4, zorder=2))
            if kept.loc[cid, "a"]:
                ax.add_patch(Polygon(pts, closed=True, fc="none", ec=INK, lw=1.6, zorder=4))
        else:
            ax.add_patch(Polygon(pts, closed=True, fc="#d9d9d9", ec="#9a9a9a", lw=0.4, zorder=2))
    for w in wards:
        for r in rings(w["geometry"]):
            ax.add_patch(Polygon([xy(*q) for q in r], closed=True, fc="none", ec="#3a3a3a", lw=0.8, ls="--", zorder=3))
    ax.add_patch(Polygon(island, closed=True, fc="none", ec=INK, lw=0.9, zorder=5))
    xs, ys = zip(*island)
    ax.set_xlim(min(xs) - 150, max(xs) + 150)
    ax.set_ylim(min(ys) - 150, max(ys) + 150)
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(0, 1))
    cb = fig.colorbar(sm, ax=ax, fraction=0.03, pad=0.01)
    cb.set_label("Rank percentile (1 = most like reported cells)", fontsize=8)
    ax.legend(handles=[Patch(fc="none", ec=INK, lw=1.6, label="Reported flooding (version a)"),
                       Patch(fc="#d9d9d9", ec="#9a9a9a", label="Not assessed (land fraction < 0.25)")],
              loc="upper left", bbox_to_anchor=(0, 0), fontsize=7.5, frameon=False, ncol=2)
    ax.set_title("Exploratory ranking of 200 m cells (logistic, all cells, version a)\n"
                 "Positive-only evidence: a ranking, not a flood probability; unknown is not dry", fontsize=10)
    ax.text(1, 0, "© OpenStreetMap contributors (ODbL); OneMap Maldives; FABDEM; Google Open Buildings", transform=ax.transAxes,
            ha="right", va="bottom", fontsize=6, color="#6a6a6a")
    fig.savefig(path.with_suffix(".png"), dpi=300, bbox_inches="tight", facecolor=SEA)
    fig.savefig(path.with_suffix(".pdf"), bbox_inches="tight", facecolor=SEA, metadata={"CreationDate": None})  # stable bytes across rebuilds
    plt.close(fig)


def main():
    df = load()
    rng = np.random.default_rng(SEED)
    (D / "mf60").mkdir(exist_ok=True)
    (D / "mf52").mkdir(exist_ok=True)
    rows, curves = [], []
    for y in VERSIONS:
        for model in MODELS:
            s = out_of_fold(df, MODELS[model], y)
            bi, t = boyce(df, s, y)
            curves.append(t.assign(version=y, model=model))
            for share in SHARES:
                rows.append(dict(version=y, model=model, share=share, **recall_at_k(df, s, y, share, rng), boyce=bi))
    ev = pd.DataFrame(rows)
    ev.to_csv(D / "mf60/evaluation.csv", index=False, float_format="%.4f")
    pd.concat(curves).to_csv(D / "mf60/boyce.csv", index=False, float_format="%.4f")

    coefs = []
    for y in VERSIONS:
        _, m = MODELS["logistic"](df, df, y)
        coefs.append(dict(version=y, **dict(zip(FEATURES, m[-1].coef_[0])), intercept=m[-1].intercept_[0]))
        if y == "a":
            df["score"] = m.decision_function(df[FEATURES])
            df["rank_pct"] = df.score.rank(pct=True)
    pd.DataFrame(coefs).to_csv(D / "mf52/coefficients.csv", index=False, float_format="%.4f")
    df.sort_values("score", ascending=False)[["cell_id", "ward", "block_id", "a", "b", "c", *FEATURES, "score", "rank_pct"]].to_csv(
        D / "mf52/cell_ranking.csv", index=False, float_format="%.4f")
    ranking_map(df, D / "mf52/ranking_map")
    print(ev[ev.share == 0.2].to_string(index=False))


if __name__ == "__main__":
    main()

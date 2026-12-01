"""MF-106: column-width figures for the paper. Run from the project root: python review/paper_figures.py

paper_map.png    evidence status of the 57 analysed cells and the RF071 cells (from derived/grid_evidence_map.geojson)
paper_power.png  power of the Part A test, read from the saved output of the notebook's power-simulation cell
"""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Polygon

sys.path.insert(0, "scripts")
from build_area_evidence_map import EXCEPTION, ISLAND, STATUS, rings, xy  # noqa: E402

OUT = Path("review")
plt.rcParams.update({"font.size": 7, "font.family": "serif"})


def evidence_map():
    cells = json.loads(Path("derived/grid_evidence_map.geojson").read_text())["features"]
    island = [xy(*p) for p in json.loads(ISLAND.read_text())["features"][0]["geometry"]["coordinates"][0]]
    wards = json.loads(Path("derived/male_wards_osm.geojson").read_text())["features"]
    fig, ax = plt.subplots(figsize=(3.2, 2.75))
    ax.set_aspect("equal")
    ax.axis("off")
    analysed = 0
    for f in cells:
        p = f["properties"]
        kept = p["kept_lf025"] == "yes" or p["cell_id"] == EXCEPTION
        analysed += kept
        pts = [xy(*q) for q in rings(f["geometry"])[0]]
        ax.add_patch(Polygon(pts, fc=STATUS[p["status"]][0] if kept else "#d9d9d9", ec="#8a8a8a", lw=0.3))
        if kept and p["stated_only_construction_confounded"] == "yes":
            ax.add_patch(Polygon(pts, fc="none", ec="#222222", lw=0, hatch="////"))
    assert analysed == 57, "analysed cell set changed"
    for w in wards:
        for r in rings(w["geometry"]):
            pts = [xy(*q) for q in r]
            ax.add_patch(Polygon(pts, fc="none", ec="#333333", lw=0.5, ls="--"))
        P = max(([xy(*q) for q in r] for r in rings(w["geometry"])), key=len)
        a = cx = cy = 0.0  # area centroid of the main ring
        for (x0, y0), (x1, y1) in zip(P, P[1:]):
            c = x0 * y1 - x1 * y0
            a, cx, cy = a + c, cx + (x0 + x1) * c, cy + (y0 + y1) * c
        name = next(w["properties"][k] for k in ("ward", "name:en", "name") if k in w["properties"])
        dx, dy = {"Machchangolhi": (-60, -170)}.get(name, (0, 0))  # keep the two central labels apart
        ax.text(cx / (3 * a) + dx, cy / (3 * a) + dy, name, ha="center", va="center", fontsize=6,
                bbox=dict(fc="white", ec="none", alpha=0.75, pad=0.8))
    ax.add_patch(Polygon(island, fc="none", ec="black", lw=0.7))
    ax.autoscale_view()
    handles = [Patch(fc=c, ec="#8a8a8a", label=l) for c, l in
               [(STATUS["reported_flooding"][0], "Flooding reported"), (STATUS["pumping_only"][0], "Pumping only"),
                (STATUS["designated"][0], "Listed as flood-prone"), (STATUS["unknown"][0], "Unknown (no report)"),
                ("#d9d9d9", "Not analysed (little land)")]]
    handles.append(Patch(fc="white", ec="#222222", hatch="////", label="Only report is RF071"))
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 0.02), ncol=2, frameon=False, fontsize=6.5)
    ax.text(1, 1, "© OpenStreetMap contributors; OneMap", transform=ax.transAxes, ha="right", fontsize=5, color="#555555")
    fig.savefig(OUT / "paper_map.png", dpi=400, bbox_inches="tight")
    plt.close(fig)


def power_table():
    nb = json.loads(Path("notebooks/flood_model_comparison.ipynb").read_text())
    cell = next(c for c in nb["cells"] if c["cell_type"] == "code" and "simulate_power(" in "".join(c["source"]))
    text = "\n".join("".join(o.get("data", {}).get("text/plain", "")) for o in cell["outputs"])
    ratios, rows, ranker = None, {}, None
    for tok in (line.split() for line in text.splitlines()):
        if not tok:
            continue
        if tok[0] == "odds_ratio_per_sd":
            ratios = [float(v) for v in tok[1:]]
        elif ratios and len(tok) >= len(ratios) + 1:
            if tok[0] in ("logistic", "oracle"):
                ranker, tok = tok[0], tok[1:]
            rows[ranker, int(tok[0])] = [float(v) for v in tok[1:]]
    assert len(rows) == 8 and rows["logistic", 11][4] == 0.86, "power output changed: update the paper text"
    return ratios, rows


def power_chart():
    ratios, rows = power_table()
    fig, ax = plt.subplots(figsize=(3.2, 1.9))
    for n, style, marker in ((6, ":", "o"), (11, "-", "s"), (16, "--", "^"), (30, "-.", "D")):
        ax.plot(ratios, rows["logistic", n], ls=style, marker=marker, ms=3, lw=1, color="black", label=f"{n} reported cells")
    ax.axhline(0.8, color="#999999", lw=0.6)
    ax.set_xscale("log")
    ax.set_xticks([1, 2, 5, 10, 20], ["1", "2", "5", "10", "20"])
    ax.set_xlabel("True odds ratio per SD of susceptibility")
    ax.set_ylabel("Power (p < 0.05)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=6)
    fig.savefig(OUT / "paper_power.png", dpi=400, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    evidence_map()
    power_chart()
    print("wrote review/paper_map.png and review/paper_power.png")

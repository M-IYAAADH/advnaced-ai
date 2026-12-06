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


def screenshots():
    """Crop the two result tables out of the notebook's PDF export (screenshots of the real output)."""
    import pymupdf

    pdf = pymupdf.open("notebooks/flood_model_comparison.pdf")
    last = "TabPFN (transformer)"  # last model row of both tables
    for name, first, header in (("paper_table_a.png", "Rank-sum", "perm_p"), ("paper_table_b.png", "Random ranking", "recall_at_5pct")):
        # the first page holding the table is the main result (later pages repeat models in other tables)
        page = next(p for p in pdf if first in p.get_text() and header in p.get_text() and last in p.get_text())
        f = page.search_for(first)[0]
        end = next(r for r in page.search_for(last) if r.y0 > f.y0)
        words = page.get_text("words")
        top = min(w[1] for w in words if w[4] == "hits" and f.y0 - 150 < w[1] < f.y0)  # table header row
        body = [w for w in words if top - 1 <= w[1] <= end.y1]
        clip = pymupdf.Rect(min(w[0] for w in body) - 6, top - 6, max(w[2] for w in body) + 6, end.y1 + 6)
        page.get_pixmap(dpi=300, clip=clip).save(OUT / name)


def results_chart():
    """Hits per model, from Tables 3 and 4 of the paper (the notebook outputs they were typed from)."""
    a = {"Rank-sum": 2, "Logistic": 4, "Road dens.": 1, "Rand. forest": 2, "Grad. boost": 5, "RBF SVM": 1, "k-NN": 2, "One-class": 2, "Neural net": 4, "TabPFN": 5}
    b = {"Climatology": (0, 0), "Persistence": (3, 3), "Rain rank": (10, 5), "Logistic (rain)": (12, 2), "Logistic (all)": (13, 5),
         "Rand. forest": (10, 3), "Grad. boost": (5, 2), "RBF SVM": (7, 0), "k-NN": (10, 0),
         "Neural net": (10, 2), "TabPFN": (12, 4)}
    fig, (x1, x2) = plt.subplots(2, 1, figsize=(3.2, 3.5), gridspec_kw={"height_ratios": [1, 1.05]})
    x1.bar(range(len(a)), a.values(), color="#555555", width=0.6)
    x1.axhline(1.8, color="#d95f02", lw=0.8, ls="--")
    x1.text(2, 2.05, "random 1.8", color="#d95f02", ha="center", fontsize=6)
    x1.set_xticks(range(len(a)), a.keys(), rotation=35, ha="right")
    x1.set_ylabel("Cells found (of 11)")
    x1.set_title("Part A: top 20% of held-out blocks", fontsize=7, loc="left")
    w = 0.38
    x2.bar([i - w / 2 for i in range(len(b))], [v[0] for v in b.values()], w, color="black", label="Same day")
    x2.bar([i + w / 2 for i in range(len(b))], [v[1] for v in b.values()], w, color="#9ecae1", ec="black", lw=0.4, label="Previous day")
    x2.axhline(1, color="#d95f02", lw=0.8, ls="--")
    x2.set_xticks(range(len(b)), b.keys(), rotation=35, ha="right")
    x2.set_ylabel("Days found (of 21)")
    x2.set_title("Part B: top 5% of test days (random: about 1)", fontsize=7, loc="left")
    x2.set_ylim(0, 17)  # room for the legend above the tallest bar (13)
    x2.legend(frameon=False, fontsize=6, loc="upper left", ncol=2)
    for ax in (x1, x2):
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(h_pad=0.6)
    fig.savefig(OUT / "paper_results.png", dpi=400)
    plt.close(fig)


if __name__ == "__main__":
    evidence_map()
    power_chart()
    results_chart()
    screenshots()
    print("wrote review/paper_{map,power,results,table_a,table_b}.png")

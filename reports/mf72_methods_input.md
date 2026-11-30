# MF-72: methods input (data, processing, reproducibility)

For Gaanith (M3), for the review's methods and data paragraphs. Every number below was checked against the repo files on 30 Nov 2026. The source of each number is given in brackets. Wording to keep: "reported", "unknown (no report)", never "dry".

## 1. Data sources and licences

| Data | Used for | Licence or terms (from `Male_Flood_Data_Starter_Pack/README.md` unless stated) |
|---|---|---|
| OneMap Malé island polygon | Island outline, land fraction, coast distance | Public download advertised; no explicit reuse licence found. Confirm before republishing. |
| OpenStreetMap roads (571 features) and wards (4, Overpass 23 Nov 2026) | Road matching, road density, ward reporting unit | © OpenStreetMap contributors, ODbL 1.0 |
| Google Open Buildings v3, confidence >= 0.75 | Building coverage per cell | CC BY 4.0 (chosen from the provider's dual options) |
| ESA WorldCover 2021, 10 m | Built-up, tree and water shares | CC BY 4.0; Zanaga et al. 2022, doi:10.5281/zenodo.7254221 |
| FABDEM V1-2, 30 m (Malé clip) | Relative elevation only (mean, minimum, 10th percentile) | CC BY-NC-SA 4.0; the clip carries the same terms |
| Flood reports: `male-flood-basis/` compilation (18 incidents) and v003 reviewed events (43) | Positive-only flood evidence | News and agency articles under publisher copyright. Cited and linked, and full texts are not stored (`source_register.csv`, 71 sources). |
| ERA5 reanalysis via Open-Meteo; NOAA GSOD Hulhulé | Exploratory daily rainfall analysis only | NOAA: keep provider attribution. The Open-Meteo/ERA5 terms are not recorded in the repo; record them before quoting this data. |
| Esri World Imagery, 60 cm, captured 31 Mar 2026 | Visual checks of two road features (MF-27) | Viewed only; no imagery is stored in the repo |

Attribution line for maps: "© OpenStreetMap contributors (ODbL). Boundary: OneMap Maldives. Grid and evidence: project derived data." This is the line used on `derived/area_evidence_map.png`.

## 2. Processing (short form)

1. **Evidence inventory.** Each place named in each incident becomes one row, giving 73 rows (`derived/road_flood_inventory.csv`). Every row cites its source file and row. Scope is kept as whole road, bounded section, landmark, ward or city. 63 rows are on Malé island proper; the others are elsewhere, offshore or have no coordinates.
2. **Analysis unit.** A 200 m square grid in UTM zone 43N (EPSG:32643), 75 cells (`derived/male_grid_200m.geojson`). 56 cells meet the proposed land-fraction rule (>= 0.25); 19 coastal or jetty cells fall below it (`grid_blocks.csv`).
3. **Evidence to cells.** Only landmark points and bounded road sections are placed in cells. Whole-road, ward and city mentions are listed but never spread to cells. Each cell gets one status: reported flooding (12 cells), pumping only (5), designated by the council (1) or unknown, meaning no report (57) (`grid_evidence.csv`).
4. **Cell attributes.** Each cell is sampled on a 5 m lattice and raster values are weighted by overlap area: FABDEM elevation (relative rank only), WorldCover shares, Google building coverage, road length and density on land only, and distance to the coast (`grid_attributes.csv`).
5. **Description.** Reported and unknown cells are compared descriptively in four versions: with pumping-only cells added, without the construction-confounded cells, and without the routine pump sites. No model was fitted (`reports/mf30_reported_vs_unknown.md`).

## 3. Reproducibility

- **One command:** `python scripts/rebuild_all.py` runs the 16 build scripts in order from the raw inputs. It takes about 40 s on a laptop.
- **Checks after each build:**
  - every record traces back to its source row;
  - every cell, event, incident and OSM id exists in its source table;
  - every report figure has a PNG of at least 300 dpi and a vector copy.
- **Verified on two systems.** Iyaadh rebuilt on macOS in a fresh clone (24 Nov 2026) and Aslan on Windows 11. All CSVs agree to within floating-point rounding (at most 5e-15). Map fonts differ (Gill Sans on macOS, DejaVu Sans elsewhere), and PDF and model-pickle metadata differ.
- **Environment:** pinned in `requirements.txt` (Python 3.12; numpy, pandas, scikit-learn, matplotlib, pyproj, Pillow).
- **QGIS project:** `qgis/male_area_evidence.qgz` opens in QGIS 3.34 with relative paths and project CRS EPSG:32643.
- **Inputs are never overwritten.** Derived files are kept separate from the raw data, and there are no absolute paths.

## 4. Limits to state in the methods

- **The evidence is positive-only and news-derived.** Unknown cells are not dry, and reports cluster at arterial roads and landmarks.
- **FABDEM is a 30 m global model, not a survey.** Its island median of about 5 m suggests bias, so use it as a relative rank only.
- **No drainage data.** No drainage network or pump-capacity data was available.
- **The ward boundaries come from OSM** and have not been checked against a Council map.

# Review: MF-21 (evidence on the grid) and MF-31 (area map and QGIS project)

Reviewer: Aslan (M2), 30 Nov 2026. These are M2 rows that Iyaadh built, and the team agreed that Aslan reviews and closes them. Scripts: `scripts/attach_evidence_to_grid.py` and `scripts/build_area_evidence_map.py`.

## MF-21: pass

Acceptance: each unit is reported, pumping-only, designated or unknown, with record scope kept, and whole-road and ward mentions are not spread to every unit as "flooded".

- **Rerun:** the outputs reproduce `grid_evidence.csv` and `grid_evidence_records.csv` byte for byte, and the self-checks pass.
- **Statuses:** all 75 cells have one: 12 reported flooding, 5 pumping only, 1 designated and 57 unknown.
- **Scope kept:**
  - Only landmark points (38 rows) and bounded sections (7 rows) get a cell.
  - The 14 whole-road, 4 ward and 5 city rows have no cell and give a reason.
  - 32 unknown cells list whole roads in `whole_roads_listed`, but their status stays unknown.
- **The one designated cell** (G334400_461600) comes from RF040, the bounded Majeedhee section. Its coordinate (E334561, N461651) sits at the Dhanburuh and Nikagas crossings. The whole-road designations RF035 and RF039 are not assigned to any cell.
- **Excluded landmarks:** Rasfannu (RF032, RF054) and the Swimming Track (RF070) have `in_study_area = yes_point_outside_onemap_polygon`. The `in_study_area == "yes"` filter drops them, which is consistent with the MF-16 exclusion.
- **Nits, not changed:**
  - `position_offshore` can never be "yes" after that filter, so the column is always "no".
  - The script opens JSON without `encoding=`. `rebuild_all.py` covers this by running with PYTHONUTF8.

## MF-31: pass after two fixes

Acceptance: a map and a .qgz file, with areas without reports labelled unknown, not dry.

- **PNG and PDF map:** the legend reads "Unknown (no report)", and the subtitle says "Unknown means no report, not dry. Not a flood-risk map." The categories match `grid_evidence.csv`.
- **QGIS project:** it had never been opened in QGIS. I opened it with PyQGIS 3.34.6 (installed on Aslan's machine). All 4 layers are valid, with relative paths: grid 75 cells, roads 571, wards 4, outline 1. The grid uses 4 categorised classes, including "Unknown (no report)". Two problems were found and fixed in `build_area_evidence_map.py`:
  1. **Layer order.** The grid was the first entry in the layer tree, so QGIS drew it on top. Its opaque fill hid the roads, wards and island outline. The tree is now reversed, so the grid is drawn underneath them.
  2. **Project CRS was empty.** QGIS 3.34 ignores a `projectCrs` that has only an `authid`. Tested with PyQGIS: it needs WKT plus `SpatialRefSys/ProjectionsEnabled = 1`. The script now writes the EPSG:32643 WKT from pyproj, and the project opens in UTM 43N.
- **After the fixes:** the project re-read in PyQGIS with CRS EPSG:32643 and all layers valid. The rendered map shows roads, wards and the outline over the status grid. The docstring and project title no longer say "not yet opened in QGIS".
- **Limitation, not changed:** the .qgz styles only the four status classes. The PNG's hatching for cells below the land-fraction rule and the RF071 outline are not reproduced in QGIS.

# Sprint board — Malé area flood susceptibility

This file is the task source for `sprint_board.html`. Edit it, commit and push. The board re-reads it every 15 seconds when served (`http://localhost:8080/sprint_board.html`), or use **Load sprint.md** if the page is opened from disk.

## How to update

- To move a task, change its **Status** cell to `To do`, `In progress`, `Review` or `Done`. Only change your own rows unless the team agrees.
- Move a task to `Review` when its acceptance check is met. Another member reviews it before it becomes `Done`.
- Keep the table headers exactly as they are, and one row per task. Don't use the `|` character inside a cell.
- New tasks need a unique ID, a Sprint ID from the Sprints table, an Owner of `M1`, `M2` or `M3`, and whole-number Points.
- **Depends on** and **Issues** take comma-separated IDs, or `None`. Issue IDs refer to `data_issues.md`.
- **Conditional** is `Yes` for tasks that only happen if an earlier decision approves them.
- Commit message suggestion: `MF-11: In progress` or `MF-11: Done`.

## Team

| Member ID | Name | Scrum role | Focus |
| --- | --- | --- | --- |
| M1 | Iyaadh | Product Owner · Developer | Analysis and modelling: evidence checks, segment attributes, exploratory analysis, modelling decision, evaluation |
| M2 | Aslan | Developer | Data and pipelines: road segmentation, evidence joins, spatial folds, reproducible builds, maps |
| M3 | Gaanith | Scrum Master · Developer | Research and writing: source verification, literature review, data dictionary, wording checks |

Roles are a proposal; agree them at Sprint 1 planning. Sprint 0 work is recorded under Iyaadh; reassign it if teammates contributed.

## Sprints

| Sprint ID | Name | Start | End | Type | Goal |
| --- | --- | --- | --- | --- | --- |
| S0 | Sprint 0 | 2026-11-03 | 2026-11-14 | Sprint | Audit the data and build a traceable road-flood inventory. |
| S1 | Sprint 1 | 2026-11-15 | 2026-11-28 | Sprint | Verify the road-flood evidence and confirm the assignment requirements. |
| S2 | Sprint 2 | 2026-11-29 | 2026-12-12 | Sprint | Build the area-unit table (inside the 4 wards) with evidence status and attributes. |
| S3 | Sprint 3 | 2026-12-13 | 2026-12-26 | Sprint | Describe how reported areas differ from unknown areas, with the bias stated. |
| S4 | Sprint 4 | 2026-12-27 | 2027-01-09 | Sprint | Holiday-light sprint: peer reviews, rainfall table and literature review outline. |
| S5 | Sprint 5 | 2027-01-10 | 2027-01-23 | Sprint | Decide whether a positive-only ranking model is defensible, and set up spatial folds. |
| S6 | Sprint 6 | 2027-01-24 | 2027-02-06 | Sprint | Evaluate the ranking model (if approved) and draft the review's main sections. |
| S7 | Sprint 7 | 2027-02-07 | 2027-02-20 | Sprint | Complete the full literature review draft, with verified results inputs. |
| S8 | Sprint 8 | 2027-02-21 | 2027-03-06 | Sprint | Review, polish, page check and group sign-off (internal deadline 6 Mar 2027). |
| BUF | Buffer | 2027-03-07 | 2027-05-29 | Buffer | Lecturer feedback and final submission by 29 May 2027 (deadline 12:00 am on 30 May, Maldives time). |

Dates are YYYY-MM-DD. Deadline (confirmed with the lecturer): 30 May 2027, 12:00 am Maldives time, for the whole project. Plan to submit by 29 May 2027.

## Tasks

| ID | Sprint | Owner | Points | Status | Task | Depends on | Issues | Conditional | Acceptance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MF-01 | S0 | M1 | 3 | Done | Catalogue the Malé starter data pack | None | None | No | Boundary, OSM, buildings, rasters, rainfall and tide data catalogued with licences and QA notes. |
| MF-02 | S0 | M1 | 3 | Done | Collect news-derived road-flood evidence | None | None | No | male-flood-basis/ compilation: 18 incidents, 32 places, source URLs. |
| MF-03 | S0 | M1 | 5 | Done | Build traceable road-flood inventory | MF-02 | None | No | derived/road_flood_inventory.csv: 73 records, each citing source file and row. |
| MF-04 | S0 | M1 | 5 | Done | Match records to OSM roads and draw evidence map | MF-03 | F1, F2, F6 | No | road_match_review.csv, matched segments GeoJSON and evidence map; Dhivehi aliases documented. |
| MF-05 | S0 | M1 | 3 | Done | Write data review and issue log | MF-04 | None | No | data_review.md and data_issues.md (43 issues with status). |
| MF-06 | S0 | M1 | 1 | Done | Record scope rules and publish repository | None | None | No | agent.md and CLAUDE.md updated; project pushed to GitHub. |
| MF-10 | S1 | M1 | 1 | Review | Confirm requirements with the lecturer | None | I1, I2, I3 | No | Submission time, page rules (do references count?) and whether the recipe-brief components apply are recorded in agent.md §3. |
| MF-11 | S1 | M3 | 5 | To do | Verify the 17 road records against source articles | None | A1, D3 | No | Each road record gets a quoted phrase and any section or junction detail; confidence raised only where the article confirms it. |
| MF-12 | S1 | M1 | 3 | Review | Verify the top 4 landmarks and settle duplicates | None | A1, B2, E1, E2 | No | IGMH, West Park, Villimalé Ferry Terminal, STO checked; pump wording (E1) and Rasfannu (E2) resolved; West Park/STO merge decided. |
| MF-13 | S1 | M3 | 2 | To do | Read the JICA 2021 survey report | None | A5 | No | Notes on flood photos, drainage and elevation findings, with page numbers. |
| MF-14 | S1 | M2 | 2 | Done | Resolve the Rahdhebai Magu match | None | C1, C2, D1 | No | Match confirmed or rejected using the source article and imagery; match review updated. |
| MF-15 | S1 | M2 | 2 | Done | Review 8 unnamed OSM segments beside matched roads | None | F3 | No | Each segment marked as part of the named road or not, with the reason. |
| MF-16 | S1 | M2 | 2 | Done | Check landmark positions on imagery | None | E6 | No | Approximate and off-polygon points confirmed or moved, with the change logged. |
| MF-17 | S1 | M1 | 3 | Review | Draft agency data requests | None | H1, H2, H3, H4 | No | Drafts to Council/NDMA, MNDF, MWSC and MMS approved by the group. Nothing is sent without approval. |
| MF-18 | S1 | M2 | 2 | Done | Pin the Python environment and rerun steps | None | None | No | requirements.txt plus README steps; a teammate rebuilds derived/ from scratch. |
| MF-46 | S1 | M1 | 3 | Review | Organise data into male_flood_ai_data and reconcile the new flood inventory CSV | None | A1, G1, G5 | No | All files mapped and checksum-verified; 30 imported records reconciled, none promoted to labels; DATA_STATUS_REPORT written; archive verified. |
| MF-47 | S1 | M1 | 5 | Review | Exploratory daily reported-flood analysis and dashboard (supporting work, not the main question) | None | G1, G4, G5, G6 | No | reports/daily_exploration.md and reports/extended_analysis.md with fold results, time-alignment sensitivity and a dashboard; zero means no report, not dry. Uses v001 labels and needs a rerun on v003. |
| MF-48 | S1 | M1 | 2 | Review | Malé ward boundary map from OSM | None | None | No | derived/male_wards_osm.geojson (4 wards) and male_wards_map.png/pdf rebuilt by scripts/build_ward_map.py; OSM credit shown. Ward lines not yet checked against a Council map. |
| MF-49 | S1 | M1 | 2 | Review | Combined repo and data-folder review; switch recorded scope from roads to areas | MF-46, MF-48 | A1, A4, A5 | No | reports/combined_folder_review.md and ward evidence CSVs (scripts/summarise_ward_evidence.py); CLAUDE.md, agent.md, sprint.md and data_issues.md updated for the area scope. |
| MF-19 | S1 | M3 | 3 | Review | Literature search: 20+ candidate journal articles | None | None | No | Shortlist covering urban/road flood susceptibility, positive-only learning and spatial validation, with full references. |
| MF-20 | S2 | M1 | 5 | Review | Build the 200 m analysis grid inside the OSM wards | MF-48 | None | No | derived/male_grid_200m.geojson from scripts/build_analysis_grid.py: 75 cells in EPSG:32643 with stable IDs, land fraction, majority ward and ward share; cells' land equals the island area (self-check). Rasters are in degrees, so MF-22 weights them by overlap. |
| MF-21 | S2 | M2 | 3 | Done | Attach evidence to area units at the right scope | MF-20, MF-11, MF-12, MF-14 | B1, B4, D3, F6 | No | Each unit is reported, pumping-only, designated or unknown, with record scope kept. Whole-road and ward mentions are not spread to every unit as 'flooded'. |
| MF-22 | S2 | M1 | 5 | Review | Compute area-unit attributes | MF-20 | None | No | FABDEM elevation, WorldCover, building coverage (one source only), coast distance and road density per unit. |
| MF-23 | S2 | M1 | 1 | To do | Send approved data requests and log responses | MF-17 | G1 | No | Sent date and contact recorded in a response log. |
| MF-24 | S2 | M3 | 2 | To do | Data dictionary for the area-unit table | MF-21, MF-22 | None | No | Every column has units, source, licence and a known-limitations note. |
| MF-25 | S2 | M3 | 5 | To do | Reading matrix: appraise the first 8 articles | MF-19 | None | No | Task, data, resolution, labels, validation and limitations recorded for each article. |
| MF-26 | S2 | M1 | 2 | Review | Define spatial blocks and grouping rules | MF-20 | G3 | No | Blocks of neighbouring area units chosen (wards or groups of tiles); records at one landmark kept in one block. |
| MF-27 | S2 | M2 | 1 | Done | Imagery check: Rah Dhebai Magu match and OSM segment 1528883097 | MF-14, MF-15 | C1, F3 | No | Both checked on imagery; checked_on_imagery set in road_match_review.csv and unnamed_segment_review.csv. Follow-up from the MF-14/MF-15 review. |
| MF-30 | S3 | M1 | 5 | Review | Compare reported vs unknown areas | MF-21, MF-22 | G2 | No | Tables and plots by ward and by area unit, with and without pump-site records; written as descriptive, not causal. |
| MF-31 | S3 | M2 | 3 | Done | Area evidence map and QGIS project | MF-21 | None | No | Map and .qgz file; areas without reports labelled unknown, not dry. |
| MF-32 | S3 | M2 | 3 | Done | One-command rebuild from raw to derived | MF-21 | None | No | A single script rebuilds all outputs and checks every record still traces to its source row. |
| MF-33 | S3 | M3 | 5 | To do | Reading matrix: appraise the remaining articles | MF-25 | None | No | At least 15 journal articles fully appraised. |
| MF-34 | S3 | M3 | 1 | To do | Wording check on exploratory outputs | MF-30 | G1, G4 | No | Says 'reported', treats unknown as unknown, and states no rainfall thresholds. |
| MF-40 | S4 | M3 | 2 | Review | Set up the review in the coursework IJCAI template | None | I4 | No | The coursework .doc template opens with the title, authors and section skeleton in place. |
| MF-41 | S4 | M3 | 3 | In progress | Literature review outline by theme | MF-33 | None | No | Themes, article-to-section mapping and a page budget. |
| MF-42 | S4 | M2 | 2 | Done | Peer-review Iyaadh's attribute and exploratory code | MF-30 | None | No | Findings logged and resolved. |
| MF-43 | S4 | M1 | 2 | To do | Peer-review Aslan's area units and evidence join | MF-21, MF-32 | None | No | Findings logged and resolved. |
| MF-44 | S4 | M1 | 2 | Review | Descriptive rainfall table for reported incidents | None | C3, D6, G4 | No | Units, accumulation periods and contradictions kept; no threshold claims. |
| MF-45 | S4 | M2 | 3 | To do | Follow up agency requests and load any data received | MF-23 | H1, H2, H3, H4 | No | Response log updated; received data stored raw with provenance. |
| MF-50 | S5 | M1 | 2 | Done | Decision record: descriptive only, or ranking model | MF-30, MF-45 | G1, G2, G3 | No | The group agrees, using the verified evidence and agency responses. No flooded/dry classifier without observed-dry data. |
| MF-51 | S5 | M2 | 3 | Review | Implement spatial folds | MF-26, MF-50 | B2, B3, G3 | No | Block-based folds over area units; near-duplicate places merged before splitting. |
| MF-52 | S5 | M1 | 5 | Review | Prototype positive-only ranking model | MF-50, MF-51 | G1 | Yes | Only if MF-50 approves it. Positive-unlabelled or presence-background model, presented as a ranking, not a probability. |
| MF-53 | S5 | M3 | 5 | To do | Draft review sections: background and methods | MF-41 | None | No | Drafted from the reading matrix, with citations. |
| MF-54 | S5 | M2 | 2 | Review | Leakage checks | MF-51 | None | No | All preprocessing is fitted inside training folds; a test confirms it. |
| MF-60 | S6 | M1 | 5 | Review | Evaluate ranking: recall@k and Boyce index | MF-52 | G2, G3 | Yes | Results with and without pump-site records; no accuracy scored against unknown areas. |
| MF-61 | S6 | M2 | 2 | To do | Peer-review model and evaluation | MF-60 | None | Yes | Folds, leakage and metrics checked; findings resolved. |
| MF-62 | S6 | M3 | 5 | To do | Draft review sections: labels, validation, research gap | MF-53 | None | No | Drafted with citations, and linked to this project's evidence limits. |
| MF-63 | S6 | M2 | 3 | Done | Report-ready figures pipeline | MF-31 | None | No | Map, exploratory and evaluation figures exported at print resolution by script. |
| MF-70 | S7 | M3 | 5 | In progress | Complete the full review draft in IJCAI format | MF-62, MF-40 | None | No | Six pages excluding references, with at least 15 journal articles cited. |
| MF-71 | S7 | M1 | 3 | To do | Results and limitations input | MF-30 | None | No | Verified numbers, figures and limitations handed to Gaanith. |
| MF-72 | S7 | M2 | 3 | Done | Methods input: data, processing, reproducibility | MF-32 | None | No | Short verified notes on sources, licences and the build pipeline. |
| MF-73 | S7 | M1 | 2 | To do | Check every number in the draft | MF-70 | None | No | Each figure in the text traced to a derived output or a cited source. |
| MF-80 | S8 | M3 | 3 | To do | Citation, reference and page-count check | MF-70 | I1 | No | References complete; body is six pages or fewer, excluding references. |
| MF-81 | S8 | M1 | 2 | To do | Group review of the full draft | MF-73 | None | No | All three members have commented and every comment is resolved. |
| MF-82 | S8 | M2 | 2 | Done | Final repository tidy | MF-32 | None | No | README, run steps, licences and attribution are complete; data_issues.md statuses are current. |
| MF-83 | S8 | M1 | 1 | To do | Group sign-off (internal deadline 6 Mar 2027) | MF-80, MF-81, MF-82 | None | No | All three members approve the submission package. |
| MF-84 | S5 | M1 | 5 | Review | Jupyter notebook comparing models on the area ranking (lecturer requirement, 30 Nov 2026) | MF-51, MF-52, MF-54, MF-60 | G1, G2, G3 | No | notebooks/flood_model_comparison.ipynb (Part A) runs top to bottom with saved outputs; 8 models plus a random baseline compared by leave-one-block-out recall@k with permutation p-values, training-vs-held-out gap, covariate stability and maps; conclusions match the outputs and never claim flooded/dry accuracy. |
| MF-85 | S2 | M1 | 2 | Review | Search for missing data: flood/dry records, ground elevation, drainage and pumps, hourly rainfall | MF-84 | G1, H1, H2, H3, H4 | No | research/data_search_2026-11-30.md ranks sources per gap with verified vs claimed status, access routes and fields to request; nothing sent to any agency. |
| MF-86 | S2 | M2 | 3 | To do | Digitise pump stations and drain lines from JICA Fig 3-2.5 (2018 Ministry layout) | MF-85 | E1, H3 | No | Georeferenced against OSM roads; pump points and drain lines saved as GeoJSON with source, date and positional-uncertainty note; labelled approximate. |
| MF-87 | S3 | M1 | 5 | Review | Part B (when): daily reported-flood model comparison with forward-in-time folds | MF-84 | G1, G4, G5, G6 | No | scripts/daily_flood_models.py and Part B of notebooks/flood_model_comparison.ipynb: v003 accepted rain days 2023-2026, ERA5 features, yearly forward folds with embargo, same-day and next-day kept separate, recall@5% with permutation p and average precision; conclusions match outputs; label 0 stated as no report, not dry. |
| MF-88 | S3 | M1 | 3 | Review | Rewrite the review for the two-part question: introduction, Experimentation (Parts A and B) and conclusions | MF-87, MF-70 | None | No | Draft states the where-and-when question, reports both experiments from the notebook outputs, stays within six pages excluding references. |
| MF-89 | S5 | M2 | 5 | Review | Experimental notebook: further area model families and a daily rainfall-report model (30 Nov 2026) | MF-50, MF-84 | G1, G3, G4, G5 | No | notebooks/experimental_models.ipynb runs top to bottom with saved outputs; area models not in MF-84 compared by the MF-60 leave-one-block-out recall@k; daily models compared chronologically against a rainfall-threshold baseline; labelled exploratory, no flooded/dry or forecast claims. |
| MF-90 | S5 | M2 | 1 | Review | Compare the main and experimental model notebooks (30 Nov 2026) | MF-84, MF-87, MF-89 | G1, G3, G4 | No | notebook_comparison/notebook_comparison_2026-11-30.md compares both notebooks part by part from re-run outputs, states which to submit, notes reproducibility differences and makes no flooded/dry or forecast claims. |
| MF-91 | S6 | M1 | 1 | To do | Ask the lecturer the eight questions in reports/marking_review_2026-11-30.md section 8 | MF-88 | None | No | Written answers stored in the repo, especially whether the experiment counts inside the six pages. |
| MF-92 | S6 | M1 | 1 | Review | Notebook quick fixes from the marking review | MF-87 | G5 | No | Overall conclusion says same-day explains and next-day is weak; event-dating source (article text, no weather rule) stated in Part C caveats. |
| MF-93 | S6 | M1 | 2 | Review | Target-group background model for Part A (post hoc) | MF-84, MF-89 | G2 | No | scripts/robustness.py target_group_logistic; background weighted by road density; scaler-in-fold assert; reported in notebook C2 with ward folds and all versions. |
| MF-94 | S6 | M2 | 2 | Review | Area of applicability for Part A held-out blocks | MF-84 | None | No | Dissimilarity index and threshold per held-out block (notebook C2); share of held-out and reported cells inside stated. |
| MF-95 | S6 | M1 | 2 | Review | Climatology and persistence baselines for Part B | MF-87 | G5 | No | Both baselines use only day D-1 information; scored with the same folds and alert share (notebook C4). |
| MF-96 | S6 | M2 | 2 | Review | Hulhule gauge rain against ERA5 for Part B | MF-87 | G6 | No | SYNOP 6 h blocks summed 05:00-05:00 local, ERA5 over the same window, complete days only, 24 h group not used (TA002-03); notebook C6. |
| MF-97 | S6 | M1 | 1 | Review | Event-level (storm) scoring for Part B | MF-87 | G4 | No | Storm caught if any reported day is flagged; storms and days both reported (notebook C4). |
| MF-98 | S6 | M1 | 3 | Review | Power simulation for the Part A test | MF-84 | G1 | No | Planted surface with real reporting bias, 200 runs per setting, logistic and oracle power by effect size and report count; type I error near 0.05 (notebook C3). |
| MF-99 | S6 | M1 | 3 | Review | Holm correction, exact p, bootstrap intervals, precision and sensitivity | MF-84, MF-87 | None | No | Holm over Part A and Part B tests; exact hypergeometric p agrees with permutation p; storm/block bootstrap intervals; alert share and embargo sensitivity (notebook C1, C2, C4, C5). |
| MF-100 | S7 | M3 | 2 | To do | Error analysis and comparison with published results in the paper | MF-99 | None | No | Missed-day table with likely causes; Part A set against Seleem 2022 out-of-area and Ploton 2020. |
| MF-101 | S7 | M3 | 5 | To do | Read the 16 abstract-only sources in full; verify or drop Tehrany 2014 | MF-70 | None | No | research/lit_review_verification.md updated; every claim checked against full text. |
| MF-102 | S7 | M3 | 3 | To do | Reproducible literature search (Scopus or Web of Science) with PRISMA-style flow | MF-70 | None | No | Logged query strings and dates; flow figure; section 1 method text matches. |
| MF-103 | S7 | M3 | 3 | In progress | Add 6-10 journal articles for Part B | MF-101 | None | No | Rainfall thresholds and early warning, temporal validation, reanalysis bias, media-derived event inventories; claims verified. |
| MF-104 | S7 | M1 | 5 | To do | Validation-practice audit of 30-40 ML flood-susceptibility papers | MF-102 | None | No | Coded split type, negative construction, metric and flood-point count; one table or figure. |
| MF-105 | S7 | M2 | 2 | In progress | Notebook polish and reproducibility | MF-99 | None | No | Versions printed, axes labelled, scipy pinned, scripts/check_leakage.py passes (done); fresh-clone one-command run and Colab decision still to do. |
| MF-106 | S7 | M1 | 8 | In progress | Write the full paper for the two-part question (extends MF-88) | MF-91, MF-99, MF-103 | None | No | Page budget from MF-91; results from saved notebook outputs; names, high-resolution Figure 2, code appendix and AI declaration included. |
| MF-107 | S8 | M2 | 2 | To do | Blind mock marking against the constructed rubric (March and April) | MF-106 | None | No | Every criterion scored by a non-author; items below 85 fixed or justified. |
| MF-108 | S2 | M1 | 2 | Review | Correct version c wording, add the RF071 shared-record check and rename the rain baseline | MF-87, MF-99 | E5, F5 | No | Notebooks state that version c relabels the RF071 cells as background; notebook C2b reports shared-record and dropped-cell results; rain baseline renamed with unchanged scores; check_leakage.py covers it; notebook reruns with 0 errors. |
| MF-109 | S2 | M1 | 2 | Review | Shorten the paper to 6 pages (7 at most) before references and cut extra references | MF-106 | None | No | Body is 6 to 7 pages in the rendered file; 33 references, 31 journal articles, all cited; project results unchanged; check in Word still to do (MF-80). |
| MF-110 | S3 | M1 | 3 | Review | Add advanced AI models (neural network, then TabPFN transformer) to the Part A and Part B comparisons | MF-84, MF-87 | None | No | MLP and TabPFN v2 in both parts with the same folds, metrics and fixed hyperparameters; notebook reruns with 0 errors with and without TabPFN installed (scores cached in derived/tabpfn_scores.json); paper updated (abstract and introduction framed on advanced AI, results, Figures 2, 4 and 5, Hollmann 2025), 6 pages with references in LibreOffice. |
| MF-111 | S3 | M1 | 2 | Review | Synthetic test datasets for the missing data (dry labels, depth, reporting, pump sites, hourly gauge rain, tide) | MF-84, MF-87 | None | No | scripts/make_synthetic_test_data.py writes synthetic/ with self-checks; every file and column marked SYNTHETIC; README states what is real (cells, ERA5, 2024 UHSLC harmonics) and what is assumed; never used as Malé results. Agency-format copies in synthetic/agency_format/ follow requests/data_request_fields.md, which all five letters now attach (letters need re-approval). |
| MF-112 | S7 | M1 | 1 | Review | Shorten the written text in the model-comparison notebook | MF-105, MF-110 | None | No | Markdown cut from about 4,700 to 1,700 words; code and saved outputs unchanged; every number kept matches the outputs; submission copy, PDF and zip updated. |

## Backlog

Not yet in a sprint. The lecturer confirmed on 14 Nov 2026 (MF-10) that the older recipe brief's components don't apply. The former PB-01 to PB-04 (Colab notebook, recorded demo, 1,000–1,200-word report and model comparison) were removed; the report is replaced by the six-page review (MF-70).

| ID | Owner | Item | Pending confirmation | Note |
| --- | --- | --- | --- | --- |
| PB-05 | M2 | Integrate observed-dry or complete-coverage data from agencies | No | Only if agencies supply it (MF-45). This would unlock a supervised classifier. |
| PB-06 | M1 | Rainfall-response analysis with MMS hourly gauges | No | Only if MMS supplies hourly data (H4). Out of the current scope. |
| PB-07 | M3 | Verify the unsourced map-page claims (40–45 mm, pump capacity, GSOD completeness) | No | Issues A2, A3, A4. Low priority unless the review cites them. |

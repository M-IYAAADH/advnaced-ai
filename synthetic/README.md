# SYNTHETIC test data: not observations

Everything in this folder except the `reported_dewatering` pump rows is **made up** by
`scripts/make_synthetic_test_data.py`. It exists so the Part A and Part B code can be tested against a
known answer. Do not quote any number from here as a Malé result, and do not train a model on it and report the
score as flood skill. Any use in the paper must say "synthetic" in the same sentence.

## What it fills in

| Missing in real data | Synthetic stand-in | File |
| --- | --- | --- |
| Observed-dry locations (we only have positives) | `flooded_true` = 0 or 1 for every kept cell on every wet day | `cell_day_labels_SYNTHETIC.csv` |
| Flood depth and duration | `depth_cm`, `duration_h` for flooded cell-days | same |
| Reporting process | `reported`: flooded cells reported with a chance that rises with road density | same |
| Drainage and pump locations | 3 hypothetical positions for the real Boduthakurufaanu Magu pump stations, 4 suggested sites | `pump_sites_suggested.geojson` |
| Complete daily flood labels for Part B | `cells_flooded`, `any_reported` per local day | `city_day_SYNTHETIC.csv` |
| Hourly rain measured on Malé | `rain_mm_1h_gauge`, a pretend tipping-bucket gauge (0.2 mm), next to the real ERA5 hour | `rain_hourly_gauge_SYNTHETIC.csv` |
| Sea level for 2020-2026 on a stated reference | `sea_level_m_above_2024_mean`, split into harmonic tide and residual | `tide_hourly_SYNTHETIC.csv` |
| The true susceptibility surface | `truth_logit_static` per cell | `cell_truth_SYNTHETIC.csv` |

The cells, FABDEM p10, building coverage, road density and coast distance are the **real** derived grid
attributes. The flood labels are driven by the synthetic gauge and synthetic tide below, which are themselves built
from real ERA5 rain and the real 2024 tide record. The flood response is invented.

## How the truth is planted

```
logit P(flood) = a - 1.2 z(FABDEM p10) + 0.6 z(building cover)
                 + 0.03 (gauge day total - 45 mm) + 0.06 (wettest 3 h - 25 mm)
                 + 4.0 exp(-coast distance / 100 m) (day's high water - 0.34 m)
                 - 1.5 [within 250 m of a working BM pump]
```

`a` gives an 8% chance for an average cell on a 45 mm day with a 25 mm peak 3 h and a median high water. The tide
term stands for drain outfalls backing up at high water, so it is strongest at the shoreline and falls by about two
thirds every 100 m inland. High water also lengthens ponding (`duration_h`) at coastal cells. Wave overtopping
(coastal flooding) is **not** simulated. Wet days are gauge days with at least 10 mm; each label row carries its
drivers (`rain_mm_24h_gauge`, `rain_mm_max3h_gauge`, `high_water_m`) and the real `rain_mm_24h_era5` for comparison.

Check printed by the script: coastal cells flood on 5.9% of the lowest-quarter high-water days and 13.6% of the
highest-quarter ones; any cell floods on 2.4% of days with a peak 3 h under 15 mm and 62% at 40 mm or more. The BM pumps count only from 15 Aug 2026, the contractor's
stated commissioning target (not confirmed). All weights are in `PARAMS` at the top of the script.

## Hourly rain

Built from real ERA5 hours (local time, complete days). Each day's total is multiplied by a lognormal error
(sd 0.35); days with at least 30 mm in ERA5 are also scaled by 1.3, because reanalysis smooths convective peaks.
No day exceeds 180 mm, about the 100-year daily rain at Hulhulé (Maldives NAPA 2007). The total is spread over the
hours using ERA5's own timing raised to the power 1.5, so rain arrives in shorter, sharper bursts; no hour exceeds
90 mm. Values are rounded to 0.2 mm tips.

The settings were tuned against the **real** Hulhulé SYNOP gauge (6 h blocks, 2020 to Aug 2025):

| | Real Hulhulé gauge | Synthetic gauge | ERA5 |
| --- | --- | --- | --- |
| Day total, 90th / 99th / 99.9th percentile (mm) | 19 / 72 / 143 | 18 / 75 / 130 | 15 / 39 / 61 |
| Wettest day (mm) | 158 | 180 | 86 |
| 6 h block, 99th / 99.9th percentile (mm) | 30 / 73 | 24 / 53 | |
| Wettest 6 h block (mm) | 93 | 151 | |

The body of the distribution matches; the synthetic gauge's single wettest 6 h block is heavier than anything the
real gauge recorded in 5.6 years, but within a 100-year storm. Hulhulé is an island next to Malé, not Malé itself.

## Tide

Ten constituents (M2, S2, N2, K2, K1, O1, P1, Q1, Sa, Ssa) are fitted by least squares to the **real** 2024 UHSLC
Malé record (station 1082, UTC). The fit explains 95% of the 2024 variance, with M2 0.23 m, S2 0.14 m and K1 0.13 m.
The fitted tide is predicted for 2020-2026, and AR(1) noise is added with the 2024 residual's persistence (0.96 per
hour) and spread. Heights are metres above the **2024 mean**, not mean sea level on a surveyed datum, and are **not**
on the FABDEM height reference. The tidal part is a real prediction. The residual (surges and swell set-up) is
random, so no particular high-water day in this file happened.

## Pump sites

- **BM_north (P01-P03):** three stations are being built on the redeveloped north side of Boduthakurufaanu Magu
  (reported by MTCC and the President's Office, 2025-2026). Their positions are not published. The script puts them
  at the lowest-lying points along the north-side road, at least 400 m apart. These are guesses.
- **suggested (P04-P07):** the highest planted-susceptibility cells at least 300 m from the BM sites. P04 and P05 fall
  in cells where real dewatering was reported, which is a weak check that low ground plus dense buildings points to
  the right places. It is not validation.
- **reported_dewatering (P08-P15):** real cells with a news-reported pumping or dewatering record
  (`derived/grid_evidence.csv`). These show where pumps were used, not where they are installed.

## Analogue places: what they support

Searched 6 Dec 2026. Only the sources marked *used* changed a number; the rest support the **form** of the model, not
its weights. Nothing here was read in full; check before citing.

| Place | Why it is like Malé | What it supports | Source |
| --- | --- | --- | --- |
| Hulhulé (next door) | Same atoll, real gauge | *Used:* 180 mm day cap (about 100-year); 160 mm is about a 17-year day | Maldives NAPA 2007, 1975-2005 record |
| Malé | Same island | 100-year 24 h rain 216.9 mm; flood risk driven by intensity and clustering more than by annual totals. Supports the peak 3 h term | IDF preprint, Research Square rs-10674253 (not peer reviewed; only the abstract was seen) |
| Hulhumalé | Reclaimed, about 1.8-2 m, Malé's neighbour | Low reclaimed land floods because runoff arrives faster than it drains. Supports the low-ground term | Government stormwater masterplan terms of reference (finance.gov.mv); "Land raising as a solution to sea-level rise" (J. Flood Risk Management 2020; authors not checked) |
| Majuro (Delap-Uliga-Djarrit) | Dense urban atoll | Waves dominate big floods, but rain and high tide matter, and non-typhoon events dominate at low return periods. Supports rain plus tide, and wave overtopping as a separate process | TU Delft thesis 2020; Ford et al. 2018, Natural Hazards |
| Funafuti (Fongafale) | Low atoll islet | King tides flood roads and raise groundwater into low ground. Supports longer ponding at high water | Auckland thesis (Bhula); CSIRO Pacific tide-gauge study |
| South Tarawa (Betio) | Dense atoll town | Mostly coastal and king-tide flooding; weak analogue for rain flooding | Frontiers in Built Environment 2021 |
| Norfolk, Charleston (not atolls) | Tidal drain outfalls | High tide fills outfalls and backs water up through street drains. Supports the coastal tide term | Shen et al. (arXiv 2108.12013); NOAA stormwater-floods guidance |

**Still pure assumption, as no source gave a number:** the tide weight (4.0 per m), its 100 m inland decay, the pump
effect (-1.5) and radius (250 m), the reporting rate (15%), the depth and duration formulas, and the 90 mm hourly
cap. Also not found: the Boduthakurufaanu Magu pump positions and capacities, and Malé's drainage design return period.

## Agency-format copies (`agency_format/`)

The same synthetic data, reshaped to the field list we send agencies (`requests/data_request_fields.md`), so real
files can replace these by changing the path. Every row keeps `SYNTHETIC=yes` and every ID starts with `SYN-`.

| File | Stands in for | Notes |
| --- | --- | --- |
| `council_flood_observations_SYNTHETIC.csv` | Council, NDMA or MNDF flood records | Public complaints (flooded only, the biased `reported` rows) plus inspection patrols on 25% of cells on any day with flooding, which also record `not_flooded`. Depth to 5 cm, pumping on 30% of flooded rows. `grid_cell_id_added` is ours, not an agency field |
| `mms_rain_gauge_hourly_SYNTHETIC.csv` | MMS hourly gauge | Period-end time stamps, about 1% missing in 6 h outages (`qc_flag` 9) |
| `tide_gauge_hourly_SYNTHETIC.csv` | Tide gauge | Millimetres above the 2024 mean, same outage pattern |
| `mwsc_drainage_assets_SYNTHETIC.geojson` | MWSC or Ministry drainage GIS | The 3 guessed Boduthakurufaanu Magu stations and 4 suggested sites; capacity and levels left empty because nothing is known |

## Tests it allows

1. Recovery: train on `reported` only, score against `flooded_true`. Shows how much the positive-only, biased
   reports cost compared with full labels.
2. Bias: does the bias-only model (road density) beat the real features on `reported` but lose on `flooded_true`?
3. Part B: run the forward-in-time folds on `city_day_SYNTHETIC.csv` with `any_reported` and with `cells_flooded > 0`.
4. Pumps: before and after 15 Aug 2026 for cells near the BM sites.
5. Intensity: does the peak 3 h feature beat the day total? It should, since both are planted.
6. Tide: does a model recover the tide effect, and only at coastal cells? Fed ERA5 instead of the gauge (as the
   real pipeline is), how much skill is lost? That gap estimates what a real Malé gauge would be worth.

Regenerate: `.venv/bin/python scripts/make_synthetic_test_data.py` (seed 42, deterministic).

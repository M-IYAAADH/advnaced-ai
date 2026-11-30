# Data search: flood records, ground elevation, drainage, hourly rainfall (30 Nov 2026)

Four research agents searched the web on 30 Nov 2026, after the model comparison (MF-84) showed that the open data cannot rank flood-prone cells better than chance. The lead session then read the JICA and CLARE texts. Nothing was sent to any agency, and no form was submitted. **VERIFIED** means the dataset, or a page describing exactly that dataset, was seen. **CLAIMED** means it is known only from a search result, a news article or a citation.

Saved in this repo:
- `research/sources/clare_2026_flooding_risks_male.pdf`: Shamin, Shiraz and Rasheed (July 2026), *Flooding Risks in Malé, from the Past to Present*, CLARE/MNU working paper, CC BY. Source: https://clareprogramme.org/output/flooding-risks-in-male-from-the-past-to-present/
- `research/sources/jica_2022_fig3-2-5_male_stormwater_layout.png`: page 65 (printed page 53) of the JICA report already held at `male_flood_ai_data/01_raw/flood_evidence/official_records/jica_12368783_climate_disaster_survey_male_2022.pdf`. The figure is credited "Source: MCC". Its title block reads Ministry of Housing and Infrastructure, *Malé Storm Water Management System*, dated 3 Jan 2018.

## Headline
**No public, analysis-ready dataset exists for any of the four gaps.** Each needs an agency request. One item can be digitised now, and two open products can be tested now.

## 1. Flood and dry location records

| Rank | Source | Status | Spatial detail | Dry or no-flood records | Route |
|---|---|---|---|---|---|
| 1 | NDMA flood incident case registries for Malé, 2016-2024 (2023-24 the most complete; earlier logs "missing or poorly maintained") | VERIFIED as cited in CLARE 2026, whose authors thank NDMA for the data | likely address or household (assistance cases) | none expected | RTI request to NDMA (21-day statutory reply) |
| 2 | Malé City Council: sandbag-deployment locations (4,500 sandbags in "flood-prone areas"), the designated flood-prone list with its criteria, and the complaint log | CLAIMED. The Council's Voluntary Local Review (Jan 2026) gives only totals: 950 households affected 2019-24; 573 people in 2023 and 413 in 2024 affected by rain flooding | street or area | none | internal, with written permission; or an RTI request to the Council Information Officer (https://malecity.gov.mv/en/contact) |
| 3 | Royal HaskoningDHV (2023) stormwater detailed design: simulated RP5 inundation, 0.3-0.4 m deep for up to 16 h, worst in the central low-lying area | VERIFIED as cited in CLARE 2026 §4.2.4 | modelled extent and depth | n/a (model output) | Ministry of Construction and Infrastructure. Use it only as an independent *modelled* comparison, never as observed labels |
| 4 | MNDF pump-out and dewatering logs by location and date | CLAIMED (JICA: MNDF sends pump vehicles to flooded roads and sandbags to houses) | street | none | request to MNDF |
| 5 | NDMA DesInventar and DALA exports | CLAIMED (NDMA Dec 2025 report: records are "paper-based and ad hoc") | unknown | maybe "assessed, no damage" | ask NDMA, alongside item 1 |

Island-level only, so of little use for susceptibility: NDMA Disaster Statistics 2024 (Malé City: 11 rainwater-flooding incidents) at https://ndma.gov.mv/storage/uploads/50wN1EoA/r3dbykmg.pdf.

Dead ends: Copernicus EMS, UNOSAT, HDX, Dartmouth Flood Observatory, any public Maldives DesInventar instance, an IFRC DREF for Malé, theses with location surveys, and the ADB hazard atlas (island level).

## 2. Ground elevation

| Rank | Source | Status | Notes | Route |
|---|---|---|---|---|
| 1 | Stormwater design topographic survey (World Bank P163957; designs completed May 2024) | CLAIMED | the only likely surveyed DEM or spot heights for Malé | request from the Ministry of Construction, Housing and Infrastructure or the Council |
| 2 | DeltaDTM v4 (CC BY 4.0, about 30 m bare-earth; Copernicus DEM corrected with ICESat-2 and GEDI; MAE 0.45 m against LiDAR elsewhere) | VERIFIED as a product; Malé coverage inferred | https://data.4tu.nl/datasets/1da2e70f-6c4d-4b03-86bd-b53e789cc629 . Clip Malé through Google Earth Engine (https://gee-community-catalog.org/projects/delta_dtm) instead of the 17 GB Asia.zip. Check the vertical datum in its README | download now and compare with FABDEM |
| 3 | ICESat-2 ATL08/ATL03 ground photons | method only | a few profile lines across Malé at most; use them as independent spot checks of FABDEM and DeltaDTM | SlideRule Python client (https://github.com/SlideRuleEarth/sliderule-python) |
| 4 | Maldives Land and Survey Authority | VERIFIED vector base maps only; no elevation layer found | | request any LiDAR, photogrammetry or spot heights |

Qualitative evidence from JICA (p. 53): "the west side and the southwest side of Male' Island are lower than the east side"; the south side was raised by revetment works.

Fields to request for any DEM: resolution or point spacing, vertical datum and its relation to the tide-gauge zero, stated vertical accuracy, survey date and method, bare-earth or surface model, licence.

Not checked: FathomDEM, CoastalDEM, TanDEM-X, AW3D.

## 3. Drainage and pumps

| Rank | Source | Status | Contains | Route |
|---|---|---|---|---|
| 1 | **JICA Figure 3-2.5** (saved above): Ministry of Housing and Infrastructure stormwater layout, 3 Jan 2018 | VERIFIED (viewed) | pump stations (dots) and drain lines in phases 1 to 4. They lie on the west side and along the southern roads, with one in the north-east. Not to scale | **digitise now:** georeference against OSM roads, then trace pump points and lines. Treat it as approximate and label it with its source and date |
| 2 | CLARE 2026 Table 2 (from Royal HaskoningDHV 2023) | VERIFIED (read) | 16 lift stations LS-01 to LS-16, each with pump power (9 kW, or 2 × 21 kW) and catchment length (112-722 m). No coordinates; power in kW, not flow | cite it. This still does **not** source the "16 pumps of about 400 m³/h" claim (issue A3) |
| 3 | JICA p. 53 text | VERIFIED | 15 pump stations built 2014-2018, **operated by MWSC**; 400 × 600 mm road gutters; maintenance schedule (pipes cleaned twice a year) | cite it. MWSC is therefore a primary custodian for pump data |
| 4 | Pump automation contract: Tech International Inc., JPY 247M, signed about 17 Feb 2026, 16 pump stations plus central monitoring (JICA Disaster Resilience Enhancement in Malé project) | VERIFIED in news (https://atolltimes.mv/post/news/15033) | the tender documents should list the station sites | request from the Ministry of Construction, Housing and Infrastructure |
| 5 | World Bank P163957 documents tab (PAD, procurement plan, status reports, July 2024 MTR) | CLAIMED | route to the design consultant (contract MV-MONPI-234588-CS-CQS) | https://projects.worldbank.org/en/projects-operations/document-detail/P163957 |
| 6 | Tender PDFs fetched but not read: finance.gov.mv attachment s8qW2r7m…, Gazette 59523 | unread | possibly the terms of reference for survey, design and EIA | read with PyMuPDF (now installed in `.venv.nosync`) |

Request (MWSC; Ministry of Construction, Housing and Infrastructure; Council): drain lines, inlets and outfalls as GIS or CAD with datum; invert levels and pipe sizes; pump-station coordinates, flow capacity and operating logs; and maintenance and jetting records.

Dead ends: no open stormwater GIS; the EPA EIA file URL is broken (era.gov.mv returns 404). OSM Overpass failed (HTTP 406 and 502), so retry it in overpass-turbo.

## 4. Hourly rainfall

| Rank | Source | Type | Status | Notes |
|---|---|---|---|---|
| 1 | MMS: hourly or sub-hourly data from Hulhulé (43555) and any Malé automatic weather station (a 2019 MMS presentation claims 36 AWS) | gauge | CLAIMED; no public portal or form found | the only real observation route |
| 2 | GPM IMERG V07 half-hourly, 0.1° | satellite | CLAIMED (directory reachable; free Earthdata login needed; also on GEE `NASA/GPM_L3/IMERG_V07`) | the pixel mixes sea and land; validate it on the incident dates |
| 3 | GSMaP hourly, 0.1° | satellite | CLAIMED (free JAXA registration) | second satellite estimate |
| 4 | Meteostat bulk hourly, 43555 | model blend | VERIFIED: 2020-21 empty, 2022 partial, 2023 complete, 2024 nearly complete, 2025 to August. 2–3 Jan 2025 sums to 80.9 mm against the gauge's 142.2 mm | rough timing only; **not an observation** |
| 5 | IEM METAR VRMM | observation | VERIFIED: the `p01i` field is always 0.00 (a placeholder); present-weather codes RA, SHRA, TS are present | use only as an hourly "raining or not" flag |
| 6 | OGIMET SYNOP 43555 | observation | VERIFIED: only 6 h and 12 h groups at 00/06/12/18 UTC; no 1 h or 3 h groups | nothing new beyond NOAA |

Request from MMS: hourly and 1-15 min rainfall from 1 Jan 2020 (or at least the incident dates), with station ID and coordinates, timestamp and time zone, accumulation window and gauge type, QC flags, how missing values are coded, and when the 24 h day starts (GSOD day-shift issue).

## Recommended order
**Now (no permission needed):**
1. Digitise JICA Fig 3-2.5 into pump-station points and drain lines (new task MF-86). This adds a "distance to pump or drain" covariate and lets the pump-site bias be handled directly.
2. Clip DeltaDTM for Malé and compare it with FABDEM. Optionally add ICESat-2 spot checks.
3. Cite CLARE 2026 and JICA (no hazard maps exist; west side lower; 15 stations run by MWSC) in the review.

**Requests (Council written permission first; drafts in `requests/agency_data_requests.md`, MF-17 and MF-23):**
1. NDMA: case registry 2016-2025 plus DesInventar and DALA exports.
2. Council: sandbag locations, the flood-prone list with its criteria, the complaint log, and the stormwater design survey.
3. MWSC: pump-station coordinates, capacities and logs.
4. Ministry of Construction, Housing and Infrastructure: the Royal HaskoningDHV design report, survey DEM, drain GIS and the pump-automation tender.
5. MMS: hourly rainfall.

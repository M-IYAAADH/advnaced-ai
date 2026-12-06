"""SYNTHETIC test data for pipeline testing only. Never report these values as observations.

Builds the datasets Malé lacks, so the Part A and Part B code can be checked against a known answer:
  synthetic/pump_sites_suggested.geojson     3 hypothetical sites for the real (unlocated) Boduthakurufaanu Magu
                                             north-side pump stations, extra suggested sites, and the real
                                             reported dewatering cells (basis column says which is which)
  synthetic/cell_truth_SYNTHETIC.csv         planted susceptibility per 200 m cell
  synthetic/cell_day_labels_SYNTHETIC.csv    flooded AND observed-dry status, depth and duration for every kept
                                             cell on every wet day, plus a biased positive-only "reported" column
  synthetic/city_day_SYNTHETIC.csv           daily city-level labels for Part B testing
  synthetic/tide_hourly_SYNTHETIC.csv        2020-2026 hourly sea level: harmonics fitted to real 2024 UHSLC + AR(1) noise
  synthetic/rain_hourly_gauge_SYNTHETIC.csv  a made-up Male gauge: ERA5 days perturbed and packed into short bursts

Flood labels are driven by the synthetic gauge (day total and peak 3 h) and the synthetic tide (day's high
water, weighted towards the coast, where drain outfalls back up). Everything is made up from PARAMS.
Run from the repo root: .venv/bin/python scripts/make_synthetic_test_data.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from pyproj import Transformer

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rank_grid_cells import load  # noqa: E402  the same 57 kept cells the real analysis uses

OUT = Path("synthetic")
ROADS = Path("Male_Flood_Data_Starter_Pack/mapping/male_osm_roads.geojson")
ERA5 = Path("male-flood-basis/data/male_reanalysis_hourly_2020-2026.csv")
BM = "ބޮޑުތަކުރުފާނު މަގު"  # Boduthakurufaanu Magu in the OSM name field
TO_UTM = Transformer.from_crs(4326, 32643, always_xy=True)
TO_LL = Transformer.from_crs(32643, 4326, always_xy=True)

# Assumptions, not measurements. Edit here; see synthetic/README.md for the reasoning.
PARAMS = dict(
    seed=42,
    wet_day_mm=10.0,            # only days with at least this much gauge rain get cell rows
    rain_ref_mm=45.0,           # gauge day total and peak 3 h at which a typical cell has base_rate chance
    rain3h_ref_mm=25.0,
    base_rate=0.08,
    w_low_ground=1.2,           # weight on -z(FABDEM p10)
    w_built=0.6,                # weight on z(building coverage)
    w_rain_per_mm=0.03,         # logit change per mm of gauge day total
    w_rain3h_per_mm=0.06,       # logit change per mm of the day's wettest 3 h (intensity overwhelms drains)
    tide_ref_m=0.34,            # median daily high water above the 2024 mean
    w_tide_per_m=4.0,           # logit change per m of high water above tide_ref_m, at the shoreline
    tide_decay_m=100.0,         # tide effect falls by e every this many m inland (outfall backwater)
    pump_radius_m=250.0,        # cells this close to a working pump get pump_effect added to the logit
    pump_effect=-1.5,
    bm_pumps_online="2026-08-15",  # contractor's stated commissioning target, not confirmed
    report_rate=0.15,           # chance a flooded cell is reported at median road density
    report_road_power=0.7,
    north_lat=4.1775,           # BM segments north of this are the redeveloped north side
    bm_pump_spacing_m=400.0,
    extra_sites=4,
    extra_spacing_m=300.0,
    gauge_day_sd=0.35,          # lognormal spread of gauge day total around ERA5
    gauge_heavy_mm=30.0,        # ERA5 days at or above this are scaled up
    gauge_heavy_boost=1.3,
    gauge_sharpen=1.5,          # power on ERA5 hourly shares; higher means shorter bursts
    gauge_max_1h_mm=90.0,       # cap on one hour; excess moves to the day's other wet hours
    inspect_share=0.25,         # share of cells a patrol inspects on a day with any flooding
    gauge_max_day_mm=180.0,     # about the 100-year daily rain at Hulhule (Maldives NAPA 2007, 1975-2005 record)
)


def z(s):
    return (s - s.mean()) / s.std()


def north_bm_points(step=20.0):
    """Points every `step` m along the north-side Boduthakurufaanu Magu, in UTM."""
    pts = []
    for f in json.loads(ROADS.read_text())["features"]:
        c = f["geometry"]["coordinates"]
        if f["properties"].get("name") != BM or min(lat for _, lat in c) < PARAMS["north_lat"]:
            continue
        x, y = TO_UTM.transform(*zip(*c))
        for x0, y0, x1, y1 in zip(x, y, x[1:], y[1:]):
            n = max(1, int(np.hypot(x1 - x0, y1 - y0) // step))
            pts += [(x0 + (x1 - x0) * t / n, y0 + (y1 - y0) * t / n) for t in range(n)]
    return np.array(pts)


def greedy_spaced(cands, k, spacing, taken=()):
    """cands: rows (x, y, score), lower score first. Pick k with min spacing from each other and from taken."""
    chosen = list(taken)
    out = []
    for x, y, s in sorted(cands, key=lambda r: r[2]):
        if all(np.hypot(x - a, y - b) >= spacing for a, b in chosen):
            chosen.append((x, y))
            out.append((x, y, s))
            if len(out) == k:
                break
    return out


def cell_of(x, y):
    return f"G{int(x // 200 * 200)}_{int(y // 200 * 200)}"


UHSLC = Path("male_flood_ai_data/02_interim/weather_aligned/uhslc_male_1082_hourly_2024_clean_v001.csv")
# Standard tidal constituent periods (hours); Sa and Ssa carry the seasonal cycle
PERIODS_H = dict(M2=12.4206012, S2=12.0, N2=12.65834751, K2=11.96723606, K1=23.93447213, O1=25.81933871,
                 P1=24.06588766, Q1=26.86835667, Sa=8766.15265, Ssa=4383.07632)


def tide_series(rng):
    """Fit harmonics to the real 2024 UHSLC record, predict 2020-2026 and add AR(1) noise fitted to the residual.
    Heights are metres above the 2024 mean (a stand-in for MSL; not tied to the FABDEM datum)."""
    u = pd.read_csv(UHSLC, usecols=["time_utc", "sea_level_mm_station_zero"], parse_dates=["time_utc"]).dropna()
    t0 = pd.Timestamp("2024-01-01", tz="UTC")

    def design(times):
        h = ((times - t0) / pd.Timedelta(hours=1)).to_numpy(float)
        cols = [np.ones_like(h)] + [f(2 * np.pi * h / p) for p in PERIODS_H.values() for f in (np.cos, np.sin)]
        return np.column_stack(cols)

    y = u.sea_level_mm_station_zero.to_numpy() / 1000
    coef, *_ = np.linalg.lstsq(design(u.time_utc), y, rcond=None)
    resid = y - design(u.time_utc) @ coef
    r2 = 1 - resid.var() / y.var()
    lag = u.time_utc.diff().eq(pd.Timedelta(hours=1)).to_numpy()[1:]
    phi = np.corrcoef(resid[:-1][lag], resid[1:][lag])[0, 1]
    sd = resid.std() * np.sqrt(1 - phi ** 2)
    times = pd.date_range("2020-01-01", "2026-12-31 23:00", freq="h", tz="UTC")
    pred = design(times) @ coef - coef[0]
    noise = np.zeros(len(times))
    eps = rng.normal(0, sd, len(times))
    for i in range(1, len(times)):
        noise[i] = phi * noise[i - 1] + eps[i]
    out = pd.DataFrame({"SYNTHETIC": "yes", "time_utc": times.strftime("%Y-%m-%dT%H:%MZ"),
                        "time_local": (times + pd.Timedelta(hours=5)).strftime("%Y-%m-%dT%H:%M"),
                        "tide_harmonic_m": pred.round(3), "residual_m": noise.round(3),
                        "sea_level_m_above_2024_mean": (pred + noise).round(3)})
    assert r2 > 0.8, f"harmonic fit too weak (R2 {r2:.2f})"
    amp = {k: float(np.hypot(*coef[1 + 2 * i:3 + 2 * i])) for i, k in enumerate(PERIODS_H)}
    return out, r2, phi, amp


def gauge_rain(rng):
    """A made-up Malé tipping-bucket gauge built from ERA5: each local day's total gets a multiplicative error
    (heavier days scaled up, since reanalysis tends to smooth convective peaks) and is put back into the hours
    with ERA5's own timing sharpened, so storms come as short bursts. Rounded to 0.2 mm tips."""
    h = pd.read_csv(ERA5, usecols=["time_local", "precipitation_mm"], parse_dates=["time_local"]).set_index("time_local")
    h = h.precipitation_mm
    day = h.index.normalize()
    total = h.groupby(day).transform("sum")
    k = pd.Series(rng.lognormal(0, PARAMS["gauge_day_sd"], day.nunique()), index=day.unique())
    scale = k.reindex(day).to_numpy() * np.where(total >= PARAMS["gauge_heavy_mm"], PARAMS["gauge_heavy_boost"], 1.0)
    w = h ** PARAMS["gauge_sharpen"]
    w = w / w.groupby(day).transform("sum").replace(0, np.nan)
    g = (w * np.minimum(total * scale, PARAMS["gauge_max_day_mm"])).fillna(0)
    cap = PARAMS["gauge_max_1h_mm"]
    for d in g[g > cap].index.normalize().unique():  # few days; keep the day total, spread the excess
        x = g[day == d].to_numpy().copy()
        while (x > cap + 1e-9).any() and (x < cap).any():
            over = x > cap
            excess, x[over] = (x[over] - cap).sum(), cap
            room = np.where(x < cap, np.maximum(x, 1e-3), 0)
            x = x + excess * room / room.sum()
        g[day == d] = x
    out = pd.DataFrame({"SYNTHETIC": "yes", "time_local": h.index.strftime("%Y-%m-%dT%H:%M"),
                        "time_utc": (h.index - pd.Timedelta(hours=5)).strftime("%Y-%m-%dT%H:%MZ"),
                        "rain_mm_1h_gauge": (g / 0.2).round() * 0.2, "era5_mm_1h_real": h.round(2).values})
    out["rain_mm_1h_gauge"] = out.rain_mm_1h_gauge.round(1)
    assert h.max() < out.rain_mm_1h_gauge.max() <= PARAMS["gauge_max_1h_mm"] + 0.2, "gauge peak out of range"
    return out


def main():
    rng = np.random.default_rng(PARAMS["seed"])
    OUT.mkdir(exist_ok=True)

    tide, r2, phi, amp = tide_series(rng)
    tide.to_csv(OUT / "tide_hourly_SYNTHETIC.csv", index=False)
    rain_h = gauge_rain(rng)
    rain_h.to_csv(OUT / "rain_hourly_gauge_SYNTHETIC.csv", index=False)
    print(f"tide: harmonic fit R2 {r2:.3f} on 2024, residual AR(1) phi {phi:.2f}, amplitudes (m) "
          + ", ".join(f"{k} {v:.3f}" for k, v in amp.items()))
    print(f"rain: max hourly gauge {rain_h.rain_mm_1h_gauge.max():.1f} mm vs ERA5 {rain_h.era5_mm_1h_real.max():.1f} mm")
    df = load()
    df["x"], df["y"] = df.cell_id.str[1:7].astype(int) + 100, df.cell_id.str[8:].astype(int) + 100
    p10 = df.set_index("cell_id").fabdem_p10_m

    # 1. pump sites
    bm = [(x, y, p10.get(cell_of(x, y), np.nan)) for x, y in north_bm_points()]
    bm_sites = greedy_spaced([r for r in bm if not np.isnan(r[2])], 3, PARAMS["bm_pump_spacing_m"])
    df["truth_logit_static"] = -PARAMS["w_low_ground"] * z(df.fabdem_p10_m) + PARAMS["w_built"] * z(df.building_coverage_google075)
    extra = greedy_spaced([(r.x, r.y, -r.truth_logit_static) for r in df.itertuples()], PARAMS["extra_sites"],
                          PARAMS["extra_spacing_m"], taken=[(x, y) for x, y, _ in bm_sites])
    ev = pd.read_csv("derived/grid_evidence.csv").set_index("cell_id")
    dewater = ev.index[ev.n_records_pumping > 0]
    sites = ([("BM_north", "hypothetical position of a real, unlocated pump station on redeveloped road", x, y) for x, y, _ in bm_sites]
             + [("suggested", "lowest-lying, most built-up cells away from the BM pumps (synthetic surface)", x, y) for x, y, _ in extra]
             + [("reported_dewatering", "real: cell centre of a news-reported pumping/dewatering record", int(c[1:7]) + 100, int(c[8:]) + 100) for c in dewater])
    feats = []
    for i, (kind, basis, x, y) in enumerate(sites):
        lon, lat = TO_LL.transform(x, y)
        feats.append({"type": "Feature", "geometry": {"type": "Point", "coordinates": [round(lon, 7), round(lat, 7)]},
                      "properties": {"site_id": f"P{i + 1:02d}", "kind": kind, "basis": basis, "cell_id": cell_of(x, y),
                                     "synthetic": kind != "reported_dewatering",
                                     "online_from": PARAMS["bm_pumps_online"] if kind == "BM_north" else ""}})
    (OUT / "pump_sites_suggested.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": feats}, indent=1, ensure_ascii=False))

    df["coast_weight"] = np.exp(-df.dist_land_centroid_to_coast_m / PARAMS["tide_decay_m"])
    # 2. planted truth per cell; only BM pumps act in the simulation (the others are suggestions)
    d_pump = np.min([np.hypot(df.x - x, df.y - y) for x, y, _ in bm_sites], axis=0)
    df["near_bm_pump"] = d_pump <= PARAMS["pump_radius_m"]
    df["report_weight"] = np.minimum(0.9, PARAMS["report_rate"] * (df.road_density_vehicular_m_per_km2 /
                                     df.road_density_vehicular_m_per_km2.median()).clip(lower=0.05) ** PARAMS["report_road_power"])
    df[["cell_id", "ward", "x", "y", "fabdem_p10_m", "building_coverage_google075", "truth_logit_static",
        "near_bm_pump", "report_weight", "coast_weight"]].to_csv(OUT / "cell_truth_SYNTHETIC.csv", index=False)

    # 3. cell-day labels driven by the synthetic gauge and tide (local days)
    gh = rain_h.assign(t=pd.to_datetime(rain_h.time_local)).set_index("t")
    gd = gh.resample("D")
    drv = pd.DataFrame({"rain_mm_24h_gauge": gd.rain_mm_1h_gauge.sum(),
                        "rain_mm_max3h_gauge": gh.rain_mm_1h_gauge.rolling(3).sum().resample("D").max(),
                        "rain_mm_24h_era5": gd.era5_mm_1h_real.sum(),
                        "high_water_m": tide.assign(t=pd.to_datetime(tide.time_local)).set_index("t")
                                            .sea_level_m_above_2024_mean.resample("D").max()})
    n = gd.rain_mm_1h_gauge.count()
    drv = drv.loc[n.index[n == 24]].dropna()  # complete rain days only; tide runs past the rain record
    wet = drv[drv.rain_mm_24h_gauge >= PARAMS["wet_day_mm"]]
    a = np.log(PARAMS["base_rate"] / (1 - PARAMS["base_rate"]))
    df["coast_weight"] = np.exp(-df.dist_land_centroid_to_coast_m / PARAMS["tide_decay_m"])
    rows = []
    for day, r in wet.iterrows():
        pump = df.near_bm_pump & (day >= pd.Timestamp(PARAMS["bm_pumps_online"]))
        weather = (PARAMS["w_rain_per_mm"] * (r.rain_mm_24h_gauge - PARAMS["rain_ref_mm"])
                   + PARAMS["w_rain3h_per_mm"] * (r.rain_mm_max3h_gauge - PARAMS["rain3h_ref_mm"])
                   + PARAMS["w_tide_per_m"] * df.coast_weight * (r.high_water_m - PARAMS["tide_ref_m"]))
        logit = a + df.truth_logit_static + weather + PARAMS["pump_effect"] * pump
        flooded = rng.random(len(df)) < 1 / (1 + np.exp(-logit))
        depth = np.where(flooded, np.clip(rng.lognormal(np.log(10) + 0.3 * df.truth_logit_static + 0.3 * weather, 0.5), 2, 60), 0)
        # high water holds ponding at coastal cells longer
        dur = np.where(flooded, np.round((1 + depth / 8 * rng.lognormal(0, 0.4)) * (1 + df.coast_weight * max(0, r.high_water_m - PARAMS["tide_ref_m"]) * 3), 1), 0)
        reported = flooded & (rng.random(len(df)) < df.report_weight)
        rows.append(pd.DataFrame({"date_local": day.date(), "cell_id": df.cell_id, **{k: round(v, 2) for k, v in r.items()},
                                  "flooded_true": flooded.astype(int), "depth_cm": depth.round(1), "duration_h": dur,
                                  "reported": reported.astype(int)}))
    cd = pd.concat(rows, ignore_index=True)
    cd.insert(0, "SYNTHETIC", "yes")
    cd.to_csv(OUT / "cell_day_labels_SYNTHETIC.csv", index=False)

    city = drv.round(2).rename_axis("date_local").reset_index()
    city["date_local"] = city.date_local.dt.date
    agg = cd.groupby("date_local").agg(cells_flooded=("flooded_true", "sum"), any_reported=("reported", "max"))
    city = city.merge(agg, left_on="date_local", right_index=True, how="left").fillna({"cells_flooded": 0, "any_reported": 0})
    city.insert(0, "SYNTHETIC", "yes")
    city.astype({"cells_flooded": int, "any_reported": int}).to_csv(OUT / "city_day_SYNTHETIC.csv", index=False)

    # self-checks
    assert len(bm_sites) == 3 and (cd.reported <= cd.flooded_true).all()
    lo, hi = cd[cd.rain_mm_max3h_gauge < 15].flooded_true.mean(), cd[cd.rain_mm_max3h_gauge >= 40].flooded_true.mean()
    assert hi > lo, "flood rate should rise with rain"
    c = cd.merge(df[["cell_id", "coast_weight"]], on="cell_id")
    coastal = c[c.coast_weight > 0.5]
    t_lo, t_hi = (coastal[coastal.high_water_m < coastal.high_water_m.quantile(q)].flooded_true.mean() if q < .5 else
                  coastal[coastal.high_water_m >= coastal.high_water_m.quantile(q)].flooded_true.mean() for q in (.25, .75))
    assert t_hi > t_lo, "coastal flood rate should rise with high water"
    print(f"coastal cells: flood rate {t_lo:.3f} (lowest-quarter high water) vs {t_hi:.3f} (highest quarter)")
    print(f"{len(df)} cells, {len(wet)} wet days, {len(cd)} cell-days; flood rate {lo:.3f} (peak 3 h <15 mm) vs {hi:.3f} (>=40 mm); "
          f"{cd.reported.sum()} of {cd.flooded_true.sum()} flooded cell-days reported; {len(feats)} pump sites")
    write_agency_formats(cd, df, rain_h, tide, feats, rng)


def write_agency_formats(cd, cells, rain_h, tide, feats, rng):
    """Same synthetic data, reshaped to the field lists in requests/data_request_fields.md, so real agency files can
    replace these by path alone. Every row keeps SYNTHETIC=yes and every ID starts with SYN-."""
    out = OUT / "agency_format"
    out.mkdir(exist_ok=True)

    # flood observations: biased public complaints (flooded only) plus inspection patrols that also record dry places
    g = rain_h.assign(t=pd.to_datetime(rain_h.time_local)).set_index("t").rain_mm_1h_gauge
    peak = g.rolling(3).sum().groupby(g.index.normalize()).idxmax()  # end of each day's wettest 3 h
    c = cd.merge(cells[["cell_id", "x", "y", "coast_weight"]], on="cell_id")
    flood_days = set(c.loc[c.flooded_true == 1, "date_local"])
    inspected = c.date_local.isin(flood_days) & (rng.random(len(c)) < PARAMS["inspect_share"])
    complaints = c[c.reported == 1].assign(observation_type="public_complaint", verification_status="unverified",
                                           location_precision_m=200)
    patrol = c[inspected].assign(observation_type="site_inspection", verification_status="verified", location_precision_m=50)
    o = pd.concat([complaints, patrol], ignore_index=True)
    day_peak = o.date_local.map(lambda d: peak.get(pd.Timestamp(d), pd.Timestamp(d) + pd.Timedelta(hours=12)))
    o["observed_time_local"] = (day_peak + pd.to_timedelta(rng.integers(0, 240, len(o)), unit="min")).dt.strftime("%Y-%m-%dT%H:%M")
    jit = lambda n: rng.uniform(-80, 80, n)  # noqa: E731
    lon, lat = TO_LL.transform((o.x + jit(len(o))).to_numpy(), (o.y + jit(len(o))).to_numpy())
    insp = o.observation_type == "site_inspection"
    fl = o.flooded_true == 1
    obs = pd.DataFrame({
        "SYNTHETIC": "yes",
        "event_id": "SYN-EV-" + pd.to_datetime(o.date_local).dt.strftime("%Y%m%d"),
        "observed_time_local": o.observed_time_local, "timezone": "UTC+05:00",
        "ward": cells.set_index("cell_id").ward.reindex(o.cell_id).to_numpy(),
        "latitude": np.round(lat, 6), "longitude": np.round(lon, 6), "location_precision_m": o.location_precision_m,
        "observed_status": np.where(fl, "flooded", "not_flooded"),
        "flood_mechanism": np.where(~fl, "", np.where((o.coast_weight > 0.5) & (o.high_water_m > PARAMS["tide_ref_m"]), "compound", "rain")),
        "observation_type": o.observation_type, "verification_status": o.verification_status,
        "depth_cm": np.where(insp & fl, (o.depth_cm / 5).round() * 5, np.nan),  # inspectors estimate to 5 cm
        "depth_method": np.where(insp & fl, "visual_estimate", ""),
        "duration_h": np.where(insp & fl, o.duration_h.round(), np.nan),
        "pumping_deployed": np.where(fl & (rng.random(len(o)) < 0.3), "yes", "no"),
        "grid_cell_id_added": o.cell_id})
    obs = obs.sort_values(["observed_time_local", "latitude"]).reset_index(drop=True)
    obs.insert(1, "record_id", [f"SYN-FO-{i + 1:06d}" for i in range(len(obs))])
    obs.to_csv(out / "council_flood_observations_SYNTHETIC.csv", index=False)

    def gaps(n, share=0.01, length=6):
        """Random outage blocks covering about `share` of rows."""
        m = np.zeros(n, bool)
        for s0 in rng.integers(0, n - length, int(n * share / length)):
            m[s0:s0 + length] = True
        return m

    miss = gaps(len(rain_h))
    pd.DataFrame({"SYNTHETIC": "yes", "station_id": "SYN-MLE-AWS", "station_name": "SYNTHETIC Male gauge",
                  "period_end_local": rain_h.time_local, "period_end_utc": rain_h.time_utc, "accumulation_h": 1,
                  "rainfall_mm": rain_h.rain_mm_1h_gauge.where(~miss), "qc_flag": np.where(miss, 9, 0)}
                 ).to_csv(out / "mms_rain_gauge_hourly_SYNTHETIC.csv", index=False)
    miss = gaps(len(tide))
    pd.DataFrame({"SYNTHETIC": "yes", "station_id": "SYN-MLE-TG", "time_utc": tide.time_utc,
                  "sea_level_mm": (tide.sea_level_m_above_2024_mean * 1000).round().where(~miss),
                  "vertical_datum": "mean of 2024 UHSLC 1082 record (not surveyed)", "qc_flag": np.where(miss, 9, 0)}
                 ).to_csv(out / "tide_gauge_hourly_SYNTHETIC.csv", index=False)

    assets = [{"type": "Feature", "geometry": f["geometry"], "properties": {
        "SYNTHETIC": "yes", "asset_id": f"SYN-PS-{i + 1:02d}", "asset_type": "pump_station",
        "road_name": "Boduthakurufaanu Magu" if f["properties"]["kind"] == "BM_north" else "",
        "status": "commissioned" if f["properties"]["kind"] == "BM_north" else "proposed",
        "commissioning_date": f["properties"]["online_from"] or None,
        "design_capacity_l_s": None, "outfall_invert_m": None, "vertical_datum": None,
        "position_basis": f["properties"]["basis"]}}
        for i, f in enumerate(x for x in feats if x["properties"]["kind"] != "reported_dewatering")]
    (out / "mwsc_drainage_assets_SYNTHETIC.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": assets}, indent=1))

    for f in out.glob("*.csv"):
        t = pd.read_csv(f, nrows=50)
        assert (t.SYNTHETIC == "yes").all(), f
    assert (obs.observed_status == "not_flooded").any() and obs.record_id.is_unique
    print(f"agency format: {len(obs)} flood observations ({(obs.observed_status == 'not_flooded').sum()} not flooded), "
          f"{len(assets)} drainage assets")


if __name__ == "__main__":
    main()

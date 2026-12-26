"""The mock's forecast history, three files asked for only when a Forecast
chart is drawn with its strip:

- forecast_all.json  what the page said for every third hour since the log
  began, as heard at the hour ("latest") and 1, 3 and 5 days before it; what
  46232 measured, carried in by the same chain; the wind and tide shown.
- trains_all.json    the swell trains shown at each of those hours.
- ensemble_all.json  GEFS-Wave's mean and spread at the buoy since 2023, at
  the same leads, and 46232's own wave height.

Latest is `forecastlog.past_hours`' rule: the newest build out at or before the
hour. N days ahead is the newest one out N days before it. An hour none covered
is null, never filled."""
import csv, json, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(REPO))
from forecast import ensemble
from forecast.tidesite import coast_predicted, predicted_series
from forecast.verify import _lookup
from collector.gefswave import archive_path, latest_cycle, read
ISO = "%Y-%m-%dT%H:%M:%SZ"; LEADS = [0, 1, 3, 5]; STEP = timedelta(hours=3)
SITES = ["buoy", "coronado_north", "coronado_center", "coronado_south"]
site = Path(sys.argv[1]); data = REPO / "data"
utc = lambda s: datetime.strptime(s, ISO).replace(tzinfo=timezone.utc)
asof = json.load(open(site / "forecast.json"))["generated_utc"]     # nothing newer than the mock's clock
mm = lambda v: None if v in (None, "") else round(float(v) * 1000)

# Every build's word on each hour, oldest build first.
said = {}
for path in sorted((data / "forecast_log/46232").glob("*.csv")):
    for r in csv.DictReader(open(path, newline="", encoding="utf-8")):
        if r["generated_utc"] <= asof and utc(r["valid_utc"]).hour % 3 == 0:
            said.setdefault(r["valid_utc"], {}).setdefault(r["generated_utc"], {})[r["site"]] = r
before = lambda valid, days: (utc(valid) - timedelta(days=days)).strftime(ISO)
def word(valid, days):
    # N days ahead of an hour that is further off than that has not come yet.
    if days and before(valid, days) > asof: return None
    out = [g for g in said.get(valid, ()) if g <= before(valid, days)]
    return max(out) if out else None
first = min(v for v in said if word(v, 0))
end = utc(asof) + timedelta(days=max(LEADS))
marks = [utc(first)]
while marks[-1] + STEP <= end: marks.append(marks[-1] + STEP)
marks = [m.strftime(ISO) for m in marks]
basis = lambda s: "buoy" if s == "buoy" else "breaking"
def height(valid, g, s):
    r = g and said[valid][g].get(s)
    return mm(r["hs_m"]) if r and r["hs_basis"] == basis(s) else None
# Up to the hour of `asof` latest is a past hour; past it the page's own run says.
heights = {str(d): {s: [height(v, word(v, d), s) if d or v <= asof else None for v in marks] for s in SITES} for d in LEADS}

seen = {}
for path in sorted((data / "series/46232").glob("*.csv")):
    for r in csv.DictReader(open(path, newline="", encoding="utf-8")): seen[r["valid_utc"]] = r
past = [v for v in marks if v <= asof]
observed = {s: [mm((seen.get(v) or {}).get(f"{s}_hs_m")) for v in past] for s in SITES}
gaps = [k for k, v in enumerate(past) if v in seen and seen[v]["gap"] not in ("", "0", "False", "false")]

# Each past hour in full, from the very build that was its latest.
full, want = {}, {(v, word(v, 0)) for v in past}
for path in sorted((data / "forecast_log/46232_shown").glob("*.jsonl")):
    for line in open(path, encoding="utf-8"):
        r = json.loads(line)
        if (r["valid_utc"], r["generated_utc"]) in want: full[r["valid_utc"]] = r
rows = [full.get(v) for v in past]
one = lambda v: None if v is None else (int(v) if v == int(v) else round(v, 1))
brk = lambda r, k: one(r["breaks"]["coronado_center"].get(k)) if r else None
# The tide each hour, as the page drew it: the prediction with the departure the
# hour's own build carried. The log keeps every third hour, which a straight
# line between would cut the turns off; those thirds are the check.
bay, tide = predicted_series(data), []
for v, r in zip(past, rows):
    t = (r or {}).get("tide") or {}
    for k in range(3):
        h = utc(v) + timedelta(hours=k)
        tide.append(mm(coast_predicted(bay, h) + (t.get("departure_m") or 0)) if t.get("height_m") is not None else None)
off = [abs(tide[3 * k] - mm(r["tide"]["height_m"])) for k, r in enumerate(rows) if r and r.get("tide") and tide[3 * k] is not None]
print("tide against the log's own thirds, mm: worst", max(off), "over 5 mm", sum(x > 5 for x in off), "of", len(off), "null", sum(x is None for x in tide))

out = {"generated_utc": asof, "start_utc": marks[0], "step_h": 3, "hours": len(marks), "past": len(past), "leads_d": LEADS,
       "hs_mm": heights, "observed_mm": observed, "gaps": gaps,
       "local_wind": {"kt": [brk(r, "local_wind_kt") for r in rows], "from_deg": [brk(r, "local_wind_from_deg") for r in rows], "gust_kt": [brk(r, "local_gust_kt") for r in rows]},
       # GFS-Wave's wind at the buoy, on every break's card since the log began.
       "model_wind": {"kt": [brk(r, "wind_kt") for r in rows], "from_deg": [brk(r, "wind_from_deg") for r in rows]},
       "tide_mm": tide}
json.dump(out, open(site / "forecast_all.json", "w"), separators=(",", ":"))

# [height mm, period s, wind sea, heading, second heading], local chop left out as the chart leaves it out.
def trains(r, s):
    if not r: return None
    got = ((r["buoy"] if s == "buoy" else r["breaks"].get(s)) or {}).get("trains")
    if got is None: return None
    keep = []
    for t in got:
        if t.get("local") or t.get("period_s") is None: continue
        lobes = t.get("lobes") or []
        heads = [l[0] for l in lobes] if len(lobes) >= 2 else [t.get("from_deg")]
        keep.append([mm(t["hs_m"]), t["period_s"], int(bool(t.get("wind_sea"))), *(round(h) for h in heads if h is not None)])
    return keep
json.dump({"generated_utc": asof, "start_utc": marks[0], "step_h": 3, "trains": {s: [trains(r, s) for r in rows] for s in SITES}},
          open(site / "trains_all.json", "w"), separators=(",", ":"))

# The ensemble: a run is out about six hours after it starts (gefswave.latest_cycle).
means = {}
for r in read(archive_path("46232", data)):
    if utc(r["valid_utc"]).hour % 3 == 0: means.setdefault(r["cycle_utc"], {})[r["valid_utc"]] = (mm(r["hs_mean_m"]), mm(r["hs_spread_m"]))
cycles = sorted(means); obs = ensemble.observations(data)["wvht"]
start = utc(cycles[0]) + timedelta(hours=6); start += timedelta(hours=-start.hour % 3)
ems = [start]
while ems[-1] + STEP <= end: ems.append(ems[-1] + STEP)
def runs(days):
    m, s, k = [], [], -1
    for t in ems:
        if (t - timedelta(days=days)).strftime(ISO) > asof: m.append(None); s.append(None); continue
        by = (t - timedelta(days=days, hours=6)).strftime(ISO)
        while k + 1 < len(cycles) and cycles[k + 1] <= by: k += 1
        got = means[cycles[k]].get(t.strftime(ISO)) if k >= 0 else None
        m.append(got[0] if got else None); s.append(got[1] if got else None)
    return {"mean_mm": m, "spread_mm": s}
# 46232's height from its spectrum where the chain has it (the charts' own
# observed line), and its reported wave height in the years before. One or the
# other, by date: a missing spectrum is a gap, not a place for the other.
since = min(seen)
measured = lambda v, t: mm((seen.get(v) or {}).get("buoy_hs_m")) if v >= since else mm(_lookup(obs, t))
pastE = [t for t in ems if t.strftime(ISO) <= asof]
ens = {"generated_utc": asof, "start_utc": ems[0].strftime(ISO), "step_h": 3, "hours": len(ems), "leads_d": LEADS,
       "leads": {str(d): runs(d) for d in LEADS}, "observed_mm": [measured(t.strftime(ISO), t) for t in pastE]}
json.dump(ens, open(site / "ensemble_all.json", "w"), separators=(",", ":"))

# ---- What it holds, and that it agrees with what the page already shows.
import gzip
for f in ("forecast_all", "trains_all", "ensemble_all"):
    b = (site / f"{f}.json").read_bytes(); print(f, len(b) // 1024, "KB,", len(gzip.compress(b)) // 1024, "KB compressed")
print(marks[0], "to", marks[-1], len(past), "past hours; observed missing", sum(v is None for v in observed["coronado_north"]), "gaps", len(gaps), "full hours missing", rows.count(None))
print("leads filled", {d: sum(v is not None for v in heights[str(d)]["coronado_north"]) for d in LEADS})
print("first local wind", next(v for v, k in zip(past, out["local_wind"]["kt"]) if k is not None), "missing after", sum(k is None for k in out["local_wind"]["kt"]))
page, at = json.load(open(site / "forecast.json")), {v: k for k, v in enumerate(marks)}
print("latest differs from the page's past hours on", sum(mm((p["buoy"] if s == "buoy" else p["breaks"][s])["hs_m"]) != heights["0"][s][at[p["valid_utc"]]] for p in page["past"] for s in SITES), "of", 4 * len(page["past"]))
m = [x for x in json.load(open(site / "measured.json"))["steps"] if not x.get("gap") and x.get("buoy") and x["valid_utc"] <= asof]
print("observed differs from the page's on", sum(abs(mm((x["buoy"] if s == "buoy" else x["breaks"][s])["hs_m"]) - (observed[s][at[x["valid_utc"]]] or -9)) > 1 for x in m for s in SITES), "of", 4 * len(m))
print("ensemble", ens["start_utc"], len(ems), {d: sum(v is not None for v in ens["leads"][str(d)]["mean_mm"]) for d in LEADS}, "with spread", sum(v is not None for v in ens["leads"]["0"]["spread_mm"]), "observed", sum(v is not None for v in ens["observed_mm"]), "of", len(pastE))
d = sorted(abs(mm(_lookup(obs, utc(v))) - o) for v, o in zip(past, observed["buoy"]) if o is not None and _lookup(obs, utc(v)) is not None)
print("reported height against the spectrum's, mm: median", d[len(d) // 2], "95th", d[int(.95 * len(d))], "n", len(d))

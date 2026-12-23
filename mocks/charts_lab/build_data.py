"""The mock's payloads: windtide.json with each dataset's coverage, and
windtide_all.json, the whole wind and tide archive, columnar, asked for only
when a chart or a range reaches past the 31 days. Same slot rules as
forecast.windtide; KNZY's history merged as forecast.windregime merges it
(the live row wins)."""
import csv, json, sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
REPO = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(REPO))
from forecast import daylight
from forecast.windtide import ISO, departure_slots, tide_slots, wind_slots
LA = ZoneInfo("America/Los_Angeles")
site = Path(sys.argv[1]); data = REPO / "data"
wt = json.load(open(site / "windtide.json"))
utc = lambda s: datetime.strptime(s, ISO).replace(tzinfo=timezone.utc)
end = utc(wt["start_utc"]) + timedelta(hours=wt["hours"] - 1)

rows, src = {}, defaultdict(int)
for path, name in ((data / "wind/history/KNZY.csv", "iem"), (data / "wind/KNZY.csv", "live")):
    for r in csv.DictReader(open(path, newline="", encoding="utf-8")):
        if r.get("observed_utc") and r.get("raw"):
            # Rows IEM built in METAR form, and rows naming another station
            # (BRIEFING 65), are not KNZY's reports.
            if name == "iem" and ("MADISHF" in r["raw"] or "IEM_GHCNH" in r["raw"] or "KNZY" not in r["raw"][:14]):
                src["dropped"] += 1; continue
            rows[r["observed_utc"]] = r; src[name] += 1
reports = [rows[k] for k in sorted(rows)]

def hours_from(first):
    n = int((end - first).total_seconds() // 3600) + 1
    return [first + timedelta(hours=k) for k in range(n)]
ceil_h = lambda t: t.replace(minute=0, second=0) + timedelta(hours=1 if t.minute or t.second else 0)
wm = hours_from(ceil_h(utc(reports[0]["observed_utc"])))
wind = wind_slots(reports, wm)
obs0 = utc(next(csv.DictReader(open(data / "tide/9410170_observed.csv")))["time_utc"])
tm = hours_from(ceil_h(obs0))
tide = tide_slots(data, tm); dep, mean = departure_slots(data, tm)

def coverage(marks, values):
    """Per San Diego month, for each hour of the day, on how many different
    days that hour holds a reading. Summed over months a range's day count is
    exact before the hours themselves are loaded."""
    days = defaultdict(lambda: [set() for _ in range(24)])
    for t, v in zip(marks, values):
        if v is not None:
            d = t.astimezone(LA); days[d.strftime("%Y-%m")][d.hour].add(d.day)
    return {m: [len(s) for s in days[m]] for m in sorted(days)}
whole = lambda xs: [None if x is None else (int(x) if x == int(x) else x) for x in xs]
# The recent file's wind is the archive's own last hours, so a reading only the
# history holds (three hours since 2026-11-23) is not a gap in one of them.
back = int((utc(wt["start_utc"]) - wm[0]).total_seconds() // 3600)
wt["wind"] = {k: whole(wind[k][back:back + wt["hours"]]) for k in wt["wind"]}
wt["coverage"] = {"wind": coverage(wm, wind["kt"]), "tide": coverage(tm, tide)}
wt["reaches"] = {"wind": wm[0].strftime(ISO), "tide": tm[0].strftime(ISO)}
json.dump(wt, open(site / "windtide.json", "w"), separators=(",", ":"))
out = {"generated_utc": wt["generated_utc"],
       "wind": {"start_utc": wm[0].strftime(ISO), "hours": len(wm), **{k: whole(v) for k, v in wind.items()}},
       "tide": {"start_utc": tm[0].strftime(ISO), "hours": len(tm), "tide_m": tide, "departure_m": dep,
                "departure_mean_m": mean, "nights": daylight.nights(tm[0], end)},
       "standing_on": {"wind": "OBSERVED - KNZY's METARs: this project's collection from 2026-09-18, and before it the same reports from the Iowa Environmental Mesonet"}}
json.dump(out, open(site / "windtide_all.json", "w"), separators=(",", ":"))
print(dict(src), "wind", wm[0], len(wm), "missing", sum(v is None for v in wind["kt"]), "tide", tm[0], len(tm), "missing", sum(v is None for v in tide), "dep missing", sum(v is None for v in dep))
# Agreement with the published 31 days, column by column.
off = int((utc(wt["start_utc"]) - wm[0]).total_seconds() // 3600)
for k in wind: print(k, "differs", sum(a != b for a, b in zip(wt["wind"][k], wind[k][off:])))
off = int((utc(wt["start_utc"]) - tm[0]).total_seconds() // 3600)
for k, v in (("tide_m", tide), ("departure_m", dep), ("departure_mean_m", mean)): print(k, "differs", sum(a != b for a, b in zip(wt[k], v[off:])))
yr = defaultdict(lambda: [0, 0])
for t, v in zip(wm, wind["kt"]): yr[t.astimezone(LA).year][0] += 1; yr[t.astimezone(LA).year][1] += v is None
print({y: f"{100*b/a:.1f}% missing" for y, (a, b) in yr.items()})

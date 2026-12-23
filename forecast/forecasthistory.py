"""What the page forecast for every hour since the log began, for the Forecast tab's charts.

Run: ``python -m forecast.forecasthistory`` -- after ``python -m forecast.live``,
reads ``data/live/forecast.json`` for its clock and writes three files beside it.

Owner's request, 2026-12-23: "a longer historical forecast vs measured
experience". Three files, so a chart asks only for what it draws
(docs/design/app_surface.md, "The charts' whole archive"):

- ``forecast_all.json``: for every third hour since the forecast log began, the
  height this page gave it at the buoy and each break, as last forecast before
  the hour (lead 0, "latest") and as forecast 1, 3 and 5 days before it; what
  46232 measured, carried in by the same chain (`forecast.series`'s archive);
  and the wind and tide shown.
- ``trains_all.json``: the swell trains shown at each of those hours.
- ``ensemble_all.json``: GEFS-Wave's mean and spread at the buoy since the
  bulletins' archive begins, at the same leads, and 46232's own wave height.

**As shown then, never rebuilt.** Everything a forecast said is read from
``data/forecast_log/46232`` and ``46232_shown``, never ``46232_recomputed``.
"Latest" is `forecastlog.past_hours`' rule: the newest build out at or before the
hour. N days ahead is the newest one out N days before it. An hour none covered
is null, never filled from a later build. A break's height counts only where it
is a breaking height, as everywhere on the charts.

**Nothing newer than the build it ships with**: the clock is forecast.json's
``generated_utc``, so the files and the run beside them end at the same hour,
and an hour further off than its lead has no figure yet.

No figure here is a forecast less an observation, and none may be added: the
charts draw the two side by side (app_surface.md).
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from collector import gefswave
from collector.common import DEFAULT_DATA_DIR, ISO

from . import ensemble, forecastlog
from .forecastlog import BUOY, HOUR_STEP, STATION
from .tidesite import coast_predicted, predicted_series
from .verify import _lookup

#: Days ahead of the hour; 0 is the last forecast before it. The page's `LEADS`.
LEADS_D = (0, 1, 3, 5)
STEP = timedelta(hours=HOUR_STEP)
BREAKS = ("coronado_north", "coronado_center", "coronado_south")
SITES = (BUOY, *BREAKS)
#: A GEFS-Wave run is out about this long after it starts (`gefswave.latest_cycle`).
ENSEMBLE_DELAY_H = 6

#: File names, in `data/live/` and in the bundle (`publish.HISTORY`).
FORECAST, TRAINS, ENSEMBLE = "forecast_all.json", "trains_all.json", "ensemble_all.json"


def _utc(stamp: str) -> datetime:
    return datetime.strptime(stamp, ISO).replace(tzinfo=timezone.utc)


def _mm(value) -> int | None:
    return None if value in (None, "") else round(float(value) * 1000)


def _one(value):
    """One decimal, a whole number without its ".0"."""

    if value is None:
        return None
    return int(value) if value == int(value) else round(value, 1)


def _before(valid: str, days: int) -> str:
    return (_utc(valid) - timedelta(days=days)).strftime(ISO)


def _marks(first: datetime, end: datetime) -> list[datetime]:
    return [first + STEP * k for k in range(int((end - first) / STEP) + 1)]


class Said:
    """Every build's word on each offered hour, up to the build of `asof`."""

    def __init__(self, logged: list[dict], asof: str):
        self.asof = asof
        self.rows: dict[str, dict[str, dict[str, dict]]] = {}
        for row in logged:
            valid, built = row["valid_utc"], row["generated_utc"]
            if built <= asof and int(valid[11:13]) % HOUR_STEP == 0:
                self.rows.setdefault(valid, {}).setdefault(built, {})[row["site"]] = row

    def build(self, valid: str, days: int) -> str | None:
        """The newest build out `days` before `valid`, or None. An hour further
        off than that has no such forecast yet."""

        by = _before(valid, days)
        if days and by > self.asof:
            return None
        return max((g for g in self.rows.get(valid, ()) if g <= by), default=None)

    def height(self, valid: str, days: int, site: str) -> int | None:
        built = self.build(valid, days)
        row = self.rows[valid][built].get(site) if built else None
        return _mm(row["hs_m"]) if row and row["hs_basis"] == (BUOY if site == BUOY else "breaking") else None


def measured(data_dir: Path) -> dict[str, dict]:
    """The archived observed chain, by hour (`data/series/`, forecast.series)."""

    out: dict[str, dict] = {}
    for path in sorted((Path(data_dir) / "series" / STATION).glob("*.csv")):
        with path.open(newline="", encoding="utf-8") as fh:
            out.update((row["valid_utc"], row) for row in csv.DictReader(fh))
    return out


def _train(train: dict) -> list:
    """[height mm, period s, wind sea, heading, second heading]."""

    lobes = train.get("lobes") or []
    heads = [lobe[0] for lobe in lobes] if len(lobes) >= 2 else [train.get("from_deg")]
    return [_mm(train["hs_m"]), train["period_s"], int(bool(train.get("wind_sea"))),
            *(round(h) for h in heads if h is not None)]


def _trains(shown: dict | None, site: str) -> list | None:
    """An hour's trains as the chart draws them: local chop left out."""

    side = (shown["buoy"] if site == BUOY else shown["breaks"].get(site)) if shown else None
    got = (side or {}).get("trains")
    if got is None:
        return None
    return [_train(t) for t in got if not t.get("local") and t.get("period_s") is not None]


def build(data_dir: Path, asof: str) -> tuple[dict, dict] | None:
    """`forecast_all.json` and `trains_all.json`, or None before the log begins."""

    log = Path(data_dir) / "forecast_log"
    said = Said(forecastlog.read(log / STATION), asof)
    covered = [v for v in said.rows if said.build(v, 0)]
    if not covered:
        return None
    marks = [m.strftime(ISO) for m in _marks(_utc(min(covered)), _utc(asof) + timedelta(days=max(LEADS_D)))]
    past = [v for v in marks if v <= asof]

    # Up to the hour of `asof` latest is a past hour; after it the run says.
    heights = {str(d): {s: [said.height(v, d, s) if d or v <= asof else None for v in marks] for s in SITES}
               for d in LEADS_D}
    seen = measured(data_dir)
    observed = {s: [_mm((seen.get(v) or {}).get(f"{s}_hs_m")) for v in past] for s in SITES}
    gaps = [k for k, v in enumerate(past) if v in seen and seen[v]["gap"] not in ("", "0", "False", "false")]

    # Each past hour in full, from the very build that was its latest.
    kept = forecastlog.read_shown(log / f"{STATION}_shown")
    shown = [kept.get((said.build(v, 0), v)) for v in past]

    def card(row: dict | None, key: str):
        # The wind is one figure for all three breaks; Center's card carries it.
        return _one((row["breaks"].get("coronado_center") or {}).get(key)) if row else None

    # The tide each hour as the page drew it: the prediction with the departure
    # the hour's own build carried. The log keeps every third hour, and a
    # straight line between those would cut the turns off.
    bay, tide = predicted_series(data_dir), []
    for valid, row in zip(past, shown):
        carried = (row or {}).get("tide") or {}
        for k in range(HOUR_STEP):
            height = coast_predicted(bay, _utc(valid) + timedelta(hours=k)) \
                if carried.get("height_m") is not None else None
            # `departure_m` is already the open coast's: added after, never scaled again.
            tide.append(None if height is None else _mm(height + (carried.get("departure_m") or 0)))

    base = {"generated_utc": asof, "start_utc": marks[0], "step_h": HOUR_STEP}
    return ({
        **base, "hours": len(marks), "past": len(past), "leads_d": list(LEADS_D),
        "hs_mm": heights, "observed_mm": observed, "gaps": gaps,
        "local_wind": {out: [card(r, key) for r in shown] for out, key in
                       (("kt", "local_wind_kt"), ("from_deg", "local_wind_from_deg"), ("gust_kt", "local_gust_kt"))},
        # GFS-Wave's wind at the buoy, on every break's card since the log began.
        "model_wind": {out: [card(r, key) for r in shown] for out, key in
                       (("kt", "wind_kt"), ("from_deg", "wind_from_deg"))},
        "tide_mm": tide,
    }, {**base, "trains": {s: [_trains(r, s) for r in shown] for s in SITES}})


def build_ensemble(data_dir: Path, asof: str) -> dict | None:
    """`ensemble_all.json`, or None without a bulletin."""

    means: dict[str, dict[str, tuple]] = {}
    for row in gefswave.read(gefswave.archive_path(STATION, data_dir)):
        if int(row["valid_utc"][11:13]) % HOUR_STEP == 0:
            means.setdefault(row["cycle_utc"], {})[row["valid_utc"]] = (_mm(row["hs_mean_m"]), _mm(row["hs_spread_m"]))
    cycles = sorted(means)
    if not cycles:
        return None
    start = _utc(cycles[0]) + timedelta(hours=ENSEMBLE_DELAY_H)
    start += timedelta(hours=-start.hour % HOUR_STEP)
    marks = _marks(start, _utc(asof) + timedelta(days=max(LEADS_D)))

    def runs(days: int) -> dict[str, list]:
        mean, spread, k = [], [], -1
        for mark in marks:
            got = None
            if (mark - timedelta(days=days)).strftime(ISO) <= asof:
                out_by = (mark - timedelta(days=days, hours=ENSEMBLE_DELAY_H)).strftime(ISO)
                while k + 1 < len(cycles) and cycles[k + 1] <= out_by:
                    k += 1
                got = means[cycles[k]].get(mark.strftime(ISO)) if k >= 0 else None
            mean.append(got[0] if got else None)
            spread.append(got[1] if got else None)
        return {"mean_mm": mean, "spread_mm": spread}

    # 46232's height from its spectrum where the chain has it (the charts' own
    # observed line), and its reported wave height in the years before. One or
    # the other, by date: a missing spectrum is a gap, not a place for the other.
    seen, reported = measured(data_dir), ensemble.observations(data_dir)["wvht"]
    since = min(seen, default="9999")

    def observed(mark: datetime) -> int | None:
        valid = mark.strftime(ISO)
        return _mm((seen.get(valid) or {}).get("buoy_hs_m") if valid >= since else _lookup(reported, mark))

    return {"generated_utc": asof, "start_utc": marks[0].strftime(ISO), "step_h": HOUR_STEP, "hours": len(marks),
            "leads_d": list(LEADS_D), "leads": {str(d): runs(d) for d in LEADS_D},
            "observed_mm": [observed(m) for m in marks if m.strftime(ISO) <= asof]}


def write(data_dir: Path = DEFAULT_DATA_DIR) -> dict[str, dict]:
    """The three files beside `data/live/forecast.json`. Returns what was written."""

    live = Path(data_dir) / "live"
    asof = json.loads((live / "forecast.json").read_text(encoding="utf-8"))["generated_utc"]
    out: dict[str, dict] = {}
    both = build(data_dir, asof)
    if both:
        out[FORECAST], out[TRAINS] = both
    means = build_ensemble(data_dir, asof)
    if means:
        out[ENSEMBLE] = means
    for name, payload in out.items():
        (live / name).write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    args = parser.parse_args(argv)
    out = write(args.data_dir)
    for name in (FORECAST, TRAINS, ENSEMBLE):
        if name in out:
            print(f"Wrote {name}: from {out[name]['start_utc']}")
        else:
            print(f"No {name}: its archive holds nothing yet")
    return 0


if __name__ == "__main__":
    sys.exit(main())

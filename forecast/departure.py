"""How far the sea stands over the tide tables: now, ahead, and by cause.

    python -m forecast.departure      # what both tabs would say now

The departure is 9410170's measured level less its harmonic prediction, on the
open coast (`forecast.tidesite`). Each tab carries its own (owner's go-ahead,
2027-01-02; measured in BRIEFING §67, docs/design/tide_wind_sun.md):

**LIVE** (`live`) has the gauge's last hour. What is left of the day eases from
that toward the last 24 hours' mean, the excess falling by e every `EASE_H`;
the hours gone by carry what the gauge read at each.

**Forecast** (`ahead`) has GFS's pressure. The sea stands 1 cm higher for each
hPa the air presses less, so the last 24 hours' mean is taken with the
barometer's part out and GFS's put back at each hour. Without enough readings,
or without GFS's pressure, it is the last `ANOMALY_HOURS`' mean as it stands,
with no causes.

**By cause**, in metres on the open coast, adding up to the departure:

- `rise_m`: sea-level rise since the tables' epoch (1983-2001, centred 1992).
- `ocean_m`: the rest of the last 30 days' median. El Niño, when NOAA has one in
  force and this is `EL_NINO_M` or more; otherwise the ocean running high or low.
  Never split into a Kelvin wave and warm water: one is how the other arrives.
- `pressure_m`: this hour's pressure against its own 30-day median.
- the rest, which the page works out: wind, mostly water it has piled up down
  the coast, and what the prediction misses.

The line beside them is measured less predicted; the first three are worked
out; the rest is a remainder and not a measurement of wind.
"""

from __future__ import annotations

import bisect
import csv
import io
import json
import math
import re
import statistics
import sys
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path

from collector import enso
from collector.common import DEFAULT_DATA_DIR, ISO, parse_iso

from . import filememo
from .tidesite import (ANOMALY_HOURS, BAY, LEAD_MIN, RATIO, _read, anomaly, coast_height, coast_turn,
                       interpolate, predicted_series)
from .tideturns import Turn
from .windregime import slp_hpa

WIND_STATION = "KNZY"
#: The gauge's own trend, 2.34 mm a year (BRIEFING §67), from the middle of
#: the epoch the tables are on.
RISE_M_YR, EPOCH_YEAR = 0.00234, 1992
#: Water for each hPa of pressure (the record's own slope: 0.96 to 1.01).
M_PER_HPA = 0.01
#: The gauge's readings are averaged over this. One alone carries the harbour's
#: own slop: its 0.1 ft digit changed on 25% of readings since November 2026 and
#: 44% in the storm of 1 January, and over an hour on 5% and 7%, for the same
#: error 3 to 12 h ahead.
READ_MIN = 60
#: The excess over the day's mean falls by e in this long: halved every 8 h.
EASE_H = 12.0
DAY_H, MONTH_H = 24, 720
#: Of the hours a mean or a median stands on, how many must hold a reading.
ENOUGH = 0.6
#: A pressure stands for an hour it was taken within this of.
PRESSURE_MIN = 120
#: 0.3 ft: passed in three winters since 2000 (2014-15, 2015-16, 2026-27).
EL_NINO_M = 0.0914
#: NOAA's status is read daily and issued monthly; unread this long, it lapses.
ENSO_DAYS = 10

_ALTIMETER = re.compile(r"\bA(\d{4})\b")


def _utc(stamp: str) -> datetime:
    return datetime.strptime(stamp, ISO).replace(tzinfo=timezone.utc)


def _pressures(text: str) -> tuple[tuple[datetime, float], ...]:
    """KNZY's pressure by report, hPa: the remarks' sea-level pressure, or
    the altimeter setting (0.1 hPa from it here) on a report without."""

    out = {}
    for row in csv.DictReader(io.StringIO(text, newline="")):
        raw = row.get("raw") or ""
        value = slp_hpa(raw)
        if value is None:
            alt = _ALTIMETER.search(raw.partition(" RMK ")[0])
            value = int(alt.group(1)) / 100 * 33.8639 if alt else None
        when = parse_iso(row.get("observed_utc"))
        if value is not None and when is not None:
            out[when] = value
    return tuple(sorted(out.items()))


def pressures(data_dir: Path) -> tuple[tuple[datetime, float], ...]:
    path = Path(data_dir) / "wind" / f"{WIND_STATION}.csv"
    return filememo.parsed(path, _pressures) if path.exists() else ()


class _Newest:
    """A series read as its newest value at or before a time, within a span."""

    def __init__(self, series, within: timedelta):
        self.series, self.within = series, within
        self.times = [t for t, _ in series]

    def at(self, when: datetime) -> float | None:
        i = bisect.bisect_right(self.times, when) - 1
        return self.series[i][1] if i >= 0 and when - self.times[i] <= self.within else None


def between(hours, when: datetime) -> float | None:
    """The bay's hourly prediction at `when`, on the curve through the four
    hours round it: a straight line between two cuts up to 3 cm off a turn.
    The line where a neighbour is missing; None across a gap."""

    hour = when.replace(minute=0, second=0, microsecond=0)
    u = (when - hour) / timedelta(hours=1)
    if not u:
        return hours.get(hour)
    a, b, c, d = (hours.get(hour + timedelta(hours=k)) for k in (-1, 0, 1, 2))
    if b is None or c is None:
        return None
    if a is None or d is None:
        return b + (c - b) * u
    return b + 0.5 * u * (c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a)))


def _pairs(data_dir: Path, until: datetime, hours: int) -> list[tuple[datetime, float]]:
    """The bay's measured less predicted at each whole hour of the last `hours`."""

    observed = _read(Path(data_dir) / "tide" / f"{BAY}_observed.csv")
    predicted = dict(predicted_series(data_dir))
    lo = bisect.bisect_left(observed, (until - timedelta(hours=hours),))
    hi = bisect.bisect_right(observed, (until, float("inf")))
    return [(t, v - predicted[t]) for t, v in observed[lo:hi] if t in predicted]


@dataclass
class Month:
    """What the last 30 days stand on: the slow part and the normal pressure."""

    rise_m: float
    ocean_m: float
    normal_hpa: float
    el_nino: bool


def el_nino_in_force(data_dir: Path, at: datetime) -> bool:
    try:
        held = json.loads(enso.path(data_dir).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    read = parse_iso(held.get("read_utc"))
    return read is not None and at - read <= timedelta(days=ENSO_DAYS) and enso.el_nino(held.get("status") or "")


def month(data_dir: Path, until: datetime) -> Month | None:
    """None without enough of the month to take a median of."""

    pairs = _pairs(data_dir, until, MONTH_H)
    since = until - timedelta(hours=MONTH_H)
    by_hour = {t.replace(minute=0, second=0, microsecond=0): v for t, v in pressures(data_dir) if since <= t <= until}
    if min(len(pairs), len(by_hour)) < ENOUGH * MONTH_H:
        return None
    year = until.year + (until - datetime(until.year, 1, 1, tzinfo=timezone.utc)) / timedelta(days=365.25)
    rise = RATIO * RISE_M_YR * (year - EPOCH_YEAR)
    ocean = coast_height(statistics.median(v for _, v in pairs)) - rise
    return Month(rise, ocean, statistics.median(by_hour.values()),
                 ocean >= EL_NINO_M and el_nino_in_force(data_dir, until))


# ------------------------------------------------------------------ LIVE

@dataclass
class Live:
    """The bay's departure over the gauge's last hour, and its last day's mean."""

    at: datetime
    now_m: float
    mean_m: float
    #: Each reading less the prediction, and the prediction's own hours.
    read: list = field(repr=False, default_factory=list)
    hours: dict = field(repr=False, default_factory=dict)

    def over(self, when: datetime) -> float:
        """The bay's departure ahead at `when`, the excess easing off the mean."""

        ahead = max(0.0, (when - self.at) / timedelta(hours=1))
        return self.mean_m + (self.now_m - self.mean_m) * math.exp(-ahead / EASE_H)

    def was(self, when: datetime) -> float | None:
        """The bay's departure as the gauge read it round a time gone by, its
        readings within half of `READ_MIN` averaged. None where it had none."""

        half = timedelta(minutes=READ_MIN / 2)
        return _mean(self.read, when - half, when + half) if when <= self.at else None

    def coast(self, when: datetime) -> float | None:
        """The open coast's level at `when`, on its MLLW: as measured, for an
        hour gone by, None in a gap of the gauge's; predicted, with the
        departure carried to it, for one to come."""

        gone = when <= self.at
        told = between(self.hours, when if gone else when + timedelta(minutes=LEAD_MIN))
        over = self.was(when) if gone else self.over(when)
        return None if told is None or over is None else coast_height(told + over)

    def turn(self, when: datetime, height_m: float) -> float:
        """A predicted turn's height at the open coast, `height_m` the bay's:
        with the departure the gauge read, once it has passed."""

        over = self.was(when)
        return coast_height(height_m + (self.over(when) if over is None else over))


def _mean(series, since: datetime, until: datetime) -> float | None:
    got = [v for _, v in series[bisect.bisect_left(series, (since,)):bisect.bisect_right(series, (until, float("inf")))]]
    return statistics.fmean(got) if got else None


def live(data_dir: Path, at: datetime) -> Live | None:
    """None when the gauge has read nothing, against a prediction, in the last
    `ANOMALY_HOURS`."""

    observed = _read(Path(data_dir) / "tide" / f"{BAY}_observed.csv")
    hours = dict(predicted_series(data_dir))
    lo = bisect.bisect_left(observed, (at - timedelta(hours=ANOMALY_HOURS),))
    hi = bisect.bisect_right(observed, (at, float("inf")))
    read = [(t, v - told) for t, v in observed[lo:hi] if (told := between(hours, t)) is not None]
    if not read:
        return None
    newest = read[-1][0]
    now = _mean(read, newest - timedelta(minutes=READ_MIN), newest)
    day = [v for t, v in read if t >= newest - timedelta(hours=DAY_H)]
    return Live(newest, now, statistics.fmean(day), read, hours)


def live_causes(data_dir: Path, got: Live | None) -> dict | None:
    """The line under LIVE's measured level, and its causes where the month's
    readings give them. Metres on the open coast."""

    if got is None:
        return None
    over = coast_height(got.now_m)
    out = {"over_m": round(over, 3), "observed_utc": got.at.strftime(ISO)}
    held = month(data_dir, got.at)
    now = _Newest(pressures(data_dir), timedelta(minutes=PRESSURE_MIN)).at(got.at)
    if held is None or now is None:
        return out
    return {**out, "rise_m": round(held.rise_m, 3), "ocean_m": round(held.ocean_m, 3),
            "pressure_m": round(-(now - held.normal_hpa) * M_PER_HPA, 3), "el_nino": held.el_nino}


def coast_turns(turns, held) -> list[Turn]:
    """CO-OPS's turns as the open coast has them (`tidesite.coast_turn`), each
    carrying what `held` (a `Live`, an `Ahead` or None) says of its own time.
    Never a new time or kind: the departure changes too slowly to move one."""

    out = []
    for turn in turns:
        when = _utc(turn.valid_utc) - timedelta(minutes=LEAD_MIN)
        moved = coast_turn(turn, held.over(when) if held else None)
        out.append(Turn(moved.valid_utc, held.turn(when, turn.height_m), moved.event)
                   if isinstance(held, Live) else moved)
    return out


# ------------------------------------------------------------------ Forecast

@dataclass
class Ahead:
    """The departure a forecast carries, in the bay: `steady_m`, and the
    barometer's part of each hour when `pressure` holds it."""

    steady_m: float
    normal_hpa: float | None = None
    #: The run's pressure by hour, KNZY's own before it begins.
    run: list = field(repr=False, default_factory=list)
    before: _Newest | None = field(repr=False, default=None)
    causes: dict | None = None
    why: str | None = None

    def pressure_m(self, when: datetime) -> float | None:
        """The barometer's part at `when`, on the open coast. None past the
        run's end, and wherever this carries a plain mean."""

        if self.normal_hpa is None:
            return None
        value = interpolate(self.run, when, max_gap=timedelta(hours=3))
        if value is None and self.before is not None and self.run and when < self.run[0][0]:
            value = self.before.at(when)
        return None if value is None else -(value - self.normal_hpa) * M_PER_HPA

    def over(self, when: datetime) -> float:
        return self.steady_m + (self.pressure_m(when) or 0.0) / RATIO


def ahead(data_dir: Path, at: datetime, pressure: dict[datetime, float] | None) -> Ahead | None:
    """What a forecast built `at` carries; `pressure` is GFS's, hPa by valid
    time. None when the gauge has measured nothing in `ANOMALY_HOURS`."""

    mean, _ = anomaly(data_dir, at)
    if mean is None:
        return None
    held = month(data_dir, at) if pressure else None
    if held is None:
        return Ahead(mean, why="too little of the last 30 days' readings" if pressure
                     else "no pressure forecast")
    read = _Newest(pressures(data_dir), timedelta(minutes=PRESSURE_MIN))
    calm = [v + (p - held.normal_hpa) * M_PER_HPA / RATIO
            for t, v in _pairs(data_dir, at, DAY_H) if (p := read.at(t)) is not None]
    if len(calm) < ENOUGH * DAY_H:
        return Ahead(mean, why="too few of the last day's readings")
    steady = statistics.fmean(calm)
    return Ahead(steady, held.normal_hpa, sorted(pressure.items()), read,
                 {"rise_m": round(held.rise_m, 3), "ocean_m": round(held.ocean_m, 3),
                  "el_nino": held.el_nino})


def main() -> int:
    from collector import gfspressure
    from collector.common import utcnow

    from .geometry import load
    from .live import latest_cycle

    at = utcnow()
    print("LIVE    ", live_causes(DEFAULT_DATA_DIR, live(DEFAULT_DATA_DIR, at)))
    center = next(s for s in load()[0] if s.id == "coronado_center")
    got = ahead(DEFAULT_DATA_DIR, at, gfspressure.fetch(latest_cycle(at), *center.position))
    for h in (0, 6, 12, 24, 48, 96, 144):
        when = at + timedelta(hours=h)
        print(f"Forecast +{h:3d} h  over {coast_height(got.over(when)):+.3f} m, pressure {got.pressure_m(when):+.3f} m")
    print("         ", got.causes, got.why or "")
    return 0


if __name__ == "__main__":
    sys.exit(main())

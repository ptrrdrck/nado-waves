"""METAR history for the wind-regime stations, from Iowa State's archive.

Run: ``python -m collector.metarhistory --from 2021-01-01`` -- from a session
or Actions; mesonet.agron.iastate.edu answered from a session on 2026-12-10.

Why: the wind-regime report (``forecast.windregime``) needs years, and
``collector.wind`` has archived KNZY only since 2026-09-18, from
aviationweather.gov, which serves days. The Iowa Environmental Mesonet (IEM)
keeps every station's METARs back decades, so this history is recoverable,
not "archive it now" (CLAUDE.md): it is fetched once, into its own files.

Stations, and why each (docs/design/tide_wind_sun.md "Wind regimes"):

* KNZY -- the beaches' own wind station.
* KSAN, KTPH, KDAG -- the Santa Ana gradients NWS San Diego's own forecast
  discussions cite: SAN-TPH (19 times in 2025) and SAN-DAG (15), sea-level
  pressure, San Diego minus Tonopah / Daggett.
* KLAX, KSNA, KCRQ -- the Bight's coast north of San Diego, for the Catalina
  eddy: southerly wind along the coast, and the SAN-LAX pressure difference.

Storage: ``data/wind/history/{STATION}.csv``, the same columns as
``data/wind/KNZY.csv`` (``collector.wind.FIELDS``), one row per report. These
files never touch the live ones: ``collector.wind`` is the one writer of
``data/wind/{STATION}.csv``, this module of ``data/wind/history/``. A reader
merging the two keeps the live row where both hold the same time.

**What IEM serves is not all the station's reports.** Its ``asos.py`` mixes in
rows it built itself, in METAR form, from other feeds: ``MADISHF`` (MADIS's
5-minute high-frequency data, 11-12 an hour at every station) and
``IEM_GHCNH`` (an hour IEM filled from NCEI's GHCN-hourly, written
``METAR SAN ...`` without the K; KSAN and KLAX, at 00Z). Neither
is the station's report, and the five-minute rows would make one station
twelve times denser than the next. Both are dropped, and counted, by a tag in
the report's own text (`NOT_A_REPORT`, prefixes) and a report that does
not name the station's ICAO id first. The request also asks IEM for routine
and special reports only (``report_type`` 3 and 4), which keeps MADIS's rows
off the wire (a twelfth of the download) but still lets ``IEM_GHCNH`` through,
so the text check is what decides. (A first try at that parameter returned
nothing for KTPH: it was the rate limit below starting, not the filter.)

Wind is parsed from the report itself, the way ``collector.wind`` stores
aviationweather's: degrees FROM, calm as 0 at 0 kt, a variable direction
flagged with no bearing, a missing group left empty.
"""

from __future__ import annotations

import argparse
import csv
import io
import re
import sys
import time
import urllib.request
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from .common import DEFAULT_DATA_DIR, ISO, retrying, utcnow, write_step_summary
from .wind import FIELDS, USER_AGENT

BASE_URL = "https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py"

#: ICAO id -> IEM's network. IEM's ids drop the K; the network is passed
#: explicitly because SNA returned nothing without it.
STATIONS = {
    "KNZY": "CA_ASOS",
    "KSAN": "CA_ASOS",
    "KTPH": "NV_ASOS",
    "KDAG": "CA_ASOS",
    "KLAX": "CA_ASOS",
    "KSNA": "CA_ASOS",
    "KCRQ": "CA_ASOS",
}

#: Token prefixes IEM puts in a row it built itself; such a row is not the
#: station's report (module docstring).
NOT_A_REPORT = ("MADIS", "IEM_")

HEADER = "station,valid,metar"

#: Between requests. IEM answered "Too many requests from your IP address,
#: slow down." after about a dozen back to back on 2026-12-10.
PAUSE_S = 6.0

WIND = re.compile(r"\s(\d{3}|VRB|///)(\d{2,3}|//)(?:G(\d{2,3}))?KT\b")


class RateLimited(OSError):
    """IEM's refusal to a client asking too fast: worth another try, later."""


@dataclass
class StationResult:
    station: str
    fetched: int = 0
    dropped: dict[str, int] = field(default_factory=dict)
    duplicate: int = 0
    added: int = 0
    error: str = ""


def history_path(data_dir: Path, station: str) -> Path:
    return Path(data_dir) / "wind" / "history" / f"{station.upper()}.csv"


def build_url(station: str, start: date, end: date) -> str:
    """Reports from 00:00Z on `start` up to, not including, 00:00Z on `end`."""

    network = STATIONS[station]
    return (f"{BASE_URL}?station={station[1:]}&network={network}&data=metar"
            f"&year1={start.year}&month1={start.month}&day1={start.day}"
            f"&year2={end.year}&month2={end.month}&day2={end.day}"
            "&tz=Etc/UTC&format=onlycomma&report_type=3&report_type=4")


def fetch(url: str, *, timeout: float = 120.0) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        text = response.read().decode("utf-8", errors="replace")
    if "Too many requests" in text[:200]:
        raise RateLimited(text[:120].strip())
    if not text.startswith(HEADER):
        raise ValueError(f"not IEM's METAR listing: {text[:120]!r}")
    return text


def parse_wind(raw: str) -> dict[str, str]:
    """The wind group of one report, as `collector.wind` stores it."""

    out = {"wind_from_deg": "", "wind_kt": "", "gust_kt": "", "variable": ""}
    body = raw.partition(" RMK ")[0]
    m = WIND.search(" " + body)
    if not m:
        return out
    direction, speed, gust = m.groups()
    if speed != "//":
        out["wind_kt"] = str(int(speed))
    if gust:
        out["gust_kt"] = str(int(gust))
    if direction == "VRB":
        out["variable"] = "1"
    elif direction != "///":
        out["wind_from_deg"] = str(int(direction) % 360)
    return out


def not_the_stations(raw: str, station: str) -> str | None:
    """Why `raw` is not `station`'s own report, or None when it is."""

    tokens = raw.split()
    for token in tokens:
        for prefix in NOT_A_REPORT:
            if token.startswith(prefix):
                return token
    if tokens[:1] in (["METAR"], ["SPECI"]):
        tokens = tokens[1:]
    if tokens[:1] != [station]:
        return "another id"
    return None


def parse(text: str, station: str, *, seen_at: str) -> tuple[list[dict[str, str]], dict[str, int]]:
    """IEM's listing as stored rows, and how many rows were dropped, by why."""

    rows: list[dict[str, str]] = []
    dropped: dict[str, int] = {}
    for item in csv.DictReader(io.StringIO(text)):
        raw = (item.get("metar") or "").strip()
        if not raw:
            dropped["no report"] = dropped.get("no report", 0) + 1
            continue
        why = not_the_stations(raw, station)
        if why:
            dropped[why] = dropped.get(why, 0) + 1
            continue
        try:
            valid = datetime.strptime(item["valid"], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
        except (KeyError, ValueError):
            dropped["no time"] = dropped.get("no time", 0) + 1
            continue
        rows.append({"observed_utc": valid.strftime(ISO), "first_seen_utc": seen_at,
                     **parse_wind(raw), "raw": raw})
    return rows, dropped


def stored_times(path: Path) -> set[str]:
    if not path.exists():
        return set()
    with path.open(newline="", encoding="utf-8") as fh:
        return {r["observed_utc"] for r in csv.DictReader(fh)}


def append(path: Path, rows: list[dict[str, str]], stored: set[str]) -> tuple[int, int]:
    """Rows not already stored, in time order; the first report at a time is
    kept (a correction filed at the same minute is counted, not stored)."""

    fresh, duplicate = [], 0
    for row in sorted(rows, key=lambda r: r["observed_utc"]):
        if row["observed_utc"] in stored:
            duplicate += 1
            continue
        stored.add(row["observed_utc"])
        fresh.append(row)
    if fresh:
        path.parent.mkdir(parents=True, exist_ok=True)
        new_file = not path.exists()
        with path.open("a", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=FIELDS)
            if new_file:
                writer.writeheader()
            writer.writerows(fresh)
    return len(fresh), duplicate


def chunks(start: date, end: date, days: int = 92):
    cursor = start
    while cursor < end:
        nxt = min(cursor + timedelta(days=days), end)
        yield cursor, nxt
        cursor = nxt


def collect(station: str, start: date, end: date, data_dir: Path = DEFAULT_DATA_DIR, *,
            pause: float = PAUSE_S, fetcher=fetch, sleep=time.sleep) -> StationResult:
    """`station`'s reports from `start` to `end`, a quarter per request,
    appended in time order. A rerun fetches again and stores nothing twice;
    it resumes after the newest stored day, so an interrupted run picks up."""

    result = StationResult(station)
    path = history_path(data_dir, station)
    stored = stored_times(path)
    if stored:
        newest = datetime.strptime(max(stored), ISO).date()
        if newest >= start:
            start = newest
    for a, b in chunks(start, end):
        try:
            text = retrying(lambda: fetcher(build_url(station, a, b)),
                            attempts=5, backoff=30.0, sleep=sleep)
        except Exception as exc:  # noqa: BLE001 -- reported, the run stops here
            result.error = f"{a}..{b}: {exc.__class__.__name__}: {exc}"
            break
        rows, dropped = parse(text, station, seen_at=utcnow().strftime(ISO))
        result.fetched += len(rows)
        for k, v in dropped.items():
            result.dropped[k] = result.dropped.get(k, 0) + v
        added, duplicate = append(path, [r for r in rows if r["observed_utc"] >= a.strftime(ISO)],
                                  stored)
        result.added += added
        result.duplicate += duplicate
        sleep(pause)
    return result


def format_summary(results: list[StationResult], start: date, end: date) -> str:
    lines = [f"### METAR history (IEM), {start} to {end}", "",
             "| station | reports | added | same time twice | dropped, not the station's | error |",
             "|---|---|---|---|---|---|"]
    for r in results:
        dropped = ", ".join(f"{k} {v}" for k, v in sorted(r.dropped.items())) or "0"
        lines.append(f"| {r.station} | {r.fetched} | {r.added} | {r.duplicate} | {dropped} "
                     f"| {r.error[:120] or '--'} |")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stations", default=",".join(STATIONS))
    parser.add_argument("--from", dest="start", default="2021-01-01")
    parser.add_argument("--to", dest="end", default=None,
                        help="exclusive; default today (UTC)")
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--pause", type=float, default=PAUSE_S)
    args = parser.parse_args(argv)

    start = date.fromisoformat(args.start)
    end = date.fromisoformat(args.end) if args.end else utcnow().date()
    results = []
    for station in [s.strip().upper() for s in args.stations.split(",") if s.strip()]:
        if station not in STATIONS:
            parser.error(f"{station} is not one of {', '.join(STATIONS)}")
        results.append(collect(station, start, end, args.data_dir, pause=args.pause))
        print(format_summary(results[-1:], start, end).splitlines()[-1], flush=True)
    summary = format_summary(results, start, end)
    print(summary)
    write_step_summary(summary)
    return 1 if any(r.error for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())

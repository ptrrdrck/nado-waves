"""Dead-man's check for the collector.

A silently dead collector is the worst failure mode in this project: the lost
days are unrecoverable and nothing in the app surfaces the problem until scoring
breaks months later (SPEC section 4, "Monitoring").

    python -m collector.staleness [--max-age-hours 48]

Exit code 0 means healthy, 1 means something needs a human. The check
deliberately distinguishes three cases:

* every station stale  -> the collector is dead. Always alert.
* a station newly dark -> that buoy just stopped. Alert once.
* a station long dark  -> already known, already shown as paused in the app.
  Reported, but not alerted: an alert that fires every day for a buoy that has
  been retired for a month is how alerts get ignored.

The DIRECTIONAL SPECTRA are checked the same way, file by file (`spectra_report`).
The standard met cannot stand in for them: any column keeps a station "live",
and 46086 went on reporting wind and pressure for ten days after its wave
sensor stopped on 2026-09-25 without anything noticing (BRIEFING §38). Every
spectrum the archive collects is listed with its newest record; one that
crosses the threshold alerts once, as a buoy does, and every spectrum stale at
once is a dead spectra collector.

The WIND STATIONS' live files (KNZY and the wind-regime stations) and NWS San
Diego's DISCUSSIONS are checked the same way since 2026-12-11 (owner's call,
handoff item 43): KNZY was never watched, and the wind-regime box will stand
on all seven stations and the latest discussion. The warnings are not: they
are issued only when there is weather to warn of, so weeks without one are
normal and an age says nothing about the collector. The IEM history files in
data/wind/history/ are a backfill, not the live collector, and are not read.
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

from .common import DEFAULT_DATA_DIR, parse_iso, to_iso, utcnow, write_step_summary
from .health import (
    DEFAULT_MAX_AGE_HOURS,
    LIVE,
    build_status,
    inspect_station,
    newly_dark,
)
from .metarhistory import STATIONS as WIND_STATION_NETWORKS
from .spectra import CONTEXT_STATIONS, DEFAULT_STATION, HOURLY_STATIONS
from .stations import load_stations, select

#: Every directional spectrum the archive collects: the anchor, the hourly
#: context buoys, then the rest of the context list.
SPECTRA_STATIONS = (DEFAULT_STATION,) + tuple(HOURLY_STATIONS) + tuple(
    s for s in CONTEXT_STATIONS if s not in HOURLY_STATIONS)

#: Every METAR station collect-beach-inputs.yml keeps a live file for: KNZY,
#: the beaches' wind, then the wind-regime stations.
WIND_STATIONS = tuple(WIND_STATION_NETWORKS)


def _newest(path: Path, column: int) -> datetime | None:
    """The newest ISO stamp in one column of a CSV with a header row, or None
    when the file is missing or holds no parseable stamp."""

    if not path.exists():
        return None
    newest = None
    with path.open(encoding="utf-8") as handle:
        next(handle, None)
        for line in handle:
            cells = line.split(",", column + 1)
            if len(cells) <= column:
                continue
            stamp = parse_iso(cells[column].strip())
            if stamp and (newest is None or stamp > newest):
                newest = stamp
    return newest


def newest_spectrum(data_dir: Path, station: str) -> datetime | None:
    """The newest record in a station's c11 file, or None when there is none.
    c11 is the energy file every other component is keyed to."""

    return _newest(Path(data_dir) / "spectra" / station / "c11.csv", 0)


def newest_wind(data_dir: Path, station: str) -> datetime | None:
    """The newest report in a station's live wind file (observed_utc, the
    first column), or None. The IEM history is not read: it is a backfill."""

    return _newest(Path(data_dir) / "wind" / f"{station}.csv", 0)


def newest_discussion(data_dir: Path, now: datetime) -> datetime | None:
    """The newest discussion's issue time (issued_utc, the second column of
    a year's products file), this year's file and last year's, so the first
    days of January still see December's."""

    base = Path(data_dir) / "regime" / "afd"
    stamps = [_newest(base / f"{year}_products.csv", 1) for year in (now.year, now.year - 1)]
    stamps = [s for s in stamps if s is not None]
    return max(stamps) if stamps else None


def _age_table(heading: str, rows: list[tuple[str, datetime | None]], now: datetime,
               max_age_hours: float) -> tuple[str, list[str], bool]:
    """One source's table, the entries newly stale (worth one alert), and
    whether every collected entry is stale at once.

    Newly stale means older than the threshold and not yet twice it: the
    window `health.newly_dark` gives a buoy. An entry with no file has never
    been collected here; it is listed, not alerted, so a test's empty data
    directory is not a dead collector."""

    lines = [f"| {heading} | Newest record | Age (h) | Status |", "| --- | --- | ---: | --- |"]
    newly: list[str] = []
    seen = stale = 0
    for name, newest in rows:
        if newest is None:
            lines.append(f"| {name} | — | — | NOT COLLECTED |")
            continue
        seen += 1
        age = (now - newest).total_seconds() / 3600.0
        if age <= max_age_hours:
            status = "ok"
        else:
            stale += 1
            if age <= 2 * max_age_hours:
                newly.append(name)
                status = "NEWLY STALE"
            else:
                status = "STALE (known, not re-alerting)"
        lines.append(f"| {name} | {to_iso(newest)} | {age:.1f} | {status} |")
    return "\n".join(lines), newly, bool(seen) and stale == seen


def spectra_report(data_dir: Path, now: datetime, max_age_hours: float,
                   stations: tuple[str, ...] = SPECTRA_STATIONS) -> tuple[str, list[str], bool]:
    """The spectra table, the stations newly stale, and whether every
    collected spectrum is stale at once (`_age_table`)."""

    return _age_table("Spectra", [(s, newest_spectrum(data_dir, s)) for s in stations],
                      now, max_age_hours)


def wind_report(data_dir: Path, now: datetime, max_age_hours: float,
                stations: tuple[str, ...] = WIND_STATIONS) -> tuple[str, list[str], bool]:
    """The live wind files' table, as the spectra's."""

    return _age_table("Wind station", [(s, newest_wind(data_dir, s)) for s in stations],
                      now, max_age_hours)


def discussions_report(data_dir: Path, now: datetime,
                       max_age_hours: float) -> tuple[str, list[str], bool]:
    """NWS San Diego's discussions, one row: the newest one's issue time. The
    office issues several a day, so 48 h without one is the collector."""

    return _age_table("Labels", [("NWS San Diego discussions", newest_discussion(data_dir, now))],
                      now, max_age_hours)


def format_report(
    healths: list, now: datetime, max_age_hours: float
) -> tuple[str, list]:
    stale = [h for h in healths if h.is_stale(now, max_age_hours)]
    lines = [
        "| Station | Name | Rows | Newest observation | Age (h) | Newest water temp | Status |",
        "| --- | --- | ---: | --- | ---: | --- | --- |",
    ]
    for health in healths:
        age = health.age_hours(now)
        state = health.state(now, max_age_hours)
        status = "ok" if state == LIVE else state.replace("_", " ").upper()
        lines.append(
            f"| {health.station.id} | {health.station.name} | {health.rows} | "
            f"{to_iso(health.newest_observation) or '—'} | "
            f"{'—' if age is None else format(age, '.1f')} | "
            f"{to_iso(health.newest_primary) or 'none'} | {status} |"
        )

    header = [
        f"Checked {len(healths)} stations at {to_iso(now)} against a "
        f"{max_age_hours:.0f}h threshold.",
        "",
    ]

    if not stale:
        return "\n".join(header + ["All stations fresh.", ""] + lines), stale

    if len(stale) == len(healths):
        header.insert(
            0,
            "**Every station is stale — this looks like a dead collector, not a dead "
            "buoy.** Check that the scheduled workflow is still enabled (GitHub "
            "disables schedules after 60 days of repository inactivity) and that its "
            "recent runs succeeded.\n",
        )
    else:
        header.insert(
            0,
            f"**{len(stale)} of {len(healths)} stations are dark.** The collector is "
            "running, so these buoys are most likely offline or retired. They stay "
            "discoverable in the app with rounds paused; confirm on the NDBC station "
            "page before writing one off.\n",
        )
    return "\n".join(header + lines), stale


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Alert if observations have gone stale.")
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--max-age-hours", type=float, default=DEFAULT_MAX_AGE_HOURS)
    parser.add_argument("--stations", help="Comma-separated station ids to check.")
    parser.add_argument(
        "--output", type=Path, help="Also write the report here (for alerting steps)."
    )
    args = parser.parse_args(argv)

    stations = select(
        load_stations(), args.stations.split(",") if args.stations else None
    )
    now = utcnow()
    healths = [inspect_station(args.data_dir, station) for station in stations]
    report, stale = format_report(healths, now, args.max_age_hours)

    status = build_status(
        args.data_dir, stations, now=now, max_age_hours=args.max_age_hours
    )
    fresh_problems = newly_dark(status, now=now)
    collector_dead = len(stale) == len(healths) and healths

    known = [
        entry
        for entry in status["stations"]
        if entry["state"] != LIVE and entry not in fresh_problems
    ]
    if known:
        report += "\n\nKnown-dark buoys (already paused in the app, not re-alerting):\n"
        report += "\n".join(
            f"- `{entry['id']}` {entry['name']} — dark since "
            f"{entry['state_since_utc']}"
            for entry in known
        )

    spectra, spectra_newly, spectra_dead = spectra_report(args.data_dir, now, args.max_age_hours)
    report += "\n\nDirectional spectra:\n\n" + spectra
    if spectra_dead:
        report += ("\n\n**Every directional spectrum is stale — the spectra collector "
                   "(collect-beach-inputs.yml, collect.yml) looks dead.**")

    wind, wind_newly, wind_dead = wind_report(args.data_dir, now, args.max_age_hours)
    report += "\n\nWind stations (live files):\n\n" + wind
    if wind_dead:
        report += ("\n\n**Every wind station is stale — the wind collector "
                   "(collect-beach-inputs.yml) looks dead.**")

    labels, labels_newly, _ = discussions_report(args.data_dir, now, args.max_age_hours)
    report += "\n\nNWS labels:\n\n" + labels

    print(report)
    write_step_summary("## Collector staleness check\n\n" + report)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report + "\n", encoding="utf-8")

    if collector_dead:
        print("::error title=Collector staleness::no station has reported recently")
        return 1
    if spectra_dead:
        print("::error title=Spectra collector staleness::no directional spectrum is recent")
        return 1
    if wind_dead:
        print("::error title=Wind collector staleness::no wind station is recent")
        return 1
    if fresh_problems or spectra_newly or wind_newly or labels_newly:
        if fresh_problems:
            names = ", ".join(entry["id"] for entry in fresh_problems)
            print(f"::error title=Buoy went dark::{names}")
        if spectra_newly:
            print(f"::error title=Spectra stopped::{', '.join(spectra_newly)}")
        if wind_newly:
            print(f"::error title=Wind station stopped::{', '.join(wind_newly)}")
        if labels_newly:
            print("::error title=Discussions stopped::no NWS San Diego discussion collected in "
                  f"{args.max_age_hours:.0f} h")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

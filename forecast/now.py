"""What the beaches are getting right now, from observations only.

Run: ``python -m forecast.now`` — writes ``data/live/now.json``.

This is the observed half of the app surface. Every input is a measurement:

===========  =====================================================
waves        NDBC directional spectrum at 46232, ``data/spectra/``
wind         KNZY METAR, ``data/wind/KNZY.csv``
tide         MEASURED water level at 9410170, ``_observed.csv``
===========  =====================================================

`forecast.live` is the modelled half and shares nothing with this but the
geometry. Keeping them apart is the point: a reader can be told which of the
two they are looking at, and the four levels CLAUDE.md asks for come out
differently for each.

**What "now" does and does not mean.** It means *observed at the buoy, then
put through the beach's aperture*. 46232 is 29 km offshore. Nothing here is
shoaled, refracted, or observed at the beach, and `data/beach_log/` is still
empty — so this is not truth about the sand, it is a measurement about the
water the sand is open to. The one thing it removes is the model: no GFS-Wave,
no assumed directional spread (BRIEFING §11's weakest number), because the
spectrum carries measured `r1`/`r2`.

**Stale is not now.** NDBC has served 306-hour-old spectral content behind an
HTTP 200 (BRIEFING §8). A reading older than `STALE_HOURS` is marked stale and
must not be rendered as current; the surface shows the gap instead.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import math
import sys
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path

from collector.common import DEFAULT_DATA_DIR, ISO, utcnow

from .geometry import (HIGH, LOW, Spot, geometry_line,
                       geometry_provenance, load,
                       swell_windows, window_entry)
from .units import distance as fmt_distance, height as fmt_height, speed as fmt_speed
from .live import (
    SEABED_LINE,
    SURF_ZONE_LINE,
    STATION,
    TIDE_STATION,
    TIDE_STATION_NAME,
    WIND_STATION,
    BREAKS,
    WindAtTime,
    offshore_component,
    read_latest_wind,
    station_name,
    wind_at_break,
    wind_measurement,
)
from .tideturns import read_turns, turns_between
from . import filememo, origin
from . import departure, sunset, tidephase, tiderate, windregime
from .windsea import TRACE_H, hour_of, label_live, offshore_wind
from .nearshore import (buoy_offset, buoy_split, carry, density_grids, load_tables, local_sea,
                        summarise, train_dicts)
from .siting import load_coordinates
from .stormtrack import GATE_STATIONS
from .surfzone import load_profiles
from .tidesite import (LEAD_MIN, RATIO, SITE_NAME, SITE_PLACE, coast_height, coast_level,
                       msl_above_mllw)
from .trainmatch import buoy_train
from .transform import Spectrum, at_buoy, load_spectra, lobes_payload, through

#: Older than this and the spectrum is not "now". NDBC publishes hourly and the
#: collector runs hourly, so a healthy reading is under two hours old. Three
#: leaves room for one missed run without lying about what it is.
STALE_HOURS = 3.0

#: When 46232's hourly spectrum actually becomes FETCHABLE, past its own hour:
#: (typical, late), in minutes from the stamp. The countdown runs to the
#: first; the card turns red only past the second.
#:
#: **Re-measured by `python -m forecast.spectralag --write`**
#: (docs/spectra_lag.md), which brackets every stamp against the collection
#: log and says what the two rules give. The rules (owner's call, 2026-12-02,
#: handoff item 38): typical is the MEDIAN collection run over the last 28
#: days; late is the run by which 99% of NDBC-clean stamps have landed over
#: the whole record. "The worst seen", the rule before, had reached H+155 --
#: past the point where the card greys (`STALE_HOURS` on the reading shown,
#: slot + 120 min), so it could never have turned red.
#:
#: 2026-12-02, 1,569 NDBC-clean stamps from 09-26 (every collection between
#: stamp and first commit ran and committed): 68.6% in the H+15 run (62-76%
#: in each of ten weeks, no drift), 89.3% by H+25, 98.5% by H+45, **99.3% by
#: H+55**. 36 rounded to the H+45 run and went red on 1.5% of clean hours;
#: 55 on 0.7%.
#:
#: First bracketed 2026-09-25 on six hours, which is why it jitters -- 23Z
#: still absent at H+16.7 while 01Z had landed by H+15.0 -- and **why the
#: trigger is not phase-locked to the swell.** A cadence aligned to one minute
#: would be early on some hours and twenty minutes late on others. Against a
#: jittering source the only thing that bounds staleness is the INTERVAL, so
#: the phase is spent on the one source that is pinned: KNZY's :52 METAR.
SPECTRA_PUBLISHED_MIN = (15, 55)

#: The schedule the external trigger actually keeps, and the cadence the
#: countdown promises. These two must agree; the rest is arithmetic.
#:
#: `5,15,25,35,45,55` -- every ten minutes, offset five. The offset is chosen
#: for the wind: KNZY publishes at :52 and the :55 run catches it three minutes
#: later, against a measured median of 110 minutes before any of this.
#:
#: **The GitHub cron is NOT this schedule.** It is an hourly backstop, and it
#: is deliberately slower: GitHub throttles scheduled runs to about 0.2 an hour
#: whatever is asked (see docs/collection_trigger.md), so a cron written to
#: match this would be a promise GitHub cannot keep.
#:
#: Nothing in this repository can verify the external schedule. A test pins
#: that COLLECT_INTERVAL_MIN matches it and that the backstop cron is not
#: faster; keeping EXTERNAL_TRIGGER_CRON true to what cron-job.org is set to is
#: a human obligation.
EXTERNAL_TRIGGER_CRON = "5,15,25,35,45,55 * * * *"
COLLECT_INTERVAL_MIN = 10

#: WHEN each source publishes, as minutes past the hour. Measured on the
#: archive 2026-09-25, on the newest rows of each file:
#:
#:   swell   spectra stamps, 864 of 864 on :00. Hourly, on the hour.
#:   wind    KNZY routine METAR, 152 of 174 on :52; the rest are SPECIs
#:           between, which arrive early and cost nothing to wait for.
#:   tide    CO-OPS 9410170, every 6 minutes from :00, all ten marks even.
#:
#: 46232 also publishes STANDARD MET at :26 and :56 — a different product, in
#: `data/observations/`, that no card on this page reads. The Now tab's swell
#: is the directional spectrum, and that is hourly.
PUBLISH_MINUTES = {
    "swell": (0,),
    "wind": (52,),
    "tide": tuple(range(0, 60, 6)),
}

#: How long after its own stamp each source is EXPECTED to be fetchable, and
#: how long before it is genuinely LATE. **Two numbers, because one cannot do
#: both jobs.**
#:
#: A stamp minute is not a publication minute for any of the three, and the
#: delay is a distribution rather than a constant. A single value has to choose
#: which end of it to stand on, and both choices are wrong in public:
#:
#:   * the TYPICAL case makes the card red on every cycle that runs late, which
#:     is what "jitter" means -- and a card that cries wolf is the one nobody
#:     reads on the day collection actually dies;
#:   * the WORST case makes the countdown quote a deadline that almost never
#:     applies. The swell sat here: 27 minutes, against a measured typical of
#:     15, so an hourly source was promised 100 minutes from stamp to screen
#:     when 80 was the honest figure. A countdown you learn to discount is not
#:     information either.
#:
#: So the countdown runs to PUBLISH_LAG_MIN and the card only turns red past
#: PUBLISH_LAG_LATE_MIN. Between the two it says the update is due without
#: claiming anything is wrong, which is the truth in that window.
#:
#: **swell, 15 expected / 55 late.** 46232's spectra: `SPECTRA_PUBLISHED_MIN`,
#: re-measured by `forecast.spectralag`. The first bracketing (2026-09-25, six
#: hours) is why there are two numbers at all: four of six landed by H+15 and
#: 02Z not until H+35.3, so the single 27 before was twelve minutes
#: pessimistic on the common hour AND still red on 02Z.
#:
#: **tide, 5 expected / 10 late.** 9410170 was modelled at 0 on the claim that a
#: :24 sample was in hand by the :25 collection, and the archive falsifies it:
#: no sample has ever been fetchable within 4.8 minutes of its own stamp.
#:
#: Re-bracketed 2026-10-23: the late figure was 8, and the card went red on
#: samples that were not late. Replayed over 9-23 Oct, a reader refetching
#: every 5 minutes saw it red 2.3% of the time on the source's lag alone,
#: with the page counted as landing the instant the tide was fetched; at 10,
#: 0.3%. The tide file's own
#: `first_seen_utc` is the record: each sample between the last collection
#: without it and the first with it, 2026-09-25 to 10-23, brackets wider than
#: 12 minutes (a missed run) dropped. Tide stamps fall on a 2-minute phase of
#: the 10-minute collection, so each phase's first chance is its own point on
#: the distribution, the fetch landing ~30 s after the run's mark:
#:
#:     first fetch at   caught there
#:       H+ 4.2          0%   (n=16)
#:       H+ 5.5         75%   (n=1,399)
#:       H+ 7.5         93.5% (n=1,374)
#:       H+ 9.5         97.4% (n=1,319)
#:       H+11.5        100%   (n=1,370)
#:       H+13.5        100%   (n=1,318)
#:
#: So the typical stays 5 (it rounds onto the H+5.5 fetch), and the worst
#: sits between the largest still-absent bracket, H+9.75 (2026-10-07 18:36),
#: and H+11.4, by which every sample was in hand. 8 was inside that tail: 34
#: samples were still absent past it. 10 clears the largest absent bracket; at
#: this cadence 10 and 11 give identical deadlines on every stamp phase.
#: `test_the_tide_is_never_accused_before_the_archive_has_it` re-measures it.
#:
#: **wind, 3 expected / 4 late.** KNZY's routine METAR at :52, measured floor
#: H+3.2 with one still absent at H+0.7. Three minutes past :52 rounds onto the
#: :55 collection, measured to catch it at :55:15, so the countdown lands where
#: it already did -- but it is now the REASON that works rather than luck, and
#: an offset moved inside three minutes of :52 would say so instead of silently
#: claiming a run catches a METAR it cannot see. The fourth minute crosses the
#: mark, which is the point: it buys the card one collection of grace before it
#: accuses a station that publishes on a pinned minute 81 times in 95.
PUBLISH_LAG_MIN = {"swell": SPECTRA_PUBLISHED_MIN[0], "wind": 3, "tide": 5}
PUBLISH_LAG_LATE_MIN = {"swell": SPECTRA_PUBLISHED_MIN[1], "wind": 4, "tide": 10}


def _collect_minutes() -> tuple[int, ...]:
    """The minutes past the hour the external trigger fires, from its cron."""

    field = EXTERNAL_TRIGGER_CRON.split()[0]
    if field.startswith("*/"):
        return tuple(range(0, 60, int(field[2:])))
    if field == "*":
        return tuple(range(60))
    return tuple(sorted(int(m) for m in field.split(",")))


def _next_mark(after: datetime, minutes: tuple[int, ...]) -> datetime:
    """The first instant STRICTLY after `after` landing on one of `minutes`."""

    t = after.replace(second=0, microsecond=0) + timedelta(minutes=1)
    while t.minute not in minutes:
        t += timedelta(minutes=1)
    return t


def _mark_at_or_after(moment: datetime, minutes: tuple[int, ...]) -> datetime:
    """The first instant AT OR AFTER `moment` landing on one of `minutes`."""

    t = moment.replace(second=0, microsecond=0)
    if t < moment:
        t += timedelta(minutes=1)
    while t.minute not in minutes:
        t += timedelta(minutes=1)
    return t


def next_expected(observed_utc: str | None, source: str) -> str | None:
    """When a reading newer than `observed_utc` should be IN THIS FILE.

    Not when a reader sees one. The surface refetches on its own interval and
    adds that leg itself, because this module cannot know it.

    Three steps, each a real event on the clock rather than an interval added
    to the last reading:

        1. the next time this source PUBLISHES, from PUBLISH_MINUTES
        2. plus however long it takes to become fetchable, PUBLISH_LAG_MIN
        3. rounded up to the next COLLECTION, from EXTERNAL_TRIGGER_CRON

    The earlier version added `source interval + 2 x collection interval` to
    the reading on screen, which was wrong in both directions at once. It
    ignored where in its own cycle the source actually was -- a tide sample due
    in ninety seconds got a full six minutes -- and then doubled the collection
    interval as slack. For the tide that produced a countdown over twenty
    minutes for a source that publishes every six, which is what made it
    obviously wrong on screen.

    There is no slack term now. There used to be one because GitHub's scheduler
    delivered about a quarter of what it was asked for, so a card with no
    tolerance was red more often than not. The trigger is external now and
    lands on time to the second, so a missed collection is a real failure and
    the card should say so.

    Absolute, never a duration. A "in 42 minutes" frozen into a file rebuilt
    every ten minutes is wrong for most of the time it is on screen --
    BRIEFING §18, which this project has already paid for once. The instant is
    published and the surface counts down to it against the reader's own clock.
    """

    return _deadline(observed_utc, source, PUBLISH_LAG_MIN)


def overdue_after(observed_utc: str | None, source: str) -> str | None:
    """When a reading newer than `observed_utc` is genuinely LATE.

    The same three steps as `next_expected`, on PUBLISH_LAG_LATE_MIN instead of
    PUBLISH_LAG_MIN. This is the instant a surface may start calling a source
    overdue; `next_expected` is only the instant it stops promising more.

    Between the two the honest report is that the update is due and nothing is
    wrong yet. Collapsing them into one number forces a choice between a card
    that cries wolf on every late cycle and a countdown quoting a deadline that
    almost never applies -- see PUBLISH_LAG_MIN for what each cost.
    """

    return _deadline(observed_utc, source, PUBLISH_LAG_LATE_MIN)


def _deadline(observed_utc: str | None, source: str, lags: dict) -> str | None:
    """`next_expected` and `overdue_after` differ only in which lag they use."""

    return deadline(observed_utc, PUBLISH_MINUTES.get(source), lags.get(source, 0))


def deadline(observed_utc: str | None, marks: tuple[int, ...] | None,
             lag_min: float) -> str | None:
    """The three steps for any source: its next stamp after `observed_utc` on
    `marks`, plus `lag_min` until it is fetchable, rounded up to a collection.

    Public so a payload beside this one -- the context buoys on the LIVE
    tab's Buoys tab, which this module may not read -- counts down by the same
    arithmetic against its own measured lags, rather than a second copy of it
    drifting.
    """

    if not observed_utc or not marks:
        return None
    try:
        taken = datetime.strptime(observed_utc, ISO).replace(tzinfo=timezone.utc)
    except (ValueError, TypeError):
        return None

    published = _next_mark(taken, marks)
    fetchable = published + timedelta(minutes=lag_min)
    return _mark_at_or_after(fetchable, _collect_minutes()).strftime(ISO)


#: How far ahead to carry predicted turns. Two tide cycles is enough that the
#: page can keep answering "the next turn" as turns pass beneath it, without
#: carrying a week of them into a file that describes one moment.
TURN_WINDOW_HOURS = 36
#: And how far back: a turn stays in the list this long after it passed, so
#: the Tide card's countdown can say "Low turn now." for its 5 minutes after
#: a turn the build had just watched pass (app: `TURN_NOW_MIN`; owner's pick,
#: 2026-12-04). Longer than the page's window, never shorter.
TURN_PAST_MIN = 10

#: A past reading's wind must be this recent at the hour it is rebuilt for.
#: KNZY reports at :52, so the reading in force at 09:00 is 08:52; two hours
#: allows one missed METAR and no more. Older is a gap, not the wind then.
WIND_AS_OF_HOURS = 2.0


@dataclass
class NowBreak:
    id: str
    name: str
    confidence: str
    #: The arcs swell can arrive through. Static geometry, identical to the
    #: forecast's — carried here so the surface renders one kind of card from
    #: either source rather than reaching across files for it.
    swell_window: list[list[float]]
    #: The seaward normal, which the page turns to face up when it draws the
    #: windows. Same names as the forecast's, for the same one-card reason.
    shore_normal_deg: float
    normal_is_a_guess: bool
    #: Offshore energy aimed at this break, as Hs. NOT a height at the beach.
    hs_in_window_m: float
    #: Share of the buoy's total energy that the aperture lets through.
    fraction: float
    #: Peak of the SURVIVING energy — which can be a different wave train from
    #: the buoy's own peak, and that difference is the project's whole claim.
    peak_period_s: float | None
    peak_direction_deg: float | None
    #: The surviving energy split into wave trains, largest first. Which one
    #: leads HERE need not be which leads at the buoy, and need not match the
    #: other two breaks: on 2026-09-19T04:00Z a 7.1 s westerly led at the buoy
    #: and at the south break while a 14.3 s south swell led at north and
    #: centre, on one spectrum.
    trains: list[dict] = field(default_factory=list)
    taken_by: list[dict] = field(default_factory=list)
    wind_offshore: float | None = None
    wind_note: str = ""
    diffraction_suspect: list[str] = field(default_factory=list)
    #: The number the card shows: the buoy's swell carried over the seabed to
    #: `nearshore.depth_m` of water off the break (refraction, bottom friction,
    #: shoaling, diffraction at every window edge), with local wind chop added
    #: in energy, then in to where it breaks at the measured tide
    #: (`nearshore.breaking`; the 5 m figure when there is no current tide).
    #: `hs_in_window_m` above stays the
    #: straight-line window figure; `nearshore.effects` carries the chain from
    #: one to the other. None when the transfer tables are missing.
    hs_nearshore_m: float | None = None
    nearshore: dict = field(default_factory=dict)


@dataclass
class NowTide:
    """Measured water level — an observation, unlike the forecast's prediction."""

    observed_utc: str | None = None
    height_m: float | None = None
    kind: str = "observed"
    age_minutes: float | None = None
    note: str = ""
    #: The gauge's own reading on its MLLW, before it is carried to the coast.
    gauge_height_m: float | None = None
    #: How fast the level moved over the gauge's last 30 minutes, at the open
    #: coast, m/h (`forecast.tiderate`): up, down or slack, and why slack --
    #: "rate" (it hardly moved) or "turn" (a predicted turn lies inside the
    #: window). Kept even when slack, so the card can be traced to it.
    rate_m_h: float | None = None
    motion: str | None = None
    motion_why: str | None = None
    rate_note: str = ""


@dataclass
class Now:
    generated_utc: str
    #: When the buoy recorded the spectrum this is built from.
    observed_utc: str | None
    age_hours: float | None
    stale: bool
    station: str
    station_name: str
    standing_on: dict
    #: What the aperture itself is standing on: the ENC chart cells the
    #: blockers were read from, and which blockers came from imagery instead.
    #: Station-level, not per break, because one blocker set serves all three —
    #: and structured rather than a sentence so the card can print a
    #: provenance line without the page hardcoding a claim of its own.
    geometry: dict = field(default_factory=dict)
    #: Predicted turning points of the tide. A MODEL, on a tab that is
    #: otherwise measurements only, and named as one everywhere it shows.
    tide_turns: list = field(default_factory=list)
    #: Where the tide is in its spring-neap and declination cycles, for the
    #: Tide card's phase fold (`forecast.tidephase`): one summary per local
    #: day, today's and tomorrow's, so the page can follow its reader's clock
    #: past midnight. Predicted, from NOAA's harmonic constants and the
    #: Moon's computed position; None when the constants are not stored.
    tide_phase: dict | None = None
    #: The Sun card (`forecast.sunset`): today's and tomorrow's sunrise, the
    #: sea-horizon sunset and each break's own -- behind Point Loma or in the
    #: sea -- and each break's season a year ahead. Computed, not measured,
    #: and tagged so on the card. None when the skyline tables are missing.
    sun: dict | None = None
    #: The limit `stale` was decided against, carried so a surface can re-apply
    #: it to the reader's own clock instead of keeping a second copy of it.
    stale_hours: float = STALE_HOURS
    #: When each measurement on this tab should next have been replaced, keyed
    #: by card: `swell`, `wind`, `tide`. Absolute instants, so the surface
    #: counts down against the reader's clock rather than displaying a duration
    #: that was true only at build time (BRIEFING §18).
    #:
    #: Per card rather than one number for the page, because that is the whole
    #: value of it: when all three are collected on the same hourly cycle they
    #: count down together and say little, but when ONE source stops -- 46232
    #: went dark for 16.2 days without the staleness alert visibly firing -- its
    #: card is the only one that runs overdue. A single banner over all three
    #: could not say which.
    next_expected: dict = field(default_factory=dict)
    overdue_after: dict = field(default_factory=dict)
    #: What the buoy itself saw, before any aperture — so a reader can see how
    #: much the geometry changed the answer.
    buoy: dict = field(default_factory=dict)
    wind: WindAtTime = field(default_factory=WindAtTime)
    #: The Wind card's Pattern box (`windregime.box`): KNZY's hour classified
    #: by the pattern driving it, the SAN-TPH / SAN-DAG gradient that made or
    #: ruled out the offshore call, NWS San Diego's latest discussion and
    #: wind warnings in their own words, and whether the two part. CLASSIFIED,
    #: never a measurement of the pattern; NWS's words are neither a
    #: measurement nor this project's. A missing difference is null, never 0.
    #: None on a rebuilt past hour and when KNZY has no recent report.
    wind_regime: dict | None = None
    tide: NowTide = field(default_factory=NowTide)
    tide_station: str = TIDE_STATION
    tide_station_name: str = TIDE_STATION_NAME
    #: Where the Tide card's numbers are: the gauge carried to the beach.
    tide_site: str = SITE_NAME
    #: The same place as a station is named, for the LIVE card's pill.
    tide_place: str = SITE_PLACE
    #: The gauge's measured departure from its own prediction over its last
    #: hour, in the bay, which the predicted turns carry, easing toward the
    #: last day's mean (`departure.Live`). None when none could be measured,
    #: and then the turns are the bare prediction.
    tide_departure_m: float | None = None
    #: The same on the open coast, and what it is made of: the line under the
    #: Tide card's level (`departure.live_causes`). Not worked for a past hour.
    tide_over: dict | None = None
    breaks: list[NowBreak] = field(default_factory=list)
    #: Where the swell now arriving was born, read backwards off 46232's own
    #: spectrum (`forecast.origin`): every readable arrival of the last three
    #: weeks, and per break and for the buoy, which of them are its trains now
    #: and which was the last one that was. Empty on a rebuilt past hour.
    origin: dict = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)

    @property
    def usable(self) -> bool:
        return bool(self.breaks) and not self.stale


RATIO_TEXT = f"{RATIO:.3f}"
LEAD_TEXT = f"{LEAD_MIN} min"


def _tide_rows(text: str) -> tuple[tuple[datetime, float], ...]:
    """The measured file's usable rows in file order, once per file content
    (`forecast.filememo`): a rebuilt day of past hours reads one file."""

    out = []
    for row in csv.DictReader(io.StringIO(text, newline="")):
        stamp, height = row.get("time_utc"), row.get("height_m")
        if not stamp or not height:
            continue
        try:
            out.append((datetime.strptime(stamp, ISO).replace(tzinfo=timezone.utc), float(height)))
        except ValueError:
            continue
    return tuple(out)


def read_measured_tide(data_dir: Path, *, now: datetime,
                       until: datetime | None = None) -> NowTide:
    """The most recent MEASURED water level, if it is recent enough to be now.

    `until` bounds the search to readings taken at or before it, so a reading
    rebuilt for a past hour (`forecast.measured`) cannot see a later sample.

    Not the harmonic prediction. CO-OPS publishes both and
    `collector.tide` keeps them in separate files precisely so that a surface
    claiming to show an observation cannot quietly show a model instead.
    """

    path = Path(data_dir) / "tide" / f"{TIDE_STATION}_observed.csv"
    if not path.exists():
        return NowTide(note="measured water level not collected yet")

    newest: tuple[datetime, float] | None = None
    for when, value in filememo.parsed(path, _tide_rows):
        if until is not None and when > until:
            continue
        if newest is None or when > newest[0]:
            newest = (when, value)

    if newest is None:
        return NowTide(note="measured water level file has no usable rows")

    age = (now - newest[0]).total_seconds() / 60.0
    tide = NowTide(
        observed_utc=newest[0].strftime(ISO),
        height_m=round(newest[1], 3),
        age_minutes=round(age, 1),
    )
    # The gauge reports every six minutes. An hour behind is a stalled feed,
    # and a stalled feed reported as "now" is the fault this file exists to
    # avoid, just at a different source.
    if age > 60:
        tide.note = f"last measurement is {age/60:.1f} h old"
    return tide


def as_trains(trains) -> list[dict]:
    return [
        {
            "hs_m": round(t.hs_m, 3),
            "period_s": round(t.period_s, 1),
            "from_deg": None if math.isnan(t.from_deg) else round(t.from_deg),
            "share": round(t.share, 4),
            "wind_sea": t.wind_sea,
            **({"wind_sea_let_go": True} if t.wind_sea_let_go else {}),
            "lobes": lobes_payload(t),
        }
        for t in trains
    ]


@lru_cache(maxsize=2)
def _archive(directory: str, stamp: tuple) -> tuple:
    try:
        return tuple(load_spectra(Path(directory)))
    except (FileNotFoundError, ValueError):
        return ()


#: Each earlier hour's trains at the buoy and whether the offshore wind (`windsea.OFFSHORE_STATION`) drove
#: them then, built once a process: a rebuilt week reads the same hours.
_SEA_HOURS: dict = {}


def sea_history(data_dir: Path, at: datetime) -> list:
    """The hours before `at` a let-go trace may read (`windsea.let_go`),
    newest first, within `windsea.TRACE_H`: 46232's own trains each hour,
    as its row shows them (maximum entropy, `at_buoy`), each with whether
    the offshore wind drove it then. Only spectra stamped before `at`, so a
    rebuilt past hour sees what existed then."""

    directory = Path(data_dir) / "spectra" / STATION
    stamp = tuple(sorted((f.name, f.stat().st_mtime) for f in directory.glob("*.csv"))) \
        if directory.is_dir() else ()
    out = []
    for sp in reversed(_archive(str(directory), stamp)):
        if sp.time >= at:
            continue
        if at - sp.time > timedelta(hours=TRACE_H):
            break
        key = (str(directory), sp.time)
        if key not in _SEA_HOURS:
            _SEA_HOURS[key] = hour_of(sp.time, at_buoy(sp.with_spread("mem")).trains,
                                      offshore_wind(sp.time, data_dir))
        out.append(_SEA_HOURS[key])
    return out


def wind_sea_of_buoy(trains, buoy_trains, split, frequencies) -> None:
    """A break's trains are wind sea, driven or let go, as the buoy train each
    is (owner's decision, 2026-11-30): the label judges 46232's sea against
    the offshore wind, and was measured on the buoy's own trains. A break's window
    takes a slice of that sea's headings; wave age on the slice's heading
    would judge the slice -- on 30 Nov 03Z the buoy's 4.5 s train from 252°
    was driven and every break's row of it, from 214-232°, was not. Each is the
    buoy train its row's `buoy_train` names; none, no label."""

    shown_at = {n: m for n, t in enumerate(split) for m, r in enumerate(buoy_trains)
                if t.bins == r.bins and t.arc == r.arc}
    for t in trains:
        k = shown_at.get(t.buoy) if t.buoy is not None else buoy_train(t, buoy_trains, frequencies)
        src = buoy_trains[k] if k is not None else None
        t.wind_sea = src is not None and src.wind_sea
        t.wind_sea_let_go = src is not None and src.wind_sea_let_go


def build(
    *,
    data_dir: Path = DEFAULT_DATA_DIR,
    now: datetime | None = None,
    spectrum: Spectrum | None = None,
    as_of: bool = False,
    tables: dict | None = None,
    profiles: dict | None = None,
) -> Now:
    """The observed reading.

    `as_of=True` rebuilds it for a PAST moment (`forecast.measured`): wind and
    tide are then the readings that existed at `now`, never a later one, and a
    wind reading more than `WIND_AS_OF_HOURS` older than that is not used.
    `tables` and `profiles` may be passed in by a caller building many readings.
    """
    spots, blockers = load()
    by_id = {s.id: s for s in spots}
    moment = now or utcnow()
    warnings: list[str] = []

    if spectrum is None:
        try:
            spectra = load_spectra(Path(data_dir) / "spectra" / STATION, limit=1)
        except (FileNotFoundError, ValueError) as exc:
            spectra = []
            warnings.append(f"no usable spectrum: {exc}")
        spectrum = spectra[-1] if spectra else None

    reading = Now(
        generated_utc=moment.strftime(ISO),
        observed_utc=spectrum.time.strftime(ISO) if spectrum else None,
        age_hours=None,
        stale=True,
        station=STATION,
        station_name=station_name(STATION, data_dir),
        geometry=geometry_provenance(blockers, [by_id[b] for b in BREAKS]),
        standing_on={
            "geometry": geometry_line(blockers, [by_id[b] for b in BREAKS]),
            "waves": f"OBSERVED — NDBC directional spectrum at {STATION}, "
                     f"measured r1/r2, no assumed spread; directions rebuilt from "
                     f"them by maximum entropy",
            "wind": f"OBSERVED — {WIND_STATION} METAR",
            "wind pattern": f"CLASSIFIED — {WIND_STATION}'s hour by rules on its own report and "
                            f"the KSAN / KTPH / KDAG sea-level pressures; the two offshore tiers "
                            f"placed where NWS San Diego's discussions use their words more often "
                            f"than not (2021-23); agreement with NWS, never accuracy",
            "NWS San Diego": "THEIR WORDS — the latest Area Forecast Discussion's pattern named "
                             "for now, and wind warnings in force for San Diego's coast and "
                             "valleys; neither a measurement nor this project's",
            # Rewritten below once the turn is known: the card carries a measured
        # level AND a predicted turn, and a row claiming the whole thing was
        # observed would be the exact confusion this block exists to prevent.
        "tide": f"OBSERVED — measured water level at {TIDE_STATION}, not a prediction",
            "seabed": SEABED_LINE,
            "local chop": f"MODELLED — fetch-limited growth from the {WIND_STATION} wind: "
                          f"fresh over water closed by land, and grown on from the buoy's own "
                          f"wind sea over the open water between the buoy and the break",
            "surf zone": SURF_ZONE_LINE.format(tide="the measured level"),
            "calibration": "none — nothing has been fitted to an observation; "
                           "no offshore-to-face transfer",
            "origin": f"OBSERVED, run backwards — each train's dispersion read off the "
                      f"{STATION} spectrum, its bearing off an unshadowed buoy's; nothing "
                      f"observes the storm, and two buoys reading one storm differ by about "
                      f"a fifth. A hurricane is named when NHC's best track (an "
                      f"ANALYSIS, not a measurement), run forward, matches the directional "
                      f"energy measured at {' or '.join(GATE_STATIONS)}, as of now, better "
                      f"than the same track at earlier times does; the match is how often, "
                      f"never a probability, and it names, and never sizes, anything on "
                      f"this tab",
            "observation at the beach": "none — data/beach_log/ is empty; "
                                        "nothing has measured these breaks",
            "claim": "observed at a buoy 29 km offshore and carried by physics to where "
                     "the waves break off each break; a significant height, not a face "
                     "height, and not verified there",
        },
        warnings=warnings,
    )

    if spectrum is None:
        reading.warnings.append("No spectrum available, so there is no 'now' to show.")
        return reading

    age = (moment - spectrum.time).total_seconds() / 3600.0
    reading.age_hours = round(age, 2)
    reading.stale = age > STALE_HOURS
    if reading.stale:
        reading.warnings.append(
            f"The newest spectrum is {age:.1f} h old, over the {STALE_HOURS:.0f} h "
            f"limit — this is not current and must not be shown as now."
        )

    wind_row = read_latest_wind(data_dir, until=moment if as_of else None)
    if as_of and wind_row is not None and wind_row.get("observed_utc", "") < (
            moment - timedelta(hours=WIND_AS_OF_HOURS)).strftime(ISO):
        wind_row = None
    reading.wind = wind_measurement(wind_row)
    if wind_row is None:
        reading.warnings.append(f"{WIND_STATION} wind not collected yet." if not as_of
                                else f"no {WIND_STATION} reading near this hour; no local chop")
    reading.tide = read_measured_tide(data_dir, now=moment, until=moment if as_of else None)
    # The gauge is inside the bay; the card is about the beach. The measured
    # reading is carried to the open coast (forecast.tidesite) and keeps the
    # gauge's own stamp, which is what the update countdown runs from. The raw
    # reading stays alongside it, so the card's number can always be traced.
    if reading.tide.height_m is not None:
        reading.tide.gauge_height_m = reading.tide.height_m
        reading.tide.height_m = round(coast_height(reading.tide.height_m), 3)
    if reading.tide.height_m is None:
        reading.warnings.append(f"{TIDE_STATION} measured water level not available.")

    # The turns the tide is running toward. Predicted, and the only modelled
    # numbers on this tab.
    #
    # A window rather than just the next one, for BRIEFING §18's reason: "the
    # next turn" is relative to NOW, and a single turn baked in at build time
    # would go stale the moment it passed, on a page that may sit open for
    # hours. The surface picks from the list against the reader's own clock,
    # and counts down to it (the Tide card's "Low turn in ~47 min.").
    #
    # Their HEIGHTS carry the gauge's measured departure from its own
    # prediction (owner's decision, 2026-09-28; its last hour's,
    # easing toward the last day's mean, since 2027-01-02: forecast.departure):
    # the harmonic prediction is on the 1983-2001 epoch
    # and ran ~0.23 m under the water all September (BRIEFING §32). Measured
    # 2026-09-28 over 245 hourly readings since the tide archive began: the
    # bare turn contradicted the measured level beside it on 15.9% of them --
    # "rising to" a height the water had already passed -- and 4.5% with the
    # departure, those at slack water. Times are untouched: an offset moves no
    # turn. Never applied to the measured level itself: the departure IS
    # measured minus predicted, so that would count it twice.
    held = departure.live(data_dir, moment)
    reading.tide_departure_m = round(held.now_m, 3) if held else None
    if not as_of:
        reading.tide_over = departure.live_causes(data_dir, held)
    every = departure.coast_turns(read_turns(data_dir, TIDE_STATION), held)
    turns = turns_between(
        every,
        moment - timedelta(minutes=TURN_PAST_MIN), moment + timedelta(hours=TURN_WINDOW_HOURS),
    )
    reading.tide_turns = [t.as_dict() for t in turns]
    # How fast it moved over the gauge's last 30 minutes -- MEASURED. A
    # predicted turn inside that window makes it slack: a line fitted across
    # a high or a low measures no direction (forecast.tiderate, BRIEFING §50).
    if reading.tide.height_m is not None:
        for key, value in tiderate.from_archive(data_dir, reading.tide.observed_utc, every).items():
            setattr(reading.tide, key, value)
    # The phase fold reads the same turns over its own span: today from its
    # start, and the next neap or spring a week or more out.
    # A failure is a warning, never a lost reading.
    if not as_of:
        try:
            local_today = moment.astimezone(tidephase.LOCAL_TZ).date()
            reading.tide_phase = tidephase.block(
                data_dir, [local_today, local_today + timedelta(days=1)],
                [t.as_dict() for t in every])
        except Exception as exc:  # noqa: BLE001 -- see above
            reading.warnings.append(f"no tide phase: {type(exc).__name__}: {exc}")
        try:
            reading.sun = sunset.block([local_today, local_today + timedelta(days=1)])
        except Exception as exc:  # noqa: BLE001 -- a warning, never a lost reading
            reading.warnings.append(f"no sunset: {type(exc).__name__}: {exc}")
    if not turns:
        reading.warnings.append(
            f"{TIDE_STATION} predicted high/low turns not collected yet."
        )
    # What each card is counting down to, and when it may start calling the
    # source late -- two instants, not one. Computed from the reading each card
    # actually shows, so a source that stops taking readings stops advancing its
    # own expectation and the card goes overdue on its own.
    stamps = {
        "swell": reading.observed_utc,
        "wind": reading.wind.observed_utc,
        "tide": reading.tide.observed_utc,
    }
    reading.next_expected = {k: next_expected(v, k) for k, v in stamps.items()}
    reading.overdue_after = {k: overdue_after(v, k) for k, v in stamps.items()}

    if not as_of:
        try:
            reading.wind_regime = windregime.box(Path(data_dir), at=moment)
        except Exception as exc:  # noqa: BLE001 -- a warning, never a lost reading
            reading.warnings.append(f"no wind pattern: {type(exc).__name__}: {exc}")

    reading.standing_on["tide"] = (
        f"OBSERVED — measured water level at {TIDE_STATION}, inside San Diego Bay, "
        f"carried to Coronado's open coast (x{RATIO_TEXT} on MLLW, measured against "
        f"La Jolla), and how fast it moved over the gauge's last "
        f"{tiderate.WINDOW_MIN} minutes, measured the same way"
        + ("; the next turn is a harmonic PREDICTION carried the same way "
           f"({LEAD_TEXT} earlier)"
           + (", plus the gauge's measured departure from it, easing from its last "
              "hour's toward the last day's mean" if held else "")
           + ", not a measurement"
           if turns else ", and no predicted turn is collected")
    )

    # What the buoy saw with no aperture at all, so the surface can show how
    # much of the answer is geometry rather than weather. `at_buoy` and not
    # `through(..., [])`: the latter still clips to a spot's seaward half-plane,
    # which dropped 12-26% of the energy out of the train list while leaving the
    # headline Hs whole, so the trains did not sum to the number above them.
    # Maximum-entropy directions on every number this tab shows (owner's
    # decision, 2026-09-25, after BRIEFING §28). It also stops the buoy's own
    # height reading ~5% high: the Fourier shape's clamping added energy.
    spectrum = spectrum.with_spread("mem")
    raw = at_buoy(spectrum)
    # Wind sea is the wind driving a train: the offshore anemometer's
    # (`windsea.OFFSHORE_STATION`, its standard met -- a wind, never its
    # spectrum), as of this spectrum, by wave age; never a train's period
    # alone (owner's decisions, 2026-11-08 and -30; BRIEFING §51). A train
    # it drove lately and has let go is wind sea too, said so. No wind, no
    # label. It names trains and changes no height.
    sea_wind = offshore_wind(spectrum.time, data_dir)
    label_live(raw.trains, sea_wind, spectrum.time, sea_history(data_dir, spectrum.time))
    reading.buoy = {
        "hs_m": round(raw.hs_m, 3),
        "peak_period_s": None if math.isnan(raw.peak_period_s) else round(raw.peak_period_s, 1),
        "peak_direction_deg": (
            None if math.isnan(raw.peak_direction_deg) else round(raw.peak_direction_deg)
        ),
        "frequency_bins": raw.frequency_bins,
        "trains": as_trains(raw.trains),
    }

    if tables is None:
        try:
            tables = load_tables()
        except (FileNotFoundError, ValueError) as exc:
            tables = {}
            reading.warnings.append(f"nearshore tables unavailable ({exc}); showing window energy")
    grids = density_grids(spectrum) if tables else {}
    # The buoy's own trains with no floor: each break's trains are divided
    # by them where two carried one (BRIEFING §49), and each names the one
    # that carried most of it. Floored, it is `raw.trains` (a test pins it).
    split = buoy_split(spectrum, grids) if tables else []
    shown_at = {n: m for n, t in enumerate(split) for m, r in enumerate(raw.trains)
                if t.bins == r.bins and t.arc == r.arc}

    # The depth the waves break in needs the tide at the open coast, now. A
    # stale gauge is not now, and no gauge is no breaking: the 5 m figure is
    # shown instead, never a breaking height at an assumed tide.
    tide_coast = None
    if profiles is None:
        profiles = {}
        if tables:
            try:
                profiles = load_profiles()
            except (FileNotFoundError, ValueError) as exc:
                reading.warnings.append(f"surf-zone profiles unavailable ({exc}); no breaking")
    if profiles and reading.tide.height_m is not None and not reading.tide.note:
        try:
            # From the gauge's own reading: `coast_level` is the transfer, and
            # the card's height has already been through it once.
            tide_coast = coast_level(reading.tide.gauge_height_m, msl_above_mllw(data_dir))
        except (FileNotFoundError, KeyError, ValueError) as exc:
            reading.warnings.append(f"{TIDE_STATION} datums unavailable ({exc}); no breaking")
    elif profiles:
        reading.warnings.append("no current measured tide, so no breaking height; "
                                "showing the figure at 5 m")

    for break_id in BREAKS:
        spot: Spot = by_id[break_id]
        got = through(spectrum, spot, blockers)
        wind_sea_of_buoy(got.trains, raw.trains, [], spectrum.frequencies)
        offshore, note = wind_at_break(spot, reading.wind)
        near_hs, near = None, {}
        if break_id in tables:
            table = tables[break_id]
            # Madsen's friction at the measured coast tide; MSL without one.
            carried = carry(spectrum, table, grids, split, tide_m=tide_coast)
            wind_sea_of_buoy(carried.trains, raw.trains, split, spectrum.frequencies)
            # KNZY's wind on the water off the break: fresh over a closed
            # fetch, grown on from the carried wind sea over an open one.
            chop = local_sea(table, spot.normal, reading.wind.speed_kt, reading.wind.from_deg,
                             carried_short_hs=carried.hs_short,
                             buoy=buoy_offset(spot.position), wind="KNZY")
            near = summarise(carried, chop, buoy_hs_m=raw.hs_m,
                             window_hs_m=got.hs_in_window_m, depth_m=table.start_depth_m,
                             profile=profiles.get(break_id), tide_m=tide_coast,
                             normal_deg=spot.normal)
            near_hs = near["hs_m"]
            # Where each carried train sits at the buoy -- its period band and
            # the headings it came from -- for the Briefing's status of a
            # train (owner's call, 2026-10-23), and which of the buoy's own
            # trains it is, so one swell read at two breaks is one line of
            # the Briefing (owner's call, 2026-10-24; `forecast.trainmatch`):
            # its index in the buoy's train list above: the buoy train that
            # carried most of its energy (since 2026-11-03, BRIEFING §49; the
            # one holding its peak period before), None when that train is
            # under the buoy's own floors. The local chop has none.
            for row, train in zip(near["trains"], carried.trains[:3]):
                if train.bins:
                    freqs = [spectrum.frequencies[i] for i in train.bins]
                    row["band_hz"] = [round(min(freqs), 5), round(max(freqs), 5)]
                    row["held_deg"] = list(train.held)
                    row["buoy_train"] = (shown_at.get(train.buoy) if train.buoy is not None
                                         else buoy_train(train, raw.trains, spectrum.frequencies))
        reading.breaks.append(NowBreak(
            id=spot.id,
            name=spot.name,
            confidence=HIGH if spot.position_verified else LOW,
            swell_window=[window_entry(w) for w in swell_windows(spot, blockers)],
            shore_normal_deg=round(spot.normal, 1),
            normal_is_a_guess=not spot.shoreline_verified,
            hs_in_window_m=round(got.hs_in_window_m, 3),
            fraction=round(got.fraction, 4) if not math.isnan(got.fraction) else None,
            # The leading train of what ARRIVES, not of the straight-line window.
            peak_period_s=(near["trains"][0]["period_s"] if near.get("trains") else
                           None if math.isnan(got.peak_period_s) else round(got.peak_period_s, 1)),
            peak_direction_deg=(near["trains"][0]["from_deg"] if near.get("trains") else
                                None if math.isnan(got.peak_direction_deg)
                                else round(got.peak_direction_deg)),
            trains=near.get("trains") or as_trains(got.trains),
            taken_by=[
                {"blocker": r.blocker, "share": round(r.share, 4), "verified": r.verified}
                for r in got.removed if r.share >= 0.005
            ],
            wind_offshore=offshore,
            wind_note=note,
            diffraction_suspect=got.diffraction_suspect,
            hs_nearshore_m=near_hs,
            nearshore=near,
        ))
    # Origin is read off the archive, and only for the newest hour: a rebuilt
    # past hour (`as_of`) has no use for it. Whatever goes wrong in it is a
    # warning and an empty block, never a lost reading: the swell, wind and
    # tide on this tab do not depend on it, and must not stop with it.
    if not as_of:
        try:
            reading.origin = origin_reading(data_dir, spectrum, reading, by_id, blockers, tables)
        except Exception as exc:  # noqa: BLE001 -- see above
            reading.warnings.append(f"no origin reading: {type(exc).__name__}: {exc}")

    if spectrum.mem_fallback_bins:
        reading.warnings.append(
            f"{spectrum.mem_fallback_bins} frequency bin(s) could not be read by maximum "
            f"entropy and used NDBC's two-term series instead")

    return reading


def trains_builder(spectra, by_id: dict, blockers, tables: dict,
                   data_dir: Path = DEFAULT_DATA_DIR):
    """`trains_at(moment)`: each site's card trains rebuilt for a past hour of
    46232's spectrum (empty when that hour has none), the card's own two cases:
    carried over the seabed when the tables are there, through the
    straight-line window when they are not. Local chop is not rebuilt: it is
    made at the beach, never a train with an origin."""

    by_time = {s.time: s for s in spectra}
    # Madsen's friction needs the tide at that hour: the gauge's own reading
    # then, at the open coast; MSL where the gauge has none.
    from .tidesite import BAY, _read, interpolate as tide_interpolate
    observed = _read(Path(data_dir) / "tide" / f"{BAY}_observed.csv") if tables else []
    observed_times = [t for t, _ in observed]
    try:
        msl = msl_above_mllw(data_dir) if observed else None
    except (FileNotFoundError, KeyError, ValueError):
        msl = None

    def tide_then(moment: datetime) -> float | None:
        level = tide_interpolate(observed, moment, times=observed_times) if msl is not None else None
        return coast_level(level, msl) if level is not None else None

    def trains_at(moment: datetime) -> dict:
        past = by_time.get(moment)
        if past is None:
            return {}
        past = past.with_spread("mem")
        buoy_trains = at_buoy(past).trains
        label_live(buoy_trains, offshore_wind(past.time, data_dir), past.time,
                   sea_history(data_dir, past.time))
        out = {"buoy": as_trains(buoy_trains)}
        grids = density_grids(past) if tables else {}
        split = buoy_split(past, grids) if tables else []
        tide = tide_then(past.time) if tables else None
        for break_id in BREAKS:
            if break_id in tables:
                near = carry(past, tables[break_id], grids, split, tide_m=tide)
                wind_sea_of_buoy(near.trains, buoy_trains, split, past.frequencies)
                out[break_id] = train_dicts(near.trains[:3], near.buoy)
            else:
                trains = through(past, by_id[break_id], blockers).trains
                wind_sea_of_buoy(trains, buoy_trains, [], past.frequencies)
                out[break_id] = as_trains(trains)
        return out

    return trains_at


def origin_reading(data_dir: Path, spectrum: Spectrum, reading: Now, by_id: dict,
                   blockers, tables: dict) -> dict:
    """`forecast.origin`'s block for the newest spectrum.

    A break's card trains are what an arrival is matched against, now from the
    reading just built and for a past arrival rebuilt the same way at its peak
    hour: carried over the seabed when the tables are there, through the
    straight-line window when they are not -- the card's own two cases.
    """

    archives = origin.load_archives(data_dir)
    spectra = [s for s in archives.get(STATION, []) if s.time <= spectrum.time]
    if not spectra:
        return {}
    trains_now = {b.id: b.trains for b in reading.breaks}
    trains_now["buoy"] = reading.buoy.get("trains", [])
    trains_at = trains_builder(spectra, by_id, blockers, tables, data_dir)
    block = origin.reading(spectra, archives, load_coordinates().get(STATION),
                           newest=spectrum.time, trains_now=trains_now, trains_at=trains_at)
    block["hurricanes"] = hurricanes_now(data_dir, spectrum.time, trains_now,
                                         origin_readings(block))
    # NDBC's own names, from the fetched metadata (never typed), so the card
    # can name every buoy it cites as "Name (NDBC id)", as its other lines
    # name the swell buoy: the bearing buoys and each hurricane's gate buoys.
    # Bearing buoys alone left San Clemente Basin bare on a hurricane's line once §38a
    # dropped it from Origin's bearings (2026-10-10). Every gate buoy, not
    # only those a storm is matched at now: a storm shown as a tab's last
    # readable arrival (from origins.json) names its own (2026-10-12).
    from .stormtrack import GATE_STATIONS

    cited = set(GATE_STATIONS) | {buoy for h in block["hurricanes"] for buoy in h.get("match", {})}
    block["station_names"] = {s: station_name(s, data_dir)
                              for s in (STATION, *origin.BEARING_STATIONS, *sorted(cited))}
    return block


def origin_readings(block: dict) -> dict[str, list[tuple[float, float]]]:
    """{site: [(train period, distance km)]}: Origin's reading of each train it
    has running at a site now, the one the card would show for that train.
    A storm may not take a train Origin reads from somewhere else
    (`stormtrack.SAME_SOURCE_RATIO`)."""

    arrivals = block.get("arrivals") or []
    return {site: [(c["train_period_s"], arrivals[c["arrival"]]["distance_km"])
                   for c in v.get("current", [])]
            for site, v in (block.get("sites") or {}).items()}


def hurricanes_now(data_dir: Path, at: datetime, trains_now: dict,
                   readings: dict | None = None) -> list[dict]:
    """The hurricanes whose swell `forecast.stormtrack` finds arriving at `at`.

    Each is named, with its match, when NHC's best track run forward matches
    an unshadowed buoy's directional energy AS OF `at` (BRIEFING §37c-d). The
    directional field is built only when some storm's band is open at a gate
    buoy now, so a quiet hour costs a file read and no more.
    """

    from . import stormtrack
    from .landpath import load_land
    from .origintracks import load_tracks

    tracks = load_tracks(data_dir, at.year)
    window = timedelta(days=stormtrack.LIVE_DAYS)
    recent = {k: v for k, v in tracks.items() if any(at - window <= f.time <= at for f in v)}
    if not recent:
        return []
    positions = load_coordinates()
    land = load_land(str(data_dir))
    open_now = [b for b in stormtrack.bands(recent, positions, land=land)
                if b.station in stormtrack.GATE_STATIONS and b.fixes
                and any(b.contains(at, f) for f in stormtrack.MODEL_FREQS)]
    if not open_now:
        return []
    fields = {}
    for station in {b.station for b in open_now}:
        try:
            spectra = load_spectra(Path(data_dir) / "spectra" / station)
        except (FileNotFoundError, ValueError):
            continue
        fields[station] = stormtrack.Field([s for s in spectra if at - window <= s.time <= at])
    storms = {b.storm for b in open_now}
    return stormtrack.live({k: recent[k] for k in storms}, fields, at, positions,
                           trains_now, land, readings=readings)


def write(reading: Now, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(asdict(reading), indent=1), encoding="utf-8")


def format_table(reading: Now) -> str:
    lines = []
    if reading.observed_utc:
        flag = "  ** STALE **" if reading.stale else ""
        lines.append(f"Coronado now — observed spectrum at {reading.station_name} "
                     f"({reading.station})")
        lines.append(f"  {reading.observed_utc}, {reading.age_hours:.1f} h old{flag}")
    else:
        lines.append("Coronado now — no spectrum available")
    lines.append("")
    for warning in reading.warnings:
        lines.append(f"  ! {warning}")
    if reading.warnings:
        lines.append("")

    if reading.buoy:
        b = reading.buoy
        lines.append(f"the buoy itself:  Hs {fmt_height(b['hs_m'])}, peak {b['peak_period_s']} s "
                     f"from {b['peak_direction_deg']}°  ({b['frequency_bins']} bins)")
    wind = reading.wind
    if wind.measured:
        lines.append(f"wind  {wind.from_deg:.0f}° at {fmt_speed(wind.speed_kt)}   "
                     f"{wind.station_name} ({wind.station}), {wind.observed_utc}")
    tide = reading.tide
    if tide.height_m is not None:
        lines.append(f"tide  {fmt_height(tide.height_m)} at the {reading.tide_site}, MEASURED at "
                     f"{reading.tide_station_name} ({reading.tide_station}), {tide.observed_utc}")
        if tide.motion:
            lines.append(f"      {tide.motion} over the last {tiderate.WINDOW_MIN} min, "
                         f"{tide.rate_m_h:+.2f} m/h at the coast"
                         + (f" (slack: {tide.motion_why})" if tide.motion == tiderate.SLACK else ""))
    lines.append("")

    if reading.buoy.get("trains"):
        lines.append("swell trains at the buoy:")
        for t in reading.buoy["trains"]:
            lines.append(f"    {fmt_height(t['hs_m']):>16s}  {t['period_s']:5.1f} s  "
                         f"from {t['from_deg']:3}°  {('(wind sea, let go)' if t.get('wind_sea_let_go') else '(wind sea)') if t['wind_sea'] else ''}")
        lines.append("")

    lines.append(f"{'break':10s} {'breaking':>16s} {'window Hs':>16s} {'peak T':>7s} {'from':>6s}  wind")
    for entry in reading.breaks:
        # "Coronado Central Beach - north break" truncates to an identical
        # prefix for all three, which is the one thing the table must not do.
        label = entry.name.split("—")[-1].replace("break", "").strip() or entry.id
        sense = ""
        if entry.wind_offshore is not None:
            sense = ("offshore" if entry.wind_offshore > 0.3
                     else "onshore" if entry.wind_offshore < -0.3 else "cross")
        near = fmt_height(entry.hs_nearshore_m) if entry.hs_nearshore_m is not None else "—"
        lines.append(
            f"{label:10s} {near:>16s} {fmt_height(entry.hs_in_window_m):>16s} "
            f"{entry.peak_period_s or 0:6.1f}s "
            f"{entry.peak_direction_deg or 0:5.0f}°  {sense}"
        )
    arrivals = reading.origin.get("arrivals") or []
    if arrivals:
        lines += ["", "origin, read backwards off the spectrum (forecast.origin):"]
        for site, got in (reading.origin.get("sites") or {}).items():
            for c in got.get("current", []):
                a = arrivals[c["arrival"]]
                place = (f"{a['region']}, {a['bearing_deg']}° (at {a['bearing_from']})"
                         if a.get("region") else "no bearing")
                lines.append(f"    {site:16s} {c['train_period_s']:5.1f} s  "
                             f"{fmt_distance(a['distance_km'])}, {place}, "
                             f"{a['hours_read']:.0f} h read")
            if not got.get("current"):
                last = arrivals[got["last"]]["first_utc"] if got.get("last") is not None else "none"
                lines.append(f"    {site:16s} nothing readable now; last {last}")
    lines += [
        "",
        "Observed at a buoy 29 km offshore and carried over the seabed to where it breaks",
        "off each break (the 5 m figure when there is no current tide). A significant",
        "height, not a surf height, and never measured at the beach.",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)

    reading = build(data_dir=args.data_dir)
    print(format_table(reading))

    out = args.out or (Path(args.data_dir) / "live" / "now.json")
    write(reading, out)
    print(f"\nWrote {out}")
    return 0 if reading.usable else 1


if __name__ == "__main__":
    sys.exit(main())

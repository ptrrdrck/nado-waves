"""The LIVE tab's Briefing: the swell, the conditions and the day's tides.

    python -m forecast.briefing                  # build; data/live/briefing.json
    python -m forecast.briefing --record BUILT   # keep it if it changed (the workflow's)

Owner's request, 2026-10-16, reshaped 2026-10-17 and again 2026-10-22: a
short read in a fold above the LIVE cards. Built every collection; it
UPDATES only when what it says about the swell or the tide changes, or
NWS's alerts do:

- **Alerts** (owner's request and calls, 2026-10-24): NWS's coast and ocean
  alerts in force at the build, a line each above the swell --
  "Coastal Flood Warning until 2 PM Sun" -- then those issued that start
  later, "High Surf Advisory from 1 PM Wed until 4 AM Fri" (owner's call,
  2026-11-25), its name linking to NWS's page, tapped when NWS issued it
  and last moved its end (`forecast.alerts`, from `data/alerts/`). One that is issued, changes its
  words or ends is an update; one that starts is kept, not announced.
- **Swell** (owner's wording and calls, 2026-10-23), a summary of two
  sources that are never matched to each other. The beach, from 46232's
  chain: "3–4 ft (0.9–1.2 m)", the breaking height at the three breaks,
  lowest to highest in whole feet, "4–6+ ft" when the biggest is under
  half a foot over its top (`_RANGE`); then, a line each, the swell trains
  of all three breaks at ≥ `MIX_SHARE` of the biggest one anywhere, one a
  train at 46232, so one swell read at two breaks is one line
  (`listed_trains`, `forecast.trainmatch`; owner's call, 2026-10-24) --
  "SSW at 13.3 s, building.", each its offshore heading as its row names it
  (never its 5 m one), its period, and its status: its band at 46232 over the last day
  (`train_trend`). Offshore, at 46047: each west or
  north-west swell found by its rise and said for as long as Tanner Bank
  still holds it (`upstream_story`), due at 46232 and the breaks by
  deep-water speed (`forecast.upstreamlag`, BRIEFING §43), each line in
  plain words opening on its point, its trend said as offshore's: "W 10–12 s,
  building offshore; due at Point Loma South around 1:33 PM, and at the
  breaks 39–53 min later." -- the next of its bands not yet at the breaks
  (`next_band`), and gone once the last has passed (owner's wording and
  calls, 2026-10-23 and -24), a signal mark beside it on the page. Each
  sentence is a line of its own.
- **Conditions**, refreshed every collection without counting as an
  update: the water temperature at a Coronado hub's receiver, Center's
  first, yesterday's as the lab loads it nightly (`HUB_WATER_FRESH_H`;
  owner's call, 2026-10-29, BRIEFING §47), else 46232's
  (`WATER_FRESH_H`), never a blend of the two, one sentence with its
  week's trend (`water_trend`) and, unless it is a hub's, whether the hubs
  are out of the water or when they last read, and what (`water_hubs`;
  owner's request, 2026-12-27); after a hub's, 46232's own reading too
  (`water_buoy`; owner's request, 2026-12-28); KNZY's air
  temperature, humidity and pressure, and rain — the last hour's and the
  rolling 24 hours', both shown when either is above zero, neither when
  not. Each but the water with an arrow against an earlier reading and a
  sparkline of its recent readings (`trends`; owner's calls, 2026-10-23).
- **Tides**: the day's predicted turns, AM / PM, with the gauge's measured
  departure as the card's turns carry it, and the day's curve the page
  draws them on (`tide_story`; owner's choices, 2026-10-23).
- **Water quality** (owner's request, 2026-10-30; BRIEFING §48): the County
  of San Diego's status at each break's station as its map draws it, the
  event in force behind it with the county's own issue and lift times, and
  the station's newest sample (`water_quality_story`, from
  collector.beachwater's archive). A status read more than `WQ_FRESH_H`
  ago is withheld; a sample is dated and stands.

An update is a change in the words the page prints for the alerts, the
swell, the tides or the water quality (`briefingwording.render_issue`,
Node, the page's own code), so a change below the page's precision is no
update. Each update is kept in
`data/briefings/YYYY-MM.jsonl`, append-only, with the conditions of that
moment and what it changed (`changes`); only a change the line names is
ANNOUNCED, a new time and the dot (owner's calls, 2026-11-01), and the rest
are kept with `announced` false; the page shows the newest build with the newest update's time, and
a green dot until the reader has opened the fold since.

**Never the model.** GFS-Wave and its ensemble are the Forecast tab's.
Units stay as each source publishes them — metres, °C, and inches for
METAR's precipitation; the page converts and words them
(`app/forecast.html`, `docs/briefing_wording.md`).
"""

from __future__ import annotations

#: Measured for the 2026-10-17 briefing's filling / fading and leader
#: (`forecast.briefingreport`, docs/briefing_thresholds.md), which the
#: briefing no longer says. Kept with their report.
CHANGE_SHARE = 0.15
MIN_SPAN_H = 6
LEAD_MARGIN = 0.05
PERIOD_AHEAD_H = 12

import argparse
import csv
import itertools
import json
import math
import re
import sys
from datetime import datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from collector.common import DEFAULT_DATA_DIR, ISO, utcnow

from .alerts import briefing as nws_alerts

BREAKS = ("coronado_north", "coronado_center", "coronado_south")
UPSTREAM = "46047"
LOCAL_TZ = ZoneInfo("America/Los_Angeles")

#: Where the record lives, one JSONL file a month (Pacific).
RECORD_DIR = "briefings"

#: A KNZY report older than this is not "current".
WIND_FRESH_MIN = 90

#: 46232's water temperature older than this is not "current". Its
#: standard met reports every 30 min. Until 2026-10-31 it reached the
#: archive on collect.yml's throttled schedule (the week to 2026-10-22: a
#: median 2.7 h old, ≤ 6 h 99%), and on 30-31 Oct, with the hubs' water
#: lapsed, that left the row empty twice; since then collect-beach-inputs.yml
#: fetches it every collection (owner's call), so 6 h is an outage.
WATER_FRESH_H = 6.0

#: How far back the line looks for the hubs' last word when the water is not
#: a hub's (owner's call, 2026-10-31).
WATER_LAST_LOOKBACK_D = 30

#: The Water row reads a Coronado hub's receiver first (owner's call,
#: 2026-10-29: 46232's water, 29 km out, is only the fallback), from
#: collector.sharklab's archive. Measured (BRIEFING §47): the receiver's
#: ambient_temperature is the water's at ~1-2 m, +0.6 °C against the lab's
#: AquaMeasure sensors (n = 19,129, the 60 days to 29 Oct 2026) and -0.4 °C
#: against 46232 at Coronado through Sept-Oct. One hub, Center's first
#: (owner's call, same day), each hub's break from its own position.
HUB_BREAK_ORDER = ("coronado_center", "coronado_south")

#: The lab loads each UTC day the next day, so before the next night's load
#: the newest reading is up to ~43 h old (probe runs 8-12, 22-29 Oct). To be
#: re-measured on the archive's first_seen_utc.
HUB_WATER_FRESH_H = 48.0

#: A receiver tilted past this lies on its side on land, where "ambient" is
#: the air (probe run 8: 77-94° on land, 2-19° in the water). Judged an hour
#: at a time, by its middle reading: a wave tips a floating receiver past it
#: for a reading (72 of 83,278 in 2026), and one being carried on land passes
#: under it (20 of 20,338).
HUB_UPRIGHT_DEG = 30.0

#: This many readings in a row at one same tilt (half an hour of them) is a
#: receiver standing on land: over the whole archive to 20 Dec 2026 none
#: afloat gave more than 8, and Center's on 3 Sept gave 55, upright at 21.4°
#: and 27-31 °C.
HUB_STILL_N = 15

#: The hub's position and its receiver's tilt are one moment's evidence when
#: this close; either saying it is on land, it is. Further apart, the newer.
HUB_SAME_H = 3.0

#: THE WEATHER LINE: KNZY's air, humidity, pressure and rain in a sentence or
#: two, under a symbol (owner's design, 2027-01-01, in place of a row each).
#: The rolling precipitation total, and how far back "No rain since" looks.
RAIN_DAY_H = 24
RAIN_LOOKBACK_D = 30
#: KNZY closes each hour at :52. A METAR off it (three since Sept 2026) is not
#: an hour's own, and its precipitation is in the one that is.
ROUTINE_FROM_MIN = 45
#: "Than yesterday" and "a day ago": the report nearest 24 h back, this near.
DAY_MATCH_MIN = 20
#: The symbol's hot: reached on 1.3% of KNZY's hours since 2021, dry on 0.4%
#: and humid by day on 0.4%. In the whole numbers the page shows.
HOT_F, DRY_PCT, HUMID_PCT = 80, 30, 55

#: 46047's rises FIND a swell; its presence keeps it (owner's call,
#: 2026-10-23). A rise is looked for this far back, and the swell is said
#: until Tanner Bank's energy from its sector over all the bands falls
#: below UPSTREAM_GONE_SHARE of its peak since it began (the rise factor of
#: 3, run in reverse); "fading" once under UPSTREAM_FADING_SHARE.
UPSTREAM_LOOKBACK_H = 72.0
UPSTREAM_GONE_SHARE = 1.0 / 3.0
UPSTREAM_FADING_SHARE = 0.5

#: The bands a rise is looked for in: §43's three and 8–10 s (owner's
#: request, 2026-10-23; measured since 2026-12-31, docs/upstream_lag.md
#: §3c). A test pins them to `upstreamlag.BANDS_S`.
UPSTREAM_BANDS_S = ((8.0, 10.0), (10.0, 12.0), (12.0, 14.0), (14.0, 17.0))

#: Rises in a sector's longer bands within this before its newest are one
#: swell (`disperse`): a dispersed swell's long periods lead its short ones,
#: by hours from a near storm and a day or more from a far one.
UPSTREAM_GROUP_H = 24.0

#: The trend words (owner's calls, 2026-10-23), in energy, over the last
#: TREND_H: up by BUILDING_RATIO is "building", down to FADING_RATIO
#: "fading". For each train at the beach, of its band at 46232 smoothed
#: over TREND_H (`train_trend`): else "peaking" when its highest in
#: PEAK_OVER_H came within TREND_H, else "holding". At Tanner Bank:
#: building, else fading under UPSTREAM_FADING_SHARE of the peak, else
#: peaking.
TREND_H = 3.0
BUILDING_RATIO = 1.25
FADING_RATIO = 0.75
PEAK_OVER_H = 24.0
#: A train's day must hold this share of its hours to say "peaking".
PEAK_COVER = 0.75

#: Every swell train at any of the three breaks that holds this share of
#: the biggest one's height is listed, a line each, one a compass point
#: (owner's calls, 2026-10-23: half its height, a quarter of its energy,
#: pooled over the breaks; it was 0.7, beside the lead at the biggest break,
#: from another point only). Never local chop; wind sea since 2026-11-08,
#: when it became the wind's call and not a period's (BRIEFING §51).
MIX_SHARE = 0.5

#: ONE LINE A SWELL (owner's call, 2026-11-28, docs/handoff.md item 30): a
#: row is left unsaid only when a line already said peaks within this ratio
#: of its period and is the same buoy train or within LINE_HEADING_DEG of its
#: heading (`same_swell`). Until then it was one line a buoy train, and at
#: 28 Nov 03Z (run of 27 Nov 15:33Z) Center's 19.0 s row, credited to the
#: 12.7 s train, printed "W at 19.0 s" beside South's 19.0 s row and left
#: South's 12.7 s swell unsaid. Measured (`python -m forecast.trainmatch
#: --lines`), against two known swells with buoy noise (1,140 trials): the
#: headline right 61.9% -> 75.0%, a swell unsaid 37.5% -> 24.0%, said twice
#: 1.1% -> 1.4%, one swell kept to one line 99.2% -> 98.3%. ×1.12 hid fewer
#: (13.3%) but said one clean swell twice 7.5% of the time; not chosen.
LINE_PERIOD_RATIO = 1.25
LINE_HEADING_DEG = 45.0


def _utc(stamp: str | None) -> datetime | None:
    return datetime.strptime(stamp, ISO).replace(tzinfo=timezone.utc) if stamp else None


def _iso(t: datetime | None) -> str | None:
    return t.strftime(ISO) if t else None


def _read(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        return None


# ------------------------------------------------------------------ the record

def record_path(data_dir: Path, built_utc: str) -> Path:
    month = _utc(built_utc).astimezone(LOCAL_TZ).strftime("%Y-%m")
    return Path(data_dir) / RECORD_DIR / f"{month}.jsonl"


def newest(data_dir: Path) -> dict | None:
    """The newest kept line, by when it was built."""

    best = None
    for path in sorted((Path(data_dir) / RECORD_DIR).glob("*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                got = json.loads(line)
                stamp = got.get("built_utc") or got.get("issued_utc")
                if best is None or stamp >= (best.get("built_utc") or best.get("issued_utc")):
                    best = got
    return best


#: A turn's height is news once it has moved this far, 0.1 ft, the last digit
#: the page shows: the departure is re-measured at every reading, and the words
#: as printed would have changed 92 times a day in December 2026. This is 6;
#: the three-day mean before it was 14.
TIDE_NEWS_M = 0.03048


def tide_steady(kept: dict | None, built: dict) -> dict:
    """`built` with the kept line's tide words where no turn still ahead has
    moved `TIDE_NEWS_M` from the height last said for it (`said_m`): the
    turns and the curve are this build's own either way."""

    was, now = (kept or {}).get("tide") or {}, built.get("tide") or {}
    turns, before = now.get("turns") or [], was.get("turns") or []
    if not turns or built.get("update_words") is None:
        return built
    heights = [t["height_m"] for t in turns]
    said = was.get("said_m") or [t["height_m"] for t in before]
    words = ((kept or {}).get("text") or {}).get("tides")
    same = [(t["valid_utc"], t["event"]) for t in turns] == [(t["valid_utc"], t["event"]) for t in before]
    if not (same and words and len(said) == len(heights) and was.get("day") == now.get("day")) or any(
            t["valid_utc"] > (now.get("read_utc") or "") and abs(t["height_m"] - s) >= TIDE_NEWS_M
            for t, s in zip(turns, said)):
        return {**built, "tide": {**now, "said_m": heights}}
    text = {**built["text"], "tides": words}
    return {**built, "tide": {**now, "said_m": said}, "text": text,
            "update_words": text["alerts"] + text["swell"] + text["tides"] + text["water_quality"]}


def settle(kept: dict | None, built: dict) -> tuple[dict, bool]:
    """`built` as the page shows it, and whether the record keeps it: kept
    when its alert, swell, tide or water quality words differ from the newest
    kept line's (a line of the 2026-10-17 design never matches), with what
    they changed (`changes`). An ANNOUNCED update -- a new key and time, and
    the dot -- only when the line names one of them (`SHOWN`), or there is
    nothing to compare (owner's call, 2026-11-01); a change it does not name
    is kept, `announced` false, under the last announced update's key, time
    and words (`said`), while the page shows the build's own words as it
    shows its conditions."""

    built = tide_steady(kept, built)
    words = built.get("update_words")
    last = {"key": kept.get("key"), "updated_utc": kept.get("updated_utc"),
            "said": kept.get("said", kept.get("changes"))} if kept else {}
    if kept is not None and words is not None and kept.get("update_words") == words:
        return {**built, **last}, False
    got = changes(kept, built)
    if kept is not None and not announced(got):
        return {**built, **last, "changes": got, "announced": False}, True
    return {**built, "key": built["built_utc"], "updated_utc": built["built_utc"], "said": got,
            "changes": got, "announced": True}, True


def announced(got: list[dict]) -> bool:
    """Whether changes are an update the reader is told of: one the line
    names, or none to compare against."""

    return any(c["kind"] in SHOWN or c["kind"] in ("first", "unknown") for c in got)


# ------------------------------------------------------------------ what changed

#: What an update changed, as its kinds (owner's calls, 2026-11-01): every
#: kind is kept with the line, so the record can be filtered by it, and the
#: page's line names these, in this order, as many as fit, then "+N". A
#: change none of them names is no update (`settle`): kept, never said --
#: the range only widening or narrowing (`surf.range`), a new sample
#: (`water.sample`), the county's lift time set, moved or cleared under a
#: status that held (`water.lift`), an offshore line's due time (`offshore.changed.due`),
#: the day's turn times (`tide.turns`), the same trains in a new order
#: (`swell.order`), an alert still to start that has started
#: (`alert.started`), one whose start was moved and is still ahead
#: (`alert.moved`), the same alerts in a new order (`alert.order`: NWS's
#: reissue at 12:23Z on 19 Dec moved one, and the order kept since 2026-12-19,
#: in force longest first through every reissue, `alerts.in_force`, moved it
#: back), a wind sea the wind let go of or took up again
#: (`swell.driven`, also when it moved: the shift is said, the italic on its
#: own line shows the rest), the same trains in the page's new words
#: (`swell.wording`: a let-go wind sea's " (no longer driven)" became
#: " (no longer driven by the offshore wind)" on 2026-12-02), and a section
#: whose words changed in a way none of these names (`<section>.other`).
SHOWN = ("alert.new", "alert.extended", "alert.shortened", "alert.ended", "water.status",
         "swell.dark", "swell.back", "surf.up", "surf.down", "swell.new", "swell.dropped",
         "swell.shifted", "swell.status", "swell.sea", "offshore.new", "offshore.passed", "offshore.changed.band",
         "offshore.changed.trend", "tide.day", "tide.heights")

#: The compass points the page names a heading by, in order round the circle.
POINTS = ("N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW")
#: A train whose point moved one step and whose period moved at most one of
#: 46232's frequency bins (0.005 Hz) is the same train read across a
#: boundary, "SW now WSW"; past either, one train dropped and another came.
#: Measured on the record to 1 Nov: of 100 unmatched old/new pairs, 25 kept
#: the period and moved one point, all a heading across a sector edge.
SHIFT_STEPS, SHIFT_HZ = 1, 0.0051
#: 46232's frequency bands (Hz), as its archive's header lists them
#: (data/spectra/46232/): 0.005 Hz apart below 0.1 Hz, 0.01 Hz above. A wind
#: sea moves one of THESE (`_moved_one`): `SHIFT_HZ` is one band only below 0.1 Hz,
#: so under 10 s it admits no move but the same period, and no wind sea could
#: be "SW wind sea now WSW" unless its period held (item 37, 2026-12-02: 8
#: updates on the record read as one dropped and one new).
BANDS_46232_HZ = (tuple(round(0.025 + 0.005 * k, 3) for k in range(15)) + (0.101,)
                  + tuple(round(0.11 + 0.01 * k, 2) for k in range(48)))

#: The headline's range, its top with the page's "+" when the biggest card
#: is under half a foot over it (`feetRange`, owner's call, 2026-12-19):
#: "4–6+ ft". Read without it, a "+" headline would be no range at all and
#: every one a `swell.dark`.
_RANGE = re.compile(r"(\d+)–(\d+)(\+?) ft")
_TRAIN = re.compile(r"^(?:([NESW]{1,3}) )?[Aa]t ([\d.]+) s(?:, (\w+))?\.$")
_OFF = re.compile(r"^([NESW]{1,3}) ([\d–]+) s, (?:(\w+) )?offshore; (due at .*)$")
#: A wind sea's line, driven or let go (`forecast.windsea`; the page's
#: visually hidden " (no longer driven by the offshore wind)",
#: docs/briefing_wording.md WS2 -- " (no longer driven)" until 2026-12-02,
#: and the record is never rewritten, so both are read).
#: Read with `_TRAIN`'s lines into one list of trains (`_trains`), each
#: wind sea tagged with its `sea`, "driven" or "let go" (item 37, owner's
#: calls, 2026-12-02).
_WIND_SEA = re.compile(r"^([NESW]{1,3}) wind sea( \(no longer driven(?: by the offshore wind)?\))? "
                       r"at ([\d.]+) s(?:, (\w+))?\.$")


def changes(kept: dict | None, built: dict) -> list[dict]:
    """What `built` changed against the kept update before it, each a
    `{"kind": ...}` with what the page needs to say it, the shown kinds
    first in `SHOWN`'s order. Read off the page's own words, which are what
    decide an update; NWS's alerts and the county's statuses off the build."""

    if built.get("update_words") is None:
        return [{"kind": "unknown"}]
    if kept is None or kept.get("update_words") is None:
        return [{"kind": "first"}]
    a, b = kept.get("text") or {}, built.get("text") or {}
    out = []
    if a.get("alerts") != b.get("alerts"):
        named = _alert_changes(kept.get("alerts") or [], built.get("alerts") or [],
                               kept.get("built_utc"), built.get("built_utc"))
        if not named and sorted(a.get("alerts") or []) == sorted(b.get("alerts") or []):
            named = [{"kind": "alert.order"}]   # the same alerts' lines in a new order
        out += named or [{"kind": "alert.other"}]
    if a.get("water_quality") != b.get("water_quality"):
        out += _water_changes(kept.get("water_quality") or {}, built.get("water_quality") or {},
                              kept.get("built_utc"), built.get("built_utc")) or [{"kind": "water.other"}]
    if a.get("swell") != b.get("swell"):
        out += _swell_changes(a.get("swell") or [], b.get("swell") or []) or [{"kind": "swell.other"}]
    if a.get("tides") != b.get("tides"):
        out.append(_tide_change(kept, built, a.get("tides") or [], b.get("tides") or []))
    rank = {k: i for i, k in enumerate(SHOWN)}
    return sorted(out, key=lambda c: rank.get(c["kind"], len(SHOWN)))


def _alert_changes(old: list, new: list, old_at: str | None = None, new_at: str | None = None) -> list[dict]:
    """An alert issued is new whether in force or still to start; one that
    was still to start at the kept update and is in force at this build has
    started (`alert.started`, kept and not announced: its start was on the
    line since it was issued, 2026-11-25). One whose start changed and is
    still ahead of this build was moved (`alert.moved`, kept and not announced):
    in force at the kept update, as the Coastal Flood Advisory put back to 4 PM
    on 2026-12-31 was, or still to start then too."""

    was, now = {a.get("event"): a for a in old}, {a.get("event"): a for a in new}
    out = [{"kind": "alert.new", "event": e} for e in now if e not in was]
    for e in now:
        if e in was and now[e].get("ends_utc") != was[e].get("ends_utc"):
            later = (now[e].get("ends_utc") or "9") > (was[e].get("ends_utc") or "9")
            out.append({"kind": "alert.extended" if later else "alert.shortened", "event": e})
        if (e in was and old_at and new_at and (was[e].get("start_utc") or "") > old_at
                and (now[e].get("start_utc") or "~") <= new_at):
            out.append({"kind": "alert.started", "event": e})
        if (e in was and new_at and now[e].get("start_utc") != was[e].get("start_utc")
                and (now[e].get("start_utc") or "") > new_at):
            out.append({"kind": "alert.moved", "event": e})
    return out + [{"kind": "alert.ended", "event": e} for e in was if e not in now]


def _water_status(w: dict) -> dict:
    """Each break's status as the line shows it: none past `WQ_FRESH_H`."""

    return {r.get("id"): (r.get("status") if w.get("fresh") else None) for r in w.get("breaks") or []}


def _water_lift(w: dict, built_utc: str | None) -> dict:
    """Each break's lift time as the line says it, "until 5 PM Thu": its
    event's `lifted_utc` while that lies after the build, as the page reads
    it, and none past `WQ_FRESH_H`."""

    out = {}
    for r in w.get("breaks") or []:
        lift = (r.get("event") or {}).get("lifted_utc")
        out[r.get("id")] = lift if (w.get("fresh") and lift and built_utc and lift > built_utc) else None
    return out


def _water_changes(old: dict, new: dict, old_utc: str | None = None, new_utc: str | None = None) -> list[dict]:
    out = []
    was, now = _water_status(old), _water_status(new)
    for brk in now:
        if brk in was and was[brk] != now[brk]:
            out.append({"kind": "water.status", "break": brk, "from": was[brk], "to": now[brk]})
    # The county's lift time under a status that held (2026-11-20: set at
    # 00:38Z, cleared at 01:07Z as a new Advisory took over); a status change
    # already explains its own.
    lift_was, lift_now = _water_lift(old, old_utc), _water_lift(new, new_utc)
    for brk in now:
        if brk in was and was[brk] == now[brk] and lift_was.get(brk) != lift_now[brk]:
            out.append({"kind": "water.lift", "break": brk, "from": lift_was.get(brk), "to": lift_now[brk]})
    samples = {r.get("id"): r.get("sample") for r in old.get("breaks") or []}
    for r in new.get("breaks") or []:
        s, t = samples.get(r.get("id")), r.get("sample")
        if t and (not s or (s.get("date"), s.get("time")) != (t.get("date"), t.get("time"))):
            out.append({"kind": "water.sample", "break": r.get("id"), "date": t.get("date")})
    return out


def _swell_changes(old: list[str], new: list[str]) -> list[dict]:
    ra, rb = (_RANGE.search(old[0]) if old else None), (_RANGE.search(new[0]) if new else None)
    if not rb:
        return [{"kind": "swell.dark"}] if ra else []
    if not ra:
        return [{"kind": "swell.back"}]
    out = []
    lo, hi = int(ra[1]), int(ra[2])
    lo2, hi2 = int(rb[1]), int(rb[2])
    # A "+" sits half a foot over its number, so 6 < 6+ < 7: "4–6 ft" to
    # "4–6+ ft" is the surf up, and the record says which end had one.
    top, top2 = hi + 0.5 * bool(ra[3]), hi2 + 0.5 * bool(rb[3])
    if (lo, top) != (lo2, top2):
        kind = "surf.up" if lo2 >= lo and top2 >= top else "surf.down" if lo2 <= lo and top2 <= top else "surf.range"
        out.append({"kind": kind, "from": [lo, hi], "to": [lo2, hi2],
                    **({"from_plus": True} if ra[3] else {}), **({"to_plus": True} if rb[3] else {})})
    trains = [_trains(lines[1:]) for lines in (old, new)]
    out += _train_changes(*trains)
    out += _offshore_changes([m.groups() for m in map(_OFF.match, old[1:]) if m],
                             [m.groups() for m in map(_OFF.match, new[1:]) if m])
    if not out and trains[0] != trains[1] and sorted(trains[0]) == sorted(trains[1]):
        out.append({"kind": "swell.order"})     # the same trains, the biggest first in a new order
    if not out and _said(old[1:]) == _said(new[1:]):
        out.append({"kind": "swell.wording"})   # the same trains, said in the page's new words
    return out


def _train(line: str) -> tuple | None:
    """A train line as (point, period, status, sea): `sea` "" for a swell,
    "driven" or "let go" for a wind sea; None for any other line."""

    if m := _TRAIN.match(line):
        return (m[1], m[2], m[3], "")
    if m := _WIND_SEA.match(line):
        return (m[1], m[3], m[4], "let go" if m[2] else "driven")
    return None


def _trains(lines: list[str]) -> list[tuple]:
    return [t for t in map(_train, lines) if t]


def _said(lines: list[str]) -> list:
    """What a swell block's lines say, its words aside: each train as
    `_train` reads it, any other line as it stands."""

    return [_train(s) or s for s in lines]


def _steps(p: str | None, q: str | None) -> int:
    if p not in POINTS or q not in POINTS:
        return 99
    d = abs(POINTS.index(p) - POINTS.index(q)) % len(POINTS)
    return min(d, len(POINTS) - d)


def _band(period: str) -> int:
    """The 46232 band a period the page printed stands for."""

    f = 1 / float(period)
    return min(range(len(BANDS_46232_HZ)), key=lambda i: abs(BANDS_46232_HZ[i] - f))


def _moved_one(o: tuple, n: tuple) -> bool:
    """One point and one band apart: a swell's band by `SHIFT_HZ`, as
    measured on the record to 1 Nov; a wind sea's by 46232's own bands."""

    if _steps(o[0], n[0]) > SHIFT_STEPS:
        return False
    if o[3] or n[3]:
        return abs(_band(o[1]) - _band(n[1])) <= 1
    return abs(1 / float(o[1]) - 1 / float(n[1])) <= SHIFT_HZ


def _train_changes(old: list[tuple], new: list[tuple]) -> list[dict]:
    """Old and new train lines paired: a swell with a swell and a wind sea
    with a wind sea on the same point (the nearest period), then across one
    point and one band (`_moved_one`); then a swell and a wind sea on the same
    point and the same period, one train whose tag came or went
    (`swell.sea`). Nothing follows a train between spectra, so anything
    further apart is one dropped and one new (item 37, owner's calls,
    2026-12-02)."""

    left, pairs, fresh = list(old), [], list(new)
    like = lambda o, n: bool(o[3]) == bool(n[3])     # noqa: E731
    for n in list(fresh):
        same = [o for o in left if o[0] == n[0] and like(o, n)]
        if same:
            o = min(same, key=lambda o: abs(float(o[1]) - float(n[1])))
            left.remove(o)
            fresh.remove(n)
            pairs.append((o, n))
    for n in list(fresh):
        near = [o for o in left if like(o, n) and _moved_one(o, n)]
        if near:
            o = min(near, key=lambda o: abs(1 / float(o[1]) - 1 / float(n[1])))
            left.remove(o)
            fresh.remove(n)
            pairs.append((o, n))
    for n in list(fresh):
        tagged = [o for o in left if (o[0], o[1]) == (n[0], n[1])]
        if tagged:
            left.remove(tagged[0])
            fresh.remove(n)
            pairs.append((tagged[0], n))

    def sea(t: tuple) -> dict:
        return {"sea": t[3]} if t[3] else {}

    out = [{"kind": "swell.new", "point": n[0], "period_s": float(n[1]), **sea(n)} for n in fresh]
    out += [{"kind": "swell.dropped", "point": o[0], "period_s": float(o[1]), **sea(o)} for o in left]
    # A train's shift and its status are tagged with the pair they came
    # from (`train`, its place in the new lines), so the page says them as
    # one, "SSW now SW holding" (owner's request, 2026-11-02): the status is
    # read on the train's own band, which moves when the train does, so the
    # two come together often (70 of 159 shifts, 25 Oct to 2 Nov). A wind
    # sea's are said by the name it had, "SW wind sea now WSW".
    for o, n in pairs:
        train = new.index(n)
        if (o[0], o[1]) != (n[0], n[1]):
            c = {"kind": "swell.shifted", "point": o[0], "period_s": float(o[1]), "train": train, **sea(o)}
            if n[0] != o[0]:
                c["to_point"] = n[0]
            if n[1] != o[1]:
                c["to_period_s"] = float(n[1])
            out.append(c)
        if bool(o[3]) != bool(n[3]):
            out.append({"kind": "swell.sea", "point": n[0], "period_s": float(n[1]),
                        "from": o[3] or "swell", "to": n[3] or "swell", "train": train})
        elif o[3] != n[3]:
            # Driven or let go: kept, never announced. 46086's wind can sit
            # on the wave-age line for hours -- 1 Dec 2026, 11-14 m/s from
            # 140-170° against a 6.7 s SW sea, the label flipping at 18:38Z,
            # 18:49Z and 19:09Z -- so announcing it would set the dot each
            # collection. With a shift, the shift is said.
            out.append({"kind": "swell.driven", "point": n[0], "period_s": float(n[1]),
                        "from": o[3], "to": n[3], "train": train})
        if o[2] != n[2]:
            out.append({"kind": "swell.status", "point": n[0], "period_s": float(n[1]), "from": o[2], "to": n[2],
                        "train": train, **sea(n)})
    return out


def _offshore_changes(old: list[tuple], new: list[tuple]) -> list[dict]:
    was = {o[0]: o for o in old}
    out = []
    for n in new:
        o = was.pop(n[0], None)
        if o is None:
            out.append({"kind": "offshore.new", "point": n[0]})
            continue
        for i, part in ((1, "band"), (3, "due"), (2, "trend")):
            if o[i] != n[i]:
                out.append({"kind": f"offshore.changed.{part}", "point": n[0], "from": o[i], "to": n[i]})
    return out + [{"kind": "offshore.passed", "point": p} for p in was]


def _tide_change(kept: dict, built: dict, old: list[str], new: list[str]) -> dict:
    if (kept.get("tide") or {}).get("day") != (built.get("tide") or {}).get("day"):
        return {"kind": "tide.day"}
    bare = lambda lines: [re.sub(r"[-\u2212]?[\d.]+ ft \([-\u2212]?[\d.]+ m\)", "", s) for s in lines]  # noqa: E731
    return {"kind": "tide.heights" if bare(old) == bare(new) else "tide.turns"}


def append(data_dir: Path, line: dict) -> None:
    path = record_path(data_dir, line["built_utc"])
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(line, separators=(",", ":"), ensure_ascii=False) + "\n")


# ------------------------------------------------------------------ conditions

#: METAR's present-weather precipitation, by what the page calls it.
PRECIP_KINDS = (("TS", "thunder"), ("SH", "showers"), ("DZ", "drizzle"), ("RA", "rain"),
                ("SN", "snow"), ("GR", "hail"), ("GS", "hail"), ("UP", "precipitation"))


#: Sky cover, least first: a report's is the most of its layers.
SKY_COVER = ("CLR", "FEW", "SCT", "BKN", "OVC", "VV")


def parse_metar(raw: str) -> dict:
    """What the briefing reads from one KNZY report: temperature and
    dewpoint (°C, the RMK T group's tenths where it is there), the hour's
    precipitation (RMK P group, hundredths of an inch, routine reports only;
    a special's is the hour's so far, `so_far_in`), the station's own totals
    over the 3 or 6 hours and the 24 to a report (`period_in`, `day_in`) and
    whether its gauge was working; the kinds of precipitation in present
    weather, what of it is `falling` and how hard; fog; the sky's greatest
    cover; and the altimeter setting (the body's A group, inHg as METAR
    publishes it)."""

    out = {"air_c": None, "dew_c": None, "precip_in": None, "kinds": [], "altimeter_inhg": None,
           "so_far_in": None, "period_in": None, "day_in": None, "gauge": True,
           "falling": None, "fog": False, "sky": None}
    body, _, rmk = raw.partition(" RMK ")
    alt = re.search(r"\sA(\d{4})\b", body)
    if alt:
        out["altimeter_inhg"] = int(alt.group(1)) / 100
    exact = re.search(r"\bT([01])(\d{3})([01])(\d{3})\b", rmk)
    if exact:
        sign = lambda s: -1 if s == "1" else 1
        out["air_c"] = sign(exact.group(1)) * int(exact.group(2)) / 10
        out["dew_c"] = sign(exact.group(3)) * int(exact.group(4)) / 10
    else:
        main = re.search(r"\s(M?\d{2})/(M?\d{2})?\s", body + " ")
        if main:
            num = lambda s: -int(s[1:]) if s.startswith("M") else int(s)
            out["air_c"] = num(main.group(1))
            out["dew_c"] = num(main.group(2)) if main.group(2) else None
    hourly = re.search(r"\bP(\d{4})\b", rmk)
    if hourly:
        out["so_far_in" if raw.startswith("SPECI") else "precip_in"] = int(hourly.group(1)) / 100
    for key, group in (("period_in", 6), ("day_in", 7)):
        total = re.search(rf"(?:^|\s){group}(\d{{4}})\b", rmk)
        if total:
            out[key] = int(total.group(1)) / 100
    out["gauge"] = not re.search(r"\bPNO\b", rmk)
    out["sky"] = max((("CLR" if c == "SKC" else c) for c in
                      re.findall(r"\s(SKC|CLR|FEW|SCT|BKN|OVC|VV)(?=\d{3}|\s|$)", body)),
                     key=SKY_COVER.index, default=None)
    for token in body.split()[2:]:
        bare = token.lstrip("+-")
        if re.fullmatch(r"(MI|BC|PR|FZ)?FG", bare):
            out["fog"] = True
        if bare.startswith("VC") or not re.fullmatch(r"(TS|SH)?(RA|DZ|SN|GR|GS|UP)+|TS", bare):
            continue
        for code, kind in PRECIP_KINDS:
            if code in bare and kind not in out["kinds"]:
                out["kinds"].append(kind)
        if out["falling"] is None and bare != "TS":
            out["falling"] = {"kind": next(k for k in ("hail", "snow", "rain", "drizzle", "precipitation")
                                           if k in out["kinds"]),
                              "how": {"-": "light", "+": "heavy"}.get(token[0])}
    return out


def humidity(air_c: float, dew_c: float) -> float:
    """Relative humidity in percent from temperature and dewpoint (Magnus,
    Alduchov & Eskridge's constants)."""

    f = lambda t: math.exp(17.625 * t / (243.04 + t))
    return 100.0 * f(dew_c) / f(air_c)


def _knzy_reports(data_dir: Path, start: datetime, end: datetime) -> list[tuple[datetime, str, dict]]:
    path = Path(data_dir) / "wind" / "KNZY.csv"
    rows = []
    if path.exists():
        with path.open(newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                t = _utc(row["observed_utc"])
                if start < t <= end and row.get("raw"):
                    rows.append((t, row["raw"], parse_metar(row["raw"])))
    rows.sort(key=lambda r: r[0])
    return rows


def _air(t: datetime, m: dict) -> dict:
    return {"air_c": m["air_c"], "dew_c": m["dew_c"],
            "humidity_pct": round(humidity(m["air_c"], m["dew_c"]), 1) if m["dew_c"] is not None else None,
            "observed_utc": _iso(t)}


def weather_now(data_dir: Path, at: datetime) -> dict:
    """The weather line's: KNZY's newest report's air, and the same time
    yesterday's (`day`); the newest routine report's altimeter setting, and
    that of a day before (`pressure_day`); the rain (`rain_story`); the sky;
    and the symbol. None of it from a report past WIND_FRESH_MIN, and a
    reading that is missing is None."""

    out = {"station": "KNZY", "air_c": None, "dew_c": None, "humidity_pct": None, "observed_utc": None,
           "day": None, "pressure_inhg": None, "pressure_utc": None, "pressure_day": None,
           "rain": None, "sky": None, "fog": False, "thunder": False, "symbol": None}
    start = at - timedelta(days=RAIN_LOOKBACK_D + 1)
    reports = _knzy_reports(data_dir, start, at)
    if not reports or at - reports[-1][0] > timedelta(minutes=WIND_FRESH_MIN):
        return out
    fresh = lambda t: at - t <= timedelta(minutes=WIND_FRESH_MIN)
    newest, _, sky = reports[-1]
    out.update(observed_utc=_iso(newest), rain=rain_story(reports, start), sky=sky["sky"], fog=sky["fog"],
               thunder="thunder" in sky["kinds"])
    airs = [(t, m) for t, _, m in reports if m["air_c"] is not None]
    if airs and fresh(airs[-1][0]):
        out.update(_air(*airs[-1]))
        was = _near(airs, airs[-1][0] - timedelta(hours=24), DAY_MATCH_MIN)
        out["day"] = _air(*was) if was else None
    alts = [(t, m["altimeter_inhg"]) for t, raw, m in reports
            if not raw.startswith("SPECI") and m["altimeter_inhg"] is not None]
    if alts and fresh(alts[-1][0]):
        out.update(pressure_inhg=alts[-1][1], pressure_utc=_iso(alts[-1][0]))
        was = _near(alts, alts[-1][0] - timedelta(hours=24), DAY_MATCH_MIN)
        out["pressure_day"] = {"inhg": was[1], "observed_utc": _iso(was[0])} if was else None
    out["symbol"] = weather_symbol(sky, out["air_c"], out["humidity_pct"], _sun_up(newest))
    return out


def rain_story(reports: list[tuple[datetime, str, dict]], start: datetime) -> dict:
    """The rain in these reports, which reach back to `start`: what is
    `falling` in the newest; the newest hour's (`hour_in`) and the last
    `RAIN_DAY_H` hours' inches; and the end of the last hour that had any
    (`last_utc`), a trace (reported, too little to measure) being some.

    About one hour in seventeen is missing from the archive (142 of 2,524, 18
    Sept 2026 to 1 Jan 2027). The station's own totals, every 3, 6 and 24 h,
    say what fell in most of them: they matched the hourly reports on all of
    those with no hour missing, and held rain no hourly report did on 7 of 21
    wet days, 0.14 in on 23 Nov. What a total holds beyond its hours' reports goes to
    the last hour missing from it. `unread_h` is the hours neither covers,
    over the day, or since the last rain when that is longer ago."""

    hour = timedelta(hours=1)
    ends = lambda t: (t + hour).replace(minute=0, second=0, microsecond=0)
    fell, routine = {}, {}
    for t, raw, m in reports:
        if not raw.startswith("SPECI") and t.minute >= ROUTINE_FROM_MIN:
            routine[ends(t)] = m
        if m["so_far_in"] is not None or m["falling"]:
            fell[ends(t)] = max(fell.get(ends(t), 0.0), m["so_far_in"] or 0.0)
    for h, m in routine.items():
        if m["precip_in"] is not None:
            fell[h] = m["precip_in"]
    read = {h for h, m in routine.items() if m["gauge"]}
    known = set(read)
    for span_h, key in ((6, "period_in"), (24, "day_in")):
        for h in sorted(read):
            hours = [h - k * hour for k in range(3 if h.hour % 6 == 3 else span_h)]
            if h.hour % (3 if span_h == 6 else 24) != (0 if span_h == 6 else 12) or hours[-1] - hour < start:
                continue
            missing, total = [x for x in hours if x not in known], routine[h][key]
            known.update(hours)                       # no total in the report: none fell
            if missing and total is not None:
                rest = round(total - sum(fell.get(x, 0.0) for x in hours), 2)
                if rest > 0 or not any(x in fell for x in hours):
                    fell[missing[0]] = round(fell.get(missing[0], 0.0) + max(rest, 0.0), 2)
    newest = max(routine, default=None)
    end = max([*routine, *fell], default=ends(reports[-1][0]))
    day_ago, first = end - RAIN_DAY_H * hour, ends(max(start, reports[0][0]))
    last = max(fell, default=None)
    since = max(first, min(last or first, day_ago))
    after = [since + k * hour for k in range(1, int((end - since) / hour) + 1)]
    return {"falling": reports[-1][2]["falling"],
            "hour_in": fell.get(newest, 0.0) if newest in read and newest >= end - hour else None,
            "day_in": round(sum((v for h, v in fell.items() if h > day_ago), 0.0), 2),
            "last_utc": _iso(last) if last else None,
            "lookback_d": min(RAIN_LOOKBACK_D, round((end - first) / (24 * hour))),
            "unread_h": sum(h not in known and (h in routine or h <= reports[-1][0]) for h in after)}


def _sun_up(t: datetime) -> bool:
    from .daylight import sunrise, sunset

    day = t.astimezone(LOCAL_TZ).date()
    return sunrise(day) <= t < sunset(day)


def weather_symbol(report: dict, air_c: float | None, humidity_pct: float | None, sun_up: bool) -> str | None:
    """The weather line's symbol (owner's pick of ten, 2027-01-01): the first
    that holds of the newest report. None where it gives no sky: never a
    guess. CLR is the ceilometer's, no cloud under 12,000 ft."""

    whole = lambda v: math.floor(v + 0.5)             # as the page rounds
    hot = air_c is not None and humidity_pct is not None and whole(air_c * 9 / 5 + 32) >= HOT_F
    if "thunder" in report["kinds"]:
        return "thunder"
    if report["falling"]:
        return "rain"
    if report["fog"]:
        return "fog"
    if hot and whole(humidity_pct) < DRY_PCT:
        return "hot_dry"
    if hot and sun_up and whole(humidity_pct) >= HUMID_PCT:
        return "hot_humid"
    if report["sky"] is None:
        return None
    if report["sky"] in ("BKN", "OVC", "VV"):
        return "cloudy"
    return ("partly_" if report["sky"] == "SCT" else "clear_") + ("day" if sun_up else "night")


def water_now(data_dir: Path, at: datetime) -> dict | None:
    """The Water row's reading: a Coronado hub's receiver, Center's first,
    else 46232's standard met. Never a blend: the reading and its trend are
    one source's."""

    return hub_water_now(data_dir, at) or buoy_water_now(data_dir, at)


def _hubs(data_dir: Path) -> list[tuple[str, str, dict]]:
    """(break, hub, what hubs.json says of it), in HUB_BREAK_ORDER."""

    path = Path(data_dir) / "sharklab" / "hubs.json"
    hubs = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    return [(brk, hub, v) for brk in HUB_BREAK_ORDER for hub, v in sorted(hubs.items())
            if v.get("break") == brk and v.get("receiver")]


def _hub_rows(data_dir: Path, receiver: str, start: datetime, end: datetime):
    """A receiver's archived rows in (start, end], as [(time, °C, tilt)] sorted."""

    root = Path(data_dir) / "sharklab" / receiver
    out = []
    month = start.replace(day=1)
    while (month.year, month.month) <= (end.year, end.month):
        path = root / f"{month:%Y-%m}.csv"
        if path.exists():
            with path.open(newline="", encoding="utf-8") as fh:
                for row in csv.DictReader(fh):
                    t = _utc(row["timestamp_utc"])
                    try:
                        temp, tilt = float(row["ambient_temperature"]), float(row["tilt"])
                    except (TypeError, ValueError):
                        continue
                    if start < t <= end and temp == temp and tilt == tilt:
                        out.append((t, temp, tilt))
        month = (month + timedelta(days=32)).replace(day=1)
    return sorted(out)


def _upright(rows) -> bool:
    """Whether a receiver's rows, an hour of them, are upright by their middle tilt."""

    tilts = sorted(r[2] for r in rows)
    return tilts[(len(tilts) - 1) // 2] < HUB_UPRIGHT_DEG


def _still(rows) -> set[datetime]:
    """The times of the sorted rows in a run of HUB_STILL_N or more at one tilt."""

    runs = (list(g) for _, g in itertools.groupby(rows, key=lambda r: r[2]))
    return {r[0] for run in runs if len(run) >= HUB_STILL_N for r in run}


def _hub_readings(data_dir: Path, receiver: str, start: datetime, end: datetime):
    """A receiver's archived readings of the water in (start, end], as
    [(time, °C)] sorted; one on land is the air, never the water: on its
    side, standing still, or taken since the hub's last fix in the water when
    its newest is on land."""

    v = next((v for _, _, v in _hubs(data_dir) if v["receiver"] == receiver), {})
    ashore = ((_utc(v["fix_utc"]), _utc(v["last_fix_utc"]))
              if v.get("in_water") is False and v.get("fix_utc") and v.get("last_fix_utc") else None)
    by_hour: dict[datetime, list] = {}
    all_rows = _hub_rows(data_dir, receiver, start, end)
    still = _still(all_rows)
    for row in all_rows:
        by_hour.setdefault(row[0].replace(minute=0, second=0, microsecond=0), []).append(row)
    return [(t, temp) for _, rows in sorted(by_hour.items()) if _upright(rows)
            for t, temp, tilt in rows
            if tilt < HUB_UPRIGHT_DEG and t not in still and not (ashore and ashore[0] < t <= ashore[1])]


def water_hubs(data_dir: Path, at: datetime) -> list[dict]:
    """Where each Coronado hub is and what it last read, for the line that has
    to read the buoy instead (owner's request, 2026-12-27): `state` "out" when
    its newest position or its receiver's tilt says it is on land, "in" with
    its last reading of the water when neither does, None with no word in
    WATER_LAST_LOOKBACK_D. `at_utc` is when that was so, and `fresh` whether
    that is within HUB_WATER_FRESH_H: the lab loads a day late and misses
    days, so where a hub is now is where it last was."""

    out = []
    start = at - timedelta(days=WATER_LAST_LOOKBACK_D)
    for brk, hub, v in _hubs(data_dir):
        said = []                                   # (when, in the water)
        rows = _hub_rows(data_dir, v["receiver"], start, at)
        if rows:
            t = rows[-1][0]
            said.append((t, t not in _still(rows)
                         and _upright([r for r in rows if t - r[0] < timedelta(hours=1)])))
        if v.get("last_fix_utc") and start < _utc(v["last_fix_utc"]) <= at:
            said.append((_utc(v["last_fix_utc"]), bool(v.get("in_water"))))
        one = {"hub": hub, "break": brk, "state": None}
        if said:
            newest = max(t for t, _ in said)
            wet = all(w for t, w in said if newest - t <= timedelta(hours=HUB_SAME_H))
            one.update(state="in" if wet else "out", at_utc=_iso(newest),
                       fresh=at - newest <= timedelta(hours=HUB_WATER_FRESH_H))
            got = _hub_readings(data_dir, v["receiver"], start, at) if wet else []
            if got:
                one.update(c=got[-1][1], observed_utc=_iso(got[-1][0]))
        out.append(one)
    return out


def hub_water_now(data_dir: Path, at: datetime, within_h: float = HUB_WATER_FRESH_H) -> dict | None:
    """The newest reading of the water, within `within_h`, of the receiver on the
    hub serving the first break in HUB_BREAK_ORDER that has one."""

    for brk, hub, v in _hubs(data_dir):
        got = _hub_readings(data_dir, v["receiver"], at - timedelta(hours=within_h), at)
        if got:
            t, c = got[-1]
            return {"source": "sharklab", "hub": hub, "receiver": v["receiver"], "break": brk,
                    "c": c, "observed_utc": _iso(t)}
    return None


def buoy_water_now(data_dir: Path, at: datetime, station: str = "46232",
                   within_h: float | None = WATER_FRESH_H) -> dict | None:
    """46232's newest water temperature (its standard met, WTMP), within
    `within_h` (None: any age)."""

    from collector.ndbc import is_missing

    path = Path(data_dir) / "observations" / f"{station}.csv"
    if not path.exists():
        return None
    best = None
    with path.open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            token = row.get("wtmp") or ""
            t = _utc(row["timestamp_utc"])
            if (token and not is_missing("WTMP", token) and t <= at
                    and (within_h is None or at - t <= timedelta(hours=within_h))
                    and (best is None or t > best[0])):
                best = (t, float(token))
    return {"source": "ndbc", "station": station, "c": best[1], "observed_utc": _iso(best[0])} if best else None


# ------------------------------------------------------------------ trends

#: The swell's sparkline.
SPARK_H = {"beach": 24}

#: The water's trend is said in words, over a week (owner's request,
#: 2026-12-27, in place of its arrow and sparkline): the mean of its last
#: 24 h, a whole day so the sun's warming is in both, against the same 24 h
#: WATER_TREND_D days before. The hubs' days go missing, so where that one
#: is, the nearest to it within WATER_TREND_SPAN_D, its day named. A day
#: counts with readings in WATER_TREND_MIN_H of its hours.
WATER_TREND_D = 7
WATER_TREND_SPAN_D = (3, 14)
WATER_TREND_MIN_H = 18


def _near(series: list[tuple[datetime, float]], t: datetime, within_min: float):
    best = min(series, key=lambda p: abs((p[0] - t).total_seconds()), default=None)
    return best if best and abs((best[0] - t).total_seconds()) <= within_min * 60 else None


def _hourly(series: list[tuple[datetime, float]]) -> list[list]:
    """One reading an hour, the hour's newest, as [epoch s, value]: the
    sparkline's points. Never a value an hour did not have."""

    by_hour = {}
    for t, v in series:
        by_hour[t.replace(minute=0, second=0, microsecond=0)] = (t, v)
    return [[int(t.timestamp()), round(v, 3)] for t, v in sorted(by_hour.values())]


def _day_mean(series: list[tuple[datetime, float]], end: datetime) -> float | None:
    """The mean over the 24 h to `end`, or None with too few of its hours read."""

    got = [(t, v) for t, v in series if end - timedelta(hours=24) < t <= end]
    hours = {int((end - t).total_seconds() // 3600) for t, _ in got}
    return sum(v for _, v in got) / len(got) if len(hours) >= WATER_TREND_MIN_H else None


def water_trend(series: list[tuple[datetime, float]]) -> dict | None:
    """The water's change over a week, °C: its last 24 h against the 24 h
    `days` earlier, ending `since_utc`; and, when that is a week,
    `before_c`, the change over the week before it. None without both days:
    a missing one is never filled."""

    if not series:
        return None
    end = series[-1][0]
    now = _day_mean(series, end)
    if now is None:
        return None
    lo, hi = WATER_TREND_SPAN_D
    for days in sorted(range(lo, hi + 1), key=lambda n: (abs(n - WATER_TREND_D), n)):
        was = _day_mean(series, end - timedelta(days=days))
        if was is not None:
            break
    else:
        return None
    out = {"change_c": round(now - was, 3), "days": days, "since_utc": _iso(end - timedelta(days=days))}
    if days == WATER_TREND_D:
        before = _day_mean(series, end - timedelta(days=2 * days))
        if before is not None:
            out["before_c"] = round(was - before, 3)
    return out


def trends(data_dir: Path, water: dict | None) -> dict:
    """The water's weeks (`water_trend`), from the archive of the source its
    reading is from."""

    from collector.ndbc import is_missing

    out = {}
    back = timedelta(days=WATER_TREND_SPAN_D[1] + 1)
    if water and water.get("source") == "sharklab":
        newest = _utc(water["observed_utc"])
        out["water"] = water_trend(_hub_readings(data_dir, water["receiver"], newest - back, newest))
    elif water:
        path = Path(data_dir) / "observations" / f"{water['station']}.csv"
        newest = _utc(water["observed_utc"])
        ser = {}
        with path.open(newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                token = row.get("wtmp") or ""
                t = _utc(row["timestamp_utc"])
                if token and not is_missing("WTMP", token) and newest - back < t <= newest:
                    ser[t] = float(token)
        out["water"] = water_trend(sorted(ser.items()))
    return out


def unsparked(line: dict) -> dict:
    """A build as the record keeps it: not the swell's sparkline or the
    tide's curve, which are the archives' own readings over again."""

    line = json.loads(json.dumps(line))
    (line.get("swell") or {}).pop("spark", None)
    for key in ("curve", "nights"):
        (line.get("tide") or {}).pop(key, None)
    return line


# ------------------------------------------------------------------ swell

def _value_near(ser: list[tuple[datetime, float]], t: datetime, within_h: float) -> float | None:
    """The value at the stamp nearest `t`, if one is within `within_h`."""

    if not ser:
        return None
    tt, v = min(ser, key=lambda p: abs((p[0] - t).total_seconds()))
    return v if abs((tt - t).total_seconds()) <= within_h * 3600.0 else None


def upstream_story(data_dir: Path, buoys: dict | None, at: datetime, spectra=None) -> list[dict]:
    """46047's west and north-west swells: one entry per sector holding a
    swell that rose in the last UPSTREAM_LOOKBACK_H and is still there, its
    bands earliest first (a dispersed swell's long periods lead), each band
    when it rose and when deep water puts it at 46232 and the breaks
    (BRIEFING §43); its first arrival at the breaks, and its trend at Tanner
    Bank now. Each band's energy is `offshore_energy`'s, a bin MEM cannot
    represent read by Fourier as the train status reads it."""

    from . import upstreamlag as ul

    fresh = next((b for b in (buoys or {}).get("buoys", []) if b["station"] == UPSTREAM), None)
    if not fresh or fresh.get("stale"):
        return []
    if spectra is None:
        from .transform import load_spectra
        try:
            spectra = load_spectra(Path(data_dir) / "spectra" / UPSTREAM)
        except (FileNotFoundError, ValueError):
            return []
    since = at - timedelta(hours=UPSTREAM_LOOKBACK_H)
    recent = [s.with_spread("mem") for s in spectra
              if since - timedelta(hours=ul.RISE_WITHIN_H) <= s.time <= at]
    whole_band = (UPSTREAM_BANDS_S[0][0], UPSTREAM_BANDS_S[-1][1])
    out = []
    for sector in ul.TIMED:
        heading = sum(ul.SECTORS[sector]) / 2.0
        risen = {}
        for band in UPSTREAM_BANDS_S:
            smoothed = ul.smooth_log(offshore_series(recent, band, ul.SECTORS[sector]), ul.SMOOTH_ONSET_H)
            risen[band] = [r for r in ul.rises(smoothed) if since - timedelta(hours=UPSTREAM_GROUP_H) <= r.mid <= at]
        swell = disperse(risen, since)
        if not swell:
            continue
        start = min(r.start for _, r in swell)
        held = [(t, math.exp(v)) for t, v in ul.smooth_log(offshore_series(recent, whole_band, ul.SECTORS[sector]),
                                                           ul.SMOOTH_ONSET_H) if t >= start]
        if not held:
            continue
        peak, now_e = max(v for _, v in held), held[-1][1]
        if now_e < peak * UPSTREAM_GONE_SHARE:
            continue
        before = _value_near(held, held[-1][0] - timedelta(hours=TREND_H), 0.75)
        trend = ("building" if before and now_e / before >= BUILDING_RATIO
                 else "fading" if now_e < peak * UPSTREAM_FADING_SHARE else "peaking")
        bands = []
        for band, rise in swell:
            period = sum(band) / 2.0
            lag = ul.deep_water_lag_h(period, heading)
            at_buoy = rise.mid + timedelta(hours=lag)
            legs = []
            for bid in BREAKS:
                lg = ul.leg_over(bid, period, ul.ANCHOR_SECTORS[sector])
                if lg:
                    legs.append({"id": bid, "lo_min": round(lg.lo_min), "hi_min": round(lg.hi_min)})
            bands.append({"band_s": list(band), "since_utc": _iso(_minute(rise.mid)),
                          "factor": round(rise.factor, 1), "lag_h": round(lag, 1),
                          "due_buoy_utc": _iso(_minute(at_buoy)), "legs": legs})
        bands.sort(key=lambda b: b["since_utc"])
        first = bands[0]
        arrives = _utc(first["due_buoy_utc"]) + timedelta(
            minutes=min((l["lo_min"] for l in first["legs"]), default=0))
        out.append({"sector": sector, "sector_deg": list(ul.SECTORS[sector]), "bands": bands,
                    "arrives_utc": _iso(arrives), "trend": trend,
                    "peak_m2": round(peak, 5), "now_m2": round(now_e, 5), "read_utc": _iso(held[-1][0])})
    return out


def upstream_status(buoys: dict | None) -> dict | None:
    """46047's newest spectrum and when its next is due, from the buoys
    payload this build read: the Swell card's Offshore box shows it beside
    `coming`, so the box says which spectrum it read, and whether the next is
    waiting, due or overdue, even with no swell on its way (owner's pick,
    2026-11-29, docs/design/app_surface.md "The Offshore box"). From the same
    build as `coming`, never the page's separately refetched buoys.json, so
    the two cannot disagree. Not words: an update is decided by the words,
    so a new stamp every 30 min is never one."""

    b = next((b for b in (buoys or {}).get("buoys", []) if b.get("station") == UPSTREAM), None)
    if b is None:
        return None
    return {"station": UPSTREAM, "observed_utc": b.get("observed_utc"),
            "next_expected": b.get("next_expected"), "overdue_after": b.get("overdue_after"),
            "stale": bool(b.get("stale")), "stale_hours": b.get("stale_hours")}


def next_band(swell: dict, at: datetime) -> dict | None:
    """The band of a Tanner Bank swell the Briefing names at `at`: the
    first, by its due time, whose window at the breaks (due at 46232 plus
    the slowest leg) has not yet passed. None once the last has: by then the
    swell is the beach chain's to show, in the headline or not at all
    (owner's call, 2026-10-24, replacing "arriving since")."""

    def window_end(band):
        return _utc(band["due_buoy_utc"]) + timedelta(
            minutes=max((leg["hi_min"] for leg in band.get("legs") or []), default=0))

    ahead = [b for b in swell.get("bands") or [] if window_end(b) > at]
    return min(ahead, key=lambda b: b["due_buoy_utc"]) if ahead else None


def disperse(risen: dict, since: datetime) -> list[tuple[tuple[float, float], object]]:
    """One swell from each band's rises, as dispersion orders it: the newest
    rise since `since`, then each LONGER band's newest rise before the one
    already taken, within UPSTREAM_GROUP_H of the newest; a band that did
    not rise on its own is passed over (its energy rode in under its
    neighbours'). A shorter band that
    rose earlier is another swell (a dispersed swell's long periods lead),
    and so is a longer band that rose later."""

    newest = max(((b, r) for b, rs in risen.items() for r in rs if r.mid >= since),
                 key=lambda br: br[1].mid, default=None)
    if newest is None:
        return []
    swell, (band, rise) = [newest], newest
    limit = rise.mid - timedelta(hours=UPSTREAM_GROUP_H)
    for longer in sorted((b for b in risen if b[0] > band[0]), key=lambda b: b[0]):
        earlier = [r for r in risen[longer] if limit <= r.mid <= swell[-1][1].mid]
        if earlier:
            swell.append((longer, earlier[-1]))
    return swell


def trend_word(pts: list[tuple[datetime, float]]) -> str | None:
    """Building, fading, peaking or holding: an hourly energy series
    averaged over the trailing TREND_H, its newest against TREND_H before.
    None without that hour: a gap is never filled from the hour beside it."""

    if not pts:
        return None
    newest = pts[-1][0]
    pts = [p for p in pts if p[0] > newest - timedelta(hours=PEAK_OVER_H + TREND_H)]
    span = timedelta(hours=TREND_H - 1.0)
    smooth = []
    for t, _ in pts:
        w = [v for tt, v in pts if t - span <= tt <= t]
        smooth.append((t, sum(w) / len(w)))
    now_e = smooth[-1][1]
    before = next((v for t, v in smooth if t == newest - timedelta(hours=TREND_H)), None)
    if before is None:
        return None
    if now_e / before >= BUILDING_RATIO:
        return "building"
    if now_e / before <= FADING_RATIO:
        return "fading"
    day = [(t, v) for t, v in smooth if t > newest - timedelta(hours=PEAK_OVER_H)]
    if len(day) >= PEAK_COVER * PEAK_OVER_H:
        top = max(day, key=lambda p: p[1])[0]
        if top >= newest - timedelta(hours=TREND_H):
            return "peaking"
    return "holding"


def beach_spark(steps: list[dict]) -> list[list]:
    """The swell headline's sparkline: the biggest of the three breaks'
    breaking heights each hour over SPARK_H["beach"], in metres, a missing
    hour missing."""

    pts = []
    for st in steps or []:
        if st.get("gap") or st.get("pending"):
            continue
        hs = [((st.get("breaks") or {}).get(b) or {}).get("hs_m") for b in BREAKS]
        hs = [h for h in hs if h is not None]
        if hs:
            pts.append((_utc(st["valid_utc"]), max(hs)))
    if not pts:
        return []
    newest = pts[-1][0]
    return _hourly([p for p in pts if p[0] > newest - timedelta(hours=SPARK_H["beach"])])


def _minute(t: datetime) -> datetime:
    return t.replace(second=0, microsecond=0)




def _heading(train: dict) -> float | None:
    lobes = train.get("lobes") or []
    return lobes[0][0] if len(lobes) >= 2 else train.get("from_deg")


def listed_trains(sites: list[dict]) -> list[dict]:
    """The swell trains the headline lists, POOLED over the three breaks
    (owner's call, 2026-10-23, after the WSW sea leading Center and South
    went unsaid because North was the biggest break): every swell train at
    any break at ≥ MIX_SHARE of the biggest one anywhere, biggest first,
    and ONE LINE A SWELL (owner's call, 2026-11-28, `same_swell`: peaks
    within LINE_PERIOD_RATIO, and one buoy train or headings within
    LINE_HEADING_DEG), replacing one a buoy train (2026-10-24 to 11-28,
    `buoy_train`, which said one swell twice when a row two buoy trains
    reached peaked in the other's periods, and hid a swell the buoy merged
    into another's train), which had replaced one a compass point (one W
    swell twice either side of the W / WSW boundary). Never local chop, and wind sea
    -- the wind driving it, or driving it lately and let go,
    `forecast.windsea` -- said as such (`wind_sea`, `wind_sea_let_go`;
    owner's calls, 2026-11-08 and -30, BRIEFING §51: until 8 Nov every
    train under 8 s was left out as "wind sea"); with no train at all but
    chop, the biggest break's lead as its row gives it.
    Each with its offshore heading as its row names it, and its band at the
    buoy (`band_hz`, `held_deg`) from its own break when the reading carries
    one."""

    order = {b: k for k, b in enumerate(BREAKS)}
    pool = sorted(((t, site) for site in sites for t in site.get("trains") or []
                   if not t.get("local") and _heading(t) is not None),
                  key=lambda ts: (-(ts[0].get("hs_m") or 0.0), order.get(ts[1].get("id"), 9)))
    if not pool:
        if not sites:
            return []
        top = max(sites, key=lambda b: b.get("hs_nearshore_m") or 0.0)
        trains = top.get("trains") or []
        if trains:
            t = trains[0]
            return [{"period_s": t.get("period_s"), "from_deg": _heading(t), "hs_m": t.get("hs_m"),
                     "band_hz": t.get("band_hz"), "held_deg": t.get("held_deg")}]
        return ([{"period_s": top.get("peak_period_s"), "from_deg": top.get("peak_direction_deg"),
                  "hs_m": top.get("hs_nearshore_m")}] if top.get("peak_period_s") is not None else [])
    biggest = pool[0][0].get("hs_m") or 0.0
    out, said = [], []
    for t, site in pool:
        if (t.get("hs_m") or 0.0) < MIX_SHARE * biggest:
            break
        if any(same_swell(t, s) for s in said):
            continue
        said.append(t)
        out.append({"period_s": t.get("period_s"), "from_deg": _heading(t), "hs_m": t.get("hs_m"),
                    "band_hz": t.get("band_hz"), "held_deg": t.get("held_deg"),
                    **({"wind_sea": True} if t.get("wind_sea") else {}),
                    **({"wind_sea_let_go": True} if t.get("wind_sea_let_go") else {})})
    return out


def same_swell(row: dict, line: dict) -> bool:
    """Whether a row is the swell a line already said (`LINE_PERIOD_RATIO`,
    `LINE_HEADING_DEG`): peaks within the ratio, and the same buoy train
    (`buoy_train` on LIVE, `swell` on Forecast) or headings within the
    degrees. The buoy train keeps one swell through two windows, read far
    apart in heading, one line; the period parts two swells the buoy's
    credit merged. `fcSwellTrains` is the same test."""

    a, b = row.get("period_s"), line.get("period_s")
    if not a or not b or max(a, b) / min(a, b) > LINE_PERIOD_RATIO:
        return False
    ka = row.get("buoy_train", row.get("swell"))
    if ka is not None and ka == line.get("buoy_train", line.get("swell")):
        return True
    ha, hb = _heading(row), _heading(line)
    return ha is not None and hb is not None and abs((ha - hb + 180) % 360 - 180) <= LINE_HEADING_DEG


def band_energy(spectrum, band_hz, held) -> float | None:
    """m² at the buoy in a train's band: the frequency bins from its lowest
    to its highest, from the headings it held (`held_deg`; every heading
    when it held them all), by maximum entropy in closed form. A bin MEM
    cannot represent (r1 at its ceiling, or moments it finds unrealisable)
    is read as the chain reads it (`transform.Spectrum.density`): by NDBC's
    clamped Fourier form, so the status reads the same energy the card's
    heights were made from. Before 2026-10-27 such a bin dropped the whole
    band, and 9 of 225 train lines since 23 Oct had no status; 16.7% of
    46232's spectra hold at least one. None only when a bin has no reading
    at all (an energetic bin with none never loads: `transform.unplaceable_bin`):
    never a partial sum."""

    lo, hi = band_hz
    whole = not held or (held[1] - held[0]) % 360 == 0
    total, n = 0.0, 0
    for i, f in enumerate(spectrum.frequencies):
        if not lo - 1e-9 <= f <= hi + 1e-9:
            continue
        e = spectrum.c11[i]
        if e is None or math.isnan(e):
            return None
        share = 1.0 if whole else sector_share(spectrum, i, held)
        if share is None:
            return None
        total += e * spectrum.bin_width(i) * share
        n += 1
    return total if n else None


def sector_share(spectrum, i: int, held) -> float | None:
    """Bin i's share of its energy between two bearings, clockwise from the
    first: by maximum entropy in closed form, and a bin MEM cannot represent
    (r1 at its ceiling, or moments it finds unrealisable) by NDBC's clamped
    Fourier form, as the chain reads it (`transform.Spectrum.density`).
    None when the bin has no direction reading at all."""

    from .spreadmethod import R1_CEILING, Unrealisable, mem_sector, shipped

    vals = (spectrum.r1[i], spectrum.r2[i], spectrum.a1[i], spectrum.a2[i])
    if any(v is None or math.isnan(v) for v in vals):
        return None
    try:
        if vals[0] >= R1_CEILING:
            raise Unrealisable("r1 at its ceiling")
        return mem_sector(*vals, float(held[0]), float(held[1]))
    except (Unrealisable, ValueError, ZeroDivisionError):
        return fourier_sector(shipped(*vals), held)


def offshore_energy(spectrum, band_s, sector) -> float | None:
    """m² at Tanner Bank in a period band from a sector, for the offshore
    lines: `upstreamlag.band_energy`'s bins (the band half-open in
    frequency), each read by `sector_share` as the train status reads its
    own. Owner's call, 2026-11-10, for consistency: `upstreamlag.band_energy`
    drops a reading with any bin MEM cannot represent (3.1% of 46047's to
    10 Nov), and stays so for BRIEFING §43's report. Replayed over the
    record since 24 Oct (91% of builds reproduced as shipped), the change
    alters 8 of 670 builds, each only its trend word; hourly over 16 Aug to
    10 Nov, 29 of 2,048 hours (a line on 371 against 366). None only when a
    bin has no reading at all: never a partial sum."""

    lo_hz, hi_hz = 1.0 / band_s[1], 1.0 / band_s[0]
    total = 0.0
    for i, f in enumerate(spectrum.frequencies):
        if not lo_hz <= f < hi_hz:
            continue
        e = spectrum.c11[i]
        share = sector_share(spectrum, i, sector)
        if e is None or math.isnan(e) or share is None:
            return None
        total += e * spectrum.bin_width(i) * share
    return total


def offshore_series(spectra, band_s, sector) -> list[tuple[datetime, float]]:
    """`offshore_energy` at each stamp that has one: a stamp without is a gap."""

    out = []
    for s in spectra:
        e = offshore_energy(s, band_s, sector)
        if e is not None:
            out.append((s.time, e))
    return out


def fourier_sector(dist: list[float], held) -> float:
    """The share of a 1° distribution (`spreadmethod.shipped`'s, centred on
    each half degree) between two bearings, clockwise from the first."""

    lo, width = held[0] % 360.0, (held[1] - held[0]) % 360.0
    return sum(v for d, v in enumerate(dist) if (d + 0.5 - lo) % 360.0 < width)


def train_trend(spectra, train: dict, newest: datetime) -> str | None:
    """A train's status (owner's call, 2026-10-23): its band at 46232 --
    the periods and headings it holds in the newest spectrum -- each hour
    of the last PEAK_OVER_H + TREND_H, through `trend_word`. Nothing follows
    a train between spectra, so this is the band's energy, not the train's."""

    if not train.get("band_hz"):
        return None
    start = newest - timedelta(hours=PEAK_OVER_H + TREND_H)
    pts = []
    for sp in spectra:
        if start < sp.time <= newest:
            e = band_energy(sp, train["band_hz"], train.get("held_deg"))
            if e is not None:
                pts.append((sp.time, e))
    if not pts or pts[-1][0] != newest:
        return None
    return trend_word(pts)


def swell_story(now: dict, buoys: dict | None, at: datetime, data_dir: Path,
                series: dict | None = None, spectra=None) -> dict:
    """The breaking height at each break as the cards show it; the trains
    the page lists, pooled over the three breaks, each with its status; the
    biggest breaking height's last day; and 46047's swells, with its newest
    spectrum and next due (`upstream_status`)."""

    newest = _utc(now.get("observed_utc"))
    if now.get("stale") or newest is None:
        return {"dark": True, "newest_utc": _iso(newest)}
    sites = [b for b in now.get("breaks", []) if b.get("id") in BREAKS and b.get("hs_nearshore_m") is not None]
    trains = listed_trains(sites)
    if trains:
        if any(t.get("band_hz") for t in trains):
            if spectra is None:
                from .transform import load_spectra
                try:
                    spectra = load_spectra(Path(data_dir) / "spectra" / (now.get("station") or "46232"))
                except (FileNotFoundError, ValueError):
                    spectra = []
            for t in trains:
                t["trend"] = train_trend(spectra, t, newest)
        for t in trains:
            t.pop("band_hz", None)
            t.pop("held_deg", None)
            t.setdefault("trend", None)
    coming = [(c, next_band(c, at)) for c in upstream_story(data_dir, buoys, at)]
    steps = (series or {}).get("steps") or []
    return {"dark": False, "newest_utc": _iso(newest),
            "breaks": [{"id": b["id"], "hs_m": b["hs_nearshore_m"]} for b in sites],
            "trains": trains, "spark": beach_spark(steps), "window_h": SPARK_H["beach"],
            "coming": [{"sector": c["sector"], "sector_deg": c["sector_deg"], **band, "trend": c["trend"]}
                       for c, band in coming if band is not None],
            "upstream": upstream_status(buoys)}


# ------------------------------------------------------------------ tide

#: The day's tide curve, a point every this many minutes: the hourly
#: prediction interpolated as the Tide card's is, close enough that the
#: drawn curve meets each turn's own dot.
TIDE_CURVE_MIN = 30

def tide_story(now: dict, data_dir: Path, at: datetime) -> dict:
    """The Pacific day's tide at the open coast: the hours gone by as the
    gauge read them, the rest predicted and carrying its departure, easing
    from its last hour's toward the last day's mean (`departure.Live`;
    owner's go-ahead, 2027-01-02)."""

    from . import departure
    from .daylight import nights
    from .tidesite import RATIO, coast_predicted, predicted_series
    from .tideturns import read_turns

    held = departure.live(data_dir, at)
    day = at.astimezone(LOCAL_TZ).date()
    start = datetime.combine(day, time(0), tzinfo=LOCAL_TZ).astimezone(timezone.utc)
    end = datetime.combine(day + timedelta(days=1), time(0), tzinfo=LOCAL_TZ).astimezone(timezone.utc)
    turns = [t.as_dict() for t in
             departure.coast_turns(read_turns(data_dir, now.get("tide_station") or "9410170"), held)]
    # The day's curve (owner's choice, 2026-10-23), every TIDE_CURVE_MIN from
    # Coronado's midnight to the next: what the gauge read, then the same
    # prediction the turns are. A stamp neither reaches is left out, never
    # filled.
    predicted = predicted_series(data_dir)
    curve, t = [], start
    while t <= end:
        h = held.coast(t) if held else coast_predicted(predicted, t)
        if h is not None:
            curve.append([int(t.timestamp()), round(h, 3)])
        t += timedelta(minutes=TIDE_CURVE_MIN)
    return {"day": day.isoformat(), "station": now.get("tide_station") or "9410170",
            # Over the gauge's last hour, at the open coast: the bay's departure
            # through the transfer, as the Forecast's hours report theirs
            # (`live.py`) and the card's own line does (`now.tide_over`). The
            # bay's own figure ran ~6% over what the curve added (2026-12-03:
            # +1.6 ft beside Forecast's +1.5 ft).
            "departure_m": round(RATIO * held.now_m, 3) if held else None,
            # Turns before this are the gauge's, and no news (`tide_steady`).
            "read_utc": _iso(held.at) if held else None,
            "turns": [{k: t[k] for k in ("valid_utc", "height_m", "event")} for t in turns
                      if start <= _utc(t["valid_utc"]) < end],
            "start_utc": _iso(start), "end_utc": _iso(end), "curve": curve,
            "nights": nights(start, end)}


# ------------------------------------------------------------------ water quality

#: The county's status is read this long after the collector last read it
#: and no longer: past it the page says when it was read, never a status
#: (owner's request, 2026-10-30). The collector reads every collection
#: (collector.beachwater.MIN_INTERVAL_MIN, 0 since 2026-10-31), so this is
#: some eighteen missed reads.
WQ_FRESH_H = 3.0

#: A sample within this factor of the station's previous one is steady
#: (owner's request, 2026-10-30: the arrow beside the newest result).
#: Measured on the archive to 30 Oct 2026 (ddPCR Enterococcus, consecutive
#: samples, both above the reporting limit): the median day-to-day change
#: is x1.9 (0.28 log10) at all three stations, and x1.5 calls 30-34% of
#: changes steady, leaving up and down about a third each; x2 would call
#: 53-55% steady, x1.25 19-20%. The county posts no duplicate samples, so
#: the test's own repeatability is NOT measured here.
WQ_STEADY_RATIO = 1.5


def wq_lead(results: list[dict]) -> int:
    """The result a row shows: Enterococcus by ddPCR, else any Enterococcus,
    else the first."""

    for want in (lambda r: r["parameter"] == "Enterococcus" and r["method"] == "ddPCR",
                 lambda r: r["parameter"] == "Enterococcus"):
        for i, r in enumerate(results):
            if want(r):
                return i
    return 0


def wq_change(new: dict, old: dict | None) -> str | None:
    """"up", "down" or "steady" against the previous sample of the same
    parameter and method, WQ_STEADY_RATIO either side. A result below the
    reporting limit ("<") is only that: against a measured one it is a
    change only when the limit itself is beyond the ratio, else none is
    said; two below the limit are steady."""

    if old is None:
        return None
    try:
        a, b = float(old["result"]), float(new["result"])
    except (TypeError, ValueError):
        return None
    qa, qb = old["qualifier"], new["qualifier"]
    if a <= 0 or b <= 0 or not {qa, qb} <= {"=", "<"}:
        return None
    ratio = b / a
    if qa == qb == "<":
        return "steady"
    if qb == "<":           # the new one is at most b
        return "down" if ratio <= 1 / WQ_STEADY_RATIO else None
    if qa == "<":           # the old one was at most a
        return "up" if ratio >= WQ_STEADY_RATIO else None
    if ratio >= WQ_STEADY_RATIO:
        return "up"
    if ratio <= 1 / WQ_STEADY_RATIO:
        return "down"
    return "steady"


def _csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def water_quality_story(data_dir: Path, at: datetime) -> dict | None:
    """Each break's water quality as the county posts it (owner's request,
    2026-10-30; collector.beachwater): the status it has posted, the event
    in force behind it as the collector read it (`beachwater.standing`: the
    archive cannot tell which are), with its issue and lift times, and the
    station's newest sample, every result of that day. None before the
    first collection. A status read more than WQ_FRESH_H ago is withheld;
    a sample is dated and stands, as the county last had it by `at`: one it
    has corrected reads as corrected (owner's request, 2026-12-24). After the breaks, the registry's `bay`
    stations (Glorietta Bay; owner's request, 2026-12-24) in the same shape
    and the same list, `breaks`, though they are no break: a row like any
    other. One has no row until the collector has first read it, so its
    arrival is never a status that changed. `at` is where the county's own
    map has the station, [latitude, longitude], for the Briefing's (owner's
    request, 2026-12-24); None until it has been read."""

    from collector.beachwater import ARCHIVE, newest_samples, registry, stations

    root = Path(data_dir) / ARCHIVE
    state = _read(root / "state.json")
    if not state:
        return None
    checked = _utc(state.get("last_ok_utc"))
    fresh = checked is not None and timedelta(0) <= at - checked <= timedelta(hours=WQ_FRESH_H)
    events = _csv(root / "events.csv")
    out = []
    reg = registry()
    for brk, v in stations(reg).items():
        st = v["station"]
        if brk not in reg["breaks"] and st not in (state.get("current") or {}):
            continue
        current = (state.get("current") or {}).get(st) or {}
        status = current.get("status") if fresh else None
        mine = [e for e in events if e["station"] == st and e["issued_utc"] and _utc(e["issued_utc"]) <= at]
        # The newest word on each event: a lift time set or moved later is a
        # later row of the same issue.
        latest: dict[tuple, dict] = {}
        for e in sorted(mine, key=lambda e: e["first_seen_utc"]):
            latest[(e["event_type"], e["issued_utc"])] = e
        event = current.get("event") if status and status != "Open" else None
        lifted = [e["lifted_utc"] for e in latest.values() if e["lifted_utc"] and _utc(e["lifted_utc"]) <= at]
        samples = newest_samples([r for r in _csv(root / "samples" / f"{st}.csv")
                                  if r["sample_date"] and _utc(r["first_seen_utc"]) <= at])
        sample = None
        if samples:
            day = max(r["sample_date"] for r in samples)
            todays = sorted((r for r in samples if r["sample_date"] == day),
                            key=lambda r: (r["parameter"], r["method"], r["sample_time"]))
            lead = wq_lead(todays)
            earlier = [r for r in samples if r["sample_date"] < day
                       and (r["parameter"], r["method"]) == (todays[lead]["parameter"], todays[lead]["method"])]
            before = max(earlier, key=lambda r: (r["sample_date"], r["sample_time"])) if earlier else None
            sample = {"date": day, "time": min(r["sample_time"] for r in todays), "lead": lead,
                      "change": wq_change(todays[lead], before),
                      "previous": {k: before[k] for k in ("sample_date", "qualifier", "result")} if before else None,
                      "results": [{k: r[k] for k in ("parameter", "method", "qualifier", "result", "units",
                                                     "first_seen_utc")} for r in todays]}
        out.append({"id": brk, "station": st, "name": v["name"],
                    "at": (state.get("positions") or {}).get(st), "status": status,
                    "event": event, "open_since_utc": max(lifted) if status == "Open" and lifted else None,
                    "sample": sample})
    return {"checked_utc": _iso(checked), "fresh": fresh, "breaks": out}


# ------------------------------------------------------------------ build

def build(*, data_dir: Path = DEFAULT_DATA_DIR, at: datetime | None = None,
          live_dir: Path | None = None) -> dict:
    """This collection's briefing, from the payloads it just wrote into
    `live_dir` (``data/live``) and the archives under `data_dir`."""

    live = Path(live_dir) if live_dir else Path(data_dir) / "live"
    at = at or utcnow()
    built = _iso(_minute(at))
    now = _read(live / "now.json")
    if not now:
        return {"built_utc": built, "available": False, "why": "no observed reading was built this collection"}
    origin = now.get("origin") or {}
    return {
        "built_utc": built, "available": True,
        "station": now.get("station"),
        "station_names": origin.get("station_names") or {},
        "alerts": nws_alerts(Path(data_dir), at),
        "swell": swell_story(now, _read(live / "buoys.json"), at, Path(data_dir), _read(live / "series.json")),
        "conditions": _conditions(Path(data_dir), at),
        "tide": tide_story(now, Path(data_dir), at),
        "water_quality": water_quality_story(Path(data_dir), at),
    }


def _conditions(data_dir: Path, at: datetime) -> dict:
    water, weather = water_now(data_dir, at), weather_now(data_dir, at)
    out = {"water": water, "weather": weather, "trends": trends(data_dir, water)}
    if water is None or water["source"] != "sharklab":
        out["water_hubs"] = water_hubs(data_dir, at)
    else:
        out["water_buoy"] = buoy_water_now(data_dir, at)     # beside the hub's, never blended
    if water is None:
        buoy = buoy_water_now(data_dir, at, within_h=None)
        out["water_last"] = {k: buoy[k] for k in ("station", "observed_utc")} if buoy else None
    return out


def with_text(built: dict) -> dict:
    """The build with the words the page prints from it, and the alert,
    swell and tide words that decide an update. Without Node the words are null and
    every build is an update, said on stderr."""

    from .briefingwording import render_issue

    try:
        text = render_issue(built)
    except Exception as exc:  # noqa: BLE001 -- the payload stands without its words
        print(f"briefing: words not rendered ({type(exc).__name__}: {exc})", file=sys.stderr)
        return {**built, "text": None, "update_words": None}
    return {**built, "text": text,
            "update_words": text["alerts"] + text["swell"] + text["tides"] + text["water_quality"]}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--live-dir", type=Path, default=None,
                        help="where now.json and the other payloads are (default DATA_DIR/live)")
    parser.add_argument("--out", type=Path, default=None, help="the page's file (default LIVE_DIR/briefing.json)")
    parser.add_argument("--built-out", type=Path, default=None,
                        help="this collection's build, for --record (default LIVE_DIR/briefing_built.json)")
    parser.add_argument("--record", type=Path, default=None, metavar="BUILT",
                        help="settle this build against DATA_DIR's record, keep it if it is an update, "
                             "and write --out")
    parser.add_argument("--at", default=None, help="build as of this UTC stamp (testing)")
    args = parser.parse_args(argv)
    live = args.live_dir or Path(args.data_dir) / "live"
    out = args.out or live / "briefing.json"
    out.parent.mkdir(parents=True, exist_ok=True)

    if args.record is not None:
        built = _read(args.record)
        if not built or not built.get("available"):
            print("Nothing built this collection.")
            return 0
        page, update = settle(newest(args.data_dir), built)
        if update:
            append(args.data_dir, unsparked(page))
        print(f"{('Updated' if page.get('announced') else 'Kept, not announced') if update else 'No change'}: "
              f"{page['key']}")
    else:
        at = _utc(args.at) if args.at else utcnow()
        built = build(data_dir=args.data_dir, at=at, live_dir=live)
        built_out = args.built_out or live / "briefing_built.json"
        if not built.get("available"):
            built_out.unlink(missing_ok=True)
            print(f"Not built: {built['why']}")
            page = newest(args.data_dir) or {"available": False, "why": built["why"]}
        else:
            built = with_text(built)
            built_out.write_text(json.dumps(built, indent=1, ensure_ascii=False), encoding="utf-8")
            page, update = settle(newest(args.data_dir), built)
            print(f"Built {built['built_utc']}; {'an update' if update else 'no change'} against the local record")
    out.write_text(json.dumps(page, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

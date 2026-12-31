"""Every clock time and day on the page is San Diego's, and a reader whose own
clock differs then sees PST or PDT after the time (owner's call, 2026-12-23).

The rest of the suite runs the page's code in Pacific time, where a formatter
left on the reader's own zone reads the same as a right one. These run the
page's own functions from other zones, San Diego's the control.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from functools import lru_cache
from pathlib import Path

import pytest

APP = Path(__file__).resolve().parents[1] / "app"
PAGE = (APP / "forecast.html").read_text(encoding="utf-8")
DOCS = (APP / "docs.html").read_text(encoding="utf-8")

HOME, NEW_YORK, LONDON = "America/Los_Angeles", "America/New_York", "Europe/London"
PHOENIX = "America/Phoenix"          # San Diego's clock all summer, an hour off in winter.
AWAY = (NEW_YORK, LONDON)


def between(start: str, stop: str, text: str = PAGE) -> str:
    a = text.index(start)
    return text[a:text.index(stop, a)]


def lift(name: str, text: str = PAGE) -> str:
    """One of the page's functions or consts, by name."""
    for start, end in ((f"function {name}(", "\n}\n"), (f"const {name} = ", ";\n"), (f"let {name} = ", ";")):
        if start in text:
            a = text.index(start)
            return text[a:text.index(end, a) + len(end)] + "\n"
    raise ValueError(name)


CODE = (
    between("const COAST_TZ = ", "const listJoin = ")
    + between("const clockBare = ", "// When a measurement was taken")
    + "const drawDashes = (s) => s; const dashed = (a, b) => `${a}–${b}`;\n"
    "const briefNum = (s) => s; const esc = (s) => s;\n"
    "const briefLevel = (m) => `${m} m`; \n"
    + "".join(lift(n) for n in (
        "when", "whenLine", "whenTime", "whenTimeLine", "onDay", "pillWhen", "infoWhen", "alertClock", "alertWhen",
        "ALERT_CHANGED", "alertHistory",
        "briefAt", "briefAgo", "briefHalf", "briefTides", "briefTideText", "tideZone", "roseLastWhen",
        "offDay", "offClock", "offAt", "offSpan", "briefSunSaid",
        "NWS_NAME", "NWS_SAYS", "NWS_NOT_NAMED", "nwsSentence", "patSince", "patHour", "patUntil"))
    + between("const wqClock = ", "function briefWater(")
    + "const el = {innerHTML: '', dataset: {}}; const $ = () => el; let STEPS = [];\n"
    + between("let SEEK_DAYS = ", "// Both controls on the hour shown"))


@lru_cache(maxsize=None)
def run(expr: str, zone: str, now: str = "2026-12-23T20:00:00Z", locale: str = "en_US", code: str = CODE):
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not available")
    js = f"Date.now = () => Date.parse({json.dumps(now)});\n{code}\nconsole.log(JSON.stringify({expr}));\n"
    env = {**os.environ, "TZ": zone, "LANG": f"{locale}.UTF-8", "LC_ALL": f"{locale}.UTF-8"}
    out = subprocess.run([node], input=js, capture_output=True, text=True, env=env)
    assert out.returncode == 0, out.stderr[-1500:]
    got = json.loads(out.stdout)
    return json.loads(re.sub(r"<[^>]+>", "", json.dumps(got, ensure_ascii=False)
                             .replace('\\"', "'")).replace("\u00a0", " "))


# 10:30 PM on Tue 22 Dec at San Diego: the 23rd in New York and in London.
LATE = "2026-12-23T06:30:00Z"
SUMMER = "2026-07-15T05:30:00Z"      # 10:30 PM PDT on Tue 14 July.


#: Each place's own function, and what it reads at San Diego; {z} is where a
#: reader elsewhere sees the zone.
PLACES = {
    "a full moment": (f"when('{LATE}')", "Tuesday, Dec 22, 10:30 PM{z}"),
    "the Forecast line's day": (f"whenLine('{LATE}')", "TuesdayTue Dec 22"),
    "the Forecast line's time": (f"whenTimeLine('{LATE}')", "10:30 PM{z}"),
    "the Forecast time picker": (f"whenTime('{LATE}')", "10:30 PM{z}"),
    "a pill": (f"pillWhen('{LATE}')", "Dec 22 at 10:30 PM{z}"),
    "a date alone": (f"onDay('{LATE}')", "Dec 22"),
    "a buoy's reading": (f"infoWhen('{LATE}')", "Dec 22, 10:30 PM{z}"),
    "the rose's last": (f"roseLastWhen({{time_utc: '{LATE}'}})", "Dec 22, 10:30 PM{z}"),
    "an alert": ("alertWhen({start_utc: '2026-12-23T14:00:00Z', ends_utc: '2026-12-24T06:30:00Z'},"
                 f" '{LATE}')", "from 6 AM{z} Wed until 10:30 PM{z} Wed"),
    "an alert's history": (f"alertHistory({{change: 'extended', change_utc: '2026-12-23T22:00:00Z', issued_utc: '{LATE}'}})",
                           ["Extended by NWS Dec 23, 2 PM{z}.", "First issued Dec 22, 10:30 PM{z}."]),
    "a Briefing row, another day": (f"briefAt('{LATE}', {{built_utc: '2026-12-23T20:00:00Z'}})",
                                    "Dec 22, 10:30 PM{z}"),
    "a Briefing row, that day": (f"briefAt('{LATE}', {{built_utc: '2026-12-23T07:30:00Z'}})", "10:30 PM{z}"),
    "a Briefing row, the day before": (f"briefAgo('{LATE}', {{built_utc: '2026-12-23T20:00:00Z'}})",
                                       "yesterday, 10:30 PM{z}"),
    "the county's sample": ("wqClock('2026-12-21', '06:28')", "6:28 AM{z}"),
    "the sunset": ("briefSunSaid({rise: false, at: '2026-12-24T00:46:00Z'}, Date.parse('2026-12-23T21:34:00Z'))",
                   "Sunset is at 4:46 PM{z}, in 3 h 12 min."),
    "the tide's words": ("briefTides({tide: {turns: [{valid_utc: '2026-12-23T11:15:00Z', event: 'low',"
                         " height_m: 0.2}]}}).map((r) => [r.time, briefTideText(r)])",
                         ["3:15 AM", "AM low 0.2 m at 3:15 AM{z}"]),
    "a swell due": (f"offAt('{LATE}', Date.parse('2026-12-23T04:00:00Z'))", "10:30 PM{z}"),
    "a swell due tomorrow": ("offAt('2026-12-23T14:15:00Z', Date.parse('2026-12-23T04:00:00Z'))",
                             "6:15 AM{z} tomorrow"),
    "a span says its zone once": ("offSpan(['2026-12-23T07:48:00Z', '2026-12-23T08:05:00Z'],"
                                  " Date.parse('2026-12-23T04:00:00Z'))", "11:48 PM–12:05 AM{z} tomorrow"),
    "a span on a later day": ("offSpan(['2026-12-25T14:43:00Z', '2026-12-25T15:00:00Z'],"
                              " Date.parse('2026-12-23T04:00:00Z'))", "Dec 25, 6:43 AM–7:00 AM{z}"),
    "NWS's discussion": ("nwsSentence({nws: {issued_utc: '%s'}, nws_word: 'santa_ana', comparison: 'agree',"
                         " regime: 'santa_ana', hour_utc: '2026-12-23T22:00:00Z'})" % LATE,
                         "NWS San Diego’s latest Area Forecast Discussion (Dec 22, 10:30 PM{z}) also calls it"
                         " a Santa Ana."),
    "a reading missing since that day": (f"patSince('{LATE}', '2026-12-23T07:00:00Z')", "10:30 PM{z}"),
    "a reading missing since another day": (f"patSince('{LATE}', '2026-12-23T22:00:00Z')", "Dec 22"),
    "the pattern's noon": ("patHour('2026-12-23T20:00:00Z')", "noon{z}"),
    "the pattern's midnight": ("patHour('2026-12-23T08:00:00Z')", "midnight{z}"),
    "the pattern's hour": ("patHour('2026-12-23T07:00:00Z')", "11 PM{z}"),
    "a warning's end": ("patUntil('2026-12-23T03:00:00Z')", "7 PM{z} Tue"),
}


def said(want, zone: str):
    return [w.replace("{z}", zone) for w in want] if isinstance(want, list) else want.replace("{z}", zone)


@lru_cache(maxsize=None)
def places(zone: str) -> list:
    """Every place's words from `zone`, in one run."""
    return run("[" + ", ".join(expr if place != "the tide's words" else f"{expr}[0]"
                               for place, (expr, _) in PLACES.items()) + "]", zone)


@pytest.mark.parametrize("place", PLACES)
def test_each_place_reads_san_diegos_clock(place):
    i, want = list(PLACES).index(place), PLACES[place][1]
    assert places(HOME)[i] == said(want, "")
    for zone in AWAY:
        assert places(zone)[i] == said(want, " PST"), zone


def test_the_zone_is_the_moments_own_and_only_where_the_clocks_differ():
    """PDT in summer, PST in winter, whatever the date it is read on. Phoenix
    keeps San Diego's clock in summer and not in winter."""

    both = f"[clock('{LATE}'), clock('{SUMMER}')]"
    assert run(both, HOME) == ["10:30 PM", "10:30 PM"]
    for zone in AWAY:
        assert run(both, zone) == ["10:30 PM PST", "10:30 PM PDT"], zone
    assert run(both, PHOENIX) == ["10:30 PM PST", "10:30 PM"]


# San Diego's clock goes back at 09:00Z on 1 Nov 2026 and on at 10:00Z on
# 14 Mar 2027; London's a week before and a fortnight after.
CHANGES = ["2026-11-01T08:30:00Z", "2026-11-01T09:30:00Z", "2027-03-14T09:30:00Z", "2027-03-14T10:30:00Z"]


def test_the_hour_the_clocks_change():
    expr = f"{json.dumps(CHANGES)}.map(clock)"
    assert run(expr, HOME) == ["1:30 AM", "1:30 AM", "1:30 AM", "3:30 AM"]
    for zone in AWAY:
        assert run(expr, zone) == ["1:30 AM PDT", "1:30 AM PST", "1:30 AM PST", "3:30 AM PDT"], zone
    # A span over it says both, or it would say one of them wrong.
    span = "offSpan(['2026-11-01T08:50:00Z', '2026-11-01T09:10:00Z'], Date.parse('2026-11-01T08:00:00Z'))"
    assert run(span, LONDON) == "1:50 AM PDT–1:10 AM PST"


def test_the_offset_is_san_diegos_every_hour_round_both_changes():
    """`CoastTime.at` against the browser's own San Diego clock, three days
    round each change, from a zone that changes on other days."""

    expr = ("['2026-10-31', '2027-03-13'].map((d) => { let bad = 0;"
            " for (let i = 0; i < 144; i++) { const ms = Date.parse(d + 'T00:00:00Z') + i * 1800000;"
            " const p = CoastTime.at(ms); const want = new Date(ms).toLocaleString('en-US',"
            " {timeZone: COAST_TZ, hourCycle: 'h23', year: 'numeric', month: 'numeric', day: 'numeric',"
            " hour: 'numeric', minute: 'numeric'});"
            " const [m, dd, y, h, mi] = want.match(/\\d+/g).map(Number);"
            " if (p.y !== y || p.m + 1 !== m || p.d !== dd || p.h !== h || p.min !== mi) bad += 1; }"
            " return bad; })")
    assert run(expr, LONDON) == [0, 0]


def test_the_tide_curve_says_the_zone_once():
    """Four times with a zone each do not fit a phone's chart, so its title
    says it; a curve over a clock change names both."""

    day = "tideZone({start_utc: '2026-12-23T08:00:00Z', end_utc: '2026-12-24T08:00:00Z'})"
    change = "tideZone({start_utc: '2026-11-01T07:00:00Z', end_utc: '2026-11-02T08:00:00Z'})"
    assert [run(day, HOME), run(change, HOME)] == ["", ""]
    for zone in AWAY:
        assert [run(day, zone), run(change, zone)] == [" (PST)", " (PDT/PST)"], zone


def test_the_pickers_days_are_san_diegos():
    """A run's hours 7 PM to 4 AM at San Diego over midnight: two days there,
    though New York's midnight falls at 9 PM and London's at 4 PM."""

    expr = ("(STEPS = ['2026-12-23T03', '2026-12-23T06', '2026-12-23T09', '2026-12-23T12']"
            ".map((h) => ({valid_utc: h + ':00:00Z'})), seekDays(),"
            " [SEEK_DAYS, el.innerHTML.split('</option>').slice(0, 2), STEPS.map((s) => seekMinute(s.valid_utc))])")
    want = [[{"key": "2026-12-22", "steps": [0, 1]}, {"key": "2026-12-23", "steps": [2, 3]}],
            ["Tuesday Dec 22", "Wednesday Dec 23"], [19 * 60, 22 * 60, 60, 4 * 60]]
    for zone in (HOME, *AWAY):
        assert run(expr, zone) == want, zone


def test_ages_and_countdowns_run_on_the_readers_real_now():
    """BRIEFING §18: a duration has no zone, so it is the same everywhere."""

    code = CODE + lift("ageHours") + lift("ago") + lift("TURN_NOW_MIN") + "const TURN_SIGNAL = {low: ''};\n" + lift("turnCountdown")
    expr = ("[ago(ageHours('2026-12-23T17:46:00Z')),"
            " turnCountdown([{event: 'low', valid_utc: '2026-12-23T22:07:00Z'}], Date.now())]")
    for zone in (HOME, *AWAY):
        assert run(expr, zone, code=code) == ["2 h 14 min ago", "Low turn in ~2 h 7 min"], zone


def test_a_24_hour_readers_times_keep_their_format():
    """Only the zone is San Diego's: how a time is written stays the
    reader's. "17:00" is never cut to "17"."""

    expr = "[clock('2026-12-24T01:00:00Z'), patHour('2026-12-24T01:00:00Z'), alertClock('2026-12-24T01:00:00Z')]"
    assert run(expr, LONDON, locale="en_GB") == ["17:00 PST", "17:00 PST", "17:00 PST Wed"]


def test_the_docs_pages_times():
    code = lift("COAST_TZ", DOCS) + lift("when", DOCS)
    expr = f"[when('{LATE}'), when('{SUMMER}')]"
    assert run(expr, HOME, code=code) == ["Tuesday, Dec 22, 10:30 PM", "Tuesday, Jul 14, 10:30 PM"]
    for zone in AWAY:
        assert run(expr, zone, code=code) == ["Tuesday, Dec 22, 10:30 PM PST", "Tuesday, Jul 14, 10:30 PM PDT"], zone
    assert "Times and days are San Diego's, wherever you read them." in re.sub(r"\s+", " ", DOCS)


#: What may still read the reader's zone: nothing on a card since the Charts
#: moved (docs/handoff.md, item 73).
CHARTS: set[str] = set()
READERS = re.compile(r"\.toLocale(?:Date|Time)?String\((?:undefined|\))|\.toDateString\(|\.getTimezoneOffset\("
                     r"|\.get(?:Hours|Minutes|Date|Day|Month|FullYear)\(|DateTimeFormat\(undefined")

# A count or a distance written with its commas, not a time.
NUMBERS = re.compile(r"(?:\bn|Math\.round\([^`]*?\))\.toLocaleString\(\)")


def readers_zone(text: str) -> set[str]:
    """The top-level names whose code reads a time in the reader's own zone."""
    found, name = set(), "(top)"
    for line in text.splitlines():
        top = re.match(r"(?:async )?(?:const|let|function) (\w+)", line)
        name = top.group(1) if top else name
        code = re.sub(r"(^|\s)//.*", "", line)
        code = NUMBERS.sub("", code)
        if READERS.search(code) and "timeZone:" not in code:
            found.add(name)
    return found


def test_no_new_time_is_left_in_the_readers_zone():
    # CoastTime asks the reader's offset, to know when to name the zone.
    assert readers_zone(PAGE) == CHARTS | {"CoastTime"}
    # docs.html's one formatter, its zone in a spread (`coast`): run above.
    assert readers_zone(DOCS) == {"when"}
    # The control: the scan sees one.
    assert readers_zone("const x = (iso) => new Date(iso).toLocaleString(undefined, {});") == {"x"}

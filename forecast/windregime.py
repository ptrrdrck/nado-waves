"""Which wind regime is blowing at Coronado: classified from measurements, scored against NWS.

Run: ``python -m forecast.windregime --out docs/wind_regime.md``.

Reports, never edits: nothing on the page reads this module (BRIEFING §65,
docs/design/tide_wind_sun.md "Wind regimes"). It answers the owner's question
of 2026-12-02 -- can the wind be classified as Santa Ana, pre-frontal
southerly, Catalina eddy, sea breeze, ... -- by writing the rules down,
running them over six years of METARs, and scoring them against labels a
forecaster wrote: NWS San Diego's wind and fire-weather warnings (what they
say the wind is doing, ``collector.vtecwind``) and its forecast discussions
(the regimes they name, ``collector.afd``). Neither label is an observation
of the regime, and both are scored as what they are.

Inputs, one row per hour (`hourly`), each station's report nearest the hour
within `NEAREST_MIN`, never filled across a gap:

* KNZY: wind, gust, temperature, dewpoint, sea-level pressure, ceiling, rain.
* SAN - TPH and SAN - DAG sea-level pressure (hPa): the Santa Ana gradients
  NWS San Diego's discussions cite; negative is offshore.
* SAN - LAX: the pressure difference along the Bight's coast.
* KCRQ, KSNA, KLAX: wind direction along the coast to the north (the eddy).

Trade winds are not a class: Coronado is north of the trade-wind belt, and
the report counts how often six years of discussions name them.
"""

from __future__ import annotations

import argparse
import bisect
import csv
import math
import re
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from collector.common import DEFAULT_DATA_DIR
from . import daylight
from .briefing import humidity, parse_metar

LOCAL = ZoneInfo("America/Los_Angeles")
ISO = "%Y-%m-%dT%H:%M:%SZ"

STATIONS = ("KNZY", "KSAN", "KTPH", "KDAG", "KLAX", "KSNA", "KCRQ")
COAST_NORTH = ("KCRQ", "KSNA", "KLAX")

#: A report stands for the hour it is nearest, within this many minutes.
NEAREST_MIN = 30

SLP = re.compile(r"\bSLP(\d{3})\b")
WSHFT = re.compile(r"\bWSHFT (\d{2})?(\d{2})\b")
CLOUD = re.compile(r"\b(BKN|OVC|VV)(\d{3})\b")


def slp_hpa(raw: str) -> float | None:
    """Sea-level pressure from the remarks' SLP group (tenths of hPa, the
    leading 9 or 10 dropped): 000-499 is 1000.0-1049.9, 500-999 is
    950.0-999.9. ``SLPNO`` and a missing group are None."""

    rmk = raw.partition(" RMK ")[2]
    m = SLP.search(rmk)
    if not m:
        return None
    n = int(m.group(1))
    return (1000.0 if n < 500 else 900.0) + n / 10


def wind_shift(raw: str, at: datetime) -> datetime | None:
    """When a report's `WSHFT` remark says the wind shifted (HHMM, or the
    minutes alone within the report's hour), the last such time at or before
    the report; None with no remark or an impossible time. A report repeats
    the remark for as long as it applies, so its own time is not the shift's."""

    m = WSHFT.search(raw)
    if not m:
        return None
    hour, minute = at.hour if m[1] is None else int(m[1]), int(m[2])
    if hour > 23 or minute > 59:
        return None
    t = at.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if t > at:
        t -= timedelta(hours=1) if m[1] is None else timedelta(days=1)
    return t


def ceiling_ft(raw: str) -> int | None:
    """The lowest broken, overcast or vertical-visibility layer, feet; None
    when the report has none (clear or scattered skies, or no sky group)."""

    body = raw.partition(" RMK ")[0]
    heights = [int(h) * 100 for _, h in CLOUD.findall(body)]
    return min(heights) if heights else None


@dataclass
class Report:
    at: datetime
    wind_from: int | None
    wind_kt: int | None
    gust_kt: int | None
    variable: bool
    air_c: float | None
    dew_c: float | None
    slp: float | None
    ceiling: int | None
    rain: bool
    shift_at: datetime | None = None    # the wind shift its remark logs


def _int(value: str) -> int | None:
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return None


def station_reports(data_dir: Path, station: str, *, history: bool = True) -> list[Report]:
    """Every stored report of one station: the IEM history and the live
    archive merged by time, the live row kept where both hold one
    (BRIEFING §65: the two archives disagree on 3% of shared reports, the
    corrected and uncorrected versions of the same observation).
    `history=False` reads the live archive alone (the LIVE box: the history
    ends where the forward collection began)."""

    rows: dict[str, dict] = {}
    paths = [Path(data_dir) / "wind" / f"{station}.csv"]
    if history:
        paths.insert(0, Path(data_dir) / "wind" / "history" / f"{station}.csv")
    for path in paths:
        if path.exists():
            with path.open(newline="", encoding="utf-8") as fh:
                for row in csv.DictReader(fh):
                    if row.get("observed_utc") and row.get("raw"):
                        rows[row["observed_utc"]] = row
    out = []
    for stamp in sorted(rows):
        row = rows[stamp]
        raw = row["raw"]
        met = parse_metar(raw)
        stamped = datetime.strptime(stamp, ISO).replace(tzinfo=timezone.utc)
        out.append(Report(
            at=stamped,
            wind_from=_int(row.get("wind_from_deg")),
            wind_kt=_int(row.get("wind_kt")),
            gust_kt=_int(row.get("gust_kt")),
            variable=row.get("variable") == "1",
            air_c=met["air_c"], dew_c=met["dew_c"], slp=slp_hpa(raw),
            ceiling=ceiling_ft(raw), rain=bool(met["kinds"]),
            shift_at=wind_shift(raw, stamped)))
    return out


def by_hour(reports: list[Report]) -> dict[datetime, Report]:
    """Each hour's report: the routine one (it carries sea-level pressure)
    nearest the top of the hour within `NEAREST_MIN`, else the nearest
    special. Routine first, not nearest first: a special at :58 beside the
    routine report at :52 took the hour's pressure away (1 Dec 2026, half
    the storm's hours had no SAN-TPH or 12 h tendency)."""

    best: dict[datetime, tuple[float, int, Report]] = {}
    for r in reports:
        hour = (r.at + timedelta(minutes=30)).replace(minute=0, second=0, microsecond=0)
        dist = abs((r.at - hour).total_seconds()) / 60
        if dist > NEAREST_MIN:
            continue
        key = (0 if r.slp is not None else 1, dist)
        if hour not in best or key < best[hour][:2]:
            best[hour] = (*key, r)
    return {h: v[2] for h, v in best.items()}


@dataclass
class Hour:
    at: datetime
    knzy: Report | None
    grad_tph: float | None = None
    grad_dag: float | None = None
    along: float | None = None
    tendency12: float | None = None
    coast: dict[str, Report | None] = field(default_factory=dict)
    #: The shift logged by KNZY's last report with a `WSHFT` remark, routine
    #: or special, in the `SHIFT_WINDOW_H` hours up to this one.
    shift: datetime | None = None

    @property
    def local(self) -> datetime:
        return self.at.astimezone(LOCAL)

    @property
    def rh(self) -> float | None:
        k = self.knzy
        if k is None or k.air_c is None or k.dew_c is None:
            return None
        return humidity(k.air_c, k.dew_c)


def _diff(a: Report | None, b: Report | None) -> float | None:
    if a is None or b is None or a.slp is None or b.slp is None:
        return None
    return round(a.slp - b.slp, 1)


def hourly(data_dir: Path = DEFAULT_DATA_DIR, *, history: bool = True) -> list[Hour]:
    """One row per hour KNZY reported, with the regional differences where
    both stations reported that hour too."""

    reports = {s: station_reports(data_dir, s, history=history) for s in STATIONS}
    st = {s: by_hour(rs) for s, rs in reports.items()}
    shifts = [r for r in reports["KNZY"] if r.shift_at is not None]
    logged = [r.at for r in shifts]
    knzy = st["KNZY"]
    out = []
    for at in sorted(knzy):
        san = st["KSAN"].get(at)
        k = knzy[at]
        before = knzy.get(at - timedelta(hours=12))
        i = bisect.bisect_right(logged, at)
        recent = i and at - logged[i - 1] <= timedelta(hours=SHIFT_WINDOW_H)
        out.append(Hour(
            at=at, knzy=k,
            grad_tph=_diff(san, st["KTPH"].get(at)),
            grad_dag=_diff(san, st["KDAG"].get(at)),
            along=_diff(san, st["KLAX"].get(at)),
            tendency12=_diff(k, before),
            coast={s: st[s].get(at) for s in COAST_NORTH},
            shift=shifts[i - 1].shift_at if recent else None))
    return out


# ------------------------------------------------------------------ labels

#: NWS zones for San Diego County's coast and valleys, the nearest the
#: warnings come to Coronado.
SAN_DIEGO_ZONES = {"CAZ043", "CAZ050"}

#: Warnings and advisories only: a watch says a wind may come.
LABEL_EVENTS = {("WI", "Y"), ("HW", "W"), ("EW", "W"), ("FW", "W")}

COMPASS = re.compile(r"\b(north|northeast|east|southeast|south|southwest|west|northwest)"
                     r"(?:erly)?\b", re.I)
OFFSHORE_WORDS = {"north", "northeast", "east"}
SANTA_ANA = re.compile(r"\bsanta[\s-]+anas?\b", re.I)
#: "Santa Ana" as a place, not a wind: NWS San Diego's zone "Santa Ana
#: Mountains and Foothills", the river, the city's airport. Struck from a
#: sentence before it can name the regime (found 2026-12-11: with the
#: section below, 30% of the days the label had "Santa Ana" named now).
SANTA_ANA_PLACE = re.compile(r"\bsanta[\s-]+ana\s+(?:mountains?|mtns?\b|mts\b\.?|foothills?|range|river|canyon"
                             r"|valley|college|airport)\b", re.I)
#: The discussion's list of the products in force, by zone. The warnings are
#: their own label (`collector.vtecwind`); read here, every Flood Watch for
#: "...Santa Ana Mountains and Foothills" named a Santa Ana now.
PRODUCTS_SECTION = "SGX WATCHES/WARNINGS/ADVISORIES"


#: "Santa Ana" in a list of places: "the Santa Ana and San Bernardino
#: mountains", "the San Bernardino, Santa Ana and Riverside County mountains",
#: "Santa Ana and Riverside" (the cities). Found 2026-12-13 in the hand-read
#: sample (45 sentences); only the listed name is struck, so a sentence that
#: names the wind elsewhere still does.
_PLACES = r"(?:san\s+bernardino|riverside|san\s+gabriel|san\s+jacinto|san\s+diego|orange|los\s+angeles|ventura|cajon)"
SANTA_ANA_LISTED = re.compile(r"\bsanta[\s-]+ana(?=\s*(?:,|and\b|/|&)\s*(?:the\s+)?" + _PLACES + r")"
                              r"|(?<=,)\s*(?:and\s+)?santa[\s-]+ana\b(?!\s+(?:winds?|events?|conditions|pattern|weather|type|season|flow))"
                              r"(?=[^.]{0,60}?\bmountains\b)"
                              r"|(?<=\band)\s+santa[\s-]+ana\b(?=\s+(?:county\s+)?mountains\b)", re.I)


def names_santa_ana(text: str) -> bool:
    """Whether a text names the Santa Ana WIND: once its place names are
    struck, "Santa Ana" is still there."""

    return bool(SANTA_ANA.search(SANTA_ANA_LISTED.sub("", SANTA_ANA_PLACE.sub("", text))))

#: The first "now" rule (2026-12-10), kept to be measured against: a word
#: anywhere in the sentence. It passed forecasts ("a prolonged period of
#: offshore flow that will continue into next week"; "currently forecast to
#: develop ... on Saturday"), and against 300 hand-read sentences its
#: precision for "about now" was about two in three (evidence
#: 2026-12-13-regime-now-label). The label uses `about_now`.
PRESENT = re.compile(r"\b(?:currently|this\s+(?:morning|afternoon|evening)|today|tonight|ongoing"
                     r"|continu\w*|remains?|remaining|persist\w*|are\s+(?:now\s+)?(?:occurring|blowing))\b",
                     re.I)

WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
#: A weekday: the name, or an abbreviation beside a slash or dash ("Sat/Sun"),
#: never the bare word "sun".
_WEEKDAY = re.compile(r"\b(?:(monday|tuesday|wednesday|thursday|friday|saturday|sunday)"
                      r"|(?<=/)(mon|tue|tues|wed|thu|thur|thurs|fri|sat|sun)\b"
                      r"|(mon|tue|tues|wed|thu|thur|thurs|fri|sat|sun)(?=\s*[/-]))", re.I)
#: The issuing day named outright, or a pattern stated as under way. Not
#: "currently forecast", "currently looking", "Currently, guidance shows".
_FORECAST_SPEAK = (r"forecast|expected|favou?r|look|guidance|models?|lean|indicat|show|on\s+track"
                   r"|uncertain|anticipat|predict|project|progg|appear|suggest|depict|support")
TODAY = re.compile(
    r"\b(?:today|this\s+(?:morning|afternoon|evening)|tonight|overnight|so\s+far"
    r"|ongoing|underway|in\s+place"
    r"|current(?:ly)?\b(?!,?\s+(?:\w+\s+){0,3}?(?:" + _FORECAST_SPEAK + r"))"
    r"|(?:is|are)\s+(?:now\s+)?(?:blowing|occurring|present|developing|moving|spreading|pushing)"
    r"|ha(?:s|ve)\s+(?:now\s+)?(?:begun|developed|turned|arrived|moved|allowed|brought|spread|set\s+up)"
    r"|observed)\b", re.I)
#: Words that carry a pattern already in force on through a later bound
#: ("will continue through Friday"). Not the models' or the forecast's
#: continuing ("guidance continues to show ... on Thursday", "remains on
#: track", "uncertainty remains").
CONTINUING = re.compile(r"\b(?:continues|remains|persists|prevails|lingers|hangs\s+on"
                        r"|will\s+(?:\w+\s+)?(?:continue|persist|prevail|linger|remain)|here\s+to\s+stay"
                        r"|(?:is|are)\s+(?:still\s+)?(?:continuing|persisting|lingering|ongoing|remaining)"
                        r"|continue(?=,|\s+(?:to\s+(?:blow|gust|bring|impact|affect|spread|weaken|decrease|diminish|subside)"
                        r"|across|over|in|along|this|today|but)))\b", re.I)
#: A hedge or a condition: a forecast, whatever its verb.
HEDGE = re.compile(r"^\s*if\b|\b(?:would|could|might|may|possible|possibly|potential|chances?|likely|expected"
                   r"|anticipated|forecast)\b", re.I)
#: The pattern said to begin: with no time on the issuing day, its
#: "continue" is the continuing of something not yet started ("This
#: initiates what looks like a prolonged period of offshore flow that will
#: continue into next week", 5-7 Jan 2026, before it began on the 10th).
STARTS = re.compile(r"\b(?:initiat\w*|begin\w*|start\w*|develop\w*|sets?\s+up|setting\s+up|ushers?|returns?"
                    r"|redevelop\w*|build\w*\s+in|takes?\s+over)\b", re.I)
#: The pattern said to be absent.
NEGATED = re.compile(r"\b(?:not|no|aren't|isn't|won't|without|absence|lack)\b", re.I)
NOT_CONTINUING = re.compile(
    r"\b(?:guidance|models?|ensembles?|solutions?|forecast|uncertainty|confidence|signal|trend)\s+"
    r"(?:\w+\s+)?(?:continu\w*|remains?)\b"
    r"|\bcontinu\w*\s+to\s+(?:show|indicate|suggest|depict|favou?r|struggle|point|advertise|support|signal"
    r"|keep|be\s+(?:consistent|uncertain))\b"
    r"|\bremains?\s+(?:on\s+track|uncertain|unclear|to\s+be\s+seen|low|high|in\s+question|the\s+(?:same|case))\b"
    r"|\bwill\s+then\s+\w+\b|\bthere\s+remains?\b|\bremains?\s+(?:a\s+lot\s+of\s+|some\s+|considerable\s+)?(?:spread|uncertainty|disagreement)\b"
    r"|\bcontinu\w*\s+to\s+be\s+(?:likely|expected|possible|forecast|favou?red)\b",
    re.I)
#: A later time.
LATER = re.compile(
    r"\b(?:tomorrow|next\s+week|(?:early|mid|late|middle\s+of)\s*-?\s*next\s+week|later\s+(?:this|in\s+the)\s+week"
    r"|(?:late|end\s+of\s+the|latter\s+half\s+of\s+the|middle\s+of\s+the|mid)\s*-?\s*week"
    r"|(?:late|later|end\s+of)\s+this\s+week"
    r"|this\s+coming|the\s+following|next\s+(?:round|event|system|trough|storm))\b", re.I)
WEEKEND = re.compile(r"\b(?:this\s+)?weekend\b", re.I)
PART_OF_DAY = re.compile(r"\b(?:through|by|during|in|until|into)\s+the\s+((?:early\s+|late\s+)?(?:morning|afternoon|evening))\b"
                         r"|\b(mid-?morning|mid-?day|midday|sunrise|daybreak)\b", re.I)
SPAN_JOIN = re.compile(r"\s*(?:and|through|thru|into|to|-|&|/)\s*(?:the\s+)?(?:early\s+|late\s+)?", re.I)
#: A later time that only ends a span ("into next week", "through Friday")
#: says nothing about when the span began.
BOUND = re.compile(r"\b(?:through|thru|into|until|till)\s+(?:the\s+)?(?:\w+\s+){0,2}$", re.I)
#: A discussion's bullet lists ("Key Points: * ... * ...") and section
#: run-ins ("...") reach the archive as one "sentence"; each part has its own
#: time.
SEGMENT = re.compile(r"\s\*+\s*|\*{2,}|^\*\s*|\s-\s(?=[A-Z])")

#: A class's word used for something that is not its surface wind: a
#: southerly or south-westerly flow aloft (the monsoon's steering flow, a
#: trough's south-westerlies at 500 mb) and a swell from a tropical storm or a
#: south wind. In the hand-read sample these were a third of the southerly
#: sentences not about now. Struck like "Santa Ana" the place.
NOT_THE_WIND = {
    "southerly": re.compile(r"\b(?:aloft|mid[\s-]*levels?|upper[\s-]*levels?|\d{3}\s*mb|monsoon\w*|swell)\b", re.I),
    "tropical": re.compile(r"\b(?:swells?|surf)\b", re.I),
    "offshore": re.compile(r"\boffshore\s+(?:flow|winds?)\s+aloft\b", re.I),
}


def names_wind(sentence: str, cls: str) -> bool:
    """Whether a sentence the collector matched for `cls` is about that
    pattern's air at all: "Santa Ana" not only as a place, "southerly" not
    only aloft, "tropical" not only a swell."""

    if cls == "santa_ana":
        return names_santa_ana(sentence)
    pat = NOT_THE_WIND.get(cls)
    return not (pat and pat.search(sentence))


def _class_pattern(cls: str) -> re.Pattern | None:
    from collector.afd import CLASSES
    return CLASSES.get(cls)


def _marks(text: str, issued: datetime) -> list[tuple[int, int, bool]]:
    """Time expressions in a text: (start, end, is the issuing day). Later
    times that only end a span are left out."""

    today = WEEKDAYS[issued.weekday()][:3]
    out = [(m.start(), m.end(), True) for m in TODAY.finditer(text)]
    for m in _WEEKDAY.finditer(text):
        # The issuing day's own name is most often next week's ("greater
        # warming on Thursday" in a Thursday discussion): not a mark either way.
        if next(g for g in m.groups() if g).lower()[:3] != today:
            out.append((m.start(), m.end(), False))
    for m in WEEKEND.finditer(text):
        out.append((m.start(), m.end(), issued.weekday() >= 5))
    out += [(m.start(), m.end(), False) for m in LATER.finditer(text)]
    # "through the morning" is this morning before noon, "the evening" this
    # evening before six; later in the day they are the next day's.
    for m in PART_OF_DAY.finditer(text):
        word = (m.group(1) or m.group(2)).lower()
        cutoff = 12 if "morning" in word or "sunrise" in word or "daybreak" in word else 18
        if issued.hour < cutoff:
            out.append((m.start(), m.end(), True))
    marks = [(a, b, now) for a, b, now in out if now or not BOUND.search(text[:a])]
    # A span that starts on the issuing day ("today and Monday", "today
    # through Wednesday") is the issuing day's.
    for a, b, now in list(marks):
        if not now and any(n and 0 <= a - e <= 14 and SPAN_JOIN.fullmatch(text[e:a]) for _, e, n in marks):
            marks.remove((a, b, now))
    return marks


def _segment_now(text: str, issued: datetime, mentions: list[tuple[int, int]]) -> bool:
    if mentions and any(NEGATED.search(text[max(0, s - 18):s]) for s, _ in mentions):
        return False
    if re.search(r"\bnot\s+(?:expected|anticipated|likely|forecast)\b", text, re.I):
        return False
    marks = _marks(text, issued)
    if marks and mentions:
        def dist(mk):
            return min(max(mk[0] - e, s - mk[1], 0) for s, e in mentions)
        return min(marks, key=lambda mk: (dist(mk), mk[2]))[2]
    if marks:
        return any(now for _, _, now in marks)
    return bool(CONTINUING.search(NOT_CONTINUING.sub("", text))) and not HEDGE.search(text) \
        and not STARTS.search(text)


def about_now(sentence: str, issued: datetime, cls: str | None = None) -> bool:
    """Whether a discussion sentence says the pattern `cls` names is in force
    on the local day it was issued (`issued`, local time).

    Read part by part (a bullet list is many parts) and, in each part naming
    the class, by the time expression nearest the class's word: the issuing
    day ("today", "tonight", its own weekday, "currently" but not "currently
    forecast", "has developed") or a later one ("tomorrow", another weekday,
    "next week"; not one that only ends a span, "through Friday"). With no
    time expression, a word carrying the pattern on ("continues", "remains",
    "persists") says it is in force. Measured against hand labels (evidence
    2026-12-13-regime-now-label) before it was used: sentences, then days."""

    pat = _class_pattern(cls) if cls else None
    if cls == "santa_ana":
        sentence = SANTA_ANA_LISTED.sub("Santa-Ana-place", SANTA_ANA_PLACE.sub("Santa-Ana-place", sentence))
    parts = [p for p in SEGMENT.split(sentence) if p and p.strip()]
    hits = []
    for p in parts:
        mentions = [(m.start(), m.end()) for m in pat.finditer(p)] if pat else []
        if mentions or not pat:
            hits.append((p, mentions))
    if not hits:
        hits = [(sentence, [])]
    return any(_segment_now(p, issued, m) for p, m in hits)


def _t(stamp: str) -> datetime | None:
    try:
        return datetime.strptime(stamp, ISO).replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return None


def _local_days(start: datetime, end: datetime) -> list[date]:
    days, d = [], start.astimezone(LOCAL).date()
    last = end.astimezone(LOCAL).date()
    while d <= last:
        days.append(d)
        d += timedelta(days=1)
    return days


@dataclass
class WarningEvent:
    key: str
    kind: str
    start: datetime
    end: datetime
    zones: set[str]
    text: str

    @property
    def directions(self) -> list[str]:
        return [w.lower() for w in COMPASS.findall(self.text)]

    @property
    def santa_ana(self) -> bool:
        """Named Santa Ana, or its first stated direction is N, NE or E."""

        dirs = self.directions
        return names_santa_ana(self.text) or bool(dirs and dirs[0] in OFFSHORE_WORDS)

    @property
    def onshore(self) -> bool:
        dirs = self.directions
        return bool(dirs) and dirs[0] in {"south", "southwest", "west", "northwest"} \
            and not names_santa_ana(self.text)


def warning_events(data_dir: Path = DEFAULT_DATA_DIR) -> list[WarningEvent]:
    out = []
    for path in sorted((Path(data_dir) / "regime" / "vtec").glob("*.csv")):
        with path.open(newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if (r["phenomena"], r["significance"]) not in LABEL_EVENTS:
                    continue
                a, b = _t(r["issue_utc"]), _t(r["expire_utc"])
                if a is None or b is None or b < a:
                    continue
                out.append(WarningEvent(
                    key=f"{r['year']}.{r['phenomena']}.{r['significance']}.{r['eventid']}",
                    kind=r["phenomena"], start=a, end=b, zones=set(r["zones"].split(";")),
                    text=f"{r['headline']} {r['what']}"))
    return out


@dataclass
class Discussions:
    """Which local days have a discussion at all, and on which a class was
    named in a sentence about now."""

    covered: set[date] = field(default_factory=set)
    named: dict[str, set[date]] = field(default_factory=lambda: defaultdict(set))
    named_any: dict[str, set[date]] = field(default_factory=lambda: defaultdict(set))
    #: The same under the first "now" rule (`PRESENT`), kept so the report
    #: can show what the correction moved.
    named_present: dict[str, set[date]] = field(default_factory=lambda: defaultdict(set))
    mentions: dict[str, int] = field(default_factory=lambda: defaultdict(int))
    quotes: list[tuple[datetime, str]] = field(default_factory=list)


def discussions(data_dir: Path = DEFAULT_DATA_DIR) -> Discussions:
    out = Discussions()
    base = Path(data_dir) / "regime" / "afd"
    for path in sorted(base.glob("*_products.csv")):
        with path.open(newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                t = _t(r["issued_utc"])
                if t:
                    out.covered.add(t.astimezone(LOCAL).date())
    for path in sorted(base.glob("*_sentences.csv")):
        with path.open(newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                t = _t(r["issued_utc"])
                if t is None:
                    continue
                if r["section"].strip().upper() == PRODUCTS_SECTION:
                    continue
                local = t.astimezone(LOCAL)
                day = local.date()
                classes = [c for c in r["classes"].split(";") if c and names_wind(r["sentence"], c)]
                for c in classes:
                    now = about_now(r["sentence"], local, c)
                    out.mentions[c] += 1
                    out.named_any[c].add(day)
                    if now:
                        out.named[c].add(day)
                    if PRESENT.search(r["sentence"]):
                        out.named_present[c].add(day)
                if "gradient" in classes:
                    out.quotes.append((t, r["sentence"]))
    return out


# ------------------------------------------------------------------ rules

#: Thresholds, each chosen on TRAIN_YEARS alone and scored on TEST_YEARS
#: (docs/wind_regime.md shows both). hPa, knots, degrees FROM.
TRAIN_YEARS = (2021, 2022, 2023)
TEST_YEARS = (2024, 2025, 2026)

#: The offshore classes have no thresholds of their own: they are the two
#: tiers (`TIER_SA_*`, `TIER_OFF_*` below), per hour (owner's call,
#: 2026-12-13, tide_wind_sun.md).
FALLING_12H = -1.0     # KNZY's pressure fell this much in 12 h: a system approaching
RISING_12H = 2.0       # ... rose this much: one has passed (not swept)
PREFRONTAL_KT = 12     # KNZY's southerly at least this, wind or gust
POSTFRONTAL_KT = 12
#: Behind a front (BRIEFING §65, 2026-12-22): KNZY logged a wind shift this
#: recently, and its wind is sustained at this or more from `BEHIND`. Fixed
#: before its test, never fitted.
SHIFT_WINDOW_H = 12
BEHIND_KT = 10
BEHIND = (250, 350)        # WSW round to N
EDDY_COAST_MIN = 2     # of KCRQ, KSNA, KLAX reporting a southerly
EDDY_KT = 3
TROPICAL_DEW_C = 18.0

SOUTHERLY = (120, 240)     # SE through WSW
COAST_SOUTHERLY = (120, 220)
#: Onshore at KNZY, whose sea is west and south: BRIEFING §20 gives the sea
#: breeze as WNW-NW, but on the train years a light S-SSW wind made 5.5% of
#: all hours "other" in the daytime, and W-WNW 8.9% at night.
ONSHORE_DAY = (180, 330)
ONSHORE = (180, 350)
NORTHWEST = (280, 350)
OFFSHORE = (330, 130)      # NNW through SE, across north


def _in(sector: tuple[int, int], deg: int | None) -> bool:
    if deg is None:
        return False
    a, b = sector
    return a <= deg <= b if a <= b else (deg >= a or deg <= b)


def _speed(r: Report | None) -> int:
    if r is None:
        return 0
    return max(r.wind_kt or 0, r.gust_kt or 0)


REGIMES = ("santa_ana", "offshore_flow", "prefrontal", "behind_front", "postfrontal", "tropical", "eddy",
           "calm", "sea_breeze", "onshore_flow", "land_breeze", "other", "no data")


def offshore_gradient(h: Hour) -> bool | None:
    """Whether the hour is in either tier (offshore flow or stronger); None
    when neither gradient could be computed that hour."""

    t = tier(h)
    return None if t is None else t in TIERS


def sea_breeze_hours(h: Hour) -> bool:
    """10 AM to sunset + 1 h, local."""

    return (10 <= h.local.hour
            and h.at < daylight.sunset(h.local.date()) + daylight.EVENING_LAG)


def classify(h: Hour, skip: tuple[str, ...] = ()) -> str:
    """One hour's regime, first rule that holds, in `REGIMES` order. A rule
    that needs a quantity the hour lacks does not hold; "no data" is an hour
    whose KNZY report has no wind. A rule named in `skip` never holds, so
    its hours read as the next rule (the LIVE box: `BOX_SKIPS`)."""

    k = h.knzy
    if k is None or k.wind_kt is None:
        return "no data"
    d, kt, local = k.wind_from, _speed(k), h.local.hour
    t = tier(h)
    if t in TIERS:
        # The measured gradient makes the call, at the tiers' lines: "santa_ana"
        # past the Santa Ana tier's, "offshore_flow" past only the lower one.
        return t
    if h.tendency12 is not None and h.tendency12 <= FALLING_12H and _in(SOUTHERLY, d) \
            and kt >= PREFRONTAL_KT:
        return "prefrontal"
    if h.shift is not None and not k.variable and _in(BEHIND, d) and k.wind_kt >= BEHIND_KT:
        # Sustained, not gusts, as tested. It names a front that has passed:
        # its silence says nothing (12% / 19% of the days NWS names one).
        return "behind_front"
    if "postfrontal" not in skip and h.tendency12 is not None and h.tendency12 >= RISING_12H \
            and _in(NORTHWEST, d) and kt >= POSTFRONTAL_KT:
        return "postfrontal"
    if k.dew_c is not None and k.dew_c >= TROPICAL_DEW_C and _in((90, 220), d):
        return "tropical"
    south = sum(1 for r in h.coast.values()
                if r is not None and _in(COAST_SOUTHERLY, r.wind_from) and (r.wind_kt or 0) >= EDDY_KT)
    falling = h.tendency12 is not None and h.tendency12 <= FALLING_12H
    if "eddy" not in skip and south >= EDDY_COAST_MIN and not (10 <= local < 18) \
            and not k.rain and not falling:
        # Night and morning only: the afternoon sea breeze turns the coast's
        # wind too. Not while a system approaches: its southerly is
        # pre-frontal however light it is at KNZY.
        return "eddy"
    if kt == 0:
        return "calm"
    if k.variable:
        # A wind, 3-6 kt at KNZY, with no direction for a rule to read; it
        # was "calm" until the owner's report of 2026-12-22.
        return "other"
    day_over = h.at >= daylight.sunset(h.local.date()) + daylight.EVENING_LAG
    if sea_breeze_hours(h) and _in(ONSHORE_DAY, d):
        # To sunset + 1 h, where the land breeze's hours begin: it fades
        # after sunset, it does not stop (owner's calls, 2026-12-22).
        return "sea_breeze"
    if _in(ONSHORE, d):
        # Onshore outside the sea breeze's hours: the Pacific High's flow
        # and the marine layer, light at night.
        return "onshore_flow"
    if (local < 10 or day_over) and _in(OFFSHORE, d) and kt <= 10:
        # From sunset + 1 h (BRIEFING §65: it follows the sun, 2 h apart
        # summer to winter against 4-5 h on the clock) to 10 AM, which the
        # sun did not move.
        return "land_breeze"
    return "other"


# ------------------------------------------------------------------ scoring

@dataclass
class Score:
    days: int            # days both sides cover
    predicted: int       # days the rules call it (>= MIN_HOURS hours)
    labelled: int        # days the label names it
    both: int

    @property
    def precision(self) -> float | None:
        return self.both / self.predicted if self.predicted else None

    @property
    def recall(self) -> float | None:
        return self.both / self.labelled if self.labelled else None


#: Hours of a regime on a local day for the day to count as having it.
MIN_HOURS = 3
#: Hours KNZY must have reported in a local day for the day to be scored.
MIN_DAY_HOURS = 18


def day_regimes(hours: list[Hour]) -> tuple[dict[date, dict[str, int]], set[date]]:
    """Hours of each regime per local day, and the days with enough data."""

    counts: dict[date, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for h in hours:
        counts[h.local.date()][classify(h)] += 1
    covered = {d for d, c in counts.items() if sum(v for k, v in c.items() if k != "no data") >= MIN_DAY_HOURS}
    return counts, covered


def score(predicted: set[date], labelled: set[date], covered: set[date],
          years: tuple[int, ...]) -> Score:
    days = {d for d in covered if d.year in years}
    p, l = predicted & days, labelled & days
    return Score(len(days), len(p), len(l), len(p & l))


# ------------------------------------------------------------------ two tiers

#: The Santa Ana in two tiers (owner's calls, 2026-12-11, tide_wind_sun.md
#: "Wind regimes"). The measured gradient makes the call; the fit only places
#: each line, and places it where NWS San Diego's discussions use the tier's
#: word MORE OFTEN THAN NOT, on TRAIN_YEARS alone: "Santa Ana" where they name
#: Santa Ana, "offshore flow" where they name offshore flow or Santa Ana (a
#: Santa Ana is offshore flow too). Not F1: at an F1 line NWS uses the word
#: on under half the weakest days, and the box would say "NWS not naming it"
#: on most of them by construction. hPa, the strongest value the gradient held
#: for MIN_HOURS hours of a local day; at or below the line is in the tier.
TIER_SA_TPH = -8.0
TIER_SA_DAG = -3.0
TIER_OFF_TPH = -5.0
TIER_OFF_DAG = -2.0
#: The tiers' discussion classes: a tier's word, and what counts as NWS
#: naming it (`collector.afd.CLASSES`).
TIER_WORDS = {"santa_ana": ("santa_ana",), "offshore_flow": ("santa_ana", "offshore")}
TIERS = ("santa_ana", "offshore_flow")
MAJORITY = 0.5
#: A band with fewer days than this says nothing about its rate, and is
#: neither a reason to stop nor to go on.
TIER_MIN_BAND_DAYS = 10


def held(hours: list[Hour], attr: str) -> dict[date, float]:
    """Each local day's strongest value of a gradient held for MIN_HOURS
    hours (its MIN_HOURS-th lowest hourly value); days with fewer hours
    known are absent, not weak."""

    by_day: dict[date, list[float]] = defaultdict(list)
    for h in hours:
        v = getattr(h, attr)
        if v is not None:
            by_day[h.local.date()].append(v)
    return {d: sorted(v)[MIN_HOURS - 1] for d, v in by_day.items() if len(v) >= MIN_HOURS}


def band_rates(strength: dict[date, float], named: set[date], days: set[date],
               lo: int = -14, hi: int = 2) -> list[tuple[float, float, int, int]]:
    """(lower, upper, days, named) for each 1 hPa band (lower, upper], from
    the strongest; the first band takes everything below `lo`, the last
    everything above `hi`."""

    out = []
    for a in range(lo, hi + 1):
        lower = -99.0 if a == lo else float(a - 1)
        upper = 99.0 if a == hi + 1 else float(a)
        ds = [d for d in days if d in strength and lower < strength[d] <= upper]
        out.append((lower, upper, len(ds), sum(d in named for d in ds)))
    tail = [d for d in days if d in strength and strength[d] > hi]
    out.append((float(hi), 99.0, len(tail), sum(d in named for d in tail)))
    return out


def majority_line(bands: list[tuple[float, float, int, int]]) -> float | None:
    """The weakest band edge at and below which every band (of at least
    TIER_MIN_BAND_DAYS days) has NWS using the word on MAJORITY of its days:
    walking from the strongest band, the upper edge of the last band before
    the first one that falls short. None when even the strongest falls short."""

    line = None
    for lower, upper, n, k in bands:
        if n < TIER_MIN_BAND_DAYS:
            continue
        if k / n < MAJORITY:
            break
        line = upper
    return line


def tier(h: Hour, sa: tuple[float, float] | None = None,
         off: tuple[float, float] | None = None) -> str | None:
    """The hour's tier: "santa_ana", "offshore_flow", "none", or None when
    neither gradient is known. Either gradient at or below its line puts the
    hour in the tier."""

    sa = sa or (TIER_SA_TPH, TIER_SA_DAG)
    off = off or (TIER_OFF_TPH, TIER_OFF_DAG)
    if h.grad_tph is None and h.grad_dag is None:
        return None

    def past(line: tuple[float, float]) -> bool:
        return (h.grad_tph is not None and h.grad_tph <= line[0]) or \
            (h.grad_dag is not None and h.grad_dag <= line[1])

    return "santa_ana" if past(sa) else "offshore_flow" if past(off) else "none"


def tier_days(hours: list[Hour], **lines) -> dict[str, set[date]]:
    """Days in each tier, exclusive: Santa Ana with MIN_HOURS hours in it;
    offshore flow with MIN_HOURS hours at offshore flow or stronger and not a
    Santa Ana day."""

    sa: dict[date, int] = defaultdict(int)
    either: dict[date, int] = defaultdict(int)
    for h in hours:
        t = tier(h, **lines)
        if t in TIERS:
            either[h.local.date()] += 1
            if t == "santa_ana":
                sa[h.local.date()] += 1
    sa_days = {d for d, n in sa.items() if n >= MIN_HOURS}
    return {"santa_ana": sa_days,
            "offshore_flow": {d for d, n in either.items() if n >= MIN_HOURS} - sa_days}


def tier_report(hours: list[Hour], disc: Discussions, covered: set[date]) -> list[str]:
    """The report's two-tier section: the band rates the lines come from,
    the lines fitted against the ones in use, and each tier's agreement with
    the discussions both ways, train and test."""

    named = {t: set().union(*(disc.named[c] for c in TIER_WORDS[t])) for t in TIERS}
    train = {d for d in covered & disc.covered if d.year in TRAIN_YEARS}
    test = {d for d in covered & disc.covered if d.year in TEST_YEARS}
    yrs = f"{TRAIN_YEARS[0]}-{TRAIN_YEARS[-1]}"
    tyrs = f"{TEST_YEARS[0]}-{TEST_YEARS[-1]}"
    lines = ["", "## Two tiers: offshore flow and Santa Ana", "",
             "The owner's calls (2026-12-11): the measured gradient makes the call, and each tier's",
             "line sits where NWS's discussions use the tier's word more often than not -- \"Santa Ana\"",
             "where they name Santa Ana, \"offshore flow\" where they name offshore flow or Santa Ana.",
             f"Fitted on {yrs} alone; {tyrs} scored once. A day's strength is the strongest value the",
             f"gradient held for {MIN_HOURS} hours. A band of fewer than {TIER_MIN_BAND_DAYS} days is",
             "skipped, neither stopping the walk nor extending it.", ""]
    fitted = {}
    for attr, gname in (("grad_tph", "SAN-TPH"), ("grad_dag", "SAN-DAG")):
        strength = held(hours, attr)
        lines += [f"**{gname}**, share of days NWS uses the word, {yrs} (fitted) / {tyrs} (not seen):", "",
                  "| band, hPa | days | Santa Ana | offshore flow or Santa Ana |", "|---|---|---|---|"]
        rates = {(t, part): band_rates(strength, named[t], part_days)
                 for t in TIERS for part, part_days in (("train", train), ("test", test))}
        for i, (lower, upper, _, _) in enumerate(rates[("santa_ana", "train")]):
            if lower == -99.0:
                name = f"{upper:g} and below"
            elif upper == 99.0:
                name = f"above {lower:g}"
            else:
                name = f"{lower:g} to {upper:g}"
            cells = []
            for t in TIERS:
                a = rates[(t, "train")][i]
                b = rates[(t, "test")][i]
                cells.append(f"{_pct(a[3] / a[2]) if a[2] else '--'} / {_pct(b[3] / b[2]) if b[2] else '--'}")
            n = f"{rates[('santa_ana', 'train')][i][2]} / {rates[('santa_ana', 'test')][i][2]}"
            lines.append(f"| {name} | {n} | {cells[0]} | {cells[1]} |")
        for t in TIERS:
            fitted[(t, attr)] = majority_line(rates[(t, "train")])
        lines.append("")
    in_use = {("santa_ana", "grad_tph"): TIER_SA_TPH, ("santa_ana", "grad_dag"): TIER_SA_DAG,
              ("offshore_flow", "grad_tph"): TIER_OFF_TPH, ("offshore_flow", "grad_dag"): TIER_OFF_DAG}
    lines += ["| tier | SAN-TPH fitted | in use | SAN-DAG fitted | in use |", "|---|---|---|---|---|"]
    for t in TIERS:
        f = [fitted[(t, a)] for a in ("grad_tph", "grad_dag")]
        lines.append(f"| {t.replace('_', ' ')} | {'--' if f[0] is None else f'{f[0]:g}'} | "
                     f"{in_use[(t, 'grad_tph')]:g} | {'--' if f[1] is None else f'{f[1]:g}'} | "
                     f"{in_use[(t, 'grad_dag')]:g} |")

    days = tier_days(hours)
    sa_word, off_only = disc.named["santa_ana"], disc.named["offshore"] - disc.named["santa_ana"]
    lines += ["", "Each tier's days and what NWS's discussions said of them (either gradient, the lines in",
              f"use; {yrs} / {tyrs}):", "",
              "| tier | days | NWS: Santa Ana | NWS: offshore flow, not Santa Ana | NWS: nothing offshore |",
              "|---|---|---|---|---|"]
    for t in TIERS + ("none",):
        def row(part: set[date]) -> tuple[int, str, str, str]:
            ds = (days[t] & part) if t != "none" else (part - days["santa_ana"] - days["offshore_flow"])
            n = len(ds)
            if not n:
                return 0, "--", "--", "--"
            a = sum(d in sa_word for d in ds)
            b = sum(d in off_only for d in ds)
            return n, _pct(a / n), _pct(b / n), _pct((n - a - b) / n)
        r, q = row(train), row(test)
        lines.append(f"| {t.replace('_', ' ')} | {r[0]} / {q[0]} | {r[1]} / {q[1]} | {r[2]} / {q[2]} "
                     f"| {r[3]} / {q[3]} |")
    lines += ["", f"And the other way: the days NWS named each, and where the tiers put them ({yrs} / {tyrs}):",
              "", "| NWS named | days | Santa Ana tier | offshore flow tier | neither |", "|---|---|---|---|---|"]
    for name, word in (("Santa Ana", sa_word), ("offshore flow, not Santa Ana", off_only),
                       ("either", sa_word | off_only)):
        cells = []
        for part in (train, test):
            ds = word & part
            n = len(ds)
            cells.append((n, *[_pct(len(ds & days[t]) / n) if n else "--" for t in TIERS],
                          _pct(len(ds - days["santa_ana"] - days["offshore_flow"]) / n) if n else "--"))
        a, b = cells
        lines.append(f"| {name} | {a[0]} / {b[0]} | {a[1]} / {b[1]} | {a[2]} / {b[2]} | {a[3]} / {b[3]} |")
    lines += ["", "How often each half of the box's parting would fire, by day (a tier held and NWS named",
              "nothing offshore; NWS named Santa Ana or offshore flow and neither tier held). The owner's",
              "call (2026-12-13): the box draws \"measured, not named\" for the Santa Ana tier only, so",
              "the last column is what it would show; the offshore-flow tier alone never parts that way.", "",
              "| years | days | measured, not named | named, not measured | measured, not named: Santa Ana tier |",
              "|---|---|---|---|---|"]
    either = sa_word | disc.named["offshore"]
    for part, name in ((train, yrs), (test, tyrs)):
        tier_any = (days["santa_ana"] | days["offshore_flow"]) & part
        nws = either & part
        per_year = len(part) / 365.25
        pm, pn = tier_any - nws, nws - tier_any
        sa_any = days["santa_ana"] & part
        ps = sa_any - nws
        lines.append(f"| {name} | {len(part)} | {len(pm)} ({_pct(len(pm) / len(tier_any)) if tier_any else '--'} "
                     f"of tier days, {len(pm) / per_year:.0f} a year) | {len(pn)} "
                     f"({_pct(len(pn) / len(nws)) if nws else '--'} of NWS's, {len(pn) / per_year:.0f} a year) "
                     f"| {len(ps)} ({_pct(len(ps) / len(sa_any)) if sa_any else '--'} of Santa Ana days, "
                     f"{len(ps) / per_year:.0f} a year) |")
    return lines


# ------------------------------------------------------------------ report

QUOTE = re.compile(r"(-?\d+(?:\.\d+)?)\s*mb\s+SAN\s*-\s*(TPH|DAG)\b", re.I)


def quote_check(hours: list[Hour], quotes: list[tuple[datetime, str]]) -> list[tuple[str, float, float]]:
    """Each value a discussion quotes as current ("currently -12 mb SAN-TPH")
    beside the same difference computed here from the hour before it was
    issued: (pair, quoted, computed)."""

    at = {h.at: h for h in hours}
    out = []
    for issued, sentence in quotes:
        if not re.search(r"\b(?:currently|now|this morning|at this hour|as of)\b", sentence, re.I):
            continue
        hour = issued.replace(minute=0, second=0, microsecond=0)
        h = at.get(hour)
        if h is None:
            continue
        for value, pair in QUOTE.findall(sentence):
            computed = h.grad_tph if pair.upper() == "TPH" else h.grad_dag
            if computed is not None:
                out.append((f"SAN-{pair.upper()}", float(value), computed))
    return out


@dataclass
class Labels:
    sa_warn: set[date]
    sa_warn_sd: set[date]
    onshore_warn_sd: set[date]
    warn_covered: set[date]
    disc: Discussions


def warning_years(data_dir: Path) -> set[int]:
    """Years with a warnings file: a year without one is a gap, not a year
    of no warnings."""

    return {int(p.stem) for p in (Path(data_dir) / "regime" / "vtec").glob("*.csv") if p.stem.isdigit()}


def labels(data_dir: Path) -> Labels:
    sa, sa_sd, on_sd = set(), set(), set()
    years = warning_years(data_dir)
    covered = set()
    for y in years:
        d = date(y, 1, 1)
        while d.year == y:
            covered.add(d)
            d += timedelta(days=1)
    for e in warning_events(data_dir):
        days = _local_days(e.start, e.end)
        if e.santa_ana:
            sa.update(days)
            if e.zones & SAN_DIEGO_ZONES:
                sa_sd.update(days)
        elif e.onshore and e.zones & SAN_DIEGO_ZONES:
            on_sd.update(days)
    return Labels(sa, sa_sd, on_sd, covered, discussions(data_dir))


def _pct(x: float | None) -> str:
    return "--" if x is None else f"{100 * x:.0f}%"


def _f1(s: Score) -> float:
    p, r = s.precision, s.recall
    return 0.0 if not p or not r else 2 * p * r / (p + r)


def predicted_days(counts: dict[date, dict[str, int]], regime: str) -> set[date]:
    return {d for d, c in counts.items() if c.get(regime, 0) >= MIN_HOURS}


def sweep(hours: list[Hour], regime: str, names: tuple[str, ...], grid: list[tuple],
          label: set[date], covered_label: set[date]) -> list[tuple[tuple, Score]]:
    """The regime's train-year score at each setting of `names`."""

    module = sys.modules[__name__]
    saved = tuple(getattr(module, n) for n in names)
    out = []
    try:
        for values in grid:
            for n, v in zip(names, values):
                setattr(module, n, v)
            counts, covered = day_regimes(hours)
            s = score(predicted_days(counts, regime), label, covered & covered_label, TRAIN_YEARS)
            out.append((values, s))
    finally:
        for n, v in zip(names, saved):
            setattr(module, n, v)
    return out


def score_table(rows: list[tuple[str, Score, Score]]) -> list[str]:
    lines = ["| label | train days | rules call it | label names it | both | of the rules' days, labelled "
             "| of the label's days, called | test days | rules | label | both | of the rules' | of the label's |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, a, b in rows:
        lines.append(f"| {name} | {a.days} | {a.predicted} | {a.labelled} | {a.both} | {_pct(a.precision)} "
                     f"| {_pct(a.recall)} | {b.days} | {b.predicted} | {b.labelled} | {b.both} "
                     f"| {_pct(b.precision)} | {_pct(b.recall)} |")
    return lines


SEASONS = {12: "Dec-Feb", 1: "Dec-Feb", 2: "Dec-Feb", 3: "Mar-May", 4: "Mar-May", 5: "Mar-May",
           6: "Jun-Aug", 7: "Jun-Aug", 8: "Jun-Aug", 9: "Sep-Nov", 10: "Sep-Nov", 11: "Sep-Nov"}

#: Not the offshore classes: the tiers place their lines, by majority, not F1
#: (`tier_report`).
SWEEPS = {
    "prefrontal": (("FALLING_12H", "PREFRONTAL_KT"),
                   [(f, k) for f in (-1.0, -2.0, -3.0, -4.0) for k in (8, 10, 12, 15)]),
    "eddy": (("EDDY_COAST_MIN", "EDDY_KT"),
             [(n, k) for n in (1, 2, 3) for k in (1, 3, 5, 7)]),
}

#: The discussion class each regime is fitted against.
FIT_LABEL = {"prefrontal": "front", "eddy": "eddy"}


def report(data_dir: Path = DEFAULT_DATA_DIR, *, today: date | None = None) -> str:
    today = today or datetime.now(timezone.utc).date()
    hours = hourly(data_dir)
    lab = labels(data_dir)
    disc = lab.disc
    lines = [
        "# Wind regimes at Coronado -- classified from measurements, scored against NWS",
        "",
        f"Generated by `python -m forecast.windregime` on {today}. Reports, never edits: nothing on",
        "the page reads it. A regime is an interpretation of measurements, and the labels it is",
        "scored against are a forecaster's words, not observations of the regime: every",
        "figure below is agreement with NWS San Diego, not accuracy. BRIEFING §65,",
        "docs/design/tide_wind_sun.md \"Wind regimes\".",
        "",
        "## What it stands on",
        "",
        "| station | why | reports | first | last |",
        "|---|---|---|---|---|",
    ]
    why = {"KNZY": "the beaches' wind", "KSAN": "gradients' coastal end", "KTPH": "SAN-TPH",
           "KDAG": "SAN-DAG", "KLAX": "eddy; SAN-LAX", "KSNA": "eddy", "KCRQ": "eddy"}
    for s in STATIONS:
        reps = station_reports(data_dir, s)
        if reps:
            lines.append(f"| {s} | {why[s]} | {len(reps)} | {reps[0].at:%Y-%m-%d} | {reps[-1].at:%Y-%m-%d} |")
        else:
            lines.append(f"| {s} | {why[s]} | 0 | -- | -- |")
    events = warning_events(data_dir)
    lines += [
        "",
        f"Labels: {len(disc.covered)} local days with at least one forecast discussion; "
        f"{len(events)} wind or Red Flag warnings and advisories ({sum(e.santa_ana for e in events)} "
        "naming Santa Ana or a north-to-east wind).",
        "",
        "",
        "A discussion names a class NOW (`about_now`) when a sentence naming it, read part by part",
        "(a bullet list is many parts), puts the time expression nearest the class's word on the day",
        "it was issued (\"today\", \"tonight\", \"currently\" but not \"currently forecast\", \"has",
        "developed\"), or, with no time expression and no hedge, carries the pattern on (\"continues\",",
        "\"remains\"). \"Santa Ana\" as a place, a southerly or offshore flow aloft and a tropical swell",
        "are struck. Measured against hand-read samples (2026-12-13; the notes' evidence",
        "2026-12-13-regime-now-label): days NWS named Santa Ana or offshore flow now, 94% of the rule's",
        "days right and 95% of the labelled days found on 40 days drawn after the rule was frozen (the",
        "first rule, any sentence with \"today\", \"continue\", \"currently\" anywhere: 87% / 95%; on",
        "80 days the rule was tuned on, 80% / 87% against 61% / 97%). Every discussion figure below",
        "is on this label.",
        "",
        "## The gradients, checked against the forecasters' own numbers",
        "",
    ]
    q = quote_check(hours, disc.quotes)
    if q:
        lines += ["Each value a discussion quotes as current beside the same difference computed here",
                  "for the hour it was issued in:", "",
                  "| pair | quotes | median, computed - quoted | within 1 hPa | within 2 hPa |",
                  "|---|---|---|---|---|"]
        for pair in ("SAN-TPH", "SAN-DAG"):
            diffs = sorted(c - v for p, v, c in q if p == pair)
            if diffs:
                med = diffs[len(diffs) // 2]
                lines.append(f"| {pair} | {len(diffs)} | {med:+.1f} | {_pct(sum(abs(x) <= 1 for x in diffs) / len(diffs))} "
                             f"| {_pct(sum(abs(x) <= 2 for x in diffs) / len(diffs))} |")
    else:
        lines.append("No quoted value overlaps a computed hour.")

    counts, covered = day_regimes(hours)
    lines += ["", f"## Thresholds, chosen on {TRAIN_YEARS[0]}-{TRAIN_YEARS[-1]} alone", "",
              "Each regime's settings swept against the discussions' class named in a sentence about",
              "now, train years only; the best F1 is marked. The module's constants are what",
              "the scores below use. Not the two offshore classes: they are the tiers, per hour,",
              "and the tiers' lines are placed by majority, not F1 (\"The two tiers\" below).", ""]
    for regime, (names, grid) in SWEEPS.items():
        res = sweep(hours, regime, names, grid, disc.named[FIT_LABEL[regime]], disc.covered)
        in_use = tuple(getattr(sys.modules[__name__], n) for n in names)
        best = max(res, key=lambda r: (round(_f1(r[1]), 3), r[0] == in_use))
        lines += [f"**{regime}** against \"{FIT_LABEL[regime]}\" ({', '.join(names)}; in use: "
                  f"{', '.join(str(getattr(sys.modules[__name__], n)) for n in names)}):", "",
                  "| " + " | ".join(names) + " | rules' days | of them labelled | of the label's, called | F1 |",
                  "|" + "---|" * (len(names) + 4)]
        for values, s in res:
            mark = " **best**" if values == best[0] else ""
            lines.append("| " + " | ".join(str(v) for v in values) +
                         f" | {s.predicted} | {_pct(s.precision)} | {_pct(s.recall)} | {_f1(s):.2f}{mark} |")
        lines.append("")

    sa = predicted_days(counts, "santa_ana")
    either = {d for d, c in counts.items() if c.get("santa_ana", 0) + c.get("offshore_flow", 0) >= MIN_HOURS}
    pre = predicted_days(counts, "prefrontal")
    behind = predicted_days(counts, "behind_front")
    rows = [
        ("Santa Ana / discussions, named now", score(sa, disc.named["santa_ana"], covered & disc.covered, TRAIN_YEARS),
         score(sa, disc.named["santa_ana"], covered & disc.covered, TEST_YEARS)),
        ("Santa Ana / warnings, any zone", score(sa, lab.sa_warn, covered & lab.warn_covered, TRAIN_YEARS),
         score(sa, lab.sa_warn, covered & lab.warn_covered, TEST_YEARS)),
        ("Santa Ana / warnings, San Diego coast or valleys", score(sa, lab.sa_warn_sd, covered & lab.warn_covered, TRAIN_YEARS),
         score(sa, lab.sa_warn_sd, covered & lab.warn_covered, TEST_YEARS)),
        ("offshore flow or Santa Ana / discussions, either named now",
         score(either, disc.named["santa_ana"] | disc.named["offshore"], covered & disc.covered, TRAIN_YEARS),
         score(either, disc.named["santa_ana"] | disc.named["offshore"], covered & disc.covered, TEST_YEARS)),
        ("offshore flow or Santa Ana / Santa Ana warnings, any zone",
         score(either, lab.sa_warn, covered & lab.warn_covered, TRAIN_YEARS),
         score(either, lab.sa_warn, covered & lab.warn_covered, TEST_YEARS)),
        ("pre-frontal / discussions, front named now", score(pre, disc.named["front"], covered & disc.covered, TRAIN_YEARS),
         score(pre, disc.named["front"], covered & disc.covered, TEST_YEARS)),
        ("pre-frontal / discussions, southerly named now",
         score(pre, disc.named["southerly"], covered & disc.covered, TRAIN_YEARS),
         score(pre, disc.named["southerly"], covered & disc.covered, TEST_YEARS)),
        ("pre-frontal / discussions, front or southerly named now",
         score(pre, disc.named["front"] | disc.named["southerly"], covered & disc.covered, TRAIN_YEARS),
         score(pre, disc.named["front"] | disc.named["southerly"], covered & disc.covered, TEST_YEARS)),
        ("behind a front / discussions, front named now",
         score(behind, disc.named["front"], covered & disc.covered, TRAIN_YEARS),
         score(behind, disc.named["front"], covered & disc.covered, TEST_YEARS)),
        ("pre-frontal / onshore warnings, San Diego", score(pre, lab.onshore_warn_sd, covered & lab.warn_covered, TRAIN_YEARS),
         score(pre, lab.onshore_warn_sd, covered & lab.warn_covered, TEST_YEARS)),
    ]
    # Not the sea breeze: the rules call it on most days and "onshore flow"
    # is in most discussions, so agreement there would test nothing.
    for regime, cls in (("eddy", "eddy"), ("tropical", "tropical")):
        p = predicted_days(counts, regime)
        rows.append((f"{regime} / discussions, {cls} named now",
                     score(p, disc.named[cls], covered & disc.covered, TRAIN_YEARS),
                     score(p, disc.named[cls], covered & disc.covered, TEST_YEARS)))
    lines += [f"## Agreement with NWS, {TRAIN_YEARS[0]}-{TRAIN_YEARS[-1]} (fitted) and "
              f"{TEST_YEARS[0]}-{TEST_YEARS[-1]} (not seen)", "",
              f"A day counts for the rules when the regime holds for at least {MIN_HOURS} hours of it, "
              f"and is scored only when KNZY reported at least {MIN_DAY_HOURS} hours of it (and, for a "
              "discussion label, a discussion was issued that day). \"offshore flow or Santa Ana\" is a day "
              f"with {MIN_HOURS} hours in either class between them; it differs from the tiers' table "
              "above only in needing KNZY's wind in those hours.", ""]
    lines += score_table(rows)

    lowest: dict[date, float] = {}
    for h in hours:
        if h.grad_tph is not None:
            day = h.local.date()
            lowest[day] = min(lowest.get(day, h.grad_tph), h.grad_tph)
    bins = [(-99, -12), (-12, -10), (-10, -8), (-8, -6), (-6, -4), (-4, -2), (-2, 99)]
    lines += ["", "## Santa Ana strength against the labels", "",
              "All six years, by each day's lowest SAN-TPH (not a fit: the lines were placed on",
              "the train years). A day counts for a label only where that label covers it.", "",
              "| lowest SAN-TPH, hPa | days | discussions name Santa Ana now | a warning names it, any zone |",
              "|---|---|---|---|"]
    for lo, hi in bins:
        days = [d for d, g in lowest.items() if lo < g <= hi and d in covered]
        dd = [d for d in days if d in disc.covered]
        dw = [d for d in days if d in lab.warn_covered]
        name = f"{hi} and below" if lo == -99 else (f"above {lo}" if hi == 99 else f"{lo} to {hi}")
        lines.append(f"| {name} | {len(days)} | {_pct(sum(d in disc.named['santa_ana'] for d in dd) / len(dd)) if dd else '--'} "
                     f"| {_pct(sum(d in lab.sa_warn for d in dw) / len(dw)) if dw else '--'} |")

    lines += tier_report(hours, disc, covered)

    lines += ["", "## What a Santa Ana is at KNZY", "",
              "Hours by the Santa Ana gradient, and what KNZY itself measured in them:", "",
              "| hours | count | KNZY offshore >= 5 kt | median wind, kt | median RH | RH under 30% "
              "| afternoon (12-17) onshore |", "|---|---|---|---|---|---|---|"]
    groups = {"Santa Ana tier (rules: santa_ana)": [h for h in hours if tier(h) == "santa_ana"],
              "offshore-flow tier only (rules: offshore_flow)": [h for h in hours if tier(h) == "offshore_flow"],
              "gradient known, in neither tier": [h for h in hours if tier(h) == "none"]}
    for name, g in groups.items():
        g = [h for h in g if h.knzy and h.knzy.wind_kt is not None]
        if not g:
            continue
        off = sum(_in(OFFSHORE, h.knzy.wind_from) and h.knzy.wind_kt >= 5 for h in g) / len(g)
        rh = sorted(h.rh for h in g if h.rh is not None)
        kt = sorted(h.knzy.wind_kt for h in g)
        aft = [h for h in g if 12 <= h.local.hour < 18]
        on = sum(_in(ONSHORE_DAY, h.knzy.wind_from) and h.knzy.wind_kt >= 5 for h in aft) / len(aft) if aft else None
        lines.append(f"| {name} | {len(g)} | {_pct(off)} | {kt[len(kt) // 2]} | {rh[len(rh) // 2]:.0f}% "
                     f"| {_pct(sum(r < 30 for r in rh) / len(rh))} | {_pct(on)} |")

    night = [h for h in hours if not (10 <= h.local.hour < 18) and h.knzy and h.knzy.wind_kt is not None]
    eddy_groups = {"eddy (rules)": [h for h in night if classify(h) == "eddy"],
                   "other night and morning hours": [h for h in night if classify(h) != "eddy"]}
    lines += ["", "## What an eddy is at KNZY", "",
              "Night and morning hours (outside 10-18 local), by the rules' eddy call. Neither column",
              "is in the rule: the along-coast pressure difference and KNZY's cloud are what the",
              "literature describes the eddy by, so they are evidence for or against the call.", "",
              "| hours | count | median SAN-LAX, hPa | KNZY ceiling under 2,000 ft | KNZY wind from 120-240° |",
              "|---|---|---|---|---|"]
    for name, g in eddy_groups.items():
        if not g:
            continue
        along = sorted(h.along for h in g if h.along is not None)
        low = sum(h.knzy.ceiling is not None and h.knzy.ceiling < 2000 for h in g) / len(g)
        south = sum(_in(SOUTHERLY, h.knzy.wind_from) for h in g) / len(g)
        lines.append(f"| {name} | {len(g)} | {along[len(along) // 2]:+.1f} | {_pct(low)} | {_pct(south)} |"
                     if along else f"| {name} | {len(g)} | -- | {_pct(low)} | {_pct(south)} |")

    lines += ["", "## How often each regime blows at KNZY", "", "Share of KNZY's hours, by season:", "",
              "| regime | " + " | ".join(dict.fromkeys(SEASONS.values())) + " | all |",
              "|---|" + "---|" * 5]
    by_season: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for h in hours:
        by_season[SEASONS[h.local.month]][classify(h)] += 1
    totals = {s: sum(c.values()) for s, c in by_season.items()}
    allt = sum(totals.values())
    for regime in REGIMES:
        cells = [_pct(by_season[s][regime] / totals[s]) if totals.get(s) else "--" for s in dict.fromkeys(SEASONS.values())]
        lines.append(f"| {regime} | " + " | ".join(cells) +
                     f" | {_pct(sum(by_season[s][regime] for s in by_season) / allt)} |")

    case = [h for h in hours if h.local.date() in (date(2026, 12, 1), date(2026, 12, 2))]
    if case:
        lines += ["", "## The case that started this: 1-2 December 2026", "",
                  "| local | KNZY wind | RH | SAN-TPH | SAN-DAG | 12 h tendency | regime |",
                  "|---|---|---|---|---|---|---|"]
        fmt = lambda v: "--" if v is None else f"{v:+.1f}"
        for h in case:
            k = h.knzy
            wind = "--" if k.wind_kt is None else f"{k.wind_from if k.wind_from is not None else 'VRB'}° {k.wind_kt} kt"
            lines.append(f"| {h.local:%d %b %H:%M} | {wind} | {'--' if h.rh is None else f'{h.rh:.0f}%'} "
                         f"| {fmt(h.grad_tph)} | {fmt(h.grad_dag)} | {fmt(h.tendency12)} | {classify(h)} |")

    lines += ["", "## Trade winds", "",
              f"Not a class. The discussions name trade winds {disc.mentions.get('trade_winds', 0)} times "
              f"in {len(disc.covered)} days; Coronado is north of the trade-wind belt."]
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------ the LIVE box

#: The Wind card's Pattern box on LIVE (tide_wind_sun.md "The box, proposed"
#: and the owner's calls of 2026-12-13). Everything below reads the live
#: archives only and is computed for one hour; nothing here edits the report.

#: Rules the box skips: their hours read as the next rule that holds (owner's
#: call (6), 2026-12-13). The eddy has no label that is not a cloud forecast;
#: post-frontal was never shown.
BOX_SKIPS = ("eddy", "postfrontal")
#: How far back a class's start is looked for. A start older than this is
#: reported as this far back: every discussion the box reads is newer.
BOX_LOOKBACK_H = 48
#: An NWS line older than this goes grey (the longest gap measured between
#: discussions, 11.5 h, plus a collection).
NWS_STALE_HOURS = 12
#: The box's classes and the NWS classes each is compared against. The KNZY
#: classes are compared against nothing.
COMPARED = {
    "santa_ana": ("santa_ana", "offshore"),
    "offshore_flow": ("santa_ana", "offshore"),
    "prefrontal": ("front", "southerly"),
    "behind_front": ("front",),
    "tropical": ("tropical",),
}
#: Compared one way only, measured -> named: a parting when the class holds
#: and NWS does not name it, never when NWS names it and the class does not
#: hold (owner's calls, 2026-12-13: NWS names a front or a southerly on 130 /
#: 134 days and the rules call 14% / 16% of them; tropical, the rules call
#: 25% / 26% of NWS's tropical days).
ONE_WAY = ("prefrontal", "behind_front", "tropical")
#: No "measured, not named" parting from the offshore-flow tier alone: at
#: 61% / 45% agreement NWS's silence there is not news (owner's call (a),
#: 2026-12-13), and the box then shows no NWS line at all (round 3, A).
#: Nor from behind a front (owner's call, 2026-12-22): NWS names one for
#: about half of its events.
SILENT_OK = ("offshore_flow", "behind_front")
#: Wind warnings for San Diego's coast and valleys, their names as NWS
#: writes them.
WARNING_NAMES = {"WI": "Wind Advisory", "HW": "High Wind Warning",
                 "EW": "Extreme Wind Warning", "FW": "Red Flag Warning"}
ZONE_NAMES = {"CAZ043": "coast", "CAZ050": "valleys"}


def box_class(h: Hour) -> str:
    """`classify` with the box's skipped rules turned off."""

    return classify(h, BOX_SKIPS)


#: The strength sentence's two signs at KNZY, for the offshore classes only:
#: only they can be contradicted by KNZY's own wind, every other class being
#: named by it (owner's calls, mock rounds 7-8, by 2026-12-15). The wind off
#: the land: from `OFFSHORE`, over `LAND_KT` sustained, not variable. Dry
#: air: humidity under `DRY_RH`, judged on the whole percent the box shows,
#: so its number and its word never disagree.
LAND_KT = 2
DRY_RH = 30


def knzy_reading(h: Hour) -> dict:
    """KNZY's report at the classified hour, as the box's evidence line
    and strength sentence read it: humidity in whole percent, None when
    either temperature is missing (never inferred)."""

    k = h.knzy
    rh = h.rh
    return {"observed_utc": _iso(k.at), "from_deg": k.wind_from, "kt": k.wind_kt,
            "gust_kt": k.gust_kt, "variable": k.variable,
            "rh": None if rh is None else round(rh), "dew_c": k.dew_c}


def signs(h: Hour) -> dict:
    """The two signs that an offshore class has reached KNZY. `wind` is the
    sentence's wind clause: "land" (off the land), "calm", "variable", "sea" (from `ONSHORE`: still off the sea), else "not_land".
    `dry` is None with no humidity reading: the air is then never called
    dry, and the sentence states the wind alone."""

    k = h.knzy
    calm = k.wind_kt is None or k.wind_kt <= LAND_KT
    land = not calm and not k.variable and _in(OFFSHORE, k.wind_from)
    wind = ("land" if land else "calm" if calm else "variable" if k.variable
            else "sea" if _in(ONSHORE, k.wind_from) else "not_land")
    rh = h.rh
    return {"land": land, "dry": None if rh is None else round(rh) < DRY_RH, "wind": wind}


def _iso(t: datetime | None) -> str | None:
    return t.strftime(ISO) if t else None


def latest_discussion(data_dir: Path, at: datetime) -> dict | None:
    """The newest discussion issued at or before `at`, and the classes it
    names NOW (`about_now`, place names and flow aloft struck by
    `names_wind`, the products section not read)."""

    base = Path(data_dir) / "regime" / "afd"
    best: tuple[datetime, str] | None = None
    for year in (at.year - 1, at.year):
        path = base / f"{year}_products.csv"
        if not path.exists():
            continue
        with path.open(newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                t = _t(r["issued_utc"])
                if t and t <= at and (best is None or t > best[0]):
                    best = (t, r["product_id"])
    if best is None:
        return None
    issued, pid = best
    named: set[str] = set()
    path = base / f"{issued.year}_sentences.csv"
    if path.exists():
        local = issued.astimezone(LOCAL)
        with path.open(newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["product_id"] != pid or r["section"].strip().upper() == PRODUCTS_SECTION:
                    continue
                for c in r["classes"].split(";"):
                    if c and names_wind(r["sentence"], c) and about_now(r["sentence"], local, c):
                        named.add(c)
    return {"product_id": pid, "issued_utc": _iso(issued), "named": sorted(named)}


def warnings_in_force(data_dir: Path, at: datetime) -> list[dict]:
    """Wind warnings and advisories (and Red Flag warnings) in force at `at`
    for San Diego's coast or valleys, each with its end."""

    out = []
    for ev in warning_events(data_dir):
        zones = sorted(ev.zones & SAN_DIEGO_ZONES)
        if zones and ev.start <= at < ev.end:
            out.append({"kind": WARNING_NAMES.get(ev.kind, ev.kind), "zones": zones,
                        "until_utc": _iso(ev.end)})
    return sorted(out, key=lambda w: w["until_utc"])


def _since(hours: list[Hour], last: int, same) -> datetime:
    """When the run holding at `hours[last]` began: back over hours for
    which `same` is True, skipping hours it cannot judge (None)."""

    start = hours[last].at
    for h in reversed(hours[:last]):
        v = same(h)
        if v is None:
            continue
        if not v:
            break
        start = h.at
    return start


def _first(named: set[str], order: tuple[str, ...]) -> str | None:
    return next((c for c in order if c in named), None)


def box(data_dir: Path = DEFAULT_DATA_DIR, *, at: datetime) -> dict | None:
    """The Pattern box for the latest hour KNZY reported at or before `at`:
    the class, the gradient that made or ruled out the offshore call, NWS
    San Diego's latest discussion and warnings, and how the two compare.

    `comparison`: "agree" (NWS names a compared pattern on the class's side),
    "parting_measured" (a compared class holds, a discussion issued after it
    began names none of its words), "parting_nws" (NWS names Santa Ana or
    offshore flow now, the gradient is in and in neither tier, the discussion
    issued after that began), "not_yet" (either parting, but the discussion
    came out before the pattern began or ended), "unchecked" (NWS names
    Santa Ana or offshore flow, no gradient to check it), "none" (nothing to
    compare: no NWS line). `nws_word` is the NWS class the box shows."""

    floor = at - timedelta(hours=BOX_LOOKBACK_H + 12)
    hours = [h for h in hourly(data_dir, history=False) if floor <= h.at <= at]
    hours = [h for h in hours if h.knzy is not None and h.knzy.wind_kt is not None]
    if not hours:
        return None
    window = [h for h in hours if h.at >= at - timedelta(hours=BOX_LOOKBACK_H)] or hours[-1:]
    first = hours.index(window[0])
    now = hours[-1]
    i = len(hours) - 1
    regime = box_class(now)
    since = max(_since(hours, i, lambda h: box_class(h) == regime), window[0].at) \
        if i >= first else now.at

    def last_known(attr: str) -> str | None:
        return _iso(next((h.at for h in reversed(hours) if getattr(h, attr) is not None), None))

    measure = None
    if regime == "prefrontal":
        measure = {"kind": "tendency", "hpa_12h": now.tendency12}
    elif regime == "behind_front":
        measure = {"kind": "shift", "shift_utc": _iso(now.shift)}
    elif regime == "tropical":
        measure = {"kind": "dewpoint", "c": now.knzy.dew_c}
    have_grad = now.grad_tph is not None or now.grad_dag is not None

    disc = latest_discussion(data_dir, at)
    nws = None
    comparison, word = "none", None
    if disc is not None:
        nws = dict(disc)
        issued = _t(disc["issued_utc"])
        named = set(disc["named"])
        offshore_named = _first(named, ("santa_ana", "offshore"))
        if regime in COMPARED:
            word = _first(named, ("santa_ana", "offshore", "front", "southerly", "tropical")
                          if regime in TIERS else COMPARED[regime])
            word = word if word in COMPARED[regime] else None
            if word:
                comparison = "agree"
            elif regime in SILENT_OK:
                comparison = "none"
            else:
                comparison = "not_yet" if issued < since else "parting_measured"
        elif offshore_named:
            word = offshore_named
            if not have_grad:
                comparison = "unchecked"
            else:
                eased = max(_since(hours, i, lambda h: None if tier(h) is None else tier(h) not in TIERS),
                            window[0].at)
                comparison = "not_yet" if issued < eased else "parting_nws"
    return {
        "hour_utc": _iso(now.at),
        "observed_utc": _iso(now.knzy.at),
        "regime": regime,
        "since_utc": _iso(since),
        "measure": measure,
        # The sun up at the classified hour. The land breeze runs on past
        # sunrise and the sea breeze past sunset; their sentences do not.
        "daytime": daylight.sunrise(now.local.date()) <= now.at < daylight.sunset(now.local.date()),
        # Onshore flow from past the sea breeze's sector falls inside these.
        "sea_breeze_hours": sea_breeze_hours(now),
        "gradient": {
            "san_tph_hpa": now.grad_tph,
            "san_dag_hpa": now.grad_dag,
            "hour_utc": _iso(now.at),
            "tph_last_utc": last_known("grad_tph"),
            "dag_last_utc": last_known("grad_dag"),
        },
        "lines": {"santa_ana": [TIER_SA_TPH, TIER_SA_DAG],
                  "offshore_flow": [TIER_OFF_TPH, TIER_OFF_DAG]},
        "nws": nws,
        "nws_word": word,
        "nws_stale_hours": NWS_STALE_HOURS,
        "warnings": warnings_in_force(data_dir, at),
        "comparison": comparison,
        "knzy": knzy_reading(now),
        "signs": signs(now) if regime in TIERS else None,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--out", type=Path, default=None, help="write the report here")
    args = parser.parse_args(argv)
    text = report(args.data_dir)
    if args.out:
        args.out.write_text(text, encoding="utf-8")
        print(f"Wrote {args.out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())

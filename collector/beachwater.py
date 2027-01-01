"""Archive the county's beach water quality at Coronado: its three breaks and
Glorietta Bay.

    python -m collector.beachwater

The County of San Diego's Beach & Bay Water Quality Monitoring Program
(DEHQ) samples Coronado at three stations, one per break (owner's request,
2026-10-30; `beachwater.json`): Coronado North Beach (EH-060), Coronado Main
Lifeguard Tower (EH-050, Center) and Avenida Lunar (IB-079, South). A fourth,
Glorietta Bay (EH-080), is on the bay side and is no break (owner's request,
2026-12-24): it stands under `bay` in the registry, never under `breaks`. The site,
`cosdapps.sandiegocounty.gov/sdbeachinfo`, is an OutSystems Reactive app
(rebuilt July 2026): the pages are an empty shell, and the data is read the
way the page reads it, from its screen services (`collector.probe_beachwater`,
runs 1-6):

- the module's scripts are listed by `moduleservices/moduleinfo`; each
  block's script names its aggregates and their API versions, which change
  whenever the county redeploys, so they are read afresh every collection,
  never stored;
- an aggregate is a POST of the module's version, the API version, the
  SCREEN the block is shown on as `viewName` (a block's own name is refused,
  "No role validation found"), the block's variables and the paging as
  `inputParameters`; OutSystems reports a refusal inside an HTTP 200.

Four things are archived, each kept once:

- **samples**: every result the county posts for each station, by its own
  record id, with `first_seen_utc`; a result the county corrects is a new
  row under the same id, both kept, the newest read (`newest_samples`;
  owner's request, 2026-12-24);
- **events**: each advisory, closure or warning the county lists for the
  stations, by station, type and issue time; its lift time is the county's,
  set when it lifts one or hands it to the next, so a changed lift time is a
  new row, both kept, the newest read;
- **notices**: what the county says of each event in force, in its own words
  (`notices`), which is where it says an advisory is for rain, the last rain
  and when it expects to lift it. Served only while the event is in force;
- **rain**: each General Rain Advisory from its first posting to its lift
  (`rain_spells`), told by its being posted county-wide, which also marks
  those from before the notices were read (owner's request, 2027-01-01;
  BRIEFING section 48c).

And each station's position, as the county's own map has it, is kept in
state.json for the Briefing's map (owner's request, 2026-12-24; `positions`):
read from the county, never typed.

A day with no sample is a gap, never filled (a rain advisory stops sampling;
a sample can fail). Its one writer is the Actions collection.
"""

from __future__ import annotations

import argparse
import csv
import html
import http.cookiejar
import json
import re
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path

from .common import DEFAULT_DATA_DIR, parse_iso, to_iso, utcnow, write_step_summary
from .ndbc import USER_AGENT

REGISTRY = Path(__file__).resolve().parent / "beachwater.json"

#: The anonymous CSRF token every OutSystems Reactive app sends before
#: sign-in (the runtime's `AnonymousCSRFToken`, probe run 2).
CSRF = "T6C+9iB49TLra4jEsMeSckDMNhQ="

#: The block scripts read, and the screen each is shown on: the server checks
#: `viewName` against the screens it knows (probe runs 3-4).
BLOCKS = {
    "SampleBlock": "MainFlow.SamplesReport",
    "SamplePostingReportBlock": "MainFlow.SamplePostingReport",
    "BlockMarkup": "MainFlow.Home",
    "BlockLegend": "MainFlow.Home",
    "HomeBlockNew": "MainFlow.Home",
}
MODULE = "CoSD_Beach_Water_CW"

#: An aggregate's call in a block's script.
CALL = re.compile(r"""callAggregate\w*\(\s*"(\w+)"\s*,\s*"(screenservices/[^"]+)"\s*,\s*"([^"]+)\"""")

#: The OutSystems null date and time: an event never lifted carries it.
NULL_TIME = "1900-01-01T00:00:00"


def registry(path: Path = REGISTRY) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def stations(reg: dict) -> dict[str, dict]:
    """Every station collected, by id: the breaks' in their order, then the
    bay's, which are no break's."""

    return {**reg["breaks"], **reg.get("bay", {})}


class Refused(Exception):
    """The server answered, and said no (OutSystems puts it in the body)."""


@dataclass
class Client:
    """One session against the site: cookies, the module's version, and the
    API version of every aggregate in BLOCKS, read from the scripts."""

    base: str
    timeout: float = 60.0
    module_version: str = ""
    services: dict = field(default_factory=dict)  # "Block.Name" -> (path, api)
    opener: urllib.request.OpenerDirector = field(init=False)

    def __post_init__(self):
        self.base = self.base.rstrip("/")
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

    def _get(self, url: str) -> str:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with self.opener.open(req, timeout=self.timeout) as r:
            return r.read().decode("utf-8", errors="replace")

    def start(self, cache: dict | None = None) -> Client:
        """Read the module's version and every block's aggregates. A block
        script whose manifest version is the one in `cache` is not fetched
        again: its services are taken from the cache, which `scripts` hands
        back for the next collection (~330 KB of scripts a read, now every
        collection; they change only when the county redeploys)."""

        cache = cache or {}
        self.scripts = {}
        page = self._get(f"{self.base}/")
        m = re.search(r'indexVersionToken\s*=\s*"([^"]+)"', page)
        token = m.group(1) if m else ""
        manifest = json.loads(self._get(f"{self.base}/moduleservices/moduleinfo?{token}"))["manifest"]
        self.module_version = json.loads(
            self._get(f"{self.base}/moduleservices/moduleversioninfo?{token}"))["versionToken"]
        root = self.base.split("/", 3)[:3]
        for key, version in manifest["urlVersions"].items():
            m = re.search(rf"/scripts/{MODULE}\.MainFlow\.(\w+)\.mvc\.js$", key)
            if not m or m.group(1) not in BLOCKS:
                continue
            kept = cache.get(key)
            if kept and kept.get("version") == version:
                found = {k: tuple(v) for k, v in kept["services"].items()}
            else:
                script = self._get("/".join(root) + key + version)
                found = {f"{m.group(1)}.{name.removeprefix('ScreenDataSet')}": (path, api)
                         for name, path, api in CALL.findall(script)}
            self.services.update(found)
            self.scripts[key] = {"version": version, "services": {k: list(v) for k, v in found.items()}}
        return self

    def aggregate(self, service: str, variables: dict, max_records: int = 1000, start: int = 0) -> dict:
        """One aggregate's `data`, as the block's screen asks for it."""

        if service not in self.services:
            raise Refused(f"{service}: not in the site's scripts (renamed or removed?)")
        path, api = self.services[service]
        body = {"versionInfo": {"moduleVersion": self.module_version, "apiVersion": api},
                "viewName": BLOCKS[service.split(".")[0]],
                "screenData": {"variables": variables},
                "inputParameters": {"StartIndex": start, "MaxRecords": max_records}}
        req = urllib.request.Request(
            f"{self.base}/{path}", data=json.dumps(body).encode(),
            headers={"User-Agent": USER_AGENT, "Content-Type": "application/json; charset=UTF-8",
                     "Accept": "application/json", "X-CSRFToken": CSRF})
        try:
            with self.opener.open(req, timeout=self.timeout) as r:
                got = json.loads(r.read())
        except urllib.error.HTTPError as exc:
            try:
                got = json.loads(exc.read())
            except ValueError:
                raise Refused(f"{service}: HTTP {exc.code}") from exc
        if got.get("exception"):
            raise Refused(f"{service}: {got['exception'].get('message')}")
        if (got.get("versionInfo") or {}).get("hasApiVersionChanged"):
            raise Refused(f"{service}: the API version changed under the session")
        return got.get("data") or {}


def rows(data: dict) -> list:
    return ((data.get("List") or {}).get("List")) or []


#: The variables each block's screen sends; a station or filter on top.
SAMPLE_VARS = {"IsLoadingUpload": False, "NumberRecordsExcel": 0, "ShowError": False, "ShowValidated": False,
               "TableSort": "", "StartIndex": 0, "MaxRecords": 1000, "StationIdFilter": "0",
               "StationName3": "", "SampleDataFrom": "1900-01-01", "SampleDataTo": "1900-01-01",
               "ShowImport": False, "UrlBase": "", "isPublic": True, "SiteId": "0"}
POSTING_VARS = {"TableSort": "", "StartIndex": 0, "MaxRecords": 1000, "BeachGroupIdFilter": "0",
                "BeachNameFilter": "", "TypeFilter": 0, "YearFilter": 0}

#: Rows asked for at a time; a full page asks for the next (the posting
#: report held 1,028 rows on 30 Oct 2026, and run 6 stopped at exactly 1000).
PAGE = 1000
MAX_PAGES = 50


def paged(client: Client, service: str, variables: dict) -> list[dict]:
    out: list[dict] = []
    for page in range(MAX_PAGES):
        got = rows(client.aggregate(service, variables, max_records=PAGE, start=page * PAGE))
        out += got
        if len(got) < PAGE:
            return out
    raise Refused(f"{service}: more than {MAX_PAGES} pages")


def samples(client: Client, site: str) -> list[dict]:
    """A station's samples, as its samples page lists them: the block filters
    by `StationIdFilter`, and ignores SiteId (probe run 5 had every
    station's)."""

    return paged(client, "SampleBlock.GetSamples", {**SAMPLE_VARS, "StationIdFilter": site, "SiteId": site})


def events(client: Client) -> list[dict]:
    """The county's posting report: every advisory, closure and warning it
    lists, newest first, a station once per beach group it belongs to."""

    return paged(client, "SamplePostingReportBlock.GetSites", POSTING_VARS)


def legend(client: Client) -> dict[int, str]:
    """The map legend's labels by id: Warning 1, Open 2, Advisory 3, Closed 4
    on 30 Oct 2026."""

    return {int((r.get("Legend") or {}).get("Id", 0)): (r.get("Legend") or {}).get("Label", "")
            for r in rows(client.aggregate("BlockLegend.GetLegends", {}))}


def priority(client: Client, site: str) -> int | None:
    """The PriorityMax the county's map reads for a site's events in force,
    None when nothing is. A cross-check only (`status_of`): it is NOT the
    legend's id, as was first assumed -- South read 2, the legend's Open,
    under an Advisory issued 30 Oct 2026 22:42Z, and Silver Strand's closed
    stations read 4 (PRIORITY_SEEN)."""

    got = rows(client.aggregate("BlockMarkup.GetEvents", {"SiteId": site}, max_records=50))
    values = [int(r.get("PriorityMax") or 0) for r in got]
    return max(values) if values else None


#: A station's position is read again once the last read is this old, and
#: while any station has none: the county may move one.
POSITION_DAYS = 1.0


def positions(client: Client, ours: dict[str, dict]) -> dict[str, list[float]]:
    """Each station's [latitude, longitude] as the county's own map has it,
    by station code: one call, which answers with every site it samples (83
    on 24 Dec 2026). A row counts only under both the record id and the name
    the registry has for it, so a renumbered site is left out, never drawn as
    another. `SampleBlock.GetSiteById` answers too, with 0.0 and 0.0: a
    position not read, and left out as one."""

    named = {(v["site"], v["name"]): v["station"] for v in ours.values()}
    out = {}
    for r in rows(client.aggregate("HomeBlockNew.GetSiteById", {})):
        station = named.get((str(r.get("Id", "")), (r.get("LocationName") or "").strip()))
        try:
            at = [float(r["Latitude"]), float(r["Longitude"])]
        except (KeyError, TypeError, ValueError):
            continue
        if station and at[0] and at[1]:
            out[station] = at
    return out


def positions_due(state: dict, ours: dict[str, dict], now) -> bool:
    last = parse_iso(state.get("positions_utc"))
    held = state.get("positions") or {}
    return (last is None or any(v["station"] not in held for v in ours.values())
            or (now - last).total_seconds() >= POSITION_DAYS * 86400)


# ------------------------------------------------------------------ the status

#: The county's event types by the status the page says.
EVENT_STATUS = {"Advisory": "Advisory", "Closure": "Closed", "Warning": "Warning"}

#: Most severe last: a station with two events in force says the worse.
SEVERITY = ("Open", "Advisory", "Warning", "Closed")

#: The map's PriorityMax as seen beside an event in force: 2 at South under
#: an Advisory (30 Oct 2026, 22:42Z), 4 at Silver Strand's IB-068 and IB-070
#: under closures (29 Oct). 1 and 3 have not been seen.
PRIORITY_SEEN = {2: "Advisory", 4: "Closed"}


def in_force(events: list[dict], station: str, now) -> list[dict]:
    """A station's events in force at `now`, from the posting report as just
    read: issued by then, and not lifted, or lifted later (the county may
    post the end of one it is handing to the next up to an hour ahead)."""

    out = []
    for e in events:
        issued, lifted = parse_iso(e["issued_utc"]), parse_iso(e["lifted_utc"])
        if e["station"] == station and issued is not None and issued <= now and (lifted is None or lifted > now):
            out.append(e)
    return out


def status_of(events: list[dict], priority_max: int | None) -> tuple[str, str | None]:
    """A station's status and, when the map's PriorityMax disagrees, why.
    The county's own events in force decide it, the worst of them (Open with
    none); a PriorityMax seen to mean a worse status than they say wins,
    because the map may be ahead of the report. One never seen is reported,
    never guessed (owner's report, 2026-10-31: South showed Open under an
    Advisory, its 2 read as the legend's Open)."""

    labels = [EVENT_STATUS[e["event_type"]] for e in events if e["event_type"] in EVENT_STATUS]
    label = max(labels, key=SEVERITY.index, default="Open")
    note = None
    if priority_max is not None and priority_max not in PRIORITY_SEEN:
        note = f"map priority {priority_max} not yet seen beside an event; the posting report says {label}"
    elif priority_max is not None and PRIORITY_SEEN[priority_max] != label:
        seen = PRIORITY_SEEN[priority_max]
        note = f"map priority {priority_max} ({seen}) against the posting report's {label}"
        label = max(label, seen, key=SEVERITY.index)
    elif priority_max is None and label != "Open":
        note = f"the map has nothing in force; the posting report says {label}"
    return label, note


def standing(events: list[dict], status: str) -> dict | None:
    """The posting behind a status: of a station's events in force
    (`in_force`), the newest issue of that status's type, with the latest end
    any of its copies in force has, none at all being the latest. The county
    lists one advisory several times with different lift times (407 of 1,536
    issues on 24 Dec 2026), and it stands while any copy does. Only the
    report as just read can say which are in force: the archive keeps an open
    copy listed beside a lifted one, and an open row later lifted, as the
    same two rows (owner's report, 2026-12-24: North's Advisory, in force,
    had lost its "since"). None when only the map gave the status."""

    held = [e for e in events if EVENT_STATUS.get(e["event_type"]) == status]
    if not held:
        return None
    e = max(held, key=lambda e: (e["issued_utc"], e["lifted_utc"] or "~"))
    return {"type": e["event_type"], "issued_utc": e["issued_utc"], "lifted_utc": e["lifted_utc"] or None}


# ------------------------------------------------------------------ for rain

#: The county's event types by the id its events in force carry
#: (SamplePostingReportBlock.GetEventTypes, 1 Jan 2027).
EVENT_TYPE = {1: "Advisory", 2: "Closure", 3: "Warning"}

_DATE = r"([A-Z][a-z]+ \d{1,2}, \d{4})"
RAIN_TEXT = re.compile(r"general rain advisory", re.IGNORECASE)
RAIN_LAST = re.compile(rf"most recent rain event occurred\s+{_DATE}", re.IGNORECASE)
RAIN_LIFT = re.compile(rf"anticipated lift date[^:]*:\s*{_DATE}(?:[\s~,]*(\d{{1,2}}:\d{{2}}\s*[AP]M))?", re.IGNORECASE)


def notice_text(markup: str | None) -> str:
    """The county's description of an event, its HTML taken off."""

    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip()


def read_notice(text: str) -> dict:
    """What a notice says: `kind` "rain" where the county calls it a General
    Rain Advisory, else empty; the day it says it last rained; and when it
    expects to lift it, which it calls an estimate. Pacific, as given; empty
    where it is not said in words known here, never worked out."""

    def when(text: str, form: str, out: str) -> str:
        try:
            return datetime.strptime(text, form).strftime(out)
        except ValueError:
            return ""

    if not RAIN_TEXT.search(text):
        return {"kind": "", "rain_date": "", "lift_expected": ""}
    rained, lift = RAIN_LAST.search(text), RAIN_LIFT.search(text)
    ends = ""
    if lift and lift.group(2):
        clock = re.sub(r"\s+", "", lift.group(2)).upper()
        ends = when(f"{lift.group(1)} {clock}", "%B %d, %Y %I:%M%p", "%Y-%m-%dT%H:%M")
    elif lift:
        ends = when(lift.group(1), "%B %d, %Y", "%Y-%m-%d")
    return {"kind": "rain", "rain_date": when(rained.group(1), "%B %d, %Y", "%Y-%m-%d") if rained else "",
            "lift_expected": ends}


def notices(client: Client, site: str, station: str) -> list[dict]:
    """A station's events in force as the county's map describes them
    (`BlockMarkup.GetEventsList`). On 1 Jan 2027 all 83 General Rain
    Advisories in force said they were one, and none of the 12 other events
    had any text: a notice with none is kept as one read and empty."""

    out = []
    for r in rows(client.aggregate("BlockMarkup.GetEventsList", {"SiteId": site}, max_records=50)):
        event, kind = r.get("Event") or {}, (r.get("EventType") or {}).get("Id")
        if (r.get("Site") or {}).get("StationID") == station:
            text = notice_text(event.get("DescriptionIssue"))
            out.append({"station": station, "event_type": EVENT_TYPE.get(kind, str(kind or "")),
                        "issued_utc": utc_text(event.get("IssueDateTime")), **read_notice(text), "text": text})
    return out


#: An advisory posted at this many stations in the same second is the
#: county's for all its coastal waters, which only a General Rain Advisory
#: is. To 1 Jan 2027 a county-wide one was at 69 to 83 stations and no other
#: at more than 5.
COUNTY_WIDE = 30

#: The county extends one by lifting it and posting another, seconds apart or
#: overlapping: within this it is the same advisory.
RAIN_GAP = timedelta(hours=1)

#: One that stood for less was a trial: on 1 Sep 2026, a dry day, it posted
#: two county-wide and lifted each within a minute.
RAIN_STOOD = timedelta(hours=1)


def rain_spells(events: list[dict]) -> list[dict]:
    """Each General Rain Advisory in the posting report, oldest first: from
    its first posting (`since_utc`) through the one now standing for it
    (`posted_utc`) to its lift, empty while it stands. It lasts while
    COUNTY_WIDE stations are under it, so one station's row left open does
    not hold it. The `events` are every station's, not only ours."""

    issues: dict[str, dict[str, str]] = {}
    for e in events:
        if e["event_type"] == "Advisory" and e["issued_utc"]:
            ends = issues.setdefault(e["issued_utc"], {})
            ends[e["station"]] = max(ends.get(e["station"], ""), e["lifted_utc"] or "~")
    out: list[dict] = []
    for issued, ends in sorted(issues.items()):
        if len(ends) < COUNTY_WIDE:
            continue
        end = sorted(ends.values(), reverse=True)[COUNTY_WIDE - 1]
        last = out[-1] if out else None
        if last and (last["end"] == "~" or parse_iso(issued) <= parse_iso(last["end"]) + RAIN_GAP):
            last.update(posted_utc=issued, end=max(last["end"], end), stations=max(last["stations"], len(ends)))
        else:
            out.append({"since_utc": issued, "posted_utc": issued, "end": end, "stations": len(ends)})
    return [{"since_utc": s["since_utc"], "posted_utc": s["posted_utc"],
             "lifted_utc": "" if s["end"] == "~" else s["end"], "stations": str(s["stations"])}
            for s in out if s["end"] == "~" or parse_iso(s["end"]) - parse_iso(s["since_utc"]) >= RAIN_STOOD]


def rain_now(spells: list[dict], now) -> dict | None:
    """The General Rain Advisory in force at `now`."""

    return next((s for s in reversed(spells) if parse_iso(s["since_utc"]) <= now
                 and (not s["lifted_utc"] or parse_iso(s["lifted_utc"]) > now)), None)


# ------------------------------------------------------------------ the archive

ARCHIVE = "beach_water"
SAMPLE_FIELDS = ("sample_id", "sample_date", "sample_time", "parameter", "method", "qualifier", "result",
                 "units", "comments", "first_seen_utc")
EVENT_FIELDS = ("station", "event_type", "issued_utc", "lifted_utc", "distance", "indicator", "reason",
                "public_notification", "first_seen_utc")
EVENT_KEY = ("station", "event_type", "issued_utc", "lifted_utc")
STATUS_FIELDS = ("first_seen_utc", "station", "priority", "status")
NOTICE_FIELDS = ("station", "event_type", "issued_utc", "kind", "rain_date", "lift_expected", "text",
                 "first_seen_utc")
RAIN_FIELDS = ("since_utc", "posted_utc", "lifted_utc", "stations", "first_seen_utc")

#: A collection fetches only when the last fetch is at least this old: 0,
#: every collection (owner's request, 2026-10-31, after colleagues saw a
#: South advisory before the page did). At 30 min, reads landed 30-40 min
#: apart on the 10-minute collection cycle; the site itself showed the
#: 30 Oct advisory between 23 and 53 min after its own issue time (nothing
#: at the 23:05Z read, there at 23:35Z). A read is ~12 requests and ~3 s:
#: the block scripts are fetched only when their version changes
#: (`Client.start`'s cache, kept in state.json).
MIN_INTERVAL_MIN = 0

STATE = "state.json"


def utc_text(stamp: str | None) -> str:
    """The site's DateTime as the archive keeps it, whole seconds UTC; the
    null date as empty. ("2026-08-09T23:23:00.253Z" -> "2026-08-09T23:23:00Z")"""

    stamp = (stamp or "").strip()
    if not stamp or stamp.startswith("1900-01-01"):
        return ""
    stamp = stamp.rstrip("Z").split(".")[0]
    return stamp + "Z"


def sample_row(r: dict) -> dict:
    sm = r.get("Sample") or {}
    return {"sample_id": str(sm.get("Id", "")), "sample_date": sm.get("SampleDate", ""),
            "sample_time": sm.get("SampleTime", ""),
            "parameter": (r.get("Parameter") or {}).get("Label") or sm.get("ParameterOther", ""),
            "method": (r.get("AnalysisMethod") or {}).get("Label") or sm.get("AnalysisMethodOther", ""),
            "qualifier": sm.get("Qualifier", ""), "result": str(sm.get("Result", "")),
            "units": (r.get("Units") or {}).get("Label") or sm.get("UnitOther", ""),
            "comments": (sm.get("Comments") or "").strip()}


def event_row(r: dict) -> dict:
    return {"station": r.get("StationID", ""), "event_type": r.get("EventType", ""),
            "issued_utc": utc_text(r.get("IssueDateTime")), "lifted_utc": utc_text(r.get("LiftedDateTime")),
            "distance": (r.get("Distance") or "").strip(), "indicator": (r.get("IndicatorDetails") or "").strip(),
            "reason": (r.get("Reason") or "").strip(),
            "public_notification": (r.get("PublicNotification") or "").strip()}


def _read(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def _append(path: Path, fields, new: list[dict]) -> None:
    if not new:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    fresh = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        if fresh:
            writer.writeheader()
        writer.writerows(new)


def newest_samples(rows: list[dict]) -> list[dict]:
    """Each sample as the county last had it: of the rows under one id, the
    newest seen. The rows before it are what it said until then."""

    return list({r["sample_id"]: r for r in sorted(rows, key=lambda r: r["first_seen_utc"])}.values())


def store_samples(data_dir: Path, station: str, got: list[dict], seen: str) -> tuple[int, list[str]]:
    """Append each sample not yet archived, by the county's own id, and each
    one it has changed since: a new row under the same id, the old one left
    as it was. Returns how many are new, and what was corrected in words. A
    result gone blank is no correction, and an id listed twice in one read
    is unchanged while either row is the one archived, so it cannot add a
    row every collection (neither seen in 496 samples to 24 Dec 2026)."""

    path = Path(data_dir) / ARCHIVE / "samples" / f"{station}.csv"
    have = {r["sample_id"]: r for r in newest_samples(_read(path))}
    listed: dict[str, list[dict]] = {}
    for r in sorted(got, key=lambda x: (x["sample_date"], x["sample_time"], x["sample_id"])):
        listed.setdefault(r["sample_id"], []).append(r)
    new, corrected = [], []
    for sid, versions in listed.items():
        old, r = have.get(sid), versions[0]
        if old is not None:
            if not r["result"] or any(all(old.get(k, "") == v[k] for k in SAMPLE_FIELDS[:-1]) for v in versions):
                continue
            corrected.append(f"{sid} of {old['sample_date']}: " + ", ".join(
                f"{k} {old.get(k, '')!r} to {r[k]!r}" for k in SAMPLE_FIELDS[:-1] if old.get(k, "") != r[k]))
        new.append({**r, "first_seen_utc": seen})
    _append(path, SAMPLE_FIELDS, new)
    return len(new) - len(corrected), corrected


def store_events(data_dir: Path, got: list[dict], stations, seen: str) -> int:
    """Append each of the stations' events not yet archived, keyed by
    station, type, issue and lift time: the report lists an event once per
    beach group it belongs to, and the groups' rows differ in their free
    text (one Center closure read "1.5 Miles" in one group and "300 ft" in
    another, probe run 8), so the first row seen is kept. A lift time set or
    moved later is a new row, and both are kept."""

    path = Path(data_dir) / ARCHIVE / "events.csv"
    key = lambda r: tuple(r[k] for k in EVENT_KEY)
    have = {key(r) for r in _read(path)}
    new = []
    for r in got:
        if r["station"] in stations and key(r) not in have:
            have.add(key(r))
            new.append({**r, "first_seen_utc": seen})
    new.sort(key=lambda x: (x["station"], x["issued_utc"], x["lifted_utc"]))
    _append(path, EVENT_FIELDS, new)
    return len(new)


def store_notices(data_dir: Path, got: list[dict], seen: str) -> list[dict]:
    """Append each notice not yet archived, by station, type and issue, and
    each one the county has reworded since (it dates the last rain and the
    lift in the text): a new row, both kept. One listed twice in one read is
    unchanged while either is the one archived, so it cannot add a row every
    collection. Returns the rows added."""

    path = Path(data_dir) / ARCHIVE / "notices.csv"
    key = lambda r: (r["station"], r["event_type"], r["issued_utc"])
    have = {key(r): r["text"] for r in _read(path)}
    listed: dict[tuple, list[dict]] = {}
    for r in got:
        listed.setdefault(key(r), []).append(r)
    new = [{**v[0], "first_seen_utc": seen} for k, v in sorted(listed.items())
           if have.get(k) not in [r["text"] for r in v]]
    _append(path, NOTICE_FIELDS, new)
    return new


def store_rain(data_dir: Path, spells: list[dict], seen: str) -> int:
    """Append each General Rain Advisory not yet archived, and each one
    posted again or lifted since: a new row under the same `since_utc`, the
    newest read."""

    path = Path(data_dir) / ARCHIVE / "rain.csv"
    state = lambda r: (r["posted_utc"], r["lifted_utc"])
    have = {r["since_utc"]: state(r) for r in _read(path)}
    new = [{**s, "first_seen_utc": seen} for s in spells if have.get(s["since_utc"]) != state(s)]
    _append(path, RAIN_FIELDS, new)
    return len(new)


def store_status(data_dir: Path, current: dict[str, tuple], seen: str) -> list[str]:
    """Log each station's status when it differs from its last logged one.
    Returns the stations that changed."""

    path = Path(data_dir) / ARCHIVE / "status.csv"
    last: dict[str, tuple] = {}
    for r in _read(path):
        last[r["station"]] = (r["priority"], r["status"])
    new = [{"first_seen_utc": seen, "station": st, "priority": p, "status": label}
           for st, (p, label) in sorted(current.items()) if last.get(st) != (p, label)]
    _append(path, STATUS_FIELDS, new)
    return [r["station"] for r in new]


def read_state(data_dir: Path) -> dict:
    path = Path(data_dir) / ARCHIVE / STATE
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def write_state(data_dir: Path, state: dict) -> None:
    path = Path(data_dir) / ARCHIVE / STATE
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def due(state: dict, now, min_interval_min: float) -> bool:
    last = parse_iso(state.get("last_fetch_utc"))
    return last is None or (now - last).total_seconds() >= min_interval_min * 60


def collect(data_dir: Path = DEFAULT_DATA_DIR, min_interval_min: float = 0) -> tuple[list[str], int]:
    """One collection: each station's samples and status, the stations'
    events from the posting report, what the county says of those in force,
    its General Rain Advisories, and the legend. Skipped while the last
    fetch is under `min_interval_min` old."""

    reg = registry()
    now = utcnow()
    seen = to_iso(now)
    state = read_state(data_dir)
    if not due(state, now, min_interval_min):
        return [(f"Beach water: last fetched {state.get('last_fetch_utc')}, under "
                 f"{min_interval_min:.0f} min ago; not fetched.")], 0
    lines = [f"## Beach water quality ({reg['base']})", "", f"Run at {seen}.", ""]
    state["last_fetch_utc"] = seen
    try:
        client = Client(reg["base"]).start(state.get("scripts"))
        labels = legend(client)
        ours = stations(reg)
        ev = [event_row(r) for r in events(client)]
        current: dict[str, tuple] = {}
        notes: dict[str, str] = {}
        held: dict[str, dict | None] = {}
        for place, v in ours.items():
            raw = samples(client, v["site"])
            # Only the station's own rows: a filter the county changes must
            # not file another station's results under this one.
            foreign = sorted({str((r.get("Site") or {}).get("StationID")) for r in raw}
                             - {v["station"]})
            got = [sample_row(r) for r in raw if (r.get("Site") or {}).get("StationID") == v["station"]]
            added, corrected = store_samples(data_dir, v["station"], got, seen)
            p = priority(client, v["site"])
            mine = in_force(ev, v["station"], now)
            label, note = status_of(mine, p)
            held[v["station"]] = standing(mine, label)
            current[v["station"]] = (str(p) if p is not None else "", label)
            if note:
                notes[v["station"]] = note
                print(f"::warning title=Beach water status, {v['station']}::{note}", file=sys.stderr)
            newest = max((r["sample_date"] for r in got), default="none")
            lines.append(f"- {place} {v['station']} (site {v['site']}): {label}; {len(got)} samples, {added} new, "
                         f"{len(corrected)} corrected by the county (both kept), newest {newest}")
            lines += [f"  - corrected: {x}" for x in corrected]
            if foreign:
                lines.append(f"  - rows from other stations: {foreign}")
            if note:
                lines.append(f"  - **status cross-check**: {note}")
        # Only the map's: a position not read costs the collection nothing,
        # and the last one read stands.
        if positions_due(state, ours, now):
            try:
                got = positions(client, ours)
            except (urllib.error.URLError, TimeoutError, OSError, ValueError, TypeError, AttributeError,
                    Refused) as exc:
                got = {}
                lines.append(f"- positions not read: {type(exc).__name__}: {exc}")
            missing = sorted(v["station"] for v in ours.values() if v["station"] not in got)
            if missing:
                print(f"::warning title=Beach water positions::not read for {', '.join(missing)}", file=sys.stderr)
            was = state.get("positions") or {}
            moved = sorted(st for st, at in got.items() if st in was and was[st] != at)
            if moved:
                lines.append(f"- the county moved: {', '.join(f'{st} {was[st]} to {got[st]}' for st in moved)}")
            state["positions"] = {**was, **got}
            if not missing:
                state["positions_utc"] = seen
        spells = rain_spells(ev)
        raining = rain_now(spells, now)
        store_rain(data_dir, spells, seen)
        state["rain"] = raining
        if raining:
            lines.append(f"- General Rain Advisory since {raining['since_utc']}, last posted {raining['posted_utc']}, "
                         f"at {raining['stations']} stations")
        # A notice not read costs the collection nothing: the last ones read
        # stand under their own time.
        try:
            said = {v["station"]: notices(client, v["site"], v["station"]) for v in ours.values()}
        except (urllib.error.URLError, TimeoutError, OSError, ValueError, KeyError, TypeError, AttributeError,
                Refused) as exc:
            lines.append(f"- notices not read: {type(exc).__name__}: {exc}")
            print(f"::warning title=Beach water notices::not read: {type(exc).__name__}: {exc}", file=sys.stderr)
        else:
            new = store_notices(data_dir, [n for got in said.values() for n in got], seen)
            lines.append(f"- notices: {sum(map(len, said.values()))} in force, {len(new)} new or reworded")
            state["notices"] = {st: [{k: n[k] for k in NOTICE_FIELDS[1:-2]} for n in got] for st, got in said.items()}
            state["notices_utc"] = seen
            doubts = []
            for n in new:
                if n["kind"] == "rain" and not (n["rain_date"] and n["lift_expected"]):
                    doubts.append(f"{n['station']}: its last rain or its expected lift was not read from the notice")
            for st, got in said.items():
                if any(n["kind"] == "rain" for n in got) != bool(raining):
                    doubts.append(f"{st}: its notice {'does not say' if raining else 'says'} rain, and the posting "
                                  f"report has {'an' if raining else 'no'} advisory county-wide")
            for doubt in doubts:
                lines.append(f"  - **rain cross-check**: {doubt}")
                print(f"::warning title=Beach water rain advisory::{doubt}", file=sys.stderr)
        added = store_events(data_dir, ev, {v["station"] for v in ours.values()}, seen)
        changed = store_status(data_dir, current, seen)
        lines.append(f"- posting report: {len(ev)} rows, {added} new event rows at the {len(ours)} stations")
        if changed:
            lines.append(f"- status changed: {', '.join(changed)}")
    except (urllib.error.URLError, TimeoutError, OSError, ValueError, KeyError, Refused) as exc:
        state["last_error"] = f"{seen} {type(exc).__name__}: {exc}"
        write_state(data_dir, state)
        denied = "Tunnel connection failed" in str(exc) and "403" in str(exc)
        return lines + [f"FAILED: {type(exc).__name__}: {exc}"], 2 if denied else 1
    state.update({"last_ok_utc": seen, "module_version": client.module_version, "scripts": client.scripts,
                  "legend": {str(k): v for k, v in sorted(labels.items())},
                  "current": {st: {"priority": p, "status": label, "event": held[st],
                                   **({"note": notes[st]} if st in notes else {})}
                              for st, (p, label) in sorted(current.items())}})
    state.pop("last_error", None)
    write_state(data_dir, state)
    return lines, 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Archive the county's beach water quality at Coronado.")
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--min-interval-min", type=float, default=0,
                        help="Skip when the last fetch is under this many minutes old.")
    args = parser.parse_args(argv)
    lines, code = collect(args.data_dir, args.min_interval_min)
    text = "\n".join(lines)
    print(text)
    write_step_summary(text)
    return code


if __name__ == "__main__":
    sys.exit(main())

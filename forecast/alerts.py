"""NWS's coast and ocean alerts: which are in force, and over which hours.

    python -m forecast.alerts      # data/live/alerts.json, from data/alerts/

Owner's request and calls, 2026-10-24: NWS warnings like the Coastal Flood
Warning at Coronado shown while they are in force -- a line each at the top
of the LIVE Briefing (`forecast.briefing`), and on the Forecast tab above the
Swell card over the hours each covers. Read from the archive
`collector.nwsalerts` keeps, never fetched here.

**Coast and ocean only** (owner's choice): from the land zone (CAZ043), the
events in `COASTAL_EVENTS`; from the coastal waters (PZZ750), every alert.
Heat, fire weather and wind on land are not shown. A test, exercise or
draft is never shown (``status`` must be ``Actual``).

**In force** is NWS's own times, never inferred: from the hazard's onset (its
``effective`` without one), and never before the alert was sent, to its
``ends`` (its ``expires`` without one). A later alert that references it,
or the next version of its VTEC event for one of our zones, replaces it
from when that one was sent, and an alert that only ends others
(a ``Cancel``, or VTEC actions all CAN / EXP / UPG) is never shown itself.
Each version is its own `segment`, so a past hour reads the version in force
then. An alert missed between collections is a gap: nothing here fills it.

**The LIVE Briefing also shows one still to start** (owner's call,
2026-11-25, after a High Surf Advisory issued for 1 PM read as missing at
9 AM): sent by the build, its onset after it, and neither replaced nor
ended before then -- "High Surf Advisory from 1 PM Wed until 4 AM Fri", as
NWS's own page lists it. LIVE only: a Forecast hour shows the alerts in
force over that hour, never one that starts later.

**A version says when NWS issued its event and last moved its end** (owner's
report and wording, 2026-12-30): NWS's own headline says "issued" and the
send time on every version, a routine re-send and an extension alike, so it
is not shown. `histories` reads the VTEC actions instead, and the page
words them (`alertHistory`).
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.parse
from datetime import datetime, timedelta, timezone
from pathlib import Path

from collector.common import DEFAULT_DATA_DIR, ISO, utcnow
from collector.nwsalerts import ARCHIVE_DIR, COUNTY, LAND_ZONE, MARINE_ZONE

#: The land zone's coast and ocean events, as NWS names them.
COASTAL_EVENTS = frozenset({
    "Coastal Flood Warning", "Coastal Flood Watch", "Coastal Flood Advisory", "Coastal Flood Statement",
    "High Surf Warning", "High Surf Advisory", "Rip Current Statement", "Beach Hazards Statement",
    "Tsunami Warning", "Tsunami Watch", "Tsunami Advisory", "Storm Surge Warning", "Storm Surge Watch",
})
#: VTEC actions that end an event rather than carry it.
ENDING = frozenset({"CAN", "EXP", "UPG"})
#: VTEC actions that carry an event to zones it was not in, which begins it
#: there, and those that move its times (EXB does both).
JOINING = frozenset({"EXA", "EXB"})
MOVING = frozenset({"EXT", "EXB"})
#: How far back alerts.json reaches: the Forecast tab's 48 h of past hours.
PAST_H = 48

#: NWS's page for an alert, as the owner's link has it (2026-10-24): the land
#: zone with its county and fire zone, Coronado's place, and the event.
PAGE = "https://forecast.weather.gov/showsigwx.php"
LINK = {"warnzone": LAND_ZONE, "warncounty": COUNTY, "firewxzone": "CAZ243",
        "local_place1": "Coronado CA", "lat": "32.6858", "lon": "-117.182"}


def _utc(stamp: str | None) -> datetime | None:
    if not stamp:
        return None
    return datetime.fromisoformat(stamp.replace("Z", "+00:00")).astimezone(timezone.utc)


def _iso(t: datetime | None) -> str | None:
    return t.strftime(ISO) if t else None


def load(data_dir: Path) -> list[dict]:
    """Every archived alert's properties, oldest sent first."""

    out = []
    for path in sorted((Path(data_dir) / ARCHIVE_DIR).glob("*/*.json")):
        try:
            props = json.loads(path.read_text(encoding="utf-8")).get("properties") or {}
        except ValueError:
            continue
        if props.get("id") and props.get("sent"):
            out.append(props)
    return sorted(out, key=lambda p: _utc(p["sent"]))


def zones(props: dict) -> list[str]:
    return list((props.get("geocode") or {}).get("UGC") or [])


def marine(props: dict) -> bool:
    return MARINE_ZONE in zones(props)


def relevant(props: dict) -> bool:
    """Coast and ocean, actual: every coastal-waters alert, and the land
    zone's coast and ocean events."""

    if props.get("status") != "Actual":
        return False
    return marine(props) or (LAND_ZONE in zones(props) and props.get("event") in COASTAL_EVENTS)


def _vtec(props: dict) -> list[list[str]]:
    """Each VTEC line's parts: "/O.CON.KSGX.CF.W.0003.../" ->
    ["O", "CON", "KSGX", "CF", "W", "0003", ...]."""

    return [line.strip("/").split(".") for line in (props.get("parameters") or {}).get("VTEC") or []]


def actions(props: dict) -> list[str]:
    """Each VTEC line's action: "/O.CON.KSGX.CF.W.0003.../" -> "CON"."""

    return [parts[1] for parts in _vtec(props) if len(parts) > 1]


#: The zones an alert is read for.
OURS = frozenset({LAND_ZONE, MARINE_ZONE})


def events(props: dict) -> set[tuple]:
    """Each operational VTEC line's event, NWS's identity for it across
    versions: "/O.CON.KSGX.CF.W.0003.../" -> ("KSGX", "CF", "W", "0003")."""

    return {tuple(parts[2:6]) for parts in _vtec(props) if len(parts) > 5 and parts[0] == "O"}


def ending(props: dict) -> bool:
    """Whether the alert only ends others: a Cancel, or every VTEC line an end."""

    acts = actions(props)
    return props.get("messageType") == "Cancel" or (bool(acts) and all(a in ENDING for a in acts))


def url(props: dict) -> str:
    """NWS's page for it: the owner's link for the land zone, the coastal
    waters' own zone for a marine alert."""

    query = dict(LINK, product1=props.get("event") or "")
    if marine(props) and LAND_ZONE not in zones(props):
        query.update(warnzone=MARINE_ZONE, warncounty="marine", firewxzone="")
    return f"{PAGE}?{urllib.parse.urlencode(query)}"


def histories(alerts: list[dict]) -> dict[str, dict]:
    """Each version's history as of that version, by id: when NWS issued its
    event (`issued_utc`) and last moved its end (`change`, "extended",
    "shortened" or None, and `change_utc`). `alerts` is oldest sent first.

    Read off each event's own VTEC actions for our zones. What the archive
    missed is None, never a guess: no first issue without the version that
    began the event, and no time for a moved end whose own version is not
    there. An office's event numbers start again each January, so an event
    once ended is never carried on. Without VTEC an ``Alert`` naming no
    earlier one is its own issue, and any other is of one we cannot name.
    """

    runs: dict[tuple, dict | None] = {}      # (event, zone) -> its run so far
    out: dict[str, dict] = {}
    for props in alerts:
        if props.get("status") != "Actual":
            continue
        sent, ends = _utc(props["sent"]), _utc(props.get("ends"))
        acts = {tuple(line[2:6]): line[1] for line in _vtec(props) if len(line) > 5 and line[0] == "O"}
        live = []
        for event, act in acts.items():
            for zone in set(zones(props)) & OURS:
                if act in ENDING or props.get("messageType") == "Cancel":
                    runs[event, zone] = None
                    continue
                run = runs.get((event, zone))
                if run and run["ends"] and run["ends"] <= sent:
                    run = None
                if act == "NEW" or (run is None and act in JOINING):
                    run = {"issued": sent, "change": None, "changed": None}
                elif run is None:
                    run = {"issued": None, "change": None, "changed": None}
                elif ends != run["ends"]:
                    # No end is later than any, as the Briefing's own "alert
                    # extended" has it.
                    later = ends is None or (run["ends"] is not None and ends > run["ends"])
                    run = {"issued": run["issued"], "change": "extended" if later else "shortened",
                           "changed": sent if act in MOVING else None}
                runs[event, zone] = {**run, "ends": ends}
                live.append(runs[event, zone])
        if not acts:
            first = props.get("messageType") == "Alert" and not props.get("references")
            live = [{"issued": sent if first else None, "change": None, "changed": None}]
        if live:
            run = min(live, key=lambda r: (r["issued"] is None, r["issued"] or sent))
            out[props["id"]] = {"issued_utc": _iso(run["issued"]), "change": run["change"],
                                "change_utc": _iso(run["changed"])}
    return out


def segments(alerts: list[dict]) -> list[dict]:
    """Each coast and ocean version's time in force, oldest first: from its
    onset (never before it was sent) to its end, or to when a later alert
    replaced it."""

    replaced: dict[str, datetime] = {}
    for props in alerts:
        sent = _utc(props["sent"])
        for ref in props.get("references") or []:
            rid = ref.get("identifier")
            if rid and (rid not in replaced or sent < replaced[rid]):
                replaced[rid] = sent
    # NWS re-sends an event as a fresh "Alert" naming no earlier version, so
    # references alone leave a version running to its own end after the
    # event was upgraded or cancelled (the 20 Nov Coastal Flood Watch). The
    # VTEC event is NWS's own identity: the next version of it for one of our
    # zones replaces this one from when it was sent.
    keyed = [(p, _utc(p["sent"]), events(p), set(zones(p)) & OURS) for p in alerts
             if p.get("status") == "Actual"]
    for props, sent, keys, ours in keyed:
        if not keys:
            continue
        nxt = [t for q, t, k, z in keyed if t > sent and keys & k and ours & z]
        if nxt and (props["id"] not in replaced or min(nxt) < replaced[props["id"]]):
            replaced[props["id"]] = min(nxt)
    said = histories(alerts)
    out = []
    for props in alerts:
        if not relevant(props) or ending(props):
            continue
        sent = _utc(props["sent"])
        start = max(_utc(props.get("onset") or props.get("effective")) or sent, sent)
        ends = _utc(props.get("ends"))
        end = ends or _utc(props.get("expires"))
        cut = [t for t in (end, replaced.get(props["id"])) if t]
        stop = min(cut) if cut else None
        if stop is not None and stop <= start:
            continue
        out.append({"id": props["id"], "event": props.get("event"), **said[props["id"]],
                    "url": url(props), "severity": props.get("severity"), "marine": marine(props),
                    "sent_utc": _iso(sent), "start_utc": _iso(start), "stop_utc": _iso(stop),
                    "ends_utc": _iso(ends)})
    # Each version's event in force SINCE: the start of its unbroken run of
    # versions (owner's call, 2026-12-19). A version starts when it is sent,
    # so NWS's reissue at 12:23Z on 19 Dec gave the High Surf Advisory, in
    # force since 05:00Z on 18 Dec, and the Coastal Flood Advisory, since
    # 12:00Z that day, one start, and the tie's alphabet put the Coastal
    # Flood Advisory on top. A run is versions of one event each starting by
    # the time an earlier one stops; an event that ends and is issued again
    # later starts a new run.
    for seg in out:
        since, moved = seg["start_utc"], True
        while moved:
            moved = False
            for other in out:
                if (other["event"] == seg["event"] and other["start_utc"] < since
                        and (other["stop_utc"] is None or other["stop_utc"] >= since)):
                    since, moved = other["start_utc"], True
        seg["since_utc"] = since
    return out


def _covers(seg: dict, a: datetime, b: datetime) -> bool:
    stop = _utc(seg["stop_utc"])
    return _utc(seg["start_utc"]) < b and (stop is None or stop > a)


def in_force(segs: list[dict], at: datetime) -> list[dict]:
    """The alerts in force at `at`, a line an event: when two are in force
    for one event (the land's and the waters'), the one ending last. In
    force longest first, through every reissue (`since_utc`), then the one
    ending first (owner's call, 2026-12-19: "it should stay on top until it
    expires")."""

    best: dict[str, dict] = {}
    for seg in segs:
        if _utc(seg["sent_utc"]) <= at and _covers(seg, at, at + timedelta(seconds=1)):
            have = best.get(seg["event"])
            if have is None or (seg["stop_utc"] or "~") > (have["stop_utc"] or "~"):
                best[seg["event"]] = seg
    return sorted(best.values(), key=lambda s: (s.get("since_utc") or s["start_utc"], s["ends_utc"] or s["stop_utc"] or "~", s["event"]))


def upcoming(segs: list[dict], at: datetime) -> list[dict]:
    """The alerts sent by `at` that start after it, a line an event: the
    one starting first (then ending last). A version replaced or ended
    before its onset has no segment, so it is never here."""

    best: dict[str, dict] = {}
    for seg in segs:
        if _utc(seg["sent_utc"]) <= at < _utc(seg["start_utc"]):
            have = best.get(seg["event"])
            if have is None or seg["start_utc"] < have["start_utc"] or (
                    seg["start_utc"] == have["start_utc"] and (seg["stop_utc"] or "~") > (have["stop_utc"] or "~")):
                best[seg["event"]] = seg
    return sorted(best.values(), key=lambda s: (s["start_utc"], s["event"]))


def briefing(data_dir: Path, at: datetime) -> list[dict]:
    """The Briefing's alerts: those in force at the build, then those sent
    by it that start later (an event already in force keeps its one line),
    as the page words them -- the event, its NWS start and end, when it was
    sent, issued and last changed, and its page."""

    seen = [p for p in load(data_dir) if _utc(p["sent"]) <= at]
    segs = segments(seen)
    now = in_force(segs, at)
    held = {s["event"] for s in now}
    later = [s for s in upcoming(segs, at) if s["event"] not in held]
    return [{k: s[k] for k in ("id", "event", "issued_utc", "change", "change_utc", "sent_utc", "url",
                               "start_utc", "ends_utc")}
            for s in now + later]


def build(data_dir: Path = DEFAULT_DATA_DIR, at: datetime | None = None) -> dict:
    """alerts.json: every version in force at some moment from 48 h back on,
    as NWS had it by `at`, for the Forecast tab's hours."""

    at = at or utcnow()
    seen = [p for p in load(data_dir) if _utc(p["sent"]) <= at]
    since = at - timedelta(hours=PAST_H)
    segs = [s for s in segments(seen) if s["stop_utc"] is None or _utc(s["stop_utc"]) > since]
    return {"generated_utc": _iso(at.replace(microsecond=0)), "zones": [LAND_ZONE, MARINE_ZONE],
            "provider": "NWS", "alerts": segs}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--out", type=Path, default=None, help="default DATA_DIR/live/alerts.json")
    args = parser.parse_args(argv)
    out = args.out or Path(args.data_dir) / "live" / "alerts.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    got = build(args.data_dir)
    out.write_text(json.dumps(got, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{len(got['alerts'])} coast and ocean alert version(s) from {PAST_H} h back -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

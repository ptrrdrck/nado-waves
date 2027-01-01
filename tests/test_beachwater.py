"""collector.beachwater: the county's water quality at Coronado's three
breaks and Glorietta Bay, read through the site's own screen services, each sample and
event kept once, each status change logged."""

from __future__ import annotations

import csv
import json
from datetime import datetime, timedelta, timezone

import pytest

from collector import beachwater as bw


def _sample(sid, date, result, qualifier="=", station="IB-079", method="ddPCR", units="Copies/100ml"):
    """One row as SampleBlock.GetSamples returns it (probe run 6)."""
    return {"AnalysisMethod": {"Id": 0, "Label": method}, "Site": {"StationID": station},
            "Parameter": {"Id": 0, "Label": "Enterococcus"}, "Units": {"Id": 0, "Label": units},
            "Sample": {"Id": sid, "SampleDate": date, "SampleTime": "07:06:00", "Result": result,
                       "Qualifier": qualifier, "Comments": "", "ParameterOther": "", "AnalysisMethodOther": "",
                       "UnitOther": ""}}


def _event(station, kind, issued, lifted="1900-01-01T00:00:00", group="All County", distance="300 ft"):
    """One row of the posting report (SamplePostingReportBlock.GetSites)."""
    return {"BeachName": "Coronado City Beaches", "Distance": distance, "EventType": kind, "GroupName": group,
            "IndicatorDetails": "", "PublicNotification": "", "Reason": "", "StationID": station,
            "IssueDateTime": issued, "LiftedDateTime": lifted, "CompletedWithin3Hours": True, "District": 3}


#: The county's words for the General Rain Advisory in force on 1 Jan 2027
#: (BlockMarkup.GetEventsList), the middle left out.
RAIN = ("<p><strong>GENERAL RAIN ADVISORY IN EFFECT</strong></p>\n\n<p>The Department of Environmental Health and "
        "Quality has issued a GENERAL RAIN ADVISORY for the coastal waters of San Diego County due to contamination by "
        "urban runoff following rain. The most recent rain event occurred <strong>January 1, 2027</strong>.</p>\n\n"
        "<p>The anticipated lift date, subject to change: <strong>January 4, 2027 ~ 8:30 AM.**</strong></p>\n")


def _notice(station, issued, text, type_id=1):
    """One row of BlockMarkup.GetEventsList: an event in force at a site."""
    return {"EventType": {"Id": type_id, "Label": ""}, "Site": {"Id": "0", "StationID": station},
            "Event": {"Id": "0", "DescriptionIssue": text, "IssueDateTime": issued, "CategoryId": 0,
                      "LiftedDateTime": "1900-01-01T00:00:00"}}


def _wide(issued, *ends, n=76, distance="70 miles"):
    """An advisory posted at `n` stations, a copy for each of `ends`."""
    return [bw.event_row(_event(f"S-{i:03d}", "Advisory", issued, end, distance=distance))
            for i in range(n) for end in ends or ("1900-01-01T00:00:00",)]


def test_the_registry_holds_ids_never_a_coordinate():
    reg = bw.registry()
    assert reg["base"] == "https://cosdapps.sandiegocounty.gov/sdbeachinfo"
    assert set(reg["breaks"]) == {"coronado_north", "coronado_center", "coronado_south"}
    assert {v["station"] for v in reg["breaks"].values()} == {"EH-060", "EH-050", "IB-079"}
    # Glorietta Bay is on the bay side: collected, and never a break.
    assert {k: v["station"] for k, v in reg["bay"].items()} == {"glorietta_bay": "EH-080"}
    assert list(bw.stations(reg)) == ["coronado_north", "coronado_center", "coronado_south", "glorietta_bay"]
    for v in bw.stations(reg).values():
        assert set(v) == {"station", "site", "name"} and v["site"].isdigit()      # positions are read, never typed


def test_a_scripts_aggregates_are_found_by_name_and_api_version():
    js = ('return controller.callAggregateWithStartIndexAndClientVars("ScreenDataSetGetSamples", '
          '"screenservices/CoSD_Beach_Water_CW/MainFlow/SampleBlock/ScreenDataSetGetSamples", '
          '"L1afk6NDVnwatxTYNUtNLA", maxRecords, startIndex, function (b) {')
    assert bw.CALL.findall(js) == [("ScreenDataSetGetSamples",
                                    "screenservices/CoSD_Beach_Water_CW/MainFlow/SampleBlock/ScreenDataSetGetSamples",
                                    "L1afk6NDVnwatxTYNUtNLA")]


def test_the_sites_times_are_whole_seconds_utc_and_its_null_date_is_empty():
    assert bw.utc_text("2026-08-09T23:23:00.253Z") == "2026-08-09T23:23:00Z"
    assert bw.utc_text("2026-10-26T18:00:00Z") == "2026-10-26T18:00:00Z"
    assert bw.utc_text("1900-01-01T00:00:00") == "" and bw.utc_text(None) == ""


def _archived(tmp_path, station="IB-079"):
    with (tmp_path / "beach_water" / "samples" / f"{station}.csv").open() as fh:
        return list(csv.DictReader(fh))


def test_samples_are_kept_once_by_the_countys_id_and_a_corrected_one_is_a_new_row(tmp_path):
    """Owner's request, 2026-12-24: show the county's corrected results, keep
    both on file."""
    got = [bw.sample_row(_sample("7669", "2026-10-27", "195", "<")),
           bw.sample_row(_sample("7785", "2026-10-28", "420"))]
    assert got[0]["qualifier"] == "<" and got[0]["units"] == "Copies/100ml"
    assert bw.store_samples(tmp_path, "IB-079", got, "2026-10-30T01:23:01Z") == (2, [])
    assert bw.store_samples(tmp_path, "IB-079", got, "2026-10-30T02:00:00Z") == (0, [])
    changed = [dict(got[1], result="421")]
    assert bw.store_samples(tmp_path, "IB-079", changed, "2026-10-30T03:00:00Z") == (
        0, ["7785 of 2026-10-28: result '420' to '421'"])
    assert bw.store_samples(tmp_path, "IB-079", changed, "2026-10-30T04:00:00Z") == (0, [])      # once, not each read
    kept = _archived(tmp_path)
    assert [(r["sample_id"], r["result"], r["first_seen_utc"]) for r in kept] == [
        ("7669", "195", "2026-10-30T01:23:01Z"), ("7785", "420", "2026-10-30T01:23:01Z"),
        ("7785", "421", "2026-10-30T03:00:00Z")]
    assert [r["result"] for r in bw.newest_samples(kept)] == ["195", "421"]
    # Corrected back: said again, and read as the county has it.
    assert bw.store_samples(tmp_path, "IB-079", [got[1]], "2026-10-30T05:00:00Z")[1]
    assert [r["result"] for r in bw.newest_samples(_archived(tmp_path))] == ["195", "420"]


def test_a_blank_or_a_twice_listed_sample_is_no_correction(tmp_path):
    one = bw.sample_row(_sample("7785", "2026-10-28", "420"))
    other = dict(one, result="9")
    bw.store_samples(tmp_path, "IB-079", [one], "2026-10-30T01:23:01Z")
    for got in ([dict(one, result="")], [other, one], [one, other]):
        assert bw.store_samples(tmp_path, "IB-079", got, "2026-10-30T02:00:00Z") == (0, [])
    assert len(_archived(tmp_path)) == 1


def test_an_event_listed_in_several_groups_is_kept_once_and_a_moved_lift_is_a_new_row(tmp_path):
    """Probe run 8: one Center closure read "1.5 Miles" in one group and
    "300 ft" in another."""
    rows = [bw.event_row(_event("EH-050", "Closure", "2026-06-02T17:37:00Z", "2026-06-19T00:15:00Z",
                                distance="1.5 Miles")),
            bw.event_row(_event("EH-050", "Closure", "2026-06-02T17:37:00Z", "2026-06-19T00:15:00Z",
                                group="Coronado Shoreline")),
            bw.event_row(_event("IB-068", "Closure", "2026-10-29T23:24:00Z"))]
    stations = {"EH-060", "EH-050", "IB-079"}
    assert bw.store_events(tmp_path, rows, stations, "2026-10-30T01:23:01Z") == 1     # IB-068 is not ours
    assert bw.store_events(tmp_path, rows, stations, "2026-10-30T02:00:00Z") == 0
    rain = bw.event_row(_event("IB-079", "Advisory", "2026-10-23T18:00:00Z", "2026-10-26T18:00:00Z"))
    moved = dict(rain, lifted_utc="2026-10-27T18:00:00Z")
    assert bw.store_events(tmp_path, [rain], stations, "2026-10-23T19:00:00Z") == 1
    assert bw.store_events(tmp_path, [moved], stations, "2026-10-25T19:00:00Z") == 1
    with (tmp_path / "beach_water" / "events.csv").open() as fh:
        kept = list(csv.DictReader(fh))
    assert len(kept) == 3 and kept[0]["distance"] == "1.5 Miles"
    assert [r["lifted_utc"] for r in kept[1:]] == ["2026-10-26T18:00:00Z", "2026-10-27T18:00:00Z"]


def test_a_status_is_logged_when_it_changes_and_only_then(tmp_path):
    seen = "2026-10-30T01:23:01Z"
    assert bw.store_status(tmp_path, {"IB-079": ("", "Open"), "EH-050": ("", "Open")}, seen) == ["EH-050", "IB-079"]
    assert bw.store_status(tmp_path, {"IB-079": ("", "Open"), "EH-050": ("", "Open")}, seen) == []
    assert bw.store_status(tmp_path, {"IB-079": ("4", "Closed"), "EH-050": ("", "Open")}, seen) == ["IB-079"]


def test_every_collection_reads_the_site():
    """Owner's request, 2026-10-31: colleagues saw South's advisory before
    the page did. A collection ten minutes after the last still reads."""
    now = datetime(2026, 10, 30, 2, 0, tzinfo=timezone.utc)
    assert bw.MIN_INTERVAL_MIN == 0
    assert bw.due({}, now, bw.MIN_INTERVAL_MIN)
    assert bw.due({"last_fetch_utc": "2026-10-30T01:50:00Z"}, now, bw.MIN_INTERVAL_MIN)
    assert not bw.due({"last_fetch_utc": "2026-10-30T01:45:00Z"}, now, 30)     # the gate still works


def test_the_collection_step_reads_every_collection():
    from pathlib import Path

    wf = (Path(__file__).resolve().parent.parent / ".github/workflows/collect-beach-inputs.yml").read_text()
    step = wf[wf.index("python -m collector.beachwater"):].splitlines()[0]
    assert "--min-interval-min" not in step


def test_a_block_script_is_fetched_again_only_when_its_version_changes(monkeypatch):
    key = "/sdbeachinfo/scripts/CoSD_Beach_Water_CW.MainFlow.BlockLegend.mvc.js"
    script = ('controller.callAggregateWithStartIndexAndClientVars("ScreenDataSetGetLegends", '
              '"screenservices/CoSD_Beach_Water_CW/MainFlow/BlockLegend/ScreenDataSetGetLegends", "API1", m')
    version = ["?v1"]
    fetched = []

    def get(self, url):
        fetched.append(url)
        if url.endswith("/sdbeachinfo/"):
            return 'OSManifestLoader.indexVersionToken = "tok";'
        if "moduleinfo" in url:
            return json.dumps({"manifest": {"urlVersions": {key: version[0]}}})
        if "moduleversioninfo" in url:
            return json.dumps({"versionToken": "mod"})
        return script

    monkeypatch.setattr(bw.Client, "_get", get)
    first = bw.Client("https://example.invalid/sdbeachinfo").start()
    assert first.services == {"BlockLegend.GetLegends": (
        "screenservices/CoSD_Beach_Water_CW/MainFlow/BlockLegend/ScreenDataSetGetLegends", "API1")}
    cache = json.loads(json.dumps(first.scripts))                        # as state.json keeps it
    fetched.clear()
    again = bw.Client("https://example.invalid/sdbeachinfo").start(cache)
    assert again.services == first.services and not any(u.endswith(key + "?v1") for u in fetched)
    version[0] = "?v2"                                                   # the county redeployed
    fetched.clear()
    bw.Client("https://example.invalid/sdbeachinfo").start(cache)
    assert any(u.endswith(key + "?v2") for u in fetched)


class _Fake(bw.Client):
    """A client whose site is a dict: service -> rows, by StationIdFilter."""

    def __init__(self, by_service):
        super().__init__("https://example.invalid/sdbeachinfo")
        self.by_service = by_service
        self.services = {k: ("p", "a") for k in by_service}
        self.module_version = "v"
        self.calls = []

    def start(self, cache=None):
        self.scripts = {}
        return self

    def aggregate(self, service, variables, max_records=1000, start=0):
        self.calls.append((service, variables.get("StationIdFilter") or variables.get("SiteId"), start))
        got = self.by_service[service]
        got = got(variables) if callable(got) else got
        return {"List": {"List": got[start:start + max_records]}}


def _site(sid, name, lat, lon):
    """One row of the county's map (HomeBlockNew.GetSiteById), as read on
    24 Dec 2026: every site it samples, whatever SiteId is asked for."""
    return {"Id": sid, "LocationName": name, "BeachName": "Coronado City Beaches", "Latitude": lat, "Longitude": lon}


SITES = [_site("10", "Coronado North Beach", "32.685586", "-117.194319"),
         _site("7", "Coronado Main Lifeguard Tower", "32.68184", "-117.18526"),
         _site("121", "Avenida Lunar", "32.674066", "-117.1723"),
         _site("14", "Glorietta Bay", "32.67521446", "-117.16818134"),
         _site("3", "Cortez Ave", "32.5729", "-117.1328")]
POSITIONS = {"EH-060": [32.685586, -117.194319], "EH-050": [32.68184, -117.18526],
             "IB-079": [32.674066, -117.1723], "EH-080": [32.67521446, -117.16818134]}


def test_a_position_is_the_countys_own_and_never_another_sites_or_nowhere():
    """The registry's record id AND name: a renumbered site would put one
    station's pill on another's beach. SampleBlock's copy of the call answers
    0.0, 0.0, which is a position not read."""
    ours = bw.stations(bw.registry())
    assert bw.positions(_Fake({"HomeBlockNew.GetSiteById": SITES}), ours) == POSITIONS
    renumbered = [_site("10", "Cortez Ave", "32.5729", "-117.1328"), *SITES[1:]]
    assert "EH-060" not in bw.positions(_Fake({"HomeBlockNew.GetSiteById": renumbered}), ours)
    blank = [_site("10", "Coronado North Beach", "0.0", "0.0"), _site("7", "Coronado Main Lifeguard Tower", "", None)]
    assert bw.positions(_Fake({"HomeBlockNew.GetSiteById": blank}), ours) == {}


def test_positions_are_read_daily_or_while_one_is_missing():
    ours, now = bw.stations(bw.registry()), datetime(2026, 12, 24, 12, 0, tzinfo=timezone.utc)
    read = {"positions": POSITIONS, "positions_utc": "2026-12-24T02:00:00Z"}
    assert bw.positions_due({}, ours, now) and not bw.positions_due(read, ours, now)
    assert bw.positions_due(read, ours, now + timedelta(days=1))
    assert bw.positions_due({**read, "positions": {k: v for k, v in POSITIONS.items() if k != "EH-080"}}, ours, now)


@pytest.mark.parametrize("fault", [bw.Refused("not in the site's scripts (renamed or removed?)"), TimeoutError(),
                                   AttributeError("'list' object has no attribute 'get'")])
def test_positions_not_read_cost_the_collection_nothing_and_the_last_ones_stand(tmp_path, monkeypatch, fault):
    class NoMap(_Fake):
        def aggregate(self, service, variables, max_records=1000, start=0):
            if service == "HomeBlockNew.GetSiteById":
                raise fault
            return super().aggregate(service, variables, max_records, start)

    fake = NoMap({"SampleBlock.GetSamples": [], "SamplePostingReportBlock.GetSites": [],
                  "BlockLegend.GetLegends": [], "BlockMarkup.GetEvents": []})
    monkeypatch.setattr(bw, "Client", lambda base: fake)
    lines, code = bw.collect(tmp_path)
    state = json.loads((tmp_path / "beach_water" / "state.json").read_text())
    assert code == 0 and any("positions not read" in line for line in lines)
    assert state["positions"] == {} and "positions_utc" not in state and "last_ok_utc" in state
    bw.write_state(tmp_path, {**state, "positions": POSITIONS, "positions_utc": "2026-01-01T00:00:00Z"})
    assert bw.collect(tmp_path)[1] == 0
    kept = json.loads((tmp_path / "beach_water" / "state.json").read_text())
    assert kept["positions"] == POSITIONS and kept["positions_utc"] == "2026-01-01T00:00:00Z"     # asked again next time


def test_a_collection_files_only_a_stations_own_samples_and_pages_the_report(tmp_path, monkeypatch):
    sites = {v["site"]: v["station"] for v in bw.stations(bw.registry()).values()}
    report = [_event("IB-079", "Closure", f"2026-06-{d:02d}T17:37:00Z", f"2026-06-{d:02d}T23:00:00Z")
              for d in range(1, 29)] * 40                                   # 1,120 rows: two pages
    # South's of 30 Oct 2026: an Advisory with no end, the map reading 2.
    report.append(_event("IB-079", "Advisory", "2026-10-30T22:42:00Z", distance="300ft"))
    fake = _Fake({
        "SampleBlock.GetSamples": lambda v: [_sample("1", "2026-10-28", "420", station=sites[v["StationIdFilter"]]),
                                             _sample("2", "2026-10-28", "999", station="IB-050")],
        "SamplePostingReportBlock.GetSites": report,
        "BlockLegend.GetLegends": [{"Legend": {"Id": 2, "Label": "Open"}}, {"Legend": {"Id": 4, "Label": "Closed"}}],
        "BlockMarkup.GetEvents": lambda v: [{"PriorityMax": 2}] if v["SiteId"] == "121" else [],
        "BlockMarkup.GetEventsList": lambda v: [_notice("IB-079", "2026-10-30T22:42:00Z", "")]
        if v["SiteId"] == "121" else [],
        "HomeBlockNew.GetSiteById": SITES,
    })
    monkeypatch.setattr(bw, "Client", lambda base: fake)
    lines, code = bw.collect(tmp_path)
    assert code == 0, lines
    for station in ("EH-060", "EH-050", "IB-079", "EH-080"):
        with (tmp_path / "beach_water" / "samples" / f"{station}.csv").open() as fh:
            assert [r["result"] for r in csv.DictReader(fh)] == ["420"]       # IB-050's row is not filed here
    assert any("rows from other stations: ['IB-050']" in line for line in lines)
    assert [c[2] for c in fake.calls if c[0] == "SamplePostingReportBlock.GetSites"] == [0, 1000]
    with (tmp_path / "beach_water" / "events.csv").open() as fh:
        assert len(list(csv.DictReader(fh))) == 29
    state = json.loads((tmp_path / "beach_water" / "state.json").read_text())
    assert state["current"] == {"EH-050": {"priority": "", "status": "Open", "event": None},
                                "EH-060": {"priority": "", "status": "Open", "event": None},
                                "EH-080": {"priority": "", "status": "Open", "event": None},
                                "IB-079": {"priority": "2", "status": "Advisory", "event": {
                                    "type": "Advisory", "issued_utc": "2026-10-30T22:42:00Z", "lifted_utc": None}}}
    assert state["last_ok_utc"] == state["last_fetch_utc"] == state["positions_utc"]
    assert state["positions"] == POSITIONS
    # Read, and the county says nothing of it: not for rain.
    assert state["rain"] is None and state["notices_utc"] == state["last_ok_utc"]
    assert state["notices"] == {"EH-060": [], "EH-050": [], "EH-080": [], "IB-079": [
        {"event_type": "Advisory", "issued_utc": "2026-10-30T22:42:00Z", "kind": "", "rain_date": "",
         "lift_expected": ""}]}


def test_a_refusal_keeps_the_archive_and_says_so(tmp_path, monkeypatch):
    class Refusing(_Fake):
        def aggregate(self, service, variables, max_records=1000, start=0):
            raise bw.Refused(f"{service}: No role validation found")

    monkeypatch.setattr(bw, "Client", lambda base: Refusing({}))
    lines, code = bw.collect(tmp_path)
    assert code == 1 and "No role validation found" in lines[-1]
    state = json.loads((tmp_path / "beach_water" / "state.json").read_text())
    assert "last_ok_utc" not in state and "No role validation found" in state["last_error"]


NOW = datetime(2026, 10, 31, 18, 0, tzinfo=timezone.utc)


def test_the_status_is_the_countys_events_in_force_not_the_legends_id():
    """Owner's report, 2026-10-31: South showed Open under the Advisory
    issued 30 Oct 22:42Z, because the map's PriorityMax 2 was read as the
    legend's id 2, Open."""
    ev = [bw.event_row(_event("IB-079", "Advisory", "2026-10-30T22:42:00Z", distance="300ft")),
          bw.event_row(_event("IB-079", "Closure", "2026-10-15T22:46:00Z", "2026-10-27T23:49:00Z"))]
    held = bw.in_force(ev, "IB-079", NOW)
    assert [e["event_type"] for e in held] == ["Advisory"]
    assert bw.status_of(held, 2) == ("Advisory", None)
    assert bw.status_of([], None) == ("Open", None)


def test_an_advisory_posted_with_its_end_is_in_force_until_it_and_not_after():
    rain = bw.event_row(_event("EH-050", "Advisory", "2026-10-23T18:00:00Z", "2026-10-26T18:00:00Z"))
    assert bw.in_force([rain], "EH-050", datetime(2026, 10, 25, tzinfo=timezone.utc)) == [rain]
    assert bw.in_force([rain], "EH-050", datetime(2026, 10, 26, 18, tzinfo=timezone.utc)) == []
    assert bw.in_force([rain], "EH-050", datetime(2026, 10, 23, 17, tzinfo=timezone.utc)) == []


def test_the_worst_in_force_wins_and_a_disagreeing_map_is_said():
    adv = bw.event_row(_event("IB-079", "Advisory", "2026-10-30T22:42:00Z"))
    shut = bw.event_row(_event("IB-079", "Closure", "2026-10-31T01:00:00Z"))
    assert bw.status_of([adv, shut], 4) == ("Closed", None)
    label, note = bw.status_of([adv], 4)                  # the map ahead of the report: the worse
    assert label == "Closed" and "posting report's Advisory" in note
    label, note = bw.status_of([], 3)                     # never seen: said, not guessed
    assert label == "Open" and "not yet seen" in note
    label, note = bw.status_of([adv], None)
    assert label == "Advisory" and "nothing in force" in note


def test_an_advisory_listed_lifted_and_open_stands_on_its_open_copy():
    """North's of 23 Dec 2026, as the report listed it; and a rain
    advisory's copies, the latest end in force the one said."""
    at = datetime(2026, 12, 24, 2, 45, tzinfo=timezone.utc)
    ev = [bw.event_row(_event("EH-060", "Advisory", "2026-12-23T18:41:00Z")),
          bw.event_row(_event("EH-060", "Advisory", "2026-12-23T18:41:00Z", "2026-12-23T21:08:55.06Z"))]
    for listed in (ev, ev[::-1]):
        held = bw.in_force(listed, "EH-060", at)
        assert bw.status_of(held, 2) == ("Advisory", None)
        assert bw.standing(held, "Advisory") == {"type": "Advisory", "issued_utc": "2026-12-23T18:41:00Z",
                                                 "lifted_utc": None}
    rain = [bw.event_row(_event("EH-060", "Advisory", "2026-12-23T18:00:00Z", f"2026-12-{d}T18:00:00Z"))
            for d in (26, 27, 23)]
    assert bw.standing(bw.in_force(rain, "EH-060", at), "Advisory")["lifted_utc"] == "2026-12-27T18:00:00Z"
    assert bw.standing([], "Open") is None
    assert bw.standing(held, "Closed") is None            # only the map says so: no posting to name


def test_the_county_says_an_advisory_is_for_rain_when_it_rained_and_when_it_expects_to_lift_it():
    text = bw.notice_text(RAIN)
    assert text.startswith("GENERAL RAIN ADVISORY IN EFFECT The Department") and "<" not in text
    assert bw.read_notice(text) == {"kind": "rain", "rain_date": "2027-01-01", "lift_expected": "2027-01-04T08:30"}
    dated = bw.read_notice("GENERAL RAIN ADVISORY. The anticipated lift date: January 4, 2027.")
    assert dated == {"kind": "rain", "rain_date": "", "lift_expected": "2027-01-04"}
    # Words not known here are left unread, never worked out.
    odd = bw.read_notice("GENERAL RAIN ADVISORY. The anticipated lift date: Smarch 40, 2027 ~ 8:30 AM")
    assert odd == {"kind": "rain", "rain_date": "", "lift_expected": ""}
    # A bacterial advisory or a closure has no text, and one naming rain in passing is not a rain advisory.
    for other in ("", "Bacteria levels exceed health standards. Avoid the water after rain."):
        assert bw.read_notice(other) == {"kind": "", "rain_date": "", "lift_expected": ""}


def test_a_notice_is_kept_once_and_a_reworded_one_is_a_new_row(tmp_path):
    fake = _Fake({"BlockMarkup.GetEventsList": [_notice("EH-050", "2027-01-01T15:37:49.75Z", RAIN),
                                                _notice("IB-050", "2027-01-01T15:37:49.75Z", RAIN),
                                                _notice("EH-050", "2026-12-31T18:00:00Z", "", type_id=2)]})
    got = bw.notices(fake, "7", "EH-050")
    assert [(n["station"], n["event_type"], n["issued_utc"], n["kind"]) for n in got] == [
        ("EH-050", "Advisory", "2027-01-01T15:37:49Z", "rain"), ("EH-050", "Closure", "2026-12-31T18:00:00Z", "")]
    assert len(bw.store_notices(tmp_path, got, "2027-01-01T17:00:00Z")) == 2
    assert bw.store_notices(tmp_path, got, "2027-01-01T17:10:00Z") == []
    later = dict(got[0], text=got[0]["text"].replace("January 4", "January 5"))
    assert [r["text"] for r in bw.store_notices(tmp_path, [later], "2027-01-01T18:00:00Z")] == [later["text"]]
    # Listed twice with different words: unchanged while either is the one kept.
    for both in ([got[0], later], [later, got[0]]):
        assert bw.store_notices(tmp_path, both, "2027-01-01T18:10:00Z") == []
    with (tmp_path / "beach_water" / "notices.csv").open() as fh:
        kept = list(csv.DictReader(fh))
    assert [r["first_seen_utc"][11:16] for r in kept] == ["17:00", "17:00", "18:00"]


def test_a_rain_advisory_runs_unbroken_through_its_postings():
    """December's, posted four times over six days, then New Year's, still
    on: each hand-over overlaps or leaves seconds between."""
    ev = (_wide("2026-12-01T15:00:00Z", "2026-12-01T18:53:44Z", "2026-12-02T16:46:52Z")
          + _wide("2026-12-02T16:46:13Z", "2026-12-02T16:51:57Z")
          + _wide("2026-12-02T16:51:41Z", "2026-12-04T15:08:59Z")
          + _wide("2026-12-04T15:08:21Z", "2026-12-07T15:00:00Z", distance="70")
          + _wide("2026-12-29T16:30:00Z", "2026-12-31T18:07:32Z", n=83) + _wide("2026-12-31T18:07:39Z", n=83))
    want = [{"since_utc": "2026-12-01T15:00:00Z", "posted_utc": "2026-12-04T15:08:21Z",
             "lifted_utc": "2026-12-07T15:00:00Z", "stations": "76"},
            {"since_utc": "2026-12-29T16:30:00Z", "posted_utc": "2026-12-31T18:07:39Z", "lifted_utc": "",
             "stations": "83"}]
    assert bw.rain_spells(ev) == bw.rain_spells(ev[::-1]) == want
    at = lambda d, h: datetime(2026, 12, d, h, tzinfo=timezone.utc)
    assert bw.rain_now(want, at(5, 0)) == want[0] and bw.rain_now(want, at(31, 20)) == want[1]
    assert bw.rain_now(want, at(10, 0)) is None and bw.rain_now([], at(10, 0)) is None


def test_only_a_county_wide_advisory_that_stood_is_one_for_rain():
    few = _wide("2026-10-15T22:46:00Z", "2026-10-20T22:46:00Z", n=5, distance="300 ft")
    trial = _wide("2026-09-01T22:09:52Z", "2026-09-01T22:10:49Z", distance="77 miles")       # a dry day
    shut = [dict(r, event_type="Closure") for r in _wide("2026-11-01T16:00:00Z", "2026-11-04T16:00:00Z")]
    assert bw.rain_spells(few + trial + shut) == []
    # One station's row left open does not hold the county's advisory on.
    rain = _wide("2026-10-23T18:00:00Z", "2026-10-26T18:00:00Z")
    rain[0] = dict(rain[0], lifted_utc="")
    assert [s["lifted_utc"] for s in bw.rain_spells(rain)] == ["2026-10-26T18:00:00Z"]


def test_a_rain_advisory_is_kept_once_and_a_new_posting_or_its_lift_is_a_new_row(tmp_path):
    first = _wide("2026-12-29T16:30:00Z")
    again = _wide("2026-12-29T16:30:00Z", "2026-12-31T18:07:32Z") + _wide("2026-12-31T18:07:39Z")
    over = _wide("2026-12-29T16:30:00Z", "2026-12-31T18:07:32Z") + _wide("2026-12-31T18:07:39Z", "2027-01-04T16:30:00Z")
    for ev, added in ((first, 1), (first, 0), (again, 1), (over, 1), (over, 0)):
        assert bw.store_rain(tmp_path, bw.rain_spells(ev), "2027-01-01T17:00:00Z") == added
    with (tmp_path / "beach_water" / "rain.csv").open() as fh:
        kept = list(csv.DictReader(fh))
    assert {r["since_utc"] for r in kept} == {"2026-12-29T16:30:00Z"}
    assert [(r["posted_utc"][:10], r["lifted_utc"][:10]) for r in kept] == [
        ("2026-12-29", ""), ("2026-12-31", ""), ("2026-12-31", "2027-01-04")]


def _raining(monkeypatch, notice):
    """A collection under a county-wide advisory, each station's notice as
    `notice` gives it."""
    sites = {v["site"]: v["station"] for v in bw.stations(bw.registry()).values()}
    everywhere = [*sites.values(), *(f"S-{i:03d}" for i in range(70))]
    fake = _Fake({"SampleBlock.GetSamples": [], "BlockLegend.GetLegends": [],
                  "SamplePostingReportBlock.GetSites": [_event(st, "Advisory", "2026-12-29T16:30:00Z",
                                                               distance="70 miles") for st in everywhere],
                  "BlockMarkup.GetEvents": [{"PriorityMax": 2}], "HomeBlockNew.GetSiteById": SITES,
                  "BlockMarkup.GetEventsList": lambda v: notice(sites[v["SiteId"]])})
    monkeypatch.setattr(bw, "Client", lambda base: fake)
    return fake


def test_a_collection_keeps_what_the_county_says_and_the_two_signs_of_rain_are_checked(tmp_path, monkeypatch, capsys):
    _raining(monkeypatch, lambda st: [_notice(st, "2026-12-29T16:30:00Z", RAIN)])
    lines, code = bw.collect(tmp_path)
    state = json.loads((tmp_path / "beach_water" / "state.json").read_text())
    assert code == 0 and state["rain"] == {"since_utc": "2026-12-29T16:30:00Z", "posted_utc": "2026-12-29T16:30:00Z",
                                           "lifted_utc": "", "stations": "74"}
    assert state["notices"]["IB-079"] == [{"event_type": "Advisory", "issued_utc": "2026-12-29T16:30:00Z",
                                           "kind": "rain", "rain_date": "2027-01-01",
                                           "lift_expected": "2027-01-04T08:30"}]
    assert "rain" not in capsys.readouterr().err
    # The page's payload reads `current`, which is as it was.
    assert set(state["current"]["IB-079"]) == {"priority", "status", "event"}
    _raining(monkeypatch, lambda st: [_notice(st, "2026-12-29T16:30:00Z", "" if st == "IB-079" else RAIN)])
    lines, code = bw.collect(tmp_path)
    assert code == 0 and [x for x in lines if "cross-check" in x] == [
        "  - **rain cross-check**: IB-079: its notice does not say rain, and the posting report has an advisory "
        "county-wide"]


def test_notices_not_read_cost_the_collection_nothing_and_the_last_ones_stand(tmp_path, monkeypatch):
    _raining(monkeypatch, lambda st: [_notice(st, "2026-12-29T16:30:00Z", RAIN)])
    assert bw.collect(tmp_path)[1] == 0
    path = tmp_path / "beach_water" / "state.json"
    before = {**json.loads(path.read_text()), "notices_utc": "2027-01-01T00:00:00Z"}
    bw.write_state(tmp_path, before)

    def refused(station):
        raise bw.Refused("BlockMarkup.GetEventsList: not in the site's scripts (renamed or removed?)")

    _raining(monkeypatch, refused)
    lines, code = bw.collect(tmp_path)
    state = json.loads(path.read_text())
    assert code == 0 and any("notices not read" in line for line in lines)
    assert state["notices"] == before["notices"] and state["notices_utc"] == "2027-01-01T00:00:00Z"
    assert "last_error" not in state and state["rain"] == before["rain"]

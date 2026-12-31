"""NWS's coast and ocean alerts: the archive (collector.nwsalerts) and which
are in force (forecast.alerts). api.weather.gov is denied from a session, so
these are built on the API's documented shape, never a live response."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import urllib.error
import urllib.parse
from datetime import datetime, timezone
from pathlib import Path

import pytest

from collector import nwsalerts
from forecast import alerts

ROOT = Path(__file__).resolve().parent.parent
PAGE = (ROOT / "app" / "forecast.html").read_text(encoding="utf-8")
WORKFLOW = (ROOT / ".github" / "workflows" / "collect-beach-inputs.yml").read_text(encoding="utf-8")


def _t(stamp: str) -> datetime:
    return datetime.fromisoformat(stamp.replace("Z", "+00:00")).astimezone(timezone.utc)


def props(n: int, event: str = "Coastal Flood Warning", *, sent: str = "2026-10-24T03:12:00-07:00",
          onset: str | None = "2026-10-24T03:12:00-07:00", ends: str | None = "2026-10-25T14:00:00-07:00",
          expires: str = "2026-10-24T15:00:00-07:00", ugc=("CAZ043", "CAZ552"), vtec: str | None = "NEW",
          message: str = "Alert", status: str = "Actual", refs=()):
    return {
        "@id": f"https://api.weather.gov/alerts/urn:oid:2.49.0.1.840.0.abc{n}.001.1",
        "id": f"urn:oid:2.49.0.1.840.0.abc{n}.001.1",
        "areaDesc": "San Diego County Coastal Areas",
        "geocode": {"SAME": ["006073"], "UGC": list(ugc)},
        "references": [{"@id": f"https://api.weather.gov/alerts/{r}", "identifier": r,
                        "sender": "w-nws.webmaster@noaa.gov", "sent": "2026-10-24T03:12:00-07:00"} for r in refs],
        "sent": sent, "effective": sent, "onset": onset, "expires": expires, "ends": ends,
        "status": status, "messageType": message, "category": "Met", "severity": "Moderate",
        "certainty": "Likely", "urgency": "Expected", "event": event,
        "sender": "w-nws.webmaster@noaa.gov", "senderName": "NWS San Diego CA",
        "headline": f"{event} issued October 24 at 3:12AM PDT until October 25 at 2:00PM PDT by NWS San Diego CA",
        "description": "* WHAT...Flooding caused by high tides.", "instruction": None,
        "parameters": {"NWSheadline": [f"{event.upper()} REMAINS IN EFFECT UNTIL 2 PM PDT SUNDAY"],
                       "VTEC": [f"/O.{vtec}.KSGX.{VTEC_CODE.get(event, 'ZZ.S')}.0003.261024T1012Z-261025T2100Z/"]
                                if vtec else []},
    }


#: Each event's VTEC phenomenon and significance, so two events in a test are
#: never one VTEC event.
VTEC_CODE = {"Coastal Flood Warning": "CF.W", "Coastal Flood Watch": "CF.A", "High Surf Advisory": "SU.Y",
             "Rip Current Statement": "RP.S", "Small Craft Advisory": "SC.Y"}


def feature(p: dict) -> dict:
    return {"id": p["@id"], "type": "Feature", "geometry": None, "properties": p}


def keep(tmp_path: Path, *ps: dict) -> Path:
    for p in ps:
        path = nwsalerts.path_for(tmp_path, p["id"], p["sent"])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(feature(p)), encoding="utf-8")
    return tmp_path


class TestTheArchive:
    def test_it_asks_for_the_coast_and_its_waters(self):
        assert nwsalerts.listing_url() == "https://api.weather.gov/alerts/active?zone=CAZ043,PZZ750"
        # And the last seven days, active or not.
        assert nwsalerts.recent_url() == "https://api.weather.gov/alerts?zone=CAZ043,PZZ750"

    def test_each_alert_is_kept_byte_for_byte_once(self, tmp_path):
        a, b = props(1), props(2, "Small Craft Advisory", ugc=("PZZ750",))
        raw = {f"https://api.weather.gov/alerts/{p['id']}": json.dumps(feature(p), indent=4).encode()
               for p in (a, b)}
        calls = []

        def fetch(url):
            calls.append(url)
            if url == nwsalerts.listing_url():
                return json.dumps({"features": [feature(a), feature(b)]}).encode()
            if url == nwsalerts.recent_url():
                return json.dumps({"features": [feature(a)]}).encode()
            return raw[url]

        assert nwsalerts.archive(tmp_path, fetch) == (2, 0, [])
        stored = nwsalerts.path_for(tmp_path, a["id"], a["sent"])
        assert stored == tmp_path / "alerts" / "2026" / "2.49.0.1.840.0.abc1.001.1.json"
        assert stored.read_bytes() == raw[f"https://api.weather.gov/alerts/{a['id']}"]
        # Seen again: never fetched or written twice.
        calls.clear()
        assert nwsalerts.archive(tmp_path, fetch) == (0, 2, [])
        assert calls == [nwsalerts.listing_url(), nwsalerts.recent_url()]

    def test_an_alert_gone_from_the_active_listing_is_kept_from_the_recent_one(self, tmp_path):
        """Owner's call, 2026-11-25: the upgrade that ended the 22 Nov Coastal
        Flood Watch was never archived, so the Watch read in force to its old
        end. The recent listing, followed page by page, keeps such an alert."""
        watch, upgrade, other = props(1, "Coastal Flood Watch"), props(2, "Coastal Flood Watch", vtec="UPG"), props(3)
        docs = {f"https://api.weather.gov/alerts/{p['id']}": json.dumps(feature(p)).encode()
                for p in (watch, upgrade, other)}
        page2 = "https://api.weather.gov/alerts?zone=CAZ043,PZZ750&cursor=abc"

        def fetch(url):
            if url == nwsalerts.listing_url():
                return json.dumps({"features": [feature(watch)]}).encode()
            if url == nwsalerts.recent_url():
                return json.dumps({"features": [feature(watch), feature(upgrade)],
                                   "pagination": {"next": page2}}).encode()
            if url == page2:
                return json.dumps({"features": [feature(other)], "pagination": {"next": page2 + "x"}}).encode()
            if url == page2 + "x":
                return json.dumps({"features": []}).encode()
            return docs[url]

        assert nwsalerts.archive(tmp_path, fetch) == (3, 0, [])
        assert nwsalerts.path_for(tmp_path, upgrade["id"], upgrade["sent"]).exists()

    def test_a_failed_recent_listing_keeps_the_active_ones_and_fails(self, tmp_path):
        a = props(1)

        def fetch(url):
            if url == nwsalerts.listing_url():
                return json.dumps({"features": [feature(a)]}).encode()
            if url == nwsalerts.recent_url():
                raise urllib.error.URLError("HTTP Error 500")
            return json.dumps(feature(a)).encode()

        written, known, failed = nwsalerts.archive(tmp_path, fetch)
        assert (written, known) == (1, 0) and failed and "recent listing" in failed[0]

    def test_it_follows_only_nws_own_pages(self):
        def fetch(url):
            return json.dumps({"features": [feature(props(1))],
                               "pagination": {"next": "https://example.com/alerts?zone=x"}}).encode()

        got, failed = nwsalerts.recent(fetch)
        assert len(got) == 1 and "not NWS's" in failed[0]

    def test_a_document_for_another_alert_is_refused(self, tmp_path):
        a = props(1)

        def fetch(url):
            if url in (nwsalerts.listing_url(), nwsalerts.recent_url()):
                return json.dumps({"features": [feature(a)]}).encode()
            return json.dumps(feature(props(9))).encode()

        written, known, failed = nwsalerts.archive(tmp_path, fetch)
        assert (written, known) == (0, 0) and failed == [f"{a['id']}: the document says it is {props(9)['id']!r}"]
        assert not (tmp_path / "alerts").exists()

    def test_an_unusable_id_is_never_a_path(self):
        for bad in ("urn:oid:../x", "urn:oid:", "../../etc"):
            with pytest.raises(ValueError):
                nwsalerts.oid(bad)

    def test_a_denial_exits_two(self, monkeypatch, tmp_path):
        def denied(data_dir, fetch=None):
            raise urllib.error.URLError("Tunnel connection failed: 403 Forbidden")

        monkeypatch.setattr(nwsalerts, "archive", denied)
        assert nwsalerts.main(["--data-dir", str(tmp_path)]) == 2

    def test_the_collection_runs_it_and_commits_the_archive(self):
        assert "python -m collector.nwsalerts" in WORKFLOW
        assert "python -m forecast.alerts" in WORKFLOW
        assert "git add data/alerts" in WORKFLOW
        # Its one writer.
        others = [f.name for f in (ROOT / ".github" / "workflows").glob("*.yml")
                  if f.name != "collect-beach-inputs.yml" and "collector.nwsalerts" in f.read_text()]
        assert others == []


class TestWhatIsShown:
    def test_coast_and_ocean_only(self):
        assert alerts.relevant(props(1))
        assert alerts.relevant(props(2, "Rip Current Statement"))
        # Every alert for the coastal waters, whatever its event.
        assert alerts.relevant(props(3, "Dense Fog Advisory", ugc=("PZZ750",)))
        # Never heat, fire weather or wind on land.
        for event in ("Heat Advisory", "Red Flag Warning", "Wind Advisory", "Dense Fog Advisory"):
            assert not alerts.relevant(props(4, event))
        # Never a test or an exercise.
        assert not alerts.relevant(props(5, status="Test"))

    def test_in_force_from_onset_to_ends_and_never_before_sent(self, tmp_path):
        later = props(1, onset="2026-10-25T06:00:00-07:00")
        segs = alerts.segments(alerts.load(keep(tmp_path, later)))
        assert segs[0]["start_utc"] == "2026-10-25T13:00:00Z"
        assert segs[0]["stop_utc"] == segs[0]["ends_utc"] == "2026-10-25T21:00:00Z"
        assert alerts.in_force(segs, _t("2026-10-25T12:59:00Z")) == []
        assert [s["event"] for s in alerts.in_force(segs, _t("2026-10-25T13:00:00Z"))] == ["Coastal Flood Warning"]
        assert alerts.in_force(segs, _t("2026-10-25T21:00:00Z")) == []

    def test_without_ends_it_runs_to_expires_and_says_no_end(self, tmp_path):
        segs = alerts.segments(alerts.load(keep(tmp_path, props(1, ends=None))))
        assert segs[0]["ends_utc"] is None and segs[0]["stop_utc"] == "2026-10-24T22:00:00Z"

    def test_an_update_replaces_it_from_when_it_was_sent(self, tmp_path):
        first = props(1)
        update = props(2, sent="2026-10-24T09:00:00-07:00", ends="2026-10-25T18:00:00-07:00", vtec="EXT",
                       message="Update", refs=(first["id"],))
        segs = alerts.segments(alerts.load(keep(tmp_path, first, update)))
        assert [(s["start_utc"], s["stop_utc"]) for s in segs] == [
            ("2026-10-24T10:12:00Z", "2026-10-24T16:00:00Z"),
            ("2026-10-24T16:00:00Z", "2026-10-26T01:00:00Z")]
        # A past moment reads the version in force then.
        assert alerts.in_force(segs, _t("2026-10-24T12:00:00Z"))[0]["id"] == first["id"]
        assert alerts.in_force(segs, _t("2026-10-24T17:00:00Z"))[0]["id"] == update["id"]

    def test_in_force_longest_first_through_every_reissue_then_ending_first(self, tmp_path):
        """Owner's call, 2026-12-19: NWS's 12:23Z reissue that day sent the
        High Surf Advisory (in force since 05:00Z on 18 Dec, four versions)
        and the Coastal Flood Advisory (since 12:00Z) again, ends unchanged;
        each version starts when it is sent, so both started at 12:23Z and
        the alphabet put the flood advisory on top. "It should stay on top
        until it expires": in force longest first, through every reissue
        (`since_utc`), then the one ending first."""
        surf = props(1, "High Surf Advisory", sent="2026-12-17T10:29:00-08:00",
                     onset="2026-12-17T21:00:00-08:00", ends="2026-12-20T09:00:00-08:00")
        flood = props(2, "Coastal Flood Advisory", sent="2026-12-18T19:35:00-08:00",
                      onset="2026-12-19T04:00:00-08:00", ends="2026-12-22T04:00:00-08:00")
        surf2 = props(3, "High Surf Advisory", sent="2026-12-19T04:23:00-08:00", onset="2026-12-17T21:00:00-08:00",
                      ends="2026-12-20T09:00:00-08:00", vtec="CON", message="Update", refs=(surf["id"],))
        flood2 = props(4, "Coastal Flood Advisory", sent="2026-12-19T04:23:00-08:00", onset="2026-12-19T04:00:00-08:00",
                       ends="2026-12-22T04:00:00-08:00", vtec="CON", message="Update", refs=(flood["id"],))
        segs = alerts.segments(alerts.load(keep(tmp_path, surf, flood, surf2, flood2)))
        assert {(s["event"], s["start_utc"], s["since_utc"]) for s in segs if s["id"] in (surf2["id"], flood2["id"])} == {
            ("High Surf Advisory", "2026-12-19T12:23:00Z", "2026-12-18T05:00:00Z"),
            ("Coastal Flood Advisory", "2026-12-19T12:23:00Z", "2026-12-19T12:00:00Z")}
        for at in ("2026-12-19T12:18:00Z", "2026-12-19T12:28:00Z", "2026-12-20T16:59:00Z"):
            assert [a["event"] for a in alerts.briefing(tmp_path, _t(at))] == [
                "High Surf Advisory", "Coastal Flood Advisory"], at
        assert [a["event"] for a in alerts.briefing(tmp_path, _t("2026-12-20T17:00:00Z"))] == ["Coastal Flood Advisory"]
        # One that ends and is issued again later starts a new run.
        again = props(5, "High Surf Advisory", sent="2026-12-21T08:00:00-08:00", onset="2026-12-21T08:00:00-08:00",
                      ends="2026-12-23T08:00:00-08:00", vtec="NEW")
        segs = alerts.segments(alerts.load(keep(tmp_path, again)))
        assert next(s["since_utc"] for s in segs if s["id"] == again["id"]) == "2026-12-21T16:00:00Z"
        assert [a["event"] for a in alerts.briefing(tmp_path, _t("2026-12-21T17:00:00Z"))] == [
            "Coastal Flood Advisory", "High Surf Advisory"]
        # Started together: the one ending first on top.
        segs = [{"event": "B", "start_utc": "t1", "since_utc": "t1", "ends_utc": "t5", "stop_utc": "t5", "sent_utc": "t0"},
                {"event": "A", "start_utc": "t1", "since_utc": "t1", "ends_utc": "t9", "stop_utc": "t9", "sent_utc": "t0"}]
        assert [s["event"] for s in sorted(segs, key=lambda s: (s["since_utc"], s["ends_utc"], s["event"]))] == ["B", "A"]
        assert 'key=lambda s: (s.get("since_utc") or s["start_utc"], s["ends_utc"] or s["stop_utc"] or "~", s["event"])' in \
            Path(alerts.__file__).read_text(encoding="utf-8")

    def test_the_forecast_tab_orders_them_as_the_briefing_does(self):
        """Owner's call, 2026-12-19: the hour's alerts in force longest first
        (`since_utc`, the earliest of the hour's versions'), then ending
        first; an older alerts.json with no `since_utc` reads its start."""
        node = shutil.which("node")
        if node is None:
            pytest.skip("node is not available")
        fn = PAGE[PAGE.index("const alertSince = "):PAGE.index("\n// On a phone and the stack the hour's alerts fold")]
        rows = [
            {"event": "Coastal Flood Advisory", "start_utc": "2026-12-19T12:23:00Z", "since_utc": "2026-12-19T12:00:00Z",
             "stop_utc": "2026-12-22T12:00:00Z", "ends_utc": "2026-12-22T12:00:00Z"},
            {"event": "High Surf Advisory", "start_utc": "2026-12-19T12:23:00Z", "since_utc": "2026-12-18T05:00:00Z",
             "stop_utc": "2026-12-20T17:00:00Z", "ends_utc": "2026-12-20T17:00:00Z"},
            {"event": "Coastal Flood Watch", "start_utc": "2026-12-19T15:00:00Z",
             "stop_utc": "2026-12-23T23:00:00Z", "ends_utc": "2026-12-23T23:00:00Z"},
            {"event": "Rip Current Statement", "start_utc": "2026-12-19T15:00:00Z",
             "stop_utc": "2026-12-20T03:00:00Z", "ends_utc": "2026-12-20T03:00:00Z"}]
        script = (f"let ALERTS = {{alerts: {json.dumps(rows)}}}; const DATA = {{hour_step_h: 3}};\n"
                  "const fcAlertsFolded = () => false, fcAlertTri = () => '', ALERT_TRI = '';\n"
                  "const alertRow = (a) => a.event + '|';\n" + fn
                  + "\nconsole.log(fcAlerts({valid_utc: '2026-12-19T15:00:00Z'}));")
        out = subprocess.run([node, "-e", script], capture_output=True, text=True, check=True)
        assert out.stdout.strip().split("|")[:-1] == [
            "High Surf Advisory", "Coastal Flood Advisory", "Rip Current Statement", "Coastal Flood Watch"]

    def test_a_cancel_ends_it_and_is_never_shown(self, tmp_path):
        first = props(1)
        for cancel in (props(2, sent="2026-10-24T09:00:00-07:00", vtec="CAN", message="Update", refs=(first["id"],)),
                       props(3, sent="2026-10-24T09:00:00-07:00", vtec=None, message="Cancel", refs=(first["id"],))):
            segs = alerts.segments(alerts.load(keep(tmp_path / cancel["id"][-8:], first, cancel)))
            assert [s["id"] for s in segs] == [first["id"]]
            assert segs[0]["stop_utc"] == "2026-10-24T16:00:00Z"

    def test_the_next_version_of_its_vtec_event_replaces_it_without_a_reference(self, tmp_path):
        """2026-11-25: NWS re-sent the 20 Nov Coastal Flood Watch as a fresh
        "Alert" naming no earlier version, then upgraded it with a Cancel
        naming only the newest; the first version ran on to its own end and
        the Watch read in force beside the Warning for 57 h. NWS's VTEC event
        chains the versions; a version for another zone, or another event,
        does not."""
        def watch(n, action, sent, message="Alert", refs=(), ugc=("CAZ043", "CAZ552")):
            got = props(n, "Coastal Flood Watch", sent=sent, onset="2026-10-24T10:56:00-07:00",
                        ends="2026-10-28T13:00:00-07:00", message=message, refs=refs, ugc=ugc)
            got["parameters"]["VTEC"] = [f"/O.{action}.KSGX.CF.A.0001.261026T1100Z-261028T2000Z/"]
            return got
        first = watch(1, "NEW", "2026-10-24T10:56:00-07:00")
        again = watch(2, "CON", "2026-10-24T21:51:00-07:00")
        upgrade = watch(3, "UPG", "2026-10-25T11:40:00-07:00", message="Cancel", refs=(again["id"],))
        segs = alerts.segments(alerts.load(keep(tmp_path, first, again, upgrade)))
        assert [(s["id"], s["stop_utc"]) for s in segs] == [
            (first["id"], "2026-10-25T04:51:00Z"), (again["id"], "2026-10-25T18:40:00Z")]
        # Neither runs to the Watch's own end.
        assert alerts.in_force(segs, _t("2026-10-27T12:00:00Z")) == []
        # A cancel for another zone alone, or another event's version, cuts nothing.
        other_zone = watch(4, "CAN", "2026-10-25T11:40:00-07:00", ugc=("CAZ552",))
        other_event = {**props(5, sent="2026-10-25T11:40:00-07:00")}
        segs = alerts.segments(alerts.load(keep(tmp_path / "b", first, other_zone, other_event)))
        assert [s["stop_utc"] for s in segs if s["id"] == first["id"]] == ["2026-10-28T20:00:00Z"]

    def test_a_cancel_naming_no_version_ends_its_event(self, tmp_path):
        """14 Nov 2026: NWS cancelled the Coastal Flood Advisory at 2:41 PM
        with an "Alert" (VTEC CAN) naming no earlier version; it read in
        force to 4 PM."""
        first = props(1, vtec="CON", message="Update")
        cancel = props(2, sent="2026-10-24T09:00:00-07:00", vtec="CAN")
        segs = alerts.segments(alerts.load(keep(tmp_path, first, cancel)))
        assert [(s["id"], s["stop_utc"]) for s in segs] == [(first["id"], "2026-10-24T16:00:00Z")]

    def test_one_line_an_event(self, tmp_path):
        land = props(1, "Hurricane Warning", ugc=("CAZ043",), ends="2026-10-25T12:00:00-07:00")
        sea = props(2, "Hurricane Warning", ugc=("PZZ750",))
        segs = alerts.segments(alerts.load(keep(tmp_path, land, sea)))
        got = alerts.in_force(segs, _t("2026-10-24T12:00:00Z"))
        assert [s["id"] for s in got] == [sea["id"]]

    def test_its_page_is_the_owners_link(self):
        url = alerts.url(props(1))
        q = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
        assert url.startswith("https://forecast.weather.gov/showsigwx.php?")
        assert q["warnzone"] == ["CAZ043"] and q["warncounty"] == ["CAC073"]
        assert q["product1"] == ["Coastal Flood Warning"] and q["local_place1"] == ["Coronado CA"]
        marine = urllib.parse.parse_qs(urllib.parse.urlsplit(
            alerts.url(props(2, "Small Craft Advisory", ugc=("PZZ750",)))).query)
        assert marine["warnzone"] == ["PZZ750"] and marine["warncounty"] == ["marine"]

    def test_the_briefing_reads_what_was_sent_by_its_build(self, tmp_path):
        keep(tmp_path, props(1), props(2, "High Surf Advisory", sent="2026-10-24T09:00:00-07:00",
                                       onset="2026-10-24T09:00:00-07:00"))
        got = alerts.briefing(tmp_path, _t("2026-10-24T12:00:00Z"))
        assert [a["event"] for a in got] == ["Coastal Flood Warning"]
        assert set(got[0]) == {"id", "event", "issued_utc", "change", "change_utc", "sent_utc", "url",
                               "start_utc", "ends_utc"}

    def test_the_briefing_also_says_one_issued_that_starts_later(self, tmp_path):
        """Owner's call, 2026-11-25: a High Surf Advisory issued at 1:51 AM
        for 1 PM read as missing at 9 AM. The Briefing lists one sent by its
        build that starts later, after those in force; an event in force
        keeps its one line; a version replaced or cancelled before its onset
        is never listed."""
        surf = props(2, "High Surf Advisory", onset="2026-10-24T13:00:00-07:00", ends="2026-10-26T04:00:00-07:00")
        flood_later = props(3, onset="2026-10-25T20:00:00-07:00", ends="2026-10-26T20:00:00-07:00")
        keep(tmp_path, props(1), surf, flood_later)
        got = alerts.briefing(tmp_path, _t("2026-10-24T16:00:00Z"))
        assert [(a["event"], a["start_utc"]) for a in got] == [
            ("Coastal Flood Warning", "2026-10-24T10:12:00Z"), ("High Surf Advisory", "2026-10-24T20:00:00Z")]
        assert [a["id"] for a in got] == [props(1)["id"], surf["id"]]
        # Once it starts it is simply in force.
        got = alerts.briefing(tmp_path, _t("2026-10-24T21:00:00Z"))
        assert [a["event"] for a in got] == ["Coastal Flood Warning", "High Surf Advisory"]
        # Cancelled before its onset: never listed.
        cancel = props(4, "High Surf Advisory", sent="2026-10-24T08:00:00-07:00", vtec="CAN", message="Update",
                       refs=(surf["id"],))
        keep(tmp_path, cancel)
        assert [a["event"] for a in alerts.briefing(tmp_path, _t("2026-10-24T16:00:00Z"))] == ["Coastal Flood Warning"]

    def test_the_forecast_hours_never_show_one_before_it_starts(self, tmp_path):
        surf = props(2, "High Surf Advisory", onset="2026-10-24T13:00:00-07:00")
        segs = alerts.segments(alerts.load(keep(tmp_path, surf)))
        assert alerts.in_force(segs, _t("2026-10-24T16:00:00Z")) == []
        assert segs[0]["start_utc"] == "2026-10-24T20:00:00Z"

    def test_the_page_file_reaches_48_h_back_as_of_its_build(self, tmp_path):
        old = props(1, sent="2026-10-20T03:00:00-07:00", onset="2026-10-20T03:00:00-07:00",
                    ends="2026-10-20T09:00:00-07:00", expires="2026-10-20T09:00:00-07:00")
        keep(tmp_path, old, props(2))
        got = alerts.build(tmp_path, _t("2026-10-24T12:00:00Z"))
        assert [a["id"] for a in got["alerts"]] == [props(2)["id"]]
        # Not yet sent at the build: not in its file.
        assert alerts.build(tmp_path, _t("2026-10-24T10:00:00Z"))["alerts"] == []


def surf(n: int, action: str, sent: str, ends: str | None, **kw) -> dict:
    return props(n, "High Surf Advisory", vtec=action, sent=sent, onset=sent, ends=ends, expires=sent, **kw)


class TestItsHistory:
    """Owner's report, 2026-12-30: the High Surf Advisory NWS extended on 30
    Dec read "issued December 30", as a new one, because NWS's own headline
    says "issued" on every version it sends."""

    FIRST, LATER, LAST = "2026-12-31T16:00:00-08:00", "2027-01-01T16:00:00-08:00", "2027-01-02T16:00:00-08:00"
    NEW = "2026-12-25T12:18:00-08:00"

    def history(self, *ps):
        """Each version's (issued, change, changed), in the order sent."""
        got = alerts.histories(sorted(ps, key=lambda p: _t(p["sent"])))
        return [tuple(h[k] for k in ("issued_utc", "change", "change_utc")) for h in got.values()]

    def test_a_resend_changes_nothing_and_an_extension_is_never_an_issue(self):
        new = "2026-12-25T20:18:00Z"
        assert self.history(
            surf(1, "NEW", self.NEW, self.FIRST),
            surf(2, "CON", "2026-12-26T01:35:00-08:00", self.FIRST),
            surf(3, "EXT", "2026-12-28T00:52:00-08:00", self.LATER),
            surf(4, "CON", "2026-12-29T23:57:00-08:00", self.LATER),
            surf(5, "EXT", "2026-12-30T13:11:00-08:00", self.LAST),
        ) == [(new, None, None), (new, None, None),
              (new, "extended", "2026-12-28T08:52:00Z"), (new, "extended", "2026-12-28T08:52:00Z"),
              (new, "extended", "2026-12-30T21:11:00Z")]

    def test_an_end_moved_earlier_is_shortened_and_no_end_is_the_latest(self):
        new = "2026-12-25T20:18:00Z"
        at = "2026-12-28T08:52:00Z"
        first = surf(1, "NEW", self.NEW, self.LATER)
        assert self.history(first, surf(2, "EXT", at, self.FIRST))[-1] == (new, "shortened", at)
        assert self.history(first, surf(2, "EXT", at, None))[-1] == (new, "extended", at)
        assert self.history(surf(1, "NEW", self.NEW, None), surf(2, "EXT", at, self.LATER))[-1] == (new, "shortened", at)
        # the same moment said another way is no change
        assert self.history(first, surf(2, "CON", at, "2027-01-02T00:00:00Z"))[-1] == (new, None, None)

    def test_what_the_archive_missed_is_left_out_never_guessed(self):
        # its first version not kept: no first issue
        assert self.history(surf(2, "CON", "2026-12-26T01:35:00-08:00", self.FIRST)) == [(None, None, None)]
        # the extension not kept: extended, and not said when
        assert self.history(surf(1, "NEW", self.NEW, self.FIRST),
                            surf(4, "CON", "2026-12-29T23:57:00-08:00", self.LATER))[-1] == (
            "2026-12-25T20:18:00Z", "extended", None)

    def test_an_event_ended_is_never_carried_on(self):
        """The office's event numbers start again each January: next year's
        advisory of the same number is not this one, extended."""
        old = surf(1, "NEW", "2026-01-03T12:00:00-08:00", "2026-01-05T12:00:00-08:00")
        assert self.history(old, surf(2, "NEW", self.NEW, self.FIRST))[-1] == ("2026-12-25T20:18:00Z", None, None)
        assert self.history(old, surf(2, "CON", self.NEW, self.FIRST))[-1] == (None, None, None)
        cancel = surf(3, "CAN", "2026-12-26T01:35:00-08:00", self.FIRST)
        got = self.history(surf(1, "NEW", self.NEW, self.FIRST), cancel,
                           surf(4, "CON", "2026-12-26T09:00:00-08:00", self.FIRST))
        assert got == [("2026-12-25T20:18:00Z", None, None), (None, None, None)]

    def test_an_event_that_reaches_the_coast_later_begins_there(self):
        joined = "2026-12-26T09:35:00Z"
        assert self.history(surf(2, "EXA", joined, self.FIRST)) == [(joined, None, None)]
        # already here, EXB is a moved end and no new issue
        assert self.history(surf(1, "NEW", self.NEW, self.FIRST), surf(2, "EXB", joined, self.LATER))[-1] == (
            "2026-12-25T20:18:00Z", "extended", joined)

    def test_without_vtec_only_an_alert_naming_none_before_it_is_an_issue(self):
        at, first = "2026-12-26T09:35:00Z", surf(1, None, self.NEW, self.FIRST)
        assert self.history(first) == [("2026-12-25T20:18:00Z", None, None)]
        assert self.history(first, surf(2, None, at, self.LATER, message="Update", refs=(first["id"],)))[-1] == (
            None, None, None)

    def test_both_tabs_files_carry_it_as_it_stood_at_each_version(self, tmp_path):
        keep(tmp_path, surf(1, "NEW", self.NEW, self.FIRST), surf(2, "EXT", "2026-12-30T13:11:00-08:00", self.LAST))
        got = alerts.briefing(tmp_path, _t("2026-12-31T03:08:00Z"))
        assert [(a["issued_utc"], a["change"], a["change_utc"]) for a in got] == [
            ("2026-12-25T20:18:00Z", "extended", "2026-12-30T21:11:00Z")]
        # a past Forecast hour reads the version in force then, not yet extended
        past, now = alerts.build(tmp_path, _t("2026-12-31T03:08:00Z"))["alerts"]
        assert (past["change"], now["change"]) == (None, "extended")
        assert "headline" not in past and "headline" not in got[0]

    @pytest.mark.parametrize("a, want", [
        ({"issued_utc": "2026-12-25T20:18:00Z", "change": "extended", "change_utc": "2026-12-30T21:11:00Z"},
         "Extended by NWS Dec 30, 1:11 PM. First issued Dec 25, 12:18 PM."),
        ({"issued_utc": "2026-12-25T20:18:00Z", "change": "shortened", "change_utc": "2026-12-30T21:11:00Z"},
         "Shortened by NWS Dec 30, 1:11 PM. First issued Dec 25, 12:18 PM."),
        ({"issued_utc": "2026-12-30T21:11:00Z", "change": None}, "Issued by NWS Dec 30, 1:11 PM."),
        ({"issued_utc": "2026-12-25T20:18:00Z", "change": "extended", "change_utc": None},
         "Extended by NWS. First issued Dec 25, 12:18 PM."),
        ({"issued_utc": None, "change": "extended", "change_utc": "2026-12-30T21:11:00Z"},
         "Extended by NWS Dec 30, 1:11 PM."),
        ({"issued_utc": None, "change": None, "sent_utc": "2026-12-30T21:11:00Z"}, "Updated by NWS Dec 30, 1:11 PM."),
        ({}, None),
    ])
    def test_the_line_never_repeats_the_alerts_name_or_its_end(self, a, want):
        """Owner's wording, 2026-12-30. The day is said on the day itself too
        (the clock here is that evening)."""
        from tests.test_coast_time import CODE, HOME, between, run

        a = {"id": "x", "event": "High Surf Advisory", "url": "u", "start_utc": "2026-12-30T21:11:00Z",
             "ends_utc": "2027-01-03T00:00:00Z", **a}
        code = CODE + "const ALERT_TRI = ''; const ALERT_OPEN = new Set();\n" + between(
            "const alertRow = ", "// The Briefing's: in force at its build")
        row = run(f"alertRow({json.dumps(a)}, '2026-12-31T03:08:00Z')", HOME, now="2026-12-31T03:08:00Z", code=code)
        assert row == f"High Surf Advisory until 4 PM Sat NWS{want or ''}"


class TestThePage:
    def test_it_fetches_its_own_file(self):
        assert 'const ALERTS_SOURCE = PARAM.get("alerts") || "../data/live/alerts.json";' in PAGE
        assert PAGE.count("fetch(fresh(ALERTS_SOURCE)") == 1

    def test_the_forecast_line_sits_above_the_swell_card(self):
        assert PAGE.index('id="fc-alerts"') < PAGE.index('<section id="fc-panel"')

    def test_a_phone_and_the_stack_fold_them_under_a_triangle_before_the_weekday(self):
        """Owner's request, 2026-11-23: on a phone and the stack the Forecast
        tab's alerts fold under a triangle on the hour's line, before the
        weekday; tapped, they slide out where they sat, as the Briefing does.
        The tablet and the console keep the lines."""
        seek = PAGE[PAGE.index('<nav class="seek" id="seek"'):PAGE.index("</nav>", PAGE.index('id="seek"'))]
        assert seek.index('id="fc-alert-toggle"') < seek.index('id="when-label"')
        assert 'aria-controls="fc-alerts"' in seek
        assert 'const fcAlertsFolded = () => LAYOUT === "phone" || LAYOUT === "stack";' in PAGE
        toggle = PAGE[PAGE.index("function toggleFcAlerts()"):]
        assert 'slideFolds([$("fc-alerts")], FC_ALERTS_OPEN, null, syncFcTray)' in toggle[:toggle.index("\n}\n")]
        assert "let FC_ALERTS_OPEN = false;" in PAGE

    def test_the_hour_triangle_and_the_lines_triangles_hand_over(self):
        """Owner's request, 2026-12-02: opening the fold, the hour line's
        triangle fades out moving down and its width eases to nothing while
        the lines' triangles fade in moving down from the hour line; closing,
        a tap on any line's triangle plays it back. The same 240 ms and
        easing as the fold, the weekday where it sits with no alert, a
        reversal consistent, reduced motion instant."""
        swap = PAGE[PAGE.index("function swapAlertTri(open)"):]
        swap = swap[:swap.index("\n}\n")]
        # the fold's own timing, never a number of its own
        assert "duration: FOLD_SLIDE.ms, easing: FOLD_SLIDE.ease" in swap
        # the hour's triangle leaves entirely: its width and the gap it left
        ends = PAGE[PAGE.index("function alertTriEnds("):PAGE.index("function swapAlertTri(open)")]
        assert "alertTriEnds(hourTri, lines)" in swap
        assert 'width: "0px"' in ends and 'marginLeft: "-4px"' in ends
        # a reversal reverses what moves; reduced motion swaps at once
        assert "run.anims.forEach((a) => a.reverse())" in swap
        assert "prefers-reduced-motion: reduce" in swap and 'typeof Element.prototype.animate !== "function"' in swap
        # focus goes to whichever triangle appears
        assert "to.focus(" in swap
        # `.alerting` goes when the collapse ends, returns before the expansion
        end = PAGE[PAGE.index("function endSeekAlert("):PAGE.index("function swapAlertTri(open)")]
        assert "setSeekAlert(true, run.open)" in end
        assert 'classList.toggle("alerting", folded && !open)' in PAGE
        assert 'classList.add("alerting")' in swap
        # the fold is swapped by the toggle, once, after it slides
        toggle = PAGE[PAGE.index("function toggleFcAlerts()"):]
        assert "swapAlertTri(FC_ALERTS_OPEN)" in toggle[:toggle.index("\n}\n")]
        # a redraw while open never brings the hour's triangle back
        draw = PAGE[PAGE.index("const alertsHere = fcAlerts(STEPS[CURSOR]);"):]
        draw = draw[:draw.index("alertFold.innerHTML = alertsHere")]
        assert "if (!SEEK_ALERT_RUN) setSeekAlert(folded, FC_ALERTS_OPEN);" in draw
        assert 'classList.toggle("alerting", folded && !open)' in PAGE
        assert 'hidden = !folded || open' in PAGE

    PULL = PAGE[PAGE.index("// THE SAME FOLD BY A FINGER"):PAGE.index("// A tapped alert shows its history")]

    def pull(self, name):
        return self.PULL[self.PULL.index(f"function {name}("):].split("\n}\n")[0]

    def test_a_swipe_opens_and_shuts_the_folded_alerts(self):
        """Owner's request, 2026-12-24: a swipe down from "anywhere between"
        the date text's foot and the top of "Week"; up shuts it (their
        answer). The panel hears it itself, so nothing lies over the native
        pickers and the arrows; the strip is the card's part alone, there only
        while an alert is folded, and never for a mouse."""
        wire = self.pull("wireFcPull")
        assert 'const zone = [head, $("fc-warnings"), $("fc-stale"), $("fc-pull")];\n  for (const el of zone) {' in wire
        assert 'if (panel && touch.clientY < $("seek").getBoundingClientRect().bottom - 6) return;' in wire
        assert PAGE.index('<section id="fc-panel">') < PAGE.index('id="fc-pull"') < PAGE.index('id="fc-conditions"')
        assert ".fc-pull{position:absolute;z-index:1;top:-18px;left:0;right:0;height:35.5px;" in PAGE
        assert "@media (hover:hover) and (pointer:fine){.fc-pull{display:none}}" in PAGE
        assert '  $("fc-pull").hidden = !folded;\n' in PAGE and "  wireFcPull();\n" in PAGE

    def test_the_swipe_leaves_every_other_touch_alone(self):
        """Settled on the first move, before the browser takes it: down on the
        shut fold, up on the open one; the rest scrolls the page or swipes to
        LIVE, and a tap keeps its own click."""
        wire = self.pull("wireFcPull")
        assert "|| !(moving() || (by > 0) !== FC_ALERTS_OPEN)) { P = null; return; }" in wire
        assert "Math.abs(by) < Math.abs(touch.clientX - P.x0)" in wire
        assert wire.index("P = null; return; }") < wire.index("e.preventDefault()") < wire.index("holdFcPull();")
        assert "if (!p.moved) return;" in wire and "|| pagerBusy()) return;" in wire
        assert "!fcAlertsFolded() || !fold.childElementCount" in wire

    def test_a_finger_on_the_panel_is_heard_wherever_the_browser_sends_it(self):
        """Owner's go-ahead, 2026-12-24. Chrome gives a touch on the panel's
        plain foot to a button of the card just under its edge, and the swipe
        scrolled the page. Judged by where the finger is; followed on that
        button for the one touch, so its scroll and its taps stay its own."""
        wire = self.pull("wireFcPull")
        late = wire[wire.index('document.addEventListener("touchstart"'):wire.index("  // The tab, by a finger or a mouse")]
        assert 'head.dataset.mode !== "fixed" || zone.some((part) => part.contains(el))) return;' in late
        assert "touch.clientY > at.bottom) return;" in late
        assert late.index("start(e, true);") < late.index("if (!P || P.el !== el) return;") < late.index("hear(el);")
        assert late.rstrip().endswith("}, {passive: true});")          # the page's own scroll never waits for it
        assert 'el.removeEventListener("touchmove", move);' in late

    def test_a_redraw_mid_swipe_leaves_nothing_off_its_place(self):
        """It lands before the hour is drawn: where it was going if let go,
        else where it was. The redraw can take the alert line from under the
        finger, whose lift is then never heard: the next swipe still starts."""
        draw = PAGE[PAGE.index("function drawForecast() {"):]
        assert draw.startswith("function drawForecast() {\n  endFcPull();\n")
        assert "if (P && P.moved && P.el.isConnected) return;" in self.pull("wireFcPull")
        # the fold's state turns only once it is let go
        assert "FC_ALERTS_OPEN = open;" in self.pull("runFcPull")
        assert "FC_ALERTS_OPEN =" not in self.pull("holdFcPull") + self.pull("endFcPull")
        assert "if (FC_PULL) { runFcPull(!FC_ALERTS_OPEN, 0); return; }" in PAGE

    def test_the_week_card_grows_the_briefings_tab_while_the_alerts_are_open(self):
        """Owner's request, 2026-12-24: "just like the Swell card on the Live
        tab when the briefing is opened". The Briefing's own tab, its drawing
        and all, on the Week card; there while the folded alerts show, so on a
        phone and the stack, never where they are plain lines."""
        tag = lambda ident: PAGE[PAGE.index(f'id="{ident}"'):].split("</button>")[0]
        mine, briefs = tag("fc-tray"), tag("brief-tray")
        assert '<button type="button" class="brief-tray fc-tray" id="fc-tray" aria-controls="fc-alerts"' in PAGE
        assert 'aria-label="Hide NWS alerts" hidden>' in mine
        assert mine[mine.index("<span"):] == briefs[briefs.index("<span"):]
        assert PAGE.index('<section id="fc-panel">') < PAGE.index('id="fc-tray"') < PAGE.index('id="fc-conditions"')
        # The Briefing's rule hides its own on the stack, whose alerts do fold.
        hides = PAGE.index(':root:is([data-layout="stack"],[data-layout="console"]) .brief-tray{display:none}')
        assert hides < PAGE.index(':root[data-layout="stack"] .fc-tray:not([hidden]){display:block}')
        sync = PAGE[PAGE.index("function syncFcTray() {"):].split("\n}\n")[0]
        assert "on = fcAlertsFolded() && !fold.hidden && fold.childElementCount > 0;" in sync
        assert '$("fc-tray").hidden = !on;' in sync and '$("fc-page").classList.toggle("tabbed", on);' in sync
        draw = PAGE[PAGE.index("function drawForecast() {"):].split("\n}\n")[0]
        assert draw.index("alertFold.innerHTML = alertsHere;") < draw.index("syncFcTray();")

    def test_the_tabs_room_is_the_folds_and_nothing_else_moves_for_it(self):
        """The Briefing's 8 px, in the fold's foot, so that whatever moves the
        fold's edge moves the card and its tab; the panel and the notes take it
        back. The tab stands 20 px over the card: 12 of them in the panel's
        foot, clear and not faded there."""
        assert ':root:is([data-layout="phone"],[data-layout="stack"]) #fc-alerts{padding-bottom:var(--brief-lift)}' in PAGE
        assert "#fc-page.tabbed .fc-head{padding-bottom:calc(18px - var(--brief-lift));" in PAGE
        assert ("background:linear-gradient(var(--paper) calc(100% - var(--fc-fade) - 1px),"
                "transparent calc(100% - var(--fc-fade) - 1px))}") in PAGE
        assert ("#fc-page.tabbed :is(#fc-warnings,#fc-stale)"
                "{transform:translateY(calc(-1 * var(--brief-lift)))}") in PAGE
        px = lambda name: int(re.search(name + r"(\d+)", PAGE).group(1))
        assert px("const TRAY_RISE_PX = ") - px("--brief-lift:") == px("--fc-fade:") == 12
        # Its target stops at the alerts' last line, whose link keeps its taps.
        assert ".fc-tray{top:-26px;height:35px}" in PAGE and 18 + px("--brief-lift:") == 26
        ends = PAGE[PAGE.index("function fcTrayEnds() {"):].split("\n}\n")[0]
        assert "{paddingBottom: \"18px\"}, {paddingBottom: `${18 - lift}px`}" in ends

    def test_the_tab_goes_with_the_fold_by_a_tap_and_by_a_finger(self):
        """On the fold's own slide, turned round with it; led by the finger
        with the rest, sinking over the last of the way as the Briefing's."""
        grow = PAGE[PAGE.index("function growFcTray(open) {"):].split("\n}\n")[0]
        assert "FC_TRAY_MOVES.forEach((a) => a.reverse());" in grow
        assert "{duration: FOLD_SLIDE.ms, easing: FOLD_SLIDE.ease, fill: \"both\"}" in grow
        hold = self.pull("holdFcPull")
        assert "way(ends, ends[1], Math.min(run, FC_TAB_SINK_PX))" in hold
        assert hold.index("endSeekAlert();") < hold.index("syncFcTray();") < hold.index("const run = tall() - least")
        end = self.pull("endFcPull")
        assert end.index("fold.hidden = !FC_ALERTS_OPEN;") < end.index("syncFcTray();")

    def test_the_tabs_touch_is_its_own(self):
        """As the Briefing's: any pointer, never the page's scroll nor the
        swipe to LIVE; a tap shuts the fold once, a move sideways is no tap,
        and the keyboard's click works."""
        wire = self.pull("wireFcPull")
        assert "ours: e.target === tab" in wire
        assert "if (el === tab) return;" in wire          # not heard twice through the panel
        assert "Math.hypot(P.el === tab ? touch.clientX - P.x0 : 0, by) < TRAY_TAP_PX" in wire
        assert 'if (p.el === tab && !p.moved && e.type !== "touchcancel") {' in wire
        assert 'tab.addEventListener("click", () => { if (performance.now() - used >= 500) toggleFcAlerts(); });' in wire
        own = wire[wire.index("  // The tab, by a finger or a mouse"):]
        assert "tab.setPointerCapture(e.pointerId);" in own
        assert 'for (const type of ["touchmove", "touchend"])' in own and "{passive: false}" in own
        # The pager leaves it alone by the class it shares.
        assert '.brief-tray, .tray-toggle")' in PAGE

    def test_what_counts_as_opening_the_small_fold(self):
        """A flick decides, else the half it is in: the trays' third of the way
        is 13 px of this one."""
        node = shutil.which("node")
        if node is None:
            pytest.skip("node is not available")
        line = self.PULL[self.PULL.index("const fcPullOpens"):].split("\n")[0]
        out = subprocess.run([node, "-e", line + """
          console.log(JSON.stringify([fcPullOpens(12, 40.5, .5, 12), fcPullOpens(25, 40.5, 0, 25),
            fcPullOpens(14, 40.5, 0, 14), fcPullOpens(7, 40.5, .9, 7), fcPullOpens(30, 40.5, -.4, 30),
            fcPullOpens(28, 40.5, -.5, -12), fcPullOpens(15, 40.5, 0, -25), fcPullOpens(27, 40.5, 0, -13)]));
        """], capture_output=True, text=True, check=True).stdout
        assert json.loads(out) == [True, True, False, False, False, False, False, True]

    def test_a_lines_triangle_is_the_fold_s_close_button_in_the_folded_layout_only(self):
        """The line's triangle is a real button (aria-controls, aria-expanded,
        a label) while the alerts fold; a tap on it shuts the fold and leaves
        the line's history as it is. The Briefing, the tablet and the console
        keep the plain mark: `alertRow` takes the mark as an argument."""
        assert "const alertRow = (a, fromIso, tri = ALERT_TRI) =>" in PAGE
        button = PAGE[PAGE.index("const fcAlertTri = () =>"):]
        button = button[:button.index("\n// The hour's triangle")]
        for part in ('type="button"', 'aria-controls="fc-alerts"', 'aria-expanded="${FC_ALERTS_OPEN}"',
                     'aria-label="Hide NWS alerts"'):
            assert part in button
        assert "const tri = fcAlertsFolded() ? fcAlertTri() : ALERT_TRI;" in PAGE
        # only #fc-alerts passes its button; the Briefing passes the plain
        # triangle, or the clock for one issued for later
        assert PAGE.count("alertRow(a, step.valid_utc, tri)") == 1
        assert "alertRow(a, step.valid_utc)" not in PAGE
        # a tap on it is its own click, never the history's
        handler = PAGE[PAGE.index("function toggleAlert(e)"):]
        handler = handler[:handler.index("\n}\n")]
        assert handler.index('.closest(".alert-fold-tri")') < handler.index('closest("[data-alert]")')
        # the fold's clip lets the triangles past its top edge while it moves
        assert "#fc-alerts.fold-moving{overflow:visible;clip-path:inset(-200px -13px var(--brief-lift) -13px)}" in PAGE

    def test_the_briefing_line_hands_its_triangle_to_the_alert_lines(self):
        """Owner's request, 2026-12-02: LIVE's Briefing does what the Forecast
        tab's hour line does, but the whole line still opens and shuts the
        fold. While an alert is in force and the fold is shut, NWS's triangle
        stands before "Briefing" on a phone and a tablet (never on the wide
        layouts, always open); it is a mark, not a control. Opening, it fades
        out moving down and its width eases away, "Briefing" sliding left,
        while a copy of it fades in moving down onto each alert line (the
        fold clips anything above its first line's ink); shutting, reversed.
        The line is fitted once before it moves, never on each frame."""
        fold = PAGE[PAGE.index("function briefingFold(B)"):]
        fold = fold[:fold.index("\n// End of the briefing.")]
        assert "const tri = wide || !parts.alerts.some((a) => alertLive(a, nowMs)) ? \"\"" in fold
        assert '<span class="brief-tri" aria-hidden="true"${BRIEF_OPEN ? " hidden" : ""}>${ALERT_TRI}</span>' in fold
        assert fold.index("${tri}<span data-brief-line>") > 0
        # the line opens and shuts the fold, wherever it is tapped, as before
        assert ('const line = !WIDE() && e.target.closest("[data-brief-head], [data-brief-cont]")'
                ' && !e.target.closest("a");') in PAGE
        assert "if (line) setBriefOpen(!BRIEF_OPEN);" in PAGE
        opener = PAGE[PAGE.index("function showBrief(open)"):]
        opener = opener[:opener.index("\n}\n")]
        assert opener.index("fitBriefTri(open)") < opener.index("slideBrief(body, open)") < opener.index("swapBriefTri(open)")
        swap = PAGE[PAGE.index("function swapBriefTri(open)"):]
        swap = swap[:swap.index("\n}\n")]
        assert "duration: BRIEF_SLIDE.ms, easing: BRIEF_SLIDE.ease" in swap
        assert 'width: "0px", marginRight: "-6px"' in swap
        assert "run.anims.forEach((a) => a.reverse())" in swap
        assert "prefers-reduced-motion: reduce" in swap and 'typeof Element.prototype.animate !== "function"' in swap
        assert 'fly.className = "brief-tri-fly"' in swap and "document.body.appendChild(fly)" in swap
        # fitted once, never on a frame of the move; a redraw ends a move
        fit = PAGE[PAGE.index("function fitBriefLine()"):]
        assert "if (!el || !BRIEFING || BRIEF_TRI_RUN) return;" in fit[:fit.index("\n}\n")]
        draw = PAGE[PAGE.index("  endBriefTri();\n  const brief = briefingFold(BRIEFING);"):]
        assert draw.index("endBriefTri()") < draw.index('$("briefing").innerHTML = brief')
        # its left edge on the lines' triangles, "Briefing" on their words
        assert ".chart-head[data-brief-head] .brief-tri{flex:none;display:grid;place-items:center start;width:18px;" in PAGE
        assert ".brief-tri-fly{position:fixed;" in PAGE

    def test_only_an_alert_in_force_puts_the_triangle_on_the_briefing_line(self):
        """Owner's request, 2026-12-19, after the 17 Dec 10:38 AM build: all
        three alerts issued, none yet in force (the High Surf Advisory from
        9 PM Thu), and the line carried the triangle all the same. The
        triangle stands on the line only while an alert is in force by the
        reader's clock; one issued for later is seen only in the open
        Briefing, its line under a clock in the triangle's place and ink,
        white at night (C of four mocked; owner's pick, same day). "new
        alert" still says it was issued, and the Forecast tab is unchanged."""
        fold = PAGE[PAGE.index("function briefingFold(B)"):]
        fold = fold[:fold.index("\n// End of the briefing.")]
        assert "const nowMs = Date.now();\n  const parts = briefingParts(B, nowMs);" in fold
        assert "const tri = wide || !parts.alerts.some((a) => alertLive(a, nowMs)) ? \"\"" in fold
        assert "alertRow(a, B.built_utc, alertLive(a, nowMs) ? ALERT_TRI : ALERT_CLOCK)" in fold
        # the clock is never the triangle's class, so the line's triangle
        # hands over to the lines in force only
        clock = PAGE[PAGE.index("const ALERT_CLOCK = "):]
        clock = clock[:clock.index("</svg>';") + 8]
        assert 'class="alert-clock"' in clock and "alert-tri" not in clock
        assert '[...body.querySelectorAll(".brief-alerts .alert-tri")]' in PAGE
        # in the triangle's place, ink and 3 px
        assert ".alert-clock{display:block;width:16px;height:16px;margin-top:3px;color:var(--ink)}" in PAGE
        # the Briefing's alone: the definition and its one use
        assert PAGE.count("ALERT_CLOCK") == 2
        # in force from its start, by the reader's clock
        node = shutil.which("node")
        if node is None:
            pytest.skip("node is not available")
        live = PAGE[PAGE.index("const alertLive = "):]
        live = live[:live.index(";\n") + 2]
        at = "Date.parse('2026-12-19T12:00:00Z')"
        script = live + "\n".join(f"console.log(alertLive({a}, {at} + ({d})));" for a, d in (
            ("{start_utc: '2026-12-19T12:00:00Z'}", "-1"),
            ("{start_utc: '2026-12-19T12:00:00Z'}", "0"),
            ("{start_utc: '2026-12-19T12:00:00Z'}", "60000"),
            ("{}", "0")))
        out = subprocess.run([node, "-e", script], capture_output=True, text=True, check=True)
        assert out.stdout.split() == ["false", "true", "true", "true"]

    def test_every_triangle_sits_centred_on_its_capitals(self):
        """Owner's report, 2026-12-03, measured in painted pixels: the plain
        triangle sat 0.9 px high on its line (LIVE, the Forecast tablet and
        console), the folded Forecast's 1 px lower in its centring button
        and right; the hour's and the Briefing's line's 0.9 px low, a
        triangle's ink sitting low in its box. Now every one is within
        0.12 px of the capitals beside it, and the hand-over is measured
        triangle to triangle."""
        assert ".alert-tri{display:block;width:16px;height:16px;margin-top:3px;color:var(--ink)}" in PAGE
        # the button no longer centres the triangle: its 3 px is its 3 px
        assert ".alert .alert-fold-tri{position:relative;display:flex;align-items:flex-start;" in PAGE
        assert ".seek .seek-alert svg{position:relative;top:-1px}" in PAGE
        assert ".chart-head[data-brief-head] .brief-tri .alert-tri{margin-top:0;position:relative;top:-1px}" in PAGE
        ends = PAGE[PAGE.index("function alertTriEnds("):PAGE.index("function swapAlertTri(open)")]
        assert 'const at = mid(hourTri.querySelector("svg"));' in ends
        assert 'at - mid(b.querySelector("svg"))' in ends

    def test_nws_words_are_escaped(self):
        row = PAGE[PAGE.index("const alertRow = "):]
        row = row[:row.index("\n};\n")]
        assert "esc(a.event)" in row and "esc(a.url)" in row and "esc(a.id)" in row
        # nothing else of NWS's is printed: the history is the page's words
        assert "a.headline" not in PAGE

    def test_an_alert_is_never_wider_than_its_box_on_either_tab(self):
        """Owner's reports, 2026-11-02: Safari drew the line a few px wider
        than it measured it, its NWS tag past its box on both tabs, cut by the
        open Briefing's clip; a 6 px margin made it wrap there, a width cap
        did not. Both tabs carry the same margin, so they wrap alike."""
        assert ".alert-line{padding-right:6px}" in PAGE
        assert "max-width:100%}" not in PAGE[PAGE.index("/* Every alert line wraps"):PAGE.index(".alert-line{padding-right:6px}")]

    def test_published_with_the_page(self):
        from forecast import publish

        assert publish.REPO_ALERTS_PATH in PAGE
        assert publish.BUNDLE_ALERTS_PATH in publish.repoint(PAGE)

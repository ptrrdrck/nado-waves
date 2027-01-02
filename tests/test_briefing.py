"""The LIVE briefing: what it reads from the collection's files, and when a
build is an update. It updates only when its swell or tide words change
(owner's call, 2026-10-22); the conditions refresh without one."""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from forecast import briefing as bf

T0 = datetime(2026, 10, 9, 2, tzinfo=timezone.utc)
ISO = "%Y-%m-%dT%H:%M:%SZ"


def _at(stamp: str) -> datetime:
    return datetime.strptime(stamp, ISO).replace(tzinfo=timezone.utc)


def _built(stamp, swell=("3–4 ft (0.9–1.2 m) SSW at 13.3 s, holding.",),
           tides=("AM low 0.7 ft (0.21 m) at 3:15 AM",), water=19.4):
    return {"built_utc": stamp, "available": True, "conditions": {"water": {"c": water}},
            "update_words": list(swell) + list(tides), "text": {"swell": list(swell), "tides": list(tides)}}


def _knzy(tmp_path, rows):
    (tmp_path / "wind").mkdir(exist_ok=True)
    with (tmp_path / "wind" / "KNZY.csv").open("w") as fh:
        fh.write("observed_utc,first_seen_utc,wind_from_deg,wind_kt,gust_kt,variable,raw\n")
        for t, raw in rows:
            fh.write(f"{t},{t},0,0,,,{raw}\n")


# ------------------------------------------------------------------ updates

def test_a_first_build_is_an_update():
    page, update = bf.settle(None, _built("2026-10-22T14:16:00Z"))
    assert update and page["key"] == page["updated_utc"] == "2026-10-22T14:16:00Z"


def test_the_same_words_are_no_update_and_keep_the_updates_time():
    kept, _ = bf.settle(None, _built("2026-10-22T14:16:00Z"))
    page, update = bf.settle(kept, _built("2026-10-22T15:16:00Z", water=19.9))
    assert not update
    assert page["key"] == page["updated_utc"] == "2026-10-22T14:16:00Z"
    assert page["built_utc"] == "2026-10-22T15:16:00Z" and page["conditions"]["water"]["c"] == 19.9


def test_changed_swell_or_tide_words_are_an_update():
    kept, _ = bf.settle(None, _built("2026-10-22T14:16:00Z"))
    assert bf.settle(kept, _built("2026-10-22T15:16:00Z", swell=("3–4 ft (0.9–1.2 m) SSW at 14.3 s, holding.",)))[1]
    assert bf.settle(kept, _built("2026-10-22T15:16:00Z", tides=("AM low 0.8 ft (0.24 m) at 3:15 AM",)))[1]


def test_a_line_of_the_old_design_never_matches():
    old = {"key": "2026-10-22-midday", "issued_utc": "2026-10-22T19:06:00Z", "updated_utc": None}
    assert bf.settle(old, _built("2026-10-22T20:16:00Z"))[1]


def test_a_build_without_words_is_always_an_update():
    kept, _ = bf.settle(None, _built("2026-10-22T14:16:00Z"))
    assert bf.settle(kept, {**_built("2026-10-22T15:16:00Z"), "update_words": None})[1]


# ------------------------------------------------------------------ what changed

def _kinds(old, new):
    return [c["kind"] for c in bf.changes(old, new)]


def _sw(*lines, head="3–4 ft (0.9–1.2 m)."):
    return (head,) + lines


def test_an_update_keeps_what_it_changed_and_a_build_that_is_none_keeps_the_updates():
    """Owner's request, 2026-11-01: what changed is saved with each update,
    so the record can be filtered by kind."""
    kept, _ = bf.settle(None, _built("2026-10-22T14:16:00Z", swell=_sw("SW at 13.3 s, holding.")))
    assert kept["changes"] == kept["said"] == [{"kind": "first"}] and kept["announced"]
    page, keep = bf.settle(kept, _built("2026-10-22T15:16:00Z", swell=_sw("SW at 13.3 s, holding.",
                                                                          head="3–5 ft (0.9–1.5 m).")))
    assert keep and page["announced"] and page["key"] == "2026-10-22T15:16:00Z"
    assert page["changes"] == page["said"] == [{"kind": "surf.up", "from": [3, 4], "to": [3, 5]}]
    again, keep = bf.settle(page, _built("2026-10-22T16:16:00Z", swell=_sw("SW at 13.3 s, holding.",
                                                                           head="3–5 ft (0.9–1.5 m)."), water=20))
    assert not keep and again["said"] == page["said"] and again["key"] == page["key"]
    assert bf.settle(kept, {**_built("2026-10-22T15:16:00Z"), "update_words": None})[0]["said"] == [
        {"kind": "unknown"}]


def test_a_change_the_line_names_none_of_is_kept_but_is_no_update():
    """Owner's call, 2026-11-01: kept in the record, `announced` false, under
    the last announced update's key, time and words; the next comparison is
    against it."""
    line = "W 10–12 s, building offshore; due at Point Loma South around {}, and at the breaks 39–53 min later."
    first, _ = bf.settle(None, _built("2026-10-22T14:16:00Z", swell=_sw(line.format("1:33 PM"))))
    quiet, keep = bf.settle(first, _built("2026-10-22T15:16:00Z", swell=_sw(line.format("1:48 PM"))))
    assert keep and quiet["announced"] is False
    assert quiet["changes"] == [{"kind": "offshore.changed.due", "point": "W", "from": "due at Point Loma South "
                                 "around 1:33 PM, and at the breaks 39–53 min later.",
                                 "to": "due at Point Loma South around 1:48 PM, and at the breaks 39–53 min later."}]
    assert (quiet["key"], quiet["updated_utc"], quiet["said"]) == (first["key"], first["updated_utc"], first["said"])
    # The same words again are no line at all; a named change after it is.
    assert not bf.settle(quiet, _built("2026-10-22T16:16:00Z", swell=_sw(line.format("1:48 PM"))))[1]
    named, _ = bf.settle(quiet, _built("2026-10-22T16:16:00Z", swell=_sw(line.format("1:48 PM"),
                                                                         head="3–5 ft (0.9–1.5 m).")))
    assert named["announced"] and named["key"] == "2026-10-22T16:16:00Z" and named["said"][0]["kind"] == "surf.up"


def test_a_line_kept_before_changes_were_named_is_read_as_said_nothing():
    old = {**_built("2026-10-22T14:16:00Z"), "key": "2026-10-22T14:16:00Z", "updated_utc": "2026-10-22T14:16:00Z"}
    page, keep = bf.settle(old, _built("2026-10-22T15:16:00Z"))
    assert not keep and page["said"] is None


def test_the_surf_range_is_up_down_or_only_wider():
    old = _built("t", swell=_sw(head="3–4 ft (0.9–1.2 m)."))
    assert _kinds(old, _built("t", swell=_sw(head="3–5 ft (0.9–1.5 m)."))) == ["surf.up"]
    assert _kinds(old, _built("t", swell=_sw(head="2–4 ft (0.6–1.2 m)."))) == ["surf.down"]
    assert _kinds(old, _built("t", swell=_sw(head="2–5 ft (0.6–1.5 m)."))) == ["surf.range"]


def test_a_plus_is_half_a_foot_over_its_number():
    """Owner's call, 2026-12-19 (`feetRange`): the top to the nearest foot,
    "+" when that rounded it down. Read without the "+", "4–6+ ft" was no
    range at all, a `swell.dark` on every such update; 6 < 6+ < 7."""
    head = lambda r: _built("t", swell=_sw(head=f"{r}."))  # noqa: E731
    six, plus, seven = head("4–6 ft (1.2–1.8 m)"), head("4–6+ ft (1.2–1.8+ m)"), head("4–7 ft (1.2–2.1 m)")
    assert bf.changes(six, plus) == [{"kind": "surf.up", "from": [4, 6], "to": [4, 6], "to_plus": True}]
    assert _kinds(plus, seven) == ["surf.up"] and _kinds(plus, six) == _kinds(seven, plus) == ["surf.down"]
    assert _kinds(plus, plus) == []
    assert _kinds(head("3–6 ft (0.9–1.8 m)"), plus) == ["surf.up"]       # 05:58Z to 06:28Z, 19 Dec
    assert _kinds(head("3–7 ft (0.9–2.1 m)"), plus) == ["surf.range"]


def test_trains_pair_by_point_then_one_point_and_one_bin_else_dropped_and_new():
    old = _built("t", swell=_sw("SW at 13.3 s, holding.", "W at 9.1 s, holding."))
    got = bf.changes(old, _built("t", swell=_sw("SW at 14.3 s, building.", "WSW at 9.1 s, holding.")))
    assert {(c["kind"], c.get("point"), c.get("to_point"), c.get("to_period_s")) for c in got} == {
        ("swell.shifted", "SW", None, 14.3), ("swell.status", "SW", None, None),
        ("swell.shifted", "W", "WSW", None)}
    # Two points round, or more than one bin apart: one dropped, one new.
    got = _kinds(old, _built("t", swell=_sw("SW at 13.3 s, holding.", "SSW at 9.1 s, holding.")))
    assert got == ["swell.new", "swell.dropped"]
    got = _kinds(old, _built("t", swell=_sw("SW at 13.3 s, holding.", "WSW at 11.1 s, holding.")))
    assert got == ["swell.new", "swell.dropped"]


def test_a_trains_shift_and_its_status_carry_the_pair_they_came_from():
    """Owner's request, 2026-11-02: the page says them as one phrase."""
    old = _built("t", swell=_sw("SSW at 15.4 s, building.", "W at 9.1 s, fading."))
    got = bf.changes(old, _built("t", swell=_sw("SW at 15.4 s, holding.", "W at 9.1 s, holding.")))
    by = {(c["kind"], c["point"]): c.get("train") for c in got}
    assert by[("swell.shifted", "SSW")] == by[("swell.status", "SW")] == 0
    assert by[("swell.status", "W")] == 1


def test_an_offshore_line_is_new_changed_by_part_or_passed():
    line = "W {} s, {}offshore; due at Point Loma South around {}, and at the breaks 39–53 min later."
    old = _built("t", swell=_sw(line.format("10–12", "building ", "1:33 PM")))
    assert _kinds(_built("t", swell=_sw()), old) == ["offshore.new"]
    got = _kinds(old, _built("t", swell=_sw(line.format("12–14", "peaking ", "2:10 PM"))))
    assert got == ["offshore.changed.band", "offshore.changed.trend", "offshore.changed.due"]
    assert _kinds(old, _built("t", swell=_sw())) == ["offshore.passed"]
    assert "offshore.changed.due" not in bf.SHOWN
    assert {"offshore.passed", "offshore.changed.band", "offshore.changed.trend"} <= set(bf.SHOWN)


def test_the_same_trains_in_a_new_order_are_said_as_nothing():
    old = _built("t", swell=_sw("SW at 13.3 s, building.", "W at 8.3 s, holding."))
    assert _kinds(old, _built("t", swell=_sw("W at 8.3 s, holding.", "SW at 13.3 s, building."))) == ["swell.order"]


def test_a_wind_sea_let_go_or_driven_again_is_kept_and_never_announced():
    """1 Dec 2026, 18:38Z: "SW wind sea at 6.7 s" read "(no longer driven)"
    as 46086's wind sat on the wave-age line, and fell to `swell.other`."""
    driven, let_go = "SW wind sea at 6.7 s, building.", "SW wind sea (no longer driven) at 6.7 s, building."
    got = bf.changes(_built("t", swell=_sw(driven)), _built("t", swell=_sw(let_go)))
    assert got == [{"kind": "swell.driven", "point": "SW", "period_s": 6.7, "from": "driven", "to": "let go",
                    "train": 0}]
    assert not bf.announced(got) and "swell.driven" not in bf.SHOWN
    back = bf.changes(_built("t", swell=_sw(let_go)), _built("t", swell=_sw(driven)))
    assert [(c["from"], c["to"]) for c in back] == [("let go", "driven")]


def test_a_wind_sea_is_new_dropped_shifted_and_its_status_said_as_a_swells_are_tagged_sea():
    """Item 37 (owner's calls, 2026-12-02): `_TRAIN` read no wind-sea line,
    so one new, dropped or moved was never named (17 updates, 17 Nov to
    1 Dec). The same kinds as a swell's, each with its `sea`."""
    sw = "W at 13.3 s, holding."
    ws = "SW wind sea at 5.3 s, building."
    assert bf.changes(_built("t", swell=_sw(sw)), _built("t", swell=_sw(sw, ws))) == [
        {"kind": "swell.new", "point": "SW", "period_s": 5.3, "sea": "driven"}]
    assert bf.changes(_built("t", swell=_sw(sw, ws)), _built("t", swell=_sw(sw))) == [
        {"kind": "swell.dropped", "point": "SW", "period_s": 5.3, "sea": "driven"}]
    got = bf.changes(_built("t", swell=_sw(ws)), _built("t", swell=_sw("SW wind sea at 5.9 s, peaking.")))
    assert got == [{"kind": "swell.shifted", "point": "SW", "period_s": 5.3, "train": 0, "sea": "driven",
                    "to_period_s": 5.9},
                   {"kind": "swell.status", "point": "SW", "period_s": 5.9, "from": "building", "to": "peaking",
                    "train": 0, "sea": "driven"}]
    assert all(c["kind"] in bf.SHOWN for c in got)


def test_a_wind_sea_moves_one_of_46232s_own_bands_and_a_let_go_flip_with_it_is_kept_beside_the_shift():
    """1 Dec 2026, 06:30 PST: SW 5.3 s driven, then WSW 5.0 s let go. Above
    0.1 Hz 46232's bands are 0.01 Hz apart, and `SHIFT_HZ` (0.0051) admits
    no move there but the same period: it read one dropped, one new."""
    old = _built("t", swell=_sw("SW wind sea at 5.3 s, building."))
    new = _built("t", swell=_sw("WSW wind sea (no longer driven by the offshore wind) at 5.0 s, building."))
    assert bf.changes(old, new) == [
        {"kind": "swell.shifted", "point": "SW", "period_s": 5.3, "train": 0, "sea": "driven", "to_point": "WSW",
         "to_period_s": 5.0},
        {"kind": "swell.driven", "point": "WSW", "period_s": 5.0, "from": "driven", "to": "let go", "train": 0}]
    # Two bands apart is another sea; a swell keeps its own rule.
    assert _kinds(old, _built("t", swell=_sw("WSW wind sea at 4.8 s, building."))) == ["swell.new", "swell.dropped"]
    assert _kinds(_built("t", swell=_sw("SW at 9.1 s, building.")),
                  _built("t", swell=_sw("WSW at 8.3 s, building."))) == ["swell.new", "swell.dropped"]


def test_46232s_bands_are_its_archives():
    head = (bf.DEFAULT_DATA_DIR / "spectra" / "46232" / "r2.csv").open(encoding="utf-8").readline()
    assert tuple(float(x) for x in head.strip().split(",")[1:]) == bf.BANDS_46232_HZ


def test_a_swell_the_wind_takes_up_or_a_wind_sea_whose_tag_ends_is_one_train_on_its_point_and_period():
    """1 Dec 2026, 13:39 PST: SW 7.1 s and W 13.3 s became wind seas, and
    the line said "SW & W dropped"; at 14:18 the W one lost its tag, "new W"."""
    swells = _built("t", swell=_sw("SW at 7.1 s, peaking.", "W at 13.3 s, peaking."))
    seas = _built("t", swell=_sw("SW wind sea at 7.1 s, peaking.", "W wind sea at 13.3 s, peaking."))
    assert bf.changes(swells, seas) == [
        {"kind": "swell.sea", "point": "SW", "period_s": 7.1, "from": "swell", "to": "driven", "train": 0},
        {"kind": "swell.sea", "point": "W", "period_s": 13.3, "from": "swell", "to": "driven", "train": 1}]
    assert "swell.sea" in bf.SHOWN
    got = bf.changes(_built("t", swell=_sw("W wind sea (no longer driven) at 13.3 s, peaking.")),
                     _built("t", swell=_sw("W at 13.3 s, fading.")))
    assert [(c["kind"], c.get("from"), c.get("to")) for c in got] == [
        ("swell.status", "peaking", "fading"), ("swell.sea", "let go", "swell")]
    # Not on the same period: one dropped, one new.
    assert _kinds(_built("t", swell=_sw("SW at 9.1 s, peaking.")),
                  _built("t", swell=_sw("SW wind sea at 8.3 s, peaking."))) == ["swell.new", "swell.dropped"]


def test_a_let_go_wind_sea_in_the_pages_new_words_is_the_same_train_said_quietly():
    """2 Dec 2026: " (no longer driven)" became " (no longer driven by the
    offshore wind)" (owner's call). The record is never rewritten, so both
    are read, and the same trains in the new words are `swell.wording`, kept
    and not announced (it read `swell.other` on the newest kept line)."""
    was = "SSW wind sea (no longer driven) at 9.1 s, fading."
    now = "SSW wind sea (no longer driven by the offshore wind) at 9.1 s, fading."
    got = bf.changes(_built("t", swell=_sw(was)), _built("t", swell=_sw(now)))
    assert got == [{"kind": "swell.wording"}] and not bf.announced(got) and "swell.wording" not in bf.SHOWN
    driven = "SSW wind sea at 9.1 s, fading."
    assert _kinds(_built("t", swell=_sw(driven)), _built("t", swell=_sw(now))) == ["swell.driven"]


def test_the_tides_are_a_new_day_or_heights_alone():
    old = {**_built("t", tides=("AM low 0.7 ft (0.21 m) at 3:15 AM",)), "tide": {"day": "2026-10-22"}}
    new = {**_built("t", tides=("AM low 0.8 ft (0.24 m) at 3:15 AM",)), "tide": {"day": "2026-10-22"}}
    assert _kinds(old, new) == ["tide.heights"] and "tide.heights" in bf.SHOWN
    assert _kinds(old, {**new, "tide": {"day": "2026-10-23"}}) == ["tide.day"]
    assert _kinds(old, {**new, "text": {**new["text"], "tides": ["AM low 0.8 ft (0.24 m) at 3:21 AM"]}}) == [
        "tide.turns"]


def test_alerts_and_water_quality_are_read_off_the_build():
    def b(alerts=(), status="Open", fresh=True, sample="2026-10-28"):
        return {**_built("t"), "alerts": list(alerts),
                "text": {**_built("t")["text"], "alerts": [a["event"] + a["ends_utc"] for a in alerts],
                         "water_quality": [status, sample, str(fresh)]},
                "water_quality": {"fresh": fresh, "breaks": [{"id": "coronado_south", "status": status,
                                                               "sample": {"date": sample, "time": "08:00:00"}}]}}
    rip = {"event": "Rip Current Statement", "ends_utc": "2026-10-23T03:00:00Z"}
    assert _kinds(b(), b([rip])) == ["alert.new"]
    assert _kinds(b([rip]), b([{**rip, "ends_utc": "2026-10-23T09:00:00Z"}])) == ["alert.extended"]
    assert _kinds(b([rip]), b()) == ["alert.ended"]
    assert bf.changes(b(), b(status="Advisory")) == [
        {"kind": "water.status", "break": "coronado_south", "from": "Open", "to": "Advisory"}]
    assert _kinds(b(), b(fresh=False)) == ["water.status"]
    assert _kinds(b(), b(sample="2026-10-30")) == ["water.sample"]


def test_an_alert_issued_to_start_later_is_new_and_its_start_is_quiet():
    """2026-11-25: the Briefing lists an alert still to start, "High Surf
    Advisory from 1 PM Wed until 4 AM Fri". Issued, it is a new alert; when
    it starts, its words lose the "from" and it is kept, never announced."""
    surf = {"event": "High Surf Advisory", "start_utc": "2026-11-25T21:00:00Z", "ends_utc": "2026-11-27T12:00:00Z"}

    def b(at, alerts=(), words=()):
        return {**_built(at), "built_utc": at, "alerts": list(alerts),
                "text": {**_built(at)["text"], "alerts": list(words)}}
    pending = b("2026-11-25T16:50:00Z", [surf], ["High Surf Advisory from 1 PM Wed until 4 AM Fri"])
    assert _kinds(b("2026-11-25T16:40:00Z"), pending) == ["alert.new"]
    started = b("2026-11-25T21:05:00Z", [surf], ["High Surf Advisory until 4 AM Fri"])
    assert _kinds(pending, started) == ["alert.started"]
    assert "alert.started" not in bf.SHOWN and not bf.announced(bf.changes(pending, started))


def test_an_alert_whose_start_is_moved_ahead_is_kept_and_never_said():
    """2026-12-31, 06:58Z: NWS reissued a Coastal Flood Advisory in force
    since 06:00Z to start at 00:00Z the next day, "until 10 AM Sat" now "from 4
    PM Thu until 10 AM Sat". A reissue of one in force moves its start too, to
    when it was sent, and is no change; a moved end is still said."""
    flood = {"event": "Coastal Flood Advisory", "ends_utc": "2027-01-02T18:00:00Z"}

    def b(at, start, words, **more):
        return {**_built(at), "built_utc": at, "alerts": [{**flood, "start_utc": start, **more}],
                "text": {**_built(at)["text"], "alerts": [words]}}
    on = b("2026-12-31T06:18:00Z", "2026-12-31T06:00:00Z", "until 10 AM Sat")
    ahead = b("2026-12-31T06:58:00Z", "2027-01-01T00:00:00Z", "from 4 PM Thu until 10 AM Sat")
    assert bf.changes(on, ahead) == [{"kind": "alert.moved", "event": "Coastal Flood Advisory"}]
    assert "alert.moved" not in bf.SHOWN and not bf.announced(bf.changes(on, ahead))
    later = b("2026-12-31T08:00:00Z", "2027-01-01T02:00:00Z", "from 6 PM Thu until 10 AM Sat")
    assert _kinds(ahead, later) == ["alert.moved"]       # still to start, and put back again
    started = b("2027-01-01T02:05:00Z", "2027-01-01T02:00:00Z", "until 10 AM Sat")
    assert _kinds(later, started) == ["alert.started"]
    reissued = b("2026-12-31T06:58:00Z", "2026-12-31T06:50:00Z", "until 4 PM Sat", ends_utc="2027-01-03T00:00:00Z")
    assert _kinds(on, reissued) == ["alert.extended"]
    both = b("2026-12-31T06:58:00Z", "2027-01-01T00:00:00Z", "from 4 PM Thu until 4 PM Sat", ends_utc="2027-01-03T00:00:00Z")
    assert _kinds(on, both) == ["alert.extended", "alert.moved"]


def test_the_countys_lift_time_under_a_status_that_held_is_named_and_quiet():
    """2026-11-20: "Advisory until 5 PM Thu" at 00:38Z, plain "Advisory" at
    01:07Z as a new Advisory took over -- no status changed, no sample."""
    def b(at, lift=None, status="Advisory", fresh=True):
        return {**_built(at), "built_utc": at,
                "text": {**_built(at)["text"], "water_quality": [status, str(lift), str(fresh)]},
                "water_quality": {"fresh": fresh, "breaks": [{"id": "coronado_north", "status": status,
                                                               "event": {"type": "Advisory", "lifted_utc": lift}}]}}
    set_ = bf.changes(b("2026-11-20T00:28:00Z"), b("2026-11-20T00:38:00Z", "2026-11-20T01:00:00Z"))
    assert set_ == [{"kind": "water.lift", "break": "coronado_north", "from": None, "to": "2026-11-20T01:00:00Z"}]
    assert _kinds(b("2026-11-20T00:47:00Z", "2026-11-20T01:00:00Z"), b("2026-11-20T01:07:00Z")) == ["water.lift"]
    # a lift time already past is not said, so nothing about it changed
    assert _kinds(b("2026-11-20T02:00:00Z", "2026-11-20T01:00:00Z"), b("2026-11-20T02:10:00Z")) == ["water.other"]
    # a status change explains its own lift time
    assert _kinds(b("2026-11-20T00:00:00Z", status="Open"),
                  b("2026-11-20T01:00:00Z", "2026-11-21T01:00:00Z")) == ["water.status"]
    assert "water.lift" not in bf.SHOWN and not bf.announced(set_)


def test_the_shown_kinds_come_first_in_the_lines_order():
    old = {**_built("t", swell=_sw("SW at 13.3 s, holding."), tides=("a",)), "tide": {"day": "1"}}
    new = {**_built("t", swell=_sw("SW at 13.3 s, holding.", "W at 9.1 s, holding.", head="3–5 ft (0.9–1.5 m)."),
                    tides=("b",)), "tide": {"day": "2"}}
    assert _kinds(old, new) == ["surf.up", "swell.new", "tide.day"]
    assert bf.SHOWN.index("alert.new") < bf.SHOWN.index("water.status") < bf.SHOWN.index("surf.up")


def test_the_same_alerts_in_a_new_order_are_kept_and_never_said():
    """NWS's 12:23Z reissue on 19 Dec moved the High Surf Advisory under
    the Coastal Flood Advisory; the order kept since (owner's call, same
    day: in force longest first through every reissue) moves it back. The
    same lines in a new order are `alert.order`, kept, never said."""
    surf, flood = "High Surf Advisory until 9 AM Sun", "Coastal Flood Advisory until 4 AM Tue"
    old = {**_built("t"), "text": {"alerts": [surf, flood]}, "alerts": [{"event": "High Surf Advisory"},
                                                                         {"event": "Coastal Flood Advisory"}]}
    new = {**old, "text": {"alerts": [flood, surf]}, "alerts": old["alerts"][::-1]}
    assert bf.changes(old, new) == [{"kind": "alert.order"}]
    assert "alert.order" not in bf.SHOWN
    changed = {**new, "text": {"alerts": [flood, surf.replace("Sun", "Mon")]}}
    assert _kinds(old, changed) == ["alert.other"]       # not only the order


def test_every_kept_update_names_its_changes_and_none_is_unexplained_since_the_wording_settled():
    """Recomputed over the record (the record is never rewritten): from 25
    Oct, when the swell's wording reached its present shape, every update's
    words are explained by a kind."""
    lines = [json.loads(x) for p in sorted((bf.DEFAULT_DATA_DIR / bf.RECORD_DIR).glob("*.jsonl"))
             for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]
    lines = [x for x in lines if x.get("update_words") is not None]
    other = []
    for a, b in zip(lines, lines[1:]):
        if b["built_utc"] >= "2026-10-25T00:00:00Z":
            got = bf.changes(a, b)
            assert got and all(c["kind"] not in ("first", "unknown") for c in got)
            other += [b["built_utc"] for c in got if c["kind"].endswith(".other")]
    assert other == ["2026-10-31T18:26:00Z"]      # the water quality line's own rewording that day


def test_the_record_keeps_updates_only_and_the_page_gets_every_build(tmp_path):
    out = tmp_path / "live" / "briefing.json"
    built = tmp_path / "built.json"
    for stamp, water, period in (("2026-10-22T14:16:00Z", 19.4, "13.3"), ("2026-10-22T15:16:00Z", 19.9, "13.3"),
                                 ("2026-10-22T16:16:00Z", 20.1, "14.3")):
        swell = ("3–4 ft (0.9–1.2 m).", f"SSW at {period} s, holding.")
        built.write_text(json.dumps(_built(stamp, swell=swell, water=water)))
        assert bf.main(["--data-dir", str(tmp_path), "--record", str(built), "--out", str(out)]) == 0
        page = json.loads(out.read_text())
        assert page["built_utc"] == stamp and page["conditions"]["water"]["c"] == water
    lines = (tmp_path / "briefings" / "2026-10.jsonl").read_text().splitlines()
    assert [json.loads(x)["key"] for x in lines] == ["2026-10-22T14:16:00Z", "2026-10-22T16:16:00Z"]
    assert page["updated_utc"] == "2026-10-22T16:16:00Z"


def test_the_record_files_by_the_pacific_month(tmp_path):
    bf.append(tmp_path, bf.settle(None, _built("2026-11-01T02:00:00Z"))[0])     # 31 Oct, 7 PM Pacific
    assert (tmp_path / "briefings" / "2026-10.jsonl").exists()


def test_the_newest_kept_line_is_read_across_both_designs(tmp_path):
    (tmp_path / "briefings").mkdir()
    (tmp_path / "briefings" / "2026-10.jsonl").write_text(
        json.dumps({"key": "2026-10-22-midday", "issued_utc": "2026-10-22T19:06:00Z"}) + "\n"
        + json.dumps(bf.settle(None, _built("2026-10-22T20:16:00Z"))[0]) + "\n")
    assert bf.newest(tmp_path)["key"] == "2026-10-22T20:16:00Z"


def test_no_observed_reading_is_said_as_such(tmp_path):
    got = bf.build(data_dir=tmp_path, at=_at("2026-10-22T14:16:00Z"))
    assert got["available"] is False and got["why"] == "no observed reading was built this collection"


# ------------------------------------------------------------------ swell

def test_the_swell_is_each_breaks_card_number_and_the_trains_pooled_over_the_breaks(tmp_path):
    now = {"observed_utc": "2026-10-22T14:00:00Z", "stale": False, "breaks": [
        {"id": "coronado_north", "hs_nearshore_m": 1.31, "peak_period_s": 16.7, "peak_direction_deg": 215,
         "trains": [{"period_s": 16.7, "from_deg": 215, "hs_m": 1.2, "near_from_deg": 192, "lobes": [], "buoy_train": 0}]},
        {"id": "coronado_center", "hs_nearshore_m": 1.00, "peak_period_s": 16.7, "peak_direction_deg": 231,
         "trains": [{"period_s": 16.7, "from_deg": 231, "hs_m": 0.9, "near_from_deg": 206, "lobes": [], "buoy_train": 0}]},
        {"id": "coronado_south", "hs_nearshore_m": 0.74, "peak_period_s": 13.3, "peak_direction_deg": 266,
         "trains": [{"period_s": 13.3, "from_deg": 266, "hs_m": 0.7, "near_from_deg": 224, "lobes": [], "buoy_train": 1}]}]}
    got = bf.swell_story(now, None, _at("2026-10-22T14:16:00Z"), tmp_path)
    assert got["breaks"] == [{"id": "coronado_north", "hs_m": 1.31}, {"id": "coronado_center", "hs_m": 1.00},
                             {"id": "coronado_south", "hs_m": 0.74}]
    # pooled over the three breaks, one a buoy train;
    # no band at the buoy in the reading: no status, never a guessed one
    assert got["trains"] == [{"period_s": 16.7, "from_deg": 215, "hs_m": 1.2, "trend": None},
                             {"period_s": 13.3, "from_deg": 266, "hs_m": 0.7, "trend": None}]
    assert got["coming"] == []


def test_every_swell_train_at_half_the_biggest_anywhere_is_listed_once_a_swell():
    """Owner's calls, 2026-10-23 and -24: pooled over the three breaks, half
    the biggest swell train's height, one line a swell (the biggest's; since
    2026-11-28 by `same_swell`, before it one a buoy train), never local chop; a train of two directions by its larger,
    as its row names it, never its 5 m heading. Wind sea -- the wind still
    driving it -- is listed and says so (owner's call, 2026-11-08)."""

    north = {"id": "coronado_north", "hs_nearshore_m": 1.3, "trains": [
        {"period_s": 15.4, "from_deg": 221, "hs_m": 1.26, "lobes": [], "band_hz": [0.045, 0.43],
         "held_deg": [187, 234], "buoy_train": 1},
        {"period_s": 4.8, "from_deg": 240, "hs_m": 0.9, "wind_sea": True, "lobes": []},
        {"period_s": 3.5, "from_deg": 250, "hs_m": 0.9, "wind_sea": True, "local": True}]}
    center = {"id": "coronado_center", "hs_nearshore_m": 0.8, "trains": [
        {"period_s": 9.9, "from_deg": 230, "hs_m": 0.74, "near_from_deg": 210, "lobes": [[256, 0.7], [180, 0.3]],
         "buoy_train": 0},
        {"period_s": 14.3, "from_deg": 233, "hs_m": 0.7, "lobes": [], "buoy_train": 1}]}   # North's swell again
    south = {"id": "coronado_south", "hs_nearshore_m": 0.84, "trains": [
        {"period_s": 9.1, "from_deg": 264, "hs_m": 0.94, "lobes": [], "buoy_train": 0},   # Center's W swell: one line
        {"period_s": 16.7, "from_deg": 194, "hs_m": 0.34, "lobes": [], "buoy_train": 1}]}  # under half the biggest
    got = bf.listed_trains([north, center, south])
    assert [(t["period_s"], t["from_deg"]) for t in got] == [(15.4, 221), (9.1, 264), (4.8, 240)]
    assert got[2]["wind_sea"] is True and "wind_sea" not in got[0]
    assert got[0]["band_hz"] == [0.045, 0.43] and got[0]["held_deg"] == [187, 234]
    # Two trains of one compass point whose periods are apart are two lines;
    # a train the buoy's split does not hold is its own line unless it is
    # a said line's swell by period and heading.
    two = [{"id": "coronado_north", "hs_nearshore_m": 1.0, "trains": [
               {"period_s": 15.4, "from_deg": 200, "hs_m": 1.0, "lobes": [], "buoy_train": 0},
               {"period_s": 11.1, "from_deg": 205, "hs_m": 0.8, "lobes": [], "buoy_train": 1}]},
           {"id": "coronado_south", "hs_nearshore_m": 1.0, "trains": [
               {"period_s": 12.5, "from_deg": 280, "hs_m": 0.7, "lobes": [], "buoy_train": None},
               {"period_s": 12.5, "from_deg": 210, "hs_m": 0.6, "lobes": [], "buoy_train": None}]}]
    assert [(t["period_s"], t["from_deg"]) for t in bf.listed_trains(two)] == [(15.4, 200), (11.1, 205), (12.5, 280)]
    assert bf.listed_trains([{"id": "coronado_north", "trains": [], "peak_period_s": 13.3,
                              "peak_direction_deg": 200, "hs_nearshore_m": 1.0}])[0]["from_deg"] == 200
    only_sea = {"id": "coronado_north", "hs_nearshore_m": 1.0,
                "trains": [{"period_s": 5.3, "from_deg": 272, "hs_m": 1.0, "wind_sea": True, "lobes": []}]}
    assert bf.listed_trains([only_sea])[0]["period_s"] == 5.3
    only_chop = {"id": "coronado_north", "hs_nearshore_m": 1.0,
                 "trains": [{"period_s": 3.5, "from_deg": 272, "hs_m": 1.0, "wind_sea": True,
                             "local": True, "lobes": []}]}
    assert bf.listed_trains([only_chop])[0]["period_s"] == 3.5     # nothing else to name: the lead
    assert bf.listed_trains([]) == []


def test_one_line_a_swell_not_a_buoy_train():
    """Owner's call, 2026-11-28 (docs/handoff.md item 30): at 28 Nov 03Z on
    the run of 27 Nov 15:33Z Center's one row peaked at 19.0 s but was
    credited to the 12.7 s buoy train, so one line a buoy train said "W at
    19.0 s" twice and never South's 12.7 s swell. The owner's sketch: W at
    19.0 s and at 12.7 s, as two lines."""

    def site(i, *rows):
        return {"id": i, "hs_nearshore_m": 1.0, "trains": [
            {"hs_m": h, "period_s": p, "from_deg": d, "lobes": [], "buoy_train": k} for h, p, d, k in rows]}

    sites = [site("coronado_north", (0.452, 11.9, 215, 0), (0.358, 19.0, 268, 1)),
             site("coronado_center", (0.912, 19.0, 271, 0)),
             site("coronado_south", (0.772, 12.7, 276, 0), (0.72, 19.0, 276, 1))]
    assert [(t["period_s"], t["from_deg"]) for t in bf.listed_trains(sites)] == [(19.0, 271), (12.7, 276)]
    # One swell through two windows, far apart in heading: one buoy train keeps it one line.
    one = [site("coronado_south", (1.0, 14.3, 190, 0), (0.9, 15.4, 259, 0))]
    assert len(bf.listed_trains(one)) == 1
    # Two buoy trains, one swell's words (a period apart, a few degrees): one line.
    near = [site("coronado_north", (1.0, 16.7, 262, 0)), site("coronado_south", (0.9, 15.4, 250, 1))]
    assert len(bf.listed_trains(near)) == 1
    # Two buoy trains, one period, from 60° apart: two lines.
    apart = [site("coronado_north", (1.0, 14.3, 200, 0)), site("coronado_south", (0.9, 14.3, 260, 1))]
    assert len(bf.listed_trains(apart)) == 2
    assert (bf.LINE_PERIOD_RATIO, bf.LINE_HEADING_DEG) == (1.25, 45.0)


def test_a_dark_buoy_is_said_and_nothing_else():
    got = bf.swell_story({"observed_utc": "2026-10-21T22:00:00Z", "stale": True}, None,
                         _at("2026-10-22T14:16:00Z"), Path("."))
    assert got == {"dark": True, "newest_utc": "2026-10-21T22:00:00Z"}


def test_the_offshore_box_gets_tanner_banks_status_from_the_same_build():
    """Owner's pick, 2026-11-29: the Offshore box shows 46047's newest
    spectrum and its countdown even with no swell on its way, from the
    buoys payload this build read, so its status and its lines agree."""
    buoys = {"buoys": [{"station": "46086", "observed_utc": "2026-10-22T13:50:00Z"},
                       {"station": "46047", "observed_utc": "2026-10-22T13:50:00Z", "stale": False,
                        "stale_hours": 3.0, "next_expected": "2026-10-22T14:45:00Z",
                        "overdue_after": "2026-10-22T15:45:00Z", "hs_m": 2.1}]}
    assert bf.upstream_status(buoys) == {
        "station": "46047", "observed_utc": "2026-10-22T13:50:00Z", "next_expected": "2026-10-22T14:45:00Z",
        "overdue_after": "2026-10-22T15:45:00Z", "stale": False, "stale_hours": 3.0}
    # No 46047 in the payload: nothing to show, never a guessed status.
    assert bf.upstream_status(None) is None
    assert bf.upstream_status({"buoys": [buoys["buoys"][0]]}) is None
    now = {"observed_utc": "2026-10-22T14:00:00Z", "stale": False, "breaks": []}
    stale = {"buoys": [{**buoys["buoys"][1], "stale": True}]}
    got = bf.swell_story(now, stale, _at("2026-10-22T18:16:00Z"), Path("."))
    assert got["coming"] == [] and got["upstream"]["stale"] is True


def _band(due, hi=50):
    return {"band_s": [12.0, 14.0], "due_buoy_utc": due, "legs": [{"id": "coronado_north", "lo_min": 30, "hi_min": hi}]}


def test_a_swell_offshore_names_its_next_band_still_to_reach_the_breaks():
    """Owner's calls, 2026-10-24: the line names the band due next at the
    breaks, steps on to the next once that band's window (due at 46232 plus
    the slowest leg) has passed, and goes after the last one's."""

    swell = {"bands": [_band("2026-10-22T20:00:00Z"), _band("2026-10-23T08:00:00Z")]}
    assert bf.next_band(swell, _at("2026-10-22T19:00:00Z"))["due_buoy_utc"] == "2026-10-22T20:00:00Z"
    assert bf.next_band(swell, _at("2026-10-22T20:45:00Z"))["due_buoy_utc"] == "2026-10-22T20:00:00Z"
    assert bf.next_band(swell, _at("2026-10-22T20:51:00Z"))["due_buoy_utc"] == "2026-10-23T08:00:00Z"
    assert bf.next_band(swell, _at("2026-10-23T08:51:00Z")) is None
    assert bf.next_band({"bands": []}, _at("2026-10-22T19:00:00Z")) is None


def test_on_the_archive_only_swells_still_to_arrive_are_said():
    at = datetime(2026, 10, 9, 14, 30, tzinfo=timezone.utc)
    buoys = {"buoys": [{"station": "46047", "stale": False}]}
    got = bf.swell_story({"observed_utc": "2026-10-09T14:00:00Z", "stale": False, "breaks": []}, buoys, at, Path("data"))
    full = {u["sector"]: u for u in bf.upstream_story(Path("data"), buoys, at)}
    for c in got["coming"]:
        assert c["band_s"] == bf.next_band(full[c["sector"]], at)["band_s"] and "arrives_utc" not in c
        end = _at(c["due_buoy_utc"]) + timedelta(minutes=max(l["hi_min"] for l in c["legs"]))
        assert end > at and c["trend"] in ("building", "peaking", "fading")
    said = {c["sector"] for c in got["coming"]}
    assert said == {k for k, u in full.items() if bf.next_band(u, at) is not None}


# ------------------------------------------------------------------ conditions

def _metar(stamp, body="27008KT 10SM OVC010 16/15 A2990", rmk="", kind="METAR"):
    """One KNZY report as the archive keeps it: (when, its text)."""
    return stamp, f"{kind} KNZY {stamp[8:10]}{stamp[11:13]}{stamp[14:16]}Z {body} RMK AO2 {rmk}".rstrip()


def _hours(first, n, rmk=None, skip=(), body="27008KT 10SM OVC010 16/15 A2990"):
    """`n` routine reports, one an hour from `first`, with `rmk` by its index."""
    t = _at(first)
    return [_metar(bf._iso(t + timedelta(hours=k)), body, (rmk or {}).get(k, "")) for k in range(n) if k not in skip]


def test_the_weather_is_the_newest_report_beside_yesterdays(tmp_path):
    """Owner's design, 2027-01-01: the air against the same time yesterday,
    the pressure against a day before, the rain over the hour and the day."""
    _knzy(tmp_path, [
        _metar("2026-10-21T13:52:00Z", "27008KT 10SM FEW010 18/12 A2981", "T01780122"),
        _metar("2026-10-21T16:52:00Z", "27008KT 5SM -RA BR OVC010 17/16 A2990", "P0004 T01720161"),
        _metar("2026-10-22T12:52:00Z", "00000KT 10SM -RA OVC010 16/15 A2990", "P0002 T01610150"),
        _metar("2026-10-22T13:10:00Z", "00000KT 10SM -RA OVC010 16/15 A2990", "P0001 T01610150", "SPECI"),
        _metar("2026-10-22T13:52:00Z", "00000KT 10SM OVC010 16/15 A2990", "P0001 T01670150")])
    got = bf.weather_now(tmp_path, _at("2026-10-22T14:05:00Z"))
    assert got["air_c"] == 16.7 and got["observed_utc"] == "2026-10-22T13:52:00Z"
    assert got["humidity_pct"] == pytest.approx(bf.humidity(16.7, 15.0), abs=0.05)
    assert got["day"]["air_c"] == 17.8 and got["day"]["observed_utc"] == "2026-10-21T13:52:00Z"
    assert got["pressure_inhg"] == 29.90 and got["pressure_day"]["inhg"] == 29.81
    assert got["sky"] == "OVC" and got["symbol"] == "cloudy"
    rain = got["rain"]
    assert rain["falling"] is None and rain["hour_in"] == 0.01
    assert rain["day_in"] == 0.07                # 0.04 + 0.02 + 0.01; the SPECI repeats its hour
    assert rain["last_utc"] == "2026-10-22T14:00:00Z"


def test_yesterday_is_the_same_time_yesterday_or_nothing(tmp_path):
    """A missing hour is not stood in for by the one before it."""
    _knzy(tmp_path, [_metar("2026-10-21T12:52:00Z"), _metar("2026-10-22T13:52:00Z")])
    got = bf.weather_now(tmp_path, _at("2026-10-22T14:05:00Z"))
    assert got["air_c"] == 16 and got["day"] is None and got["pressure_day"] is None


def test_a_stale_report_is_not_current(tmp_path):
    _knzy(tmp_path, [_metar("2026-10-22T10:52:00Z", rmk="P0004")])
    got = bf.weather_now(tmp_path, _at("2026-10-22T14:16:00Z"))
    assert got.pop("station") == "KNZY" and not any(got.values())


def _rain(tmp_path, rows, at):
    _knzy(tmp_path, rows)
    return bf.weather_now(tmp_path, _at(at))["rain"]


def test_rain_in_a_missing_hour_is_read_from_the_stations_own_total(tmp_path):
    """23 Nov 2026: 0.14 in fell, all of it in hours missing from the archive,
    and a 6 h total held it. Nothing is filled: the gauge's own number, to
    the last hour missing from it."""
    rows = _hours("2026-11-22T12:52:00Z", 24, {23: "60014 70014"}, skip=(19, 20))
    got = _rain(tmp_path, rows, "2026-11-23T12:05:00Z")
    assert got["day_in"] == 0.14 and got["last_utc"] == "2026-11-23T09:00:00Z" and got["unread_h"] == 0
    # The hours' own reports are never counted twice, and a total that
    # says nothing of them says none fell.
    rows = _hours("2026-11-22T12:52:00Z", 24, {18: "P0005", 23: "P0001 60006 70006"}, skip=(19,))
    got = _rain(tmp_path, rows, "2026-11-23T12:05:00Z")
    assert got["day_in"] == 0.06 and got["hour_in"] == 0.01 and got["last_utc"] == "2026-11-23T12:00:00Z"
    got = _rain(tmp_path, _hours("2026-11-22T12:52:00Z", 24, skip=(19,)), "2026-11-23T12:05:00Z")
    assert got["day_in"] == 0 and got["last_utc"] is None and got["unread_h"] == 0


def test_a_routine_report_without_its_type_word_is_still_routine(tmp_path):
    """30 Dec 2026, 18:52Z came as "KNZY 301852Z ...", no METAR in front."""
    day = _hours("2026-11-22T12:52:00Z", 3, {2: "P0004"})
    rows = [*day[:2], (day[2][0], day[2][1].removeprefix("METAR "))]
    _knzy(tmp_path, day)
    want = bf.weather_now(tmp_path, _at("2026-11-22T15:05:00Z"))
    _knzy(tmp_path, rows)
    assert bf.weather_now(tmp_path, _at("2026-11-22T15:05:00Z")) == want and want["rain"]["hour_in"] == 0.04


def test_an_hour_no_report_or_total_covers_is_counted_as_unread(tmp_path):
    rows = _hours("2026-11-22T12:52:00Z", 23, skip=(21,))         # to 11Z: the next total is 12Z's
    assert _rain(tmp_path, rows, "2026-11-23T11:05:00Z")["unread_h"] == 1
    # A gauge not working (PNO) read nothing, and its total covers nothing.
    rows = _hours("2026-11-22T12:52:00Z", 24, {23: "PNO"}, skip=(21,))
    assert _rain(tmp_path, rows, "2026-11-23T12:05:00Z")["unread_h"] == 2


def test_a_trace_is_rain_and_so_is_drizzle_too_light_to_measure(tmp_path):
    """"No rain since" is never said over rain the station reported: 5% of
    the hours from 18 Sept 2026 had a trace, and no more, in their day."""
    rows = _hours("2026-11-22T12:52:00Z", 24, {10: "P0000"})
    got = _rain(tmp_path, rows, "2026-11-23T12:05:00Z")
    assert got["day_in"] == 0 and got["last_utc"] == "2026-11-22T23:00:00Z"
    rows += [_metar("2026-11-23T12:10:00Z", "27008KT 5SM -DZ OVC010 16/15 A2990", kind="SPECI")]
    got = _rain(tmp_path, rows, "2026-11-23T12:20:00Z")
    assert got["falling"] == {"kind": "drizzle", "how": "light"} and got["last_utc"] == "2026-11-23T13:00:00Z"


def test_the_days_rain_is_the_stations_own_on_the_archive():
    """At 12Z the station reports its 24 h total. The line's day is the same
    on every one in the archive, hours missing or not."""
    start, end = _at("2026-09-19T00:00:00Z"), _at("2027-01-01T13:00:00Z")
    reports = bf._knzy_reports(Path("data"), start, end)
    n = wet = 0
    for i, (t, raw, m) in enumerate(reports):
        if raw.startswith("METAR") and (t.hour, t.minute) == (11, 52) and t - start > timedelta(hours=24):
            back = t - timedelta(days=3)
            got = bf.rain_story([r for r in reports[max(0, i - 120):i + 1] if r[0] > back], max(back, start))
            assert got["day_in"] == (m["day_in"] or 0), t
            n, wet = n + 1, wet + bool(m["day_in"])
    assert n > 90 and wet > 10


@pytest.mark.parametrize("body, air, pct, up, want", [
    ("18006KT 2SM +TSRA OVC010CB", 15, 90, True, "thunder"),
    ("18006KT 9SM VCTS SCT020", 15, 90, True, "partly_day"),             # not at the station
    ("18006KT 3SM -DZ OVC010", 15, 90, True, "rain"),
    ("00000KT 1/4SM FG VV002", 15, 99, False, "fog"),
    ("00000KT 3SM BR OVC004", 15, 97, False, "cloudy"),                  # mist is not fog
    ("09006KT 10SM CLR", 29.4, 21, False, "hot_dry"),                    # 2 AM on 17 Oct 2026
    ("09006KT 10SM CLR", 26.7, 29.4, True, "hot_dry"),                   # 80 °F and 29% as the page rounds
    ("09006KT 10SM CLR", 26.3, 20, True, "clear_day"),                   # 79 °F
    ("27006KT 10SM FEW020", 27.2, 65, True, "hot_humid"),
    ("27006KT 10SM FEW020", 27.2, 65, False, "clear_night"),             # its sun is not up
    ("27006KT 10SM BKN020", 28.0, 45, True, "cloudy"),                   # hot, neither dry nor humid
    ("27006KT 10SM FEW010 SCT020 BKN250", 15, 60, True, "cloudy"),       # the most of its layers
    ("27006KT 10SM FEW010 SCT020", 15, 60, False, "partly_night"),
    ("27006KT 10SM", 15, 60, True, None),                                # no sky: no symbol, never a guess
    ("27006KT 10SM CLR", None, None, True, "clear_day"),
])
def test_the_symbol_is_the_first_that_holds(body, air, pct, up, want):
    """Owner's set, 2027-01-01."""
    got = bf.parse_metar(f"METAR KNZY 161352Z {body} 16/15 A2990 RMK AO2")
    assert bf.weather_symbol(got, air, pct, up) == want


def test_day_and_night_are_the_suns():
    """Sunrise 6:50 AM and sunset 4:53 PM at Coronado on 31 Dec 2026."""
    assert [bf._sun_up(_at(f"2026-12-31T{h}:00Z")) for h in ("14:40", "15:00")] == [False, True]
    assert [bf._sun_up(_at(f"2027-01-01T{h}:00Z")) for h in ("00:45", "01:00")] == [True, False]


def test_the_buoy_water_is_46232s_newest_within_its_window():
    got = bf.buoy_water_now(Path("data"), _at("2026-10-16T13:05:00Z"))
    assert got["source"] == "ndbc" and got["station"] == "46232"
    assert got["observed_utc"] <= "2026-10-16T13:05:00Z"
    assert _at("2026-10-16T13:05:00Z") - _at(got["observed_utc"]) <= timedelta(hours=bf.WATER_FRESH_H)


def _hubs(tmp_path, hubs, readings):
    """data/sharklab as collector.sharklab writes it: hubs.json and each
    receiver's month files, (stamp, °C, tilt) a reading."""

    root = tmp_path / "sharklab"
    root.mkdir(parents=True, exist_ok=True)
    (root / "hubs.json").write_text(json.dumps(hubs))
    for rx, rows in readings.items():
        for stamp, c, tilt in rows:
            path = root / rx / f"{stamp[:7]}.csv"
            path.parent.mkdir(exist_ok=True)
            new = not path.exists()
            with path.open("a") as fh:
                if new:
                    fh.write("timestamp_utc,device_time_ms,ambient_temperature,tilt,first_seen_utc\n")
                ms = int(_at(stamp).timestamp() * 1000)
                fh.write(f"{stamp},{ms},{c},{tilt},{stamp}\n")


HUBS = {"660495": {"receiver": "667382", "break": "coronado_center"},
        "660494": {"receiver": "667381", "break": "coronado_south"}}


def test_the_water_is_a_coronado_hubs_first_centers_before_souths(tmp_path):
    """Owner's call, 2026-10-29: the hubs' receivers first, one hub, Center's."""
    _hubs(tmp_path, HUBS, {"667382": [("2026-10-28T23:58:00Z", 22.7, 5)],
                           "667381": [("2026-10-28T23:58:00Z", 22.9, 6)]})
    got = bf.water_now(tmp_path, _at("2026-10-29T19:00:00Z"))
    assert got == {"source": "sharklab", "hub": "660495", "receiver": "667382", "break": "coronado_center",
                   "c": 22.7, "observed_utc": "2026-10-28T23:58:00Z"}


def test_a_receiver_on_its_side_is_the_air_and_south_stands_in(tmp_path):
    _hubs(tmp_path, HUBS, {"667382": [("2026-10-28T23:58:00Z", 28.6, 77)],
                           "667381": [("2026-10-28T23:50:00Z", 22.9, 6)]})
    got = bf.water_now(tmp_path, _at("2026-10-29T19:00:00Z"))
    assert got["receiver"] == "667381" and got["break"] == "coronado_south" and got["c"] == 22.9


def test_a_hub_reading_past_its_window_falls_back_to_the_buoy(tmp_path):
    _hubs(tmp_path, HUBS, {"667382": [("2026-10-26T23:58:00Z", 22.7, 5)]})
    (tmp_path / "observations").mkdir()
    (tmp_path / "observations" / "46232.csv").write_text(
        "timestamp_utc,first_seen_utc,wtmp\n2026-10-29T18:26:00Z,2026-10-29T18:40:00Z,25.0\n")
    at = _at("2026-10-29T19:00:00Z")
    assert at - _at("2026-10-26T23:58:00Z") > timedelta(hours=bf.HUB_WATER_FRESH_H)
    got = bf.water_now(tmp_path, at)
    assert got["source"] == "ndbc" and got["c"] == 25.0


def _buoy(tmp_path, rows):
    (tmp_path / "observations").mkdir(exist_ok=True)
    (tmp_path / "observations" / "46232.csv").write_text(
        "timestamp_utc,first_seen_utc,wtmp\n" + "".join(f"{t},{t},{c}\n" for t, c in rows))


def _day(day, c, tilts=(3, 7), n=24):
    """A receiver's day, one reading at each of its last `n` hours' :58."""
    return [(f"{day}T{h:02d}:58:00Z", c, tilts[h % len(tilts)]) for h in range(24 - n, 24)]


def test_the_waters_trend_is_its_own_sources(tmp_path):
    """Never a series spliced across sources, and never a reading on its side."""
    _hubs(tmp_path, HUBS, {"667382": _day("2026-10-21", 24.0) + _day("2026-10-24", 30.0, tilts=(77, 80))
                           + _day("2026-10-28", 22.5)})
    _buoy(tmp_path, [(f"2026-10-{d}T{h:02d}:26:00Z", 27.0 - d / 10) for d in (14, 21, 28) for h in range(24)])
    at = _at("2026-10-29T19:00:00Z")
    got = bf.trends(tmp_path, bf.water_now(tmp_path, at))["water"]
    assert got == {"change_c": -1.5, "days": 7, "since_utc": "2026-10-21T23:58:00Z"}


def test_the_waters_trend_is_a_whole_day_against_the_one_a_week_before():
    """Owner's request, 2026-12-27: a day's mean, so the sun's warming is in
    both, and the week before it when there is one."""

    end = _at("2026-12-27T23:00:00Z")
    day = lambda back, c: [(end - timedelta(days=back, hours=h), c + (1.0 if h == 3 else 0.0)) for h in range(24)]
    got = bf.water_trend(sorted(day(0, 20.0) + day(7, 21.0) + day(14, 20.5)))
    assert got == {"change_c": -1.0, "days": 7, "since_utc": "2026-12-20T23:00:00Z", "before_c": 0.5}
    # No day a week back: the nearest there is, and no week before it.
    got = bf.water_trend(sorted(day(0, 20.0) + day(10, 21.0) + day(3, 20.5) + day(14, 25.0)))
    assert got["days"] == 10 and got["change_c"] == -1.0 and "before_c" not in got
    # None within the span, or a day half read, is no trend, never a filled one.
    assert bf.water_trend(sorted(day(0, 20.0) + day(2, 21.0))) is None
    assert bf.water_trend(sorted(day(0, 20.0)[:12] + day(7, 21.0))) is None
    assert bf.water_trend(sorted(day(0, 20.0) + day(7, 21.0)[:12])) is None
    assert bf.water_trend([]) is None


def test_with_the_buoys_water_each_hub_says_where_it_is_and_what_it_last_read(tmp_path):
    """Owner's request, 2026-12-27: out of the water by its receiver's tilt,
    else its last reading and when (replacing 2026-10-31's never a value)."""
    _hubs(tmp_path, HUBS, {"667382": _day("2026-12-03", 21.0, tilts=(75,)),
                           "667381": _day("2026-12-10", 20.6)})
    _buoy(tmp_path, [("2026-12-13T17:56:00Z", 21.7)])
    got = bf._conditions(tmp_path, _at("2026-12-13T18:00:00Z"))
    assert got["water"]["source"] == "ndbc" and "water_last" not in got
    assert got["water_hubs"] == [
        {"hub": "660495", "break": "coronado_center", "state": "out", "at_utc": "2026-12-03T23:58:00Z", "fresh": False},
        {"hub": "660494", "break": "coronado_south", "state": "in", "at_utc": "2026-12-10T23:58:00Z", "fresh": False,
         "c": 20.6, "observed_utc": "2026-12-10T23:58:00Z"}]
    # Past the lookback there is no word of either.
    assert [h["state"] for h in bf.water_hubs(tmp_path, _at("2027-01-20T18:00:00Z"))] == [None, None]


def test_a_hub_whose_newest_fix_is_on_land_is_out_however_its_receiver_stands(tmp_path):
    """Position as well as tilt: a receiver upright and jostled on land reads
    the air, from the hub's last fix in the water on."""
    hubs = {"660495": {**HUBS["660495"], "fix_utc": "2026-12-10T12:00:00Z",
                       "last_fix_utc": "2026-12-10T23:58:00Z", "in_water": False}}
    rows = {"667382": [(t, c + (8.0 if t > "2026-12-10T12" else 0.0), tilt) for t, c, tilt in _day("2026-12-10", 20.6)]}
    _hubs(tmp_path, hubs, rows)
    assert bf.water_hubs(tmp_path, _at("2026-12-13T18:00:00Z"))[0]["state"] == "out"
    water = bf.water_now(tmp_path, _at("2026-12-11T18:00:00Z"))
    assert water["c"] == 20.6 and water["observed_utc"] == "2026-12-10T11:58:00Z"
    # A newer word wins: readings afloat two days after that fix.
    _hubs(tmp_path, hubs, {"667382": _day("2026-12-12", 20.1)})
    assert bf.water_hubs(tmp_path, _at("2026-12-20T18:00:00Z"))[0]["state"] == "in"


def test_a_receiver_that_never_moves_is_on_land(tmp_path):
    """3 Sept 2026: Center's stood at 21.4° for five hours and read 27-31 °C,
    upright by the tilt alone. Nothing afloat holds still."""
    still = [(f"2026-12-10T23:{m:02d}:00Z", 28.6, 21.4) for m in range(0, 60, 2)]
    _hubs(tmp_path, HUBS, {"667382": still, "667381": [(t, 20.6, 3 + k % 4) for k, (t, _, _) in enumerate(still)]})
    at = _at("2026-12-11T18:00:00Z")
    assert bf.water_now(tmp_path, at)["receiver"] == "667381"
    assert [h["state"] for h in bf.water_hubs(tmp_path, at)] == ["out", "in"]
    # On the archive, that day's 55 are left out, not the four before it stood still.
    got = bf._hub_readings(Path("data"), "667382", _at("2026-09-03T00:00:00Z"), _at("2026-09-04T00:00:00Z"))
    assert len(got) == 4 and max(c for _, c in got) < 26


def test_the_hubs_on_the_archive():
    """20 Dec 2026: both on their sides; ten days before, South's in the water."""
    at = _at("2026-12-28T03:27:00Z")
    assert [(h["state"], h["at_utc"][:10], h["fresh"]) for h in bf.water_hubs(Path("data"), at)] == \
        [("out", "2026-12-20", False)] * 2
    south = bf.water_hubs(Path("data"), _at("2026-12-13T18:00:00Z"))[1]
    assert south["state"] == "in" and south["c"] == 20.6 and south["observed_utc"] == "2026-12-10T23:58:18Z"


def test_with_neither_source_current_the_buoys_last_time_is_kept(tmp_path):
    _hubs(tmp_path, HUBS, {"667382": [("2026-10-28T23:58:00Z", 22.7, 5)],
                           "667381": [("2026-10-28T23:58:00Z", 22.9, 6)]})
    _buoy(tmp_path, [("2026-10-31T00:26:00Z", 25.0)])
    got = bf._conditions(tmp_path, _at("2026-10-31T06:30:00Z"))
    assert got["water"] is None and [h["c"] for h in got["water_hubs"]] == [22.7, 22.9]
    assert got["water_last"] == {"station": "46232", "observed_utc": "2026-10-31T00:26:00Z"}


def test_a_hubs_water_says_nothing_of_the_others(tmp_path):
    _hubs(tmp_path, HUBS, {"667382": [("2026-10-28T23:58:00Z", 22.7, 5)]})
    got = bf._conditions(tmp_path, _at("2026-10-29T19:00:00Z"))
    assert got["water"]["source"] == "sharklab" and "water_last" not in got and "water_hubs" not in got
    assert got["water_buoy"] is None                                      # none kept, none said
    _buoy(tmp_path, [("2026-10-29T12:26:00Z", 24.9), ("2026-10-29T18:26:00Z", 25.0)])
    got = bf._conditions(tmp_path, _at("2026-10-29T19:00:00Z"))
    assert got["water"]["c"] == 22.7 and got["water_buoy"]["c"] == 25.0   # both, never blended
    got = bf._conditions(tmp_path, _at("2026-10-30T02:00:00Z"))
    assert got["water"]["c"] == 22.7 and got["water_buoy"] is None        # past 46232's 6 h


# ------------------------------------------------------------------ tide

def test_the_tides_are_the_pacific_days_turns():
    got = bf.tide_story({"tide_station": "9410170"}, Path("data"), _at("2026-10-17T15:00:00Z"))
    assert got["day"] == "2026-10-17" and got["turns"] and got["station"] == "9410170"
    for t in got["turns"]:
        local = _at(t["valid_utc"]) - timedelta(hours=7)
        assert local.date().isoformat() == "2026-10-17"


def test_a_build_reads_this_collections_own_files():
    """The whole build on the payloads forecast.now writes, so every story
    reads the real shapes, not a fixture's."""

    live = Path("data/live")
    if not (live / "now.json").exists():
        pytest.skip("no now.json built in data/live")
    at = _at(json.loads((live / "now.json").read_text())["generated_utc"])
    got = bf.build(at=at)
    assert got["available"] and set(got) >= {"swell", "conditions", "tide"}


def test_tanner_banks_north_west_rise_on_the_night_of_8_october():
    """On the archive: 46047's north-west sector rose overnight 8–9 October,
    14–17 s first, due at 46232 by deep-water speed and at every break."""

    at = datetime(2026, 10, 9, 14, 30, tzinfo=timezone.utc)
    got = bf.upstream_story(Path("data"), {"buoys": [{"station": "46047", "stale": False}]}, at)
    nw = next(g for g in got if g["sector"] == "north-west")
    first = nw["bands"][0]
    assert first["band_s"] == [14.0, 17.0]
    due = _at(first["due_buoy_utc"])
    rose = _at(first["since_utc"])
    assert (due - rose).total_seconds() / 3600 == pytest.approx(first["lag_h"], abs=0.05)
    assert {l["id"] for l in first["legs"]} == set(bf.BREAKS)


def test_a_stale_tanner_banks_says_nothing_upstream():
    assert bf.upstream_story(Path("data"), {"buoys": [{"station": "46047", "stale": True}]},
                             T0 + timedelta(hours=12)) == []


def test_the_briefings_bands_are_the_ones_the_lag_report_measures():
    """8–10 s was the Briefing's alone (owner's request, 2026-10-23) until
    the report took it in, 2026-12-31: no band is named that it leaves out."""

    from forecast import upstreamlag as ul
    assert bf.UPSTREAM_BANDS_S == tuple(ul.BANDS_S)


def _rise(hours):
    from forecast.upstreamlag import Rise
    mid = T0 + timedelta(hours=hours)
    return Rise(mid - timedelta(hours=3), mid, mid + timedelta(hours=3), 4.0)


def test_one_swell_is_its_newest_rise_and_the_longer_bands_before_it():
    """Dispersion orders a swell: its long periods rise first. A shorter band
    that rose earlier is another swell, and so is a longer one that rose
    later; a band with no rise of its own is passed over."""

    a, b, c, d = bf.UPSTREAM_BANDS_S
    risen = {a: [_rise(-30), _rise(20)],        # the 8–10 s rise a day before is another swell
             b: [],                             # rode in under its neighbours
             c: [_rise(10)],
             d: [_rise(2), _rise(15)]}          # 14–17 s at +15 rose after 12–14 s: not this swell's
    got = bf.disperse(risen, T0)
    assert [(band, r.mid) for band, r in got] == [(a, T0 + timedelta(hours=20)), (c, T0 + timedelta(hours=10)),
                                                 (d, T0 + timedelta(hours=2))]
    assert bf.disperse({a: [_rise(-5)], b: [], c: [], d: []}, T0) == []     # nothing new: no swell


def test_a_longer_band_more_than_a_day_before_is_another_swell():
    a, b, c, d = bf.UPSTREAM_BANDS_S
    got = bf.disperse({a: [_rise(30)], b: [], c: [], d: [_rise(30 - bf.UPSTREAM_GROUP_H - 1)]}, T0)
    assert [band for band, _ in got] == [a]


def test_tanner_banks_says_a_swell_for_as_long_as_it_holds_it():
    """Owner's call, 2026-10-23: a rise finds the swell, its presence keeps
    it. On the archive, the west swell that rose at 46047 on 22 October is
    still said after 03:25Z on the 23rd, when the old six-hour keep had
    dropped it, and has reached the breaks."""

    at = datetime(2026, 10, 23, 3, 30, tzinfo=timezone.utc)
    got = bf.upstream_story(Path("data"), {"buoys": [{"station": "46047", "stale": False}]}, at)
    west = next(g for g in got if g["sector"] == "west")
    assert west["now_m2"] >= west["peak_m2"] * bf.UPSTREAM_GONE_SHARE
    assert _at(west["arrives_utc"]) <= at


def _steps(heights, start=T0):
    return [{"valid_utc": (start + timedelta(hours=k)).strftime("%Y-%m-%dT%H:%M:%SZ"), "gap": h is None,
             "breaks": {} if h is None else {"coronado_north": {"hs_m": h}, "coronado_center": {"hs_m": h * 0.8},
                                              "coronado_south": {"hs_m": h * 0.7}}}
            for k, h in enumerate(heights)]


def _energies(values, start=T0):
    return [(start + timedelta(hours=k), v) for k, v in enumerate(values) if v is not None]


def test_the_trend_words_are_energy_over_three_hours():
    """Owner's calls, 2026-10-23: up 25% in energy over 3 h is building,
    down 25% fading; the day's highest within 3 h peaking; else holding."""

    flat = [1.0] * 27
    assert bf.trend_word(_energies(flat)) == "holding"
    assert bf.trend_word(_energies(flat[:-4] + [1.2, 1.4, 1.7, 2.0])) == "building"
    assert bf.trend_word(_energies(flat[:-4] + [0.8, 0.7, 0.6, 0.5])) == "fading"
    rise_and_turn = [0.64 + 0.016 * k for k in range(25)] + [1.08, 1.06]
    assert bf.trend_word(_energies(rise_and_turn)) == "peaking"


def test_the_swell_headline_sparkline_is_the_biggest_breaking_height_over_24_hours():
    """Owner's choice, 2026-10-23: the beach line a headline, its last 24 h
    a sparkline: the biggest of the three breaks each hour, a gap a gap."""

    heights = [1.0 + 0.01 * k for k in range(30)]
    heights[27] = None
    spark = bf.beach_spark(_steps(heights))
    assert len(spark) == bf.SPARK_H["beach"] - 1                    # 24 h back, the missing hour missing
    assert spark[-1][1] == round(heights[-1], 3)                   # the north break's, the biggest here
    assert spark[-1][0] - spark[0][0] == 23 * 3600
    assert bf.beach_spark([]) == []


def test_no_trend_without_the_hour_three_back():
    assert bf.trend_word(_energies([1.0] * 23 + [None, 1.0, 1.0, 1.0])[:-3]
                         + _energies([1.0], T0 + timedelta(hours=30))) is None
    assert bf.trend_word([]) is None


def test_a_trains_status_is_its_band_at_the_buoy():
    """Owner's call, 2026-10-23: each train's status is its band at 46232 --
    its bins and the headings it held -- through the same words. Read on
    the archive at 23 Oct 05Z: the band's energy is the bins' within the
    held headings, never more than the whole band's, and a band the newest
    spectrum does not reach has no status."""

    from forecast.transform import load_spectra

    spectra = load_spectra(Path("data/spectra/46232"))
    newest = datetime(2026, 10, 23, 5, tzinfo=timezone.utc)
    sp = next(s for s in spectra if s.time == newest)
    band = [0.045, 0.14]
    whole, held = bf.band_energy(sp, band, []), bf.band_energy(sp, band, [197, 235])
    assert 0 < held < whole
    assert bf.band_energy(sp, band, [197, 197]) == whole           # a full circle is every heading
    train = {"band_hz": band, "held_deg": [197, 235]}
    assert bf.train_trend(spectra, train, newest) in ("building", "fading", "peaking", "holding")
    # Past the archive's end, no spectrum in the window: no status (the
    # archive's end, not a fixed hour: it grows every collection).
    assert bf.train_trend(spectra, train, max(s.time for s in spectra) + timedelta(hours=30)) is None
    assert bf.train_trend(spectra, {"band_hz": None}, newest) is None


# ------------------------------------------------------------------ overview

def test_the_metar_t_group_and_hourly_precipitation_are_read():
    raw = ("METAR KNZY 161352Z 00000KT 10SM -RA BR OVC008 16/15 A2995 RMK AO2 SLP141 "
           "P0003 T01610150")
    got = bf.parse_metar(raw)
    assert got == {"air_c": 16.1, "dew_c": 15.0, "precip_in": 0.03, "kinds": ["rain"], "altimeter_inhg": 29.95,
                   "so_far_in": None, "period_in": None, "day_in": None, "gauge": True,
                   "falling": {"kind": "rain", "how": "light"}, "fog": False, "sky": "OVC"}


def test_the_stations_totals_are_their_own_groups_and_no_others():
    """12Z on 31 Dec 2026: 6RRRR and 7RRRR beside the 1 and 2 of the
    temperatures' extremes and the 5 of the pressure's tendency."""
    got = bf.parse_metar("METAR KNZY 311152Z 11007KT 8SM SCT023 BKN028 BKN039 15/12 A2998 RMK AO2 RAB07E46 SLP152 "
                         "P0003 60003 70018 T01500117 10167 20144 56005 $")
    assert (got["precip_in"], got["period_in"], got["day_in"]) == (0.03, 0.03, 0.18)


def test_the_altimeter_is_the_bodys_a_group_never_the_remarks():
    """Owner's request, 2026-10-23: pressure, as METAR publishes it (inHg);
    SLP in the remarks is another quantity and never read."""

    assert bf.parse_metar("METAR KNZY 230352Z 27006KT 10SM CLR 19/12 A2999 RMK AO2 SLP155")["altimeter_inhg"] == 29.99
    assert bf.parse_metar("METAR KNZY 230352Z 27006KT 10SM CLR 19/12 RMK AO2 SLP155")["altimeter_inhg"] is None


def _series(start, values, step_min=60):
    return [(start + timedelta(minutes=step_min * k), v) for k, v in enumerate(values)]


def test_a_sparkline_is_an_hour_a_point_and_never_fills_a_gap():
    ser = _series(T0, [1.0, 1.1, 1.2], step_min=30) + _series(T0 + timedelta(hours=5), [2.0])
    spark = bf._hourly(ser)
    assert [p[1] for p in spark] == [1.1, 1.2, 2.0]           # the hour's newest; hours 2–4 stay empty
    assert spark[-1][0] - spark[-2][0] == 4 * 3600


def test_the_record_keeps_the_readings_not_the_sparkline_or_the_curve():
    line = {"built_utc": "x", "conditions": {"trends": {"water": {"change_c": -0.9, "days": 7}}},
            "swell": {"trend": "building", "spark": [[1, 1.2]], "window_h": 24},
            "tide": {"day": "2026-10-23", "curve": [[1, 0.6]], "nights": [["a", "b"]], "turns": []}}
    kept = bf.unsparked(line)
    assert kept["conditions"] == line["conditions"]
    assert kept["swell"] == {"trend": "building", "window_h": 24}
    assert kept["tide"] == {"day": "2026-10-23", "turns": []}
    assert line["swell"]["spark"]                                        # the page's copy is untouched


def test_the_conditions_on_the_archive():
    """On 23 October at 04:30Z: the water its week, and the weather with its
    yesterday, rain and symbol."""

    at = datetime(2026, 10, 23, 4, 30, tzinfo=timezone.utc)
    got = bf._conditions(Path("data"), at)
    assert got["trends"]["water"]["days"] == 7 and set(got["trends"]) == {"water"}
    weather = got["weather"]
    assert weather["pressure_inhg"] == 29.99 and weather["day"]["observed_utc"][:10] == "2026-10-22"
    assert weather["symbol"] in ("clear_night", "partly_night", "cloudy", "rain", "fog") and weather["rain"]["lookback_d"] == 30


def test_a_metar_without_the_t_group_falls_back_to_whole_degrees():
    got = bf.parse_metar("METAR KNZY 161352Z 29008KT 10SM CLR M01/M05 A3001 RMK AO2")
    assert got["air_c"] == -1 and got["dew_c"] == -5 and got["precip_in"] is None and got["kinds"] == []


def test_a_special_reports_weather_but_its_precipitation_is_not_summed():
    """A SPECI's P group is the routine hour's running total (`so_far_in`)."""
    got = bf.parse_metar("SPECI KNZY 161310Z 18006KT 3SM SHRA OVC010 17/16 A2990 RMK AO2 P0002 T01720161")
    assert got["precip_in"] is None and got["so_far_in"] == 0.02 and got["kinds"] == ["showers", "rain"]


def test_vicinity_showers_are_not_precipitation_here():
    assert bf.parse_metar("METAR KNZY 161352Z 18006KT 10SM VCSH SCT020 17/16 A2990 RMK AO2")["kinds"] == []


def test_humidity_is_magnus():
    assert bf.humidity(20.0, 20.0) == pytest.approx(100.0)
    assert bf.humidity(25.0, 15.0) == pytest.approx(53.8, abs=0.3)


def test_the_briefing_never_reads_the_model():
    """GFS-Wave and its ensemble are the Forecast tab's (owner's call,
    2026-10-16)."""

    src = Path(bf.__file__).read_text(encoding="utf-8")
    code = src.split('"""', 2)[2]
    for word in ("forecast.json", "gfswave", "wavespec", "gefswave", "ensemble", "forecast.live import build"):
        assert word not in code, word


def test_the_workflow_records_from_a_fresh_tip_and_never_rebases():
    """CLAUDE.md: a rejected push of an append-only log re-appends; it never
    rebases. The record step works in its own worktree on the newest tip."""

    flow = Path(".github/workflows/collect-beach-inputs.yml").read_text(encoding="utf-8")
    step = flow[flow.index("- name: Record the briefing"):]
    step = step[:step.index("\n      - name:")]
    assert "git worktree add" in step and "python -m forecast.briefing --record" in step
    assert "--rebase" not in step and "git rebase" not in step and "git pull" not in step
    main = flow[flow.index("- name: Commit and push"):]
    main = main[:main.index("\n      - name:")]
    assert "git add data/briefings" not in main and "data/briefings 2" not in main


def test_the_tide_curve_is_strictly_today_and_meets_its_turns():
    """Owner's choices, 2026-10-23: Coronado's midnight to midnight, every
    TIDE_CURVE_MIN, the same prediction the turns are (open coast, with the
    departure), so each turn sits on the drawn curve; and its nights."""

    now = {"tide_station": "9410170"}
    at = datetime(2026, 10, 23, 21, 50, tzinfo=timezone.utc)
    got = bf.tide_story(now, Path("data"), at)
    assert (got["start_utc"], got["end_utc"]) == ("2026-10-23T07:00:00Z", "2026-10-24T07:00:00Z")
    assert len(got["curve"]) == 24 * 60 // bf.TIDE_CURVE_MIN + 1
    assert got["curve"][0][0] == int(datetime(2026, 10, 23, 7, tzinfo=timezone.utc).timestamp())
    assert all(b[0] - a[0] == bf.TIDE_CURVE_MIN * 60 for a, b in zip(got["curve"], got["curve"][1:]))
    for turn in got["turns"]:
        t = _at(turn["valid_utc"]).timestamp()
        near = min(got["curve"], key=lambda p: abs(p[0] - t))
        assert abs(near[0] - t) <= 15 * 60 and abs(near[1] - turn["height_m"]) < 0.03
    assert got["nights"][0][0] == "2026-10-23T07:00:00Z" and got["nights"][-1][1] == "2026-10-24T07:00:00Z"



def test_the_tide_curves_departure_is_what_the_curve_carries_at_the_coast():
    """2026-12-03: the LIVE Tide box's pill read the bay's departure (+1.6
    ft) beside a curve that carries it through the coast's transfer, and
    beside Forecast's +1.5 ft, which already did. The curve and its label
    now say the same amount: the departure times `tidesite.RATIO`. Since
    2027-01-02 that is the gauge's last hour's, easing toward the day's mean
    ahead and as measured behind (`forecast.departure`)."""

    from datetime import timedelta

    from forecast import departure
    from forecast.tidesite import RATIO, coast_height

    at = datetime(2026, 10, 23, 21, 50, tzinfo=timezone.utc)
    got = bf.tide_story({"tide_station": "9410170"}, Path("data"), at)
    held = departure.live(Path("data"), at)
    assert got["departure_m"] == round(RATIO * held.now_m, 3)
    assert got["read_utc"] == held.at.strftime("%Y-%m-%dT%H:%M:%SZ") <= "2026-10-23T21:50:00Z"
    curve, added = dict((t, v) for t, v in got["curve"]), []
    for stamp, height in curve.items():
        t = datetime.fromtimestamp(stamp, timezone.utc)
        lead = timedelta(0) if t <= held.at else timedelta(minutes=3)
        added.append((t, height - coast_height(departure.between(held.hours, t + lead))))
    near = min(added, key=lambda a: abs(a[0] - held.at))
    assert abs(near[1] - got["departure_m"]) < 0.01
    # The day's whole curve is drawn, its turns on it.
    assert len(curve) == 49
    for turn in got["turns"]:
        t = _at(turn["valid_utc"]).timestamp()
        a, b = max(s for s in curve if s <= t), min(s for s in curve if s >= t)
        assert min(curve[a], curve[b]) - 0.05 < turn["height_m"] < max(curve[a], curve[b]) + 0.05


def _tide_build(heights, read="2027-01-01T18:06:00Z", day="2027-01-01", swell="SW 14 s"):
    turns = [{"valid_utc": f"2027-01-0{d}T{h}:00Z", "height_m": m, "event": e}
             for (d, h, e), m in zip([(1, "12:17", "high"), (1, "19:45", "low"), (2, "01:47", "high")], heights)]
    text = {"alerts": [], "swell": [swell], "water_quality": [],
            "tides": [f"{t['event']} {t['height_m'] * 3.28084:.1f} ft ({t['height_m']:.2f} m)" for t in turns]}
    return {"built_utc": read, "tide": {"day": day, "turns": turns, "read_utc": read}, "text": text,
            "update_words": text["swell"] + text["tides"]}


def test_a_tide_height_is_news_once_it_has_moved_a_tenth_of_a_foot():
    """2027-01-02: the departure is re-measured at every reading. Word for
    word the Briefing would have been updated 92 times a day in December."""

    first, kept = bf.settle(None, _tide_build([2.0, 0.8, 1.4]))
    assert kept and first["tide"]["said_m"] == [2.0, 0.8, 1.4]
    # 2 cm: this build's own turns on the page, and no update.
    small, kept = bf.settle(first, _tide_build([2.0, 0.82, 1.42]))
    assert not kept and small["key"] == first["key"] and small["tide"]["turns"][1]["height_m"] == 0.82
    # A turn gone by is the gauge's own, however far it moved.
    gone, kept = bf.settle(first, _tide_build([2.1, 0.8, 1.4]))
    assert not kept
    # Small steps add up against what was last said, kept for another reason or not.
    other, kept = bf.settle(first, _tide_build([2.0, 0.82, 1.42], swell="SW 15 s"))
    assert kept and other["tide"]["said_m"] == [2.0, 0.8, 1.4]
    moved, kept = bf.settle(other, _tide_build([2.0, 0.835, 1.43], swell="SW 15 s"))
    assert kept and moved["announced"] and [c["kind"] for c in moved["changes"]] == ["tide.heights"]
    assert moved["tide"]["said_m"] == [2.0, 0.835, 1.43]
    # A new day is always news.
    day, kept = bf.settle(first, _tide_build([2.0, 0.8, 1.4], day="2027-01-02"))
    assert day["tide"]["said_m"] == [2.0, 0.8, 1.4]

def test_a_bin_mem_cannot_read_is_read_as_the_chain_reads_it():
    """2026-10-27: 25 Oct 00Z holds a bin at 0.11 Hz whose moments MEM
    cannot represent. The chain reads it by NDBC's Fourier form
    (`Spectrum.density`); the status dropped the whole band instead, and
    9 of 225 train lines since 23 Oct had none. Now the band is read whole."""

    from forecast.spreadmethod import mem_sector, shipped
    from forecast.transform import load_spectra

    sp = next(s for s in load_spectra(Path("data/spectra/46232"))
              if s.time == datetime(2026, 10, 25, 0, tzinfo=timezone.utc))
    assert bf.band_energy(sp, [0.085, 0.38], [233, 295]) > 0
    # The Fourier share is a share: the two halves of the circle make one,
    # and on a bin MEM can read the two methods agree on its broad sector.
    vals = (0.6, 0.4, 250.0, 250.0)
    assert abs(bf.fourier_sector(shipped(*vals), [0, 180]) + bf.fourier_sector(shipped(*vals), [180, 360]) - 1) < 0.02
    assert abs(bf.fourier_sector(shipped(*vals), [200, 300]) - mem_sector(*vals, 200.0, 300.0)) < 0.05


def test_the_offshore_lines_read_an_unrepresentable_bin_as_the_train_status_does():
    """2026-11-10 (owner's call, for consistency): Tanner Bank's offshore
    lines read a bin MEM cannot represent by Fourier, as the train status
    does, where `upstreamlag.band_energy` -- kept so for BRIEFING §43's
    report -- drops the whole reading. 46047 at 30 Aug 04:20Z: 9.09 s (r1
    0.89, r2 0.81) is unrealisable, poles 1.0073 and 1.0681."""

    from forecast import upstreamlag as ul
    from forecast.transform import load_spectra

    sp = next(s for s in load_spectra(Path("data/spectra/46047"))
              if s.time == datetime(2026, 8, 30, 4, 20, tzinfo=timezone.utc)).with_spread("mem")
    west = ul.SECTORS["west"]
    assert ul.band_energy(sp, (8.0, 10.0), west) is None                 # the report drops it
    assert bf.offshore_energy(sp, (8.0, 10.0), west) > 0                  # the Briefing reads it
    # Where every bin is MEM's, the two are the same number.
    assert bf.offshore_energy(sp, (10.0, 12.0), west) == pytest.approx(
        ul.band_energy(sp, (10.0, 12.0), west), rel=1e-12)
    # And the series has that stamp, where the report's has a gap.
    stamps = [t for t, _ in bf.offshore_series([sp], (8.0, 10.0), west)]
    assert stamps == [sp.time] and ul.series([sp], (8.0, 10.0), west) == []


# ------------------------------------------------------------------ water quality

def _beach_water(tmp_path, *, read="2026-10-30T01:23:01Z", current=None, events=(), samples=None):
    """data/beach_water as collector.beachwater writes it."""
    from collector import beachwater as bw

    root = tmp_path / "beach_water"
    (root / "samples").mkdir(parents=True)
    current = current or {st: {"priority": "", "status": "Open"} for st in ("EH-060", "EH-050", "IB-079")}
    (root / "state.json").write_text(json.dumps({"last_fetch_utc": read, "last_ok_utc": read, "current": current}))
    with (root / "events.csv").open("w") as fh:
        w = bw.csv.DictWriter(fh, fieldnames=bw.EVENT_FIELDS)
        w.writeheader()
        for st, kind, issued, lifted, seen in events:
            w.writerow({"station": st, "event_type": kind, "issued_utc": issued, "lifted_utc": lifted,
                        "distance": "", "indicator": "", "reason": "", "public_notification": "",
                        "first_seen_utc": seen})
    for st, rows in (samples or {}).items():
        with (root / "samples" / f"{st}.csv").open("w") as fh:
            w = bw.csv.DictWriter(fh, fieldnames=bw.SAMPLE_FIELDS)
            w.writeheader()
            for sid, date, param, method, q, result, units, seen in rows:
                w.writerow({"sample_id": sid, "sample_date": date, "sample_time": "06:28:00", "parameter": param,
                            "method": method, "qualifier": q, "result": result, "units": units,
                            "comments": "", "first_seen_utc": seen})


def test_water_quality_is_none_before_the_first_collection(tmp_path):
    assert bf.water_quality_story(tmp_path, _at("2026-10-30T02:00:00Z")) is None


def test_water_quality_reads_each_breaks_status_newest_sample_and_open_since(tmp_path):
    _beach_water(tmp_path, events=[
        ("EH-060", "Closure", "2026-10-15T22:46:00Z", "2026-10-28T23:37:00Z", "2026-10-30T01:23:01Z")],
        samples={"EH-060": [
            ("7787", "2026-10-28", "Enterococcus", "ddPCR", "=", "1379", "Copies/100ml", "2026-10-30T01:23:01Z"),
            ("7790", "2026-10-28", "Total Coliforms", "MTF", "=", "40", "MPN/100ml", "2026-10-30T01:23:01Z"),
            ("7671", "2026-10-27", "Enterococcus", "ddPCR", "=", "2000", "Copies/100ml", "2026-10-30T01:23:01Z")]})
    got = bf.water_quality_story(tmp_path, _at("2026-10-30T02:00:00Z"))
    assert got["fresh"] and [b["id"] for b in got["breaks"]] == ["coronado_north", "coronado_center",
                                                                "coronado_south"]
    north = got["breaks"][0]
    assert north["status"] == "Open" and north["event"] is None
    assert north["open_since_utc"] == "2026-10-28T23:37:00Z"
    assert north["sample"]["date"] == "2026-10-28"
    assert [r["parameter"] for r in north["sample"]["results"]] == ["Enterococcus", "Total Coliforms"]
    assert got["breaks"][1]["sample"] is None


def test_glorietta_bay_is_the_last_row_once_read_and_its_arrival_is_no_update(tmp_path):
    """Owner's request, 2026-12-24. Until the collector has read it the row
    is not there, so the first status is not a status that changed."""
    three = {st: {"priority": "", "status": "Open"} for st in ("EH-060", "EH-050", "IB-079")}
    at = _at("2026-10-30T02:00:00Z")
    _beach_water(tmp_path / "a", current=three)
    before = bf.water_quality_story(tmp_path / "a", at)
    assert [b["station"] for b in before["breaks"]] == ["EH-060", "EH-050", "IB-079"]
    _beach_water(tmp_path / "b", current={**three, "EH-080": {
        "priority": "2", "status": "Advisory",
        "event": {"type": "Advisory", "issued_utc": "2026-10-29T18:00:00Z", "lifted_utc": None}}}, samples={"EH-080": [
            ("8001", "2026-10-26", "Enterococcus", "ddPCR", "=", "310", "Copies/100ml", "2026-10-27T21:00:00Z")]})
    after = bf.water_quality_story(tmp_path / "b", at)
    bay = after["breaks"][3]
    assert (bay["id"], bay["name"], bay["status"]) == ("glorietta_bay", "Glorietta Bay", "Advisory")
    assert bay["event"]["issued_utc"] == "2026-10-29T18:00:00Z" and bay["sample"]["date"] == "2026-10-26"
    kinds = {c["kind"] for c in bf._water_changes(before, after)}
    assert kinds == {"water.sample"} and not kinds & set(bf.SHOWN)


def test_a_station_carries_the_countys_position_or_none(tmp_path):
    """For the map (2026-12-24). A state written before positions were read
    has none, and the page lists the lines; it is never filled in."""
    _beach_water(tmp_path)
    at = _at("2026-10-30T02:00:00Z")
    assert [b["at"] for b in bf.water_quality_story(tmp_path, at)["breaks"]] == [None] * 3
    path = tmp_path / "beach_water" / "state.json"
    path.write_text(json.dumps({**json.loads(path.read_text()), "positions": {"EH-050": [32.68184, -117.18526]}}))
    before = bf.water_quality_story(tmp_path, at)
    assert [b["at"] for b in before["breaks"]] == [None, [32.68184, -117.18526], None]
    path.write_text(json.dumps({**json.loads(path.read_text()), "positions": {}}))
    after = bf.water_quality_story(tmp_path, at)
    assert bf._water_changes(before, after) == []                       # a position is no news


def test_an_advisory_carries_the_posting_the_collector_read_as_in_force(tmp_path):
    """Owner's report, 2026-12-24: North under an Advisory with no "since".
    The county listed it twice, lifted and still open; the archive's two rows
    read as one advisory lifted, so the story takes the collector's word."""
    event = {"type": "Advisory", "issued_utc": "2026-12-23T18:41:00Z", "lifted_utc": None}
    rows = [("EH-060", "Advisory", "2026-12-23T18:41:00Z", "", "2026-12-23T19:16:47Z"),
            ("EH-060", "Advisory", "2026-12-23T18:41:00Z", "2026-12-23T21:08:55Z", "2026-12-23T21:17:17Z")]
    _beach_water(tmp_path, read="2026-12-24T02:15:58Z", events=rows,
                 current={"EH-060": {"priority": "2", "status": "Advisory", "event": event}})
    north = bf.water_quality_story(tmp_path, _at("2026-12-24T02:17:00Z"))["breaks"][0]
    assert north["status"] == "Advisory" and north["event"] == event
    # Read too long ago, neither the status nor its event is said.
    north = bf.water_quality_story(tmp_path, _at("2026-12-24T06:00:00Z"))["breaks"][0]
    assert north["status"] is None and north["event"] is None


def test_a_status_read_too_long_ago_is_withheld_and_a_sample_is_not(tmp_path):
    _beach_water(tmp_path, read="2026-10-30T01:23:01Z", samples={"IB-079": [
        ("7953", "2026-10-29", "Enterococcus", "ddPCR", "=", "1150", "Copies/100ml", "2026-10-29T22:00:00Z")]})
    later = _at("2026-10-30T01:23:01Z") + timedelta(hours=bf.WQ_FRESH_H, minutes=1)
    got = bf.water_quality_story(tmp_path, later)
    assert not got["fresh"] and all(b["status"] is None for b in got["breaks"])
    assert got["breaks"][2]["sample"]["results"][0]["result"] == "1150"


def test_a_sample_not_yet_seen_at_the_moment_is_not_read(tmp_path):
    _beach_water(tmp_path, samples={"IB-079": [
        ("7953", "2026-10-29", "Enterococcus", "ddPCR", "=", "1150", "Copies/100ml", "2026-10-29T22:00:00Z"),
        ("7999", "2026-10-30", "Enterococcus", "ddPCR", "=", "300", "Copies/100ml", "2026-10-30T22:00:00Z")]})
    got = bf.water_quality_story(tmp_path, _at("2026-10-30T02:00:00Z"))
    assert got["breaks"][2]["sample"]["date"] == "2026-10-29"


def test_a_result_the_county_corrects_is_shown_corrected_from_when_it_was(tmp_path):
    """Owner's request, 2026-12-24: Center's of 22 Dec was 4,436 and then
    3,315, and the line under the map read "down from 4,436"."""
    row = lambda sid, day, x, seen: (sid, day, "Enterococcus", "ddPCR", "=", x, "Copies/100ml", seen)
    _beach_water(tmp_path, samples={"EH-050": [
        row("10956", "2026-12-22", "4436", "2026-12-23T00:46:05Z"),
        row("10963", "2026-12-23", "949", "2026-12-24T01:15:54Z"),
        row("10956", "2026-12-22", "3315", "2026-12-24T06:00:00Z"),
        row("10963", "2026-12-23", "8000", "2026-12-24T09:00:00Z")]})
    center = lambda at: bf.water_quality_story(tmp_path, _at(at))["breaks"][1]["sample"]
    said = lambda s: (s["results"][0]["result"], len(s["results"]), s["previous"]["result"], s["change"])
    assert said(center("2026-12-24T05:00:00Z")) == ("949", 1, "4436", "down")
    assert said(center("2026-12-24T07:00:00Z")) == ("949", 1, "3315", "down")
    assert said(center("2026-12-24T10:00:00Z")) == ("8000", 1, "3315", "up")
    # Never compared with its own first value, which has no day before it.
    assert center("2026-12-23T12:00:00Z")["previous"] is None


def test_a_samples_change_is_steady_within_the_ratio_either_side():
    row = lambda q, x: {"qualifier": q, "result": str(x)}
    assert bf.wq_change(row("=", 1379), None) is None
    assert bf.wq_change(row("=", 1379), row("=", 2000)) == "steady"      # x0.69
    assert bf.wq_change(row("=", 1150), row("=", 420)) == "up"           # x2.7
    assert bf.wq_change(row("=", 590), row("=", 14410)) == "down"
    r = bf.WQ_STEADY_RATIO
    assert bf.wq_change(row("=", 100 * r), row("=", 100)) == "up"
    assert bf.wq_change(row("=", 100 * r * 0.99), row("=", 100)) == "steady"


def test_a_result_below_the_limit_is_a_change_only_past_the_ratio():
    row = lambda q, x: {"qualifier": q, "result": str(x)}
    assert bf.wq_change(row("<", 195), row("=", 420)) == "down"          # at most 195, from 420
    assert bf.wq_change(row("<", 195), row("=", 250)) is None            # could be either
    assert bf.wq_change(row("=", 1150), row("<", 195)) == "up"
    assert bf.wq_change(row("=", 250), row("<", 195)) is None
    assert bf.wq_change(row("<", 195), row("<", 195)) == "steady"
    assert bf.wq_change(row(">", 24196), row("=", 100)) is None


def test_the_sample_carries_its_lead_its_change_and_when_it_was_first_read(tmp_path):
    _beach_water(tmp_path, samples={"EH-060": [
        ("7671", "2026-10-27", "Enterococcus", "ddPCR", "=", "2000", "Copies/100ml", "2026-10-27T21:00:00Z"),
        ("7680", "2026-10-28", "Enterococcus", "Enterolert", "<", "10", "MPN/100ml", "2026-10-28T23:10:00Z"),
        ("7787", "2026-10-28", "Enterococcus", "ddPCR", "=", "1379", "Copies/100ml", "2026-10-28T20:32:00Z")]})
    s = bf.water_quality_story(tmp_path, _at("2026-10-30T02:00:00Z"))["breaks"][0]["sample"]
    assert s["results"][s["lead"]]["method"] == "ddPCR"
    assert s["results"][s["lead"]]["first_seen_utc"] == "2026-10-28T20:32:00Z"
    assert s["change"] == "steady" and s["previous"]["result"] == "2000"

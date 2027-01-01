"""The LIVE Briefing's wording, rendered by the page's own code
(docs/briefing_wording.md, docs/briefing_sentences.md). Pins the docs to the
page, and the claims the formula exists to get right."""

import json
import re
import shutil

import pytest

from forecast import briefingwording

pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")


@pytest.fixture(scope="module")
def cases():
    return briefingwording.render()


def test_the_doc_is_what_the_page_prints(cases):
    doc = briefingwording.DOC.read_text(encoding="utf-8")
    assert briefingwording.build(doc, cases) == doc, \
        "docs/briefing_wording.md is out of date: run python -m forecast.briefingwording"


def test_the_sentence_list_is_what_the_page_prints(cases):
    assert briefingwording.SENTENCES.read_text(encoding="utf-8") == briefingwording.sentences(cases), \
        "docs/briefing_sentences.md is out of date: run python -m forecast.briefingwording"


def _all(got):
    """The page's own words: NWS's alerts are NWS's names, quoted with their
    tag, so a "Rip Current Statement" is NWS calling it that."""
    return " ".join([got["line"] or ""] + got["swell"] + got["conditions"] + got["tides"] + got["water_quality"])


def test_the_line_names_the_update_and_no_condition(cases):
    assert cases["Q1"]["line"] == "Briefing updated · 7:16 AM"
    assert cases["Y1"]["line"] == "Briefing updated · Oct 21, 12:06 PM"
    for got in cases.values():
        assert not got["line"] or (" ft" not in got["line"] and "°" not in got["line"])


def _line(start):
    """A line case's id by the start of its description."""
    (cid,) = [c[0] for c in briefingwording.LINE_CASES if c[1].startswith(start)]
    return cid


def test_one_phrase_per_thing_that_changed(cases):
    """Owner's requests and choices, 2026-11-02: a thing's changes as one
    phrase, alike changes sharing their words by "&", and an alert's
    hand-over eased or raised, every other alert as it was."""
    said = lambda start: cases[_line(start)]["line"].removeprefix("Briefing ").removesuffix(" · 7:16 AM")
    assert said("a train's point moved and its status changed") == "SSW now SW holding"
    assert said("a train's shift and its status, with another") == "SSW now SW holding, W holding"
    assert said("two trains' status alike") == "SW & W holding"
    assert said("a new train and two dropped") == "new SSW, SW & WSW dropped"
    assert said("two new trains") == "new WSW & SW"
    assert said("an offshore swell's next band and its trend") == "W offshore now 12–14 s peaking"
    assert said("an alert ending as a lower") == "alert eased"
    assert said("an alert ending as a higher") == "alert raised"
    assert said("a Watch ending as an Advisory") == "alert changed"
    assert said("a hand-over beside another hazard") == "alert eased, new alert"
    assert said("an alert ended") == "alert ended" and said("an NWS alert starts") == "new alert"


def test_a_change_too_long_for_the_line_never_leaves_it_empty(cases):
    """Owner's request, 2026-11-02, after "Briefing …" sat over "…SW now SSW
    at 15.4 s building": a shorter change moves ahead of it, and with none,
    it starts on the line and breaks at a space, never after "now" or "at"."""
    ahead = cases[_line("a first change too long for the line")]
    assert ahead["line"] == "Briefing tide height,\u2026 · 7:16 AM"
    assert ahead["cont"] == "\u2026SW now SSW at 15.4 s building"
    broken = cases[_line("one change too long for the line")]
    assert broken["line"] == "Briefing SW now SSW\u2026 · 7:16 AM"
    assert broken["cont"] == "\u2026at 15.4 s building"
    # Its only break after a joining word: taken rather than an empty line
    # (owner's call, same day).
    only = cases[_line("one change whose only break")]
    assert only["line"] == "Briefing new\u2026 · 7:16 AM" and only["cont"] == "\u2026alert"


def test_a_line_too_long_breaks_off_and_carries_on_in_the_open_fold(cases):
    """Owner's design, 2026-11-02: the ellipsis closed up to its comma, the
    rest the open fold's first line; nothing carried on when it all fits."""
    full, short = _line("the surf up, a new train and a new offshore swell"), _line("the same three, with room for 10")
    assert cases[short]["line"] == "Briefing surf up,\u2026 · 7:16 AM"
    assert cases[short]["cont"] == "\u2026new SW, new W offshore"
    assert cases[full]["cont"] is None and "+" not in " ".join(c["line"] for c in cases.values() if c["line"])


def test_the_swell_reads_as_the_owner_wrote_it(cases):
    """Owner's wording and calls, 2026-10-23: the beach's range, a line a
    train with its own status, then what Tanner Bank holds, each opening on
    its point, its trend said as offshore's (owner's wording, 2026-10-24)."""
    assert cases["Q1"]["swell"] == ["3–4 ft (0.9–1.2 m).", "SSW at 13.3 s, holding."]
    assert cases["B1"]["swell"][2:] == ["W 10–12 s, building offshore; due at Point Loma South "
                                        "around 1:32 PM, and at the breaks 39–53 min later."]


def test_each_swell_offshore_is_its_own_line_with_its_due_time(cases):
    """Owner's calls, 2026-10-24: no "first", and no "arriving since": a
    swell offshore is said only while a band of it is still to reach the
    breaks (the build decides, `briefing.next_band`)."""
    assert cases["C1"]["swell"][2] == ("NW 14–17 s, fading offshore; due at Point Loma South from around 9:50 AM, "
                                       "and at the breaks 39–53 min later.")
    assert cases["C1"]["swell"][3].endswith("s, building offshore; due at Point Loma South around 1:32 PM, "
                                            "and at the breaks 39–53 min later.")
    assert not any("arriving" in line or " first" in line for case in cases.values() for line in case["swell"])


def test_north_west_says_from_around_only_where_the_archive_puts_it_late(cases):
    """Owner's call, 2026-12-31: at 8–10 s the archive does not put NW swell
    late (docs/upstream_lag.md §3c), so its line says "around", as west's."""
    assert cases["C2"]["swell"][2].startswith("NW 8–10 s, peaking offshore; due at Point Loma South around ")
    assert "from around" in cases["C1"]["swell"][2]


def test_a_mix_is_a_line_a_train_each_with_its_own_status(cases):
    """Owner's calls, 2026-10-23: every swell train at half the lead's height
    or more, from any point, a line each."""
    assert cases["M1"]["swell"] == ["3–4 ft (0.9–1.2 m).", "SSW at 15.4 s, fading.",
                                    "SSW at 14.3 s, holding.", "W at 10.0 s, building."]


def test_the_range_spans_all_three_breaks_and_the_heading_and_period_are_the_biggest_breaks(cases):
    # 2.4 / 3.3 / 4.3 ft: the top to the nearest foot, a "+" when that
    # rounded it down (`feetRange`, owner's call, 2026-12-19; "2–5" before).
    assert cases["B1"]["swell"][:2] == ["2–4+ ft (0.6–1.2+ m).", "S at 18.2 s, building."]


def test_a_lead_train_with_no_heading_drops_its_slot(cases):
    assert cases["H1"]["swell"] == ["3–4 ft (0.9–1.2 m).", "At 13.3 s."]


def test_a_dark_buoy_says_so_and_nothing_else(cases):
    assert cases["D1"]["swell"] == ["No spectrum from NDBC 46232 since Oct 21, 3:00 PM."]


def test_the_weathers_rain_is_what_falls_or_what_last_fell(cases):
    """Owner's wording, 2027-01-01 (the short of two mocked)."""
    says = {c: cases[c]["conditions"][-1].split(". ", 1)[1] for c in ("Q1", "B1", "C1", *(f"V{k}" for k in range(1, 9)))}
    assert says == {
        "Q1": "No rain since Oct 13.",
        "B1": "It is raining lightly, 0.11 in (2.8 mm) over the past day, 0.03 (0.8) of it in the past hour.",
        "C1": "0.24 in (6.1 mm) of rain fell in the past day, the last before 4 AM.",
        "V1": "It is raining hard, 0.43 in (10.9 mm) over the past hour.",
        "V2": "It is drizzling, too little to measure so far.",
        "V3": "It is raining, after 0.06 in (1.5 mm) over the past day.",
        "V4": "0.02 in (0.5 mm) of rain fell in the past day, the last in the past hour.",
        "V5": "A trace of rain fell in the past day, the last before 9 PM yesterday.",
        "V6": "No rain in the past 30 days.", "V7": "No rain since Oct 13.", "V8": "No rain since Oct 13."}


def test_the_conditions_are_a_sentence_for_the_water_and_a_line_for_the_weather(cases):
    """The water's sentence (owner's request, 2026-12-27), then the weather's
    (2027-01-01): a part with no reading drops, and its joining words."""
    assert cases["Q1"]["conditions"] == ["The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore, "
                                         "down 2 °F (0.9 °C) in the past week after holding steady the week before. "
                                         "Coronado's shark buoys are out of the water, as of Oct 15.",
                                         "The air is 61 °F (16 °C) with 88% humidity, 2 °F (1.1 °C) cooler than yesterday, "
                                         "and the pressure is steady. No rain since Oct 13."]
    first = {c: cases[c]["conditions"][-1].split(". ", 1)[0] for c in ("B1", "C1", "V1", "V4", "V6", "V7", "V8")}
    assert first["B1"].endswith("and the pressure is falling") and first["C1"].endswith("and the pressure is rising")
    assert ", 2 °F (1.1 °C) cooler and more humid than yesterday," in first["V1"]
    assert "humidity, about the same as yesterday, and" in first["V4"]
    assert ", 22 °F (12.2 °C) warmer and drier than yesterday," in first["V6"]
    assert first["V7"] == "The air is 61 °F (16 °C) with 88% humidity" and first["V8"] == "The pressure is steady"


def test_the_tides_are_the_days_turns_am_and_pm(cases):
    assert cases["Q1"]["tides"] == ["AM low 0.7 ft (0.21 m) at 3:15 AM", "AM high 5.3 ft (1.62 m) at 9:32 AM",
                                    "PM low 1.8 ft (0.55 m) at 3:48 PM", "PM high 6.3 ft (1.92 m) at 10:05 PM"]
    assert cases["K1"]["tides"][0] == "AM low −0.7 ft (−0.21 m) at 6:40 AM"


def test_a_missing_reading_drops_its_line(cases):
    assert cases["K1"]["conditions"] == []


def test_every_number_is_imperial_first(cases):
    for cid, got in cases.items():
        text = _all(got)
        for ft in re.findall(r"(−?\d+\.\d) ft \((−?\d+\.\d\d) m\)", text):
            assert abs(float(ft[0].replace("−", "-")) / 3.28084 - float(ft[1].replace("−", "-"))) < 0.06, cid
        for by, f, c, than in re.findall(r"((?:up|down|warming|cooling) )?(\d+) °F \((\d+(?:\.\d)?) °C\)( (?:warmer|cooler))?", text):
            assert abs((float(f) - (0 if by or than else 32)) * 5 / 9 - float(c)) < 0.6, cid    # a change, or a reading


def test_nothing_is_called_safe_or_dangerous(cases):
    for got in cases.values():
        text = _all(got).lower()
        for word in ("safe", "danger", "hazard", "rip", "accurate", "mellow", "pumping"):
            assert word not in text, word


def test_the_model_never_appears(cases):
    for got in cases.values():
        text = _all(got)
        assert "GFS" not in text and "model" not in text.lower() and "ensemble" not in text.lower()


def test_nothing_built_draws_no_fold(cases):
    assert cases["X1"] == {"line": None, "alerts": [], "swell": [], "conditions": [], "tides": [],
                           "water_quality": [], "water_says": []}


def test_nws_alerts_are_the_top_line_by_nws_name_and_end(cases):
    assert cases["A1"]["alerts"] == ["Coastal Flood Warning until 2 PM Sun", "Small Craft Advisory in effect"]
    # None anywhere else, and one that ended by the reader's clock drops.
    assert all(not got["alerts"] for cid, got in cases.items() if cid not in ("A1", "A2"))
    assert "High Surf Advisory" not in " ".join(cases["A1"]["alerts"])


def test_one_issued_to_start_later_says_from_when(cases):
    """Owner's call, 2026-11-25: the Briefing lists an alert issued that
    starts after its build, from when, after those in force."""
    assert cases["A2"]["alerts"] == ["Coastal Flood Warning until 2 PM Sun",
                                     "High Surf Advisory from 1 PM Thu until 4 AM Sat"]


def test_an_alert_is_an_update():
    from forecast import briefing

    quiet = briefing.with_text(briefingwording.QUIET)
    alerted = briefing.with_text({**briefingwording.QUIET, "alerts": [briefingwording.COASTAL_FLOOD]})
    assert alerted["update_words"][0] == "Coastal Flood Warning until 2 PM Sun"
    assert alerted["update_words"][1:] == quiet["update_words"]
    # A changed end is new words; the same alert re-sent is not.
    moved = {**briefingwording.COASTAL_FLOOD, "ends_utc": "2026-10-25T23:00:00Z"}
    assert briefing.with_text({**briefingwording.QUIET, "alerts": [moved]})["update_words"] != alerted["update_words"]
    resent = {**briefingwording.COASTAL_FLOOD, "id": "urn:oid:2.49.0.1.840.0.other.001.1"}
    assert briefing.with_text({**briefingwording.QUIET, "alerts": [resent]})["update_words"] == alerted["update_words"]


def test_water_quality_is_a_row_a_station_its_status_then_its_newest_sample(cases):
    """Two lines (owner's call, 2026-10-30): the status, then the sample
    with no "Enterococcus", its arrow's word kept for the record."""
    assert cases["Q1"]["water_quality"] == [
        "North Open; 1,379 copies/100 mL on Oct 21, steady",
        "Center Open; 793 copies/100 mL on Oct 21, up",
        "South Open; <195 copies/100 mL on Oct 22, down",         # "<" kept, "=" dropped
        "Glorietta Open; 310 copies/100 mL on Oct 19, steady"]    # the bay's, after the breaks


def test_an_advisory_says_the_countys_end_and_a_closure_with_none_says_none(cases):
    assert cases["R1"]["water_quality"][0] == "North Advisory until 11 AM Sat; 1,379 copies/100 mL on Oct 21, steady"
    south = cases["Z1"]["water_quality"][2]
    assert south.startswith("South Closed; ") and "until" not in south


def test_a_day_of_several_results_leads_with_the_one_the_story_picked(cases):
    north, center = cases["Z1"]["water_quality"][:2]
    assert north == "North Open; 2,957 copies/100 mL on Oct 20"           # no previous sample: no arrow
    assert center == "Center Open; no sample yet"


def test_a_status_read_too_long_ago_is_not_said_and_when_it_was_read_is(cases):
    for row in cases["S1"]["water_quality"]:
        assert "Open" not in row and "Status not read since 2:35 AM" in row and "copies/100 mL on" in row


def test_a_tapped_stations_line_is_in_the_owners_words(cases):
    """2026-12-24: the reading, then since when and when it was sampled, then
    the station, the test and whose it is."""
    north, center, south, bay = cases["Q1"]["water_says"]
    assert center == ("Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. "
                      "Status since Oct 20, 4:49 PM, sampled at 6:49 AM. "
                      "Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.")
    assert "about the same as 1,187 on Oct 20." in north and "with <195 copies/100 mL on Oct 22, down from 631" in south
    assert " Sampled at 8:20 AM. Glorietta Bay (EH-080), " in bay          # no "since" known: none said
    assert cases["R1"]["water_says"][0].startswith("North is under an Advisory until 11 AM Sat, with 1,379 ")
    north, center, south, _ = cases["Z1"]["water_says"]
    assert north.startswith("North is Open, with 2,957 copies/100 mL on Oct 20. ")      # no sample before it: no turn
    assert center == ("Center is Open, with no sample yet. Status since Oct 20, 4:49 PM. "
                      "Coronado Main Lifeguard Tower (EH-050), County of San Diego DEHQ.")
    assert south.startswith("South is Closed, with ") and "until" not in south
    for line in cases["S1"]["water_says"]:
        assert "\u2019s status has not been read since 2:35 AM; its newest sample had " in line
        assert "Open" not in line and "Status since" not in line
    warned = {**briefingwording.QUIET, "water_quality": briefingwording._water(**{
        briefingwording.N: {"status": "Warning", "event": briefingwording.RAIN, "open_since_utc": None}})}
    assert says(warned)[0].startswith("North is under a Warning until 11 AM Sat, with ")


def says(built):
    got = briefingwording._node(briefingwording.code(briefingwording.PAGE.read_text(encoding="utf-8"))
                                + briefingwording.TEXT + f"""
const B = {json.dumps({**built, "updated_utc": built["built_utc"], "key": built["built_utc"]})};
console.log(JSON.stringify(words(B, Date.parse(B.built_utc))));
""")
    return got["water_says"]


def test_the_maps_line_is_not_kept_in_the_record():
    """The record's words are the rows', so the map was no update."""
    assert "water_says" not in briefingwording.render_issue(briefingwording.QUIET)


def test_water_quality_words_are_an_update():
    from forecast import briefing

    quiet = briefing.with_text(briefingwording.QUIET)
    rain = briefing.with_text(next(b for cid, _, b in briefingwording.CASES if cid == "R1"))
    assert quiet["update_words"][-4:] == quiet["text"]["water_quality"]
    assert rain["update_words"] != quiet["update_words"]


def test_one_build_renders_for_the_record():
    got = briefingwording.render_issue(briefingwording.QUIET)
    assert got["line"] is None and got["swell"] and got["tides"]

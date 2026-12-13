"""The wind-regime chain: METAR history, the two NWS labels, and the rules.

Fixtures only. What these pin is what would otherwise be found in the data:
IEM's own rows are not the station's reports, a regime keyword is a word and
not a substring, a correction's heading still places its product in time, a
warning's direction comes from its own segment, and the classifier reads a
missing quantity as missing (BRIEFING §65).
"""

from __future__ import annotations

import csv
import json
from datetime import date, datetime, timezone

import pytest

from collector import afd, metarhistory as mh, vtecwind
from forecast import windregime as wr

UTC = timezone.utc


# ------------------------------------------------------------ METAR history

LISTING = "\n".join([
    "station,valid,metar",
    "SAN,2021-01-01 00:00,METAR SAN 010000Z AUTO 33007KT 17/08 RMK AO2 SLP131 T01670083 IEM_GHCNH",
    "SAN,2021-01-01 00:05,KSAN 010005Z AUTO 33007KT 10SM CLR 17/08 A2993 RMK AO2 MADISHF",
    "SAN,2021-01-01 00:51,KSAN 010051Z 33007KT 10SM FEW050 16/08 A2993 RMK AO2 SLP131 T01610083",
    "SAN,2021-01-01 01:20,SPECI KSAN 010120Z VRB03KT 10SM CLR 16/08 A2993 RMK AO2",
    "SAN,2021-01-01 01:51,KSAN 010151Z 00000KT 10SM CLR 15/08 A2994 RMK AO2 SLP135",
    "SAN,2021-01-01 02:51,KSAN 010251Z 25012G22KT 10SM CLR 15/08 A2994 RMK AO2 SLP135",
    "SAN,2021-01-01 03:51,KLAX 010351Z 25012KT 10SM CLR 15/08 A2994 RMK AO2 SLP135",
]) + "\n"


class TestMetarHistory:
    def test_iems_own_rows_and_another_stations_are_dropped_and_counted(self):
        rows, dropped = mh.parse(LISTING, "KSAN", seen_at="2026-12-10T00:00:00Z")
        assert [r["observed_utc"] for r in rows] == [
            "2021-01-01T00:51:00Z", "2021-01-01T01:20:00Z",
            "2021-01-01T01:51:00Z", "2021-01-01T02:51:00Z"]
        assert dropped == {"IEM_GHCNH": 1, "MADISHF": 1, "another id": 1}

    def test_wind_is_stored_as_the_live_collector_stores_it(self):
        assert mh.parse_wind("KSAN 010051Z 33007KT 10SM") == {
            "wind_from_deg": "330", "wind_kt": "7", "gust_kt": "", "variable": ""}
        assert mh.parse_wind("KSAN 010120Z VRB03KT 10SM")["variable"] == "1"
        assert mh.parse_wind("KSAN 010120Z VRB03KT 10SM")["wind_from_deg"] == ""
        assert mh.parse_wind("KSAN 010151Z 00000KT 10SM")["wind_kt"] == "0"
        assert mh.parse_wind("KSAN 010251Z 25012G22KT")["gust_kt"] == "22"
        missing = mh.parse_wind("KSAN 010251Z /////KT 10SM")
        assert missing == {"wind_from_deg": "", "wind_kt": "", "gust_kt": "", "variable": ""}
        # A remark's wind (peak wind) is not the report's wind.
        assert mh.parse_wind("KSAN 010251Z 10SM RMK PK WND 25030/0215")["wind_kt"] == ""

    def test_a_rerun_stores_nothing_twice_and_keeps_time_order(self, tmp_path):
        calls = []

        def fetcher(url):
            calls.append(url)
            return LISTING

        first = mh.collect("KSAN", date(2021, 1, 1), date(2021, 1, 2), tmp_path,
                           pause=0, fetcher=fetcher, sleep=lambda s: None)
        again = mh.collect("KSAN", date(2021, 1, 1), date(2021, 1, 2), tmp_path,
                           pause=0, fetcher=fetcher, sleep=lambda s: None)
        assert (first.added, again.added) == (4, 0)
        with mh.history_path(tmp_path, "KSAN").open() as fh:
            stamps = [r["observed_utc"] for r in csv.DictReader(fh)]
        assert stamps == sorted(stamps) and len(stamps) == 4
        assert "report_type=3&report_type=4" in calls[0] and "network=CA_ASOS" in calls[0]

    def test_a_rate_limit_is_retried_and_a_bad_listing_is_an_error(self, tmp_path):
        replies = iter([mh.RateLimited("Too many requests"), LISTING])

        def fetcher(url):
            r = next(replies)
            if isinstance(r, Exception):
                raise r
            return r

        ok = mh.collect("KSAN", date(2021, 1, 1), date(2021, 1, 2), tmp_path,
                        pause=0, fetcher=fetcher, sleep=lambda s: None)
        assert ok.added == 4 and not ok.error

        def bad(url):
            raise ValueError("not IEM's METAR listing")

        failed = mh.collect("KLAX", date(2021, 1, 1), date(2021, 1, 2), tmp_path,
                            pause=0, fetcher=bad, sleep=lambda s: None)
        assert failed.error and failed.added == 0


# ------------------------------------------------------------ discussions

def _product(header: str, body: str) -> str:
    return f"\x01\n064 \n{header}\nAFDSGX\n\nArea Forecast Discussion\n{body}\n\x03"


AFD_LISTING = _product("FXUS66 KSGX 011947", """
.SYNOPSIS...
Santa Ana winds continue through this afternoon. The contest of
models is moot. A cold front arrives Sunday.

&&

.DISCUSSION...
Areas of west-southwest winds over mountain ridges. Gusty south winds
tonight ahead of the trough. On the front side of the ridge, warm. A
coastal eddy will develop. Currently -12 mb SAN-TPH and -6 mb SAN-DAG.

&&
""") + _product("FXUS66 KSGX 021000 CCA", """
.SYNOPSIS...
Quiet weather with nothing in particular.

&&
""")


class TestDiscussions:
    def test_products_are_placed_in_the_requested_month_including_corrections(self):
        products, unplaced = afd.split_products(AFD_LISTING, date(2025, 12, 1), date(2026, 1, 1))
        assert unplaced == 0
        assert [p.product_id for p in products] == [
            "202512011947-KSGX-FXUS66-AFDSGX", "202512021000-KSGX-FXUS66-AFDSGX-CCA"]
        assert products[0].issued == datetime(2025, 12, 1, 19, 47, tzinfo=UTC)

    def test_a_day_the_window_holds_twice_is_not_placed(self):
        assert afd.issued_at(1, 0, 0, date(2025, 12, 1), date(2026, 1, 2)) is None

    def test_classes_are_words_not_substrings(self):
        assert afd.matches("The contest of models is moot.") == []
        assert afd.matches("Areas of west-southwest winds over mountain ridges.") == []
        assert afd.matches("On the front side of the ridge, warm.") == []
        assert afd.matches("Gusty south winds tonight ahead of the trough.") == ["southerly"]
        assert afd.matches("A cold front arrives Sunday.") == ["front"]
        assert afd.matches("Santa Ana winds continue.") == ["santa_ana"]
        assert afd.matches("A coastal eddy will develop.") == ["eddy"]
        assert "gradient" in afd.matches("Currently -12 mb SAN-TPH and -6 mb SAN-DAG.")

    def test_every_product_is_recorded_even_one_naming_nothing(self, tmp_path):
        products, _ = afd.split_products(AFD_LISTING, date(2025, 12, 1), date(2026, 1, 1))
        assert afd.store(products, tmp_path, seen_at="x") == (2, 5)
        assert afd.store(products, tmp_path, seen_at="y") == (0, 0)
        ppath, spath = afd.year_paths(tmp_path, 2025)
        with ppath.open() as fh:
            kept = {r["product_id"]: r["sentences_kept"] for r in csv.DictReader(fh)}
        assert kept == {"202512011947-KSGX-FXUS66-AFDSGX": "5",
                        "202512021000-KSGX-FXUS66-AFDSGX-CCA": "0"}

    def test_the_label_counts_a_present_sentence_and_knows_its_gaps(self, tmp_path):
        products, _ = afd.split_products(AFD_LISTING, date(2025, 12, 1), date(2026, 1, 1))
        afd.store(products, tmp_path, seen_at="x")
        d = wr.discussions(tmp_path)
        assert d.covered == {date(2025, 12, 1), date(2025, 12, 2)}
        assert d.named["santa_ana"] == {date(2025, 12, 1)}     # "continue"
        assert date(2025, 12, 1) not in d.named["front"]        # "arrives Sunday"
        assert date(2025, 12, 1) in d.named_any["front"]

    def test_santa_ana_as_a_place_or_in_the_products_list_is_not_the_wind(self, tmp_path):
        """Found 2026-12-11: the discussions' list of products in force names
        the zone "Santa Ana Mountains and Foothills", so every Flood Watch
        there named a Santa Ana now -- 30% of the label's days."""
        base = tmp_path / "regime" / "afd"
        base.mkdir(parents=True)
        (base / "2025_products.csv").write_text(
            "product_id,issued_utc,sections,sentences_kept,first_seen_utc\n"
            + "".join(f"P{i},2025-12-0{i}T18:00:00Z,DISCUSSION,1,x\n" for i in (1, 2, 3, 4)),
            encoding="utf-8")
        rows = [
            ("P1", "2025-12-01T18:00:00Z", "SGX WATCHES/WARNINGS/ADVISORIES",
             "Flood Watch from this evening through Wednesday for Santa Ana Mountains and Foothills."),
            ("P2", "2025-12-02T18:00:00Z", "DISCUSSION",
             "Gusts today to 50 mph below the passes and in the Santa Ana Mountains."),
            ("P3", "2025-12-03T18:00:00Z", "DISCUSSION",
             "Santa Ana winds continue today through the Santa Ana Mountains."),
            ("P4", "2025-12-04T18:00:00Z", "DISCUSSION", "Santa Ana winds continue today."),
        ]
        with (base / "2025_sentences.csv").open("w", newline="", encoding="utf-8") as fh:
            out = csv.writer(fh)
            out.writerow(["product_id", "issued_utc", "section", "classes", "sentence"])
            for pid, t, sec, text in rows:
                out.writerow([pid, t, sec, "santa_ana", text])
        d = wr.discussions(tmp_path)
        assert d.named["santa_ana"] == {date(2025, 12, 3), date(2025, 12, 4)}


def _local(y, m, d, h=9):
    return datetime(y, m, d, h, 0, tzinfo=wr.LOCAL)


class TestAboutNow:
    """The discussions' "now" rule (2026-12-13, handoff item 44). The first
    rule passed a sentence with "continue", "today" or "currently" anywhere,
    so forecasts counted as NWS naming a pattern now. Sentences are real ones
    from the hand-read samples (evidence 2026-12-13-regime-now-label)."""

    def test_the_two_forecasts_that_started_it_are_not_now(self):
        s1 = ("This initiates what looks like a prolonged period of offshore flow that will "
              "continue into next week at least.")
        s2 = ("A robust surface high is currently forecast to develop over the Great Basin on "
              "Saturday which would turn the pressure gradient offshore bringing periods of Santa Ana winds.")
        assert wr.PRESENT.search(s1) and wr.PRESENT.search(s2)       # what the first rule did
        assert not wr.about_now(s2, _local(2026, 1, 4, 10), "santa_ana")
        assert not wr.about_now(s1, _local(2026, 1, 6, 13), "offshore")     # "initiates": not yet begun

    def test_santa_ana_winds_expected_today_is_now(self):
        """What the crude future-word strike got wrong."""
        assert wr.about_now("Santa Ana winds expected today.", _local(2024, 3, 14), "santa_ana")
        assert wr.about_now("This will bring very strong and potentially damaging northerly Santa Ana "
                            "winds today.", _local(2024, 3, 14, 4), "santa_ana")

    def test_the_time_nearest_the_class_word_decides(self):
        mixed = ("Increased onshore flow and below average temperatures today will transition to hot "
                 "with Santa Ana winds Wednesday through the end of the week.")
        assert not wr.about_now(mixed, _local(2021, 11, 9), "santa_ana")
        assert wr.about_now("Today and Monday will be warmer on weak Santa Ana winds.",
                            _local(2021, 12, 5, 4), "santa_ana")

    def test_a_span_that_only_ends_later_is_still_now(self):
        assert wr.about_now("Periods of north to northeast Santa Ana winds will continue through Friday.",
                            _local(2025, 1, 8), "santa_ana")
        assert wr.about_now("Weak offshore flow persists into Tuesday.", _local(2025, 12, 14, 2), "offshore")

    def test_the_issuing_days_own_name_is_not_today(self):
        """"Thursday" in a Thursday discussion is most often next week's."""
        assert not wr.about_now("That would bring greater warming on Thursday along with a possible return "
                                "of gusty Santa Ana winds.", _local(2021, 11, 18), "santa_ana")

    def test_each_bullet_has_its_own_time(self):
        s = ("Key Points: *Cooler conditions expected tomorrow, with a small chance of light rain in the "
             "mountains today. *Hot, dry conditions with gusty Santa Ana winds creating critical fire "
             "weather conditions Wed-Fri.")
        assert not wr.about_now(s, _local(2021, 11, 22, 13), "santa_ana")

    def test_currently_about_the_forecast_and_hedges_are_not_now(self):
        assert not wr.about_now("Currently, numerical model guidance indicates about a 30-35 percent chance "
                                "for a moderate Santa Ana event next Wednesday.", _local(2024, 12, 27), "santa_ana")
        assert not wr.about_now("There remains a lot of spread in potential solutions, with the EPS showing "
                                "a much stronger offshore pressure gradient.", _local(2026, 11, 29, 1), "offshore")
        assert not wr.about_now("Offshore flow is not expected to reach the coast, leading to a continuation "
                                "of night and morning low clouds.", _local(2022, 5, 28, 2), "offshore")
        assert wr.about_now("The cold front is currently moving through San Diego County with mostly light "
                            "showers.", _local(2021, 3, 15, 13), "front")

    def test_the_morning_is_the_issuing_days_only_before_noon(self):
        s = "Clearing through the morning as weak offshore flow develops."
        assert wr.about_now(s, _local(2025, 12, 18, 3), "offshore")
        assert not wr.about_now(s, _local(2025, 12, 18, 20), "offshore")

    def test_a_class_word_that_is_not_its_wind_is_struck(self):
        assert not wr.names_wind("Drier southwest flow aloft will put an end to any convection threat.",
                                 "southerly")
        assert wr.names_wind("Gusty south winds tonight ahead of the cold front.", "southerly")
        assert not wr.names_wind("A large south swell from Tropical Storm Marie will continue to produce "
                                 "large surf.", "tropical")
        assert not wr.names_wind("The stratus decks retreat overnight due to the offshore flow aloft.",
                                 "offshore")

    def test_santa_ana_in_a_list_of_places_is_struck_and_the_wind_is_not(self):
        """Found 2026-12-13 in the hand-read sample: 21 distinct sentences."""
        for place in ("Gusts up to 65 mph possible in passes in the Santa Ana, San Bernardino, Riverside, "
                      "and San Diego county mountains.",
                      "across the San Bernardino, Santa Ana and Riverside County mountains",
                      "Key climate locations such as Santa Ana and Riverside",
                      "rainfall has begun to accumulate along the San Bernardino and Santa Ana Mts."):
            assert not wr.names_santa_ana(place), place
        for wind in ("Weak Santa Ana winds will develop on the slopes of the Santa Ana and San Bernardino "
                     "mountains", "gusty, Santa Ana winds in the mountains",
                     "Offshore flow, Santa Ana winds, and dry air will impact the mountains"):
            assert wr.names_santa_ana(wind), wind


# ------------------------------------------------------------ warnings

PRODUCT = """
/O.NEW.KSGX.WI.Y.0001.260108T0400Z-260108T2100Z/
...WIND ADVISORY IN EFFECT FROM 8 PM WEDNESDAY TO 1 PM PST
THURSDAY...

* WHAT...Northeast winds 15 to 30 mph with gusts 40 to 50 mph
  expected.

* WHERE...San Diego County Valleys.
$$
/O.NEW.KSGX.HW.W.0002.260108T0400Z-260108T2100Z/
...HIGH WIND WARNING IN EFFECT...

* WHAT...West winds 30 to 40 mph.

* WHERE...San Diego County Mountains.
$$
/O.NEW.KSGX.FW.W.0003.260108T0400Z-260108T2100Z/
...RED FLAG WARNING FOR GUSTY SANTA ANA WINDS AND LOW HUMIDITY...

* WIND...Northeast 15 to 25 mph with gusts to 45 mph.

* HUMIDITY...5 to 10 percent.
$$
"""


class TestWarnings:
    def test_an_events_text_comes_from_its_own_segment(self):
        head, what = vtecwind.segment_text(PRODUCT, "HW", "W", 2)
        assert head == "HIGH WIND WARNING IN EFFECT" and what == "WHAT...West winds 30 to 40 mph."
        head, what = vtecwind.segment_text(PRODUCT, "FW", "W", 3)
        assert "SANTA ANA" in head and what.startswith("WIND...Northeast")
        assert vtecwind.segment_text(PRODUCT, "WI", "Y", 9) is None

    def test_zones_fold_into_one_event_with_its_widest_span(self):
        listing = json.dumps({"events": [
            {"phenomena": "WI", "significance": "Y", "eventid": 1, "ugc": "CAZ043",
             "issue": "2026-01-08T04:00:00Z", "expire": "2026-01-08T21:00:00Z",
             "product_id": "202601062021-KSGX-WWUS76-NPWSGX"},
            {"phenomena": "WI", "significance": "Y", "eventid": 1, "ugc": "CAZ050",
             "issue": "2026-01-08T02:00:00Z", "expire": "2026-01-09T01:00:00Z",
             "product_id": "202601062021-KSGX-WWUS76-NPWSGX"},
            {"phenomena": "SC", "significance": "Y", "eventid": 4, "ugc": "PZZ750",
             "issue": "2026-01-08T02:00:00Z", "expire": "2026-01-09T01:00:00Z",
             "product_id": "x"}]})
        rows = vtecwind.events(listing, 2026)
        assert len(rows) == 1
        assert rows[0]["zones"] == "CAZ043;CAZ050"
        assert (rows[0]["issue_utc"], rows[0]["expire_utc"]) == ("2026-01-08T02:00:00Z", "2026-01-09T01:00:00Z")

    def test_last_years_event_with_the_same_number_stays_apart(self):
        listing = json.dumps({"events": [
            {"phenomena": "WI", "significance": "Y", "eventid": 24, "ugc": "CAZ043",
             "issue": "2020-12-31T20:00:00Z", "expire": "2021-01-01T20:00:00Z",
             "product_id": "202012311000-KSGX-WWUS76-NPWSGX"},
            {"phenomena": "WI", "significance": "Y", "eventid": 24, "ugc": "CAZ050",
             "issue": "2021-04-14T20:00:00Z", "expire": "2021-04-15T09:00:00Z",
             "product_id": "202104141000-KSGX-WWUS76-NPWSGX"}]})
        rows = vtecwind.events(listing, 2021)
        assert [(r["issue_utc"], r["expire_utc"]) for r in rows] == [
            ("2020-12-31T20:00:00Z", "2021-01-01T20:00:00Z"),
            ("2021-04-14T20:00:00Z", "2021-04-15T09:00:00Z")]

    def test_the_label_reads_direction_from_the_forecasters_words(self):
        mk = lambda text: wr.WarningEvent("k", "WI", datetime(2026, 1, 1, tzinfo=UTC),
                                          datetime(2026, 1, 1, 6, tzinfo=UTC), set(), text)
        assert mk("WHAT...Northeast winds 25 mph").santa_ana
        assert mk("RED FLAG WARNING FOR GUSTY SANTA ANA WINDS").santa_ana
        assert not mk("WHAT...West winds 30 mph").santa_ana
        assert mk("WHAT...West winds 30 mph").onshore
        assert not mk("").santa_ana and not mk("").onshore
        # The zone, not the wind: 21 of the 23 warnings naming "Santa Ana" did so
        # only as a place (found 2026-12-11).
        assert not mk("WHAT...West winds 30 mph in the Santa Ana Mountains").santa_ana
        assert mk("WHAT...West winds 30 mph in the Santa Ana Mountains").onshore
        assert mk("WHAT...Northeast winds 40 mph. WHERE...Santa Ana Mountains").santa_ana


# ------------------------------------------------------------ the rules

class TestReportParsing:
    @pytest.mark.parametrize("raw, hpa", [
        ("KSAN 1 RMK AO2 SLP131", 1013.1), ("KSAN 1 RMK AO2 SLP982", 998.2),
        ("KSAN 1 RMK AO2 SLP499", 1049.9), ("KSAN 1 RMK AO2 SLP500", 950.0),
        ("KSAN 1 RMK AO2 SLPNO", None), ("KSAN 1 A2992", None)])
    def test_sea_level_pressure(self, raw, hpa):
        assert wr.slp_hpa(raw) == hpa

    def test_ceiling_is_the_lowest_broken_layer_and_none_without_one(self):
        assert wr.ceiling_ft("KNZY 1 10SM FEW008 BKN025 OVC033 18/17") == 2500
        assert wr.ceiling_ft("KNZY 1 10SM FEW008 SCT025 18/17") is None
        assert wr.ceiling_ft("KNZY 1 1/4SM VV002 12/12") == 200

    def test_an_hour_takes_its_routine_report_over_a_nearer_special(self):
        mk = lambda h, m, slp: wr.Report(datetime(2026, 1, 1, h, m, tzinfo=UTC), 270, 5, None,
                                         False, 15, 10, slp, None, False)
        hours = wr.by_hour([mk(0, 52, 1013.0), mk(0, 58, None), mk(1, 30, None), mk(2, 45, None)])
        assert hours[datetime(2026, 1, 1, 1, tzinfo=UTC)].at.minute == 52
        assert datetime(2026, 1, 1, 2, tzinfo=UTC) in hours            # 01:30 is 30 min off
        assert datetime(2026, 1, 1, 3, tzinfo=UTC) in hours

    def test_the_live_row_wins_where_both_archives_hold_one(self, tmp_path):
        fields = ["observed_utc", "first_seen_utc", "wind_from_deg", "wind_kt", "gust_kt", "variable", "raw"]
        for path, deg in ((tmp_path / "wind" / "history" / "KNZY.csv", "210"), (tmp_path / "wind" / "KNZY.csv", "310")):
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("w", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=fields)
                w.writeheader()
                w.writerow({"observed_utc": "2026-10-11T04:52:00Z", "wind_from_deg": deg, "wind_kt": "9",
                            "raw": f"KNZY 110452Z {deg}09KT 10SM 18/12 A2990 RMK AO2 SLP120"})
        [r] = wr.station_reports(tmp_path, "KNZY")
        assert r.wind_from == 310 and r.slp == 1012.0


def _hour(local_hour=3, deg=270, kt=8, dew=10.0, tph=None, dag=None, tend=None, coast=(), rain=False):
    from datetime import timedelta
    at = datetime(2026, 7, 1, local_hour, tzinfo=wr.LOCAL).astimezone(UTC)
    rep = lambda d, k: wr.Report(at, d, k, None, False, 20.0, dew, 1013.0, None, rain)
    h = wr.Hour(at=at, knzy=rep(deg, kt), grad_tph=tph, grad_dag=dag, tendency12=tend,
                coast={s: rep(d, 6) for s, d in zip(wr.COAST_NORTH, coast)})
    return h


class TestRules:
    def test_a_missing_gradient_is_not_an_onshore_one(self):
        assert wr.offshore_gradient(_hour()) is None
        assert wr.offshore_gradient(_hour(tph=wr.TIER_OFF_TPH)) is True
        assert wr.offshore_gradient(_hour(tph=0.0, dag=None)) is False

    def test_the_offshore_classes_are_the_tiers(self):
        # Owner's call, 2026-12-13: no F1 threshold of the classifier's own.
        assert wr.classify(_hour(tph=wr.TIER_SA_TPH)) == "santa_ana"
        assert wr.classify(_hour(tph=0.0, dag=wr.TIER_SA_DAG)) == "santa_ana"
        assert wr.classify(_hour(tph=wr.TIER_OFF_TPH)) == "offshore_flow"
        assert wr.classify(_hour(tph=0.0, dag=wr.TIER_OFF_DAG)) == "offshore_flow"
        assert wr.classify(_hour(tph=wr.TIER_OFF_TPH + 0.1, dag=wr.TIER_OFF_DAG + 0.1)) != "offshore_flow"
        assert not hasattr(wr, "SA_TPH") and "santa_ana" not in wr.SWEEPS
        for t in wr.TIERS:
            assert t in wr.REGIMES

    def test_each_rule_on_its_own_case(self):
        assert wr.classify(_hour(tph=-12.0)) == "santa_ana"
        assert wr.classify(_hour(deg=190, kt=15, tend=-4.0)) == "prefrontal"
        assert wr.classify(_hour(deg=190, kt=9, tend=-4.0)) != "prefrontal"
        assert wr.classify(_hour(deg=190, kt=15, tend=None)) != "prefrontal"
        assert wr.classify(_hour(deg=300, kt=15, tend=3.0)) == "postfrontal"
        assert wr.classify(_hour(deg=150, kt=6, dew=21.0)) == "tropical"
        assert wr.classify(_hour(deg=200, kt=4, coast=(180, 170, 250))) == "eddy"
        assert wr.classify(_hour(local_hour=14, deg=200, kt=4, coast=(180, 170, 250))) != "eddy"
        assert wr.classify(_hour(deg=200, kt=4, coast=(180, 170, 250), tend=-3.0)) != "eddy"
        assert wr.classify(_hour(deg=200, kt=4, coast=(180, 170, 250), rain=True)) != "eddy"
        assert wr.classify(_hour(local_hour=14, deg=280, kt=9)) == "sea_breeze"
        assert wr.classify(_hour(local_hour=3, deg=40, kt=5)) == "land_breeze"
        assert wr.classify(_hour(local_hour=3, deg=290, kt=5)) == "onshore_flow"
        assert wr.classify(_hour(local_hour=14, deg=200, kt=6)) == "sea_breeze"
        assert wr.classify(_hour(kt=1)) == "calm"

    def test_a_report_without_wind_is_no_data_not_calm(self):
        h = _hour()
        h.knzy.wind_kt = None
        assert wr.classify(h) == "no data"

    def test_score_counts_only_days_both_sides_cover(self):
        s = wr.score({date(2024, 1, 1), date(2024, 1, 2), date(2021, 1, 1)},
                     {date(2024, 1, 2), date(2024, 1, 3)},
                     {date(2024, 1, 1), date(2024, 1, 2)}, wr.TEST_YEARS)
        assert (s.days, s.predicted, s.labelled, s.both) == (2, 2, 1, 1)
        assert s.precision == 0.5 and s.recall == 1.0


# ------------------------------------------------------------ the two tiers

class TestTiers:
    """The Santa Ana in two tiers (owner's calls, 2026-12-11): the measured
    gradient makes the call; each line sits where NWS uses the tier's word
    more often than not, fitted on the train years."""

    def test_either_gradient_past_its_line_puts_the_hour_in_the_tier(self):
        sa, off = (-8.0, -3.0), (-5.0, -1.0)
        assert wr.tier(_hour(tph=-8.0), sa, off) == "santa_ana"
        assert wr.tier(_hour(tph=-2.0, dag=-3.5), sa, off) == "santa_ana"
        assert wr.tier(_hour(tph=-6.0), sa, off) == "offshore_flow"
        assert wr.tier(_hour(dag=-1.0), sa, off) == "offshore_flow"
        assert wr.tier(_hour(tph=-4.9, dag=-0.9), sa, off) == "none"
        assert wr.tier(_hour(), sa, off) is None        # neither known: a gap, not "none"

    def test_a_day_holds_the_strength_it_kept_for_three_hours(self):
        hours = [_hour(local_hour=h, tph=v) for h, v in zip(range(5), (-12.0, -9.0, -6.0, -1.0, None))]
        assert wr.held(hours, "grad_tph") == {date(2026, 7, 1): -6.0}
        assert wr.held(hours[:2], "grad_tph") == {}     # two hours known: absent, not weak

    def test_the_line_stops_at_the_first_band_short_of_a_majority(self):
        bands = [(-99.0, -10.0, 20, 20), (-10.0, -9.0, 12, 9), (-9.0, -8.0, 30, 16),
                 (-8.0, -7.0, 30, 14), (-7.0, -6.0, 30, 20)]
        assert wr.majority_line(bands) == -8.0          # -8 to -7 at 47% stops it; -6 is not reached

    def test_a_thin_band_neither_stops_nor_extends_the_line(self):
        bands = [(-99.0, -10.0, 20, 20), (-10.0, -9.0, 4, 0), (-9.0, -8.0, 30, 20), (-8.0, -7.0, 6, 6),
                 (-7.0, -6.0, 30, 10)]
        assert wr.majority_line(bands) == -8.0
        assert wr.majority_line([(-99.0, -10.0, 20, 5)]) is None

    def test_tier_days_are_exclusive_and_need_three_hours(self):
        sa, off = (-8.0, -3.0), (-5.0, -1.0)
        day = [_hour(local_hour=h, tph=v) for h, v in zip(range(4), (-9.0, -9.0, -6.0, -6.0))]
        days = wr.tier_days(day, sa=sa, off=off)
        assert days == {"santa_ana": set(), "offshore_flow": {date(2026, 7, 1)}}
        day.append(_hour(local_hour=5, tph=-8.5))
        days = wr.tier_days(day, sa=sa, off=off)
        assert days == {"santa_ana": {date(2026, 7, 1)}, "offshore_flow": set()}

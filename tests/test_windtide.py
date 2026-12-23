"""forecast.windtide: the measured wind and tide each hour, for the Wind and
Tide cards' charts.

What matters is that a slot is a reading or a gap and nothing else: a METAR
lands in exactly one slot and is never carried into the next, the tide is the
sample at the hour and never the one six minutes later, and the one modelled
series -- the next day's tide -- is kept apart and carries the departure the
card's own turn heights carry.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

import pytest

from forecast import windtide
from forecast.tidesite import RATIO

NOW = datetime(2026, 9, 30, 17, 20, tzinfo=timezone.utc)
ISO = "%Y-%m-%dT%H:%M:%SZ"


def stamp(t: datetime) -> str:
    return t.strftime(ISO)


def write_wind(tmp_path, rows):
    wind = tmp_path / "wind"
    wind.mkdir(exist_ok=True)
    head = "observed_utc,first_seen_utc,wind_from_deg,wind_kt,gust_kt,variable,raw\n"
    (wind / "KNZY.csv").write_text(head + "".join(
        f"{stamp(t)},{stamp(t)},{d},{kt},{g},{v},METAR\n" for t, d, kt, g, v in rows))


def write_tide(tmp_path, observed, predicted=()):
    tide = tmp_path / "tide"
    tide.mkdir(exist_ok=True)
    head = "time_utc,first_seen_utc,height_m,kind,datum\n"
    (tide / "9410170_observed.csv").write_text(head + "".join(
        f"{stamp(t)},{stamp(t)},{h},observed,MLLW\n" for t, h in observed))
    (tide / "9410170_predicted.csv").write_text(head + "".join(
        f"{stamp(t)},{stamp(t)},{h},predicted,MLLW\n" for t, h in predicted))


HOUR = datetime(2026, 9, 30, 17, tzinfo=timezone.utc)


def at(got, hour):
    k = (hour - datetime.strptime(got["start_utc"], ISO).replace(tzinfo=timezone.utc)) // timedelta(hours=1)
    return k


class TestTheWind:
    def test_a_report_lands_in_the_hour_it_is_in_force_for(self, tmp_path):
        write_wind(tmp_path, [(HOUR - timedelta(hours=2, minutes=8), 280, 9, "", ""),
                              (HOUR - timedelta(minutes=8), 290, 11, 18, "")])
        write_tide(tmp_path, [])
        got = windtide.build(tmp_path, now=NOW)
        k = at(got, HOUR)
        assert got["wind"]["from_deg"][k] == 290 and got["wind"]["kt"][k] == 11
        assert got["wind"]["gust_kt"][k] == 18 and got["wind"]["age_min"][k] == 8

    def test_a_missed_report_is_a_gap_not_the_one_before(self, tmp_path):
        """measured.py carries a report for up to two hours; a chart must not,
        or the carried reading draws as a second measurement."""

        write_wind(tmp_path, [(HOUR - timedelta(hours=2, minutes=8), 280, 9, "", "")])
        write_tide(tmp_path, [])
        got = windtide.build(tmp_path, now=NOW)
        k = at(got, HOUR - timedelta(hours=2))          # 14:52 is 15:00's report
        assert got["wind"]["kt"][k] == 9
        assert got["wind"]["kt"][k + 1] is None and got["wind"]["from_deg"][k + 1] is None

    def test_a_later_report_in_the_same_hour_wins(self, tmp_path):
        write_wind(tmp_path, [(HOUR - timedelta(minutes=52), 200, 5, "", ""),
                              (HOUR - timedelta(minutes=8), 210, 7, "", "")])
        write_tide(tmp_path, [])
        got = windtide.build(tmp_path, now=NOW)
        assert got["wind"]["from_deg"][at(got, HOUR)] == 210

    def test_calm_and_variable_have_a_speed_and_no_direction(self, tmp_path):
        write_wind(tmp_path, [(HOUR - timedelta(hours=1, minutes=8), 0, 0, "", ""),
                              (HOUR - timedelta(minutes=8), 250, 3, "", "1")])
        write_tide(tmp_path, [])
        got = windtide.build(tmp_path, now=NOW)
        k = at(got, HOUR)
        assert (got["wind"]["kt"][k - 1], got["wind"]["from_deg"][k - 1]) == (0, None)
        assert (got["wind"]["kt"][k], got["wind"]["from_deg"][k]) == (3, None)


    def test_the_newest_report_has_its_slot_before_the_clock_reaches_it(self, tmp_path):
        """16 Oct: the card read 8:52's calm while the chart still ended on
        7:52's report, because 9:00's slot did not exist until 9:00."""

        write_wind(tmp_path, [(HOUR - timedelta(minutes=8), 300, 5, "", ""),
                              (HOUR + timedelta(minutes=52), 0, 0, "", "")])
        write_tide(tmp_path, [(HOUR, 1.0)])
        got = windtide.build(tmp_path, now=HOUR + timedelta(minutes=56))
        k = at(got, HOUR + timedelta(hours=1))
        assert got["hours"] == k + 1 == len(got["wind"]["kt"]) == len(got["tide_m"])
        assert (got["wind"]["kt"][k], got["wind"]["from_deg"][k], got["wind"]["age_min"][k]) == (0, None, 8)
        assert got["wind"]["kt"][k - 1] == 5
        assert got["tide_m"][k] is None and got["departure_m"][k] is None    # no sample yet: a gap

    def test_no_slot_ahead_without_a_report_for_it(self, tmp_path):
        write_wind(tmp_path, [(HOUR - timedelta(minutes=8), 300, 5, "", "")])
        write_tide(tmp_path, [])
        got = windtide.build(tmp_path, now=HOUR + timedelta(minutes=56))
        assert at(got, HOUR) == got["hours"] - 1


class TestTheTide:
    def test_the_sample_at_the_hour_carried_to_the_open_coast(self, tmp_path):
        write_wind(tmp_path, [])
        write_tide(tmp_path, [(HOUR - timedelta(hours=1), 1.5), (HOUR, 2.0)])
        got = windtide.build(tmp_path, now=NOW)
        k = at(got, HOUR)
        assert got["tide_m"][k] == pytest.approx(RATIO * 2.0, abs=1e-3)

    def test_never_the_sample_six_minutes_later(self, tmp_path):
        write_wind(tmp_path, [])
        write_tide(tmp_path, [(HOUR - timedelta(hours=1), 1.5),
                              (HOUR + timedelta(minutes=6), 2.0)])
        got = windtide.build(tmp_path, now=NOW)
        assert got["tide_m"][at(got, HOUR)] is None

    def test_it_starts_where_the_archives_do(self, tmp_path):
        """Before anything was collected is not a gap; it is not drawn at all."""

        write_wind(tmp_path, [])
        write_tide(tmp_path, [(HOUR - timedelta(hours=3), 1.0)])
        got = windtide.build(tmp_path, now=NOW)
        assert got["start_utc"] == stamp(HOUR - timedelta(hours=3))
        assert got["hours"] == 4 == len(got["tide_m"]) == len(got["wind"]["kt"])


class TestThePrediction:
    def test_the_next_day_carries_the_measured_departure(self, tmp_path):
        """As the card's turn heights do: bare, it sits under the measured line."""

        hours = [HOUR + timedelta(hours=h) for h in range(-72, 30)]
        write_wind(tmp_path, [])
        write_tide(tmp_path, [(t, 1.25) for t in hours if t <= HOUR],
                   predicted=[(t, 1.0) for t in hours])
        got = windtide.build(tmp_path, now=NOW)["prediction"]
        assert got["start_utc"] == stamp(HOUR)
        assert len(got["heights_m"]) == windtide.PREDICT_HOURS + 1
        assert all(h == pytest.approx(RATIO * 1.25, abs=1e-3) for h in got["heights_m"])
        assert got["departure_m"] == pytest.approx(RATIO * 0.25, abs=1e-3)

    def test_without_a_departure_it_is_the_bare_prediction(self, tmp_path):
        hours = [HOUR + timedelta(hours=h) for h in range(0, 30)]
        write_wind(tmp_path, [])
        write_tide(tmp_path, [], predicted=[(t, 1.0) for t in hours])
        got = windtide.build(tmp_path, now=NOW)["prediction"]
        assert got["departure_m"] is None
        assert got["heights_m"][0] == pytest.approx(RATIO * 1.0, abs=1e-3)

    def test_the_measured_and_the_modelled_are_kept_apart(self, tmp_path):
        write_wind(tmp_path, [])
        write_tide(tmp_path, [(HOUR, 2.0)], predicted=[(HOUR, 1.0)])
        got = windtide.build(tmp_path, now=NOW)
        assert "OBSERVED" in got["standing_on"]["tide"]
        assert "PREDICTED" in got["standing_on"]["prediction"]
        assert got["tide_m"][-1] == pytest.approx(RATIO * 2.0, abs=1e-3)


class TestTheDeparture:
    """The gauge's measured departure from its own harmonic prediction, each
    hour, and the trailing 3-day mean of it the forecast's tide carries --
    both scaled to the open coast as the card's correction is."""

    def test_each_hour_and_the_mean_the_forecast_would_have_added(self, tmp_path):
        hours = [HOUR + timedelta(hours=h) for h in range(-80, 1)]
        write_wind(tmp_path, [])
        write_tide(tmp_path, [(t, 1.0 + (0.4 if t >= HOUR - timedelta(hours=2) else 0.2))
                              for t in hours],
                   predicted=[(t, 1.0) for t in hours])
        got = windtide.build(tmp_path, now=NOW)
        assert got["departure_m"][-1] == pytest.approx(RATIO * 0.4, abs=1e-3)
        assert got["departure_m"][-4] == pytest.approx(RATIO * 0.2, abs=1e-3)
        # 73 hourly pairs in the 72 h up to and including the hour, 3 of them 0.4.
        assert got["departure_mean_m"][-1] == pytest.approx(RATIO * (70 * 0.2 + 3 * 0.4) / 73, abs=1e-3)
        # The newest mean is exactly what the forecast carries now.
        assert got["departure_mean_m"][-1] == got["prediction"]["departure_m"]

    def test_an_hour_without_its_sample_or_its_prediction_is_a_gap(self, tmp_path):
        write_wind(tmp_path, [])
        write_tide(tmp_path, [(HOUR - timedelta(hours=1), 1.2), (HOUR, 1.3)],
                   predicted=[(HOUR - timedelta(hours=1), 1.0)])
        got = windtide.build(tmp_path, now=NOW)
        assert got["departure_m"][-2] == pytest.approx(RATIO * 0.2, abs=1e-3)
        assert got["departure_m"][-1] is None
        assert got["departure_mean_m"][-1] == pytest.approx(RATIO * 0.2, abs=1e-3)


class TestTheNights:
    def test_they_cover_the_record_and_the_predicted_day(self, tmp_path):
        hours = [HOUR + timedelta(hours=h) for h in range(-48, 30)]
        write_wind(tmp_path, [])
        write_tide(tmp_path, [(t, 1.0) for t in hours if t <= HOUR], predicted=[(t, 1.0) for t in hours])
        got = windtide.build(tmp_path, now=NOW)
        assert got["nights"]
        # The last night reaches past the measured hours into the prediction.
        assert got["nights"][-1][1] > got["prediction"]["start_utc"]


def write_history(tmp_path, rows):
    history = tmp_path / "wind" / "history"
    history.mkdir(parents=True, exist_ok=True)
    head = "observed_utc,first_seen_utc,wind_from_deg,wind_kt,gust_kt,variable,raw\n"
    (history / "KNZY.csv").write_text(head + "".join(
        f"{stamp(t)},{stamp(t)},{d},{kt},{g},{v},METAR\n" for t, d, kt, g, v in rows))


class TestTheArchive:
    """windtide_all.json: the whole of both archives (owner, 2026-12-21: "All"
    is everything held), and the day counts the range menus show."""

    OLD = datetime(2021, 3, 4, 10, 52, tzinfo=timezone.utc)

    def both(self, tmp_path):
        write_history(tmp_path, [(self.OLD, 270, 7, "", ""), (HOUR - timedelta(minutes=8), 100, 3, "", "")])
        write_wind(tmp_path, [(HOUR - timedelta(minutes=8), 290, 11, 18, "")])
        write_tide(tmp_path, [(HOUR - timedelta(hours=30), 1.0), (HOUR, 1.2)])
        return windtide.build(tmp_path, now=NOW)

    def test_it_reaches_the_first_report_and_ends_with_the_small_file(self, tmp_path):
        got = self.both(tmp_path)
        whole = windtide.archive(tmp_path, got)
        assert whole["wind"]["start_utc"] == "2021-03-04T11:00:00Z" and whole["wind"]["kt"][0] == 7
        assert whole["tide"]["start_utc"] == stamp(HOUR - timedelta(hours=30))
        ends = datetime.strptime(got["start_utc"], ISO) + timedelta(hours=got["hours"])
        for name in ("wind", "tide"):
            held = whole[name]
            assert datetime.strptime(held["start_utc"], ISO) + timedelta(hours=held["hours"]) == ends
        assert len(whole["wind"]["kt"]) == whole["wind"]["hours"]

    def test_an_hour_neither_archive_holds_is_a_gap(self, tmp_path):
        whole = windtide.archive(tmp_path, self.both(tmp_path))
        assert [v for v in whole["wind"]["kt"] if v is not None] == [7, 11]
        assert len([v for v in whole["tide"]["tide_m"] if v is not None]) == 2

    def test_this_projects_own_report_wins_where_both_hold_one(self, tmp_path):
        got = self.both(tmp_path)
        assert got["wind"]["kt"][at(got, HOUR)] == 11
        assert windtide.archive(tmp_path, got)["wind"]["kt"][-1] == 11

    def test_the_31_days_read_the_history_too(self, tmp_path):
        write_history(tmp_path, [(HOUR - timedelta(hours=5, minutes=8), 270, 9, "", "")])
        write_wind(tmp_path, [(HOUR - timedelta(minutes=8), 290, 11, "", "")])
        write_tide(tmp_path, [])
        got = windtide.build(tmp_path, now=NOW)
        assert got["wind"]["kt"][at(got, HOUR - timedelta(hours=5))] == 9

    def test_other_readers_of_the_reports_get_the_live_file_alone(self, tmp_path):
        """`tiderate` shares `read_wind`; the history is asked for by name."""

        self.both(tmp_path)
        assert len(windtide.read_wind(tmp_path)) == 1
        assert len(windtide.read_wind(tmp_path, history=True)) == 2

    def test_the_day_counts_are_days_on_san_diegos_clock(self):
        # 1 AM comes twice on Nov 1, 2026: two readings, one day.
        marks = [datetime(2026, 11, 1, 8, tzinfo=timezone.utc) + timedelta(hours=k) for k in range(3)]
        got = windtide.coverage(marks, [5, 6, None])
        assert got == {"2026-11": [0, 1] + [0] * 22}
        # Oct 31, 11 PM there is Nov 1 in UTC.
        assert list(windtide.coverage([datetime(2026, 11, 1, 6, tzinfo=timezone.utc)], [1])) == ["2026-10"]

    def test_the_counts_are_the_archives_own(self, tmp_path):
        got = windtide.archive_coverage(windtide.archive(tmp_path, self.both(tmp_path)))
        assert sum(map(sum, got["wind"].values())) == 2 and sum(map(sum, got["tide"].values())) == 2
        assert set(got["wind"]) == {"2021-03", "2026-09"}

    def test_the_command_writes_both_files_and_the_counts(self, tmp_path):
        self.both(tmp_path)
        assert windtide.main(["--data-dir", str(tmp_path)]) == 0
        small = json.loads((tmp_path / "live" / "windtide.json").read_text())
        whole = json.loads((tmp_path / "live" / "windtide_all.json").read_text())
        assert small["generated_utc"] == whole["generated_utc"]
        assert small["coverage"] == windtide.archive_coverage(whole)

    def test_an_empty_archive_is_empty_and_not_an_error(self, tmp_path):
        write_tide(tmp_path, [])
        whole = windtide.archive(tmp_path, windtide.build(tmp_path, now=NOW))
        assert whole["wind"]["hours"] == 0 and whole["wind"]["start_utc"] is None
        assert windtide.archive_coverage(whole) == {"wind": {}, "tide": {}}

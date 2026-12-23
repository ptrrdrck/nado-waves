"""forecast.forecasthistory: what the page forecast for every hour since the
log began, for the Forecast tab's charts.

The rules that matter: a figure is what a build said, from the newest build out
in time and never a later one; an hour none covered is null; nothing is drawn
from the logs rebuilt with today's chain; and forecast and observation are kept
as two columns, with no difference between them written anywhere.
"""

from __future__ import annotations

import csv
import json

import pytest

from forecast import forecasthistory as fh

ASOF = "2026-12-10T07:00:00Z"
NORTH = "coronado_north"
FIELDS = ("generated_utc", "valid_utc", "site", "hs_m", "hs_basis")


def said(built, valid, hs, site=NORTH, basis="breaking"):
    return {"generated_utc": built, "valid_utc": valid, "site": site, "hs_m": str(hs), "hs_basis": basis}


def write_csv(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fields)
        writer.writeheader()
        writer.writerows(rows)


def write_log(data, rows, name="46232"):
    write_csv(data / "forecast_log" / name / "2026-12.csv", FIELDS, rows)


def write_shown(data, lines):
    path = data / "forecast_log" / "46232_shown" / "2026-12.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(line) + "\n" for line in lines), encoding="utf-8")


def at(payload, valid):
    return fh._marks(fh._utc(payload["start_utc"]), fh._utc("2027-01-01T00:00:00Z")).index(fh._utc(valid))


class TestWhichForecast:
    V = "2026-12-10T06:00:00Z"
    ROWS = [said("2026-12-04T12:00:00Z", V, 1.4), said("2026-12-08T12:00:00Z", V, 1.1),
            said("2026-12-10T05:00:00Z", V, 0.9), said("2026-12-10T06:30:00Z", V, 0.5)]

    @pytest.mark.parametrize("days, mm", [(0, 900), (1, 1100), (3, 1400), (5, 1400)])
    def test_the_newest_one_out_at_least_that_long_before_the_hour(self, days, mm):
        assert fh.Said(self.ROWS, ASOF).height(self.V, days, NORTH) == mm

    def test_one_made_after_the_hour_is_never_read(self):
        only = [self.ROWS[-1]]
        assert fh.Said(only, ASOF).height(self.V, 0, NORTH) is None

    def test_nothing_newer_than_the_build_it_ships_with(self):
        assert fh.Said(self.ROWS, "2026-12-09T00:00:00Z").height(self.V, 0, NORTH) == 1100

    def test_an_hour_further_off_than_its_lead_has_no_figure_yet(self):
        far = "2026-12-12T09:00:00Z"
        log = fh.Said([said("2026-12-09T00:00:00Z", far, 1.0)], ASOF)
        assert log.height(far, 3, NORTH) is not None
        assert log.height(far, 1, NORTH) is None

    def test_a_break_counts_only_as_a_breaking_height(self):
        v = self.V
        log = fh.Said([said("2026-12-10T05:00:00Z", v, 0.9, basis="5 m"),
                       said("2026-12-10T05:00:00Z", v, 1.2, site="buoy", basis="buoy")], ASOF)
        assert log.height(v, 0, NORTH) is None and log.height(v, 0, "buoy") == 1200


class TestTheFiles:
    def data(self, tmp_path):
        write_log(tmp_path, [said("2026-12-09T20:00:00Z", "2026-12-09T21:00:00Z", 1.0),
                             said("2026-12-10T02:00:00Z", "2026-12-10T03:00:00Z", 1.2),
                             said("2026-12-10T02:00:00Z", "2026-12-10T09:00:00Z", 1.3)])
        write_csv(tmp_path / "series" / "46232" / "2026-12.csv",
                  ("valid_utc", "gap", "buoy_hs_m", "coronado_north_hs_m"),
                  [{"valid_utc": "2026-12-09T21:00:00Z", "gap": "0", "buoy_hs_m": "1.5", "coronado_north_hs_m": "0.8"},
                   {"valid_utc": "2026-12-10T00:00:00Z", "gap": "1", "buoy_hs_m": "", "coronado_north_hs_m": ""}])
        return tmp_path

    def test_an_hour_no_forecast_covered_is_null_and_not_filled(self, tmp_path):
        got, trains = fh.build(self.data(tmp_path), ASOF)
        north = got["hs_mm"]["0"][NORTH]
        assert got["start_utc"] == "2026-12-09T21:00:00Z" and north[:4] == [1000, None, 1200, None]
        assert trains["trains"][NORTH][:4] == [None] * 4

    def test_the_observed_line_is_its_own_column_and_stops_at_the_build(self, tmp_path):
        got, _ = fh.build(self.data(tmp_path), ASOF)
        assert got["observed_mm"][NORTH] == [800, None, None, None] and got["past"] == 4
        assert got["gaps"] == [1]
        # Latest stops at the build too: from there on the page has the run.
        assert set(got["hs_mm"]["0"][NORTH][got["past"]:]) == {None}
        assert not [k for k in got if "error" in k or "diff" in k or "bias" in k]

    def test_the_log_rebuilt_with_todays_chain_is_never_read(self, tmp_path):
        write_log(tmp_path, [said("2026-12-09T20:00:00Z", "2026-12-09T21:00:00Z", 9.9)], "46232_recomputed")
        assert fh.build(tmp_path, ASOF) is None
        got, _ = fh.build(self.data(tmp_path), ASOF)
        assert 9900 not in got["hs_mm"]["0"][NORTH]

    def test_the_card_as_shown_and_its_tide(self, tmp_path, monkeypatch):
        """The wind, the trains and the tide come from the build that was
        latest at the hour. Its departure is already the open coast's (scaled
        again, the tide was 12 mm out)."""

        data = self.data(tmp_path)
        train = {"hs_m": 0.61, "period_s": 15.04, "from_deg": 201.6, "wind_sea": False}
        write_shown(data, [
            {"generated_utc": built, "valid_utc": "2026-12-09T21:00:00Z",
             "tide": {"height_m": 1.0, "departure_m": 0.1},
             "buoy": {"trains": []},
             "breaks": {"coronado_center": {"local_wind_kt": kt, "wind_kt": 9.0, "wind_from_deg": 280},
                        NORTH: {"trains": [train, {**train, "local": True}]}}}
            for built, kt in (("2026-12-09T20:00:00Z", 6.0), ("2026-12-09T22:00:00Z", 30.0))])
        monkeypatch.setattr(fh, "predicted_series", lambda data_dir: None)
        monkeypatch.setattr(fh, "coast_predicted", lambda bay, moment: 0.5)
        got, trains = fh.build(data, ASOF)
        assert got["local_wind"]["kt"][:2] == [6, None] and got["model_wind"]["from_deg"][0] == 280
        assert got["tide_mm"][:4] == [600, 600, 600, None]
        assert trains["trains"][NORTH][0] == [[610, 15.04, 0, 202]]
        assert trains["trains"]["buoy"][0] == []


class TestTheEnsemble:
    FIELDS = ("cycle_utc", "valid_utc", "hs_mean_m", "hs_spread_m")

    def data(self, tmp_path):
        rows = [("2026-12-08T00:00:00Z", 2.0, ""), ("2026-12-09T00:00:00Z", 1.5, 0.1), ("2026-12-10T00:00:00Z", 1.0, 0.2)]
        write_csv(fh.gefswave.archive_path("46232", tmp_path), self.FIELDS,
                  [{"cycle_utc": c, "valid_utc": v, "hs_mean_m": m, "hs_spread_m": s}
                   for c, m, s in rows for v in ("2026-12-10T03:00:00Z", "2026-12-10T06:00:00Z") if v >= c])
        return tmp_path

    def test_a_run_counts_from_when_it_was_out(self, tmp_path):
        """A run starting at 00Z is out about 06Z: at 03Z the page had the day
        before's."""

        got = fh.build_ensemble(self.data(tmp_path), ASOF)
        k = at(got, "2026-12-10T03:00:00Z")
        assert got["leads"]["0"]["mean_mm"][k:k + 2] == [1500, 1000]
        assert got["leads"]["1"]["mean_mm"][k:k + 2] == [2000, 1500]

    def test_a_run_without_a_spread_has_none(self, tmp_path):
        got = fh.build_ensemble(self.data(tmp_path), ASOF)
        k = at(got, "2026-12-10T03:00:00Z")
        assert got["leads"]["1"]["spread_mm"][k:k + 2] == [None, 100]

    def test_no_bulletin_no_file(self, tmp_path):
        assert fh.build_ensemble(tmp_path, ASOF) is None


def test_the_clock_is_the_forecasts_own(tmp_path):
    """The archives end where the run beside them begins, whenever they are
    built, and an archive that is empty writes no file."""

    write_log(tmp_path, [said("2026-12-09T20:00:00Z", "2026-12-09T21:00:00Z", 1.0)])
    (tmp_path / "live").mkdir()
    (tmp_path / "live" / "forecast.json").write_text(json.dumps({"generated_utc": ASOF}), encoding="utf-8")
    assert fh.main(["--data-dir", str(tmp_path)]) == 0
    got = json.loads((tmp_path / "live" / fh.FORECAST).read_text())
    assert got["generated_utc"] == ASOF
    assert not (tmp_path / "live" / fh.ENSEMBLE).exists()

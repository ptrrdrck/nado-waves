"""How far the sea stands over the tide tables (`forecast.departure`)."""

import csv
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from collector import enso
from forecast import departure as dep
from forecast.tideturns import Turn
from forecast.tidesite import RATIO, coast_height

AT = datetime(2027, 1, 1, 18, tzinfo=timezone.utc)
HOUR = timedelta(hours=1)


def tide(when):
    """A bay tide of one period, metres on MLLW."""

    return 1.0 + 0.8 * math.cos(2 * math.pi * (when - AT) / timedelta(hours=12.42))


def write(tmp_path, *, over, hpa=lambda t: 1017.0, days=31, skip=lambda t: False, el_nino=True):
    """A gauge read every 6 minutes for the last 3 days and hourly before, its
    prediction, and KNZY's pressure. `over` is the bay's departure at a time."""

    for name in ("tide", "wind"):
        (tmp_path / name).mkdir(parents=True, exist_ok=True)
    hours = [AT - k * HOUR for k in range(days * 24, -1, -1)]
    fine = [AT - timedelta(minutes=6 * k) for k in range(719, -1, -1)]
    reads = sorted({*hours, *fine})
    iso = lambda t: t.strftime(dep.ISO)                                         # noqa: E731
    with (tmp_path / "tide" / f"{dep.BAY}_observed.csv").open("w", newline="") as fh:
        rows = csv.writer(fh)
        rows.writerow(["time_utc", "height_m"])
        rows.writerows([iso(t), f"{tide(t) + over(t):.4f}"] for t in reads if not skip(t))
    with (tmp_path / "tide" / f"{dep.BAY}_predicted.csv").open("w", newline="") as fh:
        rows = csv.writer(fh)
        rows.writerow(["time_utc", "height_m"])
        rows.writerows([iso(t), f"{tide(t):.4f}"] for t in hours + [AT + k * HOUR for k in range(1, 200)])
    with (tmp_path / "wind" / "KNZY.csv").open("w", newline="") as fh:
        rows = csv.writer(fh)
        rows.writerow(["observed_utc", "raw"])
        for t in hours:
            t -= timedelta(minutes=8)
            rows.writerow([iso(t), f"METAR KNZY {t:%d%H%M}Z 00000KT 10SM CLR 15/10 A3003 RMK AO2 "
                                   f"SLP{round(10 * hpa(t)) % 1000:03d} T01500100"])
    if el_nino:
        enso.path(tmp_path).write_text('{"status": "El Niño Advisory", "read_utc": "%s"}' % iso(AT), encoding="utf-8")
    return tmp_path


def storm(t):
    """Level until the last six hours, then 0.3 m more."""

    return 0.5 if t > AT - 6 * HOUR else 0.2


class TestLive:
    def test_it_eases_from_now_to_the_days_mean_halving_about_every_eight_hours(self, tmp_path):
        got = dep.live(write(tmp_path, over=storm), AT)
        assert got.at == AT and got.now_m == pytest.approx(0.5, abs=2e-3)
        assert 0.2 < got.mean_m < 0.35
        excess = lambda h: got.over(AT + h * HOUR) - got.mean_m                 # noqa: E731
        assert excess(0) == pytest.approx(got.now_m - got.mean_m)
        assert excess(8.3) / excess(0) == pytest.approx(0.5, abs=0.01)
        assert abs(excess(72)) < 1e-3

    def test_hours_gone_by_are_the_gauges_and_hours_to_come_carry_the_departure(self, tmp_path):
        """A mean spread over the day would redraw this morning's high."""

        got = dep.live(write(tmp_path, over=storm), AT)
        then = AT - 12 * HOUR
        assert got.coast(then) == pytest.approx(coast_height(tide(then) + 0.2), abs=3e-3)
        assert got.coast(AT) == pytest.approx(coast_height(tide(AT) + 0.5), abs=3e-3)
        ahead = AT + 3 * HOUR
        assert got.coast(ahead) == pytest.approx(
            coast_height(tide(ahead + timedelta(minutes=3)) + got.over(ahead)), abs=3e-3)

    def test_a_gap_in_the_gauge_is_a_gap_in_the_curve(self, tmp_path):
        gone = lambda t: AT - 10 * HOUR < t < AT - 6 * HOUR                     # noqa: E731
        got = dep.live(write(tmp_path, over=storm, skip=gone), AT)
        assert got.coast(AT - 8 * HOUR) is None
        assert got.coast(AT - 11 * HOUR) is not None
        # A turn in it is still NOAA's, and says what the prediction does.
        assert got.turn(AT - 8 * HOUR, 1.5) == pytest.approx(coast_height(1.5 + got.over(AT)))

    def test_one_reading_does_not_move_it(self, tmp_path):
        """The harbour slops: a 6-minute reading 0.1 m off moves it 1 cm."""

        odd = lambda t: 0.3 if t == AT else 0.2                                 # noqa: E731
        assert dep.live(write(tmp_path, over=odd), AT).now_m == pytest.approx(0.2, abs=0.011)

    def test_dark_past_three_days_says_nothing(self, tmp_path):
        data = write(tmp_path, over=storm)
        assert dep.live(data, AT + 71 * HOUR).at == AT
        assert dep.live(data, AT + 73 * HOUR) is None
        assert dep.live_causes(data, None) is None

    def test_a_past_build_reads_nothing_after_itself(self, tmp_path):
        got = dep.live(write(tmp_path, over=storm), AT - 12 * HOUR)
        assert got.at == AT - 12 * HOUR and got.now_m == pytest.approx(0.2, abs=2e-3)

    def test_the_curve_between_two_predicted_hours_is_not_a_straight_line(self, tmp_path):
        hours = {AT + k * HOUR: tide(AT + k * HOUR) for k in range(-3, 4)}
        half = AT + timedelta(minutes=30)
        line = (hours[AT] + hours[AT + HOUR]) / 2
        assert abs(dep.between(hours, half) - tide(half)) < 0.002 < 0.02 < abs(line - tide(half))
        assert dep.between(hours, AT) == hours[AT]
        assert dep.between(hours, AT + timedelta(hours=5)) is None


class TestCauses:
    def test_they_are_the_rise_the_month_and_the_barometer(self, tmp_path):
        low = lambda t: 1005.0 if t > AT - 6 * HOUR else 1017.0                 # noqa: E731
        data = write(tmp_path, over=storm, hpa=low)
        got = dep.live_causes(data, dep.live(data, AT))
        assert got["over_m"] == pytest.approx(RATIO * 0.5, abs=2e-3)
        assert got["rise_m"] == pytest.approx(RATIO * 0.00234 * 35, abs=1e-3)   # 0.25 ft
        assert got["rise_m"] + got["ocean_m"] == pytest.approx(RATIO * 0.2, abs=2e-3)
        assert got["pressure_m"] == pytest.approx(0.12, abs=1e-3)               # 12 hPa, 1 cm each
        assert got["el_nino"] is True

    @pytest.mark.parametrize("over, in_force, named", [(0.2, True, True), (0.2, False, False), (0.15, True, False)])
    def test_el_nino_needs_noaas_word_and_three_tenths_of_a_foot(self, tmp_path, over, in_force, named):
        data = write(tmp_path, over=lambda t: over, el_nino=in_force)
        assert dep.live_causes(data, dep.live(data, AT))["el_nino"] is named

    def test_without_a_month_of_readings_the_line_stands_alone(self, tmp_path):
        data = write(tmp_path, over=storm, days=10)
        assert set(dep.live_causes(data, dep.live(data, AT))) == {"over_m", "observed_utc"}

    def test_without_a_pressure_it_stands_alone_too(self, tmp_path):
        data = write(tmp_path, over=storm)
        (data / "wind" / "KNZY.csv").unlink()
        assert set(dep.live_causes(data, dep.live(data, AT))) == {"over_m", "observed_utc"}

    def test_a_report_without_sea_level_pressure_is_read_by_its_altimeter(self):
        got = dep._pressures("observed_utc,raw\n"
                             "2027-01-01T17:52:00Z,METAR KNZY 011752Z 18008KT 10SM OVC020 15/10 A2966 RMK AO2 SLP044\n"
                             "2027-01-01T18:10:00Z,SPECI KNZY 011810Z 18008KT 2SM RA OVC010 15/12 A2966 RMK AO2\n"
                             "2027-01-01T18:20:00Z,SPECI KNZY 011820Z 18008KT 2SM RA OVC010 15/12 RMK AO2\n")
        assert [round(v, 1) for _, v in got] == [1004.4, 1004.4]


class TestAhead:
    FLAT = {AT + 3 * k * HOUR: 1017.0 for k in range(57)}

    def test_low_pressure_is_not_carried_past_the_hours_it_is_forecast_for(self, tmp_path):
        """The day's mean holds a storm's low; what is carried does not."""

        low = lambda t: 1002.0 if t > AT - 24 * HOUR else 1017.0                # noqa: E731
        over = lambda t: 0.2 + (1017 - low(t)) * 0.01 / RATIO                   # noqa: E731
        data = write(tmp_path, over=over, hpa=low)
        got = dep.ahead(data, AT, {**self.FLAT, AT: 1002.0, AT + 3 * HOUR: 1002.0})
        assert got.steady_m == pytest.approx(0.2, abs=0.01)
        assert got.pressure_m(AT + HOUR) == pytest.approx(0.15, abs=1e-3)
        assert got.over(AT + HOUR) == pytest.approx(0.2 + 0.15 / RATIO, abs=0.01)
        assert got.pressure_m(AT + 24 * HOUR) == pytest.approx(0, abs=1e-3)
        assert got.over(AT + 24 * HOUR) == pytest.approx(0.2, abs=0.01)
        assert set(got.causes) == {"rise_m", "ocean_m", "el_nino"}

    def test_it_reads_knzy_before_the_run_and_nothing_after_it(self, tmp_path):
        data = write(tmp_path, over=storm, hpa=lambda t: 1007.0 if t < AT - 20 * HOUR else 1017.0)
        got = dep.ahead(data, AT, self.FLAT)
        assert got.pressure_m(AT - 24 * HOUR) == pytest.approx((got.normal_hpa - 1007) * 0.01, abs=1e-3)
        assert got.pressure_m(AT + 400 * HOUR) is None
        assert got.over(AT + 400 * HOUR) == got.steady_m

    @pytest.mark.parametrize("pressure, days, why", [(None, 31, "no pressure"), (FLAT, 10, "30 days")])
    def test_without_what_it_needs_it_is_the_three_day_mean_and_says_why(self, tmp_path, pressure, days, why):
        got = dep.ahead(write(tmp_path, over=lambda t: 0.2, days=days), AT, pressure)
        assert got.over(AT + 50 * HOUR) == pytest.approx(0.2, abs=1e-3)
        assert got.pressure_m(AT) is None and got.causes is None and why in got.why

    def test_no_gauge_no_departure(self, tmp_path):
        assert dep.ahead(tmp_path, AT, self.FLAT) is None


def test_a_turn_keeps_its_time_and_kind_and_carries_its_own_hours_departure(tmp_path):
    held = dep.live(write(tmp_path, over=storm), AT)
    turns = [Turn((AT + h * HOUR).strftime(dep.ISO), 1.5, "high") for h in (-12, 2, 90)]
    got = dep.coast_turns(turns, held)
    assert [t.event for t in got] == ["high"] * 3
    assert [t.valid_utc for t in got] == [(AT + h * HOUR - timedelta(minutes=3)).strftime(dep.ISO) for h in (-12, 2, 90)]
    assert [round(t.height_m / RATIO - 1.5, 2) for t in got] == [
        0.2, round(held.over(AT + 2 * HOUR), 2), round(held.mean_m, 2)]
    assert [t.height_m for t in dep.coast_turns(turns, None)] == pytest.approx([coast_height(1.5)] * 3)


def test_the_archive_of_1_january_2027():
    """The storm this was built on: 1.9 ft over the tables at 10 AM, and the
    four rows the owner picked from (BRIEFING §67)."""

    data = Path("data")
    at = datetime(2027, 1, 1, 18, 10, tzinfo=timezone.utc)
    got = dep.live_causes(data, dep.live(data, at))
    ft = {k: round(got[k] * 3.28084, 2) for k in ("over_m", "rise_m", "ocean_m", "pressure_m")}
    assert ft == pytest.approx({"over_m": 1.96, "rise_m": 0.25, "ocean_m": 0.79, "pressure_m": 0.42}, abs=0.03)

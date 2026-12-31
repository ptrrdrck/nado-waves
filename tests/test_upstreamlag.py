"""The upstream lag: Tanner Bank (46047) to Point Loma South (46232) to the breaks.

The report's measurements live in docs/upstream_lag.md; these pin the pure
pieces the LIVE briefing reads: the deep-water lag, the leg tables, and the
rise detector, each against a known answer.
"""

from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone

import pytest

from forecast import upstreamlag as ul
from forecast.swell import group_velocity
from forecast.transform import at_buoy, load_spectra

COORDS = {"46047": (32.418, -119.535), "46232": (32.517, -117.425)}


def test_west_swell_takes_the_whole_offset_at_group_speed():
    east, north = ul.offset_km(COORDS)
    expected = east * 1000.0 / group_velocity(12.0) / 3600.0
    assert ul.deep_water_lag_h(12.0, 270.0, COORDS) == pytest.approx(expected, rel=1e-9)
    assert 5.5 < expected < 6.2


def test_south_swell_reaches_46232_sooner_than_north_west():
    """The direction dependence the report's control rests on."""

    assert ul.deep_water_lag_h(13.0, 200.0, COORDS) < ul.deep_water_lag_h(13.0, 300.0, COORDS) - 1.5


def test_longer_swell_crosses_faster():
    assert ul.deep_water_lag_h(16.0, 290.0, COORDS) < ul.deep_water_lag_h(11.0, 290.0, COORDS)


def test_swell_travelling_from_46232_toward_46047_reads_negative():
    assert ul.deep_water_lag_h(12.0, 90.0, COORDS) < 0


def test_the_whole_circle_band_energy_is_the_buoy_view_in_that_band():
    """band_energy over (nearly) the whole circle is the band's m0: the sector
    share is 1. (0–360 exactly is an empty sector to `mem_sector`, whose
    edges are taken modulo 360.)

    Pinned to a stamp (2026-11-09): `limit=1` reads the NEWEST record, which
    changes every collection, and 4.4% of 46232's archived spectra (86 of
    1,946 to 09 Nov 07Z) hold a 10–12 s bin maximum entropy cannot represent.
    09 Nov 07Z is one: 10.53 s at r1 0.94, r2 0.92, poles 1.0055 and 1.1188.
    There band_energy is None by design -- the report never reads such a bin
    by a Fourier stand-in (the Briefing's train status has its own
    `briefing.band_energy`, which does) -- and that is pinned too."""

    spectra = load_spectra(ul.SPECTRA / "46232")
    def at(stamp):
        return next(x for x in spectra if x.time == stamp).with_spread("mem")

    band = (10.0, 12.0)
    s = at(datetime(2026, 10, 23, 5, tzinfo=timezone.utc))
    total = sum(s.c11[i] * s.bin_width(i) for i, f in enumerate(s.frequencies)
                if 1 / band[1] <= f < 1 / band[0])
    assert total > 0
    assert ul.band_energy(s, band, (0.0, 359.999)) == pytest.approx(total, rel=1e-4)
    assert at_buoy(s)  # the spectrum is readable at all

    unrealisable = at(datetime(2026, 11, 9, 7, tzinfo=timezone.utc))
    assert ul.band_energy(unrealisable, band, (0.0, 359.999)) is None


def test_each_break_has_a_leg_table_from_46232():
    for bid in ("coronado_north", "coronado_center", "coronado_south"):
        rows = ul.load_leg(bid)
        assert rows, bid
        periods = {r["period_s"] for r in rows}
        assert min(periods) >= 8.0 and max(periods) <= 22.0


def test_the_leg_is_tens_of_minutes_and_shorter_for_longer_swell():
    """29 km at deep-water group speed is 50 min at 12 s; the rays agree."""

    for bid in ("coronado_north", "coronado_center", "coronado_south"):
        short = ul.leg_over(bid, 11.0, ul.ANCHOR_SECTORS["north-west"])
        long_ = ul.leg_over(bid, 15.5, ul.ANCHOR_SECTORS["north-west"])
        assert short and long_
        assert 20 < long_.lo_min <= long_.hi_min < short.hi_min < 70


def test_center_from_230_matches_the_straight_line_check():
    lg = ul.leg("coronado_center", 12.0, 230.0)
    assert lg is not None and 45 < lg.lo_min <= lg.hi_min < 56


def _series(levels, start=datetime(2026, 10, 1, tzinfo=timezone.utc), step_min=30):
    return [(start + timedelta(minutes=step_min * k), math.log(v)) for k, v in enumerate(levels)]


def test_a_tripling_is_a_rise_timed_at_its_log_midpoint():
    levels = [0.002] * 10 + [0.002 * 1.25 ** k for k in range(1, 9)] + [0.002 * 1.25 ** 8] * 10
    found = ul.rises(_series(levels))
    assert len(found) == 1
    r = found[0]
    assert r.factor == pytest.approx(1.25 ** 8, rel=1e-9)
    # log rises linearly from stamp 9 to 17, so halfway is stamp 13.
    assert r.mid == datetime(2026, 10, 1, tzinfo=timezone.utc) + timedelta(minutes=30 * 13)


def test_a_doubling_is_not_a_rise():
    levels = [0.004] * 10 + [0.008] * 10
    assert ul.rises(_series(levels)) == []


def test_a_rise_of_nothing_much_is_not_a_rise():
    levels = [1e-5] * 10 + [1e-4] * 10
    assert ul.rises(_series(levels)) == []



def test_the_joint_fit_recovers_two_correlated_sectors_lags():
    """§3b's method against a known answer: 46047's west and north-west rise
    together (the north-west series carries 0.8 of the west's swell, as the
    archive's move together), and 46232 sees the west 6 h after 46047 and
    the north-west 4 h after, through one series, plus noise."""

    import random

    import numpy as np

    rng = random.Random(7)
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    hours = 24 * 40

    def smooth_noise():
        raw = [rng.gauss(0.0, 1.0) for _ in range(hours + 12)]
        return [sum(raw[k:k + 5]) / 5.0 for k in range(hours)]

    w, n = smooth_noise(), smooth_noise()
    nw = [b + 0.8 * a for a, b in zip(w, n)]
    at = [start + timedelta(hours=k) for k in range(hours)]
    anchor = [(at[k], w[k - 6] + nw[k - 4] + rng.gauss(0.0, 0.2)) for k in range(6, hours)]

    lag_w, lag_nw, r2 = ul.joint_best(ul.joint_sums(anchor, list(zip(at, w)), list(zip(at, nw))))
    assert (lag_w, lag_nw) == (6.0, 4.0)
    assert r2 > 0.8
    assert not np.isnan(r2)


# ------------------------------------------------------------------ 8–10 s

def _winds(rows, start=datetime(2026, 12, 1, tzinfo=timezone.utc)):
    return [(start + timedelta(hours=h), ms, deg) for h, ms, deg in rows]


def test_a_windy_hour_is_dropped_and_so_are_the_three_after_it():
    """8.3 m/s along it drives an 8 s wave (12.5 m/s) at beta 1.5."""

    ser = _series([1.0] * 12, start=datetime(2026, 12, 1, tzinfo=timezone.utc), step_min=60)
    winds = _winds([(h, 12.0 if h == 4 else 3.0, 300.0) for h in range(12)])
    kept = [t.hour for t, _ in ul.calm_series(ser, winds, 8.0, (280.0, 330.0))]
    assert kept == [0, 1, 2, 3, 8, 9, 10, 11]


def test_a_strong_wind_from_elsewhere_leaves_the_hour_in():
    ser = _series([1.0], start=datetime(2026, 12, 1, tzinfo=timezone.utc))
    assert ul.calm_series(ser, _winds([(0, 12.0, 150.0)]), 8.0, (280.0, 330.0)) == ser
    # 30° outside the sector's edge still has cos 30° of it along the edge.
    assert ul.calm_series(ser, _winds([(0, 12.0, 250.0)]), 8.0, (280.0, 330.0)) == []


def test_an_hour_with_no_wind_reading_is_never_called_calm():
    ser = _series([1.0], start=datetime(2026, 12, 1, 6, tzinfo=timezone.utc))
    assert ul.calm_series(ser, _winds([(4, 2.0, 300.0)]), 8.0, (280.0, 330.0)) == []


@pytest.mark.parametrize("ci_every, ci_calm, south, said", [
    ((4.0, 8.0), (5.0, 7.0), (1.0, 5.0), "holds"),
    ((4.0, 8.0), (5.0, 7.0), (-1.0, 5.0), "unresolved"),     # no later than the south's
    ((4.0, 8.0), (-1.0, 7.0), (1.0, 5.0), "unresolved"),     # too wide to rule out 0 h
    ((1.0, 5.0), (2.0, 5.5), (1.0, 5.0), "early"),
    ((1.0, 5.0), (5.0, 7.0), (1.0, 5.0), "unresolved"),      # early only with the wind in
    ((6.5, 9.0), (7.0, 9.0), (1.0, 5.0), "late"),
])
def test_the_verdict_needs_both_runs(ci_every, ci_calm, south, said):
    assert ul.verdict(6.2, [(ci_every, south), (ci_calm, south)]) == said

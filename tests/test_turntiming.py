"""The LIVE Tide card's countdown to CO-OPS's next turn, and what its "now"
stands on (forecast.turntiming; owner's picks, 2026-12-04)."""

from __future__ import annotations

import re
from datetime import timedelta
from pathlib import Path

import pytest

from forecast import now as now_mod
from forecast import turntiming

ROOT = Path(__file__).resolve().parent.parent
PAGE = (ROOT / "app" / "forecast.html").read_text(encoding="utf-8")


class TestTheFit:
    @pytest.mark.parametrize("top", [-17.0, 0.0, 4.5, 31.0])
    def test_it_finds_a_parabolas_vertex(self, top):
        xs = [float(m) for m in range(-120, 121, 6)]
        x, a = turntiming.vertex(xs, [2.0 - 0.0004 * (x - top) ** 2 for x in xs])
        assert x == pytest.approx(top) and a < 0

    def test_a_low_bends_up(self):
        xs = [float(m) for m in range(-60, 61, 6)]
        _, a = turntiming.vertex(xs, [0.3 + 0.0002 * x * x for x in xs])
        assert a > 0


class TestTheWindow:
    def test_the_page_and_the_measurement_use_the_same_now(self):
        got = re.search(r"const TURN_NOW_MIN = (\d+);", PAGE)
        assert got and int(got.group(1)) == turntiming.NOW_MIN == 5

    def test_the_payload_keeps_a_turn_past_the_pages_now(self):
        """The page says "now" for 5 minutes after a turn: a build that had
        just watched it pass must still carry it."""
        assert now_mod.TURN_PAST_MIN > turntiming.NOW_MIN


def test_a_turn_just_passed_stays_in_the_payload(tmp_path):
    from test_now import MOMENT, spectrum

    path = tmp_path / "tide" / f"{now_mod.TIDE_STATION}_turns.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = [(MOMENT - timedelta(minutes=now_mod.TURN_PAST_MIN + 5), "high"),
            (MOMENT - timedelta(minutes=4), "low"),
            (MOMENT + timedelta(hours=6), "high")]
    path.write_text("time_utc,first_seen_utc,height_m,kind,datum,event\n" + "".join(
        f"{t.strftime(now_mod.ISO)},x,1.0,predicted,MLLW,{e}\n" for t, e in rows), encoding="utf-8")
    got = now_mod.build(data_dir=tmp_path, now=MOMENT, spectrum=spectrum(MOMENT))
    assert [t["event"] for t in got.tide_turns] == ["low", "high"]


def test_the_archive_still_supports_the_words():
    """Re-measured on the archive (~1 s), on ordinary days. Measured
    2026-12-04 on 280 turns: CO-OPS's time is not late or early by more than
    a minute on the median (+1.1), so nothing is calibrated; the water turns
    2.8 min from it typically and 9 in 10 within 8.5 min, which is what the
    page's "~" before the exact minute says; and the page's "now", 5 min
    either side, covers 75% of turns (owner's pick of 5 over 10, which
    covers 92%). The test fails if the 5 min window stops covering 7 turns
    in 10, or the prediction drifts 3 min on the median."""
    rows = turntiming.misses(ROOT / "data")
    got = turntiming.summary(rows)
    if got["n"] < 200:
        pytest.skip("too little gauge archive")
    assert abs(got["median_min"]) < 3.0
    assert got["typical_min"] < 4.0
    assert got["p90_min"] < 12.0
    assert got["within_now"] >= 0.70

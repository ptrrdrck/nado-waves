"""Wind sea is the wind driving a train, or driving it lately and let go --
never its period alone (owner's decisions, 2026-11-08 and -30, BRIEFING §51;
forecast.windsea)."""

from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone

from forecast import windsea as W
from forecast.transform import Train


def test_the_shipped_rule():
    assert (W.LIVE_BETA, W.MODEL_BETA, W.OFFSHORE_STATION) == (1.5, 1.7, "46086")
    assert W.STDMET_U10 == math.log(10 / 2e-4) / math.log(4.1 / 2e-4)
    assert (W.TRACE_STEP, W.TRACE_H) == (timedelta(hours=1), 48)


def test_the_trace_is_the_briefings_same_swell():
    """A let-go trace's same swell is the Briefing's one line a swell."""

    from forecast import briefing

    assert (W.TRACE_PERIOD_RATIO, W.TRACE_DEG) == (briefing.LINE_PERIOD_RATIO, briefing.LINE_HEADING_DEG)


def test_a_light_wind_cannot_drive_a_6_7_s_train():
    """The owner's case, North 5 Nov 17Z: a 6.7 s train needs ~14 kt along
    it at beta 1.5; KNZY read 3 kt."""

    knzy = W.Wind(3 * W.KT_TO_MS, 160.0, "KNZY")
    assert W.driven(6.7, 239.0, knzy, W.LIVE_BETA) is False
    strong = W.Wind(15 * W.KT_TO_MS, 239.0, "KNZY")
    assert W.driven(6.7, 239.0, strong, W.LIVE_BETA) is True
    # Beside it, not along it: no.
    assert W.driven(6.7, 239.0, W.Wind(15 * W.KT_TO_MS, 329.0, "KNZY"), W.LIVE_BETA) is False
    # A 16 s swell needs ~65 kt.
    assert W.driven(16.0, 239.0, strong, W.LIVE_BETA) is False


def test_46086_alone_decides_and_no_wind_is_no_label():
    """Owner's decision, 2026-11-30: KNZY, on land, no longer has a say over
    the sea at the buoy. 46086's wind drives it or not; missing, no label."""

    a, b, c = (Train(0.5, 4.5, 300.0, 0.1) for _ in range(3))
    W.label_live([a], W.Wind(13 * W.KT_TO_MS, 310.0, "46086"))
    W.label_live([b], None)
    W.label_live([c], W.Wind(13 * W.KT_TO_MS, 130.0, "46086"))   # against it
    assert a.wind_sea and not a.wind_sea_let_go
    assert not b.wind_sea and not c.wind_sea
    import inspect

    assert "knzy" not in inspect.getsource(W.label_live).lower()


def test_the_owners_case_29_nov():
    """29 Nov 22 PST (30 Nov 06Z): a 4.3 s train from 258°. Under 46086's
    06:00Z reading, 290° at 5.0 m/s (×1.09 to 10 m), it is driven, just;
    under its 06:30Z reading, 300°, it is not (0.90): the case sits on the
    threshold. KNZY's E 4 kt land breeze, which vetoed it until 30 Nov,
    never drove it. Fixed winds: the archive's rows are not re-read here."""

    at_0600 = W.Wind(5.0 * W.STDMET_U10, 290.0, "46086")
    at_0630 = W.Wind(5.0 * W.STDMET_U10, 300.0, "46086")
    knzy = W.Wind(4 * W.KT_TO_MS, 90.0, "KNZY")
    assert W.driven(4.3, 258.0, at_0600, W.LIVE_BETA) is True
    assert W.driven(4.3, 258.0, at_0630, W.LIVE_BETA) is False
    assert W.driven(4.3, 258.0, knzy, W.LIVE_BETA) is False


AT = datetime(2026, 11, 30, 6, tzinfo=timezone.utc)


def _hours(*trains_each_hour, step=1):
    """Hours before AT, newest first: each a list of (period, from, driven)."""

    return [W.Hour(AT - timedelta(hours=step * (k + 1)), tuple(h)) for k, h in enumerate(trains_each_hour)]


def test_let_go_traces_back_to_an_hour_the_wind_drove_it():
    calm = W.Wind(2 * W.KT_TO_MS, 300.0, "46086")
    earlier = _hours([(4.4, 250.0, False)], [(4.6, 255.0, False)], [(4.2, 248.0, True)])
    assert W.let_go(4.3, 252.0, AT, earlier) == 3
    t = Train(0.5, 4.3, 252.0, 0.1)
    W.label_live([t], calm, AT, earlier)
    assert t.wind_sea and t.wind_sea_let_go
    # Driven now is driven, never let go.
    W.label_live([t], W.Wind(13 * W.KT_TO_MS, 255.0, "46086"), AT, earlier)
    assert t.wind_sea and not t.wind_sea_let_go
    # No wind now: no label at all, however the trace reads.
    W.label_live([t], None, AT, earlier)
    assert not t.wind_sea and not t.wind_sea_let_go


def test_nothing_is_filled():
    """A missing spectrum ends the trace, and so does an hour the buoy did
    not list the train: never filled from the hours either side."""

    gap = [W.Hour(AT - timedelta(hours=1), ((4.4, 250.0, False),)),
           W.Hour(AT - timedelta(hours=3), ((4.2, 248.0, True),))]
    assert W.let_go(4.3, 252.0, AT, gap) is None
    unlisted = _hours([(4.4, 250.0, False)], [(13.3, 265.0, False)], [(4.2, 248.0, True)])
    assert W.let_go(4.3, 252.0, AT, unlisted) is None
    # Never driven in the window: no tag, the period alone says nothing.
    assert W.let_go(4.3, 252.0, AT, _hours([(4.4, 250.0, False)], [(4.5, 251.0, None)])) is None


def test_a_trace_cannot_walk_into_another_swell():
    """Each hour must be the same swell as the train labelled, not only as
    the hour after: 4.3 s cannot reach a driven 6.5 s train by small steps."""

    drift = _hours([(5.0, 252.0, False)], [(5.8, 252.0, False)], [(6.5, 252.0, True)])
    assert W.let_go(4.3, 252.0, AT, drift) is None
    turn = _hours([(4.3, 280.0, False)], [(4.3, 310.0, True)])
    assert W.let_go(4.3, 252.0, AT, turn) is None


def test_the_trace_stops_at_trace_h():
    long = _hours(*([[(4.3, 252.0, False)]] * W.TRACE_H + [[(4.3, 252.0, True)]]))
    assert W.let_go(4.3, 252.0, AT, long) is None
    assert W.let_go(4.3, 252.0, AT, long[:W.TRACE_H - 1] + [W.Hour(AT - timedelta(hours=W.TRACE_H),
                                                                    ((4.3, 252.0, True),))]) == W.TRACE_H


def test_gfs_wave_decides_the_forecast():
    t, u = Train(0.6, 4.0, 300.0, 0.2), Train(0.6, 9.0, 300.0, 0.2)
    W.label_model([t, u], 14.0, 305.0)
    assert t.wind_sea and not u.wind_sea
    W.label_model([t], None, None)
    assert not t.wind_sea
    p = Train(0.6, 5.0, 290.0, 0.2)
    W.label_partitions([p], [(0.6, 5.5, 300.0, True), (1.0, 14.0, 200.0, False)])
    assert p.wind_sea
    W.label_partitions([p], [(0.6, 5.5, 300.0, False)])
    assert not p.wind_sea


def test_the_winds_are_read_as_of_the_spectrum():
    """KNZY's :52 report counts for the next :00 spectrum; a reading from
    another hour does not."""

    t = datetime(2026, 11, 5, 17, tzinfo=timezone.utc)
    knzy = W.knzy_at(t)
    assert knzy is not None and round(knzy.speed_ms / W.KT_TO_MS) == 3 and knzy.from_deg == 160.0
    assert W.knzy_at(datetime(1990, 1, 1, tzinfo=timezone.utc)) is None


def test_the_offshore_wind_is_a_wind_never_a_spectrum():
    """§3a forbids a context buoy's spectrum on the chain. The label reads
    46086's standard met wind alone, and labels; it moves no height."""

    from pathlib import Path

    src = (Path(__file__).resolve().parents[1] / "forecast" / "windsea.py").read_text()
    live = src[:src.index("# ------------------------------------------------------------------ the report")]
    assert '"observations"' in live and "spectra" not in live
    assert "hs_m" not in live


def test_a_break_carries_its_buoy_trains_tag():
    """The label judges 46232's sea, and a break's row takes the tag of the
    buoy train it is (`now.wind_sea_of_buoy`), never wave age on its own
    heading. On 30 Nov 03Z (19 PST) the buoy's 4.5 s train from 252° was
    driven by 46086's wind, and every break's row of it, from 214-232°,
    would not have been on its own; at 04Z the same train was let go, at
    the buoy and every break. Hours whose 46086 rows are long settled."""

    from pathlib import Path

    from forecast import now as N
    from forecast.transform import load_spectra

    # The whole archive, not the newest N: two fixed hours age out of any
    # count (limit=200 lost 30 Nov 03Z on 8 Dec). `limit` trims after every
    # row is read, so this costs 0.46 s against 0.27 (2,657 records).
    spectra = {s.time: s for s in load_spectra(Path(W.DEFAULT_DATA_DIR) / "spectra" / "46232")}
    for hour, let_go in ((3, False), (4, True)):
        t = datetime(2026, 11, 30, hour, tzinfo=timezone.utc)
        r = N.build(now=t, spectrum=spectra[t], as_of=True)
        short = [k for k, x in enumerate(r.buoy["trains"]) if x["period_s"] < 8]
        assert len(short) == 1
        sea = r.buoy["trains"][short[0]]
        assert sea["wind_sea"] and bool(sea.get("wind_sea_let_go")) is let_go
        rows = [x for b in r.breaks for x in b.trains if x.get("buoy_train") == short[0]]
        assert {b.id for b in r.breaks if any(x.get("buoy_train") == short[0] for x in b.trains)} \
            == set(N.BREAKS)   # every break has a row of it; South two at 04Z
        assert all(x["wind_sea"] and bool(x.get("wind_sea_let_go")) is let_go for x in rows)
        if not let_go:
            wind = W.offshore_wind(t)
            assert W.driven(sea["period_s"], sea["from_deg"], wind, W.LIVE_BETA) is True
            assert not any(W.driven(x["period_s"], x["from_deg"], wind, W.LIVE_BETA) for x in rows)

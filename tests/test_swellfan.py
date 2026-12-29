"""forecast.swellfan — the fan behind LIVE's Swell card.

The crests it is fitted to come from a solver of its own, so that is held to
Snell's law first; then the table the page carries is held to what the script
makes, and to what it was picked for: missing the crests over Coronado's seabed
by less than any picture that is the same all along the card."""

from __future__ import annotations

import math

import pytest

np = pytest.importorskip("numpy")
pytest.importorskip("scipy")

from forecast import swellfan  # noqa: E402

TABLE = swellfan.stored()


def test_the_solver_turns_a_crest_as_snell_does():
    """Straight contours, shoaling north: a 14 s crest from 230 bends as
    sin(angle) / speed stays what it was."""
    cell = swellfan.CELL
    x, y = np.meshgrid(np.arange(-300, 300) * cell, np.arange(-560, 60) * cell)
    depth = np.clip(-y / 60.0, 2, 400)
    t = swellfan.crests(230, 14, depth, x, y, smooth=0)
    w, checked = 2 * math.pi / 14, 0
    k0 = swellfan.raytrace.wavenumber(w, np.array([400.0]))[0]
    for off in (15_000, 6_000, 3_000, 1_500):
        i, j = int(np.argmin(abs(y[:, 0] + off))), 450
        got = math.degrees(math.atan2(t[i, j + 5] - t[i, j - 5], t[i + 5, j] - t[i - 5, j]))
        k = swellfan.raytrace.wavenumber(w, np.array([depth[i, j]]))[0]
        assert got == pytest.approx(math.degrees(math.asin(math.sin(math.radians(50)) * k0 / k)), abs=1.5), off
        checked += 1
    assert checked == 4


def test_the_page_has_what_the_script_makes():
    """One heading and period of the table, made again."""
    assert TABLE["periods"] == list(swellfan.PERIODS)
    assert [r[0] for r in TABLE["rows"]] == list(swellfan.HEADINGS)
    for heading, period in ((270, 14), (170, 8)):
        _, x, cells = TABLE["rows"][swellfan.HEADINGS.index(heading)]
        got = swellfan.cell(swellfan.seen(heading, period), x, period)
        want = cells[swellfan.PERIODS.index(period)]
        assert got[0] == pytest.approx(want[0], rel=.02), (heading, period)
        assert got[1:] == pytest.approx(want[1:], abs=1), (heading, period)


@pytest.mark.parametrize("heading,period", [(277, 14.3), (210, 16.7)])
def test_it_is_nearer_the_crests_than_any_picture_that_only_slides(heading, period):
    """Owner's pick over three that slid along the card, for being most like
    Coronado. The best a sliding picture can do is the crests' mean lean at
    each height; the fan beats it, and its spacing is within a quarter."""
    crest = swellfan.seen(heading, period)
    x = TABLE["rows"][min(range(len(TABLE["rows"])), key=lambda i: abs(TABLE["rows"][i][0] - heading))][1]
    lean_miss, gap_miss, _, _ = swellfan.fit(crest, x)
    _, y, lean, _ = crest
    slid = math.sqrt(sum(((lean[y == v] - lean[y == v].mean()) ** 2).sum() for v in np.unique(y)) / len(y))
    assert lean_miss < slid
    assert lean_miss < 10 and gap_miss < .25


def test_the_headings_are_the_ones_that_arrive():
    """160 and 170 are in it (owner's question, 2026-12-29) and nothing
    further south: Baja is in the way, and 46232 all but never reads it."""
    from forecast.bending import arriving
    from forecast.nearshore import BREAKS, Table

    tables = [Table.load(b) for b in BREAKS]
    best = {h: max(arriving(t, 1 / 14.3, h)[1] for t in tables) for h in (140, 170)}
    assert best[140] < .1 < best[170]
    assert min(swellfan.HEADINGS) == 160

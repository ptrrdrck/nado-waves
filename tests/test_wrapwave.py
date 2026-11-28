"""forecast.wrapwave's bookkeeping (handoff 27f, report only): the chain's
transfer per offshore heading is the tables' own energy, and swapping a
transfer in, friction held cell by cell, gives the shipped energy back when
the transfer swapped in is the rays' own."""

from __future__ import annotations

import math

import pytest

np = pytest.importorskip("numpy")

from forecast import wrapwave as ww  # noqa: E402
from forecast.nearshore import load_tables  # noqa: E402


def _uniform_grid(value: float = 1.0) -> list[float]:
    return [value] * 360


def test_the_rays_transfer_per_heading_is_the_tables_energy():
    table = load_tables()["coronado_center"]
    f = 0.07
    near = min(table.by_freq, key=lambda t: abs(t - f))
    cells = np.arange(0.5, 360.0, 1.0)
    k2 = ww.ray_transfer("coronado_center", f, cells)
    total = sum(r.diff_gain * r.width_rad for r in table.by_freq[near] if r.diff_gain > 0)
    assert float(np.sum(k2) * math.radians(1.0)) == pytest.approx(total, rel=1e-9)


def test_swapping_in_the_rays_own_transfer_gives_the_shipped_energy_back():
    """A uniform sea: the swap reads the model's transfer at 0.1° headings
    against the density, and the rays' cells at their own headings; with the
    rays' own transfer swapped in and a made-up friction per cell, the energy
    after friction is the rays' own to rounding."""

    table = load_tables()["coronado_center"]

    class Uniform:
        frequencies = [0.07]

    grids = {0: _uniform_grid(0.3)}
    cells = ww.ray_cells(table, Uniform, grids, None)
    before, _ = cells[0]
    rng = np.random.default_rng(1)
    after = before * rng.uniform(0.5, 1.0, before.size)
    heads = np.round(np.arange(200.0, 325.0, ww.HEADING_STEP), 4)
    per_cell = ww.ray_transfer("coronado_center", 0.07, np.arange(200.5, 325.0, 1.0))
    k2 = per_cell[(np.floor(heads + 1e-9) - 200).astype(int)]
    e, model_b, rays_b = ww.swap_energy(0, 0.07, Uniform, grids[0], (before, after), (heads, k2))
    assert model_b == pytest.approx(rays_b, rel=1e-9)
    assert e == pytest.approx(after.sum(), rel=1e-9)


def test_a_bins_sub_frequencies_split_it_evenly():
    subs = ww.sub_frequencies(0.0675, 0.0725, 5)
    assert np.allclose(np.diff(subs), 0.001)
    assert subs.mean() == pytest.approx(0.07)


def test_the_grid_is_a_fifteenth_of_the_5_m_wavelength_or_finer():
    from forecast.raytrace import wavenumber

    for f in (0.035, 0.07, 0.1, 0.2):
        lam = 2 * math.pi / float(wavenumber(2 * math.pi * f, np.array([5.0]))[0])
        assert ww.spacing(f) <= lam / 15.0

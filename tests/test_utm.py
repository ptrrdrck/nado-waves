"""forecast.utm — the projection every grid lookup depends on."""

from __future__ import annotations

import math

import pytest

from forecast.utm import convergence, from_utm, to_utm


def test_a_known_point():
    """The UTM 11 central meridian at the equator is (500000, 0) by definition,
    and 117 W on it stays on the false easting at any latitude."""

    assert to_utm(0.0, -117.0) == pytest.approx((500000.0, 0.0), abs=1e-6)
    easting, _ = to_utm(32.7, -117.0)
    assert easting == pytest.approx(500000.0, abs=1e-6)


def test_it_matches_a_projection_library_to_the_millimetre():
    """Point Loma's tip, projected by GDAL (rasterio.warp) to EPSG:26911 on
    2026-09-25: the reference, stored rather than recomputed so the test needs
    no projection library."""

    x, y = to_utm(32.6657656, -117.2395835)
    assert (x, y) == pytest.approx((477535.076, 3614260.029), abs=0.01)


@pytest.mark.parametrize("lat,lon", [(32.517, -117.425), (32.68, -117.18), (32.40, -117.25)])
def test_round_trip(lat, lon):
    back = from_utm(*to_utm(lat, lon))
    assert back == pytest.approx((lat, lon), abs=1e-8)


def test_grid_north_is_not_true_north():
    """A TRUE bearing plus the convergence is the grid's. From North to a
    cell of Point Loma's tip the WGS84 geodesic is 242.1486 (PROJ,
    2026-12-28); the grid's own bearing between them is 0.105 more."""

    a, b = (32.6858403, -117.19484245), (32.66601417, -117.23918504)
    (x0, y0), (x1, y1) = to_utm(*a), to_utm(*b)
    grid = math.degrees(math.atan2(x1 - x0, y1 - y0)) % 360
    assert convergence(*a) == pytest.approx(0.1052, abs=1e-3)
    assert grid - convergence(*a) == pytest.approx(242.1486, abs=2e-3)
    assert convergence(32.7, -117.0) == pytest.approx(0.0, abs=1e-9)

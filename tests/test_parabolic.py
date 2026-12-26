"""forecast.parabolic against its known answers (handoff 27f, report only).

The wave-resolving check on the ray method has to be right where the answer
is known before its word on the wrap round Point Loma means anything:
Sommerfeld's half-plane (and the exact one-way field of an absorbing
aperture), a planar beach (Snell and Ks²·Kr², on the chain's own test
seabed, beside the chain's own rays), and its own exactness (the adjoint is
the forward march transposed; the unrotated march keeps the energy flux).
These are the fast versions; `python -m forecast.parabolic --check` runs the
full set the report quotes.
"""

from __future__ import annotations

import math

import pytest

np = pytest.importorskip("numpy")
pytest.importorskip("scipy")

from forecast import parabolic as pb  # noqa: E402
from forecast.raytrace import G, speeds, wavenumber  # noqa: E402


def _rational(coef, y):
    s0, a, b = coef
    y = np.asarray(y, complex)[:, None]
    return s0 + np.sum(a * y / (1 + b * y), axis=1)


def test_the_square_root_is_exact_to_70_degrees_and_in_shallow_water():
    gam = np.radians([0.0, 30.0, 45.0, 60.0, 70.0])
    s = _rational(pb.SQRT, -np.sin(gam) ** 2)
    assert np.max(np.abs(s - np.cos(gam)) / np.cos(gam)) < 1e-6
    # X up to 24: water four to five times the column's reference wavenumber.
    x = np.array([3.0, 8.0, 15.0, 24.0])
    s = _rational(pb.SQRT, x)
    assert np.max(np.abs(s - np.sqrt(1 + x)) / np.sqrt(1 + x)) < 1e-4


def test_evanescent_waves_decay():
    s = _rational(pb.SQRT, -np.logspace(0.01, 3, 60))
    assert (s.imag > 0).all()


def test_the_readouts_quarter_powers():
    for beta, (t0, p, q) in ((0.25, pb.QUARTER), (-0.25, pb.MINUS_QUARTER)):
        y = np.array([-0.75, -0.5, 0.0, 3.0, 15.0])
        f = t0 + np.sum(p / (1 + q * y[:, None]), axis=1)
        # The approximant's own error, 7e-8 at y = 15, whatever the processor.
        assert np.max(np.abs(f - (1 + y) ** beta) / (1 + y) ** beta) < 1e-6
    # At β = ½ the same construction is the square root's closed form.
    y = np.linspace(-0.9, 40.0, 60)[:, None]
    (s0, a, b), (t0, p, q) = pb.sqrt_coefficients(), pb.power_coefficients(0.5)
    root = s0 + np.sum(a * y / (1 + b * y), axis=1)
    assert np.max(np.abs((t0 + np.sum(p / (1 + q * y), axis=1)) / root - 1)) < 1e-10


def test_the_adjoint_is_the_forward_march_transposed():
    assert pb.adjoint_control() < 1e-9


def test_the_unrotated_march_keeps_the_energy_flux():
    assert pb.flux_control(n_steps=300) < 1e-10


def test_sommerfelds_solution_is_what_it_should_be():
    k = 2 * math.pi / 100.0
    alpha = math.radians(300.0)
    beta = 300.0 - 180.0
    kr = np.array([k * 5000.0])
    assert abs(pb.half_plane(kr, np.radians([beta]), alpha))[0] ** 2 == pytest.approx(0.25, abs=1e-9)
    assert abs(pb.half_plane(kr, np.radians([beta - 60.0]), alpha))[0] ** 2 < 1e-3
    lit = abs(pb.half_plane(kr, np.radians([beta + 60.0]), alpha))[0] ** 2
    assert lit == pytest.approx(1.0, abs=0.05)
    # The soft screen's field vanishes on both its faces.
    on = pb.half_plane(k * np.array([300.0, 900.0]), np.array([1e-9, 2 * math.pi - 1e-9]), alpha, "soft")
    assert np.max(np.abs(on)) < 1e-5


def test_behind_a_black_screen_the_model_gives_the_one_way_answer():
    res = pb.sommerfeld_control(0.0, radii=(8, 12))
    sm = pb.sommerfeld_summary(res)
    assert sm["one_way_median"] < 0.002
    assert sm["median"] < 0.01


def test_a_plane_wave_at_55_degrees_crosses_a_flat_sea_unchanged():
    """The matched sides and the Fresnel margins: steep waves are where
    damping sides and narrow margins went wrong (0.71-1.07 of the wave)."""

    period, gamma0, run = 10.0, 55.0, 6000.0
    omega = 2 * math.pi / period
    l0 = G * period ** 2 / (2 * math.pi)
    h = 0.75 * l0
    dx = 2 * math.pi / float(wavenumber(omega, np.array([h]))[0]) / 12.0
    margin, taper = pb.edge_margin(l0, run, gamma0)
    side = 3000.0
    half = run * math.tan(math.radians(gamma0)) + margin + taper + side
    frame = pb.Frame(0.0, 0.0, 90.0, dx, int(run / dx) + 2, int(2 * half / dx), -half)
    flat = lambda e, n: np.full(np.shape(e), h)  # noqa: E731
    sides = frame.sides(omega, side, taper)
    rec = pb.Receiver("r", run - 30.0, 0.5 * run * math.tan(math.radians(gamma0)), ("phi", "dx", "dy"))
    g = pb.adjoint(frame, frame.depth_grid(flat), flat, omega, [rec], sides=sides)
    frm = (90.0 - gamma0 + 180.0) % 360.0
    v = pb.project(frame, flat, omega, g, np.array([frm]), sides=sides)
    inc = (0.5 * G / omega) / float(speeds(omega, np.array([h]))[1][0])
    assert abs(v[("r", "phi")][0]) ** 2 / inc == pytest.approx(1.0, abs=0.01)
    arrive = pb.flux_from(v[("r", "phi")], v[("r", "dx")], v[("r", "dy")], frame)[0]
    assert ((arrive - frm + 180.0) % 360.0) - 180.0 == pytest.approx(0.0, abs=0.2)


def test_a_planar_beach_gives_snell_and_shoaling():
    for r in pb.planar_control(8.0, [-45.0, 0.0, 25.0], depths=(10.0,)):
        assert r["ratio"] == pytest.approx(1.0, abs=0.01), r
        assert abs(r["dir_err"]) < 0.3, r


def test_the_chains_rays_on_the_same_beach():
    for r in pb.planar_rays(8.0, [-45.0, 0.0, 25.0]):
        assert r["ratio"] == pytest.approx(1.0, abs=0.005), r

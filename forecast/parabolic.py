"""A wave-resolving check on the ray method: a wide-angle parabolic mild-slope model.

    python -m forecast.parabolic --check      # the known-answer controls, printed

PRECOMPUTE AND REPORT ONLY (handoff item 27f). Needs numpy and scipy
(requirements-precompute.txt). Nothing on the forecast path imports it and
nothing it writes is read by the forecast. For one frequency at a time it
computes how much of a plane wave arriving from each offshore heading reaches
a point near the beach, by a method that does refraction and diffraction
TOGETHER: the question BRIEFING §60-§63a left, since every test of the wrap
round Point Loma so far ran inside the ray method (`forecast.raytrace`), which
refracts by rays and adds diffraction edge by edge.

THE EQUATION. Berkhoff's mild-slope equation, div(c·cg·grad η) + k²·c·cg·η = 0,
in Helmholtz form for φ = √(c·cg)·η: ∇²φ + k²φ = 0. The exact transformation
adds −∇²√(c·cg)/√(c·cg) to k²; the rays carry only c and cg, so it is left out
and `curvature` puts it in as a control. Solved one way along a march axis x
(the wave's general direction of travel), y across it to the left:

    ∂u/∂x = iΛu,   Λ = √(k² + ∂²/∂y²),   u = Λ^½·φ

u is the energy-flux variable: Σ|u|² across a column is the flux through it,
so marching u keeps E·cg·cos θ along the march as a ray tube does (Snell and
shoaling). Marching φ would not: it would be wrong by the cosine of the angle
to the axis, 90% at 60°.

THE SQUARE ROOT. Λ = k_r·√(I + X), X = (K² + D₂)/k_r² − I, with K = diag(k)
the local wavenumber, D₂ the three-point ∂²/∂y² and k_r the column's smallest
k: the operator is exact in k across the column, and √(1 + X) is the rotated
Padé approximant in partial fractions (Milinazzo, Zala & Brooke 1997),
`N_PADE` = 16 terms, rotation `ROTATION_DEG` = 1°. Relative error: 1e-15 to
60° off the axis, 1e-10 at 70°; 1e-9, 7e-7 and 1e-5 for 5 m water against
deep water at 14.3, 20 and 25 s (k 3.2, 4.5 and 5.6 times the reference);
evanescent waves decay. A step is the reference phase e^{i·s₀·k_r·Δx} (Strang-split, with any
damping) around one Crank-Nicolson solve per Padé term, a symmetric
tridiagonal system (LAPACK's zgtsv), the terms' order reversed every other
step. Chosen by measurement: the local-k form K^½·√(I + K⁻¹D₂K⁻¹)·K^½ was
exact on a planar beach crossed along the axis and 3-12% out with the axis
turned 30° (depth varying along the column, the operators not commuting); a
30° rotation gained up to 8% at 60° over a 30 km march (each term's
Crank-Nicolson factor is not unitary once its coefficient is complex); no
rotation leaves evanescent waves undamped. At 1°: flux kept to 5e-5 over
2,000 steps at 45°.

THE GRID. Square cells Δx = Δy on a grid rotated to the march axis
(`Frame`), each column's depth read off any depth field: the chain's own
`raytrace.Bathymetry` for the real seabed. Water shallower than `H_ABSORB` +
`H_RAMP` is damped, fully at `H_ABSORB` and on land, so a beach and a headland
absorb and nothing reflects: as with the rays, where a ray that lands is lost.
The grid's two sides absorb by a perfectly matched layer and a weak damping
(`Frame.sides`, `SIDE_GAMMA_DEG`): damping alone reflected steep waves (a
plane wave at 45-65° read 0.71-1.07 of itself). The incident wave is tapered
inside them and kept `EDGE_U` Fresnel widths, measured across the beam, from
every stationary point it feeds (`edge_margin`): with fixed margins a flat-sea
plane wave read 0.91-1.05 at 22 s and 55-70°, with the rule 0.998-1.004 for
10-25 s and 30-65°.

BACKWARD, LIKE THE CHAIN. `forward` carries plane waves from a start line in
deep water toward the beach and reads them at receivers. Its exact discrete
adjoint (`adjoint`) marches each receiver's readout back to the start line
once, and the readout for EVERY offshore heading is then one sum over the start
line (`project`): the wave-resolving twin of the chain's backward rays. The two
agree to rounding (the `--check` control).

WHAT IT IS NOT. One way: nothing travels against the axis, so no reflection
(the rays have none either), and nothing turned more than ~75° from the axis,
which is why the axis is chosen per sector of headings. Linear, no currents,
no wind, no breaking and no bottom friction (the report holds the shipped
chain's friction for both methods). A model: it can cross-check the ray
method, never verify a forecast.
"""

from __future__ import annotations

import argparse
import math
import sys
from dataclasses import dataclass
from typing import Callable

import numpy as np
from scipy.linalg.lapack import zgtsv
from scipy.special import fresnel, hankel1

from .raytrace import G, speeds, wavenumber

#: Padé terms in the square root and the readouts' quarter powers.
N_PADE = 16
#: Rotation of the Padé branch cut, degrees: enough to damp evanescent waves
#: (a mode at Y = −20 keeps under 1% over 100 steps), small enough that each
#: Crank-Nicolson factor stays within 0.15% of unitary over a 30 km march.
ROTATION_DEG = 1.0
#: Water this shallow (below MSL) and land are fully absorbing; the damping
#: ramps in over the H_RAMP above it. The rays stop at `raytrace.H_LAND`
#: (0.3 m); resolving the shortest waves down there would cost a grid four
#: times finer, so the control moves it (1 / 2 / 3 m).
H_ABSORB = 2.0
H_RAMP = 1.0
#: Full absorption per grid cell, e^{-0.5} a step: a wave is gone ~10 cells in.
LAND_DAMP_PER_CELL = 0.5
#: The grid's two sides absorb over this width (or `SIDE_L0` deep-water
#: wavelengths, if wider) in two ways: a perfectly matched layer, y stretched
#: into the complex plane (1 + iσ, σ quadratic), which keeps e^{-10} of a wave
#: crossing it at `SIDE_GAMMA_DEG` or more to the axis and more the steeper it
#: goes; and a weak damping per metre of march for the waves nearer the axis,
#: e^{-10} at `SIDE_GAMMA_DEG` and less. Damping alone reflects: measured on a
#: flat bottom at 16 s, a plane wave at 45-65° to the axis read 0.71-1.07 of
#: itself with a 3-8 km damping sponge (the reflection reaching the receiver).
SPONGE_M = 3000.0
SIDE_L0 = 4.0
SIDE_GAMMA_DEG = 10.0
#: The incident wave is cosine-tapered to zero over this (or `SIDE_L0`
#: deep-water wavelengths), inside the absorbing sides.
TAPER_M = 3000.0
#: How far the incident wave's tapered edge must stay from a receiver's
#: stationary point on the start line: this many Fresnel widths measured
#: ACROSS the beam (`edge_margin`). Steep incidence shrinks the across-beam
#: distance by cos γ and lengthens the path by 1/cos γ: with fixed margins a
#: flat-bottom plane wave read 0.91-1.05 of itself at 22 s and 55-70°; with
#: this rule 0.998-1.004 for 10-25 s and 30-65°.
EDGE_U = 4.0
#: Depth taken where no grid covers a point: deep water, as the rays' straight
#: legs assume beyond the grids.
DEEP_M = 5000.0
#: Headings further than this from the axis are not read (NaN).
GAMMA_MAX_DEG = 75.0


# ------------------------------------------------------------------ Padé

def sqrt_coefficients(n: int = N_PADE, rotation_deg: float = ROTATION_DEG) -> tuple[complex, np.ndarray, np.ndarray]:
    """√(1 + Y) ≈ s0 + Σ_j A_j·Y/(1 + B_j·Y).

    The [n/n] Padé approximant of √(1 + Z) in partial fractions has a closed
    form, a_j = 2/(2n+1)·sin²(jπ/(2n+1)), b_j = cos²(jπ/(2n+1)); rotated,
    √(1 + Y) = e^{iα/2}·√(1 + Z) with Z = e^{−iα}(1 + Y) − 1, rewritten in Y."""

    j = np.arange(1, n + 1)
    a = 2.0 / (2 * n + 1) * np.sin(j * math.pi / (2 * n + 1)) ** 2
    b = np.cos(j * math.pi / (2 * n + 1)) ** 2
    alpha = math.radians(rotation_deg)
    rho = np.exp(-1j * alpha)
    eps = rho - 1.0
    phase = np.exp(0.5j * alpha)
    s0 = phase * (1.0 + np.sum(a * eps / (1.0 + b * eps)))
    A = phase * a * rho / (1.0 + b * eps) ** 2
    B = b * rho / (1.0 + b * eps)
    return complex(s0), A.astype(complex), B.astype(complex)


def _binomial(beta: float, m: int) -> float:
    out = 1.0
    for i in range(m):
        out *= (beta - i) / (i + 1)
    return out


def power_coefficients(beta: float, n: int = N_PADE,
                       rotation_deg: float = ROTATION_DEG) -> tuple[complex, np.ndarray, np.ndarray]:
    """(1 + Y)^β ≈ t0 + Σ_m P_m/(1 + Q_m·Y): the [n/n] Padé approximant of
    (1 + Z)^β from its binomial series, in partial fractions over the
    denominator's roots, rotated as `sqrt_coefficients`. For the readouts
    Λ^{±½}, which need (1 + Y)^{±¼}."""

    c = np.array([_binomial(beta, m) for m in range(2 * n + 1)])
    # Denominator q (q_0 = 1): Σ_{j=0..n} q_j·c_{k−j} = 0 for k = n+1..2n.
    mat = np.array([[c[k - j] for j in range(1, n + 1)] for k in range(n + 1, 2 * n + 1)])
    q = np.concatenate([[1.0], np.linalg.solve(mat, -c[n + 1:2 * n + 1])])
    p = np.array([sum(q[j] * c[k - j] for j in range(k + 1)) for k in range(n + 1)])
    poles = np.roots(q[::-1])
    residues = np.poly1d(p[::-1])(poles) / np.polyder(np.poly1d(q[::-1]))(poles)
    c_inf = p[n] / q[n]
    P, Q = -residues / poles, -1.0 / poles
    alpha = math.radians(rotation_deg)
    rho = np.exp(-1j * alpha)
    eps = rho - 1.0
    phase = np.exp(1j * alpha * beta)
    return (complex(phase * c_inf), (phase * P / (1.0 + Q * eps)).astype(complex),
            (Q * rho / (1.0 + Q * eps)).astype(complex))


SQRT = sqrt_coefficients()
QUARTER = power_coefficients(0.25)
MINUS_QUARTER = power_coefficients(-0.25)


# ------------------------------------------------------------------ tridiagonal algebra

def _mul(dl, d, du, v: np.ndarray) -> np.ndarray:
    out = d[:, None] * v
    out[1:] += dl[:, None] * v[:-1]
    out[:-1] += du[:, None] * v[1:]
    return out


def _solve(dl, d, du, b: np.ndarray) -> np.ndarray:
    *_, x, info = zgtsv(dl, d, du, b)
    if info != 0:
        raise np.linalg.LinAlgError(f"zgtsv info {info}")
    return x


def transverse(ny: int, dx: float, layer: float = 0.0, sigma_max: float = 0.0) -> tuple[np.ndarray, np.ndarray]:
    """(main, off) diagonals of the transverse operator: D₂ = ∂²/∂y² by
    three points, zero beyond the column, with `layer` metres at each side
    stretched y → ∫(1 + iσ)dy, σ = sigma_max·(d/layer)², d into the layer.
    Symmetrised (a diagonal similarity that is 1 outside the layers), so the
    operator stays complex symmetric and its transpose is itself."""

    inv2 = 1.0 / dx ** 2
    j = np.arange(ny, dtype=float)
    half = j[:-1] + 0.5

    def sig(pos):
        if layer <= 0 or sigma_max <= 0:
            return np.zeros_like(pos)
        d = np.maximum(layer - np.minimum(pos, (ny - 1) - pos) * dx, 0.0) / layer
        return sigma_max * d * d

    s_node = 1.0 + 1j * sig(j)
    s_half = 1.0 + 1j * sig(half)
    # The half-nodes beyond each end, for the end rows' diagonal.
    s_lo = 1.0 + 1j * sig(np.array([-0.5]))[0]
    s_hi = 1.0 + 1j * sig(np.array([ny - 0.5]))[0]
    left = np.concatenate([[s_lo], s_half])
    right = np.concatenate([s_half, [s_hi]])
    main = -(1.0 / left + 1.0 / right) / s_node * inv2
    off = inv2 / (np.sqrt(s_node[:-1] * s_node[1:]) * s_half)
    return main.astype(complex), off.astype(complex)


def _x_diagonals(k: np.ndarray, kr: float, tr) -> tuple[np.ndarray, np.ndarray]:
    """X = (K² + D₂)/k_r² − I: its main and off diagonals."""

    main, off = tr
    return (k * k + main) / (kr * kr) - 1.0, off / (kr * kr)


def step(u: np.ndarray, k: np.ndarray, damp: np.ndarray, dx: float, tr,
         reverse: bool = False, transpose: bool = False, coef=None) -> np.ndarray:
    """One march step of length `dx` through a column whose wavenumber is
    `k` and damping (per metre) `damp`, on u (rows × fields); `tr` the
    transverse operator (`transverse`).

    Λ = k_r·√(I + X), X = (K² + D₂)/k_r² − I, k_r the column's smallest k: the
    step is e^{(i·s0·k_r − damp)·dx/2}, one Crank-Nicolson solve per Padé
    term, the same half again; per term (I + (B − iβ)X)·u⁺ = (I + (B + iβ)X)·u⁻,
    β = k_r·A·dx/2, both factors symmetric tridiagonal. The operator is exact
    in k across the column: an earlier form, K^½·√(I + K⁻¹D₂K⁻¹)·K^½, was 3-12%
    out on a planar beach crossed at 30° to the axis, where depth varies along
    the column. `transpose` applies the step's exact transpose, for
    `adjoint`."""

    s0, A, B = SQRT if coef is None else coef
    kr = float(k.min())
    d, off = _x_diagonals(k, kr, tr)
    e = np.exp((1j * s0 * kr - damp) * (0.5 * dx))[:, None]
    order = list(range(len(A) - 1, -1, -1) if reverse else range(len(A)))
    if transpose:
        order.reverse()
    w = u * e
    for j in order:
        beta = 0.5 * dx * kr * A[j]
        cm, cp = B[j] - 1j * beta, B[j] + 1j * beta
        lo, ld = cm * off, 1.0 + cm * d
        ro, rd = cp * off, 1.0 + cp * d
        if transpose:
            w = _mul(ro, rd, ro, _solve(lo, ld, lo, w))
        else:
            w = _solve(lo, ld, lo, _mul(ro, rd, ro, w))
    return w * e


def lam_half(v: np.ndarray, k: np.ndarray, tr, sign: int) -> np.ndarray:
    """Λ^{±½}·v = k_r^{±½}·(I + X)^{±¼}·v (symmetric), each Padé term
    (I + Q·X)^{−1} one tridiagonal solve."""

    t0, P, Q = QUARTER if sign > 0 else MINUS_QUARTER
    kr = float(k.min())
    d, off = _x_diagonals(k, kr, tr)
    out = t0 * v
    for pm, qm in zip(P, Q):
        o = qm * off
        out = out + pm * _solve(o, 1.0 + qm * d, o, v)
    return (kr ** (0.5 * sign)) * out


# ------------------------------------------------------------------ the grid

@dataclass
class Sides:
    """What a frame's two sides do at one frequency: the damping per metre of
    march across the column, the transverse operator with its matched layer,
    and the incident wave's taper."""

    damp: np.ndarray
    tr: tuple[np.ndarray, np.ndarray]
    taper: np.ndarray
    width: float


@dataclass
class Frame:
    """A grid rotated to the march axis. Column i sits at x = i·dx (0..nx),
    row j at y = y0 + j·dx (0..ny−1); +x points along compass `bearing` (the
    direction of travel), +y to its left. (e0, n0) is the map point (UTM
    easting, northing) of x = 0, y = 0: the chain's frame, whose grid north
    it treats as north."""

    e0: float
    n0: float
    bearing: float
    dx: float
    nx: int
    ny: int
    y0: float

    @property
    def ex(self) -> tuple[float, float]:
        b = math.radians(self.bearing)
        return math.sin(b), math.cos(b)

    @property
    def ey(self) -> tuple[float, float]:
        b = math.radians(self.bearing)
        return -math.cos(b), math.sin(b)

    @property
    def ys(self) -> np.ndarray:
        return self.y0 + self.dx * np.arange(self.ny)

    def to_map(self, x, y):
        (ax, ay), (bx, by) = self.ex, self.ey
        return self.e0 + x * ax + y * bx, self.n0 + x * ay + y * by

    def to_frame(self, e, n):
        (ax, ay), (bx, by) = self.ex, self.ey
        de, dn = np.asarray(e) - self.e0, np.asarray(n) - self.n0
        return de * ax + dn * ay, de * bx + dn * by

    def column_depth(self, depth: Callable, x: float) -> np.ndarray:
        e, n = self.to_map(np.full(self.ny, float(x)), self.ys)
        h = np.asarray(depth(e, n), float)
        return np.where(np.isfinite(h), h, DEEP_M)

    def depth_grid(self, depth: Callable, chunk: int = 64) -> np.ndarray:
        """Depth at every step's midpoint x = (i + ½)·dx, i = 0..nx−1 (float32)."""

        out = np.empty((self.nx, self.ny), np.float32)
        ys = self.ys
        for i0 in range(0, self.nx, chunk):
            i1 = min(i0 + chunk, self.nx)
            xs = (np.arange(i0, i1) + 0.5) * self.dx
            xx, yy = np.meshgrid(xs, ys, indexing="ij")
            e, n = self.to_map(xx.ravel(), yy.ravel())
            h = np.asarray(depth(e, n), float)
            out[i0:i1] = np.where(np.isfinite(h), h, DEEP_M).reshape(i1 - i0, self.ny)
        return out

    def sides(self, omega: float, width: float | None = None, taper: float | None = None) -> Sides:
        """The absorbing sides at frequency ω (`SPONGE_M`, `SIDE_L0`,
        `SIDE_GAMMA_DEG`) and the taper inside them (`TAPER_M`)."""

        k0 = omega * omega / G
        l0 = 2.0 * math.pi / k0
        width = width if width is not None else max(SPONGE_M, SIDE_L0 * l0)
        taper = taper if taper is not None else max(TAPER_M, SIDE_L0 * l0)
        g = math.radians(SIDE_GAMMA_DEG)
        d = np.minimum(np.arange(self.ny), np.arange(self.ny)[::-1]) * self.dx
        into = np.clip((width - d) / width, 0.0, 1.0)
        damp = (30.0 * math.tan(g) / width) * into * into
        tr = transverse(self.ny, self.dx, width, 30.0 / (k0 * math.sin(g) * width))
        inner = d - width
        tap = np.where(inner <= 0, 0.0, np.where(inner >= taper, 1.0,
                       0.5 - 0.5 * np.cos(math.pi * np.clip(inner / taper, 0.0, 1.0))))
        return Sides(damp, tr, tap, width)


def edge_margin(l0: float, run: float, gamma_deg: float, u_min: float = EDGE_U) -> tuple[float, float]:
    """(margin, taper): how far along the start line a heading's stationary
    point must be from where the incident wave starts to taper, and how wide
    the taper should be, for a receiver `run` metres down the axis. The
    Fresnel width across the beam at the receiver is √(λ0·run/(2·cos γ));
    the margin is `u_min` of them across the beam (÷ cos γ along the line),
    plus 2 km; the taper two of them."""

    c = math.cos(math.radians(min(abs(gamma_deg), 80.0)))
    fres = math.sqrt(l0 * max(run, 1.0) / (2.0 * c))
    return u_min * fres / c + 2000.0, max(TAPER_M, 2.0 * fres / c)


def medium(h: np.ndarray, omega: float, side_damp: np.ndarray, dx: float,
           h_absorb: float = H_ABSORB, land_damp: float = LAND_DAMP_PER_CELL) -> tuple[np.ndarray, np.ndarray]:
    """(k, damping per metre) for one column of depths below MSL."""

    h = np.asarray(h, float)
    k = wavenumber(omega, np.maximum(h, h_absorb))
    s = np.clip((h_absorb + H_RAMP - h) / H_RAMP, 0.0, 1.0)
    return k, (land_damp / dx) * s * s + side_damp


# ------------------------------------------------------------------ readouts

@dataclass
class Receiver:
    """A point read in the frame: (x, y) in metres, and what is read there:
    "phi" gives η (φ/√p), "dx" and "dy" give ∂φ/∂x and ∂φ/∂y over √p, so
    Im(conj(η)·(∂x, ∂y)) is the energy flux's direction."""

    name: str
    x: float
    y: float
    kinds: tuple[str, ...] = ("phi",)


def _lagrange(t: float, derivative: bool = False) -> np.ndarray:
    """Four-point weights at rows j0−1..j0+2 for a point t ∈ [0, 1) past j0."""

    if derivative:
        return np.array([-(3 * t * t - 6 * t + 2) / 6, (3 * t * t - 4 * t - 1) / 2,
                         -(3 * t * t - 2 * t - 2) / 2, (3 * t * t - 1) / 6])
    return np.array([-t * (t - 1) * (t - 2) / 6, (t + 1) * (t - 1) * (t - 2) / 2,
                     -(t + 1) * t * (t - 2) / 2, (t + 1) * t * (t - 1) / 6])


def _readout_vectors(frame: Frame, rec: Receiver, k: np.ndarray, p: float, tr) -> list[np.ndarray]:
    """Row vectors r with value = r·u at the receiver's own x, one per kind."""

    pos = (rec.y - frame.y0) / frame.dx
    j0 = int(math.floor(pos))
    t = pos - j0
    if j0 < 1 or j0 + 2 >= frame.ny:
        raise ValueError(f"{rec.name}: outside the frame's rows")
    vecs = []
    for kind in rec.kinds:
        e = np.zeros((frame.ny, 1), complex)
        if kind == "phi":
            e[j0 - 1:j0 + 3, 0] = _lagrange(t)
            vecs.append(lam_half(e, k, tr, -1)[:, 0] / math.sqrt(p))
        elif kind == "dy":
            e[j0 - 1:j0 + 3, 0] = _lagrange(t, True) / frame.dx
            vecs.append(lam_half(e, k, tr, -1)[:, 0] / math.sqrt(p))
        elif kind == "dx":
            e[j0 - 1:j0 + 3, 0] = _lagrange(t)
            vecs.append(1j * lam_half(e, k, tr, +1)[:, 0] / math.sqrt(p))
        else:
            raise ValueError(kind)
    return vecs


def _p(omega: float, h: float) -> float:
    c, cg, _ = speeds(omega, np.array([max(h, 1e-3)]))
    return float(c[0] * cg[0])


# ------------------------------------------------------------------ marches

def _step_medium(frame: Frame, grid: np.ndarray, i: int, omega: float, sides: Sides,
                 h_absorb: float, kfix: Callable | None, land_damp: float):
    k, damp = medium(grid[i], omega, sides.damp, frame.dx, h_absorb, land_damp)
    return (kfix(i, k) if kfix else k), damp


def adjoint(frame: Frame, grid: np.ndarray, depth: Callable, omega: float,
            receivers: list[Receiver], i_start: int = 0, h_absorb: float = H_ABSORB,
            sides: Sides | None = None, kfix: Callable | None = None,
            land_damp: float = LAND_DAMP_PER_CELL) -> dict:
    """Each receiver's readouts marched back to column `i_start`: {(name,
    kind): g}, g·u(x_start) being the readout of the field u started there.
    The exact transpose of `forward`, step for step."""

    sides = sides or frame.sides(omega)
    keys, starts = [], []
    for rec in receivers:
        i_r = int(math.floor(rec.x / frame.dx))
        if not i_start <= i_r < frame.nx:
            raise ValueError(f"{rec.name}: x {rec.x:.0f} m outside columns {i_start}..{frame.nx}")
        delta = rec.x - i_r * frame.dx
        h_r = frame.column_depth(depth, rec.x)
        k_r, _ = medium(h_r, omega, sides.damp, frame.dx, h_absorb)
        p_r = _p(omega, float(np.interp(rec.y, frame.ys, h_r)))
        vecs = _readout_vectors(frame, rec, k_r, p_r, sides.tr)
        if delta > 1e-9:
            hm = frame.column_depth(depth, i_r * frame.dx + 0.5 * delta)
            km, dm = medium(hm, omega, sides.damp, frame.dx, h_absorb, land_damp)
            vecs = [step(v[:, None], km, dm, delta, sides.tr, transpose=True)[:, 0] for v in vecs]
        for kind, v in zip(rec.kinds, vecs):
            keys.append((rec.name, kind))
            starts.append((i_r, v))
    top = max(i for i, _ in starts)
    g = np.zeros((frame.ny, 0), complex)
    active: list[int] = []
    for i in range(top, i_start - 1, -1):
        # Readouts whose column this is join the march here.
        for n, (i_r, v) in enumerate(starts):
            if i_r == i:
                g = np.concatenate([g, v[:, None]], axis=1)
                active.append(n)
        if i == i_start:
            break
        k, damp = _step_medium(frame, grid, i - 1, omega, sides, h_absorb, kfix, land_damp)
        g = step(g, k, damp, frame.dx, sides.tr, reverse=(i - 1) % 2 == 1, transpose=True)
    return {keys[n]: g[:, c] for c, n in enumerate(active)}


def forward(frame: Frame, grid: np.ndarray, depth: Callable, omega: float, u0: np.ndarray,
            receivers: list[Receiver], i_start: int = 0, h_absorb: float = H_ABSORB,
            sides: Sides | None = None, kfix: Callable | None = None,
            store: bool = False, land_damp: float = LAND_DAMP_PER_CELL):
    """March u0 (rows × fields) from column `i_start` and read every receiver.
    Returns ({(name, kind): values per field}, columns) with columns the field u
    at every column when `store` (memory: nx·ny·fields)."""

    sides = sides or frame.sides(omega)
    by_col: dict[int, list[Receiver]] = {}
    for rec in receivers:
        by_col.setdefault(int(math.floor(rec.x / frame.dx)), []).append(rec)
    out, cols = {}, ([] if store else None)
    u = np.array(u0, complex)
    last = max(by_col) if by_col else frame.nx
    for i in range(i_start, max(last, frame.nx if store else last) + 1):
        if store:
            cols.append(u.copy())
        for rec in by_col.get(i, []):
            delta = rec.x - i * frame.dx
            ur = u
            if delta > 1e-9:
                hm = frame.column_depth(depth, i * frame.dx + 0.5 * delta)
                km, dm = medium(hm, omega, sides.damp, frame.dx, h_absorb, land_damp)
                ur = step(u, km, dm, delta, sides.tr)
            h_r = frame.column_depth(depth, rec.x)
            k_r, _ = medium(h_r, omega, sides.damp, frame.dx, h_absorb)
            p_r = _p(omega, float(np.interp(rec.y, frame.ys, h_r)))
            for kind, v in zip(rec.kinds, _readout_vectors(frame, rec, k_r, p_r, sides.tr)):
                out[(rec.name, kind)] = v @ ur
        if i >= frame.nx or (not store and i >= last):
            break
        k, damp = _step_medium(frame, grid, i, omega, sides, h_absorb, kfix, land_damp)
        u = step(u, k, damp, frame.dx, sides.tr, reverse=i % 2 == 1)
    return out, cols


def curvature(grid: np.ndarray, omega: float, dx: float, h_absorb: float = H_ABSORB,
              smooth_m: float | None = None) -> Callable:
    """The seabed-curvature control: a `kfix` giving k_c = √(k² − ∇²√p/√p),
    p = c·cg, the term the Helmholtz form of the mild-slope equation carries
    and the rays do not. √p is smoothed over a quarter of the 5 m wavelength
    across the column and [1, 2, 1]/4 along it before differencing, and the
    term is left out (k_c = k) in the absorber and on land; k_c² is held
    within [¼, 4]·k²."""

    lam5 = 2.0 * math.pi / float(wavenumber(omega, np.array([5.0]))[0])
    m = max(1, int(round((smooth_m or lam5 / 4.0) / dx)))
    box = np.ones(2 * m + 1) / (2 * m + 1)
    floor = h_absorb + H_RAMP + 1.0

    def sqrt_p(i):
        i = min(max(i, 0), grid.shape[0] - 1)
        h = np.maximum(np.asarray(grid[i], float), floor)
        c, cg, _ = speeds(omega, h)
        return np.convolve(np.sqrt(c * cg), box, mode="same")

    def kfix(i, k):
        cols = [sqrt_p(j) for j in range(i - 2, i + 3)]
        sm = [0.25 * cols[j - 1] + 0.5 * cols[j] + 0.25 * cols[j + 1] for j in (1, 2, 3)]
        lap_x = (sm[0] - 2.0 * sm[1] + sm[2]) / dx ** 2
        c = sm[1]
        lap_y = np.zeros_like(c)
        lap_y[1:-1] = (c[2:] - 2.0 * c[1:-1] + c[:-2]) / dx ** 2
        kc2 = k * k - (lap_x + lap_y) / c
        kc2 = np.clip(kc2, 0.25 * k * k, 4.0 * k * k)
        water = np.asarray(grid[i], float) > floor
        return np.where(water, np.sqrt(kc2), k)

    return kfix


# ------------------------------------------------------------------ the incident wave

def gamma_of(frame: Frame, from_deg: np.ndarray) -> np.ndarray:
    """Angle (degrees, counter-clockwise from +x) of a wave coming FROM a
    compass heading: it travels toward from + 180."""

    return ((frame.bearing - (np.asarray(from_deg, float) + 180.0) + 180.0) % 360.0) - 180.0


def start_line(frame: Frame, depth: Callable, omega: float, i_start: int, sides: Sides,
               h_absorb: float = H_ABSORB):
    """(k, amplitude, depth) along the start column: the plane wave's φ there
    is taper·√(c·cg0)·e^{iκy} for unit deep-water height (shoaled to the start
    line's own depth; κ = k0·sin γ is Snell's invariant)."""

    h = frame.column_depth(depth, i_start * frame.dx)
    k, _ = medium(h, omega, sides.damp, frame.dx, h_absorb)
    c, cg, _ = speeds(omega, np.maximum(h, h_absorb))
    cg0 = 0.5 * G / omega
    return k, sides.taper * np.sqrt(c * cg0), h


def kappa(frame: Frame, omega: float, gamma_deg: np.ndarray) -> np.ndarray:
    """Row wavenumber of the discrete plane wave whose three-point transverse
    wavenumber (2/Δ)·sin(κΔ/2) is k0·sin γ."""

    k0 = omega * omega / G
    arg = np.clip(k0 * np.sin(np.radians(gamma_deg)) * frame.dx / 2.0, -1.0, 1.0)
    return (2.0 / frame.dx) * np.arcsin(arg)


def incident(frame: Frame, depth: Callable, omega: float, from_deg, i_start: int = 0,
             h_absorb: float = H_ABSORB, sides: Sides | None = None) -> np.ndarray:
    """u at the start column for unit-height plane waves from each heading."""

    sides = sides or frame.sides(omega)
    k, amp, _ = start_line(frame, depth, omega, i_start, sides, h_absorb)
    kap = kappa(frame, omega, gamma_of(frame, np.atleast_1d(from_deg)))
    phi = amp[:, None] * np.exp(1j * np.outer(frame.ys, kap))
    return lam_half(phi, k, sides.tr, +1)


def project(frame: Frame, depth: Callable, omega: float, g: dict, from_deg: np.ndarray,
            i_start: int = 0, h_absorb: float = H_ABSORB, sides: Sides | None = None,
            chunk: int = 256) -> dict:
    """Every readout for every heading from the adjoint fields `g`: value =
    (Λ_s^½·g)·φ_inc, a sum over the start line. Headings further than
    GAMMA_MAX_DEG from the axis read NaN."""

    sides = sides or frame.sides(omega)
    k, amp, _ = start_line(frame, depth, omega, i_start, sides, h_absorb)
    keys = list(g)
    gt = lam_half(np.stack([g[key] for key in keys], axis=1), k, sides.tr, +1) * amp[:, None]
    from_deg = np.atleast_1d(np.asarray(from_deg, float))
    gam = gamma_of(frame, from_deg)
    kap = kappa(frame, omega, gam)
    vals = np.empty((len(keys), from_deg.size), complex)
    ys = frame.ys
    for a in range(0, from_deg.size, chunk):
        b = min(a + chunk, from_deg.size)
        vals[:, a:b] = gt.T @ np.exp(1j * np.outer(ys, kap[a:b]))
    vals[:, np.abs(gam) > GAMMA_MAX_DEG] = np.nan
    return {key: vals[n] for n, key in enumerate(keys)}


def flux_from(eta: np.ndarray, dxv: np.ndarray, dyv: np.ndarray, frame: Frame) -> np.ndarray:
    """Compass heading the energy arrives FROM, given η and ∂φ/√p readouts."""

    fx = np.imag(np.conj(eta) * dxv)
    fy = np.imag(np.conj(eta) * dyv)
    toward = frame.bearing - np.degrees(np.arctan2(fy, fx))
    return (toward + 180.0) % 360.0


# ------------------------------------------------------------------ exact answers

def _g_sommerfeld(s: np.ndarray) -> np.ndarray:
    """(e^{−iπ/4}/√π)·∫_{−∞}^{s} e^{iτ²}dτ: 0 at −∞, ½ at 0, 1 at +∞."""

    x = np.asarray(s, float) * math.sqrt(2.0 / math.pi)
    fs, fc = fresnel(x)
    return (np.exp(-0.25j * math.pi) / math.sqrt(2.0)) * ((0.5 + fc) + 1j * (0.5 + fs))


def half_plane(kr: np.ndarray, theta: np.ndarray, alpha: float, kind: str = "black") -> np.ndarray:
    """Sommerfeld's exact field round a half-plane screen along θ = 0 (polar
    angle θ from the screen, counter-clockwise, 0 < θ < 2π) for a unit plane
    wave e^{−ikr·cos(θ − α)} coming FROM the direction α, time e^{−iωt}.
    "soft" (field zero on the screen) and "hard" (zero normal derivative) are
    exact; "black", their mean, is the incident wave's diffraction alone: an
    absorbing edge, what the rays and this model treat a headland as."""

    kr = np.asarray(kr, float)
    theta = np.asarray(theta, float)
    s1 = np.sqrt(2.0 * kr) * np.cos(0.5 * (theta - alpha))
    t1 = _g_sommerfeld(s1) * np.exp(-1j * kr * np.cos(theta - alpha))
    if kind == "black":
        return t1
    s2 = np.sqrt(2.0 * kr) * np.cos(0.5 * (theta + alpha))
    t2 = _g_sommerfeld(s2) * np.exp(-1j * kr * np.cos(theta + alpha))
    if kind == "soft":
        return t1 - t2
    if kind == "hard":
        return t1 + t2
    raise ValueError(kind)


def one_way_aperture(k: float, dx_p: np.ndarray, y_p: np.ndarray, gamma0_deg: float,
                     span_wavelengths: float = 300.0, per_wavelength: int = 40) -> np.ndarray:
    """The exact ONE-WAY field behind an absorbing screen: Rayleigh-Sommerfeld
    of the first kind over the aperture y' > 0 of the plane x = 0, the
    incident plane wave e^{ik·y'·sin γ0} there, at points dx_p > 0 behind it:
    u = (ik/2)·∫ u_inc·H1(kR)·(dx/R) dy'. What a one-way model with a cut
    screen solves exactly (the cut, then free one-way propagation), so the
    model against it is the solver's own error; it against Sommerfeld is the
    absorbing screen's physics. Integrated out to `span_wavelengths`, the last
    30% cosine-windowed."""

    lam = 2.0 * math.pi / k
    top = span_wavelengths * lam
    yq = np.linspace(0.0, top, int(span_wavelengths * per_wavelength) + 1)
    w = np.ones_like(yq)
    w[0] = w[-1] = 0.5
    tail = yq > 0.7 * top
    w[tail] *= 0.5 + 0.5 * np.cos(math.pi * (yq[tail] - 0.7 * top) / (0.3 * top))
    inc = np.exp(1j * k * yq * math.sin(math.radians(gamma0_deg))) * w * (yq[1] - yq[0])
    out = np.empty(np.size(dx_p), complex)
    for n, (a, b) in enumerate(zip(np.atleast_1d(dx_p), np.atleast_1d(y_p))):
        r = np.hypot(a, b - yq)
        out[n] = 0.5j * k * np.sum(inc * hankel1(1, k * r) * (a / r))
    return out


# ------------------------------------------------------------------ known-answer controls

def _snell(period: float, h: float, theta0_deg: float) -> tuple[float, float]:
    """(Ks²·Kr², θ at h) for a planar beach, from deep water at θ0."""

    omega = 2.0 * math.pi / period
    c, cg, _ = speeds(omega, np.array([h]))
    c0, cg0 = G / omega, 0.5 * G / omega
    th = math.asin(math.sin(math.radians(theta0_deg)) * float(c[0]) / c0)
    return (cg0 / float(cg[0])) * math.cos(math.radians(theta0_deg)) / math.cos(th), math.degrees(th)


def planar_control(period: float, thetas: list[float], turn: float = 0.0, slope: float = 0.03,
                   depths: tuple[float, ...] = (10.0, 5.0), dx: float | None = None,
                   deep_frac: float = 0.75, side_m: float | None = None, taper_m: float | None = None) -> list[dict]:
    """A planar beach (the chain's own test seabed: shore along N = 0, sea to
    the north, depth = slope·N, flat at deep_frac·L0 offshore so the start
    line lies in uniform water) read at the `depths` contours by the adjoint,
    for offshore headings `thetas` relative to the beach normal (0 = from due
    north), the march axis turned `turn` degrees off the normal. Against
    Ks²·Kr² and Snell from deep water."""

    omega = 2.0 * math.pi / period
    lam = 2.0 * math.pi / float(wavenumber(omega, np.array([min(depths)]))[0])
    dx = dx or lam / 15.0
    l0 = G * period ** 2 / (2.0 * math.pi)
    h_cap = deep_frac * l0
    n_cap = h_cap / slope
    depth = lambda e, n: np.minimum(slope * np.asarray(n, float), h_cap)
    bearing = 180.0 + turn
    gam = [turn - t for t in thetas]                 # each heading's angle to the axis
    s, c = math.sin(math.radians(turn)), math.cos(math.radians(turn))
    # The start line (x = 0) passes through (0, n0), perpendicular to the axis;
    # a receiver on the normal at N = h/slope sits at x = (n0 − N)·cos(turn),
    # y = (n0 − N)·sin(turn). Each heading's stationary point on the start line
    # lies at y_r − x_r·tan γ; move the line out until every one of them, with
    # its Fresnel margin, is in the flat deep water.
    n0 = n_cap + 2000.0
    for _ in range(200):
        xs = [(n0 - h / slope) * c for h in depths]
        ysr = [(n0 - h / slope) * s for h in depths]
        x_max = max(xs)
        spans, tapers = [], []
        for xr, yr in zip(xs, ysr):
            for g in gam:
                m, t = edge_margin(l0, xr, g)
                ysp = yr - xr * math.tan(math.radians(g))
                spans += [ysp - m, ysp + m]
                tapers.append(t)
        y_lo, y_hi = min(spans), max(spans)
        n_min = min(n0 - s * y_lo, n0 - s * y_hi)
        if n_min >= n_cap:
            break
        n0 += (n_cap - n_min) + 500.0
    else:
        raise ValueError("no start line in deep water for these headings")
    taper_m = taper_m if taper_m is not None else max(tapers)
    probe = Frame(0.0, n0, bearing, dx, 1, 1, 0.0).sides(omega, side_m, taper_m)
    pad = probe.width + taper_m
    y0 = y_lo - pad
    frame = Frame(0.0, n0, bearing, dx, int(x_max / dx) + 2, int((y_hi + pad - y0) / dx), y0)
    grid = frame.depth_grid(depth)
    sides = frame.sides(omega, side_m, taper_m)
    receivers = []
    for h in depths:
        x, y = frame.to_frame(0.0, h / slope)
        receivers.append(Receiver(f"h{h:g}", float(x), float(y), ("phi", "dx", "dy")))
    g = adjoint(frame, grid, depth, omega, receivers, sides=sides)
    froms = np.array([(t % 360.0) for t in thetas])
    vals = project(frame, depth, omega, g, froms, sides=sides)
    out = []
    for h in depths:
        name = f"h{h:g}"
        e = np.abs(vals[(name, "phi")]) ** 2
        arr = flux_from(vals[(name, "phi")], vals[(name, "dx")], vals[(name, "dy")], frame)
        for t, ei, ai in zip(thetas, e, arr):
            exact, th = _snell(period, h, t)
            rel = ((ai + 180.0) % 360.0) - 180.0
            out.append({"period": period, "turn": turn, "depth": h, "theta0": t, "pe": float(ei),
                        "exact": exact, "ratio": float(ei / exact), "arrive": float(rel), "snell": th,
                        "dir_err": float(rel - th), "dx": dx, "nx": frame.nx, "ny": frame.ny})
    return out


def planar_rays(period: float, thetas: list[float], depth: float = 10.0, slope: float = 0.03,
                step_deg: float = 0.1, width_deg: float = 2.0) -> list[dict]:
    """The chain's own ray tracer (`raytrace.trace`) on the same planar beach
    as `planar_control`, as the chain's planar test reads it: a narrow
    Gaussian beam (`width_deg`) at each offshore heading, integrated over a
    fine comb of nearshore headings through the stored gain, against
    Ks²·Kr²."""

    from .raytrace import DEEP, Bathymetry, Grid, trace

    cell = 20.0
    width, height = 40_000.0, 1_000.0 + min(0.75 * G * period ** 2 / (2 * math.pi), 2000.0) / slope + 4000.0
    cols, rows = int(width / cell), int(height / cell)
    ys = height - (np.arange(rows) + 0.5) * cell
    d = slope * (ys - 1_000.0)
    bathy = Bathymetry([Grid.from_elevation(-np.repeat(d[:, None], cols, axis=1), 0.0, height, cell, 0.0)], 0.0)
    x0, y0 = width / 2.0, 1_000.0 + depth / slope
    near = np.arange(-89.95, 90.0, step_deg) % 360.0
    rays = trace(bathy, x0, y0, near, period)
    omega = 2.0 * math.pi / period
    c_n, cg_n, _ = speeds(omega, np.array([depth]))
    c0 = G / omega
    gain = (c0 * 0.5 * c0) / float(c_n[0] * cg_n[0])
    ok = rays.status == DEEP
    out = []
    for t in thetas:
        rel = ((rays.off_from_deg[ok] - t + 180.0) % 360.0) - 180.0
        s_off = np.exp(-0.5 * (rel / width_deg) ** 2) / (width_deg * math.sqrt(2 * math.pi))
        e = float(np.sum(s_off * gain) * step_deg)
        exact, th = _snell(period, depth, t)
        out.append({"period": period, "depth": depth, "theta0": t, "rays": e, "exact": exact, "ratio": e / exact})
    return out


#: The damped breakwater of the control's second variant: three cells at this
#: damping keep e^{-12} of the wave. (Damping a knife edge moves it: measured,
#: the shadow line reads 0.20-0.23 where the exact cut gives 0.24-0.25, an
#: edge one or two cells into the water. The real seabed's land is km wide and
#: its absorber a depth band tens of metres wide; `H_ABSORB` is moved instead.)
SCREEN_DAMP_PER_CELL = 4.0


def sommerfeld_control(gamma0: float, period: float = 10.0, h: float | None = None, ppw: float = 15.0,
                       radii=(5, 8, 12, 16), into_shadow: float = 60.0, lit: float = 30.0,
                       screen: str = "cut") -> dict:
    """A semi-infinite black breakwater on a flat bottom, the incident wave
    at `gamma0` to the march axis (positive: toward the side the breakwater is
    not on), against Sommerfeld's exact solution behind the breakwater line:
    the black edge (Sommerfeld's incident-wave term: what the model and the
    rays treat a headland as; the exact one-way Kirchhoff field of an
    absorbing aperture agrees with it to ~0.01) and the soft and hard screens
    either side of it. The breakwater runs from its tip across the axis to
    the right (−y), so its shadow turns waves toward the axis, as the wrap
    does. Also the chain's straight-edge factor (`raytrace.edge_factor`) on
    straight rays at the same points.

    `screen`: "cut" sets φ to zero on the breakwater's rows at one column, a
    black screen of no thickness; "damped" damps three columns of land
    (`SCREEN_DAMP_PER_CELL`), how the real seabed's land absorbs.

    The water is deep (0.75·L0) unless `h` says otherwise: the incident wave
    is defined by its deep-water heading, and Snell turns it in shallower
    water (at 10 m and 10 s, 30° offshore is 17° there), while Sommerfeld's
    angle is the local one. Each point is read on the grid column nearest
    it, the exact solution at that column's own x."""

    from .raytrace import edge_factor

    omega = 2.0 * math.pi / period
    h = h if h is not None else 0.75 * G * period ** 2 / (2.0 * math.pi)
    k = float(wavenumber(omega, np.array([h]))[0])
    lam = 2.0 * math.pi / k
    dx = lam / ppw
    xb = 6.0 * lam
    run = xb + max(radii) * lam + 4.0 * lam
    g0 = math.radians(gamma0)
    l0 = G * period ** 2 / (2.0 * math.pi)
    # Every point read lies within max(radii) of the tip, which sits xb down
    # the axis: the incident wave's edges keep `edge_margin` from all of them.
    reach = max(radii) * lam
    margin, taper_m = edge_margin(l0, run, gamma0)
    side_m = max(SPONGE_M, SIDE_L0 * l0)
    half = reach + run * abs(math.tan(g0)) + margin + taper_m + side_m
    frame = Frame(0.0, 0.0, 90.0, dx, int(run / dx) + 2, int(2.0 * half / dx), -half)
    ys = frame.ys
    width = 3.0 * dx if screen == "damped" else 0.0
    sides = frame.sides(omega, side_m, taper_m)
    tr = sides.tr
    kk = np.full(frame.ny, k)
    i_screen = int(round(xb / dx))
    from_deg = (frame.bearing - gamma0 + 180.0) % 360.0
    flat = lambda e, n: np.full(np.shape(e), h)
    u = incident(frame, flat, omega, from_deg, sides=sides)
    cols = []
    for i in range(frame.nx + 1):
        if screen == "cut" and i == i_screen:
            phi = lam_half(u, kk, tr, -1)
            phi[ys <= 0.0] = 0.0
            u = lam_half(phi, kk, tr, +1)
        cols.append(u)
        if i == frame.nx:
            break
        damp = sides.damp
        if screen == "damped" and i_screen <= i < i_screen + 3:
            damp = sides.damp + np.where(ys <= 0.0, SCREEN_DAMP_PER_CELL / dx, 0.0)
        u = step(u, kk, damp, dx, tr, reverse=i % 2 == 1)
    # |η|² of the incident wave itself at this depth: the plane wave is set
    # up as a unit deep-water height shoaled to h (`start_line`).
    p = _p(omega, h) * (0.5 * G / omega) / float(speeds(omega, np.array([h]))[1][0])
    tip = (i_screen * dx + width, 0.0)
    alpha = math.radians(270.0 + gamma0)             # the direction the wave comes FROM
    th_bound = 90.0 + gamma0                          # the shadow boundary
    pts, kd2, ex, soft, hard, chain, xy = [], [], [], [], [], [], []
    for rr in radii:
        for th in np.arange(th_bound - into_shadow, th_bound + lit + 0.1, 5.0):
            t = math.radians(th)
            yp = tip[1] - rr * lam * math.cos(t)
            i = int(round((tip[0] + rr * lam * math.sin(t)) / dx))
            if i >= len(cols) or not (ys[2] < yp < ys[-3]):
                continue
            xq = i * dx
            r = math.hypot(xq - tip[0], yp - tip[1])
            tq = math.atan2(xq - tip[0], -(yp - tip[1])) % (2.0 * math.pi)
            phi = lam_half(cols[i], kk, tr, -1)[:, 0] / math.sqrt(p)
            kd2.append(float(np.interp(yp, ys, np.abs(phi) ** 2)))
            pts.append((rr, float(th)))
            ex.append(abs(half_plane(k * r, tq, alpha, "black")) ** 2)
            xy.append((xq - tip[0], yp - tip[1]))
            soft.append(abs(half_plane(k * r, tq, alpha, "soft")) ** 2)
            hard.append(abs(half_plane(k * r, tq, alpha, "hard")) ** 2)
            # The chain's factor on the straight ray through the point from
            # the incident direction: where it crosses the breakwater line,
            # how far it clears the tip (signed), and the path on from there.
            back = (xq - tip[0]) / math.cos(g0)
            offset = (yp - back * math.sin(g0) - tip[1]) * math.cos(g0)
            chain.append(float(edge_factor(np.array([offset]), np.array([h]), np.array([back]), period)[0]))
    kd2, ex, soft, hard, chain = map(np.array, (kd2, ex, soft, hard, chain))
    xy = np.array(xy)
    one_way = np.abs(one_way_aperture(k, xy[:, 0], xy[:, 1], gamma0)) ** 2
    return {"gamma0": gamma0, "period": period, "depth": h, "lambda": lam, "dx": dx, "screen": screen,
            "points": pts, "pe": kd2, "black": ex, "soft": soft, "hard": hard, "chain": chain,
            "one_way": one_way}


def sommerfeld_summary(res: dict) -> dict:
    """The pass lines stated before running (proposal, 2026-11-28): median
    |ΔKd²| <= 0.01, and <= 3% wherever Kd² > 0.1; by radius as well."""

    err = np.abs(res["pe"] - res["black"])
    big = res["black"] > 0.1
    rel = np.where(big, err / np.maximum(res["black"], 1e-12), 0.0)
    radii = sorted({r for r, _ in res["points"]})
    by_r = {}
    for rr in radii:
        sel = np.array([r == rr for r, _ in res["points"]])
        by_r[rr] = {"median": float(np.median(err[sel])), "max": float(err[sel].max()),
                    "rel_max": float(rel[sel & big].max()) if (sel & big).any() else 0.0}
    chain = np.abs(res["chain"] - res["black"])
    ow = res["one_way"]
    e_ow = np.abs(res["pe"] - ow)
    big_ow = ow > 0.1
    rel_ow = e_ow[big_ow] / ow[big_ow]
    phys = np.abs(ow - res["black"])
    return {"median": float(np.median(err)), "max": float(err.max()),
            "rel_median": float(np.median(rel[big])), "rel_max": float(rel[big].max()),
            "passes": bool(np.median(err) <= 0.01 and rel[big].max() <= 0.03),
            "by_radius": by_r, "chain_median": float(np.median(chain)), "chain_max": float(chain.max()),
            "one_way_median": float(np.median(e_ow)), "one_way_max": float(e_ow.max()),
            "one_way_rel_max": float(rel_ow.max()) if rel_ow.size else 0.0,
            "screen_median": float(np.median(phys)), "screen_max": float(phys.max()),
            "chain_one_way_median": float(np.median(np.abs(res["chain"] - ow)))}


def adjoint_control(period: float = 10.0, h: float = 10.0) -> float:
    """Worst |forward − adjoint| / |forward| over three headings and three
    readouts, on a flat bottom with a headland: the adjoint is exact."""

    omega = 2.0 * math.pi / period
    k = float(wavenumber(omega, np.array([h]))[0])
    lam = 2.0 * math.pi / k
    dx = lam / 15.0
    frame = Frame(0.0, 0.0, 90.0, dx, int(20 * lam / dx), int(40 * lam / dx), -20 * lam)

    def depth(e, n):
        e, n = np.asarray(e, float), np.asarray(n, float)
        return np.where((e > 8 * lam) & (e < 9 * lam) & (n < 0.0), -2.0, h - 0.002 * n)

    grid = frame.depth_grid(depth)
    sides = frame.sides(omega, 4 * lam, 3 * lam)
    recs = [Receiver("a", 15.3 * lam, -2.1 * lam, ("phi", "dx", "dy")), Receiver("b", 12.7 * lam, 3.3 * lam)]
    froms = np.array([250.0, 270.0, 300.0])
    g = adjoint(frame, grid, depth, omega, recs, sides=sides)
    by_adj = project(frame, depth, omega, g, froms, sides=sides)
    u0 = incident(frame, depth, omega, froms, sides=sides)
    by_fwd, _ = forward(frame, grid, depth, omega, u0, recs, sides=sides)
    worst = 0.0
    for key, v in by_fwd.items():
        worst = max(worst, float(np.max(np.abs(v - by_adj[key]) / np.maximum(np.abs(v), 1e-30))))
    return worst


def flux_control(period: float = 10.0, h: float = 30.0, gamma0: float = 45.0, rotation_deg: float = 0.0,
                 n_steps: int = 2000) -> float:
    """|1 − Σ|u|²(after)/Σ|u|²(before)| for a tapered plane wave marched
    `n_steps` over a flat bottom with no damping."""

    omega = 2.0 * math.pi / period
    k = float(wavenumber(omega, np.array([h]))[0])
    lam = 2.0 * math.pi / k
    dx = lam / 15.0
    sigma = 10.0 * lam
    shift = n_steps * dx * math.tan(math.radians(gamma0))
    ny = int((shift + 16.0 * sigma) / dx)
    frame = Frame(0.0, 0.0, 90.0, dx, n_steps, ny, -8.0 * sigma)
    coef = sqrt_coefficients(N_PADE, rotation_deg)
    kk = np.full(ny, k)
    zero = np.zeros(ny)
    y = frame.ys
    env = np.exp(-0.5 * (y / sigma) ** 2)
    u = (env * np.exp(1j * k * math.sin(math.radians(gamma0)) * y))[:, None].astype(complex)
    before = float(np.sum(np.abs(u) ** 2))
    tr = transverse(ny, dx)
    for i in range(n_steps):
        u = step(u, kk, zero, dx, tr, reverse=i % 2 == 1, coef=coef)
    return abs(1.0 - float(np.sum(np.abs(u) ** 2)) / before)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="run the known-answer controls")
    args = ap.parse_args(argv)
    if not args.check:
        ap.print_help()
        return 0
    print(f"adjoint against forward, worst relative difference: {adjoint_control():.2e}")
    print(f"flux kept over 2000 steps at 45°, unrotated: {flux_control():.2e}; rotated {ROTATION_DEG}°: "
          f"{flux_control(rotation_deg=ROTATION_DEG):.2e}")
    for g0 in (0.0, 30.0, 45.0):
        for screen in ("cut", "damped"):
            sm = sommerfeld_summary(sommerfeld_control(g0, screen=screen))
            print(f"Sommerfeld at {g0:.0f}°, {screen}: |ΔKd²| median {sm['median']:.4f} max {sm['max']:.4f}; "
                  f"relative where Kd² > 0.1 median {sm['rel_median']:.3f} max {sm['rel_max']:.3f}; "
                  f"by radius {', '.join(f'{r}λ {v[chr(109)+chr(97)+chr(120)]:.3f}' for r, v in sm['by_radius'].items())}; "
                  f"chain factor |Δ| median {sm['chain_median']:.4f} max {sm['chain_max']:.4f}")
    for period in (8.0, 12.0, 16.0):
        for turn in (0.0, 30.0):
            thetas = [t for t in (-60.0, -45.0, -25.0, 0.0, 25.0, 45.0, 60.0) if abs(t - turn) <= 70.0]
            for r in planar_control(period, thetas, turn):
                print(f"planar T={period:.0f}s turn {turn:+.0f}° h={r['depth']:g} m θ0={r['theta0']:+.0f}°: "
                      f"PE/exact {r['ratio']:.4f}; arrives {r['arrive']:+.2f}° (Snell {r['snell']:+.2f}°)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

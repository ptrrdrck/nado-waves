"""The fan the Swell card's crest lines are drawn on, fitted to the seabed.

    python -m forecast.swellfan            # how well it fits, as text
    python -m forecast.swellfan --write    # ... and the table into app/forecast.html

LIVE's Swell card has crests moving behind it (`SwellLines` in the page;
docs/design/app_surface.md, "The swell lines"): the sea off Coronado from
above, the card's foot the beach and `TOP_M` of sea to its top, Center in the
middle, Point Loma on the right. No script runs while they move, so the
picture has to be one that a fixed turn a period carries onto itself: a fan
about a point below the card's foot, off its right side. This finds which.

For each offshore heading and period the crests are first arrivals over
`data/bathymetry`: the eikonal equation at a linear wave's phase speed, from a
straight crest 36 km out. The fan is then the point, and the crest's lean at
six distances from it, that miss those crests' own leans by least.

A drawing's shape, not a forecast: one clean swell, no diffraction, and the
shelf scrambles real rays (BRIEFING §45). Physics on surveyed depths, observed
by nothing, and nothing in the chain reads it.

PRECOMPUTE ONLY: needs numpy and scipy, about a minute on four cores.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter, label, map_coordinates

from . import raytrace
from .geometry import load

PAGE = Path(__file__).resolve().parent.parent / "app" / "forecast.html"
START, END = "const SWELL_FAN = ", ";  // forecast.swellfan"

#: Offshore headings, FROM. Land shuts the sea off below 168° (the Baja
#: tangent), and in three years 46232's mean direction at 10 s and over was
#: under 160° in 3 readings of 22,564; the page draws anything past an end
#: as that end.
HEADINGS = tuple(range(160, 291, 10))
PERIODS = (5, 8, 11, 14, 18, 22)

BREAK = "coronado_center"
CARD_W, CARD_H = 358, 287      # the card at 390 px with one swell and its tray shut
TOP_M = 11_000.0               # sea on the card: about where the turning starts
M_PX = TOP_M / CARD_H
POINT_Y = 840                  # px down from the card's top, one for every heading
#: Where across it may stand. A south swell hardly fans, and its point is as
#: far off as it is let be.
POINTS_X = range(560, 2401, 40)
KNOTS = 6
CELL = 80.0
SMOOTH_M = 300.0               # the shelf's wrinkles are not the fan's to follow
FAR_SIDE = 0.78                # of the card's width: past it is Point Loma's far side


@lru_cache(maxsize=1)
def seabed():
    """Depth on a grid round Center, and the card's frame on it."""
    grids = raytrace.Bathymetry.load()
    spot = next(s for s in load()[0] if s.id == BREAK)
    cx, cy, _ = raytrace.start_point(grids, spot)
    x, y = np.arange(cx - 62e3, cx + 22e3, CELL), np.arange(cy - 62e3, cy + 26e3, CELL)
    xx, yy = np.meshgrid(x, y)
    depth, _, _, _, covered = grids.sample(xx.ravel(), yy.ravel())
    depth, covered = depth.reshape(xx.shape), covered.reshape(xx.shape)
    # Off the grids it is the open ocean, except to the east.
    depth[~covered] = np.where(xx[~covered] > cx + 13e3, -5.0, 1000.0)
    return depth, xx - cx, yy - cy, spot.normal


def crests(from_deg: float, period: float, depth=None, dx=None, dy=None, smooth: float = SMOOTH_M):
    """When a crest first reaches each cell, s after a straight one 36 km out.

    Fast sweeping: each cell from its earlier neighbours (Godunov's upwind
    difference, exact for a straight crest), a diagonal at a time, the grid
    swept from its four corners until nothing moves."""
    if depth is None:
        depth, dx, dy, _ = seabed()
    w = 2 * math.pi / period
    h = np.clip(depth, 0.5, None)
    h = gaussian_filter(h, smooth / CELL) if smooth else h
    c = w / raytrace.wavenumber(w, h.ravel()).reshape(h.shape)
    a = math.radians(from_deg)
    past = 36e3 - (dx * math.sin(a) + dy * math.cos(a))        # m inshore of that crest
    ny, nx = h.shape
    t = np.full((ny + 2, nx + 2), np.inf)
    line = (past <= 0) & (past > -1.5 * CELL) & (depth > 0.3)
    t[1:-1, 1:-1][line] = (past / c)[line]
    step = np.zeros_like(t)
    step[1:-1, 1:-1] = np.where((past > 0) & (depth > 0.3), CELL / c, 0)
    t, step, wide = t.ravel(), step.ravel(), nx + 2
    rows, cols = np.nonzero(step.reshape(ny + 2, wide))
    at, sweeps = rows * wide + cols, []
    for diagonal in (rows + cols, rows - cols):
        order = np.argsort(diagonal, kind="stable")
        cuts = np.nonzero(np.diff(diagonal[order]))[0] + 1
        parts = np.split(at[order], cuts)
        sweeps += [parts, parts[::-1]]
    for _ in range(12):
        before = t[at].copy()
        for parts in sweeps:
            for i in parts:
                p, q = np.minimum(t[i - 1], t[i + 1]), np.minimum(t[i - wide], t[i + wide])
                with np.errstate(invalid="ignore"):      # inf - inf: no neighbour reached yet
                    lo, gap, f = np.minimum(p, q), np.abs(p - q), step[i]
                    both = lo + (gap + np.sqrt(2 * f * f - gap * gap)) / 2
                t[i] = np.minimum(t[i], np.where(gap < f, both, lo + f))
        moved = np.abs(np.where(np.isfinite(t[at]), t[at], 0) - np.where(np.isfinite(before), before, 0))
        if moved.max() < 1e-3:
            break
    t = t.reshape(ny + 2, wide)[1:-1, 1:-1]
    return np.where(np.isfinite(t), t, np.nan)


def on_card(field, along, off):
    """`field` at metres to the card's right of Center and out from the beach."""
    _, dx, dy, normal = seabed()
    n, r = math.radians(normal), math.radians(normal + 90)
    x = along * math.sin(r) + off * math.sin(n)
    y = along * math.cos(r) + off * math.cos(n)
    return map_coordinates(field, [(y - dy[0, 0]) / CELL, (x - dx[0, 0]) / CELL], order=1, cval=np.nan)


@lru_cache(maxsize=1)
def places():
    """Every 6 px of the card's sea west of Point Loma: px across and down, and in it or not."""
    x, y = np.meshgrid(np.arange(4, CARD_W, 6.0), np.arange(4, CARD_H, 6.0))
    along, off = (x - CARD_W / 2) * M_PX, TOP_M - y * M_PX
    wet, _ = label(on_card(seabed()[0], along, off) > 4)
    return x, y, along, off, (wet == wet[2, 2]) & (x < CARD_W * FAR_SIDE)


def deep_px(period: float) -> float:
    """The page's deep-water spacing (`SWELL_SEA`), by the square of the period."""
    return 6 * period * period / 14


def seen(from_deg: float, period: float):
    """The crests' lean off the beach line, degrees, and their spacing, px, at each place."""
    x, y, along, off, sea = places()
    t = crests(from_deg, period)
    d = 200.0
    across = on_card(t, along + d, off) - on_card(t, along - d, off)
    out = on_card(t, along, off + d) - on_card(t, along, off - d)
    lean = np.degrees(np.arctan2(-across, -out))
    length = 9.81 * period ** 2 / (2 * math.pi)
    down, right = np.gradient(on_card(t, along, off) / period * length / M_PX / deep_px(period), 6.0)
    with np.errstate(divide="ignore"):
        gap = 1 / np.hypot(right, down)
    ok = sea & np.isfinite(lean) & np.isfinite(gap)
    return x[ok], y[ok], lean[ok], gap[ok]


def reach(point_x: float) -> tuple[float, float]:
    """The card's nearest and farthest corner from the point, px."""
    r = [math.hypot(point_x - x, POINT_Y - y) for x in (0, CARD_W) for y in (0, CARD_H)]
    return min(r), max(r)


def fit(crest, point_x: float):
    """The fan about one point nearest to `seen`'s crests: its lean miss in
    degrees, its spacing miss (log), px a turn is worth, and the crest's lean
    off the line to the point at the knots."""
    x, y, lean, gap = crest
    knots = np.linspace(*reach(point_x), KNOTS)
    r, line = np.hypot(point_x - x, POINT_Y - y), np.degrees(np.arctan2(POINT_Y - y, point_x - x))
    j = np.clip(np.searchsorted(knots, r) - 1, 0, KNOTS - 2)
    u, n = (r - knots[j]) / (knots[1] - knots[0]), np.arange(len(r))
    basis = np.zeros((len(r), KNOTS))
    basis[n, j], basis[n, j + 1] = 1 - u, u
    smooth, want, psi = np.diff(np.eye(KNOTS), 2, axis=0) * 5, lean - line, None
    for _ in range(4):                         # the few places a wrinkle throws count for less
        w = np.ones(len(r)) if psi is None else np.maximum(np.abs(want - basis @ psi), 4) ** -0.5
        psi = np.linalg.lstsq(np.vstack([basis * w[:, None], smooth]),
                              np.concatenate([want * w, np.zeros(KNOTS - 2)]), rcond=None)[0]
    turned = np.maximum(r * np.cos(np.radians(basis @ psi)), 1)
    step = float(np.exp(np.median(np.log(gap / turned))))
    return (float(np.sqrt(np.mean((want - basis @ psi) ** 2))),
            float(np.sqrt(np.mean(np.log(turned * step / gap) ** 2))), step, psi)


def cell(crest, point_x: float, period: float) -> list:
    """A heading and period's own entry in the table."""
    _, _, step, psi = fit(crest, point_x)
    return [round(step / deep_px(period) * 1e5, 1), *(int(round(v)) for v in psi)]


def _heading(from_deg: int):
    found = {p: seen(from_deg, p) for p in PERIODS}

    def score(x: int) -> float:                # a degree of lean and 5% of spacing count alike
        return sum(lean + 20 * gap for lean, gap in (fit(found[p], x)[:2] for p in (11, 14, 18)))

    return min(POINTS_X, key=score), found


def table() -> tuple[dict, list]:
    """The page's table, and how far each fan is from its crests."""
    with ProcessPoolExecutor() as pool:
        got = list(pool.map(_heading, HEADINGS))
    points = [g[0] for g in got]
    rows, misses = [], []
    for i, (heading, (_, found)) in enumerate(zip(HEADINGS, got)):
        near = points[max(0, i - 1):i + 2]     # the point moves evenly from one heading to the next
        x = int(round(sum(near) / len(near) / 10) * 10)
        rows.append([heading, x, [cell(found[p], x, p) for p in PERIODS]])
        misses.append((heading, x, [fit(found[p], x)[:2] for p in PERIODS]))
    return {"periods": list(PERIODS), "rows": rows}, misses


def stored(page: Path = PAGE) -> dict:
    """The table the page has."""
    text = page.read_text(encoding="utf-8")
    a = text.index(START) + len(START)
    return json.loads(text[a:text.index(END, a)])


def write(data: dict, page: Path = PAGE) -> bool:
    text = page.read_text(encoding="utf-8")
    a = text.index(START) + len(START)
    rows = ",\n  ".join(json.dumps(r, separators=(",", ":")) for r in data["rows"])
    new = (text[:a] + f'{{"periods":{json.dumps(data["periods"], separators=(",", ":"))},"rows":[\n  {rows}]}}'
           + text[text.index(END, a):])
    if new != text:
        page.write_text(new, encoding="utf-8")
    return new != text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="put the table in app/forecast.html")
    args = parser.parse_args(argv)
    data, misses = table()
    print("lean miss in degrees / spacing miss, by offshore heading and period")
    print("from  point x " + "".join(f"{p:>10} s" for p in PERIODS))
    for heading, x, got in misses:
        print(f"{heading:>4}° {x:>7}  " + "".join(f"{lean:>7.1f}/{gap:4.0%}" for lean, gap in got))
    if args.write:
        print("updated" if write(data) else "unchanged", PAGE)
    return 0


if __name__ == "__main__":
    sys.exit(main())

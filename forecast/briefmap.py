"""The Briefing's water quality map: the seabed round the county's stations,
cut from the Swell card map's own vectors.

    python -m forecast.briefmap            # rebuild data/seabed_vector/briefing.json
    python -m forecast.briefmap --check    # is it cut from today's vectors?

PRECOMPUTE, run by `forecast.seabedvector` after it draws the seabed, and
standard library only, so it can be run alone. The Briefing shows the county's
stations on the map the break folds have (owner's request, 2026-12-24;
docs/design/briefing.md), a still picture a few hundred pixels wide. The whole
map library and 420 KB of vectors for that is a lot to ask of a phone at the
beach, so the two grids that cover Coronado (`TIERS`) are cut here to the box
the widest Briefing can show, `BOX`, and simplified to what a phone's pixel can
tell, `TOLERANCE_M`: one file the page draws as an SVG.

The file is a plane in metres, x east and y SOUTH of `origin` (the middle of
the three breaks' charted chords, `forecast/spots.json`), `kx` and `ky` metres
a degree: over 12 km a flat plane is out by centimetres. The page puts each
station on it from the county's own position (`collector.beachwater`), so no
station is typed here or there. `paths` is in drawing order, each [kind, band,
SVG path]: the finer grid over the coarser, and in each its depth bands, its
contours, its shoreline, as `forecast.seabedvector` writes them.

A display, never a depth anyone reads.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from .geometry import load
from .mapdata import SEABED_DIR, fingerprint

FILE = "briefing.json"
#: The grids drawn, coarsest first (`seabedvector.TIERS`).
TIERS = ("regional", "nearshore")
#: West, north, east and south edges of the cut, in metres from the origin.
#: The Briefing is 1,148 px across at its widest (the stack layout) at 9.4 m a
#: pixel, centred on the stations, which run east of the origin;
#: tests/test_brief_map.py checks every width against it.
BOX = (-5200.0, -1400.0, 6600.0, 2100.0)
#: A third of a CSS pixel at the map's nearest scale: one pixel of a phone's.
TOLERANCE_M = 3.0
ORDER = {"fill": 0, "line": 1, "coast": 2}


def origin() -> tuple[float, float]:
    """The middle of Coronado's three charted chords, latitude and longitude."""

    ends = [p for s in load()[0] if s.id.startswith("coronado_") for p in s.shoreline]
    return (round(sum(p[0] for p in ends) / len(ends), 4), round(sum(p[1] for p in ends) / len(ends), 4))


def scale(lat: float) -> tuple[float, float]:
    """Metres a degree of longitude and of latitude (WGS84, to the metre)."""

    a, e2 = 6_378_137.0, 0.00669437999014
    w = 1 - e2 * math.sin(math.radians(lat)) ** 2
    return (round(math.radians(1) * a * math.cos(math.radians(lat)) / math.sqrt(w), 1),
            round(math.radians(1) * a * (1 - e2) / w ** 1.5, 1))


def clip_ring(ring: list, box=BOX) -> list:
    """A polygon's ring cut to the box (Sutherland-Hodgman)."""

    for axis, limit, side in ((0, box[0], 1), (0, box[2], -1), (1, box[1], 1), (1, box[3], -1)):
        out = []
        for i, p in enumerate(ring):
            q = ring[i - 1]
            inside, was = side * (p[axis] - limit) >= 0, side * (q[axis] - limit) >= 0
            if inside != was:
                t = (limit - q[axis]) / (p[axis] - q[axis])
                out.append((q[0] + t * (p[0] - q[0]), q[1] + t * (p[1] - q[1])))
            if inside:
                out.append(p)
        ring = out
        if not ring:
            break
    return ring


def clip_line(line: list, box=BOX) -> list[list]:
    """A line's runs inside the box, each with the vertex either side of it,
    so it leaves the picture rather than ending in it."""

    inside = [box[0] <= x <= box[2] and box[1] <= y <= box[3] for x, y in line]
    runs, run = [], []
    for i, p in enumerate(line):
        if any(inside[max(i - 1, 0):i + 2]):
            run.append(p)
        elif run:
            runs.append(run)
            run = []
    return [r for r in runs + [run] if len(r) > 1]


def simplify(line: list, tol: float = TOLERANCE_M) -> list:
    """Douglas-Peucker, on a stack: a coast is longer than Python recurses."""

    if len(line) < 3:
        return line
    keep, spans = {0, len(line) - 1}, [(0, len(line) - 1)]
    while spans:
        a, b = spans.pop()
        (x0, y0), (x1, y1) = line[a], line[b]
        dx, dy = x1 - x0, y1 - y0
        n = math.hypot(dx, dy)
        far, at = 0.0, None
        for i in range(a + 1, b):
            x, y = line[i]
            d = abs(dy * (x - x0) - dx * (y - y0)) / n if n else math.hypot(x - x0, y - y0)
            if d > far:
                far, at = d, i
        if at is not None and far > tol:
            keep.add(at)
            spans += [(a, at), (at, b)]
    return [line[i] for i in sorted(keep)]


def simplify_ring(ring: list, tol: float = TOLERANCE_M) -> list:
    """A closed ring, from its first vertex to the farthest one and back."""

    k = max(range(len(ring)), key=lambda i: math.dist(ring[i], ring[0]))
    return simplify(ring[:k + 1], tol)[:-1] + simplify(ring[k:] + ring[:1], tol)[:-1]


def path(points: list, closed: bool) -> str:
    return "M" + "L".join(f"{round(x)} {round(y)}" for x, y in points) + ("z" if closed else "")


def cut(features: list[dict], plane) -> list[list]:
    """One grid's features as [kind, band, path], in drawing order."""

    out = []
    for f in features:
        kind, band = f["properties"]["k"], f["properties"].get("b")
        coords = f["geometry"]["coordinates"]
        if f["geometry"]["type"] == "Polygon":
            rings = [simplify_ring(r) for r in (clip_ring([plane(p) for p in ring[:-1]]) for ring in coords)
                     if len(r) > 2]
            d = "".join(path(r, True) for r in rings if len(r) > 2)
        else:
            d = "".join(path(simplify(r), False) for r in clip_line([plane(p) for p in coords]))
        if d:
            out.append([kind, band, d])
    out.sort(key=lambda p: (ORDER[p[0]], p[1] if p[1] is not None else 0))
    # A grid's contours are one path, and its shoreline another; each band's
    # polygons stay apart, for a ring inside another's hole.
    joined: list[list] = []
    for kind, band, d in out:
        if kind != "fill" and joined and joined[-1][0] == kind:
            joined[-1][2] += d
        else:
            joined.append([kind, band, d])
    return joined


def drawn(seabed: Path = SEABED_DIR) -> dict:
    lat, lon = origin()
    kx, ky = scale(lat)
    paths = []
    for tier in TIERS:
        features = json.loads((seabed / f"{tier}.geojson").read_text(encoding="utf-8"))["features"]
        paths += cut(features, lambda p: ((p[0] - lon) * kx, (lat - p[1]) * ky))
    return {"origin": [lat, lon], "kx": kx, "ky": ky, "box": list(BOX),
            "from": {t: fingerprint(seabed / f"{t}.geojson") for t in TIERS}, "paths": paths}


def build(seabed: Path = SEABED_DIR) -> Path:
    target = seabed / FILE
    target.write_text(json.dumps(drawn(seabed), separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"{FILE}: the Briefing's map, {target.stat().st_size / 1e3:.0f} KB")
    return target


def check(seabed: Path = SEABED_DIR) -> list[str]:
    """What is wrong with the stored cut, if anything."""

    target = seabed / FILE
    if not target.exists():
        return [f"{target} missing: run python -m forecast.briefmap"]
    if json.loads(target.read_text(encoding="utf-8")) != json.loads(json.dumps(drawn(seabed))):
        return [f"{FILE} is not cut from the seabed stored beside it: run python -m forecast.briefmap"]
    return []


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    if a.check:
        problems = check()
        for p in problems:
            print(p)
        return 1 if problems else 0
    build()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

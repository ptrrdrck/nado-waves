"""Point Loma's skyline as each break sees it, for the Briefing's sunset.

    python -m forecast.skyline            # build data/nearshore/<break>_skyline.csv

PRECOMPUTE ONLY. Needs numpy and rasterio (requirements-precompute.txt) and
reads the survey over the network. The forecast never imports this module;
`forecast.sunset` reads the tables it writes.

Owner's request, 2026-10-16 (BRIEFING §42): for most of the year the sun sets
behind the Point Loma peninsula, several minutes before the sea-horizon time
every published table gives, and through the winter it sets in the sea to the
LEFT of the point. Both are a matter of where the land stands against the sky
from each break, and USGS CoNED, the survey the seabed grids are cut from, is
TOPObathymetric: Point Loma's ridge is in it beside the seabed.

THE SURVEY'S OWN 1 m CELLS, not the 32 m grid the rays are traced over (until
2026-12-28 it was that grid). At Point Loma's 4.7 km a 32 m cell is 0.4° wide,
most of the sun's own width, and an average over it: the tip's face came out
at 56° where the 1 m cells have 74°, and its foot 0.3° too far left.

For each break and each azimuth (every `AZ_STEP_DEG` across `AZ_RANGE`) a
straight line is walked from the break out over the survey, and the land on it
(above MSL) is turned into the angle it stands above the eye's horizontal:

    atan((h - EYE_M) / d) - d (1 - K) / 2R

the last term the Earth's curvature less the terrestrial refraction that
lifts a distant hill (k = 0.13, the surveyors' standard). The largest angle
along the line is the skyline at that azimuth. An azimuth with no land on it
is open sea, written as an empty cell -- never a number, because the sea's
own horizon is a different thing (`forecast.sunset` sets it at zero, as the
published times do).

AZIMUTHS ARE FROM TRUE NORTH, as the sun's are. The survey is on a UTM grid
whose north is 0.105° off at Coronado (`utm.convergence`); until 2026-12-28
the lines were walked by the grid's north and the table filed as if true.

WHAT IT IS NOT. CoNED is bare earth: the trees along the ridge, the lighthouse
and the buildings on Point Loma are not in it, so the skyline here is the
LOWEST the real one can be and the sunset computed from it the LATEST.
Land within `NEAR_M` of the break is skipped: it is the observer's own beach.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

from .geometry import load
from .raytrace import BATHY_DIR, BREAKS, OUT_DIR
from .utm import convergence, to_utm

#: The eye above mean sea level: standing on the sand near the water. Two
#: metres either way moves the skyline 0.02° at Point Loma's 5-8 km, about
#: six seconds of sunset.
EYE_M = 3.0
#: Terrestrial refraction coefficient (light from a distant hill bends down
#: toward the observer, lifting it); 0.13 is the surveyors' standard.
K = 0.13
EARTH_R_M = 6371000.0
#: West-south-west to west-north-west, every sunset azimuth of the year at
#: 32.7° N (about 241-299°) with margin either side.
AZ_RANGE = (225.0, 315.0)
AZ_STEP_DEG = 0.02
#: One of the survey's cells a step.
STEP_M = 1.0
#: The observer's own beach is not the skyline.
NEAR_M = 200.0
#: Past the far shore of the peninsula on every line walked: 9.5 km at most.
FAR_M = 14000.0
#: Sea left round the land read from the survey. West of the tip the
#: peninsula's ocean side runs ~2 km further out as it goes north.
WEST_M = 3000.0
SOUTH_M = 500.0


class Land:
    """Heights above mean sea level, metres, on a north-up UTM grid."""

    def __init__(self, height: np.ndarray, left: float, top: float, cell: float):
        self.height, self.left, self.top, self.cell = height, left, top, cell

    def at(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """The cell each point is in; NaN off the grid."""

        col = np.floor((x - self.left) / self.cell).astype(int)
        row = np.floor((self.top - y) / self.cell).astype(int)
        inside = (col >= 0) & (row >= 0) & (col < self.height.shape[1]) & (row < self.height.shape[0])
        out = np.full(x.shape, np.nan)
        out[inside] = self.height[row[inside], col[inside]]
        return out


def survey(positions: list[tuple[float, float]], tip: list[tuple[float, float]]) -> Land:
    """CoNED's own 1 m cells over everything the lines from `positions` (the
    breaks) cross, from Point Loma's charted `tip` outline up the peninsula to
    the northernmost line walked."""

    import rasterio
    from rasterio.windows import from_bounds

    from collector.bathymetry import SOURCE_NODATA, SOURCE_VRT

    at, point = [to_utm(*p) for p in positions], [to_utm(*p) for p in tip]
    left = math.floor(min(x for x, _ in point) - WEST_M)
    right = math.ceil(max(x for x, _ in at))
    bottom = math.floor(min(y for _, y in point) - SOUTH_M)
    slope = 1 / math.tan(math.radians(360.0 - AZ_RANGE[1]))
    top = math.ceil(max(y + (x - left) * slope for x, y in at))
    # The survey is NAVD88; the sea is not at its zero (CO-OPS's offset, as
    # `collector.bathymetry` fetched it for the seabed grids).
    msl = json.loads((BATHY_DIR / "regional.json").read_text())["datum"]["msl_above_navd88_m"]
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
                      CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif,.vrt",
                      GDAL_HTTP_MAX_RETRY="4", GDAL_HTTP_RETRY_DELAY="2"):
        with rasterio.open(f"/vsicurl/{SOURCE_VRT}") as src:
            cell = src.res[0]
            z = src.read(1, window=from_bounds(left, bottom, right, top, src.transform),
                         out_dtype="float32")
    z[z <= SOURCE_NODATA + 1] = np.nan
    return Land(z - np.float32(msl), left, top, cell)


def skyline(land: Land, position: tuple[float, float]) -> list[tuple[float, float | None, float | None]]:
    """(true azimuth, elevation angle in degrees or None for open sea, distance
    in metres of the land that sets it) every `AZ_STEP_DEG`."""

    x0, y0 = to_utm(*position)
    turn = convergence(*position)
    d = np.arange(NEAR_M, FAR_M, STEP_M)
    drop = np.degrees(d * (1 - K) / (2 * EARTH_R_M))
    n = int(round((AZ_RANGE[1] - AZ_RANGE[0]) / AZ_STEP_DEG)) + 1
    out = []
    for i in range(n):
        az = AZ_RANGE[0] + i * AZ_STEP_DEG
        grid = math.radians(az + turn)
        h = land.at(x0 + d * math.sin(grid), y0 + d * math.cos(grid))
        k = np.flatnonzero(h > 0)
        if not k.size:
            out.append((round(az, 2), None, None))
            continue
        ang = np.degrees(np.arctan2(h[k] - EYE_M, d[k])) - drop[k]
        best = int(np.argmax(ang))
        out.append((round(az, 2), round(float(ang[best]), 4), round(float(d[k[best]]))))
    return out


def write(rows, break_id: str, out_dir: Path = OUT_DIR) -> Path:
    path = out_dir / f"{break_id}_skyline.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["azimuth_deg", "elevation_deg", "distance_m"])
        for az, el, dist in rows:
            w.writerow([f"{az:.2f}", "" if el is None else f"{el:.4f}", "" if dist is None else dist])
    return path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--break", dest="only", choices=BREAKS)
    args = parser.parse_args(argv)
    spots, blockers = load()
    by_id = {s.id: s for s in spots}
    tip = next(b for b in blockers if b.name.startswith("Point Loma"))
    land = survey([by_id[b].position for b in BREAKS], tip.outline)
    for sid in BREAKS:
        if args.only and sid != args.only:
            continue
        rows = skyline(land, by_id[sid].position)
        up = [r for r in rows if r[1] is not None]
        print(f"{sid}: first land at {up[0][0]:.2f}°, highest {max(r[1] for r in up):.2f}° "
              f"-> {write(rows, sid)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

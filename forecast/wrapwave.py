"""The ray method round Point Loma against a wave-resolving model (handoff item 27f).

    python -m forecast.wrapwave --controls          # step 1: the model's own controls
    python -m forecast.wrapwave --ib                # step 2: Imperial Beach against CDIP 155
    python -m forecast.wrapwave --coronado          # step 3: Center and South, then the carry
    python -m forecast.wrapwave ... --write         # ... and docs/wrap_wave.md
    python -m forecast.wrapwave ... --jobs 4        # worker processes (default: all cores)

REPORT ONLY. Nothing here is fitted, nothing ships, nothing the forecast reads
is written. BRIEFING §60-§63a left the wrap round Point Loma (70-75% of
Center's and South's big-westerly 5 m energy) standing on the ray method
alone: refraction by rays, diffraction added edge by edge. This computes the
same transfer by `forecast.parabolic`, a wide-angle parabolic mild-slope model
that does refraction and diffraction together, on the chain's own seabed
(`raytrace.Bathymetry`, the imaged islands as land, MSL), read at the chain's
own start points, and sets it against the chain's tables. Beyond the
chain's grids it takes GMRT's 400 m context grid for land and depth
(`depth_fn`).

THE TRANSFER. For one frequency and one offshore heading θ0 the model's
|η|² at a start point, for a unit deep-water plane wave, is the energy the
heading delivers there per unit offshore spectral density: the same number the
chain's rows give as Σ diff_gain·near_width over the rays whose offshore
heading falls at θ0. Each 46232 bin is averaged over `N_SUB` sub-frequencies
and each 1° heading cell over ten 0.1° headings: an incoherent sum, as a
spectrum is, so interference between paths of different length averages out
as it does in the sea.

THE GRIDS (`plan`). One march axis per sector of offshore headings (`AXES`),
chosen so the incident wave and its arrival at the beach both stay within ~60°
of it. Square cells of a fifteenth of the wavelength in 5 m of water
(`PPW`). The start line lies in water at least `DEEP_FRAC`·L0 deep across
every heading's stationary point, found two ways: the straight line back from
the receiver, and the chain's own rays traced back to deep water at that
frequency (`raytrace.trace`), each with the Fresnel margin and taper of
`parabolic.edge_margin`.

Caches in `data/live/mildslope/` (gitignored); a job is skipped when its file
exists.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import pickle
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "live" / "mildslope"
OUT = ROOT / "docs" / "wrap_wave.md"

#: Grid points per wavelength at REF_DEPTH (the start points sit at 5 m).
PPW = 15.0
REF_DEPTH = 5.0
#: Grid spacings the bins are rounded down to, so bins can share frames.
SPACINGS = (1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 12.0)
#: The start line lies in water at least this many deep-water wavelengths deep.
DEEP_FRAC = 0.6
#: 46232 bins carried by the model; outside them the rays' own transfer stays.
FREQ_RANGE = (0.035, 0.20)
#: Sub-frequencies a bin is averaged over (midpoints of equal sub-bins).
N_SUB = 5
#: Offshore headings are read every this many degrees, averaged into 1° cells.
HEADING_STEP = 0.1

#: Per site: (march axis bearing, read from, read to, used from, used to), the
#: offshore headings FROM. Each axis reads a sector; neighbouring sectors
#: overlap and the overlap is the axis-rotation control (20° apart); the
#: headings each axis is USED for do not overlap.
AXES = {
    "coronado": ((45.0, 200.0, 260.0, 200.0, 252.5),
                 (65.0, 245.0, 295.0, 252.5, 287.5),
                 (85.0, 280.0, 325.0, 287.5, 325.0)),
    # At Imperial Beach no straight start line south of the buoy is deep:
    # Baja's coast runs south-south-east from the border and the islands sit
    # south-west, so the planned 10° axis found land on its start line out to
    # 80 km. A 35° axis reading 175-210° clears both at every bin tried; the
    # headings 150-175° (mostly behind Baja from the buoy) keep the rays'.
    "imperial_beach": ((35.0, 175.0, 210.0, 175.0, 205.0),
                       (40.0, 200.0, 250.0, 205.0, 245.0),
                       (75.0, 240.0, 295.0, 245.0, 290.0),
                       (105.0, 285.0, 330.0, 290.0, 330.0)),
}
BREAKS = ("coronado_north", "coronado_center", "coronado_south")
#: CDIP 155's position: CDIP's own extent over its deployments, its centre
#: (`forecast.nearshoretest`, docs/nearshore_test.md), seabed 20.91 m MSL.
IB_BUOY = (32.56960, -117.16897)


# ------------------------------------------------------------------ inputs

def bins(lo: float = FREQ_RANGE[0], hi: float = FREQ_RANGE[1]) -> list[tuple[float, float, float]]:
    """(centre, low edge, high edge) of the 46232 bins the model carries."""

    from .mopdepth import bin_edges
    from .raytrace import frequencies

    fs = frequencies()
    return [(f, a, b) for f, (a, b) in zip(fs, bin_edges(fs)) if lo - 1e-9 <= f <= hi + 1e-9]


def sub_frequencies(lo: float, hi: float, n: int = N_SUB) -> np.ndarray:
    return lo + (hi - lo) * (np.arange(n) + 0.5) / n


def spacing(f: float, ppw: float = PPW) -> float:
    from .raytrace import wavenumber

    lam = 2.0 * math.pi / float(wavenumber(2.0 * math.pi * f, np.array([REF_DEPTH]))[0])
    target = lam / ppw
    return max([s for s in SPACINGS if s <= target] or [SPACINGS[0]])


def receivers(site: str) -> list[tuple[str, float, float]]:
    """(name, easting, northing): the chain's own start points, or the buoy."""

    from .utm import to_utm

    if site == "coronado":
        out = []
        for b in BREAKS:
            meta = json.loads((ROOT / "data" / "nearshore" / f"{b}.json").read_text())
            out.append((b, *to_utm(meta["start_lat"], meta["start_lon"])))
        return out
    if site == "imperial_beach":
        return [("ib_buoy", *to_utm(*IB_BUOY))]
    raise ValueError(site)


_BATHY = None
_CONTEXT = None


def bathymetry():
    global _BATHY
    if _BATHY is None:
        from .raytrace import Bathymetry
        _BATHY = Bathymetry.load()
    return _BATHY


def context():
    """GMRT's 400 m context grid (MSL; the map's), for land and depth beyond
    the chain's grids."""

    global _CONTEXT
    if _CONTEXT is None:
        from .raytrace import BATHY_DIR, Grid
        meta = json.loads((BATHY_DIR / "context.json").read_text())
        raw = np.load(BATHY_DIR / "context.npz")["elevation_dm"].astype(float)
        raw[raw == meta["nodata"]] = np.nan
        a, _, left, _, _, top = meta["transform"]
        _CONTEXT = Grid.from_elevation(raw / 10.0, left, top, a, 0.0)
    return _CONTEXT


def depth_fn(e, n):
    """Depth below MSL: the chain's own grids where they cover (the imaged
    islands burned in), GMRT's context grid beyond them. The chain's rays need
    no land there (their straight legs are tested against the charted
    blockers); the model does: with deep water assumed beyond the grids, 7-22%
    of the rotated frames' area out there was Baja or the coast north of La
    Jolla."""

    e, n = np.asarray(e, float), np.asarray(n, float)
    h, _, _, _, covered = bathymetry().sample(e, n)
    if (~covered).any():
        ctx = context()
        out = ~covered & ctx.inside(e, n)
        if out.any():
            h[out] = ctx.sample(e[out], n[out])[0]
    return h


def covered_fn(e, n):
    return bathymetry().sample(np.asarray(e, float), np.asarray(n, float))[4]


# ------------------------------------------------------------------ the chain's rays, for sizing

def ray_exits(site: str, f: float) -> list[tuple[float, float, float]]:
    """(exit easting, exit northing, offshore heading) of every ray the chain
    traces back to deep water from each receiver at frequency f, every 0.5°
    of arrival heading over the seaward half (both halves at the buoy)."""

    from . import raytrace as rt

    bathy = bathymetry()
    _, blockers = rt.load()
    islands = rt.islands_from(blockers)
    rt.ring_depths(bathy, islands)
    out = []
    for name, e, n in receivers(site):
        if site == "coronado":
            spots = {s.id: s for s in rt.load()[0]}
            normal = spots[name].normal
            near = (normal - 90.0 + 0.25 + 0.5 * np.arange(360)) % 360.0
        else:
            near = (0.25 + 0.5 * np.arange(720)) % 360.0
        rays = rt.trace(bathy, e, n, near, 1.0 / f, islands)
        ok = rays.status == rt.DEEP
        out += list(zip(rays.exit_x[ok], rays.exit_y[ok], rays.off_from_deg[ok]))
    return out


# ------------------------------------------------------------------ plans

@dataclass
class Plan:
    site: str
    axis: float
    read: tuple[float, float]
    use: tuple[float, float]
    f: float
    lo: float
    hi: float
    dx: float
    l_up: float
    frame: object
    taper: float
    side: float
    start_min_depth: float
    flags: list = field(default_factory=list)


def plan(site: str, axis_index: int, f: float, lo: float, hi: float, dx_factor: float = 1.0,
         read: tuple[float, float] | None = None, axis: float | None = None,
         edge_u: float | None = None) -> Plan:
    """The frame for one site, axis and bin (see the module docstring)."""

    from .parabolic import EDGE_U, Frame, SIDE_L0, SPONGE_M, G, edge_margin

    bearing, r0, r1, u0, u1 = AXES[site][axis_index]
    bearing = axis if axis is not None else bearing
    read = read or (r0, r1)
    dx = spacing(f) * dx_factor
    l0 = G / (2.0 * math.pi * f * f)
    side = max(SPONGE_M, SIDE_L0 * l0)
    recs = receivers(site)
    b = math.radians(bearing)
    ex, ey = (math.sin(b), math.cos(b)), (-math.cos(b), math.sin(b))
    ce = sum(e for _, e, _ in recs) / len(recs)
    cn = sum(n for _, _, n in recs) / len(recs)
    rel = [((e - ce) * ex[0] + (n - cn) * ex[1], (e - ce) * ey[0] + (n - cn) * ey[1]) for _, e, n in recs]
    exits = ray_exits(site, f)
    froms = np.arange(read[0], read[1] + 1e-9, 1.0)
    gam = ((bearing - (froms + 180.0) + 180.0) % 360.0) - 180.0
    in_read = [(xe, ye, off) for xe, ye, off in exits if read[0] - 2 <= off <= read[1] + 2]
    # The start line must also lie upwave of every ray's exit (where the
    # chain's rays reach deep water at this frequency).
    l_min = 4000.0
    for xe, ye, _ in in_read:
        l_min = max(l_min, -((xe - ce) * ex[0] + (ye - cn) * ex[1]) + 2000.0)
    best = None
    for l_up in np.arange(l_min, 80001.0, 1000.0):
        spans, tapers = [], []
        for xr, yr in rel:
            xr = xr + l_up
            for g in gam:
                if abs(g) > 75.0:
                    continue
                m, t = edge_margin(l0, xr, g, edge_u or EDGE_U)
                ys = yr - xr * math.tan(math.radians(g))
                spans += [ys - m, ys + m]
                tapers.append(t)
        for xe, ye, off in in_read:
            # The ray's straight deep-water leg, back to the start line.
            d = (math.sin(math.radians(off)), math.cos(math.radians(off)))
            xa = (xe - ce) * ex[0] + (ye - cn) * ex[1] + l_up
            ya = (xe - ce) * ey[0] + (ye - cn) * ey[1]
            dxa = d[0] * ex[0] + d[1] * ex[1]
            if dxa >= -1e-6:
                continue
            s = -xa / dxa
            ys = ya + s * (d[0] * ey[0] + d[1] * ey[1])
            g = ((bearing - (off + 180.0) + 180.0) % 360.0) - 180.0
            xr = max(x for x, _ in rel) + l_up
            m, t = edge_margin(l0, xr, g, edge_u or EDGE_U)
            spans += [ys - m, ys + m]
        y_lo, y_hi = min(spans), max(spans)
        taper = max(tapers)
        # Depth along the start line over the span (land fails; off the grids is deep).
        yy = np.arange(y_lo, y_hi, 100.0)
        e = ce - l_up * ex[0] + yy * ey[0]
        n = cn - l_up * ex[1] + yy * ey[1]
        h = depth_fn(e, n)
        h = np.where(np.isfinite(h), h, 1e4)
        hmin = float(h.min())
        if best is None or hmin > best[1]:
            best = (l_up, hmin, y_lo, y_hi, taper)
        if hmin >= DEEP_FRAC * l0:
            best = (l_up, hmin, y_lo, y_hi, taper)
            break
    l_up, hmin, y_lo, y_hi, taper = best
    flags = [] if hmin >= DEEP_FRAC * l0 else [f"start line {hmin:.0f} m deep (< {DEEP_FRAC} L0 = {DEEP_FRAC * l0:.0f} m)"]
    y0 = y_lo - taper - side
    ny = int(math.ceil((y_hi - y_lo + 2.0 * (taper + side)) / dx))
    # A few hundred metres past the furthest receiver, for the λ/2-disc control.
    nx = int(math.ceil((max(x for x, _ in rel) + l_up + 300.0) / dx)) + 2
    frame = Frame(ce - l_up * ex[0], cn - l_up * ex[1], bearing, dx, nx, ny, y0)
    return Plan(site, bearing, read, (u0, u1), f, lo, hi, dx, l_up, frame, taper, side, hmin, flags)


# ------------------------------------------------------------------ jobs

def job_name(site: str, axis_index: int, f: float, variant: dict) -> str:
    tag = "_".join(f"{k}{v}" for k, v in sorted(variant.items())) or "base"
    return f"{site}/a{axis_index}_{f:.4f}_{tag}.npz"


def run_job(site: str, axis_index: int, f: float, lo: float, hi: float, variant: dict | None = None,
            refresh: bool = False) -> Path:
    """One site, axis and bin: the model's η at every receiver for every
    heading read, at each sub-frequency (and the arrival direction at the
    middle one). `variant` changes one thing for a control: dx_factor,
    h_absorb, n_sub, cluster (metres), curvature, axis, read."""

    from . import parabolic as pb

    variant = dict(variant or {})
    path = CACHE / job_name(site, axis_index, f, variant)
    if path.exists() and not refresh:
        return path
    t0 = time.time()
    p = plan(site, axis_index, f, lo, hi, dx_factor=variant.get("dx_factor", 1.0),
             read=variant.get("read"), axis=variant.get("axis"), edge_u=variant.get("edge_u"))
    frame = p.frame
    grid = frame.depth_grid(depth_fn)
    h_absorb = variant.get("h_absorb", pb.H_ABSORB)
    recs = receivers(site)
    rec_objs, names = [], []
    radius = 0.0
    if variant.get("cluster"):
        from .raytrace import wavenumber
        lam5 = 2.0 * math.pi / float(wavenumber(2.0 * math.pi * f, np.array([REF_DEPTH]))[0])
        radius = 0.25 * lam5 * float(variant["cluster"])
    for name, e, n in recs:
        x, y = frame.to_frame(e, n)
        pts = [(0.0, 0.0)]
        if radius:
            pts += [(radius * math.cos(a), radius * math.sin(a)) for a in np.radians(np.arange(0, 360, 90))]
        for m, (ddx, ddy) in enumerate(pts):
            rec_objs.append(pb.Receiver(f"{name}#{m}", float(x) + ddx, float(y) + ddy, ("phi",)))
            names.append((name, m))
    froms = np.round(np.arange(p.read[0], p.read[1] + 1e-9, HEADING_STEP), 4)
    n_sub = variant.get("n_sub", N_SUB)
    subs = sub_frequencies(lo, hi, n_sub)
    eta = np.empty((n_sub, len(rec_objs), froms.size), complex)
    arrive = {}
    for si, fs in enumerate(subs):
        omega = 2.0 * math.pi * fs
        sides = frame.sides(omega, p.side, p.taper)
        kfix = pb.curvature(grid, omega, frame.dx, h_absorb) if variant.get("curvature") else None
        this = list(rec_objs)
        if si == n_sub // 2 and not radius:
            # The middle sub-frequency also reads the arrival direction.
            this = [pb.Receiver(r.name, r.x, r.y, ("phi", "dx", "dy")) for r in rec_objs]
        g = pb.adjoint(frame, grid, depth_fn, omega, this, h_absorb=h_absorb, sides=sides, kfix=kfix)
        vals = pb.project(frame, depth_fn, omega, g, froms, h_absorb=h_absorb, sides=sides)
        for ri, r in enumerate(this):
            eta[si, ri] = vals[(r.name, "phi")]
            if "dx" in r.kinds:
                arrive[r.name] = pb.flux_from(vals[(r.name, "phi")], vals[(r.name, "dx")],
                                              vals[(r.name, "dy")], frame)
        if si == n_sub // 2:
            # Where the sensitivity sits on the start line: share of |g|²
            # in the taper and the sides, and over water shallower than the
            # deep-water criterion.
            k_s, amp, h_s = pb.start_line(frame, depth_fn, omega, 0, sides, h_absorb)
            gg = sum(np.abs(g[(r.name, "phi")]) ** 2 for r in this)
            full = sides.taper >= 1.0
            l0 = pb.G / (2.0 * math.pi * fs * fs)
            diag = {"edge_share": float(gg[~full].sum() / gg.sum()),
                    "shallow_share": float(gg[(h_s < DEEP_FRAC * l0)].sum() / gg.sum())}
    CACHE.joinpath(site).mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, froms=froms, subs=subs, eta=eta,
                        names=np.array([f"{n}#{m}" for n, m in names]),
                        arrive=np.array([arrive.get(f"{nm}#0", np.full(froms.size, np.nan)) for nm, _, _ in recs]),
                        meta=json.dumps({"site": site, "axis": p.axis, "read": p.read, "use": p.use, "f": f,
                                         "lo": lo, "hi": hi, "dx": p.dx, "l_up": p.l_up, "nx": frame.nx,
                                         "ny": frame.ny, "taper": p.taper, "side": p.side,
                                         "start_min_depth": p.start_min_depth, "flags": p.flags,
                                         "variant": variant, "seconds": round(time.time() - t0, 1), **diag}))
    return path


def load_job(path: Path) -> dict:
    z = np.load(path, allow_pickle=False)
    out = {k: z[k] for k in z.files if k != "meta"}
    out["meta"] = json.loads(str(z["meta"]))
    return out


def run_jobs(jobs: list[tuple], n: int | None = None) -> list[Path]:
    """Run (site, axis_index, f, lo, hi, variant) jobs over worker processes."""

    todo = [j for j in jobs if not (CACHE / job_name(j[0], j[1], j[2], j[5])).exists()]
    if todo:
        n = n or os.cpu_count() or 1
        if n > 1 and len(todo) > 1:
            import multiprocessing as mp

            ctx = mp.get_context("spawn")
            with ctx.Pool(min(n, len(todo)), initializer=_quiet) as pool:
                for k, path in enumerate(pool.imap_unordered(_run_one, todo)):
                    state = "done" if path.exists() else "MISSING"
                    print(f"  {k + 1}/{len(todo)} {path.relative_to(CACHE)} {state}", flush=True)
        else:
            for k, j in enumerate(todo):
                path = _run_one(j)
                print(f"  {k + 1}/{len(todo)} {path.relative_to(CACHE)} {'done' if path.exists() else 'MISSING'}", flush=True)
    return [CACHE / job_name(j[0], j[1], j[2], j[5]) for j in jobs]


def _quiet():
    os.environ["OMP_NUM_THREADS"] = "1"


def _run_one(j):
    site, a, f, lo, hi, variant = j
    try:
        return run_job(site, a, f, lo, hi, variant)
    except Exception as exc:  # one failed job is reported, never the pool
        import traceback
        print(f"  FAILED {job_name(site, a, f, variant)}: {exc!r}\n{traceback.format_exc()}", flush=True)
        return CACHE / job_name(site, a, f, variant)


# ------------------------------------------------------------------ step 1: the known answers

KNOWN = CACHE / "known_answers.json"


def known_answers(refresh: bool = False) -> dict:
    """`forecast.parabolic`'s known-answer controls, cached (the planar set
    takes ~25 min): the adjoint against the forward march, the flux kept,
    Sommerfeld's half-plane at 0°, 30° and 45° to the axis (cut and damped
    screens, with the exact one-way answer beside it), the planar beach at
    8, 12 and 16 s with the axis along the normal and turned ±30°, and the
    chain's own rays on that beach."""

    from . import parabolic as pb

    if KNOWN.exists() and not refresh:
        return json.loads(KNOWN.read_text())
    out = {"adjoint": pb.adjoint_control(),
           "flux": {"unrotated": pb.flux_control(), "rotated": pb.flux_control(rotation_deg=pb.ROTATION_DEG)},
           "sommerfeld": {}, "planar": [], "planar_rays": []}
    for g0 in (0.0, 30.0, 45.0):
        for screen in ("cut", "damped"):
            sm = pb.sommerfeld_summary(pb.sommerfeld_control(g0, screen=screen))
            sm["by_radius"] = {str(k): v for k, v in sm["by_radius"].items()}
            out["sommerfeld"][f"{g0:g}_{screen}"] = sm
    thetas = (-60.0, -45.0, -25.0, 0.0, 25.0, 45.0, 60.0)
    for period in (8.0, 12.0, 16.0):
        for turn in (0.0, 30.0, -30.0):
            out["planar"] += pb.planar_control(period, [t for t in thetas if abs(turn - t) <= 60.0], turn)
        for depth in (10.0, 5.0):
            out["planar_rays"] += pb.planar_rays(period, list(thetas), depth)
    KNOWN.parent.mkdir(parents=True, exist_ok=True)
    KNOWN.write_text(json.dumps(out, indent=1))
    return out


# ------------------------------------------------------------------ step 1: the real-seabed controls

#: The two bins the real-seabed controls run at (14.3 s and 11.1 s), on the
#: middle axis's sector, and what each control changes.
CONTROL_BINS = (0.07, 0.09)
CONTROL_VARIANTS = (
    ("grid Δ/√2", {"dx_factor": 0.7071}),
    ("absorber 1 m", {"h_absorb": 1.0}),
    ("absorber 3 m", {"h_absorb": 3.0}),
    ("3 sub-frequencies", {"n_sub": 3}),
    ("9 sub-frequencies", {"n_sub": 9}),
    ("λ/2 disc", {"cluster": 1}),
    ("curvature term on", {"curvature": 1}),
    ("axis 45° (−20°)", {"axis": 45.0, "read": (245.0, 295.0)}),
    ("axis 85° (+20°)", {"axis": 85.0, "read": (245.0, 295.0)}),
    # Added after the first runs: the stated check that under 0.1% of the
    # receivers' sensitivity sits in the start line's taper and sides failed
    # (1.2% at 14.3 s, 26.5% at 11.1 s); what that does to the readouts is
    # measured by margins half as wide again.
    ("margins 6 Fresnel widths", {"edge_u": 6.0}),
)
#: The headings every control reads at Center and South, and its sectors.
CONTROL_SECTORS = ((255.0, 270.0), (270.0, 290.0), (255.0, 290.0))


def control_jobs() -> list[tuple]:
    out = []
    for f, lo, hi in bins():
        if not any(abs(f - c) < 1e-6 for c in CONTROL_BINS):
            continue
        out.append(("coronado", 1, f, lo, hi, {}))
        for _, v in CONTROL_VARIANTS:
            out.append(("coronado", 1, f, lo, hi, v))
    return out


def sector_sum(k2: np.ndarray, cells: np.ndarray, lo: float, hi: float) -> float:
    """∫ K² dθ0 over [lo, hi), radians: the energy a uniform unit offshore
    density over the sector delivers."""

    sel = (cells >= lo) & (cells < hi) & np.isfinite(k2)
    return float(np.sum(k2[sel]) * math.radians(1.0))


def ray_sub_tables(break_id: str, f: float, lo: float, hi: float, n: int = N_SUB):
    """The chain's own table (`raytrace.table`, shipped geometry, the 0.5°
    comb) at the bin's sub-frequencies, cached: so the rays are averaged over
    the same frequencies as the model."""

    from . import raytrace as rt
    from .nearshore import load_tables
    from .wrapbudget import table_from_rows

    path = CACHE / "rays" / f"{break_id}_{f:.4f}_{n}.json"
    if path.exists():
        rows = json.loads(path.read_text())
    else:
        spots, blockers = rt.load()
        spot = {sp.id: sp for sp in spots}[break_id]
        rows, _ = rt.table(bathymetry(), spot, blockers, list(sub_frequencies(lo, hi, n)))
        rows = [{k: str(v) for k, v in r.items()} for r in rows]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(rows))
    return table_from_rows(break_id, rows, load_tables()[break_id].start_depth_m)


def control_summary() -> dict:
    """Each control's sector transfers at Center and South over the base
    run's, and the base against the chain's own rays."""

    cells = np.arange(245.5, 295.0, 1.0)
    out = {}
    for f, lo, hi in bins():
        if not any(abs(f - c) < 1e-6 for c in CONTROL_BINS):
            continue
        base = CACHE / job_name("coronado", 1, f, {})
        if not base.exists():
            continue
        row = {"meta": load_job(base)["meta"]}
        for b in ("coronado_center", "coronado_south"):
            k_base = model_transfer([base], b, cells, use_only=False)
            k_ray = ray_transfer(b, f, cells)
            sub_t = ray_sub_tables(b, f, lo, hi)
            k_ray_sub = np.mean([ray_transfer(b, fs, cells, sub_t) for fs in sub_frequencies(lo, hi)], axis=0)
            entry = {"base": {s: sector_sum(k_base, cells, *s) for s in CONTROL_SECTORS},
                     "rays": {s: sector_sum(k_ray, cells, *s) for s in CONTROL_SECTORS},
                     "rays_sub": {s: sector_sum(k_ray_sub, cells, *s) for s in CONTROL_SECTORS}, "variants": {}}
            for label, v in CONTROL_VARIANTS:
                path = CACHE / job_name("coronado", 1, f, v)
                if not path.exists():
                    continue
                if v.get("cluster"):
                    ks = [model_transfer([path], b, cells, use_only=False, member=m) for m in range(5)]
                    k_v = np.nanmean(np.vstack(ks), axis=0)
                else:
                    k_v = model_transfer([path], b, cells, use_only=False)
                entry["variants"][label] = {s: sector_sum(k_v, cells, *s) / entry["base"][s]
                                            if entry["base"][s] > 0 else float("nan") for s in CONTROL_SECTORS}
            row[b] = entry
        out[f] = row
    return out


# ------------------------------------------------------------------ the model's transfer, carried

def model_fine(site: str, name: str, f: float, skip_flagged: bool = False) -> tuple[np.ndarray, np.ndarray] | None:
    """(offshore headings every HEADING_STEP, |η|² averaged over the bin's
    sub-frequencies) at one receiver, each heading from the axis its sector is
    USED for; None if any axis's job for the bin is missing. `skip_flagged`
    leaves out every frame whose start line failed the deep-water criterion
    (its headings then keep the rays' transfer)."""

    heads, vals = [], []
    for a in range(len(AXES[site])):
        path = CACHE / job_name(site, a, f, {})
        if not path.exists():
            return None
        z = load_job(path)
        if skip_flagged and z["meta"]["flags"]:
            continue
        lo, hi = z["meta"]["use"]
        ri = list(z["names"]).index(f"{name}#0")
        e2 = np.nanmean(np.abs(z["eta"][:, ri, :]) ** 2, axis=0)
        sel = (z["froms"] >= lo - 1e-9) & (z["froms"] < hi - 1e-9)
        heads.append(z["froms"][sel])
        vals.append(e2[sel])
    if not heads:
        return np.zeros(0), np.zeros(0)
    h = np.concatenate(heads)
    order = np.argsort(h)
    return h[order], np.concatenate(vals)[order]


def ray_cells(table, sp, grids, friction: dict | None) -> dict[int, tuple[np.ndarray, np.ndarray]]:
    """Per 46232 bin, the chain's energy at its start in 1° offshore cells
    (cell c = [c, c + 1)), before and after friction (`friction`: carry's
    `ray_friction`, None = before only): Σ density·width·diff_gain over each
    ray's offshore samples, exactly as `nearshore.carry` sums it."""

    freqs = sorted(table.by_freq)
    out = {}
    for i, f in enumerate(sp.frequencies):
        g = grids.get(i)
        if g is None or not freqs:
            continue
        near = min(freqs, key=lambda t: abs(t - f))
        if abs(near - f) > 0.05 * f:
            continue
        h, w, cell, ray_j = _samples(table, near)
        e = _density(g, h) * w
        before = np.bincount(cell, e, 360)
        if friction is None:
            out[i] = (before, before.copy())
            continue
        fr = friction.get(near, [])
        keep = np.array([x if x is not None else 0.0 for x in fr], float)
        out[i] = (before, np.bincount(cell, e * keep[ray_j], 360))
    return out


_SAMPLES: dict = {}


def _samples(table, near: float):
    """Every carrying ray's offshore samples at one frequency, flattened:
    heading, weight (fan weight × width × diff_gain), its 1° cell, and the
    ray's index (for its friction share). Cached per table and frequency."""

    key = (id(table), near)
    if key not in _SAMPLES:
        hs, ws, js = [], [], []
        for j, ray in enumerate(table.by_freq[near]):
            if ray.diff_gain <= 0:
                continue
            for h, w in ray.samples():
                hs.append(h)
                ws.append(w * ray.width_rad * ray.diff_gain)
                js.append(j)
        h = np.array(hs, float)
        _SAMPLES[key] = (h, np.array(ws, float), np.floor(h % 360.0).astype(int) % 360, np.array(js, int))
    return _SAMPLES[key]


def _density(grid, h: np.ndarray) -> np.ndarray:
    """`nearshore.at` for many headings at once: linear on the 1°-centred
    circular grid."""

    g = np.asarray(grid, float)
    pos = (np.asarray(h, float) - 0.5) % 360.0
    i = np.floor(pos).astype(int)
    frac = pos - i
    return g[i % 360] * (1 - frac) + g[(i + 1) % 360] * frac


def swap_energy(i: int, f: float, sp, grid, cells: tuple[np.ndarray, np.ndarray], fine) -> tuple[float, float, float]:
    """One bin's start-point energy density with the model's transfer swapped
    in where the model reads (its headings), the rays' elsewhere; friction
    held: each 1° cell takes the shipped chain's own survival at this hour,
    a cell the rays leave empty its nearest neighbour's within 10°, else the
    bin's. Returns (energy after friction, the model's part before friction,
    the rays' part over the same cells before friction)."""

    before, after = cells
    total_b = before.sum()
    bin_surv = after.sum() / total_b if total_b > 0 else 1.0
    surv = np.where(before > 0, after / np.where(before > 0, before, 1.0), np.nan)
    heads, k2 = fine
    step = math.radians(HEADING_STEP)
    ok = np.isfinite(k2)
    hcell = np.floor(np.asarray(heads) % 360.0 + 1e-9).astype(int) % 360
    e_cell = np.bincount(hcell[ok], k2[ok] * _density(grid, np.asarray(heads)[ok]) * step, 360)
    covered = np.zeros(360, bool)
    covered[np.unique(hcell)] = True
    s_use = surv.copy()
    for c in np.flatnonzero(covered & ~np.isfinite(surv)):
        cand = [((c + d) % 360) for d in sorted(range(-10, 11), key=abs) if np.isfinite(surv[(c + d) % 360])]
        s_use[c] = surv[cand[0]] if cand else bin_surv
    e = float(np.sum(e_cell[covered] * s_use[covered]) + np.sum(after[~covered]))
    return e, float(e_cell[covered].sum()), float(before[covered].sum())


# ------------------------------------------------------------------ step 2: Imperial Beach

#: 24d's sectors (46232's mean direction FROM) and the gate stated before
#: running (proposal, 2026-11-28): on W-WNW hours with observed Hs >= 2 m
#: the model-fed chain's median Hs over CDIP 155's within GATE_BIG of 1
#: (the shipped chain: 1.03), over every hour within GATE_ALL (1.06); and
#: for step 3 to NAME the ray method, the model over the shipped chain there
#: within GATE_BASE of 1.
#: 24d's published shipped-chain score (docs/nearshore_test.md, 2026-11-21),
#: which step 2's shipped column must reproduce.
NT_24D = {"n": 8782, "n_big_wwnw": 377, "big_wwnw": 1.03, "all": 1.06}
IB_SECTORS = (("S", 150.0, 205.0), ("SSW-SW", 205.0, 235.0), ("WSW-W", 235.0, 270.0),
              ("W-WNW", 270.0, 295.0), ("NW", 295.0, 330.0))
GATE_BIG, GATE_ALL, GATE_BASE = 0.06, 0.10, 0.03


def ib_jobs() -> list[tuple]:
    return [("imperial_beach", a, f, lo, hi, {}) for f, lo, hi in bins() for a in range(len(AXES["imperial_beach"]))]


def ib_run(every: int = 1, skip_flagged: bool = False) -> dict:
    """The year at CDIP 155, hour by hour as `forecast.nearshoretest` runs it
    (its hours, its input, its shipped chain at the buoy), with the model's
    transfer swapped in over the bins and headings it carries (`skip_flagged`:
    not over the frames whose start line failed the deep-water criterion)."""

    from . import nearshoretest as nt
    from .mopcheck import mean_from
    from .nearshore import density_grids

    fetch = json.loads((nt.DATA / "fetch.json").read_text(encoding="utf-8"))
    pid = fetch["mop"]["point"]
    obs, inp, mop = nt.read_series(nt.OBS), nt.read_series(nt.INP), nt.read_series(f"mop_{pid}")
    g = obs["meta"]["global"]
    buoy = nt.point_dict("ib_nearshore_buoy", 0.5 * (g["geospatial_lat_min"] + g["geospatial_lat_max"]),
                         0.5 * (g["geospatial_lon_min"] + g["geospatial_lon_max"]))
    if abs(buoy["lat"] - IB_BUOY[0]) > 1e-4 or abs(buoy["lon"] - IB_BUOY[1]) > 1e-4:
        raise SystemExit(f"the buoy is at {buoy['lat']:.5f}, {buoy['lon']:.5f}, not IB_BUOY {IB_BUOY}")
    normal = nt.md.mop_normal(mop["meta"])
    bathy = bathymetry()
    seabed = nt.md.seabed_at(bathy, buoy["lat"], buoy["lon"])
    shipped = nt.Shipped("ib_nearshore_buoy_shipped", buoy, normal, seabed - 0.05)
    freqs = nt.shipped_frequencies([b[0] for b in inp["bands"]])
    fine = {}
    for f, lo, hi in bins():
        got = model_fine("imperial_beach", "ib_buoy", f, skip_flagged=skip_flagged)
        if got is None:
            raise SystemExit(f"imperial_beach {f} Hz: model jobs missing (run --ib)")
        fine[f] = got
    rows = []
    from .nearshore import carry
    for k, t in enumerate(sorted(mop["energy"])):
        if k % every:
            continue
        to, ti = nt.nearest(obs["times"], t), nt.nearest(inp["times"], t)
        if to is None or ti is None or obs["flag"].get(to) != nt.GOOD_FLAG or inp["flag"].get(ti) != nt.GOOD_FLAG:
            continue
        e_obs, m_obs, e_mop = obs["energy"][to], obs["moments"][to], mop["energy"][t]
        if any(x is None for x in e_obs) or any(x is None for x in m_obs) or any(x is None for x in e_mop):
            continue
        sp = nt.to_spectrum(ti, inp, freqs)
        if sp is None:
            continue
        mem = sp.with_spread("mem")
        grids = density_grids(mem)
        widths = [sp.bin_width(i) for i in range(len(freqs))]
        e_ship = np.zeros(len(freqs))
        e_ms = np.zeros(len(freqs))
        model_b, rays_b = 0.0, 0.0
        cells_all = {}
        for table in shipped.tables:
            got = carry(mem, table, grids=grids, tide_m=None, friction="madsen")
            for i, (b, a) in ray_cells(table, mem, grids, got.ray_friction).items():
                cb, ca = cells_all.get(i, (np.zeros(360), np.zeros(360)))
                cells_all[i] = (cb + b, ca + a)
        for i, (b, a) in cells_all.items():
            e_ship[i] = a.sum()
            f = freqs[i]
            key = next((c for c in fine if abs(c - f) < 1e-6), None)
            if key is None:
                e_ms[i] = a.sum()
                continue
            e, mb, rb = swap_energy(i, f, mem, grids[i], (b, a), fine[key])
            e_ms[i] = e
            model_b += mb * widths[i]
            rays_b += rb * widths[i]
        hs_obs = 4 * math.sqrt(sum(e * (hi - lo) for e, (_, lo, hi) in zip(e_obs, obs["bands"])))
        rows.append({"t": t, "from": mean_from(sp), "hs_obs": hs_obs,
                     "hs_shipped": 4 * math.sqrt(float(np.sum(e_ship * widths))),
                     "hs_model": 4 * math.sqrt(float(np.sum(e_ms * widths))),
                     "swap_model": model_b, "swap_rays": rays_b,
                     "e_ship": e_ship * widths, "e_model": e_ms * widths})
    return {"rows": rows, "freqs": freqs, "buoy": buoy, "seabed": seabed, "normal": normal}


def island_span(site: str) -> str:
    """The bearings (FROM) the Coronado Islands' imaged outlines span from a
    site's receiver(s), e.g. '199-222°'."""

    from .utm import to_utm

    isl = json.loads((ROOT / "data" / "bathymetry" / "islands.json").read_text())["islands"]
    out = []
    for _, e0, n0 in receivers(site):
        bs = [math.degrees(math.atan2(e - e0, n - n0)) % 360.0
              for i in isl for part in i["parts"] for e, n in (to_utm(la, lo) for la, lo in part)]
        out.append(f"{min(bs):.0f}-{max(bs):.0f}°")
    return ", ".join(out)


def ib_transfer() -> dict:
    """Descriptive, not part of the gate: the transfer to the IB buoy before
    friction, per 24d period band and IB sector: the model's (Σ K²·dθ over
    its headings) and the shipped rays' (Σ width·diff_gain, every table),
    each summed over the band's bins."""

    from types import SimpleNamespace

    from . import nearshoretest as nt

    fetch = json.loads((nt.DATA / "fetch.json").read_text(encoding="utf-8"))
    obs, mop = nt.read_series(nt.OBS), nt.read_series(f"mop_{fetch['mop']['point']}")
    g = obs["meta"]["global"]
    buoy = nt.point_dict("ib_nearshore_buoy", 0.5 * (g["geospatial_lat_min"] + g["geospatial_lat_max"]),
                         0.5 * (g["geospatial_lon_min"] + g["geospatial_lon_max"]))
    seabed = nt.md.seabed_at(bathymetry(), buoy["lat"], buoy["lon"])
    shipped = nt.Shipped("ib_nearshore_buoy_shipped", buoy, nt.md.mop_normal(mop["meta"]), seabed - 0.05)
    sectors = [(name, lo, hi) for name, lo, hi in IB_SECTORS if hi > min(a[3] for a in AXES["imperial_beach"])]
    out = {}
    for blo, bhi in BANDS_S:
        sums = {name: [0.0, 0.0] for name, _, _ in sectors}
        for f, _, _ in bins():
            if not (blo <= 1.0 / f < bhi):
                continue
            rays = np.zeros(360)
            for table in shipped.tables:
                got = ray_cells(table, SimpleNamespace(frequencies=[f]), {0: np.ones(360)}, None).get(0)
                if got is not None:
                    rays += got[0]
            heads, k2 = model_fine("imperial_beach", "ib_buoy", f)
            mod = np.bincount(np.floor(heads + 1e-9).astype(int) % 360, k2 * math.radians(HEADING_STEP), 360)
            for name, lo, hi in sectors:
                c0 = int(max(lo, min(a[3] for a in AXES["imperial_beach"])))
                sums[name][0] += float(mod[c0:int(hi)].sum())
                sums[name][1] += float(rays[c0:int(hi)].sum())
        out[(blo, bhi)] = sums
    return out


def _q(v) -> tuple[float, float, float, int]:
    v = [x for x in v if x is not None and x == x]
    if not v:
        return (float("nan"),) * 3 + (0,)
    return float(np.median(v)), float(np.percentile(v, 10)), float(np.percentile(v, 90)), len(v)


def ib_summary(res: dict) -> dict:
    rows = res["rows"]
    out = {"sectors": {}, "sizes": {}}
    for name, lo, hi in IB_SECTORS + (("all", 0.0, 360.0), ("from 205° (model-covered)", 205.0, 360.0)):
        sel = [r for r in rows if lo <= r["from"] < hi]
        out["sectors"][name] = {"n": len(sel),
                                "obs": _q([r["hs_obs"] for r in sel]),
                                "shipped": _q([r["hs_shipped"] / r["hs_obs"] for r in sel]),
                                "model": _q([r["hs_model"] / r["hs_obs"] for r in sel]),
                                "model_shipped": _q([r["hs_model"] / r["hs_shipped"] for r in sel]),
                                "swap": _q([r["swap_model"] / r["swap_rays"] for r in sel if r["swap_rays"] > 0])}
    for lo, hi in ((0.0, 0.75), (0.75, 1.0), (1.0, 1.5), (1.5, 2.0), (2.0, 9.9)):
        sel = [r for r in rows if lo <= r["hs_obs"] < hi]
        big = [r for r in sel if 270.0 <= r["from"] < 295.0]
        out["sizes"][(lo, hi)] = {"n": len(sel), "n_wwnw": len(big),
                                  "shipped": _q([r["hs_shipped"] / r["hs_obs"] for r in sel]),
                                  "model": _q([r["hs_model"] / r["hs_obs"] for r in sel]),
                                  "shipped_wwnw": _q([r["hs_shipped"] / r["hs_obs"] for r in big]),
                                  "model_wwnw": _q([r["hs_model"] / r["hs_obs"] for r in big]),
                                  "model_shipped_wwnw": _q([r["hs_model"] / r["hs_shipped"] for r in big])}
    big = out["sizes"][(2.0, 9.9)]
    whole = out["sectors"]["all"]
    out["gate"] = {"big_wwnw": big["model_wwnw"][0], "all": whole["model"][0],
                   "baseline": big["model_shipped_wwnw"][0],
                   "passes": bool(abs(big["model_wwnw"][0] - 1) <= GATE_BIG and abs(whole["model"][0] - 1) <= GATE_ALL)}
    return out


# ------------------------------------------------------------------ step 3: Coronado

#: Offshore-heading sectors (FROM) the transfer is compared over, and 24d's
#: period bands (s).
SECTORS = ((200.0, 230.0), (230.0, 250.0), (250.0, 270.0), (270.0, 290.0), (290.0, 305.0), (305.0, 325.0))
BANDS_S = ((16.7, 26.7), (13.0, 16.7), (10.0, 13.0), (8.0, 10.0), (6.7, 8.0), (5.0, 6.7))
#: The falsifier, stated before running (proposal, 2026-11-28): the median
#: headline with the model's transfer over the ray method's, at Center and
#: South. At or above CLEARS (or at or above 1.05: the rays under-deliver)
#: the ray method is not the stage; at or below NAMES, with the shortfall in
#: the wrap (wrap energy model/rays <= WRAP_NAMES, the direct window within
#: ±DIRECT_TOL), Imperial Beach passed with model/chain within GATE_BASE, and
#: the model's own controls moving Center and South by less than CONTROL_TOL,
#: it is named. Anything else is not decided by this test.
CLEARS, NAMES, WRAP_NAMES, DIRECT_TOL, CONTROL_TOL = 0.95, 0.90, 0.85, 0.10, 0.03
#: §60's own hours were the selection up to 21 Nov.
SECTION_60_END = "2026-11-22"


def coronado_jobs() -> list[tuple]:
    return [("coronado", a, f, lo, hi, {}) for f, lo, hi in bins() for a in range(len(AXES["coronado"]))]


def parts(break_id: str) -> tuple[float, list]:
    from .geometry import load
    from .wrapbudget import arcs_for

    spots, blockers = load()
    spot = {s.id: s for s in spots}[break_id]
    return spot.normal, arcs_for(spot, blockers)


def coronado_transfer() -> dict:
    """Per break and bin, before friction: the model's and the rays' transfer
    in 1° offshore cells 200-325°, summed by sector and by the straight-line
    view's part (direct, wrap = west of the window); the model's arrival
    heading at 5 m against the rays'; and, where two axes read the same
    headings, the two axes against each other (the rotation control)."""

    from .nearshore import load_tables
    from .wrapbudget import part_of

    tables = load_tables()
    cells = np.arange(200.5, 325.0, 1.0)
    out = {}
    for b in BREAKS:
        normal, arcs = parts(b)
        part = np.array([part_of(c, normal, arcs) for c in cells])
        per = {}
        for f, lo, hi in bins():
            paths = [CACHE / job_name("coronado", a, f, {}) for a in range(len(AXES["coronado"]))]
            if not all(p.exists() for p in paths):
                continue
            km = model_transfer(paths, b, cells)
            kr = ray_transfer(b, f, cells)
            row = {"model": km, "rays": kr,
                   "sectors": {sct: (sector_sum(km, cells, *sct), sector_sum(kr, cells, *sct)) for sct in SECTORS},
                   "parts": {pt: (float(np.nansum(km[part == pt]) * math.radians(1.0)),
                                  float(np.sum(kr[part == pt]) * math.radians(1.0))) for pt in ("direct", "wrap")}}
            # Rotation: each overlap read by two axes.
            rot = []
            for a in range(len(AXES["coronado"]) - 1):
                lo2, hi2 = AXES["coronado"][a + 1][1], AXES["coronado"][a][2]
                k1 = model_transfer([paths[a]], b, cells, use_only=False)
                k2 = model_transfer([paths[a + 1]], b, cells, use_only=False)
                s1, s2 = sector_sum(k1, cells, lo2, hi2), sector_sum(k2, cells, lo2, hi2)
                rot.append(((lo2, hi2), s1, s2))
            row["rotation"] = rot
            # Arrival heading at 5 m: the model's flux direction at the middle
            # sub-frequency, weighted by |η|², against the rays' near_from.
            num_s = num_c = 0.0
            for path in paths:
                z = load_job(path)
                ulo, uhi = z["meta"]["use"]
                ri = list(z["names"]).index(f"{b}#0")
                e2 = np.abs(z["eta"][len(z["subs"]) // 2, ri, :]) ** 2
                arr = z["arrive"][BREAKS.index(b)]
                sel = (z["froms"] >= ulo) & (z["froms"] < uhi) & np.isfinite(arr) & np.isfinite(e2)
                num_s += float(np.sum(e2[sel] * np.sin(np.radians(arr[sel]))))
                num_c += float(np.sum(e2[sel] * np.cos(np.radians(arr[sel]))))
            near = min(tables[b].by_freq, key=lambda t: abs(t - f))
            rs = rc = 0.0
            for ray in tables[b].by_freq[near]:
                if ray.diff_gain > 0 and any(200.0 <= h % 360 < 325.0 for h, _ in ray.samples()):
                    w = ray.diff_gain * ray.width_rad * sum(wt for h, wt in ray.samples() if 200.0 <= h % 360 < 325.0)
                    rs += w * math.sin(math.radians(ray.near_from))
                    rc += w * math.cos(math.radians(ray.near_from))
            row["arrive"] = (math.degrees(math.atan2(num_s, num_c)) % 360, math.degrees(math.atan2(rs, rc)) % 360)
            per[f] = row
        out[b] = per
    return out


def coronado_run(data_dir: Path = ROOT / "data", skip_flagged: bool = False) -> dict:
    """§60's big-westerly hours through the shipped chain, each with the
    rays' transfer (as shipped) and with the model's swapped in over the bins
    and headings it carries, friction held cell by cell (`swap_energy`); the
    headline broken at each 5 m height with period and heading held, as
    `forecast.reefbound` does. `skip_flagged`: not over the frames whose
    start line failed the deep-water criterion. Each break's row also gives
    the share of its shipped 5 m energy (after friction) in those frames'
    headings."""

    import bisect

    from .frictionshift import MATCH
    from .nearshore import carry, density_grids, load_tables
    from .surfzone import break_on, load_profiles
    from .tidesite import BAY, _read, coast_level, msl_above_mllw
    from .transform import load_spectra
    from .westerlygap import selected
    from .wrapbudget import part_of

    tables, profiles = load_tables(), load_profiles()
    geo = {b: parts(b) for b in BREAKS}
    fine = {}
    for b in BREAKS:
        for f, lo, hi in bins():
            got = model_fine("coronado", b, f, skip_flagged=skip_flagged)
            if got is None:
                raise SystemExit(f"coronado {b} {f} Hz: model jobs missing (run --coronado)")
            fine[(b, f)] = got
    flagged_cells = {f: flagged_mask("coronado", f) for f, _, _ in bins()}
    # Each fine heading's and each 1° cell's part of the straight-line view,
    # per break (the same for every bin), and which cells the model reads.
    labels = {}
    for (b, f), (heads, _) in fine.items():
        normal, arcs = geo[b]
        lab_h = np.array([part_of(h, normal, arcs) for h in heads])
        lab_c = np.array([part_of(c + 0.5, normal, arcs) for c in range(360)])
        cov = np.zeros(360, bool)
        cov[np.unique(np.floor(np.asarray(heads) % 360.0 + 1e-9).astype(int) % 360)] = True
        labels[(b, f)] = (lab_h, lab_c, cov)
    msl = msl_above_mllw(data_dir)
    obs = _read(data_dir / "tide" / f"{BAY}_observed.csv")
    times = [t for t, _ in obs]

    def tide_at(when):
        i = bisect.bisect_left(times, when)
        near = [j for j in (i - 1, i) if 0 <= j < len(times) and abs(times[j] - when) <= MATCH]
        return obs[min(near, key=lambda j: abs(times[j] - when))][1] if near else None

    def broken(b, near, hs_start, tide):
        normal = geo[b][0]
        angle = (((near.near_from_deg - normal + 180.0) % 360.0) - 180.0
                 if near.near_from_deg == near.near_from_deg else 0.0)
        got = break_on(profiles[b], hs_start_m=hs_start, period_s=near.peak_period_s,
                       start_depth_m=tables[b].start_depth_m, angle_deg=angle, tide_m=tide)
        return got.hs_m if got else None

    rows, worst_sum = [], 0.0
    for sp, hs, frm in selected(load_spectra(data_dir / "spectra" / "46232")):
        level = tide_at(sp.time)
        if level is None:
            continue
        tide = coast_level(level, msl)
        sp = sp.with_spread("mem")
        grids = density_grids(sp)
        widths = [sp.bin_width(i) for i in range(len(sp.frequencies))]
        row = {"time": sp.time, "buoy": hs, "from": frm, "tide": tide}
        for b in BREAKS:
            near = carry(sp, tables[b], grids, tide_m=tide)
            if not (near.hs_ref > 0 and near.peak_period_s == near.peak_period_s):
                continue
            normal, arcs = geo[b]
            cells = ray_cells(tables[b], sp, grids, near.ray_friction)
            e_ship = sum(a.sum() * widths[i] for i, (_, a) in cells.items())
            worst_sum = max(worst_sum, abs(4.0 * math.sqrt(e_ship) / near.hs_ref - 1.0))
            e_ms = e_flag = 0.0
            pm = {"direct": 0.0, "wrap": 0.0}
            pr = {"direct": 0.0, "wrap": 0.0}
            for i, (bef, aft) in cells.items():
                f = sp.frequencies[i]
                key = next((c for (bb, c) in fine if bb == b and abs(c - f) < 1e-6), None)
                if key is None:
                    e_ms += aft.sum() * widths[i]
                    continue
                e_flag += float(aft[flagged_cells[key]].sum()) * widths[i]
                e, _, _ = swap_energy(i, f, sp, grids[i], (bef, aft), fine[(b, key)])
                e_ms += e * widths[i]
                # Before friction, by part, over the cells the model reads.
                heads, k2 = fine[(b, key)]
                lab_h, lab_c, cov = labels[(b, key)]
                ok = np.isfinite(k2)
                eh = np.where(ok, k2, 0.0) * _density(grids[i], heads) * math.radians(HEADING_STEP) * widths[i]
                for pt in pm:
                    pm[pt] += float(eh[lab_h == pt].sum())
                    pr[pt] += float(bef[cov & (lab_c == pt)].sum() * widths[i])
            head = broken(b, near, near.hs_ref, tide)
            hs5 = 4.0 * math.sqrt(e_ms)
            hb = broken(b, near, hs5, tide)
            row[b] = {"hs5": near.hs_ref, "head": head, "hs5_model": hs5, "head_model": hb,
                      "hs5_ratio": hs5 / near.hs_ref, "head_ratio": hb / head if hb and head else None,
                      "wrap_ratio": pm["wrap"] / pr["wrap"] if pr["wrap"] > 0 else None,
                      "direct_ratio": pm["direct"] / pr["direct"] if pr["direct"] > 0 else None,
                      "wrap_share_rays": pr["wrap"] / (pr["wrap"] + pr["direct"]) if pr["wrap"] + pr["direct"] > 0 else None,
                      "flagged_share": e_flag / e_ship if e_ship > 0 else None}
        rows.append(row)
    return {"rows": rows, "worst_sum": worst_sum}


def flagged_mask(site: str, f: float) -> np.ndarray:
    """The 1° offshore cells (by centre) used from frames whose start line
    failed the deep-water criterion, at one bin."""

    mask = np.zeros(360, bool)
    for a, ax in enumerate(AXES[site]):
        path = CACHE / job_name(site, a, f, {})
        if path.exists() and load_job(path)["meta"]["flags"]:
            c = np.arange(360) + 0.5
            mask |= (c >= ax[3]) & (c < ax[4])
    return mask


def controls_worst() -> tuple[float, float]:
    """Step 1's real-seabed controls: the largest change any of them made to
    Center's or South's transfer over the full sector, and over any
    sub-sector."""

    full = sub = 0.0
    n = 0
    for row in control_summary().values():
        for b in ("coronado_center", "coronado_south"):
            for v in row.get(b, {}).get("variants", {}).values():
                full = max(full, abs(v[CONTROL_SECTORS[-1]] - 1.0))
                sub = max(sub, max(abs(v[x] - 1.0) for x in CONTROL_SECTORS))
                n += 1
    # No control read is no evidence: NaN fails every condition on it.
    return (full, sub) if n else (float("nan"), float("nan"))


def coronado_verdict(run: dict) -> dict:
    """The falsifier stated before running (see CLEARS), applied to one carry."""

    med = {}
    for b in ("coronado_center", "coronado_south"):
        vals = [r[b] for r in run["rows"] if b in r]
        med[b] = {k: _q([v[f"{k}_ratio"] for v in vals])[0] for k in ("head", "wrap", "direct")}
    c, so = med["coronado_center"], med["coronado_south"]
    ib = json.loads(IB_RESULT.read_text())["summary"]["gate"] if IB_RESULT.exists() else None
    worst_full, worst_sub = controls_worst()
    cond = {"Imperial Beach passed": bool(ib and ib["passes"]),
            f"model over chain there within ±{GATE_BASE}": bool(ib and abs(ib["baseline"] - 1.0) <= GATE_BASE),
            f"controls under {CONTROL_TOL}": worst_full < CONTROL_TOL,
            f"wrap energy <= {WRAP_NAMES} at both": c["wrap"] <= WRAP_NAMES and so["wrap"] <= WRAP_NAMES,
            f"direct window within ±{DIRECT_TOL}": abs(c["direct"] - 1.0) <= DIRECT_TOL and abs(so["direct"] - 1.0) <= DIRECT_TOL}
    if not cond["Imperial Beach passed"]:
        verdict = "not decided (Imperial Beach failed its gate)"
    elif c["head"] >= CLEARS and so["head"] >= CLEARS:
        verdict = "clears" + (" (the rays under-deliver)" if c["head"] >= 1.05 and so["head"] >= 1.05 else "")
    elif c["head"] <= NAMES and so["head"] <= NAMES and all(cond.values()):
        verdict = "names"
    else:
        verdict = "not decided"
    return {"verdict": verdict, "medians": med, "conditions": cond, "controls": (worst_full, worst_sub)}


# ------------------------------------------------------------------ the chain's transfer per heading

def ray_transfer(break_id: str, f: float, cells: np.ndarray, table=None) -> np.ndarray:
    """The chain's own transfer at frequency f per offshore heading cell
    (1° wide, centred on `cells`), before friction: Σ diff_gain·near_width
    (radians) over the rows whose offshore heading (a fill across its fan)
    falls in the cell, per radian of offshore heading. `table`: another
    `nearshore.Table` than the committed one (the sub-frequency control)."""

    from .nearshore import load_tables

    table = table or load_tables()[break_id]
    near = min(table.by_freq, key=lambda t: abs(t - f))
    out = np.zeros(cells.size)
    edges = cells - 0.5
    for ray in table.by_freq[near]:
        if ray.diff_gain <= 0:
            continue
        for h, w in ray.samples():
            j = int(math.floor(((h - edges[0]) % 360.0)))
            if 0 <= j < cells.size:
                out[j] += ray.diff_gain * ray.width_rad * w
    return out / math.radians(1.0)


def model_transfer(paths: list[Path], name: str, cells: np.ndarray, use_only: bool = True,
                   member: int = 0) -> np.ndarray:
    """The model's transfer per 1° cell from a set of jobs (one bin): |η|²
    averaged over sub-frequencies and the cell's headings, each heading from
    the axis its sector is USED for (or every axis that read it, averaged,
    with use_only=False)."""

    acc = np.zeros(cells.size)
    cnt = np.zeros(cells.size)
    for path in paths:
        z = load_job(path)
        lo, hi = z["meta"]["use"] if use_only else z["meta"]["read"]
        names = list(z["names"])
        ri = names.index(f"{name}#{member}")
        e2 = np.nanmean(np.abs(z["eta"][:, ri, :]) ** 2, axis=0)
        for h, v in zip(z["froms"], e2):
            if not (lo - 1e-9 <= h < hi - 1e-9) or not np.isfinite(v):
                continue
            j = int(math.floor(h - (cells[0] - 0.5) + 1e-9))
            if 0 <= j < cells.size:
                acc[j] += v
                cnt[j] += 1
    with np.errstate(invalid="ignore"):
        return np.where(cnt > 0, acc / np.maximum(cnt, 1), np.nan)


# ------------------------------------------------------------------ the report

def _f(v, n: int = 3) -> str:
    return "—" if v is None or v != v else f"{v:.{n}f}"


def _qs(q, n: int = 2) -> str:
    if q[3] == 0 or q[0] != q[0]:
        return "—"
    return f"{q[0]:.{n}f} [{q[1]:.{n}f}, {q[2]:.{n}f}]"


#: Measured once, on 2026-12-26 (BRIEFING §66; scripts in the notes
#: repository), after the runs this report prints; not recomputed by it.
READING_NOISE = [
    "### The noise in one reading", "",
    "Found on 2026-12-26, after the runs in this report. The quarter powers that read a start point were solved from "
    "their series, too ill-conditioned at 16 terms for double precision, so they, and with them a frame's energy, "
    "depended on the processor. They are now the exact Gauss-Jacobi form, the same on all six processor types tried "
    "(OpenBLAS's kernels, forced on one machine). Waves that travel were not affected (to about 1e-3); only components too short to travel, which the model should lose "
    "at once and does not quite. **Every number in this report was computed with the earlier coefficients.**", "",
    "What that is worth: four frames (the 45° and 65° axes at 0.06 Hz, the 65° and 85° at 0.05 Hz, the middle "
    "sub-frequency) read several ways in one march, against a reading that keeps only the travelling waves (by "
    "eigen-decomposition). Center's and South's energy over the headings each frame carries, with the earlier "
    "coefficients of two processors, off that reading by:", "",
    "| axis | one frame at one sub-frequency, rms |", "|---|---|",
    "| 45° | 0.2% |", "| 65° | 2.1% |", "| 85° | 3.5% |", "",
    "- **No bias is seen**: 0.997 and 1.002 of that reading (the two processors) and 0.993 (the exact form), each "
    "with a standard error of about 1% in energy, 0.5% in height. A smaller bias than that would not show on four "
    "frames.",
    "- **In the headline's median the noise leaves 0.1-0.2%**, carried through the big-westerly hours' own energy "
    "shares. The exact form reads as noisily, so a re-run would be repeatable, not sharper.",
    "- **The verdict does not turn on it.** South's as-run 0.943 is close enough to the 0.95 line for a bias that "
    "small to matter, but its second reading, 0.918, is 3 points under that line and the two must agree; and "
    "Center's 0.95 is as far from being named.",
    "- **The known answers were re-run with the exact form and still hold.** The breakwater and the flux kept are "
    "the same at every digit printed above; the planar beach's worst energy is 0.54% (0.44% above) and its worst "
    "direction 0.22° (0.26°), against lines of 1.5% and 1°.",
    "- Imperial Beach's frames were not re-read. Its gate has room: 1.018 against a line at 1.06, 0.996 against ±0.03.",
    "- North is off by 2-50% on the same frames, one more reason it is in no verdict.", ""]


def report_controls(known: dict, ctrl: dict) -> list[str]:
    from . import parabolic as pb

    L = ["## Step 1: the model's own controls", ""]
    L += ["### Known answers", "",
          f"- **Exactness.** The adjoint against the forward march, worst relative difference over three headings "
          f"and three readouts behind a headland: {known['adjoint']:.1e}. Energy flux kept over 2,000 steps at 45° "
          f"to the axis: {known['flux']['unrotated']:.1e} unrotated, {known['flux']['rotated']:.1e} with the "
          f"{pb.ROTATION_DEG:g}° rotation that damps evanescent waves.", ""]
    L += ["**Sommerfeld's semi-infinite breakwater**, flat deep bottom, 10 s, points 5-16 wavelengths behind the "
          "tip from 30° into the lit side to 60° into the shadow. The pass line stated before running: median "
          "|ΔKd²| <= 0.01, and <= 3% wherever Kd² > 0.1, against Sommerfeld's black edge (the absorbing headland "
          "the model and the rays both assume). Beside it, the exact one-way field of an absorbing aperture "
          "(Rayleigh-Sommerfeld), which is what a one-way model with a cut screen solves exactly: the model "
          "against it is the solver's own error, it against Sommerfeld the absorbing screen's physics.", "",
          "| incidence to the axis | screen | model vs Sommerfeld: median, worst, worst relative (Kd² > 0.1) | "
          "worst relative at 5 / 8 / 12 / 16 λ | model vs one-way exact: median, worst | one-way vs Sommerfeld: median, worst | "
          "chain's edge factor vs Sommerfeld: median, worst | line met? |",
          "|---|---|---|---|---|---|---|---|"]
    for key, sm in known["sommerfeld"].items():
        g0, screen = key.split("_")
        byr = " / ".join(f"{sm['by_radius'][r]['rel_max']:.3f}" for r in sorted(sm["by_radius"], key=float))
        L.append(f"| {g0}° | {screen} | {sm['median']:.4f}, {sm['max']:.3f}, {sm['rel_max']:.3f} | {byr} | "
                 f"{sm['one_way_median']:.4f}, {sm['one_way_max']:.3f} | {sm['screen_median']:.4f}, {sm['screen_max']:.3f} | "
                 f"{sm['chain_median']:.4f}, {sm['chain_max']:.3f} | {'yes' if sm['passes'] else 'no'} |")
    L.append("")
    pl = known["planar"]
    worst_e = max(pl, key=lambda r: abs(r["ratio"] - 1))
    worst_d = max(pl, key=lambda r: abs(r["dir_err"]))
    rays = known["planar_rays"]
    worst_r = max(rays, key=lambda r: abs(r["ratio"] - 1))
    L += [f"**Planar beach** (the chain's own test seabed, slope 0.03): {len(pl)} cases, 8 / 12 / 16 s, offshore "
          "headings to ±60° of the normal, read at 10 m and 5 m, the march axis along the normal and turned ±30°. "
          "Pass line stated before running: within 1.5% of Ks²·Kr² and 1° of Snell. "
          f"Worst energy {worst_e['ratio']:.4f} ({worst_e['period']:g} s, axis {worst_e['turn']:+g}°, {worst_e['depth']:g} m, "
          f"{worst_e['theta0']:+g}°); worst direction {worst_d['dir_err']:+.2f}° ({worst_d['period']:g} s, axis "
          f"{worst_d['turn']:+g}°, {worst_d['depth']:g} m, {worst_d['theta0']:+g}°): "
          f"{'met' if abs(worst_e['ratio'] - 1) <= 0.015 and abs(worst_d['dir_err']) <= 1.0 else 'NOT met'}. "
          f"The chain's own rays on the same beach (`raytrace.trace`, a 2° beam per heading): worst "
          f"{worst_r['ratio']:.4f} of Ks²·Kr² over {len(rays)} cases.", ""]
    # What step 1 says, from the numbers above and below.
    som = known["sommerfeld"]
    cut = [v for k, v in som.items() if k.endswith("_cut")]
    worst_ctrl = 0.0
    worst_sub = 0.0
    for f, row in ctrl.items():
        for brk in ("coronado_center", "coronado_south"):
            for label, v in row[brk]["variants"].items():
                worst_ctrl = max(worst_ctrl, abs(v[(255.0, 290.0)] - 1.0))
                worst_sub = max(worst_sub, max(abs(v[s_] - 1.0) for s_ in CONTROL_SECTORS))
    edge = {f: row["meta"]["edge_share"] for f, row in ctrl.items()}
    marg = {f: max(abs(row[brk]["variants"].get("margins 6 Fresnel widths", {}).get((255.0, 290.0), 1.0) - 1.0)
                   for brk in ("coronado_center", "coronado_south")) for f, row in ctrl.items()}
    L += ["### What step 1 says", "",
          f"- **The planar beach meets its line** (worst {abs(worst_e['ratio'] - 1) * 100:.2f}% and "
          f"{abs(worst_d['dir_err']):.2f}°), as the chain's own rays do on it.",
          f"- **Sommerfeld meets the median line and not the strict one**: median |ΔKd²| "
          f"{min(v['median'] for v in cut):.4f}-{max(v['median'] for v in cut):.4f} (line 0.01), worst relative "
          f"{min(v['rel_max'] for v in cut) * 100:.1f}-{max(v['rel_max'] for v in cut) * 100:.1f}% (line 3%), the worst "
          "points within 5-12 wavelengths of the tip and in the lit-side ripple 45-75° off the axis. Against the exact "
          f"one-way answer for an absorbing screen the model's median error is {min(v['one_way_median'] for v in cut):.4f}-"
          f"{max(v['one_way_median'] for v in cut):.4f}; that answer differs from Sommerfeld's black edge by up to "
          f"{max(v['screen_max'] for v in cut):.2f} in Kd². Most of the miss is the absorbing screen, which the rays assume "
          "too, not the solver. A damped knife edge (three cells of land) sits one or two cells into the water "
          f"(median {min(v['median'] for k, v in som.items() if k.endswith('_damped')):.4f}-"
          f"{max(v['median'] for k, v in som.items() if k.endswith('_damped')):.4f}); the real headland is km wide and "
          "the absorber control moves it below.",
          f"- **On the real seabed every control moves Center's and South's 255-290° transfer by at most "
          f"{worst_ctrl * 100:.1f}%** at both periods (sub-sectors up to {worst_sub * 100:.1f}%): grid, absorber depth, "
          "sub-frequencies, the λ/2 disc, the curvature term, the march axis ±20° and wider margins.",
          "- **The stated check that under 0.1% of the receivers' sensitivity sits in the start line's taper and sides "
          "failed**: " + ", ".join(f"{e * 100:.1f}% at {1 / f:.1f} s" for f, e in edge.items()) + ". Margins half as "
          "wide again cut it and moved the readouts by " + ", ".join(f"{m * 100:.2f}%" for m in marg.values())
          + ": the share belongs to headings outside the sector read, not to the readouts.",
          "- **For scale only, not a verdict** (two bins, one sector, before friction, no carry, no Imperial Beach): "
          "the base runs against the chain's rays are in the first rows below.", ""]
    L += ["### On the real seabed", "",
          "Center and South, offshore headings 255-290° (the core of the big-westerly wrap), the middle axis (65°). "
          "Each control's sector transfer (∫K²dθ0) over the base run's; the base run against the chain's own rays "
          "for scale.", ""]
    for f, row in ctrl.items():
        m = row["meta"]
        L.append(f"**{f:g} Hz ({1 / f:.1f} s)**: grid {m['dx']:g} m, start line {m['l_up'] / 1000:.0f} km upwave "
                 f"in water >= {m['start_min_depth']:.0f} m (needed {DEEP_FRAC * 9.81 / (2 * math.pi * f * f):.0f}), "
                 f"{m['nx']} × {m['ny']} cells; share of the receivers' sensitivity in the taper and sides "
                 f"{m['edge_share']:.1e}, over a start line shallower than needed {m['shallow_share']:.1e}.")
        L.append("")
        L.append("| control | Center 255-270 / 270-290 / 255-290 | South 255-270 / 270-290 / 255-290 |")
        L.append("|---|---|---|")
        c, so = row["coronado_center"], row["coronado_south"]
        L.append("| base, model over rays (the table, bin centre) | " + " / ".join(_f(c["base"][s_] / c["rays"][s_]) for s_ in CONTROL_SECTORS)
                 + " | " + " / ".join(_f(so["base"][s_] / so["rays"][s_]) for s_ in CONTROL_SECTORS) + " |")
        L.append("| rays at the model's sub-frequencies over the table | " + " / ".join(_f(c["rays_sub"][s_] / c["rays"][s_]) for s_ in CONTROL_SECTORS)
                 + " | " + " / ".join(_f(so["rays_sub"][s_] / so["rays"][s_]) for s_ in CONTROL_SECTORS) + " |")
        for label in c["variants"]:
            L.append(f"| {label} | " + " / ".join(_f(c["variants"][label][s_]) for s_ in CONTROL_SECTORS)
                     + " | " + " / ".join(_f(so["variants"].get(label, {}).get(s_)) for s_ in CONTROL_SECTORS) + " |")
        L.append("")
    return L


def report_ib(res: dict, summ: dict) -> list[str]:
    g = summ["gate"]
    L = ["## Step 2: Imperial Beach against CDIP 155 (2024)", "",
         f"The verification series of handoff 24d: CDIP 155 (Imperial Beach Nearshore), primary QC flag 1, the "
         f"{len(res['rows'])} hours `forecast.nearshoretest` scores, 46232's input (CDIP 191, MEM). The shipped chain "
         "at the buoy as 24d ran it (Madsen at the buoy's own start, MSL); the model's transfer swapped in over "
         f"{FREQ_RANGE[0]:g}-{FREQ_RANGE[1]:g} Hz and offshore headings "
         f"{min(a[3] for a in AXES['imperial_beach']):g}-{max(a[4] for a in AXES['imperial_beach']):g}°, friction "
         "held: each 1° cell takes the shipped chain's own survival at that hour (`swap_energy`). Headings "
         "150-175° keep the chain's own transfer (no straight start line south of the buoy is deep: Baja and the "
         "islands), so the S row and 'all' carry some of the rays; the last row is the hours the model covers.", "",
         f"**Gate, stated before running**: on W-WNW hours with observed Hs >= 2 m the model-fed chain within "
         f"{GATE_BIG:.2f} of observed (the shipped chain: 1.03), over all hours within {GATE_ALL:.2f} (shipped 1.06). "
         f"**Result: {g['big_wwnw']:.3f} and {g['all']:.3f}: {'PASSED' if g['passes'] else 'FAILED'}.** "
         f"Model over the shipped chain on those big W-WNW hours (the open-shelf baseline step 3's naming needs "
         f"within ±{GATE_BASE:.2f}): {g['baseline']:.3f}.", ""]
    big = summ["sizes"][(2.0, 9.9)]
    same = (len(res["rows"]) == NT_24D["n"] and big["n_wwnw"] == NT_24D["n_big_wwnw"]
            and round(big["shipped_wwnw"][0], 2) == NT_24D["big_wwnw"]
            and round(summ["sectors"]["all"]["shipped"][0], 2) == NT_24D["all"])
    L += [f"**The shipped column is 24d re-run**, and {'reproduces it' if same else 'does NOT reproduce it'}: "
          f"{len(res['rows'])} hours (24d: {NT_24D['n']}), "
          f"W-WNW >= 2 m {big['n_wwnw']} hours at {big['shipped_wwnw'][0]:.2f} (24d: {NT_24D['n_big_wwnw']} at "
          f"{NT_24D['big_wwnw']:.2f}), all hours {summ['sectors']['all']['shipped'][0]:.2f} ({NT_24D['all']:.2f}).", ""]
    flagged = []
    for a, ax in enumerate(AXES["imperial_beach"]):
        for f, _, _ in bins():
            path = CACHE / job_name("imperial_beach", a, f, {})
            if path.exists():
                m = load_job(path)["meta"]
                if m["flags"]:
                    flagged.append(f"{ax[3]:g}-{ax[4]:g}° at {f:.3f} Hz ({m['start_min_depth']:.0f} m; "
                                   f"{100 * m['shallow_share']:.0f}% of |g|² over it)")
    fr = summ.get("flagged_on_rays")
    if flagged:
        L += [f"**Frames whose start line failed the deep-water criterion** ({DEEP_FRAC} L0; the shallowest point "
              "on the line, negative on land, and the share of the adjoint's |g|² over water shallower than the "
              "criterion, all headings): " + "; ".join(flagged) + "."
              + (f" With those frames' headings handed back to the rays the gate reads {fr['big_wwnw']:.3f} and "
                 f"{fr['all']:.3f}, model over shipped on big W-WNW {fr['baseline']:.3f}." if fr else ""), ""]
    L += [
         "| 46232 from | n | observed Hs | shipped / observed | **model / observed** | model / shipped | "
         "swapped part, model / rays (before friction) |",
         "|---|---:|---|---|---|---|---|"]
    for name, row in summ["sectors"].items():
        L.append(f"| {name} | {row['n']} | {_qs(row['obs'])} | {_qs(row['shipped'])} | **{_qs(row['model'])}** | "
                 f"{_qs(row['model_shipped'])} | {_qs(row['swap'])} |")
    L += ["", "By observed Hs (all directions; W-WNW in brackets):", "",
          "| observed Hs | n (W-WNW) | shipped / observed (W-WNW) | model / observed (W-WNW) | model / shipped, W-WNW |",
          "|---|---|---|---|---|"]
    for key, row in summ["sizes"].items():
        lo, hi = key
        label = f">= {lo:g} m" if hi >= 9.9 else f"{lo:g}-{hi:g} m"
        L.append(f"| {label} | {row['n']} ({row['n_wwnw']}) | {_qs(row['shipped'])} ({_f(row['shipped_wwnw'][0], 2)}) | "
                 f"{_qs(row['model'])} ({_f(row['model_wwnw'][0], 2)}) | {_qs(row['model_shipped_wwnw'])} |")
    L.append("")
    sec = summ["sectors"]
    south = [n for n in ("S", "SSW-SW") if n in sec]
    L += ["### What step 2 says", "",
          f"- **The gate passed**: on Imperial Beach's open shelf the model-fed chain scores against CDIP 155 as well "
          f"as the shipped chain, a little closer: {g['big_wwnw']:.2f} against {big['shipped_wwnw'][0]:.2f} on the "
          f"big W-WNW hours, {g['all']:.2f} against {sec['all']['shipped'][0]:.2f} on all of them, with the "
          "same scatter.",
          f"- **On W-WNW the two methods agree there**: the model over the shipped chain on the big hours has a "
          f"median of {g['baseline']:.3f} (10th-90th {big['model_shipped_wwnw'][1]:.2f}-"
          f"{big['model_shipped_wwnw'][2]:.2f}), inside the ±{GATE_BASE:.2f} step 3 needs to name the ray method, "
          "so an open-shelf difference between the methods cannot stand in for a wrap effect.",
          f"- **Where they differ is the Coronado Islands' shadow** ({island_span('imperial_beach')} from the "
          "buoy, on the chain's own outlines): long-period S and "
          "SSW-SW, where the model's transfer is well under the rays' (table below), and there the model-fed chain "
          "is the closer of the two to the buoy: " + ", ".join(
              f"{n} {sec[n]['model'][0]:.2f} against {sec[n]['shipped'][0]:.2f}" for n in south) + ". That is "
          "measured against an observation, at Imperial Beach; it says nothing yet about Point Loma's wrap.",
          (f"- **The flagged frames do not decide it**: handed back to the rays they move the gate to "
           f"{fr['big_wwnw']:.3f} and {fr['all']:.3f} (each hour's model Hs by a median "
           f"{100 * summ['flagged_shift'][0]:.2f}%, at most {100 * summ['flagged_shift'][1]:.1f}%)."
           if fr and "flagged_shift" in summ else ""), ""]
    tr = summ.get("transfer")
    if tr:
        names = list(next(iter(tr.values())).keys())
        L += ["The transfer itself, before friction (descriptive, not part of the gate): the model's over the "
              "shipped rays' at the buoy, per period band and offshore sector (the S column from 175°), each "
              "summed over the band's bins with equal weight:", "",
              "| period | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
        for (blo, bhi), sums in tr.items():
            L.append(f"| {blo:g}-{bhi:g} s | " + " | ".join(
                _f(m / r, 2) if r > 0 else "-" for m, r in (sums[n] for n in names)) + " |")
        L.append("")
    return L


def says_coronado(tr: dict, run: dict, v1: dict, v2: dict | None, final: str) -> list[str]:
    """'What step 3 says', every number computed."""

    rows = run["rows"]
    cs = ("coronado_center", "coronado_south")
    m1 = v1["medians"]
    sizes = {b: [_q([r[b]["head_ratio"] for r in rows if b in r and lo <= r["buoy"] < hi])[0]
                 for lo, hi in ((2.0, 2.5), (2.5, 3.0), (3.0, 99.0))] for b in cs}
    share = {b: _q([r[b].get("flagged_share") for r in rows if b in r])[0] for b in cs}
    dev = max(abs(((row["arrive"][0] - row["arrive"][1] + 180.0) % 360.0) - 180.0)
              for b in cs for row in tr.get(b, {}).values())
    metas = [load_job(CACHE / job_name("coronado", a, f, {}))["meta"]
             for a in range(len(AXES["coronado"])) for f, _, _ in bins()]
    flagged = [m for m in metas if m["flags"]]
    rot = [s2 / s1 for b in cs for row in tr.get(b, {}).values() for _, s1, s2 in row["rotation"] if s1 > 0 and s2 > 0]
    L = ["### What step 3 says", "",
         f"- **{final[0].upper() + final[1:]}.** As run the median headline, model over rays, is "
         f"{m1['coronado_center']['head']:.3f} at Center and {m1['coronado_south']['head']:.3f} at South, against "
         f"the clearing line {CLEARS:.2f} and the naming line {NAMES:.2f}"
         + (f"; with the flagged frames on the rays {v2['medians']['coronado_center']['head']:.3f} and "
            f"{v2['medians']['coronado_south']['head']:.3f}." if v2 else "."),
         f"- **The model moves the wrap's energy more than it removes it**: wrap energy before friction "
         f"{m1['coronado_center']['wrap']:.2f} of the rays' at Center and {m1['coronado_south']['wrap']:.2f} at "
         f"South, the direct window {m1['coronado_center']['direct']:.2f} and {m1['coronado_south']['direct']:.2f}; "
         "the headline moves far less than the wrap.",
         f"- **Flat with size**: Center {min(sizes[cs[0]]):.2f}-{max(sizes[cs[0]]):.2f}, South "
         f"{min(sizes[cs[1]]):.2f}-{max(sizes[cs[1]]):.2f} across 46232 at 2-2.5, 2.5-3 and >= 3 m.",
         f"- **Where it arrives agrees**: the arrival direction at 5 m within {dev:.0f}° of the rays' at every "
         f"bin; where two frames read the same headings they agree (median {np.median(rot):.3f}, 10th-90th "
         f"{np.percentile(rot, 10):.3f}-{np.percentile(rot, 90):.3f})."]
    if flagged and v2:
        L.append(
            f"- **The flagged frames** ({len(flagged)} of {len(metas)}; start lines that fail the deep-water "
            f"criterion) carry {100 * share[cs[0]]:.0f}% and {100 * share[cs[1]]:.0f}% of Center's and South's "
            "shipped 5 m energy (median). In their headings the model gives more than the rays: handed back to the "
            f"rays, the wrap energy falls to {v2['medians']['coronado_center']['wrap']:.2f} / "
            f"{v2['medians']['coronado_south']['wrap']:.2f}. They are the least controlled part of the run: up to "
            f"{100 * max(m['edge_share'] for m in flagged):.0f}% of the receivers' sensitivity sits in their "
            f"start lines' taper and sides and up to {100 * max(m['shallow_share'] for m in flagged):.0f}% over "
            "water shallower than the criterion, and step 1's controls read the 65° frame only.")
    L.append("")
    return L


def report_coronado(tr: dict, run: dict, run_flagged: dict | None = None) -> list[str]:
    import datetime as dt

    L = ["## Step 3: Center and South", ""]
    L += ["### The transfer per period band and offshore sector, before friction", "",
          "∫K²dθ0 over each sector, summed over the band's bins, model over the chain's rays. A uniform unit "
          "offshore density over the sector: the share of it each method delivers to the start point.", ""]
    for b in ("coronado_center", "coronado_south", "coronado_north"):
        per = tr.get(b, {})
        if not per:
            continue
        L.append(f"**{b}**")
        L.append("")
        L.append("| band | " + " | ".join(f"{lo:.0f}-{hi:.0f}°" for lo, hi in SECTORS) + " | direct | wrap | arrival at 5 m: model / rays |")
        L.append("|---|" + "---|" * (len(SECTORS) + 3))
        for t_lo, t_hi in BANDS_S:
            fs = [f for f in per if t_lo <= 1.0 / f < t_hi + 1e-9]
            if not fs:
                continue
            cells = []
            for sct in SECTORS:
                m = sum(per[f]["sectors"][sct][0] for f in fs)
                r = sum(per[f]["sectors"][sct][1] for f in fs)
                cells.append(_f(m / r, 2) if r > 0 else "—")
            dm = sum(per[f]["parts"]["direct"][0] for f in fs)
            dr = sum(per[f]["parts"]["direct"][1] for f in fs)
            wm = sum(per[f]["parts"]["wrap"][0] for f in fs)
            wr = sum(per[f]["parts"]["wrap"][1] for f in fs)
            arr = [per[f]["arrive"] for f in fs]
            am = math.degrees(math.atan2(sum(math.sin(math.radians(a[0])) for a in arr), sum(math.cos(math.radians(a[0])) for a in arr))) % 360
            ar = math.degrees(math.atan2(sum(math.sin(math.radians(a[1])) for a in arr), sum(math.cos(math.radians(a[1])) for a in arr))) % 360
            L.append(f"| {t_lo:g}-{t_hi:g} s | " + " | ".join(cells) + f" | {_f(dm / dr, 2) if dr > 0 else '—'} | "
                     f"{_f(wm / wr, 2) if wr > 0 else '—'} | {am:.0f}° / {ar:.0f}° |")
        L.append("")
    # Rotation control at every bin.
    rot = []
    for b in ("coronado_center", "coronado_south"):
        for f, row in tr.get(b, {}).items():
            for (lo, hi), s1, s2 in row["rotation"]:
                if s1 > 0 and s2 > 0:
                    rot.append(s2 / s1)
    if rot:
        L += [f"Axis rotation at every bin, Center and South: where two axes 20° apart read the same headings "
              f"(245-260°, 280-295°), the second's transfer over the first's: median {np.median(rot):.3f}, "
              f"10th-90th {np.percentile(rot, 10):.3f}-{np.percentile(rot, 90):.3f} ({len(rot)} pairs).", ""]
    rows = run["rows"]
    first, last = min(r["time"] for r in rows), max(r["time"] for r in rows)
    L += ["### The carry: the big-westerly hours through the shipped chain", "",
          f"{len(rows)} hours (`westerlygap.selected` on the archive, {first:%-d %b} - {last:%-d %b %Y}; §60's own were the "
          f"{sum(1 for r in rows if str(r['time']) < SECTION_60_END)} to 21 Nov). Each hour as shipped (Madsen at the measured tide, surf zone from `SURF_START_M`, no chop); "
          "with the model the 5 m energy is rebuilt from its transfer over the bins and headings it carries, "
          "friction held cell by cell, and broken at the new 5 m height with period and heading held. Control: the "
          f"per-cell sum gives `carry`'s 5 m height to {run['worst_sum']:.1e} (worst).", "",
          "| break | hours | **headline, model / rays** | 5 m height | wrap energy (before friction) | direct window | the rays' wrap share | shipped 5 m energy in flagged frames |",
          "|---|---:|---|---|---|---|---|---|"]
    for b in BREAKS:
        for label, sel in (("all", rows), ("§60's", [r for r in rows if str(r["time"]) < SECTION_60_END])):
            vals = [r[b] for r in sel if b in r]
            q_head = _q([v["head_ratio"] for v in vals])
            L.append(f"| {b} ({label}) | {len(vals)} | **{_qs(q_head)}** | {_qs(_q([v['hs5_ratio'] for v in vals]))} | "
                     f"{_qs(_q([v['wrap_ratio'] for v in vals]))} | {_qs(_q([v['direct_ratio'] for v in vals]))} | "
                     f"{_qs(_q([v['wrap_share_rays'] for v in vals]))} | {_qs(_q([v.get('flagged_share') for v in vals]))} |")
    L.append("")
    L += ["By 46232's Hs (headline, model / rays, median):", "", "| 46232 Hs | n | " + " | ".join(BREAKS) + " |",
          "|---|---:|" + "---|" * len(BREAKS)]
    for lo, hi in ((2.0, 2.5), (2.5, 3.0), (3.0, 99.0)):
        sel = [r for r in rows if lo <= r["buoy"] < hi]
        L.append(f"| {lo:g}-{hi:g} m | {len(sel)} | " + " | ".join(
            _f(_q([r[b]["head_ratio"] for r in sel if b in r])[0], 2) for b in BREAKS) + " |")
    L += ["", "17 Nov, hour by hour (headline m, rays → model):", "", "| hour | 46232 | " + " | ".join(BREAKS) + " |",
          "|---|---|" + "---|" * len(BREAKS)]
    for r in rows:
        t = r["time"]
        if hasattr(t, "date") and t.date() == dt.date(2026, 11, 17):
            L.append(f"| {t:%H}Z | {r['buoy']:.2f} m, {r['from']:.0f}° | " + " | ".join(
                f"{r[b]['head']:.2f} → {r[b]['head_model']:.2f}" if b in r and r[b]["head"] and r[b]["head_model"] else "—"
                for b in BREAKS) + " |")
    L.append("")
    v1 = coronado_verdict(run)
    v2 = coronado_verdict(run_flagged) if run_flagged else None

    def said(v, label):
        c, so = v["medians"]["coronado_center"], v["medians"]["coronado_south"]
        return (f"- **{label}**: headline Center {_f(c['head'])}, South {_f(so['head'])}; wrap energy "
                f"{_f(c['wrap'], 2)} / {_f(so['wrap'], 2)}; direct window {_f(c['direct'], 2)} / "
                f"{_f(so['direct'], 2)}: **{v['verdict']}**.")

    final = v1["verdict"] if v2 is None or v2["verdict"] == v1["verdict"] else "not decided (the flagged frames decide it)"
    L += says_coronado(tr, run, v1, v2, final)
    L += ["### The falsifier, stated before running", "",
          f"Clears the ray method: the median headline ratio >= {CLEARS} at both Center and South (or >= 1.05: the rays "
          f"under-deliver the wrap). Names it: <= {NAMES} at both, with the shortfall in the wrap (wrap energy "
          f"<= {WRAP_NAMES}, the direct window within ±{DIRECT_TOL:.2f}), Imperial Beach passed with model/chain there "
          f"within ±{GATE_BASE}, and the model's own controls moving Center and South by less than {CONTROL_TOL}. "
          "Anything else: not decided by this test.", "",
          "It is read twice: as run, and with the frames whose start line failed the deep-water criterion handed "
          "back to the rays. If the two disagree, the test does not decide (owner's rule, 2026-12-19, before step 3 "
          "ran).", "",
          said(v1, "As run")] + ([said(v2, "Flagged frames on the rays")] if v2 else []) + [
          "",
          "Conditions for naming: " + "; ".join(f"{k}: {'yes' if ok else 'NO'}" for k, ok in v1["conditions"].items())
          + f" (step 1's largest control change over the full sector {100 * v1['controls'][0]:.1f}%, any sub-sector "
          f"{100 * v1['controls'][1]:.1f}%).", "",
          f"**Verdict: {final}.** What it does and does not say is in BRIEFING §66; only the beach log can judge "
          "the headline itself.", ""]
    return L


IB_RESULT = CACHE / "imperial_beach_result.json"
IB_ROWS = CACHE / "imperial_beach_rows.pkl"
IB_ROWS_FLAGGED = CACHE / "imperial_beach_rows_flagged_on_rays.pkl"
CORONADO_RESULT = CACHE / "coronado_result.json"
CORONADO_TRANSFER = CACHE / "coronado_transfer.pkl"
CORONADO_ROWS = CACHE / "coronado_rows.pkl"
CORONADO_ROWS_FLAGGED = CACHE / "coronado_rows_flagged_on_rays.pkl"


def _jsonable(x):
    if isinstance(x, dict):
        return {(k if isinstance(k, str) else repr(k)): _jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    if isinstance(x, np.ndarray):
        return [_jsonable(v) for v in x.tolist()]
    if isinstance(x, (np.floating, float)):
        return None if x != x else float(x)
    if isinstance(x, (np.integer,)):
        return int(x)
    if hasattr(x, "isoformat"):
        return x.isoformat()
    return x


def write_report(path: Path = OUT) -> Path:
    from . import parabolic as pb

    L = ["# The wrap round Point Loma: the ray method against a wave-resolving model", "",
         "Written by `python -m forecast.wrapwave --write` (handoff item 27f). **Report only: nothing here is fitted "
         "or shipped, and it is model against model.** It can clear or name the ray method as the stage of the "
         "wrap's size; only the beach log can say whether the headline is right.", "",
         f"The model: `forecast.parabolic`, Berkhoff's mild-slope equation one way along a march axis, the square "
         f"root by a {pb.N_PADE}-term rotated Padé approximant exact in the local depth, energy-flux variable, run "
         "backward from each start point by its exact adjoint; on the chain's own seabed and islands, read at the "
         "chain's own start points (module docstrings for the full design).", ""]
    if IB_RESULT.exists() and CORONADO_RESULT.exists():
        g = json.loads(IB_RESULT.read_text())["summary"]["gate"]
        res = json.loads(CORONADO_RESULT.read_text())
        v1, v2 = res["verdict"], res.get("verdict_flagged")
        med = lambda v, b, k: v["medians"][b][k]
        final = v1["verdict"] if not v2 or v2["verdict"] == v1["verdict"] else "not decided (the flagged frames decide it)"
        L += [f"**Result.** At Imperial Beach, against CDIP 155, the model-fed chain is {g['big_wwnw']:.3f} of observed on "
              f"big W-WNW hours (shipped 1.03) and {g['all']:.3f} on all (1.06): the gate passed, and model over shipped "
              f"there is {g['baseline']:.3f}. At Center and South the median headline, model over rays, is "
              f"{med(v1, 'coronado_center', 'head'):.3f} and {med(v1, 'coronado_south', 'head'):.3f}"
              + (f" ({med(v2, 'coronado_center', 'head'):.3f} and {med(v2, 'coronado_south', 'head'):.3f} with the "
                 "flagged frames on the rays)" if v2 else "")
              + f"; wrap energy {med(v1, 'coronado_center', 'wrap'):.2f} / {med(v1, 'coronado_south', 'wrap'):.2f}, "
              f"direct window {med(v1, 'coronado_center', 'direct'):.2f} / {med(v1, 'coronado_south', 'direct'):.2f}. "
              f"**The falsifier: {final}.** A noise found in the model's readings afterwards is worth 0.1-0.2% of that "
              "headline (step 1's last section).", ""]
    if KNOWN.exists():
        L += report_controls(known_answers(), control_summary()) + READING_NOISE
    if IB_RESULT.exists():
        L += json.loads(IB_RESULT.read_text()).get("report", [])
    if CORONADO_RESULT.exists():
        L += json.loads(CORONADO_RESULT.read_text()).get("report", [])
    path.write_text("\n".join(L) + "\n", encoding="utf-8")
    return path


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--controls", action="store_true", help="step 1: known answers and the real-seabed controls")
    ap.add_argument("--ib", action="store_true", help="step 2: Imperial Beach against CDIP 155 (2024)")
    ap.add_argument("--coronado", action="store_true", help="step 3: Center and South, transfer and carry")
    ap.add_argument("--write", action="store_true", help="write docs/wrap_wave.md from what has run")
    ap.add_argument("--jobs", type=int, default=None, help="worker processes (default: all cores)")
    ap.add_argument("--reuse", action="store_true", help="--ib, --coronado: re-read the saved transfer and hours instead of carrying them again")
    args = ap.parse_args(argv)
    if not (args.controls or args.ib or args.coronado or args.write):
        ap.print_help()
        return 0
    if args.controls:
        run_jobs(control_jobs(), args.jobs)
        known_answers()
        for line in report_controls(known_answers(), control_summary()):
            print(line)
    if args.ib:
        run_jobs(ib_jobs(), args.jobs)
        # The hours themselves are kept (data/live/, untracked) so a summary
        # can be re-read without carrying the year again (--reuse).
        runs = {}
        for path, skip in ((IB_ROWS, False), (IB_ROWS_FLAGGED, True)):
            if args.reuse and path.exists():
                runs[skip] = pickle.loads(path.read_bytes())
            else:
                runs[skip] = ib_run(skip_flagged=skip)
                path.write_bytes(pickle.dumps(runs[skip]))
        res = runs[False]
        summ = ib_summary(res)
        summ["flagged_on_rays"] = ib_summary(runs[True])["gate"]
        shift = [abs(b["hs_model"] / a["hs_model"] - 1) for a, b in zip(runs[False]["rows"], runs[True]["rows"])]
        summ["flagged_shift"] = (float(np.median(shift)), float(np.max(shift)))
        summ["transfer"] = ib_transfer()
        IB_RESULT.write_text(json.dumps(_jsonable({"summary": summ, "report": report_ib(res, summ)}), indent=1))
        print("\n".join(report_ib(res, summ)))
    if args.coronado:
        run_jobs(coronado_jobs(), args.jobs)
        if args.reuse and CORONADO_TRANSFER.exists():
            tr = pickle.loads(CORONADO_TRANSFER.read_bytes())
        else:
            tr = coronado_transfer()
            CORONADO_TRANSFER.write_bytes(pickle.dumps(tr))
        runs = {}
        for path, skip in ((CORONADO_ROWS, False), (CORONADO_ROWS_FLAGGED, True)):
            if args.reuse and path.exists():
                runs[skip] = pickle.loads(path.read_bytes())
            else:
                runs[skip] = coronado_run(skip_flagged=skip)
                path.write_bytes(pickle.dumps(runs[skip]))
        rep = report_coronado(tr, runs[False], runs[True])
        CORONADO_RESULT.write_text(json.dumps(_jsonable({"report": rep, "verdict": coronado_verdict(runs[False]),
                                                         "verdict_flagged": coronado_verdict(runs[True])}), indent=1))
        print("\n".join(rep))
    if args.write:
        print(f"wrote {write_report().relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""How far the water's turns land from CO-OPS's predicted times, at 9410170.

The LIVE Tide card counts down to CO-OPS's next turn ("Low turn in ~47 min.")
and says "now" from 5 minutes before it to 5 after (owner's picks,
2026-12-04; app `TURN_NOW_MIN`). This measures what those words stand on.
Reports, never edits.

For each predicted turn (`interval=hilo`, the gauge's own times) with every
6-minute sample in the WINDOW_MIN either side of it, a parabola is fitted by
least squares through the measured samples and another through the harmonic
prediction (`tidephase.height`) at the same instants; the turn's miss is the
difference of their vertices. Differencing the two fits cancels what the
method does to an asymmetric turn, so what remains is the water's. A fit that
bends the wrong way for its turn, or puts the vertex outside its window, is
not counted. Judged on ordinary days; storm hours (`tiderate.in_storm`) are
counted apart, as BRIEFING §64 does.

Measured 2026-12-04 on 280 ordinary turns (18 Sep-4 Dec): the water turns a
median 1.1 min after CO-OPS's time, typically 2.8 min from it, 9 in 10 within
8.5 min, the worst 39; within 5 min 75%, 10 min 92%. The flat small turns
(under 10 cm in the 2 h either side) scatter 12 min typically and up to 39;
the sharp ones (over 30 cm) 1.6, at most 7.6. The method's own uncertainty
(the same turn fitted over 60 and 120 min) is 1.6 min typically, so the real
miss is if anything smaller.

    python -m forecast.turntiming
"""

from __future__ import annotations

import argparse
import csv
import statistics
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from collector.common import ISO

from . import tidephase, tiderate

DEFAULT_DATA_DIR = Path(__file__).resolve().parent.parent / "data"
STATION = "9410170"
#: Minutes either side of a predicted turn the parabola is fitted over.
WINDOW_MIN = 120
#: The page's "now" (app `TURN_NOW_MIN`), pinned equal by the tests.
NOW_MIN = 5
STEP_MIN = 6


def _utc(s: str) -> datetime:
    return datetime.strptime(s, ISO).replace(tzinfo=timezone.utc)


def vertex(xs: list[float], ys: list[float]) -> tuple[float, float]:
    """The vertex (x) and curvature (a) of y = a x^2 + b x + c fitted by
    least squares, for xs symmetric about zero (odd moments vanish)."""

    n = len(xs)
    s2 = sum(x * x for x in xs)
    s4 = sum(x ** 4 for x in xs)
    sy = sum(ys)
    sxy = sum(x * y for x, y in zip(xs, ys))
    sx2y = sum(x * x * y for x, y in zip(xs, ys))
    b = sxy / s2
    a = (n * sx2y - s2 * sy) / (n * s4 - s2 * s2)
    return -b / (2 * a), a


def _observed(data_dir: Path) -> dict[datetime, float]:
    path = data_dir / "tide" / f"{STATION}_observed.csv"
    out: dict[datetime, float] = {}
    if not path.exists():
        return out
    with path.open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row.get("height_m"):
                out[_utc(row["time_utc"])] = float(row["height_m"])   # the last copy of a time
    return out


def _turns(data_dir: Path) -> dict[datetime, str]:
    path = data_dir / "tide" / f"{STATION}_turns.csv"
    out: dict[datetime, str] = {}
    if not path.exists():
        return out
    with path.open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row.get("event") in ("high", "low"):
                out[_utc(row["time_utc"])] = row["event"]
    return out


def misses(data_dir: Path = DEFAULT_DATA_DIR, window_min: int = WINDOW_MIN) -> list[dict]:
    """One row a measurable turn: its time, event, miss (measured less
    predicted, minutes), how far the prediction moves in the 2 h either side
    (`sharp_m`), and whether it fell in a storm."""

    data_dir = Path(data_dir)
    consts = tidephase.load(data_dir)
    if consts is None:
        return []
    obs = _observed(data_dir)
    storms = tiderate.storm_reports(data_dir)
    rows = []
    for at, event in sorted(_turns(data_dir).items()):
        mid = at.replace(minute=at.minute - at.minute % STEP_MIN, second=0)
        times = [mid + timedelta(minutes=m) for m in range(-window_min, window_min + 1, STEP_MIN)]
        if any(t not in obs for t in times):
            continue
        xs = [(t - mid).total_seconds() / 60 for t in times]
        vo, ao = vertex(xs, [obs[t] for t in times])
        vp, _ = vertex(xs, [tidephase.height(consts, t) for t in times])
        if (ao < 0) != (event == "high") or abs(vo) > window_min:
            continue
        h = lambda dt: tidephase.height(consts, at + dt)  # noqa: E731
        sharp = abs(h(timedelta(0)) - (h(timedelta(hours=-2)) + h(timedelta(hours=2))) / 2)
        rows.append({"time_utc": at.strftime(ISO), "event": event, "miss_min": vo - vp,
                     "sharp_m": sharp, "storm": tiderate.in_storm(at, storms)})
    return rows


def _pct(values: list[float], q: float) -> float:
    s = sorted(values)
    k = (len(s) - 1) * q
    lo = int(k)
    return s[lo] + (s[min(lo + 1, len(s) - 1)] - s[lo]) * (k - lo)


def summary(rows: list[dict]) -> dict:
    ordinary = [r["miss_min"] for r in rows if not r["storm"]]
    if not ordinary:
        return {"n": 0, "storm_n": len(rows)}
    size = [abs(m) for m in ordinary]
    return {"n": len(ordinary), "storm_n": len(rows) - len(ordinary),
            "median_min": statistics.median(ordinary),
            "typical_min": statistics.median(size),
            "p90_min": _pct(size, 0.9), "worst_min": max(size),
            "within_now": sum(m <= NOW_MIN for m in size) / len(size),
            "within_10": sum(m <= 10 for m in size) / len(size)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    args = ap.parse_args(argv)
    rows = misses(args.data_dir)
    got = summary(rows)
    if not got["n"]:
        print("no measurable turns")
        return 1
    print(f"{got['n']} ordinary turns ({got['storm_n']} in storms, not judged)")
    print(f"  measured less predicted: median {got['median_min']:+.1f} min")
    print(f"  miss: typical {got['typical_min']:.1f}, 9 in 10 within {got['p90_min']:.1f}, "
          f"worst {got['worst_min']:.1f} min")
    print(f"  within {NOW_MIN} min: {got['within_now']:.0%}; within 10: {got['within_10']:.0%}")
    ordinary = [r for r in rows if not r["storm"]]
    for lo, hi in ((0, 0.1), (0.1, 0.2), (0.2, 0.3), (0.3, 99)):
        band = [abs(r["miss_min"]) for r in ordinary if lo <= r["sharp_m"] < hi]
        if band:
            span = f"{lo * 100:.0f}+" if hi > 9 else f"{lo * 100:.0f}-{hi * 100:.0f}"
            print(f"  moving {span} cm over 2 h: n {len(band)}, "
                  f"typical {statistics.median(band):.1f}, 9 in 10 within {_pct(band, 0.9):.1f}, "
                  f"worst {max(band):.1f} min")
    return 0


if __name__ == "__main__":
    sys.exit(main())

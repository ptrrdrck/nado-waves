"""The pressure GFS forecasts at Coronado, for the Forecast tab's tide.

Run: ``python -m collector.gfspressure`` (prints a run's hours; stores nothing)

The sea stands about 1 cm higher for each hPa the air presses less, and that
is most of a storm's rise here that can be forecast (`forecast.departure`,
BRIEFING §67). GFS-Wave's files carry no pressure, so this reads the run of GFS
it is driven by: sea-level pressure on the 1° grid, every third hour, one
message of ~80 KB cut out of each ~40 MB file by its index. ~5 MB a run.
Fetched by `forecast.live` at each build, like the local wind; nothing is
archived, NOAA's bucket serving every cycle back to 2021.

Production runs on bare Python (`tests/test_workflow_runtime.py`), so the
message is decoded here: GRIB2 data template 5.3, NCEP's packing for this
field, and its parent 5.2. Any other is refused, never guessed at.
`tests/test_gfspressure.py` holds it to ecCodes' values on a real message.
"""

from __future__ import annotations

import argparse
import struct
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

from .common import ISO, retrying
from .gfswave import BASE_URL
from .ndbc import USER_AGENT

STEP_H = 3
_FIELD = ":PRMSL:mean sea level:"


class PressureError(RuntimeError):
    pass


def file_url(cycle: datetime, lead_h: int) -> str:
    return (f"{BASE_URL}/gfs.{cycle:%Y%m%d}/{cycle:%H}/atmos/"
            f"gfs.t{cycle:%H}z.pgrb2.1p00.f{lead_h:03d}")


def message_range(index: str) -> tuple[int, int]:
    """The first and last byte of the pressure message, from the file's index."""

    lines = index.splitlines()
    for i, line in enumerate(lines):
        if _FIELD in line:
            if i + 1 >= len(lines):
                raise PressureError("the pressure message has no end in the index")
            return int(line.split(":")[1]), int(lines[i + 1].split(":")[1]) - 1
    raise PressureError("no sea-level pressure in the index")


# ------------------------------------------------------------------ GRIB2

def _signed(raw: bytes) -> int:
    """GRIB's signed integers: a sign bit and a magnitude."""

    value = int.from_bytes(raw, "big")
    top = 1 << (8 * len(raw) - 1)
    return -(value - top) if value & top else value


def _bits(raw: bytes, at: int, width: int, count: int) -> tuple[list[int], int]:
    """`count` unsigned `width`-bit integers from byte `at`, and the byte
    after them: each of the packing's lists ends on a whole byte."""

    size = (width * count + 7) // 8
    if not width:
        return [0] * count, at
    whole, total, mask = int.from_bytes(raw[at:at + size], "big"), 8 * size, (1 << width) - 1
    return [(whole >> (total - width * (k + 1))) & mask for k in range(count)], at + size


def _sections(message: bytes) -> dict[int, bytes]:
    if message[:4] != b"GRIB" or message[7] != 2 or message[-4:] != b"7777":
        raise PressureError("not a whole GRIB2 message")
    out, at = {}, 16
    while at < len(message) - 4:
        size, number = struct.unpack(">IB", message[at:at + 5])
        if size < 5:
            raise PressureError("unreadable GRIB2 section")
        out[number] = message[at:at + size]
        at += size
    return out


def _unpack(sections: dict[int, bytes], upto: int) -> list[float]:
    """The field's first `upto` values in the grid's own order."""

    head, data = sections[5], sections[7]
    template = struct.unpack(">H", head[9:11])[0]
    if template not in (2, 3):
        raise PressureError(f"GRIB2 data template 5.{template}, not one this reads")
    if sections[6][5] != 255:
        raise PressureError("a bitmap, which this does not read")
    reference = struct.unpack(">f", head[11:15])[0]
    binary, decimal = _signed(head[15:17]), _signed(head[17:19])
    ref_bits = head[19]
    if head[22] != 0:
        raise PressureError("missing values, which this does not read")
    groups = struct.unpack(">I", head[31:35])[0]
    width_ref, width_bits = head[35], head[36]
    length_ref, length_step, last_length = struct.unpack(">IBI", head[37:46])
    length_bits = head[46]
    order, extra = (head[47], head[48]) if template == 3 else (0, 0)
    if order > 2:
        raise PressureError(f"spatial differencing of order {order}")

    at = 5
    first, least = [], 0
    if order:
        first = [_signed(data[at + k * extra:at + (k + 1) * extra]) for k in range(order)]
        at += order * extra
        least = _signed(data[at:at + extra])
        at += extra
    refs, at = _bits(data, at, ref_bits, groups)
    widths, at = _bits(data, at, width_bits, groups)
    lengths, at = _bits(data, at, length_bits, groups)
    lengths = [length_ref + length_step * n for n in lengths]
    lengths[-1] = last_length

    # The groups' values run on from one another, bit by bit.
    raw: list[int] = []
    bit = 8 * at
    for ref, width, length in zip(refs, widths, lengths):
        width += width_ref
        if width:
            lo, hi = bit // 8, (bit + width * length + 7) // 8
            whole, spare, mask = int.from_bytes(data[lo:hi], "big"), 8 * hi - bit, (1 << width) - 1
            raw += [ref + ((whole >> (spare - width * (k + 1))) & mask) for k in range(length)]
            bit += width * length
        else:
            raw += [ref] * length
        if len(raw) >= upto:
            break
    if len(raw) < upto:
        raise PressureError("the message ends before the point asked for")
    if order:
        raw[:order] = first
        for k in range(order, upto):
            raw[k] += least + (raw[k - 1] if order == 1 else 2 * raw[k - 1] - raw[k - 2])
    scale, ten = 2.0 ** binary, 10.0 ** decimal
    return [(reference + v * scale) / ten for v in raw[:upto]]


def at_point(message: bytes, lat: float, lon: float) -> float:
    """Sea-level pressure at a point, hPa, between the four grid points round it."""

    sections = _sections(message)
    grid = sections[3]
    if struct.unpack(">H", grid[12:14])[0] != 0 or grid[71] != 0:
        raise PressureError("not a latitude and longitude grid from the north-west")
    across, down = struct.unpack(">II", grid[30:38])
    north, west = _signed(grid[46:50]) / 1e6, _signed(grid[50:54]) / 1e6
    dx, dy = (v / 1e6 for v in struct.unpack(">II", grid[63:71]))
    x, y = ((lon - west) % 360) / dx, (north - lat) / dy
    i, j = int(x), int(y)
    if not (0 <= j < down - 1 and 0 <= i < across):
        raise PressureError("the point is off the grid")
    field = _unpack(sections, (j + 2) * across)
    u, v, east = x - i, y - j, (i + 1) % across
    value = ((1 - v) * ((1 - u) * field[j * across + i] + u * field[j * across + east])
             + v * ((1 - u) * field[(j + 1) * across + i] + u * field[(j + 1) * across + east])) / 100
    if not 850 < value < 1100:
        raise PressureError(f"{value:.0f} hPa is no sea-level pressure")
    return value


# ------------------------------------------------------------------ fetch

def _get(url: str, span: tuple[int, int] | None, *, timeout: float, opener, sleep) -> bytes:
    headers = {"User-Agent": USER_AGENT}
    if span:
        headers["Range"] = f"bytes={span[0]}-{span[1]}"
    request = urllib.request.Request(url, headers=headers)

    def once() -> bytes:
        with opener(request, timeout=timeout) as response:
            return response.read()

    try:
        return retrying(once, attempts=3, backoff=3.0, sleep=sleep)
    except urllib.error.HTTPError as error:
        raise PressureError(f"{url}: HTTP {error.code}") from error
    except (urllib.error.URLError, OSError) as error:
        raise PressureError(f"{url}: {error}") from error


def fetch(cycle: datetime, lat: float, lon: float, *, hours: int = 168, timeout: float = 30.0,
          opener=urllib.request.urlopen, sleep=None, workers: int = 8) -> dict[datetime, float]:
    """One GFS run's sea-level pressure at a point, hPa by valid time, every
    third hour. All of it or a `PressureError`: a run with an hour missing
    is not carried across the hole."""

    def one(lead: int) -> tuple[datetime, float]:
        url = file_url(cycle, lead)
        get = lambda u, span=None: _get(u, span, timeout=timeout, opener=opener, sleep=sleep)  # noqa: E731
        span = message_range(get(url + ".idx").decode("ascii", "replace"))
        return cycle + timedelta(hours=lead), at_point(get(url, span), lat, lon)

    with ThreadPoolExecutor(workers) as pool:
        return dict(pool.map(one, range(0, hours + 1, STEP_H)))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("cycle", help="the run, e.g. 2027-01-01T06:00:00Z")
    parser.add_argument("--hours", type=int, default=168)
    args = parser.parse_args(argv)
    from forecast.geometry import load

    center = next(s for s in load()[0] if s.id == "coronado_center")
    cycle = datetime.strptime(args.cycle, ISO).replace(tzinfo=timezone.utc)
    try:
        got = fetch(cycle, *center.position, hours=args.hours)
    except PressureError as error:
        print(error, file=sys.stderr)
        return 1
    for when, value in got.items():
        print(f"{when.strftime(ISO)}  {value:7.1f} hPa")
    return 0


if __name__ == "__main__":
    sys.exit(main())

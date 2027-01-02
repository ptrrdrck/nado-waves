"""Whether NOAA has an El Niño in force, for the name on the tide's departure.

Run: ``python -m collector.enso`` — on Actions; www.cpc.ncep.noaa.gov is denied
at CONNECT from a Claude session.

The Tide cards split how far the sea stands over the tide tables by cause
(`forecast.departure`), and one row is called El Niño only while NOAA says
there is one (owner's question, 2027-01-02). The Climate Prediction Center
says so once a month, on the second Thursday, in the "ENSO Alert System Status"
of its diagnostic discussion:

    El Niño Advisory                    one is under way
    Final El Niño Advisory              it has ended
    El Niño Watch, La Niña Watch, ...   expected, or the other one
    Not Active

Stored as CPC words it, with the discussion's own date and when it was read:

    data/tide/enso.json

The collection runs this with ``--max-age-hours 24``. A failed read, or a page
without the line, leaves the stored file as it was; what reads it lets a status
lapse when nobody has been able to check it (`forecast.departure.ENSO_DAYS`).
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .common import DEFAULT_DATA_DIR, ISO, parse_iso, retrying, utcnow
from .ndbc import USER_AGENT

URL = ("https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/"
       "enso_advisory/ensodisc.shtml")

_STATUS = re.compile(r"ENSO Alert System Status:\s*(.{3,80}?)\s*Synopsis", re.I)
_ISSUED = re.compile(r"issued by CLIMATE PREDICTION CENTER\S*\s+(?:and [^0-9]{0,120})?"
                     r"(\d{1,2} [A-Z][a-z]+ \d{4})", re.I)
#: What a status may be made of. Anything else is a page this does not know.
_KNOWN = re.compile(r"(?:(?:Final )?(?:El Niño|La Niña) (?:Watch|Advisory)|Not Active)", re.I)


def path(data_dir: Path) -> Path:
    return Path(data_dir) / "tide" / "enso.json"


def parse(page: str) -> dict:
    """`{"status", "issued"}` off the discussion, its date None if unread."""

    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", page)))
    found = _STATUS.search(text)
    if not found:
        raise ValueError("no ENSO Alert System Status on the page")
    status = re.sub(r"\bEl Nino\b", "El Niño", re.sub(r"\bLa Nina\b", "La Niña", found.group(1)))
    if not _KNOWN.search(status):
        raise ValueError(f"an ENSO status this does not know: {status!r}")
    issued = _ISSUED.search(text[:found.start()])
    day = None
    if issued:
        try:
            day = datetime.strptime(issued.group(1), "%d %B %Y").date().isoformat()
        except ValueError:
            pass
    return {"status": status, "issued": day}


def el_nino(status: str) -> bool:
    """Whether a status says an El Niño is under way."""

    return re.search(r"(?<!Final )El Niño Advisory", status) is not None


def collect(data_dir: Path = DEFAULT_DATA_DIR, *, now: datetime | None = None, timeout: float = 30.0,
            opener=urllib.request.urlopen, sleep=None) -> dict:
    request = urllib.request.Request(URL, headers={"User-Agent": USER_AGENT})

    def once() -> str:
        with opener(request, timeout=timeout) as response:
            return response.read().decode("utf-8", "replace")

    got = {**parse(retrying(once, attempts=2, backoff=5.0, sleep=sleep)),
           "read_utc": (now or utcnow()).strftime(ISO), "source": URL}
    target = path(data_dir)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(got, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return got


def age(data_dir: Path, now: datetime) -> timedelta | None:
    try:
        read = parse_iso(json.loads(path(data_dir).read_text(encoding="utf-8")).get("read_utc"))
    except (OSError, ValueError):
        return None
    return now - read if read else None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--max-age-hours", type=float, default=0.0,
                        help="leave a file read this recently alone")
    args = parser.parse_args(argv)
    held = age(args.data_dir, datetime.now(timezone.utc))
    if held is not None and held < timedelta(hours=args.max_age_hours):
        print(f"Read {held.total_seconds() / 3600:.0f} h ago; left alone.")
        return 0
    try:
        got = collect(args.data_dir)
    except urllib.error.HTTPError as error:
        print(f"{URL}: HTTP {error.code}", file=sys.stderr)
        return 1
    except (urllib.error.URLError, OSError) as error:
        print(f"{URL}: {error}", file=sys.stderr)
        return 2 if "Tunnel connection failed" in str(error) else 1
    except ValueError as error:
        print(f"{URL}: {error}", file=sys.stderr)
        return 1
    print(f"{got['status']}, issued {got['issued']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

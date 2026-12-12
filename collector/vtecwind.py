"""NWS San Diego's wind and fire-weather warnings: when, where, and which way.

Run: ``python -m collector.vtecwind --from-year 2021`` (history) or
``python -m collector.vtecwind`` (this year, on Actions).

Why: the second label ``forecast.windregime`` is scored against (BRIEFING §65).
A Wind Advisory or High Wind Warning states the wind's direction in its own
words (``* WHAT...Northeast winds 25 to 35 mph``) and the zones it covers, and
a Red Flag Warning usually names Santa Ana winds, so these say "Santa Ana" or
"west wind" with a forecaster's hand on it rather than a keyword's.

Phenomena kept (VTEC): ``WI.Y`` Wind Advisory, ``HW.W``/``HW.A`` High Wind
Warning/Watch, ``EW.W`` Extreme Wind, ``FW.W``/``FW.A`` Red Flag
Warning/Fire Weather Watch. Every zone (UGC) is kept, so a reader can ask for
San Diego's coast (CAZ043) or the whole office.

Source: the Iowa Environmental Mesonet, which keeps every VTEC event and its
product text: ``json/vtec_events_bywfo.py?wfo=SGX&year=Y`` (one row per event
per zone) and ``api/1/nwstext/{product_id}`` (the product that opened it).

Storage: ``data/regime/vtec/{YYYY}.csv``, one row per event (VTEC year,
phenomena, significance, event number, and the issuing product's year:
a listing holds last year's events still running), zones joined, the event's earliest
issue and latest expiry over its zones, and from the opening product's segment
for that event: its headline and its WHAT / WIND bullets, verbatim. An event
is extended or cancelled after it opens, so a year's file is rewritten from
IEM's listing on each run (this module is its one writer); the opening text,
which does not change, is fetched once and carried over.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import time
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from .common import DEFAULT_DATA_DIR, retrying, utcnow, write_step_summary
from .metarhistory import RateLimited
from .wind import USER_AGENT

EVENTS_URL = "https://mesonet.agron.iastate.edu/json/vtec_events_bywfo.py?wfo=SGX&year={year}"
TEXT_URL = "https://mesonet.agron.iastate.edu/api/1/nwstext/{product_id}"

KEPT = {("WI", "Y"), ("HW", "W"), ("HW", "A"), ("EW", "W"), ("FW", "W"), ("FW", "A")}

FIELDS = ["year", "phenomena", "significance", "eventid", "issue_utc", "expire_utc",
          "zones", "product_id", "headline", "what"]

#: Bullets that carry the wind: WHAT (current NPW/RFW format), WIND/WINDS
#: (older Red Flag format).
BULLET = re.compile(r"^\* (WHAT|WINDS?)\.\.\.(.*?)(?=^\* |^[A-Z][A-Z /]+\.\.\.$|\Z)", re.M | re.S)
HEADLINE = re.compile(r"^\.\.\.(.+?)\.\.\.\s*$", re.M | re.S)

PAUSE_S = 6.0


@dataclass
class Result:
    events: int = 0
    texts_fetched: int = 0
    no_segment: int = 0
    error: str = ""


def _get(url: str, *, timeout: float = 60.0) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        text = response.read().decode("utf-8", errors="replace")
    if "Too many requests" in text[:200]:
        raise RateLimited(text[:120].strip())
    return text


def year_path(data_dir: Path, year: int) -> Path:
    return Path(data_dir) / "regime" / "vtec" / f"{year}.csv"


def events(listing: str, year: int) -> list[dict[str, str]]:
    """IEM's per-zone rows folded into one row per kept event."""

    folded: dict[tuple, dict] = {}
    for e in json.loads(listing).get("events", []):
        key = (e["phenomena"], e["significance"])
        if key not in KEPT:
            continue
        # An event number is reused each year, and a year's listing holds
        # last year's events still running in January: 2021's held 2020's
        # Wind Advisory 24 beside its own, and folded by number alone the two
        # made one advisory from 31 Dec 2020 to 15 Apr 2021. The issuing
        # product's year keeps them apart.
        k = (*key, int(e["eventid"]), (e.get("product_id") or "")[:4])
        row = folded.setdefault(k, {"year": str(year), "phenomena": key[0], "significance": key[1],
                                    "eventid": str(int(e["eventid"])), "issue_utc": "",
                                    "expire_utc": "", "zones": set(), "product_id": "",
                                    "headline": "", "what": ""})
        row["zones"].add(e.get("ugc") or "")
        for field_, pick in (("issue_utc", min), ("expire_utc", max)):
            value = e.get(field_[:-4]) or ""
            if value:
                row[field_] = pick(filter(None, [row[field_], value]))
        first = e.get("product_id") or ""
        if first and (not row["product_id"] or first < row["product_id"]):
            row["product_id"] = first
    out = []
    for row in folded.values():
        row["zones"] = ";".join(sorted(z for z in row["zones"] if z))
        out.append(row)
    return sorted(out, key=lambda r: (r["issue_utc"], r["phenomena"], int(r["eventid"])))


def segment_text(product: str, phenomena: str, significance: str, eventid: int) -> tuple[str, str] | None:
    """The headlines and WHAT/WIND bullets of every segment of the product
    that carries one event's VTEC string (an event can span segments with
    different zones), or None when none does."""

    tag = re.compile(rf"/O\.\w{{3}}\.K\w{{3}}\.{phenomena}\.{significance}\.{eventid:04d}\.")
    heads: list[str] = []
    whats: list[str] = []
    found = False
    for segment in product.split("$$"):
        if not tag.search(segment):
            continue
        found = True
        for h in HEADLINE.findall(segment):
            h = " ".join(h.split())
            if h not in heads:
                heads.append(h)
        for name, body in BULLET.findall(segment):
            w = f"{name}...{' '.join(body.split())}"
            if w not in whats:
                whats.append(w)
    return (" | ".join(heads), " | ".join(whats)) if found else None


def read_year(path: Path) -> dict[tuple, dict]:
    """The stored rows by event and opening product: the text is that
    product's, so it is reused only for the same one."""

    if not path.exists():
        return {}
    with path.open(newline="", encoding="utf-8") as fh:
        return {(r["phenomena"], r["significance"], int(r["eventid"]), r["product_id"]): r
                for r in csv.DictReader(fh)}


def collect_year(year: int, data_dir: Path = DEFAULT_DATA_DIR, *, pause: float = PAUSE_S,
                 getter=_get, sleep=time.sleep) -> Result:
    result = Result()
    path = year_path(data_dir, year)
    known = read_year(path)
    try:
        listing = retrying(lambda: getter(EVENTS_URL.format(year=year)), attempts=5, backoff=30.0,
                           sleep=sleep)
    except Exception as exc:  # noqa: BLE001 -- reported
        result.error = f"{year} listing: {exc.__class__.__name__}: {exc}"
        return result
    rows = events(listing, year)
    for row in rows:
        k = (row["phenomena"], row["significance"], int(row["eventid"]))
        old = known.get((*k, row["product_id"]))
        if old and (old.get("what") or old.get("headline")):
            row["headline"], row["what"] = old["headline"], old["what"]
            continue
        sleep(pause)
        try:
            text = retrying(lambda: getter(TEXT_URL.format(product_id=row["product_id"])),
                            attempts=5, backoff=30.0, sleep=sleep)
        except Exception as exc:  # noqa: BLE001 -- the event is kept, its text empty
            result.error = f"{row['product_id']}: {exc.__class__.__name__}: {exc}"
            continue
        result.texts_fetched += 1
        found = segment_text(text, *k)
        if found is None:
            result.no_segment += 1
            continue
        row["headline"], row["what"] = found
    result.events = len(rows)
    if rows:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    this_year = utcnow().year
    parser.add_argument("--from-year", type=int, default=this_year)
    parser.add_argument("--to-year", type=int, default=this_year)
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--pause", type=float, default=PAUSE_S)
    args = parser.parse_args(argv)

    lines = ["### NWS San Diego wind and fire-weather events (IEM VTEC)", "",
             "| year | events | texts fetched | no segment for the event | error |", "|---|---|---|---|---|"]
    failed = False
    for year in range(args.from_year, args.to_year + 1):
        r = collect_year(year, args.data_dir, pause=args.pause)
        failed |= bool(r.error)
        lines.append(f"| {year} | {r.events} | {r.texts_fetched} | {r.no_segment} | {r.error[:140] or '--'} |")
        print(lines[-1], flush=True)
    summary = "\n".join(lines)
    print(summary)
    write_step_summary(summary)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

"""NWS San Diego's Area Forecast Discussions: the sentences that name a wind regime.

Run: ``python -m collector.afd --from 2021-01-01`` (history, a month per
request) or ``python -m collector.afd`` (the trailing days, on Actions).

Why: ``forecast.windregime`` classifies KNZY's wind from measurements. To be
scored it needs a label nobody derived from the same rules, and the nearest
thing to one is what NWS San Diego's forecasters wrote (BRIEFING §65). The
discussion is a forecaster's narrative about the whole forecast area, about
now and the days ahead, so it is a noisy label and is reported as one.

Source: the Iowa Environmental Mesonet's AFOS archive (``AFDSGX``), which
holds every discussion back decades: the history is recoverable, so the full
text is NOT archived here. What is kept, per product:

* ``data/regime/afd/{YYYY}_products.csv`` -- every discussion fetched, with
  its id and issue time, whether or not it named anything. A day with no
  product is a gap, never "no mention": a reader counts mentions only on days
  this file covers.
* ``data/regime/afd/{YYYY}_sentences.csv`` -- each sentence matching one of
  `CLASSES`, verbatim, with its section and which classes it matched.

The id is in IEM's form (``YYYYMMDDHHMM-KSGX-FXUS66-AFDSGX``, a correction's BBB
group appended), so any product's full
text can be fetched again. Keyword classes are matched on word boundaries,
never as substrings (CLAUDE.md: "contest" contains "test"); a new class means
fetching the history again, which is cheap.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
import time
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from .common import DEFAULT_DATA_DIR, ISO, retrying, utcnow, write_step_summary
from .metarhistory import RateLimited
from .wind import USER_AGENT

BASE_URL = "https://mesonet.agron.iastate.edu/cgi-bin/afos/retrieve.py"
PIL = "AFDSGX"
#: The WMO heading; a correction or amendment carries a BBB group (``CCA``,
#: ``AAA``) after the time, 23 of 2025's 1,523 products.
WMO = re.compile(r"^FXUS\d\d (K\w{3}) (\d{2})(\d{2})(\d{2})(?: ([A-Z]{3}))?\s*$", re.M)
SECTION = re.compile(r"^\.([A-Z][A-Z /]+?)\.\.\.", re.M)

#: Regime vocabulary, matched case-insensitively on word boundaries.
CLASSES: dict[str, re.Pattern] = {
    "santa_ana": re.compile(r"\bsanta[\s-]+anas?\b", re.I),
    "offshore": re.compile(r"\boffshore\s+(?:pressure\s+)?(?:flow|winds?|gradients?|gusts?)\b", re.I),
    "eddy": re.compile(r"\beddy\b", re.I),
    "front": re.compile(r"\b(?:cold|warm|occluded)\s+fronts?\b|\bpre-?frontal\b|\bfrontal\b"
                        r"|\bthe\s+front\b(?!\s+(?:of|side|end|edge)\b)", re.I),
    # Not "west-southwest winds", which are westerly (a ridge-top wind in 2025).
    "southerly": re.compile(r"(?<![\w-])(?<!-\s)(?:southerly|south(?:east|west)?(?:erly)?)\s+"
                            r"(?:winds?|flow|breezes?|gusts?)\b", re.I),
    "sea_breeze": re.compile(r"\bsea\s+breezes?\b|\bonshore\s+(?:pressure\s+)?"
                             r"(?:flow|winds?|gradients?)\b", re.I),
    "tropical": re.compile(r"\bmonsoon(?:al)?\b|\btropical\s+(?:storm|depression|moisture|"
                           r"remnants?|system|cyclone)s?\b|\bhurricanes?\b", re.I),
    "trade_winds": re.compile(r"\btrade\s+winds?\b|\btrades\b", re.I),
    # The station pairs forecasters quote with a value ("-12 mb SAN-TPH"):
    # the check on forecast.windregime's own gradients.
    "gradient": re.compile(r"\b[A-Z]{3}\s*-\s*(?:TPH|DAG|LAX|IPL|TRM|BLH|NID|EDW)\b"
                           r"|\bpressure\s+gradients?\b"),
}

PRODUCT_FIELDS = ["product_id", "issued_utc", "sections", "sentences_kept", "first_seen_utc"]
SENTENCE_FIELDS = ["product_id", "issued_utc", "section", "classes", "sentence"]

#: Between requests (collector.metarhistory: IEM rate-limits).
PAUSE_S = 6.0


@dataclass
class Product:
    product_id: str
    issued: datetime
    sections: list[tuple[str, str]] = field(default_factory=list)


@dataclass
class Result:
    fetched: int = 0
    added: int = 0
    sentences: int = 0
    unplaced: int = 0
    error: str = ""


def build_url(start: date, end: date) -> str:
    query = urllib.parse.urlencode({"pil": PIL, "sdate": start.isoformat(),
                                    "edate": end.isoformat(), "fmt": "text", "limit": 9999})
    return f"{BASE_URL}?{query}"


def fetch(url: str, *, timeout: float = 120.0) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        text = response.read().decode("utf-8", errors="replace")
    if "Too many requests" in text[:200]:
        raise RateLimited(text[:120].strip())
    return text


def issued_at(day: int, hour: int, minute: int, start: date, end: date) -> datetime | None:
    """The WMO header's day/hour/minute (UTC) placed in the request's window
    [start, end): the one date in it with that day of the month. None when
    there is no such date or more than one (a window over a month long)."""

    hits = []
    d = start
    while d < end:
        if d.day == day:
            hits.append(d)
        d += timedelta(days=1)
    if len(hits) != 1:
        return None
    return datetime(hits[0].year, hits[0].month, day, hour, minute, tzinfo=timezone.utc)


def split_products(text: str, start: date, end: date) -> tuple[list[Product], int]:
    """The listing's products, and how many could not be placed in time."""

    products, unplaced = [], 0
    for chunk in text.split("\x01"):
        m = WMO.search(chunk)
        if not m or PIL not in chunk[m.end():m.end() + 20]:
            continue
        office, dd, hh, mi = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4))
        issued = issued_at(dd, hh, mi, start, end)
        if issued is None:
            unplaced += 1
            continue
        pid = f"{issued:%Y%m%d%H%M}-{office}-FXUS66-{PIL}" + (f"-{m.group(5)}" if m.group(5) else "")
        body = chunk[m.end():].split("\x03")[0]
        marks = list(SECTION.finditer(body))
        sections = []
        for i, mark in enumerate(marks):
            stop = marks[i + 1].start() if i + 1 < len(marks) else len(body)
            sections.append((mark.group(1).strip(), body[mark.end():stop].split("\n&&")[0]))
        products.append(Product(pid, issued, sections))
    return products, unplaced


def sentences(text: str) -> list[str]:
    flat = " ".join(text.split())
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z(])", flat) if s.strip()]


def matches(sentence: str) -> list[str]:
    return [name for name, pattern in CLASSES.items() if pattern.search(sentence)]


def year_paths(data_dir: Path, year: int) -> tuple[Path, Path]:
    base = Path(data_dir) / "regime" / "afd"
    return base / f"{year}_products.csv", base / f"{year}_sentences.csv"


def stored_ids(path: Path) -> set[str]:
    if not path.exists():
        return set()
    with path.open(newline="", encoding="utf-8") as fh:
        return {r["product_id"] for r in csv.DictReader(fh)}


def _append(path: Path, fields: list[str], rows: list[dict]) -> None:
    if not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    new_file = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        if new_file:
            writer.writeheader()
        writer.writerows(rows)


def store(products: list[Product], data_dir: Path, *, seen_at: str) -> tuple[int, int]:
    """Products not already stored, each with its matching sentences.
    A product is written once, by id; its sentences with it, never apart."""

    added = kept = 0
    by_year: dict[int, list[Product]] = {}
    for p in sorted(products, key=lambda p: p.product_id):
        by_year.setdefault(p.issued.year, []).append(p)
    for year, group in by_year.items():
        ppath, spath = year_paths(data_dir, year)
        known = stored_ids(ppath)
        prow, srow = [], []
        for p in group:
            if p.product_id in known:
                continue
            known.add(p.product_id)
            n = 0
            for name, text in p.sections:
                for s in sentences(text):
                    hit = matches(s)
                    if hit:
                        n += 1
                        srow.append({"product_id": p.product_id, "issued_utc": p.issued.strftime(ISO),
                                     "section": name, "classes": ";".join(hit), "sentence": s})
            prow.append({"product_id": p.product_id, "issued_utc": p.issued.strftime(ISO),
                         "sections": ";".join(n for n, _ in p.sections), "sentences_kept": n,
                         "first_seen_utc": seen_at})
            added += 1
            kept += n
        _append(spath, SENTENCE_FIELDS, srow)
        _append(ppath, PRODUCT_FIELDS, prow)
    return added, kept


def months(start: date, end: date):
    cursor = start
    while cursor < end:
        nxt = (cursor.replace(day=1) + timedelta(days=32)).replace(day=1)
        yield cursor, min(nxt, end)
        cursor = nxt


def collect(start: date, end: date, data_dir: Path = DEFAULT_DATA_DIR, *, pause: float = PAUSE_S,
            fetcher=fetch, sleep=time.sleep) -> Result:
    result = Result()
    for a, b in months(start, end):
        try:
            text = retrying(lambda: fetcher(build_url(a, b)), attempts=5, backoff=30.0, sleep=sleep)
        except Exception as exc:  # noqa: BLE001 -- reported; the run stops here
            result.error = f"{a}..{b}: {exc.__class__.__name__}: {exc}"
            break
        products, unplaced = split_products(text, a, b)
        result.fetched += len(products)
        result.unplaced += unplaced
        added, kept = store(products, data_dir, seen_at=utcnow().strftime(ISO))
        result.added += added
        result.sentences += kept
        sleep(pause)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from", dest="start", default=None,
                        help="default: three days ago (UTC)")
    parser.add_argument("--to", dest="end", default=None, help="exclusive; default tomorrow")
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--pause", type=float, default=PAUSE_S)
    args = parser.parse_args(argv)

    today = utcnow().date()
    start = date.fromisoformat(args.start) if args.start else today - timedelta(days=3)
    end = date.fromisoformat(args.end) if args.end else today + timedelta(days=1)
    r = collect(start, end, args.data_dir, pause=args.pause)
    summary = "\n".join([
        f"### NWS San Diego discussions (IEM {PIL}), {start} to {end}", "",
        "| fetched | new | sentences kept | not placed in time | error |",
        "|---|---|---|---|---|",
        f"| {r.fetched} | {r.added} | {r.sentences} | {r.unplaced} | {r.error[:160] or '--'} |"])
    print(summary)
    write_step_summary(summary)
    return 1 if r.error else 0


if __name__ == "__main__":
    sys.exit(main())

"""Archive tide at NOAA 9410170 (San Diego), the tide station for these beaches.

Run: ``python -m collector.tide`` — on Actions. Whether a Claude session can
reach api.tidesandcurrents.noaa.gov depends on its environment's network
rules: denied at CONNECT on 2026-09-18 (BRIEFING §8), answered on 2026-12-02
(§64), denied again on 2026-12-09 until the host was added to the allowlist.
Check before relying on it.

CLAUDE.md: "Wind and tide are not optional at these beaches." 9410170 is the
nearest long-record NOAA station; Coronado has no gauge of its own.

Three files, stored separately, because they are different kinds of thing and
the project's central rule is about not confusing them:

    data/tide/9410170_observed.csv     measured water level  — an OBSERVATION
    data/tide/9410170_predicted.csv    harmonic prediction   — a MODEL
    data/tide/9410170_turns.csv        predicted highs/lows  — the same MODEL,
                                       at CO-OPS's own turning points

The predictions are what a forecast needs, since they run into the future. They
are also not truth: a harmonic prediction is a model, exactly as CDIP MOP is a
model (CLAUDE.md), and storing them in the same file as the measurements would
make it possible to verify a forecast against a prediction without noticing.
They are kept apart so that any future comparison has to name which it used.

The turns are fetched rather than derived from the hourly series, and that is
a measured decision. Taking the argmax of the hourly predictions puts the
turning point **14.5 minutes off on average and up to 29.4 minutes** (32
extrema in the archive, 2026-09-19). The height barely moves — 0.6 cm mean,
2.6 cm worst, under a tenth of a foot — so an hourly grid can tell you HOW
HIGH the next high water is and cannot tell you WHEN. The time is the half a
surfer plans around, and `interval=hilo` is CO-OPS computing it from the
constituents rather than this project interpolating a curve it was handed
pre-sampled.

CO-OPS corrects its measured water level after first serving it, and those
corrections are applied here and logged, as NDBC's are (`collector.archive`):

    data/revisions/9410170_observed.csv   every measured sample CO-OPS changed

Every run re-reads the last 24 h; the first collection of each UTC day
re-reads `DEEP_REREAD_DAYS`. A changed value overwrites the stored one and the
old one goes to the revisions file. A sample CO-OPS withdraws (it leaves the
timestamp out of a response that has samples on both sides of it) becomes a
gap: removed from the archive, logged with an empty `new_value`. That is the
opposite of NDBC's rule, by the owner's call (2026-12-09): a withdrawn tide
sample was a sensor fault, not a value to keep. Nothing is inferred or filled.

`first_seen_utc` is when a timestamp first entered the archive and is never
rewritten. It is not when the stored value was known: the value known at time
T is the revisions file's `old_value` for any revision observed after T.

The predictions and turns are kept as first served and never revised: they
record what the forecast used. Measured 2026-12-09, all 2,164 hourly
predictions and 337 turns matched CO-OPS's current products exactly.

Datum is MLLW throughout, and it is recorded in the file rather than assumed.
Heights are metres.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .common import DEFAULT_DATA_DIR, ISO, utcnow, write_step_summary

STATION = "9410170"

BASE_URL = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"

USER_AGENT = "nado-waves/1.0 (surf forecast research; contact via repository)"

DATUM = "MLLW"
UNITS = "metric"

#: The products and the file each lands in. `water_level` is measured; the
#: other two are computed from harmonic constituents. `predictions` is
#: requested twice with different intervals, so the key is the file name
#: rather than the API product, and `api_product` maps back.
PRODUCTS = {
    "water_level": "observed",
    "predictions": "predicted",
    "turns": "turns",
}

#: The CO-OPS product name and interval behind each key above.
REQUESTS = {
    "water_level": ("water_level", None),
    "predictions": ("predictions", "h"),
    "turns": ("predictions", "hilo"),
}


def api_product(product: str) -> str:
    return REQUESTS[product][0]


#: What each file records in its `kind` column. Both prediction files hold the
#: same harmonic MODEL — the turns file is not a third kind of thing, it is the
#: same model reported at its own turning points instead of on a clock.
KINDS = {
    "water_level": "observed",
    "predictions": "predicted",
    "turns": "predicted",
}

FIELDS = ["time_utc", "first_seen_utc", "height_m", "kind", "datum"]

#: Beside NDBC's (`collector.archive.REVISION_FIELDS`), plus CO-OPS's quality
#: flag on the new value: `p` preliminary, `v` verified, empty for a blank.
REVISION_FIELDS = [
    "timestamp_utc",
    "field",
    "old_value",
    "new_value",
    "observed_at_utc",
    "quality",
]

#: Every run re-reads a day of the gauge.
OBSERVED_BACK_HOURS = 24

#: The first collection of each UTC day re-reads three months. Measured
#: 2026-12-09: CO-OPS had verified 9410170 through 31 Oct, and October was
#: already verified on 2 Dec, so verification landed within about a month of
#: the month's end; a sample is at most about two months old when it is
#: verified. 93 days covers that with margin, and any preliminary correction
#: younger than three months. A change made later than that is missed.
#: When 13 Nov's fault was corrected cannot be recovered (every re-read was
#: discarded until this): only "by 2 Dec".
DEEP_REREAD_DAYS = 93

#: CO-OPS serves 6-minute water level a month per request.
REQUEST_DAYS = 31

#: The deep re-read runs in the collection that starts in the first
#: `DEEP_SLOT_MINUTES` after 00Z: the 00:05Z dispatch
#: (`forecast.now.EXTERNAL_TRIGGER_CRON`), and the 00:00 cron backstop on the
#: rare day it fires on time. A missed slot waits for the next day.
DEEP_SLOT_MINUTES = 10

#: More withdrawn samples than this in one run is refused whole: a truncated
#: response must not empty the archive. 13 Nov's fault was three samples.
BLANK_LIMIT = 10

#: `event` is what makes a turns row a turning point rather than a sample that
#: happens to sit near one. It is a column the other two files do not have, and
#: they are not widened to match: they are already written, and a reader that
#: asks for `event` on an hourly row should get a KeyError rather than "".
TURN_FIELDS = FIELDS + ["event"]


def fields_for(product: str) -> list[str]:
    return TURN_FIELDS if product == "turns" else FIELDS

#: CO-OPS labels a hilo record H or L. Anything else — it also emits HH and LL
#: on some stations — is kept verbatim rather than mapped to a guess.
EVENTS = {"H": "high", "L": "low"}


class TideError(RuntimeError):
    pass


@dataclass
class TideResult:
    station: str
    product: str
    fetched: int = 0
    added: int = 0
    revised: int = 0
    blanked: int = 0
    reread_hours: int = 0
    denied: bool = False
    error: str = ""
    newest: str | None = None
    rows: list[dict[str, str]] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.error and not self.denied


def tide_path(data_dir: Path, station: str, product: str) -> Path:
    return Path(data_dir) / "tide" / f"{station}_{PRODUCTS[product]}.csv"


def revisions_path(data_dir: Path, station: str) -> Path:
    return Path(data_dir) / "revisions" / f"{station}_observed.csv"


def build_url(
    station: str,
    product: str,
    *,
    begin: datetime,
    end: datetime,
    interval: str | None = None,
) -> str:
    params = [
        f"product={product}",
        f"station={station}",
        f"begin_date={begin:%Y%m%d %H:%M}".replace(" ", "%20"),
        f"end_date={end:%Y%m%d %H:%M}".replace(" ", "%20"),
        f"datum={DATUM}",
        f"units={UNITS}",
        "time_zone=gmt",
        "format=json",
        "application=nado-waves",
    ]
    if interval:
        params.append(f"interval={interval}")
    return f"{BASE_URL}?{'&'.join(params)}"


def fetch(url: str, *, timeout: float = 30.0) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def parse(payload: bytes, product: str) -> list[dict[str, str]]:
    """Parse a CO-OPS response into storable rows.

    CO-OPS reports failure as HTTP 200 with an `error` object in the body —
    exactly the "stale content behind a 200" class of fault BRIEFING §8 lists,
    so the error key is checked before the data key rather than after.
    """

    try:
        data = json.loads(payload.decode("utf-8", errors="replace"))
    except json.JSONDecodeError as exc:
        raise TideError(f"response was not JSON: {exc}") from None

    if isinstance(data, dict) and data.get("error"):
        message = data["error"].get("message", "") if isinstance(data["error"], dict) else str(data["error"])
        raise TideError(f"CO-OPS returned an error in a 200 body: {message[:200]}")

    key = "data" if api_product(product) == "water_level" else "predictions"
    records = data.get(key)
    if records is None:
        raise TideError(f"no records for product {product}")

    kind = KINDS[product]
    turns = product == "turns"
    rows: list[dict[str, str]] = []
    for item in records:
        stamp, value = item.get("t"), item.get("v")
        if not stamp or value in (None, ""):
            # A blank is a gap. It is skipped, never zero-filled.
            continue
        try:
            parsed = datetime.strptime(stamp, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
            height = float(value)
        except ValueError:
            continue
        row = {
            "time_utc": parsed.strftime(ISO),
            "first_seen_utc": "",
            "height_m": f"{height:.3f}",
            "kind": kind,
            "datum": DATUM,
        }
        if api_product(product) == "water_level":
            # Not stored in the archive; it goes to the revisions file with
            # a changed value. `append` and `merge_observed` ignore it.
            row["quality"] = (item.get("q") or "").strip()
        if turns:
            label = (item.get("type") or "").strip()
            if not label:
                # A hilo row without a type is not a turning point, it is an
                # unlabelled number. Storing it would put a row in the turns
                # file that cannot say which way the tide is going.
                continue
            row["event"] = EVENTS.get(label, label.lower())
        rows.append(row)
    rows.sort(key=lambda r: r["time_utc"])
    return rows


def read_existing(path: Path) -> set[str]:
    if not path.exists():
        return set()
    with path.open(newline="", encoding="utf-8") as fh:
        return {row["time_utc"] for row in csv.DictReader(fh) if row.get("time_utc")}


def append(
    path: Path,
    rows: list[dict[str, str]],
    *,
    seen_at: str,
    fields: list[str] = FIELDS,
) -> int:
    """Append rows whose timestamp is not already stored.

    Predictions for a future hour are written once and not revisited. A
    prediction that later disagrees with the measurement is the interesting
    case, and overwriting it would destroy exactly that comparison — the same
    reason `collector.archive` logs NDBC's revisions instead of silently
    applying them.
    """

    stored = read_existing(path)
    fresh = [r for r in rows if r["time_utc"] not in stored]
    if not fresh:
        return 0
    path.parent.mkdir(parents=True, exist_ok=True)
    new_file = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        if new_file:
            writer.writeheader()
        for row in fresh:
            writer.writerow({**row, "first_seen_utc": seen_at})
    return len(fresh)


def windows(now: datetime, back_hours: int) -> list[tuple[datetime, datetime]]:
    """`back_hours` up to `now`, newest first, in requests CO-OPS will serve."""

    start = now - timedelta(hours=back_hours)
    out, end = [], now
    while end > start:
        begin = max(start, end - timedelta(days=REQUEST_DAYS))
        out.append((begin, end))
        end = begin
    return out


def is_deep(now: datetime) -> bool:
    return now.hour == 0 and now.minute < DEEP_SLOT_MINUTES


@dataclass
class Merge:
    added: int = 0
    revised: int = 0
    blanked: int = 0


def merge_observed(
    path: Path,
    rev_path: Path,
    rows: list[dict[str, str]],
    *,
    spans: list[tuple[str, str]],
    seen_at: str,
) -> Merge:
    """Merge re-read measured samples into the archive: apply and log what
    CO-OPS changed, remove and log what it withdrew, append what is new.

    `spans` are each response's first and last timestamp. A stored sample
    strictly inside one and absent from it was withdrawn; outside every span
    it was simply not asked for. New samples older than the archive's first
    are not added: a re-read does not extend the record backwards. The file
    keeps its row order, so a correction rewrites only its own lines.
    """

    stored: list[dict[str, str]] = []
    if path.exists():
        with path.open(newline="", encoding="utf-8") as fh:
            stored = [r for r in csv.DictReader(fh) if r.get("time_utc")]
    fetched = {r["time_utc"]: r for r in rows}
    times = {r["time_utc"] for r in stored}
    first = min(times) if times else None

    kept: list[dict[str, str]] = []
    revisions: list[dict[str, str]] = []
    result = Merge()
    for row in stored:
        stamp = row["time_utc"]
        new = fetched.get(stamp)
        if new is None:
            if any(lo < stamp < hi for lo, hi in spans):
                result.blanked += 1
                revisions.append({
                    "timestamp_utc": stamp, "field": "height_m",
                    "old_value": row["height_m"], "new_value": "",
                    "observed_at_utc": seen_at, "quality": "",
                })
                continue
        elif new["height_m"] != row["height_m"]:
            result.revised += 1
            revisions.append({
                "timestamp_utc": stamp, "field": "height_m",
                "old_value": row["height_m"], "new_value": new["height_m"],
                "observed_at_utc": seen_at, "quality": new.get("quality", ""),
            })
            row = {**row, "height_m": new["height_m"]}
        kept.append(row)

    if result.blanked > BLANK_LIMIT:
        raise TideError(
            f"{result.blanked} stored samples are missing from CO-OPS's response "
            f"(limit {BLANK_LIMIT}); refused whole, nothing changed"
        )

    fresh = [
        {**fetched[t], "first_seen_utc": seen_at}
        for t in sorted(fetched)
        if t not in times and (first is None or t > first)
    ]
    result.added = len(fresh)

    if revisions:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(path.suffix + ".tmp")
        with tmp.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=FIELDS, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(kept + fresh)
        os.replace(tmp, path)
        rev_path.parent.mkdir(parents=True, exist_ok=True)
        new_file = not rev_path.exists()
        with rev_path.open("a", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=REVISION_FIELDS, lineterminator="\n")
            if new_file:
                writer.writeheader()
            writer.writerows(revisions)
    elif fresh:
        append(path, fresh, seen_at=seen_at)
    return result


def collect_observed(
    station: str,
    data_dir: Path,
    *,
    back_hours: int = OBSERVED_BACK_HOURS,
    now: datetime | None = None,
) -> TideResult:
    """Re-read the measured water level over `back_hours` and merge it. Any
    request that fails fails the whole merge: a partial re-read would read as
    withdrawn samples."""

    result = TideResult(station=station, product="water_level", reread_hours=back_hours)
    now = now or utcnow()
    rows: list[dict[str, str]] = []
    spans: list[tuple[str, str]] = []
    for begin, end in windows(now, back_hours):
        url = build_url(station, "water_level", begin=begin, end=end)
        try:
            payload = fetch(url)
        except Exception as exc:  # noqa: BLE001 — classified below
            text = f"{exc.__class__.__name__}: {exc}"
            result.error = text
            result.denied = "403" in text or "URLError" in text or "CONNECT" in text
            return result
        try:
            part = parse(payload, "water_level")
        except TideError as exc:
            result.error = str(exc)
            return result
        if part:
            spans.append((part[0]["time_utc"], part[-1]["time_utc"]))
        rows += part

    unique = {r["time_utc"]: r for r in rows}
    rows = [unique[t] for t in sorted(unique)]
    result.fetched = len(rows)
    result.rows = rows
    path = tide_path(data_dir, station, "water_level")
    try:
        merged = merge_observed(path, revisions_path(data_dir, station), rows,
                                spans=spans, seen_at=now.strftime(ISO))
    except TideError as exc:
        result.error = str(exc)
        return result
    result.added, result.revised, result.blanked = merged.added, merged.revised, merged.blanked
    stored = read_existing(path)
    result.newest = max(stored) if stored else None
    return result


def collect_product(
    station: str,
    product: str,
    data_dir: Path,
    *,
    back_hours: int = 24,
    ahead_hours: int = 0,
) -> TideResult:
    result = TideResult(station=station, product=product)
    now = utcnow()
    api_name, interval = REQUESTS[product]
    url = build_url(
        station, api_name,
        begin=now - timedelta(hours=back_hours),
        end=now + timedelta(hours=ahead_hours),
        interval=interval,
    )
    try:
        payload = fetch(url)
    except Exception as exc:  # noqa: BLE001 — classified below
        text = f"{exc.__class__.__name__}: {exc}"
        result.error = text
        result.denied = "403" in text or "URLError" in text or "CONNECT" in text
        return result

    try:
        rows = parse(payload, product)
    except TideError as exc:
        result.error = str(exc)
        return result

    result.fetched = len(rows)
    result.rows = rows
    path = tide_path(data_dir, station, product)
    result.added = append(path, rows, seen_at=now.strftime(ISO),
                          fields=fields_for(product))
    stored = read_existing(path)
    result.newest = max(stored) if stored else None
    return result


#: Predictions must cover the whole forecast window, at both ends.
#:
#: Measured 2026-09-18, the first time this ran on Actions against a real
#: cycle: predictions fetched from *now* to +96 h left 4 hours uncovered at the
#: head (a GFS-Wave cycle is already hours old when it publishes, so the
#: forecast starts in the past) and 69 hours uncovered at the tail (the
#: forecast runs to +168 h). 100 of 169 hours carried a tide and the rest
#: silently read "not collected".
#:
#: So: back far enough for a stale cycle, forward past `live.DEFAULT_HOURS`
#: with margin. Cheap — hourly predictions are one small request either way.
PREDICTION_BACK_HOURS = 24
PREDICTION_AHEAD_HOURS = 192


def collect(
    station: str = STATION,
    data_dir: Path = DEFAULT_DATA_DIR,
    *,
    ahead_hours: int = PREDICTION_AHEAD_HOURS,
    back_hours: int = PREDICTION_BACK_HOURS,
    deep: bool | None = None,
) -> list[TideResult]:
    """Measured water level for the last day (three months in the day's first
    collection, or with `deep`), predictions across the forecast, and CO-OPS's
    own high/low turning points across the same window."""

    if deep is None:
        deep = is_deep(utcnow())
    observed_hours = DEEP_REREAD_DAYS * 24 if deep else OBSERVED_BACK_HOURS
    return [
        collect_observed(station, data_dir, back_hours=observed_hours),
        collect_product(
            station, "predictions", data_dir,
            back_hours=back_hours, ahead_hours=ahead_hours,
        ),
        # The turns span the same window as the hourly predictions, because a
        # surface showing "next high water" at the far end of the forecast
        # needs a turn past it, not up to it.
        collect_product(
            station, "turns", data_dir,
            back_hours=back_hours, ahead_hours=ahead_hours,
        ),
    ]


def format_summary(results: list[TideResult]) -> str:
    lines = [f"### Tide — {results[0].station if results else STATION}", ""]
    lines += ["| product | stored as | fetched | new | newest |", "|---|---|---|---|---|"]
    for r in results:
        state = "denied" if r.denied else (r.error[:50] if r.error else "")
        lines.append(
            f"| {r.product} | {PRODUCTS[r.product]} | {r.fetched} | {r.added} | "
            f"{r.newest or '—'} {state} |"
        )
    for r in results:
        if r.product == "water_level" and r.reread_hours:
            span = (f"{r.reread_hours // 24} days" if r.reread_hours > OBSERVED_BACK_HOURS
                    else f"{r.reread_hours} h")
            lines.append("")
            lines.append(f"Measured water level re-read over {span}: "
                         f"{r.revised} changed by CO-OPS, {r.blanked} withdrawn "
                         f"(logged in `data/revisions/{r.station}_observed.csv`).")
    lines.append("")
    if any(r.denied for r in results):
        lines.append("**Denied at CONNECT** — policy, not throttling (BRIEFING §8).")
    else:
        lines.append(
            "Predictions are a harmonic MODEL, stored apart from the measured "
            "water level so the two can never be compared by accident."
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--station", default=STATION)
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--ahead-hours", type=int, default=PREDICTION_AHEAD_HOURS)
    parser.add_argument("--deep", action="store_true",
                        help=f"re-read {DEEP_REREAD_DAYS} days of measured water level "
                             "now, not only in the day's first collection")
    args = parser.parse_args(argv)

    results = collect(args.station, args.data_dir, ahead_hours=args.ahead_hours,
                      deep=True if args.deep else None)
    summary = format_summary(results)
    print(summary)
    write_step_summary(summary)

    if any(r.denied for r in results):
        return 2
    return 0 if all(r.ok for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())

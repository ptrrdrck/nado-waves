"""Build the public delivery bundle for the forecast page.

Run: ``python -m forecast.publish --out build/site``

`nado-waves` is private, so the app surface cannot be served from it and a
published page cannot fetch `data/live/forecast.json` across the repository
boundary. This builds a self-contained bundle that a *public* repository serves
through GitHub Pages — the pattern `nado-waves-log` already uses for the
observer form, which is built from `app/beachlog-observer.html` here and pushed
there as `index.html`.

The bundle:

    index.html      app/forecast.html inside a standalone HTML document
    forecast.json   data/live/forecast.json, thinned to what the page shows
    now.json        data/live/now.json — the observed reading, if there is one
    measured.json   data/live/measured.json — the observed chain rebuilt for
                    each of the last 48 h, shown under past forecast hours
    series.json     data/live/series.json — the same chain for every hour of
                    the last week, drawn under each card on the Now tab
    series_all.json data/live/series_all.json — every archived hour, for the
                    chart's zoomed-out views; fetched only when asked for
    windtide.json   data/live/windtide.json — the measured wind and tide each
                    hour, and the next day's predicted tide, drawn under the
                    Wind and Tide cards on both tabs
    windtide_all.json, forecast_all.json, trains_all.json, ensemble_all.json
                    the charts' whole archive (forecast.windtide,
                    forecast.forecasthistory), each fetched only by a chart
                    that reaches past the files above; with a forecast build
                    only (`HISTORY`)
    origins.json    data/live/origins.json — every readable arrival and every
                    hurricane the card would have named, for the Origins chart
    buoys.json      data/live/buoys.json — the context buoys under 46232 on
                    the LIVE tab's Buoys tab, at the buoy only, and each
                    buoy's last six hours of roses (forecast.buoys)
    buoys_all.json  data/live/buoys_all.json — each context buoy's combined
                    height at every archived stamp, for the Buoys tab's
                    Height chart zoomed out; fetched only when asked for
    briefing.json   data/live/briefing.json — the LIVE tab's Briefing: this
                    collection's build, updated as kept in data/briefings/ (forecast.briefing)
    alerts.json     data/live/alerts.json — NWS's coast and ocean alerts over
                    the Forecast tab's hours (forecast.alerts)
    map.json        the Swell card map's geometry, the other buoys and the
                    seabed's manifest (forecast.mapdata), in both builds
    seabed/         data/seabed_vector/: the map's seabed as vectors, depth
                    bands, contours and shoreline drawn from the bathymetry
                    grids (forecast.seabedvector), one file a grid
    vendor/         app/vendor/: MapLibre GL JS 4.7.1 and its BSD-3 licence,
                    which draws the map; loaded only when the map is opened
    nearshore/      data/nearshore/<break>_paths.json: each break's ray paths
                    for the map's fill (forecast.raytrace --paths-only)
    fill.json       data/live/fill.json: each LIVE train's energy ray by ray
                    (forecast.fill); fetched only when a fill is played
    docs.html       app/docs.html: the documentation, with the geometry
                    drawing filled by forecast.geomviz from spots.json, the
                    caveat and both chains' standing-on blocks; linked from
                    the foot of index.html
    .retired        names of pages the bundle no longer ships, for
                    publish-pages.sh to delete from the public repository
    .nojekyll       Pages must serve the files as-is, not run Jekyll over them
    README.md       says what the repository is and where to edit it

`now.json` is optional and is published whenever it exists. It is small and
changes hourly where `forecast.json` changes four times a day, which is why it
is a separate file rather than a key inside one: the hourly job rewrites a few
kilobytes instead of seventy.

**This repository stays the system of record.** The bundle is regenerated from
it every cycle and nothing is ever edited on the far side — the same contract
`nado-waves-log/README.md` states, for the same reason: two copies of a page
that can both be edited is one copy too many.

**Thinning is not lossy here, and that is checked rather than assumed.** The
page offers every third hour in its picker, so publishing 3-hourly data drops
only rows the surface never renders: 208 KB minified becomes 72 KB, over a
connection that is often a phone on the sand. `HOUR_STEP` and the page's own
filter have to agree, and `tests/test_publish.py` pins that they do.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

from collector.common import DEFAULT_DATA_DIR

REPO_ROOT = Path(__file__).resolve().parent.parent

PAGE_SOURCE = REPO_ROOT / "app" / "forecast.html"
DOCS_SOURCE = REPO_ROOT / "app" / "docs.html"

#: Pages the bundle used to ship and no longer does. `publish-pages.sh` only
#: adds and replaces, so without this a retired page would stay on the public
#: site, unlinked and frozen at its last build. docs.html replaced both
#: (owner's decision, 2026-10-02).
RETIRED = ("geometry.html", "info.html")

#: Publish every Nth forecast hour. Must match the `lead_h % 3` filter in
#: app/forecast.html — the page renders nothing between these, so anything
#: finer is bytes a phone downloads and never sees.
HOUR_STEP = 3

#: The standalone document wrapper. Taken from the bundle already serving at
#: ptrrdrck.github.io/nado-waves-log so both surfaces are built the same way:
#: `app/*.html` in this repository are fragments that start at <title>, because
#: that is the shape the beachlog pair needs for the test that holds them
#: identical apart from their titles.
#: Where the page looks for its data in the repository, and where it looks in
#: the bundle. The repository layout puts the page in `app/` and the forecast in
#: `data/live/`; the bundle is flat, so the path has to be repointed on the way
#: out or the published page fetches a URL that does not exist and renders
#: nothing. Caught by rendering the bundle rather than by reading it.
REPO_DATA_PATH = "../data/live/forecast.json"
BUNDLE_DATA_PATH = "forecast.json"
REPO_NOW_PATH = "../data/live/now.json"
BUNDLE_NOW_PATH = "now.json"
#: The observed chain rebuilt for the past 48 h (`forecast.measured`), which the
#: Forecast tab shows in blue under each hour that has gone by. Only the live
#: page reads it, so it is repointed where present rather than required.
REPO_MEASURED_PATH = "../data/live/measured.json"
BUNDLE_MEASURED_PATH = "measured.json"
#: The same chain every hour for a week (`forecast.series`), for the chart
#: under each card on the Now tab. Optional in the same way.
REPO_SERIES_PATH = "../data/live/series.json"
BUNDLE_SERIES_PATH = "series.json"
#: Every archived hour (`forecast.series`), for zooming out past the week.
REPO_SERIES_ALL_PATH = "../data/live/series_all.json"
BUNDLE_SERIES_ALL_PATH = "series_all.json"
#: The measured wind and tide each hour (`forecast.windtide`), for the charts
#: under the Wind and Tide cards on both tabs. Optional in the same way.
REPO_WINDTIDE_PATH = "../data/live/windtide.json"
BUNDLE_WINDTIDE_PATH = "windtide.json"
#: The charts' whole archive (`forecast.windtide`, `forecast.forecasthistory`),
#: shipped with a FORECAST build only, about 8 a day. The page takes its newest
#: hours from the files above, so a few hours' lag here never shows; with every
#: observed publish, about 148 a day, the wind and tide archive alone would add
#: some 13 MB a day to the public repository.
HISTORY = ("windtide_all.json", "forecast_all.json", "trains_all.json", "ensemble_all.json")
REPO_LIVE = "../data/live/"
#: Every arrival and named hurricane over time (`forecast.originhistory`), for
#: the Origins chart under each LIVE swell tab. Optional in the same way.
REPO_ORIGINS_PATH = "../data/live/origins.json"
BUNDLE_ORIGINS_PATH = "origins.json"
REPO_BUOYS_PATH = "../data/live/buoys.json"
BUNDLE_BUOYS_PATH = "buoys.json"
#: Every archived stamp's height at the context buoys (`forecast.buoys`), for
#: the Buoys tab's Height chart past the week. Optional in the same way.
REPO_BUOYS_ALL_PATH = "../data/live/buoys_all.json"
BUNDLE_BUOYS_ALL_PATH = "buoys_all.json"
#: The LIVE tab's Briefing (`forecast.briefing`): this collection's build, with its newest update's time.
#: Optional in the same way.
REPO_BRIEFING_PATH = "../data/live/briefing.json"
BUNDLE_BRIEFING_PATH = "briefing.json"
#: NWS's coast and ocean alerts (`forecast.alerts`), for the Forecast tab's
#: hours. Optional in the same way.
REPO_ALERTS_PATH = "../data/live/alerts.json"
BUNDLE_ALERTS_PATH = "alerts.json"
#: The Swell card map's geometry (`forecast.mapdata`) and its seabed
#: (`forecast.seabedvector`). Optional in the same way.
REPO_MAP_PATH = "../data/live/map.json"
BUNDLE_MAP_PATH = "map.json"
REPO_SEABED_PATH = "../data/seabed_vector/"
BUNDLE_SEABED_PATH = "seabed/"
#: The map's fill on LIVE: each train's energy by ray (`forecast.fill`) and
#: each break's ray paths (`forecast.raytrace --paths-only`).
REPO_FILL_PATH = "../data/live/fill.json"
BUNDLE_FILL_PATH = "fill.json"
#: app/quotes.json: the quote at the foot of the page (docs/design/quotes.md),
#: the owner's kept picks. Static; the page fetches it after its first draw.
QUOTES_SOURCE = REPO_ROOT / "app" / "quotes.json"
BUNDLE_QUOTES_PATH = "quotes.json"
REPO_NEARSHORE_PATH = "../data/nearshore/"
BUNDLE_NEARSHORE_PATH = "nearshore/"
NEARSHORE_SOURCE = REPO_ROOT / "data" / "nearshore"
#: Where they come from here. The vendored map library sits beside the page in
#: `app/vendor/` and at `vendor/` in the bundle, so its path needs no repointing.
SEABED_SOURCE = REPO_ROOT / "data" / "seabed_vector"
VENDOR_SOURCE = REPO_ROOT / "app" / "vendor"

DOCTYPE = "<!doctype html>"
HEAD = """<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="color-scheme" content="light dark">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="{app_title}">
<style>html{{-webkit-text-size-adjust:100%}}body{{margin:0}}[hidden]{{display:none!important}}img{{max-width:100%}}</style>
</head>
<body>"""
TAIL = "\n</body>\n</html>\n"

README = """# Nado Waves — Coronado forecast

A physically derived swell aperture for the three breaks on Coronado Central
Beach, rebuilt after each GFS-Wave cycle.

**Live: https://ptrrdrck.github.io/nado-waves-forecast/**

This repository is a delivery surface and nothing else. `index.html` is built
from `app/forecast.html` in the private `nado-waves` repository, which holds the
geometry, the transform and the tests, and `forecast.json` is written there by
`forecast/live.py`. `docs.html` is built there from `app/docs.html`, its
drawings from the same geometry file the forecast reads, by
`forecast/geomviz.py`. All of them are pushed here by a workflow. **Edit them there** —
anything committed directly to this repository is overwritten by the next cycle.

## What the page shows, and what it does not

It shows how much of the offshore swell at buoy 46232 is aimed through each
break's open window — north, centre and south, which are not one beach: the west
edge of the window is the bearing to the Point Loma tip, and that bearing sweeps
as you walk the sand.

**Nothing has ever measured a wave at these three breaks.** The output is
*physically derived*, never accurate, and carries no error bar because there is
nothing to compute one against. `docs.html` states what each tab is standing
on — geometry, model, calibration, observation — and two of those read *none*.

Each break's number is the offshore spectrum carried by physics to where it
breaks: refraction, bottom friction and diffraction over the seabed, shoaling
to 5 m of water, then breaking on the surveyed beach profile at the tide. It is
**not a wave height at the beach** as a surfer calls it: a significant height,
not a face height, and the transfer between them has never been fitted, because
nothing has observed these beaches.

## Why it is separate from the observation log

`nado-waves-log` serves the observer form, and that form never shows a forecast:
an observer who has seen one is not an independent witness, and a series
contaminated that way cannot judge the forecast that shaped it. Keeping the two
on separate sites keeps the forecast off the path an observer walks. The one
link between them runs the other way and only before anything is shown: on a
phone set to "Wave observer", this page opens on a question that points at
the log first.

Note that GitHub Pages project sites share one origin, so this is a separation
of paths and of links, not a browser security boundary.
"""


def repoint(fragment: str, *, name: str = PAGE_SOURCE.name) -> str:
    """Point the page at the bundle's flat `forecast.json`."""

    for repo_path in (REPO_DATA_PATH, REPO_NOW_PATH):
        if repo_path not in fragment:
            raise ValueError(
                f"{name} no longer fetches {repo_path!r}. The "
                f"publisher rewrites that path for the flat bundle; if the page "
                f"changed how it loads data, this has to change with it."
            )
    for name in HISTORY:
        fragment = fragment.replace(REPO_LIVE + name, name)
    return (fragment
            .replace(REPO_DATA_PATH, BUNDLE_DATA_PATH)
            .replace(REPO_NOW_PATH, BUNDLE_NOW_PATH)
            .replace(REPO_MEASURED_PATH, BUNDLE_MEASURED_PATH)
            .replace(REPO_SERIES_PATH, BUNDLE_SERIES_PATH)
            .replace(REPO_SERIES_ALL_PATH, BUNDLE_SERIES_ALL_PATH)
            .replace(REPO_WINDTIDE_PATH, BUNDLE_WINDTIDE_PATH)
            .replace(REPO_ORIGINS_PATH, BUNDLE_ORIGINS_PATH)
            .replace(REPO_BUOYS_PATH, BUNDLE_BUOYS_PATH)
            .replace(REPO_BUOYS_ALL_PATH, BUNDLE_BUOYS_ALL_PATH)
            .replace(REPO_BRIEFING_PATH, BUNDLE_BRIEFING_PATH)
            .replace(REPO_ALERTS_PATH, BUNDLE_ALERTS_PATH)
            .replace(REPO_MAP_PATH, BUNDLE_MAP_PATH)
            .replace(REPO_SEABED_PATH, BUNDLE_SEABED_PATH)
            .replace(REPO_FILL_PATH, BUNDLE_FILL_PATH)
            .replace(REPO_NEARSHORE_PATH, BUNDLE_NEARSHORE_PATH))


def copy_measured(data_dir: Path, out_dir: Path, written: dict[str, int]) -> None:
    """`measured.json`, `series.json`, `series_all.json`, `windtide.json`,
    `origins.json`, `buoys.json`, `buoys_all.json`, `briefing.json` and `alerts.json`, minified, when the
    collection job has built them.

    In BOTH builds: they change every collection (a past hour's measurement
    lands), and the forecast job republishes the page that reads them.
    """

    copy_live((BUNDLE_MEASURED_PATH, BUNDLE_SERIES_PATH, BUNDLE_SERIES_ALL_PATH,
               BUNDLE_WINDTIDE_PATH, BUNDLE_ORIGINS_PATH, BUNDLE_BUOYS_PATH,
               BUNDLE_BUOYS_ALL_PATH, BUNDLE_BRIEFING_PATH, BUNDLE_ALERTS_PATH,
               BUNDLE_FILL_PATH), data_dir, out_dir, written)


def copy_live(names: tuple[str, ...], data_dir: Path, out_dir: Path, written: dict[str, int]) -> None:
    """Each of `data/live/`'s files that exists, minified."""

    for name in names:
        source = Path(data_dir) / "live" / name
        if not source.exists():
            continue
        target = out_dir / name
        target.write_text(
            json.dumps(json.loads(source.read_text(encoding="utf-8")), separators=(",", ":")),
            encoding="utf-8",
        )
        written[name] = target.stat().st_size


def copy_quotes(out_dir: Path, written: dict[str, int]) -> None:
    """`quotes.json`, minified, in BOTH builds: the page fetches it whichever
    job published it, and a page without it simply shows no quote."""

    if not QUOTES_SOURCE.exists():
        return
    target = out_dir / BUNDLE_QUOTES_PATH
    target.write_text(
        json.dumps(json.loads(QUOTES_SOURCE.read_text(encoding="utf-8")),
                   separators=(",", ":"), ensure_ascii=False),
        encoding="utf-8",
    )
    written[BUNDLE_QUOTES_PATH] = target.stat().st_size


def copy_map(data_dir: Path, out_dir: Path, written: dict[str, int]) -> None:
    """`map.json`, `seabed/` and `vendor/`, in BOTH builds: the page ships
    from both jobs, and a page published before what it loads is a broken map
    until the next forecast cycle (the lesson `build_now_only` records)."""

    from . import mapdata

    target = out_dir / BUNDLE_MAP_PATH
    target.write_text(json.dumps(mapdata.build(data_dir), separators=(",", ":")), encoding="utf-8")
    written[BUNDLE_MAP_PATH] = target.stat().st_size
    for source, name in ((SEABED_SOURCE, BUNDLE_SEABED_PATH.rstrip("/")), (VENDOR_SOURCE, "vendor")):
        if source.exists():
            shutil.copytree(source, out_dir / name)
            written[name + "/"] = sum(p.stat().st_size for p in (out_dir / name).rglob("*") if p.is_file())
    # The ray paths only: the rest of data/nearshore/ is the chain's own.
    paths = sorted(NEARSHORE_SOURCE.glob("*_paths.json"))
    if paths:
        target_dir = out_dir / BUNDLE_NEARSHORE_PATH.rstrip("/")
        target_dir.mkdir()
        for path in paths:
            shutil.copy2(path, target_dir / path.name)
        written[BUNDLE_NEARSHORE_PATH] = sum(p.stat().st_size for p in target_dir.iterdir())


def wrap(fragment: str, *, app_title: str) -> str:
    """Put an `app/` fragment inside a standalone HTML document."""

    return DOCTYPE + "\n" + HEAD.format(app_title=app_title) + "\n" + fragment.rstrip("\n") + TAIL


def thin(forecast: dict, *, step: int = HOUR_STEP) -> dict:
    """Keep every `step`-th forecast hour, by lead time rather than position.

    By `lead_h`, not by index, so a file that is already thinned passes through
    unchanged instead of being thinned again — this runs every cycle and has to
    be idempotent.
    """

    out = dict(forecast)
    out["breaks"] = [
        {**entry, "hours": [h for h in entry["hours"] if h.get("lead_h", 0) % step == 0]}
        for entry in forecast.get("breaks", [])
    ]

    # The tide series is thinned to the hours that survive, by TIMESTAMP rather
    # than by its own position — the two lists are built separately and there is
    # no guarantee they line up. The page looks tide up by timestamp too, so a
    # mismatch here costs bytes rather than correctness; both being keyed the
    # same way is what makes that true.
    kept = {
        h["valid_utc"]
        for entry in out["breaks"]
        for h in entry["hours"]
    }
    out["tide"] = [t for t in forecast.get("tide", []) if t.get("valid_utc") in kept]
    # The buoy series is per hour like the tide, and gets thinned the same way.
    # It was shipping all 169 hours while the page rendered 57, which is the
    # waste this function exists to prevent.
    out["buoy"] = [b for b in forecast.get("buoy", []) if b.get("valid_utc") in kept]
    # `hourly` is left whole: it is already one value an hour for the Wind and
    # Tide cards' charts, which draw every hour, not the picker's every third.
    out["hour_step_h"] = step
    return out


def retire(out_dir: Path) -> int:
    """`.retired`: one retired page per line, for publish-pages.sh to delete.
    A dotfile, so the script's `cp "$BUNDLE"/*` never publishes it."""

    path = Path(out_dir) / ".retired"
    path.write_text("\n".join(RETIRED) + "\n", encoding="utf-8")
    return path.stat().st_size


def docs_page(data_dir: Path = DEFAULT_DATA_DIR, docs: Path = DOCS_SOURCE) -> str:
    """`app/docs.html` as a standalone document: the geometry drawing filled
    from spots.json, and repointed like the page, because its standing-on
    blocks read both payloads.

    Built every time the bundle is, from the same file the forecast reads, so
    the drawing cannot lag the geometry it draws. In BOTH builds (see
    `build_now_only`): index.html links to it, and a link published an hour
    before its target is a broken link for an hour.
    """

    from . import geomviz

    filled = geomviz.render(geomviz.build(data_dir=data_dir), template=docs)
    return wrap(repoint(filled, name=docs.name), app_title="Nado Waves")


def build(
    out_dir: Path,
    *,
    data_dir: Path = DEFAULT_DATA_DIR,
    page: Path = PAGE_SOURCE,
    step: int = HOUR_STEP,
) -> dict[str, int]:
    """Write the bundle. Returns each file's size in bytes."""

    forecast_path = Path(data_dir) / "live" / "forecast.json"
    if not forecast_path.exists():
        raise FileNotFoundError(
            f"{forecast_path} — run `python -m forecast.live` before publishing"
        )

    forecast = json.loads(forecast_path.read_text(encoding="utf-8"))
    if not forecast.get("breaks"):
        raise ValueError(
            "forecast.json carries no breaks — publishing it would put an empty "
            "page in front of readers. Refusing; check the live build first."
        )

    out_dir = Path(out_dir)
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)

    written: dict[str, int] = {}

    index = out_dir / "index.html"
    index.write_text(
        wrap(repoint(page.read_text(encoding="utf-8")), app_title="Nado Waves"),
        encoding="utf-8",
    )
    written["index.html"] = index.stat().st_size

    docs = out_dir / "docs.html"
    docs.write_text(docs_page(data_dir), encoding="utf-8")
    written["docs.html"] = docs.stat().st_size
    written[".retired"] = retire(out_dir)

    payload = out_dir / "forecast.json"
    payload.write_text(
        json.dumps(thin(forecast, step=step), separators=(",", ":")), encoding="utf-8"
    )
    written["forecast.json"] = payload.stat().st_size

    # The observed reading, when there is one. Absent is a normal state: the
    # page falls back to the forecast and says the observation is missing,
    # which is better than publishing a stale "now".
    now_path = Path(data_dir) / "live" / "now.json"
    if now_path.exists():
        payload = out_dir / "now.json"
        payload.write_text(
            json.dumps(json.loads(now_path.read_text(encoding="utf-8")),
                       separators=(",", ":")),
            encoding="utf-8",
        )
        written["now.json"] = payload.stat().st_size

    copy_measured(data_dir, out_dir, written)
    copy_live(HISTORY, data_dir, out_dir, written)
    copy_map(data_dir, out_dir, written)
    copy_quotes(out_dir, written)

    (out_dir / ".nojekyll").write_text("", encoding="utf-8")
    written[".nojekyll"] = 0

    readme = out_dir / "README.md"
    readme.write_text(README, encoding="utf-8")
    written["README.md"] = readme.stat().st_size

    return written


def build_now_only(
    out_dir: Path, *, data_dir: Path = DEFAULT_DATA_DIR, page: Path = PAGE_SOURCE
) -> dict[str, int]:
    """`now.json` AND the page, for the frequent observed-reading job.

    Not the forecast. That is a 70 KB payload rebuilt from a live NOAA fetch
    four times a day, and copying it every ten minutes would leave it
    byte-identical almost every time. `publish-pages.sh` copies only what it is
    given, so the forecast already in the public repository is left exactly as
    the forecast job last wrote it.

    The PAGE is here for a different reason, learned twice. `index.html` and
    `forecast.json` ship together from the forecast job, and `now.json` ships
    from this one, so a change to the page waited for the next forecast cycle
    while the payload it reads went out immediately. BRIEFING §35 is the first
    time that bit: an older-shaped `now.json` met a newer page. On 2026-09-22 it
    bit the other way round, and the countdown code sat unpublished for a
    quarter of an hour while the `next_expected` it needed was already live.

    Publishing the page from both jobs closes it. It is 45 KB of static HTML
    that git sees as unchanged whenever it has not changed, so the cost of
    including it is a hash comparison.
    """

    source = Path(data_dir) / "live" / "now.json"
    if not source.exists():
        raise FileNotFoundError(f"{source} — run `python -m forecast.now` first")

    out_dir = Path(out_dir)
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)

    written: dict[str, int] = {}

    index = out_dir / "index.html"
    index.write_text(
        wrap(repoint(page.read_text(encoding="utf-8")), app_title="Nado Waves"),
        encoding="utf-8",
    )
    written["index.html"] = index.stat().st_size

    docs = out_dir / "docs.html"
    docs.write_text(docs_page(data_dir), encoding="utf-8")
    written["docs.html"] = docs.stat().st_size
    written[".retired"] = retire(out_dir)

    target = out_dir / "now.json"
    target.write_text(
        json.dumps(json.loads(source.read_text(encoding="utf-8")), separators=(",", ":")),
        encoding="utf-8",
    )
    written["now.json"] = target.stat().st_size
    copy_measured(data_dir, out_dir, written)
    copy_map(data_dir, out_dir, written)
    copy_quotes(out_dir, written)
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=REPO_ROOT / "build" / "site")
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--step", type=int, default=HOUR_STEP)
    parser.add_argument("--only-now", action="store_true",
                        help="publish just now.json (the hourly job)")
    args = parser.parse_args(argv)

    try:
        if args.only_now:
            written = build_now_only(args.out, data_dir=args.data_dir)
        else:
            written = build(args.out, data_dir=args.data_dir, step=args.step)
    except (FileNotFoundError, ValueError) as exc:
        print(f"Not published: {exc}")
        return 1

    if args.only_now:
        print(f"Observed reading → {args.out}")
        for name, size in written.items():
            print(f"  {name:16s} {size:>9,} B")
        return 0

    forecast = json.loads((Path(args.data_dir) / "live" / "forecast.json").read_text())
    print(f"Bundle for cycle {forecast.get('cycle_utc')} → {args.out}")
    for name, size in written.items():
        print(f"  {name:16s} {size:>9,} B")
    print(f"\nOne row every {args.step} h, which is what the page renders.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

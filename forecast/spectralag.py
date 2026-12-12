"""How late each buoy's spectra reach the collection: the measurement behind
the swell countdowns on the LIVE tab.

    python -m forecast.spectralag                 # the report, to stdout
    python -m forecast.spectralag --write         # ... into docs/spectra_lag.md

**Re-run this, rather than bracketing by hand, whenever a buoy's countdown
or red looks wrong, or every couple of months as the archive grows.** It
re-measures 46232 (`now.SPECTRA_PUBLISHED_MIN`), 46047 and 46086
(`buoys.PUBLISH_LAG_MIN` / `PUBLISH_LAG_LATE_MIN`) and says what the two
rules below would set each to. Changing a constant is still the owner's call:
the report never edits one.

**The two rules** (owner's call, 2026-12-02, handoff item 38):

- **typical** -- the countdown runs to it -- is the MEDIAN collection run over
  the last 28 days, so a drift moves it;
- **late** -- the card turns red past it -- is the run by which **99%** of
  NDBC-clean stamps have landed over the whole record. It replaced "the worst
  seen", which grows with every week of archive and had reached 155 / 305 /
  345 min, past the point where the card's numbers already go grey
  (`now.STALE_HOURS` on the reading shown), so a card could never turn red.

**Method** (the one the docstrings of `now` and `buoys` record since
2026-09-25, made repeatable):

1. *When a stamp is held.* The spectra files carry no first-seen column, so
   master's commit history is the record. A stamp is held when all FIVE
   component files have it (`transform.load_spectra` joins them and drops a
   partial one); its first commit is the latest of the five components' first
   commits. About 4% complete one collection after their c11 row.
2. *Which run.* Each collection commit belongs to the earliest-started run of
   collect-beach-inputs.yml whose window (start to end + 90 s) holds it and
   that owns no other commit -- a queued backstop run is created before the
   running one ends, so a nearest-run match hands it the wrong commit. A
   `repository_dispatch` run counts at its mark (`now.EXTERNAL_TRIGGER_CRON`);
   a backstop or manual run at its own minute.
3. *Run lag* is that run's time minus the stamp's slot (`buoys.slot` for the
   context buoys: a :10 / :40 stamp counts from the mark it fills), bucketed
   onto the collection mark at or after it -- the deadline it met.
4. *NDBC or the collector.* A stamp is NDBC's only if every scheduled mark
   after its stamp and before the run that caught it had a dispatch run that
   committed; otherwise it is a collector gap, reported with its marks. For
   every stamp past the shipped typical + 30 min, each run in its window is
   also checked for its spectra step's outcome (the run's annotation: "Beach
   inputs collected" or "Did not collect: spectra / bearing-spectra"); a failed
   step makes it a collector gap too.
5. *The fetch is at the mark.* A sample of runs' step timings shows how long
   after the dispatch the spectra steps started, so a drift in the tables can
   be told from a slower runner.

**What it needs.** Master's history back to the earliest station's start,
fetched with a bounded depth -- never unshallow::

    git fetch --depth=9500 origin master     # reached 2026-09-13 on 2026-12-02

(the script says if the depth falls short, and by how much), and `gh` with
read access to the repository's Actions (runs, jobs, check-run annotations).
Works from a session; the API responses are cached under ``--work`` (default
a temporary directory), so a re-run with the same ``--work`` costs only the
newest pages. About 100 run-list pages, a few hundred annotation calls, and
~1 min of `git log -p`.

The pure part (`analyse`, `card`, `late_by_rule`, `typical_by_rule`) takes
plain lists and is tested on synthetic records (`tests/test_spectralag.py`).
"""

from __future__ import annotations

import argparse
import bisect
import json
import math
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path

from collector.common import ISO

from . import buoys, now

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs" / "spectra_lag.md"
REPO = "ptrrdrck/nado-waves"
WORKFLOW = "collect-beach-inputs.yml"
UTC = timezone.utc
COMPONENTS = ("c11", "a1", "a2", "r1", "r2")

#: Where each station's record starts: the first stamp that every collection
#: since has been able to fetch.
#:   46232 -- the external trigger has run every 10 min since 2026-09-25.
#:   46047 -- joined collect-beach-inputs.yml 2026-10-02 20Z (before that it
#:            was collect.yml's, ~100 min behind its stamp: the collector's lag).
#:   46086 -- its wave sensor came back 2026-10-08 03:20Z after twelve days dark.
START = {
    "46232": datetime(2026, 9, 26, tzinfo=UTC),
    "46047": datetime(2026, 10, 2, 20, tzinfo=UTC),
    "46086": datetime(2026, 10, 8, 3, 20, tzinfo=UTC),
}
STATIONS = tuple(START)

#: Stamps newer than this before the run are left out: they may not have
#: landed yet, and counting them would bias the tail short.
SETTLE = timedelta(hours=3)

#: The two rules (module docstring).
LATE_SHARE = 0.99
RECENT = timedelta(days=28)

#: A spell of missing slots at least this long is the buoy being dark, not a
#: late stamp, and is left out of the card's shares (it greys anyway).
DARK = timedelta(hours=6)

#: Which collect-beach-inputs.yml step fetches which station, as its
#: "Did not collect:" annotation names it.
STEP_OF = {"46232": "spectra", "46047": "bearing-spectra", "46086": "bearing-spectra"}


def marks_of(station: str) -> tuple[int, ...]:
    """Minutes past the hour the station stamps on."""

    return now.PUBLISH_MINUTES["swell"] if station == "46232" else buoys.PUBLISH_MINUTES[station]


def shipped(station: str) -> tuple[int, int]:
    """The (typical, late) the page uses today."""

    if station == "46232":
        return now.PUBLISH_LAG_MIN["swell"], now.PUBLISH_LAG_LATE_MIN["swell"]
    return buoys.PUBLISH_LAG_MIN[station], buoys.PUBLISH_LAG_LATE_MIN[station]


def slot_of(station: str, taken: datetime) -> datetime:
    """The mark a stamp fills: `buoys.slot` for the context buoys, as the page
    counts them; 46232's countdown runs from its own stamp (`now`)."""

    return taken if station == "46232" else buoys.slot(taken, marks_of(station))


def collect_minutes() -> tuple[int, ...]:
    return now._collect_minutes()


def mark_floor(t: datetime) -> datetime:
    """The scheduled mark a dispatch created at `t` was sent for."""

    m = t.replace(second=0, microsecond=0)
    minutes = collect_minutes()
    while m.minute not in minutes:
        m -= timedelta(minutes=1)
    return m


def mark_ceil(t: datetime) -> datetime:
    """The first collection mark at or after `t`."""

    return now._mark_at_or_after(t, collect_minutes())


def bucket(slot: datetime, catch: datetime) -> int:
    """Minutes from the slot to the collection mark at or after the catch."""

    return round((mark_ceil(catch) - slot).total_seconds() / 60)


# --------------------------------------------------------------------------
# Records
# --------------------------------------------------------------------------

@dataclass
class Run:
    id: str
    event: str
    conclusion: str
    created: datetime
    started: datetime
    updated: datetime
    commits: list = field(default_factory=list)

    @property
    def at(self) -> datetime:
        """When it fetched, in collection-run time."""

        if self.event == "repository_dispatch":
            return mark_floor(self.created)
        return self.created.replace(second=0, microsecond=0)


@dataclass
class Stamp:
    station: str
    taken: datetime
    slot: datetime
    held: datetime          # first commit holding all five components
    c11: datetime           # first commit holding c11 alone
    run: Run | None
    gaps: list = field(default_factory=list)   # [(mark, why)]

    @property
    def catch(self) -> datetime | None:
        return self.run.at if self.run else None

    @property
    def lag(self) -> int | None:
        return bucket(self.slot, self.catch) if self.run else None

    @property
    def clean(self) -> bool:
        return self.run is not None and not self.gaps

    @property
    def off_minute(self) -> bool:
        return self.taken.minute not in marks_of(self.station)


def match_commits(commits: list[tuple[datetime, str]], runs: list[Run]) -> dict[str, Run]:
    """Each collection commit to the run that made it (module docstring, 2)."""

    runs = sorted(runs, key=lambda r: r.started)
    starts = [r.started for r in runs]
    out = {}
    for t, sha in sorted(commits):
        i = bisect.bisect_right(starts, t) - 1
        cands = []
        while i >= 0 and t - starts[i] < timedelta(hours=1):
            r = runs[i]
            if r.started <= t <= r.updated + timedelta(seconds=90) and not r.commits:
                cands.append(r)
            i -= 1
        if cands:
            r = min(cands, key=lambda r: r.started)
            r.commits.append(t)
            out[sha] = r
    return out


def mark_status(runs: list[Run]) -> dict[datetime, str]:
    """Each scheduled mark that had a dispatch run: "committed", or the
    conclusion of a run that did not commit."""

    out: dict[datetime, str] = {}
    for r in runs:
        if r.event != "repository_dispatch":
            continue
        m = mark_floor(r.created)
        if out.get(m) == "committed":
            continue
        out[m] = "committed" if r.commits else r.conclusion or "no commit"
    return out


def analyse(first: dict, commits: list[tuple[datetime, str]], runs: list[Run],
            step_failed: dict[datetime, set[str]] | None = None,
            end: datetime | None = None) -> list[Stamp]:
    """Every complete stamp from each station's START to `end`.

    `first` maps (station, component, stamp) to (commit time, sha) of the first
    commit adding that row; `commits` are the collection commits; `step_failed`
    maps a run's time to the stations whose spectra step failed in it.
    """

    by_sha = match_commits(commits, runs)
    status = mark_status(runs)
    step_failed = step_failed or {}
    held: dict = defaultdict(dict)
    for (station, comp, stamp), v in first.items():
        held[(station, stamp)][comp] = v
    out = []
    for (station, stamp), comps in held.items():
        if station not in START or len(comps) < len(COMPONENTS):
            continue
        taken = datetime.strptime(stamp, ISO).replace(tzinfo=UTC)
        if taken < START[station] or (end and taken >= end):
            continue
        t, sha = max(comps.values())
        s = Stamp(station, taken, slot_of(station, taken), t, comps["c11"][0], by_sha.get(sha))
        if s.run is not None:
            m = mark_ceil(taken + timedelta(seconds=1))
            while m < s.catch:
                st = status.get(m, "no run")
                if st != "committed":
                    s.gaps.append((m, st))
                m += timedelta(minutes=10)
            for at, stations in step_failed.items():
                if station in stations and taken < at < s.catch:
                    s.gaps.append((at, "spectra step failed"))
        out.append(s)
    return sorted(out, key=lambda s: (s.station, s.taken))


# --------------------------------------------------------------------------
# The two rules, and what the card shows
# --------------------------------------------------------------------------

def late_by_rule(lags: list[int], share: float = LATE_SHARE) -> int | None:
    """The run by which `share` of these stamps had landed."""

    if not lags:
        return None
    lags = sorted(lags)
    return lags[max(0, math.ceil(share * len(lags) - 1e-9) - 1)]


def typical_by_rule(lags: list[int]) -> int | None:
    """The median run (lower median: the earlier run on a tie)."""

    if not lags:
        return None
    lags = sorted(lags)
    return lags[(len(lags) - 1) // 2]


def dark_slots(station: str, stamps: list[Stamp], end: datetime) -> tuple[list, set, list, timedelta]:
    """Every expected slot from START to `end`, and those inside a dark spell."""

    step = timedelta(minutes=60 // len(marks_of(station)))
    t = START[station]
    while t.minute not in marks_of(station):
        t += timedelta(minutes=10)
    slots = []
    while t < end:
        slots.append(t)
        t += step
    filled = {s.slot for s in stamps}
    miss = [s for s in slots if s not in filled]
    spells, cur = [], []
    for s in miss:
        if cur and s - cur[-1] > step:
            spells.append(cur)
            cur = []
        cur.append(s)
    if cur:
        spells.append(cur)
    dark = {s for sp in spells if len(sp) * step >= DARK for s in sp}
    return slots, dark, spells, step


def card(station: str, stamps: list[Stamp], typical: int, late: int, end: datetime,
         since: datetime | None = None, clean_only: bool = False) -> tuple[int, int, int]:
    """(cycles, due, red) as the page's `now.deadline` would have shown them.

    A cycle is a slot. It was due if no stamp filling it or a later slot had
    landed by the collection at or after slot + typical; red likewise at
    slot + late. `clean_only` counts only slots of NDBC-clean stamps; else every
    slot outside a dark spell, collector gaps and skipped stamps included.
    """

    caught = sorted((s.slot, s.catch) for s in stamps if s.run and (s.clean or not clean_only))
    slots, dark, _, _ = dark_slots(station, stamps, end)
    keys = [sl for sl, _ in caught]
    suffix = [None] * (len(caught) + 1)
    for i in range(len(caught) - 1, -1, -1):
        c = caught[i][1]
        suffix[i] = c if suffix[i + 1] is None or c < suffix[i + 1] else suffix[i + 1]
    held = set(keys)
    n = due = red = 0
    for s in slots:
        if s in dark or (since and s < since) or (clean_only and s not in held):
            continue
        n += 1
        best = suffix[bisect.bisect_left(keys, s)]
        if best is None or best > mark_ceil(s + timedelta(minutes=typical)):
            due += 1
        if best is None or best > mark_ceil(s + timedelta(minutes=late)):
            red += 1
    return n, due, red


# --------------------------------------------------------------------------
# Reading the record (git and the Actions API)
# --------------------------------------------------------------------------

def _git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True,
                          capture_output=True, text=True).stdout


def _gh(path: str) -> str:
    for attempt in range(3):
        p = subprocess.run(["gh", "api", path], capture_output=True, text=True)
        if p.returncode == 0:
            return p.stdout
    raise RuntimeError(f"gh api {path}: {p.stderr.strip()}")


def _ts(s: str) -> datetime:
    return datetime.strptime(s, ISO).replace(tzinfo=UTC)


def read_git(rev: str, since: datetime) -> tuple[dict, list]:
    """First commit adding each spectra row, and the collection commits."""

    oldest = _git("log", rev, "--format=%cI", "--reverse", "--max-parents=1").split("\n", 1)[0]
    if not oldest or datetime.fromisoformat(oldest) > since:
        short = (datetime.fromisoformat(oldest) - since).days + 2 if oldest else 90
        depth = int(_git("rev-list", "--count", rev).strip())
        raise SystemExit(
            f"{rev}'s history starts {oldest or '?'}, after {since:%Y-%m-%d}: {short} days short. "
            f"Fetch more with a bounded depth (~200 commits a day; {depth} held now):\n"
            f"    git fetch --depth={depth + 200 * short} origin master\n"
            f"Never --unshallow.")
    paths = [f"data/spectra/{s}" for s in STATIONS]
    p = subprocess.Popen(
        ["git", "-C", str(ROOT), "log", rev, "--no-merges", "--format=@@%H %ct %s", "-p",
         "--unified=0", "--no-renames", f"--since={since:%Y-%m-%d}", "--", *paths],
        stdout=subprocess.PIPE, text=True, errors="replace")
    first: dict = {}
    sha = ct = path = None
    for line in p.stdout:
        if line.startswith("@@") and line[2:3] != " ":
            sha, t, _ = line[2:].split(" ", 2)
            ct = datetime.fromtimestamp(int(t), UTC)
        elif line.startswith("+++ "):
            f = line[4:].strip()
            path = f[2:] if f.startswith("b/") else None
        elif path and line.startswith("+") and line[1:3] == "20":
            parts = path.split("/")
            comp = parts[3][:-4]
            if comp in COMPONENTS:
                k = (parts[2], comp, line[1:21])
                if k not in first or ct < first[k][0]:
                    first[k] = (ct, sha)
    p.wait()
    commits = []
    for line in _git("log", rev, "--no-merges", "--format=%H %ct %s",
                     f"--since={since:%Y-%m-%d}").splitlines():
        h, t, subj = line.split(" ", 2)
        if "archive beach inputs" in subj:
            commits.append((datetime.fromtimestamp(int(t), UTC), h))
    return first, commits


def read_runs(work: Path, since: datetime) -> list[Run]:
    """collect-beach-inputs.yml's completed runs back to `since`, cached."""

    cache = work / "runs.json"
    rows = {r[0]: r for r in json.loads(cache.read_text())} if cache.exists() else {}
    page = 1
    while True:
        got = json.loads(_gh(f"repos/{REPO}/actions/workflows/{WORKFLOW}/runs"
                             f"?per_page=100&page={page}"))["workflow_runs"]
        new = 0
        for r in got:
            if r["status"] != "completed":
                continue
            new += r["id"] not in rows
            rows[str(r["id"])] = [str(r["id"]), r["event"], r["conclusion"] or "",
                                  r["created_at"], r["run_started_at"], r["updated_at"]]
        oldest = min((r["created_at"] for r in got), default=None)
        if not got or _ts(oldest) < since or (new == 0 and page > 1):
            break
        page += 1
    cache.write_text(json.dumps(list(rows.values())))
    return [Run(i, e, c, _ts(a), _ts(b), _ts(u)) for i, e, c, a, b, u in rows.values()
            if _ts(a) >= since - timedelta(hours=1)]


def _annotations(work: Path, run_id: str) -> str:
    f = work / "annotations" / f"{run_id}.txt"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        jobs = json.loads(_gh(f"repos/{REPO}/actions/runs/{run_id}/jobs"))["jobs"]
        text = ""
        for j in jobs:
            for a in json.loads(_gh(f"repos/{REPO}/check-runs/{j['id']}/annotations")):
                text += f"{a.get('title') or ''}\t{a.get('message') or ''}\n"
        f.write_text(text or "\n")
    return f.read_text()


def step_failures(work: Path, stamps: list[Stamp], runs: list[Run]) -> tuple[dict, int]:
    """Read the spectra steps' outcome in every run inside a late stamp's
    window (module docstring, 4): {run time: stations whose step failed}."""

    windows = [(s.taken, s.catch, s.station) for s in stamps
               if s.clean and s.lag > shipped(s.station)[0] + 30]
    inside = [r for r in runs if any(a < r.at <= c for a, c, _ in windows)]
    with ThreadPoolExecutor(max_workers=8) as pool:
        texts = dict(zip((r.id for r in inside), pool.map(lambda r: _annotations(work, r.id), inside)))
    checked, failed = set(), defaultdict(set)
    for r in inside:
        checked.add(r.id)
        for line in texts[r.id].splitlines():
            if line.startswith("Beach inputs incomplete"):
                missing = line.split("Did not collect:", 1)[-1].split(".")[0].split()
                for station, step in STEP_OF.items():
                    if step in missing:
                        failed[r.at].add(station)
    return dict(failed), len(checked)


def fetch_timing(work: Path, runs: list[Run], n: int = 40) -> list[tuple[datetime, float]]:
    """Seconds from dispatch to the context-buoy spectra step's start, on `n`
    dispatch runs spread over the record."""

    disp = sorted((r for r in runs if r.event == "repository_dispatch"), key=lambda r: r.created)
    out = []
    for r in disp[:: max(1, len(disp) // n)]:
        f = work / "jobs" / f"{r.id}.json"
        if not f.exists():
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(_gh(f"repos/{REPO}/actions/runs/{r.id}/jobs"))
        for j in json.loads(f.read_text())["jobs"]:
            for st in j.get("steps") or []:
                if "46047" in st["name"] and st.get("started_at"):
                    out.append((r.created, (_ts(st["started_at"]) - r.created).total_seconds()))
    return out


# --------------------------------------------------------------------------
# The report
# --------------------------------------------------------------------------

def _pct(n: int, d: int) -> str:
    return f"{100 * n / d:.1f}%" if d else "–"


def _week(t: datetime) -> datetime:
    t = t.replace(hour=0, minute=0, second=0, microsecond=0)
    return t - timedelta(days=t.weekday())


def report(stamps: list[Stamp], runs: list[Run], end: datetime, *, checked: int,
           step_failed: dict, timing: list, made: datetime) -> str:
    recent = end - RECENT
    L = ["# Spectra lag: 46232, 46047, 46086", "",
         f"Generated by `python -m forecast.spectralag --write` on {made:%Y-%m-%d %H:%MZ}; the "
         "method and the two rules are in the module's docstring. Reports, never edits: "
         "changing a constant is the owner's call.", "",
         "Run lags are in collection-run time: minutes from the slot a stamp fills to the "
         "collection that first held all five of its components, on the marks of "
         f"`EXTERNAL_TRIGGER_CRON` (`{now.EXTERNAL_TRIGGER_CRON}`). Only NDBC-clean stamps "
         "count: every scheduled collection between the stamp and its first commit ran and "
         "committed, and none of its spectra steps failed. "
         f"Stamps newer than {end:%Y-%m-%d %H:%MZ} are left out.", ""]

    L += ["## Against the shipped figures", "",
          "| buoy | record from | shipped (typical / late) | median run, last 28 d "
          "| 99% run, whole record | 99% run, last 28 d | due, shipped | red, shipped "
          "| red at the rules' figures |",
          "|---|---|---|---|---|---|---|---|---|"]
    rules = {}
    for st in STATIONS:
        rows = [s for s in stamps if s.station == st]
        clean = [s for s in rows if s.clean]
        lags = [s.lag for s in clean]
        rec = [s.lag for s in clean if s.slot >= recent]
        t, l = shipped(st)
        typ, late = typical_by_rule(rec), late_by_rule(lags)
        rules[st] = (typ, late)
        n, du, re_ = card(st, rows, t, l, end, clean_only=True)
        _, _, re2 = card(st, rows, typ or t, late or l, end, clean_only=True)
        flag = lambda v, s: f"**{v}**" if v is not None and v != s else str(v)
        L.append(f"| {st} | {START[st]:%m-%d %H:%MZ} | {t} / {l} | {flag(typ, t)} "
                 f"| {flag(late, l)} | {late_by_rule(rec)} | {_pct(du, n)} | {_pct(re_, n)} "
                 f"| {_pct(re2, n)} |")
    L += ["", "A bold figure differs from the shipped one. \"Due\" is the share of "
          "NDBC-clean stamps not landed by the typical's collection (the card said due); "
          "\"red\" the share not landed by the late figure's (`now.deadline`'s arithmetic: "
          "slot + lag, up to the next mark).", ""]

    for st in STATIONS:
        rows = [s for s in stamps if s.station == st]
        clean = [s for s in rows if s.clean]
        gap = [s for s in rows if s.run and s.gaps]
        lags = Counter(s.lag for s in clean)
        N = len(clean)
        L += [f"## {st}", "",
              f"{len(rows)} stamps: {N} NDBC-clean, {len(gap)} collector gaps, "
              f"{sum(1 for s in rows if not s.run)} with no run matched. "
              f"{sum(s.off_minute for s in rows)} off the buoy's minutes, counted from the mark "
              f"they fill. {sum(1 for s in rows if (s.held - s.c11) > timedelta(minutes=1))} "
              "completed after their c11 row.", "",
              "| run | stamps | share | cumulative |", "|---|---|---|---|"]
        cum = 0
        for k in sorted(lags):
            cum += lags[k]
            L.append(f"| H+{k} | {lags[k]} | {_pct(lags[k], N)} | {_pct(cum, N)} |")
        cols = sorted({5, 15, 25, 35, 45, 55, 65, 85, 115, *shipped(st), *rules[st]} - {None})
        cols = [c for c in cols if c % 10 == 5][:10]
        L += ["", "By week (Monday-starting, by slot): the share landed by each run.", "",
              "| week of | n | " + " | ".join(f"≤{c}" for c in cols) + " | median | worst |",
              "|---|---|" + "---|" * (len(cols) + 2)]
        weeks = defaultdict(list)
        for s in clean:
            weeks[_week(s.slot)].append(s.lag)
        groups = [(f"{w:%m-%d}", v) for w, v in sorted(weeks.items())]
        groups += [("all", [s.lag for s in clean]),
                   ("last 28 d", [s.lag for s in clean if s.slot >= recent])]
        for name, xs in groups:
            if not xs:
                continue
            xs = sorted(xs)
            L.append(f"| {name} | {len(xs)} | "
                     + " | ".join(f"{100 * sum(x <= c for x in xs) / len(xs):.1f}" for c in cols)
                     + f" | {typical_by_rule(xs)} | {xs[-1]} |")
        worst = sorted(clean, key=lambda s: -s.lag)[:6]
        L += ["", "Latest NDBC-clean stamps: " + ", ".join(
            f"{s.taken:%m-%d %H:%M} (H+{s.lag})" for s in worst) + "."]
        off = [s.lag for s in clean if s.off_minute and s.slot >= recent]
        on = [s.lag for s in clean if not s.off_minute and s.slot >= recent]
        if off:
            L.append(f"Last 28 d, from the mark they fill: off-minute stamps median H+"
                     f"{typical_by_rule(off)}, earliest H+{min(off)} (n = {len(off)}); "
                     f"on-minute median H+{typical_by_rule(on)}, earliest H+{min(on)} "
                     f"(n = {len(on)}).")
        slots, dark, spells, step = dark_slots(st, rows, end)
        long_ = [sp for sp in spells if len(sp) * step >= DARK]
        short = [sp for sp in spells if len(sp) * step < DARK]
        L.append(f"Slots without a stamp: {sum(map(len, long_))} in {len(long_)} dark spells of "
                 f"{DARK.seconds // 3600} h or more"
                 + (" (" + "; ".join(f"{sp[0]:%m-%d %H:%M} – {sp[-1]:%m-%d %H:%M}"
                                     for sp in long_) + ")" if long_ else "")
                 + f", {sum(map(len, short))} in {len(short)} short skips.")
        n2, du2, re2 = card(st, rows, *shipped(st), end)
        L.append(f"Every slot as the card showed it (collector gaps and skips included, dark "
                 f"spells out), at the shipped figures: due {_pct(du2, n2)}, red {_pct(re2, n2)} "
                 f"of {n2}.")
        gl = Counter(s.lag for s in gap)
        L += ["", "Collector-gap stamps, by the run that caught them: "
              + (", ".join(f"H+{k} {v}" for k, v in sorted(gl.items())) or "none") + ".", ""]

    status = mark_status(runs)
    first = min(START.values())
    t = mark_ceil(first)
    marks = []
    while t < end:
        marks.append(t)
        t += timedelta(minutes=10)
    missing = [(m, status.get(m, "no run")) for m in marks if status.get(m) != "committed"]
    why = Counter(w for _, w in missing)
    L += ["## Collector gaps", "",
          f"{len(marks) - len(missing)} of {len(marks)} scheduled marks from "
          f"{marks[0]:%m-%d %H:%M} to {marks[-1]:%m-%d %H:%M} ran and committed "
          f"({_pct(len(marks) - len(missing), len(marks))}). Not: "
          + ", ".join(f"{v} {k}" for k, v in why.most_common()) + ". \"success\" ran and had "
          "nothing to commit, often just after a backstop run committed; the rule counts it as "
          "a gap all the same, which only sets more stamps aside.", "",
          f"Spectra steps checked in {checked} runs inside late stamps' windows; failed in "
          f"{sum(len(v) for v in step_failed.values())}: "
          + (", ".join(f"{t:%m-%d %H:%M} ({', '.join(sorted(v))})"
                       for t, v in sorted(step_failed.items())) or "none") + ".", "",
          "Each mark that did not commit, by day (UTC); no note = ran successfully, nothing "
          "committed:", "", "```"]
    days = defaultdict(list)
    for m, w in missing:
        days[m.date()].append(f"{m:%H:%M}" + ("" if w == "success" else f" {w}"))
    L += [f"{d:%m-%d} " + ", ".join(v) for d, v in sorted(days.items())]
    L += ["```", ""]

    if timing:
        by = defaultdict(list)
        for t, sec in timing:
            by[t.strftime("%Y-%m")].append(sec)
        L += ["## The fetch is at the mark", "",
              "Seconds from dispatch to the 46047 / 46086 spectra step's start, on a sample of "
              "dispatch runs (by month: min – max, n): "
              + "; ".join(f"{k} {min(v):.0f}–{max(v):.0f} s ({len(v)})"
                          for k, v in sorted(by.items())) + ". "
              "A drift in the tables above is NDBC's unless this moves.", ""]
    return "\n".join(L)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--write", action="store_true", help=f"write {DOC.relative_to(ROOT)}")
    parser.add_argument("--rev", default="origin/master", help="history to read (default origin/master)")
    parser.add_argument("--work", type=Path, default=None,
                        help="cache for the Actions API responses (default: a temporary directory)")
    parser.add_argument("--timing-sample", type=int, default=40)
    args = parser.parse_args(argv)

    work = args.work or Path(tempfile.mkdtemp(prefix="spectralag-"))
    work.mkdir(parents=True, exist_ok=True)
    made = datetime.now(UTC)
    since = min(START.values())
    first, commits = read_git(args.rev, since - timedelta(days=1))
    tip = max(t for t, _ in commits)
    end = (tip - SETTLE).replace(minute=0, second=0, microsecond=0)
    read = read_runs(work, since - timedelta(days=1))
    fresh = lambda: [Run(r.id, r.event, r.conclusion, r.created, r.started, r.updated) for r in read]
    runs = fresh()
    stamps = analyse(first, commits, runs, end=end)
    failed, checked = step_failures(work, stamps, runs)
    runs = fresh()   # analyse records each run's commit on it: start clean
    stamps = analyse(first, commits, runs, failed, end=end)
    timing = fetch_timing(work, runs, args.timing_sample) if args.timing_sample else []
    text = report(stamps, runs, end, checked=checked, step_failed=failed, timing=timing, made=made)
    if args.write:
        DOC.write_text(text + "\n")
        print(f"wrote {DOC.relative_to(ROOT)} (cache: {work})")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())

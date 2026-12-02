"""`forecast.spectralag`: the re-runnable bracketing behind the swell lags.

The pure part only, on synthetic records -- the real record needs master's
history and the Actions API, which a test must not.
"""

from datetime import datetime, timedelta, timezone

from forecast import buoys, now
from forecast import spectralag as sl

UTC = timezone.utc
T0 = datetime(2026, 10, 10, 0, 0, tzinfo=UTC)


def run(i, at, *, event="repository_dispatch", secs=120, created=None, conclusion="success"):
    created = created or at + timedelta(seconds=6)
    return sl.Run(str(i), event, conclusion, created, created, created + timedelta(seconds=secs))


def held_at(station, stamp, commit_t, sha, comps=sl.COMPONENTS):
    key = stamp.strftime("%Y-%m-%dT%H:%M:%SZ")
    return {(station, c, key): (commit_t, sha) for c in comps}


def every_mark(start, n, skip=()):
    """Dispatch runs on every collection mark from `start`, each committing
    ~60 s in, except the marks in `skip` (ran, nothing committed)."""

    runs, commits = [], []
    t = sl.mark_ceil(start)
    for i in range(n):
        runs.append(run(i, t))
        if t not in skip:
            commits.append((t + timedelta(seconds=60), f"c{i}"))
        t += timedelta(minutes=10)
    return runs, commits


def sha_at(commits, mark):
    return next(s for t, s in commits if sl.mark_floor(t) == mark)


class TestTheBracket:
    def test_a_stamp_lands_in_the_run_that_first_held_all_five_components(self):
        runs, commits = every_mark(T0, 6)
        h15, h25 = T0 + timedelta(minutes=15), T0 + timedelta(minutes=25)
        first = held_at("46232", T0, h15 + timedelta(seconds=60), sha_at(commits, h15),
                        comps=("c11", "a1", "a2", "r1"))
        first.update(held_at("46232", T0, h25 + timedelta(seconds=60), sha_at(commits, h25),
                             comps=("r2",)))
        (s,) = sl.analyse(first, commits, runs)
        assert s.lag == 25 and s.clean
        assert s.held - s.c11 == timedelta(minutes=10)

    def test_a_partial_stamp_is_not_held(self):
        runs, commits = every_mark(T0, 3)
        h = T0 + timedelta(minutes=15)
        first = held_at("46232", T0, h, sha_at(commits, h), comps=("c11", "a1"))
        assert sl.analyse(first, commits, runs) == []

    def test_a_missed_collection_before_the_catch_is_the_collectors(self):
        skip = {T0 + timedelta(minutes=15)}
        runs, commits = every_mark(T0, 6, skip=skip)
        h = T0 + timedelta(minutes=25)
        (s,) = sl.analyse(held_at("46232", T0, h + timedelta(minutes=1), sha_at(commits, h)),
                          commits, runs)
        assert not s.clean
        assert s.gaps == [(T0 + timedelta(minutes=15), "success")]

    def test_a_failed_spectra_step_is_the_collectors_for_its_station_only(self):
        runs, commits = every_mark(T0, 8)
        h = T0 + timedelta(minutes=45)
        first = held_at("46232", T0, h + timedelta(minutes=1), sha_at(commits, h))
        failed = {T0 + timedelta(minutes=25): {"46047"}}
        (s,) = sl.analyse(first, commits, runs, failed)
        assert s.clean
        runs, _ = every_mark(T0, 8)
        (s,) = sl.analyse(first, commits, runs, {T0 + timedelta(minutes=25): {"46232"}})
        assert s.gaps == [(T0 + timedelta(minutes=25), "spectra step failed")]

    def test_a_queued_backstop_run_does_not_take_the_dispatch_runs_commit(self):
        """Measured 2026-11-25 12:15: the backstop was created at 12:18:37 while
        the dispatch run (12:15:11 – 12:19:54) was still running; it committed
        at 12:19:43. A nearest-start match gave the commit to the backstop."""

        h = T0 + timedelta(minutes=15)
        dispatch = run(1, h, secs=283)
        backstop = run(2, h, event="schedule", created=h + timedelta(minutes=3, seconds=37),
                       secs=315)
        commit = (h + timedelta(minutes=4, seconds=43), "x")
        got = sl.match_commits([commit], [dispatch, backstop])
        assert got["x"] is dispatch
        assert sl.mark_status([dispatch, backstop])[h] == "committed"

    def test_a_backstop_catch_counts_at_the_next_mark(self):
        runs, commits = every_mark(T0, 3)
        b = run(9, T0, event="schedule", created=T0 + timedelta(minutes=16, seconds=30), secs=60)
        runs.append(b)
        bt = T0 + timedelta(minutes=17)
        commits.append((bt, "b"))
        (s,) = sl.analyse(held_at("46232", T0, bt, "b"), commits, runs)
        assert s.catch == T0 + timedelta(minutes=16) and s.lag == 25

    def test_an_off_minute_stamp_counts_from_the_mark_it_fills(self):
        taken = T0 + timedelta(minutes=40)               # 46047 stamps :20 / :50
        assert sl.slot_of("46047", taken) == buoys.slot(taken, buoys.PUBLISH_MINUTES["46047"])
        assert sl.slot_of("46047", taken) == T0 + timedelta(minutes=50)
        runs, commits = every_mark(T0, 12)
        h = T0 + timedelta(minutes=85)
        (s,) = sl.analyse(held_at("46047", taken, h + timedelta(minutes=1), sha_at(commits, h)),
                          commits, runs)
        assert s.off_minute and s.lag == 35


class TestTheRules:
    def test_late_is_the_run_by_which_99_percent_landed(self):
        assert sl.late_by_rule([15] * 99 + [155]) == 15
        assert sl.late_by_rule([15] * 98 + [45, 155]) == 45
        assert sl.late_by_rule([15] * 197 + [55, 65, 305]) == 55
        assert sl.late_by_rule([]) is None

    def test_typical_is_the_median_run(self):
        assert sl.typical_by_rule([25, 35, 35, 45]) == 35
        assert sl.typical_by_rule([15, 25]) == 15

    def test_the_shipped_figures_sit_on_the_rules_own_grid(self):
        """Every typical and late the page ships rounds to a collection run
        that the report can name: slot + lag lands on, or just before, a mark."""

        for st in sl.STATIONS:
            for lag in sl.shipped(st):
                slot = datetime(2026, 10, 10, 0, sl.marks_of(st)[0], tzinfo=UTC)
                assert sl.bucket(slot, slot + timedelta(minutes=lag)) - lag < 10

    def test_the_card_is_due_and_red_by_the_pages_own_deadline(self):
        runs, commits = every_mark(T0 - timedelta(hours=1), 40)
        first = {}
        for k, lag in enumerate((15, 25, 65)):
            stamp = T0 + timedelta(hours=k)
            h = stamp + timedelta(minutes=lag)
            first.update(held_at("46232", stamp, h + timedelta(minutes=1), sha_at(commits, h)))
        stamps = sl.analyse(first, commits, runs)
        assert [s.lag for s in stamps] == [15, 25, 65]
        start = sl.START["46232"]
        try:
            sl.START["46232"] = T0
            n, due, red = sl.card("46232", stamps, 15, 55, T0 + timedelta(hours=3),
                                  clean_only=True)
        finally:
            sl.START["46232"] = start
        assert (n, due, red) == (3, 2, 1)
        # The red one, by now.deadline from the reading before it: the 02:00
        # stamp is due red at 02:55, and it landed in the 03:05 run.
        assert now.deadline("2026-10-10T01:00:00Z", (0,), 55) == "2026-10-10T02:55:00Z"
        assert stamps[2].catch == T0 + timedelta(hours=3, minutes=5)


def test_the_lag_constants_say_where_they_are_re_measured():
    """Discoverable when the time comes: both modules holding the figures name
    the report that re-measures them."""

    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    for name in ("now.py", "buoys.py"):
        assert "forecast.spectralag" in (root / "forecast" / name).read_text(), name

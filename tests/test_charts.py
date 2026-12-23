"""The Charts card's research features (owner's picks, 2026-12-21 to -23; ported
from mocks/charts_lab): the range menus, long views, standouts, the overview
strip, how far ahead, and the archives behind them.

The page's own code, run in Node, as in `test_app_surface`. What a drag feels
like is not something these can see: it was measured in a browser
(docs/design/app_surface.md, "The charts' whole archive").
"""

from __future__ import annotations

import json

import pytest

import test_app_surface as surface
from test_app_surface import SOURCE


def run(script, tz="America/Los_Angeles"):
    return surface.TestTheWeekChart()._run(script, tz)


def fc(script, tz="America/Los_Angeles"):
    return run(surface.TestTheForecastCharts.FIXTURE + script, tz)


def lifted(name):
    start = SOURCE.index(name)
    return SOURCE[start:SOURCE.index("\n}\n", start) + 2]


#: `n` hours of LIVE heights from a list or a function of the hour.
def live(values, n):
    return (f"const V = {values}; SERIES = {{station: '46232', generated_utc: 'x', steps: Array.from({{length: {n}}}, (_, k) =>"
            " { const v = typeof V === 'function' ? V(k) : V[k]; return v == null ? gap(k) : hour(k, v); })};\n"
            "const K = chartKey(chartList()[0]), steps = chartSteps(K), spec = specFor(K, steps);\n")


class TestTheRangeMenus:
    """`Ranges` knows only how many days a month holds at each hour."""

    COVER = ("const m = (n) => Array(24).fill(n);\n"
             "const cat = Ranges.catalog({'2024-12': m(31), '2025-01': m(30), '2025-02': m(28), '2025-05': m(1),"
             " '2025-12': m(31), '2026-01': m(29), '2026-12': m(1)});\n")

    def test_a_winter_runs_over_new_year_and_is_named_for_both(self):
        got = run(self.COVER + "console.log(JSON.stringify(cat.periods.get('winter').years));"
                  "console.log(JSON.stringify(cat.periods.get('winter').every));")
        years = json.loads(got[0])
        assert [(o["y"], o["label"], o["days"]) for o in years] == [(2026, "2026–27", 1), (2025, "2025–26", 60), (2024, "2024–25", 89)]
        assert json.loads(got[1]) == {"n": 3, "days": 150}

    def test_a_day_at_an_archives_edge_is_no_month_but_the_month_under_way_is(self):
        got = run(self.COVER + "console.log(cat.periods.has('m5'), cat.periods.get('m12').years.map((o) => o.y).join());")
        assert got == ["false 2026,2025,2024"]

    def test_a_choice_the_archive_lost_settles_on_one_it_has(self):
        got = run(self.COVER + "const s = (p, y) => JSON.stringify(Ranges.settle({p, y}, cat));\n"
                  "console.log(s('m1', 2025), s('m1', 2019), s('m7', 2025), s('m2', 'every'));")
        assert got == ['{"p":"m1","y":2025} {"p":"m1","y":2026} {"p":"last-31","y":null} {"p":"m2","y":2025}']

    @pytest.mark.parametrize("tz", ["America/Los_Angeles", "Europe/London"])
    def test_a_month_begins_at_san_diegos_midnight_wherever_it_is_read(self, tz):
        got = run("const k = Ranges.keep({p: 'm12', y: 2026}, 0), at = (s) => k(Date.parse(s));\n"
                  "console.log(at('2026-12-01T07:00:00Z'), at('2026-12-01T08:00:00Z'), at('2027-01-01T07:00:00Z'), at('2027-01-01T08:00:00Z'));\n"
                  "const w = Ranges.keep({p: 'winter', y: 2025}, 0);\n"
                  "console.log(w(Date.parse('2026-02-10T20:00:00Z')), w(Date.parse('2025-02-10T20:00:00Z')));", tz)
        assert got == ["false true true false", "true false"]

    def test_the_last_7_days_are_168_hours(self):
        got = run("const N = Date.parse('2026-12-23T16:00:00Z'), k = Ranges.keep({p: 'last-7', y: null}, N);\n"
                  "console.log(Array.from({length: 400}, (_, i) => k(N - i * 3600000)).filter(Boolean).length, k(N + 3600000));")
        assert got == ["168 false"]


class TestLongViews:
    def test_the_step_grows_with_the_dates_shown(self):
        got = run(live("() => 1", 100) + "const u = (days) => longUnit(spec, steps, days * 24, 310);\n"
                  "console.log(u(7), u(30), u(41), u(42), u(150), u(160), u(1000), u(2100));")
        assert got == ["null null null day day week week month"]

    def test_a_days_step_is_san_diegos_day_through_a_clock_change(self):
        """Nov 1, 2026 is 25 hours long there; the stamps start at 5 PM."""

        for tz in ("America/Los_Angeles", "Asia/Tokyo"):
            got = run(live("(k) => 1 + k / 10000", 24 * 45) + "const L = longBins(spec, steps, 'day');\n"
                      "const b = L.bins[43];\n"
                      "console.log(L.bins[0].n, L.bins[1].n, b.n, steps[b.i0].valid_utc, L.bins[44].n);", tz)
            assert got == ["7 24 25 2026-11-01T07:00:00Z 24"], tz

    def test_the_band_is_the_lowest_to_the_highest_and_the_line_the_median(self):
        got = run(live("(k) => (k === 10 ? 9 : k === 12 ? null : 1 + (k % 4) / 10)", 200)
                  + "const b = longBins(spec, steps, 'day').bins[1];\n"
                  "console.log(b.lo, b.hi, b.iHi, b.mid.toFixed(2), b.n, b.due);")
        assert got == ["1 9 10 1.20 23 24"]


class TestStandouts:
    OPEN = "standOf(K).open = true; const pick = (a, z) => standouts(K, spec, steps, {v0: a, v1: z});\n"

    def test_one_storm_is_one_row_and_the_biggest_comes_first(self):
        """Two peaks nine hours apart are one storm in a month's dates, where
        moments stand 72 h apart."""

        peaks = "(k) => ({100: 3, 109: 2.9, 300: 2.5, 500: 4}[k] || 1 + (k % 7) / 1000)"
        got = run(live(peaks, 720) + self.OPEN + "console.log(pick(0, 719).list.slice(0, 3).map((x) => `${x.i}:${x.v}`).join());")
        assert got == ["500:4,100:3,300:2.5"]

    def test_five_at_most_and_the_missing_hours_are_counted(self):
        got = run(live("(k) => (k === 7 || k === 9 ? null : 1 + Math.sin(k / 9))", 720) + self.OPEN
                  + "const S = pick(0, 719); console.log(S.list.length, S.missing);")
        assert got == ["5 2"]

    def test_the_edge_of_the_dates_makes_no_peak(self):
        """A slope still rising past the edge is not a moment of its own; only
        the biggest hour in view is always listed."""

        got = run(live("(k) => (k < 200 ? 2 - Math.abs(k - 60) / 100 : 1 + k / 1000)", 720) + self.OPEN
                  + "console.log(pick(0, 400).list.map((x) => x.i).join(), '|', pick(210, 400).list.map((x) => x.i).join());")
        assert got == ["60 | 400"]

    def test_on_forecast_the_forecasts_and_the_readings_are_two_lists(self):
        got = fc("CHART_OPEN = true; const K = chartKey(chartList('fc')[0]), steps = chartSteps(K), spec = specFor(K, steps);\n"
                 "console.log(spec.ends.map((e) => e.slice(0, 2).join(':')).join('|'));")
        assert got == ["hi:Biggest forecast|obs:Biggest observed"]

    def test_going_to_one_and_back_returns_the_dates(self):
        got = run(live("(k) => ({500: 4, 900: 3}[k] || 1)", 1200) + self.OPEN
                  + "setChartView(steps, 0, 1000, K); const w = JSON.stringify(winOf(K));\n"
                  "standGo(K, steps[500].valid_utc); const v = chartView(steps, K);\n"
                  "console.log(v.v0 < 500 && v.v1 > 500, Math.round(v.v1 - v.v0), CHART_AT === steps[500].valid_utc);\n"
                  "standGo(K, null); console.log(JSON.stringify(winOf(K)) === w, CHART_AT);")
        assert got == ["true 168 true", "true null"]


class TestTheStrip:
    def test_its_box_is_the_dates_shown_exactly_however_few(self):
        """Owner, 2026-12-23: a box held wider than its dates was confusing.
        What a finger holds stands apart, under the strip."""

        got = run(live("() => 1", 6000)
                  + "for (const [a, z] of [[3000, 3012], [1000, 4000], [0, 5999]]) { const g = overBox(K, steps, {v0: a, v1: z}), X = overX(K, steps);\n"
                  "  console.log(g.x0 === X(a), g.x1 === X(z), g.k1 - g.k0 >= OVER.sep - 1e-6, g.k0 <= g.x0 && g.k1 >= g.x1); }")
        assert got == ["true true true true"] * 3

    def test_the_knobs_stay_on_the_strip_at_either_end(self):
        got = run(live("() => 1", 6000)
                  + "for (const a of [0, 5987]) { const g = overBox(K, steps, {v0: a, v1: a + 12}); console.log(g.k0 >= g.l - 1e-6, g.k1 <= g.w - g.r + 1e-6); }")
        assert got == ["true true"] * 2

    #: A drag of `part` by `dx` px from hours a to z, as `overSet` is given it.
    DRAG = ("const drag = (part, a, z, dx) => { const v = {v0: a, v1: z}, g = overBox(K, steps, v), t0 = Date.parse(steps[0].valid_utc);\n"
            "  setChartView(steps, a, z, K); const off = part === 'from' ? g.k0 - g.x0 : part === 'to' ? g.k1 - g.x1 : 0;\n"
            "  overSet({key: K, part, off, off0: off, x0: 0, x: dx, k: 1, g, from: t0 + a * 3600000, to: t0 + z * 3600000});\n"
            "  const n = chartView(steps, K); return [Math.round(n.v0), Math.round(n.v1)]; };\n")

    def test_the_strip_moves_the_dates_and_a_knob_changes_one_edge(self):
        got = run(live("() => 1", 6000) + self.DRAG
                  + "const px = 1000 / (5999 / overBox(K, steps, {v0: 0, v1: 1}).run);\n"
                  "console.log(drag('move', 2000, 4000, px).join(), drag('from', 2000, 4000, px).join(), drag('to', 2000, 4000, -px).join());")
        assert got == ["3000,5000 3000,4000 2000,3000"]

    def test_the_dates_never_leave_the_archive_or_close_up(self):
        got = run(live("() => 1", 6000) + self.DRAG
                  + "console.log(drag('move', 2000, 4000, 9999).join(), drag('move', 2000, 4000, -9999).join());\n"
                  "const f = drag('from', 2000, 4000, 9999), t = drag('to', 2000, 4000, -9999), least = CHART_MIN(steps);\n"
                  "console.log(f[1] === 4000 && f[1] - f[0] === least, t[0] === 2000 && t[1] - t[0] === least);")
        assert got == ["3999,5999 0,2000", "true true"]

    def test_a_short_record_has_none(self):
        assert run(live("() => 1", 40) + "console.log(overviewStrip(K, spec, steps, chartView(steps, K)) === '');") == ["true"]


class TestDragsAndTheRestOfThePage:
    def test_changes_inside_a_chart_refit_nothing(self):
        start = SOURCE.index("const pastCharts = ")
        got = run(SOURCE[start:SOURCE.index("\n};\n", start) + 3]
                  + "\nlet n = 0; const f = pastCharts(() => { n += 1; });\n"
                  "const inside = {target: {closest: (s) => s === '.chart-body'}}, outside = {target: {closest: () => null}};\n"
                  "f([inside, inside]); console.log(n); f([inside, outside]); console.log(n); f([{target: {}}]); console.log(n);")
        assert got == ["0", "1", "2"]

    def test_the_tab_swipe_leaves_a_drag_on_a_chart_alone(self):
        """The first strip put the pager into its swipe mode under every drag
        (owner: "basically unusable")."""

        touch = SOURCE[SOURCE.index('const own = e.target.closest && e.target.closest("[data-overview], .chart-body .plot")'):]
        assert touch[:260].count("!own") == 1
        assert ".chart .overview{touch-action:none" in SOURCE
        assert ".chart .plot{touch-action:pan-y" in SOURCE


class TestThePast:
    """What the page said then, at each lead, joined to the run on screen."""

    #: The log from 24 h before the run's first hour; the fixture's hours are
    #: 21, 00, 03, 06, 09 and 12Z, the run published between 03 and 06Z.
    PAST = ("const n = 14, fill = (v) => Array(n).fill(v), sides = (v) => ({buoy: fill(v), coronado_north: fill(v), coronado_center: fill(v), coronado_south: fill(v)});\n"
            "const lead = (v, last) => Object.fromEntries(Object.entries(sides(v)).map(([k, l]) => [k, l.map((x, i) => (i <= last ? x : null))]));\n"
            "const ALLF = {generated_utc: at(4), start_utc: at(-27), step_h: 3, hours: n, past: 11, leads_d: [0, 1, 3, 5],\n"
            "  hs_mm: {0: lead(700, 10), 1: lead(1100, 12), 3: lead(1300, 13), 5: lead(1500, 13)}, observed_mm: sides(800), gaps: [2],\n"
            "  local_wind: {kt: fill(5), from_deg: fill(270), gust_kt: fill(null)}, model_wind: {kt: fill(6), from_deg: fill(280)}, tide_mm: Array(33).fill(500)};\n"
            "ALLF.hs_mm[0].coronado_north[4] = null;\n"
            "const land = () => { PAST.forecast.got = ALLF; PAST.forecast.state = 'loaded'; };\n")

    def test_the_log_goes_before_the_run_and_a_hole_in_it_stays_one(self):
        got = fc(self.PAST + "console.log(fcLongSteps().length); land(); const st = fcLongSteps();\n"
                 "console.log(st.length, st[0].valid_utc === at(-27), st.map((s) => { const b = s.shown.breaks.coronado_north; return b && b.hs_m != null ? b.hs_m : '-'; }).join());\n"
                 "console.log(st.map((s) => s.state).join());")
        assert got[0] == "6"
        assert got[1] == "14 true 0.7,0.7,0.7,0.7,-,0.7,0.7,0.7,0.9,0.9,0.9,1.06,-,1.12"
        # The seam: the run's first hour, which measured.json no longer holds,
        # takes the archive's reading; its own gap at 03Z stays a gap.
        assert got[2] == "value,value,gap,value,value,value,value,value,value,value,gap,pending,future,future"

    def test_how_far_ahead_draws_that_forecast_and_stops_that_far_past_now(self):
        got = fc(self.PAST + "land(); const K = chartKey(chartList('fc')[0]);\n"
                 "for (const d of [0, 1, 5]) { chartSlot(K).lead = d; const steps = chartSteps(K);\n"
                 "  console.log(specFor(K, steps).lines.find((l) => l.cls === 'main').values.map((v) => (v == null ? '-' : v)).join()); }\n"
                 "chartSlot(K).lead = 1; const S = chartSteps(K), said = specFor(K, S);\n"
                 "console.log(said.lines.find((l) => l.cls === 'obs').values.filter((v) => v != null).length);")
        assert got[0].endswith("0.9,0.9,0.9,1.06,-,1.12")
        assert got[1] == ",".join(["1.1"] * 13 + ["-"])
        assert got[2] == ",".join(["1.5"] * 14)
        assert int(got[3]) > 5

    def test_only_the_three_heights_offer_it_and_it_opens_on_latest(self):
        got = fc("console.log(chartViews('fc').filter((v) => v.leads).map((v) => v.id).join(), LEADS.map((l) => l.join(':')).join());\n"
                 "console.log(leadOf(chartKey(chartList('fc')[0])));")
        assert got == ["runs,diff,ensemble 0:Latest,1:1 day,3:3 days,5:5 days", "0"]

    def test_no_forecast_minus_observed_is_drawn_or_listed(self):
        """Owner's rule: the two are drawn side by side and never subtracted."""

        got = fc(self.PAST + "land(); for (const v of ['runs', 'diff', 'ensemble']) { const c = newChart('fc', v); c.whose = v === 'ensemble' ? 'buoy' : 'coronado_north'; c.own = true; chartList('fc').push(c);\n"
                 "  const K = chartKey(c), S = chartSteps(K), s = specFor(K, S);\n"
                 "  console.log(plain([s.says, s.read(5), s.ends.map((e) => e[1]).join(' '), ...s.lines.map((l) => l.label || '')].join(' ')).toLowerCase()); }")
        for line in got:
            for word in ("error", "miss ", "too high", "too low", "bias", "off by"):
                assert word not in line


class TestTheArchivesAreFetched:
    REFRESH = "let DATA = {generated_utc: 'b'}, ADOPTED = null;\n" + lifted("function refreshArchive(") + "\n"

    def fetches(self, held, served):
        return run(self.REFRESH
                   + "let ASKED = 0; globalThis.fetch = () => { ASKED += 1; return Promise.resolve({ok: true, json: () => Promise.resolve("
                   + json.dumps(served) + ")}); };\n"
                   + f"refreshArchive('x', 'x.json', {json.dumps(held)}, (g) => {{ ADOPTED = g; }}).then((r) => {{ if (r) r.adopt();"
                   " console.log(ASKED, ADOPTED ? ADOPTED.generated_utc : 'none'); });")

    def test_again_once_a_newer_build_is_out(self):
        """Without it a page left open past the small files' reach drew the
        hours between as missing."""

        assert self.fetches({"generated_utc": "a"}, {"generated_utc": "b"}) == ["1 b"]

    def test_not_while_it_is_current_nor_before_a_chart_asked(self):
        assert self.fetches({"generated_utc": "b"}, {"generated_utc": "b"}) == ["0 none"]
        assert self.fetches(None, {"generated_utc": "b"}) == ["0 none"]

    def test_an_older_copy_from_a_cache_is_not_taken(self):
        assert self.fetches({"generated_utc": "a"}, {"generated_utc": "a"}) == ["1 none"]

    def test_all_four_are_kept_current(self):
        start = SOURCE.index("const ARCHIVE_REFRESHERS = ")
        block = SOURCE[start:SOURCE.index("];", start)]
        assert "WINDTIDE_ALL_SOURCE" in block and "Object.keys(PAST)" in block
        assert "...ARCHIVE_REFRESHERS" in SOURCE

    def test_a_closed_card_asks_for_nothing(self):
        # Closed, the strip goes on to draw what is held, which needs a page.
        got = run(live("() => 1", 200) + "const strip = () => { try { return overviewStrip(K, spec, steps, chartView(steps, K)); } catch (e) { return e.message; } };\n"
                  "FETCHED = []; CHART_OPEN = false; strip(); console.log(FETCHED.length);\n"
                  "CHART_OPEN = true; console.log(strip().includes('Loading the archive'), FETCHED.sort().join());")
        assert got == ["0", "true buoys_all.json,series_all.json"]


@pytest.mark.parametrize("tz, zone", [("America/Los_Angeles", ""), ("America/New_York", " PDT"), ("Europe/London", " PDT")])
def test_the_charts_read_san_diegos_clock_from_anywhere(tz, zone):
    """Stamp 0 is 5 PM on Sat Sep 19 at San Diego, already the 20th in London."""

    got = run(live("() => 1", 200) + "console.log(chartTime(steps[0].valid_utc)); console.log(chartDay(steps[0].valid_utc));\n"
              "console.log(timeTicks(steps, 0, 199).map((t) => t.i).slice(0, 3).join());", tz)
    assert "5 PM" in got[0].replace(" ", " ").replace("5:00 PM", "5 PM") and got[0].rstrip().endswith(zone.strip() or "PM")
    assert "19" in got[1]
    # The day begins at its midnight, 7 hours on.
    assert "7" in got[2].split(",")

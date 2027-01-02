"""The app surface has to keep the project's central rule on screen.

CLAUDE.md: "Until a verification series exists, the output is *physically
derived*, never *accurate*. That distinction belongs in the UI, not only the
README." A README can be honest while the screen quietly is not, so the screen
gets its own test.

The caveat, the cycle line, each chain's standing-on block and its footnote
live on `app/docs.html` (until 2026-10-02, `app/info.html`), linked from the
foot of the main page, so the rules that govern them are pinned there (`INFO`)
and the vocabulary rule is pinned on both pages.
"""

from __future__ import annotations

import csv
import inspect
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

APP = Path(__file__).resolve().parent.parent / "app" / "forecast.html"
SOURCE = APP.read_text(encoding="utf-8")
TEXT = re.sub(r"\s+", " ", SOURCE)
INFO_PAGE = APP.parent / "docs.html"
INFO = INFO_PAGE.read_text(encoding="utf-8")
INFO_TEXT = re.sub(r"\s+", " ", INFO)
# The Units setting's block -- UNITS, `dual`, `dualText`, `gustSpeed` -- for a
# harness that runs page code beside its own stub formatters.
# Run in "both", which shows every unit, so each harness checks both
# numbers; the page's own default is Imperial since 2026-11-11.
# The page's dashes and signs as drawn (`dashed`, `SIGN`, `rangeDrawn`), for
# harnesses that do not take the whole of UNITS_JS.
DASH_JS = SOURCE[SOURCE.index("const DASH_GAP = "):SOURCE.index("// A height, a minus tide")] + "\n"
UNITS_JS = (SOURCE[SOURCE.index("let UNITS = "):SOURCE.index("\nconst height = ")] + "\n").replace(
    'let UNITS = "imperial";', 'let UNITS = "both";')


# The accuracy vocabulary no page may use; tests/test_quotes.py applies it to
# the quotes too.
BANNED = ("RMSE", "accuracy", "within a foot", "confidence interval",
          "error bar of", "% accurate")


class TestItSaysWhatItIsStandingOn:
    def test_the_levels_come_from_the_data_not_a_fixed_list(self):
        """The two chains name different levels — Now has no 'model' row and
        Forecast has no 'waves observed' row — so the renderer walks whatever
        keys the file carries. That the keys are the right ones is pinned on
        the data side, in test_live and test_now."""

        assert "Object.keys(standing" in INFO

    def test_a_none_value_is_marked_rather_than_rendered_flat(self):
        """'calibration: none' and 'observation at the beach: none' are the
        two lines that matter most, so they are not allowed to read as
        ordinary prose."""

        assert '/^none/i.test(value)' in INFO
        assert '.none{' in INFO

    def test_the_page_states_nothing_has_measured_these_breaks(self):
        assert "Nothing has ever measured a wave at these three breaks" in INFO_TEXT

    def test_the_page_says_physically_derived_and_not_accurate(self):
        assert "physically derived" in INFO_TEXT
        assert "not an accurate forecast" in INFO_TEXT

    def test_the_main_page_links_to_where_that_is_said(self):
        """Moved one tap away, so the tap has to be there: Docs,
        beneath the cards, outside anything a render rewrites."""

        links = SOURCE[SOURCE.index('<nav class="links"'):]
        links = links[:links.index("</nav>")]
        assert '<a href="docs.html">Docs</a>' in links
        assert SOURCE.index('id="now-conditions"') < SOURCE.index('id="fc-conditions"') < SOURCE.index('<nav class="links"')

    def test_info_links_back(self):
        assert 'href="./"' in INFO

    def test_the_page_refuses_the_words_a_verified_forecast_would_use(self):
        """No accuracy figure may appear without naming a verification series,
        and there is no verification series. The safest enforcement is that the
        vocabulary of accuracy is simply absent."""

        for page in (TEXT, INFO_TEXT):
            lowered = page.lower()
            for word in BANNED:
                assert word.lower() not in lowered, f"app surface claims {word!r}"

    def test_it_says_the_number_is_not_a_wave_height_at_the_beach(self):
        assert "not a wave height" in INFO_TEXT and "at the beach" in INFO_TEXT

    def test_it_names_what_is_modelled_and_what_is_still_missing(self):
        """Refraction and shoaling are modelled since 2026-09-25, friction and
        breaking since 2026-09-26, so the page says so — and says what is
        still absent: the transfer to a surf height, this season's sand, and
        any check against the beach."""

        assert "bent over the seabed" in INFO_TEXT and "shoaling" in INFO_TEXT
        assert "friction" in INFO_TEXT and "until it breaks" in INFO_TEXT
        assert "not a face height" in INFO_TEXT and "has not been fitted" in INFO_TEXT
        assert "2016 survey" in INFO_TEXT
        assert "nothing has checked it" in INFO_TEXT


class TestTheTideCardSaysWhereItIs:
    """The numbers are the open coast's. Both tabs name the gauge they were
    carried from in a pill, and docs.html says where they were carried to."""

    def test_both_tabs_name_the_gauge_in_a_pill(self):
        # On LIVE the place and the gauge are pills of their own since
        # 2026-10-11: "Coronado, CA", then "NOAA 9410170" on the countdown.
        assert "placeWhen(NOW.tide_place || NOW.tide_site, tide.observed_utc)" in SOURCE
        assert "feedPills(`NOAA ${NOW.tide_station}`, tide.observed_utc, due.tide, late.tide)" in SOURCE
        # Forecast's is the same gauge pill, with no dot (2026-10-15), in the
        # card's title row since 2026-11-08.
        assert 'modelPills("fc-tide", `NOAA ${DATA.tide_station}`, harmonicPill(tide.departure_m),' in SOURCE
        assert "tideSource" not in SOURCE
        assert "carried from NOAA 9410170" in INFO_TEXT


class TestScope:
    def test_only_the_three_coronado_breaks_are_rendered(self):
        assert 'ORDER = ["coronado_north", "coronado_center", "coronado_south"]' in SOURCE

    def test_breakers_and_gator_are_absent(self):
        lowered = SOURCE.lower()
        assert "nasni" not in lowered and "gator" not in lowered


class TestProvenanceIsVisible:
    def test_an_unverified_blocker_is_marked_on_screen(self):
        assert "estimated" in TEXT
        assert "seg.guess" in SOURCE or "guess" in SOURCE

    def test_the_seaward_clip_is_not_dressed_up_as_land(self):
        from forecast.transform import SEAWARD_CLIP

        assert SEAWARD_CLIP in TEXT
        assert "nothing blocks it" in TEXT

    def test_the_page_publishes_the_swell_window_not_the_raw_open_arcs(self):
        """BRIEFING §12: the south-east arc ran across unmodelled Baja coast.
        It is modelled now, but the page still reads the guarded list."""

        assert "swell_window" in SOURCE
        assert "open_windows" not in SOURCE


class TestTheBreakCard:
    """Three windows per break, every edge on land, beneath the energy that
    gets through them."""

    def test_the_card_names_each_window_by_the_land_either_side(self):
        """Never by a hardcoded "south / channel / west". The page would keep
        saying it after the geometry moved, and this geometry moved twice in
        one day."""

        assert "opened_by" in SOURCE and "closed_by" in SOURCE
        for hardcoded in ("island channel", "south window", "west window"):
            assert hardcoded not in SOURCE.lower()

    def test_the_reading_leads_the_card_and_the_geometry_follows(self):
        """Owner's layout, 2026-09-25, and the calculation's fold-out,
        2026-09-26: the nearshore height labelled with its depth, with the
        table of how it was calculated folding out beneath it; the trains;
        the drawing."""

        panel = SOURCE[SOURCE.index("function breakPanel"):]
        panel = panel[:panel.index("function depthLabel")]
        order = ("depthLabel(c)", "calculationTable(c)", 'id="${pid(`calc-${c.id}`)}"',
                 "trainList(c.trains, {drawn, aged, headline: c.hsWindow,", "drawing || windowList(c.swellWindow)")
        at = [panel.index(mark) for mark in order]
        assert at == sorted(at)
        # The windows and the shares are in the drawing now (2026-09-26); the
        # list's sentence survives only for when there is nothing to draw.
        assert "taking the swell" not in panel and "<hr>" not in panel
        # The wind verdict moved to the Wind card (owner's call, 2026-09-26).
        assert "wind is" not in panel and "windOffshore" not in panel
        for gone in ("window energy", "swell reaching here"):
            assert gone not in panel
        assert "from the buoy to the break" not in SOURCE

    def test_a_window_carries_its_span_not_just_its_edges(self):
        """23, 6 and 42 degrees. Three identical rows of numbers would read as
        three equivalent openings, so the span is printed and drawn."""

        assert "wide" in SOURCE
        assert 'class="bar"' in SOURCE

    def test_an_estimated_edge_is_marked_on_the_window_that_carries_it(self):
        assert "one edge estimated" in SOURCE
        assert ".win.soft" in SOURCE

    def test_no_open_window_is_a_sentence_not_an_empty_list(self):
        assert "no open window" in SOURCE


class TestTheDrawingIsInteractive:
    """Owner's design, 2026-09-26: tap a shadow, a window or an arrow for its
    detail in place of "facing"; tap it again for the default drawing."""

    DRAW = SOURCE[SOURCE.index("function windowDrawing"):]
    DRAW = DRAW[:DRAW.index("// The buoy's tab")]

    def test_each_kind_says_what_the_owner_asked_for(self):
        assert "blocking ${shareText(tb.share)} of this swell" in self.DRAW
        assert ("${shortBlocker(win.opened_by)} \u2192 ${shortBlocker(win.closed_by)}, "
                in self.DRAW)
        assert "° wide" in self.DRAW
        assert "${heightText(t.hs_m)} at ${t.period_s.toFixed(1)} s, ${pointsText(t)}" in self.DRAW

    def test_a_train_from_two_directions_gets_an_arrow_from_each(self):
        """BRIEFING §38: the mean of a train fed from two directions points
        between them, where little of it comes from."""

        assert "headings(t).map((deg, j)" in self.DRAW
        assert "const key = j ? `t${i}-${j}` : `t${i}`;" in self.DRAW

    def test_a_second_tap_returns_to_the_default(self):
        fn = SOURCE[SOURCE.index("function togglePick"):]
        fn = fn[:fn.index("\n}\n")]
        assert "PICKED[id] !== key ? key : null" in fn

    def test_each_pick_shows_only_its_own_edges_and_line(self):
        fn = SOURCE[SOURCE.index("function showPick"):]
        fn = fn[:fn.index("\n}\n")]
        assert 'let on = key ? hit(show) : show === "default";' in fn
        assert '[data-show]' in fn

    def test_a_train_in_the_list_picks_every_arrow_it_has(self):
        """Owner's request, 2026-10-05: tapping a train in the list, or
        hovering it with a mouse, lights its arrows on the drawing as a tap on
        an arrow does -- both, for a train from two directions, under one
        caption. A row with no arrow (local chop, swell aimed behind the
        beach) picks nothing."""

        node = shutil.which("node")
        if node is None:
            pytest.skip("node is not available")
        match = SOURCE[SOURCE.index("const pickMatch = "):]
        match = match[:match.index(";\n") + 2]
        got = subprocess.run([node, "-e", match + (
            "const keys = ['t0', 't0-1', 't1', 't10', 'w0', 's1'];\n"
            "console.log(keys.filter(pickMatch('T0')).join(','));\n"
            "console.log(keys.filter(pickMatch('T1')).join(','));\n"
            "console.log(keys.filter(pickMatch('t0')).join(','));\n"
            "console.log(keys.filter(pickMatch(null)).join(',') || '-');")],
            capture_output=True, text=True, check=True).stdout.split()
        assert got == ["t0,t0-1", "t1", "t0", "-"]

        rows = SOURCE[SOURCE.index("function trainList("):]
        rows = rows[:rows.index("\n}\n")]
        assert '` data-train="${i}" tabindex="0" role="button"' in rows
        panel = SOURCE[SOURCE.index("function breakPanel("):]
        panel = panel[:panel.index("\n}\n")]
        assert "drawing.includes(`data-pick=\"t${i}\"`) || drawing.includes(`data-pick=\"t${i}-`)" in panel
        wire = SOURCE[SOURCE.index("function wireDrawings"):]
        wire = wire[:wire.index("\n}\n")]
        assert 'e.target.closest(".train[data-train]")' in wire
        assert "if (got) { togglePick(got.svg, got.key); originTap(got.row); }" in wire
        assert 'const got = e.pointerType === "mouse" && rowOf(e);' in wire
        show = SOURCE[SOURCE.index("function showPick"):]
        show = show[:show.index("\n}\n")]
        assert 'el.classList.contains("faces")) { on = !captioned; captioned = true; }' in show
        assert "showPick(svg, pickDrawn(svg, key) ? key : null);" in SOURCE

    def test_thin_sections_can_still_be_hit(self):
        """The island shadows are 2-5 degrees wide beside a 6-degree channel."""

        fn = SOURCE[SOURCE.index("function pickAt"):]
        fn = fn[:fn.index("\n}\n")]
        assert "s.a1 - s.a0 < 5 && off(s) <= 2.5" in fn

    def test_the_keyboard_reaches_every_section(self):
        assert self.DRAW.count('tabindex="0" role="button"') == 3   # window, shadow, arrow
        assert 'e.key !== "Enter" && e.key !== " "' in self.DRAW

    def test_the_pick_survives_a_re_render(self):
        assert 'writeCards(pg(CHAIN, "conditions"), rows.join(""));\n  replate();\n  fitBriefTide();\n  restorePicks();' in SOURCE

    def test_swell_aimed_behind_the_beach_is_the_sand_not_a_shadow(self):
        assert "taken(AWAY)" in self.DRAW and "nothing blocks it" in self.DRAW
        assert 'geo.away ? "away" : ""' in self.DRAW

    def test_it_is_bigger_than_it_was(self):
        assert "const DRAW = {w: 320, h: 200, cx: 160, cy: 162, r: 140, rim: 1};" in SOURCE


class TestTheBreakDrawing:
    """Each break's windows drawn facing the way the break faces: blocker
    shadows shaded grey, edges as rays, the break's own trains as arrows. An
    illustration, not a chart -- no scale, no distances, no pan or zoom."""

    DRAW = SOURCE[SOURCE.index("function windowDrawing"):]
    DRAW = DRAW[:DRAW.index("// The buoy's tab")]

    def test_it_is_turned_to_the_breaks_own_normal(self):
        """The three normals span 27 degrees, so the drawing reads each
        break's from its own payload entry, on both chains."""

        assert SOURCE.count("normal: b.shore_normal_deg") == 2
        assert "b - c.normal" in self.DRAW

    def test_without_a_normal_it_is_left_out_rather_than_guessed(self):
        assert 'if (c.normal == null || !isFinite(c.normal)) return "";' in self.DRAW

    def test_nothing_about_the_coast_is_typed_in_it(self):
        """The drawing names the land now (owner's design, 2026-09-26) --
        only ever from the payload: window edges and `taken_by`."""

        for typed in ("Point Loma", "Baja", "Islands", "Coronado"):
            assert typed not in self.DRAW
        assert "win.opened_by" in self.DRAW and "tb.blocker === name" in self.DRAW

    def test_the_arrows_are_the_breaks_trains_with_the_leader_emphasised(self):
        assert "c.trains" in self.DRAW and "buoy" not in self.DRAW
        assert "const lead = i === 0;" in self.DRAW

    def test_an_arrowhead_is_the_colour_of_its_leg(self):
        """A marker's `context-stroke` fill is not supported everywhere, and
        where it is not the heads came out black and grey. The head is drawn
        as its own shape in the leg's colour, faded with it as one group."""

        assert "<marker" not in self.DRAW and "context-stroke" not in SOURCE
        assert ".aperture .swell polygon{fill:var(--ink)}" in SOURCE
        assert ".aperture .swell line{stroke:var(--ink)" in SOURCE

    def test_the_leg_stops_inside_the_head(self):
        assert "tip + 0.6 * len" in self.DRAW

    def test_the_drawing_shows_no_five_metre_heading(self):
        """Owner's call, 2026-11-10: the 5 m arrowhead and the caption line
        "from <point> in 5 m of water" (owner's request, 2026-10-22) come off
        the drawing. The heading is still computed and kept in the payload
        (`nearshore._arrive`), and docs.html's swell-bend table stays."""

        assert 'class="near"' not in self.DRAW
        assert "in 5 m of water" not in self.DRAW
        assert "NEAR_HEAD" not in SOURCE and "nearHeadings" not in SOURCE
        assert ".aperture .near" not in SOURCE

    def test_the_five_metre_heading_is_never_in_a_train_row(self):
        """Owner's call, 2026-10-22: on the drawing only. A row keeps its
        offshore heading, the frame the windows are drawn in."""

        for name in ("function trainList(", "function trainForms("):
            fn = SOURCE[SOURCE.index(name):]
            fn = fn[:fn.index("\n}\n")]
            assert "near_" not in fn and "nearHeadings" not in fn

    def test_shadows_and_rays_reach_the_outer_edge_of_the_rim(self):
        """The rim is a stroke centred on r; ending at r stops halfway
        through it."""

        assert "const outer = r + DRAW.rim / 2;" in self.DRAW
        assert "wedge(sh.a0, sh.a1, outer)" in self.DRAW
        assert "at(a, outer)" in self.DRAW

    def test_a_train_from_behind_the_beach_is_not_drawn(self):
        assert "a > -90 && a < 90" in self.DRAW

    def test_it_does_not_pan_or_zoom(self):
        for handler in ("wheel", "zoom", "pointerdown", "touchstart", "drag"):
            assert handler not in self.DRAW

    def test_by_default_only_the_two_outer_edges_are_labelled(self):
        """The Baja tangent and the Point Loma tip bound the whole aperture.
        The island edges are drawn as rays but carry no label until their
        section is picked -- four of them inside about thirteen degrees was
        more text than the drawing holds."""

        assert ('[label(wins[0].a0, "default"), label(wins[wins.length - 1].a1, "default")]'
                in self.DRAW)
        assert 'class="ray"' in self.DRAW
        assert 'show === "default" ? "" : " hidden"' in self.DRAW

    def test_the_drawing_is_greys_and_ink_only(self):
        """Owner's call, 2026-10-09: no blue in the drawing, as there is none
        in the Buoys tab's rose -- shadows grey, chord, break and swell ink,
        a picked window washed in grey."""

        assert ".aperture .shadow{fill:var(--faint)" in SOURCE
        assert ".aperture .chord{stroke:var(--ink)" in SOURCE
        assert ".aperture .spot{fill:var(--ink)" in SOURCE
        # The shoreline at the leading train's shaft weight, and the break's
        # dot twice that across (owner's request, 2026-10-13).
        lead = re.search(r"\.aperture \.swell\.lead line\{stroke-width:([\d.]+)\}", SOURCE)
        chord = re.search(r"\.aperture \.chord\{[^}]*stroke-width:([\d.]+)", SOURCE)
        spot = re.search(r'<circle class="spot" cx="\$\{cx\}" cy="\$\{cy\}" r="([\d.]+)"/>', SOURCE)
        assert lead and chord and spot
        assert float(chord.group(1)) == float(lead.group(1)) == float(spot.group(1))
        assert ".aperture .win{fill:var(--soft)" in SOURCE
        css = SOURCE[SOURCE.index(".aperture{"):SOURCE.index("/* The week under each Now card")]
        assert "--surf" not in css


class TestTheGeometryProvenance:
    """The aperture is the one thing on this page with a citable source, and
    a reader who wants to check it can pull the chart.

    Taken off the break cards 2026-09-25 by decision. It is not lost:
    docs.html (geometry.html until 2026-10-02), linked from the foot of the
    live page, names the ENC cell behind every vertex and marks anything still
    traced from imagery."""

    GEOMETRY = INFO

    def test_the_break_card_no_longer_carries_it(self):
        assert "geometry modelled from" not in SOURCE
        assert "provenanceLine" not in SOURCE

    def test_the_geometry_page_names_the_charts_and_the_imagery(self):
        assert "NOAA ENC" in self.GEOMETRY
        assert "traced from imagery" in self.GEOMETRY

    def test_the_live_page_still_links_to_it(self):
        assert 'href="docs.html"' in SOURCE

    def test_the_assumed_spread_is_shown_rather_than_hidden(self):
        assert "spread_assumption" in INFO
        assert "Directional spread is assumed" in INFO_TEXT


# The page's own clock formatter, for node-run tests of anything that labels an
# hour. A const arrow, so it is lifted by its statement rather than by
# `function name(`.
CLOCK = SOURCE[SOURCE.index("const clockBare = "):SOURCE.index("// When a measurement was taken")]
# San Diego's clock, which it reads (`CoastTime`), with a day's key on it.
COAST = SOURCE[SOURCE.index("const COAST_TZ = "):SOURCE.index("const dayParts = ")]
# And a chart's words for a moment on it (`chartClock`, `chartTime`, `chartDay`).
CHART_CLOCK = SOURCE[SOURCE.index("const thisYear = "):SOURCE.index("const dayText = ")]


class TestTheSeekBar:
    def _run(self, script):
        node = shutil.which("node")
        if node is None:
            pytest.skip("node is not available")
        fns = ""
        for name in ("currentHour", "adoptForecast", "note", "firstUpcoming", "advancePastDefault",
                     "measuredAt", "measuredLine", "pastNearshore", "depthLabel", "depthText",
                     "compass", "seekDays", "seekSync", "seekDayPick"):
            start = SOURCE.index(f"function {name}(")
            fns += SOURCE[start:SOURCE.index("\n}\n", start) + 2]
        for name in ("let SEEK_DAYS", "const seekDayKey", "const seekMinute"):
            start = SOURCE.index(name)
            fns = SOURCE[start:SOURCE.index("\n", start) + 1] + fns
        prelude = (
            "let DATA = null, TIDE_BY_TIME = {}, STEPS = [], CURSOR = 0, CHOSEN = null;\n"
            "let MEASURED = null, NOTE = null, VIEW = \"now\"; const FT_PER_M = 3.28084;\n"
            + COAST + CLOCK + _lift("onDay") +
            "const height = (m) => m.toFixed(2) + ' m';\n"

            "const el = {textContent: '', innerHTML: '', hidden: true, value: '', dataset: {}};\n"
            "const $ = () => el; const when = (v) => v; const whenTime = (v) => v;\n"
            "const PAGE_CHAINS = ['now', 'fc']; const pg = () => el;\n"
            # Friday 2026-09-25 22:00 PDT onward, 3-hourly; "now" is Saturday
            # 00:20 PDT, 07:20Z. Nearest-now would pick 06:00Z (Fri 11 p.m.).
            "const hours = [];\n"
            "for (let h = 0; h <= 12; h++) hours.push({lead_h: h,"
            " valid_utc: new Date(Date.UTC(2026, 8, 26, 3 + h)).toISOString()"
            ".replace('.000Z', 'Z')});\n"
            "const data = {breaks: [{hours}]};\n"
            "let CLOCK = Date.UTC(2026, 8, 26, 7, 20); Date.now = () => CLOCK;\n"
        )
        # At San Diego whatever the runner's zone; elsewhere is
        # tests/test_coast_time.py's.
        out = subprocess.run([node, "-e", prelude + fns + script],
                             capture_output=True, text=True, check=True,
                             env={**os.environ, "TZ": "America/Los_Angeles"}).stdout
        return [line for line in out.splitlines() if line.strip()]

    def test_a_new_day_keeps_the_clock_time_or_takes_its_nearest(self):
        """Owner's choice, 2026-12-11. Three days at San Diego: a
        partial first day from 4 a.m., a full one, a last one ending at 4 p.m.
        From 1 p.m. on the full day, the last keeps 1 p.m.; from 10 p.m.,
        the last takes 4 p.m.; from 1 a.m., the first takes 4 a.m.; a tie
        takes the earlier."""

        script = (
            "const at = (d, h) => new Date(2026, 11, d, h).toISOString();\n"
            "STEPS = [];\n"
            "for (const [d, hs] of [[9, [4, 7, 10, 13, 16, 19, 22]], [10, [1, 4, 7, 10, 13, 16, 19, 22]],"
            " [11, [1, 4, 7, 10, 13, 16]]]) for (const h of hs) STEPS.push({valid_utc: at(d, h)});\n"
            "seekDays();\n"
            "const k = (d) => SEEK_DAYS[d].key;\n"
            "const say = (i) => { const t = new Date(STEPS[i].valid_utc); return t.getDate() + ' ' + t.getHours(); };\n"
            "console.log(SEEK_DAYS.map((d) => d.steps.length).join(','));\n"
            "CURSOR = STEPS.findIndex((s) => s.valid_utc === at(10, 13)); console.log(say(seekDayPick(k(2))));\n"
            "CURSOR = STEPS.findIndex((s) => s.valid_utc === at(10, 22)); console.log(say(seekDayPick(k(2))));\n"
            "CURSOR = STEPS.findIndex((s) => s.valid_utc === at(10, 1)); console.log(say(seekDayPick(k(0))));\n"
            # 5:30 a.m. is 1.5 h from both 4 and 7: the earlier.
            "STEPS.push({valid_utc: new Date(2026, 11, 12, 5, 30).toISOString()}); seekDays();\n"
            "CURSOR = STEPS.length - 1; console.log(say(seekDayPick(k(1))));\n"
            "CURSOR = 3; seekSync(); console.log(el.dataset.steps);\n"
        )
        assert self._run(script) == ["7,8,6", "11 13", "11 16", "9 4", "10 4", "0,1,2,3,4,5,6"]

    def test_it_opens_on_the_first_hour_not_yet_passed(self):
        """Friday 11 p.m. is nearer 0:20 Saturday than 2 a.m. is, and it has
        already happened. The page must open on 2 a.m. — never on the past,
        and never on hour zero of a cycle published five hours late."""

        assert self._run("adoptForecast(data, null); console.log(currentHour());") \
            == ["2026-09-26T09:00:00Z"]

    def test_an_hour_on_the_dot_is_not_past(self):
        assert self._run("CLOCK = Date.UTC(2026, 8, 26, 9); adoptForecast(data, null);"
                         " console.log(currentHour());") == ["2026-09-26T09:00:00Z"]

    def test_a_default_hour_that_passes_moves_on_but_a_chosen_one_stays(self):
        """The page sits open for hours; the hour it opened on goes by. Left
        where it was, that is opening on the past one step removed. An hour
        the reader stepped to is theirs and is not moved."""

        assert self._run(
            "adoptForecast(data, null); CLOCK = Date.UTC(2026, 8, 26, 9, 30);"
            " console.log(advancePastDefault(), currentHour());"
            " CURSOR = 0; CHOSEN = currentHour();"
            " console.log(advancePastDefault(), currentHour());"
        ) == ["true 2026-09-26T12:00:00Z", "false 2026-09-26T03:00:00Z"]

    def test_a_new_cycle_does_not_keep_a_default_hour_that_has_passed(self):
        assert self._run(
            "adoptForecast(data, null); const was = currentHour();"
            " CLOCK = Date.UTC(2026, 8, 26, 10); adoptForecast(data, was);"
            " console.log(currentHour());"
        ) == ["2026-09-26T12:00:00Z"]

    def test_a_new_cycle_keeps_an_hour_the_reader_chose(self):
        assert self._run(
            "adoptForecast(data, null); CURSOR = 4; CHOSEN = currentHour();"
            " adoptForecast(data, currentHour()); console.log(currentHour());"
        ) == ["2026-09-26T15:00:00Z"]

    def test_a_spent_file_opens_on_its_last_hour_and_says_so(self):
        assert self._run("CLOCK = Date.UTC(2026, 9, 1); adoptForecast(data, null);"
                         " console.log(currentHour());") == ["2026-09-26T15:00:00Z"]
        assert "Every hour in this forecast has passed." in SOURCE

    # An earlier run's log (`past`) and this run, published at 06:30Z. The log
    # covers 00, 03 and 06Z; the run's own 03 and 06Z were already gone when
    # it appeared, so the log's entries are what a reader had for those hours.
    WITH_PAST = (
        "data.generated_utc = '2026-09-26T06:30:00Z';\n"
        "data.past = ['00', '03', '06'].map((h) => ({valid_utc: `2026-09-26T${h}:00:00Z`,"
        " lead_h: 12, cycle_utc: '2026-09-25T18:00:00Z', breaks: {}}));\n"
    )

    def test_the_log_supplies_the_hours_before_this_run(self):
        assert self._run(
            self.WITH_PAST + "adoptForecast(data, null);"
            " console.log(STEPS.map((s) => s.valid_utc.slice(11, 13) + s.from[0]).join(' '));"
            " console.log(currentHour());"
        ) == ["00p 03p 06p 09c 12c 15c", "2026-09-26T09:00:00Z"]

    def test_without_a_log_the_runs_own_early_hours_stay(self):
        assert self._run(
            "data.generated_utc = '2026-09-26T06:30:00Z'; adoptForecast(data, null);"
            " console.log(STEPS.map((s) => s.valid_utc.slice(11, 13) + s.from[0]).join(' '));"
        ) == ["03c 06c 09c 12c 15c"]

    def test_the_measured_line_only_under_an_hour_that_has_gone_by(self):
        """Value, gap, not-in-yet, nothing loaded, and nothing at all for an
        hour still ahead. A gap is never filled from the hour beside it."""

        got = self._run(
            "MEASURED = {generated_utc: '2026-09-26T07:10:00Z', station: '46232', steps: ["
            " {valid_utc: '2026-09-26T03:00:00Z', gap: false, buoy: {hs_m: 1.1}},"
            " {valid_utc: '2026-09-26T06:00:00Z', gap: true}]};\n"
            "for (const h of ['03', '06', '00', '09']) console.log(h,"
            " measuredAt(`2026-09-26T${h}:00:00Z`).state);\n"
            "CLOCK = Date.UTC(2026, 8, 26, 9, 20);"
            " console.log('09', measuredAt('2026-09-26T09:00:00Z').state);"
        )
        assert got == ["03 value", "06 gap", "00 none", "09 future", "09 pending"]

    def test_the_measured_line_names_the_hour_it_was_observed(self):
        """Owner's wording, 2026-09-27: "Observed at 8:00 AM". The hour comes
        from measuredAt, in every state, so "not in yet" names it too."""

        got = self._run(
            "MEASURED = {station: '46232', steps: [{valid_utc: '2026-09-26T03:00:00Z',"
            " gap: false, breaks: {n: {hs_m: 0.8, hs_basis: 'breaking', depth_m: 1.9,"
            " period_s: 14.3, from_deg: 205}}}]};\n"
            "const m = measuredAt('2026-09-26T03:00:00Z');\n"
            "console.log(measuredLine(m, (e) => e.breaks.n).replace(/\\s+/g, ' '));"
            "console.log(measuredLine({state: 'future'}, (e) => e) === '');"
            "console.log(measuredLine(measuredAt('2026-09-26T06:00:00Z'), (e) => e));"
            "console.log(clock('2026-09-26T03:00:00Z'));"
        )
        hour = got[3]
        assert f"Observed at {hour}" in got[0]
        assert "0.80 m" in got[0] and "breaking height" in got[0] and "depth" not in got[0]
        assert got[1] == "true"
        assert f"Observed at {hour}" not in got[2] and "Observed at" in got[2]
        assert "same chain" not in got[0]

    def test_wind_is_observed_and_tide_is_measured_at_the_hour(self):
        assert '<span class="lbl">Observed at ${clock(step.valid_utc)}</span>' in SOURCE
        assert '<span class="lbl">Measured at ${clock(step.valid_utc)}</span>' in SOURCE
        assert "carried to the coast</span>" not in SOURCE

    def test_the_page_never_calls_the_measurement_what_happened(self):
        """Both numbers pass through the same physics, so their difference is
        the model's error at the buoy, not a check at the beach."""

        lowered = SOURCE.lower()
        assert "actual" not in lowered and "what happened" not in lowered

    def test_earlier_and_later_move_the_cursor(self):
        assert '$("earlier").onclick' in SOURCE and '$("later").onclick' in SOURCE
        assert "choose(CURSOR - 1)" in SOURCE and "choose(CURSOR + 1)" in SOURCE

    def test_the_day_and_the_time_are_each_a_real_select(self):
        """Owner's request, 2026-12-11: one control picks the day, the other
        the time. Each is a native <select> laid transparently over its own
        words, so the picker opens on tap and stays keyboard-reachable."""

        assert '<select id="when" aria-label="Choose forecast day"' in SOURCE
        assert '<select id="when-hour" aria-label="Choose forecast time"' in SOURCE
        assert ".seek-when select{position:absolute;inset:0;" in SOURCE and "opacity:0" in SOURCE

    def test_the_time_sits_apart_by_the_arrows_with_its_own_caret(self):
        """Owner's request, 2026-11-02: the date and its caret, no comma, then
        the time in the date's grey at the right, as far from ‹ as the
        Briefing's time (or dot) is from its caret. Since 2026-12-11 (owner's
        choice "A" of three mocked) the time is a control of its own, still
        in the grey, with a caret of its own; the day's select covers the
        day, the time's the time."""

        nav = SOURCE[SOURCE.index('<nav class="seek"'):SOURCE.index("</nav>", SOURCE.index('id="seek"'))]
        day = nav[nav.index('<span class="seek-when seek-day">'):nav.index('<span class="seek-when seek-time">')]
        time = nav[nav.index('<span class="seek-when seek-time">'):nav.index('id="earlier"')]
        assert day.index('id="when-label"') < day.index("<svg") < day.index('<select id="when"')
        assert "when-time" not in day and "when-hour" not in day
        assert time.index('id="when-time"') < time.index('<svg class="time-chev"') < time.index('<select id="when-hour"')
        line = SOURCE[SOURCE.index("function whenLine"):SOURCE.index("\n}\n", SOURCE.index("function whenLine"))]
        assert "+ ` <span class=\"count\">${date}</span>`;" in line and ", <b" not in line
        assert '$("when-time").innerHTML = whenTimeLine(step.valid_utc);' in SOURCE
        # The ‹ chevron's path starts 2 px further into its button than the
        # caret's, and the row's gap is 4 px: 6 px in all; the time's caret
        # reaches 3 px back so its ink sits where the time's did.
        assert "margin-right:calc(var(--caret-gap) - 6px)" in SOURCE
        assert ".seek-time .time-chev{margin-right:-3px}" in SOURCE
        assert ".seek-when .when-time{color:var(--ink)" not in SOURCE
        # The date as far from the weekday as the changes from "Briefing".
        assert "#when-label .count{margin-left:2px}" in SOURCE
        assert ".chart-head .count{margin-left:2px;" in SOURCE
        # The time's caret costs 14 px: the short weekday comes in 14 px sooner.
        assert "@media (max-width:362px){.seek-when .wd-long{display:none}" in SOURCE
        assert "@media (max-width:386px){.seek.alerting .wd-long{display:none}" in SOURCE
        # And PST or PDT after it 31 px, for a reader elsewhere (`.away`).
        assert "@media (max-width:393px){.seek.away .wd-long{display:none}" in SOURCE
        assert "@media (max-width:417px){.seek.away.alerting .wd-long{display:none}" in SOURCE

    def test_a_new_day_keeps_the_clock_time_or_its_nearest(self):
        """Owner's choice, 2026-12-11: so a reader builds a date and a time
        from the two, a new day keeps the time shown if it offers it, else its
        nearest, the earlier on a tie -- not the Week strip's best hour. Each
        day offers every hour the picker does, so the lists hold exactly what
        earlier / later step through."""

        pick = SOURCE[SOURCE.index("function seekDayPick"):SOURCE.index("\n}\n", SOURCE.index("function seekDayPick"))]
        assert "weekBest" not in pick
        assert "Math.abs(seekMinute(STEPS[n].valid_utc) - m)" in pick and "if (g < gap)" in pick
        days = SOURCE[SOURCE.index("function seekDays"):SOURCE.index("\n}\n", SOURCE.index("function seekDays"))]
        assert "STEPS.forEach" in days and "lit(" not in days and "day_before" not in days
        assert '$("when").onchange = (e) => { const i = seekDayPick(e.target.value); if (i != null) choose(i); };' in SOURCE
        assert '$("when-hour").onchange' in SOURCE
        assert "  seekSync();\n" in SOURCE[SOURCE.index("function drawForecast"):]

    def test_the_ends_disable_rather_than_wrap(self):
        assert '$("earlier").disabled' in SOURCE and '$("later").disabled' in SOURCE


class TestWindAndTideAreHoisted:
    def test_they_are_cards_of_their_own_not_inside_a_break_tab(self):
        """The breaks are tabs of the swell card now, so wind and tide sit
        beside that card rather than above three. What the rule is for is
        unchanged: one station feeds all three breaks, so its reading is never
        repeated inside a break's tab."""

        panel = SOURCE[SOURCE.index("function breakPanel"):SOURCE.index("function buoyPanel")]
        for reading in ("wind.from_deg", "wind.speed_kt", "tide.height_m", ">Wind<", ">Tide<"):
            assert reading not in panel, reading
        block = SOURCE[SOURCE.index("function renderConditions"):]
        swell = block.index("rows.push(swellCard({")
        assert swell < block.index('<span class="lbl">Wind</span>')
        assert swell < block.index('<span class="lbl">Tide</span>')

    def test_each_carries_its_source_underneath(self):
        assert "station_name" in SOURCE and "tide_station_name" in SOURCE
        assert 'class="src"' in SOURCE

    def test_the_tide_says_it_is_a_model(self):
        # The gauge, then "Harmonic" with the correction the hour carries,
        # tapped when the build worked it out (owner's request, 2026-12-03).
        card = SOURCE[SOURCE.index('<div class="chead"><span class="lbl">Tide</span>${tide.height_m != null\n        // "Harmonic'):]
        card = card[:card.index("</div>")]
        assert ('? modelPills("fc-tide", `NOAA ${DATA.tide_station}`, harmonicPill(tide.departure_m),\n'
                '          `Updated ${pillWhen(past ? step.entry.generated_utc : DATA.generated_utc)}`)') in card
        # An hour with no tide: the model's name and the gauge, no tap.
        assert ': modelPills("fc-tide", `NOAA ${DATA.tide_station}`, "Harmonic")' in card

    def test_the_forecast_tide_says_when_it_carries_the_measured_departure(self):
        """The card's height is the prediction plus the gauge's measured
        departure, the level the breaking used: "Harmonic +1.5 ft" (owner's
        request, 2026-12-03, for the tapped "Departure"). One without a
        departure reads "Harmonic" alone (2026-10-15's rule), so the card
        never claims an offset its number does not carry."""

        line = SOURCE[SOURCE.index("function harmonicPill"):]
        line = line[:line.index("\n}\n")]
        # One span: a pill lays its content out as flex items, and the sign
        # is raised to the figures' centre (`SIGN`).
        assert ('return d == null ? "Harmonic" : `<span>Harmonic ${SIGN[d < 0 ? "\\u2212" : "+"]}'
                '${heightText(Math.abs(d))}</span>`;') in line
        assert "departurePill" not in SOURCE and "No departure" not in SOURCE

    def test_the_provenance_separates_a_forecast_hour_from_an_observation(self):
        """The model's wind moves with the picker; the KNZY fallback is an
        observation. Both appear, because which is shown depends on what the
        file carries — and since the titles are bare quantities now, the
        provenance line is the only thing telling them apart."""

        # Forecast's in pills since 2026-10-15: the NWS grid and its update.
        # No observation stands in for a forecast wind there (owner's call,
        # same day): KNZY is not a forecast.
        assert 'modelPills("fc-local-wind", "NWS", grid, issued)' in SOURCE
        fc = SOURCE[SOURCE.index("function localWindBlock"):SOURCE.index("function renderConditions")]
        fc += SOURCE[SOURCE.index("  } else {\n    const past = step.from"):SOURCE.index("\nfunction renderBreaks(")]
        assert "METAR" not in fc and "DATA.wind" not in fc
        # LIVE's in pills since 2026-10-11: the station's name, then "METAR
        # KNZY" on its countdown line.
        assert "placeWhen(wind.station_name, wind.observed_utc)" in SOURCE
        assert "feedPills(`METAR ${wind.station}`, wind.observed_utc, due.wind, late.wind)" in SOURCE

    def test_the_model_wind_is_off_the_card(self):
        """Owner's request, 2026-11-30: GFS-Wave's wind "At the buoy" came off
        the Forecast tab's Wind card; the Wind chart keeps it, in grey."""
        render = SOURCE[SOURCE.index("  } else {\n    const past = step.from"):]
        render = render[render.index('rows.push(`<div class="cond" data-card="wind">\n      <div class="chead">'):]
        render = render[:render.index('data-card="tide"')]
        assert "fc-buoy-wind" not in SOURCE and 'data-wind="buoy"' not in SOURCE
        assert "At the buoy" not in render and "hour.wind_from_deg" not in render
        assert 'lines: [{cls: "model", label: "GFS-Wave wind", said: "GFS-Wave", values: model, bridge: 3},' in SOURCE
        assert "wind.station_name" in SOURCE

    def test_the_per_break_offshore_reading_stays_per_break(self):
        """One station, so one wind — but the three shore normals span 27°, so
        what that wind MEANS is per break. It sits on the Wind card in the
        shore box, every break named, North to South, and no longer follows
        the picked swell tab (owner's design, 2026-12-13, mock "the
        wind-pattern box")."""

        fn = SOURCE[SOURCE.index("function windShore"):]
        fn = fn[:fn.index("\n}\n")]
        assert "shoreWords(c)" in fn and "c.windOffshore" in _lift("shoreWords") and "ORDER.map" in fn
        assert '<span class="shore-name">${SHORT[c.id] || c.name}</span>' in fn
        assert "data-wind-for" not in SOURCE and "SWELL_TAB" not in fn

    def test_the_shore_box_is_on_both_tabs_from_the_wind_on_the_sand(self):
        """LIVE reads KNZY's measured wind, Forecast the local NWS forecast
        wind (owner's call, 2026-12-13), never GFS-Wave's at the buoy."""

        assert SOURCE.count("? windShore(cards, windAged) :") == 1      # one call, not the definition
        now = SOURCE[SOURCE.index('if (CHAIN === "now") {'):]
        now = now[:now.index("  } else {")]
        assert "windShore(cards, windAged)" in now
        local = SOURCE[SOURCE.index("function localWindBlock"):]
        local = local[:local.index("\n}\n")]
        assert "windShore(cards)" in local and "hour.wind_from_deg" not in local

    def test_a_compact_rose_under_each_side(self):
        """Mock round 5, variant A (owner's call, by 2026-12-15): a 32 px ring,
        four grey ticks, the break's seaward heading named above it, 40 x 52
        px; a fixed-length arrow pointing where the wind blows TO, turned
        (from + 180 - normal); faint at LIGHT_KT or less; calm a small
        circle; VRB no arrow. Both tabs, every layout: no separate row."""
        js = ("const LIGHT_KT = 3;\n" + _lift("point") + _lift("shoreRose")
              + "console.log(JSON.stringify([shoreRose(300, 14, 214), shoreRose(300, 2, 214),"
              " shoreRose(null, 0, 194), shoreRose(null, 4, 221), shoreRose(300, 14, null)]));")
        full, light, calm, vrb, none = json.loads(_node_run(js))
        assert full.startswith('<svg class="shore-rose" width="40" height="52" viewBox="0 0 40 52"')
        assert '<circle class="ring" cx="20" cy="33" r="16"/>' in full and full.count('class="tick"') == 4
        assert '<text x="20" y="11" text-anchor="middle">SW</text>' in full          # 214: SW
        assert 'aria-label="Facing SW: the wind blows toward ESE"' in full
        assert 'rotate(266.0)' in full                                              # 300 + 180 - 214
        assert '<svg class="shore-rose light"' in light
        assert '<circle class="calm" cx="20" cy="33" r="3"/>' in calm and 'class="arrow"' not in calm
        assert ">SSW</text>" in calm and "Facing SSW: calm" in calm
        assert 'class="arrow"' not in vrb and "calm" not in vrb and "no direction" in vrb
        assert none == ""
        fn = _lift("windShore")
        assert "shoreRose(c.windVariable ? null : c.windFrom, c.windKt, c.normal)" in fn
        assert "LAYOUT" not in fn and "WIDE" not in fn
        assert "windFrom: NOW.wind ? NOW.wind.from_deg : null," in SOURCE
        assert "windFrom: h.local_wind_from_deg != null ? h.local_wind_from_deg : null," in SOURCE
        css = SOURCE[:SOURCE.index("</style>")]
        assert ".shore-rose .ring{fill:none;stroke:var(--line-strong);stroke-width:1.25}" in css
        assert ".shore-rose text{font-family:Archivo,system-ui,sans-serif;font-size:10.5px;font-weight:500;fill:var(--soft)}" in css
        assert ".shore-rose.light .arrow{fill:var(--faint);stroke:var(--faint)}" in css
        # It greys with an aged reading.
        assert "[data-aged-at].aged .shore-rose .arrow{fill:var(--faint);stroke:var(--faint)}" in css

    def test_the_sides_words_capitalised_and_a_dash_for_no_side(self):
        """Mock round 8 (owner's calls, 2026-12-15): the first word
        capitalised; calm or variable "—" at each break, on both tabs. Only
        the display: `sense` keeps its words for the charts and Briefing."""
        js = ("const LIGHT_KT = 3;\n" + _lift("sense") + _lift("shoreWords")
              + "console.log(JSON.stringify([{windOffshore: 0.9, windKt: 9}, {windOffshore: 0, windKt: 9},"
              " {windOffshore: -0.9, windKt: 2}, {windOffshore: 0.9, windKt: 0},"
              " {windOffshore: null, windKt: 4, windVariable: true}, {windOffshore: null, windKt: 5}].map(shoreWords)));")
        assert json.loads(_node_run(js)) == ["Offshore", "Cross-shore", "Light onshore", "\u2014", "\u2014", None]
        assert 'if (kt === 0) return "calm";' in _lift("sense")

    def test_it_is_styled_as_the_swell_cards_break_tabs(self):
        """An untitled box drawn as the Swell card's tabs box is, without the
        tabs (owner's note on round 3): its border, fill and the tabs'
        padding; the break's name in the tabs' type, its side in the tab
        height's."""
        css = SOURCE[:SOURCE.index("</style>")]
        assert ".shorebox{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:3px;padding:3px;" in css
        assert "border:1px solid var(--line);border-radius:8px;background:var(--paper)}" in css
        assert (".tabbox-in{position:relative;display:flex;flex-direction:column;"
                "border:1px solid var(--line);border-radius:8px;") in css
        assert "padding:4.6px 2px 6.4px" in css[css.index(".shore-cell{"):][:200]
        assert ".shore-side{font:500 15px/1.15 Archivo,sans-serif;color:var(--ink)}" in css
        assert ".tabbox .tab-h{font:500 15px/1.15 Archivo,sans-serif;" in css
        assert ".shore-side .nw{white-space:nowrap}" in css     # never "cross-" over "shore"


class TestTheTwoChains:
    """Now and Forecast are not two views of one thing. Every input on the Now
    side is a measurement and every input on the Forecast side is a model, so
    each carries its own standing-on block and the page must not blur them."""

    def test_there_is_a_toggle_with_exactly_two_options(self):
        assert 'id="tab-now"' in SOURCE and 'id="tab-forecast"' in SOURCE
        assert 'role="tablist"' in SOURCE

    def test_it_opens_on_now(self):
        """On a fresh visit. Only a value the page itself stored can open it
        on Forecast; anything else in storage opens on Now."""

        assert 'setMode("now")' in SOURCE
        assert "Opens on Now" in SOURCE
        assert 'setMode(recall(KEEP.mode) === "forecast" ? "forecast" : "now")' in SOURCE

    def test_the_tab_choices_survive_a_refresh_but_not_a_new_visit(self):
        """sessionStorage, not localStorage: a reload keeps the reader where
        they were, and a new visit still opens on Now."""

        assert "remember(KEEP.mode, mode)" in SOURCE
        assert "remember(KEEP.swell, id)" in SOURCE
        assert "SWELL_TAB = recall(KEEP.swell)" in SOURCE
        # The exceptions belong to the device, not the visit: the log-first
        # gate (owner's call, 2026-10-16) -- "Wave observer" and the day it
        # was cleared -- which Briefing update was last opened (owner's
        # request, 2026-10-22), and the Units and theme settings (owner's
        # call, 2026-10-28). All live in localStorage, through the gate's two
        # helpers -- save the theme's one read before the first paint, at the
        # top of the page, where the helpers are not loaded yet.
        early = SOURCE[:SOURCE.index("</script>")]
        assert early.count('localStorage.getItem("nado-waves.theme")') == 1 and "try {" in early
        outside = SOURCE.replace(SOURCE[SOURCE.index("function stored("):SOURCE.index("const gated = ")], "")
        outside = outside.replace(early, "")
        assert "localStorage." not in outside
        assert 'const UNITS_KEY = "nado-waves.units", THEME_KEY = "nado-waves.theme";' in SOURCE
        assert "store(UNITS_KEY, UNITS);" in SOURCE and "stored(UNITS_KEY)" in SOURCE

    def test_storage_that_throws_does_not_break_the_page(self):
        """Private modes and blocked site data throw on the accessor itself."""

        for fn in ("function recall", "function remember"):
            body = SOURCE[SOURCE.index(fn):]
            body = body[:body.index("\n}\n")]
            assert "try {" in body and "sessionStorage" in body

    def test_the_hour_picker_belongs_to_the_forecast_only(self):
        # The picker is on the Forecast page only, and shown whenever that
        # page is drawn.
        assert SOURCE.index('id="now-page"') < SOURCE.index('id="fc-page"') < SOURCE.index('id="seek"')
        draw = SOURCE[SOURCE.index("function drawForecast() {"):]
        assert '$("seek").hidden = false;' in draw[:draw.index("\n}\n")]
        assert '$("seek").hidden' not in SOURCE[SOURCE.index("function drawLive() {"):][:3000]

    def test_each_chain_has_its_own_standing_on_block(self):
        """Rendered from whatever keys the file carries, because the two name
        different things — the Now side has no 'model' row and the Forecast
        side has no 'waves observed' row. On docs.html both are shown, each
        under its own heading and each from its own file."""

        assert "Object.keys(standing" in INFO
        assert 'renderStanding($("standing-now"), NOW.standing_on' in INFO
        assert 'renderStanding($("standing-forecast"), DATA.standing_on' in INFO
        assert "What &ldquo;LIVE&rdquo; is standing on" in INFO
        assert "What Forecast is standing on" in INFO

    def test_now_labels_its_inputs_as_measurements(self):
        """The card titles are bare quantities, so the word that says these
        are measurements has to be in the provenance line, where the reader
        looks for where a number came from."""

        # Since 2026-10-12 (owner's call) the pills drop the verb: the time
        # beside the place, and the age beside the station that measured it,
        # whose countdown is the measurement's next one.
        assert "placeWhen(wind.station_name, wind.observed_utc)" in SOURCE
        assert "placeWhen(NOW.tide_place || NOW.tide_site, tide.observed_utc)" in SOURCE
        assert "ageSpan(observedIso)" in SOURCE

    def test_forecast_labels_its_inputs_as_a_model(self):
        """Each Forecast card's pills name the model it stands on (owner's
        request, 2026-10-15): GFS-Wave for the swell, the NWS grid for the
        local wind, the harmonic tide."""

        assert SOURCE.count('"GFS-Wave", run)') == 1
        assert 'modelPills("fc-local-wind", "NWS", grid, issued)' in SOURCE
        assert "harmonicPill(tide.departure_m)" in SOURCE

    def test_a_stale_observation_is_not_rendered_as_current(self):
        """NDBC has served 306-hour-old content behind an HTTP 200.

        The banner that used to say so above the cards is gone. It spoke for
        all three cards at once while naming only the spectrum, so a fresh wind
        reading sat under a notice calling it not current and a dead wind
        station sat under nothing at all. The judgement now lands on the card
        whose own source is late: the swell card is forced overdue by the
        build's flag, and overdue renders in the status dot's red.

        What must not come back is a page that renders a stale reading with no
        mark on it at all, so the three halves are pinned together here.
        """

        assert "NOW.stale" in SOURCE
        assert "forceOver: nowIsStale()" in SOURCE
        assert "function nowIsStale()" in SOURCE
        # The status dot's red since 2026-10-09 (owner's call), so words and dot agree.
        assert ".due.over{color:var(--dot-over)}" in SOURCE

    def test_a_missing_observation_says_so_and_points_at_the_forecast(self):
        assert "No current observation" in TEXT
        assert "Switch to <b>Forecast</b>" in TEXT

    def test_now_shows_what_the_buoy_saw_beside_the_wind_and_tide(self):
        """The buoy's own reading is a condition like the others, so it is a
        card in the same strip rather than a dashed aside, and it carries its
        own provenance instead of leaving it stranded below the breaks."""

        assert "placeWhen(buoyPlace(NOW.station_name, NOW.station), NOW.observed_utc)" in SOURCE
        assert 'id="buoy"' not in SOURCE

    def test_both_chains_render_through_one_card_shape(self):
        assert "cardsForNow" in SOURCE and "cardsForForecast" in SOURCE

    def test_the_spread_note_is_omitted_when_none_is_assumed(self):
        """The spectral path assumes no spread, and printing 'assumed at
        undefined' is worse than saying nothing."""

        assert "spread.swell_deg != null" in INFO
        assert "no spread is assumed" in INFO_TEXT


class TestUnits:
    """Imperial leads, metric in parentheses, everywhere a number is shown.
    The data model stays SI: NDBC and WAVEWATCH III publish metres and knots,
    and putting a conversion between the source and every cross-check is how a
    3.28 ends up somewhere it should not be."""

    def test_there_is_one_place_each_conversion_happens(self):
        assert "const FT_PER_M = 3.28084" in SOURCE
        assert "const MPH_PER_KT = 1.15078" in SOURCE
        assert SOURCE.count("3.28084") == 1
        assert SOURCE.count("1.15078") == 1
        assert "const MI_PER_KM = 0.621371" in SOURCE
        assert SOURCE.count("0.621371") == 1

    def test_the_page_and_python_share_the_mile(self):
        from forecast.units import MI_PER_KM

        assert f"const MI_PER_KM = {MI_PER_KM}" in SOURCE

    def test_height_puts_feet_first(self):
        assert 'dual(`${drawSigns(fixedSigned(m * FT_PER_M, 1))} ft`, `${drawSigns(fixedSigned(m, 2))} m`)' in SOURCE

    def test_speed_puts_mph_first(self):
        assert 'dual(`${Math.round(kt * MPH_PER_KT)} mph`, `${Math.round(kt)} kt`)' in SOURCE

    def test_the_units_setting_gives_both_imperial_or_metric(self):
        """Owner's call, 2026-10-28: Both (the default) is imperial first
        with metric in parentheses; Imperial and Metric give one alone, and a
        metric value alone is the bracket's figure, never rounded again."""

        node = shutil.which("node")
        if node is None:
            pytest.skip("node is not available")
        block = SOURCE[SOURCE.index("const FT_PER_M = "):SOURCE.index("\n// Display-only shortenings")]
        script = block + (
            "\nconst out = [];\n"
            "for (const u of ['both', 'imperial', 'metric']) {\n"
            "  UNITS = u; out.push([height(0.71), speed(8), dualText('2 ft', '0.6 m'), gustSpeed(12)]);\n"
            "}\nconsole.log(JSON.stringify(out));")
        got = json.loads(subprocess.run([node, "-e", script], capture_output=True, text=True,
                                        check=True).stdout)
        assert got == [
            ['2.3 ft <span class="unit">(0.71 m)</span>', '9 mph <span class="unit">(8 kt)</span>',
             "2 ft (0.6 m)", "14 mph"],
            ["2.3 ft", "9 mph", "2 ft", "14 mph"],
            ["0.71 m", "8 kt", "0.6 m", "12 kt"],
        ]
        # Imperial alone by default, then metric, then both (owner's call, 2026-11-11).
        assert 'let UNITS = "imperial";' in SOURCE
        assert 'const UNIT_ORDER = ["imperial", "metric", "both"];' in SOURCE

    def test_nothing_still_renders_a_bare_metric_value(self):
        """A metric value alone is shown only by the Units setting: every
        line that writes one asks it."""
        assert "metres(" not in SOURCE and "feet(" not in SOURCE
        for line in SOURCE.splitlines():
            if "} kt`" in line:
                assert "dual(" in line or 'UNITS === "metric"' in line, line

    def test_the_python_side_shares_the_same_rule(self):
        from forecast.units import height, speed

        assert height(0.71) == "2.3 ft (0.71 m)"
        assert speed(8) == "9 mph (8 kt)"
        assert height(None) == "\u2014" and speed(None) == "\u2014"

    def test_the_measured_bias_is_stated_in_both(self):
        """It is a measurement shown to a reader like any other."""

        from forecast.live import build

        from tests.test_live import SOUTH, bulletin, CYCLE

        got = build(bulletin=bulletin(SOUTH), now=CYCLE)
        assert "0.9\u20131.0 ft (0.26\u20130.31 m)" in got.standing_on["model"]


class TestTheSourceLine:
    def test_the_pages_one_heading_is_the_beachs_name(self):
        # No heading until 2026-12-24, when the owner asked for this one
        # (`TestTheTitle`).
        assert SOURCE.count("<h1") == 1
        assert '<h1 class="ttl" id="ttl"><button type="button" class="ttl-tap" aria-label="Coronado Beach">' in SOURCE

    def test_the_cycle_line_explains_itself_and_sits_with_the_forecast(self):
        """Forecast only, on docs.html inside the Forecast block. On the
        observed side the provenance is on the swell card."""

        assert 'id="cycle"' not in SOURCE and 'id="breaks"' not in SOURCE
        forecast = INFO.index("What Forecast is standing on")
        assert INFO.index('id="cycle"') > forecast
        assert "Latest data from the" in INFO_TEXT
        assert "model run of" in INFO_TEXT and "offshore buoy" in INFO_TEXT

    def test_it_names_the_buoy_rather_than_only_its_number(self):
        assert "anchorName(DATA.station_name, DATA.station)" in INFO
        # By NDBC's number, 46232 too (owner's request, 2026-11-06, replacing
        # CDIP's number from 2026-10-13).
        assert "(NDBC ${id})" in INFO and "CDIP 191" not in INFO and "CDIP ${" not in INFO
        # The page's Forecast pills name it as LIVE's do, "NDBC 46232" (2026-10-15).
        assert "feedName(DATA.station)" in SOURCE
        assert "NOW.station_name" in SOURCE and "feedName(now.station)" in SOURCE
        assert "CDIP 191" not in SOURCE and "CDIP ${" not in SOURCE and "station_cdip" not in SOURCE


class TestItDegradesVisibly:
    def test_a_failed_load_tells_the_reader_what_to_run(self):
        assert "Could not load" in TEXT
        assert "forecast.live" in TEXT

    def test_missing_wind_and_tide_render_as_not_collected(self):
        assert "not collected</span>" in TEXT
        assert "not collected for this hour" in TEXT


class TestThePageIsSelfContainedAndThemed:
    def test_it_declares_a_title_that_is_a_name(self):
        title = re.search(r"<title>(.*?)</title>", SOURCE).group(1)
        assert title and len(title.split()) <= 5

    def test_dark_mode_is_defined_both_ways(self):
        assert 'prefers-color-scheme: dark' in SOURCE
        assert ':root[data-theme="dark"]' in SOURCE

    def test_body_has_an_explicit_background(self):
        assert re.search(r"body\{[^}]*background:var\(--paper\)", TEXT.replace(" ", ""))

    def test_it_loads_no_script_from_a_third_party(self):
        assert not re.search(r"<script[^>]+src=", SOURCE)


class TestItMatchesTheLiveOutput:
    """The page reads fields the forecast actually writes. A rename in
    forecast.live that silently blanks the screen is the failure this catches."""

    def test_every_field_the_page_reads_exists_in_the_dataclasses(self):
        from dataclasses import fields

        from forecast.live import BreakForecast, Forecast, Hour, WindAtTime

        known = set()
        for cls in (Forecast, BreakForecast, Hour, WindAtTime):
            known |= {f.name for f in fields(cls)}
        known |= {"blocker", "share", "verified"}       # taken_by entries
        known |= {"swell_deg", "wind_sea_deg", "note"}  # spread_assumption
        known |= {"hs_m", "period_s", "from_deg", "wind_sea", "local", "lobes"}  # train entries
        from forecast.nearshore import train_dicts
        from forecast.transform import Train
        known |= set(train_dicts([Train(1.0, 12.0, 250.0, 1.0)])[0])  # a break's, 5 m heading too
        let_go = Train(0.5, 4.3, 258.0, 1.0, wind_sea=True, wind_sea_let_go=True)
        known |= set(train_dicts([let_go])[0])  # written only when let go (forecast.windsea)
        one = [Train(1.0, 12.0, 250.0, 0.5, buoy=0, buoy_from_deg=240.0),
               Train(0.5, 16.0, 200.0, 0.5, buoy=0, buoy_from_deg=245.0)]
        known |= set(train_dicts(one, [Train(1.1, 14.0, 230.0, 1.0)])[0])  # one swell's rows (§49)
        known |= {"peak_period_s", "peak_direction_deg", "frequency_bins"}  # buoy
        known |= {"age_hours", "observed_utc", "trains", "height_m", "kind"}
        known |= {"detail"}  # `past` entries: forecastlog.past_hours
        known |= {"period_lo_s", "period_hi_s", "from_lo_deg", "from_hi_deg"}  # a rose's train ranges: forecast.rose.payload
        from forecast.tideturns import Turn
        known |= set(Turn("2026-12-04T07:09:00Z", 0.5, "low").as_dict())  # tide_turns entries

        for accessor in re.findall(r"\b(?:hour|entry|data|t|spread)\.([a-z_]{3,})\b", SOURCE):
            if accessor in {"map", "filter", "find", "join", "length", "split",
                            "toFixed", "textContent", "innerHTML"}:
                continue
            assert accessor in known, f"page reads unknown field {accessor!r}"


class TestTheCalculationTable:
    """Each break card states how its number was made from the buoy's, one
    effect per row, in a table folding out under the headline."""

    LINE = SOURCE[SOURCE.index("function calculationTable"):]
    LINE = LINE[:LINE.index("\n}\n")]

    def test_every_field_it_reads_is_one_the_forecast_writes(self):
        from forecast.nearshore import LocalSea, Nearshore, summarise

        near = Nearshore("x", 1.0, 0.9, 0.8, 200.0, 210.0, 12.0)
        out = summarise(near, LocalSea(0.1, 1.2, 290.0, 3.0),
                        buoy_hs_m=1.2, window_hs_m=0.8, depth_m=5.0)
        effects, local = out["effects"], out["effects"]["local"]
        found = re.findall(r"\be\.([a-z_]+)", self.LINE)
        assert found
        # `seabed_hs_m` is read only as the older payload's name for the
        # diffracted figure (a now.json can lag the page); it is the one
        # name allowed to be absent from what the forecast writes today.
        legacy = {"seabed_hs_m"}
        for key in found:
            if key != "local" and key not in legacy:
                assert key in effects, key
        for key in re.findall(r"\be\.local\.([a-z_]+)", self.LINE):
            assert key in local, key
        for key in re.findall(r"\bn\.([a-z_]+)", self.LINE):
            assert key in out, key

    def test_its_columns_are_the_owners(self):
        heads = re.findall(r'<th scope="col">([^<]+)</th>', self.LINE)
        assert heads == ["Step", "Change", "%", "Hs"]

    def test_each_effect_has_its_row_in_order(self):
        rows = re.findall(r'row\("([^"]+)"', self.LINE)
        assert rows == ["Buoy", "Windows", "Refraction", "Diffraction",
                        "Bottom friction", "Shoaling", "Local chop", "Wave break"]

    def test_each_change_is_against_the_step_before(self):
        for call in ('row("Windows", e.window_hs_m, e.buoy_hs_m)',
                     'row("Diffraction", diffracted, refracted)',
                     'row("Bottom friction", e.friction_hs_m, diffracted)',
                     'row("Shoaling", e.shoaled_hs_m, before',
                     'row("Local chop", withChop, e.shoaled_hs_m',
                     'row("Wave break", b.hs_m, withChop'):
            assert call in self.LINE, call
        # The percentage is the change as a share of the step before it.
        assert "pct(to, from)" in self.LINE and "change(to, from)" in self.LINE
        fn = SOURCE[SOURCE.index("function pct("):]
        assert "100 * (to / from - 1)" in fn[:fn.index("\n}\n")]

    def test_refraction_and_diffraction_are_separated_honestly(self):
        """The window treats every edge as a hard shadow, so refraction is
        measured with hard edges too, and diffraction is only what softening
        the edges — islands, Point Loma tip, Baja tangent — changes."""

        assert 'row("Refraction", refracted, e.window_hs_m)' in self.LINE
        assert 'row("Diffraction", diffracted, refracted)' in self.LINE
        from forecast.nearshore import Nearshore, summarise

        near = Nearshore("x", 1.0, 0.9, 0.8, 200.0, 210.0, 12.0)
        effects = summarise(near, None, buoy_hs_m=1.2, window_hs_m=0.8, depth_m=5.0)["effects"]
        assert effects["refracted_hs_m"] == 0.8     # every edge hard
        assert effects["diffracted_hs_m"] == 0.9    # every edge diffracting

    def test_friction_and_chop_rows_appear_only_when_modelled(self):
        assert "if (e.friction_hs_m != null) {" in self.LINE
        assert "if (e.local && withChop != null) {" in self.LINE

    def test_heights_use_the_one_conversion(self):
        assert "FT_PER_M" not in self.LINE and "3.28" not in self.LINE
        assert "height(to)" in self.LINE and "height(Math.abs(d))" in self.LINE

    def test_the_headline_names_its_depth(self):
        label = SOURCE[SOURCE.index("function depthLabel"):]
        label = label[:label.index("\n}\n")]
        assert "${dualText(`${Math.round(d * FT_PER_M)} ft`, `${Math.round(d)} m`)} depth" in label
        assert '"in window"' in label           # an older payload says what its number is

    def test_a_break_under_way_at_the_start_depth_is_a_bound(self):
        """Not claimed as a break point found: its height is marked as an
        upper bound in the table and said so beneath it."""

        assert "bound: !!b.outside_start" in self.LINE
        assert '${bound ? "\\u2264 " : ""}' in self.LINE
        assert "is an upper bound" in self.LINE
        assert "const depth = depthText(b.depth_m);" in self.LINE

    def test_the_caret_folds_the_table_under_the_headline(self):
        """Owner's design, 2026-09-26: a caret at the right end of the
        headline, down while closed and up while open (the other way round
        until the owner's call of 2026-11-28), one state for every break,
        kept across a refresh like the tab choices."""

        toggle = SOURCE[SOURCE.index("function calcToggle"):]
        toggle = toggle[:toggle.index("\n}\n")]
        assert 'aria-controls="${pid(`calc-${id}`)}"' in toggle
        assert 'aria-expanded="${CALC_OPEN}"' in toggle
        assert "<path d=\"M3.5 10 8 5.5 12.5 10\"/>" in toggle     # drawn pointing up
        assert '.calc-toggle:not([aria-expanded="true"]) svg{transform:rotate(-180deg)}' in SOURCE
        assert 'calc: "nado-waves.calc"' in SOURCE
        assert 'CALC_OPEN = recall(KEEP.calc) === "open";' in SOURCE
        assert ('if (e.target.closest("[data-calc-toggle]") || e.target.closest(".val-row"))'
                ' setCalcOpen(!CALC_OPEN);') in SOURCE
        panel = SOURCE[SOURCE.index("function breakPanel"):]
        panel = panel[:panel.index("function depthText")]
        # An earlier run's hour keeps only its headline: no caret, no table.
        past = panel[panel.index("if (c.past) {"):panel.index("const drawing")]
        assert "calcToggle" not in past and "calculationTable" not in past
        # Nothing to tabulate: no caret, and the buoy's figure stays a footnote.
        assert "const offshore = !table && c.hsOffshore != null" in panel

    def test_every_breaking_field_it_reads_is_one_the_surf_zone_writes(self):
        from forecast.surfzone import Breaking

        written = Breaking(1.0, 2.0, 50.0, 0.3, 0.55, 0.1, False).as_dict()
        for text in (self.LINE, SOURCE[SOURCE.index("function depthLabel"):]):
            for key in re.findall(r"\bb\.([a-z_]+)", text[:3000]):
                assert key in written, key

    def test_the_headline_says_breaking_height_and_the_table_where(self):
        """Owner's call, 2026-10-09: "3.5 ft (1.07 m) breaking height" on
        the headline, and "at 8 ft (2.4 m) depth" under Wave break, as
        Shoaling carries its start depth."""

        label = SOURCE[SOURCE.index("function depthLabel"):]
        label = label[:label.index("\n}\n")]
        assert 'if (b && b.depth_m != null) return "breaking height";' in label
        where = SOURCE[SOURCE.index("function breakDepth"):]
        where = where[:where.index("\n}\n")]
        assert "`at ${depthText(b.depth_m)} depth`" in where
        # BRIEFING §58: the surf zone starts seaward of the rays' 5 m, so
        # "or deeper" quotes the surf zone's own depth, not the table's.
        assert "`at ${depthText(b.depth_m)} depth or deeper`" in where
        assert "n.depth_m" not in where.split("{", 1)[1]
        assert 'row("Wave break", b.hs_m, withChop, {note: breakDepth(n), bound: !!b.outside_start});' in self.LINE

    def test_the_trains_still_sum_to_the_breaking_headline(self):
        """Breaking scales every train by one factor, so the list under the
        number adds up to it in energy, as it did at 5 m."""

        import math

        from forecast.nearshore import LocalSea, Nearshore, summarise
        from forecast.surfzone import Profile
        from forecast.transform import Train

        near = Nearshore("x", 1.0, 0.9, 0.8, 200.0, 210.0, 12.0,
                         trains=[Train(0.9, 12.0, 205.0, 0.81),
                                 Train(math.sqrt(0.19), 7.0, 250.0, 0.19)])
        flat = Profile("p", [2.0 * i for i in range(300)], [5.0 - 0.06 * i for i in range(300)])
        out = summarise(near, LocalSea(0.2, 2.0, 280.0, 3.0), buoy_hs_m=1.2, window_hs_m=0.8,
                        depth_m=5.0, profile=flat, tide_m=0.2, normal_deg=200.0)
        assert out["breaking"] is not None
        assert out["hs_m"] == out["breaking"]["hs_m"]
        total = math.sqrt(sum(t["hs_m"] ** 2 for t in out["trains"]))
        assert total == pytest.approx(out["hs_m"], rel=0.01)

    def test_no_tide_no_breaking_height(self):
        from forecast.nearshore import Nearshore, summarise
        from forecast.surfzone import Profile

        near = Nearshore("x", 1.0, 0.9, 0.8, 200.0, 210.0, 12.0)
        flat = Profile("p", [0.0, 400.0], [5.0, -3.0])
        out = summarise(near, None, buoy_hs_m=1.2, window_hs_m=0.8, depth_m=5.0,
                        profile=flat, tide_m=None, normal_deg=200.0)
        assert out["breaking"] is None and out["hs_m"] == 1.0

    def test_it_does_not_call_the_physics_calibration(self):
        """Calibration is the level reserved for fitting to observations."""

        assert "calibrat" not in self.LINE.lower()

    def test_the_headline_prefers_the_nearshore_figure(self):
        assert "b.hs_nearshore_m != null ? b.hs_nearshore_m : b.hs_in_window_m" in SOURCE
        assert "h.hs_nearshore_m != null ? h.hs_nearshore_m : h.hs_window_m" in SOURCE

    def test_local_chop_is_listed_but_not_drawn_as_arriving_from_the_ocean(self):
        assert "local chop" in SOURCE
        assert "!t.local && isFinite(t.from_deg)" in SOURCE


class TestWaveTrainsOnScreen:
    """When the geometry takes the dominant swell, the secondary leads at the
    beach. That re-ordering happened on 92 of 400 archived spectra, so the
    surface lists the trains rather than collapsing them to one 'dominant'."""

    def test_there_is_a_train_renderer_shared_by_both_chains(self):
        assert "function trainList" in SOURCE
        assert "trainList(buoy.trains, {rose: roseFor, aged, headline: buoy.hs_m," in SOURCE
        assert "trainList(c.trains" in SOURCE

    def test_a_train_shows_height_period_and_heading(self):
        assert "height(t.hs_m)" in SOURCE
        assert "t.period_s.toFixed(1)" in SOURCE
        assert "trainForms(t, !!tag)" in SOURCE and "return tagged ? [points, one] : [fromText(t), points, one];" in SOURCE

    def test_two_directions_are_named_and_one_is_the_mean(self):
        """`lobes` holds two directions or none (`transform.split_lobes`);
        a payload from before 2026-10-05 has none and reads as before."""

        node = shutil.which("node")
        if node is None:
            pytest.skip("node is not available")
        fns = ""
        for name in ("compass", "point", "headings", "fromText", "pointsText"):
            start = SOURCE.index(f"function {name}(")
            fns += SOURCE[start:SOURCE.index("\n}\n", start) + 2]
        script = (fns + "console.log(fromText({from_deg: 234, lobes: [[258, 0.48], [180, 0.28]]}));\n"
                  "console.log(fromText({from_deg: 202, lobes: []}));\n"
                  "console.log(fromText({from_deg: 202}));\n"
                  "console.log(pointsText({from_deg: 234, lobes: [[258, 0.48], [180, 0.28]]}));")
        out = subprocess.run([node, "-e", script], capture_output=True, text=True, check=True)
        assert out.stdout.splitlines() == ["WSW 258° & S 180°", "SSW 202°", "SSW 202°", "WSW and S"]

    def test_one_swells_rows_sit_together_and_a_tap_picks_them_all(self):
        """Owner's call, 2026-11-03 (A1 with E, BRIEFING §49): rows of one
        buoy swell the break shows as two rows are put together under a bracket
        -- one `group`, never `swell` alone (§49b, 2026-11-08) -- the
        swells in order of their biggest row, each row keeping its index for
        its arrows; and a tap on one picks every row and arrow of it."""

        node = shutil.which("node")
        if node is None:
            pytest.skip("node is not available")
        start = SOURCE.index("function swellGroups(")
        fns = SOURCE[start:SOURCE.index("\n}\n", start) + 2]
        start = SOURCE.index("const pickMatch = ")
        fns += SOURCE[start:SOURCE.index(";\n", start) + 2]
        start = SOURCE.index("const pickRows = ")
        fns += SOURCE[start:SOURCE.index(");\n", start) + 3]
        script = fns + """
const order = (ts) => JSON.stringify(swellGroups(ts).map((g) => g.map((r) => r.i)));
console.log(order([{group: 1}, {group: 0}, {group: 1}, {local: true}]));
console.log(order([{group: 0}, {group: 1}, {group: 2}]));
console.log(order([{group: 1}, {}, {group: 1}]));
console.log(order([{hs_m: 1}, {hs_m: 0.5}]));
console.log(order([{swell: 0}, {swell: 0}, {swell: 0, group: 0}, {swell: 0, group: 0}]));
const hit = pickMatch("G0.2");
console.log(["t0", "t2-1", "g0.2", "t1", "t20", "g0"].map(hit).join(" "));
console.log(["0", "1", "2"].map((n) => pickRows("G0.2", n)).join(" "), pickRows("T1", "1"), pickRows("t2-1", "2"));
"""
        out = subprocess.run([node, "-e", script], capture_output=True, text=True, check=True)
        assert out.stdout.splitlines() == [
            "[[0,2],[1],[3]]", "[[0],[1],[2]]", "[[0,2],[1]]", "[[0],[1]]",
            "[[0],[1],[2,3]]",
            "true true true false false false", "true false true true true"]
        rows = SOURCE[SOURCE.index("function trainList("):]
        rows = rows[:rows.index("\n}\n")]
        assert "swellGroups(trains.slice(0, limit))" in rows and 'data-group="${of}"' in rows
        assert ".swell-group::before{" in SOURCE
        assert "reaching this break as ${n} trains" in SOURCE

    def test_a_picked_row_is_padded_as_much_as_above_and_below(self):
        """Owner's call, 2026-11-03: the highlight's sides match its top and
        foot (5 px, measured at 4x), and the height column gives the width
        back (96 px holds a 10 ft height, 95.5 px, so periods stay in line)."""

        assert ".trains{--row-pad:5px;--bracket-lane:9px;padding-left:var(--bracket-lane)}" in SOURCE
        assert "padding:0 var(--row-pad)}" in SOURCE
        assert ".train .ht{font-weight:600;min-width:96px}" in SOURCE

    def test_a_train_is_one_line_at_any_phone_width(self):
        """Owner's calls, 2026-10-06 and -07: never a second line, never past
        the card, and never shorter than the row needs -- each row carries
        its heading's forms longest first and `fitRow` shows the first that
        fits, measured, re-fitted on every render and width change."""

        assert "white-space:nowrap;flex:none}" in SOURCE
        assert "min-width:0;overflow:hidden;text-overflow:ellipsis" in SOURCE
        assert "@container trains" not in SOURCE
        rows = SOURCE[SOURCE.index("function trainList("):]
        rows = rows[:rows.index("\n}\n")]
        assert "trainForms(t, !!tag)" in rows
        assert 'forms.map((f, k) => `<span${k ? " hidden" : ""}>${f}</span>`)' in rows
        fit = SOURCE[SOURCE.index("function fitRow("):]
        fit = fit[:fit.index("\n}\n")]
        assert "dr.scrollWidth <= dr.clientWidth" in fit and 'row.classList.add("tight")' in fit
        assert "new ResizeObserver(" in SOURCE
        assert 'new MutationObserver(pastCharts(() => fitTrains(strip)))' in SOURCE
        assert 'for (const strip of PAGE_CHAINS.map((chain) => pg(chain, "conditions"))) {' in SOURCE

    def test_degrees_whenever_there_is_room_but_not_beside_a_tag_on_two(self):
        """Degrees on an untagged row and on a tagged one with one direction;
        a tagged row with two names them by point at most. The last form is
        always one point, the larger direction's -- on an untagged row with
        one direction too since 2026-11-28 (owner's call: in "Both" the
        height column takes an origin mark's lane, and at 320 px "SSW 204°"
        ran up to 20 px past the list)."""

        node = shutil.which("node")
        if node is None:
            pytest.skip("node is not available")
        fns = ""
        for name in ("compass", "point", "headings", "fromText", "trainForms"):
            start = SOURCE.index(f"function {name}(")
            fns += SOURCE[start:SOURCE.index("\n}\n", start) + 2]
        split = "{from_deg: 234, lobes: [[258, 0.48], [180, 0.28]]}"
        script = (fns
                  + f"console.log(JSON.stringify(trainForms({split})));\n"
                  + f"console.log(JSON.stringify(trainForms({split}, true)));\n"
                  + "console.log(JSON.stringify(trainForms({from_deg: 202})));\n"
                  + "console.log(JSON.stringify(trainForms({from_deg: 202}, true)));")
        out = subprocess.run([node, "-e", script], capture_output=True, text=True, check=True)
        assert out.stdout.splitlines() == [
            '["WSW 258° & S 180°","WSW & S","WSW"]',
            '["WSW & S","WSW"]',
            '["SSW 202°","SSW"]',
            '["SSW 202°","SSW"]',
        ]

    def test_the_leading_train_is_emphasised(self):
        assert 'i === 0 ? " lead"' in SOURCE
        assert ".train.lead" in SOURCE

    def test_wind_sea_is_labelled(self):
        assert "wind sea" in TEXT

    def test_the_break_card_lists_its_own_trains_under_the_window_figure(self):
        """Untitled since 2026-09-25, as the buoy tab's are. What says these
        are the trains reaching the break rather than the buoy's is that they
        are the break's own list, directly under its "in window" figure, on
        its own tab."""

        card = SOURCE[SOURCE.index("function breakPanel"):]
        card = card[:card.index("function buoyPanel")]
        assert "trainList(c.trains, {drawn, aged, headline: c.hsWindow," in card and "buoy.trains" not in card
        assert card.index("in window") < card.index("trainList(c.trains, {drawn, aged, headline: c.hsWindow,")

    def test_the_swell_card_is_styled_like_wind_and_tide(self):
        """Same .cond card in the same strip, not a dashed aside."""

        swell = SOURCE.index('label: "Swell"')
        assert SOURCE.count('class="cond"') >= 2
        assert SOURCE.rindex('<div class="cond swell"', 0, swell) > 0

    def test_the_footer_does_not_describe_the_forecast_on_the_observed_tab(self):
        """Printing a model's build time and spread under a measurement would
        attribute the model's properties to the observation."""

        now = INFO[INFO.index("function renderNow"):]
        now = now[:now.index("\n}\n")]
        assert "nothing here is measured at the sand" in re.sub(r"\s+", " ", now)
        assert "DATA" not in now and "spread_assumption" not in now


class TestTheSwellCardIsOnBothTabs:
    """It was built into the Now branch only, so the Forecast tab had wind and
    tide but nothing for the swell the page is actually about."""

    def test_one_builder_serves_both_chains(self):
        assert "function swellCard" in SOURCE
        assert SOURCE.count("rows.push(swellCard({") == 2

    def test_the_observed_card_names_its_measurement(self):
        # The NDBC id moved into the feed's pill on the countdown line, and the
        # place and the measurement into pills of their own (2026-10-11).
        # Since the owner's call later that day, the place alone.
        assert "placeWhen(buoyPlace(NOW.station_name, NOW.station), NOW.observed_utc)" in SOURCE
        assert "Spectral wave data" not in SOURCE[SOURCE.index("const buoyPlace"):][:200]

    def test_the_forecast_card_names_its_model(self):
        # The buoy, the model and how it was read, then the run (2026-10-15).
        assert "const anchor = feedName(DATA.station);" in SOURCE
        # One model name whichever product the run was read from (owner's
        # call, 2026-10-15): no "partitions" pill.
        assert 'due: modelPills("fc-swell", anchor, "GFS-Wave", run),' in SOURCE
        assert "GFS-Wave partitions" not in SOURCE

    def test_every_forecast_hour_names_its_run_past_or_future(self):
        """One run on every hour (owner's decision, 2026-09-27): the run's
        time is itself what tells a past hour from the current run, so past
        and future swell cards carry the same pills and nothing is appended
        to a past one. A pill since 2026-10-15: "Oct 15 at 5:00 AM, 9 h
        ahead"."""

        assert "return `${pillWhen(run)}${lead}`;" in SOURCE
        assert "const lead = step.lead_h != null ? `, ${step.lead_h} h ahead` : \"\";" in SOURCE
        assert "what this page showed for that hour" not in SOURCE
        assert "fromLine" not in SOURCE
        # The swell ends on it (the model wind's pills went with its reading,
        # owner's request, 2026-11-30).
        assert SOURCE.count('"GFS-Wave", run)') == 1

    def test_the_forecast_card_reads_the_per_hour_buoy_series(self):
        assert "(DATA.buoy || []).find" in SOURCE
        assert "b.valid_utc === step.valid_utc" in SOURCE

    def test_a_cycle_without_a_spectrum_says_why_there_are_no_trains(self):
        assert "spectral product was unavailable" in TEXT


class TestTheBreaksAreTabsOfTheSwellCard:
    """One Swell card: a tab per break, ranked by window energy, and the buoy
    always last. The ranking is the page's claim -- which break holds more of
    the swell -- stated before a number is read."""

    RANK_CASES = [
        # (window energies north, center, south) -> expected tab order
        ((0.683, 0.750, 0.822), ["coronado_south", "coronado_center", "coronado_north"]),
        ((0.90, 0.40, 0.60), ["coronado_north", "coronado_south", "coronado_center"]),
        # A tie falls back to north-to-south, never to file order.
        ((0.50, 0.50, 0.50), ["coronado_north", "coronado_center", "coronado_south"]),
        # A missing number is not ranked above a real one, even a zero.
        ((None, 0.0, 0.30), ["coronado_south", "coronado_center", "coronado_north"]),
    ]

    def test_breaks_are_ranked_by_window_energy(self):
        """Ran in node: the comparator's handling of ties and missing numbers
        is arithmetic, and a grep cannot tell a correct sort from a wrong one.
        The cards are fed in south-to-north order so a sort that fell back to
        input order on a tie would fail the tie case."""

        node = shutil.which("node")
        if node is None:
            pytest.skip("node is not available")

        order = SOURCE[SOURCE.index("const ORDER ="):]
        order = order[:order.index("\n") + 1]
        start = SOURCE.index("function rankByEnergy(cards) {")
        body = SOURCE[start:SOURCE.index("\n}\n", start) + 2]
        ids = ["coronado_north", "coronado_center", "coronado_south"]
        lines = []
        for energies, _ in self.RANK_CASES:
            cards = [{"id": i, "hsWindow": e} for i, e in zip(ids, energies)][::-1]
            lines.append(f"console.log(JSON.stringify(rankByEnergy({json.dumps(cards)})"
                         ".map((c) => c.id)));")
        out = subprocess.run([node, "-e", order + body + "\n" + "\n".join(lines)],
                             capture_output=True, text=True, check=True).stdout
        got = [json.loads(line) for line in out.splitlines() if line.strip()]
        assert got == [want for _, want in self.RANK_CASES]

    def test_the_buoy_tab_is_always_last(self):
        card = SOURCE[SOURCE.index("function swellCard"):]
        card = card[:card.index("\n}\n")]
        assert card.index("rankByEnergy(cards") < card.index("tabs.push({id: BUOY_TAB")

    def test_the_buoy_tab_is_titled_from_the_file_not_typed(self):
        assert "const main = buoyFeed(station);" in SOURCE
        assert "const station = buoyFeed(DATA.station) || \"the buoy\";" in SOURCE
        assert "`Buoy ${station}`" not in SOURCE
        assert "station: NOW && NOW.station" in SOURCE
        assert "station: DATA.station" in SOURCE
        assert "Buoy 46232" not in SOURCE

    def test_the_break_tabs_carry_the_break_names(self):
        assert 'SHORT = {coronado_north: "North", coronado_center: "Center", coronado_south: "South"}' in SOURCE
        assert "title: SHORT[c.id] || c.name" in SOURCE

    def test_the_provenance_and_countdown_show_whichever_tab_is_open(self):
        """Every tab is the one spectrum, through an aperture or not. Inside
        the buoy's tab an overdue reading would sit behind three tabs of
        window energy derived from it with no mark on any of them."""

        card = SOURCE[SOURCE.index("function swellCard"):]
        card = card[:card.index("\n}\n")]
        # In the card's title row, above the tabs and every pane (owner's
        # design, 2026-11-08), so it shows whichever tab is open.
        assert 'headRow(`<span class="lbl">${label}</span>`, due)' in card
        card_ret = card[card.index('return `<div class="cond swell"'):]
        assert card_ret.index("headRow(") < card_ret.index("${box}")
        assert card.index('const strip = `<div class="subtabs"') < card.index('const panes = ')
        assert "${strip}${panes}" in card
        assert card.index("${strip}") < card.index('<div class="tab-tray" id="${pid("swell-tray")}"')
        panel = SOURCE[SOURCE.index("function buoyPanel"):]
        panel = panel[:panel.index("\n}\n")]
        assert 'class="src"' not in panel and "dueSpan" not in panel

    def test_it_is_a_real_tablist(self):
        assert 'class="subtabs" role="tablist"' in SOURCE
        assert 'role="tab" id="${pid(`swell-tab-${tab.id}`)}"' in SOURCE
        assert 'role="tabpanel" id="${pid(`swell-pane-${tab.id}`)}"' in SOURCE
        assert 'aria-controls="${pid(`swell-pane-${tab.id}`)}"' in SOURCE
        assert '"ArrowRight"' in SOURCE and '"ArrowLeft"' in SOURCE

    def test_the_readers_choice_survives_a_re_render(self):
        """The minute tick and the seek bar rebuild the card. A choice held by
        id survives that and a re-ranking; with no choice made, the card opens
        on the leader of the moment on screen."""

        assert "let SWELL_TAB = null" in SOURCE
        assert "tabs.some((tab) => tab.id === SWELL_TAB) ? SWELL_TAB : tabs[0].id" in SOURCE
        assert "SWELL_TAB = id" in SOURCE


class TestTheProvenanceLines:
    """The card titles were carrying what the tab and the provenance already
    said. Stripping them to the bare quantity only works if the provenance
    line underneath actually carries the rest — which moment, whose
    measurement, and how old."""

    def test_the_titles_are_bare_quantities(self):
        for label in ('label: "Swell"', '<span class="lbl">Wind</span>',
                      '<span class="lbl">Tide</span>'):
            assert label in SOURCE, label
        # The hour left the titles, and since 2026-10-15 the provenance (owner's
        # request: pills naming the source, the model and the run), so the
        # hour bar above the cards is what says which moment they describe.
        assert '$("when-label").innerHTML = whenLine(step.valid_utc);' in SOURCE

    def test_every_provenance_line_ends_in_a_full_stop(self):
        """Including the collector's own notes, which do not all carry one —
        `period` is applied at the card, not trusted to the note. The one
        exception is the countdown's own line, whose text `tickDue` writes
        with its full stop already on it."""

        assert "const period = (s) =>" in SOURCE
        assert "`Update in ${hms(due - now)}`) + stop;" in SOURCE
        # Only a countdown inside a buoy's pill drops it (2026-10-11).
        assert 'const stop = el.getAttribute("data-bare") === "1" ? "" : ".";' in SOURCE
        # A line of pills (2026-10-11) is passed as {html} and takes none.
        bare = [m for m in re.findall(r'<span class="src">\$\{(.{0,40})', SOURCE)
                if not m.startswith(("period(", "period (", "due}", "line.html || period(line)}"))]
        assert not bare, f"provenance not routed through period(): {bare}"

    def test_the_age_is_derived_from_the_timestamp_not_read_from_the_file(self):
        """now.json's `age_hours` freezes the instant the file is written, and
        the file is rebuilt once an hour, so a page showing it reported an age
        that was wrong on load and never moved afterwards."""

        assert "NOW.age_hours" not in SOURCE
        assert "Date.now() - new Date(iso).getTime()" in SOURCE
        assert "setInterval(() => show(\"now\"), 60000)" in SOURCE

    def test_the_clock_can_only_add_staleness_never_remove_it(self):
        """The build refused to call a reading current for reasons the page
        cannot see, so the flag is a floor. NOW.stale_hours carries the limit
        rather than the page keeping a second copy of it."""

        assert "NOW.stale || (observedAge != null && observedAge > limit)" in SOURCE
        assert "NOW.stale_hours" in SOURCE

        from forecast.now import STALE_HOURS, Now

        assert "stale_hours" in Now.__dataclass_fields__
        assert Now.__dataclass_fields__["stale_hours"].default == STALE_HOURS


class TestThePageRefetchesWhatItShows:
    """The page fetched both payloads once, at load, and never again.

    The minute tick re-rendered from memory, so a tab left open showed the age
    climbing and the countdown running against a payload that had stopped
    moving. With collection every ten minutes the repository was six times
    fresher than any open tab, and every improvement upstream stopped at the
    browser.
    """

    def test_both_payloads_are_refetched_on_a_timer(self):
        """One timer since 2026-12-17 (`refreshTick`): the forecast rides
        every FORECAST_EVERY-th tick rather than a second timer."""

        assert "setInterval(refreshTick, NOW_REFRESH_MS)" in SOURCE
        tick = SOURCE[SOURCE.index("function refreshTick()"):]
        tick = tick[:tick.index("\n}\n")]
        assert "refreshNow" in tick
        assert "if (REFRESH_TICKS % FORECAST_EVERY === 0) due.push(refreshSeriesAll, refreshForecast, ...ARCHIVE_REFRESHERS);" in tick
        assert "const FORECAST_EVERY = Math.round(FORECAST_REFRESH_MS / NOW_REFRESH_MS);" in SOURCE

    def test_the_observed_chain_is_refetched_at_least_as_often_as_it_is_collected(self):
        """If the page refreshed more slowly than the collector publishes, the
        page would be the bottleneck rather than the trigger — the same class
        of mismatch as a countdown promising a cadence nobody keeps."""

        from forecast.now import COLLECT_INTERVAL_MIN

        found = re.search(r"const NOW_REFRESH_MS = (\d+) \* 60 \* 1000", SOURCE)
        assert found, "NOW_REFRESH_MS is not in the minutes form this test reads"
        assert int(found.group(1)) <= COLLECT_INTERVAL_MIN, (
            f"page refreshes every {found.group(1)} min, collector runs every "
            f"{COLLECT_INTERVAL_MIN}"
        )

    def test_the_forecast_is_refetched_far_less_often_than_the_observation(self):
        """now.json is ~6 KB and changes every collection; forecast.json is
        ~128 KB and changes four times a day. Refetching them together would be
        twenty times the bytes for nothing, on a phone at the beach."""

        now_min = int(re.search(r"const NOW_REFRESH_MS = (\d+) \* 60 \* 1000", SOURCE).group(1))
        fc = re.search(r"const FORECAST_REFRESH_MS = (\d+) \* 60 \* 1000", SOURCE)
        assert fc, "FORECAST_REFRESH_MS is not in the minutes form this test reads"
        assert int(fc.group(1)) >= now_min * 4, (
            f"forecast refreshes every {fc.group(1)} min against the observation's "
            f"{now_min} — not enough separation to be worth two timers"
        )

    def test_a_failed_refresh_keeps_what_is_on_screen(self):
        """A lost request is the normal case on a phone at the beach, not the
        exception. Blanking the page for one would be worse than showing a
        reading whose own age line already says how old it is."""

        for fn in ("function refreshNow()", "function refreshForecast()"):
            start = SOURCE.index(fn)
            body = SOURCE[start:SOURCE.index("\n}\n", start)]
            assert ".catch(() => null)" in body, f"{fn} does not swallow a failed fetch"
            assert "r.ok ? r.json() : null" in body, f"{fn} treats a non-200 as data"

    def test_an_unchanged_payload_does_not_re_render(self):
        assert "observed.generated_utc === NOW.generated_utc" in SOURCE
        assert "data.generated_utc === DATA.generated_utc" in SOURCE

    def test_a_new_cycle_keeps_the_hour_the_reader_chose(self):
        """A refresh that yanked someone from +48 h back to now would be a
        worse bug than the staleness it fixes. `adoptForecast` takes the
        valid_utc on screen and puts them back on it when the new cycle still
        carries that hour."""

        assert "adoptForecast(data, currentHour())" in SOURCE
        assert "function currentHour()" in SOURCE
        assert "STEPS.findIndex((step) => step.valid_utc === keep)" in SOURCE

    def test_boot_and_the_refresh_build_the_forecast_state_the_same_way(self):
        """A new cycle changes which hours exist, so the picker has to be
        rebuilt against them. Two code paths doing that separately is how one
        of them ends up offering indices into an array that no longer has that
        shape."""

        assert SOURCE.count("function adoptForecast(") == 1
        assert "if (!adoptForecast(data, null)) return;" in SOURCE


class TestAnUpdateAnnouncesItself:
    """A refresh that silently swapped the numbers would make the whole point
    of collecting every ten minutes invisible."""

    def test_every_card_carries_a_stable_key(self):
        """Keyed rather than positional: the swell tabs re-rank by energy, so a
        card can move in the strip without its contents changing."""

        # swell, then wind/tide on both tabs, and wind/tide again for an
        # earlier run's hour, which carries only the measurement; and on a
        # wide screen the swell again, with the buoys and the charts as cards
        # of their own (in the markup: the CSS's [data-card="…"] selectors
        # are not cards). The Sun card went on 2026-11-30 (owner's request).
        assert len(re.findall(r'(?<!\[)data-card="', SOURCE)) == 11
        assert 'data-card="swell"' in SOURCE and 'data-card="week"' in SOURCE
        assert 'data-card="buoys"' in SOURCE and 'data-card="charts"' in SOURCE

    def test_the_flash_compares_either_side_of_the_same_render(self):
        """The snapshot and the comparison must straddle one re-render. Across
        any longer gap every card differs, because the age and the countdown
        are always moving."""

        start = SOURCE.index("function showAndFlash(only = null)")
        body = SOURCE[start:SOURCE.index("\n}\n", start)]
        assert body.index("cardText()") < body.index("show(only);\n") < body.index("flashChanged")
        # A chain drawn out of view is drawn without one: nothing to compare.
        assert "if (only != null && only !== viewChain()) { show(only); return; }" in body

    def test_clock_derived_text_is_excluded_from_the_comparison(self):
        """Measured: without this the wind card flashed alongside the tide on a
        refresh that only moved the tide. `show()` re-runs `tickDue`, so a
        snapshot and a render either side of a second boundary disagree on the
        countdown — and at a minute boundary, on the age.

        Both are marked in the DOM rather than stripped by pattern, so the rule
        survives the wording changing."""

        # The roses' frames move ten times a second on their own clock, so
        # they are volatile too (forecast.rose).
        assert 'const VOLATILE = "[data-due], .age, [data-rose-live]"' in SOURCE
        assert 'copy.querySelectorAll(VOLATILE).forEach((v) => v.remove())' in SOURCE
        assert '<span class="age">${age}</span>' in SOURCE

    def test_navigation_does_not_flash(self):
        """Stepping the forecast to +48 h re-renders without a refresh. Only
        an update's landing goes through `showAndFlash`."""

        assert SOURCE.count("showAndFlash(") == 1          # the definition
        assert SOURCE.count("showAndFlash") == 2           # and the landing
        assert "drawAsks(all.filter((ask) => ask.flash), showAndFlash);" in SOURCE
        for nav in ('$("earlier").onclick', '$("later").onclick', '$("when").onchange',
                    '$("when-hour").onchange'):
            start = SOURCE.index(nav)
            assert "showAndFlash" not in SOURCE[start:start + 200], f"{nav} flashes"

    def test_the_flash_settles_back_rather_than_ending_on_a_literal(self):
        """Animating to a fixed colour would be wrong in one of the two themes.
        Each keyframe sets only `from`, so the card returns to whatever it
        rests at."""

        assert "@keyframes freshen" in SOURCE
        assert "from { border-color: var(--surf); background: var(--surf-wash); }" in SOURCE
        assert "from { color: var(--surf); }" in SOURCE
        assert ".cond.fresh .val, .cond.fresh .src" in SOURCE

    def test_an_update_is_worth_noticing_not_enduring(self):
        assert "prefers-reduced-motion: reduce" in SOURCE
        start = SOURCE.index("prefers-reduced-motion: reduce")
        assert "animation: none" in SOURCE[start:start + 200]


def _body(name):
    start = SOURCE.index(f"function {name}(")
    return SOURCE[start:SOURCE.index("\n}\n", start)]


REFRESHERS = ("refreshNow", "refreshMeasured", "refreshSeries", "refreshWindTide", "refreshOrigins",
              "refreshBuoys", "refreshBriefing", "refreshAlerts", "refreshSeriesAll", "refreshForecast")


class TestAnUpdateLandsOnce:
    """Every collection publishes all of LIVE's payloads at once, and the page
    drew each as it landed: six redraws of LIVE within a second, two flashing
    and four not, each rebuilding the cards and so cutting any flash running.

    Measured in Chromium, 2026-12-17 (the published page, twelve refreshes
    after a publish, payload delays 40-640 ms, 390 and 1400 px): 2 of 34
    card flashes reached the end of their fade, the median on screen 83 ms
    of 1800. Hidden, the flash ran out unseen, waited for the window, or was
    replaced by the minute's redraw, by how the browser treated the window.
    With the update landing once and a running flash carried across a
    redraw, measured the same way: see docs/design/app_surface.md, "Refresh
    and redraw".
    """

    def test_one_timer_fetches_every_payload(self):
        assert re.findall(r"setInterval\(refresh\w*", SOURCE) == ["setInterval(refreshTick"]
        tick = _body("refreshTick")
        for fn in REFRESHERS:
            assert fn in tick, f"{fn} is not on the tick"
        assert "refreshTogether(due);" in tick

    def test_the_forecast_rides_a_whole_number_of_ticks(self):
        """`FORECAST_EVERY` rounds: a forecast interval that was not a whole
        number of observation ticks would be silently moved."""

        now_min = int(re.search(r"const NOW_REFRESH_MS = (\d+) \* 60 \* 1000", SOURCE).group(1))
        fc_min = int(re.search(r"const FORECAST_REFRESH_MS = (\d+) \* 60 \* 1000", SOURCE).group(1))
        assert fc_min % now_min == 0

    def test_no_refresher_draws(self):
        """A refresher answers with what it would change; only the landing
        draws, so what arrives together is drawn together."""

        for fn in REFRESHERS:
            body = _body(fn)
            for draw in ("show(", "showAndFlash", "drawPage(", "innerHTML"):
                assert draw not in body, f"{fn} draws ({draw})"
            assert "adopt: () =>" in body, f"{fn} adopts outside its ask"

    def test_what_arrives_together_is_drawn_together(self):
        together = _body("refreshTogether")
        assert "Promise.race([Promise.all(each), wait])" in together
        assert "if (open) asks.push(ask); else landUpdate([ask]);" in together
        assert "const TICK_WAIT_MS = 3000;" in SOURCE

    def test_the_quiet_payloads_land_before_the_cards_are_read(self):
        """The flash compares the cards either side of one render: the
        payloads that never flash are drawn first, in the same task, so a
        change of theirs is never read as one of the flashing payloads'."""

        land = _body("landUpdate")
        quiet = land.index("drawAsks(all.filter((ask) => !ask.flash), show);")
        loud = land.index("drawAsks(all.filter((ask) => ask.flash), showAndFlash);")
        assert quiet < loud
        draw = _body("drawAsks")
        assert draw.index("ask.adopt()") < draw.index("draw(chains.size === 1")

    def test_an_update_waits_until_it_can_be_seen(self):
        """Owner's call, 2026-12-17: what changed while the reader was away
        flashes when they are back. Hidden, or under a finger, the update
        waits unadopted and lands the moment it can."""

        assert ('const landable = () => document.visibilityState !== "hidden" '
                "&& !pagerBusy() && !GESTURE;") in SOURCE
        land = _body("landUpdate")
        assert land.index("asks.forEach((ask) => WAITING.set(ask.name, ask));") < land.index("if (!landable())")
        assert land.index("if (!landable())") < land.index("WAITING.clear();")
        assert 'document.addEventListener("visibilitychange", () => landUpdate([]));' in SOURCE

    def test_the_first_fill_does_not_flash(self):
        assert "refreshTogether([refreshOrigins, refreshBuoys, refreshBriefing, refreshWaterMap, refreshAlerts]);" in SOURCE
        assert "flash: BUOYS != null" in _body("refreshBuoys")

    def test_a_redraw_carries_a_running_flash(self):
        """A tap, a width change or the minute's redraw can still land inside
        a flash: the card that replaces a flashing one takes it up where it
        was. Its progress, not `currentTime`, which a carried flash's negative
        delay has already moved on (measured: carrying `currentTime` set each
        carried flash back, to ~2.1 s on screen)."""

        assert 'pg(CHAIN, "conditions").innerHTML' not in SOURCE
        assert SOURCE.count('writeCards(pg(CHAIN, "conditions"), rows.join(""));') == 2
        write = _body("writeCards")
        assert "const at = flashAt(el);" in write
        assert "return (a.currentTime || 0) - a.effect.getTiming().delay;" in _body("flashAt")
        assert write.index("strip.innerHTML = html;") < write.index("flashCard(el, at)")
        assert ".cond.fresh, .cond.fresh .val, .cond.fresh .src { animation-delay: var(--fresh-delay, 0ms); }" in SOURCE
        assert "flashCard(el, 0);" in _body("flashChanged")

    def test_a_flash_ends_where_it_ends(self):
        """Owner's report, 2026-12-18: with the Swell tray open, every break
        tab switched to replayed the flash on its number for up to a minute.
        The card kept `.fresh` until the next redraw, and a CSS animation in
        a hidden pane starts when the pane is shown. Measured in Chromium:
        switches 3, 20 and 45 s after an update each began a new flash, and
        one 600 ms in began the number's at 33 ms with the card at 717; with
        this, none after the fade, and 667 against 717 during it."""

        assert "    wireFlash(strip);\n" in SOURCE
        wire = _body("wireFlash")
        # Gone when the card's fade ends or is cut short...
        assert 'strip.addEventListener("animationend", over);' in wire
        assert 'strip.addEventListener("animationcancel", over);' in wire
        # ...but not when a restart cancels the fade it replaces.
        over = wire[wire.index("const over"):wire.index('strip.addEventListener("animationend"')]
        assert 'e.animationName !== "freshen"' in over
        assert over.index("if (flashAt(card) != null) return;") < over.index('card.classList.remove("fresh");')
        # A part of the card shown during the fade joins it where it is.
        assert 'attributeFilter: ["hidden"]' in wire
        assert 'target.style.setProperty("--fresh-delay", `${-Math.round(at)}ms`);' in wire


class TestTheUpdateCountdown:
    """"Next update expected in h:mm:ss" is a claim about ARRIVAL, and a claim
    that can be wrong needs to be able to say so on screen."""

    def test_the_countdown_targets_when_it_will_be_DISPLAYED(self):
        """`next_expected` is when a newer reading should be in now.json. The
        reader sees nothing until the page refetches, so the last leg is added
        on the page, where it is known. Without it the countdown reached zero
        while the file was already fresh and the screen had not caught up —
        the page reporting its own latency as the source being late."""

        assert "new Date(ms + NOW_REFRESH_MS).toISOString()" in SOURCE
        # Applied to BOTH instants: a late bound that skipped the refresh leg
        # would redden the card for the page's own latency.
        assert "plusRefresh(at)" in SOURCE
        assert "plusRefresh((Number.isFinite(lateAt)" in SOURCE

    def test_the_publish_leg_delays_red_and_never_the_countdown(self):
        """Both instants in now.json are collection marks, and the new file
        reaches the page minutes after its run's mark. Charging that to the
        late instant keeps "Update due" on screen while it publishes; charging
        it to the due instant would move every countdown (BRIEFING §46).

        The leg must at least cover the run's own measured publish time,
        p95 2.5 min after the mark on 23 Oct."""

        found = re.search(r"const PUBLISH_LEG_MS = (\d+) \* 60 \* 1000", SOURCE)
        assert found, "PUBLISH_LEG_MS is not in the minutes form this test reads"
        assert int(found.group(1)) >= 3
        assert "due: plusRefresh(at)," in SOURCE
        assert "Math.max(lateAt, at) : at) + PUBLISH_LEG_MS)" in SOURCE
        assert SOURCE.index("const PUBLISH_LEG_MS") < SOURCE.index("function dueSpan")

    def test_the_refresh_interval_is_declared_before_the_countdown_uses_it(self):
        """`dueSpan` reads NOW_REFRESH_MS. A `const` used above its own line is
        a ReferenceError waiting for the first caller that moves."""

        assert SOURCE.index("const NOW_REFRESH_MS") < SOURCE.index("function dueSpan")

    def test_the_deadline_is_published_absolute_and_counted_down_here(self):
        """BRIEFING §18: a now-relative number frozen into a static file is
        wrong for most of the hour it spends on screen. now.json publishes the
        INSTANT each card is waiting on; the page does the arithmetic against
        the reader's own clock, exactly as it already does for "2 h ago"."""

        from forecast.now import Now

        assert "next_expected" in Now.__dataclass_fields__
        assert "NOW.next_expected" in SOURCE
        # Derived in the browser, not read out of the file.
        assert "Date.now()" in SOURCE

    def test_an_elapsed_deadline_goes_overdue_rather_than_rolling_on(self):
        """A countdown that silently restarted at the next slot would have
        looked healthy through all 16.2 days 46232 was dark. Same fault as the
        staleness alert that never visibly fired and the archive job that read
        a 404 as "no cycle this hour" for three days: monitoring that only
        shows the failure it expects."""

        assert "Overdue ${hms(now - late)}" in SOURCE
        assert "Update in ${hms(due - now)}" in SOURCE
        assert 'el.classList.toggle("over", now >= late || forced)' in SOURCE

    def test_a_due_update_is_not_yet_an_accusation(self):
        """Red is reserved for `overdue_after`, not `next_expected`.

        A publication delay is a distribution, so the instant an update becomes
        expected is not the instant its absence is a fault. The swell is the
        case that forced the split: its spectra usually land by H+15 but one
        measured hour took H+35, so a single deadline either reddened that hour
        or quoted H+27 to every other one -- and it quoted H+27, which is how an
        hourly source came to promise 100 minutes from stamp to screen.

        Between the two the card says the update is due, in the resting colour.
        A card that is red whenever a source runs at the slow end of its own
        measured range is the card nobody reads on the day collection dies."""

        assert ': now >= due ? "Update due"' in SOURCE
        # And the red class keys off `late`, never `due`.
        assert 'toggle("over", now >= due' not in SOURCE

    def test_both_instants_are_published_and_read(self):
        """`overdue_after` is computed in now.py beside `next_expected`, from the
        same reading, so the two cannot drift apart per card."""

        from forecast.now import Now

        assert "overdue_after" in Now.__dataclass_fields__
        assert "NOW.overdue_after" in SOURCE
        for source in ("swell", "wind", "tide"):
            assert f"late.{source}" in SOURCE

    def test_a_payload_without_the_late_bound_still_reddens(self):
        """`overdue_after` is newer than the pages already published. A bundle
        that predates it must behave as it did before the split -- the old
        single deadline doing both jobs -- rather than never turning red, which
        is the failure mode this project has now met three times."""

        assert "Math.max(lateAt, at) : at" in SOURCE
        assert "Math.max(parsedLate, due) : due" in SOURCE

    def test_a_forced_overdue_with_no_elapsed_deadline_shows_no_figure(self):
        """`forceOver` says the build refused the reading for a reason that is
        not its age. "Overdue -0:04:11" would be worse than saying nothing,
        so only a genuinely elapsed deadline gets a number."""

        assert ': forced ? "Overdue"' in SOURCE

    def test_each_card_counts_down_its_own_source(self):
        """The point of three countdowns rather than one banner: when a single
        source stops, its card is the only one that runs overdue. A banner over
        all three could not say which."""

        assert "due.swell" in SOURCE
        assert "due.wind" in SOURCE
        assert "due.tide" in SOURCE

    def test_the_second_tick_does_not_redraw_the_whole_page(self):
        """The minute tick re-renders and is right for "2 h ago". A clock that
        moves every second rewriting every card sixty times a minute is not."""

        assert "setInterval(tickDue, 1000)" in SOURCE
        assert "document.querySelectorAll(\"[data-due]\")" in SOURCE

    HMS_CASES = [
        (0, "0 s"),                     # no leading zero (owner's call, 2026-11-08)
        (1_000, "1 s"),
        (42_000, "42 s"),
        (59_000, "59 s"),
        (60_000, "1:00"),
        (3_542_000, "59:02"),
        (3_599_000, "59:59"),
        (3_600_000, "1:00:00"),         # the hour appears only once there is one
        (45_296_000, "12:34:56"),
        (86_399_000, "23:59:59"),       # last second before a day exists
        (86_400_000, "1 d 0:00:00"),
        (360_000_000, "4 d 4:00:00"),
        (1_400_000_000, "16 d 4:53:20"),  # 46232's outage, as a reader meets it
        (-5_000, "5 s"),               # sign is carried by the wording, not here
    ]

    def test_the_clock_drops_units_it_does_not_need(self):
        """Ran in node: "0:1:5" versus "0:01:05" is a property of the
        arithmetic and a grep cannot tell them apart.

        Leading units are dropped while they are zero, so a card read at a
        glance does not spend three characters saying "0:".

        Hours previously ran on without wrapping, so an outage would read as
        one number. That produced "389:00:00" for 46232's sixteen dark days,
        which is one number and not a legible one; past 24 h it now reads
        "16 d 4:53:20"."""

        node = shutil.which("node")
        if node is None:
            pytest.skip("node is not available")

        start = SOURCE.index("const pad2 =")
        body = SOURCE[start:SOURCE.index("\n}\n", SOURCE.index("function hms(ms) {")) + 2]
        script = body + "\n" + "\n".join(
            f"console.log(JSON.stringify(hms({ms!r})));" for ms, _ in self.HMS_CASES
        )
        out = subprocess.run([node, "-e", script], capture_output=True, text=True,
                             check=True).stdout.split("\n")
        got = [json.loads(line) for line in out if line.strip()]
        assert got == [want for _, want in self.HMS_CASES]

    def test_a_card_with_no_reading_gets_no_countdown(self):
        """Counting down to the next wind observation under "not collected"
        would promise a replacement for something that was never there."""

        assert ("${windHeard(wind)\n        // Across from the title (owner's design, 2026-11-08), as the swell card's.\n"
                "        ? feedPills(`METAR ${wind.station}`, wind.observed_utc, due.wind, late.wind) : \"\"}") in SOURCE
        assert ("${tide.height_m != null\n        // The gauge the numbers are carried from, across from the title.\n"
                "        ? feedPills(`NOAA ${NOW.tide_station}`, tide.observed_utc, due.tide, late.tide) : \"\"}") in SOURCE


class TestTheCdnCannotServeAStalePayload:
    """GitHub Pages serves everything through Fastly with `Cache-Control:
    max-age=600` and offers no way to change it. Ten minutes of permitted
    staleness against a ten-minute collection cadence means a cache HIT can hand
    a reader a payload one whole collection behind -- whose own age line would
    then be honest about a reading that had already been superseded.

    Measured on the live bundle 2026-09-25T15:48:58Z: `max-age=600`, `Age: 0`,
    `x-cache: MISS`, `Last-Modified 15:45:44`. That response came from origin and
    was not stale, so `cache: "no-store"` was honoured there -- but honouring a
    client `no-cache` is Fastly configuration rather than a guarantee, and it
    says nothing about what another edge node holds for the next reader."""

    def test_every_payload_fetch_carries_a_unique_url(self):
        """A bare `fetch(SOURCE)` is one a shared cache is free to answer."""

        assert 'fetch(SOURCE,' not in SOURCE
        assert 'fetch(NOW_SOURCE,' not in SOURCE
        assert SOURCE.count("fetch(fresh(SOURCE)") == 2       # boot + refresh
        assert SOURCE.count("fetch(fresh(NOW_SOURCE)") == 2
        assert SOURCE.count("fetch(fresh(MEASURED_SOURCE)") == 2
        assert SOURCE.count("fetch(fresh(SERIES_SOURCE)") == 2
        assert SOURCE.count("fetch(fresh(SERIES_ALL_SOURCE)") == 2   # asked for + hourly
        assert SOURCE.count("fetch(fresh(WINDTIDE_SOURCE)") == 2
        assert SOURCE.count("fetch(fresh(ORIGINS_SOURCE)") == 1     # boot and hourly, one function
        assert SOURCE.count("fetch(fresh(BUOYS_ALL_SOURCE)") == 1   # with series_all, once
        assert SOURCE.count("fetch(fresh(BRIEFING_SOURCE)") == 1    # boot and hourly, one function
        assert SOURCE.count("fetch(fresh(ALERTS_SOURCE)") == 1      # boot and hourly, one function

    def test_no_store_is_kept_as_well(self):
        """Different caches. The query parameter defeats shared ones; `no-store`
        defeats this browser's own. Dropping either leaves a gap."""

        # 19 since 2026-11-10: the Swell card map's map.json and fill.json;
        # 20 since 2026-12-01: quotes.json; 23 since 2026-12-23: the charts'
        # archives, windtide_all.json, the forecast's three, and their refresh;
        # 24 since 2026-12-24: the Briefing's water quality map.
        assert SOURCE.count('{cache: "no-store"}') == 24

    def test_fresh_appends_without_breaking_an_existing_query(self):
        """`SOURCE` is overridable via `?data=`, so the URL may already carry a
        query string. Ran in node: whether the separator is `?` or `&` is
        arithmetic on the input, and a grep cannot tell a correct one from a
        broken one."""

        node = shutil.which("node")
        if node is None:
            pytest.skip("node is not available")

        start = SOURCE.index("function fresh(url) {")
        body = SOURCE[start:SOURCE.index("\n}\n", start) + 2]
        script = body + """
const plain = fresh("now.json");
const queried = fresh("d.json?data=x");
console.log(JSON.stringify({
  plain, queried,
  plainOnce: (plain.match(/\\?/g) || []).length,
  queriedKeeps: queried.includes("data=x"),
  queriedJoins: queried.includes("?data=x&v="),
  unique: fresh("a") !== fresh("a") || Date.now() === Date.now(),
}));
"""
        got = json.loads(subprocess.run([node, "-e", script], capture_output=True,
                                        text=True, check=True).stdout)
        assert got["plainOnce"] == 1, got["plain"]
        assert got["plain"].startswith("now.json?v=")
        assert got["queriedKeeps"], got["queried"]
        assert got["queriedJoins"], got["queried"]


class TestTheAgeFormatter:
    """Ran in node, because "1.02 h ago" versus "1 h 1 min ago" is a property
    of the arithmetic and a grep cannot tell them apart."""

    CASES = [
        (0.0, "just now"),
        (0.4 / 60, "just now"),
        (1.0 / 60, "1 min ago"),
        (59.0 / 60, "59 min ago"),
        (1.0, "1 h ago"),
        (1.02, "1 h 1 min ago"),
        (2.5, "2 h 30 min ago"),
        (23.99, "23 h 59 min ago"),  # the last minute before a day
        (24.0, "1 d ago"),
        (25.0, "1 d 1 h ago"),
        (31.52, "1 d 7 h ago"),      # no minutes past a day
        (24 * 16 + 4.9, "16 d 4 h ago"),
        (-1.0, "just now"),          # a reader's clock behind the buoy's
    ]

    def test_it_reads_in_hours_and_minutes(self):
        node = shutil.which("node")
        if node is None:
            pytest.skip("node is not available")

        start = SOURCE.index("function ago(hours) {")
        body = SOURCE[start:SOURCE.index("\n}\n", start) + 2]

        script = body + "\n" + "\n".join(
            f"console.log(JSON.stringify(ago({hours!r})));" for hours, _ in self.CASES
        )
        out = subprocess.run([node, "-e", script], capture_output=True, text=True,
                             check=True).stdout.split("\n")
        got = [json.loads(line) for line in out if line.strip()]
        assert got == [want for _, want in self.CASES]

    def test_a_missing_timestamp_produces_no_age_rather_than_a_guess(self):
        node = shutil.which("node")
        if node is None:
            pytest.skip("node is not available")

        start = SOURCE.index("function ageHours(iso) {")
        body = SOURCE[start:SOURCE.index("\n}\n", start) + 2]
        out = subprocess.run(
            [node, "-e", body + '\nconsole.log(JSON.stringify(['
                          'ageHours(null), ageHours(""), ageHours("not a date")]));'],
            capture_output=True, text=True, check=True).stdout
        assert json.loads(out) == [None, None, None]


class TestTheTideSaysWhichWayItIsGoing:
    """A water level alone does not tell anyone whether to go now or in three
    hours. The day's curve does -- and on LIVE it is a prediction sitting on
    a tab that is otherwise measurements only, so the card has to say so.
    The turn line ("next low 2.5 ft at 7:53 PM", "rising to") went on
    2026-12-03 (owner's request, B of two mocked): the curve's first turn in
    ink is the next turn, and its box's pills say it is predicted."""

    def test_no_turn_line_is_left(self):
        for gone in ("turnLine", "nextTurn", "turnClock", "{tagged: true, named: true}"):
            assert gone not in SOURCE, gone

    def test_the_page_never_differences_the_level(self):
        """Measured, differencing the water level reads backwards on 19.5% of
        6-minute samples. The page has the measured series available and must
        not be tempted by it."""

        for tempting in ("tide.height_m -", "- prevTide", "slope("):
            assert tempting not in SOURCE, tempting

    def test_the_observed_tab_marks_the_curve_as_a_prediction(self):
        """The level above it is measured. An unlabelled curve would make the
        whole card read as an observation: its box says "Predicted" and the
        harmonic prediction with the departure it carries."""

        day = SOURCE[SOURCE.index("function tideDay(B) {"):]
        day = day[:day.index("\n}\n")]
        assert ('tideBox(`Today${tideZone(B.tide || {})}`, headPills(harmonicPill((B.tide || {}).departure_m), "Predicted"),'
                in day)

    def test_the_forecast_box_says_its_span_and_repeats_no_pill(self):
        """Everything on that tab is a model, and the card's own pills say so."""

        fc = SOURCE[SOURCE.index("function fcTideDay(step, tide) {"):]
        fc = fc[:fc.index("\n}\n")]
        assert 'return tideBox(`24 hr${tideZone(B.tide)}`, "", briefTideBlock(rows, B,' in fc

    def test_the_measured_rate_sits_beside_the_height_and_is_only_shown(self):
        """forecast.tiderate works it out; the page reads `motion` and
        `rate_m_h` and never differences the level (the test above keeps
        "slope(" off the page)."""

        assert "`<span>${height(tide.height_m)}</span>` + tideRate(tide)" in SOURCE
        body = SOURCE[SOURCE.index("function tideRate("):]
        body = body[:body.index("\n}\n")]
        assert "tide.motion" in body and "tide.rate_m_h" in body
        assert "BRIEF_ARROW" in body              # the Briefing's own marks
        assert "dual(" in body                    # the page's one unit path
        assert "height_m" not in body

    def test_the_rate_greys_with_the_height(self):
        """It is the same reading, so its arrowhead greys as its text does."""

        assert ":is(#now-conditions,#fc-conditions) [data-aged-at].aged .rate-arr{fill:var(--faint)}" in SOURCE

    def test_the_rate_sits_22px_from_the_height_and_wraps_flush_left(self):
        """Owner's pick, 2026-11-17: 22 px between the height and the rate,
        from 10. A flex column gap, not a margin, so a reading too wide for
        one line (a low below zero in "Both" at 320 px) wraps the rate under
        the height flush left; a margin indented it. The height is one item,
        its metric inside, so no gap opens inside "3.8 ft (1.16 m)"."""

        css = SOURCE[:SOURCE.index("</style>")]
        assert ".cond .val.tide-val{display:flex;flex-wrap:wrap;align-items:baseline;column-gap:22px}" in css
        rate = css[css.index(".cond .val .rate{"):]
        rate = rate[:rate.index("}")]
        assert "margin" not in rate and "vertical-align" not in rate
        assert '<span class="val${tide.height_m != null ? " tide-val" : ""}"' in SOURCE

    def test_the_rate_is_the_heights_size_on_its_baseline(self):
        """Owner's request, 2026-11-24: the rate's text the size of the
        height beside it (19 px, metric 15 px), not 15 px. So the rate sets no
        size of its own, nor does its metric, and inherits `.cond .val`'s;
        its text is baseline-aligned (the arrowhead alone centred), which
        measured 0 px off the height's line where the old `top:-1px` was
        0.6 px off at equal sizes."""

        css = SOURCE[:SOURCE.index("</style>")]
        rate = css[css.index(".cond .val .rate{"):]
        rate = rate[:rate.index("}")]
        assert "font-size" not in rate and "top:" not in rate
        assert "align-items:baseline" in rate
        assert ".cond .val .rate .unit{" not in css
        assert ".rate-arr{display:block;flex:none;align-self:center;" in css



class TestTheNextTurnCountedDown:
    """Owner's request and picks, 2026-12-04 (a mock of three places, then
    two in the box): LIVE's Today box opens with a line of its own, set as
    the Offshore box's "No W or NW swell rising.": "Low turn in ~47 min",
    to the minute with its "~", "now" from 5 min before the turn to 5 after
    (forecast.turntiming measures what that covers), then the next turn.
    CO-OPS's turns, counted against the reader's clock (BRIEFING §18)."""

    def _say(self, at_min_list, events=("low", "high")):
        node = shutil.which("node")
        if node is None:
            pytest.skip("node is not available")
        fn = SOURCE[SOURCE.index("const TURN_NOW_MIN = "):]
        fn = fn[:fn.index("\nfunction turnCountdownLine()")]
        script = "const briefNum = (s) => `<b>${s}</b>`;\n" + fn + "\n" + (
                  "const T0 = Date.UTC(2026, 11, 4, 7, 9);\n"
                  "const turns = [{valid_utc: new Date(T0).toISOString(), event: '%s'},"
                  " {valid_utc: new Date(T0 + 6.5 * 3600e3).toISOString(), event: '%s'}];\n"
                  "for (const m of %s) console.log(turnCountdown(turns, T0 + m * 60e3)"
                  ".replace(/<svg[^>]*>(.*?)<\\/svg>/, (_, x) => x === TURN_SIGNAL.low ? '[low] '"
                  " : x === TURN_SIGNAL.high ? '[high] ' : '[?] ')"
                  ".replace(/<\\/?div>/g, '').replace(/<\\/?b>/g, '*') || '-');\n"
                  % (events[0], events[1], list(at_min_list)))
        out = subprocess.run([node, "-e", script], capture_output=True, text=True, check=True).stdout
        return out.splitlines()

    def test_the_words(self):
        assert self._say([-47, -127, -180, -5.5]) == [
            "[low] *Low* turn in *~47 min*", "[low] *Low* turn in *~2 h 7 min*",
            "[low] *Low* turn in *~3 h*", "[low] *Low* turn in *~6 min*"]

    def test_now_from_five_minutes_before_to_five_after(self):
        assert self._say([-5, 0, 5]) == ["[low] *Low* turn *now*"] * 3

    def test_then_the_next_turn(self):
        assert self._say([5.1, 60]) == ["[high] *High* turn in *~6 h 25 min*", "[high] *High* turn in *~5 h 30 min*"]

    def test_a_high_is_high(self):
        assert self._say([-30], ("high", "low")) == ["[high] *High* turn in *~30 min*"]

    def test_it_opens_with_the_offshore_lines_signal_and_has_no_full_stop(self):
        """Owner's request and pick, 2026-12-04 (A of four mocked): a swoop
        down into up for a low, up into down for a high, an arrowhead at its
        end, set as the Offshore lines' signal: the same class, size, grey
        and stroke, in the same grid. No full stop at the line's end."""
        body = SOURCE[SOURCE.index("const TURN_SIGNAL = {"):]
        body = body[:body.index("\n}\n")]
        assert '`<svg class="brief-signal turn-signal" viewBox="0 0 16 16" aria-hidden="true">${TURN_SIGNAL[ahead.event]}</svg>`' in body
        assert "low: '<path d=\"M2 3.5C3.8 14 10.4 14.2 13.6 4.2\"/>" in body
        assert "high: '<path d=\"M2 12.5C3.8 2 10.4 1.8 13.6 11.8\"/>" in body
        assert ".turn-signal path{stroke-linejoin:round}" in SOURCE
        assert all(not line.endswith(".") for line in self._say([-47, 0], ("low", "high")))

    def test_no_turn_ahead_is_no_line(self):
        assert self._say([6.5 * 60 + 6]) == ["-"]

    def test_it_sits_in_lives_predicted_box_under_its_title(self):
        """In the box that says Predicted, never beside the measured rate,
        and on LIVE only: the Forecast box would count from the picked hour."""
        day = SOURCE[SOURCE.index("function tideDay(B) {"):]
        day = day[:day.index("\n}\n")]
        assert "briefTideBlock(rows, B), turnCountdownLine())" in day
        assert SOURCE.count("turnCountdownLine()") == 2           # the call and its definition
        fc = SOURCE[SOURCE.index("function fcTideDay(step, tide) {"):]
        assert "turnCountdown" not in fc[:fc.index("\n}\n")]
        live = SOURCE[SOURCE.index('rows.push(`<div class="cond" data-card="tide" data-back>'):]
        live = live[:live.index("${tideDay(BRIEFING)}")]
        assert "turnCountdown" not in live and "tide_turns" not in live
        line = SOURCE[SOURCE.index("function turnCountdownLine() {"):]
        line = line[:line.index("\n}\n")]
        assert '`<div class="off-swell tide-turn" data-tide-turn>${said}</div>`' in line
        # 15 px painted under the title's ink as Offshore's line, set by the
        # box's title row (no nudge of its own), and the curve as far under
        # the line's (15 since 2026-12-22; 14 since 2026-12-20).
        assert ".tide-box > .tide-turn{" not in SOURCE
        assert ".tide-box > .tide-turn + .tide-day{margin-top:2.5px}" in SOURCE

    def test_it_counts_on_the_readers_clock_and_ticks(self):
        """BRIEFING §18: relative to now, so computed when read, and moved on
        each second with the countdowns, never frozen at the build."""
        for fn in ("function turnCountdownLine() {", "function tickTurn() {"):
            body = SOURCE[SOURCE.index(fn):]
            body = body[:body.index("\n}\n")]
            assert "turnCountdown(NOW && NOW.tide_turns, Date.now())" in body
            assert "generated_utc" not in body
        assert "setInterval(tickTurn, 1000);" in SOURCE
        body = SOURCE[SOURCE.index("function turnCountdown(turns, nowMs) {"):]
        body = body[:body.index("\n}\n")]
        assert "Date.now" not in body and "ageSpan" not in body       # a prediction is never aged
        assert "height_m" not in body                                  # a time, no units to convert

class TestEveryMeasurementSaysHowOldItIs:
    """A reading's timestamp answers "when", not "is this current". 4:52 AM is
    twelve minutes ago at breakfast and nine hours ago after work, and the
    second is a different card."""

    def test_all_five_measurement_lines_go_through_one_helper(self):
        """Three cards on Now, the Buoys tab's context buoy (2026-10-06), and
        the forecast tab's KNZY fallback. Five hand-rolled age expressions is
        five chances to drift. Every LIVE card's age is a pill since
        2026-10-11, beside its station since -12 (`feedPills`), and every
        one is aged by `ageSpan`."""

        assert "observedAt" not in SOURCE
        # The definition plus five uses: the Offshore box's 46047 since
        # 2026-11-29 (owner's pick).
        assert SOURCE.count("feedPills(") == 6
        for site in ("feedPills(`METAR ${wind.station}`, wind.observed_utc,",
                     "feedPills(`NOAA ${NOW.tide_station}`, tide.observed_utc,",
                     "now.observed_utc,\n             due, late",
                     "feedPills(`NDBC ${b.station}`, b.observed_utc,",
                     "feedPills(feedName(up.station), up.observed_utc,"):
            assert site in SOURCE, site
        assert SOURCE.count('<span class="age">') == 1
        assert SOURCE.count("ageSpan(") == 2      # the definition and feedPills

    def test_a_prediction_is_never_given_an_age(self):
        """A modelled wind or a harmonic tide is a forecast FOR a moment, not a
        reading taken AT one. "23 h ago" under next Tuesday would be nonsense,
        so their pills carry no `ageSpan`."""

        for predicted in ('modelPills("fc-swell", anchor, "GFS-Wave", run)',
                          'modelPills("fc-local-wind", "NWS", grid, issued)',
                          'modelPills("fc-tide", `NOAA ${DATA.tide_station}`, harmonicPill(tide.departure_m),',
                          'tideBox(`Today${tideZone(B.tide || {})}`, headPills(harmonicPill((B.tide || {}).departure_m), "Predicted"),'):
            assert predicted in SOURCE, predicted
            line = SOURCE[SOURCE.index(predicted):]
            assert "ageSpan" not in line[:line.index("\n")], predicted

    def test_the_age_is_not_read_from_the_frozen_field(self):
        """now.json carries `tide.age_minutes` computed at build time, and the
        file is rebuilt once an hour — BRIEFING §18 flagged it as the next
        instance of the same trap if it were ever displayed. It is displayed
        now, and it is not read from there."""

        code = "\n".join(line for line in SOURCE.splitlines()
                          if not line.lstrip().startswith("//"))
        assert "age_minutes" not in code
        assert "age_hours" not in code
        # The control: the prose explaining why they are unused is still there,
        # so this passes because the fields are unread rather than because the
        # comment stripper ate the whole file.
        assert "age_hours" in SOURCE and "age_minutes" in SOURCE


class TestTheWindowBlockSurvivesAnOlderPayload:
    """`index.html` and `forecast.json` ship in one commit and cannot drift.
    `now.json` is optional, and the publish script keeps the previous one when
    a build fails — so the page can meet an older payload shape."""

    def test_bearings_are_checked_before_they_are_drawn(self):
        assert "isFinite(w.from)" in SOURCE and "isFinite(w.to)" in SOURCE

    def test_an_unreadable_payload_is_not_reported_as_a_fact_about_the_coast(self):
        """"No open window" is a claim about the beach. A payload this page
        cannot read is a claim about the payload. Printing the first for both
        puts a false statement about the geometry on screen every time a file
        goes stale -- which is exactly when nobody is watching."""

        block = SOURCE[SOURCE.index("function windowList"):]
        block = block[:block.index("function compass")]
        assert "no open window" in block
        assert "older than the page" in block
        assert block.index("given.length") < block.index("no open window")


class TestPastHoursAreExplained:
    """The measured line is the observed chain inside a forecast card. docs.html
    says what it is and what the comparison cannot show."""

    def test_info_names_the_comparison_and_its_limit(self):
        assert 'id="time-past"' in INFO
        assert "what this page showed for that hour" in INFO_TEXT
        assert "the same chain" in INFO_TEXT
        assert "does not check the beach" in INFO_TEXT


class TestAPastHourKeepsItsCard:
    """Owner's report, 2026-09-26: the 11 AM hour, once past, had lost the
    drawing and the calculation it showed as a forecast. A past hour whose
    build kept its full hour is drawn from it, through the same card as a
    current hour; one that kept only a headline says so."""

    def _cards(self, detail):
        node = shutil.which("node")
        if node is None:
            pytest.skip("node is not available")
        fns = ""
        for name in ("cardsForForecast", "measuredAt", "pastNearshore"):
            start = SOURCE.index(f"function {name}(")
            fns += SOURCE[start:SOURCE.index("\n}\n", start) + 2]
        order = SOURCE[SOURCE.index("const ORDER ="):]
        order = order[:order.index("\n") + 1]
        hour = {"valid_utc": "2026-09-26T18:00:00Z", "hs_nearshore_m": 0.55,
                "nearshore": {"effects": {"window_hs_m": 0.8, "shoaled_hs_m": 0.41}},
                "trains": [{"hs_m": 0.51, "period_s": 10.4, "from_deg": 215}],
                "taken_by": [{"blocker": "Point Loma peninsula", "share": 0.3}]}
        entry = {"valid_utc": "2026-09-26T18:00:00Z", "cycle_utc": "2026-09-26T12:00:00Z",
                 "breaks": {"coronado_south": {"hs_m": 0.55, "hs_basis": "breaking",
                                               "depth_m": 1.4}},
                 "detail": {"breaks": {"coronado_south": hour}} if detail else None}
        script = (
            order + "let MEASURED = null; Date.now = () => Date.UTC(2026, 8, 26, 23);\n"
            "const DATA = {breaks: [{id: 'coronado_south', name: 'South', swell_window: [],"
            " hours: [{valid_utc: '2026-09-26T21:00:00Z', trains: [], nearshore: {}}]}]};\n"
            + fns +
            f"const step = {{valid_utc: '2026-09-26T18:00:00Z', from: 'past', entry: {json.dumps(entry)}}};\n"
            "const c = cardsForForecast(step)[0];\n"
            "console.log(JSON.stringify({past: !!c.past, trains: c.trains.length,"
            " takenBy: c.takenBy.length, effects: !!(c.nearshore && c.nearshore.effects),"
            " hs: c.hsWindow}));\n"
            "const cycle = cardsForForecast({valid_utc: '2026-09-26T21:00:00Z', from: 'cycle',"
            " index: 0})[0]; console.log(JSON.stringify({past: !!cycle.past}));\n"
        )
        out = subprocess.run([node, "-e", script], capture_output=True, text=True,
                             check=True).stdout.splitlines()
        return [json.loads(line) for line in out if line.strip()]

    def test_with_its_builds_detail_it_is_the_full_card(self):
        got, cycle = self._cards(detail=True)
        assert got == {"past": False, "trains": 1, "takenBy": 1, "effects": True, "hs": 0.55}
        assert cycle == {"past": False}

    def test_without_it_the_card_says_the_calculation_was_not_kept(self):
        got, _ = self._cards(detail=False)
        assert got["past"] is True and got["effects"] is False
        assert "The calculation for this hour was not kept." in SOURCE
        assert "Only the headline is kept" not in SOURCE


class TestTheWeekChart:
    """The hourly observed series under each Now card (forecast.series). It is
    the observed chain, so it is on the Now tab only; a missing hour breaks the
    line at every zoom rather than being joined across; the archive's older
    hours join the week without anything being filled between them."""

    SECTION = SOURCE[SOURCE.index("// THE CHARTS, in the Charts card"):
                     SOURCE.index("// The swell card, for either chain.")]

    def _run(self, script, tz="America/Los_Angeles"):
        node = shutil.which("node")
        if node is None:
            pytest.skip("node is not available")
        start = SOURCE.index("function compass(")
        compass = SOURCE[start:SOURCE.index("\n}\n", start) + 2]
        for name in ("point", "headings", "fromText", "pointsText"):
            start = SOURCE.index(f"function {name}(")
            compass += SOURCE[start:SOURCE.index("\n}\n", start) + 2]
        prelude = UNITS_JS + (
            "const FT_PER_M = 3.28084;\n"
            "const ORDER = ['coronado_north', 'coronado_center', 'coronado_south'];\n"
            "const SHORT = {coronado_north: 'North', coronado_center: 'Center',"
            " coronado_south: 'South'};\n"
            "const BUOY_TAB = 'buoy';\n"
            "const height = (m) => (m == null ? '-' : m.toFixed(2) + ' m');\n"
            "const svgText = (v) => String(v);\n"
            "const srcLines = () => ''; const remember = () => {}; const KEEP = {};\n"
            "const $ = () => null; let SHOWN = 0; const show = () => { SHOWN += 1; };\n"
            # The rose state each chain keeps apart (useChain swaps it).
            "let ROSE_TRAIN = {}, ROSE_PLAYING = false; const ROSE_PLAY_MS = 9000;"
            " let ROSE_PHASE = ROSE_PLAY_MS;\n"
            "const fresh = (u) => u; const SERIES_ALL_SOURCE = 'series_all.json';\n"
            "const BUOYS_ALL_SOURCE = 'buoys_all.json'; let BUOYS = null, BUOYS_ALL = null;\n"
            "let FETCHED = []; globalThis.fetch = (u) => { FETCHED.push(u);"
            " return new Promise(() => {}); };\n"
            "let SERIES = null, SERIES_ALL = null, NOW = null;\n"
            "const stamp = (i) => new Date(Date.UTC(2026, 8, 20) + i * 3600000).toISOString()"
            ".replace('.000Z', 'Z');\n"
            "const hour = (i, hs) => ({valid_utc: stamp(i), gap: false,"
            " buoy: {hs_m: 1.2, pct_k: 60.4, pct_d: 50, from_deg: 200},"
            " breaks: {coronado_north: {hs_m: hs, transmission: 0.7, pct_k: 20.4, pct_d: 30}},"
            " south_minus_north_m: 0.1});\n"
            "const gap = (i) => ({valid_utc: stamp(i), gap: true});\n"
            "const week = (from, n, holes = []) => Array.from({length: n}, (_, k) =>"
            " holes.includes(from + k) ? gap(from + k) : hour(from + k, 1 + 0.1 * Math.sin(k)));\n"
        )
        # On stdin, not `-e`: the charts' section is past the 128 KB one
        # argument may carry (Linux's MAX_ARG_STRLEN).
        # The tab a chart follows, where a test does not choose it itself.
        tab = "" if "let SWELL_TAB" in script else "let SWELL_TAB = null;\n"
        out = subprocess.run([node], input=prelude + COAST + CHART_CLOCK + tab + compass + self.SECTION + script,
                             capture_output=True, text=True, check=True,
                             env={**os.environ, "TZ": tz}).stdout
        return [line for line in out.splitlines() if line.strip()]

    def test_each_tab_draws_its_own_chain(self):
        """The Now tab's chart is the observed series and nothing else; the
        Forecast tab's charts are drawn from the model's own hours. Neither
        reads the other's file, and the tab decides which is on screen."""

        now = SOURCE[SOURCE.index("function nowSteps"):]
        now = now[:now.index("\n}\n")]
        fc = SOURCE[SOURCE.index("function fcSteps"):]
        fc = fc[:fc.index("\n}\n")]
        assert "SERIES" in now and "DATA" not in now
        assert "DATA" in fc and "SERIES" not in fc
        # Each chain drawn as itself, into its own page (handoff item 41).
        assert 'if (only == null || only === chain) inChain(chain, chain === "fc" ? drawForecast : drawLive);' in SOURCE
        # Each tab its own list of charts (owner's design, 2026-11-30).
        assert "const CHARTS = {now: null, fc: null};" in SOURCE

    def test_a_gap_breaks_the_line_and_a_lone_hour_is_a_dot(self):
        got = self._run(
            "SERIES = {station: '46232', generated_utc: 'x', steps: [hour(0, 1), hour(1, 1.1),"
            " gap(2), hour(3, 1.2), gap(4), hour(5, 1.0), hour(6, 0.9)]};\n"
            "const svg = chartPlot('coronado_north', chartSpec('coronado_north', 'height'),"
            " chartIndex());\n"
            "const main = svg.match(/<path class=\"ln main\" d=\"([^\"]+)\"/)[1];\n"
            "console.log((main.match(/M/g) || []).length, (main.match(/L/g) || []).length);\n"
            "console.log((svg.match(/<circle class=\"pt main\"/g) || []).length);\n"
            "console.log((svg.match(/class=\"gapband\"/g) || []).length);"
        )
        # Two runs of two hours, joined once each; the lone hour 3 is a dot.
        assert got == ["2 2", "1", "2"]

    def test_zoomed_out_a_single_missing_hour_still_breaks_the_line(self):
        """Short of a long view a pixel covers up to three hours. A column
        holding a gap is drawn on its own, so the break survives, and the band
        is never thinner than a pixel."""

        got = self._run(
            "SERIES = {station: '46232', generated_utc: 'x', steps: week(0, 960, [500])};\n"
            "const K = chartKey(chartList()[0]); setChartRange(Infinity, K);\n"
            "const svg = chartPlot('coronado_north', chartSpec('coronado_north', 'height'),"
            " chartIndex(), chartSteps(), chartView(chartSteps(), K));\n"
            "const main = svg.match(/<path class=\"ln main\" d=\"([^\"]+)\"/)[1];\n"
            "console.log((main.match(/M/g) || []).length);\n"
            "const band = svg.match(/class=\"gapband\" x=\"[^\"]+\" y=\"[^\"]+\" width=\"([^\"]+)\"/);\n"
            "console.log(Number(band[1]) >= 1);\n"
            "console.log((main.match(/[ML]/g) || []).length < 1200);"
        )
        assert int(got[0]) >= 2
        assert got[1:] == ["true", "true"]

    def test_a_long_view_counts_a_missing_hour_and_breaks_at_a_missing_week(self):
        """At a year's zoom a step is a week: a lone missing hour is counted in
        its week's readout, and a week with nothing is a gap in band and line."""

        got = self._run(
            # Stamp 0 is Sat Sep 19, 5 PM at San Diego, so its first Monday
            # is 31 h on; the eleventh, Nov 30, an hour later still, on PST.
            "const mon = 32 + 168 * 10, gone = Array.from({length: 168}, (_, k) => mon + k);\n"
            "SERIES = {station: '46232', generated_utc: 'x', steps: week(0, 4000, [mon + 400, ...gone])};\n"
            "const K = chartKey(chartList()[0]); setChartRange(Infinity, K);\n"
            "const steps = chartSteps(K), spec = specFor(K, steps), view = chartView(steps, K);\n"
            "const L = longBins(spec, steps, longUnit(spec, steps, view.v1 - view.v0, 310));\n"
            "console.log(L.unit, L.bins.filter((b) => !b.n).length);\n"
            "const svg = chartPlot(K, spec, chartIndex(steps), steps, view);\n"
            "console.log((svg.match(/<path class=\"longband\" d=\"([^\"]+)\"/)[1].match(/M/g) || []).length,"
            " (svg.match(/<path class=\"ln main\" d=\"([^\"]+)\"/)[1].match(/M/g) || []).length,"
            " (svg.match(/class=\"gapband\"/g) || []).length);\n"
            "console.log(longReadout(spec, steps, L, mon + 400).replace(/<[^>]+>/g, ''));\n"
            "console.log(longReadout(spec, steps, L, mon + 5).replace(/<[^>]+>/g, ''));"
        )
        assert got[0] == "week 1"
        assert got[1] == "2 2 1"
        assert got[2].endswith("1 of 168 hours missing")
        assert got[3].endswith("nothing held, left as a gap")

    def test_the_archive_joins_the_week_and_nothing_between_is_filled(self):
        got = self._run(
            "SERIES = {station: '46232', generated_utc: 'g', steps: week(200, 168)};\n"
            "SERIES_ALL = {available: true, start_utc: stamp(0), hours: 150,"
            " breaks: ['coronado_north'], gaps: [3],"
            " from_deg: Array(150).fill(205),"
            " hs_mm: {buoy: Array(150).fill(1216), coronado_north: Array(150).fill(987)},"
            " tr_pm: {coronado_north: Array(150).fill(700)},"
            " k: {buoy: Array(150).fill(60), coronado_north: Array(150).fill(40)},"
            " d: {buoy: Array(150).fill(55), coronado_north: Array(150).fill(45)}};\n"
            "const all = chartSteps();\n"
            "console.log(all.length, all[0].valid_utc === stamp(0), all[3].gap === true);\n"
            "console.log(all[1].buoy.hs_m, all[1].breaks.coronado_north.hs_m,"
            " all[1].breaks.coronado_north.transmission);\n"
            "console.log(all.slice(150, 200).every((s) => s.unbuilt && !s.gap));\n"
            "console.log(all[200] === SERIES.steps[0]);\n"
            "console.log(chartReadout(chartSpec('coronado_north', 'height'), 160));\n"
            "SERIES_ALL = {available: false, why: 'x'};\n"
            "console.log(chartSteps() === SERIES.steps);"
        )
        assert got[0] == "368 true true"
        assert got[1] == "1.216 0.987 0.7"
        assert got[2] == "true" and got[3] == "true"
        assert "not rebuilt yet" in got[4]
        assert got[5] == "true"

    def test_the_window_opens_on_the_last_day_and_asks_for_the_archive_past_it(self):
        got = self._run(
            "SERIES = {station: '46232', generated_utc: 'g', steps: week(0, 191)};\n"
            "const K = chartKey(chartList()[0]);\n"
            "let v = chartView(SERIES.steps, K); console.log(v.v1 - v.v0, v.v1);\n"
            "setChartView(SERIES.steps, 100, 102, K); v = chartView(SERIES.steps, K);\n"
            "console.log(v.v1 - v.v0);\n"
            "console.log(FETCHED.length);\n"
            "setChartView(SERIES.steps, -50, 150, K);\n"
            "console.log(FETCHED.filter((u) => u === SERIES_ALL_SOURCE).length, ALL_STATE,"
            " FETCHED.filter((u) => u === BUOYS_ALL_SOURCE).length);\n"
            "v = chartView(SERIES.steps, K); console.log(v.v0 >= 0, v.v1 <= 190);\n"
            "console.log(chartNote(SERIES.steps, K));"
        )
        assert got[0] == "24 190"                 # owner's default, 2026-09-27
        assert got[1] == "12"                     # never narrower than 12 hours
        assert got[2] == "0"                      # nothing fetched inside the week
        assert got[3] == "1 loading 1"            # past its left edge asks once, 46047's too
        assert got[4] == "true true"              # but only draws what is loaded
        assert "Loading earlier hours" in got[5]

    def test_a_withheld_archive_says_why_the_view_stops(self):
        got = self._run(
            "SERIES = {station: '46232', generated_utc: 'g', steps: week(0, 191)};\n"
            "const K = chartKey(chartList()[0]); setChartRange(Infinity, K); ALL_STATE = 'loaded';\n"
            "SERIES_ALL = {available: false, why: 'the chain changed'};\n"
            "console.log(chartNote(chartSteps(), K));\n"
            "SERIES_ALL = {available: false, why: 'no archive yet'};\n"
            "console.log(chartNote(chartSteps(), K));"
        )
        assert "being rebuilt with today's chain" in got[0]
        assert got[1] == "No earlier hours are archived yet."

    def test_the_time_axis_marks_hours_days_or_months_with_the_window(self):
        got = self._run(
            "SERIES = {station: '46232', generated_utc: 'g', steps: week(0, 6000)};\n"
            "const labels = (a, b) => timeTicks(SERIES.steps, a, b).map((t) => t.label).join(',');\n"
            "console.log(labels(100, 124));\n"
            "console.log(labels(0, 168));\n"
            "console.log(labels(0, 5000));"
        )
        assert "AM" in got[0] or "PM" in got[0]
        assert got[1].startswith(("Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"))
        # 208 days: every second month, and January named by its year.
        assert got[2] == "Nov,2027,Mar"

    def test_a_gap_reads_out_as_a_gap(self):
        got = self._run(
            "SERIES = {station: '46232', generated_utc: 'g', steps: [hour(0, 1), gap(1)]};\n"
            "CHART_AT = stamp(1);\n"
            "console.log(chartReadout(chartSpec('coronado_north', 'height'), chartIndex()));"
        )
        assert "left as a gap" in got[0]

    def test_the_default_hour_is_the_newest_reading(self):
        got = self._run(
            "SERIES = {station: '46232', generated_utc: 'g', steps: [hour(0, 1), hour(1, 1),"
            " {valid_utc: stamp(2), gap: false, pending: true}]};\n"
            "console.log(chartIndex());"
        )
        assert got == ["1"]

    def test_the_range_difference_is_the_difference_of_what_it_prints(self):
        got = self._run(
            "SERIES = {station: '46232', generated_utc: 'g', steps: [hour(0, 1), hour(1, 1)]};\n"
            "console.log(chartSpec('coronado_north', 'range').read(0));"
        )
        assert "Buoy at 60% of its day's range" in got[0] and "North at 20%" in got[0] \
            and 'difference <span class="sign">+</span>40' in got[0]
        assert "%K" not in got[0]

    def test_swiping_reads_pinching_zooms_and_the_page_still_scrolls(self):
        """The gestures are the owner's (2026-09-27): swipe along the lines to
        read them, zoom and pan the x axis. Pinned by what makes them work."""

        css = SOURCE[:SOURCE.index("</style>")]
        assert ".chart .plot{touch-action:pan-y;" in css          # vertical = page scroll
        assert "}, {passive: false});" in self.SECTION            # the wheel can be taken
        # Nothing rebuilt under a finger; what was asked meanwhile is drawn after.
        assert "if (GESTURE) { GESTURE.owed = true; return; }" in SOURCE
        assert "if (g.owed) show();" in self.SECTION
        # Sideways reads, up or down scrolls: iOS's first pixels say which
        # where they were heard (`ownTouch`), else the drag's own.
        assert ('g.kind = p.type === "mouse" ? "pan" : (g.side != null ? g.side : Math.abs(dx) >= Math.abs(dy)) '
                '? "scrub" : "scroll";') in self.SECTION
        assert "CHART_AT = pickedHour(idOf(g.plot), steps, g.at);" in self.SECTION  # lifting keeps the hour
        # The readout sits above the plot, where a finger does not cover it.
        body = self.SECTION[self.SECTION.index("function chartBody("):]
        assert body.index('class="readout"') < body.index('class="plot"')

    def test_it_folds_out_from_its_own_line_with_the_calculations_caret(self):
        """Owner's design, 2026-09-27: a "Charts" line with the calculation's
        caret -- down while closed, up while open since 2026-11-28 -- closed
        until opened, one state for every tab, kept across a refresh. Since
        2026-11-30 it is the title line of the one Charts card (owner's call:
        "its fold stays")."""

        toggle = SOURCE[SOURCE.index("function chartToggle"):]
        toggle = toggle[:toggle.index("\n}\n")]
        assert 'class="calc-toggle" data-chart-toggle' in toggle
        assert 'aria-controls="${pid("charts-fold")}" aria-expanded="${CHART_OPEN}"' in toggle
        assert "<path d=\"M3.5 10 8 5.5 12.5 10\"/>" in toggle     # drawn pointing up
        card = SOURCE[SOURCE.index("function chartsCard"):]
        card = card[:card.index("\n}\n")]
        assert 'data-card="charts"' in card
        assert "<span>Charts</span>${chartToggle()}" in card
        assert 'id="${pid("charts-fold")}"${CHART_OPEN ? "" : " hidden"}' in card
        assert "let CHART_OPEN = false;" in SOURCE
        assert 'CHART_OPEN = recall(KEEP.chartOpen) === "open";' in SOURCE
        assert "setChartOpen(!CHART_OPEN);" in SOURCE

    def test_the_chart_is_picked_from_a_menu_and_opens_on_one_day(self):
        """Owner's design, 2026-09-27: a dropdown, not a row of tabs, and the
        1D window by default."""

        got = self._run(
            "SERIES = {station: '46232', generated_utc: 'g', steps: week(0, 191)};\n"
            "const K = chartKey(chartList()[0]);\n"
            "console.log(chartRanges(K).match(/data-chart-range=\"(\\w+)\" aria-pressed=\"true\"/g).length,"
            " /data-chart-range=\"1d\" aria-pressed=\"true\"/.test(chartRanges(K)));"
        )
        assert got == ["1 true"]
        menu = self.SECTION[self.SECTION.index("function chartMenu("):]
        menu = menu[:menu.index("\n}\n")]
        assert '<select class="pick" data-chart-mode aria-label="Which chart">' in menu
        body = self.SECTION[self.SECTION.index("function chartBody("):]
        body = body[:body.index("\n}\n")]
        assert "${chartMenu(key, v.id)}" in body
        # Full screen only wider than a phone; x only while another chart is
        # on the card (owner's design, 2026-11-30).
        assert body.count("<button") == 2 and 'class="chart-max"' in body
        assert 'const max = LAYOUT === "phone" ? "" : `<button' in body
        assert 'const x = !many ? "" : `<button' in body
        assert 'listen(strip, "change"' in self.SECTION

    def test_each_tab_plots_its_own_line_in_ink(self):
        """Owner's call, 2026-09-28: the break tabs and the buoy's tab each plot
        their own series in ink like every other chart, never in per-break
        colours. Height alone adds the other two breaks, lighter (below)."""

        css = SOURCE[:SOURCE.index("</style>")]
        assert "--buoy:" not in css and "--brk-" not in css
        assert ".series .ln{stroke:var(--ink)}" in css
        assert "b-north" not in SOURCE and "BREAK_KEY" not in SOURCE
        got = self._run(
            "SERIES = {station: '46232', generated_utc: 'g', steps: [hour(0, 1), hour(1, 1.3)]};\n"
            "for (const [tab, mode] of [['buoy', 'height'], ['coronado_north', 'height'],"
            " ['coronado_north', 'window'], ['coronado_north', 'diff'], ['coronado_north', 'range']]) {\n"
            "  const spec = chartSpec(tab, mode);\n"
            "  console.log(mode, spec.lines.map((l) => l.cls + ':' + l.values.join('/')).join(','));\n"
            "}"
        )
        assert got == ["height main:1.2/1.2", "height main:1/1.3", "window main:0.7/0.7",
                       "diff main:-0.1/-0.1", "range slow:20/20,main:40/40"]

    def test_the_buoys_tab_draws_46047_at_its_own_stamps(self):
        """Owner's request, 2026-10-09: 46047 on the LIVE Buoys tab's Height
        chart. Its :20 and :50 readings sit where they were taken, a missing
        stamp breaks its line, and the readout names its own time."""

        got = self._run(
            "SERIES = {station: '46232', generated_utc: 'g', steps: week(0, 6)};\n"
            "NOW = {station: '46232'};\n"
            "const clock = (iso) => iso.slice(11, 16);\n"
            "BUOYS = {generated_utc: 'b', heights: {'46047': {start_utc: '2026-09-19T23:50:00Z',"
            " t_min: [0, 30, 60, 150, 180], hs_m: [1.5, 1.6, 1.7, 2.0, 2.1]}}};\n"
            "const spec = chartSpec('buoy', 'height');\n"
            "console.log(spec.tracks[0].points.map((p) => p.i.toFixed(3)).join(','));\n"
            "console.log(spec.read(3));\n"
            "const d = chartPlot('buoy', spec, 1).match(/<path class=\"ln other\" d=\"([^\"]+)\"/)[1];\n"
            "console.log((d.match(/M/g) || []).length, (d.match(/L/g) || []).length);\n"
            "BUOYS = null; console.log(chartSpec('buoy', 'height').read(3));"
        )
        assert got[0] == "-0.167,0.333,0.833,2.333,2.833"         # :50 and :20, not on the hour
        assert got[1].endswith("NDBC 46047 2.10 m at 7:50 PM")
        assert got[1].startswith('<span class="v">NDBC 46232 1.20 m</span>')
        assert got[2] == "2 3"                                     # 60 to 150 min is a gap
        assert got[3] == '<span class="v">Buoy 1.20 m</span>'      # without it, as before

    def test_a_buoy_is_named_as_its_pill_names_it(self):
        """Owner's request, 2026-10-14: wherever the page names a buoy in
        words -- a chart's key, readout or spoken label, a gap, the observed
        line under a past hour -- it is named as its pill is: NDBC's id, 46232
        too (owner's request, 2026-11-06, replacing CDIP's number)."""

        got = self._run(
            "console.log(buoyFeed('46232'), '|', buoyFeed('46047'), '|', buoyFeed('the buoy'));\n"
            "NOW = {station: '46232'};\n"
            "console.log(buoyFeed('46232'), '|', buoyFeed('46047'));"
        )
        assert got == ["NDBC 46232 | NDBC 46047 | the buoy", "NDBC 46232 | NDBC 46047"]

    def test_the_buoys_tab_draws_46086_dashed_under_46047(self):
        """Owner's request, 2026-10-12: 46086 beside 46047 on the Height
        chart, both lighter, the second dashed as a break tab's second other
        break is -- greys and a dash, never a colour -- each at its own
        stamps and read out with its own time."""

        got = self._run(
            "SERIES = {station: '46232', generated_utc: 'g', steps: week(0, 6)};\n"
            "const clock = (iso) => iso.slice(11, 16);\n"
            "BUOYS = {generated_utc: 'b', heights: {"
            "'46047': {start_utc: '2026-09-19T23:50:00Z', t_min: [0, 30, 60], hs_m: [1.5, 1.6, 1.7]},"
            "'46086': {start_utc: '2026-09-20T00:20:00Z', t_min: [0, 30, 150], hs_m: [1.1, 1.2, 1.4]}}};\n"
            "const spec = chartSpec('buoy', 'height');\n"
            "console.log(spec.tracks.map((tr) => tr.cls + '|' + tr.label).join(','));\n"
            "console.log(spec.read(3));\n"
            "console.log(spec.says);\n"
            "const svg = chartPlot('buoy', spec, 1);\n"
            "console.log((svg.match(/<path class=\"ln other alt\"/g) || []).length,"
            " (svg.match(/<path class=\"ln other\"/g) || []).length);\n"
        )
        assert got[0] == "other|NDBC 46047,other alt|NDBC 46086"
        # 02:50Z, on San Diego's clock.
        assert got[1].endswith("NDBC 46047 — &middot; NDBC 46086 1.40 m at 7:50 PM")
        assert got[1].startswith('<span class="v">NDBC 46232 1.20 m</span>')
        assert got[2] == ("NDBC 46232's height each hour, with NDBC 46047 and NDBC 46086's in lighter lines, "
                               "the second dashed, each at its own stamps.")
        assert got[3] == "1 1"

    def test_height_draws_the_other_two_breaks_lighter(self):
        """Owner's request, 2026-10-05: on a break's tab the Height chart draws
        the other two breaks under its own line, lighter, north to south, the
        second dashed, so all three compare at a glance. The buoy's tab and
        every other view keep one line."""

        css = SOURCE[:SOURCE.index("</style>")]
        assert ".series .ln.other{stroke:var(--faint);" in css
        assert ".series .ln.other.alt{stroke-dasharray:" in css
        got = self._run(
            "const steps = [hour(0, 1), hour(1, 1.3)];\n"
            "steps.forEach((s, k) => { s.breaks.coronado_center = {hs_m: 0.8 + k};"
            " s.breaks.coronado_south = {hs_m: 0.5}; });\n"
            "SERIES = {station: '46232', generated_utc: 'g', steps};\n"
            "for (const tab of ['coronado_north', 'coronado_center', 'coronado_south', 'buoy']) {\n"
            "  const spec = chartSpec(tab, 'height');\n"
            "  console.log(spec.lines.map((l) => l.cls + ':' + l.label).join(','));\n"
            "}\n"
            "console.log(chartSpec('coronado_center', 'height').read(1));\n"
            "console.log(chartLegend(chartSpec('coronado_south', 'height'))"
            ".match(/<\\/i>([^<]+)/g).map((m) => m.slice(4)).join(','));\n"
            "console.log(chartSpec('coronado_center', 'window').lines.length);"
        )
        assert got[:4] == ["other:Center,other alt:South,main:North",
                           "other:North,other alt:South,main:Center",
                           "other:North,other alt:Center,main:South",
                           "main:NDBC 46232"]
        assert got[4] == ('<span class="v">Center 1.80 m</span> &middot; North 1.30 m'
                          ' &middot; South 0.50 m')
        assert got[5] == "South,North,Center"
        assert got[6] == "1"

    def test_the_chart_menu_is_in_the_owners_order(self):
        """One menu a chart (owner's design, 2026-11-30): every view on the
        tab, grouped Swell / Wind / Tide, each in its owner's order; at the
        buoy only the heights and the origins."""
        got = self._run(
            "console.log(chartViews('now').map((v) => v.subj + ':' + v.label).join(','));\n"
            "console.log(chartViews('now').filter((v) => (viewPlaces(v) || []).includes('buoy'))"
            ".map((v) => v.label).join(','));"
        )
        assert got == ["swell:Height,swell:Window,swell:Origins,swell:North vs. South,"
                       "wind:Wind,wind:Shore direction,tide:Tide,tide:Departure", "Height,Origins"]
        menu = SOURCE[SOURCE.index("function chartMenu("):]
        assert "<optgroup label=\"${name}\">" in menu[:menu.index("\n}\n")]

    def test_a_chart_of_one_line_has_no_key(self):
        got = self._run(
            "SERIES = {station: '46232', generated_utc: 'g', steps: [hour(0, 1), hour(1, 1)]};\n"
            "console.log(JSON.stringify(chartLegend(chartSpec('coronado_center', 'diff'))));\n"
            "console.log(chartLegend(chartSpec('coronado_center', 'window'))"
            ".match(/<\\/i>([^<]+)/g).map((m) => m.slice(4)).join(','));"
        )
        assert got == ['""', "Center's share,Center's windows,Buoy peak from"]

    def test_the_readout_names_only_the_tabs_own_value(self):
        got = self._run(
            "SERIES = {station: '46232', generated_utc: 'g', steps: [hour(0, 1), hour(1, 1)]};\n"
            "console.log(chartSpec('coronado_north', 'height').read(0));\n"
            "console.log(chartSpec('buoy', 'height').read(0));\n"
            "console.log(chartSpec('coronado_north', 'window').read(0));"
        )
        assert got[0] == '<span class="v">North 1.00 m</span>'
        assert got[1] == '<span class="v">Buoy 1.20 m</span>'
        assert got[2] == ('<span class="v">North 70%</span> of the buoy\'s height'
                          ' &middot; buoy peak from <span class="v">SSW 200°</span>')

    def test_the_window_chart_carries_the_buoys_direction_under_it(self):
        """A strip under the Window plot on the same hours: a dot an hour where
        the buoy's peak came from, never joined, over the break's own windows
        shaded. The height chart has no strip."""

        got = self._run(
            "NOW = {breaks: [{id: 'coronado_north', swell_window: ["
            "{from: 164.6, to: 187.4}, {from: 192.5, to: 198.6}, {from: 200.6, to: 241.9}]}]};\n"
            "const steps = [hour(0, 1), hour(1, 1), gap(2), hour(3, 1)];\n"
            "steps[1].buoy.from_deg = 280; steps[3].buoy.from_deg = null;\n"
            "SERIES = {station: '46232', generated_utc: 'g', steps};\n"
            "const svg = chartPlot('coronado_north', chartSpec('coronado_north', 'window'), 1);\n"
            "console.log(svg.match(/viewBox=\"([^\"]+)\"/)[1]);\n"
            "console.log((svg.match(/class=\"winband\"/g) || []).length);\n"
            "console.log((svg.match(/class=\"dir\"/g) || []).length);\n"
            "console.log((svg.match(/class=\"hot\"/g) || []).length);\n"
            "console.log([...svg.matchAll(/class=\"tick ytick\"[^>]*>([^<]+)</g)].map((m) => m[1]).join(','));\n"
            "const flat = chartPlot('coronado_north', chartSpec('coronado_north', 'height'), 1);\n"
            "console.log(flat.match(/viewBox=\"([^\"]+)\"/)[1], /winband|class=\"dir\"/.test(flat));"
        )
        assert got[0] == "0 0 320 218"
        assert got[1] == "3"        # one band per open window
        assert got[2] == "2"        # the gap and the hour with no direction draw nothing
        assert got[3] == "2"        # the hour picked, on the line and on the strip
        assert got[4] == "0%,50%,100%,S,SW,W"
        assert got[5] == "0 0 320 150 false"

    def test_a_direction_off_the_strips_axis_widens_it(self):
        got = self._run(
            "const steps = [hour(0, 1), hour(1, 1)]; steps[0].buoy.from_deg = 100;\n"
            "SERIES = {station: '46232', generated_utc: 'g', steps};\n"
            "const svg = chartPlot('coronado_north', chartSpec('coronado_north', 'window'), 1);\n"
            "console.log([...svg.matchAll(/class=\"tick ytick\"[^>]*>([^<]+)</g)].map((m) => m[1]).slice(3).join(','));"
        )
        assert got == ["SE,S,SW,W"]

    def test_north_vs_south_is_north_less_south(self):
        """Named North vs. South, so the line is north less south: above zero,
        the first-named break is the bigger. The payload keeps south less
        north and the page only flips its sign."""

        got = self._run(
            "const steps = [hour(0, 1), hour(1, 1)]; steps[0].south_minus_north_m = -0.3;\n"
            "SERIES = {station: '46232', generated_utc: 'g', steps};\n"
            "const spec = chartSpec('coronado_center', 'diff');\n"
            "console.log(CHART_MODES.find((m) => m.id === 'diff').label);\n"
            "console.log(spec.lines[0].values[0], spec.above, '|', spec.below);\n"
            "console.log(spec.read(0).replace(/<[^>]+>/g, ''));"
        )
        # North and South are the breaks' names, so they are capitalised.
        assert got == ["North vs. South", "0.3 North bigger | South bigger",
                       "North less South +1.0 ft (+0.30 m)"]

    def test_every_heights_axis_is_framed_by_gridlines(self):
        """The top and bottom of the plot are always ticks, so the frame is
        drawn on every chart: the step is chosen with the rounded ends, never
        from a span the rounding has already widened."""

        got = self._run(
            "let bad = [];\n"
            "for (let r = 0; r <= 12; r += 0.01) {\n"
            "  for (const signed of [false, true]) {\n"
            "    const {domain, ticks} = feetAxis(r, {floor: signed ? 0.1 : 0.3, signed});\n"
            "    const ends = [ticks[0].at, ticks[ticks.length - 1].at];\n"
            "    if (Math.abs(ends[0] - domain[0]) > 1e-9 || Math.abs(ends[1] - domain[1]) > 1e-9"
            " || !(domain[1] > r) || ticks.length > (signed ? 7 : 5)) bad.push([r, signed]);\n"
            "  }\n"
            "}\n"
            "console.log(bad.length);\n"
            "console.log(feetAxis(0.6, {floor: 0.1, signed: true}).ticks.map((t) => t.text).join(','));"
        )
        assert got == ["0", "−3 ft,−2 ft,−1 ft,0,+1 ft,+2 ft,+3 ft"]

    def test_the_readout_sits_against_the_plot_and_grows_upward(self):
        """Owner's design, 2026-09-28: the values hug the chart rather than the
        menu, and a reading that wraps to a third line grows toward the menu."""

        css = SOURCE[:SOURCE.index("</style>")]
        rule = css[css.index(".chart .readout{"):]
        rule = rule[:rule.index("}")]
        assert "justify-content:flex-end" in rule and "min-height" in rule
        assert ("readout: `<div>${L ? longReadout(spec, steps, L, at) : chartReadout(spec, at, steps)}</div>`,"
                in self.SECTION)

    def test_the_plot_runs_to_the_left_edge(self):
        """The y labels moved inside the plot, above their gridlines, so no
        margin is kept for them."""

        assert "const CHART = {w: 320, h: 150, l: 4, r: 6, t: 10, b: 20};" in SOURCE
        assert '<text class="tick ytick" x="${l + 2}"' in self.SECTION

    def test_the_menu_draws_its_carets_at_its_right_edge(self):
        css = SOURCE[:SOURCE.index("</style>")]
        assert "appearance:none" in css[css.index(".chart .pick{"):]
        assert ".chart .pick-wrap::before,.chart .pick-wrap::after{" in css
        assert '<span class="pick-wrap"><select class="pick"' in self.SECTION

    def test_the_foot_line_is_gone_and_info_still_says_it(self):
        """Owner's decision, 2026-09-27: "Observed at 46232 every hour for the
        last 7 days, each carried in by today's chain" is obvious under the
        chart. docs.html still says where the hours come from."""

        assert "each carried in by today's chain" not in SOURCE
        assert "function chartFoot" not in SOURCE
        assert "today's" in INFO_TEXT and "rebuilt" in INFO_TEXT


class TestTheWindAndTideCharts:
    """Owner's request, 2026-09-30: charts on the Wind and Tide cards. Now
    draws what was measured each hour, and the tide's next day of harmonic
    prediction as its own labelled line; Forecast draws the forecast each hour
    to the run's end with the measured hours beside it. A missing reading is a
    gap in its line on both."""

    PRELUDE = (
        "const MPH_PER_KT = 1.15078;\n"
        "const speed = (kt) => Math.round(kt * MPH_PER_KT) + ' mph';\n"
        "let DATA = null, MEASURED = null, STEPS = [], CURSOR = 0;\n"
        "const at = (h) => new Date(Date.UTC(2026, 8, 30, h)).toISOString().replace('.000Z', 'Z');\n"
        "Date.now = () => Date.UTC(2026, 8, 30, 5, 20);\n"
        "let WT = {generated_utc: '2026-09-30T05:20:00Z', start_utc: at(0), hours: 6,"
        " wind_station: 'KNZY', tide_site: 'Coronado open coast', tide_station: '9410170',"
        " wind: {kt: [5, null, 0, 7, 8, 9], from_deg: [270, null, null, 300, 310, 320],"
        " gust_kt: [null, null, null, null, 15, null], age_min: [8, null, 8, 8, 8, 8]},"
        " tide_m: [1.0, 1.2, null, 1.5, 1.6, 1.7],"
        " prediction: {start_utc: at(5), heights_m: [1.71, 1.6, 1.4, 1.1], departure_m: 0.3}};\n"
    )

    def _run(self, script):
        return TestTheWeekChart()._run(self.PRELUDE + script)

    def test_both_tabs_carry_both_charts(self):
        """Since 2026-11-30 in the one Charts card, on Now, the forecast's own
        hour and an earlier run's hour; Wind and Tide are a + away from the
        one Swell chart it opens with (owner's call, 2026-12-01)."""
        assert "cardChart(" not in SOURCE and "seriesChart(" not in SOURCE
        assert SOURCE.count("if (!WIDE()) rows.push(chartsCard());") == 2
        assert 'const charts = chart ? chartsCard() : "";' in SOURCE
        assert ('CHARTS[chain] = [newChart(chain, chartViews(chain).find((v) => v.subj === "swell").id)];'
                in SOURCE)
        assert 'const CHART_SUBJECTS = [["swell", "Swell"], ["wind", "Wind"], ["tide", "Tide"]];' in SOURCE

    def test_the_whole_line_folds_it_out_with_room_above_it(self):
        """Owner's calls, 2026-09-30: the whole "Charts" line is the toggle on
        every card, and on Wind and Tide the line has as much room above it
        as the chart has above the divider below (the card's 2 px gap + 8)."""

        css = SOURCE[:SOURCE.index("</style>")]
        assert "cursor:pointer" in css[css.index("\n.chart-head{"):css.index("}", css.index("\n.chart-head{"))]
        assert (".cond > .chart{border-top:1px solid var(--line);padding-top:9px;margin-top:8px}"
                in css)
        assert ".cond.swell > .chart{margin-top:2px}" in css
        # No rule above the provenance (owner's call, 2026-10-02): 14 px of
        # space, as between a break's headline and its trains.
        srcs = css[css.index(".cond .srcs{"):css.index("}", css.index(".cond .srcs{"))]
        assert "border" not in srcs and "margin-top:12px" in srcs
        assert ".cond.swell .srcs{margin-top:6px}" in css
        assert ".pane{display:flex;flex-direction:column;gap:11px;" in css
        assert ".trains{display:flex;flex-direction:column;gap:3px;margin-top:3px}" in css
        assert "border-top:1px solid var(--line);padding-top:9px;margin-top:8px}" in css
        wire = SOURCE[SOURCE.index("function wireCharts"):]
        assert 'const head = e.target.closest(".chart-head");' in wire
        assert 'pick("[data-chart-toggle]")' in wire and "data-card-chart-toggle" not in SOURCE

    def test_the_whole_headline_line_folds_out_the_calculation(self):
        """Owner's call, 2026-10-01: the breaking height's whole line toggles
        the calculation table on both tabs, as the "Charts" line does."""

        css = SOURCE[:SOURCE.index("</style>")]
        row = css[css.index(".val-row{"):css.index("}", css.index(".val-row{"))]
        assert "cursor:pointer" in row
        assert ('if (e.target.closest("[data-calc-toggle]") || e.target.closest(".val-row"))'
                ' setCalcOpen(!CALC_OPEN);') in SOURCE

    def test_the_charts_card_is_last_on_every_tab(self):
        """Owner's design, 2026-11-30: every card's Charts line moved into one
        Charts card, last on the tab -- after Sun on a phone or tablet, last
        in the main column on the stack and console -- and no other card
        carries one."""

        render = SOURCE[SOURCE.index("function renderConditions"):]
        render = render[:render.index("\n}\n")]
        for card in ('data-card="wind"', 'data-card="tide"'):
            at = 0
            while (at := render.find(card, at + 1)) != -1:
                body = render[at:render.index("</div>`);", at)]
                assert "chart" not in body.lower()
        for at in [i for i in range(len(render)) if render.startswith("rows.push(chartsCard());", i)]:
            after = render[at:]
            assert after.index('writeCards(pg(CHAIN, "conditions"), rows.join(""));') < 200
            assert "rows.push(" not in after[len("rows.push(chartsCard());"):after.index('pg(CHAIN, "conditions")')]
        local = SOURCE[SOURCE.index("function localWindBlock"):]
        local = local[:local.index("\n}\n")]
        assert "chart" not in local
        swell = SOURCE[SOURCE.index("function swellCard"):]
        swell = swell[:swell.index("\n}\n")]
        assert "chart" not in swell[swell.index("const strip = "):].lower().replace("chart,", "")
        wide = SOURCE[SOURCE.index("function swellWide"):]
        wide = wide[:wide.index("\n}\n")]
        assert wide.rstrip().endswith("return `<div class=\"main-col\">${lead}${swell}${buoys}${charts}</div>`;")
        css = SOURCE[:SOURCE.index("</style>")]
        assert ':root[data-layout="tablet"] .conditions > .charts-card{grid-column:1/-1}' in css

    def test_each_tab_reads_its_own_files(self):
        now = SOURCE[SOURCE.index("function wtNowSteps"):]
        now = now[:now.index("\n}\n")]
        fc = SOURCE[SOURCE.index("function wtForecastSteps"):]
        fc = fc[:fc.index("\n}\n")]
        assert "WT" in now and "DATA" not in now and "SERIES" not in now
        assert "DATA.hourly" in fc and "SERIES" not in fc

    def test_a_missing_report_breaks_the_wind_line_and_says_so(self):
        got = self._run(
            "const svg = chartPlot('wind', chartSpec('wind', 'height'), 1);\n"
            "const main = svg.match(/<path class=\"ln main\" d=\"([^\"]+)\"/)[1];\n"
            "console.log((main.match(/M/g) || []).length);\n"
            "const spec = chartSpec('wind', 'height');\n"
            "console.log(spec.read(1)); console.log(spec.read(2)); console.log(spec.read(4));\n"
            "console.log(chartIndex(chartSteps('wind')));"
        )
        # The lone hour 0 is a dot; hours 2 to 5 are one run.
        assert got[0] == "1"
        assert "left as a gap" in got[1]
        assert "calm" in got[2]
        assert "gusting 17 mph" in got[3] and "reported" in got[3]
        assert got[4] == "5"

    def test_the_live_tide_ends_at_now_like_the_others(self):
        """Owner's call, 2026-11-30: stacked in one card, the LIVE tide's next
        24 h of prediction put its swiped hour's line out of step with the
        charts above it, so it ends at the newest sample, in the tab's window;
        the card's predicted next turn stays."""
        got = self._run(
            "const steps = chartSteps('tide');\n"
            "const spec = chartSpec('tide', 'height');\n"
            "console.log(steps.length, steps.latest, spec.lines.map((l) => l.cls).join(','));\n"
            "console.log(spec.read(2)); console.log(spec.read(5));\n"
            "const v = chartView(steps); console.log(v.v1 - v.v0, v.v1);\n"
            "console.log(/class=\"ln pred\"/.test(chartPlot('tide', spec, 5)));"
        )
        assert got[0] == "6 5 main"
        assert "left as a gap" in got[1]
        assert "Measured" in got[2] and "redicted" not in got[2]
        assert got[3] == "5 5"                         # ends at the newest hour
        assert got[4] == "false"
        assert "NOW_TIDE_RANGES" not in SOURCE and "Predicted, next 24 h" not in SOURCE
        assert "${tideDay(BRIEFING)}" in SOURCE

    def test_the_forecast_draws_the_run_with_the_measured_beside_it(self):
        got = self._run(
            "CHAIN = 'fc';\n"
            "DATA = {generated_utc: 'g', hourly: {start_utc: at(3), step_h: 1,"
            " tide_m: [1.4, 1.5, 1.6, 1.7, 1.8],"
            " local_wind: {kt: [6, 7, null, 9, 10], from_deg: [200, 210, null, 230, 240],"
            " gust_kt: [null, null, null, 14, null]},"
            " model_wind: {kt: [11, null, null, 12, null], from_deg: [280, null, null, 290, null]}},"
            " local_wind: {available: true}};\n"
            "const steps = chartSteps('wind');\n"
            "const spec = chartSpec('wind', 'height');\n"
            "console.log(steps.length, spec.lines.map((l) => l.cls).join(','));\n"
            "console.log(spec.read(0)); console.log(spec.read(3));\n"
            "const tide = chartSpec('tide', 'height');\n"
            "console.log(tide.lines.map((l) => l.cls + ':' + l.values.join('/')).join(' '));"
        )
        assert got[0] == "5 model,main,obs"
        assert "Local forecast" in got[1] and "observed" in got[1] and "GFS-Wave" in got[1]
        assert "Local forecast" in got[2] and "observed" not in got[2]
        assert got[3] == "main:1.4/1.5/1.6/1.7/1.8 obs:1.5/1.6/1.7//"

    def test_the_models_wind_joins_its_own_spacing_and_nothing_longer(self):
        """GFS-Wave gives every third hour past +120 h: two missing hours
        between its values are its spacing and joined; three are a gap, and
        every other line still breaks at the first missing hour."""

        got = self._run(
            "const X = (i) => i * 10, Y = (v) => v;\n"
            "const path = (vals, b) => chartPath(vals, 0, vals.length - 1, X, Y, 320, 'model', b);\n"
            "const shape = (p) => `${(p.match(/M/g) || []).length} ${(p.match(/<circle/g) || []).length}`;\n"
            "console.log(shape(path([5, null, null, 6, null, null, 7], 3)));\n"
            "console.log(shape(path([5, null, null, null, 6, 7], 3)));\n"
            "console.log(shape(path([5, null, 6, 7])));"
        )
        # paths, dots
        assert got == ["1 0", "1 1", "1 1"]

    def test_the_departure_is_measured_less_predicted_with_its_mean(self):
        """Owner's request, 2026-10-01: the gauge's departure from its harmonic
        prediction over time, and the 3-day mean the forecast adds."""

        got = self._run(
            "WT.departure_m = [0.30, null, 0.33, 0.31, 0.29, 0.32];\n"
            "WT.departure_mean_m = [0.30, 0.30, 0.31, 0.31, 0.31, 0.31];\n"
            "WT.departure_hours = 72;\n"
            "const spec = chartSpec('tide', 'departure');\n"
            "console.log(spec.scale, spec.zero, spec.lines.map((l) => l.cls).join(','));\n"
            "console.log(spec.lines[1].values.slice(0, 6).join(','));\n"
            "console.log(spec.read(0)); console.log(spec.read(1));\n"
            "CHAIN = 'fc'; DATA = {generated_utc: 'g', hourly: {start_utc: at(0), tide_m: [1, 1, 1, 1, 1, 1]}};\n"
            "console.log(chartSpec('tide', 'departure').lines.map((l) => l.cls).join(','));"
        )
        assert got[0] == "dep true slow,main"
        assert got[1] == "0.3,,0.33,0.31,0.29,0.32"            # a missing sample is a gap
        assert "Measured less predicted" in got[2] and "3-day mean" in got[2]
        assert "3-day mean" in got[3]
        assert got[4] == "slow,obs"                             # measured is red there

    def test_shore_direction_counts_each_hour_at_the_open_break(self):
        """Owner's request, 2026-10-01: how often the wind at a break is
        offshore, cross-shore or onshore, by hour of day, with the card's own
        verdict against that break's shore normal."""

        start = SOURCE.index("const LIGHT_KT")
        sense = SOURCE[start:SOURCE.index("\n}\n", SOURCE.index("function sense(")) + 2]
        got = self._run(
            sense +
            "NOW = {breaks: [{id: 'coronado_north', name: 'North', shore_normal_deg: 194}]};\n"
            "const p = shoreProfile(chartSteps('wind'), 'coronado_north');\n"
            "console.log(p.name, JSON.stringify(p.total));\n"
            "const h = (k) => new Date(Date.parse(at(k))).getHours();\n"
            "console.log(JSON.stringify(p.rows[h(0)]), JSON.stringify(p.rows[h(3)]));\n"
            "console.log(shoreRead(p, null)); console.log(shoreRead(p, h(2)));\n"
            "console.log(shoreProfile(chartSteps('wind'), 'buoy'));"
        )
        # 270° and 300°-320° against a 194° normal are cross-shore and onshore;
        # 0 kt is calm; the missing hour counts nowhere.
        total = json.loads(got[0].split(" ", 1)[1])
        assert got[0].startswith("North ") and total["n"] == 5 and total["still"] == 1
        assert total["off"] + total["cross"] + total["on"] + total["still"] == 5
        row0, row3 = (json.loads(x) for x in got[1].split(" "))
        assert row0["n"] == 1 and row3["n"] == 1
        # Owner's call, 2026-10-01: no report count or date range in the
        # readout; an hour's bar reads "over N days", one reading a day.
        assert "North, all hours" in got[2] and "KNZY" not in got[2] and " to " not in got[2]
        assert "over 1 day" in got[3] and "light or variable 100%" in got[3]
        assert got[4] == "null"                                  # the buoy has no shore

    def test_a_light_wind_keeps_its_side_on_the_card_only(self):
        """Owner's report, 2026-10-02: the NWS grid's 2-5 kt northerly every
        night read as 100% offshore. At Beaufort force 1 and under (3 kt) the
        verdict is "light", on the card and on both Shore direction charts."""

        start = SOURCE.index("const LIGHT_KT")
        sense = SOURCE[start:SOURCE.index("\n}\n", SOURCE.index("function sense(")) + 2]
        got = self._run(
            sense +
            "console.log([sense(0.9, 3), sense(0.9, 4), sense(0.9), sense(-0.9, 0), sense(null, 2),"
            " sense(0.1, 2), sense(-0.9, 1), sense(null, 0)].join('|'));\n"
            "console.log(shoreKind({kt: 3, from: 20}, 214), shoreKind({kt: 4, from: 20}, 214),"
            " shoreKind({kt: 5, from: null}, 214), shoreKind({kt: null, from: 20}, 214),"
            " shoreKind({kt: 0, from: 0}, 214), shoreKind({kt: 2, from: 300}, 214));"
        )
        # Owner's request, 2026-10-07: the card names a light wind's side, and
        # 0 kt (KNZY's 00000KT, archived as 0° at 0 kt) is calm, not a due-north
        # wind. The charts still count all of those as one kind.
        assert got[0] == ("light offshore|offshore|offshore|calm|"
                          "|light cross-shore|light onshore|calm")
        assert got[1] == "still off still null still still"
        assert "sense(c.windOffshore, c.windKt)" in _lift("shoreWords")
        assert "windKt: NOW.wind ? NOW.wind.speed_kt : null," in SOURCE
        assert "windKt: h.local_wind_kt != null ? h.local_wind_kt : null," in SOURCE

    def test_the_forecast_tab_has_its_own_second_views(self):
        """Owner's call, 2026-10-02: on Forecast, Shore direction is the run day
        by day and the tide's second view is each day's range; the measured
        record's views stay on the other tab."""

        got = self._run(
            "const of = (c, subj, f) => chartViews(c).filter((v) => v.subj === subj).map(f).join(',');\n"
            "console.log(of('now', 'wind', (m) => m.id), of('now', 'tide', (m) => m.id));\n"
            "console.log(of('fc', 'wind', (m) => m.id + ':' + m.label), of('fc', 'tide', (m) => m.id + ':' + m.label));"
        )
        assert got[0] == "wind,shore tide,departure"
        assert got[1] == "wind:Wind,week:Shore direction tide:Tide,range:Daily range"

    def test_the_week_grid_is_each_forecast_hour_at_the_open_break(self):
        start = SOURCE.index("const LIGHT_KT")
        sense = SOURCE[start:SOURCE.index("\n}\n", SOURCE.index("function sense(")) + 2]
        got = self._run(
            sense +
            "CHAIN = 'fc';\n"
            "DATA = {generated_utc: 'g', breaks: [{id: 'coronado_north', name: 'North', shore_normal_deg: 194}],"
            " hourly: {start_utc: at(0), tide_m: Array(30).fill(1),"
            " local_wind: {kt: Array(30).fill(6).map((v, k) => (k === 5 ? null : k === 6 ? 0 : v)),"
            " from_deg: Array(30).fill(0).map((v, k) => (k < 10 ? 14 : 300)), gust_kt: []}}};\n"
            "const v = weekData('coronado_north');\n"
            "const cells = v.rows.flatMap((r) => r.cells.filter(Boolean));\n"
            "console.log(cells.length, cells.filter((c) => c.kind === 'off').length,"
            " cells.filter((c) => c.kind === 'still').length);\n"
            "console.log(weekRead(v, null));\n"
            "console.log(weekData('buoy'));"
        )
        # 30 hours, one with no forecast (a gap, not a cell), one calm; 14° is
        # straight offshore against a 194° normal, 300° is not.
        assert got[0] == "29 8 1"
        assert "North, through the run" in got[1] and "offshore 8 h" in got[1]
        assert got[2] == "null"

    def test_the_daily_range_is_each_days_biggest_swing(self):
        """Consecutive turns, not the calendar day's extremes: a lower low
        just past midnight must not make its day read as a neap."""

        got = self._run(
            "const clock = (iso) => iso.slice(11, 16);\n"
            "CHAIN = 'fc';\n"
            "DATA = {generated_utc: 'g', tide_turns: ["
            "{valid_utc: '2026-10-03T15:00:00Z', height_m: 1.8, event: 'high'},"
            "{valid_utc: '2026-10-03T21:00:00Z', height_m: 0.2, event: 'low'},"
            "{valid_utc: '2026-10-04T13:00:00Z', height_m: 1.5, event: 'high'},"
            "{valid_utc: '2026-10-04T17:00:00Z', height_m: 1.3, event: 'low'},"
            "{valid_utc: '2026-10-04T23:00:00Z', height_m: 1.9, event: 'high'},"
            "{valid_utc: '2026-10-05T07:30:00Z', height_m: -0.1, event: 'low'}]};\n"
            "const v = rangeData();\n"
            "console.log(v.days.length, v.days.map((d) => (d.hi.height_m - d.lo.height_m).toFixed(1)).join(','));\n"
            "console.log(rangeRead(v, 1));"
        )
        # In Los Angeles time: 3 Oct's biggest swing is 1.6; 4 Oct's is the
        # 1.9 high falling to a -0.1 low at 00:30 the next morning, 2.0 --
        # its own calendar day held only 1.5 to 1.3. The last turn starts
        # no swing and adds no day.
        assert got[0] == "2 1.6,2.0"
        assert "range 2.00 m" in got[1] and "high 1.90 m" in got[1] and "to low -0.10 m" in got[1]

    def test_the_tide_is_shaded_by_night(self):
        got = self._run(
            "WT.nights = [[at(1), at(3)]];\n"
            "const spec = chartSpec('tide', 'tide');\n"
            "const svg = chartPlot('tide', spec, 2, chartSteps('tide'), {v0: 0, v1: 8});\n"
            "console.log((svg.match(/class=\"nightband\"/g) || []).length,"
            " spec.legend.map((l) => l.cls).includes('nightband'));\n"
            "CHAIN = 'fc'; DATA = {generated_utc: 'g', hourly: {start_utc: at(0), tide_m: [1, 1, 1, 1],"
            " nights: [[at(2), at(9)]]}};\n"
            "console.log(chartSpec('tide', 'tide').night.length);"
        )
        assert got[0] == "1 true"
        assert got[1] == "1"

    def test_speeds_are_in_mph_and_the_tide_in_feet(self):
        got = self._run(
            "console.log(mphAxis(9).ticks.map((t) => t.text).join(','));\n"
            "console.log(tideAxis(-0.2, 2.1).ticks.map((t) => t.text).join(','));\n"
            "console.log(depAxis(0.25, 0.36).ticks.map((t) => t.text).join(','));\n"
            "console.log(depAxis(-0.1, 0.36).ticks.map((t) => t.text).join(','));"
        )
        assert got[0] == "0,5 mph,10 mph,15 mph"
        assert got[1] == "−2 ft,0,2 ft,4 ft,6 ft,8 ft"
        # The departure's axis runs from zero, not mirrored about it.
        assert got[2] == "0,+0.5 ft,+1 ft,+1.5 ft"
        assert got[3] == "−0.5 ft,0,+0.5 ft,+1 ft,+1.5 ft"

    def test_shore_direction_is_named_so_and_drawn_in_greys(self):
        """Owner's calls, 2026-10-01."""

        assert '{id: "shore", label: "Shore direction", at: "breaks", ranges: ["once", "every"]}' in SOURCE
        assert "Offshore by hour" not in SOURCE
        css = SOURCE[:SOURCE.index("</style>")]
        for kind, token in (("off", "--ink"), ("cross", "--soft"), ("on", "--line-strong")):
            assert f".series .sh-{kind},.chart .legend .sw.sh-{kind}{{fill:var({token})" in css
        assert "--sh-" not in SOURCE


class TestTheChartsCard:
    """Owner's design, 2026-11-30, from the claude.ai mock "Charts card
    options", version 3: every card's charts in one Charts card a tab, last
    on the tab; one menu a chart; a break row under a view drawn at a break;
    + at the foot, x on each chart while another is left; every tap on a
    Swell tab moves every chart to its break. Since 2026-12-01 (owner's
    calls): one chart to open, each chart its own window and 1D / 7D / ...
    row, "+ Add a chart" on its own line under the last chart."""

    PRELUDE = ("let SWELL_TAB = null; const STORE = {};\n"
               "globalThis.recall = (k) => (k in STORE ? STORE[k] : null);\n")

    def _run(self, script):
        return TestTheWeekChart()._run(self.PRELUDE + script)

    def test_it_opens_with_one_chart_and_adds_what_is_not_shown(self):
        got = self._run(
            "for (const c of ['now', 'fc']) {\n"
            "  const list = chartList(c);\n"
            "  const views = () => list.map((x) => x.view).join(',');\n"
            "  console.log(views());\n"
            "  list.push(newChart(c)); list.push(newChart(c)); console.log(views());\n"
            "  list.splice(1, 1); list.push(newChart(c)); console.log(views());\n"
            "  list.push(newChart(c)); list.push(newChart(c)); console.log(views());\n"
            "}"
        )
        # The first Swell view to open (owner's call, 2026-12-01); then the
        # first subject not on the card, else the first view not on it.
        assert got == ["height", "height,wind,tide", "height,tide,wind",
                       "height,tide,wind,window,origins",
                       "runs", "runs,wind,tide", "runs,tide,wind", "runs,tide,wind,trains,diff"]

    def test_each_chart_keeps_its_own_window(self):
        got = self._run(
            "SERIES = {station: '46232', generated_utc: 'g', steps: week(0, 191)};\n"
            "const list = chartList('now'); list.push(newChart('now'));\n"
            "const [a, b] = list.map((c) => chartKey(c));\n"
            "setChartRange(168, b);\n"
            "const span = (k) => { const v = chartView(SERIES.steps, k); return v.v1 - v.v0; };\n"
            "console.log(span(a), span(b));\n"
            "const on = (k) => (chartRanges(k).match(/data-chart-range=\"(\\w+)\" aria-pressed=\"true\"/) || [])[1];\n"
            "console.log(on(a), on(b));\n"
            "setChartView(SERIES.steps, 100, 130, a);\n"
            "console.log(span(a), span(b), on(a) || 'none', on(b));"
        )
        assert got == ["24 168", "1d 7d", "30 168 none 7d"]
        moving = SOURCE[SOURCE.index("function chartMoving("):]
        moving = moving[:moving.index("\n}\n")]
        assert "${chartRanges(key)}" in moving
        assert "let CHART_VIEW" not in SOURCE

    def test_a_chart_follows_the_swell_tab_until_picked_and_keeps_a_break_it_can_take(self):
        got = self._run(
            "const [h] = chartList('now'); const w = newChart('now', 'window');\n"
            "const s = newChart('now', 'shore');\n"
            "SWELL_TAB = 'coronado_south'; LAST_BREAK = 'coronado_south';\n"
            "console.log(chartWhose(h), chartWhose(w), chartWhose(s));\n"
            "SWELL_TAB = 'buoy';\n"
            "console.log(chartWhose(h), chartWhose(w), chartWhose(s));\n"
            "h.whose = 'coronado_north'; h.own = true; console.log(chartWhose(h));\n"
            "console.log(chartWhose(newChart('now', 'wind')), chartWhose(newChart('now', 'diff')));"
        )
        assert got == ["coronado_south coronado_south coronado_south",
                       "buoy coronado_south coronado_south",       # Window has no buoy
                       "coronado_north",                            # picked on the card
                       "null coronado_south"]                       # Wind: not at a place
        follow = SOURCE[SOURCE.index("function chartsFollow("):]
        follow = follow[:follow.index("\n}\n")]
        assert 'for (const chain of ["now", "fc"])' in follow
        assert "c.own = false; c.whose = null;" in follow
        select = SOURCE[SOURCE.index("function selectSwellTab("):]
        assert select[:select.index("\n}\n")].count("chartsFollow(id);") == 2

    def test_the_break_row_greys_what_a_view_cannot_take(self):
        got = self._run(
            "SWELL_TAB = 'coronado_center';\n"
            "const row = (c, id) => { const x = newChart(c, id);"
            " const html = chartWhoseRow(x, chartViewOf(id, c));"
            " return [...html.matchAll(/data-chart-whose=\"(\\w+)\" aria-selected=\"(\\w+)\"( disabled)?/g)]"
            ".map((m) => m[1].replace('coronado_', '') + (m[2] === 'true' ? '*' : '') + (m[3] ? '-' : '')).join(' ') || '(none)'; };\n"
            "for (const id of ['height', 'window', 'origins', 'diff', 'wind', 'shore', 'tide', 'departure'])"
            " console.log(id, row('now', id));\n"
            "CHAIN = 'fc';\n"
            "for (const id of ['runs', 'trains', 'diff', 'ensemble', 'week', 'range']) console.log(id, row('fc', id));"
        )
        assert got == ["height north center* south buoy", "window north center* south buoy-",
                       "origins north center* south buoy", "diff (none)", "wind (none)",
                       "shore north center* south", "tide (none)", "departure (none)",
                       "runs north center* south buoy", "trains north center* south buoy",
                       "diff (none)", "ensemble (none)", "week north center* south", "range (none)"]

    def test_each_tab_keeps_its_list_across_a_refresh(self):
        got = self._run(
            "STORE[`${KEEP.chartList}.now`] = JSON.stringify([{view: 'origins', whose: 'buoy', own: true},"
            " {view: 'nonesuch'}, {view: 'window', whose: 'buoy', own: true, span: 604800000},"
            " {view: 'tide', span: 'x'}]);\n"
            "STORE[`${KEEP.chartList}.fc`] = 'not json';\n"
            "recallCharts('now'); recallCharts('fc');\n"
            "console.log(chartList('now').map((c) => c.view + ':' + c.own + ':' + c.whose"
            " + ':' + (c.win ? c.win.to / 3600000 : null)).join(','));\n"
            "console.log(chartList('fc').map((c) => c.view).join(','));"
        )
        # A view the tab does not know is left off; a break the view cannot
        # take is not held; a window is kept as its span.
        assert got == ["origins:true:buoy:null,window:false:null:168,tide:false:null:null", "runs"]
        assert "for (const chain of [\"now\", \"fc\"]) recallCharts(chain);" in SOURCE
        # The key moved on 2026-12-01, so a list of three kept from before
        # opens as one, once.
        assert 'chartList: "nado-waves.chart-list"' in SOURCE
        keep = SOURCE[SOURCE.index("function keepCharts("):]
        assert "${KEEP.chartList}.${chain}" in keep[:keep.index("\n}\n")]

    def test_its_title_break_row_and_spacing(self):
        """Owner's calls, 2026-12-01: the title in every card's title type;
        the break row drawn as the chart's menu is (one grey outline round
        the tabs, words in ink, the picked tab outlined in ink); 17.5 px
        either side of the rule between charts and above "+ Add a chart"."""
        css = SOURCE[:SOURCE.index("</style>")]
        title = css[css.index(".cond > .lbl,.chead > .lbl{"):]
        title = title[:title.index("}")]
        assert "font-size:14px;font-weight:700;color:var(--ink)" in title and "letter-spacing:.1em" in title
        assert (".charts-card > .chart > .chart-head{font-size:14px;font-weight:700;color:var(--ink);"
                "letter-spacing:.1em}") in css
        assert ".charts-card .subtabs{align-self:stretch;background:var(--card);border-color:var(--line-strong)}" in css
        assert ".charts-card .subtabs button{color:var(--ink)}" in css
        assert ('.charts-card .subtabs button[aria-selected="true"]{background:transparent;'
                "box-shadow:inset 0 0 0 1px var(--ink)}") in css
        # The fold's 6 px gap plus 11.5 px of margin: 17.5 px, measured.
        assert ".chart-fold,.chart-body{display:flex;flex-direction:column;gap:6px}" in css
        assert ("padding-top:17.5px;margin-top:11.5px}" in
                css[css.index(".charts-card .chart-body + .chart-body{"):])
        foot = css[css.index(".charts-foot{"):]
        # 17.5 px from "+ Add a chart" to the card's edge (2026-12-18).
        assert "margin:11.5px 0 -2.5px" in foot[:foot.index("}")]
        # The title's words 10 px over the first menu, as over a headline.
        # The title's ink 17.5 px over the first menu's border, as the
        # Swell card's title over its headline's ink (measured in pixels).
        assert ".charts-card .chart-fold > .chart-body:first-child{margin-top:5.5px}" in css

    def test_plus_and_x_never_focus_a_menu(self):
        """Owner's report, 2026-12-01: focusing a chart's menu after + or x
        opened its picker on iOS and zoomed the page to its 14 px text."""
        wire = SOURCE[SOURCE.index("function wireCharts"):]
        add = wire[wire.index('if (e.target.closest("[data-chart-add]"))'):]
        add = add[:add.index("return;")]
        assert 'chartRedraw("[data-chart-add]", {scroll: false});' in add
        remove = wire[wire.index('const remove = e.target.closest("[data-chart-remove]");'):]
        remove = remove[:remove.index("// A break picked on the card")]
        assert "[data-chart-remove=" in remove and "{scroll: false}" in remove
        assert "data-chart-mode" not in add and "data-chart-mode" not in remove
        # Picking a view refocuses the menu only with a fine pointer.
        change = wire[wire.index('listen(strip, "change"'):]
        change = change[:change.index("\n  });\n")]
        assert 'matchMedia("(pointer: coarse)")' in change
        assert "chartRedraw(coarse ? null :" in change

    def test_x_while_another_chart_is_left_and_plus_at_the_foot(self):
        body = SOURCE[SOURCE.index("function chartBody("):]
        body = body[:body.index("\n}\n")]
        assert "const many = chartList().length > 1;" in body
        foot = SOURCE[SOURCE.index("function chartsFoot("):]
        foot = foot[:foot.index("\n}\n")]
        # On its own line: the window's row is each chart's, not the foot's.
        assert "<span>Add a chart</span>" in foot and "ranges" not in foot
        wire = SOURCE[SOURCE.index("function wireCharts"):]
        assert "if (k < 0 || list.length < 2) return;" in wire


class TestTheForecastCharts:
    """The Forecast tab's charts (owner's request, 2026-09-29): the model's
    3-hourly hours, what the page showed then for the hours already gone, and
    46232 carried in beside them. Nothing is a band, and no difference between
    the forecast and the observed line goes on screen."""

    FIXTURE = (
        "Date.now = () => Date.parse('2026-09-20T07:30:00Z');\n"
        "const when = (iso) => iso;\n"
        "const at = (h) => new Date(Date.UTC(2026, 8, 20, h)).toISOString().replace('.000Z', 'Z');\n"
        "const hourOf = (h, hs, extra = {}) => ({valid_utc: at(h), lead_h: h, hs_nearshore_m: hs,"
        " nearshore: {breaking: {hs_m: hs, depth_m: 2}}, trains: [{hs_m: hs, period_s: 14, from_deg: 205},"
        " {hs_m: 0.2, period_s: 6, from_deg: 280, wind_sea: true}, {hs_m: 0.05, period_s: 1, from_deg: 270,"
        " local: true}], ...extra});\n"
        "let DATA = {generated_utc: at(5), cycle_utc: at(0), station: '46232', breaks: ["
        "{id: 'coronado_north', swell_window: [{from: 200, to: 240}], hours: [0, 3, 6, 9, 12].map((h) => hourOf(h, 1.0 + h / 100))},"
        "{id: 'coronado_south', hours: [0, 3, 6, 9, 12].map((h) => hourOf(h, 0.7))}],"
        " buoy: [0, 3, 6, 9, 12].map((h) => ({valid_utc: at(h), hs_m: 1.5, trains: []})),"
        " runs: [{cycle_utc: at(-6), start_utc: at(-6), step_h: 3,"
        " hs_m: {buoy: [1.4, 1.4, 1.4, 1.4], coronado_north: [0.9, 0.9, 0.9, null]}}],"
        " ensemble: {available: true, cycle_utc: at(0), hours: [0, 3, 12].map((h) => ({valid_utc: at(h),"
        " lead_h: h, hs_mean_m: 1.8, hs_spread_m: 0.1, p_gt_1m: 1, p_gt_2m: 0.3})),"
        " coverage: [{lead_from_h: 0, lead_to_h: 24, n: 400, first_utc: at(-48), last_utc: at(0),"
        " inside_1: 0.07}, {lead_from_h: 24, lead_to_h: 72, n: 12}]}};\n"
        "const past = (h) => ({valid_utc: at(h), from: 'past', lead_h: h + 6, entry: {cycle_utc: at(-6),"
        " buoy: {hs_m: 1.4}, breaks: {coronado_north: {hs_m: 0.9, hs_basis: 'breaking'},"
        " coronado_south: {hs_m: 0.6, hs_basis: '5m'}}, detail: null}});\n"
        "let STEPS = [past(-3), past(0), past(3), {valid_utc: at(6), from: 'cycle', index: 2, lead_h: 6},"
        " {valid_utc: at(12), from: 'cycle', index: 4, lead_h: 12}];\n"
        "let CURSOR = 3;\n"
        "let MEASURED = {generated_utc: at(4), steps: ["
        "{valid_utc: at(0), gap: false, buoy: {hs_m: 1.6}, breaks: {coronado_north: {hs_m: 1.1, hs_basis: 'breaking'},"
        " coronado_south: {hs_m: 0.8, hs_basis: 'breaking'}}},"
        "{valid_utc: at(3), gap: true}]};\n"
        "useChain('fc');\n"
        "const plain = (h) => h.replace(/<[^>]+>/g, '').replace(/&middot;/g, '·');\n"
    )

    def _run(self, script):
        return TestTheWeekChart()._run(self.FIXTURE + script)

    def test_the_hours_are_every_three_and_a_missing_one_is_a_gap(self):
        got = self._run(
            "const st = fcSteps();\n"
            "console.log(st.map((s) => s.valid_utc.slice(11, 13)).join(','));\n"
            "console.log(st.map((s) => { const b = s.shown.breaks.coronado_north;"
            " return b ? b.hs_m : 'none'; }).join(','));\n"
            "console.log(st.map((s) => { const b = s.run.breaks.coronado_north;"
            " return b ? b.hs_m : 'none'; }).join(','));"
        )
        # 09Z is covered by neither the log nor an offered hour: a gap.
        assert got[0] == "21,00,03,06,09,12"
        # Before this run was published, the log's figure; after, this run's.
        assert got[1] == "0.9,0.9,0.9,1.06,none,1.12"
        assert got[2] == "none,1,1.03,1.06,1.09,1.12"

    def test_only_a_breaking_height_is_drawn(self):
        got = self._run(
            "console.log(fcSteps().map((s) => { const b = s.shown.breaks.coronado_south;"
            " return b ? String(b.hs_m) : 'none'; }).join(','));"
        )
        assert got == ["null,null,null,0.7,none,0.7"]

    def test_observed_only_once_the_hour_has_passed_and_a_gap_stays_one(self):
        got = self._run(
            "console.log(fcSteps().map((s) => s.state).join(','));\n"
            "console.log(fcSteps()[1].observed.breaks.coronado_north, fcSteps()[1].observed.buoy);"
        )
        # 06Z has passed but no collection has rebuilt it yet: not a gap.
        assert got[0] == "none,value,gap,pending,future,future"
        assert got[1] == "1.1 1.6"

    def test_earlier_runs_line_up_by_time(self):
        got = self._run(
            "console.log(fcSteps().map((s) => { const e = s.earlier[0];"
            " return e ? String(e.breaks.coronado_north) : 'none'; }).join(','));"
        )
        assert got == ["0.9,0.9,null,none,none,none"]

    def test_forecast_and_observed_is_the_runs_view_and_opens_first(self):
        """Owner's call, 2026-09-30: the separate "Forecast & observed" view is
        gone; the runs view took its name and opens first."""

        got = self._run(
            "console.log(FC_MODES.map((m) => m.id + ':' + m.label).join('|'));\n"
            "console.log(chartList('fc')[0].view, chartModeFor(chartKey(chartList('fc')[0], 'fc')));\n"
            "const spec = chartSpec('coronado_north', 'height');\n"
            "console.log(spec.lines.map((l) => l.cls).join(','), spec.now);"
        )
        assert got[0] == ("runs:Forecast + Observed|trains:Swell trains|diff:North vs. South"
                          "|ensemble:Ensemble")
        # The card's first chart opens on it.
        assert got[1:] == ["runs runs", "run,obs,main 3.5"]

    def test_the_runs_chart_draws_each_run_and_calls_the_spread_no_range(self):
        got = self._run(
            "const spec = chartSpec('coronado_north', 'runs');\n"
            "console.log(spec.lines.map((l) => l.cls).join(','));\n"
            "console.log(plain(spec.read(1)));\n"
            "console.log(spec.says);"
        )
        assert got[0] == "run,obs,main"
        # An hour gone by: the last forecast before it, not the newest run's.
        assert got[1] == "Shown then 0.90 m · 1 earlier run 0.90 m · observed 1.10 m"
        assert "not a range the swell will fall in" in got[2]

    def test_the_trains_are_dots_without_the_local_chop(self):
        got = self._run(
            "const spec = chartSpec('coronado_north', 'trains');\n"
            "console.log(spec.lines.length, spec.dots.filter((d) => d.i === 3).map((d) => d.cls).join('|'));\n"
            "console.log(spec.lane.points.filter((p) => p.i === 3).map((p) => p.v).join(','));\n"
            "console.log(spec.lane.arcs.length);\n"
            "console.log(spec.read(0));\n"
            "const svg = chartPlot('coronado_north', spec, 3, fcSteps(), {v0: 0, v1: 5});\n"
            "console.log((svg.match(/class=\"tr[^\"]*\"/g) || []).length, (svg.match(/ on\"/g) || []).length);"
        )
        assert got[0] == "0 tr|tr ws"
        assert got[1] == "205,280"
        assert got[2] == "1"
        assert got[3] == "the trains for this hour were not kept"
        # The first three hours are an earlier run's whose trains were not
        # kept; the two this run offers carry two trains each.
        assert got[4] == "4 2"

    def test_north_vs_south_is_north_less_south(self):
        got = self._run(
            "const spec = chartSpec('coronado_north', 'diff');\n"
            "console.log(spec.lines[1].values.map((v) => v == null ? 'none' : v.toFixed(2)).join(','));\n"
            "console.log(spec.lines[0].values[1].toFixed(2));"
        )
        # South's past figures were at 5 m, not breaking, so no difference; and
        # 09Z, which no build offered, is a gap though the run holds a figure.
        assert got == ["none,none,none,0.36,none,0.42", "0.30"]

    def test_an_hour_no_forecast_covered_is_never_filled_from_the_run(self):
        """The newest run's own figure for an hour the page never offered is
        not what a reader could have seen: a gap, on every chart of heights."""

        got = self._run(
            "for (const [id, mode] of [['coronado_north', 'runs'], ['buoy', 'ensemble']]) {\n"
            "  const spec = chartSpec(id, mode), ln = spec.lines.find((l) => l.cls === (mode === 'runs' ? 'main' : 'model'));\n"
            "  console.log(ln.values.map((v) => v == null ? 'none' : v.toFixed(2)).join(','), '|', plain(spec.read(4)));\n"
            "}"
        )
        assert got[0].startswith("0.90,0.90,0.90,1.06,none,1.12 | no forecast for this hour")
        assert got[1].startswith("1.40,1.40,1.40,1.50,none,1.50 | no ensemble for this hour")

    def test_the_buoy_tab_offers_no_difference_between_breaks(self):
        got = self._run(
            "const where = (w) => FC_MODES.filter((m) => viewPlaces(m).includes(w)).map((m) => m.id).join(',');\n"
            "console.log(where('buoy')); console.log(where('coronado_north'));"
        )
        # The ensemble is total height at the buoy, with no direction for a
        # break's windows: the buoy's tab only.
        assert got == ["runs,trains,ensemble", "runs,trains,diff"]

    def test_the_ensemble_band_comes_with_how_often_the_buoy_fell_inside_it(self):
        got = self._run(
            "const spec = chartSpec('buoy', 'ensemble');\n"
            "console.log(spec.lines.map((l) => l.cls).join(','));\n"
            "console.log(spec.band.hi.map((v) => v == null ? 'none' : v.toFixed(1)).join(','));\n"
            "console.log(spec.says);\n"
            "console.log(plain(spec.read(1)));\n"
            "const svg = chartPlot('buoy', spec, 1, fcSteps(), {v0: 0, v1: 5});\n"
            "console.log((svg.match(/<polygon class=\"ensband\"/g) || []).length);"
        )
        # The mean is the line the years are drawn from (owner, 2026-12-23).
        assert got[0] == "model,obs,main"
        # 06Z and 09Z have no ensemble hour: a gap in the band, never bridged.
        assert got[1] == "none,1.9,1.9,none,none,1.9"
        assert "fell inside the band on 7% of hours within a day (400 forecast hours" in got[2]
        assert "about 68%" in got[2] and "no direction" in got[2]
        assert got[3].startswith("Ensemble mean 1.80 m ±0.3 ft (±0.10 m) · 30% of members above")
        # One run of two hours is a polygon; the lone 12Z hour cannot be one.
        assert got[4] == "1"

    def test_an_unmeasured_band_says_so(self):
        got = self._run(
            "DATA.ensemble.coverage = [];\n"
            "console.log(chartSpec('buoy', 'ensemble').says);"
        )
        assert "has not been measured yet" in got[0]

    def test_the_two_chains_keep_their_own_window_hour_and_view(self):
        got = self._run(
            "const f = chartList('fc')[0]; f.view = 'trains'; CHART_AT = at(6);"
            " setChartRange(24, chartKey(f, 'fc'));\n"
            "useChain('now');\n"
            "console.log(chartList('now')[0].view, CHART_AT, chartList('now')[0].win);\n"
            "chartList('now')[0].view = 'window';\n"
            "useChain('fc');\n"
            "console.log(chartList('fc')[0].view, CHART_AT, (f.win.to - f.win.from) / 3600000);\n"
            "useChain('now');\n"
            "console.log(chartList('now')[0].view);"
        )
        # Each tab its own window and hour, and its own list of charts.
        assert got == ["height null null", f"trains 2026-09-20T06:00:00Z 24", "window"]

    def test_the_opening_view_puts_the_present_a_quarter_in(self):
        got = self._run(
            "const st = fcSteps();\n"
            "const v = chartView(st); console.log(v.v0, v.v1);\n"
            "console.log(chartIndex(st));"
        )
        # Six 3-hourly hours cover 15 h; the whole of it is shown, and the
        # picked hour is the one the page is on.
        assert got == ["0 5", "3"]

    def test_a_three_hourly_axis_still_marks_midnight(self):
        got = self._run(
            "const st = Array.from({length: 17}, (_, k) => ({valid_utc: at(3 * k)}));\n"
            "console.log(timeTicks(st, 0, 16).map((t) => t.i.toFixed(2) + ':' + t.label).join(','));"
        )
        # Local midnight (07Z in September) falls between two 3-hourly hours.
        assert got[0].startswith("2.33:") and got[0].count(":") >= 2

    def test_nothing_on_the_forecast_charts_reads_as_a_score(self):
        """No band and no score, except the ensemble's band, which is drawn only
        beside the share of hours 46232 fell inside it (tested above)."""

        section = SOURCE[SOURCE.index("function fcSpec"):SOURCE.index("// The y axis for the hours in view:")]
        section = (section[:section.index('if (mode === "ensemble" && buoy) {')]
                   + section[section.index("// Forecast + Observed (owner's name"):])
        for word in ("band", "%", "error of", "actual", "confiden"):
            text = [line for line in section.splitlines() if word in line and "`" in line
                    and not line.strip().startswith("//")]
            if word == "band":
                assert not [line for line in text if re.search(r"\bbands?\b", line)], text
            elif word == "%":
                assert not [line for line in text if "%K" not in line], text
            else:
                assert not text, text


class TestTheProvenanceDivider:
    """Owner's design, 2026-09-27: a rule above the provenance lines on every
    card, on both tabs. Retired 2026-10-02 (owner's call) for space alone,
    still set once on the block every card's provenance goes through, so no
    card can be left out."""

    def test_it_is_spaced_by_the_provenance_block_itself(self):
        css = SOURCE[:SOURCE.index("</style>")]
        rule = css[css.index(".cond .srcs{"):]
        rule = rule[:rule.index("}")]
        assert "border" not in rule and "padding-top" not in rule
        assert "margin-top:12px" in rule

    def test_every_provenance_line_goes_through_that_block(self):
        assert 'return body ? `<div class="srcs">${body}</div>` : "";' in SOURCE
        # Cards build their provenance with srcLines, never a bare src line
        # outside it (the chart's own explanation is inside its fold).
        cards = SOURCE[SOURCE.index("function renderConditions("):]
        cards = cards[:cards.index("\nfunction renderBreaks(")]
        assert "srcLines(" in cards and '<span class="src">' not in cards

    def test_measured_is_the_selected_tabs_blue(self):
        """Owner's call, 2026-10-09: the observed values under past forecast
        hours in the blue of the selected tab, both themes, from one token."""

        css = SOURCE[:SOURCE.index("</style>")]
        assert css.count("--measured:") == 1
        assert "--measured:var(--surf);" in css
        assert ".series .ln.ens{stroke:var(--soft)" in css      # the ensemble is not blue too

    def test_the_observed_wind_sits_under_the_local_forecast(self):
        """Owner's call, 2026-10-09: KNZY is a local observation, so its box
        goes under the Local forecast, not under GFS-Wave's wind at the buoy."""

        local = SOURCE[SOURCE.index("function localWindBlock"):]
        local = local[:local.index("\n}\n")]
        assert local.index("windShore(cards)") < local.index("${seen}")
        render = SOURCE[SOURCE.index("function renderConditions"):]
        assert "localWindBlock(hour, cards, past, seenWind)" in render

    def test_the_local_wind_is_the_cards_only_reading(self):
        """Owner's requests: on the Forecast tab the NWS wind (and KNZY's
        observed wind after it under a past hour) leads (2026-10-20), and
        GFS-Wave's wind "At the buoy" that followed it is gone (2026-11-30);
        "Local" is no heading."""

        render = SOURCE[SOURCE.index("function renderConditions"):]
        card = render[render.index('const local = localWindBlock('):]
        card = card[:card.index('data-card="tide"')]
        assert card.index('<span class="lbl">Wind</span>') < card.index("${local}")
        assert "At the buoy" not in card and "sublbl" not in SOURCE

    def test_a_measured_box_under_a_value_gets_room_above_it(self):
        """Owner's design, 2026-09-27: on the wind and tide cards the measured box
        sat in the card's 2 px gap, tight against the value above it."""

        css = SOURCE[:SOURCE.index("</style>")]
        assert ".cond > .measured{margin-top:8px}" in css

    def test_the_chart_no_longer_draws_its_own(self):
        css = SOURCE[:SOURCE.index("</style>")]
        assert ".chart{display:flex;flex-direction:column;gap:6px}" in css

    def test_the_charts_draw_no_description_under_the_legend(self):
        """Owner's call, 2026-10-01: no description under any chart. What a
        chart is stays as its plot's spoken label and on docs.html; the one
        line kept is the Ensemble's measured coverage, because the band is
        drawn only beside it. Never a second provenance block either."""

        body = SOURCE[SOURCE.index("function chartBody("):]
        body = body[:body.index("\n}\n")]
        assert "srcLines(" not in body
        assert "spec.says" not in body
        assert '${spec.held ? `<span class="chart-note">${period(drawDashes(spec.held))}</span>` : ""}' in body
        assert SOURCE.count("held: measured,") == 1               # the Ensemble's alone
        assert 'aria-label="${svgText(label)}"' in SOURCE          # still spoken


class TestHousekeeping20260930:
    """Owner's calls, 2026-09-30."""

    def test_the_observed_tab_is_live_in_quotes(self):
        """Owner's call, 2026-10-01: the label points at the updating feeds,
        and the quotation marks keep it from claiming the present; each
        card's countdown carries the honesty about how live it is."""

        assert 'aria-controls="now-page">&ldquo;LIVE&rdquo;</button>' in SOURCE
        assert "NOW(ISH)" not in SOURCE and "NOW(ISH)" not in INFO
        assert "What &ldquo;LIVE&rdquo; is standing on" in INFO

    def test_the_readout_keeps_room_for_three_lines(self):
        """A reading that grows onto a third line while scrubbing must not push
        the plot down under the finger."""

        css = SOURCE[:SOURCE.index("</style>")]
        rule = css[css.index(".chart .readout{"):]
        assert "min-height:calc(3 * 1.45em)" in rule[:rule.index("}")]

    def test_the_breaks_are_named_with_capitals(self):
        for lower in ("North less south", "less south's", "north less south"):
            assert lower not in SOURCE and lower not in INFO, lower


class TestTheLocalWindOnTheForecastTab:
    """The NWS grid's wind on the sand under the model's wind at the buoy, and
    the per-break offshore reading made from it -- never from the buoy's."""

    def _run(self, script):
        node = shutil.which("node")
        if node is None:
            pytest.skip("node is not available")

        def fn(name):
            start = SOURCE.index(f"function {name}(")
            return SOURCE[start:SOURCE.index("\n}\n", start) + 2]

        prelude = UNITS_JS + (
            "const FT_PER_M = 3.28084; const MPH_PER_KT = 1.15078; let SWELL_TAB = 'coronado_north';\n"
            "const speed = (kt) => `${Math.round(kt * MPH_PER_KT)} mph (${Math.round(kt)} kt)`;\n"
            "const when = (iso) => iso; const period = (t) => t;\n"
            "const srcLines = (lines, due = '') => [].concat(lines || []).filter(Boolean)"
            ".map((l) => `<src>${l}</src>`).join('') + (due ? `<src>${due}</src>` : '');\n"
            "const pillWhen = (iso) => `at ${iso}`; const ageSpan = (iso) => `<age>${iso}</age>`;\n"
            "let DATA = {local_wind: {available: true, office: 'SGX', grid_x: 55, grid_y: 12,"
            " updated_utc: '2026-09-30T04:00:00Z'}};\n"
        )
        body = "".join(fn(n) for n in ("compass", "point", "sense", "shoreWords", "shoreRose", "windShore",
                                       "localWindBlock",
                                       "localWindPills", "modelPills", "headPills"))
        body += SOURCE[SOURCE.index("const ORDER = "):SOURCE.index("\n", SOURCE.index("const SHORT = ")) + 1]
        start = SOURCE.index("const windVal")
        body += "const LIGHT_KT = 3;\n" + SOURCE[start:SOURCE.index(";\n", start) + 2]
        start = SOURCE.index("const windHeard")
        body += SOURCE[start:SOURCE.index(";\n", start) + 2]
        out = subprocess.run([node, "-e", prelude + body + script], capture_output=True,
                             text=True, check=True).stdout
        return out.strip()

    def test_the_local_wind_and_each_breaks_reading(self):
        got = self._run(
            "const hour = {local_wind_from_deg: 30, local_wind_kt: 8, local_gust_kt: 14};\n"
            "const cards = [{id: 'coronado_north', windOffshore: 0.96}, {id: 'coronado_south', windOffshore: -0.5}];\n"
            "console.log(localWindBlock(hour, cards, false, '').replace(/\\s+/g, ' '));\n"
            "console.log(localWindPills(hour, '2026-09-30T04:00:00Z'));"
        )
        got, pill = got.splitlines()
        assert "sublbl" not in got and "NNE 30°" in got and "9 mph (8 kt)" in got
        # The gust on the reading's line after a comma, one piece, its speed in
        # the headline's weight (owner's call, mock round 5, by 2026-12-15).
        assert ('9 mph (8 kt),</span> <span class="gust"><span class="unit">gusting</span> 16 mph</span></span>'
                in got)
        assert ('<span class="shore-name">North</span><span class="shore-side"><span class="nw">Offshore</span>'
                in got)
        assert ('<span class="shore-name">South</span><span class="shore-side"><span class="nw">Onshore</span>'
                in got)
        # Its pills, without a dot (owner's request, 2026-10-15), in the
        # card's title row (2026-11-08): the service at the right, its grid
        # cell beside it, and a tap for when it was last updated.
        assert "NWS" not in got
        assert '<span class="pill">NWS</span>' in pill
        assert '<span data-head-text="a">Grid SGX 55,12</span>' in pill
        assert '<span data-head-text="b" class="off">Updated at 2026-09-30T04:00:00Z</span>' in pill
        assert 'data-head-key="fc-local-wind"' in pill and "data-head-live" not in pill
        assert "ring" not in pill and "status" not in pill

    def test_light_is_on_a_line_of_its_own_so_the_roses_stay_in_line(self):
        """Owner's request, 2026-12-20: "Light offshore" fits on one line
        where "Light cross-shore" takes two, which pushed that break's rose
        down. "Light" always on its own line; a one-word side stays one line,
        and the space stays for a screen reader. Light is the one wind's
        speed, so all three breaks take it or none do."""
        got = self._run(
            "const cards = [{id: 'coronado_north', windOffshore: 0.6, windKt: 3, windFrom: 70, normal: 214},"
            " {id: 'coronado_center', windOffshore: 0.1, windKt: 3, windFrom: 70, normal: 221},"
            " {id: 'coronado_south', windOffshore: 0.9, windKt: 9, windFrom: 70, normal: 241}];\n"
            "console.log(windShore(cards));"
        )
        assert ('<span class="shore-side"><span class="nw">Light</span> <br><span class="nw">offshore</span></span>'
                in got)
        assert ('<span class="shore-side"><span class="nw">Light</span> <br><span class="nw">cross-shore</span></span>'
                in got)
        assert '<span class="shore-side"><span class="nw">Offshore</span></span>' in got
        assert got.count("<br>") == 2

    def test_a_past_hour_names_its_own_builds_update(self):
        """A past hour's pill names the update the build that showed it read
        (owner's request, 2026-10-15), and none when that build kept none --
        never today's."""
        got = self._run(
            "const hour = {local_wind_from_deg: 30, local_wind_kt: 8};\n"
            "console.log(localWindPills(hour, '2026-09-29T10:00:00Z'));\n"
            "console.log(localWindPills(hour, undefined));"
        )
        first, second = got.splitlines()
        assert "Updated at 2026-09-29T10:00:00Z" in first
        # With nothing to switch to, its two pills are no button.
        assert "Updated" not in second and "<button" not in second
        assert '<span class="pill-swap"><span>Grid SGX 55,12</span></span>' in second

    def test_a_calm_hour_reads_calm_not_north(self):
        """A calm is archived as 0° at 0 kt; the card says Calm, never "N 0°"
        (owner's request, 2026-10-07), and each break in the shore box reads
        "—", no side (owner's call, mock round 8, 2026-12-15; it read "calm")."""
        got = self._run(
            "const hour = {local_wind_from_deg: 0, local_wind_kt: 0};\n"
            "const cards = [{id: 'coronado_north', windOffshore: 0.97, windKt: 0}];\n"
            "console.log(localWindBlock(hour, cards, false).replace(/\\s+/g, ' '));"
        )
        assert '<span class="val">Calm</span>' in got and "N 0°" not in got
        assert '<span class="shore-side"><span class="nw">—</span></span>' in got
        assert "no side set" not in got and "at this break" not in got

    def test_a_variable_wind_reads_variable_not_not_collected(self):
        """KNZY's VRB03KT has a speed and no direction: the card shows it as
        "Variable at", never "not collected" (owner's request, 2026-10-07),
        and each break in the shore box reads "—", no side, at any speed
        (owner's call, mock round 8, 2026-12-15; it read "no direction")."""
        got = self._run(
            "console.log(windVal(null, 3).replace(/<[^>]+>/g, ''), '|', windHeard({from_deg: null, speed_kt: 3}),"
            " windHeard({from_deg: null, speed_kt: null}), windHeard(null));\n"
            "console.log(windShore([{id: 'coronado_north', windOffshore: null, windKt: 3, windVariable: true},"
            " {id: 'coronado_south', windOffshore: null, windKt: 6, windVariable: true}]));"
        )
        first, second = got.splitlines()
        assert first == "Variable at 3 mph (3 kt) | true false false"
        assert second.count('<span class="shore-side"><span class="nw">—</span></span>') == 2
        assert "variable" not in second.lower() and "at this break" not in second

    def test_an_hour_without_it_says_so_and_a_past_hour_borrows_nothing(self):
        got = self._run(
            "console.log(JSON.stringify(localWindBlock({}, [], true)));\n"
            "DATA.local_wind = {available: false, why: 'api.weather.gov: HTTP 503'};\n"
            "DATA.wind = {from_deg: 300, speed_kt: 9, station: 'KNZY', observed_utc: '2026-09-30T03:52:00Z'};\n"
            "console.log(localWindBlock({}, [], false).replace(/\\s+/g, ' '));"
        )
        first, second = got.splitlines()
        assert "no local forecast" in first and "srcs" not in first
        # KNZY's reading never stands in: it is not a forecast (owner's call,
        # 2026-10-15).
        assert "no local forecast" in second and "api.weather.gov: HTTP 503" in second
        assert "KNZY" not in second and "300" not in second

    def test_the_forecast_cards_read_offshore_from_the_local_wind(self):
        cards = SOURCE[SOURCE.index("function cardsForForecast"):]
        cards = cards[:cards.index("\n}\n")]
        assert "windOffshore: h.local_wind_offshore" in cards
        assert "windOffshore: b.wind_offshore" not in cards


def _lift(name: str) -> str:
    """One of the page's functions or one-line consts, by name, for Node."""

    for start, end in ((f"function {name}(", "\n}\n"), (f"const {name} = ", ";\n")):
        if start in SOURCE:
            a = SOURCE.index(start)
            return SOURCE[a:SOURCE.index(end, a) + len(end)]
    raise ValueError(name)


def _node_run(script: str) -> str:
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not available")
    return subprocess.run([node, "-e", script], capture_output=True, text=True, check=True).stdout


class TestOrigin:
    """Where the trains now arriving were born (owner's request, 2026-10-02;
    `forecast.origin`, BRIEFING §37). A measurement run backwards, on the
    LIVE tab only. Since 2026-11-28 (owner's request) a line under the train
    it is matched to, never a fold of its own."""

    def test_it_sits_under_its_train_and_has_no_fold(self):
        """Owner's request, 2026-11-28: no Origin line, count, rule or stored
        open state on any tab, and no one block for the beach on a wide
        screen. Each break's trains carry its origins, and 46232's on the
        Buoys tab and the wide buoys card carry the buoy's."""

        for gone in ("function originFold", "function beachOrigin", "ORIGIN_OPEN", "setOriginOpen",
                     "data-origin-head", "data-origin-tab", "originOpen", "origin-fold"):
            assert gone not in SOURCE, gone
        panel = SOURCE[SOURCE.index("function breakPanel"):SOURCE.index("function depthLabel")]
        assert "origins: rowOrigins(c.origin, c.trains), site: c.id})" in panel
        assert "origins: rowOrigins(origin, buoy.trains), site: BUOY_TAB})" in SOURCE
        assert '{pills: buoyPills ? due : "", origin}' in SOURCE
        assert "buoyAged, {named: false, origin})" in SOURCE
        assert 'origin: originFor("buoy")' in SOURCE

    def test_it_comes_from_the_observed_chain_only(self):
        now = SOURCE[SOURCE.index("function cardsForNow"):SOURCE.index("function pastNearshore")]
        forecast = SOURCE[SOURCE.index("function cardsForForecast"):SOURCE.index("function trainList")]
        assert "origin: originFor(b.id)" in now
        assert "origin" not in forecast
        assert "NOW && NOW.origin" in SOURCE and "DATA.origin" not in SOURCE

    def test_which_row_a_storm_and_a_reading_take(self):
        """A storm's row is the one its own test passed (`stormtrack.
        _from_storm`): its period from within SAME_SOURCE_DEG of NHC's
        bearing, so of two rows sharing a period only the storm's (South,
        6 Oct 12Z: 14.3 s from 257 and 173 degrees, Rachel at 167). Its band
        cut into two rows is one origin on both. A reading takes the first
        row of its period, as `origin.match` does. A row past the list's
        limit is not on the card, and neither is its origin."""

        script = ("const SAME_SOURCE_DEG = 45;\n"
                  + "".join(_lift(n) for n in ("nearDeg", "stormPeriods", "trainHeads", "samePeriod",
                                               "stormKind", "rowOrigins"))
                  + "const hurricaneEntry = (h) => 'storm ' + h.name;\n"
                  "const readingEntry = (a) => 'reading ' + a.first_utc;\n"
                  "const trains = [{period_s: 14.3, from_deg: 257}, {period_s: 14.3, from_deg: 173},"
                  " {period_s: 11.1, from_deg: 200}, {period_s: 9.9, lobes: [[300, 0.6], [180, 0.4]]},"
                  " {period_s: 8.0, from_deg: 270}];\n"
                  "const at = (p, deg, also) => ({train_period_s: p, bearing_deg: deg, strength: 'hurricane',"
                  " also_periods_s: also});\n"
                  "const o = {hurricanes: [{storm: 'EP18', name: 'Rachel', at: at(14.3, 167, [11.1])},"
                  " {storm: 'EP19', name: 'Lobe', at: at(9.9, 200)},"
                  " {storm: 'EP20', name: 'Far', at: at(8.0, 270)}],"
                  " current: [{first_utc: 'A', train_period_s: 14.3}, {first_utc: 'B', train_period_s: 8.0}]};\n"
                  "console.log(JSON.stringify(rowOrigins(o, trains).map((g) => [g.html, g.rows, g.kind])));\n")
        got = json.loads(_node_run(script))
        assert got == [["storm Rachel", [1, 2], "Hurricane"],
                       ["storm Lobe", [3], "Hurricane"],
                       ["reading A", [0], "reading"]]

    def test_the_line_sits_under_its_row_or_its_bracket(self):
        """A line goes under the block holding its last row -- the row, or
        the bracket of the swell it is in -- and every row of that block
        opens it: a tap on one row of a bracket picks the whole swell (owner's
        call, 2026-11-28). Folded on every load; a row that picks nothing and
        has an origin opens its own line. Marks and the dotted period only on
        the rows an origin is matched to."""

        script = ("let UNITS = 'imperial'; const ROSE_TRAIN = {}; const ORIGIN_LINES = new Set();\n"
                  # Ids are the page's (handoff item 41): drawn here on LIVE's.
                  "const CHAIN = 'now'; const pid = (id) => `${CHAIN}-${id}`;\n"
                  "const height = (m) => m + ' m'; const trainForms = (t) => ['W'];\n"
                  "const roseTrainOK = () => false; const originMark = (g) => '<i>' + g.kind + '</i>';\n"
                  + _lift("swellGroups") + _lift("trainList")
                  + "const trains = [{hs_m: 1, period_s: 11.8, group: 0}, {hs_m: 0.9, period_s: 14.3, group: 0},"
                  " {hs_m: 0.5, period_s: 20.0}];\n"
                  "const origins = [{rows: [1], kind: 'reading', key: 'k1', html: '<p>sea</p>'},"
                  " {rows: [2], kind: 'reading', key: 'k2', html: '<p>far</p>'}];\n"
                  "const html = trainList(trains, {drawn: (i) => i < 2, origins, site: 'coronado_center'})"
                  ".replace(/\\s+/g, ' ');\n"
                  "ORIGIN_LINES.add('coronado_center|k2');\n"
                  "const kept = trainList(trains, {drawn: (i) => i < 2, origins, site: 'coronado_center'});\n"
                  "UNITS = 'both';\n"
                  "const both = trainList(trains, {drawn: () => false, origins: [], site: 'x'});\n"
                  "console.log(JSON.stringify([html, kept, both]));\n")
        html, kept, both = json.loads(_node_run(script))
        group_end = html.index("</div></div>", html.index('class="swell-group"'))
        first = html.index('<div class="train-origin" id="now-origin-coronado_center-0"')
        assert group_end < first < html.index('data-origin-row="2"')
        assert 'data-origin-rows="0.1" hidden><p>sea</p></div>' in html
        assert 'data-origin-rows="2" hidden><p>far</p></div>' in html
        assert html.count("has-origin") == 2 and html.count("<i>reading</i>") == 2
        assert '<span class="tp">14.3 s<span class="omark" aria-hidden="true"><i>reading</i></span></span>' in html
        assert '<span class="tp">11.8 s</span>' in html
        # The row that picks nothing opens its own line, and says so.
        assert ('data-origin-row="2" tabindex="0" role="button" aria-expanded="false"'
                ' aria-label="Show where this train came from" aria-controls="now-origin-coronado_center-1"') in html
        assert 'aria-label="Show this swell\'s trains on the drawing and where it came from"' in html
        # Kept open across a redraw, by site and origin.
        assert 'data-origin-line="coronado_center|k2" data-origin-rows="2"><p>far</p>' in kept
        assert '<div class="trains both">' in both

    def test_a_tap_on_the_row_does_both(self):
        """Owner's call, 2026-11-28: a tap picks the row's arrows (or its
        period on the rose) as before and opens its line; a second tap undoes
        both, and a pick moved elsewhere shuts it."""

        wire = SOURCE[SOURCE.index("function wireDrawings"):]
        wire = wire[:wire.index("\n}\n")]
        assert "if (got) { togglePick(got.svg, got.key); originTap(got.row); }" in wire
        assert "togglePick(got.svg, got.key);\n    originTap(got.row);" in wire
        assert "if (row) { toggleRoseTrain(row); originTap(row); return; }" in SOURCE
        assert "toggleRoseTrain(row);\n    originTap(row);" in SOURCE
        assert "wireOriginRows(strip);" in SOURCE and 'e.target.closest("[data-origin-row]")' in SOURCE
        toggle = SOURCE[SOURCE.index("function togglePick"):]
        assert 'syncOriginLines(svg.closest(".pane"));' in toggle[:toggle.index("\n}\n")]
        tap = _lift("originTap")
        assert 'if (mine) setOriginLine(line, row.getAttribute("aria-pressed") === "true");' in tap
        assert "if (!picks) { if (mine) setOriginLine(line, line.hidden); continue; }" in tap
        assert "slideFolds([line], open);" in _lift("setOriginLine")

    def test_lines_are_shut_on_load_and_kept_across_a_redraw(self):
        """The tray's rule: never remembered past the page, never stored."""

        assert "const ORIGIN_LINES = new Set();" in SOURCE
        assert "remember(" not in _lift("setOriginLine") and "recall(" not in _lift("trainList")

    def test_a_row_with_one_is_marked_left_of_its_dotted_period(self):
        """Owner's calls, 2026-11-28: a dotted underline on the period and
        the kind's mark left of it, out of the flow so nothing on the row
        moves, its ink centred on the row as the digits are (measured at 4x:
        both on 10.5 of a 21 px row), the storm symbol and the ring drawn on
        one 20-unit grid at one stroke so they read the same size."""

        assert (".train.has-origin .tp{text-decoration:underline dotted;text-decoration-thickness:1px;\n"
                "                      text-underline-offset:3px;position:relative}") in SOURCE
        assert (".train .tp > .omark{position:absolute;right:calc(100% + 4px);top:calc(50% - 6.5px);"
                in SOURCE)
        assert ".train .omark svg{display:block;width:13px;height:13px;fill:none;stroke:currentColor;" in SOURCE
        assert '<svg class="ring" viewBox="0 0 20 20"><circle cx="10" cy="10" r="6.75"/></svg>' in SOURCE
        assert 'viewBox="0 0 20 20" role="img"' in _lift("stormSymbol")
        assert ".train .omark .storm-sym .eye{fill:none}" in SOURCE
        assert '.train .omark .storm-sym[data-kind="hurricane"] .eye{fill:currentColor}' in SOURCE
        assert "<span class=\"tp\">${t.period_s.toFixed(1)} s${mark}</span>" in SOURCE

    def test_in_both_units_the_height_column_takes_the_marks_lane(self):
        """Owner's call, 2026-11-28: in "Both" a height fills 87-96 px of its
        96 px column, so the column widens on every list there."""

        assert ".trains.both .train .ht{min-width:110px}" in SOURCE
        assert '`<div class="trains${UNITS === "both" ? " both" : ""}"${aged}>`' in SOURCE

    def test_only_what_is_arriving_now(self):
        """Owner's call, 2026-11-28: a last readable arrival has no train to
        sit under; the Origins chart keeps the history."""

        for gone in ("LAST_INTRO", "lastStormAt", "lastArrival", "namedHere", "no longer arriving",
                     "No readable swell", "o.lookback"):
            assert gone not in SOURCE, gone

    def test_distances_are_rounded_and_said_about(self):
        """Two buoys reading one storm differ by about a fifth: a distance
        to the kilometre would claim a precision nobody measured."""

        assert "Math.round(v / step) * step" in SOURCE
        assert "const farAway = (km, step = 500) =>" in SOURCE
        assert "`about ${about(km * MI_PER_KM, step)} mi" in SOURCE

    def test_a_running_arrival_says_so(self):
        assert "const hours = Math.max(1, Math.round(a.hours_read));" in SOURCE
        assert "+ ` ${heldAt(a, o)} Arriving for ${hours} h so far.`," in SOURCE

    def test_every_origin_is_one_paragraph(self):
        """Owner's call, 2026-11-28: one style, no head, no storm symbol (the
        row's mark is it), and no "The {T} s train" (the row says the
        period). Rendered per case by tests/test_originwording.py."""

        entry = _lift("originEntry")
        assert entry.count('<span class="turn">') == 1 and 'class="val"' not in entry
        assert "${what}. ${body}" in entry
        for kind in ("hurricaneEntry", "readingEntry"):
            body = _lift(kind)
            assert "originEntry({" in body and "srcLines" not in body
            assert "sentFrom({" in body and "trainAt(" not in body
            assert "stormSymbol" not in body and "stormHead" not in body
        assert "function stormHead" not in SOURCE and "const stormHead" not in SOURCE
        assert ".cond .origin > .turn{font-size:15px}" in SOURCE

    def test_the_storms_name_links_and_its_symbol_is_the_rows(self):
        """The name alone links to NHC's page (owner's call, 2026-10-14);
        the Origins chart's readout, which a finger scrubs, is never a link
        and carries no symbol; the symbol is drawn on the row (2026-11-28)."""

        assert "const stormName = (name, at, link = false) => `${stormKind(at)} `" in SOURCE
        assert ('(link ? `<a href="${stormPageUrl(name, at.fix_utc)}" rel="noopener">${name}</a>`'
                " : name);") in SOURCE
        assert "what: stormName(h.name, s, true)," in SOURCE
        assert "value(stormName(n.name, n.at))" in SOURCE
        chart = SOURCE[SOURCE.index("function originsSpec("):]
        chart = chart[:chart.index("no readable arrival this hour")]
        assert "stormSymbol" not in chart
        assert ": stormSymbol(g.kind));" in _lift("originMark")

    def test_no_provenance_follows_the_entries(self):
        """Owner's call, 2026-10-14: storm matching is explained on docs.html."""

        fold = SOURCE[SOURCE.index("function originFor"):SOURCE.index("// Which lines are open")]
        assert "originSources" not in SOURCE and "srcLines" not in fold
        assert "best track" not in _code(fold) and "Trains:" not in fold

    def test_a_split_bearing_and_a_missing_train_say_which(self):
        """Owner's calls, 2026-10-10: a train 46047 holds from several
        directions and a train 46047 does not have are both an unplaced
        storm, and since 2026-10-14 a sentence naming the buoy says which
        (BRIEFING §38). Rendered per case by tests/test_originwording.py."""

        assert 'what: isPlaced(a) ? sea(a.region) : "Unplaced storm",' in SOURCE
        assert "const isSplit = (a) => a.bearing_deg == null && (a.bearing_lobes || []).length > 0;" in SOURCE
        held = SOURCE[SOURCE.index("function heldAt"):].split("\n}\n")[0]
        assert "`${at} holds this train from ${bearingText(a.bearing_deg)}.`" in held
        assert "`${at} holds this train from ${andList(a.bearing_lobes.map(([d]) => bearingText(d)))}`" in held
        assert '+ ", so no place is given."' in held
        assert "`${by[0]} does not have`" in held and '" this train, so no place is given."' in held

    def test_buoys_are_named_as_ndbc_names_them(self):
        """"Tanner Bank (NDBC 46047)" and "Point Loma South (NDBC 46232)" --
        the name without its state (owner's request, 2026-10-13), NDBC's
        number (2026-11-06) -- and never typed: now.json carries them from
        the fetched metadata."""

        assert "`${bareName(o.names[id])} (${feed})`" in SOURCE
        assert "const feed = `NDBC ${id}`;" in SOURCE and "o.cdips" not in SOURCE
        fold = SOURCE[SOURCE.index("function originFor"):SOURCE.index("// Which lines are open")]
        assert "46047" not in _code(fold) and "46086" not in _code(fold) and "46232" not in _code(fold)

    def test_nothing_upstream_is_called_a_confirmation(self):
        """Measured, the upstream check never tested the distance."""

        for page in (TEXT, INFO_TEXT):
            assert "confirmed in transit" not in page.lower()
        assert "witness" not in SOURCE[SOURCE.index("function originFor"):
                                       SOURCE.index("// Which lines are open")]


def test_every_script_on_both_pages_parses(tmp_path):
    """String checks pass on a page whose script does not parse, and then
    the reader gets the tab row and nothing under it. Caught once, by eye
    (2026-10-02): a stray closing tag left by an edit to Origin."""

    node = shutil.which("node")
    if node is None:
        pytest.skip("node not installed")
    for name, page in (("forecast", SOURCE), ("docs", INFO)):
        for k, body in enumerate(re.findall(r"<script>(.*?)</script>", page, re.S)):
            path = tmp_path / f"{name}-{k}.js"
            path.write_text(body, encoding="utf-8")
            got = subprocess.run([node, "--check", str(path)], capture_output=True, text=True)
            assert got.returncode == 0, f"{name} script {k}: {got.stderr[:400]}"


def _code(js: str) -> str:
    """A script with its line comments removed."""

    return "\n".join(line.split("//")[0] for line in js.splitlines())


class TestHurricane:
    """A hurricane named on the card (BRIEFING §37c-d): with its match against
    the unshadowed buoys' measured energy, placed from NHC's track, and it
    takes the place of Origin's own reading of the same train."""

    def test_it_is_named_from_nhc_and_says_so(self):
        entry = SOURCE[SOURCE.index("function hurricaneEntry"):SOURCE.index("function readingEntry")]
        # Named for what it was when the fix that sent this train was made:
        # a hurricane, or since 2026-10-11 a tropical storm it weakened to.
        assert "what: stormName(h.name, s, true)," in entry
        assert ('const stormKind = (at) => (at && at.strength === "tropical storm" '
                '? "Tropical Storm" : "Hurricane");') in SOURCE
        assert '+ (hours.length ? ` Arriving for ${Math.max(...hours)} h so far.` : ""),' in entry
        # NHC's position, rounded to 100 where Origin's distances round to 500.
        assert "body: sentFrom({sent: s.fix_utc, fitted: false, km: s.distance_km, step: 100})" in entry
        # Its bearing, winds and pressure are the fix's that sent the train,
        # after the day it was sent (owner's rewrite, 2026-10-10), in a
        # sentence naming NHC (owner's calls, 2026-10-14).
        assert ("+ ` NHC had it at ${bearingText(s.bearing_deg)}, with winds of "
                "${speed(s.vmax_kt)}`") in entry
        assert '+ (s.mslp_mb ? ` and ${s.mslp_mb} mb pressure` : "") + " at that time."' in entry

    def test_nhcs_line_links_each_storm_to_its_page_by_name(self):
        """Owner's requests, 2026-10-10 and -12: the storm's name links to
        NHC's own page for it, with the track and cone map, not to the
        best-track file the card reads."""

        assert 'const NHC_ARCHIVE = "https://www.nhc.noaa.gov/archive/";' in SOURCE
        assert ("`${NHC_ARCHIVE}${new Date(iso).getUTCFullYear()}/${name.toUpperCase()}"
                "_graphics.php`") in SOURCE
        assert "atcf/btk" not in SOURCE

    def test_it_says_how_long_its_swell_has_arrived_never_the_match(self):
        """Owner's call, 2026-10-14: the counts came off the card (storm
        matching is on docs.html); the hours stay, the longest at any gate
        buoy, as "Arriving for N h so far."."""

        entry = SOURCE[SOURCE.index("function hurricaneEntry"):SOURCE.index("function readingEntry")]
        assert ("const hours = Object.values(h.match || {}).map((m) => m.hours)"
                ".filter((v) => v != null);") in entry
        for gone in ("m.beaten", "m.trials", "data-match", "h.word"):
            assert gone not in _code(entry), gone

    def test_entries_are_set_apart_by_a_dot_never_a_rule(self):
        """Owner's call, 2026-10-14: a full-width rule opens a section on
        this card, so entries inside Origin take a centred dot."""

        assert ".cond .origin + .origin{margin-top:10px;padding-top:12px;position:relative}" in SOURCE
        dot = SOURCE[SOURCE.index(".cond .origin + .origin::before{"):].split("}")[0]
        assert "border-radius:50%" in dot and "left:calc(50% - 2px)" in dot
        assert "border-top" not in dot

    def test_paragraphs_at_15px_and_the_dot_in_their_grey(self):
        """Owner's request, 2026-10-14: Origin's paragraphs at the size and
        grey of each buoy's sentence, and the dot between them the text's
        grey rather than the rule's."""

        assert ".cond .origin > .turn{font-size:15px}" in SOURCE
        assert ".cond .turn{font-size:13.5px;color:var(--soft)}" in SOURCE
        assert ".cond .buoy-note{font-size:15px}" in SOURCE
        dot = SOURCE[SOURCE.index(".cond .origin + .origin::before{"):].split("}")[0]
        assert "background:var(--soft)" in dot and "line-strong" not in dot

    def test_the_match_is_a_count_never_a_percentage(self):
        """Owner's call, 2026-10-10: "92%" restated the first count as a bare
        figure beside "match", where it read as a probability."""

        entry = SOURCE[SOURCE.index("function hurricaneEntry"):SOURCE.index("function readingEntry")]
        assert "%" not in _code(entry) and "h.best" not in entry

    def test_the_match_is_never_called_a_probability_or_a_confidence(self):
        entry = SOURCE[SOURCE.index("function hurricaneEntry"):SOURCE.index("function readingEntry")]
        for word in ("probab", "confiden", "likel", "chance"):
            assert word not in _code(entry).lower()

    def test_the_words_stay_off_the_card(self):
        """Owner's call, 2026-10-10: the counts alone. strong / partial /
        weak stay in forecast.stormtrack and on docs.html, which reads them
        against the control."""

        from forecast.stormtrack import MATCH_SHOW, MATCH_WORDS

        entry = SOURCE[SOURCE.index("function hurricaneEntry"):SOURCE.index("function readingEntry")]
        assert "MATCH_WORD" not in SOURCE
        for lo, word in MATCH_WORDS:
            if lo >= MATCH_SHOW:
                assert word not in _code(entry).lower()

    def test_it_replaces_origins_reading_of_the_same_train(self):
        assert "!isNamed(c)" in SOURCE
        # Its own train, or a row its band was cut into here (2026-10-11).
        assert "stormPeriods(h.at).includes(c.train_period_s)" in SOURCE
        assert "const stormPeriods = (at) => [at.train_period_s, ...(at.also_periods_s || [])];" in SOURCE

    def test_a_reading_from_elsewhere_is_not_the_storms(self):
        from forecast.originhistory import SAME_SOURCE_DEG

        assert f"const SAME_SOURCE_DEG = {SAME_SOURCE_DEG:g};" in SOURCE

    def test_it_comes_first(self):
        body = _lift("rowOrigins")
        assert body.index("for (const h of o.hurricanes)") < body.index("for (const a of o.current)")


class TestOriginsChart:
    """The Origins view (owner's request, 2026-10-03): named hurricanes and
    unnamed arrivals over time, from origins.json, on every LIVE swell tab."""

    def spec(self):
        return SOURCE[SOURCE.index("function originsSpec"):SOURCE.index("function buildSpec")]

    def test_it_is_a_view_on_every_live_swell_tab_the_buoys_included(self):
        assert '{id: "origins", label: "Origins", at: "all"}' in SOURCE
        assert '{id: "height", label: "Height", at: "all"}' in SOURCE
        assert '{id: "window", label: "Window", at: "breaks"}' in SOURCE
        assert 'if (mode === "origins") return originsSpec(id, steps);' in SOURCE

    def test_a_mark_is_on_a_tab_only_where_it_was_that_tabs_train(self):
        spec = self.spec()
        assert "(a.sites || []).includes(site)" in spec
        assert "n.sites && n.sites[site]" in spec

    def test_an_arrival_the_storm_named_is_drawn_as_the_storm(self):
        assert "!(a.named || {})[site]" in self.spec()

    def test_named_storms_are_placed_from_nhc_without_a_match_word(self):
        """Owner's call, 2026-10-10: the readout names storms as the Origin
        fold does, with no match word or percentage, and an arrival with no
        place is an "Unplaced storm"."""

        spec = self.spec()
        assert "logMi(n.at.distance_km)" in spec
        assert "n.word" not in spec and "n.best" not in spec and "%" not in _code(spec)
        assert "`Unplaced storm, ${farAway(a.distance_km)}, no bearing`" in spec

    def test_an_hour_reads_each_storm_once_from_the_moment_before_it(self):
        """An hour half-way between two named moments read both, so each storm
        twice (owner's report, 2026-10-03). The readout now takes, per storm,
        the newest moment at or before the hour, within one step."""

        spec = self.spec()
        assert "Math.abs(n.i - i)" not in spec
        assert "n.i <= i && (i - n.i) * per < step" in spec
        assert "latest.set(n.storm, n)" in spec

    def test_bearings_are_never_tested_against_the_windows(self):
        assert "lane: {points, arcs: []}" in self.spec()

    def test_the_distance_axis_is_log_miles(self):
        assert 'if (spec.scale === "distance")' in SOURCE
        assert "Math.log10(km * MI_PER_KM)" in SOURCE


def test_every_origin_names_its_day_and_distance_in_one_order():
    """Owner's rewrite, 2026-10-10: "sent about Sep 28 from about 700 mi
    (1,100 km) away" -- the day it was SENT, "about" when fitted off the
    swell; since 2026-11-28 its own sentence, "Sent …", the row saying the
    period. Every direction is a sentence of its own since 2026-10-14: a
    reading's naming its buoy (`heldAt`), a named storm's naming NHC."""

    at = SOURCE[SOURCE.index("const sentFrom"):SOURCE.index("function heldAt")]
    assert ("`Sent ${fitted ? \"about \" : \"\"}${onDay(sent)} from ${farAway(km, step)} away.`;"
            in at)
    for gone in ("split", "bearing", "winds"):
        assert gone not in _code(at)
    reading = SOURCE[SOURCE.index("function readingEntry"):].split("\n}\n")[0]
    assert "bearing:" not in reading


class TestThePhaseBox:
    """The Tide card's Phase box (owner's design and calls, 2026-12-21, from
    the mock "Nado Waves mock: Phase box on the Tide card"; tide_wind_sun.md
    "The Phase box"; BRIEFING §41): on both tabs under the curve's box, in
    the Pattern box's frame and type; its line the phase, by a mark of the
    swings. LIVE: "Predicted | Astronomical", its fold the rest of the day's
    paragraph. Forecast, where it replaced the phase fold the same day:
    "Astronomical" alone, its fold that and the next spring or neap and the
    one after, each heading folded into its first words, no dots between."""

    CSS = SOURCE[:SOURCE.index("</style>")]

    @staticmethod
    def _render(cases):
        """Each case's box for (block, day key, live)."""
        kern = SOURCE[SOURCE.index("const tabLetters = "):]
        kern = kern[:kern.index('}).join("");\n') + len('}).join("");\n')]
        # The reader's clock at noon on the cases' day at Coronado.
        js = ("Date.now = () => Date.parse('2026-12-20T20:00:00Z');\n" + _lift("FT_PER_M")
              + SOURCE[SOURCE.index("let UNITS = "):SOURCE.index("\n// Display-only shortenings")] + "\n"
              + SOURCE[SOURCE.index("const COAST_TZ = "):SOURCE.index("// THE PHASE BOX")]
              + _lift("TAB_KERN") + kern + _lift("headPills")
              + "const pid = (id) => `now-${id}`; const remember = () => {};\n"
              + SOURCE[SOURCE.index("const phaseWave = "):SOURCE.index("function setPhaseBoxOpen(")]
              + _lift("phaseBox")
              + "".join(f"console.log(JSON.stringify(phaseBox({{tide_phase: {json.dumps(b)}}}, {json.dumps(k)},"
                        f" {{live: {json.dumps(live)}}})));\n" for b, k, live in cases))
        return [json.loads(line) for line in _node_run(js).splitlines()]

    @staticmethod
    def _block(phase="building", today=None, day="2026-12-20", **later):
        today = {"declination": {"state": "away", "side": "north", "deg": 22.6},
                 "pair": {"event": "high", "heights_m": [2.281, 1.44]}} if today is None else today
        return {"station": "9410170", "diurnal_age_h": 14.4,
                "days": {day: {"day": day, "phase": phase, "today": today, **later}}}

    NEXT = {"kind": "spring", "utc": "2026-12-25T01:00:00Z", "declination": "far",
            "coincide": ["perigee", "maximum declination"],
            "evidence": [{"kind": "biggest", "day": "2026-12-24", "swing_m": 2.715, "from": "high"}]}
    AFTER = {"kind": "neap", "utc": "2027-01-01T03:00:00Z",
             "moon": {"name": "last quarter", "utc": "2026-12-30T19:02:20Z"},
             "distance": None, "declination": "growing", "compare": "smaller"}

    @staticmethod
    def _text(html):
        return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()

    def _parts(self, box):
        line = re.search(r'<span class="pat-class">(.*?)</span>', box).group(1)
        body = re.search(r'<div class="pat-body"[^>]*>(.*)</div></div>$', box)
        paras = re.findall(r"<div>(.*?)</div>", body.group(1)) if body else []
        return line, [self._text(p) for p in paras]

    def test_it_sits_under_the_curves_box_on_both_tabs(self):
        assert ("${tideDay(BRIEFING)}\n      ${phaseBox(NOW, coastDay(Date.now()), {live: true})}"
                in SOURCE)
        # Forecast: the picked hour's day, none under an earlier run's hour.
        assert ('${past ? "" : fcTideDay(step, tide)}\n'
                '      ${past ? "" : phaseBox(DATA, coastDay(Date.parse(step.valid_utc)))}') in SOURCE
        assert SOURCE.count("phaseBox(") == 3                    # the function and the two tabs' calls
        for gone in ("phaseFold", "PHASE_OPEN", "SHOW_LIVE_PHASE", "phase-fold", "phase-entry",
                     "PHASE_FOLD_TITLE", "tidePhaseText"):
            assert gone not in SOURCE, gone

    def test_it_reads_the_days_at_coronado(self):
        assert 'const COAST_TZ = "America/Los_Angeles";' in SOURCE

    def test_live_line_and_fold_are_the_days_paragraph(self):
        """LIVE: the line the phase without its full stop, the fold the
        Moon's sentence alone, word for word."""
        box, = self._render([(self._block(next=self.NEXT, after=self.AFTER), "2026-12-20", True)])
        line, paras = self._parts(box)
        assert line == "Building toward springs"
        assert paras == ["The Moon, as the tide feels it 14 h late, is heading north, so the day's two "
                         "tides are growing unequal: highs of 7.5 ft and 4.7 ft today."]

    def test_forecast_folds_the_later_paragraphs_headings_into_their_words(self):
        """Owner's request, 2026-12-21: "Spring tide around Dec 24,
        coinciding …", "In late December, neaps …"; the Moon's phase named
        as the day's paragraph names it, so "last quarter" is never read as
        the calendar's (owner's question, same day)."""
        box, = self._render([(self._block(next=self.NEXT, after=self.AFTER), "2026-12-20", False)])
        line, paras = self._parts(box)
        assert line == "Building toward springs"
        assert paras[0].startswith("The Moon, as the tide feels it 14 h late,")
        assert paras[1] == ("Spring tide around Dec 24, coinciding with perigee and maximum declination, "
                            "so the biggest swings, one tide of the day much bigger than the other. The "
                            "upcoming turns show it: Dec 24 has an 8.9 ft swing from high to low, the "
                            "largest the turns hold.")
        assert paras[2] == ("In late December, neaps at last quarter moon (Dec 30) and with declination "
                            "growing, so smaller extremes than today's.")
        # Another day says "that day" and "that week", and a bare next.
        other = dict(self.NEXT, kind="neap", declination="away", coincide=[], evidence=[])
        after = dict(self.AFTER, kind="spring", utc="2027-01-08T03:00:00Z",
                     moon={"name": "new moon", "utc": "2027-01-07T20:24:00Z"},
                     distance={"name": "apogee", "utc": "2027-01-07T10:00:00Z"})
        box, = self._render([(self._block(day="2026-12-23", next=other, after=after), "2026-12-23", False)])
        _, paras = self._parts(box)
        assert paras[0].endswith("and 4.7 ft on Dec 23.")
        assert paras[1] == "Neap tide around Dec 24, so small swings."
        assert paras[2] == ("In early January, springs at new moon (Jan 7), near apogee (Jan 7) and with "
                            "declination growing, so smaller extremes than Dec 23's.")

    def test_no_dots_no_headings_no_list_no_provenance(self):
        box = SOURCE[SOURCE.index("function phaseBox("):]
        box = box[:box.index("\n}\n")]
        assert "<li" not in box and "<ul" not in box and "srcLines" not in box and "srcs" not in box
        assert 'paras.map((p) => `<div>${p}</div>`).join("")' in box
        assert "::before" not in self.CSS[self.CSS.index(".pat-body{"):self.CSS.index(".pat-late{")]

    def test_its_pills_by_tab(self):
        """LIVE "Predicted | Astronomical" (owner's call: "Predicted | [the
        source]"); Forecast "Astronomical" alone, its 24 hr box saying no
        "Predicted" either (owner's pick, 2026-12-21)."""
        live, fc = self._render([(self._block(), "2026-12-20", True), (self._block(), "2026-12-20", False)])
        for box, want in ((live, "Predicted Astronomical"), (fc, "Astronomical")):
            head = box[:box.index('<div class="pat-head"')]
            assert '<div class="offbox patbox phasebox">' in head
            assert self._text(head) == f"Phase {want}"
            assert '<span class="pill">Astronomical</span>' in head
        assert "Predicted" not in fc

    def test_each_phase_has_its_mark_on_the_pattern_marks_middle(self):
        """Big, small, growing, shrinking: four marks, each drawn with its
        ink's middle at y = 8 as the Pattern box's are, inside its 16 px."""
        got = self._render([(self._block(phase=p), "2026-12-20", True)
                            for p in ("spring", "neap", "building", "easing")])
        paths = [re.search(r'<svg class="pat-sym"[^>]*><path d="M([^"]+)"/></svg>', box).group(1) for box in got]
        assert len(set(paths)) == 4
        spans = []
        for d in paths:
            nums = [float(n) for n in d.split()]
            xs, ys = nums[0::2], nums[1::2]
            assert min(xs) >= 1 and max(xs) <= 15 and min(ys) >= 1 and max(ys) <= 15
            assert abs((min(ys) + max(ys)) / 2 - 8) < 0.01
            spans.append(max(ys) - min(ys))
        spring, neap, building, easing = spans
        assert spring > neap and abs(building - easing) < 0.01
        assert [self._parts(b)[0] for b in got] == [
            "Spring tides", "Neap tides", "Building toward springs", "Easing toward neaps"]

    def test_no_fold_with_nothing_to_fold(self):
        live, fc = self._render([(self._block(today={}), "2026-12-20", True),
                                 (self._block(today={}), "2026-12-20", False)])
        for box in (live, fc):
            assert "calc-toggle" not in box and "pat-body" not in box and "data-phase-box-head" not in box
        # A later paragraph alone still folds.
        fc, = self._render([(self._block(today={}, next=self.NEXT), "2026-12-20", False)])
        assert self._parts(fc)[1][0].startswith("Spring tide around Dec 24")
        assert ".phasebox > .pat-head:not([data-phase-box-head]){cursor:auto}" in self.CSS
        assert ".phasebox:not(:has(> .pat-body)) > .pat-head{margin-bottom:-1.54px}" in self.CSS

    def test_nothing_for_a_day_the_payload_lacks(self):
        assert self._render([(self._block(phase="ebbing"), "2026-12-20", True)]) == [""]

    def test_it_wears_the_pattern_boxs_rules(self):
        box = SOURCE[SOURCE.index("function phaseBox("):]
        box = box[:box.index("\n}\n")]
        for cls in ('class="pat-head"', 'class="pat-sym"', 'class="pat-class"', 'class="pat-body"',
                    'class="calc-toggle"'):
            assert cls in box, cls
        # Pattern's own rules carry it; none of them are overridden.
        assert ".offbox.patbox{margin-top:5.5px;padding-bottom:9.41px}" in self.CSS
        assert not re.search(r"\.phasebox[^{]*\{[^}]*(padding|font)", self.CSS)
        # Only its paragraphs part further, 6 px past Pattern's sentences
        # (owner's request, 2026-12-21).
        assert ".pat-body > * + *{margin-top:1.75px}" in self.CSS
        assert ".phasebox > .pat-body > * + *{margin-top:7.75px}" in self.CSS
        assert [m.group(0) for m in re.finditer(r"\.phasebox[^{]*\{[^}]*margin-top[^}]*\}", self.CSS)] == [
            ".phasebox > .pat-body > * + *{margin-top:7.75px}"]

    def test_a_or_an_as_the_height_is_said(self):
        """Owner's request, 2026-12-21: "an 8.9 ft swing"."""
        js = _lift("article") + "".join(
            f"console.log(article({json.dumps(h)}));\n"
            for h in ("8.9 ft", "11.2 ft", "18.0 ft", "83.1 ft", "7.9 ft (2.41 m)", "1.85 m",
                      '<span class="sign">+</span>8.1 ft', "2.7 ft"))
        assert _node_run(js).split() == ["an", "an", "an", "an", "a", "a", "an", "a"]

    def test_one_open_state_for_both_tabs_kept_as_patterns(self):
        """Owner's calls: as the Pattern box's -- shut by default, kept
        through the visit -- and one for both tabs."""
        assert 'phaseBoxOpen: "nado-waves.phase-box-open"' in SOURCE
        assert 'PHASE_BOX_OPEN = recall(KEEP.phaseBoxOpen) === "open";' in SOURCE
        assert "let PHASE_BOX_OPEN = false;" in SOURCE
        assert 'if (e.target.closest("[data-phase-box-head]")) setPhaseBoxOpen(!PHASE_BOX_OPEN);' in SOURCE
        assert 'document.querySelectorAll("[data-phase-box-toggle]")' in _lift("setPhaseBoxOpen")


class TestTheSunSeason:
    """Owner's request, 2026-10-16 (forecast.sunset, BRIEFING §42): where
    each break sees the sun set -- behind Point Loma or in the sea, left of
    the point. The Sun card that carried it came off the Forecast tab on
    2026-11-30 (owner's request) and its text moved under the Briefing's
    strip, a row a break; on 2026-12-10 (owner's design, F of six mocked)
    one line took the rows' place. Since 2026-12-20 (owner's design) there
    is no strip: one sentence, whichever of sunrise and sunset is next by
    the reader's clock, the line's Point Loma clause closing a sunset's;
    tapped, what it stands on and, on a sunset, where each break's sun goes
    down and until when."""

    FNS = SOURCE[SOURCE.index("const BRIEF_SUN_WHEN = "):SOURCE.index("let SUN_SAID = ")]
    SUNS = SOURCE[SOURCE.index("function briefSuns("):]
    SUNS = SUNS[:SUNS.index("\n}\n") + 3]
    ICON = SOURCE[SOURCE.index("const BRIEF_SUN = "):]
    ICON = ICON[:ICON.index("};\n") + 3]
    CLOCK = CLOCK
    DAYS = SOURCE[SOURCE.index("const COAST_TZ = "):SOURCE.index("const listJoin = ")]
    nb = "\u00a0"

    @staticmethod
    def day(sea, north, center, south, ck="point_loma", sk="point_loma"):
        """A day of LIVE's `sun` block: the sea horizon at Center and each
        break's own sunset, all at 00:MM Z."""
        at = lambda m: f"2026-12-11T00:{m:02d}:00Z"
        return {"sunrise_utc": "2026-12-10T14:40:00Z", "sunset_utc": at(sea), "breaks": {
            "coronado_north": {"seen_utc": at(north), "kind": "point_loma"},
            "coronado_center": {"seen_utc": at(center), "kind": ck},
            "coronado_south": {"seen_utc": at(south), "kind": sk}}}

    SEASONS = {
        "coronado_north": {"runs": [{"kind": "point_loma", "from": "2026-12-10", "to": "2027-12-10"}],
                           "closest": {"day": "2026-12-19", "early_min": 1.0}},
        "coronado_center": {"runs": [
            {"kind": "sea", "from": "2026-12-10", "to": "2027-02-01"},
            {"kind": "point_loma", "from": "2027-02-02", "to": "2027-11-08"},
            {"kind": "sea", "from": "2027-11-09", "to": "2027-12-10"}]},
        "coronado_south": {"runs": [
            {"kind": "sea", "from": "2026-12-10", "to": "2027-02-25"},
            {"kind": "point_loma", "from": "2027-02-26", "to": "2027-10-14"},
            {"kind": "sea", "from": "2027-10-15", "to": "2027-12-10"}]}}

    # The briefing's day of 10 Dec at Coronado, its night edges forecast.daylight's.
    B = {"tide": {"start_utc": "2026-12-10T08:00:00Z", "end_utc": "2026-12-11T08:00:00Z",
                  "nights": [["2026-12-10T08:00:00Z", "2026-12-10T14:40:27Z"],
                             ["2026-12-11T00:43:28Z", "2026-12-11T08:00:00Z"]]}}

    def live(self):
        """LIVE's `sun` as a build on 10 Dec carries it: that day and the next."""
        nxt = self.day(44, 41, 44, 44, "sea", "sea")
        nxt["sunrise_utc"], nxt["sunset_utc"] = "2026-12-11T14:41:00Z", "2026-12-12T00:44:00Z"
        for b in nxt["breaks"].values():
            b["seen_utc"] = b["seen_utc"].replace("2026-12-11T", "2026-12-12T")
        return {"days": {"2026-12-10": self.day(43, 40, 43, 43, "sea", "sea"), "2026-12-11": nxt},
                "seasons": self.SEASONS}

    def run(self, script: str, sun: dict) -> list[str]:
        node = shutil.which("node")
        if node is None:
            pytest.skip("node is not available")
        prelude = ('const briefNum = (s) => `<b class="brief-num">${s}</b>`;\n'
                   'const SHORT = {coronado_north: "North", coronado_center: "Center",'
                   ' coronado_south: "South"};\nconst BRIEF_ROWS = new Set();\nconst NOW = null;\n')
        env = {**os.environ, "TZ": "America/Los_Angeles", "LANG": "en_US.UTF-8", "LC_ALL": "en_US.UTF-8"}
        out = subprocess.run([node, "-e", prelude + self.CLOCK + self.DAYS + self.SUNS + self.ICON + self.FNS
                              + f"const SUN = {json.dumps(sun)};\nconst B = {json.dumps(self.B)};\n" + script],
                             capture_output=True, text=True, check=True, env=env)
        return out.stdout.strip().split("\n")

    def diff(self, day: dict) -> str:
        return self.run("console.log(JSON.stringify(briefSunDiff(SUN)));", day)[0]

    @staticmethod
    def plain(html: str) -> str:
        """The words as read: no tags, any no-break space a space."""
        import re
        return re.sub(r"<[^>]+>", "", html).replace("\u00a0", " ").replace("\u202f", " ")

    def test_only_the_breaks_behind_the_point_by_their_minutes(self):
        """Today's: North behind Point Loma 3 min before the sea horizon,
        Center and South in the sea, so North alone. The minutes bold with
        their unit, as the sentence's countdown is (2026-12-20)."""
        n = lambda m: f'<b class=\\"brief-num\\">{m}{self.nb}min</b>'
        north = f'"setting behind Point Loma, {n(3)} earlier at North"'
        assert self.diff(self.day(43, 40, 43, 43, "sea", "sea")) == north
        # A break that sets in the sea is left out (owner's call): its own sea
        # horizon is seconds from Center's, and four days a year the clocks
        # differ by a minute (2 Feb, 21 Feb, 17 Oct, 5 Dec of 2027).
        assert self.diff(self.day(43, 40, 43, 42, "sea", "sea")) == north
        # Nothing behind the point, nothing to say.
        assert self.diff(self.day(43, 43, 43, 43, "sea", "sea")) == '""'

    def test_breaks_with_the_same_minutes_are_named_together(self):
        """Owner's words, 2026-12-11 (over 2026-12-10's "North 7, Center and
        South 6 min earlier"): "Setting behind Point Loma, 7 min earlier at
        North, 6 min earlier at Center and South", and three more, the
        first four below. Two groups a comma apart, three with "and". Since
        2026-12-20 it closes the sunset sentence, so it starts lower case."""
        said = lambda d: json.loads(self.diff(d)).replace('<b class="brief-num">', "").replace("</b>", "")
        nb, lead = self.nb, "setting behind Point Loma, "
        assert said(self.day(50, 43, 44, 44)) == f"{lead}7{nb}min earlier at North, 6{nb}min earlier at Center and South"
        assert said(self.day(50, 43, 43, 44)) == f"{lead}7{nb}min earlier at North and Center, 6{nb}min earlier at South"
        assert said(self.day(50, 45, 45, 45)) == f"{lead}5{nb}min earlier at North, Center, and South"
        assert said(self.day(50, 43, 44, 45)) == (f"{lead}7{nb}min earlier at North, 6{nb}min earlier at Center,"
                                                  f" and 5{nb}min earlier at South")
        assert said(self.day(50, 42, 44, 50, sk="sea")) == f"{lead}8{nb}min earlier at North, 6{nb}min earlier at Center"
        assert said(self.day(50, 43, 43, 50, sk="sea")) == f"{lead}7{nb}min earlier at North and Center"

    def next_at(self, iso: str, sun) -> dict | None:
        got = self.run(f'const u = briefSunNext(B, Date.parse("{iso}"), SUN);\n'
                       "console.log(JSON.stringify(u && {rise: u.rise, at: u.at, key: u.key || null}));", sun)[0]
        return json.loads(got)

    def test_the_next_of_the_two_by_the_readers_clock(self):
        """Owner's words, 2026-12-20: "Sunset sentence appears after the sun
        has risen, and sunrise after the sun has set." By the reader's clock,
        not the briefing's day, so after dark it is tomorrow's sunrise, which
        LIVE's block carries (the build's day and the next). LIVE's own
        times (forecast.sunset), each with its day; without them the
        briefing's night edges (forecast.daylight), which stop at its day's
        end. Nothing ahead, nothing said."""
        sun = self.live()
        assert self.next_at("2026-12-10T12:00:00Z", sun) == {"rise": True, "at": "2026-12-10T14:40:00Z",
                                                             "key": "2026-12-10"}
        assert self.next_at("2026-12-10T20:00:00Z", sun) == {"rise": False, "at": "2026-12-11T00:43:00Z",
                                                             "key": "2026-12-10"}
        # After sunset on the 10th (5 PM): the 11th's sunrise, past the briefing's day.
        assert self.next_at("2026-12-11T01:00:00Z", sun) == {"rise": True, "at": "2026-12-11T14:41:00Z",
                                                             "key": "2026-12-11"}
        assert self.next_at("2026-12-11T20:00:00Z", sun)["key"] == "2026-12-11"
        # Without LIVE's, the briefing's own, then nothing past its day.
        assert self.next_at("2026-12-10T20:00:00Z", None) == {"rise": False, "at": "2026-12-11T00:43:28Z",
                                                              "key": None}
        assert self.next_at("2026-12-11T01:00:00Z", None) is None
        # LIVE's days all passed (a build over a day old), and the briefing's: nothing.
        assert self.next_at("2026-12-13T01:00:00Z", sun) is None

    def said(self, iso: str, sun) -> str:
        return self.plain(json.loads(self.run(
            f'const t = Date.parse("{iso}"), u = briefSunNext(B, t, SUN);\n'
            "console.log(JSON.stringify(briefSunSaid(u, t)));", sun)[0]))

    def test_the_sentence(self):
        """Owner's words, 2026-12-20: "Sunrise is at 6:46 AM, in 8 h 23 min."
        and "Sunset is at 4:46 PM, in 11 h X min, setting behind Point Loma,
        1 min earlier at North." The countdown is the Tide card's next
        turn's (`turnCountdown`) without its "~": whole minutes, rounded up,
        so never "0 min"."""
        sun = self.live()
        assert self.said("2026-12-10T06:17:00Z", sun) == "Sunrise is at 6:40 AM, in 8 h 23 min."
        assert self.said("2026-12-10T21:31:00Z", sun) == ("Sunset is at 4:43 PM, in 3 h 12 min, setting behind"
                                                          " Point Loma, 3 min earlier at North.")
        assert self.said("2026-12-10T06:40:00Z", sun).endswith(", in 8 h.")
        assert self.said("2026-12-10T13:55:00Z", sun).endswith(", in 45 min.")
        assert self.said("2026-12-10T14:39:30Z", sun).endswith(", in 1 min.")
        assert self.said("2026-12-10T06:16:50Z", sun).endswith(", in 8 h 24 min.")
        # Without LIVE's day, no break to name: the sentence ends at the countdown.
        assert self.said("2026-12-10T21:31:00Z", None) == "Sunset is at 4:43 PM, in 3 h 13 min."
        # The clock keeps its AM / PM, and a number its unit, at a line's end.
        raw = json.loads(self.run('const t = Date.parse("2026-12-10T06:17:00Z");\n'
                                  "console.log(JSON.stringify(briefSunSaid(briefSunNext(B, t, SUN), t)));", sun)[0])
        assert " AM" not in raw and f"8{self.nb}h 23{self.nb}min" in raw

    def block(self, iso: str) -> str:
        return json.loads(self.run(f'console.log(JSON.stringify(briefSunBlock(B, Date.parse("{iso}"), SUN)));',
                                   self.live())[0])

    def test_one_line_its_icon_first_tapped_for_what_it_stands_on(self):
        """Owner's design, 2026-12-20: the strip and the line under it are
        one sentence, the sunrise or sunset icon at its start on the first
        line, as the Tide and wind-pattern boxes hang theirs, 16 px to match
        them (owner's call; 20 on the strip). One tap: what it stands on,
        and on a sunset where each break's sun goes down and until when."""
        rise, sets = self.block("2026-12-10T06:17:00Z"), self.block("2026-12-10T21:31:00Z")
        for html, kind in ((rise, "rise"), (sets, "set")):
            assert html.startswith('<button type="button" class="brief-sun" data-brief-row="sun" data-brief-sun="')
            assert html.index('<svg class="sun"') < html.index("<span data-brief-sun-said>") < html.index("</button>")
            assert html.count("data-brief-row=") == 1 and 'aria-expanded="false"' in html
            icon = json.loads(self.run(f"console.log(JSON.stringify(BRIEF_SUN.{kind}));", {})[0])
            assert icon in html
            when = html[html.index('<div class="brief-when" hidden>'):]
            assert when.startswith('<div class="brief-when" hidden><div>Computed · the sea horizon'
                                   " at Center</div>")
        assert "behind Point Loma all year." in sets and "in the sea until" in sets
        assert "Point Loma" not in rise
        # The icon's column and gap are the Tide and wind-pattern boxes',
        # its 3 px down theirs (`.brief-signal`): its ink's middle on the
        # first line's cap middle, 0.12 px under it painted at 320-430 px.
        grid = "display:grid;grid-template-columns:16px minmax(0,1fr);column-gap:8px;align-items:start"
        assert f".brief-sun{{{grid};" in SOURCE and f".off-swell{{{grid}}}" in SOURCE
        assert ".brief-sun svg.sun{display:block;width:16px;height:16px;margin-top:3px}" in SOURCE
        assert ".brief-signal{display:block;width:16px;height:16px;margin-top:3px;" in SOURCE
        # The tapped lines under the words, not the icon.
        assert ".brief-when{font-size:12px;color:var(--faint);padding-left:24px;margin-top:2px}" in SOURCE
        # The strip, its line and their pieces are gone; the rows a break too.
        for gone in ("brief-sunstrip", "briefSunStrip", "fitBriefSun", "drawBriefSun", "BRIEF_SUNSTRIP_H",
                     "brief-sundiff", 'data-brief-row="sunset"', "BRIEF_SUN_ICON", "briefSunTimes",
                     "briefSunDay", "svg.sun.gone", "Today's sun:",
                     "briefSeaLines", "brief-seas", "brief-sea-next", "sunSeason", "SUN_TABS",
                     "Never clears the point here", "left of the point, until"):
            assert gone not in SOURCE, gone

    def test_it_counts_down_on_the_second(self):
        """As the Tide card's next turn does: the minute's redraw keeps the
        page load's phase. The words change in place; when the next event
        changes, at sunrise or sunset, LIVE is drawn again."""
        tick = SOURCE[SOURCE.index("function tickSun() {"):]
        tick = tick[:tick.index("\n}\n")]
        assert 'if (!u || el.dataset.briefSun !== briefSunId(u)) { show("now"); return; }' in tick
        assert "span.innerHTML = said;" in tick
        assert "  setInterval(tickTurn, 1000);\n" in SOURCE and "  setInterval(tickSun, 1000);\n" in SOURCE

    def test_the_icon_clears_the_folds_clip(self):
        """Owner's report on an iPhone, 2026-12-11: first in the fold (no
        alert), the strip's icons' ink began above the fold's clip, its
        first line's ink (`--brief-ink`, 2026-10-31), and lost its top. The
        clip stands. The icon's highest ink is its arrow's round end at y 3
        of 24, less half the stroke; Chromium draws the icon on a whole CSS
        pixel, up to half a pixel off its layout. With half a pixel over the
        block it clears the clip by 1.37 px on paper, 1.25-1.5 painted at
        320-430 px; with none, 0.5 painted at 320."""
        import re
        ink = float(re.search(r"--brief-ink:([\d.]+)px", SOURCE).group(1))
        first = float(re.search(r"\.briefing \.fold-body > \.brief-sunblock:first-child\{padding-top:([\d.]+)px\}",
                                SOURCE).group(1))
        down = float(re.search(r"\.brief-sun svg\.sun\{[^}]*margin-top:([\d.]+)px", SOURCE).group(1))
        stroke = float(re.search(r"svg\.sun\{[^}]*stroke-width:([\d.]+)", SOURCE).group(1))
        assert re.search(r"M12 3v7", SOURCE) and min(map(float, re.findall(r"M\d+\.?\d* (\d+\.?\d*)",
                                                     SOURCE[SOURCE.index("const BRIEF_SUN = "):][:300]))) == 3
        icon_ink = 16 * (3 - stroke / 2) / 24
        assert first + down + icon_ink - ink >= 1.25, first + down + icon_ink - ink
        # After a block, its rule 20 over the icon's ink, the sun block's top
        # mark (the card spacing's 20, 2026-12-20; 15.29 over the strip's).
        pad = float(re.search(r"\.brief-block \+ \.brief-sunblock\{padding-top:([\d.]+)px\}", SOURCE).group(1))
        assert abs(pad + down + icon_ink - 20) < 0.01, pad + down + icon_ink

    def seasons(self, key: str) -> str:
        return self.run(f'console.log(briefSunSeasons(SUN, "{key}"));', {"seasons": self.SEASONS})[0]

    def test_tapped_where_each_breaks_sun_goes_down_and_until_when(self):
        """Owner's words, 2026-12-10: "North behind Point Loma until <date>.
        Center behind Point Loma until <date>. South in the sea until
        <date>.", the dates flipping when the season does, month first
        ("Feb 25", owner's call). North, which never clears the point,
        is behind it all year, without its closest day (owner's call)."""
        nb = self.nb
        assert self.seasons("2026-12-10") == (f"North behind Point Loma all year. Center in the sea until Feb{nb}1."
                                              f" South in the sea until Feb{nb}25.")
        assert f"Center in the sea until Feb{nb}1." in self.seasons("2027-02-01")
        assert f"Center behind Point Loma until Nov{nb}8." in self.seasons("2027-02-02")
        assert f"South behind Point Loma until Oct{nb}14." in self.seasons("2027-06-21")
        assert "closest" not in self.seasons("2026-12-10") and "25 Feb" not in self.seasons("2026-12-10")
        # The season the payload's year ends in has no date to give.
        assert self.seasons("2027-12-01").endswith("Center in the sea. South in the sea.")

    def test_the_card_is_gone(self):
        """Owner's request, 2026-11-30: no Sun card on either tab."""
        for gone in ("function sunCard(", "sunNow", "SHOW_LIVE_SUN", 'data-card="sun"',
                     "data-sun-for", "at-break"):
            assert gone not in SOURCE, gone


class TestTheBriefing:
    """The LIVE tab's Briefing (owner's request, 2026-10-16): a fold on the
    backdrop above the cards, LIVE only, and never the model."""

    BLOCK = SOURCE[SOURCE.index("// THE BRIEFING"):SOURCE.index("// End of the briefing.")]

    def test_it_sits_above_the_cards_outside_any_card(self):
        assert SOURCE.index('id="now-page"') < SOURCE.index('id="briefing"') < SOURCE.index('id="now-panel"')
        assert 'class="briefing"' in SOURCE and 'class="cond briefing' not in SOURCE

    def test_open_it_is_as_tall_as_the_screen_has_room_for_and_scrolls_inside(self):
        """Owner's choice, 2026-12-24 (at most half the screen from 2026-10-16
        until then): its own height where that fits; longer, it scrolls within
        itself, cut at the cards, which keep the tray and the first card's
        title row on the screen. Half is the least it may have, and the rule
        in a browser without svh."""
        rule = SOURCE[SOURCE.index(".briefing .fold-body{"):]
        rule = rule[:rule.index("}")]
        assert "max-height:calc(50dvh + var(--brief-reach))" in rule and "overflow-y:auto" in rule
        assert "height:" not in rule.replace("max-height:", "")
        assert ("@supports (height:1svh){\n"
                ".briefing .fold-body{max-height:max(calc(50dvh + var(--brief-reach)),\n"
                "  calc(100svh - var(--brief-from,158px) - var(--brief-lift) - var(--brief-peek)"
                " - env(safe-area-inset-bottom,0px)))}\n}") in SOURCE
        assert ":root{--brief-lift:8px;--brief-peek:48px}" in SOURCE
        # Later than the rule it takes over from, and the wide layouts, always
        # open, keep no limit at all.
        assert SOURCE.index(".briefing .fold-body{display:flex") < SOURCE.index("@supports (height:1svh){")
        assert ':root[data-layout="console"] .briefing .fold-body{max-height:none' in SOURCE
        # Where it starts is read from the page's own top: the page beside the
        # one in view is held off its place. Never mid-slide.
        room = self.BLOCK[self.BLOCK.index("function fitBriefRoom"):]
        room = room[:room.index("\n}\n")]
        assert '- $("now-page").getBoundingClientRect().top' in room
        assert "if (on && !briefSliding()) fitBriefRoom();" in self.BLOCK

    def test_a_tray_on_the_first_card_closes_it(self):
        """Owner's request and choices, 2026-12-24, from a mock: the tab, two
        even lines; dragged or flicked up, or tapped. A real button, named,
        with a target larger than what is drawn; hidden with the fold shut
        and on the wide layouts, whose fold is always open."""
        tag = SOURCE[SOURCE.index('<button type="button" class="brief-tray"'):]
        tag = tag[:tag.index("</button>")]
        assert 'aria-label="Close the Briefing" hidden>' in tag and 'aria-controls="brief-body"' in tag
        assert tag.count("<i></i>") == 2
        assert SOURCE.index('<section id="now-panel">') < SOURCE.index('id="brief-tray"') < SOURCE.index('id="now-conditions"')
        rule = SOURCE[SOURCE.index(".brief-tray{"):]
        rule = rule[:rule.index("}")]
        assert "width:150px;height:43px" in rule and "touch-action:none" in rule
        assert ".brief-tray-lines i{display:block;width:22px;height:2px" in SOURCE
        assert ':root:is([data-layout="stack"],[data-layout="console"]) .brief-tray{display:none}' in SOURCE
        assert "const trayShown = () => BRIEF_OPEN && !WIDE()" in self.BLOCK

    def test_the_drag_is_the_trays_alone(self):
        """Never the page's scroll nor the swipe between the tabs, and no
        click after it: closed at once, the tap's click landed on the line
        that had moved under the finger and opened it again."""
        swipe = SOURCE[SOURCE.index("const own = e.target.closest &&"):]
        assert ('"[data-overview], .chart-body .plot, .brief-tray, .tray-toggle")'
                in swipe[:swipe.index("PG.x0 =")])
        wire = self.BLOCK[self.BLOCK.index("function wireBriefTray"):]
        wire = wire[:wire.index("\n}\n")]
        assert 'for (const type of ["touchmove", "touchend"])' in wire and "{passive: false}" in wire
        assert "  wireBriefTray();\n" in SOURCE

    def test_a_swipe_down_between_the_line_and_the_cards_title_opens_it(self):
        """Owner's request, 2026-12-24: "anywhere between the bottom edge of
        the briefing line text to the top edge of the swell card title text
        line". A strip of its own there, 24 px up from the card's edge and
        17.5 into it; a mouse and the wide layouts have none, and it is out of
        the open fold's way."""
        assert SOURCE.index('<section id="now-panel">') < SOURCE.index('id="brief-pull"') < SOURCE.index('id="brief-tray"')
        rule = SOURCE[SOURCE.index("\n.brief-pull{"):]
        rule = rule[:rule.index("}")]
        assert "top:calc(-24px - var(--brief-off,0px));left:0;right:0;" in rule
        assert "height:calc(41.5px + var(--brief-off,0px))" in rule
        assert "\n#now-panel{position:relative}\n" in SOURCE
        assert ".brief-open > .brief-pull{pointer-events:none}" in SOURCE
        assert ':root:is([data-layout="stack"],[data-layout="console"]) .brief-pull{display:none}' in SOURCE
        assert "@media (hover:hover) and (pointer:fine){.brief-pull{display:none}}" in SOURCE
        assert "  wireBriefPull();\n" in SOURCE

    def test_the_swipe_down_leaves_every_other_touch_alone(self):
        """Up is the page's scroll, sideways the swipe between the tabs, and a
        tap is for what lies under the strip: the line's own reach, the
        card's pills. Settled on the first move, before the browser takes it."""
        wire = self.BLOCK[self.BLOCK.index("function wireBriefPull"):]
        wire = wire[:wire.index("\n}\n")]
        assert "if (!e.cancelable || down <= 0 || down < Math.abs(touch.clientX - P.x0)) { P = null; return; }" in wire
        assert wire.index("P = null; return; }") < wire.index("e.preventDefault()") < wire.index("holdBriefPull();")
        assert "touch-action" not in SOURCE[SOURCE.index("\n.brief-pull{"):][:300]
        assert 'strip.addEventListener("click"' in wire and "document.elementFromPoint(e.clientX, e.clientY)" in wire
        assert "if (!p.moved) return;" in wire and "|| pagerBusy()) return;" in wire

    def test_the_swipe_down_is_the_trays_drag_and_counts_only_once_let_go(self):
        """The fold opens under the cards, held where they stood, and runs on
        from the finger's speed as the tray's does; a pull that falls back
        keeps nothing and leaves the update unread."""
        fn = lambda name: self.BLOCK[self.BLOCK.index(f"function {name}"):].split("\n}\n")[0]
        hold = fn("holdBriefPull")
        assert "try { showBrief(true); } finally { BRIEF_LANDING = false; }" in hold
        assert "keepBrief" not in hold and "setBriefOpen" not in hold
        assert "placeBriefTray(d ? at : BRIEF_DRAG.run);" in hold
        assert "if (d.pull && !shut) { d.pull = false; keepBrief(true); }" in fn("runBriefTray")
        assert "if (BRIEF_DRAG && BRIEF_DRAG.pull) BRIEF_DRAG.shut = true;" in fn("endBriefTray")
        assert "!trayShuts(down, BRIEF_DRAG.run, v)" in fn("wireBriefPull")
        # Scrolled, the page stays where it is, open or fallen back.
        assert "const run = Math.max(0, top - shutTop + (stay ? scrollY : 0));" in fn("holdBriefTray")
        # No triangle flies over the cards that still cover its line.
        assert "const lines = BRIEF_LANDING ? [] : " in fn("swapBriefTri")

    def test_a_redraw_or_the_line_ends_a_drag_first(self):
        """The cards never stay off their place: a closing under way lands,
        anything else goes back, before the page is redrawn or the line's tap
        turns the fold."""
        live = SOURCE[SOURCE.index("function drawLive() {"):]
        assert live.index("endBriefTray();") < live.index("const brief = briefingFold(BRIEFING);") < live.index("syncBriefTray();")
        assert "    endBriefTray();\n    if (line) setBriefOpen(!BRIEF_OPEN);\n" in SOURCE

    def test_let_go_the_cards_run_on_to_their_end(self):
        """The spring, worked out beforehand so that the browser runs it: from
        where the finger left them to the end, no further, in about the
        fold's slide; and what counts as closing."""
        node = shutil.which("node")
        if node is None:
            pytest.skip("node is not available")
        code = self.BLOCK[self.BLOCK.index("const TRAY_SPRING"):self.BLOCK.index("function runBriefTray")]
        shuts = self.BLOCK[self.BLOCK.index("const trayShuts"):]
        code += "const TRAY_GIVE_PX = 14;" + shuts[:shuts.index("\n")]
        out = subprocess.run([node, "-e", code + """
          const ways = [[0, 545, 0], [60, 545, 0.9], [300, 545, 0.6], [540, 545, 5], [80, 0, 0], [80, 0, -3], [-14, 0, 0], [0, 0, 0]];
          console.log(JSON.stringify({ways: ways.map(([a, b, v]) => trayWay(a, b, v)), step: TRAY_STEP_MS,
            shuts: [trayShuts(60, 545, .9), trayShuts(9, 0, .3), trayShuts(200, 545, 0),
                    trayShuts(50, 545, 0), trayShuts(300, 545, -.5), trayShuts(4, 545, 2), trayShuts(0, 0, 0)]}));
        """], capture_output=True, text=True, check=True).stdout
        got = json.loads(out)
        assert got["shuts"] == [True, True, True, False, False, False, False]
        for (start, goal, _), way in zip(
                [(0, 545, 0), (60, 545, .9), (300, 545, .6), (540, 545, 5), (80, 0, 0), (80, 0, -3), (-14, 0, 0), (0, 0, 0)],
                got["ways"], strict=True):
            assert way[0] == start and way[-1] == goal
            assert max(way) <= max(start, goal) and min(way) >= -14
            assert (len(way) - 1) * got["step"] < 420
            if goal:
                assert way == sorted(way)

    def test_its_reach_is_the_gap_it_covers(self):
        """Owner's request, 2026-10-31: open, it reaches across the gap above
        the Swell card to show the next line fading, and takes that gap back,
        so the cards sit where they did: the reach is the .wrap's own gap."""
        wrap = SOURCE[SOURCE.index(".wrap{max-width:560px;"):]
        wrap = wrap[:wrap.index("}")]
        assert "gap:18px" in wrap
        assert ".briefing{--brief-reach:18px;" in SOURCE
        rule = SOURCE[SOURCE.index(".briefing .fold-body{"):]
        rule = rule[:rule.index("}")]
        assert "padding-bottom:var(--brief-reach);margin-bottom:calc(-1 * var(--brief-reach));" in rule
        assert ".briefing .fold-body.more-below{--brief-fade:44px}" in SOURCE

    def test_a_detail_tapped_open_below_the_fold_scrolls_into_view(self):
        """Owner's request, 2026-10-31: the last row's detail opened out of
        sight, so the fold scrolls to it, clear of the fade, at most to its end."""
        assert "if (open) briefReveal(row.nextElementSibling);" in SOURCE
        reveal = self.BLOCK[self.BLOCK.index("function briefReveal"):]
        reveal = reveal[:reveal.index("\n}\n")]
        assert "Math.min(end, body.scrollTop + below)" in reveal and "WIDE()" in reveal
        assert "const BRIEF_FADE_PX = 44;" in self.BLOCK
        assert ".briefing .fold-body.more-below{--brief-fade:44px}" in SOURCE

    def test_it_slides_open_and_shut_with_the_owners_settings(self):
        """Owner's settings, 2026-10-31, from the mock: 240 ms, a quick start
        and a soft stop, the contents fading as it grows; never under reduced
        motion or on a wide screen. Their rise (a third of the fold's height)
        came off 2026-11-01, the owner's call with the other folds' slide."""
        assert 'const BRIEF_SLIDE = {ms: 240, ease: "cubic-bezier(.05,.7,.1,1)", rise: 0};' in self.BLOCK
        slide = self.BLOCK[self.BLOCK.index("function slideBrief"):]
        slide = slide[:slide.index("\n}\n")]
        assert "prefers-reduced-motion: reduce" in slide and "WIDE()" in slide

    def test_nothing_is_drawn_nearer_its_line_than_its_first_lines_ink(self):
        """Owner's reports, 2026-10-31: sliding, and then scrolled, its
        contents came right up under the line. Its own top edge sits where
        its first line's ink does at rest, and everything passes under it."""
        assert ".briefing{--brief-reach:18px;--brief-top:12px;--brief-ink:3.5px}" in SOURCE
        rule = SOURCE[SOURCE.index(".briefing .fold-body{"):]
        rule = rule[:rule.index("}")]
        assert "padding-top:var(--brief-top);" in rule
        assert "clip-path:inset(calc(var(--brief-top) + var(--brief-ink)) 0 0 0);" in rule

    def test_its_order_is_alerts_water_quality_then_a_line_each(self):
        """Owner's design, 2027-01-01: NWS's alerts, the water quality's map,
        a rule, then the sun, the water and the weather, a line each with no
        rule between."""
        fold = self.BLOCK[self.BLOCK.index("function briefingFold"):]
        fold = fold[:fold.index("\n}\n")]
        order = [fold.index(s) for s in ("brief-alerts", "wqBlock(B, parts.water_quality)", "brief-sunblock",
                                         "parts.conditions.map(")]
        assert order == sorted(order)
        assert "brief-tides" not in fold and fold.count('"brief-block brief-said ') == 2
        rows = self.BLOCK[self.BLOCK.index("function briefConditions(B) {"):]
        rows = rows[:rows.index("\n}\n")]
        assert rows.index('{key: "water"') < rows.index('{key: "weather"')
        assert (".brief-block.brief-said + .brief-block.brief-said{border-top:0;padding-top:0;margin-top:8px}") in SOURCE

    def test_at_either_end_its_scroll_carries_on_to_the_page(self):
        """Owner's requests, 2026-10-23 and -24: pull-to-refresh from its top,
        and on down the page from its bottom: nothing holds its scroll in."""
        rule = SOURCE[SOURCE.index(".briefing .fold-body{"):]
        rule = rule[:rule.index("}")]
        assert "overscroll-behavior-y:auto" in rule and "contain" not in rule
        assert ".fold-body.at-top" not in SOURCE
        assert ('if (e.target.id === "brief-body") { BRIEF_SCROLL = e.target.scrollTop; briefEdges(false); }\n'
                '  }, {capture: true, passive: true});') in SOURCE

    def test_a_redraw_keeps_the_readers_place(self):
        """Owner's request, 2026-10-24: an automatic refresh no longer puts the
        open Briefing back at its top."""
        assert ('  $("briefing").innerHTML = brief;\n  fitBriefLine();\n') in SOURCE
        assert "if (briefBody && BRIEF_SCROLL > 0) briefBody.scrollTop = BRIEF_SCROLL;" in SOURCE

    def test_it_is_live_only(self):
        # Drawn by the LIVE page alone, into the LIVE page.
        live = SOURCE[SOURCE.index("function drawLive() {"):]
        assert "const brief = briefingFold(BRIEFING);" in live[:live.index("\n}\n")]
        fc = SOURCE[SOURCE.index("function drawForecast() {"):]
        assert "briefing" not in fc[:fc.index("\n}\n")]
        assert SOURCE.index('id="now-page"') < SOURCE.index('id="briefing"') < SOURCE.index('id="fc-page"')

    def test_it_never_reads_the_model(self):
        code = "\n".join(line for line in self.BLOCK.splitlines() if not line.strip().startswith("//"))
        for word in ("DATA", "GFS", "forecast.json", "ensemble"):
            assert word not in code, word

    def test_its_closed_line_names_no_condition(self):
        """Owner's request, 2026-10-22: "Briefing" and when it last updated,
        the day too when not today's, and no condition; since 2026-11-01
        (owner's copy) what the update changed, as many as fit and then +N."""
        head = self.BLOCK[self.BLOCK.index("function briefingFold"):]
        head = head[head.index("data-brief-head>"):]
        head = head[:head.index("</div>")]
        assert "<span data-brief-line>${briefLine(B, Date.now(), null, dot)}</span>" in head
        line = self.BLOCK[self.BLOCK.index("function briefLine"):]
        line = line[:line.index("\n}\n")]
        # The time apart at the right end, against the caret, the dot after
        # it, and no comma before it (owner's request and settings, 2026-11-02).
        assert '`<span class="brief-name">Briefing\\u00a0</span><span class="count brief-what">${drawDashes(what)}</span>`' in line
        assert '`<span class="count brief-at">${day}${clock(B.updated_utc)}${dot}</span>`' in line
        assert ".briefing, .seek{--caret-gap:6px;--when-gap:12px}" in SOURCE
        assert ".chart-head[data-brief-head]{gap:var(--caret-gap)}" in SOURCE
        assert ".chart-head [data-brief-line] .brief-at{flex:none;margin-left:auto;padding-left:var(--when-gap)}" in SOURCE
        # Too many to fit, it breaks off on an ellipsis closed up to its comma
        # (owner's call, 2026-11-02, replacing "+N").
        assert 'const BRIEF_BREAK = ",\\u2026";' in self.BLOCK
        assert '`${on.join(", ")}${BRIEF_BREAK}`' in line and '!words.length ? "updated"' in line
        assert '!fit ? words.join(", ")' in line
        # A change broken across the line and the fold ends the line on a
        # bare ellipsis (owner's request, 2026-11-02).
        assert '`${[...on, fit.split.head].join(", ")}\\u2026`' in line
        assert "+${" not in line
        said = self.BLOCK[self.BLOCK.index("function briefChanges"):]
        said = said[:said.index("\n}\n")]
        for text in (head, line, said):
            assert "height(" not in text and "speed(" not in text and "briefTemp(" not in text
        assert "const items = (B.said || []).filter((c) => parts(c));" in said
        # One phrase per thing that changed (owner's request, 2026-11-02):
        # grouped by what each change is about, then each thing's pairs said
        # as one -- a train by the pair's tag, else its new point and period.
        assert "`train ${c.train ?? `${c.to_point || c.point} ${c.to_period_s ?? c.period_s}`}`" in said
        assert '["swell.shifted", "swell.status", (a, b) => `${said(a)} ${b.to}`]' in said
        assert '["offshore.changed.band", "offshore.changed.trend", (a, b) => `${said(a)} ${b.to}`]' in said
        assert '["alert.ended", "alert.new", (a, b) => briefHandover(a.event, b.event)]' in said
        # Then alike changes share their words, joined by "&" (owner's choice).
        assert 'w.names.join(BRIEF_AND)' in said and 'const BRIEF_AND = " & ";' in self.BLOCK
        # Every kind the line says is one the build ranks, and no other.
        from forecast.briefing import SHOWN
        assert sorted(re.findall(r'case "([a-z.]+)":', said)) == sorted(SHOWN)

    def test_the_rest_carries_on_under_the_line_only_while_open(self):
        """Owner's design, 2026-11-02: what did not fit is the open fold's
        first line, "…tide height, today's tides", level with the changes,
        outside the scrolling body (whose top edge clips), coming and going
        on the fold's slide; tapped, it shuts the fold as the line does."""
        head = self.BLOCK[self.BLOCK.index("function briefingFold"):]
        assert ('<div class="brief-cont" data-brief-cont hidden><span class="count"></span></div>\n'
                '    <div class="fold-body" id="brief-body"') in head
        cont = self.BLOCK[self.BLOCK.index("function fillBriefCont"):]
        cont = cont[:cont.index("\n}\n")]
        assert 'rest.length ? drawDashes(svgText(`\\u2026${rest.join(", ")}`)) : ""' in cont
        assert "count.getBoundingClientRect().left - head.getBoundingClientRect().left" in cont
        assert "const want = rest.length > 0 && (WIDE() || BRIEF_OPEN);" in cont
        assert "slideBriefCont(open);" in self.BLOCK[self.BLOCK.index("function setBriefOpen"):]
        assert 'e.target.closest("[data-brief-head], [data-brief-cont]")' in SOURCE
        assert ".brief-cont{padding:1.125px 0;font-size:14.5px;font-weight:600;" in SOURCE

    def test_the_closed_line_takes_taps_from_around_it_without_moving_anything(self):
        """Owner's request, 2026-11-02: an empty layer, only while closed,
        8 px up and 14 px down into the 18 px gaps and out to the cards."""
        assert ".briefing:has(> #brief-body[hidden]) > [data-brief-head]{position:relative}" in SOURCE
        assert ('.briefing:has(> #brief-body[hidden]) > [data-brief-head]::after{content:"";position:absolute;'
                'inset:-8px -13px -14px}') in SOURCE

    def test_its_line_says_as_many_changes_as_fit_on_one_line(self):
        fit = self.BLOCK[self.BLOCK.index("function fitBriefLine"):]
        fit = fit[:fit.index("\n}\n")]
        # Measured on the laid-out line, through the one pure briefFit the
        # wording docs run too (owner's request, 2026-11-02).
        assert "return what.scrollWidth <= what.clientWidth;" in fit and "fillBriefCont();" in fit
        assert "BRIEF_FIT = briefFit(briefChanges(BRIEFING), fits);" in fit
        pick = self.BLOCK[self.BLOCK.index("function briefFit"):]
        pick = pick[:pick.index("\n}\n")]
        # In order while they fit; one that does not is passed over for
        # later ones that do; with none on the line, the first is broken at
        # its last space that fits, never after a joining word.
        assert "words.forEach((_, i) => { if (fits({on: [...on, i]})) on.push(i); });" in pick
        assert "if (strict && BRIEF_NO_END.test(head)) continue;" in pick
        assert "for (const strict of [true, false]) {" in pick
        assert "const BRIEF_NO_END = /(?:^|\\s)(?:now|at|new|&)$/;" in self.BLOCK
        assert ".chart-head [data-brief-line]{flex:1 1 auto;min-width:0;white-space:nowrap;overflow:hidden;" in SOURCE
        assert ".chart-head [data-brief-line] .brief-what{flex:0 1 auto;min-width:0;overflow:hidden}" in SOURCE
        assert '  $("briefing").innerHTML = brief;\n  fitBriefLine();' in SOURCE
        assert 'document.fonts.addEventListener("loadingdone", () => fitBriefLine());' in SOURCE

    def test_the_dot_is_the_pills_and_shows_only_on_an_unopened_update(self):
        """The provenance pills' green `.status`, while this device has not
        opened the fold since the update; opening it is reading it."""
        assert "const briefDot = '<i class=\"status\"" in self.BLOCK
        assert 'const dot = (BRIEF_OPEN && !wide) || !briefUnseen(B) ? "" : briefDot;' in self.BLOCK
        assert "const briefUnseen = (B) => Boolean(B && B.key) && stored(BRIEF_SEEN) !== B.key;" in self.BLOCK
        opened = self.BLOCK[self.BLOCK.index("function setBriefOpen"):]
        opened = opened[:opened.index("\n}\n")]
        assert "  keepBrief(open);" in opened
        kept = self.BLOCK[self.BLOCK.index("function keepBrief"):]
        assert "if (open) briefSeen();" in kept[:kept.index("\n}\n")]
        assert "store(BRIEF_SEEN, BRIEFING.key);" in self.BLOCK
        assert 'if (brief && BRIEF_OPEN && !WIDE() && VIEW === "now") briefSeen();' in SOURCE

    def test_its_blocks_are_apart_by_the_cards_fold_rule(self):
        """Owner's call, 2026-10-23: the rule the cards draw between their
        fold-outs, no longer Origin's centred dot."""
        rule = SOURCE[SOURCE.index(".brief-block + .brief-block{"):]
        rule = rule[:rule.index("}")]
        assert "border-top:1px solid var(--line)" in rule
        assert ".brief-block + .brief-block::before" not in SOURCE

    def test_its_numbers_are_ink_and_heavier_and_their_metric_grey(self):
        """Owner's request, 2026-10-23: every number that says something
        darker and heavier than the words round it; the brackets stay grey."""
        assert ".brief-num{color:var(--ink);font-weight:600}" in SOURCE
        assert ".brief-block{" in SOURCE and "color:var(--soft)" in SOURCE[
            SOURCE.index(".brief-block{"):SOURCE.index("}", SOURCE.index(".brief-block{"))]
        # A unit pair leads with `briefNum` through `dual`, which keeps the
        # bracket grey; on Imperial or Metric the one value shown is the ink.
        for made in ("dual(`${rangeDrawn(lo, hi, plus)}\\u00a0ft`,", "briefNum(`${tn.period_s.toFixed(1)}\\u00a0s`)",
                     "briefNum(`${Math.round(w.humidity_pct)}%`)",
                     '<tspan class="ft">${svgSigned(ft)}</tspan>${m ? ` <tspan class="m">${svgSigned(m)}</tspan>` : ""}',
                     "dual(`${inches.toFixed(2)} in`, `${(inches * MM_PER_IN).toFixed(1)} mm`, briefNum)",
                     "const briefWhen = (iso, B) => briefNum("):
            assert made in self.BLOCK, made
        assert '`${lead(imp)} <span class="unit">(${met})</span>`' in UNITS_JS

    def test_a_tapped_line_shows_when_and_by_what(self):
        line = self.BLOCK[self.BLOCK.index("function briefCondLine"):]
        line = line[:line.index("\n}\n")]
        assert 'class="brief-sun" data-brief-row=' in line and 'class="brief-when"' in line
        assert 'const row = e.target.closest("[data-brief-row]");' in SOURCE
        assert "row.nextElementSibling.hidden = !open;" in SOURCE
        assert "const HPA_PER_INHG = 33.8639;" in SOURCE and SOURCE.count("HPA_PER_INHG = ") == 1
        for gone in ("briefCondRow", "briefRowWhen", "briefBars", "briefArrow", "BRIEF_AGAINST", "brief-row{",
                     "brief-key", "brief-val", "brief-dir", "brief-bars", "brief-when-sun"):
            assert gone not in SOURCE, gone

    def water(self, script: str, units: str = "imperial") -> str:
        """The page's own water line, run on made-up conditions."""
        node = shutil.which("node")
        if node is None:
            pytest.skip("node is not available")
        from forecast import briefingwording as bw
        page = bw.code(SOURCE).replace('let UNITS = "both";', f'let UNITS = "{units}";')
        env = {**os.environ, "TZ": "America/Los_Angeles", "LANG": "en_US.UTF-8", "LC_ALL": "en_US.UTF-8"}
        out = subprocess.run([node, "-"], input=page + f"\nconst Q = {json.dumps(bw.QUIET)};\n" + script,
                             capture_output=True, text=True, check=True, env=env)
        return out.stdout.strip()

    def test_the_water_is_a_sentence_with_its_own_mark_like_the_sunrise_line(self):
        """Owner's request, 2026-12-27: its icon and its reading in a sentence,
        as the sunrise line's, with no sparkline and no arrow; tapped, when it
        was read and by what."""
        html = self.water("console.log(briefCondLine(briefConditions(Q)[0]));")
        assert html.startswith('<button type="button" class="brief-sun" data-brief-row="water" aria-expanded="false">'
                               '<svg class="sun" viewBox="0 0 24 24" aria-hidden="true">')
        assert "brief-spark" not in html
        # The reading and its change in ink; how far out the buoy is, not
        # (owner's call, same day).
        assert re.findall(r'<b class="brief-num">(.*?)</b>', html) == ["67\u00a0°F", "2\u00a0°F"]
        assert "at Point Loma South, 18\u00a0mi offshore, down " in html
        assert ('<div class="brief-when" hidden>6:56\u00a0AM · NDBC 46232 · trend from 24 h averages'
                ' · Shark Lab hubs last reported Oct 15, 4:58\u00a0PM</div>') in html

    def test_the_weather_is_a_line_under_the_symbol_it_calls_for(self):
        """Owner's design, 2027-01-01, in place of a row each for the air,
        humidity, pressure and rain. Its numbers and their units in ink; the
        rest, the pressure's own number with it, in the tapped line."""
        html = self.water("console.log(briefCondLine(briefConditions(Q)[1]));")
        assert html.startswith('<button type="button" class="brief-sun" data-brief-row="weather" aria-expanded="false">'
                               '<svg class="sun" viewBox="0 0 24 24" role="img" aria-label="Cloudy"><g ')
        assert re.findall(r'<b class="brief-num">(.*?)</b>', html) == [
            "61\u00a0°F", "88%", "2\u00a0°F", "30.05\u00a0inHg", "30.02"]
        assert ('<div class="brief-when" hidden>6:52\u00a0AM · overcast · METAR KNZY, North Island · '
                '<b class="brief-num">30.05\u00a0inHg</b>, <b class="brief-num">30.02</b> a day ago · '
                "yesterday's at 6:52\u00a0AM · rain from its own totals</div>") in html

    def test_the_weathers_symbols_are_the_ones_the_build_picks(self):
        """`briefing.weather_symbol`'s ten, each with its drawing and its
        name; none of them where the report gives no sky."""
        from forecast import briefing as bf
        picks = set(re.findall(r'return "(\w+)"', inspect.getsource(bf.weather_symbol)))
        picks |= {f"{sky}_{sun}" for sky in ("partly", "clear") for sun in ("day", "night")}
        got = json.loads(self.water("""const W = Q.conditions.weather;
        console.log(JSON.stringify({marks: Object.keys(WX_MARKS), names: Object.keys(WX_NAMES), skies: Object.keys(WX_SKY),
          none: briefWeatherLine({...Q, conditions: {weather: {...W, symbol: null, sky: null}}}),
          old: briefWeatherLine({...Q, conditions: {weather: {station: "KNZY", air_c: 16.1, observed_utc: W.observed_utc}}}),
          storm: briefWeatherLine({...Q, conditions: {weather: {...W, thunder: true, fog: true,
            rain: {...W.rain, unread_h: 2}}}}).when}));"""))
        assert set(got["marks"]) == set(got["names"]) == picks and len(picks) == 10
        assert got["skies"] == list(bf.SKY_COVER)
        assert got["none"]["mark"] == "" and got["none"]["name"] == "" and "AM · METAR" in got["none"]["when"]
        assert got["old"] is None                     # a build of before the line: none, never half of one
        assert " · thunder, fog, overcast · " in got["storm"]
        assert got["storm"].endswith("rain from its own totals, 2 h not reported")

    def test_the_water_says_how_far_out_the_buoy_is(self):
        """46232 from Center, measured, never typed on trust."""
        from forecast import geometry
        from forecast.swell import great_circle_km
        rows = csv.DictReader((APP.parent.parent / "data" / "station_metadata.csv").open(encoding="utf-8"))
        buoy = next((float(r["latitude"]), float(r["longitude"])) for r in rows if r["id"] == "46232")
        spots, _ = geometry.load()
        center = next(s.position for s in spots if s.id == "coronado_center")
        assert f"const BRIEF_BUOY_KM = {round(great_circle_km(buoy, center))};" in self.BLOCK
        assert "18\u00a0mi offshore" in self.water("console.log(briefWaterLine(Q).said);")
        assert "29\u00a0km offshore" in self.water("console.log(briefWaterLine(Q).said);", "metric")

    def test_the_waters_trend_is_said_in_words(self):
        says = json.loads(self.water("""const t = (x) => briefWaterTrend(x && {days: 7, since_utc: "2026-12-04T02:00:00Z", ...x})
          .replace(/<[^>]+>/g, "").replace(/\\u00a0/g, " ");
        console.log(JSON.stringify([t({change_c: -0.93, before_c: -0.13}), t({change_c: -0.93, before_c: -1}),
          t({change_c: 0.5, before_c: -1.1}), t({change_c: 0.1, before_c: -1.1}), t({change_c: 0.1, before_c: 0.1}),
          t({change_c: -1.1, days: 9}), t({change_c: 0.2, days: 4}), t(null)]));"""))
        assert says == ["down 2 °F in the past week after holding steady the week before", "down 2 °F in the past week",
                        "up 1 °F in the past week after cooling 2 °F the week before",
                        "about the same as a week ago after cooling 2 °F the week before", "about the same as a week ago",
                        "down 2 °F since Dec 3", "about the same as on Dec 3", ""]

    def test_the_water_is_a_coronado_hubs_with_the_buoy_only_as_fallback(self):
        """Owner's calls, 2026-10-29 (BRIEFING §47): a hub's receiver first,
        named as the shark buoy at its break, with nothing of the other;
        "yesterday" in the tapped text alone, never in the sentence."""
        got = json.loads(self.water("""const B = {...Q, conditions: {trends: {}, water: {source: "sharklab",
          break: "coronado_south", c: 20.6, observed_utc: "2026-10-21T23:58:00Z"}}};
        console.log(JSON.stringify(briefWaterLine(B)));"""))
        assert got["said"] == 'The water is <b class="brief-num">69\u00a0°F</b> at South\'s shark buoy.'
        assert got["when"] == "yesterday, 4:58\u00a0PM · Shark Lab hub, South"

    def test_after_a_shark_buoys_water_comes_the_offshore_buoys(self):
        """Owner's request, 2026-12-28: Point Loma South's own reading after
        it when there is one, a second reading and never a blend."""
        got = json.loads(self.water("""const B = {...Q, conditions: {trends: {}, water: {source: "sharklab",
          break: "coronado_south", c: 20.6, observed_utc: "2026-10-21T23:58:00Z"}, water_buoy: Q.conditions.water}};
        console.log(JSON.stringify(briefWaterLine(B)));"""))
        assert got["said"] == ('The water is <b class="brief-num">69\u00a0°F</b> at South\'s shark buoy. '
                               'It is <b class="brief-num">67\u00a0°F</b> at Point Loma South, 18\u00a0mi offshore.')
        assert got["when"] == "yesterday, 4:58\u00a0PM · Shark Lab hub, South · NDBC 46232, 6:56\u00a0AM"

    def test_with_no_current_water_the_line_says_so(self):
        """And with nothing at all of it, no line."""
        got = json.loads(self.water("""const at = (c) => briefWaterLine({...Q, conditions: c});
        console.log(JSON.stringify([at({water: null, water_hubs: [], water_last: {station: "46232",
          observed_utc: "2026-10-22T06:26:00Z"}}), at({water: null}), at({water: null, water_hubs: [], water_last: null})]));"""))
        assert got == [{"said": "There is no current water temperature.",
                        "when": "NDBC 46232 last read Oct 21, 11:26\u00a0PM"}, None, None]
        from forecast import briefing as bf
        assert f"const BRIEF_WATER_LOOKBACK_D = {bf.WATER_LAST_LOOKBACK_D};" in self.BLOCK

    def test_the_arrow_is_an_ink_arrowhead_or_a_dash(self):
        """The Tide card's rate, since the conditions' rows went."""
        arrows = self.BLOCK[self.BLOCK.index("const BRIEF_ARROW = "):]
        arrows = arrows[:arrows.index("};")]
        assert "up:" in arrows and "down:" in arrows and "steady: '<rect" in arrows

    def test_a_sparkline_never_draws_across_a_missing_hour(self):
        spark = self.BLOCK[self.BLOCK.index("function briefSpark"):]
        spark = spark[:spark.index("\n}\n")]
        assert ("{gapH = 1.5, w = 64, h = 18, cls = \"\",\n"
                "                                      start = null, dot = null} = {}") in spark      # an hour, unless a row says
        assert "if (i && p[0] - points[i - 1][0] > gapH * 3600) runs.push([]);" in spark

    def test_the_water_quality_is_a_map_with_the_picked_stations_line(self):
        """Owner's design, 2026-12-24, in place of a row a station: the words
        and the picking are run in tests/test_brief_map.py; this is where it
        stands and what it falls back to."""
        for gone in ("briefWaterRow", "brief-wq ", "wq-status", "wq-sample"):
            assert gone not in SOURCE, gone
        block = self.BLOCK[self.BLOCK.index("function wqBlock(B, rows)"):]
        block = block[:block.index("\n}\n")]
        # No picture, or a station with no position: every line, listed.
        assert "if (WQ_SEABED === false || !sites.every((b) => b.at)) {" in block
        assert 'class="brief-sun wq-line listed"' in block
        # Its line is shut until a station is tapped (owner's call, 2027-01-01).
        assert 'id="wq-line"${i < 0 ? " hidden" : ""}>' in block
        # Laid out as the fold opens, before its height is measured, and on
        # every redraw before the reader's place in the fold is put back.
        assert "if (open) { body.hidden = false; wqMount(); }" in SOURCE
        live = SOURCE[SOURCE.index("function drawLive() {"):]
        assert live.index("fitWaterMap();") < live.index("briefBody.scrollTop = BRIEF_SCROLL")
        # A tap goes by where the finger landed, not the browser's button.
        assert 'WQ_DOWN = {clientX: e.clientX, clientY: e.clientY};' in SOURCE
        assert "wqPick(wqTapped(e, map))" in SOURCE
        # Warning wears its sign's two colours, and no outline round the map.
        assert ".wq-is-warning{background:#64BBF1;box-shadow:inset 0 0 0 2px #F2832D}" in SOURCE
        rule = SOURCE[SOURCE.index("\n.wqm{") + 1:]
        assert "border:" not in rule[:rule.index("}")] and "box-shadow" not in rule[:rule.index("}")]

    def test_the_maps_seabed_is_one_of_the_pages_payloads(self):
        fetch = SOURCE[SOURCE.index("function refreshWaterMap() {"):]
        fetch = fetch[:fetch.index("\n}\n")]
        assert 'fetch(fresh(`${SEABED}briefing.json`), {cache: "no-store"})' in fetch
        assert "if (WQ_SEABED) return Promise.resolve(null);" in fetch          # once a visit
        assert SOURCE.count("refreshBriefing, refreshWaterMap, refreshAlerts]") == 2

    def test_the_tides_are_the_days_curve_whose_words_are_unchanged(self):
        """Owner's choices, 2026-10-23: the day's curve, strictly today, each
        turn's height by its dot and its time on the axis under it, the hours
        gone grey, a dashed now line, nights shaded; tapped, what it stands
        on. Its words are the ledger's, so the curve was no update. Since
        2026-10-24 the shading runs to just above the times, so every height
        sits on it, and now is the open dot on the curve alone (owner's
        requests). Since 2026-11-29 it is the LIVE Tide card's, under the
        reading and its next turn, and the sun's row that topped it stays in
        the Briefing as a strip of its own (owner's request)."""
        chart = self.BLOCK[self.BLOCK.index("function briefTideChart("):self.BLOCK.index("function briefTideBlock(")]
        assert "const xn = X(now), today = now >= t0 && now <= t1;" in chart
        # Now is the open dot alone: no line, no word (owner's calls, 2026-10-24).
        assert 'class="now"' not in chart and "NOW" not in chart and 'class="now-dot"' in chart
        # The ring under it (2026-10-25): 2.6 s to 3x, 2 s of rest, counted
        # from the page's timeline so a redraw never restarts it (a CSS
        # animation did, even with a clock-set delay), none under reduced motion.
        assert '<circle class="now-ring"' in chart
        assert "const BRIEF_RING_GROW_MS = 2600, BRIEF_RING_REST_MS = 2000;" in SOURCE
        assert 'transform: "scale(3)", opacity: 0' in SOURCE and "a.startTime = 0;" in SOURCE
        assert "ringNow(el);" in SOURCE and ".brief-tide .now-ring{display:none}" in SOURCE
        assert "@keyframes brief-now-ring" not in SOURCE
        assert 'y="${shadeTop}"' in chart and 'height="${shadeBot - shadeTop}"' in chart
        assert "briefSuns" not in chart and '<svg class="sun' not in chart
        assert "briefRow(timeLs, W," in chart and '<text class="time${gone ? " gone" : ""}"' in chart
        assert '<path class="gone" d="${line}"/><path class="ahead" d="${line}" clip-path=' in chart
        assert "(T.nights || []).map(" in chart
        assert "y=\"${(high ? y - 9 * k : y + 17 * k).toFixed(1)}\"" in chart
        assert '<text class="time${gone ? " gone" : ""}"' in chart
        # The turns' times packed as the sun's are, never each centred alone
        # (2026-11-01: close turns printed over each other), each led to its
        # turn (`test_the_tide_curves_labels_are_measured_and_led_to_their_turns`).
        assert "const timeLs = rows.map((r) => ({r, x: X(Date.parse(r.at) / 1000)," in chart
        assert 'x="${cx.toFixed(1)}" y="${timeBase}"' in chart
        assert "p[0] - curve[i - 1][0] > 3600" in chart                  # a missing stamp is a gap
        assert "briefTideBlock(parts.tides" not in self.BLOCK
        # A picture, not a button, since 2026-12-03 (owner's request): no
        # tapped line; what it stands on is its box's pills.
        assert ('`<div class="brief-tide" data-brief-tide${src ? `="${src}"` : ""}`\n'
                '    + ` role="img" aria-label="${title}, predicted: ${said}"></div>`') in self.BLOCK
        assert '{src = "", title = "Today\'s tide"} = {}' in self.BLOCK   # LIVE's defaults
        assert "brief-when-tide" not in SOURCE and "rows[0].when" not in SOURCE
        assert ".brief-tide .night{fill:var(--paper)}" in SOURCE     # the box's colour (2026-12-04)
        assert "replate();\n  fitBriefTide();" in SOURCE
        assert "const briefTideText = (r) => `${r.label} ${r.value} at ${briefNum(clock(r.at))}`;" in self.BLOCK
        assert "tides: p.tides.map((r) => text(briefTideText(r)))" in \
            (APP.parent.parent / "forecast" / "briefingwording.py").read_text(encoding="utf-8")

    def test_the_tide_is_the_tide_cards_and_the_sun_a_strip_of_its_own(self):
        """Owner's request and picks, 2026-11-29: the day's curve moves from
        the Briefing to the LIVE Tide card, under its reading and above the
        place line and the Charts fold; the sunrise and sunset stay in the
        Briefing where the tide was, as a strip (of one row, two rows and a
        strip mocked); the curve's nights stay shaded. The record and its words are unchanged.
        Since 2026-12-03 (owner's design, B of two mocked) the curve is in a
        box of the Offshore box's design, "Today", "Predicted | Harmonic
        +1.6 ft", in place of its tapped line and the turn line above it."""
        live = SOURCE[SOURCE.index('rows.push(`<div class="cond" data-card="tide" data-back>'):]
        live = live[:live.index("</div>`);")]
        assert live.index("${tideDay(BRIEFING)}") < live.index("srcLines(") and "chart" not in live.lower()
        assert SOURCE.count("${tideDay(BRIEFING)}") == 1          # LIVE's card only
        box = SOURCE[SOURCE.index("function tideBox(title, pills, block, line = \"\") {"):]
        box = box[:box.index("\n}\n")]
        assert ('`<div class="offbox tide-box"><div class="chead"><div class="offbox-title">${tabLetters(title)}</div>`\n'
                '    + `${pills}</div>${line}<div class="tide-day">${block}</div></div>`') in box
        # The curve to the box's side edges, its labels 5 px in (2026-12-04);
        # the box's sides 12 since 2026-12-20.
        assert ".tide-box > .tide-day{margin:4px -12px 0}" in SOURCE
        # Its top 12 px painted under the title's ink, as the Offshore box's
        # first line (2026-12-04), Forecast's title alone a shorter row.
        assert ".tide-box > .chead:not(:has(.chead-pills)) + .tide-day{margin-top:5px}" in SOURCE
        # The day lighter than its box: the card's own colour under the nights.
        assert '<rect class="day" x="0" y="${shadeTop}" width="${W}" height="${shadeBot - shadeTop}"/>' in SOURCE
        assert "${day}${shade}" in SOURCE and ".brief-tide .day{fill:var(--card)}" in SOURCE
        assert "const BRIEF_TIDE_INSET = 5;" in SOURCE
        # Its gap under the reading the card's headline-to-box on both tabs
        # (20 px since 2026-12-20, 18.5 since 2026-12-18), so no LIVE-only
        # margin; 15 under the curve's labels (2026-12-22).
        assert ".offbox.tide-box{margin-top:9.75px;padding-bottom:10px}" in SOURCE
        assert ".tide-val + .tide-box" not in SOURCE
        # No tap is left to wire.
        assert '$("conditions").addEventListener("click"' not in SOURCE
        # The sun: one sentence since 2026-12-20 (a strip from 2026-11-29),
        # tapped for what it stands on.
        sun = self.BLOCK[self.BLOCK.index("function briefSunBlock(B, "):]
        sun = sun[:sun.index("\n}\n")]
        assert 'class="brief-sun" data-brief-row="sun" data-brief-sun=' in sun
        assert '<div class="brief-when"' in sun and "${BRIEF_SUN_WHEN}" in sun
        assert 'const BRIEF_SUN_WHEN = "Computed · the sea horizon at Center";' in self.BLOCK
        assert 'class="brief-row"' not in sun and "sun-at" not in sun  # the forms not picked
        assert "  const sun = briefSunBlock(B, nowMs);\n" in self.BLOCK
        assert '    sun && `<div class="brief-block brief-said brief-sunblock">${sun}</div>`,' in self.BLOCK
        # LIVE's and the reader's clock's, so not one of the briefing's parts,
        # which the record's wording runs without LIVE (`briefingwording`).
        assert "water_quality: briefWater(B)};" in self.BLOCK and "sun: brief" not in self.BLOCK
        # The band at Stack: alerts, then the sun, across; water | conditions.
        # At Stack one column since 2027-01-01 (TestTheCardSpacing).
        # No switch of the mock's is left.
        for gone in ("MOCK_STATE", "data-mock-", "mockRead", "MOCK."):
            assert gone not in SOURCE, gone

    def test_the_forecast_tide_card_draws_the_same_curve_around_the_picked_hour(self):
        """Owner's request and calls, 2026-11-30: LIVE's curve on the Forecast
        Tide card, 24 h of the run's own hourly tide with the picked hour a
        quarter of the way in, where the charts keep the present (6 h before,
        18 h after); LIVE's open dot on it without the ring and no line, the
        curve grey before it and ink after; none under an earlier run's
        hour. LIVE's drawing is unchanged (compared byte for byte in Chromium
        at 320, 390 and 1366 px when this was built)."""
        chart = self.BLOCK[self.BLOCK.index("function briefTideChart("):self.BLOCK.index("function briefTideBlock(")]
        assert "function briefTideChart(B, rows, W, nowMs = Date.now(), ring = true) {" in chart
        assert '(ring ? `<circle class="now-ring"' in chart
        # One chart: Forecast's goes through the same drawing, its data handed
        # in from outside the Briefing's code, which never reads the model.
        assert "briefTideChart(c.B, c.rows, width, c.at, c.ring)" in self.BLOCK
        assert "function fcTideDay(" not in self.BLOCK
        fc = SOURCE[SOURCE.index("function fcTideDay(step, tide) {"):]
        fc = fc[:fc.index("\n}\n")]
        assert "const FC_TIDE_BEFORE_H = 6, FC_TIDE_AFTER_H = 18;" in SOURCE
        assert "const t0 = at - FC_TIDE_BEFORE_H * HOUR_MS, t1 = at + FC_TIDE_AFTER_H * HOUR_MS;" in fc
        assert "DATA.hourly" in fc and "if (v != null && ms >= t0 && ms <= t1)" in fc   # a gap stays a gap
        assert 'TIDE_CURVES.set("fc", {B, rows, at, ring: false});' in fc
        assert '{src: "fc", title: `The tide around ${clock(step.valid_utc)}`}' in fc and "briefTideBlock(rows, B," in fc
        # On the Forecast card under its reading (no turn line since
        # 2026-12-03), never under a past hour.
        card = SOURCE[SOURCE.index('rows.push(`<div class="cond" data-card="tide">\n      <div class="chead"><span class="lbl">Tide</span>${tide.height_m != null\n        // "Harmonic'):]
        card = card[:card.index("</div>`);")]
        assert (card.index('<span class="val">') < card.index('${past ? "" : fcTideDay(step, tide)}')
                < card.index('${past ? "" : phaseBox(DATA, coastDay(Date.parse(step.valid_utc)))}'))
        assert "nowline" not in fc and "cross" not in fc

    def test_the_tide_curves_labels_are_measured_and_led_to_their_turns(self):
        """Owner's picks, 2026-11-29: the heights at 15 px and the times at
        14 px, the drawing taller to keep them, each label's width measured in
        the page's font (the 6.6 px a character it replaced ran wide and put
        the times off a 320 px phone's card), and under every turn one line:
        up into the drawing under its dot, along the shading's foot to the
        middle of its time, and down to it. Measured on 75 days of the
        archive at 260-501 px: no time off the card, no two leaders meeting,
        no leader under a height."""
        chart = self.BLOCK[self.BLOCK.index("function briefTideChart("):self.BLOCK.index("function briefTideBlock(")]
        assert ".brief-tide .level{font-size:15px}" in SOURCE
        assert ".brief-tide .time{font-size:14px;font-weight:400;fill:var(--ink)}" in SOURCE
        assert ".brief-tide .level .ft{font-weight:400;fill:var(--ink)}" in SOURCE    # both regular (2026-12-04)
        assert "const BRIEF_LEVEL_PX = 15, BRIEF_TIME_PX = 14, BRIEF_LEVEL_K = BRIEF_LEVEL_PX / 12;" in SOURCE
        assert "const BRIEF_TIME_CAP = 10, BRIEF_TIME_GAP = 7;" in SOURCE and "const BRIEF_TICK = 4;" in SOURCE
        # The drawing's height in JS is the button's in CSS, so nothing jumps
        # when it is drawn: two rooms for the heights, the curve's band, the
        # lowest low's leader and the times' row.
        assert "const BRIEF_TIDE_ROOM = 22 * BRIEF_LEVEL_K, BRIEF_TIDE_BAND = 68;" in SOURCE
        assert "const BRIEF_TIDE_FOOT = BRIEF_TIME_GAP + BRIEF_TIME_CAP + 5;" in SOURCE
        assert "Math.round(BRIEF_TIDE_ROOM + BRIEF_TIDE_BAND + BRIEF_TIDE_ROOM + BRIEF_TICK + BRIEF_TIDE_FOOT)" in SOURCE
        h = round(2 * 22 * 15 / 12 + 68 + 4 + (7 + 10 + 5))
        assert h == 149 and f".brief-tide{{display:block;width:100%;height:{h}px;" in SOURCE
        assert "top = BRIEF_TIDE_ROOM, bot = BRIEF_TIDE_ROOM + BRIEF_TICK + BRIEF_TIDE_FOOT;" in chart
        # Widths measured, never estimated.
        assert "6.6" not in chart
        assert "w: briefTextW(r.time, BRIEF_TIME_PX, 400)" in chart
        assert "briefTextW(ft, BRIEF_LEVEL_PX, 400) + (m ? briefTextW(` ${m}`, BRIEF_LEVEL_PX, 400) : 0)" in chart
        assert "measureText(text).width" in SOURCE and "getComputedStyle(document.body).fontFamily" in SOURCE
        assert "document.fonts.ready.then(() => fitBriefTide())" in SOURCE
        # The leader, one path from under the dot to the middle of its time.
        assert ('<path class="tick${gone ? " gone" : ""}" d="M${x.toFixed(1)},${shadeBot - BRIEF_TICK}V${shadeBot}`\n'
                '      + `H${cx.toFixed(1)}v${BRIEF_TICK}"/>`') in chart
        assert "cx = timeX.get(r)" in chart

    def test_the_tide_times_are_10px_apart_from_a_390px_screen(self):
        """Owner's request and pick, 2026-12-04 (8, 12, 16 and 20 px mocked):
        the curve's times 10 px apart on a screen 390 px wide or more, on
        both tabs, by the screen and not the chart (a 700 px tablet and a
        1366 px desktop draw a 360 px phone's 298 px chart); 8 px under it,
        where a 320 px phone's four times fill its chart. Measured on the
        archive's 84 whole days: at 10 px no time leaves the chart's inset at
        any chart from 298 px up."""
        chart = self.BLOCK[self.BLOCK.index("function briefTideChart("):self.BLOCK.index("function briefTideBlock(")]
        assert "const timeGap = briefTimesGap();" in chart
        assert "briefRow(timeLs, W, Math.max(0, Math.min(BRIEF_TIME_INSET, timeRoom / 2)), timeGap)" in chart
        assert "const BRIEF_ROW_GAP = 8;" in SOURCE and "const BRIEF_TIMES_APART = 10;" in SOURCE
        assert 'matchMedia("(min-width: 390px)")' in SOURCE
        assert ("const briefTimesGap = () => (BRIEF_TIMES_WIDE && BRIEF_TIMES_WIDE.matches"
                " ? BRIEF_TIMES_APART : BRIEF_ROW_GAP);") in SOURCE
        assert "function briefRow(labels, W, inset = 0, gap = BRIEF_ROW_GAP) {" in SOURCE

    def test_the_tide_labels_are_regular_and_the_times_as_far_in_as_the_title_row(self):
        """Owner's picks, 2026-12-04, from a mock of all four: the heights and
        the times both in the regular weight, measured in it. The times 10 px
        inside the chart, painted 11 px from the box's border as the title
        row's ink (11-11.5); the heights keep 5. Where a 320 px phone's four
        times cannot keep 10 (38 of the archive's 84 days), the room left is
        shared by both sides, never under 5.1 px: the packer alone pushed
        them to 0.2 px from the left."""
        chart = self.BLOCK[self.BLOCK.index("function briefTideChart("):self.BLOCK.index("function briefTideBlock(")]
        assert "const BRIEF_TIDE_INSET = 5;" in SOURCE and "const BRIEF_TIME_INSET = 10;" in SOURCE
        assert "const I = BRIEF_TIDE_INSET, inside = (x, w) =>" in chart      # the heights keep 5
        assert ("const timeRoom = W - timeLs.reduce((a, l) => a + l.w, 0)"
                " - timeGap * Math.max(0, timeLs.length - 1);") in chart
        assert ", 600)" not in chart                                          # no bold measured

    def test_the_swell_is_a_headline_a_line_a_train_over_hung_offshore_lines(self):
        """Owner's choices, 2026-10-23: the range a headline with its 24 h
        sparkline beside it, each train a line under it with its own status
        and no trend mark, Tanner Bank's points hung in the ledger's small
        caps."""
        rows = self.BLOCK[self.BLOCK.index("function briefSwellRow(r)"):]
        rows = rows[:rows.index("\n}\n")]
        assert ('<div class="brief-head"><div class="brief-big">${r.range}</div>`\n'
                '      + (r.spark ? `<span class="brief-trend">${r.spark}') in rows
        assert '<div class="brief-sub">${r.html}${r.trend ? `<span class="brief-sep">·</span>${r.trend}` : ""}</div>' in rows
        assert '<div class="brief-hang">${briefSignal(r.from)}<span>${r.body}</span></div>' in rows
        assert "briefArrow(" not in rows and "briefArrow(" not in self.BLOCK[
            self.BLOCK.index("function briefSwell(B)"):self.BLOCK.index("function briefSwellRow(r)")]
        assert ".brief-big{font-size:27px;" in SOURCE
        assert "for (const tn of s.trains || [])" in self.BLOCK
        assert ': r.kind === "train" ? `${r.html}${r.trend ? `, ${r.trend}` : ""}.`' in self.BLOCK
        assert "p.swell.map((r) => text(briefSwellText(r)))" in \
            (APP.parent.parent / "forecast" / "briefingwording.py").read_text(encoding="utf-8")

    def test_tanner_banks_lines_are_plain_open_on_their_point_and_say_offshore(self):
        """Owner's calls, 2026-10-23 and -24: no ink in Tanner Bank's lines;
        each opens on its point, says "offshore" on its trend ("peaking
        offshore"), and hangs a grey signal mark turned the way the swell
        travels; no tag and no "Offshore:" line."""
        loop = self.BLOCK[self.BLOCK.index("for (const c of s.coming || [])"):]
        loop = loop[:loop.index("\n  return out;")]
        assert "briefNum(" not in loop and "briefWhen(" not in loop
        assert 'const head = `${BRIEF_SECTOR[c.sector] || c.sector} ${dashed(c.band_s[0], c.band_s[1])} s`;' in loop
        assert 'const off = `${c.trend ? `${c.trend} ` : ""}offshore`;' in loop
        assert loop.count("${off}") == 1 and "BRIEF_OFFSHORE" not in SOURCE
        assert "arriving since" not in SOURCE and "arrives_utc" not in loop
        assert "const from = (c.sector_deg[0] + c.sector_deg[1]) / 2;" in loop
        assert '<g transform="rotate(${(fromDeg + 180) % 360} 0 1.5)">' in self.BLOCK
        assert ".brief-signal circle{fill:var(--faint)}" in SOURCE
        assert '"Offshore:"' not in SOURCE
        level = self.BLOCK[self.BLOCK.index("const briefLevel"):]
        level = level[:level.index(";\n")]
        # Its feet lead in ink, `dual`'s bracket grey (UNITS_JS).
        assert level.endswith("briefNum)") and "dual(drawSigns(briefMinus(" in level

    def test_it_redraws_on_every_build_but_updates_only_on_its_key(self):
        """Owner's request, 2026-10-22: the conditions refresh each build; the
        line's time and the dot move only with an update (the build's key)."""
        refresh = SOURCE[SOURCE.index("function refreshBriefing() {"):]
        refresh = refresh[:refresh.index("\n}\n")]
        assert "got.built_utc === BRIEFING.built_utc && got.key === BRIEFING.key" in refresh

    def test_it_is_closed_until_opened_and_kept_across_a_refresh(self):
        assert "let BRIEF_OPEN = false;" in SOURCE
        assert 'BRIEF_OPEN = recall(KEEP.briefOpen) === "open";' in SOURCE


class TestTheFoldsSlide:
    """Owner's settings, 2026-11-01, from a mock built on the real page: the
    calculation, the swell's and the Wind and Tide cards' Charts, Origin, the
    tide's Phase, each buoy's headline and an alert's history open and
    shut as the Briefing does -- 240 ms, its quick start and soft stop -- with
    NO RISE, and without the Briefing's fade at its foot or its reach below."""

    HELPER = SOURCE[SOURCE.index("const FOLD_SLIDE"):SOURCE.index("// A tapped row's detail folded out")]

    def body(self, name):
        start = SOURCE.index(f"function {name}(")
        return SOURCE[start:SOURCE.index("\n}\n", start)]

    def test_the_owners_settings(self):
        assert 'const FOLD_SLIDE = {ms: 240, ease: "cubic-bezier(.05,.7,.1,1)"};' in SOURCE

    def test_contents_fade_in_place_and_nothing_rises(self):
        """No rise, so nothing passes the fold's line and no clip at its first
        line's ink is needed: the contents fade, the fold grows."""
        assert "translate" not in self.HELPER and "transform" not in self.HELPER
        assert "{opacity: 0}, {opacity: 1}" in self.HELPER

    def test_it_grows_from_its_bottom_edge_and_ends_on_the_closed_page(self):
        """The top padding is kept, and shut, a negative margin takes back the
        fold's gap in its parent, so the last frame is the closed page."""
        assert 'const shut = {height: top + "px", minHeight: "0px", paddingBottom: "0px",' in self.HELPER
        assert "marginBottom: -(gap + (parseFloat(cs.marginTop) || 0) + top)" in self.HELPER
        assert ".fold-moving{overflow:hidden;box-sizing:border-box}" in SOURCE

    def test_none_of_the_briefings_fade_or_reach(self):
        for word in ("mask", "brief-reach", "brief-fade", "briefEdges"):
            assert word not in self.HELPER
        assert ".fold-moving{" in SOURCE and "mask" not in SOURCE[SOURCE.index(".fold-moving{"):][:80]

    def test_on_every_layout_but_never_under_reduced_motion(self):
        """Owner's call, 2026-11-01: the stack and console slide too."""
        assert "WIDE()" not in self.HELPER
        assert "prefers-reduced-motion: reduce" in self.HELPER

    def test_the_wide_calculations_stay_lined_up(self):
        """`alignCols` sets a min-height on each wide calculation, which would
        hold a closing fold open, so min-height moves with the height; it
        lines the rows up before the folds are measured and once they land,
        and never reads a height mid-slide."""
        assert 'minHeight: "0px"' in self.HELPER and 'minHeight: h + "px"' in self.HELPER
        assert "slideFolds(folds, open, align, align);" in self.body("setCalcOpen")
        assert "if (run.after) run.after();" in self.HELPER
        assert ('if (document.querySelector(".conditions .break-cols .fold-moving")) return;'
                in self.body("alignCols"))

    def test_a_tap_mid_slide_turns_it_back(self):
        assert "run.anims.forEach((a) => a.reverse())" in self.HELPER

    def test_every_fold_goes_through_the_one_helper(self):
        for name in ("setCalcOpen", "setChartOpen", "setOriginLine",
                     "setPhaseBoxOpen", "setPatOpen", "setBuoyOpen", "toggleAlert"):
            body = self.body(name)
            assert "slideFolds(" in body, name
            assert ".hidden = !open" not in body, name

    def test_what_a_fold_draws_on_opening_is_drawn_before_it_is_measured(self):
        """A chart refitted to its width (tablet) and a rose shown, so the
        height the slide runs to is the drawn one."""
        assert "slideFolds(folds, open, refitCharts);" in self.body("setChartOpen")
        assert "setCardChartOpen" not in SOURCE          # one Charts card since 2026-11-30
        assert "slideFolds(folds, open, roseShown);" in self.body("setBuoyOpen")
        assert "if (open && before) before();" in self.HELPER


class TestTheLogFirstGate:
    """Owner's call, 2026-10-16: an observer reaches the log before any
    forecast. The setting, "Wave observer", sits on Docs' line at the
    right; the gate is the one place the page links to the log."""

    def test_the_setting_sits_by_the_docs_link(self):
        """Owner's design, 2026-10-28: one centred line, Docs | Observer |
        Units | the theme glyph at its right end."""
        links = SOURCE[SOURCE.index('<nav class="links"'):]
        links = links[:links.index("</nav>")]
        assert 'id="log-gate"' in links and "Observer</label>" in links
        # Hidden for now, its bar with it (owner's call, 2026-11-11).
        assert '<label class="logger" hidden' in links
        assert (links.index("docs.html") < links.index('id="log-gate"') < links.index('id="units"')
                < links.index('id="theme"'))
        rule = SOURCE[SOURCE.index(".links{"):]
        rule = rule[:rule.index("}")]
        # Over the Briefing line's width, no rule above (owner's calls, 2026-10-29).
        assert "justify-content:space-between" in rule and "flex-wrap:nowrap" in rule
        assert "padding:0 13px" in rule and "border-top" not in rule
        assert ".briefing{display:flex;flex-direction:column;gap:6px;padding:0 13px}" in SOURCE

    def test_the_log_is_linked_from_the_gate_alone(self):
        assert SOURCE.count("nado-waves-log/") == 1
        assert SOURCE.count("LOG_URL") == 2       # declared, and set on the gate's link
        assert '$("gate-log").href = LOG_URL;' in SOURCE

    def test_a_gated_page_shows_nothing_but_the_gate(self):
        body = SOURCE[SOURCE.index("function drawPage(only = null) {"):]
        body = body[:body.index("const forecasting")]
        # Both pages hidden whole, and everything but the gate is on one.
        # (With the pager, on every layout but the console, the page out of
        # view is shown beside the one in view; the gate still hides both.)
        assert "for (const chain of PAGE_CHAINS) $(`${chain}-page`).hidden = shut || (!paged() && chain !== viewChain());" in body
        assert "if (shut) { pagerSync(); return; }" in body
        assert 'document.querySelector("nav.tabs").hidden = shut;' in body
        pages = SOURCE[SOURCE.index('<div class="page" id="now-page"'):SOURCE.index('<nav class="links"')]
        for hidden in ('id="seek"', 'id="briefing"', 'id="now-stale"', 'id="fc-stale"', 'id="now-warnings"',
                       'id="fc-warnings"', 'id="now-panel"', 'id="fc-panel"', 'id="fc-alerts"'):
            assert hidden in pages
        assert 'id="gate"' not in pages

    def test_the_forecast_builds_notes_stay_off_live(self):
        # 2026-10-22: a GFS-Wave build's note sat over the LIVE cards.
        body = SOURCE[SOURCE.index("function note() {"):]
        body = body[:body.index("\n}\n")]
        assert '(chain === "fc" || NOTE.live)' in body
        assert 'NOTE = notes ? {text: notes.join("  ·  "), live: false} : null;' in SOURCE
        assert SOURCE.count('$("warnings").textContent') == 0

    def test_it_returns_at_coronados_midnight(self):
        assert 'stored(GATE.cleared) !== coastDay(Date.now())' in SOURCE

    def test_turning_it_on_after_reading_starts_tomorrow(self):
        assert "if (box.checked) store(GATE.cleared, coastDay(Date.now()));" in SOURCE


class TestAStaleReadingGreys:
    """A LIVE card's numbers turn --faint once the reading they come from is
    past the build's three-hour stale limit, each card on its own source, and
    return when a newer reading lands (owner's call, 2026-10-25)."""

    def _run(self, script):
        node = shutil.which("node")
        if node is None:
            pytest.skip("node is not available")
        start = SOURCE.index("const staleLimitH")
        body = SOURCE[start:SOURCE.index("\n}\n", start) + 3]
        start = SOURCE.index("const roseTime")
        body += SOURCE[start:SOURCE.index(";\n", start) + 2]
        start = SOURCE.index("const roseAged")
        body += SOURCE[start:SOURCE.index("\n};\n", start) + 4]
        return subprocess.run([node, "-e", "let NOW = {stale_hours: 3};\n" + body + script],
                              capture_output=True, text=True, check=True).stdout.strip()

    def test_it_greys_three_hours_after_the_reading_or_when_the_build_says_stale(self):
        got = self._run(
            "console.log(agedAttr('2026-10-25T12:00:00Z'));\n"
            "console.log(agedAttr(null, true));\n"
            "console.log(JSON.stringify(agedAttr(null)));\n"
            "const ago = (h) => new Date(Date.now() - h * 3600000).toISOString();\n"
            "const at = (frames, k) => roseAged({frames}, {frame: frames[k], k});\n"
            "const fresh = [{time_utc: ago(5)}, {time_utc: ago(4)}, {time_utc: ago(2.9)}];\n"
            "const stale = [{time_utc: ago(5)}, {time_utc: ago(4)}, {time_utc: ago(3.1)}];\n"
            "const gap = [{time_utc: ago(5.5)}, {time_utc: ago(2)}];\n"
            "console.log(at(fresh, 0), at(fresh, 1), at(fresh, 2), '|', at(stale, 0), at(stale, 1), at(stale, 2),"
            " '|', at(gap, 0), at(gap, 1), '|', roseAged({frames: []}, {}));"
        ).splitlines()
        assert got[0].strip() == 'data-aged-at="2026-10-25T15:00:00.000Z"'
        assert got[1].strip() == 'data-aged-at="" data-aged-force="1"'
        assert got[2] == '""'
        # A frame replaced in time stays in ink however old; only the newest
        # greys once stale, and a frame left over 3 h before a gap stays grey.
        assert got[3] == "false false false | false false true | true false | false"

    def test_the_tick_flips_it_both_ways(self):
        tick = SOURCE[SOURCE.index("function tickDue"):]
        tick = tick[:tick.index("\n}\n")]
        assert 'el.classList.toggle("aged"' in tick

    def test_each_card_on_its_own_source(self):
        now = SOURCE[SOURCE.index('if (CHAIN === "now") {'):]
        now = now[:now.index("  } else {")]
        assert "agedAttr(NOW.observed_utc, nowIsStale())" in now
        assert "agedAttr(wind.observed_utc)" in now
        assert "agedAttr(tide.observed_utc)" in now
        assert "agedAttr(b.observed_utc, !!b.stale)" in SOURCE

    def test_what_keeps_its_colours(self):
        """The calculation table, Origin, the provenance and the tide's
        predicted curve's box are never aged; on the drawing only the leading arrow
        greys; on the rose never the rings or the compass points. An
        origin's line sits in the train list since 2026-11-28, so it takes
        its colours back there; its row and mark grey with the reading."""
        for fn in ("calculationTable", "originEntry", "rowOrigins", "feedPills", "tideBox"):
            body = SOURCE[SOURCE.index(f"function {fn}("):]
            assert "aged" not in body[:body.index("\n}\n")], fn
        assert (":is(#now-conditions,#fc-conditions) [data-aged-at].aged .train-origin .turn,\n"
                ":is(#now-conditions,#fc-conditions) [data-aged-at].aged .train-origin .turn *{color:var(--soft)}") in SOURCE
        assert ":is(#now-conditions,#fc-conditions) [data-aged-at].aged .train-origin .turn a{color:var(--surf)}" in SOURCE
        css = [line for line in SOURCE.splitlines() if ".aged" in line and "{" in line]
        assert not any(".ring" in line or ".pt" in line for line in css)
        drawing = [line for line in css if ".aperture.aged" in line]
        assert drawing and all(".swell.lead" in line for line in drawing)


@pytest.mark.parametrize("page", sorted(APP.parent.glob("*.html")), ids=lambda p: p.name)
def test_a_double_tap_never_zooms_and_a_pinch_always_does(page):
    """Owner's request, 2026-10-25: every page, pinch zoom kept everywhere.
    Every element, so a box that scrolls on its own is covered too; and no
    viewport may take the pinch, which user-scalable=no or a maximum-scale
    would, in the page or the head `forecast.publish` wraps it in."""
    from forecast import publish
    text = page.read_text(encoding="utf-8")
    css = text[:text.index("</style>")]
    assert "*{box-sizing:border-box;touch-action:manipulation}" in css
    for source in (text, publish.HEAD):
        assert "user-scalable" not in source and "maximum-scale" not in source


class TestTheWideLayouts:
    """Owner's decision, 2026-10-29 (option B, "Console"): wider than a phone
    the page takes another shape -- a tablet keeps the tabs with Wind and
    Tide side by side; from 950 px the three breaks sit side by side, North
    to South; from 1280 px a rail holds what the whole beach shares. The
    phone page is untouched: every wide rule is keyed to the root's
    `data-layout`, which the script sets, and a phone's charts are drawn at
    the 320 units they always were."""

    WIDE_CSS = SOURCE[SOURCE.index("/* THE WIDE LAYOUTS"):SOURCE.index("</style>")]

    @staticmethod
    def fn(name: str) -> str:
        start = SOURCE.index(f"function {name}(")
        return SOURCE[start:SOURCE.index("\n}\n", start) + 2]

    def _node(self, script: str) -> str:
        node = shutil.which("node")
        if node is None:
            pytest.skip("node is not available")
        return subprocess.run([node, "-e", script], capture_output=True, text=True,
                              check=True).stdout.strip()

    def test_the_layouts_and_their_widths(self):
        assert 'const LAYOUTS = [["console", 1280], ["stack", 950], ["tablet", 700]];' in SOURCE
        assert "window.matchMedia(`(min-width: ${px}px)`)" in SOURCE
        # Every wide rule is keyed to the layout the script set, never to a
        # width of its own: the markup and the styles cannot disagree, and
        # nothing here can reach a phone.
        assert "@media" not in self.WIDE_CSS
        for rule in re.findall(r"(?m)^:root\[data-layout=\"(\w+)\"\]", self.WIDE_CSS):
            assert rule in ("tablet", "stack", "console")
        assert 'data-layout="phone"' not in self.WIDE_CSS

    def test_a_phone_draws_every_chart_at_320_units(self):
        dims = self.fn("chartDims")
        assert dims.index('if (LAYOUT === "phone") return CHART;') < dims.index("querySelector")
        assert 'if (LAYOUT === "phone") return;' in self.fn("refitCharts")
        assert 'if (LAYOUT === "phone") return;' in self.fn("laidOut")

    def test_the_breaks_are_north_to_south_never_ranked(self):
        """A column's place is where its break is on the sand."""
        wide = self.fn("swellWide")
        assert "ORDER.map((id) =>" in wide and "rankByEnergy" not in wide
        assert '<div class="break-cols" data-align>' in wide
        # 46232's pills in the title row, as on every phone tab, and again
        # above its own headline on the buoys' card (owner's call, 2026-11-08).
        assert 'headRow(`<span class="lbl">${label}</span>`, due)' in wide
        assert '<div class="pane">${headRow(buoyTitle(stationName), due)}' in wide
        assert "srcLines(source, due)" not in wide

    def test_the_wide_card_carries_the_headline_and_the_offshore_box(self):
        """Item 29 (owner's picks from a mock, 2026-11-28): the headline above
        the break columns and the Offshore box under them, each one column
        wide; no tabs, tray or caret."""
        card = self.fn("swellCard")
        assert "origin, buoyRose, buoyAged, lead, headline, below});" in card
        wide = self.fn("swellWide")
        swell = wide[wide.index("const swell = `"):wide.index("const anchor = ")]
        assert (swell.index("headRow(") < swell.index("${headline}")
                < swell.index('<div class="break-cols" data-align>') < swell.index("${below}"))
        assert "tray" not in wide and "tabbox" not in wide
        assert ".main-col .swell-brief,.main-col .offbox{width:calc((100% - 56px) / 3)}" in SOURCE
        # The width is the columns' with their two gaps taken out.
        assert "column-gap:28px" in SOURCE[SOURCE.index(".break-cols{"):][:120]

    def test_origin_is_on_each_columns_trains(self):
        """Since 2026-11-28 (owner's request) no one block for the beach: each
        column's trains carry their break's origins, as on the phone's tabs,
        and 46232's on the buoys card carry the buoy's."""

        wide = SOURCE[SOURCE.index("function swellWide("):SOURCE.index("// THE WEEK STRIP")]
        assert "breakPanel(c)" in wide and "beachOrigin" not in SOURCE
        assert "buoyAged, {named: false, origin})" in wide
        assert "originFold" not in wide

    def test_the_wind_card_names_each_breaks_verdict(self):
        """Still one verdict per break, against its own normal, North to
        South, and the same box on every layout (owner's design,
        2026-12-13): no tab picks one any more."""
        script = (UNITS_JS
                  + "const ORDER = ['coronado_north', 'coronado_center', 'coronado_south'];\n"
                  "const SHORT = {coronado_north: 'North', coronado_center: 'Center', coronado_south: 'South'};\n"
                  "const LIGHT_KT = 3; let SWELL_TAB = 'coronado_north';\n"
                  + self.fn("point") + self.fn("sense") + self.fn("shoreWords") + self.fn("shoreRose")
                  + self.fn("windShore")
                  + "const cards = [{id: 'coronado_south', windOffshore: -0.6, windKt: 9},"
                  " {id: 'coronado_north', windOffshore: 0.1, windKt: 9},"
                  " {id: 'coronado_center', windKt: 0}];\n"
                  "LAYOUT = 'console'; console.log(windShore(cards));\n"
                  "LAYOUT = 'tablet'; console.log(windShore(cards));\n")
        wide, tablet = self._node(script).splitlines()
        assert wide == tablet
        assert wide.index(">North<") < wide.index(">Center<") < wide.index(">South<")
        assert '>North</span><span class="shore-side"><span class="nw">Cross-shore</span>' in wide
        assert '>South</span><span class="shore-side"><span class="nw">Onshore</span>' in wide
        assert '>Center</span><span class="shore-side"><span class="nw">—</span>' in wide
        assert "hidden" not in wide

    def test_the_wind_and_tide_headlines_fit_the_widest_reading(self):
        """The size grows with the Wind card's room, 18 px to the owner's
        24 px cap (owner's request, 2026-11-30): (room - 14) / 8.6, the
        largest at which "WNW 284° at 44 mph" stays on one line (measured
        in Chromium). The room on a phone or tablet is the card less 146 px,
        the rose's 122 px and its 10 px gap when the rose was beside it (the
        rose went 2026-12-13 and the size stays: owner's call, same day, not
        grown at this time); the tide's at the same size. A gust follows the
        reading on its line, one piece, on both tabs (owner's call, mock
        round 5, by 2026-12-15)."""
        css = SOURCE[:SOURCE.index("</style>")]
        assert '.cond:is([data-card="wind"],[data-card="tide"]){container-type:inline-size}' in css
        assert ('.cond:is([data-card="wind"],[data-card="tide"]) .val{\n'
                '  font-size:18px;font-size:clamp(18px,calc((100cqi - 146px) / 8.6),24px);') in css
        assert ('.cond:is([data-card="wind"],[data-card="tide"]) .val{\n'
                '  font-size:clamp(18px,calc((100cqi - 14px) / 8.6),24px)}') in css
        assert '.cond[data-card="wind"] .val .gust{white-space:nowrap}' in css
        assert SOURCE.count("gustLine(") == 1 and "unit\">gusting ${" not in SOURCE      # windVal's alone
        assert "+ gustLine(gust);" in _lift("windVal")

    def test_the_briefing_stays_open_and_its_dot_waits_for_the_reader(self):
        """Owner's call, 2026-10-29: open on a wide screen, no caret, and its
        dot marks an update the reader has not been at the page since."""
        fold = self.fn("briefingFold")
        assert "const open = wide || BRIEF_OPEN;" in fold
        assert '${wide ? "" : `<button' in fold
        touched = self.fn("briefTouched")
        assert "WIDE()" in touched and 'document.visibilityState === "visible"' in touched
        for kind in ("pointerdown", "keydown", "wheel", "touchstart"):
            assert f'"{kind}"' in SOURCE[SOURCE.index("for (const kind of"):][:120]
        assert 'const line = !WIDE() && e.target.closest("[data-brief-head], [data-brief-cont]")' in SOURCE
        assert "max-height:none;overflow:visible" in self.WIDE_CSS

    def test_a_wide_tab_picks_only_whose_charts_are_drawn(self):
        select = self.fn("selectSwellTab")
        wide = select[:select.index("  if (id === BUOY_TAB")]
        assert "if (WIDE()) {" in wide and "return;" in wide
        # No pane, Origin or wind line follows it: all are on screen.
        for attr in ("[data-wind-for]", "[data-origin-tab]", "[data-after-tab]"):
            assert attr not in wide

    def test_full_screen_is_one_chart_and_escape_closes_it(self):
        assert 'if (e.key === "Escape" && CHART_MAX) setChartMax(null);' in SOURCE
        assert '<div class="chart-body${CHART_MAX === key ? " maxed" : ""}" data-chart="${key}">' in SOURCE
        # A chart taken off the card is never left maxed; only its own chain's
        # drawing lets it go, since both pages are drawn on every refresh
        # (handoff item 41: the other chain's list never holds its key).
        assert ('if (CHART_MAX && CHART_MAX.startsWith(`${CHAIN}-`)\n'
                '      && !chartList().some((c) => chartKey(c) === CHART_MAX)) '
                'setChartMax(null, {redraw: false});') in SOURCE
        assert ".chart-body.maxed{position:fixed;" in self.WIDE_CSS


class TestTheWeekStrip:
    """Owner's request, 2026-10-30 (version C of the mock): on the Forecast
    tab only, a cell a day and a break, the range of breaking heights over
    the day's daylight steps; a day picks its biggest break's biggest
    daylight hour, a cell its own break's. A carousel on a phone that picks
    the day it settles on, every day in a row wider."""

    @staticmethod
    def fn(name: str) -> str:
        start = SOURCE.index(f"function {name}(")
        return SOURCE[start:SOURCE.index("\n}\n", start) + 2]

    def _node(self, script: str) -> str:
        node = shutil.which("node")
        if node is None:
            pytest.skip("node is not available")
        start = SOURCE.index("const COAST_TZ = ")
        coast = SOURCE[start:SOURCE.index("const dayParts = ", start)]
        start = SOURCE.index("const coastHour = ")
        hour = SOURCE[start:SOURCE.index("const weekLabel = ", start)]
        prelude = (UNITS_JS + "const FT_PER_M = 3.28084;\n"
                   "const ORDER = ['coronado_north', 'coronado_center', 'coronado_south'];\n"
                   "let WEEK_MEMO = null; let DATA = null; let STEPS = [];\n"
                   "const cardsForForecast = (step) => ORDER.filter((id) => step.hs[id] !== undefined)"
                   ".map((id) => ({id, hsWindow: step.hs[id]}));\n"
                   + coast + hour + self.fn("weekDays") + self.fn("weekBest"))
        return subprocess.run([node, "-e", prelude + script], capture_output=True, text=True,
                              check=True).stdout.strip()

    def test_a_day_is_its_daylight_steps_and_picks_its_biggest(self):
        # 28 Oct 2026 at Coronado: sunrise 14:06Z, sunset 01:05Z the next day.
        got = self._node(
            "DATA = {sun: {days: {'2026-10-28': {sunrise_utc: '2026-10-28T14:06:00Z',"
            " sunset_utc: '2026-10-29T01:05:00Z'}}}};\n"
            "const at = (t, n, c, s) => ({valid_utc: t, hs: {coronado_north: n, coronado_center: c,"
            " coronado_south: s}});\n"
            "STEPS = [at('2026-10-28T12:00:00Z', 3.0, 3.0, 3.0),"   # 5 AM: dark, never counted
            " at('2026-10-28T15:00:00Z', 0.6, 0.9, 0.5),"
            " at('2026-10-28T18:00:00Z', 0.8, 0.7, 0.6),"
            " at('2026-10-28T21:00:00Z', 0.7, 0.9, 0.8),"
            " at('2026-10-29T00:00:00Z', 0.5, null, 0.4)];\n"
            "const d = weekDays();\n"
            "console.log(JSON.stringify([d.length, d[0].key, d[0].hours.map((h) => h.i),"
            " weekBest(d[0]), weekBest(d[0], 'coronado_north'), weekBest(d[0], 'coronado_south')]));\n")
        n_days, key, hours, best, north, south = json.loads(got)
        assert n_days == 1 and key == "2026-10-28"
        assert hours == [1, 2, 3, 4]                # the 5 AM step is before sunrise
        assert best == 1                            # Center 0.9 at 8 AM; the earlier on a tie
        assert north == 2 and south == 3

    def test_the_earliest_day_keeps_its_range_and_picks_its_first_hour(self):
        """Owner's request, 2026-11-01: a day whose daylight has gone out of
        the 48 h keeps the range the page showed (`day_before`), and a day
        with no daylight hour left to offer picks its first offered hour."""
        got = self._node(
            "DATA = {sun: {days: {'2026-10-29': {sunrise_utc: '2026-10-29T14:07:00Z',"
            " sunset_utc: '2026-10-30T01:04:00Z'}}},"
            " day_before: [{valid_utc: '2026-10-29T15:00:00Z', breaks: {coronado_north: {hs_m: 0.9}}},"
            " {valid_utc: '2026-10-29T21:00:00Z', breaks: {coronado_north: {hs_m: 1.2},"
            " coronado_south: {hs_m: null}}},"
            " {valid_utc: '2026-10-29T12:00:00Z', breaks: {coronado_north: {hs_m: 9}}}]};\n"   # dark
            "STEPS = [{valid_utc: '2026-10-30T03:00:00Z', hs: {coronado_north: 0.5}},"   # 8 PM
            " {valid_utc: '2026-10-30T06:00:00Z', hs: {coronado_north: 0.5}}];\n"
            "const d = weekDays();\n"
            "console.log(JSON.stringify([d.map((x) => x.key), d[0].hours.map((h) => [h.i, h.hs]),"
            " weekBest(d[0]), weekBest(d[0], 'coronado_north')]));\n")
        keys, hours, best, north = json.loads(got)
        assert keys == ["2026-10-29"]
        assert hours == [[None, {"coronado_north": 0.9}], [None, {"coronado_north": 1.2}]]
        assert best == 0 and north == 0       # its first offered hour, 8 PM

    def test_a_day_without_its_sun_falls_back_to_six_to_six(self):
        got = self._node(
            "DATA = {sun: {days: {}}};\n"
            "STEPS = [{valid_utc: '2026-10-28T12:00:00Z', hs: {coronado_north: 1}},"   # 5 AM
            " {valid_utc: '2026-10-28T15:00:00Z', hs: {coronado_north: 1}},"   # 8 AM
            " {valid_utc: '2026-10-29T03:00:00Z', hs: {coronado_north: 1}}];\n"   # 8 PM
            "console.log(JSON.stringify(weekDays().map((d) => d.hours.map((h) => h.i))));\n")
        assert json.loads(got) == [[1]]

    def test_its_range_is_the_briefings_range(self):
        card = self.fn("weekCard")
        assert "const [lo, hi, plus] = feetRange(ms);" in card
        # Its label the bare text, its cell the range drawn, each line one
        # span (the cell is a flex column).
        assert "${hi}${plus}\u00a0ft" in card and "${plus}\u00a0m" in card
        assert "<span>${rangeDrawn(lo, hi, plus)}\u00a0ft</span>" in card
        assert "${rangeDrawn((lo / FT_PER_M).toFixed(1), (hi / FT_PER_M).toFixed(1), plus)}\u00a0m</span>" in card
        assert "dual(...drawn)" in card and "dualText(...range)" in card
        brief = SOURCE[SOURCE.index("function briefSwell"):]
        brief = brief[:brief.index("\n}\n")]
        assert "const [lo, hi, plus] = feetRange(rows.map((r) => r.hs_m));" in brief
        assert "${rangeDrawn(lo, hi, plus)}\\u00a0ft" in brief
        assert "${rangeDrawn((lo / FT_PER_M).toFixed(1), (hi / FT_PER_M).toFixed(1), plus)}\\u00a0m" in brief
        fc = self.fn("fcSwellBrief")
        assert "const [lo, hi, plus] = feetRange(hs);" in fc
        assert "${rangeDrawn(lo, hi, plus)}\\u00a0ft" in fc
        assert "${rangeDrawn((lo / FT_PER_M).toFixed(1), (hi / FT_PER_M).toFixed(1), plus)}\\u00a0m" in fc

    def test_a_ranges_dash_and_plus_sit_on_the_figures_centre(self):
        """Owner's reports, 2026-12-19 and -20, on the iPhone: the dash and
        the "+" sat low of the numbers' centre, the dash "too close to the
        6", and every dash between numbers and every sign to follow. Archivo
        centres its figures at 0.343 em, its en dash at 0.2705, its "+" and
        "−" at 0.256: each raised by a transform, which moves nothing else,
        and a dash's numbers held together."""
        assert ".dashed{white-space:nowrap}" in SOURCE
        assert ".rdash{display:inline-block;transform:translateY(-.0725em)}" in SOURCE
        assert ".plus{display:inline-block;transform:translateY(-.0875em)}" in SOURCE
        # A number's sign by its position (owner's call, 2026-12-20): a box
        # of its own let a line break between "+" and "9.1 hPa"; as text,
        # a sign before a figure is never a break. The same raise.
        assert ".sign{position:relative;top:-.0875em}" in SOURCE
        assert ".plus,.sign{" not in SOURCE
        assert "plusTop" not in SOURCE and "plus-top" not in SOURCE and "swell-range" not in SOURCE

    def test_a_ranges_spacing_is_the_owners_pick(self):
        """A raised dash is an element of its own, which no browser kerns
        across, and on the iPhone Archivo's "4–6" kept 40 of its 80 units
        even in plain text: the space each side is ours, by the character
        beside it, in thousandths of an em (owner's pick, 2026-12-20: option
        C of the mock, 0.01 em more after a 2; the letters a dash meets by
        the same rule). The words keep a bare "4–6+"."""
        assert "before: {0: 40, 1: -10, 2: 10, 3: 30, 4: 20, 5: 20, 6: 20, 7: -50, 8: 25, 9: 40, M: 10}," in SOURCE
        assert "after: {0: 40, 1: -10, 2: 5, 3: 5, 4: 25, 5: 20, 6: 40, 7: -30, 8: 25, 9: 20," in SOURCE
        assert "J: -20, F: 10, M: 10, A: -15, S: 0, O: 20, N: 10, D: 10}," in SOURCE
        assert "plus: [0, -10, -10, -10, -10, 0, 0, -10, -10, 0]," in SOURCE
        got = json.loads(_node_run(DASH_JS + "console.log(JSON.stringify([rangeDrawn(4, 6, '+'), rangeDrawn(2, 3, ''),"
                                   " rangeDrawn('1.2', '1.8', '+'), rangeDrawn(9, 10, ''),"
                                   " dashed('Dec 18', 21), dashed('Oct 31', 'Nov 1'), dashed('9:17 PM', '9:34 PM', {open: true}),"
                                   " drawDashes('at 3–5 days'), drawSigns('−0.4 ft (+0.12 m)'), svgSigned('−2 ft'),"
                                   " fixedSigned(-0.02, 1), fixedSigned(-0.4, 1)]));\n"))
        dash = lambda r, l: f'<span class="rdash" style="margin:0 {r}em 0 {l}em">–</span>'
        assert got[0] == f'<span class="dashed">4{dash(0.04, 0.02)}6<span class="plus" style="margin-left:0em">+</span></span>'
        # The digit before the dash sets its left, the one after its right,
        # the top's last digit the "+"'s.
        assert got[1] == f'<span class="dashed">2{dash(0.005, 0.01)}3</span>'
        assert got[2] == (f'<span class="dashed">1.2{dash(-0.01, 0.01)}1.8'
                          '<span class="plus" style="margin-left:-0.01em">+</span></span>')
        assert got[3] == f'<span class="dashed">9{dash(-0.01, 0.04)}10</span>'
        # Held to the word each side; a month's initial and the M of PM by
        # the table too; open, a line parts after the dash, never before.
        assert got[4] == f'Dec <span class="dashed">18{dash(0.005, 0.025)}21</span>'
        assert got[5] == f'Oct <span class="dashed">31{dash(0.01, -0.01)}Nov</span> 1'
        assert got[6] == f'9:17 <span class="dashed">PM{dash(0.02, 0.01)}</span>9:34 PM'
        assert got[7] == f'at <span class="dashed">3{dash(0.02, 0.03)}5</span> days'
        assert got[8] == '<span class="sign">−</span>0.4 ft (<span class="sign">+</span>0.12 m)'
        assert got[9] == '<tspan dy="-.0875em">−</tspan><tspan dy=".0875em">2 ft</tspan>'
        assert got[10:] == ["0.0", "−0.4"]                  # never "-0.0", a true minus
        bare = [re.sub(r"<[^>]+>", "", g) for g in got[:8]]
        assert bare == ["4–6+", "2–3", "1.2–1.8+", "9–10", "Dec 18–21", "Oct 31–Nov 1", "9:17 PM–9:34 PM", "at 3–5 days"]

    def test_a_range_is_rounded_from_the_heights_the_cards_show(self):
        """Owner's call, 2026-11-05, after "3-5 ft" over cards that never
        passed 4.0: the update kept at 11:18 PM on 4 Nov had North 2.999 ft
        (shown 3.0), Center 3.809 (3.8) and South 4.022 (4.0), and read
        "2-5 ft". Rounded from the cards' tenths it reads 3-4."""
        start = SOURCE.index("const feetRange = ")
        fn = SOURCE[start:SOURCE.index("};\n", start) + 3]
        got = self._node(fn + "console.log(JSON.stringify([feetRange([0.914, 1.161, 1.226]),"
                         " feetRange([0.979, 1.197, 1.237]), feetRange([0.31, 0.32])]));")
        # 3.0 / 3.8 / 4.0 shown; 3.2 / 3.9 / 4.1 shown, a card just over 4.0 is
        # a "+", never a 5 (2026-12-19); 1.0 / 1.0 shown, at least a foot apart.
        assert json.loads(got) == [[3, 4, ""], [3, 4, "+"], [1, 2, ""]]

    def test_the_top_is_the_biggest_card_to_the_nearest_foot_a_plus_when_rounded_down(self):
        """Owner's call, 2026-12-19, after "4-7 ft" over North 4.3, Center
        5.7 and South 6.1 (the 06:28Z build): "4-6+". Measured over every
        Briefing kept since October, the hourly LIVE series and every
        Forecast step (docs/design/briefing.md): ceiled, the top sat up to
        0.9 ft over the biggest card, 0.45 on average; to the nearest foot,
        never more than half a foot, the "+" on about a third of headlines.
        A cut at .3 made the "+" rarer and left a plain top up to 0.7 ft
        over. Three cards inside one foot keep the foot-apart rule."""
        start = SOURCE.index("const feetRange = ")
        fn = SOURCE[start:SOURCE.index("};\n", start) + 3]
        ft = [[4.3, 5.7, 6.1], [4.3, 6.0], [4.3, 6.4], [4.3, 6.5], [4.3, 6.9], [4.3, 7.0],
              [4.2, 4.3, 4.6], [4.2, 4.4], [4.0, 4.0], [4.2, 5.0], [4.2, 5.1], [4.8, 5.2], [0.4, 0.6]]
        got = self._node(fn + f"console.log(JSON.stringify({json.dumps(ft)}"
                         ".map((f) => feetRange(f.map((x) => x / FT_PER_M)))));")
        assert json.loads(got) == [
            [4, 6, "+"], [4, 6, ""], [4, 6, "+"], [4, 7, ""], [4, 7, ""], [4, 7, ""],
            [4, 5, ""], [4, 5, ""], [4, 5, ""], [4, 5, ""], [4, 5, "+"], [4, 5, "+"], [0, 1, ""]]

    def test_a_cells_words_fit_its_day_at_the_strips_one_size(self):
        """Owner's yes, 2026-12-19: the "+" in metric grew cells past their
        day on a tablet's row (700-940 px) and into the next, and "0.6-0.9 m"
        already spilled at 700-768. Measured in Chromium after the fit: no
        cell over its neighbour at 320-1280 px in any unit; metric 0.77 at
        744 px, 0.83 at 834; the floor, 0.75, only at 700 px in metric."""
        fit = self.fn("fitWeek")
        # Against the DAY's width: the cell itself grows to hold its words.
        assert "c.parentElement.clientWidth - pad(c.parentElement) - pad(c)" in fit
        assert "/ scale" in fit                      # the carousel's scaled days, undone
        assert 'strip.style.removeProperty("--wk-fit")' in fit
        assert "const WEEK_FIT_MIN = 0.75, WEEK_FIT_SLACK = 0.5;" in SOURCE
        assert "Math.max(WEEK_FIT_MIN, Math.floor(fit * 100) / 100)" in fit
        assert "weekResize.observe(strip)" in fit    # again on a new width
        assert "fitWeek(strip)" in self.fn("weekPlace")
        assert 'addEventListener("loadingdone", () => document.querySelectorAll(".week-strip").forEach(fitWeek))' in SOURCE
        # One size scales both lines alike.
        assert "font-size:calc(14.5px * var(--wk-fit, 1))" in SOURCE
        assert ".week-cell .unit{display:block;font-size:calc(11.5px * var(--wk-fit, 1))}" in SOURCE

    def test_a_cell_is_coloured_by_its_daylight_peak_on_a_fixed_scale(self):
        """Owner's request and ramp, 2026-11-21 (smooth by peak, no key):
        the peak as the cards show it, to the tenth of a foot, between the
        two stops either side; the first stop below the ramp, the last above."""
        start = SOURCE.index("const WEEK_HEAT_FT = ")
        fn = SOURCE[start:SOURCE.index("\n}\n", start) + 3]
        got = self._node(fn + "console.log(JSON.stringify([weekHeat([0.2, 0.25]),"
                         " weekHeat([0.5, 1.189, 0.9]), weekHeat([3.0]), weekHeat([1.0058])]));")
        low, mid, top, on_stop = json.loads(got)
        assert low == "var(--wk-heat0)"
        # 1.189 m shows 3.9 ft, halfway from the 3.3 ft stop to the 4.5 ft one.
        assert mid == "color-mix(in oklab,var(--wk-heat2) 50.0%,var(--wk-heat3))"
        assert top == "var(--wk-heat6)"
        assert on_stop == "color-mix(in oklab,var(--wk-heat1) 0.0%,var(--wk-heat2))"   # 3.3 ft
        card = self.fn("weekCard")
        assert 'class="week-cell heat" style="--cell-bg:${weekHeat(ms)}"' in card

    def test_every_colour_on_the_ramp_reads_its_dark_text(self):
        """The ramp is the same on both themes and its text dark on both;
        every stop, and the OKLab mixes between them, at 4.5:1 or better."""
        stops = [re.search(rf"--wk-heat{k}:(#[0-9A-F]{{6}});", SOURCE).group(1) for k in range(7)]
        heights = json.loads(re.search(r"const WEEK_HEAT_FT = (\[[^\]]*\]);", SOURCE).group(1))
        assert len(heights) == len(stops) and heights == sorted(heights)
        assert SOURCE.count("--wk-heat-ink:#0E1A20;") == 2          # both dark blocks
        assert SOURCE.count("--wk-heat-ink:#16232B;") == 1

        def lin(c):
            return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

        def enc(c):
            c = min(1.0, max(0.0, c))
            return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055

        def lab(h):
            r, g, b = (lin(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5))
            l_, m_, s_ = ((0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3),
                          (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3),
                          (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3))
            return (0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_,
                    1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
                    0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_)

        def rgb(L, a, b):
            l_, m_, s_ = ((L + 0.3963377774 * a + 0.2158037573 * b) ** 3,
                          (L - 0.1055613458 * a - 0.0638541728 * b) ** 3,
                          (L - 0.0894841775 * a - 1.2914855480 * b) ** 3)
            return [enc(4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_),
                    enc(-1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_),
                    enc(-0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_)]

        def lum(c):
            r, g, b = (lin(x) for x in c)
            return 0.2126 * r + 0.7152 * g + 0.0722 * b

        worst = 99.0
        for a, b in zip(stops, stops[1:]):
            A, B = lab(a), lab(b)
            for k in range(21):
                f = k / 20
                y = lum(rgb(*(p + (q - p) * f for p, q in zip(A, B))))
                for ink in ("#16232B", "#0E1A20"):
                    i = lum([int(ink[j:j + 2], 16) / 255 for j in (1, 3, 5)])
                    worst = min(worst, (max(y, i) + 0.05) / (min(y, i) + 0.05))
        assert worst >= 4.5, worst

    def test_it_is_on_the_forecast_tab_only_above_the_swell_card(self):
        now = SOURCE[SOURCE.index('if (CHAIN === "now") {'):]
        now = now[:now.index("  } else {")]
        assert "weekCard" not in now
        fc = SOURCE[SOURCE.index("const week = weekCard(step);"):]
        assert fc.index("if (!WIDE()) rows.push(week);") < fc.index("rows.push(swellCard({")
        assert "lead: WIDE() ? week : \"\"," in fc
        assert "`<div class=\"main-col\">${lead}${swell}" in SOURCE

    def test_the_carousel_picks_where_it_settles_and_never_under_a_finger(self):
        settle = self.fn("weekSettle")
        assert "if (WEEK_TOUCH) return;" in settle
        assert 'if (near.classList.contains("on")) return;' in settle
        assert "choose(" in settle
        assert "scroll-snap-type:x mandatory" in SOURCE and "scroll-snap-stop:always" in SOURCE
        # A tap off the outline slides there first, and gently unless the
        # reader asks for no motion.
        assert 'behavior: still ? "auto" : "smooth"' in SOURCE
        card = self.fn("weekCard")
        assert 'const carousel = LAYOUT === "phone";' in card

    def test_a_button_goes_back_to_the_opening_hour(self):
        """Owner's request and choice, 2026-10-31 (C2 of the mocks): the clock
        turning back, drawn light, there whenever the cards are on any hour
        but the one the tab opens on, on every layout."""
        card = self.fn("weekCard")
        assert "const opening = firstUpcoming();" in card
        assert '${CURSOR === opening ? " hidden" : ""}' in card
        assert 'stroke-width:1.4' in SOURCE[SOURCE.index(".week-today svg{"):][:200]
        # The map buttons' size (owner's request, 2026-11-21): 28 px square,
        # the glyph 16 px at a 1.4 stroke, as the map's Layers button.
        css = SOURCE[:SOURCE.index("</style>")]
        assert "width:28px;height:28px;" in css[css.index(".week-today{"):][:200]
        assert "width:28px;height:28px;" in css[css.index(".sm-lyr{"):][:300]
        assert "width:16px;height:16px;" in css[css.index(".week-today svg{"):][:80]
        assert "width:16px;height:16px;" in css[css.index(".sm-lyr svg{"):][:80]
        assert '<path d="M3.1 5.6A5.4 5.4 0 1 1 2.6 8.6"/>' in card
        assert "carousel" not in card[card.index("const opening"):card.index("const back")]  # every layout
        back = self.fn("weekBack")
        # Back to the opening hour is no longer the reader's pick, so it moves
        # on as hours pass, as an untouched page does.
        assert "CHOSEN = null;" in back and "CURSOR = firstUpcoming();" in back
        assert back.index("CHOSEN = null;") < back.index('show("fc");')

    def test_the_strips_own_slide_picks_nothing_on_the_way(self):
        settle = self.fn("weekSettle")
        assert settle.index("if (WEEK_SLIDING) {") < settle.index("choose(")
        place = self.fn("weekPlace")
        assert place.index("WEEK_SLIDING = true;") < place.index('behavior: "smooth"')
        # A finger on the strip takes over from the slide.
        assert "if (down) { WEEK_PENDING = null; WEEK_SLIDING = false; }" in SOURCE

    def test_the_button_rides_with_the_opening_day_in_the_strips_own_scroll(self):
        """Owner's report, 2026-11-01: placed by script after each scroll it
        trailed the day. On a phone it is in the strip's scroll area, so the
        browser moves it with the days, and sticky at the strip's edges;
        wider, it sits in its day's column. No script places it."""
        card = self.fn("weekCard")
        assert '<div class="week-back" style="--wk-i:${backAt}">${back}</div>' in card
        assert '${!carousel && j === backAt ? back : ""}' in card
        assert "function weekTodayAt" not in SOURCE
        css = SOURCE[:SOURCE.index("</style>")]
        rule = css[css.index(".week-back > .week-today{"):]
        rule = rule[:rule.index("}")]
        assert "position:sticky" in rule and "left:4px" in rule and "right:4px" in rule
        # Placed by a spacer, never its own margin: sticky cannot carry a
        # margin past its container, so the right edge could not hold it.
        assert "margin-left" not in rule
        assert ".week-back::before{content:\"\";flex:none;width:calc(50cqw + var(--wk-i) * var(--wk-col) - 14px)}" in css
        assert "container-type:inline-size" in css[css.index(".week-view{"):][:80]
        # The button's row is as wide as the days by arithmetic, never by a
        # max-content Safari can size from the days' text alone.
        assert 'data-week-scroll style="--wk-n:${days.length}"' in card
        assert "grid-template-columns:calc(100cqw + (var(--wk-n) - 1) * var(--wk-col))" in css
        assert "grid-template-columns:max-content" not in css

    def test_the_footer_keeps_a_phones_width_wider(self):
        css = SOURCE[:SOURCE.index("</style>")]
        assert ':root[data-layout="tablet"] .links,:root[data-layout="stack"] .links{max-width:560px}' in css


class TestTheTitleRowPills:
    """Every card's provenance sits across from its title (owner's design,
    2026-11-08: option B of five mocked): the station pill pinned at the
    right, ONE pill growing out of its left end, and a tap switching that
    pill's text and nothing else."""

    @staticmethod
    def fn(name):
        start = SOURCE.index(f"function {name}(")
        return SOURCE[start:SOURCE.index("\n}\n", start) + 2]

    def test_every_card_puts_its_pills_in_its_title_row(self):
        render = self.fn("renderConditions")
        # LIVE's Wind and Tide, and the Forecast tab's two cards.
        assert '<div class="chead"><span class="lbl">Wind</span>${windHeard(wind)' in render
        assert '<div class="chead"><span class="lbl">Tide</span>${tide.height_m != null' in render
        assert '<div class="chead"><span class="lbl">Wind</span>${localWindPills(hour, updated)}</div>' in render
        assert ('<div class="chead"><span class="lbl">Tide</span>${tide.height_m != null\n'
                '        // "Harmonic') in render
        # No provenance pills are left under any card.
        assert "srcLines([], pills(" not in SOURCE
        assert re.search(r"srcLines\([^;]*?feedPills\(", render) is None

    def test_each_context_buoy_has_its_pills_above_its_own_headline(self):
        body = self.fn("contextBuoy")
        assert 'return `<hr>${headRow(buoyTitle(b.station_name), feed)}${reading}`' in body
        assert "srcLines([placeWhen(buoyPlace(b.station_name, b.station), b.observed_utc)]);" in body

    def test_the_station_is_at_the_right_and_one_pill_at_its_left(self):
        head = self.fn("headPills")
        assert head.index('<span class="pill-lead">') < head.index('<span class="pill">${head}</span>')
        assert '<span data-head-text="a">${a}</span><span data-head-text="b" class="off">${b}</span>' in head
        # LIVE: the age at rest, the countdown a tap away.
        feed = self.fn("feedPills")
        assert "headPills(label + statusRing(observedIso, iso, lateIso, {forceOver}), age, due," in feed
        # Forecast: the second part at rest, the third a tap away.
        assert "const [head, a = \"\", b = \"\"] = parts.filter(Boolean);" in self.fn("modelPills")
        # The left pill is the joined cut, mirrored: cut from its RIGHT end.
        rule = SOURCE[SOURCE.index(".pill-lead{"):]
        rule = rule[:rule.index("}\n")]
        assert "margin-right:-4px;padding:0 13px 0 7px;border-radius:4px 0 0 4px;" in rule
        assert "radial-gradient(circle at 100% calc(50% - 5px),#000 6px,transparent 6.5px)" in rule

    def test_a_tap_changes_the_text_and_nothing_else(self):
        rule = SOURCE[SOURCE.index("button.chead-pills{"):]
        rule = rule[:rule.index("}\n")]
        # No tap flash: the page's one rule since 2026-11-27 (owner's call).
        assert "\nhtml{-webkit-tap-highlight-color:transparent}\n" in SOURCE
        assert SOURCE.count("-webkit-tap-highlight-color") == 1
        assert "background:none" in rule and "user-select:none" in rule
        assert "button.chead-pills:focus{outline:none}" in SOURCE
        assert "button.chead-pills:active" not in SOURCE and ".chead-pills:hover" not in SOURCE

    def test_a_tap_lasts_five_seconds_on_both_tabs(self):
        # Forecast's tap stayed until the next from 2026-11-08; since
        # 2026-11-22 it switches back as LIVE's does (owner's request).
        assert "const HEAD_TAP_MS = 5000;" in SOURCE
        tap = self.fn("tapHead")
        assert "HEAD_ALT[key] = (HEAD_ALT[key] || 0) > Date.now() ? 0 : Date.now() + HEAD_TAP_MS;" in tap
        assert "!HEAD_ALT[key]" not in tap and "live" not in tap
        tick = self.fn("tickHeads")
        # The age at rest even overdue (owner's call, 2026-11-12): the red
        # count is a tap away, and the red dot says overdue.
        assert "const showB = (HEAD_ALT[key] || 0) > now;" in tick
        assert "data-head-live" not in tick
        assert ".due.over" not in tick
        assert "tickHeads();" in self.fn("tickDue")

    def test_a_buoy_name_gives_way_to_its_pills(self):
        # Owner's report, 2026-11-12: a tap's long count put 46086's pills on
        # a second line. The name ellipsises; its row never wraps.
        assert ".chead:has(> .buoy-name){flex-wrap:nowrap}" in SOURCE
        rule = SOURCE.split(".chead > .buoy-name{", 1)[1].split("}", 1)[0]
        for part in ("min-width:0", "overflow:hidden", "text-overflow:ellipsis", "white-space:nowrap"):
            assert part in rule

    def test_a_forecast_title_gives_way_to_its_tapped_pill(self):
        # Owner's request, 2026-11-22: "At the buoy" (gone since 2026-11-30)
        # wrapped its pills under it on a tap. A Forecast title ellipsises as
        # a buoy's name does.
        row = ".chead:has(> button.chead-pills:not([data-head-live]))"
        assert row + "{flex-wrap:nowrap}" in SOURCE
        rule = SOURCE.split(row + " > .lbl{", 1)[1].split("}", 1)[0]
        for part in ("flex:0 1 auto", "min-width:0", "overflow:hidden", "text-overflow:ellipsis",
                     "white-space:nowrap"):
            assert part in rule
        # Only Forecast's switching pills lack the LIVE marker.
        assert "{key: label, live: true}" in self.fn("feedPills")
        assert "live" not in self.fn("modelPills")

    def test_the_dot_keeps_its_size_inside_a_ring_with_a_hairline(self):
        """7 px dot (r 3.5), a 1 px gap, then 1.5 px of ring centred at
        r 5.25: 12 px across (owner's pick, 2026-11-10). No track."""
        ring = self.fn("statusRing")
        assert 'viewBox="0 0 12 12"' in ring
        assert 'class="arc" cx="6" cy="6" r="5.25"' in ring
        assert 'class="core" cx="6" cy="6" r="3.5"' in ring
        assert "const RING_C = 2 * Math.PI * 5.25;" in SOURCE
        assert ".ring{display:block;width:12px;height:12px;" in SOURCE
        assert ".ring .arc{fill:none;stroke:var(--dot-ok);stroke-width:1.5}" in SOURCE
        assert 3.5 + 1 == 5.25 - 1.5 / 2 and 5.25 + 1.5 / 2 == 6
        assert ".ring .trk" not in SOURCE

    def test_the_space_under_the_title_is_the_space_above_the_charts_rule(self):
        """Owner's call, 2026-11-08: the card's gap plus the chart's margin."""
        assert ".cond > .chart{border-top:1px solid var(--line);padding-top:9px;margin-top:8px}" in SOURCE
        assert ".cond.swell > .chart{margin-top:2px}" in SOURCE
        assert "column-gap:12px;row-gap:4px;min-height:18px;margin-bottom:8px}" in SOURCE
        # A card's own title row on the card spacing (2026-12-18; the Swell
        # card's 22 px to its headline since 2026-12-20).
        assert ".cond > .chead{margin-bottom:7.5px}" in SOURCE
        assert ".cond.swell > .chead{margin-bottom:6px}" in SOURCE
        # In a buoy's pane, whose gap is 11.
        assert ".pane > .chead{margin-bottom:-1px}" in SOURCE


class TestTheCardSpacing:
    """Owner's settings, 2026-12-20, from the spacing mock (on preset A,
    "Evened", of 2026-12-18; app_surface.md "The card spacing"): painted
    pixels on every card of both tabs and every layout -- 16 to the first
    ink, 16.5 from the last, 22 title to headline, 20 headline to box, 14
    between boxes, 17.5 either side of a rule, 14 over a box's title, 15
    under it and at the box's foot (2026-12-22; its sides 12); the Briefing 14 above a rule and 20 below it. Measured in Chromium
    at 320-1280 px; these pin the rules that carry it."""

    CSS = SOURCE[:SOURCE.index("</style>")]

    def test_the_card_edges(self):
        assert ".cond{display:flex;flex-direction:column;gap:2px;padding:10.5px 13px 10px;" in self.CSS
        assert ".cond.charts-card{padding-top:8.5px}" in self.CSS
        assert ".cond:is(.week,.buoys-card){padding-top:10px}" in self.CSS
        # Every box keeps 6.5 below it, so on the card's 10 px the last
        # sits 16.5 from the edge; the next box's margin sets box to box.
        # The tabs box's own tab hangs in its margin.
        assert ".tabbox{margin-bottom:21.5px}" in self.CSS
        assert "padding:11px 12px 8.25px;margin:-.5px 0 6.5px;" in self.CSS
        assert "padding:3px;margin:9.75px 0 6.5px;" in self.CSS
        assert ".cond.swell > .break-cols{margin-bottom:6.5px}" in self.CSS
        assert "margin:11.5px 0 -2.5px" in self.CSS[self.CSS.index(".charts-foot{"):][:120]

    def test_the_reading_keeps_its_gaps_as_it_grows(self):
        # Zero at 390 px's 21.4 px reading, the line box's .24 em over the
        # ink and .29 em under the baseline taken back at any other size.
        # 3.5 more above it (22 to the title) and 1.52 more under it (20 to
        # the box) since 2026-12-20.
        rule = ('.cond:is([data-card="wind"],[data-card="tide"]) > .val'
                "{margin:calc(8.63px - .24em) 0 calc(7.72px - .29em)}")
        assert rule in self.CSS
        assert round(.24 * 21.3953, 2) == 5.13 and round(.29 * 21.3953, 1) == 6.2
        assert round(5.13 + 3.5, 2) == 8.63 and round(6.2 + 1.52, 2) == 7.72
        assert ".cond > .chead{margin-bottom:7.5px}" in self.CSS

    def test_inside_a_box(self):
        assert ".offbox > .chead{margin:-1px 0 -.05px;column-gap:10px}" in self.CSS
        assert ".offbox.tide-box{margin-top:9.75px;padding-bottom:10px}" in self.CSS

    def test_the_shore_boxs_name_to_its_side(self):
        """Owner's request, 2026-12-20: a break's name to its side's first
        line 14 painted, as a box's title to its first line (14.00 at 390 px
        at 6x; the Pattern box 14.17, Offshore 14.50 on the same ruler). A
        whole pixel: Chromium puts each baseline on one, so a fraction would
        paint 13 or 15 by where the box falls on the page."""
        rule = self.CSS[self.CSS.index(".shore-name{"):]
        assert rule[:rule.index("}") + 1].endswith("color:var(--soft);margin-bottom:6px}")
        assert ".shore-cell{display:flex;flex-direction:column;align-items:center;gap:1px;" in self.CSS

    def test_the_pattern_box(self):
        """Round 10 (owner's answer, 2026-12-19: "the foot reads right"):
        the class line's words 12 under the title's ink; 12 from the last
        line's words to the foot, shut or open; a one-line warning's
        triangle 12 from the foot (it reserves its room, so a wrapped
        warning ends on its words); 17.5 either side of the rule, to the
        words. Measured in the built page at 320-1280 px, every class, shut
        and open: within 0.02 px."""
        css = self.CSS
        # 14 under the shore box since 2026-12-20, 15 under the title and
        # to the foot since 2026-12-22, through margin and padding alone.
        assert ".offbox.patbox{margin-top:5.5px;padding-bottom:9.41px}" in css
        assert "min-height:24px;margin-top:-.875px;" in css[css.index(".pat-head{"):][:220]
        assert ".patbox:has(> .pat-body[hidden]) > .pat-head{margin-bottom:-1.54px}" in css
        # Open (2026-12-20, owner's request): the class line's baseline
        # 13.5 over the first sentence's cap top, the Offshore box's swell
        # line over its sentence; 13.5 between sentences; the foot and the
        # rule kept. Measured at 320-1280 px, five classes: within 0.01 px.
        assert ".pat-body{padding-left:24px;margin-top:-4.625px;font-size:14.5px}" in css
        assert ".pat-body > * + *{margin-top:1.75px}" in css
        assert ".pat-body > :last-child{margin-bottom:-1.16px}" in css
        # The warning in the fold's sentences' type (2026-12-21, owner's
        # request): the rule's 17.5 to its cap top, 13.5 between two, the
        # wrapped one's words and the one-line one's triangle 14 from the
        # foot. Measured at 320-1280 px, one, wrapped and two: within 0.01 px.
        assert ".pat-rule{height:1px;background:var(--line);margin:5.91px 0 6.5px}" in css
        assert "font-size:14.5px;color:var(--soft);margin-top:-4.25px}" in css[css.index(".pat-w{"):][:200]
        assert ".pat-rule + .pat-w{margin-top:0}" in css
        assert ".pat-w:last-child{margin-bottom:-1.16px}" in css
        assert ".pat-w:last-child .pat-tri{margin-bottom:5.5px}" in css

    def test_the_wide_swell_and_buoys_cards(self):
        assert ".main-col .swell-brief{margin-bottom:-2.5px}" in self.CSS
        assert ".main-col .offbox{margin" not in self.CSS
        assert ".break-cols .sm-face:last-child{margin-bottom:0}" in self.CSS
        assert ".cond.buoys-card > .break-cols{margin:1px 0 .625px}" in self.CSS
        assert ".week-strip.row{margin-bottom:6.5px}" in self.CSS
        assert "column-gap:10px;margin:6.5px 0 9.5px}" in self.CSS[self.CSS.index(".week-strip{"):][:120]

    def test_the_briefing_rules(self):
        # 14 from a block's last words to its rule, 20 from the rule to the
        # next block's words (its sparklines left out) or the sun block's
        # marks (its icon since that day; the strip's before), on the phone,
        # the tablet and the console (2026-12-20). One column everywhere since
        # 2027-01-01, so the stack layout has no rules of its own.
        assert (".brief-block + .brief-block{border-top:1px solid var(--line);"
                "padding-top:16px;margin-top:5.5px}") in self.CSS
        assert ".brief-block + .brief-sunblock{padding-top:15.63px}" in self.CSS
        assert ".brief-block + :is(.brief-water,.brief-weather){padding-top:15.77px}" in self.CSS
        assert ".brief-block.brief-wqmap + .brief-block{margin-top:14px}" in self.CSS
        for layout, top in (("stack", 14), ("console", 10)):
            assert f':root[data-layout="{layout}"] .briefing .fold-body{{padding-top:{top}px}}' in self.CSS
        assert ':root[data-layout="stack"] .briefing .brief-' not in self.CSS


class TestTheBalancedTitleRow:
    """Owner's pick, 2026-11-09 ("Balanced" of a mock of header and tab
    options): card titles a size up, bold and in ink; the pills as quiet
    text; the fold rows in the old title type; "predicted" as a pill; the
    main tabs drawn as the break tabs are; and "Briefing" as a title. (Its
    lone train without the headline's height was reversed 2026-11-11.)"""

    @staticmethod
    def rule(start):
        at = SOURCE.index(start)
        return SOURCE[at:SOURCE.index("}", at) + 1]

    def test_card_titles_are_bold_ink_capitals(self):
        r = self.rule(".cond > .lbl,.chead > .lbl{")
        assert "font-size:14px;font-weight:700;color:var(--ink)" in r and "letter-spacing:.1em" in r
        # Never the measured box's label under a past hour: not a card title.
        assert ".measured .lbl" not in r

    def test_the_pills_are_quiet_text(self):
        lead = self.rule(".chead-pills .pill-lead{")
        assert "background:transparent;-webkit-mask:none;mask:none;color:var(--faint)" in lead
        assert "background:var(--line-strong)" in self.rule(".chead-pills .pill-lead::after{")
        station = self.rule(".chead-pills > .pill{background")
        assert "background:transparent" in station and "font-weight:500" in station
        # The width fit counts the left pill's 9 px before its hairline.
        assert "row.clientWidth - pill.offsetWidth - 9" in SOURCE

    def test_fold_rows_take_the_old_title_type_but_the_briefing_does_not(self):
        r = self.rule(".chart-head:not([data-brief-head]){")
        assert "font-size:12.5px" in r and "text-transform:uppercase" in r and "color:var(--soft)" in r

    def test_predicted_and_computed_are_pills(self):
        r = self.rule(".cond .turn .tag{font-family")
        assert "text-transform:none" in r and "background:var(--paper)" in r and "border-radius:4px" in r

    def test_the_main_tabs_are_the_break_tabs_family(self):
        assert ".tabs{background:var(--paper);box-shadow:none}" in SOURCE
        r = self.rule('.tabs button[aria-selected="true"]{background:var(--card)')
        assert "color:var(--surf)" in r and "box-shadow:var(--shadow)" in r

    def test_briefing_and_the_weekday_read_as_titles(self):
        r = self.rule(".chart-head [data-brief-line] .brief-name,#when-label .wd-long,#when-label .wd-short{")
        assert "font-size:14px;font-weight:700;color:var(--ink)" in r

    def test_a_lone_train_keeps_its_height(self):
        """Owner's call, 2026-11-11, reversing 2026-11-09: a lone train's row
        keeps its height even when it repeats the headline, so its period and
        heading sit in the same place on every break tab."""

        lst = SOURCE[SOURCE.index("function trainList("):]
        lst = lst[:lst.index("\n}\n")]
        assert "solo" not in lst
        assert '<span class="ht">${height(t.hs_m)}</span>' in lst


class TestBuoyNamesAndTheOverdueDot:
    """Owner's requests, 2026-11-09: each buoy's name above its headline, set
    as the station; overdue is the red dot alone, with no ring; and 46047's
    bank is Tanner Bank, singular, wherever it is shown."""

    @staticmethod
    def fn(name):
        start = SOURCE.index(f"function {name}(")
        return SOURCE[start:SOURCE.index("\n}\n", start) + 2]

    def test_each_buoy_is_named_above_its_headline(self):
        assert ('const buoyTitle = (name) => (name ? `<span class="buoy-name">${bareName(name)}</span>`'
                ' : "");') in SOURCE
        panel = self.fn("buoyPanel")
        # 46232 on the LIVE Buoys tab: its pills across from its name, as the
        # context buoys' (owner's request, 2026-11-11); the card's title row
        # leaves them out there.
        assert 'const head = named ? headRow(buoyTitle(station && station.name), pills) : "";' in panel
        assert '{pills: buoyPills ? due : "", origin}' in SOURCE and "buoyPills: true," in SOURCE
        # Since 2026-11-27 on the LIVE phone card only once its tray is open.
        assert ('.cond.swell[data-buoy-pills][data-tab="buoy"][data-tray-open] > .chead > :not(.lbl){display:none}'
                in SOURCE)
        assert "return head + buoyReading(" in panel
        # The context buoys: across from their own pills.
        assert "headRow(buoyTitle(b.station_name), feed)" in self.fn("contextBuoy")
        # Set as the station across from it is.
        assert ".chead > .buoy-name{font-size:12px;font-weight:500;line-height:18px;color:var(--ink)" in SOURCE
        # The Forecast tab names its buoy too.
        assert "stationName: DATA.station_name," in SOURCE

    def test_overdue_draws_no_ring(self):
        assert ".ring.over .arc" not in SOURCE
        assert "const left = over ? 0 : isDue" in SOURCE
        assert ' stroke-dasharray="0 ${RING_C.toFixed(2)}"/>' in self.fn("statusRing")

    def test_the_overview_strip_never_sizes_an_overdue_mark(self):
        """An overdue dot, the Briefing's and the "Overdue" words carry the
        class the overview strip's drawing does. Its size rule, once written
        for the bare class, drew the 12 px dot as wide as its card."""
        assert ".overview > .over{display:block;width:100%;" in SOURCE
        assert not re.search(r"(?m)^\.over\{|[},]\s*\.over\{", SOURCE)
        assert SOURCE.count('<svg class="over"') == len(re.findall(
            r'<div class="overview"[^>]*>(?:`\s*\+ `)?<svg class="over"', SOURCE))

    def test_tanner_bank_is_singular_where_it_is_read(self):
        from forecast import live
        assert live.NAME_FIXES == {"Tanner Banks": "Tanner Bank"}
        assert live.station_name("46047", APP.parent.parent / "data").startswith("Tanner Bank,")
        assert "Tanner Banks" not in SOURCE and "Tanner Banks" not in INFO


class TestTheReaderKeepsTheirPlace:
    """Owner's call, 2026-11-15: a refresh the reader makes opens at the top;
    the page's own redraws, as data arrives and every minute on LIVE, are
    invisible where the reader is."""

    def test_a_manual_refresh_opens_at_the_top(self):
        assert 'history.scrollRestoration = "manual"' in SOURCE

    def test_every_redraw_holds_the_reader_s_place(self):
        body = SOURCE[SOURCE.index("function show(only = null) {"):]
        body = body[:body.index("\n}\n")]
        # A redraw of the chain in view (or of both) holds the place; one of
        # the chain out of view moves nothing the reader sees.
        assert body.split("\n")[-3:] == [
            "  const back = only == null || only === viewChain() ? holdPlace() : () => {};",
            "  drawPage(only);", "  back();"]
        assert "function drawPage(only = null) {" in SOURCE

    def test_the_hold_steps_aside_when_the_reader_scrolls(self):
        body = SOURCE[SOURCE.index("function holdPlace() {"):]
        body = body[:body.index("\n}\n")]
        assert "Math.abs(scrollY - expect) > 1) return false" in body


class TestTheSwellCardsTabsBoxAndTray:
    """The swell card's redesign on the LIVE tab's phone layout (owner's
    design, 2026-11-27): the Briefing's swell block is the card's headline,
    each tab carries its own height, and the panes fold into a tray under the
    tabs, closed until opened."""

    @staticmethod
    def fn(name: str) -> str:
        start = SOURCE.index(f"function {name}(")
        return SOURCE[start:SOURCE.index("\n}\n", start) + 2]

    def _node(self, script: str) -> str:
        node = shutil.which("node")
        if node is None:
            pytest.skip("node is not available")
        return subprocess.run([node, "-e", script], capture_output=True, text=True,
                              check=True).stdout.strip()

    def test_the_briefings_swell_block_is_the_cards_on_every_layout(self):
        fold = self.fn("briefingFold")
        # The phone since 2026-11-27, the wide layouts since 2026-11-28
        # (owner's call, item 29): the Briefing goes from the alerts to the
        # tides wherever it is drawn.
        assert "parts.swell" not in fold and "briefSwellRow" not in fold
        brief = self.fn("swellBrief")
        # The same block, the same rows: the words and numbers are the
        # Briefing's own, never a second rendering of them.
        assert "briefingParts(B)" in brief
        assert "rows.map(briefSwellRow)" in brief
        # Tanner Bank's lines are the Offshore box's (owner's design, 2026-11-28).
        assert 'parts.swell.filter((r) => r.kind !== "off").map((r) =>' in brief
        assert 'class="brief-block brief-swell swell-brief"' in brief

    def _offshore(self, rows, B=None, age_h=0.5):
        start = SOURCE.index("const TAB_KERN = ")
        letters = SOURCE[start:SOURCE.index('}).join("");', SOURCE.index("const tabLetters = ")) + 12]
        js = (letters + "\n" + DASH_JS + "const briefNum = (s) => `<b>${s}</b>`;\n"
              "const briefSignal = (d) => `<svg class='brief-signal' data-from='${d}'></svg>`;\n"
              "const QUIET_SIGNAL = '<svg quiet></svg>';\n"
              "const briefWhen = (iso) => `<b>${iso}</b>`;\n"
              "const feedName = (s) => `NDBC ${s}`;\n"
              f"const ageHours = () => {age_h};\n"
              "const feedPills = (label, obs, due, late, o) => "
              "`<pills ${label}|${obs}|${due}|${late}|${o.forceOver}>`;\n"
              f"const briefingParts = () => ({{swell: {json.dumps(rows)}}});\n"
              + self.OFF_TIMES
              + self.fn("offshoreBox")
              + f"\nprocess.stdout.write(offshoreBox({json.dumps(B or {})}, Date.parse('{self.OFF_NOW}')));")
        return self._node(js)

    UPSTREAM = {"station": "46047", "observed_utc": "2026-11-29T18:20:00Z", "next_expected": "2026-11-29T19:15:00Z",
                "overdue_after": "2026-11-29T20:15:00Z", "stale": False, "stale_hours": 3.0}

    def test_the_offshore_box_shows_tanner_banks_status_with_no_swell_on_its_way(self):
        # Owner's pick, 2026-11-29 (A of four mocked): always shown, 46047's
        # pills in its title row as a card's, from the Briefing's own build.
        B = {"swell": {"dark": False, "upstream": self.UPSTREAM}}
        html = self._offshore([{"kind": "beach"}], B)
        assert ('<div class="chead"><div class="offbox-title">' in html
                and "<pills NDBC 46047|2026-11-29T18:20:00Z|2026-11-29T19:15:00Z|2026-11-29T20:15:00Z|false>" in html)
        # Only W and NW are timed from Tanner Banks (BRIEFING §43): never "no swell".
        assert ('<div class="off-swell off-none"><svg quiet></svg><div>No <b>W</b> or <b>NW</b> swell rising.</div></div>'
                in html)
        assert "readable" not in html and "No swell" not in html
        # Its mark (owner's pick, 2026-12-19, A of four mocked): the swell
        # mark at rest, upright, its arcs faded, in the swell lines' column.
        quiet = SOURCE[SOURCE.index("const QUIET_SIGNAL = "):SOURCE.index("const BRIEF_SEEN = ")]
        assert 'class="brief-signal quiet-signal" viewBox="-7 -5.5 14 14"' in quiet and "rotate" not in quiet
        assert '<circle cx="0" cy="4.5" r="1.6"/>' in quiet and SOURCE.count("M-5.75 -0.32A7.5 7.5 0 0 1 5.75 -0.32") == 2
        assert ".quiet-signal path{opacity:.35}" in SOURCE
        # With a swell on its way, the pills over its lines and no empty line.
        html = self._offshore([self.OFF_ROW], B)
        assert "<pills NDBC 46047|" in html and 'class="off-swell"' in html and "off-none" not in html
        # Past its three hours, the build reads no swell from it: which spectrum it last had, in red.
        html = self._offshore([], {"swell": {"dark": False, "upstream": {**self.UPSTREAM, "stale": True}}}, 3.5)
        assert "|true>" in html
        assert '<div class="off-none">No spectrum from NDBC 46047 since <b>2026-11-29T18:20:00Z</b>.</div>' in html
        # The stale line has no mark (owner's call, 2026-12-19).
        assert "quiet" not in html
        # Aged past three hours on the reader's clock: red, its lines the build's.
        assert "|true>" in self._offshore([], B, 3.5) and "swell rising." in self._offshore([], B, 3.5)
        # 46232 dark: the build read no swell at all, so no box.
        assert self._offshore([], {"swell": {"dark": True, "upstream": self.UPSTREAM}}) == ""
        assert ".offbox > .chead{margin:-1px 0 -.05px;column-gap:10px}" in SOURCE

    OFF_ROW = {"kind": "off", "from": 305, "point": "NW", "band": "14\u201317\u00a0s", "trend": "building",
               "buoy": "Point Loma South", "when": "from around", "due_utc": "2026-12-19T05:50:00Z",
               "beach_utc": ["2026-12-19T06:20:00Z", "2026-12-19T06:30:00Z"], "body": "the Briefing's"}
    # The reader's clock, 8:08 PM on 18 Dec at the coast, and the box's
    # time words as the page has them, in the coast's zone and en-US.
    OFF_NOW = "2026-12-19T04:08:00Z"

    @property
    def OFF_TIMES(self):
        start = SOURCE.index("const COAST_TZ = ")
        return ("process.env.TZ = 'America/Los_Angeles';\n"
                + SOURCE[start:SOURCE.index("const dayParts = ", start)] + CLOCK + _lift("onDay")
                + self.fn("offDay") + "\n"
                + SOURCE[SOURCE.index("const offClock = "):SOURCE.index("function offAt(")]
                + self.fn("offAt") + "\n" + self.fn("offSpan") + "\n")

    def test_tanner_banks_lines_leave_the_headline_for_the_offshore_box(self):
        # Owner's design, 2026-11-28: under the tabs box, above Charts, on
        # LIVE (Forecast's headline has none), the Briefing's sentence
        # unchanged for its record.
        calls = [m.group(0) for m in re.finditer(r"swellCard\(\{[\s\S]*?\}\)\)", SOURCE)]
        live = [c for c in calls if "swellBrief(BRIEFING)" in c][0]
        assert "below: offshoreBox(BRIEFING)" in live
        assert sum("below:" in c for c in calls) == 1
        card = self.fn("swellCard")
        ret = card[card.index('return `<div class="cond swell"'):]
        assert ret.index("${box}") < ret.index("${below}") and "seriesChart(" not in SOURCE
        swell = self.fn("briefSwell")
        assert "due at ${briefBuoy(B, B.station || \"46232\")} ${when} ${briefAt(c.due_buoy_utc, B)}" in swell
        # North-west's deep-water time is its earliest; west's stands
        # (owner's call, 2026-12-10; docs/upstream_lag.md §3b), and so does
        # north-west's at 8-10 s (2026-12-31; §3c).
        assert 'const when = c.sector === "north-west" && c.band_s[0] >= 10 ? "from around" : "around";' in swell
        assert "point: BRIEF_SECTOR[c.sector] || c.sector" in swell
        # No swell on its way and no Tanner Banks status (a build before
        # 2026-11-29's), no box.
        assert self._offshore([{"kind": "beach"}]) == ""

    def test_the_offshore_box_says_each_swell_in_two_lines_under_one_title(self):
        html = self._offshore([{"kind": "beach"}, self.OFF_ROW,
                               {**self.OFF_ROW, "point": "W", "trend": "", "when": "around"}])
        assert html.count('class="offbox-title"') == 1
        # North-west's time is its earliest, west's stands (2026-12-10).
        assert html.count("Point Loma South from around") == 1 and html.count("Point Loma South around") == 1
        assert html.count('class="off-swell"') == 2
        # The Briefing's signal mark beside each, turned by its swell (owner's
        # pick from the mock, 2026-11-28).
        assert html.count("<svg class='brief-signal' data-from='305'></svg>") == 2
        assert "OFF_SIGNAL" not in SOURCE
        text = re.sub(r"<[^>]+>", "", html)
        assert text.startswith("Offshore")
        # A train's line: point and band in ink, the trend after a dot.
        assert "<b>NW</b> at <b>14\u201317\u00a0s</b><span class=\"brief-sep\">\u00b7</span>building" in html
        # The trendless one drops its dot with its word.
        assert "<b>W</b> at <b>14\u201317\u00a0s</b></div>" in html
        # Then when it is due, in one plain sentence (owner's request and
        # picks, 2026-12-19; arrows before): NW's "from around" is the
        # buoy's alone, the beach says "around"; each line fills before it
        # wraps, nothing held together but a clock and its AM / PM (owner's
        # call, 2026-12-19: held, it broke early at "beach" / "around").
        # The dash raised (`dashed`, open): held to its PM, a line may part
        # after it, never before it.
        assert ('<div class="off-due">At Point Loma South from around 9:50\u00a0PM and at the beach around '
                '10:20\u00a0<span class="dashed">PM<span class="rdash" style="margin:0 -0.01em 0 0.01em">\u2013</span>'
                '</span>10:30\u00a0PM.</div>') in html
        assert "off-span" not in SOURCE and "around\\u00a0" not in self.fn("offshoreBox")
        assert "\u2192" not in html and "off-leg" not in SOURCE
        # With no rays' legs, the buoy's time ends the line.
        html = self._offshore([{**self.OFF_ROW, "beach_utc": None}])
        assert '<div class="off-due">At Point Loma South from around 9:50\u00a0PM.</div>' in html
        assert "beach" not in html

    def test_the_boxs_times_say_tomorrow_by_the_readers_clock(self):
        # Owner's picks, 2026-12-19: "6:15 AM tomorrow", over midnight
        # "11:48 PM–12:05 AM tomorrow", the day said once at the end; by the
        # reader's clock (BRIEFING §18), so the same time reads as today
        # once midnight has passed; any other day with its date.
        cases = [("at", "2026-12-19T04:49:00Z"), ("at", "2026-12-19T14:15:00Z"), ("at", "2026-12-18T07:58:00Z"),
                 ("span", ["2026-12-19T05:17:00Z", "2026-12-19T05:34:00Z"]),
                 ("span", ["2026-12-19T07:48:00Z", "2026-12-19T08:05:00Z"]),
                 ("span", ["2026-12-19T14:43:00Z", "2026-12-19T15:00:00Z"]),
                 ("span", ["2026-12-20T14:43:00Z", "2026-12-20T15:00:00Z"]),
                 ("span", ["2026-12-19T05:17:00Z", "2026-12-19T05:17:00Z"])]
        js = (DASH_JS + self.OFF_TIMES + f"const cases = {json.dumps(cases)};\n"
              "const say = (now) => cases.map(([k, v]) => (k === 'at' ? offAt(v, now) : offSpan(v, now)));\n"
              f"process.stdout.write(JSON.stringify([say(Date.parse('{self.OFF_NOW}')),"
              " say(Date.parse('2026-12-19T08:10:00Z'))]));")
        drawn = json.loads(self._node(js))
        # Its words, the raised dash's markup set aside (`dashed`, open).
        assert '9:17\u00a0<span class="dashed">PM<span class="rdash"' in drawn[0][3]
        evening, past_midnight = [[re.sub(r"<[^>]+>", "", v) for v in say] for say in drawn]
        # Nothing holds the two clocks, or a clock and "tomorrow", together.
        span = lambda x, y: f"{x}\u2013{y}"
        assert evening == ["8:49\u00a0PM", "6:15\u00a0AM tomorrow", "Dec 17, 11:58\u00a0PM",
                           span("9:17\u00a0PM", "9:34\u00a0PM"), span("11:48\u00a0PM", "12:05\u00a0AM") + " tomorrow",
                           span("6:43\u00a0AM", "7:00\u00a0AM") + " tomorrow", "Dec 20, " + span("6:43\u00a0AM", "7:00\u00a0AM"),
                           "9:17\u00a0PM"]
        assert past_midnight[1] == "6:15\u00a0AM" and past_midnight[6] == span("6:43\u00a0AM", "7:00\u00a0AM") + " tomorrow"
        assert past_midnight[4] == "Dec 18, " + span("11:48\u00a0PM", "12:05\u00a0AM")
        swell = self.fn("briefSwell")
        assert "beach_utc: legs.length ? [lo, hi].map((m) => new Date(Date.parse(c.due_buoy_utc) + m * 60000)" in swell
        assert "function offshoreBox(B, nowMs = Date.now())" in SOURCE

    def test_the_offshore_box_is_the_tabs_boxs_kind(self):
        assert (".offbox{display:flex;flex-direction:column;gap:6px;border:1px solid var(--line);border-radius:8px;\n"
                "        background:var(--paper);padding:11px 12px 8.25px;margin:-.5px 0 6.5px;") in SOURCE
        assert 'font-family:"Barlow Condensed",Archivo,sans-serif;font-weight:600;text-transform:uppercase;' in (
            SOURCE[SOURCE.index(".offbox-title{"):][:200])
        assert ".off-swell + .off-swell{margin-top:1px}" in SOURCE
        assert ".off-swell{display:grid;grid-template-columns:16px minmax(0,1fr);column-gap:8px;" in SOURCE

    def test_both_cards_get_a_headline_and_the_tray(self):
        # The Forecast card since 2026-11-27 too (owner's design, item 28):
        # its own headline from the model, never the Briefing's.
        calls = [SOURCE[i:SOURCE.index("}));", i)] for i in
                 [m.start() for m in re.finditer(r"rows\.push\(swellCard\(\{", SOURCE)]]
        assert len(calls) == 2
        live, forecast = calls
        assert "headline: swellBrief(BRIEFING)" in live and "tray: true" in live
        assert "headline: fcSwellBrief(step, cards)" in forecast and "tray: true" in forecast
        card = self.fn("swellCard")
        # The headline between the title row and the tabs box.
        ret = card[card.index('return `<div class="cond swell"'):]
        assert ret.index("headRow(") < ret.index("${headline}") < ret.index("${box}")
        # Without a tray, the card is as it was: tabs, panes, the source
        # lines, the after-blocks.
        assert "!tray ? `${strip}${panes}${srcLines(source)}${after}`" in card

    def test_the_tray_holds_the_panes_and_starts_closed(self):
        card = self.fn("swellCard")
        assert '<div class="tab-tray" id="${pid("swell-tray")}"${TRAY_OPEN ? "" : " hidden"}>${panes}${after}</div>' in card
        assert 'aria-controls="${pid("swell-tray")}"' in card and 'aria-expanded="${TRAY_OPEN}"' in card
        # Shut on every load; kept across a redraw by the variable alone.
        assert "\nlet TRAY_OPEN = false;\n" in SOURCE
        assert "TRAY_OPEN" not in SOURCE[SOURCE.index("function remember("):][:400]
        assert "runTray(open, 0);" in self.fn("setTrayOpen")

    def test_its_tab_or_the_picked_tab_opens_it(self):
        wire = self.fn("wireSwellTabs")
        # A tap on the picked tab is a tap on a Swell tab too: the charts go
        # to its break (owner's call, 2026-11-30).
        assert ('if (btn && tabId === SWELL_TAB && btn.closest("[data-tabbox]")) '
                '{ setTrayOpen(!TRAY_OPEN); chartsFollow(tabId); }' in wire)
        assert 'const grip = e.target.closest("[data-tray-toggle]");' in wire
        assert "else if (grip) setTrayOpen(!TRAY_OPEN);" in wire
        # A key's click only: a finger's tap is taken on its lift.
        assert "if (grip && performance.now() - TRAY_PULLED_AT < 500) return;" in wire
        assert "  wireTrayPull(strip);\n" in wire

    def test_the_tab_hangs_from_the_boxs_foot_under_the_open_tray(self):
        # Under the panes, not between them and the tabs (owner's call,
        # 2026-11-28), so the tray shuts from its foot as well as its tab.
        card = self.fn("swellCard")
        box = card[card.index('<div class="tabbox" data-tabbox>'):]
        box = box[:box.index("</div>${srcLines(source)}`")]
        assert (box.index('<div class="tabbox-in">') < box.index("${strip}")
                < box.index('<div class="tab-tray" id="${pid("swell-tray")}"') < box.index("\n      </div>\n")
                < box.index('<button type="button" class="tray-toggle"'))
        # The tray's room clips it, and the tab stands outside what it clips.
        assert box.index('<div class="tray-room">') < box.index('<div class="tab-tray"')
        room = SOURCE[SOURCE.index(".tray-room{"):]
        assert "overflow:hidden" in room[:room.index("}")]
        rule = SOURCE[SOURCE.index(".tray-toggle{"):]
        rule = rule[:rule.index("}")]
        assert "position:absolute;z-index:1;left:50%;top:calc(100% - 1px);" in rule
        assert "touch-action:none" in rule
        # The map's controls stay inside the tray's own stacking.
        assert ".tab-tray{isolation:isolate}" in SOURCE

    def test_the_picked_tabs_shadow_falls_on_the_hanging_tab(self):
        """Owner's report, 2026-12-24: with Center or North picked, "you can
        see the tray tab's background sitting on top of their shadow". The
        tabs are over the hanging tab, the tray over both; and what cuts the
        shadow is the tabs' own shape, not a clip on the box."""
        rule = lambda css: SOURCE[SOURCE.index(css):][:SOURCE[SOURCE.index(css):].index("}")]
        layer = lambda css: int(re.search(r"z-index:(\d+)", rule(css)).group(1))
        assert layer("\n.tray-toggle{") < layer("\n.tabbox-in > .subtabs{") < layer("\n.tray-room{")
        assert "overflow" not in rule("\n.tabbox-in{")
        # Down to 16 px under the box between the tab's sides, and nowhere else.
        shape = rule("\n.tabbox-in > .subtabs{").split("clip-path:")[1]
        below = re.findall(r"calc\(50% ([+-]) ([\d.]+)px\) (?:calc\(100% \+ ([\d.]+)px\)|100%)", shape)
        half = {(sign, float(y or 0)): float(x) for sign, x, y in below}
        assert max(y for _, y in half) == 16
        assert all(half[("+", y)] == half[("-", y)] for _, y in half)
        # The tab's drawn edge: its flare from 42 px out to 36, then straight.
        for (_, y), x in half.items():
            t = min(1, max(0, y - .5) / 6) ** .5
            assert abs(x - (36 + 6 * (1 - t) ** 2)) < 0.55, (x, y)

    def test_the_tab_is_the_briefings_upside_down(self):
        """Owner's request, 2026-12-24: "the same flickable/tappable tab tray
        we just built to close the briefing". One shape, two even lines, the
        lines as far in from the tab's outer edge (their report on the mock:
        they sat 2 px too low)."""
        card, brief = self.fn("swellCard"), SOURCE[SOURCE.index('id="brief-tray"'):]
        assert '<span\n        class="brief-tray-lines"><i></i><i></i></span></button>' in card
        up = re.search(r'<path class="edge"\s+d="([^"]+)"', brief).group(1)
        down = re.search(r'<path\s+class="edge" d="([^"]+)"', card).group(1)
        points = lambda d, flip: [
            (float(x), 21 - float(y) if flip else float(y)) for x, y in
            re.findall(r"([\d.]+) ([\d.]+)", re.sub(r"V([\d.]+)", r"L6 \1", re.sub(r"H([\d.]+)", r"L\1 .5", d)))]
        ys = lambda d, flip: sorted({y for _, y in points(d, flip)})
        assert ys(up, False) == ys(down, True)
        outer = lambda css: SOURCE[SOURCE.index(css):][:200]
        assert "top:7px" in outer("\n.brief-tray-lines{")          # its edge at 0-1
        assert "{top:6px" in outer(".tray-toggle .brief-tray-lines{")   # 6-14, its edge at 20-21

    def test_neither_tab_leaves_a_hairline_at_its_base(self):
        """Owner's report, 2026-12-24: the Briefing's tab stood off the card
        "by a pixel or so", with a hairline at its base. Its edge runs into
        the middle of the card's line, and its fill past the line."""
        brief = SOURCE[SOURCE.index('id="brief-tray"'):][:900]
        assert 'd="M0 20.5Q6 20.5 6 14.5V9' in brief and "V14.5Q78 20.5 84 20.5V24H0Z" in brief
        clip = SOURCE[SOURCE.index(".brief-tray-clip{"):]
        clip = clip[:clip.index("}")]
        assert "overflow" not in clip and "calc(50% + 35px) 22px" in clip and "calc(50% - 27px) 23px" in clip
        assert "V0H77V-2H7V0H0Z" in self.fn("swellCard")
        assert '.cond[data-tray-open][data-tab="buoy"] .tray-toggle .fill{fill:var(--card)}' in SOURCE

    def test_a_tap_a_flick_and_a_drag_are_one_slide(self):
        run, pull = self.fn("runTray"), self.fn("wireTrayPull")
        # The Briefing's tray's spring, its measure of a flick, its tap.
        assert "trayWay(0, Math.abs(goal - from), v)" in run
        assert "trayShuts(way * (p.y - p.y0), d.was ? d.pull : d.run, v)" in pull and "< TRAY_TAP_PX" in pull
        assert "if (!TRAY_PULL) holdTray(toggle, true);" in self.fn("setTrayOpen")
        # Only the tray's bottom margin moves: nothing in it is laid out again.
        assert "d.tray.style.marginBottom = `${-shut}px`;" in self.fn("placeTray")
        assert "prefers-reduced-motion: reduce" in run
        # A tap is taken on the lift, turns a slide round, and no click follows.
        assert "if (p.still) {\n      if (!off) setTrayOpen(!TRAY_OPEN);" in pull
        assert 'listen(strip, "touchend"' in pull and "{passive: false}" in pull
        # A redraw ends a drag, and the next touch is not lost to it.
        assert SOURCE[SOURCE.index("function renderBreaks("):].split("\n")[1] == "  endTrayPull();"
        assert "if (P && !P.toggle.isConnected) P = null;" in pull

    def test_the_travelling_number_never_shows_over_the_tabs(self):
        """Owner's calls, 2026-12-05 (shutting) and 2026-12-24 (opening): a
        finger's pace showed it fading in over the tabs. Its holder starts at
        the tray's top edge and clips it both ways."""
        rule = SOURCE[SOURCE.index(".tray-head-clip{"):]
        assert "overflow:hidden" in rule[:rule.index("}")]
        slide = self.fn("slideTrayHead")
        assert "const edge = rim.top + tray.clientTop;" in slide
        assert "wrap.style.top = `${edge - box.top}px`;" in slide
        assert '"clip"' not in slide

    def test_a_maps_plate_is_sized_before_the_tray_is_and_wakes_nothing(self):
        # Sized after, the first opening jumped from 122 to 457 px in mid-slide.
        hold = self.fn("holdTray")
        assert hold.index("swellMapSpace()") < hold.index("const full = ")
        # A map hidden in a shut tray keeps its size, so opening rebuilds none.
        assert "trackResize: false," in SOURCE
        assert "if (!this.map || !w || !h || size === this.mapSize) return;" in SOURCE
        assert "if (open && window.swellMapShow) window.swellMapShow();" in self.fn("landTray")
        assert "if (this.wantPic && !TRAY_PULL) {" in SOURCE
        assert "if (!this.picStale || TRAY_PULL) return;" in SOURCE

    def test_the_pages_carets_point_down_shut_and_up_open(self):
        # Every fold's (owner's call, 2026-11-28; up while closed before); the
        # Swell card's tray has had a tab in its caret's place since
        # 2026-12-24. Drawn up, turned about the middle of its ink, so it
        # sits on the rows a closed caret's ink did; clockwise as it opens.
        assert "M3.5 10 8 5.5 12.5 10" not in self.fn("swellCard")
        assert '.calc-toggle:not([aria-expanded="true"]) svg{transform:rotate(-180deg)}' in SOURCE
        # The Standouts row's (2026-12-23) is drawn down, so it is down shut and
        # turned up open; about the middle of its own ink, 8.25 of 16, too.
        opened = '.so-toggle[aria-expanded="true"] svg{transform:rotate(180deg)}'
        assert '<path d="M4.5 6.5 8 10l3.5-3.5"/>' in SOURCE and SOURCE.count(opened) == 1
        toggle = SOURCE[SOURCE.index(".so-toggle svg{"):]
        assert "width:14px;height:14px" in toggle[:toggle.index("}")]
        assert "transform-origin:7px 7.22px" in toggle[:toggle.index("}")]      # 8, 8.25 at 14/16
        assert 'svg{transform:rotate(180deg)}' not in SOURCE.replace(opened, "").replace(
            ".links .theme svg{transform:rotate(180deg)}", "")
        rule = SOURCE[SOURCE.index(".calc-toggle svg{"):]
        assert "transform-origin:8px 7.75px;" in rule[:rule.index("}")]
        # Every fold's caret is a calc-toggle, and says its state.
        assert SOURCE.count('<path d="M3.5 10 8 5.5 12.5 10"/>') == SOURCE.count('class="calc-toggle"')

    def test_shut_out_of_the_tabs_sight_the_box_ends_in_view(self):
        # With the tabs scrolled under the page's bar (owner's call,
        # 2026-11-28): tapped, its tab stays under the finger; dragged or
        # flicked, it stops under the bar. The page scrolls the rest.
        # tabs in sight: the tab rises all the way, the page stays
        got = self._shut(tabs=122, tapped=True)
        assert (got["run"], got["drop"], got["scrolls"]) == (480.625, 0, [])
        # tapped with them out of sight: the tab stands still, to the quarter
        got = self._shut(tabs=-200, tapped=True)
        assert got["drop"] == 480 and max(abs(y) for y in got["tab"]) <= 0.75
        # dragged or flicked: the tabs end 12 px under the bar (its foot at 66)
        got = self._shut(tabs=-200, tapped=False)
        assert got["drop"] == 278 and -200 + got["drop"] == 66 + 12
        # never past the page's top
        assert self._shut(tabs=-200, tapped=True, scroll=150)["drop"] == 150
        # nor short of what the page gives up at its foot: 1400 - 480.625 px
        # of it left under a 720 px screen scrolled 640
        assert self._shut(tabs=122, tapped=True, scroll=640, height=1400)["drop"] == 440

    def _shut(self, **case):
        """The tray shut from open, 480.625 px of it, a step at a time and
        landed: where the tab went, and every scroll the page made."""
        case = {"scroll": 900, "height": 4000, "tapped": True, **case}
        fns = "\n".join(self.fn(name) for name in ("holdTray", "placeTray", "landTray"))
        shift = SOURCE[SOURCE.index("const trayShift = "):SOURCE.index("function landTray(")]
        js = (
            "const C = " + json.dumps(case) + ", FULL = 480.625, TABS = 56;\n"
            "let TRAY_OPEN = true, TRAY_PULL = null, SWELL_TAB = 'mid', CHAIN = 'now', scrollY = C.scroll;\n"
            "const BUOY_TAB = 'buoy', TRAY_HEAD_PX = 56, innerHeight = 720, window = {}, scrolls = [], fits = [];\n"
            "const PG = {on: true}, none = () => {}, cancelAnimationFrame = none, roseShown = none, trayHeadAt = () => null;\n"
            "const slideTrayHead = none, nearTrayHead = none, endTrayHead = none, titlePlace = none, fcHeadCover = none;\n"
            "const pagerWaitSoon = none, pagerFit = () => fits.push(trayShort());\n"
            "const page = {style: {}}, pagerHold = (el, dy) => { el.style.top = dy == null ? '' : `${dy}px`; };\n"
            "const scrollTo = ({top, behavior}) => { scrolls.push([top, behavior]); scrollY = top; };\n"
            "const off = () => (parseFloat(page.style.top) || 0) + C.scroll - scrollY;\n"
            "const tray = {style: {}, hidden: false, getBoundingClientRect: () => ({height: FULL})};\n"
            "const open = () => (tray.hidden ? 0 : FULL + (parseFloat(tray.style.marginBottom) || 0));\n"
            "const tabs = {getBoundingClientRect: () => ({top: C.tabs + off(), height: TABS})};\n"
            "const card = {toggleAttribute: none};\n"
            "const box = {querySelector: (q) => (q === '.tab-tray' ? tray : tabs), closest: () => card};\n"
            "const toggle = {closest: (q) => (q === '.page' ? page : box), setAttribute: none, classList: {remove: none},\n"
            "  getBoundingClientRect: () => ({top: C.tabs + off() + TABS + open()})};\n"
            "const document = {querySelector: () => ({getBoundingClientRect: () => ({bottom: 66})}),\n"
            "  documentElement: {scrollHeight: C.height}};\n"
            + fns + "\n" + shift +
            "const y = () => toggle.getBoundingClientRect().top, y0 = y(), tab = [], short = [];\n"
            "holdTray(toggle, C.tapped); const d = TRAY_PULL;\n"
            "for (let k = 1; k <= 60; k++) { placeTray(FULL * (1 - k / 60), 0); tab.push(y() - y0); short.push(trayShort()); }\n"
            "const early = scrolls.length; landTray(false);\n"
            "console.log(JSON.stringify({run: d.run, drop: d.drop, tab, landed: y() - y0, early, scrolls, short,\n"
            "  top: page.style.top || '', fits}));"
        )
        return json.loads(_node_run(js))

    def test_shutting_scrolls_the_page_once_as_it_lands(self):
        """Owner's report, 2026-12-24: closing the tray "causes a lot of page
        jumping whether swiping or tapping". It scrolled the page on every
        frame against its own layout, up to 20 times, and what should stand
        still went up and down by up to a pixel."""
        for case in ({"tabs": -200, "tapped": True}, {"tabs": -200, "tapped": False},
                     {"tabs": -200, "tapped": True, "scroll": 150}):
            got = self._shut(**case)
            assert got["early"] == 0 and got["scrolls"] == [[case.get("scroll", 900) - got["drop"], "instant"]]
            # the tab only ever rises, and landing moves nothing
            assert all(b <= a for a, b in zip([0] + got["tab"], got["tab"]))
            assert got["landed"] == got["tab"][-1] == -got["run"]
            assert got["top"] == ""
            # the pager is told what the tray has given up until it lands
            assert got["short"][-1] == 480.625 and got["fits"] == [0]
        for name in ("runTray", "dragTray", "placeTray"):
            assert "scroll" not in self.fn(name).replace("scrolled", "")
        # The page's height, place, title and date line count it meanwhile.
        assert "trayShort() + pagerReach()" in self.fn("pagerFit")
        assert "i === PG.at ? trayShift() || null : " in self.fn("pagerPlace")
        assert "const pageY = () => scrollY - trayShift();" in SOURCE
        assert "i === PG.at ? pageY() : y" in self.fn("titlePlace")
        # The pages moved, or the page redrawn, under it: it lands first.
        assert "endTrayPull(); pagerWaitNow();" in self.fn("pagerMoving")
        assert "  endTrayPull();\n" in self.fn("pagerSwap")
        assert self.fn("show").index("endTrayPull()") < self.fn("show").index("holdPlace()")

    def test_each_tab_carries_its_height(self):
        card = self.fn("swellCard")
        assert "h: tray ? tabHeight(c.hsWindow, c.aged)" in card
        # The Buoys tab: 46232's combined height, the anchor every break's
        # numbers are read from.
        assert "h: tray ? tabHeight(buoy && buoy.hs_m, buoyAged)" in card
        js = (UNITS_JS + "const FT_PER_M = 3.28084;\n" + self.fn("tabHeight")
              + "\nconst out = [tabHeight(1.958), tabHeight(null, ' data-aged-at=\"x\"')];"
              + "\nUNITS = 'imperial'; out.push(tabHeight(1.958));"
              + "\nUNITS = 'metric'; out.push(tabHeight(1.958));"
              + "\nconsole.log(JSON.stringify(out));")
        both, gap, imperial, metric = json.loads(self._node(js))
        # Feet to the tenth, as the headline; metric on a line of its own.
        assert both == '<span class="tab-h">6.4 ft<span class="tab-m unit">(1.96 m)</span></span>'
        assert gap == '<span class="tab-h" data-aged-at="x">—</span>'
        assert imperial == '<span class="tab-h">6.4 ft</span>'
        assert metric == '<span class="tab-h">1.96 m</span>'

    def test_the_map_is_the_trays_width_and_its_caption_the_foot(self):
        css = SOURCE[SOURCE.index("/* THE SWELL CARD'S TABS BOX AND ITS TRAY"):]
        css = css[:css.index(".swell-brief{")]
        assert ".tab-tray .sm-face{margin:0 -11px}" in css
        assert ".tab-tray{display:flex;flex-direction:column;background:var(--card);" in css
        assert "padding:12.9px 11px 0}" in css
        assert ".tab-tray .sm-face:last-child{margin-bottom:0}" in css
        assert ".tab-tray .rose.sea{margin-left:-11px;margin-right:-11px}" in css
        # The buoys' station blocks too (owner's call, 2026-11-27).
        assert ".tab-tray .buoy-info{margin-left:-11px;margin-right:-11px;" in SOURCE

    def test_each_buoys_rose_and_station_block_are_one_plate(self):
        # No card between them, a hairline on the words' 11 px, spaced as
        # the Origin / Charts rule paints (17.3 / 16.2 px at 390; measured
        # 17.2 / 15.8), and the last buoy's block, open, the box's foot
        # (owner's calls, 2026-11-27).
        assert ".tab-tray .rose.sea:has(+ .buoy-info){margin-bottom:-11px}" in SOURCE
        assert ".tab-tray .rose.sea:has(+ .buoy-info) .rose-tray{border-bottom:0;padding-bottom:11.5px}" in SOURCE
        assert "border-top:0;padding-top:12.5px}" in SOURCE
        assert "left:11px;right:11px;\n" in SOURCE
        assert ("border-top:1px solid var(--line)}" in
                SOURCE[SOURCE.index(".tab-tray .rose.sea + .buoy-info::before{"):][:200])
        # The tray's last buoy's plate, open, is the box's foot: Tanner Bank
        # on LIVE, 46232 on Forecast (owner's report, 2026-11-28).
        assert (".tab-tray > :is(.pane.after, #now-swell-pane-buoy:last-child, #fc-swell-pane-buoy:last-child)"
                " > .buoy-fold:last-child:has(> .buoy-info:last-child){margin-bottom:-12px}") in SOURCE
        assert (".tab-tray > :is(.pane.after, #now-swell-pane-buoy:last-child, #fc-swell-pane-buoy:last-child)"
                " > .buoy-fold:last-child > .buoy-info:last-child{border-bottom:0}") in SOURCE

    def test_the_ranges_sparkline_is_112_by_28_where_it_fits(self):
        # Owner's pick, 2026-11-27: drawn at that size (its line and dot as
        # thick as the Briefing's), the Briefing's 64 x 18 beside it for a
        # phone under 361 px or a range that would wrap beside it.
        brief = self.fn("swellBrief")
        assert 'briefSpark(s.spark, s.window_h || 24, {w: 112, h: 28, cls: "big"}) + r.spark' in brief
        fit = self.fn("fitSwellSpark")
        assert 'window.matchMedia("(max-width: 360px)")' in fit
        assert "big.offsetHeight > 1.5 * parseFloat(getComputedStyle(big).lineHeight)" in fit
        assert ".swell-brief .brief-spark.big{width:112px;height:28px}" in SOURCE
        assert ("new MutationObserver(pastCharts(() => fitSwellSpark(strip)))\n"
                "      .observe(strip, {childList: true, subtree: true});") in SOURCE
        assert 'for (const strip of PAGE_CHAINS.map((chain) => pg(chain, "conditions"))) {' in SOURCE
        js = (self.fn("briefSpark") + "\nconst pts = [[0, 1.0], [1800, 1.4], [3600, 1.2]];"
              + "\nconsole.log(JSON.stringify([briefSpark(pts, 1), briefSpark(pts, 1, {w: 112, h: 28, cls: 'big'})]));")
        small, big = json.loads(self._node(js))
        assert small.startswith('<svg class="brief-spark" viewBox="0 0 64 18"')
        assert big.startswith('<svg class="brief-spark big" viewBox="0 0 112 28"')
        # The newest reading at the right end, 3 units in, as the small one.
        assert 'cx="109.0"' in big and 'cx="61.0"' in small

    def test_a_sparkline_can_start_at_an_hour_and_dot_it(self):
        # The Forecast headline's: the 24 h from the picked hour, its dot on
        # that hour; readings outside the window are not drawn.
        js = (self.fn("briefSpark") + "\nconst pts = [[-3600, 9], [0, 1.0], [1800, 1.4], [3600, 1.2], [7200, 9]];"
              + "\nconsole.log(briefSpark(pts, 1, {start: 0, dot: 1800}));")
        svg = self._node(js)
        # Two circles would mean the newest's dot as well; the window's ends
        # are 0 and 1 h, so the dot at half an hour sits halfway across.
        assert svg.count("<circle") == 1 and 'cx="31.0"' in svg
        assert svg.count(",") == 3                     # three readings, one polyline

    FC_CARDS = [
        # 28 Nov 03Z on the run of 27 Nov 15:33Z: Center's one row, peaking
        # at 19.0 s, credited to the 12.7 s buoy train (0); South's 19.0 s
        # row to the 19.0 s one (1). One line a buoy train read "W at 19.0 s"
        # twice; one line a swell reads W at 19.0 s and W at 12.7 s.
        {"id": "coronado_north", "hsWindow": 0.658, "trains": [
            {"hs_m": 0.452, "period_s": 11.9, "from_deg": 215, "swell": 0},
            {"hs_m": 0.358, "period_s": 19.0, "from_deg": 268, "swell": 1}]},
        {"id": "coronado_center", "hsWindow": 0.913, "trains": [
            {"hs_m": 0.912, "period_s": 19.0, "from_deg": 271, "swell": 0}]},
        {"id": "coronado_south", "hsWindow": 1.055, "trains": [
            {"hs_m": 0.772, "period_s": 12.7, "from_deg": 276, "swell": 0},
            {"hs_m": 0.72, "period_s": 19.0, "from_deg": 276, "swell": 1},
            {"hs_m": 0.9, "period_s": 3.1, "from_deg": 270, "local": True}]},
    ]

    def _fc(self, cards, setup=""):
        js = (UNITS_JS + "const FT_PER_M = 3.28084;\n" + SOURCE[SOURCE.index("const feetRange = "):SOURCE.index("\nconst speed = ")] + "\n"
              + self.fn("point") + self.fn("briefSpark") + self.fn("briefSwellRow")
              + "const briefNum = (s) => `<b>${s}</b>`;\n"
              + "const briefWindow = (h) => (h >= 48 ? `${Math.round(h / 24)} d` : `${h} h`);\n"
              + 'const ORDER = ["coronado_north", "coronado_center", "coronado_south"];\n'
              + "const FC_SPARK_H = 24;\nconst fcBeachSpark = () => [[0, 0.5], [10800, 1.1], [21600, 0.8]];\n"
              + SOURCE[SOURCE.index("const fcHeading = "):SOURCE.index("\nfunction fcSwellTrains(")] + "\n"
              + self.fn("fcSwellTrains") + self.fn("fcSwellBrief") + setup
              + f"\nconsole.log(JSON.stringify(fcSwellBrief({{valid_utc: '1970-01-01T00:00:00Z'}}, {json.dumps(cards)})));")
        return json.loads(self._node(js))

    def test_the_forecast_headline_is_the_model_alone(self):
        # The Forecast chain never borrows a measurement (CLAUDE.md, App):
        # nothing from now.json, the Briefing or the other buoys.
        for name in ("fcSwellBrief", "fcSwellTrains", "fcBeachSpark"):
            body = self.fn(name)
            for live in ("BRIEFING", "NOW", "BUOYS", "measured", "coming", "dark"):
                assert live not in body, (name, live)
        assert "cardsForForecast(st)" in self.fn("fcBeachSpark")

    def test_the_forecast_headline_is_one_line_a_swell(self):
        # Owner's call, 2026-11-28 (handoff item 30): one line a swell, not a
        # buoy train -- W at 19.0 s and W at 12.7 s, two lines, as LIVE's
        # `briefing.same_swell` lists them.
        html = self._fc(self.FC_CARDS)
        lines = re.findall(r'<div class="brief-sub">(.*?)</div>', html)
        assert lines == ["<b>W</b> at <b>19.0\u00a0s</b>", "<b>W</b> at <b>12.7\u00a0s</b>"]
        assert "LINE_PERIOD_RATIO = 1.25, LINE_HEADING_DEG = 45;" in SOURCE   # briefing's numbers
        assert "brief-sep" not in html                 # no trend word (owner's pick)
        # The range as the cards show it, the Briefing's rounding: 2.2 /
        # 3.0 / 3.5 ft, the top to the nearest foot; 4.3 / 5.7 / 6.1 a "+"
        # in both units (owner's call, 2026-12-19).
        bare = lambda h: re.sub(r'<span class="dashed">(.*?)</span>(?=\u00a0)',
                                lambda m: re.sub(r"<[^>]+>", "", m.group(1)), h)
        assert "2–4\u00a0ft" in bare(html)
        plus = [{**c, "hsWindow": ft / 3.28084} for c, ft in zip(self.FC_CARDS, (4.3, 5.7, 6.1))]
        assert "4–6+\u00a0ft" in bare(self._fc(plus))
        assert "1.2–1.8+\u00a0m" in bare(self._fc(plus, setup="UNITS = 'metric';"))
        assert '<span class="plus" style="margin-left:0em">+</span></span>\u00a0ft' in self._fc(plus)
        # The window is the 24 h from the hour, its dot on the hour.
        assert "next 24 h" in html and 'class="brief-spark big"' in html
        assert 'cx="1.0"' in html

    def test_the_forecast_lines_are_the_briefings_row_for_row(self):
        # fcSwellTrains and briefing.listed_trains are one rule on two tabs.
        import random

        from forecast import briefing as bf

        rng, cases = random.Random(28), []
        for _ in range(200):
            cards = [{"id": b, "hsWindow": 1.0, "trains": [
                {"hs_m": round(rng.uniform(0.1, 1.5), 3), "from_deg": rng.randint(180, 300),
                 "period_s": rng.choice([7.7, 9.1, 11.1, 12.7, 13.6, 15.4, 16.6, 19.0]),
                 "swell": rng.choice([None, 0, 1, 2])} for _ in range(rng.randint(1, 3))]}
                for b in ("coronado_north", "coronado_center", "coronado_south")]
            cases.append(cards)
        js = (SOURCE[SOURCE.index("const fcHeading = "):SOURCE.index("\nfunction fcSwellTrains(")] + "\n"
              + 'const ORDER = ["coronado_north", "coronado_center", "coronado_south"];\n'
              + self.fn("fcSwellTrains")
              + f"\nconsole.log(JSON.stringify({json.dumps(cases)}.map((c) => fcSwellTrains(c).map((t) => [t.period_s, t.from_deg]))));")
        got = json.loads(self._node(js))
        want = [[[t["period_s"], t["from_deg"]] for t in bf.listed_trains(c)] for c in cases]
        assert got == want

    def test_the_forecast_headline_lists_trains_by_the_briefings_rule(self):
        cards = [
            {"id": "coronado_north", "hsWindow": 0.8, "trains": [
                {"hs_m": 0.8, "period_s": 14.5, "from_deg": 280, "swell": 0},
                {"hs_m": 0.39, "period_s": 16.6, "from_deg": 200, "swell": 1}]},     # under half: unsaid
            {"id": "coronado_south", "hsWindow": 0.7, "trains": [
                {"hs_m": 0.7, "period_s": 13.6, "from_deg": 255, "swell": 0},        # the same buoy train
                {"hs_m": 0.5, "period_s": 4.6, "from_deg": 225, "swell": 2, "wind_sea": True}]},
        ]
        html = self._fc(cards)
        lines = re.findall(r'<div class="brief-sub">(.*?)</div>', html)
        assert lines == ["<b>W</b> at <b>14.5\u00a0s</b>", "<b>SW</b> wind sea at <b>4.6\u00a0s</b>"]
        # Only chop: the biggest break's lead, as the Briefing falls back.
        chop = [{"id": "coronado_center", "hsWindow": 0.3, "trains": [
            {"hs_m": 0.3, "period_s": 3.0, "from_deg": 270, "local": True}]}]
        assert "<b>W</b> at <b>3.0\u00a0s</b>" in self._fc(chop)
        # No heights, no headline.
        assert self._fc([{"id": "coronado_north", "hsWindow": None, "trains": []}]) == ""

    def test_an_open_buoys_plate_is_the_rule_above_the_next_buoy(self):
        # Owner's call, 2026-11-27: the plate's foot lies on the next buoy's
        # rule (measured at 390: 31 and 21 px of card above it before), by the
        # FOLD's own margin, which the slide moves, the plate inside it.
        assert (".tab-tray :is(#now-swell-pane-buoy, #fc-swell-pane-buoy, .pane.after) > .buoy-fold"
                " > .buoy-info:last-child{margin-bottom:0}") in SOURCE
        assert (".tab-tray > :is(#now-swell-pane-buoy,#fc-swell-pane-buoy):has(+ .pane.after) > .buoy-fold:last-child"
                ":has(> .buoy-info:last-child){margin-bottom:-13.5px}") in SOURCE
        assert (".tab-tray .pane.after > .buoy-fold:not(:last-child)"
                ":has(> .buoy-info:last-child){margin-bottom:-13px}") in SOURCE
        assert ".pane hr{border:0;border-top:1px solid var(--line);margin:0;width:100%}" in SOURCE

    def test_nothing_under_a_buoy_moves_when_its_fold_hides(self):
        # A fold is hidden only once its slide ends: spacing keyed to [hidden]
        # moved everything under it in the last frame (owner's report,
        # 2026-11-28: -9.6, +0.9 and +11.9 px on LIVE). The pane's spacing is
        # the shut one; the open fold's margin makes the difference.
        tray_css = SOURCE[SOURCE.index(".tab-tray{display:flex"):SOURCE.index("/* Where the tide is going next.")]
        assert ".buoy-fold[hidden]" not in tray_css
        assert ".buoy-fold:last-child[hidden]" not in tray_css
        assert ":not([hidden])" not in tray_css
        assert "foldEnds(fold)" in self.fn("slideFold")
        assert 'marginBottom: cs.marginBottom' in self.fn("foldEnds")

    def test_the_caret_sits_clear_of_the_tabs(self):
        # With the tray shut the caret's strip sits under the tabs, its
        # hairline the tray's top edge (owner's call, 2026-11-28); before, the
        # caret was balanced against the tab names' ink with no line.
        card = self.fn("swellCard")
        box = card[card.index('<div class="tabbox" data-tabbox>'):]
        assert box.index("${strip}") < box.index('class="tray-toggle"')

    def test_each_tab_is_centred_by_its_ink(self):
        # Line boxes put the caps' empty leading under them: 12.3 / 8.9 px
        # of tab above and below the ink (12.3 / 6.2 in Both); now 10.3 /
        # 10.9 and 9.3 / 9.1, pixel-snapped at 2x (owner's call, 2026-11-27).
        assert "gap:1px;padding:4.6px 2px 6.4px}" in SOURCE
        assert ".tabbox .subtabs button:has(.tab-m){padding:2.95px 2px 8.05px}" in SOURCE

    def test_the_trays_first_ink_sits_in_the_cards_rhythm(self):
        # About 17.5 px under the tray's edge (17.3 / 17.4 / 17.3 measured on
        # a break, in Both, on the Buoys tab), as round the box (owner's
        # call, 2026-11-27; it was 12.6 on a break).
        assert "padding:12.9px 11px 0}" in SOURCE[SOURCE.index(".tab-tray{display:flex;"):][:200]

    def test_a_buoys_fold_spans_the_tray_so_its_slide_never_clips_it(self):
        # `.fold-moving` clips a sliding fold; a rose reaching past the fold
        # showed its sides only once the slide ended (owner's report).
        assert ".fold-moving{overflow:hidden;box-sizing:border-box}" in SOURCE
        assert ".tab-tray .buoy-fold{margin-left:-11px;margin-right:-11px;padding-left:11px;padding-right:11px}" in SOURCE

    def test_the_picked_tab_drops_its_height_while_the_tray_is_open(self):
        # The name slides to the tab's middle (by its ink: 19.8 / 19.9 and
        # 26.3 / 26.6 px of tab above and below it open) and the height slides
        # WITH it as it fades, so the 1 px between them holds on every frame
        # (owner's calls, 2026-11-27: a fade alone left the height under the
        # name, which the fold's ease moves 40% of its way in 10 ms).
        assert ".tabbox .subtabs button{overflow:hidden;--tab-shift:9.4px}" in SOURCE
        assert ".tabbox .subtabs button:has(.tab-m){--tab-shift:17.15px}" in SOURCE
        assert ('.cond[data-tray-open] .tabbox .subtabs button[aria-selected="true"] :is(.tab-name,.tab-h)'
                "{transform:translateY(var(--tab-shift))}") in SOURCE
        rule = SOURCE[SOURCE.index('.cond[data-tray-open] .tabbox .subtabs button[aria-selected="true"] .tab-h{opacity:0;'):]
        rule = rule[:rule.index("}\n")]
        assert "opacity:0;" in rule and "transition:opacity .12s linear,transform .24s cubic-bezier(.05,.7,.1,1)" in rule
        # The fold's own timing: 240 ms on its ease.
        assert ".tabbox .tab-h{transition:opacity .24s linear,transform .24s cubic-bezier(.05,.7,.1,1)}" in SOURCE
        assert 'const FOLD_SLIDE = {ms: 240, ease: "cubic-bezier(.05,.7,.1,1)"};' in SOURCE

    def test_a_tab_names_o_and_u_stand_a_little_apart(self):
        # Barlow Condensed sets O and U as close as its straight letters and
        # SOUTH and BUOYS read squeezed (owner's calls, 2026-11-27, replacing
        # a 6% scale of the picked name): 0.05 em more before one, 0.04 after
        # (0.06 each side, then 0.05, read loose), 0.04 em between an O and a
        # U side by side (0.03 read tight); then CENTER's EN and BUOYS' YS
        # opened 0.01 em and its OY closed 0.02 (`TAB_KERN`).
        assert "scale(1.06)" not in SOURCE
        assert ":is(.tabbox,.offbox) .tab-ou{margin:0 .04em 0 .05em}" in SOURCE
        assert ":is(.tabbox,.offbox) .tab-ou + .tab-ou{margin-left:0}" in SOURCE
        assert "const TAB_KERN = {EN: 0.01, YS: 0.01, OY: -0.02};" in SOURCE
        assert "${tabLetters(tab.title)}" in self.fn("swellCard")
        start = SOURCE.index("const TAB_KERN = ")
        js = SOURCE[start:SOURCE.index('}).join("");', start) + 12] + (
            "\nconsole.log(JSON.stringify(['South', 'Center', 'North', 'Buoys'].map(tabLetters)));")
        got = json.loads(self._node(js))
        assert got == [
            'S<span class="tab-ou">o</span><span class="tab-ou">u</span>th',
            'Ce<span style="margin-left:0.01em">n</span>ter',
            'N<span class="tab-ou">o</span>rth',
            'B<span class="tab-ou">u</span><span class="tab-ou">o</span>'
            '<span style="margin-left:-0.02em">y</span><span style="margin-left:0.01em">s</span>',
        ]

    def test_the_buoys_tab_keeps_the_trays_rhythm(self):
        # 17.5 px painted above and below each buoy's name and under its
        # height line (owner's call, 2026-11-27), 16.9-17.9 measured at 2x
        # but for one 18.5 a device pixel of snapping.
        for rule in (".tab-tray .pane.after > hr + .chead{margin-top:2.5px}",
                     ".tab-tray .pane > .chead:has(> .buoy-name) + .val-line{margin-top:-1px}",
                     ".tab-tray .pane > .val-line + .buoy-fold{margin-top:-6.5px}",
                     ".tab-tray .pane.after > .buoy-fold + hr{margin-top:1px}",
                     ".tab-tray > :is(.pane.after, #now-swell-pane-buoy:last-child, #fc-swell-pane-buoy:last-child)"
                     "{padding-bottom:12px}",
                     ".tab-tray > :is(#now-swell-pane-buoy,#fc-swell-pane-buoy):has(+ .pane.after){padding-bottom:1.5px}"):
            assert rule in SOURCE, rule

    def test_46232s_pills_leave_the_title_row_only_while_the_tray_is_open(self):
        assert ('.cond.swell[data-buoy-pills][data-tab="buoy"][data-tray-open] > .chead > :not(.lbl){display:none}'
                in SOURCE)
        assert '.cond.swell[data-buoy-pills][data-tab="buoy"]:not(:has(> .tabbox)) > .chead > :not(.lbl),' in SOURCE
        assert '${tray && TRAY_OPEN ? " data-tray-open" : ""}>' in self.fn("swellCard")
        # As the tray starts to open or shut (owner's call, 2026-11-27).
        run = self.fn("runTray")
        assert run.index('d.card.toggleAttribute("data-tray-open", open);') < run.index("const step = ")

    def test_the_box_sits_as_far_from_its_neighbours_as_the_range_from_the_title(self):
        # Since 2026-12-20 (owner's settings from the spacing mock; 18.5
        # since 2026-12-18): 20 px painted from the headline's last ink to
        # the box on both tabs (8 px card gap + 5.5; the ruler leaves
        # descenders out, so Forecast's line needs no margin of its own),
        # 6.5 under every box, and 15 more here for the tab that hangs there.
        assert ".swell-brief{margin-bottom:5.5px}" in SOURCE
        assert ".swell-brief.fc{" not in SOURCE
        assert ".tabbox{margin-bottom:21.5px}" in SOURCE
        assert ".cond.swell{gap:8px}" in SOURCE


class TestTheDateLineIsHeldUnderTheTabBar:
    """The Forecast tab's date line, from the tab bar's bottom edge to the
    Week card's top edge, is one paper panel held under the fixed bar
    (owner's request and calls, 2026-12-11, from two rounds of a mock;
    app_surface.md). Measured in Chromium at 360-1300 px: at rest every
    element where it was; scrolled, the date line still; 0 px from the
    Forecast page on every frame of a tab tap or a swipe."""

    def test_the_panel_holds_everything_between_the_bar_and_the_week_card(self):
        page = SOURCE[SOURCE.index('id="fc-page"'):SOURCE.index('<section id="fc-panel">')]
        order = ['id="fc-slot"', 'id="fc-head"', 'id="fc-head-in"', 'id="seek"', 'id="fc-alerts"']
        at = [page.index(x) for x in order]
        assert at == sorted(at)
        head = page[:page.index("</div></div></div>")]
        assert 'id="fc-warnings"' not in head and 'id="fc-stale"' not in head

    def test_the_build_notes_and_stale_line_sit_under_the_date_line_and_scroll_away(self):
        # The banner ("... using its swell partitions.") and the stale line
        # were held in the panel with the tabs; they sit under it, in the page,
        # banner first, before the cards (owner's requests, 2026-12-16).
        page = SOURCE[SOURCE.index('id="fc-page"'):SOURCE.index('<section id="fc-panel">')]
        head_end = page.index("</div></div></div>")
        assert (page.index('id="fc-alerts"') < head_end
                < page.index('id="fc-warnings"') < page.index('id="fc-stale"'))

    def test_its_bottom_corners_are_the_bars_and_it_stands_behind_the_bar(self):
        rule = SOURCE[SOURCE.index(':root:not([data-layout="console"]) .fc-head{'):]
        rule = rule[:rule.index("}") + 1]
        assert "border-radius:0 0 var(--r) var(--r)" in rule
        # One radius behind the bar, so its rounded bottom corners stand on paper.
        assert "top:calc(18px + env(safe-area-inset-top,0px) + var(--tabs-h) - var(--r))" in rule
        assert "padding:calc(18px + var(--r)) 0 18px" in rule
        assert "z-index:19" in rule      # under the bar's 20, over every card's own
        assert ":root[data-layout=\"console\"] :is(.fc-slot,.fc-head,.fc-head-in){display:contents}" in SOURCE

    def test_its_foot_fades_at_rest_and_fills_in_over_six_pixels_of_scroll(self):
        # The Week card's glow reaches 6 px above it (10 px dark): a 12 px fade
        # shows it within 2 levels of the page without the panel. Opaque over
        # 6 px of scroll (owner's call; 12 felt slow).
        assert ":root{--fc-fade:12px}" in SOURCE
        assert "background:linear-gradient(var(--paper) calc(100% - var(--fc-fade)),transparent)" in SOURCE
        assert "const FC_COVER_PX = 6;" in SOURCE
        got = self._run("const out = [];\n"
                        "for (const y of [0, 26, 29, 32, 66]) { scrollY = y; fcHeadCover(); out.push(+els['fc-head']['--fc-cover']); }\n"
                        "PG.on = true; PG.at = 0; PG.mem = [500, 29]; scrollY = 500; fcHeadCover(); out.push(+els['fc-head']['--fc-cover']);\n"
                        "console.log(JSON.stringify(out));")
        # From where the title is gone and the bar stops (26 px), since nothing
        # slides under the panel before that. Last: LIVE in view, Forecast's own place.
        assert got == [0, 0, 0.5, 1, 1, 0.5]

    def test_scrolled_an_outline_attaches_it_to_the_bar(self):
        # Owner's pick, 2026-12-15 ("A" of five, following the scroll): the
        # bar's line colour round the panel's sides and foot, its top behind
        # the bar; the bar's bottom corners square off with it.
        rule = SOURCE[SOURCE.index(':root:not([data-layout="console"]) .fc-head::before{'):]
        rule = rule[:rule.index("}") + 1]
        for part in ("border:1px solid var(--line)", "border-top:0", "inset:0",
                     "border-radius:0 0 var(--r) var(--r)", "opacity:var(--fc-att,0)"):
            assert part in rule
        assert "border-bottom-left-radius:calc(var(--r) * (1 - var(--bar-att,0)))" in SOURCE
        assert "const FC_ATTACH_PX = 24;" in SOURCE
        got = self._run("els['fc-head'].dataset.mode = 'fixed'; const out = [];\n"
                        "for (const y of [0, 26, 32, 38, 50, 300]) { scrollY = y; fcHeadCover();"
                        " out.push([+els['fc-head']['--fc-att'], +barVars['--bar-att']]); }\n"
                        "console.log(JSON.stringify(out));")
        assert got == [[0, 0], [0, 0], [0.25, 0.25], [0.5, 0.5], [1, 1], [1, 1]]

    def test_the_bar_lets_go_when_the_page_carries_the_panel(self):
        # In its page the panel keeps its outline as it left; the bar's
        # corners round again, eased (a jump the finger did not lead).
        got = self._run("els['fc-head'].dataset.mode = 'fixed'; scrollY = 300; fcHeadCover();\n"
                        "const ease0 = rootClass.has('bar-ease'); rootClass.clear();\n"
                        "els['fc-head'].dataset.mode = 'page'; fcHeadCover();\n"
                        "console.log(JSON.stringify([ease0, +els['fc-head']['--fc-att'], +barVars['--bar-att'],"
                        " rootClass.has('bar-ease')]));")
        assert got == [True, 1, 0, True]

    def test_without_a_pager_nothing_attaches(self):
        got = self._run("els['fc-head'].dataset.mode = 'static'; scrollY = 300; fcHeadCover();\n"
                        "console.log(JSON.stringify([+els['fc-head']['--fc-att'], +barVars['--bar-att']]));")
        assert got == [0, 0]
        assert ':root:not([data-layout="console"]) .fc-head[data-mode="static"]::before{display:none}' in SOURCE

    def test_it_is_fixed_only_while_forecast_is_in_view_and_still(self):
        got = self._run("const out = [fcHeadMode()]; PG.on = true;\n"
                        "out.push(fcHeadMode()); paging = true; out.push(fcHeadMode()); paging = false;\n"
                        "PG.run = {}; out.push(fcHeadMode()); PG.run = null;\n"
                        "PG.at = 0; out.push(fcHeadMode()); console.log(JSON.stringify(out));")
        assert got == ["static", "fixed", "page", "page", "page"]

    def test_scrolled_the_cards_stay_and_at_the_top_they_move_with_its_edge(self):
        # Owner's report, 2026-12-11: scrolled, an alert opening pushed the
        # Week card down. Held by the first card's place, target to target.
        script = ("els['fc-head'].dataset.mode = 'fixed'; const out = [];\n"
                  "for (const y of [0, 150]) { scrollY = y; scrolled = 0; els['fc-slot'].style.height = '24px'; fcHeadFit();"
                  " out.push([els['fc-slot'].style.height, scrolled]); }\n"
                  "console.log(JSON.stringify(out));")
        assert self._run(script) == [["87px", 0], ["87px", 63]]

    def test_the_top_of_the_page_lasts_until_the_title_has_gone(self):
        # In the title's 26 px the bar moves with the scroll, so a scroll that
        # held the cards took the bar up 16 px as an alert opened (2026-12-24).
        script = ("els['fc-head'].dataset.mode = 'fixed'; const out = [];\n"
                  "for (const y of [10, 26, 27]) { scrollY = y; scrolled = 0; els['fc-slot'].style.height = '24px'; fcHeadFit();"
                  " out.push(scrolled); }\n"
                  # Shutting, 63 px shorter: back to where the title has just gone, no further.
                  "scrollY = 40; scrolled = 0; els['fc-slot'].style.height = '150px'; fcHeadFit(); out.push(scrolled);\n"
                  "console.log(JSON.stringify(out));")
        assert self._run(script) == [0, 0, 63, -14]
        assert "y0: scrollY > TITLE_ROOM ? y0 : null" in SOURCE

    def test_under_a_finger_the_cards_are_held_where_the_pull_began(self):
        # Held from frame to frame, what each scroll rounded off added up to
        # 4 px over a pull there and back (2026-12-24).
        script = ("els['fc-head'].dataset.mode = 'fixed'; scrollY = 150; els['fc-slot'].style.height = '24px';\n"
                  "const at = els['fc-panel'].getBoundingClientRect().top; FC_PULL = {y0: at - 3}; fcHeadFit();\n"
                  "console.log(JSON.stringify([scrolled]));")
        assert self._run(script) == [66]

    def test_a_taps_slide_makes_up_what_each_scroll_rounds_off(self):
        # The document scrolls by whole pixels. Left from frame to frame, the
        # rest came to 1.5 px on the stack with the tab's 8 px in the fold
        # (2026-12-24). A scroll begun in the middle is the reader's and stays;
        # the slide over, nothing is owed.
        script = ("els['fc-head'].dataset.mode = 'fixed'; scrollY = 150; els['fc-slot'].style.height = '24px';\n"
                  "let tall = 24; els['fc-head-in'].getBoundingClientRect = () => ({height: tall});\n"
                  "const top = () => els['fc-panel'].getBoundingClientRect().top, was = top(), out = [];\n"
                  "scrollBy = (x, y) => { scrolled += Math.round(y); };\n"
                  "FOLD_MOVES.set(els['fc-alerts'], {});\n"
                  "for (let i = 1; i <= 10; i++) { tall += .4; fcHeadFit(); out.push(Math.abs(top() - was)); }\n"
                  "const worst = Math.max(...out); scrolled += 30; tall += .4; fcHeadFit();\n"
                  "const kept = Math.abs(top() - was + 30); FOLD_MOVES.clear(); fcHeadFit();\n"
                  "console.log(JSON.stringify([worst <= .5, kept <= .5, FC_OFF]));")
        assert self._run(script) == [True, True, 0]

    def test_no_scroll_ever_draws_the_week_cards_tab_over_the_panel(self):
        # Owner's report, 2026-12-24: on a fast scroll the tab showed over the
        # alerts, the date line and the tabs. Script moved it under the panel,
        # and script hears of a scroll late. So nothing about where it is drawn
        # is script's: it is under the panel always, by the Briefing's z-index,
        # and the browser fills the panel's clear foot in with the scroll.
        assert "\n.fc-tray{top:-26px;height:35px}\n" in SOURCE
        assert not re.search(r"\.fc-tray[^{}\n]*\{[^}]*z-index", SOURCE) and 'classList.toggle("under"' not in SOURCE
        z = lambda sel: int(re.search(re.escape(sel) + r"\{[^}]*?z-index:(\d+)", SOURCE).group(1))
        assert z("\n.brief-tray") == 1 < z(':root:not([data-layout="console"]) .fc-head') == 19
        assert "@keyframes fc-fill{from{opacity:0}to{opacity:1}}" in SOURCE
        fill = SOURCE[SOURCE.index(":root.ttl-run #fc-page.tabbed .fc-head"):][:220]
        assert '[data-mode="fixed"]::after{animation:fc-fill 1s linear both;' in fill
        px = lambda name: int(re.search(name + r" = (\d+);", SOURCE).group(1))
        a = px("const TITLE_ROOM")
        assert f"animation-timeline:scroll(root block);animation-range:{a}px {a + px('const FC_COVER_PX')}px}}" in fill

    def test_the_panels_foot_lets_a_finger_through_to_the_tab_at_the_top_only(self):
        # What script does set, late or not, is only what a touch lands on.
        # Not with a note between: the tab is then clear of the panel, and the
        # foot is part of where the alerts' swipe is heard.
        assert ("#fc-page.tabbed .fc-slot:has(+ [hidden] + [hidden]) .fc-head:not(.down){pointer-events:none}\n"
                "#fc-page.tabbed .fc-head-in{pointer-events:auto}") in SOURCE
        after = SOURCE[SOURCE.index('id="fc-slot"'):SOURCE.index('<section id="fc-panel">')]
        assert re.findall(r'<p class="\w+" id="([\w-]+)"', after) == ["fc-warnings", "fc-stale"]
        got = self._run("els['fc-head'].dataset.mode = 'fixed'; const out = [];\n"
                        "for (const y of [0, 26, 27, 300]) { scrollY = y; fcHeadCover(); out.push(els['fc-head'].down); }\n"
                        "console.log(JSON.stringify(out));")
        assert got == [False, False, True, True]

    def _run(self, script):
        node = shutil.which("node")
        if node is None:
            pytest.skip("node is not available")
        start = SOURCE.index("const FC_COVER_PX = 6;")
        code = SOURCE[start:SOURCE.index("function fcHeadSync() {", start)]
        prelude = (
            "let scrollY = 0, paging = false, scrolled = 0, FC_PULL = null;\n"
            "const trayShift = () => 0;\n"
            "const FOLD_MOVES = new Map();\n"
            "const PAGE_CHAINS = ['now', 'fc'];\n"
            "const PG = {on: false, at: 1, mem: [0, 0], run: null};\n"
            "const pagerOff = () => 0; let scrollBy = (x, y) => { scrolled += y; };\n"
            "const barVars = {}, rootClass = new Set(), window = {};\n"
            # The bar's corners are set on the bar: the root has no `style`
            # here, so restyling the whole page at every scroll would throw.
            "const bar = {style: {setProperty(k, v) { barVars[k] = v; }, getPropertyValue: (k) => barVars[k] || ''}};\n"
            "const document = {querySelector: () => bar, documentElement: {\n"
            "  classList: {contains: (c) => c === 'paging' ? paging : rootClass.has(c),\n"
            "              add: (c) => rootClass.add(c), remove: (c) => rootClass.delete(c)}}};\n"
            "const setTimeout = () => 0, clearTimeout = () => {};\n"
            "const els = {\n"
            "  'fc-head': {dataset: {}, style: {setProperty(k, v) { els['fc-head'][k] = v; }},\n"
            "              classList: {toggle(c, on) { els['fc-head'][c] = on; }}},\n"
            "  'fc-slot': {style: {}, classList: {toggle() {}}},\n"
            "  'fc-alerts': {},\n"
            "  // The alert line opened: the panel holds 87 px where its slot keeps 24.\n"
            "  'fc-head-in': {getBoundingClientRect: () => ({height: 87})},\n"
            "  // The first card sits under the slot: it moves down with the slot's\n"
            "  // height and up with the document's scroll.\n"
            "  'fc-panel': {getBoundingClientRect: () => ({top: 100 + parseFloat(els['fc-slot'].style.height)"
            " - scrolled})},\n"
            "};\n"
            "const $ = (id) => els[id];\n"
        )
        out = subprocess.run([node, "-e", prelude + code + script],
                             capture_output=True, text=True, check=True).stdout
        return json.loads(out)


class TestTheTitle:
    """"Coronado Beach" over the tab bar (owner's pick, 2026-12-24: "K" of
    eleven in the mock "Nado Waves mock: title over the tabs"): the card
    titles' lettering at 17 px, centred, scrolling away with the page; the bar
    and the date line under it move up into its room, then stay.
    app_surface.md, "The title"."""

    def test_it_is_the_card_titles_lettering_at_17_px(self):
        rule = SOURCE[SOURCE.index("\n.ttl{"):]
        rule = rule[:rule.index("}")]
        for part in ('font-family:"Barlow Condensed",Archivo,sans-serif', "font-weight:700", "font-size:17px",
                     "text-transform:uppercase", "letter-spacing:.1em", "text-align:center", "color:var(--ink)"):
            assert part in rule
        assert SOURCE.index('id="ttl"') < SOURCE.index('<nav class="tabs"')

    def test_its_room_is_written_once_in_each_language(self):
        # 12 px of capitals and 14 to the bar, under the 18 the bar had over it.
        assert ":root{--ttl-h:12px;--ttl-d:26px}" in SOURCE
        assert "const TITLE_ROOM = 26;" in SOURCE
        assert ("  padding-top:calc(18px + env(safe-area-inset-top,0px) + var(--ttl-d) + var(--tabs-h) + 18px)}") in SOURCE

    def _run(self, script, css=False):
        """`css`: a browser that can tie an animation to the scroll itself;
        without, script places them at every scroll, as in an older Safari."""
        start = SOURCE.index("const clamp01 = ")
        code = SOURCE[start:SOURCE.index("function fcHeadCover() {", start)]
        prelude = (
            "let scrollY = 0, LAYOUT = 'phone';\n"
            "let SHIFT = 0; const trayShift = () => SHIFT, pageY = () => scrollY - SHIFT;\n"
            "const paged = () => LAYOUT !== 'console', pagerW = () => 400;\n"
            "const PG = {on: true, at: 0, mem: [0, 0]};\n"
            "const el = () => ({style: {}, dataset: {mode: 'fixed'}});\n"
            "const els = {bar: el(), ttl: el(), 'fc-head': el(), pager: {scrollLeft: 0}};\n"
            "const document = {querySelector: () => els.bar}, $ = (id) => els[id];\n"
            "const px = (id) => +(/-?[\\d.]+/.exec(els[id].style.transform || '0')[0]);\n"
            "const rootClass = new Set(), frames = [], timers = []; let now = 1000, moving = false;\n"
            "document.documentElement = {classList: {contains: (c) => rootClass.has(c), add: (c) => rootClass.add(c), remove: (c) => rootClass.delete(c)}};\n"
            "const performance = {now: () => now}, pagesMoving = () => moving, pagerOff = () => Math.abs(els.pager.scrollLeft - PG.at * 400);\n"
            "const requestAnimationFrame = (f) => frames.push(f), cancelAnimationFrame = () => { frames.length = 0; };\n"
            "const setTimeout = (f, ms) => timers.push([f, ms]);\n"
            "const frame = () => frames.splice(0).forEach((f) => f());\n"
            + ("const CSS = {supports: () => true}, window = {CSS};\n" if css else "const window = {};\n") +
            "const at = () => { titlePlace(); return [px('ttl'), px('bar'), px('fc-head')]; };\n"
        )
        return json.loads(_node_run(prelude + code + script))

    def test_it_scrolls_away_and_the_bar_stops_where_it_stood_without_it(self):
        got = self._run("console.log(JSON.stringify([-40, 0, 10, 26, 60, 900].map((y) => { scrollY = y; return at(); })));")
        assert got == [[0, 26, 26], [0, 26, 26], [-10, 16, 16], [-26, 0, 0], [-60, 0, 0], [-100, 0, 0]]

    def test_between_the_tabs_it_goes_from_ones_place_to_the_others(self):
        # LIVE scrolled away, Forecast at its top: half way across, half way
        # down; landed (the document's scroll now Forecast's), nothing moves.
        got = self._run("scrollY = 900; const out = [at()]; els['fc-head'].dataset.mode = 'page';\n"
                        "for (const x of [200, 400]) { els.pager.scrollLeft = x; out.push(at()); }\n"
                        "PG.mem = [900, 0]; PG.at = 1; scrollY = 0; els['fc-head'].dataset.mode = 'fixed'; out.push(at());\n"
                        "console.log(JSON.stringify(out));")
        assert got == [[-100, 0, 0], [-50, 13, 0], [0, 26, 0], [0, 26, 26]]

    def test_a_scroll_the_page_makes_itself_glides(self):
        # The Briefing shut from down the page lands at the top: the title and
        # the bar came down 26 px in one frame (2026-12-24).
        glide = ("const stillMotion = () => STILL, moves = [];\n"
                 "for (const k of ['bar', 'ttl']) els[k].animate = (f, o) => moves.push([k, ...f.map((x) => x.transform), o.duration]);\n"
                 "scrollY = 300; at(); scrollY = 0; titleGlide(); const end = [px('ttl'), px('bar')]; titleGlide();\n"
                 "console.log(JSON.stringify([end, moves]));")
        assert self._run("const STILL = false;" + glide) == [[0, 26], [
            ["bar", "translateY(0px)", "translateY(26px)", 220], ["ttl", "translateY(-26px)", "translateY(0px)", 220]]]
        assert self._run("const STILL = true;" + glide) == [[0, 26], []]
        land = SOURCE[SOURCE.index("function landBriefTray() {"):]
        assert "titleGlide();" in land[:land.index("\n}\n")]

    def test_at_rest_the_scroll_itself_moves_them(self):
        # Owner's report, 2026-12-24: moved by script they were a frame behind
        # the page all through a scroll. The browser's ways are `titlePlace`'s.
        assert "@keyframes ttl-bar{from{transform:translateY(26px)}to{transform:translateY(0px)}}" in SOURCE
        assert "@keyframes ttl-away{from{transform:translateY(0px)}to{transform:translateY(-100px)}}" in SOURCE
        assert "const TITLE_GONE = 100;" in SOURCE
        rules = SOURCE[SOURCE.index("@supports (animation-timeline:scroll()){"):]
        rules = rules[:rules.index("\n}\n")]
        assert ':root.ttl-run .wrap > nav.tabs,:root.ttl-run .fc-head[data-mode="fixed"]{animation:ttl-bar 1s linear both;' in rules
        assert ":root.ttl-run .wrap > .ttl{animation:ttl-away 1s linear both;" in rules
        assert rules.count("animation-timeline:scroll(root block)") == 3   # the third: the Week card's tab's (`fc-fill`)
        assert "animation-range:0px 26px" in rules and "animation-range:0px 100px" in rules

    def test_the_browser_takes_them_two_frames_after_they_come_to_rest(self):
        # Until then script has them where they stand, so the hand-over is
        # still; then script writes nothing more, but knows where the bar is.
        got = self._run("const out = [at(), rootClass.size]; frame(); out.push(rootClass.size); frame(); out.push(rootClass.has('ttl-run'));\n"
                        "scrollY = 10; out.push(at(), BAR_DOWN); console.log(JSON.stringify(out));", css=True)
        assert got == [[0, 26, 26], 0, 0, True, [0, 26, 26], 16]

    def test_it_lets_go_as_the_pages_move_and_never_mid_swipe(self):
        got = self._run("scrollY = 10; at(); frame(); frame(); moving = true; const out = [at(), rootClass.size]; frame(); frame(); out.push(rootClass.size);\n"
                        # Moved sideways before the second frame: never taken.
                        "moving = false; at(); frame(); els.pager.scrollLeft = 200; frame(); out.push(rootClass.size);\n"
                        "console.log(JSON.stringify(out));", css=True)
        assert got == [[-10, 16, 16], 0, 0, 0]

    def test_a_tray_shutting_has_script_move_them(self):
        # The page comes down without a scroll while the Swell card's tray
        # shuts, so the browser would leave them until it lands and then jump
        # them down. Script brings them; landed, the shift is the scroll, and
        # they are given back two frames on without moving.
        got = self._run("scrollY = 300; at(); frame(); frame(); const out = [rootClass.size];\n"
                        "for (SHIFT of [150, 290]) out.push([at(), rootClass.size]);\n"
                        "frame(); frame(); out.push(rootClass.size); scrollY = 0; SHIFT = 0; out.push([at(), rootClass.size]);\n"
                        "frame(); frame(); out.push(rootClass.size); console.log(JSON.stringify(out));", css=True)
        assert got == [1, [[-100, 0, 0], 0], [[-10, 16, 16], 0], 0, [[0, 26, 26], 0], 1]

    def test_a_panel_put_in_its_page_keeps_no_place_of_the_bars(self):
        got = self._run("at(); frame(); frame(); els['fc-head'].dataset.mode = 'page'; console.log(JSON.stringify([at()[2], rootClass.has('ttl-run')]));", css=True)
        assert got == [0, True]

    def test_a_glide_has_them_until_it_ends(self):
        got = self._run("const stillMotion = () => false, moves = []; for (const k of ['bar', 'ttl']) els[k].animate = (f) => moves.push(f.map((x) => x.transform));\n"
                        "scrollY = 300; at(); frame(); frame(); const out = [rootClass.size]; scrollY = 0; titleGlide(); out.push(rootClass.size, moves);\n"
                        "frame(); frame(); out.push(rootClass.size); now += timers[0][1]; timers[0][0](); frame(); frame(); out.push(rootClass.size);\n"
                        "console.log(JSON.stringify(out));", css=True)
        assert got == [1, 0, [["translateY(0px)", "translateY(26px)"], ["translateY(-26px)", "translateY(0px)"]], 0, 1]

    def test_an_older_browser_is_left_to_the_script(self):
        got = self._run("at(); frame(); frame(); scrollY = 10; console.log(JSON.stringify([at(), rootClass.size]));")
        assert got == [[-10, 16, 16], 0]

    def test_the_console_holds_nothing(self):
        got = self._run("scrollY = 10; const a = at(); LAYOUT = 'console'; console.log(JSON.stringify([a, at()]));")
        assert got == [[-10, 16, 16], [0, 0, 0]]


class TestTheTitlesSwell:
    """A crest draws the letters of "Coronado Beach" up from their feet every
    minute and on a tap (owner's pick of six, 2026-12-30: "Rising, plain,
    slower"). app_surface.md, "A swell rises through the title". The wave
    first there is kept, playing, in docs/design/parked/title_wave.html."""

    def _run(self, script, still="false"):
        start = SOURCE.index("const TITLE_SWELL = {")
        code = SOURCE[start:SOURCE.index("TitleSwell.next();", start)]
        prelude = (
            f"const stillMotion = () => {still}; let now = 0, top = 18, moving = false, timer = null, moves = [], ends = [];\n"
            "const performance = {now: () => now}, pagesMoving = () => moving;\n"
            "const setTimeout = (f, ms) => (timer = {f, at: now + ms}), clearTimeout = () => { timer = null; };\n"
            "const on = {}, addEventListener = (t, f) => { on[t] = f; }, document = {hidden: false, addEventListener};\n"
            "const letter = (i) => ({getBoundingClientRect: () => ({left: i * 10, width: 8}),"
            " animate: (f, o) => { moves.push([f, o]); return {finished: new Promise((ok) => ends.push(ok))}; }});\n"
            "const tap = {addEventListener: (t, f) => { on.tap = f; }};\n"
            "const h1 = {querySelectorAll: () => [0, 1, 2].map(letter), querySelector: () => tap, getBoundingClientRect: () => ({top})};\n"
            "const $ = (id) => id === 'ttl' ? h1 : {addEventListener: (t, f) => { on.pager = f; }};\n"
            # Time runs to `t`, each timer on its way heard.
            "const to = (t) => { while (timer && timer.at <= t) { const f = timer.f; now = timer.at; timer = null; f(); } now = t; };\n"
            "const plays = () => moves.length / 3;\n"
            "const land = async () => { ends.splice(0).forEach((f) => f()); for (let i = 0; i < 5; i++) await null; };\n"
        )
        return json.loads(_node_run(prelude + code + "(async () => {" + script + "})();"))

    def test_the_title_is_the_button_44_px_tall_and_reads_as_one_name(self):
        h1 = SOURCE[SOURCE.index('<h1 class="ttl"'):]
        h1 = h1[:h1.index("</h1>")]
        assert 'aria-label="Coronado Beach"><span aria-hidden="true">' in h1
        assert "".join(re.findall(r'<span class="ttl-l[^>]*>(.)</span>', h1)) == "Coronado Beach"
        # 18 over the title's 12, and the 14 down to the bar.
        assert '.ttl-tap::after{content:"";position:absolute;inset:-18px 0 -14px;' in SOURCE

    def test_its_letters_stand_where_the_words_did(self):
        # A box a letter loses the font's kerning: this word's three pairs have
        # theirs written out. The room either side is iOS's (quotes.md).
        assert ".ttl-l{display:inline-block;white-space:pre;padding:0 .3em;margin:0 -.3em;" in SOURCE
        for cls, letter, em in (("be", "e", "- .003"), ("ea", "a", "+ .016"), ("ac", "c", "- .019")):
            assert f".ttl-l.{cls}{{margin-left:calc(-.3em {em}em)}}" in SOURCE
            assert f'<span class="ttl-l {cls}">{letter}</span>' in SOURCE

    def test_the_crest_draws_the_tops_up_and_the_feet_stay_put(self):
        got = self._run("TitleSwell.play(); console.log(JSON.stringify(moves));")
        assert [o for _, o in got] == [{"duration": 5870}] * 3
        # Only ever a stretch from the baseline: nothing moves a foot, fades
        # or changes color.
        assert ";transform-origin:50% 13px}" in SOURCE[SOURCE.index(".ttl-l{"):][:120]
        assert all(list(f) == ["transform"] for frames, _ in got for f in frames)
        tall = [[float(re.fullmatch(r"scaleY\(([\d.]+)\)", f["transform"])[1]) for f in frames] for frames, _ in got]
        for letter in tall:
            assert letter[0] == letter[-1] == 1                     # out of rest, and back to it
            assert 1.47 < max(letter) <= 1.5 and .9 < min(letter) < .93
            assert max(abs(a - b) for a, b in zip(letter, letter[1:])) < .06  # no step to be seen
        # From the first letter to the last.
        tops = [letter.index(max(letter)) for letter in tall]
        assert tops == sorted(tops) and tops[0] < tops[1] < tops[2]

    def test_it_plays_each_minute_from_the_end_of_the_last(self):
        got = self._run("TitleSwell.next(); const out = []; to(59999); out.push(plays()); to(60001); out.push(plays()); to(63000); await land();\n"
                        "to(122999); out.push(plays()); to(123002); out.push(plays()); console.log(JSON.stringify(out));")
        assert got == [0, 1, 1, 2]

    def test_it_waits_for_a_quiet_second(self):
        got = self._run("const out = []; TitleSwell.next(); to(59500); on.touchstart({touches: [1]}); to(70000); out.push(plays());\n"   # held
                        "on.touchend({touches: []}); to(70900); on.scroll(); to(71800); out.push(plays()); to(72000); out.push(plays());\n"
                        "await land(); to(130000); top = -20; on.scroll(); to(200000); out.push(plays());\n"                                # away
                        "top = 18; on.scroll(); to(201100); out.push(plays()); await land();\n"
                        "to(261000); document.hidden = true; on.visibilitychange(); to(300000); out.push(plays());\n"                       # out of sight
                        "document.hidden = false; on.visibilitychange(); to(301100); out.push(plays());\n"
                        "console.log(JSON.stringify(out));")
        assert got == [0, 0, 1, 1, 2, 2, 3]

    def test_a_tap_plays_it_once_at_a_time(self):
        got = self._run("const out = [on.tap(), on.tap(), plays()]; await land(); out.push(on.tap()); console.log(JSON.stringify(out));")
        assert got == [True, False, 1, True]

    def test_reduced_motion_plays_nothing(self):
        got = self._run("TitleSwell.next(); on.tap(); to(500000); console.log(JSON.stringify(plays()));", still="true")
        assert got == 0

    def test_the_wave_it_replaced_is_kept_whole(self):
        kept = (APP.parent.parent / "docs" / "design" / "parked" / "title_wave.html").read_text(encoding="utf-8")
        for part in ("/* PARKED CSS */", "/* PARKED JS */", "const TitleWave = (() => {", "class TestTheTitlesWave:", "21833822d"):
            assert part in kept
        assert "TitleWave" not in SOURCE


class TestThePagerTurnsOn:
    """The pager turned on puts the pages on the tab in view. A reload from
    Forecast (the tab is remembered) once left them on LIVE under PG.at 1:
    pagerBusy() read the 393 px as a swipe and queued every later draw (the
    Briefing, the Swell headline, the Offshore and Today boxes) until a touch
    landed it (owner's iPhone, 2026-12-08, lab/load.html's log)."""

    def _run(self, script):
        node = shutil.which("node")
        if node is None:
            pytest.skip("node is not available")
        consts = SOURCE[SOURCE.index("const PG = {"):SOURCE.index("const stillMotion = ")]
        fns = ""
        for name in ("pagerHold", "pagerPlace", "pagerJump", "pagerSync"):
            start = SOURCE.index(f"function {name}(")
            fns += SOURCE[start:SOURCE.index("\n}\n", start) + 2]
        prelude = (
            "const PAGE_CHAINS = ['now', 'fc']; let VIEW = 'now', LAYOUT = 'phone', scrollY = 0;\n"
            "const viewChain = () => (VIEW === 'forecast' ? 'fc' : 'now');\n"
            "const gated = () => false; const window = {};\n"
            "const pagerFoot = () => {}, pagerFit = () => {}, pagerThumb = () => {}, fcHeadSync = () => {};\n"
            "const els = {pager: {clientWidth: 393, scrollLeft: 0, style: {}},\n"
            "  'now-page': {style: {}, inert: false}, 'fc-page': {style: {}, inert: false}};\n"
            "const $ = (id) => els[id];\n"
        )
        out = subprocess.run([node, "-e", prelude + consts + fns + script],
                             capture_output=True, text=True, check=True).stdout
        return json.loads(out)

    REPORT = ("console.log(JSON.stringify({at: PG.at, left: els.pager.scrollLeft, busy: pagerBusy(),"
              " inert: [els['now-page'].inert, els['fc-page'].inert]}));")

    def test_a_reload_from_forecast_opens_on_forecast_with_nothing_queued(self):
        got = self._run("VIEW = 'forecast'; pagerSync();" + self.REPORT)
        assert got == {"at": 1, "left": 393, "busy": False, "inert": [True, False]}

    def test_a_fresh_visit_opens_on_live(self):
        got = self._run("pagerSync();" + self.REPORT)
        assert got == {"at": 0, "left": 0, "busy": False, "inert": [False, True]}

    def test_a_pager_already_on_is_never_moved_under_a_swipe(self):
        # The control: mid-swipe (200 px off LIVE), a draw's pagerSync leaves
        # the pages where the finger has them.
        got = self._run("pagerSync(); els.pager.scrollLeft = 200; pagerSync();" + self.REPORT)
        assert got == {"at": 0, "left": 200, "busy": True, "inert": [False, True]}


class TestThePatternBox:
    """The LIVE Wind card's Pattern box (owner's design, 2026-12-13, mock
    "Nado Waves mock: the wind-pattern box", round 4; rounds 5-8,
    by 2026-12-15; rounds 9-10, 2026-12-19; `windregime.box`): the class
    in nine words by its symbol, and in a fold shut by default one "why"
    sentence, one evidence line and NWS San Diego's sentence, all in this
    project's own words, never NWS's text; its pressures in the
    reader's units; a warning outside the fold; the sentences pinned."""

    REGIMES = ("santa_ana", "offshore_flow", "prefrontal", "behind_front", "tropical", "sea_breeze",
               "onshore_flow", "land_breeze", "calm", "other")
    LIFT = ("TAB_KERN", "headPills", "speed", "point", "ALERT_TRI", "PATTERN_WORDS", "NWS_NAME", "NWS_SAYS",
            "NWS_NOT_NAMED", "nwsSentence", "patWarn", "patSince", "patHour", "patUntil",
            "PAT_ZONES", "PATTERN_WHY", "PAT_WIND", "patStrength", "PAT_STATIONS", "patDiff", "patPressures",
            "patEvidence", "patWhy", "patAngle", "sense", "patternBox")
    # The symbols' drawing, one block (its helpers span lines).
    SYMS = SOURCE[SOURCE.index("const PAT_WAVE = "):SOURCE.index("// NWS SAN DIEGO AS A SENTENCE")]

    BREAKS = [{"id": "coronado_north", "shore_normal_deg": 194.1}, {"id": "coronado_center", "shore_normal_deg": 213.9},
              {"id": "coronado_south", "shore_normal_deg": 220.9}]

    def _box(self, payloads, units="imperial", open=False):
        kern = SOURCE[SOURCE.index("const tabLetters = "):]
        kern = kern[:kern.index('}).join("");\n') + len('}).join("");\n')]
        js = ("process.env.TZ = 'America/Los_Angeles';\n"
              + SOURCE[SOURCE.index("const MPH_PER_KT = "):SOURCE.index("\n", SOURCE.index("const MPH_PER_KT = ")) + 1]
              + UNITS_JS.replace('let UNITS = "both";', f'let UNITS = "{units}";')
              + kern + "const fahrenheit = (c) => c * 9 / 5 + 32;\nconst HPA_PER_INHG = 33.8639;\n"
              + COAST + CLOCK + _lift("onDay") +
              "const agedAttr = (iso) => (iso ? ` data-aged-at=\"${iso}\"` : '');\n"
              "const CHAIN = 'now'; const pid = (id) => `${CHAIN}-${id}`;\n"
              + "".join(line + "\n" for line in SOURCE.splitlines()
                        if line.startswith(("const ORDER = ", "const SHORT = ", "const LIGHT_KT = ")))
              + f"let PAT_OPEN = {'true' if open else 'false'};\n"
              + self.SYMS + "".join(_lift(n) for n in self.LIFT)
              + "".join(f"console.log(JSON.stringify(patternBox({json.dumps(p)}, {json.dumps(self.BREAKS)})));\n" for p in payloads))
        return [json.loads(line) for line in _node_run(js).splitlines()]

    @staticmethod
    def _payload(**over):
        p = {"hour_utc": "2026-12-13T22:00:00Z", "observed_utc": "2026-12-13T21:52:00Z", "regime": "santa_ana",
             "since_utc": "2026-12-13T12:00:00Z", "measure": None,
             "gradient": {"san_tph_hpa": -5.1, "san_dag_hpa": -4.7, "hour_utc": "2026-12-13T22:00:00Z",
                          "tph_last_utc": "2026-12-13T22:00:00Z", "dag_last_utc": "2026-12-13T22:00:00Z"},
             "lines": {"santa_ana": [-8.0, -3.0], "offshore_flow": [-5.0, -2.0]},
             "nws": {"product_id": "x", "issued_utc": "2026-12-13T20:52:00Z", "named": ["santa_ana"]},
             "nws_word": "santa_ana", "nws_stale_hours": 12, "warnings": [], "comparison": "agree",
             "knzy": {"observed_utc": "2026-12-13T21:52:00Z", "from_deg": 300, "kt": 14, "gust_kt": None,
                      "variable": False, "rh": 30, "dew_c": 2.0},
             "signs": {"land": False, "dry": False, "wind": "sea"}}
        p.update(over)
        return p

    @staticmethod
    def _text(html):
        import re
        html = re.sub(r'<span class="sign">([\u2212+])</span>', r"\1", html)    # a raised sign, inline
        html = re.sub(r'<span class="unit">(\([^<]*\))</span>', r"\1", html)    # "both"'s bracket, inline
        return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()

    def _story(self, payloads, units="imperial"):
        """Each box's class, why and evidence lines, as text."""
        import re
        out = []
        for html in self._box(payloads, units):
            parts = {k: re.search(rf'<(div|span) class="pat-{k}[^"]*"[^>]*>(.*?)</\1>', html)
                     for k in ("class", "why", "ev")}
            out.append({k: self._text(m.group(2)) if m else None for k, m in parts.items()})
        return out

    def test_nine_words_and_no_others(self):
        words = _lift("PATTERN_WORDS")
        assert all(f'"{w}"' in words for w in ("Santa Ana", "Offshore flow", "Pre-frontal southerly", "Behind a front",
                                                "Tropical", "Sea breeze", "Onshore flow", "Land breeze", "Calm",
                                                "No pattern called"))
        got = self._box([self._payload(regime=r, comparison="none") for r in self.REGIMES]
                        + [self._payload(regime="eddy"), self._payload(regime="postfrontal")])
        import re
        for html in got[:10]:
            text = self._text(html).lower()
            assert "eddy" not in text and "trade" not in text and "post-frontal" not in text
            # A humidity reading is the one percentage the box may show; the
            # agreement figures live on docs.html.
            assert "%" not in re.sub(r"\(\d+% humidity\)", "", text)
        assert got[10:] == ["", ""]                       # never drawn as a class

    def test_the_story_for_every_class(self):
        """Round 8's words (owner's calls, 2026-12-15): the class, one
        sentence for the check that held, one line of its evidence; no
        questions, no gauges, no "how it's called", no "usually"."""
        K = lambda **k: {"observed_utc": "x", "from_deg": None, "kt": None, "gust_kt": None, "variable": False,
                         "rh": None, "dew_c": None, **k}
        P = self._payload
        got = self._story([
            P(regime="prefrontal", measure={"kind": "tendency", "hpa_12h": -9.3}, knzy=K(from_deg=170, kt=24.3),
              hour_utc="2026-12-01T21:00:00Z", signs=None),
            P(regime="tropical", measure={"kind": "dewpoint", "c": 18.3}, knzy=K(from_deg=180, kt=12), signs=None),
            P(regime="sea_breeze", knzy=K(from_deg=190, kt=5), hour_utc="2026-12-05T20:00:00Z", signs=None),
            P(regime="onshore_flow", knzy=K(from_deg=220, kt=5), hour_utc="2026-12-12T07:00:00Z", signs=None),
            P(regime="land_breeze", knzy=K(from_deg=80, kt=5.2), hour_utc="2026-12-06T09:00:00Z", signs=None),
            P(regime="calm", knzy=K(kt=0), signs=None),
            P(regime="other", knzy=K(kt=3, variable=True), hour_utc="2026-12-23T04:00:00Z", signs=None),
            P(regime="other", knzy=K(from_deg=160, kt=6), hour_utc="2026-12-12T11:00:00Z", signs=None),
            P(regime="other", knzy=K(kt=6), signs=None),
        ])
        assert got[0] == {"class": "Pre-frontal southerly",
                          "why": "A front is coming: the pressure is falling, and the wind is a strong southerly.",
                          "ev": "Pressure at North Island down 0.27 inHg in 12 h, the wind from S at 28 mph."}
        assert got[1]["why"] == "Tropical air: humid, on a wind from E round to SW."
        assert got[1]["ev"] == "Dewpoint 65 °F, the wind from S."
        assert got[2]["why"] == "Daytime, and the wind is off the sea." and got[2]["ev"] == "The wind from S at noon."
        assert got[3]["why"] == "The sea’s air is flowing in, outside the sea breeze’s hours."
        assert got[3]["ev"] == "The wind from SW at 11 PM."
        assert got[4]["why"] == "Night, and a light wind off the land."
        assert got[4]["ev"] == "The wind from E at 6 mph, 1 AM."
        assert got[5]["why"] == "No wind to speak of." and got[5]["ev"] == "North Island reports calm."
        assert got[6] == {"class": "No pattern called",
                          "why": "The wind has no steady direction, so no pattern fits.",
                          "ev": "The variable wind at 8 PM."}
        assert got[7]["why"] == "None of the checks holds."
        assert got[7]["ev"] == "The wind from SSE at 3 AM fits no pattern’s direction and hours."
        assert got[8]["ev"] == "North Island’s wind fits no pattern’s direction and hours."
        box = SOURCE[SOURCE.index("function patternBox("):]
        box = box[:box.index("\n}\n")]
        for gone in ("pat-g", "pat-track", "pat-zl", "patGauge", "how it", "Usually"):
            assert gone not in box, gone
        assert not any("?" in v for g in got for v in g.values() if v)     # no questions

    def test_a_sea_wind_offshore_at_a_break_says_so(self):
        """Mock round 13 (owner's yes, 2026-12-22): the usual sentence, then
        which breaks it is offshore at, by the shore box's own rule. Onshore
        flow inside the sea breeze's hours does not say it is outside them."""
        P = lambda r, d, **k: self._payload(regime=r, signs=None, comparison="none", **{
            "daytime": True, "sea_breeze_hours": True, "knzy": {"from_deg": d, "kt": 8, "variable": False}, **k})
        why = lambda *p: [g["why"] for g in self._story(p)]
        day, eve = "Daytime, and the wind is off the sea.", "Evening, and the wind is still off the sea."
        north = " It’s angled enough to blow offshore at North."
        three = " It’s angled enough to blow offshore at all three breaks."
        assert why(*(P("sea_breeze", d) for d in (190, 300, 310, 320, 330))) == [day, day, day + north, day + north, day + three]
        assert why(P("sea_breeze", 320, daytime=False), P("sea_breeze", 330, daytime=False)) == [eve + north, eve + three]
        air = "The sea’s air is flowing in"
        assert why(P("onshore_flow", 340), P("onshore_flow", 350, daytime=False)) == [air + "." + three] * 2
        night = {"daytime": False, "sea_breeze_hours": False}
        assert why(*(P("onshore_flow", d, **night) for d in (300, 320, 350))) == [
            air + ", outside the sea breeze’s hours." + s for s in ("", north, three)]
        # The other classes keep the one sentence, whatever the direction.
        assert "angled" not in " ".join(why(P("behind_front", 340), P("land_breeze", 340), P("other", 350)))

    def test_the_sea_breeze_after_sunset_is_not_daytime(self):
        """Its rule runs an hour past sunset (owner's yes, 2026-12-22). A
        payload without `daytime` keeps the daytime sentence."""
        P = lambda **k: self._payload(regime="sea_breeze", signs=None, comparison="none", **k)
        got = self._story([P(daytime=False), P(daytime=True), P()])
        assert [g["class"] for g in got] == ["Sea breeze"] * 3
        assert got[0]["why"] == "Evening, and the wind is still off the sea."
        assert got[1]["why"] == got[2]["why"] == "Daytime, and the wind is off the sea."

    def test_the_land_breeze_after_sunrise_is_not_night(self):
        """The rule runs to 10 AM; "Night" ran with it (owner's report,
        2026-12-22). The sentence changes at sunrise, the class does not."""
        P = lambda **k: self._payload(regime="land_breeze", signs=None, comparison="none", **k)
        got = self._story([P(daytime=True), P(daytime=False), P(), self._payload(regime="sea_breeze", daytime=True)])
        assert [g["class"] for g in got[:3]] == ["Land breeze"] * 3
        assert got[0]["why"] == "Morning, and a light wind off the land."
        assert got[1]["why"] == got[2]["why"] == "Night, and a light wind off the land."
        assert got[3]["why"].startswith("Daytime, and the wind is off the sea.")

    def test_behind_a_front(self):
        """Mock round 11 (owner's yes, 2026-12-22): what has happened, when
        the wind shifted and what it is now; NWS agrees or is not mentioned.
        Never "off the sea": North can read "Offshore" in the same wind."""
        P = lambda **k: self._payload(**{
            "regime": "behind_front", "hour_utc": "2026-12-22T01:00:00Z", "signs": None, "nws_word": "front",
            "nws": {"product_id": "x", "issued_utc": "2026-12-22T00:09:00Z", "named": ["front"]},
            "measure": {"kind": "shift", "shift_utc": "2026-12-21T16:39:00Z"},
            "knzy": {"from_deg": 290, "kt": 21, "variable": False}, **k})
        got = self._story([P()])[0]
        assert got == {"class": "Behind a front",
                       "why": "A front has passed: the wind has shifted to a brisk westerly or northwesterly.",
                       "ev": "The wind at North Island shifted at 8:39 AM; at 5 PM it’s from WNW at 24 mph."}
        agree, silent = (self._text(h) for h in self._box([P(), P(comparison="none", nws_word=None)]))
        assert "Discussion (4:09 PM) also names a front." in agree
        assert "NWS" not in silent and "off the sea" not in agree

    def test_the_strength_sentence(self):
        """Both offshore classes say whether the desert's push has reached
        North Island, from `windregime.signs` (owner's calls, rounds 7-8);
        no other class does."""
        P = self._payload
        S = lambda land, dry, wind: {"land": land, "dry": dry, "wind": wind}
        K = lambda rh: {**P()["knzy"], "rh": rh}
        got = [g["why"] for g in self._story([
            P(signs=S(True, True, "land"), knzy=K(28)),
            P(signs=S(False, True, "sea"), knzy=K(15)),
            P(signs=S(True, False, "land"), knzy=K(68)),
            P(signs=S(False, False, "sea"), knzy=K(30)),
            P(regime="offshore_flow", signs=S(False, True, "calm"), knzy=K(25)),
            P(regime="offshore_flow", signs=S(False, False, "not_land"), knzy=K(50)),
            P(signs=S(True, None, "land"), knzy=K(None)),
            P(regime="sea_breeze", signs=None),
        ])]
        sa = "The desert is pushing air toward the coast. "
        assert got[0] == sa + "It has reached North Island: the wind there is off the land, and the air is dry (28% humidity)."
        assert got[1] == sa + ("It has partly reached North Island: the air is dry (15% humidity), "
                               "but the wind there is still off the sea.")
        assert got[2] == sa + ("It has partly reached North Island: the wind there is off the land, "
                               "but the air isn’t dry (68% humidity).")
        assert got[3] == sa + "It hasn’t reached North Island: the wind there is still off the sea, and the air isn’t dry (30% humidity)."
        off = "The desert is pushing air toward the coast, short of a Santa Ana. "
        assert got[4] == off + "It has partly reached North Island: the air is dry (25% humidity), but the wind there is calm."
        assert got[5] == off + "It hasn’t reached North Island: the wind there is not off the land, and the air isn’t dry (50% humidity)."
        varied = self._story([P(signs=S(False, True, "variable"), knzy=K(20)), P(signs=S(False, None, "variable"), knzy=K(None))])
        assert varied[0]["why"] == sa + ("It has partly reached North Island: the air is dry (20% humidity), "
                                         "but the wind there is variable.")
        assert varied[1]["why"] == sa + "At North Island the wind is variable; no humidity reading."
        # No humidity: the wind alone, and the air never called dry.
        assert got[6] == sa + "At North Island the wind is off the land; no humidity reading."
        assert got[7] == "Daytime, and the wind is off the sea."

    def test_nws_as_a_sentence(self):
        """Round 9's wording (owner's call, 2026-12-19, "as drawn"): the
        product's full name and issue time, the agreement said in words
        where the marks were; "none" says nothing."""
        P = self._payload
        got = [self._text(h) for h in self._box([
            P(),
            P(comparison="parting_measured", nws_word=None),
            P(comparison="not_yet", nws_word=None),
            P(regime="other", comparison="parting_nws"),
            P(regime="calm", comparison="unchecked", nws_word="offshore",
              gradient={"san_tph_hpa": None, "san_dag_hpa": None, "hour_utc": None,
                        "tph_last_utc": "2026-12-13T21:00:00Z", "dag_last_utc": None}),
            P(regime="offshore_flow", comparison="none", nws_word=None),
            P(regime="sea_breeze", comparison="not_yet", nws_word="offshore",
              nws={"product_id": "x", "issued_utc": "2026-12-12T23:56:00Z", "named": ["offshore"]}),
            P(regime="offshore_flow"),
            P(nws_word="offshore"),
            P(regime="prefrontal", nws_word="southerly", signs=None),
            P(regime="tropical", comparison="parting_measured", nws_word=None, signs=None),
            P(regime="prefrontal", comparison="parting_measured", nws_word=None, signs=None),
            P(regime="onshore_flow", comparison="parting_nws", nws_word="offshore", signs=None),
        ])]
        name = "NWS San Diego’s latest Area Forecast Discussion"
        assert got[0].endswith(f"{name} (12:52 PM) also calls it a Santa Ana.")
        assert got[1].endswith(f"{name} (12:52 PM), issued after it began, names nothing offshore.")
        assert got[2].endswith("NWS San Diego hasn’t issued an Area Forecast Discussion since it began; "
                               "the latest is from 12:52 PM.")
        assert got[3].endswith(f"{name} (12:52 PM) calls it a Santa Ana, but the desert’s air pressure doesn’t show one.")
        assert "Desert pressures not in since 1:00 PM: offshore flow not checked" in got[4]
        assert got[4].endswith(f"{name} (12:52 PM) names offshore flow; with no desert pressure in, that can’t be checked.")
        assert "NWS" not in got[5]                        # offshore flow alone, NWS silent: nothing
        # The owner's confirmed "issued before the gradient eased" (2026-12-13), as a sentence.
        assert got[6].endswith(f"{name} (Dec 12, 3:56 PM) names offshore flow, "
                               "but came out before the desert’s air pressure eased.")
        assert got[7].endswith(f"{name} (12:52 PM) goes further and calls it a Santa Ana.")
        assert got[8].endswith(f"{name} (12:52 PM) calls it offshore flow, short of a Santa Ana.")
        assert got[9].endswith(f"{name} (12:52 PM) also names southerly winds.")
        assert got[10].endswith("issued after it began, doesn’t call the air tropical.")
        assert got[11].endswith("issued after it began, names no front or southerly winds.")
        assert got[12].endswith(f"{name} (12:52 PM) names offshore flow, but the desert’s air pressure doesn’t show it.")
        for gone in ("NWS Discussion", "Not naming it", "No discussion since it began", "; the gradient doesn",
                     "no gradient to check it", "issued before the gradient eased"):
            assert not any(gone in g for g in got), gone

    def test_nws_after_the_evidence_and_never_nws_own_text(self):
        """Owner's call on round 9: NWS's sentence on its own line after the
        evidence, inside the fold; greyed on its own clock; never the
        discussion's own words, pills or marks."""
        box = _lift("patternBox")
        assert "nws.text" not in box and 'headPills("NWS' not in box
        for gone in ("PATTERN_MARKS", "patMark", "PATTERN_NWS", "NWS_WORDS", "NWS_INLINE", "pat-nhead"):
            assert gone not in SOURCE, gone
        html = self._box([self._payload()])[0]
        body = html[html.index('<div class="pat-body"'):]
        assert body.index('class="pat-why"') < body.index('class="pat-ev"') < body.index('class="pat-nws"')
        # The NWS sentence greys on its own clock, twelve hours after issue.
        assert '<div class="pat-nws" data-aged-at="2026-12-14T08:52:00.000Z">' in html

    def test_the_warning_stays_outside_the_fold(self):
        """Owner's call on round 9: a shut box still shows a warning in
        force, under its rule; one past its end is gone."""
        html = self._box([self._payload(warnings=[{"kind": "Wind Advisory", "zones": ["CAZ050"],
                                                   "until_utc": "2099-12-14T20:00:00Z"},
                                                  {"kind": "Wind Advisory", "zones": ["CAZ043", "CAZ050"],
                                                   "until_utc": "2000-01-01T00:00:00Z"}])])[0]
        assert "<span>NWS ${w.kind}" in _lift("patternBox")
        tail = html[html.index('<div class="pat-rule">'):]
        assert html.index('<div class="pat-body"') < html.index('<div class="pat-rule">')
        assert tail.startswith('<div class="pat-rule"></div><div class="pat-w">')
        assert "pat-why" not in tail and "pat-nws" not in tail
        text = self._text(tail)
        assert "NWS Wind Advisory, valleys, until noon " in text   # "until", never "to" (2026-12-21)
        assert ", to " not in text
        assert text.count("Wind Advisory") == 1           # one past its end is gone
        assert "pat-rule" not in self._box([self._payload()])[0]       # no warning, no rule

    def test_the_warning_mark_is_the_briefings_triangle_in_the_marks_grey(self):
        """Owner's call, mock round 5: ALERT_TRI's shape, stroke var(--faint),
        at 15 px; since 2026-12-21 (owner's request) in the class line's
        16 px column 8 px from its words, as the Pattern symbol is, the
        words in the fold's sentences' type (14.5 px, the box's grey and
        the page's line)."""
        html = self._box([self._payload(warnings=[{"kind": "Wind Advisory", "zones": ["CAZ050"],
                                                   "until_utc": "2099-12-14T20:00:00Z"}])])[0]
        tri = html[html.index('<svg class="pat-tri" viewBox="0 0 24 24"'):]
        assert '<path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/>' in tri
        css = SOURCE[:SOURCE.index("</style>")]
        assert (".pat-tri{justify-self:center;width:15px;height:15px;margin-top:2.5px;fill:none;"
                "stroke:var(--faint);stroke-width:2;") in css
        warn = css[css.index(".pat-w{"):][:200]
        assert warn.startswith(".pat-w{display:grid;grid-template-columns:16px minmax(0,1fr);column-gap:8px;")
        assert "font-size:14.5px;color:var(--soft);" in warn
        head = css[css.index(".pat-head{"):][:120]
        assert "grid-template-columns:16px minmax(0,1fr) auto;column-gap:8px;" in head
        # The page's line, as the sentences have.
        assert ".pat-w span{" not in css

    def test_the_fold(self):
        """Owner's calls on round 9: shut by default to its class line, the
        page's caret, one state for every hour kept through the visit in
        sessionStorage as the page's other folds are; the whole line a tap."""
        shut, opened = self._box([self._payload()])[0], self._box([self._payload()], open=True)[0]
        assert '<div class="pat-body" id="now-pat-fold" hidden>' in shut
        assert '<div class="pat-body" id="now-pat-fold">' in opened
        head = shut[shut.index('<div class="pat-head" data-pat-head>'):shut.index('<div class="pat-body"')]
        assert ('<button type="button" class="calc-toggle" data-pat-toggle aria-controls="now-pat-fold" '
                'aria-expanded="false" aria-label="Why: Santa Ana">') in head
        assert '<path d="M3.5 10 8 5.5 12.5 10"/></svg></button>' in head
        assert 'aria-expanded="true"' in opened
        assert 'patOpen: "nado-waves.pattern-open"' in SOURCE
        assert 'PAT_OPEN = recall(KEEP.patOpen) === "open";' in SOURCE
        assert 'if (e.target.closest("[data-pat-head]")) setPatOpen(!PAT_OPEN);' in _lift("wireSwellTabs")
        toggle = _lift("setPatOpen")
        assert 'remember(KEEP.patOpen, open ? "open" : "closed");' in toggle and "slideFolds(folds, open);" in toggle
        css = SOURCE[:SOURCE.index("</style>")]
        assert ".pat-head:hover .calc-toggle{color:var(--ink)}" in css
        assert "cursor:pointer;-webkit-user-select:none;user-select:none}" in css[css.index(".pat-head{"):][:260]

    def test_a_symbol_a_class_centred_on_the_cap_middle(self):
        """Round 10 (owner's answer, 2026-12-19: "the symbols read centred"):
        set C at 16 px in the class line's first column, 8 px from the
        words; each drawn with its painted ink's middle at y = 8, one rule
        setting it on the cap middle of Archivo 600 at 15 px. Measured in
        the built page at 8x: every symbol's ink middle within 0.06 px of
        the cap middle, the drop 0.4 over by design."""
        keys, dy, svgs = json.loads(_node_run(
            self.SYMS + "console.log(JSON.stringify([Object.keys(PAT_SYM), PAT_SYM_DY, "
            "Object.keys(PAT_SYM).map(patSym)]));"))
        assert keys == list(self.REGIMES)
        assert dy == {"santa_ana": 0.65, "offshore_flow": 0.45, "prefrontal": -2.54, "behind_front": -0.89, "tropical": 0.07,
                      "sea_breeze": 0, "onshore_flow": -0.3, "land_breeze": 0, "calm": 0, "other": 0}
        assert svgs[0].startswith('<svg class="pat-sym" viewBox="0 0 16 16" aria-hidden="true">'
                                  '<g transform="translate(0 0.65)">')
        assert "<g " not in svgs[keys.index("sea_breeze")]    # no offset, no group
        assert len(set(svgs)) == 10
        css = SOURCE[:SOURCE.index("</style>")]
        assert (".pat-head{display:grid;grid-template-columns:16px minmax(0,1fr) auto;column-gap:8px;"
                "align-items:center;") in css
        sym = css[css.index(".pat-sym{"):][:260]
        assert "stroke:var(--faint);stroke-width:1.3;" in sym and "transform:translateY(-.28px)}" in sym
        assert ".pat-sym .f{fill:var(--faint);stroke:none}" in css
        html = self._box([self._payload(regime=r, comparison="none", signs=None) for r in self.REGIMES])
        for r, h, svg in zip(self.REGIMES, html, svgs):
            assert f'<div class="pat-head" data-pat-head>{svg}<span class="pat-class"' in h, r

    def test_pressures_follow_the_units_setting(self):
        """Owner's call, 2026-12-24 (it was hPa on every setting): inHg to
        hundredths on imperial, hPa on metric, both in "both". Desert minus
        San Diego, so "+" pushes toward the coast."""
        lines = {"imperial": "Daggett, Mojave +0.14 inHg and Tonopah, Nevada +0.15 inHg.",
                 "metric": "Daggett, Mojave +4.7 hPa and Tonopah, Nevada +5.1 hPa.",
                 "both": "Daggett, Mojave +0.14 inHg (+4.7 hPa) and Tonopah, Nevada +0.15 inHg (+5.1 hPa)."}
        prefrontal = self._payload(regime="prefrontal", measure={"kind": "tendency", "hpa_12h": -6.1}, signs=None)
        falls = {"imperial": "down 0.18 inHg in 12 h", "metric": "down 6.1 hPa in 12 h",
                 "both": "down 0.18 inHg (6.1 hPa) in 12 h"}
        for units, line in lines.items():
            desert, front = self._story([self._payload(), prefrontal], units)
            assert desert["ev"] == "Air pressure (vs. San Diego): " + line, units
            assert falls[units] in front["ev"], units
        other = self._payload(regime="offshore_flow", gradient={
            "san_tph_hpa": -6.2, "san_dag_hpa": 2.6, "hour_utc": "2026-12-13T22:00:00Z",
            "tph_last_utc": None, "dag_last_utc": None})
        assert self._story([other])[0]["ev"] == ("Air pressure (vs. San Diego): Daggett, Mojave −0.08 inHg "
                                                 "and Tonopah, Nevada +0.18 inHg.")
        # A difference that rounds to nothing points neither way.
        flat = self._payload(regime="offshore_flow", gradient={
            "san_tph_hpa": -6.2, "san_dag_hpa": 0.1, "hour_utc": "2026-12-13T22:00:00Z",
            "tph_last_utc": None, "dag_last_utc": None})
        assert "Mojave 0.00 inHg (−0.1 hPa) and" in self._story([flat], "both")[0]["ev"]
        tropical = self._payload(regime="tropical", measure={"kind": "dewpoint", "c": 18.9}, signs=None)
        assert self._story([tropical])[0]["ev"].startswith("Dewpoint 66 °F")
        assert self._story([tropical], "metric")[0]["ev"].startswith("Dewpoint 19 °C")

    def test_a_missing_station_says_since_when(self):
        p = self._payload(regime="offshore_flow", gradient={
            "san_tph_hpa": -6.6, "san_dag_hpa": None, "hour_utc": "2026-12-13T22:00:00Z",
            "tph_last_utc": "2026-12-13T22:00:00Z", "dag_last_utc": "2026-12-13T21:00:00Z"})
        html = self._box([p])[0]
        assert ('Daggett, Mojave <span class="pat-late">not in since 1:00 PM</span> and Tonopah, Nevada '
                '<span class="sign">+</span>0.19 inHg.') in html

    def test_the_story_lines_styles(self):
        """Round 8: the class at 15 px 600 ink (the first line of the Swell
        card's offshore box and the Tide card's Today box). Since
        2026-12-20 (owner's request) every sentence in the fold, the why,
        the evidence and NWS's, is set as the Offshore box's line under a
        swell: 14.5 px, the box's soft grey and the page's line, none of
        them in a type of its own."""
        css = SOURCE[:SOURCE.index("</style>")]
        assert ".pat-class{font-size:15px;font-weight:600;color:var(--ink);line-height:1.35}" in css
        assert ".off-due{font-size:14.5px}" in css
        assert "font-size:14.5px}" in css[css.index(".pat-body{"):][:80]
        assert "color:var(--soft)" in css[css.index(".offbox{"):][:240]
        for own in (".pat-why{", ".pat-ev{", ".pat-nws{"):
            assert own not in css, own
        for gone in (".pat-track", ".pat-gauges", ".pat-zl", ".pat-how"):
            assert gone not in css, gone

    def test_it_sits_on_live_under_the_shore_box(self):
        now = SOURCE[SOURCE.index('if (CHAIN === "now") {'):]
        now = now[:now.index("  } else {")]
        assert now.index("windShore(cards, windAged)") < now.index("patternBox(NOW && NOW.wind_regime, NOW && NOW.breaks)")
        assert SOURCE.count("patternBox(") == 2           # LIVE only, and its definition


class TestTheSwellLines:
    """The lines moving behind LIVE's Swell card (owner's request, 2026-12-29;
    app_surface.md, "The swell lines"): a fan, turned. Its table is
    `forecast.swellfan`'s, held to the seabed in test_swellfan.py."""

    CODE = SOURCE[SOURCE.index("const SWELL_FAN = "):SOURCE.index("// A drawing a swell, each kept and put into")]
    DRAWN = SOURCE[SOURCE.index("const SWELL_ROOM = "):SOURCE.index("function swellCard({")]

    def _js(self, script):
        return json.loads(_node_run(self.CODE + """
const drawn = (from, period, w = 358, tall = 287) => {
  const fan = swellFan({from, period}, w, tall), {box, out} = swellCrests(fan, w, tall + 60);
  return {fan, box, lines: out.map((l) => l.map(([x, y]) => [x + box[0], y + box[1]]))};
};
// Every crest crossing the upright at `x`, from the top: [y, degrees off the foot].
const across = ({lines}, x) => lines.flatMap((l) => l.slice(1).flatMap(([x1, y1], i) => {
  const [x0, y0] = l[i];
  return (x0 - x) * (x1 - x) <= 0 && x0 !== x1
    ? [[y0 + (y1 - y0) * (x - x0) / (x1 - x0), Math.atan((y1 - y0) / (x1 - x0)) * 180 / Math.PI]] : [];
})).sort((a, b) => a[0] - b[0]);
const near = (list, y) => list.reduce((a, b) => (Math.abs(b[0] - y) < Math.abs(a[0] - y) ? b : a));
""" + f"console.log(JSON.stringify({script}));"))

    def test_a_west_swell_swings_round_behind_point_loma(self):
        """It comes in from the card's right, falling to the right, steep at
        the top; by the foot it lies near flat at the right and is still
        slanted at the left (what the owner pictured, 2026-12-29)."""
        top, left, right = self._js("(() => { const d = drawn(277, 14.3); return "
                                    "[near(across(d, 180), 10)[1], near(across(d, 40), 270)[1], near(across(d, 270), 270)[1]]; })()")
        assert 50 < top < 70
        assert 20 < left < 40
        assert 0 < right < 15

    def test_a_south_swell_comes_nearly_straight_in(self):
        """The beach faces south-west: a long one from the south lies within
        15 degrees of the foot, a short one from the south-east rises to the
        right, from the card's left."""
        long, short = self._js("[drawn(172, 16.7), drawn(163, 8.5)].map((d) => near(across(d, 180), 140)[1])")
        assert abs(long) < 15
        assert short < -25

    def test_a_step_on_it_is_the_picture_again(self):
        """What lets one drawing turn forever: turned a step about its point,
        every crest over the card stands where the next one stood; and all
        that turns onto the card in that time is drawn."""
        for args in ("277, 14.3", "215, 16.7", "163, 5", "290, 22", "270, 12, 760, 287", "270, 12, 1038, 733"):
            got = self._js(f"""(() => {{
              const d = drawn({args}), {{x, y, step}} = d.fan, w = [{args}][2] || 358, tall = [{args}][3] || 287;
              const turned = {{lines: d.lines.map((l) => l.map(([a, b]) => [
                x + (a - x) * Math.cos(step) + (b - y) * Math.sin(step), y - (a - x) * Math.sin(step) + (b - y) * Math.cos(step)]))}};
              return [.03, .5, .97].map((u) => [d, turned].map((p) => across(p, u * w).map((c) => c[0]).filter((v) => v > 2 && v < tall - 2)));
            }})()""")
            for here, along in got:
                assert len(here) >= 2, args
                assert here == pytest.approx(along, abs=.4), args

    def test_spacing_goes_by_the_square_of_the_period(self):
        """Twice the period, four times as far apart in deep water and so
        twice as fast across the card; never closer than `least`, or a 4 s
        sea is a hatch."""
        gaps = self._js("""[3, 5, 8, 16, 20].map((T) => { const f = swellFan({from: 230, period: T}, 358, 287);
          const at = SWELL_FAN.rows.find((r) => r[0] === 230)[2], P = SWELL_FAN.periods, j = Math.max(0, Math.min(4, P.findIndex((p) => p >= T) - 1));
          const u = Math.max(0, (T - P[j]) / (P[j + 1] - P[j])); return f.step / ((at[j][0] + (at[j + 1][0] - at[j][0]) * u) * 1e-5); })""")
        assert gaps == pytest.approx([14, 14, 6 * 64 / 14, 6 * 256 / 14, 6 * 400 / 14], rel=1e-3)

    def test_the_period_is_real_time_and_no_script_runs_a_frame(self):
        """A step every period, counted from the page's own clock, so the
        minute's redraw moves nothing (as the tide ring, `ringNow`)."""
        assert "{duration: swell.period * 1000, iterations: Infinity}).startTime = 0;" in self.DRAWN
        assert "rotate(${-fan.step}rad)" in self.DRAWN
        for gone in ("requestAnimationFrame", "setInterval", "setTimeout", "<canvas"):
            assert gone not in self.DRAWN, gone
        assert "stillMotion()" in self.DRAWN

    def test_the_swells_they_draw(self):
        """Every one the headline says and no other (owner's picks,
        2026-12-29): each by its own heading and period, the rest fainter by
        their energy beside the first; none where the headline has none, or
        once the reading is stale."""
        got = self._js("""(() => {
          const breaks = [{id: 'coronado_south', hs_m: 1.5}];
          const trains = [{period_s: 14.3, from_deg: 277, hs_m: 1}, {period_s: 16.7, from_deg: 205, hs_m: .5},
                          {period_s: null, from_deg: 270, hs_m: .4}, {period_s: 4.2, from_deg: null, hs_m: .4},
                          {period_s: 9, from_deg: 268, hs_m: 1.1}, {period_s: 11, from_deg: 250}];
          return [swellsSaid({breaks, trains}), swellsSaid({breaks, trains, dark: true}), swellsSaid({breaks: [], trains}),
                  swellsSaid({breaks}), swellsSaid(null)];
        })()""")
        assert got[0] == [{"period": 14.3, "from": 277, "energy": 1}, {"period": 16.7, "from": 205, "energy": .25},
                          {"period": 9, "from": 268, "energy": 1}, {"period": 11, "from": 250, "energy": 1}]
        assert got[1:] == [[], [], [], []]
        assert "nowIsStale() ? [] : swellsSaid(BRIEFING && BRIEFING.swell)" in self.DRAWN

    def test_they_fade_below_the_shut_cards_foot(self):
        """Over an open tray (owner's liking, 2026-12-29)."""
        css = SOURCE[:SOURCE.index("</style>")]
        rule = css[css.index(".swell-lines::after{"):]
        rule = rule[:rule.index("}")]
        assert "top:var(--foot,100%)" in rule and "linear-gradient(transparent,var(--card) 60px)" in rule
        assert 'room.style.setProperty("--foot", `${tall}px`)' in self.DRAWN
        assert self._js("SWELL_SEA.past") == 60

    def test_live_only_and_never_through_its_boxes(self):
        """The request was LIVE's card; the boxes stay opaque (owner's call,
        2026-12-29)."""
        now = SOURCE[SOURCE.index('if (CHAIN === "now") {'):]
        assert "lines: true" in now[:now.index("  } else {")]
        assert SOURCE.count("lines: true") == 1
        css = SOURCE[:SOURCE.index("</style>")]
        for box in (".tabbox-in{", ".offbox{"):
            rule = css[css.index(f"\n{box}"):]
            assert "background:var(--paper)" in rule[:rule.index("}")], box
        assert "z-index:-1" in css[css.index("\n.swell-lines{"):][:120]
        assert not re.search(r"data-lines\][^{]*(tabbox|offbox)", css)

    def test_the_foam_turns_with_its_crests(self):
        """The white behind a crest (owner's pick, 2026-12-30) is a picture of
        the phase between two, so turned a step it is itself again, as the
        crests are; whitest on a crest and gone at the next."""
        for args in ("277, 14.3", "205, 16.7", "270, 9, 1038, 600"):
            off, on, before, middle = self._js(f"""(() => {{
              const [from, period, w = 358, tall = 287] = [{args}], fan = swellFan({{from, period}}, w, tall);
              const crests = swellCrests(fan, w, tall + 60), {{box}} = crests, foam = swellFoam(fan, crests, 1, 1);
              const at = (px, py) => foam.rgba[(Math.floor(py - box[1]) * foam.w + Math.floor(px - box[0])) * 4 + 3];
              const turned = (px, py, a) => [fan.x + (px - fan.x) * Math.cos(a) - (py - fan.y) * Math.sin(a),
                                             fan.y + (px - fan.x) * Math.sin(a) + (py - fan.y) * Math.cos(a)];
              const gaps = [], on = [], before = [], middle = [], mid = (l) => l.sort((a, b) => a - b)[l.length >> 1];
              for (let i = 0; i < 400; i++) {{
                const px = (i * 97.3) % w, py = (i * 61.7) % tall;
                gaps.push(Math.abs(at(px, py) - at(...turned(px, py, fan.step))));
              }}
              for (const l of crests.out) for (const [a, b] of l) {{
                const [px, py] = [a + box[0], b + box[1]];
                if (px < 9 || py < 9 || px > w - 9 || py > tall - 9) continue;
                on.push(at(...turned(px, py, .06 * fan.step))); before.push(at(...turned(px, py, -.06 * fan.step)));
                middle.push(at(...turned(px, py, .5 * fan.step)));
              }}
              return [mid(gaps), mid(on), mid(before), mid(middle)];
            }})()""")
            assert off <= 6, args
            # Its edge is smoothed, never a staircase: along a crest the white
            # seldom goes from nothing to all between one pixel and the next.
            edge, hard = self._js(f"""(() => {{
              const [from, period, w = 358, tall = 287] = [{args}], fan = swellFan({{from, period}}, w, tall);
              const foam = swellFoam(fan, swellCrests(fan, w, tall + 60), 1, 1), at = (i, j) => foam.rgba[(j * foam.w + i) * 4 + 3];
              let edge = 0, hard = 0;
              for (let j = 1; j < foam.h; j++) for (let i = 1; i < foam.w; i++) {{
                const jump = Math.max(Math.abs(at(i, j) - at(i - 1, j)), Math.abs(at(i, j) - at(i, j - 1)));
                if (jump > 120) edge++;
                if (jump > 225) hard++;
              }}
              return [edge, hard];
            }})()""")
            assert edge > 1000 and hard < .2 * edge, (args, edge, hard)
            assert on > 170 and before < 12 and 12 < middle < 60, (args, on, before, middle)

    def test_it_runs_on_up_into_the_briefings_tab(self):
        """Owner's report, 2027-01-01: the tab on the open Briefing's card was
        still the plain card's, a pale plug on the water. Its patch of the sea
        has the card's own crests: at the card's top, where the two meet, each
        crest of the one is a crest of the other, at every turn."""
        for args in ("277, 14.3", "205, 16.7", "163, 5", "290, 9, 288, 300", "250, 11, 760, 287"):
            card, tab, whole = self._js(f"""(() => {{
              const [from, period, w = 358, tall = 287] = [{args}], fan = swellFan({{from, period}}, w, tall), [wide, over, under] = SWELL_SEA.tab;
              const card = swellCrests(fan, w, tall + 60);
              const tab = swellCrests(fan, w, 0, 4, [(w - wide) / 2, -over, (w + wide) / 2, under], card.crest);
              const top = ({{box, out}}, a) => out.flatMap((l) => {{
                const at = l.map(([px, py]) => [px + box[0] - fan.x, py + box[1] - fan.y]).map(([px, py]) =>
                  [fan.x + px * Math.cos(a) + py * Math.sin(a), fan.y - px * Math.sin(a) + py * Math.cos(a)]);
                return at.slice(1).flatMap(([x1, y1], i) => {{
                  const [x0, y0] = at[i], x = x0 + (x1 - x0) * (1 - y0) / (y1 - y0);
                  return (y0 - 1) * (y1 - 1) <= 0 && y0 !== y1 && Math.abs(x - w / 2) < wide / 2 - 1 ? [x] : [];
                }});
              }}).sort((a, b) => a - b);
              const turns = Array.from({{length: 41}}, (_, i) => i / 40 * fan.step);
              return [turns.map((a) => top(card, a)), turns.map((a) => top(tab, a)), [...card.box.slice(0, 2), ...tab.box.slice(0, 2)].every(Number.isInteger)];
            }})()""")
            assert sum(map(len, card)) >= 5, args
            for here, there in zip(card, tab, strict=True):
                assert there == pytest.approx(here, abs=.05), args
            # On whole pixels both, or the browser rounds the two apart.
            assert whole, args

    def test_the_tabs_water_is_its_fill_and_stays_the_cards(self):
        """The fill's own shape, in its place only while there is water; and
        moved against the tab's rise, so it never slides over the card's."""
        css = SOURCE[:SOURCE.index("</style>")]
        sea = css[css.index("\n.brief-tray-sea{"):]
        sea = sea[:sea.index("}")]
        fill = re.search(r'<path class="fill"\s+d="([^"]+)"', SOURCE[SOURCE.index('id="brief-tray"'):]).group(1)
        assert f'clip-path:path("{fill}")' in sea and "display:none" in sea and "opacity:.999" in sea
        assert "linear-gradient(var(--swell-deep),var(--swell-deep)) var(--card)" in sea
        wide, over, _ = self._js("SWELL_SEA.tab")
        assert f"width:{wide}px" in sea
        assert f"const TRAY_RISE_PX = {over - 1};" in SOURCE          # and the card's 1 px line
        assert "\n.brief-tray-sea[data-sea]{display:block}\n.brief-tray-sea[data-sea] ~ svg .fill{fill:none}\n" in css
        assert 'if (tab) tab.toggleAttribute("data-sea", want.length > 0);' in self.DRAWN
        assert 'document.querySelector("#brief-tray .brief-tray-rise")' in self.DRAWN      # not the Forecast tab's
        assert "rise: {transform: `translateY(${sunk}px)`},\n    water: {transform: `translateY(${-sunk}px)`}," in SOURCE
        assert "water.animate(open ? [held, up] : [up, held], timing)" in SOURCE

    def test_the_water_and_the_ink_on_it(self):
        """Tinted water only while a swell is said; what stands on LIVE's water
        in ink, with no halo (owner's pick, 2026-12-31), and only while there is
        water, so a stale card stays grey; a colour of each in both themes."""
        css = SOURCE[:SOURCE.index("</style>")]
        assert 'room.toggleAttribute("data-sea", want.length > 0)' in self.DRAWN
        assert "\n.swell-lines[data-sea]{background:linear-gradient(" in css
        card = css[css.index("\n.cond.swell[data-lines],\n.cond[data-back]{"):]
        assert "text-shadow" not in card[:card.index("}")]
        # The card's own rows alone (`>`): a box's words keep their greys.
        assert ("\n.cond:is(:has(> .swell-lines[data-sea]),:has(> .card-back[data-on])) > :is(.chead,.swell-brief,.val:not(.aged)){\n"
                "  --faint:var(--ink);--soft:var(--ink);--line-strong:var(--ink);color:var(--ink)}") in css
        assert "clip-path:inset(-8px)" not in css
        for name in ("deep", "shoal", "line", "foam"):
            light, *dark = re.findall(rf"--swell-{name}:([^;]+);", css)
            assert len(dark) == 2 and dark[0] == dark[1] != light, name


class TestTheVeilsAndTheWaterline:
    """What moves behind LIVE's Wind and Tide cards (owner's picks,
    2026-12-31; app_surface.md, "The veils and the waterline")."""

    CODE = SOURCE[SOURCE.index("const VEILS = {"):SOURCE.index("const CARD_BACK = ")]
    DRAWN = SOURCE[SOURCE.index("const CARD_BACK = "):SOURCE.index("function swellCard({")]
    CSS = SOURCE[:SOURCE.index("</style>")]

    def _js(self, script):
        return json.loads(_node_run(
            "const FT_PER_M = 3.28084; let NOW = {stale_hours: 3};\n"
            + "".join(_lift(n) for n in ("ageHours", "staleLimitH", "windHeard")) + self.CODE + """
const ago = (hours) => new Date(Date.now() - hours * 3600000).toISOString();
const BREAKS = [{id: "coronado_north", shore_normal_deg: 194.1}, {id: "coronado_center", shore_normal_deg: 213.9}];
""" + f"console.log(JSON.stringify({script}));"))

    def test_the_veils_blow_the_way_the_wind_does(self):
        """The card's foot is Center's beach, so a wind straight onshore blows
        down it, one straight off up it, and one from the north-west along the
        beach from the right, where Point Loma is."""
        got = self._js("[213.9, 33.9, 303.9, 123.9].map((d) => { const a = downwind(d, 213.9); return [Math.cos(a), Math.sin(a)]; })")
        for (x, down), want in zip(got, ([0, 1], [0, -1], [-1, 0], [1, 0])):
            assert [x, down] == pytest.approx(want, abs=1e-9)

    def test_what_blows_them(self):
        """KNZY's speed, and its gust when it is one; nothing in a calm or a
        variable wind; and nothing drawn of a reading past the stale limit,
        with no time on it, or none at all."""
        got = self._js("""[
          {from_deg: 300, speed_kt: 12, gust_kt: 20, observed_utc: ago(1)}, {from_deg: 300, speed_kt: 12, gust_kt: null, observed_utc: ago(2.9)},
          {from_deg: 0, speed_kt: 0, gust_kt: null, observed_utc: ago(1)}, {from_deg: null, speed_kt: 4, gust_kt: 15, observed_utc: ago(1)},
          {from_deg: 300, speed_kt: 12, observed_utc: ago(3.1)}, {from_deg: 300, speed_kt: 12}, {note: "not collected"}, null,
        ].map((w) => windBlown(w, BREAKS))""")
        assert [(g["kt"], g["gust"]) for g in got[:4]] == [(12, 20), (12, 0), (0, 0), (0, 0)]
        assert got[2]["turn"] is None and got[3]["turn"] is None
        assert got[4:] == [None] * 4

    def test_a_veils_tile_meets_itself(self):
        """What lets one tile slide forever: across each edge it steps no
        further than it does between two pixels inside it."""
        for along, across, seam_x, seam_y, low, high in self._js("""VEILS.sheets.map(({seed}) => {
          const [w, h] = VEILS.patch, p = veilPatch(seed), at = (i, j) => p[j * w + i];
          let a = 0, b = 0, x = 0, y = 0;
          for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
            if (i) a = Math.max(a, Math.abs(at(i, j) - at(i - 1, j))); else x = Math.max(x, Math.abs(at(0, j) - at(w - 1, j)));
            if (j) b = Math.max(b, Math.abs(at(i, j) - at(i, j - 1))); else y = Math.max(y, Math.abs(at(i, 0) - at(i, h - 1)));
          }
          return [a, b, x, y, Math.min(...p), Math.max(...p)]; })"""):
            assert seam_x <= along * 1.05 and seam_y <= across * 1.05
            assert low == 0 and .8 < high <= 1

    def test_the_water_stands_where_the_reading_puts_it(self):
        """One scale, never the day's (owner's question, 2026-12-31): a foot is
        as many pixels at any level, over the Today box at the bottom and
        under the card's top at the top, with every level the gauge has
        measured and its waves inside that."""
        low, high, top, over = self._js("[WATERLINE.low, WATERLINE.high, WATERLINE.top, WATERLINE.over]")
        for box in (82, 85, 87, 110):
            at = self._js(f"[-3, 0, 1, 5, 6, 9.5, -2.9, 8.2, -9, 14].map((ft) => waterY(ft, {box}))")
            assert at[0] == box - over and at[5] == pytest.approx(top)
            assert at[1] - at[2] == pytest.approx(at[3] - at[4]) == pytest.approx((box - over - top) / (high - low))
            assert at[5] < at[7] < at[6] < at[0]
            assert at[8] == at[0] and at[9] == at[5]
        assert 8.24 * .944 < 8.2 < high and low < -3.09 * .944          # NOAA's records at 9410170, on the coast
        assert self._js("Math.max(...WATERLINE.waves.map((w) => 1.35 * w.tall))") < top

    def test_the_line_over_the_tide_tables_gives_the_water_its_room(self):
        """Owner's request, 2027-01-02: more up and down range, now that the
        box stands lower. And the line opening moves the box, not the water:
        its foot is the shut line's."""
        assert 'put(water, "transform", `translateY(${+waterY(ft, waterFoot(card)).toFixed(2)}px)`, jump);' in SOURCE
        got = json.loads(_node_run(
            _lift("waterFoot") + """
const card = (line, box) => ({querySelector: (q) => q === ".offbox" ? box && {offsetTop: box}
  : line && {offsetTop: 79, firstElementChild: {offsetHeight: 24}}});
console.log(JSON.stringify([waterFoot(card(true, 113)), waterFoot(card(true, 240)), waterFoot(card(false, 85)), waterFoot(card(false, 0))]));"""))
        assert got == [113, 113, 85, 85]
        foot = lambda box: self._js(f"waterY(0, {box}) - waterY(1, {box})")       # noqa: E731
        assert foot(113) / foot(85) == pytest.approx(1.41, abs=0.02)

    def test_the_waves_all_but_stop_at_slack(self):
        """Owner's request, 2026-12-31: by the rate beside them, and by the
        word where the card says it though the rate has not fallen."""
        assert self._js("[0, .3, .73, 1.13, 2.4, -.73].map(waterPace)") == pytest.approx([.15, .15, .575, 1, 1, .575])
        got = self._js("""[{height_m: 1, rate_m_h: .3, motion: "up"}, {height_m: 1, rate_m_h: .3, motion: "slack"},
          {height_m: 1, rate_m_h: null, motion: null}].map((t) => waterStands({...t, observed_utc: ago(.2)}))""")
        assert [g["rate"] for g in got] == pytest.approx([.984, 0, 0], abs=1e-3)
        assert got[0]["ft"] == pytest.approx(3.281, abs=1e-3)
        assert self._js("[waterStands({height_m: 1, observed_utc: ago(3.1)}), waterStands({observed_utc: ago(1)}), waterStands(null)]") == [None] * 3

    def test_a_wave_meets_itself(self):
        for long, tall, first, again in self._js("""WATERLINE.waves.map((v) => {
          const y = (x) => { const u = 2 * Math.PI * x / v.long; return v.tall * (Math.sin(u) + .35 * Math.sin(2 * u + 1)); };
          const d = waterWave(v, 358).slice(1).split("L").map((q) => q.split(" ").map(Number));
          return [v.long, v.tall, Math.max(...d.map(([x, h]) => Math.abs(h - y(x)))), d[d.length - 1][0]]; })"""):
            assert first < .006 and again >= 358 + long

    def test_no_script_runs_a_frame_and_a_clocks_rate_is_never_changed(self):
        """Each is moved by the browser, and a new speed is a new length of
        slide from where it has got to, so nothing hops."""
        for gone in ("requestAnimationFrame", "setInterval", "setTimeout", "playbackRate", "updatePlaybackRate"):
            assert gone not in self.DRAWN, gone
        assert "run.effect.updateTiming({duration: span / speed * 1000});" in self.DRAWN
        assert "run.currentTime = from * span / speed * 1000;" in self.DRAWN
        assert self.DRAWN.count("stillMotion()") >= 4

    def test_live_only_and_under_the_words(self):
        """On LIVE's two cards and no other, behind everything, their boxes
        opaque."""
        now = SOURCE[SOURCE.index('if (CHAIN === "now") {'):]
        now = now[:now.index("  } else {")]
        for kind in ("wind", "tide"):
            assert f'<div class="cond" data-card="{kind}" data-back>${{CARD_BACK}}' in now
        assert SOURCE.count("${CARD_BACK}") == 2
        assert ".card-back,\n.swell-lines{position:absolute;inset:0;z-index:-1;overflow:hidden" in self.CSS
        for name in ("deep", "shoal", "line"):
            light, *dark = re.findall(rf"--tide-{name}:([^;]+);", self.CSS)
            assert len(dark) == 2 and dark[0] == dark[1] != light, name
        shore = self.CSS[self.CSS.index("\n.shorebox{"):]
        assert "background:var(--paper)" in shore[:shore.index("}")]

    def test_no_predicted_level_is_drawn_in_the_water(self):
        """The owner's pick was the waterline without the departure: what is
        predicted stays in the boxes that say so."""
        for word in ("departure", "predicted", "harmonic", "BRIEFING"):
            assert word not in self.CODE + self.DRAWN, word


class TestOverTheTideTables:
    """Owner's request and picks, 2027-01-02: how far the sea stands over the
    tide tables, a line under the height on both Tide cards, folding open to
    what it is made of (`forecast.departure`)."""

    CASE = {"over_m": .599, "rise_m": .077, "ocean_m": .24, "pressure_m": .129, "el_nino": True}

    @staticmethod
    def _js(calls, units="imperial", opened=False):
        return json.loads(_node_run(
            _lift("FT_PER_M")
            + SOURCE[SOURCE.index("let UNITS = "):SOURCE.index("\n// Display-only shortenings")] + "\n"
            + f"UNITS = {json.dumps(units)}; const pid = (id) => `now-${{id}}`;\n"
            + SOURCE[SOURCE.index("const OVER_NEAR"):SOURCE.index("function setOverOpen(")]
            + "".join(_lift(n) for n in ("overRows", "overLine", "fcOver"))
            + f"OVER_OPEN = {json.dumps(opened)};\nconsole.log(JSON.stringify({calls}));"))

    def _rows(self, units="imperial", **change):
        return [(r["name"], re.sub(r"<[^>]*>", "", r["value"]))
                for r in self._js(f"overRows({json.dumps({**self.CASE, **change})})", units)]

    def test_the_four_rows_the_owner_picked(self):
        assert self._rows() == [("Sea-level rise since 1992", "+0.3 ft"), ("El Ni\u00f1o", "+0.8 ft"),
                                ("Low pressure", "+0.4 ft"), ("Wind and prediction error", "+0.5 ft")]
        assert [v for _, v in self._rows("metric")] == ["+0.08 m", "+0.24 m", "+0.13 m", "+0.15 m"]
        assert self._rows("both")[0][1] == "+0.3 ft (+0.08 m)"

    def test_each_is_named_by_its_sign_and_el_nino_only_by_noaas_word(self):
        assert self._rows(el_nino=False)[1][0] == "Ocean running high"
        assert self._rows(el_nino=False, ocean_m=-.1)[1] == ("Ocean running low", "\u22120.3 ft")
        assert self._rows(el_nino=False, ocean_m=-.01)[1] == ("Ocean level", "0.0 ft")
        assert self._rows(pressure_m=-.05)[2] == ("High pressure", "\u22120.2 ft")
        assert self._rows(pressure_m=.01)[2] == ("Air pressure", "0.0 ft")

    def test_the_rows_always_add_up_to_the_line(self):
        for units, unit, per in (("imperial", "ft", 3.28084), ("metric", "m", 1)):
            digits = 1 if unit == "ft" else 2
            for k in range(120):
                over, rise, ocean, air = (-.3 + .0083 * k, .077, -.2 + .0047 * k, .22 - .0039 * k)
                rows = self._rows(units, over_m=over, rise_m=rise, ocean_m=ocean, pressure_m=air) if k % 12 == 0 else []
                if rows:
                    total = sum(float(v.replace("\u2212", "-").split()[0]) for _, v in rows)
                    assert abs(total - over * per) <= .5 * 10 ** -digits + 1e-9

    def test_the_line_opens_only_when_its_causes_are_known(self):
        whole = self._js(f"overLine({json.dumps(self.CASE)})")
        assert re.sub(r"<[^>]*>", "", whole).startswith("2.0 ft over the tide tables")
        assert "data-tover-head" in whole and 'aria-expanded="false"' in whole and " hidden>" in whole
        opened = self._js(f"overLine({json.dumps(self.CASE)}, {{note: 'Why.'}})", opened=True)
        assert 'aria-expanded="true"' in opened and " hidden" not in opened
        assert '<div class="tover-note">Why.</div>' in opened
        alone = self._js("overLine({over_m: -.1})")
        assert re.sub(r"<[^>]*>", "", alone) == "0.3 ft under the tide tables"
        assert "button" not in alone and "data-tover" not in alone
        assert self._js("[overLine(null), overLine({over_m: null})]") == ["", ""]

    def test_forecasts_line_is_the_picked_hours(self):
        """The hour's own pressure and whole, the other three the run's."""
        got = self._js("""(() => { globalThis.DATA = {tide_over: {rise_m: .077, ocean_m: .24, el_nino: true}};
          return [fcOver({height_m: 1, departure_m: .57, pressure_m: .2}), fcOver({height_m: 1}), fcOver({departure_m: .5})]; })()""")
        assert got == [{"rise_m": .077, "ocean_m": .24, "el_nino": True, "over_m": .57, "pressure_m": .2}, None, None]
        assert ('${past ? "" : overLine(fcOver(tide),\n        {note: "Pressure is NOAA\\u2019s forecast for this hour. '
                'The rest is carried from the gauge."})}') in SOURCE

    def test_lives_line_is_the_gauges_and_greys_with_it(self):
        assert "overLine(NOW.tide_over, {aged: agedAttr(tide.observed_utc)})" in SOURCE
        assert SOURCE.count("overLine(") == 3                   # the function and the two tabs' calls

    def test_the_harmonic_label_is_whole_on_both_tabs(self):
        """Owner, 2027-01-02: "Don't shorten the harmonic label"."""
        assert SOURCE.count("harmonicPill(") == 3
        line = SOURCE[SOURCE.index("function harmonicPill"):]
        assert "Harmonic" in line[:line.index("\n}")] or "Harmonic" in line[:400]

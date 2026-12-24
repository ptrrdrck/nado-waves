"""The Briefing's water quality map (owner's design, 2026-12-24): the seabed
cut for it (`forecast.briefmap`), and the page's own code for where it sits,
which station is picked first and what a pill says, run in Node."""

import json
import re
import shutil
import subprocess
from functools import lru_cache
from pathlib import Path

import pytest

from forecast import briefmap

ROOT = Path(__file__).resolve().parents[1]
PAGE = (ROOT / "app" / "forecast.html").read_text(encoding="utf-8")
STORED = json.loads((briefmap.SEABED_DIR / briefmap.FILE).read_text(encoding="utf-8"))
#: The county's positions, as read from its own map on 24 Dec 2026.
SITES = [("coronado_north", 32.685586, -117.194319), ("coronado_center", 32.68184, -117.18526),
         ("coronado_south", 32.674066, -117.1723), ("glorietta_bay", 32.67521446, -117.16818134)]


def lift(start: str, stop: str) -> str:
    a = PAGE.index(start)
    return PAGE[a:PAGE.index(stop, a)]


CODE = (lift("function wqNewest(B) {", "// THE MAP. ")
        + lift("const WQ_TOP = ", "// The seabed as one SVG")
        + lift("const WQ_REACH = ", "// The picked station's line opens")
        + lift("  const MAP_LOOKS = {", "  // The layer list")
        + f"const SITES = {json.dumps([{'id': i, 'at': [a, b]} for i, a, b in SITES])};\n")


@lru_cache(maxsize=None)
def run(expr: str):
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not available")
    out = subprocess.run([node, "-"], input=f"let WQ_SITES = [];\n{CODE}\nconsole.log(JSON.stringify({expr}));\n",
                         capture_output=True, text=True)
    assert out.returncode == 0, out.stderr[-1500:]
    return json.loads(out.stdout)


# ------------------------------------------------------------------ the picture

def test_the_picture_is_cut_from_the_seabed_stored_beside_it():
    """`python -m forecast.seabedvector` cuts it again; a new seabed under an
    old cut would draw two coasts for one beach."""
    assert briefmap.check() == []


def test_the_cut_covers_every_width_the_briefing_has():
    """A view past the box would show its square end. The map ends 59 px
    under South's station, its pill and words (measured, 2026-12-24), from a
    272 px screen's Briefing to the widest."""
    west, north, east, south = STORED["box"]
    lat, lon = STORED["origin"]
    for width, fit in run("Array.from({length: 961}, (_, i) => 240 + i).map((w) => [w, wqFit(SITES, w)])"):
        x, y = fit["left"] - lon * STORED["kx"], fit["top"] + lat * STORED["ky"]
        assert west <= x and x + width * fit["mpp"] <= east, width
        foot = max(at[1] for at in fit["at"]) + 65
        assert north <= y and y + foot * fit["mpp"] <= south, width


def test_every_station_is_inside_its_map_at_every_width():
    for width, fit in run("Array.from({length: 961}, (_, i) => 240 + i).map((w) => [w, wqFit(SITES, w)])"):
        assert all(17.9 <= x <= width - 89.9 and 25.9 <= y <= 230 for x, y in fit["at"]), width
        assert fit["mpp"] >= 9.4


def test_the_page_and_the_cut_are_one_plane():
    """The page's metres a degree place the stations, the cut's the coast."""
    assert run("[WQ_KX, WQ_KY]") == [STORED["kx"], STORED["ky"]]
    lat, _ = STORED["origin"]
    assert briefmap.scale(lat) == (STORED["kx"], STORED["ky"])


def test_the_pictures_colours_are_the_lines_only_look():
    """CSS variables, so the theme's change needs no redraw: the maps' own
    "Lines only" (`MAP_LOOKS.lines`; owner's pick, 2026-12-24), both themes,
    the water one colour at every depth."""
    for theme, blocks in (("light", 1), ("dark", 2)):
        look = run(f"MAP_LOOKS.lines.{theme}")
        assert look["shallow"] == look["deep"]
        rgb = ",".join(str(int(look["contour"][i:i + 2], 16)) for i in (1, 3, 5))
        opacity = f"{look['contourOpacity']:g}".lstrip("0")
        assert PAGE.count(f"--wq-land:{look['land']}; --wq-water:{look['shallow']};") == blocks
        assert PAGE.count(f"--wq-line:rgba({rgb},{opacity}); --wq-coast:{look['coast']}; "
                          f"--wq-coast-w:{look['coastWidth']};") == blocks
        assert f".wq-sea .line{{stroke:var(--wq-line);stroke-width:{look['contourWidth']:g}".replace("0.", ".") in PAGE
    assert ".wq-sea path{fill:var(--wq-water);" in PAGE and ".wq-sea .land{fill:var(--wq-land)}" in PAGE
    assert "stroke-width:var(--wq-coast-w)}" in PAGE and "--wq-b" not in PAGE


def test_simplifying_keeps_a_ring_closed_and_within_its_tolerance():
    ring = [(0, 0), (50, 1), (100, 0), (100, 100), (50, 101), (0, 100)]
    assert briefmap.simplify_ring(ring) == [(0, 0), (100, 0), (100, 100), (0, 100)]
    assert briefmap.simplify([(0, 0), (50, 9), (100, 0)]) == [(0, 0), (50, 9), (100, 0)]
    assert briefmap.clip_ring([(-10, -10), (10, -10), (10, 10), (-10, 10)], (0, 0, 5, 5)) != []
    assert briefmap.clip_ring([(10, 10), (20, 10), (20, 20)], (0, 0, 5, 5)) == []


def test_the_cut_needs_nothing_installed():
    """`forecast.seabedvector` runs it, and so can a bare Python."""
    source = (ROOT / "forecast" / "briefmap.py").read_text(encoding="utf-8")
    assert not re.search(r"^\s*(import|from) (numpy|shapely|contourpy)", source, re.M)


# ------------------------------------------------------------------- the picking

def newest(*rows, built="2026-12-24T05:10:00Z"):
    breaks = [{"id": i, "status": status, "open_since_utc": since if status == "Open" else None,
               "event": {"issued_utc": since} if status not in ("Open", None) else None,
               "sample": seen and {"date": "2026-12-23", "time": taken, "results": [{"first_seen_utc": seen}]}}
              for i, status, since, seen, taken in rows]
    return run(f"wqNewest({json.dumps({'built_utc': built, 'water_quality': {'breaks': breaks}})})")


def test_the_station_picked_first_is_the_one_most_recently_updated():
    """Owner's call, 2026-12-24: its status changing or its result coming in,
    whichever was last; results that came together, the one sampled last."""
    a = ("north", "Advisory", "2026-12-23T18:41:00Z", "2026-12-23T23:00:00Z", "08:25:00")
    b = ("center", "Open", "2026-12-24T00:37:00Z", "2026-12-23T23:00:00Z", "08:11:00")
    c = ("south", "Open", "2026-12-20T00:37:00Z", "2026-12-24T01:00:00Z", "07:52:00")
    assert newest(a, b, c) == "south" and newest(a, b) == "center"
    assert newest(a, ("bay", "Open", None, "2026-12-23T23:00:00Z", "07:39:00")) == "north"
    # A result this Briefing was built before is not news in it, and a status
    # not read has no time of its own.
    assert newest(a, b, c, built="2026-12-24T00:50:00Z") == "center"
    assert newest(("x", None, None, None, None), a) == "north"


def test_a_tap_takes_the_nearest_station_within_a_fingers_reach():
    """By where the finger landed (`WQ_DOWN`), not the click's own target."""
    expr = """(() => { WQ_SITES = [
        {id: "north", pill: {l: 10, t: 10, w: 60, h: 20}, words: {l: 80, t: 5, w: 80, h: 30}},
        {id: "center", pill: {l: 90, t: 50, w: 50, h: 20}, words: {l: 90, t: 75, w: 80, h: 30}}];
      const m = {getBoundingClientRect: () => ({left: 100, top: 200})};
      return [[95, 52], [120, 40], [95, 120], [300, 300]].map(([x, y]) => {
        WQ_DOWN = {clientX: 100 + x, clientY: 200 + y};
        return wqTapped({detail: 1, clientX: 0, clientY: 0}, m); }); })()"""
    assert run(expr) == ["center", "north", "center", None]


def test_a_pill_wears_its_status():
    tones = run('["Open", "Advisory", "Warning", "Closed", null].map(wqTone)')
    assert tones == ["wq-is-open", "wq-is-advisory", "wq-is-warning", "wq-is-closed", "wq-is-unread"]
    for tone in tones:
        assert f".{tone}{{" in PAGE, tone

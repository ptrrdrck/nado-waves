"""The mock: the patched page, wrapped as forecast.publish wraps it, with
everything but the Charts card off and the clock held at the data's."""
import json, re, subprocess, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(REPO))
from forecast import publish
S = Path(__file__).parent; site = Path(sys.argv[1])
subprocess.run([sys.executable, S / "patch_app.py", REPO / "app" / "forecast.html", site / "patched.tmp"], check=True)
subprocess.run([sys.executable, S / "patch_explore.py", site / "patched.tmp", site / "patched.tmp"], check=True)
subprocess.run([sys.executable, S / "patch_past.py", site / "patched.tmp", site / "patched.tmp"], check=True)
page = publish.repoint((site / "patched.tmp").read_text(encoding="utf-8"))
page = re.sub(r'"\.\./data/live/((?:windtide|forecast|trains|ensemble)_all\.json)"', r'"\1"', page)
assert "../data/live" not in page.split("<script>", 2)[2].split("</script>")[0].replace("data/live/forecast.json", ""), "a payload still points at the repo"
(site / "patched.tmp").unlink()
snap = max(json.load(open(site / f))["generated_utc"] for f in ("now.json", "windtide.json", "series.json"))
def one(old, new):
    global page
    assert page.count(old) == 1, (page.count(old), old[:80]); page = page.replace(old, new)
one("<title>Nado Waves</title>", "<title>Charts Lab</title>") if "<title>Nado Waves</title>" in page else None
# MOCK ONLY below. The map's own script is left out: there is no Swell card.
i = page.index("<script>\n// The Swell card's map"); j = page.index("</script>", i) + 9
page = page[:i] + page[j:]
one('CHART_OPEN = recall(KEEP.chartOpen) === "open";', 'CHART_OPEN = recall(KEEP.chartOpen) !== "closed";  // mock: opens unfolded\n  window.MOCK_READY && window.MOCK_READY();')
slots = lambda first, views: "[" + ", ".join(f'{{k: {first + k}, view: "{v}", whose: null, own: false, win: null, range: null}}' for k, v in enumerate(views)) + "]"
one("const CHARTS = {now: null, fc: null};", "// mock: opens on the charts under discussion\nconst CHARTS = {now: " + slots(101, ["wind", "departure", "height", "shore"])
    + ",\n  fc: " + slots(201, ["runs", "diff", "ensemble", "trains", "wind", "tide"]) + "};")
# MOCK ONLY: a list kept from before these charts had a history would hide them.
page = page.replace("`${KEEP.chartList}.${chain}`", '`${KEEP.chartList}.${chain === "fc" ? "fc-past" : chain}`')
head = (S / "mock_head.html").read_text().replace("__SNAP__", snap)
one('  <figure class="quote" id="quote" hidden></figure>', '  <figure class="quote" id="quote" hidden></figure>\n' + (S / "mock_foot.html").read_text())
one('<div class="wrap">', head + '\n<div class="wrap">')
out = publish.wrap(page, app_title="Charts Lab")
out = re.sub(r"<title>.*?</title>", '<title>Charts Lab</title>\n<meta name="claude:search" content="A working mock of the Charts card from a surf page: hourly wind, tide, tide departure and swell height charts for one stretch of coast, back to 2021 for wind. A person picks views, zooms by pinch or buttons, and picks a month, a season or the same season in every year for the shore direction chart. Plain cards with grey and ink line charts.">', out, count=1)
(site / "index.html").write_text(out, encoding="utf-8"); print("page", len(out), "snapshot", snap)

"""The exploration features (owner's picks, 2026-12-23), as edits on top of
patch_app.py's page: readable long views, standouts, the overview strip. LIVE
only: the forecast is nine days and has no archive. Every edit must match once."""
import sys
src, dst = sys.argv[1:3]
t = open(src, encoding="utf-8").read()
def rep(old, new, n=1):
    global t
    got = t.count(old)
    if got != n: raise SystemExit(f"{got} matches, wanted {n}: {old[:90]!r}")
    t = t.replace(old, new)

# ---- What each view says of its values --------------------------------------
# `say` writes one value, `ends` names the standouts it can list, `peak` is what
# they are ranked by where that is not the line itself, `beside` what a row adds.
rep('''      scale: "height",
      lines: [{cls: "main", label: main, values}],''', '''      scale: "height", say: height, ends: [["hi", "Biggest"]],
      lines: [{cls: "main", label: main, values}],''')
rep('''      scale: "height",
      lines: [...others, {cls: "main", label: name, values}],''', '''      scale: "height", say: height, ends: [["hi", "Biggest"]],
      lines: [...others, {cls: "main", label: name, values}],''')
rep('''      scale: "diff",
      lines: [{cls: "main", label: "North less South", values}],''', '''      scale: "diff", say: signedHeight, ends: [["hi", "North bigger"], ["lo", "South bigger"]],
      lines: [{cls: "main", label: "North less South", values}],''')
rep('''      scale: "window",
      lines: [{cls: "main", label: name, values}],''', '''      scale: "window", say: (v) => `${Math.round(100 * v)}%`, ends: [["hi", "Highest"], ["lo", "Lowest"]],
      lines: [{cls: "main", label: name, values}],''')
rep('''        scale: "speed", lines: [{cls: "main", label: `Wind at ${station}`, values: seen}], dots, lane,''',
    '''        scale: "speed", lines: [{cls: "main", label: `Wind at ${station}`, values: seen}], dots, lane,
        say: speed, ends: [["hi", "Strongest"]],
        peak: steps.map((s) => (s.seen ? (s.seen.gust != null ? s.seen.gust : s.seen.kt) : null)),
        beside: (i) => { const s = steps[i].seen; return (s.gust != null ? "gust" : "no gust")
          + (s.from != null ? `, from ${point(s.from)}` : ""); },''')
rep('''      scale: "dep", now, zero: true,''', '''      scale: "dep", now, zero: true, say: signedHeight, ends: [["hi", "Highest"], ["lo", "Lowest"]],''')
rep('''      scale: "tide", now,
      lines: [{cls: "main", label: "Measured", values: seen}],''', '''      scale: "tide", now, say: height, ends: [["hi", "Highest"], ["lo", "Lowest"]],
      lines: [{cls: "main", label: "Measured", values: seen}],''')

# ---- The three pieces --------------------------------------------------------
rep('// Dots in a crowd: over a few hundred,', r'''// LONG VIEWS (owner's pick, 2026-12-23). With more than LONG_H_PER_PX hours to a
// pixel an hourly line is a solid block, so each San Diego day, week or month
// becomes one step: a band from its lowest hour to its highest, and a line at
// its middle one (the median). The unit is the finest with LONG_BIN_PX of room.
// A period with no reading is a gap; one short of hours says how many. Gusts
// keep each period's strongest; directions become cells, stronger for more hours.
const LONG_H_PER_PX = 3.2, LONG_BIN_PX = 2, LONG_ROWS = 12;
const LONG_UNITS = [["day", 24], ["week", 168], ["month", 730.5]];
const mainLine = (spec) => spec.lines.find((ln) => ln.cls === "main");
function longUnit(spec, hours, plotW, always = false) {
  if (CHAIN === "fc" || !spec.say || (!always && hours / plotW <= LONG_H_PER_PX)) return null;
  return (LONG_UNITS.find(([, h]) => h * plotW / hours >= LONG_BIN_PX) || LONG_UNITS[2])[0];
}
function middleOf(list) {
  if (!list.length) return null;
  const v = list.slice().sort((p, q) => p - q), k = v.length >> 1;
  return v.length % 2 ? v[k] : (v[k - 1] + v[k]) / 2;
}
// Every period of a chart's hours, once per chart: {bins, of, top}, `of` each
// hour's period and `top` the fullest direction cell's share.
function longBins(spec, steps, unit) {
  const kept = spec.long || (spec.long = new Map());
  if (kept.has(unit)) return kept.get(unit);
  const main = mainLine(spec).values, rest = spec.lines.filter((ln) => ln.cls !== "main");
  const bins = [], of = new Int32Array(steps.length), t0 = Date.parse(steps[0].valid_utc);
  let key = null, b = null;
  for (let i = 0; i < steps.length; i++) {
    const d = CoastTime.at(t0 + i * HOUR_MS);
    const k = unit === "day" ? d.day : unit === "week" ? Math.floor((d.day + 3) / 7) : d.y * 12 + d.m;
    if (k !== key) {
      key = k;
      b = {i0: i, i1: i, vals: [], rest: rest.map(() => []), tracks: (spec.tracks || []).map(() => []),
           lo: null, hi: null, iLo: null, iHi: null, gust: null, iGust: null, cells: null, dirs: 0};
      bins.push(b);
    }
    b.i1 = i;
    of[i] = bins.length - 1;
    const v = main[i];
    if (v != null) {
      b.vals.push(v);
      if (b.lo == null || v < b.lo) { b.lo = v; b.iLo = i; }
      if (b.hi == null || v > b.hi) { b.hi = v; b.iHi = i; }
    }
    rest.forEach((ln, r) => { if (ln.values[i] != null) b.rest[r].push(ln.values[i]); });
  }
  const binAt = (i) => bins[of[Math.max(0, Math.min(steps.length - 1, Math.round(i)))]];
  (spec.tracks || []).forEach((tr, r) => tr.points.forEach((p) => binAt(p.i).tracks[r].push(p.v)));
  (spec.dots || []).forEach((d) => { const g = binAt(d.i); if (g.gust == null || d.v > g.gust) { g.gust = d.v; g.iGust = d.i; } });
  let top = 0, domain = null;
  if (spec.lane) {
    const pts = (spec.lane.points || spec.lane.values.map((v, i) => ({i, v}))).filter((p) => p.v != null);
    domain = spec.lane.domain || laneDomain(pts.map((p) => p.v), 0, pts.length - 1);
    pts.forEach((p) => {
      const g = binAt(p.i);
      g.cells = g.cells || Array(LONG_ROWS).fill(0);
      g.cells[Math.max(0, Math.min(LONG_ROWS - 1, Math.floor((p.v - domain[0]) / (domain[1] - domain[0]) * LONG_ROWS)))] += 1;
      g.dirs += 1;
    });
  }
  bins.forEach((g) => {
    g.n = g.vals.length;
    g.mid = middleOf(g.vals);
    g.rest = g.rest.map(middleOf);
    g.tracks = g.tracks.map(middleOf);
    delete g.vals;
    if (g.cells) top = Math.max(top, ...g.cells.map((c) => c / g.dirs));
  });
  const out = {unit, bins, of, top, domain};
  kept.set(unit, out);
  return out;
}
// The band as steps, one shape for each run of periods that hold anything.
function longBand(bins, X, Y, cls) {
  const f = (v) => v.toFixed(1);
  let d = "", run = [];
  const close = () => {
    if (run.length) {
      d += "M" + run.map((b) => `${f(X(b.i0 - 0.5))},${f(Y(b.hi))}L${f(X(b.i1 + 0.5))},${f(Y(b.hi))}`).join("L")
        + "L" + run.slice().reverse().map((b) => `${f(X(b.i1 + 0.5))},${f(Y(b.lo))}L${f(X(b.i0 - 0.5))},${f(Y(b.lo))}`).join("L") + "Z";
    }
    run = [];
  };
  bins.forEach((b) => { if (b.n) run.push(b); else close(); });
  close();
  return d ? `<path class="${cls}" d="${d}"/>` : "";
}
function longLine(bins, of, X, Y, cls) {
  const f = (v) => v.toFixed(1);
  let d = "", dots = "", run = [];
  const close = () => {
    if (run.length > 1) d += "M" + run.join("L");
    else if (run.length) dots += `<circle class="pt ${cls}" cx="${run[0].split(",")[0]}" cy="${run[0].split(",")[1]}" r="1.8"/>`;
    run = [];
  };
  bins.forEach((b) => {
    const v = of(b);
    if (v == null) close(); else run.push(`${f(X((b.i0 + b.i1) / 2))},${f(Y(v))}`);
  });
  close();
  return (d ? `<path class="ln ${cls}" d="${d}"/>` : "") + dots;
}
// A period's name, and what its readout says. The high says when it came.
function longName(steps, b, unit) {
  const ms = Date.parse(steps[b.i0].valid_utc), year = thisYear(ms) ? {} : {year: "numeric"};
  return unit === "month" ? CoastTime.text(ms, {month: "long", year: "numeric"})
    : unit === "week" ? `Week of ${CoastTime.text(ms, {month: "short", day: "numeric", ...year})}`
    : CoastTime.text(ms, {weekday: "short", month: "short", day: "numeric", ...year});
}
function longReadout(spec, steps, L, i) {
  const b = L.bins[L.of[i]], stamp = `<b>${longName(steps, b, L.unit)}</b>`;
  if (!b.n) return `${stamp} &middot; nothing held, left as a gap`;
  const alone = b.n === 1;
  const when = (k) => { const ms = Date.parse(steps[k].valid_utc); return L.unit === "day"
    ? CoastTime.text(ms, {hour: "numeric"}) + CoastTime.zone(ms) : CoastTime.text(ms, {month: "short", day: "numeric"}); };
  const total = b.i1 - b.i0 + 1, short = total - b.n;
  const others = spec.lines.filter((ln) => ln.cls !== "main");
  const parts = alone ? [`<span class="v">${spec.say(b.mid)}</span>, one hour held`]
    : [`<span class="v">middle ${spec.say(b.mid)}</span>`, `low ${spec.say(b.lo)}`, `high ${spec.say(b.hi)}, ${when(b.iHi)}`];
  if (b.gust != null) parts.push(`strongest gust ${spec.say(b.gust)}, ${when(b.iGust)}`);
  others.forEach((ln, r) => { if (ln.cls !== "slow" && b.rest[r] != null) parts.push(`${ln.label}${alone ? "" : " middle"} ${spec.say(b.rest[r])}`); });
  (spec.tracks || []).forEach((tr, r) => { if (b.tracks[r] != null) parts.push(`${tr.label} middle ${spec.say(b.tracks[r])}`); });
  if (short) parts.push(`${short.toLocaleString("en-US")} of ${total.toLocaleString("en-US")} hours missing`);
  return `${stamp} &middot; ${parts.join(" &middot; ")}`;
}
function longLegend(spec, L) {
  const items = [{cls: "main", label: `Middle of each ${L.unit}`}, {cls: "longband", label: "Its lowest to highest hour"},
    ...spec.lines.filter((ln) => ln.cls !== "main").map((ln) => ({cls: ln.cls, label: `${ln.label}, middle`})),
    ...(spec.tracks || []).map((tr) => ({cls: tr.cls, label: `${tr.label}, middle`}))];
  if ((spec.dots || []).length) items.push({cls: "gdot", label: "Strongest gust"});
  if (spec.lane) items.push({cls: "lanecell", label: `${spec.lane.arcs.length ? "Buoy peak from" : "Direction it blows from"}, stronger for more hours`});
  (spec.legend || []).filter((x) => x.cls === "winband").forEach((x) => items.push(x));
  return items;
}

// STANDOUTS (owner's pick, 2026-12-23): the five biggest moments in the dates
// on screen. A moment is a PEAK: no higher hour within `sep` either side, read
// over the whole record so the edge of the window never makes one, and the
// highest hour in view is always listed. So one storm is one row, not five of
// its hours. Tapping a row shows the days round it and picks the hour; the
// list keeps the dates it was drawn from until the reader moves the chart, and
// the same row, or Back, returns to them.
const STAND_N = 5;
const standOf = (key) => { const c = chartSlot(key); return c && (c.out || (c.out = {open: false, end: "hi", held: null, at: null})); };
function standouts(key, spec, steps, view) {
  const out = standOf(key);
  if (!out || !out.open || !spec.ends) return null;
  const t0 = Date.parse(steps[0].valid_utc), last = steps.length - 1;
  const idx = (ms) => Math.max(0, Math.min(last, Math.round((ms - t0) / HOUR_MS)));
  const a = out.held ? idx(out.held.from) : Math.max(0, Math.ceil(view.v0));
  const z = out.held ? idx(out.held.to) : Math.min(last, Math.floor(view.v1));
  const end = spec.ends.some(([id]) => id === out.end) ? out.end : spec.ends[0][0];
  const memo = spec.stand || (spec.stand = new Map()), id = `${a}|${z}|${end}`;
  if (!memo.has(id)) {
    if (memo.size > 40) memo.clear();
    const p = spec.peak || mainLine(spec).values, sign = end === "lo" ? -1 : 1;
    const sep = Math.round(Math.max(6, Math.min(72, (z - a) / 7)));
    // North bigger lists only hours North was.
    const fits = (v) => v != null && (spec.scale !== "diff" || v * sign > 0);
    const got = [];
    let best = -1, missing = 0;
    for (let i = a; i <= z; i++) {
      if (p[i] == null) missing += 1;
      if (!fits(p[i])) continue;
      const v = p[i] * sign;
      if (best < 0 || v > p[best] * sign) best = i;
      let peak = true;
      for (let j = Math.max(0, i - sep); peak && j <= Math.min(last, i + sep); j++) {
        if (j !== i && p[j] != null && (p[j] * sign > v || (p[j] * sign === v && j < i))) peak = false;
      }
      if (peak) got.push(i);
    }
    if (best >= 0 && !got.includes(best)) got.push(best);
    got.sort((x, y) => (p[y] - p[x]) * sign || x - y);
    memo.set(id, {a, z, missing, end, list: got.slice(0, STAND_N).map((i) => ({i, v: p[i]}))});
  }
  return memo.get(id);
}
function standoutsBody(key, spec, steps, view) {
  const S = standouts(key, spec, steps, view);
  if (!S) return "";
  const out = standOf(key), total = S.z - S.a + 1;
  const ends = spec.ends.length < 2 ? `<span class="so-end">${spec.ends[0][1]}</span>`
    : `<div class="ranges" role="group" aria-label="Which standouts">${spec.ends.map(([id, label]) =>
      `<button type="button" data-stand-end="${id}" aria-pressed="${id === S.end}">${label}</button>`).join("")}</div>`;
  const from = chartDay(steps[S.a].valid_utc), to = chartDay(steps[S.z].valid_utc);
  return `<div class="so-head">${ends}<span class="so-dates">${from === to ? from : `${from} to ${to}`}</span>`
    + (out.held ? `<button type="button" class="so-back" data-stand-back>Back</button>` : "") + `</div>`
    + (S.list.length ? `<ol class="so-list">${S.list.map(({i, v}, k) => { const iso = steps[i].valid_utc;
      return `<li><button type="button" data-stand="${iso}" aria-pressed="${!!out.held && out.at === iso}"><span class="so-n">${k + 1}</span>`
        + `<span class="so-what"><b>${spec.say(v)}</b>${spec.beside ? ` ${spec.beside(i)}` : ""}</span>`
        + `<span class="so-when">${chartDay(iso)}, ${CoastTime.text(Date.parse(iso), {hour: "numeric"})}${CoastTime.zone(Date.parse(iso))}</span></button></li>`; }).join("")}</ol>`
      : `<span class="chart-note">None in these dates.</span>`)
    + (S.missing ? `<span class="chart-note">${S.missing.toLocaleString("en-US")} of ${total.toLocaleString("en-US")} hours are missing, so a moment in them is not listed.</span>` : "");
}
// Shows the days round a standout, or puts back the dates it was listed from.
function standGo(key, iso) {
  const out = standOf(key), steps = chartSteps(key), view = chartView(steps, key), ms = Date.parse(iso);
  if (!iso || (out.held && out.at === iso)) {
    if (out.held) setWin(key, out.held.win);
    out.held = null; out.at = null; CHART_AT = null;
    return;
  }
  const t0 = view.t0;
  if (!out.held) out.held = {win: winOf(key), from: t0 + Math.max(0, Math.ceil(view.v0)) * HOUR_MS, to: t0 + Math.floor(view.v1) * HOUR_MS};
  const wide = (out.held.to - out.held.from) / HOUR_MS;
  const span = wide > 24 * 14 ? 168 : wide > 48 ? 24 : wide;
  const end = Math.min(t0 + view.last * HOUR_MS, Math.max(t0 + span * HOUR_MS, ms + span / 2 * HOUR_MS));
  if (span < wide) setWin(key, {from: end - span * HOUR_MS, to: end, follow: false});
  out.at = iso; CHART_AT = iso;
}

// THE OVERVIEW STRIP (owner's pick, 2026-12-23): the whole archive under each
// chart, every period's lowest to highest hour, with the dates on screen boxed.
// Drag the box to move them, an edge to widen or narrow them, or tap anywhere
// to go there. A chart with a strip asks for its archive as it is drawn.
const OVER = {h: 32, b: 15, least: 10, edge: 11};
const archiveState = (steps) => (steps.kind === "wt" ? WT_ALL_STATE : ALL_STATE);
function wantArchive(steps) { if (steps.kind === "wt") wantWT(); else wantAll(); }
const overX = (key, steps) => { const {w, l, r} = chartDims(key); return (i) => l + i / (steps.length - 1) * (w - l - r); };
function overviewBox(key, steps, view) {
  const {w, l, r} = chartDims(key), X = overX(key, steps), f = (v) => v.toFixed(1);
  let x0 = X(view.v0), x1 = X(view.v1);
  if (x1 - x0 < OVER.least) {
    const mid = Math.max(l + OVER.least / 2, Math.min(w - r - OVER.least / 2, (x0 + x1) / 2));
    x0 = mid - OVER.least / 2; x1 = mid + OVER.least / 2;
  }
  const grips = x1 - x0 < 36 ? "" : [x0, x1].map((x) => `<rect class="ov-grip" x="${f(x - 1.5)}" y="${OVER.h / 2 - 6}" width="3" height="12" rx="1.5"/>`).join("");
  return {x0, x1, svg: `<rect class="ov-off" x="${l}" y="1" width="${f(Math.max(0, x0 - l))}" height="${OVER.h - 2}"/>`
    + `<rect class="ov-off" x="${f(x1)}" y="1" width="${f(Math.max(0, w - r - x1))}" height="${OVER.h - 2}"/>`
    + `<rect class="ov-box" x="${f(x0)}" y="1" width="${f(x1 - x0)}" height="${OVER.h - 2}" rx="3"/>${grips}`};
}
const overviewSaid = (steps, view) => `${chartDay(steps[Math.max(0, Math.ceil(view.v0))].valid_utc)} to `
  + chartDay(steps[Math.min(steps.length - 1, Math.floor(view.v1))].valid_utc);
function overviewStrip(key, spec, steps, view) {
  if (CHAIN === "fc" || !spec.say || steps.length < 48) return "";
  if (CHART_OPEN) wantArchive(steps);
  const {w, l, r} = chartDims(key), last = steps.length - 1, plotW = w - l - r, f = (v) => v.toFixed(1);
  const frame = `<rect class="ov-frame" x="${l}" y="1" width="${plotW}" height="${OVER.h - 2}" rx="3"/>`;
  if (archiveState(steps) === "loading") {
    return `<div class="overview" aria-hidden="true"><svg class="over" viewBox="0 0 ${w} ${OVER.h + OVER.b}">${frame}`
      + `<text class="tick" x="${l + 6}" y="${OVER.h / 2 + 3.5}">Loading the archive…</text></svg></div>`;
  }
  const kept = spec.over || (spec.over = new Map());
  if (!kept.has(w)) {
    const L = longBins(spec, steps, longUnit(spec, last, plotW, true)), held = L.bins.filter((b) => b.n);
    const lo = Math.min(...held.map((b) => b.lo)), hi = Math.max(...held.map((b) => b.hi)), X = overX(key, steps);
    const Y = (v) => 4 + (OVER.h - 8) * (hi - v) / ((hi - lo) || 1);
    let edge = -Infinity;
    const ticks = timeTicks(steps, 0, last).map((tk) => {
      const x = X(tk.i), room = x - edge >= 34 && x < w - r - 22;
      if (room) edge = x;
      return `<line class="day" x1="${f(x)}" x2="${f(x)}" y1="1" y2="${OVER.h - 1}"/>`
        + (room ? `<text class="tick" x="${f(x + 3)}" y="${OVER.h + OVER.b - 4}">${tk.label}</text>` : "");
    }).join("");
    kept.clear();
    kept.set(w, `${ticks}${held.length ? longBand(L.bins, X, Y, "ov-band") : ""}`);
  }
  return `<div class="overview" data-overview role="slider" tabindex="0" aria-label="Dates on the chart, within the whole archive"`
    + ` aria-valuemin="0" aria-valuemax="${last}" aria-valuenow="${Math.round((view.v0 + view.v1) / 2)}" aria-valuetext="${overviewSaid(steps, view)}">`
    + `<svg class="over" viewBox="0 0 ${w} ${OVER.h + OVER.b}">${frame}${kept.get(w)}<g data-ov-win>${overviewBox(key, steps, view).svg}</g></svg></div>`;
}
// Puts a window where asked, kept inside the archive.
function chartMoveTo(key, steps, v0, span) {
  const last = steps.length - 1;
  const s = Math.min(last, Math.max(CHART_MIN_H, span)), a = Math.max(0, Math.min(last - s, v0));
  setChartView(steps, a, a + s, key);
}
let OVER_DRAG = null;
function wireOverview(strip) {
  const keyOf = (el) => el.closest("[data-chart]").getAttribute("data-chart");
  const at = (d, clientX) => {
    const box = d.el.getBoundingClientRect(), {w, l, r} = chartDims(d.key);
    return ((clientX - box.left) / box.width * w - l) / (w - l - r) * (d.steps.length - 1);
  };
  const draw = (d) => {
    const key = d.key;
    inChain("now", () => chartUpdate(d.body, chartIndex(d.steps)));
    d.moved = true;
    return key;
  };
  listen(strip, "pointerdown", (e) => {
    const el = e.target.closest("[data-overview]");
    if (!el || OVER_DRAG || GESTURE || (e.pointerType === "mouse" && e.button !== 0)) return;
    const key = keyOf(el), steps = chartSteps(key), view = chartView(steps, key), box = overviewBox(key, steps, view);
    const rect = el.getBoundingClientRect(), x = (e.clientX - rect.left) / rect.width * chartDims(key).w;
    const wide = box.x1 - box.x0 >= 36, slop = OVER.edge;
    const part = wide && Math.abs(x - box.x0) <= slop ? "from" : wide && Math.abs(x - box.x1) <= slop ? "to"
      : x >= box.x0 - slop && x <= box.x1 + slop ? "move" : "go";
    OVER_DRAG = {id: e.pointerId, el, key, steps, view, part, x0: e.clientX, y0: e.clientY, body: el.closest("[data-chart]"),
                 was: winOf(key), moved: false};
    // The page's own redraws wait while a gesture runs (`show`).
    GESTURE = {plot: el, body: OVER_DRAG.body, pointers: new Map(), kind: "overview", at: null};
    try { el.setPointerCapture(e.pointerId); } catch (err) { /* not capturable */ }
    if (e.pointerType === "mouse") e.preventDefault();
  });
  listen(strip, "pointermove", (e) => {
    const d = OVER_DRAG;
    if (!d || e.pointerId !== d.id || (!d.moved && Math.abs(e.clientX - d.x0) < 4)) return;
    const {v0, v1} = d.view, span = v1 - v0, by = at(d, e.clientX) - at(d, d.x0), last = d.steps.length - 1;
    if (d.part === "from") { const a = Math.max(0, Math.min(v1 - CHART_MIN_H, v0 + by)); setChartView(d.steps, a, v1, d.key); }
    else if (d.part === "to") { const z = Math.min(last, Math.max(v0 + CHART_MIN_H, v1 + by)); setChartView(d.steps, v0, z, d.key); }
    else if (d.part === "move") chartMoveTo(d.key, d.steps, v0 + by, span);
    else chartMoveTo(d.key, d.steps, at(d, e.clientX) - span / 2, span);
    draw(d);
  });
  const end = (e) => {
    const d = OVER_DRAG;
    if (!d || e.pointerId !== d.id) return;
    OVER_DRAG = null;
    GESTURE = null;
    // A vertical swipe that began here is the page's scroll: nothing moves.
    if (e.type === "pointercancel") setWin(d.key, d.was);
    else if (!d.moved && d.part === "go") {
      const span = d.view.v1 - d.view.v0;
      chartMoveTo(d.key, d.steps, at(d, e.clientX) - span / 2, span);
    }
    keepCharts();
    show();
  };
  listen(strip, "pointerup", end);
  listen(strip, "pointercancel", end);
  listen(strip, "keydown", (e) => {
    const el = e.target.closest("[data-overview]");
    if (!el) return;
    const key = keyOf(el), steps = chartSteps(key), view = chartView(steps, key), span = view.v1 - view.v0;
    const to = {ArrowLeft: view.v0 - span, ArrowRight: view.v0 + span, PageUp: view.v0 - span * 7, PageDown: view.v0 + span * 7,
                Home: 0, End: steps.length - 1 - span}[e.key];
    if (to == null) return;
    e.preventDefault();
    chartMoveTo(key, steps, to, span);
    keepCharts();
    chartRedraw(`[data-chart="${key}"] [data-overview]`);
  });
  listen(strip, "click", (e) => {
    const hit = e.target.closest("[data-stand-open], [data-stand-end], [data-stand], [data-stand-back], [data-chart-latest]");
    if (!hit) return;
    const key = keyOf(hit), out = standOf(key), on = `[data-chart="${key}"] `;
    if (hit.hasAttribute("data-stand-open")) {
      if (out.open && out.held) standGo(key, null);
      out.open = !out.open;
      chartRedraw(`${on}[data-stand-open]`, {scroll: false});
    } else if (hit.hasAttribute("data-stand-end")) {
      if (out.held) standGo(key, null);
      out.end = hit.getAttribute("data-stand-end");
      chartRedraw(`${on}[data-stand-end="${out.end}"]`, {scroll: false});
    } else if (hit.hasAttribute("data-chart-latest")) {
      const view = chartView(chartSteps(key), key);
      out.held = null; out.at = null; CHART_AT = null;
      setChartRange(view.v1 - view.v0, key);
      keepCharts();
      chartRedraw(`${on}[data-overview]`, {scroll: false});
    } else {
      const iso = hit.getAttribute("data-stand");
      standGo(key, iso);
      chartRedraw(iso ? `${on}[data-stand="${iso}"]` : `${on}[data-stand-open]`, {scroll: false});
    }
    // The plot, if the list's rows had pushed it off the top.
    const plot = strip.querySelector(`${on}.readout`);
    if (plot && !hit.hasAttribute("data-stand-open") && plot.getBoundingClientRect().top < 84) {
      plot.scrollIntoView({block: "start", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth"});
    }
  });
}

// Dots in a crowd: over a few hundred,''')

# With no hour picked, a chart moved off its newest hour reads out the newest
# one on screen. A picked hour is the tab's, and stays.
rep('''function chartMoving(key, at, steps, view) {
''', '''function hourShown(steps, at, view) {
  const picked = CHART_AT != null && steps[at] && steps[at].valid_utc === CHART_AT;
  if (CHAIN === "fc" || picked || (at >= view.v0 - 0.5 && at <= view.v1 + 0.5)) return at;
  return Math.max(0, Math.min(steps.length - 1, Math.floor(view.v1)));
}
function chartMoving(key, at, steps, view) {
  at = hourShown(steps, at, view);
''')
rep('''    const from = chartIndex(steps);
    const selector''', '''    const from = hourShown(steps, chartIndex(steps), view);
    const selector''')
# In a long view the arrow keys step a period, as a tap picks one.
rep('''      const to = e.key === "ArrowLeft" ? Math.max(0, from - 1)''', '''      const dims = chartDims(key), unit = longUnit(chartSpec(paneOf(key), chartModeFor(key), steps), span, dims.w - dims.l - dims.r);
      const L = unit ? longBins(chartSpec(paneOf(key), chartModeFor(key), steps), steps, unit) : null;
      const beside = L && L.bins[L.of[from] + (e.key === "ArrowLeft" ? -1 : 1)];
      const to = L && (e.key === "ArrowLeft" || e.key === "ArrowRight")
          ? (beside ? steps.findIndex((s) => s.valid_utc === pickedHour(key, steps, beside.i0)) : from)
        : e.key === "ArrowLeft" ? Math.max(0, from - 1)''')

# ---- Drawing them ------------------------------------------------------------
rep('''  const Y = (v) => t + (bottom - t) * (hi - Math.max(lo, Math.min(hi, v))) / (hi - lo);
  const f = (v) => v.toFixed(1);

  const grid = ticks.map((tk) => {
    const y = f(Y(tk.at));
    const cls = spec.zero && tk.at === 0 ? "zero" : "grid";
    return `<line class="${cls}" x1="${l}" x2="${w - r}" y1="${y}" y2="${y}"/>`
      + `<text class="tick ytick" x="${l + 2}" y="${f(Y(tk.at) - 3)}">${svgSigned(tk.text)}</text>`;
  }).join("");''', '''  const Y = (v) => t + (bottom - t) * (hi - Math.max(lo, Math.min(hi, v))) / (hi - lo);
  const f = (v) => v.toFixed(1);
  // A long view's periods in sight; its scales are written over its band.
  const unit = longUnit(spec, v1 - v0, plotW);
  const L = unit ? longBins(spec, steps, unit) : null;
  const seen = L ? L.bins.slice(L.of[a], L.of[z] + 1) : [];
  let over = "";

  const grid = ticks.map((tk) => {
    const y = f(Y(tk.at));
    const cls = spec.zero && tk.at === 0 ? "zero" : "grid";
    const text = `<text class="tick ytick" x="${l + 2}" y="${f(Y(tk.at) - 3)}">${svgSigned(tk.text)}</text>`;
    if (L) over += text;
    return `<line class="${cls}" x1="${l}" x2="${w - r}" y1="${y}" y2="${y}"/>` + (L ? "" : text);
  }).join("");''')
rep('if (spec.night && n > 1) {', 'if (spec.night && n > 1 && !L) {')
rep('''  for (let i = a; i <= z; i++) {
    if (!steps[i].gap) continue;''', '''  for (let k = 0; k < seen.length; k++) {
    if (seen[k].n) continue;
    const from = seen[k].i0;
    while (k + 1 < seen.length && !seen[k + 1].n) k++;
    bands += `<rect class="gapband" x="${f(X(from - 0.5))}" y="${t}" width="${f(X(seen[k].i1 + 0.5) - X(from - 0.5))}" height="${bottom - t}"/>`;
  }
  for (let i = L ? z + 1 : a; i <= z; i++) {
    if (!steps[i].gap) continue;''')
rep('''  const lines = (spec.tracks || []).map((tr) => trackPath''', '''  const lines = L ? longBand(seen, X, Y, "longband")
    + (spec.tracks || []).map((tr, k) => longLine(seen, (b) => b.tracks[k], X, Y, tr.cls)).join("")
    + spec.lines.filter((ln) => ln.cls !== "main").map((ln, k) => longLine(seen, (b) => b.rest[k], X, Y, ln.cls)).join("")
    + longLine(seen, (b) => b.mid, X, Y, "main")
    : (spec.tracks || []).map((tr) => trackPath''')
rep('''    const [d0, d1] = spec.lane.domain || laneDomain(pts.map((p) => p.v), 0, pts.length - 1);''',
    '''    const [d0, d1] = L ? L.domain : spec.lane.domain || laneDomain(pts.map((p) => p.v), 0, pts.length - 1);''')
rep('''        laneGrid += `<text class="tick ytick" x="${l + 2}" y="${f(D(g) - 3)}">${point(g % 360)}</text>`;''',
    '''        const text = `<text class="tick ytick" x="${l + 2}" y="${f(D(g) - 3)}">${point(g % 360)}</text>`;
        if (L) over += text; else laneGrid += text;''')
rep('''    const seen = new Set(), marks = [];
    pts.forEach(({i, v, cls}) => {
      const x = X(i), y = D(v), key = `${Math.round(x)}|${Math.round(y)}|${cls || ""}`;
      if (seen.has(key)) return;
      seen.add(key);
      marks.push({x, y, r: 1.5, cls: cls || "dir"});
    });
    lane += dotMarks(marks);
    if (at >= v0 - 0.5 && at <= v1 + 0.5) {''', '''    const drawn = new Set(), marks = [];
    (L ? [] : pts).forEach(({i, v, cls}) => {
      const x = X(i), y = D(v), key = `${Math.round(x)}|${Math.round(y)}|${cls || ""}`;
      if (drawn.has(key)) return;
      drawn.add(key);
      marks.push({x, y, r: 1.5, cls: cls || "dir"});
    });
    lane += dotMarks(marks);
    seen.filter((b) => b.cells).forEach((b) => b.cells.forEach((c, k) => {
      if (!c) return;
      const x = X(b.i0 - 0.5), high = LANE.h / LONG_ROWS;
      lane += `<rect class="lanecell" x="${f(x)}" y="${f(top + LANE.h - (k + 1) * high)}" width="${f(X(b.i1 + 0.5) - x)}" height="${f(high)}" opacity="${(c / b.dirs / L.top).toFixed(2)}"/>`;
    }));
    if (!L && at >= v0 - 0.5 && at <= v1 + 0.5) {''')
rep('''  const dots = dotMarks((spec.dots || []).filter((d) => d.i >= a && d.i <= z)''', '''  const dots = L ? seen.filter((b) => b.gust != null)
    .map((b) => `<circle class="gust" cx="${f(X((b.i0 + b.i1) / 2))}" cy="${f(Y(b.gust))}" r="1.6"/>`).join("")
    : dotMarks((spec.dots || []).filter((d) => d.i >= a && d.i <= z)''')
rep('''  const cross = at >= v0 - 0.5 && at <= v1 + 0.5
    ? `<line class="cross"''', '''  const mine = L && L.bins[L.of[at]];
  const cross = mine ? (mine.i1 >= v0 && mine.i0 <= v1
    ? `<rect class="longhot" x="${f(X(mine.i0 - 0.5))}" y="${t}" width="${f(Math.max(2, X(mine.i1 + 0.5) - X(mine.i0 - 0.5)))}" height="${floor - t}"/>`
      + (mine.n ? `<circle class="hot" cx="${f(X((mine.i0 + mine.i1) / 2))}" cy="${f(Y(mine.mid))}" r="3.5"/>` : "") : "")
    : at >= v0 - 0.5 && at <= v1 + 0.5
    ? `<line class="cross"''')
rep('''  const label = `${spec.says} From ${chartClock''', '''  // The standouts' numbers, each over its own hour.
  const S = CHAIN === "fc" ? null : standouts(id, spec, steps, view);
  const spots = !S ? [] : S.list.map((p, k) => ({k, x: X(p.i), y: Y(p.v), i: p.i})).filter((p) => p.i >= v0 && p.i <= v1)
    .sort((p, q) => p.x - q.x);
  const groups = [];
  spots.forEach((p) => {
    const g = groups[groups.length - 1];
    if (g && p.x - g[g.length - 1].x < 12) g.push(p); else groups.push([p]);
  });
  // Every ring first, so close dots merge and none is cut by its neighbour's.
  const ring = (cls, r) => spots.map((p) => `<circle class="${cls}" cx="${f(p.x)}" cy="${f(p.y)}" r="${r}"/>`).join("");
  const nums = ring("so-ring", 4.5) + ring("so-dot", 3) + groups.map((g) => {
    const under = S.end === "lo", y = under ? Math.max(...g.map((p) => p.y)) : Math.min(...g.map((p) => p.y));
    const ks = g.map((p) => p.k + 1).sort((p, q) => p - q), run = ks.length > 2 && ks[ks.length - 1] - ks[0] === ks.length - 1;
    const text = run ? `${ks[0]}\u2013${ks[ks.length - 1]}` : ks.join(", "), half = 3 + 3 * text.length;
    const x = Math.max(l + half, Math.min(w - r - half, (g[0].x + g[g.length - 1].x) / 2));
    return `<text class="so-num" x="${f(x)}" y="${f(under ? Math.min(bottom - 2, y + 14) : Math.max(t + 5, y - 6))}" text-anchor="middle">${text}</text>`;
  }).join("");
  const label = `${spec.says} From ${chartClock''')
rep('''    + sides + `</svg>`;
}

function chartReadout''', '''    + over + nums + sides + `</svg>`;
}

function chartReadout''')
rep(', hourly. Arrow keys step `', '${L ? `, by the ${unit}` : ", hourly"}. Arrow keys step `')

# ---- The card round them -----------------------------------------------------
rep('''    readout: `<div>${chartReadout(spec, at, steps)}</div>`,''', '''    readout: `<div>${L ? longReadout(spec, steps, L, at) : chartReadout(spec, at, steps)}</div>`,''')
rep('''  const note = chartNote(steps, key);
  return {''', '''  const note = chartNote(steps, key);
  const {w, l, r} = chartDims(key), unit = longUnit(spec, view.v1 - view.v0, w - l - r);
  const L = unit ? longBins(spec, steps, unit) : null;
  const out = CHAIN !== "fc" && spec.ends ? standOf(key) : null, W = winOf(key);
  return {
    legend: chartLegend(L ? {...spec, legend: longLegend(spec, L)} : spec),
    stand: CHAIN === "fc" ? "" : standoutsBody(key, spec, steps, view) + (note ? `<span class="chart-note">${note}</span>` : ""),
    over: () => overviewStrip(key, spec, steps, view),''')
rep('''    under: `<div class="ranges" role="group" aria-label="How much time this chart shows">${chartRanges(key)}</div>`''',
    '''    under: `<div class="under-row">`
      + (out ? `<button type="button" class="so-toggle" data-stand-open aria-expanded="${out.open}">Standouts<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4.5 6.5 8 10l3.5-3.5"/></svg></button>` : "")
      + `<span class="grow"></span>`
      + (CHAIN !== "fc" && W && !W.follow ? `<button type="button" class="chart-latest" data-chart-latest>Latest</button>` : "")
      + `<div class="ranges" role="group" aria-label="How much time this chart shows">${chartRanges(key)}</div></div>`''')
rep('''      + (note ? `<span class="chart-note">${note}</span>` : ""),''', '''      + (note && CHAIN === "fc" ? `<span class="chart-note">${note}</span>` : ""),''')
rep('''    <div class="under">${moving.under}</div>
    ${chartLegend(spec)}''', '''    ${moving.over()}
    <div class="under">${moving.under}</div>
    <div class="so" data-stand-list>${moving.stand}</div>
    <div class="legend-slot">${moving.legend}</div>''')
rep('''  body.querySelector(".under").innerHTML = moving.under;
}''', '''  body.querySelector(".under").innerHTML = moving.under;
  // Only what changed: the pointer may be over the list, or holding the strip.
  const put = (sel, html) => { const el = body.querySelector(sel); if (el && el.kept !== html) { el.innerHTML = html; el.kept = html; } };
  put(".legend-slot", moving.legend);
  put("[data-stand-list]", moving.stand);
  const strip = body.querySelector("[data-overview]"), win = strip && strip.querySelector("[data-ov-win]");
  if (win) {
    const view = chartView(steps, key);
    win.innerHTML = overviewBox(key, steps, view).svg;
    strip.setAttribute("aria-valuenow", Math.round((view.v0 + view.v1) / 2));
    strip.setAttribute("aria-valuetext", overviewSaid(steps, view));
  }
}''')
# A width change redraws the strip too, not only its box.
rep('''    if (steps && steps.length > 1) chartUpdate(body, chartIndex(steps));
  });''', '''    if (steps && steps.length > 1) {
      chartUpdate(body, chartIndex(steps));
      const strip = body.querySelector(".overview");
      if (strip) strip.outerHTML = overviewStrip(id, chartSpec(paneOf(id), chartModeFor(id), steps), steps, chartView(steps, id));
    }
  });''')
rep('''    wireCharts(strip);
''', '''    wireCharts(strip);
    if (chain === "now") wireOverview(strip);
''')

# ---- Moving by hand lets a standout go; the buttons keep the reader's place --
rep('''function setChartView(steps, v0, v1, key) {
''', '''function setChartView(steps, v0, v1, key) {
  standLetGo(key);
''')
rep('''function setChartRange(hours, key) {
''', '''// The reader moved the chart: the list is the dates on screen again.
function standLetGo(key) {
  const c = chartSlot(key);
  if (c && c.out && c.out.held) { c.out.held = null; c.out.at = null; }
}
function setChartRange(hours, key) {
  standLetGo(key);
''')
rep('''      setChartRange(rg.hours, key);
      keepCharts();''', '''      // Round the picked hour where it is on screen, or the middle of dates the
      // reader has moved to; else to the newest hour, as ever. Latest goes back.
      const steps = chartSteps(key), view = CHAIN !== "fc" && steps.length > 1 ? chartView(steps, key) : null;
      const at = view && CHART_AT ? steps.findIndex((s) => s.valid_utc === CHART_AT) : -1;
      const mid = !view || !isFinite(rg.hours) ? null : at >= view.v0 && at <= view.v1 ? at
        : winOf(key) && !winOf(key).follow ? (view.v0 + view.v1) / 2 : null;
      if (mid == null) setChartRange(rg.hours, key);
      else chartMoveTo(key, steps, mid - rg.hours / 2, rg.hours);
      keepCharts();''')
rep('''  const follow = !W || W.follow;
  return chartRangeList()''', '''  const follow = !W || W.follow || CHAIN !== "fc";
  return chartRangeList()''')
# In a long view a tap picks a period: its highest hour stands for it.
rep('''// The hour the chart reads out: the one the reader picked,''', '''function pickedHour(key, steps, i) {
  if (CHAIN === "fc") return steps[i].valid_utc;
  const spec = chartSpec(paneOf(key), chartModeFor(key), steps), view = chartView(steps, key), {w, l, r} = chartDims(key);
  const unit = longUnit(spec, view.v1 - view.v0, w - l - r);
  if (!unit) return steps[i].valid_utc;
  const L = longBins(spec, steps, unit), b = L.bins[L.of[i]];
  return steps[b.iGust != null && b.gust >= b.hi ? b.iGust : b.iHi != null ? b.iHi : i].valid_utc;
}

// The hour the chart reads out: the one the reader picked,''')
rep('''        CHART_AT = steps[g.at].valid_utc;''', '''        CHART_AT = pickedHour(idOf(g.plot), steps, g.at);''')
rep('''        const hour = steps[hourAtX(plotX(g.plot, p.x), chartView(steps, idOf(g.plot)), steps.length, plotUnits(g.plot))].valid_utc;''',
    '''        const hour = pickedHour(idOf(g.plot), steps, hourAtX(plotX(g.plot, p.x), chartView(steps, idOf(g.plot)), steps.length, plotUnits(g.plot)));''')

# ---- Style -------------------------------------------------------------------
rep('''.chart .range-menu{display:flex;''', '''/* A long view: the band in the page's stronger line grey, the middle in ink. */
.series .longband,.over .ov-band{fill:var(--line-strong)}
.series .longband{opacity:.75}
.series .longhot{fill:var(--ink);opacity:.12}
.series .lanecell{fill:var(--ink)}
.chart .legend .sw.longband{height:9px;border-radius:2px;background:var(--line-strong);opacity:.75}
.chart .legend .sw.lanecell{height:9px;width:14px;border-radius:2px;background:linear-gradient(90deg,transparent,var(--ink))}
.legend-slot{display:contents}
/* The overview strip: the dates on screen boxed in ink, the rest dimmed. */
.chart .overview{touch-action:pan-y;-webkit-user-select:none;user-select:none;cursor:pointer;border-radius:4px}
.chart .overview:focus-visible{outline:2px solid var(--surf);outline-offset:1px}
.over{display:block;width:100%;height:auto;overflow:visible;pointer-events:none}
.over .ov-frame{fill:var(--paper)}
.over .day{stroke:var(--line);stroke-width:1}
.over .tick{font-size:10px;fill:var(--faint);font-variant-numeric:tabular-nums}
.over .ov-band{fill:var(--soft)}
.over .ov-off{fill:var(--paper);opacity:.6}
.over .ov-box{fill:none;stroke:var(--ink);stroke-width:1.5}
.over .ov-grip{fill:var(--ink)}
/* The row under a chart, and the standouts it opens. */
.chart .under-row{display:flex;align-items:center;gap:2px;align-self:stretch}
.chart .under-row .grow{flex:1}
.so-toggle,.chart-latest,.so-back{font:inherit;font-size:12px;font-weight:600;padding:2px 9px;border:0;border-radius:6px;
  cursor:pointer;background:transparent;color:var(--soft)}
.so-toggle{display:inline-flex;align-items:center;gap:3px;padding-left:2px}
.so-toggle svg{width:14px;height:14px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.so-toggle[aria-expanded="true"]{color:var(--ink)}
.so-toggle[aria-expanded="true"] svg{transform:rotate(180deg)}
.chart-latest,.so-back{color:var(--surf)}
.so-toggle:focus-visible,.chart-latest:focus-visible,.so-back:focus-visible,.so-list button:focus-visible{outline:2px solid var(--surf);outline-offset:1px}
.so:empty{display:none}
.so{display:flex;flex-direction:column;gap:4px}
.so-head{display:flex;align-items:center;flex-wrap:wrap;gap:2px 8px;font-size:13px;color:var(--soft)}
.so-end{font-weight:600;color:var(--ink)}
.so-back{margin-left:auto;font-size:13px}
.so-list{list-style:none;margin:0;padding:0;border-top:1px solid var(--line)}
.so-list button{display:flex;align-items:baseline;gap:8px;width:100%;min-height:40px;padding:10px 6px 10px 2px;border:0;
  border-bottom:1px solid var(--line);background:none;font:inherit;font-size:14px;line-height:1.35;color:var(--soft);text-align:left;cursor:pointer}
.so-list button[aria-pressed="true"]{background:var(--paper)}
.so-n{flex:none;width:14px;font-weight:700;color:var(--ink);font-variant-numeric:tabular-nums}
.so-what{flex:1 1 auto;min-width:0}
.so-what b{color:var(--ink);font-weight:600}
.so-when{flex:none;font-variant-numeric:tabular-nums}
.series .so-ring{fill:var(--card)} .series .so-dot{fill:var(--ink)}
.series .so-num{font-size:11px;font-weight:700;fill:var(--ink);paint-order:stroke;stroke:var(--card);stroke-width:3px;stroke-linejoin:round}
.charts-card .readout{scroll-margin-top:92px}
.chart .range-menu{display:flex;''')
open(dst, "w", encoding="utf-8").write(t)
print("explore ok", len(t))

"""The Forecast tab's history (owner's ask, 2026-12-23), as edits on top of
patch_explore.py's page: every hour the forecast log holds, beside what was
measured; how far ahead the forecast was made; the ensemble at the buoy since
2023. Every edit must match once."""
import re, sys
src, dst = sys.argv[1:3]
t = open(src, encoding="utf-8").read()
def rep(old, new, n=1):
    global t
    got = t.count(old)
    if got != n: raise SystemExit(f"past: {got} matches, wanted {n}: {old[:90]!r}")
    t = t.replace(old, new)

# ---- The files ---------------------------------------------------------------
rep('const WINDTIDE_SOURCE = PARAM.get("windtide")', '''const PAST_SOURCE = {
  forecast: PARAM.get("forecast_all") || "../data/live/forecast_all.json",
  trains: PARAM.get("trains_all") || "../data/live/trains_all.json",
  ensemble: PARAM.get("ensemble_all") || "../data/live/ensemble_all.json",
};
const WINDTIDE_SOURCE = PARAM.get("windtide")''')
rep('''let FC_STEPS = [], FC_KEY = "";
''', '''// THE FORECAST'S HISTORY (owner's ask, 2026-12-23: "a longer historical forecast
// vs measured experience"). Every third hour since the forecast log began, and
// for each what the page said of it: at the hour itself (`latest`, the last
// forecast before it) and 1, 3 and 5 days before. Three files, each asked for
// by the charts that draw it: the heights, wind and tide; the swell trains; and
// GEFS-Wave at the buoy, whose archive goes back to 2023. As shown then, never
// rebuilt; an hour nothing covered is a gap.
const LEADS = [[0, "Latest"], [1, "1 day"], [3, "3 days"], [5, "5 days"]];
const PAST = {forecast: {got: null, state: "idle"}, trains: {got: null, state: "idle"}, ensemble: {got: null, state: "idle"}};
function wantPast(name) {
  const p = PAST[name];
  if (p.state !== "idle") return;
  p.state = "loading";
  const land = (got) => { p.got = got && got.start_utc ? got : null; p.state = p.got ? "loaded" : "failed"; show(); };
  fetch(fresh(PAST_SOURCE[name]), {cache: "no-store"}).then((r) => (r.ok ? r.json() : null)).then(land).catch(() => land(null));
}
const pastKey = () => ["forecast", "trains", "ensemble"].map((n) => (PAST[n].got ? PAST[n].got.generated_utc : "")).join("|");
const metres = (list, k) => (list && list[k] != null ? list[k] / 1000 : null);
const NO_SIDE = {breaks: {}, buoy: null};
// The run's hours with every logged hour before them.
let FC_LONG = [];
function fcLongSteps() {
  const near = fcSteps(), A = PAST.forecast.got, T = PAST.trains.got;
  const key = `${FC_KEY}|${pastKey()}`;
  if (FC_LONG.key === key) return FC_LONG;
  let out = near.slice();
  if (A && near.length > 1) {
    const t0 = Date.parse(A.start_utc), per = A.step_h * HOUR_MS, first = Math.round((Date.parse(near[0].valid_utc) - t0) / per);
    const gaps = new Set(A.gaps);
    const ahead = (k) => Object.fromEntries(LEADS.slice(1).map(([d]) => [d, {buoy: metres(A.hs_mm[d].buoy, k),
      breaks: Object.fromEntries(ORDER.map((id) => [id, metres(A.hs_mm[d][id], k)]))}]));
    const train = ([hs, period_s, ws, ...heads]) => ({hs_m: hs / 1000, period_s, wind_sea: !!ws, from_deg: heads.length ? heads[0] : null,
      lobes: heads.length > 1 ? heads.map((h) => [h]) : []});
    const trains = (id, k) => { const got = T && T.trains[id] && T.trains[id][k]; return got ? got.map(train) : null; };
    const side = (id, k) => ({hs_m: metres(A.hs_mm[0][id], k), trains: trains(id, k)});
    const older = [];
    for (let k = 0; k < first; k++) {
      const held = k < A.past && !gaps.has(k) && metres(A.observed_mm.buoy, k) != null;
      older.push({valid_utc: isoHour(t0 + k * per), from: "past", lead_h: null, cycle_utc: null, run: NO_SIDE,
        shown: k < A.past ? {buoy: side("buoy", k), breaks: Object.fromEntries(ORDER.map((id) => [id, side(id, k)]))} : NO_SIDE,
        observed: held ? {buoy: metres(A.observed_mm.buoy, k), breaks: Object.fromEntries(ORDER.map((id) => [id, metres(A.observed_mm[id], k)]))} : null,
        state: held ? "value" : gaps.has(k) ? "gap" : "none", earlier: [], ens: null, ahead: ahead(k)});
    }
    out = older.concat(near.map((st, i) => ({...st, ahead: ahead(first + i)})));
  }
  out.kind = "fc";
  out.key = key;
  return (FC_LONG = out);
}
// The ensemble's own hours: its archive is three years longer than the log.
let ENS_LONG = [];
function ensSteps() {
  const fcs = fcLongSteps(), A = PAST.ensemble.got, key = `ens|${fcs.key}`;
  if (ENS_LONG.key === key) return ENS_LONG;
  let out = fcs.slice();
  if (A && fcs.length > 1) {
    const t0 = Date.parse(A.start_utc), per = A.step_h * HOUR_MS, first = Math.round((Date.parse(fcs[0].valid_utc) - t0) / per);
    const of = (d, k) => { const m = metres(A.leads[d].mean_mm, k); return m == null ? null : {hs_mean_m: m, hs_spread_m: metres(A.leads[d].spread_mm, k)}; };
    const ahead = (k) => Object.fromEntries(LEADS.slice(1).map(([d]) => [d, of(d, k)]));
    out = [];
    for (let k = 0; k < first; k++) {
      const seen = metres(A.observed_mm, k);
      out.push({valid_utc: isoHour(t0 + k * per), from: "past", run: NO_SIDE, shown: NO_SIDE, observed: seen == null ? null : {buoy: seen, breaks: {}},
        state: seen == null ? "gap" : "value", earlier: [], ens: of(0, k), ensAhead: ahead(k)});
    }
    // A run is out six hours after it starts: an hour gone by has the run that
    // was out by then, never its own first hours read back.
    fcs.forEach((st, i) => out.push({...st, ens: (st.from === "past" && of(0, first + i)) || st.ens, ensAhead: ahead(first + i)}));
  }
  out.kind = "ens";
  out.key = key;
  return (ENS_LONG = out);
}
// The hours a line covers, first reading to last: outside them nothing is missing.
function dueWithin(values) {
  let a = 0, z = values.length - 1;
  while (a <= z && values[a] == null) a++;
  while (z >= a && values[z] == null) z--;
  return (i) => i >= a && i <= z;
}
let FC_STEPS = [], FC_KEY = "";
''')
rep('''  return CHAIN === "fc" ? fcSteps() : nowSteps();
}''', '''  return CHAIN !== "fc" ? nowSteps() : mode === "ensemble" ? ensSteps() : fcLongSteps();
}''')
rep('''function chartSteps(id) {
  id = paneOf(id);''', '''function chartSteps(id) {
  const mode = chartModeFor(id);
  id = paneOf(id);''')

# ---- How far ahead: a chart's own choice, as its range is ----------------------
rep('''const winOf = (key) =>''', '''const leadOf = (key) => { const c = chartSlot(key), v = c && CHAIN === "fc" && chartViewOf(c.view); return v && v.leads ? c.lead || 0 : 0; };
const winOf = (key) =>''')
rep('{id: "runs", label: "Forecast + Observed", at: "all"},\n  {id: "trains"', '{id: "runs", label: "Forecast + Observed", at: "all", leads: true},\n  {id: "trains"')
rep('{id: "diff", label: "North vs. South", at: "breaks", row: false},\n  {id: "ensemble", label: "Ensemble", at: "buoy"},',
    '{id: "diff", label: "North vs. South", at: "breaks", row: false, leads: true},\n  {id: "ensemble", label: "Ensemble", at: "buoy", leads: true},')
rep('''    .map((c) => ({view: c.view, whose: c.whose, own: c.own, range: c.range || null,''', '''    .map((c) => ({view: c.view, whose: c.whose, own: c.own, range: c.range || null, lead: c.lead || 0,''')
rep('''own, win, range: c.range || null};''', '''own, win, range: c.range || null, lead: LEADS.some(([d]) => d === c.lead) ? c.lead : 0};''')
rep('function chartSpec(id, mode, steps = chartSteps(id)) {', '''// What a chart in the card draws, with its own choice of how far ahead.
const specFor = (key, steps) => chartSpec(paneOf(key), chartModeFor(key), steps, leadOf(key));
function chartSpec(id, mode, steps = chartSteps(id), lead = 0) {''')
rep('const memo = `${CHAIN}|${id}|${mode}|${steps.length}|', 'const memo = `${CHAIN}|${id}|${mode}|${lead}|${steps.length}|')
rep('const spec = buildSpec(id, mode, steps);', 'const spec = buildSpec(id, mode, steps, lead);')
rep('function buildSpec(id, mode, steps) {', 'function buildSpec(id, mode, steps, lead = 0) {')
rep('if (CHAIN === "fc") return fcSpec(id, mode, steps);', 'if (CHAIN === "fc") return fcSpec(id, mode, steps, lead);')
for key in ("key", "id", "d.key"):
    t = t.replace(f"chartSpec(paneOf({key}), chartModeFor({key}), steps)", f"specFor({key}, steps)")
t = t.replace("const spec = chartSpec(paneOf(key), v.id, steps);", "const spec = specFor(key, steps);")
if t.count("chartSpec(paneOf(") != 1: raise SystemExit("past: a chart still draws without its lead")
rep('''      + `<div class="ranges" role="group" aria-label="How much time this chart shows">${chartRanges(key)}</div></div>`''', '''      + `<div class="ranges" role="group" aria-label="How much time this chart shows">${chartRanges(key)}</div></div>`
      + leadRow(key)''')
rep('''// The parts of a chart that move with the hour and the window,''', '''// How far ahead of each hour the forecast on the chart was made.
function leadRow(key) {
  const c = chartSlot(key), v = c && CHAIN === "fc" && chartViewOf(c.view);
  if (!v || !v.leads) return "";
  return `<div class="under-row lead-row"><span class="lead-name">How far ahead</span><span class="grow"></span>`
    + `<div class="ranges" role="group" aria-label="How far ahead the forecast was made">${LEADS.map(([d, label]) =>
      `<button type="button" data-chart-lead="${d}" aria-pressed="${leadOf(key) === d}">${label}</button>`).join("")}</div></div>`;
}

// The parts of a chart that move with the hour and the window,''')
rep('''const hit = e.target.closest("[data-stand-open], ''', '''const hit = e.target.closest("[data-chart-lead], [data-stand-open], ''')
rep('''    if (hit.hasAttribute("data-stand-open")) {''', '''    if (hit.hasAttribute("data-chart-lead")) {
      chartSlot(key).lead = Number(hit.getAttribute("data-chart-lead"));
      keepCharts();
      chartRedraw(`${on}[data-chart-lead="${leadOf(key)}"]`, {scroll: false});
    } else if (hit.hasAttribute("data-stand-open")) {''')
rep('''if (plot && !hit.hasAttribute("data-stand-open") &&''', '''if (plot && !hit.hasAttribute("data-stand-open") && !hit.hasAttribute("data-chart-lead") &&''')
rep('''  {id: "7d", label: "7D", hours: 168},
  {id: "all", label: "All", hours: Infinity},
];
const chartRangeList''', '''  {id: "7d", label: "7D", hours: 168},
  {id: "1m", label: "1M", hours: 720},
  {id: "all", label: "All", hours: Infinity},
];
const chartRangeList''')

# ---- The strip and its archive ------------------------------------------------
rep('''const archiveState = (steps) => (steps.kind === "wt" ? WT_ALL_STATE : ALL_STATE);
function wantArchive(steps) { if (steps.kind === "wt") wantWT(); else wantAll(); }''', '''// The files a chart's hours come from: on the forecast, what it said and, for
// the wind and tide, what was measured.
function archivesOf(steps) {
  if (CHAIN !== "fc") return steps.kind === "wt" ? [[WT_ALL_STATE, wantWT]] : [[ALL_STATE, wantAll]];
  const past = (name) => [PAST[name].state, () => wantPast(name)];
  return steps.kind === "wt" ? [past("forecast"), [WT_ALL_STATE, wantWT]] : steps.kind === "ens" ? [past("forecast"), past("ensemble")]
    : steps.trains ? [past("forecast"), past("trains")] : [past("forecast")];
}
const archiveState = (steps) => ["failed", "loading", "idle"].find((s) => archivesOf(steps).some(([state]) => state === s)) || "loaded";
const wantArchive = (steps) => archivesOf(steps).forEach(([, want]) => want());''')
# The trains are their own file, wanted by their own chart.
rep('''  if (CHART_OPEN) wantArchive(steps);''', '''  if (CHART_OPEN) { wantArchive(steps); if (spec.mini) wantPast("trains"); }''')
rep('''  if (archiveState(steps) === "loading") {
    return''', '''  if (archiveState(steps) === "loading" || (spec.mini && PAST.trains.state === "loading")) {
    return''')
t = t.replace('''
    : steps.trains ? [past("forecast"), past("trains")] : [past("forecast")];''', ''' : [past("forecast")];''')
rep('''    const L = longBins(spec, steps, longUnit(spec, steps, last, plotW, true)), held = L.bins.filter((b) => b.n);
    const lo = Math.min(...held.map((b) => b.lo)), hi = Math.max(...held.map((b) => b.hi)), X = overX(key, steps);''', '''    const L = spec.mini ? {bins: []} : longBins(spec, steps, longUnit(spec, steps, last, plotW, true)), held = L.bins.filter((b) => b.n);
    const lo = spec.mini ? 0 : Math.min(...held.map((b) => b.lo)), hi = spec.mini ? 26 : Math.max(...held.map((b) => b.hi)), X = overX(key, steps);''')
rep('''    kept.set(w, `${ticks}${held.length ? longBand(L.bins, X, Y, "ov-band") : ""}`);''', '''    // A forecast's strip runs past now, and says where that is.
    const now = CHAIN === "fc" && spec.now != null ? `<line class="ov-now" x1="${f(X(spec.now))}" x2="${f(X(spec.now))}" y1="1" y2="${OVER.h - 1}"/>` : "";
    const dots = spec.mini ? dotMarks(spec.dots.map((d) => ({x: X(d.i), y: Y(Math.min(hi, d.v)), r: 0.7, cls: "ov-band"}))) : "";
    kept.set(w, `${ticks}${held.length ? longBand(L.bins, X, Y, "ov-band") : ""}${dots}${now}`);''')
rep('''function chartNote(steps, key) {''', '''function chartNote(steps, key) {
  if (CHAIN === "fc") return archiveState(steps) === "failed" ? "Earlier forecasts could not be loaded." : "";''')
rep(': ", hourly"}. Arrow keys step `', ': perHours(steps) > 1 ? ", every 3 hours" : ", hourly"}. Arrow keys step `')
rep('''  if (spec.band) {
    let run = [];''', '''  if (spec.band && !L) {
    let run = [];''')
# Its two dot plots together are the most marks on any chart, and a circle apiece
# took a slowed phone from 58 frames to 21: one path a kind, from fewer dots.
rep("""function dotMarks(list) {""", """function dotMarks(list, apart = DOTS_APART) {""")
rep("""  if (list.length <= DOTS_APART) {""", """  if (list.length <= apart) {""")
rep("""    lane += dotMarks(marks);""", """    lane += dotMarks(marks, spec.mini ? 100 : DOTS_APART);""")
rep("""cls: `${d.cls}${d.i === at ? " on" : ""}`})));""", """cls: `${d.cls}${d.i === at ? " on" : ""}`})), spec.mini ? 100 : DOTS_APART);""")
# A wind kept every third hour would have its dots come and go under a finger.
rep("""      + hotOn.map((ln) => (ln.values[at] != null
        ? `<circle class="hot${ln.cls === "obs" || ln.cls === "ens" || ln.cls === "model" ? " " + ln.cls : ""}" cx="${f(X(at))}" cy="${f(Y(ln.values[at]))}" r="3.5"/>` : "")).join("")""",
"""      + hotOn.map((ln) => `<circle class="hot${ln.cls === "obs" || ln.cls === "ens" || ln.cls === "model" ? " " + ln.cls : ""}" cx="${f(X(at))}" `
        + `cy="${f(ln.values[at] != null ? Y(ln.values[at]) : 0)}" r="${ln.values[at] != null ? 3.5 : 0}"/>`).join("")""")
rep("""        return list.slice(0, 3).map((tr, k) => (k === 0 ? value : (t) => t)(
          `${height(tr.hs_m)} at ${tr.period_s.toFixed(1)} s from ${fromText(tr)}`
          + (tr.wind_sea ? " (wind sea)" : ""))).join(" &middot; ");""", """        const [first, ...rest] = list.slice(0, 3).map((tr) => `${height(tr.hs_m)} at ${tr.period_s.toFixed(1)} s from ${fromText(tr)}`
          + (tr.wind_sea ? " (wind sea)" : ""));
        return value(first) + `<span>${rest.map((s) => ` &middot; ${s}`).join("")}</span>`;""")
# A crowd of trains is drawn smaller, so a month's stripes stay apart.
rep('''    .map((d) => ({x: X(d.i), y: Y(d.v), r: d.r, cls:''', '''    .map((d) => ({x: X(d.i), y: Y(d.v), r: d.r * squeeze, cls:''')
rep('''  const X = (i) => l + (i - v0) / (v1 - v0) * plotW;
''', '''  const X = (i) => l + (i - v0) / (v1 - v0) * plotW;
  const squeeze = spec.mini ? Math.max(0.4, Math.min(1, plotW / (v1 - v0) / 2.4)) : 1;
''')
rep('''      marks.push({x, y, r: 1.5, cls: cls || "dir"});''', '''      marks.push({x, y, r: 1.5 * squeeze, cls: cls || "dir"});''')
# A long swell can arrive past 24 s: the axis takes it in rather than flattening it.
rep('''    return {domain: [0, 24], ticks: [0, 6, 12, 18, 24].map(''', '''    const top = between(spec.dots || [], a, z).some((d) => d.v > 23.5) ? 30 : 24;
    return {domain: [0, top], ticks: [0, 6, 12, 18, 24, 30].filter((v) => v <= top).map(''')

# ---- What each view draws ------------------------------------------------------
rep('''function fcSpec(id, mode, steps) {''', '''function fcSpec(id, mode, steps, lead = 0) {''')
rep('''  const obsLabel = `Observed at ${station}, carried in`;''', '''  const obsLabel = `Observed at ${station}, carried in`;
  // The forecast on the chart: the last one before each hour that has passed and
  // the newest run after, or the one made `lead` days before each.
  const ago = lead === 1 ? "1 day" : `${lead} days`;
  const word = (st) => (lead ? st.ahead && st.ahead[lead] : st.from === "past" ? st.shown : st.run);
  const newest = (st) => (st.from === "past" ? null : st.run);
  const said = lead ? `Forecast ${ago} ahead` : "Latest forecast";
  const ahead = (i) => now != null && i > now;
  // Whether an hour is still further off than the choice: its forecast has not been made.
  const yet = (i) => { const A = PAST.forecast.got; return !!A && Date.parse(steps[i].valid_utc) - lead * 24 * HOUR_MS > Date.parse(A.generated_utc); };
  // An hour's forecast in words, or why there is none.
  const wordRead = (i, text) => (text != null ? `<span class="v">${lead ? `${said}` : steps[i].from === "past" ? "Shown then" : "Newest GFS-Wave run"} ${text}</span>`
    : !lead ? "no forecast for this hour" : !PAST.forecast.got ? "earlier forecasts not loaded" : yet(i) ? `not yet ${ago} ahead` : `no forecast was kept from ${ago} ahead`);
  const alongside = (i, text) => (lead && ahead(i) && text != null ? ` &middot; newest run ${text}` : "");''')
# North less South
rep('''    const values = steps.map((st) => diff(st.shown));
    const observed = steps.map((st) => diff(st.observed));''', '''    const values = steps.map((st) => diff(word(st)));
    const latest = steps.map((st) => diff(newest(st)));
    const observed = steps.map((st) => diff(st.observed));
    const seen = (i) => (observed[i] != null ? `observed ${signedHeight(observed[i])}` : ahead(i) ? "still to come" : "not observed");''')
rep('''      scale: "diff", now,
      lines: [{cls: "obs", label: obsLabel, values: observed},
              {cls: "main", label: "North less South", values}],''', '''      scale: "diff", now, say: signedHeight, ends: [["hi", "North bigger"], ["lo", "South bigger"]], beside: seen,
      called: "Forecast", each: "forecasts", due: dueWithin(values),
      lines: [...(lead ? [{cls: "model", label: "Newest GFS-Wave run", said: "newest run", values: latest}] : []),
              {cls: "obs", label: obsLabel, said: "observed", values: observed},
              {cls: "main", label: lead ? `North less South, ${said.toLowerCase()}` : "North less South, latest forecast", values}],''')
rep('''      read: (i) => value(`${which(i) === "forecast" ? "Forecast" : "Shown then"}, North less South `
        + signedHeight(values[i])) + obsRead(i, observed[i] == null ? null : signedHeight(observed[i])),''', '''      read: (i) => wordRead(i, values[i] == null ? null : `North less South ${signedHeight(values[i])}`)
        + alongside(i, latest[i] == null ? null : signedHeight(latest[i]))
        + obsRead(i, observed[i] == null ? null : signedHeight(observed[i])),''')
rep('''  const which = (i) => (steps[i].from === "past" ? "shown then" : "forecast");
''', '')
# Forecast + Observed
a = t.index('''  const values = steps.map((st) => at(st.run));
  const observed = steps.map((st) => at(st.observed));
  return {
    scale: "height", now,
    lines: [...earlier,'''); z = t.index("// The y axis for the hours in view: heights", a)
t = t[:a] + '''  const values = steps.map((st) => at(word(st)));
  const latest = steps.map((st) => at(newest(st)));
  const observed = steps.map((st) => at(st.observed));
  const what = buoy ? "height" : "breaking height";
  return {
    scale: "height", now, say: height, called: "Forecast", each: "forecasts", due: dueWithin(values),
    ends: [["hi", "Biggest forecast"], ["obs", "Biggest observed", {values: observed, each: "readings",
      beside: (i) => (values[i] != null ? `forecast ${height(values[i])}` : "no forecast kept")}]],
    beside: (i) => (observed[i] != null ? `observed ${height(observed[i])}` : ahead(i) ? "still to come" : "not observed"),
    // Forecasts made days ahead leave the last runs' fan for the newest run alone.
    lines: [...(lead ? [{cls: "model", label: "Newest GFS-Wave run", said: "newest run", values: latest}] : earlier),
            {cls: "obs", label: obsLabel, said: "observed", values: observed},
            {cls: "main", label: said, values}],
    legend: [{cls: "main", label: said},
             lead ? {cls: "model", label: "Newest GFS-Wave run"} : {cls: "run", label: `${n} earlier run${n === 1 ? "" : "s"}`},
             {cls: "obs", label: obsLabel}],
    says: lead ? `${name}'s ${what} as this page forecast it ${ago} before each hour, over what ${station} measured, carried in by the same chain, `
        + "and the newest run for the hours ahead. As shown then, never rebuilt"
      : `${name}'s ${what}: for an hour that has passed, the last forecast before it, and after now the newest GFS-Wave run, over what each of the `
        + `last ${n} runs said for the same hours. Where the lines bunch, the runs agree; where `
        + "they fan out, the model has been changing its mind. Runs agreeing is not the same as "
        + "being right, and the spread is not a range the swell will fall in",
    read: (i) => {
      const runs = lead ? [] : earlier.map((ln) => ln.values[i]).filter((v) => v != null);
      const spread = runs.length
        ? ` &middot; ${runs.length} earlier run${runs.length === 1 ? "" : "s"} `
          + heightSpan(Math.min(...runs), Math.max(...runs))
        : lead || steps[i].from === "past" ? "" : " &middot; no earlier run covered this hour";
      return wordRead(i, values[i] == null ? null : height(values[i])) + spread
        + alongside(i, latest[i] == null ? null : height(latest[i]))
        + obsRead(i, observed[i] == null ? null : height(observed[i]));
    },
  };
}

''' + t[z:]

# ---- Style ---------------------------------------------------------------------
# See-through ink in place of see-through dots: the same look, and not a layer
# apiece for the browser to put together at every step of a finger.
for a, b in ((".series .gust{fill:var(--ink);opacity:.55} .series .gust.obs{fill:var(--measured);opacity:.8}",
              ".series .gust{fill:var(--ink);fill-opacity:.55} .series .gust.obs{fill:var(--measured);fill-opacity:.8}"),
             (".series .tr{fill:var(--ink);opacity:.75}", ".series .tr{fill:var(--ink);fill-opacity:.75;stroke-opacity:.75}"),
             (".series .tr.ws{fill:var(--card);stroke:var(--ink);stroke-width:1;opacity:.75}", ".series .tr.ws{fill:var(--card);stroke:var(--ink);stroke-width:1}"),
             (".series .tr.on{opacity:1;", ".series .tr.on{fill-opacity:1;stroke-opacity:1;"),
             (".series .dir.og{fill:var(--soft);stroke:none;opacity:.7}", ".series .dir.og{fill:var(--soft);stroke:none;fill-opacity:.7}"),
             (".series .dir.model{fill:var(--soft);opacity:.7}", ".series .dir.model{fill:var(--soft);fill-opacity:.7}")): rep(a, b)
rep('''.so-toggle,.chart-latest,.so-back{font:inherit;''', '''.over .ov-now{stroke:var(--ink);stroke-width:1;stroke-dasharray:2 2}
.lead-row{margin-top:2px}
.lead-name{font-size:12px;font-weight:600;color:var(--soft);padding:2px;white-space:nowrap}
.so-toggle,.chart-latest,.so-back{font:inherit;''')

# ---- The ensemble, at the buoy ---------------------------------------------------
rep("""    const mean = steps.map((st) => (st.ens ? st.ens.hs_mean_m : null));
    const lo = steps.map((st) => (st.ens ? Math.max(0, st.ens.hs_mean_m - st.ens.hs_spread_m) : null));
    const hi = steps.map((st) => (st.ens ? st.ens.hs_mean_m + st.ens.hs_spread_m : null));
    const single = steps.map((st) => at(st.run));""", """    const of = (st) => (lead ? st.ensAhead && st.ensAhead[lead] : st.ens);
    const mean = steps.map((st) => { const e = of(st); return e ? e.hs_mean_m : null; });
    // The bulletins print a spread from 2026-02-25; before it there is a mean alone.
    const spread = steps.map((st) => { const e = of(st); return e && e.hs_spread_m != null ? e.hs_spread_m : null; });
    const lo = mean.map((m, i) => (spread[i] != null ? Math.max(0, m - spread[i]) : null));
    const hi = mean.map((m, i) => (spread[i] != null ? m + spread[i] : null));
    const single = steps.map((st) => at(word(st)));
    const madeAt = lead ? `, ${ago} ahead` : "";""")
rep("""      scale: "height", now,
      band: {lo, hi},
      lines: [{cls: "obs", label: obsLabel, values: observed},
              {cls: "main", label: "Newest GFS-Wave run", values: single},
              {cls: "ens", label: "GEFS-Wave mean", values: mean}],
      legend: [{cls: "ens", label: "Ensemble mean, 31 members"},
               {cls: "ensband", label: "One spread either side"},
               {cls: "main", label: "Newest GFS-Wave run"},
               {cls: "obs", label: obsLabel}],""", """      scale: "height", now, say: height, called: "Ensemble mean", each: "forecasts", due: dueWithin(mean),
      ends: [["hi", "Biggest forecast"], ["obs", "Biggest observed", {values: observed, each: "readings",
        beside: (i) => (mean[i] != null ? `forecast ${height(mean[i])}` : "no forecast")}]],
      beside: (i) => (observed[i] != null ? `observed ${height(observed[i])}` : ahead(i) ? "still to come" : "not observed"),
      band: {lo, hi},
      // The mean is the line the years are drawn from; the single run joins it
      // where this page's own log begins.
      lines: [{cls: "model", label: `GFS-Wave, single run${madeAt}`, said: "single run", values: single},
              {cls: "obs", label: `Observed at ${station}`, said: "observed", values: observed},
              {cls: "main", label: "Ensemble mean", values: mean}],
      legend: [{cls: "main", label: `Ensemble mean, 31 members${madeAt}`},
               {cls: "ensband", label: "One spread either side, from Feb 25, 2026"},
               {cls: "model", label: `GFS-Wave, single run${madeAt}`},
               {cls: "obs", label: `Observed at ${station}`}],""")
rep("""        const e = steps[i].ens;
        if (!e) return "no ensemble for this hour";
        const pm = dual(`±${(e.hs_spread_m * FT_PER_M).toFixed(1)} ft`, `±${e.hs_spread_m.toFixed(2)} m`);""", """        const e = of(steps[i]);
        const seen = steps[i].state === "gap" ? " &middot; not observed, left as a gap" : obsRead(i, observed[i] == null ? null : height(observed[i]));
        if (!e) return (lead && !PAST.ensemble.got ? "earlier forecasts not loaded" : lead && yet(i) ? `not yet ${ago} ahead` : "no ensemble for this hour") + seen;
        const pm = spread[i] == null ? "" : dual(`±${(e.hs_spread_m * FT_PER_M).toFixed(1)} ft`, `±${e.hs_spread_m.toFixed(2)} m`);""")
rep("""        return value(`Ensemble mean ${height(e.hs_mean_m)}`) + ` ${pm}` + shares
          + (single[i] != null ? ` &middot; newest GFS-Wave run ${height(single[i])}` : "")
          + obsRead(i, observed[i] == null ? null : height(observed[i]));""", """        return value(`Ensemble mean${madeAt} ${height(e.hs_mean_m)}`) + (pm ? ` ${pm}` : "") + shares
          + (single[i] != null ? ` &middot; single run ${height(single[i])}` : "") + seen;""")

# ---- The swell trains --------------------------------------------------------------
rep("""      return got && got.trains ? got.trains.filter((tr) => !tr.local && isFinite(tr.period_s)) : null;
    });""", """      return got && got.trains ? got.trains.filter((tr) => !tr.local && isFinite(tr.period_s)) : null;
    });
    // For the standouts: each hour's longest swell, and its biggest train.
    const best = (rank, of = () => true) => trainsAt.map((list) => (list || []).filter(of).reduce((m, tr) => (!m || tr[rank] > m[rank] ? tr : m), null));
    const longest = best("period_s", (tr) => !tr.wind_sea), biggest = best("hs_m");""")
rep("""      scale: "period", now, lines: [], dots, legend,""", """      scale: "period", now, lines: [], dots, legend, mini: true, say: (v) => `${v.toFixed(1)} s`,
      ends: [["hi", "Longest period", {values: longest.map((tr) => tr && tr.period_s), held: (i) => trainsAt[i] != null, each: "forecasts",
          beside: (i) => `${height(longest[i].hs_m)} from ${fromText(longest[i])}`}],
        ["big", "Biggest train", {values: biggest.map((tr) => tr && tr.hs_m), held: (i) => trainsAt[i] != null, each: "forecasts", say: height, at: (i) => biggest[i].period_s,
          beside: (i) => `at ${biggest[i].period_s.toFixed(1)} s from ${fromText(biggest[i])}`}]],""")

# ---- The wind and tide ---------------------------------------------------------------
# The hours before the run's own: what the page showed then, every third hour for
# the wind and every hour for the tide, beside what was measured each hour.
rep("""function wtForecastSteps(id) {""", """function wtKept(id, ms) {
  const A = PAST.forecast.got;
  if (!A) return null;
  const h = Math.round((ms - Date.parse(A.start_utc)) / HOUR_MS), at = (list, k) => (list && list[k] != null ? list[k] : null);
  if (id === "tide") return {fc: {tide: metres(A.tide_mm, h)}, model: null};
  if (h < 0 || h % A.step_h) return null;
  const k = h / A.step_h, l = A.local_wind, m = A.model_wind;
  return {fc: {kt: at(l.kt, k), from: at(l.from_deg, k), gust: at(l.gust_kt, k)}, model: {kt: at(m.kt, k), from: at(m.from_deg, k)}};
}
function wtForecastOlder(id, until) {
  const A = PAST.forecast.got;
  if (!A) return [];
  // The wind opens where the page first had a local forecast to show.
  const first = id === "tide" ? 0 : Math.max(0, A.local_wind.kt.findIndex((v) => v != null)) * A.step_h;
  const seen = new Map(wtOlder(id, Math.min(until, Date.parse((WT && WT.start_utc) || isoHour(until)))).map((s) => [s.valid_utc, s.seen]));
  const out = [];
  for (let ms = Date.parse(A.start_utc) + first * HOUR_MS; ms < until; ms += HOUR_MS) {
    const valid_utc = isoHour(ms), was = wtKept(id, ms) || {};
    out.push({valid_utc, seen: seen.get(valid_utc) || wtAt(wtIndex(ms)), fc: was.fc || {}, model: was.model || {}, kept: true});
  }
  return out;
}
function wtForecastSteps(id) {""")
rep("""  const mw = H.model_wind || {};
  const col = (arr, k) => (arr && k < arr.length && arr[k] != null ? arr[k] : null);
  const out = [];""", """  const mw = H.model_wind || {};
  const col = (arr, k) => (arr && k < arr.length && arr[k] != null ? arr[k] : null);
  const out = wtForecastOlder(id, t0), older = out.length;""")
rep("""              model: {kt: col(mw.kt, k), from: col(mw.from_deg, k)}});
  }
  return out;""", """              model: {kt: col(mw.kt, k), from: col(mw.from_deg, k)}});
    // An hour gone by that today's file no longer holds has what was shown then.
    const st = out[out.length - 1], was = id === "wind" && ms <= Date.now() && st.fc.kt == null ? wtKept(id, ms) : null;
    if (was) { st.fc = was.fc; st.kept = true; if (st.model.kt == null) st.model = was.model; }
  }
  out.older = older;
  return out;""")
rep("""${fc && DATA ? DATA.generated_utc : ""}|${WT_ALL_STATE}`;""", """${fc && DATA ? DATA.generated_utc : ""}|${WT_ALL_STATE}|${fc ? pastKey() : ""}`;""")
rep("""    const kind = shoreKind(s.fc, card.shore_normal_deg);
    if (!kind) return;""", """    // This grid is the run ahead, hour by hour: not what was shown before it.
    const kind = s.kept ? null : shoreKind(s.fc, card.shore_normal_deg);
    if (!kind) return;""")
rep("""    const model = steps.map((s) => (s.model ? s.model.kt : null));
    return {
      scale: "speed", now, dots, lane,""", """    const model = steps.map((s) => (s.model ? s.model.kt : null));
    // Past hours were kept every third one: the hours beside it read it, by name.
    const near = (i) => [i, i - 1, i + 1].find((k) => steps[k] && steps[k].fc && steps[k].fc.kt != null);
    const hourOf = (i) => { const ms = Date.parse(steps[i].valid_utc); return CoastTime.text(ms, {hour: "numeric"}) + CoastTime.zone(ms); };
    const third = (i) => Date.parse(steps[i].valid_utc) / HOUR_MS % 3 === 0, covers = dueWithin(said);
    const strong = (w) => (w ? (w.gust != null ? w.gust : w.kt) : null), ahead = (i) => now != null && i > now;
    const text = (w) => `${speed(strong(w))}${w.gust != null ? " gust" : ""}`;
    return {
      scale: "speed", now, dots, lane: {...lane, long: "dir", called: "Direction, local forecast"},
      say: speed, called: "Local forecast", each: "forecasts", none: "no local forecast yet", longAt: 2,
      due: (i) => covers(i) && (said[i] != null || third(i)),
      longGust: {cls: "gust obs", said: "strongest gust observed", label: "Strongest gust observed"},
      peak: steps.map((s) => (s.fc && s.fc.kt != null ? strong(s.fc) : null)),
      ends: [["hi", "Strongest forecast"], ["obs", "Strongest observed", {values: steps.map((s) => strong(s.seen)), each: "readings",
        beside: (i) => { const k = near(i); return (steps[i].seen.gust != null ? "gust" : "no gust") + (k != null ? `, forecast ${text(steps[k].fc)}` : ", no forecast kept"); }}]],
      beside: (i) => (steps[i].fc.gust != null ? "gust" : "no gust")
        + (steps[i].seen && steps[i].seen.kt != null ? `, observed ${text(steps[i].seen)}` : ahead(i) ? ", still to come" : ", not observed"),""")
rep("""      lines: [{cls: "model", label: "GFS-Wave wind", values: model, bridge: 3},
              {cls: "main", label: "Local forecast", values: said},
              {cls: "obs", label: `Observed at ${station}`, values: seen}],""", """      lines: [{cls: "model", label: "GFS-Wave wind", said: "GFS-Wave", values: model, bridge: 3},
              {cls: "main", label: "Local forecast", values: said, bridge: 3},
              {cls: "obs", label: `Observed at ${station}`, said: "observed", values: seen}],""")
rep("""        const f = windWords(steps[i].fc);
        const g = windWords(steps[i].model);""", """        const k = near(i), was = k != null && steps[k].kept;
        const f = k == null || (k !== i && !was) ? null : windWords(steps[k].fc);
        const g = windWords(was ? steps[k].model : steps[i].model);""")
rep("""        return (f ? value(`Local forecast ${f}`) : "no local forecast for this hour")""", """        return (f ? value(`${was ? `Shown then${k !== i ? ` for ${hourOf(k)}` : ""}:` : "Local forecast"} ${f}`) : "no local forecast for this hour")""")
rep("""  const night = ((fc ? (DATA && DATA.hourly) || {} : WT_ALL_STATE === "loaded" ? WT_ALL.tide : W).nights || [])
    .map(([a, b]) => [Date.parse(a), Date.parse(b)]);""", """  const spans = (from) => ((from || {}).nights || []).map(([a, b]) => [Date.parse(a), Date.parse(b)]);
  const run = spans(fc ? DATA && DATA.hourly : null), all = WT_ALL_STATE === "loaded" ? spans(WT_ALL.tide) : null;
  const night = !fc ? all || spans(W) : [...(all || []).filter(([, b]) => !run.length || b <= run[0][0] + HOUR_MS), ...run];""")
rep("""    scale: "tide", now,
    // The measured line last,""", """    scale: "tide", now, say: height, called: "Predicted", each: "predictions", due: dueWithin(said), ends: [["hi", "Highest"], ["lo", "Lowest"]],
    beside: (i) => (seen[i] != null ? `measured ${height(seen[i])}` : now != null && i > now ? "still to come" : "not measured"),
    // The measured line last,""")
rep("""            {cls: "obs", label: "Measured", values: seen}],
    legend: [{cls: "main", label: "Predicted"},""", """            {cls: "obs", label: "Measured", said: "measured", values: seen}],
    legend: [{cls: "main", label: "Predicted"},""")
rep(""".over .ov-now{""", """.chart .legend .sw.gdot.obs{color:var(--measured);opacity:1}
.over .ov-now{""")

open(dst, "w", encoding="utf-8").write(t)
print("past ok", len(t))

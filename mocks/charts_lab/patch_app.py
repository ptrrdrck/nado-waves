"""The features, as edits to app/forecast.html. Every edit must match exactly
once, so this fails loudly if the page moves under it."""
import sys
src, dst = sys.argv[1:3]
t = open(src, encoding="utf-8").read()
def rep(old, new, n=1):
    global t
    got = t.count(old)
    if got != n: raise SystemExit(f"{got} matches, wanted {n}: {old[:90]!r}")
    t = t.replace(old, new)

# ---- 1. San Diego time -------------------------------------------------------
rep('const dayText = (key) =>', r'''// SAN DIEGO TIME (owner's call, 2026-12-23): the page is about Coronado, so its
// clock is Coronado's wherever it is read. `CoastTime.at` gives a moment's
// parts on that clock; `zone` is " PST" or " PDT" for a reader whose own clock
// reads otherwise at that moment, and nothing for one it matches. The offset
// is asked of the browser once a UTC day (by the hour on the two days a year
// it changes), because a chart walks 50,000 hours a draw.
const CoastTime = (() => {
  const DAY = 86400000, HOUR = 3600000, days = new Map(), hours = new Map(), starts = new Map();
  const parts = new Intl.DateTimeFormat("en-US", {timeZone: COAST_TZ, hourCycle: "h23", year: "numeric",
    month: "numeric", day: "numeric", hour: "numeric", minute: "numeric"});
  const ask = (ms) => {
    const p = Object.fromEntries(parts.formatToParts(new Date(ms)).map((x) => [x.type, Number(x.value)]));
    return Date.UTC(p.year, p.month - 1, p.day, p.hour, p.minute) - Math.floor(ms / 60000) * 60000;
  };
  const start = (d) => { if (!starts.has(d)) starts.set(d, ask(d * DAY)); return starts.get(d); };
  function offset(ms) {
    const d = Math.floor(ms / DAY);
    let o = days.get(d);
    if (o === undefined) { o = start(d) === start(d + 1) ? start(d) : null; days.set(d, o); }
    if (o !== null) return o;
    const h = Math.floor(ms / HOUR);
    if (!hours.has(h)) hours.set(h, ask(h * HOUR));
    return hours.get(h);
  }
  function at(ms) {
    const s = ms + offset(ms), d = new Date(s);
    return {y: d.getUTCFullYear(), m: d.getUTCMonth(), d: d.getUTCDate(), h: d.getUTCHours(),
            dow: d.getUTCDay(), day: Math.floor(s / DAY)};
  }
  const self = {
    at, offset,
    // The reader's own offset; a page can stand another reader in.
    reader: (ms) => -new Date(ms).getTimezoneOffset() * 60000,
    away: (ms) => self.reader(ms) !== offset(ms),
    zone: (ms) => (self.away(ms) ? (offset(ms) === -7 * HOUR ? " PDT" : " PST") : ""),
    text: (ms, o) => new Date(ms).toLocaleString(undefined, {timeZone: COAST_TZ, ...o}),
  };
  return self;
})();
// A chart's words for a moment: "Wed, Dec 23, 1:00 AM", with the year once it
// is not this one, and the zone for a reader elsewhere.
const thisYear = (ms) => CoastTime.at(ms).y === CoastTime.at(Date.now()).y;
const chartClock = (iso) => { const ms = Date.parse(iso); return CoastTime.text(ms, {weekday: "short",
  month: "short", day: "numeric", ...(thisYear(ms) ? {} : {year: "numeric"}), hour: "numeric", minute: "2-digit"})
  + CoastTime.zone(ms); };
const chartTime = (iso) => CoastTime.text(Date.parse(iso), {hour: "numeric", minute: "2-digit"}) + CoastTime.zone(Date.parse(iso));
const chartDay = (iso) => { const ms = Date.parse(iso); return CoastTime.text(ms, {month: "short", day: "numeric",
  ...(thisYear(ms) ? {} : {year: "numeric"})}); };
const dayText = (key) =>''')
rep('const dates = held.length ? `${dayOnly(held[0].first_utc)} to ${dayOnly(held[held.length - 1].last_utc)}`',
    'const dates = held.length ? `${chartDay(held[0].first_utc)} to ${chartDay(held[held.length - 1].last_utc)}`')
rep('From ${dayClock(steps[Math.max', 'From ${chartClock(steps[Math.max')
rep('`${dayClock(steps[Math.min(n - 1, Math.floor(v1))]', '`${chartClock(steps[Math.min(n - 1, Math.floor(v1))]')
rep('const stamp = `<b>${dayClock(s.valid_utc)}</b>`;', 'const stamp = `<b>${chartClock(s.valid_utc)}</b>`;')
rep('${height(p.v)} at ${clock(p.t)}`', '${height(p.v)} at ${chartTime(p.t)}`')
rep('  const t = (iso) => clock(iso);\n  const span = d.hi', '  const t = (iso) => chartTime(iso);\n  const span = d.hi')
rep('''  const time = (i, age) => new Date(Date.parse(steps[i].valid_utc) - age * 60000)
    .toLocaleTimeString(undefined, {hour: "numeric", minute: "2-digit"});''',
    '  const time = (i, age) => chartTime(new Date(Date.parse(steps[i].valid_utc) - age * 60000).toISOString());')
rep('''const hourName = (h) => new Date(2026, 0, 1, h).toLocaleTimeString(undefined, {hour: "numeric"});''',
    '''const hourName = (h) => new Date(Date.UTC(2026, 0, 1, h)).toLocaleTimeString(undefined, {hour: "numeric", timeZone: "UTC"});
// An hour of the day over many days, for a reader elsewhere: "6 AM PT",
// because the days may hold both PST and PDT.
const hourSaid = (h) => hourName(h) + (CoastTime.away(Date.now()) ? " PT" : "");''')
rep('// "6 AM" on the reader\'s clock, as every other time on the page is.', '// "6 AM" on Coronado\'s clock.')
rep('''const dayKey = (ms) => { const d = new Date(ms); return `${d.getFullYear()}-${d.getMonth()}-${d.getDate()}`; };''',
    'const dayKey = (ms) => CoastTime.at(ms).day;')
rep('''const dayName = (ms) => `${new Date(ms).toLocaleDateString(undefined, {weekday: "short"})} ${new Date(ms).getDate()}`;''',
    'const dayName = (ms) => `${CoastTime.text(ms, {weekday: "short"})} ${CoastTime.at(ms).d}`;')
rep('.cells[new Date(ms).getHours()] = {kind', '.cells[CoastTime.at(ms).h] = {kind')
rep('${new Date(d.ms).toLocaleDateString(undefined, {weekday: "narrow"})}', '${CoastTime.text(d.ms, {weekday: "narrow"})}')
rep('const when = `${dayName(v.rows[at.row].ms)}, ${hourName(at.col)}`;', 'const when = `${dayName(v.rows[at.row].ms)}, ${hourName(at.col)}${CoastTime.zone(v.rows[at.row].ms)}`;')
# The axis.
a = t.index('  const fmt = (d, o) => d.toLocaleString(undefined, o);\n  const dayNo')
b = t.index('  // Every whole hour in view, placed by time, so a 3-hourly axis', a)
t = t[:a] + '''  const fmt = (d, o) => CoastTime.text(d.ms, o);
  let pick, label;
  if (span <= 36) {
    const step = [1, 2, 3, 6, 12].find((s) => span / s <= 6) || 12;
    pick = (d) => d.h % step === 0;
    label = (d) => (d.h === 0 ? fmt(d, {weekday: "short"}) : fmt(d, {hour: "numeric"}));
  } else if (days <= 60) {
    const step = [1, 2, 7, 14].find((s) => days / s <= 7) || 14;
    pick = (d) => d.h === 0 && (step < 7 ? d.day % step === 0
      : d.dow === 1 && (step === 7 || Math.floor(d.day / 7) % 2 === 0));
    label = (d) => (step === 1 ? fmt(d, {weekday: "short"}) : fmt(d, {month: "short", day: "numeric"}));
  } else if (days <= 800) {
    const step = [1, 2, 3, 6].find((s) => days / 30.4 / s <= 6) || 6;
    pick = (d) => d.h === 0 && d.d === 1 && d.m % step === 0;
    label = (d) => (d.m === 0 ? String(d.y) : fmt(d, {month: "short"}));
  } else {
    const step = Math.max(1, Math.ceil(days / 365 / 6));
    pick = (d) => d.h === 0 && d.d === 1 && d.m === 0 && d.y % step === 0;
    label = (d) => String(d.y);
  }
''' + t[b:]
rep('''    const d = new Date(ms);
    if (pick(d)) out.push({i: (ms - t0) / per, label: label(d)});''',
    '''    const d = CoastTime.at(ms);
    d.ms = ms;
    if (pick(d)) out.push({i: (ms - t0) / per, label: label(d)});''')
rep('months or years, whichever puts about six marks across it. Local time.', "months or years, whichever puts about six marks across it. Coronado's time.")

# ---- 2. The whole archive ----------------------------------------------------
rep('// The WIND AND TIDE CHARTS', '// The WIND AND TIDE CHARTS', 0)
rep('const WT_STEPS = {};\n', '''// windtide_all.json: every hour of the wind and tide archives, columnar, asked
// for only when a chart or a range reaches past windtide.json's 31 days (owner's
// request, 2026-12-21: "All" is the whole archive). KNZY's wind from 2021, the
// gauge's tide from this project's first collection. Each dataset has its own
// start, so a chart opens where ITS readings do, never on another's empty years.
let WT_ALL = null, WT_ALL_STATE = "idle";  // idle | loading | loaded | failed
function wantWT() {
  if (WT_ALL_STATE !== "idle") return;
  WT_ALL_STATE = "loading";
  fetch(fresh(WINDTIDE_ALL_SOURCE), {cache: "no-store"})
    .then((r) => (r.ok ? r.json() : null))
    .then((got) => { WT_ALL = got; WT_ALL_STATE = got && got.wind && got.tide ? "loaded" : "failed"; show(); })
    .catch(() => { WT_ALL_STATE = "failed"; show(); });
}
// The archive's hours before windtide.json's own, for one dataset.
function wtOlder(id, until) {
  const A = WT_ALL_STATE === "loaded" ? WT_ALL[id] : null;
  if (!A) return [];
  const t0 = Date.parse(A.start_utc), n = Math.min(A.hours, Math.round((until - t0) / HOUR_MS));
  const col = (arr, k) => (arr && arr[k] != null ? arr[k] : null);
  const out = [];
  for (let k = 0; k < n; k++) {
    out.push({valid_utc: isoHour(t0 + k * HOUR_MS), seen: id === "wind"
      ? {kt: col(A.kt, k), from: col(A.from_deg, k), gust: col(A.gust_kt, k), age: col(A.age_min, k)}
      : {tide: col(A.tide_m, k), dep: col(A.departure_m, k), depMean: col(A.departure_mean_m, k)}});
  }
  return out;
}

const WT_STEPS = {};
''')
rep('${fc && DATA ? DATA.generated_utc : ""}`;\n  const kept', '${fc && DATA ? DATA.generated_utc : ""}|${WT_ALL_STATE}`;\n  const kept')
rep('''  const t0 = Date.parse(WT.start_utc);
  const out = [];
  let latest = null;
  for (let k = 0; k < WT.hours; k++) {
    const seen = wtAt(k);
    if (seen && (id === "tide" ? seen.tide : seen.kt) != null) latest = k;
    out.push({valid_utc: isoHour(t0 + k * HOUR_MS), seen});
  }''', '''  const t0 = Date.parse(WT.start_utc);
  const out = wtOlder(id, t0), older = out.length;
  let latest = null;
  for (let k = 0; k < WT.hours; k++) {
    const seen = wtAt(k);
    if (seen && (id === "tide" ? seen.tide : seen.kt) != null) latest = older + k;
    out.push({valid_utc: isoHour(t0 + k * HOUR_MS), seen});
  }''')
rep('const WINDTIDE_SOURCE = PARAM.get("windtide")', 'const WINDTIDE_ALL_SOURCE = PARAM.get("windtide_all") || "../data/live/windtide_all.json";\nconst WINDTIDE_SOURCE = PARAM.get("windtide")')
# What a window asks for.
rep('''  const week = now ? (steps.kind === "wt" ? nowSteps() : steps) : [];''',
    '''  if (now && steps.kind === "wt" && (from < t0 - HOUR_MS / 2 || to - from > last * per + HOUR_MS / 2)) wantWT();
  const week = now && steps.kind !== "wt" ? steps : [];''')
rep('''  // The swell's week decides whether the archive is wanted, whichever
  // chart was zoomed.
''', '''  // Past the loaded hours, the chart's own archive is wanted.
''')
rep('if (!isFinite(hours) && CHAIN !== "fc") wantAll();', 'if (!isFinite(hours) && CHAIN !== "fc") { if (isWT(paneOf(key))) wantWT(); else wantAll(); }')
rep('''  return `The ${steps.id} chart reaches back to ${dayOnly(steps[0].valid_utc)}.`;''',
    '''  if (WT_ALL_STATE === "idle") wantWT();
  if (WT_ALL_STATE === "loading") return "Loading earlier hours…";
  if (WT_ALL_STATE === "failed") return "Earlier hours could not be loaded.";
  return `The ${steps.id} archive begins ${chartDay(steps[0].valid_utc)}.`;''')
rep('''    && Date.parse(steps[i].valid_utc) >= Date.parse(W.start_utc || steps[i].valid_utc);''',
    '''    && (!fc || Date.parse(steps[i].valid_utc) >= Date.parse(W.start_utc || steps[i].valid_utc));''')
rep('''          return covered(i) ? "no gauge sample at this hour, left as a gap" : "not measured yet";''',
    '''          return steps[i].seen && steps[i].seen.tide != null ? "no prediction was collected for this hour, left as a gap"
            : covered(i) ? "no gauge sample at this hour, left as a gap" : "not measured yet";''')
rep('''((fc ? (DATA && DATA.hourly) || {} : W).nights || [])''',
    '''((fc ? (DATA && DATA.hourly) || {} : WT_ALL_STATE === "loaded" ? WT_ALL.tide : W).nights || [])''')

# ---- 3. Ranges: the shared piece ---------------------------------------------
rep('const SHORE = {w: 320, h: 150, l: 4, r: 6, t: 10, b: 20};', r'''// RANGES (owner's calls, 2026-12-21 and -23): which stretch of the archive a
// chart counts. One shared piece that knows nothing of wind or tide: it reads a
// dataset's COVERAGE -- per San Diego month, on how many days each hour of the
// day holds a reading -- and gives back the ranges that dataset can fill, each
// with its own day count, and the test for an hour being inside one.
//
// Two kinds, and a view says which it takes (`ranges` on its mode):
//   once    one stretch of time: last 7 days, December 2025, All
//   every   the same month or season over every year, for a view that counts
//           hours rather than drawing them along a line
// A selection is {p, y}: a period, and for a month or season its year or
// "every". A winter is named by the year it starts in. Days are the fullest
// hour's, so an option says what the chart's own "over N days" will.
const Ranges = (() => {
  const NAMES = ["January", "February", "March", "April", "May", "June", "July", "August",
    "September", "October", "November", "December"];
  const SEASONS = [["winter", "Winter", 11], ["spring", "Spring", 2], ["summer", "Summer", 5], ["autumn", "Autumn", 8]];
  const TRAILING = [["last-7", "Last 7 days", 7], ["last-31", "Last 31 days", 31]];
  const DEFAULT = {p: "last-31", y: null};
  const PERIODS = new Map([
    ...NAMES.map((label, m) => [`m${m + 1}`, {label, group: "Month", months: [m]}]),
    ...SEASONS.map(([id, label, m]) => [id, {label, group: "Season", months: [m, (m + 1) % 12, (m + 2) % 12]}])]);
  // The year a month of a period belongs to: January's winter began last year.
  const yearOf = (period, y, m) => (m < period.months[0] ? y - 1 : y);
  const yearName = (p, y) => (p === "winter" ? `${y}–${String(y + 1).slice(2)}` : String(y));
  const add = (into, v) => { v.forEach((n, h) => { into[h] += n; }); return into; };
  const none = () => Array(24).fill(0);
  const days = (n) => `${n.toLocaleString("en-US")} day${n === 1 ? "" : "s"}`;

  function catalog(coverage, takes = ["once", "every"]) {
    const months = Object.entries(coverage || {}).map(([key, v]) => ({y: Number(key.slice(0, 4)), m: Number(key.slice(5)) - 1, v}));
    const newest = months.length ? months.reduce((a, b) => (b.y * 12 + b.m > a.y * 12 + a.m ? b : a)) : null;
    const out = {all: Math.max(...months.reduce((s, x) => add(s, x.v), none())), periods: new Map()};
    for (const [id, period] of PERIODS) {
      const years = new Map();
      months.filter((x) => period.months.includes(x.m)).forEach((x) => {
        const y = yearOf(period, x.y, x.m);
        years.set(y, add(years.get(y) || none(), x.v));
      });
      // A day or less at an archive's edge is not a month; the month under
      // way is, from its first day.
      const list = [...years].map(([y, v]) => ({y, label: yearName(id, y), days: Math.max(...v)}))
        .filter((o) => o.days > 1 || (newest && period.months.includes(newest.m) && yearOf(period, newest.y, newest.m) === o.y))
        .sort((a, b) => b.y - a.y);
      if (!list.length) continue;
      const every = takes.includes("every") && list.length > 1
        ? {n: list.length, days: Math.max(...[...years.values()].reduce(add, none()))} : null;
      out.periods.set(id, {id, ...period, years: list, every});
    }
    return out;
  }
  // A selection the catalog offers: itself, the same period in its newest
  // year, or the default.
  function settle(sel, cat) {
    if (!sel || !sel.p) return DEFAULT;
    if (sel.p === "all" || TRAILING.some(([id]) => id === sel.p)) return {p: sel.p, y: null};
    const got = cat.periods.get(sel.p);
    if (!got) return DEFAULT;
    if (sel.y === "every" && got.every) return sel;
    return got.years.some((o) => o.y === sel.y) ? sel : {p: sel.p, y: got.years[0].y};
  }
  // Whether an hour is inside a selection, given the newest hour counted.
  function keep(sel, newest) {
    if (sel.p === "all") return () => true;
    const back = TRAILING.find(([id]) => id === sel.p);
    if (back) return (ms) => ms > newest - back[2] * 24 * HOUR_MS && ms <= newest;
    const period = PERIODS.get(sel.p);
    return (ms) => {
      const d = CoastTime.at(ms);
      return period.months.includes(d.m) && (sel.y === "every" || yearOf(period, d.y, d.m) === sel.y);
    };
  }
  // Whether a selection needs hours from before `first`, the oldest loaded.
  function reachesBefore(sel, first, newest) {
    const back = TRAILING.find(([id]) => id === sel.p);
    if (back) return newest - back[2] * 24 * HOUR_MS < first - HOUR_MS;
    if (sel.p === "all" || sel.y === "every") return true;
    const d = CoastTime.at(first), m0 = PERIODS.get(sel.p).months[0];
    return sel.y * 12 + m0 < d.y * 12 + d.m || (sel.y * 12 + m0 === d.y * 12 + d.m && !(d.d === 1 && d.h === 0));
  }
  // In words, for a chart's spoken label: "December, every year".
  function said(sel, cat) {
    const back = TRAILING.find(([id]) => id === sel.p);
    if (back) return back[1].toLowerCase();
    if (sel.p === "all") return "the whole archive";
    return `${PERIODS.get(sel.p).label}, ${sel.y === "every" ? "every year" : yearName(sel.p, sel.y)}`;
  }
  // Two of the page's menus: the period, and for a month or season its year.
  function menu(sel, cat) {
    const opt = (id, label, on) => `<option value="${id}"${on ? " selected" : ""}>${label}</option>`;
    const group = (name) => `<optgroup label="${name}">` + [...cat.periods.values()].filter((p) => p.group === name)
      .map((p) => opt(p.id, p.label, p.id === sel.p)).join("") + `</optgroup>`;
    const got = cat.periods.get(sel.p);
    return `<div class="range-menu"><span class="pick-wrap"><select class="pick" data-range-period aria-label="Which days this chart counts">`
      + `<optgroup label="Recent">${TRAILING.map(([id, label]) => opt(id, label, id === sel.p)).join("")}`
      + `${opt("all", `All, ${days(cat.all)}`, sel.p === "all")}</optgroup>${group("Season")}${group("Month")}</select></span>`
      + (got ? `<span class="pick-wrap"><select class="pick" data-range-year aria-label="Which year">`
        + (got.every ? opt("every", `Every year, ${days(got.every.days)}`, sel.y === "every") : "")
        + got.years.map((o) => opt(o.y, `${o.label}, ${days(o.days)}`, o.y === sel.y)).join("")
        + `</select></span>` : "") + `</div>`;
  }
  return {catalog, settle, keep, reachesBefore, said, menu, DEFAULT};
})();
// The range a chart counts, for a view that takes one: what it asks for, what
// its dataset offers, and the hours it leaves. Null for a view without.
const RANGE_CATS = new Map();
function chartRangeOf(key) {
  const c = chartSlot(key), v = c && chartViewOf(c.view);
  if (!v || !v.ranges || !WT || !WT.coverage) return null;
  const memo = `${v.subj}|${WT.generated_utc}|${v.ranges}`;
  if (!RANGE_CATS.has(memo)) { RANGE_CATS.clear(); RANGE_CATS.set(memo, Ranges.catalog(WT.coverage[v.subj], v.ranges)); }
  const cat = RANGE_CATS.get(memo), sel = Ranges.settle(c.range, cat);
  const steps = chartSteps(v.subj), newest = Date.parse(steps[steps.length - 1].valid_utc);
  const short = Ranges.reachesBefore(sel, Date.parse(steps[0].valid_utc), newest) && WT_ALL_STATE !== "loaded";
  if (short) wantWT();
  return {cat, sel, steps, short, keep: Ranges.keep(sel, newest), id: `${sel.p}|${sel.y}`};
}

const SHORE = {w: 320, h: 150, l: 4, r: 6, t: 10, b: 20};''')
rep('wind: [{id: "wind", label: "Wind"}, {id: "shore", label: "Shore direction", at: "breaks"}],',
    'wind: [{id: "wind", label: "Wind"}, {id: "shore", label: "Shore direction", at: "breaks", ranges: ["once", "every"]}],')
rep('const WT_STATIC = {shore: (brk) => shoreBody(chartSteps("wind"), brk),', 'const WT_STATIC = {shore: (brk, key) => shoreBody(key, brk),')
rep('inner = WT_STATIC[v.id](chartWhose(c));', 'inner = WT_STATIC[v.id](chartWhose(c), key);')
rep('function shoreProfile(steps, brk) {\n', '''const SHORE_MEMO = new Map();
function shoreProfile(steps, brk, range = null) {
  const memo = `${steps.key}|${brk}|${range ? range.id : ""}`;
  if (!SHORE_MEMO.has(memo)) {
    if (SHORE_MEMO.size > 24) SHORE_MEMO.clear();
    SHORE_MEMO.set(memo, shoreCount(steps, brk, range));
  }
  return SHORE_MEMO.get(memo);
}
function shoreCount(steps, brk, range) {
''')
rep('''  const blank = () => ({off: 0, cross: 0, on: 0, still: 0, n: 0});''',
    '''  const blank = () => ({off: 0, cross: 0, on: 0, still: 0, n: 0, days: 0, last: null});''')
rep('''  steps.forEach((s) => {
    const w = fc ? s.fc : s.seen;
    const kind = shoreKind(w, card.shore_normal_deg);
    if (!kind) return;
    const row = rows[new Date(s.valid_utc).getHours()];
    row[kind] += 1; row.n += 1;''', '''  steps.forEach((s) => {
    const w = fc ? s.fc : s.seen;
    const ms = Date.parse(s.valid_utc);
    if (range && !range.keep(ms)) return;
    const kind = shoreKind(w, card.shore_normal_deg);
    if (!kind) return;
    const d = CoastTime.at(ms), row = rows[d.h];
    row[kind] += 1; row.n += 1;
    // Days, not readings: 1 AM comes twice on the night the clocks go back.
    if (row.last !== d.day) { row.days += 1; row.last = d.day; }''')
rep('const when = at == null ? "all hours" : `${hourName(at)}, over ${r.n} day${r.n === 1 ? "" : "s"}`;',
    'const when = at == null ? "all hours" : `${hourSaid(at)}, over ${r.days.toLocaleString("en-US")} day${r.days === 1 ? "" : "s"}`;')
rep('${at == null ? "all hours" : hourName(at)}</b> &middot; nothing to count', '${at == null ? "all hours" : hourSaid(at)}</b> &middot; nothing to count')
a = t.index('function shoreBody(steps, brk) {'); b = t.index('// The break a static chart is drawn at.', a)
t = t[:a] + '''function shoreBody(key, brk) {
  const steps = chartSteps("wind"), range = chartRangeOf(key);
  const p = steps && steps.length ? shoreProfile(steps, brk, range) : null;
  if (!p) return `<span class="src">${period(CHAIN === "fc" ? "No local forecast hours to count" : "The wind's hours are not loaded")}</span>`;
  // Its hours still on their way, a range draws nothing: a part of it counted
  // would read as the whole.
  const failed = range && range.short && WT_ALL_STATE === "failed";
  return `<div class="readout" aria-live="polite"><div>${range && range.short
      ? (failed ? "Earlier hours could not be loaded." : "Loading earlier hours…") : shoreRead(p, null)}</div></div>
       <div class="plot profile" data-kind="shore">${shorePlot(range && range.short ? {...p, rows: p.rows.map((r) => ({...r, n: 0}))} : p, null)}</div>
       ${range ? `<div class="under">${Ranges.menu(range.sel, range.cat)}</div>` : ""}
       <div class="legend">${SHORE_KINDS.map((k) => `<span><i class="sw ${k.cls}"></i>${k.label}</span>`).join("")}</div>`;
}
''' + t[b:]
rep('''  const p = shoreProfile(chartSteps("wind"), plotBreak(plot));
  if (!p) return;''', '''  const range = chartRangeOf(plot.closest("[data-chart]").getAttribute("data-chart"));
  const p = shoreProfile(chartSteps("wind"), plotBreak(plot), range);
  if (!p || (range && range.short)) return;''')
# Picking, and keeping what was picked.
rep('''    const pick = e.target.closest("select[data-chart-mode]");
    if (!pick) return;''', '''    const coarseNow = window.matchMedia && window.matchMedia("(pointer: coarse)").matches;
    const ranged = e.target.closest("select[data-range-period], select[data-range-year]");
    if (ranged) {
      const key = idOf(ranged), c = chartSlot(key), was = chartRangeOf(key);
      if (!c || !was) return;
      // A new month or season keeps the year in view, so two can be compared.
      c.range = ranged.hasAttribute("data-range-period") ? {p: ranged.value, y: was.sel.y}
        : {p: was.sel.p, y: ranged.value === "every" ? "every" : Number(ranged.value)};
      keepCharts();
      chartRedraw(coarseNow ? null : `[data-chart="${key}"] select[${ranged.hasAttribute("data-range-period") ? "data-range-period" : "data-range-year"}]`);
      return;
    }
    const pick = e.target.closest("select[data-chart-mode]");
    if (!pick) return;''')
rep('''    .map((c) => ({view: c.view, whose: c.whose, own: c.own,
''', '''    .map((c) => ({view: c.view, whose: c.whose, own: c.own, range: c.range || null,
''')
rep('return {k: ++CHART_K, view: c.view, whose: own ? c.whose : null, own, win};',
    'return {k: ++CHART_K, view: c.view, whose: own ? c.whose : null, own, win, range: c.range || null};')
rep('return {k: ++CHART_K, view: viewId, whose: null, own: false, win: null};', 'return {k: ++CHART_K, view: viewId, whose: null, own: false, win: null, range: null};')
rep('.chart .ranges{display:flex;gap:2px}', '''.chart .ranges{display:flex;gap:2px}
.chart .range-menu{display:flex;justify-content:flex-end;gap:6px;max-width:100%}
.chart .range-menu .pick-wrap{flex:0 1 auto;min-width:0}
.chart .range-menu .pick{min-width:0;max-width:100%;text-overflow:ellipsis;field-sizing:content}''')
# ---- 4. Dense dots as one shape -----------------------------------------------
rep('function chartPlot(id, spec, at, steps', '''// Dots in a crowd: over a few hundred, one path for each kind, a dot a pixel,
// because six years of gusts and directions as 9,000 circles took the page two
// seconds to lay out at every redraw. `list` is {x, y, r, cls}.
const DOTS_APART = 400;
function dotMarks(list) {
  const f = (v) => v.toFixed(1);
  if (list.length <= DOTS_APART) {
    return list.map((d) => `<circle class="${d.cls}" cx="${f(d.x)}" cy="${f(d.y)}" r="${f(d.r)}"/>`).join("");
  }
  const kinds = new Map(), seen = new Set();
  list.forEach((d) => {
    const key = `${d.cls}|${Math.round(d.x)}|${Math.round(d.y)}`;
    if (seen.has(key)) return;
    seen.add(key);
    const r = f(d.r), w = f(2 * d.r);
    const mark = `M${f(d.x - d.r)},${f(d.y)}a${r},${r} 0 1 0 ${w},0a${r},${r} 0 1 0 -${w},0`;
    kinds.set(d.cls, (kinds.get(d.cls) || "") + mark);
  });
  return [...kinds].map(([cls, d]) => `<path class="${cls}" d="${d}"/>`).join("");
}
function chartPlot(id, spec, at, steps''')
rep('''    const seen = new Set();
    pts.forEach(({i, v, cls}) => {
      const x = X(i), y = D(v), key = `${Math.round(x)}|${Math.round(y)}|${cls || ""}`;
      if (seen.has(key)) return;
      seen.add(key);
      lane += `<circle class="${cls || "dir"}" cx="${f(x)}" cy="${f(y)}" r="1.5"/>`;
    });''', '''    const seen = new Set(), marks = [];
    pts.forEach(({i, v, cls}) => {
      const x = X(i), y = D(v), key = `${Math.round(x)}|${Math.round(y)}|${cls || ""}`;
      if (seen.has(key)) return;
      seen.add(key);
      marks.push({x, y, r: 1.5, cls: cls || "dir"});
    });
    lane += dotMarks(marks);''')
rep('''  let dots = "";
  (spec.dots || []).forEach((d) => {
    if (d.i < a || d.i > z) return;
    dots += `<circle class="${d.cls}${d.i === at ? " on" : ""}" cx="${f(X(d.i))}" cy="${f(Y(d.v))}" r="${d.r.toFixed(1)}"/>`;
  });''', '''  const dots = dotMarks((spec.dots || []).filter((d) => d.i >= a && d.i <= z)
    .map((d) => ({x: X(d.i), y: Y(d.v), r: d.r, cls: `${d.cls}${d.i === at ? " on" : ""}`})));''')
open(dst, "w", encoding="utf-8").write(t)
print("ok", len(t))

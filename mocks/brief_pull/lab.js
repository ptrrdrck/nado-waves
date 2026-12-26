// The lab's own (README.md): which version is on, and a line for each swipe
// begun in the open Briefing.
(function () {
  const ROUND = 2;                             // on the panel, so a copy Safari kept is known for one
  const NAMES = ["", "As it is", "Pager not contained", "No pager", "Our own pull"];
  const v = Math.max(1, Math.min(4, Number(new URLSearchParams(location.search).get("v")) || 4));
  const LOG = "pull-lab-log-2", LAST = "pull-lab-last";
  const get = (k, none) => { try { return JSON.parse(sessionStorage.getItem(k)) || none; } catch { return none; } };
  const put = (k, x) => { try { sessionStorage.setItem(k, JSON.stringify(x)); } catch { /* private */ } };
  const css = document.createElement("style");
  if (v === 2) css.textContent = ":root:not([data-layout=console]) .pager{overscroll-behavior:auto!important}";
  if (v === 3) css.textContent = ":root:not([data-layout=console]) .pager{overflow:visible!important;scroll-snap-type:none!important}#fc-page{display:none!important}";
  document.head.append(css);
  if (v === 4) wireBriefReload();

  const box = document.createElement("div");
  box.style.cssText = "position:fixed;z-index:9999;left:8px;right:8px;bottom:calc(8px + env(safe-area-inset-bottom,0px));" +
    "padding:8px;border-radius:10px;background:rgba(20,20,20,.92);color:#eee;font:12px/1.4 -apple-system,system-ui,sans-serif";
  document.body.append(box);
  const words = (r) => `${r.v} ${NAMES[r.v]}: ${r.dir} ${r.finger} px. Briefing ${r.inner}, page ${r.page}, ours ${r.own}. ${r.reloaded ? "RELOADED" : "no reload"}`;
  // For the copy only: where it began, its first move, and how many of its moves could be taken from the browser.
  const more = (r) => ` [r${r.round} from ${r.at}; first ${r.first}; cancelable ${r.can}/${r.moves}; ${r.end}]`;
  const all = () => [`${navigator.userAgent}`, `${innerWidth}x${innerHeight}@${devicePixelRatio}`, `round ${ROUND}`, ...get(LOG, []).map((r) => words(r) + more(r))].join("\n");
  function paint() {
    const log = get(LOG, []);
    box.innerHTML = `<div style="display:flex;gap:6px;margin-bottom:6px">${[1, 2, 3, 4].map((n) =>
      `<button data-v="${n}" style="flex:1;font:600 15px system-ui;padding:9px 0;border:0;border-radius:7px;color:#fff;background:${n === v ? "#0a7d5a" : "#444"}">${n}</button>`).join("")}
      <button data-copy style="font:14px system-ui;padding:9px 10px;border:0;border-radius:7px;color:#fff;background:#444">Copy</button></div>
      <div><b>${v} ${NAMES[v]}</b> (round ${ROUND}). Pull down inside the open Briefing.</div>${log.slice(-3).map((r) => `<div>${words(r)}</div>`).join("")}`;
  }
  box.addEventListener("click", (e) => {
    const b = e.target.closest("button");
    if (!b) return;
    // Not a bare "?v=": the page's <base> is the live page's folder.
    if (b.dataset.v) { location.assign(`${location.pathname}?v=${b.dataset.v}&r=${ROUND}`); return; }
    navigator.clipboard.writeText(all()).then(() => { b.textContent = "Copied"; setTimeout(paint, 1200); }, () => prompt("Copy this", all()));
  });

  // A pull the last page saw, and this one is what came of it.
  const last = get(LAST, null);
  if (last && Date.now() - last.t < 8000) put(LOG, [...get(LOG, []), {...last, reloaded: true}].slice(-40));
  put(LAST, null);
  paint();

  let S = null;
  const px = (n) => `${n > 0 ? "+" : ""}${Math.round(n)}`;
  function sample() {
    if (!S) return;
    const body = $("brief-body"), inner = body ? body.scrollTop - S.inner0 : 0, page = scrollY - S.page0;
    if (Math.abs(inner) > Math.abs(S.inner)) S.inner = inner;
    if (Math.abs(page) > Math.abs(S.page)) S.page = page;
    S.own = Math.max(S.own, new DOMMatrix(getComputedStyle($("now-page")).transform).m42);
    requestAnimationFrame(sample);
  }
  const record = (s) => ({t: Date.now(), v, dir: s.d > 0 ? "down" : "up", finger: Math.abs(Math.round(s.d)), inner: px(s.inner), page: px(s.page), own: px(s.own),
    round: ROUND, at: `Briefing ${Math.round(s.inner0)} page ${Math.round(s.page0)}`, first: s.first, can: s.can, moves: s.moves, end: s.end});
  addEventListener("touchstart", (e) => {
    const body = $("brief-body");
    if (!body || !body.contains(e.target)) return;
    if (S) clearTimeout(S.timer);
    const idle = !S;
    S = {y: e.touches[0].clientY, d: 0, inner0: body.scrollTop, page0: scrollY, inner: 0, page: 0, own: 0, timer: 0,
         x: e.touches[0].clientX, first: "none", can: 0, moves: 0, end: "held"};
    if (idle) requestAnimationFrame(sample);
    // On the element: a touch whose element a redraw took is told to it alone.
    const s = S, el = e.target;
    const move = (m) => {
      const q = m.changedTouches[0];
      s.d = q.clientY - s.y;
      if (!s.moves++) s.first = `${(q.clientX - s.x).toFixed(1)},${s.d.toFixed(1)}${m.cancelable ? "" : " not ours to take"}`;
      if (m.cancelable) s.can++;
      // Safari may reload before the finger's lift is told.
      if (s.end === "held" && Math.abs(s.d) > 60) { s.end = "still held"; put(LAST, record(s)); }
    };
    const end = (m) => {
      s.end = m.type;
      el.removeEventListener("touchmove", move);
      if (S !== s) return;
      if (Math.abs(s.d) < 10) { S = null; return; }
      put(LAST, record(s));
      s.timer = setTimeout(() => {
        const r = record(s);
        put(LAST, null);
        put(LOG, [...get(LOG, []), {...r, reloaded: false}].slice(-40));
        S = null;
        paint();
      }, 2500);
    };
    el.addEventListener("touchmove", move, {passive: true});
    el.addEventListener("touchend", end, {once: true});
    el.addEventListener("touchcancel", end, {once: true});
  }, {passive: true, capture: true});
})();

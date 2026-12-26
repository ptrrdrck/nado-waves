// THE PAGE PULLED DOWN FROM THE OPEN BRIEFING (owner's request, 2026-12-25).
// The Briefing at its top and the page at its own, a finger down in the
// Briefing moves the whole page, as Safari's own pull does from anywhere else
// on it: the cards give under the finger, the title and the tabs stay, and a
// spinner fills in the room that opens. Let go past BRIEF_PULL.go the page
// reloads; sooner, it goes back. The first move settles whose the touch is:
// up is the Briefing's scroll and sideways the swipe between the tabs, both
// the browser's own. Waited on for even 3 px, Safari may have it already.
const BRIEF_PULL = {
  go: 72,             // px the page stands down for a reload
  hold: 56,           // px it waits at while the reload comes
  back: 320,          // ms back up
  lost: 8000,         // ms before a reload that never came lets the page go
};
// UIScrollView's give past its end, and the finger's way for a given one.
const pullGive = (d, h) => (d <= 0 ? 0 : h * (1 - 1 / (d * 0.55 / h + 1)));
const pullFinger = (y, h) => (y <= 0 ? 0 : (h / 0.55) * (1 / (1 - y / h) - 1));
function wireBriefReload(reload = () => location.reload()) {
  const host = $("briefing"), page = $("now-page");
  const sign = document.createElement("div");
  sign.className = "brief-spin";
  sign.setAttribute("aria-hidden", "true");
  sign.innerHTML = `<svg width="26" height="26" viewBox="-13 -13 26 26">${[...Array(8)].map((_, i) =>
    `<path d="M0 -6.5V-11" transform="rotate(${i * 45})"/>`).join("")}</svg>`;
  document.body.append(sign);                  // not in .wrap, which gives its children its own width
  const spokes = [...sign.querySelectorAll("path")];
  let P = null, at = 0, back = null, going = false;
  const place = (y) => {
    at = y;
    page.style.transform = y ? `translate3d(0,${y}px,0)` : "";
    // Midway in the room between the tabs and the Briefing's line.
    sign.style.transform = `translate(-50%,-50%) translateY(${y / 2}px)`;
    const f = Math.min(1, y / BRIEF_PULL.go);
    sign.style.opacity = y ? "1" : "0";
    spokes.forEach((s, i) => { s.style.opacity = going ? "" : String(Math.max(0, Math.min(1, f * 8 - i))); });
    sign.classList.toggle("ready", f >= 1);
  };
  const now = () => (back ? new DOMMatrix(getComputedStyle(page).transform).m42 : at);
  const rest = () => { page.style.willChange = ""; place(0); };
  function run(to, done) {
    const from = now();
    if (back) { back.forEach((a) => { a.onfinish = null; a.cancel(); }); back = null; }
    place(to);
    if (Math.abs(from - to) < 0.5 || stillMotion()) { done(); return; }
    const timing = {duration: BRIEF_PULL.back, easing: "cubic-bezier(.2,.8,.2,1)"};
    const y = (v) => ({transform: `translate3d(0,${v}px,0)`});
    const s = (v) => ({transform: `translate(-50%,-50%) translateY(${v / 2}px)`, opacity: v ? 1 : 0});
    back = [page.animate([y(from), y(to)], timing), sign.animate([s(from), s(to)], timing)];
    back[0].onfinish = () => { back = null; done(); };
  }
  function go() {
    going = true;
    sign.classList.add("going");
    run(BRIEF_PULL.hold, () => {});
    setTimeout(() => { going = false; sign.classList.remove("going"); run(0, rest); }, BRIEF_PULL.lost);
    reload();
  }
  const finger = (e) => P && [...e.changedTouches].find((t) => t.identifier === P.id);
  function move(e) {
    const touch = finger(e);
    if (!touch) return;
    const down = touch.clientY - P.y0, side = Math.abs(touch.clientX - P.x0);
    if (!P.ours) {
      if (!down && !side && e.cancelable) return;                // it has not moved yet
      if (!e.cancelable || down <= side || e.touches.length > 1) { drop(); return; }
      P.ours = true;
      PG.x0 = null;
      page.style.willChange = "transform";
      const from = now();
      if (back) { back.forEach((a) => { a.onfinish = null; a.cancel(); }); back = null; }
      P.y0 = touch.clientY - pullFinger(from, innerHeight);      // no jump as it starts
    }
    if (e.cancelable) e.preventDefault();
    P.y = touch.clientY;
    if (!P.raf) P.raf = requestAnimationFrame(() => {
      if (!P) return;
      P.raf = 0;
      place(pullGive(P.y - P.y0, innerHeight));
    });
  }
  function lift(e) {
    if (!finger(e)) return;
    const p = P;
    drop();
    if (!p.ours) return;
    if (e.cancelable) e.preventDefault();                        // no click on what is under it
    place(pullGive(p.y - p.y0, innerHeight));
    if (e.type !== "touchcancel" && at >= BRIEF_PULL.go) go(); else run(0, rest);
  }
  function drop() {
    cancelAnimationFrame(P.raf);
    for (const [type, heard] of P.gone) P.el.removeEventListener(type, heard);
    P = null;
  }
  // Heard on the Briefing, and from before any touch: Safari gives a listener
  // put on during the touch every move but never the say over it (WebKit bug
  // 184250), and the Briefing stretched in place of the page (owner's iPhone,
  // 2026-12-25).
  host.addEventListener("touchmove", move, {passive: false});
  host.addEventListener("touchend", lift, {passive: false});
  host.addEventListener("touchcancel", lift);
  host.addEventListener("touchstart", (e) => {
    if (P && P.ours) return;
    if (P) drop();
    const body = $("brief-body");
    if (going || e.touches.length !== 1 || !BRIEF_OPEN || WIDE() || !body || !body.contains(e.target)) return;
    if (body.scrollTop > 0 || pageY() > 0 || BRIEF_DRAG || briefSliding() || pagerBusy()) return;
    const touch = e.touches[0];
    P = {id: touch.identifier, el: e.target, x0: touch.clientX, y0: touch.clientY, y: touch.clientY, ours: false, raf: 0};
    // A redraw takes what the finger is on off the page, and the rest of its
    // touch is told to that alone.
    const el = P.el, off = (heard) => (e) => { if (!host.contains(el)) heard(e); };
    P.gone = [["touchmove", off(move)], ["touchend", off(lift)], ["touchcancel", off(lift)]];
    for (const [type, heard] of P.gone) el.addEventListener(type, heard, {passive: false});
  }, {passive: true});
  place(0);
}
{
  const css = document.createElement("style");
  css.textContent = `
.brief-spin{position:fixed;z-index:18;left:50%;pointer-events:none;opacity:0;
  top:calc(18px + env(safe-area-inset-top,0px) + var(--ttl-d) + var(--tabs-h) + 9px)}
.brief-spin svg{display:block}
.brief-spin path{stroke:var(--soft);stroke-width:2.4;stroke-linecap:round}
.brief-spin.ready path{stroke:var(--ink)}
.brief-spin.going path{animation:brief-spoke .8s linear infinite}
${[...Array(8)].map((_, i) => `.brief-spin.going path:nth-child(${i + 1}){animation-delay:${(i - 8) * 100}ms}`).join("\n")}
@keyframes brief-spoke{from{opacity:1}to{opacity:.2}}`;
  document.head.append(css);
}

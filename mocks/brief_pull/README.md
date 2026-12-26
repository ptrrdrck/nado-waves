# Pulling the page down from the open Briefing: a test page

Owner's request, 2026-12-25: with the Briefing open and at its top, a swipe
down in it pulls the whole page down to reload it. The page has asked the
browser for that since 2026-10-23 (`overscroll-behavior-y: auto` on the fold)
and Chromium does it; the owner's iPhone does not, and no session can run
iOS's own scrolling. So this is the real page with the suspects switched off
one at a time, and a fallback that needs nothing of Safari:

| `?v=` | what it is | if this one reloads |
|---|---|---|
| 1 | the page as it is | nothing to fix |
| 2 | the pager without `overscroll-behavior-x: contain` | one line of CSS |
| 3 | no pager (LIVE alone, no swipe to Forecast) | the pager is the cause; not a fix by itself |
| 4 | the page's own pull (`pull.js`), the browser kept out of it | port `pull.js` into `app/forecast.html` |

The panel at the foot says, for each swipe begun in the Briefing, which box
moved: the Briefing's scroll or the page's (iOS reports a stretch past the top
as a negative scroll), how far version 4 drew the page down, and whether the
page reloaded. Copy adds each touch's first move and how many of its moves the
browser let the page cancel.

    python3 mocks/brief_pull/build_page.py <the forecast repo>/lab/pull.html

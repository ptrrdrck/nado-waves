_Read before touching app/forecast.html's tabs, card title rows and provenance pills, charts, past forecast hours, folds and their slide, the page foot, wide layouts, the week strip, the log-first gate, units, or the delivery bundle._

# App surface: tabs, title rows, pills, charts, folds, layouts

Moved verbatim from CLAUDE.md on 2026-11-14 (the context-reduction
restructure); CLAUDE.md keeps the one-line rule and points here.

## Build order 6: the two tabs

6. **App surface — built, `app/forecast.html`, published by
   `forecast/publish.py`.** **Two tabs, and they are two evidence chains
   rather than two views of one.** *Now* is built only from measurements
   (`now.json`: NDBC directional spectrum, KNZY METAR, measured water level);
   *Forecast* only from a model (`forecast.json`: GFS-Wave). The observed
   tab's label reads **“LIVE”**, quotation marks included (owner's call,
   2026-10-01, replacing 2026-09-30's NOW(ISH)): it points at the updating
   feeds, the quotes keep it from claiming the present, and each card's
   countdown is what states how live the reading actually is. Each renders its
   own "standing on" block from whatever keys its file carries, because the
   two name different levels — both on `app/docs.html`, each under its own
   heading and from its own file, beside the "physically derived" caveat and
   the cycle line; it is the live page's one link (it replaced info.html and
   geometry.html, 2026-10-02).

   **Both chains are drawn at once, each into its own page** (handoff item
   41, step 1, 2026-12-06; no visible change): `#now-page` and `#fc-page`
   (`data-chain`), each `display: contents` so the layouts place their
   children as before, the one out of view `hidden`. An element both pages
   carry has a page's id, `now-x` / `fc-x` (`pid()` writes one for the chain
   being drawn, `pg(chain, x)` reads one); its CSS is `:is(#now-x,#fc-x)`,
   which keeps an id's specificity. Elements only one chain has keep their
   plain ids (`#briefing`, `#seek`, `#fc-alerts`). **`VIEW` is the tab in
   view; `CHAIN` the chain being drawn or handled** (`inChain(chain, fn)`;
   outside one, the chain in view). Each chain keeps its own chart hour and
   rose (`useChain` swaps `CHART_AT`, `ROSE_TRAIN`, `ROSE_PHASE`,
   `ROSE_PLAYING`); everything that carried across a tab switch is shared
   still (units, theme, the picked break tab, the tray and the folds,
   `ROSE_MODE`, the picks). Each page's handlers are wired on its own strip
   with `listen`, which runs them in the chain of the page the event came
   from, never the tab in view. **The maps stay one per break, carried to
   the tab in view** (owner's call, 2026-12-06, B of two): measured in
   headless Chromium (SwiftShader), a phone at 390 px @3x held 294 MB of
   GPU process and 370 MB of renderer with three maps, 437 and 480 with
   six (+143 / +110 MB); the stack at 1100 @1x 145 / 387 against
   169 / 470; a new map takes 0.4-0.8 s to idle. The waiting tab's picture
   of its map is step 2's.

   **The two pages sit side by side in a native pager** (handoff item 41,
   step 2, owner's calls 2026-12-06 and -07, built over four rounds on the
   owner's iPhone; the commit messages carry each round's measurements).
   On the phone, tablet and stack, `#pager` is the browser's own sideways
   scroll-snap (`scroll-snap-stop: always`): iOS's paging, flick and
   bounce, nothing tuned by us. A swipe starts anywhere, over text and
   controls; what keeps its own sideways drag is the charts (`pan-y`), the
   strip under each (`none`; since 2026-12-23 the pager's touch handlers skip
   a drag that starts on either, or it went into swipe mode under it), the
   week strip (`contain`) and the play bars (`none`); a one-finger drag on
   the map pages (the map's "two fingers" screen is held clear while the
   pages move). **The console has no pager**: its tabs switch at once.
   - **The document stays the vertical scroller**, so Safari's toolbar
     shrinks and the clock tap goes to the top (owner's verdict on the feel
     test: a pager whose pages scroll themselves loses both). The pager is
     as tall as the tab in view (`pagerFit`); the tab waiting beside it is
     held at its own place by `top` (`pagerHold`; a transform made it a
     layer of its own and drew the week strip 1.7 px low), and on landing
     that offset becomes the document's scroll in one task (`pagerSwap`),
     measured 0 px across the swap. Each tab keeps its own place
     (`PG.mem`). A landing comes on `scrollend`, the next touch or scroll,
     or a quiet timer, whichever is first, and redraws nothing: the page
     arriving was drawn while it waited (`pagerLand` carries the maps and
     the foot over and brings its roses to rest).
   - **A tab tap moves the pages on the page's 240 ms ease**
     (`PAGER_EASE`, scrollLeft stepped a frame at a time with the snap
     off); a tap mid-run turns it back from where it is. Reduced motion: a
     swipe still follows the finger, a tap lands at once.
   - **The tab bar is fixed** at the place it has at the top of the page,
     its room in the column kept by `.wrap`'s padding (`--tabs-h`, worked
     out from its CSS; the log-first gate hides it and takes its place).
     Sticky, iOS lost it for two frames when the landing scrolled the
     document. Nothing is round it: the pages show about it. Its highlight
     is one thumb following the pages (`pagerThumb`).
   - **Each page is closed sideways** (`overflow-x: clip`) or its own
     overflow takes the swipe; the pager is `overflow-y: hidden` with
     `align-items: flex-start`, so each page is its own height. The pager
     reaches past the document's top (`--pg-lift`) and, while the pages
     move, a screen past its end (`pagerMoving`), so the page sliding in
     is drawn whole; the foot goes with the page in view and the waiting
     page shows a copy (`pagerFoot`).
   - **Draws never land under a finger**: a refresh asked for while the
     pages move is queued (`PG.queue`) and drawn on landing, the page out
     of view first and the one in view last (it adopts the maps). A shared
     fold toggled on one page reaches the waiting page by redrawing it
     soon after (`pagerWaitSoon`).
   - **Turned on, the pager is put on the tab in view at once**
     (`pagerSync`'s `pagerJump`, before anything asks `pagerBusy()`):
     nothing can be mid-swipe then. 2026-12-08 (owner's iPhone, its log
     from `lab/load.html`): a reload from Forecast (the tab is remembered)
     left the pages on LIVE under `PG.at` 1, read as a swipe 393 px off,
     and every draw after the first (the Briefing, the Swell headline, the
     Offshore and Today boxes) was queued until a touch landed it on LIVE.
     A reload now opens on the tab it left, as before the pager.
   - **A full-screen chart is let go only by its own chain's drawing**:
     both pages are drawn on every refresh, and `CHART_MAX`'s key carries
     its chain, so the other chain's list never holds it (2026-12-07: full
     screen did nothing on the tablet and stack until this).
   - **Under Safari's status bar** (measured on the owner's iPhone,
     `lab/edge.html`, 2026-12-07): Safari shows the document's own rows
     there, blurred, only from the document's top down; above it Safari
     fills the strip itself (WebKit's scroll pocket over the page
     background, or a solid fill when a qualifying fixed element sits at
     the top centre). So when the tab left was near its top, the arriving
     tab's cards appear under the clock only when the landing scrolls the
     document. Kept as is (owner's call, 2026-12-07: the cards painting in
     on landing, not a solid fill).

## Title rows and provenance pills

   **Since 2026-11-08 every card's provenance sits in its TITLE ROW**
   (owner's design: option B of five mocked; `headPills`, `headRow`): the
   station pill pinned at the right edge, ONE pill growing out of its LEFT
   end (`.pill-lead`, the joined cut mirrored), and a tap switching that
   pill's text and nothing else -- no highlight, no pressed state. On LIVE
   the left pill is the age and a tap shows the countdown for 5 s
   (`HEAD_TAP_MS`), overdue too: the red dot says overdue and a tap shows the
   red count (owner's call, 2026-11-12, after "Overdue 2 d 12:35:31" pushed
   46086's pills under its name). A buoy's name gives way instead of the
   pills: it ends on an ellipsis and its row never wraps
   (`.chead:has(> .buoy-name)`).
   The dot keeps its 7 px inside a countdown RING with no track (`statusRing`:
   1.5 px of stroke at r 5.25, a 1 px gap of the pill between it and the
   dot, 12 px across; owner's pick 2026-11-10, C of three mocked, from 11 px
   with a 0.5 px gap), the arc the share of the wait left from the
   reading's stamp to due. On Forecast (`modelPills`) the first part is at
   the right with no dot, the second beside it, and a tap switches to the
   third for the same 5 s as LIVE's (owner's request, 2026-11-22; from
   2026-11-08 it stayed until the next tap), and the card's title -- "At
   the buoy" first -- ends on an ellipsis while it shows, as a buoy's name
   does, so the pills never wrap under it
   (`.chead:has(> button.chead-pills:not([data-head-live]))`). 46047's and
   46086's sit above their own headlines with no title beside them, and in
   the wide layouts each Buoys-card column's too, 46232's included (owner's
   call, same day). The space under a title row is the space above the
   card's Charts rule (10 px, box to box). No countdown shows a leading zero:
   "42 s" under a minute, never "0:42" (`hms`). What follows describes the
   pills' content; where it places them under the reading, this supersedes it.
   **Since 2026-11-09 the title row is BALANCED** (owner's pick of a mock of
   header and tab options: "Balanced", H3 + T2 + three tweaks, the pills in
   H1's style): every card title (`.cond > .lbl`, `.chead > .lbl`/`.sublbl`)
   the same capitals at 14 px, bold, in ink; the pills QUIET TEXT -- no
   fills and no joined cut, the age or model in `--faint`, a hairline, the
   station in ink at 500; the fold rows (Origin, Charts, Phase; never the
   Briefing's) in the old title type, 12.5 px grey capitals, so the reading
   is the card's heaviest line; "predicted" / "computed" set as a word on
   the paper grey, 4 px corners; the "LIVE" / Forecast tabs drawn as the
   break tabs are, the pick raised in the card colour with its words in
   `--surf`; and "Briefing" and the Forecast tab's weekday in the title
   type. A lone train of the headline's height dropped its height from the
   same day **until 2026-11-11, when the owner reversed it**: without the
   height the period and heading jumped sideways between break tabs, so
   every train row keeps its height.
   **Each buoy is named above its headline** (owner's request, 2026-11-09;
   `buoyTitle`): NDBC's name without its state, set as the station is
   (12 px, ink, 500) -- 46232's on a line of its own on a phone, where its
   pills are the Swell card's, and on both tabs; 46047's and 46086's, and
   every wide Buoys-card column's, across from their own pills. **Overdue
   is the red dot alone, no ring** (same day; since the Charts lab's
   overview strip it was drawn as wide as its card, ~380 px, the strip's
   `.over` size rule reaching every overdue mark: scoped to the strip,
   2026-12-24). **46047's bank is Tanner
   Bank, singular** (owner's call, same day): NDBC's metadata says "Tanner
   Banks, CA" and keeps saying it in the fetched files and the archived
   Briefing lines; `live.NAME_FIXES` corrects it where the name is read,
   so every name the page and docs show reads "Tanner Bank".
   Each buoy's feed is a pill at the START of its countdown line (owner's
   requests, 2026-10-09, moved there 2026-10-11 from beside the combined
   height, whose headline is now the height alone, as a break's is): "NDBC
   46232 •" (owner's request, 2026-11-06, back from 2026-10-12's "CDIP
   191 •": CDIP runs it, NDBC serves its spectra) and "NDBC 46047 •",
   replacing the "(NDBC <id>)" the name line carried. **The whole
   provenance is ONE line of joined pills** (owner's requests, 2026-10-11
   and -12): "NDBC 46232 • | <age> | <countdown>" (`feedPills`). A first line
   above it, "Point Loma South, CA | <when>" (the place alone, the time with
   no "Observed" or "Measured"; `placeWhen`), is built but switched off by
   `SHOW_PLACE_WHEN` (owner's call, same day: kept so it can come back).
   Each pill after the first grows out of the one before, corners 4 px; the
   LIVE Wind and Tide cards' too — "METAR KNZY • | <age> | <countdown>" and
   "NOAA 9410170 • | …" (their hidden first lines "NAS North Island" and
   "Coronado, CA", `tidesite.SITE_PLACE`, now.json `tide_place`), the dot
   on each card's own countdown; a line too wide for the card wraps a
   pill to start the next row as a pill of its own, in the joined one's
   footprint (`fitPills`), never past the card. 46047's "Open ocean witness" line is
   no longer provenance: words under its rose, above its pills with space
   between. **Each buoy's headline folds like a break's** (owner's request,
   same day; `buoyReading`): its caret and whole line fold out everything
   between it and the provenance -- trains, rose, those words -- closed
   until opened, each buoy its own state, kept across a refresh; selecting
   the Buoys tab opens 46232's (owner's request, 2026-10-13). Every buoy
   is named by NDBC's number (`feedName`); the registry still records
   46232's CDIP number (`stations.json` `cdip`), and nothing shows it. Ink at
   the provenance's 12 px on the picked row's background; 46232's sits under
   every swell tab, the break tabs too, because every break's numbers are
   that one spectrum. Each pill after the first grows out of the one before
   (owner's design, 2026-10-11; `feedPills`): it starts under that pill's
   right end, its left edge cut 2 px outside it (a CSS mask), and the
   countdown's words without the full stop the card's other
   countdowns keep (`dueSpan`'s `bare`). The dot runs on that
   buoy's own countdown instants (`dueInstants`), so it turns exactly when
   "Update due." and "Overdue …" do: green, green fading in and out
   while due (held at half strength under reduced motion), red overdue --
   dark mode's green and red on both themes (`--dot-ok`, `--dot-over`), and
   every card's "Overdue …" in that same red (owner's call, same day).
   LIVE only: the Forecast chain's buoy is a model.
   **The Forecast tab's provenance is the same joined pills, with no dot and
   no countdown** (owner's request, 2026-10-15): swell and the model's wind
   at the buoy "NDBC 46232 | GFS-Wave | Oct 15 at 5:00 AM, 9 h ahead" (the run
   and its lead; one name whatever `wave_source` says), Local "NWS |
   Grid SGX 56,13 | Updated …" (a past hour's from its own build's
   `local_wind_updated_utc` in `46232_shown/`, none where that build kept
   none), Tide "NOAA 9410170 | Harmonic | Departure …" or "No departure"
   ("Gauge departure" measured 358 px against the card's 330 at a 390 px
   phone; "Departure" 321). The hour is the seek bar's, no longer a
   "Forecast for" line. **KNZY never stands in on the Forecast tab** (owner's
   call, same day): it is not a forecast. A missing model wind reads "not
   collected yet" (under a past hour "no model wind for this hour", owner's
   wording), a missing NWS hour "no local forecast" and why.

## The Forecast tab's past hours, and the charts (Swell, Wind, Tide)

   **The Forecast tab reaches 48 h back** (owner's decision, 2026-09-26). For a
   past hour it shows what the page showed then: the newest run published
   before that hour, from `forecast.json`'s `past`, read back from the
   permanent log — **the full card, drawing and calculation table included**,
   from that build's own hour as it was published (`46232_shown/`). A past
   hour whose build kept only a headline says "The calculation for this hour
   was not kept" rather than borrowing another build's detail. Under it, in
   blue, is the measured chain rebuilt for that hour (`measured.json`). It opens on the first hour not yet passed, never
   one that has. **Under each Now card are the hourly charts** (in ONE
   Charts card a tab since 2026-11-30: "One Charts card a tab", below; owner's
   requests, 2026-09-27; `forecast/series.py`), in the owner's order
   (2026-10-05): Height, Window (ratio), **Origins** (owner's request, 2026-10-03;
   below) and North vs. South (north less south) — the 24 h %K view taken off
   the menu the same day by the owner's call, its spec (`buildSpec`'s
   "range") and `series.py`'s pct_k / pct_d kept so it can return — switched above the plot, folded out from an
   "Charts" line with the calculation's caret (closed until opened) — the
   last line on every card, below the provenance and under the card's one
   rule; the provenance has space above it, no rule (owner's calls,
   2026-10-02). **Each tab plots its own line in ink** — the break
   on a break's tab, the buoy on the buoy's (owner's call, 2026-09-28, after
   a round of per-break colours was rolled back). **Height alone draws the
   other two breaks under it** (owner's request, 2026-10-05), lighter and
   thinner in `--faint`, north to south, the second dashed — greys and a
   dash, never per-break colours — so the three compare at a glance on one
   axis; the readout names all three, the tab's own first. The buoy's tab and
   every other view keep one line. The Window chart carries a
   direction strip under it on the same hours: a dot an hour where the
   buoy's peak came from, never joined (the peak jumps between trains), over
   the break's open windows shaded. It says where the peak sits, never
   "inside" or "outside": the share is the whole spectrum through the
   windows, and a binary test on one bearing is what BRIEFING §10 retired.
   The readout sits against the plot and grows upward as it wraps, in room
   kept for three lines so a reading that wraps while scrubbing never moves
   the plot. The x axis zooms and pans — pinch, drag, ctrl + wheel, and
   1D / 7D / 1M / All — and a sideways swipe reads the hours under the finger
   into a readout ABOVE the plot, keeping the last on release; a vertical
   swipe still scrolls the page. It opens on the last day (owner's choice;
   the chart is picked from a menu, not tabs); the week is `series.json`, rebuilt
   each collection, ~37 s; past it, the committed archive (`series_all.json`
   from `data/series/`, fetched only when asked for). It is the observed
   chain; every past hour is REBUILT with today's chain, not
   remembered, and docs.html says so; a missing hour is a gap in the line at
   every zoom. **The Forecast tab has its own charts in the same place**
   (owner's request, 2026-09-29): the model's 3-hourly hours from 48 h back
   to the run's end, drawn from `forecast.json` (`fcSteps`), never from the
   Now series. Three views (owner's call, 2026-09-30, which folded the old
   "Forecast & observed" into the runs view): *Forecast + Observed* (the
   newest GFS-Wave run over the last eight runs' lines from
   `forecast.json`'s `runs`, `forecastlog.recent_runs`, with 46232 carried
   in beside the passed hours in blue), *Swell trains*
   (a dot per train at its period, sized by height, with a direction strip
   over the break's windows) and *North vs. South*; and on the buoy's tab
   only, *Ensemble* (below, build order 5). **Only the Ensemble view carries
   a band, and only beside the measured share of hours 46232 fell inside it;
   none shows a forecast-minus-observed difference**: nothing measures the
   breaks, and a run spread is not a range the swell will fall in — the page
   says so. The two tabs keep their own window, picked hour and
   view (`useChain`). **The Wind and Tide cards have charts too** (owner's
   request, 2026-09-30; `forecast/windtide.py` → `windtide.json`), sharing
   the tab's window and picked hour. On Now, what was MEASURED each hour:
   KNZY's report taken in the hour up to it — never carried into the next,
   unlike `measured`'s two-hour as-of, because a carried reading draws as a
   second measurement, and the newest report's slot added as soon as the
   report lands (2026-10-16: the :52 METAR's hour had no slot until the
   clock reached it, and the chart sat a report behind the card) — and the
   gauge's sample AT the hour on the open coast;
   plus, until 2026-11-30, the tide's next 24 h of harmonic prediction with
   the departure, dashed, the tab's one modelled line beside its one
   modelled number (it went with the one card: the LIVE tide now ends at
   now like the others, below). On
   Forecast, `forecast.json`'s `hourly` (the NWS local wind, and the card's
   tide) to the run's end, the measured hours in blue, and GFS-Wave's own
   buoy wind in grey (owner's request, same day) — hourly to +120 h and
   3-hourly after, so its line `bridge`s the model's own spacing, never a
   measured gap. Read from the archives, not rebuilt: today's chain cannot
   change a past hour. Each has a second view (owner's request, 2026-10-01):
   *Shore direction* (owner's name) — per hour of San Diego's day (the
   reader's until 2026-12-23), over every day counted, how often the wind at the open swell tab's break was
   offshore / cross / onshore / calm, by the card's own `sense()` against
   that break's normal over KNZY's hours, in greys only, the readout saying
   "over N days" because a bar is many days' one reading, not one hour's —
   and *Departure* — the gauge's measured-less-predicted each hour and the
   trailing 3-day mean the forecast adds (`windtide`'s `departure_m` /
   `departure_mean_m`, coast-scaled like the card's). **Those two are the
   LIVE tab's only** (owner's call, 2026-10-02): on Forecast a "how often"
   over a week's forecast threw away which day, and a measured departure has
   no future hours. Forecast's second views are *Shore direction* as a week
   grid (a row a day, a square an hour, the NWS verdict at the open break)
   and *Daily range* (each day's biggest swing between CONSECUTIVE predicted
   turns, from `tide_turns` — never the calendar day's highest high less
   lowest low, which dropped a lower low that had crossed midnight and drew
   a false neap). **A wind of 3 kt or less is "light", not offshore** (owner's
   report, 2026-10-02: the NWS grid's 2–5 kt northerly every night painted
   the week grid 100% offshore 11 PM–10 AM, where KNZY over the same hours
   was calm or variable 29% and ≤ 3 kt 44%). `LIGHT_KT`, Beaufort force 1,
   lives in the page's one `sense()`, so the card's line and both Shore
   direction charts change together. **The card still names a light wind's
   side** ("light offshore", "light cross-shore", "light onshore"; owner's
   request, 2026-10-07) while the charts count it as light or variable, and
   **0 kt is "calm"**: KNZY's `00000KT` is archived as 0° at 0 kt, and the
   card says Calm rather than "N 0°"; a METAR's `VRB` (a speed, no
   direction) reads "Variable at …", never "not collected" — both
   capitalised in the headline (owner's request, 2026-10-15). Neither has a
   side, so the break's line says why instead of repeating the headline:
   "**no wind**, so no side set" and "**no direction**, so no side set"
   (owner's wording, same day). The Tide view is shaded by night on both tabs
   (`forecast/daylight.py`: NOAA's solar equations at the center break from
   spots.json, within a minute of `astral`; `nights` in both payloads).

## One Charts card a tab

   **Every card's Charts fold moved into one Charts card** (owner's request
   and calls, 2026-11-30, from the claude.ai mock "Charts card options":
   version 1 put five selectors to the owner, version 3 is the design as
   picked; `chartsCard`, `CHARTS`). On "LIVE" and on Forecast, on every
   layout, **the card sits last on the tab and its fold stays** -- the
   "Charts" title line and caret, closed until opened, one state for both
   tabs kept across a refresh (`KEEP.chartOpen`), sliding as every fold
   does. On a phone it follows Tide on "LIVE" and Sun on Forecast; on a
   tablet the same, the grid's full width; on the stack and console it is
   last in the main column, replacing the swell-only charts card, and Wind
   and Tide (the console's rail) lose their charts to it. The Swell, Wind
   and Tide cards have no Charts line.
   **Option A, one menu a chart**: the page's `.pick` menu, every view on
   the tab grouped Swell / Wind / Tide (`chartViews`: `CHART_MODES`,
   `FC_MODES`, `WT_MODES`, in their order); under it the break row (North,
   Center, South, Buoys) only for a view drawn at a break (`at`), a choice
   that view does not offer greyed: Window has no Buoys; Ensemble is the
   buoy's alone and North vs. South the same at every break, so neither
   has a row; Shore direction is a break's (North, Center, South, no
   Buoys). Tab rows for the views stay off (2026-09-27's call).
   **+ and x**: "+ Add a chart" at the card's FOOT, left of the one
   1D / 7D / ... row (shown while any chart is drawn over time); x on each
   chart's menu row, none while one chart is left; no cap. A new chart is
   the first subject not on the card, else the first view not shown.
   **It opens with three charts: Swell, Wind, Tide**, each subject's first
   view. Every chart on a tab shares the tab's window and picked hour, as
   before; each keeps its full-screen button wider than a phone. Each tab
   keeps its own list (view, break and whether the break was picked on the
   card) across a refresh (`KEEP.charts`), replacing `KEEP.chart`,
   `KEEP.fcChart`, `KEEP.wtView` and the wind and tide folds' keys; a view
   a tab does not know is left off.
   **A chart's break opens on the Swell card's picked tab and ALWAYS follows
   it** (`chartsFollow`): every tap on a Swell tab -- the picked one too,
   which also opens or shuts the tray, and a break picked on the map --
   moves every chart on both tabs to that break; a view that cannot take
   it keeps the last break the tab was on (`LAST_BREAK`, kept across a
   refresh); a break picked on the Charts card holds until the next tap and
   never moves the Swell card's tab. The stack and console have no Swell
   tabs, so their charts open on the remembered tab's break (else North)
   and each picks its own; on the console this reverses 2026-11-22's "the
   pick ... does not move the charts' break" once Group 8's Swell card
   gives it a pick.
   **The "LIVE" Tide chart ends at now like the others** (owner's call,
   same day): stacked, its 24 h of prediction put its swiped hour's line
   out of step with the charts above it. Its dashed "Predicted, next 24 h"
   line, the 2D window and its two-day opening went; it shares the tab's
   24 h window. The card's predicted next turn stays, labelled as before.
   `windtide.json` still carries `prediction`; the page no longer reads it.
   **Since 2026-12-01 (owner's calls) the card is styled and windowed
   otherwise**, superseding the above where they differ. Its "Charts" title
   takes every card's title type (14 px bold ink capitals), no longer the
   fold rows' grey; Origin and Phase keep theirs. The break row is drawn as
   the chart's menu is: one grey (`--line-strong`) outline round all the
   tabs on the card colour, their words in ink, the picked tab outlined in
   ink with no raised chip; a place the view cannot take stays greyed. **It
   opens with one chart**, the first Swell view (`KEEP.chartList`, a new
   key, so a three-chart list kept from before opens as one, once). The
   rule between two charts has 17.5 px, the cards' standard space, on
   either side, measured box to box. **Each chart has its own window** and
   its own 1D / 7D / ... row at its bottom right (`win` on the slot;
   `chartView` and the rest take the chart's key): the 1D a new chart opens
   on, a pinch, pan, wheel or key, and the archive it asks for are that
   chart's; the picked hour stays the tab's, so every readout names the
   same hour. A window is kept across a refresh as its span, following the
   newest hour; a pan is not kept. "+ Add a chart" is on its own line,
   17.5 px under the last chart; the card's foot has no window row. The
   title's ink sits 17.5 px over the first menu's border, as the Swell
   card's title over its headline's ink (owner's call, same day: matched
   box to box, 10 px, it read narrower, because a headline's glyphs sit
   lower in their box than a menu's border; measured in pixels, Tide's and
   Wind's read 19 and 20 by their glyphs). **+, x and a picked view never
   open a menu** (owner's reports, same day): focusing a chart's `<select>`
   opened its picker on iOS and zoomed the page to its 14 px text. After +
   the focus stays on +; after x it goes to the next chart's x, else to +;
   neither scrolls the page to it; after a view is picked the rebuilt menu
   takes the focus back only with a fine pointer (`pointer: coarse` not
   matched), for the keyboard.

## The charts' whole archive (2026-12-23)

Owner: "I want to be able to do research based on all of the data", then "a
longer historical forecast vs measured experience". Worked out in a mock
(`mocks/charts_lab/`), picked feature by feature, ported whole.

- **"All" is everything held.** "LIVE": swell from 2026-08-04
  (`series_all.json`), wind from January 2021 (KNZY's METARs,
  `data/wind/history/`, the live file carrying on where it ends) and tide from
  2026-09-17 (`windtide_all.json`). Forecast: the forecast log's first day,
  2026-09-26 (`forecast_all.json`, `trains_all.json`; the local wind from Sep
  30, the first the log holds), and GEFS-Wave's from January 2023
  (`ensemble_all.json`). Builders: `forecast/windtide.py`,
  `forecast/forecasthistory.py`.
- **Fetched when a chart asks**, never on opening the page. An open Charts
  card asks, because the strip draws the whole archive. **Published with a
  forecast build only** (`publish.HISTORY`), about 8 a day: with every observed
  publish, 148 a day, the wind and tide file alone would add some 13 MB a day
  to `nado-waves-forecast`. The page takes its newest hours from the small
  files, and fetches the archives again once a newer build is out
  (`ARCHIVE_REFRESHERS`): a page left open past the small files' reach drew
  the hours between as missing, though they were not.
- **Past forecast hours are what the page said then**, read from
  `data/forecast_log/`, never `46232_recomputed`. An hour no forecast covered
  is a gap, never filled from the newest run, and the ensemble's past hours
  never read the run's own first hours back. No forecast-minus-observed
  figure, and the standouts are the biggest days, never the biggest misses.
- **How far ahead** (`LEADS`: Latest, 1, 3, 5 days) on Forecast + Observed,
  North vs. South and Ensemble: the newest forecast out at least that long
  before each hour, so the line stops that far past now.
- **Observed hours have two sources that meet**: `measured.json`'s 48 h and
  the archive. Where the small file holds nothing for an hour the archive has,
  the archive's is drawn (`fcLongSteps`); the join lost up to a few hours.
- **Long views** (`longBins`, `longUnit`): past `LONG_H_PER_PX` (3.2 hours a
  pixel) each San Diego day, week or month is a band from its lowest hour to
  its highest and a line at its median. A period with nothing is a gap; one
  short of hours says how many. Gusts keep the strongest; directions are
  shaded cells. Dots in a crowd are one path (`dotMarks`).
- **Standouts** (`standouts`): the five biggest peaks in the dates on screen,
  one row a storm: no higher hour within a seventh of the window, 6 to 72 h.
- **`Ranges`** is a shared piece that knows only a dataset's coverage (per San
  Diego month, the days held at each hour): last 7 or 31 days, a month or a
  season in one year or every year, All. Only Shore direction has it.
- **The overview strip**: the whole archive under each chart, the dates shown
  boxed, exactly (owner: a box held wider than its dates was confusing). The
  strip moves the box; a knob to each edge, under the strip and spread apart
  when the edges are close, changes the range.
- **How a drag stays smooth.** The box follows the finger every frame and the
  chart is drawn as often as the device can (`paced`); the scale only grows
  until the finger lifts. A scrub moves the hour's line and the readout and
  never rebuilds them (`morph`): one element added inside a chart restyles the
  whole page through its `:has()` rules, 18.6 ms on a 4x slowed phone against
  0.8. For the same reason the page's `MutationObserver` refits skip changes
  inside `.chart-body` (`pastCharts`), 29 ms of every redraw there. A sideways
  scrub is kept from iOS's page scroll (`ownTouch`).
- **Measured in Chromium** at 390 px with simulated touch: all twelve charts
  with a strip, at six ranges from the narrowest to All, five gestures each
  (the strip, either knob, a scrub, a pinch), 348 runs. At full speed every
  one ran 60 frames a second, longest pause 17 ms, and the box and its knobs
  were never more than 13 px from the finger, the travel of a frame or two. At
  a 4x slowed CPU a scrub kept 56 or better and a strip drag averaged 55 to 57
  and never fell under 40 (a pinch 49), longest pause 117 ms, never more than
  28 px behind. None moved the tabs, scrolled the page or was left holding.
  Never tried on an iPhone.

## Chart descriptions, refresh, the delivery repository, vocabulary

   **No chart carries a description under it** (owner's call, same day):
   what each draws lives on `docs.html` and in the plot's spoken label. The
   one line kept is the Ensemble's measured coverage, because the band is
   drawn only beside it. Opens on Now;
   a refresh keeps the tabs the reader chose (sessionStorage, so a new visit
   still opens on Now); a stale or missing observation
   says so and points at Forecast rather than falling back silently. The
   delivery repository is separate because `data/live/` is gitignored here, so
   there is nothing at `data/live/forecast.json` for a published page to fetch —
   not, as this said until 2026-09-25, because this repository is private. It
   has been public since the Actions-limit switch, and the split survived that
   change for its other reasons. The forecast workflow builds a flat bundle (`index.html` +
   3-hourly `forecast.json` + `.nojekyll` + README) and pushes it to the
   **public** `nado-waves-forecast`, the same pattern `nado-waves-log` uses for
   the observer form. **This repository stays the system of record; nothing is
   edited on the far side.** Kept separate from the log repository on purpose:
   the log never shows a forecast, and a sibling path on the same Pages site is
   one URL edit away. Note that is a separation of paths, not of origins —
   `*.github.io` project sites share one origin, so it is not a browser
   boundary.
   Publishes the swell-side
   window only (BRIEFING §12), no ratio and no confidence badge — a ratio
   against the smallest of three is circular when all three are on screen.
   States all four levels
   (geometry / model / calibration / observation) on screen — on
   `docs.html`, one tap from the live page — not just in the README. **Coronado's three breaks only, by decision (2026-09-18).** Breakers
   and Gator are out of the forecast and the app. They are not equivalent to
   Coronado north and south — measured, they differ on 17.6% and 13.5% of
   archive swell hours — but they are the two spots still standing on estimated
   coordinates, so nothing trustworthy was dropped.
   `tests/test_app_surface.py` enforces the vocabulary: the page may not use
   the words an accuracy claim would need.

## Every fold slides

   **Every other fold slides the same way** (owner's settings, 2026-11-01,
   from a mock built on the real page's rendered DOM; `slideFolds`,
   `FOLD_SLIDE`): the calculation, the Charts card (until 2026-11-30 the
   swell's and the Wind and Tide cards' Charts), Origin, the tide's Phase, each buoy's headline and an alert's
   history (the Briefing's and the Forecast tab's) — 240 ms, the same
   easing, NO RISE, and none of the Briefing's fade at its foot or reach
   below (owner's call). One helper, each fold's open state and storage
   untouched: it grows from its bottom edge, its top padding kept, and shut
   a negative bottom margin takes back its gap in the parent, so the last
   frame is the closed page; every length on one easing, so what lies below
   moves one way only. Checked in Chromium by freezing each slide at 21
   points both ways and tracking the next element's top: monotonic, and
   ending exactly on the closed and open page for all nine folds and the
   Briefing at 390 and 800 px (the Briefing's Swell card 126.5 → 482.5 px).
   With no rise nothing passes a fold's line, so it has no ink clip; if a
   rise comes back, so must one — measured at rest at 390 px, the first ink
   sits 8.5 px into the calculation, 5.5 into Origin, 4 into the Phase, 7.5
   into a buoy's fold, 3.5 into an alert's history (NWS's headline until 2026-12-30) and 0 into the Charts, and
   a clip edge between device pixels antialiases a row nearer (snap it to
   the device grid). What a fold draws on opening (`refitCharts` on a
   tablet, `roseShown`) is drawn before it is measured; a tap mid-slide
   turns it back from where it is; a redraw mid-slide rebuilds the fold in
   its open state. On every layout, the stack and console too (owner's call,
   2026-11-01), where one caret opens all three calculations and
   `alignCols` holds their rows level: min-height moves with the height (its
   min-height would hold a closing fold open), the rows are lined up before
   the folds are measured and again as they land, and `alignCols` never
   reads a height mid-slide — the three columns level in every frozen frame
   at 1000 and 1300 px, after turns mid-slide and a redraw. Every fold ends
   exactly on the closed and open page there too. Never under reduced
   motion; a fold in a hidden tab flips at once. The Briefing still does not
   slide wide: it has no caret there. No WebKit in a session: unchecked on the
   owner's iPhone, and it uses only height, padding, margin and opacity
   through the Web Animations API, which the Briefing's slide already runs
   there.

## The foot of the page, wide layouts, the week strip, the log-first gate

   **The foot of the page** (owner's design, 2026-10-28): ONE line,
   "Docs | Observer | Units [Imperial] | ◐" (Observer HIDDEN since 2026-11-11,
   its bar with it, "just for now", owner's call; the gate still reads the
   stored choice), spread over the Briefing line's
   width (at most a phone's 560 px on a tablet or a stack layout, owner's
   call 2026-10-30; the console's sits in its rail), Docs under its words and the glyph's ink under its
   caret's, with no rule above (owner's calls, 2026-10-29) — Docs in ink at the line's
   weight, Observer the gate's checkbox drawn as a switch, Units a bordered
   chip that shows its setting and cycles Imperial → Metric → Both on a tap
   (its word centred cap-to-baseline in the chip, measured at 4x; always as
   wide as "Imperial", so a tap never moves the line), and the theme a
   half-lit disc at the right end: a tap gives the other theme, and landing
   on the phone's own forgets the choice. Below 370 px the bars drop and the
   gaps close, keeping one line at 320. The theme is applied before the
   first paint by a script at the top of the page (docs.html too, which
   follows the same saved choice) and sets `color-scheme` with it.
   **Wider than a phone** (owner's decision, 2026-10-29: option B,
   "Console", of three put to the owner, with the owner's picks on each
   fold): the script sets the root's `data-layout` from `LAYOUTS` and every
   wide rule is keyed to it, never to a width of its own. **The phone page
   (< 700 px) is untouched**, and that was checked, not assumed: a layout
   dump of every element at 320–698 px on both tabs, folds open and closed,
   equal to master's, and pixels equal at 320–414. *tablet* (700–949) keeps
   the tabs, Wind and Tide side by side. *stack* (950–1279) and *console*
   (1280 up) are other markup (`swellWide`), redrawn on crossing a width:
   the three breaks as columns NORTH TO SOUTH, never ranked (a column's
   place is its break's), each column's headline, calculation rows (by
   step name), trains and measured line held level by `alignCols`, one
   caret opening all three calculations, the swell headline above them and
   the Offshore box under them, each one column wide (since 2026-11-28; "The
   swell headline and Offshore box on a wide screen"); the buoys a card of their own,
   three across; Origin on each column's trains as on a phone's tab (since
   2026-11-28; until then ONE block for the beach, `beachOrigin`, each entry
   once under the breaks that showed it; origin.md, "Origin on the
   trains"); the Charts card last in the main column (since 2026-11-30;
   until then a swell-only charts card with the break picked above the
   plot), and
   every chart drawn at its own width (`chartDims`: 320 units on a phone,
   its CSS pixels wider, so the text stays the phone's size) with a
   full-screen button (`setChartMax`, Escape closes); the Wind card every
   break's rose and verdict, each naming its break (tide_wind_sun.md, "The
   Wind card's rose"), and the Sun card every break's
   sunset (the Sun card retired 2026-11-30: tide_wind_sun.md). Console adds a rail: the tabs, the Briefing ALWAYS OPEN with no
   caret, then Wind, Tide and Sun, the main column one grid item spanning
   every row (`grid-template-rows: repeat(14, auto) 1fr`) so the rail
   stacks on its own. On a wide screen the Briefing's dot marks an update
   the reader has not been AT THE PAGE for (owner's call): it goes at their
   next touch, click, key or scroll (`briefTouched`), not when drawn.
   docs.html: its tables and worked math wider than the reading column
   grow to fit, centred, up to 64rem, from 1100 px; the owner's contents
   pill (same day) is the page's navigation, so no second one was added.
   **The week strip** (owner's request, 2026-10-30, version C of three
   mocked; `weekCard`): on the Forecast tab only, above the Swell card (a
   card of its own on a phone or tablet, the main column's first wider), a
   cell a day and a break, the range of breaking heights over the day's
   DAYLIGHT steps -- sunrise to sunset at the center break from
   forecast.json's `sun` (6 AM–6 PM only for a day without it; the mock
   said 6–6, and the 5 PM step is after dark in winter) -- floored and
   ceiled to whole feet as the Briefing's headline range was (`feetRange`,
   from the heights as the cards show them; the top to the nearest foot
   with a "+" since 2026-12-19, the words at one size the strip's widest
   cell sets, `fitWeek`: briefing.md), the cards' own
   heights (`cardsForForecast`), past hours as shown then. A day picks its
   biggest break's biggest daylight hour, a cell its own break's
   (`weekBest`, the earlier on a tie), through the picker's `choose`, and
   the strip follows the picker. On a phone a carousel under ONE fixed
   outline round the three cells, snapping a day at a time
   (`scroll-snap-stop: always`), the days off it smaller and fainter, the
   day that settles there picked -- never under a finger (`WEEK_TOUCH`); a
   tap on a day beside it slides it in, then picks. Wider, every day in a
   row, the outline on the picked one. **Every day the hour picker offers
   has a column, with the range the page showed** (owner's call,
   2026-11-01, after Thursday vanished: the 48 h started at its 8 PM, after
   its daylight): forecast.json's `day_before` is the earliest day's hours
   from its midnight to the window, by `past_hours`' own rule, each break's
   headline only, counted in that day's range and never offered; a day
   with no daylight hour left to offer picks its first offered hour. The phone's Forecast tab was checked
   to change by that card alone: every other element as master's, moved
   down by its height. **Back to the opening hour** (owner's request and
   choice, 2026-10-31: C2 of six mocked versions of a clock turning back,
   drawn at a 1.4 stroke; `weekBack`): a chip in the Week label's row over
   the opening hour's day (`firstUpcoming`), there whenever the cards are
   on any other hour however the reader got there, on every layout; on a
   phone it rides with that day IN THE STRIP'S OWN SCROLL AREA (a row above
   the days, lifted into the label's line by `--wk-lift`), sticky at the
   strip's edges, so the browser moves it with the days in the same frame
   (owner's report, 2026-11-01: placed by script after each scroll it
   trailed them; measured since, 0 px apart on every frame), that row as
   wide as the days by arithmetic (`--wk-n`), never max-content, which
   Safari can size from the days' text alone and so end the row, and the
   button with it, by the third day (owner's report, same day); wider, in
   its day's column. A tap restores the UNPICKED state (`CHOSEN = null`, so
   it moves on as hours pass) and slides the day back under the outline;
   nothing is picked during that slide (`WEEK_SLIDING`: restoring the
   strip's old position fires a scroll end mid-slide). The chip is the map
   buttons' size (owner's request, 2026-11-21; it was 28 × 22): 28 px
   square, its glyph 16 px at a 1.4 stroke as the Layers button's, still
   centred on the label's line, `--wk-lift` raised 28 → 30 px so the
   carousel's scroll area holds its top; the days do not move.
   **Heat** (owner's request, 2026-11-21; the ramp is the owner's own, made
   in the mock's editor, and of the mock's choices the owner took *smooth by
   peak* and *no key*; `weekHeat`): each height box is coloured by its
   break's daylight PEAK as the cards show it, to the tenth of a foot, on a
   FIXED scale, so a height is the same colour every week (a week-relative
   scale was mocked and not taken: it paints a flat week's biggest day the
   hottest colour). Seven stops (`--wk-heat0`–`6` at `WEEK_HEAT_FT`, 1.0 to
   8.0 ft: mint, green, yellow, amber, salmon, magenta, blue), mixed in
   OKLab between the two either side; the first stop's colour below 1 ft,
   the last's above 8. The same colours on both themes, with dark text on
   every one (`--wk-heat-ink`, the light theme's ink and the dark theme's
   paper; 5.0:1 at the least, mixes included, pinned by test). A past
   day's boxes are mixed 35% toward the paper, its words faint as before.
   Size only, never a rating: wind, period and tide stay out of it. What
   was measured and put to the owner before the choice (2026-11-21): the
   ramp runs by hue, not by lightness (1, 3 and 4 ft are about equally
   light), so the order is learnt, and red-green colour-blind readers will
   find the 1–5 ft stops hard to tell apart; the 8 ft stop (hue 261° in
   OKLCH) sits near the measured blue (250–256°), seldom reached (the
   October–November daylight peaks topped out at 5.8 ft); its first stops
   share the status dot's green hue. A key under the strip was mocked and
   left off, so docs.html's week strip section says what the colours mean
   (owner's call, same day).
   **The log-first gate** (owner's call, 2026-10-16): "Wave observer", the
   Observer switch, kept in localStorage (with the Briefing's last opened
   update and the Units and theme settings, its only uses, pinned). On such a device the page opens on "Logging the beach today?"
   and nothing else until today's log is done or declined; it returns at
   Coronado's midnight, and ticking it after looking starts it tomorrow.
   That question is the ONE place the page links to the log; docs.html
   still never does.

## The console on one screen (in progress)

   **The console is to fit one screen** (owner's request, 2026-11-21: no
   vertical or horizontal scrolling from 1280 px, a dashboard), reached one
   change at a time and judged as it takes shape, the console free to differ
   from the stack and the phone as far as a change needs (owner's call,
   2026-11-22). Measured before any change (master at 09358fa, the bundle of
   2026-11-21 08:07Z, 1366 px wide, folds closed): LIVE 1235 px tall, the
   rail 1187 of it (the Briefing alone 604) against the main column's 770;
   Forecast 1148, the rail about 1100 against 951. Nothing scrolls sideways
   at 1280, 1366 or 1920 px, folds closed or all open, with the scrollbars
   real. Wind and Tide moved under the Swell card, alone, made Forecast
   taller (1357): the main column took what the rail gave up, and the three
   maps' row (297 px) is the only height in it that can give.
   **The Swell card on the console** (owner's calls, 2026-11-22, from a mock
   on claude.ai of three put to the owner): the same title line; under it
   the breaks stacked on the left, each its headline and trains, and ONE
   map on the right, from under the title to the card's foot, its caption's
   tray under it. A tap on a break picks it and the map follows, as a break
   tab does on the phone; the picked break has the week strip's outline
   (1.5 px ink; a tab's raised row and a blue bar were mocked and not
   taken). The breaks are RANKED by height, top to bottom, as the phone's
   tabs are left to right (`rankByEnergy`: the headline's own number, ties
   north to south) -- for the console a reversal of 2026-10-29's "north to
   south, never ranked", which the stack keeps. The card opens on the break
   the phone opens on, the top one. Each break's caret opens its own
   calculation, and a tap on the picked break's headline does too (on the
   stack one caret opens all three, levelled). The pick is the card's own:
   it does not move the charts' break, or the Wind and Sun cards' lines.
   **The buoys are a tab of the Swell card on the console** (same day),
   laid out as the breaks are: the buoys stacked, the picked one's map-rose
   on the right; the Buoys card goes. Of four switches mocked (a segmented
   control over the list, one in the title line, text tabs in the title
   line, a row in the list) the owner took **text tabs in the title line**,
   "Breaks" and "Buoys" in the title's lettering beside "Swell", the picked
   one in ink and underlined (2026-11-28). The same day: **the buoys keep
   the phone's order** (46232 first, every break being read from it; ranked
   by height, Tanner Bank and a dark 46086 would lead); **Forecast's Buoys
   view has the model's rose on the right**, the GFS-Wave rose at 46232
   the phone has drawn since 2026-11-23 (buoys.md); and **a buoy's caret
   opens its readings and facts** (the station block), "for now", its
   trains always out and its rose on the right.
   **Master's Swell card of 2026-11-28, on the console** (mock version 3,
   28 Nov, the bundle of 18:48Z; the owner's calls the same day):
   the swell headline (`swellBrief`, Forecast's `fcSwellBrief`) heads the
   left column under the title, on Breaks and Buoys alike, as it heads the
   phone's card over every tab; the Offshore box (LIVE)
   is the left column's foot; the map or rose still runs from under the
   title to the card's foot. Origin's marks and lines ride the train rows,
   which are the phone's own markup. No tabs box, tray or caret strip. On
   Buoys the title's pills move to each buoy's line, as 46232's do on a
   phone while its tray is open. The rose grows to the right side (the
   mock's drawn with `.rose-svg` at 380 px, its seabed to scale).
   Measured at 1366 px, folds shut: the main column 612 px on LIVE (891 on
   master the same hour, the Buoys card 109 of it) and 693 on Forecast
   (961). The rail is now the long pole: LIVE 1086 (the Briefing 504, its
   swell block gone to the card), Forecast 1159. Nothing scrolls sideways
   at 1280, 1366 or 1920.

## Imperial leads, metric in parentheses

- **Imperial leads, metric in parentheses, everywhere a number is shown
  in "Both".** "2.3 ft (0.71 m)", "9 mph (8 kt)". Since 2026-10-28 (owner's
  call) the reader's Units setting at the foot of the page can show
  Imperial or Metric alone instead, and since 2026-11-11 Imperial alone is
  the DEFAULT, a tap moving Imperial → Metric → Both (owner's call): every number goes through the page's
  one `dual` / `dualText` (beside the constants), a metric value alone is
  the "both" form's bracket and never a second rounding, wind's metric stays
  knots (owner's call, same day), and the chart axes and the rose's rings
  step in metric units on Metric. docs.html keeps both throughout: its
  worked numbers are checked against each other. Python's report strings
  (`forecast/units.py`) are not the page and keep both. **Nothing upstream of a display converts**:
  the JSON, the transform and the collectors stay in metres and knots, because
  that is what NDBC and WAVEWATCH III publish and putting a unit change between
  the source and every cross-check is how a 3.28 ends up somewhere it should
  not be. `forecast/units.py` and the three constants at the top of
  `app/forecast.html` (feet, mph, and since 2026-10-02 miles, for Origin) are
  the only places the conversion happens; a test pins that each factor
  appears exactly once.

## The line under a past forecast hour

- **The line under a past forecast hour says when it was observed, never
  "what happened".** Blue, in a 1 px outline at the card's radius, and
  labelled "Observed at 8:00 AM" (the tide's "Measured at 8:00 AM") — owner's
  wording and style, 2026-09-27. Every measured element on the Forecast tab is
  `--measured`: the selected tab's blue, `var(--surf)`, on both themes
  (owner's call, 2026-10-09, after red from 2026-10-02 and sea green before;
  5.4:1 light, 7.0:1 dark), so the Ensemble's mean and band went grey. Under
  a past hour KNZY's observed wind sits under the Local forecast, not under
  GFS-Wave's wind at the buoy (same day): both are the wind on the sand. Where it comes from is said on `docs.html`:
  46232's spectrum at that hour, through identical windows, seabed and surf
  zone, so its difference from the forecast is the MODEL's error at the buoy,
  carried in, with any physics error cancelled out. It checks nothing at the
  beach. No difference or percentage goes on screen: that would be a claim
  about the forecast without a verification series named beside it. A
  missing spectrum is a gap, never the hour beside it, and the newest hour
  reads "not in yet" until a later spectrum has passed it
  (`tests/test_app_surface.py` keeps "actual" off the page).

## Refresh and redraw

   **A refresh the reader makes opens at the top; the page's own redraws
   are invisible where the reader is** (owner's call, 2026-11-15).
   `history.scrollRestoration = "manual"`: the cards arrive after the
   browser's restoration gives up, which had put the reader somewhere
   between, differently in each browser. And `show()` is `holdPlace` round
   `drawPage`: the element in view that a redraw can find again (an id, or a
   card's data-card) keeps its place on screen, right after the redraw and
   on the next two frames as charts settle, unless the reader scrolls
   meanwhile. iPhone has no scroll anchoring; measured with it off and on,
   120 px added above the reader moved nothing, with no double correction.

   **Each refresh redraws its own chain** (handoff item 41, step 1):
   `show(only)` / `drawPage(only)` draw one chain or, with none named, both,
   the one out of view first and the one in view last, in one task, so the
   tab in view has the last word on what they share (the map is adopted by
   the page in view). `now.json`, the series, the Briefing, the buoys and
   origins and LIVE's minute timer draw LIVE's; `forecast.json`,
   `measured.json`, the alerts, the hour picker and Forecast's minute timer
   draw Forecast's; the wind and tide, which both use, draw both.
   `holdPlace` runs only when the chain in view is drawn; an anchor with a
   page's id is found again on the page in view. The flash compares the
   cards of the page in view only.

   **One refresh lands as one update, and its flash runs to the end**
   (owner's call, 2026-12-17, after "the blue flash appears glitchy
   depending on the window's state"). Every collection publishes all of
   LIVE's payloads at once; the page fetched each on its own timer and drew
   each as it landed: six redraws of LIVE within a second, two that flashed
   (`now.json`, `buoys.json`) and four that did not, each rebuilding the
   cards with `innerHTML` and so throwing away a card mid-flash. Whichever
   landed last decided whether the reader saw the flash, a blink of a few
   frames at full blue, or nothing. Measured in Chromium on the published
   page, twelve refreshes after a publish (payload delays 40-640 ms, 390 and
   1400 px): 2 of 34 card flashes reached the end of their fade, the median
   on screen 83 ms of 1800; with `now.json` alone, both of its flashes ran
   the full 1800 ms. Behind another tab (0-1 frames a second) a flash waits
   for the first painted frame: back within a second it played late and
   whole, back after five it had run out unseen, and the minute's redraw
   replaced it either way.
   - **One timer, fetched together, drawn once** (`refreshTick`,
     `refreshTogether`): the eight payloads every `NOW_REFRESH_MS`, the
     forecast and the archive on every `FORECAST_EVERY`-th tick. A
     refresher fetches and answers with an ask (what adopting it would
     change) and draws nothing; the tick draws when every fetch has
     answered or at `TICK_WAIT_MS` (3 s), past which a straggler lands on
     its own. The countdown's page leg stays `NOW_REFRESH_MS`: a fetch's
     own time was never in it, and the wait binds only on a straggler.
   - **Quiet first, then the flash** (`landUpdate`): the payloads that
     never flash (series, wind and tide, origins, Briefing, alerts, the
     archive) are adopted and drawn, the cards read, the flashing ones
     (`now`, `buoys`, `measured`, the forecast) adopted and drawn, and what
     changed between the two readings flashes: two draws in one task, one
     paint. The first fill at load flashes nothing.
   - **Drawn where it can be seen arrive**: while the page is hidden, or
     the pages or a chart are under a finger (`landable`), the update
     waits, the newest of each payload and nothing adopted, and lands on
     `visibilitychange` or within 250 ms of the finger lifting. What
     changed while the reader was away flashes when they are back. Under a
     finger it used to be drawn on landing with no flash at all.
   - **A redraw carries a running flash** (`writeCards`): a tap, a width
     change or the minute's redraw can still rebuild the cards inside a
     flash, so the card that replaces a flashing one takes it up where it
     was, through `--fresh-delay` (a negative `animation-delay`). Its
     progress is carried, not `currentTime`: a carried flash's negative
     delay has already moved that on, and carrying it set each carried
     flash back (~2.1 s on screen in the prototype).
   - **A flash ends where it ends** (`wireFlash`; owner's report,
     2026-12-18: "the headline breaking height number on each break tab
     continues to flash blue for some time after an update, when toggling
     between tabs"). The card kept `.fresh` after its fade until the next
     redraw, up to a minute, and a CSS animation inside a hidden element
     starts only when it is shown: with the Swell tray open, each break's
     pane shown by a tab switch began the number's flash anew. Measured in
     Chromium: switches 3, 20 and 45 s after an update each began a new
     one; a switch 600 ms in began the number's at 33 ms with the card at
     717. Now the class goes when the card's fade ends or is cut short
     (`animationend` / `animationcancel`, unless a restart replaced it),
     and anything in the card un-hidden during the fade (a pane, the tray,
     a fold) gets `--fresh-delay` where the card has got to: none after
     the fade, and 667 ms against the card's 717 during it (the number
     starts on the next frame). With the tray shut the phone shows the
     tabs' own figures (`.tab-h`), which never flashed; switching LIVE and
     Forecast redraws, and replayed nothing before or after.
   - Measured the same way after: 36 of 36 card flashes ran to the end,
     1916-2150 ms on screen (1800 plus frames held by the draw); two
     draws a refresh, not eight. Hidden through a refresh and a minute's
     redraw, the update waited unadopted and flashed whole on return; under
     a finger, it landed with the flash when the finger lifted; a straggler
     at 4.5 s and a redraw 600 ms into the flash each carried it to the end
     (1966 ms). Not measured on WebKit: the iPhone, which suspends a hidden
     page outright, is still to be seen by the owner.

## The page's carets

   **Every fold's caret points DOWN while closed and UP while open**
   (owner's call, 2026-11-28; it was the other way round, up closed and
   turned down open): the calculation's, the Briefing's, Origin's, both
   kinds of Charts', each buoy's headline's, the tide's Phase's, and, until
   2026-12-24, the Swell card's tray's (a tab with two lines now, below).
   One rule, `.calc-toggle`: the
   caret is still drawn up (`M3.5 10 8 5.5 12.5 10`) and turned -180° while
   `aria-expanded` is not true, about the middle of its ink (4.5-11 of its
   16 px, `transform-origin: 8px 7.75px`), so a caret's ink sits on the
   same rows open or shut: a closed caret's exactly where a closed caret's
   sat before (Origin's measured identical at 2x), an open one 0.5 px
   higher than the old open one. It still turns clockwise as it opens.
   A select's arrow (the forecast hour's, a chart's picker) points down
   always: it marks a menu, not a fold. docs.html names "the caret" and
   never its direction, so it is unchanged. `tests/test_app_surface.py`
   pins the rule, and that every caret drawn is a fold's button.

## The Swell card's tabs box and tray (LIVE, phone)

   **Since 2026-12-24 the tray opens and shuts from a TAB hanging from the
   box's foot, not a caret in a strip** (owner's request, "the same
   flickable/tappable tab tray we just built to close the briefing", tried in
   the mock and called good the same day; briefing.md, "The tray"). It
   replaces the caret strip of 2026-11-28, described below, on both pages:
   they share the card.

   - **The shape** is the Briefing's upside down, 84 x 20 px with two even
     lines, 150 x 35 px to the finger, down into the gap under the box and
     never up over the tabs. The lines sit 6 px in from its outer edge on
     both (they were 2 px too low in the first mock). The box keeps 21.5 px
     under it where it kept 6.5, the tab hanging in the difference, and the
     card is about 14 px shorter without the strip.
   - **Dragged or flicked down it opens, up it shuts, a tap does either**
     (`wireTrayPull`), on the Briefing's spring, its measure of a flick and
     its tap; the picked tab tapped again still does too. All of them are
     ONE slide (`holdTray`, `runTray`, `landTray`): only the tray's bottom
     margin moves, so nothing in it is laid out again. A tap mid-slide turns
     it round. A tap is taken on the lift, not on a click, which a browser
     may drop just after a flick.
   - **Shut with the tabs out of sight, the box still ends in view** (the
     caret's rule, 2026-11-28): tapped, the tab stays under the finger;
     dragged or flicked, it stops under the page's bar; the page above comes
     down the rest.
   - **Shutting scrolls the page once, as it lands** (owner's report,
     2026-12-24: closing it "causes a lot of page jumping whether swiping or
     tapping"). It had scrolled the page on every frame to answer its own
     layout. A scroll lands on whole pixels and the tray does not, so the tab
     and every card under it went up and down by up to a pixel, up to 11 times
     a close, and a tap near the page's top held the tab still, then threw it
     up 78 px in one frame when the page ran out of scroll. Now the whole way
     is worked out as it starts (`holdTray`: `run` the tab's, `drop` the
     page's, never more than the page has scrolled nor less than a shorter
     page gives up at its foot), the page is held down by `top` in the same
     layout as the tray's margin (`placeTray`, in quarter pixels, which the
     layout holds exactly), and landing, that becomes its scroll in one task
     (`landTray`), as the pager does it (`pagerSwap`; `top`, not a transform,
     for the pager's reason). Meanwhile the pager keeps its height
     (`trayShort`) and the title, the bar and the date line stand where the
     landing will have them (`pageY`), so they come down with the page: script
     has them for the slide, as in a sideways swipe ("The scroll itself moves
     the title, the bar and the date line"), because the page moves and its
     scroll does not.
     Under a finger the page above comes down as the tab rises, where it used
     to wait for the finger to let go; with less than 120 px to rise the tab
     goes slower than the finger. The pages moved sideways, or a redraw, land
     it first: a tap on the other tab mid-slide left that tab's tray open.
     Measured in Chromium over 36 closes on each version (both pages, Center
     and Buoys, the tab at 660, 420 and 200 px, tapped and flicked): up to 20
     scrolls a close before, one after; the most anything goes back on itself
     0.1 px; the tab 0.2 px from the finger at most where it has the room;
     60 frames a second, and at a quarter of the speed no slower than before.
     Playwright's WebKit lands on the same places with the one scroll. NOT
     tried on an iPhone, where the jumping was reported.
   - **The picked tab's shadow falls on the hanging tab** (owner's report,
     same day: with a middle tab picked, "you can see the tray tab's
     background sitting on top of their shadow"). Its fill runs 2 px up into
     the box (below) and covered the shadow there. The tabs now stand over
     it and the tray over both (`z-index` 1, 2, 3), so the fill still meets
     the box and nothing shows of it; the tabs are cut to the box's inside
     and the hanging tab's outline, and the shadow fades out over it. What
     clips the tray is a room of its own (`.tray-room`), no longer the box.
     The same change took a 2 px notch out of the map's foot mid-slide.
   - **The height hands over at the tabs' edge** (owner's report on the
     mock): the travelling number is clipped at the tray's top both ways, so
     it comes out from under the tabs as it goes back under them. On the
     fold's 240 ms ease it had all but left the tabs by the first frame that
     showed it; at a finger's pace it sat over them at up to 60%. Compared
     pixel by pixel with and without it at 56 places, opening and shutting,
     both pages, a break and Buoys: nothing over the tabs.
   - **The maps no longer stall it.** A map in a shut tray keeps its size and
     its picture (`fitMap`, `trackResize: false`), where opening rebuilt it
     (35-100 ms) and read its canvas for the waiting page's picture (100-200
     ms, now after the slide). Its plate is sized before the tray is
     measured: the first opening after a load used to jump from 122 to 457
     px mid-slide.
   - **Neither tab leaves a hairline at its base** (owner's report on the
     Briefing's): each tab's fill runs 2 px past the line it opens, and on an
     open Buoys tray the tab takes the card's colour, as that tray's foot has.
   - Measured with simulated touch at 393 x 720: 60 frames a second under the
     finger and after it, the tab within 25 px of the finger; at a quarter of
     the speed 25 to 45, about what the old tap did. Not measured on WebKit.

   **Since 2026-11-27 the LIVE Swell card on a phone is headline, tabs box,
   tray** (owner's design and calls, same day; branch
   claude/swell-card-redesign-acrmw7, mocked on the branch's own page with
   that day's published data before merging):

   - **The Briefing's swell block is the card's headline** (`swellBrief`),
     under its title row: the range, the 24 h sparkline, a line a train,
     the 46047 offshore lines and the dark-buoy line, the same rows
     `briefSwellRow` draws, from briefing.json, never a second rendering
     (BRIEFING §44; the block is rebuilt every collection, so it matches the
     tabs under it). The Briefing fold on a phone goes from the alerts to the
     tides; its line, changes and record are unchanged. A wide screen showed
     the block in the Briefing until 2026-11-28 (below, "The swell headline
     and Offshore box on a wide screen").
   - **Each tab carries its own height under its name** (`tabHeight`): a
     break's breaking height, `hsWindow`, to the tenth of a foot as its
     headline; the Buoys tab 46232's combined height, the anchor every
     break's numbers come from. In "Both" the metric is a grey line of its
     own under the feet (four tabs share a 330 px box). Greyed with the
     headline by `c.aged` / the buoy's age; a dash with no spectrum.
   - **The tabs box folds out a tray** (`.tabbox`, `#swell-tray`,
     `TRAY_OPEN`): the box's hairline and paper round the tabs and a caret
     under them, the tray on the card's colour beneath, its full width
     (since 2026-11-28 the tray opens ABOVE the caret, the box's foot;
     below).
     Closed on every load and kept across a redraw. The caret, or the
     picked tab tapped again, opens and shuts it with the folds' slide
     (`slideFolds`); picking another tab leaves it as it was.
   - **The tray holds what the picked tab showed before**: a break's
     headline, whose caret still folds the calculation, its trains and its
     map, all at one level; the map edge to edge across the tray (328 px
     inside the box's hairline at 390, the width it had), its caption the
     box's foot. The Buoys tab's whole pane, every buoy's rose and station
     block the tray's width too (owner's call, same day), and 46086's and
     46047's blocks. Charts stays below the box (Origin did until
     2026-11-28, when it moved onto the trains in the tray; origin.md).
   - **The box's spacing** (owner's call, same day): as far from the
     headline above it and the rule below it (Origin's until 2026-11-28,
     Charts' since, measured still 17.5 px on both tabs) as the range's ink
     sits under the title's, 17.5 px painted at 390 each, measured in pixels with
     the tray shut and open (`.swell-brief` 6 px and `.tabbox` 7.5 px of
     margin on the card's 8 px gap; it was 13.5 above, 10 below).
   - **Each buoy's rose and station block are ONE plate in the tray**
     (owner's calls, same day): no card between them, a hairline across
     them on the words' 11 px, spaced as the rule between Origin and Charts
     paints (17.3 px from the ink above, 16.2 to the ink below, at 390;
     the plate measures 17.2 / 15.8). The last buoy's block, open, is the
     box's foot, as the map's caption is on a break. An open buoy's block
     is the rule above the next buoy (owner's call, same day): pulled down
     by its margin so its foot's hairline lies on that rule (31 and 21 px of
     card sat above it), the next name 11 px under it as under the rule; a
     margin, not a hidden rule, so a fold's slide never jumps. (It still
     jumped as the slide ENDED, by spacing keyed to the shut fold's
     [hidden]: fixed 2026-11-28, below.)
   - (Superseded 2026-11-28 by the caret's own ruled strip, below.) The
     tray's caret sits 5 px further from the tabs (owner's call, same
     day): its ink 12.5 px under the tab buttons, and above the box's foot
     (or the open tray) a little less than the tab names' ink sits under
     the box's top edge, which reads as equal: 14.4 px against 15.3 painted
     at 390 (owner's calls, same day; it was 8, then 15.4, which read large),
     and 12.7 against 13.3 once the names were centred by their ink (below),
     Both's names 3 px higher and its caret likewise.
   - **Each tab's name and height are centred by their ink** (owner's
     call, same day): the caps' line box carries empty leading under them,
     so they sat 12.3 / 8.9 px of tab above and below their ink (12.3 / 6.2
     in Both, the bracket's line under them); now 10.3 / 10.9 and 9.3 / 9.1,
     pixel-snapped at 2x, the tab's height unchanged. The open tab's lone
     name likewise, by `--tab-shift` measured (9.4 / 17.15 px): 19.8 / 19.9
     and 26.3 / 26.6.
   - **The tray's first ink about 17.5 px under its edge** (owner's call,
     same day; it was 12.6 on a break): 17.3 on a break, 17.4 in Both,
     17.3 on the Buoys tab, the card's rhythm round the box. **The Buoys tab
     keeps it** (owner's call, same day): 17.5 px painted above and below
     each buoy's name and under its height line, to the trains or the next
     rule (it was 14.9-15.4 above a context buoy's name, 18.5 under every
     name, 24.0 to the trains, 27.1 under 46232 shut); 16.9-17.9 measured at
     2x, one 18.5 a device pixel of snapping under an open plate.
   - **A tab name's O and U stand a little apart** (owner's call, same
     day, replacing a 6% scale of the picked name, which answered the wrong
     question): every name is 14 px with 10 px of caps painted, and SOUTH
     read smaller because Barlow Condensed sets O and U as close as its
     straight letters (1.7-2.0 px painted), so the round letters look
     squeezed. Each O and U is a span (`tabLetters`, `.tab-ou`) with 0.05 em
     more before it and 0.04 after (owner's calls, same day: 0.06 each side
     read loose, then UT, OR and OY at 0.05), and 0.04 em between an O and a
     U side by side, not twice the side's (0.03 read tight). Pairs that still
     read uneven are moved by eye in `TAB_KERN`, em before the second letter:
     CENTER's EN and BUOYS' YS +0.01, BUOYS' OY -0.02 (owner's calls, same
     day; -0.01 read a hair wide).
   - A buoy's fold spans the tray with its contents padded back in: the
     folds' slide clips a moving fold (`.fold-moving`), and a rose or plate
     reaching past it showed its sides only once the slide had ended
     (owner's report, same day).
   - **46232's pills move to Point Loma South's line only while the tray
     is open** (owner's calls, same day): on the Buoys tab with the tray
     shut they stay in the title row (they had vanished into the shut
     tray). `data-tray-open` is set and cleared as the tray STARTS to open
     or shut (once the slide ended, the move read as late), and drawn in by
     a redraw while open.
   - **The picked tab drops its height while the tray is open** (owner's
     call, same day: the tray's headline repeats it): the name slides to
     the tab's middle on the fold's ease (`--tab-shift`, by its ink, above),
     and the height slides down WITH it, out of the tab (clipped), fading in
     120 ms; back over the fold's 240. A fade alone left the height under
     the name (owner's report, same day): the ease moves the name 40% of
     its way in 10 ms. Sampled frame by frame, the 1 px between them holds
     opening and shutting. Picking another tab with the tray open swaps
     them the same way.
   - **The tray's headline number hands over with the tab's height**
     (owner's request, 2026-12-05, "as the alert triangle at the start of
     the Briefing", `swapBriefTri`; `slideTrayHead`): opening, as the tab's
     height fades out sliding down, the picked pane's headline number fades
     in sliding down from the tab height's resting line to its own;
     shutting, it fades out sliding up to that line as the tab's comes back.
     The number alone (`.val-h`; its bracket in "Both", as the tab shows
     it), never its "breaking height" / "combined" label (owner's call, same
     day: only the numbers are in the tabs), and on the Buoys tab 46232's
     alone, the context buoys fading in place. The fold's 240 ms ease; a tap
     mid-run reverses it. The tray's slide clips above its top, so a copy
     travels over the box while the number waits at opacity 0. Going up the
     copy is clipped at the tray's top, under the hairline, and passes under
     the tabs (owner's call, same day: fading out across the tabs, most of
     all from a tab right of the first, read as confusing); coming down it
     is unclipped. Measured at 390 px, imperial, Both and metric, a break
     and Buoys, both tabs: the copy starts on the tab height's line and
     lands on the number to 0.4 px; shutting, 0 px of it above the tray's
     edge in any frame; no copy left after open-shut-open taps 80 ms apart.
     Not yet seen on an iPhone.
   - **No grey tap flash anywhere on the page** (owner's call, same day):
     WebKit's default highlight spilled past the tray's caret onto the tabs.
     One `html` rule replaces the sixteen per-element opt-outs; every
     control answers a tap by changing state, keyboard focus keeps its
     outlines. docs.html and the beach log pages are unchanged.
   - **The range's sparkline is 112 x 28** (owner's pick of three options,
     same day; it was the Briefing's 64 x 18): as tall as the range's
     29.7 px line allows, drawn at that size so its line and dot keep their
     weight (`briefSpark`'s `w` / `h`). The 64 x 18 is drawn beside it and
     shown instead under 361 px, or wherever the range would wrap beside
     the big one (`fitSwellSpark`): measured, "10–14 ft (3.0–4.3 m)" in
     Both does at 390 and 375, today's "3–7 ft (0.9–2.1 m)" does not.
   - The Forecast tab's card is the same on a phone since the same day
     (below); the wide layouts took the headline on 2026-11-28 (below), with
     no tabs or tray.

   (Superseded 2026-12-24 by the tab, above; the reasons still hold.)
   **Since 2026-11-28 the caret is the box's foot** (owner's calls, same
   day; mocked on the branch's own page with that day's published data,
   merged without a PR at the owner's word, the Tests workflow green on the
   branch first). LIVE and Forecast share `swellCard`, so both changed:

   - **The tray opens between the tabs and the caret**, so the caret rides
     the tray's bottom edge as it slides, and the tray shuts from its foot
     as well as from the picked tab. The caret is opaque (the box's paper)
     and above the tray (`z-index: 1`), because a shutting fold keeps its
     top padding under a negative margin (`slideFold`) and the caret rides
     over it; the tray is its own stacking context (`isolation`) so the
     map's controls stay under the caret. Frozen frame by frame both ways,
     nothing of the tray shows past the caret.
   - **The caret is its own ruled strip, open or shut** (owner's calls,
     same day): a hairline across its top, drawn (`::before`), never a
     border, so it never moves the caret. Shut, it sits under the tabs --
     the tray's top edge, kept (it had none: the caret was balanced
     against the tab names' ink, above); open, it is the tray's foot, the
     map's caption or the last plate on it. The caret's ink midway between
     the hairline and the box's edge: 28.8 px, 4 / 2.8 px of padding, 10.5
     px above the ink and 10.8 below in layout; painted at 390, 10.5 above
     and 10.0-11.0 below by where it snaps at 2x, shut, open and in Both.
     One height and padding in every state and unit mode (Both's caret had
     1.35 px less, under its taller tabs), so nothing jumps as the tray
     starts to move. The caret turns with the page's (above): down shut,
     up open (owner's call, same day, after a mock of it up both ways).
   - **Shut from its caret with the tabs scrolled out of sight, the caret
     stays under the finger** (owner's call, same day): each frame of the
     slide the page scrolls by whatever the caret moved, so the reader ends
     looking at the shut box, not at whatever lay below the tray; with the
     tabs in sight the caret rises to them, as when the tab is tapped. Only
     the residual is put back, so a browser's own scroll anchoring is never
     added twice; a newer tap lets go (`TRAY_PIN`). Measured in Chromium on
     a 420 px tall window: pinned to the pixel until the page's top stops
     it.
   - **A buoy's fold shuts without a jump** (owner's report, same day: the
     last frame of shutting 46232 and 46047 on LIVE): frame by frame at
     390 the last frame moved everything under it -9.6 px at 46232, +0.9 at
     46086, +11.9 at 46047, because the spacing under each was keyed to its
     fold being [hidden], and a fold is hidden only once its slide ends.
     The panes now keep their shut spacing and the open fold's OWN bottom
     margin makes the difference, which `slideFold` slides: -13.5 px for
     46232 onto the after-pane's rule (the pane 1.5 px shut), -13 for a
     context buoy onto the next rule (that rule 1 px down always), -12 for
     the tray's last buoy, whose plate is the box's foot (its pane 12 px).
     Every shut now ends -2.1, -0.9, -0.07 px; the open layouts are as
     they were to the pixel; the plate stays inside its fold, so the
     slide's clip no longer cuts its last 23 px as a shut starts. The
     plate's own margins outside the tray (9-11 px) are dropped in it. A
     test fails if any spacing in the tray keys on [hidden] again. (The
     open slide's uneven steps in headless Chromium follow its frame times
     while a rose's map draws; the caret moves exactly with the fold.)

## The swell lines (LIVE, 2026-12-29)

Owner's request: the background of LIVE's Swell card as an animation of the
current swell's direction and period, "with lines that move across the card
and refract toward the bottom edge of the card". `SwellLines`, `SWELL_SEA`,
`SWELL_FAN`. LIVE only, every layout; the Forecast tab's card is as it was.
Built once as one swell bent over straight contours, then the owner tried
tweaks in a private mock and picked what follows, all on 2026-12-29.

- **What a line is.** A crest, seen from above with the card's foot the beach
  and the sea beyond its top, as the card's own map has it (the beach's facing
  up, Point Loma on the right): a west swell comes in from the right.
- **Every swell the headline says, and no other** (`swellsSaid`), from where
  it says it comes offshore; it was the picked break's lead swell. The second
  and later ones are fainter in proportion to the energy they carry beside the
  first (heights squared, as a train's share of its break is). None past the
  stale limit or with the headline dark: a moving line says now.
- **One picture of one stretch of sea**, Center in the middle of its foot, not
  one a break. Between the two the owner had picked each swell against the
  break where it is tallest: S to SW swells are tallest at North (11 of 12
  over 60 readings), which faces 20-27 degrees south of the others, so they
  came in a median 19 degrees off square against 7.5 at Center, and SSW and W
  70 degrees apart were drawn 43 apart. The owner found south swells too
  slanted.
- **The period is real time**, as asked for: a line passes any place on the
  card every 14.3 s when the card says 14.3 s. **It sets the spacing by its
  square and so the speed**, as in deep water; a 14 s swell's lines are 84 px
  apart and move 6 px a second. Never closer than 14 px (a 5.7 s sea), or a
  4 s sea would be a hatch: 2% of the headline's swells were shorter,
  October to December.
- **The fan** (owner's pick over the version built and two flatter ones, each
  bending low or high on the card, for being most like Coronado). The crests
  there do not only turn toward the beach, they swing round Point Loma: near
  the beach they lie near flat in its lee, at the card's right, and at 30-40
  degrees at its left. No picture that slides along the card can do that; one
  that turns about a point below its foot, off its right side, can.
  `forecast.swellfan` finds the point and the crests' shape for each offshore
  heading and period, and writes `SWELL_FAN` into the page. It works the
  crests out over `data/bathymetry` as first arrivals (the eikonal equation at
  a linear wave's speed, 80 m cells, depths smoothed over 300 m), with 11 km
  of sea on the card, about where the turning starts: a 14.3 s swell from 277
  is 60 degrees off Center's normal there, 48 at 7 km, 34 at 4, 17 at 1.5 and
  10 at 0.4. Against those crests, over the card's sea west of the point, how
  far each version missed:

  | version | lean | spacing |
  |---|---|---|
  | the fan | 7 degrees | 13% |
  | flatter, bending low | 9 | 37% |
  | flattest, bending low | 11 | 37% |
  | flatter, bending high | 14 | 46% |
  | flattest, bending high | 15 | 63% |
  | as first built | 17 | 51% |

  The best any sliding picture could do is 8.9. **It is a drawing, not a ray
  trace and not observed**: one clean swell, no diffraction, and the real
  shelf scrambles the rays (BRIEFING §45). Nothing in the chain reads it.
- **Its headings run from 160 to 290, every 10** (the owner asked about 150 to
  180). Land shuts the sea off below 168 (the Baja tangent), a swell's spread
  letting a little through from further round. Over three years 46232's mean
  direction, with the peak at 10 s or more, was 170-179 in 4.5% of readings,
  160-169 in 0.6% and under 160 in 3 of 22,564; so 160 and 170 are in and 150
  is not, and a swell past an end is drawn as that end. They fit a little less
  well (6-13 degrees). A long south swell has bent along the Baja shelf before
  the card begins and comes nearly straight in, whichever of the three it is;
  the rows differ for the short ones, which come from the card's left.
- **Never through the boxes** (owner's call, on the first cut, whose tabs and
  Offshore boxes let the lines through at half strength): they are opaque.
- **They are for the card with its tray shut**, and with it open they fade out
  over the 60 px below where its foot was: the fan has no sea past the beach.
  The owner likes how and where. Opening the tray changes no line.
- **On a wider card** the fan is drawn as much bigger as covers it, its foot
  the card's foot, its lines as far apart as ever.
- **Color: Sea** (owner's pick, 2026-12-30, from six looks "that aren't just
  lines"). Pale crests on tinted water: blue at the card's top, thinning to a
  little green at its foot, and behind each crest a white that has gone by the
  next (`swellFoam`). The tint is there only while a swell is drawn, and says
  nothing about the sea. Until then the crests were `--surf` at 24%. The looks
  turned down: a tint fading behind each blue line, wide blue bands, bands
  tightening toward the beach, blue bands with a warm edge, and broken glints;
  dropped before the owner saw them, a blue and teal wash that only dulled the
  card and a dot screen that fought the words.
- **A halo of the card's color stood behind the words** until 2026-12-31, when
  the owner had it off for ink ("Ink on the water", below): on the water, none
  behind those in a box or on a map. A button's text needs it said again: the
  reading's age and pills are buttons, and a browser gives those none; and
  the age's own clip is let out 8 px, or it cuts the halo to a box. The
  words' contrast at the worst place they meet in a period, 3rd percentile of
  the pixels behind them, one swell and four:

  | text | plain card | blue lines, no halo | Sea and the halo |
  |---|---|---|---|
  | headline, light | 15.0 | 10.7, 9.7 | 11.8, 12.1 |
  | soft, light | 5.7 | 4.4, 4.0 | 4.6, 4.6 |
  | faint, light | 3.3 | 2.3, 2.3 | 2.5, 2.6 |
  | headline, dark | 12.9 | 8.0, 6.8 | 7.9, 7.6 |
  | soft, dark | 7.0 | 4.7, 4.2 | 4.9, 4.6 |
  | faint, dark | 4.5 | 2.8, 2.7 | 2.5, 2.6 |
- **It runs on up into the Briefing's tab** (owner's report, 2027-01-01: the
  tab on the card's top edge "looks funny with how it connects to the card").
  The tab kept the plain card's fill, which runs 2 px into the card (briefing.md,
  "Its join to the card"): unseen on a plain card, a pale ragged plug on the
  water, with the crests cut off at its foot. Now, while there is water, its fill
  is the tint at the card's top and a patch of each swell's own drawing
  (`.brief-tray-sea`, `SWELL_SEA.tab`), walked from the card's crests
  (`swellCrests`' `part`), turning on the same clock. It moves against the tab's
  rise (`trayWater`), so it is one picture with the card's while the tab grows,
  sinks or is dragged. No water, the plain fill.
  - *Two things made the join show*, both found by setting the strip where the
    tab lies over the card against the card's own pixels: the drawings stood on
    different fractions of a pixel, and a browser puts a moving layer on whole
    ones, so crests were 2 device px apart in Chromium and 1 in WebKit (both
    drawings start on whole px now); and each moving layer was cut by itself at
    the tab's foot, a line 10 levels of 255 off where a crest crossed it (an
    opacity of .999 has them put together first). Left: 3 levels at most,
    Chromium and WebKit, both themes, 393 to 430 px; no shift at 320 to 430.
  - The drag at 393 x 720 as before it: 60 frames a second under the finger at
    full speed and at a quarter; let go, 60, and 40-60 at a quarter. Not tried
    on an iPhone.
  - The two lines on it keep their grey. The Forecast tab's twin stands on a
    plain card and is as it was.
- **How it moves.** Each swell is drawn once, its crests an SVG path and its
  foam a PNG under them, and turned one
  step a period by the browser's compositor, on the page's timeline from 0 (as
  the tide's ring), so the minute's redraw, which puts the same drawings into
  the new card, moves nothing. A swell that comes or goes fades over 700 ms.
  With reduced motion they are drawn and stand still.
- **Two ways it was first, both dropped on measurement** (Chromium, 393 x 720
  at 3x, a quarter of the speed): a canvas painted 30 times a second took the
  idle page from 13% busy to 43% and the tray's drag from 51 frames a second
  to 35; a canvas painted once and slid still cost 53% against 23, handed over
  again on each frame the tide's ring makes. The SVG: 24% against 19.
- **What it costs now**, four swells against none, the same Chromium, which
  draws in software: scrolling 60 frames a second against 60 at full speed and
  38-41 against 48-52 at a quarter; the tray opening and shutting 57-58
  against 57-59 at full speed. Working out four swells' lines takes 2.6 ms.
  As Sea (2026-12-30), the same scroll: 60 against 60 at full speed, 52-56
  against 56-60 at a quarter. Drawing four swells takes 50-70 ms on a
  phone's card and 65-130 on a 1440 px one, once a reading; the big card's
  foam is at half resolution, or it would be 250. First built at half on
  every card and with no smoothing at the crest's edge, it stood in steps
  there; the edge is now shared out by how much of each pixel is behind it. A change of theme draws
  nothing: the foam is one white, its strength the theme's (`--swell-foam`).
- Checked in Chromium and Playwright's WebKit: each swell's period and place
  on the clock, no jump where the turn repeats, one drawing kept through a
  redraw, the tabs and the tray; in Chromium at 390, 430, 820, 1100 and
  1440 px. The owner tried it on their iPhone, in the mock running this code:
  smooth (2026-12-29, as blue lines; Sea has not been tried on one). The card is a stacking context of its
  own (`isolation`), its words over a moving layer.

## The veils and the waterline (LIVE, 2026-12-31)

What moves behind LIVE's Wind and Tide cards, after the Swell card's lines
(owner's request, 2026-12-30: "mock a few ideas for background animations for
the live wind and tide cards"). `CardBacks`, `VEILS`, `WATERLINE`. LIVE only,
every layout; the Forecast tab's cards are as they were. Picked from a private
mock: for the wind Veils, over Streaks (fine lines), Cat's paws (ruffled
patches) and Ripples; for the tide Waterline, over Lapping (sand and laps),
Shallows (a net of light) and Rise (bands going up or down).

- **The veils are KNZY's wind over the Swell card's sea**, seen from above
  with the card's foot the beach, Center's facing, and the same tint: an
  onshore wind blows down the card. White bands at 3.9 px a second a knot (47
  at 12 kt), a blue sheet under them at 2.5 and 4 degrees across, both fainter
  in a light wind, and while KNZY reports a gust one more sheet at the gust's
  own speed, coming and going every 9 s. The 9 s is a drawing's: KNZY says how
  hard the gusts are and not how often. Calm or variable: the tint alone.
- **The waterline is the gauge's reading**, seen from the side: two waves
  crossing at the height the headline says. It first had lines that left it
  going up or down with the tide and faded; the owner had them off ("just
  have the waterline lines and have them move up and down as the tide comes
  in and goes out").
- **One scale, never the day's** (owner's question: the day's high and low, or
  the all-time ones?): -3 to 9.5 ft, open coast, above MLLW, from 4 px over
  the card's first box to 12 px under its top. On the day's own range every
  high would look the same. It holds the lowest and highest measured, -2.9 ft
  (December 1937) and 8.2 (2026-11-25, this project's 6-minute archive, not
  yet NOAA's: its published record is 8.24 at the gauge, 7.8 on the coast,
  2015-11-25), and 9.4: the highest tide in the tables, 7.2, with the furthest
  the coast has stood over them, 2.2 (2026-12-01; 1.9 in January 2010; about
  1.2 under them in June 2002; CO-OPS's hourly heights less its predictions,
  1980-2026). A phone's card had 5.5 px a foot, a usual day (1.2 to 6.8 ft) 31
  px, a quick tide (1.5 ft/h) 8 px an hour: nobody sees it move, and it eases
  to a new reading over 1.2 s. **Since 2027-01-02 it has 7.7 px a foot, a usual
  day 43 px** (owner's request: "more up and down range", now that the line over
  the tide tables stands above the box). Its foot is the shut line's
  (`waterFoot`), so opening the line moves the box and not the water.
- **A surge is in it**, being a measured level: it needs no case of its own.
  Wave run-up is not.
- **The waves drift at the tide's rate** (owner's question, whether they slow
  at slack): 2 px a second while the card says slack, by its word and not only
  its number, to 13 and 15 from 1.1 ft/h, which one 30-minute rate in ten
  passes.
- **No departure drawn.** A second version drew the tables' level as a dashed
  line and tinted the gap; turned down. It would have put a predicted level
  outside a box that says Predicted (CLAUDE.md, tide), and its gap, this
  moment's, need not match the box's "Harmonic +0.8 ft", a 72 h mean.
- **None past the stale limit**, each card by its own reading (`drawnFrom`), as
  its numbers grey.
- **How they move.** A veil's tile is painted once a theme (300 x 160, drawn up
  3 times, about 10 ms), the first time it blows; the waves are SVG. The
  browser slides each by one length of itself, over and over. A new reading
  turns or raises what is there, and a new speed is a new length of slide from
  where it has got to: nothing is built again or hops, except on a new width,
  a theme, or a fold that opens past what the veils cover, and those carry on
  from the same place. `playbackRate` would do it too, but a browser may stop
  handing such an animation to its compositor. Reduced motion: drawn, still.
- **Contrast** at the worst place a word meets, 3rd percentile, a 20 kt wind
  gusting 30 and a 2.8 ft tide, light then dark: the wind's headline 10.1, 6.8,
  its soft words 4.1, 4.1, the reading's age 2.2, 2.8; the tide's headline 11.1,
  7.8, the age 3.3, 4.5. At a very high tide the surface crosses the tide's
  title row and the age falls to about 2.3 (the mock).
- **What they cost**, both against neither, Chromium in software, 393 x 720 at
  3x: scrolling 60 frames a second against 60, and 54-56 against 59-60 at a
  quarter of the speed. A redraw that changes nothing takes 1 ms.
- Checked in Chromium and Playwright's WebKit: speeds and headings against the
  readings, the same drawings kept through a redraw, a new reading, a wind
  through north, the Pattern fold, both themes, every corner covered at 24
  headings, reduced motion, 320 to 1440 px. Not tried on an iPhone.

## Ink on the water (LIVE, 2026-12-31)

What stands on the water of LIVE's Swell, Wind and Tide cards is in ink, with no
halo (owner's request and pick, 2026-12-31, "Ink and halo off", from a private
mock that switched each). In ink where a plain card has it grey: the title row's
age, its "Update in" and its hairline; the swell headline's sparkline, "24 h",
dot and soft words; the wind headline's "at" and "gusting". One rule, setting
`--faint`, `--soft` and `--line-strong` to ink on those three rows alone.

- **A box keeps its greys**, its title row's too, so a box's age is grey under
  the card's in ink (the owner was told, and said yes).
- **Grey still says stale.** The rule needs the water drawn, and past the stale
  limit none is, so a stale card's rows go back to grey with its numbers.
  "Overdue" and the status dots keep their colors.
- **Contrast** behind the letters' own pixels, 3rd percentile, the worst of six
  moments on four real days: 2026-12-01 (34 kt gusting 47), 12-21 (22 gusting
  30), 12-24 (a 7.8 ft tide, its surface in the title row) and 12-31:

  | text | ink, halo | ink alone (built) | grey, halo (before) | grey alone |
  |---|---|---|---|---|
  | ages, light | 12.6 | 10.1 | 2.7 | 2.2 |
  | ages, dark | 9.8 | 6.0 | 3.4 | 2.1 |
  | soft words, light | 12.5 | 10.8 | 4.7 | 4.1 |
  | soft words, dark | 11.2 | 6.9 | 6.0 | 3.7 |
  | sparkline, light | 11.8 | 11.8 | 2.6 | 2.6 |
  | sparkline, dark | 6.8 | 6.6 | 2.4 | 2.3 |

  The sparkline never had a halo. The two sections above measured the words
  with the halo, on other days and another way: not the same figures.
- **Open: the wide layouts' break columns** stand on the Swell card's water in
  no box, and keep their greys, now with no halo. Grey there also says which
  trains are not the leading one, so ink is not only a color change.
- Checked in Chromium and WebKit at 393 px, Chromium at 1100, and a stale card.
  Not tried on an iPhone as built.

## Wind sea, driven and let go (LIVE)

- **A wind sea the wind has let go of is the same words in italic**
  (owner's call, 2026-11-30, from four styles mocked on that night's card:
  italic, weight, a filled-or-dashed chip, a dotted underline). Driven
  keeps the look it had. Italic was chosen because it leaves driven as it
  was, changes no row's width -- the chip dropped Center's degrees at
  390 px, `fitTrains` making room -- and borrows no meaning from elsewhere
  on the page (grey is stale on LIVE; a dotted underline says "tap for a
  definition"). On the swell lines (`windSea`, from the Briefing's
  `wind_sea_let_go`) and the train rows' tag alike; the break drawing's
  label and a screen reader say "no longer driven by the offshore wind"
  (owner's call, 2026-12-02: it sits beside KNZY's local chop from the same
  direction, and the words name whose wind), and so does the Briefing's
  record (`docs/briefing_wording.md` WS2), from a visually hidden span. LIVE only: the Forecast tab has no let go. What it means:
  `docs/design/chain.md`, "Wind sea is the wind's call".

## The Offshore box (LIVE, phone)

   **Since 2026-11-28 Tanner Bank's swells on their way have a box of their
   own under the tabs box** (owner's design and pick, same day; mocked on
   the branch's own page with that day's published data, a real NW 14–17 s
   swell building and due at Point Loma South at 9:51 PM; merged without a
   PR at the owner's word, the Tests workflow green on the branch first):

   - **Out of the headline**: `swellBrief` drops the Briefing's offshore
     rows (`kind: "off"`) and `offshoreBox` draws them, passed to
     `swellCard` as `below` on the LIVE call only. Forecast's headline has
     none. The Briefing's own sentence ("NW 14–17 s, building offshore; due
     at Point Loma South around 9:50 PM, and at the breaks 30–40 min
     later."), its record, the line's changes and docs/briefing_wording.md
     are unchanged: `briefSwell`'s offshore row carries its
     parts beside that sentence (point, band, trend, buoy, due, legs).
     Shown only while one was on its way until 2026-11-29 ("The Offshore
     box's status", below).
   - **The box is the tabs box's kind**: its hairline, paper, 8 px corners
     and full width, between the tabs box and the Charts rule. One title,
     "Offshore", in the tab names' type and O / U spacing (`tabLetters`),
     over every swell on its way.
   - **Two lines a swell** (owner's wording): "**NW** at **14–17 s** ·
     building", set as a train's line in the headline (point and band in
     ink, the trend after the same dot, dropped with its word); then
     "→ Point Loma South around 9:50 PM → beach 30–40 min later." in plain
     words, the arrows true arrows, a time on another day with its date,
     and with no rays' legs the buoy's time ends the line. Each arrow's
     words wrap as one (`.off-leg`, inline-block), so at 390 the line breaks
     before the second arrow, never inside "beach 30–40 min later".
     **Since 2026-12-19 one plain sentence, no arrows** (owner's request
     and picks, two rounds of the claude.ai mock "Nado Waves mock:
     Offshore box in plain sentences", on the 18 Dec 8:08 PM bundle's
     W 12–14 s swell): "At Point Loma South around 8:49 PM and at the
     beach around 9:17 PM–9:34 PM." The beach's times are clock times,
     the buoy's plus the rays' fastest and slowest legs, with an en dash;
     "around" there for NW too, its "from around" the buoy's alone (and
     only at 10 s and longer since 2026-12-31, briefing.md); with
     no legs, "At Point Loma South around 8:49 PM."
     - **Another day** (owner's pick): "around 6:15 AM tomorrow", over
       midnight "around 11:48 PM–12:05 AM tomorrow", the day said once
       with the time it belongs to (`offAt`, `offSpan`); any other day
       its date, "Dec 18, 11:48 PM–12:05 AM". "Tomorrow" is by the
       reader's real now (BRIEFING §18), the build's day no longer: LIVE
       redraws each minute, so a page open past midnight drops it. The
       midnight is San Diego's, as every day on the page is ("San Diego
       time").
     - **No forced break** (owner's pick and call; the arrows' words
       wrapped as one before): every line fills before it wraps, and
       nothing is held together but a clock and its AM / PM, the page's
       rule; a span parts after its en dash where a line ends. Shipped
       first (PR #299) with the two clocks held whole and "around" bound
       to them, which broke the line early at "beach" / "around" at
       320-375 px (at 375, "and at the beach" alone on the middle line);
       the owner read it as the old break, and it went the same day.
       Measured with four-digit times: two lines at 390-430, three at
       320-375; three at 390 for NW or a span over midnight, four at 320.
       At 320 a line can still end at "beach", where it is full.
     - **The Briefing no longer shows this sentence** (the box's since
       2026-11-28); its record keeps "…and at the breaks 28–45 min
       later." unchanged.
   - **The Briefing's grey signal mark** (a dot sending two arcs, turned the
     way the swell travels) hangs beside each swell's two lines (owner's
     pick from the mock's switch, same day).
   - **Spacing** (owner's rhythm, measured painted at 390): 12.0 px from the
     box's edge to the title's ink, 11.5 to the first line, 12.5 under the
     last; 18.0 between the two boxes and 17.0 to the Charts rule, the
     card's 17.5 by where they snap; 17.5 between two swells (layout).
     Superseded 2026-12-18 by "The card spacing" (12 / 12 / 12 inside,
     17.5 between the boxes and to the card's edge).
   - Wider, the box moved with the headline on 2026-11-28 (next section).

## The Offshore box's status

   **Since 2026-11-29 the box is shown whether or not a swell is on its
   way, with Tanner Banks' status in its title row** (owner's pick, same
   day: A of four mocked -- pills in the title row, a status word, a
   footer line, one row when quiet -- on a page with live countdowns and
   switches for each state; the owner's own idea was waiting, with a
   countdown, then checking, then reading or no readable swell):

   - **The title row is a card's**: "Offshore" at the left, 46047's
     `feedPills` across from it -- its age, a tap for its countdown,
     NDBC 46047 in its ring. Waiting is the draining ring and "Update in",
     checking the pulsing dot and "Update due", red past its measured worst
     (85 min, `forecast/buoys.py`) or three hours by the reader's clock, as
     the Buoys card's 46047. No new words: the mock showed the owner's
     three statuses ARE the ring's three, and that waiting never ends
     while a swell is shown -- the countdown runs beside the result, so the
     box splits into the feed's status and what its last spectrum showed.
   - **Its status comes from the Briefing's own build** (owner's call):
     `briefing.upstream_status` copies 46047's stamp, `next_expected`,
     `overdue_after` and `stale` from the buoys payload the build read into
     `swell.upstream`, so the ring and the lines cannot disagree as two
     separately refetched payloads could. It is not words: an update is
     decided by the words, so a new stamp every 30 min is never one, and
     the record keeps it only on lines kept for other reasons.
   - **With none on its way: "No W or NW swell rising."** (owner's pick of
     three; points in ink). The box times only west and north-west swell,
     8–17 s, that rose threefold at Tanner Banks in 72 h; south swell is
     never timed from 46047 (BRIEFING §43), so never "no swell" and never
     "no readable swell". The record, 23 Oct to 29 Nov: a swell on its way
     212 h of 892 (24%), in 72 stretches; the rest is this line.
   - **The quiet line's mark** (owner's pick, 2026-12-19, A of four
     mocked in round 3 of "Nado Waves mock: Offshore box in plain
     sentences": the mark with its arcs faded, its dot alone, its arcs
     flattened, a level dash): "No W or NW swell rising." with the swell
     mark at rest beside it (`QUIET_SIGNAL`), upright since nothing is
     travelling, its arcs at 35% opacity, in the swell lines' grey,
     stroke and 16 px column (`.off-swell`). Measured at 390 and 320:
     the mark's middle on the line's, the words where a swell's start.
     The stale line below has none (owner's call). A flat-sea wave was
     not offered: it reads as "no swell".
   - **Past the build's three hours** the build reads no swell from 46047
     (`upstream_story`), so the line says which spectrum it last had: "No
     spectrum from NDBC 46047 since 10:50 PM.", the ring red. Before this,
     the box vanished then, which read as nothing coming: 46047 sent
     nothing for 12.0, 3.5 and 5.0 h on 2-3 Nov.
   - **No box while 46232 is dark**: the build reads no swell at all then,
     Tanner Banks' included. A build without `upstream` (before this) and
     no swell draws none, as before.
   - **Spacing**: the 18 px pills centred on the title's 16.1 px line, the
     row pulled 1 px up and 2.5 px under, so the title's ink and the first
     line sit where they did (measured at 390 and 1440: 9.95 and 30.5 px
     from the box's edge, against 10.0 and 30.6). At 320 the pills wrap
     under the title, every card title row's rule, the title 1 px higher.
   - **Unchanged**: the Briefing still leaves its offshore sentence out
     when nothing is coming, and its words and record are as they were
     (owner's call). Wide, the box stays one column under North; the Buoys
     card's 46047 pills are the same countdown in a second place, and one
     tap swaps both (one key).

## The swell headline and Offshore box on a wide screen

   **Since 2026-11-28 the wide layouts' Swell card carries the swell
   headline above its break columns and the Offshore box under them**
   (owner's picks, same day, docs/handoff.md item 29; mocked as an artifact
   on that day's published bundle, 15:08Z, with switches for the open
   choices; the bundle had no swell on its way, so the mock added the
   11:28Z briefing's real one with its times moved on):

   - **Stack and console only** (`swellWide`, passed `headline` and
     `below` by `swellCard`): the tablet and the phone draw the phone card
     and were checked unchanged, full-page screenshots at 320, 390, 414,
     698, 820 and 949 px on both tabs equal to the branch's before (the
     only differing pixels, 4, were the Tide card's countdown ring, which
     moves with the clock). No tabs, tray or caret.
   - **The order**: title row, headline, the three columns, the Offshore
     box. LIVE's headline is `swellBrief`'s, the Briefing's own rows;
     Forecast's is `fcSwellBrief`'s, new on the wide Forecast tab (it had
     no headline there). The Offshore box is LIVE's only, as on a phone.
   - **Each one column wide** (owner's picks of three for the headline --
     the card's width, which put the sparkline 900 px from its range at
     1440; the sparkline beside the range; one column -- and of two for
     the box, the card's width or one column): the columns' width with
     their two 28 px gaps taken out, so both sit exactly over and under
     North's column, at 278 px (950, 1280) to 318 px (1440). In "Both"
     at 950 and 1280 the range falls back to the 64 x 18 sparkline
     (`fitSwellSpark`), never wrapping; the box's due line wraps before
     its second arrow, as at 390.
   - **The Briefing goes from the alerts to the tides on every layout**:
     the console's rail and stack's band drop the swell block; stack's band
     keeps three columns (tides, water, the other conditions). Its line,
     changes, dot and record are unchanged. Since 2026-11-29 the tide is the LIVE Tide card's
     (briefing.md "The day's tide to the Tide card"): stack's band is the
     alerts across it, the sun's strip across under them, then two columns,
     water and the other conditions (owner's pick of three mocked); one
     column since 2027-01-01 (briefing.md, "The weather: one line").
   - **Spacing** (the card's rhythm, measured painted at 1440, 1280, 1100
     and 950): title ink to the range's 17.5 px; the headline's last ink to
     the columns' names 17.5-18.5 by where they snap (`.main-col
     .swell-brief` -2 px of margin, Forecast's -4.5, its last line having
     no descender); the columns' foot to the box 18.0; the box to the
     card's edge 12, as from the columns when there is no box. Superseded
     2026-12-18 by "The card spacing" (18.5, 17.5 and 17.5).

## The Forecast tab's Swell card (phone)

   **Since 2026-11-27 the Forecast tab's Swell card on a phone is LIVE's:
   headline, tabs box, tray** (owner's design and picks, same day, docs/
   handoff.md item 28; mocked as an artifact on that day's published run
   with a switcher for the options, before building):

   - **The same tabs box and tray** (`tray: true` on the Forecast call):
     every rule in the section above holds unchanged. A break tab's height
     is its card's `hsWindow`, the Buoys tab's the model's combined height
     at 46232 (a dash for an hour with no spectral product). The box sits
     17.5 px under the headline's ink and over the Charts rule (there is no
     Origin on this tab), painted at 390 with the tray shut and open and on
     the Buoys tab. Its last line never has a descender -- no trend word, so
     no "g" -- which painted 20.5 px against LIVE's 18.0 on the same day, so
     `.swell-brief.fc` has 2.5 px less margin.
   - **Its headline is its own, from forecast.json alone**
     (`fcSwellBrief`): the Forecast chain never borrows a measurement, so
     it is NOT the Briefing's block and has no 46047 lines and no dark-buoy
     line. At the picked hour: the range over the three cards' breaking
     heights as they show them (`feetRange`, LIVE's rounding, "4–6+" since
     2026-12-19); a sparkline
     of the biggest break each step over the **24 h FROM the picked hour**,
     its dot on that hour, "next 24 h" beside it (owner's pick of four: 24 h
     to the hour, 12 h either side, 24 h on, the whole run), the 112 x 28 and
     64 x 18 pair `fitSwellSpark` chooses between; then a line a train by
     the Briefing's rule (`fcSwellTrains`, `briefing.listed_trains` on the
     cards' rows, one line a model buoy train, `swell`). The sparkline's
     steps are the picker's (3 h apart), a gap a missing step; past hours
     are the log's, as the page showed them; near the run's end the line
     stops where the run does.
   - **No trend word** (owner's pick, same day, of none, LIVE's 3 h back,
     and 3 h on). Mocked from the model's rose at 46232 -- the train's buoy
     train's 22.5° sector and period band, LIVE's thresholds -- it moved
     between all four words over most of 28 Nov on one run, and nothing
     follows a train between model hours; how often each would fire was
     never measured.
   - **One line a swell** (since 2026-11-28, both tabs, owner's call,
     docs/handoff.md item 30; `fcSameSwell`, briefing.md's Swell block): a
     row is unsaid only when a said line peaks within ×1.25 of its period
     and is the same model buoy train (`swell`) or within 45°. It replaced
     the merge of lines whose words match (2026-11-27, which the rule now
     covers): at 28 Nov 03Z two buoy trains each surfaced as a W 19.0 s
     row (Center's one row, peaking at 19.0 s, was credited to the 12.7 s
     buoy train), so the rule printed "W at 19.0 s" twice and left the
     12.7 s swell unsaid; it now reads W at 19.0 s and W at 12.7 s, two
     lines (owner's pick over one "W at 19.0 s and 12.7 s"). Over the
     Forecast log since 4 Nov the headline changes on 262 of 1,888 build
     hours, lines 1.63 -> 1.76 an hour. A test pins fcSwellTrains to
     `briefing.listed_trains` row for row.
   - `briefSpark` takes `start` and `dot` (the window from an hour, the dot
     on a reading) for it; every other sparkline draws as before.
   - **46232 is the Buoys tab's last buoy here** (owner's report,
     2026-11-28): the tab has no context buoys on Forecast, but 46232 was
     spaced as on LIVE, a ruled buoy in mind below it: 1.5 px under its
     height line to the box's foot shut, and its open plate ran 12 px under
     the caret. It takes the tray's last buoy's rules (`#swell-pane-buoy:
     last-child`, LIVE's Tanner Bank's): 12 px to the caret's hairline
     shut, its plate the box's foot open.

## The quote at the foot

   **One quote under the foot line, on `forecast.html` only** (owner's
   request, 2026-11-30; style A picked 2026-12-01). The list, the checks, the
   rights rule and the owner's calls are in `docs/design/quotes.md`, which also holds the
   punctuation calls of 2026-12-01; this is how the page carries it.

   - `<figure class="quote" id="quote" hidden>` follows the foot line's
     `<nav class="links">`, which is unchanged (`tests/test_quotes.py` pins
     its markup). Empty and `hidden` until a quote arrives, so a failed fetch
     leaves the page exactly as it was.
   - No rule above it (owner's call, 2026-12-01; the `border-top` went, the
     margin and padding stayed). The words in Archivo italic 15 px `--soft`,
     each line its own block with a hanging indent. The credit is one flowing
     caption: the name in Barlow Condensed caps, ", role. " in Archivo 12 px
     `--soft`, then the work and year in Archivo 12 px `--faint` ("Attributed"
     for the attributed quotes; no year when it is null). `note` is never
     shown. The italic is the browser's own slant of Archivo's upright:
     the page's font request has no italic axis, and none was added.
   - A quote with `original` (Latin) draws the Latin first, in the quote's
     italic, and its English under it upright at 14 px, 4 px apart (owner's
     pick, layout 1, 2026-12-17; quotes.md, "Showing Latin"). Measured at
     320, 390 and 560 against the published data: no overflow, the motto's
     block 105 px tall at 390.
   - `loadQuote()` runs once, after the first draw (chained after `boot`),
     fetching `quotes.json` through `fresh()` with `no-store`. It picks once
     per page load, avoiding the last 10 kept in localStorage through
     `stored` / `store`; refreshes and redraws never reach it, and the data
     never chooses it.
   - A tap on the quote shows another (owner's call, 2026-12-18, reversing
     "no tap"; quotes.md, "Tap for another quote"). One clear button
     (`.qnext`, "Another quote") lies over the whole block, and a polite live
     region reads the new quote out. The pick skips the last 10 and the quote
     in view. The old quote goes out as Wipeout, words pitching forward one
     after another, and the new one comes in as Swell, a crest lifting each
     line's letters; the height eases between them. With less motion asked
     for, it is a 150 ms fade.
   - While a quote moves, its words or letters are copies laid over the text
     (`.qfly`) and the text is hidden, so nothing reflows. Splitting the text
     itself moved words between lines. Measured over all 60 quotes at 320,
     390 and 560: the copies match the text to within about one grey level.
   - The button's click stops there, so the page's own tap handlers (the
     waiting page's redraw) do not run for a quote.
   - On tablet and stack it takes the foot line's 560 px cap; in the console
     it is the next item in the rail, under the foot line.
   - `forecast/publish.py` ships `app/quotes.json` as `quotes.json` in both
     builds.

## A range's dash and a sign on the figures' centre (2026-12-20)

Every range draws its dash through `dashed` (`DASH_GAP` spaces it), every
minus or sign's "+" before a figure through `SIGN` / `drawSigns`, and SVG
text through `svgSigned`: Archivo sets both low of its figures. The full
story, measurements and the owner's picks: briefing.md, the headline's "+"
section, last bullets.

## Dates month first (2026-12-10)

Owner's call, 2026-12-10: "dates should be month/day like Feb 25 not
25 Feb", first for the Briefing's sun lines, then, asked whether every date
on both tabs should follow, "Yes". `dayText` writes "Oct 15" (it wrote
"15 Oct", as the owner first wrote it, from 2026-10-11) and `daySpan`
"Oct 16–17" and "Oct 31–Nov 1". Everything built on them follows: the Tide
card's phase fold ("Around Oct 17", "New moon is Oct 10"), the Briefing's
dates, the wind rose's last reading, the sun's seasons ("until Feb 25").
docs/tide_phase_wording.md is regenerated; docs.html's one quoted heading
and its sun table follow. The formatters that take the reader's own locale
(`when`, `whenLine`, `pillWhen`, `onDay`, the charts'
axis) are unchanged: in US English they already read month first. Since
2026-12-23 all of them write San Diego's time, in the reader's own
format ("San Diego time").
Comments and the design history keep the dates they were written with.

## San Diego time (2026-12-23)

Owner's call: the page is about Coronado, so every clock time and day on it,
and docs.html's two, is San Diego's; a reader whose own clock reads otherwise
AT THAT MOMENT sees PST or PDT after the time (Phoenix in winter, not in
summer). It replaces the reader's own zone, which put some places in New
York's time beside others already Coronado's (the Week strip, the phase, a
tide's AM or PM).

- **`CoastTime`** (from the Charts lab, item 73) is the one place that knows
  the offset: `at` a moment's parts, `text` its words, `zone` the " PST" or
  " PDT" and nothing at home. `clock` writes a time with it, `clockBare`
  without, `clockHeld` unbroken at a line's end, `clockShort` "2 PM PST".
  Only the zone is San Diego's: 12 or 24 hours and the date's order stay the
  reader's locale's.
- **A date with no time has no zone** ("Sent about Dec 19"), and a range says
  it once, at its end, unless the clocks change inside it.
- **The tide curve's title says it, not its times**: "Today (PST)", "24 hr
  (PST)", "(PDT/PST)" on a day the clocks change. Four times with a zone need
  about 390 px and a phone's chart has 298. At 320 px LIVE's pills drop under
  that title.
- **The Forecast date line** needs 31 px more, so for that reader (`.away`)
  the short weekday comes in at 393 px, 417 with the NWS triangle; a whole
  hour drops its ":00" at 346 and 370; and under 350 px with the triangle the
  weekday goes, "Dec 30 12 AM PST". Measured in Chromium on the widest hour,
  388 and 412 px for the long weekday, 5 px to spare.
- **Ages, countdowns, greying and "next"** run against the reader's real now
  (BRIEFING §18): an instant, the same in every zone.
- **An alert's history** ("Extended by NWS Dec 30, 1:11 PM PST.") is the page's own
  since 2026-12-30, so on San Diego's clock like the rest; until then it was
  NWS's headline, printed as NWS wrote it.
- **The Charts card is in it** since its port (item 73, same day):
  `chartClock`, `chartTime` and `chartDay` write its axis, readouts, strip and
  standouts, and days begin at San Diego's midnight. Shore direction's hours
  are San Diego's, "6 AM PT" for a reader elsewhere, because its days may hold
  both PST and PDT. `dayClock` and `dayOnly` went, unused.
- **Tests**: `tests/test_coast_time.py` runs the page's functions from New
  York, London and Phoenix, San Diego the control, round midnight and both
  clock changes, and fails on any new formatter in the reader's zone. The rest of the suite runs in Pacific time and cannot see one.
  Not checked in WebKit.

## The title (2026-12-24)

Owner's request: a title, "Coronado Beach", above the LIVE / Forecast tabs.
Mocked on the real page and its data (the claude.ai artifact "Nado Waves
mock: title over the tabs"): ten styles, then the owner's combination, A's
weight at D's size. **Owner's pick: that one ("K").** CSS "THE TITLE",
`titlePlace`. It is the page's one `h1`; until now the page had none.

- **The card titles' lettering**: Barlow Condensed 700, capitals, .1em
  apart, in ink, centred at 17 px. It takes 26 px (`--ttl-d`,
  `TITLE_ROOM`): its 12 px of capitals and the 14 to the bar.
- **It scrolls away with the page** (moved by the browser since the same day,
  "The scroll itself moves the title", below). The bar and the date line under it move
  up into its room over the first 26 px of scroll, then stay where they have
  always stood, so a scrolled screen shows as much of the page as before.
- **Between the tabs it follows the finger.** Each tab keeps its own scroll
  place, so one can be at its top with the title showing and the other
  scrolled: on the way across, the title, the bar and the date line stand
  between the two by how far the page has moved, and nothing jumps on
  landing.
- **"The page's top" lasts until the title has gone** (26 px) for the
  Forecast's date line: until then an alert opening pushes the cards down,
  and from there on the cards are held and the panel grows over them.
  Counted from the first pixel, as before the title, the scroll that held the
  cards took the bar up under the finger (16 px, measured at 10 px down).
- **When the page puts itself back at its top** (the Briefing shut from down
  the page) the title and the bar glide in over 220 ms (`titleGlide`); left
  to the scroll they jumped 26 px in one frame.
- **On the console** (no pager) it is the first line of the tabs' rail and
  the main column does not move.
- Checked in Chromium against master at 320, 390, 820, 1100 and 1400 px, both
  tabs: at the top everything is 26 px lower and nothing else moves (on the
  console, only the rail); scrolled past the title, the page in view and the
  bar are where they were. Not checked in WebKit by a session.

### The scroll itself moves the title, the bar and the date line (2026-12-24)

Owner's report, on the iPhone (iOS 27.0.1, Safari): scrolling up or down, the
title and the tabs on LIVE, and those and the date line on Forecast, start
"glitchy" and "laggy". Reproduced before anything was changed, with a mark
that scrolls with the page beside one that goes with the title, filmed frame by
frame in Chromium, and put on the owner's phone as `lab/title.html` on the
forecast repo, with a switch between three versions. **Owner's pick: scroll
CSS; nothing jumped on their iPhone.**

- **The cause.** All three were moved by script (`titlePlace`) from scroll
  events, and script hears of a scroll after the browser has drawn it: the
  title was one frame behind the page on every frame of a scroll, 4 px on a
  slow drag and up to 25 on a flick, in either direction.
- **A second one, on Forecast.** `--bar-att`, which squares the bar's corners,
  was set on the root, so each step of a scroll restyled the whole page: 5 ms
  against 0.14 on the bar alone, where it is now.
- **The fix.** While a tab is at rest the browser ties the three to the
  document's scroll (`animation-timeline: scroll()`, CSS "THE SCROLL MOVES
  THEM", root class `ttl-run`), the same ways as `titlePlace`.
- **Script still has them while the pages move sideways**, where their place
  is between the two tabs' and the document does not scroll. `titleRun` lets go
  before the first sideways move and gives them back two frames after a
  landing, once the landing's own scroll has reached the animation, so neither
  hand-over moves anything. The glide when the Briefing shuts is script's too.
  An older Safari has no such CSS and keeps the script throughout.
- **Not sticky**: no gap at all, but a landing scrolls the document, and the bar
  jumped 26 px and the title 300 with it (iOS had also lost a sticky bar for
  two frames, 2026-12-07); and the date line is inside the pager, where sticky
  would hold to the pager.
- **A third suspect not seen**: a scroll whose first move is more sideways than
  down readies the pages for a swipe (`pagerMoving`), which would put the
  date line's panel in its page as the scroll starts. It never happened in
  Chromium. If the date line alone is still seen to jump, look there.
- Measured in Chromium at 393 px, full and quarter speed, both tabs: the title
  within 1 px of the page on every frame. The alert's swipe (at 0, 12 and 200
  px), the Briefing shut from 120 px, tab taps and swipes: the same places and
  the same steps as before. At rest and scrolled, every element where it was
  at 320, 820, 1100 and 1400 px.

### A swell rises through the title (2026-12-24; Rising since 2026-12-30)

Owner's request: the footer quote's Swell on the title in place of the wave
(below), on its own interval and when tapped; and then, on 2026-12-30, for
"a few variations on the swell animation that look a little more creative
(less basic)". `TitleSwell`, `TITLE_SWELL`.

- **The first** (merged in #330, commit df12dd095, off the page since): each
  letter lifted 4 px and set down in turn, 3.4 s, picked from three.
- **Five more** were tried on the real page beside it, each with plain letters
  or the crest in blue, at three speeds (the claude.ai artifact "Nado Waves
  mock: title over the tabs"): D, a set of three with the second biggest; E,
  two swells crossing and peaking in the middle; F, one that slows, steepens
  and leans as it shoals, then washes back; G, letters afloat, going round in
  circles; H, letters planted with their tops drawn up. **Owner's pick:
  "Rising, plain, slower"**, H at three quarters of its speed.
- **The motion.** A crest crosses from the first letter to the last with a
  shallow trough before and behind it. A letter on the crest is half as tall
  again, 9% shorter in the trough, and only stretches, from its baseline: no
  foot moves, nothing fades or changes color. 5.9 s in all. The heights are
  written out as 88 frames a letter when it starts, and the browser plays them.
- **The letters are the title.** Each is a box of its own for good, and moves
  itself. The quote lays copies over its text, and on the iPhone those sat up
  to a pixel off it (quotes.md); here there is nothing to hand over to. A
  box a letter loses the font's kerning, so this word's three pairs have
  theirs written out: BE, EA, AC. Within 0.15 px of the plain text's width, no
  pixel more than 65 grey levels apart at three times density.
- **Room either side of each letter** (.3em, taken back by its margin): iOS cut
  the quote's moving letters at their box.
- **When it plays.** A minute from the end of the last, and only after a quiet
  second: never under a finger, in a scroll or a swipe, with the title off the
  screen or the page out of sight. What fell due meanwhile plays a second after
  that ends. Nothing polls. A tap plays it at once, one at a time; with reduced
  motion nothing plays.
- **The title is still the button**, 44 px tall from the page's top to the bar,
  and reads as one name to a screen reader.
- Measured as built, in Chromium: every letter within 0.02 of the mock's height
  all the way through, 60 frames a second at full and quarter speed, the
  slowest frame 28 ms; at rest the same pixels as the page before it; played by
  itself a minute after the load. The baseline is 13 px down a letter's box in
  Chromium and in Playwright's WebKit, and a flat foot does not move in either
  (the mock stretched from 11.6 px, and its feet sank up to 0.7 px). The
  owner picked from the mock; as built it has not been tried on an iPhone.

### A tap breaks the title as a wave (2026-12-24; off the page the same day)

**Taken off the page for the swell above, and kept** (owner's request): the
code, its CSS and its tests, word for word, in
`docs/design/parked/title_wave.html`, which plays it when opened and says how
to put it back. It was complete on the page at commit 21833822d.

Owner's request: tapping the title should look like "a breaking wave coming
forward toward the reader", a classic A-frame breaking from the middle out;
texture along the top of the text as it starts to break; white mist as it
hits the baseline; the mist settles, "then the title text stands up again
toward the reader like it's the next wave". Judged in the same mock over two
rounds. **Owner's picks: the break at half speed with a full-speed stand-up
after; the start of the break a barreling lip, not a crumbling one; blue**
(over a grayscale). CSS "THE TITLE'S WAVE", `TitleWave`, `TITLE_WAVE`.

- **What it draws.** A WebGL canvas made on the tap and hung from the title,
  the word on it as a sheet of water. The title grows to 2.12 times its size
  (less on a narrow screen), tallest in the middle. The lip is a second sheet
  thrown from the crest: each part flies on from when it left, so it hangs in
  a plunging wave's arc over a dark hollow, and white comes only where it
  lands. Then whitewater, mist, and the word tipped up from flat, middle
  first, onto the title's own place.
- **Its clock** (`clock`): it leaves at full speed so the tap is answered,
  eases to half, and goes back to full at the stand-up. The middle throws at
  1.3 s, the ends are down by 3.4, the title starts to stand at 4.4, and it
  is over at 5.5. Every frame is worked out from the time alone, so a slow
  phone drops frames and is never late.
- **The title is the button**, 44 px tall from the page's top to the bar. A
  tap while it plays is let go; a drag begun on it scrolls and plays nothing.
  With reduced motion, or no WebGL, nothing happens.
- **The context is given back** at the end (and if a shader fails): the maps
  need the page's few. Checked with three maps up and 20 plays: all three
  alive.
- Measured in Chromium on software graphics only: near 60 frames a second at
  1x sharpness, about 30 at 3x (an earlier round), 0.3 to 0.4 s from the tap
  to the first frame, nearly all of it building the shaders while the word
  stands still. Not tried on an iPhone or in WebKit.

## The Forecast date line held under the tab bar (2026-12-11)

Owner's request: on the Forecast tab, everything from the tab bar's bottom
edge to the Week card's top edge (the hour, its NWS triangle and alert
lines; the build's notes and the stale line until 2026-12-16, below) stays where it sits at
rest, but is "attached" to the tab bar, so it stays on screen as the page
scrolls; its bottom corners are the bar's (`--r`). Built after two rounds of a mock on the real page and
its data (the claude.ai artifact "Nado Waves mock: date line under the
tabs"); CSS "THE DATE LINE HELD UNDER THE TAB BAR", `fcHeadSync`.

- **One paper panel, no outline** (`#fc-head`, inside `#fc-slot`, which
  keeps its room in the column at the height of what it holds, by a
  ResizeObserver: after layout, before paint, so the cards and its edge move
  in one frame). It reaches one radius up behind the bar, so the bar's
  rounded bottom corners stand on paper and nothing shows between the two.
  An outline was not drawn: at rest its bottom edge would touch the Week
  card's top border.
- **Fixed, or in its page.** Fixed while Forecast is the page in view and
  nothing moves sideways. From the first sideways move (`pagerMoving`), and
  while LIVE is in view, it is `position: absolute` in the Forecast page,
  placed once where it stands, so the browser slides it with the page and
  the waiting page's hold (`pagerPlace`) keeps it where it will land; fixed
  again on landing. Placed again on every call, it was placed against a hold
  not yet moved: the document's scroll lands the pages (`pagerSettled`)
  before it moves the waiting one. Measured in Chromium (393 px): 0 px from
  the Forecast page on every frame of tab taps, swipes both ways and an
  edge bounce, and at 56.5 px whenever the page is on screen. At rest every
  element is where it was at 360, 393, 800 and 1000 px; the console has no
  pager and sees through the three boxes.
- **Scrolled, it grows over the cards** (owner's report on round 1: an
  alert opening pushed the Week card down while scrolled). With the page
  scrolled at all, the cards stay put and the panel grows over them,
  shrinking back the same way; at the page's top they move with its edge.
  `fcHeadFit` holds `#fc-panel`'s place on screen with `scrollBy`, target to
  target, so a browser that anchors the scroll itself (Chromium) is never
  corrected twice: within 1 px on every frame, opening and shutting, with
  Chromium's anchoring on and off. Opened at the top and shut after a short
  scroll, the cards move up by what the scroll cannot give back.
- **Its foot fades** (owner's report on round 1: the panel hid the Week
  card's glow, which reaches 6 px above its top edge, 10 px dark). It fades
  to transparent over `--fc-fade` (12 px): at rest the strip above the Week
  card is within 2 colour levels of the page without the panel (the
  gradient's dithering), dark within 1. Scrolled, an `::after` fills it in
  over the tab's first `FC_COVER_PX` of scroll (owner's call: 6 px, after
  12 felt slow), so what slides under is cut clean at the corners. LIVE in
  view, it keeps Forecast's own place's value.
- **Not checked in WebKit by a session.** The owner tried both mock rounds
  on the iPhone. A diagonal touch the page reads as sideways (`dx > dy` at
  its start) puts the panel in its page until the document scrolls or the
  finger lifts; any slip there would show only on the iPhone.

### Scrolled, attached to the bar by an outline (2026-12-15)

Owner's request: once the reader starts scrolling, the date line should feel
more "attached" to the tabs, "something like an outline that also fades
in". Five options were mocked on the real page and its data (the same
artifact, round 3): A, an outline carrying on the bar's sides, the bar's
foot kept as a divider; B, A with a shadow under the panel; C, A without the
divider, one plate; D, the shadow alone; E, a rule under the date line. Each
either followed the scroll or ran timed on the first pixel. **Owner's pick:
A, following the scroll.**

- **The outline** is the panel's `::before`: 1 px of `--line` (the bar's own
  border colour) round its sides and foot, no top, the panel's bottom
  radius, its top tucked behind the bar (z 19 under 20), so its sides run on
  straight from the bar's. Its opacity is `--fc-att`, 0 to 1 over the tab's
  first `FC_ATTACH_PX` (24) of scroll, so at rest nothing shows and the
  original reason for no outline (its foot would touch the Week card's top
  border) still holds.
- **The bar's bottom corners square off** by the same amount
  (`--bar-att` on the root), so its rounded corners do not leave a notch
  where its sides meet the outline's. Its foot stays: the divider between
  the tabs and the date line.
- **Only while the panel is held under the bar.** In its page (sliding,
  LIVE in view) the panel keeps its outline as it left, and the bar's
  corners round again. (`--bar-att` is on the bar itself since 2026-12-24.) A change of more than half the way in one call is
  not the finger's (landing on a scrolled Forecast, leaving it) and eases
  over 220 ms (`fcBarAtt`, `.bar-ease`); a scroll follows the finger. The
  console has no pager and no outline.
- Measured in Chromium at 393 px: at 0/6/12/24/400 px of scroll, opacity
  0/0.25/0.5/1/1 and the bar's bottom radius 10/7.5/5/0/0 px; the panel and
  the bar both 361 px wide at x 16; LIVE in view, the bar back to 10 px;
  back on Forecast at 400 px, 0 px. Not checked in WebKit by a session.

### The build's notes and the stale line leave the panel (2026-12-16)

Owner's request: the Forecast banner (`#fc-warnings`, e.g. "No GFS-Wave
spectrum …; using its swell partitions.") moves below the date line, so it
is not held in the box with the tabs while scrolling. It sits in the page
after `#fc-slot`, before the cards, and scrolls away with them. The stale
line (`#fc-stale`) followed the same day, on the owner's answer to whether
it should: it sits under the banner, as it did inside the panel. The panel
holds the hour and the NWS alert lines. On the console, which has no
panel, both now read after the hour and its alerts rather than before
them. `TestTheDateLineIsHeldUnderTheTabBar` pins the order.

### The hour's folded alerts opened and shut by a swipe (2026-12-24)

Owner's request: open a hidden NWS alert "with a swipe down, the way a swipe
down now opens the Briefing on LIVE", from anywhere between the bottom edge
of the date line's text and the top edge of "Week". The triangle still works.
`wireFcPull`, on the phone and the stack, where the alerts fold
(`fcAlertsFolded`); the way it follows is briefing.md's "The way open by a
finger". Owner's answers before it was built: scrolled, it works from the
held panel too; **a swipe up shuts it as well** (over leaving that to the
triangle, at the cost that a swipe up begun there while an alert is open no
longer scrolls the page); and the Briefing's swipe works cleanly on their
iPhone at the top of the page, so the same technique is used.

- **Where.** y 102.5 to 144 at the top of the page. The panel
  (`#fc-head`, to 126.5) hears the touch itself, so nothing lies over the
  native pickers (their boxes reach 107.5) and the arrows (112.5): a tap is
  theirs as before. The card's 17.5 px are an empty strip (`#fc-pull`), and
  the notes that can stand between (`#fc-warnings`, `#fc-stale`) hear it too,
  each with the 18 px gap above it. Open, the zone has the alert's lines in it.
- **Whose touch.** The first move settles it: down on the shut fold or up on
  the open one is taken from the browser; anything else is the page's scroll
  or the swipe to LIVE.
- **Led by the finger.** The slide's own ends (`foldEnds`, `alertTriEnds`) as
  paused animations whose time is the px open, so the panel's edge, the cards
  and the two triangles move together and the triangle never passes the
  panel's edge. The 6 px before a touch counts as a swipe (15 where the
  browser holds the first moves back) are made up over the next few, not in
  one jump. Let go, it runs on by the trays' spring (`trayWay`).
- **By where the finger is, not what the browser names.** Scrolled, a swipe up
  sometimes scrolled the page and left the alert open. Chrome hands a touch
  on the panel's plain foot to a button of the card under it when the
  button's edge is within a few px: 8 of 820 touches tried down the page, all
  in the panel's last 6 px, opening and shutting alike. A touch inside the
  held panel is now followed on whatever element it was given to, for that
  touch alone; a tap there is still the button's (owner's go-ahead,
  2026-12-24).
- **What opens it.** A flick (180 px a second), or half the way: the fold is
  40.5 px at 393 px wide, 63 at 320, and the trays' third would be 13 px.
- **Scrolled**, the panel grows over the cards. They are held by where they
  stood as the pull began, and the pull moves by whole pixels: held from
  frame to frame, the scroll's rounding added up to 4 px there and back.
- **A redraw** lands it first (`endFcPull`): where it was going if let go,
  else where it was. It can also take the alert line from under the finger,
  whose lift is then never heard; the next touch starts afresh.
- Measured in Chromium with simulated touch, 393 x 720 and 1000 x 1300: 60
  frames a second under the finger (54 at 1000 scrolled), the edge a median 4
  px from it on a slow pull and 17 on a flick (Chromium holds the first 15 px
  back), the cards still within 0.5 px when scrolled. At a quarter of the
  speed, 393 px: 38 to 56 frames a second, the slowest frame 50 ms in that
  run and up to 150 in others. **Not tried on an iPhone or in Safari by a
  session.**

### The Week card's tab while the alerts are open (2026-12-24)

Owner's request: the Week card "should grow a tray tab at its top edge when
the date picker / alert area above it is opened, just like the Swell card on
the Live tab when the briefing is opened". The same tab (`.brief-tray`; its
drawing, size and lines are the Briefing's; briefing.md, "The tray"), in
`#fc-panel` as `#fc-tray`. On the phone and the stack, where the alerts fold;
not on the tablet and the console, which show them as plain lines. The
triangle and the swipe work as before.

- **What it does.** Dragged or flicked up, or tapped, it shuts the alerts; a
  pull down gives 14 px. It is the swipe above (`wireFcPull`: a flick, or half
  the way), heard from any pointer, and its own from the first touch: never
  the page's scroll nor the swipe to LIVE. It grows and sinks on the fold's
  slide, and under a finger over the last 48 px (`FC_TAB_SINK_PX`).
- **Its room is in the fold.** The card stands `--brief-lift` (8 px) lower
  while the alerts are open, as under the Briefing. That is the fold's own
  bottom padding, so the slide, the pull and the scrolled hold carry it with
  no code of their own. The panel's foot (18 px to 10) and the notes between
  (8 px up) take it back: held down the page, the panel looks as it did.
- **Through the panel's foot.** The tab stands 20 px over the card, 12 of them
  inside the held panel, whose foot fades over those 12. While the alerts are
  open that foot is clear, not faded, and fills in as you scroll. The tab is
  always under the panel; at the top of the page the panel's foot lets a
  finger through to it (`.down`). Down the page it is out of sight with the
  card, and the triangle and the swipe on the held panel shut the alerts.
- **No script in where it is drawn** (owner's report, 2026-12-24, an hour after
  it went live: on a fast scroll the tab "can show through the alert line area,
  date picker line area, and tabs"). It was drawn over the panel at the page's
  top and moved under by script, which hears of a scroll late: the faster the
  flick, the further up it got first. The foot was filled in by script too, and
  the Week card showed through it for as long. Now the first never changes and
  the browser does the second with the scroll (`fc-fill`; script still does in
  a browser without scroll timelines). Checked with the page's script kept from
  hearing of any scroll, the tab painted red, from 0 to 130 px down: before, up
  to all of it over the panel in Chromium and WebKit; after, none, at 393 px in
  both and on the stack in Chromium. A scroll driven by a test's own script had
  not shown it, because there the script is never late.
- **A slide's rounding is made up** (`FC_OFF`). Scrolled, each frame of a
  tap's slide is held by a scroll of whole pixels, and what was left over
  added up: on the stack the cards moved 0.5 px as the alerts opened, 1.5 with
  the 8 px more. Carried to the next frame, 0.5 again; 0 at 393 px.
- Measured in Chromium with simulated touch, one alert at 320, 393 and 1000 px
  and three at 393: 60 frames a second under the finger, the card at most 9 px
  from it. At a quarter of the speed the same at 320 and 393 px, 37 to 44
  on the stack; let go, 30 to 60. Also taps, flicks, short pulls, a cancelled touch, redraws
  in the middle, a note between, a mouse, the keyboard, reduced motion, and
  the pages moving sideways. In WebKit: how it looks, and a tap. **Not tried
  on an iPhone.**

## The Forecast date line's day and time (2026-12-11)

Owner's request: the date line showed the day/date ("Friday Dec 11 ⌄") and
the time ("9:00 AM", grey, at the right) as two things, but one native
<select> of every offered hour (69 on 11 Dec's bundle) lay over both.
Separate them: one control picks the day, the other the time, so a reader
browsing builds a date and a time from the two. Built after one round of
a mock on the real page and its data (the claude.ai artifact "Nado Waves
mock: day and time, two controls"); CSS `.seek-day` / `.seek-time`,
`seekDays`, `seekSync`, `seekDayPick`.

- **Two native selects** (owner's yes): `#when`, the days, laid
  transparently over the weekday, date and caret, and over the row's free
  middle, so a tap there opens the days as the whole line did;
  `#when-hour`, the shown day's times, over the time, its caret and the
  `--when-gap` before them. At 393 px the day's target is 185 px wide, the
  time's 80 px. Each has its own focus ring.
- **The time has a caret of its own, in the date's grey** (owner's choice,
  "A" of three mocked: B was the time in ink with a caret, C in ink with
  none). The caret's ink stands as far from ‹ as the time's ink did
  (17.3 px; its box reaches 3 px back into the row's gap). It costs 14 px,
  so the short weekday comes in 14 px sooner: at 362 px and below (348
  before), 386 px with the NWS triangle (372 before), keeping the old
  rules' 5 px to spare. Measured in Chromium on the widest hour of a year,
  "Wednesday Dec 30 ⌄ 12:00 AM ⌄": the long weekday fits from 357 px, 381
  with the triangle. A 375 px iPhone shows the long weekday without an
  alert and the short one with; 390 px and wider, the long one always.
- **Which times each day offers**: exactly the hours the picker offered,
  past ones included, grouped by the day as the line writes it: San
  Diego's, the Week strip's day, wherever the page is read (the reader's
  own zone until 2026-12-23). Never `day_before`'s hours, and never cut to daylight: the
  daylight rule is the Week strip's ranges and best hour, and the lists
  hold exactly what earlier / later step through. On 11 Dec's bundle: Wed
  Dec 9 from 4 AM (7 hours), Thursday to Wednesday 1 AM to 10 PM (8 each,
  `hour_step_h` 3), Thu Dec 17 to 4 PM (6). A day whose offered hours are
  all after dark is in the list though the Week strip has no column for it.
- **A new day keeps the clock time** (owner's choice, of the mock's two):
  the same time if the day offers it, else its nearest, the earlier on a
  tie, so 10 PM onto a last day ending at 4 PM shows 4 PM and 1 AM onto a
  first day starting at 4 AM shows 4 AM; across a change of clocks, the
  nearest. A Week strip tap still picks the day's best hour (`weekBest`):
  the strip answers "this day at its best", the picker "this time, another
  day".
- **Earlier / later** still step through every hour across days, and both
  selects go through `choose`, so the hour is the reader's, the Week strip
  follows and its Back chip shows, as before.
- **Alerts unchanged**: the triangle and the alert lines are what is in
  force over the hour shown, from either control or the arrows; the fold
  stays as the reader left it from hour to hour.
- **Not checked in WebKit by a session.** The mock is the owner's to try on
  the iPhone; the wheels and the row's spacing there are unmeasured.
- **docs.html's "The hour picker"** says it (owner's yes, 2026-12-15): tap
  the day for another day, the time for another hour that day; a new day
  keeps the time shown, or the nearest it offers.

## The card spacing, round two (2026-12-20)

   **Since 2026-12-20, the owner's own settings from the artifact "Nado
   Waves mock: spacing"**, rebuilt that morning on the live page (bundle of
   2026-12-20 04:37Z, clock pinned), seven settings moved from preset A and
   the rest left at "today"; wide layouts included (owner's word). Painted
   pixels, as below.

   | Gap | 2026-12-18 | Now |
   |---|---|---|
   | Last ink or box to the card's edge | 17.5 | 16.5 |
   | Title to headline (the Week's dates, the wide Buoys columns too) | 18.5 | 22 |
   | Headline to first box (the wide break columns too) | 18.5 | 20 |
   | Box to box (tabs box or columns to Offshore, shore box to Pattern) | 17.5 | 14 |
   | Inside a box: edge to title, title to first line, last line to edge, Today's line to its curve | 12 | 14 |
   | A box's sides (Offshore, Pattern, Today, 24 HR) | 11 | 12 |
   | Briefing: last words to a rule / rule to the next words | 26-26.5 / 19-20.7 | 14 / 20 |

   **Since 2026-12-22 a box's title to its first line, Today's line to its
   curve and a box's last line to its edge are 15** (14 above; the owner's
   settings from the mock rebuilt that day), on Offshore, Pattern, Today,
   24 HR and Phase, both tabs and every layout; a box's edge to its title
   stays 14. Carried by the box's title row (-.05 under it), Today's curve
   (2.5) and the feet (Offshore 8.25, Tide 10, Pattern and Phase 9.41).
   Measured in Chromium at 320-1280 px, folds shut and open: 15.0 at every
   place, every other gap identical to master's. The shore box's break name
   to its side's first line, set to 14 "as a box's title" on 2026-12-20, is
   not one of the mock's places and is left at 14. Open: whether it follows.

   Unchanged: the card's edge to its first ink (16), either side of the
   Phase rule (17.5), the headline's lines, the top line to the first card,
   the space between cards, the card sides, the Briefing's rows and water
   breaks, the tray. Either side of the Phase rule no longer matches box to
   box.

   - **How it is carried**: the card's bottom padding 10 (boxes keep 6.5
     under them); the Swell title row's margin 6, the Wind and Tide
     reading's `calc(8.63px - .24em) 0 calc(7.72px - .29em)` (still zero
     at 21.4 px, so the gaps hold as it grows), the Week strip's top 6.5,
     the wide Buoys columns' 1; the Swell headline's 5.5 under it (-2.5 on
     a wide layout); the Offshore box's margin -0.5 and Pattern's 5.5; the
     box's padding 11 / 12 / 7.5 (Pattern 8.41, Tide 9) and its title row's
     -1.05 under it; the turn line's curve 1.5. The Briefing's rule 5.5
     under a block (6 under the water's, whose last row sits lower in its
     line) and 16 over the next block's rows (15.29 over the sun block's
     marks).
   - **The Briefing is measured to its words**, its rows' sparklines left
     out as the swell headline's are (their peaks move with the data; at
     390 px a row's sparkline peaked 1.1 px over its words and at 320 it did
     not). The mock counted them, which read the rows' 20 at 390 as 21 to
     the words. The sun block's sunrise and sunset marks are its words'
     tops and count. An alert's clock or triangle hangs below its words
     when its last line fits on one line (2.3 px at 720): to the words, 14.
   - **The stack layout's Briefing (950-1279 px) took 14 / 20 two days
     later** (owner's yes, 2026-12-22). Its two rules are borders under the
     alerts and the sun block, not the blocks' top border; the first
     restatement said it drew none, so it was left out on 2026-12-20. They
     read 24.5 above and 22 below; now 7.5 px of padding under each block's
     words, then 13.63 under the alerts' rule (20 to the sun's icon, as the
     other layouts' 15.63) and 14 under the sun's (20 to the words of both
     columns). With no sun block the alerts' reads 19.63. Measured in
     Chromium at 950, 1000, 1200 and 1279 px on the bundle of 2026-12-22
     04:18Z; every other gap identical to master's at 320-1280.
   - **Under the sun's sentence, 14 is to its words**: on one line its icon
     hangs 1.63 px below them (12.37 to the rule), on every layout, as an
     alert's mark does.
   - **The Week reads 22 with a "Thu", "Fri" or "Wed" picked and 23 with
     the other days**: the ruler reads glyph heights in whole pixels (10 px
     with an ascender, 9 without), as on 2026-12-18 (18.5 / 19.5). Its CSS
     moves by the same 3.5 as every other headline.
   - **Measured** in Chromium with the page's fonts at 320, 390, 720, 1000
     and 1280 px, 390 at 3x and 1280 at 2x, both tabs, the Briefing,
     Phase, Charts and Pattern open: every place within 0.25 px at 390 and
     0.5 elsewhere, but the Week (above), the tablet's 18 px Wind reading
     (22.5, the ruler's step, 19.0 against 18.5 before) and the alert's
     clock at 720. Every other gap identical to master's at every width,
     the tabs box's height too. Not checked in WebKit: the owner's
     settings were read on the iPhone, whose "today" figures sat about
     0.5 px off Chromium's.

## The card spacing (2026-12-18)

   **Superseded in its numbers on 2026-12-20 (the section above); the
   method, the exclusions and the wide-layout notes below still hold.**

   **Since 2026-12-18 every card on both tabs and every layout is spaced
   by one set of painted gaps** (owner's call: preset A, "Evened", of the
   artifact "Nado Waves mock: spacing", which showed the page of that
   morning's bundle with a slider a gap; "wide layouts included"). Painted
   pixels, as the owner measures: ink to ink and ink to edge, descenders
   left out.

   | Gap | Before (390 px) | Now |
   |---|---|---|
   | Card's edge to its first ink | 16.5 (17 Week, 18.5 Charts) | 16 |
   | Last ink or box to the card's edge | 18.5 under a box, 11 Forecast Wind, 8 Week, 18.4 under a shut Phase, 20 under an open Charts | 17.5 |
   | Title to headline | 18-19 (15.6 Week's dates) | 18.5 |
   | Headline to first box | 17.7-21.7 | 18.5 |
   | Box to box | 18 Swell, 12 Wind | 17.5 |
   | Either side of a rule | 17.5 above, 16.6 below | 17.5 |
   | Inside a box: edge to title, title to first line, last line to edge | 12, 12-12.6 (Pattern 18.6), 10.3-13 | 12, 12, 12 |

   Left as they were: the page's top line to the first card, the space
   between cards, the cards' and boxes' sides, the headline's own lines,
   the Swell tray, the Briefing. Every box keeps 6.5 px under it, so a
   card's last box sits 17.5 from its edge and the next box's margin sets
   the gap between two.

   - **Measured to the words and edges.** The countdown ring in a title
     row's pills, the swell headline's sparkline and the Offshore box's
     signal mark hang beside the words and are left out: the ring drains,
     and the sparkline's peak moves with the data (LIVE's sat 2.4 px over
     the range that morning, Forecast's 0.8). The mock's ruler counted them,
     which read LIVE's title rows 1 px apart from Forecast's; counted to the
     words, the two tabs are one rule.
   - **The Wind and Tide reading grows with its card** (18 px at 320 and
     on a tablet, 21.4 at 390, 24 on a wide layout): its margins take back
     the line box's .24 em over the ink and .29 em under the baseline, zero
     at 21.4, so the gaps either side hold at every size.
   - **The Phase fold shut** ends on "Phase", whose words sit higher in
     the 24 px row than the Charts title does: the row gives back .875 px
     under them and the fold's gap puts it back, so the open fold, and its
     slide, are unchanged. **The Charts card open** ends on "+ Add a chart":
     its foot gives back 2.5 px, the button's size kept.
   - **Wide layouts**: the break columns stand where the phone's tabs box
     does, so 18.5 under the headline's last ink, 17.5 from the columns'
     last plate to the Offshore box, and 17.5 from the box, or the columns,
     to the card's edge (a map's 11 px margin no longer trails the column);
     the Buoys card's title 18.5 over its columns, its last line 17.5 over
     its foot.
   - **Superseded**: the Offshore box's rhythm (2026-11-28), the wide
     headline's (2026-11-28), the Forecast Swell card's margin for a line
     with no descender (2026-11-27) and the Tide card's per-tab gap under
     the reading (2026-12-03).
   - **Measured** in Chromium with the page's own fonts, on the bundle of
     2026-12-18 05:29Z with the clock pinned, at 320, 390, 720, 1000 and
     1280 px, 390 at 3x and 1280 at 2x; each break tab, the tray, Charts,
     Phase and Briefing open, and an Offshore swell put in by hand (none
     was on its way). At 390, 1x and 3x, all 480 readings within 0.25 px;
     at every other width within 0.5 but Wind's "Calm" on a tablet, 19.0
     (the ruler reads glyph heights in whole pixels; Tide's "2.5 ft" reads
     18.0 on the same rule). Nothing outside the cards moved: the Briefing's
     gaps, the tray's and the boxes' insides, the foot.
   - **Not checked in WebKit by a session.** The owner's iPhone is the
     check.

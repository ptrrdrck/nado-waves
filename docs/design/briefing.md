_Read before touching the Briefing: its line, changes, swell / tides / conditions / water quality blocks, its record._

# The Briefing

Moved verbatim from CLAUDE.md on 2026-11-14 (the context-reduction
restructure); CLAUDE.md keeps the one-line rule and points here.

## The Briefing

   **The Briefing** (owner's request, 2026-10-16; reshaped 2026-10-17 and
   again 2026-10-22; `forecast/briefing.py`): a short read in a fold on the
   BACKDROP above the LIVE cards, not a card, closed until opened (open, as
   tall as the screen has room for since 2026-12-24, at most half of it until
   then ("The tray", below), scrolling inside itself, its scroll carrying on to
   the page at either end — a swipe down at its top reaches the page so
   pull-to-refresh works from inside it, one up at its bottom scrolls on
   down the page; owner's requests, 2026-10-23 and -24; and a redraw keeps
   the reader's place in it, `BRIEF_SCROLL`, owner's request, 2026-10-24).
   Open, it reaches across the 18 px gap above the Swell card to that
   card's top edge, and while more lies below, its last 44 px fade out
   there, a hint that it scrolls (cleared at the end of its scroll,
   `briefEdges`); it takes that gap back, so the cards sit where they did.
   It slides open and shut (`slideBrief`; owner's settings 2026-10-31, from
   a mock): 240 ms, a quick start and a soft stop, its contents fading in
   place (they rose a third of its height as they faded until 2026-11-01,
   the owner's call), growing and shrinking from its bottom
   edge only. Nothing in it is ever drawn nearer the line than its first
   line's ink at rest, sliding OR scrolled (owner's reports, same day): its
   own top edge is a clip `--brief-ink` into its contents, 23 px below the
   line's text with or without an alert, measured in painted pixels frozen
   mid-close and scrolled 0–35 px. No slide under reduced motion or on a
   wide screen.

## The tray, and how tall the open Briefing may be

   Owner's request, 2026-12-24, from a mock with four trays, three marks and
   three heights: taller when open, and a small tray on the Swell card's top
   edge "that shows it can be grabbed and moved up to flick the briefing
   closed (it can also be tapped to close it)". The owner's picks: the TAB,
   TWO EVEN LINES (22 px), FULL.

   *Full* is the fold's own height where it fits. Where it does not, it stops
   so that the tray and the first card's title row (`--brief-peek`, 48 px)
   stay on the screen: 100svh less what stands above the fold
   (`--brief-from`, `fitBriefRoom`), the cards' extra 8 px (`--brief-lift`)
   and the safe area. Never under the old half screen, which a phone held
   sideways still gets, and the whole rule where svh is unknown. Measured on
   the day's Briefing (596 px, the water quality map in it): the fold went
   from 348 to 468 px at 393 x 660, 378 to 528 at 393 x 720 and 444 to all
   596 at 393 x 852. `--brief-from` is read from the page's own top, not the
   screen's, because the page beside the one in view is held off its place,
   and never mid-slide: a height worked out from a line still growing put the
   tray under the screen's edge.

   *The tray* (`#brief-tray`, `wireBriefTray`) is a button, 150 x 43 px to the
   finger round a tab 84 x 20 px. It grows and sinks on the fold's own slide
   when the line opens or shuts it. Under a finger the cards move by a
   transform alone and slide OVER the fold, which is neither laid out nor
   painted while it is down; the fold is closed for real, and the transform
   dropped, in one frame at the end (`BRIEF_LANDING`: nothing slides twice).
   A flick over 180 px a second closes it, or a third of the way; less falls
   back; a pull down gives 14 px. Let go, the cards run on from the finger's
   speed on a critically damped spring worked out beforehand and handed to the
   browser as an animation: moved by the script frame by frame, as in the
   mock, it fell to 11-43 frames a second at a quarter of the speed. Scrolled
   down the page, the cards stay where they are and the page is scrolled to
   suit. The touch is the tray's alone: not the page's scroll, not the swipe
   to Forecast, and no click after it (closed at once, that click landed on
   the line now under the finger and opened it again). A redraw, or a tap on
   the line, ends a drag first (`endBriefTray`). From the keyboard it closes
   and hands the focus to the line's button. Not on the wide layouts.

   Checked in Chromium with simulated touch, 320 x 568 to 430 x 932, a phone
   sideways and a tablet: every way of closing, falling back, a redraw and a
   second touch in the middle, scrolled pages, reduced motion, a mouse, the
   keyboard. At 393 x 720 the drag runs at 60 frames a second, the cards at
   most 20 px behind the finger, and at a quarter of the speed about
   60, at most 30 px behind; let go, 59 and 53-55 (the line's own slide there,
   41-49). NOT tried on an iPhone.

   *The way open by a finger* (owner's request, 2026-12-24: "open the Briefing
   with a downward swipe ... anywhere between the bottom edge of the briefing
   line text to the top edge of the swell card title text line";
   `wireBriefPull`). An empty strip the cards' width, from the foot of the
   line's text (y 102.5 at the top of the page) to the top of "SWELL" (144),
   41.5 px. The fold is opened at once under the cards, which are held where
   they stood, and from there it is the tray's drag the other way round: the
   same flick (180 px a second, or a third of the way), the same spring. Let
   go too soon, it falls back, nothing is kept and the update stays unread.
   Up from the strip is still the page's scroll and sideways the swipe to
   Forecast: the first move settles which, and only a downward one is taken
   from the browser (no `touch-action`, which has no "down only" in Safari).
   A tap goes through to what is under it, so the line's reach below it and
   the pills work as before. Scrolled, the page stays put. The alert's
   triangle fades in place on the line; its copies do not fly, as the cards
   still cover the lines they fly to. Measured with simulated touch at 393 x
   720: 60 frames a second under the finger and after it, the cards within 27
   px of it; at a quarter of the speed 37 to 58, with one frame of 133 ms as
   the first pull lays the fold out. Not measured on WebKit.

   *Its join to the card* (owner's report, 2026-12-24: "detached from the
   swell card by a pixel or so, also causing a hairline at its base"). Its
   edge was drawn to the top of the card's line, 0.46 px above the line's
   middle wherever the card stood, and its fill was cut level with the
   line's foot. The edge now meets the line (0.08 px at most), and the fill
   runs 2 px into the card between the tab's sides, tapered so its corners
   never show there as it sinks. The hairline does not appear in Chromium as
   the page is; the tab set one device pixel up, as WebKit's rounding can,
   shows it before the change and not after. On the Swell card's water the fill
   is water too (2027-01-01; app_surface.md, "The swell lines").

## The Briefing, continued (after the fold-slide paragraph, now in app_surface.md)

   A tapped row's detail that folds out below what it shows scrolls into
   view (`briefReveal`; owner's request, same day, after the South water
   row's line opened out of sight): clear of the fade, or to its new end,
   where the fade clears; smoothly, unless reduced motion.
   Its line
   reads "Briefing surf up, new W offshore" with "9:16 PM" (the day too
   when not today's) APART AT ITS RIGHT END, against the caret, the unread
   dot after it, and no comma before it (owner's request and settings,
   2026-11-02, from a mock: the time's box 6 px from the caret's 32 px tap
   target, never in it, at least 12 px after the changes, `--caret-gap` /
   `--when-gap`; once read the dot goes and the time closes up). **The
   Forecast tab's hour line matches**: "Monday Nov 2 ⌄" (no comma, the caret
   by the date), the time in the date's grey at the right, its ink as far
   from ‹ as LIVE's dot from its caret (17.5 px), the select still over the
   whole row; the date as far from the weekday as the changes from
   "Briefing" (4.91 px). The short weekday now runs to 348 px: "Wednesday
   Dec 30 ⌄ 12:00 AM", the year's widest, needs 224.2 px of a row that
   takes 124. The line says WHAT THE UPDATE CHANGED (owner's copy, 2026-11-01;
   `briefing.changes`, kept with each update as `changes` so the record
   can be filtered by kind), in `SHOWN`'s order, as many as fit on one
   line (`fitBriefLine`, measured, through the pure `briefFit` the wording
   docs run with a character budget): one too long for what is left is
   PASSED OVER for later, shorter ones that fit, and when none fits whole
   the first starts on the line and breaks at its last space that fits,
   never after "now", "at", "new" or "&" unless no other break fits ("new…"
   over "…alert", owner's call, same day), on a bare ellipsis, "Briefing SW
   now SSW…" over "…at 15.4 s building" (owner's request, 2026-11-02,
   after "Briefing …" sat over the whole change); too many, it breaks off
   on an ellipsis CLOSED UP to its comma, "Briefing surf up, SW building,…", and
   the open fold's first line carries the rest on, "…tide height, today's
   tides" (owner's design and calls, 2026-11-02, replacing "+N";
   `fillBriefCont`), level with the changes (measured), there only when
   the line broke off and the fold is open (always, wide, while needed),
   outside the scrolling body, whose top-edge clip would cut it, its text
   one line below the line's as a wrapped line's, and the first ink below
   it as far as below the line without it (22.87 px at 390, measured). It
   comes and goes on the fold's own slide (`slideBriefCont`), and a tap
   on it shuts the fold as the line does. CLOSED, the line takes taps from
   around it (owner's request, same day, after missing it below): an
   empty `::after` 8 px up and 14 px down into the 18 px gaps and out to
   the cards' edges, 46 px tall, pixels unchanged (checked at 320 and
   393), off while open — new alert / alert
   extended / shortened / ended, quality status (any break's, said once),
   buoy dark / back, surf up / down, new SW, SW dropped, SW now 14.3 s /
   now WSW / now WSW at 14.3 s, SW building, new W offshore, NW offshore
   passed / now 12–14 s / peaking, today's tides, tide height; a wind sea's
   the same with "wind sea" after its point, new SW wind sea, SW wind sea
   dropped / now WSW at 5.0 s / building, and SW now wind sea, W wind sea
   now swell (`swell.sea`). **ONE
   PHRASE PER THING THAT CHANGED** (owner's requests and choices,
   2026-11-02; `briefChanges`): the changes grouped by what each is about,
   then each thing's pair said as one — a train's shift and new status,
   "SSW now SW holding" (the status is read on the train's own band, which
   moves with it: together on 70 of 159 shifts, 25 Oct–2 Nov), joined by
   the pair's `train` tag, else on older lines by the status at the
   shift's new point and period; an offshore swell's band and trend, "W
   offshore now 12–14 s peaking"; an alert ending as another of its
   HAZARD starts (the event less its level word), "alert eased" / "alert
   raised" by Warning > Watch, Advisory > Statement, "alert changed"
   between a Watch and an Advisory, every other alert "new alert" / "alert
   ended" since several can be in force. Then alike changes share their
   words by "&", "SW & WSW dropped", "new WSW & SW", "SW & W holding" (a
   comma ran them into the line's own list). Never two things in one
   phrase: "surf up, SW building" stays two (nothing measures that one
   drove the other), and "SW dropped, new SSW" stays two however close
   (`SHIFT_STEPS` decides a shift). Replayed over the record, 16 of 376
   announced lines changed. **A wind sea's own** (owner's calls, 2026-12-02,
   item 37; `_TRAIN` read no wind-sea line until then, so one new, dropped
   or moved was never named, and "SW & W dropped" was said at 13:39 PST on
   1 Dec of two swells the wind had taken up): a wind sea is a train like a
   swell, its changes the same kinds tagged `sea` ("driven" / "let go"),
   said with "wind sea" after its point, driven or let go alike (the
   italic on its own line says which). It pairs with a wind sea on its
   point, else one point and one of 46232's own bands away
   (`BANDS_46232_HZ`: 0.01 Hz apart above 0.1 Hz, where `SHIFT_HZ` admits no
   move but the same period); a swell and a wind sea pair only on the same
   point and period, one train whose tag came or went (`swell.sea`,
   announced: "SW & W now wind sea", "W wind sea now swell", with its status
   "W wind sea now swell fading"). A let-go flip that comes with a shift is
   kept as `swell.driven` beside it, the shift said and the flip not, as a
   flip alone is quiet. Never a wind sea and a swell in one phrase: "new SW
   wind sea, new SW". Replayed over the record to 2 Dec 06:18Z, 26 of 1,483
   announced lines changed and none moved between announced and quiet (each
   was announced for something else); 1 Dec PST 61 dots of 69 kept, as
   before. **Only those
   are an update** (owner's call, same day): any other change to the words
   — an offshore line's due time, a new sample, the county's lift time
   set, moved or cleared under a status that held (`water.lift`, added
   2026-11-20 when "Advisory until 5 PM Thu" came and went at 00:38Z and
   01:07Z and the record named it `water.other`; quiet, the owner's call),
   the range only widening, the turns' times, a reordering, a wind sea on
   the same point and period let go of or driven again (`swell.driven`,
   added 2026-12-01 when 46086's 11–14 m/s sat on the wave-age line for a
   6.7 s SW sea and the label flipped at 18:38Z, 18:49Z and 19:09Z, read as
   `swell.other`; quiet, the owner's call: announced, it would set the dot
   each collection), the same trains in the page's new words
   (`swell.wording`, added 2026-12-02 when a let-go sea's "(no longer
   driven)" became "(no longer driven by the offshore wind)": the next kept
   line would have read `swell.other`; both wordings are read, the record
   never rewritten) — is kept in the record with
   `announced` false under the last announced update's key, time and words
   (`said`, what the page's line reads), and the fold shows the new words
   as it shows the conditions. Over the record from 25 Oct to 1 Nov, 10 of
   274 would have been quiet. "updated" is the first, one built without
   its words, or one kept before the line named changes. A train is
   paired across updates on its point, else one point and one 46232 bin
   away (`SHIFT_STEPS`, `SHIFT_HZ`: nothing follows a train between
   spectra, so anything further is one dropped and one new). It names no
   condition, with the
   provenance pills' green `.status` dot while that
   update is unopened on this device (`BRIEF_SEEN` in localStorage, through
   the gate's `stored`/`store`); opening the fold, or an update drawn into
   an open one, removes it. **Built every collection; UPDATED only when its
   alert, swell, tide or water quality words change** (owner's call, 2026-10-22, replacing the
   Morning / Midday issues): the build renders the page's own words
   (`briefingwording.render_issue`, Node) and `briefing.settle` compares the
   swell and tide lines with the newest kept line's, so a change below the
   page's precision is no update. **It updates most hours, and that is the
   owner's call** (2026-10-22): over the week to then the swell sentence
   alone changed on 139 of 170 hours (82%) — the floor/ceil range flips when
   any break crosses a whole foot, and the lead period hops between the
   buoy's bins (13.3 → 14.3 s), so whole seconds change nothing. 3-hour
   medians gave 45%, 6-hour 24%; the owner kept every hour's own numbers so
   the words always match the cards. The conditions refresh every build
   without one; the page redraws on a new `built_utc` and moves the time and dot only
   on a new `key`. **NWS's coast and ocean alerts come first** (owner's
   request and calls, 2026-10-24; `forecast.alerts`, archived by
   `collector/nwsalerts.py` → `data/alerts/`): a line each while one is in
   force at the build, then **one issued that starts later**, "High Surf
   Advisory from 1 PM Wed until 4 AM Fri" (owner's call, 2026-11-25, after
   the 25 Nov High Surf Advisory, sent 1:51 AM for 1 PM, read as missing at
   8:47 AM; `alerts.upcoming`: sent by the build, onset after it, not
   replaced or ended before it; an event in force keeps its one line). LIVE
   only: a Forecast hour shows what is in force over that hour. Issued, it
   is "new alert"; when it starts its words lose the "from" and the change
   is `alert.started`, kept and not announced. Each reads "Coastal Flood
   Warning until 2 PM Sun" (always the
   weekday, so midnight is no update; "in effect" with no NWS end), an ink
   triangle, the event linking to NWS's showsigwx page as the owner's link
   has it, a grey NWS tag, and tapped, when NWS issued it and last moved its
   end (below; NWS's own `headline` until 2026-12-30) — the event's name
   escaped, and exempt from the page's vocabulary test because "Rip Current
   Statement" is NWS's name; the fold's first line -- an alert, else the
   swell headline -- as far under the Briefing's line as the Forecast tab's
   under its date, ink to ink, in every layout (owner's requests,
   2026-10-30 and -31: the fold body's own top padding, so it holds
   whatever comes first). Every alert line wraps 6 px short of its box,
   on BOTH tabs (`.alert-line` padding-right; owner's reports, 2026-11-02):
   at 393 px "… until 6 PM Mon NWS" needs ~313 px of a 311 px column, and
   Safari measured it a few px narrower than it drew it, kept it on one
   line and drew the NWS tag ~2 px past the box (unseen on the Forecast
   tab, cut by the open Briefing's clip). The margin made it wrap on the
   iPhone. A width cap (min-width 0, max-width 100%) tried in its place
   changed nothing there — the screenshot that seemed to prove it showed
   the margin, still loaded in an open tab (the page's HTML reloads only
   with the tab; its data refreshes) — and was taken out. No WebKit runs
   in a session: the owner's iPhone is the check, after a reload. Coast and ocean only (owner's choice): every
   alert for PZZ750, and CAZ043's events in `COASTAL_EVENTS`, never heat,
   fire weather or wind on land, never a Test. In force is NWS's own times:
   onset (never before `sent`) to `ends` (`expires` without one); a later
   alert that references it, or the next version of its VTEC event
   (office, phenomenon, significance, number) for CAZ043 or PZZ750, takes
   over from its `sent`, and a Cancel or an all-CAN/EXP/UPG VTEC alert ends
   it and is never shown. The VTEC chain was added 2026-11-25 (owner's
   request): NWS re-sends an event as a fresh "Alert" naming no earlier
   version, so the 20 Nov Coastal Flood Watch's first version ran to its
   own end after the upgrade (a Cancel naming only the newest) and read in
   force beside the Warning for 57 h, and the 14 Nov Coastal Flood Advisory
   outlived its CAN (an "Alert" naming nothing) by 1 h 19 min. Replayed
   hour by hour over the archive, those are the only two changes. Never
   `expires` as an end: 22 of 97 next versions were sent after the one
   before had expired, up to 5.7 h later, while the event ran on. One line an event.
   **Tapped, a line says when NWS issued the alert and last moved its end**
   (owner's report and wording, 2026-12-30: the High Surf Advisory extended
   on 30 Dec read "issued December 30", as a new one): "Extended by NWS Dec
   30, 1:11 PM. First issued Dec 25, 12:18 PM.", or "Issued by NWS Dec 30,
   1:11 PM." Never the alert's name or its end, both in the line above
   (owner's call). It was NWS's CAP `headline`, which says "issued" and the
   send time on every version: 215 of 215 kept to then, of which 23 were
   new, 187 routine re-sends and 5 extensions. `alerts.histories` reads each
   VTEC event's own actions instead (all 23 events begin at a NEW; the end
   moved at the 5 EXT and nowhere else), a version's history as of that
   version, so a past Forecast hour says what stood then, and a re-send
   changes nothing. "Shortened" is read off the end coming earlier; none is
   on record. What the archive missed is left out: no first issue without
   the version that began it ("Updated by NWS …", the send time), no time
   for a moved end whose EXT is not there. Event numbers start again each
   January, so a run ends when the event does. Turned down: NWS's
   `NWSheadline` ("… NOW IN EFFECT UNTIL 4 PM PST SATURDAY…"), all capitals,
   often several alerts in one, and no word of when.
   An alert that starts, moves its end or ends is an update (its words enter
   `update_words` first). **The Forecast tab shows them too**, above the
   Swell card on the backdrop (`#fc-alerts`, `fcAlerts`), every version in
   force from the hour shown to the next one the picker offers, "from …"
   when it starts after that hour, from `alerts.json` (48 h back, as NWS had
   it by the build, `forecast.alerts`, each collection). On a phone and
   the stack they fold under a triangle on the hour's line, before the
   weekday (`#fc-alert-toggle`, `fcAlertsFolded`; owner's request,
   2026-11-23): shown only while an alert is in force over the hour, shut
   at start, kept open or shut from hour to hour, sliding out where the
   lines sat by `slideFolds` (the Briefing's 240 ms). Its left edge is on
   the lines' triangles and the weekday on their words, so the row takes
   24 px more and the short weekday comes in at 372 px, not 348. The
   tablet and the console keep the lines. **The triangles hand over**
   (owner's request, 2026-12-02): opening, the hour's triangle fades out
   moving down to the first line's triangle while its width (and its gap)
   eases to nothing, so the weekday slides left to where it sits with no
   alert, and each line's triangle fades in moving down from the hour
   line's height, all in the fold's 240 ms and `FOLD_SLIDE` easing
   (`swapAlertTri`). On a phone and the stack the line's triangle is a
   button ("Hide NWS alerts", `aria-controls`, `aria-expanded`); a tap on
   any line's triangle shuts the fold and plays it back, the hour's
   triangle returning and the weekday easing right; a tap on the rest of
   the line, or the NWS tag, still shows or hides its history. `.alerting`
   (the short weekday at 372 px) is dropped when the collapse ends and
   added before the expansion starts, so the label switch is at a moment
   the triangle takes no width: the weekday's x never jumps, and the
   finished row equals the no-alert row (x 29 px at 360 and 393 px,
   measured). Only the label's length changes there, at 349-372 px. A tap
   mid-move reverses it, as the fold does; reduced motion, or no
   `Element.animate`, swaps at once; focus goes to the triangle that
   appears; a redraw while open (the hour changes) leaves the hour's
   triangle gone. The fold's clip (`#fc-alerts.fold-moving`) is open at the
   top for the triangles' travel. **LIVE's Briefing does the same** (owner's request
   and calls, 2026-12-02), with one difference: the whole Briefing line
   still opens and shuts the fold wherever it is tapped, so its triangle
   is a mark, not a control, and the alert lines' triangles stay marks
   too. While an alert is in force and the fold is shut, on a phone and a
   tablet (the wide layouts are always open, with no caret), NWS's
   triangle stands before "Briefing", its left edge on the alert lines'
   triangles and "Briefing" on their words (18 px and the line's 6 px
   gap; owner's call A). Opening, it fades out moving down while its width
   eases away and "Briefing" slides left (owner's call B), and a copy of
   it fades in moving down onto each alert line; shutting, reversed
   (`swapBriefTri`, `BRIEF_SLIDE`). The copy is drawn over the page
   (`.brief-tri-fly`): the fold clips anything above its first line's ink
   (2026-10-31) and that rule stands. The line is fitted
   (`fitBriefLine`) once, as it will end, before anything moves, never on
   a frame of the move, so the changes it holds and the line carried on
   never change mid-slide; shut with the triangle it holds fewer ("new
   alert,…" at 360 px where "new alert, surf up,…" open). Measured at 360
   and 393 px: "Briefing" at x 53 shut, 29 open, the no-alert row's;
   nothing overflows; a reversal, a redraw and reduced motion end in the
   right state. **Every triangle on its capitals** (owner's report,
   2026-12-03), measured in painted pixels at 4x, ink centre against the
   capital beside it: the plain triangle's 2 px top margin sat it 0.9 px
   high (LIVE's alert lines, the Forecast tablet and console), while the
   folded Forecast's close button centred it 1 px lower, which looked
   right; the hour's and the Briefing line's, centred in their box, read
   0.9 px low, a triangle's ink reaching 2.75 px under the baseline and 1
   px over the capitals. Now `.alert-tri` is 3 px down, the close button
   no longer centres it, and the two line triangles sit 1 px up: all seven
   lines within 0.12 px. The hand-over measures triangle to triangle, not
   button to button. The archive is
   every alert the active listing returns for CAZ043 and PZZ750, and every
   one NWS's recent listing (`/alerts?zone=…`, its last seven days, page by
   page to `MAX_PAGES`) returns, each its
   own `/alerts/{id}` document byte for byte, written once by its id
   (`data/alerts/YYYY/<oid>.json`); one gone from the recent listing
   before a collection saw it is a gap. The recent listing was added
   2026-11-25 (owner's call): the upgrade that ended the 22 Nov Coastal
   Flood Watch was never archived, so the Watch read in force beside the
   Warning to its old end, 26 Nov 1 PM; an ending alert can come and go
   from the active listing between collections. Never inferred from a
   Warning of the same hazard: that is a guess, the recent listing is NWS's
   own record. api.weather.gov is denied from a session: built on
   the API's documented shape, unverified against a live alert until the
   first one lands. Three blocks, apart by the cards' fold rule (owner's call,
   2026-10-23, replacing Origin's dot) — Swell, Tides, then Conditions (the
   tide moved above the conditions, owner's call, same day; described below
   in their earlier order), every number that says something in
   ink and heavier, the metric in brackets grey (`briefNum`): **Swell** (owner's
   wording and calls, 2026-10-23), TWO SOURCES never matched to each other.
   Each swell sentence a line of its own, 6 px apart, the beach's compass
   points in ink like the numbers (owner's request, same day). The beach
   (owner's choices, same day) is a HEADLINE: the range at 27 px, "3–4 ft
   (0.9–1.2 m)" (the three cards' breaking heights, lowest floored and
   highest ceiled to whole feet, at least a foot apart, FROM EACH HEIGHT AS
   ITS CARD SHOWS IT, to the tenth of a foot — `feetRange`, owner's call,
   2026-11-05, after "3–5 ft" over cards that never passed 4.0 (11:18 PM,
   4 Nov: 2.999 / 3.809 / 4.022 ft, shown 3.0 / 3.8 / 4.0, read "2–5 ft",
   now "3–4"); over the record to 5 Nov it changes 62 of 568
   ranges, each a break within 0.05 ft of a whole foot; the week strip's
   cells the same; **the highest to the NEAREST foot since 2026-12-19, a
   "+" after it when that rounded it down**, below), the biggest
   breaking height each hour over 24 h a sparkline beside it (`beach_spark`,
   `swell.spark`, kept out of the record by `unsparked`); then A LINE A
   TRAIN, "SSW at 13.3 s · building" (its words "SSW at 13.3 s, building."),
   no trend mark: every swell train at ANY of the three breaks at ≥ HALF
   the biggest one's height, biggest first (owner's call, same day, after
   the WSW sea leading Center and South went unsaid because North, the
   biggest break, held only an SSW train; `MIX_SHARE` 0.5 of height; never
   local chop, unless nothing else exists; WIND SEA since 2026-11-08, said
   "NW wind sea at 4.5 s, building." (owner's call, when the label became
   the wind's: below, and BRIEFING §51), **ONE LINE A
   TRAIN AT 46232** (owner's call, 2026-10-24, replacing one a compass
   point, which listed one W swell twice, W 9.1 s at South and WSW 9.9 s at
   Center, either side of the 258.75° boundary): each carried row's
   `buoy_train` (now.py, `forecast.trainmatch.buoy_train`) is the buoy
   train holding its peak period, and of a band the buoy divided by
   direction the one holding its heading, else the nearest; trains of one
   buoy train are one line, the biggest's words. MEASURED first
   (`python -m forecast.trainmatch`, owner's condition): periods alone
   joined two buoy trains on 24% of its joins over the archive, nearly all
   a band the buoy divides by direction, and was rejected; in a known-answer
   control the shipped rule is wrong on 6.1% of joins of swells ≥ 3 s apart
   (17 of 18 a 15 s SSW + 12 s from 250–270° the buoy itself reads as one
   train, §40) and 25% at 1–2 s, catching 97% of duplicates where the
   compass point was wrong on 34% and caught 46%; pairs with a train no
   swell carries ⅔ of are counted, not scored. **Since 2026-11-03 a row's
   `buoy_train` is the buoy train that CARRIED MOST OF IT** (`Train.buoy`,
   set by `nearshore.carry`; owner's decision, BRIEFING §49), a row two
   buoy trains carried being divided first (below, "The leading wave
   train"); the peak-period rule is the fallback for a row with no such
   credit, and None is a buoy train under the buoy's own floors.
   **Since 2026-11-28 it is ONE LINE A SWELL, not a buoy train** (owner's
   call, docs/handoff.md item 30; `briefing.same_swell`, `LINE_PERIOD_RATIO`
   1.25, `LINE_HEADING_DEG` 45): a row is left unsaid only when a line
   already said peaks within ×1.25 of its period AND is the same buoy train
   or within 45° of its heading -- the buoy train keeping one swell through
   two windows one line, the period parting two swells one buoy train's
   credit holds. At 28 Nov 03Z (Forecast run of 27 Nov 15:33Z) Center's one
   row peaked at 19.0 s but was credited to the 12.7 s buoy train, so one
   line a buoy train said "W at 19.0 s" twice and never South's 12.7 s
   swell; it now reads W at 19.0 s and W at 12.7 s, two lines (owner's
   pick). A line's words are its row's peak, so what a line says is the
   swell holding the row's peak bin. MEASURED first (`python -m
   forecast.trainmatch --lines`, owner's condition; each headline scored
   whole: a swell unsaid, said twice, or neither): in the known-answer
   control (1,140 trials) right 61.9% -> 75.0%, a swell unsaid 37.5% ->
   24.0%, said twice 1.1% -> 1.4%, one swell kept to one line 99.2% ->
   98.3%; ×1.12 hid fewer (13.3%) but said a clean swell twice 7.5% of the
   time, and keying rows by their peak bin's buoy train fixed 03Z's pattern
   and nothing else (unsaid 37.2%: the hidden swells are ones the buoy
   merged). Two swells 1-2 s apart still mostly go unsaid (52-65%). Over the
   archive, against the buoy's own split, one buoy train takes two lines on
   25.8% of hours (1.0% before), lines 1.65 -> 1.91 an hour: mostly one buoy
   train at two breaks peaking 25-50% apart, one swell or two, which nothing
   here can say. Each its row's
   OFFSHORE heading (the larger direction of a two-direction train, never
   its 5 m one) and period, and ITS OWN STATUS (owner's call, same day):
   its band at 46232 -- the bins it holds in the newest spectrum and the
   offshore headings holding 90% of what it carries to the break
   (`Train.held`, `nearshore.HELD_SHARE`; now.json trains' `band_hz` /
   `held_deg`) -- as energy over a trailing 3 h (`train_trend`, `trend_word`;
   a bin MEM cannot represent read as the chain reads it, by NDBC's Fourier
   form, `band_energy` / `fourier_sector`, since 2026-10-27: dropping the
   band left 9 of 225 lines with no status, and 16.7% of 46232's spectra
   hold such a bin):
   building ≥ +25% on 3 h before, fading ≤ −25%, peaking when the day's
   highest came within 3 h, else holding. Nothing follows a train between
   spectra, so it is the band's energy at the buoy, not the train's at the
   break; how often each word fires is NOT measured yet (the beach-wide
   trend it replaced was: holding 67%, peaking 16%, building 11%, fading 4%).
   Metric in brackets by the units rule. Offshore, each 46047 west / north-west swell: FOUND by a
   ×3 rise (§43's three bands plus 8–10 s, owner's request, whose lag was
   not checked until 2026-12-31, below) in the last 72 h, its bands the newest rise and each
   LONGER band's newest rise before it within 24 h (`disperse`: long periods
   lead), and SAID only while a band of it is still to reach the breaks
   (owner's calls, 2026-10-24, replacing "arriving since", which read as
   arriving at the beach): the band due next (`next_band`), the next once
   that band's window at the breaks — due at 46232 plus the slowest leg —
   has passed, and nothing after the last, when the swell is the headline's
   to show or not at all; or sooner, once its sector's 8–17 s energy falls
   under a third of its peak since it began. Its energy is
   `briefing.offshore_energy`'s: a bin MEM cannot represent is read by
   Fourier, as the train status reads it (owner's call, 2026-11-10, for
   consistency; `upstreamlag.band_energy` still drops the whole reading,
   for §43's report). Replayed, it changed 8 of 670 builds since 24 Oct,
   each only its trend word. In plain words with no
   ink, each OPENING ON ITS POINT, no "first", and saying "offshore" on its
   trend, which is Tanner Bank's own (owner's calls, same day, replacing an
   "offshore" tag, which had replaced an "Offshore:" line), with a grey
   SIGNAL MARK in the margin — a dot, the origin, sending two arcs — turned
   to the swell's direction of TRAVEL, its sector's middle plus 180°
   (`briefSignal`): "W 10–12 s, building offshore; due at Point Loma South
   around 1:33 PM, and at the breaks 39–53 min later." The due time is
   computed, never a measured arrival (§43), and the trend is Tanner Bank's
   NOW: building ≥ +25% on 3 h before, fading under half its peak, else
   peaking. Hourly over the 60 days to 24 Oct a line showed on 19% of hours
   (the first band's window alone would have given 10%; with "arriving
   since" it was 91%), a swell caught a median 3.1 h before its first
   band's window. SW at Tanner Bank is never said (owner's call): it is not
   upstream of the breaks for a south swell. **Measured 2026-12-10, owner's
   question** (46047 08-13 to 12-10): south (170–230°) reaches 46232 −1.0,
   +2.5 and +0.5 h after 46047 (10–12 / 12–14 / 14–17 s; 90% from −3.0 to
   +6.0), against 2.5–1.8 h by deep water, so with the 25–60 min leg a
   south line would lead the breaks by an hour or two at best, often none,
   and 46232 already shows it. 230–250° was put to §43's test, criteria set
   before the run (prediction inside the 90% interval AND lag above the
   south control's, on 2 of 3 bands, under each of three anchor sectors at
   46232, since none is given): **failed** — 2/3 with 46232's westerly half
   (240–330°), 0/3 with its south (160–240°), 1/3 with 200–280°. And it is
   not its own swell at 46047: its smoothed, trend-removed log energy
   correlates 0.84–0.89 with the west sector's, so where it times at all it
   is the west line's swell again. Not added. **North-west's due time is
   its earliest, "from around"** (owner's pick of two, 2026-12-10, over
   leaving it): the straight path is the shortest and NW swell reaches 46232
   only round the islands; docs/upstream_lag.md §3b's joint fit puts NW
   12–14 s at +7.0 h (90% +4.5 to +10.5) against deep water's +4.3. West's
   "around" stands (inside on all three bands). Not a measured lag on
   screen: the interval is too wide to earn one. **8–10 s measured
   2026-12-31** (140 days, twice: every hour, and without the hours the
   wind could have been driving it; rule committed before the run;
   docs/upstream_lag.md §3c, BRIEFING §43): west holds, north-west is
   unresolved, both by one half-hour step, and north-west reads at or under
   the prediction (+3.0 to +6.0 h against +6.2), never late. So **NW at
   8–10 s says "around"** (owner's call, same day); 10 s and longer keep
   "from around" until the re-run at winter's end. A dark 46232 says so and nothing
   else.
   **Conditions**, a LEDGER until 2027-01-01, when its rows became one line
   ("The weather: one line under a symbol", at the end; the rows' rules stay
   here as history) (owner's calls, 2026-10-23): a row each, its name in small caps, an ink arrowhead —
   up, down, or a dash for no change, none with no earlier reading — the
   value, and a sparkline of its recent readings, broken at a missing hour,
   with its window (`briefing.trends`). **WATER is a sentence of its own since
   2026-12-27** ("The water's temperature: a sentence", at the end; what
   follows is its row until then, and still where the reading comes from):
   a Coronado shark-monitoring
   buoy's receiver (owner's call, 2026-10-29; BRIEFING §47;
   `briefing.hub_water_now`, `collector/sharklab.py`): its
   `ambient_temperature` at ~1–2 m, measured to be the water's (+0.6 °C
   against the lab's AquaMeasure sensors on 19,129 pairs, day and night
   alike; −0.4 °C against 46232 at Coronado, Sept–Oct). ONE hub, Center's
   first, South's next, each hub's break read off its own newest fix in
   the water; upright only (tilt < 30°: on land it lies at 77–94° and reads
   the air); ≤ 48 h (`HUB_WATER_FRESH_H`), because the lab loads each UTC
   day the next night, so it is normally yesterday's, which the TAPPED row
   says ("yesterday, 4:58 PM", `briefAgo`) and the row never does (owner's
   call, same day). Else 46232's (≤ 6 h; its standard met is fetched every
   collection by collect-beach-inputs.yml, its one writer since 2026-10-31,
   collect.yml excluding it: on collect.yml's throttled schedule it lapsed
   past 6 h twice on 30–31 Oct while the hubs' water had lapsed too, and
   the row went empty), the fallback only; never a blend, the row's value,
   arrow and sparkline one source's (14 d). With neither current the row
   says "No current reading", and tapped, when each last read
   (`water_last`, owner's call, 2026-10-31) -- never a lapsed value, KNZY's air temperature and humidity (≤ 90 min; the T
   group's tenths, Magnus; 24 h), its PRESSURE (the body's A group, inHg
   as published, hPa in brackets; 3 d; owner's request, same day), and RAIN
   only when the last hour's (the newest routine report's P group) or the
   rolling 24 h's (every routine report's; a SPECI's repeats its hour) is
   above zero, then both, with a bar a Pacific day for 7 d. **Water and air
   are compared 3 h back** (owner's call, measured: the reading before was
   the same on 64% of 46232's half-hours and 32% of KNZY's hours, 3 h back
   22% and 15%), humidity and pressure with the report before; a change
   under half a source's step is steady, humidity compared in the whole
   percent shown (it is computed). A tapped row says when it was read, by
   what, and against when. The record keeps the arrows, never the
   sparklines (`unsparked`): they are the archives' own readings again. **Tides**: the
   Pacific day's predicted turns, "AM low 0.7 ft (0.21 m) at 3:15 AM", with
   the gauge's departure as the card's carry it — DRAWN AS THE DAY'S CURVE
   (owner's choices, 2026-10-23, replacing that day's ledger;
   `briefTideChart`, `tide_story`'s `curve` and `nights`): the same
   prediction at the open coast with the departure every 30 min
   (`TIDE_CURVE_MIN`), Coronado's midnight to midnight and STRICTLY TODAY —
   no next day's turn at the edge — each turn's height by its dot (above a
   high, below a low) and its time on the axis under it — the times packed
   in order as the sun row's are, `briefRow`, each under a 4 px tick at its
   turn (owner's choice, 2026-11-01: close turns printed over each other on
   15 of 48 days at 320 px) — the hours gone and
   their turns grey, the rest ink, now an open dot on the curve alone (no
   line, no word) with a ring rippling out of it — to 3× over 2.6 s as it
   fades, then 2 s of rest (`BRIEF_RING`), none under reduced motion
   (owner's choices, 2026-10-25). A Web Animation counted from the page's
   timeline (`ringNow`, startTime 0), never a CSS animation: the chart is
   redrawn every minute and on every width change, each time a new ring,
   and a CSS one restarted on each even with a clock-set negative delay
   (measured the same day: phase jumps of 1.5–2.5 s, now 0) — nights shaded as the Tide card's charts are — from under
   a top row with the day's sunrise and sunset, each an icon (horizon, half
   sun, arrow up or down; `BRIEF_SUN`) beside its time, set as the turns'
   times are and grey once passed (the shading's own edges,
   `daylight`'s sea horizon at the center break, packed in order by
   `briefRow`) to just above the times, so every height sits on the
   shading (owner's requests, 2026-10-24); drawn at its own width
   (`fitBriefTide`, a ResizeObserver, as the fold opens); tapped,
   "Predicted · NOAA 9410170 · departure +1.5 ft (0.46 m)". The record
   keeps the turns, never the curve (`unsparked`). Each turn's words
   (`briefTideText`) are the ledger's, so the curve was no update.
   **Water quality** (owner's request, 2026-10-30; since 2026-10-31 under
   the water temperature row as ONE water block, and air, humidity,
   pressure and rain a block of their own below it, owner's request;
   `briefing.water_quality_story`, `briefWater`, BRIEFING §48): the County
   of San Diego's Beach & Bay Water Quality Monitoring Program (DEHQ) at
   each break's own station, North EH-060, Center EH-050, South IB-079
   (`collector/beachwater.json`, the owner's), a ledger row each as the
   conditions' on TWO grid lines (owner's calls, 2026-10-30; `briefWaterRow`):
   the status the county has POSTED, Open / Advisory / Warning / Closed: the
   worst of its events in force in the posting report as just read
   (`beachwater.in_force`, `status_of`), else Open. **The event behind it,
   for "until" and "since", is the collector's too** (`beachwater.standing`,
   kept in state.json; owner's report, 2026-12-24: North's Advisory of 23
   Dec, in force, had lost its "since"). The county lists one advisory
   several times with different lift times (407 of 1,536 issues that day);
   North's stood both lifted at 21:08Z and open, and the map's PriorityMax 2
   agreed it was in force. events.csv keeps that and an open row later
   lifted as the same two rows, so the story read it as lifted; only the
   report as just read can say. It stands while any copy does, to the
   latest end. **The map's PriorityMax
   is NOT the legend's id** (owner's report, 2026-10-31: South showed Open
   for a day under an Advisory issued 30 Oct 22:42Z, its PriorityMax 2 read
   as the legend's 2, Open; Closed is 4 in both, which is why it passed); it
   is a cross-check, `PRIORITY_SEEN` {2: Advisory, 4: Closed}, a worse seen
   value winning and any disagreement a workflow warning and a `note` in
   state.json. "until 11 AM Sat" while
   the county's own lift time lies ahead, never a computed one (a General
   Rain Advisory is NOT issued with its end, as was thought until 2027-01-01:
   an end is ahead only while the county hands one posting to the next, by
   about an hour; BRIEFING §48c); then "1,379 copies/100 mL on
   Oct 28", the newest sample's Enterococcus (ddPCR's where the day has both
   methods, `briefing.wq_lead`; named only when not Enterococcus) in ink,
   "<" kept, "=" dropped, its arrowhead in the conditions' arrow column
   against the previous sample of the same parameter and method
   (`briefing.wq_change`): steady within `WQ_STEADY_RATIO` x1.5 either side,
   MEASURED on the archive to 30 Oct (median day-to-day change x1.9 at all
   three; x1.5 calls 30-34% steady, a third each way; the county posts no
   duplicates, so the test's own repeatability is not measured), a "<" a
   change only when its limit is beyond the ratio. **No sparkline** (owner's
   request, 2026-12-24): its samples over 30 days, on a log scale, stood on
   the row's first line from 2026-11-01 to then. Nothing to backfill: the county's site serves samples from 21 May
   2026, when its records begin, and the first collection took them all. A status read more than
   `WQ_FRESH_H` (3 h) ago is not said: "Status not read since …". Tapped:
   "Open since Oct 28, 4:37 PM · Coronado North Beach (EH-060) · sampled
   Oct 28, 6:28 AM: Enterococcus (ddPCR) · County of San Diego DEHQ" (owner's
   wording, same day). Its words are an update. OPEN (2026-11-20, not
   decided): the county hands one advisory to the next by lifting it and
   issuing another at the same minute (all three stations: the 13 Nov
   Advisory lifted 01:00Z and a new one issued 01:00Z, both first seen
   00:35Z), and the line said "until 5 PM Thu" for those 22 minutes though
   the status was not ending; whether a lift time with a same-status
   successor at or before it is said is the owner's call. Not measured
   yet: how soon
   a sample or an advisory reaches the site (each result's `first_seen_utc`
   is in the payload for that).
   **Which advisory is for rain: collected, not yet shown** (owner's
   request, 2027-01-01; BRIEFING §48c). The county says so in the text of its
   events in force, with the day it last rained and when it expects to lift
   it (`beachwater.notices` -> `data/beach_water/notices.csv`, served only
   while the event stands); each rain advisory from its first posting to its
   lift is in `rain.csv` (`rain_spells`, told by its posting at 75-83 stations
   at once), the six since October marked. Both are in state.json (`notices`,
   `rain`), not in the payload: how the page shows it is the owner's call,
   open. Three things for that design. "Status since" reads the newest
   posting, and more rain brings a new one: on 1 Jan it said 7:37 AM of an
   advisory unbroken since 29 Dec, 8:30 AM; `rain.since_utc` is the first. A
   bacterial advisory or a closure can stand under a rain one, as one did in
   five of the six. The expected lift is the county's estimate, its
   own word, and no sample is needed for it.
   **Never told from the sample and the rain**: the newest result under 1,413
   with rain in 72 h caught 13 of 24.
   **A result the county corrects is shown corrected, both kept** (owner's
   request, 2026-12-24; `beachwater.newest_samples`): a new row under the
   same id, as a moved lift time is, where until then the first value stood
   and the change was only counted. Of the 496 samples then archived the
   county had changed two, both of 22 Dec: Center's 4,436 to 3,315, South's
   3,315 to 4,023. A moment before the correction still reads the first
   value, and a past Briefing's record keeps the words it had.
   **THE MAP, since 2026-12-24** (owner's request and design, from a mock in
   four rounds; `wqBlock`, `wqMount`, `wqSays`): the four rows gave way to
   the break folds' own seabed across the whole Briefing, to the cards' edges,
   as tall as its words need (175-217 px). Each station is a PILL saying its
   status, on its own spot, with its name and newest result ("949 · Dec 23")
   beside it. The owner's calls: the Status design of five; Open the status
   dot's green, Closed its red, Advisory a yellow of their strength
   (`#EABF35`, OKLCH .82 .153 90), Warning "the same hues of blue and orange
   like its sign" -- blue `#64BBF1`, orange `#F2832D` as the edge. The orange
   is the hue of the county site's own warning icon (`#FF8000`); the blue is
   ESTIMATED from descriptions of the sign, which has not been seen. No
   outline round the map; the picked pill a thin ink line with the map
   showing in the gap; North's words right of its pill, Center's and South's
   under, Glorietta's over, all left-aligned; Center's pill running right
   from its station (`WQ_FROM_RIGHT` is South's alone), clear of North's.
   The line under the map is the sunrise line's style, in the owner's words:
   "Center is Open, with 949 copies/100 mL on Dec 23, down from 4,436 on
   Dec 22." / "Status since 10:41 AM, sampled at 8:25 AM." / and, small and
   faint, "Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR),
   County of San Diego DEHQ." Since 2027-01-01 no line is open until a station
   is tapped, and "Status since" runs on after the reading (owner's calls);
   until then the most recently updated station's was open at first. The sample's arrowhead is gone: the line says it.
   **The record's words did not change** (`briefWaterText`), so the map was
   no update.
   *Where a station is* is the county's: `beachwater.positions` reads its
   own map's `HomeBlockNew.GetSiteById` once a day into state.json, matched
   by record id AND name, and the payload carries it as `at`
   (`SampleBlock.GetSiteById` answers 0.0, 0.0: not a position). Read
   24 Dec 2026: EH-060 32.685586, -117.194319; EH-050 32.68184, -117.18526;
   IB-079 32.674066, -117.1723; EH-080 32.675214, -117.168181.
   *The picture* is `data/seabed_vector/briefing.json` (`forecast.briefmap`),
   the regional and nearshore vectors cut to the widest view and simplified
   to 3 m: 36 KB, 9.5 KB compressed, one SVG, against the map library and
   420 KB. It is LINES ONLY (owner's pick, 2026-12-24, from the mock "Nado
   Waves mock: water quality map", over Color, which it was until then, and
   Grayscale): `MAP_LOOKS.lines`' land, contours and shoreline, the water one
   colour at every depth, as CSS variables pinned by
   `tests/test_brief_map.py`. It is always so, whatever the maps' own look
   is set to.
   *With no picture or no position* every station's line is listed
   (`.wq-line.listed`): the page as it stands before the first collection
   with positions, or when the file is not fetched. While it is on its way
   the pills stand on plain water.
   *A tap* takes the pill or words nearest where the finger LANDED, within
   22 px (`wqTapped`): a phone's browser moves a tap's click to the nearest
   button, and a tap on Center's mark picked North's words. Checked in
   Chromium with simulated touch, 320 to 1,700 px, light and dark, every
   status and the longest counts: nothing overlaps, every pill covers its
   station, and a sideways swipe on the map turns the page and picks
   nothing. A tap is drawn in 20-30 ms (110-160 at a quarter of the speed);
   that swipe's frames are the old page's, at a quarter speed too (mean 18.5
   ms against 18.8). NOT tried on an iPhone.
   **Glorietta Bay, a fourth row after the breaks'** (EH-080, site 14;
   owner's request, 2026-12-24): on the bay side and no break, so it stands
   under `bay` in `beachwater.json` (`beachwater.stations` is both groups)
   and its page name, "Glorietta", is in `WQ_LABEL`, not `SHORT`. Collected,
   worded and announced as the others: its status changing says "quality
   status". In the payload it is the last of `water_quality.breaks`, though
   no break. It has no row until the collector has first read it, so its
   arrival is not an update. The county's own description says weekly,
   April 1 to October 31, and its data does not stop there: read 24 Dec
   2026, 35 samples since 22 May (all ddPCR Enterococcus), five of them in
   December, a median 7 days apart (28 at the longest, 12 Nov to 10 Dec).
   **Its spacing** (owner's settings, 2026-10-31, from a mock of options):
   18 px above each section's rule and 16 px below it (the stack layout's
   alerts rule the same), rows 6 px apart at a line height of 1.4, and 4 px
   more between the water breaks' two-line rows.
   **Every name, arrowhead and sparkline of the Briefing's ledgers sits
   beside its value's FIRST line** when the value wraps (owner's request,
   same day: `.brief-row > :not(.brief-val)` one value line tall).
   **Every update is kept**:
   `data/briefings/YYYY-MM.jsonl`, append-only, the build and its words; its
   one writer is collect-beach-inputs.yml's "Record the briefing", in a
   sparse worktree of the branch's NEWEST tip, re-appending on a rejected
   push, never rebasing; `briefing.json` is each build settled against the
   newest kept line. The lines from 18–22 Oct are the Morning / Midday
   design's (`issued_utc`, no `update_words`), never matched. **Never the
   model**: GFS-Wave and its ensemble are the Forecast tab's. Units as each
   source publishes them (°C, METAR's inches), converted only on the page
   (`fahrenheit`, `MM_PER_IN` beside the other unit constants). The 10-17
   design's measured words (filling / fading, leader, a ridge's period
   ahead; `forecast/briefingreport.py`, `docs/briefing_thresholds.md`) are
   no longer said; their constants stay in briefing.py for the report.
   **Long-period energy ahead is NOT said** (measured 2026-10-27 at the
   owner's request, kept in the same report to re-run in winter): 46232's
   energy at 14, 16 or 18 s and longer from the breaks' windows doubling on
   3 h before came before a beach 15% higher within a day LESS often than
   any hour did (25–60% against 69%), and before a bigger day at most one
   firing in five (13% for any hour); a test says when a winter archive
   passes the 85% rule.
   Wording generated from the page into `docs/briefing_wording.md` (the
   formula and each case) and `docs/briefing_sentences.md` (every distinct
   line once, for the owner to edit; edits are carried into the page by
   hand) by `forecast/briefingwording.py`, both pinned by a test.

## The Swell block on the Swell card (phone)

   **Since 2026-11-27 the Swell block is drawn on the LIVE Swell card on a
   phone, as its headline, and not in the Briefing fold there** (owner's
   design; app_surface.md "The Swell card's tabs box and tray"). Only where
   it is drawn moved: `briefSwell` / `briefSwellRow` draw the same rows, the
   line's changes still name swell changes, and the record and
   docs/briefing_wording.md are unchanged. On a wide screen the block stayed
   in the Briefing until 2026-11-28, when it moved to that card's head too
   (app_surface.md "The swell headline and Offshore box on a wide screen");
   the Briefing goes from the alerts to the tides on every layout.

   **Since 2026-11-28 Tanner Bank's lines are not in that headline** but in
   the card's Offshore box under its tabs (owner's design; app_surface.md
   "The Offshore box"), in the card's own words: "NW at 14–17 s ·
   building / → Point Loma South around 9:50 PM → beach 30–40 min later."
   Drawn from the same rows: `briefSwell` keeps the Briefing's sentence for
   the record, the line and the wide layouts, and carries its parts beside
   it for the box.

   **Since 2026-11-29 the swell block carries `upstream`**
   (`upstream_status`): 46047's newest stamp, next due, overdue and stale,
   copied from the buoys payload the build read, for the Offshore box's
   title row (app_surface.md "The Offshore box's status"). Not words, so
   never an update; the Briefing's sentences are unchanged.

   The Forecast tab's Swell card has a headline of the same shape since the
   same day, but NOT this block (app_surface.md "The Forecast tab's Swell
   card"): built on the page from forecast.json at the picked hour, by the
   same train rule, with no trend word and no 46047 or dark-buoy lines. It
   is never issued or kept.

## The day's tide to the Tide card; the sun a strip (2026-11-29)

Owner's request, 2026-11-29, after the swell block went to the Swell card:
"move [the tide section] from the Briefing into the tide card. Sunrise/sunset
can stay in the Briefing." Mocked first (the "Tide Card Mock" artifact,
versions 1-5, built from the page on the branch with the published bundle's
data at 11:59 AM and 8:41 PM on 28 Nov, the clock held), then the owner's
picks.

- **The curve is the LIVE Tide card's** (`tideDay`, under the reading and
  its next turn, above the place line and the Charts fold; drawn after
  `renderConditions` by `fitBriefTide`), the same `briefTideChart` and the
  same tap, "Predicted · NOAA 9410170 · departure …", without the sun's row
  that topped it. Its nights stay shaded (owner's pick over none). The
  heights 15 px, the times 14, 149 px tall, widths measured, and a leader
  from under each turn's dot to the middle of its time: tide_wind_sun.md
  "The Tide card's curve: its labels and leaders".
- **The sun stays in the Briefing where the tide was**, after any alerts
  and before the water, as a strip (`briefSunBlock`, `briefSunStrip`,
  `fitBriefSun`; owner's pick of three mocked, over one ledger row "Sun"
  with both icons and times, and two rows "Sunrise" / "Sunset"): the day
  midnight to midnight a bar, its nights shaded, each time above its edge
  beside the curve's old icon (`BRIEF_SUN`), packed by `briefRow`, grey once
  passed, now an open dot on the bar. The same times the curve's shading
  was drawn from (`daylight`, the sea horizon at the center break). Tapped:
  "Computed · the sea horizon at Center" (`BRIEF_SUN_WHEN`). Under it
  since 2026-11-30, each break's sunset and where it goes down, and when
  that switches, moved from the retired Sun card (`briefSeaLines`; tide_wind_sun.md, "The Sun
  card goes; its season line moves to the Briefing").
- **Stack's band**: the alerts across it, the sun's strip across under
  them with the alerts' rule, then two columns, water and the other
  conditions (owner's pick, "Sun across", over three columns sun | water |
  conditions and two with the sun over the water). The console's rail and
  the phone keep the fold's order. One column on every layout since 2027-01-01.
- **The record, its words and the update line are unchanged**: the
  briefing still keeps the day's turns (`tide_story`, `briefTides`,
  `briefTideText`), "today's tides" and "tide height" still announce an
  update, and briefing_wording.md's sentences stand. The update now points
  at the Tide card; docs.html says so (`#tide-day`).

## The sun: one line of differences, its seasons on tap (2026-12-10)

Owner's request, 2026-12-10: the sun block took too much height (216–300 px
at 390 with a row a break); the symbols and times bigger, and layout options
that fold the three sunsets together when they overlap and still say sea or
Point Loma, and until when. Mocked on the "Briefing Sun Options" design
canvas (the page as it was; A a table, B columns, C season bars, D
sentences, E differences over bars, F), from a year of `sunset.block`
(2026-12-10 to 2027-12-09) on six days. The owner's design is F, after
three rounds:

- **The strip stays the sea horizon at Center** (owner: "the day strip
  should show the sea horizon like it currently does and the differences
  all based off that", over a mock that made it Center's own sunset).
  Icons 20 px (`BRIEF_SUN_ICON`, from 16), times 16 px (from 11.5), their
  widths by `briefTextW` (the 6.6 px a character estimate ran wide), 33 px
  tall.
- **Its printed times are LIVE's** (`briefSunTimes`: `NOW.sun.days[key]`,
  forecast.sunset). The night edges' (`forecast.daylight`) are used only
  without LIVE's day, or more than 10 min from it. Measured over the year:
  the two computations of the same horizon differ by the clock on 209 of
  365 days (a minute earlier on 167, two on 28, a minute later on 14).
  Against the briefing's time, North's December sunset read "0 min" on 8
  days and Center "1 min later" once; against LIVE's own, every break
  behind the point is at least a minute earlier, every day. The shading's
  edges stay daylight's (2 min at most, half a pixel). docs.html's sources
  table already credited the Briefing's sunrise and sunset to Meeus; now
  it is so.
- **One line under it** (`briefSunDiff`, `.brief-sundiff`, right-aligned
  under the strip's end; left-aligned and reworded 2026-12-11, below): only the breaks behind Point Loma, by the two
  clocks' minutes from the strip's sunset, those with the same minutes
  named together, North, Center, South (owner: "North 7, Center and South
  6 min earlier", "North, Center, and South 5 min earlier"). A break that
  sets in the sea is left out (owner's call): its own sea horizon is
  seconds from Center's, and on four days of the year (2 Feb, 21 Feb,
  17 Oct, 5 Dec 2027) South's rounds a minute earlier, which would read
  "earlier" beside "in the sea". North never sets in the sea, so the line
  is there every day. The year's forms: three numbers on 156 days, North
  alone 85, "North n, Center and South n" 60, North and Center apart 33,
  "North and Center n, South n" 15, "North and Center n" 13, all three
  together 2, North and South apart 1.
- **Two taps** (owner's call): the strip's says "Computed · the sea
  horizon at Center" (`BRIEF_SUN_WHEN`, unchanged); the line's
  (`data-brief-row="sunset"`) says where each break's sun goes down and
  until when (`briefSunSeasons`): "North behind Point Loma all year.
  Center in the sea until Feb 1. South in the sea until Feb 25." That is
  the season the strip's day is in, from LIVE's `sun.seasons` runs, the
  date flipping with it. North's closest day ("closest 19 Dec, 1 min
  early") is dropped (owner's call). A season the payload's year ends in
  gives no date.
- **Dates month first**, "Feb 25" (owner's call, 2026-12-10): first for
  the sun's lines alone, then, the same day, every date on both tabs
  (`dayText`; app_surface.md, "Dates month first"). docs.html's sun
  sections follow.
- **The strip's day, not the reader's clock**: after sunset the line and
  its seasons stay on the sunset the strip shows (the rows had moved to
  tomorrow's).
- **Gone**: `briefSeaLines`, `sunSeason`, `SUN_TABS`, `.brief-seas`,
  `.brief-sea`, `.brief-sea-next`, and the card's words ("in the sea, left
  of the point, until 25 Feb", "Never clears the point here").
- **Height at 390**, measured on the published bundle's 9 Dec: 66 px shut,
  92 with the strip tapped, 110 with the line tapped, 136 with both (from
  216–300). The same at 320.
- **The owner's look on an iPhone, 2026-12-11** (two changes):
  - **The icons lost their tops.** With no alert the strip is the fold's
    first block, and the fold clips anything above its first line's ink
    (`--brief-top` + `--brief-ink`, 15.5 px into the body; 2026-10-31, the
    rule that keeps the space under the Briefing's line while its contents
    scroll or slide under it). The 20 px icons' ink began 0.7 px into the
    strip, 2.3 px above that edge (measured in painted pixels, Chromium,
    390 px; the clip is an inset, so no engine differs). The clip stands:
    everything in the strip moved 4 px down (`sunBase` 17 to 21, the strip
    33 to 37 px), so its ink clears the edge by 1.0–1.7 px at 320, 360, 390
    and 430 px, the page painted the same with the clip on and off. 3 px
    left 0.04 px at 320, too close for a phone's fractional pixels.
    `test_the_strip_clears_the_folds_clip` computes the icon's ink top from
    the source and fails at 17 (0.71 px). The block is 4 px taller; after
    an alert the icons sit 4 px further under the block's rule, where other
    blocks' text ink sits.
  - **The line reads left and leads with the setting** (owner's words):
    "Setting behind Point Loma, 7 min earlier at North, 6 min earlier at
    Center and South"; "…, 7 min earlier at North and Center, 6 min earlier
    at South"; "…, 5 min earlier at North, Center, and South"; "…, 7 min
    earlier at North, 6 min earlier at Center, and 5 min earlier at South".
    Two groups a comma apart, three with "and" before the last; North alone
    "Setting behind Point Loma, 3 min earlier at North". Left-aligned
    (`.brief-sundiff`), no longer under the strip's end. docs.html
    `#briefing` follows.

## An alert issued for later: in the open Briefing only, under a clock (2026-12-19)

- **The line's triangle only while an alert is in force** (owner's
  request, 2026-12-19). Since 2026-11-25 the Briefing has carried an alert
  issued for later ("Coastal Flood Advisory from 4 AM Sat until 4 AM
  Tue"), and the line's triangle stood whenever the fold held any alert:
  at the 10:38 AM build on 17 Dec all three alerts were issued and none in
  force (the High Surf Advisory from 9 PM Thu), and the line carried the
  triangle all the same. Now `alertLive` decides, by the reader's clock:
  in force from its start (the build already dropped any ended or
  replaced; `briefAlerts` drops any ended since). The line's triangle needs
  one in force; the fold draws each in force under the triangle and each
  issued for later under a clock. LIVE redraws each minute (`show("now")`),
  so at the start the triangle comes within a minute, before the next build
  says so: replayed on 19 Dec 06:08Z's bundle at 4:00 AM Sat, the Coastal
  Flood Advisory took the triangle and the hand-over flew to two lines; its
  words keep "from 4 AM Sat" until the next build drops it
  (`alert.started`, kept and not announced, as before).
- **The clock** (owner's pick, same day, from the claude.ai mock "Nado
  Waves mock: alerts issued, not yet in force"; four styles: A the
  triangle dashed, B the line grey, C a clock, D no mark under a "Not yet
  in effect" label; C recommended for keeping the triangle one meaning, in
  force, on the line and in the fold). Then "C in white": the clock
  outlined in the triangle's own ink, white at night and dark by day (a
  white stroke on the light page all but vanishes; a white-filled face was
  mocked beside it and not picked). `ALERT_CLOCK`, `.alert-clock`: the
  triangle's 16 px, column and 3 px, never `.alert-tri`, so the line's
  triangle hands over to the lines in force only (`swapBriefTri`'s
  selector unchanged). The words are as before.
- **Measured** (Chromium, 393 px, the 19 Dec 06:08Z bundle with the clock
  pinned at 10:10 PM Fri): the clock at x 29 and its words at 53, the
  triangle's own columns; one copy flies, to the High Surf Advisory. With
  that advisory taken out, nothing in force: no triangle on the line,
  "Briefing" at x 29 (the no-alert row's), nothing flies, two clocks. The
  clock's painted ink, at 4x: 13.5 px tall and its middle 8.5 px down its
  box, the triangle's exactly; at `cy` 12.4 it read 0.25 px high, so the
  circle and hands sit 0.4 units lower (`cy` 12.8). Its capital was not
  measured directly: the event's underline pulls a link's ink low.
- **Unchanged** (owner's calls, same day): "new alert" still announces one
  issued for later, now with no triangle on the line; the Forecast tab's
  alerts and their "from" lines. The record's words are the alerts' text
  (`briefingwording` reads `alertText`), never their marks, so no kept
  line changes. docs.html's `#briefing-alerts` adds "One issued but not
  yet in force shows only in the open Briefing, under a clock, saying when
  it starts." (owner's yes, same day).

## The headline's top to the nearest foot, a "+" when rounded down (2026-12-19)

- **The rule** (owner's proposal and call, 2026-12-19, after "4–7 ft" over
  North 4.3, Center 5.7 and South 6.1 ft at the 06:28Z build: "it feels
  strange to see 4-7 ft when the biggest break is South at 6.1"; now
  "4–6+ ft (1.2–1.8+ m)"). `feetRange`: the lowest still floored; the
  highest to the NEAREST whole foot, with a "+" after it when that rounded
  it down, so 6.1–6.4 reads "6+", 6.5–7.0 "7" and 6.0 "6"; still at least
  a foot apart, so three cards inside one foot (4.2 / 4.3 / 4.6) stay
  "4–5", never a "+", and the 2026-11-05 example (3.0 / 3.8 / 4.0) still
  reads "3–4". The metric in brackets carries the "+" too. Both tabs' Swell
  headlines (`briefSwell`, `fcSwellBrief`) and the week strip's cells
  (below). docs.html says so under `#briefing-swell` and `#time-week`
  (owner's yes, same day).
- **Measured before building** (the owner asked for the "+" only where it
  makes sense; over the hourly LIVE series, data/series/46232, Sep 17 to
  Dec 18, 2,204 hours; every Briefing kept since October, 2,418; and every
  step of every Forecast build in forecast_log/46232_shown, 8,400). The
  biggest card sits evenly through its foot, about 10% on each tenth.
  Ceiled, the top stood 0.45 ft over the biggest card on average, half a
  foot or more about half the time, up to 0.9. To the nearest foot it is
  never more than 0.5 over (0.23 on average, the foot-apart cases aside),
  and the "+" shows on 32% of LIVE hours, 36% of kept Briefings and 36%
  of Forecast steps, each 0.1–0.4 ft over its number. A cut at .3 made the
  "+" rarer (16–22%) and left a plain top up to 0.7 ft over; half a foot is
  the one cut where neither form is ever more than half a foot from a card.
  The range's words change hour to hour on 61% of LIVE hours (50% ceiled),
  but the Briefing was kept on 98% of hours from Oct 23 anyway: about two
  more updates over the record.
- **The Briefing reads the "+"** (`briefing._RANGE`, `_swell_changes`).
  The old pattern, "(\d+)–(\d+) ft", found no range in "4–6+ ft", and every
  such update would have been `swell.dark`, said "buoy dark". A "+" counts
  half a foot over its number, 6 < 6+ < 7: "4–6" to "4–6+" is `surf.up`,
  "3–7" to "4–6+" `surf.range`; the change keeps `from` / `to` as whole
  feet and adds `from_plus` / `to_plus` where a "+" stood. The wording
  catalogue's B1 (2.4 / 3.3 / 4.3 ft) now reads "2–4+ ft (0.6–1.2+ m)."
- **Measured on the page** (Chromium, the 19 Dec 07:37Z bundle, the
  Briefing's heights replaced, old page against new; 320, 360, 375, 390,
  430, 820 and 1280 px, each unit). No headline overflows anywhere. The "+"
  widens the range by 17–27 px, so `fitSwellSpark` takes the small
  sparkline a little sooner: "4–6+" in Both at 375 px (big before, still
  big at 390), "9–11+" in Both from 390 down; "9–11+" in Both wraps to two
  lines at 320 px and in the console's column, as "10–13" already did.
  Metric on the console takes the small sparkline. Nothing else moved.
- **The week strip's cells too, their words sized to fit** (owner's yes to
  keeping the cells in step, and, when the first build failed the fit,
  to "a smaller cell font where space is tight"). On a phone the "+" fits
  at 320 px in every unit, with no room to spare in metric ("0.6–0.9+ m",
  74.1 px in a 74 px cell). On a tablet's row it did not: in metric at
  700–940 px a cell with a "+" grew to 82 px in a 70 px day and
  overlapped the next (15 at 820 px); in Both at 744–940 it spilled out
  of its day. Ceiled, metric already overlapped at 700–768 px (24 at
  744) and Both at 700. Now `fitWeek` (after each draw, `weekPlace`; on a
  new width, `weekResize`; once the fonts are in): every cell's words at
  one size, the strip's, the widest cell's words measured against ITS
  DAY's width (a cell grows past its day to hold them, so its own width
  never shows the squeeze), the carousel's scaled days undone; `--wk-fit`
  on the strip scales the cell's 14.5 px and its bracket's 11.5 px alike,
  floored at 0.75 and half a pixel's slack. Measured (Chromium, the 19
  Dec 07:37Z bundle, 320–1280 px, each unit): no cell over its neighbour
  anywhere; a phone keeps 14.5 px in every unit; metric 0.75 at 700 px
  (cells 2 px a side into the 6 px gap, the floor), 0.77 at 744, 0.81 at
  768, 0.83 at 834–940; Both 0.78 at 700, 0.86 at 744, 0.93 at 834–940;
  imperial and 1000 px up untouched. It follows a resize both ways
  without a draw (1000 → 744 → 1000 px: 1 → 0.77 → 1).
- **The "+" on the dash's line** (owner's report, same day: "the plus
  sign seems to be sitting a pixel low. It should be exactly even with the
  range's dash"). Archivo draws the plus's bar 0.015 em under the en dash's
  middle, at 600 and at 400 alike (canvas, 400 px: dash 0.270 em over the
  baseline, plus bar 0.255): 0.4 px in the 27 px headline, 1.2 device px
  on a 3x phone. `plusTop` draws the "+" in a `.plus` span, raised
  0.015 em by `transform`, the number and its "+" held in a
  `white-space:nowrap` span (an inline-block may break from its number);
  the words, tags stripped, keep a bare "6+", and the record's wording is
  unchanged. Tried and dropped: `position:relative; top` (snapped to a
  whole CSS pixel, 0.5 px high), `vertical-align` (grew the line box, the
  headline 0.4 px lower), `vertical-align` with `line-height:0`
  (overshot). In the week strip each drawn line is one span, because the
  cell is a flex column and an element of its own would stand on a line
  of its own (the first try split "3–4+ ft" over three). Measured
  (Chromium, 834 px, Both, the painted pixels, the plus's stroke taken
  out), the plus's bar against the dash's middle, in device px: at 3x the
  headline 1.26 low → 0.26 low, its bracket 0.66 low → 0.34 high, the
  week cell 0.70 low → 0.30 high, its bracket 0.34 low (unmoved); at 2x
  the headline 0.81 low → 0.19 high, the rest unmoved (0.37–0.54 low).
  Chromium sets text on whole device pixels vertically, so a raise under
  half a pixel moves nothing and one over moves a whole one: every "+" now
  sits on the pixel row nearest its dash's middle, the closest a screen
  can draw it. Layout unchanged (the headline's box, 29.7 px, and the
  next row's top to the hundredth; a week cell 42 px). WebKit unmeasured.
- **The dash and "+" on the figures' centre, spaced by a table of our
  own** (owner's report, same day, on the iPhone: "the swell range's '+'
  and the en dash's line both now look like they are sitting a bit low
  from the vertical center of the numbers. And the dash is too close to
  the 6"; asked to check every pairing's spacing too). Archivo centres its
  figures at 0.343 em (flat tops 686 units), its en dash at 0.2705 (the
  lowercase centre) and its "+" at 0.2555, at 400 and 600 alike: the dash
  sat 0.0725 em low, and the "+", raised only to the dash's line, as low.
  Both are raised by a transform (`.rdash` 0.0725 em, `.plus` 0.0875 em).
  - *The crowded 6, a hypothesis falsified.* The guess was the "+" fix's
    span: Chromium kerns through a plain span, WebKit was assumed not to,
    so "–6" would lose Archivo's +40. A test page measured it in the
    owner's Safari (WebKit, iOS, 3x): plain "4–6" kept 40 of its 80 units
    of dash kerning, and the 6 in a span lost nothing more. Safari drops
    one of the two pairs even in plain text, always has; which one was not
    measured (both sit in one class-kerning subtable of the font), the
    owner's report points at "–6", and WebKit measuring text in pieces
    split at the break after a dash would explain it (unverified).
  - *Why a table.* A raised dash is an element of its own, which no
    browser kerns across, and Archivo's table was drawn for the dash's
    old height anyway: raised, "4–" opens from 37 to 122 units of ink gap
    (the 4's crossbar drops out of the dash's band) and "–9" closes from
    88 to 53. The font has no dash kerning for its tabular figures at all,
    so the week cells' dash was never kerned. `rangeDrawn` sets the space
    beside the dash by the digit before it and the digit after it, and
    before the "+" by the top's last digit, in thousandths of an em, so
    Chromium and Safari draw the same.
  - *The table, the owner's pick from a mock* (2026-12-20, every pair
    0-9 by 0-9 and each digit before a "+", in the headline, its bracket
    and a week cell, on the iPhone): option C, halfway between Archivo's
    own dash kerning (A) and even white beside the raised dash (B), with
    0.01 em more after a 2 ("a leading 2 appears ever so slightly too
    tight to the dash"; Archivo's own value for that pair). The white:
    the digit's ink to its edge, averaged over rows 0.2 em above and below
    the raised centre, each counted to 0.16 em deep (0.16 em plus the
    plus's side bearing for "+"), even white setting the 0's margin at
    Archivo's +40. Not measured optics: regressed on Archivo's own table
    at the dash's drawn height the measure explains a quarter of it
    (R² 0.24), so the options bracketed a choice the owner made by eye.
    Before the dash 40/-10/10/30/20/20/20/-50/25/40, after it
    40/-10/5/5/25/20/40/-30/25/20, before the "+" 0/-10/-10/-10/-10/0/0/
    -10/-10/0, for digits 0-9. One table everywhere: the headline's
    (600), the bracket's (400) and the week cells' tabular tables differ
    by 0.01 em at most, a third of a CSS pixel at 27 px. Measured from
    Google's static files and from the variable font Safari is served,
    instanced at 400 and 600: identical metrics, kerning and tables.
  - *Held together.* The range is one `white-space:nowrap` span: a line
    can no longer part after its dash. The words, tags stripped, keep a
    bare "4–6+", which `_RANGE` reads.
  - *Measured* (Chromium, the published bundle of 2026-12-19, Both,
    painted pixels, the glyph's centre less its digits' centre, in device
    px, + low): the headline's dash and "+" at 3x +5.97 / +5.97 → -0.02 /
    -0.02, at 2x +3.94 / +3.54 → -0.06 / -0.46; its bracket at 3x
    +3.30 / +3.00 → +0.30 / 0.00; the week cell's feet line at 3x
    +3.08 / +2.63 → +0.08 / -0.37, its metric line +2.26 / +1.77 →
    -0.74 / -0.23 (whole pixel rows). Layout unchanged at 393 and 834 px
    (the headline's box 29.69 px and the next row 32.69 px under its top;
    a week cell 37.8 / 42 px). WebKit unmeasured; the owner's look on the
    iPhone is the check.
  - *Every dashed and signed number, the same way* (owner's request,
    2026-12-20: "The dash placement should be fixed in the Offshore swell
    lines too. And other examples of dashed numbers?", then "yes, all of
    it including the minus signs"). The table moved out of the headline
    into `DASH_GAP` and `dashed(a, b)`, which every range on the page now
    draws through: the Offshore box and Briefing lines (a band in
    seconds, a clock span), the Buoys tab's "Usually out 5–20 min", the
    rose's legend and readout, the earlier-runs readout, the Ensemble note,
    the swell window's degrees, the tide note's day span and the map's
    fill caption. A minus and a sign's "+" sit on the same centre
    (`.sign`, 0.0875 em): tide levels, the Harmonic pill, the calculation
    table, the chart readouts, the pressure lines and every chart axis.
    - *Letters by the same rule* (option C's halfway, at 600): before the
      dash M 10; after it J -20, F 10, M 10, A -15, S 0, O 20, N 10, D 10
      (month names in a day span, PM and AM in a clock span).
    - *SVG text holds no spans.* A chart's tick and the Briefing tide
      level raise the sign with a pair of `tspan`s, `dy` -0.0875 em and
      back (`svgSigned`).
    - *Words that are also plain text stay plain.* An aria label, the
      record `briefingwording.text()` writes, and the headline fit that
      splits at spaces all read the words, so the dash is drawn at display
      (`drawDashes`, `drawSigns`), never stored.
    - *A clock span may part after its dash, never before* (owner's call,
      2026-12-19): `dashed(..., {open: true})` holds the dash to the time
      before it only. A number pair is held whole.
    - *A minus that rounds to zero shows no sign* (`fixedSigned`): "-0.0"
      was a toFixed artefact and reads as "0.0".
    - *Measured* (Chromium, the bundle of 2026-12-19, Both, 393 px, 3x,
      painted pixels, the glyph's centre less its figures' centre): every
      dash and sign on both tabs, the folded panels re-set in their own
      computed fonts, within 1 device px. The largest, -0.028 em at
      11.5 px (the week cell's metric line), is the pixel snapping of
      small text and moves with the line's position. A chart tick at
      10 px -0.006 em, the tide level at 15 px -0.001 em. A sweep of the
      rendered page, folded panels included, found no figure dash or
      sign left unraised. Layout against master unchanged on both tabs at
      393 and 834 px (the foot's quote is drawn at random and set aside).
    - *A sign never parts from its number* (owner's call, 2026-12-20,
      after the Pattern box's evidence line, in its new 14.5 px, broke
      between "Nevada +" and "9.1 hPa" at 390 px). `.sign` was an
      inline-block raised by a transform, and a line may break either side
      of a box of its own; it is now raised by `position: relative`, the
      same 0.0875 em, so it is text again and the line-breaking rules hold
      a sign to the figure after it (a "+" or "−" before a digit is never a
      break). The range's trailing "+" (`.plus`) stays a box: `DASH_GAP`
      spaces it on that footing, and `dashed` already holds it.
      *Measured* (Chromium, the bundle of 2026-12-20 06:28Z, clock and the
      foot's quote pinned): "+" and "−" before every digit at 400 and 600,
      100 px, the figure where it was to 0 px and the sign's ink where it
      was; a 60 px sample pixel-identical. Full pages against the inline-
      block build at 390 and 1280 px, both tabs: pixel-identical but for
      the Pattern line now wrapping before "+9.1" (and a 2/255 flicker in
      the tide curve's live dot); every element's box the same at 320-1280
      px but the Harmonic pill's inner span, whose reported box reaches
      1.05 px higher over the raised sign (no background or border; the
      pill unchanged). WebKit unmeasured.

## Alerts in force longest first, through every reissue (2026-12-19)

- **Why the order changed** (owner's question, 2026-12-19, after the 12:28Z
  update moved the Coastal Flood Advisory above the High Surf Advisory).
  NWS's 12:23Z reissue sent both again, ends unchanged. `alerts.segments`
  starts each version when it is sent, and `in_force` sorted by that start,
  then the event's name: both started at 12:23Z, and "Coastal" sorts before
  "High". The High Surf Advisory had been in force without a break since
  05:00Z on 18 Dec, through four versions; the Coastal Flood Advisory since
  12:00Z on 19 Dec. The Forecast tab sorted the same way, by the earliest
  version over the hour, and for hours after the reissue fell back to the
  file's order on the tie.
- **The rule** (owner's call, same day: "The high surf advisory is
  expiring first and was in force first so I think it should stay on top
  until it expires"): in force longest first, then the one ending first.
  `segments` gives each version `since_utc`, the start of its event's
  unbroken run of versions (each starting by the time an earlier one
  stops); one that ends and is issued again later starts a new run.
  `in_force` sorts by it, then `ends_utc`, then the name; `fcAlerts` takes
  the earliest `since_utc` of the hour's versions (its start for an older
  alerts.json) and sorts the same way. Alerts issued for later stay below
  those in force, earliest start first. Replayed on the archive: the High
  Surf Advisory on top at 12:18Z, 12:28Z and 18:30Z on 19 Dec.
- **`alert.order`**: the same alert lines in a new order, kept and never
  said, as `swell.order` is. The 12:28Z update read `alert.other` and broke
  the record test (`test_every_kept_update_names_its_changes...`, red on
  master from that update); it now reads `alert.order`, and so will the
  first build after the merge, which moves the High Surf Advisory back.
- **`alert.moved`** (2026-12-31): an alert whose start NWS changed and that is
  still ahead at the build, kept and never said. At 06:50Z NWS put the Coastal
  Flood Advisory, in force since 06:00Z, back to 4 PM Thu; the 06:58Z update
  read `alert.other` and broke the same record test. One already waiting and
  moved again reads so too. If its end moved as well, that is still said.

## The sun: one sentence, the next of the two (2026-12-20)

Owner's request, 2026-12-20: "remove the day strip and rework the Setting
sentence like this: (sunrise symbol) Sunrise is at 6:46 AM, in 8 h 23 min.
(Sunset symbol) Sunset is at 4:46 PM, in 11 h X min, setting behind Point
Loma, 1 min earlier at North. Sunset sentence appears after the sun has
risen, and sunrise after the sun has set."

- **One sentence, no strip** (`briefSunBlock`, `briefSunNext`,
  `briefSunSaid`, `.brief-sun`): the strip of 2026-11-29 (the day a bar,
  its nights, the icons over their times, the open dot for now) and the
  line under it are gone, with `briefSunStrip`, `fitBriefSun`,
  `drawBriefSun`, `BRIEF_SUNSTRIP_H`, `BRIEF_SUN_ICON`, `briefSunTimes`,
  `briefSunDay` and `.brief-sundiff`. After sunset "Sunrise is at 6:46 AM,
  in 8 h 23 min."; after sunrise "Sunset is at 4:47 PM, in 3 h 12 min,
  setting behind Point Loma, 1 min earlier at North." The Point Loma
  clause is 2026-12-11's line, lower case, closing a sunset's sentence;
  nothing follows a sunrise's (no break is behind anything at sunrise:
  the survey has no skyline east of the breaks). The time, the countdown
  and each clause's minutes bold with their units (the line had bolded
  the minutes' number alone; one sentence reads one way).
- **The reader's clock, not the briefing's day** (asked and answered,
  same day). The rule "the strip's day, not the reader's clock"
  (2026-12-10) existed so the line under the strip agreed with the
  sunset the strip printed; with no strip that reason is gone, and a
  countdown can only be read against now. What the rule protected is
  kept: a sunset of LIVE's carries its own day (`key`, `day`), so the
  clause and the seasons are always that sunset's. LIVE's `sun.days`
  hold the build's day and the next (`sunset.block([today, today + 1])`),
  so after dark the next sunrise is there; past the briefing's day too,
  which after midnight, until the next build, is yesterday (the strip
  then drew yesterday, with no dot). Without LIVE's days, the briefing's
  night edges (`briefSuns`, forecast.daylight), with no clause and no
  seasons; with nothing ahead, no sentence. The 10-minute agreement test
  between the two computations went with the strip, which drew the
  shading from one and the times from the other. A switch at sunrise or
  sunset announces nothing: the sun is not one of `briefing.SHOWN`'s
  kinds. Nor is it one of `briefingParts` any more, which are the
  briefing's own and which the record's wording runs without LIVE
  (`forecast.briefingwording`): the fold draws it.
- **The countdown** is the Tide card's next turn's (`turnCountdown`),
  without its "~" (owner's example): whole minutes rounded up, so never
  "0 min"; "8 h", "45 min", "8 h 23 min"; a number keeps its unit, and
  the clock its AM / PM, at a line's end. On the second (`tickSun`, beside
  `tickTurn`): the minute's redraw keeps the page load's phase and would
  leave "in 1 min" up for most of a minute after the sun was down. The
  words change in place; when the next event changes, `show("now")`.
  Checked with a running clock: "in 2 min" at 4:44:10 PM, "in 1 min" at
  4:45:05, "Sunrise is at 6:46 AM, in 14 h." at 4:46:05, the tap kept open
  across the switch.
- **The icon on the first line** (owner's correction of the restatement:
  "the icon on the first line only, like in the wind pattern and tide
  today boxes"), 16 px to match those boxes (owner's call; 20 on the
  strip): the same grid, a 16 px column 8 px from the words, the icon 3 px
  down as `.brief-signal` is. Its ink's middle sits on the first line's
  cap middle, 0.12-0.13 px under it painted at 320, 360, 390 and 430 px
  (Chromium, 4x, the 20 Dec 06:16Z bundle). Still in ink (the times' ink,
  2026-10-24), where those boxes' marks are grey; the stroke 1.9 of 24 is
  1.27 px at 16, theirs 1.3.
- **One tap** (`data-brief-row="sun"`): "Computed · the sea horizon at
  Center", and under it on a sunset the seasons ("North behind Point Loma
  all year. Center in the sea until Feb 1. South in the sea until Feb
  25."), both under the words (`.brief-when-sun`, 24 px in). The line's
  own tap (`data-brief-row="sunset"`) is gone.
- **The fold's clip** (2026-12-11's rule stands): first in the fold, the
  icon's arrow tip would sit 0.87 px under the clip on paper, and
  Chromium draws the icon on a whole CSS pixel, up to half a pixel off
  its layout: 0.5 px painted at 320. Half a pixel over the block when it
  is first (`.brief-sunblock:first-child`) clears it by 1.37 on paper,
  1.25-1.5 painted at the four widths (the strip's fix: 1.21, 1.0-1.7).
  `test_the_icon_clears_the_folds_clip` fails without it.
- **After a block, 20 to the icon** (the card spacing's 20, 2026-12-20):
  `.brief-block + .brief-sunblock` 15.63 px (15.29 over the strip's
  20 px icons), the rule 20.0 px over the icon's ink on paper, as the
  15.29 was over the strip's; 19.5-20.25 painted at the four widths.
  The words' ink is 0.75 px lower.
- **Measured** at 390 on the bundle above, the block's box: 23 px first in
  the fold with the sunrise sentence on one line (69.5 with the strip),
  61.6 after an alert with a sunset's two, the rule and its padding
  included (85.8); tapped, a sunset's adds the two grey lines' three. The stack layout's band and the console's rail
  carry the sentence unchanged (1000 and 1280 px looked at). Not checked
  in WebKit (not installed in the session).
- **docs.html** (owner's yes, same day): `#briefing`'s "The sun", the
  overview's line, `#sun-point-loma` and `#sun-season` describe the
  sentence.

## The water's temperature: a sentence (2026-12-27)

Owner's request, 2026-12-27: its own icon like the alert's and the
sunrise's, the reading in a sentence like the sunrise line's, the sparkline
gone and the recent trend said in words; when the reading is Point Loma
South's, say so, since it is miles offshore, and say the shark buoys are out
of the water, or, in it with a stale reading, the last one and when.
Restated and approved the same day, with the collector's change and
docs.html's Water entry.

- **The words** (`briefWaterLine`, `briefWaterTrend`, `briefSharkBuoys`):
  "The water is 69 °F at Point Loma South, 18 mi offshore, down 2 °F in the
  past week after holding steady the week before. Coronado's shark buoys are
  out of the water, as of Dec 20." Every branch is in
  docs/briefing_wording.md (Q1, W1-W7). The degrees are in ink, "18 mi" is
  not (owner's call). 29 km is Center to 46232 over the ground, pinned to
  NDBC's position by test. It is one of the record's conditions, so its
  changes are still no update.
- **The trend** (`briefing.water_trend`), replacing the arrow against 3 h back: the
  mean of the last 24 h against the same 24 h a week earlier, so the sun's
  warming is in both; the same source's, never spliced. On 46232 from 18 July
  to 27 Dec a week changed the day's mean by a median 1.0 °F (middle half
  0.6-1.5), so whole degrees say something most weeks, and "about the same"
  on 30 of 133 days. The hubs' days go missing, so the nearest day 3-14 back
  stands in and is named; a day needs readings in 18 of its hours.
- **Out of the water** (`briefing.water_hubs`) takes either sign: the hub's
  newest position on land (`in_water` and `last_fix_utc` in hubs.json, by
  most of its last hour's fixes; only that it was on land is written down,
  never where), or its receiver on its side by its last hour's middle tilt.
  The position is there from the lab's first new day after this ships; until
  then the tilt alone says it, and both were on their sides on 20 Dec.
- **Upright is not enough.** On 3 Sept 2026 Center's receiver stood at 21.4°
  for five hours and read 27-31 °C, which the row's tilt test read as water.
  A run of one same tilt is the sign: over the whole archive none afloat
  gave more than 8 readings in a row, that day 55; 15 is land
  (`HUB_STILL_N`). Readings between a hub's last fix in the water and a
  newest one on land are left out too.
- **"as of Dec 20"**: the lab loads a day late and misses days (13 of the
  57 from 1 Nov to 27 Dec came), so where a buoy is now is where it
  last was; past 48 h the word is dated, past 30 days there is none.
- **A lapsed value is shown again**, the hub's, dated, "just for reference"
  (owner's words), which ends 2026-10-31's "never a lapsed value". 46232's
  still is not: with neither current the line says there is no current water
  temperature, and 46232's last time is in the tap.
- **Measured on the way, and not on screen:** 46232 has read warmer than the
  Coronado receivers on every day they share since 28 Oct, by 1.0-2.6 °C
  (2-5 °F; daily means, 14 days at South, 10 at Center), where §47 had 0.4 °C through
  September and October. So the fallback is likely warm for the beach in
  early winter. The owner was told; the sentence does not say it.
- **After a shark buoy's reading, 46232's too** (owner's request,
  2026-12-28; `water_buoy`): "It is 71 °F at Point Loma South, 18 mi
  offshore.", within its 6 h, with no trend of its own. Two readings, each
  where it was taken, never blended; the tap says when each was read, for
  the shark buoy's is normally yesterday's.
- **The mark** (`WATER_MARK`): a drop, 16 px in the sun line's grid and
  stroke (owner's pick, 2026-12-28), over eight others: a thermometer, and
  seven thermometers in water, which did not read as one at 16 px.
- **Spacing**: 20 px from the rule to the mark's ink (`.brief-block +
  .brief-water` 15.77 px), and first in the fold it clears the clip as the
  sun's does. Looked at in Chromium at 320, 393, 820, 1180 and 1500 px: no
  overflow; the same boxes in WebKit at 320 and 393, not on an iPhone.

## The weather: one line under a symbol (2027-01-01)

Owner's request: the air, humidity, pressure and rain to "tell a snapshot
story, like we did with the water temperature", designed in the private
artifact "Nado Waves mock: water quality map". In place of a row each with an
arrowhead and a sparkline: "The air is 64 °F with 84% humidity, 2 °F warmer
than yesterday, and the pressure is falling. No rain since Dec 21."
(`briefing.weather_now`, `briefWeatherLine`), the shorter of two wordings.

- **The fold's order** (owner's): the alerts, the water quality's map, a rule,
  then the sun, the water and the weather with no rule between, 10 px apart on
  screen (`.brief-said`). One column at Stack too.
- **Against the same time yesterday**, not 3 h back. Over KNZY's 51,000 hourly
  reports from 2021, 3 h back is mostly the time of day; 24 h back the air
  moved a median 2 °F and rounded to nothing on 18% of hours. The pressure
  moved under 0.05 inHg on 51%, which is "steady". The report nearest 24 h back
  within 20 min, or the comparison drops: no hour stands in for a missing one.
- **The rain reads the station's own totals** (`rain_story`). 142 of 2,524
  hourly reports are missing from the archive, 18 Sept 2026 to 1 Jan 2027, and
  summing the rest misses rain on 7 of 21 wet days: on 23 Nov all of it,
  0.14 in, which would have read "No rain since". METAR's 6RRRR (3 or 6 h) and 7RRRR (24 h at
  12Z) hold it. They equal the hourly groups' sum on every one with no hour
  missing, and the line's day equals the 24 h total on all 97 in the archive
  (pinned by test). What a total holds beyond its hours' reports is put at the
  last hour missing from it; an hour neither covers is counted in the tapped
  line, never filled.
- **A trace is rain.** "No rain since" over drizzle the station reported would
  be untrue; 5% of the archive's reports had a trace, and no more, in their
  past day.
- **The symbol** (`weather_symbol`; the owner's set, cactus and sun-with-a-drop
  their picks over a palm, and all of it over a thermometer and a lone cloud).
  The first that holds, and its share of hours since 2021: thunder 0.03%,
  rain 1.9%, fog 0.9%, hot and dry 0.4%, hot and humid 0.45%, cloudy 45%,
  partly cloudy 11% by day and 5% by night, clear 17% and 18%. 80 °F is
  reached on 1.3% of hours. Hot and humid is by day, for its sun; the cactus is
  day or night (85 °F at 2 AM on 17 Oct 2026). Mist, haze and thunder in the
  vicinity name no symbol. No snowflake for cold, which would read as snow;
  no wind, which has its card. 0.05% of reports give no sky, and get none.
  Each is centred on the 24 grid, in the sun line's stroke, 16 px.
- **CLR is the ceilometer's**: nothing under 12,000 ft, so high cloud can read
  clear. docs.html says so.
- **The record** keeps the new fields in `conditions.weather`, and
  `conditions.trends` is the water's alone. Lines before this hold the rows'
  (`precip_hour_in`, `trends.air` and the rest). The conditions' words decide no
  update, so none was announced.
- **Checked** in Chromium at 320, 390, 430, 1000 and 1400 px and WebKit at 320
  and 393, on eleven real hours that show all ten symbols, in the three unit
  settings: no overflow, no number split from its unit. Not on an iPhone.

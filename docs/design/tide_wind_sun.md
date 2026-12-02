_Read before touching the Wind or Tide cards, the sun's season line in the Briefing, the tide phase fold, tide direction / turns / rate, or the bay-to-coast tide transfer._

# Wind, tide and sun

Moved verbatim from CLAUDE.md on 2026-11-14 (the context-reduction
restructure); CLAUDE.md keeps the one-line rule and points here.

## The Tide card's phase fold

   **The Tide card's phase fold** (owner's request, 2026-10-11;
   `forecast/tidephase.py`, BRIEFING §41), on the Forecast tab only since
   2026-10-20 (owner's request: off LIVE "for now", `SHOW_LIVE_PHASE`
   brings it back), at the card's foot (right above its Charts line until
   2026-11-30, when every chart moved into the one Charts card) under a
   rule of its own, its caret like Origin's: the line is
   a fixed title, "Phase" (owner's edit, same day, replacing the phase
   itself), tagged `predicted` on LIVE as the turn line is; open, three
   PARAGRAPHS, never bullets (owner's call), each a heading over its
   body — "Today" (the phase: Spring tides / Neap tides / Building toward
   springs / Easing toward neaps, the Moon, the day's pair), "Around 17 Oct"
   (the next spring or neap, what coincides, and "The upcoming turns show
   it: …"), "Late October" (owner's wording kept) — with no title above them.
   NOAA's constants are not named in the paragraphs (owner's edit, same
   day: "by NOAA's harmonic constants" and "by the same constants" came
   out). **Set as Origin's entries are, and no provenance** (owner's
   request, 2026-10-14): each heading at the value size over a grey body at
   15 px, a centred 4 px dot in that body's grey between paragraphs (Origin's
   entries alike; owner's request, same day); the constants and their 2017–2021
   analysis, the computed Moon and CO-OPS's turns are named on docs.html
   instead, the analysis held to the archived constants by a test. Spring and neap come from NOAA's harmonic constants for
   9410170 (`collector/harcon.py`, fetched on Actions, never typed — their
   `phase_local` is NOT comparable across speeds: read naively it puts
   springs 11 h before syzygy, `phase_GMT` 3 h), the Moon from
   `forecast/moon.py` (Meeus ch. 47, pure Python; mean elements had the
   October new moon a day late and perigee two days late). **Every threshold
   is measured** (owner's request) over 19 years of the station's tide
   rebuilt from the constants (`forecast/tidephasereport.py`, ~10 s, re-run
   by a test): a slot is said only where it is right ≥ 85% of the times it
   fires. **"The day's two tides", never "the two highs"**: the declination
   shows in the lows here (r 0.82 against 0.66). The constants reproduce
   CO-OPS's hourly prediction to 1.1 cm, and are read for the CYCLES only —
   the card's turns stay CO-OPS's hilo, with no fallback to a computed one.
   Wording generated from the page's code into `docs/tide_phase_wording.md`
   (`forecast/tidephasewording.py`). LIVE: the reader's day at Coronado;
   Forecast: the picked hour's day, none under a past hour.

## The Sun card (gone since 2026-11-30)

   _History: the card came off the Forecast tab on 2026-11-30 (owner's
   request); its season line lives on in the LIVE Briefing — see "The Sun
   card goes; its season line moves to the Briefing" below._

   **The Sun card** (owner's request, 2026-10-16; `forecast/sunset.py`,
   BRIEFING §42), after Tide (owner's choice of a card over a Tide fold),
   on the Forecast tab only since 2026-10-20 (owner's request: off LIVE
   "for now", `SHOW_LIVE_SUN` brings it back): the sunset the open break SEES. For most of the year the sun
   goes behind Point Loma's ridge (4.5–8 km out, 90–130 m, ~1° up) 5–8 min
   before the sea-horizon time every table gives; through the winter it sets
   in the sea, LEFT of the point, for a season that differs by break as the
   window does — South ~15 Oct–25 Feb, Center ~9 Nov–1 Feb, North NEVER
   (closest ~19–23 Dec, still 1 min early). Headline the break's sunset,
   then "behind Point Loma, 7 min early" (the minutes the two shown clocks'
   own difference) or "in the sea, left of the point, until …", the season
   line (one line in all while it sets in the sea), and "Sunrise …"; each
   tab's lines follow the swell tab (`data-sun-for`), the Buoys tab reading
   the sea horizon. Tagged `computed` on LIVE, where each time is the NEXT
   one, per tab, saying "tomorrow" when it is (owner's question, 2026-10-16:
   "Sunrise … · sea horizon 6:14 PM" after sunset read as either day's, and
   the sea-horizon clock came off). Refraction is Bennett's standard: KNZY's
   temperature and pressure move it 3–12 s over 28 sunsets, invisible at a
   minute; the air–sea difference (−3.5 to +8.3 °C, KNZY against 46232's
   SST) is the real swing, and nothing here measures what it does. The skyline
   is CoNED's own LAND (it is topobathy) traced from each break by
   `forecast/skyline.py` (precompute, numpy) into
   `data/nearshore/<break>_skyline.csv`; its first land agrees with the
   charted Point Loma tangent within 0.1° (a test pins 0.3°). Bare earth:
   trees and buildings can only make the real sunset EARLIER. Sunrise is
   the sea-level time; nothing east of the breaks is in the grids.

## One station's reading is not one beach's condition (Wind card)

- **One station's reading is not one beach's condition.** Wind and tide are
  hoisted out of the breaks — their own cards, beside the Swell card whose
  tabs are the three breaks (ranked by window energy, buoy always last) —
  because KNZY and 9410170 feed all three and repeating them three times is
  noise. **The offshore/onshore reading is not hoisted**, because it is derived from the shore normal and Coronado's three
  normals span 27° (194.1 / 213.9 / 220.9, charted 2026-09-22; they were
  192.8 / 214.2 / 221.5 on the traced chords) — a 290° wind reads cross-shore
  at north and centre and onshore at south, on the same reading. Hoist the
  measurement; keep the interpretation where it is made. Since 2026-09-26
  (owner's layout) the verdict sits on the Wind card as one line per break —
  "offshore at North" (named since 2026-11-30, "at this break" before) — shown only for the break whose swell tab is open
  and hidden on the buoy's, so it is still per break. **On the Forecast tab
  the verdict comes from the LOCAL forecast wind, never the model's**:
  GFS-Wave's wind is at the buoy, 29 km offshore — kept on the card for the
  wind sea it makes — and a verdict against the shore normal needs the wind
  on the sand. Since 2026-09-30 the Wind card carries the local wind,
  and since 2026-10-20 it LEADS (owner's request): the NWS wind first, with
  KNZY's observed wind under it on a past hour, then GFS-Wave's under an
  "At the buoy" heading — "Local" is no longer a heading. Since 2026-11-30
  the "At the buoy" reading is gone (owner's request; see "GFS-Wave's wind
  off the Wind card" below). The local wind is
  the NWS forecast grid at Coronado's center break
  (`collector.localwind`, fetched by `forecast.live` on Actions;
  api.weather.gov and aviationweather.gov are both denied at CONNECT from a
  session), hourly, 7 days, per break on each `Hour` as `local_wind_*`.
  Chosen over KNZY's TAF: a TAF runs 24–30 h in coded change groups written
  for the runway.

## The Wind card's rose

- **A rose beside the reading, turned to the break** (owner's design,
  2026-11-17, handoff group 4 item 8; mocked as "Wind Card Rose", two
  rounds; `windRose`, `windRoses`, `windReading`). The ring's top is the
  break's facing heading, its seaward shore normal; its four "cardinals"
  are the headings 90° from it, named by compass point (owner's pick over
  degrees), so North reads SSW / WNW / NNE / ESE clockwise and Center and
  South SW / NW / NE / SE. A classic arrow (filled head, two pairs of tail
  feathers) fills the ring side to side, pointing where the wind blows TO:
  up is offshore, down onshore, sideways cross-shore -- the verdict line's
  picture, made against the same normal, so it is per break as that line
  is, and the measurement is still hoisted. **The arrow's length never
  shows speed** (owner's pick of fixed over speed-scaled: the words give
  it, and a 5 mph arrow was hard to read in a 54 px ring). Every point in
  ink at one weight, every tick grey (owner's call, second round). A light
  wind (`LIGHT_KT` or less) draws the arrow faint; calm draws a small
  circle, the station-plot convention; a wind with no direction (VRB)
  draws none. An old reading greys the arrow with the card, never the
  points: they are the break's headings, not the reading.
- **Which break.** On a phone or tablet ONE rose, the open swell tab's
  break's, beside the reading (owner's choice of A over three in a row),
  following the tab as the verdict line does (`data-wind-for`); the buoy's
  tab shows none. Wide (stack, console), where no tab picks a break, the
  three in a row North to South, each named, between the headline and the
  three verdict lines; at the console rail's 312 px they draw at ~80%, the
  points ~9 px.
- **The headline never moves** (owner's note on the mock, where it shifted
  between a break's tab and the buoy's): the reading and the rose share one
  row on EVERY tab, the rose column empty on the buoy's. Measured at 390
  and 800 px on both tabs, the headline's top is 43 px into the card on
  North, Center, South and the buoy's, as on master. The card grows 42 px
  under a break's tab (145 → 187 on "LIVE"), and is master's on the buoy's.
- **The rose is 122 × 96** with the ring 54 px across. A side point starts
  6 px off the ring; the widest of the sixteen, WNW (North's right point),
  measures 27.6 px in Archivo 500 at 10.5 px (Chromium, 2026-11-17), so it
  ends 0.4 px inside the card's content edge, level with the pills' end
  (owner's report: WNW reached into the margin in the first round), and the
  ring sits in one place for every break. A test pins the fit both sides.
- **On Forecast the rose draws the NWS wind on the sand**, the one the
  verdict reads, never GFS-Wave's at the buoy (owner's confirmation, same
  day); under a past hour KNZY's observed wind stays the blue line only.

## Tide direction from the next turn

- **The tide's direction is read off the next turn, never differenced from the
  water level.** Measured 2026-09-19 on the 6-minute measured series:
  differencing the two newest samples reads the direction **backwards on 19.5%
  of readings** — at a neap; re-measured 2026-09-28 over half a spring-neap
  cycle it is **17–25% on neap days and 2.5–6% at springs, 9.9% overall**, so
  the error follows the tidal range and returns every two weeks
  (`tests/test_tideturns.py` pins the neap figure) — and a least-squares slope over a trailing 45 minutes is still
  wrong 3.3% — because near slack water the real change is smaller than the
  gauge's own wobble (median 6-minute step 1.1 cm). Every 45-minute error sits
  under 5.6 cm/h, but a deadband that wide would silence the card for roughly a
  quarter of every cycle. If the next turn is a high the tide is rising into it,
  so direction and target come from one source and cannot contradict each other
  on screen — which is what a measured "falling" beside a predicted high water
  would do, at exactly the moment a reader is looking. BRIEFING §19.

## Fetch the turns

- **Fetch the turns; do not find them in the hourly file.** `interval=hilo` is
  CO-OPS computing high and low water from the constituents. Taking the argmax
  of the hourly predictions instead puts the time **15.4 min out on average and
  up to 30.0** — measured against 31 real CO-OPS turns — while the height
  barely moves (2.8 cm worst). An hourly grid can
  say how high the next high water is and not when, and when is the half anyone
  plans around. There is deliberately **no fallback** from one to the other: a
  surface that silently swapped them would present the worse number in the same
  words as the better one.

## The observed tab's one modelled number

- **The observed tab now carries exactly one modelled number — the tide's next
  turn — and it is labelled everywhere it appears**: a `predicted` tag on the
  card, and a "standing on" row that names the measured level and the predicted
  turn as two claims. Since 2026-09-28 (owner's decision) its HEIGHT carries the
  gauge's measured departure from the prediction over the last 3 days, as the
  Forecast tab's turns do: bare, it contradicted the measured level beside it
  on 15.9% of 245 hourly readings ("rising to" a height already passed), and
  4.5% with it. The measured level itself never takes the departure — the
  departure IS measured minus predicted. The Now/Forecast split is about the reader always knowing
  which chain they are looking at, not about a tab being chemically pure; an
  unlabelled turn would have broken it, a labelled one demonstrates it.

## The LIVE tide's measured rate

- **Beside the LIVE tide's height, its MEASURED rate** (owner's choice,
  2026-11-04: B of a mock of five; `forecast/tiderate.py`, BRIEFING §50):
  the least-squares slope through the gauge's last six samples (30 min),
  ×0.944 to the coast, as the Briefing's arrowhead and "0.9 ft/h
  (0.27 m/h)", or its dash and "slack". **It is the last 30 minutes, never
  "now"**: a trailing fit describes its window's middle, and read as the
  rate at its newest sample its sign disagreed with the prediction's on
  7–9% of readings. Slack when under `SLACK_M_H` (0.10 m/h, 5 cm in the
  window, ~2.3× the 2.2 cm rms between the window's change and the
  prediction's; 29% of readings, the prediction 30%), OR when a predicted
  turn lies inside the window — a line across a high or a low measures no
  direction, and 31 of the 35 readings that ran against the next turn in
  47 days lay within 24 min after one. The 4 left are bay seiches 1–10 h
  from any turn, shown as measured, never overruled; forcing slack BEFORE a
  turn removes none of them and relabels hundreds of moving readings. A
  missing sample in the window is no rate, never a shorter fit. The page
  only shows `motion` / `rate_m_h`; it still never differences the level.
  **With it, LIVE's turn line NAMES the turn** — "next low 1.8 ft (0.53 m)
  at 7:18 AM", tagged predicted — and never says rising or falling, so the
  card's one direction is the measured one (`turnLine`'s `named`). The
  Forecast tab keeps "falling to": nothing measured sits beside it.
- **The threshold is judged on ordinary days; storm hours are shown as
  measured, not judged** (owner's yes, 2026-12-02; BRIEFING §64;
  `tiderate.STORM_KT` / `STORM_HOURS`). Master's Tests went red when 1 Dec's
  front took the readings against the next turn to 19 of 17,844 (0.106%,
  bound 0.1%). Ten were 1 Dec's surge: 9410170 ran +0.12 to +0.33 m over
  its prediction for 18 h (La Jolla, open coast, +0.48 to +0.60), with a
  ±5–9 cm oscillation riding on it, so the card's measured direction was
  right. Four were 13 Nov's thunderstorm squall, three of whose samples
  (+27, +52, +52 cm) CO-OPS has since replaced; on its corrected values two
  of the four remain, a real 7 cm dip. The criterion was measured on the
  bay's own motion (the gauge less its prediction), never on the
  readings it removes: below 25 kt it moved 5 cm on its own on
  1.4–1.9% of readings, as on calm days; 25–30 kt was mixed (fronts
  29–46%, dry gusts 0–2%); at 30 kt and over 23%, on every such day; and
  after such a gust 35% (0–3 h), 21% (3–6 h), 9.7% (6–12 h), baseline by
  12–24 h. So a storm is **a KNZY gust or wind ≥ 30 kt in the 12 h before
  the reading**, marked only on a report (a KNZY gap leaves the reading
  judged). On the other 97.8% §50 reproduces: 2.12 cm rms, slack 29.1%
  against 30.0% predicted, **5 against in 17,453 (0.029%)**, every variant
  from ≥ 25 to ≥ 30 kt over 6–24 h leaving 4–7. The bounds are unchanged;
  the test also fails if storm hours pass 5% of readings (2.2%) or stop
  moving on their own 3× as often as ordinary days (24.3% against 2.0%).
  The card did not change: measured rate, turn rule and 5 cm all stand.
  Not chosen: counting events instead of readings (each ordinary-day
  reading is already one event), and correcting 13 Nov's data alone
  (17 / 17,844 = 0.095%, green by one reading until the next storm).
- **22 px between the height and the rate** (owner's pick, 2026-11-17,
  handoff group 4 item 7, from 10 px; mocked at 10 / 14 / 18 / 22). A flex
  column gap on the tide's `.val` (`.tide-val`), not the rate's margin, so
  a reading too wide for one line wraps the rate under the height FLUSH
  LEFT: measured, a low below zero in "Both" at 320 px ("−0.8 ft (−0.25 m)
  ▼ 1.2 ft/h (0.37 m/h)") wraps on master indented 10 px and now starts at
  0; a typical reading in "Both" stays on one line at 320–390 px. The
  height is one flex item with its metric inside, so no gap opens inside
  "3.8 ft (1.16 m)"; `top: -1px` stood in for the `vertical-align: 1px`
  a flex item ignores (superseded below). A wrapped reading was 42.5 px
  tall, not 47.5: the second line was the rate's own 15 px line.
- **The rate is the height's size** (owner's request, 2026-11-24): its text
  19 px and its metric 15 px, the `.cond .val` sizes, from 15 px for both;
  the arrowhead stays 9 px. The rate sets no size of its own and its text is
  baseline-aligned inside it, only the arrowhead centred, which measured
  0 px off the height's line in Archivo where the `top: -1px` nudge left
  equal-size text 0.6 px low. Measured cost: a typical "Both" reading
  ("3.8 ft (1.16 m)  ▲ 0.4 ft/h (0.12 m/h)") is 272 px against 259 px
  before, so at 320 px (a 260 px card body) it now wraps the rate under the
  height, flush left; at 375–390 px it stays on one line, and imperial or
  metric alone fit everywhere.

## 9410170 is inside the bay

- **9410170 is inside the bay; the breaks are not.** The open coast swings
  0.944× as far and leads by ~3 min (measured against La Jolla, and CO-OPS's
  Imperial Beach and Point Loma offsets agree). **The Tide card shows the open
  coast** on both tabs (owner's decision, 2026-09-26): heights ×0.944 on MLLW,
  CO-OPS's own subordinate-station convention, and predicted times 3 min
  earlier; the source line (on LIVE the countdown pill) names the gauge it
  was carried from, the measured reading keeps the gauge's stamp for its
  countdown, and `gauge_height_m`
  keeps the raw value. Breaking uses the MSL form (`tidesite.coast_level`)
  from the gauge's raw reading — never from the card's, or the transfer runs
  twice. And the harmonic prediction is on the 1983–2001
  epoch: the measured level ran ~0.23 m above it in Sept 2026, so the
  forecast carries the last 3 days' measured departure forward — and computes
  no breaking at all without one.

## Wind and tide are not optional

- Wind and tide are not optional at these beaches. KNZY (North Island) for wind,
  NOAA 9410170 (San Diego) for tide. **Both wired in and flowing** as of
  2026-09-18; the spectra archive is filling too. **Tide predictions must span
  the whole forecast window at both ends** — a GFS-Wave cycle is already hours
  old when it publishes, so the forecast starts in the past, and it runs to
  +168 h. Fetching from *now* to +96 h covered 100 of 169 hours and the rest
  read "not collected" (BRIEFING §13).

## The cards' type matches the Swell card's (2026-11-29)

- **The Wind, Tide and Sun cards' headlines are set as the swell range is,
  and their lines as the swell lines are** (owner's request, 2026-11-29,
  both tabs, the Sun card included): the headline 27 px at a line height of
  1.1 and -.01em (from 19 px at 1.25), its small words and metric still
  15 px as the range's "ft" is; the lines under it ("offshore at this
  break", the next turn, the sunset's lines) 15 px from 13.5; the
  `predicted` and `computed` tags keep their 11 px. Scoped to those three
  cards: the Swell card's break and buoy heights share `.val` and keep
  19 px, and the Tide card's phase fold keeps its headings and paragraphs.
  The tide's rate stays the height's size (2026-11-24 above), its
  arrowhead 13 px from 9 (x27/19).
- **The wind breaks only between its direction and "at"** (`windVal`'s
  `.keep` spans): at 27 px a LIVE reading beside its rose wrapped
  "ESE 110° at 5 / mph" at 390 px. Measured on the 28 Nov bundle: the LIVE
  wind takes two lines at 320 and 390 px ("ESE 110°" / "at 5 mph"), one
  at 1300; Forecast's "SW 220° at 3 mph gusting 8 mph" two at 390, three
  in "Both"; the tide reading stays one line at 390 even in "Both" with a
  moving rate ("1.4 ft (0.43 m)  ▲ 0.7 ft/h (0.22 m/h)"), its next-turn
  line putting its `predicted` tag on a second line there.

## The Tide card's curve: its labels and leaders (2026-11-29)

- **The heights 15 px, the times 14 px** (owner's picks, 2026-11-29, from
  12 and 11.5; `BRIEF_LEVEL_PX`, `BRIEF_TIME_PX`), after a sweep of 12-18 px
  over the 75 days of `9410170_turns.csv` with three or more turns
  (19 Sep-6 Dec), drawn in Archivo at the curve's widths: 260 px (a 320 px
  phone), 301 (360 px phone, tablet), 318 (console rail), 330 (390 px
  phone), 501 (stack). **Width is the limit, never height**: four times on
  one row ran off a 320 px phone's card on 21 of 75 days at 15 px and none
  at 14, so the times stop at 14; Imperial heights collided nowhere up to
  17 px; "Both"'s (up to 15 characters, "4.8 ft (1.46 m)") are the only
  crowded ones.
- **Taller to keep them, 149 px from 132** (`BRIEF_TIDE_H`): the room above
  the highest high and under the lowest low grown with the heights' size
  (22 px at 12 px, x15/12), the curve's own band kept at 68 px, 4 px more
  under the lowest low so its height never sits on its leader, and the
  times' row (`BRIEF_TIDE_FOOT`: the 7 px gap, the 14 px times' 10 px cap,
  measured in painted pixels as 11.5 px's 8 was, and 5 px) under the
  shading's foot. The button's CSS height is the drawing's, so nothing jumps.
- **Each label's width is measured** (`briefTextW`, a canvas in the page's
  own font, the chart drawn again once the fonts load), never estimated:
  the 6.6 px a character it replaced ran 4.5% wide on a time and 25-45% on
  a height, which at 14 px alone put the times off a 320 px phone's card on
  18 days and moved edge heights inward onto their neighbours. At the old
  sizes it also slid a time off its tick on 9 of 75 days at 390 px where
  measured widths slide 6.
- **A leader under every turn, one line** (owner's request, 2026-11-29, in
  place of the 2026-11-01 tick under the turn alone): 4 px up into the
  drawing under the turn's dot, along the shading's foot to the middle of
  its time, and 4 px down to it; a time right under its turn is one
  straight 8 px line across the foot. Grey once passed, ink ahead, as the
  tick was. A leg shows on most days (65 of 75 at 260 px, 35 at 501),
  nearly always the first or last time held inside the card's edge; the
  longest is 59 px at 260, 48 at 330.
- **Measured with the page's own `briefTideChart` on all 75 days, both
  unit settings, at 260-501 px**: no time off the card or within 4 px of
  its neighbour, no two leaders crossing or within 4 px, no leader under a
  height, no height on a time. Left as they were, in "Both" only: on a
  320 px phone two heights overlap on 7 days and a height touches the curve
  on 7 (a high clamped at the left edge as the curve climbs past it, e.g.
  13 Nov's 12:02 AM "3.5 ft (1.06 m)"); at 301-330 px a height touches the
  curve on 2 days; none at 370 and above.

## GFS-Wave's wind off the Wind card (2026-11-30)

- **The Forecast tab's Wind card carries the local NWS wind alone** (owner's
  request, 2026-11-30): GFS-Wave's wind under "At the buoy", with its
  "NDBC 46232 | GFS-Wave | run" pills, is gone. KNZY's observed wind still
  follows the local one under a past hour. The model's wind stays in the
  payload and on the page where it is used: the build labels the Forecast
  tab's wind sea from it (`live.label_model`), the Wind chart draws it in
  grey under the local forecast, and the Buoys tab's 46232 model block
  reads it. The `.subcond` and `.sublbl` styles it alone used went with it.

## The Sun card goes; its season line moves to the Briefing (2026-11-30)

- **No Sun card on either tab** (owner's request, 2026-11-30). It had been
  on Forecast only since 2026-10-20; `sunCard`, `SHOW_LIVE_SUN`, `sunNow`,
  the `data-sun-for` lines and the `.at-break` layout are gone; each break's
  sunset and its lines are the Briefing's now (below), and the strip keeps
  the day's sea-horizon sunrise and sunset at Center. The Forecast payload's
  `sun` block stays: the week strip's daylight steps read its days.
- **The card's text for each break moved under the Briefing's sun strip**
  (`briefSeaLines`, called from `briefSunBlock` with LIVE's own `NOW.sun`
  and the reader's clock): one row a break, North to South, the break's
  name in the ledger's key column and the words where the ledger's values
  start (83 px). The owner's picks: every break at once (over the open
  swell tab's break, or South's alone), all year. First built with the
  season line alone; corrected the same day (owner: "all of the sun card's
  previous text regarding in the sea vs Point Loma sunset for each break
  ... current setting time, place/season and the date that it will switch
  seasons"). Each row: the break's sunset (`briefNum`, saying "tomorrow"
  once today's has passed, the card's LIVE rule, its season read on that
  day; the time alone in bold, owner's call, same day, over the card's
  bold place), then the card's words — "in the sea, left of the point,
  until 25 Feb" on the one line, or "behind Point Loma, 7 min early" (the two
  clocks' own difference) with the season under it ("In the sea, left of
  the point, 9 Nov–1 Feb", North's "Never clears the point here: closest
  19 Dec, 1 min early"; `.brief-sea-next`). A time, a date or the minutes
  never split over a line's end (390 px split "until 1 / Feb" and "1 /
  min"). The card's sea-horizon sunset and its sunrise are the strip's. A
  break the day has no entry for shows no row. Client-side only: the
  briefing's record and its update rule are unchanged, so the rows never
  announce an update.

## The Wind and Tide headlines sized to the widest reading (2026-11-30)

- **18 px, from 27** (owner's request: 27 px balanced the Swell card and
  overpowered these two). The largest size at which the widest reading the
  headline can show stays on one line: every direction label 0-359° and
  "Variable", every speed 0-99 mph (KNZY's strongest archived wind, from
  2026-09-18, is 28 kt, 32 mph), measured in Chromium on the page's own
  card at 360 px and the narrowest tablet, 700 px, both with the rose
  beside the reading (168 and 169 px for it). The widest is
  **"WNW 284° at 44 mph"**; 18.25 px wraps it at both. At 375 px it fits to
  19.75, at 393 to 21.75, wide (950 and up) to 33. A 320 px phone (128 px
  beside the rose) cannot hold even "ESE 120° at 6 mph" above 15.5 px, so it
  still wraps there between the direction and "at". Line height 1.25 (the
  card's, from 1.1 for the 27 px display type), -.01em kept. The Tide
  headline takes the same 18 px; its rate's arrowhead is the base 9 px
  again. Small words and metric stay 15 px, the lines under them 15 px.
  "Both" units not sized for (owner's call, same day).
- **A gust is always a line of its own** under the reading, on both tabs
  (`gustLine`): "gusting" in the small words' 15 px and grey, its speed at
  15 px in the headline's ink and weight (600).
- **The verdict line names its break** on phone and tablet,
  "cross-shore at North", where it said "at this break"; wide already did.
  `app/docs.html`'s sample row ("cross-shore at this break") is unchanged:
  the docs page is outside this request's scope.
- **The size grows with the room, capped at 24 px** (owner's request and
  cap, same day, "a little larger than 18 px at 390"). The widest reading's
  width is linear in the size, 8.6 px per px plus 12.7 px (the 15 px "at"
  and "mph" do not grow; measured at 18 and 24 px, Archivo loaded), so the
  largest size that fits is a formula of the room: (room - 14 px) / 8.6,
  1.3 px of slack, clamped 18-24. Each card is a CSS container
  (`container-type:inline-size`) and the room is `100cqi` less the rose's
  122 px (`WROSE.w`) and its 10 px gap on a phone or tablet; wide, the
  roses sit under the reading and the room is the card's. The Tide card
  uses the Wind card's formula on its own width, which holds because the
  two cards are the same width on every layout (measured 320-1920 px).
  Measured sizes: 18 at 320 and 360 (320 still wraps the widest reading),
  19.65 at 375, 21.4 at 390, 21.7 at 393, 22.8 at 402, 24 at 430; tablet
  18.0 at 700, 22.0 at 768, 23.4 at 820-949; 24 on every wide layout. The
  widest reading is on one line at each from 360 up, both tabs the same,
  and the containment moves no element of either card (every descendant's
  box compared with it on and off at the same size). A browser without
  container units keeps 18 px.

## The Forecast Tide card draws LIVE's curve around the picked hour (2026-11-30)

- **The same chart** (owner's request, 2026-11-30): `briefTideChart`,
  its heights, times, leaders, nights and tap ("Predicted · NOAA 9410170 ·
  departure …"), drawn under the Forecast card's turn line and above its
  Phase fold (`fcTideDay`). The chart takes where it turns from grey to ink
  as `nowMs` and whether the dot has its ring as `ring`; LIVE passes neither
  and draws byte for byte as before (compared in Chromium at 320, 390 and
  1366 px on a locally built bundle).
- **24 h around the picked hour, a quarter of the way in** (owner's calls,
  same day): 6 h before it and 18 h after, where the charts keep the
  present (`chartView`'s `ahead`), so the dot stays in one place as the
  hour changes and the curve moves under it. Drawn from the run's own
  `hourly.tide_m` (the card's prediction with the gauge's departure; LIVE's
  half-hourly points are the same hourly prediction interpolated), its
  `tide_turns` and `hourly.nights`; hours the run does not reach are left
  out (the run's last hour draws its 6 h before and nothing after).
- **The dot is LIVE's open dot, on the picked hour, without the ring, and
  no line** (owner's calls): the grey-to-ink split says where it is.
- **None under an earlier run's hour**, as the Phase fold: that card's tide
  is the earlier build's detail and this curve would be this run's.
  A judgement call the owner can reverse.
- The Briefing's code never reads the model (pinned): `fcTideDay` lives
  outside it and hands the curve to `drawBriefTide` through `TIDE_CURVES`,
  keyed by the button's `data-brief-tide="fc"`. Its tap is kept open apart
  from LIVE's (`fc-tide`).

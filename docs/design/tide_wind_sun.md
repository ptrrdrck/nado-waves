_Read before touching the Wind or Tide cards, the sun's season line in the Briefing, the tide's Phase box, tide direction / turns / rate, or the bay-to-coast tide transfer._

# Wind, tide and sun

Moved verbatim from CLAUDE.md on 2026-11-14 (the context-reduction
restructure); CLAUDE.md keeps the one-line rule and points here.

## The Tide card's phase fold (gone since 2026-12-21)

   _History: replaced on both tabs by the Phase box on 2026-12-21 (owner's
   request); the fold's words live on in it, its later paragraphs'
   headings folded into their first words. See "The Phase box" below._

   **The Tide card's phase fold** (owner's request, 2026-10-11;
   `forecast/tidephase.py`, BRIEFING §41), on the Forecast tab only since
   2026-10-20 (owner's request: off LIVE "for now", `SHOW_LIVE_PHASE`
   brings it back; LIVE has its own Phase box since 2026-12-21, below), at the card's foot (right above its Charts line until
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
   CO-OPS's hourly prediction to 0.13 cm over 2017–2036 (1.5 until
   2026-12-31, below), and are read for the CYCLES only —
   the card's turns stay CO-OPS's hilo, with no fallback to a computed one.
   Wording generated from the page's code into `docs/tide_phase_wording.md`
   (`forecast/tidephasewording.py`). LIVE: today at Coronado, by
   the reader's real now; Forecast: the picked hour's day, none under a
   past hour.

## The constants' yearly factors (2026-12-31)

   **f and u are held for a UTC year, read at its middle**, as CO-OPS holds
   them (`tidephase._factors`; BRIEFING §41, "Corrected, 2026-12-31").
   Reading the node at each instant drifted from CO-OPS by the month and
   turned `test_the_constants_reproduce_coops_own_prediction` red. The same
   correction added **M1** (its own f and u, on perigee as well as node; its
   perigee counted from 1 January) and **M3**, and gave **L2** its own
   factors in place of M2's. The rule is Schureman's (Special Publication
   98, p. 157) and CO-OPS's manual's (NOS CO-OPS 3, pp. 41, 93–94), and
   20 years of CO-OPS's own hourly predictions agree with it. M1 is once-daily, so it
   counts in the `DIU` group.

   **Two thresholds moved with it** (owner's call, 2026-12-31), re-measured
   on the corrected tide under the same 85% rule: the Moon "far north/south"
   from 26° to 27° (82.9% and 87.1%), a small swing from 0.20 to 0.25 m
   (86.6%; 0.30 m gives 81.4%). The rest hold.

   **The step at 1 January is not a turn.** The envelope jumps with the
   factors, and read straight across it gave a false spring and neap at that
   midnight in 8 of 20 years. `tidephase.turning_points` searches each year
   on its own factors; anything new that looks for peaks in the envelope goes
   through it.

## The Phase box

   **The Phase box** (owner's design and calls, 2026-12-21, from the
   claude.ai mock "Nado Waves mock: Phase box on the Tide card", round 1, on
   the bundle of 21 Dec 04:06Z; `phaseBox`, `TestThePhaseBox`): on LIVE's
   Tide card, under the Today box, the Wind card's Pattern box in frame and
   type, its `.patbox` rules whole (owner's request: "the same styling as
   the Pattern box"). Built on LIVE first (PR #306), the Forecast fold
   unchanged beside it; the same day on Forecast too, replacing the fold
   (below, "On Forecast").

   - **Title "Phase", pills "Predicted | Astronomical"** (owner's call:
     "Predicted | [the source]", asking for a name that joins or simplifies
     NOAA's harmonic constants and the computed Moon). "Astronomical" is
     Claude's pick of that join: the tide's cycles as the Sun and Moon drive
     them, which is what both sources describe, the page's existing word
     ("Harmonic prediction: the tide worked out from its astronomical
     constituents", docs.html's glossary). It names what the phase stands
     on, as "Classified" does the Pattern box's; the day's pair the fold
     quotes is the card's own turns with the departure, as docs.html says.
     Laid out as the Today box's pills, "Predicted" the lead.
   - **The line is the first sentence of the Forecast fold's Today
     paragraph**, the phase without its full stop ("Building toward
     springs"), and **the fold the rest of that paragraph**, word for word
     (owner's request), set as the Pattern box's sentences. Both come from
     `phaseToday`, which `tidePhaseText` now builds its Today paragraph
     from, so the two cannot drift; the generated wording is unchanged.
     Today at Coronado, by the reader's real now.
   - **A mark of the swings** in the Pattern box's symbol column (owner's
     pick of the mock's two, "use the marks"): two waves, big for spring
     tides, small for neap tides, growing toward springs, shrinking toward
     neaps, each drawn with its ink's middle at y = 8 as the Pattern marks
     are, in their grey and stroke.
   - **Open state as the Pattern box's** (owner's call): shut by default,
     kept through the visit (`KEEP.phaseBoxOpen`), its own, apart from the
     Forecast fold's `PHASE_OPEN`.
   - **No caret without a rest** (owner's OK): a day with no Moon sentence
     has the line alone, no tap and no fold, on the foot as a shut box sits.
   - Measured in Chromium at 320, 390 and 1440 px: 14.00 under the Today
     box (Pattern's 14 under the shore box), title to line as Pattern's
     (21.2 box px both), the foot the same shut and with no fold. Not
     measured on WebKit.

   **On Forecast** (owner's request and calls, 2026-12-21, after PR #306;
   built without a mock: the same box):

   - **Under the 24 hr box, replacing the fold** at the card's foot; the
     picked hour's day at Coronado, none under an earlier run's hour, as the
     fold. The fold's code, its open state (`PHASE_OPEN`), its styles and
     `SHOW_LIVE_PHASE` went with it; `tidePhaseText` became `phaseToday`
     and `phaseLater`, which `forecast.tidephasewording` runs.
   - **Pills "Astronomical" alone** (owner's pick of two offered): the
     24 hr box says no "Predicted" either, everything on the tab being a
     model.
   - **The line the phase; the fold the rest of the day's paragraph, then
     the next spring or neap and the one after** (owner's request: "all
     the phase text beyond the first paragraph", the Moon's sentence kept
     on the owner's yes), set as the Pattern box's sentences, **without the
     dots** between them and **with each heading folded into its first
     words** (owner's request): "Spring tide around Dec 24, coinciding
     with …", "In late December, neaps at last quarter moon (Dec 30) and
     with declination growing, …". The bare "at last quarter" became "at
     last quarter moon", as the day's paragraph names it (owner's question,
     "I thought last quarter was referring to the moon?"), so a quarter is
     never read as the calendar's; the comma after "neaps" came out.
   - **One open state for both tabs** (`PHASE_BOX_OPEN`), as the fold had
     one; the LIVE box unchanged.
   - **Follow-up, same day** (owner's requests): the fold's paragraphs
     6 px further apart than the Pattern box's sentences (7.75 box px
     against 1.75, the Phase box alone); "an 8.9 ft swing", the article
     by how the number is said (`article`: "an" before 8, 11, 18 and
     80-89); and the picked day named where "that day" / "that week"
     were: "highs of … on Dec 23", "smaller extremes than Dec 23's", and
     "today's" when it is today at Coronado -- the build compares the later spring
     or neap's range with the picked day's own (`now_size`), never a
     week's.
   - Measured in Chromium at 320, 390 and 1440 px: 14.00 under the 24 hr
     box. Every other styled element on both tabs (64 at a phone's widths,
     60 wide) computes the same as before the fold's CSS came out, the
     `:not(.phase-entry …)` guards' specificity included. Not measured on
     WebKit.

   **One phase per day, read at noon** (owner's report, 2026-12-21: LIVE said
   "Spring tides" and Forecast "Building toward springs" of the same day).
   Until then today was read at the build's own time and every other day at
   noon. The spring peaked on Dec 25 at 01Z, so its 72 h window opened at
   5 PM Pacific on the 21st: LIVE's build fell after that, Forecast's
   before. `tidephase.block` and `summary` now take no `now`: every day,
   today included, is read at noon Pacific, which is where `PHASE_WINDOW_H`
   was measured. The phase, the Moon's declination and the later paragraphs'
   comparison no longer change within a day.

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
- **Since 2026-12-03 the modelled thing is the day's curve, not a line**: the
  turn line went (below, "The Tide card's curve in a box"), and the curve's
  box says `Predicted` in its title row. The rule stands with a new object:
  the one predicted thing on LIVE is labelled where it appears.
  Since 2026-12-04 the box also opens with the next turn, counted down
  ("Low turn in ~47 min."; below, "The next turn counted down"): in the
  same labelled box, never beside the measured rate.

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
  keyed by the element's `data-brief-tide="fc"`. (Its tap, kept open apart
  from LIVE's, went on 2026-12-03: below.)

## The Tide card's curve in a box, no tap, no turn line (2026-12-03)

- **The curve's tapped line is gone on both tabs** (owner's request,
  2026-12-03): "Predicted · NOAA 9410170 · departure +1.6 ft" under the
  curve, and its tap with it. The curve is a picture (`role="img"`, its
  screen-reader label unchanged), not a button; `briefTides` builds no
  `when`, and the `#conditions` click wiring it alone used went.
- **The departure is the one thing kept, now in a pill.** Forecast's title
  row reads **"Harmonic +1.5 ft | NOAA 9410170"** (`harmonicPill`), where it
  read "Harmonic", tapped "Departure +1.5 ft"; its tap now shows **"Updated
  Dec 3 at 5:48 AM"**, the build's `generated_utc` (an earlier run's hour:
  that entry's), as the Swell and Wind cards' do: the build measures the
  departure over the 72 h before it runs and works every hour out then. No
  departure reads "Harmonic" alone (2026-10-15's rule); an hour with no tide
  "Harmonic" with no tap.
- **The curve in a box of the Swell card's Offshore design** (`tideBox`;
  owner's design, B of two mocked, over A, which kept the turn line inside
  the box). LIVE: **"Today"**, pills **"Predicted | Harmonic +1.6 ft"**.
  Forecast: **"24 hr"** (owner's title; the curve is the 24 h around the
  picked hour), no pills: the card's own title row says the rest.
- **No turn line on either tab** (owner's pick, with its two caveats): the
  curve's first turn in ink is the next one, and a line said it again. Late
  in the evening, once the day's last turn has passed, LIVE's next turn is
  tomorrow's and nowhere on the card; the owner accepted that. (Since
  2026-12-04 the countdown line names it: below.) `turnLine`,
  `nextTurn` and `turnClock` went with it; the build still reads the
  direction off the next turn (`now.py`), and `NOW.tide_turns` stays in the
  payload unread.
- **The curve runs to the box's side edges, its labels 5 px inside them**
  (owner's request, 2026-12-04, from a mock of the box's 11 px, 5 px and
  none): `.tide-box > .tide-day{margin:0 -11px}`, and `BRIEF_TIDE_INSET` holds
  each height and time 5 px in (`briefRow` takes the inset; the sun strip
  passes none and is unchanged). The chart is 2 px narrower than it was (the
  box's border): 258 px on a 320 px phone, 328 at 390.
- **Measured on the 75 days of 19 Sep-6 Dec with three or more turns**, with
  the page's own `briefTideChart` at every layout's width (258, 298, 328,
  330, 333 px): no label off the chart, no two times within 4 px, no height
  on a time, every label at least 4.7 px (painted box) from the edge from
  298 px up. **On a 320 px phone (258 px) four times do not fit inside the
  inset on 18 days**: `briefRow` lets them spread into it, the nearest 0.5 px
  from the box's border, never past it. "Both" heights overlap on 9 days at
  258 px (7 at 260 before; the known "Both" crowding).
- **The box sits as far under the reading as the Swell card's tabs box under
  its headline, on the same tab** (owner's request), measured painted at
  390 px in Chromium from descender-free ink to the box's border: Forecast 17
  px as its Swell card, LIVE 20 as its own (LIVE's Swell headline sits 3 px
  higher over its box): `.offbox.tide-box{margin-top:9px}`,
  `.tide-val + .tide-box{margin-top:13px}`. A first measurement read the
  Swell card's "holding" and gave LIVE 18: a descender, not the gap.
- **LIVE's departure is now the coast's** (`briefing.tide_story`), as the
  Forecast hours' always were (`live.py`): both curves add the bay's
  departure and scale the sum by `tidesite.RATIO` (0.944), but the Briefing
  reported the bay's own figure, ~6% over what its curve added. Seen as
  "+1.6 ft" on LIVE beside Forecast's "+1.5 ft" on 3 Dec; the rest of a
  difference between the tabs is the two builds' own 72 h windows.
- **The day lighter than its box, and the curve further under the title**
  (owner's requests, 2026-12-04, after the merge). The curve's band, from its
  top to the shading's foot, is drawn in the card's own colour (`--card`,
  `<rect class="day">` under the nights), so the box's `--paper` frames it
  and the nights, still ink at 4%, sit near the box's tone; `--card` is the
  lighter of the two in the dark theme too, where white would not be. The
  band's top edge is 12 px painted under the title's ink, the Offshore box's
  title-to-first-line (measured there 12, in the title's own columns): 4 px
  more under LIVE's row of pills (was 8), 5 under Forecast's title alone
  (was 7; a row with no pills is 1.9 px shorter). The reading-to-box gaps
  are unchanged (re-measured, 20 and 17).
- **Nights in the box's own colour** (owner's pick from a mock, 2026-12-04):
  `.brief-tide .night{fill:var(--paper)}`, for 4% ink over the day. In the
  light theme the two were within a shade; in the dark theme ink is light,
  so the shaded nights came out lighter than the day, backwards. Now the
  day is the one lighter band in both themes and the nights are the box.

## The next turn counted down, in LIVE's Today box (2026-12-04)

- **"Low turn in ~47 min."** (owner's request, "Low turn ~ 40 m" after the
  measured rate; then owner's picks from two mocks). A line of its own at the
  top of LIVE's Today box, set as the Offshore box's "No W or NW swell
  rising.": 15 px grey, the turn and the time in ink (`briefNum`). Hours as
  the page's ages say them, "High turn in ~2 h 7 min.", "~3 h"; "min" and
  "h", never "m", which is metres on this page. LIVE only: Forecast's box
  would count from the picked hour, not from now. No turn ahead, no line.
- **Where, and why there** (first mock: A in the headline after the rate, B
  a line under the reading, C a pill in the box's title row; then the
  owner's own placement, mocked at the box's top and foot; top picked).
  Measured in Chromium, Archivo loaded: after the height and the rate the
  headline has 107 px left at 320 px imperial, 159 at 390, 124 in metric
  and 25 in "Both" at 390, against 125-157 px for the countdown, so in the
  headline it wrapped almost everywhere and at 390 imperial moved between one
  line and two through the day. In the box it is one line everywhere (121 to
  148 px in 236 px or more), and it keeps both LIVE rules as they stood:
  the one predicted thing sits in the box that says `Predicted`, and no
  predicted word sits against the measured rate. The line sits 12 px painted
  under the title's ink, as Offshore's does, and the curve's top 12 px under
  the line's ink, as it was under the title's (`.tide-box > .tide-turn`,
  measured 11.5-12.5 px, pixel rounding, at 320, 360, 375, 390, 430, 768,
  1366 and 1920 px). The box is one line taller.
- **CO-OPS's turns, on the reader's clock.** `NOW.tide_turns` (the open
  coast's times, 3 min before the gauge's), never found in the curve
  (§"Fetch the turns"). `turnCountdown` takes the reader's `Date.now()`,
  never the build's (BRIEFING §18), and `tickTurn` redraws it each second
  with the countdowns, so it moves on as turns pass under an open page and,
  late in the evening, names tomorrow's first turn, which the curve does not
  show. The build now keeps a turn in the list `now.TURN_PAST_MIN` (10 min)
  after it passed, so a build that had just watched one pass can still say
  "now" for it. A prediction is never aged or greyed.
- **To the minute, with its "~"** (owner's picks): counted up to the next
  whole minute, "~7 min" at 6 min 30 s. **"now" from 5 min before the turn
  to 5 after** (owner's pick of 5 over 10), then the next turn.
- **What the "~" and the 5 min stand on** (`forecast.turntiming`, measured
  2026-12-04 on 280 ordinary turns, 18 Sep-4 Dec; storm hours apart, as
  BRIEFING §64). For each predicted turn with every 6-minute sample in the
  2 h either side, a parabola through the gauge's readings and one through
  the harmonic prediction at the same instants; the miss is the difference
  of their vertices, so what the fit does to an asymmetric turn cancels.
  The water turns a median **+1.1 min** after CO-OPS's time, **2.8 min**
  from it typically, **9 in 10 within 8.5 min**, worst 39. **Within 5 min:
  75%; within 10: 92%; within 15: 97%.** By how sharp the turn is (how far
  the prediction moves in the 2 h either side): over 30 cm, 115 turns,
  typical 1.6 min, worst 7.6; 20-30 cm, 93, 3.1, worst 10; 10-20 cm, 55,
  4.9, worst 25; under 10 cm, the flat small turns of the mixed tide, 17,
  typical 12, worst 39, where the water hardly moves for an hour and there
  is no one moment of turning. The method's own uncertainty (the same turn
  fitted over 60 and 120 min) is 1.6 min typically, 6.3 at the 90th
  percentile, so the real miss is if anything smaller. **Nothing is
  calibrated**: a constant offset would remove about a minute and change
  nothing on screen; the rest is scatter. `tests/test_turntiming.py`
  re-measures it (~1 s) and fails if the 5 min window stops covering 7
  turns in 10 or the median drifts 3 min.
- Not changed: the rate's slack rule. For 30 min after a predicted turn the
  rate says "slack" while the line has moved on to the next turn, which is
  what both say: the gauge's last 30 minutes span the turn, and the next
  turn is the next one. On the rare readings that run against the next turn
  (bay seiches, 0.03%; more in storms) the card shows "▲ … Low turn in ~2 h":
  the measured direction, and the predicted turn in its labelled box.

## The turn line's signal, and the curve's times 10 px apart (2026-12-04)

- **A signal at the line's start, no full stop** (owner's request, "like the
  signal icon for the offshore lines", a downward-into-upward swooping arrow
  for a low and the opposite for a high; A of four mocked: a plain swoop
  with an arrowhead, over B the swoop with the turn's dot, C over or under a
  level line, D an angular V). `TURN_SIGNAL`: a 16 px swoop, its arrowhead at
  its end, in the Offshore signal's class, grey and 1.3 px stroke
  (`.brief-signal`, round joins for the arrowhead) and its grid
  (`.off-swell`: 16 px, 8 px gap). "Low turn in ~47 min", "Low turn now".
  The words' spacing re-measured with the grid: 12 px painted under the
  title's ink and the curve 12 px under the words' (`.tide-turn` up 0.5 px;
  12.0 at 320, 390, 768, 1366 and 1920 px, the curve 11.6-12.2).
- **The curve's turn times 10 px apart on a screen 390 px wide or more, 8
  under it, both tabs** (owner's request, "a wider minimum distance between
  them for readability"; 8, 12, 16 and 20 px mocked; owner's pick, 10 at
  390+). `briefTimesGap`, a `(min-width: 390px)` query, because the chart's
  width does not follow the screen's: a 700 px tablet draws a 299 px chart
  and a 1366 px desktop 298, a 360 px phone's, while a 390 px phone draws
  328. Measured with the page's `briefRow` and `briefTextW` on the archive's
  84 whole days (19 Sep-11 Dec, CO-OPS's turns at the coast's times): at 10
  px no time leaves the chart's 5 px inset at any chart width a 390+ screen
  draws (298, 299, 328-333, 345, 368, 424, 461, 530); 12 and 16 px would
  have too, 20 would not at 298 (20 days into the inset). A 320 px phone
  cannot widen it: on the 70 days with four turns the times fill its 258 px
  chart at 8 px (12 px runs past the chart on 51 days, 16 on 70). Painted
  in Chromium, today's tightest pair is 7.9 px apart at 389 px and 9.9 at
  390, LIVE and Forecast alike. The sun strip shares `briefRow` and keeps
  `BRIEF_ROW_GAP` (8).
- **The heights and times regular, the times as far in as the title row**
  (owner's picks, same day, from a mock of all four weights: both bold as
  they were, heights only, times only, neither; "neither" picked). Both in
  Archivo's 400, measured in it (`briefTextW`); passed turns stay grey and
  metric in "Both" stays grey. **The times 10 px inside the chart**
  (`BRIEF_TIME_INSET`; owner's request "to match the other title
  elements", the heights keeping their 5): painted in Chromium, a time's
  ink 11.0 px from the box's border, the title row's 11.0-11.5, at 320,
  390, 768 and 1366 px on both tabs; the heights 5.3-5.5. **On a 320 px
  phone the four times cannot keep 10 on 38 of the archive's 84 days**;
  the room they leave is shared by both sides (`timeRoom`), so they sit
  5.1 px from the edges at worst, 5.6 at the 10th percentile. `briefRow`
  alone pushed them to 0.2 px on the left while the right kept its 10. On
  every chart from 298 px up the 10 px holds on all 84 days, and on every
  chart and in both unit settings no time is off the chart, on a height or
  on another time (the days' curves rebuilt from the hourly prediction and
  drawn with the page's `briefTideChart`).

## The Briefing's rows a break become one line (2026-12-10)

The rows `briefSeaLines` drew (above) are gone. One line under the strip
names only the breaks behind Point Loma and their minutes; its tap gives
each break's season and until when, month first ("Feb 25"). The strip now
prints LIVE's sea-horizon times. Full record: briefing.md, "The sun: one
line of differences, its seasons on tap (2026-12-10)".

## Wind regimes: a report, not a card (2026-12-10)

The owner asked on 2026-12-02 whether the wind could be classified by the
pattern driving it -- Santa Ana, pre-frontal southerly, Catalina eddy, sea
breeze, "trade winds" -- and on 2026-12-10 said to do it with the collectors
it needs, the eddy's included, measuring first: rules over years of
measurements, scored against labels a forecaster wrote, and nothing on the
page until they hold up. BRIEFING §65 has the numbers; `docs/wind_regime.md`
is the report (`python -m forecast.windregime --out docs/wind_regime.md`),
which reports and never edits.

- **Trade winds are not a class.** Coronado (32.7° N) is north of the
  trade-wind belt; the steady wind here is the north-westerly on the Pacific
  High's eastern side. The report counts how often NWS San Diego's
  discussions name trade winds.
- **The Santa Ana gradients are the ones NWS San Diego quotes.** Its 2025
  discussions cite SAN-TPH (San Diego minus Tonopah) 19 times and SAN-DAG
  (minus Daggett) 15, sea-level pressure, negative offshore; so those are
  the stations, not a gradient picked from the literature. The report checks
  its own differences against every value a discussion quotes as current.
- **The eddy's stations are the Bight's coast to the north**: KCRQ, KSNA,
  KLAX, whose wind turns southerly at night and in the morning under the
  eddy, and SAN-LAX along the coast. The literature's other signs (a
  deepening marine layer, low cloud) are reported beside the call, not used
  in it.
- **Sources.** History from the Iowa Environmental Mesonet (IEM), which
  keeps every station's METARs and every NWS product back decades, so none
  of it was "archive it now": `collector.metarhistory` ->
  `data/wind/history/{STATION}.csv` (KNZY.csv's columns, 2021 onward, never
  touching the live files); live, the six regional stations through
  `collector.wind --station` on Actions, as KNZY; labels through
  `collector.afd` -> `data/regime/afd/` (each discussion's id and time, and
  its sentences naming a regime, verbatim; the full text stays at IEM) and
  `collector.vtecwind` -> `data/regime/vtec/` (each wind or Red Flag warning
  and advisory, its zones and span, and its own headline and WHAT/WIND
  bullet). IEM answered from a session on 2026-12-10; no allowlist change
  was needed (the owner had approved one).
- **IEM's listing is not all the station's reports.** It mixes in rows it
  built itself in METAR form: `MADISHF` (MADIS's five-minute data, eleven or
  twelve an hour) and `IEM_GHCNH` (an hour filled from NCEI's GHCN-hourly,
  written `METAR SAN ...`). Both are dropped and counted by a tag in the
  report's own text, and a report must name the station's ICAO id first.
  IEM also rate-limits ("Too many requests from your IP address") after about
  a dozen quick requests: every collector pauses and retries.
- **Two archives of the same station disagree, a little.** Where IEM's KNZY
  and `collector.wind`'s overlap (18 Sep - 9 Dec 2026), 96.6% of 2,034
  shared reports are identical and 99.85% carry the same wind; the rest are
  a report and its correction (on 11 Oct 04:52Z, 310° 14 kt in ours, 210° 5
  kt in IEM's). The live row wins where both hold one; each archive has hours
  the other lacks (5 and 17), and a merged hour is a report, not a fill.
- **The rules** (`forecast.windregime.classify`), one regime an hour, first
  that holds: Santa Ana (either gradient offshore past its threshold);
  pre-frontal (KNZY's pressure fell over 12 h and its wind is SE-WSW and
  fresh); post-frontal (pressure rose, NW and fresh); tropical (dewpoint
  18 °C and up, wind E-SSW); eddy (at least two of the three coast stations
  southerly at night or in the morning, no rain, pressure not falling);
  calm; sea breeze (10-19 local, S-NW: KNZY's sea is west and south); onshore
  flow (S-N otherwise: the Pacific High and the marine layer, light at night);
  land breeze (night, light, NNW-SE); other. A rule needing a quantity the
  hour lacks does not hold; nothing is filled.
- **Fitted on 2021-2023, scored on 2024-2026.** Every threshold the report
  sweeps is chosen on the train years alone against the discussions' label;
  the test years are scored once, as is.
- **The labels are words, not observations.** A discussion speaks for the
  whole office's area and for the days ahead, can say "no Santa Ana winds",
  and the eddy in it is mostly a cloud forecast; a warning's direction is
  the forecaster's for its zones, mostly mountains, valleys and deserts. A
  label day is counted only where the label's own source covers the day (a
  day with no discussion is a gap, not "no mention"). The scores are
  agreement with NWS, never accuracy.
- **The eddy's thresholds were chosen, not fitted.** Against the
  discussions' "eddy" the train years' F1 is flat (0.34-0.35) from one
  coast station at any speed to two at 3 kt: the label is mostly a cloud
  forecast and cannot tell them apart, and the loosest setting calls an
  eddy on 640 of 1,086 days. Two of three stations at 3 kt is the
  circulation along the coast rather than one station's local wind.

### Measured, 2026-12-10 (BRIEFING §65, `docs/wind_regime.md`)

- **Santa Ana, by the gradient alone, is classifiable.** Every day NWS
  San Diego warned of a north-to-east or Santa Ana wind for San Diego's
  coast or valleys, the rules called it: 58 of 58 on the train years, 26
  of 26 on the test years (any zone: 98%, 80%). Against the discussions,
  61% / 72% on the train years and 45% / 73% on the test years (of the
  rules' days named, of the named days called). On days SAN-TPH reaches
  -12 hPa the discussions name it 98% of the time; at -8 to -10, 52%;
  above -2, 4%. (Corrected 2026-12-11, below: first published as 66% / 59%,
  53% / 54%, 82%, and 100% / 60% / 12%.) The F1-best threshold (-5 hPa) is broad -- a third of winter's
  hours -- so the strength is the confidence, and a weak offshore
  gradient is not yet a Santa Ana in NWS's words.
- **"Santa Ana" as a place is not the wind** (found 2026-12-11, while
  fitting the tiers). The discussions' list of products in force names the
  zone "Santa Ana Mountains and Foothills", so every Flood Watch there
  counted as NWS naming a Santa Ana now: 160 of the 542 days the label held
  (30%), and a 16% base rate on days with no offshore gradient. 21 of the
  23 warnings naming "Santa Ana" did so only as a place. Place names are
  struck before the test (`windregime.names_santa_ana`) and the products
  section is not read, the warnings being their own label. The fitted
  threshold, the warnings' 58/58 and 26/26 and every other class's scores
  held; the discussions' Santa Ana figures above are the corrected ones.
- **At KNZY a Santa Ana is mostly not an offshore wind.** Under an
  offshore gradient KNZY's wind is offshore at 5 kt or more in 19% of
  hours (9% otherwise), median 4 kt, median humidity 68% (78%), under 30%
  in 11% (1%), and the afternoon is still onshore three times in four (91%
  otherwise). For the breaks that is a weaker sea breeze and light morning
  offshore, not an offshore gale.
- **Pre-frontal is called rarely and agrees moderately**: 20 and 25 days
  in three years; 65% / 56% of them in discussions naming a front now,
  catching 31% / 20% of those days.
- **The eddy agrees weakly**: 31% / 20% of the rules' days named, 37% /
  32% of the named days called. The rules' eddy hours do have more low
  cloud at KNZY (ceiling under 2,000 ft in 44% against 27%) and a higher
  SAN-LAX (+1.1 against +0.7 hPa), so the call is not empty, but nothing
  here verifies it.
- **1 Dec 2026's evening is the gradient's failure case**: behind the
  front SAN-TPH went to -5 to -6.6 hPa with a humid (77-87%) E-ESE wind at
  KNZY, and the rules call 17:00-00:00 Santa Ana. NWS's discussions did
  not name it; "weak offshore flow" appears on the 3rd, as a forecast.
  Requiring humidity under 70% or a 12 h tendency of -1 hPa or more would
  have stopped it, and each lowered the train years' F1.
- **Nothing reaches the page** without the owner's call, and none of
  these figures is accuracy: they are agreement with NWS's words.

### The owner's calls, 2026-12-11 (handoff item 44)

- **It reaches the page, in a box on the LIVE Wind card**, which the
  per-break shore line and the wind rose move into. The box is designed
  with the owner before anything is built.
- **The classes shown**: the Santa Ana in two tiers, the pre-frontal
  southerly, tropical, and KNZY's own sea breeze, onshore flow, land breeze
  and calm. The eddy stays in the report until it has a label that is not a
  cloud forecast (a sounding or a profiler).
- **The box says where the call and NWS part.** When the measurements show
  a pattern NWS San Diego is not naming, and when NWS names one they do not
  show, the reader is told. NWS's words (a discussion's present-tense
  sentences, a warning in force) are a third kind of source on the LIVE
  tab, neither a measurement nor this project's, and carry their own label
  and time. 1 Dec 2026's humid evening is the worked case: "offshore flow"
  by the gradient, not named by NWS.
- **The two tiers mean NWS's words.** The measured SAN-TPH / SAN-DAG
  difference always makes the call and is shown in the box; the fit only
  places the line between the tiers. "Offshore flow" is fitted to the
  discussions' offshore-flow sentences, "Santa Ana" to their Santa Ana
  sentences, on 2021-2023, scored once on 2024-2026, so the box's words and
  NWS's are compared like with like. **Where the lines go: "more often than
  not"** (owner's call, the same day, over F1): a tier's word is the
  one NWS uses on most days at that strength, read band by 1 hPa band on
  the strongest value the gradient held for three hours. A first look, on
  the label before its place names were struck, put "Santa Ana" near
  SAN-TPH -7 and "offshore flow" near -5; on the corrected label about -8
  and -5 (SAN-DAG -3 and -1). F1 would have put them at -5 and -3, where
  NWS names Santa Ana on under half of the weakest days, and the box would
  say "NWS not naming it" on most of them by construction. The fit and its
  test-year score are the tiers' PR's. Not the warnings (a Santa Ana only at
  warning strength would disagree with the discussions by construction),
  not a line read by eye off the strength table (never tested on unseen
  years).
- **The 48 h staleness alert watches KNZY, the six regime stations' live
  files and the discussions** (`collector.staleness`). Not the warnings:
  they are issued when there is weather, so weeks without one are normal.
- **The collectors and the report merge first**, so the forward collection
  starts; the tiers and the box follow in a second PR.

### The two tiers, measured (2026-12-11, `docs/wind_regime.md` "Two tiers")

(On the label before its "now" rule was fixed; refitted 2026-12-13, "The
"now" label fixed, and the tiers refitted" below. The figures here are the
first ones, kept.)

`windregime.tier` / `tier_days`, report only; `classify` still has one
Santa Ana class until the box is built. A day's strength is the strongest
value the gradient held for three hours; a 1 hPa band of fewer than 10 days
neither stops the line nor extends it (`majority_line`).

- **The lines, fitted on 2021-2023**: "Santa Ana" at SAN-TPH -8 hPa or
  SAN-DAG -3; "offshore flow" at -5 or -1. SAN-DAG reaches a Santa Ana at a
  smaller difference: at -3 to -4 NWS names Santa Ana on 60% of days.
- **Each tier's days, 2021-2023 / 2024-2026**: Santa Ana, 158 / 131 days,
  NWS says Santa Ana on 79% / 66% and nothing offshore on 8% / 10%.
  Offshore flow, 161 / 146 days, NWS names something offshore on 60% /
  49%: the lower tier's majority does not hold on the test years (its
  margin band, -5 to -6, 60% / 43%). Neither tier, NWS names Santa Ana on
  7% / 4%.
- **The other way**: of the days NWS names Santa Ana, 53% / 58% fall in the
  Santa Ana tier, 22% / 22% in offshore flow, 24% / 20% in neither; of
  the days it names offshore flow alone, 42% / 45% in neither. That is how
  often the box would say NWS is naming what the measurements do not show.
  Some of it is a forecast sentence that says "today" about something
  else; that is not separated yet.

### The lower tier's 49%, looked at (2026-12-12)

Scripts in the session's scratchpad, not committed; the figures are from
`windregime`'s own functions on the archive as of 12 Dec.

- **The lines are not where the 49% comes from.** Fitted by the same
  majority rule on all six years at once, every line lands where 2021-2023
  put it: SAN-TPH -8 / -5, SAN-DAG -3 / -1. The pooled margin band, SAN-TPH
  -5 to -6, is 52% (126 days).
- **The year-to-year drift is in the margin, not the label.** The lower
  tier's days named offshore or Santa Ana, year by year: 71%, 60%, 52%
  (2021-23), 43%, 60%, 48% (2024-26). On days at -10 hPa or stronger NWS
  named Santa Ana 84-100% in every year, and on days above 0 named
  something offshore 6-10% in every year, so NWS's wording did not shift.
  At -5 to -8 hPa, 68-71% in each train year, 44% / 62% / 54% after.
- **The label counts forecasts as "now".** `windregime.PRESENT` passes a
  sentence that says "continue", "today" or "currently" anywhere, so
  "a prolonged period of offshore flow that will continue into next week"
  (6 Jan 2026) and "a robust surface high is currently forecast to develop
  ... on Saturday" (4 Jan) count as NWS naming it now. A first, crude
  check, not validated: striking sentences that also carry a future word
  (will, expected, forecast, potential, chances, a weekday, next week, ...)
  takes the days NWS names Santa Ana while neither tier holds from 24% /
  21% to 9% / 2%, and the lower tier's named share from 60% / 49% to
  28% / 21%. The filter is too blunt to use ("Santa Ana winds expected
  today" is NWS naming today's event), but it shows that most of the box's
  "NWS names one the measurements don't show" would be NWS's forecast, and
  that the tier lines were placed against a label that mixes the two.
- **NWS San Diego's discussions** (2026, 1,893): every one carries a
  DISCUSSION section; between issues, median 4.3 h, 9 in 10 within 7.6 h,
  99 in 100 within 9.8 h, the longest 11.5 h.
- **A gradient is missing in about one hour in twenty** (2024-26: SAN-TPH
  5.4%, SAN-DAG 5.5%, both 0.5%; the longest run with neither, 54 h). The
  two agree on the tier in 82% of hours with both.

### The box, proposed (2026-12-12; mock "Nado Waves mock: the wind-pattern box")

Not built. For the owner's calls; the open questions are listed last.

- **On the card**: the reading stays the headline (KNZY's METAR, its pills
  and countdown as now). Under it the **Pattern** box, the Offshore and
  Today boxes' design: title "Pattern", pills "*hour* | Classified". In it,
  the class in its own words, the per-break shore line and the rose beside
  them (moved out of `windReading`), then the gradient line, "SAN-TPH -6.2
  · SAN-DAG -2.0 hPa", shown in every class. Then **NWS San Diego**, with
  its own pills, "*issue time* | Discussion": the pattern it names, a mark,
  and any wind warning in force for San Diego's coast or valleys
  (CAZ043 / CAZ050) with its end. No NWS row when NWS names nothing the
  box compares.
- **The words**: Santa Ana, Offshore flow, Pre-frontal southerly, Tropical,
  Sea breeze, Onshore flow, Land breeze, Calm. Pre-frontal and tropical
  carry the measurement that made the call ("pressure down 6.1 hPa in
  12 h", "dewpoint 66°F (19°C)"). The eddy and post-frontal rules are
  skipped for the box, so their hours read as the next rule that holds;
  "other" reads "No pattern called".
- **What it compares**: the Santa Ana tiers against NWS's "Santa Ana" and
  "offshore", pre-frontal against "front", tropical against "tropical"; the
  KNZY classes against nothing. **NWS's words are the latest discussion
  only**, its present-tense sentences, the products section and place
  names struck as in the report.
- **The marks**: ✓ NWS names a compared pattern; ≠ (red) a parting, the
  measurements showing a compared pattern NWS's latest discussion does not
  name, or NWS naming one the measurements do not show; ◷ not comparable
  yet. **A parting needs a discussion issued after the pattern began**:
  before one, "No discussion since it began" (1 Dec, 8 PM: offshore flow
  from 5 PM, the latest discussion 11:47 AM). Different words on the same
  side (offshore flow here, "Santa Ana" from NWS; 12 Dec, 7 AM) is not a
  parting; NWS's word is shown.
- **Staleness, each part by its own source**: the class by its hour (KNZY's
  routine report), grey past `STALE_HOURS`; the gradient by its stations'
  hour, and with neither difference in, "Gradient not in since ...:
  offshore flow not checked", and NWS's naming shown unchecked (◷), never
  as a parting; NWS's row by its issue time, grey past 12 h (the longest
  gap measured, 11.5 h, plus a collection); a warning by its own end time.
- **now.json** gets `wind_regime`: `hour_utc`, `regime`, `measure` (the
  tendency or dewpoint shown), `gradient` {`san_tph_hpa`, `san_dag_hpa`,
  `observed_utc`}, `lines` {`santa_ana`: [-8, -3], `offshore_flow`:
  [-5, -1]}, `since_utc` (when the class began), and `nws` {`product_id`,
  `issued_utc`, `named` (classes), `warnings` [{`kind`, `zones`,
  `until_utc`}]}, then `comparison`: `agree` / `parting_measured` /
  `parting_nws` / `not_yet` / `none`. Nothing filled: a missing difference
  is null. `standing_on` gains "wind pattern" (CLASSIFIED, from KNZY and
  the KSAN / KTPH / KDAG sea-level pressures; fitted to NWS's words,
  agreement, never accuracy) and "NWS San Diego" (THEIR WORDS, neither a
  measurement nor this project's).
- **The vocabulary test**: the eight words and no others in the box;
  "eddy", "trade" and "post-frontal" nowhere on LIVE; no percentage in the
  box (agreement figures live on docs.html, as agreement with NWS); no
  verbatim NWS sentence on LIVE unless the owner picks the tap (question
  3); every NWS line under an "NWS San Diego" label with a time; the
  parting strings pinned; `wind_regime.regime` never "eddy" or
  "postfrontal"; a missing difference null, never 0.
- **Open, for the owner**: (1) the label before the 49% call (fix "now"
  first, by hand-reading a sample, then refit and re-score; or keep the
  lines and hold back the "NWS names one the measurements don't show"
  half until it is fixed); (2) NWS inside the box (A) or a box of its own
  (B); (3) NWS's word only, or its sentence on a tap; (4) pre-frontal
  against "front" only (scored) or "front" or "southerly" (unscored: 1 Dec
  9 AM names only "southerly winds"); (5) the gradient in hPa unconverted,
  as NWS quotes it, an exception to `dual`; (6) eddy and post-frontal hours
  read as the next rule, "other" as "No pattern called".

### The owner's calls on the proposal, and round 2 (2026-12-13)

- **(1) Fix the label first.** The "now" rule is measured against a
  hand-read sample, the lines refitted on 2021-2023 and 2024-2026 scored
  once, and the 49% question asked again on those figures.
- **(2) NWS inside the Pattern box. (3) NWS's word only**, never its
  sentence, on LIVE. **(4) Score "front or southerly"** against
  pre-frontal before deciding what counts as NWS naming it. **(6) Eddy and
  post-frontal hours read as the next rule**, "other" as "No pattern
  called". **(5) hPa in every Units setting** (owner's call, same day, from round 2's
  three versions): the number NWS quotes as "mb"; in inHg the lines are
  hundredths of an inch. A stated exception to `dual`, pinned by test.
  (Reversed 2026-12-24: "The Pattern box's pressures follow the Units
  setting", below.)
- **Round 2's layout** (owner's notes on round 1): the shore line no longer
  changes with the picked break and the rose is gone. The breaks are their
  own area under a rule at the box's foot, North, Center, South as on the
  Swell card, each name above its side. The NWS line sits under the
  gradient, above the rule, with no "NWS San Diego" title: its pills say
  "*time* | NWS Discussion"; a warning in force reads "NWS Wind Advisory,
  valleys, to noon Mon". **The gradient is drawn as two gauges**, "Desert
  air pressure against San Diego's": Tonopah, Nevada and Daggett, Mojave,
  each with the desert's pressure above or below San Diego's ("6.2 hPa
  higher"), a dot on a bar whose offshore and Santa Ana zones (sand, deep
  sand) sit at the same place on both. The scale is piecewise per station
  (Tonopah's zones start at 5 and 8 hPa, Daggett's at 1 and 3), so the
  bar reads as meaning, not one hPa axis; the number is the reading.

### The "now" label fixed, and the tiers refitted (2026-12-13, handoff item 44)

The owner's call (1) above, done; report only, nothing on the page. Evidence:
the notes' `evidence/2026-12-13-regime-now-label/` (samples, labels, rules
v1 and v2 kept verbatim, every script). BRIEFING §65 "The 'now' label,
corrected".

- **Labels first, then the rule.** 300 (class, local day, sentence) units,
  seeded and stratified (Santa Ana, offshore, front, southerly, tropical x
  train / test years x the old rule passes / not), hand-labelled blind to
  stratum before any new rule existed: now (the issuing local day), later,
  past, or not about the pattern. Committed before the rule.
- **`windregime.about_now`** replaces `PRESENT` in the label (`PRESENT` is
  kept, measured against). A sentence is read part by part (a "Key Points:
  * ... *" list reached the archive as one sentence), and in each part
  naming the class, by the time expression NEAREST the class's word: the
  issuing day ("today", "tonight", "currently" but not "currently forecast",
  "has developed"; "the morning" only before noon) or a later one
  ("tomorrow", another weekday, "next week"; not one that only ends a span,
  "through Friday"). The issuing day's own weekday counts as neither: in a
  Thursday discussion "on Thursday" is most often next week's. With no time
  expression, a continuing word ("continues", "will continue") counts only
  without a hedge ("would", "possible", "expected"), a start ("initiates",
  "will develop") or a negation. Struck before it, as "Santa Ana" the place
  was: "Santa Ana" in a list of places ("the Santa Ana and San Bernardino
  mountains", 21 distinct sentences found in the sample), a southerly or
  offshore flow aloft, a swell from a tropical storm (`names_wind`).
- **Measured.** Sentence units, weighted to the population, precision /
  recall for "now": the old rule 65% / 60% (train years) and 71% / 59%
  (test); the new 92% / 68% and 94% / 73%. But the label counts a class on a
  day when ANY sentence passes, so the day is the unit that matters, and it
  was measured on its own: 80 (day, class) units, Santa Ana and offshore,
  labelled blind, found failures the sentence sample under-weighted (the
  bullet lists, the day's own weekday, "will continue" before an event);
  the rule was tuned on them (old 61% / 97%, new 81% / 87%) and then scored
  once on 40 fresh days drawn after it was frozen: **old 87% / 95%, new
  94% / 95%.** Samples this small carry ten to fifteen points either way;
  the new rule is ahead on both.
- **The crude strike's figures did not hold.** It had moved "NWS names
  Santa Ana while neither tier holds" from 24% / 21% to 9% / 2%; the
  measured rule moves it to 15% / 14%. It struck true "now" sentences too,
  and its day-level effect was never measured.
- **The lines, refitted on 2021-2023** by the same majority rule, bands and
  `MIN_HOURS`: **Santa Ana at SAN-TPH -8 / SAN-DAG -3 (unchanged); offshore
  flow at -5 / -2 (was -5 / -1).** On all six years, the check made last
  time: -8 / -4 and -5 / -1, a hPa off on SAN-DAG each (last time they
  agreed). `TIER_OFF_DAG` is -2 in the report; the box is not built.
- **Each tier on the new label, 2021-2023 / 2024-2026.** Santa Ana, 158 /
  132 days: NWS says Santa Ana on 78% / 58%, something offshore on 94% /
  89%. **Offshore flow, 135 / 112 days: NWS names something offshore on
  61% / 45%** (the old line on the new label, 56% / 49%). Neither tier, NWS
  names Santa Ana on 4% / 2% (was 7% / 4%). The other way: of the days NWS
  names Santa Ana, 15% / 14% fall in neither tier (was 24% / 21%); of the
  days it names offshore flow alone, 37% / 49% (was 42% / 45%).
- **The drift is NWS's wording at a given strength.** On the new label the
  -5 to -6 hPa SAN-TPH band names something offshore on 55% / 46% of days
  (the lower line's margin), and at -8 to -9 NWS says "Santa Ana" on 71% /
  37%. Lines fitted on 2024-2026 alone would be -9 / -4 and -6 / -1 (a
  check, never used). A grid of lower lines (evidence `lower_tier_grid.txt`)
  reaches half on both periods only at -6 / -1 and stronger, which shrinks
  the tier, and was read off the test years, so it cannot place a line.
- **How often each half of the parting would fire, by day.** Measured, not
  named (a tier held, NWS named nothing offshore): 21 a year (21% of tier
  days) on 2021-2023, 26 a year (31%) on 2024-2026. Named, not measured
  (NWS named Santa Ana or offshore flow, neither tier held): 24 a year (24%
  of NWS's days), 29 a year (34%).
- **Pre-frontal against "front or southerly"** (owner's call (4)): the
  rules' 20 / 25 pre-frontal days, NWS names a front or a southerly on 90% /
  84% of them (a front alone, 70% / 56%; a southerly alone, 75% / 76%); of
  the 130 / 134 days NWS names either, the rules call 14% / 16% (a front
  alone: 29% / 23% of 48 / 60).
- **Not changed, for the owner:** on the new label the train years' F1
  sweep of the classifier's own Santa Ana threshold (`SA_TPH` / `SA_DAG`,
  -5 / -3, used for the regime shares and the KNZY tables, not by the tiers)
  is best at -7 / -3 (F1 0.71). Moving it would stop 1 Dec 2026's humid
  evening (-5.1 to -6.6 hPa) being a Santa Ana, and move every hour share in
  §65; left as is. *Superseded the same day: the classifier now uses the
  tiers (below).*

### The owner's calls on the refit, and the classifier on the tiers (2026-12-13)

The owner's calls on the refit's three open questions (handoff item 44):

1. **Both tiers kept at the 2021-23 lines**, Santa Ana -8 / -3 and offshore
   flow -5 / -2; not moved to fit the test years (fitting 2024-26 alone gives
   -9 / -4 and -6 / -1: the train years' lines are the honest ones). **The
   box draws no "measured, not named" parting when only the offshore-flow
   tier holds**: at 61% / 45% agreement NWS's silence there is not news, and
   most of the 21 / 26 a year would come from it. The Santa Ana tier keeps
   its parting: 10 / 14 days (6% / 11% of its days), 3 / 5 a year.
   "Named, not measured" is unchanged.
2. **Pre-frontal is compared against "front or southerly", one way only**:
   measured -> named (90% / 84% of the rules' pre-frontal days). Never
   "named, not measured": NWS names a front or a southerly on 130 / 134
   days and the rules call 14% / 16% of them, since a front named today is
   mostly not a strong falling-pressure southerly at KNZY.
3. **The classifier's offshore classes are the tiers.** Its own F1-fitted
   threshold (`SA_TPH` / `SA_DAG`, -5 / -3) is gone: the owner chose
   majority over F1 for the lines on 11 Dec, the F1 was flat (0.67-0.71 from
   -5 to -8), and -7 / -3 would have had the report and the box disagree.
   `classify` returns `santa_ana` past the Santa Ana tier's line and
   `offshore_flow` past only the lower one, per hour, first in the rule
   order as the Santa Ana rule was; `offshore_gradient` is either tier.

Measured on the classifier's switch (`docs/wind_regime.md`), first figures
(the -5 / -3 threshold) kept:

- Santa Ana days against "Santa Ana named now": train 78% / 65% (was 57% /
  84%), test 58% / 71% (was 39% / 85%), 158 / 132 days (were 275 / 239).
  Either offshore class against Santa Ana or offshore named now: 79% / 76%,
  69% / 66%.
- Hour shares, all six years: `santa_ana` 9% (was 16%), `offshore_flow` 8%
  (new); Dec-Feb 23% and 13% (was 34%). Sea breeze 26% (27%), calm 12%,
  onshore flow 25%.
- KNZY in the hours: Santa Ana tier 4,585 hours, RH under 30% in 17% (the
  old offshore-gradient hours, 8,190: 11%), median RH 59% (68%); the
  offshore-flow tier alone, 4,044 hours, 5% and 75%; neither, 0% and 78%.
- 1 Dec 2026's humid evening (-5.1 to -6.6 hPa SAN-TPH) is `offshore_flow`,
  not `santa_ana`; 1 Dec 14:00 (150 deg 27 kt, falling 9.5 hPa / 12 h,
  SAN-DAG -2.1) is now `offshore_flow` where it was `prefrontal`, because
  the offshore classes come first. Six years hold 7 such hours (4 newly in
  the lower tier, 3 in the Santa Ana tier as before), too few to reorder
  the rules for; noted, not changed.

### Rounds 3 and 4, and the owner's calls (2026-12-13)

Mock "Nado Waves mock: the wind-pattern box", rounds 3 and 4, every hour a
real one from the archive under the classifier on the tiers and the fixed
"now" rule.

- **Round 3** brought round 2 up to the refit's calls: Daggett's zones at 2
  and 3 hPa, partings as called, hPa only (the units comparison gone), dates
  month first. New states drawn: one gauge missing ("not in since 1:00 PM",
  the bar kept, no dot), the NWS line past 12 h, and the offshore-flow tier
  with NWS silent two ways. At 320 px the NWS words had wrapped beside the
  pills (a parting to seven lines); round 3 dropped the pills under them
  when the words needed the room.
- **The owner's notes on round 3, applied in round 4:** the shore direction
  moves out of the Pattern box into an untitled box of its own above it,
  styled as the Swell card's break tabs box without the tabs; the NWS pills
  sit above its line, under a rule again, no title on the left; the gauge
  heading reads "Air pressure gradient: desert vs. San Diego"; the gauges
  are outlined bars with no tint and a vertical line where each section
  starts; the parting's mark is the marks' own grey, not red. "cross-shore"
  broke at its hyphen in a 320 px cell: words are kept whole and the side
  is 14 px under 340 px.
- **The owner's answers (yes to all four):** (1) offshore flow alone with
  NWS silent draws no NWS line (A); (2) tropical is compared one way only,
  measured -> named, as pre-frontal is; (3) an NWS line past 12 h greys with its mark kept; (4) a
  gauge with no reading keeps its bar, draws no dot and says when it was
  last in. **The Forecast tab gets the shore box too and loses its rose.**
  The agreement figures go on docs.html in this PR.

### The box, built (2026-12-13)

- **`windregime.box(data_dir, at=)`** -> now.json `wind_regime`, built on
  LIVE only (`now.build`, never on a rebuilt past hour). It reads the live
  archives alone (`hourly(history=False)`: the history ends where the
  forward collection began, 11 Dec for the regional stations), the last
  `BOX_LOOKBACK_H` (48) hours. `classify(h, skip=)` skips the
  eddy and post-frontal rules (`BOX_SKIPS`) rather than patching constants.
- **Fields:** `hour_utc`, `observed_utc` (KNZY's report), `regime`,
  `since_utc` (when the class's run began, at most 48 h back), `measure`
  (the 12 h tendency for pre-frontal, the dewpoint for tropical), `gradient`
  {`san_tph_hpa`, `san_dag_hpa` (null when missing, never 0), `hour_utc`,
  `tph_last_utc`, `dag_last_utc`}, `lines` {santa_ana [-8, -3],
  offshore_flow [-5, -2]}, `nws` {`product_id`, `issued_utc`, `named`} (the
  latest discussion issued by then, its classes named now by `about_now`
  after `names_wind`, the products section unread), `nws_word`,
  `nws_stale_hours` (12), `warnings` [{`kind`, `zones`, `until_utc`}] (WI /
  HW / EW / FW in force for CAZ043 / CAZ050), `comparison`.
- **`comparison`:** `agree`; `parting_measured` (a compared class holds,
  bar the offshore-flow tier, and a discussion issued after it began names
  none of its words); `parting_nws` (NWS names Santa Ana or offshore flow,
  the gradient is in and in neither tier, the discussion issued after the
  gradient left the tiers); `not_yet` (either parting before such a
  discussion); `unchecked` (NWS names one, no gradient in); `none` (no NWS
  line). The proposal's list plus `unchecked`, which it described as ◷
  without a value of its own.
- **One string the mocks did not show:** NWS naming Santa Ana or offshore
  flow from a discussion issued while a tier still held, the gradient since
  out of both, reads "Says Santa Ana; issued before the gradient eased"
  with ◷. Measured on six years with the box's rules: about 85 hours a
  year. Confirmed by the owner (below).
- **Page:** `windShore` (both tabs, every layout, North to South; calm
  reads "calm", VRB "no direction") replaces `windAtBreaks`, the rose
  (`windRose`, `windRoses`, `WROSE`, `windReading`) and the `data-wind-for`
  tab-following. `patternBox` on LIVE under it; marks one grey; the NWS line
  greys on its own `data-aged-at` (issue + 12 h); a warning past its end is
  dropped on the reader's clock. hPa in every Units setting (until
  2026-12-24, below). Vocabulary pinned
  there too: eight words and "No pattern called", no eddy / trade /
  post-frontal, no percentage, NWS lines only under "NWS Discussion" pills
  or "NWS <warning>", never a sentence.
- **Left as it was:** the Wind and Tide headlines are sized as
  (room - 146 px) / 8.6 on a phone, 146 being the rose's 122 px and its
  gap. With the rose gone the Wind headline could take the card's width,
  but the Tide headline shares the rule (2026-11-30, above); the owner
  kept it (below).
- **standing_on:** "wind pattern" (CLASSIFIED; agreement with NWS, never
  accuracy) and "NWS San Diego" (THEIR WORDS); docs.html renders both from
  now.json and gains "The Pattern box" with the agreement figures.
- **Noticed, not acted on:** in the checkout of 13 Dec, KDAG's live file
  stopped at 12 Dec 20:50Z while KTPH ran on; the box shows Daggett "not in
  since 1:00 PM". The 48 h staleness alert covers it.

### The owner's calls on the build (2026-12-13, after PR #285)

- **The wording stays:** "Says Santa Ana; issued before the gradient
  eased" (and "Says offshore flow; ..."), with ◷, as built. Rendered from
  the published now.json of 13 Dec 22:00Z turned to that state, it wraps to
  two lines at every width, beside nothing: 215 px wide in a 288 px card at
  320, 285 in 358 at 390, 273 in 346 at 1440 (the console); nothing in the
  card crosses its edge. `TestThePatternBox.test_the_partings_words` pins it.
- **The headlines do not grow, not at this time:** (100cqi - 146px) / 8.6
  stays on a phone and tablet, and the wide rule's (100cqi - 14px) / 8.6.
  Measured on the same page, Wind and Tide at one size each time: 18.0 px at
  320, 21.4 at 390, the 24 px cap at 1440; the widest reading, "WNW 292° at
  44 mph", one line at all three (23 / 27 / 30 px tall), its gust a line of
  its own under it.

### Rounds 5–8, and the build (by 2026-12-15)

Four more rounds of the mock "Nado Waves mock: the wind-pattern box" on
the built card, then built. The Wind card only, both tabs; the Tide card
and the headline size rule, (100cqi - 146px) / 8.6, untouched (owner's call,
2026-12-13: not grown).

**The owner's calls, by round:**

- **Round 5:** rose A (the break's seaward heading named above the ring,
  over B, the ring alone); the gust on the headline's line; the warning
  line's triangle the Briefing's, in the marks' grey.
- **Round 6:** the box told as a story, the class, why, its evidence, then
  NWS. Round 6's three questions as headings, the folded "how it's called"
  ladder and the "usually" line were drawn and not kept.
- **Round 7:** no questions; one check, the one that held, its evidence in
  a line; the gauge bars become one line of air pressures; a strength
  sentence for the Santa Ana (two signs at North Island, "reached",
  "partly", "hasn't"). Station lines in the pressure line: no.
- **Round 8:** offshore flow gets the strength sentence too (only the two
  offshore classes can be contradicted by KNZY's own wind, every other
  class being named by it); the class at 15 px 600 ink, the first line of
  the Swell card's offshore box and the Tide card's Today box (it was
  17); a calm or variable wind reads "—" at each break, on both tabs; each
  side's first word capitalised.
- **At the build's go-ahead (2026-12-15):** "No pattern called" reads "The
  wind from SSE at 3 AM fits no pattern's direction and hours" (with no
  direction, "North Island's wind fits ..."); with no humidity the strength
  sentence states the wind alone ("At North Island the wind is off the
  land; no humidity reading."); a calm hour's evidence says "North Island
  reports calm", a variable one "North Island reports a variable wind at
  4 mph", and a light wind with a direction (the calm rule takes 2 kt or
  less) "North Island reports the wind from W at 2 mph".

**As built:**

- **Gust** (`gustLine`, through `windVal(from, kt, gust)`): "WNW 300° at
  16 mph, gusting 24 mph", the comma inside the reading's last piece, the
  gust one nowrap piece. Measured in Chromium with a staged now.json: the
  live reading "NNW 330° at 9 mph, gusting 16 mph" (Forecast) needs 274 /
  314 / 345 px against 260 / 330 / 318 at 320 / 390 / 1440, so one line at
  390 only; "WNW 300° at 16 mph, gusting 24 mph" needs 288 / 331 / 364,
  two lines at all three (at 390 by one pixel). Wrapped, the gust starts
  its own line every time.
- **Rose** (`shoreRose`, under each side in `windShore`): the mock's
  round-5 drawing, 40 × 52 px at every width, turned (from + 180 − normal),
  faint at `LIGHT_KT` (3 kt) or less, a 3 px circle when calm, no arrow for
  VRB, greyed with an aged reading. The cards carry `windFrom` (KNZY's on
  LIVE, the local NWS wind's on Forecast).
- **Shore words** (`shoreWords`): display only, `sense` unchanged for the
  charts and the Briefing. "Cross-shore" is one line in its cell at 320 with
  3.7 px to spare (14 px there), 21.4 at 390, 17.3 at 1440.
- **Pattern box:** class, `PATTERN_WHY`, `patEvidence`, then NWS as
  built; `patGauge`, `PAT_GAUGES`, `patPos`, the zone labels and
  `PATTERN_MARKS.warn` are gone (`patWarn` draws `ALERT_TRI`'s paths). The
  pressure line is desert minus San Diego, "+" toward the coast, hPa on
  every setting; a missing station reads "not in since <clock>" in faint.
  The "Desert pressures not in ...: offshore flow not checked" line stays,
  faint, under a KNZY class's evidence when neither difference is in: it
  is the only thing that says the class could not rule offshore flow out.
- **Strength:** `windregime.signs` (land: from `OFFSHORE`, over `LAND_KT`
  2 kt sustained, not variable; dry: humidity under `DRY_RH` 30, judged on
  the whole percent shown, so the number and the word never disagree; the
  wind clause "land" / "calm" / "sea" / "not_land"); now.json
  `wind_regime` gains `knzy` (KNZY's report at the classified hour) and
  `signs` (the two offshore classes only, else null). The sentence is
  worded on the page (`patStrength`).
- **Measured** (`box_class` over the full archive, 2021-01-01 to
  2026-12-15, KNZY; hours with no humidity left out, 8 and 21):

  | class | hours | both | one (land alone / dry alone) | neither |
  |---|---|---|---|---|
  | Santa Ana | 4,614 | 6.9% | 44.3% (34.4% / 9.9%) | 48.8% |
  | offshore flow | 4,067 | 1.1% | 38.0% (34.2% / 3.8%) | 61.0% |

  The wind clause in those hours: Santa Ana off the land 41%, calm 32%,
  still off the sea 24%, otherwise 3%; offshore flow 35% / 31% / 30% / 4%.
  The mock's figures (4,612 and 4,049 h) were the same rule before the
  archive's last days and the whole-percent humidity. KNZY's air station,
  never the breaks; a measurement of agreement between two signs and a
  class, never accuracy. BRIEFING §65, addendum of 2026-12-15.
- **Tests:** `TestThePatternBox` rewritten (each class's story, the
  strength sentence in every case, the warning triangle, hPa on every
  setting, the story's styles; a humidity reading "(N% humidity)" is the one
  percentage the box may show, agreement figures stay banned, and never
  NWS's sentence); the shore box's words, dash and rose; the gust inline;
  `TestTheBox` pins the signs and the payload.

### Holding the offshore class over, measured and killed (2026-12-16)

The owner's request, after LIVE read "No pattern called" at 6 PM on 15 Dec
(KNZY N 7 kt; SAN-TPH -5.4 at 5 PM, -4.6 at 6 PM, line -5.0; Daggett not
reporting since 14 Dec 5:50 PM; NWS 3:56 PM "Weak offshore flow continues
today"). Why it read so: the gradient eased 0.4 hPa past the line, the
class is called per hour, and nothing names a light offshore-direction wind
from 10 AM to 8 PM (`land_breeze` runs 8 PM to 10 AM), so the hour fell to
"other". Daggett's outage did not decide it: with SAN-TPH -5.0 to -4.5,
SAN-DAG reaches its line in 17% of hours (166 / 960, 2021-26).

Measured, report only, falsifier committed first (notes
`evidence/2026-12-16-regime-hold/`, BRIEFING §65 addendum): hysteresis,
staying in `offshore_flow` while SAN-TPH is within d of its line or SAN-DAG
within d/2, d = 0.5-2.0, and a fixed 3 or 6 h. 42% of exits re-enter within
6 h now. **Killed**: NWS, in discussions issued after the easing, names
offshore in 35% / 30% of held hours at d 1.0, against 26% / 22% in the hours
left alone and 62% / 52% in the tier (train / test); every d below the
predeclared midpoint. Nothing changes on the page. Open, for the owner:
naming the light offshore-direction wind outside the land breeze's hours
(option B of the same day), or leaving "other" as it is.

### The light offshore wind in daytime hours, measured (2026-12-16)

The owner's request, after the hold: KNZY from NNW round to SE, 3-10 kt,
10 AM to 8 PM, in neither tier, now "other". Report only, falsifier
committed first (notes `evidence/2026-12-16-regime-day-offshore/`,
BRIEFING §65 addendum). Train / test:

- A wind, not noise (47% / 46% of its hours in 3 h runs, the land breeze
  57%), 45 / 49 hours a year, mostly Nov-Feb. Not offshore flow to NWS
  (named in 19% / 11%, against 8% / 7% and the tier's 56% / 46%).
- Mostly the land breeze cut by the clock: 49% / 44% at 10-11 AM in
  winter, 32% / 27% after sunset and before 8 PM. Sunset to 8 PM has the
  land breeze's rate (20% / 21%, 8-10 PM 15% / 16%, 1-4 PM 1% / 2%), but
  the predeclared candidate, `land_breeze` from sunset, fails its share
  clause (under half the hours). The morning end was not tested.
- Noon to sunset, 9-14 hours a year: no driver; a name would be a
  direction.
- Not predeclared: 88-89% of "other" is SSE-S (131-179°), between
  `OFFSHORE` and `ONSHORE`, about 425 hours a year; a fifth are the eddy
  hours the box skips.

Nothing built. Open, for the owner: whether to measure the land breeze
bounded by the sun at both ends (sunset, and a morning end fitted on
2021-23) as its own candidate; and whether the SSE gap, not the offshore
one, is what "No pattern called" should be looked at for.

### The land breeze bounded by the sun, measured (2026-12-16)

The owner's request. Report only, falsifier committed first (notes
`evidence/2026-12-16-regime-land-breeze-sun/`, BRIEFING §65 addendum).
Each end placed where the light-offshore rate (neither tier) crosses
halfway between night and 1-4 PM; 2021-23 fitted, 2024-26 once.

- **Evening start: the sun.** Winter and summer cross 2 h apart from
  sunset, 4-5 h apart on the clock. Fitted: sunset + 1 h.
- **Morning end: not shown.** 1 h apart in both frames (2021-23), the
  clock closer on 2024-26; sunrise moves about an hour on the local clock.
  Stays 10 AM.
- **The candidate for the owner: `land_breeze` from sunset + 1 h to
  10 AM.** Adds 10 / 9 hours a year (winter evenings, 6-7 PM), attached to
  the night's land breeze in 100% / 63%; removes 1 / 1. 15 Dec 6 PM would
  read Land breeze. The 10-11 AM winter hours stay "other".

**Built (2026-12-17, owner's yes).** `classify`'s land breeze runs from
sunset + 1 h (`daylight.sunset` of the hour's local date, now `EVENING_LAG`)
to 10 AM; docs.html's rule line reads "sunset + 1 h to 10 AM"; a test pins
15 Dec 2026 6 PM, KNZY N 7 kt, as land_breeze (5 PM not, July 8 PM not).
Re-run over 2021-26: +50 hours called land_breeze (49 in Nov-Feb), -4
(summer, 8 PM to sunset + 1 h), net +46 of 51,555 hours; the regime
report's share table is unchanged at whole percent (land_breeze 10 / 6 / 2
/ 7 / 6, other 6 / 5 / 2 / 4 / 4). The paragraph below was the plan:

Plan, before the build: `classify`'s land-breeze window
from `forecast.daylight` (sun times of the hour's local date), the box's
evidence line for "other" reworded where it names the hours, the regime
report and the BRIEFING §65 share table re-run, docs.html's rule line
("land breeze (8 PM–10 AM, ...)"), and tests pinning the sunset + 1 h
start. The box's "Night, and a light wind off the land." still reads true
after sunset + 1 h; the "other" evidence line names no hours.

### The south-southeast gap, read (2026-12-16)

The owner's request. Report only, readings and bars committed first
(notes `evidence/2026-12-16-regime-sse-gap/`, BRIEFING §65 addendum).
"Other" with KNZY from 131-179°: 429 / 435 hours a year, 88-89% of "No
pattern called".

- No pattern hiding in it (steady SSE runs not otherwise read, 1% / 0%);
  no reading reaches its bar.
- The onshore sector's edge 35% / 40% (mostly night); the eddy rule's
  hours 22%; a wind turning between land and sea 10% / 12%; next to an
  offshore wind 7% / 6%. A falling barometer is no more common in the gap
  than in all hours.
- NWS names an eddy in 23% / 14% of gap hours (base 9% / 6%), a front or
  southerly in 18% / 21% (base 7%).

Nothing built. "No pattern called" is the honest reading for most of the
gap. Open, for the owner: whether the onshore sector should start below
180° (its own fitted measurement, as the sea breeze's sector was), and the
eddy skip, unchanged by this.

### The onshore sector's lower bound, measured (2026-12-17)

The owner's question, after the gap was read. Report only, fit and bars
committed first (notes `evidence/2026-12-17-regime-onshore-bound/`,
BRIEFING §65 addendum). Day and night apart: the bound placed where the
share of humid hours (dew point at or over its month's median) crosses
halfway between the onshore core (200-310) and the offshore core
(350-110), walked down from 170, among the hours the direction decides,
only if the cores differ by 20 points.

- **Not shown; `ONSHORE` and `ONSHORE_DAY` stay at 180.** The cores
  differ by 2.1 / -2.4 points by day and 6.8 / 7.8 at night (train /
  test): outside the tiers, KNZY's offshore-direction winds are nearly as
  humid as its onshore ones, so the dew point places nothing.
- The ceiling, corrected the same day (reported only): first read as
  marking the night gap like the sea's air, it was mostly the season.
  Matched by month the cores differ by 5 / 2 points at night and -4 / -8
  by day, so a ceiling-based bound scored forward, the owner's pick of
  the two options, has nothing to place. What it shows: winds from
  150-190, on both sides of 180, have a low ceiling (3,000 ft or under)
  15-25 points more often than their months give, day and night; the
  cores -6 to +6. The onshore sector's southern edge goes with the gap,
  not with its core.

Nothing built. The SSE gap stays "other". Open, for the owner: whether a
southerly band with low cloud (150-190) is worth reading as its own thing
(likely the eddy's air; its own predeclared measurement), or the gap left
as it is; the land breeze from sunset + 1 h still awaits the owner's call.

### The southerly band with low cloud, read (2026-12-17)

The owner's request. Report only, the reading and its bar committed first
(notes `evidence/2026-12-17-regime-southerly-band/`, BRIEFING §65
addendum). The band: KNZY from 150-190, a ceiling at or under 3,000 ft
15-25 points more often than its months give. The test: at night, its
excess with and without the eddy rule's coastal leg alone (2 of KCRQ,
KSNA, KLAX southerly).

- **KNZY's own southerly, on both periods.** Without the coast's
  southerly the band's excess is +17 / +22 points (bar 10), with it
  +27 / +21: a southerly at KNZY carries low cloud whatever the coast to
  the north does. By day, reported only, the same.
- The eddy is a part, not the cause: the coast's southerly in 49% / 44%
  of the band's night hours (onshore core 21% / 17%); the eddy rule's
  hours 35% / 32% of its night low-cloud hours; NWS names an eddy in
  31% / 20% (all hours 9% / 6%). Not pre-frontal: pressure falls no more
  often than in all hours.
- 328 / 313 night hours a year with low cloud, mostly March-August: half
  "other" now (150-170), half `onshore_flow` (180-190).

Nothing built. A name for it would be a direction and a cloud with no
label of its own to agree with: NWS names an eddy in a fifth to a third
of its hours, and nothing else. Open, for the owner: leave the gap as
"other" (the reading here), or a class or evidence line for a southerly
with low cloud, scored against nothing; the land breeze from sunset + 1 h
still awaits the owner's call.

**The owner's call (2026-12-17):** the southerly band stays "other". No
class or evidence line for a southerly with low cloud: nothing outside
KNZY's own report would check it. `classify` and the box are unchanged.

### Rounds 9 and 10, and the build (2026-12-19)

Two more rounds of the mock "Nado Waves mock: the wind-pattern box" (its
files `r9/round10.js` and `r9/round10.css`), then built. The Pattern box
only, LIVE; the shore box, the roses and the Tide card untouched.

**The owner's calls:**

- **Round 9:** a 16 px symbol for each class, the Offshore signal's size
  and grey: set C, weather-map marks (isobars for the offshore pair, which
  draw the pressure difference rather than a wind North Island mostly
  lacks; a front's line with pips; a drop; a sun; two waves; a moon; a calm
  circle; a dotted ring for "No pattern called"). The box shut by default
  to its class line, the page's caret, the why, evidence and NWS inside the
  fold, one open state for every hour kept through the visit
  (sessionStorage, as the page's other folds). NWS as a plain sentence
  naming "NWS San Diego's latest Area Forecast Discussion" and its time, no
  rule, pills or marks, on its own line after the evidence (A, not the
  recommended B, inside the why); the wording as drawn, the confirmed
  "issued before the gradient eased" becoming "came out before the desert's
  air pressure eased". The warning outside the fold, under its rule. The
  fold's words in the text column, 24 px in. The foot looked tight: follow
  the card-spacing rules (app_surface.md "The card spacing").
- **Round 10:** each symbol's painted ink middle (measured drawn alone at
  32x, caps and fills included) on the class name's cap middle, the drop
  0.4 px over as an optical call; 12 px from the last line to the foot shut
  or open, a one-line warning's triangle counted as the last mark; 17.5
  either side of the rule. **Owner's answers: "the symbols read centred,
  the foot reads right; build it."**

**As built** (`patternBox`): the class line a grid (16 px symbol, 8 px,
words, caret), the whole line a tap (`data-pat-head`, `setPatOpen`,
`KEEP.patOpen`, `slideFolds`); `PAT_SYM` and `PAT_SYM_DY` the mock's set C
and offsets, `.pat-sym` lifted .28 px so y = 8 sits on the cap middle;
`nwsSentence` the mock's wording, greyed by `data-aged-at` twelve hours
after issue as the NWS line was. `PATTERN_NWS`, `PATTERN_MARKS`, `patMark`,
`NWS_WORDS`, `NWS_INLINE` and the NWS pills are gone. The spacing is the
mock's ROUND 10 block (`padding-bottom:6.41px`, the head's -.875 / -1.54
shut, the rule's 5.91 / 8.44, the last line's .4 / .72, the triangle's
3.63).

**Measured in the built page** (Chromium, the page's own fonts, a staged
now.json a mock hour with the clock pinned to it; the mock's 16 hours plus
a wrapped two-warning one, shut and open, at 320, 390, 1000 and 1280 px):

- Foot, from the last line's words (baseline) or a one-line warning's
  triangle to the box's inner edge: 11.98-12.02 px in all 136 boxes; a
  wrapped warning ends on its words at 12.02.
- The rule: 17.50 above (to the class line's or the fold's last words) and
  17.50 below (to the warning's cap top) everywhere. The triangle's apex
  hangs 0.84 px above its words, 16.66 from the rule, a hung mark left out
  as the card spacing does.
- Symbols, rastered at 8x on each class line: ink middle against the cap
  middle (baseline less half of 10.31 px) -0.03 to +0.03 px for eight, the
  drop -0.41 (by design); against a flat-topped capital's own raster ink
  (P, T, L, N) -0.06.

Not checked in WebKit by a session. Tests: `TestThePatternBox` (the NWS
sentences, the fold, the symbols, the warning outside the fold),
`TestTheCardSpacing.test_the_pattern_box`; docs.html "The Pattern box"
rewritten for the symbol, the fold and the sentence.

### The fold in the Offshore sentence's type (2026-12-20)

**The owner's request:** the words inside the Pattern box's fold set as
the sentence under a swell's line in the Offshore box, the black ones grey
too; and the class line to the fold's first sentence spaced as a swell's
line is to its sentence.

**As built:** the why, the evidence and NWS San Diego's sentence lose
their own types (14 px ink, 13 px soft, 14 px ink, all on a 1.4 line) for
the Offshore sentence's (`.off-due`): 14.5 px on `.pat-body`, the box's
soft grey and the page's 1.5 line inherited. `.pat-late` keeps its faint
grey, and an aged line still goes faint. The class line is unchanged
(15 px 600 ink).

**The spacing**, painted, the line's baseline to the next words' cap top:
a swell's line to its sentence reads 13.5 px, and the class line to the
first sentence read 18.5. Now 13.5 (`.pat-body` margin 1.375 → -4.625; it
still starts 1.375 under the class line's 24 px row, so nothing overlaps
the tap). Between the fold's sentences 13.5 (13.59 why to evidence, 13.19
evidence to NWS before; the new line alone would have made them 15.75).
The foot (14) and the rule above a warning (17.5) are kept: the last line's
margin is now -1.16 px, whatever line ends the fold. Shut, nothing moves.

**Measured** in Chromium, the page's own fonts, the published bundle of
2026-12-20 06:28Z staged with an Offshore swell put in by hand and the
clock pinned, five classes (calm with NWS; Santa Ana with a warning;
onshore flow with the desert pressures not in; "other" without NWS; a
front with the why alone), shut and open, at 320, 390, 1000 and 1280 px:
every gap within 0.01 px of 13.5 / 13.5 / 14 / 17.5, and every shut box
the same height as before. Not checked in WebKit by a session. Tests:
`TestThePatternBox.test_the_story_lines_styles`,
`TestTheCardSpacing.test_the_pattern_box`.

### The Pattern box's warning in the sentences' type (2026-12-21)

**The owner's request:** an NWS wind warning's gap to its triangle the
same as the class line's to its symbol, its words in the type of the
fold's sentences, and "until" its end, not "to" ("until 4 AM Tue").

**As built:** `.pat-w` takes the class line's grid, a 16 px column and
8 px to the words (it was a flex row, 6 px), the 15 px triangle centred in
the column as the symbols are; the words therefore start 24 px in, on the
fold's sentences. Its type is theirs: 14.5 px, the box's soft grey and the
page's 1.5 line (it was 13 px on a 1.3 line). `patternBox` writes
"NWS Wind Advisory, valleys, until noon Mon".

**The spacing**, painted, rebuilt for the new line and kept to the
rules: the triangle's ink middle on the first line's cap middle
(-0.01 px; its margin 1 → 2.5); the rule to the words' cap top 17.50 (the
rule's bottom margin 8.44 → 6.5); 13.5 between two warnings, baseline to
cap top, as between the fold's sentences (margin 5 → -4.25); 14.00 from a
wrapped warning's last baseline to the foot (last margin .72 → -1.16), and
a one-line warning's triangle 14.00 from the foot, its words then 15.25
(the triangle's reserve 3.63 → 5.5).

**Measured** in Chromium, the page's own fonts, the published bundle of
2026-12-21 staged (onshore flow with a Wind Advisory for coast and
valleys, which wraps) and the same hour re-rendered with one one-line
warning and with two, at 320, 390, 768 and 1280 px: every figure above to
0.01 px. The triangle's ink is 8.83 px from its words; the Pattern
symbols' ink is 8.8-9.4 px from theirs (tropical's narrower mark 11.6),
the column and the 8 px being what they share. Not checked in WebKit by a
session. docs.html still quotes "to noon Mon" (left for the owner's call).
Tests: `TestThePatternBox.test_the_warning_stays_outside_the_fold`,
`test_the_warning_mark_is_the_briefings_triangle_in_the_marks_grey`,
`TestTheCardSpacing.test_the_pattern_box`.

### The sea breeze ends at sunset, and behind a front (2026-12-22)

**The owner's report:** on 21 Dec the box read "Sea breeze", "Daytime, and
the wind is off the sea.", after dark; and a front came through and no
pattern was called for it.

**What happened.** The sea breeze ran 10 AM to 7 PM on the clock; sunset
was 4:47 PM. The front crossed KNZY at 8:37-8:39 AM (its own `WSHFT`): SW
8 kt became WNW 15-22 kt, gusts past 30, and the box read "Onshore flow",
"Sea breeze", "Onshore flow". Before it, 6-9 kt and a flat barometer, so
`prefrontal` did not hold; after it, the pressure did not rise 2 hPa in
12 h, so even `postfrontal`, which the box skips, did not either.

**1. Built (owner's yes): `sea_breeze` runs from 10 AM to sunset**
(`daylight.sunset` of the hour's local date), the hours after it
`onshore_flow`. No lag is fitted: it is what the box's word "Daytime"
means. The 10 AM start stays. Over 2021-26, 505 hours leave it (October to
March, 84 a year) and 1,007 join it (summer, 7 PM to sunset, 168 a year);
its share of hours 26% to 27%, December-February 17% to 15%, June-August
33% to 37% (`docs/wind_regime.md`). docs.html's rule line says "10 AM to
sunset". Superseded the same day: it now runs an hour past sunset (below).

**2. Measured, then built the same day: "Behind a front".** The rule, fixed before the
test: `WSHFT` at KNZY in the last 12 h, KNZY from 250-350 at 10 kt or more,
neither tier, not pre-frontal. Its agreement with NWS had already been
seen, so it was judged on signs the rule does not use, against brisk
westerlies with no wind shift; falsifier committed first (notes
`evidence/2026-12-22-regime-behind-front/`, BRIEFING §65 addendum).
**Passed:** rain, drier air and a pressure dip, two of the three, in 75% of
40 events against 9% of the control (2021-23, 88% / 8%; 2024-26, 67% / 7%);
the bar was half, and 25 points over the control. About 7 events and 40
hours a year, December-May mostly, all "Sea breeze" or "Onshore flow" now.
A quarter of its events do not look like a front by those signs, and it
calls 12% / 19% of the days NWS names one: a call says something, silence
does not.

**The owner's calls (mock round 11):** the symbol A, the pre-frontal
front's line with the wind drawn behind it (over B, an upright front, and
C, open pips); **NWS silent, the box says nothing** (NWS names a front in
48% of its events, so its silence is not news: `SILENT_OK`, as offshore
flow); the words as drawn, though a quarter of the calls may not be fronts.

**As built.** `classify`'s `behind_front`, after the tiers and pre-frontal,
before the post-frontal rule the box skips; the same 247 hours the test
measured. `wind_shift` reads the remark's own time (`WSHFT 1639`), which
the evidence line shows; the 12 h run from the last report carrying the
remark, as tested. `measure` {`kind`: "shift", `shift_utc`}. Compared with
NWS's "front", one way only. A ninth word for the box ("eight words" above
is the count before it). Never "off the sea": with the wind from 320 the
shore box reads "Offshore" at North. `test_behind_a_front` (both files),
`test_behind_a_front_nws_confirms_or_is_not_mentioned`.

**3. Not built (owner's call): NWS naming a front when the box calls
none.** "If NWS line says front and the pattern does not, that feels like
pure forecast on the Live page, as opposed to NWS representing a
confirmation." The NWS sentence stays a check on a pattern the box has
called; the 13 Dec one-way rule for a front stands.

### The land breeze after sunrise is "Morning" (2026-12-22)

**The owner's report:** the box said "Night, and a light wind off the
land." after sunrise (6:47 AM; the 7 and 8 AM hours). The class was right,
the sentence was not. The rule runs to 10 AM because the wind does: its
rate fades about 3 h after sunrise (16 Dec, above). About 147 hours a year,
a quarter of the class, fall after sunrise (406 of 1,656 hours in 2021-23,
475 of 1,783 in 2024-26), and in 86% / 87% of them the wind was off the
land at some hour of the 6 before it. Ending the class at sunrise, as the
sea breeze ends at sunset, would have made them "No pattern called".

**Built (owner's yes):** the sentence alone. `windregime.box` gives
`daytime` (sunrise to sunset at the classified hour's local date,
`daylight.sunrise`); a land breeze by day reads "Morning, and a light wind
off the land.". The class, its hours, its evidence and the moon stay: one
symbol a class, and it stands for the pattern, not the hour.
`test_the_land_breeze_after_sunrise_is_not_night`,
`test_daytime_is_the_suns`.

### The sea breeze runs an hour past sunset, "Evening" (2026-12-22)

**The owner's question**, after the land breeze's morning: should the sea
breeze have been treated the same way, its sentence changed and not its
hours? Yes: at sunset the name changed and the wind did not. KNZY from
180-330 over 2 kt, by hours after sunset, 2021-23 / 2024-26:

| the hour | share of hours |
|---|---|
| last before sunset | 89% / 89% |
| first after | 80% / 83% |
| second | 69% / 67% |
| third | 60% / 59% |
| tenth on | 31-40% / 31-39% |

Of the evenings that ended in a sea breeze (821 / 821), it still blew an
hour later on 91% / 89% and four hours later on 51% / 48%. It fades, with
no edge to put an end at. Less wrong than the morning's: the name it took,
"Onshore flow", was true.

**Built (owner's yes):** `sea_breeze` from 10 AM to sunset + 1 h
(`daylight.EVENING_LAG`), where the land breeze's fitted hours begin, so
the two hand over at one moment. The hour is that handover, not a measured
end of the sea breeze. From sunset the sentence is "Evening, and the wind
is still off the sea."; the evidence line and the sun symbol stay. 1,517
hours over 2021-26 leave `onshore_flow` for it, about 250 a year; its share
of hours 27% to 30%, onshore flow's 24% to 21% (`docs/wind_regime.md`).
`test_the_sea_breeze_ends_an_hour_after_sunset`,
`test_the_sea_breeze_after_sunset_is_not_daytime`.

### A sea wind that is offshore at the breaks, and a variable wind (2026-12-22)

**The clash.** On 22 Dec at 10 AM the box read "Onshore flow" under three
"Offshore"s, KNZY from 350. The classes' sectors are KNZY's (sea to its
west and south, S to 350); the shore box is each break's normal (194, 214,
221). From 310 North is offshore, from 330 all three. About 540 hours a
year of sea breeze (330 only) and onshore flow (330-350) are offshore at
all three.

**What was tried (mock rounds 12-13).** Is there a pattern in 330-350? No:
two spells in three last an hour; the wind is off the sea both before and
after in about half the hours, going from sea to land in a quarter. The
owner refused "Northerly wind" (it restates the direction) and a new name
altogether; "Cross-shore flow" would have clashed with "Offshore" too.
"No pattern called" would have gone from 4% to about 10% of hours.

**Built (owner's yes):** the names stay, and a second sentence follows the
usual one: "It's angled enough to blow offshore at North." / "... at all
three breaks." `patAngle` uses the shore box's own `sense` and the breaks'
normals, on the classified hour's wind, so the two boxes share one rule;
they can still differ when a report newer than the hour is in. "At North
Island" was mocked in the class sentences and refused. Onshore flow inside
the sea breeze's hours (340-350, about 40 a year by day) drops "outside
the sea breeze's hours": `box` gives `sea_breeze_hours`.

**A variable wind is not Calm (owner's report).** VRB at 3 kt read "Calm",
"No wind to speak of." `calm` is now 0 kt alone (KNZY's archive has no
steady 1-2 kt); VRB, 3-6 kt and 553 hours over 2021-26, is "No pattern
called": "The wind has no steady direction, so no pattern fits.", then
"The variable wind at 8 PM." (the owner's words). Calm 12% to 11% of
hours, no pattern 4% to 5%. The offshore tiers and the pre-frontal,
tropical and eddy rules come first, as before.
`test_a_sea_wind_offshore_at_a_break_says_so`,
`test_a_variable_wind_is_not_calm`. A Santa Ana's or offshore flow's
strength sentence, which called a variable wind "calm" too, says "the wind
there is variable" (owner's yes, same day; `signs`, `PAT_WIND`).

### The shore box: "Light" on its own line, 14 under the name (2026-12-20)

**The owner's requests:** "Light offshore" broken onto two lines so the
three roses stay in line (it had only ever been seen beside "Light
cross-shore", which wraps and pushed that break's rose down); and the
break's name to its side's first line 14 px, as a box's title is to its
first line.

**Why one rule covers every case:** "Light" is the wind's speed at
`LIGHT_KT` or under, and the speed is one number on a tab: KNZY's on LIVE,
the NWS grid's one point at the hour on Forecast (`localWindBlock` gives
all three breaks the same hour). So all three sides take "Light" or none
do, and with "Light" always on a line of its own the three cells always
have the same number of lines. A one-word side ("Offshore", "Cross-shore",
"Onshore", "—") stays one line. Before, at 390 px, South's rose sat
17.2 px under North's and Center's.

**As built:** `windShore` joins a side's words with " <br>" (the space kept
for a screen reader; it does not move the centring, within 0.01 px);
`.shore-name` 6 px under it. The cost: at 1000 px the three light sides
used to fit one line each, so the box is a line taller there when the wind
is light (116.2 → 133.5 px), as it already was at 390 and 1280; with the
name's margin every box is 6 px taller (139.5 at 390).

**The 14, measured** painted, the name's ink foot to the side's first ink,
on a pixel ruler that reads the Pattern box's title gap 14.00 and the
Offshore box's 14.33 at 3x (14.17 / 14.50 at 6x): 7.67 before (7.33 at
320). Chromium sets each line's baseline on a whole pixel, so 6, 6.33 and
6.5 all paint 14 at 390, and a fraction could paint 13 or 15 by where the
box falls on the page: the margin is whole. At 6x, 390 px: 14.00 for
"Light", 14.00 "Cross-shore", 13.83 "Offshore" (its round O rises over
the cap line); 13.5–13.67 at 320, where the side is 14 px; 13.67 at 3x on
the wide layouts against the Pattern box's 14.00 there. A calm or variable
wind's "—" reads about 20: a dash has no tall ink. Both tabs, 320, 390,
1000 and 1280 px, the bundle of 2026-12-20 14:26Z staged with the wind
set by hand. Not checked in WebKit. Tests:
`TestTheLocalWindOnTheForecastTab.test_light_is_on_a_line_of_its_own_so_the_roses_stay_in_line`,
`TestTheCardSpacing.test_the_shore_boxs_name_to_its_side`.

### The Pattern box's pressures follow the Units setting (2026-12-24)

Owner's request: the desert's pressures in inHg, "at least for
imperial/both". It reverses the call of 2026-12-13 (hPa on every setting, as
NWS quotes them in mb). The pre-frontal line's 12 h fall follows too (owner's
yes, same day), so the box never mixes units from one pattern to the next.

**As built:** `patDiff` puts both through `dual`: "+0.14 inHg" on imperial,
"+4.7 hPa" on metric, "+0.14 inHg (+4.7 hPa)" on both; the fall has no sign
("down 0.18 inHg"). inHg to hundredths (0.34 hPa a step), which keeps the
classes' lines apart: SAN-TPH's 5 and 8 hPa are 0.15 and 0.24, SAN-DAG's 2
and 3 are 0.06 and 0.09. A difference that rounds to zero has no sign, since
"+0.00" would claim a push the figure does not show. The rules, the payload
(`san_tph_hpa`, `san_dag_hpa`, `hpa_12h`) and the docs page's rules table
stay in hPa.

**Measured** in Chromium on the published bundle of 2026-12-24 17:00Z (a
real "Offshore flow"; the pre-frontal case set by hand), 320, 390 and 1280
px, all three settings: nothing overflows, three lines at most but for the
desert line on "both" at 320, four. Not checked in WebKit. Test:
`TestThePatternBox.test_pressures_follow_the_units_setting`.

## The departure's average, and a surge figure: measured (2027-01-01)

Owner's questions, 2027-01-01, after the two tabs' pills read +1.3 and
+1.2 ft. Measured on CO-OPS's hourly record, 2000-2026 (BRIEFING §67).

- **The tabs differ because their builds do**: one function, two build times.
  8.3% of the time since 26 Sep, never by more than 0.1 ft. `docs.html`'s "The
  measured departure" now says so (owner's yes), with no figure since
  2027-01-02: 0.1 ft held only for the 72 h average on both tabs.
- **A plain 24 h average**: 14% closer over the next day, level with 72 h from
  two days out, and in a surge worse from about a day out, because it carries
  the surge on after it has gone.
- **A departure that fades** (the 30-day level plus the last day's excess,
  dying away) is closer than 72 h over the week in every year tested, 2016-2025.
  Each forecast hour would then carry its own departure.
- **The surf does not feel any of it**: 0.5 ft of water moves the breaking
  height by 0.03 ft at most.
- **A surge is the gauge over its own last 30 days, not over the tables**,
  which it stands over for the sea's rise and, this winter, El Niño. 1 Jan, 18Z:
  1.9 ft over the tables, 1.0 of it the 30-day level and 0.9 the surge. Shown
  from 0.5 ft, about 3 times in a usual year. "Surge", never "storm surge": Tonga's
  tsunami passed the line in January 2022.
- **It stays in the curve's level and is not drawn on it**: taken out, the
  curve runs 0.4 ft low through a surge.
- **What the departure is made of** (owner's question, 2027-01-02). 1 Jan, 18Z,
  feet at the coast: the sea's rise since 1992 0.25, El Niño 0.79 (the rest of
  the 30-day level), low pressure 0.43 (1 cm a hPa, worked out), the rest 0.46.
  The rest has no one cause: KNZY's wind explains almost none of it, so it is
  not to be called wind.
- **NOAA's prediction carries the average season** (Sa, 7.6 cm). `docs.html`
  and `tidesite.py`'s docstring said it did not; corrected 2027-01-02.
- **The barometer out of the forecast's departure** (owner's question,
  2027-01-02): taken out alone it is no better for the first day and worse in a
  surge; with GFS's forecast pressure put back, a 24 h mean is about a third
  closer for three days and a quarter at five to seven (49 runs, autumn 2026).
  It needs a new collection, GFS's sea-level pressure at one point.
- **LIVE's Today curve on the live departure** (owner's question, same day):
  closer for the hours ahead, closest when it eases to the 24 h mean over about
  12 h. The hours gone by are drawn as the gauge measured them: on the live
  figure, 1 January's 6.7 ft high would have been redrawn as 7.1.
- **Easing, exactly**: departure h hours ahead = the last 24 h's mean + (now's
  less that mean) x e^(-h/12), so the gap halves about every 8 h. Any e-folding
  from 8 to 36 h scores within 2% over a day (2016-2025); surges prefer 6-8, ordinary
  days 16-24, and 12 sits between.
- **One row for El Niño, never split from its Kelvin waves** (owner's question,
  2027-01-02): a Kelvin wave raises the water by thickening the warm layer, so
  the two are one height, not two to add. Named "El Niño" only while NOAA has one
  in force and the row is 0.3 ft or more, which the 30-day level passed in three
  winters of 2000-2027 (2014-15, 2015-16, this one); otherwise "Ocean running
  high" or "low".
- **The last row is "Wind and prediction error"** (proposed). 70% of its variance
  is real water that stays over a day, which La Jolla shares (r 0.92); wind
  here and offshore explains 11-22% of that, south wind raising it.
- **The same line on the Forecast card** (owner's question): mocked. Its
  pressure is the forecast's for the hour, the other three carried from the gauge.
  Rows are rounded so that they add up to the line.
- **Built 2027-01-02**, all of it but the surge figure: the next section. Mock:
  the private artifact "Nado Waves mock: the tide's departure by cause".

## Over the tide tables: the line, LIVE's curve and Forecast's tide (2027-01-02)

Owner: "Yes build all of it". `forecast/departure.py`; measured in the section
above and BRIEFING §67. One departure is no longer carried by both tabs: each
works out its own, for its own job.

- **The line**, under the height on both Tide cards: "1.9 ft over the tide
  tables" ("under" when it is), folding open to four rows. One open state for
  both tabs, shut by default, kept through the visit. On LIVE it lies on the
  water, in the card's ink, and greys with the reading. The pill keeps the whole
  "Harmonic +1.9 ft" (owner: "Don't shorten the harmonic label").
- **The rows**: sea-level rise since 1992 (2.34 mm a year), the rest of the
  30-day median ("El Niño" only while NOAA has an Advisory in force and the row
  is 0.3 ft or more, else "Ocean running high" or "low"), "Low pressure" or
  "High pressure" (1 cm a hPa against KNZY's own 30-day median), and "Wind and
  prediction error", what they leave. Each unit is rounded for itself and the
  last row is what is left of the rounded whole, so they always add up to the
  line. Without 60% of the month's hours, or a pressure within 2 h, the line
  stands alone with no caret.
- **LIVE's figure is the gauge's last hour, averaged.** On one reading its 0.1
  ft changes at 25% of readings (44% on 1 January); over an hour, 5% (7%), and
  the curve ahead is no worse from 3 h on (rms .095 against .095 ft at 3 h, .065
  against .057 at 1 h). It is the harbour's own slop that goes.
- **The Today curve** is the gauge's for the hours gone by, each point averaged
  over the half hour either side (drawn from single readings it was four times
  as rough as the prediction; so, as smooth), a gap left a gap. Ahead it is the
  prediction plus the day's mean plus e^(-h/12) of what now stands over it. The
  turns carry the same, each at its own hour; a turn with no gauge round it is
  the prediction with now's departure. The Phase fold's quoted turns are these.
- **Forecast's tide**: the last 24 h's mean with the barometer out of it, plus
  GFS's pressure for each hour; rows, turns, curve and breaking depth alike. So
  each hour has its own `departure_m` and `pressure_m`. Without the pressure, or
  without the month of KNZY it is read against, it is the 72 h mean as before,
  the line alone, and the run's warnings say so.
- **GFS's pressure** (`collector/gfspressure.py`): the run's own cycle, every 3 h
  to 168 h at one point, by byte range from NOAA's bucket, about 80 KB an hour
  and 3.5 s in all. Actions runs on bare Python, so the GRIB2 is decoded here:
  template 5.3 alone, matched to ecCodes on four real messages to 1.5e-11;
  anything else is refused. All of a run or none of it. Less KNZY over 49 runs:
  -0.31 to +0.27 hPa on the mean out to 120 h, -0.95 at 168 h, so none is taken
  off.
- **NOAA's El Niño status** (`collector/enso.py` -> `data/tide/enso.json`): the
  Climate Prediction Center's monthly page, read once a day from Actions (denied
  from a session). A page it cannot read leaves the stored file, which stops
  counting after 10 days.
- **The Briefing's "tide height" needs 0.1 ft.** Every build re-measures the
  departure, and every turn's rounded height was news: on December's builds 13.6
  updates a day as it was, 92 with the live figure. A coming turn now has to
  move 0.1 ft from what was last said: 6.4 a day (0.2 ft: 1.4; 0.3 ft: 0.3). A
  turn gone by is never news (`briefing.tide_steady`).
- **The Departure chart keeps its 3-day mean**, no longer labelled as what the
  forecast adds.
- **Checked** in Chromium at 320, 390, 820 and 1440 px and WebKit at 390 and
  1440, both themes: no overflow, no errors, the sums right. Tapped open at 393 px
  and 3x: 60 frames a second, 8-14 steps, one late frame of about 0.15 s at a
  quarter of the speed; the water does not move; a sideways swipe begun on the
  line still turns the page. Not tried on an iPhone.
- **Not measured yet**: how the Forecast tide does live. One autumn of GFS runs
  stands behind it (BRIEFING §67).

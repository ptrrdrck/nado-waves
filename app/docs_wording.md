# Nado Waves documentation: wording

This file is generated from `app/docs.html` by `python -m forecast.docswording`.
The page is the system of record; this is its prose, for editing.

How to edit:

- Edit wording in place. Keep every `## [section-id]` and `### [section-id]`
  line: the id in brackets is how an edit finds its way back to the page. The
  title after it is editable.
- Work on a branch (any name), push it, and say which branch. The test that
  keeps this file in step with the page fails on your push until the edits
  are carried into the page; that is expected.
- `{{geo:...}}` is a number the page reads from the geometry. Leave it as is,
  or change the words around it.
- `[bracketed notes]` are things the page draws or fills in itself: drawings,
  live blocks, the geometry tables. Their wording is not here.
- Fenced blocks are the math. Edit them like any other text.
- A line starting `>>` is a note to Claude, not page text. Use it for
  anything that is not a wording change, where it applies:
  `>> move this section after [calc-table]`, `>> delete this section`,
  `>> new section here: ### [new-id] Title`, `>> add a drawing of the tip`.
  Notes are removed when they are carried out.

## [start] How the Coronado forecast works

Nado Waves · documentation

Every card, chart and calculation on the forecast page, what each one is built from, and what each one is standing on. Start at the top for the tour, or use the contents to go straight to one thing.

### [start-what] What Nado Waves is

A swell forecaster for the three breaks on Coronado Central Beach: North, Center and South. All three read the same offshore buoy, NDBC 46232 off Point Loma, and they get three different answers. The reason is geometric. Point Loma, the Coronado Islands and the Baja coast block most of the ocean from these beaches, and the gaps they leave open, the *swell windows*, point a different way from each spot on the sand. Walking from North to South moves the west edge of the window by about {{geo:west-sweep}}.

The premise is that a forecast that respects that geometry can say something a regional forecast cannot: which of the three breaks is holding more of today's swell.

### [start-claims] What it claims, and what it does not

**Nothing has ever measured a wave at these three breaks.** This is **physically derived**, not an accurate forecast, and it carries no error bar because there is nothing to compute one against. What it claims is which break holds more of today's swell — not how big it is.

Each break's number is the buoy's swell carried by physics to where it **breaks**: through the windows the coast leaves open, bent over the seabed and slowed by its friction, diffracted round every window edge, lifted by shoaling into 5 m of water with local wind chop added, then carried in over the surveyed beach profile at the tide of the moment until it breaks. It is still not a wave height at the beach as a surfer would call it: a significant height, not a face height, and the step from one to the other has not been fitted; the beach profile is a 2016 survey rather than this season's sandbars; and nothing has checked it against the sand.

### [start-minute] The page in one minute

From the top of the forecast page down. The figures are a real hour, noon on Monday 28 September 2026, at the North break.

Times and days are San Diego's, wherever you read them. If your own clock reads differently, PST or PDT follows the time: “5:00 PM PST”. Ages and countdowns need no zone: they run from this moment.

[annotated card, row by row:]
- “LIVE” / Forecast
- North / Center / South / Buoy
- 3.6 ft (1.09 m) breaking height ▾
- the swell trains, and the map under them
- NDBC 46232 | 15 min ago | **Update in 59:12**
- **Charts** ▴
- **Wind** 9 mph (8 kt) from the west, cross-shore at North · **Tide** 6.2 ft (1.89 m)

1. **Two tabs.** “LIVE” is built only from measurements, Forecast only from a model. Tap one to change; up to 1279 px wide you can also swipe the page sideways, anywhere on it, and the other tab slides in beside it, each keeping its own place on the page. [Two tabs, two chains](#chains).
2. **One tab per break**, ranked by how much swell each one's windows let in, with the buoy itself always last. [Break tabs](#swell-tabs).
3. **The headline**: the height where the waves break, and the depth they break in. The caret at its end folds out the calculation behind it. [Reading the table](#calc-table).
4. **The wave trains** that make up the number, and **the map**: the break's windows over the seabed, turned the way the break faces. [The map](#swell-map).
5. **Where it came from, and when the next one is due.** [Countdowns](#swell-countdown).
6. **Charts**, closed until opened, the last line of every card. [Charts](#charts).
7. **Wind and Tide**, cards of their own because one station feeds all three breaks. [Wind](#wind), [Tide](#tide).

### [start-wide] On a wider screen

The page above is a phone's. Wider than a phone, the same cards are laid out to use the room; what they say does not change.

- **A tablet held upright** (700 to 949 px wide) keeps the tabs, with Wind and Tide side by side under the Swell card.
- **From 950 px**, the three breaks sit side by side: North, Center, South, in the order they sit on the sand, never ranked, so a column's place is its break's. Each column's headline, calculation rows, trains and map sit level with the same ones beside it, and one caret opens all three calculations. The buoys get a card of their own, three across. Each column's trains carry their own [origins](#swell-origin), as a break's tab does. The swell's charts get a card of their own too, with the break or the buoys picked above the plot. The Wind card gives every break's offshore, cross-shore or onshore line, each under its break's name.
- **From 1280 px**, what the whole beach shares sits in a column at the left: the tabs, the Briefing, then Wind and Tide. The breaks, the buoys and the charts sit beside it.

On a wide screen the [Briefing](#briefing) is always open. Its green dot then marks an update you have not been at the page for, and goes at your next touch, click, key or scroll anywhere on it. And every chart has a button beside its menu that opens it full screen; the same button, or Escape, closes it.

### [start-standing] What each tab is standing on, right now

Each tab's file says which of the four confidence levels (geometry, model, calibration, observation) it has reached. These blocks are read from those files as the page loads, so they say what the forecast page is standing on at this moment. A level that reads none is one the project has not reached. [The four levels](#confidence-levels).

[live block: What “LIVE” is standing on]

[live block: What Forecast is standing on]

## [chains] Two tabs, two chains

The two tabs are not two views of one forecast. They are two separate *evidence chains* that share the geometry and nothing else, and the page never mixes a number from one into the other.

### [chains-live] “LIVE”: measurements only

Built from what was measured: NDBC 46232's directional spectrum, the wind reported at the airfield on North Island (KNZY), and the water level at the San Diego Bay tide gauge (NOAA 9410170). The quotation marks are deliberate. The feeds update, but a reading is always some minutes old, and each card's countdown says exactly how old.

It carries exactly one modelled thing, the day's predicted tide on the Tide card, and its box says *Predicted*. [Why that one](#tide-turn).

Its Buoys tab also shows two more buoys, NDBC 46086 at San Clemente Basin and NDBC 46047 at Tanner Banks, measured the same way, and a [rose](#swell-roses) under each buoy. Nothing on any other tab is computed from either. [Why they are there](#swell-tabs).

Above its cards, the [Briefing](#briefing) folds out a short read of the conditions and the next sunrise or sunset, from the same measurements and North Island's weather reports. Its read of the swell heads the Swell card, and the day's tide is drawn on the Tide card.

### [chains-forecast] Forecast: the model only

Built from the GFS-Wave model run by NOAA (WAVEWATCH III), read at the buoy's position and carried in through the same windows, seabed and surf zone. Its wind is the National Weather Service's forecast at Coronado and its tide is the harmonic prediction. It shows every third hour, from 48 hours back to the end of the newest run.

Above its cards, the National Weather Service's coast and ocean alerts over the hour shown, a line each. [The alerts](#briefing-alerts).

### [chains-apart] Why they are never mixed

So that you always know which chain a number belongs to. A forecast hour that has gone by gets a blue line under it that comes from the measured chain, and that line is labelled “Observed at” with its hour, never blended into the forecast figure above it. [The blue line](#time-observed).

A refresh keeps the tab you chose. A new visit always opens on “LIVE”.

## [briefing] The Briefing

Above the “LIVE” cards, a **Briefing** line folds out a short read of the beaches, so the cards need not be put together by hand. Closed, it says “Briefing”, what its last update changed and when: “Briefing surf up, new W offshore, 9:16 PM”, as many changes as fit on the line. When they don't all fit, the line breaks off, “Briefing surf up, SW building,… 6:17 PM”, and opening it carries the rest on, under the changes: “…tide height, today's tides”. A tap on that line closes it again. An update is one of these: an NWS alert starting, moving its end or ending; a break's or Glorietta Bay's water quality status; NDBC 46232 going dark or coming back; the surf range going up or down; a swell train new, dropped, moved to another point or period, or changing its status; a swell offshore at Tanner Bank first seen, passed, on to its next band or changing its trend; the new day's tides, or a tide's height moving, both drawn on the [Tide card](#tide-day). Any other change to its words (an offshore swell's due time, a new county sample, the range only widening) still shows when you open it, but is not an update: the line and its time stay on the last one. A green dot sits beside it while that update is one you have not opened on this device; opening it removes the dot. Nothing about the conditions shows until it is opened. On a wide screen it is always open, and the dot goes at your next touch, click, key or scroll on the page ([On a wider screen](#start-wide)).

### [briefing-stories] What it says

When the National Weather Service has a coast or ocean alert in force, it comes first, a line each ([below](#briefing-alerts)). Then, always in the same order, the water quality on a map, and a line each for the sun, the water and the weather. Its read of the swell is drawn at the head of the Swell card instead, above the breaks, and the day's tide on the [Tide card](#tide-day).

**The swell**, at the head of the Swell card: two sources, never matched to each other. First the beach, from NDBC 46232: the breaking height at the three breaks as one range in whole feet, from each card's height as the card shows it, to the tenth of a foot: the lowest rounded down, and the highest to the nearest foot, with a “+” when that rounds it down, so a biggest card of 6.1 to 6.4 ft reads “6+”, 6.5 to 7.0 ft reads “7”, and a card reading 4.0 ft never makes the range 5 ft: the cards' own numbers, a significant height, not a face height. It is set as a headline, beside it a line of the biggest breaking height each hour over the last 24 hours, broken where an hour is missing. Under it, a line for each swell at any of the three breaks at least half the height of the biggest one anywhere, biggest first: one line a swell. Each break sees only the part of a swell its windows let in, so one swell can read a few degrees and a second apart at two breaks: W at 9.1 s at one and WSW at 9.9 s at another. So a break's train is left unsaid when a line already said peaks within a quarter of its period and is either the same train at NDBC 46232 (the one that carried most of it there) or comes from within 45° of it. Two swells only a second or two apart can still read as one, and one swell can take two lines when two breaks see it peak far apart. Local chop is never listed. A [wind sea](#wind-sea) is, and says so: “NW wind sea at 4.5 s”, with *wind sea* in italic once the wind has let it go. Each says where it comes from and its period, as its row on the card does: offshore, not the direction it arrives from in 5 m of water. Then its status, read at NDBC 46232 in that train's band: the periods it holds, from the offshore directions that hold nine tenths of what it carries to the break. That band's energy, averaged over three hours, is *building* when up a quarter or more on three hours before, *fading* when down a quarter or more, *peaking* when the day's highest came in the last three hours, and *holding* otherwise. Nothing follows a train from one spectrum to the next, so this is the band's energy, measured at the buoy before the windows, not the train's at the break. Under the breaks, an **Offshore** box holds each west or north-west swell Tanner Bank holds while some of it is still to arrive, in two lines: its compass point and periods with how it is doing there (“NW at 14–17 s · building”), then, in one sentence, when it is due at NDBC 46232 and at the beach, by the clock: “At Point Loma South around 8:49 PM and at the beach around 9:17 PM–9:34 PM.”, with “tomorrow” after a time that falls then ([below](#briefing-upstream)). A small grey mark beside it, a dot sending two arcs, points the way that swell is travelling. With none on its way the box says “No W or NW swell rising.”, the same mark beside it at rest, its arcs faint: it times only those, so it never means no swell. If NDBC 46232 is dark it says so and nothing else.

- **Water quality**, on a map, the same seabed the breaks' maps draw. The County of San Diego's Beach & Bay Water Quality Monitoring Program (the Department of Environmental Health and Quality) samples each break: Coronado North Beach (EH-060) for North, Coronado Main Lifeguard Tower (EH-050) for Center and Avenida Lunar (IB-079) for South; and Glorietta Bay (EH-080), on the bay side, about once a week. Each stands where the county's own map has it, marked with the status the county has posted there: the advisory, warning or closure in force (the most serious, if more than one), else *Open*. *Open* is green, *Advisory* yellow, *Warning* blue and orange like the county's sign, and *Closed* red. Beside it are its name, its newest result and the day that was taken. Tap a station for its line under the map; tap it again to hide it. The line says the status, with the county's end when it has set one (“until 11 AM Mon”: a General Rain Advisory is issued with its end, 72 hours after the rain), and the newest sample: its Enterococcus count (the DNA count, ddPCR, where that day has both it and a culture count), and whether that is up, down or about the same against the station's sample before it. Then since when the status has held, when the sample was taken, the station, and the test. Counts swing a lot from one day to the next (by a factor of about two on a typical day, at the breaks' three stations since May 2026), so *about the same* means within half again either way: a factor of 1.5 up or down. That calls about a third of day-to-day changes the same, a third up and a third down. A count below the lowest the test reports (“<195”) is a change only when that limit is itself beyond that factor. The county does not sample every day, and stops during a rain advisory, so the newest sample can be a few days old; a missing day is never filled in. The status is read from the county's site every 10 minutes, with each collection; if it has not been read for 3 hours, the map says *Not read*, and the line when it last was. If the map cannot be drawn, every station's line is listed instead. The county's site, not this page, is where a closure is announced; this repeats it.
- **The sun**: one sentence for whichever of sunrise and sunset comes next, a small sun on the horizon at its start with an arrow up or down. After sunset: “Sunrise is at 6:46 AM, in 8 h 23 min.” After sunrise: “Sunset is at 4:46 PM, in 3 h 12 min, setting behind Point Loma, 1 min earlier at North.” The countdown runs on your clock. Those are the times the sun crosses the sea horizon at the center break: through most of the year it drops behind Point Loma from the beach a few minutes earlier ([the sun](#sun)). So a sunset's sentence ends by naming the breaks that see the sun go behind Point Loma and how many minutes before that time, breaks with the same minutes together: “setting behind Point Loma, 7 min earlier at North, 6 min earlier at Center and South”. A break whose sun sets in the sea is not named. Tap the sentence to see that the time is computed, and where, and on a sunset where each break's sun goes down and until when: “North behind Point Loma all year. Center in the sea until Feb 1. South in the sea until Feb 25.” ([In the sea, left of the point](#sun-season)).
- **The water**: its temperature, in a sentence: “The water is 69 °F at Point Loma South, 18 mi offshore, down 2 °F in the past week after holding steady the week before. Coronado's shark buoys are out of the water, as of Dec 20.” It is read off Coronado when it can be, from the receiver on one of the city's shark-monitoring buoys, which the lifeguards keep and the Shark Lab at California State University, Long Beach runs, about 3–7 ft (1–2 m) down: Center's buoy, else South's. The lab loads each day's readings the following night, so it is normally yesterday's water, and the tapped sentence says so. After it comes NDBC 46232's own temperature at Point Loma South, 18 mi (29 km) offshore, when it has one from the last 6 hours. The buoy's thermometer is part of the receiver, not a sensor of its own: over the 60 days to 29 October 2026 it read 1.1 °F (0.6 °C) warmer on average than the lab's own water sensors on the same buoys (19,129 pairs), and off Coronado 0.7 °F (0.4 °C) cooler than NDBC 46232 through September and October. When neither buoy has a reading from the last 48 hours, NDBC 46232's stands alone, and the sentence says so. The two are never mixed. Then it says where the shark buoys are. The lifeguards bring them ashore at times, and on land a receiver reads the air, so those readings are never used: a buoy is out of the water when its own position is on land, or its receiver lies on its side or never moves. While they are in the water, it gives the last one read and when, for reference. The lab's days arrive late and some never do, so where a buoy is now is only where it last was: a word more than 48 hours old is dated, and after 30 days there is none. The trend is the average of the last 24 hours against the same 24 hours a week earlier, from the same buoy, with the week before that when it went another way. A change that rounds to 0 °F is “about the same”. Where that day is missing it is the nearest one, 3 to 14 days back, named: “down 2 °F since Dec 3”; with none, no trend is given. Tap the sentence to see when the water was read, and by what.
- **The weather**: North Island's newest airfield report (KNZY), in a line: “The air is 64 °F with 84% humidity, 2 °F warmer than yesterday, and the pressure is falling. No rain since Dec 21.” The air is set against the same time yesterday, so the time of day is not in it; “drier” or “more humid” is added when the humidity and the dewpoint both moved that way, by 10 points and 2 °C. The pressure is rising or falling when it has moved 0.05 inHg (1.7 hPa) in a day, and steady under that, as about half of hours are. Then the rain: what is falling now, or how much fell in the past day and when the last of it did, or the day it last rained, looking back 30 days. A trace, rain too light to measure, counts as rain. Some of the station's hourly reports never reach the archive; its own 3, 6 and 24-hour totals say what fell in those hours, and an hour neither covers is counted in the tapped line. The symbol in front is that report's own sky, the first of these that holds: a cloud with a bolt for thunder; with rain for rain or drizzle falling; over lines for fog; a cactus when it is hot and dry (80 °F or more, humidity under 30%); a sun with a drop when it is hot and humid by day (80 °F or more, humidity 55% or more); a cloud when most or all of the sky is covered; a sun or a moon behind a cloud when up to half is; and a sun or a moon when it is clear or has a few clouds. The station's instrument sees no cloud above 12,000 ft, so a high thin sky can read clear. A report with no sky in it gets no symbol. Tap the line to see when it was read, the sky, the pressure now and a day ago, and how many hours are missing.

### [briefing-words] When it updates

It is rebuilt with every collection, but it *updates* only when what it says about the alerts, the swell, the tides or the water quality changes, as printed: a change too small to show is no update. The conditions refresh with each collection without counting as one. Each update is kept in the repository's record of briefings, words and numbers, with the conditions of that moment.

It never uses the model. GFS-Wave and its ensemble belong to the Forecast tab; the Briefing is the “LIVE” chain and North Island's reports. Its wording, every case it can take, is in `docs/briefing_wording.md`.

### [briefing-alerts] NWS alerts

The National Weather Service's own alerts for the coast and the ocean here, a line each while one is in force: “Coastal Flood Warning until 2 PM Sun”, or “in effect” when it gives no end. The name links to the Weather Service's page for it, the grey *NWS* tag says whose it is, and a tap shows when it was issued and, if its end has moved, when: “Extended by NWS Dec 30, 1:11 PM. First issued Dec 25, 12:18 PM.” Every alert for the coastal waters off Coronado (zone PZZ750) is shown, and from the land zone (San Diego County Coastal Areas, CAZ043) its coastal flood, high surf, rip current, beach hazards, tsunami and storm surge alerts — never heat, fire weather or wind on land. The names and times are the Weather Service's, not this page's, and nothing here checks them. One issued but not yet in force shows only in the open Briefing, under a clock, saying when it starts.

The times are the alert's: from the hazard's start, never before the alert was issued, until its end. A newer alert that replaces it takes over from when that one was issued, and one that cancels it ends it then. An alert that starts, moves its end or ends is a Briefing update; the same alert sent again in the same words is not. Nor does sending it again make it read as new: the Weather Service's own headline says “issued” every time it is sent, so this page reads the code each alert carries for new, continued or extended instead.

On the Forecast tab the same alerts sit above the Swell card, over the hours they cover: each one in force at some moment from the hour shown to the next one the picker offers, saying “from” when it starts after the hour shown. A past hour shows the alert as it stood then. The alerts are collected with every collection and each is kept as the Weather Service published it. One issued and ended between two collections is never seen; that is a gap, and nothing fills it.

### [briefing-upstream] Swell seen first at Tanner Bank

NDBC 46047 sits 198 km west of NDBC 46232, in open water, so west and north-west swell passes it first. A swell is found by its rise: its energy from the west (250–280°) or north-west (280–330°) up threefold in a period band (8–10, 10–12, 12–14 or 14–17 s) in the last three days. A swell's long periods arrive first, so its bands are the newest rise and each longer band that rose before it, within a day. The line names the band due next, “10–12 s”, and says when it is due at NDBC 46232: the distance along its direction of travel at deep-water speed, *gT*/4π, about 3.5 to 8 hours. For north-west swell of 10 s and longer that is taken as the earliest it can come, so the line says “from around” for NDBC 46232: it reaches the buoy only round the Channel Islands, a longer way than the straight one, and the buoys' record puts its 12–14 s swell later still. At 8–10 s the record does not put it late, so the line says “around”, as it does for west swell. Then when it is due at the breaks, computed along the refracted rays from NDBC 46232 to each break: 25 to 60 minutes after the buoy, given as one span of clock times from the soonest break's to the latest's. Once that band's time at the breaks has passed, the line moves on to the swell's next band, and once the last has passed it goes: from then on the swell is for the headline above to show, if it reaches the beach at all. It also goes sooner if Tanner Bank stops holding it, when its energy from that direction falls below a third of its peak. Over the two months to 24 October a line like this showed on about one hour in five.

Each ends on how the swell is doing at Tanner Bank now, not at the beach: *building* while its energy is up a quarter or more on three hours before, *fading* once it is under half of its peak, and *peaking* otherwise.

Checked against both buoys' spectra from mid-August to the end of December 2026, three ways. On average the archive agrees: north-west swell reaches NDBC 46232 4 to 6 hours after Tanner Bank, and south swell much sooner, as the geometry says it should. One swell cannot be timed, though: at the shadowed buoy a single swell's arrival is too mixed with what is already there. So the due time is computed, never a measured arrival, and it never says how big, since how much gets past the Channel Islands is for NDBC 46232 to show. The 8–10 s band is the least certain: a local wind can raise waves that short at both buoys at once. Read with and without its windy hours, the computed time held for west swell, narrowly, and was not settled for north-west.

### [briefing-gate] Wave observer

The Observer switch at the foot of the page, after Docs. On a phone where it is on, the page opens on a quiet question, “Logging the beach today?”, and shows nothing else until today's log is done or you say you are not logging today. It comes back at midnight. Someone who has seen a forecast is no longer an independent witness, and the log is what will one day check this page, so the log comes first. That question is the one place the page links to the log. Turning it on after you have already looked starts it tomorrow.

### [settings] Units and theme

The last two settings at the foot of the page. Each is kept on your phone, as Observer is.

**Units** shows what it is set to, and each tap moves it on: *Both*, the default, gives every number in feet, miles per hour, miles, °F and inches with the metric figure in parentheses, “3.6 ft (1.09 m)”; *Imperial* gives the first alone; *Metric* gives the parenthesised figure alone, “1.09 m”, in metres, knots, kilometres, °C, hectopascals and millimetres. A metric number is never rounded again: it is the same figure Both shows in parentheses. The chart axes and the rose's rings step in metres and knots on Metric. Wind stays in knots, as the buoys and the forecast models publish it. The Wind card's [Pattern box](#wind-pattern) gives its pressure differences in hectopascals on every setting: they are the numbers NWS San Diego quotes (as “mb”, the same unit), and in inches of mercury the lines between its tiers would be hundredths of an inch. This page keeps both units throughout, because its worked numbers are checked against one another.

**The theme** is the half-lit circle at the end of the line. A tap gives the other theme, light or dark; switch back to whichever your phone is set to and the page forgets the choice and follows the phone again. This page follows the same choice.

## [aperture] The aperture

Which compass bearings can reach each break at all, from coordinates alone. Everything later in the chain starts here. The drawing below and throughout this page shows every vertex the forecast's geometry uses, drawn where it sits and joined the way the model joins it. Each coloured ray runs from a break to the one vertex that forms that edge of its swell window, which is also the vertex whose error would move the edge. It is the model, not the chart: NOAA's charts hold thousands of coastline vertices, and the aperture is decided by a few dozen.

### [aperture-windows] Swell windows, and which way a bearing points

A bearing here is always the direction the swell comes **from**, as a buoy reports it: 270° is a swell arriving from due west. Each break has three windows:

- **South**, between the Baja coast and the Coronado Islands' south group: where the summer's south swells arrive.
- **The channel**, the gap of open water between the two island groups, about {{geo:channel-deg:coronado_center}} wide.
- **West**, between the north island and the tip of Point Loma: the widest, and the one that changes most along the beach.

[drawing: whole] Caption: The whole aperture. Point Loma is 5–7 km out, the Baja coast 23–25 km and the islands 28–33 km. Every window edge ends on a measured vertex.

Everything else (north-west swell behind Point Loma, the open Pacific to the south-west beyond the islands' shadow) cannot reach these beaches in a straight line. The buoy sits outside all of it, 29 km offshore with nothing in the way, which is why the buoy's own number is always the biggest on the page.

### [aperture-tip] Point Loma: one tip, three tangents

The west edge of every window is the line from the break that just grazes the tip of Point Loma. The tip is a rounded headland, so each break's line touches it at a different charted vertex: the three are {{geo:tip-spread}} apart. No single point can stand for all three, so the model carries the tip as the convex hull of the charted coastline, and only a hull vertex can be a tangent.

[drawing: tip] Caption: The tip as the model carries it. Each break's tangent lands on its own vertex, ringed in that break's colour.

It is the highest-leverage coordinate in the model. The tip is only {{geo:tangent-km:coronado_north}} from North, so 100 m of error there moves North's west edge by {{geo:costs:coronado_north:Point Loma peninsula}}.

### [aperture-islands] The Coronado Islands: two screens and a channel

The islands are two groups with open water between them, and the model draws each as a screen between its two extreme vertices as seen from the beach. They are far away and narrow, so they take only a small share of a swell's energy. Point Loma takes far more. Treating them as an open-or-shut switch on a single swell direction is the error this model was built to avoid. [Why the whole spectrum](#calc-windows).

[drawing: islands] Caption: Two islands, each modelled as a screen between its two extreme-bearing vertices, with open channel between them.

### [aperture-baja] The Baja coast

The south edge of every window is a single point on the Mexican coast, a rocky headland {{geo:baja-km}} from the center break, that the whole coast from the border to Rosarito sits behind. Because it is far away, 100 m of error there moves an edge only {{geo:costs:coronado_center:Baja peninsula}}. NOAA's charts put this stretch of coast a few hundred metres out to sea, which put every south edge almost a degree too high, so the headland is read off Esri World Imagery instead; radar topography and the seabed survey agree with it. No coast further south, checked as far as 29° N, comes within a degree of it.

### [aperture-breaks] Why three breaks 2.8 km apart differ

As you walk south along the sand, the line to the Point Loma tip swings west, and the west window opens with it:

[table the page fills in: geo-west]

[drawing: near] Caption: The west edge of each window is the ray to the Point Loma tip. It sweeps as you walk the sand, and that sweep is the whole difference between the three breaks' windows.

So a west swell reaches South more easily than North. That is the window. The seabed then has its own say, and it can reverse the order. [The worked hour](#calc-hour) is an example where it does.

### [aperture-chords] Breaks, chords and shore normals

Each break is a short stretch of shoreline, a *chord* between two charted vertices, and its position is the chord's midpoint. The *shore normal* is the direction straight out to sea, at right angles to the chord. It is the reference for everything that depends on which way the beach faces: whether a wind is offshore, and which way the map on each card is turned.

[table the page fills in: geo-breaks]

Where along the coast each break sits is a surfer's choice, not a chart's. Position matters: it sets the window. The chord's angle does not move the window at all (both window edges come from the blockers), but it does set the normal.

### [aperture-tables] Reference tables

Bearings are the direction swell comes FROM. “100 m moves it” is how far the edge swings if that one vertex is wrong by 100 m (328 ft): the leverage of each coordinate.

#### Windows, and the vertex behind each edge

[table the page fills in: wtable]

#### Vertices in use

[table the page fills in: vtable]

#### Distances

[table the page fills in: dtable]

### [aperture-map] Explore the map

The full drawing. Drag to pan, scroll or pinch to zoom, tap a ray, vertex or distance for its details, and switch breaks and layers on and off.

## [calc] The swell calculation

Each break's headline number is built in eight steps, and each step is one row of the calculation table that folds out under the card's headline. Every step is textbook physics on charted and surveyed inputs. None of it has been fitted to anything, because nothing at these beaches has been observed to fit it to.

Buoy*→*Windows*→*Refraction*→* Diffraction*→*Bottom friction*→*Shoaling*→* Local chop*→*Wave break

Each step below says what it does, which model was chosen and why, the math, and what it did to the worked hour. The math is in metres and seconds, the units the buoy and the model publish and the chain runs in. Results are given in feet first, as on the cards.

### [calc-hour] One worked hour

Monday 28 September 2026, 19:00 UTC (12:00 PM local), on the “LIVE” chain. The buoy read 4.3 ft (1.30 m), peaking at 11.8 s from 188°: a south swell with west swell under it. The airfield had a 9 mph (8 kt) wind from 270°, and the gauge read 6.6 ft (2.01 m) above its low-water datum. Here is what the chain made of it at each break:

[table the page fills in: worked-table]

The ordering is the point. Through the straight-line windows alone, South's was the biggest (0.90 m against North's 0.84 m), because its west window is widest. Over the seabed, North came out on top, 3.6 ft (1.09 m) against 2.9 ft (0.89 m) at Center and 3.1 ft (0.94 m) at South. The window alone would have ranked them the other way round. That reversal is a *claim*, physically derived and unchecked. It is exactly the kind of claim the beach observation log exists to test. [The log](#confidence-log).

The steps below follow North. These figures were rebuilt from the archive with the chain as it stood on 2 October 2026. A test rebuilds the same hour on every change, so if the chain moves, this page has to move with it.

### [calc-buoy] Buoy

NDBC 46232 publishes its spectrum every hour: for each of 64 frequency bands, the energy in that band and four numbers that describe which directions it came from. Height comes from the total energy:

```
m₀ = Σ E(f)·Δf                      total energy over the 64 bands
Hs = 4·√m₀

worked hour
m₀ = 0.1050 m²
Hs = 4 × √0.1050 = 1.296 m           → 4.3 ft (1.30 m)
```

Direction is harder. The four numbers per band (two mean directions α₁, α₂ and two concentrations r₁, r₂) don't give the spread of directions on their own. They have to be read back into a spread, and there are two standard ways to do it.

> **Model choice · maximum entropy**
> The usual two-term Fourier series spreads energy wide and can go below zero, and clipping the negative part adds energy that isn't there. The maximum entropy method (Lygre & Krogstad, 1986) builds the narrowest spread consistent with the four numbers and can never go negative. The page uses maximum entropy. Where it cannot be computed for a band, that band falls back to Fourier, and the fallbacks are counted.

```
Fourier:  D(θ) = (1/π)·[½ + r₁·cos(θ−α₁) + r₂·cos 2(θ−α₂)]
MEM:      D(θ) ∝ 1 / |1 − φ₁e^(−iθ) − φ₂e^(−2iθ)|²
          c₁ = r₁e^(iα₁),  c₂ = r₂e^(2iα₂)
          φ₁ = (c₁ − c₂c₁*) / (1 − |c₁|²),   φ₂ = c₂ − c₁φ₁

worked hour, the peak band (0.085 Hz, 11.8 s): α₁ = α₂ = 188°, r₁ = 0.94, r₂ = 0.87
Fourier:  below zero over 138° of the circle; clipped, it carries 24% more energy than it should
          half-power width 91°
MEM:      half-power width 10°, centred on 187–188°
```

On a narrow swell the difference is large. Maximum entropy puts this band's energy where the swell is, so the windows downstream see it in the right place.

### [calc-windows] Windows

Each break's windows are applied to the whole spectrum, every frequency and every direction, and the energy aimed through them is added up:

```
m₀,window = ∫∫ E(f,θ) · T(θ) dθ df     T = 1 inside a window, 0 outside
Hs,window = 4·√m₀,window = Hs · √(share)

worked hour, North
share     = (0.839 / 1.296)² = 0.419     42% of the energy is aimed through North's windows
Hs        = 1.296 × √0.419 = 0.839 m      → 2.8 ft (0.84 m)
Center 0.875 m (46%), South 0.899 m (48%)
```

> **Model choice · integrate, never test one direction**
> Testing a single “mean direction” against the windows gives a yes or no: a swell from 190° would read as fully blocked by the islands, and one from 192.6° as fully open. Integrating the spectrum shows the islands for what they are, a small partial reduction, and Point Loma as the large one. So a single bearing is never tested anywhere on the page.

[drawing: near] Caption: North, Center and South's windows shaded. The edges are straight lines here. The next two steps bend them and soften them.

At this step the edges are hard and the lines are straight, as if the sea had no bottom. This row is also what the [Window chart](#charts-live-swell) plots as a share of the buoy.

### [calc-refraction] Refraction

Swell slows down in shallow water, so a wave crossing the shelf at an angle bends toward the shallows. Rays are traced *backward*: from a start point in 5 m of water straight off each break, out over the surveyed seabed until the water is deep, for every frequency band and every half-degree of arrival heading. Each ray then says which offshore heading it really came from, and whether that heading is open.

```
ω² = g·k·tanh(k·h)                   how fast a wave of period T = 2π/ω travels in depth h
c = ω/k,   c_g = ½·c·(1 + 2kh / sinh 2kh)

12.5 s, North's leading train
deep water   L₀ = gT²/2π = 244 m,  c = 19.5 m/s
5 m depth    L  = 86 m,            c = 6.85 m/s

sin θ / c = constant along a ray     Snell's law, on a straight, even beach
a swell 30° off the normal in deep water arrives 10° off it in 5 m
```

The energy that arrives comes from S(f,θ)·c·c_g staying constant along each ray, which gives refraction and the height change together. The next rows split those apart. This row is refraction alone, with every window edge still a hard shadow, so its change from the Windows row is the seabed and nothing else.

> **Model choice · backward rays over the whole seabed**
> Tracing from the beach outward means every ray that reaches the break is found, and none is wasted on water that never arrives. The seabed is the USGS CoNED survey near shore with GMRT further out, the islands' own shelves included. Point Loma, the islands and Baja are land the rays stop on; GMRT leaves out two of the three Coronado Islands, so all three are drawn in from satellite imagery. The method is the one Scripps' CDIP uses for its coastal model, checked here against Snell's law on a flat test beach.

```
worked hour
North    0.839 → 0.830 m    −1.1%
Center   0.875 → 0.627 m   −28%
South    0.899 → 0.691 m   −23%
```

This is the step that reversed the order. North's seabed delivered almost everything its window let in. Center's and South's lost a quarter. The table measures that difference; it does not explain it, and the bathymetry in front of each break is different.

### [calc-diffraction] Diffraction

A shadow edge is not sharp. Swell leaks round a headland into its shadow, and some of the energy grazing the edge is lost. Each window edge is softened, measured along the *bent* rays from the previous step, because the ray that grazes an edge is refracted again between the edge and the beach.

```
u = x · √( 2 / (λ·D) )               x: how far the ray passes the edge (negative: inside the shadow)
                                     λ: wavelength there, D: distance on to the break
straight edge (Point Loma, Baja):
K(u) = ½·[(C(u) + ½)² + (S(u) + ½)²]  C, S the Fresnel integrals

u   −2      −1      0       +1      +2
K   0.012   0.041   0.250   1.259   0.844
at the edge itself a ray carries exactly a quarter of the open-water energy

12.5 s at the Point Loma tip, 4.7 km from North: 100 m past the edge is u = 0.13
```

The islands use the same idea twice. By Babinet's principle an obstacle is open water minus the wave through a slit its shape, so each island is a slit subtracted from open water.

A ray that runs into an island brings only what diffracts round it, along the heading of the nearest ray that clears the island, carrying the share the formula gives for its place in the shadow. Behind a headland — Point Loma's tip, the Baja tangent — it brings what arrives across the strip beside the edge where diffraction acts: every ray that clears the edge inside it, weighted evenly, because rays grazing a headland leave the shelf on headings that jump from one to the next.

[drawing: islands] Caption: The two island screens. Each is diffracted as its own slit, so the channel between them stays open water.

```
worked hour
North    0.830 → 0.873 m    +5.2%
Center   0.627 → 0.659 m    +5.1%
South    0.691 → 0.774 m   +12%
```

Diffraction added at all three, most at South: more leaked into the shadows than was lost along the edges.

### [calc-friction] Bottom friction

Swell crossing shallow water loses energy to the seabed, and a bigger sea loses a bigger share of it: the water moves faster over the bed. The loss is computed along each ray's own path, for the sea arriving that hour and at that hour's tide.

```
d(flux)/ds = −flux · C·ω² / (g²·sinh²(kh)·c_g),    C = f_w·g·U_rms/√2
U_rms = ω_p·H/(4·sinh(k_p·h))                the water's speed at the bed
f_w from U_rms/ω_p and the bed's roughness k_N = 0.05 m     Madsen et al. (1988)

12.5 s, energy kept per kilometre of ray, at mean sea level
           a 1 m sea   a 3 m sea
h = 30 m     98.8%       98.3%
h = 20 m     97.4%       96.0%
h = 15 m     95.7%       93.1%
h = 10 m     91.1%       85.7%

worked hour, tide +1.02 m
North    0.873 → 0.695 m   −20%     energy × 0.63
Center   0.659 → 0.568 m   −14%
South    0.774 → 0.662 m   −14.5%
```

> **Model choice · Madsen's friction law, untuned**
> The law and the bed's roughness are SWAN's defaults, from the literature, and have not been adjusted. Because the loss depends on the sea, it is worked out ahead of time along every ray for a range of heights, periods and tides, and read off for the hour's own: the break's height in 5 m of water before friction, its peak period and the tide. The sea each ray crosses is estimated from that height, not modelled wave by wave. Until November 2026 the chain used the JONSWAP law, a fixed share whatever the height, which took less from every sea and least from the biggest.

### [calc-shoaling] Shoaling

As water shallows, waves slow and bunch up, and their height grows. This row puts back the growth the refraction step kept separate, from deep water to the 5 m start point.

```
Ks² = c_g,deep / c_g(h)

12.5 s into 5 m:  c_g = 9.76 m/s deep, 6.56 m/s at 5 m
Ks  = √(9.76 / 6.56) = 1.22           +22% in height

worked hour, the whole spectrum
North    0.695 → 0.851 m   +22%
Center   0.568 → 0.683 m   +20%
South    0.662 → 0.745 m   +13%
```

> **Model choice · hand over at 5 m**
> The ray tables stop in 5 m of water, close in and still inside Point Loma's shadow. From there the surf zone takes over (step 8). A table that stopped further out would describe water outside the shadow, a different place. The surf zone itself starts a little further out than the tables stop, because on big days the waves are already breaking before 5 m.

### [calc-chop] Local chop

Wind makes its own small waves close to the beach, which the buoy never saw. Their height depends on the wind and on the *fetch*, the stretch of open water it blows over before it reaches the break.

```
u*² = C_D·U₁₀²,   C_D = 0.001·(1.1 + 0.035·U₁₀)
g·Hm0/u*² = 0.0413·(g·X/u*²)^½       X: the fetch
g·Tp/u*   = 0.751·(g·X/u*²)^⅓        capped where the sea is fully grown

worked hour, North: 8 kt from 270°, fetch 2.3 km, closed by Point Loma
U₁₀ = 4.12 m/s,  C_D = 0.00124,  u* = 0.145 m/s
Hm0 = 0.092 m,   Tp = 1.1 s           → 0.3 ft (0.09 m)

chop and swell add in energy:
√(0.851² + 0.092²) = 0.856 m          +0.6%
```

> **Model choice · two kinds of fetch**
> The growth law is the Coastal Engineering Manual's (US Army Corps of Engineers, 2002). Only a wind blowing from the sea toward the break makes chop that reaches it. When the upwind line ends on land (Point Loma's lee, the islands, Baja), the chop is grown fresh over that short stretch. When it runs out to open sea, the buoy's spectrum already holds the wind sea made upwind of it, so only the extra growth over the water *between* the buoy and the break is added. Adding a whole fresh sea there would count it twice.

On the “LIVE” tab the wind is KNZY's; on the Forecast tab it is the National Weather Service's forecast at Coronado. An hour with neither has no local chop: the model's wind at the buoy is out at sea, too strong for Point Loma's lee and blind to the wind near the shore.

### [calc-break] Wave break

The sea at 5 m is carried along the surveyed beach profile, the depth every 2 m straight in along the shore normal to dry sand. The profile starts further out than 5 m: in 10 m of water at Center and South (about 530 m and 380 m out) and 7 m at North (about 70 m out). The 5 m sea is first carried back out to there as if nothing broke, then in again, so a sea that is already breaking before 5 m breaks where it does. The tide is added to the depth. As the water shallows the waves grow until the biggest start breaking and lose energy faster than shoaling adds it. The reported height is the largest along the way, and the depth where that happens. On the biggest days that can be deeper than 5 m.

```
d(E·c_g·cos θ)/dx = −D,   E = Hrms²/8                energy flux in, minus breaking
D = ¼·α·f_p·Qb·Hmax²,   α = 1,   Hmax = γ·h           Battjes & Janssen (1978)
(1 − Qb) / ln Qb = −(Hrms / Hmax)²                    Qb: the share of waves breaking
γ = 0.5 + 0.4·tanh(33·s₀),   s₀ = Hrms,deep / L₀      Battjes & Stive (1985)

worked hour, North: 0.856 m at 5 m, 12.5 s
Hrms,deep = 0.856/√2 × √(6.56/9.76) = 0.496 m
s₀ = 0.496 / 244 = 0.0020  →  γ = 0.527

tide at the open coast: +1.022 m above mean sea level  (see the Tide card's math)
largest Hs 93 m in from the start point, in h = 2.11 m of water
Hmax = 0.527 × 2.11 = 1.112 m,   Hrms = 1.000/√2 = 0.707 m
(Hrms/Hmax)² = 0.404  →  Qb = 0.112                   11% of waves breaking

Hs = 1.000 m                         → 3.3 ft (1.00 m), breaking at 7 ft (2.1 m) depth   +17%
```

> **Model choice · the standard 1-D surf zone, γ from the literature**
> One line straight in, the same all along the beach, one period (the peak's). That is the textbook surf-zone model and no more. The breaker index γ is taken from Battjes & Stive and not tuned. Fitting it to anything here would be calibration, and there is nothing observed at these beaches to fit it to. Where the profile starts is measured, not tuned: deep enough that no recorded hour has its waves breaking there yet, and close enough in that the depth contours still run along the beach and North stays inside Point Loma's shadow. Bottom friction between there and 5 m is already in the 5 m figure, so here it acts before the breaking rather than with it; that changed no recorded hour by more than 1%.

If the waves were already breaking where the profile starts, the true break would be further out still. The Wave break row would then say “at 33 ft (10 m) depth or deeper”, and its height would be marked ≤ as an upper bound. No recorded hour does this since the profile was extended on 18 November 2026; with the profile starting at 5 m, some of the biggest days did. Without a measured tide no breaking height is computed at all, and the card shows the 5 m figure, labelled with its depth. That is why no hour before 17 September 2026 has one.

### [calc-table] Reading the calculation table

The caret at the end of a card's headline folds out the table. Each row is one step above. **Change** is what that step added or took away, **%** is that change as a share of the row before, and **Hs** is the height after it. Read down, the last row is the headline. A step whose row is missing was not in the build that made that hour.

The Local chop row names the chop's period and the fetch it grew over: behind land, the water to the land upwind; over open water, the reach between the buoy and the break. The last row is the breaking height at the tide of that hour.

### [calc-not] What the number is not

- **Not a face height.** It is a *significant height*: the average of the biggest third of waves, trough to crest, the way buoys and wave models measure height. A surfer's call is different again, and the conversion between the two has never been fitted, because nothing has observed these breaks.
- **Not this season's sand.** The beach profile is the 2016 CoNED survey. A sandbar would move where and how the waves break, and nothing here knows where this season's bars are. On a profile without bars the tide changes *where* the waves break far more than *how big* they are.
- **Not checked.** Every step is physics and none has been compared against the sand. [Confidence and verification](#confidence).

## [swell] The Swell card

### [swell-tabs] Break tabs and the Buoys tab

One tab per break, ranked by how much of the buoy's energy its windows let through, with the Buoys tab always last. It shows the swell at NDBC 46232, 29 km offshore, with nothing in the way, so it is always the biggest number, and it is the one the breaks are measured from. On a wide screen there are no break tabs: the breaks sit side by side, North to South, and the buoys are a card of their own ([On a wider screen](#start-wide)).

Every card's provenance sits in its title row, across from the title: the station at the right edge, and to its left, after a thin divider, a word in grey. On “LIVE” the station carries a dot, and the grey word says how long ago the reading was taken. Tap either and it shows the [countdown](#swell-countdown) to the next reading for 5 seconds, then the age again. The Wind card's station is “METAR KNZY” and the Tide card's “NOAA 9410170”. Point Loma South's station reads “NDBC 46232”, Tanner Bank's “NDBC 46047” and San Clemente Basin's “NDBC 46086”: each buoy's spectra reach this page through NDBC, and this page names every buoy by NDBC's number, in its charts and here. NDBC 46232's provenance sits in the Swell card's title row, above every swell tab, the break tabs included, because every break's numbers come from its spectrum. On the Buoys tab, NDBC 46086's and NDBC 46047's sit above their own headlines, with no title beside them.

The dot sits inside a thin ring that empties clockwise from the moment the reading was taken to when the next is due, so the ring is the countdown, drawn. While the reading is on time the dot is green. Once the next one is due the ring has emptied and the dot fades in and out. Once it is overdue the dot is red, with no ring; the word beside it still shows the age, and a tap shows the red “Overdue” count for five seconds. The dot and the countdown change together, from the same two instants. With reduced motion on, a due dot holds at half strength instead of fading.

On Forecast, every card's provenance sits in its title row the same way, with no dot, because a model run is not a feed arriving on a clock. The swell: “NDBC 46232”, the buoy the model is read at, with “GFS-Wave” in grey beside it; a tap shows the run and how far ahead of the hour it was made, as in “Oct 15 at 5:00 AM, 9 h ahead”. The local wind: “NWS”, with the forecast grid cell beside it; a tap shows when the National Weather Service last updated that grid, which under a past hour is the update the build that showed it read. The tide: “NOAA 9410170”, with “Harmonic” and the [measured departure](#tide-departure) from the prediction that the hour carries beside it, as in “Harmonic +1.5 ft”, or “Harmonic” alone when it carries none; a tap shows when the build last measured that departure and worked the hours out, which under a past hour is the build that showed it. As on LIVE, the tap's text shows for 5 seconds, then the grey text again. The hour itself is the one in the bar above the cards.

On “LIVE” the Buoys tab also shows NDBC 46086 at San Clemente Basin, 81 km west-south-west. It is read the same way as 46232: the combined height of its directional spectrum, and its [swell trains](#swell-trains), with a train fed from two directions naming both. It is not open ocean: it sits inside the south break's window, the only buoy besides NDBC 46232 that does, and outside North's and Center's. It is still not carried to any break, because a buoy 81 km out is not the sea at the beach and NDBC 46232 has no stand-in, and no number on any other tab comes from it. Its spectra are stamped every half hour, at :20 and :50, so it has its own observed time and its own [countdown](#swell-countdown), measured on its own readings.

Under it is NDBC 46047 at Tanner Bank, 222 km west, the buoy in the array that the islands shadow least, read the same way. It is open ocean outside every break's windows, so it too is not carried to any break. It is there so the swell before the Channel Islands and the Bight can be read beside the swell at NDBC 46232. It too stamps at :20 and :50, with its own observed time and its own countdown. The Forecast tab's Buoys tab shows NDBC 46232 only, because the model run is read at NDBC 46232 alone.

Each buoy's headline folds out, as a break's does: tap it, or the caret at its end, and what belongs to it opens beneath it — its swell trains, its rose and, under it on a grey plate, the buoy's station block. It opens with readings, each with its own time and grey once that reading is three hours old: the peak period and the direction it comes from, the mean period and the directional spread at the peak, all from the same spectrum as the headline; then the water temperature, the wind and its gusts, and the pressure from the buoy's standard meteorological report. A reading the buoy has never sent is left out (NDBC 46232 is a Waverider and reports no wind or pressure); one it has not sent in a day says so. The mean period is Tm02, the square root of the spectrum's zeroth moment over its second, over the same energies as the headline height; NDBC's own average period is computed differently and can differ from it. The spread is √(2(1 − r1)) at the peak, from the buoy's first directional moment: narrow is a clean swell from one direction, wide a mixed sea. Under a hairline, each with a symbol: how far offshore the buoy is and its bearing from Center break, both worked out from NDBC's position for it, its coordinates linked to its station page at NDBC, and the depth of water that page gives; how often it reports and how soon a report is usually collected; and what it is used for here, one line each. It is closed until opened, except NDBC 46232's, which opens whenever the Buoys tab is selected. Each buoy opens on its own, and the page keeps them as the reader left them across a refresh. On the Forecast tab it folds NDBC 46232's trains for the hour picked, its rose, and a station block of the model run rather than the buoy: the peak, the mean period and the spread at the peak, worked out as above from GFS-Wave's own spectrum for that hour, and the model's wind at the buoy, with no time lines, since every one is the picked hour's; no water temperature or pressure, which the model does not carry; where the buoy is, as above; how often a new run comes out and how long after its cycle; and what the model run at NDBC 46232 is used for. The model's spectrum reaches shorter periods (about 1 s) than the buoy measures (about 1.7 s), so its mean period and the buoy's are not the same measurement. The observed line under a past hour stays out of the fold, as it does on a break's tab.

### [swell-headline] The headline

The breaking height, in feet with metres in parentheses: “3.6 ft (1.09 m) breaking height”, or in one of the two by [the Units setting](#settings). The depth it breaks in is the last row of [the calculation](#calc-table), under Wave break: “at 8 ft (2.4 m) depth”. When there is no tide to break it at, the headline is the height in 5 m of water and says so. The caret at its end opens the calculation.

### [swell-lines] The moving crests

The pale lines moving over the water behind the card on “LIVE” are the swells its headline names, seen from above: each line is a crest, the card's foot is the beach, and Point Loma is off to the right. They come from each swell's direction offshore and pass at its real period, one every 14.3 s for a 14.3 s swell. A longer period's are further apart and faster, and a swell carrying less energy than the first is fainter. How they bend is worked out from the depth of the seabed off Coronado. They are a drawing, not a measurement: nothing here watches a crest, and no number on the page comes from them. The water's color says nothing about the sea.

### [swell-drawing] The window drawing

Until 16 November 2026 each break's card opened on this drawing, with the map a button away. It is how this project first worked the beach out (window, shadow, then the energy and its direction), and it is kept here, working, as that record. It has not left the card: hidden there, it is what the map reads its windows, shadows, arrows and captions from, and a browser that cannot draw the map (one without WebGL) shows it in the map's place.

Tap a shadow for the land casting it and the share of this swell it takes; tap a window for the land either side and its width; tap an arrow for that train. Tap it again, or the sand below the shoreline, to return. A mouse previews on hover, and the keyboard reaches every part with Tab.

The drawing stands at the break, facing straight out to sea. The half-circle above the shoreline is every bearing the beach faces, and the land either side of the break closes some of them off. What it leaves open is a window, the swell's only way in. A window is named by the land either side of it, never by a direction: the land is what makes it, and each time the land was charted more closely, the windows moved with it.

What the windows leave is shadow, grey, cast by the land that closes the window beside it. A shadow is not the land: it is the swell that land keeps from this break, and it differs at each break because each sees the land from its own place. Before 26 September 2026 the card gave the windows in one list and the land taking the swell in another; the drawing put them in one picture. A swell spreads over many bearings, so no shadow simply lets a swell through or stops it: each takes a share, and that share is what a tap on a shadow gives.

Each arrow is a swell train, coming in from the rim along the direction its energy came from offshore, the frame the windows are drawn in; the leading train's arrow is the heaviest. A train from behind the beach gets no arrow, because it cannot arrive, and a train fed from two directions gets one from each. From 22 October 2026 a picked train also showed its direction in 5 m of water, as an arrowhead at the break. By 5 m nearly every swell arrives within about 16° of straight in, so on 10 November the drawing went back to the offshore direction alone ([Which way a swell arrives in 5 m of water](#swell-bend)).

A view from the break has bearings but no distances. On 10 November 2026 the map put the same windows at true scale over the seabed, turned the way the drawing is. A first version of the swell filling in was drawn on this drawing that day and dropped: from the break, swell bending round Point Loma's tip can only be drawn as energy crossing its shadow. On the map it follows the rays the calculation traces. On 16 November 2026 the map became the card's only view.

### [swell-map] The map

Each break's windows at true scale, over the seabed the swell crosses on its way in. The map is turned the way the break faces, its shore up, and it opens zoomed in round the break, at one scale for all three breaks. A browser that cannot draw it (one without WebGL) shows [the window drawing](#swell-drawing) in its place.

Each window edge is a line from the break to the charted point of land that forms it; tap that point for the land's name and its distance. The dashed lines are the coast the model has, as it has it: they show how few charted points the windows stand on. The breaks' shorelines, NDBC 46232, NDBC 46086 and NDBC 46047 at Tanner Bank are marked. Tap a window, a shadow or an arrow to pick it; the train lights in the map's one warm colour, gold on the dark page and orange on the light one. Pick a train in the list and the map shows it too.

The seabed is drawn from the same depth grids the swell is carried over: USGS CoNED 2016 near the beach, GMRT farther out, with the Coronado Islands drawn in from satellite imagery where GMRT leaves them out. It is drawn as shapes, not pictures, so its edges stay sharp at any zoom: bands of depth, paler for shallower water, a contour line at 5, 10, 20, 50, 100, 200, 500, 1,000 and 2,000 m, the shoreline, and the land. Each grid is drawn from the zoom its cells are fine enough for: close in from 8 m cells; out past Tanner Bank, where the map stops zooming out, from 400 m cells, for context only. The shoreline is mean high water, the line a nautical chart draws, taken from the survey as it is; the deeper lines are drawn from depths smoothed over about one cell, so they do not trace each cell's noise. Only the sea is coloured as water. The swell calculation reads the grids themselves. The map follows the page's light or dark theme. Nothing on the map is a photograph. On a phone, one finger scrolls the page and two move the map; with a mouse, drag to move and hold Ctrl (⌘ on a Mac) while scrolling to zoom. The return button goes back to the opening view.

On the LIVE tab, picking a train on the map shows a play button and a timeline along the map's foot. Play it and the train comes in along its rays: each line is one of the rays the swell calculation traces over the seabed ([step 3](#calc-refraction)), drawn along the path it was traced on, stronger for more of the train's energy. On the dark page the light adds up where the rays crowd, as the energy does; on the light page the rays lie over each other. A ray starts as far out as the calculation can follow it: where the seabed it is traced over ends, up to about 60 km out, or nearer where land or water too shallow for it to run straight (half its deep-water wavelength) lies across its way. It runs straight in to where the seabed starts to bend it, then turns over the seabed to 5 m of water and on to the break. Each period travels at its own speed, so the longest arrive first. The timeline counts minutes after the same swell passed NDBC 46232, where the calculation takes the buoy's measurement to hold, so most rays start before 0; under the map, the periods in so far and the height so far, and at the end the minute by which almost all of it (98%) is in, with the train's own height. Drag the timeline to read any minute. A ray the land blocks carries nothing straight in; what diffraction brings round an edge is drawn on the nearest ray of the same period that clears it. These are the rays the calculation follows, not waves: nothing here is a crest, and nothing has observed it. Wherever rays cross, the ray method is at its limit, and swell wrapping round a headland tip is where it is least sure.

### [swell-bend] Which way a swell arrives in 5 m of water

Every train's arrow on the map is the direction a train's energy came from offshore, the frame the windows are drawn in. On its way in, a swell slows over the shallowing seabed and turns toward the shallows ([step 3](#calc-refraction)), so by 5 m of water it comes from much nearer straight out to sea: where each ray carrying a train's energy arrives from at the start point, averaged by the energy each carries.

The table is the same calculation for one narrow swell at a time: 14.3 s, spread ±10° about each offshore heading, through the soft window edges and bottom friction as a train is, the friction for a sea 1 m high in 5 m of water at mean sea level. A dash means less than a tenth of that heading's energy reaches 5 m, too little for its direction to tell you anything.

[table the page fills in: bendtable]

At 10 s and 18.2 s instead of 14.3 s, the heading in 5 m moves by 3° at the median and 10° at most, over the 27 cells all three periods give.

Read down a column and a wide spread of offshore directions arrives inside a narrow one. By 5 m of water, the direction a swell came from offshore is mostly gone: from anywhere the windows let in, it arrives within about 20° of straight in.

Most of that turning happens well out to sea, not at the beach. Each break sits behind a wide, shallow shelf, 8 to 15 m deep for 3 to 5 km, and a swell is turned crossing it. The shelf is uneven, so neighbouring rays are turned by different amounts and cross each other: about half of them swap order between deep water and 5 m. That is how a swell can end up on the far side of straight in: at Center, one from 230°, west of the 214° normal, arrives from 205°, south of it. The seabed close to each break faces the way its beach does; it is the shelf further out that does this.

So the offshore direction decides how much swell gets in, through the windows; near the sand it says much less about the direction the waves come from. And where rays cross, the ray method is at its limit: read each heading as a few degrees either way, not to the degree.

It stops at 5 m. The last few metres turn a swell further still, and nothing here observes either. Physics on the surveyed seabed, fitted to nothing; generated by python -m forecast.bending --write from the same tables the cards use.

### [swell-trains] Swell trains

The number is rarely one swell. The spectrum is split into separate trains, each with its height, period and direction, and the local chop is listed as its own train, tagged. The trains add up, in energy, to the number above them. When there is only one train, and its height is the number above it, its line gives only its period and direction, rather than repeating the height.

A train is tagged *wind sea* when the wind is driving it: when the wind along its direction is faster than its waves travel, a test called wave age. A wave of period T moves at about 1.56 T metres a second in deep water, so a 6.7 s train needs about 14 kt of wind blowing along it, and a 5 s train about 10 kt. NDBC 46232 measures no wind, so on “LIVE” the wind is NDBC 46086’s, over open water offshore. Until 30 November 2026 KNZY’s wind on the sand had to agree too; on land it reads lighter than the wind over the water, and it held back most of what 46086 named. Between August and November 2026, when 46086’s wind was driving a train, a third anemometer that plays no part, Tanner Bank (NDBC 46047), agreed 88% of the time, and the model’s wind at the buoy 57%. The test is made on the buoy’s trains, and a break’s train carries the tag of the buoy train it is.

*Wind sea* in italic is a sea the wind drove and has let go: 46086’s wind is not driving it now, but it can be followed back an hour at a time, as the same swell (within a quarter of its period and 45° of its direction), to an hour when it was. A missing hour ends the trail, and so does an hour the buoy did not list the train. Between August and November 2026 the wind had let go of such a sea a median of 5 hours before, and never more than 30. On the Forecast tab the model decides, from its own wind at the buoy and its own rule for what it calls wind sea, and nothing is in italic. Until November 2026 every train shorter than 8 s was tagged; by the wind, most of them were not being driven, but had been raised by wind further off and had travelled in. A short train with no wind behind it, now or lately, has no tag: its period already says it is short. Nothing here watches the sea being driven; this is a test of the wind.

A sea in italic can sit beside local chop from the same direction. The italic is 46086’s wind on the sea offshore; the chop is KNZY’s wind on the water near the beach, and only the growth the buoy could not have seen. Two winds, not a contradiction.

The split happens in two steps. First by period: the energy is followed from long periods to short, and cut wherever it dips between two peaks. A dip counts only if it is deeper than the buoy's own sampling noise could make it, so a single swell is not cut in two by the wobble between neighbouring bands. Then by direction: where one of those pieces gets its energy from two directions, each carrying a fifth of it or more, it is divided heading by heading, and each direction becomes its own train with its own height, and its own period, read from its own energy. A south swell at 14 s and a west-north-west swell at 12 s that share a stretch of periods are two lines, not one line with two directions.

The biggest train at the buoy need not be the biggest at a break, because the windows take whichever trains point at the blocked sectors. In the worked hour the buoy's lead was 11.8 s from 219°, and North's was 12.5 s from 206°.

So at a break there is one more step. The windows trim each of the buoy's trains differently, and what is left of two of them can sit side by side with no dip and no second direction for the split to find. On 3 November 2026, North's one train, 16.7 s from 228°, was the buoy's south-south-west swell at 14.3 s with three tenths of its energy from the buoy's west swell at 18.2 s, and its period and heading were neither swell's. Every train at a break is therefore checked against the buoy's own trains, and where a second one of them carried a twentieth of its energy or more, it is divided into them: each its own line, with its own height, period and direction. A twentieth of the energy is about a fifth of the height, because height goes as the square root of energy. One more check comes first. The buoy separates two swells by drawing a line between their headings, so the edge of one swell's spread can fall on the other's side. A divided piece is shown as the second swell only when its own heading is nearer that swell's heading at the buoy than the first's; otherwise its energy stays with the first swell. In tests on made-up swells where the right answer is known, this showed fewer false second swells than the rule it replaced, and missed fewer real ones. It cannot part two swells the buoy itself read as one; nothing at the break can.

The reverse is kept. One swell at the buoy can reach a break as two lines. It may come through two windows, such as the gap between Baja and the islands and the open water past them; or partly through a window and partly bent round its edge; or the windows and the seabed may leave its energy in two parts with a dip between them. Which of these made the two lines is not worked out, so the page does not say. Each line is energy that arrives, so each keeps its own line. The two lines sit together under a thin bracket, placed by the bigger of them, so on those hours the list is ordered by swell first and height second. Tapping either line lights both, and both arrows on the map, with one caption naming the swell as the buoy read it.

Lines are bracketed only when their energy came from one direction at the buoy as well: within 20° of each other there, read in each line’s own periods. One train at the buoy is not always one swell. When nothing in its spectrum dips, the buoy keeps a small south swell under a big west one as a single train, and the windows can then show the two at a break as separate lines. On 5 November 2026 North read a SW 16.7 s line and a W 10.5 s line from what the buoy held as one train; at the buoy their energy came from 247° and 281°, so they are not bracketed. In tests on made-up swells where the right answer is known, single swells kept their bracket 107 times in 111, and wrong brackets fell from 79 to 5 where a weak swell sat under a big one. A bracket is all of a train’s lines or none. Two swells less than about 30° apart that the buoy read as one are still bracketed: at the buoy they look like one swell.

What the buoy cannot tell apart, no split can. A buoy reports four numbers about direction for each band, and from those one swell 20° wide and two narrow swells 30° apart look the same. Read by maximum entropy, a single swell 20–35° wide even comes back as two equal peaks 32–60° apart. So two equal directions closer than 60° are kept as one swell. Two swells of the same period are told apart only when they are far apart in direction, and two from the same direction only when a real dip separates their periods.

Rarely, a single train still carries two directions it could not be divided by, and then both are given, “WSW 258° & S 180°”, with an arrow from each on the map. Every train keeps to one line, giving as much as fits beside its height and period: the degrees when there is room, the compass points alone when there is not.

This replaced, on 8 October 2026, a split by period alone, which labelled a quarter of swell trains with two directions at one period and one height — and the two directions’ own peaks sat a second or more apart on most of them.

### [swell-roses] The roses on the Buoys tab

On “LIVE”, under each buoy's reading on the Buoys tab, a rose drawn from that buoy's spectrum. Each petal points where its energy comes from, one petal for each of the sixteen compass points, 22.5° wide. Behind it is the seabed around the buoy, the Swell card map's, centred on the buoy with north up as the rose is, and reaching 40 km (25 mi) at the rose's edge for every buoy: Point Loma, the Coronado Islands and the beach around NDBC 46232, Tanner and Cortes Banks around NDBC 46047. The line under the rose says how far it reaches, because the rings are heights, not distances. Over the seabed the rose is drawn in light colours whichever theme the page is in; where the map cannot be drawn, the rose sits on the plain card. A new rose is drawn for every spectrum: hourly at NDBC 46232, every half hour at NDBC 46047 and NDBC 46086. Each rose opens paused on the newest, the spectrum its headline reads, whenever it comes into view; the play button runs the last six hours of them in a loop, then the newest holds. One clock drives every rose, so all of them always show the same moment. Along the foot of each rose is a bar, as on the Swell card map: the play button, then those six hours, with the time of the spectrum shown and a tick for every spectrum that buoy sent; a missing spectrum is a missing tick, and while the loop passes it the rose says so rather than showing the one before. A buoy that has sent no spectrum in the six hours keeps its rose: its last spectrum, however old, is drawn in grey with its date and time on the bar, and the line under it says there has been no spectrum in the last six hours. Tap or drag along the six hours to go to a moment, or step them with the arrow keys. The button at the bar's right end switches the view: **ft** for Height, **s** for Period.

On the Forecast tab, NDBC 46232's rose is drawn from GFS-Wave's own directional spectrum at the buoy for the hour picked, the same spectrum its headline and trains come from: a model, not a measurement. It opens paused on the picked hour, and the play button runs forward through the next 24 hours the hour picker offers, eight roses three hours apart, then goes back to the picked hour; the bar has a tick for each. The scale holds over those eight. A tapped train lights the picked hour's rose only, because the trains are that hour's. When this run's spectrum was unavailable and the forecast was built from its swell partitions, or under an earlier run's hour, which keeps no spectrum, the seabed stays with no rose on it and the line under it says why.

**Height** gives each sector's energy as a height. Heights combine in energy, so the petals do not add up to the combined height above them; the square root of the sum of their squares does, exactly. **Period** gives each sector's share of the spectrum's energy, split into five bands by the period of the energy, the shortest faintest and the longest boldest. Each buoy's rose has its own scale for each view, given in the one line under it, beside how far the seabed reaches and the combined height (or share of the energy): evenly spaced rings, at most five, the outermost being the largest petal in its six hours rounded up to the next ring (the next whole foot, until the petals pass 5 ft and the rings go every 2 ft), so no petal passes it. That ring is the drawing's edge, with N, E, S and W just inside it. The scale holds through the loop, so a petal that grows from one frame to the next really grew. The buoys' scales differ, so compare them by their rings, not by the size of the petals.

Tap a swell train above a rose to light its period range on it: the frequencies that train holds in the newest spectrum, in ink, over the whole rose dimmed. Where one band of periods came from two directions and is listed as two trains, each lights its own side of the rose, and the range names its directions too. The light stays through the loop, and the line under the rose names the range and what it holds in that frame. It is the same range in every frame, not the same swell: nothing follows a train from one spectrum to the next, so in an older frame the range may hold part of another. Tap the row again to clear it; a new spectrum clears it too, since its trains are new.

A petal is the height of one compass point's energy alone, so a swell spread over several points shows petals well under the combined height: on 7 October NDBC 46232 read 3 ft combined, spread over seven to ten points, its largest petal 1.8 ft.

A rose is the direction-reading method's picture of four numbers per frequency, not a measurement at each bearing, and it is the same reading the trains above it come from. NDBC 46047's spread reads broader than NDBC 46232's, so its petals spread over more compass points. The two buoys can also point one swell different ways for a real reason: NDBC 46232 sits behind the Channel Islands, NDBC 46047 in the open ocean before them. Neither rose is carried to a break.

### [swell-origin] Origin: where the swell was born

On “LIVE”, a train that came from a distant storm has its period underlined with dots and a mark to the left of it: the tropical cyclone symbol for a named storm, its eye open for a tropical storm and filled for a hurricane, or a ring for a storm read off the swell. Tap the train and a line opens under it saying where that storm was: a sea, about how far away and in which direction, and when the swell left it. The tap still shows the train on the drawing, or its periods on the rose on the Buoys tab, and a second tap closes both. Where a swell's trains are bracketed, the line sits under the bracket and a tap on any of them opens it. On a wide screen each column's trains carry their own. It is read backwards off the buoy's own spectrum. It is not a forecast, and nothing observes the storm.

Long-period waves travel faster than short ones. In deep water a wave group moves at *gT*/4π, so a 20-second swell outruns a 14-second one. A storm makes every period at once, and by the time the energy has crossed an ocean the long periods have pulled ahead. At the buoy they arrive in order, longest first, and the frequency rises in a straight line with time:

```
f(t) = g·(t − t₀) / (4π·R)          f = 1/T, the frequency of the train's peak
R  = g / (4π · slope)                the distance to the storm
t₀ = where the line reaches f = 0    when it blew
```

Every hour, each peak in the buoy's spectrum between 10 and 29 seconds is found and followed from hour to hour. A peak that moves steadily to shorter periods for at least 12 hours, starting at 13 seconds or longer, on a line straight enough to read (R² of 0.8 or more), is a readable arrival.

The direction is read where the sea is open: at NDBC 46047, Tanner Bank. Never at NDBC 46232 itself: on a north-west swell it reads two directions at once, a westerly one held near 270° and the south's, and their average falls 50 to 74° too far south. Nor at NDBC 46086 in the San Clemente Basin, which is open to the south but holds a north-west swell near 279° whatever its real direction. And not at NDBC 46047 either when its energy at that period comes from two directions, each at least 15% of it: which one is the arrival's is not known, and their average would point between them. An arrival with no direction read gets a distance and a date and no place.

An origin belongs to a train, so a break shows only the arrivals that are one of its own trains, and the buoy's tab only those among the buoy's. Only what is arriving now is shown; the Origins chart, under Charts, keeps the ones before.

Every origin is written the same way, one paragraph, whatever kind it is, and each is the same run of parts in the same order: a part with nothing to say is left out, and nothing is reworded. It opens with what it is: a hurricane or tropical storm by name, the name linking to the National Hurricane Center's page for it, with its track and map; a sea; or an **unplaced storm**, either because NDBC 46047 has the train from several directions at once or because NDBC 46047 does not have the train at all. The next sentence gives the day the swell was sent and how far away the storm was; the train's period is the one on its row. A reading's day is “about”, because it is fitted off the swell like the distance; a named storm's is the time of NHC's position. The next sentence says where the direction comes from. For a named storm it is NHC: where NHC had it, by bearing in degrees and compass point, and its winds and central pressure at that time, when it sent the train, which may not be what they are now. For a reading it names NDBC 46047 and says what it holds: the train from one bearing; the train from every one of several, so no place is given; or not the train at all, so no place is given. Then, for a named storm, how long its swell has been arriving, by its track, at the buoy where it has been arriving longest. How well that track agrees with the swell is what names the storm (described below), and is not repeated on the card; for a reading, how long the swell it is read from has been arriving, because a reading can still move while the train is arriving. Either way it reads “Arriving for … h so far.” No sources are listed under the lines: every train is read off NDBC 46232's spectrum, a named storm's too; a reading's storm is then read backwards from it, with its direction from NDBC 46047; a named storm's position, winds and pressure are NHC's best track, an analysis; and each is described in this section.

How far the distance can be taken. The same storm read independently at two buoys gives distances about a fifth apart at the median: 18% between six Southern California buoys and buoys 1,000 to 4,000 km up the swell's path (2023–2025), and 25% between NDBC 46232 and NDBC 46047, NDBC 46086 and NDBC 46258 (August to October 2026). So the card rounds to the nearest 500 miles and 500 km, says “about”, and names a sea rather than a point. A storm is an area that moves, and one running toward the coast while it blows reads nearer than it was. The version this grew out of also said which buoys upstream had seen the swell pass; measured, that check could not tell a storm 4,000 km away from one 6,000 km away, so it is not shown.

Checked against the hurricanes the National Hurricane Center tracked in the eastern and central Pacific, August to September 2026, run forward: where and when each one's swell had to arrive, against the energy the buoys measured from its direction, with the same storm moved days earlier and later, and turned 45°, as controls. Hurricane Marie's swell is found that way at two buoys independently. None of the readings this card made that season survives it: four that read as “Tropical Pacific” due south to south-south-west had no hurricane near at all, and the two that agree with a tracked storm in timing and direction (Polo, Nolo) agree no more often than shuffled directions do. A reading of a nearby tropical storm on this card has been, so far, more often wrong than right. Readings of the Southern Ocean and the north-west storm track cannot be checked this way.

**Swell from a hurricane.** What can be shown is the converse: a hurricane the National Hurricane Center is tracking, with how well its track matches what the buoys measured. Each position on its track at hurricane strength, and each after it while NHC still classes the storm a tropical storm, with open water to the buoy, says when each period of its swell must arrive: a hurricane that weakens goes on sending swell, and stays named for it; a storm that never reached hurricane strength is not. Positions whose path crosses the Baja peninsula or the mainland are dropped. As of the newest spectrum, the energy NDBC 46047 or NDBC 46086 measured from the storm's direction on that schedule is set against the same storm's schedule moved back in time, every 12 hours up to 30 days, when its swell was not arriving. The **match** is the share of those earlier moments it beats on both counts: more energy on schedule than usual for each period, and more from the storm's direction than from 45° to either side. It is stated only when the swell on schedule is livelier than usual on both counts and there are at least 20 earlier moments to beat. It is a count, not a probability, and it says where a train came from, never how big it is.

Under Origin, “Hurricane …” appears when the match is 50% or more, or “Tropical Storm …” for a train the storm sent after it had weakened: it is named for what it was when it sent that train, as its winds are. The card names the storm and says how long its swell has been arriving; it shows neither the match nor the counts behind it. Read against the control below, a match is **strong** from 90%, **partial** from 70% and **weak** from 50%. Beating a copy moved earlier means the swell on the real schedule had more energy, and more of it from the storm's direction, than the swell on the copy's schedule. The control below says how often a track moved to where its swell was not gets as far. It shows on a break only when one of that break's own trains is the storm's, and a train is the storm's only when four things hold. Its period is on the storm's schedule. It reaches the break from within 45° of the storm; refraction turns a swell here by at most about 30°, so a train further round is another swell with the same period. Tanner Bank or San Clemente Basin, whichever the storm is matched at, has that period coming from the storm, half as much again as from 45° to either side, the match's own test asked of one train. And Origin is not reading it from more than three times the storm's distance, or less than a third of it: those are two sources sharing a period and a side, and the train stays Origin's on every tab. Of the trains that pass, the storm's is the one its track has arriving closest to now, not the biggest, so every break ranks them the same way. Neighbouring trains that are one band of the storm's energy at that buoy are one swell the break's own reading cut in two, and are named together: “The 10.5 and 11.1 s trains”. One storm is never named on two separate trains: nothing measured here, nor found published, shows a storm sending two. Where the storm was, its winds and its central pressure are NHC's, from the position that sent that train, the distance rounded to 100 miles and 100 km, and the sources say so: a best track is an analysis, not a measurement.

What the words are worth. Asked every six hours from August to 10 October 2026 as of each moment, counting each storm's tropical storm days after it had been a hurricane, the card would have named Marie (4 to 10 September; strong at NDBC 46086 by the 6th, partial at best at NDBC 46047, 80%), Polo (27 to 30 September, partial at best, 78%), Odalys (26 to 29 September, partial at best, 82%) and Rachel (5 to 10 October; strong at NDBC 46086, partial at best at NDBC 46047, 79%). The same question asked of every track moved 8 to 24 days later, where its swell was not, named 17 of 74 such tracks at some moment: 15 reached partial and 7 strong. By moment, 3% of a misplaced track's are named against 13% of a real one's. The two strong ones in the first count, on 3 October, sat on another swell from the same direction: the test cannot tell two sources on one bearing apart, and a storm due west shares its bearing with the North Pacific's own storms. So a weak match is no more than misplaced tracks manage, partial is what about one misplaced track in five reached, and strong, reached by about one in ten, is the rarest by chance but not rare. WAVEWATCH III's own hindcast at the buoys is checked alongside on this page's reports, never on the card: a model.

### [swell-countdown] Countdowns: when the next reading is due

Each “LIVE” card counts down to when its next reading should be on screen. The countdown is three real events on the clock, not an interval added to the reading:

1. when the source next **publishes** a reading;
2. plus how long that source typically takes to become fetchable;
3. rounded up to the next **collection**, which runs every 10 minutes at :05, :15, :25, :35, :45 and :55;

then the page adds its own refresh, every 5 minutes.

| Source | Publishes | Typical lag | Late after | Reading at 12:00 PM, next due |
|---|---|---|---|---|
| Swell, NDBC 46232 | hourly, stamped :00 |  |  | 1:15 PM, red after 1:45 PM |
| Swell, NDBC 46086 (Buoys tab) | half-hourly, stamped :20 and :50 |  |  | (12:20 PM reading) 1:15 PM, red after 2:45 PM |
| Swell, NDBC 46047 (Buoys tab) | half-hourly, stamped :20 and :50 |  |  | (12:20 PM reading) 1:15 PM, red after 2:15 PM |
| Wind, KNZY | hourly at :52 |  |  | (11:52 AM reading) 12:55 PM, red after 1:05 PM |
| Tide, 9410170 | every 6 min |  |  | 12:15 PM, red after 12:25 PM |

It reads “Update in m:ss” (h:mm:ss past an hour, and seconds alone, as in “42 s”, under a minute: no countdown starts with a zero), then “Update due” once the typical time has passed. Only past the late time does it turn red and say “Overdue m:ss”, and not until 5 minutes after it plus the page's refresh: a collection takes a few minutes to publish what it fetched, and the update is due, not late, while it does. The publishing lag varies from hour to hour, so one deadline would either cry wolf on every slow hour or promise a time that almost never applies. Hence two figures.

Three hours after a reading, if no newer one has come, the numbers made from it turn grey: each break's height and trains on 46232's reading, each buoy's on its own, the Wind card's on KNZY's and the Tide card's height on the gauge's. They return to their usual colours when a newer reading lands. The calculation table, Origin, the provenance and the tide's predicted day keep their colours. On a rose, a frame is grey, its petals and the line under it, only if it went more than three hours without a newer spectrum: the newest frame once it is past three hours, and a frame left that long before a gap. A frame replaced in time stays in its usual colours however old it grows in the loop.

## [wind] The Wind card

### [wind-three] Three winds

- **KNZY**
  The airfield at Naval Air Station North Island, a few kilometres from the breaks. Its routine report lands at :52 each hour. This is the “LIVE” tab's wind.
- **Local**
  The National Weather Service's forecast grid at the center break, hourly for 7 days. On the Forecast tab it is the wind on the sand, and the offshore/onshore line comes from it. An hour the grid does not cover says so: KNZY's report never stands in on the Forecast tab, because it is an observation, not a forecast.
- **GFS-Wave**
  The wave model's own wind at the buoy, 29 km offshore. It is not on the card, where it read as the wind at the beach; it is drawn in grey on the Forecast tab's [Wind chart](#wind-chart), because it is the wind the model grows its wind sea from. It is never used for the offshore/onshore line.

### [wind-sense] Offshore, cross-shore, onshore or light

Whether a wind is offshore depends on which way the beach faces, and the three breaks face {{geo:normals}}. So the side is per break, in a box of its own under the reading: North, Center and South side by side, on both tabs and every layout, whichever swell tab is open.

```
offshore component = −cos(wind from − shore normal)     +1 straight off the land, −1 straight off the sea
  > +0.3   offshore          within 72.5° of straight off the land
  < −0.3   onshore           within 72.5° of straight off the sea
  between  cross-shore
  ≤ 3 kt   light offshore, light cross-shore or light onshore
  0 kt     calm                           the headline reads Calm
  VRB      no direction                   a reported wind with no direction; the headline reads Variable

worked hour: 8 kt from 270°
North   normal 194.1°   −cos(75.9°) = −0.24   cross-shore
Center  normal 213.9°   −cos(56.1°) = −0.56   onshore
South   normal 220.9°   −cos(49.1°) = −0.66   onshore
```

[drawing: near] Caption: Each break's chord, with its shore normal drawn out to sea from the midpoint. One wind, three answers.

A wind of 3 kt or less, the Beaufort scale's light air, is “light”: the card still names its side, “light offshore” and so on, but the Shore direction charts count it as light or variable, because a direction that faint barely matters and a forecast gives it one anyway. A wind of 0 kt is “Calm”: the airfield reports a calm as 0° at 0 kt, which is no wind, not a north wind. A calm or a variable wind has no side at any break, so each break reads “calm” or “no direction”. The rule lives in one place on the page, so the card and both Shore direction charts change together.

### [wind-veils] The moving veils

The soft bands moving behind the card on “LIVE” are the wind the card names, seen from above over the sea: the card's foot is the beach at Center and Point Loma is off to the right, as behind the Swell card, so an onshore wind blows down the card and an offshore one up it. They go the way KNZY's wind goes, faster the harder it blows. While it is gusting, one more comes and goes at the gust's own speed. When the wind is calm or variable, or KNZY's last reading is over three hours old, nothing blows. They are a drawing, not a measurement: each band stands for no gust that anyone saw, and no number on the page comes from them.

### [wind-pattern] The Pattern box

On “LIVE”, under the shore box, the hour's wind is named by the pattern driving it, in one of nine words: Santa Ana, Offshore flow, Pre-frontal southerly, Behind a front, Tropical, Sea breeze, Onshore flow, Land breeze or Calm; an hour no rule fits reads “No pattern called”. It is **classified**, not measured: rules run on KNZY's own report and on the sea-level pressures at San Diego (KSAN), Tonopah, Nevada (KTPH) and Daggett, in the Mojave (KDAG). Nothing here forecasts, and nothing here has observed the pattern itself.

```
Santa Ana        SAN−TPH ≤ −8 hPa  or  SAN−DAG ≤ −3 hPa     the desert's air that much higher than San Diego's
Offshore flow    SAN−TPH ≤ −5 hPa  or  SAN−DAG ≤ −2 hPa
Pre-frontal      KNZY's pressure down 1 hPa or more in 12 h, and a SE–WSW wind or gust of 12 kt or more
Behind a front   a wind shift logged at KNZY in the last 12 h, and a WSW–N wind of 10 kt or more
Tropical         KNZY's dewpoint 18 °C (64 °F) or more, the wind from E to SW
then KNZY's own  calm (0 kt), sea breeze (10 AM to sunset + 1 h, from S to NW),
                 onshore flow (otherwise from S to N), land breeze (sunset + 1 h to 10 AM, from NNW to SE, 10 kt or less)
```

A land breeze often outlasts the night, so its rule runs on to 10 AM; from sunrise the box says “Morning” where it said “Night”. A sea breeze fades after sunset rather than stopping, so its rule runs on for an hour, to where the land breeze's hours begin, and the box says “Evening” where it said “Daytime”. A variable wind has no direction for these rules to read, so no pattern is called from KNZY's own wind.

KNZY's sea is to its west as well as its south, and the breaks face SSW to SW. So a wind named sea breeze or onshore flow can still be offshore at a break: from about 310° at North, and from about 330° at all three. The box then adds which, by the shore box's own rule (“It's angled enough to blow offshore at North.”).

**What the box says.** The class, by a small symbol of its own (a weather-map mark: isobars for the two offshore classes, a front's line for the pre-frontal southerly, the same line with the wind behind it for behind a front, a drop for tropical, a sun, waves, a moon, a calm circle, and a dotted ring for no pattern). The box is shut to that line until you open it with its caret or a tap anywhere on the line; it stays as you left it, for every hour, until you close the tab. Open, it gives one sentence for the rule that named the class (“The desert is pushing air toward the coast.”), then one line of that rule's evidence at the classified hour: for the two offshore classes the desert's pressures against San Diego's, in the units you have set, the desert minus San Diego so that “+” pushes toward the coast (“Daggett, Mojave +0.14 inHg and Tonopah, Nevada +0.15 inHg”, which is 4.7 and 5.1 hPa, the unit the rules above are set in); for the rest KNZY's own reading: the 12-hour fall and the wind for the pre-frontal southerly, when the wind shifted and what it is now for behind a front, the dewpoint for tropical, the wind and the hour for KNZY's own classes. NWS San Diego quotes the same two pressure differences, as “SAN-TPH” and “SAN-DAG”; computed here for the hours its discussions quote them, 81% of SAN−TPH and 85% of SAN−DAG fall within 1 hPa of NWS's own figure. A difference that did not arrive says when it was last in, and is never filled.

**Behind a front** is called only once a front has gone through, from the wind shift KNZY logs itself, and it misses most fronts, so its absence says nothing. Its rule was fixed first and then tested on signs it does not use: rain, drier air and a dip in the pressure. Two or more of the three held in 75% of the 40 times it was called in 2021–2026, against 9% of ordinary brisk westerlies. So about a quarter of its calls do not look like a front by those signs.

**Has it reached North Island?** A Santa Ana or offshore flow is called on the desert's pressure, and at North Island it is mostly not an offshore wind, so for those two classes, and only those (every other class is named by KNZY's own wind), a second sentence reads two signs at KNZY at the classified hour: the wind off the land (from NNW round to SE, over 2 kt, not variable) and dry air (humidity under 30%). Both: “It has reached North Island”; one: “It has partly reached North Island”, naming which; neither: “It hasn't reached North Island”. With no humidity reading it states the wind alone and never calls the air dry. How often each held at KNZY, 2021–2026 (a measurement of KNZY's air station, not of the breaks, and not a check of the class):

```
                 hours   both   one (wind alone / dry alone)   neither
Santa Ana        4,614    7%    44%  (34% / 10%)                  49%
Offshore flow    4,067    1%    38%  (34% /  4%)                  61%
```

**Where the two offshore lines sit.** Each is where NWS San Diego's forecast discussions use the tier's word on more than half the days at that strength: Santa Ana for the upper tier, offshore flow or Santa Ana for the lower. Fitted on 2021–2023 and checked once on 2024–2026, the two figures below in that order. These are agreement with a forecaster's words, not a check against the wind: NWS's words are a third kind of source, neither a measurement nor this project's.

```
days in the Santa Ana tier         NWS says Santa Ana 78% / 58%   something offshore 94% / 89%
days in the offshore-flow tier     NWS names something offshore 61% / 45%
days in neither                    NWS names Santa Ana 4% / 2%
the rules' pre-frontal days        NWS names a front or a southerly 90% / 84%
the rules' tropical days           NWS names tropical 57% / 51%
```

Whether a discussion names a pattern *now*, rather than for the days ahead, is read sentence by sentence by the time words nearest the pattern's name. On 40 days hand-read after that rule was frozen it was right on 94% of the days it said NWS named one, and found 95% of the days NWS did.

**NWS San Diego's sentence**, last in the fold, on a line of its own: its latest Area Forecast Discussion, by name, with its issue time, and whether the pattern it names now agrees with the class, in this page's words, never NWS's own (“NWS San Diego's latest Area Forecast Discussion (10:24 AM) also calls it a Santa Ana.”). It says one of these things, or nothing:

- **They agree**
  NWS names a pattern on the class's side: Santa Ana or offshore flow for either offshore tier, a front or a southerly for the pre-frontal southerly, a front for behind a front, tropical for tropical. The other offshore word on the same side is not a parting: for offshore flow NWS “goes further and calls it a Santa Ana”; for a Santa Ana it “calls it offshore flow, short of a Santa Ana”.
- **They part**
  Either the Santa Ana tier holds and a discussion issued after it began names nothing offshore (“issued after it began, names nothing offshore”; about 3 to 5 days a year), a pre-frontal or tropical hour NWS does not name, or NWS names Santa Ana or offshore flow now while neither gauge has reached its offshore line (“but the desert's air pressure doesn't show one”). The offshore-flow tier alone says nothing when NWS is silent: NWS names something offshore on only about half of those days, so its silence there is not news. Nor does behind a front, for the same reason. A front or a southerly NWS names on an hour KNZY shows none is not a parting either, nor is tropical: NWS names them on far more days than the rules call them.
- **Not comparable yet**
  The latest discussion came out before the pattern began (“NWS San Diego hasn't issued an Area Forecast Discussion since it began”) or before the desert's pressure eased (“but came out before the desert's air pressure eased”), or no pressure difference is in to check NWS's word against (“with no desert pressure in, that can't be checked”).

**A wind warning** in force for San Diego's coast or valleys stays outside the fold, under a rule at the box's foot, with its end (“NWS Wind Advisory, valleys, to noon Mon”), so a shut box still shows it.

Each part greys by its own source: the class with KNZY's report, the gauges with their hour, and NWS's sentence twelve hours after the discussion was issued (the longest gap measured between two discussions is 11.5 hours). The eddy and the post-frontal wind are in the project's report, not the box: the eddy has no label that is not a cloud forecast, and an hour either would name reads as the next rule that holds.

## [tide] The Tide card

### [tide-coast] From the bay to the open coast

The gauge, NOAA 9410170, is at Broadway Pier inside San Diego Bay. The breaks are on the open coast, where the tide swings a little less and turns a few minutes earlier. Measured against La Jolla's open-coast gauge, and confirmed by NOAA's own offsets for Imperial Beach and Point Loma:

```
open coast = 0.944 × bay, 3 minutes earlier          the card's heights, on MLLW
open coast (MSL) = −0.024 + 0.944 × (bay − MSL)      what breaking uses

worked hour: the gauge read 2.005 m above MLLW; MSL is 0.897 m above MLLW there
card       0.944 × 2.005 = 1.893 m                   → 6.2 ft (1.89 m)
breaking  −0.024 + 0.944 × (2.005 − 0.897) = +1.022 m above mean sea level
```

On both tabs the card's numbers are the open coast's, carried from NOAA 9410170, and the provenance names that gauge. On “LIVE” the countdown keeps the gauge's own time.

### [tide-rate] How fast it is moving

On “LIVE”, beside the measured height, is how fast the water level moved over the gauge's last 30 minutes: an arrowhead up or down and the speed, or a dash and *slack*. It is measured, not predicted: the slope of a straight line through the gauge's last six readings, six minutes apart, carried to the open coast as the height is.

```
rate  = 0.944 × slope through the last 6 readings (30 minutes)
slack = |rate| under 0.10 m/h (0.33 ft/h), or a predicted high or low inside those 30 minutes
```

It is the last 30 minutes, not this instant. A line through readings up to half an hour old describes their middle, so read as the rate at this moment it runs about a quarter of an hour behind every turn. With a reading missing in those 30 minutes there is no rate, never one fitted through fewer.

> **Model choice · where slack starts**
> Over 30 minutes the gauge's change and the harmonic prediction's differ by about 2 cm typically. Below 5 cm in the half hour (0.10 m/h) the gauge cannot reliably say which way the water is going, so the card says slack: about 29% of readings, against 30% for the prediction. And a straight line fitted across a high or a low measures no direction at all, so for 30 minutes after a predicted turn it is slack too. That is where nearly every reading that ran against the turn named below it lay: 31 of 35 in the first 47 days, all within 24 minutes of a predicted turn. The 4 left were the bay's own short oscillations, hours from any turn, and are shown as measured.

### [tide-waterline] The waterline

The water behind the card on “LIVE” is seen from the side, and its surface stands at the height the card says. It rises and falls with each new reading, on one scale that never changes: −3 ft (−0.9 m) just above the *Today* box, 9.5 ft (2.9 m) near the top of the card. Opening the line under the height moves the box and not the water. So a king tide stands higher than a neap's, and there is room for every level the gauge has measured, about −2.9 to 8.2 ft (−0.9 to 2.5 m) once carried to the open coast. The level is measured, so a storm's surge is already in it; the surf's run up the sand is not. The two waves on it drift faster the faster the tide is moving, and all but stop when the card says slack. Their shape is a drawing: nothing measured them. Three hours after the gauge's last reading the water goes.

### [tide-turn] The next high or low

The highs and lows are NOAA's own prediction of high and low water, computed from the tidal constituents, and drawn on the [day's curve](#tide-day): the next turn is the first one drawn dark. On “LIVE” that curve and the [tide's phase](#tide-phase) under it are the tab's two predicted things, each in a box that says *Predicted*. The tab's direction is the measured rate beside the height, so no predicted word sits against it, and no line repeats a turn the curve already shows.

> **Model choice · never difference two readings**
> Comparing the two newest gauge readings would get the direction backwards on a large share of readings near slack water, where the real change is smaller than the gauge's own wobble. The measured rate is a line through six readings, said as the last 30 minutes, and slack wherever the gauge cannot tell. Picking the highest hour of an hourly prediction would put the time of high water up to half an hour out, so the turns are NOAA's own, and there is no fallback from one to the other.

### [tide-day] The day's tide

On “LIVE”, under the reading, a box titled *Today* holds today's tide as a curve, from midnight to midnight at Coronado, never past it. The hours gone by are as the gauge measured them, averaged over the hour around each point; the hours to come are the harmonic prediction at the open coast with the gauge's [departure](#tide-departure) added. The box's title row says *Predicted*, and *Harmonic* with the departure as it is now, as in “Harmonic +1.6 ft”, or *Harmonic* alone when there is none. Under the title a line counts down to the next high or low by your own clock, as in “Low turn in ~47 min”, and says *now* from five minutes before it to five after; the “~” is because the water turns a few minutes either side of NOAA's time, typically about 3 and on the flattest turns up to about 40. The curve runs to the box's sides, its labels kept just inside them. Each high and low has its height by its dot and its time under the curve, and a line from under the dot runs along the curve's foot to the middle of its time, so two turns close together keep their times apart and each time still points at its own turn. The hours already gone, and their turns, are grey; an open dot marks where the tide is now, a ring rippling out of it every few seconds; the day is the lighter band, and nights take the box's colour. The next high or low is the first one drawn dark; late in the evening, once the day's last has passed, the next is tomorrow's and is not on the curve, though the line above it still names it.

On Forecast the Tide card draws the same curve around the hour you pick, in a box titled *24 hr*: 24 hours of the run's own tide, 6 before that hour and 18 after it, so the hour sits a quarter of the way in, where the charts keep the present. The open dot marks the picked hour, without the ring; the curve is grey before it and dark after. Hours the run does not reach are left empty, never filled in. Under an hour from an earlier run there is no curve, because that card's tide is the earlier build's and the curve would be this run's.

### [tide-departure] The measured departure

The harmonic prediction is tied to sea level as it was in 1983–2001. It knows nothing of the rise since, of an El Niño, or of the weather. So the gauge's measured level less its prediction, the departure, is carried to the open coast (0.944 of the bay's) and added to the tide still to come. Both Tide cards say it in a line under the height, as in “1.9 ft over the tide tables”, and beside *Harmonic*. The measured level itself never gets it, because the departure *is* measured minus predicted.

The two tabs can show different departures, because each works it out for its own job:

- **“LIVE”** takes the gauge's last hour, averaged, because a single reading carries the harbour's own slop. The rest of today's curve starts there and eases toward the last 24 hours' average, the gap between the two halving about every 8 hours.
- **Forecast** allows for the weather to come. The sea stands about 1 cm higher for each hPa (0.03 inHg) the air presses less. So the last 24 hours' average is taken with the pressure's part removed, and the pressure NOAA's GFS model forecasts for each hour puts it back. If that forecast cannot be had, every hour carries the last 3 days' average as it stands.

```
LIVE      departure(h) = day + (now − day) · e^(−h/12)
Forecast  departure(h) = calm day − 1 cm · (P(h) − P usual)

worked hour: 10:06 AM, January 1, 2027, the gauge's last hour +0.60 m and its last day
+0.45 m, so +0.52 m by 6:24 PM. Forecast that morning: a calm day's +0.36 m, and
995.5 hPa forecast for 4 PM against a usual 1017.2, so +0.57 m
```

Breaking needs it. Without a departure the forecast computes no breaking height at all, rather than breaking the waves in water about 0.2 m too shallow.

### [tide-causes] What the departure is made of

Tap the line under the height and it opens into four causes, rounded so that they add up to it. At 10 AM on January 1, 2027:

| Row | Feet | How it is worked out |
|---|---|---|
| Sea-level rise since 1992 | +0.3 | 2.3 mm a year, this gauge's own rate, from the middle of the years the tables stand on |
| El Niño | +0.8 | The rest of the last 30 days' middle departure |
| Low pressure | +0.4 | 1 cm for each hPa KNZY's pressure is under its own 30-day middle; on Forecast, GFS's pressure for the hour. Over it, the row reads *High pressure* and takes away |
| Wind and prediction error | +0.5 | What is left |

The second row says *El Niño* only while NOAA has an El Niño Advisory in force and the row is 0.3 ft (0.09 m) or more, which has happened in three winters since 2000. Otherwise it reads *Ocean running high* or *Ocean running low*. A Kelvin wave has no row of its own: it is how an El Niño's warm water arrives, one height and not two.

The last row is a remainder, not a measurement of wind. Most of it is real water, because the open-coast gauge at La Jolla shows it too, and much of that is probably water that wind has pushed up against the coast, often far to the south. The wind measured here and offshore explains at most about a fifth of it. The rest of the row is what the prediction gets wrong. On Forecast only the pressure changes from hour to hour; the other three are carried from the gauge.

When there is too little of the last month's readings to work the causes out, the line stands alone and does not open.

### [tide-phase] The tide's phase

On both tabs the Tide card has a box titled *Phase* under its curve's box ([Today](#tide-day) on “LIVE”, *24 hr* on Forecast), set as the Wind card's [Pattern box](#wind-pattern) is. Its title row says *Astronomical*: the tide's cycles as the Sun and Moon drive them, read off NOAA's constants and the computed Moon below. On “LIVE” it also says *Predicted*; on Forecast everything is a model, so it does not. Its line is the phase: spring tides, neap tides, building toward springs or easing toward neaps, by a small mark of the swings it means: big, small, growing or shrinking. The box is shut to that line until you open it with its caret or a tap anywhere on the line, and stays as you left it, on both tabs, until you close the tab.

Open, it says where the Moon is and what that does to the day's two tides (“The Moon, as the tide feels it 14 h late, is heading north, so the day's two tides are growing unequal: highs of 7.0 ft and 4.5 ft today.”). On Forecast two more paragraphs follow: the next spring or neap (“Spring tide around Dec 24, coinciding with perigee and maximum declination, so the biggest swings, …”) and the one after (“In late December, neaps at last quarter moon (Dec 30) …”). On “LIVE” the day is your day at Coronado; on Forecast it is the picked hour's day, and a past hour has none. A day with nothing to add has no caret. No provenance follows the paragraphs: what they stand on is set out here.

Three cycles shape the tide here. Spring and neap, every 14.8 days, is the moon's and the sun's twice-daily tides falling into and out of step. The Moon's declination, every 13.7 days, makes one tide of the day much bigger than the other when the Moon is far north or south, and evens them out over the equator. Perigee and apogee, every 27.6 days, make a spring bigger or a neap smaller. San Diego's tide is mixed, mainly twice a day: the ratio of its once-daily to its twice-daily constituents is 0.72.

Spring and neap, the 14-hour lag and whether the extremes after next are larger or smaller than the day's are all read off NOAA's harmonic constants for San Diego (9410170), from NOAA's 2017–2021 analysis, fetched from NOAA and never typed, so they carry the station's own timing: springs fall about 3 hours before new or full moon. The Moon's declination is read 14 hours early, because the tide here feels it that late. The Moon's phase, distance and declination are computed, not fetched, from Meeus's lunar theory, and agree with an independent ephemeris within minutes. The highs and lows quoted as evidence, and the day's pair in the first paragraph, are the card's own turns: CO-OPS's high and low water for the gauge, carried to the open coast with the measured departure as the card's are.

```
form factor  (K1 + O1) / (M2 + S2) = (0.337 + 0.214) / (0.542 + 0.225) = 0.72
spring lag   (S2 − M2 Greenwich phase) / (S2 − M2 speed) = −2.9 h
declination  (K1 − O1 Greenwich phase) / (K1 − O1 speed) = +14.4 h
```

> **Model choice · every threshold measured**
> Each threshold was measured over 19 years of the station's own tide (2017–2035, a whole 18.6-year cycle of the Moon's orbit), rebuilt from the same constants. A part of the summary is shown only where it was right at least 85% of the times it would have been said. The Moon counts as near the equator within 4°, and as far north or south past 27°, which happens only in years like these, near a major lunar standstill. The phase line itself always says something, so it uses the window that agrees best with which days have the fortnight's biggest and smallest swings: 72 hours either side of a spring or neap.

> **Model choice · the two tides, not the two highs**
> Here the Moon's declination shows more in the day's two lows than in its two highs, so the summary speaks of the day's two tides and quotes whichever pair differs more.

None of this is a statement about waves. On these beach profiles the whole tide range moves where the waves break by tens of metres and their height by under 2%.

## [sun] The sun

### [sun-point-loma] The Point Loma sunset

Every published sunset is the moment the top of the sun meets a level sea horizon. From Coronado's sand the Point Loma peninsula stands between the breaks and that horizon for most of the year: its ridge is 4.5–8 km away and 90–130 m high, about 1° above the horizon. The sun goes behind it some 5–8 minutes before the published time. The [Briefing](#briefing)'s sun sentence gives the published, sea-horizon time at the center break. On a sunset it goes on to name each break that sees the sun go *behind Point Loma* and how many minutes before that time, by the two clocks. A break whose sun sets *in the sea* ([below](#sun-season)) sets on its own sea horizon, seconds from the center break's, and is not named.

Each break has its own skyline, traced from the break over the same USGS CoNED survey the seabed comes from: it is a topographic and bathymetric survey, so Point Loma's land is in it beside the seabed. Along each bearing, the highest angle any land stands above the eye, an eye 3 m above sea level, is the skyline there. The Earth's curvature lowers a distant hill and refraction lifts it back a little. The sunset is the last moment any of the sun's disc stands above whatever is in front of it, land or sea, with each part of the disc refracted at its own height.

```
skyline angle = atan((land − eye) / distance) − distance × (1 − 0.13) / 2R
sunset        = last moment any of the disc is above max(skyline, sea horizon)

Oct 16, 2026, center break: sea horizon 6:14 PM, behind Point Loma 6:07 PM
```

The sun is computed, not fetched, from Meeus's solar theory. It agrees with an independent ephemeris to within 0.03°, about seven seconds of sunset. Refraction is Bennett's standard formula. Sunrise is the sea-level time only, the same at every break: the city and mountains east of the breaks are not in the survey. The sentence's tap says it is computed, and where; its time is the next sunrise or sunset, tomorrow's sunrise after dark.

### [sun-season] In the sea, left of the point

Through the winter the sun sets far enough south to go down in the sea, left of Point Loma's tip as you look out from the beach. How much of the winter that lasts depends on the break, because the bearing to the tip sweeps 18° along 2.8 km of sand, as the swell window's west edge does. Tapped, the Briefing's sunset sentence says where each break's sun goes down and until when, the date moving on when the season changes:

| Break | The tip, from the break | Sun sets in the sea |
|---|---|---|
| North | 242.0° | Never. Closest around Dec 19–23, still 1 min early |
| Center | 250.3° | About Nov 9 to Feb 1 |
| South | 260.1° | About Oct 15 to Feb 25 |

Computed for each winter from 2025–26 to 2029–30, the dates move by a day at most. The tip's bearing as the survey sees it agrees with the charted tangent that carries the swell window's west edge to within 0.1°: two independent sources for one edge. On the days either side of a season the sun goes down partly in the sea, its last sliver hidden by the tip's low slope. Those days count as behind Point Loma, by a minute or less.

### [sun-limits] What it cannot see

The survey is bare earth. The trees along the ridge, the lighthouse and the buildings on Point Loma are not in it, so the real skyline can only be higher and the sun can only go behind it earlier. Refraction near the horizon swings with the marine layer, a minute either way on a real evening. Two metres more or less of eye height move the sunset about six seconds.

## [time] Moving through time

### [time-picker] The hour picker

On the Forecast tab, the arrows step through the hours three at a time. Tap the day to pick another day, or the time to pick another hour that day; a new day keeps the time shown, or the nearest it offers. It opens on the first hour not yet passed, never one that has.

### [time-week] The week strip

Above the Swell card on the Forecast tab, the **Week** card gives every day the run covers a cell for each break: the range of its breaking heights over that day's daylight hours, sunrise to sunset at the center break. The range is in whole feet from the heights as the cards show them, at least a foot apart, as the [Briefing's](#briefing) headline range is: the lowest rounded down, and the highest to the nearest foot, with a “+” when that rounds it down. Days already gone are faded, and a break with no daylight figure that day shows a dash. The tab reaches 48 hours back, which usually starts part-way through a day; that day keeps the range the page showed for it, from the forecasts that were on screen for its earlier hours, though those hours are no longer offered. If none of its daylight hours is left to offer, picking it shows its first offered hour.

Each cell is coloured by that break's highest daylight height that day, as the cards show it, on a fixed scale, so the same height is the same colour every week: mint at 1.0 ft (0.30 m) and under, then green, yellow, amber, salmon and magenta, to blue at 8.0 ft (2.44 m) and over, blended between. The colour shows size only, the same physically derived breaking height the cards give, not how good the surf will be: wind, period and tide are not in it.

The outlined day is the one the cards below are showing. Picking a day shows the biggest daylight hour at whichever break is biggest that day; tapping a cell shows the biggest daylight hour at that cell's break. Either is an hour the picker above offers, so the arrows carry on from it, and the strip follows the picker the other way.

On a phone the days slide sideways under a fixed outline and settle one at a time. Whichever day settles in the outline is picked; tapping a day beside it slides it in first. Wider than a phone, every day sits in a row and the outline moves.

Whenever the cards are on any hour but the one the tab opens on, the first hour not yet passed, a small clock turning back sits beside the card's title, over that hour's day. Tapping it goes back to that hour, puts its day under the outline, and the clock goes away. On a phone it rides along with its day as the days slide, and waits at the strip's edge when the day is out of view.

### [time-past] Past hours: what the page showed then

The Forecast tab reaches 48 hours back. For each hour that has gone by, the forecast figure is what this page showed for that hour: the newest run that had been published before it, which is not always the run on screen now. A past hour is drawn as it was published, with its trains, map and calculation, from that build's own record. When an older build kept only the headline, the card says “The calculation for this hour was not kept” rather than borrowing another build's detail.

### [time-observed] The blue “Observed at” line

The blue line under it is what NDBC 46232 measured at that hour, carried in by the same chain the “LIVE” tab uses: the same windows, seabed and surf zone, with the airfield's wind and the gauge's water level from that hour. It is labelled “Observed at 8:00 AM” with its hour, and the tide's reads “Measured at”. The airfield's wind sits under the Local forecast, the forecast for the same sand, not under GFS-Wave's wind at the buoy. An hour with no buoy spectrum is shown as a gap. It is never filled from the hour beside it, and the newest hour reads “not in yet” until a later spectrum has passed it.

Because both figures go through the same physics, the difference between them is the model's error at the buoy, carried in. It does not check the beach. Nothing has been fitted from it, and no difference or percentage is put on screen, because that would be a claim about the forecast without a verification series behind it.

## [charts] Charts

Each tab's charts are in one card, the last on the tab, folded under its “Charts” line, closed until opened. The charts carry no description of their own; this section is where each is explained.

### [charts-using] Using the charts

- **Pick a view** from the menu above each plot. Every view on the tab is in it, grouped Swell, Wind and Tide.
- **Pick a break** in the row under the menu, for a view drawn at a break: North, Center, South, and for a swell view the buoys. A place the view cannot be drawn at is greyed: the Window has no buoy, the Ensemble is the buoy's alone, and North vs. South and the wind's and tide's views are not drawn at a place. A chart follows the Swell card's tab: every tap on a Swell tab moves every chart to that break, and a break picked on the Charts card holds until the next tap. A view that cannot be drawn there keeps the last break.
- **Add a chart** with “+ Add a chart” under the last chart, and take one off with the × beside its menu. The card opens with one chart, the swell's; a new one is the first subject not on the card, else the first view not shown.
- **Zoom and pan** with 1D / 7D / 1M / All under each chart (on Forecast: 1D / 3D / 7D / 1M / All), or pinch, drag, or ctrl + scroll. Each chart keeps its own window. All is everything held, back to the first record. Once you have moved to earlier dates, the buttons keep your place, and “Latest” (on Forecast, “Now”) brings you back.
- **The strip under a chart** is everything it holds, with the dates on the chart in a box. Slide the box to move through time, pull a knob under it to show more or fewer days, or tap anywhere on the strip to go there.
- **Zoomed far out**, a chart draws each day, week or month as one step: a band from its lowest hour to its highest and a line at its middle one (the median). Wind keeps its strongest gust. The readout says how many hours are missing, and a period with nothing held is a gap.
- **Standouts**, under a chart, lists the five biggest moments in the dates on screen, each a peak of its own, so one storm is one row. Tap one to go to it, and Back to return. On Forecast the biggest forecasts and the biggest readings are two separate lists. Neither is a list of misses.
- **Read a value** by swiping sideways across the plot. The readout above the plot follows your finger and keeps the last hour when you let go. A vertical swipe still scrolls the page.
- **The tabs keep their own** picked hour and charts, and every chart on a tab shares its picked hour. Wider than a phone, each chart has a button to open it full screen.
- **A gap is a gap**: an hour with no reading is a break in the line at every zoom, never filled from the hour beside it.

### [charts-live-swell] “LIVE”: the Swell charts

NDBC 46232's own spectrum at every hour, carried in by the same chain as the reading above them. They open on the last day; zoom and pan them to go back to the start of the buoy's archive (4 August 2026). Every hour is rebuilt with today's windows, seabed and surf zone, so an earlier hour shows what the current chain makes of it, not what this page said at the time: the last week on every collection, the rest once a day. When the older hours no longer match today's chain they are not shown until they have been rebuilt, so two versions of the chain are never drawn on one line.

An hour with no buoy spectrum is a gap: a pale band with no line through it, at every zoom, never filled from the hour beside it. A break has no breaking height for an hour whose water level was not measured, which is every hour before 17 September 2026. Each chart draws its own place's line, in ink; only Height draws anything beside it.

- **Height**
  The break's breaking height, with the other two breaks' in lighter lines under it, the more southern of the two dashed, so the three can be compared at a glance on one axis. At the buoys, NDBC 46232's own height, and under it in a lighter line NDBC 46047's, Tanner Bank, and in a lighter dashed one NDBC 46086's, San Clemente Basin, each at its own readings: they measure at :20 and :50 past the hour, so each is drawn where it was taken and read out with its own time, never moved onto NDBC 46232's hour. A missing reading is a gap in its line. NDBC 46047 is the open ocean before the Channel Islands, NDBC 46086 sits in the south break's window, and neither is carried to a break.
- **Window**
  A break's height through its windows as a share of the buoy's, before the seabed: the [Windows row](#calc-windows). Under it, a dot for each hour marks where the buoy's peak came from, over the break's open windows shaded. The share is the whole spectrum through the windows, so it moves with how widely the swell is spread as well as with where its peak sits. A dot is never “inside” or “outside”: a single bearing tested against a window is the yes-or-no the model refuses.
- **Origins**
  Where the swell arriving at the chart's place came from, over time, at every break and at the buoy. A black dot every six hours is a hurricane, or one since weakened to a tropical storm, that the card would have named then (see [Origin](#swell-origin)), at the distance of NHC's position that sent the train; its name sits by its first dot in view. A grey bar is an arrival read off the swell itself with no storm named for it, at its dispersion distance, over the hours it was arriving. The readout names each as the line under a train does: a storm by name, a sea, or an unplaced storm with no bearing. Distance runs on a log scale, 500 to 10,000 miles. Each mark is drawn at a place only where it was one of that place's own trains, as on the card; and an arrival is drawn as the storm, not as a bar, where the storm's train there is the arrival's own and Origin read it from within 45° of the storm. Under it, the bearing each came from, as seen from the buoy, never tested against the windows. A moment with no NDBC 46232 spectrum, such as the outage of 1 to 17 September, places a named storm at no break, so Marie's swell, which arrived then, is not on this chart. Rebuilt with today's chain like the rest: the whole archive once a day, the newest hours with every collection.
- **North vs. South**
  North's less South's. Where it crosses zero, which of the two is bigger has flipped.

[drawing: whole] Caption: The windows the Window chart's direction strip shades, here as they sit on the map.

### [charts-live-wt] “LIVE”: the Wind and Tide charts

On the same hours and the same window as the Swell charts. Both are read straight from the collected records rather than rebuilt, so nothing done to the chain can change an earlier hour. They reach back to where the records begin: 31 December 2020 for the wind, 17 September 2026 for the tide.

- **Wind**
  The airfield's report taken in the hour up to each hour: its speed, a dot for any gust, and under it the direction it blows from, which a calm or a variable wind does not have. A report is never carried into the next hour. An hour with no report is a gap. The newest report is on the chart as soon as it is on the card, under the coming hour it stands for.
- **Shore direction**
  How often the airfield's wind has been offshore, cross-shore, onshore or light at the chart's break, one bar for each hour of San Diego's day. Each bar is that hour on every day counted, one reading a day, by the [same rule](#wind-sense) as the card. Two menus say which days: the last 7 or 31, everything held, or a month or season, in one year or in every year together. Each choice says how many days it holds. The readout says “over N days”, because a bar is many days' readings, not one hour's.
- **Tide**
  The gauge's sample at each hour exactly, carried to the open coast as the card's is, to the newest sample: it ends at the present like the charts beside it. The card's predicted day, in its box, is this tab's one modelled thing.
- **Departure**
  The gauge's measured level less its prediction at each hour, on the open coast, with its 3-day mean.

Night, from sunset to sunrise at the center break, is shaded behind the tide on both tabs, so a low tide in the dark reads apart from one at dawn. Sunrise and sunset are worked out from the sun's position with NOAA's solar equations, not measured.

### [charts-fc-swell] Forecast: the Swell charts

Drawn from the model, every 3 hours, from the first forecast this page kept (26 September 2026) to the end of the run. They open on three days with the present a quarter of the way in. A past hour is what the page said then, never worked out again with today's chain. A break's line is its breaking height only; an hour whose figure was at 5 m of water, or that no run covered, is a gap.

**How far ahead**, under Forecast + Observed, North vs. South and Ensemble, picks which forecast is drawn for each hour. Latest is the last one out before the hour. 1, 3 or 5 days is the newest one that was out at least that long before it, so the line stops that far past the present: nothing further off has been forecast that far ahead yet. The observations beside it stay the same.

- **Forecast + Observed**
  The newest GFS-Wave run's line over what each of the last eight runs said for the same hours, as the page showed them, and beside the hours that have passed, NDBC 46232 carried in by the same chain, in blue. Where the run lines bunch, the runs agree; where they fan out, the model has been changing its mind. Runs agreeing is not the same as being right, and the spread between them is not a range the swell will fall in.
- **Swell trains**
  Each train the chain carries in, a dot at its period, larger for a bigger train, with the heading it comes from under it. A new swell arrives long-period first, so it shows as dots stepping down in period. Trains are split hour by hour, so a dot is not the same train as the one beside it. A past hour's are the ones the page showed then, where that hour was kept in full.
- **North vs. South**
  North's forecast breaking height less South's.
- **Ensemble**
  At the buoy only. GEFS-Wave is the same wave model run 31 times from slightly different weather. The dashed line is the mean of its members at the buoy and the shading one standard deviation either side, beside the newest GFS-Wave run and the blue line. It goes back to January 2023, from NOAA's own archive of its runs; the shading starts on 25 February 2026, when they began to carry the spread. It is total height at the buoy with no direction, so it cannot be carried through a break's windows and says nothing about the beach. The chart states how often NDBC 46232 has fallen inside the shading, per lead time, over which dates and how many hours. So far that is far less often than a range that size would imply, because the members agree with each other more closely than any of them agrees with the sea, and their mean runs above the buoy. Nothing has been removed from it or added to it to make it look better.

Only the Ensemble view carries a band, and only beside how often the buoy it is drawn for has fallen inside it. No chart shows a difference between the forecast and the blue line.

### [charts-fc-wt] Forecast: the Wind and Tide charts

Hourly for the hours ahead, and back to 30 September 2026 for the wind and 26 September for the tide. The past forecasts were kept every third hour, so an earlier hour's readout names the hour it reads.

- **Wind**
  The National Weather Service's forecast wind at Coronado (the card's Local wind), with a dot for any gust and its direction under it. Beside the hours that have passed, the airfield's measured wind in blue. In grey, GFS-Wave's own wind at the buoy, the one the model makes its wind sea from: hourly to five days and every third hour after, joined across the hours it does not give, never across a measured gap.
- **Shore direction**
  The local forecast's wind at the chart's break, one row a day and one square an hour, so which mornings are offshore reads straight off it. An hour the forecast does not cover is an empty square.
- **Tide**
  The harmonic tide at the open coast with the measured departure added, as the card's is, and the gauge's measured level in blue beside the hours that have passed.
- **Daily range**
  Each day's biggest swing between one predicted high or low and the next, starting that day: long bars are spring tides, short ones neaps. Measured between consecutive turns, never as the day's highest high less its lowest low, which would drop a low that crossed midnight and draw a neap that is not there.

The Shore direction “how often” bars and the Departure view are the “LIVE” tab's only. Counting how often over a week of forecast would throw away which day, and a measured departure has no future hours.

## [sources] Data sources and freshness

### [sources-list] Every source, and what it feeds

| Source | What | Feeds |
|---|---|---|
| NDBC 46232, Point Loma South | Hourly directional spectrum, 64 bands; position from NDBC's metadata | “LIVE” swell and its Origin, every chart's buoy line, the blue line |
| NDBC 46047 and NDBC 46086, Tanner Bank and San Clemente Basin | Hourly directional spectra | Origin's direction (NDBC 46047), the hurricane match (both) |
| NDBC 46086, San Clemente Basin | 10-minute wind (standard met) | “LIVE” wind sea |
| KNZY, NAS North Island | Hourly airfield report (METAR) | “LIVE” wind, local chop, Shore direction, the pressure in the tide's departure |
| NOAA tide gauge 9410170, San Diego | 6-minute measured level, hourly prediction, predicted highs and lows, harmonic constants | Tide card and its phase, breaking depth, departure |
| GFS-Wave (WAVEWATCH III), NOAA | The model's own directional spectrum and 10 m wind at the buoy, four runs a day | Forecast swell and its wind sea |
| GFS, NOAA | Forecast sea-level pressure at Coronado, every 3 hours, from the same run | Forecast tide and breaking depth |
| NOAA Climate Prediction Center | Whether an El Niño is in force, issued monthly, read daily | The name of a row in the tide's departure |
| GEFS-Wave, NOAA | 31-member ensemble at the buoy, height only | Ensemble chart |
| National Weather Service grid | Hourly forecast wind at the center break, 7 days | Forecast wind, offshore line |
| USGS CoNED, GMRT | Surveyed seabed, beach profiles and Point Loma's land (2016) | Refraction, friction, shoaling, breaking, the sunset's skyline |
| NOAA electronic navigational charts | Coastline of Point Loma's tip, Middle Coronado and the break chords | The aperture |
| Esri World Imagery | South Coronado's south-east tip, North Coronado and the Baja coast, where the charts are wrong; the three Coronado Islands' outlines, which GMRT leaves out | The aperture, refraction, the map's seabed |
| NOAA solar equations | Sunrise and sunset, computed | Night shading |
| Meeus's solar theory | The sun's position, computed | The Briefing's sunrise, sunset and each break's sea sunsets |
| Meeus's lunar theory | The Moon's phase, distance and declination, computed | The tide's phase |

When GFS-Wave's directional spectrum is not available, the forecast is rebuilt from the model's separate swell trains instead, with an assumed directional spread, and the “standing on” block above says which was used and what spread was assumed.

### [sources-cadence] Cadence and lag

The observations are collected every 10 minutes and the page refetches them every 5. Every request carries a unique address, so no cache along the way can hand back an older copy. The model runs four times a day, and each run's numbers for the buoy appear about five and a half hours after its nominal time, so the newest forecast always starts a few hours in the past. [How a countdown is worked out](#swell-countdown).

### [sources-dark] When a source goes dark

NDBC 46232 went silent for 16 days in September 2026 and nobody knows why. When a source stops, its card's countdown runs out and turns red, its chart lines break, and nothing is filled in. No other buoy can stand in: NDBC 46232 is the only one in the array that sits inside Coronado's windows. If there is no current observation at all, the “LIVE” tab says so and points at the Forecast tab.

## [confidence] Confidence and verification

### [confidence-levels] The four levels

- **Geometry**
  Which bearings can reach each break: coordinates read off NOAA's charts. The firmest level.
- **Model**
  The Forecast tab's wave model, and the physics of the chain, both run on surveyed inputs.
- **Calibration**
  Adjusting the chain to fit what was observed at the beach. None yet: there is nothing to fit to.
- **Observation**
  Waves observed at the breaks. None yet.

The live blocks in [What each tab is standing on](#start-standing) show the current status of each.

### [confidence-physics] Why the physics is never called calibration

Refraction, diffraction, friction, shoaling and breaking are modelled from surveyed inputs and fitted to nothing. Calling them calibration would claim a level the project has not reached. That word is kept for fitting to beach observations, which is the one thing that can turn “physically derived” into something checked.

### [confidence-log] The beach observation log

The planned check is people at the beach. An observer writes down what they see at two or three of the breaks, about half an hour apart, on one tide, with the observer, time and method recorded. One person comparing breaks within half an hour cancels nearly everything that makes judging absolute height unreliable, and what is left, which break is bigger, is exactly what this forecast claims.

- The log is kept as its own record and is never blended into the forecast it judges.
- It never shows a forecast. An observer who has seen one is no longer an independent witness, so the observer's form and this page are kept apart, and this page does not link to it.
- It checks orderings and differences between breaks, not heights, until the step from significant height to face height has been fitted.

Until that record exists, no figure on the forecast page states how well it does, and none will without naming the observations it was compared against.

## [faq] Troubleshooting and questions

### [faq-messages] What a message means

- **“No current observation.”**
  The “LIVE” tab has nothing usable, and says why. Switch to Forecast for the modelled view.
- **“Update due.”**
  The next reading is expected and nothing is wrong yet: the source is at the slow end of its usual lag.
- **“Overdue m:ss” in red**
  Past the latest the source normally takes. The reading on screen is still the newest there is.
- **Grey numbers on a card**
  The reading they were made from is more than three hours old. They return to their usual colours when a newer one lands.
- **“not in yet”**
  The buoy's spectrum for that hour has not been collected yet. It usually lands 15–35 minutes after the hour.
- **“The calculation for this hour was not kept.”**
  A past forecast hour from a build that stored only its headline.
- **“Every hour in this forecast has passed.”**
  The newest model run has not arrived, so nothing on the Forecast tab is upcoming.
- **“Earlier hours are being rebuilt…”**
  The chain changed, and the archive is being rebuilt with it so that two versions are never drawn on one line.
- **“…or deeper” and a ≤ in the table**
  The waves were already breaking at the 5 m start point, so the break is further out and the height is an upper bound.

### [faq-questions] Common questions

- **Why is there no error bar?**
  An error bar has to be measured against observations of the thing forecast, and none exist at these breaks. A band fitted to something else would look reassuring and mean nothing.
- **Why is the buoy always bigger?**
  It is 29 km offshore with nothing in the way. Every break sits behind Point Loma, the islands and Baja.
- **Why does it disagree with other forecasts?**
  Most regional forecasts read one point offshore, or treat this stretch of coast as one beach. This one applies each break's own windows and seabed. Whether that does better is what the observation log is for.
- **Why is there a gap in a chart?**
  Nothing was measured or modelled for that hour, and a gap is never filled from the hour beside it.
- **Why does the number change for a past hour on “LIVE”?**
  The “LIVE” charts rebuild every hour with today's chain, so an improvement to the physics changes the past hours too. The Forecast tab is the opposite: a past hour shows what the page said at the time.

## [glossary] Glossary

- **Significant height (Hs)**
  Four times the square root of the total wave energy, close to the average of the highest third of waves, trough to crest. What buoys and models report, and what every number here is.
- **Face height**
  The height a surfer calls, measured on the wave's face. A different quantity from Hs, and the conversion has not been fitted.
- **Period**
  Seconds between wave crests. Longer-period swell travels faster, feels the seabed sooner and bends more.
- **Spectrum**
  How a sea's energy is spread over period and direction. The buoy reports it hourly, the model every hour of its run.
- **Swell train**
  One peak of the spectrum: a swell with its own height, period and direction.
- **Wind sea**
  Waves the wind is still driving: the wind along them outruns them. Tagged only then ([how](#wind-sea)), never for a short period alone.
- **Local chop**
  Short waves the local wind makes on the water off the break, which the buoy never saw.
- **Dispersion**
  A distant storm's swell sorting itself by period as it travels, longest first, because longer waves move faster. What Origin reads the distance from.
- **Forerunner**
  The first, longest-period waves of a swell to arrive.
- **Swell window**
  The range of bearings from which swell can reach a break in a straight line.
- **Aperture**
  All of a break's windows together, and the land that forms them.
- **Blocker**
  Land that casts a shadow: Point Loma, the two Coronado Island groups, the Baja coast.
- **Tangent vertex**
  The one charted point on a blocker that a break's line of sight just grazes, which forms a window edge.
- **Chord**
  The short stretch of shoreline that stands for a break.
- **Shore normal**
  The direction straight out to sea from a chord.
- **Refraction**
  Swell bending toward shallow water as it slows.
- **Diffraction**
  Swell spreading round an edge into its shadow.
- **Shoaling**
  Waves growing in height as the water shallows.
- **Bottom friction**
  Energy lost to the seabed in shallow water.
- **Fetch**
  The open water a wind blows over before it reaches the break.
- **Breaker index (γ)**
  The largest wave height a depth of water can hold, as a fraction of that depth.
- **MLLW, MSL**
  Mean lower low water, the tide card's zero, and mean sea level, which the seabed depths are measured from.
- **Harmonic prediction**
  The tide worked out from its astronomical constituents.
- **Departure**
  The gauge's measured level less its prediction.
- **Spring and neap tides**
  The days of the biggest and the smallest twice-daily swings, every 14.8 days.
- **Declination**
  How far north or south of the equator the Moon is.
- **Perigee, apogee**
  The Moon nearest the Earth, and farthest from it.
- **GFS-Wave, GEFS-Wave**
  NOAA's global wave model, and the same model run as a 31-member ensemble.
- **ENC**
  NOAA's electronic navigational charts, the source of every coordinate in the aperture but five, which are read off Esri World Imagery: South Coronado's south-east tip, which the chart rounds off; North Coronado's two ends, which it draws a couple of hundred metres off; and the two points on the Baja coast, which it puts out to sea.
- **CoNED**
  The USGS Coastal National Elevation Database, a seamless survey of land and seabed.
- **NDBC 46232, KNZY, 9410170**
  The buoy, the airfield and the tide gauge. NDBC 46047 and NDBC 46086 are the Buoys tab's other two.

This page is built from the same files as the forecast page: the drawings from the geometry the forecast reads, and the “standing on” blocks from each tab's own file as the page loads. The worked hour is rebuilt from the archive by a test whenever the chain changes. Geometry only says which bearings can reach each break, not how big anything is; nothing on this page has been measured at the breaks.

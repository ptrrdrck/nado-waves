# Briefing wording: the formula, and every permutation

The LIVE tab's Briefing (owner's requests, 2026-10-16, -17 and -22). It sits
above the LIVE cards in a fold of its own on the page's backdrop, not a card.
It is built every collection and UPDATES only when what it says about NWS's
alerts, the swell, the tides or the water quality changes in a way its line
names; the conditions refresh without an update. Its line reads "Briefing
{what changed}" with {time} apart at its right end, against the caret, the
unread dot after it (owner's request and settings, 2026-11-02; below, the
time follows a " · "), the day too when the update is not today's: what
the update changed, in the order of the list at the end, as many as fit on
the line (owner's copy, 2026-11-01; `forecast.briefing.changes`, each kept
with the update so the record can be filtered by it). When they do not all
fit, the line breaks off on an ellipsis closed up to its comma, "Briefing
surf up, SW building,… · 6:17 PM", and the open fold's first line carries the
rest on, level with the changes, "…tide height, today's tides" (owner's
design, 2026-11-02, replacing "+N"). A change too long for what is left of
the line is passed over for later, shorter ones that fit; when none fits
whole, the first starts on the line and breaks at its last space that fits,
never after "now", "at", "new" or "&" unless no other break fits ("new…"
over "…alert"), ending the line on a bare ellipsis,
"Briefing SW now SSW… · 7:16 AM" over "…at 15.4 s building" (owner's
request, 2026-11-02). Below, a case's room is in characters; the page
measures the line. Each THING that changed is said
once (owner's requests and choices, 2026-11-02): a train's shift and its
status, "SSW now SW holding"; an offshore swell's band and trend, "W
offshore now 12–14 s peaking"; an alert ending as another of its hazard
starts, "alert eased", "alert raised" or, between a Watch and an Advisory,
"alert changed", every other alert "new alert" or "alert ended". Then
things that changed alike share their words by "&", "SW & WSW dropped",
never two things in one phrase as though they were one. A change
the line names none of (an offshore swell's due time, a new sample, the
range only widening) is kept in the record, not announced, and is no
update: the line and its time stay on the last one, while the fold shows
the new words. "Briefing updated {time}" is the first update, one built
without its words, or one kept before the line named its changes. The provenance pills' green dot sits
beside it while that update is unopened on this device. Opening the fold
removes the dot.

The section at the end lists every permutation, and
`docs/briefing_sentences.md` every distinct line once, for editing. Neither
is typed: `python -m forecast.briefingwording` lifts the Briefing code out of
`app/forecast.html`, runs it in Node on one made-up briefing per branch, and
writes what the page prints. `tests/test_briefingwording.py` fails if the
page and these files disagree. Edit the wording above the generated section;
the numbers in the cases are made up, and times are Pacific.

## The formula

NWS's alerts when there are any, then three blocks, always in this order (the
alerts the top line, owner's call, 2026-10-24; the tide above the conditions,
owner's call, 2026-10-23). In the open fold since 2027-01-01: the alerts, the
water quality's map, then the sun, the water and the weather, a line each (the
swell is on the Swell card and the tide on the Tide card). Each
is a fixed run of slots: a slot with no value is dropped with its joining
words, and a block with nothing to say drops whole. Never the model: GFS-Wave
and its ensemble are the Forecast tab's.

| Block | Slots, in order |
|---|---|
| **Alerts** | NWS's coast and ocean alerts in force at the build, a line each, oldest first: `{event} until {time} {weekday}` (`2 PM Sun`, `2:30 PM Sun`: always the weekday, so a day turning over is no update), or `{event} in effect` when NWS gives no end, with a warning triangle in ink, the event linking to NWS's page and a grey `NWS` tag; tapped, under it in grey, when NWS issued it, `Issued by NWS {Dec 30, 1:11 PM}.`, or once NWS has moved its end, `Extended by NWS {Dec 30, 1:11 PM}. First issued {Dec 25, 12:18 PM}.` (`Shortened` when the end came earlier): never the alert's name or its end again, and a routine re-send changes nothing (owner's wording, 2026-12-30). With no first issue in the archive, `Updated by NWS {time}.` Coast and ocean only (owner's choice): every alert for the coastal waters (PZZ750), and from the land zone (CAZ043) its coastal flood, high surf, rip current, beach hazards, tsunami and storm surge events — never heat, fire weather or wind on land. An alert ended by the reader's clock drops. Two in force for one event (the land's and the waters') are one line, the one ending last. Below, each line's words are the line without its tag |
| **Swell** | Two sources, never matched to each other, each sentence a line of its own, the compass points in ink like the numbers. The beach: `{lo}–{hi} ft ({m}).` — the three breaks' breaking heights (the cards' numbers), lowest rounded down and highest to the nearest whole foot, a `+` after it when that rounded it down (`{lo}–{hi}+ ft`: 6.1–6.4 ft reads 6+, 6.5–7.0 reads 7), at least one foot apart — set as a headline, the biggest breaking height each hour over 24 h a sparkline beside it. Under it, a line a train: `{point} at {T} s, {status}.` (shown `{point} at {T} s · {status}`, no trend mark), for every swell train at any of the three breaks at ≥ 50% of the height of the biggest one anywhere, biggest first, and one line a train at CDIP 191: trains at two breaks that are the same train at the buoy — the one holding each's peak period, and of a band the buoy divided by direction, the one holding its heading — are one line, the biggest's, so one swell read through two breaks' windows is never two lines (never local chop, and with no train but chop, the biggest break's lead; a wind sea, the wind still driving it by wave age against KNZY's and NDBC 46086's winds both (forecast.windsea, owner's call 2026-11-08), reads `{point} wind sea at {T} s, {status}.`; a short train the wind is not driving is a train like any other), each status read in its own break's band: the compass point it comes from OFFSHORE (its row's heading, the larger direction for a train of two; never its 5 m heading), its period, and its status — its band at CDIP 191 (the periods it holds and the offshore headings holding 90% of what it carries to the break) as energy averaged over 3 h: building (up ≥ 25% on 3 h before), fading (down ≥ 25%), peaking (the day's highest within 3 h), else holding. Then, a line each, in plain words (no ink), opening on its point, with a small grey signal mark in the margin (a dot, the origin, sending two arcs) turned the way the swell travels (its sector's middle plus 180°), for each west (250–280°) or north-west (280–330°) swell Tanner Bank holds — found by a threefold rise in an 8–10, 10–12, 12–14 or 14–17 s band in the last 72 h, its bands the newest rise and each longer band that rose before it within 24 h — while a band of it is still to reach the breaks: `{W / NW} {band} s, {trend} offshore; due at Point Loma South {around / from around} {time}, and at the breaks {lo}–{hi} min later.`, naming the band due next (deep-water speed, then the rays' leg; BRIEFING §43; "from around" for NW at 10 s and longer, whose deep-water time is its earliest: docs/upstream_lag.md §3b; "around" at 8–10 s, which the archive does not put late: §3c), the next once that band's window at the breaks (its due time plus the slowest leg) has passed, and nothing once the last has: the swell is then the headline's to show. It also goes once Tanner Bank no longer holds it (its energy there under a third of its peak). The trend is Tanner Bank's now: building (up ≥ 25% over 3 h), fading (under half its peak), else peaking. A slot with no value drops with its words. If 46232 is dark: `No spectrum from CDIP 191 since {time}.` and nothing else |
| **Tides** | each of the Pacific day's predicted turns, `{AM / PM} {high / low} {height} at {time}`, with the gauge's departure as the card's turns carry it — drawn as the day's curve: the same prediction at the open coast with the departure, every 30 min from Coronado's midnight to the next and strictly that day, each turn's height by its dot (above a high, below a low; feet in ink, metric grey) and its time on the axis under it; the hours gone and their turns grey, the rest ink; an open dot where the tide is now, with no line or word, and a ring rippling out of it (to 3× over 2.6 s as it fades, then 2 s of rest; none under reduced motion) (the curve grey before it and ink after says what it is); nights faintly shaded, as the Tide card's charts are, from under a row with the day's sunrise and sunset, each a horizon-and-half-sun icon (arrow up, arrow down) beside its time, set as the turns' times are and grey once passed (the shading's own edges: the sea horizon at the center break), down to just above the turns' times, so every height sits on the shading. Tapped, it says `Predicted · NOAA 9410170 · departure {±height}`. Below, each turn's words are the line it was before the curve, so the curve was no update |
| **Water temperature** | `The water is {°F} ({°C}) at {where}, {trend}.`, then, unless it is a shark buoy's, a sentence on them. Where: `{break}'s shark buoy` (a Coronado hub's receiver at ~1–2 m, Center's first, its newest reading of the water within 48 h: the lab loads each day the next night, so it is normally yesterday's, which the tapped line says); else `Point Loma South, 18 mi (29 km) offshore` (46232's newest, within 6 h). After a shark buoy's, 46232's too when it has one: `It is {°F} ({°C}) at Point Loma South, 18 mi (29 km) offshore.` Never a blend, the trend the same source's. Trend: the last 24 h's mean against the 24 h a week earlier, `up/down {°F} in the past week` or, under half a degree, `about the same as a week ago`, with `after warming/cooling {°F} the week before` or `after holding steady the week before` only when that week went another way; that day missing, the nearest one 3–14 days back, `since {date}` or `about the same as on {date}`; none, no trend. The shark buoys: `Coronado's shark buoys are out of the water`, `, as of {date}` once that word is over 48 h old; in the water, `{break}'s shark buoy last read {°F} ({°C}) on {date} at {time}` (the newest day's, Center's first), the other `; {break}'s is out of the water`; `No reading from Coronado's shark buoys in 30 days.` With no current reading at all, `There is no current water temperature.` in place of the first sentence. The degrees in ink, how far out the buoy is not. Tapped: when it was read, by what, and when the hubs last reported |
| **Conditions** | The water's temperature, then the weather, a line each under its own mark (owner's design, 2027-01-01, in place of a row each for the air, humidity, pressure and rain). The weather is KNZY's newest report, within 90 min: `The air is {°F} ({°C}) with {n}% humidity, {°F} ({°C}) {warmer / cooler} than yesterday, and the pressure is {rising / falling / steady}. {rain}.` Against the report nearest 24 h back, within 20 min; rounding to 0 °F, `about the same as yesterday`; `and {drier / more humid}` (`but`, after "about the same") when the humidity moved 10 points and the dewpoint 2 °C, the same way; the pressure steady under 0.05 inHg in the day. Rain: falling, `It is raining {hard / lightly}`, `It is drizzling`, `Hail is falling`, then `, {in} over the past day, {in} of it in the past hour`, `, {in} over the past hour` when that is all of it, `, after {in} over the past day` when none was measured in the hour, or `, too little to measure so far`; else in the past day, `{in / A trace} of rain fell in the past day, the last {before {hour} / in the past hour}`; else `No rain since {date}`, or `No rain in the past 30 days`. A part with no reading drops with its words. Its symbol (`briefing.weather_symbol`), the first that holds: thunder, rain, fog, hot and dry (≥ 80 °F, < 30%), hot and humid (≥ 80 °F, ≥ 55%, sun up), cloudy (BKN, OVC, VV), partly cloudy (SCT) and clear (CLR, FEW), the last two by day or night; none where the report gives no sky. Tapped: when it was read, the sky in words, the station, the pressure now and a day ago, when yesterday's was read, and `rain from its own totals`, `, {n} h not reported` when an hour is missing |

**An update** is a change in the alert, swell or tide words, as printed, so
an alert that starts, changes its end or ends is one: a change
below the page's precision is none. Each update is kept in
`data/briefings/`, with the conditions of that moment.

<!-- Generated by python -m forecast.briefingwording. Edit above this line. -->

### Q1: a quiet morning: one range, nothing coming, no rain

```text
[Briefing updated · 7:16 AM]

3–4 ft (0.9–1.2 m). SSW at 13.3 s, holding.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore, down 2 °F (0.9 °C) in the past week after holding steady the week before. Coronado's shark buoys are out of the water, as of Oct 15.
The air is 61 °F (16 °C) with 88% humidity, 2 °F (1.1 °C) cooler than yesterday, and the pressure is steady. No rain since Oct 13.

North is Open, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 20, 4:37 PM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 20, 4:49 PM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is Open, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 20, 4:49 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### B1: west swell rising at Tanner Bank, waves spread over two feet and the biggest just over the top one (a "+"), rain in the last hour

```text
[Briefing updated · 7:16 AM]

2–4+ ft (0.6–1.2+ m). S at 18.2 s, building. W 10–12 s, building offshore; due at Point Loma South around 1:32 PM, and at the breaks 39–53 min later.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore, down 2 °F (0.9 °C) in the past week after holding steady the week before. Coronado's shark buoys are out of the water, as of Oct 15.
The air is 61 °F (16 °C) with 88% humidity, 2 °F (1.1 °C) cooler than yesterday, and the pressure is falling. It is raining lightly, 0.11 in (2.8 mm) over the past day, 0.03 (0.8) of it in the past hour.

North is Open, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 20, 4:37 PM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 20, 4:49 PM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is Open, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 20, 4:49 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### C1: two sectors offshore, each still to reach the breaks; rain earlier in the day only

```text
[Briefing updated · 7:16 AM]

3–4 ft (0.9–1.2 m). SSW at 13.3 s, peaking. NW 14–17 s, fading offshore; due at Point Loma South from around 9:50 AM, and at the breaks 39–53 min later. W 10–12 s, building offshore; due at Point Loma South around 1:32 PM, and at the breaks 39–53 min later.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore, down 2 °F (0.9 °C) in the past week after holding steady the week before. Coronado's shark buoys are out of the water, as of Oct 15.
The air is 61 °F (16 °C) with 88% humidity, 2 °F (1.1 °C) cooler than yesterday, and the pressure is rising. 0.24 in (6.1 mm) of rain fell in the past day, the last before 4 AM.

North is Open, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 20, 4:37 PM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 20, 4:49 PM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is Open, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 20, 4:49 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### C2: north-west swell offshore at 8–10 s: "around", where its longer bands say "from around"

```text
[Briefing updated · 7:16 AM]

3–4 ft (0.9–1.2 m). SSW at 13.3 s, holding. NW 8–10 s, peaking offshore; due at Point Loma South around 9:50 AM, and at the breaks 39–53 min later.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore, down 2 °F (0.9 °C) in the past week after holding steady the week before. Coronado's shark buoys are out of the water, as of Oct 15.
The air is 61 °F (16 °C) with 88% humidity, 2 °F (1.1 °C) cooler than yesterday, and the pressure is steady. No rain since Oct 13.

North is Open, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 20, 4:37 PM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 20, 4:49 PM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is Open, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 20, 4:49 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### M1: a mix: every swell train at the breaks at half the biggest's height or more, a line each, one a train at the buoy

```text
[Briefing updated · 7:16 AM]

3–4 ft (0.9–1.2 m). SSW at 15.4 s, fading. SSW at 14.3 s, holding. W at 10.0 s, building.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore, down 2 °F (0.9 °C) in the past week after holding steady the week before. Coronado's shark buoys are out of the water, as of Oct 15.
The air is 61 °F (16 °C) with 88% humidity, 2 °F (1.1 °C) cooler than yesterday, and the pressure is steady. No rain since Oct 13.

North is Open, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 20, 4:37 PM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 20, 4:49 PM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is Open, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 20, 4:49 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### WS1: a wind sea at half the biggest's height or more: the wind still driving it, said after its point (forecast.windsea, owner's call 2026-11-08); a short train the wind is not driving is a train like any other

```text
[Briefing updated · 7:16 AM]

3–4 ft (0.9–1.2 m). SSW at 14.3 s, holding. NW wind sea at 4.5 s, building. W at 6.7 s, holding.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore, down 2 °F (0.9 °C) in the past week after holding steady the week before. Coronado's shark buoys are out of the water, as of Oct 15.
The air is 61 °F (16 °C) with 88% humidity, 2 °F (1.1 °C) cooler than yesterday, and the pressure is steady. No rain since Oct 13.

North is Open, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 20, 4:37 PM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 20, 4:49 PM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is Open, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 20, 4:49 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### WS2: a wind sea the wind has let go of: 46086's wind drove it lately, not now, traced back as the same swell (forecast.windsea, owner's call 2026-11-30); italic on the page, and "(no longer driven by the offshore wind)" for a screen reader and this record

```text
[Briefing updated · 7:16 AM]

3–4 ft (0.9–1.2 m). SSW at 14.3 s, holding. WSW wind sea (no longer driven by the offshore wind) at 4.3 s, peaking.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore, down 2 °F (0.9 °C) in the past week after holding steady the week before. Coronado's shark buoys are out of the water, as of Oct 15.
The air is 61 °F (16 °C) with 88% humidity, 2 °F (1.1 °C) cooler than yesterday, and the pressure is steady. No rain since Oct 13.

North is Open, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 20, 4:37 PM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 20, 4:49 PM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is Open, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 20, 4:49 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### H1: the lead train has no heading, and no status yet: their slots drop with their words

```text
[Briefing updated · 7:16 AM]

3–4 ft (0.9–1.2 m). At 13.3 s.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore, down 2 °F (0.9 °C) in the past week after holding steady the week before. Coronado's shark buoys are out of the water, as of Oct 15.
The air is 61 °F (16 °C) with 88% humidity, 2 °F (1.1 °C) cooler than yesterday, and the pressure is steady. No rain since Oct 13.

North is Open, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 20, 4:37 PM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 20, 4:49 PM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is Open, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 20, 4:49 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### D1: 46232 dark: the swell says so and nothing else

```text
[Briefing updated · 7:16 AM]

No spectrum from NDBC 46232 since Oct 21, 3:00 PM.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore, down 2 °F (0.9 °C) in the past week after holding steady the week before. Coronado's shark buoys are out of the water, as of Oct 15.
The air is 61 °F (16 °C) with 88% humidity, 2 °F (1.1 °C) cooler than yesterday, and the pressure is steady. No rain since Oct 13.

North is Open, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 20, 4:37 PM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 20, 4:49 PM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is Open, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 20, 4:49 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### W1: the water from Center's shark buoy, yesterday's (the lab loads it each night), a week ago missing so the nearest day named; 46232's own reading after it

```text
[Briefing updated · 7:16 AM]

3–4 ft (0.9–1.2 m). SSW at 13.3 s, holding.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 73 °F (22.7 °C) at Center's shark buoy, up 2 °F (1.2 °C) since Oct 12. It is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore.
The air is 61 °F (16 °C) with 88% humidity, 2 °F (1.1 °C) cooler than yesterday, and the pressure is steady. No rain since Oct 13.

North is Open, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 20, 4:37 PM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 20, 4:49 PM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is Open, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 20, 4:49 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### W2: 46232 while the shark buoys are in the water with nothing newer than 48 h: the newest of their last readings, and when; warmer after a cooler week

```text
[Briefing updated · 7:16 AM]

3–4 ft (0.9–1.2 m). SSW at 13.3 s, holding.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore, up 1 °F (0.6 °C) in the past week after cooling 2 °F (1.1 °C) the week before. Center's shark buoy last read 71 °F (21.9 °C) on Oct 18 at 4:58 PM.
The air is 61 °F (16 °C) with 88% humidity, 2 °F (1.1 °C) cooler than yesterday, and the pressure is steady. No rain since Oct 13.

North is Open, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 20, 4:37 PM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 20, 4:49 PM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is Open, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 20, 4:49 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### W3: one shark buoy in the water with an old reading, the other out of it; the week about the same

```text
[Briefing updated · 7:16 AM]

3–4 ft (0.9–1.2 m). SSW at 13.3 s, holding.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore, about the same as a week ago after warming 1 °F (0.7 °C) the week before. South's shark buoy last read 71 °F (21.7 °C) on Oct 18 at 4:58 PM; Center's is out of the water.
The air is 61 °F (16 °C) with 88% humidity, 2 °F (1.1 °C) cooler than yesterday, and the pressure is steady. No rain since Oct 13.

North is Open, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 20, 4:37 PM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 20, 4:49 PM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is Open, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 20, 4:49 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### W4: the shark buoys out of the water as of yesterday, so not dated; two weeks the same way, the week's alone said

```text
[Briefing updated · 7:16 AM]

3–4 ft (0.9–1.2 m). SSW at 13.3 s, holding.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore, up 3 °F (1.6 °C) in the past week. Coronado's shark buoys are out of the water.
The air is 61 °F (16 °C) with 88% humidity, 2 °F (1.1 °C) cooler than yesterday, and the pressure is steady. No rain since Oct 13.

North is Open, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 20, 4:37 PM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 20, 4:49 PM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is Open, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 20, 4:49 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### W5: one out of the water, and no word from the other in 30 days; no trend, a day of it missing

```text
[Briefing updated · 7:16 AM]

3–4 ft (0.9–1.2 m). SSW at 13.3 s, holding.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore. Center's shark buoy is out of the water, as of Oct 18; no reading from South's in 30 days.
The air is 61 °F (16 °C) with 88% humidity, 2 °F (1.1 °C) cooler than yesterday, and the pressure is steady. No rain since Oct 13.

North is Open, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 20, 4:37 PM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 20, 4:49 PM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is Open, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 20, 4:49 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### W6: no word from either shark buoy in 30 days

```text
[Briefing updated · 7:16 AM]

3–4 ft (0.9–1.2 m). SSW at 13.3 s, holding.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore, down 2 °F (0.9 °C) in the past week after holding steady the week before. No reading from Coronado's shark buoys in 30 days.
The air is 61 °F (16 °C) with 88% humidity, 2 °F (1.1 °C) cooler than yesterday, and the pressure is steady. No rain since Oct 13.

North is Open, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 20, 4:37 PM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 20, 4:49 PM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is Open, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 20, 4:49 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### W7: neither source current: said so, with the shark buoys' last reading; tapped, when 46232 last read

```text
[Briefing updated · 7:16 AM]

3–4 ft (0.9–1.2 m). SSW at 13.3 s, holding.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

There is no current water temperature. Center's shark buoy last read 72 °F (22.4 °C) on Oct 19 at 4:58 PM.
The air is 61 °F (16 °C) with 88% humidity, 2 °F (1.1 °C) cooler than yesterday, and the pressure is steady. No rain since Oct 13.

North is Open, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 20, 4:37 PM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 20, 4:49 PM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is Open, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 20, 4:49 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### V1: a thunderstorm: all the day's rain in the last hour, the air more humid than yesterday's

```text
[Briefing updated · 7:16 AM]

3–4 ft (0.9–1.2 m). SSW at 13.3 s, holding.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore, down 2 °F (0.9 °C) in the past week after holding steady the week before. Coronado's shark buoys are out of the water, as of Oct 15.
The air is 61 °F (16 °C) with 88% humidity, 2 °F (1.1 °C) cooler and more humid than yesterday, and the pressure is steady. It is raining hard, 0.43 in (10.9 mm) over the past hour.

North is Open, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 20, 4:37 PM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 20, 4:49 PM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is Open, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 20, 4:49 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### V2: drizzle the gauge has not measured any of

```text
[Briefing updated · 7:16 AM]

3–4 ft (0.9–1.2 m). SSW at 13.3 s, holding.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore, down 2 °F (0.9 °C) in the past week after holding steady the week before. Coronado's shark buoys are out of the water, as of Oct 15.
The air is 61 °F (16 °C) with 88% humidity, 2 °F (1.1 °C) cooler than yesterday, and the pressure is steady. It is drizzling, too little to measure so far.

North is Open, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 20, 4:37 PM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 20, 4:49 PM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is Open, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 20, 4:49 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### V3: rain falling again after a dry hour

```text
[Briefing updated · 7:16 AM]

3–4 ft (0.9–1.2 m). SSW at 13.3 s, holding.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore, down 2 °F (0.9 °C) in the past week after holding steady the week before. Coronado's shark buoys are out of the water, as of Oct 15.
The air is 61 °F (16 °C) with 88% humidity, 2 °F (1.1 °C) cooler than yesterday, and the pressure is steady. It is raining, after 0.06 in (1.5 mm) over the past day.

North is Open, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 20, 4:37 PM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 20, 4:49 PM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is Open, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 20, 4:49 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### V4: rain that stopped within the hour; the same air as yesterday's

```text
[Briefing updated · 7:16 AM]

3–4 ft (0.9–1.2 m). SSW at 13.3 s, holding.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore, down 2 °F (0.9 °C) in the past week after holding steady the week before. Coronado's shark buoys are out of the water, as of Oct 15.
The air is 61 °F (16 °C) with 88% humidity, about the same as yesterday, and the pressure is steady. 0.02 in (0.5 mm) of rain fell in the past day, the last in the past hour.

North is Open, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 20, 4:37 PM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 20, 4:49 PM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is Open, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 20, 4:49 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### V5: a trace the evening before, and fog now

```text
[Briefing updated · 7:16 AM]

3–4 ft (0.9–1.2 m). SSW at 13.3 s, holding.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore, down 2 °F (0.9 °C) in the past week after holding steady the week before. Coronado's shark buoys are out of the water, as of Oct 15.
The air is 61 °F (16 °C) with 88% humidity, 2 °F (1.1 °C) cooler than yesterday, and the pressure is steady. A trace of rain fell in the past day, the last before 9 PM yesterday.

North is Open, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 20, 4:37 PM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 20, 4:49 PM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is Open, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 20, 4:49 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### V6: a hot dry day under a clear sky, no rain in 30 days

```text
[Briefing updated · 7:16 AM]

3–4 ft (0.9–1.2 m). SSW at 13.3 s, holding.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore, down 2 °F (0.9 °C) in the past week after holding steady the week before. Coronado's shark buoys are out of the water, as of Oct 15.
The air is 85 °F (29 °C) with 21% humidity, 22 °F (12.2 °C) warmer and drier than yesterday, and the pressure is steady. No rain in the past 30 days.

North is Open, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 20, 4:37 PM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 20, 4:49 PM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is Open, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 20, 4:49 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### V7: no report this time yesterday: nothing is compared

```text
[Briefing updated · 7:16 AM]

3–4 ft (0.9–1.2 m). SSW at 13.3 s, holding.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore, down 2 °F (0.9 °C) in the past week after holding steady the week before. Coronado's shark buoys are out of the water, as of Oct 15.
The air is 61 °F (16 °C) with 88% humidity. No rain since Oct 13.

North is Open, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 20, 4:37 PM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 20, 4:49 PM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is Open, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 20, 4:49 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### V8: a report with no temperature and no sky: no symbol

```text
[Briefing updated · 7:16 AM]

3–4 ft (0.9–1.2 m). SSW at 13.3 s, holding.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore, down 2 °F (0.9 °C) in the past week after holding steady the week before. Coronado's shark buoys are out of the water, as of Oct 15.
The pressure is steady. No rain since Oct 13.

North is Open, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 20, 4:37 PM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 20, 4:49 PM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is Open, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 20, 4:49 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### K1: no water temperature, no KNZY report, a minus tide

```text
[Briefing updated · 7:16 AM]

3–4 ft (0.9–1.2 m). SSW at 13.3 s, holding.

AM low −0.7 ft (−0.21 m) at 6:40 AM
PM high 5.6 ft (1.71 m) at 1:05 PM

North is Open, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 20, 4:37 PM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 20, 4:49 PM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is Open, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 20, 4:49 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### A1: two NWS alerts in force, one with no end, and one that ended after the build, which drops

```text
[Briefing updated · 7:16 AM]

Coastal Flood Warning until 2 PM Sun
Small Craft Advisory in effect

3–4 ft (0.9–1.2 m). SSW at 13.3 s, holding.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore, down 2 °F (0.9 °C) in the past week after holding steady the week before. Coronado's shark buoys are out of the water, as of Oct 15.
The air is 61 °F (16 °C) with 88% humidity, 2 °F (1.1 °C) cooler than yesterday, and the pressure is steady. No rain since Oct 13.

North is Open, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 20, 4:37 PM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 20, 4:49 PM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is Open, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 20, 4:49 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### A2: an NWS alert issued that starts after the build: said from when, after those in force (owner's call, 2026-11-25; LIVE only)

```text
[Briefing updated · 7:16 AM]

Coastal Flood Warning until 2 PM Sun
High Surf Advisory from 1 PM Thu until 4 AM Sat

3–4 ft (0.9–1.2 m). SSW at 13.3 s, holding.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore, down 2 °F (0.9 °C) in the past week after holding steady the week before. Coronado's shark buoys are out of the water, as of Oct 15.
The air is 61 °F (16 °C) with 88% humidity, 2 °F (1.1 °C) cooler than yesterday, and the pressure is steady. No rain since Oct 13.

North is Open, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 20, 4:37 PM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 20, 4:49 PM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is Open, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 20, 4:49 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### R1: a General Rain Advisory at all four, the county's end ahead: until when, and the samples from before it

```text
[Briefing updated · 7:16 AM]

3–4 ft (0.9–1.2 m). SSW at 13.3 s, holding.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore, down 2 °F (0.9 °C) in the past week after holding steady the week before. Coronado's shark buoys are out of the water, as of Oct 15.
The air is 61 °F (16 °C) with 88% humidity, 2 °F (1.1 °C) cooler than yesterday, and the pressure is steady. No rain since Oct 13.

North is under an Advisory until 11 AM Sat, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 21, 11:00 AM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is under an Advisory until 11 AM Sat, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 21, 11:00 AM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is under an Advisory until 11 AM Sat, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 21, 11:00 AM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is under an Advisory until 11 AM Sat, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Status since Oct 21, 11:00 AM, sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### Z1: South closed with no end set, North's day of four results (the City of Coronado's lab), Center with no sample yet

```text
[Briefing updated · 7:16 AM]

3–4 ft (0.9–1.2 m). SSW at 13.3 s, holding.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore, down 2 °F (0.9 °C) in the past week after holding steady the week before. Coronado's shark buoys are out of the water, as of Oct 15.
The air is 61 °F (16 °C) with 88% humidity, 2 °F (1.1 °C) cooler than yesterday, and the pressure is steady. No rain since Oct 13.

North is Open, with 2,957 copies/100 mL on Oct 20. Status since Oct 20, 4:37 PM, sampled at 8:16 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with no sample yet. Status since Oct 20, 4:49 PM. Coronado Main Lifeguard Tower (EH-050), County of San Diego DEHQ.
South is Closed, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 15, 3:46 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### S1: the county's status last read too long ago: no status, when it was read, the samples kept

```text
[Briefing updated · 7:16 AM]

3–4 ft (0.9–1.2 m). SSW at 13.3 s, holding.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore, down 2 °F (0.9 °C) in the past week after holding steady the week before. Coronado's shark buoys are out of the water, as of Oct 15.
The air is 61 °F (16 °C) with 88% humidity, 2 °F (1.1 °C) cooler than yesterday, and the pressure is steady. No rain since Oct 13.

North’s status has not been read since 2:35 AM; its newest sample had 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center’s status has not been read since 2:35 AM; its newest sample had 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South’s status has not been read since 2:35 AM; its newest sample had <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta’s status has not been read since 2:35 AM; its newest sample had 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### Y1: yesterday's update, read this morning

```text
[Briefing updated · Oct 21, 12:06 PM]

3–4 ft (0.9–1.2 m). SSW at 13.3 s, holding.

AM low 0.7 ft (0.21 m) at 3:15 AM
AM high 5.3 ft (1.62 m) at 9:32 AM
PM low 1.8 ft (0.55 m) at 3:48 PM
PM high 6.3 ft (1.92 m) at 10:05 PM

The water is 67 °F (19.4 °C) at Point Loma South, 18 mi (29 km) offshore, down 2 °F (0.9 °C) in the past week after holding steady the week before. Coronado's shark buoys are out of the water, as of Oct 15.
The air is 61 °F (16 °C) with 88% humidity, 2 °F (1.1 °C) cooler than yesterday, and the pressure is steady. No rain since Oct 13.

North is Open, with 1,379 copies/100 mL on Oct 21, about the same as 1,187 on Oct 20. Status since Oct 20, 4:37 PM, sampled at 6:28 AM. Coronado North Beach (EH-060), Enterococcus (ddPCR), County of San Diego DEHQ.
Center is Open, with 793 copies/100 mL on Oct 21, up from 410 on Oct 20. Status since Oct 20, 4:49 PM, sampled at 6:49 AM. Coronado Main Lifeguard Tower (EH-050), Enterococcus (ddPCR), County of San Diego DEHQ.
South is Open, with <195 copies/100 mL on Oct 22, down from 631 on Oct 21. Status since Oct 20, 4:49 PM, sampled at 7:06 AM. Avenida Lunar (IB-079), Enterococcus (ddPCR), County of San Diego DEHQ.
Glorietta is Open, with 310 copies/100 mL on Oct 19, about the same as 285 on Oct 12. Sampled at 8:20 AM. Glorietta Bay (EH-080), Enterococcus (ddPCR), County of San Diego DEHQ.
```

### X1: nothing built yet

```text
(no Briefing: the fold is not drawn)
```

### The fold's line, by what the update changed

```text
L1   Briefing surf up · 7:16 AM                               the surf up
L2   Briefing surf down · 7:16 AM                             the surf down
L3   Briefing new SW · 7:16 AM                                a new train
L4   Briefing W dropped · 7:16 AM                             a train dropped
L5   Briefing SW now 14.3 s · 7:16 AM                         a train's period moved
L6   Briefing SW now WSW · 7:16 AM                            a train's point moved
L7   Briefing SW now WSW at 14.3 s · 7:16 AM                  both
L8   Briefing SSW now SW holding · 7:16 AM                    a train's point moved and its status changed: one phrase
L9   Briefing SW building · 7:16 AM                           a train's status
L10  Briefing SSW now SW holding, W holding · 7:16 AM         a train's shift and its status, with another train's status: that one said alone
L11  Briefing SW & W holding · 7:16 AM                        two trains' status alike: their words shared
L12  Briefing new SSW, SW & WSW dropped · 7:16 AM             a new train and two dropped: the two dropped share their words
L13  Briefing new WSW & SW · 7:16 AM                          two new trains: their words shared
L14  Briefing new W offshore · 7:16 AM                        a swell first said offshore
L15  Briefing NW offshore passed · 7:16 AM                    a swell offshore passed
L16  Briefing NW offshore now 12–14 s · 7:16 AM               an offshore swell's next band
L17  Briefing NW offshore peaking · 7:16 AM                   an offshore swell's trend
L18  Briefing W offshore now 12–14 s peaking · 7:16 AM        an offshore swell's next band and its trend: one phrase
L19  Briefing buoy dark · 7:16 AM                             NDBC 46232 dark
L20  Briefing buoy back · 7:16 AM                             NDBC 46232 back
L21  Briefing new alert · 7:16 AM                             an NWS alert starts
L22  Briefing alert extended · 7:16 AM                        an alert's end moved later
L23  Briefing alert shortened · 7:16 AM                       an alert's end moved earlier
L24  Briefing alert ended · 7:16 AM                           an alert ended
L25  Briefing alert eased · 7:16 AM                           an alert ending as a lower one of its hazard starts
L26  Briefing alert raised · 7:16 AM                          an alert ending as a higher one of its hazard starts
L27  Briefing alert changed · 7:16 AM                         a Watch ending as an Advisory of its hazard starts: neither above the other
L28  Briefing alert eased, new alert · 7:16 AM                a hand-over beside another hazard's new alert: that one said as it is
L29  Briefing quality status · 7:16 AM                        two breaks' water quality status changed: said once
L30  Briefing today's tides · 7:16 AM                         midnight's tides
L31  Briefing tide height · 7:16 AM                           a tide height moved with the gauge's departure
L32  Briefing surf up, new SW, new W offshore · 7:16 AM       the surf up, a new train and a new offshore swell, with room for all three
L33  Briefing surf up,… · 7:16 AM                             the same three, with room for 10 characters: the rest carries on under it, open
              …new SW, new W offshore                         (the open fold's first line)
L34  Briefing tide height,… · 7:16 AM                         a first change too long for the line: a shorter one moves ahead of it
              …SW now SSW at 15.4 s building                  (the open fold's first line)
L35  Briefing SW now SSW… · 7:16 AM                           one change too long for the line, and nothing shorter: broken at its last space that fits, never after a joining word
              …at 15.4 s building                             (the open fold's first line)
L36  Briefing new… · 7:16 AM                                  one change whose only break is after a joining word: broken there rather than leaving the line empty
              …alert                                          (the open fold's first line)
L37  Briefing updated · 7:16 AM                               the first update of this design, or one built without its words
L38  Briefing updated · 7:16 AM                               an update kept before the line named its changes
L39  Briefing new WSW & S wind sea · 7:16 AM                  new wind seas: alike, they share their words
L40  Briefing SW wind sea dropped, SW dropped · 7:16 AM       a wind sea dropped beside a swell dropped: not alike, said apart
L41  Briefing SW wind sea now WSW at 5.0 s · 7:16 AM          a wind sea moved, let go as it did: the move said, the italic on its own line the rest
L42  Briefing SSW wind sea now 7.7 s peaking · 7:16 AM        a wind sea's period moved and its status with it
L43  Briefing SW & W now wind sea · 7:16 AM                   two swells the wind now drives, on the same point and period
L44  Briefing W wind sea now swell fading · 7:16 AM           a wind sea now a swell, its status with it
```

_Read at the start of a session that picks up open work, and update it before stopping._

# Handoff

## Where things are

- CLAUDE.md holds the lasting rules; `docs/design/*.md` holds each area's full
  design history, moved there verbatim on 2026-11-14.
- BRIEFING.md is in the private `ptrrdrck/nado-waves-notes`: attach it to the
  session (over 6,000 lines; read only the sections an item names).

## Backlog

Re-worded and confirmed by the owner on 2026-11-15, grouped by area into one
session per group. Numbers are the items' own and do not change as they close.

### Group 1: map behaviour -- done (PR #223)

Items 1, 5, 6 and 10 shipped; see map.md's last sections and app_surface.md's
"Refresh and redraw". The owner checked the jump fixes on an iPhone.

### Group 2: geometry and ray diagnosis -- done (branch claude/geometry-ray-diagnosis-2bmzpe)

Items 4 and 3 shipped with the `trace` fix that lets the full table build
run again; BRIEFING §52, geometry.md's islands section, chain.md's island
sensitivity, map.md's fill. South Coronado's south-east tip is now Esri
imagery (the ENC rounds it off), and the fill's rays start where the traced
seabed ends. Its two islands items, 13 and 14, are now in group 2d.

### Group 2b: the map's coastline against the geometry's -- done (PR #226)

Owner's report, 2026-11-15: on the LIVE map the edge vertices sat off the
drawn coast. Measured per point and per grid, each vertex checked against
Esri imagery with CoNED lidar at 2 m, Copernicus GLO-30 and GMRT as
controls (BRIEFING §53; evidence images in the notes repository,
`evidence/2026-11-15-group-2b/`). Three causes: the datum (breaks), the
smoothing (Point Loma), the chart (Baja). Items 15 and 16 shipped; map.md
"The coast is the chart's", geometry.md's Point Loma, south window and
islands sections.

15. **The map's coast at the chart's datum, mean high water** -- done.
    NOAA's datums fetched by `collector.datums` (0.623 m above MSL); breaks
    -13/-22/-34 -> +22/+7/-5 m on 8 m cells.
16. **The coast contoured unsmoothed, the sea's water only** -- done.
    Point Loma -57/-58/-67 -> -25/-25/-18 m on 32 m cells; low ground
    inland (and the Salton Sea, Laguna Salada, Death Valley) no longer sea.
    `app/docs.html`'s map paragraph says so in the owner's approved
    wording.

### Group 2c: the Baja tangent -- done (PR #227)

17. **The Baja tangent from imagery** -- done (BRIEFING §54; geometry.md
    "The south window", chain.md "Baja's edge in the rays"). Both ends on
    Esri World Imagery: `a` 32.46914, -117.12028 (the headland; GLO-30 and
    GMRT within 0.01-0.09 degrees), `b` 32.38339, -117.08238 (the coast at
    the old `b`'s latitude, so Breakers keeps its sector). Low edges
    164.6 / 166.4 / 168.5 -> 163.8 / 165.6 / 167.5, Breakers 161.4 -> 160.7,
    Gator 170.1 -> 169.1; window energy +1.07% North, +1.17% Gator, 0 at the
    rest. Tables rebuilt: 1.2-1.5% of rows, 5 m height a median within
    0.03%, worst hour -1.8%; legs and fill paths unchanged. The "standing on"
    line says "Esri World Imagery for the Baja coast"; spots.json's
    UNTESTED note closed.

### Group 2d: the islands, and the straight leg -- done (branch claude/elegant-thompson-qcbg6w)

All four confirmed by the owner on 2026-11-15 as recommended after the
measurements (BRIEFING §55; evidence and scripts in the notes repository,
`evidence/2026-11-15-group-2d/`). One rebuild: tables, legs, fill paths,
fetch tables, the seabed drawing, docs.html's worked hour.

18. **North Coronado from imagery, both ends** -- done. `a` the tip of a dry
    islet past the south-east end, `b` the north-west rocks; the chart drew
    the island 200-260 m north-west. Channel's high edge -0.23...-0.28,
    west window's low edge -0.30...-0.41. geometry.md "The Coronado
    Islands".
13. **The islands in the seabed** -- done. `data/bathymetry/islands.json`
    (imaged outlines, GLO-30 heights) burned into `outer` and `context` at
    load, for the rays and the map (Middle is too small for `context`).
14. **Islands as land, the shadow by diffraction only** -- done. The
    see-through disc is gone; a shadowed ray takes a clear neighbour's
    heading and the Babinet factor interpolated across the shadow. Tip and
    pad perturbations now move no hour 5% (the disc: up to 95 hours). The
    5 m height moved a median +0.8 / +0.3 / +1.5% once. chain.md "A ray
    that lands on an island".
19. **The straight leg walked over the grids** -- done. Nearly all the rows
    it blocks cross the US shore south of the breaks, not Mexico past `b`;
    worst hour -6.2%. chain.md "Baja's edge in the rays".

Not done, noted: the largest single ray still carries 33-64% of a break's
5 m energy on some narrow-swell hours (a clear ray with the islands'
lit-side ripple), under every island treatment; stable, so not item 14.

### Group 3: map layers -- items 2, 11 and 20 done (branches claude/gracious-rubin-6x5o2g, claude/awesome-rubin-b550ps)

Mocked in "Seabed Map Themes" and picked by the owner on 2026-11-16; map.md
"Map layers".

2. **Window edges to the map's edge** -- done: the dashed lines run 1,500 km,
   past the widest view (1,028 km at most). The tints stay at 1.6 times the
   farthest vertex; masking them over land was mocked and dropped.
11. **A map layer control** -- done: top right, Windows, Shadows, Window
    edges, then Grayscale and Lines only, one look at a time.
12. **Origins as a map layer** -- set aside by the owner for a session of
    their own; the mock keeps it, origin.md's last section the notes (and
    the whole Pacific).
20. **Hide the window drawing** (owner's request, 2026-11-16) -- done: the
    map the only view, its switch gone; the drawing kept, unseen, as the
    map's source and its keyboard way in, shown only where the map cannot be
    drawn (no WebGL, or the library, map.json or the map failing); a working
    drawing on docs.html as the project's history, its code pinned to the
    page's. map.md "The map, the only view".

### Group 4: Wind and Tide cards -- done (branch claude/affectionate-keller-e0tse2)

Mocked in "Wind Card Rose" (two rounds) and picked by the owner on
2026-11-17; tide_wind_sun.md "The Wind card's rose" and "The LIVE tide's
measured rate".

7. **Space between the tide height and its rate** -- done: 22 px (from 10),
   a flex column gap, so a reading too wide for one line (a low below zero
   in "Both" at 320 px) wraps the rate flush left, not indented.
8. **Wind symbol** -- done: a rose whose top is the break's facing heading,
   its four 90° headings by compass point (all ink, ticks grey), a
   fixed-length arrow pointing where the wind blows TO. One rose, the picked
   break's, on a phone or tablet, none on the buoy's tab; three in a row
   wide. Sized so WNW stays inside the card; the headline sits at the same
   height on every tab (measured). On Forecast it draws the NWS wind.

Not done, asked: a sentence on the rose in docs.html's Wind card section
("Offshore, cross-shore, onshore or light") -- docs.html is out of the
group's area, so it waits for the owner's yes.

### Group 5: Buoys tab -- done (branch claude/peaceful-lamport-8a5hfz)

Mocked in "Buoy Rose Seabed" (four rounds) and picked by the owner on
2026-11-17; buoys.md "The seabed behind the rose, and the bar", map.md "The
roses' seabed"; docs.html's roses section updated (owner's yes).

9. **Map imagery behind the buoy rose, centred on the buoy** -- done: the
   seabed vectors (not satellite) in the colour theme, north up, 40 km at
   the rose's edge for every buoy, the whole plate, no marks; a still image
   from one offscreen map, let go. The rose in the dark theme's colours on
   both themes; the line under it says the map's reach and drops the time;
   the bar redrawn as the break map's fill bar, ft / s back in the
   bottom-right corner. Without WebGL the rose stays on the card as before.

### Group 6: the height overstated on big westerly days -- desk work done, waits on the beach log (item 27e; branches claude/sharp-turing-3iyub6, claude/madsen-friction, claude/surfzone-breaking-depth-71qxse, claude/blissful-pasteur-nb8x2k)

The owner's report, 2026-11-17, with no logged observation: the LIVE
headline reads high across the beach, more so as a share on big days.
Diagnosed and measured, nothing fitted (BRIEFING §56; scripts in the notes
repository, `evidence/2026-11-17-overstatement/`; chain.md's last three
sections).

21. **The "already breaking" flag** -- done. `surfzone.START_GAIN`; heights
    unchanged, the card's upper-bound note now on the hours it belongs to.
22. **Shelf losses on big days, measured** -- done, report only
    (`python -m forecast.shelfloss --cache <pkl> --every 8`, ~1.5 h; the
    paths take ~10 min to re-trace from the table's own headings and the
    pickle keeps them). Since §57 it is the Madsen runtime's reference.
23. **The MOP cross-check** -- run 2026-11-18 (`mop-check.yml` run 1;
    `docs/mop_check.md`, `data/mop/`, BRIEFING §56a). Chain over MOP,
    deep-water-equivalent before friction: Center 1.17-1.22 on S-W, 1.34 on
    W-WNW; South 1.29-1.39 and 1.43. Re-dispatch to extend the series.
24. **The chain's own rays from MOP's points** -- done, report only
    (`python -m forecast.mopdepth --out docs/mop_depth.md`; ~25 min to build
    the 12 tables into `data/live/mopdepth/`, ~4 min once cached; BRIEFING
    §56b). Not the place: over the same water the chain is 1.19-1.41 x MOP
    at all three points, not diffraction, fills or direction. Open, in
    order:
    a. **MOP's own spectrum and metadata, on Actions** -- done (branch
       claude/loving-cerf-1cllei, BRIEFING §56c, chain.md's MOP section).
       `collector.mop` saves the spectrum, moments, inputs and every
       attribute; `mop-check.yml` runs on a branch (no merge needed). The
       datum is not in the file (inference stands); the file says nothing
       about diffraction; the inputs are CDIP 191 (46232) with 067, 071,
       220, 100, 045. De-shoaled band by band, chain-at-MOP / MOP is
       1.11-1.30 by sector (not 1.19-1.41): broad in frequency, ~1.1-1.25
       from 27 s to 5 s, plus W-WNW 13-16.7 s at 1.37-1.39 at all three
       points, arriving 3-10° further west than MOP. Left open: the CDIP ids
       named (CDIP's station list, from Actions), what the colon in the
       input string separates, whether MOP diffracts (its v1.1 page, from
       Actions), and `mopcheck` still de-shoals at Tp (§56a's figures are
       ~0.1 high for that reason).
    b. **An exposed MOP point** -- done, report only (branch
       claude/mop-imperial-beach-comparison-twsnli, BRIEFING §56d, chain.md's
       MOP section; `collector.mop --points extra` on Actions, run 6, then
       `python -m forecast.mopdepth --out docs/mop_depth.md`, ~4 min once
       the 12 break tables are cached, ~30 min cold). Imperial Beach, D0052,
       Point Loma edge 315.6°. Neither expectation held: below 8 s the
       ratio is much the same at all four points (5-8 s 1.02-1.28),
       common and placeless; above 8 s IB is 1.2-1.9, higher than any Coronado
       point, and W-WNW 13-16.7 s is 1.75 there (Coronado 1.36-1.39), so
       the long-period excess is not the shadow and not (only) the wrap.
       Grid control: Center on the 32 m grid alone moves 0.00-0.08. On S-SW
       swell the chain's long-period energy at IB arrives 13-25° south of
       MOP's, where straight contours put it; MOP's sits near the normal.
       The chain's 14.3 s acceptance at IB is lumpy (to 2.5 per degree,
       143° in all against straight contours' 113°), and 10% of its S-swell
       energy comes from past the seaward limit (the Baja tangent). Next,
       for the owner to choose: whether the long-period excess is the ray
       comb's focusing (the comb smoothed in offshore heading, or traced at
       finer headings, against MOP), and what IB's Baja-side rays stand on.
    c. **The buoy's directional reading**: MEM against Fourier moves the
       ratio 0.1-0.3. MOP blends six buoys (a), so "the same input" is
       not; how MOP combines them is part of this. Not pursued: the
       owner's question is which model is right, and only (d) answers it.
    d. **Both models against an observation** -- done, report only
       (branch claude/youthful-fermi-q19fhe, PR #245; `docs/nearshore_test.md`,
       `docs/nearshore_census.md`). The owner asked whether to give up the
       chain's deep-water-to-10 m leg for MOP's; model against model cannot
       say. `collector.nearshore_census` (mop-check.yml `points=census`, run
       8) found Imperial Beach Nearshore, CDIP 155 / NDBC 46235, 21 m, inside
       the 32 m grid; NDBC holds no historical spectra for it or 46232, CDIP
       does. MOP publishes `forecast` and `ecmwf_fc` for all 1,210 San Diego
       points. `collector.nearshore_test` (`points=nearshore_test`, run 9)
       fetched 2024 (its fixed rule's year): 155, 191 (46232) and MOP D0043
       (hindcast; 155 never among its inputs). `python -m
       forecast.nearshoretest` (~8 min, tables cached in
       `data/live/nearshoretest/`, ~15 min cold) scores them.
       **Verification series CDIP 155, 2024, 8,782 hours**: the chain at the
       buoy, exactly, Hs 1.09x observed [0.95, 1.27], +0.10 m, RMS 0.17 m
       before friction; 1.07x, +0.08 m, RMS 0.15 m with the table's JONSWAP
       friction (Madsen not tabulated there). The excess is long-period:
       > 13 s 1.19 (south swell 1.23-1.33, W-WNW 1.09-1.14), under 13 s
       1.04-1.08; it does not grow with size (>= 2 m: 1.06). Direction at the
       buoy within 2-4 degrees in every band. MOP, at D0043 (10 m, 1.9 km
       inshore) and de-shoaled, so approximate: 0.99x [0.85, 1.14]; low on
       long-period south swell (0.70-0.80), 1.01-1.12 on W-WNW; the chain's
       own two tables put D0043 6% above the buoy's spot. The observation
       sits between the models, nearer MOP in total. One exposed site, one
       year, not Coronado's shadow.
       **The shipped chain** (owner's step 1, 2026-11-21; Madsen tabulated
       at the buoy's own start -- `raytrace.madsen_losses` now takes `h_ref`,
       default unchanged -- carried by `nearshore.carry` itself, MSL):
       1.06x observed [0.92, 1.23], +0.06 m, RMS 0.14 m; >= 2 m 1.02 (W-WNW
       1.03); > 13 s 1.11 (south swell 1.15-1.23, W-WNW 1.01-1.06), under
       13 s 1.01-1.07. Fed NDBC's rounded feed instead of CDIP's (August
       2026, a ratio of two carries): 0.965 whole, 0.991 at >= 8 s, 0.943
       below. The owner asked whether to adjust the height; on this the
       case is weak (smaller than the scatter, one exposed site, the cause
       in long-period south swell not located). Not adjusted. Controls: CDIP's 191 against this
       repository's NDBC archive, same hours, +0.9% Hs at >= 8 s (+6.6%
       below 8 s: NDBC's feed is quantised and its small bins read low --
       the shipped chain's input is low there); read-backs 1.000; a second
       buoy position 1.00. The series (~90 MB) were dropped from the tree
       (owner, 2026-11-21); restore with `git checkout 38e295e --
       data/nearshore_test` before re-running. A new fetch keeps them as
       the run's artifact and commits only its record.
25. **Madsen's friction ships** -- done (branch claude/madsen-friction,
    BRIEFING §57, chain.md "Bottom friction is Madsen's"). Both chains;
    `<break>_madsen.json` beside unchanged tables; the docs page's friction
    section, worked hour and direction table redone (owner's yes,
    2026-11-18). Archive-wide before/after: `docs/friction_shift.md`
    (`python -m forecast.frictionshift --write`, ~10 min). Rebuild the
    Madsen tables with `python -m forecast.raytrace --madsen-only` (~12 min
    a break) whenever the tables are rebuilt; a full build writes them too.
26. **Let waves break before 5 m, in the surf zone** -- done (branch
    claude/surfzone-breaking-depth-71qxse, BRIEFING §58, chain.md "The surf
    zone starts seaward of the tables"). The profiles start at
    `raytrace.SURF_START_M` (North 7 m, Center and South 10 m), measured so
    that no archived hour is breaking there yet; the tables and `H_REF` do
    not move. No archived hour is flagged `outside_start` now (Center was 11
    and South 32 of 68 at 46232 ≥ 2.5 m). Formerly flagged hours fall a
    median 2–3%, at most 6% (Center) and 10% (South): the ceiling was close
    to the real break. Archive-wide: `docs/break_shift.md`
    (`python -m forecast.breakshift --write`, ~3 min). Rebuild the profiles
    with `python -m forecast.raytrace --profile-only`, which refuses unless
    the rows from 5 m in come back as committed; the docs page's step 8 and
    the hand-over box were updated (owner's yes, 2026-11-18).

27. **Big westerly days at Coronado: what the chain over-applies or leaves
    out** -- the desk work is done; **it waits on the beach log, e below**
    (owner, 2026-12-26). The owner's plan of 2026-11-21. The owner saw the headline
    high on 17 Nov (BRIEFING §56: 46232 3.1-3.7 m from 280-296°), before
    Madsen (§57) and the earlier surf zone (§58) shipped; there has been no
    big westerly day since, so neither is yet seen against one. Item 24d
    clears deep water to 21 m on the open shelf (Imperial Beach, shipped
    chain 1.03x on W-WNW >= 2 m), so the gap lives in what Coronado has and
    Imperial Beach does not. The stages, and whether anything observed has
    checked them:

    | stage | observed? | could over-apply or leave out |
    |---|---|---|
    | 46232's directional reading (NDBC feed, MEM) | partly | one MEM spike on one ray carried 13-17% (§56) |
    | refraction over open shelf to ~21 m | yes (24d) | -- |
    | the wrap round Point Loma (53% of Center's energy on 17 Nov) | never | caustic over-focusing; refraction and diffraction computed apart |
    | Point Loma's kelp bed and reef | not modelled | across the wrap's path |
    | Madsen in the shadow (6-12 m for km) | open sandy shelf only | k_N default may be smooth for rock/kelp |
    | 21 m -> 5 m, the surf zone, breaking | never | gamma, profile, start gain |
    | local chop added on LIVE | never | double-counting 46232's wind sea |
    | headline against what is seen | definition | sets 1-1.3 Hs (§56) |

    In order, each report only, nothing shipped until an observation names a
    stage:
    a. **The gap as shipped** -- done, report only (BRIEFING §59,
       `docs/westerly_gap.md`, `python -m forecast.westerlygap --write`,
       ~10 min). Every archived hour with 46232 >= 2 m and swell (>= 8 s)
       from 270-295° (108 hours, 12 days, 8-21 Nov) plus all of 17 Nov,
       through `now.build(as_of=True)` as LIVE ran it on 17 Nov ("then",
       rebuilt in today's code; gives §56's 22Z table back, and the code of
       67f9fe61 to the digit on all 72 break-hours of 17 Nov) and as it ships.
       **Madsen and the deeper surf-zone start took 14-15% off the headline at
       Center and South (16-18% with 46232 >= 3 m), 11% at North**, nearly
       all of it Madsen's; the surf-zone start <= 2 points. 17 Nov 22Z: Center
       2.09 -> 1.76 m, South 2.34 -> 1.96. Local chop adds nothing on these
       hours (1.00). The chain still gives about twice the straight-line
       window at Center and South (1.8-2.0x, was 2.2-2.5x): the wrap is
       untouched. Hour to hour at a steady buoy the headline still jumps by
       up to a third (South 17 Nov 17Z-19Z 1.84 -> 2.53 m with 46232 at
       3.3-3.6 m; Center 01Z-02Z 1.57 -> 2.09 m at 2.6-2.7 m): the few-ray
       signature (b) tests. 18 and 20 Nov were big westerly days by
       this definition (46232 to 2.82 and 2.39 m); 20 Nov's 20 hours came
       after both changes shipped.
    b. **Stage budget on every big westerly hour** -- done, report only
       (BRIEFING §60, `docs/wrap_budget.md`, `python -m forecast.wrapbudget
       --write`, ~25 min with the finer tables cached in
       `data/live/wrapbudget/`, ~30 min more cold). `raytrace.table` gained
       `dir_step` (default 0.5°; at 0.5 every committed row comes back, all
       three breaks). **The wrap carries 70-71% of Center's and South's 5 m
       energy** on these hours (direct 13-19%, Point Loma fill 7-14%, North
       wrap 30%); without it the headline would be ~0.6x. **It is not the
       comb's focusing**: at 0.25° and 0.125° headings Center and South are
       0.96-1.00 of the shipped 5 m height, a ±5-10° smoothed input 1.01-1.04
       (up, not down); the top 3 rays carry 12-13% (5-6% at 0.125°) and the
       wrap's share holds (0.74-0.79). Linear ray refraction round the tip is
       what makes it, at any resolution. **The hour-to-hour jumps are input
       sampling**: σ 5° removes nearly all (Center 7 -> 1, South 6 -> 0). At
       South they are the Point Loma diffraction fill: 55-70 rays per
       frequency read 46232 at the ONE offshore heading of the nearest clear
       ray, and that heading wanders from frequency to frequency (South
       235-349°, Center 218° to 2°); at 17 Nov 19Z the fill was 59% of
       South's energy. A fault in how the fill picks its heading, worth a few
       % in the median, not the gap; a fix is the owner's call.
    c. **An observation in the shadow** -- skipped (owner, 2026-11-21:
       there is no other CDIP sensor in the shadow).
       Was: CDIP's whole archive (the census
       saw only NDBC's stations) for any buoy or pressure sensor ever off
       Coronado, Silver Strand or Zuniga; if one exists, the 24d test there.
    d. **Kelp and reef** -- parked (owner, 2026-11-22; BRIEFING §62).
       NOAA's ENC answered on run 17: Point Loma's kelp is charted as 45
       POINT symbols only (`Weed_Kelp_point`: harbour 23, coastal 14,
       approach 8; surveys 1998-2005), no WEDKLP area at any scale, so there
       is no outline to measure a path through. The owner stopped the work:
       it is pursued only if it can give an attenuation the chain could
       apply, and neither the chart nor the literature (from search
       summaries: Elwany et al. 1995 and Rosman et al. 2007 no significant
       loss at swell periods; Elsmore et al. 2024 ~1e-3 /m for 1-3 s only)
       offers one. No other outline source is to be sought. Kept for a later
       look: `collector.kelp` (fixed on run 17's finding: points kept with
       positions in `data/kelp/enc_wedklp_points.csv`, no empty file,
       points-only is exit 4; run 18 stored the 45), `forecast.kelpcross`
       (never run; refuses without an area). Reopens on a measured
       swell-band attenuation from a paper read, or a beach-log observation
       naming the wrap.
       **Reef: Madsen at a rougher bed, an upper bound** -- done, report only
       (owner, 2026-11-28; BRIEFING §63, `docs/reef_bound.md`, `python -m
       forecast.reefbound --write`, ~4 min once the nine rough tables are
       cached in `data/live/reefbound/`; build each with `python -m
       forecast.reefbound --build K BREAK`, ~12 min, four at a time on 4
       cores ~35 min). No seabed-type map is in the archive, so the rough
       bed lies under the WHOLE of every wrap path (A) or every path (B), on
       170 big westerly hours (8-28 Nov). k_N = 0.1 / 0.2 / 0.5 m, a sweep,
       not a rock value (no paper read). A: Center and South headline 0.92 /
       0.80 / 0.62-0.63 of shipped, North 0.95 / 0.89 / 0.85, flat with
       46232's size; B: 0.90 / 0.74-0.76 / 0.49-0.53. The falsifier (A at
       0.5 m keeping > 0.95) did not fire: the reef's roughness is not ruled
       out as the stage. Not measured: where the rock is (the ENC's SBDARE,
       seabed nature, from Actions; `collector.enc_layers` already counts
       it) and a rock roughness from a paper actually read. Either is the
       owner's call. B is the bound for the whole chain, and would also
       lower Imperial Beach's open-shelf result (1.03x observed at 0.05 m),
       how far not measured (the owner skipped that check).
       **The chart's seabed nature, fetched** (owner, 2026-11-28;
       `collector.seabed`, `shoreline.yml` input `seabed`, run 19, answered
       first time; `data/seabed/`). S-57 SBDARE in (-117.45, 32.50,
       -117.10, 32.80): 485 features, **24 areas and 461 points**. Every
       area is rock (22) or boulder (2), all small (tens to a few hundred
       metres) and WATLEV 4 (covers and uncovers): the intertidal rocks
       along Point Loma's west shore from the tip (32.663° N) to 32.727° N,
       and two near the harbour, surveys 1998-2012. No subtidal area at any
       scale. The points are bottom samples (sand 215, mud 76, sand+shells
       72, rock 61, ...); in the water south of the tip (32.60-32.665° N,
       117.26-117.17° W) 84 samples, 10 of them rock, 39 sand, 21
       sand+shells. A point is one sample, not an extent. Not yet measured:
       how far each wrap ray runs near rock samples or over the charted
       areas, which would locate §63's bound; that is the next step to
       propose, the owner's call.
       **Located bound** -- done, report only (owner, 2026-11-28; BRIEFING
       §63, `docs/reef_bound.md`, same command; 18 located tables built
       with `--build K BREAK --rule R`, ~1 h on 4 cores, then ~15 min for
       the report). The rough k_N only on wet steps the chart puts on rock,
       every ray, Center and South: R0 (inside a charted rock area) 1.00
       at every K; R1 (nearest sample within 250 m is rock) 0.99 at 0.5 m;
       R2 (within 1 km) 0.968 Center, 0.952 South at 0.5 m (45% of South's
       hours below 0.95). 1-2% (R1) and 6-8% (R2) of the energy's path
       length is on rock, and 89-97% of what it takes comes off the wrap.
       **The falsifier fired: the rock the chart knows is not the stage**,
       South at its line under the generous radius. Left: rock the chart
       does not sample (its samples are points 1998-2012), a rock roughness
       from a paper read, and item 2 (the ray method). Not adjusted;
       nothing shipped.
       **Found on the way and fixed (owner's choice of design, 2026-11-21):
       the Point Loma / Baja diffraction fill** -- BRIEFING §61, chain.md "A
       headland's fill is read across the Fresnel zone", `docs/fill_shift.md`.
       It moved four of the owner's pinned train-row cases (§49), no height;
       re-pinned on the owner's yes (chain.md has the list).
       Docs page: the worked hour and direction table redone; the method
       sentence on diffraction now in the owner's wording (2026-11-22):
       islands by the nearest clear ray, headlands across the strip beside
       the edge, weighted evenly.
    e. **The beach log** -- what item 27 waits on (owner, 2026-12-26); no
       more model against model. The report that opened this is one look on
       17 Nov, unlogged, the day before Madsen shipped: whether the headline
       still reads high is not known. No real entry existed on 2026-12-26
       (`data/beach_log/` empty; the phone form's store held three
       rehearsals of 14 Sept). Wanted (`docs/observation_log.md`): sweeps
       of all three breaks in one trip on big westerly days, before the app
       is opened, and a couple on south swell as the control. From 21 Nov to
       25 Dec, 23 days had big westerly hours (`westerlygap.selected`, coast
       dates), 16 of them between 7 AM and 4 PM. What the rows would say:
       - Center and South too big against North, on westerlies only: the
         wrap; of its stages only a rough bed is large enough (§63).
       - Sets smaller than the headline at all three, on south swell too:
         the breaking (from 7-10 m in, never tested), or how a significant
         height reads against a face.
       - Neither: Madsen and the surf zone's start did it; close the item.
       When there are rows: import them (`data/beach_log/README.md`) and
       propose how they will be judged before running it (Opus, high effort:
       careful, a few eye-read sessions are easy to overclaim). The chain's
       between-break numbers are not quoted to the owner until the rows are
       in: the owner is the observer.
    f. **The ray method round the tip** -- done, report only: **not
       decided** (2026-12-19; BRIEFING §66, `docs/wrap_wave.md`, chain.md
       "Through a model that refracts and diffracts together"; branch
       claude/blissful-pasteur-nb8x2k in both repos). Asked (owner,
       2026-11-28; Opus, max effort: open design): the same transfer by a
       model that does refraction and diffraction together, on the chain's
       own seabed and islands, then through the shipped carry with friction
       held at shipped; model against model, never whether the headline is
       right. Built: a one-way wide-angle parabolic mild-slope model
       (`forecast/parabolic.py`, `forecast/wrapwave.py`; scipy,
       precompute-side only). Known answers met (Sommerfeld's breakwater in
       median, a planar beach to 0.44%); controls on the real seabed 2.2%
       (North moves 27-30% with the absorber and is left out). Imperial
       Beach against CDIP 155 (2024): 1.02 on W-WNW >= 2 m against the
       shipped 1.03, so the gate passed; the restored series were deleted,
       never committed. Coronado, 269 big-westerly hours: the headline,
       model over rays, Center 0.955 and South 0.943 (0.951 / 0.918 with the
       12 flagged frames handed back to the rays); wrap energy 0.81 / 0.83,
       the straight-line window 1.17 / 1.06; flat with size. The falsifier
       stated before running does not decide, read either way: Center
       clears, South misses by under a point, nothing nears the naming
       line. The method is a few per cent against the factor of about two.
       Nothing shipped or fitted.
       Since (2026-12-26): Tests failed on another processor, and the cause
       was the model's own reading of a start point, noisy by 2-4% of a
       frame's energy; now the same on every processor. It is worth 0.1-0.2%
       of the headline and the verdict does not turn on it (chain.md, the
       same bullet), so the runs were not repeated.
       Not pursued while item 27 waits on the log: step 1's controls on the
       85°-axis frames (287.5-325°, the deep shadow, a median 8% of the
       shipped 5 m energy, where the methods differ most), which have only
       the overlap check. They would firm South's reading, but its two
       readings (0.943 / 0.918) would both have to clear.

Open, the owner's calls:


- How the HEADLINE reads when `outside_start` is true: moot on the archive
  since item 26 (no hour flagged); it would take a sea above 46232 ≈ 5.8 m
  at South. Still the number, with the note under the calculation table.
- The westerly half of the excess (the wrap round Point Loma): waits on the
  beach log (27e; owner, 2026-12-26), the only judge of the headline. The
  desk work is done (items 24, 27a-d and 27f): the comb, the fill's heading
  and the charted rock's roughness are excluded as its stage, kelp is parked
  with nothing to test it by, and a model that refracts and diffracts
  together keeps four fifths of the wrap (27f: not decided, a few per
  cent). Left on the desk: only a rough bed the chart does not show (§63).
- Item 24d: whether to switch any leg to MOP, or adjust the height. At the
  one observed site the shipped chain is 1.06x (1.02x on days >= 2 m), MOP
  about right in total but ~25% low on long-period south swell; neither
  wins outright, and nothing is fitted or shipped.

### Group 7: the Swell card's tabs box and tray -- done (PR #252; item 28, branch claude/forecast-swell-card-alignment-bi2xbu; the caret at the box's foot, 2026-11-28; item 29, branch claude/swell-card-wide-layout-sss0yb)

The LIVE phone card shipped (app_surface.md "The Swell card's tabs box and
tray", every measurement and owner's call there): the Briefing's swell
block as its headline with a 112 x 28 sparkline, each tab's height under
its name, the panes in a tray under the tabs, the Buoys tab's plates and
rhythm, the picked tab dropping its height while the tray is open, the
tab names' O / U and pair spacing (`tabLetters`, `TAB_KERN`), and no tap
flash page-wide. The same PR fixed test_mopdepth's known-answer test,
which read a band with no energy (NaN direction, a gap) as a failure on
the newest spectra.

On 2026-11-28 (branch claude/swell-card-redesign-acrmw7, merged without a
PR at the owner's word) the tray moved ABOVE its caret, the caret became a
ruled strip open or shut, every fold's caret on the page turned (down
shut, up open), shutting from the caret keeps it under the finger, buoy
folds stopped jumping as they finish shutting, and Forecast's 46232 became
the Buoys tab's foot (app_surface.md "The page's carets" and the tray
section's 2026-11-28 block). Later that day Tanner Bank's swells on their way
left the LIVE headline for an Offshore box under the tabs box (app_surface.md
"The Offshore box"). Item 29's wide layouts have no tray or caret.

`swellCard`'s `tray` and `headline` options are what the LIVE call passes;
the Forecast call passes neither, so item 28 is mostly a headline to build
and the two options to pass. Spacing on this card is measured in PAINTED
pixels (ink to ink, ink to hairline), not boxes: the owner judges it that
way, and box arithmetic was off by 2-6 px every time.

Mocking with live data, as PR #252's mock was built: clone the public
`ptrrdrck/nado-waves-forecast` bundle (the git proxy serves it), write its
`index.html` from `forecast.publish.wrap(repoint(app/forecast.html))`,
serve it with `python3 -m http.server`, and measure with Playwright. As an
artifact: the page as the main file, the bundle's JSON, seabed and
nearshore files beside it; MapLibre's script from jsDelivr
(`maplibre-gl@4.7.1/dist`) and its CSS inlined (the artifact's CSP admits
neither the vendored script nor a stylesheet), `kept()` bypassed to plain
fetches, and `Date` pinned to the snapshot's collection so the countdowns
and greying read as they did. Mock only, never committed.

28. **The Forecast tab's Swell card, aligned** -- done (app_surface.md
    "The Forecast tab's Swell card"): LIVE's tab heights and tray, and its
    own headline from forecast.json at the picked hour (`fcSwellBrief`):
    the range, a sparkline of the 24 h FROM the hour, a line a train by the
    Briefing's rule, lines whose words match merged, no trend word (the
    owner's picks from the mock).
29. **The wide layouts** -- done (2026-11-28; app_surface.md "The swell
    headline and Offshore box on a wide screen"): the headline above the
    break columns on both tabs (Forecast's new there), the Offshore box
    under them, each one column wide (owner's picks from the mock), the
    Briefing from the alerts to the tides on every layout. docs.html's
    Briefing paragraphs reworded in place (owner's option 1 of three): the
    swell's read heads the Swell card, the Briefing three blocks, Tanner
    Bank's swells the Offshore box under the breaks.
30. **One line a swell in the swell headline, both tabs** -- done
    (2026-11-28; `briefing.same_swell` and `fcSwellTrains`, measured by
    `python -m forecast.trainmatch --lines`, briefing.md's Swell block).
    docs.html's swell paragraph reworded to one line a swell on 2026-11-28
    (owner's call, with item 29's pass).
31. **Origin on the trains** -- done (branch
    claude/origin-display-trains-mb8vty; origin.md "Origin on the trains",
    docs/origin_wording.md's 2026-11-28 pass): the fold is gone; a marked,
    dotted period, and a tap opens the origin's line under its row. Open:
    the owner's iPhone (no WebKit in a session: the marks' centring and the
    line's slide are checked in Chromium only); and a READING on a period
    two rows share takes the first row, since `origin.match` matches by
    period alone: 6.5% of reading hours over the archive, 3.6-9.9% by site
    (origin.md). A fix would match a row, not a period, in `origin.match`;
    the owner has the numbers, no decision yet.
34. **The Offshore box's status** -- done (branch
    claude/offshore-swell-card-status-tqkd2y; app_surface.md "The Offshore
    box's status"): always shown, 46047's pills in its title row from the
    Briefing's own build (`swell.upstream`), "No W or NW swell rising."
    with none on its way, which spectrum it last had past three hours.
    Open: the owner's iPhone (checked in Chromium at 320, 390 and 1440).

### Group 8: the console on one screen -- in progress (the design on master; nothing built)

The owner's goal (2026-11-21): no vertical or horizontal scrolling from
1280 px, reached one console change at a time (app_surface.md "The console
on one screen (in progress)", every call and measurement there). Nothing in
`app/forecast.html` has changed yet.

32. **The console's Swell card** -- designed, not built. The owner's calls
    are in that section; the mock is the claude.ai artifact "Nado Waves
    Console Mock" (version 3, on the bundle of 28 Nov 18:48Z), whose
    proposals the owner took the same day (the headline over the list, the
    Offshore box at the left column's foot, the pills moving to each
    buoy's line on Buoys). The proposed architecture, not yet the owner's
    OK: a console-only renderer chosen when `LAYOUT === "console"`
    (stack keeps `swellWide`), its own "THE CONSOLE" CSS block keyed to
    `[data-layout="console"]` with `cx-` class names, shared atoms keeping
    their rules; `alignCols` skips the console. The map's height (`hMap` in
    `Face`) is shared with the phone, so changing it needs the owner's OK.
    The Buoys card leaves the console's main column. docs.html's "From 1280
    px" and "never ranked" wording changes with it.
33. **The rail** -- next. With the Swell card built, the rail is the long
    pole: LIVE 1086 px at 1366 (the Briefing 504, Wind, Tide), Forecast
    1159 (Wind, Tide, Sun).

Proof for every change on this branch (the owner's rule from the first
request): before each change, one line on which layouts it reaches, asking
first if it reaches the phone; layout dumps of master and the branch at 320,
360, 390, 414, 600 and 698 px (both tabs, folds shut and open, every swell
tab), compared exactly, plus a stack dump at 1100; screenshots at 1100,
1366 and 1920 in light and dark.

### Group 9: the Briefing's tide to the Tide card -- done (branch claude/tide-section-to-card-covq9c)

Owner's request, 2026-11-29: the day's tide curve moved from the LIVE
Briefing to the LIVE Tide card; sunrise and sunset stayed in the Briefing,
as a strip (owner's picks from the "Tide Card Mock": Day strip, Sun across
at Stack, nights shaded). With it the Wind, Tide and Sun cards' type at the
Swell card's sizes, and the curve's heights 15 px, times 14 px, widths
measured, a leader per turn. briefing.md "The day's tide to the Tide card;
the sun a strip", tide_wind_sun.md's last two sections, docs.html
`#tide-day`. (The sun strip's times went to 16 px on 2026-12-10; the strip
itself went on 2026-12-20, group 34.)

### Group 10: one Charts card a tab -- built, PR open (branch claude/card-chart-fold-redesign-45lq2y)

Owner's request and calls, 2026-11-30, from the claude.ai artifact "Charts
card options" (version 1 put five selectors to the owner; version 3 is the
design as picked, drawn from the archive's hours at phone width). Built the
same day as the calls below say (app_surface.md "One Charts card a tab");
open after merge: nothing but the owner's look on an iPhone (WebKit), and
Group 8's console Swell card, whose pick will move the charts there.
Judgement calls the owner can reverse: on a tablet the card spans the
grid's full width; a tap on the picked Swell tab (the tray's toggle) also
moves the charts; a Swell tab tap moves both tabs' charts, the tab being
one for both; the break a break-only view falls back to is kept across a
refresh.

35. **Every card's Charts fold moves into one Charts card** on "LIVE" and
    on Forecast, on every layout. The calls:
    - **Option A, one menu a chart**: the page's `.pick` menu, every view
      grouped Swell / Wind / Tide (`CHART_MODES`, `FC_MODES`, `WT_MODES`,
      in their order); under it the break row (North, Center, South,
      Buoys) only for a view drawn at a break, a choice that view does
      not offer greyed (Window and North vs. South have no Buoys; Ensemble
      is the buoy's alone; Shore direction is a break's). Tab rows for the
      views stay off (2026-09-27's call).
    - **The card sits last on the tab; its fold stays** (the "Charts"
      title line and caret, sliding as every fold does). On the stack and
      console it is last in the main column and replaces `swellWide`'s
      swell-only charts card; Wind and Tide (the console's rail) lose their
      charts to it. The Swell, Wind and Tide cards lose their Charts lines.
    - **+ and x**: "+ Add a chart" at the card's FOOT, left of the one
      1D / 7D / ... row; x on each chart's menu row, none while one chart
      is left; no cap. A new chart is the first subject not on the card,
      else the first view not shown. **It opens with three charts: Swell,
      Wind, Tide** (each subject's first view). Every chart on a tab shares
      the tab's window and picked hour, as today; each keeps its
      full-screen button on a wide screen. Each tab keeps its own list
      (view and break a chart) across a refresh, the way `KEEP.chart` /
      `KEEP.fcChart` keep the view today.
    - **A chart's break opens on the Swell card's picked tab, and ALWAYS
      follows it**: every tap on a Swell tab moves every chart to that
      break (a view that cannot take it keeps its own); a break picked on
      the Charts card holds until the next Swell tab tap. On the console
      this reverses 2026-11-22's "the pick ... does not move the charts'
      break" (owner's call, 2026-11-30).
    - **The "LIVE" Tide chart ends at now like the others** (owner's call,
      same day): stacked, its 24 h of prediction put its swiped hour's line
      out of step with the charts above it. So its dashed "Predicted, next
      24 h" line goes; the card's predicted next turn stays, labelled as
      before.
    - docs.html's `#charts` sections ("under each card", the LIVE tide's
      prediction) are rewritten for the one card; app_surface.md, the
      tests (`tests/test_app_surface.py` pins `data-card="charts"` and the
      chart sections) and tide_wind_sun.md follow.
    - Group 8's console work is open: the Charts card moving there takes
      Wind's and Tide's charts out of the rail, which shortens it.

### Group 11: wind sea, driven and let go -- done (branch claude/elegant-allen-omioio)

Owner's request, 2026-11-30, over 29 Nov 22 PST's untagged 4.3 s SW row:
on LIVE 46086's wind alone decides wind sea (KNZY, on land, dropped from
the label); a sea that wind drove lately and has let go is wind sea in
italic, traced back an hour at a time as the same swell; a break's row
takes the tag of the buoy train it is. BRIEFING §51's amendment;
chain.md "Wind sea is the wind's call"; app_surface.md "Wind sea, driven
and let go"; docs.html `#wind-sea`. Open, unasked: whether the Forecast
tab should say let go from GFS-Wave's own wind history; and (found at merge)
the label's 46086 reading is the latest within 30 min AFTER the spectrum, so
a rebuilt past hour can read a row the live build never saw -- chain.md
"Wind sea is the wind's call", the Open bullet.

### Group 12: the Wind card's buoy wind and the Sun card off -- built, not merged (branch claude/forecast-wind-sun-cleanup-4xg0ak)

Owner's request, 2026-11-30: GFS-Wave's wind "At the buoy" off the
Forecast tab's Wind card (the Wind chart keeps it in grey, the build still
labels wind sea from it); the Sun card gone from both tabs, its text for
each break (sunset, behind Point Loma or in the sea, the switch date)
moved under the LIVE Briefing's sun strip, North to South, all year
(owner's picks). tide_wind_sun.md's last two
sections, briefing.md's sun strip, docs.html `#sun`, `#sun-season`,
`#wind-three`. Group 8's rail figure "Forecast 1159 (Wind, Tide, Sun)" is
now shorter by the Sun card: re-measure before item 33.

### Group 13: LIVE's tide curve on the Forecast Tide card -- built, not merged (branch claude/tide-chart-forecast-redesign-vpxukn)

Owner's request and calls, 2026-11-30: the LIVE Tide card's curve on the
Forecast Tide card, 24 h with the picked hour a quarter of the way in (6 h
before, 18 h after, as the charts keep the present), LIVE's open dot on it
without the ring and no line. tide_wind_sun.md's last section, docs.html
`#tide-day`. Open: the owner's look on an iPhone (WebKit); whether an
earlier run's hour should draw a curve (none for now, as the Phase fold).

### Group 14: a quote at the foot of the page -- built, PR open (branch claude/busy-curie-27nw4d)

Owner's request and calls in docs/design/quotes.md. Built 2026-12-01: the
owner's 52 kept picks as `app/quotes.json`, the quote under the foot line in
`app/forecast.html`, `publish.copy_quotes`, `tests/test_quotes.py`
(app_surface.md, "The quote at the foot"). Open: the owner's look on an
iPhone, and the console rail with real data (measured only on a fixture's
page). No carryover prompt needed.

**Round 3 (2026-12-17):** 17 candidates from the owner's seeds; the owner's new rule that
nothing unverifiable is auto-dropped (quotes.md, "Round 3"; `verify.py`).
Built and merged to master without a PR on the owner's word: eight kept, Latin
shown first with its English under it. `app/quotes.json` holds 60. Open: the
owner's look on an iPhone.

**Tap for another quote (2026-12-18):** the owner reversed "no tap". They
picked out Wipeout, in Swell from ten options on a private canvas. Built with
the moving quote as copies laid over the text (quotes.md, "Tap for another
quote"), then a PR merged after CI. Measured in Chromium only. Open: the
owner's look on an iPhone (WebKit), where the frame rate and the hand-off
between copy and text are unmeasured.

**Fixed on the iPhone (2026-12-19):** the owner found it jumpy at the start
and end of the moves. A lab page, `lab/quote.html` on the forecast repo,
found two causes. WebKit's Range boxes are whole pixels, so the copies sat up
to 1 px off the text. And WebKit's slanted upright Archivo was cut at each
moving copy's box. The owner picked "Exact + room": canvas placement where
the boxes are whole pixels, and .3em of room on each copy (quotes.md, "Fixed
on the iPhone"). Merged to master without a PR on the owner's word. The
owner found it smooth on the live page, and `lab/quote.html` was removed
(2026-12-19). Nothing open.

### Group 15: the Charts card's styling and own windows -- merged to master without a PR (owner, 2026-12-01; branch claude/charts-card-styling-5pnmoq)

Owner's request and calls, 2026-12-01 (app_surface.md "One Charts card a
tab", its 2026-12-01 paragraph). On Group 10's card:

36. **The Charts card's title, break row, spacing, windows and +**:
    - the title in every card's title type (14 px bold ink capitals), no
      longer the fold rows' grey;
    - the break row drawn as the chart's menu is: one grey
      (`--line-strong`) outline round all the tabs, their words in ink, the
      picked tab outlined in ink, no raised chip;
    - it opens with ONE chart, the first Swell view; the kept list moved to
      `KEEP.chartList` so a list of three kept from before opens as one, once;
    - 17.5 px either side of the rule between two charts (measured box to
      box at phone width);
    - **each chart its own window** and 1D / 7D / ... row at its bottom
      right (`win` on the slot; `chartView`, `setChartView`,
      `setChartRange`, `chartRanges`, `chartNote` take the chart's key);
      the picked hour stays the tab's. A window is kept across a refresh as
      its span, following the newest hour; a pan is not kept (judgement
      call the owner can reverse);
    - "+ Add a chart" on its own line, 17.5 px under the last chart;
    - (later rounds, same day) the title's ink 17.5 px over the first
      menu's border, as the Swell card's over its headline (pixels, not
      boxes); + and x no longer focus a menu (iOS opened its picker and
      zoomed): focus stays on +, or moves to the next chart's x; a picked
      view refocuses its menu only with a fine pointer.
    Measured on the real page with the public payloads at iPhone 13 width;
    tests pin the CSS, the one-chart default and separate windows. Open:
    the owner's look on an iPhone, via the working-copy artifact "Charts
    Card Working Copy".

### Group 16: master's Tests red on 2026-12-01's data -- merged (owner, 2026-12-02; branch claude/nado-waves-master-tests-red-1wpkpq)

Two tests went red on the afternoon's data commits. Neither the data nor the
test was wrong; the code had fallen behind the sources (owner's calls, same
day):

- `test_every_kept_update_names_its_changes_…`: a wind sea flipping between
  driven and let go under the same words (46086's wind on the wave-age line)
  fell to `swell.other`. Now the quiet kind `swell.driven` (briefing.md, the
  quiet-kinds list).
- `test_the_archive_stamps_where_it_is_modelled_to[46086]`: 46086's :10 / :40
  stamps, each in place of the mark after it, rose past 2%. The countdown
  now counts from the mark a stamp fills (`buoys.slot`; buoys.md, "A stamp
  off :20 / :50").

37. **A wind sea's own update kinds** -- merged (owner, 2026-12-02, PR #272; owner's calls,
    2026-12-02; branch claude/admiring-cray-pcn57n). A wind sea is a train
    like a swell: the same kinds tagged `sea`, "new SW wind sea", "S wind
    sea now SW"; a swell and a wind sea on one point and period are one
    train, `swell.sea` (announced, "SW now wind sea", "W wind sea now
    swell"); a let-go flip with a shift is kept quiet beside it. Replayed:
    26 of 1,483 announced lines reworded, none moved between announced and
    quiet, 1 Dec's dots unchanged (briefing.md, "A wind sea's own"). Its
    first commit read the 2 Dec let-go wording ("(no longer driven by the
    offshore wind)"), which the next kept line would have read as
    `swell.other`; the same trains reworded are now `swell.wording`, quiet.
37a. **A swell under 10 s cannot shift a point** -- open, not raised with
    the owner yet. `SHIFT_HZ` (0.0051) is one of 46232's bands only below
    0.1 Hz; above, its bands are 0.01 Hz apart, so a swell under 10 s that
    moves a point and a band ("WSW 8.3 s" to "SW 9.1 s") reads as one
    dropped and one new. Item 37 gave wind seas 46232's own bands
    (`BANDS_46232_HZ`) and left swells as measured on 1 Nov; giving swells
    the same would change other announced lines, so replay first.
38. **Re-bracket all three buoys' lags** -- done 2026-12-02 (branch
    claude/buoys-spectra-lag-bracket-o5dqfa). Measured by the new report
    module `python -m forecast.spectralag --write` (docs/spectra_lag.md),
    collector gaps separated from NDBC's lateness. Owner's calls: 46232
    15 / 55, 46047 and 46086 35 / 115; for the spectra the late figure is
    the run by which 99% of NDBC-clean stamps have landed (the worst seen
    had passed the grey point), the typical the median run of the last
    28 days. **Re-run the module** when a buoy's countdown or red looks
    wrong, or every couple of months; it says what the rules give.
39. **cron-job.org's time zone** -- open, not checked. Six dispatches
    never came on 2026-11-01 08:05–08:55Z, the hour before US clocks went
    back: consistent with a scheduler on Pacific time. If so, the spring
    change (2027-03-14) may drop another hour. Check its setting (UTC
    wanted); nothing in this repository can.

### Group 17: the tide rate's test red on 1 Dec's front -- merged (owner, 2026-12-02; PR #273, branch claude/tiderate-threshold-test-kgwahm)

`test_the_archive_still_supports_the_threshold` read 19 / 17,844 (0.106%)
against the 0.1% bound. Measured (BRIEFING §64, tide_wind_sun.md "The
threshold is judged on ordinary days"): 10 readings were 1 Dec's surge, 4
were 13 Nov's squall over a gauge fault, and 5 were ordinary seiches. The
test now judges the threshold on readings with no KNZY gust or wind ≥ 30 kt
in the 12 h before them (5 / 17,453 = 0.029%), with guards on the storm
hours' share and on their own motion. The card is unchanged.

40. **Apply CO-OPS's corrections to the tide archive** -- built, in review
    (PR #280, branch claude/coops-9410170-corrections-40951n). Every run re-reads
    24 h, the day's first collection 93 days; a changed sample is applied
    and logged in `data/revisions/9410170_observed.csv`, a withdrawn one
    becomes a gap. The 22 of 13 Nov are corrected by the first deep re-read
    after merge, on Actions. Measurements and the owner's picks:
    infrastructure.md "CO-OPS's corrections to the measured tide". Open:
    whether verification changes a corrected value (November not verified
    on 2026-12-09; read the revisions file's `quality` once it is).

### Group 18: the Tide card's curve in a box -- merged (PR #274, branch claude/tide-chart-tappable-lines-p5771v)

The curve's tapped line and the turn line gone on both tabs; the curve in an
Offshore-style box ("Today" with "Predicted | Harmonic +x ft" on LIVE, "24 hr"
on Forecast), to the box's edges with its labels 5 px in; Forecast's pill
"Harmonic +x ft", tapped "Updated <build>"; the Briefing's departure now the
coast's (`RATIO`), as Forecast's. tide_wind_sun.md's last section. Open: on a
320 px phone four times spread into the 5 px inset on 18 of 75 days (never
off the box); the owner has not decided whether that wants smaller times
there.

### Group 19: the next turn counted down in LIVE's Today box -- merged (PR #275, branch claude/tide-turn-countdown-52cwti)

"Low turn in ~47 min." at the top of LIVE's Today box, in the Offshore
line's style; to the minute with its "~", "now" 5 min either side of the
turn, LIVE only (owner's picks, 2026-12-04, from two mocks). CO-OPS's turns
on the reader's clock, ticked each second; the build keeps a turn 10 min
after it passed (`now.TURN_PAST_MIN`). `forecast.turntiming` measures what
the words stand on: the water turns 2.8 min from CO-OPS's time typically,
9 in 10 within 8.5 min, and 5 min either side covers 75% of turns.
tide_wind_sun.md's "The next turn counted down"; docs.html's "The day's
tide". Then (same branch, second PR) the line's signal, a swoop with an
arrowhead (A of four mocked), no full stop, and the curve's turn times 10 px
apart from a 390 px screen on both tabs (8 below it, where a 320 px phone's
four times fill the chart); the curve's heights and times regular, and the
times 10 px in, as far as the title row (shared by both sides where a
320 px phone cannot keep it): tide_wind_sun.md's last section. Open: none.

### Group 20: the Swell tray's number hands over with the tab's height -- merged (PR #277, then the shutting fix to master without a PR, owner, 2026-12-05; branch claude/nifty-mccarthy-jj5cye)

The picked pane's headline number slides down from the tab's height as the
tray opens and up under the tabs as it shuts, as the Briefing's alert
triangle does; app_surface.md "The tray's headline number hands over with
the tab's height". Open: the owner to see it on an iPhone.

### Group 21: LIVE and Forecast as two pages side by side, swiped natively -- merged (owner, 2026-12-07; branch claude/horizontal-tab-slide-vd5a75); one follow-up open

41. **The tab switch slides the whole page sideways, and a swipe in the
    gutters does it too** (owner's idea, 2026-12-05): on the phone and
    stack layouts (to confirm: "stack" as `LAYOUTS` names it, or the
    tablet), changing between LIVE and Forecast slides the page left and
    right, a horizontal version of the page's vertical slides; and grabbing
    the page by its outermost left or right background gutter and dragging
    it sideways switches tabs, so the tabs at the top are not the only way.
    Design first, with the owner's questions settled and a usable artifact
    mock to try on the iPhone, then build. Known risks: `setMode` -> `show()`
    re-renders `#panel`, so only one page exists in the DOM; both chains
    are on screen mid-slide (the vocabulary test); a phone's gutters may
    be a few pixels wide; iPhone Safari's own edge swipe (back/forward) may
    take the screen's edges before the page sees them. Carryover prompt
    below.
    **2026-12-05 session (branch claude/horizontal-tab-slide-vd5a75):**
    design proposed to the owner, awaiting answers; nothing built.
    Measured (Chromium, the bundle of that morning): the painted gutter is
    the body's 16 px padding on every phone width 320-591 (20-69.5 px at
    600-699), 16 px on the stack at 950-1176 px (49.5 at 1279), 16-94.5
    on the tablet; no ink strays into it on either tab. Inside the card
    edge the first control sits 4 px in (the tab bar), 7-8 px (calc
    carets, Forecast's seek buttons) and 13 px elsewhere. Edge-swipe
    diagnostic for the owner's iPhone (Safari, Home Screen, the Claude
    app): artifact "Edge swipe diagnostic"
    (https://claude.ai/artifact/AC4G36GhVAr2QM4Z1N8FtL), its log copied
    back. Not yet run on the device.
    **Reassessed 2026-12-06 (owner: the construction need not copy the
    vertical slides):** proposed instead the browser's View Transitions
    API -- its picture of the leaving page replaces a DOM copy, so the
    map, canvases and scrolled strips need no fix-ups -- one held
    transition placed by the finger or by a 240 ms animation, reversed
    from where it is, and dropped with `skipTransition()` after the page
    it lands on is drawn. Checked in Chromium on the real bundle: driven,
    abandoned, reversed, no leftover (the settle needs `fill: "both"`, or
    a reversed run shows the incoming page for a frame). `setMode` costs
    19 ms to Forecast and 34 ms to LIVE at 1x CPU (139 / 218 at 4x).
    Native scroll-snap was weighed and not proposed (both pages in the DOM
    before a swipe, one shared vertical scroll, iOS's own smooth-scroll
    timing). The diagnostic now carries a slide test (WebKit support for
    all of it) and a fourth hold, a `touch-action: pan-y` strip over the
    gutter. Awaiting the owner's log and answers.
    **Then the native pager, weighed (owner, 2026-12-06: the Claude app's
    swipe, grabbed from mid-screen, even over a control):** both tabs live
    side by side in a sideways scroll-snap container, each page its own
    vertical scroller -- iOS's own paging, a grab anywhere, the browser
    arbitrating with every sideways gesture the page has (charts are
    `pan-y`, the week strip `contain`s, the play bars `none`; the map's one
    finger passes through, an owner's call). Its cost is the render:
    `drawPage` draws one tab into fixed ids (26 ids read 71 times, 57
    document-wide queries, 29 ids in the rendered HTML, 29 reads of
    `MODE`), a map per break, nine window-scroll calls and `holdPlace` move
    to the pages, and Safari's tap-the-clock-to-top is lost. A feel test
    on claude.ai ("Native pager feel test",
    https://claude.ai/artifact/3nYwU257SL8zTDMpUMQs3b), checked in
    Chromium: a swipe over a button pages and keeps the other page's
    scroll, the chart reads, the strip scrolls alone. Lesson: each page
    must be `overflow-x: hidden`, or its own sideways overflow takes the
    swipe. The diagnostic's slide test can now start anywhere too.
    **The owner's verdict (2026-12-06): the pager feels clearly better,
    but Safari's toolbar must keep shrinking as the page scrolls.** Safari
    shrinks it on the DOCUMENT's scroll, not an element's (not yet seen on
    the device: no artifact can show it, they run in a frame). So the
    pager to build keeps the document as the vertical scroller: the
    pager is a page-wide week strip, as tall as the tab in view
    (`overflow-y: hidden`, each tab `overflow-x: clip`); the tab waiting
    beside it is held at its own place by `translateY(scrollY - its
    place)`, and on landing that transform becomes the document's scroll
    in one task. In the feel test ("The whole document scrolls"),
    Chromium: each tab lands at its own place (749 / 231 px), the arriving
    title moves 0 px across the swap. The owner may move to a Home Screen
    app and wants it to look and behave the same; native-app options were
    put to the owner (web kept; Home Screen polish, a native shell, a
    native companion for widgets, a rewrite).
    The artifact test cannot show the toolbar (claude.ai frames it, and
    its own page does not scroll: the owner saw a full, opaque bar). So
    two unlinked, `noindex` lab pages went up on the public site,
    `nado-waves-forecast` master, `lab/pager.html` (opens on "The whole
    document scrolls") and `lab/plain.html` (the control), commit f65827e,
    owner's yes 2026-12-06. publish-pages.sh copies the bundle over and
    removes only RETIRED names, so they survive publishes. **Delete
    `lab/` from that repo once the owner has tested.** (plain.html
    removed 2026-12-06; pager.html stays as the build's reference for the
    document-scrolling mechanics until the real page's mock replaces it.
    A forecast publish, 555639b, ran over `lab/` and left it.)
    **Decided (owner's calls, 2026-12-06), the build:**
    - **The pager.** Both chains drawn at once, two pages side by side in
      the browser's own sideways scroll-snap pager (`scroll-snap-stop:
      always`); iOS's paging, flick and bounce, nothing tuned by us.
    - **The whole document scrolls** (Safari's toolbar shrinks, the clock
      tap goes to the top): the pager as tall as the tab in view, the
      waiting tab held at ITS OWN place by a transform and swapped for the
      document's scroll in one task on landing (`lab/pager.html` on the
      site: `docFit`, `docSwap`, landing on the next touch or scroll too,
      so nothing waits on `scrollend`). Each tab keeps its own place.
    - **A tab tap moves the pages on the page's 240 ms ease**
      (cubic-bezier(.05,.7,.1,1), scrollLeft stepped a frame at a time
      with the snap off); a tap mid-run turns it back from where it is.
    - **The tab bar stays on top**: one bar, fixed, its highlight
      following the pages as they move (the feel test's "Stays on top").
      A layout change on every layout it covers: the page's top moves
      under it, safe-area inset included for a Home Screen app.
    - **A swipe starts anywhere**, over text and controls; the browser
      arbitrates. What keeps its own sideways drag: the charts (`pan-y`),
      the week strip (`contain`), the play bars (`none`). **A one-finger
      drag on the map swipes the page** (it passes through today, under
      cooperative gestures; check its "two fingers" screen does not flash
      on a swipe).
    - **Layouts: phone, tablet, stack.** The console is untouched (its
      tabs in the rail).
    - **Reduced motion:** the page still follows the finger; a tab tap
      lands at once.
    - **Desktop: yes**: a trackpad's sideways scroll on the stack layout
      switches tabs (native); untested here (headless wheel did not page).
    - Lessons from the feel tests: each tab must be closed sideways
      (`overflow-x: clip`) or its own overflow takes the swipe; the pager
      `overflow-y: hidden`; `align-items: flex-start` so each tab is its
      own height.
    **The build's open questions, to measure and put to the owner, not
    decide:** the maps (one MapLibre map per break PER TAB, up to six
    WebGL contexts, or one carried to the tab in view with the waiting
    tab showing its drawing, which changes on landing: measure memory and
    contexts first); what the waiting tab does on a refresh (drawn too,
    the one in view first; never under a finger mid-swipe); the Forecast
    hour picker under the bar (it scrolls with its tab); the log-first
    gate (no pager while it shows).
    **Step 1 done (2026-12-06, this branch; no visible change):**
    `drawPage` draws both chains, each into its own page (`#now-page`,
    `#fc-page`, `display: contents`, the one out of view `hidden`); ids a
    page's own (`now-x` / `fc-x`, `pid` / `pg`), CSS `:is(#now-x,#fc-x)`;
    `VIEW` the tab in view, `CHAIN` the chain drawn or handled (`inChain`),
    each chain's chart hour and rose kept apart (`useChain`); handlers
    wired per page (`listen`), reading the page the event came from; each
    refresh redraws its own chain (`show("now")`, `show("fc")`),
    `holdPlace` only for the chain in view; zero reads of `MODE` left.
    **Maps: the owner chose B**, one map per break carried to the tab in
    view (measured: six maps instead of three cost a phone at 390 @3x
    +143 MB of GPU process and +110 MB of renderer; app_surface.md "Build
    order 6"). Moved test pins listed in the commit message, none deleted.
    Proof (Playwright, clock fixed, `Math.random` seeded; a dump of
    every element's box, visibility and opacity, 16 widths 320-1366, both
    tabs, folds open and shut, each Swell tab on the phone, and the scroll
    across a redraw, a tab switch and an hour step): all 132 dumps equal to
    a master run's; the 12 that differ from one master run are exactly the
    12 that differ between two master runs (text widths by 0.02 px, the
    pills' swap). Screenshots at 320-414: equal to master's pixel for
    pixel, but for one first run whose map had not painted (equal on
    re-runs) and a 3-pixel speck, at most 6/255, on the Tide card curve's
    clip edge at 390 in two of three branch runs, its SVG markup identical
    to master's.
    **Left for step 2:** (a) the draw order is the page out of view
    first, the one in view last, in one task (proposed the other way; the
    one in view must have the last word, since it adopts the maps) --
    with a finger mid-swipe, neither is drawn; (b) a shared fold (tray,
    calculation, Phase, Charts, a buoy's) toggled on one page reaches the
    other only when that one is redrawn, which coming into view does
    today; with both on screen it must be mirrored, or the waiting page
    redrawn, on the toggle; (c) the waiting page is `hidden`: the pager
    gives it a box on phone, tablet and stack, and the console keeps
    hiding it; (d) the waiting page's still picture of its map; (e) the
    Briefing's own lookups stay document-wide (it is LIVE's alone), and so
    do the seek bar's and `#fc-alerts`'.
    **The mock is the branch's own page, on the site's `lab/`** (not an
    artifact: an artifact cannot show Safari's toolbar or a Home Screen
    app): `lab/index.html` = `publish.wrap(repoint(app/forecast.html))`
    with `<base href="../">`, so the data, vendor/ and docs.html resolve to
    the live bundle beside it. The owner said yes to `lab/` test pages
    on 2026-12-06; confirm the mock goes there too before pushing it.
    Nothing merges, and no PR, until the owner has iterated on it.
    **Step 2, in progress (rounds 1-3 on the mock; commit messages carry
    each round's measurements).** Round 1 the pager, round 2 the landing
    without a redraw. The lab build adds, to wrap(repoint), `noindex`, the
    map's two URLs against `document.baseURI`, and a lab-only `?diag`
    script before `</body>` (its source is the last `<script>` of the
    forecast repo's `lab/index.html`). The owner's five iPhone recordings
    (2026-12-06), read frame by frame: every landing comes 85-100 ms after
    the last pixel moves, but iOS's snap creeps the last pixels for ~0.5 s,
    so whatever a landing changes reads as "after the swipe".
    (1) Week cells jump: paint only, layout never moves (the diag's 0.0 is
    right): on the waiting page the strip's days are drawn ~1.7 CSS px low
    and come up at landing; the outline and row labels stay. Cause open.
    (2, 3) parts of the arriving page drawn late: the pager clipped it at
    its own edges (above its top: the area over the tabs; below the
    document's end: the body's 48 px and the strip under Safari's toolbar).
    Fixed in round 3: `--pg-lift` and `pagerMoving`'s reach.
    (4) the tab bar gone for two frames at landing, nothing else moving:
    probably iOS's sticky lagging the landing's programmatic scroll.
    (5) the "two fingers" screen after an abandoned swipe: MapLibre's
    fade out holds a second at full strength; fixed in round 3 (held clear
    while paging). Round 3's `?diag` has three switches for 1 and 4, kept
    in the URL: `tabs=fixed`, `wk=hidden` (the strip's vertical axis),
    `place=top` (the waiting page held by `top`, not a transform), and per
    landing the strip's vertical overflow and the pager's reach.
    **Round 4 (2026-12-07), from the owner's iPhone runs of round 3:** 2
    and 5 fixed; 4 fixed by `tabs=fixed`, 1 by `place=top`, `wk=hidden`
    not needed. Built both (owner's yes): the tab bar `position: fixed`
    where sticky held it, its room kept by `.wrap`'s padding while it shows
    (`--tabs-h`, worked out from its CSS; the gate hides it and takes its
    place); the waiting page held by `top` (`pagerHold`), not a transform.
    The diag's switches are gone from the lab. 3 is only partly fixed: the
    18 px over the tabs now comes in with the page, the strip under the
    status bar still only at landing, with `place=top` too, though the
    pager reaches 96 px past the document's top. Lab test page
    `lab/edge.html` (striped, numbered pages in a pager built as the
    app's; switches: the document at its top or 300 px down, B held or
    not, the bar, a repaint or a 1 px scroll on settle) to find whether
    Safari blanks that strip at the document's top or leaves it unpainted
    until the document scrolls.
    **Regression found (not fixed, outside the pager; ask):** chart full
    screen does nothing on the tablet and stack on this branch (master
    maximises): `chartsCard()` drawing the other chain's page finds
    `CHART_MAX` (a key carrying its chain) missing from that chain's list
    and clears it, and step 1 draws the waiting page first.
    **Round 5 (2026-12-07), and merged.** The owner's runs of
    `lab/edge.html`: under the status bar Safari shows the document's own
    rows only from the document's top down, never what the page draws
    above it (both sheets reached 298 px past the top; at the top neither
    showed, during or after a swipe; 300 px down, both did). WebKit's
    source agrees: above the top the strip is Safari's own fill (its
    scroll pocket over the page background, or a solid colour when a
    fixed element >= 90% wide and > 10 px tall sits at the top centre,
    4 px down; re-sampled only on a load, a fixed or sticky element added
    or removed, or the covered inset changing). So 3's strip comes in on
    landing whenever the tab left was near its top. A solid fill (an
    invisible fixed 11 px strip declaring `--paper`) was proposed and
    declined: **the owner keeps the cards painting in on landing**.
    Recorded in app_surface.md. The chart full-screen regression fixed:
    `chartsCard` lets `CHART_MAX` go only when drawing its own chain
    (WebKit and Chromium, tablet, stack and console, both tabs: opens,
    survives `show("now"); show("fc")`, shuts by Escape and by its
    button). app_surface.md "Build order 6" carries the pager's section;
    docs.html's "Two tabs" says a swipe changes tab below 1280 px.
    **Follow-up, fixed 2026-12-08:** elements not drawn on first load
    until a touch: wait for the owner's screenshot taken before the first
    touch, then a diagnostic before code. Keep `lab/` (index.html,
    pager.html, edge.html, load.html) on the forecast repo until the owner
    says (owner's call, 2026-12-07).
    **2026-12-08 (branch claude/fervent-mendel-vneyjv), diagnosis, no code
    changed:** the owner's recording's first frame is the page's FIRST
    draw exactly (Swell tabs, Wind, Tide, Charts; no Briefing, Swell
    headline, Offshore box or Today box), equal to a WebKit run with
    origins/buoys/briefing/alerts held back; the touch brings in what those
    fetches' `show("now")` draw. Not reproduced in Playwright WebKit or
    Chromium (iPhone 15): every later `show()` lands at once, `pagerBusy()`
    false, `PG.queue` empty, also with buoys/briefing delayed 2.5 s.
    Three candidates: A, the draws held in `PG.queue` (the pager seen as
    moving at load) and landed by the touch's `pagerSettled`; B, drawn
    but not repainted by iOS until the touch; C, the data not arriving
    until the touch. Diagnostic `lab/load.html` on the forecast repo
    (39647ea): the published page as it stands plus one script ahead of
    the app's, logging in memory (nothing on screen changes before the
    first touch) every fetch, `show()`/`drawPage()` with the pager's
    state, `pagerSettled`, scrolls, rAF frames and snapshots to 8 s; a
    "Load log" button after the first touch. The owner's first lab load:
    no cards missing. The logger's rAF frame counter (a frame asked for
    every frame until the first touch) may itself keep iOS repainting, so
    `?noraf` leaves it out (12c545c). **The owner's `?noraf` log: cause
    A, fixed and merged (owner, 2026-12-08, no PR).** After the first draw
    `at=1 sl=0.0 busy=true q=both` until the touch's `pagerSettled`: the
    page remembers its tab (`KEEP.mode`), boot's `setMode("forecast")`
    ran before the pager was on, and `pagerSync` turning it on set
    `PG.at` 1 but skipped `pagerJump` because `pagerBusy()` already read
    the 393 px as a swipe. So it struck on every reload from Forecast (a
    fresh visit opens on LIVE, hence the clean first lab load), and showed
    LIVE under a Forecast state. Fix: `pagerJump(v)` when the pager turns
    on. Test `TestThePagerTurnsOn` (fails on the old code; its control,
    a pager already on is never moved under a swipe, passes on both).
    Playwright WebKit and Chromium, the published page against the fixed
    build, reloaded from each tab at 393 / 820 / 1100 / 1400 px: before,
    phone, tablet and stack `q=both`, Briefing undrawn, LIVE shown; after,
    the remembered tab, nothing queued, tab taps both ways land; console
    unchanged. `lab/load.html` stays on the forecast repo until the owner
    says.
42. **The suite's time** -- PR #279 open, Tests green, awaiting the
    owner's merge (2026-12-08, branch claude/serene-turing-gh51vs).
    infrastructure.md "The suite's time" has the measurements and calls:
    the tide archive parsed once per content (`forecast.filememo`), three
    dealt shards held to one collection by `tests/shardcheck.py`, `.md`
    pushes tested, a daily run on master. **Open, owner only:** branch
    protection could not be read from a session (403). If a required
    check is configured, the aggregate job is still named `pytest`; the
    three `shard N of 3` jobs are new. Watch the first daily runs (11:23
    UTC) for a red that a data commit caused.

### Group 22: the Briefing's sun, one line of differences; dates month first -- merged without a PR (owner, 2026-12-10; branch claude/affectionate-brown-42xhng)

Owner's request and design, 2026-12-10 (F on the "Briefing Sun Options"
canvas): the strip bigger (icons 20 px, times 16), still the sea horizon at
Center but at LIVE's own times; under it one line, only the breaks behind
Point Loma and their minutes, same minutes named together ("North 7, Center
and South 6 min earlier"), a break that sets in the sea left out; its tap
gives each break's season and until when, month first ("Feb 25"). The rows
a break are gone. 66 px shut at 390, from 216–300. briefing.md "The sun:
one line of differences, its seasons on tap", tide_wind_sun.md's last
section, docs.html `#briefing`, `#sun`, `#sun-season`. Then, the same day,
every date on both tabs month first (`dayText`, `daySpan`; app_surface.md
"Dates month first"). Merged to master without a PR (owner, 2026-12-10).
The owner's look on an iPhone, 2026-12-11: the icons' tops were cut by the
fold's first-line clip (reproduced in Chromium; the strip moved 4 px down,
the clip kept), and the line left-aligned and reworded, "Setting behind
Point Loma, 7 min earlier at North, 6 min earlier at Center and South"
(briefing.md, same section). Open: a second look on the iPhone, after a
reload.

### Group 23: the Forecast tab's date line held under the tabs -- built, PR open (2026-12-11, branch claude/awesome-hypatia-6k57tn)

43. **The date line held under the tab bar** (owner's request and calls,
    2026-12-11, after two rounds of the claude.ai mock "Nado Waves mock:
    date line under the tabs"): app_surface.md "The Forecast date line held
    under the tab bar" has the design, the measurements and the owner's
    calls (scrolled, the panel grows over the cards; its foot fades at rest
    and fills in over 6 px of scroll). `TestTheDateLineIsHeldUnderTheTabBar`.
    docs.html not touched. Open: the owner's look on the iPhone after the
    publish.

### Group 25: the Forecast date line's day and time, two controls -- merged (owner, 2026-12-15; branch claude/busy-davinci-b24xh5)

45. **One control picks the day, the other the time** (owner's request,
    2026-12-11: "Friday Dec 11 ⌄" and "9:00 AM" were one native <select>
    of every offered hour, 69 on 11 Dec's bundle; separate them so a
    reader can build a date and a time from the two). Owner's choices from
    the claude.ai mock "Nado Waves mock: day and time, two controls": two
    native selects; the time in the date's grey with a caret of its own
    ("A" of three); a new day keeps the clock time, else the nearest
    ("Its time", not the Week strip's `weekBest`). app_surface.md "The
    Forecast date line's day and time" has the design and measurements.
    docs.html's "The hour picker" reworded (owner's yes, 2026-12-15).
    Open: the owner's look on the iPhone.

### Group 26: the Forecast date line attached to the tabs by an outline -- merged without a PR (owner, 2026-12-15; branch claude/festive-ptolemy-u7snjd)

46. **Scrolled, an outline attaches the date line to the tab bar** (owner's
    request and pick, 2026-12-15: "A" of five in the claude.ai mock "Nado
    Waves mock: date line under the tabs", following the scroll): a hairline
    fades in round the panel over 24 px of scroll and the bar's bottom
    corners square off with it. app_surface.md "Scrolled, attached to the
    bar by an outline" has the options and measurements;
    `TestTheDateLineIsHeldUnderTheTabBar`. docs.html not touched. Open: the
    owner's look on the iPhone.
### Group 27: south swell in the Offshore box, and the upstream lag re-measured -- branch claude/funny-einstein-7d1mjh (both repos), merged (owner, 2026-12-17)

47. **South / south-west in the Offshore box** -- answered, not added
    (2026-12-10). South reaches 46232 within about an hour of 46047;
    230–250° failed a pre-set test and is the west's swell at 46047.
    docs/design/briefing.md has the numbers; BRIEFING §43's 2026-12-10
    update has the rest.
48. **The box's NW due time** -- decided and built (owner's pick,
    2026-12-10: "from around", briefing.md). `docs/upstream_lag.md`
    §3b (the joint fit): deep water inside the interval on 5 of 6, but NW
    12–14 s late (+7.0 h, 90% +4.5 to +10.5, against +4.3). The box named
    that band in 56 of 711 line-hours (hourly replay to 12-10). Options put
    to the owner: leave it; or say NW's time as the earliest ("from"),
    which changes the box's words and docs.html. Not a measured lag on
    screen: its interval is too wide to earn one.
49. **8–10 s's lag** -- measured 2026-12-31 (owner's go-ahead; the rule
    committed before the run; branch claude/practical-gauss-cod1yy).
    `docs/upstream_lag.md` §3c, BRIEFING §43's 2026-12-31 update. West
    HOLDS, north-west is UNRESOLVED (its calm-hours interval reaches
    0.0 h), both by one half-hour step, and either can flip on the
    resampling. NW 8–10 s now says "around" (owner's call, same day: its
    lags read at or under the prediction, 3.0–6.0 h against 6.2, not over
    it as 12–14 s's do); docs.html's section on Tanner Bank says so. Open:
    the re-run at winter's end, and with it whether NW 10–12 and 14–17 s
    keep "from around" (their intervals hold the prediction).
    (Numbered 22 / items 43–45 on its branch; renumbered at the merge,
    where master had taken them.)

### Group 28: the update flash cut by the refresh's own redraws -- merged (PR #295, 2026-12-17; the follow-up, PR #296; branch claude/modest-gates-46hkuf)

50. **One refresh lands as one update, and its flash runs to the end**
    (owner's report and pick, 2026-12-17: "the blue flash ... appears
    glitchy depending on the window's state"; rule (a), what changed while
    away flashes on return). Each payload drew as it landed, six redraws a
    refresh, cutting the flash after a few frames (2 of 34 finished,
    Chromium). Now `refreshTick` fetches together and `landUpdate` draws
    once, waiting while hidden or under a finger; `writeCards` carries a
    running flash across any other redraw (36 of 36). app_surface.md
    "Refresh and redraw" has the measurements; `TestAnUpdateLandsOnce`.
    docs.html not touched. Open: the owner's look on the iPhone (WebKit
    not measured here), coming back to the page after a publish and with
    it open across one.
51. **A flash ends where it ends** (owner's report, 2026-12-18: the
    headline number on each break tab flashed again for some time after
    an update when switching tabs). With the Swell tray open, a switch
    shows a hidden pane, whose number started the flash anew while the
    card kept `.fresh`, up to a minute. `wireFlash` takes the class off
    when the card's fade ends and puts a part shown during the fade where
    it has got to. `test_a_flash_ends_where_it_ends`; app_surface.md
    "Refresh and redraw".
52. **The card spacing** (owner's call, 2026-12-18: preset A, "Evened",
    of the artifact "Nado Waves mock: spacing", wide layouts included) --
    done (PR #298, merged after Tests at the owner's word): 16 px from a
    card's edge to its first ink, 17.5
    from its last; 18.5 title to headline and headline to box; 17.5 between
    boxes and either side of a rule; 12 inside a box. Measured to words and
    edges (the countdown ring, sparkline and signal mark left out); the Wind
    and Tide reading's margins scale with its size. Within 0.25 px at 390
    (1x and 3x) and 0.5 at 320-1280 in Chromium; `TestTheCardSpacing`;
    app_surface.md "The card spacing". Open: the owner's look on the iPhone
    (WebKit unmeasured), and the mock still counts the marks the page now
    leaves out, so its "today" labels read the old way.

### Group 29: the Offshore box's line in plain sentences, and a mark for the quiet line -- merged (PR #299, 2026-12-19, after Tests at the owner's word; the wrap fix merged without a PR, owner's word; branch claude/clever-rubin-fbzje0)

53. **When a swell is due, in one plain sentence** (owner's request and
    picks, 2026-12-19, three rounds of the claude.ai mock "Nado Waves
    mock: Offshore box in plain sentences"): "At Point Loma South around
    8:49 PM and at the beach around 9:17 PM–9:34 PM.", the arrows gone;
    the beach's clock times the buoy's plus the rays' legs; NW's "from
    around" the buoy's alone; "6:43 AM–7:00 AM tomorrow" by the reader's
    clock (`offAt`, `offSpan`); each line filled before it wraps (item
    55). app_surface.md "The Offshore box (LIVE, phone)".
54. **The quiet line's mark** (owner's pick, A of four mocked): "No W or
    NW swell rising." with the swell mark at rest, upright, arcs faded
    (`QUIET_SIGNAL`); the stale line none (owner's call). app_surface.md
    "The Offshore box's status".
55. **The line fills before it wraps** (owner's report, 2026-12-19: it
    broke at "beach" / "around", read as the break taken out): PR #299
    held the two clocks and "around" as one, which broke early at
    320-375 px. Now only a clock and its AM / PM hold together
    (app_surface.md, "No forced break"). docs.html's Offshore box and
    Tanner Bank paragraphs now say the sentence, the clock times,
    "tomorrow", NW's "from around" at the buoy, and the quiet line with
    its mark (docs_wording.md regenerated). Open: the owner's look on
    the iPhone.

### Group 30: an alert issued for later, in the open Briefing only -- merged without a PR (owner's word, 2026-12-19, after Tests passed on PR #301; branch claude/gallant-johnson-z69eoj)

56. **The line's triangle only while an alert is in force; one issued for
    later under a clock** (owner's request and pick, 2026-12-19: C of four
    in the claude.ai mock "Nado Waves mock: alerts issued, not yet in
    force", the clock in the triangle's ink, white at night). "new alert"
    kept and the Forecast tab untouched (owner's calls). briefing.md "An
    alert issued for later: in the open Briefing only, under a clock".
    docs.html's `#briefing-alerts` adds "One issued but not yet in force
    shows only in the open Briefing, under a clock, saying when it starts."
    (owner's yes, same day). Open: the owner's look on the iPhone.

### Group 31: Collect beach inputs red on every run, NDBC revisions past 100 MB -- merged without a PR (owner's word, 2026-12-19, after Tests failed only on the briefing test already red on master; branch claude/relaxed-albattani-ywbmg6)

57. **The NDBC revisions log logged every sighting of a blank, not the
    blanking** (2026-12-19; infrastructure.md "NDBC's revisions are logged
    once per transition"). From about 13:05Z, every push was refused:
    `data/revisions/46047.csv` was 100.01 MB, over GitHub's file limit, so
    nothing new reached the site. `collector.archive` now reads the log's
    newest row per cell and logs a withdrawal once, and a value's return;
    46047, 46086 and 46232's logs collapsed to their first sightings
    (2,010,081 to 3,957 rows; 1,358,963 to 3,275). The first collection on
    the fix (16:05Z) pushed and published: 46047's log +0 rows, 46086's +5,
    each a real revision (against about 700 repeats a run before).
    `test_briefing.py::test_every_kept_update_names_its_changes_and_none_is_unexplained_since_the_wording_settled`
    is red on master since the 15:57Z daily run: the record's update at
    2026-12-19T12:28Z is a `.other`. Not this item's; not looked into.
    **Open:**
    - collect.yml's own stations' logs (46001, 46005, 46006, 46059, 51002,
      51101; under 0.7 MB each) still hold their old repeats. Harmless to
      the fix (it reads the newest row), not collapsed: another writer's
      files, owner's call.
    - Why NDBC blanks: 46047 at 2026-12-19T06:50Z lost wdir, wspd, gst,
      dpd, atmp and dewp one run after first publication, while wvht, apd,
      mwd, pres and wtmp stayed. That looks like a second row for the same
      timestamp, which `parse_realtime2` would resolve to the file's later
      (older) line, not like a withdrawal. Unchecked: ndbc.noaa.gov is not
      reachable from a session, so read a raw realtime2 file on Actions.
    - The rebase loop in collect-beach-inputs.yml's push: a conflicting
      rebase leaves HEAD at the remote tip, so the next `git push` "succeeds"
      with nothing and the run goes green without publishing. Seen in code,
      not in a run. (Seen in two runs on 2026-12-24 and fixed: item 80.)

### Group 32: the swell headline's top to the nearest foot, a "+" when rounded down -- branch claude/sleepy-ramanujan-v4i6u6

58. **"4–6+ ft", not "4–7", over a biggest card of 6.1** (owner's proposal
    and call, 2026-12-19; briefing.md "The headline's top to the nearest
    foot, a "+" when rounded down") -- built on both tabs' Swell headlines
    and the week strip's cells, with the Briefing's change reader taught
    the "+" (it read "4–6+" as no range: "buoy dark"), the cells' words at
    one size the strip's widest sets (`fitWeek`: a "+" in metric had
    overlapped cells on a tablet's row, 700–940 px), and docs.html's
    `#briefing-swell` and `#time-week` saying so (owner's yes). Open: the
    owner's look on the iPhone and an iPad; a one-off "surf down" at the
    first update after the merge if the top then stands 0.1–0.4 ft over a
    whole foot (the kept words ceiled, the new ones not).
59. **Alerts in force longest first, through every reissue** (owner's
    question and call, 2026-12-19, after NWS's 12:23Z reissue put the
    Coastal Flood Advisory above the High Surf Advisory; briefing.md
    "Alerts in force longest first, through every reissue") -- built,
    both tabs (`alerts.segments`' `since_utc`, `in_force`, `fcAlerts`),
    with a pure reorder named `alert.order`, kept and never said, which
    turned the record test green again (red on master from that update).
60. **The range's "+" on its dash's line** (owner's report, 2026-12-19:
    "a pixel low"; briefing.md, the headline's "+" section, last bullet)
    -- built and merged to master without a PR (owner's call): `plusTop`,
    `.plus` raised 0.015 em by a transform; in Chromium every "+" now on
    the device-pixel row nearest the dash's middle (3x headline 1.26 low
    → 0.26 low). Superseded by item 61.
61. **The range's dash and "+" on the figures' centre, spaced by a table**
    (owner's report, 2026-12-19, on the iPhone: both "a bit low", the dash
    "too close to the 6"; briefing.md, the headline's "+" section, last
    bullet) -- built and merged to master without a PR (owner's call,
    2026-12-20, as for item 60): `rangeDrawn` and `DASH_GAP`, the dash
    raised 0.0725 em and the "+" 0.0875 em, the space beside each set by
    the digit next to it (the owner's pick, option C of a mock on the
    iPhone, 0.01 em more after a 2). The span hypothesis was falsified on
    the phone: Safari keeps only 40 of Archivo's 80 units in plain "4–6".
    Then (owner's request, 2026-12-20, same branch) every dashed number on
    the page through `dashed` and every minus and sign through `SIGN`,
    `drawSigns` and, in SVG, `svgSigned`: the Offshore lines, Buoys, rose,
    readouts, notes, swell window, tide, fill caption, chart axes. Letters
    in a span spaced by the same rule. Chromium: all within 1 device px
    at 3x, layout unchanged.
    Open: the owner's look on the iPhone (WebKit unmeasured).

### Group 33: the card spacing, round two -- merged without a PR (owner's word, 2026-12-20, after Tests passed on the branch; branch claude/inspiring-maxwell-pvm1yq)

62. **The owner's spacing settings** (owner's call, 2026-12-20, from the
    claude.ai artifact "Nado Waves mock: spacing", rebuilt that morning on
    the live page, wide layouts included) -- built: 16.5 to a card's foot,
    22 title to headline, 20 headline to box, 14 box to box, 14 inside a
    box and its sides 12, the Briefing 14 above a rule and 20 below it
    (app_surface.md "The card spacing, round two"; `TestTheCardSpacing`).
    The mock now measures as the page does (ring, sparklines, signal mark
    and the map's labels left out; the wide Briefing's side-by-side blocks
    and the break columns read right). Open: the owner's look on the
    iPhone (WebKit unmeasured). **The stack layout's two Briefing rules
    take 14 / 20 too** (owner's yes, 2026-12-22, same branch), and the
    mock is rebuilt on the finished page the same day.
    **A box's title to its first line and its foot at 15** (owner's
    settings, 2026-12-22, same branch, merged without a PR; app_surface.md,
    same section), the mock rebuilt after it. Open: whether the shore box's
    break name to its first line (14, group 35) follows to 15.

### Group 34: the Briefing's sun, one sentence -- branch claude/blissful-mendel-r62smd

63. **The sun strip gone; the next sunrise or sunset as a sentence**
    (owner's request, 2026-12-20) -- built: "Sunrise is at 6:46 AM, in
    8 h 23 min." after sunset, "Sunset is at 4:47 PM, in 3 h 12 min,
    setting behind Point Loma, 1 min earlier at North." after sunrise, by
    the reader's clock; the icon 16 px on the first line as the Tide and
    wind-pattern boxes hang theirs; one tap. briefing.md "The sun: one
    sentence, the next of the two"; `TestTheSunSeason`; docs.html's sun
    lines. Open: the owner's look on an iPhone (WebKit unmeasured); the
    icon stays in ink where those boxes' marks are grey (not asked).

### Group 35: the Wind card's shore box, refined -- merged without a PR (owner's word, 2026-12-20, after Tests passed on the branch; branch claude/sharp-babbage-9ikiyq)

64. **"Light" on its own line, and 14 under the break's name** (owner's
    requests, 2026-12-20) -- built: a light wind's side always breaks
    after "Light", so the three roses stay in line (light is one speed for
    all three breaks on either tab); `.shore-name` 6 px under it, the
    name's ink 14.00 over the side's at 390 px. tide_wind_sun.md "The
    shore box: "Light" on its own line, 14 under the name". Open: the
    owner's look on an iPhone (WebKit unmeasured).

### Group 36: the Phase box on the Tide card, both tabs -- item 65 merged (PR #306, 2026-12-21); item 66 on branch claude/inspiring-franklin-5ro1nc

65. **The Phase box under the Today box** (owner's design and calls,
    2026-12-21, from the mock "Nado Waves mock: Phase box on the Tide
    card") -- built: the Pattern box's frame and type, "Predicted |
    Astronomical", the Forecast fold's Today paragraph split into the line
    (the phase) and the fold (the rest), a mark of the swings, the open
    state kept as Pattern's. tide_wind_sun.md "The Phase box on LIVE";
    `TestThePhaseBox`; docs.html's tide phase and next-turn paragraphs.
    Open: the owner's look on an iPhone (WebKit unmeasured). CLAUDE.md's
    rule reworded to "The LIVE tab's modelled things, the day's tide … and
    its phase" (owner's yes, same day).
66. **The Phase box on Forecast, replacing the fold** (owner's request
    and calls, 2026-12-21) -- built: under the 24 hr box, "Astronomical"
    alone, the line the phase, the fold the Moon's sentence then the next
    spring or neap and the one after, each heading folded into its first
    words, no dots ("In late December, neaps at last quarter moon (Dec 30)
    …"); one open state for both tabs. The fold, its state, styles and
    `SHOW_LIVE_PHASE` gone; docs/tide_phase_wording.md regenerated with its
    formula rewritten; docs.html's tide phase section. Open: the owner's
    look on an iPhone (WebKit unmeasured).
67. **The Phase box's fold, refined** (owner's requests, 2026-12-21) --
    built: paragraphs 6 px further apart; "an 8.9 ft swing"; "on Dec 23"
    and "than Dec 23's" / "today's" for "that day" and "this week" / "that
    week". tide_wind_sun.md "The Phase box", its follow-up bullet.

### Group 37: the sea breeze to sunset, behind a front, the land breeze's morning -- items 68 and 69 merged (PR #312, notes PR #52, 2026-12-22); item 70 (PR #313); item 71 (PR #314); item 72 on branch claude/eager-turing-mwbbze

68. **"Sea breeze" ends at sunset** (owner's yes, 2026-12-22) -- built:
    `classify`, docs.html's rule line, the regime report re-run.
    tide_wind_sun.md "The sea breeze ends at sunset, and behind a front".
69. **"Behind a front"** -- measured, passed its test, built the same day
    on the owner's calls on round 11 (symbol A; NWS silent, say nothing;
    the words as drawn). Open: the owner's look on an iPhone (WebKit
    unmeasured). Same section; notes
    `evidence/2026-12-22-regime-behind-front/`; the mock is the claude.ai
    artifact "Nado Waves mock: the wind-pattern box", round 11 at the top.
    **Owner's call, same day:** no NWS front line when the box calls no
    front; NWS on LIVE confirms, it does not forecast.

70. **The land breeze's sentence after sunrise** (owner's report and yes,
    2026-12-22) -- built, merged (PR #313): "Morning, and a light wind off the land." from
    sunrise to the rule's 10 AM end. tide_wind_sun.md, that title.
71. **The sea breeze runs an hour past sunset** (owner's question and yes,
    2026-12-22; supersedes 68's end at sunset) -- built, merged (PR #314): "Evening, and the
    wind is still off the sea." from sunset to sunset + 1 h.
    tide_wind_sun.md, that title.
72. **A sea wind offshore at the breaks, and a variable wind** (owner's yes
    on mock round 13, 2026-12-22) -- built, merged (PR #315): a second
    sentence naming the breaks it is offshore at; VRB is "No pattern
    called", not Calm. tide_wind_sun.md, that title. A Santa Ana's strength
    sentence says "variable" too, on branch claude/eager-turing-mwbbze.

### Carryover prompts

Each assumes a fresh session; add "Confirm each item before building. PR,
wait for Tests, don't merge." to each.

- Item 27, first (diagnosis; the strongest model, high effort, because
  the stage responsible is unknown and each next test has to be chosen
  from the last one's result, not just run): "Repo ptrrdrck/nado-waves;
  attach ptrrdrck/nado-waves-notes and read BRIEFING §56, §57 and §58,
  chain.md from 'The transfer tables stop at 5 m' to 'Bottom friction is
  Madsen's', docs/nearshore_test.md's first two tables, and
  docs/handoff.md items 24d and 27. Task: item 27 a-d in order, report
  only. The owner saw the headline high on big westerly days (17 Nov);
  Imperial Beach clears deep water to 21 m on open shelf, so find which
  Coronado-only stage makes the excess. Propose each step's measurement
  before running it."
- Group 8, item 32 (Opus, high effort: careful, not open design -- the
  design is settled in the mock, but a console-only renderer in a page of
  ~11,000 lines must be proven not to reach the phone or the stack):
  "Repo ptrrdrck/nado-waves; branch from master.
  Read CLAUDE.md's 'Working with the owner' and app sections, then
  app_surface.md 'The console on one screen (in progress)', 'The Swell
  card's tabs box and tray' and 'The swell headline and Offshore box on a
  wide screen', and docs/handoff.md Group 8. Task: build item 32, the
  console's Swell card, as the mock 'Nado Waves Console Mock' version 3
  shows it. First ask me about the proposed CSS architecture. Before each change say which layouts it reaches; prove
  the phone untouched with Group 8's layout dumps. Don't merge or open a PR
  until I say."
- Group 21, item 41, in order. First, step 1 (DONE 2026-12-06; kept for
  the record) (Opus 5.5, high effort:
  careful, a page-wide refactor whose design is settled and whose proof
  is mechanical): "Repo ptrrdrck/nado-waves; work on branch
  claude/horizontal-tab-slide-vd5a75 (fetch it). Attach
  ptrrdrck/nado-waves-notes. Read CLAUDE.md, app_surface.md ('Build
  order 6', 'Every fold slides', 'Refresh and redraw') and
  docs/handoff.md item 41 in full. Task: step 1 of 2, NO visible change:
  make drawPage draw both chains at once, each into its own page (ids
  per page or queries scoped to the page; handlers reading their chain
  from the page the event came from, never MODE; each chain's state
  kept apart), the tab in view shown exactly as today. Measured start:
  26 ids read 71 times, 57 document-wide queries, 29 ids in rendered
  HTML, 29 reads of MODE, nine window-scroll calls and holdPlace, one
  MapLibre map per break carried to its new drawing. Before code: list
  every one-page assumption with its fix, and measure the maps (one per
  break per tab vs one carried: memory, WebGL contexts) and put that
  choice to me. Prove no change: a layout dump of every element at
  320-1366 px, both tabs, folds open and shut, equal to master's, and
  pixels equal at 320-414. tests/test_app_surface.py pins source
  strings (`$("conditions")...`, `$("panel").hidden`): move each pin to
  the new form keeping its intent, never delete one to get green. Push
  to the branch; no PR."
- Then step 2 (DONE and merged 2026-12-07; kept for the record) (Opus 5.5, high effort: careful, with WebKit-only
  behaviour judged on the owner's iPhone): "Repo ptrrdrck/nado-waves,
  branch claude/horizontal-tab-slide-vd5a75 (step 1 done). Attach
  ptrrdrck/nado-waves-notes and ptrrdrck/nado-waves-forecast (push to
  its lab/ only). Read docs/handoff.md item 41 in full, app_surface.md
  as step 1 did, and the forecast repo's lab/pager.html (the reference:
  docFit, docSwap, the eased tab tap). Task: step 2, the pager, by item
  41's decisions: the native pager on phone, tablet and stack; the
  document scrolls, each tab at its own place; the tab bar fixed on top
  with its highlight following the pages; a tap on the 240 ms ease,
  turned back mid-run; a swipe from anywhere, the map's one finger
  included; reduced motion lands a tap at once; the trackpad on the
  stack. Measure in Playwright: positions per frame across taps,
  reversals and swipes, 0 px at the landing swap, no leftovers; one
  screenshot at the end. Then the mock on the site's lab/ (wrap(repoint)
  with <base href='../'>; confirm with me before pushing it) and iterate
  with me on my iPhone. Then app_surface.md's section (decisions and
  measurements), docs.html if it describes the tabs, tests, the Tests
  workflow; ask me before a PR; delete lab/ when done."
- Item 41's follow-up, once the owner has a screenshot (Opus 5.5, high
  effort: an iPhone-only bug to diagnose before any fix): "Repo
  ptrrdrck/nado-waves from master. Attach ptrrdrck/nado-waves-forecast
  (push to its lab/ only). Read docs/handoff.md item 41 ('Round 5') and
  app_surface.md's pager section. Task: elements not drawn on the first
  load until a touch, on my iPhone; my screenshot taken before the first
  touch: [attach]. Build a lab diagnostic first and confirm the cause
  with me before changing code; measure in Playwright (WebKit at
  /opt/pw-webkit and Chromium); one screenshot at the end. Ask before a
  PR."
- Group 2: "Repo ptrrdrck/nado-waves; attach ptrrdrck/nado-waves-notes.
  Group 2 of docs/handoff.md (items 4 and 3), geometry and ray diagnosis.
  Read the design docs and BRIEFING sections it names first. Report the
  cause and the truth before changing anything."
### Working efficiently

- Read only the design doc and BRIEFING sections a group names.
- Mock design calls (9) before building.
- iPhone-only bugs get a diagnostic page before any code changes.
- Measure rendering; one screenshot at the end. `app/forecast.html` is
  ~10,500 lines: grep it, never read it whole.

### Group 24: wind regimes, classified and scored -- collectors, report, staleness and the label fix merged (PR #283, 2026-12-12); the "now" label fixed, the tiers refitted and the classifier on the tiers (claude/hopeful-archimedes-hyv1u2); the box open

(Numbered 22 / item 43 on its branch; renumbered at the merge, where master had taken both.)

44. **Classify the wind by the pattern driving it** (owner's question,
    2026-12-02; go-ahead with collectors, the eddy's included, 2026-12-10):
    built as a report that never edits, nothing on the page.
    `forecast/windregime.py` -> `docs/wind_regime.md`; BRIEFING §65;
    tide_wind_sun.md "Wind regimes". Collectors: `collector.metarhistory`
    (IEM METAR history, 2021 onward, seven stations -> data/wind/history/),
    `collector.afd` and `collector.vtecwind` (NWS San Diego's discussions and
    wind/Red Flag warnings via IEM -> data/regime/), and the six regional
    stations plus both labels in collect-beach-inputs.yml.
    **Result:** Santa Ana by the SAN-TPH / SAN-DAG gradient is classifiable
    (every San Diego coast/valley Santa Ana warning day called, 58/58 train,
    26/26 test; strength is the confidence); at KNZY it is mostly not an
    offshore wind (19% of its hours). Pre-frontal and eddy agree weakly; the
    eddy could not be fitted. Trade winds: not a regime here.
    **The owner's calls, 2026-12-11** (tide_wind_sun.md "Wind regimes"):
    a box on the LIVE Wind card (the shore line and the rose move into it);
    Santa Ana in two tiers, pre-frontal, tropical and KNZY's own classes
    shown, the eddy not; the box says when the call and NWS's words part;
    the tiers fitted to the discussions' "offshore flow" and "Santa Ana",
    each line where NWS uses the word more often than not (about -5 and
    -8 hPa SAN-TPH on 2021-23), not F1;
    the staleness alert watches the stations and the discussions (done);
    the collectors and report PR'd now, the tiers and the box after.
    **First run (2026-12-11, a `skip_commit` dispatch on the branch, run
    48752537837):** both steps green; each station 11-12 reports, the
    discussions 19 fetched / 5 new, the warnings 43 (2025) and 38 (2026)
    events, no errors. The real forward collection starts at the merge:
    repository_dispatch runs master.
    **Label fix (2026-12-11, in PR #283 before merge, owner's call):** the
    zone "Santa Ana Mountains and Foothills" counted as NWS naming a Santa
    Ana (30% of the discussions' days; 21 of 23 warnings); struck, report
    regenerated, §65 corrected. The threshold and 58/58 held.
    **Two tiers, measured (branch claude/hopeful-archimedes-hyv1u2, report
    only):** Santa Ana at SAN-TPH -8 / SAN-DAG -3, NWS names it on 79% / 66%
    of its days; offshore flow at -5 / -1, NWS names something offshore on
    60% / 49% (short of a majority on the test years). tide_wind_sun.md
    "The two tiers, measured".
    **The 49% looked at, and the box proposed (2026-12-12, same branch,
    docs only; mock: the claude.ai artifact "Nado Waves mock: the
    wind-pattern box"):** the pooled six-year fit puts every line where the
    train years did; the drop is the -5 to -6 hPa band year to year. But
    the "now" filter passes NWS's forecast sentences, and a crude check
    says they make most of the "NWS names one the measurements don't show"
    days and half the lower tier's agreement. tide_wind_sun.md "The lower
    tier's 49%, looked at" and "The box, proposed".
    **Owner's calls (2026-12-13; tide_wind_sun.md "The owner's calls on
    the proposal, and round 2"):** fix the label first; NWS inside the box,
    its word only; score "front or southerly"; eddy / post-frontal read as
    the next rule. Round 2 of the mock: breaks in their own row, no rose,
    the gradient as two desert gauges.
    Units: the reader's setting (owner's call, 2026-12-24; hPa in every
    setting before).
    **The "now" label fixed, tiers refitted (2026-12-13, same branch,
    report only; tide_wind_sun.md "The 'now' label fixed, and the tiers
    refitted"; BRIEFING §65; evidence in the notes'
    `evidence/2026-12-13-regime-now-label/`):** `windregime.about_now`
    replaces `PRESENT` (nearest time expression to the class word, bullets
    read apart, the day's own weekday not "today", hedged "continue" not
    now) and `names_wind` strikes more places and flow aloft. Days NWS names
    Santa Ana or offshore now, on 40 held-out hand-read days: precision 94%,
    recall 95% (old rule 87% / 95%). Lines on 2021-23: Santa Ana -8 / -3
    (unchanged), offshore flow -5 / -2 (was -5 / -1); the lower tier's
    test-year agreement 45% (was 49%). Pre-frontal against front or
    southerly: 90% / 84% of its days named, 14% / 16% of the named days
    called.
    **The owner's calls (2026-12-13; tide_wind_sun.md "The owner's calls
    on the refit"):** (a) both tiers kept at -8 / -3 and -5 / -2; no
    "measured, not named" parting for the offshore-flow tier alone (the
    Santa Ana tier keeps it: 3 / 5 days a year); (b) pre-frontal against
    "front or southerly", measured -> named only; (c) the classifier's
    offshore classes are the tiers (`santa_ana`, `offshore_flow`), its F1
    threshold retired.
    **Styles, rounds 3-4, and the build (2026-12-13; tide_wind_sun.md
    "Rounds 3 and 4" and "The box, built"):** the shore direction in its
    own untitled box above the Pattern box, on both tabs, the rose gone from
    both; the Pattern box on LIVE (`windregime.box` -> now.json
    `wind_regime`); docs.html "The Pattern box" with the agreement figures.
    **The owner's calls on the build (2026-12-13; tide_wind_sun.md "The
    owner's calls on the build"):** (1) "Says Santa Ana; issued before the
    gradient eased" kept as worded; (2) the Wind and Tide headlines not
    grown, not at this time. Closed.
    **Rounds 5-8, built (2026-12-15; tide_wind_sun.md "Rounds 5–8, and
    the build"; mock rounds 5-8):** the gust on the headline's line; a
    compact rose (A) under each break's side, both tabs; "—" for calm or
    variable and capitalised sides; the warning under the Briefing's
    triangle; the Pattern box as class, why, evidence (gauges gone), and
    for the two offshore classes a strength sentence from two signs at
    KNZY (`windregime.signs`; Santa Ana both / one / neither 7% / 44% /
    49%, offshore flow 1% / 38% / 61%, BRIEFING §65 addendum).
    **Holding the offshore class over (2026-12-16; tide_wind_sun.md
    "Holding the offshore class over"; BRIEFING §65 addendum; notes
    `evidence/2026-12-16-regime-hold/`):** measured on the owner's request
    after 15 Dec 6 PM read "No pattern called"; killed by its predeclared
    test (held hours as NWS-backed as the hours left alone, not as the
    tier). Nothing built. Still the owner's: a word for a light
    offshore-direction wind from 10 AM to 8 PM, or "other" as it is.
    **The light offshore wind in daytime hours (2026-12-16; tide_wind_sun.md
    "The light offshore wind in daytime hours, measured"; BRIEFING §65
    addendum; notes `evidence/2026-12-16-regime-day-offshore/`):** a wind,
    not noise, not offshore flow to NWS; mostly the land breeze cut by the
    clock (10-11 AM in winter, and sunset to 8 PM, where it blows at the
    land breeze's rate); the predeclared "land breeze from sunset" fails
    its share clause. 88-89% of "other" is SSE-S (131-179°). Nothing built.
    Still the owner's: the land breeze bounded by the sun at both ends as
    its own measurement, and the SSE gap.
    **The land breeze bounded by the sun (2026-12-16; tide_wind_sun.md
    "The land breeze bounded by the sun, measured"; BRIEFING §65 addendum;
    notes `evidence/2026-12-16-regime-land-breeze-sun/`):** the evening
    start follows the sun (sunset + 1 h), the morning end not shown (stays
    10 AM). Candidate for the owner, not built: `land_breeze` from sunset
    + 1 h to 10 AM, adding 9-10 winter-evening hours a year.
    **The south-southeast gap (2026-12-16; tide_wind_sun.md "The
    south-southeast gap, read"; BRIEFING §65 addendum; notes
    `evidence/2026-12-16-regime-sse-gap/`):** 88-89% of "other", no pattern
    hiding in it: the onshore sector's edge 35-40%, the eddy rule's hours
    22%, the wind turning 10-12%. Nothing built. Open: the onshore sector
    below 180° as its own measurement; the land breeze from sunset + 1 h
    awaits the owner's call.
    **The onshore sector's lower bound (2026-12-17; tide_wind_sun.md "The
    onshore sector's lower bound, measured"; BRIEFING §65 addendum; notes
    `evidence/2026-12-17-regime-onshore-bound/`):** not shown, stays at
    180: outside the tiers the dew point does not tell the onshore core's
    air from the offshore core's (2-8 points, bar 20). The owner then
    picked a ceiling-based bound scored forward: matched by month the
    ceiling separates the cores no better (5 / 2 points at night), so
    there is nothing to place or score; the first "looks like the sea's
    air" reading was the season, corrected. What it shows: 150-190 is one
    southerly band with low cloud, on both sides of 180. Nothing built.
    **Built 2026-12-17** (the land breeze from sunset + 1 h, PR open;
    tide_wind_sun.md "The land breeze bounded by the sun"). Still the owner's: whether the 150-190 low-cloud band is worth
    its own predeclared measurement (likely the eddy's air), or the gap
    stays "other".
    **The southerly band with low cloud (2026-12-17; tide_wind_sun.md "The
    southerly band with low cloud, read"; BRIEFING §65 addendum; notes
    `evidence/2026-12-17-regime-southerly-band/`):** KNZY's own southerly,
    not the eddy's air: at night the band's low cloud is +17 / +22 points
    over its months without the coast's southerly (bar 10). The eddy is a
    part (its rule's hours a third; NWS names an eddy in 20-31%). 313-328
    night hours a year, half "other". Nothing built. **Owner's call,
    2026-12-17: the band stays "other"** (no class or evidence line;
    nothing outside KNZY's report would check it). Closed. Still the
    owner's: the land breeze from sunset + 1 h (the build, Sonnet,
    default effort).
    **Round 9 of the mock (2026-12-19; the claude.ai artifact "Nado Waves
    mock: the wind-pattern box", round 9 at the top; nothing built):** the
    owner's notes on the built box: a 16 px symbol for each class, the
    Offshore signal's size and grey, three sets (A the cause, B one coast,
    C weather-map marks; C recommended, since for the offshore pair it draws
    the pressure difference, not a wind North Island mostly lacks); the box
    shut by default to its class line, the why, evidence and NWS inside
    the fold; NWS as a plain sentence naming "NWS San Diego's latest Area
    Forecast Discussion" with its time, no rule, pills or marks, drawn
    after the evidence (A) or in the why (B, recommended). Every card
    re-run through `windregime.box` with the history; Dec 15 6 PM added as
    the real "issued before the easing" hour. Waiting on the owner's six
    questions (set, placement, wording incl. the confirmed "issued before
    the gradient eased", the warning line, fold memory, indent). At the
    build: `TestThePatternBox`'s NWS vocabulary and docs.html's "The
    Pattern box" change too.
    **Owner's calls on round 9 (2026-12-19):** set C, each symbol optically
    centred on its line; NWS's sentence after the evidence (A, not the
    recommended B); the wording as drawn ("came out before the desert's
    air pressure eased"); the warning outside the fold; the fold
    remembered through the visit (sessionStorage, one state for every
    hour); the words in the text column, 24 px in. The box's foot looked
    tight to the owner: follow the card-spacing rules (app_surface.md).
    **Round 10 (same day, at the mock's top; nothing built):** each
    symbol's painted ink middle (measured drawn alone at 32x, caps and
    fills included; getBBox missed the pre-frontal's fills by 0.34 px) on
    the class name's cap middle, the drop 0.4 px over as an optical call;
    12 px from the last line to the foot shut or open, a one-line warning's
    triangle counted as the last mark (it reserves its own room, so a
    wrapped warning ends on its words), 17.5 either side of the rule; the
    title gap left as built. On all 16 hours at 288 and 358 every foot and
    rule gap is within 0.02 px of its rule. Round 9 had been uneven, not
    uniformly tight: the triangle 10.7 off the foot, the last lines 13.1 to
    15.4. **Owner's answers (same day): the symbols read centred, the foot
    reads right; build it** (patternBox, `TestThePatternBox` and
    `TestTheCardSpacing`'s pins, docs.html's "The Pattern box"), in a
    fresh session (Opus 5.5, default effort).
    **Round 10, built (2026-12-19, claude/loving-einstein-dpwp64;
    tide_wind_sun.md "Rounds 9 and 10, and the build"):** set C's symbols
    and offsets, the fold (shut by default, the page's caret, one state
    kept in sessionStorage), NWS's sentence after the evidence, the warning
    outside the fold, the ROUND 10 spacing. Measured in the built page at
    320-1280 px, 17 hours shut and open: foot 11.98-12.02, the rule 17.50
    both sides, every symbol's ink middle within 0.06 px of the cap middle
    (the drop 0.41 over by design). Not yet seen on the owner's iPhone.
    **The fold in the Offshore sentence's type (2026-12-20, owner's
    request; tide_wind_sun.md, same title):** the why, evidence and NWS
    sentences at `.off-due`'s 14.5 px soft on the page's line; the class
    line 13.5 over the first sentence, as an Offshore swell line over its
    sentence; 13.5 between sentences; foot and rule kept. With it, a
    number's sign no longer parts from its number anywhere (`.sign` raised
    by position, not a box; briefing.md's "+" section). Both on master.
    Open: the owner's look on an iPhone (WebKit).
    **Open:** a better eddy label (sounding or profiler) and pre-frontal one.

### Group 38: the Charts card for research, and San Diego time -- built, no PR yet; branch claude/stoic-archimedes-4ad5xw (holds claude/sleepy-noether-1klqwi)

Owner's requests, 2026-12-21 and -23: "All" is the whole archive on every
chart; Shore direction keeps seasons through a range menu of its own, built as
a shared piece; the charts' clock is San Diego's.

73. **The Charts lab** -- ported into the app, both tabs (2026-12-23, the
    owner's go-ahead on the list below); not merged, no PR until the owner asks.
    How it works now: app_surface.md, "The charts' whole archive". The mock's
    patches no longer apply to the page, which has moved on from them.
    **Faults the port turned up, all fixed on the page and not in the mock:**
    an hour no forecast had covered would have been filled from the newest run;
    the ensemble's past hours could read a run's own first hours back; a page
    left open two days drew hours as missing that were not (the archives were
    fetched once); up to a few observed hours were lost where `measured.json`'s
    48 h meet the archive; the Standouts caret hopped half a pixel as it
    turned. In the builder, the tide's departure was scaled to the coast twice
    (12 mm). **Checked:** every drawn value, long period and standout against a
    separate reading of the raw logs, none wrong; every chart's strip, scrub
    and pinch at every range at full and 4x slowed speed (the figures are in
    app_surface.md). **Open:** the owner's look on an iPhone, never tried on
    one: the strip's knobs, a sideways scrub that drifts up or down
    (`ownTouch`), and the first swipe between tabs with charts open.
    **The mock, as it was** (`mocks/charts_lab/`, and the claude.ai artifact
    "Charts Lab"): `windtide_all.json` (KNZY's
    wind from 2021 out of `data/wind/history/`, the gauge's tide from
    2026-09-17; 742 KB, 87 KB gzipped), fetched only when a chart or range
    reaches past the 31 days; `Ranges`, the shared range piece, knowing only a
    dataset's coverage (per San Diego month, days held at each hour of the
    day), on Shore direction alone; `CoastTime`, San Diego time with PST or PDT
    after a time for a reader elsewhere; dense dots drawn as one path (six
    years of wind took a redraw 1.5 s, now 0.08 s). Every range's day count
    matched a separate count from the METAR rows. Then the owner's
    picks for exploring (2026-12-23), in `patch_explore.py`, on both tabs.
    **Long views**: past 3.2 hours a pixel, each San Diego day, week or month
    is a band from its lowest to its highest hour and a line at its median; a
    period with nothing is a gap, one short of hours says how many; gusts keep
    the strongest, directions become shaded cells. **Standouts**: the five
    biggest peaks in the dates on screen, one row a storm (no higher hour
    within a seventh of the window, 6 to 72 h), tap to go there, Back to
    return. **Overview strip**: the whole archive under each chart, the dates
    boxed; drag, pull a handle or tap. Rebuilt the same day (owner: glitchy,
    "basically unusable"): the first one redrew the chart at every move, went
    into the pager's swipe mode, and had no handles on a range under 36 units,
    so pulling an edge of a week of wind slid it. Now the box follows the
    finger every frame and the chart is drawn as often as the device can. Its
    edges are the dates shown, exactly (owner: a box held wider than its
    dates, with the true ones marked inside, was confusing and hid the data);
    what a finger holds hangs under the strip, a knob to each edge, spread
    apart when the edges are close. The knobs change the range, the strip
    moves it. The scale only grows until the finger lifts;
    `touch-action: none`, and the pager's touch handlers skip it. In Chromium
    a drag runs 60 frames a second, longest pause 19 ms (was 78). **Scrubbing** a chart (owner: glitchy
    the same way) moves the hour's line and readout and never rebuilds them:
    an element added inside a chart restyles the whole page through its
    `:has()` rules (18.6 ms on a 4x slowed phone, 0.8 without). 54 to 57 of
    58 frames there, 29 to 33 before; letting go no longer rebuilds the page.
    A sideways scrub is kept from iOS's page scroll (`ownTouch`, untested on
    one). It covers both tabs' charts. Two of these
    fixes reach past the charts and port with it: the four `MutationObserver`
    refits skip changes inside `.chart-body` (29 ms of every chart redraw on a
    4x slowed phone, plain scrubbing too), and `timeTicks` steps by days, not
    all 52,000 hours. The mock's foot says how the last drag ran, for the
    owner's iPhone. It asks for the archive as the chart is
    drawn, so an open Charts card always fetches it: 87 KB gzipped for wind and
    tide, 59 for the swell's. With it, 1D/7D/1M keep the
    reader's place and Latest goes to the newest hour. Every period and every
    standout matched a separate count from the payloads. Seen in Chromium
    only, never on an iPhone. Shore direction's highlight is drawn over the
    columns beside it (its right edge was under the next one's outline; the
    app has the same fault, fixed by the port). Height's grey weeks before
    mid-September are a buoy outage (owner): they stay a gap. Not picked yet: find days, how unusual, compare
    two ranges, linked charts, event marks. Next: the owner's review, then the
    port (`forecast/windtide.py`,
    `publish.py`, the page, tests, docs.html, app_surface.md). The port adds
    a payload: the history file ends 2026-12-09, the live one carries on.
    **The Forecast tab's history** (owner, 2026-12-23: "a longer historical
    forecast vs measured experience", approved in this order), in
    `patch_past.py`, with the strip, long views and standouts above. Forecast +
    Observed, North vs. South, Swell trains and Tide go back to 2026-09-26, the
    forecast log's first day; Wind to Sep 30, the first local forecast it holds;
    Ensemble to January 2023. **How far ahead** (Latest, 1, 3 or 5 days) on
    Forecast + Observed, North vs. South and Ensemble: the newest forecast made
    at least that long before each hour, so the line stops that far past now.
    It opens on Latest. Ranges gain 1M. As shown then, from `data/forecast_log/`
    (never `46232_recomputed`), a missing hour a gap; no forecast-minus-observed
    figure, and standouts are the biggest days, never the biggest misses. The
    shown log keeps every third hour, so Wind's past names the hour it reads.
    The ensemble's spread is only in the bulletins from 2026-02-25, and
    46232's observed height is missing from January to mid-July 2026.
    `build_past.py` writes three files: 32, 23 and 70 KB compressed. All 71,921
    drawn values, 2,282 long periods and 40 standout lists matched a separate
    recomputation from the logs. On a 4x slowed phone in Chromium a scrub runs
    52 to 57 of 58 frames on every chart (Swell trains 21 at first: a layer per
    see-through dot, now see-through ink, and dots that came and went), a strip
    drag 30 to 43; at full speed 56 and 57. Never tried on an iPhone.
    **The port, as listed and done** (owner on the mock, 2026-12-23: "Looks
    good"; go-ahead the same day). One job for both tabs, by running the three patches
    on `app/forecast.html`. (1) `forecast/windtide.py` writes
    `windtide_all.json` and gives `windtide.json` the ranges' day counts; its 31
    days read the history file too, so a few hours now gaps show KNZY's reports.
    (2) `build_past.py` becomes a builder in `forecast/`, reading the clock from
    the build and not a mock's file. (3) `publish.py` ships the four new files
    with a forecast build only, about 8 a day: the page takes its newest hours
    from the small files, and with every observed publish, 148 a day, the wind
    and tide archive alone would add some 13 MB a day to `nado-waves-forecast`.
    (4) The page, both tabs, the charts' clock with it: San Diego's, PST or
    PDT for a reader elsewhere (item 74's leftover, in `patch_app.py`; on the
    patched page no chart reads the device's zone). Not ported: `mock_head.html`, `mock_foot.html`, and
    `build_page.py`'s opening chart lists and its `fc-past` key, so each
    reader's own list of charts stays. (5) Outside the Charts card: the four
    refits skip changes inside charts, and the tab swipe skips drags on one.
    (6) Tests: `CHARTS` in `test_coast_time.py` empties (its scan of
    the patched page finds none left), and `dayClock` and `dayOnly` go, unused;
    new ones for the
    archives, ranges, long views, standouts, strip and how far ahead; a trial of
    five test files on the "LIVE" half had 31 failures, each to be read as a
    possible fault before its test changes. (7) `docs.html`: Shore direction's
    hours, "your device's", "reach back a month", the new features. (8)
    `app_surface.md`, `chain.md`, `layout.md`, this file. The session "Charts
    lab CoastTime migration" (claude/great-faraday-r6l8vf) planned the "LIVE"
    half; its branch holds nothing this one lacks, and its list is folded in.
74. **San Diego time everywhere else** -- built, branch
    claude/determined-bohr-xieaj1. Every clock time and day on the page and
    docs.html is San Diego's, PST or PDT after a time for a reader whose clock
    differs; ages and countdowns stay on the reader's real now (BRIEFING §18).
    app_surface.md, "San Diego time"; `tests/test_coast_time.py` runs it from
    New York, London and Phoenix. `CoastTime` is the page's own now, so the
    lab's `patch_app.py` no longer adds it: pull this before patching again.
    The Charts card joined it with item 73's port: `CHARTS` in that test is
    empty, and docs.html and app_surface.md say San Diego's. Open: the owner's look on an iPhone set
    to another zone.

### Group 39: the Briefing's water quality as a map -- merged (owner, 2026-12-24; PR #320, branch claude/elegant-lamport-42by87); item 76 merged (PR #321)

Owner's request, 2026-12-24, approved from a mock after four rounds.

75. **The map in place of the four water quality rows** -- built. The breaks'
    seabed across the Briefing, a status pill on each station, the tapped
    one's line under it; the county's own positions, read once a day. The
    design, the owner's calls and what was checked: briefing.md, "THE MAP".
    **On going live** the four lines are listed until a collection has saved
    the positions (`state.json`'s `positions`), then the map comes by itself.
    **Open:** the owner's look on an iPhone, never tried on one; Warning's
    blue, estimated from descriptions of the county's sign, not from the sign
    (its PDFs are on a host a session cannot reach).
76. **A result the county corrects is shown corrected, both kept** -- done
    (owner's request, 2026-12-24; PR #321).
    `collector.beachwater` adds a row under the same id and the Briefing reads
    the newest; briefing.md. The first collection after it merges picks up
    the two known, Center's and South's of 22 Dec.

### Group 40: the Briefing's height and its tray -- merged (PR #322), items 78 and 79 after it

Owner's request, 2026-12-24, picked from a mock.

77. **The open Briefing as tall as the screen has room for, and a tray on the
    Swell card that closes it** (drag or flick up, or tap) -- built. The
    picks, the numbers and what was checked: briefing.md, "The tray".
    **Open:** the owner's look on an iPhone (WebKit), above all how the flick
    feels; docs.html does not mention the tray (not asked for).
78. **The break tabs' tray on the same tab, and the Briefing's tab joined to
    its card** -- built, tried by the owner in the mock ("Looks good"). What
    changed and what was measured: app_surface.md, "The Swell card's tabs box
    and tray"; briefing.md, "Its join to the card". Merged on
    the owner's go-ahead, 2026-12-24. **Open:** a look at the join on an
    iPhone.
79. **The Briefing opened by a swipe down** from between its line's text and
    the Swell card's title -- merged with item 78 on the same go-ahead.
    briefing.md, "The way open by a finger". **Open:** how it feels on an
    iPhone (Safari must give up its own pull at the top of the page).

### Group 41: the collection job's save -- merged (owner, 2026-12-24); branch claude/elegant-lamport-42by87

80. **A collection never loses its save silently, nor waits ten minutes after
    a merge** -- done (owner's request, 2026-12-24). infrastructure.md, "A collection that
    cannot save its rows is red". collect.yml, backfill.yml,
    wave-forecast-archive.yml and the map and shoreline jobs keep the old
    loop: none of collect.yml's last 60 runs (from 1 Dec) lost a save, the
    rest not read; the owner's call.

### Group 42: the Forecast's folded alerts by a swipe -- merged (owner, 2026-12-24); branch claude/dreamy-ride-zpyp7q

81. **A hidden NWS alert opened by a swipe down, and shut by one up**, from
    between the date line's text and the top of "Week" (owner's request,
    2026-12-24). app_surface.md, "The hour's folded alerts opened and shut by
    a swipe". Merged on the owner's "PR and merge" after the mock. **Open:**
    no session has tried it in Safari: the feel of so short a pull, and that a
    tap near the foot of the day, the time and the arrows still works.
    docs.html does not mention it (not asked for).

### Group 43: the page's title and its wave -- merged (owner, 2026-12-24); branch claude/nifty-volta-bx4c31

Owner's request, 2026-12-24, picked from a mock.

82. **"Coronado Beach" over the tabs** -- done (the pick, "K", and what was
    checked: app_surface.md, "The title"). Looked at on the owner's iPhone,
    2026-12-24: it lagged the scroll (item 85).
83. **A tap on the title breaks it as a wave** -- done (the picks and what
    was measured: app_surface.md, "A tap breaks the title as a wave"). Off the
    page since item 86, kept in `docs/design/parked/title_wave.html`.
84. **The alert's swipe heard wherever the finger is on the panel** -- merged
    on the owner's word, 2026-12-24; same branch (item 81's swipe sometimes
    scrolled the page). app_surface.md, "The hour's folded
    alerts opened and shut by a swipe". **Open:** the cause is Chrome's; no
    session knows whether Safari did it too.

### Group 44: the title's lag and its swell -- merged (PR #330, 2026-12-24); branch claude/exciting-einstein-zs14j1

Owner's requests and picks, 2026-12-24, from a test page and a mock.

85. **The laggy start of the title, tab bar and date line on a scroll** --
    done: the browser moves them (app_surface.md, "The scroll itself moves the
    title, the bar and the date line"). The owner tried the fix on their iPhone
    (iOS 27.0.1, Safari) as `lab/title.html` on the forecast repo and saw
    nothing jump. The test page was taken down after the merge.
86. **The quote's swell on the title, the wave taken off and kept** -- done
    (app_surface.md, "A swell rises through the title"). The final
    speed, a third of the quote's, was set from the owner's words and put on
    the test page before the owner had it merged. The motion changed
    since (item 96).

### Group 45: the Week card's tab -- merged (owner, 2026-12-24); branch claude/keen-galileo-2k63m8

87. **A tab on the Week card's top edge while the hour's alerts are open**,
    the Swell card's own (owner's request, 2026-12-24). app_surface.md, "The
    Week card's tab while the alerts are open". The owner saw the tab show over
    the held panel on a fast scroll, 2026-12-24; fixed and merged
    the same day, on the owner's word; same section. **Open:**
    a fast flick on the owner's iPhone after the fix.

### Group 46: the break tabs' tray, shutting -- merged (owner, 2026-12-24); branch claude/lucid-ritchie-4qd020

Owner's report, 2026-12-24, on both LIVE and Forecast. app_surface.md, "The
Swell card's tabs box and tray".

88. **The hanging tab over the picked tab's shadow** (Center or North picked)
    -- done: the shadow falls on it.
89. **The page jumping as the tray shuts**, swiped or tapped -- done: one
    scroll, as it lands, where there were up to 20. **Open:** the owner's try
    on an iPhone, where it was seen; reproduced and measured in Chromium, and
    its landings checked in Playwright's WebKit (`/opt/pw-webkit`), only.

### Group 47: the Briefing's water temperature as a sentence -- merged (owner, 2026-12-28); branch claude/epic-shannon-26kh1t

Owner's requests, 2026-12-27 and -28. briefing.md, "The water's temperature: a
sentence".

90. **The sentence and its drop icon** -- done.
91. **The hubs' position on land** (`in_water` in hubs.json) -- done.
    **Open:** check it against the tilt on the lab's first new day after the
    merge; until then the tilt alone says a buoy is out.

### Group 48: the swell lines behind LIVE's Swell card -- merged (owner, 2026-12-29); branch claude/peaceful-cray-8b8ggv

Owner's request, 2026-12-29. app_surface.md, "The swell lines".

92. **Lines that move with the headline's swells and refract to the card's
    foot** -- built, tried as options in the private artifact "Nado Waves
    mock: swell lines", and built again as the owner picked (2026-12-29): the
    fan, as-built color, speed by period, one facing, every swell the headline
    says, fading below the shut card's foot; 160 and 170 degrees added to its
    table (`forecast.swellfan`). The options turned down and the numbers are
    in the design doc. Smooth on the owner's iPhone, and
    said on `docs.html` ("The moving crests", 2026-12-30).
93. **Looks that are not just lines** (owner's request, 2026-12-30) -- the
    owner picked **Sea with the halo** from six in the mock, built the same
    day; what was turned down and the numbers are in the design doc ("The
    swell lines"). Not tried on an iPhone as built.
94. **Moving backgrounds for LIVE's Wind and Tide cards** (owner's request,
    2026-12-30) -- done: the owner picked **Veils** for the wind and
    **Waterline**, without the departure, for the tide, built 2026-12-31;
    what was turned down, the water's scale and the numbers are in
    app_surface.md, "The veils and the waterline". Said on `docs.html` ("The
    moving veils", "The waterline"). Not tried on an iPhone as built.
95. **The tide's constants reproduce CO-OPS again** -- done, merged (owner,
    2026-12-31); branch claude/admiring-mccarthy-qyb7gf; tide_wind_sun.md,
    "The constants' yearly factors"; BRIEFING §41, "Corrected, 2026-12-31".
    f and u are a UTC year's, read at its middle; M1 and M3 are modelled and
    L2 has its own factors: 0.13 cm against CO-OPS's hourly predictions for
    2017-2036, from 1.50. "Far north/south" went from 26° to 27° and a small
    swing from 0.20 to 0.25 m. The card's words change on 235 of the 730 days
    of 2026-2027.

### Group 49: the title's swell, Rising -- merged without a PR (owner's word, 2026-12-31); branch claude/exciting-einstein-zs14j1

Owner's request, 2026-12-30: "a few variations on the swell animation that look
a little more creative (less basic)"; their pick of six: "Rising, plain,
slower".

96. **The letters' tops drawn up into the swell, their feet staying put** --
    done (app_surface.md, "A swell rises through the title"; the four turned
    down are named there). Still every minute and on a tap. Not tried on an
    iPhone as built.

### Group 50: when an NWS alert was issued -- merged (owner, 2026-12-30); branch claude/intelligent-hawking-6k4jnh

Owner's report, 2026-12-30: the tapped line said the High Surf Advisory was
"issued December 30" when NWS had only extended it.

97. **The tapped line says what NWS did and when**, both tabs -- done
    (briefing.md, "Tapped, a line says when NWS issued the alert"): "Extended
    by NWS Dec 30, 1:11 PM. First issued Dec 25, 12:18 PM.", from the VTEC
    actions (`alerts.histories`, `alertHistory`), never the alert's name or
    its end. Not yet seen from NWS: an end moved earlier ("Shortened"). Checked
    in Chromium and WebKit; not tried on an iPhone as built.

### Group 51: ink on LIVE's water -- merged without a PR (owner's word, 2026-12-31); branch claude/modest-johnson-sij7ko

Owner's request, 2026-12-31, tried in the private artifact "Nado Waves mock: ink
on the water".

98. **Ink in place of the greys on LIVE's water, and no halo** -- done
    (app_surface.md, "Ink on the water"). Not tried on an iPhone as built.
99. **The wide layouts' break columns on the Swell card's water** -- open, the
    owner's call: they keep their greys, now with no halo behind them.
100. **The water's color by time of day, maybe season, or in the week strip's
    shades** -- asked for in the mock, nothing in the app.
101. **An alert whose start is put back** -- done (briefing.md, `alert.moved`):
    kept, never said. The record test was red on every branch from the 06:58Z
    update of 2026-12-31.

### Group 52: the Briefing's weather as one line -- merged (owner's word, 2027-01-01); branch claude/blissful-ramanujan-jxemii

Owner's design, 2027-01-01, in the private artifact "Nado Waves mock: water
quality map".

102. **The air, humidity, pressure and rain in a line under one of ten symbols;
     the water quality's map up under the alerts, its line shut until a tap;
     one column at Stack** -- done (briefing.md, "The weather: one line under a
     symbol"). Not tried on an iPhone.
103. **Why about one KNZY hourly report in 17 never reaches the archive** --
     open. The line reads the station's totals instead, but the Wind card and
     the wind archive lose those hours too. Of the 116 missing to 9 Dec, 98 are
     missing from `data/wind/history/KNZY.csv` too, another source's, so most
     were likely never sent; the other 18 were, and not collected.

### Group 53: the water quality map says when an advisory is for rain -- collecting merged without a PR (owner's word, 2027-01-01), the display next; branch claude/vigilant-cannon-tq238o

Owner's request, 2027-01-01.

104. **Which advisory is a General Rain Advisory** -- collected (briefing.md,
     "Which advisory is for rain"; BRIEFING §48c): the county's own words into
     `data/beach_water/notices.csv`, each rain advisory into `rain.csv`, the
     six since October marked. Both files were first written from the session,
     so that New Year's text was kept whenever this merged; Actions is their
     one writer after.
105. **How the page shows it** -- open, the owner's call. To settle: the words
     on the pill and the line, "since" from the first posting, the expected
     lift, and a bacterial advisory or closure standing under a rain one.
106. **`app/docs.html`, the water quality paragraph**, still says a General Rain
     Advisory "is issued with its end, 72 hours after the rain", which is
     wrong -- open, the owner's wording.

### Group 54: the tide's departure and a surge figure -- the docs sentence built, the rest measured; branch claude/sleepy-goodall-wctgak

Owner's questions, 2027-01-01. tide_wind_sun.md, "The departure's average, and
a surge figure"; BRIEFING §67.

107. **`docs.html` says the two tabs' departure can differ by 0.1 ft** -- done.
108. **A surge figure on LIVE's Tide card** -- measured and mocked, open, the
     owner's call: whether, and on the reading's line or under it.
109. **The departure fading over the forecast, in place of the 72 h mean** --
     measured, open, the owner's call. A plain 24 h mean is not advised.
110. **The departure broken down by cause** (the sea's rise, El Niño, low
     pressure, the rest), in place of 108's single figure -- measured, and mocked
     two ways in the private artifact "Nado Waves mock: the tide's departure by
     cause"; open, the owner's pick.
111. **`docs.html` no longer says the prediction knows nothing of the season**
     -- done. `tidesite.py`'s docstring still says it.
112. **LIVE's Today curve on the live departure**, easing to the 24 h mean, the
     hours gone by as measured -- measured and in the mock, open.
113. **The Forecast tide less the barometer, GFS's pressure put back** --
     measured, open; needs a collector for GFS's pressure. Replaces 109.

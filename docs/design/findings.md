_The finding above the quote at the foot of the forecast page: the owner's calls, how each finding is checked, and what the build has to do._

# Findings

## What it is (owner's request and calls, 2026-12-19)

**The request:** a new block above the footer quote, "Model Finding: example",
where the example is "some nugget of truth the project has learned about
Coronado and the work of building a forecast drawn from the ENTIRETY of the
project's completed research". A reader can step through the findings and see
them one at a time.

The session proposed five recommendations, and the owner accepted all of them
("Yes to the recommendations"):

1. **Placement.** Between the foot line ("Docs | Units | ◐") and the quote, on
   `forecast.html` only. The foot line does not move, and its markup stays
   pinned by `tests/test_quotes.py`.
2. **The label is "Finding", not "Model finding".** On this page "model" is
   one of four evidence levels, and the Forecast tab is the model's. Most
   findings do not stand on a model (a data fault, the skyline, the geometry,
   an idea falsified against a buoy). Each finding instead carries its own
   level in its credit, from a fixed set:
   - **Geometry**
   - **Measured** (at a buoy, a gauge, an anemometer or in imagery)
   - **Physically derived** (the chain's physics, which nothing has observed)
   - **Falsified**
   - **Fault found**

   Calibration and observation at the beach never appear: neither exists yet.
3. **Public and private.** The page and its data are public; the briefing is
   private.
   - The public `app/findings.json` carries only what is shown: the text, the
     level and the date, plus a public source (a report in this repo's
     `docs/`) or nothing.
   - The candidates, with their briefing references, the passages their
     numbers came from and the owner's notes, live in the private
     `nado-waves-notes/findings/`.
   - A finding from the predecessor project never names it.
4. **Stepping.** ‹ and › buttons with a counter ("4 / 38") that wraps at both
   ends, and the arrow keys.
   - The start is random per visit, as the quote's is.
   - Findings run in the order they were measured, so stepping forward walks
     the project's history.
   - A step is a short crossfade, and an instant swap for a reader who asks
     for less motion. It is not the quote's Wipeout and Swell: those letter
     copies took two rounds to fix on the iPhone (quotes.md, "Fixed on the
     iPhone"), and a finding with numbers in it should hold still.
   - **Never chosen by the conditions**, never re-rolled by a refresh, as
     with the quote. A south-swell finding on a south-swell day would turn it
     into a comment on the forecast, which belongs to neither evidence chain.
5. **A finding that fails its check goes to the owner with the reason**, and
   is never dropped quietly. This mirrors the owner's rule for quotes
   (quotes.md, "Round 3").

## What a finding may say

- A number and its level, every one. No accuracy figure for a beach: no
  verification series exists (CLAUDE.md, "The rule that governs
  everything").
- A figure about GFS-Wave or GEFS-Wave names the buoy and the period it was
  measured over.
- None of `BANNED` (`tests/test_app_surface.py`). "Physically derived", never
  "accurate".
- Only the version that still stands. A claim the briefing later corrected
  is told as its correction or left out. A falsified idea says "Falsified"
  and never repeats the untested reason someone gave for it.
- At most 240 characters. Dates month first ("Aug 26, 2026"). Typographic
  quotes and apostrophes. Coronado is never one number.
- **Lengths, heights and temperatures go through the Units setting.** They
  are written as `{value unit}` tokens (`{21.9 m}`, `{0.14–0.69 in}`), and the
  page renders them through `dual` / `dualText`, as it does every other number
  (app_surface.md). Bearings, percentages, periods and counts are not
  converted. The one temperature (`shark-water`) is a difference, so it
  converts by 1.8 alone, with no 32 added; the build must handle that case.

## How each finding is checked

`nado-waves-notes/findings/check.py` reports and never edits. A candidate
passes when:

- every entry of its `numbers` is in the passage it cites, word for word
  (dashes and minus signs compared as one);
- every digit group of that entry is in the text as well, so a number cannot
  be checked at source and then misquoted. Where the two write it
  differently, the entry says both, as `"0.30=30%"`;
- its level and kind are in the fixed sets;
- it is at most 240 characters, with none of the banned words, and its
  tokens use a unit the page can convert.

It also suggests the public reports that carry all of a candidate's numbers.
A suggestion matches numbers only, and must be read before it becomes a
`public_source`.

Passing the check says the numbers are the source's. It does not say the
sentence means what the source means: each candidate was drafted from its
passage read in full.

## Round 1 (2026-12-19)

**67 candidates**, all passing:
- 37 about Coronado and 30 about the work of building the forecast
- by level: 19 Measured, 19 Fault found, 12 Physically derived, 10 Geometry,
  7 Falsified
- 8 from the predecessor project

They cover all 66 briefing sections, plus `geometry.md` for the current
west windows.

**Corrected at source while drafting:**
- **Santa Ana days.** The headline of BRIEFING §65 says "three afternoons in
  four" stay onshore. Its 2026-12-13 refit gives 69% for the Santa Ana tier,
  and the candidate uses that.
- **The 62.6% of wind readings** is the offshore buoy 46086's wind, not North
  Island's.
- **The west windows** are the current 41.3° / 47.6° / 54.9° (geometry.md),
  not the briefing's first figures.

**The review page** is a private artifact,
https://claude.ai/artifact/BHMaJhN4JqsmtdTvczoywv. It holds:
- Keep or Drop and a note for each candidate
- a true-size mock of the foot at 320, 390 and 560 px, light or dark, in
  each unit setting, that steps through the kept findings
- a choice of credit line:
  - **a** (recommended): level and date
  - **b**: level only
  - **c**: level, date and the public report, named, not linked: the page's
    one link stays Docs
- a note for the whole set

The picks are kept in the page's database and read back with `db_list`:
- `picks/<id>` holds `{pick: "keep"|"drop"}`
- `notes/<id>` holds `{text}`
- `choices/credit` holds `{variant}`
- `choices/note` holds `{text}`

Undecided findings are out, as with the quotes.

## Not built yet

After the owner's picks:
- `app/findings.json`
- `<section class="finding" hidden>` between `<nav class="links">` and
  `<figure class="quote">`, hidden until the data arrives, so a failed fetch
  leaves the page as it was
- `loadFinding()` through `fresh()` with `no-store` (the count in
  `test_app_surface.py` goes from 20 to 21)
- `publish.copy_findings` in both builds
- `tests/test_findings.py`
- measurements at 320, 390, 560 and in the console rail, in Chromium and
  WebKit
- a section in app_surface.md

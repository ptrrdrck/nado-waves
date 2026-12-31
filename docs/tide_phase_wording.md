# Tide phase wording: the formula, and the cases

The Tide card's Phase box, on both tabs since 2026-12-21 (owner's request),
which replaced the phase fold that held the same words from 2026-10-11.
The formula is set out here. The cases at the end are not typed:
`python -m forecast.tidephasewording` runs the page's own phase functions in
Node, on summaries built by `forecast.tidephase`. Four of those summaries come
from the archive as it stood on their dates; the rest are made up to reach
every other branch. `tests/test_tidephasewording.py` fails if this file and
the page disagree. Edit the wording above the generated section. Dates are
Coronado's own days, in Pacific time.

## Where it sits

The Phase box sits on the Tide card under the curve's box, Today on LIVE and
24 hr on Forecast, in the Wind card's Pattern box's frame and type (owner's
design, 2026-12-21, from the mock "Nado Waves mock: Phase box on the Tide
card"). Its title is `Phase`; its pills `Predicted | Astronomical` on LIVE
and `Astronomical` alone on Forecast, where everything is a model.

**Its line is the phase**, by a small mark of the swings it means:
`Spring tides`, `Neap tides`, `Building toward springs` or `Easing toward
neaps`, without a full stop. The line went from the phase to a fixed title,
`Phase`, on 2026-10-11 (owner's request) while it was a fold's line, and
back to the phase in the box, under a title that says `Phase`.

The fold, shut until opened with its caret or a tap on the line, with one
open state for both tabs kept through the visit, holds **paragraphs set as
the Pattern box's sentences: no headings, no dots between them, never
bullets** (owner's requests, 2026-10-11 and 2026-12-21). Each paragraph's
old heading is folded into its first words: `Around Oct 17` into "Neap tide
around Oct 17, …", `Late October` into "In late October, springs …". **No
provenance follows them** (owner's call, 2026-10-14): what they stand on is
said on `docs.html`, under "The tide's phase".

- **On LIVE** the box is for today at Coronado, and its fold
  holds the first paragraph alone.
- **On Forecast** it is for the picked hour's day, its fold all three. Each
  of the run's own days has one. A past hour shows no box, because the
  build that showed that hour had none.
- A box with nothing to fold has no caret.

## The formula

The line is the phase slot; each paragraph of the fold a fixed run of
slots. A slot with no value is dropped together with its joining words. **NOAA's constants are not named
in the paragraphs** (owner's edit, 2026-10-11, which took out "by NOAA's
harmonic constants" and "by the same constants"). They were named in a
provenance under the fold until 2026-10-14; `docs.html` now names everything
read off them: spring and neap, the 14 h lag, and the size comparison.

| Para | Slot | Text |
|---|---|---|
| **line** | phase | `{Spring tides \| Neap tides \| Building toward springs \| Easing toward neaps}` |
| **1** | moon | `{New moon \| Full moon \| First quarter moon \| Last quarter moon} {is \| was} {d Mon} and the Moon` (on spring or neap days only). Without it: `The Moon` |
| | lag | `, as the tide feels it {14} h late,` |
| | where | ` is {near the equator \| far north \| far south \| heading north \| heading south \| heading for the equator}` |
| | so | `, so {the day's two tides are alike \| one tide of the day is much bigger than the other \| the day's two tides are growing unequal \| the day's two tides are evening out}` |
| | pair | `: {highs \| lows} of {h} and {h} today` (or `on {d Mon}` on another day; `that day` until 2026-12-21): whichever pair differs more |
| | end | `.` |
| **2** | what | `{Spring \| Neap} tide around {d Mon}`, for the next spring or neap more than 72 h away |
| | coincide | `, coinciding with {e}` / `{e1} and {e2}`, from `perigee`, `apogee`, `maximum declination`, `the Moon over the equator` |
| | so | `, so {consequence}.` (table below) |
| | evidence | ` The upcoming turns show it: {item}; {item}.` when there is any |
| **3** | when | `In {early \| mid \| late} {Month}, `, for the one after (owner's "Late October") |
| | what | `{springs \| neaps} ` |
| | moon | `at {new moon \| full moon \| first quarter moon \| last quarter moon} ({d Mon})`: "moon" said, so a quarter is never read as the calendar's (owner's question, 2026-12-21) |
| | distance | `near {perigee \| apogee} ({d Mon})` |
| | declination | `with declination {growing \| falling}` |
| | so | `, so {larger \| smaller} extremes than today's.` / `, so extremes similar to today's.` (`{d Mon}'s` on another day): against the picked day's own range, which is what the build compares (owner's call, 2026-12-21; `this week` / `that week` until then) |

Paragraph 3's three middle slots are joined `a, b and c`.

Consequences in paragraph 2, by kind and by where the Moon is:

| | far north or south | near the equator | between |
|---|---|---|---|
| neap | the twice-daily pattern nearly vanishes | small swings, the day's two tides alike | small swings |
| spring | the biggest swings, one tide of the day much bigger than the other | big swings, the day's two tides alike | big swings |

Evidence items come from the card's own turns. These are CO-OPS's high and
low water, carried to the open coast with the measured departure, and they
are looked for within 2 days of paragraph 2's date:

| Kind | Item | When |
|---|---|---|
| neap | `{d Mon} has a high and low only {h} apart` | two consecutive turns under 0.20 m (0.7 ft) apart |
| neap | `{d Mon} has a single high and low` / `{d}–{d Mon} have a single high and low each day` | exactly two turns on a day the turns cover whole (never the first or last day they reach) |
| spring | `{d Mon} has {a \| an} {h} swing from {high to low \| low to high}, the largest the turns hold` | the biggest consecutive swing |

What the box stands on, on `docs.html` since the fold's provenance came out
(2026-10-14), one claim each:

- Spring and neap, the 14 h lag and the size against the day's: NOAA's
  harmonic constants for San Diego, CA (9410170), 2017–2021 analysis.
- The Moon's phase, distance and declination: computed (Meeus ch. 47).
- Highs and lows: CO-OPS high and low water, carried from the gauge to the
  open coast with the measured departure.

## What decides each slot

Every threshold was measured over 19 years of the station's tide, from 2017
to 2035 (a whole nodal cycle), reconstructed from the constants. The
measurement is `python -m forecast.tidephasereport`, recorded in BRIEFING
§41. The rule is the owner's request to measure the thresholds, applied
throughout: **a slot is said only where it is right on at least 85% of the
occasions it fires.** The test re-runs every sweep.

| Slot | Threshold | Measured |
|---|---|---|
| phase | within 72 h of the twice-daily envelope's peak or trough | agrees with the top and bottom third of each 15 days on 69.0% of days. This is the best window: no window reaches 85% on both labels, so this one always says something |
| moon | the phase within 66 h | the farthest apart in 19 years was 64 h, so the slot is always filled |
| where: near the equator | felt \|δ\| ≤ 4° | 88.4% of those days have the day's two tides in the bottom quartile of their difference (5°: 84.7%) |
| where: far | felt \|δ\| ≥ 26° | 82.9% in the top quartile, under the 85% since 2026-12-31, when the tide it is measured on gained M1 (27°: 87.1%; the owner's to decide). This happens only near a major lunar standstill, as now |
| where: heading | the sign of \|δ\|'s change | tomorrow's difference moves that way on 92.8% of days |
| lag | `diurnal_age_h`, from K1–O1 | 14.4 h |
| distance | within 72 h | springs near perigee are bigger than the median spring on 85.7% of occasions, and the other pairings 94–100% (96 h: 84.2%) |
| small swing | under 0.20 m | 91.6% fall within 2 days of a neap (0.25 m: 86.6%, so the rule now allows it; the owner's to decide) |
| larger or smaller | past ±10% of the combined envelope | right on 86.4% (with no margin, 81.1%) |

Two findings changed the words:

- **"The two highs" became "the two tides".** The Moon's declination shows
  in the day's lows (r = 0.82) more than in its highs (r = 0.66). The pair
  shown is whichever differs more.
- **A spring with the Moon over the equator is the smallest spring**, a
  median of 1.94 m against 2.26–2.46 m. So it reads "big swings, the day's
  two tides alike", never the biggest. A neap there is no smaller than other
  neaps, so it reads "small swings", never "every tide small".

## What it does not say

Nothing about waves. On the 2016 profile the whole tide range moves the
break point 34–53 m and the breaking height under 2% (BRIEFING §32).

## Cases

<!-- Generated by python -m forecast.tidephasewording. Edit above this line. -->

### As of 24 Sep, noon: spring tides, two days before the peak

From the archive as it stood then.

> **Spring tides**
>
> Full moon is Sep 26 and the Moon, as the tide feels it 14 h late, is heading for the equator, so the day's two tides are evening out: lows of 0.9 ft (0.26 m) and 2.0 ft (0.60 m) today.
>
> Neap tide around Oct 2, coinciding with perigee and maximum declination, so the twice-daily pattern nearly vanishes. The upcoming turns show it: Oct 2 has a high and low only 0.1 ft (0.04 m) apart.
>
> In early October, springs at new moon (Oct 10) and with declination growing, so extremes similar to today's.

### As of 3 Oct, noon: neap tides, the Moon far north

From the archive as it stood then.

> **Neap tides**
>
> Last quarter moon is Oct 3 and the Moon, as the tide feels it 14 h late, is far north, so one tide of the day is much bigger than the other: lows of 4.5 ft (1.36 m) and 1.4 ft (0.42 m) today.
>
> Spring tide around Oct 9, coinciding with the Moon over the equator, so big swings, the day's two tides alike. The upcoming turns show it: Oct 10 has a 6.1 ft (1.85 m) swing from high to low, the largest the turns hold.
>
> In mid October, neaps at first quarter moon (Oct 18), near apogee (Oct 16) and with declination falling, so smaller extremes than today's.

### As of 7 Oct, noon: spring tides, the turns reaching only to 15 Oct

From the archive as it stood then.

> **Spring tides**
>
> New moon is Oct 10 and the Moon, as the tide feels it 14 h late, is heading for the equator, so the day's two tides are evening out: lows of 1.1 ft (0.32 m) and 2.3 ft (0.71 m) today.
>
> Neap tide around Oct 17, coinciding with apogee and maximum declination, so the twice-daily pattern nearly vanishes. The upcoming turns show it: Oct 15 has a high and low only 0.5 ft (0.15 m) apart.
>
> In late October, springs at full moon (Oct 25), near perigee (Oct 28) and with declination growing, so larger extremes than today's.

### As of 10 Oct, noon: spring tides, the neap a week out

From the archive as it stood then.

> **Spring tides**
>
> New moon is Oct 10 and the Moon, as the tide feels it 14 h late, is heading south, so the day's two tides are growing unequal: highs of 7.5 ft (2.28 m) and 6.3 ft (1.91 m) today.
>
> Neap tide around Oct 17, coinciding with apogee and maximum declination, so the twice-daily pattern nearly vanishes. The upcoming turns show it: Oct 15 has a high and low only 0.5 ft (0.15 m) apart; Oct 16–17 have a single high and low each day; Oct 18 has a high and low only 0.1 ft (0.02 m) apart.
>
> In late October, springs at full moon (Oct 25), near perigee (Oct 28) and with declination growing, so larger extremes than today's.

### easing: easing toward neaps, the Moon heading for the equator, a neap at the equator, an After with no moon or distance slot and similar extremes

Made up, to reach this branch.

> **Easing toward neaps**
>
> The Moon, as the tide feels it 14 h late, is heading for the equator, so the day's two tides are evening out.
>
> Neap tide around Nov 23, coinciding with the Moon over the equator, so small swings, the day's two tides alike.
>
> In late November, springs with declination falling, so extremes similar to today's.

### equator-today: spring tides with the Moon near the equator, lows the more unequal pair, a spring next with the largest swing as evidence

Made up, to reach this branch.

> **Spring tides**
>
> Full moon is Nov 24 and the Moon, as the tide feels it 14 h late, is near the equator, so the day's two tides are alike: lows of 0.7 ft (0.21 m) and 1.1 ft (0.35 m) today.
>
> Spring tide around Dec 8, coinciding with perigee and maximum declination, so the biggest swings, one tide of the day much bigger than the other. The upcoming turns show it: Dec 8 has a 7.9 ft (2.41 m) swing from high to low, the largest the turns hold.
>
> In mid December, neaps at first quarter moon (Dec 16), near apogee (Dec 13) and with declination growing, so smaller extremes than today's.

### far-today: neap tides with the Moon far south and a single day of one high and one low next, a spring between the thresholds

Made up, to reach this branch.

> **Neap tides**
>
> Last quarter moon was Nov 19 and the Moon, as the tide feels it 14 h late, is far south, so one tide of the day is much bigger than the other: highs of 5.0 ft (1.52 m) and 6.4 ft (1.95 m) today.
>
> Spring tide around Nov 27, so big swings.
>
> In early December, neaps at last quarter moon (Dec 2) and with declination falling, so smaller extremes than today's.

### single-day: a neap next whose turns show one day of a single high and low

Made up, to reach this branch.

> **Easing toward neaps**
>
> The Moon, as the tide feels it 14 h late, is heading for the equator, so the day's two tides are evening out.
>
> Neap tide around Nov 23, coinciding with maximum declination, so the twice-daily pattern nearly vanishes. The upcoming turns show it: Nov 23 has a single high and low; Nov 30–Dec 1 have a single high and low each day.
>
> In late November, springs with declination falling, so extremes similar to today's.

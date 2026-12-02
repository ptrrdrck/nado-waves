# Spectra lag, re-bracketed: 46232, 46047, 46086 (2026-12-02)

Handoff item 38. **A report only: no constant, test or design doc is changed
by it.** The figures shipped today are 46232's 15 / 36
(`now.SPECTRA_PUBLISHED_MIN`), 46047's 25 / 85 and 46086's 25 / 115
(`buoys.PUBLISH_LAG_MIN` / `PUBLISH_LAG_LATE_MIN`). What to ship is the owner's call.

## What I would ship

| buoy | shipped (typical / late) | would ship | due, shipped → proposed | red, shipped → proposed | red, last 4 weeks |
|---|---|---|---|---|---|
| 46232 | 15 / 36 | **15 / 55** | 31.4% → 31.4% | 1.53% → **0.70%** (24 → 11 of 1,569) | 0.99% → 0.42% |
| 46047 | 25 / 85 | **35 / 115** | 67.6% → **29.9%** | 1.73% → **0.81%** (47 → 22 of 2,714) | 2.53% → 1.64% |
| 46086 | 25 / 115 | **35 / 115** | 37.5% → **19.7%** | 1.01% → 1.01% (8 of 790) | 0% → 0% |

"Due" is the share of NDBC-clean stamps that had not landed by the typical's
collection run, so the card said "due". "Red" is the share not landed by the
late figure's run. Both use the page's own arithmetic (`now.deadline`):
the stamp's slot plus the lag, rounded up to the next mark of
`EXTERNAL_TRIGGER_CRON`. So 36 and 45 give the same deadline for 46232 (the
H+45 run), and so do 85 and 75 for 46047. Counting every slot as the card
showed it (collector gaps, stamps NDBC skipped, and 46047's outage on 11-17
included; dark spells of 6 h or more left out), red would go from 1.80% to
0.87% (46232), 3.03% to 1.74% (46047) and 0.97% to 0.97% (46086).

**Why these values:**

- **46232's typical holds and does not drift.** It lands in the H+15 run on
  68.6% of hours, and on 62–76% in each of the ten weeks. Its late figure of
  36 is passed on 1.5% of hours that NDBC delivered with every collection
  running: about one hour in 65 goes red, and none of those is a collector
  failure.
- **46047 drifted, and its typical drifted with it.** Through October,
  40–56% of stamps landed by H+25 in each week. Since the week of 2 Nov it
  is 14–23% in each week, and the median run has been H+35 in every week
  since 12 Oct. At 25 the countdown is now passed on four cycles in five.
- **46086 shows the same step**, but on few stamps: its sensor was dark for
  most of November (below). In October, 65–80% of its stamps landed by H+25
  each week. In each of the three November weeks it reported, 10–42% did,
  and 53% by H+35 over the last four weeks (n = 198). Its typical moves on
  the strength of 46047's larger sample, which stepped at the same time.
- **For the late figure I would change the rule, not only the number.**
  The shipped rule is "red only past the worst seen", and the worst seen is
  now 155 (46232), 305 (46047) and 345 (46086) minutes. Each of those is
  past the point where the card's numbers already go grey: STALE_HOURS is
  3 h on the reading shown, which is slot + 120 min for an hourly stamp and
  slot + 150 min for a half-hourly one. Under that rule a card would never
  turn red before it greys. The worst seen also grows with every week of
  archive, so it does not settle. What I propose instead is **the run by
  which 99% of NDBC-clean stamps have landed over the whole record**:
  H+55 for 46232 (99.3%), H+115 for 46047 (99.1%) and H+115 for 46086
  (99.0%). That would leave 46086's 115 as it is.
- **46047's tail is getting fatter.** Over the last four weeks it reaches
  99% only by H+135. At 115, it would be red on 1.6% of recent clean
  stamps. 125 would make that 1.4% and 135 would make it 1.0%. Above 135
  the red window would close before the grey one opens.

## Method

- **The record.** I fetched master to `--depth=9500` (13,415 commits, back
  to 2026-09-13; not unshallowed). I also read the Actions run list of
  `collect-beach-inputs.yml` (10,146 runs).
- **When a stamp is held.** A stamp counts as held when all five component
  files hold it (c11, a1, a2, r1, r2), because `transform.load_spectra`
  joins them on timestamp and drops a partial one. 221 stamps (4%) had
  their last component land one collection after their c11 row (46232 70,
  46047 123, 46086 28). A bracketing done on one file would have counted
  those early.
- **The first commit.** For each component row, it is the earliest commit
  that adds it. No spectra row was ever removed. A stamp's first commit is
  the latest of its five.
- **From commit to run.** Each commit belongs to the earliest-started run
  whose window (start to end + 90 s) holds it and that owns no other commit.
  Concurrency serialises the runs, and a queued backstop run is created
  before the running one finishes, so a nearest-run match would hand it the
  wrong commit. 6 of 9,943 collection commits were left unmatched.
- **Collection-run time.** A `repository_dispatch` run counts at its mark
  (:05, :15, …; all were dispatched 5–15 s past it). A backstop or manual
  run counts at its own created minute. The run lag is that run's time minus
  the stamp's slot (`buoys.slot`: a :10 or :40 stamp counts from the mark
  10 min later). In the tables, a backstop run that landed between marks is
  counted in the next mark's column, because that is the deadline it missed.
- **Periods.** 46232 runs from 09-26 00Z (the external trigger ran every 10
  min from 09-25). 46047 runs from 10-02 20Z, when it joined this
  collection. 46086 runs from 10-08 03:20Z, when its sensor came back. All
  three run to 12-02 02Z. Newer stamps are left out because they may not
  have landed yet.
- **NDBC or the collector.** A stamp counts as NDBC's only if every
  scheduled mark after its stamp and before the run that caught it had a
  dispatch run that committed. All other stamps are collector gaps (next
  section). There was also a second check. For each stamp that landed past
  H+45 (46232) or H+75 (46047, 46086), I read the spectra step's outcome
  for every run in its window, from the run's own annotation ("Beach inputs
  collected" or "incomplete": 819 runs). Two had failed: 09-26 11:15
  (46232's step) and 11-17 12:45 (the 46047 / 46086 step). The stamps
  behind them were moved to collector gaps. Stamps that landed earlier were
  not checked this way. In the 819 runs that were checked, the spectra
  steps failed in 2 (0.2%).
- **The fetch happens at the mark, all period.** No run was queued: on
  every run, start equals dispatch. In a sample of 57 runs spread over the
  period, the 46047 / 46086 step started 12–23 s after dispatch. Runs grew
  from a median of 59 s (late September) to 274 s (December), but the
  spectra steps run first. **So a drift in these tables is NDBC's, not the
  runner's.**

## 46232

1,609 stamps: 1,569 NDBC-clean and 40 collector gaps. One hourly slot had
no stamp at all.

| run | stamps | share | cumulative |
|---|---|---|---|
| H+5 | 1 | 0.1% | 0.1% |
| H+15 | 1,075 | 68.5% | 68.6% |
| H+25 | 325 | 20.7% | 89.3% |
| H+35 | 97 | 6.2% | 95.5% |
| H+45 | 47 | 3.0% | 98.5% |
| H+55 | 13 | 0.8% | 99.3% |
| H+65 | 4 | 0.3% | 99.6% |
| H+75 | 1 | 0.1% | 99.6% |
| H+95 | 2 | 0.1% | 99.7% |
| H+105 | 1 | 0.1% | 99.8% |
| H+115 | 2 | 0.1% | 99.9% |
| H+155 | 1 | 0.1% | 100% (10-08 23:00) |

By week (Monday-starting, by stamp). Columns are the share landed by each run:

| week of | n | ≤15 | ≤25 | ≤35 | ≤45 | ≤55 | ≤65 | median | worst |
|---|---|---|---|---|---|---|---|---|---|
| 09-21 | 44 | 75.0 | 86.4 | 93.2 | 95.5 | 97.7 | 100 | 15 | 65 |
| 09-28 | 164 | 65.2 | 86.6 | 94.5 | 99.4 | 100 | 100 | 15 | 55 |
| 10-05 | 163 | 64.4 | 81.6 | 92.0 | 96.9 | 98.2 | 98.8 | 15 | 155 |
| 10-12 | 165 | 63.6 | 91.5 | 95.2 | 97.6 | 98.8 | 98.8 | 15 | 115 |
| 10-19 | 161 | 73.3 | 90.7 | 95.7 | 98.8 | 99.4 | 99.4 | 15 | 95 |
| 10-26 | 164 | 73.8 | 89.6 | 94.5 | 98.2 | 99.4 | 99.4 | 15 | 115 |
| 11-02 | 165 | 62.4 | 91.5 | 97.0 | 99.4 | 100 | 100 | 15 | 55 |
| 11-09 | 164 | 63.4 | 89.0 | 96.3 | 97.6 | 98.8 | 99.4 | 15 | 75 |
| 11-16 | 166 | 72.9 | 92.2 | 97.6 | 100 | 100 | 100 | 15 | 45 |
| 11-23 | 164 | 75.6 | 90.9 | 96.3 | 98.8 | 99.4 | 100 | 15 | 65 |
| 11-30 | 49 | 71.4 | 91.8 | 98.0 | 100 | 100 | 100 | 15 | 45 |
| all | 1,569 | 68.6 | 89.3 | 95.5 | 98.5 | 99.3 | 99.6 | 15 | 155 |
| last 4 | 708 | 68.8 | 91.0 | 96.9 | 99.0 | 99.6 | 99.9 | 15 | 75 |

There is no drift. **Typical 15; worst seen 155**, and the next worst are
115 (10-16 08:00 and 10-31 08:00) and 105 (10-12 09:00).

## 46047

2,834 stamps: 2,715 NDBC-clean and 119 collector gaps. 59 were :10 or :40
stamps (55 of them clean). There were 59 unfilled slots: one dark spell
(11-02 14:20 to 11-03 01:20, 23 slots) and 36 slots in 15 short skips.

| run | stamps | share | cumulative |
|---|---|---|---|
| H+25 | 879 | 32.4% | 32.4% |
| H+35 | 1,024 | 37.7% | 70.1% |
| H+45 | 470 | 17.3% | 87.4% |
| H+55 | 156 | 5.7% | 93.1% |
| H+65 | 56 | 2.1% | 95.2% |
| H+75 | 41 | 1.5% | 96.7% |
| H+85 | 39 | 1.4% | 98.2% |
| H+95 | 12 | 0.4% | 98.6% |
| H+105 | 5 | 0.2% | 98.8% |
| H+115 | 8 | 0.3% | 99.1% |
| H+125 | 5 | 0.2% | 99.3% |
| H+135 | 7 | 0.3% | 99.5% |
| H+145 – H+305 | 13 | 0.5% | 100% (7 of them 11-17 05:20 – 08:20, landing one by one from 10:25 to 12:15; 6 on 11-25 and 11-26) |

| week of | n | ≤25 | ≤35 | ≤45 | ≤55 | ≤65 | ≤85 | ≤115 | median | worst |
|---|---|---|---|---|---|---|---|---|---|---|
| 09-28 | 100 | 55.0 | 76.0 | 95.0 | 99.0 | 99.0 | 100 | 100 | 25 | 85 |
| 10-05 | 318 | 50.6 | 83.0 | 95.9 | 97.2 | 97.2 | 99.4 | 99.7 | 25 | 125 |
| 10-12 | 324 | 40.4 | 78.4 | 95.1 | 96.9 | 98.1 | 99.1 | 100 | 35 | 105 |
| 10-19 | 313 | 39.0 | 77.6 | 92.0 | 94.9 | 96.2 | 98.7 | 99.7 | 35 | 135 |
| 10-26 | 317 | 44.8 | 78.5 | 93.7 | 95.6 | 96.2 | 98.4 | 100 | 35 | 115 |
| 11-02 | 280 | 22.1 | 63.6 | 80.7 | 90.0 | 93.6 | 98.6 | 99.3 | 35 | 135 |
| 11-09 | 322 | 18.9 | 57.8 | 75.5 | 89.1 | 91.9 | 98.8 | 99.7 | 35 | 125 |
| 11-16 | 314 | 23.2 | 59.6 | 78.0 | 86.9 | 93.0 | 96.8 | 97.5 | 35 | 305 |
| 11-23 | 328 | 17.7 | 61.0 | 84.1 | 90.9 | 92.7 | 94.5 | 96.3 | 35 | 175 |
| 11-30 | 99 | 14.1 | 66.7 | 90.9 | 98.0 | 100 | 100 | 100 | 35 | 65 |
| all | 2,715 | 32.4 | 70.1 | 87.4 | 93.1 | 95.2 | 98.2 | 99.1 | 35 | 305 |
| last 4 | 1,343 | 20.0 | 60.8 | 80.4 | 89.9 | 93.3 | 97.3 | 98.3 | 35 | 305 |

**The drift is a step, and it was dated by day, not by week.** I measured
the share landed by H+25 per day, each day starting at 09Z. 10-31 was 59%
and 11-01 was 56%. 11-02 was 10% (n = 21, across the dark spell), and after
that each day was 9–30%. US clocks went back at 11-01 09Z, and the day
after that is still 56%, so **this is not the clock change**. The step
comes with 46047's own 11-hour dark spell. NDBC does not say why.
**Typical 35. Worst seen 305**, an outage. The 11-17 stamps from 05:20 to
08:20 landed one by one from 10:25 to 12:15, with every collection running
and its spectra step succeeding. The stamps after them were caught behind
the 12:45 run, whose spectra step failed, so they are counted as collector
gaps.

Since 10-31, the :10 / :40 stamps counted from the mark they fill land at a
median of H+45 (n = 46), against H+35 for on-minute stamps (n = 1,397). None
landed sooner than H+25, so `slot` still holds.

## 46086

812 stamps: 790 NDBC-clean and 22 collector gaps. 41 were :10 or :40
stamps, all clean. Dark spells of 6 h or more: 10-14, 10-20 to 10-31,
11-02 to 11-07, 11-10 to 11-15 and 11-16 to 11-30 (1,815 slots). The
sample therefore sits mostly in October.

| run | stamps | share | cumulative |
|---|---|---|---|
| H+25 | 494 | 62.5% | 62.5% |
| H+35 | 140 | 17.7% | 80.3% |
| H+45 | 88 | 11.1% | 91.4% |
| H+55 | 27 | 3.4% | 94.8% |
| H+65 | 5 | 0.6% | 95.4% |
| H+75 | 15 | 1.9% | 97.3% |
| H+85 | 7 | 0.9% | 98.2% |
| H+95 – H+115 | 6 | 0.8% | 99.0% |
| H+175 – H+345 | 8 | 1.0% | 100% (10-31 01:10 – 04:50, the first stamps after the 11-day dark spell, landed together at 07:05 – 07:55) |

| week of | n | ≤25 | ≤35 | ≤45 | ≤55 | ≤85 | ≤115 | median | worst |
|---|---|---|---|---|---|---|---|---|---|
| 10-05 | 178 | 65.2 | 86.0 | 94.9 | 96.6 | 98.9 | 100 | 25 | 115 |
| 10-12 | 277 | 80.5 | 92.8 | 96.8 | 97.8 | 99.3 | 100 | 25 | 105 |
| 10-19 | 47 | 72.3 | 95.7 | 97.9 | 100 | 100 | 100 | 25 | 55 |
| 10-26 | 90 | 72.2 | 82.2 | 85.6 | 86.7 | 88.9 | 91.1 | 25 | 345 |
| 11-02 | 76 | 42.1 | 57.9 | 78.9 | 92.1 | 100 | 100 | 35 | 85 |
| 11-09 | 59 | 10.2 | 25.4 | 67.8 | 81.4 | 100 | 100 | 45 | 85 |
| 11-30 | 63 | 28.6 | 73.0 | 98.4 | 100 | 100 | 100 | 35 | 55 |
| all | 790 | 62.5 | 80.3 | 91.4 | 94.8 | 98.2 | 99.0 | 25 | 345 |
| last 4 | 198 | 28.3 | 53.0 | 81.8 | 91.4 | 100 | 100 | 35 | 85 |

The November weeks hold the same step as 46047's, on a third of the
stamps. **Typical 25 over the record and 35 since November. Worst seen 345**
(the release after the dark spell; the card had been grey for 11 days by
then). Excluding that release, it is 115 (10-10 07:50).

## Collector gaps

Of the 9,660 scheduled marks from 09-26 00:05 to 12-02 01:55, **9,539
(98.7%) ran and committed**. **9 had no run**: 10-21 10:25, 11-01 08:05 –
08:55, and 11-04 15:05 and 15:15. **112 ran and did not commit**: 101
succeeded with nothing to commit, 8 failed and 3 were cancelled. In some
of those a backstop run had just committed. The owner's rule still counts
them as gaps, which only sets more stamps aside.

The six missing runs on 11-01 are the hour just before US clocks went back
(09:00Z), that is, the first 01:00–01:59 PDT. That fits a scheduler that
keeps Pacific time. It is worth checking cron-job.org's time zone before
14 March 2027, when the spring change could drop another hour. This is
inferred from one occurrence and has not been checked.

Stamps set aside as collector gaps, and the run that finally caught each:

| buoy | set aside | where they landed (run: count) |
|---|---|---|
| 46232 | 40 | H+15 10, H+25 18, H+35 4, H+45 4, H+55 2, H+75 1, H+85 1 |
| 46047 | 119 | H+15 1, H+25 20, H+35 41, H+45 18, H+55 13, H+65 6, H+85 5, H+95 4, H+105 3, H+145 – H+245 8 |
| 46086 | 22 | H+25 6, H+35 7, H+45 4, H+55 1, H+65 2, H+75 2 |

Each mark that did not commit, by day (UTC). A mark with no note ran
successfully and did not commit:

```
09-26 01:45, 09:15, 22:35
09-27 01:15, 07:45, 13:45, 21:55
09-28 00:25, 19:15
09-29 08:05, 20:35
09-30 06:25, 18:55
10-02 01:25
10-03 06:15, 17:05, 21:55
10-04 11:05
10-05 19:25 failure, 19:45, 19:55 failure, 20:05 failure, 20:15 cancelled, 20:25 failure,
      20:35 failure, 20:45 cancelled, 21:05, 21:35
10-06 17:45, 20:05
10-07 10:45
10-09 19:15
10-10 00:35, 13:25
10-11 18:15, 20:05
10-12 07:05
10-14 21:25
10-15 11:05, 16:35, 23:35
10-16 20:45
10-17 22:05
10-18 00:45, 05:35, 17:55
10-20 04:05, 22:45
10-21 03:55, 09:15, 10:25 no run, 22:45, 23:05
10-22 03:55
10-23 09:15, 14:45, 17:15
10-24 00:25, 10:35, 16:55 cancelled
10-25 07:25, 20:35, 23:05
10-26 03:55, 09:55, 15:55, 16:25, 16:35
10-28 18:05
10-29 16:45
10-30 01:45, 11:45
10-31 18:55
11-01 08:05 – 08:55 no run (six), 09:05
11-03 00:55
11-04 15:05 no run, 15:15 no run, 23:25
11-06 02:05, 10:35, 22:55
11-07 09:45, 20:45
11-08 14:15, 19:25
11-09 05:25, 18:15 failure, 18:25 failure
11-10 16:55
11-11 20:55, 21:05, 21:15
11-12 01:25, 22:15 failure
11-13 05:45, 14:15
11-15 01:35, 16:15
11-16 20:05
11-17 21:35
11-18 03:25
11-20 11:05
11-21 09:25, 22:55
11-22 02:55, 10:55
11-23 00:05, 08:45
11-24 05:15
11-25 02:05
11-26 04:45, 23:35
11-28 18:05
11-29 08:25
11-30 07:05
```

There were also two spectra steps that failed inside a run that committed:
09-26 11:15 (46232) and 11-17 12:45 (46047 / 46086).

## If these are picked

The following would change: `now.SPECTRA_PUBLISHED_MIN` (46232: 15 / 55),
and `buoys.PUBLISH_LAG_MIN` and `PUBLISH_LAG_LATE_MIN` (46047: 35 / 115,
46086: 35 / 115). Their docstrings' bracketing tables would be replaced by
these. buoys.md "A stamp off :20 / :50" would need updating, along with the
cadence table in collection_trigger.md, BRIEFING §39's figures (in the
notes repo) and handoff item 38. Any test that pins the current figures
would also change. If the 99% rule replaces "worst seen", the reason would
go in each docstring. None of this has been done.

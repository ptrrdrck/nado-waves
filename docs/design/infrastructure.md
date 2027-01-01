_Read before touching workflows, collection timing, countdowns, staleness, caching, egress, external sources' quirks, retries, or the test suite's cost._

# Infrastructure

Moved verbatim from CLAUDE.md on 2026-11-14 (the context-reduction
restructure); CLAUDE.md keeps the one-line rule and points here.

## Infrastructure

- The collector runs as a **scheduled GitHub Actions workflow**, not a local
  cron and not a VPS. It must run whether or not a dev machine is on, and it is
  unaffected by what an interactive Claude session can reach.
- Observations are **committed back into this repository** as per-station files.
- **Wire in a keepalive action.** GitHub disables scheduled workflows after 60
  days of repository inactivity, and the workflow's own bot commits do not
  reliably reset that timer.
- **GitHub's scheduler is throttled, and frequency is not a lever.** Measured
  2026-09-22 across four schedules on this repository: the rate actually
  DELIVERED sits near 0.2 runs an hour whatever the cron asks. 5/day got 84%,
  hourly 26%, 2/h 11%, `*/10` **2%** — and `*/10` came out lower per hour than
  hourly did. Raising the cron to buy freshness is a falsified idea; it was
  tried and reverted the same day. Reliable collection is driven from outside
  by `repository_dispatch`, and the cron is a backstop — `docs/collection_trigger.md`.
  Keeping it inside Actions was rejected on cost: spacing runs apart needs a
  job that sleeps, and a sleeping job holds a runner for the gap, ~24
  runner-hours a day at any cadence.
- **An update countdown is three real events on the clock, not intervals added
  to the reading on screen.** `forecast/now.py` walks: the next time the source
  PUBLISHES (`PUBLISH_MINUTES` — swell `:00`, wind `:52`, tide every 6 from
  `:00`, all measured), plus how long until that is FETCHABLE
  (**no source is fetchable at its own stamp minute** — modelling the tide as
  though it were promised a sample CO-OPS had not written yet, turning a reading
  eight minutes old into a red card), rounded
  up to the next COLLECTION from `EXTERNAL_TRIGGER_CRON`; the page then adds its
  own refresh interval, because only it knows that, and to the RED instant
  alone `PUBLISH_LEG_MS` (5 min; owner's call, 2026-10-23, BRIEFING §46): the
  run publishes ~2.1 min after its mark and Pages deploys after that, so red
  at mark + refresh caught files still on their way. The countdown is not
  moved; "Update due" covers the publishing.
- **The lag is a distribution, so it takes two numbers, not one.** A single
  deadline has to choose between crying wolf and quoting a figure that almost
  never applies, and both are dishonest on screen. `PUBLISH_LAG_MIN` is the
  measured typical and the countdown runs to it; `PUBLISH_LAG_LATE_MIN` is the
  measured worst and the card only turns red past that, saying "update due" in
  between without claiming anything is wrong. Measured 2026-09-25 by bracketing
  each hour against the collection log: **4 of 6 spectra land by H+15 and one
  took H+35.3**, so the old single value of 27 was above the typical AND below
  the worst — twelve minutes pessimistic on the common hour, promising an hourly
  source **100 minutes from stamp to screen where 80 was honest**, and still red
  on the late one. Swell 15/36, tide 5/10 (re-bracketed 2026-10-23 on ~6,800 samples: 8 sat inside the tail, 34 were still absent past it; an outage at CO-OPS is red and rightly, owner's call 2026-10-27, after ten samples of 26 Oct landed 100–154 min late in one batch), wind 3/4. n = 6 for the swell, which
  is thin; revisit as the archive fills (re-bracketed 2026-10-06 on 260: 15
  holds, and 36 rounds to the H+45 run, red on 4 of 260 that came later —
  BRIEFING §39, not changed). **Spectra re-bracketed 2026-12-02 by
  `python -m forecast.spectralag --write`** (docs/spectra_lag.md; handoff
  item 38), the re-runnable form of the method, collector gaps separated
  from NDBC's lateness: swell **15/55**, 46047 and 46086 on the Buoys tab
  **35/115**, their own, in `forecast/buoys.py`, through `now.deadline`'s
  same arithmetic. For the spectra the late figure is now the run by which
  99% of NDBC-clean stamps have landed, and the typical the median run of
  the last 28 days (owner's call, same day): the worst seen had reached
  155 / 305 / 345 min, past where the card greys, so it could never turn
  red. 46047's lag stepped later on 2 Nov (by H+25: 40–56% a week before,
  14–23% after). The first version added
  `source interval + 2 × collection interval` to the reading on screen instead,
  which charged a tide sample due in ninety seconds a full six minutes and then
  twenty more as slack — **over twenty minutes of countdown for a source that
  publishes every six.** There is no slack term now: the external trigger lands
  on time to the second, so a missed collection is a real failure and the card
  should say so. **46232's `:26`/`:56` is STANDARD MET**, a different product in
  `data/observations/` that no card reads; the Now tab's swell is the hourly
  directional spectrum.
- **Past `STALE_HOURS` (3 h) a LIVE card's numbers go grey** (owner's call,
  2026-10-25; `agedAttr`, flipped by `tickDue` on the reader's clock, the
  build's `stale` a floor): every such text one shade, `--faint` — a
  secondary train's heading within a few steps on both themes, so secondary
  rows lose their fade — weights kept, and back to normal when a newer
  reading lands. Each card its own source: break tabs and 46232's reading by
  46232's spectrum, 46047 and 46086 by their own, Wind (value and each
  break's line) by KNZY, Tide's height by the gauge. NOT the calculation
  table or Origin (right for the reading they were made from), the
  provenance, or the tide's predicted turn; on the drawing only the leading
  train's arrow (the drawing is shown only where the map cannot be drawn
  since 2026-11-16, and the map's arrows never grey). A rose frame greys only if it was itself the stale
  reading (`roseAged`): more than 3 h from its stamp to the NEXT frame's
  stamp, or to now for the newest — petals and the line under them,
  Period's bands kept in order up to `--faint` — never the rings or
  N / E / S / W. A frame replaced in time stays in ink however old it grows
  in the loop: greying frames by their age today greyed every current
  buoy's 3–6 h frames, and greying the whole rose with its newest frame was
  wrong too (owner's calls, same day). Stamps, not arrival times, by the
  owner's call.
  Red "Overdue" starts long before this, at each source's late instant.
- **A cadence promised on screen must match the trigger that keeps it.**
  `COLLECT_INTERVAL_MIN` in `forecast/now.py` feeds each Now card's countdown.
  When the cron said `*/10` and GitHub was delivering one run every four hours,
  every card called itself late against a schedule nobody was keeping — the
  countdown reported the gap between the request and reality rather than
  anything about the data. The trigger is now external, so `now.py` declares
  `EXTERNAL_TRIGGER_CRON` and `tests/test_now.py` pins the interval to it, pins
  the GitHub cron to being a slower backstop, and pins the wind offset.
  **No test can reach cron-job.org** — changing the interval there without
  changing `EXTERNAL_TRIGGER_CRON` is the one move nothing catches.
- **46232's spectra do not publish on a fixed minute.** Measured 2026-09-25 by
  bracketing each hour between the last collection without it and the first
  with it: 23Z was still absent at H+16.7 while 01Z had landed by H+15.0, so
  there is no single publication minute — it jitters across roughly **H+7 to
  H+27**. A trigger phase-locked to the swell would therefore be early on some
  hours and twenty minutes late on others; only the INTERVAL bounds staleness
  against a jittering source. The phase is spent instead on KNZY's `:52`,
  which is pinned (81 of 95 archived observations), and the `:55` run catches
  it three minutes later against a measured median of 110.
- **Keep the staleness alert** — no new observation in 48 hours, notify. A
  silently dead collector loses days that cannot be recovered. It did not
  visibly fire for 46232's 16-day outage; **partly explained** (BRIEFING §8):
  `health.newly_dark` deliberately suppresses anything dark longer than
  2 × 48 h, so the alert had 09-01 to 09-05 to be seen and has been silent by
  design since. Whether it was ever *delivered* in that window is still
  unchased. A station that had never reported at all had no date to age from
  and alerted forever; `first_checked_utc` fixes that. **The directional
  spectra are checked too, file by file** (`staleness.spectra_report`, since
  2026-10-05): the standard met keeps a station "live" on any column, and
  46086 reported wind for ten days after its wave sensor stopped on
  2026-09-25 with nothing noticing. A spectrum newly past 48 h alerts once; all
  of them stale is a dead spectra collector. **So are the wind stations' live
  files and NWS San Diego's discussions** (`staleness.wind_report`,
  `discussions_report`, owner's call 2026-12-11): KNZY had never been
  watched, and the wind-regime box will stand on all seven stations. Not the
  IEM history backfill, and not the warnings, which are event-driven.
- **GitHub Pages caches for ten minutes and you cannot change it.** Measured on
  the live bundle 2026-09-25T15:48:58Z: Pages serves through Fastly with
  `Cache-Control: max-age=600`, and Pages exposes no header configuration, so
  this cannot be fixed on the publishing side. Ten minutes of permitted
  staleness against a ten-minute collection cadence means a cache HIT can hand a
  reader a `now.json` one whole collection behind — and its age line would be
  honest about a reading that had already been superseded. So every payload
  fetch carries a `?v=<epoch ms>` (`fresh()` in `app/forecast.html`): a distinct
  URL cannot be answered from any cache by definition, which turns a policy we
  do not control into arithmetic we do. `cache: "no-store"` stays alongside it —
  the parameter defeats shared caches, `no-store` defeats the browser's own, and
  they are different caches. **The sample that confirmed the mechanism was
  itself a MISS** (`Age: 0`, `x-cache: MISS`, `Last-Modified` 3m14s before
  `Date`), so `no-store` was honoured there; the reason to fix it anyway is that
  honouring a client `no-cache` is Fastly CONFIGURATION rather than a guarantee,
  and says nothing about what another edge node holds for the next reader.
- **Egress from a Claude session is policy-controlled and changes mid-session.**
  A 403 at CONNECT is a denial, not throttling: check
  `$HTTPS_PROXY/__agentproxy/status`, report the blocked host, do not route
  around it. See `collector/probe_mop.py:DENIAL_NOTE` and BRIEFING §8.
- **CSULB Shark Lab's ERDDAP is a nightly copy, with gaps and every row
  twice** (measured 2026-10-20 to -29, BRIEFING §47): the lab downloads
  from Innovasea once a night, a whole UTC day the next day; days go
  missing for good (October 2026 at both Coronado hubs: 11 of 28); and
  every status and detection row is stored twice, as exact copies. So
  `collector.sharklab` re-reads a trailing 72 h, keeps each reading once,
  never fills a gap, and counts a stamp that comes back changed rather
  than overwriting it. It is plain http
  (`erddap-public.csulbsharklab.org`), denied from a session, and not in
  the staleness alert: a 48 h alert would fire every night.
- **The county's beach water site is an OutSystems app read through its own
  screen services** (BRIEFING §48, `collector.probe_beachwater` runs 1–8):
  the pages are a 2 KB shell; `collector.beachwater` reads the module's
  scripts from `moduleservices/moduleinfo` EVERY collection for each
  aggregate's API version (they change when the county redeploys), and
  calls each as the SCREEN its block is shown on (`BLOCKS`: a block's own
  name is refused "No role validation found"), the paging as
  `inputParameters`, the anonymous CSRF token; a refusal comes back inside
  an HTTP 200, so the body is read. Samples filter by `StationIdFilter`
  (SiteId is ignored and every station came back), and only a station's
  own rows are filed under it; the posting report pages past 1,000 rows
  and lists an event once per beach group, its free text differing.
  Positions come from `HomeBlockNew.GetSiteById`, every site in one call;
  `SampleBlock.GetSiteById` has the same fields and answers 0.0, 0.0.
  Probe allow-list only: run 3's deny-list let a server action named
  MigrateSample through (refused for want of a role). Denied from a
  session until the environment allowed the host (by 2027-01-01); the
  archive's one writer is still Actions. Not in the staleness alert. What the
  county says of an event is in `BlockMarkup.GetEventsList` only while the
  event is in force, so a missed text is not recoverable (§48c). **Read EVERY collection** (owner's
  request, 2026-10-31, after colleagues saw South's advisory before the
  page did): at the old 30 min floor reads landed 30–40 min apart, and the
  site itself showed the 30 Oct advisory 23–53 min after its own issue
  time (absent at the 23:05Z read, there at 23:35Z; BRIEFING §48b). The
  block scripts are fetched again only when their manifest version changes
  (`Client.start`'s cache, `scripts` in state.json): a read is ~16
  requests (~12 and ~3 s before the four notices).
- **A 404 that used to mean one thing can start meaning another.** NCEP dropped
  the per-station GFS-Wave bulletin files between 2026-09-15 and 2026-09-16;
  the data moved to `gfswave.tHHz.bull_tar` in the same directory. The archive
  job read the 404 as "NCEP skipped this cycle" and went silently to zero rows
  for three days. `collector.gfswave` now checks the tar before believing a
  404. Same shape as the staleness alert missing 46232's outage: the monitoring
  watched for the failure it expected. And the reverse (2026-09-30): on the
  NEWEST cycle a 404 almost always means "not out yet" — 46232's bulletin
  lands ~5 h 25 min after the nominal time, the directory filling over an
  hour — so `live.fetch_latest` says the run is not published yet and which
  run it is showing, rather than printing the URL. Its spectral tar can land
  after the bulletin (2026-10-22 12Z), and `live.fetch_spectra` says that too;
  no spectrum note carries a URL (it ran past the card on a phone), the build
  log keeps it. The build's notes show on the Forecast tab only, in greys
  under a warning triangle (owner's call, same day): LIVE is measurements.
- **Retry what a build loses for its whole life, not what the next
  collection fetches again.** `common.retrying` (owner's request,
  2026-10-15) tries the NWS grid three times and GFS-Wave's spectral tar
  twice on a 5xx, 408/429, reset or cut stream: a failed fetch cost a whole
  build its local chop (2026-10-12 02Z) or put it on partitions (2 of 158
  builds). Never a 404, never a proxy's refused tunnel (BRIEFING §8,
  `common.is_transient`), and never the tar's timeout, which at 600 s would
  run a second try past forecast.yml's 15 minutes. KNZY, CO-OPS, NDBC's
  spectra and the b-decks are NOT retried: each collection re-reads a
  trailing window (6 h, 24 h, 45 days, the whole file), so a miss is filled
  ten minutes later; NDBC's standard met and the GFS/GEFS bulletins keep
  their own older retries.
- **The production workflows run on plain Python, and a test holds them to
  it.** collect-beach-inputs.yml, forecast.yml and every job that installs
  nothing run their `python -m` modules on the runner's bare interpreter;
  numpy, contourpy and shapely exist only in the precompute jobs and the test
  job. On 2026-11-12 (#218) forecast.mapdata imported a helper from
  seabedvector, which loads numpy, from inside a function: the tests passed
  (they have numpy), every publish failed for two hours, and every LIVE card
  went overdue. `tests/test_workflow_runtime.py` walks every import a
  bare-Python workflow module can reach, function-level ones included, and
  fails on any third-party one not in `ALLOWED` (each with its reason), and
  runs the collection's publish under `python -S`, with no site-packages.
  **A run that did not publish is red**: the collection's publish step is not
  continue-on-error, as the forecast job's never was. Every step before it is
  isolated ON PURPOSE (one source's outage must not cost another's data, and
  the archive is committed first), but the publish is the last step and
  nothing expected fails there. That two hours stayed green; the overdue cards
  were the only sign. And `forecast.now`'s exit 1 for a dark 46232 no longer
  skips the rest of its step (the measured hours, the wind and tide charts,
  Origins), which `set -e` did.
- **A queued run of a single-writer job must start from the branch's tip.**
  `actions/checkout` checks out the TRIGGERING commit; series-archive.yml's
  runs queue behind each other, so a queued one rebuilt on a base from before
  the run ahead pushed, and its rebase conflicted on that run's rebuild of the
  same file (3 of 25 runs, 10-12 Nov). It checks out `github.ref_name`.
- **A rejected push of an append-only log re-appends; it never rebases.**
  Measured 2026-09-26: the forecast build and the shown-hours seed both
  appended to one JSONL, the rebase conflicted, and the old retry loop
  (`git pull --rebase ... || true`) pushed an unchanged HEAD, read
  "Everything up-to-date" as success and lost the build's rows. `forecast.yml`
  and `seed-shown.yml` now reset to the new tip and re-run their idempotent
  append; `model-bias.yml` aborts loudly. The same `|| true` loop is still in
  the other collectors' workflows, where each file has a single writer.
- **A collection that cannot save its rows is red, and a checkout one commit
  deep is only ever fetched one commit deep** (owner's request, 2026-12-24).
  collect-beach-inputs.yml had both faults of the two entries above, and a
  single writer did not save it from them: a queued run started on the commit
  that triggered it, from before the run ahead pushed, so both added rows to
  the same files. The rebase conflicted, `|| true` carried on, and the push
  said "Everything up-to-date". Read from the logs: 2 of 100 collections to
  24 Dec lost their save so (24 Dec 00:05Z and 05:55Z), both green; the second had the county's two corrected water quality results,
  which the 06:05Z run read again.
  And `git pull` in that checkout, after a pull request had merged with a
  merge commit, fetched the whole history the merge reaches: 10.5 minutes in
  each of the two collections that overlapped a merge (#321, #322), the page
  waiting on it with the job's 15-minute limit near. Reproduced from a
  session: over 578 MB and unfinished at 30 s, against 53 MB and 11 s at
  `--depth=1`; with no merge between, the two cost the same.
  Now it checks out `github.ref_name`, and a rejected push puts the run's one
  commit on the new tip (`fetch --depth=1`, `cherry-pick`); rows another
  commit changed too are a red run naming the files, never overwritten.
  `tests/test_workflow_runtime.py` runs the step itself against a repository
  with a history. The working tree moves to the new tip, as the rebase moved
  it, so the publish after it ships the newest page.
- **CO-OPS's corrections to the measured tide are applied and logged, as
  NDBC's are.** Until 2026-12-09 `collector.tide` kept the first value served
  for every 6-minute sample and dropped every re-read. On 13 Nov CO-OPS
  replaced 22 of 9410170's samples (11:36–14:36Z: +27 / +52 / +52 cm over a
  sensor fault in a squall, 19 more 0.2–2.0 cm low from 12:54), and the
  archive kept the fault. Measured 2026-12-09 against CO-OPS's current
  products: those 22 are the only differences in 19,761 samples; all 2,164
  hourly predictions and 337 turns match; CO-OPS had verified through
  31 Oct (October already verified on 2 Dec), and none of the 10,632 verified
  samples differs from its first-served value. When the 13 Nov correction was
  made cannot be recovered, only "by 2 Dec"; the 22 are still preliminary,
  so whether verification changes a corrected value is still open.
  Owner's picks, 2026-12-09:
  - every run re-reads 24 h; the collection starting in 00:00–00:09Z re-reads
    93 days in three 31-day requests (`DEEP_REREAD_DAYS`, `REQUEST_DAYS`);
    a missed slot waits a day, and a change made later than 93 days is
    missed;
  - a changed value overwrites the stored one, and the old one goes to
    `data/revisions/9410170_observed.csv` (NDBC's columns plus `quality`,
    CO-OPS's `p`/`v` on the new value); the observed file keeps its columns
    and its row order, so a correction rewrites only its own lines;
  - a sample CO-OPS withdraws (absent from a response that has samples on
    both sides of it) becomes a gap, logged with an empty `new_value`: the
    opposite of NDBC's rule. More than 10 in one run is refused whole and the
    tide step fails, so a truncated response cannot empty the archive; any
    failed request fails the whole re-read for the same reason;
  - a re-read adds new samples but never older than the archive's first;
  - the 22 are corrected by the collector's first deep re-read after merge,
    on Actions: `collect-beach-inputs.yml` stays the one writer of both
    files, so its rebase loop stays safe;
  - `first_seen_utc` is when a timestamp entered the archive, never
    rewritten, not when the stored value was known: the value known at T is
    the `old_value` of any revision observed after T;
  - predictions and turns stay as first served: they record what the
    forecast used.
  On CO-OPS's corrected 22, `tiderate.measure`'s ordinary days are unchanged
  (5 of 19,036 against after the turn rule); storm hours' scatter falls from
  7.48 to 4.46 cm and their own motion from 24.0% to 22.7% (ordinary 1.9%).
  `tidesite.anomaly` reads on-the-hour samples only: two of the 22, about
  0.03 cm on 13 Nov's 72 h mean. The tide chart's history
  (`windtide.tide_slots`, `departure_slots`) and `data/series` redraw with
  the corrected values; `tidephasewording.turns_seen` replays the turns as
  first seen but the departure on current values.
- **NDBC's revisions are logged once per transition, never per sighting.**
  `collector.archive` keeps a withdrawn value in the observations file (a
  published value is never replaced by a blank), so the stored cell cannot
  say it was withdrawn. Until 2026-12-19 every run that re-fetched the
  45-day window logged every withdrawn cell again: 46047's log reached
  2,010,081 rows, 3,957 of them distinct, grew about 37 KB a run, and at
  100.01 MB GitHub refused the push (from about 13:05Z that day, so
  collect-beach-inputs.yml went red every run and the site went stale).
  Fixed the same day: the log's newest row for a cell is its state; a blank
  already logged is not logged again, and a withdrawn value NDBC publishes
  again is logged (`""` to the value), so a second withdrawal is a new row.
  The three logs collect-beach-inputs.yml writes (46047, 46086, 46232) were
  collapsed to each transition's first sighting: every dropped row repeated
  its cell's previous row in the very next run that logged anything, so no
  return-and-withdraw was hidden, and the newest row per cell is unchanged.
  The full logs are in git history at b5647be. collect.yml's stations were
  left as they were (another writer; owner's call).
- **`data/series/` is derived and tracked, and that is not a breach either.**
  The chart's zoomed-out views need every archived hour through today's chain;
  at 0.18 s an hour a year is ~26 minutes, so a collection cannot rebuild it
  and the page cannot wait for it. `series-archive.yml` rebuilds it whole
  (35 s for 1,309 hours on four workers, measured 2026-09-27; a year is about
  five minutes) daily, on chain changes, and when asked. Deterministic, so an
  unchanged chain commits only new hours: ~0.9 MB a year. It is never mixed
  with another chain: every collection checks it against the week it has just
  rebuilt plus eight older hours, and on disagreement `series_all.json`
  carries no hours, the page says the earlier hours are being rebuilt, and the
  collection dispatches the rebuild. A stored gap that has since landed is the
  archive behind, not the chain moved, and does not count.
- **`data/live/` is gitignored, and that is not a breach of "data is tracked".**
  That rule guards the irreplaceable NDBC archive and the collected series; a
  forecast rebuilt every cycle from committed inputs is neither, and the public
  delivery repository's history is already the record of what was shown.
  Committing it cost ~460 MB of git objects a year (BRIEFING §15).
- **A total is not a validation of a mapping.** The WW3 direction axis descends;
  reading it as ascending scrambled which heading each energy bin sat at and
  still integrated to exactly the right Hs. Only a *located* quantity — the
  spectral peak, against the bulletin's dominant partition — caught it.
  BRIEFING §15.
- **A test that measures the archive grows with it, so it must never be
  quadratic in it.** Measured 2026-10-12: the suite took 347 s, 285 s of it in
  30 tests, and the two worst scanned a whole series once per sample — the
  tide-direction pin (85 s → 0.09 s by bisection) and `tidesite.measure`
  (20 s → 0.5 s, `interpolate` rebuilt its stamps every call). Both gave
  identical results after the fix. `tests/conftest.py` reads the ensemble
  archive once a session rather than once per `live.build`, and `tests.yml`
  runs on every core (`-n auto`): 49 s on four. Check `--durations` before
  adding a test that reads `data/`.
- **The suite's time: measured 2026-12-08, re-read per call, and split three
  ways.** master's pytest step had grown to 192–373 s against the job's
  10-minute limit, on two speeds of runner: the same suite took 192 s and
  368 s eighteen minutes apart on 5 Dec. In a 4-core session: 415 s serial,
  108–122 s on four workers, 2279 tests. By what they read (serial s):
  the observed chain rebuilt for past hours (`now.build` through
  `measured.Rebuilder`; test_series, test_measured, test_now) 163 calls,
  124 s; `live.build` 33 calls, 115 s; fixed compute on static inputs
  (test_reefbound 34, test_trainmerge 40, test_raytrace 27) ~100 s, which
  does not grow; the page source (test_app_surface, 483 tests) 10 s.
  Nothing is quadratic. What grew was a re-read: each rebuilt hour parsed
  the whole tide archive four times (`tidesite._read` twice,
  `tiderate._read`, `now.read_measured_tide`), ~61k `strptime` an hour, 3.0
  million in one test, linear in an archive that gains 240 rows a day; and
  every `live.build` parsed every forecast-log row's stamp twice (217k) to
  keep 48 hours. conftest's ensemble cache was still hit: one read of
  `data/` per worker for 33 builds.
  **Fixed, same results:** `forecast.filememo` parses a file once per
  content, keyed on a digest of its bytes (a same-size rewrite in the same
  instant, which a modification-time key would miss, is read anew), parses
  return tuples and the readers hand back fresh lists and dicts;
  `forecastlog._parse` is memoised. Every touched reader's output on the
  real `data/`, a 48-hour `measured.build` and two `past_hours`, was
  byte-identical before and after; `tests/test_filememo.py` holds the
  readers to the file read afresh. The worst test's `strptime` went from
  2.99 M to 0.14 M calls (34 s → 16 s), the suite to 348 s serial and 98.5 s
  on four. The fixed-compute tests were left alone: they do not grow, and
  speeding them means changing `raytrace` and `nearshore.carry`.
  **Split, every test still run:** tests.yml deals the collection three
  ways (`--shard I/N` in `tests/conftest.py`, every third test to each),
  each shard on its own 4-core runner and 10-minute limit. The `pytest` job
  is the one result to wait for: green only if every shard passed and
  `tests/shardcheck.py` finds the shards' JUnit results equal to one full
  collection, each test once, so a test no shard ran fails the run. Dealt,
  not hashed: a crc32 of the id put nine of the eleven heaviest tests in one
  shard (198 s of work against 94 and 69; 131 s against 45 and 75 on CI);
  dealing gives 118, 137 and 106, and 40, 49 and 40 s wall locally; 109,
  98 and 114 s on CI's first dealt run (each ~2.5× its local time: the
  slower runner class), against 192–373 s for the whole suite in one job.
  **Rejected:** selecting tests by changed path, or a fast lane as the gate.
  Tests read `data/`, the page source and the generated wording across
  module lines, so a path map would one day skip the test that mattered,
  and a skipped test must never be how a regression is merged. **Markdown
  is no longer ignored:** five generated `.md` files are pinned by tests
  (`app/docs_wording.md`, `docs/briefing_wording.md`,
  `docs/briefing_sentences.md`, `docs/origin_wording.md`,
  `docs/tide_phase_wording.md`), and a push of one alone used to skip
  Tests. **A daily run on master** covers the data-only commits that still
  skip it: a new row or the archive's growth can turn a test red, or push
  the suite toward its limit, with no code push to show it.
- Before writing an "archive it now, history is unrecoverable" job, **check
  whether the history is actually unrecoverable.** It was for Open-Meteo. It was
  not for GFS-Wave, whose every cycle since 2021-03 sits in the NOAA Open Data
  bucket — which turned a six-month wait into an afternoon.

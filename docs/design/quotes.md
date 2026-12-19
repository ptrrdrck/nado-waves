_The quote at the foot of the forecast page: the owner's calls, how each quote was checked, and what the build has to do._

# Quotes

## What it is (owner's request and calls, 2026-11-30)

A "fun" feature, not the product: one short quote or very short poem about the
ocean, beach, surf, marine life, lifeguarding and nearby subjects, from people
well regarded in their field, shown at random at the foot of the page.

- **`app/forecast.html` only.** Not `docs.html`.
- **Below the foot line** ("Docs | Units | ◐"), with a rule above it to keep
  it apart. The foot line itself is unchanged (app_surface.md, "The foot of
  the page").
- **Unverified quotes stay out.** None are shown as "attributed".
- **No tap for another quote.** Reversed by the owner on 2026-12-18: a tap
  on the quote shows another ("Tap for another quote", below).
- The owner picks from the candidates on a private review page (below).

Proposed in the same session and not overruled, so they stand until the owner
says otherwise:

- One quote per visit, picked when the page loads, **never re-rolled by the
  data refresh** (app_surface.md, "Refresh and redraw"). The last ~10 shown are
  kept in `localStorage` (inside try/catch; harmless if missing) to avoid
  repeats.
- **The quote is never chosen by the conditions.** A flat-spell quote on a flat
  day would make the quote a comment on the forecast, which belongs to neither
  evidence chain.
- The credit shows the author, the work and its year.
- At most 240 characters, and at most 6 lines for a poem. Lines keep their
  breaks and wrap with a hanging indent.

## Round 1 picks (owner's calls, 2026-12-01)

- **Style A**: Archivo italic for the words, the credit in Barlow Condensed
  caps, then the work and year in Archivo at the faint ink.
- **42 kept** of 74. The quotes left undecided are out.
- **Three attributed quotes kept by the owner's call**, an exception to
  "unverified quotes stay out" that covers these three only:
  - Kahanamoku's "Out of the water, I am nothing."
  - Clarke's "How inappropriate to call this planet Earth when it is quite
    clearly Ocean."
  - JFK's "We are tied to the ocean…". The remarks are real, but the session
    could not read the transcript.

  Their credit says "attributed" where the work and year would go, and gives
  no year. The 1990 shown on the review page was a placeholder, not a fact.
  A test pins this list of three so no other unverified quote can follow them in.
- **The owner's note asked for:**
  - a second Thoreau
  - more surf-culture voices: champions (Slater, Florence), shapers,
    innovators, interviews

  That became round 2.

## Round 2: surf voices (2026-12-01)

Twelve more, found the same way or read at the published source:

- **Thoreau, *Cape Cod*:** "The ocean is a wilderness…" and "A man may stand
  there and put all America behind him."
- **Kelly Slater**, CNN, 29 May 2013, Nick Glass and Natasha Maguder. Three
  lines: waves as balls for dogs, the barrel as the eye of the storm, and
  "Surfing is my religion, if I have one." The page was read at source.
- **John John Florence**, "The Ocean Is Everything", World Surf League,
  1 March 2018, read at source. His "Basically," is left off the start.
- **From their own books, by search-inside:**
  - Gerry Lopez, *Surf Is Where You Find It* (2008)
  - Laird Hamilton, *Force of Nature* (2008)
  - Shaun Tomson, *The Code* (2013)
  - William Finnegan, *Barbarian Days* (2015)
- **Bob McTavish**, Liquid Salt interview by Glenn Sakamoto, read at source.
  It is undated, so the credit has no year.
- **Mark Foo**, reported in Andy Martin, *Stealing the Wave* (2007). The
  credit says "as quoted in", as Newton's says "as recorded in". Foo died at
  Mavericks in December 1994; the note says so for the owner's choice.

What did not work:

- **Florence:** the Esquire and Surfer interviews refuse automated fetches.
- **Skip Frye:** the "like playing music" line exists only on quote
  aggregators.
- **Phil Edwards's *You Should Have Been Here an Hour Ago*** (1967) has a scan,
  but the index returned nothing from it.
- **Wikiquote** has nothing for these surfers, and its API rate-limits the
  session's shared address. Its `/wiki/` pages still load.

`docs/quotes/find.py` searches the index for a phrase and keeps only hits in
books by the named creators. That is how round 2's book lines were found and
read in context.

## How each quote was checked

`docs/quotes/verify.py` against Open Library's search-inside (the Internet
Archive's full-text index of scanned books, in-copyright ones included; search
only). It splits the quote into chunks of up to 9 words. A quote passes when
one scan whose creator matches the author contains every chunk as an exact
phrase. Where the credited work is known, the scan's title has to match it as
well. Case and punctuation are ignored by the index: the wording is checked,
not the punctuation.

Checked by hand where the index could not settle it, each source recorded in
the candidate's `scan`:

- **KJV:** Wikisource.
- **Seneca:** Gummere's Loeb, vol. II (1920), the scan's own text.
- **Julius Caesar:** the 1919 Yale edition, OCR-garbled but present.
- **Newton:** Brewster's Memoirs, vol. II (1855).
- **Frost's "Once by the Pacific":** line by line. A chunk that crosses a line
  break can miss, a weakness of the chunking.
- **Cook and King:** two Cook editions.
- **Woolf's The Waves:** the 1931 first UK edition.

The script's loose creator match let three false positives through, caught by
reading each match:

- "Newton" matched a college yearbook.
- JFK matched only a JFK Library tour book.
- The SEAL saying matched only a secondary book.

**Read every match's title before believing it.**

The two sayings carry the claim "a saying of ...", not one person's words.
They count as checked because a history records them as that saying:

- The BUD/S instructors' "The only easy day was yesterday", from training at
  NAB Coronado.
- The Life-Saving Service's "You have to go out, but you don't have to come
  back."

### What the check found worth knowing

- **Dinesen.** "The cure for anything is salt water: sweat, tears or the sea"
  is a later paraphrase. Her line in *Seven Gothic Tales* (1934) is "I know of a
  cure for everything: salt water," spoken by a character.
- **Masefield.** The 1902 *Sea-Fever* reads "I must down to the seas again",
  with no "go".
- **Cousteau.** "The sea, once it casts its spell…" usually circulates
  unsourced; it is in his own *Life and Death in a Coral Sea* (1971).
- **Lindbergh.** "The sea does not reward those who are too anxious…" is
  credited to Helen Keller in anthologies; it is from *Gift from the Sea*.
- **Kabat-Zinn.** "You can't stop the waves, but you can learn to surf" is
  his (*Wherever You Go, There You Are*, 1994).

### Left out (8), with the reason in `docs/quotes/candidates.json`

- **Not traced to a source:**
  - Kahanamoku's "Out of the water, I am nothing".
  - Phil Edwards's "best surfer out there".
  - Clarke's "planet Ocean".
  - Cousteau's *Silent World* "bolted to earth".
  - Cousteau's "great unifier".
- **Paraphrased:** the popular Dinesen wording.
- **Real but not reachable from the session:**
  - JFK's America's Cup remarks (JFK Library refused the session).
  - Van Gogh's mackerel letter (the museum's edition is JavaScript only).

## Rights

Published in the US in 1930 or earlier is public domain: whole short poems
are fine. Anything later is quoted a line or two, credited (`rights:
"excerpt"`), never a whole poem. Translations carry their own copyright, so
only public-domain translations are used (Paull's Andersen, Lewis's Verne,
Gummere's Seneca, Tagore's own Gitanjali).

## The review page

A private artifact, https://claude.ai/artifact/4aRABwnfuL8RmKXBjStP4T. It holds
74 checked quotes, each with Keep/Drop, and a true-size mock of the foot at
320/390/560 px, light or dark, in three styles:

- **A:** Archivo italic, credit in Barlow Condensed caps.
- **B:** Newsreader serif. It would add a font to the page.
- **C:** quiet upright Archivo with a hanging quote mark.

The owner's picks are kept in the page's database: collection `picks`, one
document per quote id `{pick: "keep"|"drop"}`. `choices/style` holds
`{variant}` and `choices/note` holds `{text}`. They are read back with the
ArtifactData tool.

## Built (2026-12-01)

The list is every `picks` document with `pick: "keep"`: 52 of 53 (one drop).
Quotes the owner never marked are out, Masefield's among them. They were
joined on id with `candidates.json` into `app/quotes.json`, with the fields
id, text, author, role, work, year, rights, verified, scan, attributed, note;
`attributed` is an explicit boolean on every entry.

- **One data change:** `uslss-go-out` carried `rights: "public domain"` with
  year 1961 (the book recording the saying). The "excerpt after 1930" test
  caught it, so `app/quotes.json` says `excerpt`. `candidates.json` is
  unchanged.
- **Page:** `docs/design/app_surface.md`, "The quote at the foot".
- **Publishing:** `forecast/publish.py:copy_quotes`, both builds.
- **Tests:** `tests/test_quotes.py`: every field present; verified with a scan
  except exactly the three attributed ids; at most 240 characters and 6
  lines; no duplicate ids or texts; `excerpt` after 1930; the vocabulary
  test's banned words (`BANNED` in `test_app_surface.py`) absent; the foot
  line's markup pinned by hash; the fetch, the once-only pick and publish.
  `test_app_surface.py` counts the page's `no-store` fetches, now 20.
- **Measured** at 320, 390, 560 and the console on a fixture bundle: no
  horizontal overflow, the foot line's top, height and width identical with
  and without the quote; the block 79 px tall for a one-line quote at 390 and
  560, 147 px at 320 for a five-line one, 169 px in the console's 336 px rail
  for a long one. Not measured with real data (none in a session): the
  console rail's row count.

## Follow-up calls (owner's, 2026-12-01)

- **The credit is one flowing caption.** The name (Barlow Condensed caps,
  `--soft`), then ", " + the role + ". " (Archivo 12 px, `--soft`, normal
  case), then the work and, when the year is not null, ", " + the year
  (Archivo 12 px, `--faint`), or "Attributed" for the three attributed
  quotes. It wraps naturally and nothing on a line is forced. `note` is never
  shown; it stays in the data as the record.
- **No rule above the quote.** The `border-top` is gone; the margin and
  padding are unchanged, so the block's top edge sits where it did.
- **Punctuation**, in `app/quotes.json` and the same entries of
  `docs/quotes/candidates.json`; the wording is unchanged (it was checked
  against the sources ignoring punctuation):
  - An excerpt that stops mid-sentence ends with "…", no space before it,
    replacing a trailing `;`, `,` or `—`: bishop-fishhouses, carroll-walrus-sun,
    conrad-mirror, eliot-river-within, melville-pacific, shakespeare-tide,
    thoreau-wilderness. One that starts mid-sentence starts with "…"
    (cook-king-surfing).
  - Typographic marks only, never a straight ' or ": kabat-zinn-surf,
    cummings-maggie, uslss-go-out.
  - cummings-maggie and seuss-fish end without a mark in the original and are
    left as printed.
  - Credits read as sentences: works begin with a capital ("Interview with",
    "As quoted in", "As recorded in", "The instructors’ saying"); three roles
    reworded (baum-sea-fairies "writer, who wrote it in Coronado";
    tomson-another-wave "1977 world champion surfer"; lopez-where-you-find-it
    "surfer and shaper, known as Mr. Pipeline").
  - The three attributed entries' `work` is "Attributed" in both files, so the
    data matches the caption and every work starts with a capital.
- **Tests** (`tests/test_quotes.py`): no straight ' or " in text, role or work;
  text ends in . ! ? … ” or ’ except the two; lower-case starts begin with
  "…"; every work starts with a capital or “; every role present and not
  ending in punctuation; the caption carries the role and never the note;
  `.quote` has no border; and `app/quotes.json` agrees with `candidates.json`
  entry by entry on text, role and work.

## Round 3: from the owner's two seeds (2026-12-17)

**Owner's request:** the Coast Guard's "the sea yields to knowledge", shown in
Latin with its English if the original is Latin; Buffett's "only when the tide
goes out do you discover who's been swimming naked"; and more found from those
two. Seventeen candidates are on the review page under "New" (batch 3 in
`candidates.json`), awaiting the owner's picks.

**Owner's rule (2026-12-17): a quote that fails verification is never dropped
automatically.** The session gives its loose evidence (who carries it, from
when, what was and was not found) and the owner decides whether it is strong
enough to show as attributed. `verify.py` now says so and reports a `status`
for each candidate:

- `verified`: the author's own scan has every chunk.
- `loose`: other books carry the whole quote; `loose` lists them, earliest first.
- `untraced`: no one scan carries the whole quote.

A loose candidate's `evidence` holds the case in words, and on the review page
"Keep" on it means keep as attributed.

### The two seeds, corrected at source

- **The motto is the Coast Guard Academy's**, not the service's. *Scientiae
  cedit mare* is in the Academy's own 1930 yearbook, *Tide Rips*, glossed
  "Knowledge rules the Sea". "The sea yields to knowledge" is the rendering in
  Coast Guard histories from 1962 on (Bergaust, Bloomfield, Ostrom). The
  service's motto is *Semper paratus*, also a candidate.
- **Buffett's printed wording differs from the popular one.** The 1992
  chairman's letter (dated 1 March 1993), read at berkshirehathaway.com, has
  "It's only when the tide goes out that you learn who's been swimming
  naked." The 2001 letter rewords it ("you only find out who is swimming
  naked when the tide goes out"), as does 2007. The popular wording is a
  paraphrase, as Dinesen's was. The 2001 letter also has the "Noah rule"
  ("Predicting rain doesn't count; building arks does"). It is a candidate,
  flagged because it is about forecasting.

### Found from them

- **Latin with public-domain translations** (each translation 1930 or
  earlier):
  - Horace, *Epistles* I.xi (Fairclough)
  - Virgil, *Aeneid* I.203 (Fairclough)
  - Ovid, *Ars Amatoria* III (Riley 1852)
  - Seneca, *De Providentia* IV (Basore)
  - Lucretius II.1 (Munro)
- **Two more Latin mottoes:** the Naval Academy's *Ex scientia tridens*, and
  Verne's *Mobilis in mobili*. Verne leaves the motto untranslated; "Moving
  in the moving element" is the usual gloss.
- **In English:**
  - Pompey's "To sail is necessary; to live is not", as recorded in
    Plutarch (Perrin). The Greek is the original; the Latin *Navigare
    necesse est* is a later rendering, so it is not shown as the original.
  - Bacon's "ill discoverers"
  - "A smooth sea never made a skilful mariner", a proverb by 1840 that is
    often credited to Franklin Roosevelt
- **Loose, for the owner:**
  - **Livy**, "Anyone can hold the helm when the sea is calm": the Latin is
    Livy XXIV.8. The English circulates under Publilius Syrus's name, and
    no translation carrying it was found.
  - **Maury**, "There is a river in the ocean": quoted as his from 1857 on,
    but his 1855 book is not in the index.
  - **"The sea is selective…"**: only Scott Kelly's *Endurance* (2017) and
    one later book, neither naming an author. The credit to Riesenberg is
    not traced.
- **Verified by hand where the index's chunking missed:** Virgil, Lucretius
  and the mottoes. The scan or page is recorded in `scan`.

### Showing Latin

Entries with Latin carry `original`, the Latin as written, and `text`, its
English. The review page mocks two layouts for the owner's choice, saved in the
page's database as `choices/latin`:

1. The Latin in the quote's italic, with the English under it, upright.
2. The English first, with the Latin under it, smaller and fainter.

Not built yet: the page, `app/quotes.json` and `tests/test_quotes.py` change
after the owner's picks. The 240-character limit should count `original` and
`text` together, and the 6-line limit their lines together. Ovid at 213 and
Lucretius at 195 are the longest.

### Round 3 built (owner's picks, 2026-12-17)

**Latin layout 1** (the Latin first). **Eight kept:**
- `uscga-scientiae`
- `usna-tridens`
- `buffett-naked`
- `horace-caelum`
- `pompey-navigare`
- `bacon-discoverers`
- `verne-mobilis`
- `riesenberg-selective`, kept as attributed on its loose evidence

Round 3's undecided quotes are out, as in earlier rounds: Semper paratus,
the Noah rule, Livy, Virgil, Ovid, Seneca, Lucretius, Maury and the proverb.
`app/quotes.json` now holds 60.

**Data and page:**
- `app/quotes.json` gains `original` on every entry, null for all but the
  three Latin ones.
- `usna-tridens` is `excerpt` there because its record date is 1958, as
  `uslss-go-out` was. `candidates.json` is unchanged.
- `candidates.json` gives Riesenberg `attributed: true` and the owner's reason.

**Tests** (`tests/test_quotes.py`):
- the attributed set is the four, named
- the 240-character and 6-line limits count the Latin and the English together
- `original` must agree with `candidates.json`
- the renderer must draw the Latin before the English

## Tap for another quote (owner's call, 2026-12-18)

The owner reversed "no tap for another quote": a tap on the quote shows a new
one. They asked for options for the transition, with the out and the in as two
styles and at least one where the letters disintegrate.

**The options page** was a private design canvas ("Quote transitions"): a
390 px mock of the foot in the page's tokens. It offered five outs and five
ins to mix: Blown sand, Cliff fall, Foam, Ebb and Wipeout out; Settle, Swell,
Surface, Wet line and Swash in. It also had five suggested pairs, light and
dark themes, and a slow-motion speed.

**Blown sand stuttered** for the owner ("starts, pauses, then finishes
quickly"). Measured in headless Chromium:
- It animated four blurred, recoloured shards per letter: 580 animations for
  a 145-character quote and 1,010 for a long one.
- It ran at 20 to 30 frames a second and froze for up to 400 ms on the long
  one, while its clock ran on.
- Redrawn as grains on one canvas, it held 60 frames a second, and stayed
  near 60 with the CPU slowed four times.
- Cliff fall used the same shards. It was smooth at full speed but dropped
  frames at four times slower.
- The other eight held 60 frames a second at four times slower.

The owner picked neither disintegration.

**The pick: out Wipeout, in Swell.**
- **Wipeout:** each word pitches forward over its own base (`rotateX` to
  -95 degrees, fading after 55%), word after word, 520 ms each, at most 55 ms
  apart and 900 ms in all. The credit fades with a 2 px blur.
- **Swell:** a crest runs along each line, lifting the letters (from 14 px
  below, overshooting 3 px, 640 ms), 480 ms across a line, each line 240 ms
  after the one before. The credit rises 4 px into place at 550 ms.
- 80 ms pass between the two. The block's height eases between the two
  quotes over 320 ms.

### Built (2026-12-18)

- **One clear button over the whole quote** (`.qnext`, labelled "Another
  quote"), so a tap on the words or the credit asks for the next.
  - The words stay a blockquote and the credit a figcaption to a screen
    reader. `.qlive`, a polite live region, reads the new quote out.
  - The focus ring is the page's, `--surf`. The tap flash is already off
    page-wide.
  - Text in the quote can no longer be selected with a pointer.
- **A pick on a tap** skips the last ten shown, as at load, and is never the
  quote in view. Nothing else in the page calls it: the data, a refresh and a
  redraw still never change the quote.
- **Taps while a quote moves are ignored.** A reader who asks for less motion
  gets a 150 ms fade out and in, with no Wipeout or Swell.
- **The moving quote is a copy laid over the text.** Splitting the text
  itself into word and letter spans lost its kerning and moved words between
  lines. Measured over all 60 quotes at 320, 390 and 560: 3 of 180 gained a
  line while split, so the text would have jumped when joined back.
  - Each piece was placed from a Range's box: its left, its top, and its
    height as the line height. WebKit rounds that box to whole pixels, so
    since 2026-12-19 the place is worked out exactly ("Fixed on the
    iPhone", below).
  - The text is hidden under the copies and shown again as they go.
  - A word the line breaks after its hyphen ("surf-bathing" at 390) is a
    piece on each line.
  - f's ligatures (fi, fl, ff, ffi, ffl) move as one letter, as the text draws
    them.
  - Screenshots of the copy against the text, all 60 quotes:
    - letters: identical at 320 and 560; under 0.7 grey levels mean
      difference at 390 (three times density)
    - words: under 1.1 grey levels everywhere
    - no pixel more than 80 levels apart in either
- **The tap stops at the button.** Every tap on the page in view schedules
  the waiting page's redraw about 300 ms later. For a quote that redraw does
  nothing (the foot's copy follows the quote by itself), and it cost an 83 ms
  frame in the middle of the Wipeout, with the CPU slowed four times. The
  page's own handlers are unchanged.
- **Measured in Chromium** at 390, three times density, on the four longest
  quotes:
  - At full speed: 60 frames a second, no frame over 17 ms.
  - With the CPU slowed four times: one frame of 67 to 84 ms at the hand-over
    from Wipeout to Swell, when nothing is moving.
  - Not measured here: an iPhone (WebKit). See "Fixed on the iPhone",
    below.
- **In the browser** (320, 390, 560 and the console):
  - the button covers the block exactly
  - a second tap during a transition is ignored
  - Enter on the focused button works
  - the live region reads the new quote
  - the foot's copy on the waiting page matches
  - nothing overflows the screen
  - with less motion, a tap takes about 400 ms
- **Tests** (`tests/test_quotes.py`):
  - the one listener is the button's click
  - nothing else calls the tap or the pick
  - the transition is Wipeout and Swell, with the busy guard and the
    reduced-motion fade
  - the moving quote is a copy over the text, with the ligature rule
  - the hanging indent belongs to the lines alone
  - the button, its label and the live region

### Fixed on the iPhone (owner's call, 2026-12-19)

The owner found the transition jumpy at the start and end of the moves on
their iPhone. CLAUDE.md asks for a diagnostic before code for a bug seen only
on the phone, so one was built: `lab/quote.html` on the forecast repo, the
published page plus a lab panel. It showed two causes, and the owner picked
"Exact + room" as the fix.

**1. The copies sat up to a pixel off the text.**
- WebKit gives a Range's box in whole CSS pixels. On the owner's iPhone, all
  96 letters of a quote started on a whole pixel, 0 to 1.07 px left of
  where canvas measures the letter. That is up to 3 device pixels.
- So the words hopped as the Wipeout took over from the text, and the letters
  hopped back as the Swell gave the text back. Chromium gives fractional
  boxes, which is why the screenshot checks above passed.
- **The fix.** Where all of a line's Range boxes are whole pixels (WebKit),
  a piece now sits at its line's content edge (with the hanging indent on
  the first row), plus the canvas width of its row up to the piece's end,
  less the piece's own width.
  - Measuring to the piece's end counts the kerning with the letter before.
    The first try measured only to the piece's start, and "Yo" and "f." still
    showed red and cyan on the phone.
  - Its top is its row's, at the line's own line height, so its baseline is
    the text's.
  - Where the boxes are not whole pixels (Chromium), the Range's box is the
    place, as before. There the canvas puts the space after "k" half a pixel
    to the right of where the text has it, so the canvas placement cost
    Chromium a mean of 2.0 grey levels at 320. WebKit's canvas agreed with
    its text to the pixel.
  - The Range finds the rows, comparing its tops with each other. It stands
    in for any piece where the canvas strays more than 1.5 px from it (a
    font not yet loaded, say).
- **Measured** in Playwright WebKit and Chromium: all 60 quotes at 320, 390
  and 560, three times density, words and letters. The copies were
  screenshotted against the text.
  - WebKit: worst mean difference 0.15 grey levels, no pixel more than 80
    levels apart. As shipped it was 2.9 to 6.6, with thousands of such pixels
    in a quote.
  - Chromium: the same, worst mean 0.15 and no pixel more than 80 levels
    apart.

**2. The moving letters were cut on their right.**
- The page loads Archivo upright only, at four weights and no italic. WebKit
  slants the upright letters itself, and the slant reaches past each letter's
  box.
- A moving copy is a layer of its own, and on the iPhone it was cut at its
  box. The right edges filled in when the layer went at the end of the Swell.
- The lab held the copies as moving layers, still, for 8 s: the edges were
  cut without room and whole with it. Linux WebKit never cuts them, so this
  is confirmed on the phone only.
- **The fix.** Each copy (`.qfly span`) is padded .3em either side and moved
  back by as much, so its letters stay put and the slant fits in its box.
- A test pins that the fonts still load no italic. If an italic Archivo is
  ever added, the room may no longer be needed.

**Not the cause: the pager's refit.** The 320 ms height ease resizes the
page every frame, and the pager's ResizeObserver refits the pager every
frame.
- In Linux WebKit that doubled the frame time.
- On the owner's iPhone every variant had the same two ~45 ms frames at the
  Swell's start, with the refit or without. That is the frame that builds the
  letters. The refit is unchanged.

**Tests** (`tests/test_quotes.py`) pin:
- the canvas placement for whole-pixel boxes, with its kerning
- the Range's box otherwise, and the Range standing in when the canvas strays
- the row's line height
- the room
- the fonts without italic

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
- **No tap for another quote.**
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

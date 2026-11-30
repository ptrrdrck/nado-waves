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

## For the build

- **The record:** `app/quotes.json`, the kept quotes only, with the fields in
  `docs/quotes/candidates.json` (text, author, role, work, year, rights,
  scan).
- **Publishing:** `forecast/publish.py` copies it into the bundle. The page
  fetches it once, after everything else has drawn, with `?v=` and
  `no-store` (infrastructure rule). A failed fetch shows no quote and no
  error.
- **Tests:**
  - every entry has its fields and `verified: true` with a scan
  - at most 240 characters and 6 lines
  - no duplicate ids or texts
  - `rights` is "excerpt" for anything after 1930
  - the vocabulary test's banned words are absent from the quotes too
  - the foot line's layout is unchanged
- **Docs:** an app_surface.md section pointing here.

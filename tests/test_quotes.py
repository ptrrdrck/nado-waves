"""The quote at the foot of app/forecast.html (docs/design/quotes.md).

`app/quotes.json` is the owner's kept picks. The rule behind these tests is
that nothing goes on the page as a quote that was not read in a source, except
the three the owner kept by name as "attributed".
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from forecast import publish
from test_app_surface import BANNED, SOURCE

ROOT = Path(__file__).resolve().parent.parent
QUOTES = json.loads((ROOT / "app" / "quotes.json").read_text(encoding="utf-8"))
FIELDS = ("id", "text", "original", "author", "role", "work", "year", "rights",
          "verified", "scan", "attributed", "note")
# The owner's exception to "unverified quotes stay out": these, and no other,
# may be unverified, each kept by name on its loose evidence (three on
# 2026-12-01, Riesenberg's on 2026-12-17). Their credit reads "Attributed".
ATTRIBUTED = {"kahanamoku-nothing", "clarke-planet-ocean", "jfk-tied-to-ocean",
              "riesenberg-selective"}
# The foot line as master had it before the quote: the quote sits below it
# and changes none of it.
FOOT_LINE_SHA256 = "a11450d6646e164203a75ca179ffcc9b6d66d509e3cc6647c197ee9560663584"


def test_there_are_quotes():
    assert len(QUOTES) >= 40


def test_every_field_is_present():
    for q in QUOTES:
        assert set(q) == set(FIELDS), q["id"]
        assert isinstance(q["attributed"], bool), q["id"]
        for f in ("id", "text", "author", "role", "rights"):
            assert isinstance(q[f], str) and q[f].strip(), (q["id"], f)
        # The year may be null (McTavish's interview is undated); the work never.
        assert q["year"] is None or isinstance(q["year"], int), q["id"]
        assert q["work"], q["id"]


def test_verified_with_a_scan_except_exactly_the_attributed():
    assert {q["id"] for q in QUOTES if q["attributed"]} == ATTRIBUTED
    for q in QUOTES:
        if q["id"] in ATTRIBUTED:
            assert q["attributed"] is True and q["year"] is None, q["id"]
        else:
            assert q["verified"] is True and q["scan"] and not q["attributed"], q["id"]


def test_at_most_240_characters_and_6_lines():
    # The Latin and its English are shown together, so they count together.
    for q in QUOTES:
        shown = [q["text"]] + ([q["original"]] if q["original"] else [])
        assert sum(len(t) for t in shown) <= 240, q["id"]
        assert sum(len(t.split("\n")) for t in shown) <= 6, q["id"]


def test_no_duplicate_ids_or_texts():
    ids = [q["id"] for q in QUOTES]
    texts = [re.sub(r"\W+", " ", q["text"]).lower().strip() for q in QUOTES]
    assert len(set(ids)) == len(ids)
    assert len(set(texts)) == len(texts)


def test_anything_after_1930_is_an_excerpt():
    for q in QUOTES:
        if q["year"] is not None and q["year"] > 1930:
            assert q["rights"] == "excerpt", q["id"]


def test_the_banned_vocabulary_is_absent_from_the_quotes():
    for q in QUOTES:
        blob = " ".join(str(q[f]) for f in ("text", "author", "work", "note")).lower()
        for word in BANNED:
            assert word.lower() not in blob, (q["id"], word)


def test_the_foot_lines_markup_is_unchanged():
    nav = re.search(r'<nav class="links".*?</nav>', SOURCE, re.S).group(0)
    assert hashlib.sha256(re.sub(r"\s+", " ", nav).encode()).hexdigest() == FOOT_LINE_SHA256
    # ...and the quote sits after it, in its own element.
    assert SOURCE.index("</nav>\n  <!-- The quote") > SOURCE.index('<nav class="links"')
    assert '<figure class="quote" id="quote" hidden></figure>' in SOURCE


def test_the_page_fetches_it_fresh_and_picks_on_load_and_on_a_tap():
    assert 'fetch(fresh(QUOTES_SOURCE), {cache: "no-store"})' in SOURCE
    assert SOURCE.count("loadQuote") == 2  # its definition, and once in the boot chain
    # localStorage only inside try/catch. Since 2026-12-18 a tap on the quote
    # shows another (owner's call, reversing "no tap for another quote"): the
    # one listener is its button's click, and nothing else in the page calls
    # the tap or the pick -- never a refresh, a redraw or the conditions.
    block = SOURCE[SOURCE.index("function loadQuote"):SOURCE.index("// Before the data: the foot")]
    assert "localStorage" not in block and "stored(QUOTE_KEY)" in block and "store(QUOTE_KEY" in block
    assert block.count("addEventListener") == 1
    assert 'next.addEventListener("click", (e) => { e.stopPropagation(); quoteNext(); });' in block
    assert SOURCE.count("quoteNext") == 2  # its definition, and the listener
    assert SOURCE.count("quotePick(") == 3  # its definition, the load and the tap
    # Never the quote in view, and the last ten are still skipped.
    assert "q.id !== QT.id" in block and 'QUOTE_KEEP = 10' in SOURCE


def test_a_tap_wipes_the_quote_out_and_swells_the_next_in():
    # The owner's pick from the options page (2026-12-18): out Wipeout, each
    # word pitching forward word after word; in Swell, a crest running along
    # each line lifting the letters. Taps while one moves are ignored; a
    # reader who asks for less motion gets a 150 ms fade.
    block = SOURCE[SOURCE.index("function loadQuote"):SOURCE.index("// Before the data: the foot")]
    assert "quoteWipeout(box, words, cap)" in block and "quoteSwell(box, nw, nc)" in block
    assert "rotateX(-95deg)" in block and "translateY(14px)" in block
    assert "if (QT.busy" in block and "QT.busy = true" in block
    assert "prefers-reduced-motion: reduce" in block and "duration: 150" in block


def test_the_moving_quote_is_a_copy_over_the_text():
    # Splitting the text itself into words or letters lost its kerning and
    # moved words between lines (3 of 180 quote-widths gained a line). The
    # pieces are copies laid over the text where the page set it, the text
    # hidden under them and shown again as they go; a word broken after its
    # hyphen is a piece on each line, and f's ligatures move as one letter.
    block = SOURCE[SOURCE.index("function loadQuote"):SOURCE.index("// Before the data: the foot")]
    assert 'words.style.visibility = "hidden"' in block and 'if (words) words.style.visibility = ""' in block
    assert "/ff[il]?|f[il]|\\S/gu" in block
    assert "quoteLand(box, nw)" in block and "quoteLand(box, words)" in block
    assert '.quote .qfly{position:absolute;inset:0;pointer-events:none}' in SOURCE
    # The hanging indent belongs to the lines alone.
    assert ".quote blockquote > span{display:block;padding-left:1.2em;text-indent:-1.2em}" in SOURCE
    assert ".quote blockquote span{" not in SOURCE


def test_the_copies_sit_exactly_on_the_text_with_room_for_the_slant():
    # Owner's iPhone, 2026-12-19 (quotes.md, "Fixed on the iPhone"): WebKit
    # gives a Range's box in whole pixels, up to a pixel left of the letter,
    # so the copies hopped as they took over and gave back. A piece is placed
    # from its line's box and the canvas width of its row up to its end less
    # its own (the kerning with the letter before counted), where the line's
    # Range boxes are all whole pixels; where they are not (Chromium) the
    # Range's box is the place, as there the canvas puts a space half a pixel
    # off. The Range stands in when the canvas strays. And WebKit slants
    # the upright Archivo past each letter's box, so a moving copy, a layer of
    # its own, was cut at it: each copy has room either side.
    block = SOURCE[SOURCE.index("function quoteFly"):SOURCE.index("function quoteLand")]
    assert 'document.createElement("canvas").getContext("2d")' in block
    assert "whole ? x0 + (k ? 0 : indent) + wide(rowStart[k], j) - wide(i, j) : left[i]" in block
    assert "if (!(Math.abs(x - left[i]) <= 1.5)) x = left[i];" in block
    assert 'n.style.lineHeight = lh + "px"' in block and "y0 + k * lh - at.top" in block
    assert "r.height" not in block
    assert ("transform-origin:50% 100%;\n  padding:0 .3em;margin-left:-.3em}") in SOURCE
    # The fonts still load no italic: if one is ever added, the room may go.
    assert "family=Archivo:wght@400;500;600;700&" in SOURCE


def test_the_quote_is_one_button_and_reads_the_new_one_out():
    block = SOURCE[SOURCE.index("function loadQuote"):SOURCE.index("// Before the data: the foot")]
    assert 'next.type = "button"' in block and 'next.setAttribute("aria-label", "Another quote")' in block
    assert 'quoteEl("span", "vh qlive", "")' in block and 'live.setAttribute("aria-live", "polite")' in block
    # The words stay a blockquote and a figcaption, under one clear button.
    assert 'document.createElement("blockquote")' in block and 'document.createElement("figcaption")' in block
    assert ".quote{position:relative}" in SOURCE
    assert ".quote .qnext{position:absolute;inset:0;" in SOURCE
    assert ".quote .qnext:focus-visible{outline:2px solid var(--surf)" in SOURCE


def test_publish_ships_the_file(tmp_path):
    written: dict[str, int] = {}
    publish.copy_quotes(tmp_path, written)
    shipped = json.loads((tmp_path / "quotes.json").read_text(encoding="utf-8"))
    assert shipped == QUOTES and written["quotes.json"] > 0


# Owner's calls, 2026-12-01 (docs/design/quotes.md, "Punctuation and the credit").
CANDIDATES = {q["id"]: q for q in json.loads(
    (ROOT / "docs" / "quotes" / "candidates.json").read_text(encoding="utf-8"))}
# Original ends without a mark: left as printed.
NO_FINAL_MARK = {"cummings-maggie", "seuss-fish"}


def test_typographic_marks_only():
    for q in QUOTES:
        for f in ("text", "role", "work"):
            assert "'" not in q[f] and '"' not in q[f], (q["id"], f)


def test_text_ends_with_a_mark_except_the_two_printed_without_one():
    for q in QUOTES:
        if q["id"] in NO_FINAL_MARK:
            assert q["text"][-1] not in ".!?…”’", q["id"]
        else:
            assert q["text"][-1] in ".!?…”’", (q["id"], q["text"][-10:])


def test_text_that_starts_in_lower_case_starts_with_an_ellipsis():
    for q in QUOTES:
        if q["text"][0].islower():
            assert q["text"].startswith("…"), q["id"]


def test_every_work_starts_upper_case_or_with_a_quote_mark():
    for q in QUOTES:
        assert q["work"][0].isupper() or q["work"][0] == "“", (q["id"], q["work"])


def test_every_role_is_present_and_does_not_end_in_punctuation():
    for q in QUOTES:
        assert q["role"].strip() and q["role"][-1] not in ".,;:!?…—", q["id"]


def test_the_caption_carries_the_role_and_never_the_note():
    block = SOURCE[SOURCE.index("function loadQuote"):SOURCE.index("// Before the data: the foot")]
    assert "q.role" in block and '"Attributed"' in block
    assert "q.note" not in block and ".note" not in block


def test_the_quote_has_no_border():
    css = re.search(r"\.quote\{[^}]*\}", SOURCE).group(0)
    assert "border" not in css
    assert "margin:18px 0 0;padding:16px 13px 0" in css


def test_the_shipped_file_and_the_candidates_agree():
    for q in QUOTES:
        c = CANDIDATES[q["id"]]
        for f in ("text", "role", "work"):
            assert q[f] == c[f], (q["id"], f)
        assert q["original"] == c.get("original"), q["id"]


def test_the_original_is_latin_text_or_null_and_drawn_first():
    for q in QUOTES:
        o = q["original"]
        assert o is None or (isinstance(o, str) and o.strip() and "'" not in o and '"' not in o), q["id"]
    block = SOURCE[SOURCE.index("function loadQuote"):SOURCE.index("// Before the data: the foot")]
    assert block.index("q.original") < block.index('"tr tr1"')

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


def test_the_page_fetches_it_fresh_and_picks_once():
    assert 'fetch(fresh(QUOTES_SOURCE), {cache: "no-store"})' in SOURCE
    assert SOURCE.count("loadQuote") == 2  # its definition, and once in the boot chain
    # localStorage only inside try/catch, never a tap on the quote.
    block = SOURCE[SOURCE.index("function loadQuote"):SOURCE.index("// Before the data: the foot")]
    assert "localStorage" not in block and "stored(QUOTE_KEY)" in block and "store(QUOTE_KEY" in block
    assert "addEventListener" not in block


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

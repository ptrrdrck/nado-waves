"""The Tide card's phase fold, worded by the page's own code
(docs/tide_phase_wording.md, `forecast.tidephasewording`)."""

import shutil

import pytest

from forecast import tidephasewording

pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")


@pytest.fixture(scope="module")
def cases():
    return tidephasewording.render()


def test_the_doc_is_what_the_page_prints(cases):
    doc = tidephasewording.DOC.read_text(encoding="utf-8")
    assert tidephasewording.build(doc, cases) == doc, \
        "docs/tide_phase_wording.md is out of date: run python -m forecast.tidephasewording"


def test_a_line_and_up_to_three_paragraphs_never_bullets(cases):
    """Owner's request, 2026-10-11: no bullet points. The box's line is the
    phase; its fold up to three paragraphs, no headings (2026-12-21)."""

    for cid, (line, paras) in cases.items():
        assert line in ("Spring tides", "Neap tides", "Building toward springs", "Easing toward neaps"), cid
        assert 1 <= len(paras) <= 3, cid
        for body in paras:
            assert body and not body.lstrip().startswith(("*", "-", "\u2022")), cid


def test_the_headings_are_in_the_words(cases):
    """The owner's headings ("Today", "Around Oct 17", "Late October", owner's
    edit, 2026-10-11; dates month first since 2026-12-10) folded into each
    paragraph's first words (owner's request, 2026-12-21); the Moon's phase
    named "… moon" so it is never read as the calendar's."""

    line, paras = cases["10 Oct"]
    assert line == "Spring tides"
    assert paras[0].startswith("New moon is Oct 10")
    assert paras[1].startswith("Neap tide around Oct 17, coinciding with apogee")
    assert paras[2].startswith("In late October, springs at full moon (Oct 25)")
    for cid, (_, paras) in cases.items():
        text = " ".join(paras)
        assert "Around" not in text and "at last quarter (" not in text and "at first quarter (" not in text, cid


def test_the_constants_are_named_on_docs_not_in_the_text(cases):
    """Owner's edit, 2026-10-11: "by NOAA's harmonic constants" and "by the
    same constants" came out of the paragraphs; docs.html names them."""

    for cid, (_, paras) in cases.items():
        text = " ".join(paras)
        assert "constants" not in text, cid
        assert "as the tide feels it 14 h late," in paras[0], cid


def test_the_turns_are_the_upcoming_ones(cases):
    text = " ".join(cases["10 Oct"][1])
    assert "The upcoming turns show it:" in text and "CO-OPS turns" not in text


def test_the_two_tides_never_the_two_highs(cases):
    for _, paras in cases.values():
        assert "two highs" not in " ".join(paras)


def test_no_title_over_the_fold():
    page = tidephasewording.PAGE.read_text(encoding="utf-8")
    assert "Where Coronado is" not in page

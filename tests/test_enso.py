"""NOAA's El Niño status (`collector.enso`), and what stands on it."""

import io
import json
from datetime import datetime, timedelta, timezone

import pytest

from collector import enso
from forecast import departure

AT = datetime(2027, 1, 2, 4, 30, tzinfo=timezone.utc)
#: As CPC's page served it to a runner on 2 January 2027, cut round the line.
PAGE = ("<strong>EL NI&Ntilde;O/SOUTHERN OSCILLATION (ENSO)<br>DIAGNOSTIC DISCUSSION</strong><br>issued by<br>"
        "<strong>CLIMATE PREDICTION CENTER/NCEP/NWS</strong><br>10 December 2026</p>\n"
        "<strong>ENSO Alert System Status: </font>\n<font color=red>El Ni&ntilde;o Advisory</font></strong></p>"
        "<p><strong>Synopsis:</strong> A strong-to-very strong El Ni&ntilde;o is likely.</p>")


def test_the_status_and_its_date_are_read_off_the_page():
    assert enso.parse(PAGE) == {"status": "El Niño Advisory", "issued": "2026-12-10"}


@pytest.mark.parametrize("status, on", [
    ("El Niño Advisory", True), ("Final El Niño Advisory", False), ("El Niño Watch", False),
    ("La Niña Advisory", False), ("Final La Niña Advisory / El Niño Watch", False),
    ("La Niña Advisory / El Niño Watch", False), ("Not Active", False)])
def test_only_an_advisory_not_yet_final_is_an_el_nino_in_force(status, on):
    got = enso.parse(PAGE.replace("El Ni&ntilde;o Advisory", status))
    assert got["status"] == status and enso.el_nino(status) is on


def test_a_page_without_a_status_it_knows_leaves_the_stored_file(tmp_path):
    opener = lambda page: lambda request, timeout: io.BytesIO(page.encode())    # noqa: E731
    enso.collect(tmp_path, now=AT, opener=opener(PAGE))
    held = enso.path(tmp_path).read_text(encoding="utf-8")
    for page in ("<html>Maintenance</html>", PAGE.replace("El Ni&ntilde;o Advisory", "See below")):
        with pytest.raises(ValueError):
            enso.collect(tmp_path, now=AT + timedelta(days=1), opener=opener(page))
    assert enso.path(tmp_path).read_text(encoding="utf-8") == held


def test_a_status_nobody_could_check_lapses(tmp_path):
    assert departure.el_nino_in_force(tmp_path, AT) is False                    # never read
    path = enso.path(tmp_path)
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({"status": "El Niño Advisory", "read_utc": "2027-01-02T04:29:37Z"}), encoding="utf-8")
    assert departure.el_nino_in_force(tmp_path, AT) is True
    assert departure.el_nino_in_force(tmp_path, AT + timedelta(days=departure.ENSO_DAYS + 1)) is False

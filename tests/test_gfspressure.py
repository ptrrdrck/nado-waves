"""GFS's pressure at Coronado (`collector.gfspressure`): the bytes decoded as
ecCodes decodes them, and a run taken whole or not at all."""

import io
import struct
import urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from collector import gfspressure as gp

#: The 3 h forecast of the 18Z run of 1 January 2027, 1°, as NOAA serves it.
MESSAGE = (Path(__file__).parent / "fixtures" / "gfs_prmsl_20270101_18z_f003.grib2").read_bytes()
#: The same message's points through ecCodes, Pa: (latitude, longitude).
ECCODES = {(90, 0): 100955.7, (33, 242): 99972.5, (33, 243): 100043.3, (32, 242): 99998.1, (32, 243): 100127.3,
           (0, 0): 101154.5, (-90, 359): 98748.5}
CYCLE = datetime(2027, 1, 1, 18, tzinfo=timezone.utc)
INDEX = ("1:0:d=2027010118:PRMSL:mean sea level:3 hour fcst:\n"
         f"2:{len(MESSAGE)}:d=2027010118:CLMR:1 hybrid level:3 hour fcst:\n")


def test_every_value_is_eccodes_own():
    field = gp._unpack(gp._sections(MESSAGE), 181 * 360)
    for (lat, lon), pa in ECCODES.items():
        assert field[(90 - lat) * 360 + lon] == pytest.approx(pa, abs=0.06)


def test_a_point_lies_between_the_four_round_it():
    corner = {k: v / 100 for k, v in ECCODES.items()}
    assert gp.at_point(MESSAGE, 33, -117) == pytest.approx(corner[33, 243], abs=1e-3)
    assert gp.at_point(MESSAGE, 32.5, -117.5) == pytest.approx(
        sum(corner[la, lo] for la in (32, 33) for lo in (242, 243)) / 4, abs=1e-3)
    assert gp.at_point(MESSAGE, 0, 0) == pytest.approx(corner[0, 0], abs=1e-3)


def test_a_message_it_cannot_read_is_refused_not_guessed():
    with pytest.raises(gp.PressureError, match="whole"):
        gp.at_point(MESSAGE[:-10], 32.7, -117.2)
    at = MESSAGE.index(struct.pack(">IB", 49, 5)) + 9
    other = MESSAGE[:at] + struct.pack(">H", 40) + MESSAGE[at + 2:]      # JPEG 2000
    with pytest.raises(gp.PressureError, match="5.40"):
        gp.at_point(other, 32.7, -117.2)


def test_the_index_gives_the_messages_bytes():
    assert gp.message_range(INDEX) == (0, len(MESSAGE) - 1)
    with pytest.raises(gp.PressureError):
        gp.message_range("1:0:d=2027010118:TMP:surface:anl:\n2:9:d=2027010118:UGRD:surface:anl:\n")


def _serve(missing=()):
    asked = []

    def opener(request, timeout):
        url = request.full_url
        asked.append((url, request.get_header("Range")))
        if any(url.endswith(m) for m in missing):
            raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)
        return io.BytesIO(INDEX.encode() if url.endswith(".idx") else MESSAGE)

    return opener, asked


def test_a_run_is_every_third_hour_by_its_own_time():
    opener, asked = _serve()
    got = gp.fetch(CYCLE, 32.68, -117.18, hours=12, opener=opener)
    assert list(got) == [CYCLE + timedelta(hours=h) for h in (0, 3, 6, 9, 12)]
    assert all(900 < v < 1050 for v in got.values())
    # The message alone, never the 40 MB file.
    assert all(r == f"bytes=0-{len(MESSAGE) - 1}" for u, r in asked if not u.endswith(".idx"))
    assert any(u.endswith("/gfs.20270101/18/atmos/gfs.t18z.pgrb2.1p00.f009") for u, _ in asked)


def test_a_run_with_an_hour_missing_is_no_run():
    opener, _ = _serve(missing=("f006.idx",))
    with pytest.raises(gp.PressureError, match="404"):
        gp.fetch(CYCLE, 32.68, -117.18, hours=12, opener=opener)

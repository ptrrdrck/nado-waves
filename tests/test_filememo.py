"""A file parsed once per content (`forecast.filememo`), and the tide readers
that use it giving exactly what reading the file afresh gives
(docs/design/infrastructure.md, "The suite's time")."""

from __future__ import annotations

import csv
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from collector.common import ISO
from forecast import filememo, now, tiderate, tidesite

ROOT = Path(__file__).resolve().parent.parent
TIDE = ROOT / "data" / "tide"


def fresh(path: Path) -> list[tuple[datetime, float]]:
    """The file read afresh, in file order, every row whose stamp and height
    parse: the control the cached readers are held to."""

    out = []
    with path.open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            try:
                out.append((datetime.strptime(row["time_utc"], ISO).replace(tzinfo=timezone.utc),
                            float(row["height_m"])))
            except (KeyError, TypeError, ValueError):
                continue
    return out


def write(path: Path, rows) -> None:
    path.write_text("time_utc,height_m\n" + "".join(f"{t},{h}\n" for t, h in rows),
                    encoding="utf-8")


class TestParsedOncePerContent:
    def test_the_same_content_is_parsed_once(self, tmp_path):
        calls = []

        def parse(text):
            calls.append(1)
            return tuple(text.splitlines())

        a, b = tmp_path / "a.csv", tmp_path / "b.csv"
        write(a, [("2026-12-01T00:00:00Z", 1.0)])
        write(b, [("2026-12-01T00:00:00Z", 1.0)])
        assert filememo.parsed(a, parse) == filememo.parsed(a, parse) == filememo.parsed(b, parse)
        assert len(calls) == 1

    def test_a_rewrite_at_the_same_instant_and_size_is_read_anew(self, tmp_path):
        """What a modification-time key would miss: same size, same mtime."""

        path = tmp_path / "t.csv"
        write(path, [("2026-12-01T00:00:00Z", 1.0)])
        stamp = path.stat().st_mtime_ns
        first = tidesite._read(path)
        write(path, [("2026-12-01T00:00:00Z", 2.0)])
        os.utime(path, ns=(stamp, stamp))
        assert path.stat().st_size == len("time_utc,height_m\n2026-12-01T00:00:00Z,1.0\n")
        assert first[0][1] == 1.0 and tidesite._read(path)[0][1] == 2.0

    def test_a_caller_cannot_change_what_the_next_one_gets(self, tmp_path):
        path = tmp_path / "t.csv"
        write(path, [("2026-12-01T00:00:00Z", 1.0), ("2026-12-01T00:06:00Z", 1.1)])
        tidesite._read(path).clear()
        tiderate._read(path).clear()
        assert len(tidesite._read(path)) == 2 and len(tiderate._read(path)) == 2

    def test_a_missing_file_still_says_so(self, tmp_path):
        assert tidesite._read(tmp_path / "none.csv") == []
        with pytest.raises(FileNotFoundError):
            tiderate._read(tmp_path / "none.csv")


@pytest.mark.parametrize("name", ["9410170_observed.csv", "9410170_predicted.csv"])
def test_the_readers_give_the_archive_as_read_afresh(name):
    path = TIDE / name
    if not path.exists():
        pytest.skip(f"no {name} in the archive")
    rows = fresh(path)
    assert rows
    assert tidesite._read(path) == sorted(rows)
    assert tiderate._read(path) == dict(rows)


def test_the_measured_tide_at_a_past_hour_is_the_newest_row_read_afresh():
    path = TIDE / "9410170_observed.csv"
    if not path.exists():
        pytest.skip("no measured tide in the archive")
    rows = fresh(path)
    for until in (rows[0][0] + timedelta(days=3), rows[len(rows) // 2][0], rows[-1][0]):
        want = max((r for r in rows if r[0] <= until), key=lambda r: r[0])
        got = now.read_measured_tide(ROOT / "data", now=until, until=until)
        assert (got.observed_utc, got.height_m) == (want[0].strftime(ISO), round(want[1], 3))

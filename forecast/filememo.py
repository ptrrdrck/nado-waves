"""A file parsed once per content, however many times it is read.

Rebuilding the observed chain for past hours (`forecast.measured`, the hourly
series, and the suite that pins them) reads the same tide archive four times
an hour: `tidesite` twice, `tiderate` once and `now.read_measured_tide` once,
each parsing every row's timestamp. Measured 2026-12-08: 3.0 million
`strptime` calls in one 48-hour rebuild, growing with the archive
(docs/design/infrastructure.md, "The suite's time").

`parsed(path, parse)` reads the file's bytes every call and keys the parse on
a digest of them, so it can never hand back a stale result: a file rewritten
in the same instant with the same size, which a modification-time key could
miss, has a different digest. Only the parse is saved, and `parse` must return
something immutable (tuples), so no caller can change what the next one gets.

Pure Python, standard library only: the bare-Python workflows import it.
"""

from __future__ import annotations

import hashlib
from collections import OrderedDict
from pathlib import Path
from typing import Callable, TypeVar

T = TypeVar("T")

#: Distinct (parser, content) pairs kept. A run reads a handful of tide files;
#: a test that writes its own reads a few more.
KEEP = 32

_kept: OrderedDict = OrderedDict()


def parsed(path: Path, parse: Callable[[str], T]) -> T:
    """`parse(text)` of the file at `path`, read as UTF-8, computed once per
    content. Raises what reading the file raises (FileNotFoundError)."""

    data = Path(path).read_bytes()
    key = (parse.__module__, parse.__qualname__, hashlib.blake2b(data, digest_size=20).digest())
    if key in _kept:
        _kept.move_to_end(key)
        return _kept[key]
    value = parse(data.decode("utf-8"))
    _kept[key] = value
    if len(_kept) > KEEP:
        _kept.popitem(last=False)
    return value

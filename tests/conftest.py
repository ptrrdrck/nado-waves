"""Suite-wide fixtures.

One, for time: `forecast.live.build` reads GEFS-Wave's whole ensemble archive
and pairs it with 46232's three-year record on every call, ~8 s of a ~12 s
build, and over a dozen tests build a forecast against the repository's own
data. They read the same files and get the same answer, so the first read is
kept for the session and every later caller gets a copy of it.

Only the repository's own `data/` is kept: no test writes there, and a test
that builds into a `tmp_path` reads its own files every time, as before.

And one option, `--shard I/N`, for tests.yml: the suite split across N jobs,
every Nth test of the collection to each, so every test lands in exactly one
shard and neighbours (a file's heavy tests sit together) are dealt apart.
`tests/shardcheck.py` then holds the shards' results to one full collection:
a test no shard ran fails the run (docs/design/infrastructure.md, "The
suite's time").
"""

from __future__ import annotations

import pytest

from forecast import ensemble


@pytest.fixture(scope="session", autouse=True)
def _ensemble_read_once():
    real = ensemble.load
    home = ensemble.DEFAULT_DATA_DIR.resolve()
    kept: dict = {}

    def load(data_dir=ensemble.DEFAULT_DATA_DIR, *, spread_only=False):
        from pathlib import Path

        if Path(data_dir).resolve() != home:
            return real(data_dir, spread_only=spread_only)
        if spread_only not in kept:
            kept[spread_only] = real(data_dir, spread_only=spread_only)
        rows, matched = kept[spread_only]
        # Pairs are frozen; rows are flat dicts of strings.
        return [dict(r) for r in rows], list(matched)

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(ensemble, "load", load)
        yield


def pytest_addoption(parser):
    parser.addoption("--shard", default=None, metavar="I/N",
                     help="run only shard I of N (1-based): every Nth test of the collection")


def shard(ids: list, i: int, n: int) -> list:
    """Shard `i` of `n` (1-based): every nth of the collection from the
    i-th. Dealt in collection order, not hashed: measured 2026-12-08, a crc32
    of the id put nine of the eleven heaviest tests in one shard (198 s of
    work against 94 and 69); dealing gives 118, 137 and 106."""

    return ids[i - 1::n]


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(config, items):
    spec = config.getoption("--shard")
    if not spec:
        return
    i, n = (int(x) for x in spec.split("/"))
    if not 1 <= i <= n:
        raise pytest.UsageError(f"--shard {spec}: I must be 1 to N")
    keep = shard(items, i, n)
    kept = {id(item) for item in keep}
    config.hook.pytest_deselected(items=[item for item in items if id(item) not in kept])
    items[:] = keep

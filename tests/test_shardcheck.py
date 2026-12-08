"""tests.yml's split suite (`--shard`, `tests/shardcheck.py`): every test
in exactly one shard, and the check that says so fails when one is not
(docs/design/infrastructure.md, "The suite's time")."""

from __future__ import annotations

import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str):
    spec = importlib.util.spec_from_file_location(f"_{name}", HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


shardcheck = _load("shardcheck")
conftest = _load("conftest")

IDS = ["tests/test_a.py::test_one", "tests/test_a.py::TestX::test_two[1-2]",
       "tests/test_b.py::TestX::TestY::test_three", "tests/sub/test_c.py::test_four"]


def test_a_node_id_is_named_as_junit_names_it():
    assert shardcheck.junit_key(IDS[1]) == ("tests.test_a.TestX", "test_two[1-2]")
    assert shardcheck.junit_key(IDS[2]) == ("tests.test_b.TestX.TestY", "test_three")
    assert shardcheck.junit_key(IDS[3]) == ("tests.sub.test_c", "test_four")


def test_every_id_falls_in_exactly_one_shard_of_three():
    full = {shardcheck.junit_key(i) for i in IDS}
    shards = [{shardcheck.junit_key(i) for i in IDS if conftest.shard_of(i, 3) == k}
              for k in (1, 2, 3)]
    assert shardcheck.check(full, shards) == []


def test_the_check_fails_on_a_test_no_shard_ran():
    full = {shardcheck.junit_key(i) for i in IDS}
    shards = [{shardcheck.junit_key(i) for i in IDS[:3]}]
    assert shardcheck.check(full, shards) == ["run by no shard: tests.sub.test_c::test_four"]


def test_the_check_fails_on_a_test_two_shards_ran():
    full = {shardcheck.junit_key(i) for i in IDS}
    shards = [{shardcheck.junit_key(i) for i in IDS}, {shardcheck.junit_key(IDS[0])}]
    assert shardcheck.check(full, shards) == ["run by 2 shards: tests.test_a::test_one"]


def test_the_check_fails_on_a_test_outside_the_collection():
    full = {shardcheck.junit_key(i) for i in IDS[:3]}
    shards = [{shardcheck.junit_key(i) for i in IDS}]
    assert shardcheck.check(full, shards) == ["not in the collection: tests.sub.test_c::test_four"]


def test_the_shard_is_stable_across_processes():
    """crc32, not `hash`, which Python salts per process: a value pinned
    here is the value every runner computes."""

    assert [conftest.shard_of(i, 3) for i in IDS] == [1, 3, 3, 2]

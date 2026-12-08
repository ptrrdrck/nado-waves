"""Hold tests.yml's shards to one full collection.

    python tests/shardcheck.py COLLECTED.txt shard-1.xml shard-2.xml ...

COLLECTED.txt is `python -m pytest tests --co -q` of the same commit; each
XML is one shard's `--junitxml`. Exit 1, naming them, if any collected test
was run by no shard or by more than one, or a shard ran a test the full
collection does not have. A shard that failed fails its own job; this catches
the one way a split suite can stay green while a test never ran.
"""

from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path


def junit_key(nodeid: str) -> tuple[str, str]:
    """A node id as `--junitxml` names it: dotted module and classes, test."""

    parts = nodeid.split("::")
    module = parts[0].removesuffix(".py").replace("/", ".")
    return ".".join([module, *parts[1:-1]]), parts[-1]


def collected(path: str) -> set[tuple[str, str]]:
    with open(path, encoding="utf-8") as fh:
        return {junit_key(line.strip()) for line in fh if "::" in line}


def ran(path: str) -> set[tuple[str, str]]:
    root = ET.parse(path).getroot()
    return {(case.get("classname"), case.get("name")) for case in root.iter("testcase")}


def check(full: set, shards: list[set]) -> list[str]:
    seen = Counter(key for shard in shards for key in shard)
    problems = [f"run by no shard: {c}::{n}" for c, n in sorted(full - set(seen))]
    problems += [f"run by {k} shards: {c}::{n}" for (c, n), k in sorted(seen.items()) if k > 1]
    problems += [f"not in the collection: {c}::{n}" for c, n in sorted(set(seen) - full)]
    return problems


def main(argv: list[str]) -> int:
    full = collected(argv[0])
    missing = [p for p in argv[1:] if not Path(p).is_file()]
    if missing:
        print(f"no results from: {', '.join(missing)}", file=sys.stderr)
        return 1
    shards = [ran(p) for p in argv[1:]]
    problems = check(full, shards) if full and shards else ["nothing collected or no shard results"]
    sizes = ", ".join(str(len(s)) for s in shards)
    if problems:
        print(f"{len(full)} collected; shards ran {sizes}", file=sys.stderr)
        print("\n".join(problems[:50]), file=sys.stderr)
        return 1
    print(f"{len(full)} collected = {sizes} run by {len(shards)} shards, each once")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

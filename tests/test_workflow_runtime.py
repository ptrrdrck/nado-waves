"""The production workflows run on plain Python, and nothing else checks it.

collect-beach-inputs.yml, forecast.yml and the other jobs that install nothing
run every `python -m` module on the runner's bare interpreter: no numpy, no
contourpy, no shapely. Only the precompute jobs (bathymetry*.yml) and the test
job install anything. That is the architecture, and until 2026-11-12 it was
held by habit alone: the tests run WITH numpy installed, so a module that
reached numpy from a production path passed every test and broke only on
Actions. On that day forecast.mapdata imported a helper from
forecast.seabedvector, which loads numpy, from inside a function. Every
publish failed for two hours -- the forecast build red, every collection's
publish green and silent -- and every LIVE card went overdue.

Two checks, one wide and one exact:

- every module the bare-Python workflows run, and everything it can import --
  top-level and function-level alike, because that day's import sat inside a
  function -- reaches no third-party module, except the few listed below, each
  with the reason it is safe;
- the collection's publish, run as Actions runs it, under `python -S` (no
  site-packages at all), on the repository's own data.
"""

import ast
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = ROOT / ".github" / "workflows"
STDLIB = set(sys.stdlib_module_names)
OURS = ("forecast", "collector")

#: Third-party imports a production module may reach, each because it sits in
#: code no workflow runs. Add to this only with the reason; a new entry is a
#: claim that a bare-Python job never takes that path.
ALLOWED = {
    ("forecast.upstreamlag", "numpy"):
        "only in its report functions (ridge_section, _xcorr_arrays, _peak), run "
        "by `python -m forecast.upstreamlag` by hand; the Briefing reads its band "
        "constants and band_energy, which are pure Python",
}


def bare_python_modules() -> dict[str, list[str]]:
    """Every `python -m` module a workflow that installs nothing runs, and
    which workflows run it. Comment lines are not commands."""

    found: dict[str, list[str]] = {}
    for wf in sorted(WORKFLOWS.glob("*.yml")):
        lines = [ln for ln in wf.read_text(encoding="utf-8").splitlines()
                 if not ln.strip().startswith("#")]
        text = "\n".join(lines)
        if "pip install" in text:
            continue
        for module in re.findall(r"python3? -m ([A-Za-z_][\w.]*)", text):
            if module.split(".")[0] in OURS:
                found.setdefault(module, []).append(wf.name)
    return found


def _source(module: str) -> Path | None:
    base = ROOT.joinpath(*module.split("."))
    for path in (base.with_suffix(".py"), base / "__init__.py"):
        if path.exists():
            return path
    return None


def _imports(module: str):
    """(imported name, line) for every import statement in the module, at any
    depth: a function-level import is still a path the module can take."""

    path = _source(module)
    package = module if path.name == "__init__.py" else module.rsplit(".", 1)[0]
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield alias.name, node.lineno
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                parts = package.split(".")
                base = ".".join(parts[: len(parts) - node.level + 1])
                if node.module is None:
                    for alias in node.names:
                        yield f"{base}.{alias.name}", node.lineno
                else:
                    yield f"{base}.{node.module}", node.lineno
            else:
                yield node.module, node.lineno


def third_party_reached(start: str) -> dict[tuple[str, str], list[str]]:
    """{(our module, third-party package): [where]} over everything `start`
    can import."""

    seen, reached, todo = set(), {}, [start]
    while todo:
        module = todo.pop()
        if module in seen:
            continue
        seen.add(module)
        for name, line in _imports(module):
            top = name.split(".")[0]
            if top in OURS:
                # `from .x import f` names f; the module is x.
                target = name if _source(name) else name.rsplit(".", 1)[0]
                if _source(target):
                    todo.append(target)
            elif top not in STDLIB and top != "__future__":
                reached.setdefault((module, top), []).append(f"{module}:{line}")
    return reached


def test_the_checker_sees_a_function_level_import():
    """The control: seabedvector loads numpy at its top and shapely inside its
    functions; the checker must see both, or a clean result means nothing."""

    reached = {pkg for _, pkg in third_party_reached("forecast.seabedvector")}
    assert {"numpy", "shapely", "contourpy"} <= reached


def test_the_bare_python_workflows_are_found():
    modules = bare_python_modules()
    for module in ("forecast.publish", "forecast.now", "forecast.live", "forecast.briefing",
                   "forecast.fill", "forecast.buoys", "collector.spectra"):
        assert module in modules, module
    # The precompute jobs install numpy, so what they run is theirs to load.
    assert "forecast.seabedvector" not in modules
    assert "collector.bathymetry" not in modules


def test_no_bare_python_workflow_can_reach_a_third_party_module():
    problems = []
    for module, where in sorted(bare_python_modules().items()):
        for (importer, package), lines in third_party_reached(module).items():
            if (importer, package) not in ALLOWED:
                problems.append(f"{module} ({', '.join(sorted(set(where)))}) reaches "
                                f"{package} at {', '.join(lines)}")
    assert not problems, (
        "These run on Actions with nothing installed:\n  " + "\n  ".join(problems))


def test_every_allowance_is_still_needed():
    """An allowance nothing needs any more is a hole left open."""

    used = set()
    for module in bare_python_modules():
        used |= set(third_party_reached(module))
    assert set(ALLOWED) <= used, set(ALLOWED) - used


def test_the_collections_publish_runs_with_nothing_installed(tmp_path):
    """The collection's own publish, as Actions runs it: `python -S` loads no
    site-packages, so numpy, contourpy and shapely are not there to find.
    The repository's data, with a now.json of its own (data/live is not
    tracked)."""

    bare = subprocess.run([sys.executable, "-S", "-c", "import numpy"], capture_output=True)
    assert bare.returncode != 0, "python -S still finds numpy: this test would prove nothing"

    data = tmp_path / "data"
    (data / "live").mkdir(parents=True)
    for entry in (ROOT / "data").iterdir():
        if entry.name != "live":
            (data / entry.name).symlink_to(entry)
    (data / "live" / "now.json").write_text(json.dumps({"observed_utc": "2026-11-12T20:00:00Z"}))
    out = tmp_path / "out"
    run = subprocess.run([sys.executable, "-S", "-m", "forecast.publish", "--only-now",
                          "--data-dir", str(data), "--out", str(out)],
                         cwd=ROOT, capture_output=True, text=True)
    assert run.returncode == 0, run.stderr[-3000:]
    for name in ("index.html", "docs.html", "now.json", "map.json"):
        assert (out / name).exists(), name
    assert json.loads((out / "map.json").read_text())["paths"]


def _step(workflow: str, name: str) -> str:
    """One step's text, from its `- name:` line to the next step's."""

    text = (WORKFLOWS / workflow).read_text(encoding="utf-8")
    start = text.index(f"      - name: {name}\n")
    ends = [i for i in (text.find("\n      - ", start + 1), text.find("\n      #", start + 1)) if i > 0]
    return text[start:min(ends) if ends else None]


def test_a_collection_that_did_not_publish_goes_red():
    """The forecast job's publish always failed its run; the collection's hid
    behind continue-on-error, and on 2026-11-12 two hours of failed publishes
    stayed green. Nothing expected fails there (now.json is written even when
    46232 is dark; no token exits 0), so a failure is a failure."""

    publish = _step("collect-beach-inputs.yml", "Publish the observed reading")
    assert "continue-on-error" not in publish
    assert "::error title=Page not published::" in publish
    assert "continue-on-error" not in _step("forecast.yml", "Publish the page")


def test_a_dark_46232_does_not_stop_the_wind_and_tide_charts():
    """forecast.now exits 1 when 46232 is dark, after writing now.json. Under
    set -e that skipped everything after it in the step, the wind and tide
    charts included, which read nothing of 46232. The step still ends with
    now's status, so the archive check that keys on it is unchanged."""

    step = _step("collect-beach-inputs.yml", "Rebuild the observed reading")
    assert "python -m forecast.now || now_status=$?" in step
    assert step.rstrip().endswith('exit "${now_status}"')
    for later in ("forecast.measured", "forecast.windtide", "forecast.originhistory --live"):
        assert step.index(later) > step.index("forecast.now ||"), later


def test_a_slow_iem_cannot_cancel_the_collection():
    """On 2026-12-21 IEM stopped answering at 15:25Z. The regime-label step is
    continue-on-error, but its collectors retry for longer than the job's
    15 minutes, so the job timeout fired first: every collection was
    cancelled before it published and every LIVE card went overdue. The step
    takes ~4 s; its own timeout leaves the rest of the job its time."""

    text = (WORKFLOWS / "collect-beach-inputs.yml").read_text(encoding="utf-8")
    job = int(re.search(r"\n    timeout-minutes: (\d+)\n", text).group(1))
    step = _step("collect-beach-inputs.yml", "Regime labels (NWS San Diego, via IEM)")
    assert "continue-on-error: true" in step
    bound = re.search(r"\n        timeout-minutes: (\d+)\n", step)
    assert bound and int(bound.group(1)) <= job // 2, "the step must leave the job its time"


def test_every_optional_collection_step_has_its_own_timeout():
    """continue-on-error lets a step fail, not hang: without its own bound a
    hung optional step runs the job into its timeout and the publish never
    happens (2026-12-21, IEM). Every such step is bounded, and no bound may
    take more than half the job."""

    text = (WORKFLOWS / "collect-beach-inputs.yml").read_text(encoding="utf-8")
    job = int(re.search(r"\n    timeout-minutes: (\d+)\n", text).group(1))
    names = re.findall(r"\n      - name: (.+)\n", text)
    optional = [n for n in names if "continue-on-error: true" in _step("collect-beach-inputs.yml", n)]
    assert len(optional) >= 20, optional
    for name in optional:
        bound = re.search(r"\n        timeout-minutes: (\d+)\n", _step("collect-beach-inputs.yml", name))
        assert bound, f"{name} has no timeout-minutes"
        assert int(bound.group(1)) <= job // 2, name


def test_a_queued_archive_run_builds_on_the_newest_tip():
    """Three of 25 archive runs (10-12 Nov) rebuilt on the commit that
    triggered them, from before the run queued ahead of them pushed, and
    their rebase conflicted on that run's rebuild of the same file."""

    text = (WORKFLOWS / "series-archive.yml").read_text(encoding="utf-8")
    assert "concurrency:\n  group: series-archive" in text
    assert "- uses: actions/checkout@v5\n        with:\n          ref: ${{ github.ref_name }}" in text


# ------------------------------------------------- a collection keeps its save

def test_a_queued_collection_starts_from_the_newest_tip():
    """On 2026-12-24 the 05:55Z collection, queued behind a slow one, ran on
    the commit that triggered it and lost its save to the run ahead of it."""

    text = (WORKFLOWS / "collect-beach-inputs.yml").read_text(encoding="utf-8")
    assert "concurrency:\n  group: beach-inputs\n  cancel-in-progress: false" in text
    assert "- uses: actions/checkout@v5\n        with:\n          ref: ${{ github.ref_name }}" in text
    commands = "\n".join(ln for ln in text.splitlines() if not ln.strip().startswith("#"))
    assert "git pull" not in commands
    fetches = re.findall(r"git fetch .*", commands)
    assert len(fetches) == 2 and all("--depth=1" in f for f in fetches), fetches


class _Save:
    """The step "Commit and push" run as Actions runs it, on a one-commit
    checkout of a repository with a history, `sleep` stubbed out."""

    STATE = "data/beach_water/state.json"
    ROWS = "data/tide/9410170_observed.csv"

    def __init__(self, tmp_path: Path):
        self.tmp, self.origin = tmp_path, tmp_path / "origin.git"
        self.bin = tmp_path / "bin"
        self.bin.mkdir()
        self._tool("sleep", "exit 0")
        self.env = {"PATH": f"{self.bin}:/usr/local/bin:/usr/bin:/bin", "HOME": str(tmp_path), "BRANCH": "master",
                    "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null",
                    **{f"GIT_{who}_{what}": v for who in ("AUTHOR", "COMMITTER")
                       for what, v in (("NAME", "other"), ("EMAIL", "other@example.invalid"))}}
        self.git(tmp_path, "init", "-q", "--bare", "-b", "master", str(self.origin))
        self.other = tmp_path / "other"
        self.git(tmp_path, "clone", "-q", f"file://{self.origin}", str(self.other))
        self.git(self.other, "checkout", "-q", "-b", "master")
        for i in range(12):
            self.commit({self.STATE: "read 0\n", self.ROWS: "t0\n", "app/page.html": f"page {i}\n",
                         # One missing pathspec and `git add` stages none of them.
                         **{f"data/{d}/x.csv": "x\n" for d in ("spectra", "wind", "besttracks")}}, f"history {i}")
        self.git(self.other, "push", "-q", "origin", "master")
        self.run = tmp_path / "run"
        self.git(tmp_path, "clone", "-q", "--depth=1", f"file://{self.origin}", str(self.run))

    def _tool(self, name, body):
        (self.bin / name).write_text(f"#!/bin/bash\n{body}\n")
        (self.bin / name).chmod(0o755)

    def git(self, where, *args) -> str:
        got = subprocess.run(["git", *args], cwd=where, env=self.env, capture_output=True, text=True)
        assert got.returncode == 0, got.stderr
        return got.stdout

    def write(self, where, files):
        for name, text in files.items():
            (where / name).parent.mkdir(parents=True, exist_ok=True)
            (where / name).write_text(text)

    def commit(self, files, message):
        self.write(self.other, files)
        self.git(self.other, "add", "-A")
        self.git(self.other, "commit", "-q", "-m", message)

    def merge_a_pull_request(self):
        """A branch from the middle of the history, merged with a merge
        commit: what made the old step fetch every commit there is."""

        self.git(self.other, "checkout", "-q", "-b", "feature", "HEAD~6")
        self.commit({"app/new.html": "new page\n"}, "a feature")
        self.git(self.other, "checkout", "-q", "master")
        self.git(self.other, "merge", "-q", "--no-ff", "-m", "Merge pull request", "feature")
        self.git(self.other, "push", "-q", "origin", "master")

    def save(self):
        step = _step("collect-beach-inputs.yml", "Commit and push")
        script = "\n".join(ln[10:] for ln in step[step.index("        run: |\n") + 15:].splitlines())
        return subprocess.run(["bash", "-e", "-c", script], cwd=self.run, env=self.env, capture_output=True, text=True)

    def saved(self, name):
        return self.git(self.origin, "show", f"master:{name}")


def test_a_collection_overtaken_by_a_merge_is_saved_without_the_history(tmp_path):
    repo = _Save(tmp_path)
    repo.write(repo.run, {repo.STATE: "read 1\n", repo.ROWS: "t0\nt1\n"})
    repo.merge_a_pull_request()
    got = repo.save()
    assert got.returncode == 0 and "Pushed on attempt 2." in got.stdout, got.stdout + got.stderr
    assert (repo.saved(repo.STATE), repo.saved(repo.ROWS)) == ("read 1\n", "t0\nt1\n")
    assert repo.saved("app/new.html") == "new page\n"
    # The publish step ships the page from this checkout: the merged one.
    assert (repo.run / "app/new.html").exists()
    assert int(repo.git(repo.run, "rev-list", "--count", "HEAD")) == 2, "the history came down with the merge"
    assert repo.git(repo.origin, "log", "-1", "--format=%s", "master") == "data: archive beach inputs (spectra, wind, tide)\n"


def test_a_collection_that_cannot_be_saved_is_red_and_never_says_pushed(tmp_path):
    """The 05:55Z run of 2026-12-24 ended "Pushed on attempt 2." with its
    corrected water quality results in no commit."""

    repo = _Save(tmp_path)
    repo.write(repo.run, {repo.STATE: "read 2\n", repo.ROWS: "t0\nt2\n"})
    repo.commit({repo.STATE: "read 1\n", repo.ROWS: "t0\nt1\n"}, "the run ahead")
    repo.git(repo.other, "push", "-q", "origin", "master")
    got = repo.save()
    assert got.returncode == 1, got.stdout
    assert "::error title=Beach inputs not saved::" in got.stdout and "Pushed" not in got.stdout
    assert repo.STATE in got.stdout and repo.ROWS in got.stdout                       # which files, in the log
    assert repo.saved(repo.ROWS) == "t0\nt1\n"


def test_a_push_that_landed_and_was_reported_failed_is_not_an_error(tmp_path):
    repo = _Save(tmp_path)
    real = subprocess.run(["which", "git"], capture_output=True, text=True).stdout.strip()
    repo._tool("git", f'if [ "$1" = push ] && [ ! -e {tmp_path}/cut ]; then\n'
                      f'  {real} "$@"; touch {tmp_path}/cut; exit 1\nfi\nexec {real} "$@"')
    repo.write(repo.run, {repo.STATE: "read 1\n"})
    got = repo.save()
    assert got.returncode == 0 and "already on master" in got.stdout, got.stdout + got.stderr
    assert repo.saved(repo.STATE) == "read 1\n"
    assert repo.git(repo.origin, "log", "--format=%s", "-2", "master").splitlines()[1] == "history 11"

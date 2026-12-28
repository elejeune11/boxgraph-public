"""An observable build: its plan, progress, timings, budget, workers and partial products."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

FX = Path(__file__).parent / "fixtures"

SLOW = "import time\n\n\ndef run(inputs, settings):\n    time.sleep(6)\n    return {'t': 5.0}\n"


def cli(*args, cwd=None):
    return subprocess.run([sys.executable, "-m", "boxgraph", *args], capture_output=True, text=True, cwd=cwd)


def corpus(tmp_path, slow=None):
    root = tmp_path / "records"
    for n in ("toy", "toy2"):
        shutil.copytree(FX / n, root / n)
    if slow:
        (root / "toy" / "models" / slow / "model.py").write_text(SLOW)
    return root


def test_build_prints_its_plan_first_and_ends_with_all_of_it_done(tmp_path):
    """`boxgraph build` first prints how many units it plans, by kind, and ends with a done count equal to it."""
    r = cli("build", str(corpus(tmp_path)), "--out", str(tmp_path / "build"))
    assert r.returncode == 0, r.stdout + r.stderr
    lines = r.stderr.strip().splitlines()
    assert "planned: " in lines[0] and " runs (" in lines[0] and " validations (" in lines[0]
    planned = int(lines[0].split("planned: ")[1].split()[0])
    assert planned > 5
    assert f"{planned}/{planned} done" in lines[-1]


def test_a_second_build_reports_what_the_cache_already_holds(tmp_path):
    """A build that follows another with the same cache and records reports every unit as cached before it starts."""
    root, out = corpus(tmp_path), tmp_path / "build"
    first = cli("build", str(root), "--out", str(out)).stderr.splitlines()[0]
    assert ", 0 cached" in first
    second = cli("build", str(root), "--out", str(out)).stderr.splitlines()[0]
    planned = int(second.split("planned: ")[1].split()[0])
    assert f"planned: {planned} units, {planned} cached" in second


def test_a_changed_record_is_not_reported_as_cached(tmp_path):
    """After a record's model code changes, its runs are no longer counted as cached; the other record's still are."""
    root, out = corpus(tmp_path), tmp_path / "build"
    cli("build", str(root), "--out", str(out))
    f = root / "toy" / "models" / "coarse" / "model.py"
    f.write_text(f.read_text() + "\n# changed\n")
    line = cli("build", str(root), "--out", str(out)).stderr.splitlines()[0]
    planned, cached = int(line.split("planned: ")[1].split()[0]), int(line.split(" units, ")[1].split()[0])
    assert 0 < cached < planned


def test_a_budget_shorter_than_a_run_skips_it_and_the_build_still_finishes(tmp_path):
    """With a budget shorter than one model's runtime the build finishes, reports that run as skipped, and writes a partial Synthesis that lists it."""
    root, out = corpus(tmp_path, slow="coarse"), tmp_path / "build"
    r = cli("build", str(root), "--out", str(out), "--budget", "0.03")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "PARTIAL BUILD" in r.stdout and "skipped run toy/run_coarse" in r.stdout
    assert "skipped" in r.stderr.strip().splitlines()[-1]
    syn = json.loads((out / "synthesis.json").read_text())
    assert syn["build"]["partial"] is True
    assert {"kind": "run", "unit": "toy/run_coarse", "why": "over the build's budget of 0.03 min"} in syn["build"]["skipped"]
    paper = syn["papers"]["toy"]
    assert paper["sound"] and any("run_coarse" in x for x in paper["incomplete"])  # skipped is not unsound
    assert "partial build" in (out / "overview" / "index.html").read_text().lower()


def test_what_rests_on_a_skipped_run_is_skipped_not_failed(tmp_path):
    """A comparison whose computed side comes from a skipped run gets no verdict and is left out of the tallies; results that rest on cached runs stand."""
    root, out, cache = corpus(tmp_path), tmp_path / "build", tmp_path / "cache"
    assert cli("build", str(root), "--out", str(tmp_path / "full"), "--cache", str(cache)).returncode == 0
    ref = json.loads((tmp_path / "full" / "synthesis.json").read_text())["papers"]["toy"]
    (root / "toy" / "models" / "decay" / "model.py").write_text(SLOW)  # the other models' runs are in the cache
    r = cli("build", str(root), "--out", str(out), "--cache", str(cache), "--budget", "0.03")
    assert r.returncode == 0, r.stdout + r.stderr
    paper = json.loads((out / "synthesis.json").read_text())["papers"]["toy"]
    skipped = [v for v in paper["verdicts"] if v["error"] and "skipped: " in v["error"]]
    assert skipped and all(v["verdict"] is None for v in skipped)
    assert paper["tally"]["error"] == 0 and sum(paper["tally"].values()) < sum(ref["tally"].values())
    assert paper["refinements"] and paper["refinements"] == ref["refinements"]  # these rest on other models, all cached


def test_a_complete_build_is_not_partial_and_names_no_budget(tmp_path):
    """A build that ran everything says so in the Synthesis, with or without a budget: the same records give the same file."""
    root = corpus(tmp_path)
    a, b = tmp_path / "a", tmp_path / "b"
    assert cli("build", str(root), "--out", str(a), "--cache", str(tmp_path / "ca")).returncode == 0
    assert cli("build", str(root), "--out", str(b), "--cache", str(tmp_path / "cb"), "--budget", "30").returncode == 0
    syn = json.loads((a / "synthesis.json").read_text())
    assert syn["build"]["partial"] is False and syn["build"]["skipped"] == []
    assert syn["build"]["done"] == syn["build"]["planned"]
    assert (a / "synthesis.json").read_text() == (b / "synthesis.json").read_text()


def test_several_workers_give_the_same_synthesis(tmp_path):
    """`boxgraph build --workers N` writes the same Synthesis as one worker, byte for byte."""
    root = corpus(tmp_path)
    a, b = tmp_path / "a", tmp_path / "b"
    assert cli("build", str(root), "--out", str(a), "--cache", str(tmp_path / "ca")).returncode == 0
    r = cli("build", str(root), "--out", str(b), "--cache", str(tmp_path / "cb"), "--workers", "3")
    assert r.returncode == 0, r.stdout + r.stderr
    assert (a / "synthesis.json").read_text() == (b / "synthesis.json").read_text()


def test_profile_prints_the_slowest_units_and_every_time_is_saved(tmp_path):
    """`boxgraph build --profile` prints the slowest units; every unit's time and its uncached executions are in timings.json."""
    out = tmp_path / "build"
    r = cli("build", str(corpus(tmp_path)), "--out", str(out), "--profile", "3")
    assert r.returncode == 0, r.stdout + r.stderr
    tail = r.stdout[r.stdout.index("slowest units:"):].strip().splitlines()
    assert len(tail) == 4 and "uncached executions" in tail[1]
    rows = json.loads((out / "timings.json").read_text())
    assert {"kind", "unit", "seconds", "uncached"} <= set(rows[0])
    assert any(x["kind"] == "run" and x["unit"] == "toy/run_decay" and x["uncached"] >= 1 for x in rows)
    assert [x["seconds"] for x in rows] == sorted((x["seconds"] for x in rows), reverse=True)


def test_each_record_is_written_as_it_finishes(tmp_path):
    """build_synthesis hands over each record's build as soon as that record is built, before relations and validations start."""
    from boxgraph import monitor as M
    from boxgraph.synthesis import build_synthesis

    seen = []
    mon = M.Monitor()

    def on_record(sid, b):
        seen.append((sid, mon.counts()["by_kind"]["validation"]["done"], sorted(b.runs)))

    with M.use(mon):
        build_synthesis(corpus(tmp_path), cache_dir=tmp_path / "cache", on_record=on_record)
    assert [s for s, _, _ in seen] == ["toy", "toy2"]
    assert all(done == 0 for _, done, _ in seen) and "run_decay" in seen[0][2]
    assert mon.counts()["by_kind"]["validation"]["done"] > 0


def test_a_stopped_build_skips_what_is_not_cached(tmp_path):
    """Once a build is told to stop, runs the cache does not hold are skipped at once and named in the Synthesis; cached ones are still used."""
    from boxgraph import monitor as M
    from boxgraph.synthesis import build_synthesis

    root, cache = corpus(tmp_path), tmp_path / "cache"
    build_synthesis(root, cache_dir=cache)
    (root / "toy" / "models" / "coarse" / "model.py").write_text(SLOW)
    mon = M.Monitor()
    mon.stop("the build was stopped")
    with M.use(mon):
        syn = build_synthesis(root, cache_dir=cache)
    assert mon.seconds[("run", "toy/run_coarse")] < 2
    skipped = {x["unit"]: x["why"] for x in syn["build"]["skipped"]}
    assert skipped["toy/run_coarse"] == "the build was stopped"
    assert "toy/run_decay" not in skipped and syn["builds"]["toy"]["runs"]["run_decay"]["ok"]


def test_a_skipped_relation_is_neither_verified_nor_unverifiable(tmp_path):
    """A relation the build had no time to test is reported as skipped, and makes no finding."""
    from boxgraph import monitor as M
    from boxgraph.synthesis import build_synthesis

    mon = M.Monitor()
    mon.stop("the build was stopped")
    with M.use(mon):
        syn = build_synthesis(corpus(tmp_path), cache_dir=tmp_path / "cache")
    numeric = [r for r in syn["relations"] if r["status"] == "skipped"]
    assert numeric and all(r["detail"] == "the build was stopped" for r in numeric)
    assert not {r["key"] for r in numeric} & {f["subject"] for f in syn["findings"]}
    assert not any(r["status"] == "unverifiable" and "stopped" in r["detail"] for r in syn["relations"])

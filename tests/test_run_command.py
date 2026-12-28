"""Running a recorded run from the command line: alone, with overrides, and in batches."""

import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

from boxgraph.store import load_record
from boxgraph.validate import validate

FX = Path(__file__).parent / "fixtures"

BATCH = '''

def run_batch(inputs, settings):
    import math
    return [{"t": (1 / i["k0"]) * math.exp(-i["F"] * i["xb"] / i["kT"])} for i in inputs]
'''

WRONG_BATCH = '''

def run_batch(inputs, settings):
    return [{"t": 1.0 + 0 * i["k0"]} for i in inputs]
'''


def cli(*args):
    return subprocess.run([sys.executable, "-m", "boxgraph", *args], capture_output=True, text=True)


def toy(tmp_path, append=None):
    d = tmp_path / "records" / "toy"
    shutil.copytree(FX / "toy", d)
    if append:
        f = d / "models" / "decay" / "model.py"
        f.write_text(f.read_text() + append)
    return d


def test_run_gives_what_the_build_gives(tmp_path, toy_build):
    """`boxgraph run RECORD/RUN --json` runs one recorded run through the isolated runner and prints the outputs the build computes, in the model's units."""
    d = toy(tmp_path)
    r = cli("run", f"{d}/run_decay", "--json", "--cache", str(tmp_path / "c"))
    assert r.returncode == 0, r.stdout + r.stderr
    out = json.loads(r.stdout)
    assert out["run"] == "toy/run_decay" and out["model"] == "decay" and out["ok"] is True
    assert out["outputs"]["t"] == toy_build.values["t_pred"].value
    assert out["units"]["t"] == "s" and set(out["inputs"]) == {"k0", "F", "xb", "kT"}
    assert any((tmp_path / "c").glob("*.json"))  # cached, like any run of a build


def test_an_override_returns_that_overrides_output(tmp_path):
    """`--set name=value` replaces one input, given in the model port's unit, and the output is the model's at that value."""
    d = toy(tmp_path)
    base = json.loads(cli("run", f"{d}/run_decay", "--json", "--cache", str(tmp_path / "c")).stdout)
    r = cli("run", f"{d}/run_decay", "--set", "F=0", "--set", "k0=4", "--json", "--cache", str(tmp_path / "c"))
    assert r.returncode == 0, r.stdout + r.stderr
    out = json.loads(r.stdout)
    assert out["inputs"]["F"] == 0 and out["inputs"]["k0"] == 4 and out["inputs"]["kT"] == base["inputs"]["kT"]
    assert out["outputs"]["t"] == 0.25 != base["outputs"]["t"]


def test_a_setting_can_be_overridden_and_an_unknown_name_is_refused(tmp_path):
    """`--set` also takes a setting of the run's model; a name that is neither an input nor a setting is an error that lists both."""
    d = toy(tmp_path)
    a = json.loads(cli("run", f"{d}/run_coarse", "--json").stdout)
    b = json.loads(cli("run", f"{d}/run_coarse", "--set", "dt=0.5", "--json").stdout)
    assert b["settings"]["dt"] == 0.5 and b["outputs"]["t"] != a["outputs"]["t"]
    r = cli("run", f"{d}/run_decay", "--set", "nope=1")
    assert r.returncode == 2 and "nope" in r.stdout and "k0" in r.stdout


def test_a_swept_run_prints_its_curve(tmp_path, toy_build):
    """A run that sweeps an input prints each output as a curve over the swept values."""
    d = toy(tmp_path)
    out = json.loads(cli("run", f"{d}/run_curve", "--json").stdout)
    assert out["outputs"]["t"]["y"] == toy_build.values["t_curve_pred"].values
    assert out["outputs"]["t"]["x"] == toy_build.values["t_curve_pred"].index


def test_an_unknown_run_names_the_runs_of_the_record(tmp_path):
    """`boxgraph run` with a run the record does not have exits 2 and lists the runs it has."""
    d = toy(tmp_path)
    r = cli("run", f"{d}/no_such_run")
    assert r.returncode == 2 and "run_decay" in r.stdout


def _batch_csv(tmp_path, n):
    f = tmp_path / "params.csv"
    f.write_text("F,k0\n" + "".join(f"{0.1 * i},{1 + i}\n" for i in range(n)))
    return f


def test_a_batch_gives_one_line_per_row_equal_to_single_runs(tmp_path):
    """`--batch params.csv` prints one JSON line per row, and 100 rows through a model's run_batch match 100 single runs."""
    d = toy(tmp_path, append=BATCH)
    r = cli("run", f"{d}/run_decay", "--batch", str(_batch_csv(tmp_path, 100)), "--cache", str(tmp_path / "c"))
    assert r.returncode == 0, r.stdout + r.stderr
    lines = [json.loads(x) for x in r.stdout.strip().splitlines()]
    assert len(lines) == 100 and [x["row"] for x in lines] == list(range(100))
    from boxgraph.engine import Builder

    b = Builder(load_record(d), cache_dir=tmp_path / "c2")
    for i in (0, 1, 17, 99):
        single = b.run_one("run_decay", {"F": 0.1 * i, "k0": 1 + i})
        assert lines[i]["inputs"] == {"F": 0.1 * i, "k0": 1 + i}
        assert math.isclose(lines[i]["outputs"]["t"], single["outputs"]["t"], rel_tol=1e-12)


def test_run_batch_is_called_once_for_the_whole_batch(tmp_path):
    """A model that defines run_batch(inputs, settings) is called once with every row of the batch, not once per row."""
    d = toy(tmp_path, append='''

def run_batch(inputs, settings):
    return [{"t": float(len(inputs))} for _ in inputs]
''')
    r = cli("run", f"{d}/run_decay", "--batch", str(_batch_csv(tmp_path, 7)))
    assert [json.loads(x)["outputs"]["t"] for x in r.stdout.strip().splitlines()] == [7.0] * 7


def test_a_batch_without_run_batch_runs_each_row_and_is_cached(tmp_path):
    """A model without run_batch is run once per row; a second batch with the same rows is read from the cache."""
    d = toy(tmp_path)
    csv, cache = _batch_csv(tmp_path, 5), tmp_path / "c"
    a = cli("run", f"{d}/run_decay", "--batch", str(csv), "--cache", str(cache))
    n = len(list(cache.glob("*.json")))
    b = cli("run", f"{d}/run_decay", "--batch", str(csv), "--cache", str(cache))
    assert a.stdout == b.stdout and len(a.stdout.strip().splitlines()) == 5
    assert len(list(cache.glob("*.json"))) == n
    one = json.loads(cli("run", f"{d}/run_decay", "--set", "F=0.2", "--set", "k0=3", "--json", "--cache", str(cache)).stdout)
    assert json.loads(a.stdout.splitlines()[2])["outputs"]["t"] == one["outputs"]["t"]
    assert len(list(cache.glob("*.json"))) == n  # the single run found the batch's row in the cache


def test_the_validator_checks_run_batch_against_run(tmp_path):
    """A record whose model defines run_batch is sound when it gives what run gives on every recorded run of that model, and not sound when it differs."""
    good = validate(load_record(toy(tmp_path / "good", append=BATCH)), cache_dir=tmp_path / "c1")
    assert good.sound, good.errors
    bad = validate(load_record(toy(tmp_path / "bad", append=WRONG_BATCH)), cache_dir=tmp_path / "c2")
    assert not bad.sound
    assert any("run_batch" in e and "run_decay" in e for e in bad.errors)

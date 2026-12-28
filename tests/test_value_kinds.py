"""Kind of value: a mean of n with its printed spread is judged against the spread, and is not pooled with a single value."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml
from toy_copies import entry, toy_records

from boxgraph.store import RecordLoadError, load_record
from boxgraph.synthesis import build_synthesis, to_json
from boxgraph.validate import validate

FX = Path(__file__).parent / "fixtures"


def _row(tmp_path, **datum):
    root = toy_records(tmp_path, **{"toy/data.yaml": lambda d: entry(d, "t_good").update(origin="measured", **datum),
                                    "toy/comparisons.yaml": lambda c: entry(c, "cmp_good").update(purpose="validation")})
    syn = to_json(build_synthesis(root, cache_dir=tmp_path / "c"))
    return next(x for x in syn["papers"]["toy"]["verdicts"] if x["comparison"] == "cmp_good")


def test_a_mean_with_a_printed_range_is_judged_against_its_range(tmp_path):
    """A measured mean of nine with a printed range is judged against that range, and the verdict says the spread is a range; outside the range it is not reproduced."""
    inside = _row(tmp_path / "a", stat="mean", n=9, spread={"range": [2, 3]})
    assert inside["verdict"] == "reproduced" and "range" in inside["verdict_note"]
    outside = _row(tmp_path / "b", printed="4.0", stat="mean", n=9, spread={"range": [3.8, 4.2]})
    assert outside["verdict"] == "not reproduced"
    bare = _row(tmp_path / "c", stat="mean", n=9)
    assert bare["verdict"] == "no verdict"


def test_a_standard_deviation_is_a_spread_too_and_is_named(tmp_path):
    """A value printed with a standard deviation is judged within one of it either side, and the verdict names the kind."""
    row = _row(tmp_path, stat="mean", n=5, spread={"sd": "0.2"})
    assert row["verdict"] == "reproduced" and "sd" in row["verdict_note"]


def test_the_kind_of_a_value_must_be_coherent(tmp_path):
    """A single value with n above one, a spread of two kinds, or a range that does not hold the value, is refused."""
    root = toy_records(tmp_path / "a", **{"toy/data.yaml": lambda d: entry(d, "t_good").update(stat="single", n=9)})
    assert any("t_good" in e and "single" in e for e in validate(load_record(root / "toy"), run=False).errors)
    root = toy_records(tmp_path / "b", **{"toy/data.yaml": lambda d: entry(d, "t_good").update(spread={"range": [22, 41]})})
    assert any("t_good" in w and "range" in w for w in validate(load_record(root / "toy"), run=False).warnings)
    root = toy_records(tmp_path / "c", **{"toy/data.yaml": lambda d: entry(d, "t_good").update(spread={"sd": "1", "sem": "1"})})
    with pytest.raises(RecordLoadError, match="spread"):
        load_record(root / "toy")


def test_pooling_a_mean_with_a_single_value_raises_a_warning(tmp_path):
    """Where the values of one canonical quantity are of different kinds (a mean, a single specimen), the coverage warns that they are not to be pooled; where they are of one kind it does not."""
    root = tmp_path / "corpus"
    shutil.copytree(FX / "registry_corpus", root)

    def cov():
        r = subprocess.run([sys.executable, "-m", "boxgraph", "quantities", str(root / "records"), "--json"], capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
        return json.loads(r.stdout)

    assert cov()["mixed_kinds"] == []
    f = root / "records" / "rega" / "data.yaml"
    d = yaml.safe_load(f.read_text())
    entry(d, "t_cold").update(stat="mean", n=9)
    entry(d, "t_bare").update(stat="single")
    f.write_text(yaml.safe_dump(d, sort_keys=False))
    (mixed,) = cov()["mixed_kinds"]
    assert mixed["quantity"] == "bond_lifetime" and mixed["kinds"] == {"mean": 1, "single": 1, "unstated": 2}
    life = next(c for c in cov()["canonical"] if c["id"] == "bond_lifetime")
    assert next(v for v in life["values"] if v["datum"] == "rega/t_cold")["stat"] == "mean"

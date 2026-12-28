"""Reported-only results: what cannot be rerun here is named with the data it waits on, and not tallied."""

import pytest
from toy_copies import entry, toy_records

from boxgraph.store import RecordLoadError, load_record
from boxgraph.synthesis import build_synthesis, to_json

NEEDS = {"dataset": "raw sweeps", "location": "the authors' archive", "digest": "sha256:abc"}


def test_a_reported_only_comparison_is_left_out_of_the_tallies_and_listed_under_its_dataset(tmp_path):
    """A comparison marked reported-only gets no verdict, is left out of the record's tallies, does not make the record unsound, and appears under the dataset it needs."""
    base = to_json(build_synthesis(toy_records(tmp_path / "a"), cache_dir=tmp_path / "c"))["papers"]["toy"]
    root = toy_records(tmp_path / "b", **{"toy/comparisons.yaml": lambda c: entry(c, "cmp_good").update(reported_only=NEEDS)})
    syn = to_json(build_synthesis(root, cache_dir=tmp_path / "c"))
    p = syn["papers"]["toy"]
    row = next(v for v in p["verdicts"] if v["comparison"] == "cmp_good")
    assert p["sound"] and row["verdict"] is None and row["reported_only"]["dataset"] == "raw sweeps"
    assert sum(p["tally"].values()) == sum(base["tally"].values()) - 1
    assert p["tally"]["reproduced"] == base["tally"]["reproduced"] - 1 and p["tally"]["error"] == base["tally"]["error"]
    assert syn["reported_only"] == [{**NEEDS, "waiting": [{"id": "toy/cmp_good", "kind": "comparison"}]}]


def test_a_reported_only_datum_takes_what_is_judged_against_it_out_of_the_tallies(tmp_path):
    """A datum marked reported-only is listed under its dataset with the comparisons and validations judged against it, none of which gets a verdict."""
    root = toy_records(tmp_path, **{"toy/data.yaml": lambda d: entry(d, "t_curve").update(reported_only={"dataset": "raw sweeps"})})
    syn = to_json(build_synthesis(root, cache_dir=tmp_path / "c"))
    row = next(v for v in syn["papers"]["toy"]["verdicts"] if v["comparison"] == "cmp_curve")
    val = next(v for v in syn["validations"] if v["id"] == "toy2/val_lifetime_vs_toy_curve")
    assert row["verdict"] is None and val.get("verdict") is None and val["status"].startswith("reported only")
    (group,) = syn["reported_only"]
    assert group["dataset"] == "raw sweeps" and group["location"] is None
    assert group["waiting"] == [{"id": "toy/cmp_curve", "kind": "comparison"}, {"id": "toy/t_curve", "kind": "datum"},
                                {"id": "toy2/val_lifetime_vs_toy_curve", "kind": "validation"}]


def test_reported_only_must_name_its_dataset(tmp_path):
    """A reported-only mark without the name of the dataset it needs does not load."""
    root = toy_records(tmp_path, **{"toy/comparisons.yaml": lambda c: entry(c, "cmp_good").update(reported_only={"location": "x"})})
    with pytest.raises(RecordLoadError, match="dataset"):
        load_record(root / "toy")

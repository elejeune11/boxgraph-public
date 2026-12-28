"""Specimen identity: which values were measured on the same preparation, within and across records."""

import shutil
from pathlib import Path

import yaml

from boxgraph.store import load_record, load_specimens
from boxgraph.synthesis import build_synthesis, to_json
from boxgraph.validate import validate

FX = Path(__file__).parent / "fixtures"


def _corpus(tmp_path: Path, **edits) -> Path:
    root = tmp_path / "corpus"
    shutil.copytree(FX / "registry_corpus", root)
    for where, fn in edits.items():
        doc = yaml.safe_load((root / where).read_text())
        fn(doc)
        (root / where).write_text(yaml.safe_dump(doc, sort_keys=False))
    return root


def _syn(root: Path, tmp_path: Path) -> dict:
    return to_json(build_synthesis(root / "records", cache_dir=tmp_path / "c"))


def test_the_specimens_of_a_corpus_are_found_beside_its_records_folder():
    """A corpus's specimens.yaml, beside the records folder, says which labels of which records are one specimen; a corpus without it has none."""
    (s,) = load_specimens(FX / "registry_corpus" / "records")
    assert s.id == "bond_3" and [(x.record, x.label) for x in s.labels] == [("rega", "bond 3"), ("regb", "molecule C")]
    assert load_specimens(FX / "toy") == []


def test_two_records_naming_the_same_specimen_give_one_specimen_holding_both_data(tmp_path):
    """Two records that label the same specimen differently give one specimen in the build's list, holding the data of both; a label no one maps is a specimen of its own record."""
    sp = {s["id"]: s for s in _syn(_corpus(tmp_path), tmp_path)["specimens"]}
    assert sorted(sp) == ["bond_3", "rega:bond 9"]
    b3 = sp["bond_3"]
    assert [d["datum"] for d in b3["data"]] == ["rega/t_cold", "regb/tau_in"]
    assert b3["what"] == "the third bond of the toy preparation" and b3["records"] == ["rega", "regb"]
    assert b3["measured"] == ["bond_lifetime"] and b3["joint_candidate"] is False  # under the canonical id, once
    assert sp["rega:bond 9"]["what"] is None and [d["datum"] for d in sp["rega:bond 9"]["data"]] == ["rega/t_bare"]


def test_a_specimen_measured_three_ways_is_a_candidate_for_a_joint_test(tmp_path):
    """A specimen with three or more distinct quantities measured on it is marked as a candidate for a joint test."""
    root = _corpus(tmp_path, **{"records/rega/data.yaml": lambda d: [x.update(specimen="bond 3") for x in d]})
    b3 = next(s for s in _syn(root, tmp_path)["specimens"] if s["id"] == "bond_3")
    assert len(b3["measured"]) >= 3 and b3["joint_candidate"] is True


def test_a_run_carries_the_specimen_of_its_inputs_and_a_comparison_between_specimens_is_noted(tmp_path):
    """A run's output is of the specimen its inputs share; compared with a value of another specimen, the comparison keeps its verdict and says the specimens differ."""
    same = _syn(_corpus(tmp_path / "a"), tmp_path / "a")
    row = next(v for v in same["papers"]["regb"]["verdicts"] if v["comparison"] == "cmp_double")
    assert row["specimen_note"] is None
    root = _corpus(tmp_path / "b", **{"records/regb/data.yaml": lambda d: next(x for x in d if x["id"] == "tau_b").update(specimen="molecule D")})
    other = _syn(root, tmp_path / "b")
    row2 = next(v for v in other["papers"]["regb"]["verdicts"] if v["comparison"] == "cmp_double")
    assert row2["verdict"] == row["verdict"] and "bond_3" in row2["specimen_note"] and "molecule D" in row2["specimen_note"]


def test_a_specimen_label_the_corpus_maps_must_be_used_by_the_record(tmp_path):
    """A label that specimens.yaml gives for a record, which no datum or run of that record carries, draws a warning."""
    root = _corpus(tmp_path, **{"records/regb/data.yaml": lambda d: [x.pop("specimen", None) for x in d]})
    rep = validate(load_record(root / "records" / "regb"), run=False)
    assert any("molecule C" in w and "specimens.yaml" in w for w in rep.warnings)

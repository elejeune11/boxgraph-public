"""Ranges and referents on model inputs: every bound cites a datum, and the build reports them."""

import shutil
from pathlib import Path

import yaml

from boxgraph.store import load_record
from boxgraph.synthesis import build_synthesis, to_json
from boxgraph.validate import validate, validate_path

FX = Path(__file__).parent / "fixtures" / "matrix_corpus"
BOUNDS = [
    {"id": "t0_low", "quantity": "lifetime", "unit": "s", "origin": "reported", "printed": "3.0", "citation": {"page": 1, "quote": "t0 = 4.0 s"}},
    {"id": "t0_high", "quantity": "lifetime", "unit": "ms", "origin": "reported", "printed": "5000", "citation": {"page": 1, "quote": "t0 = 4.0 s"}},
]
RANGE = {"lower": {"datum": "t0_low", "kind": "independent_measurement"}, "upper": {"datum": "t0_high", "kind": "author_fit"}}


def _corpus(tmp_path: Path, rng: dict | None = RANGE, referent: dict | None = None, bounds=BOUNDS) -> Path:
    root = tmp_path / "corpus"
    shutil.copytree(FX, root)
    rec = root / "records" / "mxa"
    data = yaml.safe_load((rec / "data.yaml").read_text()) + list(bounds)
    (rec / "data.yaml").write_text(yaml.safe_dump(data, sort_keys=False))
    f = rec / "models" / "cooling" / "model.yaml"
    m = yaml.safe_load(f.read_text())
    if rng is not None:
        m["inputs"]["t0"]["range"] = rng
    if referent is not None:
        m["inputs"]["t0"]["referent"] = referent
    f.write_text(yaml.safe_dump(m, sort_keys=False))
    return root


def test_a_range_whose_bound_cites_no_datum_fails_validation(tmp_path):
    """A range on a model input whose bound names no datum, or a datum the record does not hold, makes the record unsound."""
    bare = _corpus(tmp_path / "a", {"lower": {"kind": "physical_limit"}, "upper": RANGE["upper"]})
    assert not validate_path(bare / "records" / "mxa", run=False).sound
    gone = _corpus(tmp_path / "b", {"lower": {"datum": "nowhere", "kind": "physical_limit"}, "upper": RANGE["upper"]})
    assert any("t0" in e and "nowhere" in e for e in validate(load_record(gone / "records" / "mxa"), run=False).errors)
    assert validate(load_record(_corpus(tmp_path / "c") / "records" / "mxa"), run=False).sound


def test_a_range_must_fit_its_port_and_run_upward(tmp_path):
    """A bound of another dimension than its port, or a lower bound above the upper, is an error; a range on an output is too."""
    wrong = _corpus(tmp_path / "a", {"lower": {"datum": "Tr", "kind": "other_preparation"}, "upper": RANGE["upper"]})
    assert any("t0" in e and "Tr" in e for e in validate(load_record(wrong / "records" / "mxa"), run=False).errors)
    down = _corpus(tmp_path / "b", {"lower": RANGE["upper"], "upper": RANGE["lower"]})
    assert any("t0" in e and "lower" in e for e in validate(load_record(down / "records" / "mxa"), run=False).errors)


def test_the_build_lists_each_range_with_its_bounds_in_the_port_unit(tmp_path):
    """The synthesis lists every ranged input with both bounds in the port's unit, the datum and kind behind each, and what the parameter stands for."""
    root = _corpus(tmp_path, referent={"what": "the lifetime at the reference temperature", "known": "measured"})
    (r,) = to_json(build_synthesis(root / "records", cache_dir=tmp_path / "c"))["ranges"]
    assert r["model"] == "mxa/cooling" and r["input"] == "t0" and r["unit"] == "s" and r["scale"] == "linear"
    assert r["lower"] == {"value": 3.0, "datum": "mxa/t0_low", "kind": "independent_measurement", "printed": "3.0", "page": 1}
    assert r["upper"]["value"] == 5.0 and r["upper"]["kind"] == "author_fit"
    assert r["referent"] == {"what": "the lifetime at the reference temperature", "known": "measured"}
    assert r["baseline"] == {"run": "mxa/run_cool", "value": 4.0, "inside": True}


def test_one_datum_printed_as_a_range_can_give_both_bounds(tmp_path):
    """A datum printed as a range gives its lower end as a lower bound and its upper end as an upper bound."""
    both = [{"id": "t0_prior", "quantity": "lifetime", "unit": "s", "origin": "reported", "printed": "2 to 6",
             "citation": {"page": 1, "quote": "t0 = 4.0 s"}}]
    rng = {"lower": {"datum": "t0_prior", "kind": "author_fit"}, "upper": {"datum": "t0_prior", "kind": "author_fit"}, "scale": "log"}
    (r,) = to_json(build_synthesis(_corpus(tmp_path, rng, bounds=both) / "records", cache_dir=tmp_path / "c"))["ranges"]
    assert (r["lower"]["value"], r["upper"]["value"], r["scale"]) == (2.0, 6.0, "log")


def test_a_protocol_is_also_run_at_the_ends_of_each_declared_range(tmp_path):
    """A protocol's result for a model with a ranged input also gives the output at each end of that range, the other inputs as they were."""
    (p,) = to_json(build_synthesis(_corpus(tmp_path) / "records", cache_dir=tmp_path / "c"))["protocols"]
    a = next(r for r in p["results"] if r["model"] == "mxa/cooling")
    assert a["range_ends"] == [{"input": "t0", "lower": [3.0, 2.5, 1.875], "upper": [5.0, 5.0 * 250 / 300, 3.125]}]
    assert next(r for r in p["results"] if r["model"] == "mxb/warm")["range_ends"] == []


def test_a_referent_says_what_a_parameter_stands_for(tmp_path):
    """A referent without a range is kept and listed for its model; how it is known must be one of the four ways."""
    root = _corpus(tmp_path / "a", None, {"what": "a reference lifetime", "known": "assumed"})
    assert validate(load_record(root / "records" / "mxa"), run=False).sound
    syn = to_json(build_synthesis(root / "records", cache_dir=tmp_path / "c"))
    assert syn["ranges"] == [] and syn["referents"] == [{"model": "mxa/cooling", "input": "t0", "what": "a reference lifetime", "known": "assumed"}]
    bad = _corpus(tmp_path / "b", None, {"what": "x", "known": "guessed"})
    assert not validate_path(bad / "records" / "mxa", run=False).sound

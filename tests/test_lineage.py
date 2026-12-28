"""fitted_to lineage: the build derives which data set a model, and so which comparisons are fits."""

import shutil
from pathlib import Path

import pytest
import yaml

from boxgraph.store import load_record
from boxgraph.synthesis import build_synthesis, check_validations, to_json
from boxgraph.validate import validate

FX = Path(__file__).parent / "fixtures"
VAL = "toy2/val_lifetime_vs_toy_curve"


def _edit(path: Path, fn) -> None:
    doc = yaml.safe_load(path.read_text())
    fn(doc)
    path.write_text(yaml.safe_dump(doc, sort_keys=False))


def _entry(doc: list, id_: str) -> dict:
    return next(x for x in doc if x["id"] == id_)


def _records(tmp_path: Path, **edits) -> Path:
    """The toy and toy2 fixtures, with `<record>/<file path>` -> a function that edits the parsed YAML."""
    root = tmp_path / "records"
    for name in ("toy", "toy2"):
        shutil.copytree(FX / name, root / name)
    for where, fn in edits.items():
        _edit(root / where, fn)
    return root


def _validation(root: Path, tmp_path: Path) -> dict:
    syn = to_json(build_synthesis(root, cache_dir=tmp_path / "c"))
    return next(v for v in syn["validations"] if v["id"] == VAL)


def test_a_validation_against_data_its_model_is_fitted_to_is_reported_as_fit_quality(tmp_path):
    """A validation entered as a test, against a datum named in its model's fitted_to, is reported as fit quality with the purpose that was written and the datum that makes it so."""
    root = _records(tmp_path, **{"toy2/models/lifetime/model.yaml": lambda m: m.update(fitted_to=["toy/t_curve"])})
    v = _validation(root, tmp_path)
    assert v["purpose"] == "fit_quality" and v["purpose_declared"] == "validation"
    assert v["verdict"] == "no verdict" and v["fit"]["n"] == 3
    assert [f["datum"] for f in v["fitted_to"]] == ["toy/t_curve"]


def test_a_validation_with_no_lineage_to_its_target_stays_a_test(tmp_path):
    """A validation whose model, inputs and relatives name no fitting data keeps its purpose and its verdict."""
    v = _validation(_records(tmp_path), tmp_path)
    assert v["purpose"] == "validation" and "purpose_declared" not in v and v["fitted_to"] == []
    assert v["verdict"] in ("reproduced", "close", "not reproduced")


def test_fitting_data_are_inherited_through_a_same_as_relation(tmp_path):
    """A model that is the same as one fitted to a datum inherits that datum: its validation against it is fit quality, and the relation that carried it is named."""
    root = _records(tmp_path, **{"toy/models/decay/model.yaml": lambda m: m.update(fitted_to=["t_curve"])})
    v = _validation(root, tmp_path)
    assert v["purpose"] == "fit_quality"
    f = v["fitted_to"][0]
    assert f["datum"] == "toy/t_curve" and "toy/decay" in f["through"] and "rel_same" in f["through"]


def test_fitting_data_named_on_an_input_value_reach_the_validation(tmp_path):
    """A value that says which data it was fitted to makes every validation that uses it, against those data, a fit."""
    root = _records(tmp_path, **{"toy2/data.yaml": lambda d: _entry(d, "tau0").update(fitted_to=["toy/t_curve"])})
    v = _validation(root, tmp_path)
    assert v["purpose"] == "fit_quality" and "toy2/tau0" in v["fitted_to"][0]["through"]
    assert v["dof"]["n_fitted_or_tuned_inputs"] == 1


def test_a_cited_value_is_the_same_datum_for_lineage(tmp_path):
    """A model fitted to a value that is cited from another record's datum counts as fitted to that datum too."""
    def cite(d):
        d.append({"id": "curve_cited", "quantity": "tau", "unit": "ms", "origin": "reported", "printed": "5000",
                  "from_source": "toy", "from_datum": "t_curve", "citation": {"none": "test fixture"}})
    root = _records(tmp_path, **{"toy2/data.yaml": cite,
                                 "toy2/models/lifetime/model.yaml": lambda m: m.update(fitted_to=["curve_cited"])})
    v = _validation(root, tmp_path)
    assert v["purpose"] == "fit_quality" and v["fitted_to"][0]["datum"] == "toy/t_curve"


def test_the_gate_and_the_build_agree_on_a_derived_fit(tmp_path):
    """The validations command derives fit quality the same way the full build does."""
    root = _records(tmp_path, **{"toy/models/decay/model.yaml": lambda m: m.update(fitted_to=["t_curve"])})
    (v,) = check_validations(root, ["toy", "toy2"], cache_dir=tmp_path / "c")
    assert v["purpose"] == "fit_quality" and v["purpose_declared"] == "validation"


def test_a_comparison_inside_a_record_against_fitting_data_is_a_fit(tmp_path):
    """A record's own comparison entered as a validation, of a model against a datum it is fitted to, is reported as fit quality."""
    root = _records(tmp_path, **{
        "toy/models/decay/model.yaml": lambda m: m.update(fitted_to=["t_curve"]),
        "toy/comparisons.yaml": lambda c: _entry(c, "cmp_curve").update(purpose="validation")})
    syn = to_json(build_synthesis(root, cache_dir=tmp_path / "c"))
    row = next(x for x in syn["papers"]["toy"]["verdicts"] if x["comparison"] == "cmp_curve")
    assert row["purpose"] == "fit_quality" and row["purpose_declared"] == "validation"
    assert row["verdict"] == "no verdict" and row["fitted_to"][0]["datum"] == "toy/t_curve"


def test_the_build_lists_for_each_datum_the_models_fitted_to_it_and_those_free_to_test_it(tmp_path):
    """The synthesis holds, for each datum that fits or tests a model, the models fitted to it and the models judged against it that are not."""
    root = _records(tmp_path, **{"toy/models/decay/model.yaml": lambda m: m.update(fitted_to=["t_hot"])})
    syn = to_json(build_synthesis(root, cache_dir=tmp_path / "c"))
    rows = {r["datum"]: r for r in syn["lineage"]["data"]}
    hot = rows["toy/t_hot"]
    # decay itself; the models stated the same as it; the one derived from it, and the one the same as that
    assert [m["model"] for m in hot["fitted"]] == ["toy/decay", "toy2/liar", "toy2/lifetime", "toy2/lifetime_nd",
                                                    "toy2/wrongsign", "toy2/zeroforce"]
    assert "toy2/linear" not in str(hot)  # an approximation of a model does not inherit its fitting data
    curve = rows["toy/t_curve"]
    assert curve["fitted"] == [] and [m["model"] for m in curve["free"]] == ["toy2/lifetime"]
    assert curve["free"][0]["tested_by"] == [VAL]


def test_fitted_to_must_name_a_datum_the_record_holds(tmp_path):
    """A fitted_to that names no datum of the record, or the value itself, is an error; one that names another record's datum is left to the build."""
    root = _records(tmp_path, **{"toy2/data.yaml": lambda d: (_entry(d, "tau0").update(fitted_to=["nowhere", "tau0"]),
                                                              _entry(d, "fb").update(fitted_to=["toy/t_curve"]))})
    errors = [e for e in validate(load_record(root / "toy2"), run=False).errors if "fitted_to" in e]
    assert len(errors) == 2 and any("nowhere" in e for e in errors) and any("itself" in e for e in errors)


def test_a_fitted_to_that_names_nothing_in_the_corpus_is_listed(tmp_path):
    """A fitted_to that names a datum no record holds changes no verdict and is listed by the build as unresolved."""
    root = _records(tmp_path, **{"toy2/models/lifetime/model.yaml": lambda m: m.update(fitted_to=["toy/absent"])})
    syn = to_json(build_synthesis(root, cache_dir=tmp_path / "c"))
    assert syn["lineage"]["unresolved"] == [{"on": "toy2/lifetime", "names": "toy/absent"}]
    assert next(v for v in syn["validations"] if v["id"] == VAL)["purpose"] == "validation"


def test_a_value_the_authors_chose_is_counted_on_its_own(tmp_path):
    """A value with a stated basis and no fitting data is counted among a validation's chosen inputs, not its measured ones."""
    base = _validation(_records(tmp_path / "a"), tmp_path / "a")["dof"]
    root = _records(tmp_path / "b", **{"toy2/data.yaml": lambda d: _entry(d, "fb").update(basis="set by the authors")})
    dof = _validation(root, tmp_path / "b")["dof"]
    assert dof["n_chosen_inputs"] == 1 and "n_chosen_inputs" not in base
    assert dof["n_measured_inputs"] == base["n_measured_inputs"] - 1


@pytest.mark.parametrize("field", ["fitted_to", "basis"])
def test_records_without_the_lineage_fields_load_unchanged(field):
    """The lineage fields are optional: a fixture that predates them loads with none set."""
    rec = load_record(FX / "toy2").record
    assert all(not getattr(d, field) for d in rec.data)

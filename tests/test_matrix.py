"""Models run on observations and protocols no record asked for, and cycles of declared state schemes."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

from boxgraph.matrix import question_matrix, render_matrix
from boxgraph.store import load_protocols, load_record
from boxgraph.synthesis import build_synthesis, to_json
from boxgraph.validate import validate

FX = Path(__file__).parent / "fixtures" / "matrix_corpus"


def _corpus(tmp_path: Path, **edits) -> Path:
    root = tmp_path / "corpus"
    shutil.copytree(FX, root)
    for where, fn in edits.items():
        f = root / where
        doc = yaml.safe_load(f.read_text())
        fn(doc)
        f.write_text(yaml.safe_dump(doc, sort_keys=False))
    return root


def _matrix(root: Path, tmp_path: Path, question: str = "question.yaml") -> dict:
    return question_matrix(root / "records", yaml.safe_load((root / question).read_text()), cache_dir=tmp_path / "c")


def _conditions(tmp_path: Path, **edits) -> dict:
    """The matrix of the fixture's question about measurements made at stated conditions."""
    return _matrix(_corpus(tmp_path, **edits), tmp_path, "question_conditions.yaml")


def _cell(m: dict, model: str, obs: str) -> dict:
    return next(c for c in m["cells"] if c["model"] == model and c["observation"] == obs)


# ---- the matrix -------------------------------------------------------------------


def test_two_models_run_on_an_observation_that_neither_record_validates_against(tmp_path):
    """Two models of different records whose outputs are the observation's canonical quantity both run on it, under its conditions, with numbers and a verdict, though no record enters a validation."""
    m = _matrix(_corpus(tmp_path), tmp_path)
    assert m["models"] == ["mxa/cooling", "mxb/warm"]
    a, b = _cell(m, "mxa/cooling", "mxo/t_250"), _cell(m, "mxb/warm", "mxo/t_250")
    assert a["status"] == b["status"] == "checked"
    assert a["computed_value"] == 4.0 and a["verdict"] == "reproduced" and a["set"] == {"T": "250 K"}
    assert b["computed_value"] == 4.0 and b["baseline_run"] == "mxb/run_warm"  # at 250 K, not the 300 K of its own run
    assert a["dof"]["n_measured_inputs"] == 2 and a["fitted_to"] == []


def test_a_curve_observation_is_run_point_by_point_and_separates_the_models(tmp_path):
    """A curve observation sweeps the model input that is its index quantity: the model of the right shape reproduces it and the other does not."""
    m = _matrix(_corpus(tmp_path), tmp_path)
    a, b = _cell(m, "mxa/cooling", "mxo/t_series"), _cell(m, "mxb/warm", "mxo/t_series")
    assert a["computed_value"] == [4.0, 2.0] and a["verdict"] == "reproduced"
    assert b["computed_value"] == [4.0, 0.0] and b["verdict"] == "not reproduced"
    assert m["coverage"] == {"mxa/cooling": "2 of 3", "mxb/warm": "2 of 3"}


def test_what_cannot_be_matched_is_listed_and_not_guessed(tmp_path):
    """An observation whose quantity is not in the registry is listed as missing, and a model with no input for a curve's index, or for the observation's condition, gets a cell that is not scored and says why; nothing is made up."""
    root = _corpus(tmp_path, **{"records/mxb/quantities.yaml": lambda q: [x.pop("canonical") for x in q if x["id"] == "Tk"]})
    m = _matrix(root, tmp_path)
    why = {(x.get("model"), x["observation"]): x["why"] for x in m["missing"]}
    assert "registry" in why[(None, "mxo/ratio_obs")]
    assert not [c for c in m["cells"] if c["observation"] == "mxo/ratio_obs"]
    series, at_250 = _cell(m, "mxb/warm", "mxo/t_series"), _cell(m, "mxb/warm", "mxo/t_250")
    assert series["status"] == "not comparable" and "temperature" in series["reason"] and series["verdict"] is None
    assert at_250["status"] == "own inputs" and "temperature" in at_250["not_set"]  # at its own 300 K: not a prediction
    assert m["coverage"]["mxb/warm"] == "0 of 3"


def test_a_model_fitted_to_the_observation_is_labelled_fit_quality(tmp_path):
    """A cell whose model was fitted to the observation says so, and is a fit, not a test."""
    root = _corpus(tmp_path, **{"records/mxa/models/cooling/model.yaml": lambda d: d.update(fitted_to=["mxo/t_250"])})
    a = _cell(_matrix(root, tmp_path), "mxa/cooling", "mxo/t_250")
    assert a["purpose"] == "fit_quality" and a["fitted_to"][0]["datum"] == "mxo/t_250"
    assert _cell(_matrix(_corpus(tmp_path / "p"), tmp_path / "p"), "mxa/cooling", "mxo/t_250")["purpose"] == "validation"


def test_the_matrix_command_prints_the_cells(tmp_path):
    """`boxgraph matrix RECORDS --question FILE` prints each model against each observation, and the whole matrix as JSON."""
    root = _corpus(tmp_path)
    args = [sys.executable, "-m", "boxgraph", "matrix", str(root / "records"), "--question", str(root / "question.yaml"),
            "--cache", str(tmp_path / "c")]
    r = subprocess.run(args, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert "mxa/cooling" in r.stdout and "mxo/t_series" in r.stdout and "not reproduced" in r.stdout
    m = json.loads(subprocess.run([*args, "--json"], capture_output=True, text=True).stdout)
    assert m["question"] == "lifetime_when_cold" and len(m["cells"]) == 4


# ---- the matrix: conditions, required conditions, data reductions, series ----------


def test_a_condition_is_set_on_the_model_in_the_models_own_sign_convention(tmp_path):
    """A condition of the observation is set on the model input of the same canonical quantity, converted from the observation's declared convention to the model's, and the cell says so."""
    c = _cell(_conditions(tmp_path), "mxc/relax", "mxp/r_5")
    assert c["status"] == "checked" and c["set"] == {"x": "5 mm"} and c["given"] == {"x": -5.0}
    assert c["computed_value"] == 2.0 and c["verdict"] == "reproduced"  # at x = 0, the model's own run, it gives 4.0
    assert any("convention" in n and "mxp/position" in n for n in c["notes"]) and c["caveats"] == []


def test_a_condition_the_model_varies_with_and_the_observation_omits_is_named_not_defaulted(tmp_path):
    """Where the observation gives no value of a canonical quantity that is an input of the model and a stated condition of such measurements, the cell is not scored at the model's own value: it names the missing condition."""
    c = _cell(_conditions(tmp_path), "mxc/relax", "mxp/r_bare")
    assert c["status"] == "not comparable" and "displacement" in c["reason"] and "x" in c["reason"]
    assert c["computed_value"] is None and c["verdict"] is None and c["miss"] is None


def test_a_required_condition_the_model_cannot_take_is_not_scored_as_a_miss(tmp_path):
    """Where the registry requires a condition, the observation's value of it differs from the one the model's run holds, and the model has no input for it, the cell is not comparable and gives both values."""
    m = _conditions(tmp_path)
    c = _cell(m, "mxc/relax", "mxp/r_hot")
    assert c["status"] == "not comparable" and c["miss"] is None and c["verdict"] is None
    assert all(w in c["reason"] for w in ("temperature", "300 K", "280 K", "no input"))
    assert m["coverage"]["mxc/relax"] == "1 of 4"


def test_a_tolerance_on_a_condition_is_the_questions_and_is_shown(tmp_path):
    """A question may say how far a required condition may differ (`within`); the cell is then scored and carries the two values and the tolerance as a caveat."""
    c = _cell(_conditions(tmp_path, **{"question_conditions.yaml": lambda q: q.update(within={"temperature": "25 K"})}),
              "mxc/relax", "mxp/r_hot")
    assert c["status"] == "checked" and c["computed_value"] == 2.0 and c["verdict"] == "not reproduced"
    assert any("300 K" in x and "280 K" in x and "25 K" in x for x in c["caveats"])


def test_a_model_whose_run_holds_no_value_of_a_required_condition_says_so(tmp_path):
    """Where the model's run states no value of a condition the quantity requires, and the model has no input for it, the cell is scored with a caveat naming the condition."""
    c = _cell(_conditions(tmp_path, **{"records/mxc/data.yaml": lambda d: [x.pop("conditions", None) for x in d]}),
              "mxc/relax", "mxp/r_5")
    assert c["status"] == "checked" and any("temperature" in x and "280 K" in x for x in c["caveats"])


def test_a_data_reduction_run_at_its_own_inputs_is_listed_apart_from_the_predictions(tmp_path):
    """A model that takes none of the observation's conditions is run at its own inputs and listed under its own heading with its declared role, never among the predictions, and counts for no coverage."""
    m = _conditions(tmp_path)
    c = _cell(m, "mxc/halve", "mxp/r_5")
    assert c["status"] == "own inputs" and c["role"] == "processing" and c["computed_value"] == 3.0
    assert "run_halve" in c["reason"] and m["coverage"]["mxc/halve"] == "0 of 4"
    text = render_matrix(m)
    apart = text.index("Run at the model's own inputs")
    assert text.index("mxc/relax") < text.index("Not comparable") < apart < text.index("mxc/halve")
    assert "mxc/halve" not in text[:apart]


def test_a_series_is_compared_with_a_curve_output_over_the_same_index(tmp_path):
    """A series indexed by a quantity is compared with a model output that is a curve over the same canonical quantity, at the observation's conditions and x values, with each value placed in the printed interval."""
    c = _cell(_conditions(tmp_path), "mxc/decay", "mxp/trace")
    assert c["status"] == "checked" and c["over"] == "elapsed_time" and c["set"] == {"x": "5 mm"}
    assert c["computed_value"] == [0.5, 0.25] and c["verdict"] == "reproduced" and c["inside_printed_interval"] == [True, True]
    assert c["per_value"] == ["reproduced", "reproduced"] and c["miss"]["n"] == 2


def test_a_series_off_the_models_x_values_is_not_compared_by_position(tmp_path):
    """A curve output that has no value at each x of the series is not comparable, by the rule for curves in records: the same x values, never list position."""
    def edit(d):
        d[-1]["table"]["index"] = ["2", "5"]

    c = _cell(_conditions(tmp_path, **{"records/mxp/data.yaml": edit}), "mxc/decay", "mxp/trace")
    assert c["status"] == "not comparable" and "same x values" in c["reason"] and c["verdict"] is None


def test_every_cell_says_its_status_and_why_and_the_matrix_is_the_same_twice(tmp_path):
    """Every pair of an observation and a model giving its quantity is a cell with one of three statuses and a reason, and two runs give the same matrix and the same text."""
    a, b = _conditions(tmp_path / "a"), _conditions(tmp_path / "b")
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True) and render_matrix(a) == render_matrix(b)
    assert {c["status"] for c in a["cells"]} == {"checked", "not comparable", "own inputs"}
    assert all(c["reason"] for c in a["cells"])
    assert len(a["cells"]) == 3 * 2 + 1  # three relaxation times on two models, the series on one


# ---- protocols --------------------------------------------------------------------


def test_the_protocols_of_a_corpus_are_found_beside_its_records_folder():
    """A corpus's protocols.yaml, beside the records folder, lists its protocols; a corpus without it has none."""
    (p,) = load_protocols(FX / "records")
    assert p.id == "temperature_series" and p.vary == "temperature" and p.values == ["250", "300", "400"]
    assert load_protocols(FX.parent / "toy") == []


def test_two_models_return_a_curve_from_one_protocol_without_either_record_asking(tmp_path):
    """The build runs a corpus protocol on every model whose ports allow it: two models of different records each return the observed quantity at the protocol's values, marked as results of this work."""
    (p,) = to_json(build_synthesis(_corpus(tmp_path) / "records", cache_dir=tmp_path / "c"))["protocols"]
    got = {r["model"]: r for r in p["results"]}
    assert sorted(got) == ["mxa/cooling", "mxb/warm"]
    assert got["mxa/cooling"]["y"] == [4.0, 4.0 * 250 / 300, 2.5] and got["mxa/cooling"]["x"] == [250.0, 300.0, 400.0]
    assert got["mxb/warm"]["y"] == [4.0, 4.0 * (2 - 300 / 250.0), 4.0 * (2 - 400 / 250.0)]
    assert got["mxb/warm"]["reported"] == got["mxa/cooling"]["reported"] == [False, True, False]  # 300 K is what their own runs use
    assert "this work" in p["label"] and p["cannot"] == []


def test_a_model_whose_ports_do_not_allow_a_protocol_is_listed_with_the_reason(tmp_path):
    """A model that gives the observed quantity but has no input for the varied one is not run, and the protocol says why."""
    root = _corpus(tmp_path, **{"records/mxb/quantities.yaml": lambda q: [x.pop("canonical") for x in q if x["id"] == "Tk"]})
    (p,) = to_json(build_synthesis(root / "records", cache_dir=tmp_path / "c"))["protocols"]
    assert [r["model"] for r in p["results"]] == ["mxa/cooling"]
    assert p["cannot"] == [{"model": "mxb/warm", "why": "no input of it is temperature"}]


# ---- cycles of a state scheme -----------------------------------------------------


def _cycles(root: Path, tmp_path: Path) -> tuple[list[dict], dict]:
    syn = to_json(build_synthesis(root / "records", cache_dir=tmp_path / "c"))
    return syn["cycle_checks"], syn


def _drop_return(d: dict) -> None:
    d["scheme"]["transitions"] = [t for t in d["scheme"]["transitions"] if (t["from"], t["to"]) != ("C", "A")]


def test_a_balanced_cycle_is_not_reported(tmp_path):
    """A three-state cycle whose rates multiply to the same product both ways round is checked at each point and found balanced; nothing is reported."""
    checks, syn = _cycles(_corpus(tmp_path), tmp_path)
    (c,) = checks
    assert c["model"] == "mxa/ring" and c["cycle"] == ["A", "B", "C"] and c["status"] == "balanced" and c["points"] == 3
    assert not [f for f in syn["findings"] if f["kind"] == "cycle_imbalance"]


def test_a_cycle_with_one_irreversible_step_is_reported(tmp_path):
    """A three-state cycle with one irreversible step is reported as a question about the model, with the two products, and reaches the review queue."""
    root = _corpus(tmp_path, **{"records/mxa/models/ring/model.yaml": _drop_return})
    checks, syn = _cycles(root, tmp_path)
    (c,) = checks
    assert c["status"] == "unbalanced" and c["irreversible"] == ["A -> C"] and min(c["forward"], c["backward"]) == 0.0 and max(c["forward"], c["backward"]) > 0
    (f,) = [f for f in syn["findings"] if f["kind"] == "cycle_imbalance"]
    assert f["subject"] == "mxa/ring" and "A -> C" in f["detail"]
    assert "mxa/ring" in [e["id"] for e in syn["review_queue"] if e["kind"] == "cycle_imbalance"]


def test_a_cycle_the_model_says_is_driven_is_not_a_finding(tmp_path):
    """Where the model names what drives the cycle, the imbalance is recorded as driven and is not a finding."""
    def edit(d):
        _drop_return(d)
        d["scheme"]["driven_by"] = "ATP hydrolysis at the C to A step"

    checks, syn = _cycles(_corpus(tmp_path, **{"records/mxa/models/ring/model.yaml": edit}), tmp_path)
    assert checks[0]["status"] == "driven" and not [f for f in syn["findings"] if f["kind"] == "cycle_imbalance"]


def test_a_scheme_must_be_readable(tmp_path):
    """A scheme whose transition names an unknown state, or whose rate uses a symbol the check points do not give, is an error."""
    def edit(d):
        d["scheme"]["transitions"].append({"from": "A", "to": "Z", "rate": "k * q"})

    root = _corpus(tmp_path, **{"records/mxa/models/ring/model.yaml": edit})
    errs = validate(load_record(root / "records" / "mxa"), run=False).errors
    assert any("Z" in e and "state" in e for e in errs) and any("q" in e and "at" in e for e in errs)

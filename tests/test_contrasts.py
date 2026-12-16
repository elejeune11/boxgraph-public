"""Paired contrasts, directional sign checks, null-effect invariance, multi-output bundles, and forward predictions (04-synthesis.md)."""

import textwrap
from pathlib import Path

import yaml

from boxgraph.overview import overview_data, render_overview
from boxgraph.report import build_index, render_html, render_markdown, review, trace_check
from boxgraph.store import load_record
from boxgraph.synthesis import build_synthesis, to_json
from boxgraph.validate import validate


def _write_yaml(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True))


def _make_contrast_corpus(root: Path, validations: list[dict], *, extra_model_code: str | None = None) -> Path:
    """Create a generic two-record corpus: `exp` (measurements) and `theory` (a generic 2-output model)."""
    # Record 1: experimental measurements (completely generic physical quantities)
    exp = root / "exp"
    _write_yaml(exp / "source.yaml", {
        "id": "exp", "kind": "article", "title": "Experimental measurements",
        "authors": ["A. One"], "year": 2020,
        "reader": {"kind": "human", "name": "test", "date": "2026-01-01"},
    })
    _write_yaml(exp / "quantities.yaml", [
        {"id": "length", "name": "length", "dimension": "[length]"},
        {"id": "rate", "name": "rate", "dimension": "1 / [time]"},
        {"id": "ratio", "name": "dimensionless ratio", "dimension": "dimensionless"},
        {"id": "count", "name": "count", "dimension": "dimensionless"},
    ])
    _write_yaml(exp / "data.yaml", [
        {"id": "y_ctrl", "quantity": "length", "unit": "m", "origin": "measured", "printed": "2.0 ± 0.1",
         "citation": {"page": 1, "quote": "y_ctrl = 2.0 ± 0.1 m"}},
        {"id": "y_pert", "quantity": "length", "unit": "m", "origin": "measured", "printed": "4.0 ± 0.2",
         "citation": {"page": 1, "quote": "y_pert = 4.0 ± 0.2 m"}},
        {"id": "y_null", "quantity": "length", "unit": "m", "origin": "measured", "printed": "2.02 ± 0.1",
         "citation": {"page": 1, "quote": "y_null = 2.02 ± 0.1 m"}},
        {"id": "y_ratio", "quantity": "ratio", "unit": "1", "origin": "derived", "printed": "2.0 ± 0.1",
         "citation": {"page": 1, "quote": "ratio = 2.0 ± 0.1"}},
        {"id": "y_diff", "quantity": "length", "unit": "cm", "origin": "derived", "printed": "200 ± 10",
         "citation": {"page": 1, "quote": "diff = 200 ± 10 cm"}},
        {"id": "z_ctrl", "quantity": "count", "unit": "1", "origin": "measured", "printed": "10.0 ± 0.5",
         "citation": {"page": 1, "quote": "z_ctrl = 10.0 ± 0.5"}},
        {"id": "z_pert", "quantity": "count", "unit": "1", "origin": "measured", "printed": "5.0 ± 0.5",
         "citation": {"page": 1, "quote": "z_pert = 5.0 ± 0.5"}},
        {"id": "y_zero_straddle", "quantity": "length", "unit": "m", "origin": "measured", "printed": "0.0 ± 0.5",
         "citation": {"page": 1, "quote": "y_zero = 0.0 ± 0.5 m"}},
    ])

    # Record 2: theory model y = a * x * scale_setting, z = b / x
    th = root / "theory"
    _write_yaml(th / "source.yaml", {
        "id": "theory", "kind": "article", "title": "Generic scaling model",
        "authors": ["B. Two"], "year": 2021,
        "reader": {"kind": "human", "name": "test", "date": "2026-01-01"},
    })
    _write_yaml(th / "quantities.yaml", [
        {"id": "L", "name": "length", "dimension": "[length]"},
        {"id": "X", "name": "control parameter", "dimension": "dimensionless"},
        {"id": "N", "name": "count", "dimension": "dimensionless"},
        {"id": "R", "name": "ratio", "dimension": "dimensionless"},
    ])
    _write_yaml(th / "data.yaml", [
        {"id": "a0", "quantity": "L", "unit": "m", "origin": "reported", "printed": "2.0",
         "citation": {"page": 1, "quote": "a0 = 2.0 m"}},
        {"id": "x_base", "quantity": "X", "unit": "1", "origin": "reported", "printed": "1.0",
         "citation": {"page": 1, "quote": "x_base = 1.0"}},
        {"id": "x_high", "quantity": "X", "unit": "1", "origin": "reported", "printed": "2.0",
         "citation": {"page": 1, "quote": "x_high = 2.0"}},
        {"id": "x_zero", "quantity": "X", "unit": "1", "origin": "reported", "printed": "0.0",
         "citation": {"page": 1, "quote": "x_zero = 0.0"}},
        {"id": "b0", "quantity": "N", "unit": "1", "origin": "reported", "printed": "10.0",
         "citation": {"page": 1, "quote": "b0 = 10.0"}},
    ])
    _write_yaml(th / "models" / "coupled" / "model.yaml", {
        "id": "coupled", "name": "Generic coupled model",
        "stated": {"page": 1, "quote": "y = a * x * k, z = b / x"},
        "inputs": {
            "a": {"quantity": "L", "unit": "m"},
            "x": {"quantity": "X", "unit": "1"},
            "b": {"quantity": "N", "unit": "1"},
        },
        "outputs": {
            "y": {"quantity": "L", "unit": "m"},
            "z": {"quantity": "N", "unit": "1"},
        },
        "settings": {"k": 1.0},
    })
    code = extra_model_code or textwrap.dedent("""
        def run(inputs, settings):
            x = inputs["x"]
            k = settings.get("k", 1.0)
            y = inputs["a"] * x * k
            z = inputs["b"] / x if x != 0 else None
            return {"y": y, "z": z}
    """)
    (th / "models" / "coupled" / "model.py").write_text(code)
    _write_yaml(th / "runs.yaml", [
        {"id": "r0", "model": "coupled", "inputs": {"a": "a0", "x": "x_base", "b": "b0"},
         "outputs": {"y": "y0_pred", "z": "z0_pred"}},
    ])
    _write_yaml(th / "validations.yaml", validations)
    return root


def test_paired_contrast_ratio_against_printed_contrast_datum(tmp_path):
    """A paired contrast computes ratio = out_perturbed / out_baseline and judges it against a printed dimensionless contrast datum."""
    root = _make_contrast_corpus(tmp_path / "r", [{
        "id": "v_ratio_printed",
        "model": "coupled",
        "baseline": {"a": "a0", "x": "x_base", "b": "b0"},
        "perturbed": {"x": "x_high"},
        "operator": "ratio",
        "output": "y",
        "against": "exp/y_ratio",
        "quantities": {"exp/ratio": "R"},
        "basis": "doubling x doubles y",
    }])
    assert validate(load_record(root / "theory"), run=False).sound
    syn = build_synthesis(root, cache_dir=tmp_path / "c")
    v = next(x for x in syn["validations"] if x["id"] == "theory/v_ratio_printed")
    assert v["status"] == "checked" and v["verdict"] == "reproduced"
    assert abs(v["computed_value"] - 2.0) < 1e-12
    assert v["operator"] == "ratio"
    assert abs(v["baseline_value"] - 2.0) < 1e-12 and abs(v["perturbed_value"] - 4.0) < 1e-12


def test_paired_contrast_difference_and_relative_change_from_empirical_pair(tmp_path):
    """A paired contrast with baseline_against and perturbed_against propagates empirical uncertainty intervals for difference, ratio, and relative_change."""
    root = _make_contrast_corpus(tmp_path / "r", [
        {
            "id": "v_diff_pair",
            "model": "coupled",
            "baseline": {"a": "a0", "x": "x_base", "b": "b0"},
            "perturbed": {"x": "x_high"},
            "operator": "difference",
            "output": "y",
            "baseline_against": "exp/y_ctrl",
            "perturbed_against": "exp/y_pert",
            "quantities": {"exp/length": "L"},
            "basis": "empirical difference 4.0 - 2.0 = 2.0 ± 0.3 m",
        },
        {
            "id": "v_rel_pair",
            "model": "coupled",
            "baseline": {"a": "a0", "x": "x_base", "b": "b0"},
            "perturbed": {"x": "x_high"},
            "operator": "relative_change",
            "output": "y",
            "baseline_against": "exp/y_ctrl",
            "perturbed_against": "exp/y_pert",
            "quantities": {"exp/length": "L"},
            "basis": "empirical relative change +100%",
        },
        {
            "id": "v_diff_cm",
            "model": "coupled",
            "baseline": {"a": "a0", "x": "x_base", "b": "b0"},
            "perturbed": {"x": "x_high"},
            "operator": "difference",
            "output": "y",
            "against": "exp/y_diff",
            "quantities": {"exp/length": "L"},
            "basis": "unit conversion from m to cm on difference contrast",
        },
    ])
    assert validate(load_record(root / "theory"), run=False).sound
    syn = build_synthesis(root, cache_dir=tmp_path / "c")
    by = {x["id"]: x for x in syn["validations"]}
    assert by["theory/v_diff_pair"]["verdict"] == "reproduced"
    assert abs(by["theory/v_diff_pair"]["computed_value"] - 2.0) < 1e-12
    assert by["theory/v_rel_pair"]["verdict"] == "reproduced"
    assert abs(by["theory/v_rel_pair"]["computed_value"] - 1.0) < 1e-12
    assert by["theory/v_diff_cm"]["verdict"] == "reproduced"
    assert abs(by["theory/v_diff_cm"]["computed_value"] - 200.0) < 1e-9


def test_directional_sign_and_null_effect_invariance_checks(tmp_path):
    """Sign checks judge qualitative perturbation direction and invariance checks judge null effects within empirical precision or declared tolerance."""
    root = _make_contrast_corpus(tmp_path / "r", [
        {
            "id": "v_sign_pos_ok",
            "model": "coupled",
            "baseline": {"a": "a0", "x": "x_base", "b": "b0"},
            "perturbed": {"x": "x_high"},
            "operator": "sign",
            "output": "y",
            "expected_sign": "+",
            "basis": "increasing x increases y",
        },
        {
            "id": "v_sign_neg_fail",
            "model": "coupled",
            "baseline": {"a": "a0", "x": "x_base", "b": "b0"},
            "perturbed": {"x": "x_high"},
            "operator": "sign",
            "output": "y",
            "expected_sign": "-",
            "basis": "wrong direction expected",
        },
        {
            "id": "v_inv_pass_emp",
            "model": "coupled",
            "baseline": {"a": "a0", "x": "x_base", "b": "b0"},
            "perturbed": {"b": "b0"},
            "operator": "invariance",
            "output": "y",
            "baseline_against": "exp/y_ctrl",
            "perturbed_against": "exp/y_null",
            "quantities": {"exp/length": "L"},
            "basis": "y is invariant to b, matching empirical null contrast",
        },
        {
            "id": "v_inv_fail_emp",
            "model": "coupled",
            "baseline": {"a": "a0", "x": "x_base", "b": "b0"},
            "perturbed": {"x": "x_high"},
            "operator": "invariance",
            "output": "y",
            "baseline_against": "exp/y_ctrl",
            "perturbed_against": "exp/y_null",
            "quantities": {"exp/length": "L"},
            "basis": "model predicts +2 m shift where data show no change",
        },
        {
            "id": "v_inv_tol_pass",
            "model": "coupled",
            "baseline": {"a": "a0", "x": "x_base", "b": "b0"},
            "perturbed": {"k": 1.01},
            "operator": "invariance",
            "output": "y",
            "expected_sign": "0",
            "tolerance": "5%",
            "basis": "1% shift is inside 5% invariance tolerance",
        },
    ])
    rep = validate(load_record(root / "theory"), run=False)
    assert rep.sound, rep.errors
    syn = build_synthesis(root, cache_dir=tmp_path / "c")
    by = {x["id"]: x for x in syn["validations"]}
    assert by["theory/v_sign_pos_ok"]["verdict"] == "reproduced"
    assert by["theory/v_sign_pos_ok"]["computed_sign"] == "+"
    assert by["theory/v_sign_neg_fail"]["verdict"] == "not reproduced"
    assert by["theory/v_inv_pass_emp"]["verdict"] == "reproduced"
    assert by["theory/v_inv_fail_emp"]["verdict"] == "not reproduced"
    assert by["theory/v_inv_tol_pass"]["verdict"] == "reproduced"


def test_coupled_multi_output_bundle_scores_jointly_under_one_perturbation(tmp_path):
    """A multi-output bundle evaluates all declared outputs under the same perturbation and combines their verdicts jointly."""
    root = _make_contrast_corpus(tmp_path / "r", [
        {
            "id": "v_bundle_pass",
            "model": "coupled",
            "baseline": {"a": "a0", "x": "x_base", "b": "b0"},
            "perturbed": {"x": "x_high"},
            "operator": "ratio",
            "targets": [
                {"output": "y", "baseline_against": "exp/y_ctrl", "perturbed_against": "exp/y_pert"},
                {"output": "z", "operator": "sign", "expected_sign": "-"},
            ],
            "quantities": {"exp/length": "L", "exp/count": "N"},
            "basis": "doubling x doubles y and decreases z jointly",
        },
        {
            "id": "v_bundle_fail_one",
            "model": "coupled",
            "baseline": {"a": "a0", "x": "x_base", "b": "b0"},
            "perturbed": {"x": "x_high"},
            "operator": "ratio",
            "targets": [
                {"output": "y", "baseline_against": "exp/y_ctrl", "perturbed_against": "exp/y_pert"},
                {"output": "z", "operator": "sign", "expected_sign": "+"},
            ],
            "quantities": {"exp/length": "L", "exp/count": "N"},
            "basis": "y passes but z has wrong sign so joint bundle fails",
        },
    ])
    rep = validate(load_record(root / "theory"), run=False)
    assert rep.sound, rep.errors
    syn = build_synthesis(root, cache_dir=tmp_path / "c")
    by = {x["id"]: x for x in syn["validations"]}
    assert by["theory/v_bundle_pass"]["verdict"] == "reproduced"
    assert len(by["theory/v_bundle_pass"]["target_results"]) == 2
    assert by["theory/v_bundle_fail_one"]["verdict"] == "not reproduced"
    assert [t["verdict"] for t in by["theory/v_bundle_fail_one"]["target_results"]] == ["reproduced", "not reproduced"]


def test_contrast_forward_prediction_and_report_tracing(tmp_path):
    """A validation with purpose prediction computes predicted value and sign without an empirical target, and the written review traces every number."""
    root = _make_contrast_corpus(tmp_path / "r", [
        {
            "id": "v_pred_contrast",
            "model": "coupled",
            "baseline": {"a": "a0", "x": "x_base", "b": "b0"},
            "perturbed": {"x": "x_high"},
            "operator": "relative_change",
            "output": "y",
            "purpose": "prediction",
            "basis": "forward prediction of doubling x",
        },
        {
            "id": "v_ratio_emp",
            "model": "coupled",
            "baseline": {"a": "a0", "x": "x_base", "b": "b0"},
            "perturbed": {"x": "x_high"},
            "operator": "ratio",
            "output": "y",
            "baseline_against": "exp/y_ctrl",
            "perturbed_against": "exp/y_pert",
            "quantities": {"exp/length": "L"},
            "basis": "empirical ratio check",
        },
    ])
    assert validate(load_record(root / "theory"), run=False).sound
    syn = build_synthesis(root, cache_dir=tmp_path / "c")
    by = {x["id"]: x for x in syn["validations"]}
    pred = by["theory/v_pred_contrast"]
    assert pred["status"] == "checked" and pred["purpose"] == "prediction"
    assert pred["computed_sign"] == "+" and abs(pred["computed_value"] - 1.0) < 1e-12
    sents = review(syn)
    assert trace_check(sents, build_index(syn)) == []
    md = render_markdown(syn, sents)
    html = render_html(syn, sents)
    assert "v_ratio_emp" in md and "v_ratio_emp" in html
    ov = overview_data(to_json(syn))
    assert any(lk["kind"] == "validation" for lk in ov["links"])
    render_overview(to_json(syn), tmp_path / "ov")


def test_contrast_validation_errors_and_robustness_never_crash(tmp_path):
    """Malformed contrast validations, zero baselines, or incompatible contrast units become validation errors or unchecked verdicts, never crashes."""
    root = _make_contrast_corpus(tmp_path / "r", [
        {
            "id": "v_zero_base",
            "model": "coupled",
            "baseline": {"a": "a0", "x": "x_zero", "b": "b0"},
            "perturbed": {"x": "x_high"},
            "operator": "ratio",
            "output": "y",
            "against": "exp/y_ratio",
            "quantities": {"exp/ratio": "R"},
            "basis": "baseline y is zero so ratio is undefined",
        },
        {
            "id": "v_bad_unit_ratio",
            "model": "coupled",
            "baseline": {"a": "a0", "x": "x_base", "b": "b0"},
            "perturbed": {"x": "x_high"},
            "operator": "ratio",
            "output": "y",
            "against": "exp/y_pert",
            "quantities": {"exp/length": "L"},
            "basis": "ratio judged against dimensional length must be rejected",
        },
        {
            "id": "v_missing_ref",
            "model": "coupled",
            "baseline": {"a": "a0", "x": "x_base", "b": "b0"},
            "perturbed": {"x": "x_high"},
            "operator": "difference",
            "output": "y",
            "baseline_against": "missing_rec/y0",
            "perturbed_against": "exp/y_pert",
            "quantities": {"exp/length": "L"},
            "basis": "missing external record",
        },
        {
            "id": "v_zero_straddle_ratio",
            "model": "coupled",
            "baseline": {"a": "a0", "x": "x_base", "b": "b0"},
            "perturbed": {"x": "x_high"},
            "operator": "ratio",
            "output": "y",
            "baseline_against": "exp/y_zero_straddle",
            "perturbed_against": "exp/y_pert",
            "quantities": {"exp/length": "L"},
            "basis": "empirical baseline interval straddles zero",
        },
    ])
    syn = build_synthesis(root, cache_dir=tmp_path / "c")
    by = {x["id"]: x for x in syn["validations"]}
    assert by["theory/v_zero_base"]["status"].startswith("cannot be checked")
    assert by["theory/v_bad_unit_ratio"]["status"].startswith("cannot be checked")
    assert by["theory/v_missing_ref"]["status"].startswith("cannot be checked")
    assert by["theory/v_zero_straddle_ratio"]["status"].startswith("cannot be checked")

    # Validation catches missing operator when perturbed is supplied
    bad_root = _make_contrast_corpus(tmp_path / "bad", [{
        "id": "v_no_op",
        "model": "coupled",
        "baseline": {"a": "a0", "x": "x_base", "b": "b0"},
        "perturbed": {"x": "x_high"},
        "output": "y",
        "against": "exp/y_ratio",
        "basis": "missing operator",
    }])
    errs = validate(load_record(bad_root / "theory"), run=False).errors
    assert any("operator" in e for e in errs), errs


def test_check_validations_only_skips_invariance_referencing_outside_record(tmp_path):
    """Partial check_validations(only=...) skips sign/invariance validations whose inputs reference a record outside the requested subset."""
    from boxgraph.synthesis import check_validations

    root = _make_contrast_corpus(tmp_path / "r", [
        {
            "id": "v_inv_ext_input",
            "model": "coupled",
            "inputs": {"a": "a0", "b": "b0"},
            "baseline": {"x": "exp/y_ratio"},
            "perturbed": {"x": "exp/y_ratio"},
            "operator": "invariance",
            "output": "y",
            "expected_sign": "0",
            "tolerance": "5%",
            "quantities": {"exp/ratio": "X"},
            "basis": "invariance check whose baseline/perturbed inputs reference exp",
        },
    ])
    # Add an unrelated third record `other`
    other = root / "other"
    other.mkdir()
    (other / "source.yaml").write_text("id: other\nkind: article\ntitle: Other\nauthors: [C]\nyear: 2024\n")
    (other / "quantities.yaml").write_text("[]\n")
    (other / "data.yaml").write_text("[]\n")

    # Checking only (theory, other) must skip v_inv_ext_input rather than failing on missing `exp`
    res_other = check_validations(root, ["theory", "other"], cache_dir=tmp_path / "c")
    assert res_other == []

    # Checking (theory, exp) includes and reproduces v_inv_ext_input cleanly
    res_exp = check_validations(root, ["theory", "exp"], cache_dir=tmp_path / "c")
    assert len(res_exp) == 1
    assert res_exp[0]["status"] == "checked"
    assert res_exp[0]["verdict"] == "reproduced"

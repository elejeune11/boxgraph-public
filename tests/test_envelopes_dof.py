"""Cross-record parameter envelopes, origin/DOF provenance accounting, and single-perturbation degeneracy flags (02-boxgraph.md, 04-synthesis.md)."""

import textwrap
from pathlib import Path

import yaml

from boxgraph.engine import Builder
from boxgraph.report import build_index, render_html, render_markdown, review, trace_check
from boxgraph.store import load_record
from boxgraph.synthesis import build_synthesis


def _write_yaml(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True))


def _make_dof_corpus(root: Path, validations: list[dict], *, extra_added_ext: list[dict] | None = None) -> Path:
    """Create a generic two-record corpus with measured, added (with alternatives), and fitted/tuned inputs."""
    exp = root / "exp"
    _write_yaml(exp / "source.yaml", {
        "id": "exp", "kind": "article", "title": "Measured target record",
        "authors": ["A. One"], "year": 2020,
        "reader": {"kind": "human", "name": "test", "date": "2026-01-01"},
    })
    _write_yaml(exp / "quantities.yaml", [
        {"id": "Y", "name": "observable", "dimension": "[length]"},
        {"id": "C", "name": "factor", "dimension": "dimensionless"},
    ])
    _write_yaml(exp / "data.yaml", [
        {"id": "y_obs", "quantity": "Y", "unit": "m", "origin": "measured", "printed": "6.0 ± 0.2",
         "citation": {"page": 1, "quote": "y_obs = 6.0 ± 0.2 m"}},
        {"id": "y_ctrl", "quantity": "Y", "unit": "m", "origin": "measured", "printed": "2.0 ± 0.1",
         "citation": {"page": 1, "quote": "y_ctrl = 2.0 ± 0.1 m"}},
        {"id": "y_pert", "quantity": "Y", "unit": "m", "origin": "measured", "printed": "4.0 ± 0.2",
         "citation": {"page": 1, "quote": "y_pert = 4.0 ± 0.2 m"}},
    ])
    if extra_added_ext:
        _write_yaml(exp / "added.yaml", extra_added_ext)

    th = root / "theory"
    _write_yaml(th / "source.yaml", {
        "id": "theory", "kind": "article", "title": "Generic product model",
        "authors": ["B. Two"], "year": 2021,
        "reader": {"kind": "human", "name": "test", "date": "2026-01-01"},
    })
    _write_yaml(th / "quantities.yaml", [
        {"id": "L", "name": "length", "dimension": "[length]"},
        {"id": "K", "name": "dimensionless parameter", "dimension": "dimensionless"},
    ])
    _write_yaml(th / "data.yaml", [
        {"id": "a_meas", "quantity": "L", "unit": "m", "origin": "measured", "printed": "2.0",
         "citation": {"page": 1, "quote": "a = 2.0 m"}},
        {"id": "b_fit", "quantity": "K", "unit": "1", "origin": "fitted", "printed": "1.0",
         "citation": {"page": 1, "quote": "b = 1.0"}},
        {"id": "c_tuned", "quantity": "K", "unit": "1", "origin": "estimated", "printed": "3.0",
         "tuned_to": "y_paper", "citation": {"page": 1, "quote": "c = 3.0"}},
        {"id": "k_one", "quantity": "K", "unit": "1", "origin": "reported", "printed": "1.0",
         "citation": {"page": 1, "quote": "k = 1.0"}},
        {"id": "k_two", "quantity": "K", "unit": "1", "origin": "reported", "printed": "2.0",
         "citation": {"page": 1, "quote": "k = 2.0"}},
        {"id": "y_paper", "quantity": "L", "unit": "m", "origin": "predicted", "printed": "6.0",
         "citation": {"page": 1, "quote": "y = 6.0 m"}},
    ])
    _write_yaml(th / "added.yaml", [
        {"id": "p_add", "quantity": "K", "unit": "1", "printed": "1.0",
         "basis": "unstated factor 1", "alternatives": ["0.5", "2.0"]},
        {"id": "q_add", "quantity": "K", "unit": "1", "printed": "3.0",
         "basis": "unstated factor 2", "alternatives": ["2.0", "4.0"]},
    ])
    _write_yaml(th / "models" / "prod" / "model.yaml", {
        "id": "prod", "name": "Product model y = a * p * q",
        "stated": {"page": 1, "quote": "y = a * p * q"},
        "inputs": {
            "a": {"quantity": "L", "unit": "m"},
            "p": {"quantity": "K", "unit": "1"},
            "q": {"quantity": "K", "unit": "1"},
        },
        "outputs": {
            "y": {"quantity": "L", "unit": "m"},
            "y2": {"quantity": "L", "unit": "m"},
        },
    })
    (th / "models" / "prod" / "model.py").write_text(textwrap.dedent("""
        def run(inputs, settings):
            y = inputs["a"] * inputs["p"] * inputs["q"]
            return {"y": y, "y2": 2.0 * y}
    """))
    _write_yaml(th / "runs.yaml", [
        {"id": "r_within", "model": "prod", "inputs": {"a": "a_meas", "p": "b_fit", "q": "c_tuned"},
         "outputs": {"y": "y_pred"}},
    ])
    _write_yaml(th / "comparisons.yaml", [
        {"id": "cmp_within", "purpose": "reproduction", "computed": "y_pred", "printed": "y_paper"},
    ])
    _write_yaml(th / "validations.yaml", validations)
    return root


def test_cross_record_alternatives_one_at_a_time_and_joint_envelope(tmp_path):
    """Cross-record validations propagate Added.alternatives (one-at-a-time by default, or Cartesian corners with joint_envelope) and record envelope and depends_on_added."""
    root = _make_dof_corpus(tmp_path / "r", [
        {
            "id": "v_oat",
            "model": "prod",
            "inputs": {"a": "a_meas", "p": "p_add", "q": "q_add"},
            "output": "y",
            "against": "exp/y_obs",
            "quantities": {"exp/Y": "L"},
            "basis": "baseline 2*1*3 = 6 reproduces, alternatives flip it",
        },
        {
            "id": "v_joint",
            "model": "prod",
            "inputs": {"a": "a_meas", "p": "p_add", "q": "q_add"},
            "output": "y",
            "against": "exp/y_obs",
            "joint_envelope": True,
            "quantities": {"exp/Y": "L"},
            "basis": "Cartesian corners span 2*0.5*2 = 2 to 2*2*4 = 16",
        },
    ])
    syn = build_synthesis(root, cache_dir=tmp_path / "c")
    by = {x["id"]: x for x in syn["validations"]}

    oat = by["theory/v_oat"]
    assert oat["verdict"] == "reproduced"
    assert oat["depends_on_added"] is True
    assert len(oat["alternatives"]) == 4  # 2 for p_add + 2 for q_add
    assert oat["envelope"] == [3.0, 12.0]  # 2*0.5*3=3, 2*2*3=12, 2*1*2=4, 2*1*4=8

    jnt = by["theory/v_joint"]
    assert jnt["verdict"] == "reproduced"
    assert jnt["depends_on_added"] is True
    assert jnt["envelope"] == [2.0, 16.0]  # 2*0.5*2=2 to 2*2*4=16
    assert len(jnt["alternatives"]) == 8  # 3*3 - 1 baseline = 8 non-baseline corners


def test_external_added_input_alternatives_propagate_into_validation(tmp_path):
    """When a validation consumes an Added node from another record, that external Added node's alternatives also propagate."""
    root = _make_dof_corpus(
        tmp_path / "r",
        [{
            "id": "v_ext_added",
            "model": "prod",
            "inputs": {"a": "a_meas", "p": "exp/ext_add", "q": "k_one"},
            "output": "y",
            "against": "exp/y_obs",
            "quantities": {"exp/Y": "L", "exp/C": "K"},
            "basis": "uses external added parameter with alternatives",
        }],
        extra_added_ext=[{
            "id": "ext_add", "quantity": "C", "unit": "1", "printed": "3.0",
            "basis": "external unstated factor", "alternatives": ["1.0", "5.0"],
        }],
    )
    syn = build_synthesis(root, cache_dir=tmp_path / "c")
    v = next(x for x in syn["validations"] if x["id"] == "theory/v_ext_added")
    assert v["verdict"] == "reproduced"
    assert v["depends_on_added"] is True
    assert v["envelope"] == [2.0, 10.0]
    assert "exp/ext_add" in v["added"]


def test_origin_and_dof_accounting_on_comparisons_and_validations(tmp_path):
    """Every Comparison and CrossValidation attaches graph-derived counts of measured, added, fitted/tuned inputs and independent targets."""
    root = _make_dof_corpus(tmp_path / "r", [
        {
            "id": "v_mixed_dof",
            "model": "prod",
            "inputs": {"a": "a_meas", "p": "p_add", "q": "c_tuned"},
            "output": "y",
            "against": "exp/y_obs",
            "quantities": {"exp/Y": "L"},
            "basis": "1 measured + 1 added + 1 tuned input against 1 scalar target",
        },
        {
            "id": "v_bundle_dof",
            "model": "prod",
            "baseline": {"a": "a_meas", "p": "k_one", "q": "k_one"},
            "perturbed": {"p": "k_two"},
            "operator": "ratio",
            "targets": [
                {"output": "y", "baseline_against": "exp/y_ctrl", "perturbed_against": "exp/y_pert"},
                {"output": "y2", "operator": "sign", "expected_sign": "+"},
            ],
            "quantities": {"exp/Y": "L"},
            "basis": "0 added, 0 fitted/tuned, 2 independent targets",
        },
    ])
    b = Builder(load_record(root / "theory"), cache_dir=tmp_path / "c").build()
    cmp_dof = b.comparisons["cmp_within"].dof
    assert cmp_dof == {
        "n_measured_inputs": 1,  # a_meas
        "n_added_inputs": 0,
        "n_fitted_or_tuned_inputs": 2,  # b_fit (fitted) + c_tuned (tuned_to)
        "n_independent_targets": 1,
    }

    syn = build_synthesis(root, cache_dir=tmp_path / "c")
    paper_v = next(x for x in syn["papers"]["theory"]["verdicts"] if x["comparison"] == "cmp_within")
    assert paper_v["dof"] == cmp_dof

    by = {x["id"]: x for x in syn["validations"]}
    assert by["theory/v_mixed_dof"]["dof"] == {
        "n_measured_inputs": 1,
        "n_added_inputs": 1,
        "n_fitted_or_tuned_inputs": 1,
        "n_independent_targets": 1,
    }
    assert by["theory/v_bundle_dof"]["dof"] == {
        "n_measured_inputs": 3,  # a_meas, k_one, k_two
        "n_added_inputs": 0,
        "n_fitted_or_tuned_inputs": 0,
        "n_independent_targets": 2,
    }


def test_degeneracy_flag_emitted_when_distinct_single_input_perturbations_reproduce_same_target(tmp_path):
    """When two validations perturb different single inputs of the same model against the same target and both reproduce, Synthesis flags non-identifiability."""
    root = _make_dof_corpus(tmp_path / "r", [
        {
            "id": "v_pert_p",
            "model": "prod",
            "baseline": {"a": "a_meas", "p": "k_one", "q": "k_one"},
            "perturbed": {"p": "k_two"},
            "operator": "ratio",
            "output": "y",
            "baseline_against": "exp/y_ctrl",
            "perturbed_against": "exp/y_pert",
            "quantities": {"exp/Y": "L"},
            "basis": "doubling p reproduces the 2x shift",
        },
        {
            "id": "v_pert_q",
            "model": "prod",
            "baseline": {"a": "a_meas", "p": "k_one", "q": "k_one"},
            "perturbed": {"q": "k_two"},
            "operator": "ratio",
            "output": "y",
            "baseline_against": "exp/y_ctrl",
            "perturbed_against": "exp/y_pert",
            "quantities": {"exp/Y": "L"},
            "basis": "doubling q equally reproduces the same 2x shift",
        },
    ])
    syn = build_synthesis(root, cache_dir=tmp_path / "c")
    assert len(syn["degeneracies"]) == 1
    deg = syn["degeneracies"][0]
    assert deg["model"] == "theory/prod"
    assert deg["perturbed_inputs"] == ["p", "q"]
    assert deg["validations"] == ["theory/v_pert_p", "theory/v_pert_q"]

    findings = [f for f in syn["findings"] if f["kind"] == "non_identifiable"]
    assert len(findings) == 1
    assert findings[0]["signal_kind"] == "choice"
    assert findings[0]["informational"] is True

    sents = review(syn)
    assert trace_check(sents, build_index(syn)) == []
    md = render_markdown(syn, sents)
    html = render_html(syn, sents)
    assert "non-identifiable" in md.lower() or "indistinguishable" in md.lower()
    assert "theory/prod" in html

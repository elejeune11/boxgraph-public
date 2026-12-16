"""Composable cross-record model pipelines, port wiring, cycle detection, bounded fixed-point coupling, and provenance propagation (02-boxgraph.md, 04-synthesis.md)."""

import textwrap
from pathlib import Path

import yaml

from boxgraph.engine import Builder
from boxgraph.report import build_index, review, trace_check
from boxgraph.store import load_record
from boxgraph.synthesis import build_synthesis
from boxgraph.validate import validate


def _write_yaml(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True))


def _make_pipeline_corpus(root: Path) -> Path:
    """Create a generic three-record corpus: `up` (stage 1 in cm), `down` (stage 2 in m -> N), and `exp` (target measurements)."""
    # Record 1: upstream model (cm) with an added input + tuned input + a non-reproducing printed result
    up = root / "up"
    _write_yaml(up / "source.yaml", {
        "id": "up", "kind": "article", "title": "Upstream model",
        "authors": ["A. Up"], "year": 2020,
        "reader": {"kind": "human", "name": "test", "date": "2026-01-01"},
    })
    _write_yaml(up / "quantities.yaml", [
        {"id": "len_cm", "name": "length", "dimension": "[length]"},
        {"id": "gain", "name": "dimensionless gain", "dimension": "dimensionless"},
    ])
    _write_yaml(up / "data.yaml", [
        {"id": "x0", "quantity": "len_cm", "unit": "cm", "origin": "measured", "printed": "100",
         "citation": {"page": 1, "quote": "x0 = 100 cm"}},
        {"id": "g_tuned", "quantity": "gain", "unit": "1", "origin": "estimated", "printed": "2.0",
         "tuned_to": "y_printed", "citation": {"page": 1, "quote": "g = 2.0"}},
        {"id": "y_printed", "quantity": "len_cm", "unit": "cm", "origin": "predicted", "printed": "999",
         "citation": {"page": 2, "quote": "y = 999 cm"}},
    ])
    _write_yaml(up / "added.yaml", [
        {"id": "c_add", "quantity": "gain", "unit": "1", "printed": "1.0",
         "basis": "unstated factor", "alternatives": ["0.5", "2.0"]},
    ])
    _write_yaml(up / "models" / "stage1" / "model.yaml", {
        "id": "stage1", "name": "Upstream linear scaler",
        "stated": {"page": 1, "quote": "L = x * g * c"},
        "inputs": {
            "x": {"quantity": "len_cm", "unit": "cm"},
            "g": {"quantity": "gain", "unit": "1"},
            "c": {"quantity": "gain", "unit": "1"},
        },
        "outputs": {
            "L_out": {"quantity": "len_cm", "unit": "cm"},
        },
    })
    (up / "models" / "stage1" / "model.py").write_text(textwrap.dedent("""
        def run(inputs, settings):
            return {"L_out": inputs["x"] * inputs["g"] * inputs["c"]}
    """))
    _write_yaml(up / "runs.yaml", [
        {"id": "r_up", "model": "stage1", "inputs": {"x": "x0", "g": "g_tuned", "c": "c_add"},
         "outputs": {"L_out": "L_up_pred"}},
    ])
    _write_yaml(up / "comparisons.yaml", [
        {"id": "cmp_up", "purpose": "reproduction", "computed": "L_up_pred", "printed": "y_printed"},
    ])

    # Record 2: downstream model taking length in meters and stiffness in N/m -> force in N
    down = root / "down"
    _write_yaml(down / "source.yaml", {
        "id": "down", "kind": "article", "title": "Downstream mechanics model",
        "authors": ["B. Down"], "year": 2021,
        "reader": {"kind": "human", "name": "test", "date": "2026-01-01"},
    })
    _write_yaml(down / "quantities.yaml", [
        {"id": "dist", "name": "distance", "dimension": "[length]"},
        {"id": "stiff", "name": "stiffness", "dimension": "[force] / [length]"},
        {"id": "force", "name": "force", "dimension": "[force]"},
        {"id": "factor", "name": "factor", "dimension": "dimensionless"},
    ])
    _write_yaml(down / "data.yaml", [
        {"id": "k_spring", "quantity": "stiff", "unit": "N/m", "origin": "measured", "printed": "5.0",
         "citation": {"page": 1, "quote": "k = 5.0 N/m"}},
        {"id": "f_one", "quantity": "factor", "unit": "1", "origin": "reported", "printed": "1.0",
         "citation": {"page": 1, "quote": "f1 = 1.0"}},
        {"id": "f_two", "quantity": "factor", "unit": "1", "origin": "reported", "printed": "2.0",
         "citation": {"page": 1, "quote": "f2 = 2.0"}},
    ])
    _write_yaml(down / "models" / "stage2" / "model.yaml", {
        "id": "stage2", "name": "Downstream force law F = k * d",
        "stated": {"page": 1, "quote": "F = k * d"},
        "inputs": {
            "d": {"quantity": "dist", "unit": "m"},
            "k": {"quantity": "stiff", "unit": "N/m"},
        },
        "outputs": {
            "F_out": {"quantity": "force", "unit": "N"},
        },
    })
    (down / "models" / "stage2" / "model.py").write_text(textwrap.dedent("""
        def run(inputs, settings):
            return {"F_out": inputs["k"] * inputs["d"]}
    """))
    # Direct cross-record port wire (<record>/<run>.<port>) AND composable 2-record Pipeline
    _write_yaml(down / "pipelines.yaml", [
        {
            "id": "pipe_up_down",
            "name": "Two-stage cross-record pipeline",
            "inputs": {
                "gain_in": {"quantity": "factor", "unit": "1"},
            },
            "stages": [
                {
                    "id": "s1",
                    "model": "up/stage1",
                    "inputs": {"x": "up/x0", "g": "$gain_in", "c": "up/c_add"},
                },
                {
                    "id": "s2",
                    "model": "stage2",
                    "inputs": {"d": "s1.L_out", "k": "k_spring"},
                },
            ],
            "outputs": {"F_total": "s2.F_out"},
            "quantities": {"up/len_cm": "dist", "up/gain": "factor"},
            "basis": "wire stage1 cm output into stage2 m input with unit conversion",
        }
    ])
    _write_yaml(down / "validations.yaml", [
        {
            "id": "val_direct_wire",
            "model": "stage2",
            "inputs": {"d": "up/r_up.L_out", "k": "k_spring"},
            "output": "F_out",
            "against": "exp/F_obs",
            "quantities": {"up/len_cm": "dist", "exp/F_meas": "force"},
            "basis": "wire up/r_up.L_out (200 cm = 2 m) directly into stage2 -> 10 N",
        },
        {
            "id": "val_pipeline_scalar",
            "pipeline": "pipe_up_down",
            "inputs": {"gain_in": "f_two"},
            "output": "F_total",
            "against": "exp/F_obs",
            "quantities": {"exp/F_meas": "force"},
            "basis": "pipeline runs up/stage1 (200 cm) -> down/stage2 (2 m * 5 N/m = 10 N)",
        },
        {
            "id": "val_pipeline_contrast",
            "pipeline": "pipe_up_down",
            "baseline": {"gain_in": "f_one"},
            "perturbed": {"gain_in": "f_two"},
            "operator": "ratio",
            "output": "F_total",
            "against": "exp/F_ratio",
            "basis": "doubling upstream gain_in doubles downstream F_total",
        },
    ])

    # Record 3: experimental observations
    exp = root / "exp"
    _write_yaml(exp / "source.yaml", {
        "id": "exp", "kind": "article", "title": "Experimental force observations",
        "authors": ["C. Exp"], "year": 2022,
        "reader": {"kind": "human", "name": "test", "date": "2026-01-01"},
    })
    _write_yaml(exp / "quantities.yaml", [
        {"id": "F_meas", "name": "force", "dimension": "[force]"},
        {"id": "R", "name": "ratio", "dimension": "dimensionless"},
    ])
    _write_yaml(exp / "data.yaml", [
        {"id": "F_obs", "quantity": "F_meas", "unit": "N", "origin": "measured", "printed": "10.0 ± 0.5",
         "citation": {"page": 1, "quote": "F = 10.0 ± 0.5 N"}},
        {"id": "F_ratio", "quantity": "R", "unit": "1", "origin": "derived", "printed": "2.0 ± 0.1",
         "citation": {"page": 1, "quote": "ratio = 2.0 ± 0.1"}},
    ])
    return root


def test_cross_record_port_wiring_and_pipeline_unit_conversion(tmp_path):
    """Port wiring executes cross-record stages in topological order with automatic unit conversion and supports paired contrasts and Added.alternatives envelopes."""
    root = _make_pipeline_corpus(tmp_path / "r")
    rep = validate(load_record(root / "down"), run=False)
    assert rep.sound, rep.errors

    syn = build_synthesis(root, cache_dir=tmp_path / "c")
    by = {x["id"]: x for x in syn["validations"]}

    # Direct <record>/<run>.<port> wire: 200 cm -> 2.0 m * 5 N/m = 10 N
    dw = by["down/val_direct_wire"]
    assert dw["status"] == "checked" and dw["verdict"] == "reproduced"
    assert abs(dw["computed_value"] - 10.0) < 1e-9
    # Full provenance inheritance: upstream added, tuned, and implication graph
    assert "up/c_add" in dw["from_added"]
    assert "up/g_tuned" in dw["from_tuned"]
    assert dw["dof"]["n_added_inputs"] == 1
    assert dw["dof"]["n_fitted_or_tuned_inputs"] == 1
    assert "down/val_direct_wire" in syn["implications_of"]("up/c_add")
    assert "down/val_direct_wire" in syn["implications_of"]("up/r_up")

    # Multi-stage cross-record Pipeline: executes stage1 (cm) -> stage2 (m) and propagates up/c_add alternatives!
    ps = by["down/val_pipeline_scalar"]
    assert ps["status"] == "checked" and ps["verdict"] == "reproduced"
    assert abs(ps["computed_value"] - 10.0) < 1e-9
    assert ps["depends_on_added"] is True
    assert ps["envelope"] == [5.0, 20.0]  # c_add in {0.5, 1.0, 2.0} -> 5, 10, 20 N
    assert "up/c_add" in ps["from_added"]
    assert "down/val_pipeline_scalar" in syn["implications_of"]("up/c_add")

    # Pipeline paired contrast: perturbing upstream gain_in propagates through stage1 -> stage2
    pc = by["down/val_pipeline_contrast"]
    assert pc["status"] == "checked" and pc["verdict"] == "reproduced"
    assert abs(pc["computed_value"] - 2.0) < 1e-9

    # Upstream finding on up/c_add (depends_on_added_input) or up/y_printed propagates cleanly; review traces!
    assert trace_check(review(syn), build_index(syn)) == []


def test_unintended_pipeline_and_run_cycles_are_rejected_without_crashing(tmp_path):
    """An unintended cycle in pipeline stages or runs is a validation error and becomes an unchecked status or build problem without crashing."""
    root = tmp_path / "r"
    rec = root / "cyc"
    _write_yaml(rec / "source.yaml", {
        "id": "cyc", "kind": "article", "title": "Cyclic pipeline test",
        "authors": ["D. Loop"], "year": 2023,
        "reader": {"kind": "human", "name": "test", "date": "2026-01-01"},
    })
    _write_yaml(rec / "quantities.yaml", [{"id": "q", "name": "scalar", "dimension": "dimensionless"}])
    _write_yaml(rec / "data.yaml", [
        {"id": "init", "quantity": "q", "unit": "1", "origin": "reported", "printed": "1.0",
         "citation": {"page": 1, "quote": "init = 1.0"}},
    ])
    for mid, expr in (("m1", "0.5 * inputs['u'] + 1.0"), ("m2", "0.5 * inputs['u'] + 1.0")):
        _write_yaml(rec / "models" / mid / "model.yaml", {
            "id": mid, "name": mid, "stated": {"page": 1, "quote": expr},
            "inputs": {"u": {"quantity": "q", "unit": "1"}},
            "outputs": {"v": {"quantity": "q", "unit": "1"}},
        })
        (rec / "models" / mid / "model.py").write_text(f"def run(inputs, settings):\n    return {{'v': {expr}}}\n")
    _write_yaml(rec / "pipelines.yaml", [{
        "id": "p_cycle",
        "name": "Unintended cycle",
        "stages": [
            {"id": "a", "model": "m1", "inputs": {"u": "b.v"}},
            {"id": "b", "model": "m2", "inputs": {"u": "a.v"}},
        ],
        "outputs": {"out": "b.v"},
    }])
    _write_yaml(rec / "runs.yaml", [
        {"id": "r1", "model": "m1", "inputs": {"u": "r2.v"}, "outputs": {"v": "r1.v"}},
        {"id": "r2", "model": "m2", "inputs": {"u": "r1.v"}, "outputs": {"v": "r2.v"}},
    ])
    rep = validate(load_record(rec), run=False)
    assert not rep.sound
    assert any("cycle" in e and "p_cycle" in e for e in rep.errors), rep.errors
    assert any("cycle" in e for e in rep.errors), rep.errors
    # Robustness: Builder.build() and build_synthesis() record problems instead of raising
    b = Builder(load_record(rec), cache_dir=tmp_path / "c").build()
    assert any("cycle" in p for p in b.problems)
    syn = build_synthesis(root, cache_dir=tmp_path / "c")
    assert syn["papers"]["cyc"]["sound"] is False


def test_explicit_bounded_fixed_point_converges_and_nonconvergence_is_unchecked(tmp_path):
    """A coupled cyclic pipeline with an explicit fixed_point block solves to tol when convergent, and records unchecked without crashing when non-convergent."""
    root = tmp_path / "r"
    exp = root / "exp"
    _write_yaml(exp / "source.yaml", {
        "id": "exp", "kind": "article", "title": "Fixed point target",
        "authors": ["E. Target"], "year": 2023,
        "reader": {"kind": "human", "name": "test", "date": "2026-01-01"},
    })
    _write_yaml(exp / "quantities.yaml", [{"id": "q", "name": "scalar", "dimension": "dimensionless"}])
    _write_yaml(exp / "data.yaml", [
        {"id": "y_star", "quantity": "q", "unit": "1", "origin": "measured", "printed": "2.00 ± 0.01",
         "citation": {"page": 1, "quote": "y* = 2.00 ± 0.01"}},
    ])

    rec = root / "fp"
    _write_yaml(rec / "source.yaml", {
        "id": "fp", "kind": "article", "title": "Coupled feedback model",
        "authors": ["F. Loop"], "year": 2024,
        "reader": {"kind": "human", "name": "test", "date": "2026-01-01"},
    })
    _write_yaml(rec / "quantities.yaml", [{"id": "q", "name": "scalar", "dimension": "dimensionless"}])
    _write_yaml(rec / "data.yaml", [
        {"id": "x_init", "quantity": "q", "unit": "1", "origin": "assumed", "printed": "0.5",
         "citation": {"page": 1, "quote": "init = 0.5"}},
    ])
    for mid, expr in (("contractive", "0.5 * inputs['u'] + 1.0"), ("divergent", "2.0 * inputs['u'] + 1.0")):
        _write_yaml(rec / "models" / mid / "model.yaml", {
            "id": mid, "name": mid, "stated": {"page": 1, "quote": expr},
            "inputs": {"u": {"quantity": "q", "unit": "1"}},
            "outputs": {"v": {"quantity": "q", "unit": "1"}},
        })
        (rec / "models" / mid / "model.py").write_text(f"def run(inputs, settings):\n    return {{'v': {expr}}}\n")
    _write_yaml(rec / "pipelines.yaml", [
        {
            "id": "p_conv",
            "name": "Converging fixed point",
            "stages": [
                {"id": "a", "model": "contractive", "inputs": {"u": "b.v"}},
                {"id": "b", "model": "contractive", "inputs": {"u": "a.v"}},
            ],
            "outputs": {"out": "b.v"},
            "fixed_point": {"stages": ["a", "b"], "variables": {"b.v": "x_init"}, "max_iter": 50, "tol": "1e-6"},
        },
        {
            "id": "p_div",
            "name": "Diverging fixed point",
            "stages": [
                {"id": "a", "model": "divergent", "inputs": {"u": "b.v"}},
                {"id": "b", "model": "divergent", "inputs": {"u": "a.v"}},
            ],
            "outputs": {"out": "b.v"},
            "fixed_point": {"stages": ["a", "b"], "variables": {"b.v": "x_init"}, "max_iter": 5, "tol": "1e-6"},
        },
    ])
    _write_yaml(rec / "validations.yaml", [
        {
            "id": "v_conv", "pipeline": "p_conv", "output": "out", "against": "exp/y_star",
            "quantities": {"exp/q": "q"}, "basis": "fixed point of 0.5*x + 1 is 2.0",
        },
        {
            "id": "v_div", "pipeline": "p_div", "output": "out", "against": "exp/y_star",
            "quantities": {"exp/q": "q"}, "basis": "diverging loop must become unchecked, not crash",
        },
    ])
    rep = validate(load_record(rec), run=False)
    assert rep.sound, rep.errors

    syn = build_synthesis(root, cache_dir=tmp_path / "c")
    by = {x["id"]: x for x in syn["validations"]}
    assert by["fp/v_conv"]["status"] == "checked" and by["fp/v_conv"]["verdict"] == "reproduced"
    assert abs(by["fp/v_conv"]["computed_value"] - 2.0) < 1e-5
    assert by["fp/v_conv"]["fixed_point"]["converged"] is True
    assert by["fp/v_div"]["status"].startswith("cannot be checked") and "converge" in by["fp/v_div"]["status"].lower()

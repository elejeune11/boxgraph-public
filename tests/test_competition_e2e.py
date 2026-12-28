"""End-to-end multi-record adjudication combining Milestones 1–5: paired contrasts, parameter envelopes & DOF, cross-record pipelines, alignment-aware & spread curves, and competition matrices (02-boxgraph.md, 04-synthesis.md)."""

import json
import re
import textwrap
from pathlib import Path

import yaml

from boxgraph.overview import build_matrices, render_overview
from boxgraph.report import build_index, render_html, render_markdown, review, trace_check
from boxgraph.store import load_record
from boxgraph.synthesis import build_synthesis, to_json
from boxgraph.validate import validate


def _write_yaml(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True))


def _build_integrated_corpus(root: Path) -> tuple[Path, dict]:
    """Create a generic 4-record corpus exercising all five framework extensions together."""
    records = root / "records"

    # 1. Empirical measurements record
    exp = records / "bench_exp"
    _write_yaml(exp / "source.yaml", {
        "id": "bench_exp", "kind": "article", "title": "Benchmark empirical suite",
        "authors": ["A. Bench"], "year": 2022,
        "reader": {"kind": "human", "name": "test", "date": "2026-01-01"},
    })
    _write_yaml(exp / "quantities.yaml", [
        {"id": "F", "name": "response", "dimension": "[force]"},
        {"id": "t", "name": "time", "dimension": "[time]"},
        {"id": "S", "name": "signal", "dimension": "dimensionless"},
    ])
    _write_yaml(exp / "data.yaml", [
        {"id": "F_ctrl", "quantity": "F", "unit": "N", "origin": "measured", "printed": "10.0 ± 0.5",
         "citation": {"page": 1, "quote": "F_ctrl = 10.0 ± 0.5 N"}},
        {"id": "F_pert", "quantity": "F", "unit": "N", "origin": "measured", "printed": "20.0 ± 1.0",
         "citation": {"page": 1, "quote": "F_pert = 20.0 ± 1.0 N"}},
        {"id": "F_null", "quantity": "F", "unit": "N", "origin": "measured", "printed": "10.1 ± 0.5",
         "citation": {"page": 1, "quote": "F_null = 10.1 ± 0.5 N"}},
        {
            "id": "trace_shifted", "quantity": "S", "unit": "1", "origin": "measured",
            "citation": {"page": 2, "quote": "Table 1"},
            "table": {
                "index_quantity": "t", "index_unit": "s",
                "index": ["1.0", "2.0", "3.0"],
                "values": ["1.0 ± 0.1", "3.0 ± 0.1", "5.0 ± 0.1"],
                "spread": ["0.10 ± 0.03", "0.30 ± 0.03", "0.50 ± 0.03"],
                "spread_kind": "sd",
            },
        },
    ])

    # 2. Upstream model record (in cm, carries an Added input with alternatives and a non-reproduced self-check)
    up = records / "upstream_a"
    _write_yaml(up / "source.yaml", {
        "id": "upstream_a", "kind": "article", "title": "Upstream stage model",
        "authors": ["B. Up"], "year": 2021,
        "reader": {"kind": "human", "name": "test", "date": "2026-01-01"},
    })
    _write_yaml(up / "quantities.yaml", [
        {"id": "L_cm", "name": "length", "dimension": "[length]"},
        {"id": "G", "name": "gain", "dimension": "dimensionless"},
    ])
    _write_yaml(up / "data.yaml", [
        {"id": "x0", "quantity": "L_cm", "unit": "cm", "origin": "measured", "printed": "100",
         "citation": {"page": 1, "quote": "x0 = 100 cm"}},
        {"id": "g0", "quantity": "G", "unit": "1", "origin": "reported", "printed": "2.0",
         "citation": {"page": 1, "quote": "g0 = 2.0"}},
        {"id": "L_wrong", "quantity": "L_cm", "unit": "cm", "origin": "predicted", "printed": "500",
         "citation": {"page": 2, "quote": "L = 500 cm"}},
    ])
    _write_yaml(up / "added.yaml", [
        {"id": "c_up", "quantity": "G", "unit": "1", "printed": "1.0",
         "basis": "unstated upstream prefactor", "alternatives": ["0.5", "2.0"]},
    ])
    _write_yaml(up / "models" / "stage1" / "model.yaml", {
        "id": "stage1", "name": "Upstream length generator",
        "stated": {"page": 1, "quote": "L = x * g * c"},
        "inputs": {
            "x": {"quantity": "L_cm", "unit": "cm"},
            "g": {"quantity": "G", "unit": "1"},
            "c": {"quantity": "G", "unit": "1"},
        },
        "outputs": {"L": {"quantity": "L_cm", "unit": "cm"}},
    })
    (up / "models" / "stage1" / "model.py").write_text("def run(i, s):\n    return {'L': i['x'] * i['g'] * i['c']}\n")
    _write_yaml(up / "runs.yaml", [
        {"id": "r1", "model": "stage1", "inputs": {"x": "x0", "g": "g0", "c": "c_up"}, "outputs": {"L": "L_pred"}},
    ])
    _write_yaml(up / "comparisons.yaml", [
        {"id": "cmp_up", "purpose": "reproduction", "computed": "L_pred", "printed": "L_wrong"},
    ])

    # 3. Candidate 1: 2-stage cross-record Pipeline (survives all measured tests, predicts '+' on future test)
    c1 = records / "cand_pipe"
    _write_yaml(c1 / "source.yaml", {
        "id": "cand_pipe", "kind": "article", "title": "Coupled two-stage candidate",
        "authors": ["C. Pipe"], "year": 2023,
        "reader": {"kind": "human", "name": "test", "date": "2026-01-01"},
    })
    _write_yaml(c1 / "quantities.yaml", [
        {"id": "d", "name": "length", "dimension": "[length]"},
        {"id": "k", "name": "stiffness", "dimension": "[force] / [length]"},
        {"id": "F", "name": "force", "dimension": "[force]"},
        {"id": "u", "name": "factor", "dimension": "dimensionless"},
        {"id": "t", "name": "time", "dimension": "[time]"},
        {"id": "S", "name": "signal", "dimension": "dimensionless"},
    ])
    _write_yaml(c1 / "data.yaml", [
        {"id": "k1", "quantity": "k", "unit": "N/m", "origin": "measured", "printed": "5.0",
         "citation": {"page": 1, "quote": "k1 = 5.0 N/m"}},
        {"id": "k2", "quantity": "k", "unit": "N/m", "origin": "measured", "printed": "10.0",
         "citation": {"page": 1, "quote": "k2 = 10.0 N/m"}},
        {"id": "u1", "quantity": "u", "unit": "1", "origin": "reported", "printed": "2.0",
         "citation": {"page": 1, "quote": "u1 = 2.0"}},
        {"id": "u2", "quantity": "u", "unit": "1", "origin": "reported", "printed": "4.0",
         "citation": {"page": 1, "quote": "u2 = 4.0"}},
        {"id": "z1", "quantity": "u", "unit": "1", "origin": "reported", "printed": "1.0",
         "citation": {"page": 1, "quote": "z1 = 1.0"}},
        {"id": "z2", "quantity": "u", "unit": "1", "origin": "reported", "printed": "2.0",
         "citation": {"page": 1, "quote": "z2 = 2.0"}},
    ])
    _write_yaml(c1 / "models" / "stage2" / "model.yaml", {
        "id": "stage2", "name": "Downstream force and trace model",
        "stated": {"page": 1, "quote": "F = k * d * z"},
        "inputs": {
            "d": {"quantity": "d", "unit": "m"},
            "k": {"quantity": "k", "unit": "N/m"},
            "z": {"quantity": "u", "unit": "1"},
        },
        "outputs": {
            "F": {"quantity": "F", "unit": "N"},
            "trace": {"quantity": "S", "unit": "1", "curve": {"quantity": "t", "unit": "s"}},
        },
    })
    (c1 / "models" / "stage2" / "model.py").write_text(textwrap.dedent("""
        def run(i, s):
            xs = [0.0 + 0.5 * n for n in range(11)]
            ys = [2.0 * x for x in xs]
            sp = [0.1 * y for y in ys]
            return {"F": i["k"] * i["d"] * i["z"], "trace": {"x": xs, "y": ys, "spread": sp}}
    """))
    _write_yaml(c1 / "pipelines.yaml", [{
        "id": "coupled_ab",
        "name": "Upstream-Downstream coupled pipeline",
        "inputs": {
            "g_in": {"quantity": "u", "unit": "1"},
            "k_in": {"quantity": "k", "unit": "N/m"},
            "z_in": {"quantity": "u", "unit": "1"},
        },
        "stages": [
            {"id": "s1", "model": "upstream_a/stage1", "inputs": {"x": "upstream_a/x0", "g": "$g_in", "c": "upstream_a/c_up"}},
            {"id": "s2", "model": "stage2", "inputs": {"d": "s1.L", "k": "$k_in", "z": "$z_in"}},
        ],
        "outputs": {"F": "s2.F", "trace": "s2.trace"},
        "quantities": {"upstream_a/L_cm": "d", "upstream_a/G": "u"},
    }])
    _write_yaml(c1 / "validations.yaml", [
        {
            "id": "v_ctrl", "pipeline": "coupled_ab",
            "inputs": {"g_in": "u1", "k_in": "k1", "z_in": "z1"},
            "output": "F", "against": "bench_exp/F_ctrl",
            "quantities": {"bench_exp/F": "F"}, "basis": "baseline coupled prediction",
        },
        {
            "id": "v_pert_g", "pipeline": "coupled_ab",
            "baseline": {"g_in": "u1", "k_in": "k1", "z_in": "z1"},
            "perturbed": {"g_in": "u2"},
            "operator": "ratio", "output": "F",
            "baseline_against": "bench_exp/F_ctrl", "perturbed_against": "bench_exp/F_pert",
            "quantities": {"bench_exp/F": "F"}, "basis": "doubling upstream gain reproduces 2x force contrast",
        },
        {
            "id": "v_pert_k", "pipeline": "coupled_ab",
            "baseline": {"g_in": "u1", "k_in": "k1", "z_in": "z1"},
            "perturbed": {"k_in": "k2"},
            "operator": "ratio", "output": "F",
            "baseline_against": "bench_exp/F_ctrl", "perturbed_against": "bench_exp/F_pert",
            "quantities": {"bench_exp/F": "F"}, "basis": "doubling downstream stiffness equally reproduces 2x force contrast",
        },
        {
            "id": "v_trace_aligned", "pipeline": "coupled_ab",
            "inputs": {"g_in": "u1", "k_in": "k1", "z_in": "z1"},
            "output": "trace", "against": "bench_exp/trace_shifted",
            "align_x": {"max_shift": "1.0 s", "basis": "bounded origin offset <= 1.0 s"},
            "quantities": {"bench_exp/t": "t", "bench_exp/S": "S"},
            "basis": "paired mean+spread curve reproduces only after +0.5 s alignment",
        },
        {
            "id": "pred_z", "pipeline": "coupled_ab",
            "baseline": {"g_in": "u1", "k_in": "k1", "z_in": "z1"},
            "perturbed": {"z_in": "z2"},
            "operator": "relative_change", "output": "F", "purpose": "prediction",
            "basis": "predicts +100% increase when z doubles",
        },
    ])

    # 4. Candidate 2: Alternative single-stage model (survives measured tests, predicts '-' on z)
    c2 = records / "cand_alt"
    _write_yaml(c2 / "source.yaml", {
        "id": "cand_alt", "kind": "article", "title": "Alternative inverse-z candidate",
        "authors": ["D. Alt"], "year": 2024,
        "reader": {"kind": "human", "name": "test", "date": "2026-01-01"},
    })
    _write_yaml(c2 / "quantities.yaml", [
        {"id": "F", "name": "force", "dimension": "[force]"},
        {"id": "u", "name": "factor", "dimension": "dimensionless"},
    ])
    _write_yaml(c2 / "data.yaml", [
        {"id": "F0", "quantity": "F", "unit": "N", "origin": "measured", "printed": "10.0",
         "citation": {"page": 1, "quote": "F0 = 10.0 N"}},
        {"id": "u1", "quantity": "u", "unit": "1", "origin": "reported", "printed": "1.0",
         "citation": {"page": 1, "quote": "u1 = 1.0"}},
        {"id": "u2", "quantity": "u", "unit": "1", "origin": "reported", "printed": "2.0",
         "citation": {"page": 1, "quote": "u2 = 2.0"}},
    ])
    _write_yaml(c2 / "models" / "alt_law" / "model.yaml", {
        "id": "alt_law", "name": "Alternative law F = F0 * g / z",
        "stated": {"page": 1, "quote": "F = F0 * g / z"},
        "inputs": {"F0": {"quantity": "F", "unit": "N"}, "g": {"quantity": "u", "unit": "1"}, "z": {"quantity": "u", "unit": "1"}},
        "outputs": {"F": {"quantity": "F", "unit": "N"}},
    })
    (c2 / "models" / "alt_law" / "model.py").write_text("def run(i, s):\n    return {'F': i['F0'] * i['g'] / i['z']}\n")
    _write_yaml(c2 / "validations.yaml", [
        {
            "id": "v_ctrl", "model": "alt_law",
            "inputs": {"F0": "F0", "g": "u1", "z": "u1"}, "output": "F", "against": "bench_exp/F_ctrl",
            "quantities": {"bench_exp/F": "F"}, "basis": "matches baseline with 0 added inputs",
        },
        {
            "id": "v_pert", "model": "alt_law",
            "baseline": {"F0": "F0", "g": "u1", "z": "u1"}, "perturbed": {"g": "u2"},
            "operator": "ratio", "output": "F",
            "baseline_against": "bench_exp/F_ctrl", "perturbed_against": "bench_exp/F_pert",
            "quantities": {"bench_exp/F": "F"}, "basis": "matches 2x contrast",
        },
        {
            "id": "pred_z", "model": "alt_law",
            "baseline": {"F0": "F0", "g": "u1", "z": "u1"}, "perturbed": {"z": "u2"},
            "operator": "relative_change", "output": "F", "purpose": "prediction",
            "basis": "predicts -50% decrease when z doubles",
        },
    ])

    overview_content = {
        "title": "Integrated 5-milestone adjudication benchmark",
        "matrices": [{
            "id": "adjudication",
            "title": "Competing candidates across contrasts, curves, and future perturbations",
            "models": [
                {"id": "pipe", "label": "Coupled Pipeline", "source": "cand_pipe", "pipeline": "coupled_ab"},
                {"id": "alt", "label": "Alternative Law", "source": "cand_alt", "model": "alt_law"},
            ],
            "tests": [
                {"id": "t_ctrl", "label": "Baseline force", "target": "bench_exp/F_ctrl", "kind": "measured"},
                {"id": "t_pert", "label": "2x perturbation contrast", "target": "bench_exp/F_ctrl -> bench_exp/F_pert", "kind": "measured"},
                {"id": "t_trace", "label": "Shifted mean+spread trace", "target": "bench_exp/trace_shifted", "kind": "measured"},
                {"id": "t_pred_z", "label": "Future z perturbation", "target": "pred_z", "kind": "prediction"},
            ],
            "cells": {
                "t_pert": {"pipe": "cand_pipe/v_pert_g", "alt": "cand_alt/v_pert"},
            },
        }],
    }
    return records, overview_content


def test_all_five_milestones_end_to_end_and_order_independent(tmp_path):
    """A synthetic multi-record benchmark exercises M1–M5 together with full provenance, zero tracer errors, and deterministic order-independent rebuilds."""
    records, ov_content = _build_integrated_corpus(tmp_path / "run_a")
    for name in ("bench_exp", "upstream_a", "cand_pipe", "cand_alt"):
        rep = validate(load_record(records / name), run=False)
        assert rep.sound, (name, rep.errors)

    syn = build_synthesis(records, cache_dir=tmp_path / "cache")
    by_v = {x["id"]: x for x in syn["validations"]}

    # M1 + M2 + M3: pipeline baseline inherits upstream added input, alternatives envelope, and implication links
    vc = by_v["cand_pipe/v_ctrl"]
    assert vc["verdict"] == "reproduced" and vc["depends_on_added"] is True
    assert vc["envelope"] == [5.0, 20.0] and vc["dof"]["n_added_inputs"] == 1
    assert "cand_pipe/v_ctrl" in syn["implications_of"]("upstream_a/c_up")

    # M2 degeneracy: v_pert_g and v_pert_k both reproduce bench_exp/F_ctrl -> bench_exp/F_pert on coupled_ab
    assert len(syn["degeneracies"]) == 1
    assert syn["degeneracies"][0]["perturbed_inputs"] == ["g_in", "k_in"]

    # M4: aligned_only paired mean+spread curve (2 independent target series!)
    vt = by_v["cand_pipe/v_trace_aligned"]
    assert vt["verdict"] == "reproduced"
    assert vt["alignment"]["aligned_only"] is True
    assert vt["alignment"]["unaligned"]["verdict"] == "not reproduced"
    assert vt["spread_per_value"] == ["reproduced", "reproduced", "reproduced"]
    assert vt["dof"]["n_independent_targets"] == 2

    # M5: competition matrix highlights pred_z as discriminator (+ vs -)
    mats = build_matrices(to_json(syn), ov_content)
    assert mats[0]["surviving_models"] == ["pipe"] and mats[0]["untested_models"] == ["alt"]  # alt has an unchecked measured row
    assert [d["test_id"] for d in mats[0]["discriminators"]] == ["t_pred_z"]

    # Review tracer + Markdown/HTML/Overview outputs
    sents = review(syn)
    assert trace_check(sents, build_index(syn)) == []
    md = render_markdown(syn, sents, matrices=mats)
    html = render_html(syn, sents, matrices=mats)
    ov_html = render_overview(to_json(syn), tmp_path / "ov", content=ov_content).read_text()
    assert "aligned only" in md.lower() and "Discriminator" in html
    m = re.search(r'<script type="application/json" id="ov-data">(.*?)</script>', ov_html, re.S)
    assert m and json.loads(m.group(1))["matrices"][0]["discriminators"][0]["test_id"] == "t_pred_z"

    # Principle 11: reversing every YAML list produces identical Synthesis outputs
    records_b, _ = _build_integrated_corpus(tmp_path / "run_b")
    for rec_dir in records_b.iterdir():
        for f in rec_dir.glob("*.yaml"):
            data = yaml.safe_load(f.read_text())
            if isinstance(data, list):
                f.write_text(yaml.safe_dump(list(reversed(data)), sort_keys=False, allow_unicode=True))
    syn_b = build_synthesis(records_b, cache_dir=tmp_path / "cache")
    for k in ("validations", "degeneracies", "findings"):
        assert syn[k] == syn_b[k], k

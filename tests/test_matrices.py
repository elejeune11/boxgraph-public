"""Declarative model-competition matrices, DOF badges, and automatic discriminator summaries (04-synthesis.md)."""

import json
import re
import subprocess
import sys
import textwrap
from pathlib import Path

import yaml

from boxgraph.overview import build_matrices, render_overview
from boxgraph.report import build_index, render_html, render_markdown, review, trace_check
from boxgraph.synthesis import build_synthesis, to_json


def _write_yaml(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True))


def _embedded(page: str) -> dict:
    m = re.search(r'<script type="application/json" id="ov-data">(.*?)</script>', page, re.S)
    assert m, "no embedded data"
    return json.loads(m.group(1))


def _make_competition_corpus(root: Path) -> Path:
    """Create a generic 4-record competition corpus: `exp` data + three competing models (`m_pos`, `m_neg`, `m_fail`)."""
    # Experimental data
    exp = root / "exp"
    _write_yaml(exp / "source.yaml", {
        "id": "exp", "kind": "article", "title": "Benchmark measurements",
        "authors": ["A. Data"], "year": 2021,
        "reader": {"kind": "human", "name": "test", "date": "2026-01-01"},
    })
    _write_yaml(exp / "quantities.yaml", [
        {"id": "Y", "name": "observable", "dimension": "[length]"},
        {"id": "X", "name": "control", "dimension": "dimensionless"},
    ])
    _write_yaml(exp / "data.yaml", [
        {"id": "y_base", "quantity": "Y", "unit": "m", "origin": "measured", "printed": "2.0 ± 0.1",
         "citation": {"page": 1, "quote": "y_base = 2.0 ± 0.1 m"}},
        {"id": "y_high", "quantity": "Y", "unit": "m", "origin": "measured", "printed": "4.0 ± 0.2",
         "citation": {"page": 1, "quote": "y_high = 4.0 ± 0.2 m"}},
    ])

    # Competing Model A (survives measured tests, 0 added, predicts '+' on future perturbation)
    ma = root / "mod_a"
    _write_yaml(ma / "source.yaml", {
        "id": "mod_a", "kind": "article", "title": "Model A: linear positive",
        "authors": ["B. Alpha"], "year": 2022,
        "reader": {"kind": "human", "name": "test", "date": "2026-01-01"},
    })
    _write_yaml(ma / "quantities.yaml", [
        {"id": "L", "name": "length", "dimension": "[length]"},
        {"id": "X", "name": "control", "dimension": "dimensionless"},
    ])
    _write_yaml(ma / "data.yaml", [
        {"id": "a0", "quantity": "L", "unit": "m", "origin": "measured", "printed": "2.0",
         "citation": {"page": 1, "quote": "a0 = 2.0 m"}},
        {"id": "x1", "quantity": "X", "unit": "1", "origin": "reported", "printed": "1.0",
         "citation": {"page": 1, "quote": "x1 = 1.0"}},
        {"id": "x2", "quantity": "X", "unit": "1", "origin": "reported", "printed": "2.0",
         "citation": {"page": 1, "quote": "x2 = 2.0"}},
        {"id": "z1", "quantity": "X", "unit": "1", "origin": "reported", "printed": "1.0",
         "citation": {"page": 1, "quote": "z1 = 1.0"}},
        {"id": "z2", "quantity": "X", "unit": "1", "origin": "reported", "printed": "2.0",
         "citation": {"page": 1, "quote": "z2 = 2.0"}},
    ])
    _write_yaml(ma / "models" / "law_a" / "model.yaml", {
        "id": "law_a", "name": "Law A (y = a * x * z)",
        "stated": {"page": 1, "quote": "y = a * x * z"},
        "inputs": {"a": {"quantity": "L", "unit": "m"}, "x": {"quantity": "X", "unit": "1"}, "z": {"quantity": "X", "unit": "1"}},
        "outputs": {"y": {"quantity": "L", "unit": "m"}},
    })
    (ma / "models" / "law_a" / "model.py").write_text("def run(i, s):\n    return {'y': i['a'] * i['x'] * i['z']}\n")
    _write_yaml(ma / "validations.yaml", [
        {
            "id": "val_base", "model": "law_a",
            "inputs": {"a": "a0", "x": "x1", "z": "z1"}, "output": "y", "against": "exp/y_base",
            "quantities": {"exp/Y": "L"}, "basis": "baseline prediction with 0 added inputs",
        },
        {
            "id": "val_contrast", "model": "law_a",
            "baseline": {"a": "a0", "x": "x1", "z": "z1"}, "perturbed": {"x": "x2"},
            "operator": "ratio", "output": "y", "baseline_against": "exp/y_base", "perturbed_against": "exp/y_high",
            "quantities": {"exp/Y": "L"}, "basis": "doubling x doubles y",
        },
        {
            "id": "pred_z_pert", "model": "law_a",
            "baseline": {"a": "a0", "x": "x1", "z": "z1"}, "perturbed": {"z": "z2"},
            "operator": "relative_change", "output": "y", "purpose": "prediction",
            "basis": "predicts +100% increase when z doubles",
        },
    ])

    # Competing Model B (survives measured tests, 1 added + 1 tuned, predicts '-' on future perturbation z)
    mb = root / "mod_b"
    _write_yaml(mb / "source.yaml", {
        "id": "mod_b", "kind": "article", "title": "Model B: inverse z dependence",
        "authors": ["C. Beta"], "year": 2023,
        "reader": {"kind": "human", "name": "test", "date": "2026-01-01"},
    })
    _write_yaml(mb / "quantities.yaml", [
        {"id": "L", "name": "length", "dimension": "[length]"},
        {"id": "X", "name": "control", "dimension": "dimensionless"},
    ])
    _write_yaml(mb / "data.yaml", [
        {"id": "a_fit", "quantity": "L", "unit": "m", "origin": "fitted", "printed": "2.0",
         "citation": {"page": 1, "quote": "a_fit = 2.0 m"}},
        {"id": "x1", "quantity": "X", "unit": "1", "origin": "reported", "printed": "1.0",
         "citation": {"page": 1, "quote": "x1 = 1.0"}},
        {"id": "x2", "quantity": "X", "unit": "1", "origin": "reported", "printed": "2.0",
         "citation": {"page": 1, "quote": "x2 = 2.0"}},
        {"id": "z1", "quantity": "X", "unit": "1", "origin": "reported", "printed": "1.0",
         "citation": {"page": 1, "quote": "z1 = 1.0"}},
        {"id": "z2", "quantity": "X", "unit": "1", "origin": "reported", "printed": "2.0",
         "citation": {"page": 1, "quote": "z2 = 2.0"}},
    ])
    _write_yaml(mb / "added.yaml", [
        {"id": "c_add", "quantity": "X", "unit": "1", "printed": "1.0",
         "basis": "unstated factor", "alternatives": ["0.95", "1.05"]},
    ])
    _write_yaml(mb / "models" / "law_b" / "model.yaml", {
        "id": "law_b", "name": "Law B (y = a * c * x / z)",
        "stated": {"page": 1, "quote": "y = a * c * x / z"},
        "inputs": {
            "a": {"quantity": "L", "unit": "m"}, "c": {"quantity": "X", "unit": "1"},
            "x": {"quantity": "X", "unit": "1"}, "z": {"quantity": "X", "unit": "1"},
        },
        "outputs": {"y": {"quantity": "L", "unit": "m"}},
    })
    (mb / "models" / "law_b" / "model.py").write_text("def run(i, s):\n    return {'y': i['a'] * i['c'] * i['x'] / i['z']}\n")
    _write_yaml(mb / "validations.yaml", [
        {
            "id": "val_base", "model": "law_b",
            "inputs": {"a": "a_fit", "c": "c_add", "x": "x1", "z": "z1"}, "output": "y", "against": "exp/y_base",
            "quantities": {"exp/Y": "L"}, "basis": "baseline prediction with 1 added and 1 fitted input",
        },
        {
            "id": "val_contrast", "model": "law_b",
            "baseline": {"a": "a_fit", "c": "c_add", "x": "x1", "z": "z1"}, "perturbed": {"x": "x2"},
            "operator": "ratio", "output": "y", "baseline_against": "exp/y_base", "perturbed_against": "exp/y_high",
            "quantities": {"exp/Y": "L"}, "basis": "doubling x doubles y",
        },
        {
            "id": "pred_z_pert", "model": "law_b",
            "baseline": {"a": "a_fit", "c": "c_add", "x": "x1", "z": "z1"}, "perturbed": {"z": "z2"},
            "operator": "relative_change", "output": "y", "purpose": "prediction",
            "basis": "predicts -50% decrease when z doubles",
        },
    ])

    # Eliminated Model C (fails measured contrast, predicts '+' on z)
    mc = root / "mod_c"
    _write_yaml(mc / "source.yaml", {
        "id": "mod_c", "kind": "article", "title": "Model C: constant",
        "authors": ["D. Gamma"], "year": 2024,
        "reader": {"kind": "human", "name": "test", "date": "2026-01-01"},
    })
    _write_yaml(mc / "quantities.yaml", [
        {"id": "L", "name": "length", "dimension": "[length]"},
        {"id": "X", "name": "control", "dimension": "dimensionless"},
    ])
    _write_yaml(mc / "data.yaml", [
        {"id": "a0", "quantity": "L", "unit": "m", "origin": "measured", "printed": "2.0",
         "citation": {"page": 1, "quote": "a0 = 2.0 m"}},
        {"id": "x1", "quantity": "X", "unit": "1", "origin": "reported", "printed": "1.0",
         "citation": {"page": 1, "quote": "x1 = 1.0"}},
        {"id": "x2", "quantity": "X", "unit": "1", "origin": "reported", "printed": "2.0",
         "citation": {"page": 1, "quote": "x2 = 2.0"}},
    ])
    _write_yaml(mc / "models" / "law_c" / "model.yaml", {
        "id": "law_c", "name": "Law C (constant y = a)",
        "stated": {"page": 1, "quote": "y = a"},
        "inputs": {"a": {"quantity": "L", "unit": "m"}, "x": {"quantity": "X", "unit": "1"}},
        "outputs": {"y": {"quantity": "L", "unit": "m"}},
    })
    (mc / "models" / "law_c" / "model.py").write_text(textwrap.dedent("""
        def run(i, s):
            return {"y": i["a"]}
    """))
    _write_yaml(mc / "validations.yaml", [
        {
            "id": "val_base", "model": "law_c",
            "inputs": {"a": "a0", "x": "x1"}, "output": "y", "against": "exp/y_base",
            "quantities": {"exp/Y": "L"}, "basis": "matches baseline",
        },
        {
            "id": "val_contrast", "model": "law_c",
            "baseline": {"a": "a0", "x": "x1"}, "perturbed": {"x": "x2"},
            "operator": "ratio", "output": "y", "baseline_against": "exp/y_base", "perturbed_against": "exp/y_high",
            "quantities": {"exp/Y": "L"}, "basis": "fails 2x contrast",
        },
    ])
    return root


def test_competition_matrix_auto_resolves_cells_renders_dof_badges_and_discriminators(tmp_path):
    """A declared competition matrix auto-resolves validations, attaches live verdict and DOF badges, and highlights discriminator rows where surviving models disagree."""
    root = _make_competition_corpus(tmp_path / "records")
    syn = to_json(build_synthesis(root, cache_dir=tmp_path / "c"))

    content = {
        "title": "Model competition test",
        "matrices": [{
            "id": "comp_main",
            "title": "Competing scaling laws",
            "summary": "Three candidate laws across two measured tests and one discriminating future perturbation.",
            "models": [
                {"id": "A", "label": "Law A", "source": "mod_a", "model": "law_a"},
                {"id": "B", "label": "Law B", "source": "mod_b", "model": "law_b"},
                {"id": "C", "label": "Law C", "source": "mod_c", "model": "law_c"},
            ],
            "tests": [
                {"id": "t_base", "label": "Baseline magnitude", "target": "exp/y_base", "kind": "measured"},
                {"id": "t_x2", "label": "2x perturbation of x", "target": "exp/y_base -> exp/y_high", "kind": "measured"},
                {"id": "t_z2", "label": "2x perturbation of z (unmeasured)", "target": "pred_z_pert", "kind": "prediction"},
            ],
            # Leave cells omitted to verify auto-resolution!
        }],
    }

    mats = build_matrices(syn, content)
    assert len(mats) == 1
    m = mats[0]
    assert m["surviving_models"] == ["A", "B"]  # C failed t_x2
    assert m["eliminated_models"] == ["C"]

    rows_by_id = {r["id"]: r for r in m["rows"]}
    # Baseline row: all 3 reproduce, different DOF badges!
    assert rows_by_id["t_base"]["cells"]["A"]["verdict"] == "reproduced"
    assert rows_by_id["t_base"]["cells"]["A"]["dof_badge"] == "0 added"
    assert rows_by_id["t_base"]["cells"]["B"]["verdict"] == "reproduced"
    assert rows_by_id["t_base"]["cells"]["B"]["dof_badge"] == "1 added / 1 tuned"
    assert rows_by_id["t_base"]["discriminator"] is False  # A & B both reproduce

    # Measured contrast row: A & B reproduce, C fails
    assert rows_by_id["t_x2"]["cells"]["C"]["verdict"] == "not reproduced"
    assert rows_by_id["t_x2"]["discriminator"] is False  # surviving A & B agree

    # Prediction row: surviving A predicts '+', surviving B predicts '-' -> DISCRIMINATOR!
    assert rows_by_id["t_z2"]["cells"]["A"]["computed_sign"] == "+"
    assert rows_by_id["t_z2"]["cells"]["B"]["computed_sign"] == "-"
    assert rows_by_id["t_z2"]["cells"]["C"]["verdict"] == "unchecked"
    assert rows_by_id["t_z2"]["discriminator"] is True
    assert len(m["discriminators"]) == 1
    assert m["discriminators"][0]["test_id"] == "t_z2"

    # Interactive HTML overview renders matrix deterministically
    p1 = render_overview(syn, tmp_path / "ov1", content=content).read_text()
    p2 = render_overview(syn, tmp_path / "ov2", content=content).read_text()
    assert p1 == p2
    d = _embedded(p1)
    assert len(d["matrices"]) == 1
    assert d["matrices"][0]["discriminators"][0]["test_id"] == "t_z2"

    # Markdown and HTML reports also render matrices cleanly
    full_syn = build_synthesis(root, cache_dir=tmp_path / "c")
    sents = review(full_syn)
    assert trace_check(sents, build_index(full_syn)) == []
    md = render_markdown(full_syn, sents, matrices=mats)
    html = render_html(full_syn, sents, matrices=mats)
    assert "Competing scaling laws" in md and "1 added / 1 tuned" in md and "Discriminator" in md
    assert "Competing scaling laws" in html and "1 added / 1 tuned" in html and "Discriminator" in html


def test_matrix_missing_cell_or_ambiguous_match_is_unchecked_never_crashes(tmp_path):
    """Explicit cells pointing to absent validations or ambiguous auto-matches become unchecked cells with an explanation, never crashing overview rendering."""
    root = _make_competition_corpus(tmp_path / "records")
    # Add a second validation on mod_a against the same target exp/y_base to test ambiguity
    f_val = root / "mod_a" / "validations.yaml"
    vals = yaml.safe_load(f_val.read_text())
    vals.append({**vals[0], "id": "val_base_dup"})
    _write_yaml(f_val, vals)

    syn = to_json(build_synthesis(root, cache_dir=tmp_path / "c"))
    content = {
        "matrices": [{
            "id": "m_robust",
            "title": "Robustness matrix",
            "models": [{"id": "A", "label": "Law A", "source": "mod_a", "model": "law_a"}],
            "tests": [
                {"id": "t_ambig", "label": "Ambiguous auto-match", "target": "exp/y_base", "kind": "measured"},
                {"id": "t_missing", "label": "Missing explicit ref", "target": "exp/y_high", "kind": "measured"},
            ],
            "cells": {"t_missing": {"A": "mod_a/does_not_exist"}},
        }],
    }
    mats = build_matrices(syn, content)
    rows = {r["id"]: r for r in mats[0]["rows"]}
    assert rows["t_ambig"]["cells"]["A"]["verdict"] == "unchecked"
    assert "ambiguous" in rows["t_ambig"]["cells"]["A"]["note"].lower()
    assert rows["t_missing"]["cells"]["A"]["verdict"] == "unchecked"
    render_overview(syn, tmp_path / "ov", content=content)


def test_cli_build_renders_overview_and_report_matrices(tmp_path):
    """`boxgraph build --overview overview.yaml` wires declarative matrices into both the Overview HTML and Synthesis report."""
    root = _make_competition_corpus(tmp_path / "records")
    ov_yaml = tmp_path / "overview.yaml"
    _write_yaml(ov_yaml, {
        "title": "CLI Matrix Build",
        "matrices": [{
            "id": "m_cli",
            "title": "CLI Competition Matrix",
            "models": [
                {"id": "A", "label": "Law A", "source": "mod_a", "model": "law_a"},
                {"id": "B", "label": "Law B", "source": "mod_b", "model": "law_b"},
            ],
            "tests": [
                {"id": "t_base", "label": "Baseline", "target": "exp/y_base", "kind": "measured"},
                {"id": "t_z2", "label": "Unmeasured z", "target": "pred_z_pert", "kind": "prediction"},
            ],
        }],
    })
    out = tmp_path / "build"
    r = subprocess.run(
        [sys.executable, "-m", "boxgraph", "build", str(root), "--out", str(out), "--overview", str(ov_yaml)],
        capture_output=True, text=True,
    )
    assert r.returncode == 0, r.stdout + r.stderr
    assert "CLI Competition Matrix" in (out / "report.md").read_text()
    assert "CLI Competition Matrix" in (out / "report.html").read_text()
    d = _embedded((out / "overview" / "index.html").read_text())
    assert len(d["matrices"]) == 1 and d["matrices"][0]["discriminators"][0]["test_id"] == "t_z2"


def _val(vid, model, against, verdict="reproduced", status="checked"):
    return {"id": vid, "model": model, "against": against, "status": status, "verdict": verdict, "purpose": "validation"}


def _matrix(validations, models, targets, families=()):
    syn = {"validations": validations, "families": [list(f) for f in families]}
    content = {"matrices": [{"id": "m", "models": models,
                             "tests": [{"id": f"t{i + 1}", "target": t, "kind": "measured"} for i, t in enumerate(targets)]}]}
    return build_matrices(syn, content)[0]


def test_a_model_checked_on_one_row_of_four_has_coverage_and_is_no_survivor():
    """A model with unchecked cells reports its coverage (checked cells out of rows), is listed as untested on those rows, and is never a survivor."""
    m = _matrix([_val("a/v1", "a/m", "x/d1", "close")],
                [{"id": "A", "source": "a", "model": "m"}], ["x/d1", "x/d2", "x/d3", "x/d4"])
    col = m["models"][0]
    assert col["coverage"] == {"checked": 1, "rows": 4} and col["untested_rows"] == ["t2", "t3", "t4"]
    assert m["surviving_models"] == [] and m["strict_survivors"] is False
    assert m["untested_models"] == ["A"] and m["eliminated_models"] == []


def test_a_model_checked_on_every_measured_row_without_a_miss_survives():
    """A survivor is a model checked on every measured row with no 'not reproduced'; a failed model is eliminated whatever its coverage."""
    m = _matrix([_val("a/v1", "a/m", "x/d1"), _val("a/v2", "a/m", "x/d2", "close"),
                 _val("b/v1", "b/m", "x/d1", "not reproduced")],
                [{"id": "A", "source": "a", "model": "m"}, {"id": "B", "source": "b", "model": "m"}], ["x/d1", "x/d2"])
    assert m["surviving_models"] == ["A"] and m["eliminated_models"] == ["B"] and m["untested_models"] == []
    assert m["models"][1]["coverage"] == {"checked": 1, "rows": 2}


def test_a_row_discriminates_only_where_two_models_are_checked():
    """A row where one model is checked and the other is not is no discriminator: an unchecked cell is not a position."""
    vals = [_val("a/v1", "a/m", "x/d1"), _val("b/v1", "b/m", "x/d1", "close"), _val("a/v2", "a/m", "x/d2", "close")]
    m = _matrix(vals, [{"id": "A", "source": "a", "model": "m"}, {"id": "B", "source": "b", "model": "m"}], ["x/d1", "x/d2"])
    rows = {r["id"]: r for r in m["rows"]}
    assert rows["t1"]["discriminator"] is True and rows["t1"]["checked_models"] == 2
    assert rows["t2"]["discriminator"] is False and rows["t2"]["checked_models"] == 1
    assert [d["test_id"] for d in m["discriminators"]] == ["t1"]


def test_models_of_one_verified_family_share_a_column():
    """Two models joined by a verified same-as relation are one column naming both, so the same function is not read as two independent models."""
    vals = [_val("a/v1", "a/m", "x/d1"), _val("b/v2", "b/m", "x/d2", "close"), _val("c/v1", "c/m", "x/d1")]
    models = [{"id": "A", "label": "First", "source": "a", "model": "m"}, {"id": "B", "label": "Second", "source": "b", "model": "m"},
              {"id": "C", "label": "Third", "source": "c", "model": "m"}]
    m = _matrix(vals, models, ["x/d1", "x/d2"], families=[("a/m", "b/m")])
    assert [c["id"] for c in m["models"]] == ["A", "C"]
    fam = m["models"][0]
    assert fam["label"] == "First = Second" and fam["members"] == ["a/m", "b/m"]
    rows = {r["id"]: r for r in m["rows"]}
    assert rows["t1"]["cells"]["A"]["validation_id"] == "a/v1" and rows["t2"]["cells"]["A"]["validation_id"] == "b/v2"
    assert fam["coverage"] == {"checked": 2, "rows": 2} and m["surviving_models"] == ["A"] and m["untested_models"] == ["C"]

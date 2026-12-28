"""Alignment-aware curve comparisons (`align_x`) and multi-series / distributional curve targets (02-boxgraph.md, 04-synthesis.md)."""

import textwrap
from pathlib import Path

import yaml

from boxgraph.engine import Builder
from boxgraph.report import build_index, render_html, render_markdown, review, trace_check
from boxgraph.store import load_record
from boxgraph.synthesis import build_synthesis
from boxgraph.validate import validate


def _write_yaml(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True))


def _make_alignment_corpus(root: Path, *, max_shift_str: str = "1.0 s", tight_shift_str: str = "0.2 s") -> Path:
    """Create a generic two-record corpus with a shifted time series, a paired mean+spread curve, and a bimodal distribution."""
    # Record 1: experimental curves (shifted by +0.5 s relative to model's t=0, plus paired spread & bimodal summary targets)
    exp = root / "exp"
    _write_yaml(exp / "source.yaml", {
        "id": "exp", "kind": "article", "title": "Shifted time series and distribution measurements",
        "authors": ["A. Obs"], "year": 2022,
        "reader": {"kind": "human", "name": "test", "date": "2026-01-01"},
    })
    _write_yaml(exp / "quantities.yaml", [
        {"id": "t", "name": "time", "dimension": "[time]"},
        {"id": "y", "name": "signal", "dimension": "dimensionless"},
        {"id": "pos", "name": "coordinate", "dimension": "[length]"},
        {"id": "ratio", "name": "ratio", "dimension": "dimensionless"},
    ])
    # Model generates y(t) = 2*t on t in [0, 5]; shifted by +0.5 s -> y_obs(t) = 2*(t - 0.5) at t = [1, 2, 3, 4] -> [1.0, 3.0, 5.0, 7.0]
    _write_yaml(exp / "data.yaml", [
        {
            "id": "y_shifted", "quantity": "y", "unit": "1", "origin": "measured",
            "citation": {"page": 1, "quote": "Table 1"},
            "table": {
                "index_quantity": "t", "index_unit": "s",
                "index": ["1.0", "2.0", "3.0", "4.0"],
                "values": ["1.0 ± 0.1", "3.0 ± 0.1", "5.0 ± 0.1", "7.0 ± 0.1"],
            },
        },
        {
            "id": "y_unshifted", "quantity": "y", "unit": "1", "origin": "measured",
            "citation": {"page": 1, "quote": "Table 2"},
            "table": {
                "index_quantity": "t", "index_unit": "s",
                "index": ["1.0", "2.0", "3.0", "4.0"],
                "values": ["2.0 ± 0.1", "4.0 ± 0.1", "6.0 ± 0.1", "8.0 ± 0.1"],
            },
        },
        {
            "id": "y_mean_spread_ok", "quantity": "y", "unit": "1", "origin": "measured",
            "citation": {"page": 2, "quote": "Table 3"},
            "table": {
                "index_quantity": "t", "index_unit": "s",
                "index": ["1.0", "2.0", "3.0"],
                "values": ["2.0 ± 0.1", "4.0 ± 0.1", "6.0 ± 0.1"],
                "spread": ["0.20 ± 0.05", "0.40 ± 0.05", "0.60 ± 0.05"],
                "spread_kind": "sd",
            },
        },
        {
            "id": "y_mean_spread_bad", "quantity": "y", "unit": "1", "origin": "measured",
            "citation": {"page": 2, "quote": "Table 4"},
            "table": {
                "index_quantity": "t", "index_unit": "s",
                "index": ["1.0", "2.0", "3.0"],
                "values": ["2.0 ± 0.1", "4.0 ± 0.1", "6.0 ± 0.1"],
                "spread": ["1.50 ± 0.05", "1.50 ± 0.05", "1.50 ± 0.05"],
                "spread_kind": "sd",
            },
        },
        {"id": "peak1_obs", "quantity": "pos", "unit": "m", "origin": "measured", "printed": "2.0 ± 0.1",
         "citation": {"page": 3, "quote": "first peak at 2.0 ± 0.1 m"}},
        {"id": "mode_ratio_obs", "quantity": "ratio", "unit": "1", "origin": "measured", "printed": "3.0 ± 0.1",
         "citation": {"page": 3, "quote": "second/first peak ratio = 3.0 ± 0.1"}},
    ])

    # Record 2: theory models (ramp curve, mean+spread curve, bimodal density + processing peak extractor)
    th = root / "theory"
    _write_yaml(th / "source.yaml", {
        "id": "theory", "kind": "article", "title": "Generic curve and distribution models",
        "authors": ["B. Model"], "year": 2023,
        "reader": {"kind": "human", "name": "test", "date": "2026-01-01"},
    })
    _write_yaml(th / "quantities.yaml", [
        {"id": "time", "name": "time", "dimension": "[time]"},
        {"id": "sig", "name": "signal", "dimension": "dimensionless"},
        {"id": "slope", "name": "rate", "dimension": "1 / [time]"},
        {"id": "x_coord", "name": "coordinate", "dimension": "[length]"},
        {"id": "dens", "name": "density", "dimension": "dimensionless"},
        {"id": "r_dim", "name": "ratio", "dimension": "dimensionless"},
    ])
    _write_yaml(th / "data.yaml", [
        {"id": "m_slope", "quantity": "slope", "unit": "1/s", "origin": "reported", "printed": "2.0",
         "citation": {"page": 1, "quote": "slope = 2.0 /s"}},
        {
            "id": "local_shifted", "quantity": "sig", "unit": "1", "origin": "measured",
            "citation": {"page": 1, "quote": "local shifted series"},
            "table": {
                "index_quantity": "time", "index_unit": "s",
                "index": ["1.0", "2.0", "3.0", "4.0"],
                "values": ["1.0 ± 0.1", "3.0 ± 0.1", "5.0 ± 0.1", "7.0 ± 0.1"],
            },
        },
        {
            "id": "local_mean_spread", "quantity": "sig", "unit": "1", "origin": "measured",
            "citation": {"page": 1, "quote": "local mean and sd"},
            "table": {
                "index_quantity": "time", "index_unit": "s",
                "index": ["1.0", "2.0", "3.0"],
                "values": ["2.0 ± 0.1", "4.0 ± 0.1", "6.0 ± 0.1"],
                "spread": ["0.20 ± 0.05", "0.40 ± 0.05", "0.60 ± 0.05"],
                "spread_kind": "sd",
            },
        },
    ])
    _write_yaml(th / "models" / "ramp" / "model.yaml", {
        "id": "ramp", "name": "Linear ramp curve with spread",
        "stated": {"page": 1, "quote": "y(t) = slope * t, sd(t) = 0.1 * y(t)"},
        "inputs": {"slope": {"quantity": "slope", "unit": "1/s"}},
        "outputs": {
            "curve": {"quantity": "sig", "unit": "1", "curve": {"quantity": "time", "unit": "s"}},
        },
    })
    (th / "models" / "ramp" / "model.py").write_text(textwrap.dedent("""
        def run(inputs, settings):
            s = inputs["slope"]
            xs = [0.0 + 0.5 * i for i in range(11)]
            ys = [s * x for x in xs]
            sp = [0.1 * y for y in ys]
            return {"curve": {"x": xs, "y": ys, "spread": sp}}
    """))
    _write_yaml(th / "models" / "bimodal" / "model.yaml", {
        "id": "bimodal", "name": "Bimodal distribution generator",
        "stated": {"page": 2, "quote": "two Gaussian modes at x = 2 and x = 6"},
        "inputs": {"slope": {"quantity": "slope", "unit": "1/s"}},
        "outputs": {
            "dist": {"quantity": "dens", "unit": "1", "curve": {"quantity": "x_coord", "unit": "m"}},
        },
    })
    (th / "models" / "bimodal" / "model.py").write_text(textwrap.dedent("""
        import math
        def run(inputs, settings):
            xs = [0.1 * i for i in range(101)]
            ys = [math.exp(-((x - 2.0) / 0.4) ** 2) + 0.8 * math.exp(-((x - 6.0) / 0.4) ** 2) for x in xs]
            return {"dist": {"x": xs, "y": ys}}
    """))
    _write_yaml(th / "models" / "peak_summary" / "model.yaml", {
        "id": "peak_summary", "name": "Generic local-maxima summary extractor",
        "role": "processing",
        "stated": {"page": 2, "quote": "extract first peak and second/first peak ratio"},
        "inputs": {
            "dist": {"quantity": "dens", "unit": "1", "curve": {"quantity": "x_coord", "unit": "m"}},
        },
        "outputs": {
            "peak1": {"quantity": "x_coord", "unit": "m"},
            "mode_ratio": {"quantity": "r_dim", "unit": "1"},
        },
    })
    (th / "models" / "peak_summary" / "model.py").write_text(textwrap.dedent("""
        def run(inputs, settings):
            xs, ys = inputs["dist"]["x"], inputs["dist"]["y"]
            peaks = [xs[i] for i in range(1, len(xs) - 1) if ys[i] > ys[i - 1] and ys[i] > ys[i + 1] and ys[i] > 0.1]
            return {"peak1": peaks[0], "mode_ratio": peaks[1] / peaks[0]}
    """))
    _write_yaml(th / "pipelines.yaml", [{
        "id": "pipe_dist_summary",
        "name": "Distribution to summary observables pipeline",
        "inputs": {"slope": {"quantity": "slope", "unit": "1/s"}},
        "stages": [
            {"id": "gen", "model": "bimodal", "inputs": {"slope": "$slope"}},
            {"id": "proc", "model": "peak_summary", "inputs": {"dist": "gen.dist"}},
        ],
        "outputs": {"peak1": "proc.peak1", "mode_ratio": "proc.mode_ratio"},
    }])
    _write_yaml(th / "runs.yaml", [
        {"id": "r_ramp", "model": "ramp", "inputs": {"slope": "m_slope"}, "outputs": {"curve": "ramp_out"}},
    ])
    _write_yaml(th / "comparisons.yaml", [
        {
            "id": "cmp_local_aligned",
            "purpose": "validation",
            "computed": "ramp_out",
            "printed": "local_shifted",
            "align_x": {"max_shift": max_shift_str, "basis": "clock origin uncertainty up to 1.0 s"},
        },
        {
            "id": "cmp_local_spread",
            "purpose": "validation",
            "computed": "ramp_out",
            "printed": "local_mean_spread",
        },
    ])
    _write_yaml(th / "validations.yaml", [
        {
            "id": "val_shifted_ok",
            "model": "ramp",
            "inputs": {"slope": "m_slope"},
            "output": "curve",
            "against": "exp/y_shifted",
            "align_x": {"max_shift": max_shift_str, "basis": "independent specimen clock offset <= 1.0 s"},
            "quantities": {"exp/t": "time", "exp/y": "sig"},
            "basis": "reproduces only after bounded +0.5 s shift",
        },
        {
            "id": "val_shifted_hit_bound",
            "model": "ramp",
            "inputs": {"slope": "m_slope"},
            "output": "curve",
            "against": "exp/y_shifted",
            "align_x": {"max_shift": tight_shift_str, "basis": "tight clock bound 0.2 s"},
            "quantities": {"exp/t": "time", "exp/y": "sig"},
            "basis": "0.2 s bound cannot reach +0.5 s offset",
        },
        {
            "id": "val_unshifted_ok",
            "model": "ramp",
            "inputs": {"slope": "m_slope"},
            "output": "curve",
            "against": "exp/y_unshifted",
            "align_x": {"max_shift": max_shift_str, "basis": "allow shift even when unnecessary"},
            "quantities": {"exp/t": "time", "exp/y": "sig"},
            "basis": "already reproduces without shift -> aligned_only must be False",
        },
        {
            "id": "val_mean_spread_ok",
            "model": "ramp",
            "inputs": {"slope": "m_slope"},
            "output": "curve",
            "against": "exp/y_mean_spread_ok",
            "quantities": {"exp/t": "time", "exp/y": "sig"},
            "basis": "both mean and spread curves reproduce",
        },
        {
            "id": "val_mean_spread_bad",
            "model": "ramp",
            "inputs": {"slope": "m_slope"},
            "output": "curve",
            "against": "exp/y_mean_spread_bad",
            "quantities": {"exp/t": "time", "exp/y": "sig"},
            "basis": "mean matches but spread curve mismatches -> overall not reproduced",
        },
        {
            "id": "val_dist_observables",
            "pipeline": "pipe_dist_summary",
            "inputs": {"slope": "m_slope"},
            "targets": [
                {"output": "peak1", "against": "exp/peak1_obs"},
                {"output": "mode_ratio", "against": "exp/mode_ratio_obs"},
            ],
            "quantities": {"exp/pos": "x_coord", "exp/ratio": "r_dim"},
            "basis": "processing stage extracts peak position and mode spacing ratio from predicted distribution",
        },
    ])
    return root


def test_align_x_reports_both_unaligned_and_aligned_and_flags_aligned_only(tmp_path):
    """Explicit bounded align_x reports both unaligned and aligned verdicts, inferred shift, bound-hit status, and flags aligned_only without hiding unshifted mismatch."""
    root = _make_alignment_corpus(tmp_path / "r")
    rep = validate(load_record(root / "theory"), run=False)
    assert rep.sound, rep.errors

    # Within-record Comparison with align_x
    b = Builder(load_record(root / "theory"), cache_dir=tmp_path / "c").build()
    cmp_al = b.comparisons["cmp_local_aligned"]
    assert cmp_al.ok and cmp_al.verdict == "reproduced"
    assert cmp_al.alignment["unaligned"]["verdict"] == "not reproduced"
    assert cmp_al.alignment["aligned"]["verdict"] == "reproduced"
    assert abs(cmp_al.alignment["shift"] - 0.5) < 0.05
    assert cmp_al.alignment["hit_bound"] is False
    assert cmp_al.alignment["aligned_only"] is True

    # Cross-record validations with align_x
    syn = build_synthesis(root, cache_dir=tmp_path / "c")
    by = {x["id"]: x for x in syn["validations"]}

    ok = by["theory/val_shifted_ok"]
    assert ok["verdict"] == "reproduced"
    assert ok["alignment"]["unaligned"]["verdict"] == "not reproduced"
    assert ok["alignment"]["aligned"]["verdict"] == "reproduced"
    assert abs(ok["alignment"]["shift"] - 0.5) < 0.05
    assert ok["alignment"]["hit_bound"] is False
    assert ok["alignment"]["aligned_only"] is True

    hb = by["theory/val_shifted_hit_bound"]
    assert hb["verdict"] == "not reproduced"
    assert hb["alignment"]["hit_bound"] is True
    assert hb["alignment"]["aligned_only"] is False

    un = by["theory/val_unshifted_ok"]
    assert un["verdict"] == "reproduced"
    assert un["alignment"]["unaligned"]["verdict"] == "reproduced"
    assert un["alignment"]["aligned_only"] is False

    # Report never silently hides aligned_only and passes trace_check
    sents = review(syn)
    assert trace_check(sents, build_index(syn)) == []
    md = render_markdown(syn, sents)
    html = render_html(syn, sents)
    assert "aligned only" in md.lower() and "aligned only" in html.lower()


def test_paired_mean_and_spread_curves_and_distributional_summary_observables(tmp_path):
    """Paired mean+spread curves judge both series jointly (counting 2 targets in DOF), and processing pipelines judge summary observables extracted from distributions."""
    root = _make_alignment_corpus(tmp_path / "r")
    b = Builder(load_record(root / "theory"), cache_dir=tmp_path / "c").build()
    cs = b.comparisons["cmp_local_spread"]
    assert cs.ok and cs.verdict == "reproduced"
    assert cs.spread_per_value == ["reproduced", "reproduced", "reproduced"]
    assert cs.dof["n_independent_targets"] == 2

    syn = build_synthesis(root, cache_dir=tmp_path / "c")
    by = {x["id"]: x for x in syn["validations"]}

    ms_ok = by["theory/val_mean_spread_ok"]
    assert ms_ok["verdict"] == "reproduced"
    assert ms_ok["spread_per_value"] == ["reproduced", "reproduced", "reproduced"]
    assert ms_ok["dof"]["n_independent_targets"] == 2

    ms_bad = by["theory/val_mean_spread_bad"]
    assert ms_bad["verdict"] == "not reproduced"
    assert ms_bad["per_value"] == ["reproduced", "reproduced", "reproduced"]
    assert all(x == "not reproduced" for x in ms_bad["spread_per_value"])

    dist = by["theory/val_dist_observables"]
    assert dist["status"] == "checked" and dist["verdict"] == "reproduced"
    assert dist["dof"]["n_independent_targets"] == 2


def test_invalid_align_x_unit_or_basis_is_validation_error_and_never_crashes(tmp_path):
    """An align_x with incompatible unit dimension, negative bound, or blank basis is caught by validate and recorded as a problem/unchecked without crashing."""
    root = _make_alignment_corpus(tmp_path / "r", max_shift_str="5 kg")
    rep = validate(load_record(root / "theory"), run=False)
    assert not rep.sound and any("align_x" in e for e in rep.errors), rep.errors
    b = Builder(load_record(root / "theory"), cache_dir=tmp_path / "c").build()
    assert not b.comparisons["cmp_local_aligned"].ok
    syn = build_synthesis(root, cache_dir=tmp_path / "c")
    assert syn["papers"]["theory"]["sound"] is False


def test_align_x_handles_same_domain_swept_curves_via_interior_overlap():
    """Alignment-aware comparison finds the optimal bounded x-shift on same-domain curves using interior overlap without extrapolating edge points."""
    import math

    from boxgraph.align import align_curve_comparison
    from boxgraph.precision import parse

    xs = [0.2 * i for i in range(51)]  # [0.0, 10.0]
    cy = [100.0 * (1.0 + math.cos(2.0 * math.pi * x / 2.0)) for x in xs]
    # Observed curve shifted by +0.6 along x on the exact same domain [0.0, 10.0]
    shift_true = 0.6
    p_printed = [
        parse(f"{100.0 * (1.0 + math.cos(2.0 * math.pi * (x - shift_true) / 2.0)):.2f} ± 2.0")
        for x in xs
    ]
    res = align_curve_comparison(
        cx=xs, cy=cy, cse=None, cspr=None,
        px=xs, p_printed=p_printed, p_spread=None,
        max_shift=1.0, unit="um", basis="arbitrary lateral origin within half a period",
    )
    assert res["unaligned"]["verdict"] == "not reproduced"
    assert res["aligned"]["verdict"] == "reproduced"
    assert res["aligned_only"] is True
    assert abs(res["shift"] - shift_true) < 0.02
    assert res["aligned"]["n_overlap"] >= 45


def test_run_names_the_comparisons_that_judge_it_and_what_they_allow(tmp_path):
    """`boxgraph run` names each comparison that judges the run's output and the allowance it carries (an alignment along x, a conditions label), in text and in --json, since the run alone applies none."""
    import json
    import subprocess
    import sys

    root = _make_alignment_corpus(tmp_path / "r")

    def cli(*args):
        return subprocess.run([sys.executable, "-m", "boxgraph", "run", str(root / "theory" / "r_ramp"), *args],
                              capture_output=True, text=True)

    r = cli("--json")
    assert r.returncode == 0, r.stdout + r.stderr
    by = {c["comparison"]: c for c in json.loads(r.stdout)["comparisons"]}
    assert sorted(by) == ["cmp_local_aligned", "cmp_local_spread"]
    al = by["cmp_local_aligned"]
    assert al["output"] == "curve" and al["printed"] == "local_shifted" and al["purpose"] == "validation"
    assert al["allowances"] == {"align_x": {"max_shift": "1.0 s", "basis": "clock origin uncertainty up to 1.0 s"}}
    assert by["cmp_local_spread"]["allowances"] == {}
    text = cli().stdout
    assert "cmp_local_aligned" in text and "1.0 s" in text and "clock origin uncertainty" in text
    assert "not applied here" in text

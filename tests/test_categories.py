"""Categorical results (DECISIONS, Categorical results): a printed label from a closed set of labels,
compared with the label a model's code computes from its own outputs, never with one written by hand.

The fixture `categories` names the class of excitability of three cells, each with the rate at which it
began firing; a processing model classifies a cell by that rate and declines near its boundary."""

from pathlib import Path

import pytest

from boxgraph.engine import Builder
from boxgraph.store import load_record
from boxgraph.validate import validate_path

FX = Path(__file__).parent / "fixtures" / "categories"


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    return Builder(load_record(FX), cache_dir=tmp_path_factory.mktemp("c")).build()


def test_a_categorical_record_is_sound():
    """A datum printed as a label from its declared set, and a model port that gives one, validate."""
    rep = validate_path(FX)
    assert not rep.errors, rep.errors


def test_a_computed_label_that_matches_the_printed_one_is_reproduced(built):
    """A computed label equal to the printed one is reproduced; there is no 'close' for a label."""
    c = built.comparisons["cmp_slow"]
    assert c.ok, c.error
    assert c.verdict == "reproduced" and c.category == {"printed": "class 1", "computed": "class 1",
                                                        "categories": ["class 1", "class 2"]}


def test_a_computed_label_that_differs_is_not_reproduced(built):
    """A computed label other than the printed one is not reproduced."""
    c = built.comparisons["cmp_fast"]
    assert c.verdict == "not reproduced" and c.category["computed"] == "class 2"


def test_a_model_that_declines_to_classify_gives_no_verdict(built):
    """A classifier too near its boundary to decide returns no label, and the comparison has no verdict."""
    c = built.comparisons["cmp_between"]
    assert c.ok, c.error
    assert c.verdict == "no verdict" and c.category["computed"] is None


def test_a_printed_label_outside_its_set_is_an_error(tmp_path):
    """A printed label must be one of the labels its datum declares."""
    import shutil

    dst = tmp_path / "categories"
    shutil.copytree(FX, dst, ignore=shutil.ignore_patterns("__pycache__"))
    f = dst / "data.yaml"
    f.write_text(f.read_text().replace('category: "class 2"', 'category: "class 3"'))
    assert any("class 3" in e for e in validate_path(dst).errors)


def test_a_label_outside_the_port_set_is_a_run_error(tmp_path):
    """A model that returns a label its port does not declare fails its run."""
    import shutil

    dst = tmp_path / "categories"
    shutil.copytree(FX, dst, ignore=shutil.ignore_patterns("__pycache__"))
    (dst / "models" / "classify" / "model.py").write_text('def run(inputs, settings):\n    return {"cls": "type 3"}\n')
    b = Builder(load_record(dst), cache_dir=tmp_path / "c").build()
    assert not b.runs["run_slow"].ok and "type 3" in b.runs["run_slow"].error


def test_a_label_comparison_reaches_the_synthesis_and_the_report(tmp_path):
    """The Synthesis carries both labels of a categorical comparison, and the report names them."""
    import shutil

    from boxgraph.report import _verdict_text
    from boxgraph.synthesis import build_synthesis, to_json

    root = tmp_path / "records"
    shutil.copytree(FX, root / "categories", ignore=shutil.ignore_patterns("__pycache__"))
    syn = to_json(build_synthesis(root, cache_dir=tmp_path / "c"))
    v = next(v for v in syn["papers"]["categories"]["verdicts"] if v["comparison"] == "cmp_fast")
    assert v["category"]["computed"] == "class 2" and v["category"]["printed"] == "class 1"
    assert _verdict_text(v) == "not reproduced (computed class 2, printed class 1)"

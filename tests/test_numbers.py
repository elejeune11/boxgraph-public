"""Numbers on every comparison and validation: the size of the miss beside the verdict word."""

import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from boxgraph.overview import overview_data
from boxgraph.synthesis import build_synthesis, to_json, validation_rows

FX = Path(__file__).parent / "fixtures"


def _records(tmp_path: Path, edit=None) -> Path:
    root = tmp_path / "records"
    for name in ("toy", "toy2"):
        shutil.copytree(FX / name, root / name)
    if edit:
        f = root / "toy2" / "validations.yaml"
        entries = yaml.safe_load(f.read_text())
        edit(entries[0])
        f.write_text(yaml.safe_dump(entries))
    return root


def _cli(*args):
    return subprocess.run([sys.executable, "-m", "boxgraph", *args], capture_output=True, text=True)


@pytest.fixture(scope="module")
def syn(tmp_path_factory):
    root = _records(tmp_path_factory.mktemp("n"))
    return json.loads(json.dumps(to_json(build_synthesis(root, cache_dir=tmp_path_factory.mktemp("c"))), default=str))


def test_a_scalar_comparison_carries_its_signed_and_relative_difference(toy_build):
    """A comparison of one number reports computed minus printed and that difference relative to the printed value, whatever its verdict."""
    cr = toy_build.comparisons["cmp_good"]
    printed = toy_build.values["t_good"].value
    assert cr.miss["n"] == 1
    assert cr.miss["difference"] == pytest.approx(cr.computed_value - printed)
    assert cr.miss["relative"] == pytest.approx((cr.computed_value - printed) / abs(printed))


def test_a_curve_comparison_carries_its_rms_and_largest_miss(toy_build):
    """A comparison of a curve reports the RMS and largest difference over its values, the RMS as a share of the printed range, and the largest relative difference."""
    cr = toy_build.comparisons["cmp_curve"]
    ds = [d for d in cr.difference if d is not None]
    printed = toy_build.values["t_curve"].values
    assert cr.miss["n"] == len(ds)
    assert cr.miss["rms"] == pytest.approx(math.sqrt(sum(d * d for d in ds) / len(ds)))
    assert cr.miss["max_abs"] == pytest.approx(max(abs(d) for d in ds))
    assert cr.miss["rms_of_range"] == pytest.approx(cr.miss["rms"] / (max(printed) - min(printed)))
    assert cr.miss["max_relative"] == pytest.approx(max(abs(d / p) for d, p in zip(cr.difference, printed)))


def test_a_value_on_a_log_scale_has_no_relative_difference(toy_build):
    """A difference of logarithms is already a ratio: the comparison reports it with the factor it stands for and gives no relative one."""
    cr = toy_build.comparisons["cmp_log"]
    assert cr.miss["difference"] == pytest.approx(cr.difference) and cr.miss["relative"] is None
    assert cr.miss["ratio"] == pytest.approx(10 ** cr.difference)
    from boxgraph.report import miss_size

    assert miss_size(cr.miss) == pytest.approx(10 ** cr.difference - 1)  # sorts with the largest misses


def test_the_synthesis_carries_the_miss_and_the_datum_of_every_verdict(syn):
    """Each verdict in synthesis.json names the datum it is judged against and carries its difference, its miss and its degrees of freedom."""
    v = {x["comparison"]: x for x in syn["papers"]["toy"]["verdicts"]}["cmp_good"]
    assert v["printed"] == "t_good" and v["difference"] is not None
    assert v["miss"]["relative"] is not None and "n_measured_inputs" in v["dof"]


def test_two_verdicts_with_the_same_word_are_told_apart_on_the_page(tmp_path):
    """Two comparisons with the same verdict word and different misses carry different relative differences in the overview's data, with the datum each is judged against."""
    root = _records(tmp_path)
    f = root / "toy" / "data.yaml"
    data = yaml.safe_load(f.read_text())
    good = next(d for d in data if d["id"] == "t_good")
    near, far = dict(good, id="t_near", printed="3.6"), dict(good, id="t_far", printed="12.0")
    f.write_text(yaml.safe_dump(data + [near, far]))
    c = root / "toy" / "comparisons.yaml"
    c.write_text(c.read_text() + "- {id: cmp_near, purpose: reproduction, computed: t_pred, printed: t_near}\n"
                 "- {id: cmp_far, purpose: reproduction, computed: t_pred, printed: t_far}\n")
    syn = to_json(build_synthesis(root, cache_dir=tmp_path / "c"))
    rows = {v["comparison"]: v for s in overview_data(syn)["sources"] if s["id"] == "toy" for v in s["verdicts"]}
    assert rows["cmp_near"]["verdict"] == rows["cmp_far"]["verdict"] == "not reproduced"
    assert abs(rows["cmp_near"]["miss"]["relative"]) < 0.3 < abs(rows["cmp_far"]["miss"]["relative"])
    assert rows["cmp_far"]["against"] == "t_far" and "n_measured_inputs" in rows["cmp_far"]["dof"]


def test_validations_json_gives_one_object_with_numbers_per_validation(tmp_path):
    """`boxgraph validations --json` prints one object per validation: ids, purpose, verdict, computed and printed values, differences, the miss, degrees of freedom, alternatives and envelope."""
    root = _records(tmp_path)
    r = _cli("validations", str(root), "--only", "toy,toy2", "--json", "--cache", str(tmp_path / "c"))
    assert r.returncode == 0, r.stdout + r.stderr
    rows = json.loads(r.stdout)
    assert len(rows) == 1
    v = rows[0]
    assert v["id"] == "toy2/val_lifetime_vs_toy_curve" and v["model"] == "toy2/lifetime" and v["against"] == "toy/t_curve"
    assert v["status"] == "checked" and v["purpose"] == "validation" and v["verdict"] == "reproduced"
    assert len(v["computed"]) == len(v["printed"]) == len(v["difference"]) == len(v["relative_difference"])
    assert v["rms"] is not None and v["rms_of_range"] is not None and v["max_abs"] is not None
    assert set(v["dof"]) == {"n_measured_inputs", "n_added_inputs", "n_fitted_or_tuned_inputs", "n_independent_targets"}
    assert {"conditions_note", "alternatives", "envelope", "correspondences"} <= set(v)


def test_a_fit_quality_validation_prints_its_residuals_beside_no_verdict(tmp_path):
    """A validation entered as fit quality prints its residuals in JSON beside `verdict: "no verdict"`."""
    root = _records(tmp_path, edit=lambda e: e.update(purpose="fit_quality"))
    r = _cli("validations", str(root), "--only", "toy,toy2", "--json", "--cache", str(tmp_path / "c"))
    v = json.loads(r.stdout)[0]
    assert v["purpose"] == "fit_quality" and v["verdict"] == "no verdict"
    assert all(isinstance(d, float) for d in v["difference"]) and v["rms"] >= 0 and v["n"] == len(v["difference"])


def test_validations_can_be_asked_for_by_id(tmp_path):
    """`boxgraph validations --ids record/validation` evaluates just that validation, building only the records it needs."""
    root = _records(tmp_path)
    r = _cli("validations", str(root), "--ids", "toy2/val_lifetime_vs_toy_curve", "--json", "--cache", str(tmp_path / "c"))
    assert r.returncode == 0, r.stdout + r.stderr
    assert [v["id"] for v in json.loads(r.stdout)] == ["toy2/val_lifetime_vs_toy_curve"]
    r = _cli("validations", str(root), "--ids", "toy2/no_such", "--cache", str(tmp_path / "c"))
    assert r.returncode == 1 and "toy2/no_such" in r.stdout


def test_the_same_numbers_are_in_the_synthesis_and_on_the_page(syn):
    """The Synthesis holds each validation's row of numbers, and the overview's data carries them with the degrees of freedom and the envelope."""
    row = validation_rows(syn["validations"])[0]
    assert syn["validations"][0]["miss"]["rms"] == row["rms"]
    page = overview_data(syn)["validations"][0]
    assert page["id"] == row["id"] and page["against"] == "toy/t_curve" and page["rms"] == row["rms"]
    assert "dof" in page and "envelope" in page

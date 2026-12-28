"""A model against a measurement: judged against the spread the measurement prints, or given no verdict word."""

from toy_copies import entry, toy_records

from boxgraph.synthesis import build_synthesis, to_json

VAL = "toy2/val_lifetime_vs_toy_curve"


def _val(root, tmp_path):
    syn = to_json(build_synthesis(root, cache_dir=tmp_path / "c"))
    return next(v for v in syn["validations"] if v["id"] == VAL)


def _measured(values=None):
    def edit(d):
        e = entry(d, "t_curve")
        e["origin"] = "measured"
        if values:
            e["table"]["values"] = values
    return edit


def test_a_validation_against_a_bare_measurement_reports_its_difference_and_no_verdict(tmp_path):
    """A validation against measured values printed without an uncertainty keeps its purpose, reports the size of its miss, and gets no verdict word."""
    v = _val(toy_records(tmp_path, **{"toy/data.yaml": _measured()}), tmp_path)
    assert v["purpose"] == "validation" and v["verdict"] == "no verdict"
    assert v["miss"]["n"] == 3 and v["miss"]["rms"] is not None and len(v["difference"]) == 3
    assert "measurement" in v["verdict_note"]


def test_a_validation_against_a_measurement_with_a_printed_spread_is_judged_against_it(tmp_path):
    """The same validation, against measured values printed with a range or an uncertainty, is judged against that spread."""
    wide = _val(toy_records(tmp_path / "a", **{"toy/data.yaml": _measured(["4 to 6", "2.7 ± 0.5", "1 to 2"])}), tmp_path / "a")
    assert wide["verdict"] == "reproduced" and wide["per_value"] == ["reproduced"] * 3
    off = _val(toy_records(tmp_path / "b", **{"toy/data.yaml": _measured(["8 to 9", "2.7 ± 0.5", "1 to 2"])}), tmp_path / "b")
    assert off["verdict"] == "not reproduced" and off["per_value"][0] == "not reproduced"
    mixed = _val(toy_records(tmp_path / "c", **{"toy/data.yaml": _measured(["5.0", "2.7 ± 0.5", "1.5"])}), tmp_path / "c")
    assert mixed["per_value"] == ["no verdict", "reproduced", "no verdict"] and mixed["verdict"] == "reproduced"


def test_a_validation_against_a_printed_prediction_is_judged_at_its_digits(tmp_path):
    """A validation against a value that is not a measurement (another paper's printed prediction) is judged at printed precision as before."""
    v = _val(toy_records(tmp_path), tmp_path)
    assert v["verdict"] == "reproduced" and "verdict_note" not in v


def test_a_papers_own_reproduction_of_a_measurement_keeps_its_verdict(tmp_path):
    """Reproduction is the paper's verdict on itself: against a measured value it is still judged at the printed digits."""
    root = toy_records(tmp_path, **{"toy/data.yaml": lambda d: entry(d, "t_good").update(origin="measured")})
    syn = to_json(build_synthesis(root, cache_dir=tmp_path / "c"))
    row = next(x for x in syn["papers"]["toy"]["verdicts"] if x["comparison"] == "cmp_good")
    assert row["verdict"] == "reproduced"


def test_a_records_own_validation_against_a_bare_measurement_gets_no_verdict(tmp_path):
    """A comparison inside a record entered as a validation, against a measured value with no uncertainty, gets no verdict and keeps its numbers."""
    root = toy_records(tmp_path, **{"toy/data.yaml": lambda d: entry(d, "t_good").update(origin="measured"),
                                    "toy/comparisons.yaml": lambda c: entry(c, "cmp_good").update(purpose="validation")})
    syn = to_json(build_synthesis(root, cache_dir=tmp_path / "c"))
    row = next(x for x in syn["papers"]["toy"]["verdicts"] if x["comparison"] == "cmp_good")
    assert row["verdict"] == "no verdict" and row["miss"]["difference"] is not None and "measurement" in row["verdict_note"]

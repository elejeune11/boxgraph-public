"""Reading bands measured by a second, independent reading of the same figure."""

import json
import shutil
from pathlib import Path

import pytest
import yaml

from boxgraph.engine import Builder, reading_recipe
from boxgraph.store import load_record
from boxgraph.synthesis import build_synthesis, to_json
from boxgraph.validate import validate

FX = Path(__file__).parent / "fixtures"


def _fig(fid: str, **extra) -> dict:
    return {"id": fid, "page": 3, "where": "Fig. 1", "what": f"the curve, reading {fid}", "crop": [0, 0, 100, 100],
            "x": {"quantity": "force", "unit": "pN", "marks": [[10, "0"], [90, "10"]]},
            "y": {"quantity": "lifetime", "unit": "s", "marks": [[90, "0"], [10, "5"]]}, "at": ["0", "5", "10"], **extra}


def _reads(ys, half=0.05):
    return [{"x": x, "found": True, "y": y, "lo": y - half, "hi": y + half} for x, y in zip((0.0, 5.0, 10.0), ys)]


def _record(tmp_path: Path, first, second, half=0.05, second_of="fig_a") -> Path:
    """toy with one figure read twice; the numbers come from saved readings, as in a build without the paper."""
    rec = tmp_path / "records" / "toy"
    shutil.copytree(FX / "toy", rec)
    figs = [_fig("fig_a"), _fig("fig_b", second_of=second_of)] if second is not None else [_fig("fig_a")]
    (rec / "figures.yaml").write_text(yaml.safe_dump(figs))
    data = yaml.safe_load((rec / "data.yaml").read_text())
    data.append({"id": "t_fig", "quantity": "lifetime", "unit": "s", "origin": "measured", "figure": "fig_a",
                 "citation": {"page": 3, "where": "Fig. 1", "none": "a figure; it has no text to quote"}})
    (rec / "data.yaml").write_text(yaml.safe_dump(data, sort_keys=False))
    lr = load_record(rec)
    saved = {f.id: {"recipe": reading_recipe(lr, f), "where": f.where, "page": f.page,
                    "readings": _reads(first if f.id == "fig_a" else second, half)} for f in lr.record.figures}
    (rec / "readings.json").write_text(json.dumps(saved))
    return rec


def test_two_readings_of_one_figure_give_a_band_equal_to_their_disagreement(tmp_path):
    """A value read twice takes as its band the measured difference of the two readings (the figure's root mean square, or the point's own if larger) in place of the reader's estimate, and says so."""
    rec = _record(tmp_path, [5.0, 2.7, 1.5], [5.2, 2.6, 1.5], half=0.5)
    b = Builder(load_record(rec)).build()
    v = b.values["t_fig"]
    rms = ((0.2**2 + 0.1**2 + 0.0**2) / 3) ** 0.5
    halves = [(p.hi - p.lo) / 2 for p in v.printed_values]
    assert halves == pytest.approx([0.2, rms, rms])  # never narrower than the point's own difference
    assert v.values == [5.0, 2.7, 1.5] and "two readings" in v.printed_values[0].text
    same = Builder(load_record(_record(tmp_path / "same", [5.0, 2.7, 1.5], [5.0, 2.7, 1.5], half=0.5))).build().values["t_fig"]
    assert (same.printed_values[0].lo, same.printed_values[0].hi) == (4.5, 5.5)  # no difference measured: the reader's band stays
    sec = b.figures["fig_a"]["second_reading"]
    assert sec["figure"] == "fig_b" and sec["disagreement"] == [0.2, 0.1, 0.0] and sec["beyond_bands"] == []


def test_a_single_reading_keeps_the_readers_own_band(tmp_path):
    """Without a second reading, a value read from a figure keeps the band its reading gives."""
    v = Builder(load_record(_record(tmp_path, [5.0, 2.7, 1.5], None, half=0.5))).build().values["t_fig"]
    assert (v.printed_values[0].lo, v.printed_values[0].hi) == (4.5, 5.5)


def test_two_readings_that_disagree_beyond_their_bands_raise_a_question(tmp_path):
    """Where the two readings differ by more than their stated bands allow, the build reports it as a finding for review, naming the points."""
    _record(tmp_path, [5.0, 2.7, 1.5], [5.4, 2.72, 1.5], half=0.05)
    syn = to_json(build_synthesis(tmp_path / "records", cache_dir=tmp_path / "c"))
    (f,) = [f for f in syn["findings"] if f["kind"] == "readings_disagree"]
    assert f["subject"] == "toy/fig_a" and "fig_b" in f["detail"] and "0" in f["detail"] and f["page"] == 3
    assert "toy/fig_a" in [e["id"] for e in syn["review_queue"] if e["kind"] == "readings_disagree"]
    agree = tmp_path / "ok"
    _record(agree, [5.0, 2.7, 1.5], [5.04, 2.72, 1.5], half=0.05)
    assert not [f for f in to_json(build_synthesis(agree / "records", cache_dir=agree / "c"))["findings"] if f["kind"] == "readings_disagree"]


def test_a_second_reading_must_be_of_another_reading_of_the_same_axes(tmp_path):
    """A second reading that names no reading of the record, names itself, or reads another quantity, is an error."""
    rec = _record(tmp_path / "a", [5.0, 2.7, 1.5], [5.0, 2.7, 1.5], second_of="nowhere")
    assert any("fig_b" in e and "nowhere" in e for e in validate(load_record(rec), run=False).errors)
    rec = _record(tmp_path / "b", [5.0, 2.7, 1.5], [5.0, 2.7, 1.5])
    figs = yaml.safe_load((rec / "figures.yaml").read_text())
    figs[1]["y"]["quantity"] = "force"
    figs[1]["y"]["unit"] = "pN"
    (rec / "figures.yaml").write_text(yaml.safe_dump(figs))
    assert any("fig_b" in e and "same" in e for e in validate(load_record(rec), run=False).errors)


def test_adding_the_field_does_not_change_how_existing_readings_are_recognised(tmp_path):
    """A reading without a second reading keeps the recipe fingerprint it had, so numbers saved before stay in use."""
    lr = load_record(_record(tmp_path, [5.0, 2.7, 1.5], None))
    fr = lr.record.figures[0]
    import hashlib

    old = {k: v for k, v in fr.model_dump(mode="json").items() if k != "second_of"}
    assert reading_recipe(lr, fr) == hashlib.sha256(json.dumps(old, sort_keys=True).encode()).hexdigest()[:16]


def _read_twice(tmp_path: Path) -> Path:
    """toy with a paper whose one curve is read twice, the second reading with a crop of its own."""
    from test_figures import make_paper, reading

    cal = make_paper(tmp_path)
    rec = tmp_path / "records" / "toy"
    shutil.copytree(FX / "toy", rec)
    src = yaml.safe_load((rec / "source.yaml").read_text())
    src["file"] = "corpus/fig.pdf"
    (rec / "source.yaml").write_text(yaml.safe_dump(src))
    second = {**reading("fig1_blue_2", "#0000ff", cal), "second_of": "fig1_blue", "what": "the blue curve, again"}
    (rec / "figures.yaml").write_text(yaml.safe_dump([reading("fig1_blue", "#0000ff", cal), second]))
    data = yaml.safe_load((rec / "data.yaml").read_text())
    data.append({"id": "t_fig", "quantity": "lifetime", "unit": "s", "origin": "predicted", "figure": "fig1_blue",
                 "citation": {"page": 1, "where": "Fig. 1", "none": "a figure; it has no text to quote"}})
    (rec / "data.yaml").write_text(yaml.safe_dump(data, sort_keys=False))
    return rec


needs_poppler = pytest.mark.skipif(shutil.which("pdftoppm") is None, reason="needs poppler")


@needs_poppler
def test_a_build_saves_a_second_reading_like_any_other_and_uses_it_without_the_paper(tmp_path):
    """With save_readings, a second reading's numbers are written to readings.json beside the first's, and a build without the paper pairs the two from the saved file."""
    rec = _read_twice(tmp_path)
    with_pdf = build_synthesis(tmp_path / "records", cache_dir=tmp_path / "c", save_readings=True)["builds"]["toy"]
    saved = json.loads((rec / "readings.json").read_text())
    assert sorted(saved) == ["fig1_blue", "fig1_blue_2"]
    assert [r["x"] for r in saved["fig1_blue_2"]["readings"]] == [2.0, 5.0, 10.0, 15.0]
    (tmp_path / "corpus" / "fig.pdf").unlink()
    b = Builder(load_record(rec), cache_dir=tmp_path / "c2").build()
    assert b.figures["fig1_blue_2"]["from_saved"] is True
    assert b.figures["fig1_blue"]["second_reading"] == with_pdf["figures"]["fig1_blue"]["second_reading"]
    assert len(b.figures["fig1_blue"]["second_reading"]["points"]) == 4


@needs_poppler
def test_readings_are_saved_without_a_build_once_a_job_has_made_them(tmp_path):
    """`read_and_save` reads every figure of one record from its page, second readings included, and writes readings.json, running none of the record's models; it reports whether the file changed."""
    from boxgraph.engine import read_and_save

    rec = _read_twice(tmp_path)
    assert read_and_save(load_record(rec), cache_dir=tmp_path / "c") is True
    saved = json.loads((rec / "readings.json").read_text())
    assert sorted(saved) == ["fig1_blue", "fig1_blue_2"] and all(saved[k]["recipe"] for k in saved)
    assert not list((tmp_path / "c").glob("*.json"))  # no model was run
    assert read_and_save(load_record(rec), cache_dir=tmp_path / "c") is False
    built = tmp_path / "built"
    shutil.copytree(tmp_path, built, ignore=shutil.ignore_patterns("c", "built", "readings.json"))
    build_synthesis(built / "records", cache_dir=built / "c", save_readings=True)
    assert json.loads((built / "records" / "toy" / "readings.json").read_text()) == saved  # what a build saves

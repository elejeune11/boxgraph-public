"""Fetching sources into the local, never committed corpus folder, checked against the digests records pin."""

import hashlib
import json
import shutil
import zipfile
from pathlib import Path

import yaml
from test_figures import FX, make_paper, needs_poppler, reading

from boxgraph.cli import main
from boxgraph.engine import Builder
from boxgraph.fetch import LocalStore, fetch, reading_queue
from boxgraph.sources import tree_digest
from boxgraph.store import load_record
from boxgraph.validate import validate


def _paper(tmp_path: Path, requests=None):
    """A toy record with a figure reading whose PDF sits in a store, not under the project."""
    root = tmp_path / "project"
    cal = make_paper(root)
    store = tmp_path / "store" / "papers"
    store.mkdir(parents=True)
    pdf = store / "fig.pdf"
    shutil.move(root / "corpus" / "fig.pdf", pdf)
    rec = root / "records" / "toy"
    shutil.copytree(FX / "toy", rec)
    src = yaml.safe_load((rec / "source.yaml").read_text())
    src["file"] = "corpus/fig.pdf"
    (rec / "source.yaml").write_text(yaml.safe_dump(src))
    (rec / "ingest.json").write_text(json.dumps({"file": "fig.pdf", "sha256": hashlib.sha256(pdf.read_bytes()).hexdigest()}))
    (rec / "figures.yaml").write_text(yaml.safe_dump([reading("fig1_blue", "#0000ff", cal)]))
    data = yaml.safe_load((rec / "data.yaml").read_text())
    data.append({"id": "t_fig", "quantity": "lifetime", "unit": "s", "origin": "predicted", "figure": "fig1_blue",
                 "citation": {"page": 1, "where": "Fig. 1", "none": "a figure; it has no text to quote"}})
    (rec / "data.yaml").write_text(yaml.safe_dump(data, sort_keys=False))
    if requests is not None:
        (rec / "reading_requests.yaml").write_text(yaml.safe_dump(requests))
    return root, rec, pdf


@needs_poppler
def test_a_record_whose_source_is_absent_fetches_it_by_digest_and_reads_its_figure(tmp_path):
    """A record whose paper is not under the project gets it from a store, checked against the digest the record pins, and its figure is then read."""
    root, rec, pdf = _paper(tmp_path)
    assert Builder(load_record(rec)).build().figures["fig1_blue"].get("unavailable")
    (row,) = fetch(root / "records", LocalStore(tmp_path / "store"), root=root)
    assert row["status"] == "fetched" and (root / "corpus" / "fig.pdf").read_bytes() == pdf.read_bytes()
    fig = Builder(load_record(rec)).build().figures["fig1_blue"]
    assert not fig["errors"] and len(fig["readings"]) == 4 and all(r["found"] for r in fig["readings"])
    assert fetch(root / "records", LocalStore(tmp_path / "store"), root=root)[0]["status"] == "present"


@needs_poppler
def test_a_digest_mismatch_stops_the_fetch_and_the_read(tmp_path, capsys):
    """A file of the right name whose bytes are not the ones the record pins is not put in place, the command fails, and a wrong file already in place is not read."""
    root, rec, pdf = _paper(tmp_path)
    good = pdf.read_bytes()
    pdf.write_bytes(good + b"\n% another printing\n")
    (row,) = fetch(root / "records", LocalStore(tmp_path / "store"), root=root)
    assert row["status"] == "mismatch" and not (root / "corpus" / "fig.pdf").exists()
    assert main(["fetch", str(root / "records"), "--from", str(tmp_path / "store"), "--root", str(root)]) == 1
    assert "mismatch" in capsys.readouterr().out
    shutil.copy(pdf, root / "corpus" / "fig.pdf")  # put there by hand: the build still refuses to read it
    fig = Builder(load_record(rec)).build().figures["fig1_blue"]
    assert fig.get("unavailable") and fig["readings"] == [] and any("digest" in n for n in fig["notes"])
    assert any("fig1_blue" in w and "digest" in w for w in validate(load_record(rec), run=False).warnings)


def test_released_code_is_fetched_from_an_archive_by_the_digest_of_its_tree(tmp_path):
    """A code or data folder is found inside an archive of the store by the digest of its contents, at the archive's root or in a folder of it; an archive entry that would leave the folder is refused."""
    root = tmp_path / "project"
    rec = root / "records" / "toy"
    shutil.copytree(FX / "toy", rec)
    code = tmp_path / "made" / "release-1.0"
    (code / "src").mkdir(parents=True)
    (code / "src" / "model.txt").write_text("k = 1\n")
    (code / "README").write_text("a release\n")
    src = yaml.safe_load((rec / "source.yaml").read_text())
    src.update(kind="software", file="corpus/code/toy", version=tree_digest(code), licence="MIT", language="python")
    (rec / "source.yaml").write_text(yaml.safe_dump(src))
    (tmp_path / "store").mkdir()
    with zipfile.ZipFile(tmp_path / "store" / "toy.zip", "w") as z:
        for f in sorted(code.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(code.parent).as_posix())
        z.writestr("../escape.txt", "no")
    (row,) = fetch(root / "records", LocalStore(tmp_path / "store"), root=root)
    assert row["status"] == "fetched" and tree_digest(root / "corpus" / "code" / "toy") == src["version"]
    assert not (tmp_path / "escape.txt").exists() and not list(root.rglob("escape.txt"))


@needs_poppler
def test_a_queued_figure_reading_waits_for_its_page_and_is_done_once_read(tmp_path):
    """A reading request (figure, region, what to read) is listed as waiting while the source is absent, as ready once it is fetched, and as done once a reading of that id exists."""
    req = [{"id": "fig1_red", "page": 1, "where": "Fig. 1", "what": "the red curve", "region": [0, 0, 500, 300],
            "why": "the second model's prediction was never read"}]
    root, rec, _ = _paper(tmp_path, req)
    assert validate(load_record(rec), run=False).errors == []
    (q,) = reading_queue(root / "records")
    assert (q["record"], q["id"], q["state"], q["what"]) == ("toy", "fig1_red", "waiting for its source", "the red curve")
    fetch(root / "records", LocalStore(tmp_path / "store"), root=root)
    assert reading_queue(root / "records")[0]["state"] == "ready"
    figs = yaml.safe_load((rec / "figures.yaml").read_text())
    figs.append({**figs[0], "id": "fig1_red", "color": "#ff0000", "what": "the red curve"})
    (rec / "figures.yaml").write_text(yaml.safe_dump(figs))
    assert reading_queue(root / "records")[0]["state"] == "done"


def test_a_reading_request_must_be_on_the_sources_pages_and_name_a_real_first_reading(tmp_path):
    """A request for a page outside the source, or for a second reading of a reading the record does not have, is an error."""
    rec = tmp_path / "records" / "toy"
    shutil.copytree(FX / "toy", rec)
    src = yaml.safe_load((rec / "source.yaml").read_text())
    src["page_range"] = [1, 3]
    (rec / "source.yaml").write_text(yaml.safe_dump(src))
    (rec / "reading_requests.yaml").write_text(yaml.safe_dump([
        {"id": "r1", "page": 99, "where": "Fig. 9", "what": "points"},
        {"id": "r2", "page": 1, "where": "Fig. 1", "what": "the curve again", "second_of": "nothing"}]))
    errors = validate(load_record(rec), run=False).errors
    assert any("r1" in e and "page 99" in e for e in errors) and any("r2" in e and "nothing" in e for e in errors)


@needs_poppler
def test_the_pipeline_runs_a_queued_reading_only_once_its_page_is_there(tmp_path, monkeypatch):
    """A reading request becomes an agent job only when its source is in place; a second reading's job is told to read the same positions without consulting the first, and its gate needs the new reading."""
    import pipeline.run_papers as rp

    req = [{"id": "fig1_blue_2", "page": 1, "where": "Fig. 1", "what": "the blue curve, again", "second_of": "fig1_blue"}]
    root, rec, _ = _paper(tmp_path, req)
    (root / "papers.yaml").write_text(yaml.safe_dump([{"id": "toy", "file": "corpus/fig.pdf", "pages": [1, 1]}]))
    for name, value in (("ROOT", root), ("PAPERS", root / "papers.yaml"), ("LEDGER", root / "completed.yaml"), ("RECORDS", "records")):
        monkeypatch.setattr(rp, name, value)
    assert rp.reading_jobs("m", 5) == []
    fetch(root / "records", LocalStore(tmp_path / "store"), root=root)
    (j,) = rp.reading_jobs("m", 5)
    assert j.id == "reading:toy+fig1_blue_2" and j.locks == ["toy"] and j.budget_usd == 5
    assert "second_of: fig1_blue" in j.prompt and "2, 5, 10, 15" in j.prompt and "Do not open" in j.prompt
    assert "fig1_blue_2" in j.validate[-1] and "boxgraph validate" in j.validate[-1]
    assert rp.select({"reading": [j]}, ["reading"], ["toy"]) == [j] and rp.select({"reading": [j]}, ["reading"], ["fig1_blue_2"]) == []

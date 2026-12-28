"""Shared code of a corpus (DECISIONS, Shared code of a corpus): modules in `corpora/<name>/shared/`, beside
the records folder, that every record's model code may import, so one definition serves the corpus.

The fixture `shared_corpus` is a corpus of one record whose model takes its time average from the
corpus's shared module `traces`."""

import shutil
from pathlib import Path

from boxgraph.engine import Builder
from boxgraph.store import load_record
from boxgraph.validate import validate_path

CORPUS = Path(__file__).parent / "fixtures" / "shared_corpus"


def _copy(tmp_path: Path) -> Path:
    dst = tmp_path / "corpus"
    shutil.copytree(CORPUS, dst, ignore=shutil.ignore_patterns("__pycache__"))
    return dst


def test_a_model_may_import_its_corpus_shared_code(tmp_path):
    """A model imports a module from its corpus's shared folder, and its result is judged as usual."""
    root = _copy(tmp_path)
    b = Builder(load_record(root / "records" / "sharedrec"), cache_dir=tmp_path / "c").build()
    assert b.runs["run_mean"].ok, b.runs["run_mean"].error
    assert b.comparisons["cmp_mean"].verdict == "reproduced"


def test_changing_shared_code_runs_the_model_again(tmp_path):
    """The shared code a model imports is part of its cache key: a change to it is run, not served from the cache."""
    root = _copy(tmp_path)
    rec = root / "records" / "sharedrec"
    Builder(load_record(rec), cache_dir=tmp_path / "c").build()
    lib = root / "shared" / "traces.py"
    lib.write_text(lib.read_text().replace("return area / (x[-1] - x[0])", "return 2 * area / (x[-1] - x[0])"))
    b = Builder(load_record(rec), cache_dir=tmp_path / "c").build()
    assert b.comparisons["cmp_mean"].verdict == "not reproduced"


def _runs_of(root: Path, cache: Path, monkeypatch) -> list[str]:
    """The models a build of the fixture runs rather than takes from the cache."""
    import boxgraph.engine as E

    ran, real = [], E._run_calls
    monkeypatch.setattr(E, "_CACHE", {})
    monkeypatch.setattr(E, "_run_calls", lambda req, calls, timeout, mp: ran.append(mp.parent.name) or real(req, calls, timeout, mp))
    Builder(load_record(root / "records" / "sharedrec"), cache_dir=cache).build()
    monkeypatch.setattr(E, "_run_calls", real)
    return ran


def test_a_shared_module_a_model_does_not_import_leaves_its_results(tmp_path, monkeypatch):
    """A shared module no code of the model imports, new or changed, runs nothing again."""
    root = _copy(tmp_path)
    assert _runs_of(root, tmp_path / "c", monkeypatch)
    (root / "shared" / "other.py").write_text("X = 1\n")
    assert not _runs_of(root, tmp_path / "c", monkeypatch)
    (root / "shared" / "other.py").write_text("X = 2\n")
    assert not _runs_of(root, tmp_path / "c", monkeypatch)


def test_shared_code_reached_through_shared_code_counts(tmp_path, monkeypatch):
    """A shared module imported by the shared module a model imports is part of the model's cache key."""
    root = _copy(tmp_path)
    lib = root / "shared" / "traces.py"
    lib.write_text("from other import X  # noqa: F401\n" + lib.read_text())
    (root / "shared" / "other.py").write_text("X = 1\n")
    _runs_of(root, tmp_path / "c", monkeypatch)
    (root / "shared" / "other.py").write_text("X = 2\n")
    assert _runs_of(root, tmp_path / "c", monkeypatch)


def test_code_that_imports_by_a_computed_name_counts_all_shared_code(tmp_path, monkeypatch):
    """Where a model imports modules by a computed name, any change to the shared code runs it again."""
    root = _copy(tmp_path)
    code = root / "records" / "sharedrec" / "models" / "trace_mean" / "model.py"
    code.write_text(code.read_text() + "\n\nimport importlib\n_M = importlib.import_module('ma' + 'th')\n")
    (root / "shared" / "other.py").write_text("X = 1\n")
    _runs_of(root, tmp_path / "c", monkeypatch)
    (root / "shared" / "other.py").write_text("X = 2\n")
    assert _runs_of(root, tmp_path / "c", monkeypatch)


def test_shared_code_is_part_of_the_record_digest(tmp_path):
    """A record's digest covers its corpus's shared code, so a build that keys on it sees the change."""
    root = _copy(tmp_path)
    rec = root / "records" / "sharedrec"
    d0 = load_record(rec).digest()
    (root / "shared" / "traces.py").write_text((root / "shared" / "traces.py").read_text() + "\n# changed\n")
    assert load_record(rec).digest() != d0


def test_a_record_of_a_corpus_with_shared_code_is_sound(tmp_path):
    """A record whose model uses shared code validates like any other."""
    root = _copy(tmp_path)
    rep = validate_path(root / "records" / "sharedrec")
    assert not rep.errors, rep.errors

"""Work inside one record spread over the build's workers, under one cap on model processes."""

import json
import shutil
import threading
import time
from pathlib import Path

import yaml

from boxgraph import engine as E
from boxgraph import monitor as M
from boxgraph.engine import Builder
from boxgraph.store import load_record

FX = Path(__file__).parent / "fixtures"

SLOW = "import time\n\n\ndef run(inputs, settings):\n    time.sleep(1.0)\n    return {'t': 2.0 * inputs['F']}\n"


def _toy(tmp_path, code=None):
    d = tmp_path / "toy"
    shutil.copytree(FX / "toy", d)
    if code:
        (d / "models" / "decay" / "model.py").write_text(code)
    return d


def _build(d, cache, workers):
    with M.use(M.Monitor(workers=workers)):
        t = time.monotonic()
        b = Builder(load_record(d), cache_dir=cache).build()
        return b, time.monotonic() - t


def test_a_runs_calls_are_spread_over_the_workers_and_give_the_same_result(tmp_path):
    """A run of several model calls (a sweep) is made by several runner processes when the build has workers, in less time, with the same values under the same cache key."""
    d = _toy(tmp_path, SLOW)
    one, t1 = _build(d, tmp_path / "c1", 1)
    four, t4 = _build(d, tmp_path / "c4", 4)
    assert json.dumps(one.to_json(), sort_keys=True, default=str) == json.dumps(four.to_json(), sort_keys=True, default=str)
    assert sorted(p.name for p in (tmp_path / "c1").glob("*.json")) == sorted(p.name for p in (tmp_path / "c4").glob("*.json"))
    n = len(yaml.safe_load((d / "data.yaml").read_text()))  # the sweep has several points: a few seconds on one worker
    assert n and t4 < 0.75 * t1


def test_no_more_model_processes_than_workers_run_at_once(tmp_path, monkeypatch):
    """However the work is nested, the number of runner processes alive at one time never exceeds the build's workers."""
    live, peak, lock = [0], [0], threading.Lock()
    real = E.subprocess.Popen

    class Counted(real):
        def __init__(self, *a, **kw):
            with lock:
                live[0] += 1
                peak[0] = max(peak[0], live[0])
            super().__init__(*a, **kw)

        def communicate(self, *a, **kw):
            out = super().communicate(*a, **kw)
            with lock:
                live[0] -= 1
            return out

    E.sandbox_available()  # its own one-off process is not a model run
    monkeypatch.setattr(E.subprocess, "Popen", Counted)
    from boxgraph.synthesis import build_synthesis

    root = tmp_path / "records"
    shutil.copytree(FX / "toy", root / "toy")
    shutil.copytree(FX / "toy2", root / "toy2")
    (root / "toy" / "models" / "decay" / "model.py").write_text(SLOW.replace("1.0", "0.3"))
    with M.use(M.Monitor(workers=2)):
        build_synthesis(root, cache_dir=tmp_path / "c", workers=2)
    assert 1 < peak[0] <= 2


def test_a_failing_call_fails_the_run_whichever_process_made_it(tmp_path):
    """When one of a run's calls raises, the run fails with that error, as it does on one worker."""
    code = "def run(inputs, settings):\n    if inputs['F'] > 3:\n        raise ValueError('too hard')\n    return {'t': 1.0}\n"
    d = _toy(tmp_path, code)
    b, _ = _build(d, tmp_path / "c", 4)
    assert not b.runs["run_curve"].ok and "too hard" in b.runs["run_curve"].error


def test_a_records_figures_are_read_by_several_workers_and_give_the_same_readings(tmp_path, monkeypatch):
    """A record's figures are read from their pages on as many threads as the build has workers, never more, and the readings are those one worker gives."""
    import pytest
    from test_figures import make_paper, reading

    from boxgraph import figures as FG

    if shutil.which("pdftoppm") is None:
        pytest.skip("needs poppler")
    cal = make_paper(tmp_path)
    d = tmp_path / "records" / "toy"
    shutil.copytree(FX / "toy", d)
    src = yaml.safe_load((d / "source.yaml").read_text())
    src["file"] = "corpus/fig.pdf"
    (d / "source.yaml").write_text(yaml.safe_dump(src))
    figs = [reading(f"fig1_{c}{i}", h, cal) for i in range(3) for c, h in (("blue", "#0000ff"), ("red", "#ff0000"))]
    (d / "figures.yaml").write_text(yaml.safe_dump(figs))
    live, peak, lock, real = [0], [0], threading.Lock(), FG.apply

    def counted(*a, **kw):
        with lock:
            live[0] += 1
            peak[0] = max(peak[0], live[0])
        try:
            time.sleep(0.2)
            return real(*a, **kw)
        finally:
            with lock:
                live[0] -= 1

    monkeypatch.setattr(FG, "apply", counted)
    one, _ = _build(d, tmp_path / "c1", 1)
    assert peak[0] == 1
    two, _ = _build(d, tmp_path / "c2" / "cache", 2)
    assert peak[0] == 2
    assert sorted(one.figures) == sorted(f["id"] for f in figs) and not one.problems
    assert {k: v["readings"] for k, v in one.figures.items()} == {k: v["readings"] for k, v in two.figures.items()}
    assert sorted(p.name for p in (tmp_path / "c1" / "pages").iterdir()) == sorted(
        p.name for p in (tmp_path / "c2" / "cache" / "pages").iterdir())  # the page cache is keyed by content

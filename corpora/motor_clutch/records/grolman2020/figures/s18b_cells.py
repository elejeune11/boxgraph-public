"""SI Fig. S18b (PDF p. 23): cells per 0.022 mm^3 at 0, 72 and 168 h, three filled bars per time
(black non-binding, red dynamic, blue covalent; caption), black error bars ('mean +/- s.d.').
Read by _bars2.py with the bars found from their fill standing on the axis (9 bars, left to
right); one reading per gel."""
import importlib.util
from pathlib import Path

LABELS = [0, 50, 100, 150, 200, 250, 300, 350]
COL = {"nb": "black", "dyn": "red", "cov": "blue"}
OFF = {"nb": 0, "dyn": 1, "cov": 2}


def read_gel(image, gel):
    spec = importlib.util.spec_from_file_location("grolman2020_bars2", Path(__file__).with_name("_bars2.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    bars = [(3 * k + OFF[gel], t, COL[gel], "black") for k, t in enumerate([0.0, 72.0, 168.0])]
    return mod.read_bars(image, LABELS, bars, pitch_from="fill")

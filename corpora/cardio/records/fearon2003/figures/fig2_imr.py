"""Fig. 2 (PDF p. 3): % change in IMR after disruption of the microcirculation, the black bars, with
their upper error bars, at group 1 (Total Group), 2 (Stenosis Absent), 3 (Stenosis Present).

Read by the shared code in _fig2.py. Tick labels matched: y 0, 50, ..., 300 (bottom to top).
"""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("fearon2003_fig2", Path(__file__).with_name("_fig2.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_series(image, "black")

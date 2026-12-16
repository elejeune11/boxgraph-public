"""Fig. 3(b) (PDF p. 4): the crosses, rectangular compressed sheets, where at least half of a
cross is visible (the cloud hides many more).

Reading by the shared code in _fig3pts.py (see its docstring for the calibration and intervals).
"""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("draux2026__fig3pts", Path(__file__).with_name("_fig3pts.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_markers(image, at, "b", "cross", 0.5)

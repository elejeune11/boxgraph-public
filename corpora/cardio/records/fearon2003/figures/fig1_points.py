"""Fig. 1 (PDF p. 3): IMR (U) against TMR, every marker (one per paired measurement).

Read by the shared code in _fig1.py (calibration from the major ticks, markers as ink blobs opened
free of the regression line and the r/p text, fused blobs split by greedy disk placement).
Tick labels matched: x 0, .2, ..., 2 (left to right); y 0, 10, ..., 70 (bottom to top).
"""
import importlib.util
from pathlib import Path


def _mod():
    spec = importlib.util.spec_from_file_location("fearon2003_fig1", Path(__file__).with_name("_fig1.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _mod().read_points(image)

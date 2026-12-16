"""Suppl. Fig. S2B (PDF p. 25): heart rate (bpm): the individual values at Hyperemia (category 3), one black dot per artery.

Read by the shared code in _suppl.py (greedy disk placement). Tick labels matched: y [50, 75, 100, 125].
"""
import importlib.util
from pathlib import Path


def _mod():
    spec = importlib.util.spec_from_file_location("debruyne2021_suppl", Path(__file__).with_name("_suppl.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _mod().individual(image, [50, 75, 100, 125], 3, "black")

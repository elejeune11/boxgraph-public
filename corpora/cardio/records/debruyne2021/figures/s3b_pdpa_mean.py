"""Suppl. Fig. S3B (PDF p. 26): Pd/Pa: the group means with their error bars, categories 1 Baseline, 2 Rest, 3 Hyperemia.

Read by the shared code in _suppl.py (black uncapped error bars). Tick labels matched: y [0.6, 0.8, 1.0, 1.2] (bottom to top).
"""
import importlib.util
from pathlib import Path


def _mod():
    spec = importlib.util.spec_from_file_location("debruyne2021_suppl", Path(__file__).with_name("_suppl.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _mod().means_black(image, [0.6, 0.8, 1.0, 1.2])

"""Suppl. Fig. S3B (PDF p. 26): Pd/Pa: the individual values at Hyperemia (category 3), one blue dot per artery.

Read by the shared code in _suppl.py (greedy disk placement). Tick labels matched: y [0.6, 0.8, 1.0, 1.2].
"""
import importlib.util
from pathlib import Path


def _mod():
    spec = importlib.util.spec_from_file_location("debruyne2021_suppl", Path(__file__).with_name("_suppl.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _mod().individual(image, [0.6, 0.8, 1.0, 1.2], 3, "blue")

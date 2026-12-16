"""Suppl. Fig. S3A (PDF p. 26): APV (cm/s): the individual values at Hyperemia (category 3), one red dot per artery.

Read by the shared code in _suppl.py (greedy disk placement). Tick labels matched: y [0, 50, 100, 150].
"""
import importlib.util
from pathlib import Path


def _mod():
    spec = importlib.util.spec_from_file_location("debruyne2021_suppl", Path(__file__).with_name("_suppl.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _mod().individual(image, [0, 50, 100, 150], 3, "red")

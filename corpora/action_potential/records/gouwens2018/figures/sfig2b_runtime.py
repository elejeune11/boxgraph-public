"""Supplementary Fig. 2b: run time, ball-and-stick (y) against detailed morphology (x), every point. The method is in _scatter.py beside this file."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_scatter", Path(__file__).with_name("_scatter.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read(image, at, ['0.0', '0.2', '0.4', '0.6', '0.8', '1.0'], ['1.0', '0.8', '0.6', '0.4', '0.2', '0.0'])

"""Appendix 1-figure 7: histogram of CC with parameters from the direct curve fitting (yellow outline); method in _a7.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_a7", Path(__file__).with_name("_a7.py"))
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)


def read(image, at):
    return H.read_series(image, at, "yellow")

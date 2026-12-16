"""Appendix 1-figure 3c: LN temporal filter, ground-truth filter (green line), at f0..f8; method in _filt.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_filt", Path(__file__).with_name("_filt.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_filter(image, at, "green", F.COL3)

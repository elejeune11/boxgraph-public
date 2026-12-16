"""Appendix 1-figure 14c (right): value of the experimental observation (green x) for each of the 15 summary statistics; method in _a14.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_a14", Path(__file__).with_name("_a14.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def read(image, at):
    return P.read_obs(image, at)

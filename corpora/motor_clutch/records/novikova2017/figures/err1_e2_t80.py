"""Erratum Fig. 1 (PDF p. 6): P(x, t = 80), the solid line (direct integration of Eqs. E2), in purple.

Reading by the shared code in _err1.py (see its docstring for the calibration, colours and intervals).
"""
import importlib.util
from pathlib import Path

SPEC = {"curve": "purple"}


def read(image, at):
    spec = importlib.util.spec_from_file_location("novikova2017_err1", Path(__file__).with_name("_err1.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_line(image, at, SPEC)

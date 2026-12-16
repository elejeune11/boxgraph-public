"""Fig. 1(e) (PDF p. 2): the ringed blue circles, circular impacted PET sheet.

Reading by the shared code in _fig1.py (see its docstring for the calibration and intervals).
"""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("draux2026__fig1", Path(__file__).with_name("_fig1.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_e(image, at, 'impacted')

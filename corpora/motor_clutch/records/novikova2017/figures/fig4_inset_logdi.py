"""Fig. 4 inset (PDF p. 4): log(DI) against log t, the black dots (one per t = 10, 20, 30, ...).

Reading by the shared code in _fig4.py (see its docstring for the calibration and the dot detection).
"""
import importlib.util
from pathlib import Path

SPEC = {}


def read(image, at):
    spec = importlib.util.spec_from_file_location("novikova2017_fig4", Path(__file__).with_name("_fig4.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_inset(image, at, SPEC)

"""Fig. 1(d) (PDF p. 2): <x>(t) for d tau_p/dx = 4.5 h/mm, the second curve from the bottom (rank 1).

Reading by the shared code in _fig1d.py (see its docstring for the calibration and intervals).
"""
import importlib.util
from pathlib import Path

SPEC = {"rank": 1}


def read(image, at):
    spec = importlib.util.spec_from_file_location("novikova2017_fig1d", Path(__file__).with_name("_fig1d.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, SPEC)

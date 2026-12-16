"""Fig. 3(a) (PDF p. 4): the solid light-blue theory curve (numerical solution of Eq. 9).

Reading by the shared code in _fig3.py (see its docstring for the calibration and intervals).
"""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("draux2026__fig3", Path(__file__).with_name("_fig3.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_theory(image, at, 'a')

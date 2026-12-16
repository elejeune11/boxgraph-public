"""Fig. 3(b) (PDF p. 4): the light-blue theory line (Eq. 14 with nu = 0.5).

Reading by the shared code in _fig3.py (see its docstring for the calibration and intervals).
"""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("draux2026__fig3", Path(__file__).with_name("_fig3.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_theory(image, at, 'b')

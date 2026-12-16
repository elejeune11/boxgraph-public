"""Fig. 7(a): the right edge of the light blue 'flat' region (the critical growth factor of the FE model), g_f along the row of each mu_f/mu_s. Reading in _shen.py (read_edge)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("shen2024_figs", os.path.join(os.path.dirname(__file__), "_shen.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def read(image, at):
    cal = S.load(image, "7a")
    return S.read_edge(image, cal, at, "flat")

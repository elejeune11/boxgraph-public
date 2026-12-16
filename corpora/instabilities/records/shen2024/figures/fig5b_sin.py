"""Fig. 5(b), r_g = 2.065: the blue square ('Sinusoidal', the local minimum). Reading in _shen.py (fig5_marker)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("shen2024_figs", os.path.join(os.path.dirname(__file__), "_shen.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def read(image, at):
    return S.fig5_marker(image, "5b", "square")

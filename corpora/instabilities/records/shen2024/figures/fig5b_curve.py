"""Fig. 5(b), r_g = 2.065: the black curve g_f(kh_f) (Eq. 16). Reading in _shen.py (fig5_curve)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("shen2024_figs", os.path.join(os.path.dirname(__file__), "_shen.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def read(image, at):
    return S.fig5_curve(image, at, "5b")

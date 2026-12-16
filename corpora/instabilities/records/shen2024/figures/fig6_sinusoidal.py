"""Fig. 6: the solid black curve, 'Analytical (sinusoidal)': the supercritical/subcritical transition
g_s/g_f against mu_f/mu_s (weakly nonlinear analysis). Reading in _shen.py (fig6_line)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("shen2024_figs", os.path.join(os.path.dirname(__file__), "_shen.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def read(image, at):
    return S.fig6_line(image, at, "sinusoidal")

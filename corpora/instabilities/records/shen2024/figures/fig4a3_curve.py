"""Fig. 4(a-3), mu_f/mu_s = 2.5: the solid blue curve (Eq. 16), reciprocal relative wavelength multiplier 1/L_bar_cr against
g_s/g_f. Calibration (grid lines) and line reading are in _shen.py (fig4_curve)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("shen2024_figs", os.path.join(os.path.dirname(__file__), "_shen.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def read(image, at):
    return S.fig4_curve(image, at, "4a3")

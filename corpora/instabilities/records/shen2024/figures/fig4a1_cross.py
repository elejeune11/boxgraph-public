"""Fig. 4(a-1), mu_f/mu_s = 2.5: the red cross (post-buckling stability transition), film strain
against g_s/g_f. Calibration and reading are in _shen.py (fig4_cross)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("shen2024_figs", os.path.join(os.path.dirname(__file__), "_shen.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def read(image, at):
    return S.fig4_cross(image, "4a1")

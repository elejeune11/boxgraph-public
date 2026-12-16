"""Fig. 7(a): the hollow black circles (bifurcation points B1-B4 of the FE equilibrium paths at
mu_f/mu_s = 1.5, 2, 10, 50), each as (mu_f/mu_s, g_f). Reading in _shen.py (read_circles)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("shen2024_figs", os.path.join(os.path.dirname(__file__), "_shen.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def read(image, at):
    cal = S.load(image, "7a")
    return S.read_circles(image, cal, sizes=range(50, 90, 3), t=6, note="FE bifurcation point")

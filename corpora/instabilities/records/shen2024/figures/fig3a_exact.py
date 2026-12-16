"""Fig. 3(a), the solid black curve (exact bifurcation condition, Eq. 16): nominal critical strain
against mu_f/mu_s. The only black line inside the box outside the legend; the FE triangles are
magenta, the asymptotic curves red and blue. Calibration and line reading are in _shen.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("shen2024_figs", os.path.join(os.path.dirname(__file__), "_shen.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def read(image, at):
    cal = S.load(image, "3a")
    m = S.interior(cal, S.colour(image, "black"), exclude=[S.LEGEND_3A])
    return S.read_line(image, cal, at, m, note="solid black curve")

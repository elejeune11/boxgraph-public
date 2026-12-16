"""Fig. 3(b), the solid black curve (exact bifurcation condition, Eq. 16): critical wavelength
L_cr/h_f against mu_f/mu_s. The only black line inside the box (no legend in this panel).
Calibration and line reading are in _shen.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("shen2024_figs", os.path.join(os.path.dirname(__file__), "_shen.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def read(image, at):
    cal = S.load(image, "3b")
    m = S.interior(cal, S.colour(image, "black"))
    return S.read_line(image, cal, at, m, note="solid black curve")

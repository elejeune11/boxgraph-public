"""Fig. 3(b), the blue dashed curve (higher-order approximation, as in the legend of Fig. 3(a)):
critical wavelength L_cr/h_f against mu_f/mu_s. The only blue ink inside the box; read across
the dash gaps by a local quadratic fit. Near mu_f/mu_s = 1 it is almost vertical, and the
interval grows with its slope. Calibration and line reading are in _shen.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("shen2024_figs", os.path.join(os.path.dirname(__file__), "_shen.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def read(image, at):
    cal = S.load(image, "3b")
    m = S.interior(cal, S.colour(image, "blue"))
    return S.read_line(image, cal, at, m, window=60, note="blue dashed curve")

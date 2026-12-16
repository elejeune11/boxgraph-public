"""Fig. 3(a), the blue dashed curve ('Higher order approximation' in the legend): nominal critical
strain against mu_f/mu_s. The only blue ink inside the box outside the legend; read across the
dash gaps by a local quadratic fit. Calibration and line reading are in _shen.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("shen2024_figs", os.path.join(os.path.dirname(__file__), "_shen.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def read(image, at):
    cal = S.load(image, "3a")
    m = S.interior(cal, S.colour(image, "blue"), exclude=[S.LEGEND_3A])
    return S.read_line(image, cal, at, m, window=60, note="blue dashed curve")

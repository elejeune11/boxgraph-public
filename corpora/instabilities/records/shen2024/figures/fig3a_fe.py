"""Fig. 3(a), the magenta downward triangles (FE simulation): nominal critical strain against
mu_f/mu_s. Hollow triangles found by outline matching in the magenta ink inside the box,
outside the legend; overlapping triangles are separated by their outline peaks. Calibration
and marker finding are in _shen.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("shen2024_figs", os.path.join(os.path.dirname(__file__), "_shen.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def read(image, at):
    cal = S.load(image, "3a")
    m = S.interior(cal, S.colour(image, "magenta"), margin=None, exclude=[S.LEGEND_3A])
    return S.read_markers(image, cal, m, "tri_down", sizes=range(48, 96, 4), t=5,
                          note="magenta FE triangle")

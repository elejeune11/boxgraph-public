"""Fig. 3(b), the magenta downward triangles (FE simulation): critical wavelength L_cr/h_f against
mu_f/mu_s. Hollow triangles found by outline matching in the magenta ink; overlapping ones are
separated by their outline peaks. Calibration and marker finding are in _shen.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("shen2024_figs", os.path.join(os.path.dirname(__file__), "_shen.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def read(image, at):
    cal = S.load(image, "3b")
    m = S.interior(cal, S.colour(image, "magenta"), margin=None)
    # two triangles are crossed by both the black and the blue curve, which hide part of their
    # outline: the match threshold is lowered to 0.6 (no other magenta ink in this panel)
    return S.read_markers(image, cal, m, "tri_down", sizes=range(48, 96, 4), t=5, thr=0.6,
                          note="magenta FE triangle")

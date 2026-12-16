"""Fig. 12, curve alpha: the crosses (current 0.63 msec after a single step V1), against V1."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig12", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig12.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)
H = F.H

SEEDS = [(730, 1148), (1053, 792), (2389, 675)]


def read(image, at):
    fr, cal = F.setup(image)
    sc = H.diag_score(fr, 14)
    out = []
    for s in SEEDS:
        c, r, q = H.refine_cross(sc, s, 14)
        out.append(H.point(cal, c, r, 4.0, "cross, diagonal score %.2f" % q))
    return H.finish(fr, out)

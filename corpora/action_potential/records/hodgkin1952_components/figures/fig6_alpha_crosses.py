"""Fig. 6, curve alpha: the crosses (peak inward current I1 against V1)."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig6", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig6.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)
H = F.H

SEEDS = [(658, 1875), (834, 1377), (1004, 871), (1170, 572), (1383, 845), (1529, 1414),
         (1633, 1758), (1742, 1842), (1798, 1842), (2341, 1825)]


def read(image, at):
    fr, cal = F.setup(image)
    sc = H.diag_score(fr, 16)
    out = []
    for s in SEEDS:
        c, r, q = H.refine_cross(sc, s, 14)
        out.append(H.point(cal, c, r, 4.0, "cross, diagonal score %.2f" % q))
    return H.finish(fr, out)

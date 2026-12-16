"""Fig. 7, the crosses: instantaneous currents in choline sea water (numbered 1-15 in the
order measured; 11 and 15 coincide), against V."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig7", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig7.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)
H = F.H

# (label, seed): in order of V
SEEDS = [("10", (225, 2387)), ("9", (327, 2265)), ("unnumbered", (447, 2200)), ("8", (556, 2140)),
         ("7", (669, 2054)), ("6", (775, 1966)), ("5", (881, 1922)), ("4", (994, 1844)), ("3", (1097, 1765)),
         ("2", (1202, 1712)), ("1", (1312, 1656)), ("11, 15", (1312, 1846)), ("12", (1425, 1846)),
         ("13", (1527, 1846)), ("14", (1637, 1844))]


def read(image, at):
    fr, cal = F.setup(image)
    sc = H.diag_score(fr, 10, width=3)
    out = []
    for lab, s in SEEDS:
        c, r, q = H.refine_cross(sc, s, 12)
        out.append(H.point(cal, c, r, 3.0, "cross %s, diagonal score %.2f" % (lab, q)))
    return H.finish(fr, out)

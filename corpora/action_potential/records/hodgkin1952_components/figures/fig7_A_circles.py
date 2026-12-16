"""Fig. 7, line A: the hollow circles (instantaneous currents in sea water), against V."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig7", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig7.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)
H = F.H

SEEDS = [(197, 2228), (297, 2100), (416, 1906), (515, 1746), (635, 1535), (741, 1402), (850, 1165),
         (956, 1015), (1069, 800), (1172, 610), (1281, 539), (1278, 479), (1390, 350), (1494, 179), (1606, 59)]


def read(image, at):
    fr, cal = F.setup(image)
    out = []
    for s in SEEDS:
        got = H.refine_circle(fr, s, 24, 12, 30)
        if got is None:
            out.append(H.point(cal, s[0], s[1], 12.0, "no white hole found (circle cut by lines); seed position, widened"))
            continue
        c, r, d = got
        out.append(H.point(cal, c, r, 2.5, "open circle, %.0f px across" % d))
    return H.finish(fr, out)

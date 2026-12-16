"""Fig. 12, line A: the hollow circles (scaled currents; where a dot lies inside, the
observed and scaled currents coincide), against V2."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig12", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig12.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)
H = F.H

SEEDS = [(399, 1814), (730, 1471), (1063, 1137), (1395, 836), (1482, 765), (1571, 693), (1650, 625), (1724, 572)]


def read(image, at):
    fr, cal = F.setup(image)
    out = []
    for s in SEEDS:
        got = H.refine_circle(fr, s, 30, 18, 40)
        if got is None:
            # the white ring is closed off by line A: take the dot drawn inside the circle
            dot = H.refine_dot(fr, s, 16, 9)
            out.append(H.point(cal, dot[0], dot[1], 6.0, "circle cut by line A; centre from the dot inside it"))
            continue
        c, r, d = got
        out.append(H.point(cal, c, r, 3.0, "open circle, %.0f px across" % d))
    return H.finish(fr, out)

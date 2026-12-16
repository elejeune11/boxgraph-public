"""Fig. 6, line A: the filled dots (observed instantaneous currents)."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig6", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig6.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)
H = F.H

SEEDS = [(1163, 1598), (1508, 1316), (1681, 1153), (1848, 1002), (2190, 716)]


def read(image, at):
    fr, cal = F.setup(image)
    out = []
    for s in SEEDS:
        got = H.refine_dot(fr, s, 30, 11)
        if got is None:
            out.append({"x": float(H.to_value(cal, *s)[0]), "y": None, "note": "no filled dot found here"})
            continue
        c, r = got
        out.append(H.point(cal, c, r, 4.0, "filled dot"))
    return H.finish(fr, out)

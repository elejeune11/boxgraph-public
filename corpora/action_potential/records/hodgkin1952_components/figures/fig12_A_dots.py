"""Fig. 12, line A: the filled dots standing apart from the circles (observed currents), against V2.
The dots drawn inside circles are read with the circles (fig12_A_circles)."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig12", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig12.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)
H = F.H

SEEDS = [(399, 1767), (399, 1867), (399, 1896), (730, 1511), (1063, 1174)]


def read(image, at):
    fr, cal = F.setup(image)
    out = []
    for s in SEEDS:
        got = H.refine_dot(fr, s, 16, 9)
        if got is None:
            out.append({"x": float(H.to_value(cal, *s)[0]), "y": None, "note": "no filled dot found here"})
            continue
        c, r = got
        out.append(H.point(cal, c, r, 4.0, "filled dot"))
    return H.finish(fr, out)

"""Fig. 6, line A: the hollow circles (observed currents scaled to equal end-of-first-step current)."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig6", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig6.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)
H = F.H

SEEDS = [(1168, 1576), (1508, 1290), (1678, 1197), (1852, 1024), (2189, 662)]


def read(image, at):
    fr, cal = F.setup(image)
    out = []
    for s in SEEDS:
        got = H.refine_circle(fr, s, 30, 18, 34)
        if got is None:
            out.append({"x": float(H.to_value(cal, *s)[0]), "y": None,
                        "note": "no open circle found here (hidden by the dot and the curves at V2 = V1)"})
            continue
        c, r, d = got
        if d < 18:  # only part of the hole is white: the circle sits on a dot and two curves
            out.append(H.point(cal, c, r, 12.0, "open circle partly filled by the dot and curves at V2 = V1; "
                                                 "centre from a %.0f px hole, widened" % d))
        else:
            out.append(H.point(cal, c, r, 3.0, "open circle, %.0f px across" % d))
    return H.finish(fr, out)

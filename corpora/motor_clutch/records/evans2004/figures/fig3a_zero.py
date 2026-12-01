"""Fig. 3A (PDF p. 4): solid green truncated wedges, the most frequent forces that stayed at zero
under slow steady ramps. The wedges point down at the axis; each is read at its lower edge.

Reads with the shared code in _points.py (pinned by its hash). The tick positions given with
the printed labels only set each tick's search window; the ticks are found in the image.
"""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_points.py")
SHARED_SHA256 = "1b14ad2403a477104f3516c2d446bd40369da5b7553ccfd815d073e31e2f1d9b"


def _shared():
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_points.py changed; update SHARED_SHA256 here after checking this reading")
    spec = importlib.util.spec_from_file_location("evans_points", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

X_MARKS = [(672, 10), (1130, 1000), (1590, 100000)]  # labels 10^1, 10^3, 10^5 (log axis)
Y_MARKS = [(1228, 50), (762, 100), (305, 150)]


def _cal(P, image):
    return P.calibrate(image, X_MARKS, Y_MARKS, "log10", "linear")


def read(image, at):
    P = _shared()
    cal = _cal(P, image)
    out = []
    for r0, r1, c0, c1 in sorted(P.solid_markers(P.colour_mask(image, "green"), 9, 300), key=lambda b: b[2]):
        xc, rb = (c0 + c1 - 1) / 2.0, r1 - 1.0
        err = 4.0 + cal["mis_y"]  # the wedge's edge meets the axis line (8 px thick)
        lo, hi = sorted([cal["y"].to_value(rb + err), cal["y"].to_value(rb - err)])
        out.append({"x": cal["x"].to_value(xc), "y": cal["y"].to_value(rb), "lo": lo, "hi": hi,
                    "px": [xc, rb], "px_lo": rb - err, "px_hi": rb + err,
                    "note": f"green wedge {c1 - c0} px wide; its lower edge (the wedge may span two ramps)"})
    return out

"""Fig. 4(a), solid black 'speed (xi*=1)': <v*>/max[<v*>] against log10 k+* (F_D* = 10,
N = 25), simulation.

x: the frame edges, labelled "-4" (left) and "4" (right), and those inward ticks of the
bottom edge that fall on the labels "-2", "0", "2" between them; a log10 axis. y: the bottom frame, labelled
"0", and the regular inward ticks of the left edge above it, every 0.2. Curve pixels are
near-black (grey < 60, unsaturated): the solid black line; the dotted power curves are light
grey and the xi* = 0.05 curves red, so both are left out. The legend box at the top right is
found as the lowest long dark horizontal line in the upper half of the box; under it only
rows below that line are searched. In a +-4 column window the lowest near-black group above
the bottom ticks is the curve."""
import importlib.util
import os

import numpy as np

_spec = importlib.util.spec_from_file_location("sabass2010_axes", os.path.join(os.path.dirname(__file__), "_axes.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)


def setup(img):
    fr = A.frame(img)
    xm = A.major(A.ticks(img, fr, "bottom"), fr["left"], fr["right"], -4.0, 4.0, 2.0)
    xax = A.Axis([(fr["left"], -4.0)] + xm + [(fr["right"], 4.0)], "log10")
    yt = sorted(A.regular(A.interior(A.ticks(img, fr, "left"), fr, "top", "bottom"), n_min=3), reverse=True)
    yax = A.Axis([(fr["bottom"], 0.0)] + [(p, 0.2 * (k + 1)) for k, p in enumerate(yt)])
    return fr, xax, yax


def legend(img, fr):
    """(bottom row, first column, last column) of the legend box."""
    d = A.gray(img) < 60
    W = fr["right_in"] - fr["left_in"]
    mid = int((fr["top"] + fr["bottom"]) / 2)
    best = None
    for r in range(fr["top_in"] + 2, mid):
        for a, b in A._runs(d[r, fr["left_in"]:fr["right_in"]]):
            if b - a + 1 >= 0.25 * W:
                best = (r, fr["left_in"] + a, fr["left_in"] + b)
    return best


def read(image, at):
    fr, xax, yax = setup(image)
    m = (A.gray(image) < 60) & (A.sat(image) < 40)
    lg = legend(image, fr)
    out = []
    for x in at:
        c = xax.pixel(x)
        r0 = fr["top_in"] + 3
        if lg and lg[1] - 5 <= c <= lg[2] + 5:
            r0 = lg[0] + 2
        gs = [g for g in A.window_groups(m, int(round(c)), 4, r0, fr["bottom_in"] - 3) if len(g) >= 3]
        if not gs:
            out.append({"x": x, "y": None, "note": "no near-black pixels in the window"})
            continue
        out.append(A.group_reading(xax, yax, x, c, gs[-1], f"lowest of {len(gs)} near-black groups"))
    return out

"""Fig. 11 (PDF p. 16), four panels rendered at 900 dpi; the calibration of each panel.

Upper left, BVP (z, x) characteristics: the z axis is the long vertical line, the x axis the
long horizontal line; z ticks are the stubs left of the z axis, matched to 2, -1 (unlabelled,
midway between the labelled 0 and -2) and -2, with the x axis row as z = 0; x ticks are the
stubs below the x axis, matched to -1 (unlabelled), 1 (unlabelled) and 2, with the z axis
column as x = 0.
Upper right, x-clamp: z ticks left of the z axis matched to -1, -2 (labelled) and -3 (the
bracket end; ticks and labels 2, 0, -2 show the spacing) with the t axis as z = 0; t ticks
below the t axis matched to 2, 4, 6, 8, 10 with the z axis column as t = 0 (labels 0 and 10;
the ticks between are evenly spaced).
Lower left, HH (I, V): I ticks left of the I axis matched to 4, 2, -2, -4 (labels 4 and -4),
with the V axis row as I = 0; V ticks below the V axis matched to -100 (labelled) and -50
(the unlabelled tick midway to 0), with the I axis column as V = 0.
Lower right, V-clamp: I ticks left of the I axis matched to 2, -2, -4 (the top bracket, 4, is
not found as a stub); t ticks below the t axis matched to 2, 4, 6, 8, 10.

Curves: the ink minus the two axis lines, followed from a seed (see each reading).
"""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_axes", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_axes.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)


def calibrate(image, vband, hband, yvals, xvals, yside, xside):
    m = A.ink(image)
    H, W = m.shape
    c_l, c_r = A.vline(m, *vband)
    r_t, r_b = A.hline(m, *hband)
    yc = A.stubs_v(m, c_l, c_r, yside, 30, 0, H, clear=60)
    xc = A.stubs_h(m, r_t, r_b, xside, 25, 0, W, clear=50)
    ya, yb, ymis, ych = A.match(yc, yvals, fixed=[((r_t + r_b) / 2.0, 0.0)], descending=True)
    xa, xb, xmis, xch = A.match(xc, xvals, fixed=[((c_l + c_r) / 2.0, 0.0)])
    curve = m.copy()
    curve[:, c_l: c_r + 1] = False
    curve[r_t: r_b + 1, :] = False
    return {"ink": m, "curve": curve, "axis_c": (c_l, c_r), "axis_r": (r_t, r_b),
            "x": (xa, xb, xmis), "y": (ya, yb, ymis), "xticks": xch, "yticks": ych, "cands": (xc, yc)}


def upper_left(image):
    return calibrate(image, (600, 900), (600, 900), [2.0, -1.0, -2.0], [-1.0, 1.0, 2.0], -1, 1)


def upper_right(image):
    return calibrate(image, (200, 500), (550, 850), [-1.0, -2.0, -3.0], [2.0, 4.0, 6.0, 8.0, 10.0], -1, 1)


def lower_left(image):
    return calibrate(image, (1150, 1450), (600, 900), [4.0, 2.0, -2.0, -4.0], [-100.0, -50.0], -1, 1)


def lower_right(image):
    return calibrate(image, (200, 500), (600, 900), [2.0, -2.0, -4.0], [2.0, 4.0, 6.0, 8.0, 10.0], -1, 1)


def x_px(cal, xv):
    xa, xb, _ = cal["x"]
    return (xv - xa) / xb


def read_from_seed(image, at, cal, seed_x, pick, r0, r1, max_gap=30, segments=None):
    """Follow the curve whose top (pick='top') or bottom ink, between rows r0 and r1, in the
    column at x = seed_x is the seed; return its values at `at`. With `segments`, a list of
    (seed_x, pick, r0, r1, x_from, x_to), each x range is read from the path of its own seed
    (used where two curves cross and a single path could not tell which one continues)."""
    if segments is None:
        segments = [(seed_x, pick, r0, r1, -1e9, 1e9)]
    out = {}
    for sx, pk, a, b, x_from, x_to in segments:
        col = int(round(x_px(cal, sx)))
        row = A.seed_run(cal["curve"], col, a, b, pk)
        path = A.follow(cal["curve"], (col + 0.5, row), max_gap=max_gap, blocked=cal["ink"] & ~cal["curve"])
        mine = [v for v in at if x_from <= float(v) <= x_to]
        for v, r in zip(mine, A.read_path(path, cal, mine)):
            out[v] = r
    return [out[v] for v in at if v in out]

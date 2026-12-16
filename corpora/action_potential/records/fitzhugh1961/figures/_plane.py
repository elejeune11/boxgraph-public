"""Calibration of the phase planes of FitzHugh (1961), Figs. 3 and 5 (BVP) and 10 (HH (u, w)),
900 dpi crops.

Everything comes from the image: ink is gray < 128 (the halftone background of the scan is
lighter). The y axis is the long vertical line at the left, the x axis the long horizontal line
at the bottom. y ticks are stubs left of the y axis, matched to the printed labels (BVP: 1, 0,
-1; HH: 0.4, 0.2, 0, -0.2; the lowest at the corner with the x axis); x ticks are stubs below the
x axis matched to the printed labels (BVP: -1, 0, 1, 2; HH: -100, -50, 0), with the y axis column
as the label printed under it (BVP: -2; HH: -150). Both scales are straight-line fits; the
largest misfit widens every interval.
Curves are followed with _axes.follow from a seed found in the image (see each reading).
"""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_axes", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_axes.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)


def calibrate(image, yvals=(1.0, 0.0, -1.0), xvals=(-1.0, 0.0, 1.0, 2.0), x_at_axis=-2.0):
    """yvals: the labels of the y ticks, top to bottom (the lowest is at the axis corner);
    xvals: the labels of the x ticks right of the y axis; x_at_axis: the x label under the y axis.
    When fewer stubs are found than labels (a tick not drawn as a stub, or too faint), the
    stubs are matched to the subset of labels that fits a straight line best."""
    m = A.ink(image)
    H, W = m.shape
    c_l, c_r = A.vline(m, 0, W // 4)
    r_t, r_b = A.hline(m, H // 2, H)
    yc = [r for r in A.stubs_v(m, c_l, c_r, -1, 30, 0, H, clear=None) if r <= r_b + 5]   # not below the x axis
    xc = A.stubs_h(m, r_t, r_b, 1, 40, 0, W, frac=0.8, clear=None)
    # the lowest y tick is at the axis corner; the x axis row stands for it when no stub is found there
    if not any(abs(r - (r_t + r_b) / 2.0) < 15 for r in yc):
        yc = yc + [(r_t + r_b) / 2.0]
    ya, yb, ymis, ych = A.match(yc, list(yvals), descending=True)
    xc = [c for c in xc if c > c_r + 50]
    xa, xb, xmis, xch = A.match(xc, list(xvals), fixed=[((c_l + c_r) / 2.0, x_at_axis)])
    curve = m.copy()
    curve[:, c_l: c_r + 1] = False
    curve[r_t: r_b + 1, :] = False
    return {"ink": m, "curve": curve, "axis_c": (c_l, c_r), "axis_r": (r_t, r_b),
            "x": (xa, xb, xmis), "y": (ya, yb, ymis), "xticks": xch, "yticks": ych}


def row_of(cal, yv):
    ya, yb, _ = cal["y"]
    return (yv - ya) / yb


def col_of(cal, xv):
    xa, xb, _ = cal["x"]
    return (xv - xa) / xb


def read_curve(image, at, seed_x, pick, y_from, y_to, max_gap=30, cal=None, close=0):
    """The curve whose run number `pick` (0 = top) in the column of x = seed_x, between the rows
    of y = y_from (upper) and y = y_to (lower), is the seed; its values at `at`. With `close`,
    ink rows less than `close` px apart in a column are joined first (a curve drawn as a double
    line is read as one, its interval covering both lines)."""
    cal = cal or calibrate(image)
    curve = cal["curve"]
    if close:
        from scipy import ndimage
        curve = ndimage.binary_closing(curve, structure=[[1]] * close)
    col = int(round(col_of(cal, seed_x)))
    r0, r1 = int(row_of(cal, y_from)), int(row_of(cal, y_to))
    row = A.seed_run(curve, col, r0, r1, pick)
    path = A.follow(curve, (col + 0.5, row), max_gap=max_gap, blocked=cal["ink"] & ~cal["curve"])
    return A.read_path(path, cal, at)

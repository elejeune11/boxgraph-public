"""Fig. 12b (PDF p. 18): the line bounding the hatched (bistable) region of the gK, gCa map at I = 0.
The map is a closed frame whose sides carry the printed end labels: gK = 0 (left side) and 20 (right
side), gCa = 0 (bottom) and 20 (top). The ticks are too short to find in this scan, so the frame
is the calibration: the left and right sides are the two columns with the longest vertical ink runs
(one in each half of the crop), the bottom and top the two rows with the longest horizontal runs
(one in each half); each is taken at the centre of its line width. The misfit is taken as half the
line width on each axis.

The region left of and above the boundary is hatched with horizontal lines. In the column of each
gK asked, the runs of ink between gCa 0.3 and 19.5 (so the frame at 20 and the axis are left out) are
listed from the bottom; the boundary is the lowest run lying less than two hatch spacings below a
stack of four runs at the hatch spacing (+-35%), i.e. the thick line closing the hatched stack. The
text inside the map has at most three strokes stacked at that spacing in any column, and the short
ticks above the x axis lie far below the stack, so neither is taken for the boundary. The hatch
spacing is the median gap between runs in the column at gK = 0.5, where only hatching is drawn.
Interval: half the boundary run, plus 1.5 px, plus the calibration misfit, plus the line's slope
times the x misfit."""
import importlib.util
import os

import numpy as np

_spec = importlib.util.spec_from_file_location("_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
_k = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_k)


def _col(cal, c, rows):
    return [(a, b) for a, b in _k.col_runs(cal["ink"], c, rows)]


def _line(ink, axis, lo, hi):
    L, k, _, _ = _k._longest(ink, axis, lo, hi)
    ks = [j for j in range(max(k - 30, lo), min(k + 30, hi))
          if any(b - a > 0.8 * L for a, b in _k._runs(ink[:, j] if axis == 0 else ink[j, :]))]
    return (min(ks) + max(ks)) / 2.0, max(ks) - min(ks) + 1


def calibrate(image):
    ink = _k.ink_mask(image)
    H, W = ink.shape
    left, lw = _line(ink, 0, 0, W // 2)
    right, _ = _line(ink, 0, W // 2, W)
    top, _ = _line(ink, 1, 0, H // 2)
    bottom, _ = _line(ink, 1, H // 2, H)
    xs = 20.0 / (right - left)
    ys = -20.0 / (bottom - top)
    m = lw / 2.0 + 2
    box = (int(left + lw), int(top + lw), int(right - lw), int(bottom - lw))
    return dict(ink=ink, xs=xs, xi=-xs * left, ys=ys, yi=-ys * bottom, xmis=m, ymis=m, lw=lw, box=box)


def read(image, at):
    cal = calibrate(image)
    c0, r0, c1, r1 = cal["box"]
    ra = (19.5 - cal["yi"]) / cal["ys"]
    rb = (0.3 - cal["yi"]) / cal["ys"]
    rows = (int(min(ra, rb)), int(max(ra, rb)) + 1)
    # hatch spacing at gK = 0.5
    ch = int(round((0.5 - cal["xi"]) / cal["xs"]))
    cen = [(a + b - 1) / 2.0 for a, b in _col(cal, ch, rows)]
    sp = float(np.median(np.diff(cen)))

    def boundary(c):
        rr = _col(cal, c, rows)
        cen = [(a + b - 1) / 2.0 for a, b in rr]
        for i in range(len(rr) - 1, 3, -1):  # from the bottom
            gaps = np.diff(cen[i - 4: i + 1])
            if np.all(np.abs(gaps[:-1] - sp) < 0.35 * sp) and gaps[-1] < 2.0 * sp:
                return rr[i]
        return None

    out = []
    for x in at:
        x = float(x)
        col = (x - cal["xi"]) / cal["xs"]
        c = int(round(col))
        if c <= c0 or c >= c1:
            out.append({"x": x, "y": None, "note": "outside the plot box"})
            continue
        r = boundary(c)
        if r is None:
            out.append({"x": x, "y": None, "note": "no hatched stack in this column"})
            continue
        a, b = r
        row = (a + b - 1) / 2.0
        nb = [boundary(kk) for kk in (c - 10, c + 10)]
        slope = abs((nb[1][0] + nb[1][1]) - (nb[0][0] + nb[0][1])) / 40.0 if all(nb) else 0.0
        e = (b - a) / 2.0 + 1.5 + cal["ymis"] + slope * cal["xmis"]
        y = cal["yi"] + cal["ys"] * row
        lo, hi = sorted((cal["yi"] + cal["ys"] * (row + e), cal["yi"] + cal["ys"] * (row - e)))
        out.append({"x": x, "y": float(y), "lo": float(lo), "hi": float(hi), "px": [col, row],
                    "px_lo": row - e, "px_hi": row + e,
                    "note": f"boundary run {b - a} px; hatch spacing {sp:.1f} px; misfit x {cal['xmis']:.1f} px, y {cal['ymis']:.1f} px"})
    return out

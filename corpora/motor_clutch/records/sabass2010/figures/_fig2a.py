"""Fig. 2(a): the three dashed black 'approx.' curves (mean field, k+* = 1, 10, 30, from
the bottom). x: frame left = "0", right = "150", and the two inner ticks on the bottom edge
"50", "100". y: the regular inward ticks on the right edge, the topmost labelled "35", every
5 down, and the bottom frame "0". Curve pixels are dark unsaturated ink (the simulation
markers are blue and are left out); in a window of +-5 columns the ink below the legend
splits into one group per curve, counted from the bottom."""
import importlib.util
import os

import numpy as np

_spec = importlib.util.spec_from_file_location("sabass2010_axes", os.path.join(os.path.dirname(__file__), "_axes.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)


def setup(img):
    fr = A.frame(img)
    xt = A.interior(A.ticks(img, fr, "bottom"), fr, "left", "right")
    xax = A.Axis([(fr["left"], 0.0)] + [(p, 50.0 * (k + 1)) for k, p in enumerate(sorted(xt))] + [(fr["right"], 150.0)])
    yax = A.tick_axis(A.ticks(img, fr, "right"), 35.0, -5.0, extra=[(fr["bottom"], 0.0)])
    return fr, xax, yax


def read_markers(img, k):
    """The simulation markers (blue, saturated) on curve k (0 = lowest): blobs (pieces
    within one pixel of each other joined) of 3-40 px below the legend (centroid below the row of y = 33.5), each assigned to the
    dashed curve whose ink group in a +-5 column window lies nearest its centroid, where
    that window shows three separate groups and the nearest is within 4 px. Merged blobs
    (the dense rise at low speed) are left out. Each point is the blob centroid."""
    from scipy import ndimage
    fr, xax, yax = setup(img)
    blue = (A.sat(img) > 60) & (A.gray(img) < 225)
    inner = np.zeros_like(blue)
    inner[fr["top_in"] + 2:fr["bottom_in"] - 1, fr["left_in"] + 2:fr["right_in"] - 1] = True
    b = blue & inner
    lab, n = ndimage.label(ndimage.binary_dilation(b), structure=np.ones((3, 3)))
    m = A.ink(img)
    top_row = yax.pixel(33.5)
    out = []
    for i in range(1, n + 1):
        rr, cc = np.nonzero((lab == i) & b)
        if not (3 <= len(rr) <= 40) or (cc.max() - cc.min()) > 7 or (rr.max() - rr.min()) > 7:
            continue
        r, c = float(rr.mean()), float(cc.mean())
        if r < top_row:
            continue
        gs = [g for g in A.window_groups(m, int(round(c)), 5, int(top_row), fr["bottom_in"] - 3) if len(g) >= 3]
        if len(gs) != 3:
            continue
        cen = [float(np.mean([q[1] for q in g])) for g in gs][::-1]     # from the bottom
        j = min(range(3), key=lambda q: abs(cen[q] - r))
        if j != k or abs(cen[j] - r) > 4:
            continue
        err = 1.0 + max(yax.misfit, 0.5)
        res = A.result_err(xax, yax, float(xax.value(c)), c, r, err, f"marker blob of {len(rr)} px, centroid")
        out.append(res)
    return sorted(out, key=lambda q: q["x"])


def read_curve(img, at, k):
    fr, xax, yax = setup(img)
    m = A.ink(img)
    out = []
    for x in at:
        c = xax.pixel(x)
        gs = A.window_groups(m, int(round(c)), 5, fr["top_in"] + 3, fr["bottom_in"] - 3)
        gs = [g for g in gs if len(g) >= 3]
        if len(gs) < k + 1:
            out.append({"x": x, "y": None, "note": f"only {len(gs)} ink groups in the window"})
            continue
        grp = gs[-(k + 1)]
        out.append(A.group_reading(xax, yax, x, c, grp, f"group {k} from the bottom of {len(gs)}"))
    return out

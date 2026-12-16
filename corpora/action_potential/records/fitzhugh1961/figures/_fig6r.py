"""Fig. 6, right (PDF p. 13): the phase plane of the (V, m) reduced HH system, 6.3 degC, I = 0,
900 dpi crop. Everything comes from the image.

The scan is a halftone with a light gray background (about 238) and thin lines of gray 100-140,
so ink is gray < 175 here (not < 128 as in the other figures). The m axis is the long vertical
line at the right (it stands at V = 0: the label "0" is printed under it); the V axis is the long
horizontal line at the bottom (m = 0). m: the top stub right of the m axis is labelled 1; the
axis row is m = 0. The other stubs between them are unlabelled; they are used only to report how
evenly the scale runs (they fall at fifths). V: the stubs below the V axis left of the m axis;
the leftmost carries the label -100; the m axis column is V = 0. The unlabelled stubs are again
used only as a check. Both scales are straight lines through the labelled marks; the misfit of
the unlabelled stubs against the scale at round values (fifths of m, 20 mV steps) is reported
and added to every interval.
"""
import importlib.util
import os

import numpy as np

_spec = importlib.util.spec_from_file_location("_axes", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_axes.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)


def ink(image):
    g = image[..., :3].astype(float).mean(axis=2)
    return g < 175


def _stubs(profile, length):
    """Centres of narrow runs (at most 12 px wide) where the ink count reaches 0.75 * length:
    tick stubs, not the wider dashes of the broken lines or curves crossing obliquely."""
    out = []
    for a, b in A.runs(profile > 3):
        if b - a <= 14 and profile[a:b].max() >= 0.75 * length:
            core = [i for i in range(a, b) if profile[i] >= 0.5 * profile[a:b].max()]
            out.append((min(core) + max(core)) / 2.0)
    return out


def calibrate(image):
    m = ink(image)
    H, W = m.shape
    c_l, c_r = A.vline(m, int(W * 0.7), int(W * 0.9))
    r_t, r_b = A.hline(m, int(H * 0.8), H)
    L = 22
    # m ticks: stubs right of the m axis, with nothing on the left of the axis in that row
    right = m[:, c_r + 3: c_r + 3 + L].sum(axis=1)
    left = m[:, c_l - 3 - L: c_l - 3].sum(axis=1)
    right[left > 3] = 0
    right[r_t - 20:] = 0
    yc = _stubs(right, L)
    top = min(yc)
    ax_row = (r_t + r_b) / 2.0
    yb = (1.0 - 0.0) / (top - ax_row)
    ya = -yb * ax_row
    # unlabelled stubs: distance from the nearest fifth
    ymis = max([abs(((ya + yb * r) * 5 - round((ya + yb * r) * 5)) / 5 / yb) for r in yc] + [0.5])
    below = m[r_b + 3: r_b + 3 + L, :].sum(axis=0)
    below[c_l - 20:] = 0
    xc = _stubs(below, L)
    left = min(xc)
    ax_col = (c_l + c_r) / 2.0
    xb = (0.0 - (-100.0)) / (ax_col - left)
    xa = -xb * ax_col
    xmis = max([abs(((xa + xb * c) / 20 - round((xa + xb * c) / 20)) * 20 / xb) for c in xc] + [0.5])
    curve = m.copy()
    curve[:, c_l: c_r + 1] = False
    curve[r_t: r_b + 1, :] = False
    return {"ink": m, "curve": curve, "axis_c": (c_l, c_r), "axis_r": (r_t, r_b),
            "x": (xa, xb, xmis), "y": (ya, yb, ymis), "xticks": xc, "yticks": yc}


def row_of(cal, yv):
    ya, yb, _ = cal["y"]
    return (yv - ya) / yb


def col_of(cal, xv):
    xa, xb, _ = cal["x"]
    return (xv - xa) / xb


def read(image, at, seed_x, pick, y_from, y_to, max_gap=30):
    """The curve whose ink run number `pick` (0 = top) in the column of V = seed_x, between the
    rows of m = y_from (upper) and m = y_to (lower), is the seed; its values at `at`."""
    cal = calibrate(image)
    col = int(round(col_of(cal, seed_x)))
    r0, r1 = int(row_of(cal, y_from)), int(row_of(cal, y_to))
    row = A.seed_run(cal["curve"], col, r0, r1, pick)
    path = A.follow(cal["curve"], (col + 0.5, row), max_gap=max_gap, blocked=cal["ink"] & ~cal["curve"])
    return A.read_path(path, cal, at)


if __name__ == "__main__":
    import sys

    from PIL import Image
    img = np.asarray(Image.open(sys.argv[1]).convert("RGB"))
    cal = calibrate(img)
    print("axis c", cal["axis_c"], "axis r", cal["axis_r"])
    print("x", cal["x"], [round(cal["x"][0] + cal["x"][1] * c, 2) for c in cal["xticks"]])
    print("y", cal["y"], [round(cal["y"][0] + cal["y"][1] * r, 3) for r in cal["yticks"]])

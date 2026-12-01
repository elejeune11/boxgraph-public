"""Fig. 2 reading code shared by its readings.

x axis Phi: major ticks labelled 1000 ... 5000; y axis N: major ticks labelled 200 ... 800.
Curves: grey (gamma = 1) and black (gamma = 0.1), each a solid stable branch above a dashed
unstable one; blue discs with blue error bars are the Gillespie results.
"""
import importlib.util
import os

import numpy as np
from scipy import ndimage

_spec = importlib.util.spec_from_file_location("novikova2013_axes", os.path.join(os.path.dirname(__file__), "_axes.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)

DISC = 36   # marker diameter in px at 500 dpi, roughly; only used to size the opening


def setup(image):
    d = A.dark(image)
    ax = A.axis_lines(d)
    xax, _ = A.calibrate(d, ax, "x", 1000.0, 1000.0)
    yax, _ = A.calibrate(d, ax, "y", 200.0, 200.0)
    return d, ax, xax, yax


def plot_mask(m, ax, margin=25):
    m = m.copy()
    m[ax["xrow"][0] - margin:, :] = False
    m[:, :ax["ycol"][1] + margin] = False
    return m


def _thin(m):
    """Pixels of strokes thinner than 4 px (anti-aliased edges, not the 10 px curves)."""
    return m & ~ndimage.binary_opening(m, structure=np.ones((4, 4), bool))


def stable_branch(image, at, which):
    """The solid upper branch: grey (gamma = 1) or black (gamma = 0.1). It is the top run of
    its ink in a starting column (grey near Phi = 3000; black near Phi = 1200, in a column
    not hidden by a disc), followed by
    `trace`; where a blue disc hides it the centre is interpolated across the gap."""
    d, ax, xax, yax = setup(image)
    b = ndimage.binary_dilation(A.blue(image), iterations=3)
    if which == "grey":
        m = A.mid_gray(image) & ~b
        c0 = int(round(xax.pixel(3000.0)))
    else:
        m = d & ~b
        c0 = int(round(xax.pixel(1200.0)))
    m = plot_mask(m, ax)
    # a starting column where neither branch is hidden by a disc: two thick runs (solid
    # above, dashed below; thin runs are anti-aliased edges of labels)
    for off in range(0, 120, 4):
        for cc in (c0 + off, c0 - off):
            runs = [r for r in A.column_runs(m, cc, 0, ax["xrow"][0]) if r[1] >= 3]
            if len(runs) >= 2:
                break
        if len(runs) >= 2:
            c0 = cc
            break
    r0 = runs[0][0]
    m = m & ~_thin(m)
    path = A.trace(m, c0, r0, ax["ycol"][1] + 25, image.shape[1] - 5, 0, ax["xrow"][0] - 25, max_gap=60)
    lw = A.line_width(m, c0 - 100, c0 + 100, 0, ax["xrow"][0] - 25)
    return [A.point(xax, yax, x, path, lw, f"line {lw:.0f} px") for x in at]


def points(image, which):
    """Blue discs with their error bars. A disc belongs to the black (gamma = 0.1) series when
    black ink touches it, else to the grey series; discs on the axis (N near 0, after
    detachment) and right of the black curve's vertical drop are left out of the black series."""
    d, ax, xax, yax = setup(image)
    bl = A.blue(image)
    disc = A.blobs(bl, DISC)
    pts = A.marker_points(xax, yax, disc, 300)
    black = plot_mask(d, ax)
    black = black & ~_thin(black)
    grey = plot_mask(A.mid_gray(image), ax)
    # the black curve's vertical drop: the column with the longest black vertical run
    colrun = [A._longest_run(black[:, c])[0] if c > ax["ycol"][1] + 30 else 0 for c in range(black.shape[1])]
    c_drop = int(np.argmax(colrun))
    out = []
    for p in pts:
        c, r = p["px"]
        if r > ax["xrow"][0] - DISC:       # on the axis: detached clusters
            continue
        rr0, rr1 = p["_rows"]
        rad = (rr1 - rr0) / 2.0 + 6
        win = (slice(max(0, int(r - rad)), int(r + rad) + 1), slice(max(0, int(c - rad)), int(c + rad) + 1))
        on_black = black[win].any()
        if which == "black" and not (on_black and c < c_drop - DISC):
            continue
        if which == "grey" and (on_black or not grey[win].any()):
            continue
        # the error bar: blue line above and below the disc
        up = A.stem_end(bl, c, rr0 - 1, -1)
        dn = A.stem_end(bl, c, rr1 + 1, +1)
        err = 1.0 + max(yax.misfit, 0.5)
        if up is None or up >= rr0 - 2:
            top, n1 = float(rr0), True
        else:
            top, n1 = float(up), False
        if dn is None or dn <= rr1 + 2:
            bot, n2 = float(rr1 + 1), True
        else:
            bot, n2 = float(dn + 1), False
        hi, lo = yax.value(top), yax.value(bot)
        p["bar_lo"], p["bar_hi"] = lo, hi
        p["bar_lo_outer"], p["bar_hi_outer"] = yax.value(bot + err), yax.value(top - err)
        if n1 or n2:
            p["note"] += "; error bar end within the marker: taken as at most the marker"
        p.pop("_rows", None)
        out.append(p)
    return out

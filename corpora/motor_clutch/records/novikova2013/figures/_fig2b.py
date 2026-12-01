"""Fig. 2 reading code for the dashed unstable branches Nu: grey (gamma = 1) and black (gamma = 0.1).

Axes as in `_fig2.setup` (major ticks 1000 ... 5000 on x, 200 ... 800 on y, found in the image).

The dashes are found in the image: components of grey (or black) ink, with the blue simulation
markers and bars cut out, of the size of one dash (area 480-700 px at 500 dpi, both sides of
the bounding box 20-55 px), lying clearly below the topmost ink of their columns (the solid
stable branches are drawn above: pieces of the solid branch between two markers are excluded by
this, and the text labels by their size). The centre line of the dashes is sampled column by
column; a value at x is a local quadratic fit to the samples within +-W px, across the gaps.
"""
import importlib.util
import os

import numpy as np
from scipy import ndimage

_spec = importlib.util.spec_from_file_location("novikova2013_fig2", os.path.join(os.path.dirname(__file__), "_fig2.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)
A = F.A


def dashes(image, which):
    d, ax, xax, yax = F.setup(image)
    bl = A.blue(image)
    b = ndimage.binary_dilation(bl, iterations=3)
    ink = F.plot_mask(d | A.mid_gray(image) | bl, ax)
    rows = np.arange(ink.shape[0])
    top = np.array([rows[ink[:, c]].min() if ink[:, c].any() else ink.shape[0] for c in range(ink.shape[1])])
    m = A.mid_gray(image) if which == "grey" else d
    m = F.plot_mask(m & ~b, ax)
    out = []
    for o in A.components(m, 30):
        h = o["rows"].max() - o["rows"].min() + 1
        w = o["cols"].max() - o["cols"].min() + 1
        if not (480 <= o["area"] <= 700 and 20 <= w <= 55 and 20 <= h <= 55):
            continue
        cs = np.unique(o["cols"])
        if o["rows"].min() < np.median(top[cs]) + 30:
            continue
        out.append(o)
    return out, ax, xax, yax


def read_branch(image, at, which, W=40):
    ps, ax, xax, yax = dashes(image, which)
    samples = []
    for p in ps:
        for c in np.unique(p["cols"]):
            rr = p["rows"][p["cols"] == c]
            samples.append((c + 0.5, rr.mean() + 0.5))
    S = np.array(sorted(samples))
    base = (f"{len(ps)} dashes; x {xax.n} marks misfit {xax.misfit:.2f} px; "
            f"y {yax.n} marks misfit {yax.misfit:.2f} px")
    out = []
    for x in at:
        c = xax.pixel(float(x))
        sel = S[np.abs(S[:, 0] - c) <= W]
        left, right = (sel[:, 0] < c).sum() if len(sel) else 0, (sel[:, 0] > c).sum() if len(sel) else 0
        if len(sel) < 10 or left < 3 or right < 3:
            out.append({"x": float(x), "y": None, "note": "no dashes on both sides of this x; " + base})
            continue
        coef = np.polyfit(sel[:, 0] - c, sel[:, 1], 2)
        r, slope = float(coef[-1]), float(coef[-2])
        resid = float(np.sqrt(np.mean((np.polyval(coef, sel[:, 0] - c) - sel[:, 1]) ** 2)))
        near = float(np.min(np.abs(sel[:, 0] - c)))
        err = 3.0 + 2.0 * resid + max(yax.misfit, 0.5) + abs(slope) * max(xax.misfit, 0.5) + 0.05 * near * (1 + abs(slope))
        y, y1, y2 = yax.value(r), yax.value(r + err), yax.value(r - err)
        out.append({"x": float(x), "y": float(y), "lo": float(min(y1, y2)), "hi": float(max(y1, y2)),
                    "px": [c, r], "px_lo": r - err, "px_hi": r + err,
                    "note": f"{which} dashed line: quadratic fit to {len(sel)} samples within {W} px, rms {resid:.2f} px, "
                            f"nearest sample {near:.0f} px away; " + base})
    return out

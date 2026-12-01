"""Fig. 9 reading code for the broken lines: the dashed (Wmax = 7 fJ) and dotted (13 fJ) curves.

Axes are calibrated as for the solid line (`_fig9.setup`: the y axis line is E = 0.01, the long
x ticks 50 and 100; the long y ticks 0.1, 0.4, 0.8).

The two lines are told apart by the size of their pieces, found in the image: dashes are strokes
of about 45 px (area 150-260 px at 900 dpi), dots strokes of about 15 px (area 50-100 px); letters
of the labels are larger or not elongated. Each line ends in a vertical drop to the x axis: a
column of at least eight pieces stacked within a few px of one column. Before the drop the curve
is the upper branch; its centre line is sampled column by column inside each piece, and a value
at x is a local quadratic fit to the samples within +-W px (across the gaps between pieces).
Past the drop the line lies on the x axis (N = 0), and that is read as 0.
"""
import importlib.util
import os

import numpy as np

_spec = importlib.util.spec_from_file_location("novikova2013_fig9", os.path.join(os.path.dirname(__file__), "_fig9.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)
A = F.A

KINDS = {"dashed": dict(area=(150, 260), length=(30, 60)),
         "dotted": dict(area=(50, 100), length=(10, 20))}


def pieces(image, which):
    m, ax, xax, yax, r_axis, c_axis = F.setup(image)
    k = KINDS[which]
    out = []
    for o in A.components(m):
        h = o["rows"].max() - o["rows"].min() + 1
        w = o["cols"].max() - o["cols"].min() + 1
        L = int(np.hypot(h, w))
        if k["area"][0] <= o["area"] < k["area"][1] and k["length"][0] <= L <= k["length"][1]:
            o["w"], o["h"], o["c"] = int(w), int(h), float(o["cols"].mean() + 0.5)
            out.append(o)
    return out, ax, xax, yax


def drop_column(ps):
    """The vertical drop: the largest set of narrow pieces whose centre columns lie within 8 px."""
    narrow = sorted([p for p in ps if p["w"] <= 8 and p["h"] > 2 * p["w"]], key=lambda p: p["c"])
    best = []
    for i, p in enumerate(narrow):
        grp = [q for q in narrow[i:] if q["c"] - p["c"] <= 8]
        if len(grp) > len(best):
            best = grp
    if len(best) < 8:
        return None, [], None
    top = min(best, key=lambda q: q["rows"].min())
    return float(np.median([q["c"] for q in best])), best, top


def read_line(image, at, which, W=45):
    ps, ax, xax, yax = pieces(image, which)
    c_drop, drop, top = drop_column(ps)
    ids = {id(q) for q in drop}
    samples = []
    for p in ps:
        if id(p) in ids:
            continue
        for c in np.unique(p["cols"]):
            rr = p["rows"][p["cols"] == c]
            samples.append((c + 0.5, rr.mean() + 0.5))
    S = np.array(sorted(samples))
    base = f"x {xax.n} marks misfit {xax.misfit:.2f} px; y {yax.n} marks misfit {yax.misfit:.2f} px"
    out = []
    x_drop = xax.value(c_drop)
    top_col = float(top["cols"].min())                    # the line turns down here
    for x in at:
        c = xax.pixel(float(x))
        if c > c_drop + 8:
            r0 = (ax["xrow"][0] + ax["xrow"][1]) / 2.0 + 0.5
            err = 3.0 + yax.misfit
            out.append({"x": float(x), "y": 0.0, "lo": 0.0, "hi": float(yax.value(r0 - err) - yax.value(r0)),
                        "px": [c, r0], "px_lo": r0 - err, "px_hi": r0,
                        "note": f"past the vertical drop at E = {x_drop:.1f} kPa (column {c_drop:.0f}): the line lies on the x axis; " + base})
            continue
        if c > top_col - 10:
            out.append({"x": float(x), "y": None, "note": "on the bend into the vertical drop"})
            continue
        sel = S[np.abs(S[:, 0] - c) <= W]
        if len(sel) < 6:
            out.append({"x": float(x), "y": None, "note": "too few line samples near this x; " + base})
            continue
        coef = np.polyfit(sel[:, 0] - c, sel[:, 1], 2)
        r = float(coef[-1])
        slope = float(coef[-2])
        resid = float(np.sqrt(np.mean((np.polyval(coef, sel[:, 0] - c) - sel[:, 1]) ** 2)))
        near = np.min(np.abs(sel[:, 0] - c))
        err = 2.5 + 2.0 * resid + max(yax.misfit, 0.5) + abs(slope) * max(xax.misfit, 0.5) + 0.05 * near * (1 + abs(slope))
        y, y1, y2 = yax.value(r), yax.value(r + err), yax.value(r - err)
        out.append({"x": float(x), "y": float(y), "lo": float(min(y1, y2)), "hi": float(max(y1, y2)),
                    "px": [c, r], "px_lo": r - err, "px_hi": r + err,
                    "note": f"{which} line: quadratic fit to {len(sel)} samples within {W} px, rms {resid:.2f} px, "
                            f"nearest sample {near:.0f} px away; drop at E = {x_drop:.1f} kPa; " + base})
    return out

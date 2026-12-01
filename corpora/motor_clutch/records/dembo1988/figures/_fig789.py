"""Shared reading code for the main panels of Figs. 7, 8 and 9 (pp. 21-22): non-dimensional peeling
velocity against non-dimensional tension; smooth curves drawn from Eq. 34, one per K_eq, and open
symbols (numerical results of the full model), one shape per K_eq.

Calibration (see _lib.py): the left axis is the first long vertical line; y ticks point right
from it and are matched to the printed labels by their approximate place on the rendered crop
(PANELS); x ticks point up from the bottom axis, labelled 1, 2, 3, 4. The insert (a second set of
axes, lower right) is blanked out: its left axis is the first long vertical line right of a
quarter of the crop's width, and everything right of it and below its top is removed before any
curve or symbol is read.

Curves: at each tension read, the k-th line from the top in that column (see curve()).

Symbols: open symbols are found at a given tension by the excess ink in a narrow band around its
column against the bands either side (open_markers_at in _lib.py), listed top to bottom; a symbol
is chosen by its rank from the top, and only if the number of symbols found there is the number
seen on the page (`count`), so a merged or missing symbol gives no value rather than a wrong one.
"""
import importlib.util
import os

import numpy as np

_spec = importlib.util.spec_from_file_location("_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)

# approximate positions (px in the 1200 dpi crop) of the labelled ticks, as seen on the crop
PANELS = {
    "7a": dict(y=[(818, 40), (1562, 0), (2300, -40), (3048, -80)]),
    "7b": dict(y=[(582, 10), (1519, 0), (2473, -10)]),
    "8a": dict(y=[(751, 5), (1438, 0), (2100, -5), (2776, -10)]),
    "8b": dict(y=[(502, 5), (1336, 0), (2169, -5), (3004, -10)]),
    "9a": dict(y=[(718, 20), (1389, 0), (2057, -20), (2723, -40)]),
    "9b": dict(y=[(537, 10), (1492, 0), (2459, -10)]),
}


def setup(image, panel):
    ink = L.ink_of(image)
    H, W = ink.shape
    c0, c1, rt, rb = L.left_axis(ink, 0)
    r0, r1, cl, cr = L.bottom_axis(ink)
    yt = L.y_ticks(ink, c0, c1, 0, r0, 30, "in")
    xt = L.x_ticks(ink, r0, r1, c1, cr, 30, "in")
    # x ticks: the first four ticks from the left, matched to 1..4, after dropping the steep curve
    # pieces that stand on the axis near T = 0 (anything within 0.15 of the width of the left axis)
    xt = [t for t in xt if t > c1 + 0.15 * W]
    xt = sorted(xt)[:4]
    ay, by, my, _ = L.snap_fit(yt, PANELS[panel]["y"])
    bx, ax = np.polyfit(xt, [1, 2, 3, 4], 1)
    mx = float(np.max(np.abs(np.array([1, 2, 3, 4]) - (ax + bx * np.array(xt))) / bx))
    A = L.Axes(float(ax), float(bx), mx, ay, by, my)
    A.frame = (c0, c1, r0, r1, rt, cr)
    # the insert
    lens = np.array([L._longest(ink[:, c]) for c in range(W)])
    groups = [g for g in L.runs(lens >= 0.25 * H) if g[0] > 0.25 * W]
    ic0, ic1 = groups[0]
    col = ink[:, ic0:ic1].any(axis=1)
    itop = max(L.runs(col), key=lambda r: r[1] - r[0])[0]  # top of the insert's own axis line
    A.insert = (ic0 - 15, itop - 15)
    A.t = L.line_thickness(L.curve_mask(ink, A, margin=45, blank=[(ic0 - 15, itop - 15, W, H)]))
    A.ink = ink
    return A


def curve(image, at, panel, picks):
    """picks: {x: (rank from the top, number of curves crossing that column)}. At each x the
    column's runs of ink (outside the insert) are listed top to bottom; the curve is the run of
    the given rank, taken only if the number of runs is the number of curves seen there (so a
    merge of two curves gives no value rather than the wrong curve). The tensions read are
    chosen between the symbols (which stand at T = 1.4, 2, 3, 4)."""
    A = setup(image, panel)
    ic, it = A.insert
    m = L.curve_mask(A.ink, A, margin=45, blank=[(ic, it, A.ink.shape[1], A.ink.shape[0])])
    out = []
    for x in at:
        rank, count = picks[x]
        c = int(round(A.col(x)))
        rr = L.runs(m[:, c])
        if len(rr) != count:
            out.append({"x": x, "y": None, "note": f"{len(rr)} lines cross T = {x}, {count} expected"})
            continue
        s, e = rr[rank - 1]
        centre, half = (s + e - 1) / 2.0, (e - s) / 2.0
        y = A.y(centre)
        d = abs(A.by) * (half + 1.0 + A.my)
        out.append({"x": x, "y": y, "lo": y - d, "hi": y + d, "px": [c, centre],
                    "px_lo": centre + half + 1, "px_hi": centre - half - 1,
                    "note": f"line {rank} of {count} from the top; interval: half its width + 1 px "
                            f"+ misfit {A.my:.2f} px"})
    return out


def symbols(image, panel, picks, halfw=30):
    """picks: [(x, rank from the top, count of symbols found at that x)]. The symbols are drawn
    on the tick columns T = 2, 3, 4; each is looked for within halfw px of the column, and its
    x is read from its own centre."""
    A = setup(image, panel)
    ic, it = A.insert
    ink = A.ink.copy()
    ink[it:, ic:] = False
    c0, c1, r0, r1, rt, cr = A.frame
    ink[:, : c1 + 45] = False
    out = []
    for x, rank, count in picks:
        found = L.open_symbols_at(ink, A, x, halfw, 20, it, A.t, join=8)
        if len(found) != count:
            out.append({"x": x, "y": None, "note": f"{len(found)} symbols found at x = {x}, {count} expected: "
                                                   "symbols merged or missed, none taken"})
            continue
        for v in L.marker_values(A, [found[rank - 1]], x, f"symbol {rank} of {count} from the top near x = {x}"):
            v["x"] = float(A.x(v["px"][0]))
            out.append(v)
    return out

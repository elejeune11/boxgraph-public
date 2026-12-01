"""Supplementary Fig. 2h, ligand intensity on DOPC bilayers: seven bars (x = bar number, left to right as labelled:
0.2 % RGD alone (e), 0.2 % RGD mixture (a), 0.2 % RGD mixture (c), 0.02 % HAVDI alone (f), 0.02 % HAVDI mixture (b),
2 % HAVDI alone (g), 2 % HAVDI mixture (d)), each with a black error bar.

Everything is read from the image: the y axis and its ticks (fitted to the printed labels 0 to 2.5 x 10^9), the bar
positions (the category ticks under the x axis), each bar's top (the top of its coloured fill, read beside the
error bar's stem) and the error bar ends (the black stem and caps above and inside the bar)."""
import importlib.util
import os

import numpy as np

_spec = importlib.util.spec_from_file_location(
    "barcelona2024_figures_dotplot", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_dotplot.py"))
D = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(D)

LABELS = ["0", "5e8", "1e9", "1.5e9", "2e9", "2.5e9"]


def read(image, at):
    a = image[..., :3].astype(float)
    blk = D.black_mask(image)
    sat = a.max(axis=2) - a.min(axis=2)
    colour = (sat > 40) & ~blk
    ax = D.YAxis(blk, LABELS)
    th = ax.line
    ticks, r_axis = D.x_ticks(blk, ax, 7)
    out = []
    for x in at:
        g = int(round(x))
        c = int(round(ticks[g - 1]))
        # bar width: the coloured run through the tick column a little above the axis
        r_mid = r_axis - 3 * th
        runs = [(p, q) for p, q in D._runs(colour[r_mid]) if p - th <= c <= q + th]
        if not runs:
            out.append({"x": x, "y": None, "note": "no bar found"})
            continue
        p, q = runs[0]
        # the bar top beside the stem (a quarter bar width off the centre, both sides)
        tops = []
        for cc in (int(p + 0.2 * (q - p)), int(q - 0.2 * (q - p))):
            col = colour[:r_mid + 1, cc]
            rr = r_mid
            while rr > 0 and (col[rr] or col[rr - 1]):
                rr -= 1
            tops.append(rr + 1)
        top = float(np.mean(tops))
        y = ax.val(top)
        lo = ax.val(max(tops) + 2) - ax.misfit
        hi = ax.val(min(tops) - 2) + ax.misfit
        # the stem: the darkest column near the bar's middle (a thin line, lighter than the axes in the raster)
        dark = a.max(axis=2) < 180   # black, or black blended into the bar's colour (bright fills stay above)
        band = dark[int(top) - 3 * th:int(top) + 3 * th, p:q + 1].sum(axis=0)
        cs = p + int(np.argmax(band))
        hw = 1
        # (the blurred edge where the stem leaves the fill may be lighter: allow a gap of one axis-line width)
        up = D._stem_extent(dark, cs, int(top), int(top), -1, hw, 0, r_axis, gap=th)
        dn = D._stem_extent(dark, cs, int(top), int(top), +1, hw, 0, r_axis, gap=th)
        rec = {"x": x, "y": y, "lo": lo, "hi": hi, "px": [int(cs), top], "px_lo": int(max(tops)) + 2,
               "px_hi": int(min(tops)) - 2, "note": "top of the bar's fill"}
        if top - up > th / 2 and dn - top > th / 2:
            rec.update(bar_hi=ax.val(up + th / 2), bar_lo=ax.val(dn - th / 2),
                       bar_hi_outer=ax.val(up - 1) + ax.misfit, bar_lo_outer=ax.val(dn + 1) - ax.misfit)
            rec["note"] += "; error bar: black stem and caps"
        else:
            rec["note"] += "; error bar not distinguished from the bar's top edge"
        out.append(rec)
    return out

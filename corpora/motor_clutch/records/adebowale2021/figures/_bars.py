"""Bar charts of adebowale2021 (second figure pass).

open_bars  is `_common.open_bars` (open outlined bars, one per colour, with caps
           of the same colour), the top outline being the topmost run of rows the
           colour fills to 95% (rows of markers leave gaps), with the y-axis tick marks found by
           `_violin.left_ticks`, which finds the spine's outer edge over all box
           rows (`_common.left_ticks` looks at the box's middle row only, and a
           tick mark there hides the spine edge).  A log10 axis is calibrated on all
           tick marks (`_common.log_axis_from_ticks`); a linear axis on the longest
           ticks, matched top to bottom to the printed labels.
filled_bars filled bars of one colour each, with black error bars drawn over
           them: the bar top is the topmost row where the colour fills 70% of the
           bar's width; the error bar is the black vertical stem centred on the
           bar, its ends the outermost rows of the caps (horizontal black runs at
           30-80% of the bar width, centred on it; the box spine and significance
           bars span the whole width) above and below the top.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402
import _violin as V  # noqa: E402
from boxgraph import digitize as dg  # noqa: E402


def _yaxis(img, fa, ylabels, yscale):
    ticks = V.left_ticks(img, fa)
    if yscale == "log10":
        return C.log_axis_from_ticks(ticks, ylabels[0], ylabels[-1])
    longest = max(n for _, n in ticks)
    major = sorted(p for p, n in ticks if n >= 0.8 * longest)
    if len(major) != len(ylabels):
        raise dg.CalibrationError(f"found {len(major)} labelled y ticks, expected {len(ylabels)}: {major}")
    return dg.Axis("linear", [(p, float(v)) for p, v in zip(major, ylabels)])


def open_bars(img, colors, ylabels, yscale="log10", tol=110):
    fa = dg.find_axes(img)
    yax = _yaxis(img, fa, ylabels, yscale)
    out = []
    for k, col in enumerate(colors):
        m = dg._restrict(dg.color_mask(img, col, tol), fa.box, inset=2)
        vc = m.sum(axis=0)
        sides = np.nonzero(vc >= 0.6 * vc.max())[0]
        a, b = int(sides.min()), int(sides.max())
        width = b - a + 1
        rc = m[:, a:b + 1].sum(axis=1)
        # the outline's top is the topmost run of rows the colour fills (95% of the
        # width between the sides); rows of markers leave gaps between the markers
        tops = dg._runs(np.nonzero(rc >= 0.95 * width)[0])
        tops = [t for t in tops if t[1] < fa.box[3] - 20]
        if not tops:
            out.append({"x": k, "y": None, "note": "no bar top found"})
            continue
        s, e = tops[0]
        row = (s + e + 1) / 2
        thick = e - s + 1
        y, lo, hi = C._interval(yax, row, thick / 2 + C._misfit(yax))
        xc = (a + b) / 2
        caps = []
        for r in range(int(fa.box[1]) + 3, int(fa.box[3]) - 3):
            if not m[r, a:b + 1].any():
                continue
            ln, cs, ce = dg._longest_run(m[r, a:b + 1], gap=1)
            if not (0.25 * width <= ln <= 0.7 * width) or abs(a + (cs + ce) / 2 - xc) > 0.1 * width:
                continue
            if r - 8 < 0 or r + 8 >= m.shape[0]:
                continue
            if m[r - 8, a:b + 1].sum() < 0.5 * ln and m[r + 8, a:b + 1].sum() < 0.5 * ln:
                caps.append(r)
        cap_runs = [((cs + ce + 1) / 2, ce - cs + 1) for cs, ce in dg._runs(np.array(caps))] if caps else []
        above = [c for c in cap_runs if c[0] < s]
        below = [c for c in cap_runs if c[0] > e]
        rd = {"x": k, "y": y, "lo": lo, "hi": hi, "px": [float(xc), float(row)],
              "note": f"bar columns {a}-{b}, top outline rows {s}-{e}; y misfit {yax.residual_px:.2f} px"}
        if above and below:
            (rh, th), (rl, tl) = above[-1], below[0]
            rd["bar_hi"], rd["bar_lo"] = yax.to_value(rh), yax.to_value(rl)
            w1, w2 = th / 2 + C._misfit(yax), tl / 2 + C._misfit(yax)
            rd["bar_hi_outer"] = yax.to_value(rh - w1)
            rd["bar_lo_outer"] = yax.to_value(rl + w2)
            rd["px_lo"], rd["px_hi"] = float(rh), float(rl)
            rd["note"] += f"; caps at rows {rh:.1f} and {rl:.1f}"
        else:
            rd["bar_hi"], rd["bar_lo"] = hi, lo
            rd["bar_hi_outer"], rd["bar_lo_outer"] = hi, lo
            rd["note"] += "; error bar hidden (in the points or the outline): taken as the outline's thickness"
        out.append(rd)
    return out


def filled_bars(img, colors, ylabels, tol=90):
    fa = dg.find_axes(img)
    yax = _yaxis(img, fa, ylabels, "linear")
    blk = C.dark_mask(img, level=90)
    out = []
    for k, col in enumerate(colors):
        m = dg._restrict(dg.color_mask(img, col, tol), fa.box, inset=2)
        vc = m.sum(axis=0)
        sides = np.nonzero(vc >= 0.6 * vc.max())[0]
        a, b = int(sides.min()), int(sides.max())
        width = b - a + 1
        rc = m[:, a:b + 1].sum(axis=1)
        full = np.nonzero(rc >= 0.7 * width)[0]
        top = int(full.min())
        y, lo, hi = C._interval(yax, top, 1.0 + C._misfit(yax))
        xc = (a + b) / 2
        # black caps: horizontal runs >= 30% of the width, centred on the bar
        caps = []
        for r in range(int(fa.box[1]) + 3, int(fa.box[3]) - 3):
            ln, cs, ce = dg._longest_run(blk[r, a:b + 1], gap=1)
            if 0.3 * width <= ln <= 0.8 * width and abs(a + (cs + ce) / 2 - xc) <= 0.15 * width:
                caps.append(r)
        cap_runs = [(s, e) for s, e in dg._runs(np.array(caps))] if caps else []
        above = [c for c in cap_runs if c[1] < top - 3]
        below = [c for c in cap_runs if c[0] > top + 3]
        rd = {"x": k, "y": y, "lo": lo, "hi": hi, "px": [float(xc), float(top)],
              "note": f"bar columns {a}-{b}, top row {top}; y misfit {yax.residual_px:.2f} px"}
        if above and below:
            (hs, he), (ls, le) = above[0], below[-1]
            rd["bar_hi"], rd["bar_lo"] = yax.to_value((hs + he + 1) / 2), yax.to_value((ls + le + 1) / 2)
            rd["bar_hi_outer"], rd["bar_lo_outer"] = yax.to_value(hs - C._misfit(yax)), yax.to_value(le + 1 + C._misfit(yax))
            rd["px_lo"], rd["px_hi"] = float((hs + he + 1) / 2), float((ls + le + 1) / 2)
            rd["note"] += f"; caps rows {hs}-{he} and {ls}-{le}"
        else:
            rd["note"] += f"; error-bar caps not found ({len(above)} above, {len(below)} below)"
        out.append(rd)
    return out

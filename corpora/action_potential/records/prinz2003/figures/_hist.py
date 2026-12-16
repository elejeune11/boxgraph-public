"""Histograms and bar charts of prinz2003 (vector figures): the height of the filled area at given x.

Calibration (see _cal.py). Dark ink is gray < `dark`. The frame is found from the image: the
bottom axis is the lowest long dark row band, the left axis the leftmost long dark column band.
Ticks are searched on both sides of each axis and the side with more ticks is used. All ticks
(major and minor) lie on one grid whose spacing is the median gap between neighbouring ticks
(axis_by_spacing); the major ticks (by length) are matched in order to the printed labels the
caller gives (read off the figure), left to right and top to bottom, which fixes every tick's
value, and the axis is fitted to them by least squares (misfit: the largest residual at a tick, at
least 0.5 px). A logarithmic axis is fitted in log10 to its decade ticks, matched to the printed
powers of ten.

Height: at the column of each x position, and in the columns within +-`half` px of it, the fill
(pixels whose gray value lies in [lo_gray, hi_gray]) is followed up from the axis line; the top of
the fill is the first row above which no fill pixel follows within 2 px. The value is read at the
median top over those columns. With `stroke` (bars that may carry an outline of unknown width,
taken as wide as the axis line, w), the value is read w/4 below the edge and the interval widened
by w/4, so that it covers an outline of up to w. 95% interval: the spread of the tops over those
columns plus one pixel for the edge (plus w/4), added in quadrature to the calibration misfit. A column with no fill above the
axis reads 0 (an empty bin) on a linear axis; on a logarithmic axis it has no value.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _cal as C  # noqa: E402


def _ticks_either(d, band, span, orient, side=None):
    if side is not None:      # the side is given where bars standing on the axis would look like ticks
        return C.ticks(d, band[0], band[1], span, side, orient, lmin=8, lmax=90)
    a = C.ticks(d, band[0], band[1], span, +1, orient, lmin=8, lmax=90)
    b = C.ticks(d, band[0], band[1], span, -1, orient, lmin=8, lmax=90)
    return a if len(a) >= len(b) else b


def axis_by_spacing(found, major_values, step, scale="linear", major_frac=0.75):
    """Ticks spaced evenly in pixels by the median gap between neighbours; each tick's index from the
    first major tick fixes its value (major_values[0] + index * step); every major tick must carry
    its printed label in order, and ticks off the grid by more than a quarter gap are dropped."""
    pos = sorted(c for c, _, _ in found)
    lens = {c: L for c, L, _ in found}
    gap = float(np.median(np.diff(pos)))
    longest = max(lens.values())
    majors = [p for p in pos if lens[p] >= major_frac * longest]
    p0 = majors[0]
    pairs = []
    for p in pos:
        m = (p - p0) / gap
        if abs(m - round(m)) <= 0.25:
            pairs.append((p, major_values[0] + round(m) * step))
    for p, v in zip(majors, major_values):
        if abs(major_values[0] + round((p - p0) / gap) * step - v) > 1e-9 * max(1.0, abs(v)):
            raise ValueError("major tick at %s does not match label %s" % (p, v))
    return C.Axis(pairs, scale), pairs


def calibrate(image, xmajor, xstep, ymajor, ystep, yscale="linear", dark=110, xscale="linear", xside=None):
    g = C.gray(image)
    d = g < dark
    bot = C.lines(d, 0, 0.75)[-1]
    left = C.lines(d, 1, 0.4)[0]
    # the spans include the corner: the first tick of either axis may continue the other axis line
    xt = _ticks_either(d, bot, (left[0], d.shape[1] - 3), "h", xside)
    yt = _ticks_either(d, left, (3, bot[1] + 1), "v")
    xa, _ = axis_by_spacing(xt, xmajor, xstep, scale=xscale)
    if yscale == "log10":
        # decades: the major ticks are evenly spaced in pixels and carry the printed powers of ten
        ya, _ = C.axis_from_ticks(yt, ymajor, scale="log10")
    else:
        ya, _ = axis_by_spacing(yt, ymajor, ystep, scale=yscale)
    return g, xa, ya, bot, left


def read_heights(image, at, xmajor, xstep, ymajor, ystep, yscale="linear", lo_gray=0, hi_gray=110,
                 half=3, dark=110, xscale="linear", what="fill", stroke=True, xside=None):
    g, xa, ya, bot, left = calibrate(image, xmajor, xstep, ymajor, ystep, yscale, dark, xscale, xside)
    fill = (g >= lo_gray) & (g <= hi_gray)
    frame_top = C.lines(g < dark, 0, 0.75)[0]
    out = []
    for xs in at:
        x = float(xs)
        c = xa.pix(x)
        tops = []
        for cc in range(int(round(c)) - half, int(round(c)) + half + 1):
            r = bot[0] - 1
            last = None
            gap = 0
            while r > 0:
                if fill[r, cc]:
                    last = r
                    gap = 0
                else:
                    gap += 1
                    if gap > 2:
                        break
                r -= 1
            tops.append(last)
        if any(t is None for t in tops) or not tops:
            if all(t is None for t in tops) and yscale == "linear":
                # a bar lower than the upper half of the axis line would be hidden in it
                y0 = ya.val(bot[0] - 0.5)
                dy = (1 + ya.misfit) * ya.per_px()
                out.append({"x": x, "y": 0.0, "lo": float(-dy), "hi": float(max(y0, 0.0) + dy),
                            "px": [float(c), float(bot[0])], "note": "no %s above the axis: empty bin" % what})
            elif all(t is None for t in tops):
                out.append({"x": x, "y": None, "note": "no %s above the axis: an empty bin, which a logarithmic axis cannot show" % what})
            else:
                out.append({"x": x, "y": None, "note": "no %s above the axis in some of the columns read (a bin edge)" % what})
            continue
        # the edge is between the last fill row and the one above; a bar drawn with an outline stroke
        # stands up to half a stroke above its value; the stroke is taken as wide as the axis line
        # (unknown otherwise), so the value is put a quarter of that below the edge, +- a quarter
        if frame_top != bot and min(tops) <= frame_top[1] + 2:
            out.append({"x": x, "y": None, "px": [float(c), float(frame_top[1])],
                        "note": "the %s reaches the top of the frame: clipped, only a lower bound" % what})
            continue
        w = (bot[1] - bot[0] + 1) if stroke else 0
        top = float(np.median(tops)) - 0.5 + w / 4
        spread = (max(tops) - min(tops)) / 2 + 1.0 + w / 4
        e = float(np.hypot(spread, ya.misfit))
        y, y_hi, y_lo = ya.val(top), ya.val(top - e), ya.val(top + e)
        out.append({"x": x, "y": float(y), "lo": float(min(y_lo, y_hi)), "hi": float(max(y_lo, y_hi)),
                    "px": [float(c), top], "px_lo": top - e, "px_hi": top + e,
                    "note": "top of the %s over %d columns: rows %d-%d" % (what, len(tops), min(tops), max(tops))})
    return out

"""Readers for the third pass of nam2016 (Fig. 8 E-G bar charts with error bars, and the red dashed
mean-FOI lines of Fig. 8 B, D and Supp. Figs. S5-S7). Axes are calibrated with _mk.calibrate (see
_mk.py): y from its tick marks, x from the tick marks below the axis, labels matched in order.

Bars (read_bars): a bar is the blob of its colour that stands on the x axis nearest its category
tick. Its top edge, in the middle half of its columns away from the error-bar stem, is the median
first row of the run of its colour that reaches the axis (the error-bar cap is a run above it); the spread of that edge (interquartile) goes into the interval with 2 px and
the y misfit. The error bar is the stem of the bar's colour in a band at the bar centre, followed up
from the top edge over gaps of at most 4 px; its end is the middle of the cap (the rows where the ink
is wide). The lower end lies behind the bar, so it is taken as the mirror of the upper about the bar
top (the reading says so).

Dashed mean lines (read_dashed): pixels of saturated red (R high, G and B low: the blue traces and
the orange-yellow reference line are excluded). At each x, the red dashes in a window of columns
`win` x units either side give the line: the median row of the red ink in the nearest columns.
Interval: the half-thickness of the dash, the rows spanned over the window, 2 px and the misfit.
A position with no red ink in the window is not read (a gap between dashes or hidden)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

_spec = importlib.util.spec_from_file_location("_mk", Path(__file__).with_name("_mk.py"))
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)
K = M.K


def read_bars(img, bars, xvals, yvals, tol=70, note=""):
    """bars: [(category tick number 1.., rgb, x value to report)]."""
    xax, yax, (yc0, yc1), row0 = M.calibrate(img, xvals, yvals)
    out = []
    for group, rgb, xval in bars:
        cx = float(xax.to_px(group))
        half = abs(float(xax.to_px(2)) - float(xax.to_px(1))) / 2.0
        m = K.near(img, rgb, tol)
        lab, n = ndi.label(m)
        best = None
        for i, sl in enumerate(ndi.find_objects(lab), start=1):
            r1, c0, c1 = sl[0].stop - 1, sl[1].start, sl[1].stop - 1
            if abs(r1 - row0) > 12 or c1 - c0 < 40:
                continue
            cc = (c0 + c1) / 2.0
            if abs(cc - cx) < half and (best is None or abs(cc - cx) < abs(best[0] - cx)):
                best = (cc, c0, c1, i)
        if best is None:
            out.append({"x": xval, "y": None, "note": "no bar of this colour on the axis at this category"})
            continue
        cc, c0, c1, i = best
        w = c1 - c0 + 1
        ci = int(round(cc))
        tops = []
        for c in range(int(c0 + w / 4), int(c1 - w / 4) + 1):
            if abs(c - ci) < w / 8:
                continue
            # the bar body: the run of this blob in the column that reaches down to the axis
            # (the cap above it, which spans these columns too, is a separate run)
            g = K.runs(np.nonzero(lab[:, c] == i)[0])[-1]
            tops.append(g[0])
        top = float(np.median(tops))
        spread = float(np.percentile(tops, 75) - np.percentile(tops, 25))
        prec = 2.0 + yax.misfit + spread
        y = float(yax.to_val(top))
        lo, hi = sorted([float(yax.to_val(top + prec)), float(yax.to_val(top - prec))])
        d = {"x": xval, "y": y, "lo": lo, "hi": hi, "px": [cc, top], "px_lo": top + prec, "px_hi": top - prec,
             "note": f"bar columns {c0}-{c1}, top edge row {top:.0f} (spread {spread:.0f} px); "
                     f"y misfit {yax.misfit:.1f} px, x misfit {xax.misfit:.1f} px"}
        st = m[:, ci - 4:ci + 5].any(axis=1)
        t = int(round(top))
        while t > 0 and st[max(t - 5, 0):t].any():
            t -= 1
        if t >= top - 3:
            d["note"] += "; no error bar above the bar"
        else:
            k = t
            while k < top and m[k, ci - 40:ci + 41].sum() > 30:
                k += 1
            end = (t + k - 1) / 2.0 if k > t else float(t)
            p = 3.0 + yax.misfit
            mirror = 2 * top - end
            d.update({"bar_hi": float(yax.to_val(end)), "bar_lo": float(yax.to_val(mirror)),
                      "bar_hi_outer": float(yax.to_val(end - p)),
                      "bar_lo_outer": float(yax.to_val(mirror + p + spread)),
                      "px_hi": end - p})
            d["note"] += (f"; error bar cap rows {t}-{k - 1}, end row {end:.0f}; lower end behind the bar, "
                          f"taken as the mirror of the upper (row {mirror:.0f})")
        if note:
            d["note"] += "; " + note
        out.append(d)
    return out


def red_mask(img):
    f = img.astype(float)
    return (f[:, :, 0] > 170) & (f[:, :, 1] < 110) & (f[:, :, 2] < 110)


def read_dashed(img, xvals, yvals, at, win=2.5, note=""):
    xax, yax, (yc0, yc1), row0 = M.calibrate(img, xvals, yvals)
    m = red_mask(img)
    m[:, :yc1 + 2] = False
    m[int(row0) - 2:, :] = False
    top_row = int(round(float(yax.to_px(max(yvals))))) - 5
    m[:max(top_row, 0), :] = False
    # drop specks: keep blobs of at least 30 px
    lab, n = ndi.label(m)
    if n:
        sizes = ndi.sum(m, lab, range(1, n + 1))
        m = np.isin(lab, 1 + np.nonzero(sizes >= 30)[0])
    # the full half-thickness of a dash: the 90th percentile over all columns with red ink
    allh = []
    for c in range(m.shape[1]):
        rr = np.nonzero(m[:, c])[0]
        if len(rr):
            g = max(K.runs(rr), key=lambda g: g[1] - g[0])
            allh.append((g[1] - g[0] + 1) / 2.0)
    full = float(np.percentile(allh, 90)) if allh else 0.0
    out = []
    for x in at:
        xf = float(x)
        cx = float(xax.to_px(xf))
        dw = abs(float(xax.to_px(xf + win)) - cx)
        c0, c1 = int(max(cx - dw, yc1 + 2)), int(min(cx + dw, m.shape[1] - 1))
        cols = [c for c in range(c0, c1 + 1) if m[:, c].any()]
        if not cols:
            out.append({"x": xf, "y": None, "note": f"no red dash within ±{win} of this x (gap or hidden)"})
            continue
        cols = sorted(cols, key=lambda c: abs(c - cx))[:max(5, len(cols) // 3)]
        rows, halves = [], []
        for c in cols:
            rr = np.nonzero(m[:, c])[0]
            g = max(K.runs(rr), key=lambda g: g[1] - g[0])
            rows.append((g[0] + g[1]) / 2.0)
            halves.append((g[1] - g[0] + 1) / 2.0)
        row = float(np.median(rows))
        spread = float(max(rows) - min(rows)) / 2.0
        seen = float(np.median(halves))
        hid = ""
        prec = seen + spread + 2.0 + yax.misfit
        if seen < 0.8 * full:
            # part of the dash is under the yellow line or the blue traces: its centre may lie up to
            # the hidden part away from the centre of what is seen, on either side
            prec += 2.0 * (full - seen)
            hid = f"; dash partly hidden ({2 * seen:.0f} of {2 * full:.0f} px seen): interval widened"
        y = float(yax.to_val(row))
        lo, hi = sorted([float(yax.to_val(row + prec)), float(yax.to_val(row - prec))])
        colm = float(np.median(cols))
        out.append({"x": xf, "y": y, "lo": lo, "hi": hi, "px": [colm, row], "px_lo": row + prec, "px_hi": row - prec,
                    "note": f"red dash in columns {min(cols)}-{max(cols)} (read at x = {float(xax.to_val(colm)):.3g}), "
                            f"row {row:.0f}, half-thickness {np.median(halves):.0f} px, spread {spread:.0f} px; "
                            f"y misfit {yax.misfit:.1f} px, x misfit {xax.misfit:.1f} px" + hid + (f"; {note}" if note else "")})
    return out

"""Shared reader for the bar charts of this paper (Fig. 2A, SI Figs. S15, S18b): bars standing
on the x axis (filled, hatched or open), each with a black error bar through its centre.

From the image only: the axes and y calibration as in _box.py (tick marks matched to the
printed labels); the bar centres from the category tick marks under the x axis (or, where a
chart has groups of bars per tick, the caller gives which bars belong to which tick); each
bar's top is the highest row, below any error-bar cap, where ink spans most of the bar's
width; the error bar is the dark vertical line through the bar's centre: its upper end is
where it stops above the bar, its lower end where it stops inside an open or coloured bar.  In
a black bar the lower end cannot be seen: it is taken as the mirror of the upper, and the
reading says so.
"""
import importlib.util
from pathlib import Path

import numpy as np


def _box():
    spec = importlib.util.spec_from_file_location("grolman2020_box", Path(__file__).with_name("_box.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _ink(im):
    f = im.astype(float)
    return (f.mean(axis=2) < 200) | (f.max(axis=2) - f.min(axis=2) > 60)


def _dark(im):
    f = im.astype(float)
    return (f.mean(axis=2) < 90) & (f.max(axis=2) - f.min(axis=2) < 60)


def bar_at(im, cal, centre, width_min, dark_fill=False):
    B = _box()
    ink = _ink(im)
    dark = _dark(im)
    xrow = int(cal["x_row"])
    c0, c1 = int(centre - width_min / 2), int(centre + width_min / 2)
    # bar top: going down from the top of the image, the first row where ink covers 90% of
    # [c0, c1] (an error-bar cap is much narrower than a bar; an open bar's interior is white,
    # so the first such row is its top outline)
    r = 0
    while r < xrow - 3 and ink[r, c0:c1].mean() < 0.9:
        r += 1
    top = r
    if xrow - 3 - top < 3:
        return None, "no bar"
    # the top edge line: rows from `top` while it is the outline
    # error bar: dark pixels in the centre columns
    cc = slice(int(centre) - 4, int(centre) + 5)
    col = dark[:, cc].any(axis=1)
    up = top
    miss = 0
    rr = top - 1
    while rr > 0 and miss <= 2:
        if col[rr]:
            up, miss = rr, 0
        else:
            miss += 1
        rr -= 1
    has_up = up < top - 3
    lo_end = None
    note = ""
    if not dark_fill:
        # inside the bar, below the top edge line, the error bar continues dark until it stops
        rr = top             # through the top edge line, measured away from the error bar
        while rr < xrow and ink[rr, c0 + 5]:
            rr += 1
        start = rr
        # for an open/coloured bar, below the edge: walk while the centre stays dark
        last, miss = None, 0
        while rr < xrow - 3 and miss <= 2:
            if col[rr]:
                last, miss = rr, 0
            else:
                miss += 1
            rr += 1
        if last is not None and last > start + 2:
            lo_end = last + 1
    return dict(top=float(top), up=float(up) if has_up else None, lo=float(lo_end) if lo_end else None), note


def read(im, labels, bars, scale="linear", width_frac=0.5, cat_count=None, cat_step=1):
    """`bars`: list of (category index, x value, dark_fill).  Bars are centred on the category
    ticks; `cat_step` 2 where a minor tick stands between the bars (every second tick)."""
    B = _box()
    axes = B.panels(im)
    cal = B.calibrate(im, axes[0], im.shape[1], labels, scale)
    cats = cal["cats"][::cat_step]
    out, left = [], []
    if cat_count is not None and len(cats) != cat_count:
        raise ValueError(f"found {len(cats)} category ticks, expected {cat_count}")
    sp = cats[1] - cats[0]
    for ci, xv, dark_fill in bars:
        res, note = bar_at(im, cal, cats[ci], width_frac * sp, dark_fill)
        if res is None:
            left.append(f"x = {xv:g} ({note})")
            continue
        h = 1.5 + cal["misfit"]
        y = B.to_value(cal, res["top"])
        d = {"x": xv, "y": float(y), "lo": float(B.to_value(cal, res["top"] + h)),
             "hi": float(B.to_value(cal, res["top"] - h)), "px": [cats[ci], res["top"]],
             "note": f"bar top at row {res['top']:.0f} ({cal['ticks']} y ticks matched, misfit {cal['misfit']:.1f} px)"}
        if res["up"] is not None:
            hi = B.to_value(cal, res["up"])
            if res["lo"] is not None:
                lo = B.to_value(cal, res["lo"])
                d["note"] += "; error bar read at both ends"
            else:
                lo = 2 * y - hi
                d["note"] += "; lower end of the error bar hidden inside the bar: taken as the mirror of the upper"
            d.update(bar_lo=float(min(lo, hi)), bar_hi=float(max(lo, hi)),
                     bar_lo_outer=float(min(lo, hi) - abs(cal["b"]) * h),
                     bar_hi_outer=float(max(lo, hi) + abs(cal["b"]) * h),
                     px_lo=res["up"], px_hi=res["lo"] if res["lo"] is not None else 2 * res["top"] - res["up"])
        else:
            d["note"] += "; no error bar above the bar's top"
        out.append(d)
    if left:
        for d in out:
            d["note"] += "; left out: " + "; ".join(left)
    return sorted(out, key=lambda d: d["x"])

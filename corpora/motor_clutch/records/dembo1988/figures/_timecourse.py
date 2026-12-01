"""Shared reading code for the time courses of Figs. 2, 3 and 4 (pp. 14-16): non-dimensional peeling
velocity against non-dimensional time, each computation drawn twice (two contact thresholds, open
and closed symbols), both approaching the same steady state.

Calibration (see _lib.py): the plot is a closed frame. Its left side is the leftmost long vertical
line, its bottom the lowest long horizontal line, its top the highest. y ticks point right from
the left side and x ticks up from the bottom; each printed label is matched to the detected tick
nearest its approximate place on the rendered crop (a label printed level with the frame's top
line, as 4.0 in Fig. 4 and 0.10 in Fig. 3, is matched to that line). A straight line is fitted;
its largest misfit widens every interval.

Reading: at a late time, the column's ink between the frame's top and bottom (less `pad` px, to
skip the ticks) is split into groups of runs closer than `gap` px; the two curves of a pair (and
their symbols) form one group once they have merged. The group of the given rank from the top
(negative: from the bottom) is the reading: its value is the middle of the group, and its
interval spans the whole group (both curves and any symbol) plus 1 px and the misfit.
"""
import importlib.util
import os

import numpy as np

_spec = importlib.util.spec_from_file_location("_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)


def frame(image, xlab, ylab, tick_min=25):
    ink = L.ink_of(image)
    H, W = ink.shape
    c0, c1, rt, rb = L.left_axis(ink, 0)
    lens = L.row_lengths(ink)
    groups = L._merge(L.runs(lens >= 0.4 * W))
    top, bottom = groups[0], groups[-1]
    yt = L.y_ticks(ink, c0, c1, 0, bottom[1], tick_min, "in")
    xt = L.x_ticks(ink, bottom[0], bottom[1], c1, W, tick_min, "in")
    ay, by, my, _ = L.snap_fit(yt, ylab)
    ax, bx, mx, _ = L.snap_fit(xt, xlab)
    A = L.Axes(ax, bx, mx, ay, by, my)
    A.ink, A.top, A.bottom = ink, top, bottom
    return A


def read_group(image, at, xlab, ylab, rank, pad=60, gap=25, tick_min=25, what="", ywin=None):
    """ywin: optionally, (y0, y1) in the axis's units: only ink between these values is looked at
    (to keep a curve label or an insert's frame out of the column)."""
    A = frame(image, xlab, ylab, tick_min)
    rlo, rhi = A.top[1] + pad, A.bottom[0] - pad
    if ywin is not None:
        ra, rb = sorted(int(round(A.row(v))) for v in ywin)
        rlo, rhi = max(rlo, ra), min(rhi, rb)
    out = []
    for x in at:
        c = int(round(A.col(x)))
        rr = [(s + rlo, e + rlo) for s, e in L.runs(A.ink[rlo:rhi, c])]
        groups = []
        for s, e in rr:
            if groups and s - groups[-1][1] <= gap:
                groups[-1][1] = e
            else:
                groups.append([s, e])
        try:
            s, e = groups[rank - 1] if rank > 0 else groups[rank]
        except IndexError:
            out.append({"x": x, "y": None, "note": f"only {len(groups)} groups of ink at x = {x}"})
            continue
        centre, half = (s + e - 1) / 2.0, (e - s) / 2.0
        y = A.y(centre)
        d = abs(A.by) * (half + 1.0 + A.my)
        out.append({"x": x, "y": y, "lo": min(y - d, y + d), "hi": max(y - d, y + d), "px": [c, centre],
                    "px_lo": e + 1, "px_hi": s - 1,
                    "note": f"group {rank} of {len(groups)} ({what}); interval: the group's extent + 1 px "
                            f"+ misfit {A.my:.2f} px"})
    return out

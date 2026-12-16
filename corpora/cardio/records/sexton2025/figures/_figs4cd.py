"""Fig. S4C-D (p. 42): box plots against patch size (x ticks 10-90). C: interpolation-matrix condition
number (log y); D: patch size (linear y), against the patch-size lower limit.

Calibration: frame lines (dark < 100); ticks outside the frame. x: the 9 ticks under the frame, matched to
10, 20, ..., 90. y, panel D: the 7 ticks left of the frame, matched to 25, 50, ..., 175 from the bottom.
y, panel C (log): the ticks left of the frame; the two longest are the labelled decades 10^5 and 10^6, and
the 8 short ticks between them are the minor ticks 2-9 x 10^5 of the log axis (matched only when exactly 8
are found; they then enter the fit and its misfit). Fits are straight lines (in log10 for C); the largest
misfit widens every interval.

Value: the median, the orange line of each box (colour within 90 of the plotting library's standard
orange), searched within 50 px of the x tick. Its row is the centre of the orange run; the interval adds
its half-thickness and the misfit. The box (black horizontal edges at least 80 % as wide as the orange
line, in the same window) and whisker caps (black rows 40-80 % as wide; outlier circles are narrower) are
put in the note, as read; they are not values.
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402

ORANGE = (255, 127, 14)
XLAB = [10, 20, 30, 40, 50, 60, 70, 80, 90]


def _axes(image, panel):
    rows, cols = C.frame(image, 100, 0.45)
    yc, xr, top = cols[0], rows[-1], rows[0]
    right = cols[-1]
    xt = C.ticks_on_horizontal(image, xr[1], xr[2], "out", 15, yc[2] + 3, right[1] - 3, 100, 10)
    if len(xt) != 9:
        raise RuntimeError(f"expected 9 x ticks, found {xt}")
    ax_x = C.Axis([t[0] for t in xt], XLAB)
    # all ticks left of the frame, with their length
    ink = C.gray(image) < 100
    found = []
    for t in C.ticks_on_vertical(image, yc[1], yc[2], "out", 6, top[1], xr[2] + 1, 100, 5):
        r = int(round(t[0] - 0.5))
        n = 0
        while yc[1] - 1 - n >= 0 and ink[r, yc[1] - 1 - n]:
            n += 1
        found.append((t[0], n))
    if panel == "D":
        if len(found) != 7:
            raise RuntimeError(f"expected 7 y ticks, found {found}")
        ys = sorted((p for p, _ in found), reverse=True)
        ax_y = C.Axis(ys, [25, 50, 75, 100, 125, 150, 175])
    else:
        longest = sorted(found, key=lambda t: -t[1])[:2]
        p6, p5 = sorted(p for p, _ in longest)
        mid = sorted(p for p, _ in found if p5 > p > p6)
        if len(mid) == 8:
            pix = [p5] + sorted(mid, reverse=True) + [p6]
            vals = [1e5] + [k * 1e5 for k in range(2, 10)] + [1e6]
        else:
            pix, vals = [p5, p6], [1e5, 1e6]
        ax_y = C.Axis(pix, vals, "log10")
    return ax_x, ax_y, (top[2] + 1, xr[1], yc[2] + 1, right[1])


def read(image, at, panel):
    ax_x, ax_y, (r0, r1, c0, c1) = _axes(image, panel)
    orange = C.hue_mask(image, ORANGE, 90)
    black = C.gray(image) < 100
    out = []
    for xv in XLAB:
        xc = ax_x.pix(xv)
        a, b = int(xc - 50), int(xc + 51)
        sub = orange[r0:r1, a:b]
        rws = np.flatnonzero(sub.sum(axis=1) >= 20)
        if len(rws) == 0:
            out.append({"x": xv, "y": None, "note": "no orange median line found"})
            continue
        grp = max(C.runs(np.isin(np.arange(r1 - r0), rws)), key=lambda t: t[1] - t[0])
        rc = r0 + (grp[0] + grp[1]) / 2.0
        half = (grp[1] - grp[0]) / 2.0
        y = ax_y.val(rc)
        lo, hi = ax_y.interval(rc, half)
        # the orange line's width, then black edges at least 80 % as wide (box edges), in a wider window
        ocols = np.flatnonzero(orange[r0 + grp[0]: r0 + grp[1], a - 20: b + 20].any(axis=0))
        wid = ocols[-1] - ocols[0] + 1 if len(ocols) else 0
        bw = black[r0:r1, a - 20: b + 20].sum(axis=1)
        edges = [r0 + m[0] - 0.5 for m in C.merge(np.flatnonzero(bw >= 0.8 * wid).tolist())]
        caps = [r0 + m[0] - 0.5 for m in C.merge(np.flatnonzero((bw >= 0.4 * wid) & (bw < 0.8 * wid)).tolist())]
        note = f"median line {grp[1] - grp[0]} px thick, {wid} px wide"
        if edges:
            note += "; box edges at " + ", ".join(f"{ax_y.val(e):.4g}" for e in edges)
        if caps:
            note += "; whisker caps at " + ", ".join(f"{ax_y.val(e):.4g}" for e in caps)
        out.append({"x": xv, "y": float(y), "lo": float(lo), "hi": float(hi), "px": [float(xc), float(rc)],
                    "note": note + f"; y misfit {ax_y.misfit:.2f} px"})
    return out

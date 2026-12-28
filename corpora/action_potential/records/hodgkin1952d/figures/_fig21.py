"""Fig. 21 B (p. 37): recorded responses of a nerve membrane to short shocks at 6 degC, five curves with the
charge written beside each (12.0, 12.0, 11.8, 9.8, -9.8).

Everything is found in the crop; the only numbers typed in are the printed axis labels and, for each curve,
the way points that name it (LEGS, in axis units, chosen by eye on the crop).

Axes. The ordinate is a connected piece of ink of its own with 27 marks, one per mV from 16 down to -10; the
marks at multiples of 5 are the longer ones (checked). The time axis is another piece, below the panel, with
11 marks (0 to 10 msec). The drawing is turned a little on the page: the ordinate leans and the zero line
drawn through the curves falls to the right. A position is taken in that oblique frame: time where a line
through the point, parallel to the ordinate, meets the zero line (the time marks are carried up to it along
the same lean), and -V as the height above the zero line, on the scale of the ordinate's marks.

Curves. Followed and read as in _fig20.py (whose follow and curve are used): the least-cost way through the
ink between way points, cut at right angles to the line; where the cut is wider than the line (the curves
merged with one another or with the upright stroke of the shock) nothing is read. The interval is that of
_fig20.py: a quarter of the line's thickness + 1 px and the misfit of the marks in each direction, the
part along time multiplied by the local slope.
"""
import importlib.util
import os

import numpy as np
from scipy import ndimage as ndi

_s = importlib.util.spec_from_file_location("_fig20", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig20.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)

MV = list(range(16, -11, -1))        # top to bottom
MS = list(range(11))

# in place of the curves of Fig. 20, in this private copy of the module: (panel, [way points (t, mV)])
F.LEGS = {
    "p120_spike": ("B", [[(0.20, 9.5), (0.45, 8.7), (1.5, 11.5), (2.62, 20.0)]]),
    "p120_sub": ("B", [[(1.66, 9.35), (2.5, 11.0), (4.7, 14.1), (6.08, 4.9)]]),
    "p118": ("B", [[(0.20, 8.8), (0.65, 7.9), (1.5, 8.8), (2.6, 9.7), (4.0, 7.9), (5.0, 2.9), (6.15, -1.2)]]),
    "p98": ("B", [[(0.10, 9.2), (0.3, 7.0), (1.0, 6.0), (3.0, 4.0), (4.0, 1.8), (5.33, -0.1)]]),
    "m98": ("B", [[(0.05, -10.3), (0.3, -7.0), (1.0, -4.5), (3.36, -0.75)]]),
}


def _ordinate(r0, c0, m):
    width = m.sum(axis=1)
    thick = float(np.median(width[width > 0]))
    marks, length = [], []
    for a, b in F._runs(width >= 1.8 * thick):
        if b - a >= 5:
            marks.append((a + b + 1) / 2 + r0)
            length.append(float(width[a:b + 1].max()))
    if len(marks) != len(MV):
        raise ValueError(f"ordinate: expected {len(MV)} marks, found {len(marks)}")
    longer = [v for v, n in zip(MV, length) if n > (min(length) + max(length)) / 2]
    if any(v % 5 for v in longer) or len(longer) < 5:
        raise ValueError(f"the longer marks are not the multiples of 5: {longer}")
    plain = np.flatnonzero(np.abs(width - thick) <= 3)
    ctr = [np.flatnonzero(m[r]).mean() + 0.5 + c0 for r in plain]
    lean, base = np.polyfit(plain + 0.5 + r0, ctr, 1)
    b, a = np.polyfit(MV, marks, 1)
    mis = float(np.max(np.abs(np.array(marks) - (a + b * np.array(MV)))))
    return dict(lean=float(lean), base=float(base), ppu=float(-b), zero=float(a), mis=mis)


def _zero_line(ink, y, right):
    """The drawn zero line, followed from the ordinate's 0 across its gaps, as a straight line."""
    cols, rows, half = [], [], []
    start = int(y["base"] + y["lean"] * y["zero"]) + 200          # right of the upright stroke of the shock
    for c in range(start, right):
        if len(cols) < 200:
            pred, tol = (rows[-1] if rows else y["zero"]), (3 if rows else 25)
        else:
            if len(cols) % 50 == 0 or c - cols[-1] == 1:
                k = np.polyfit(cols, rows, 1)
            pred, tol = float(np.polyval(k, c)), 6
        lo = int(pred) - 60
        for a, b in F._runs(ink[lo:lo + 120, c]):
            mid, n = (a + b + 1) / 2 + lo, b - a + 1
            if abs(mid - pred) <= tol and 8 <= n <= (1.35 * np.median(half[:200]) * 2 if len(half) > 20 else 30):
                cols.append(c)
                rows.append(mid)
                half.append(n / 2)
                break
    tilt, r00 = np.polyfit(cols, rows, 1)
    res = np.abs(np.array(rows) - (r00 + tilt * np.array(cols)))
    return dict(tilt=float(tilt), r00=float(r00), line_mis=float(np.quantile(res, 0.95)), last=cols[-1], n=len(cols))


def geometry(image):
    ink = F.H.ink_mask(image)
    lab, _ = ndi.label(ink, np.ones((3, 3)))
    ordinate = taxis = None
    for j, (r, c) in enumerate(ndi.find_objects(lab), start=1):
        hh, ww = r.stop - r.start, c.stop - c.start
        if hh > 1500 and ww < 250:
            ordinate = (r.start, c.start, lab[r, c] == j)
        elif ww > 3000 and hh < 300:
            taxis = (r.start, c.start, lab[r, c] == j)
    if ordinate is None or taxis is None:
        raise ValueError("ordinate or time axis not found")
    y = _ordinate(*ordinate)
    r0, c0, m = taxis
    ax = _zero_line(ink, y, c0 + m.shape[1])
    # the time marks: what stands more than 40 px above the lowest ink of the axis line
    low = np.array([np.flatnonzero(m[:, k]).max() for k in range(m.shape[1])])
    k = np.polyfit(np.arange(len(low)), low, 1)
    probe = [m[max(0, int(np.polyval(k, q)) - 50), q] for q in range(len(low))]
    marks = [(a + b + 1) / 2 + c0 for a, b in F._runs(probe) if b - a >= 8]
    if len(marks) != len(MS):
        raise ValueError(f"time axis: expected {len(MS)} marks, found {marks}")
    foot = []
    for p in marks:                          # carried up the lean of the ordinate to the zero line
        r = r0 + np.polyval(k, p - c0) - 50
        foot.append((p - y["lean"] * (r - ax["r00"])) / (1 - y["lean"] * ax["tilt"]))
    b, a = np.polyfit(MS, foot, 1)
    ax.update(t0=float(a), ppt=float(b), mis=float(np.max(np.abs(np.array(foot) - (a + b * np.array(MS))))), marks=foot)
    return {"ink": ink, "B": dict(y=y, x=ax, ink=ink)}


def curve(image, at, name):
    return F.curve(image, at, name, geometry(image))

"""Shared reading code for the second pass over the figures of this record (see _lib.py for the first).

Positions given by the callers (guides) only say where to look, in pixels of the crop; every value is taken from
the ink found there. The only numbers from the paper are the printed axis labels and calibration-bar lengths."""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def scale_from(p0, p1, v0, v1, mis=1.0):
    """An axis from two calibrated pixels; mis: how well each end is placed, in pixels."""
    a = L.Axis([p0, p1], [v0, v1])
    a.mis = mis
    return a


def guide(points, k=1.0):
    """Piecewise linear guide through (column, row) points given at 1/k of the crop's size."""
    c, r = zip(*points)
    return lambda x: float(np.interp(x, np.array(c) * k, np.array(r) * k))


def run_at(m, c, r, tol, max_run=80, gap=2):
    """(centre, half height) of the ink run of column c nearest to row r, or None if none is within tol."""
    c, lo = int(round(c)), max(0, int(r - tol - max_run))
    rr = np.nonzero(m[lo:int(r + tol + max_run), c])[0]
    g = [(lo + (a + b) / 2, (b - a + 1) / 2) for a, b in L.runs(rr, gap=gap) if b - a < max_run]
    g = [q for q in g if abs(q[0] - r) <= tol]
    return min(g, key=lambda q: abs(q[0] - r)) if g else None


def along(m, xa, ya, at, g, tol, extra=1.5, max_run=80, dc=6, slack=0, note=None):
    """Read a line at the x positions `at`, looking near the guide g. slack: columns to either side that may be
    tried when a dotted line has no ink in the column itself."""
    out = []
    for x in at:
        c = xa.px(x)
        q, off = None, 0
        for off in sorted(range(-slack, slack + 1), key=abs):
            q = run_at(m, c + off, g(c + off), tol, max_run)
            if q:
                break
        if q is None:
            out.append({"x": x, "y": None, "note": f"no single line at column {c:.0f}"})
            continue
        s = [run_at(m, c + off + d, g(c + off + d), tol, max_run) for d in (-dc, dc)]
        s = [abs(a[0] - q[0]) / dc for a in s if a]
        if not s:
            s = [abs(g(c + dc) - g(c - dc)) / (2 * dc)]
        e = min(q[1], 14) + extra + max(s) * (xa.mis + 0.5 + abs(off))
        p = L.point(c + off, q[0], xa, ya, e, x_as=x)
        if note:
            p["note"] = note
        out.append(p)
    return out


def tip(m, c0, c1, r0, r1, thick=8, sign=-1):
    """Extreme (highest for sign -1) point of the ink in a box: (column, row of the line's centre)."""
    c0, c1, r0, r1 = map(int, (c0, c1, r0, r1))
    rr = np.nonzero(m[r0:r1, c0:c1].sum(axis=1) >= 2)[0]
    r = rr[0] if sign < 0 else rr[-1]
    cc = np.nonzero(m[r0 + r - sign * 2, c0:c1])[0]
    if not len(cc):
        cc = np.nonzero(m[r0 + r, c0:c1])[0]
    return c0 + float(cc.mean()), float(r0 + r - sign * thick / 2)


def value(x, y, e, px, **kw):
    return {"x": float(x), "y": float(y), "lo": float(y - e), "hi": float(y + e), "px": [float(px[0]), float(px[1])], **kw}


def spike_tips(m, r_top, r_cut, c0, c1, gap=10):
    """Column and top row of every spike that crosses the row r_cut between columns c0 and c1."""
    c0, c1 = int(c0), int(c1)
    cols = np.nonzero(m[int(r_cut) - 6:int(r_cut) + 6, c0:c1].any(axis=0))[0]
    out = []
    for a, b in L.runs(cols, gap=gap):
        s = m[int(r_top):int(r_cut), c0 + a - 12:c0 + b + 12]
        rr = np.nonzero(s.sum(axis=1) >= 3)[0]
        if len(rr):
            cc = np.nonzero(s[rr[0] + 3])[0]
            out.append((c0 + a - 12 + float(cc.mean()), int(r_top) + float(rr[0])))
    return out


def marks_row(m, r, c0, c1, w=14, min_w=5, max_w=40):
    """(left, right) columns of the short marks of a row of stimulus marks near row r."""
    c0, c1, r = int(c0), int(c1), int(r)
    col = np.nonzero(m[r - w:r + w, c0:c1].sum(axis=0) >= 3)[0]
    return [(c0 + a, c0 + b) for a, b in L.runs(col, gap=3) if min_w <= b - a + 1 <= max_w]


def train_heights(m, col, starts, period, rest, half):
    """Highest point of a response in the first 0.9 period after each pulse, above the resting line."""
    out = []
    for s in starts:
        cc = [c for c in range(int(s), int(s + 0.9 * period)) if c in col]
        c = min(cc, key=lambda q: col[q][2])
        out.append((c, rest - (col[c][2] + half)))
    return out

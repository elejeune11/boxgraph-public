"""Reading helpers for the plots of hodgkin1952_components (on top of _cal.py).

A reading gives approximate pixel positions (seeds, in the crop as rendered) of the
markers or lines it means; every value is then found in the image: marker centres by
local search, straight lines by a robust fit through the centres of their ink, curves by
tracing, axes by their own tick marks (see _cal.py). Intervals combine the position
uncertainty in pixels with the calibration misfit.
"""
import importlib.util
import math
import os

import numpy as np
from scipy import ndimage as ndi

_s = importlib.util.spec_from_file_location("_cal", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cal.py"))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)


def to_value(cal, c, r):
    return cal["ax"] * c + cal["bx"], cal["ay"] * r + cal["by"]


def to_px(cal, x, y):
    return (x - cal["bx"]) / cal["ax"], (y - cal["by"]) / cal["ay"]


def finish(fr, out):
    """Map pixel positions from the straightened frame back to the crop as rendered."""
    for o in out:
        if o.get("px") is None:
            continue
        c, r = o["px"]
        c2, r2 = fr.back(c, r)
        o["px"] = [c2, r2]
        for k in ("px_lo", "px_hi"):
            if k in o:
                o[k] = o[k] + (r2 - r)
    return out


# ---------------------------------------------------------------- markers

def diag_score(fr, arm, width=5):
    """Per pixel: how fully both diagonals through it are inked over +-arm px."""
    d = fr.dark.astype(np.uint8)
    dd = ndi.maximum_filter(d, size=width).astype(float)
    a1 = np.zeros(d.shape)
    a2 = np.zeros(d.shape)
    for t in range(-arm, arm + 1):
        a1 += np.roll(np.roll(dd, -t, axis=0), -t, axis=1)
        a2 += np.roll(np.roll(dd, -t, axis=0), t, axis=1)
    return np.minimum(a1, a2) / (2 * arm + 1)


def refine_cross(score, seed, win):
    """The centre of an X marker near seed: the score-weighted centre of the pixels within
    win px of the seed whose diagonal score is at least 97% of the best there."""
    c0, r0 = int(round(seed[0])), int(round(seed[1]))
    sub = score[r0 - win:r0 + win + 1, c0 - win:c0 + win + 1]
    m = sub >= 0.97 * sub.max()
    rr, cc = np.nonzero(m)
    return float(cc.mean() + c0 - win + 0.5), float(rr.mean() + r0 - win + 0.5), float(sub.max())


def refine_circle(fr, seed, win, dmin, dmax):
    """The centre of an open circle near seed: the white hole enclosed by its ring
    (merged across a line that cuts it), nearest the seed."""
    c0, r0 = int(round(seed[0])), int(round(seed[1]))
    d = fr.dark[r0 - win:r0 + win + 1, c0 - win:c0 + win + 1]
    holes = ndi.binary_fill_holes(d) & ~d
    lab, n = ndi.label(holes)
    best = None
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if max(h, w) > dmax:
            continue
        rr, cc = np.nonzero(lab[sl] == i)
        if len(rr) < 0.1 * dmin * dmin:
            continue
        cr, ccn = rr.mean() + sl[0].start, cc.mean() + sl[1].start
        dist = math.hypot(cr - win, ccn - win)
        if best is None or dist < best[0]:
            best = (dist, i)
    if best is None:
        return None
    # all hole pieces within dmax/2 of that one (a line through the circle splits it)
    rr0, cc0 = np.nonzero(lab == best[1])
    cen = (rr0.mean(), cc0.mean())
    keep = np.zeros_like(holes)
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        rr, cc = np.nonzero(lab[sl] == i)
        if math.hypot(rr.mean() + sl[0].start - cen[0], cc.mean() + sl[1].start - cen[1]) < 0.5 * dmax and \
                (sl[0].stop - sl[0].start) <= dmax and (sl[1].stop - sl[1].start) <= dmax:
            keep |= lab == i
    rr, cc = np.nonzero(keep)
    rmin, rmax, cmin, cmax = rr.min(), rr.max(), cc.min(), cc.max()
    return (float((cmin + cmax + 1) / 2 + c0 - win), float((rmin + rmax + 1) / 2 + r0 - win),
            float(max(rmax - rmin, cmax - cmin) + 1))


def refine_dot(fr, seed, win, rad):
    """The centre of a filled dot near seed: the ink left after an opening with a disk of
    radius rad (which removes lines thinner than 2*rad), nearest the seed."""
    c0, r0 = int(round(seed[0])), int(round(seed[1]))
    d = fr.dark[r0 - win:r0 + win + 1, c0 - win:c0 + win + 1]
    yy, xx = np.mgrid[-rad:rad + 1, -rad:rad + 1]
    op = ndi.binary_opening(d, structure=(xx * xx + yy * yy) <= rad * rad)
    lab, n = ndi.label(op)
    best = None
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        rr, cc = np.nonzero(lab[sl] == i)
        cr, ccn = rr.mean() + sl[0].start + 0.5, cc.mean() + sl[1].start + 0.5
        dist = math.hypot(cr - win, ccn - win)
        if best is None or dist < best[0]:
            best = (dist, ccn, cr, sl)
    if best is None:
        return None
    return float(best[1] + c0 - win), float(best[2] + r0 - win)


def point(cal, c, r, pos_px, note=""):
    """A read point with a 95% interval in y from the centre uncertainty (pos_px) and the
    calibration misfit of the y axis (in px)."""
    x, y = to_value(cal, c, r)
    hw = pos_px + cal["misy"]
    a, b = y - abs(cal["ay"]) * hw, y + abs(cal["ay"]) * hw
    return {"x": float(x), "y": float(y), "lo": float(min(a, b)), "hi": float(max(a, b)),
            "px": [float(c), float(r)], "px_lo": float(r - hw), "px_hi": float(r + hw),
            "note": (note + "; " if note else "") + "x +- %.2f" % (abs(cal["ax"]) * (pos_px + cal["misx"]))}


# ---------------------------------------------------------------- lines and curves

def runs_in_col(dark, col, r_lo, r_hi):
    rows = np.nonzero(dark[r_lo:r_hi, col])[0] + r_lo
    out = []
    for g in C.group(list(rows)):
        out.append((0.5 * (g[0] + g[-1]), g[-1] - g[0] + 1))
    return out


def fit_line(fr, p0, p1, band, max_run=None, skip=None):
    """A straight line through p0 and p1 (approximate, crop pixels): in each column between
    them, the centre of the dark run within `band` px of the seed line (runs longer than
    max_run, where markers or other lines merge, are skipped; so are columns in `skip`
    ranges); then a least-squares line with two rounds of 3-sigma rejection.
    Returns (slope, intercept, residual sd, n columns, line thickness)."""
    (c0, r0), (c1, r1) = p0, p1
    s = (r1 - r0) / (c1 - c0)
    cols, cen, wid = [], [], []
    for c in range(int(min(c0, c1)), int(max(c0, c1)) + 1):
        if skip and any(a <= c <= b for a, b in skip):
            continue
        pr = r0 + s * (c - c0)
        rs = [(m, w) for m, w in runs_in_col(fr.dark, c, int(pr - band - 40), int(pr + band + 40))
              if abs(m - pr) <= band]
        if len(rs) != 1:
            continue
        m, w = rs[0]
        if max_run is not None and w > max_run:
            continue
        cols.append(c)
        cen.append(m + 0.5)
        wid.append(w)
    cols, cen = np.array(cols, float), np.array(cen, float)
    keep = np.ones(len(cols), bool)
    for _ in range(3):
        a, b = np.polyfit(cols[keep], cen[keep], 1)
        res = cen - (a * cols + b)
        sd = float(np.std(res[keep]))
        keep = np.abs(res) <= max(3 * sd, 1.0)
    a, b = np.polyfit(cols[keep], cen[keep], 1)
    res = cen[keep] - (a * cols[keep] + b)
    return float(a), float(b), float(np.std(res)), int(keep.sum()), float(np.median(np.array(wid)[keep]))


def line_reading(cal, line, at, note, pos_px=None):
    """Values of a fitted line at the printed x positions `at`."""
    a, b, sd, n, w = line
    out = []
    for x in at:
        c = (x - cal["bx"]) / cal["ax"]
        r = a * c + b
        hw = (pos_px if pos_px is not None else 2 * sd + 1.0) + cal["misy"] + abs(a) * cal["misx"]
        y = cal["ay"] * r + cal["by"]
        lo, hi = cal["ay"] * (r + hw) + cal["by"], cal["ay"] * (r - hw) + cal["by"]
        out.append({"x": float(x), "y": float(y), "lo": float(min(lo, hi)), "hi": float(max(lo, hi)),
                    "px": [float(c), float(r)], "px_lo": float(r - hw), "px_hi": float(r + hw),
                    "note": "%s; line fit over %d columns, residual sd %.1f px" % (note, n, sd)})
    return out


def trace_reading(cal, fr, seed, at, note, max_gap=8, extra_px=1.0):
    """Values of a curve traced from `seed` (crop px) at the printed x positions `at`;
    where the trace is ambiguous (a crossing) the interval covers the merged ink."""
    path = C.trace(fr.dark, seed, max_gap=max_gap)
    out = []
    for x in at:
        c = (x - cal["bx"]) / cal["ax"]
        ci = int(round(c))
        if ci not in path:
            out.append({"x": float(x), "y": None, "note": "%s; the trace does not reach this column" % note})
            continue
        r, half, amb = path[ci]
        # slope of the curve here, for the share of the x calibration misfit
        nb = [path[k][0] for k in (ci - 5, ci + 5) if k in path]
        slope = abs(nb[1] - nb[0]) / 10.0 if len(nb) == 2 else 0.0
        hw = (half if amb else 1.0 + extra_px) + cal["misy"] + slope * cal["misx"]
        y = cal["ay"] * r + cal["by"]
        lo, hi = cal["ay"] * (r + hw) + cal["by"], cal["ay"] * (r - hw) + cal["by"]
        out.append({"x": float(x), "y": float(y), "lo": float(min(lo, hi)), "hi": float(max(lo, hi)),
                    "px": [float(c), float(r)], "px_lo": float(r - hw), "px_hi": float(r + hw),
                    "note": note + ("; ambiguous (curves merge here)" if amb else "")})
    return out

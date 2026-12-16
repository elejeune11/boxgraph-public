"""Reading a trace (action potential, conductance, current against time) of Hodgkin & Huxley
(1952d), where the curve runs above and below the x axis and has near-vertical stretches that a
column-by-column tracker cannot follow.

Calibration is _hh.calibrate (ticks matched to the printed labels; with spec deskew=True the crop
is first rotated straight, _g.straighten). The curve is then found as follows:
- ink without the y axis and everything left of it (right of it for a scale on the right,
  cal y_from_right), without the x axis band (+- axis_margin px,
  default 3), without
  the x tick marks (the columns of the matched tick candidates, +-tick_w/2, from the axis up to
  the longest tick length) and without the caller's exclusion boxes (labels, lettering, other
  traces found by eye on the crop);
- connected components of at least `min_area` pixels are the curve (the drawn line is one or a
  few long components; dust and broken lettering are small);
- at x, the value is the centre of the curve's ink run in the column of x (for a thick line of any
  slope the column cut is centred on the centre line); with several runs in that column the one
  nearest the run of the neighbouring columns is taken (`pick`: 'top', 'bottom' or 'near' a
  hint row in axis units).
The 95% interval is the run half-height + 0.5 px + |slope| x x-misfit + y-misfit, in pixels,
where the slope comes from the runs 4 columns either side. A column with no curve ink (the curve
merged into the x axis band or a removed tick) is reported as not read.
"""
import importlib.util
import math
import os

import numpy as np
from scipy import ndimage as ndi

_s = importlib.util.spec_from_file_location("_g", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_g.py"))
G = importlib.util.module_from_spec(_s)
_s.loader.exec_module(G)
H = G.H


def turn(image, spec):
    """With spec rot90_cw=True (a figure printed sideways) the crop is turned 90 degrees clockwise
    before anything else; every coordinate in the spec is then on the turned crop."""
    if spec.get("rot90_cw"):
        return np.ascontiguousarray(np.rot90(image, -1))
    return image


def unturn(readings, image, spec):
    """Map px of readings on the turned crop back to the crop as rendered (the interval ends,
    horizontal on the page, are dropped from the overlay)."""
    if not spec.get("rot90_cw"):
        return readings
    Hh = image.shape[0]
    for r in readings:
        if r.get("px") is not None:
            col, row = r["px"]
            r["px"] = [row, Hh - 1 - col]
        r.pop("px_lo", None)
        r.pop("px_hi", None)
    return readings


def setup(image, spec):
    image = turn(image, spec)
    img, ang = G.straighten(image, spec)
    cal = H.calibrate(img, spec["XL"], spec["YL"], **spec.get("cal", {}))
    ink = cal.ink.copy()
    r0, r1 = cal.xband
    c0, c1 = cal.yband
    if spec.get("cal", {}).get("y_from_right"):
        ink[:, c0 - 4:] = False      # a scale on the right: drop it and everything right of it
    else:
        ink[:, :c1 + 4] = False
    if spec.get("remove_x_axis", True):
        m = spec.get("axis_margin", 3)
        ink[r0 - m:r1 + m + 1, :] = False
        tw = spec.get("cal", {}).get("tick_w", 30)
        tmax = spec.get("cal", {}).get("tick", (15, 120))[1]
        side = spec.get("cal", {}).get("x_side", "both")
        for xc in cal.xcands:
            a, b = int(xc - tw / 2), int(xc + tw / 2) + 1
            if side in ("above", "both"):
                ink[max(0, r0 - tmax):r0, a:b] = False
            if side in ("below", "both"):
                ink[r1:r1 + tmax, a:b] = False
    for e0, f0, e1, f1 in spec.get("exclude", ()):
        ink[f0:f1, e0:e1] = False
    sl = spec.get("strip_line")
    if sl:
        # a calibration line: the topmost ink run in rows r_lo..r_hi of each column c0..c1, fitted
        # by a quadratic (refitted without runs more than 6 px off), and removed +-half px
        cs, rs = [], []
        for c in range(sl["c0"], sl["c1"]):
            rr = _runs(ink[sl["r_lo"]:sl["r_hi"], c])
            if rr:
                cs.append(c)
                rs.append(sl["r_lo"] + (rr[0][0] + rr[0][1]) / 2)
        cs, rs = np.array(cs, float), np.array(rs, float)
        keep = np.ones(len(cs), bool)
        for _ in range(4):
            co = np.polyfit(cs[keep], rs[keep], 2)
            keep = np.abs(rs - np.polyval(co, cs)) <= 6
        for c in range(sl["c0"], sl["c1"]):
            r = int(round(np.polyval(co, c)))
            ink[max(0, r - sl["half"]):r + sl["half"] + 1, c] = False
    if spec.get("box"):
        b0, q0, b1, q1 = spec["box"]
        keep = np.zeros_like(ink)
        keep[q0:q1, b0:b1] = True
        ink &= keep
    lab, n = ndi.label(ink, structure=np.ones((3, 3)))
    if n:
        area = ndi.sum(ink, lab, index=np.arange(1, n + 1))
        big = np.nonzero(area >= spec.get("min_area", 3000))[0] + 1
        curve = np.isin(lab, big)
    else:
        curve = ink
    return img, ang, cal, curve


def _runs(col):
    out, start = [], None
    for i, v in enumerate(list(col) + [False]):
        if v and start is None:
            start = i
        elif not v and start is not None:
            out.append((start, i - 1))
            start = None
    return out


def ranked(image, at, spec, segments):
    """Read one curve of a family where the curves keep their vertical order within stretches:
    segments are (x_lo, x_hi, rank), rank 1 = the topmost curve run in the column, 2 the next,
    ..., -1 the lowest (the order found by eye on the crop). The value is the centre of that run;
    the interval its half-height + 0.5 px + |slope| x x-misfit + y-misfit, the slope from the
    runs of the same rank 4 columns either side. A run more than 2.5 times the median run of the
    curve's readings (two curves merged) gets a note."""
    orig = image
    img, ang, cal, curve = setup(image, spec)

    def pick(c, rank):
        rr = _runs(curve[:, c]) if 0 <= c < curve.shape[1] else []
        rr = sorted(rr, key=lambda r: r[0])
        if rank > 0:
            return rr[rank - 1] if len(rr) >= rank else None
        return rr[rank] if len(rr) >= -rank else None
    out = []
    for a in at:
        xv = float(a)
        seg = [s for s in segments if s[0] <= xv <= s[1]]
        if not seg:
            out.append({"x": xv, "y": None, "note": "outside the stretches read"})
            continue
        rank = seg[0][2]
        pc = cal.x.to_pixel(xv)
        col = int(math.floor(pc))
        r = pick(col, rank)
        if r is None:
            out.append({"x": xv, "y": None, "note": "fewer curve runs in this column than the rank asked"})
            continue
        lft, rgt = pick(col - 4, rank), pick(col + 4, rank)
        slope = abs((rgt[0] + rgt[1]) - (lft[0] + lft[1])) / 16 if (lft and rgt) else 0.0
        centre = (r[0] + r[1]) / 2 + 0.5
        half = (r[1] - r[0] + 1) / 2
        h = half + 0.5 + slope * cal.xmis + cal.ymis
        y = cal.y.to_value(centre)
        lo, hi = cal.y.to_value(centre - h), cal.y.to_value(centre + h)
        out.append({"x": xv, "y": y, "lo": min(lo, hi), "hi": max(lo, hi), "px": [pc, centre],
                    "px_lo": centre - h, "px_hi": centre + h, "note": "", "_len": r[1] - r[0] + 1, "_slope": slope})
    lens = [o["_len"] / (1 + o["_slope"]) for o in out if "_len" in o]
    med = float(np.median(lens)) if lens else 0
    for o in out:
        if "_len" in o:
            if o["_len"] / (1 + o["_slope"]) > 2.5 * med:
                o["note"] = "run much thicker than the line (curves merged); interval is the whole run"
            del o["_len"], o["_slope"]
    return unturn(G.unrotate(out, turn(orig, spec), ang), orig, spec)


def trace(image, at, spec, hint, merged_factor=1.8, max_gap=80, history=40):
    """Follow one curve column by column from the first x (starting at the run nearest the hint,
    in axis units) to the last, and read it at each x.

    In each column the run overlapping the previous column's run (+-3 px) is taken; with several,
    the one nearest the row predicted by a straight line through the last `history` columns. A
    run longer than merged_factor x the expected cut (line thickness + |slope| per column) is two
    curves merged where they cross: the followed row is then the prediction, kept inside the run,
    and a reading there gets the whole run as its interval, noted. Columns with no overlapping run
    are bridged by the prediction for up to max_gap columns (the run nearest the prediction within
    3 line thicknesses is taken up again); a reading inside a bridged gap is not made."""
    orig = image
    img, ang, cal, curve = setup(image, spec)
    xs = [float(a) for a in at]
    cols = [int(math.floor(cal.x.to_pixel(x))) for x in xs]
    c_start, c_end = min(cols), max(cols)
    step = 1
    first = _runs(curve[:, c_start])
    if not first:
        return G.unrotate([{"x": x, "y": None, "note": "no curve ink where the trace starts"} for x in xs], orig, ang)
    r0 = cal.y.to_pixel(hint)
    run = min(first, key=lambda r: abs((r[0] + r[1]) / 2 - r0))
    thick = run[1] - run[0] + 1
    hist = [(c_start, (run[0] + run[1]) / 2 + 0.5)]
    state = {c_start: (run, False, False)}
    gap = 0
    prev = run
    for c in range(c_start + step, c_end + 1, step):
        rec = hist[-history:]
        if len(rec) >= 2:
            p = np.polyfit([h[0] for h in rec], [h[1] for h in rec], 1)
            pred, slope = float(np.polyval(p, c)), float(p[0])
        else:
            pred, slope = hist[-1][1], 0.0
        rr = _runs(curve[:, c])
        if gap == 0:
            cand = [r for r in rr if r[0] <= prev[1] + 3 and r[1] >= prev[0] - 3]
        else:
            cand = [r for r in rr if abs((r[0] + r[1]) / 2 - pred) <= 3 * thick + abs(slope) * 2]
        if not cand:
            gap += 1
            if gap > max_gap:
                break
            state[c] = (None, False, True)
            hist.append((c, pred))
            continue
        gap = 0
        r = min(cand, key=lambda r: abs((r[0] + r[1]) / 2 + 0.5 - pred))
        expect = thick + abs(slope) + 2
        merged = (r[1] - r[0] + 1) > merged_factor * expect and len(hist) > 5
        centre = min(max(pred, r[0]), r[1]) if merged else (r[0] + r[1]) / 2 + 0.5
        state[c] = (r, merged, False)
        hist.append((c, centre))
        prev = r
        if not merged and abs(slope) < 1:
            thick = 0.9 * thick + 0.1 * (r[1] - r[0] + 1)
    out = []
    for x, c in zip(xs, cols):
        st = state.get(c)
        if st is None or st[0] is None:
            out.append({"x": x, "y": None, "note": "the followed curve is hidden here (gap, axis or label)"})
            continue
        r, merged, _ = st
        lft = state.get(c - 4)
        rgt = state.get(c + 4)
        if lft and rgt and lft[0] and rgt[0]:
            slope = abs((rgt[0][0] + rgt[0][1]) - (lft[0][0] + lft[0][1])) / 16
        else:
            slope = 0.0
        centre = (r[0] + r[1]) / 2 + 0.5
        half = (r[1] - r[0] + 1) / 2
        note = ""
        if merged:
            note = "two curves merged here (crossing); the value is the run centre and the interval the whole run"
        h = half + 0.5 + slope * cal.xmis + cal.ymis
        y = cal.y.to_value(centre)
        lo, hi = cal.y.to_value(centre - h), cal.y.to_value(centre + h)
        out.append({"x": x, "y": y, "lo": min(lo, hi), "hi": max(lo, hi), "px": [cal.x.to_pixel(x), centre],
                    "px_lo": centre - h, "px_hi": centre + h, "note": note})
    return unturn(G.unrotate(out, turn(orig, spec), ang), orig, spec)


def read(image, at, spec, pick="near", hint=None):
    orig = image
    img, ang, cal, curve = setup(image, spec)
    out = []
    prev = None if hint is None else cal.y.to_pixel(hint)
    for a in at:
        xv = float(a)
        pc = cal.x.to_pixel(xv)
        col = int(math.floor(pc))
        rr = _runs(curve[:, col]) if 0 <= col < curve.shape[1] else []
        if not rr:
            out.append({"x": xv, "y": None, "note": "no curve ink in this column (merged with the axis, a tick or a label)"})
            continue
        if pick == "top":
            run = min(rr, key=lambda r: r[0])
        elif pick == "bottom":
            run = max(rr, key=lambda r: r[1])
        else:
            ref = prev if prev is not None else np.mean([(r[0] + r[1]) / 2 for r in rr])
            run = min(rr, key=lambda r: abs((r[0] + r[1]) / 2 - ref))
        centre = (run[0] + run[1]) / 2 + 0.5
        half = (run[1] - run[0] + 1) / 2

        def near(c):
            q = _runs(curve[:, c]) if 0 <= c < curve.shape[1] else []
            if not q:
                return None
            r = min(q, key=lambda r: abs((r[0] + r[1]) / 2 + 0.5 - centre))
            return (r[0] + r[1]) / 2 + 0.5
        lft, rgt = near(col - 4), near(col + 4)
        slope = abs(rgt - lft) / 8 if (lft is not None and rgt is not None) else 0.0
        h = half + 0.5 + slope * cal.xmis + cal.ymis
        y = cal.y.to_value(centre)
        lo, hi = cal.y.to_value(centre - h), cal.y.to_value(centre + h)
        note = "several curve runs in this column; the one nearest the previous reading" if len(rr) > 1 else ""
        out.append({"x": xv, "y": y, "lo": min(lo, hi), "hi": max(lo, hi), "px": [pc, centre],
                    "px_lo": centre - h, "px_hi": centre + h, "note": note})
        prev = centre
    return unturn(G.unrotate(out, turn(orig, spec), ang), orig, spec)

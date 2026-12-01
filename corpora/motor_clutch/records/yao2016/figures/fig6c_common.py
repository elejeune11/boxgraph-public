"""Fig. 6c (p. 7): simulated average force (blue, left axis) and average number of unfolded domains
(orange-red, right axis) of the FL-talin rod against extension; the error bars are s.d.'s. The values
are the vertices of the lines, each with an error bar (no markers).

Calibration, from the image:
- x: the bottom axis line is the longest dark horizontal line; its inward (upward) dark ticks are
  matched left to right to the printed 100, 200, ..., 600 nm;
- left y (blue): the left axis line is the longest blue vertical line on the left; the blue ticks
  standing right of it are matched bottom-up to the printed 10, 20, ..., 60 pN, and the bottom axis
  line's centre row is the printed 0;
- right y (orange-red): the right axis line is the longest orange vertical line on the right; the
  orange ticks standing left of it are matched bottom-up to the printed 2, 4, 6, 8, 10.
Values: each error bar has a horizontal cap at each end, a run of the series colour about one cap
wide whose rows just above and below are free of the colour beside its middle (a line crossing is
not), within 25 % of the commonest cap width (a cap the line runs into is wider and off centre, and
is left out); caps less than half a cap width apart in x belong to one bar. A vertex whose caps are
both merged into the line is not read, nor one with a single cap next to a cap cut by the other line. The bar's ends are the caps' centre
rows; the value is their midpoint (the s.d. bars are symmetric about the mean, as drawn). Where only
one cap shows, the other is hidden in the line: the value is the centre of the line in the cap's
column (the thick run of the colour nearest the cap), and the hidden end is the visible one mirrored
about it (or, when the cap lies within the line, the bar is at most the line's half-width).
Interval: 1.5 px plus the calibration misfit.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402

BLUE, ORANGE = (4, 116, 188), (220, 84, 28)


def _longest_col(mask, cols):
    best = (0, None, None)
    for c in cols:
        for s, e in C.runs(mask[:, c]):
            if e - s > best[0]:
                best = (e - s, c, (s, e))
    return best


def _edge(mask, c, r0, r1, step):
    """The spine's inner edge column (step +1: its right edge; -1: its left edge): the commonest over
    the spine's rows, so a tick standing on it does not count."""
    edges = []
    for r in range(r0, r1):
        k = c
        while 0 <= k + step < mask.shape[1] and mask[r, k + step]:
            k += step
        edges.append(k)
    v, n = np.unique(edges, return_counts=True)
    return int(v[np.argmax(n)])


def calibrate(img):
    dark = C.dark_mask(img, 90)
    blue, orange = C.color_mask(img, BLUE, 50), C.color_mask(img, ORANGE, 50)
    H, W = dark.shape
    # bottom axis line: the lowest row whose longest dark run is long
    rl = np.array([max([e - s for s, e in C.runs(dark[r])] or [0]) for r in range(H)])
    rows = np.nonzero(rl > 0.5 * rl.max())[0]
    xrow = C.runs(np.isin(np.arange(H), rows))[-1]
    xr0, xr1 = xrow[0], xrow[1] - 1
    lw = xr1 - xr0 + 1
    # x ticks: dark runs standing upward on the bottom axis line
    r = xr0 - max(3, lw // 2)
    xt = [(s + e - 1) / 2.0 for s, e in C.runs(dark[r]) if 0.4 * lw <= e - s <= 2 * lw
          and dark[xr0 - 1, (s + e) // 2] and dark[r - 2, (s + e) // 2]]
    # left blue spine and its ticks
    _, bc, (bs, be) = _longest_col(blue, range(0, W // 3))
    b1 = _edge(blue, bc, bs, be, +1)
    on = np.array([blue[rr, b1 + 1:b1 + 1 + lw].all() for rr in range(H)])
    bt = sorted([(s + e - 1) / 2.0 for s, e in C.runs(on) if e - s <= 2 * lw and s < xr0 - lw], reverse=True)
    # right orange spine and its ticks
    _, oc, (os_, oe) = _longest_col(orange, range(2 * W // 3, W))
    o0 = _edge(orange, oc, os_, oe, -1)
    on = np.array([orange[rr, o0 - lw:o0].all() for rr in range(H)])
    ot = sorted([(s + e - 1) / 2.0 for s, e in C.runs(on) if e - s <= 2 * lw and s < xr0 - lw], reverse=True)
    return {"xt": xt, "bt": bt, "ot": ot, "xrow": (xr0, xr1), "lw": lw, "left": b1, "right": o0,
            "blue": blue, "orange": orange}


def axes(img):
    c = calibrate(img)
    xlab = [100.0 * i for i in range(1, 7)]
    if len(c["xt"]) != 6 or len(c["bt"]) < 6 or len(c["ot"]) < 5:
        raise RuntimeError(f"x ticks {c['xt']}, blue ticks {c['bt']}, orange ticks {c['ot']}")
    x = C.Cal(c["xt"], xlab)
    yb = C.Cal([(c["xrow"][0] + c["xrow"][1]) / 2.0] + c["bt"][:6], [0.0] + [10.0 * i for i in range(1, 7)])
    yo = C.Cal(c["ot"][:5], [2.0, 4.0, 6.0, 8.0, 10.0])
    return c, x, yb, yo


def caps(mask, other, lw, c_lo, c_hi, r_hi):
    """Caps: runs of the colour 2-5 line widths wide whose rows lw+2 above and below are free of the
    colour away from the run's middle third, and whose ends do not touch the other series' colour
    (a cap cut by the other line has a false width and centre)."""
    H = mask.shape[0]
    found, cut = [], []
    for r in range(lw + 3, min(r_hi, H - lw - 3)):
        for s, e in C.runs(mask[r, c_lo:c_hi]):
            s, e = s + c_lo, e + c_lo
            if not 1.8 * lw <= e - s <= 5 * lw:
                continue
            if other[r, max(0, s - 4):s].any() or other[r, e:e + 4].any():
                cut.append((s + e - 1) / 2.0)
                continue
            third = (e - s) // 3
            side = list(range(s, s + third)) + list(range(e - third, e))
            if mask[r - lw - 2, side].mean() < 0.15 or mask[r + lw + 2, side].mean() < 0.15:
                found.append((r, (s + e - 1) / 2.0, e - s))
    # merge the rows of one cap
    caps_ = []
    for r, c, w in found:
        for k in caps_:
            if abs(k["c"] - c) < lw and r - k["r1"] <= 2:
                k["r1"] = r
                break
        else:
            caps_.append({"r0": r, "r1": r, "c": c, "w": w})
    caps_ = [k for k in caps_ if k["r1"] - k["r0"] + 1 >= 0.4 * lw]
    # a cap the line runs into is wider and off centre: keep caps within 25 % of the commonest width
    w0 = float(np.median([k["w"] for k in caps_]))
    return [k for k in caps_ if abs(k["w"] - w0) <= 0.25 * w0], w0, cut


def read(img, series):
    c, x, yb, yo = axes(img)
    mask, other, ycal = (c["blue"], c["orange"], yb) if series == "blue" else (c["orange"], c["blue"], yo)
    lw = c["lw"]
    ks, w0, cut = caps(mask, other, lw, c["left"] + 2 * lw, c["right"] - 2 * lw, c["xrow"][0] - 2)
    bars = []
    for k in sorted(ks, key=lambda k: k["c"]):
        if bars and abs(bars[-1][-1]["c"] - k["c"]) < w0 / 2:
            bars[-1].append(k)
        else:
            bars.append([k])
    out = []
    err = 1.5 + ycal.misfit
    for b in bars:
        rows = [(k["r0"] + k["r1"]) / 2.0 for k in b]
        th = max(k["r1"] - k["r0"] + 1 for k in b)
        col = float(np.mean([k["c"] for k in b]))
        top, bot = min(rows), max(rows)
        mid = (top + bot) / 2.0
        note = f"{len(b)} cap(s) at rows {[round(r, 1) for r in rows]}"
        if len(b) == 1 and any(abs(k - col) < w0 for k in cut):
            continue   # its other cap is cut by the other line: its ends and value are not known
        if len(b) == 1:
            # the other cap is hidden in the line: the value is the line's centre in this column
            runs = C.thick_line_rows(mask, int(round(col)), max(3, int(0.6 * lw)))
            if not runs:
                continue
            centre, half = min(runs, key=lambda r: abs(r[0] - mid))
            cap = mid
            if abs(cap - centre) <= half + th / 2.0:
                d = max(abs(cap - centre), th / 2.0)
                note += f"; one cap, within the line (centre row {centre:.1f}): bar at most the line's half-width"
            else:
                d = abs(cap - centre)
                note += f"; one cap, the other hidden in the line: value at the line's centre row {centre:.1f}, " \
                        f"other end mirrored"
            mid, top, bot = centre, centre - d, centre + d
        elif len(b) > 2:
            note += "; more than two caps: the outermost are the bar's ends"
        v = ycal.val(mid)
        a, bb = ycal.val(mid - err), ycal.val(mid + err)
        hi, lo = ycal.val(top), ycal.val(bot)
        hi_o, lo_o = ycal.val(top - err), ycal.val(bot + err)
        out.append({"x": float(x.val(col)), "y": float(v), "lo": float(min(a, bb)), "hi": float(max(a, bb)),
                    "px": [col, mid], "bar_lo": float(lo), "bar_hi": float(hi),
                    "bar_lo_outer": float(lo_o), "bar_hi_outer": float(hi_o), "px_lo": bot, "px_hi": top,
                    "note": f"{series}: {note}; x {x}; y {ycal}"})
    return out

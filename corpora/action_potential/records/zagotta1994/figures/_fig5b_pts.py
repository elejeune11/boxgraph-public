"""Fig. 5 B (PDF p. 12): the symbols, the two forward rates of Scheme V fitted to the activation of
five patches (one symbol shape per patch): unfilled symbols the faster rate, filled the slower.
Calibration: Cal5 of fig5b_lines.py (log10 y from the axis ticks 600 ... 10000, x 0 ... 80 mV).

Filled symbols (squares, triangles, diamonds, circles, bow-ties) are ink farther than `core` px
from paper (the distance transform): the fitted lines and the outlines of unfilled symbols are
thinner than 2 core, the filled symbols are not. Each group of such ink is one symbol, its centre
the middle of its deepest pixels; two groups closer than two symbol radii are one symbol (a
bow-tie's two halves, or a symbol on the line). Symbols drawn over each other in one column merge
into one group taller than a symbol and are read as one, with the interval widened to the group's
height.

Unfilled symbols are the paper enclosed by ink (holes) of a symbol's size inside the plot: 60 to
1500 px, at most 48 px across, neither dimension more than 2.6 times the other. A bow-tie encloses
two small triangles side by side: holes whose centres are within 26 px of each other are one symbol
at their joint centre. A hole of an unfilled symbol overdrawn by another, or cut by the fitted
line, no longer closes and that symbol is not found.

The two drawn fit lines are found as straight lines from the columns where exactly two thin ink
runs stand; a filled symbol nearer the upper line than the lower (thick ink where unfilled outlines
of the faster rate overlap) and an unfilled one nearer the lower line (a gap closed among filled
symbols of the slower rate) are left out: the legend says the unfilled symbols are the faster rate.

A symbol's centre is placed to about 4 px; with the calibration misfit that is its interval. The
x is the column's voltage, not rounded to the 5 mV steps of the protocol."""
import importlib.util
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

_spec = importlib.util.spec_from_file_location("zag_fig5b_lines", Path(__file__).with_name("fig5b_lines.py"))
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)
F = L.F


def _x(cal, col):
    return float(cal.xa + cal.xb * col)


def _interior(cal):
    H, W = cal.ink.shape
    m = np.zeros((H, W), bool)
    rows = np.arange(H)
    for r in range(H):
        if r >= cal.xa0 - 2:
            break
        c = int(round(cal.axis_col(r))) + 3
        m[r, c:] = True
    return m


def _lines(cal):
    """the two drawn fit lines as straight lines row = a + b col, from the columns where exactly two
    ink runs stand inside the plot (fitted three times, dropping columns more than 6 px off)"""
    W = cal.ink.shape[1]
    inside = _interior(cal)
    up, lo = [], []
    for c in range(0, W, 3):
        v = cal.ink[:cal.xa0 - cal.lw - 2, c] & inside[:cal.xa0 - cal.lw - 2, c]
        rs = [(s, e) for s, e in F.runs(v) if 3 <= e - s <= 20]
        if len(rs) == 2 and len(F.runs(v)) == 2:
            up.append((c, (rs[0][0] + rs[0][1] - 1) / 2.0))
            lo.append((c, (rs[1][0] + rs[1][1] - 1) / 2.0))
    fits = []
    for pts in (up, lo):
        p = np.array(pts)
        keep = np.ones(len(p), bool)
        for _ in range(3):
            b, a = np.polyfit(p[keep, 0], p[keep, 1], 1)
            keep = np.abs(p[:, 1] - (a + b * p[:, 0])) <= 6
        fits.append((a, b))
    return fits


def _side(fits, row, col):
    """'fast' when the symbol is nearer the upper line, 'slow' when nearer the lower"""
    (a1, b1), (a2, b2) = fits
    return "fast" if abs(row - (a1 + b1 * col)) < abs(row - (a2 + b2 * col)) else "slow"


def _point(cal, row, col, err, note):
    y = cal.y(row)
    return {"x": _x(cal, col), "y": y, "lo": cal.y(row + err), "hi": cal.y(row - err),
            "px": [float(col), float(row)], "px_lo": row - err, "px_hi": row + err, "note": note}


def filled(image, core=7.0, min_R=13.0):
    cal = L.Cal5(image)
    inside = _interior(cal)
    edt = ndi.distance_transform_edt(cal.ink)
    lab, n = ndi.label((edt > core) & inside)
    groups = []
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        m = lab[sl] == i
        if m.sum() < 15:
            continue
        d = edt[sl] * m
        R = float(d.max())
        if R < min_R:  # where unfilled outlines cross each other or the line
            continue
        rr, cc = np.nonzero(d >= R - 1.5)
        rr0, cc0 = np.nonzero(m)
        groups.append(dict(row=float(rr.mean() + sl[0].start), col=float(cc.mean() + sl[1].start), R=R,
                           h=int(rr0.max() - rr0.min() + 1) + 2 * int(core)))
    keep = []
    for g in sorted(groups, key=lambda g: -g["R"]):
        if all((g["row"] - k["row"]) ** 2 + (g["col"] - k["col"]) ** 2 > (2 * k["R"]) ** 2 for k in keep):
            keep.append(g)
    out = []
    fits = _lines(cal)
    for g in sorted(keep, key=lambda g: (g["col"], g["row"])):
        if _side(fits, g["row"], g["col"]) != "slow":
            continue  # thick ink among the unfilled symbols of the faster rate (outlines drawn over each other)
        tall = g["h"] > 60
        err = 4.0 + cal.mis + (g["h"] / 2.0 - 20 if tall else 0.0)
        note = f"filled symbol at column {g['col']:.0f}, row {g['row']:.0f}, depth {g['R']:.0f} px"
        if tall:
            note += f"; a group {g['h']} px tall (symbols drawn over each other), read as one"
        out.append(_point(cal, g["row"], g["col"], err, note))
    return out


def unfilled(image):
    cal = L.Cal5(image)
    inside = _interior(cal)
    holes = ndi.binary_fill_holes(cal.ink) & ~cal.ink & inside
    edt = ndi.distance_transform_edt(cal.ink)
    lab, n = ndi.label(holes)
    hs = []
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        m = lab[sl] == i
        a = int(m.sum())
        h, w = m.shape
        if 60 <= a <= 3000 and max(h, w) <= 70 and max(h, w) <= 2.6 * min(h, w):
            # an outline is thin: the ink around the hole (within 8 px) is mostly near paper.
            # A gap left between filled symbols drawn over each other is walled by thick ink.
            r0, r1 = max(sl[0].start - 9, 0), sl[0].stop + 9
            c0, c1 = max(sl[1].start - 9, 0), sl[1].stop + 9
            big = np.zeros((r1 - r0, c1 - c0), bool)
            big[sl[0].start - r0:sl[0].stop - r0, sl[1].start - c0:sl[1].stop - c0] = m
            ring = ndi.binary_dilation(big, iterations=8) & cal.ink[r0:r1, c0:c1]
            if not ring.any() or float(np.median(edt[r0:r1, c0:c1][ring])) > 5:
                continue
            rr, cc = np.nonzero(m)
            hs.append(dict(row=float(rr.mean() + sl[0].start), col=float(cc.mean() + sl[1].start), a=a))
    used, out = set(), []
    fits = _lines(cal)
    for i, h in enumerate(hs):
        if i in used:
            continue
        # a bow-tie: two triangular holes side by side (same row within 8 px, at most 40 px apart)
        # (or one outline split in two by the fitted line: same column within 6 px, at most 22 px apart)
        mates = [j for j, g in enumerate(hs) if j != i and j not in used and
                 ((abs(g["row"] - h["row"]) <= 8 and abs(g["col"] - h["col"]) <= 40) or
                  (abs(g["col"] - h["col"]) <= 6 and abs(g["row"] - h["row"]) <= 22))]
        grp = [h] + [hs[j] for j in mates]
        used |= {i, *mates}
        row = float(np.mean([g["row"] for g in grp]))
        col = float(np.mean([g["col"] for g in grp]))
        if _side(fits, row, col) != "fast":
            continue  # a gap closed among the filled symbols of the slower rate
        note = f"unfilled symbol at column {col:.0f}, row {row:.0f}" + (
            f", {len(grp)} enclosed holes (a bow-tie, or an outline cut by the line)" if len(grp) > 1 else "")
        out.append(_point(cal, row, col, 4.0 + cal.mis, note))
    return sorted(out, key=lambda o: (o["x"], o["y"]))

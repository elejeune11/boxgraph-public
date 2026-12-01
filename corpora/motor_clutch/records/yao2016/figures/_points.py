"""Open-circle data points with vertical error bars of the same colour.

Points: rings of the series colour found by ring matching (_common.find_rings); a ring partly hidden
under other series' colours or dark ink still counts, but its own colour must show in at least
`min_sectors` (11) of 16 sectors around it: this series' line and stem crossing another series' circle
cover about 9. A circle hidden further than that is not read. A series has one point per x position:
of rings less than R apart in x the one whose own colour shows in most sectors is kept.
Error bars: from the ring's top (bottom) edge, the vertical stem of the series colour is followed up
(down) through the ring's centre column, bridging gaps of up to `gap` px. The stem ends at the cap's
outer edge; the bar end is taken half a line width inside it (the cap's centre line). A stem that does
not leave the ring is reported as at most the ring ("within the marker"). The value's own interval is
the ring-centre uncertainty (`err_px`, 1 px for a vector figure, plus the calibration misfit); the
ends' outer interval adds that and 0.5 px more.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402


def stem_width(mask, col, r0, r1):
    ws = []
    for r in range(int(min(r0, r1)), int(max(r0, r1))):
        row = mask[r, max(0, col - 15):col + 16]
        if row.any():
            runs = C.runs(row)
            ws += [e - s for s, e in runs if s <= 15 < e or abs((s + e) / 2 - 15) < 4]
    return float(np.median(ws)) if ws else 0.0


def walk(mask, col, start, step, gap, band):
    H = mask.shape[0]
    on = mask[:, max(0, col - band):col + band + 1].any(axis=1)
    r, last, miss = start, None, 0
    while 0 <= r < H and miss <= gap:
        if on[r]:
            last, miss = r, 0
        else:
            miss += 1
        r += step
    return last


def own_sectors(own, col, row, R, n=16, half=2.5):
    """In how many of n equal sectors of the ring's annulus at least half the pixels are own colour."""
    H, W = own.shape
    k = 0
    for i in range(n):
        a0 = 2 * math.pi * i / n
        hits = tot = 0
        for a in np.linspace(a0, a0 + 2 * math.pi / n, 6, endpoint=False):
            for rr in np.linspace(R - half, R + half, 4):
                r, c = int(round(row - rr * math.sin(a))), int(round(col + rr * math.cos(a)))
                if 0 <= r < H and 0 <= c < W:
                    tot += 1
                    hits += bool(own[r, c])
        k += tot > 0 and hits >= 0.5 * tot
    return k


def read_series(img, xcal, ycal, colour, others, R, box, tol=60.0, gap=3, band=2, own_min=0.5,
                thr=0.85, min_sectors=11, err_px=1.0, label=""):
    """Every open circle of `colour` inside box (c0, r0, c1, r1), with its error bar."""
    own = C.color_mask(img, colour, tol)
    occ = C.dark_mask(img, 110)
    for o in others:
        occ |= C.color_mask(img, o, tol)
    rings = C.find_rings(own, occ, R, own_min=own_min, thr=thr, box=box, min_sep=int(1.2 * R))
    kept = []
    for g in rings:
        g["sectors"] = own_sectors(own, g["col"], g["row"], R)
        if g["sectors"] >= min_sectors:   # else: lines or stems of this colour crossing another circle
            kept.append(g)
    # one series has one point per x position: of rings less than R apart in x, keep the one whose
    # own colour shows best (a ring found on this series' error bar cap or line scores lower)
    kept.sort(key=lambda g: (-g["sectors"], -g["own"], -g["score"]))
    rings = []
    for g in kept:
        if all(abs(g["col"] - h["col"]) >= R for h in rings):
            rings.append(g)
    out = []
    for g in rings:
        col, row = int(round(g["col"])), g["row"]
        up = walk(own, col, int(row - R - 3), -1, gap, band)
        dn = walk(own, col, int(row + R + 3), +1, gap, band)
        top_ring, bot_ring = row - R, row + R
        lw = stem_width(own, col, row - R - 1, max(up or 0, 0)) if up is not None and up < row - R - 4 else 3.0
        notes = []
        if up is None or up >= top_ring - 4:
            hi_px, notes = top_ring, notes + ["upper end within the marker: at most the marker"]
        else:
            hi_px = up + lw / 2.0
        if dn is None or dn <= bot_ring + 4:
            lo_px, notes = bot_ring, notes + ["lower end within the marker: at most the marker"]
        else:
            lo_px = dn - lw / 2.0
        err = err_px + ycal.misfit
        y = ycal.val(row)
        a, b = ycal.val(row - err), ycal.val(row + err)
        hi, lo = ycal.val(hi_px), ycal.val(lo_px)
        hi_o, lo_o = ycal.val(hi_px - 0.5 - err), ycal.val(lo_px + 0.5 + err)
        out.append({"x": float(xcal.val(g["col"])), "y": float(y), "lo": float(min(a, b)), "hi": float(max(a, b)),
                    "px": [g["col"], row], "bar_lo": float(min(lo, hi)), "bar_hi": float(max(lo, hi)),
                    "bar_lo_outer": float(min(lo_o, hi_o)), "bar_hi_outer": float(max(lo_o, hi_o)),
                    "px_lo": lo_px, "px_hi": hi_px,
                    "note": "; ".join([f"{label} circle, ring score {g['score']:.2f} ({g['own']:.2f} own colour, "
                                       f"{g['sectors']} of 16 sectors)"]
                                      + notes + [f"x {xcal}; y {ycal}"])})
    return sorted(out, key=lambda d: d["x"])

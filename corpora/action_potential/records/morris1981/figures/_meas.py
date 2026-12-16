"""Shared reading code for the measured voltage records (Figs. 2a, 3a, 3c, 4) and Fig. 3d.

The method is that of _lib.py (axis lines, tick chains, runs of ink per column), loaded here as a
private copy whose `calibrate` is replaced by the one below. It differs in three ways:
- a tick candidate is kept only where it lies a whole number (>= 1) of tick spacings from its axis
  line (within 10% of a spacing). In these records the vertical edge of a trace at the stimulus
  onset stands a few pixels from the y axis, and the x axis line runs past its last tick; both were
  taken for ticks by the chain search and shifted the numbering;
- options `fill` (share of the band beside the axis that must be ink for a line to count as tick
  ink; 0.3 as in _lib) and `tick_min` (a tick run may be up to max(3 axis line widths, tick_min)
  long). Fig. 4 uses 0.5 and 16 px: its axis lines are thin and the scan's blur at a tick's root
  widened the ticks past the _lib limits. Figs. 2a, 3a, 3c, 3d use the _lib values.
"""
import importlib.util
import os

import numpy as np

_spec = importlib.util.spec_from_file_location("_lib_meas", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)


def _on_grid(ch, origin):
    if len(ch) < 2:
        return ch
    d = float(np.median(np.diff(ch)))
    out = []
    for p in ch:
        k = abs(p - origin) / d
        if round(k) >= 1 and abs(k - round(k)) < 0.1:
            out.append(p)
    return out


def calibrate(image, xticks, yticks, yside="both", xside="both", tick_len=None, fill=0.3, tick_min=0):
    ink = L.ink_mask(image)
    H, W = ink.shape
    Ln, ycol, ya, yb = L._longest(ink, 0, 0, int(0.45 * W))
    ycols = [c for c in range(max(ycol - 40, 0), min(ycol + 40, W))
             if any(b - a > 0.5 * Ln for a, b in L._runs(ink[:, c]))]
    yc0, yc1 = min(ycols), max(ycols)
    segs = L._runs(ink[:, yc0:yc1 + 1].any(axis=1))
    merged = []
    for a, b in segs:
        if merged and a - merged[-1][1] <= 40:
            merged[-1] = (merged[-1][0], b)
        else:
            merged.append((a, b))
    ya, yb = next((a, b) for a, b in merged if a <= ya and b >= yb)
    lo_r, hi_r = max((ya + yb) // 2, 0), min(yb + 60, H)
    counts = ink[lo_r:hi_r, yc1 + 1:].sum(axis=1)
    xrow = lo_r + int(np.argmax(counts))
    xrows = [r for r in range(lo_r, hi_r) if counts[r - lo_r] > 0.6 * counts.max()]
    xrows = [r for r in xrows if abs(r - xrow) < 30]
    if len(xrows) > 2.5 * (yc1 - yc0 + 1):
        xrows = [r for r in xrows if counts[r - lo_r] > 0.85 * counts.max()]
    xr0, xr1 = min(xrows), max(xrows)
    xb = yc1 + 1 + int(np.flatnonzero(ink[xr0:xr1 + 1, yc1 + 1:].any(axis=0)).max())
    lw = max(yc1 - yc0 + 1, 2)
    tl = tick_len or int(round(1.5 * lw))
    off = 2

    # a line counts as tick ink where more than half the band is ink (_lib uses 30%; the scan's
    # blur at a tick's root then widens the tick beyond its drawn thickness, Fig. 4biii)
    def band(lo, hi, axis):
        if axis == 0:
            lo, hi = max(lo, 0), min(hi, W)
            return ink[:, lo:hi].sum(axis=1) > fill * (hi - lo)
        lo, hi = max(lo, 0), min(hi, H)
        return ink[lo:hi, :].sum(axis=0) > fill * (hi - lo)
    left = band(yc0 - off - tl, yc0 - off, 0)
    right = band(yc1 + 1 + off, yc1 + 1 + off + tl, 0)
    sel = {"left": left, "right": right, "both": left & right}[yside]
    sel[xr0 - off:] = False
    ycen, xcen = (yc0 + yc1) / 2.0, (xr0 + xr1) / 2.0
    # a tick may be drawn thicker than a thin axis line (Fig. 4biii): allow at least 16 px
    tmax = max(3 * lw, tick_min)
    ycands = [(a + b - 1) / 2.0 for a, b in L._runs(sel) if b - a < tmax]
    ych = _on_grid(L._chain(ycands, 0), xcen)
    below = band(xr1 + 1 + off, xr1 + 1 + off + tl, 1)
    above = band(xr0 - off - tl, xr0 - off, 1)
    selx = {"below": below, "above": above, "both": below & above}[xside]
    selx[: yc1 + off] = False
    xcands = [(a + b - 1) / 2.0 for a, b in L._runs(selx) if b - a < tmax]
    xch = _on_grid(L._chain(xcands, 0), ycen)
    if len(ych) < 2 or len(xch) < 3:
        raise RuntimeError(f"tick chains too short: y {ych} from {ycands}; x {xch} from {xcands}")
    # spacing from the axis line: the chain may have gaps (a tick hidden by a trace)
    dy = float(np.median([abs(xcen - p) / max(round(abs(xcen - p) / np.median(np.diff(ych))), 1) for p in ych])) if len(ych) > 1 else abs(xcen - ych[0])
    dx = float(np.median([abs(p - ycen) / max(round(abs(p - ycen) / np.median(np.diff(xch))), 1) for p in xch]))
    yv = [yticks[0] + yticks[1] * round((xcen - p) / dy) for p in ych]
    xv = [xticks[0] + xticks[1] * round((p - ycen) / dx) for p in xch]
    xch, xt = [ycen] + list(xch), [xticks[0]] + xv
    ych, yt = list(ych) + [xcen], yv + [yticks[0]]
    xs, xi = np.polyfit(xch, xt, 1)
    ys, yi = np.polyfit(ych, yt, 1)
    xmis = float(np.max(np.abs(np.array(xt) - (xi + xs * np.array(xch))) / abs(xs)))
    ymis = float(np.max(np.abs(np.array(yt) - (yi + ys * np.array(ych))) / abs(ys)))
    sides_y = {"left": 0, "right": 1, "both": 1}[yside]
    sides_x = {"below": 0, "above": 1, "both": 1}[xside]
    top = max(min(ya, int(min(ych[:-1])) - int(dy)), 0)
    box = (yc1 + 1 + off + sides_y * tl, top, xb, xr0 - off - sides_x * tl)
    return dict(ink=ink, xs=xs, xi=xi, ys=ys, yi=yi, xmis=max(xmis, 0.5), ymis=max(ymis, 0.5),
                lw=lw, box=box, axis_col=(yc0, yc1), axis_row=(xr0, xr1), tl=tl,
                xticks_px=xch, yticks_px=ych)


L.calibrate = calibrate


def read_runs(image, at, xticks, yticks, pick, n, yside, xside, solid_w=0.25):
    return L.read_runs(image, at, xticks, yticks, pick=pick, n=n, yside=yside, xside=xside, solid_w=solid_w)

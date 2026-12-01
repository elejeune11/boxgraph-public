"""Histograms and bar charts drawn as filled bars with a dark outline inside a framed (boxed) axis.

Calibration, all from the image:
- the frame: the outermost long dark vertical lines (left, right) and horizontal lines (top, bottom);
- x: the left and right frame lines stand for the axis limits printed under them (the caller gives
  the two labels it matched), and each interior label is matched to the inward tick nearest to where
  the frame-only calibration puts it (searched on the top frame, else the bottom one, as bars hide bottom ticks; the tick taken as the
  centre of the short dark run of about one line width standing on the frame); a straight line is then
  fitted through all of them and the largest misfit reported;
- y: the bottom frame line stands for the label printed beside it (0), inward ticks on the left frame
  are matched bottom-up to the given labels, and, when the caller says so, the top frame line to the
  label printed at it.
Bars: a column belongs to a bar when ink (dark outline or grey fill) stands on the bottom frame line.
The bins are a regular grid: its width and phase are those that best line up the middles of the
narrow gaps between adjacent fills (shared outlines, i.e. bin edges) and the middles of fills standing
alone (bin centres), refined by least squares (misfit reported). A bin's value is the centre of the dark outline at its top (median over the middle 60 % of
the bin's columns, taking the top that most columns agree on within 2 px among the columns whose top dark run is one
outline thick, so a dashed line or a tick drawn across it does not count); a bin of the grid with
no ink above the frame line is 0 and says so. The 95 % interval is the outline half-thickness (where
the value sits within the drawn line), 1 px of rendering and the calibration misfit.
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402


LAST = {}   # the bar geometry of the last reading, for a person checking it


def _longest(v):
    r = C.runs(v)
    return max((e - s for s, e in r), default=0)


def frame(dark, frac=0.8):
    """(left, right) column ranges and (top, bottom) row ranges of the frame lines: the outermost
    columns and rows whose longest unbroken dark run exceeds `frac` of the longest (so text, such
    as a rotated axis title, does not count)."""
    cs = np.array([_longest(dark[:, c]) for c in range(dark.shape[1])])
    rs = np.array([_longest(dark[r, :]) for r in range(dark.shape[0])])
    vr = C.runs(cs > frac * cs.max())
    hr = C.runs(rs > frac * rs.max())
    return (vr[0], vr[-1]), (hr[0], hr[-1])


def _tick_centre_x(dark, row_from, step, c_guess, half, lw, search):
    """Column centre of a short dark run of width ~lw standing on a horizontal frame line, searched
    within +-search px of c_guess. row_from is the first row off the line, step the direction inward."""
    best = None
    r = row_from + step * max(2, int(0.3 * lw))
    c0, c1 = int(c_guess - search), int(c_guess + search) + 1
    for s, e in C.runs(dark[r, c0:c1]):
        w = e - s
        if not 0.5 * lw <= w <= 1.8 * lw:
            continue
        c = c0 + (s + e - 1) / 2.0
        # a tick stands on the frame: dark in its centre column all the way from the frame to 0.6 lw
        rows = [row_from + step * k for k in range(0, max(3, int(0.6 * lw)))]
        if not all(dark[rr, int(round(c))] for rr in rows):
            continue
        if best is None or abs(c - c_guess) < abs(best - c_guess):
            best = c
    return best


def calibrate(img, xframe, xlabels, ylabels, ybottom=0.0, ytop=None, dark_thr=90, search_frac=0.04,
              yframe_frac=0.5):
    dark = C.dark_mask(img, dark_thr)
    (L, R), (T, B) = frame(dark, yframe_frac)
    lw = int(round(np.median([L[1] - L[0], R[1] - R[0], T[1] - T[0], B[1] - B[0]])))
    lc, rc = (L[0] + L[1] - 1) / 2.0, (R[0] + R[1] - 1) / 2.0
    tc, bc = (T[0] + T[1] - 1) / 2.0, (B[0] + B[1] - 1) / 2.0
    # x
    px, val = [lc, rc], [xframe[0], xframe[1]]
    b0 = (rc - lc) / (xframe[1] - xframe[0])
    for v in xlabels:
        g = lc + (v - xframe[0]) * b0
        c = None
        for row_from, step in ((T[1], 1), (B[0] - 1, -1)):   # the top frame first: bars hide bottom ticks
            c = _tick_centre_x(dark, row_from, step, g, None, lw, search_frac * (rc - lc))
            if c is not None:
                break
        if c is None:
            raise RuntimeError(f"no x tick near {v} (column {g:.0f})")
        px.append(float(c))
        val.append(v)
    xcal = C.Cal(px, val)
    # y: ticks inward of the left frame, bottom up
    pyx, pyv = [bc], [ybottom]
    if ylabels:
        cand = []
        for r in range(T[1] + lw, B[0] - lw):
            c = L[1]
            while c < dark.shape[1] and dark[r, c]:
                c += 1
            cand.append(c - L[1] >= lw)
        rows = [T[1] + lw + (s + e - 1) / 2.0 for s, e in C.runs(np.array(cand)) if e - s <= 1.8 * lw]
        rows = sorted(rows, reverse=True)
        if len(rows) < len(ylabels):
            raise RuntimeError(f"y ticks {np.round(rows).tolist()} for labels {ylabels}")
        pyx += rows[:len(ylabels)]
        pyv += list(ylabels)
    if ytop is not None:
        pyx.append(tc)
        pyv.append(ytop)
    ycal = C.Cal(pyx, pyv)
    return {"x": xcal, "y": ycal, "L": L, "R": R, "T": T, "B": B, "lw": lw, "dark": dark}


def read(img, cal, fill_max=200, fill_min=None, edge_frac=0.0, fill_spread=60, note=""):
    """Read every bin of the histogram: see the module docstring."""
    dark = cal["dark"]
    L, R, T, B = cal["L"], cal["R"], cal["T"], cal["B"]
    g = img.astype(int)
    ink = g.max(axis=2) < fill_max
    spread = g.max(axis=2) - g.min(axis=2)
    fill = ink & ~dark & (spread < fill_spread)   # grey fill by default; a coloured one when allowed
    if fill_min is not None:
        fill &= g.max(axis=2) > fill_min
    # the fill is one flat grey: keep only pixels within 10 levels of its commonest value inside the
    # frame, so the grey edge of a dark line (anti-aliasing, or blur in a raster) is not fill
    inner = fill[T[1]:B[0], L[1]:R[0]]
    gv = g.max(axis=2)[T[1]:B[0], L[1]:R[0]][inner]
    if gv.size:
        mode = np.bincount(gv).argmax()
        fill &= np.abs(g.max(axis=2) - mode) <= 10
    from scipy import ndimage
    fill = ndimage.binary_opening(fill, structure=np.ones((3, 3), bool))  # no anti-aliased edges
    c_lo, c_hi = L[1] + cal["lw"], R[0] - cal["lw"]
    base = B[0] - 1                       # first row above the bottom frame line
    # the frame line's own anti-aliased (or, in a raster, blurred) edge is not a bar
    edge = base - max(4, int(round(edge_frac * cal["lw"])))
    # ink top and outline thickness per column
    top = np.full(img.shape[1], np.nan)
    thick = np.full(img.shape[1], np.nan)
    has_fill = np.zeros(img.shape[1], bool)
    for c in range(c_lo, c_hi):
        r = base
        while r > T[1] and ink[r, c]:
            r -= 1
        t = r + 1                          # top row of the ink standing on the frame
        if t > edge:
            top[c] = np.nan
            continue
        fr = np.nonzero(fill[t:edge + 1, c])[0]
        if len(fr):
            # the bar's own top: the outline standing on the topmost fill pixel (a dashed line or
            # a tick drawn across the bar stands above the fill and is not followed)
            ftop = t + int(fr[0])
            r = ftop - 1
            while r > T[1] and ink[r, c] and not fill[r, c]:
                r -= 1
            t = r + 1
            has_fill[c] = True
            top[c], thick[c] = t, ftop - t
            continue
        r2 = t
        while r2 <= base and dark[r2, c]:
            r2 += 1
        top[c], thick[c] = t, r2 - t
    lwb = np.nanmedian(thick[has_fill])    # bar outline thickness, over columns with fill under it
    segs = [(s, e) for s, e in C.runs(has_fill) if e - s >= 3]
    wmed = np.median([e - s for s, e in segs])
    segs = [(s, e) for s, e in segs if e - s >= 0.25 * wmed]   # slivers of fill beside a line
    # bin edges: the middle of each narrow gap between two fills (the shared outline); bin centres:
    # the middle of each fill standing alone (wide gaps on both sides)
    gap_max = 3.0 * lwb + 4
    edges, cens = [], []
    for i, (s, e) in enumerate(segs):
        if i + 1 < len(segs) and segs[i + 1][0] - e <= gap_max:
            edges.append((e - 1 + segs[i + 1][0]) / 2.0)
        left_open = i == 0 or s - segs[i - 1][1] > gap_max
        right_open = i + 1 == len(segs) or segs[i + 1][0] - e > gap_max
        if left_open and right_open:
            cens.append((s + e - 1) / 2.0)
    LAST.update(segs=segs, edges=edges, cens=cens, lwb=lwb)
    pts = np.array(edges + cens)
    phase0 = np.array([0.0] * len(edges) + [0.5] * len(cens))
    widths = [e - s for s, e in segs]
    d_lo, d_hi = 0.5 * min(widths), max(widths) + 2 * gap_max
    best = None
    for dd in np.linspace(d_lo, d_hi, 4000):
        z = np.exp(2j * np.pi * (pts / dd - phase0))
        sc = abs(z.mean())
        best = (sc, dd) if best is None or sc > best[0] else best
    # the largest width as coherent as the best (a half-width is coherent too)
    dk = best[1]
    for dd in np.linspace(d_lo, d_hi, 4000):
        if abs(np.exp(2j * np.pi * (pts / dd - phase0)).mean()) >= best[0] - 0.02:
            dk = max(dk, dd)
    # refine by least squares on the integer positions
    p0 = pts[0] - phase0[0] * dk
    kk = np.round((pts - p0) / dk - phase0) + phase0
    dk, e0 = np.polyfit(kk, pts, 1)
    r = np.abs(pts - (e0 + dk * kk))
    keep = r <= 0.15 * dk                   # a fill split by a drawn line is not an edge
    n_out = int((~keep).sum())
    dk, e0 = np.polyfit(kk[keep], pts[keep], 1)
    resid = float(np.max(np.abs(pts[keep] - (e0 + dk * kk[keep]))))
    a = e0 + 0.5 * dk                       # a bin centre
    k_first = int(np.ceil((segs[0][0] - a) / dk - 0.5))
    k_last = int(np.floor((segs[-1][1] - 1 - a) / dk + 0.5))
    kmin, kmax = k_first, k_last
    # extend the grid to tiny bars (no fill visible) next to the outermost filled ones
    def height(kk):
        c0, c1 = a + dk * (kk - 0.3), a + dk * (kk + 0.3)
        cols = [c for c in range(int(np.ceil(c0)), int(np.floor(c1)) + 1) if c_lo <= c < c_hi]
        tt = top[cols]
        return cols, tt
    # every bin of the grid inside the frame with ink standing on the frame line counts
    k_lo = int(np.ceil((c_lo - a) / dk + 0.5))
    k_hi = int(np.floor((c_hi - a) / dk - 0.5))
    inked = [kk for kk in range(k_lo, k_hi + 1) if np.mean(~np.isnan(height(kk)[1])) >= 0.5]
    if inked:
        kmin, kmax = min(kmin, min(inked)), max(kmax, max(inked))
    xs, ys = cal["x"], cal["y"]
    err_px = lwb / 2.0 + 1.0 + ys.misfit
    out = []
    for kk in range(kmin, kmax + 1):
        cc = a + dk * kk
        cols, tt = height(kk)
        x = float(xs.val(cc))
        frac_ink = np.mean(~np.isnan(tt))
        if frac_ink < 0.5:
            out.append({"x": x, "y": 0.0, "lo": 0.0, "hi": float(abs(ys.b) * err_px),
                        "px": [cc, (B[0] + B[1] - 1) / 2.0],
                        "note": f"bin {kk - kmin + 1}: no bar drawn (no ink above the frame line); {note}"})
            continue
        th = thick[cols]
        ok = ~np.isnan(tt) & (np.abs(th - lwb) <= 4)   # columns whose top is one outline, not a dash
        tv = tt[ok] if ok.sum() >= 3 else tt[~np.isnan(tt)]
        votes = [(np.abs(tv - v) <= 2).sum() for v in tv]
        best = tv[int(np.argmax(votes))]
        agree = tv[np.abs(tv - best) <= 2]
        t = float(np.median(agree))      # the top most columns of the bin agree on
        row = t + (lwb - 1) / 2.0
        y = float(ys.val(row))
        lo, hi = float(ys.val(row + err_px)), float(ys.val(row - err_px))
        out.append({"x": x, "y": y, "lo": min(lo, hi), "hi": max(lo, hi), "px": [cc, row],
                    "px_lo": row + err_px, "px_hi": row - err_px,
                    "note": f"bin {kk - kmin + 1} of width {abs(xs.b * dk):.3g} (grid fit misfit {resid:.1f} px, {n_out} of {len(pts)} points off the grid left out); "
                            f"outline {lwb:.0f} px; {C.cal_note(cal)}; {note}"})
    return out

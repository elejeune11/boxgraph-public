"""Hatched-bar histograms (vandenberg1991 Figs. 9 and 3): reading bar tops and SD error bars.

Shared pieces, all from the image:
- a dark mask at the scan's own threshold, and a local "fill" density (the share of dark pixels
  in a 9 x 9 neighbourhood): a cross-hatched bar is about half dark, paper is not, and a single
  line fills at most a third of the window;
- bar edges: columns dark over nearly all of a band just above the panel's baseline (the hatch
  leaves gaps in every column); the bin width and phase are fitted to them with the panel's
  left edge (t = 0) as the first edge;
- each bin's value is the top of the filled region over its middle 60%, continuous down to the
  baseline; the interval is half the window plus 1 px and the calibration misfit;
- an error bar is the thin vertical line rising from the bar top at the bin centre to its cap:
  its upper end is read; its lower end is hidden in the hatched bar and taken as the mirror of
  the upper one about the bar top (SD bars drawn upward only).
"""
import numpy as np
from scipy import ndimage

from boxgraph import digitize as dg


def masks(image):
    gray = image.astype(float).mean(axis=2)
    m = gray < dg.dark_threshold(gray)
    fill = ndimage.uniform_filter(m.astype(float), size=9)
    return m, fill


def groups(flags):
    out, start = [], None
    for i, f in enumerate(list(flags) + [False]):
        if f and start is None:
            start = i
        if not f and start is not None:
            out.append(((start + i - 1) / 2.0, i - start))
            start = None
    return out


def bin_grid(m, base_row, c_left, c_right, band=(4, 40)):
    """Bar edges: columns dark over the whole band, at least 5 px wide (the bar outline; the
    hatch leaves a gap in every column it crosses). Returns the first edge at or right of the
    panel's left edge, the bin width and the grid misfit in px."""
    rows = m[base_row - band[1]: base_row - band[0], :]
    frac = rows.mean(axis=0)
    edges = [c for c, w in groups(frac >= 0.95) if 5 <= w <= 14 and c_left - 5 < c < c_right - 5]
    cs = sorted(edges)
    c_left = cs[0]
    # the bin width: the widest spacing w for which the grid c_left + k w meets nearly as many
    # edge candidates as the best spacing does (the hatch can add marks at half spacing)
    arr = np.array(cs)
    scores = {}
    for w10 in range(200, 1500):
        w = w10 / 10.0
        k = np.round((arr - c_left) / w)
        scores[w] = int(np.sum(np.abs(arr - c_left - k * w) <= 3))
    best = max(scores.values())
    w = max(w for w, s in scores.items() if s >= 0.8 * best)
    ks = np.round((arr - c_left) / w)
    keep = np.abs(np.array(cs) - (c_left + ks * w)) < 0.25 * w
    p = np.polyfit(ks[keep], np.array(cs)[keep], 1)
    mis = float(np.max(np.abs(np.polyval(p, ks[keep]) - np.array(cs)[keep])))
    return float(p[1]), float(p[0]), mis


def bar_top(fill, a, b, base_row, top_limit, thr=0.3):
    lo, hi = int(a + 0.2 * (b - a)), int(b - 0.2 * (b - a))
    prof = fill[top_limit:base_row, lo:hi + 1].mean(axis=1) >= thr
    # walk up from just above the baseline while filled
    r = len(prof) - 6
    if r < 0 or not prof[r]:
        return None
    while r > 0 and prof[r - 1]:
        r -= 1
    return top_limit + r


def stem_top(m, centre, start_row, top_limit, half=6, gap=4, cap=20):
    """Highest row of the vertical line rising from start_row near column `centre`, if it ends
    in a cap (a horizontal dash at least `cap` px wide across the stem); a steep stretch of the
    predicted curve has no cap."""
    cols = slice(int(round(centre)) - half, int(round(centre)) + half + 1)
    col_dark = m[top_limit:start_row, cols].any(axis=1)
    r = len(col_dark) - 1
    top, g = None, 0
    while r >= 0:
        if col_dark[r]:
            top, g = r, 0
        else:
            g += 1
            if g > gap:
                break
        r -= 1
    if top is None:
        return None
    row = top_limit + top
    c = int(round(centre))
    for rr in range(row, row + 6):
        if dg._longest_run(m[rr, c - 3 * cap: c + 3 * cap + 1])[0] >= cap:
            return row
    return None


def read_panel(m, fill, base_row, top_limit, c_left, c_right, xaxis, yaxis, error_bars):
    e0, w, emis = bin_grid(m, base_row, c_left, c_right)
    out = []
    k = 0
    half = 5.5 + yaxis.residual_px
    while e0 + (k + 1) * w <= c_right + 0.3 * w:
        a, b = e0 + k * w, e0 + (k + 1) * w
        c = (a + b) / 2.0
        x = xaxis.to_value(c)
        top = bar_top(fill, a, b, base_row, top_limit)
        zero = yaxis.to_value(base_row)
        if top is None or top >= base_row - 8:
            hi = yaxis.to_value(base_row - 12) - zero
            out.append({"x": x, "y": 0.0, "lo": 0.0, "hi": hi, "px": [c, base_row],
                        "note": f"bin {k}: no filled bar above the baseline (at most {hi:.4f})"})
            k += 1
            continue
        y = yaxis.to_value(top) - zero
        r = {"x": x, "y": y, "lo": max(yaxis.to_value(top + half) - zero, 0.0), "hi": yaxis.to_value(top - half) - zero,
             "px": [c, top], "note": f"bin {k} (columns {a:.0f}-{b:.0f}): bar top row {top}; bin grid misfit {emis:.1f} px"}
        if error_bars:
            st = stem_top(m, c, top - 3, top_limit)
            if st is not None and st < top - 6:
                up = yaxis.to_value(st) - zero
                r["bar_hi"] = up
                r["bar_lo"] = max(2 * y - up, 0.0)
                prec = abs(yaxis.to_value(st - 4) - yaxis.to_value(st + 4)) / 2.0
                r["bar_hi_outer"] = up + prec
                r["bar_lo_outer"] = max(2 * y - up - prec, 0.0)
                r["note"] += f"; error bar cap row {st}, lower end hidden in the bar, taken as the mirror"
            else:
                r["note"] += "; no error bar visible above the bar top (SD at most a line width)"
        out.append(r)
        k += 1
    return out

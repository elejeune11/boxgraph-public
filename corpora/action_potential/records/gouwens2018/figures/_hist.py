"""Histograms of Fig. 2b, c (page 4) and Supplementary Fig. 1b, c (page 21): shared code.

Calibration, from the image only (these panels have tick labels but no tick marks):
- the count axis: the centres of its tick labels (dark glyph groups beside the axis, grouped with a gap
  of `gap` px) matched in order to the printed labels; a straight line through them, largest misfit
  added to every interval;
- the binned axis: the same with its own labels.
Bars: in each column of the plot the top (or, for horizontal bars, the right end) of the bar ink is
found; the bin edges are where that profile jumps, the bin width is the smallest spacing between jumps
refined by a least-squares fit of all jumps to a regular lattice, and each bin is read at a column a
quarter of the way into it (away from the edges and from the legend boxes of Fig. 2c). A bin's value is
the bar height converted by the count calibration; its interval is +-2 px plus the misfit. A bin with no
bar ink reads 0. Bins are reported at their centres on the binned axis.
"""
import numpy as np


def groups(idx, gap):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= gap:
            out[-1].append(int(i))
        else:
            out.append([int(i)])
    return out


def runs(v):
    idx = np.nonzero(v)[0]
    return [(g[0], g[-1]) for g in groups(idx, 1)] if len(idx) else []


def fit(px, vals):
    f = np.polyfit(px, vals, 1)
    mis = float(np.max(np.abs(np.polyval(f, px) - np.asarray(vals)))) if len(px) > 2 else 0.0
    return f, mis


def label_centres(mask, axis, min_len, gap):
    """Centres of glyph groups along `axis` (0: rows, 1: columns) in a mask region."""
    prof = mask.any(axis=1 - axis)
    gs = groups(np.nonzero(prof)[0], gap)
    return [(g[0] + g[-1]) / 2.0 for g in gs if g[-1] - g[0] >= min_len]


def lattice(edges, start, stop, min_w=8):
    """Regular bin edges from the jump positions: (first edge, width). Jumps more than 4 px off the
    first fitted lattice (e.g. a legend box touching a bar) are dropped and the lattice refitted."""
    e = np.array(sorted(edges), float)
    d = np.diff(e)
    w0 = float(np.min(d[d > min_w])) if np.any(d > min_w) else float(stop - start)
    for _ in range(2):
        k = np.round((e - e[0]) / w0)
        A = np.vstack([np.ones_like(k), k]).T
        e0, w0 = np.linalg.lstsq(A, e, rcond=None)[0]
        keep = np.abs(A @ np.array([e0, w0]) - e) <= 4
        e = e[keep]
    return float(e0), float(w0)


def jumps(prof, tol=3):
    """Positions where a 1-D height profile changes by more than tol px."""
    out = []
    for i in range(1, len(prof)):
        if abs(prof[i] - prof[i - 1]) > tol:
            out.append(i - 0.5)
    return out

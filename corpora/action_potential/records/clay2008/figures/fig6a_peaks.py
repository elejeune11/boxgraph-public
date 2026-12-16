"""Fig. 6(a): times of the spike peaks of the HH model's train, after the first peak.

x is the spike's ordinal (2 = second spike), y the time of its peak after the first peak, in ms.
Time is calibrated from the image's own 80 ms bar (the longest dark row below the panels: its length
in pixels is 80 ms). The trace is the largest connected dark component of panel (a) (the panels are
separated by a band of blank rows); spike tips are the columns where the trace's top edge has a
local minimum row more than 30 px above the trace's baseline. A tip column is the mean of the
columns whose top edge reaches the tip row.
"""
import numpy as np
from scipy import ndimage as ndi


def _bar(dark):
    """(row, first col, last col) of the longest horizontal run."""
    best = (0, 0, -1)
    for r in range(dark.shape[0]):
        row = dark[r]
        c = 0
        while c < len(row):
            if row[c]:
                s = c
                while c < len(row) and row[c]:
                    c += 1
                if c - 1 - s > best[2] - best[1]:
                    best = (r, s, c - 1)
            c += 1
    return best


def _panels(dark):
    """Row ranges of content separated by blank bands of 4+ rows."""
    used = dark.any(axis=1)
    bands, r, H = [], 0, len(used)
    while r < H:
        if used[r]:
            s = r
            gap = 0
            while r < H and gap < 4:
                gap = 0 if used[r] else gap + 1
                r += 1
            bands.append((s, r - gap))
        else:
            r += 1
    return bands


def read(image, at):
    gray = image.astype(float).mean(axis=2)
    dark = gray < 140
    bar_row, b0, b1 = _bar(dark)
    ms_per_px = 80.0 / (b1 - b0)
    bands = [b for b in _panels(dark) if b[1] - b[0] > 40]
    r0, r1 = bands[0]  # panel (a)
    sub = dark[r0:r1].copy()
    lab, n = ndi.label(sub, structure=np.ones((3, 3)))
    sizes = ndi.sum(sub, lab, range(1, n + 1))
    trace = lab == (int(np.argmax(sizes)) + 1)
    cols = np.nonzero(trace.any(axis=0))[0]
    top = np.full(trace.shape[1], np.inf)
    for c in cols:
        top[c] = np.nonzero(trace[:, c])[0].min()
    base = float(np.median(top[cols]))  # most columns are the slow baseline between spikes
    tips = []
    c = cols.min()
    while c <= cols.max():
        if top[c] < base - 30:
            s = c
            while c <= cols.max() and top[c] < base - 30:
                c += 1
            seg = np.arange(s, c)
            tmin = top[seg].min()
            tips.append(float(seg[top[seg] == tmin].mean()))
        c += 1
    err = 1.0 * ms_per_px + 0.5 * ms_per_px  # tip centring (1 px) and the bar's two ends (0.5 px)
    res = []
    for k, tc in enumerate(tips[1:], start=2):
        t = (tc - tips[0]) * ms_per_px
        e = err + t * (1.0 / (b1 - b0))
        res.append({"x": float(k), "y": float(t), "lo": float(t - e), "hi": float(t + e),
                    "px": [tc, float(r0 + top[int(round(tc))])], "note": "spike tip"})
    return res

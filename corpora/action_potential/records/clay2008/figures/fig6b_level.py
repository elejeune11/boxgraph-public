"""Fig. 6(b): membrane potential of the revised model at given times after its (single) spike peak.

x is the time after the spike peak in ms, y the membrane potential in mV. Time is calibrated from
the image's own 80 ms bar (the longest dark row: its length is 80 ms). Voltage is calibrated from
panel (b)'s own scale bar: the rightmost 1-px-wide vertical run 35-60 px long in the panel, whose
top end is labelled 0 mV and bottom end -50. The trace is the largest connected dark component of
panel (b); the peak is the column where its top edge is highest. At each time the value is the mean
row of the trace's pixels in that column.
"""
import numpy as np
from scipy import ndimage as ndi


def _bar(dark):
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


def _scale_bar(sub):
    """(col, top row, bottom row) of the rightmost thin vertical run of 35-60 px."""
    H, W = sub.shape
    best = None
    for c in range(1, W - 1):
        col = sub[:, c]
        r = 0
        while r < H:
            if col[r]:
                s = r
                while r < H and col[r]:
                    r += 1
                L = r - s
                if 35 <= L <= 60:
                    side = sub[s:r, c - 1] | sub[s:r, c + 1]
                    if side.mean() < 0.1:
                        best = (c, s, r - 1)
            r += 1
    return best


def read(image, at):
    gray = image.astype(float).mean(axis=2)
    dark = gray < 140
    bar_row, b0, b1 = _bar(dark)
    ms_per_px = 80.0 / (b1 - b0)
    bands = [b for b in _panels(dark) if b[1] - b[0] > 40]
    r0, r1 = bands[1]  # panel (b)
    sub = dark[r0:r1].copy()
    sc, stop, sbot = _scale_bar(sub)
    mv_per_px = 50.0 / (sbot - stop)
    lab, n = ndi.label(sub, structure=np.ones((3, 3)))
    sizes = ndi.sum(sub, lab, range(1, n + 1))
    trace = lab == (int(np.argmax(sizes)) + 1)
    cols = np.nonzero(trace.any(axis=0))[0]
    tops = np.array([np.nonzero(trace[:, c])[0].min() for c in cols])
    peak_col = float(cols[tops == tops.min()].mean())
    res = []
    for t in at:
        c = int(round(peak_col + t / ms_per_px))
        rows = np.nonzero(trace[:, c])[0] if 0 <= c < trace.shape[1] else []
        if len(rows) == 0:
            res.append({"x": t, "y": None, "note": "no trace in that column"})
            continue
        r = float(rows.mean())
        v = -(r - stop) * mv_per_px
        e = (0.5 * (rows.max() - rows.min() + 1) + 1.0) * mv_per_px  # half the line, plus 0.5 px for each bar end
        res.append({"x": t, "y": float(v), "lo": float(v - e), "hi": float(v + e), "px": [float(c), float(r0 + r)],
                    "note": f"trace {rows.max() - rows.min() + 1} px thick; scale bar rows {r0 + stop}-{r0 + sbot}"})
    return res

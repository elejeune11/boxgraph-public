"""Fig. 1: the ten voltage-clamp current records of axon B27, against the current and time bars.

Every record is one connected line of ink, separate from the others and from its own baseline (the line
left of the step). Zero current is the row of that baseline; zero time is the step, between the end of the
baseline and the start of the record. Points: three on the early falling limb (at a quarter, a half and
three quarters of the peak), the peak, then the record at fixed times after the peak.
Each point's note names its record.
"""
import numpy as np
from scipy import ndimage as nd

LABELS = ["-41", "-31", "-21", "-11", "-1", "19", "39", "56", "57", "79"]  # printed on the records, top to bottom
BAR_CURRENT, BAR_TIME = 0.25, 5.0  # the labels of the two scale bars (ma/cm2, msec)
TIMES = [0.5 * k for k in range(1, 11)] + [6, 7, 8, 9, 10, 11, 12, 15, 20, 25, 30]


def _runs(v):
    """(first, last) of each run of ink in a row or column."""
    d = np.diff(np.concatenate([[0], v.astype(int), [0]]))
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1) - 1))


def read(image, at):
    gray = np.asarray(image, float)[..., :3].mean(axis=2)
    lab, _ = nd.label(gray < 128, np.ones((3, 3)))
    records, baselines, bars = [], [], []
    for i, (r, c) in enumerate(nd.find_objects(lab), 1):
        w, h = c.stop - c.start, r.stop - r.start
        item = (r.start, c.start, lab[r, c] == i)
        if w > 1000:
            records.append(item)
        elif 140 < w < 200 and c.start < 100:
            baselines.append(item)
        elif c.start > 800 and w > 150 and h > 150:
            bars.append(item)
    if len(records) != 10 or len(baselines) != 10 or len(bars) != 1:
        raise ValueError(f"found {len(records)} records, {len(baselines)} baselines, {len(bars)} scale bars")

    # The bars form an L. Each runs from the centre of the other one to its free end; half a line width at
    # the free end is the pen's, or not: take the middle, and the rest as the uncertainty.
    _, _, m = bars[0]
    vert = np.median([_runs(row)[0] for row in m[20:120]], axis=0)
    horiz = np.median([_runs(col)[-1] for col in m.T[40:150]], axis=0)
    pen_v, pen_h = vert[1] - vert[0] + 1, horiz[1] - horiz[0] + 1
    px_current = horiz.mean() - pen_v / 4
    px_time = (m.shape[1] - 1) - vert.mean() - pen_h / 4
    per_row, per_col = BAR_CURRENT / px_current, BAR_TIME / px_time
    rel = (pen_v / 4) / px_current

    starts = []
    for (r0, c0, m), (br, bc, bm) in zip(records, baselines):
        end = bm.shape[1]
        zero = br + np.median([np.mean(_runs(bm[:, k])[0]) for k in range(end - 75, end - 15)])
        starts.append((zero, (bc + end - 1 + c0) / 2, abs(bc + end - 1 - c0) / 2))
    # The page is slightly turned: the step moves left from the first record to the last.
    tilt = abs(np.polyfit([s[0] for s in starts], [s[1] for s in starts], 1)[0])

    out = []
    for name, (r0, c0, m), (zero, step, gap) in zip(LABELS, records, starts):

        def point(col, row, thick, what):
            y = (zero - row) * per_row
            # line (a quarter of its height), baseline, turn of the page over the distance from the step, bar length
            half = np.sqrt((thick / 4) ** 2 + 1.5 ** 2 + (tilt * (col - step)) ** 2 + (rel * (row - zero)) ** 2)
            dt = np.sqrt((gap + 2) ** 2 + (tilt * (row - zero)) ** 2 + (rel * (col - step)) ** 2) * per_col
            out.append({"x": round(float((col - step) * per_col), 3), "y": round(float(y), 4),
                        "lo": round(float(y - half * per_row), 4), "hi": round(float(y + half * per_row), 4),
                        "px": [float(col), float(row)], "px_lo": float(row - half), "px_hi": float(row + half),
                        "note": f"record {name} mV; {what}; t +/- {dt:.2f} ms"})

        pen = np.median([_runs(m[:, k])[-1][1] - _runs(m[:, k])[-1][0] + 1 for k in range(800, 1200)])
        after = 0.0
        if name not in ("56", "57", "79"):  # an inward peak
            low = m.shape[0] - 1
            peak_col = c0 + np.mean(np.flatnonzero(m[low - 2]))
            peak_row = r0 + low - (pen - 1) / 2
            for part in (0.25, 0.5, 0.75):
                row = int(round(zero + part * (peak_row - zero)))
                a, b = _runs(m[row - r0])[0]
                point(c0 + (a + b) / 2, row, pen, "falling limb")
            point(peak_col, peak_row, pen, "peak")
            after = (peak_col - step) * per_col + 0.25
        elif name == "79":  # outward from the start: the top of the record is its first point
            point(c0 + np.mean(np.flatnonzero(m[3])), r0 + (pen - 1) / 2, pen, "start (peak)")
        for t in TIMES:
            col = int(round(step + t / per_col))
            if t < after or col - c0 >= m.shape[1]:
                continue
            a, b = _runs(m[:, col - c0])[-1]  # the lowest ink: the labels stand above the line
            point(col, r0 + (a + b) / 2, b - a + 1, "after the peak" if name not in ("56", "57") else "record")
    return out

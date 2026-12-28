"""Text-fig. 6, records A to G: the time of every impulse after the make of the current.

Time runs to the right on a sweep that slows down; its scale is the 50 cyc./sec. wave printed under
each column (20 ms from crest to crest). Each record has its own place on the page.

The two waves differ in length (by about 3 %), yet both begin and both end at the same phase, and
their crests fall at the same fractions of the length: a sweep lasts the same time and is only
printed wider or narrower. So a record is laid on its wave by both ends of the sweep: the left end
of the short resting line, and the right end of the trace after the break. How far the times would
move if the left ends alone were matched is carried in each interval.

Everything is found in the image:
  - the traces, the resting lines and the waves, as connected pieces of ink;
  - time against the fraction of the sweep, from the crests and troughs of the wave and from its
    phase between the left end and the first trough;
  - impulses, as the narrow peaks of the upper edge of a trace (their tips);
  - the make of the current: the left end of the trace, apart from the resting line in every record.
A point is {x: the current printed beside the record, y: ms from the make to the peak}. Record A
(1.00) has no impulse and so gives no point; B and C are both labelled 1.00 and follow each other.
"""
import numpy as np
from scipy.ndimage import find_objects, label
from scipy.signal import find_peaks

LEFT = [("B", 1.00), ("C", 1.00), ("D", 1.05), ("E", 1.23)]   # printed beside the records, top to bottom
RIGHT = [("F", 1.54), ("G", 2.46)]
HALF_CYCLE = 10.0       # ms, half a cycle of the 50 cyc./sec. wave
PEN = 8.0               # px, half the thickness of the line at its left end
PROMINENCE = 50         # px, least height of an impulse above the trace beside it
PEAK_HALF = 5.0         # px, how well the column of a tip is found (a pixel of the scan is about 4 px)
LEAN_HALF = 6.0         # px, the spikes lean by up to this from foot to tip, one way or the other by record
MAKE_HALF = 5.0         # px, how well the left end of the trace is found
ALIGN_HALF = 5.0        # px, how well the ends of the sweep are found


def pieces(ink):
    """Connected pieces of ink: (rows slice, columns slice, mask)."""
    lab, _ = label(ink, np.ones((3, 3)))
    out = []
    for i, s in enumerate(find_objects(lab), 1):
        if (s[0].stop - s[0].start) * (s[1].stop - s[1].start) >= 400:
            out.append((s[0], s[1], lab[s] == i))
    return out


def edges(mask):
    """Upper and lower edge of a piece at each column (rows from its top)."""
    top = mask.argmax(0).astype(float)
    bot = mask.shape[0] - 1.0 - mask[::-1].argmax(0)
    return top, bot


def crests(e, prominence):
    """Columns of the peaks of an edge, at the middle of their flat tops."""
    low = e.min()
    p, q = find_peaks(np.r_[low, e, low], prominence=prominence, plateau_size=1)
    return (q["left_edges"] + q["right_edges"]) / 2.0 - 1.0


def time_scale(mask):
    """A polynomial for ms (from the first trough) against the fraction of the sweep; its misfit."""
    top, bot = edges(mask)
    n = mask.shape[1] - 1.0
    up = crests(-top, 40)
    down = crests(bot, 25)
    down = down[down < up[-1]]                     # the right end is not a trough
    if len(up) != 12 or len(down) != 12 or not down[0] < up[0]:
        raise ValueError("wave: %d crests and %d troughs, expected 12 and 12" % (len(up), len(down)))
    x = list(down) + list(up)
    t = [2 * HALF_CYCLE * k for k in range(12)] + [2 * HALF_CYCLE * k + HALF_CYCLE for k in range(12)]
    # The line's centre from its outer edge; the lower edge gives the phase before the first trough.
    pen = 0.5 * float(np.argmin(mask[int(top[int(up[0])]):, int(up[0])]))
    crest, trough = top[int(up[0])] + pen, bot[int(down[0])] - pen
    mid, amp = (crest + trough) / 2.0, (trough - crest) / 2.0
    for col in range(int(PEN), int(down[0]), 4):
        s = (bot[col] - pen - mid) / amp
        if s < 0.8:
            x.append(float(col))
            t.append((np.arcsin(max(s, -1.0)) / np.pi - 0.5) * HALF_CYCLE)
    order = np.argsort(x)
    x, t = np.array(x)[order] / n, np.array(t)[order]
    fit = np.polynomial.Polynomial.fit(x, t, 6)
    resid = t - fit(x)
    return fit, n, float(np.abs(resid).max()), float(np.sqrt((resid ** 2).mean()))


def sweep_ends(parts, trace):
    """Left end of the resting line under the start of a trace, and right end of the sweep."""
    rows, cols, m = trace
    foot = rows.start + edges(m)[1][:20].max()
    rest = [c.start for r, c, k in parts
            if k.shape[0] < 40 and k.shape[1] > 40 and 0 < cols.start - c.start < 45 and 0 < r.start - foot < 90]
    if len(rest) != 1:
        raise ValueError("resting line: %d candidates" % len(rest))
    tail = [c.stop for r, c, k in parts             # the trace may break off at the break of the current
            if abs(c.start - cols.stop) < 40 and k.shape[1] > 200 and rows.start < r.start < rows.stop + 60]
    return float(rest[0]), float(max([cols.stop] + tail)) - 1.0


def read(image, at):
    g = np.asarray(image, dtype=float)
    if g.ndim == 3:
        g = g[:, :, :3].mean(2)
    parts = pieces(g < 128)
    split = g.shape[1] * 0.5
    traces = sorted((p for p in parts if p[2].shape[0] > 300 and p[2].shape[1] > 900), key=lambda p: p[0].start)
    waves = sorted((p for p in parts if p[2].shape[0] < 160 and p[2].shape[1] > 1100), key=lambda p: p[1].start)
    left = [p for p in traces if p[1].start < split]
    right = [p for p in traces if p[1].start >= split]          # F, G, then H to J, which are not read
    if len(left) != 4 or len(right) != 5 or len(waves) != 2:
        raise ValueError("found %d and %d traces, %d waves" % (len(left), len(right), len(waves)))
    out = []
    for names, column, wave in ((LEFT, left, waves[0]), (RIGHT, right, waves[1])):
        fit, n, worst, rms = time_scale(wave[2])
        slope = fit.deriv()
        for (name, current), trace in zip(names, column):
            rows, cols, m = trace
            start, end = sweep_ends(parts, trace)
            width = end - start
            make = cols.start + PEN - start
            top, _ = edges(m)
            for i, p in enumerate(crests(-top, PROMINENCE), start=1):
                d = cols.start + float(p) - start
                t = float(fit(d / width) - fit(make / width))
                plain = float(fit(d / n) - fit(make / n))      # the left ends matched, nothing stretched
                here, there = float(slope(d / width)) / width, float(slope(make / width)) / width
                half = float(np.sqrt((PEAK_HALF * here) ** 2 + (LEAN_HALF * here) ** 2 + (MAKE_HALF * there) ** 2
                                     + (ALIGN_HALF * here) ** 2 + worst ** 2 + ((plain - t) / 2) ** 2))
                out.append({"x": current, "y": t, "lo": max(t - half, 0.0), "hi": t + half,
                            "px": [cols.start + float(p), rows.start + float(top[int(p)]) + 10.0],
                            "note": "record %s (%.2f), impulse %d; %.1f px from the left end of a sweep of %.0f px "
                                    "(wave %.0f px), make at %.1f px; %.1f ms if the sweep is not stretched; wave "
                                    "fitted to rms %.2f ms, max %.2f ms"
                                    % (name, current, i, d, width, n, make, plain, rms, worst)})
    return out

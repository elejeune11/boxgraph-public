"""Fig. 9 a, top panel: the time of every spike of the recorded LTS cell after the start of its pulse.

Three traces of one cell, told apart by colour, each drawn on its own offset in time and voltage.
Everything is found in the image:
  - the scale, from the length of the horizontal bar labelled '500 ms';
  - each trace, by its colour;
  - the start and the end of its pulse, as the two vertical jumps of the trace that begin and end
    the response (the left edge of the jump, plus half a line width);
  - its spikes, as the narrow peaks of the upper edge of the trace.
The blue trace is drawn over the green one. Where blue ink touches a green peak, the time is taken
from the left edge of the green line lower down, where it is clear, plus the distance from that
edge to the peak in the green spikes that are clear.
A point is {x: the current of the trace (caption), y: ms from the start of the pulse to the spike}.
"""
import numpy as np
from scipy.ndimage import find_objects, label
from scipy.signal import find_peaks

BAR_MS = 500.0          # the label of the time bar
# The currents in the caption's order; the traces from the lowest to the highest on the page.
TRACES = [("red", -0.015), ("green", 0.067), ("blue", 0.13)]
PROMINENCE = 150        # px, least height of a spike above the trace beside it
EDGE = 1.0              # px, how well an edge is found


def masks(image):
    a = np.asarray(image)[:, :, :3].astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return {"red": (r - np.maximum(g, b)) > 90,
            "green": (g - np.maximum(r, b)) > 70,
            "blue": (b - np.maximum(r, g)) > 50,
            "black": a.max(2) < 90}


def time_bar(black):
    """Left and right edge (px) of the one long, thin, solid horizontal bar."""
    lab, _ = label(black)
    found = []
    for i, (rows, cols) in enumerate(find_objects(lab), 1):
        h, w = rows.stop - rows.start, cols.stop - cols.start
        if w > 8 * h and w > 200 and (lab[rows, cols] == i).mean() > 0.95:
            found.append((cols.start, cols.stop))
    if len(found) != 1:
        raise ValueError("time bar: %d candidates" % len(found))
    return found[0]


def upper_edge(mask):
    top = mask.argmax(0).astype(float)
    top[~mask.any(0)] = np.nan
    return top


def line_width(mask):
    """Median vertical thickness of the flat baseline at the left end of the trace."""
    first = int(np.nonzero(mask.any(0))[0][0])
    return float(np.median(mask[:, first + 20:first + 300].sum(0)))


def pulse(mask, pen):
    """Columns of the start and the end of the pulse (left edges of the two jumps), and the row of the plateau between."""
    cols = np.nonzero(mask.any(0))[0]
    c0, c1 = int(cols[0]), int(cols[-1])
    top = mask.argmax(0).astype(float)
    bot = mask.shape[0] - 1.0 - mask[::-1].argmax(0)
    base = np.median(top[c0 + 20:c0 + 300])
    # start: the first column whose ink rises far above the baseline and stays there
    up = top < base - 6 * pen
    start = next(c for c in range(c0, c1) if up[c:c + 40].all())
    # walk back to the left edge of the jump: where the vertical extent first exceeds the baseline's
    while (bot - top)[start - 1] > 2.5 * pen:
        start -= 1
    # end: past the last column still above half the plateau's height, back to the top of that fall
    plateau = float(np.median(top[start:start + (c1 - start) // 2]))
    end = int(np.nonzero(mask.any(0) & (top < (plateau + base) / 2.0))[0][-1])
    while (bot - top)[end - 1] > 2.5 * pen:
        end -= 1
    return start, end, plateau


def left_edge(mask, row, col, reach):
    """Left edge of the run of ink on `row` that is nearest to `col`."""
    c = np.nonzero(mask[row, col - reach:col + reach + 1])[0]
    if not len(c):
        return None
    c = c + col - reach
    k = int(c[np.argmin(np.abs(c - col))])
    while mask[row, k - 1]:
        k -= 1
    return float(k)


def read(image, at):
    m = masks(image)
    b0, b1 = time_bar(m["black"])
    ms = BAR_MS / (b1 - b0)
    bar_err = 2.0 * EDGE / (b1 - b0)
    out = []
    for name, current in TRACES:
        mask = m[name]
        pen = line_width(mask)
        start, end, plateau = pulse(mask, pen)
        top = upper_edge(mask)
        e = -np.where(np.isnan(top), mask.shape[0], top)
        p, q = find_peaks(e, prominence=PROMINENCE, plateau_size=1)
        keep = (p > start) & (p < end - 2 * pen) & (top[p] < plateau - 2 * PROMINENCE)
        p, lo, hi = p[keep], q["left_edges"][keep], q["right_edges"][keep]
        stroke = float(np.median(hi - lo + 1))   # the line's width across, from the flat tops of the spikes
        start, end = start + stroke / 2.0, end + stroke / 2.0
        over = m["blue"] if name == "green" else np.zeros_like(mask)
        spikes = []
        for c, a, z in zip(p, lo, hi):
            r = int(top[c])
            near = over[r - 4:r + int(2 * pen), int(a - 4):int(z + 5)].any()
            spikes.append([(a + z) / 2.0, r, bool(near)])
        # a row where the left edge of every green spike is clear of the blue trace
        row = int(max(s[1] for s in spikes) + 4 * pen)
        edge = [left_edge(mask, row, int(s[0]), int(2 * pen)) for s in spikes]
        # the second spike of a burst has no left edge of its own at that row
        alone = [True] + [t[0] - s[0] > 4 * pen for s, t in zip(spikes, spikes[1:])]
        gap = [s[0] - x for s, x, ok in zip(spikes, edge, alone) if ok and not s[2] and x is not None]
        for i, (s, x) in enumerate(zip(spikes, edge), 1):
            col, half, how = s[0], stroke / 2.0, "peak seen"
            if s[2]:
                col = x + float(np.mean(gap))
                half = stroke / 2.0 + (max(gap) - min(gap))
                how = "peak under the blue trace: from the left edge of the line at row %d" % row
            t = (col - start) * ms
            err = float(np.hypot(half, stroke / 2.0)) * ms + bar_err * t
            out.append({"x": current, "y": t, "lo": max(t - err, 0.0), "hi": t + err,
                        "px": [col, s[1] + pen / 2.0],
                        "note": "%s trace (%g nA), spike %d of %d; %s; line %.0f px, bar %d px = 500 ms, pulse from "
                                "%.1f px, lasting %.0f ms" % (name, current, i, len(spikes), how, stroke, b1 - b0,
                                                              start, (end - start) * ms)})
    return out

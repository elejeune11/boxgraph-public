"""Text-fig. 1, records A to H: the time of every impulse after the make of the current.

Time runs to the right, and the sweep slows down along the trace, so the scale is not a straight
line: it is the 50 cyc./sec. wave printed under each column of records (20 ms from crest to
crest). Each record has its own place on the page; a record is laid on the wave by the left end of
its sweep, not the right end (the sweeps differ by 3 % in length, but the break of the current
falls at the same distance from the left end in all of them).

Everything is found in the image:
  - the eight records and the two waves, as the wide connected pieces of ink;
  - time against distance from the left end of the sweep, from the crests, the troughs and the
    middle crossings of the wave, and from its phase along the first rise;
  - impulses, as the narrow peaks of the upper edge of a record;
  - the make of the current, which follows the start of the sweep by a little. In records G to L
    the resting line and the trace are apart and the distance is seen; in A to F the two run
    together, and the same distance is used.
A point is {x: the current printed beside the record, y: ms from the make to the peak}.
"""
import numpy as np
from scipy.ndimage import find_objects, label
from scipy.signal import find_peaks

LEFT = [1.00, 1.16, 1.34, 1.83, 2.44, 3.66]   # printed beside records A to F, top to bottom
RIGHT = [6.10, 12.2]                          # printed beside records G and H
HALF_CYCLE = 10.0       # ms, half a cycle of the 50 cyc./sec. wave
WIDE = 1300             # px, a whole sweep is wider than this
PEN = 8.0               # px, half the thickness of the line at the left end of a sweep
PROMINENCE = 50         # px, least height of an impulse above the trace beside it
PEAK_HALF = 5.0         # px, how well the column of a peak is found (a pixel of the scan is about 2 px)
ALIGN_HALF = 5.0        # px, how well a record is laid on the wave
MAKE_HALF = 8.0         # px, how well the make is known
SCALE_HALF = 0.01       # the two waves differ by up to 1 % in length


def pieces(ink):
    """Connected pieces of ink: (rows slice, columns slice, mask)."""
    lab, _ = label(ink, np.ones((3, 3)))
    out = []
    for i, s in enumerate(find_objects(lab), 1):
        h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
        if h * w >= 400:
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
    """A polynomial for ms against px from the left end of the sweep, its misfit, and its range."""
    top, bot = edges(mask)
    up = crests(-top, 100)
    down = crests(bot, 100)
    down = down[down > up[0]]                      # the left end is not a trough
    down = down[down < up[-1]]                     # nor is the right end
    if len(up) != 12 or len(down) != 11:
        raise ValueError("wave: %d crests and %d troughs, expected 12 and 11" % (len(up), len(down)))
    x = list(up) + list(down)
    t = [2 * HALF_CYCLE * k for k in range(12)] + [2 * HALF_CYCLE * k + HALF_CYCLE for k in range(11)]
    # The centre of the line at the crest and trough: the outer edge less half the vertical thickness.
    crest = top[int(up[0])]
    trough = bot[int(down[0])]
    c = int(up[0])
    pen = 0.5 * float(np.argmin(mask[int(crest):, c]))   # half the thickness of the line at the first crest
    hi, lo = crest + pen, trough - pen
    mid, amp = (hi + lo) / 2.0, (lo - hi) / 2.0
    # the first rise: the phase of the wave from the height of the line's centre, up to 0.8 of the crest
    for col in range(int(PEN), int(up[0])):
        s = (mid - (top[col] + bot[col]) / 2.0) / amp
        if col % 6 == 0 and s < 0.8:
            x.append(float(col))
            t.append((np.arcsin(max(s, -1.0)) / np.pi - 0.5) * HALF_CYCLE)
    order = np.argsort(x)
    x, t = np.array(x)[order], np.array(t)[order]
    fit = np.polynomial.Polynomial.fit(x, t, 6)
    resid = t - fit(x)
    return fit, float(np.abs(resid).max()), float(np.sqrt((resid ** 2).mean()))


def make_offsets(parts, records_right, x_split):
    """px from the left edge of the resting line to the left edge of the trace, where they are apart."""
    out = []
    for _, _, m in records_right:                  # G and H: the upper edge jumps where the trace begins
        top, _ = edges(m)
        rest = np.median(top[8:18])
        out.append(float(np.argmax(top[8:60] < rest - 15) + 8))
    for r, c, m in parts:                          # I to L: a short dash, and the trace beside its left end
        h, w = m.shape
        if not (c.start > x_split and h < 40 and 50 < w < 110):
            continue
        near = [k.start - c.start for q, k, n in parts
                if 5 < k.start - c.start < 45 and n.shape[0] > 200
                and min(abs(q.stop - r.start), abs(q.start - r.stop)) < 60]
        if len(near) == 1:
            out.append(float(near[0]))
    return out


def read(image, at):
    g = np.asarray(image, dtype=float)
    if g.ndim == 3:
        g = g[:, :, :3].mean(2)
    parts = pieces(g < 128)
    wide = sorted((p for p in parts if p[2].shape[1] > WIDE), key=lambda p: p[0].start)
    split = g.shape[1] * 0.45
    left = [p for p in wide if p[1].start < split]
    right = [p for p in wide if p[1].start >= split]
    if len(left) != len(LEFT) + 1 or len(right) != len(RIGHT) + 1:
        raise ValueError("found %d and %d sweeps, expected 7 and 3" % (len(left), len(right)))
    offsets = make_offsets(parts, right[:-1], split)
    if len(offsets) != 6:
        raise ValueError("make: seen in %d records, expected 6 (G to L)" % len(offsets))
    make = float(np.mean(offsets)) + PEN
    out = []
    names = iter("ABCDEFGH")
    for labels, column in ((LEFT, left), (RIGHT, right)):
        fit, worst, rms = time_scale(column[-1][2])
        for current, (rows, cols, m) in zip(labels, column[:-1]):
            name = next(names)
            top, _ = edges(m)
            for i, p in enumerate(crests(-top, PROMINENCE), start=1):
                t = float(fit(p) - fit(make))
                line = PEAK_HALF * float(fit.deriv()(p))
                start = MAKE_HALF * float(fit.deriv()(make))
                laid = ALIGN_HALF * abs(float(fit.deriv()(p) - fit.deriv()(make)))
                half = float(np.sqrt(line ** 2 + start ** 2 + laid ** 2 + worst ** 2)) + SCALE_HALF * t
                col = cols.start + float(p)
                out.append({"x": current, "y": t, "lo": max(t - half, 0.0), "hi": t + half,
                            "px": [col, rows.start + float(top[int(p)]) + 10.0],
                            "note": "record %s (%.2f), impulse %d; %.1f px from the left end of the sweep, make at "
                                    "%.1f px (seen %.0f to %.0f in G to L); wave fitted to rms %.2f ms, max %.2f ms"
                                    % (name, current, i, p, make, min(offsets) + PEN, max(offsets) + PEN, rms, worst)})
    return out

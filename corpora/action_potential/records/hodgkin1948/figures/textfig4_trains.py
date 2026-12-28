"""Text-fig. 4, records A and B: the time of every impulse after the make of the current.

The spikes themselves are not drawn. At each impulse the rising trace breaks off at its upper end
and starts again below, a little to the right, so the impulse lies in the gap between the two
ends: the value is the middle of the gap, and the interval reaches both ends.

Everything is found in the image:
  - the time scale, the widest piece of ink at the foot, and its five ticks (0 to 4 sec.);
  - the pieces of records A and B, as connected ink in the band of each record;
  - the make: the foot of the first rise. In A the rise is apart from the resting line; in B the
    two are joined, and the foot is where the lower edge of the ink leaves the resting line.
A last piece that is not followed by a new start holds no impulse: in A the potential falls back
without a gap at the break of the current, in B the record ends.
A point is {x: the current printed beside the record, y: seconds from the make}.
"""
import numpy as np
from scipy.ndimage import find_objects, label

TICKS = [0.0, 1.0, 2.0, 3.0, 4.0]   # sec., printed under the scale
LABEL_COLUMNS = 440     # px, the letters and strengths are left of this; the resting lines cross it
RIGHT_LIMIT = 4600      # px, the 5 mV mark is right of this, in record A only
END_ROWS = 16           # px, the rows at the tip of a stroke that give its column
END_HALF = 5.0          # px, how well the column of a tip is found (a pixel of the scan is about 2 px)
MAKE_HALF = 8.0         # px, how well the make is known


def pieces(ink):
    """Connected pieces of ink: (rows slice, columns slice, mask)."""
    lab, _ = label(ink, np.ones((3, 3)))
    out = []
    for i, s in enumerate(find_objects(lab), 1):
        if (s[0].stop - s[0].start) * (s[1].stop - s[1].start) >= 1500:
            out.append((s[0], s[1], lab[s] == i))
    return out


def tip(piece, upper):
    """(column, row) of the upper or lower end of a stroke, in the crop."""
    rows, cols, m = piece
    part = m[:END_ROWS] if upper else m[-END_ROWS:]
    r = rows.start if upper else rows.stop - END_ROWS
    return cols.start + float(np.nonzero(part)[1].mean()), r + END_ROWS / 2.0


def time_scale(piece):
    """Seconds against column: (px per s, twice its standard error, rms and largest misfit in px)."""
    _, cols, m = piece
    top = m.argmax(0)
    tall = top < 0.4 * m.shape[0]                  # columns where a tick stands above the line
    lab, n = label(tall)
    at = [cols.start + float(np.nonzero(lab == i)[0].mean()) for i in range(1, n + 1)]
    if len(at) != len(TICKS):
        raise ValueError("time scale: %d ticks, expected %d" % (len(at), len(TICKS)))
    slope, zero = np.polyfit(TICKS, at, 1)
    resid = np.array(at) - (slope * np.array(TICKS) + zero)
    spread = np.array(TICKS) - np.mean(TICKS)
    se = np.sqrt((resid ** 2).sum() / (len(at) - 2) / (spread ** 2).sum())
    return float(slope), 2.0 * float(se), float(np.sqrt((resid ** 2).mean())), float(np.abs(resid).max())


def foot(piece):
    """Column where the lower edge leaves the resting line, for a rise joined to it."""
    _, cols, m = piece
    bot = m.shape[0] - 1.0 - m[::-1].argmax(0)
    for c in range(200, m.shape[1]):
        rest = np.median(bot[max(c - 150, 0):c - 20])
        if bot[c] < rest - 30:                     # the right side of the rise: half a line back
            pen = np.median(m[:, 100:300].sum(0))
            return cols.start + c - pen / 2.0
    raise ValueError("no rise found")


def read(image, at):
    g = np.asarray(image, dtype=float)
    if g.ndim == 3:
        g = g[:, :, :3].mean(2)
    parts = pieces(g < 128)
    h, w = g.shape
    scale = max((p for p in parts if p[0].start > 0.8 * h), key=lambda p: p[2].shape[1])
    px_s, px_s_half, rms, worst = time_scale(scale)
    lines = sorted((p for p in parts if p[1].start < 80 and p[2].shape[1] > 400), key=lambda p: p[0].stop)
    rest_a, rest_b = lines[0], lines[1]            # the resting lines of A and B, from the top

    band_a = sorted((p for p in parts if p[0].start < rest_a[0].start and p[0].stop > rest_a[0].start - 60
                     and p[1].start > LABEL_COLUMNS and p[1].start < RIGHT_LIMIT), key=lambda p: p[1].start)
    band_b = sorted((p for p in parts if p[0].start > rest_a[0].stop + 100 and p[0].stop < rest_b[0].stop + 60
                     and p[1].start > LABEL_COLUMNS), key=lambda p: p[1].start)
    make_a = tip(band_a[0], False)[0]
    make_b = foot(rest_b)
    out = []
    for name, current, make, train in (("A", 1.08, make_a, band_a), ("B", 1.00, make_b, [rest_b] + band_b)):
        for i, (before, after) in enumerate(zip(train[:-1], train[1:]), start=1):
            x0, r0 = tip(before, True)
            x1, r1 = tip(after, False)
            if not 0 < x1 - x0 < 60:
                raise ValueError("record %s: gap %d is %.0f px wide" % (name, i, x1 - x0))
            mid = (x0 + x1) / 2.0
            t = (mid - make) / px_s
            half = (x1 - x0) / 2.0 + float(np.sqrt(END_HALF ** 2 + MAKE_HALF ** 2 + worst ** 2
                                                         + (px_s_half * t) ** 2))
            out.append({"x": current, "y": t, "lo": max(t - half / px_s, 0.0), "hi": t + half / px_s,
                        "px": [mid, (r0 + r1) / 2.0],
                        "note": "record %s (%.2f), impulse %d; trace breaks off at %.3f s and starts again at %.3f s; "
                                "make at column %.0f; scale %.1f px/s, misfit rms %.1f px, max %.1f px"
                                % (name, current, i, (x0 - make) / px_s, (x1 - make) / px_s, make, px_s, rms, worst)})
    return out

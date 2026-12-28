"""Second, independent reading of Fig. 1(D), inset: the red curve ('Syst. Size').

The inset is a closed box whose four edges all show. Its labels sit at the corners
(40 and 60 under the left and right edges, 0 and 1E-5 beside the bottom and top
edges), so both axes are calibrated on the centre lines of the box edges. The box
has one small tick in the middle of its top edge and one in the middle of its
bottom edge; taken as 50 ms, they check the x axis.

The red curve is a thick stroke drawn over the green one and under a thinner black
one ('Exact'). It is read as the middle of the red stroke in the column: halfway
between its upper and lower border. A border counts as seen when what lies beyond
it is not black. Where the black covers a border, the other border and the typical
vertical thickness of the stroke (median over the columns that show both) are
used, and the interval is widened.
"""
import numpy as np

X_LEFT, X_RIGHT, X_MID = 40.0, 60.0, 50.0
Y_BOTTOM, Y_TOP = 0.0, 1e-5


def _segments(flags):
    """(first, last) of each run of True in a 1-D boolean array."""
    f = np.concatenate([[False], np.asarray(flags, bool), [False]])
    d = np.diff(f.astype(int))
    return list(zip(np.where(d == 1)[0].tolist(), (np.where(d == -1)[0] - 1).tolist()))


def _colours(image):
    a = np.asarray(image)[..., :3].astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    red = (r > 150) & (g < 120) & (b < 120)
    black = (r < 100) & (g < 100) & (b < 100)
    return red, black


def _box(black):
    h, w = black.shape
    # vertical edges: columns black over a long unbroken stretch (the curves cross
    # the side edges, so no stretch spans the whole height; the label glyphs are shorter)
    longest_col = np.array([max([e - s + 1 for s, e in _segments(black[:, c])] or [0]) for c in range(w)])
    vcols = _segments(longest_col > 0.15 * h)
    left, right = vcols[0], vcols[-1]
    longest_row = np.array([max([e - s + 1 for s, e in _segments(black[r, :])] or [0]) for r in range(h)])
    hrows = _segments(longest_row > 0.4 * w)
    top, bottom = hrows[0], hrows[-1]
    return left, right, top, bottom


def _tick_centre(black, row, c0, c1):
    seg = _segments(black[row, c0:c1])
    if len(seg) != 1:
        return None
    return c0 + 0.5 * (seg[0][0] + seg[0][1])


def read(image, at):
    red, black = _colours(image)
    left, right, top, bottom = _box(black)
    xl, xr = 0.5 * sum(left), 0.5 * sum(right)
    yt, yb = 0.5 * sum(top), 0.5 * sum(bottom)
    line_w = float(np.mean([left[1] - left[0], right[1] - right[0], top[1] - top[0], bottom[1] - bottom[0]])) + 1

    px_per_ms = (xr - xl) / (X_RIGHT - X_LEFT)
    y_per_px = (Y_TOP - Y_BOTTOM) / (yb - yt)

    # the two mid ticks, just inside the top and the bottom edge
    c0, c1 = left[1] + 30, right[0] - 30
    ticks = [_tick_centre(black, top[1] + 5, c0, c1), _tick_centre(black, bottom[0] - 5, c0, c1)]
    x_mid = xl + (X_MID - X_LEFT) * px_per_ms
    misfits = [abs(t - x_mid) for t in ticks if t is not None]
    x_misfit = max(misfits) if misfits else float("nan")
    # the edges should have one line width: their spread is how well a centre line is placed
    widths = [left[1] - left[0] + 1, right[1] - right[0] + 1, top[1] - top[0] + 1, bottom[1] - bottom[0] + 1]
    edge_px = 1.0 + 0.5 * (max(widths) - min(widths))

    r_lo, r_hi = top[1] + 20, bottom[0] - 20          # rows inside the box, clear of the ticks

    def stroke(c):
        """Top and bottom row of the red stroke (with the black over it) in column c."""
        rr = np.where(red[r_lo:r_hi, c])[0] + r_lo
        if len(rr) == 0:
            return None
        t, b = int(rr.min()), int(rr.max())
        top_seen = not black[t - 3:t, c].any()
        bot_seen = not black[b + 1:b + 4, c].any()
        return t, b, top_seen, bot_seen

    cols = range(left[1] + 3, right[0] - 2)
    full = [s[1] - s[0] + 1 for s in (stroke(c) for c in cols) if s is not None and s[2] and s[3]]
    typical = float(np.median(full)) if full else float("nan")
    spread = float(np.percentile(full, 84) - np.percentile(full, 16)) / 2 if full else float("nan")

    def centre(c):
        s = stroke(c)
        if s is None:
            return None, None
        t, b, ts, bs = s
        if ts and bs:
            return 0.5 * (t + b), True
        if ts:
            return t + 0.5 * (typical - 1), False
        if bs:
            return b - 0.5 * (typical - 1), False
        return None, None

    out = []
    for x in at:
        cx = xl + (x - X_LEFT) * px_per_ms
        c = int(round(cx))
        row, both = centre(c)
        if row is None:
            out.append({"x": x, "y": None, "note": "no border of the red stroke shows in this column"})
            continue
        # how far the centre moves within the x uncertainty
        dx = int(np.ceil((0.0 if np.isnan(x_misfit) else x_misfit) + edge_px + 1))
        near = [centre(k)[0] for k in range(c - dx, c + dx + 1)]
        near = [v for v in near if v is not None]
        slope = 0.5 * (max(near) - min(near))
        border = 2.0 if both else 2.0 + spread          # px: antialiased borders; or a borrowed thickness
        calib = 2.0 * edge_px                           # px: two edge centre lines
        half = float(np.sqrt(border ** 2 + slope ** 2 + calib ** 2))
        y = Y_BOTTOM + (yb - row) * y_per_px
        note = ("middle of the red stroke, both borders seen" if both else
                "one border of the red stroke under the black; typical stroke thickness "
                f"({typical:.0f} px) used from the other")
        note += f"; mid ticks {x_misfit:.2f} px from 50 ms; box line {line_w:.1f} px"
        out.append({"x": x, "y": y, "lo": y - half * y_per_px, "hi": y + half * y_per_px,
                    "px": [c, int(round(row))],
                    "px_lo": int(round(row - half)), "px_hi": int(round(row + half)),
                    "note": note})
    return out

"""Fig. 11 (p. 22), right-hand column: the observed membrane currents of axon 31 at 4 degC under voltage
clamp, records A (top) to J (bottom), each on its own zero and on the scale bracket of its group.

Everything is found in the crop; the only numbers typed in are the printed labels (the two time
scales, the brackets 20, 100, 500, 500 and 1000 microA/cm2) and which records a bracket serves, which
the legend prints ("The current scale changes after b, B; c, C; d, D and f, F").

Long lines. The connected pieces of ink wider than `WIDE` px are, from the top, the traces A to D,
the upper time bar, the traces E to J and the lower time bar (they do not touch one another).

Time. The marks standing on a time bar are matched to 0, 2 ... 22 msec (upper bar, records A to D;
labels 0, 10, 20 printed) and 0, 0.5 ... 7.5 msec (lower bar, records E to J; labels 0 to 7 printed).

Zero. The zero of a record is the level stroke drawn before the step, left of the mark 0: the ink
run of line thickness in the columns there that lies on the longest level band near the start of the
trace. Its level is the median of its centres. Upward is positive: the paper takes inward current as
positive, and the early inward (sodium) current of the depolarizations is drawn upward.

Scale. A bracket is a vertical stroke with an arm at each end; its length is taken between the
centres of the arms.

Trace. In a column the trace is the lowest ink run of its piece; the columns of a bracket that
touches it (record G) are left out, and so are the first `TIP` columns, where the end of the line is
cut obliquely. The value at t is that of a parabola through the centres within +-`WINDOW` columns.

Interval (95%), in rows: half the height of the line as a column cuts it + twice the rms residual of
the local fit + 0.5 px + |slope| x misfit of the time marks + half the thickness of the zero stroke
+ the tilt of the record's time bar against the page x the distance from the zero stroke (the zero is
drawn only before the step, and is continued level); and half an arm's thickness over the bracket's
length as a relative uncertainty of the scale.
"""
import importlib.util
import os

import numpy as np
from scipy import ndimage as ndi

_d = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("_hh", os.path.join(_d, "_hh.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
D = H.D

RECORDS = "ABCDEFGHIJ"
UPPER = [2.0 * k for k in range(12)]
LOWER = [0.5 * k for k in range(16)]
BRACKETS = [20.0, 100.0, 500.0, 500.0, 1000.0]                   # printed labels, from the top
SERVES = dict(zip(RECORDS, [0, 0, 1, 2, 3, 3, 4, 4, 4, 4]))       # legend
WIDE = 1900
TIP = 25
WINDOW = 20


def _runs(v):
    d = np.flatnonzero(np.diff(np.concatenate(([0], v.astype(np.int8), [0]))))
    return [(int(a), int(b) - 1) for a, b in zip(d[0::2], d[1::2])]


def _time_axis(piece, labels):
    """Axis from the marks standing on a bar, and the tilt of the bar (rows per column)."""
    c0, c1, r0, m = piece
    cols = np.arange(m.shape[1])
    low = np.array([_runs(m[:, c])[-1] for c in cols])
    height = low[:, 1] - low[:, 0] + 1
    thick = float(np.median(height))
    marks = H._groups([int(c) for c in cols if height[c] >= 1.8 * thick], 40)
    t = H._subset(marks, labels)
    plain = height <= 1.3 * thick
    tilt = float(np.polyfit(cols[plain], low[plain].mean(axis=1), 1)[0])
    ax = D.Axis("linear", [(c0 + p, v) for p, v in zip(t, labels)])
    return dict(x=ax, xmis=max(ax.residual_px, 0.5), tilt=tilt, marks=[c0 + p for p in t])


def _brackets(ink):
    """The vertical strokes right of the middle of the crop, 180 px or taller, with an arm at each end."""
    Hh, W = ink.shape
    strokes = []
    for c in range(W // 2, W):
        for a, b in _runs(ink[:, c]):
            if b - a + 1 >= 180:
                for s in strokes:
                    if c - s["c1"] <= 2 and a <= s["b"] and b >= s["a"]:
                        s["c1"], s["a"], s["b"] = c, min(a, s["a"]), max(b, s["b"])
                        break
                else:
                    strokes.append(dict(c0=c, c1=c, a=a, b=b))
    out = []
    for s in sorted(strokes, key=lambda s: s["a"]):
        ends = []
        for side in (s["c0"] - 12, s["c1"] + 12):     # the arms, a little left and right of the stroke
            rr = [(p, q) for p, q in _runs(ink[s["a"] - 8:s["b"] + 9, side]) if q - p + 1 <= 26]
            if len(rr) >= 2:
                ends.append([(p + q) / 2 + 0.5 + s["a"] - 8 for p, q in (rr[0], rr[1])] + [np.mean([q - p + 1 for p, q in rr[:2]])])
        if not ends:
            continue
        top, bot, thick = np.mean(ends, axis=0)
        if bot - top < 0.8 * (s["b"] - s["a"]):
            continue
        out.append(dict(top=float(top), bot=float(bot), px=float(bot - top), rel=float(thick / 2 / (bot - top)),
                        cols=(s["c0"] - 45, s["c1"] + 45)))
    if len(out) != len(BRACKETS):
        raise ValueError(f"expected five scale brackets, found {out}")
    return out


def geometry(image):
    ink = H.ink_mask(image)
    lab, _ = ndi.label(ink, np.ones((3, 3)))
    pieces = []
    for j, (r, c) in enumerate(ndi.find_objects(lab), start=1):
        if c.stop - c.start >= WIDE:
            m = lab[r, c] == j
            pieces.append((float(np.nonzero(m)[0].mean() + r.start), (c.start, c.stop, r.start, m)))
    pieces = [p for _, p in sorted(pieces, key=lambda q: q[0])]
    if len(pieces) != 12:
        raise ValueError(f"expected ten traces and two time bars, found {len(pieces)} long pieces")
    return dict(ink=ink, upper=_time_axis(pieces.pop(4), UPPER), lower=_time_axis(pieces.pop(-1), LOWER),
                traces=pieces, brackets=_brackets(ink))


def _zero(g, k, ax):
    """The level stroke before the step: its centre row, half thickness and right end."""
    c0, c1, r0, m = g["traces"][k]
    left, right = int(ax["marks"][0]) - 260, int(ax["marks"][0]) - 30
    start = max(c0 + 5, int(ax["marks"][0]) + 10)
    rows = np.flatnonzero(m[:, start - c0])
    near = rows.mean() + r0
    strip = g["ink"][:, left:right + 1]
    best = None
    for a, b in H._bands(strip.mean(axis=1) >= 0.5):
        ctr = (a + b) / 2
        if b - a + 1 <= 45 and (best is None or abs(ctr - near) < abs(best - near)):
            best = ctr
    if best is None or abs(best - near) > 90:
        raise ValueError(f"record {RECORDS[k]}: no zero stroke near the start of the trace ({best}, {near:.0f})")
    ctr, thick = [], []
    for c in range(left, right + 1):
        for a, b in _runs(g["ink"][:, c]):
            if a - 6 <= best <= b + 6 and b - a + 1 <= 45:
                ctr.append((a + b) / 2 + 0.5)
                thick.append(b - a + 1)
    if len(ctr) < 150:
        raise ValueError(f"record {RECORDS[k]}: the zero stroke is seen in {len(ctr)} columns only")
    return float(np.median(ctr)), float(np.median(thick)) / 2, right


def curve(image, at, rec, g=None):
    g = g or geometry(image)
    k = RECORDS.index(rec)
    ax = g["upper"] if rec in "ABCD" else g["lower"]
    c0, c1, r0, m = g["traces"][k]
    zero, zhalf, zend = _zero(g, k, ax)
    br = g["brackets"][SERVES[rec]]
    ppu = br["px"] / BRACKETS[SERVES[rec]]
    first = max(c0, int(ax["marks"][0])) + TIP
    path = {}
    for c in range(first, c1 - 5):
        if any(q["cols"][0] <= c <= q["cols"][1] and r0 <= q["bot"] + 40 and q["top"] < r0 + m.shape[0]
               and len(_runs(m[:, c - c0])) and _runs(m[:, c - c0])[-1][0] + r0 <= q["bot"] + 25 for q in g["brackets"]):
            continue
        a, b = _runs(m[:, c - c0])[-1]
        path[c] = ((a + b) / 2 + 0.5 + r0, (b - a + 1) / 2)
    cols = np.array(sorted(path), float)
    out = []
    for xv in at:
        xv = float(xv)
        pc = ax["x"].to_pixel(xv)
        sel = cols[np.abs(cols + 0.5 - pc) <= WINDOW]
        if len(sel) < WINDOW or not (sel[0] - 2 <= pc <= sel[-1] + 3):
            out.append({"x": xv, "y": None, "note": "no clean trace at this time (before its start, after its end, or under a scale bracket)"})
            continue
        rr = np.array([path[int(c)][0] for c in sel])
        co = np.polyfit(sel + 0.5 - pc, rr, 2)
        res = rr - np.polyval(co, sel + 0.5 - pc)
        row, slope = float(co[2]), abs(float(co[1]))
        half = float(np.median([path[int(c)][1] for c in sel]))
        h = (half + 2 * float(np.sqrt(np.mean(res ** 2))) + 0.5 + slope * ax["xmis"] + zhalf
             + abs(ax["tilt"]) * max(0.0, pc - zend))
        y = (zero - row) / ppu
        e = h / ppu + abs(y) * br["rel"]
        out.append({"x": xv, "y": float(y), "lo": float(y - e), "hi": float(y + e), "px": [float(pc), row],
                    "px_lo": float(row - h), "px_hi": float(row + h), "note": ""})
    return out

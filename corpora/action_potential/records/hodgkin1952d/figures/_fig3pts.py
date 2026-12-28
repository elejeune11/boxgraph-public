"""Fig. 3 (p. 9): the circles (measured rise of g_K of axon 17) of the twelve records A to L, each
on its own zero and scale. The axes, the stubs and the two scales are those of _fig3.py (same
crop, same code): time from the 11 tick marks of the time bar, the zero of a record from the stub
at the foot of its piece of the ordinate, the scale of A to J from the marks of piece A and that
of K and L from the stub and the mark labelled 1 of piece K.

Circles. Right of the ordinate line and above the time bar, a circle is found by the paper it
encloses: an enclosed region of paper (a speck of ink inside it filled in) whose height and width
are both within a quarter of the median of the round enclosed regions (so the size comes from the
image), that differ by at most 6 px, with at least `FILL` of its box covered (a disk covers
0.785). The wedges of paper shut in between two circles, a curve and a stub are not round and
are dropped. This separates circles whose rings touch each other, the curve or the stub, as the
four of the first 0.8 msec of each record do. Its centre is the centroid of that region. A circle
a curve runs through has its paper in two pieces: two enclosed regions whose common box is of
hole size, round, and otherwise ink are read as one circle at the centre of that box, with a
wider interval, and the reading says so.
Left out:
- the band of the time axis where the depolarizations are printed (`LETTERS`, msec): the loops
  of 6, 8 and 9 are of circle size; no circle stands in that band;
- everything right of the end of the time bar: the circles drawn there, on the short separate
  strokes beside the letters F to L, have no time and are not read.

Records. The twelve curves are followed as in _fig3.py. In the column of a circle each record has
a reference row: its curve there (interpolated across the stretches a circle hides; held level
beyond the two ends of what was followed). A circle belongs to the record whose reference row is
nearest, and is kept only if that row is nearer than 0.6 of the distance to the second nearest;
otherwise it is returned without a value under the nearest record.

Interval (95%) of a centre: `HOLE_PX` (`CUT_PX` for a hole in two pieces) + the ordinate misfit
+ the half-thickness of the record's stub (its zero), as for the curves.
"""
import importlib.util
import os

import numpy as np
from scipy import ndimage as ndi

_d = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("_fig3", os.path.join(_d, "_fig3.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)

LETTERS = (10.2, 11.12)  # msec: the depolarizations printed on the curves
SHARE = 0.6
HOLE_PX = 3.0           # 95% half-interval of the centre of a whole hole, px
CUT_PX = 8.0            # and of a hole in two pieces
FILL = 0.68             # a hole covers at least this much of its box (a disk covers 0.785)


def _masks(g):
    ink = g["ink"]
    r0, _ = g["xband"]
    _, c1 = g["yband"]
    m = ink.copy()
    m[r0 - 160:, :] = False
    m[:, :c1 + 4] = False
    m[:g["pieces"][0][0] - 40, :] = False      # the text above the figure
    return m, ndi.binary_fill_holes(m)


def holes(g, m, filled):
    """Enclosed regions of paper, with their boxes and centroids."""
    hl, hn = ndi.label(~m & filled)
    out = []
    for j, hs in enumerate(ndi.find_objects(hl), start=1):
        hc = hl[hs] == j
        if max(hc.shape) <= 60:
            hc = ndi.binary_fill_holes(hc)     # a speck of ink inside the hole
        a, c = np.nonzero(hc)
        out.append(dict(h=hs[0].stop - hs[0].start, w=hs[1].stop - hs[1].start, area=int(hc.sum()),
                        top=hs[0].start, bot=hs[0].stop, left=hs[1].start, right=hs[1].stop,
                        row=float(a.mean() + hs[0].start + 0.5), col=float(c.mean() + hs[1].start + 0.5)))
    return out, hl


def _bar_end(g):
    r0, r1 = g["xband"]
    row = g["ink"][(r0 + r1) // 2]
    c = g["yband"][1]
    gap, end = 0, c
    while c < len(row) and gap <= 6:
        if row[c]:
            end, gap = c, 0
        else:
            gap += 1
        c += 1
    return end


def circles(g):
    m, filled = _masks(g)
    hs, hl = holes(g, m, filled)
    rough = [h for h in hs if 20 <= h["h"] <= 50 and abs(h["h"] - h["w"]) <= 6 and h["area"] >= FILL * h["h"] * h["w"]]
    if len(rough) < 20:
        raise ValueError(f"only {len(rough)} round holes")
    size = float(np.median([(h["h"] + h["w"]) / 2 for h in rough]))
    g["hole_size"] = size
    end = g["bar_end"] = _bar_end(g)

    def placed(col):
        t = g["x"].to_value(col)
        return not (LETTERS[0] < t < LETTERS[1]) and col <= end

    out = []
    used = np.zeros(len(hs), bool)
    for k, h in enumerate(hs):
        if (0.75 * size <= h["h"] <= 1.25 * size and 0.75 * size <= h["w"] <= 1.25 * size
                and abs(h["h"] - h["w"]) <= 6 and h["area"] >= FILL * h["h"] * h["w"]):
            used[k] = True
            if placed(h["col"]):
                out.append(dict(col=h["col"], row=h["row"], cut=False))
    # a circle a curve runs through: its hole is in two pieces, side by side or one above the other,
    # that together fill a box of hole size
    rest = [h for k, h in enumerate(hs) if not used[k] and h["area"] >= 60 and max(h["h"], h["w"]) <= 1.25 * size]
    for i in range(len(rest)):
        for j in range(i + 1, len(rest)):
            p, q = rest[i], rest[j]
            top, bot = min(p["top"], q["top"]), max(p["bot"], q["bot"])
            left, right = min(p["left"], q["left"]), max(p["right"], q["right"])
            hh, ww = bot - top, right - left
            if not (0.75 * size <= hh <= 1.25 * size and 0.75 * size <= ww <= 1.25 * size and abs(hh - ww) <= 8):
                continue
            # the box, apart from the two pieces, is ink (the curve), and the box of a disk around it is closed
            box = m[top:bot, left:right]
            paper = (~box).sum() - p["area"] - q["area"]
            if paper > 0.05 * hh * ww or p["area"] + q["area"] < 0.3 * hh * ww:
                continue
            col, row = (left + right) / 2, (top + bot) / 2
            if placed(col):
                out.append(dict(col=float(col), row=float(row), cut=True))
    return out


def reference_rows(image, prep):
    """Per record: a function column -> row of its curve (interpolated; held beyond the ends)."""
    refs = []
    for rec in F.RECORDS:
        _, path = F.trace(image, rec, prep)
        cols = np.array(sorted(path), float)
        rows = np.array([path[int(c)][0] for c in cols], float)
        refs.append((cols, rows))
    return refs


def assign(image):
    prep = F.prepare(image)
    g = prep[0]
    cs = circles(g)
    refs = reference_rows(image, prep)
    per = {r: [] for r in F.RECORDS}
    for b in cs:
        d = np.array([abs(float(np.interp(b["col"], cols, rows)) - b["row"]) for cols, rows in refs])
        order = np.argsort(d)
        k = int(order[0])
        b["dist"], b["dist2"] = float(d[order[0]]), float(d[order[1]])
        b["sure"] = b["dist"] <= SHARE * b["dist2"]
        per[F.RECORDS[k]].append(b)
    return g, per


def points(image, rec):
    g, per = assign(image)
    cal = F.calibration(g, rec)
    out = []
    for b in sorted(per[rec], key=lambda b: b["col"]):
        col, row = b["col"], b["row"]
        e = CUT_PX if b["cut"] else HOLE_PX
        note = ("circle whose hole a curve cuts in two: centre of the box of the two pieces" if b["cut"]
                else "open circle, centre of its paper hole")
        t = round(float(cal.x.to_value(col)), 3)
        if not b["sure"]:
            out.append({"x": t, "y": None, "note": "a circle about as near the curve of another record as this one's "
                        "(%.0f and %.0f px): not given to either" % (b["dist"], b["dist2"])})
            continue
        h = e + cal.ymis
        y = cal.y.to_value(row)
        lo, hi = sorted((cal.y.to_value(row - h), cal.y.to_value(row + h)))
        out.append({"x": t, "y": y, "lo": lo, "hi": hi, "px": [col, row], "px_lo": row - h, "px_hi": row + h,
                    "note": note})
    return out

"""Shared reading code for the lifetime-against-force panels of Fig. 2 and Fig. S11.

Each panel has a horizontal force axis at the bottom with outward ticks every 2 pN (-20 ... 20 or
-22 ... 22), a vertical lifetime axis drawn at zero force with ticks to its left (labels 2, 4, ...),
a model curve (red or green), and filled circles whose area is proportional to the number of events
in each 2-pN bin (no error bars). Fig. 2A has an inset (a black box with a red and blue scheme) that is
left out. Everything is found in the image; the reading files give only the printed tick labels,
the colours and which series to read.
"""

import numpy as np
from scipy import ndimage as ndi

COLOURS = {
    "red": lambda im: (im[..., 0] > 170) & (im[..., 1] < 110) & (im[..., 2] < 120),
    # the blue circles of Fig. 2 (about 56, 104, 184), also where the light confidence envelope is drawn
    # over them (the envelope alone is nearly grey: blue minus red about 16)
    "blue": lambda im: (im[..., 2] - im[..., 0] > 40) & (im[..., 2] >= 180) & (im[..., 1] < im[..., 2] - 30),
    # the green circles and curve of Fig. S11 (bright green markers, dark green line)
    # (circles about 8, 168, 88; the fitted line about 8, 104, 56)
    "green": lambda im: (im[..., 1] > 140) & (im[..., 0] < 90) & (im[..., 2] < 140) & (im[..., 1] - im[..., 0] > 80),
    "darkgreen": lambda im: (im[..., 1] > 60) & (im[..., 1] <= 135) & (im[..., 0] < 60) & (im[..., 2] < 90)
    & (im[..., 1] - im[..., 0] > 30),
}


def _runs(v):
    d = np.diff(np.concatenate([[0], v.astype(np.int8), [0]]))
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)))


def black_mask(im):
    im = im.astype(int)
    g = im.mean(axis=2)
    spread = im.max(axis=2) - im.min(axis=2)
    return (g < 120) & (spread < 60)


def longest_run(v):
    r = _runs(v)
    return max((e - s for s, e in r), default=0)


class Linear:
    def __init__(self, px, val):
        px, val = np.asarray(px, float), np.asarray(val, float)
        self.b, self.a = np.polyfit(px, val, 1)
        self.misfit_px = float(np.max(np.abs((val - self.a) / self.b - px)))

    def value(self, p):
        return self.a + self.b * p

    def px(self, v):
        return (v - self.a) / self.b


def axes(im, y_labels, x_labels):
    blk = black_mask(im)
    H, W = blk.shape
    # x axis: a long, nearly horizontal dark line in the lower part (in Fig. 2B it is slightly slanted);
    # its top and bottom edges are fitted as straight lines across the columns
    line = ndi.binary_opening(blk, structure=np.ones((1, 301), bool))
    line[: H // 3] = False
    lab, n = ndi.label(line, structure=np.ones((3, 3), bool))
    widths = [(sl[1].stop - sl[1].start, i + 1) for i, sl in enumerate(ndi.find_objects(lab))]
    line = lab == max(widths)[1]  # the widest line is the axis (not an inset's frame)
    cols =np.flatnonzero(line.any(axis=0))
    tops = np.array([np.flatnonzero(line[:, c])[0] for c in cols], float)
    bots = np.array([np.flatnonzero(line[:, c])[-1] for c in cols], float)
    pt, pb = np.polyfit(cols, tops, 1), np.polyfit(cols, bots, 1)
    cc_all = np.arange(W)
    top = np.floor(np.polyval(pt, cc_all)).astype(int)
    bot = np.ceil(np.polyval(pb, cc_all)).astype(int)
    xr0, xr1 = top, bot
    # y axis: the column with the longest dark run above the x axis
    above = int(top.min()) - 2
    colrun = np.array([longest_run(blk[:above, c]) for c in range(W)])
    yc = int(np.argmax(colrun))
    ycols = [c for c in range(max(0, yc - 30), min(W, yc + 30)) if colrun[c] >= 0.9 * colrun[yc]]
    yc0, yc1 = min(ycols), max(ycols)
    # y ticks: rows where a dark run reaches out to the left of the y axis
    left = np.zeros(H, int)
    for r in range(above - 3):
        k = 0
        while yc0 - 1 - k >= 0 and blk[r, yc0 - 1 - k]:
            k += 1
        left[r] = k
    cand = (left >= 12) & (left <= 120)
    groups = [(s, e) for s, e in _runs(cand) if e - s >= 2]
    ticks = [(s + e - 1) / 2 for s, e in groups]
    if len(ticks) != len(y_labels):
        raise ValueError(f"found {len(ticks)} y ticks at rows {[round(t) for t in ticks]}, expected {len(y_labels)}")
    ya = Linear(sorted(ticks, reverse=True), sorted(y_labels))
    # x ticks: columns where a dark run goes down from the x axis
    down = np.zeros(W, int)
    for c in range(W):
        k = 0
        while xr1[c] + 1 + k < H and blk[xr1[c] + 1 + k, c]:
            k += 1
        down[c] = k
    cand = (down >= 12) & (down <= 120)
    groups = [(s, e) for s, e in _runs(cand) if e - s >= 2]
    xt = [(s + e - 1) / 2 for s, e in groups]
    if len(xt) != len(x_labels):
        raise ValueError(f"found {len(xt)} x ticks at columns {[round(t) for t in xt]}, expected {len(x_labels)}")
    xa = Split(sorted(xt), sorted(x_labels))
    return blk, (xr0, xr1), (yc0, yc1), xa, ya


class Split:
    """A force axis calibrated separately on each side of zero (in Fig. S11 the tick spacing differs on
    the two sides by about 4%; in Fig. 2 the two fits agree)."""

    def __init__(self, px, val):
        px, val = np.asarray(px, float), np.asarray(val, float)
        self.neg = Linear(px[val <= 0], val[val <= 0])
        self.pos = Linear(px[val >= 0], val[val >= 0])
        self.zero = (self.neg.px(0) + self.pos.px(0)) / 2
        self.misfit_px = max(self.neg.misfit_px, self.pos.misfit_px)

    def value(self, p):
        return self.neg.value(p) if p <= self.zero else self.pos.value(p)

    def px(self, v):
        return self.neg.px(v) if v <= 0 else self.pos.px(v)


def inset_box(blk, xrows):
    """The inset of Fig. 2A: a rectangle of long dark lines above the x axis, in the right half."""
    H, W = blk.shape
    rows = [r for r in range(int(xrows[0].min()) - 10) if longest_run(blk[r, W // 2:]) > 0.15 * W]
    if not rows:
        return None
    r0, r1 = min(rows), max(rows)
    cols = [c for c in range(W // 2, W) if longest_run(blk[r0:r1 + 1, c]) > 0.8 * (r1 - r0)]
    if not cols:
        return None
    return (min(cols) - 8, r0 - 8, max(cols) + 8, r1 + 8)


def setup(im, y_labels, x_labels, with_inset):
    blk, xrows, ycols, xa, ya = axes(im, y_labels, x_labels)
    box = inset_box(blk, xrows) if with_inset else None
    keep = np.ones(blk.shape, bool)
    rows = np.arange(blk.shape[0])[:, None]
    keep &= rows < (xrows[0] - 2)[None, :]  # nothing is read on or below the x axis
    if box is not None:
        c0, r0, c1, r1 = box
        keep[max(0, r0):r1, max(0, c0):c1] = False
    cal = f"x ticks misfit {xa.misfit_px:.1f} px, y ticks misfit {ya.misfit_px:.1f} px"
    return blk, xrows, ycols, xa, ya, keep, cal


def read_curve(image, at, y_labels, x_labels, colour, with_inset=False):
    im = image[..., :3].astype(int)
    blk, xrows, ycols, xa, ya, keep, cal = setup(im, y_labels, x_labels, with_inset)
    mask = COLOURS[colour](im) & keep
    out = []
    for x in at:
        c = int(round(xa.px(x)))
        col = mask[:, max(0, c - 1):c + 2].any(axis=1)
        runs = _runs(col)
        if not runs:
            out.append({"x": x, "y": None, "note": f"no {colour} curve in this column (hidden or outside)"})
            continue
        s, e = max(runs, key=lambda r: r[1] - r[0])
        row = (s + e - 1) / 2
        half = (e - s) / 2 + 1.0 + ya.misfit_px
        # the curve's slope over the column uncertainty (1 px plus the x misfit)
        cl, cr = max(0, c - 6), min(mask.shape[1] - 1, c + 6)
        rl = [r for r in _runs(mask[:, cl])]
        rr = [r for r in _runs(mask[:, cr])]
        slope = 0.0
        if rl and rr:
            a = max(rl, key=lambda r: r[1] - r[0])
            b = max(rr, key=lambda r: r[1] - r[0])
            slope = abs(((b[0] + b[1]) - (a[0] + a[1])) / 2) / max(cr - cl, 1)
        half += slope * (1.0 + xa.misfit_px)
        y = float(ya.value(row))
        lo, hi = sorted((float(ya.value(row + half)), float(ya.value(row - half))))
        note = f"{colour} curve, line {e - s} px thick; {cal}"
        if len(runs) > 1:
            note += f"; {len(runs)} {colour} runs in the column, the thickest read"
        out.append({"x": x, "y": y, "lo": lo, "hi": hi, "px": [float(c), float(row)],
                    "px_lo": float(row - half), "px_hi": float(row + half), "note": note})
    return out


def read_circles(image, y_labels, x_labels, colour, with_inset=False, line_colours=("red",), r_min=6.0,
                 min_fill=0.5, overlap=0.5):
    """Filled circles, found as the largest discs that fit inside the circles' colour together with the
    curves drawn over them (a curve crossing a circle would otherwise cut it in two). Discs are taken
    largest first; a disc must be mostly the circles' own colour (a disc inside a thick curve is not)."""
    im = image[..., :3].astype(int)
    blk, xrows, ycols, xa, ya, keep, cal = setup(im, y_labels, x_labels, with_inset)
    mask = COLOURS[colour](im) & keep
    over = np.zeros(mask.shape, bool)
    for lc in line_colours:
        over |= COLOURS[lc](im)
    union = (mask | over) & keep
    # fill the one-pixel seams between a curve and the circle it crosses
    union = ndi.binary_closing(union, iterations=2) & keep
    dt = ndi.distance_transform_edt(union)
    H, W = dt.shape
    # candidate centres: local maxima of the distance map, largest first
    peaks = (dt >= r_min) & (dt == ndi.maximum_filter(dt, size=5))
    pr_all, pc_all = np.nonzero(peaks)
    order = np.argsort(-dt[pr_all, pc_all], kind="stable")
    taken = np.zeros(dt.shape, bool)
    out = []
    for k in order:
        r, c = int(pr_all[k]), int(pc_all[k])
        R = float(dt[r, c])
        if taken[r, c]:
            continue
        # the centre of the plateau of the distance map at this maximum
        win = 3
        sl = (slice(max(0, r - win), r + win + 1), slice(max(0, c - win), c + win + 1))
        pr, pc = np.nonzero(dt[sl] >= R - 0.5)
        cr, cc = float(pr.mean() + sl[0].start), float(pc.mean() + sl[1].start)
        m = int(R) + 4
        r0, r1, c0, c1 = max(0, int(cr) - m), min(H, int(cr) + m + 1), max(0, int(cc) - m), min(W, int(cc) + m + 1)
        yy, xx = np.mgrid[r0:r1, c0:c1]
        d2 = (yy - cr) ** 2 + (xx - cc) ** 2
        disc = d2 <= R ** 2
        fill = mask[r0:r1, c0:c1][disc].mean()
        ov = over[r0:r1, c0:c1][disc].mean()
        taken[r0:r1, c0:c1] |= d2 <= (R + 2) ** 2
        if fill < min_fill:
            continue
        # what is left of a circle already taken (beside a curve or another circle) is not a new circle
        if any(np.hypot(cr - p["px"][1], cc - p["px"][0]) < p["_R"] + overlap * R for p in out):
            continue
        note =[cal, f"circle radius {R:.0f} px (area proportional to the number of events in the bin)"]
        dpx = 2.0 + ya.misfit_px
        if ov > 0.05:
            # the largest disc through a crossed circle can sit off its centre: widen by a fifth of the radius
            dpx += 0.2 * R
            note.append("a curve crosses the circle; the disc is fitted through it (interval widened by R/5)")
        x = float(xa.value(cc))
        y = float(ya.value(cr))
        lo, hi = sorted((float(ya.value(cr + dpx)), float(ya.value(cr - dpx))))
        out.append({"x": x, "y": y, "lo": lo, "hi": hi, "px": [cc, cr],
                    "px_lo": cr - dpx, "px_hi": cr + dpx, "note": "; ".join(note), "_R": R})
    return [{k: v for k, v in p.items() if k != "_R"} for p in sorted(out, key=lambda p: p["x"])]


def read_blobs(image, y_labels, x_labels, colour, close=12, min_area=40):
    """Filled circles as blobs of their colour, after closing the gaps that curves drawn across them leave
    (Fig. S11, a raster figure in which the confidence band tints parts of the circles). The centre is the
    centre of the blob's bounding box; a blob that is not round (cut by a curve at its edge) gets an
    interval of half the difference between its width and height."""
    im = image[..., :3].astype(int)
    blk, xrows, ycols, xa, ya, keep, cal = setup(im, y_labels, x_labels, False)
    mask = COLOURS[colour](im) & keep
    merged = ndi.binary_closing(mask, iterations=close) & keep
    lab, n = ndi.label(merged)
    out = []
    for i, sl in enumerate(ndi.find_objects(lab)):
        if ((lab[sl] == i + 1) & mask[sl]).sum() < min_area:
            continue
        r0, r1, c0, c1 = sl[0].start, sl[0].stop - 1, sl[1].start, sl[1].stop - 1
        w, h = c1 - c0 + 1, r1 - r0 + 1
        cc, cr = (c0 + c1) / 2, (r0 + r1) / 2
        dpx = 2.0 + ya.misfit_px + abs(w - h) / 2
        x, y = float(xa.value(cc)), float(ya.value(cr))
        lo, hi = sorted((float(ya.value(cr + dpx)), float(ya.value(cr - dpx))))
        out.append({"x": x, "y": y, "lo": lo, "hi": hi, "px": [cc, cr], "px_lo": cr - dpx, "px_hi": cr + dpx,
                    "note": f"{cal}; blob {w} x {h} px (area proportional to the number of events in the bin)"})
    return sorted(out, key=lambda p: p["x"])


def debug(image, y_labels, x_labels):
    im = image[..., :3].astype(int)
    blk = black_mask(im)
    return axes(im, y_labels, x_labels)[1:3]

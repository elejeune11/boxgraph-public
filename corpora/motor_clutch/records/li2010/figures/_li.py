"""Reading code shared by this record's figures: vector line plots (Mathematica style) with an L-shaped frame,
ticks drawn inward from the axes, curves in black, red, blue or green, solid, dashed, dotted or
dash-dotted, and (Fig. 5) filled markers.

Everything is found in the rendered crop. A reading file supplies only the printed tick labels it matched
(in order along each axis), the curve's colour, and, where several curves share a colour, the size range
of the connected pieces that make up the wanted curve (a solid curve is one long piece, a dashed one many
medium pieces, a dotted one many small pieces).

Calibration: the axes are the leftmost long vertical and lowest long horizontal dark lines; the ticks are
short dark runs perpendicular to them; the major (longest) ticks, evenly spaced, are matched in order to
the labels. The misfit of a straight-line fit through them is kept and added to every interval.
"""

import numpy as np
from scipy import ndimage


# ---------------------------------------------------------------- colours

def colour_mask(img, colour):
    r, g, b = (img[..., i].astype(int) for i in range(3))
    if colour == "black":
        return (r < 120) & (g < 120) & (b < 120)
    if colour == "red":
        return (r > 170) & (g < 120) & (b < 120)
    if colour == "blue":
        return (b > 170) & (r < 120) & (g < 140)
    if colour == "green":
        return (g > 150) & (r < 140) & (b < 140)
    raise ValueError(colour)


def _runs(v):
    """(start, end exclusive) of runs of True in a 1-d boolean array."""
    v = np.asarray(v, bool).astype(np.int8)
    d = np.diff(np.concatenate([[0], v, [0]]))
    return list(zip(np.nonzero(d == 1)[0].tolist(), np.nonzero(d == -1)[0].tolist()))


def _longest(v):
    rr = _runs(v)
    return max((e - s for s, e in rr), default=0)


# ---------------------------------------------------------------- calibration

class Lin:
    """value = a + b * pixel, fitted through (pixel, value) marks."""

    def __init__(self, marks):
        p = np.array([m[0] for m in marks], float)
        v = np.array([m[1] for m in marks], float)
        self.b, self.a = np.polyfit(p, v, 1)
        self.misfit_px = float(max(np.max(np.abs(p - (v - self.a) / self.b)), 0.5))
        self.marks = marks

    def value(self, p):
        return float(self.a + self.b * p)

    def px(self, v):
        return float((v - self.a) / self.b)


def _ticks(lengths, max_len, max_width):
    """Group neighbouring positions with a perpendicular dark run 3..max_len px long."""
    out, cur = [], []
    for p in range(len(lengths) + 1):
        ok = p < len(lengths) and 3 <= lengths[p] <= max_len
        if ok:
            cur.append(p)
        elif cur:
            if len(cur) <= max_width:
                out.append(((cur[0] + cur[-1]) / 2.0, int(max(lengths[q] for q in cur))))
            cur = []
    return out


def _even(cands, n):
    """The n candidates (sorted) that are most evenly spaced: try every first and last candidate."""
    c = sorted(cands)
    if len(c) == n:
        return c
    best, err = None, None
    for i in range(len(c)):
        for j in range(i + 1, len(c)):
            target = np.linspace(c[i], c[j], n)
            pick, e = [], 0.0
            for t in target:
                k = min(c, key=lambda q: abs(q - t))
                pick.append(k)
                e = max(e, abs(k - t))
            if len(set(pick)) == n and (err is None or e < err - 1e-9 or (abs(e - err) < 1e-9 and c[j] - c[i] > best[-1] - best[0])):
                best, err = pick, e
    if best is None:
        raise ValueError(f"cannot pick {n} evenly spaced ticks from {c}")
    return best


def _from_origin(cands, axis_px, origin, step, sign):
    """Where a curve hides some ticks (it runs along the axis): number the ticks found from the other axis
    line, whose value (origin) is printed at the crossing, in steps of the tick spacing. The spacing is the
    smallest gap between found ticks (gaps twice as large are a hidden tick)."""
    c = sorted(cands)
    gaps = np.diff(c)
    d0 = float(np.median(gaps[gaps <= 1.3 * np.min(gaps)]))
    d = float(np.median([g / round(g / d0) for g in gaps if round(g / d0) >= 1]))
    marks = []
    for p in c:
        u = sign * (p - axis_px) / d
        if abs(u - round(u)) > 0.2:  # off the grid: a curve meeting the axis, not a tick
            continue
        marks.append((p, origin + int(round(u)) * step))
    return marks


def _grid_match(cands, labels, sign):
    """Major ticks with some hidden (or a stray mark among them): the spacing is the commonest gap; the
    leftmost x tick is the first label (sign +1), the topmost y tick the last label (sign -1); the others
    are numbered from it, and marks off the grid are left out."""
    c = sorted(cands)
    gaps = np.diff(c)
    d0 = float(np.median(gaps[gaps <= 1.3 * np.min(gaps)]))
    d = float(np.median([g / round(g / d0) for g in gaps if round(g / d0) >= 1]))
    a = c[0]
    step = labels[1] - labels[0]
    start = labels[0] if sign > 0 else labels[-1]
    marks = []
    for p in c:
        u = (p - a) / d
        if abs(u - round(u)) > 0.2:
            continue
        v = start + sign * int(round(u)) * step
        if min(labels) - 1e-9 <= v <= max(labels) + 1e-9:
            marks.append((p, v))
    return marks


def calibrate(img, x_labels, y_labels, x_origin=None, y_origin=None, x_step=None, y_step=None):
    black = colour_mask(img, "black")
    H, W = black.shape
    col_len = np.array([_longest(black[:, c]) for c in range(W)])
    row_len = np.array([_longest(black[r, :]) for r in range(H)])
    ycols = np.nonzero(col_len >= 0.5 * col_len.max())[0]
    yc0 = int(ycols.min())
    ycols = [c for c in ycols if c - yc0 <= 12]
    xrows = np.nonzero(row_len >= 0.5 * row_len.max())[0]
    xr1 = int(xrows.max())
    xrows = [r for r in xrows if xr1 - r <= 12]
    yc1, xr0 = max(ycols), min(xrows)
    # extent of the axes
    rr = _runs(black[:, yc0])
    ys, ye = max(rr, key=lambda se: se[1] - se[0])
    rr = _runs(black[xr1, :])
    xs, xe = max(rr, key=lambda se: se[1] - se[0])
    plot_h, plot_w = xr0 - ys, xe - yc1
    # x ticks, inward (above the axis) and outward (below)
    up = np.zeros(W, int)
    down = np.zeros(W, int)
    for c in range(yc1 + 1, xe):
        k = 0
        while xr0 - 1 - k >= 0 and black[xr0 - 1 - k, c]:
            k += 1
        up[c] = k
        k = 0
        while xr1 + 1 + k < H and black[xr1 + 1 + k, c]:
            k += 1
        down[c] = k
    right = np.zeros(H, int)
    left = np.zeros(H, int)
    for r in range(ys, xr0):
        k = 0
        while yc1 + 1 + k < W and black[r, yc1 + 1 + k]:
            k += 1
        right[r] = k
        k = 0
        while yc0 - 1 - k >= 0 and black[r, yc0 - 1 - k]:
            k += 1
        left[r] = k
    maxw = 14
    xt = _ticks(up, 0.08 * plot_h, maxw) + _ticks(down, 0.08 * plot_h, maxw)
    yt = _ticks(right, 0.08 * plot_w, maxw) + _ticks(left, 0.08 * plot_w, maxw)
    xt = _merge(xt)
    yt = _merge(yt)
    xmaj = _major(xt)
    ymaj = _major(yt)
    if x_origin is None:
        try:
            xa = Lin(list(zip(_even(xmaj, len(x_labels)), x_labels)))
        except ValueError:  # a tick hidden by a curve: number the others from the leftmost (first label)
            xa = Lin(_grid_match(xmaj, x_labels, +1))
    elif x_step is None:
        xa = Lin(_from_origin(xmaj, (yc0 + yc1) / 2.0, x_origin, x_labels[1] - x_labels[0], +1))
    else:  # every tick, major and minor, in steps of x_step from the axis crossing
        xa = Lin(_from_origin([p for p, _ in xt], (yc0 + yc1) / 2.0, x_origin, x_step, +1))
    if y_origin is None:
        try:
            ysel = sorted(_even(ymaj, len(y_labels)), reverse=True)  # bottom to top
            ya = Lin(list(zip(ysel, y_labels)))
        except ValueError:  # a tick hidden by a curve: number the others from the topmost (last label)
            ya = Lin(_grid_match(ymaj, y_labels, -1))
    elif y_step is None:
        ya = Lin(_from_origin(ymaj, (xr0 + xr1) / 2.0, y_origin, y_labels[1] - y_labels[0], -1))
    else:
        ya = Lin(_from_origin([p for p, _ in yt], (xr0 + xr1) / 2.0, y_origin, y_step, -1))
    tick_x = max((n for _, n in xt), default=0)
    tick_y = max((n for _, n in yt), default=0)
    interior = (yc1 + tick_y + 3, ys, xe, xr0 - tick_x - 3)  # c0, r0, c1, r1
    return xa, ya, interior


def _major(ticks):
    """The major ticks: the longest length shared by at least two ticks (a curve that meets an axis
    gives one odd length, which is left out), and every tick within 4 px of it."""
    lens = [n for _, n in ticks]
    count = {n: sum(abs(m - n) <= 3 for m in lens) for n in lens}
    minor = max(lens, key=lambda n: (count[n], -n))  # the commonest length: minor ticks
    longer = [n for n in lens if n > 1.3 * minor and count[n] >= 2]
    if not longer:  # no minor ticks on this axis: the commonest length is the major one
        L = minor
    else:
        L = max(longer, key=lambda n: (count[n], n))
    return [p for p, n in ticks if abs(n - L) <= 3]


def _merge(ticks):
    """Ticks found on both sides of an axis at the same place are one tick."""
    out = []
    for p, n in sorted(ticks):
        if out and abs(out[-1][0] - p) < 6:
            out[-1] = ((out[-1][0] + p) / 2, max(out[-1][1], n))
        else:
            out.append((p, n))
    return out


# ---------------------------------------------------------------- curves

def curve_mask(img, colour, interior, extent=None, exclude=()):
    m = colour_mask(img, colour)
    c0, r0, c1, r1 = interior
    keep = np.zeros_like(m)
    keep[int(r0):int(r1), int(c0):int(c1)] = m[int(r0):int(r1), int(c0):int(c1)]
    for (a, b, c, d) in exclude:  # fractions of the crop: x0, y0, x1, y1
        H, W = keep.shape
        keep[int(b * H):int(d * H), int(a * W):int(c * W)] = False
    if extent is not None:
        lab, n = ndimage.label(keep, structure=np.ones((3, 3)))
        sl = ndimage.find_objects(lab)
        ok = np.zeros(n + 1, bool)
        for k, s in enumerate(sl, start=1):
            e = max(s[0].stop - s[0].start, s[1].stop - s[1].start)
            ok[k] = extent[0] <= e <= extent[1]
        keep = ok[lab]
    return keep


def _col_runs(m, c):
    if c < 0 or c >= m.shape[1]:
        return []
    return [(s, e) for s, e in _runs(m[:, c]) if e - s >= 2]


def read_curve(image, at, x_labels, y_labels, colour, extent=None, exclude=(), max_gap=200, pick="single",
               x_origin=None, y_origin=None, x_step=None, y_step=None):
    """At each x: the centre of the curve's pixels in that column (between the nearest columns that have
    them, where the column falls in a gap of a dashed or dotted line), with an interval of half the run, the
    line's half thickness, the calibration misfits and the change of the curve over the x misfit."""
    xa, ya, interior = calibrate(image, x_labels, y_labels, x_origin, y_origin, x_step, y_step)
    m = curve_mask(image, colour, interior, extent, exclude)
    out = []
    # the line's thickness: the commonest shortest run per column (flat stretches show it)
    shortest = [min(e - s for s, e in rr) for rr in (_col_runs(m, c) for c in range(m.shape[1])) if rr]
    thick = float(np.median(shortest)) if shortest else 2.0

    def centre_at(c):
        rr = _col_runs(m, c)
        # a run much thinner than the line is the rounded end of a dash, cut by the column: not used
        rr = [(s, e) for s, e in rr if e - s >= 0.6 * thick]
        if not rr:
            return None
        if len(rr) > 1 and pick == "top":
            rr = [min(rr)]
        elif len(rr) > 1 and pick == "bottom":
            rr = [max(rr)]
        s, e = rr[0][0], rr[-1][1]
        if len(rr) > 1 and (e - s) > 300:
            return ("multi", s, e)
        # several runs close together: the pieces of one steep dashed or dotted stretch; their span counts
        return ((s + e - 1) / 2.0, s, e)

    for x in at:
        c = int(round(xa.px(x)))
        got = centre_at(c)
        note = ""
        if got is not None and got[0] == "multi":
            out.append({"x": x, "y": None, "note": f"several separate runs of {colour} at column {c}: not read"})
            continue
        if got is None:
            left = next((k for k in range(1, max_gap) if centre_at(c - k) not in (None,) and centre_at(c - k)[0] != "multi"), None)
            right = next((k for k in range(1, max_gap) if centre_at(c + k) not in (None,) and centre_at(c + k)[0] != "multi"), None)
            if left is None or right is None:
                out.append({"x": x, "y": None, "note": f"no {colour} pixels near column {c}"})
                continue
            gl, gr = centre_at(c - left), centre_at(c + right)
            row = gl[0] + (gr[0] - gl[0]) * left / (left + right)
            half = max(gl[2] - gl[1], gr[2] - gr[1]) / 2.0 + abs(gr[0] - gl[0]) / 2.0
            note = f"in a gap of the line between columns {c - left} and {c + right}; interpolated"
        else:
            row = got[0]
            half = (got[2] - got[1]) / 2.0
            note = f"{colour} run rows {got[1]}-{got[2] - 1} at column {c}"
        # the curve's change over the x calibration misfit (plus 2 px)
        dc = int(np.ceil(xa.misfit_px + 2))
        shift = 0.0
        for cc in (c - dc, c + dc):
            g = centre_at(cc)
            if g is not None and g[0] != "multi":
                shift = max(shift, abs(g[0] - row))
        half = half + shift + ya.misfit_px + 2.0
        y = ya.value(row)
        lo, hi = ya.value(row + half), ya.value(row - half)
        out.append({"x": x, "y": y, "lo": min(lo, hi), "hi": max(lo, hi), "px": [float(c), float(row)],
                    "px_lo": row - half, "px_hi": row + half, "note": note})
    return out


# ---------------------------------------------------------------- markers

def read_markers(image, x_labels, y_labels, colour, open_radius, min_area, exclude=(), x_origin=None, y_origin=None, x_step=None,
                 y_step=None):
    """Filled markers: the colour mask opened with a disk wider than the lines (so lines drop out), each
    remaining blob read at its centroid. Error bars in this figure are hidden inside the markers (one end
    shows at the smallest speeds): each value's bar is reported as at most the marker's own extent.
    A blob much larger than the typical marker is two or more overlapping markers: read at its centroid,
    with an interval spanning the whole blob and a note."""
    xa, ya, interior = calibrate(image, x_labels, y_labels, x_origin, y_origin, x_step, y_step)
    m = colour_mask(image, colour)
    c0, r0, c1, r1 = interior
    H, W = m.shape
    keep = np.zeros_like(m)
    keep[int(r0):H, int(c0) - 40:int(c1)] = m[int(r0):H, int(c0) - 40:int(c1)]
    for (a, b, c, d) in exclude:
        keep[int(b * H):int(d * H), int(a * W):int(c * W)] = False
    yy, xx = np.mgrid[-open_radius:open_radius + 1, -open_radius:open_radius + 1]
    disk = (xx * xx + yy * yy) <= open_radius * open_radius
    opened = ndimage.binary_opening(keep, structure=disk)
    lab, n = ndimage.label(opened)
    blobs = []
    for k, s in enumerate(ndimage.find_objects(lab), start=1):
        area = int((lab[s] == k).sum())
        if area < min_area:
            continue
        rr, cc = np.nonzero(lab == k)
        blobs.append((float(cc.mean()), float(rr.mean()), int(rr.min()), int(rr.max()), int(cc.min()), int(cc.max()), area))
    if not blobs:
        return []
    typical = float(np.median([b[6] for b in blobs]))
    out = []
    for (cx, cy, rmin, rmax, cmin, cmax, area) in sorted(blobs):
        merged = area > 1.6 * typical
        rad = (rmax - rmin) / 2.0
        if merged:
            half = rad + ya.misfit_px + 2
            note = f"blob of {area} px against a typical marker of {typical:.0f} px: overlapping markers, read at the centroid with the blob's extent"
        elif area < 0.7 * typical:
            half = max(rad, 0.5 * np.sqrt(typical)) + ya.misfit_px + 2
            note = f"blob of {area} px against a typical marker of {typical:.0f} px: partly hidden marker, interval of a whole marker"
        else:
            half = 3.0 + ya.misfit_px
            note = f"marker centroid; area {area} px"
        y = ya.value(cy)
        x = xa.value(cx)
        top, bot = ya.value(rmin - 2), ya.value(rmax + 2)
        out.append({"x": x, "y": y, "lo": ya.value(cy + half), "hi": ya.value(cy - half), "px": [cx, cy],
                    "bar_lo": ya.value(rmax), "bar_hi": ya.value(rmin), "bar_lo_outer": bot, "bar_hi_outer": top,
                    "note": note + "; error bar hidden in the marker: reported as at most the marker"})
    return out

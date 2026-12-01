"""Shared reading code for the sabass2010 figures read at high resolution (800 dpi).

The figures are vector MATLAB plots. Everything is found in the rendered crop:
  frame:   the plot box, the outermost rows/columns whose longest near-black run is long;
  ticks:   MATLAB draws ticks inward on all four edges; a tick is a short near-black stroke
           leaving one edge into the box, and only strokes found at the same position on both
           opposite edges are kept (curves touching one edge are not ticks). Major ticks are the
           longest strokes; minor (log) ticks are shorter;
  curves:  pixels close to the curve's colour;
  markers: blobs that survive a morphological opening by a disk (lines thinner than the disk
           vanish), triangles and squares told from dots by the size of what survives a larger disk.
A reading file gives only the printed tick labels matched to the major ticks, and which curve.
"""
import math

import numpy as np
from scipy import ndimage


def rgb_dist(img, rgb):
    f = img.astype(float)
    return np.sqrt(((f - np.array(rgb, float)) ** 2).sum(axis=2))


def cmask(img, rgb, tol=60.0):
    return rgb_dist(img, rgb) < tol


def black(img, thr=90.0):
    f = img.astype(float)
    return (f.max(axis=2) < thr) & ((f.max(axis=2) - f.min(axis=2)) < 40)


def runs(v):
    out, start = [], None
    for i, b in enumerate(v):
        if b and start is None:
            start = i
        elif not b and start is not None:
            out.append((start, i - 1))
            start = None
    if start is not None:
        out.append((start, len(v) - 1))
    return out


def _groups(idx):
    gs = []
    for i in idx:
        if gs and i == gs[-1][-1] + 1:
            gs[-1].append(i)
        else:
            gs.append([i])
    return gs


def frame(img, frac=0.5):
    """The plot box: outermost groups of rows/columns whose longest near-black run is at least
    `frac` of the longest such run in the crop. Returns centres and inner edges."""
    d = black(img)
    rl = np.array([max((b - a + 1 for a, b in runs(d[r])), default=0) for r in range(d.shape[0])])
    cl = np.array([max((b - a + 1 for a, b in runs(d[:, c])), default=0) for c in range(d.shape[1])])
    rg = _groups([r for r in range(len(rl)) if rl[r] >= frac * rl.max()])
    cg = _groups([c for c in range(len(cl)) if cl[c] >= frac * cl.max()])
    cen = lambda g: (g[0] + g[-1]) / 2.0
    return dict(top=cen(rg[0]), bottom=cen(rg[-1]), left=cen(cg[0]), right=cen(cg[-1]),
                top_in=rg[0][-1] + 1, bottom_in=rg[-1][0] - 1, left_in=cg[0][-1] + 1, right_in=cg[-1][0] - 1,
                thick=float(len(rg[-1])))


def _strokes(d, fr, edge):
    """(centre, length, width) of near-black strokes leaving one inner frame edge."""
    if edge in ("bottom", "top"):
        lo, hi = fr["left_in"] + 3, fr["right_in"] - 3
        L = []
        for c in range(lo, hi):
            n = 0
            if edge == "bottom":
                r = fr["bottom_in"]
                while r > fr["top_in"] and d[r, c]:
                    n, r = n + 1, r - 1
            else:
                r = fr["top_in"]
                while r < fr["bottom_in"] and d[r, c]:
                    n, r = n + 1, r + 1
            L.append(n)
    else:
        lo, hi = fr["top_in"] + 3, fr["bottom_in"] - 3
        L = []
        for r in range(lo, hi):
            n = 0
            if edge == "left":
                c = fr["left_in"]
                while c < fr["right_in"] and d[r, c]:
                    n, c = n + 1, c + 1
            else:
                c = fr["right_in"]
                while c > fr["left_in"] and d[r, c]:
                    n, c = n + 1, c - 1
            L.append(n)
    L = np.array(L)
    out = []
    for a, b in runs(L >= 4):
        if b - a + 1 <= 12:
            w = L[a:b + 1].astype(float)
            out.append((lo + float((np.arange(a, b + 1) * w).sum() / w.sum()), float(L[a:b + 1].max()), b - a + 1))
    return out


def major_ticks(img, fr, axis, tol=3.0, only=None):
    """Major tick positions on an axis ('x' or 'y'): strokes found on both opposite edges at the
    same position, whose length on both is at least 80% of the longest such stroke."""
    d = black(img)
    e1, e2 = ("bottom", "top") if axis == "x" else ("left", "right")
    s1, s2 = _strokes(d, fr, e1), _strokes(d, fr, e2)

    def majors(s):
        if not s:
            return []
        # a curve running along an edge leaves a long 'stroke': ticks are short (under 50 px)
        s = [t for t in s if t[1] <= 50]
        if not s:
            return []
        Lref = max(l for _, l, _ in s)
        return [p for p, l, _ in s if l >= 0.8 * Lref]

    m1, m2 = majors(s1), majors(s2)
    if only == e1:
        return [(p, -1.0) for p in m1]
    if only == e2:
        return [(p, -1.0) for p in m2]
    out = []
    # a tick found on both edges at the same position, or on one edge only (on the other a
    # curve of another colour may cover it): both kept, the pair as its mean
    for p in m1:
        near = [q for q in m2 if abs(q - p) <= tol]
        if near:
            q = min(near, key=lambda t: abs(t - p))
            out.append(((p + q) / 2.0, abs(p - q)))
        else:
            out.append((p, -1.0))
    for q in m2:
        if all(abs(q - p) > tol for p in m1):
            out.append((q, -1.0))
    return out


class Axis:
    """u = a + b * pixel; u is the value, or log10 of it on a log axis."""

    def __init__(self, marks, scale="linear"):
        P = np.array([m[0] for m in marks], float)
        U = np.array([m[1] for m in marks], float)
        self.b, self.a = np.polyfit(P, U, 1)
        self.misfit = float(np.max(np.abs(P - (U - self.a) / self.b)))
        self.n = len(marks)
        self.scale = scale

    def u(self, p):
        return self.a + self.b * p

    def value(self, p):
        u = self.u(p)
        return 10.0 ** u if self.scale == "log10" else u

    def pixel(self, v):
        u = math.log10(v) if self.scale == "log10" else v
        return (u - self.a) / self.b


def calibrate(img, fr, axis, labels, edges=None, scale="linear", only=None):
    """An Axis from the major ticks matched in order to `labels` (the printed values of the
    interior major ticks), plus the frame edges if `edges` = (value at left/bottom, value at
    right/top) are labelled. Raises if the number of ticks found differs from the labels."""
    t = [p for p, _ in major_ticks(img, fr, axis, only=only)]
    if axis == "x":
        t = [p for p in t if fr["left_in"] + 6 < p < fr["right_in"] - 6]
        t.sort()
    else:
        t = [p for p in t if fr["top_in"] + 6 < p < fr["bottom_in"] - 6]
        t.sort(reverse=True)
    if len(t) != len(labels):
        raise ValueError(f"{axis}: found {len(t)} major ticks at {[round(p) for p in t]}, expected {len(labels)}")
    marks = list(zip(t, labels))
    if edges is not None:
        if axis == "x":
            marks += [(fr["left"], edges[0]), (fr["right"], edges[1])]
        else:
            marks += [(fr["bottom"], edges[0]), (fr["top"], edges[1])]
    return Axis(marks, scale)


def disk(r):
    y, x = np.mgrid[-r:r + 1, -r:r + 1]
    return x * x + y * y <= r * r


def blobs(mask, r, min_area=1):
    """Components of the opening of `mask` by a disk of radius r: (row_c, col_c, row0, row1,
    col0, col1, area) with the centroid and bounding box of each opened component."""
    op = ndimage.binary_opening(mask, structure=disk(r))
    lab, n = ndimage.label(op)
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        if sl is None:
            continue
        m = lab[sl] == i
        area = int(m.sum())
        if area < min_area:
            continue
        rr, cc = np.nonzero(m)
        ev = np.linalg.eigvalsh(np.cov(np.vstack([rr, cc]))) if area > 2 else np.array([1.0, 1.0])
        elong = float(math.sqrt(max(ev[1], 1e-9) / max(ev[0], 1e-9)))
        out.append(dict(row=float(sl[0].start + rr.mean()), col=float(sl[1].start + cc.mean()),
                        r0=sl[0].start, r1=sl[0].stop - 1, c0=sl[1].start, c1=sl[1].stop - 1, area=area,
                        elong=elong))
    return out


def marker_list(mask, big_r, small_r, kind, inside, shape="square", near_big=14, max_elong=1.5):
    """Markers of one colour. kind 'big' (triangles, squares): components surviving an opening
    by a disk of radius big_r; their position is the centre of the bounding box of the opened
    shape. For a triangle what survives is about its inscribed circle, centred on the
    triangle's centroid, a sixth of its height (a quarter of the circle's diameter) from the
    centre of its bounding box; which of the two is the data point is not known, so that
    distance is added to the interval. kind 'small' (dots): components surviving radius
    small_r farther than `near_big` px from the edge of a big marker; position = centroid.
    `inside` = (c0, r0, c1, r1) limits the search."""
    c0, r0, c1, r1 = inside
    sub = np.zeros_like(mask)
    sub[r0:r1, c0:c1] = mask[r0:r1, c0:c1]
    big = blobs(sub, big_r, min_area=10)
    if big:
        # several markers merged into one blob (much larger than the typical marker) cannot be
        # told apart: left out
        typ = float(np.median([max(b["r1"] - b["r0"], b["c1"] - b["c0"]) for b in big]))
        big = [b for b in big if max(b["r1"] - b["r0"], b["c1"] - b["c0"]) <= 1.4 * typ]
    for b in big:
        b["y"] = (b["r0"] + b["r1"]) / 2.0
        b["x"] = (b["c0"] + b["c1"]) / 2.0
        b["half"] = (b["r1"] - b["r0"]) / 2.0
        b["shape_err"] = abs(b["y"] - b["row"]) + ((b["r1"] - b["r0"] + 1) / 4.0 if shape == "triangle" else 0.0)
    if kind == "big":
        return big
    small = blobs(sub, small_r, min_area=10)
    out = []
    for s in small:
        # a marker is round: what survives of a dash or of two lines of one colour running
        # close together is elongated (ratio of its principal axes)
        if s["elong"] > max_elong:
            continue
        if any(math.hypot(s["col"] - b["x"], s["row"] - b["y"]) <= b["half"] + near_big for b in big):
            continue
        s["y"], s["x"] = s["row"], s["col"]
        s["half"] = (s["r1"] - s["r0"]) / 2.0
        s["shape_err"] = 0.0
        out.append(s)
    return out, big


def star_list(mask, inside, r=8, need=7, big=()):
    """Asterisk markers ('*', a plus and a cross): pixels of the mask from which the mask
    continues at distance r in at least `need` of the 8 compass directions. Along a line, even a
    thick dashed one, only the 2 directions along it (and at a crossing of two lines 4) do; at an
    asterisk's centre all 8 do. Pixels within a big marker (`big`, from marker_list) are left
    out. Clusters of such pixels give the centres."""
    c0, r0, c1, r1 = inside
    m = mask
    H, W = m.shape
    cnt = np.zeros(m.shape, int)
    d = int(round(r / math.sqrt(2)))
    for dr, dc in ((r, 0), (-r, 0), (0, r), (0, -r), (d, d), (d, -d), (-d, d), (-d, -d)):
        sh = np.zeros_like(m)
        rs0, rs1 = max(0, -dr), min(H, H - dr)
        cs0, cs1 = max(0, -dc), min(W, W - dc)
        sh[rs0:rs1, cs0:cs1] = m[rs0 + dr:rs1 + dr, cs0 + dc:cs1 + dc]
        cnt += sh
    cand = m & (cnt >= need)
    lim = np.zeros_like(cand)
    lim[r0:r1, c0:c1] = True
    cand &= lim
    for b in big:
        cand[max(0, b["r0"] - 6):b["r1"] + 7, max(0, b["c0"] - 6):b["c1"] + 7] = False
    lab, n = ndimage.label(ndimage.binary_dilation(cand, structure=disk(3)))
    out = []
    for i in range(1, n + 1):
        rr, cc = np.nonzero((lab == i) & cand)
        if len(rr) == 0:
            continue
        out.append(dict(x=float(cc.mean()), y=float(rr.mean()), r0=int(rr.min()), r1=int(rr.max()),
                        c0=int(cc.min()), c1=int(cc.max()), half=float(max(rr.max() - rr.min(), 1)) / 2.0,
                        shape_err=float(max(rr.max() - rr.min(), cc.max() - cc.min())) / 2.0, area=len(rr)))
    return out


def read_stars(image, xax, yax, inside, rgb, tol=60.0, r=8, need=7, big_r=8):
    """Every asterisk of colour `rgb`, left to right; the interval covers the spread of the
    centre pixels found."""
    mask = cmask(image, rgb, tol)
    big = blobs(mask, big_r, min_area=10)  # squares, single or merged: not asterisks
    out = []
    for s in sorted(star_list(mask, inside, r, need, big), key=lambda q: q["x"]):
        out.append(point_result(xax, yax, s["x"], s["y"], 1.5 + s["shape_err"],
                                f"asterisk centre: {s['area']} px reach the colour in >= {need} of 8 directions at {r} px"))
    return out


def note_axes(xax, yax):
    return f"x {xax.n} marks misfit {xax.misfit:.2f} px; y {yax.n} marks misfit {yax.misfit:.2f} px"


def yval(yax, row):
    return yax.value(row)


def point_result(xax, yax, col, row, err_px, note, x_out=None):
    """A reading at pixel (col, row) with a symmetric 95% interval of err_px rows (calibration
    misfit added here)."""
    err = err_px + max(yax.misfit, 0.5)
    a, b = yax.value(row - err), yax.value(row + err)
    x = xax.value(col) if x_out is None else x_out
    return {"x": float(x), "y": float(yax.value(row)), "lo": float(min(a, b)), "hi": float(max(a, b)),
            "px": [float(col), float(row)], "px_lo": float(row - err), "px_hi": float(row + err),
            "note": f"{note_axes(xax, yax)}; {note}"}


def read_markers(image, at, xax, yax, inside, rgb, kind, tol=60.0, big_r=8, small_r=4, xtol_px=10,
                 hidden_ok=True, shape="square", max_elong=1.5):
    """One series of markers of colour `rgb` and kind 'big' or 'small', read at the marker
    nearest each x in `at` (within xtol_px columns). Returns the marker's measured x. A dot that
    is not found but lies at or next to a big marker of the same colour at that x is reported as
    hidden, at most the big marker."""
    mask = cmask(image, rgb, tol)
    if kind == "big":
        ms = marker_list(mask, big_r, small_r, "big", inside, shape, max_elong=max_elong)
        bigs = ms
    else:
        ms, bigs = marker_list(mask, big_r, small_r, "small", inside, shape, max_elong=max_elong)
    out = []
    if not at:  # every marker of this kind and colour, left to right
        for m in sorted(ms, key=lambda q: q["x"]):
            out.append(point_result(xax, yax, m["x"], m["y"], 1.5 + m["shape_err"],
                                    f"{kind} marker, opened size {m['r1'] - m['r0'] + 1}x{m['c1'] - m['c0'] + 1} px, "
                                    f"centre-vs-centroid {m['shape_err']:.1f} px"))
        return out
    for x in at:
        c = xax.pixel(x)
        near = [m for m in ms if abs(m["x"] - c) <= xtol_px]
        if near:
            m = min(near, key=lambda q: abs(q["x"] - c))
            err = 1.5 + m["shape_err"]  # the x is the marker's own, measured
            out.append(point_result(xax, yax, m["x"], m["y"], err,
                                    f"{kind} marker, opened size {m['r1'] - m['r0'] + 1}x{m['c1'] - m['c0'] + 1} px, "
                                    f"centre-vs-centroid {m['shape_err']:.1f} px"))
            continue
        hid = [b for b in bigs if abs(b["x"] - c) <= xtol_px]
        if kind == "small" and hidden_ok and hid:
            b = min(hid, key=lambda q: abs(q["x"] - c))
            out.append(point_result(xax, yax, b["x"], b["y"], 2.2 * b["half"] + 1.0,
                                    "dot hidden under or merged with the large marker of the same colour: reported "
                                    "as within that marker (interval its full extent plus the dot's radius)"))
            continue
        # no marker of this kind and colour near this x: hidden under a marker of another
        # colour (drawn later); left out rather than guessed
    return out


def legend_box(img, fr):
    """(c0, r0, c1, r1) of the legend: thin (at most 6 px, like the frame) near-black
    horizontal lines inside the frame at least 15% of its width long; thick curves are not
    legend lines. A legend whose top is the frame's top edge reaches up to the frame."""
    d = black(img)
    W = fr["right_in"] - fr["left_in"]
    rows = []
    for r in range(fr["top_in"] + 8, fr["bottom_in"] - 8):
        for a, b in runs(d[r, fr["left_in"] + 8:fr["right_in"] - 8]):
            if b - a + 1 >= 0.15 * W:
                a0, b0 = fr["left_in"] + 8 + a, fr["left_in"] + 8 + b
                thick = [int(d[max(0, r - 10):r + 11, cc].sum()) for cc in range(a0, b0 + 1, max(1, (b0 - a0) // 20))]
                if np.median(thick) <= 6:
                    rows.append((r, a0, b0))
    if not rows:
        return None
    r0 = min(q[0] for q in rows)
    if len({q[0] // 10 for q in rows}) == 1:  # one line only: the bottom of a legend hung from the top frame
        r0 = fr["top_in"]
    return (min(q[1] for q in rows), r0, max(q[2] for q in rows), max(q[0] for q in rows))


def dots_only(mask, solid_r=3, grow=3):
    """The thin strokes of a dotted line: the mask without what survives an opening by a disk
    of radius solid_r (a solid line of the same colour), grown by `grow` px to drop its fringe."""
    solid = ndimage.binary_opening(mask, structure=disk(solid_r))
    solid = ndimage.binary_dilation(solid, structure=disk(grow))
    return mask & ~solid


def read_line(image, at, xax, yax, inside, mask, pick, half=20, min_px=8, note="", extra=0.0, gap=6):
    """A line of the given mask read at each x in `at`: mask pixels in columns c-half..c+half
    inside the box are grouped into runs separated by 6+ empty rows; `pick(groups, c)` chooses
    one group (a list of (col,row)); a straight-line fit of row on column gives the centre at c.
    The 95% interval covers the line's half-thickness, the fit scatter and the calibration."""
    c0, r0, c1, r1 = inside
    out = []
    for x in at:
        c = xax.pixel(x)
        ci = int(round(c))
        pts = [(cc, r) for cc in range(max(c0, ci - half), min(c1, ci + half + 1))
               for r in np.nonzero(mask[r0:r1, cc])[0] + r0]
        pts.sort(key=lambda q: q[1])
        groups = []
        for q in pts:
            if groups and q[1] - groups[-1][-1][1] < gap:
                groups[-1].append(q)
            else:
                groups.append([q])
        groups = [g for g in groups if len(g) >= min_px]
        g = pick(groups, c) if groups else None
        if not g:
            out.append({"x": float(x), "y": None, "note": f"no line pixels of this curve near this x; {note}"})
            continue
        cs = np.array([q[0] for q in g], float)
        rs = np.array([q[1] for q in g], float)
        if len(set(cs)) >= 4:
            slope, icpt = np.polyfit(cs, rs, 1)
        else:
            slope, icpt = 0.0, rs.mean()
        cen = float(icpt + slope * c)
        resid = rs - (icpt + slope * cs)
        halfw = float(np.percentile(np.abs(resid), 98))
        err = max(halfw, 1.0) + abs(slope) * max(xax.misfit, 0.5) + extra
        out.append(point_result(xax, yax, c, cen, err,
                                f"{len(g)} px in +-{half} columns of {len(groups)} groups, slope {slope:.2f}; {note}",
                                x_out=x))
    return out

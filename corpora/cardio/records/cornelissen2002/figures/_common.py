"""Shared reading code for the figures of Cornelissen et al. 2002 (all raster line art in black ink,
rendered from the PDF at 1200 dpi; the embedded images are about 300 dpi, so the ink comes in blocks of
about 4 px).

Calibration (every panel): the axis lines are the longest dark rows and columns of the crop. Tick marks
are the short dark runs standing out from an axis line (outward or inward, as the panel draws them); the
long (major) ticks are matched in order to the printed tick labels the reading code passes, and a straight
line (or a straight line in log10 for a log axis) is fitted through them. The largest tick misfit, never
less than half a pixel, is carried into every interval.

Curves: followed from a seed point (the panel's reading code names it in data units, read off the
rendered crop) with boxgraph.digitize.trace, column by column, taking the run nearest the curve's own
recent slope; where two curves merge the interval spans the merged run. Interval (95%): the run's
half-height plus half a pixel, the slope times the x misfit, plus the y misfit.

Markers: connected components of the ink after the thin lines are opened away; each is classified by its
shape after filling holes (open vs filled from the hole area), see `markers`.
"""
import math

import numpy as np
from scipy import ndimage

from boxgraph import digitize as dg


def dark(image, thr=128.0):
    return np.asarray(image, float)[..., :3].mean(axis=2) < thr


def _runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def axes_lines(d, frac=0.5):
    """(x axis rows [top, bottom], y axis cols [left, right]) from the longest dark runs."""
    # ink count per row and column (an axis line may be broken where open markers, filled white,
    # sit on it, so the count of ink is used rather than the longest run)
    rl = d.sum(axis=1)
    cl = d.sum(axis=0)
    rows = np.flatnonzero(rl >= frac * rl.max())
    cols = np.flatnonzero(cl >= frac * cl.max())
    xr = rows.max()
    xrows = [r for r in rows if xr - r <= 12]
    yc = cols.min()
    ycols = [c for c in cols if c - yc <= 12]
    return (min(xrows), max(xrows)), (min(ycols), max(ycols))


def _group(lengths, lo, hi, off):
    out, cur = [], []
    idx = [i for i, n in enumerate(lengths) if lo <= n <= hi]
    for p in idx + [None]:
        if cur and (p is None or p != cur[-1] + 1):
            if len(cur) <= 14:
                out.append((off + (cur[0] + cur[-1]) / 2.0 + 0.5, max(lengths[q] for q in cur)))
            cur = []
        if p is not None:
            cur.append(p)
    return out


def _len_from(line):
    k = 0
    while k < 3 and k < len(line) and not line[k]:
        k += 1
    n = 0
    while k + n < len(line) and line[k + n]:
        n += 1
    return n


def _band_groups(frac, off, need=0.7, maxw=24):
    out, cur = [], []
    idx = [i for i, f in enumerate(frac) if f >= need]
    for p in idx + [None]:
        if cur and (p is None or p != cur[-1] + 1):
            if len(cur) <= maxw:
                out.append((off + (cur[0] + cur[-1]) / 2.0 + 0.5, len(cur)))
            cur = []
        if p is not None:
            cur.append(p)
    return out


def ticks_x(d, xrows, c0, c1, side="out", near=6, far=26, need=0.7):
    """Tick marks on the x axis between columns c0, c1: (column, width) pairs. A tick is a group of
    columns that are ink over at least `need` of the band from `near` to `far` px off the axis line."""
    top, bot = xrows
    if side == "out":
        band = d[bot + near:bot + far, c0:c1]
    else:
        band = d[max(top - far, 0):top - near, c0:c1]
    return _band_groups(band.mean(axis=0), c0, need)


def ticks_y(d, ycols, r0, r1, side="out", near=6, far=26, need=0.7):
    """Tick marks on the y axis between rows r0, r1: (row, width) pairs."""
    left, right = ycols
    if side == "out":
        band = d[r0:r1, max(left - far, 0):left - near]
    else:
        band = d[r0:r1, right + near:right + far]
    return _band_groups(band.mean(axis=1), r0, need)


def major(ticks):
    """Positions of the ticks found in the band (short minor ticks do not reach across it)."""
    return [p for p, _ in ticks]


def axis(pix, labels, scale="linear", what="axis"):
    if len(pix) != len(labels):
        raise ValueError(f"{what}: {len(pix)} ticks found at {[round(p, 1) for p in pix]}, {len(labels)} labels {labels}")
    return dg.Axis(scale, list(zip(pix, labels)))


def axis_seq(pix, labels, scale="linear", what="axis"):
    """Ticks `pix` given in the order of `labels` (first tick = first label). When fewer ticks than
    labels are found (a tick hidden in the frame corner), they are matched to the first labels, but
    only if they are evenly spaced (within 3% of the spacing), so no label is skipped."""
    if len(pix) > len(labels):
        # markers sitting on the axis add tick-like runs: keep the largest evenly spaced subset
        reg = dg.regular_ticks(sorted(pix))
        pix = sorted(reg, reverse=pix[0] > pix[-1])
    if len(pix) < 3:
        return axis(pix, labels, scale, what)
    if len(pix) < len(labels):
        gaps = np.diff(np.asarray(pix, float))
        if np.max(np.abs(gaps - gaps.mean())) > 0.03 * abs(gaps.mean()):
            raise ValueError(f"{what}: ticks {pix} not evenly spaced; cannot match them to {labels}")
        labels = labels[:len(pix)]
    return axis(pix, labels, scale, what)


def mis(ax):
    return max(ax.residual_px, 0.5)


def trace_read(mask, xa, ya, at, seed, note_ok=""):
    """Follow the curve through `seed` (data units) and read it at the x values `at`."""
    seeds = seed if isinstance(seed, list) else [seed]
    path = {}
    for s in seeds:  # several seeds: the curve is broken by markers; each piece is followed
        part = dg.trace(mask, (xa.to_pixel(s[0]), ya.to_pixel(s[1])), max_gap=10)
        for k, v in part.items():
            path.setdefault(k, v)
    out = []
    for xv in at:
        pc = xa.to_pixel(xv)
        col = int(math.floor(pc))
        if col not in path:
            out.append({"x": xv, "y": None, "note": "the curve followed from its seed does not reach here"})
            continue
        centre, half, amb = path[col]
        nb = [path[k][0] for k in (col - 2, col + 2) if k in path]
        slope = (nb[-1] - nb[0]) / 4.0 if len(nb) == 2 else 0.0
        h = half + 0.5 + abs(slope) * (abs(pc - (col + 0.5)) + mis(xa)) + mis(ya)
        a, b = ya.to_value(centre - h), ya.to_value(centre + h)
        y = ya.to_value(centre)
        r = {"x": xv, "y": y, "lo": min(a, b), "hi": max(a, b), "px": [pc, centre],
             "px_lo": centre - h, "px_hi": centre + h}
        notes = []
        if amb:
            notes.append("another line merges here; the interval spans the merged run")
        if note_ok:
            notes.append(note_ok)
        if notes:
            r["note"] = "; ".join(notes)
        out.append(r)
    return out


def strip_lines(d, size=9):
    """Ink that survives an opening with a square of `size` px: markers and thick blobs, not thin lines."""
    u = d.astype(np.uint8)
    return ndimage.maximum_filter(ndimage.minimum_filter(u, size=size), size=size) > 0


def blobs(d, box, open_size=9, min_area=200, max_area=40000):
    """Marker candidates inside box (c0, r0, c1, r1): filled shape after hole filling, with
    centre, size, fill fraction, hole fraction and the vertical position of the centroid."""
    c0, r0, c1, r1 = [int(v) for v in box]
    sub = d[r0:r1, c0:c1]
    # holes are filled only inside small components (a plot frame is a closed outline too)
    lab0, _ = ndimage.label(sub)
    filled = sub.copy()
    for k, sl in enumerate(ndimage.find_objects(lab0), start=1):
        if (sl[0].stop - sl[0].start) * (sl[1].stop - sl[1].start) <= 4 * max_area:
            filled[sl] |= ndimage.binary_fill_holes(lab0[sl] == k)
    solid = strip_lines(filled, open_size)
    lab, n = ndimage.label(solid)
    out = []
    for k, sl in enumerate(ndimage.find_objects(lab), start=1):
        m = lab[sl] == k
        area = int(m.sum())
        if area < min_area or area > max_area:
            continue
        ink = sub[sl] & m
        rows, cols = np.nonzero(m)
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        cy = rows.mean() / max(h - 1, 1)
        out.append({"col": c0 + sl[1].start + cols.mean() + 0.5, "row": r0 + sl[0].start + rows.mean() + 0.5,
                    "w": w, "h": h, "area": area, "fill": area / float(w * h),
                    "hole": 1.0 - ink.sum() / float(area), "cy": cy,
                    "top": r0 + sl[0].start, "bottom": r0 + sl[0].stop, "left": c0 + sl[1].start,
                    "right": c0 + sl[1].stop})
    return out


def shape(b):
    """circle | square | up (triangle) | down (inverted triangle) | diamond, and open | filled."""
    f, cy = b["fill"], b["cy"]
    if f > 0.9:
        s = "square"
    elif f > 0.68:
        s = "circle"
    elif cy > 0.56:
        s = "up"
    elif cy < 0.44:
        s = "down"
    else:
        s = "diamond"
    return s, ("open" if b["hole"] > 0.25 else "filled")


def marker_value(b, xa, ya, note=""):
    """A marker read at its centroid; the interval is a quarter of the marker size plus the misfit."""
    hy = 0.25 * b["h"] + mis(ya) + 0.5
    hx = 0.25 * b["w"] + mis(xa) + 0.5
    x = xa.to_value(b["col"])
    y = ya.to_value(b["row"])
    a, c = ya.to_value(b["row"] - hy), ya.to_value(b["row"] + hy)
    r = {"x": x, "y": y, "lo": min(a, c), "hi": max(a, c), "px": [b["col"], b["row"]],
         "px_lo": b["row"] - hy, "px_hi": b["row"] + hy,
         "note": (note + "; " if note else "") + f"x read at the marker centre, +- {abs(xa.to_value(b['col'] + hx) - x):.3g}"}
    return r


# --------------------------------------------------------------------------
# Markers by template matching
# --------------------------------------------------------------------------
# A template is a boolean mask of one marker (cut from the panel's own legend, or drawn as a
# regular shape at the size measured from the panel). At every position the score is
#   coverage = share of the template's pixels that are ink,
#   ring     = share of a 6-px ring just outside the template that is ink,
# A marker is a local maximum of coverage - ring with coverage >= 0.95. Its interval in y spans every
# row (in the marker's column) where the template still lies wholly in ink (coverage >= 0.95): for an
# isolated marker that is a few pixels, for markers merged with others it spans the merged ink.
# Open markers are matched on their outline: the template is the filled shape, and the ink inside
# is not required (coverage is counted on the outline band only), see `outline`.


def template_from(d, box):
    """The filled mask of the largest ink component inside box (c0, r0, c1, r1)."""
    c0, r0, c1, r1 = [int(v) for v in box]
    sub = ndimage.binary_fill_holes(d[r0:r1, c0:c1])
    sub = ndimage.binary_opening(sub, structure=np.ones((5, 5), bool))
    lab, n = ndimage.label(sub)
    sizes = ndimage.sum(sub, lab, range(1, n + 1))
    k = int(np.argmax(sizes)) + 1
    sl = ndimage.find_objects(lab)[k - 1]
    return lab[sl] == k


def synth(kind, w, h):
    yy, xx = np.mgrid[0:h, 0:w]
    u = (xx + 0.5) / w - 0.5
    v = (yy + 0.5) / h - 0.5
    if kind == "circle":
        return u * u + v * v <= 0.25
    if kind == "square":
        return np.ones((h, w), bool)
    if kind == "up":
        return np.abs(u) <= 0.5 * (v + 0.5)
    if kind == "down":
        return np.abs(u) <= 0.5 * (0.5 - v)
    if kind == "diamond":
        return np.abs(u) + np.abs(v) <= 0.5
    raise ValueError(kind)


def outline(t, width=8):
    """The outline band of a filled template (for open markers)."""
    return t & ~ndimage.binary_erosion(t, iterations=width)


def _ring(t, width=6):
    pad = np.pad(t, width)
    return ndimage.binary_dilation(pad, iterations=width) & ~pad


def score_maps(d, t, box, ring_w=6, inner=None):
    """coverage and ring maps for template t, indexed by the template's top-left (row, col) within box.
    inner: for an open marker, the template's interior, which must be paper (counted in the ring)."""
    from scipy.signal import fftconvolve
    c0, r0, c1, r1 = [int(v) for v in box]
    pad = ring_w
    sub = np.pad(d.astype(float), pad)[r0:r1 + 2 * pad, c0:c1 + 2 * pad]
    ring = _ring(t, ring_w)
    if inner is not None:
        ring = ring | np.pad(inner, ring_w)
    tt = np.pad(t, ring_w).astype(float)
    ring = ring.astype(float)
    cov = fftconvolve(sub, tt[::-1, ::-1], mode="valid") / t.sum()
    rin = fftconvolve(sub, ring[::-1, ::-1], mode="valid") / ring.sum()
    return np.clip(cov, 0, 1), np.clip(rin, 0, 1)


FULL_COV = 0.9


def _full_score(d, t, box, grow, shape):
    """coverage - ring of the symbol at full size (t grown by `grow` px), aligned with the maps of t."""
    full = ndimage.binary_dilation(np.pad(t, grow), iterations=grow)
    fc, fr = score_maps(d, full, box)
    out = np.full(shape, -1.0)
    # the full-size symbol must itself lie (almost) wholly in ink: a small circle inside a diamond
    # or a triangle inside a square fits only when shrunk
    a = np.where(fc >= FULL_COV, fc - fr, -1.0)
    out[grow:grow + a.shape[0], grow:grow + a.shape[1]] = a
    ring = np.ones(shape)
    ring[grow:grow + a.shape[0], grow:grow + a.shape[1]] = fr
    return out, ring


def find_markers(d, t, box, min_cov=0.95, min_score=0.45, sep=None, inner=None, span_cov=None, grow=0):
    """Markers of template t inside box: list of dicts with col, row (centre), the score and the
    rows (centre) where the template still fits wholly in ink. grow: t is the symbol shrunk by
    `grow` px; the score is taken at full size (see find_in_columns)."""
    c0, r0, c1, r1 = [int(v) for v in box]
    h, w = t.shape
    cov, rin = score_maps(d, t, box, inner=inner)
    if grow:
        fs, rin = _full_score(d, t, box, grow, cov.shape)
        sc = np.where(cov >= min_cov, fs, -1.0)
    else:
        sc = np.where(cov >= min_cov, cov - rin, -1.0)
    sep = sep or max(h, w) * 0.8
    mx = ndimage.maximum_filter(sc, size=int(sep))
    # one peak per plateau of equal maxima (the centre of each connected plateau)
    plat, npl = ndimage.label((sc == mx) & (sc >= min_score))
    peaks = [tuple(int(round(v)) for v in c) for c in ndimage.center_of_mass(plat > 0, plat, range(1, npl + 1))]
    span_cov = min_cov if span_cov is None else span_cov
    out = []
    for r, c in peaks:
        col = int(c)
        rows = cov[:, col] >= span_cov
        lo = hi = int(r)
        while lo - 1 >= 0 and rows[lo - 1] and r - lo < 2 * h:
            lo -= 1
        while hi + 1 < len(rows) and rows[hi + 1] and hi - r < 2 * h:
            hi += 1
        off_r, off_c = r0 + h / 2.0, c0 + w / 2.0
        out.append({"col": off_c + c, "row": off_r + r, "row_lo": off_r + lo, "row_hi": off_r + hi,
                    "score": float(sc[r, c]), "ring": float(rin[r, c]), "h": h, "w": w})
    out.sort(key=lambda m: -m["score"])
    kept = []
    for m in out:
        if all(abs(m["col"] - k["col"]) > sep / 2 or abs(m["row"] - k["row"]) > sep / 2 for k in kept):
            kept.append(m)
    return kept


def column_positions(found, frac=0.5):
    """Cluster the centre columns of every marker found (any template) into shared x positions."""
    cols = sorted((m["col"], m["w"]) for ms in found.values() for m in ms)
    groups = []
    for c, w in cols:
        if groups and c - groups[-1][-1] < frac * w:
            groups[-1].append(c)
        else:
            groups.append([c])
    return [float(np.median(g)) for g in groups]


def find_in_columns(d, t, box, cols, min_cov=0.95, inner=None, halfw=None, grow=0):
    """One marker of template t in each column position `cols` (centre columns in crop pixels):
    the best-scoring place whose template lies wholly in ink, and the span of rows (within
    columns +- halfw) where it does. None where the template fits nowhere in that column.
    grow: t is the symbol shrunk by `grow` px all round; the score (coverage - ring) is then taken
    with the symbol at full size, which tells a square from the circle it would fit inside."""
    c0, r0, c1, r1 = [int(v) for v in box]
    h, w = t.shape
    halfw = int(halfw if halfw is not None else max(3, w // 6))
    cov, rin = score_maps(d, t, box, inner=inner)
    ring_true = rin
    if grow:
        fsc, ring_true = _full_score(d, t, box, grow, cov.shape)
        rin = cov - fsc  # so that cov - rin below is the full-size score
    out = []
    for X in cols:
        cc = int(round(X - c0 - w / 2.0))
        a, b = max(cc - halfw, 0), min(cc + halfw + 1, cov.shape[1])
        if a >= b:
            out.append(None)
            continue
        cv, rv = cov[:, a:b], rin[:, a:b]
        ok = cv >= min_cov
        if not ok.any():
            out.append(None)
            continue
        sc = np.where(ok, cv - rv, -9.0)
        r, c = np.unravel_index(int(np.argmax(sc)), sc.shape)
        # every row of this column where the symbol fits wholly in ink is a place it may be: the
        # interval spans all of them (another group's marker of a similar shape included)
        rows = np.flatnonzero(ok.any(axis=1))
        lo, hi = int(rows.min()), int(rows.max())
        off_r, off_c = r0 + h / 2.0, c0 + w / 2.0
        out.append({"col": off_c + a + c, "row": off_r + r, "row_lo": off_r + lo, "row_hi": off_r + hi,
                    "score": float(sc[r, c]), "ring": float(ring_true[r, a + c]), "h": h, "w": w})
    return out


def _cov_at(d, t, col, row, slack=4):
    """Best share of template t lying in ink with its centre within +-slack px of (col, row)."""
    h, w = t.shape
    best = 0.0
    for dr in range(-slack, slack + 1, 2):
        for dc in range(-slack, slack + 1, 2):
            r0, c0 = int(round(row + dr - h / 2.0)), int(round(col + dc - w / 2.0))
            if r0 < 0 or c0 < 0 or r0 + h > d.shape[0] or c0 + w > d.shape[1]:
                continue
            best = max(best, float(d[r0:r0 + h, c0:c0 + w][t].mean()))
    return best


def _score_at(d, t, col, row, slack=6, ring_w=6):
    """(coverage, ring) of template t at the best place within +-slack px of (col, row)."""
    h, w = t.shape
    ring = _ring(t, ring_w)
    best = (0.0, 1.0)
    for dr in range(-slack, slack + 1, 2):
        for dc in range(-slack, slack + 1, 2):
            r0 = int(round(row + dr - h / 2.0)) - ring_w
            c0 = int(round(col + dc - w / 2.0)) - ring_w
            if r0 < 0 or c0 < 0 or r0 + h + 2 * ring_w > d.shape[0] or c0 + w + 2 * ring_w > d.shape[1]:
                continue
            win = d[r0:r0 + h + 2 * ring_w, c0:c0 + w + 2 * ring_w]
            cv = float(win[ring_w:ring_w + h, ring_w:ring_w + w][t].mean())
            rv = float(win[ring].mean())
            if cv >= FULL_COV and cv - rv > best[0] - best[1]:
                best = (cv, rv)
    return best


def prefer_larger(d, found, temps, grow=4, need=0.97):
    """A smaller symbol fits inside a larger one (a triangle inside a diamond or a square). At each
    marker's place, every symbol whose full-size shape lies wholly in ink (share >= need) is a
    candidate; the marker is given to the largest candidate (the smaller ones fit inside it)."""
    full = {n: ndimage.binary_dilation(np.pad(t, grow), iterations=grow) for n, t in temps.items()}
    area = {n: int(f.sum()) for n, f in full.items()}
    out = {n: [] for n in found}
    for n, ms in found.items():
        for m in ms:
            sc = {b: _score_at(d, full[b], m["col"], m["row"]) for b in full}
            cand = [b for b in full if sc[b][0] >= FULL_COV]
            b = max(cand, key=lambda k: (sc[k][0] - sc[k][1], area[k])) if cand else n
            if b != n:
                if all(abs(m["col"] - o["col"]) > 0.5 * m["w"] or abs(m["row"] - o["row"]) > 0.5 * m["h"] for o in found[b] + out[b]):
                    out[b].append(m)
                continue
            out[n].append(m)
    for n in out:
        out[n].sort(key=lambda m: m["col"])
    return out


def resolve(found, frac=0.5):
    """found: {name: [markers]}. Where markers of two templates sit at the same place (centres
    closer than `frac` of a marker), keep the better score."""
    allm = [(m["score"], name, i) for name, ms in found.items() for i, m in enumerate(ms)]
    allm.sort(key=lambda x: (-x[0], x[1], x[2]))
    keep = {name: [] for name in found}
    placed = []
    for s, name, i in allm:
        m = found[name][i]
        if any(abs(m["col"] - p["col"]) < frac * m["w"] and abs(m["row"] - p["row"]) < frac * m["h"] for p in placed):
            continue
        placed.append(m)
        keep[name].append(m)
    for name in keep:
        keep[name].sort(key=lambda m: m["col"])
    return keep


def marker_reading(m, xa, ya, note=""):
    lo_px = m["row_lo"] - mis(ya) - 1.0
    hi_px = m["row_hi"] + mis(ya) + 1.0
    a, b = ya.to_value(lo_px), ya.to_value(hi_px)
    notes = [note] if note else []
    if m["row_hi"] - m["row_lo"] > 0.3 * m["h"]:
        notes.append("merged with other ink: the interval spans every position where the marker fits")
    if m["ring"] > 0.3:
        notes.append(f"crowded: {m['ring']:.0%} of the ring around the marker is ink")
    r = {"x": xa.to_value(m["col"]), "y": ya.to_value(m["row"]), "lo": min(a, b), "hi": max(a, b),
         "px": [m["col"], m["row"]], "px_lo": lo_px, "px_hi": hi_px}
    if notes:
        r["note"] = "; ".join(notes)
    return r

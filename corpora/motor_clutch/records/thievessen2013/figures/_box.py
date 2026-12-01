"""Shared reading code for this record's box-and-whisker plots.

The panels are raster images embedded in the PDF (about 300 dpi in the original, so one
source pixel is about 5 px in a 1500-dpi rendering). Each panel has a y axis with outward
tick marks on its left, an x axis line at the bottom, and boxes drawn as a dark outline
(filled light or dark grey) with a dark median line across them; whiskers are vertical
lines from the box edges, some ending in a short cap. Outliers are small red crosses.

Everything is found in the rendered crop. A reading file supplies only the printed y tick
labels it matched (bottom to top), which statistic to report and which boxes (numbered
from 1 at the left, among all boxes in the panel).

- y axis: the longest dark vertical line in the left half; its ticks are the dark runs
  just left of it. The labels are matched to the ticks from the bottom; a straight line
  is fitted (or a line in log10 of the labels) and its worst residual is the misfit.
- boxes: horizontal dark runs at least `min_w` px long, grouped by their end columns;
  a group with a dark left side joining its highest and lowest band is a box. Its
  highest band is the upper quartile, its lowest the lower quartile, a band between them
  the median. If only two bands show, the median lies on one quartile edge: the thicker
  edge is taken as carrying it, and the reading says so.
- whiskers: from the box edge, the dark stem at the box's centre column is followed
  outwards (gaps up to `gap` px bridged) to its last dark row; if that end is wider than
  the stem (a cap), the cap's centre row is the end.

Each value is the centre of its line; its 95% interval is the line's half thickness plus
one source pixel plus the calibration misfit.
"""

import numpy as np

DARK = 95


def gray(img):
    return np.asarray(img, dtype=float)[..., :3].mean(axis=2)


def _runs(v):
    """(start, end exclusive) of True runs of a 1-D bool array."""
    v = np.asarray(v, dtype=bool)
    if not v.any():
        return []
    d = np.diff(np.concatenate([[0], v.astype(int), [0]]))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


def _bands(rows):
    """Group sorted row numbers into contiguous bands: (first, last)."""
    out = []
    for r in sorted(rows):
        if out and r - out[-1][1] <= 1:
            out[-1][1] = r
        else:
            out.append([r, r])
    return out


def axes(black):
    H, W = black.shape
    # y axis: column with the longest vertical dark run in the left half
    best = (0, 0, 0, 0)
    for c in range(W // 2):
        for s, e in _runs(black[:, c]):
            if e - s > best[0]:
                best = (e - s, c, s, e)
    _, yc, ys, ye = best
    cols = [c for c in range(max(0, yc - 12), min(W, yc + 13))
            if any(e - s > 0.9 * best[0] for s, e in _runs(black[ys:ye, c]))]
    y0, y1 = min(cols), max(cols)
    # x axis: row with the longest horizontal dark run starting near the y axis, below its middle
    xr, xl = None, 0
    for r in range((ys + ye) // 2, min(H, ye + 15)):
        for s, e in _runs(black[r, y0:]):
            if s < 20 and e - s > xl:
                xl, xr = e - s, r
    xrows = [r for r in range(xr - 12, xr + 13) if r < H and black[r, y0:y0 + int(0.8 * xl)].mean() > 0.9]
    return (y0, y1), (min(xrows), max(xrows)), (ys, ye)


def ticks(black, ycols, ylim):
    """Rows of the tick marks left of the y axis (centres), bottom to top."""
    y0, _ = ycols
    probe = black[:, max(0, y0 - 14):y0 - 4]
    rows = [r for r in range(ylim[0] - 8, min(black.shape[0], ylim[1] + 8)) if probe[r].mean() > 0.6]
    bands = _bands(rows)
    return sorted(((a + b) / 2 for a, b in bands), reverse=True), [b - a + 1 for a, b in bands]


def calibrate(black, ycols, ylim, labels, log=False):
    tr, _ = ticks(black, ycols, ylim)
    vals = np.array([float(v) for v in labels])
    if log:
        vals = np.log10(vals)
    # match ticks to labels by their spacing, so a tick too faint to be found leaves a gap
    # instead of shifting every label above it
    tr = np.array(tr)
    if len(tr) < 3:
        raise ValueError(f"found {len(tr)} ticks for {len(vals)} labels")
    d = float(np.median(np.abs(np.diff(tr))))
    k = np.round((tr[0] - tr) / d).astype(int)
    ok = (np.abs((tr[0] - tr) / d - k) < 0.25) & (k < len(vals))
    if ok.sum() < max(3, len(vals) - 2):
        raise ValueError(f"matched {int(ok.sum())} ticks to {len(vals)} labels")
    rows, vals = tr[ok], vals[k[ok]]
    a, b = np.polyfit(rows, vals, 1)
    misfit = float(np.max(np.abs(a * rows + b - vals)))
    return a, b, misfit, rows


def line_masks(g, d=8, contrast=25, ceiling=160):
    """Pixels of horizontal and vertical lines: darker than `ceiling` and by `contrast`
    than both pixels `d` px away across the line (JPEG noise makes some lines light)."""
    pad = np.pad(g, d + 2, mode="edge")
    H, W = g.shape
    o = d + 2
    up = np.max([pad[o - k:o - k + H, o:o + W] for k in range(3, d + 3)], axis=0)
    down = np.max([pad[o + k:o + k + H, o:o + W] for k in range(3, d + 3)], axis=0)
    left = np.max([pad[o:o + H, o - k:o - k + W] for k in range(3, d + 3)], axis=0)
    right = np.max([pad[o:o + H, o + k:o + k + W] for k in range(3, d + 3)], axis=0)
    dark = g < ceiling
    h = dark & (g < np.minimum(up, down) - contrast)
    v = dark & (g < np.minimum(left, right) - contrast)
    return h, v


def _bridged(v, gap):
    out = []
    for s, e in _runs(v):
        if out and s - out[-1][1] <= gap:
            out[-1][1] = e
        else:
            out.append([s, e])
    return out


def find_boxes(g, ycols, xrows, min_w=50, tol=8, contrast=25):
    hmask, vmask = line_masks(g, contrast=contrast)
    y1 = ycols[1]
    groups = []  # each: dict(s, e, rows)
    for r in range(0, xrows[0] - 2):
        for s, e in _bridged(hmask[r, y1 + 3:], 16):  # a whisker stem (about 10 px) crosses the edge
            s, e = s + y1 + 3, e + y1 + 3
            if e - s < min_w:
                continue
            for g in groups:
                if abs(g["s"] - s) <= tol and abs(g["e"] - e) <= tol:
                    g["rows"].append(r)
                    g["s"], g["e"] = min(g["s"], s), max(g["e"], e)  # the box's outer edges
                    break
            else:
                groups.append({"s": s, "e": e, "rows": [r]})
    boxes = []
    for g in groups:
        bands = _bands(g["rows"])
        # a box whose lower edge lies on the x axis: both sides run down to the axis, whose
        # line is then the box's lowest band
        low = bands[-1][1] + 1
        if xrows[0] - low > 8:
            l_side = vmask[low:xrows[0] - 2, g["s"] - 14:g["s"] + 6].any(axis=1).mean()
            r_side = vmask[low:xrows[0] - 2, g["e"] - 6:g["e"] + 14].any(axis=1).mean()
            on_axis = l_side > 0.9 and r_side > 0.9
        else:
            on_axis = False
        if on_axis:
            bands = bands + [[xrows[0], xrows[1]]]
        if len(bands) < 2:
            continue
        top, bot = bands[0], bands[-1]
        # the sides are searched a little outside the horizontal runs: a thick side is not a
        # horizontal line, so the runs may stop at its inner edge
        side = vmask[top[0]:bot[1] + 1, g["s"] - 14:g["s"] + 6].any(axis=1).mean()
        side2 = vmask[top[0]:bot[1] + 1, g["e"] - 6:g["e"] + 14].any(axis=1).mean()
        if side < 0.7 or side2 < 0.7 or bot[1] - top[0] < 8:
            continue
        boxes.append({"s": g["s"], "e": g["e"], "bands": bands, "on_axis": on_axis})
    return sorted(boxes, key=lambda b: b["s"])


def _whisker(black, c, start, step, gap, stem_w, H):
    cols = slice(int(c) - 4, int(c) + 5)
    r, last, miss = start, None, 0
    while 0 <= r < H:
        if black[r, cols].any():
            last, miss = r, 0
        else:
            miss += 1
            if miss > gap:
                break
        r += step
    if last is None:
        return None, None
    # a cap: rows near the end where the dark run through the stem is much wider than the stem
    capped = []
    for rr in range(last, last - step * 30, -step):
        if not (0 <= rr < H):
            break
        row = black[rr]
        w = 0
        for s, e in _runs(row[int(c) - 80:int(c) + 81]):
            if s <= 80 <= e:
                w = e - s
        if w > 2.5 * stem_w:
            capped.append(rr)
        elif capped:
            break
    if capped:
        return (min(capped) + max(capped)) / 2, (max(capped) - min(capped) + 1)
    return last - step * 0.5 + 0.5, stem_w


STATS = ("whisker_lo", "q1", "median", "q3", "whisker_hi")


def read_box(image, y_labels, box, at=None, **kw):
    """Every statistic of one box (numbered from 1 at the left): x 1 = lower whisker end,
    2 = lower quartile, 3 = median, 4 = upper quartile, 5 = upper whisker end; only those
    in `at` when it is given (a centre line that cannot be told from a box edge is left out)."""
    out = []
    for k, stat in enumerate(STATS, start=1):
        if at and not any(abs(float(a) - k) < 1e-9 for a in at):
            continue
        r = [t for t in read(image, stat, y_labels, keep=[box], **kw) if t["x"] == box]
        if not r:
            out.append({"x": k, "y": None, "note": f"box {box} not found"})
            continue
        r = dict(r[0])
        r["x"] = k
        r["note"] = f"{stat}; " + r["note"]
        out.append(r)
    return out


def read(image, stat, y_labels, keep=None, log=False, gap=6, min_w=50, exclude_right=None, contrast=25):
    g = gray(image)
    black = g < DARK
    if exclude_right is not None:  # a legend to the right: not part of the plot
        black[:, int(exclude_right * black.shape[1]):] = False
    ycols, xrows, ylim = axes(black)
    a, b, misfit, _ = calibrate(black, ycols, ylim, y_labels, log)
    unit_px = abs(a)
    src = 5.0  # one source pixel, in rendered px
    H = black.shape[0]

    def val(row):
        v = a * row + b
        return 10 ** v if log else v

    out = []
    boxes = find_boxes(g, ycols, xrows, min_w=min_w, contrast=contrast)
    a3 = np.asarray(image, dtype=float)[..., :3]
    stems = (g < 150) & (a3.max(axis=2) - a3.min(axis=2) < 50)  # not the red outlier crosses
    for i, bx in enumerate(boxes, start=1):
        if keep is not None and i not in keep:
            continue
        c = (bx["s"] + bx["e"]) / 2
        bands = bx["bands"]
        top, bot = bands[0], bands[-1]
        note = ""
        if stat == "q3":
            row, th = (top[0] + top[1]) / 2, top[1] - top[0] + 1
        elif stat == "q1":
            row, th = (bot[0] + bot[1]) / 2, bot[1] - bot[0] + 1
            if bx.get("on_axis"):
                note = "box lower edge on the x axis"
        elif stat == "median":
            mids = bands[1:-1]
            if mids:
                m = max(mids, key=lambda t: t[1] - t[0])
                row, th = (m[0] + m[1]) / 2, m[1] - m[0] + 1
            else:  # the median coincides with an edge, but which one cannot be told
                out.append({"x": i, "y": None, "note": f"box {i}: no median line separate from the box "
                                                       f"edges; it lies on one of them, not told which"})
                continue
        elif stat in ("whisker_hi", "whisker_lo"):
            stem_w = 9
            if stat == "whisker_lo" and bx.get("on_axis"):
                row, th = (bot[0] + bot[1]) / 2, bot[1] - bot[0] + 1
                note = "box lower edge on the x axis: the lower whisker end is the axis"
            elif stat == "whisker_hi":
                row, th = _whisker(stems, c, top[0] - 1, -1, gap, stem_w, H)
            else:
                row, th = _whisker(stems, c, bot[1] + 1, 1, gap, stem_w, H)
            if note:
                pass
            elif row is None:  # no stem beyond the box: the whisker end is the box edge
                edge = top if stat == "whisker_hi" else bot
                row, th = (edge[0] + edge[1]) / 2, edge[1] - edge[0] + 1
                note = "no whisker drawn: the end is taken at the box edge"
            if not note and (stat == "whisker_hi" and abs(row - top[0]) < 3
                             or stat == "whisker_lo" and abs(row - bot[1]) < 3):
                note = "no whisker beyond the box edge"
        else:
            raise ValueError(stat)
        half = th / 2 + src
        lo_row, hi_row = row + half + misfit / unit_px, row - half - misfit / unit_px
        y = val(row)
        lo, hi = sorted((val(lo_row), val(hi_row)))
        out.append({"x": i, "y": float(y), "lo": float(lo), "hi": float(hi), "px": [float(c), float(row)],
                    "px_lo": float(hi_row), "px_hi": float(lo_row),
                    "note": (f"box {i}; misfit {misfit:.3g}" + (f"; {note}" if note else ""))})
    return out

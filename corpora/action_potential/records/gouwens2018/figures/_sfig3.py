"""Supplementary Fig. 3 (page 23): horizontal box plots of twelve features by class, one panel each. In each
class the upper box is the experiment (grey fill), the lower one the model (red fill, not read here).
The figure is an embedded bitmap of about 220 dpi: one of its pixels is about 5.5 px of the 1200 dpi crop.

Layers, seen by enlarging the bitmap: box (fill and outline), then the translucent dots, then the median line
and the whiskers. So a dot can darken the fill and the box's sides but never the median line.

Calibration: the x axis line is the lowest long dark row run, the y axis line the darkest column run; the tick marks
are the dark runs just below the x axis line, placed at their darkness-weighted centres and matched to the
printed labels in order. Straight line through them; the largest misfit is added to every interval
(with only two marks, as in ten of the panels, there is none to measure).

Boxes: the y axis line spans four equal class slots (Pyr, Htr3a, Sst, Pvalb, top to bottom), so the top
outline of each experiment box lies about 0.4 slot above the slot's middle.
 - ends: the outer edges of the top outline (no dot or whisker reaches it), to a fraction of a pixel by how
   far the edge pixels are darkened, moved in by half the line width (LINE, one value for the figure);
 - median: the columns that are the line's grey in every row of the box between its outlines, leaving out the
   rows of the whiskers. A column of fill shows the fill, or black where dots cover it, in some row. The value is the
   weighted centre of that run. Where nothing separates the median from a side of the box, the interval
   covers every place the line can have.

Interval: 0.8 bitmap pixel either way (line and tick marks may each be rounded to a pixel) plus the misfit."""
import numpy as np

NATIVE = 1200 / 220.0  # px of the crop per pixel of the embedded bitmap, about
HALF = 0.8 * NATIVE
LINE = 23.7  # px: thickness of the box outlines, measured on the top outlines (the median over the panels; all are drawn alike)


def runs(mask, gap=1):
    idx = np.nonzero(mask)[0]
    if len(idx) == 0:
        return []
    return [(int(p[0]), int(p[-1])) for p in np.split(idx, np.nonzero(np.diff(idx) > gap)[0] + 1)]


def calibrate(g, labels):
    dark = g < 110
    rs = dark.sum(axis=1)
    ax = [r for r in runs(rs > 0.85 * rs.max()) if r[1] - r[0] >= 8][-1]
    cs = dark[: ax[0]].sum(axis=0)
    ycol = runs(cs > 0.9 * cs.max())[0]
    # the line's upper end: its outer edge to a fraction of a pixel, less the half line width it projects
    end = np.clip((255.0 - g[:40, (ycol[0] + ycol[1]) // 2]) / 225.0, 0, 1)
    top = 40 - end.sum() + (ycol[1] - ycol[0] + 1) / 2.0
    strip = 255.0 - g[ax[1] + 14: ax[1] + 28].mean(axis=0)  # the tick marks, below the axis line's own blur
    ticks = []
    for a, b in runs(strip > 60):
        s = slice(max(a - 7, 0), b + 8)
        w = np.clip(strip[s] - 8, 0, None)
        ticks.append(float((np.arange(s.start, s.start + len(w)) * w).sum() / w.sum()))
    vals = [float(v) for v in labels]
    if len(ticks) != len(vals):
        raise ValueError(f"found {len(ticks)} tick marks for {len(vals)} labels")
    fit = np.polyfit(ticks, vals, 1)
    mis = float(np.max(np.abs(np.polyval(fit, ticks) - vals))) if len(vals) > 2 else 0.0
    return fit, mis, ticks, top, (ax[0] + ax[1]) / 2.0


def boxes(image, labels):
    """Every experiment box: pixel positions of its median and ends, with what the line can cover."""
    g = image[..., :3].astype(float).mean(axis=2)
    fit, mis, ticks, top, axis = calibrate(g, labels)
    slot = (axis - top) / 4.0
    nominal = [top + (k + 0.5) * slot - 0.4 * slot for k in range(4)]
    found = []
    for k in range(4):
        edge = nominal[k]  # the middle of the top outline, about 16 full rows thick
        rows = g[round(edge) - 3: round(edge) + 4]
        prof = np.median(rows, axis=0)
        grey = [(a, b) for a, b in runs(np.abs(prof - 77) < 14) if b - a >= 15]
        if not grey:
            raise ValueError(f"class {k + 1}: top outline not found")
        a, b = max(grey, key=lambda r: r[1] - r[0])
        line = float(np.median(prof[a: b + 1]))
        cov = np.clip((255.0 - prof) / (255.0 - line), 0, 1)
        cov[cov < 0.06] = 0
        left = a - cov[a - 8: a].sum()  # outer edges, in pixel-edge coordinates
        right = b + 1 + cov[b + 1: b + 9].sum()
        found.append({"edge": edge, "a": a, "b": b, "left": left, "right": right, "line": line})
    lw = LINE
    for f in found:
        e, L = f["edge"], f["line"]
        f["lw"] = lw
        f["q1"], f["q3"] = f["left"] + lw / 2 - 0.5, f["right"] - lw / 2 - 0.5
        height = 0.4 * slot
        mid = e + height / 2
        r = np.arange(int(e + 0.5 * lw + 5), int(e + height - 0.5 * lw - 5))
        r = r[np.abs(r - mid) > 0.5 * lw + 6]  # not the whiskers' rows
        reg = g[r][:, f["a"]: f["b"] + 1]
        u = np.where(reg > L, (reg - L) / (128.0 - L), (L - reg) / L)
        u = np.clip(np.sort(u, axis=0)[-6:].mean(axis=0), 0, 1)  # one bitmap pixel of rows is enough to show fill
        u[u < 0.15] = 0
        # single black dots over the fill are near the line's grey: they matter only if no other row shows the fill
        cand = [(p, q) for p, q in runs(u < 0.5) if q - p + 1 >= 0.6 * lw]
        inner = [(p, q) for p, q in cand if q - p + 1 <= lw + 1.2 * NATIVE]
        f["cand"] = [(p + f["a"], q + f["a"]) for p, q in cand]
        n = len(u)
        # a run touching the box's edge is a side of the box, possibly with the median merged into it
        free = [(p, q) for p, q in inner if p > 2 and q < n - 3]
        if len(free) == 1:
            p, q = free[0]
            s = slice(max(p - 6, 0), min(q + 7, n))
            w = 1 - u[s]
            # stop at the first full gap on either side
            i0 = p - s.start
            while i0 > 0 and w[i0 - 1] > 0.02:
                i0 -= 1
            i1 = q - s.start
            while i1 < len(w) - 1 and w[i1 + 1] > 0.02:
                i1 += 1
            c = np.arange(i0, i1 + 1)
            f["med"] = float((c * w[c]).sum() / w[c].sum()) + s.start + f["a"]
            f["med_lo"], f["med_hi"] = f["med"] - HALF, f["med"] + HALF
            f["how"] = f"median line {q - p + 1} px wide, apart from both sides"
        else:
            f["how"] = f"median not apart from the sides ({len(free)} free runs)"
            f["med"] = (f["q1"] + f["q3"]) / 2
            f["med_lo"], f["med_hi"] = min(f["q1"], f["q3"]) - HALF, max(f["q1"], f["q3"]) + HALF
        f["mid"], f["height"] = mid, height
    return fit, mis, ticks, found


def read(image, at, labels):
    fit, mis, ticks, found = boxes(image, labels)
    v = lambda c: float(np.polyval(fit, c))  # noqa: E731
    fitted = f"3 ticks, misfit {mis:.2g}" if len(ticks) > 2 else "2 ticks, so no misfit can be measured"
    out = []
    for x in at:
        f = found[int(x) - 1]
        d = HALF * abs(fit[0]) + mis
        out.append({"x": float(x), "y": v(f["med"]), "lo": v(f["med_lo"]) - mis, "hi": v(f["med_hi"]) + mis,
                    "bar_lo": v(f["q1"]), "bar_hi": v(f["q3"]), "bar_lo_outer": v(f["q1"]) - d, "bar_hi_outer": v(f["q3"]) + d,
                    "px": [f["med"], f["mid"]], "px_lo": f["mid"] - f["height"] / 2, "px_hi": f["mid"] + f["height"] / 2,
                    "note": f"{f['how']}; outline {f['lw']:.1f} px; {fitted}"})
    return out

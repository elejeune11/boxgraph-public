"""Shared helpers for this record's figure-reading code (Figs. 3, 4 and 6).

Everything is found in the rendered crop itself: the plot frames, the tick marks (matched to the
printed tick labels by order), and the curves (by colour, or as black ink inside the frame).
"""
import numpy as np
from scipy import ndimage


# ---------------------------------------------------------------- ink masks
def dark_mask(img, level=110, max_sat=60):
    im = img.astype(int)
    return (im.max(-1) < level) & ((im.max(-1) - im.min(-1)) < max_sat)


def color_mask(img, rgb, tol=70.0):
    d = np.sqrt(((img.astype(float) - np.asarray(rgb, float)) ** 2).sum(-1))
    return d < tol


# ---------------------------------------------------------------- frames
def _groups(idx, gap=2):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= gap:
            out[-1].append(i)
        else:
            out.append([i])
    return [(g[0], g[-1]) for g in out]


def frames(img):
    """Panel frames as (left, top, right, bottom): the inner edges of the frame lines.
    Horizontal frame lines are rows that are dark over half the width; vertical ones are
    columns dark over 30% of the height. Panels are stacked top to bottom."""
    dk = dark_mask(img)
    rows = _groups(np.where(dk.mean(1) > 0.5)[0])
    cols = _groups(np.where(dk.mean(0) > 0.3)[0])
    left, right = cols[0][1] + 1, cols[-1][0] - 1
    panels = []
    for a, b in zip(rows[0::2], rows[1::2]):
        panels.append((left, a[1] + 1, right, b[0] - 1))
    return panels, rows, cols


def ticks(img, box, side, depth=70, min_len=8):
    """Tick marks drawn inward from one edge of a frame: list of (centre px, length px).
    side: 'bottom' (x ticks) or 'left' (y ticks)."""
    l, t, r, b = box
    dk = dark_mask(img)
    out = []
    if side == "bottom":
        strip = dk[b - depth:b + 1, l + 3:r - 2]
        # a tick is a column whose ink is connected to the frame line
        cnt = np.zeros(strip.shape[1], int)
        for j in range(strip.shape[1]):
            col = strip[::-1, j]
            k = 0
            while k < len(col) and col[k]:
                k += 1
            cnt[j] = k
        on = np.where(cnt >= min_len)[0]
        for a, c in _groups(on, gap=1):
            out.append(((a + c) / 2 + l + 3, int(cnt[a:c + 1].max())))
    else:
        strip = dk[t + 3:b - 2, l:l + depth + 1]
        cnt = np.zeros(strip.shape[0], int)
        for i in range(strip.shape[0]):
            row = strip[i]
            k = 0
            while k < len(row) and row[k]:
                k += 1
            cnt[i] = k
        on = np.where(cnt >= min_len)[0]
        for a, c in _groups(on, gap=1):
            out.append(((a + c) / 2 + t + 3, int(cnt[a:c + 1].max())))
    return out


class Axis:
    """A linear axis fitted to (pixel, value) marks; misfit = largest residual in px."""

    def __init__(self, marks):
        p = np.array([m[0] for m in marks], float)
        v = np.array([m[1] for m in marks], float)
        A = np.vstack([v, np.ones_like(v)]).T
        (self.a, self.b), *_ = np.linalg.lstsq(A, p, rcond=None)  # px = a v + b
        self.misfit = float(np.max(np.abs(A @ np.array([self.a, self.b]) - p))) if len(p) > 2 else 0.0
        self.marks = marks

    def px(self, v):
        return self.a * v + self.b

    def val(self, px):
        return (px - self.b) / self.a


def axis_from_ticks(tks, labels, long_min=None):
    """Match labelled ticks (by order) to printed labels. With long_min, only ticks at least that
    long are the labelled ones (the others are minor ticks)."""
    sel = [t for t in tks if long_min is None or t[1] >= long_min]
    if len(sel) != len(labels):
        raise ValueError(f"found {len(sel)} labelled ticks {[round(s[0]) for s in sel]}, expected {len(labels)}")
    return Axis([(s[0], v) for s, v in zip(sel, labels)])


# ---------------------------------------------------------------- curves
def column_runs(mask, col, half=2):
    """Runs (top, bottom) of the mask in a few columns around col."""
    c0, c1 = max(0, int(round(col)) - half), min(mask.shape[1], int(round(col)) + half + 1)
    rows = np.where(mask[:, c0:c1].any(1))[0]
    return _groups(rows, gap=2)


def read_column_curve(mask, xax, yax, at, max_gap=60, note_hidden="", line_half=None):
    """Read one curve drawn in its own colour at the x positions `at`.
    In each column the curve's ink (all runs together) gives the value at its centre, and its
    extent, widened by the calibration misfit, gives the interval. Where the ink is hidden
    (dash gaps, other curves drawn on top), the nearest ink on both sides within max_gap columns
    is interpolated and the interval covers both sides."""
    out = []
    mis = yax.misfit + 1.0
    for x in at:
        c = xax.px(x)
        runs = column_runs(mask, c)
        if runs:
            top, bot = runs[0][0], runs[-1][1]  # a steep or noisy stretch: the whole extent is the interval
            row = (top + bot) / 2
            lo_px, hi_px = bot + mis, top - mis
            note = f"{len(runs)} run(s) of ink"
        else:
            left = right = None
            for d in range(1, max_gap + 1):
                if left is None and column_runs(mask, c - d, half=0):
                    left = (c - d, column_runs(mask, c - d, half=0))
                if right is None and column_runs(mask, c + d, half=0):
                    right = (c + d, column_runs(mask, c + d, half=0))
                if left and right:
                    break
            if not (left and right):
                out.append({"x": x, "y": None, "note": f"no ink of this curve within {max_gap} px"
                            + (f"; {note_hidden}" if note_hidden else "")})
                continue
            lt, lb = left[1][0][0], left[1][-1][1]
            rt, rb = right[1][0][0], right[1][-1][1]
            w = (c - left[0]) / (right[0] - left[0])
            row = (1 - w) * (lt + lb) / 2 + w * (rt + rb) / 2
            top, bot = min(lt, rt), max(lb, rb)
            lo_px, hi_px = bot + mis, top - mis
            note = f"interpolated across a {right[0] - left[0]} px gap in the ink"
        y = yax.val(row)
        lo, hi = sorted((yax.val(lo_px), yax.val(hi_px)))
        out.append({"x": x, "y": float(y), "lo": float(min(lo, y)), "hi": float(max(hi, y)),
                    "px": [float(c), float(row)], "px_lo": float(hi_px), "px_hi": float(lo_px), "note": note})
    return out


def blank(mask, rects):
    m = mask.copy()
    for (x0, y0, x1, y1) in rects:
        m[y0:y1, x0:x1] = False
    return m


def inside(mask, box, inset=8):
    l, t, r, b = box
    m = np.zeros_like(mask)
    m[t + inset:b - inset, l + inset:r - inset] = mask[t + inset:b - inset, l + inset:r - inset]
    return m


def split_solid_dashed(mask, min_solid_width):
    """Black ink of a solid and a dashed curve: the solid curve is the widest connected piece of ink
    (wider than min_solid_width px); everything else is dashes."""
    lab, n = ndimage.label(mask, structure=np.ones((3, 3)))
    if n == 0:
        return np.zeros_like(mask), mask
    sl = ndimage.find_objects(lab)
    widths = [s[1].stop - s[1].start for s in sl]
    solid = np.zeros_like(mask)
    for i, w in enumerate(widths):
        if w >= min_solid_width:
            solid |= lab == i + 1
    return solid, mask & ~solid


def trace_solid(solid, xax, x_from, x_to, seed_row=None):
    """Follow the solid curve column by column; where its ink splits into several runs (a dash
    touching it), keep the run nearest the previous centre. Returns {column: (top, bottom)}."""
    c0, c1 = int(round(xax.px(x_from))), int(round(xax.px(x_to)))
    path, prev = {}, seed_row
    for c in range(c0, c1 + 1):
        runs = column_runs(solid, c, half=0)
        if not runs:
            continue
        if prev is None or len(runs) == 1:
            run = runs[0] if prev is None else min(runs, key=lambda r: abs((r[0] + r[1]) / 2 - prev))
        else:
            run = min(runs, key=lambda r: abs((r[0] + r[1]) / 2 - prev))
        path[c] = run
        prev = (run[0] + run[1]) / 2
    return path


def blank_ticks(mask, box, xt, yt, depth=45, halfw=8):
    """Remove tick-mark ink (on all four edges, the x ticks at their columns, the y ticks at their
    rows) so it is not taken for a curve."""
    l, t, r, b = box
    m = mask.copy()
    for c, _ in xt:
        c = int(round(c))
        m[b - depth:b + 1, c - halfw:c + halfw + 1] = False
        m[t:t + depth + 1, c - halfw:c + halfw + 1] = False
    for rr, _ in yt:
        rr = int(round(rr))
        m[rr - halfw:rr + halfw + 1, l:l + depth + 1] = False
        m[rr - halfw:rr + halfw + 1, r - depth:r + 1] = False
    return m


# ---------------------------------------------------------------- the figures of this paper
# Tick labels as printed, matched by order (left to right, top to bottom).
FIG3_X = [0, 0.5, 1, 1.5, 2, 2.5]
FIG3_Y = {0: [0.4, 0.3, 0.2, 0.1], 1: [1, 0.5, 0]}   # panel (a): the 0 tick is under the curves
FIG4_X = [0, 5, 10, 15, 20]
FIG4_Y = {0: [8, 6, 4, 2], 1: [3, 2, 1, 0]}           # panel (a): the 0 tick is under the curves

# Legends (pixel rectangles in the crops at 1000 dpi) are blanked so their sample lines and labels
# are not read as data.
FIG3_LEGEND = {0: [(1500, 100, 3010, 700)], 1: []}
FIG4_LEGEND = {0: [(1600, 930, 3070, 1530)], 1: [(380, 1620, 1850, 1940)]}

# Line colours of the seven extrusion speeds (jet colour map), the cluster centres of the
# saturated ink in the crops; each matches its legend sample.
SPEED_RGB = {90: (0, 20, 255), 135: (0, 155, 255), 180: (50, 255, 205), 225: (205, 255, 50),
             270: (255, 155, 0), 315: (255, 20, 0), 360: (130, 0, 0)}


def _axes(img, panel, xlabels, ylabels, long_min=None):
    panels, _, _ = frames(img)
    box = panels[panel]
    xt = ticks(img, box, "bottom")
    yt = ticks(img, box, "left")
    xax = axis_from_ticks(xt, xlabels, long_min)
    yax = axis_from_ticks(yt, ylabels)
    return box, xt, yt, xax, yax


def _restrict_x(readings, mask, xax):
    """Positions beyond the ends of the ink of this curve are not read."""
    cols = np.where(mask.any(0))[0]
    if len(cols) == 0:
        return readings
    c0, c1 = cols.min(), cols.max()
    out = []
    for r in readings:
        c = xax.px(r["x"])
        if c < c0 - 2 or c > c1 + 2:
            out.append({"x": r["x"], "y": None, "note": "beyond the end of this curve"})
        else:
            out.append(r)
    return out


def read_speed_curve(img, at, fig, panel, speed):
    if fig == 3:
        box, xt, yt, xax, yax = _axes(img, panel, FIG3_X, FIG3_Y[panel])
        legend = FIG3_LEGEND[panel]
    else:
        box, xt, yt, xax, yax = _axes(img, panel, FIG4_X, FIG4_Y[panel])
        legend = FIG4_LEGEND[panel]
    m = color_mask(img, SPEED_RGB[speed], tol=60.0)
    # where two other inks meet, their antialiased edge can take this colour (red on black looks
    # dark red): drop pixels within 3 px of any other ink (black or another speed's colour); the
    # lines themselves are about 15 px wide here, so a true line keeps its core
    other = dark_mask(img)
    for sp, rgb in SPEED_RGB.items():
        if sp != speed:
            other |= color_mask(img, rgb, tol=60.0)
    m &= ~ndimage.binary_dilation(other, structure=np.ones((3, 3), bool), iterations=3)
    m = inside(m, box, inset=4)
    m = blank(m, legend)
    rs = read_column_curve(m, xax, yax, [float(a) for a in at], max_gap=60,
                           note_hidden="hidden under other speeds' curves")
    note = f"x misfit {xax.misfit:.1f} px, y misfit {yax.misfit:.1f} px"
    for r in rs:
        r["note"] = (r.get("note", "") + "; " + note).strip("; ")
    return _restrict_x(rs, m, xax)


def read_fig4_model(img, at, panel, which):
    """The black model curves of Fig. 4: which = 'solid' (kappa0 = 0.001) or 'dashed' (kappa0 = 1)."""
    box, xt, yt, xax, yax = _axes(img, panel, FIG4_X, FIG4_Y[panel])
    m = inside(dark_mask(img), box, inset=8)
    m = blank_ticks(m, box, xt, yt)
    m = blank(m, FIG4_LEGEND[panel])
    solid, dashed = split_solid_dashed(m, min_solid_width=250)
    at = [float(a) for a in at]
    mis = yax.misfit + 1.0
    path = trace_solid(solid, xax, min(at) - 0.3, max(at) + 0.3)
    note = f"x misfit {xax.misfit:.1f} px, y misfit {yax.misfit:.1f} px"
    out = []
    for x in at:
        c = int(round(xax.px(x)))
        if which == "solid":
            near = [k for k in range(c - 40, c + 41) if k in path]
            if c in path:
                top, bot = path[c]
                row, nt = (top + bot) / 2, "solid ink"
            elif near and min(near) < c < max(near):
                k0 = max(k for k in near if k < c)
                k1 = min(k for k in near if k > c)
                w = (c - k0) / (k1 - k0)
                r0, r1 = sum(path[k0]) / 2, sum(path[k1]) / 2
                row = (1 - w) * r0 + w * r1
                top, bot = min(path[k0][0], path[k1][0]), max(path[k0][1], path[k1][1])
                nt = f"interpolated across a {k1 - k0} px gap (covered by data ink)"
            else:
                out.append({"x": x, "y": None, "note": "no solid ink here"})
                continue
        else:
            rs = read_column_curve(dashed, xax, yax, [x], max_gap=70)[0]
            if rs["y"] is not None:
                rs["note"] = "dashed ink; " + rs["note"] + "; " + note
                out.append(rs)
                continue
            if c in path and _dash_meets_solid(dashed, path, c):
                top, bot = path[c]
                row, nt = (top + bot) / 2, "no dash within 70 px, and the dashes on both sides run into the solid curve: the dashed curve lies under it"
            else:
                out.append({"x": x, "y": None, "note": "no dashed ink here (hidden, or outside the panel)"})
                continue
        lo_px, hi_px = bot + mis, top - mis
        y = yax.val(row)
        lo, hi = sorted((yax.val(lo_px), yax.val(hi_px)))
        out.append({"x": x, "y": float(y), "lo": float(lo), "hi": float(hi), "px": [float(c), float(row)],
                    "px_lo": float(hi_px), "px_hi": float(lo_px), "note": nt + "; " + note})
    return out


def _dash_meets_solid(dashed, path, c, reach=400, near=30):
    """True when the nearest dashed ink on each side of column c (within `reach` columns) lies
    within `near` px of the solid curve there: the dashes disappear into the solid line."""
    for step in (-1, 1):
        for d in range(1, reach + 1):
            k = c + step * d
            runs = column_runs(dashed, k, half=0)
            if runs:
                if k not in path:
                    return False
                sr = sum(path[k]) / 2
                if min(abs((a + b) / 2 - sr) for a, b in runs) > near:
                    return False
                break
        else:
            return False
    return True


def read_fig6(img, at):
    panels, _, _ = frames(img)
    box = panels[0]
    xt = ticks(img, box, "bottom")
    yt = ticks(img, box, "left")
    # labelled ticks are the long ones: 10, 20, ..., 60 on x; on y the long ticks are 1.0, (0.5),
    # 0, (-0.5), -1.0, of which the printed labels 1.0, 0 and -1.0 are used
    xax = axis_from_ticks(xt, [10, 20, 30, 40, 50, 60], long_min=35)
    ylong = [t for t in yt if t[1] >= 30]
    if len(ylong) != 5:
        raise ValueError(f"expected 5 long y ticks, found {ylong}")
    yax = Axis([(ylong[0][0], 1.0), (ylong[2][0], 0.0), (ylong[4][0], -1.0)])
    m = dark_mask(img)
    l, t, r, b = box
    mm = np.zeros_like(m)
    mm[t + 2:b - 1, l + 2:r - 1] = m[t + 2:b - 1, l + 2:r - 1]
    mm = blank_ticks(mm, box, xt, yt, depth=40, halfw=7)
    rs = read_column_curve(mm, xax, yax, [float(a) for a in at], max_gap=30)
    note = f"x misfit {xax.misfit:.1f} px, y misfit {yax.misfit:.1f} px (y from the 1.0, 0, -1.0 ticks)"
    for r_ in rs:
        r_["note"] = (r_.get("note", "") + "; " + note).strip("; ")
    return rs

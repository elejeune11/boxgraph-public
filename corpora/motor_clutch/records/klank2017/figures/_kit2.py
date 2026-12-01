"""Second shared reader for klank2017 (second pass): Figs. 1B, 2A, 2C, 2D, 3B, 4D, S1B, and the
horizontal (relative CD44) positions in Figs. 2B and 4E. Each reading file figures/<id>.py holds a
CONFIG dict and calls one reader below. It loads _kit.py (first pass) for the axis calibration of
Excel-style plots and the marker search; _kit.py is not changed.

Typed in are only: the printed tick labels, which colour a series is drawn in (an RGB colour
sampled from the figure, matched within a distance `tol`), and where a legend lies (left out).
Everything else is found in the image.

Axes. Calibrated by _kit.calibrate (axis line = longest straight dark run; ticks = short runs leaving
it, matched in order to the labels; a straight line fitted, misfit in px), or, for the small panels
of Fig. 2D that carry minor ticks, by `panel_axis`: the longest of the tick runs leaving the y axis
are the labelled (major) ticks, matched top to bottom to the labels. A log axis is calibrated on
the exponents and the values returned as powers of ten.

Error bars (vbar / hbar). From the marker's edge, the black stem is followed outward in a band
of a few px at the marker's middle; it ends where the black ink stops. Its last rows wider than
`cap_min` px are the cap, and the bar's end is the middle of the cap; if they are wider than
`line_max` (a long line crossing the end: an axis or a fitted curve), the end is somewhere in that
line's rows and the interval spans them. A stem that never leaves the marker is a bar hidden by
the marker: its end is at most the marker's edge.

Intervals. A value's interval is its pixel uncertainty (1 px plus the axis misfit; for a bar or a
step, the drawn line's half thickness) converted through the axis.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
from scipy import ndimage


def _kit():
    spec = importlib.util.spec_from_file_location("klank2017_kit", Path(__file__).with_name("_kit.py"))
    k = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(k)
    return k


K = _kit()


# ---------------------------------------------------------------- colour masks
def near(img, rgb, tol=60):
    a = img[:, :, :3].astype(float)
    return np.sqrt(((a - np.array(rgb, float)) ** 2).sum(axis=2)) < tol


def dark(img, thr=110):
    return img[:, :, :3].max(axis=2) < thr


def _exclude(m, boxes):
    H, W = m.shape
    for fx0, fy0, fx1, fy1 in boxes or []:
        m[int(fy0 * H):int(fy1 * H), int(fx0 * W):int(fx1 * W)] = False
    return m


def _runs(idx):
    return K._runs(list(idx))


# ---------------------------------------------------------------- error bars
def _row_width(bk, r, c, maxw=4000):
    """Width of the black run through (r, c) (searched within 3 px of c)."""
    H, W = bk.shape
    if not (0 <= r < H):
        return 0
    cs = [cc for cc in range(c - 3, c + 4) if 0 <= cc < W and bk[r, cc]]
    if not cs:
        return 0
    a = b = cs[len(cs) // 2]
    while a > 0 and bk[r, a - 1] and b - a < maxw:
        a -= 1
    while b < W - 1 and bk[r, b + 1] and b - a < maxw:
        b += 1
    return b - a + 1


def vbar(bk, c, edge, step, cap_min, line_max, band=3, gap=2, over=None):
    """Follow a black stem from row `edge` (just outside the marker) in direction step. Returns
    (end_row, lo_row, hi_row, kind) or None when no stem leaves the marker. `over`: a mask of
    coloured ink drawn over the stem (a dashed line of another colour): rows of it do not end the
    stem; the stem ends where neither black nor that ink continues."""
    H, W = bk.shape
    r, last, miss = edge, None, 0
    ink = bk if over is None else (bk | over)
    while 0 <= r < H:
        if bk[r, max(0, c - band):c + band + 1].any():
            last, miss = r, 0
        elif over is not None and over[r, max(0, c - band):c + band + 1].all() and last is not None:
            miss = 0
            # a cap under the overdrawn ink shows as black just outside the band
            if _row_width(ink, r, c) >= cap_min and bk[r, max(0, c - cap_min):c + cap_min + 1].any():
                last = r
        else:
            miss += 1
            if miss > gap:
                break
        r += step
    if last is None or abs(last - edge) < 4:
        return None
    # the end region: rows from the end inward wider than cap_min (overdrawn ink counted)
    rows, r = [], last
    while abs(r - edge) >= 0 and (r - edge) * step >= 0 and _row_width(ink, r, c) >= cap_min:
        rows.append(r)
        r -= step
    if not rows:
        return last, last, last, "stem end (no cap found)"
    wide = max(_row_width(bk, rr, c) for rr in rows)
    end = (min(rows) + max(rows)) / 2.0
    if wide > line_max:
        return end, min(rows), max(rows), "end merges with a long line crossing it: anywhere in its rows"
    return end, min(rows), max(rows), "cap"


def hbar(bk, r, edge, step, cap_min, line_max, band=3, gap=2, over=None):
    return vbar(bk.T, r, edge, step, cap_min, line_max, band, gap, None if over is None else over.T)


# ---------------------------------------------------------------- Fig. 1B, Fig. 4D: bar charts by category
def read_bar_categories(img, at, cfg):
    """Bars standing on the x axis, one category per interval between x ticks (cfg['bins']: the
    printed category labels in order; the k-th lies between the ticks k-1 and k). Within a
    category, the bar is the run of columns of the series' colour (cfg['rgb'], or any saturated
    colour) standing on the x axis; its top edge (the first row of the colour in its middle columns)
    is the value. No bar seen: the value is 0, and a bar lower than the axis line's half thickness
    would be hidden under it."""
    nb = len(cfg["bins"])
    xa, ya, info = K.calibrate(img, dict(cfg, xlabels=list(range(nb + 1))))
    H, W = img.shape[:2]
    m = near(img, cfg["rgb"], cfg.get("tol", 60)) if cfg.get("rgb") else K.coloured(img)
    m = _exclude(m, cfg.get("exclude"))
    xr0, xr1 = info["xrow"]
    h0 = 1.0 + ya.misfit
    out = []
    for x in at:
        k = [float(b) for b in cfg["bins"]].index(float(x)) + 1
        c0, c1 = int(round(xa.px(k - 1))), int(round(xa.px(k)))
        base = m[xr0 - 6, :]
        cols = [c for c in range(c0 + 1, c1) if base[c]]
        groups = [g for g in _runs(cols) if g[1] - g[0] + 1 >= cfg.get("min_width", 20)]
        note = f"category {k} between x ticks at columns {c0}-{c1}; " + K._note(xa, ya)
        if not groups:
            hi = ya.val((xr0 - 0.5))
            out.append({"x": float(x), "y": 0.0, "lo": 0.0, "hi": hi, "px": [(c0 + c1) / 2, (xr0 + xr1) / 2],
                        "note": "no bar of this colour: 0, or a bar lower than the axis line's upper edge "
                                f"(row {xr0}) hidden under it; " + note})
            continue
        g = max(groups, key=lambda g: g[1] - g[0])
        mid = range(g[0] + (g[1] - g[0]) // 4, g[1] - (g[1] - g[0]) // 4 + 1)
        tops = []
        for c in mid:
            r = xr0 - 6
            while r > 0 and m[r - 1, c]:
                r -= 1
            tops.append(r)
        top = float(np.median(tops))
        spread = max(tops) - min(tops)
        y = ya.val(top)
        lo, hi = K._yint(ya, (top + h0 + spread), (top - h0 - spread))
        out.append({"x": float(x), "y": y, "lo": lo, "hi": hi, "px": [(g[0] + g[1]) / 2, top],
                    "note": f"bar columns {g[0]}-{g[1]}, top edge row {top:.0f} (spread {spread} px over its middle columns); " + note})
    return out


# ---------------------------------------------------------------- Fig. S1B: overlaid translucent histograms
def read_overlaid_hist(img, at, cfg):
    """Two translucent histograms drawn over each other: where both bars cover, the overlap colour
    (cfg['both']); above the lower one, only the higher series' own colour. A series' bar top is the
    top of (its own colour or the overlap colour) in the bin's middle columns. Bins are centred on
    the printed labels, the ticks lie between them (cfg['ticks']: tick values, the labels' grid
    shifted by half a bin). A raster (JPEG) figure: colours matched by nearest of the listed ones."""
    xa, ya, info = K.calibrate(img, dict(cfg, xlabels=cfg["ticks"]))
    H, W = img.shape[:2]
    a = img[:, :, :3].astype(float)
    names = ["white", "own", "other", "both"]
    refs = [np.array(c, float) for c in ([255, 255, 255], cfg["own"], cfg["other"], cfg["both"])]
    d = np.stack([np.sqrt(((a - r) ** 2).sum(axis=2)) for r in refs])
    cls = d.argmin(axis=0)
    mine = (cls == 1) | (cls == 3)
    mine = _exclude(mine, cfg.get("exclude"))
    xr0, xr1 = info["xrow"]
    h0 = 1.0 + ya.misfit
    out = []
    half = float(cfg["ticks"][1] - cfg["ticks"][0]) / 2
    for x in at:
        cl, cr = int(round(xa.px(float(x) - half))), int(round(xa.px(float(x) + half)))
        cols = range(cl + (cr - cl) // 3, cr - (cr - cl) // 3)
        tops = []
        for c in cols:
            r = xr0 - 4
            if not mine[r, c]:
                continue
            while r > 0 and mine[r - 1, c]:
                r -= 1
            tops.append(r)
        note = f"bin between columns {cl}-{cr}; " + K._note(xa, ya)
        if len(tops) < 0.5 * len(cols):
            hi = ya.val((xr0 - 0.5))
            out.append({"x": float(x), "y": 0.0, "lo": 0.0, "hi": hi, "px": [(cl + cr) / 2, (xr0 + xr1) / 2],
                        "note": "no bar of this series: 0, or one lower than the axis line's upper edge; " + note})
            continue
        top = float(np.median(tops))
        spread = float(np.percentile(tops, 90) - np.percentile(tops, 10))
        lo, hi = K._yint(ya, (top + h0 + spread + 1), (top - h0 - spread - 1))
        out.append({"x": float(x), "y": ya.val(top), "lo": lo, "hi": hi, "px": [(cl + cr) / 2, top],
                    "note": f"top row {top:.0f} (10-90% spread {spread:.0f} px, JPEG edge: +-1 px more); " + note})
    return out


# ---------------------------------------------------------------- Fig. 2A: Kaplan-Meier step curves
def read_steps(img, at, cfg):
    """A step curve of one colour, read at given x. In a band of columns (+-2) at x, the rows of the
    colour: one run the thickness of the line is a horizontal step (value: its middle); a taller run
    is a vertical drop or a marker on the curve at that x (the interval spans it). No colour at x:
    the line is hidden under another curve or marker there."""
    xa, ya, info = K.calibrate(img, cfg)
    m = _exclude(near(img, cfg["rgb"], cfg.get("tol", 60)), cfg.get("exclude"))
    xr0 = info["xrow"][0]
    h0 = 1.0 + ya.misfit
    # the line's thickness: the most common run height of the colour over all columns
    hs = []
    for c in range(0, m.shape[1], 7):
        hs += [g[1] - g[0] + 1 for g in _runs(np.nonzero(m[:xr0, c])[0])]
    th = float(np.median(hs)) if hs else 8.0
    out = []
    for x in at:
        c = int(round(xa.px(float(x))))
        rows = np.nonzero(m[:xr0 + int(th), c - 2:c + 3].any(axis=1))[0]
        note = f"column {c}; line thickness {th:.0f} px; " + K._note(xa, ya)
        if len(rows) == 0:
            out.append({"x": float(x), "y": None, "note": "this curve's colour is not seen at this x (hidden under another curve or marker); " + note})
            continue
        r0, r1 = int(rows.min()), int(rows.max())
        rc = (r0 + r1 + 1) / 2.0
        if r1 - r0 + 1 <= 1.6 * th:
            lo, hi = K._yint(ya, (rc + h0), (rc - h0))
            kind = "a horizontal step"
        else:
            lo, hi = K._yint(ya, (r1 + 1 - th / 2 + h0), (r0 + th / 2 - h0))
            kind = f"a drop or a marker at this x (rows {r0}-{r1}): the interval spans it"
        out.append({"x": float(x), "y": ya.val(rc), "lo": lo, "hi": hi, "px": [c, rc],
                    "px_lo": r0 + th / 2, "px_hi": r1 + 1 - th / 2, "note": kind + "; " + note})
    return out


# ---------------------------------------------------------------- Fig. 2C: scatter of single patients
def read_dots(img, at, cfg):
    """Every dot of one colour. Dashed lines of the same colour are removed by an opening wider than
    a dash and narrower than a dot; the subtype's large mean marker (a diamond many times a dot's
    area) is left out. A blob larger than 1.6 dots is two or more dots run together: its centre is
    reported with an interval spanning the blob."""
    xa, ya, info = K.calibrate(img, cfg)
    m = _exclude(near(img, cfg["rgb"], cfg.get("tol", 50)), cfg.get("exclude"))
    # a dot cut by the black curve: the curve's pixels between parts of the dot count as the dot
    rb = cfg.get("bridge", 16)
    yy, xx = np.ogrid[-rb:rb + 1, -rb:rb + 1]
    m0 = m
    m = m | (ndimage.binary_closing(m, structure=(xx * xx + yy * yy <= rb * rb)) & dark(img))
    blobs = K._blobs(m, cfg.get("open", 9))
    blobs = [b for b in blobs if b["filled"] >= cfg.get("min_area", 300)]
    if not blobs:
        return [{"x": 0.0, "y": None, "note": "no dot of this colour found"}]
    a1 = float(np.median([b["filled"] for b in blobs]))
    D = 2.0 * np.sqrt(a1 / np.pi)  # a whole dot's diameter
    # pieces of one dot cut apart by a line drawn over it: partial blobs within one dot's box
    part = [b for b in blobs if b["filled"] < 0.8 * a1]
    whole = [b for b in blobs if b["filled"] >= 0.8 * a1]
    merged = []
    for b in sorted(part, key=lambda b: (b["c0"], b["r0"])):
        for g in merged:
            if (max(g["c1"], b["c1"]) - min(g["c0"], b["c0"]) < D + 2
                    and max(g["r1"], b["r1"]) - min(g["r0"], b["r0"]) < D + 2):
                fa = g["filled"] + b["filled"]
                g.update(cr=(g["cr"] * g["filled"] + b["cr"] * b["filled"]) / fa,
                         cc=(g["cc"] * g["filled"] + b["cc"] * b["filled"]) / fa,
                         r0=min(g["r0"], b["r0"]), r1=max(g["r1"], b["r1"]),
                         c0=min(g["c0"], b["c0"]), c1=max(g["c1"], b["c1"]), filled=fa, pieces=g["pieces"] + 1)
                break
        else:
            merged.append(dict(b, pieces=1))
    blobs = whole + merged
    h0x, h0y = 1.0 + xa.misfit, 1.0 + ya.misfit
    bk = dark(img)
    out = []
    for b in sorted(blobs, key=lambda b: (b["cc"], b["cr"])):
        # the subtype's mean marker has a black outline (a dot has none): left out (read_means)
        r0, r1, c0, c1 = max(0, b["r0"] - 12), b["r1"] + 13, max(0, b["c0"] - 12), b["c1"] + 13
        sub = m0[r0:r1, c0:c1]  # the colour itself, before the bridging through black
        ring = ndimage.binary_dilation(sub, iterations=10) & ~ndimage.binary_dilation(sub, iterations=2)
        bsub = bk[r0:r1, c0:c1]
        rr, cc = np.nonzero(ring)
        ry, rx = rr - (b["cr"] - r0), cc - (b["cc"] - c0)
        sides = [ring.copy() for _ in range(4)]
        for s, sel in zip(sides, (ry < -abs(rx), ry > abs(rx), rx < -abs(ry), rx > abs(ry))):
            s[:] = False
            s[rr[sel], cc[sel]] = True
        if all(s.any() and bsub[s].mean() > 0.5 for s in sides):
            continue
        if b["filled"] > cfg.get("big", 1e9) * a1:
            continue  # a mean marker run together with dots drawn over it (cfg 'big': its area in dots)
        x, y = xa.val(b["cc"]), ya.val(b["cr"])
        h, w = b["r1"] - b["r0"] + 1, b["c1"] - b["c0"] + 1
        if b["filled"] > 1.6 * a1:
            lo, hi = K._yint(ya, (b["r1"] + h0y), (b["r0"] - h0y))
            note = f"blob {b['filled']} px, {b['filled'] / a1:.1f} dots run together: centre of the blob, interval over its rows"
        elif b["filled"] < 0.8 * a1 or h < D - 3 or w < D - 3:
            # partly hidden: the centre is anywhere a whole dot covers the visible part
            rlo, rhi = sorted((b["r1"] + 1 - D / 2, b["r0"] + D / 2))
            clo, chi = sorted((b["c1"] + 1 - D / 2, b["c0"] + D / 2))
            if h >= D - 3:
                rlo = rhi = (b["r0"] + b["r1"] + 1) / 2
            if w >= D - 3:
                clo = chi = (b["c0"] + b["c1"] + 1) / 2
            x, y = xa.val((clo + chi) / 2), ya.val((rlo + rhi) / 2)
            lo, hi = K._yint(ya, (rhi + h0y), (rlo - h0y))
            b = dict(b, cc=(clo + chi) / 2, cr=(rlo + rhi) / 2)
            note = (f"partly hidden dot ({b['filled']} px of {a1:.0f}, in {b.get('pieces', 1)} piece(s)): centre anywhere "
                    f"a whole dot ({D:.0f} px) covers the visible part, x within {xa.val(clo):.0f}-{xa.val(chi):.0f}")
        else:
            r = np.sqrt(a1 / np.pi)
            lo, hi = K._yint(ya, (b["cr"] + h0y + 0.1 * r), (b["cr"] - h0y - 0.1 * r))
            note = f"dot of {b['filled']} px (usual {a1:.0f})"
        out.append({"x": x, "y": y, "lo": lo, "hi": hi, "px": [b["cc"], b["cr"]],
                    "note": note + f"; x read from the image (+-{h0x * abs(xa.b):.0f}); " + K._note(xa, ya)})
    return out


# ---------------------------------------------------------------- markers with bars in x and y
def _marker(img, rgb, tol, open_r, exclude, min_area):
    m = _exclude(near(img, rgb, tol), exclude)
    blobs = [b for b in K._blobs(m, open_r) if b["filled"] >= min_area]
    if not blobs:
        return None, m
    return max(blobs, key=lambda b: b["filled"]), m


def _bars_both(bk, b, cfg):
    """Vertical and horizontal bars of a marker (black, in a band at its middle row / column)."""
    cc, cr = int(round((b["c0"] + b["c1"]) / 2)), int(round((b["r0"] + b["r1"]) / 2))
    o = cfg.get("outline", 8)
    capm, linem = cfg.get("cap_min", 20), cfg.get("line_max", 120)
    ov = cfg.get("_over")
    up = vbar(bk, cc, b["r0"] - o, -1, capm, linem, over=ov)
    dn = vbar(bk, cc, b["r1"] + o, +1, capm, linem, over=ov)
    lf = hbar(bk, cr, b["c0"] - o, -1, capm, linem, over=ov)
    rt = hbar(bk, cr, b["c1"] + o, +1, capm, linem, over=ov)
    return cc, cr, up, dn, lf, rt




def read_means(img, at, cfg):
    """One large marker per series (cfg['series']: [[index, rgb], ...]), with black bars in y and
    x. cfg['want'] = 'y' returns the y value and its vertical bar; 'x' returns the x value (on the x
    axis) and its horizontal bar, as the reading's y. x of the reading is the series' index."""
    xa, ya, info = K.calibrate(img, cfg)
    bk = dark(img)
    h0x, h0y = 1.0 + xa.misfit, 1.0 + ya.misfit
    cfg = dict(cfg, _over=K.coloured(img))
    out = []
    for x in at:
        rgb = [s[1] for s in cfg["series"] if float(s[0]) == float(x)][0]
        b, m = _marker(img, rgb, cfg.get("tol", 50), cfg.get("open", 9), cfg.get("exclude"), cfg.get("min_area", 3000))
        if b is None:
            out.append({"x": float(x), "y": None, "note": "no marker of this colour"})
            continue
        cc, cr, up, dn, lf, rt = _bars_both(bk, b, cfg)
        notes = [f"marker box rows {b['r0']}-{b['r1']}, columns {b['c0']}-{b['c1']}"]
        if cfg["want"] == "y":
            rc = (b["r0"] + b["r1"] + 1) / 2
            lo, hi = K._yint(ya, (rc + h0y), (rc - h0y))
            rd = {"x": float(x), "y": ya.val(rc), "lo": lo, "hi": hi, "px": [cc, rc]}
            _apply_y(rd, ya, up, dn, b, h0y, notes)
            if dn is not None:
                rd["px_hi"] = dn[0]
            if up is not None:
                rd["px_lo"] = up[0]
        else:
            ccx = (b["c0"] + b["c1"] + 1) / 2
            v = xa.val(ccx)
            lo, hi = sorted((xa.val(ccx - h0x), xa.val(ccx + h0x)))
            rd = {"x": float(x), "y": v, "lo": lo, "hi": hi, "px": [ccx, cr]}
            _apply_x(rd, xa, lf, rt, b, h0x, notes)
        rd["note"] = "; ".join(notes) + "; " + K._note(xa, ya)
        out.append(rd)
    return out


def _apply_y(rd, ya, up, dn, b, h0, notes):
    # rows grow downward: the upper bar is the high end
    for side, res, edge in (("hi", up, b["r0"]), ("lo", dn, b["r1"])):
        if res is None:
            v = ya.val(edge)
            rd[f"bar_{side}"] = v
            rd[f"bar_{side}_outer"] = v
            notes.append(f"{side} bar hidden by the marker: at most its edge")
            continue
        e, a, c, kind = res
        vals = [ya.val((a - h0)), ya.val((c + h0)), ya.val(e)]
        rd[f"bar_{side}"] = ya.val(e)
        rd[f"bar_{side}_outer"] = max(vals) if side == "hi" else min(vals)
        notes.append(f"{side} bar end row {e:.0f} ({kind})")


def _apply_x(rd, xa, lf, rt, b, h0, notes):
    for side, res, edge in (("lo", lf, b["c0"]), ("hi", rt, b["c1"])):
        if res is None:
            v = xa.val(edge)
            rd[f"bar_{side}"] = v
            rd[f"bar_{side}_outer"] = v
            notes.append(f"{side} bar hidden by the marker: at most its edge")
            continue
        e, a, c, kind = res
        vals = [xa.val(a - h0), xa.val(c + h0), xa.val(e)]
        rd[f"bar_{side}"] = xa.val(e)
        rd[f"bar_{side}_outer"] = min(vals) if side == "lo" else max(vals)
        notes.append(f"{side} bar end column {e:.0f} ({kind})")


# ---------------------------------------------------------------- Figs. 2B, 4E: relative CD44 of each cohort
def read_cohort_x(img, at, cfg):
    """The x position (relative CD44) of each cohort's marker and its horizontal bar (median +-
    CV/sqrt 2). The marker is found by _kit.read_conditions (as in the first pass); its horizontal
    extent is the run of its colour through its centre row; the black bar is followed outward
    from there. A marker on the y axis line: its bar runs along nothing visible and is reported as
    hidden by the marker."""
    xa, ya, info = K.calibrate(img, cfg)
    bk = dark(img)
    h0 = 1.0 + xa.misfit
    base = K.read_conditions(img, at, cfg)
    out = []
    for x, r in zip(at, base):
        if r.get("y") is None:
            out.append({"x": float(x), "y": None, "note": "marker not found"})
            continue
        cc, rc = r["px"]
        hue_name = [h for i, h in cfg["series"] if float(i) == float(x)][0]
        hm = K.hue(img, hue_name)
        if cfg.get("hue_grey_centre"):
            hm = hm | K.grey(img)
        row = int(round(rc))
        a = b = int(round(cc))
        while a > 0 and (hm[row, a - 1] or hm[row, a - 2]):
            a -= 1
        while b < hm.shape[1] - 2 and (hm[row, b + 1] or hm[row, b + 2]):
            b += 1
        ccx = (a + b + 1) / 2
        notes = [f"marker {hue_name} centre column {ccx:.0f} (its colour spans {a}-{b} on row {row})"]
        lo, hi = sorted((xa.val(ccx - h0), xa.val(ccx + h0)))
        rd = {"x": float(x), "y": xa.val(ccx), "lo": lo, "hi": hi, "px": [ccx, rc]}
        o = cfg.get("outline", 10)
        for side, start, step in (("lo", a - o, -1), ("hi", b + o, +1)):
            cap = _cap_column(bk, row, start, step, cfg.get("cap_h", (30, 60)), cfg.get("search", 160))
            edge = a - o if side == "lo" else b + o
            if cap is None:
                v = xa.val(edge)
                rd[f"bar_{side}"] = rd[f"bar_{side}_outer"] = v
                notes.append(f"{side} bar: no cap beyond the marker (bar hidden by the marker: at most its edge, column {edge})")
                continue
            c0c, c1c = cap
            cmid = (c0c + c1c + 1) / 2
            rd[f"bar_{side}"] = xa.val(cmid)
            outer = xa.val(c0c - h0) if side == "lo" else xa.val(c1c + 1 + h0)
            inner = xa.val(c1c + 1 + h0) if side == "lo" else xa.val(c0c - h0)
            rd[f"bar_{side}_outer"] = min(outer, inner) if side == "lo" else max(outer, inner)
            notes.append(f"{side} bar: cap at columns {c0c}-{c1c}")
        rd["note"] = "; ".join(notes) + "; " + K._note(xa, ya)
        out.append(rd)
    return out


def _cap_column(bk, row, start, step, cap_h, search):
    """The nearest cap of a horizontal error bar from column `start` outward: columns whose black
    run through `row` reaches out on both sides about equally (within 6 px) and is cap_h[0] to
    cap_h[1] px tall in all. A marker's outline or a series line through the row is not
    symmetric or not of a cap's height."""
    H, W = bk.shape
    hits = []
    for i in range(search):
        c = start + step * i
        if not (0 <= c < W) or not bk[row, c]:
            if hits:
                break
            continue
        t = row
        while t > 0 and bk[t - 1, c]:
            t -= 1
        b = row
        while b < H - 1 and bk[b + 1, c]:
            b += 1
        up, dn = row - t, b - row
        ok = cap_h[0] <= up + dn + 1 <= cap_h[1] and abs(up - dn) <= 6
        if ok:
            hits.append(c)
        elif hits:
            break
    if not hits:
        return None
    return min(hits), max(hits)


# ---------------------------------------------------------------- Fig. 2D: one coefficient per panel
def panel_axis(bk, labels, band=(0.0, 0.45), use=None):
    """The y axis of a small panel: the longest vertical dark run in the band of columns; tick
    marks leave it to the left. The longest tick runs are the labelled ones (minor ticks are
    shorter); matched top to bottom to `labels` (top first). `use`: indices of the ticks used in the
    fit (all by default)."""
    H, W = bk.shape
    c0, c1, top, bot = K.y_line(bk, int(band[0] * W), int(band[1] * W), outer="left")
    lens = []
    for r in range(max(0, top - 8), min(H, bot + 8)):
        n, c = 0, c0 - 1
        while c >= 0 and bk[r, c]:
            n += 1
            c -= 1
        lens.append((r, n))
    rows = [r for r, n in lens if n >= 6]
    groups = _runs(rows)
    ticks = []
    for g in groups:
        if g[1] - g[0] > 30:
            continue
        L = max(n for r, n in lens if g[0] <= r <= g[1])
        ticks.append(((g[0] + g[1] + 1) / 2, L))
    Lmax = max(L for _, L in ticks)
    major = [p for p, L in ticks if L >= 0.7 * Lmax]
    if len(major) != len(labels) and len(labels) > 1 and (len(major) - 1) % (len(labels) - 1) == 0:
        # unlabelled minor ticks of the same length between the labelled ones: every k-th is labelled
        k = (len(major) - 1) // (len(labels) - 1)
        major = major[::k]
    if len(major) != len(labels):
        raise RuntimeError(f"{len(major)} major ticks for {len(labels)} labels: {major}")
    pairs = list(zip(major, labels))
    if use is not None:
        pairs = [pairs[i] for i in use]
    return K.Axis([(p, v) for p, v in pairs]), (c0, c1, top, bot), len(major)


def read_coefficient(img, at, cfg):
    """One marker (cfg['rgb']) with its 95% confidence interval as black bars, on a panel with its
    own y axis. The zero line crossing the panel is not a cap (it is longer than line_max)."""
    bk = dark(img)
    ya, (c0, c1, top, bot), nt = panel_axis(bk, cfg["ylabels"], use=cfg.get("use"))
    h0 = 1.0 + ya.misfit
    b, m = _marker(img, cfg["rgb"], cfg.get("tol", 60), cfg.get("open", 3), cfg.get("exclude"), cfg.get("min_area", 200))
    if b is None:
        return [{"x": 1.0, "y": None, "note": "no marker"}]
    cc = int(round((b["c0"] + b["c1"]) / 2))
    rc = (b["r0"] + b["r1"] + 1) / 2
    o = cfg.get("outline", 2)
    up = vbar(bk, cc, b["r0"] - o, -1, cfg.get("cap_min", 20), cfg.get("line_max", 120))
    dn = vbar(bk, cc, b["r1"] + o, +1, cfg.get("cap_min", 20), cfg.get("line_max", 120))
    lo, hi = K._yint(ya, (rc + h0), (rc - h0))
    rd = {"x": 1.0, "y": ya.val(rc), "lo": lo, "hi": hi, "px": [cc, rc]}
    notes = [f"marker rows {b['r0']}-{b['r1']}, columns {b['c0']}-{b['c1']}"]
    _apply_y(rd, ya, up, dn, b, h0, notes)
    if up is not None:
        rd["px_lo"] = up[0]
    if dn is not None:
        rd["px_hi"] = dn[0]
    used = len(ya.marks)
    rd["note"] = "; ".join(notes) + f"; y axis line columns {c0}-{c1}; {nt} labelled ticks found, {used} used in the fit, misfit {ya.misfit:.2f} px"
    return [rd]


# ---------------------------------------------------------------- Fig. 3B: markers on a log axis, two time windows
def read_log_markers(img, at, cfg):
    """Markers of one colour on a log10 y axis (calibrated on the exponents of the printed labels),
    one per time window: the markers are taken left to right as windows 1, 2 (x has no ticks).
    The legend is left out. Black SEM bars as in vbar."""
    xa, ya, info = K.calibrate(img, cfg)
    bk = dark(img)
    h0 = 1.0 + ya.misfit
    m = _exclude(near(img, cfg["rgb"], cfg.get("tol", 60)), cfg.get("exclude"))
    blobs = [b for b in K._blobs(m, cfg.get("open", 9)) if b["filled"] >= cfg.get("min_area", 2000)]
    blobs = sorted(blobs, key=lambda b: b["c0"])
    # the series' marker drawn whole in the legend gives the full marker height
    Hm = None
    if cfg.get("legend"):
        lm = _exclude(near(img, cfg["rgb"], cfg.get("tol", 60)), [])
        H, W = lm.shape
        fx0, fy0, fx1, fy1 = cfg["legend"]
        keep = np.zeros_like(lm)
        keep[int(fy0 * H):int(fy1 * H), int(fx0 * W):int(fx1 * W)] = True
        lb = [b for b in K._blobs(lm & keep, cfg.get("open", 9)) if b["filled"] >= cfg.get("min_area", 2000)]
        if lb:
            big = max(lb, key=lambda b: b["filled"])
            Hm = big["r1"] - big["r0"] + 1
    out = []
    for x in at:
        k = int(float(x)) - 1
        if k >= len(blobs):
            out.append({"x": float(x), "y": None, "note": f"only {len(blobs)} markers of this colour found"})
            continue
        b = blobs[k]
        cc = int(round((b["c0"] + b["c1"]) / 2))
        rc = (b["r0"] + b["r1"] + 1) / 2
        notes = [f"marker {k + 1} from the left of {len(blobs)}: rows {b['r0']}-{b['r1']}, columns {b['c0']}-{b['c1']}"]
        ra, rb = min(rc, b["cr"]), max(rc, b["cr"])
        if abs(b["cr"] - rc) > 2:
            notes.append(f"box middle and area centroid differ by {abs(b['cr'] - rc):.0f} px: the interval spans both")
        if Hm is not None and b["r1"] - b["r0"] + 1 < Hm - 2:
            # partly hidden (a dashed line drawn over it): the centre is anywhere a full marker covers the visible part
            ra, rb = min(ra, b["r1"] + 1 - Hm / 2), max(rb, b["r0"] + Hm / 2)
            notes.append(f"partly hidden: {b['r1'] - b['r0'] + 1} px visible of the legend marker's {Hm} px; "
                         "the centre is anywhere a full marker covers the visible part")
        rd = {"x": float(x), "y": ya.val((ra + rb) / 2), "lo": ya.val((rb + h0)), "hi": ya.val((ra - h0)),
              "px": [cc, (ra + rb) / 2]}
        o = cfg.get("outline", 8)
        ov = K.coloured(img)
        up = vbar(bk, cc, b["r0"] - o, -1, cfg.get("cap_min", 20), cfg.get("line_max", 120), over=ov)
        dn = vbar(bk, cc, b["r1"] + o, +1, cfg.get("cap_min", 20), cfg.get("line_max", 120), over=ov)
        _apply_y(rd, ya, up, dn, b, h0, notes)
        if up is not None:
            rd["px_lo"] = up[0]
        if dn is not None:
            rd["px_hi"] = dn[0]
        for key in ("y", "lo", "hi", "bar_lo", "bar_hi", "bar_lo_outer", "bar_hi_outer"):
            if rd.get(key) is not None:
                rd[key] = float(10.0 ** rd[key])
        rd["note"] = "; ".join(notes) + "; log axis calibrated on the exponents; " + K._note(None, ya)
        out.append(rd)
    return out


# ---------------------------------------------------------------- Fig. 2C: the fitted quadratic (black curve)
def read_black_curve(img, at, cfg):
    """The black curve at given x: in the column at x, the black runs inside the plot (axes and the
    mean markers' bars left out by `exclude`); the run the curve's thickness, nearest the curve
    traced from its neighbouring columns, is the curve."""
    xa, ya, info = K.calibrate(img, cfg)
    bk = _exclude(dark(img), cfg.get("exclude"))
    xr0 = info["xrow"][0]
    yc1 = info["ycol"][1]
    h0 = 1.0 + ya.misfit
    out = []
    for x in at:
        c = int(round(xa.px(float(x))))
        runs = [g for g in _runs(np.nonzero(bk[:xr0 - 4, c])[0]) if 3 <= g[1] - g[0] + 1 <= cfg.get("max_th", 25)]
        if c <= yc1 + 3 or not runs:
            out.append({"x": float(x), "y": None, "note": f"no thin black run in column {c}"})
            continue
        # the curve is continuous: keep runs that connect to black in columns c-6 and c+6
        def links(g):
            ok = 0
            for dc in (-6, 6):
                rr = np.nonzero(bk[max(0, g[0] - 12):g[1] + 13, c + dc])[0]
                ok += len(rr) > 0
            return ok == 2
        runs = [g for g in runs if links(g)]
        if len(runs) != 1:
            out.append({"x": float(x), "y": None, "note": f"{len(runs)} candidate curve runs in column {c}: ambiguous"})
            continue
        g = runs[0]
        rc = (g[0] + g[1] + 1) / 2
        lo, hi = K._yint(ya, (rc + h0), (rc - h0))
        out.append({"x": float(x), "y": ya.val(rc), "lo": lo, "hi": hi, "px": [c, rc],
                    "note": f"curve rows {g[0]}-{g[1]} in column {c}; " + K._note(xa, ya)})
    return out

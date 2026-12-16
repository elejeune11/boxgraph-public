"""Shared reading code for Fig 4A-D of mathur2024 (PDF p. 11): for each ancillary variable, a box plot
(top axes) above a density histogram with a KDE line (bottom axes), one value per image of the 500-image
dataset. The panels are rasters embedded in the PDF. Only the printed tick labels are typed in (passed by
each panel's reading file).

Calibration
  dark ink   all channels < 110 (axis frames, ticks, labels; the blue KDE line and bars are not dark).
  frames     rows with dark ink over half the width, grouped: the last group is the x axis of the
             histogram, the one before it the border between the box-plot axes and the histogram axes,
             the one before that the top of the box-plot axes.
  y axis     the first group of columns with dark ink over 30% of the height that meets the x axis line;
             the right frame the last such group.
  x ticks    dark columns in a band 3-40 px below the x axis, right of the y axis, grouped, matched left to
             right to the printed x labels; straight-line fit, largest misfit reported.
  y ticks    dark rows in a band 3-40 px left of the y axis, between the border and the x axis, grouped,
             matched bottom to top to the printed y labels.
  blur       the raster's blur: grey (neither ink nor paper) pixels flanking the y axis line, per row,
             averaged; half of it is added to every interval.
Histogram (read_bars)
  bar fill   the commonest coloured pixel (spread of channels > 30, none below 100) in a strip 10-30 px
             above the x axis, and every pixel within 15 of it in each channel. In each column the bar
             top is the top of the highest run of fill at least 12 px long (the KDE line's blurred halo
             passes through the fill colour in a few px only).
             Columns with a top are grouped into runs of equal top (steps > 4 px start a new bar). The
             histogram has equal bins: the bin width is the median width of the runs that are not at the
             ends, and a run k bin widths wide is split into k bars of the same height.
  bins       the histogram's extent is the longest run of columns holding 12 or more pixels near the fill
             colour; the bars are separated by faint columns that stand out from the fill (see read_bars).
             The bin width is the least-squares spacing of those separators from the first bar's left
             edge; bins run on that grid to the last bar column (a last bar partly under the KDE line is
             extended to the grid).
  value      each bar's x is its bin centre; its y the highest top row shared (within 2 px) by at least 15%
             of the bar's inner columns (the middle 60%), +- (that cluster's spread + 2 px + half a native
             pixel). y is read piecewise linearly between the two neighbouring ticks, because the printed
             ticks are not evenly spaced (in Fig 4A the 1.75-2.00 gap is wider than the others); the
             interval is widened to cover the straight-line fit through all ticks as well. A bar whose top
             is hidden by the KDE line across most of its width reads too low by up to the line width;
             the note gives the share of columns that agree.
Box plot (read_box)
  box edges  the two strongest columns of blue (R < 100, B > 140, B - R > 60) ink in the box-plot axes;
  median     the column of green (G > R + 30, G > B) ink;
  whiskers   the outermost columns with dark ink over 15% of the box axes height (the caps), inside the
             frame. No outlier points are drawn, so the whisker ends are read as the data minimum and
             maximum (percentiles 0 and 100; matplotlib's whiskers stop at the last datum within 1.5 IQR).
  A box edge or cap missing on one side lies under the median line (drawn last, on top; a cap
  further out would show): it is read at the median line, with its width, and the note says so.
  The box-plot axes carry no tick labels: they are read on the histogram's x calibration, assuming the
  two axes share x (they are drawn aligned, one above the other). Each value +- (half the line width +
  1 px + x misfit + blur).
"""

import numpy as np


def _c():
    import importlib.util
    from pathlib import Path

    spec = importlib.util.spec_from_file_location("mathur2024_common", Path(__file__).with_name("_common.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def calibrate(img, xlabels, ylabels):
    c = _c()
    d = c.dark(img)
    H, W = d.shape
    rows = c.groups(np.flatnonzero(d.sum(1) > 0.5 * W))
    if len(rows) < 3:
        raise ValueError(f"frames: {rows}")
    xr, mid, top = rows[-1], rows[-2], rows[-3]
    tall = c.groups(np.flatnonzero(d.sum(0) > 0.3 * H))
    meets = [g for g in tall if d[xr[0] - 3: xr[-1] + 1, g].any()]
    yc, rc = meets[0], meets[-1]
    x0 = yc[0]
    band = d[xr[-1] + 3: xr[-1] + 40, x0:]
    xt = [x0 + v for v in c.centers(np.flatnonzero(band.any(axis=0)), gap=2)]
    if len(xt) > len(xlabels) >= 2:
        # extra marks below the axis (unlabelled ink): keep the consecutive run most evenly spaced
        n = len(xlabels)
        runs_ = [xt[i:i + n] for i in range(len(xt) - n + 1)]
        xt = min(runs_, key=lambda r: float(np.std(np.diff(r)) / np.mean(np.diff(r))))
    if len(xt) != len(xlabels):
        raise ValueError(f"x ticks: {xt}")
    band = d[mid[-1] + 3: xr[-1] + 4, max(yc[0] - 40, 0): yc[0] - 3]
    yt = sorted([mid[-1] + 3 + v for v in c.centers(np.flatnonzero(band.any(axis=1)), gap=2)], reverse=True)
    if len(yt) != len(ylabels):
        raise ValueError(f"y ticks: {yt}")
    ylab = [float(v) for v in ylabels]
    ax, bx, mx = c.fit(xt, [float(v) for v in xlabels])
    ay, by, my = c.fit(yt, ylab)
    # the embedded raster is enlarged: its native pixel is the median run of identical columns in a strip
    # inside the plot just above the x axis
    rgb = img[..., :3].astype(int)
    strip = rgb[xr[0] - 30: xr[0] - 10, yc[-1] + 3: rc[0] - 3].mean(axis=0)
    same = np.all(np.abs(np.diff(strip, axis=0)) < 0.5, axis=1)
    runs, n = [], 1
    for s in same:
        if s:
            n += 1
        else:
            runs.append(n)
            n = 1
    native = float(np.median(runs)) if runs else 1.0
    rows_up = np.array(yt[::-1], float)  # rows top to bottom
    vals_up = np.array(ylab[::-1], float)

    def yval(row):
        """Piecewise linear between the two neighbouring ticks (the ticks are not evenly spaced)."""
        if rows_up[0] <= row <= rows_up[-1]:
            return float(np.interp(row, rows_up, vals_up))
        return float(ay + by * row)

    return {"c": c, "d": d, "xr": xr, "mid": mid, "top": top, "yc": yc, "rc": rc, "ax": ax, "bx": bx, "mx": mx,
            "ay": ay, "by": by, "my": my, "native": native, "yval": yval, "rgb": rgb}


def read_bars(img, xlabels, ylabels):
    k = calibrate(img, xlabels, ylabels)
    c = k["c"]
    rgb = k["rgb"]
    r0, r1 = k["mid"][-1] + 3, k["xr"][0] - 1
    c0, c1 = k["yc"][-1] + 3, k["rc"][0] - 3
    # the fill colour: the commonest coloured (not paper, not ink) pixel in a strip 10-30 px above the x axis
    sr0, sr1 = k["xr"][0] - 30, k["xr"][0] - 10
    strip = rgb[sr0:sr1, c0:c1].reshape(-1, 3)
    sat = strip.max(1) - strip.min(1)
    cand = strip[(sat > 30) & (strip.min(1) > 100)]
    q = [tuple(v) for v in (cand // 8)]
    mode = max(set(q), key=q.count)
    ref = cand[[t == mode for t in q]].mean(0)
    fill = np.abs(rgb - ref).max(axis=2) <= 15
    # extent of the histogram and the separators between bars: per column, the pixels near the fill colour
    # (summed channel difference < 45); a column holds a bar if there are 12 or more of them, and its
    # colour is their median. Separators are bar columns whose median differs from the fill by more than 8.
    pdev = np.abs(rgb[r0:r1] - ref).sum(axis=2)
    coldev = np.full(rgb.shape[1], np.nan)
    count = np.zeros(rgb.shape[1], int)
    for col in range(c0, c1):
        sel = pdev[:, col][pdev[:, col] < 45]
        count[col] = len(sel)
        if len(sel) >= 12:
            coldev[col] = float(np.median(sel))
    # a bar column: its near-fill pixels match the fill closely (median < 8), or the rows 8-20 px above the
    # x axis are fill (8 of 12 within 20); the KDE line's halo passes through the fill colour only briefly.
    # The longest run of bar columns (gaps up to 6 native pixels bridged, where the KDE line crosses) is
    # the histogram; its ends are extended by up to 2 native pixels over columns still holding 12 or more
    # near-fill pixels with a median below 25 (the blended edge column of the first and last bar).
    bottom = (np.abs(rgb[k["xr"][0] - 20: k["xr"][0] - 8] - ref).sum(axis=2) < 20).sum(axis=0) >= 8
    isbar = (np.nan_to_num(coldev, nan=99.0) < 8) | bottom
    isbar[:c0] = False
    isbar[c1:] = False
    barcols = np.flatnonzero(isbar)
    grp = max(c.groups(barcols, gap=int(6 * k["native"])), key=len)
    start, lastfill = grp[0], grp[-1] + 1
    def edge(col):
        return count[col] >= 12 and coldev[col] < 25

    for _ in range(int(2 * k["native"])):
        if start - 1 >= c0 and edge(start - 1):
            start -= 1
        if lastfill < c1 and edge(lastfill):
            lastfill += 1
    # a separator: a column of a bar at least 100 px tall whose median stands out by more than 7 from the
    # columns 1.5-4 native pixels to either side and by more than 10 from the fill
    nat = k["native"]
    sepc = []
    for col in range(int(start + 2 * nat), int(lastfill - 2 * nat)):
        if count[col] < 100 or not coldev[col] > 10:
            continue
        nb_ = [coldev[j] for j in list(range(int(col - 4 * nat), int(col - 1.5 * nat))) +
               list(range(int(col + 1.5 * nat), int(col + 4 * nat))) if 0 <= j < len(coldev)]
        nb_ = [v for v in nb_ if not np.isnan(v)]
        if nb_ and coldev[col] - float(np.median(nb_)) > 7:
            sepc.append(col)
    seps = c.centers(sepc, gap=2)
    if not seps:
        raise ValueError("no separators between bars")
    gaps = [g for g in np.diff([start] + seps) if g > 8 * nat]   # a bin is many native pixels wide
    seps = [s for s in seps if s - start > 8 * nat]
    if not gaps or not seps:
        raise ValueError(f"separators {seps}")
    w0 = float(np.min(gaps))
    ks = np.array([round((s - start) / w0) for s in seps], float)
    w = float(np.sum(ks * (np.array(seps) - start)) / np.sum(ks * ks))  # least squares through the start
    nb = max(1, int(np.ceil((lastfill - start) / w - 0.25)))
    edges = start + w * np.arange(nb + 1)
    sepdev = max([float(np.min(np.abs(edges - s))) for s in seps], default=0.0)
    e_native = k["native"] / 2.0
    out = []
    for i in range(nb):
        a, b = edges[i], edges[i + 1]
        cols = range(int(np.ceil(a + 0.2 * (b - a))), int(np.floor(b - 0.2 * (b - a))))
        tops = []
        for col in cols:
            runs = [g for g in c.groups(np.flatnonzero(fill[r0:r1, col]), gap=1) if len(g) >= 12]
            if runs:
                tops.append(r0 + runs[0][0])
        colc = (a + b) / 2.0
        x = float(k["ax"] + k["bx"] * colc)
        if not tops:
            out.append({"x": x, "y": None, "note": "no bar fill in this bin (an empty bin or a bar lower than 12 px)"})
            continue
        # the bar's top edge is one row across the bar; where the KDE line covers it the column reads lower,
        # by amounts that vary with the line's slope. The top is the highest row shared (within 2 px) by at
        # least 15% of the bar's inner columns; its spread is the range of the tops in that cluster.
        t = np.array(tops, float)
        share = [(float(np.mean(np.abs(t - v) <= 2)), v) for v in sorted(set(t))]
        ok = [v for f, v in share if f >= 0.15]
        v0 = ok[0] if ok else float(np.median(t))
        clus = t[np.abs(t - v0) <= 2]
        row = float(np.median(clus))
        frac = len(clus) / len(t)
        spread = float(clus.max() - clus.min())
        e = spread + 2.0 + e_native
        cand_v = [k["yval"](row), k["ay"] + k["by"] * row]
        lo = min(k["yval"](row + e), k["ay"] + k["by"] * (row + e))
        hi = max(k["yval"](row - e), k["ay"] + k["by"] * (row - e))
        out.append({"x": x, "y": cand_v[0], "lo": float(lo), "hi": float(hi),
                    "px": [colc, row], "px_lo": row - e, "px_hi": row + e,
                    "note": f"bin {i + 1}/{nb}, cols {a:.0f}-{b:.0f} (bin width {w:.1f} px, separators off the "
                            f"equal-bin grid by at most {sepdev:.1f} px); top row shared by {100 * frac:.0f}% of "
                            f"{len(t)} columns, spread {spread:.0f} px; native pixel "
                            f"{k['native']:.1f} px; y piecewise between ticks {cand_v[0]:.4f}, straight-line fit "
                            f"{cand_v[1]:.4f} (misfit {k['my']:.1f} px), interval covers both"})
    return out


def read_box(img, xlabels, ylabels):
    k = calibrate(img, xlabels, ylabels)
    c = k["c"]
    d = k["d"]
    rgb = img[..., :3].astype(int)
    R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    r0, r1 = k["top"][-1] + 3, k["mid"][0] - 3
    c0, c1 = k["yc"][-1] + 3, k["rc"][0] - 3
    h = r1 - r0
    blue = ((R < 100) & (B > 140) & (B - R > 60))[r0:r1, c0:c1].sum(0)
    green = ((G > R + 30) & (G > B))[r0:r1, c0:c1].sum(0)
    darkc = d[r0:r1, c0:c1].sum(0)

    def lines(prof, thr):
        return [(c0 + float(np.mean(g)), len(g)) for g in c.groups(np.flatnonzero(prof > thr), gap=2)]

    bl = sorted(lines(blue, 0.3 * h), key=lambda t: t[0])
    gl = lines(green, 0.3 * h)
    caps = lines(darkc, 0.15 * h)
    if len(gl) != 1 or not bl or not caps:
        raise ValueError(f"box: blue {bl}, green {gl}, caps {caps}")
    hid = " (hidden under the median line, drawn over it: read at the median line)"
    lb, lb_note = (bl[0], "left box edge") if len(bl) >= 2 or bl[0][0] < gl[0][0] else (gl[0], "left box edge" + hid)
    rb, rb_note = (bl[-1], "right box edge") if len(bl) >= 2 or bl[0][0] > gl[0][0] else (gl[0], "right box edge" + hid)
    lc, lc_note = (caps[0], "left whisker cap (data minimum)")
    rc_, rc_note = (caps[-1], "right whisker cap (data maximum)")
    if len(caps) == 1:
        if caps[0][0] > gl[0][0]:
            lc, lc_note = gl[0], "left whisker cap (data minimum)" + hid
        else:
            rc_, rc_note = gl[0], "right whisker cap (data maximum)" + hid
    picks = [(0, lc, lc_note), (25, lb, lb_note), (50, gl[0], "median line"), (75, rb, rb_note),
             (100, rc_, rc_note)]
    mid_row = (r0 + r1) / 2.0
    out = []
    for pct, (col, wid), what in picks:
        e = wid / 2.0 + 1.0 + k["mx"] + k["native"] / 2.0
        out.append({"x": float(pct), "y": float(k["ax"] + k["bx"] * col),
                    "lo": float(k["ax"] + k["bx"] * (col - e)), "hi": float(k["ax"] + k["bx"] * (col + e)),
                    "px": [col, mid_row],
                    "note": f"{what}, {wid} px wide; x misfit {k['mx']:.1f} px; native pixel {k['native']:.1f} px"})
    return out

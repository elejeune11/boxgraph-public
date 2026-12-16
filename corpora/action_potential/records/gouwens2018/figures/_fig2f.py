"""Fig. 2f (page 4, 1200 dpi): average error (log axis) against generation. Shared code for five readings:

- "median": the thick black line (median over all models of the best model's average error);
- "q1" / "q3": the lower / upper edge of the grey band (the interquartile range);
- "purple": the stage-1 trajectory of the example cell (lavender line);
- "red": the stage-2 trajectory of the example cell (red line).

Calibration, from the image only:
- y (log10): the light-grey horizontal grid lines labelled 10^2, 10^1, 10^0 (rows where most of the
  width is light grey) and the black x axis labelled 10^-1 (the row with the most dark ink); a straight
  line log10(error) = a*row + b is fitted through the four and its largest misfit (in rows) is added to
  every interval;
- x: the centres of the six tick labels 0 ... 1000 (dark glyph groups below the axis, columns grouped
  with gaps up to 60 px); a straight line through the six, largest misfit added.
Lines: the black line is the dark pixels (max channel < 90) between the 10^1.4 row and the axis; the
value is the centre of the dark run in the column, its interval the run's extent plus the misfit.
The band is the run of non-white pixels (any channel < 230) in the column that contains the black line;
its edges +-2 px. Coloured lines by hue: red r>150, g,b<80; lavender r,g,b in a narrow band with
b > g + 20 and r > g + 5.
"""
import numpy as np


def _groups(idx, gap):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= gap:
            out[-1].append(int(i))
        else:
            out.append([int(i)])
    return out


def _runs(col):
    idx = np.nonzero(col)[0]
    return [(g[0], g[-1]) for g in _groups(idx, 1)] if len(idx) else []


def calibrate(image):
    rgb = image[..., :3].astype(int)
    H, W = rgb.shape[:2]
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    dark = mx < 90
    grey = (mn > 180) & (mx < 225) & (mx - mn < 12)
    # axis: the dark row with most ink
    rs = dark.sum(axis=1)
    axis_row = float(np.mean([r for r in np.nonzero(rs > 0.8 * rs.max())[0] if abs(r - rs.argmax()) < 20]))
    gs = grey[:, W // 3:].sum(axis=1)
    cand = [r for r in np.nonzero(gs > 0.5 * (W - W // 3))[0] if r < axis_row - 30]
    grid = sorted(float(np.mean(g)) for g in _groups(cand, 2))
    # the three grid lines: 10^2 (top), 10^1, 10^0
    grid = grid[:3]
    rows = grid + [axis_row]
    vals = [2.0, 1.0, 0.0, -1.0]
    fy = np.polyfit(rows, vals, 1)
    ymis = float(np.max(np.abs(np.polyval(fy, rows) - vals)) / abs(fy[0]))  # in rows
    # x labels
    axis_start = max(_runs(dark[int(round(axis_row))]), key=lambda t: t[1] - t[0])[0]  # left end of the axis line
    below = dark[int(axis_row) + 25:, axis_start - 40:]
    cols = np.nonzero(below.any(axis=0))[0] + axis_start - 40
    labs = [(g[0] + g[-1]) / 2.0 for g in _groups(cols, 60)]
    xv = [0.0, 200.0, 400.0, 600.0, 800.0, 1000.0]
    if len(labs) != 6:
        raise ValueError(f"expected 6 x labels, found {len(labs)}")
    fx = np.polyfit(labs, xv, 1)
    xmis = float(np.max(np.abs(np.polyval(fx, labs) - xv)))
    return dict(grid_rows=grid, fy=fy, ymis=ymis, fx=fx, xmis=xmis, axis_row=axis_row, top=float(np.polyval(np.polyfit(vals, rows, 1), 1.4)))


def read(image, at, which):
    c = calibrate(image)
    rgb = image[..., :3].astype(int)
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    r_, g_, b_ = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    dark = mx < 90
    nonwhite = mn < 230
    red = (r_ > 150) & (g_ < 80) & (b_ < 80)
    lav = (b_ > g_ + 20) & (r_ > g_ + 5) & (mn > 120) & (mx < 240)
    top, bot = int(c["top"]), int(c["axis_row"]) - 12
    inv = np.polyfit(np.polyval(c["fx"], [0, 1]), [0, 1], 1)
    lin = lambda row: float(10 ** np.polyval(c["fy"], row))
    out = []
    for a in at:
        x = float(a)
        col = int(round(np.polyval(inv, x)))
        mask = {"median": dark, "q1": dark, "q3": dark, "red": red, "purple": lav}[which]
        seg = mask[top:bot, col]
        runs = [(s + top, e + top) for s, e in _runs(seg) if e - s >= 3]
        if not runs:
            out.append({"x": x, "y": None, "note": f"no {which} line in column {col}"})
            continue
        s, e = max(runs, key=lambda t: t[1] - t[0])
        if which in ("median", "red", "purple"):
            row = (s + e) / 2.0
            lo_row, hi_row = s - c["ymis"], e + c["ymis"]
            note = f"{which} line, run rows {s}-{e}"
            if which == "median" and e - s < 18 and red[max(s - 6, 0):s, col].any():
                # the red line is drawn over the top of the black line: the black line (about 21 px
                # thick elsewhere) is centred about 10 px above its visible lower edge
                row = e - 10.0
                lo_row, hi_row = e - 21 - c["ymis"], e + c["ymis"]
                note = f"median line partly under the red line; lower edge row {e}"
        else:
            nw = _runs(nonwhite[top:bot, col])
            mid = (s + e) / 2.0 - top
            band = [t for t in nw if t[0] <= mid <= t[1]]
            if not band:
                out.append({"x": x, "y": None, "note": "band not found"})
                continue
            bs, be = band[0][0] + top, band[0][1] + top
            edge = bs if which == "q3" else be
            if (which == "q3" and abs(bs - s) < 3) or (which == "q1" and abs(be - e) < 3):
                out.append({"x": x, "y": None, "note": "band edge hidden by the black line"})
                continue
            row = float(edge)
            lo_row, hi_row = row - 2 - c["ymis"], row + 2 + c["ymis"]
            note = f"band rows {bs}-{be}"
            # the edge may be a grid line or a coloured line lying on the band: then the true edge is
            # somewhere under that line, and the interval covers the line's whole thickness
            step = 1 if which == "q3" else -1
            r0 = edge
            cover = None
            for gr in c["grid_rows"]:
                if abs(r0 - gr) <= 6:
                    cover = (gr - 6, gr + 6, "a grid line")
            for m, nm in ((lav, "the purple line"), (red, "the red line")):
                k = int(r0) - step * 2
                if m[k - 3:k + 4, col].any():
                    rr = [t for t in _runs(m[:, col]) if t[0] - 4 <= k <= t[1] + 4]
                    if rr:
                        cover = (rr[0][0], rr[0][1], nm)
            if cover:
                row = (cover[0] + cover[1]) / 2.0
                lo_row, hi_row = cover[0] - 2 - c["ymis"], cover[1] + 2 + c["ymis"]
                note += f"; edge under {cover[2]} (rows {cover[0]}-{cover[1]})"
        y = lin(row)
        out.append({"x": x, "y": y, "lo": lin(hi_row), "hi": lin(lo_row), "px": [col, row],
                    "px_lo": lo_row, "px_hi": hi_row,
                    "note": note + f"; x misfit {c['xmis']:.2f} gen, y misfit {c['ymis']:.1f} px"})
    return out

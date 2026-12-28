"""Second, independent reading of Fig. 1(C), left inset: the red curve ('Syst. Size').

The inset has no tick marks of its own except one at the middle of its top edge;
its labels sit at the corners of the box: 40 and 60 under the left and right edges,
0 and 5E-8 beside the bottom and top edges. The axes are therefore calibrated on the
centre lines of the box edges, and the top tick (taken as 50 ms) checks the x axis.

The red curve is a thick stroke drawn under a thinner black one ('Exact'). Red shows
on both sides of the black almost everywhere, so the curve is read as the middle of
the red stroke: the midpoint between its upper and its lower edge in the column.
Where one edge is hidden by the black, the other edge and the stroke's vertical
thickness in the nearest columns that show both edges are used, with a wider interval.
"""
import numpy as np

X_LEFT, X_RIGHT, X_TICK = 40.0, 60.0, 50.0     # labels under the box corners; the top tick
Y_BOTTOM, Y_TOP = 0.0, 5e-8                    # labels beside the box corners


def _masks(image):
    a = np.asarray(image)[..., :3].astype(int)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    red = (R > 110) & (R - G > 55) & (G < 141) & (R - B > 40)
    dark = (R < 90) & (G < 90) & (B < 90) & ~red
    blue = (B > 130) & (R < 110) & (G < 120)
    return red, dark, blue


def _runs(idx):
    """Consecutive runs of sorted integers as (first, last)."""
    if len(idx) == 0:
        return []
    cuts = np.where(np.diff(idx) > 1)[0]
    starts = np.r_[idx[0], idx[cuts + 1]]
    ends = np.r_[idx[cuts], idx[-1]]
    return list(zip(starts.tolist(), ends.tolist()))


def _calibrate(red, dark, blue):
    h, w = dark.shape
    # top edge of the box: the long dark rows
    rows = np.where(dark.sum(1) > 0.6 * w)[0]
    top0, top1 = _runs(rows)[0]
    thick = top1 - top0 + 1
    y_top = 0.5 * (top0 + top1)
    # left and right edges: the tall dark columns
    cols = np.where(dark.sum(0) > 0.5 * h)[0]
    cr = _runs(cols)
    (l0, l1), (r0, r1) = cr[0], cr[-1]
    x_left, x_right = 0.5 * (l0 + l1), 0.5 * (r0 + r1)
    # the tick hanging from the top edge
    t = np.where(dark[top1 + 4, l1 + 20:r0 - 20])[0] + l1 + 20
    x_tick = 0.5 * (t.min() + t.max()) if len(t) else None
    # bottom edge: mostly hidden under the blue curve; its lower border shows just
    # below the blue where the blue rises. Take the lowest dark row that lies
    # directly under blue, inside the box.
    best = None
    for c in range(l1 + 40, r0 - 40):
        b = np.where(blue[:, c])[0]
        if len(b) == 0:
            continue
        bb = b.max()
        d = np.where(dark[bb + 1:bb + 9, c])[0]
        if len(d) and d[0] <= 2:
            run_end = bb + 1 + _runs(d)[0][1]
            best = run_end if best is None else max(best, run_end)
    bottom1 = best
    y_bottom = bottom1 - 0.5 * (thick - 1)
    # check: the right edge line must end within a few rows of that border
    rc = int(round(x_right))
    d = np.where(dark[:, rc])[0]
    ends_near = [e for (s, e) in _runs(d) if abs(e - bottom1) <= 6]
    y_misfit = abs(ends_near[0] - bottom1) if ends_near else float("nan")
    return dict(x_left=x_left, x_right=x_right, x_tick=x_tick, y_top=y_top, y_bottom=y_bottom,
                thick=thick, l1=l1, r0=r0, top1=top1, bottom1=bottom1, y_misfit=y_misfit)


def _band(red, dark, c, cal):
    """Upper and lower edge of the red stroke in column c, and whether each is seen."""
    lo_row, hi_row = cal["top1"] + 14, int(cal["y_bottom"]) - cal["thick"]
    r = np.where(red[lo_row:hi_row, c])[0] + lo_row
    if len(r) == 0:
        return None
    both = np.where((red | dark)[lo_row:hi_row, c])[0] + lo_row
    # the cluster of red-or-black rows that holds the most red
    best = None
    for s, e in _runs(both):
        n = int(((r >= s) & (r <= e)).sum())
        if best is None or n > best[0]:
            best = (n, s, e)
    _, s, e = best
    rr = r[(r >= s) & (r <= e)]
    top, bot = int(rr.min()), int(rr.max())
    top_seen = top - s <= 1 and bool(red[top:top + 4, c].all())
    bot_seen = e - bot <= 1 and bool(red[bot - 3:bot + 1, c].all())
    return top, bot, top_seen, bot_seen


def read(image, at):
    red, dark, blue = _masks(image)
    cal = _calibrate(red, dark, blue)
    xl, xr = cal["x_left"], cal["x_right"]
    px_per_x = (xr - xl) / (X_RIGHT - X_LEFT)
    x_tick_misfit = abs(cal["x_tick"] - (xl + (X_TICK - X_LEFT) * px_per_x)) if cal["x_tick"] is not None else float("nan")
    y_per_px = (Y_TOP - Y_BOTTOM) / (cal["y_bottom"] - cal["y_top"])

    def to_y(row):
        return Y_BOTTOM + (cal["y_bottom"] - row) * y_per_px

    # the stroke in every column of the box, for centres, thickness and slope
    cols = np.arange(cal["l1"] + 6, cal["r0"] - 5)
    centre = np.full(len(cols), np.nan)
    thickv = np.full(len(cols), np.nan)
    edges = {}
    for i, c in enumerate(cols):
        b = _band(red, dark, int(c), cal)
        if b is None:
            continue
        edges[int(c)] = b
        top, bot, ts, bs = b
        if ts and bs:
            centre[i] = 0.5 * (top + bot)
            thickv[i] = bot - top + 1
    ok = np.where(~np.isnan(centre))[0]
    for i, c in enumerate(cols):
        if not np.isnan(centre[i]) or int(c) not in edges:
            continue
        top, bot, ts, bs = edges[int(c)]
        if not (ts or bs) or len(ok) == 0:
            continue
        j = ok[np.argmin(np.abs(ok - i))]
        centre[i] = top + 0.5 * (thickv[j] - 1) if ts else bot - 0.5 * (thickv[j] - 1)

    out = []
    for x in at:
        cx = xl + (x - X_LEFT) * px_per_x
        c = int(round(cx))
        i = c - int(cols[0])
        if i < 0 or i >= len(cols) or np.isnan(centre[i]):
            out.append({"x": x, "y": None, "note": "no red stroke with a visible edge in this column"})
            continue
        top, bot, ts, bs = edges[c]
        row = float(centre[i])
        # how much the centre moves over the x uncertainty (tick misfit + 2 px)
        dx = int(np.ceil(x_tick_misfit + 2))
        near = centre[max(0, i - dx):i + dx + 1]
        near = near[~np.isnan(near)]
        slope_term = float(near.max() - near.min()) / 2 if len(near) else 0.0
        edge_term = 3.0 if (ts and bs) else 10.0       # px: two antialiased edges; or a borrowed thickness
        cal_term = 3.0 + (0.0 if np.isnan(cal["y_misfit"]) else cal["y_misfit"])   # px: where the hidden bottom edge lies
        half = float(np.sqrt(edge_term ** 2 + slope_term ** 2 + cal_term ** 2))
        note = ("middle of the red stroke, both edges seen" if (ts and bs) else
                "one edge of the red stroke hidden by the black; thickness taken from the nearest column showing both")
        note += f"; x tick misfit {x_tick_misfit:.2f} px, y bottom-edge check {cal['y_misfit']:.0f} px"
        out.append({"x": x, "y": to_y(row), "lo": to_y(row + half), "hi": to_y(row - half),
                    "px": [c, int(round(row))],
                    "px_lo": int(round(row - half)), "px_hi": int(round(row + half)),
                    "note": note})
    return out

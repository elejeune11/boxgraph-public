"""Fig. 3B, Left (page 3, 1200 dpi): shared reading code for the slow-DIC curves gs(V), one curve per call.

The two panels (Top: gA family, Bottom: gCa family) are drawn the same way, without tick marks. Their only
marks are the labels -70 and -45 under the V axis, the dashed vertical line labelled Vth, the labels 8 (Top)
or 3 (Bottom), 0 and -6 beside the gs axis, and a dotted horizontal line at the level of the label 0.

Calibration, all from the image:
- the axes are the column (y axis) and the row (x axis) with the most dark ink;
- x: two readings of the scale are possible and the interval covers both: (a) the y axis column is -70 mV
  and the dashed Vth line is -50 mV (the threshold the Methods give for these plots); (b) the centres of the
  labels "-70" and "-45" sit at -70 and -45 mV. The value is read at the mean of the two columns, and the
  change of the curve between them is added to the interval;
- y: 0 is the centre of the dotted horizontal line (the label 0 is centred on it). For -6 two readings are
  possible: the x axis line, or the centre of the label "-6"; the interval covers both. The top label (8 or
  3) is not used: it is reported as a check (misfit printed in the note), because in the Bottom panel it
  sits far from where -6 and 0 put 3 (see figures.md).
The curve: the pixels within a colour distance `tol` of the curve's colour (or of that colour darkened by
the grey shading right of Vth), in the column of the requested V; the run nearest to the expected curve
(the only run of that colour in the column) is taken, and its centre is the value. At V = Vth (-50 mV)
the run is the filled dot, whose centre is the value. Interval: half the run's height (capped at the line's
half width plus 3 px) plus the x and y calibration spreads; a run touching the dotted zero line gets
6 px more.
"""
import numpy as np


def _groups(idx, gap=2):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= gap:
            out[-1].append(int(i))
        else:
            out.append([int(i)])
    return out


def _label_centres(dark, r0, r1, c0, c1, axis, gap):
    sub = dark[r0:r1, c0:c1]
    idx = np.nonzero(sub.any(axis=1 if axis == "rows" else 0))[0] + (r0 if axis == "rows" else c0)
    return [(g[0] + g[-1]) / 2.0 for g in _groups(idx, gap) if len(g) > 10]


def _label_runs(dark, r0, r1, c0, c1):
    idx = np.nonzero(dark[r0:r1, c0:c1].any(axis=1))[0] + r0
    return [((g[0] + g[-1]) / 2.0, g[-1] - g[0] + 1) for g in _groups(idx, 3)]


def calibrate(image):
    rgb = image[..., :3].astype(int)
    dark = rgb.max(axis=2) < 90
    H, W = dark.shape
    rs, cs = dark.sum(axis=1), dark.sum(axis=0)
    xa_rows = np.nonzero(rs > 0.5 * rs.max())[0]
    x_axis = float(np.mean([r for r in xa_rows if abs(r - rs.argmax()) < 15]))
    ya_cols = np.nonzero(cs > 0.5 * cs.max())[0]
    y_axis = float(np.mean([c for c in ya_cols if abs(c - cs.argmax()) < 15]))
    # dashed Vth line: grey (not saturated, mid-dark) column right of the curves' middle
    grey = (np.abs(rgb[..., 0] - rgb[..., 2]) < 12) & (rgb.max(axis=2) > 40) & (rgb.max(axis=2) < 130)
    gc = grey[: int(x_axis) - 10, int(y_axis) + 50:].sum(axis=0)
    vcols = np.nonzero(gc > 0.5 * gc.max())[0] + int(y_axis) + 50
    vth = float(np.mean(vcols[np.abs(vcols - vcols[gc[vcols - int(y_axis) - 50].argmax()]) < 15]))
    # dotted zero line: grey row between the y axis and Vth
    gr = grey[:, int(y_axis) + 20: int(vth) - 20].sum(axis=1)
    zrows = np.nonzero(gr > 0.5 * gr.max())[0]
    zero = float(np.mean(zrows[np.abs(zrows - gr.argmax()) < 10]))
    # labels: y labels left of the y axis, x labels below the x axis
    # (digit glyphs are about 72 px tall; shorter runs are the arrow head of the y axis)
    ylab = [c for c, n in _label_runs(dark, 0, H, 20, int(y_axis) - 25) if n > 50]
    xlab = _label_centres(dark, int(x_axis) + 30, min(H, int(x_axis) + 130), 0, W, "cols", 20)
    lab_zero = min(ylab, key=lambda c: abs(c - zero))
    lab_m6 = min(ylab, key=lambda c: abs(c - x_axis))
    lab_top = min(c for c in ylab if c < lab_zero)
    lab_m70, lab_m45 = xlab[0], xlab[-1]
    # x scale: (a) axis = -70, Vth = -50; (b) labels -70 and -45
    xa = np.polyfit([y_axis, vth], [-70.0, -50.0], 1)
    xb = np.polyfit([lab_m70, lab_m45], [-70.0, -45.0], 1)
    # y scale: 0 at the dotted line, -6 at the axis line (a) or at the label centre (b)
    ya = np.polyfit([zero, x_axis], [0.0, -6.0], 1)
    yb = np.polyfit([zero, lab_m6], [0.0, -6.0], 1)
    return {"xa": xa, "xb": xb, "ya": ya, "yb": yb, "zero": zero, "x_axis": x_axis, "lab_top": lab_top,
            "desc": (f"y axis col {y_axis:.0f}, Vth col {vth:.0f}, labels -70/-45 at cols {lab_m70:.0f}/{lab_m45:.0f}; "
                     f"zero line row {zero:.1f} (label 0 at {lab_zero:.0f}), x axis row {x_axis:.0f}, label -6 at "
                     f"{lab_m6:.0f}; top label at row {lab_top:.0f} reads {np.polyval(ya, lab_top):.2f} or "
                     f"{np.polyval(yb, lab_top):.2f}")}


def _col_of(V, fit):
    return (V - fit[1]) / fit[0]


def _run(rgb, col, colour, tol, near=None):
    c = rgb[:, int(round(col)) - 1:int(round(col)) + 2, :].mean(axis=1)
    target = np.array(colour, float)
    d = np.minimum(np.linalg.norm(c - target, axis=1), np.linalg.norm(c - 0.9 * target, axis=1))
    runs = [g for g in _groups(np.nonzero(d < tol)[0], 2) if len(g) >= 6]
    if not runs:
        return None
    if near is not None:
        runs.sort(key=lambda g: abs((g[0] + g[-1]) / 2 - near))
    else:
        runs.sort(key=lambda g: -len(g))
    return runs[0][0], runs[0][-1]


def read_curve(image, at, colour, tol=30.0):
    rgb = image[..., :3].astype(float)
    cal = calibrate(image)
    res = []
    for V in at:
        ca, cb = _col_of(V, cal["xa"]), _col_of(V, cal["xb"])
        col = (ca + cb) / 2.0
        r = _run(rgb, col, colour, tol)
        if r is None:
            res.append({"x": V, "y": None, "note": f"no run of colour {colour} at column {col:.0f}"})
            continue
        a, b = r
        row = (a + b) / 2.0
        half = min((b - a + 1) / 2.0, 14.0) + 3.0
        # touching the dotted zero line
        if min(abs(a - cal["zero"]), abs(b - cal["zero"])) < 8:
            half += 6.0
        rows = []
        for cc in (ca, cb):
            rr = _run(rgb, cc, colour, tol, near=row)
            rows.append((rr[0] + rr[1]) / 2.0 if rr else row)
        ys = [float(np.polyval(f, rr)) for f in (cal["ya"], cal["yb"]) for rr in rows]
        yc = [float(np.polyval(f, row)) for f in (cal["ya"], cal["yb"])]
        y = float(np.mean(yc))
        per_px = max(abs(cal["ya"][0]), abs(cal["yb"][0]))
        lo = min(ys + yc) - half * per_px
        hi = max(ys + yc) + half * per_px
        res.append({"x": V, "y": y, "lo": lo, "hi": hi, "px": [float(col), float(row)],
                    "px_lo": float(row - half), "px_hi": float(row + half),
                    "note": f"run rows {a}-{b} at col {col:.0f}; {cal['desc']}"})
    return res

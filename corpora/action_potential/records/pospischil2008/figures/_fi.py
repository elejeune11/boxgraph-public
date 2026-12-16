"""Shared reading code for the frequency-current panels of pospischil2008 (Figs. 1b, 1d, 3b, 3d).

The panels are vector line plots: one polyline per interspike interval (1st, 2nd, ... 10th), with a
vertex at each injected current 0.2, 0.3, ... 0.8 nA (0.4 ... 0.8 nA in Fig. 3b).

Axes. boxgraph.digitize.find_axes gives the axis lines and every tick-like mark along them. The
caller gives the value at each axis line (the x origin is the y axis column, the y origin the x axis
row) and the step between labelled ticks. Each candidate mark is assigned the nearest multiple of
that step, using the median spacing of the evenly spaced marks; a mark more than 4 px from its
multiple, or whose value is not one of the printed labels, is dropped (curves touching an axis make
such marks). value = a + b * pixel is then fitted by least squares over the axis line and the kept
ticks; the misfit is the largest residual in pixels.

Curves. A curve is the set of pixels within a colour distance of the caller's colour (sampled from
the curve itself, the most common pixel colour of that line). At each x the columns within 3 px of
x are taken, and the rows of curve pixels there are grouped into runs. The run nearest the previous
reading is the curve (see Curve choice below); the value is the run's centre. Its 95% interval is the run
itself (the full drawn line width, which also covers the shift of the centre at a polyline vertex)
widened on each side by the calibration misfit and 1 px. A run much thinner than the line width
means the curve is mostly hidden under another; the interval is then widened by a full line width
on each side and the note says so. No pixel: the curve is hidden, y is None.

Bundle. Where all curves overlap (Fig. 3d), `read_bundle` takes every ink pixel (any non-white
pixel off the axis lines) in the columns within 3 px of x and reports the centre of the whole
stack with the stack's extent as the interval: the curve asked for lies somewhere inside it.
Runs of at most 5 px (the horizontal y tick marks) and the bottom 6% of the plot (where the x tick
marks rise) are ignored; no value there is below 40 Hz in Fig. 3d.

Curve choice. Among the runs of the curve's colour, those at least 0.6 line widths thick are full
crossings of the line; the thickest (or, from the second x on, the one nearest the previous
reading) is taken. Thinner runs are antialiasing of other curves or the edge of a hidden curve.
"""
import numpy as np
from boxgraph import digitize as D


def _fit(axis_pos, axis_val, cands, labels, step, sign):
    regular = D.regular_ticks(sorted(cands))
    spacing = float(np.median(np.diff(regular))) if len(regular) >= 2 else None
    pts = [(axis_pos, axis_val)]
    for p in cands:
        k = sign * (p - axis_pos) / spacing
        kr = round(k)
        v = round(axis_val + kr * step, 6)
        if kr == 0 or abs(k - kr) * spacing > 4.0:
            continue
        if not any(abs(v - lab) < 1e-9 for lab in labels):
            continue
        pts.append((p, v))
    P = np.array([q[0] for q in pts])
    V = np.array([q[1] for q in pts])
    b, a = np.polyfit(P, V, 1)
    resid_px = np.abs((V - a) / b - P)
    return a, b, float(resid_px.max()), pts


def calibrate(image, x_axis_val, x_step, x_labels, y_axis_val, y_step, y_labels):
    f = D.find_axes(image)
    xa, xb, xmis, xpts = _fit(f.y_axis_col, x_axis_val, f.x_candidates, x_labels, x_step, +1)
    ya, yb, ymis, ypts = _fit(f.x_axis_row, y_axis_val, f.y_candidates, y_labels, y_step, -1)
    return {"xa": xa, "xb": xb, "xmis": xmis, "ya": ya, "yb": yb, "ymis": ymis, "found": f,
            "xpts": xpts, "ypts": ypts}


def _runs(rows):
    rows = sorted(set(int(r) for r in rows))
    out, cur = [], []
    for r in rows:
        if cur and r > cur[-1] + 2:
            out.append((cur[0], cur[-1]))
            cur = []
        cur.append(r)
    if cur:
        out.append((cur[0], cur[-1]))
    return out


def _cal_note(cal):
    return (f"x from {len(cal['xpts'])} marks (misfit {cal['xmis']:.1f} px), "
            f"y from {len(cal['ypts'])} marks (misfit {cal['ymis']:.1f} px)")


def read_curve(image, at, color, tol, x_labels, x_step, x_axis_val, y_labels, y_step, y_axis_val=0.0):
    cal = calibrate(image, x_axis_val, x_step, x_labels, y_axis_val, y_step, y_labels)
    f = cal["found"]
    img = image[..., :3].astype(float)
    mask = np.linalg.norm(img - np.array(color, float), axis=2) <= tol
    c0, r0, c1, r1 = f.box
    # nominal line width: the commonest vertical run length of the curve's pixels
    widths = []
    for c in range(int(c0) + 5, int(c1) - 5, 7):
        for a, b in _runs(np.nonzero(mask[:, c])[0]):
            widths.append(b - a + 1)
    width = float(np.median(widths)) if widths else 10.0
    out, prev = [], None
    for x in at:
        x = float(x)
        col = (x - cal["xa"]) / cal["xb"]
        lo_c, hi_c = int(round(col)) - 3, int(round(col)) + 3
        lo_c, hi_c = max(lo_c, int(c0) - 2), min(hi_c, image.shape[1] - 1)
        rows = np.nonzero(mask[:, lo_c:hi_c + 1].any(axis=1))[0]
        rows = rows[(rows >= r0 - 20) & (rows <= f.x_axis_row + width)]
        runs = _runs(rows)
        if not runs:
            out.append({"x": x, "y": None, "px": [col, f.x_axis_row],
                        "note": "no pixel of this colour here: the curve is hidden under other curves"})
            continue
        full = [r for r in runs if r[1] - r[0] + 1 >= 0.6 * width]
        if not full or prev is None:
            run = max(full or runs, key=lambda r: r[1] - r[0])
        else:
            run = min(full, key=lambda r: abs((r[0] + r[1]) / 2 - prev))
        a, b = run
        centre = (a + b) / 2.0
        thick = b - a + 1
        note = f"line run {thick} px (line width {width:.0f} px); " + _cal_note(cal)
        top, bot = a - cal["ymis"] - 1.0, b + cal["ymis"] + 1.0
        if thick < 0.6 * width:
            top, bot = top - width, bot + width
            note = "partly hidden under other curves, interval widened by a line width; " + note
        if len(runs) > 1:
            note += (f"; {len(runs)} runs of this colour, the full-width one (nearest the previous point "
                     "if several) taken")
        y = cal["ya"] + cal["yb"] * centre
        yhi = cal["ya"] + cal["yb"] * top
        ylo = cal["ya"] + cal["yb"] * bot
        prev = centre
        out.append({"x": x, "y": float(y), "lo": float(min(ylo, yhi)), "hi": float(max(ylo, yhi)),
                    "px": [float(col), float(centre)], "px_lo": float(top), "px_hi": float(bot), "note": note})
    return out


def read_bundle(image, at, x_labels, x_step, x_axis_val, y_labels, y_step, y_axis_val=0.0):
    cal = calibrate(image, x_axis_val, x_step, x_labels, y_axis_val, y_step, y_labels)
    f = cal["found"]
    gray = image[..., :3].astype(float).sum(axis=2)
    ink = gray < 600
    xr = int(round(f.x_axis_row))
    ink[xr - 6:xr + 7, :] = False  # the x axis line
    c0, r0, c1, r1 = f.box
    out = []
    for x in at:
        x = float(x)
        col = (x - cal["xa"]) / cal["xb"]
        lo_c, hi_c = max(int(round(col)) - 3, int(c0) + 2), min(int(round(col)) + 3, image.shape[1] - 1)
        rows = np.nonzero(ink[:, lo_c:hi_c + 1].any(axis=1))[0]
        tick_zone = xr - 0.06 * (xr - r0)  # the x tick marks rise about 5% of the plot height
        # the stack may rise above the top tick (Fig. 3d at 0.8 nA reaches ~102 Hz): look 60 px above the box
        rows = rows[(rows > r0 - 60) & (rows < tick_zone)]
        # y tick marks and stray antialiasing are thin horizontal strokes: runs of at most 5 px
        runs = [r for r in _runs(rows) if r[1] - r[0] + 1 > 5]
        if not runs:
            out.append({"x": x, "y": None, "px": [col, xr], "note": "no ink here"})
            continue
        a, b = runs[0][0], runs[-1][1]
        top, bot = a - cal["ymis"] - 1.0, b + cal["ymis"] + 1.0
        centre = (a + b) / 2.0
        y = cal["ya"] + cal["yb"] * centre
        out.append({"x": x, "y": float(y), "lo": float(cal["ya"] + cal["yb"] * bot),
                    "hi": float(cal["ya"] + cal["yb"] * top), "px": [float(col), float(centre)],
                    "px_lo": float(top), "px_hi": float(bot),
                    "note": f"stack of overlapping curves {b - a + 1} px tall in {len(runs)} run(s); " + _cal_note(cal)})
    return out

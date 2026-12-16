"""Fig. 6, Right (page 6, 1200 dpi): one FI curve of one row (black = control, blue and orange = after an
increase of one current), read at given applied currents. Shared code for the twelve curves.

Calibration, all from the image (no tick marks are drawn):
- x: the panel prints its two end labels (e.g. -20 and 0). Two readings are possible and the interval
  covers both: (a) the centres of the two labels; (b) the y axis line at the left value and the centre of
  the right label. The value is read at the mean of the two columns and the change of the curve between
  them is added to the interval;
- y: 0 is the x axis line and the top value the centre of the top label (140, 80, 100 or 70); a second
  reading puts 0 at the centre of the label 0; the interval covers both.
The curve: pixels of its colour (black: dark ink; blue and orange: within colour distance 60 of the line
colour, so the pale orange shading is excluded) in a 3-px column right of the y axis and above the axis
band; the topmost run is the curve. Interval: the run's half height (capped at 12 px) plus 3 px, and the
calibration spreads.
"""
import numpy as np

COLOURS = {"blue": (85, 180, 230), "orange": (240, 137, 0)}


def _groups(idx, gap=2):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= gap:
            out[-1].append(int(i))
        else:
            out.append([int(i)])
    return out


def calibrate(image, left_value, right_value, top_value, colour):
    rgb = image[..., :3].astype(int)
    H, W = rgb.shape[:2]
    dark = rgb.max(axis=2) < 90
    cs = dark.sum(axis=0)
    y_axis = float(np.mean([c for c in np.nonzero(cs > 0.5 * cs.max())[0] if abs(c - cs.argmax()) < 15]))
    rs = dark[:, int(y_axis) + 20:].sum(axis=1)
    axis_row = float(np.mean([r for r in np.nonzero(rs > 0.5 * rs.max())[0] if abs(r - rs.argmax()) < 15]))
    idx = np.nonzero(dark[:, 0:int(y_axis) - 15].any(axis=1))[0]
    labs = [(g[0] + g[-1]) / 2.0 for g in _groups(idx, 3) if g[-1] - g[0] > 50]
    lab_top = min(labs)
    lab0 = min(labs, key=lambda r: abs(r - axis_row))
    ya = np.polyfit([axis_row, lab_top], [0.0, top_value], 1)
    yb = np.polyfit([lab0, lab_top], [0.0, top_value], 1)
    cols = np.nonzero(dark[int(axis_row) + 40:min(H, int(axis_row) + 170), :].any(axis=0))[0]
    xl = [(g[0] + g[-1]) / 2.0 for g in _groups(cols, 30) if g[-1] - g[0] > 20]
    xa = np.polyfit([xl[0], xl[-1]], [left_value, right_value], 1)
    xb = np.polyfit([y_axis, xl[-1]], [left_value, right_value], 1)
    if colour == "black":
        mask = dark.copy()
    else:
        mask = np.linalg.norm(rgb - np.array(COLOURS[colour]), axis=2) < 60
    mask[int(axis_row) - 25:, :] = False
    mask[:, : int(y_axis) + 15] = False
    return {"xa": xa, "xb": xb, "ya": ya, "yb": yb, "mask": mask,
            "desc": (f"x: labels at cols {xl[0]:.0f}/{xl[-1]:.0f}, y axis col {y_axis:.0f}; y: axis row "
                     f"{axis_row:.0f}, label 0 at {lab0:.0f}, top label at {lab_top:.0f}")}


def _row(mask, col):
    c = int(round(col))
    m = mask[:, c - 1:c + 2].any(axis=1)
    runs = [g for g in _groups(np.nonzero(m)[0], 2) if len(g) >= 6]
    if not runs:
        return None
    g = min(runs, key=lambda g: g[0])
    return g[0], g[-1]


def read_curve(image, at, colour, left_value, right_value, top_value):
    cal = calibrate(image, left_value, right_value, top_value, colour)
    out = []
    for I in at:
        ca = (I - cal["xa"][1]) / cal["xa"][0]
        cb = (I - cal["xb"][1]) / cal["xb"][0]
        col = (ca + cb) / 2.0
        r = _row(cal["mask"], col)
        if r is None:
            out.append({"x": I, "y": None, "note": f"no {colour} curve at column {col:.0f}"})
            continue
        a, b = r
        row = (a + b) / 2.0
        half = min((b - a + 1) / 2.0, 12.0) + 3.0
        rows = [row]
        for cc in (ca, cb):
            rr = _row(cal["mask"], cc)
            if rr:
                rows.append((rr[0] + rr[1]) / 2.0)
        vals = [float(np.polyval(f, q)) for f in (cal["ya"], cal["yb"]) for q in (min(rows) - half, max(rows) + half)]
        y = float(np.polyval(cal["ya"], row) + np.polyval(cal["yb"], row)) / 2.0
        out.append({"x": I, "y": y, "lo": min(vals), "hi": max(vals), "px": [col, row],
                    "px_lo": min(rows) - half, "px_hi": max(rows) + half,
                    "note": f"run rows {a}-{b} at col {col:.0f}; {cal['desc']}"})
    return out

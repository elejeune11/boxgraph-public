"""Fig. 7B (page 7, 1200 dpi): the green w nullcline of one phase plane of the reduced model (Left, Middle,
Right), read at given membrane potentials. Shared code for the three panels.

Calibration, all from the image (no tick marks are drawn):
- x: the labels -100 and 60 under the axis (centre of each label's ink, the minus sign included). A
  second reading puts -100 at the y axis line; the value is read at the mean of the two columns and the
  change of the curve between them goes into the interval;
- y: 0 is the x axis line and 1 the centre of the label 1; a second reading puts 0 at the centre of the
  label 0; the interval covers both.
The curve: pixels within colour distance 40 of the green line colour in a 3-px column; the topmost run is
the main nullcline (the zoomed copies inside the grey insets lie below it at the chosen potentials).
Interval: the run's half height (capped at 12 px) plus 3 px, and the calibration spreads.
"""
import numpy as np

GREEN = (54, 179, 149)


def _groups(idx, gap=2):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= gap:
            out[-1].append(int(i))
        else:
            out.append([int(i)])
    return out


def calibrate(image):
    rgb = image[..., :3].astype(int)
    H, W = rgb.shape[:2]
    dark = rgb.max(axis=2) < 90
    rs, cs = dark.sum(axis=1), dark.sum(axis=0)
    x_axis = float(np.mean([r for r in np.nonzero(rs > 0.5 * rs.max())[0] if abs(r - rs.argmax()) < 15]))
    y_axis = float(np.mean([c for c in np.nonzero(cs > 0.5 * cs.max())[0] if abs(c - cs.argmax()) < 15]))
    idx = np.nonzero(dark[:, 0:int(y_axis) - 15].any(axis=1))[0]
    labs = [(g[0] + g[-1]) / 2.0 for g in _groups(idx, 3) if g[-1] - g[0] > 50]
    lab1 = min(labs)
    lab0 = min(labs, key=lambda r: abs(r - x_axis))
    ya = np.polyfit([x_axis, lab1], [0.0, 1.0], 1)
    yb = np.polyfit([lab0, lab1], [0.0, 1.0], 1)
    cols = np.nonzero(dark[int(x_axis) + 40:min(H, int(x_axis) + 150), :].any(axis=0))[0]
    xl = [(g[0] + g[-1]) / 2.0 for g in _groups(cols, 30) if g[-1] - g[0] > 20]
    xa = np.polyfit([xl[0], xl[-1]], [-100.0, 60.0], 1)
    xb = np.polyfit([y_axis, xl[-1]], [-100.0, 60.0], 1)
    green = np.linalg.norm(rgb - np.array(GREEN), axis=2) < 40
    return {"xa": xa, "xb": xb, "ya": ya, "yb": yb, "x_axis": x_axis, "green": green,
            "desc": (f"x: labels at cols {xl[0]:.0f}/{xl[-1]:.0f}, y axis col {y_axis:.0f}; y: axis row "
                     f"{x_axis:.0f}, label 0 at {lab0:.0f}, label 1 at {lab1:.0f}")}


def _row(green, col, x_axis):
    c = int(round(col))
    m = green[: int(x_axis) + 30, c - 1:c + 2].any(axis=1)
    runs = [g for g in _groups(np.nonzero(m)[0], 2) if len(g) >= 6]
    if not runs:
        return None
    g = min(runs, key=lambda g: g[0])
    return g[0], g[-1]


def read_curve(image, at):
    cal = calibrate(image)
    out = []
    for V in at:
        ca = (V - cal["xa"][1]) / cal["xa"][0]
        cb = (V - cal["xb"][1]) / cal["xb"][0]
        col = (ca + cb) / 2.0
        r = _row(cal["green"], col, cal["x_axis"])
        if r is None:
            out.append({"x": V, "y": None, "note": f"no green curve at column {col:.0f}"})
            continue
        a, b = r
        row = (a + b) / 2.0
        half = min((b - a + 1) / 2.0, 12.0) + 3.0
        rows = [row]
        for cc in (ca, cb):
            rr = _row(cal["green"], cc, cal["x_axis"])
            if rr:
                rows.append((rr[0] + rr[1]) / 2.0)
        vals = [float(np.polyval(f, q)) for f in (cal["ya"], cal["yb"]) for q in (min(rows) - half, max(rows) + half)]
        y = float(np.polyval(cal["ya"], row) + np.polyval(cal["yb"], row)) / 2.0
        out.append({"x": V, "y": y, "lo": min(vals), "hi": max(vals), "px": [col, row],
                    "px_lo": min(rows) - half, "px_hi": max(rows) + half,
                    "note": f"run rows {a}-{b} at col {col:.0f}; {cal['desc']}"})
    return out

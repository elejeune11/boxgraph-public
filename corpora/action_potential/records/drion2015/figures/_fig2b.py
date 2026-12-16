"""Fig. 2B (page 2, 1200 dpi): one IV curve of the main panel (Left: gA = 0, 90, 210; Right: gCa = 0, 0.4,
0.8), read at given membrane potentials. Shared code for the six curves.

Calibration, all from the image (no tick marks are drawn):
- y: 0 is the lower of the two dotted lines (the main panel's; the upper one belongs to the zoomed inset),
  80 and -80 the centres of the labels 80 and -80 left of the axis (digit glyphs 50-110 px tall); a
  straight line is fitted through the three and its largest misfit is added to every interval;
- x: the labels -80 and -30 under the axis are -80 and -30 mV; a second reading puts -80 at the y axis
  line; the value is read at the mean of the two columns and the change of the curve between them is
  added to the interval.
The curve: pixels within colour distance 45 of the curve colour in a 3-px column; the lowest run is taken
(the zoomed inset, drawn in the same colours, lies above the main curves at the potentials read).
Interval: the run's half height (capped at 12 px) plus 3 px, and the calibration spreads.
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


def calibrate(image, colour):
    rgb = image[..., :3].astype(int)
    H, W = rgb.shape[:2]
    mx = rgb.max(axis=2)
    dark = mx < 90
    rs, cs = dark.sum(axis=1), dark.sum(axis=0)
    x_axis = float(np.mean([r for r in np.nonzero(rs > 0.5 * rs.max())[0] if abs(r - rs.argmax()) < 15]))
    y_axis = float(np.mean([c for c in np.nonzero(cs > 0.5 * cs.max())[0] if abs(c - cs.argmax()) < 15]))
    brown = (rgb[..., 0] > rgb[..., 2] + 15) & (rgb[..., 0] - rgb[..., 2] < 60) & (mx < 170) & (mx > 60)
    br = brown[:, int(y_axis) + 20:].sum(axis=1)
    zr = [(g[0] + g[-1]) / 2.0 for g in _groups(np.nonzero(br > 0.3 * br.max())[0], 3)]
    zero = max(zr)
    idx = np.nonzero(dark[:, max(0, int(y_axis) - 200):int(y_axis) - 15].any(axis=1))[0]
    labs = [(g[0] + g[-1]) / 2.0 for g in _groups(idx, 3) if 50 < g[-1] - g[0] < 110]
    lab80, labm80 = min(labs), max(labs)
    rows_px, vals = [zero, lab80, labm80], [0.0, 80.0, -80.0]
    fy = np.polyfit(rows_px, vals, 1)
    ymis = float(np.max(np.abs(np.polyval(fy, rows_px) - vals)))
    cols = np.nonzero(dark[int(x_axis) + 40:min(H, int(x_axis) + 180), :].any(axis=0))[0]
    xl = [(g[0] + g[-1]) / 2.0 for g in _groups(cols, 30) if g[-1] - g[0] > 20]
    xa = np.polyfit([xl[0], xl[-1]], [-80.0, -30.0], 1)
    xb = np.polyfit([y_axis, xl[-1]], [-80.0, -30.0], 1)
    mask = np.linalg.norm(rgb - np.array(colour), axis=2) < 45
    mask[:, : int(y_axis) + 15] = False
    mask[int(x_axis) - 10:, :] = False
    return {"xa": xa, "xb": xb, "fy": fy, "ymis": ymis, "mask": mask,
            "desc": (f"x: labels at cols {xl[0]:.0f}/{xl[-1]:.0f}, y axis col {y_axis:.0f}; y: zero line row "
                     f"{zero:.1f}, labels 80/-80 at rows {lab80:.0f}/{labm80:.0f} (misfit {ymis:.2f})")}


def _row(mask, col):
    c = int(round(col))
    m = mask[:, c - 1:c + 2].any(axis=1)
    runs = [g for g in _groups(np.nonzero(m)[0], 2) if len(g) >= 6]
    if not runs:
        return None
    g = max(runs, key=lambda g: g[-1])
    return g[0], g[-1]


def read_curve(image, at, colour):
    cal = calibrate(image, colour)
    out = []
    for V in at:
        ca = (V - cal["xa"][1]) / cal["xa"][0]
        cb = (V - cal["xb"][1]) / cal["xb"][0]
        col = (ca + cb) / 2.0
        r = _row(cal["mask"], col)
        if r is None:
            out.append({"x": V, "y": None, "note": f"no curve at column {col:.0f}"})
            continue
        a, b = r
        row = (a + b) / 2.0
        half = min((b - a + 1) / 2.0, 12.0) + 3.0
        rows = [row]
        for cc in (ca, cb):
            rr = _row(cal["mask"], cc)
            if rr:
                rows.append((rr[0] + rr[1]) / 2.0)
        vals = [float(np.polyval(cal["fy"], q)) for q in (min(rows) - half, max(rows) + half)]
        y = float(np.polyval(cal["fy"], row))
        out.append({"x": V, "y": y, "lo": min(vals) - cal["ymis"], "hi": max(vals) + cal["ymis"],
                    "px": [col, row], "px_lo": min(rows) - half, "px_hi": max(rows) + half,
                    "note": f"run rows {a}-{b} at col {col:.0f}; {cal['desc']}"})
    return out

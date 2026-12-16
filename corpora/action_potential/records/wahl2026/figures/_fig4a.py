"""Fig. 4(a) (page 8): HH task, -log p(xo|m) per iteration: the mean over runs (dark navy
line) and the 95% percentile band (shaded), with the selected run's ancestry overlaid.

Calibration: axis lines and tick marks from the image; x ticks matched to the printed
labels 0, 2, 4, 6, 8, 10 and y ticks to 280, 260, 240 (top to bottom).

Mean line: pixels of the line's navy (red and green below 40, blue 100-170); its centre
on the column is the value, the interval its half thickness plus the misfit.
Band: the band's own colour (the most frequent colour of its kind in the crop) appears
only inside the band; on a column its topmost and bottommost pixels are the edges.

Line and band are straight between iterations, while the ancestry markers sit on the
iteration columns; so each is read on the columns 50-180 px to each side, a straight
line is fitted robustly on each side and extrapolated to the iteration column, and the
two sides are averaged (the interval adds half their disagreement and the fit's rms).
At x = 0 and x = 10 (the ends) only the inner side is used.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_wahl", Path(__file__).with_name("_wahl.py"))
W = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(W)


def calibrate(image):
    d = image.max(axis=2) < 60
    xa, ya = W.x_axis(d), W.y_axis(d)
    xax = W.axis_from(W.x_ticks(d, xa, max_len=120), [0, 2, 4, 6, 8, 10])
    yax = W.axis_from(W.y_ticks(d, ya, max_len=120), [280, 260, 240])
    return xax, yax, xa


def _col(xax, x):
    c = int(xax.to_pixel(x))
    if x <= 0:
        c += 4
    if x >= 10:
        c -= 4
    return c


def _navy(image):
    im = image.astype(int)
    return (im[..., 0] < 40) & (im[..., 1] < 40) & (im[..., 2] > 100) & (im[..., 2] < 170)


def _mean_run(image, c, top, bottom):
    m = _navy(image)[top:bottom, c]
    runs = [r for r in W._runs(m) if r[1] - r[0] >= 8]
    if not runs:
        return None
    s, e = max(runs, key=lambda r: r[1] - r[0])
    return s + top, e + top


def _side_fit(fn, cx, sign, near=50, far=180):
    """The line and band are straight between iterations, but the ancestry markers sit on
    the iteration columns. Read rows with `fn` on the columns 50-180 px to one side,
    fit a straight line robustly (drop points more than 3 px off, refit) and extrapolate
    to the iteration column. Returns (row, rms) or None."""
    import numpy as np

    cols, rows = [], []
    for k in range(near, far + 1, 5):
        c = cx + sign * k
        r = fn(c)
        if r is not None:
            cols.append(c)
            rows.append(r)
    if len(cols) < 6:
        return None
    cols, rows = np.array(cols, float), np.array(rows, float)
    keep = np.ones(len(cols), bool)
    for _ in range(3):
        p = np.polyfit(cols[keep], rows[keep], 1)
        res = np.abs(np.polyval(p, cols) - rows)
        keep = res <= max(3.0, 2.5 * np.median(res[keep]))
        if keep.sum() < 6:
            return None
    p = np.polyfit(cols[keep], rows[keep], 1)
    rms = float(np.sqrt(np.mean((np.polyval(p, cols[keep]) - rows[keep]) ** 2)))
    return float(np.polyval(p, cx)), rms


def _at_vertex(fn, cx, x, half_px, yax, mis, what):
    sides = [s for s in (_side_fit(fn, cx, -1), _side_fit(fn, cx, +1)) if s is not None]
    if x <= 0:
        sides = [s for s in [_side_fit(fn, cx, +1, 4, 130)] if s is not None]
    if x >= 10:
        sides = [s for s in [_side_fit(fn, cx, -1, 4, 130)] if s is not None]
    if not sides:
        return {"x": x, "y": None, "note": f"{what} not found beside the iteration column"}
    rs = [s[0] for s in sides]
    r = sum(rs) / len(rs)
    spread = (max(rs) - min(rs)) / 2 + max(s[1] for s in sides)
    y = yax.to_value(r + 0.5)
    dy = (half_px + spread + 0.5) * abs(yax.b) + mis
    return {"x": x, "y": y, "lo": y - dy, "hi": y + dy, "px": [cx + 0.5, r + 0.5],
            "note": f"{what}: straight segments on {len(sides)} side(s) extrapolated to the iteration column "
                    f"(they meet within {2 * (max(rs) - min(rs)) / 2:.1f} px)"}


def read_mean(image, at):
    import numpy as np

    xax, yax, xa = calibrate(image)
    mis = W.misfit_value(yax)
    nav = _navy(image)
    thick = []

    def centre(c):
        runs = [r for r in W._runs(nav[: xa[0] - 2, c]) if r[1] - r[0] >= 8]
        if not runs:
            return None
        s, e = max(runs, key=lambda r: r[1] - r[0])
        thick.append(e - s)
        return (s + e) / 2 - 0.5

    out = []
    for x in at:
        cx = int(xax.to_pixel(x))
        rd = _at_vertex(centre, cx, x, 0, yax, mis, "mean line")
        out.append(rd)
    half = float(np.median(thick)) / 2 if thick else 10
    for rd in out:  # widen by the line's half thickness (where the centre may sit)
        if rd.get("y") is not None:
            rd["lo"] -= 0.25 * half * abs(yax.b)
            rd["hi"] += 0.25 * half * abs(yax.b)
    return out


def read_band(image, at, edge):
    xax, yax, xa = calibrate(image)
    mis = W.misfit_value(yax)
    import numpy as np

    # the band's own colour: the most frequent colour of the shaded kind (red 100-150, blue 180-215)
    px = image.reshape(-1, 3).astype(int)
    sel = px[(px[:, 0] >= 100) & (px[:, 0] <= 150) & (px[:, 2] >= 180) & (px[:, 2] <= 215)]
    vals, cnt = np.unique(sel, axis=0, return_counts=True)
    band_rgb = vals[np.argmax(cnt)]
    band = W.color_mask(image, band_rgb, 8)[: xa[0] - 2]

    def edge_row(c):
        rows = np.flatnonzero(band[:, c])
        if len(rows) < 20:
            return None
        return rows[0] - 0.5 if edge == "upper" else rows[-1] + 0.5

    return [_at_vertex(edge_row, int(xax.to_pixel(x)), x, 1.0, yax, mis, f"{edge} band edge") for x in at]

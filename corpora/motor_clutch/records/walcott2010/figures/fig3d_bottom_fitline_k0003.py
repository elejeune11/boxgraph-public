# Fig. 3D (bottom), PDF p. 4: the solid line drawn through the light gray points (k_to tau = 0.003), which the
# SI describes as the phenomenological fit n = exp(-alpha (N-1)^beta). Read where the line runs clear of markers.
# Calibration as in fig3d_bottom_k0003.py: x = 0 at the y axis line, x = 5 at the first x tick; y = 0 at the x axis
# line, y = 0.5 at the y tick; checked against the label centres "20" and "1.0".
# At each x the column (+-2 px) is searched for dark runs that are not marker outlines (markers are masked out by
# their fills, dilated by the outline) and not the axis; the line is the only such run right of the other curves.
import numpy as np
from scipy import ndimage as ndi

PICK = "bottom"   # which of the remaining dark runs in the column is the curve: top | bottom


def _runs(v):
    out, start = [], None
    for i, b in enumerate(list(v) + [False]):
        if b and start is None:
            start = i
        elif not b and start is not None:
            out.append((start, i - 1))
            start = None
    return out


def _axes(g):
    dark = g < 100
    H, W = g.shape
    colsum = dark[:, : W // 3].sum(axis=0)
    ycols = np.where(colsum >= 0.9 * colsum.max())[0]
    yc0, yc1 = ycols.min(), ycols.max()
    rowsum = dark[H // 2:, :].sum(axis=1)
    xrows = np.where(rowsum >= 0.9 * rowsum.max())[0] + H // 2
    xr0, xr1 = xrows.min(), xrows.max()
    xt = []
    full = dark[xr0 - 15: xr0, :].all(axis=0)
    for a, b in _runs(full):
        if 4 <= b - a + 1 <= 12 and a > yc1 + 10:
            if g[xr0 - 15: xr0, max(a - 8, 0): a - 2].min() > 200 and g[xr0 - 15: xr0, b + 3: b + 9].min() > 200:
                xt.append((a + b) / 2.0)
    yt = []
    full = (g[:, yc1 + 1: yc1 + 11] < 160).all(axis=1)
    for a, b in _runs(full):
        if 1 <= b - a + 1 <= 12 and b < xr0 - 10:
            if g[max(a - 8, 0): a - 2, yc1 + 1: yc1 + 11].min() > 200 and g[b + 3: b + 9, yc1 + 1: yc1 + 11].min() > 200:
                w = 255.0 - g[a - 2: b + 3, yc1 + 1: yc1 + 11].mean(axis=1)
                yt.append(float((np.arange(a - 2, b + 3) * w).sum() / w.sum()))
    return (yc0 + yc1) / 2.0, (xr0 + xr1) / 2.0, sorted(xt), sorted(yt), xr0, yc1


def _misfit(g, x_row, y_col, xt, yt, to_x, to_y, px_per_x, px_per_y):
    lab = g[int(x_row) + 70: int(x_row) + 210, :] < 100
    lab_cols = np.where(lab.any(axis=0))[0]
    groups = [(a, b) for a, b in _runs(np.isin(np.arange(g.shape[1]), lab_cols)) if a > xt[0] + 200]
    x20 = None
    if groups:
        a = groups[0][0]
        b = max(bb for aa, bb in groups if aa - a < 0.12 * g.shape[1])
        x20 = to_x((a + b) / 2.0)
    labr = g[:, : int(y_col) - 30] < 100
    lrows = [ab for ab in _runs(labr.any(axis=1)) if ab[1] < yt[0] - 100]
    y1 = to_y((lrows[0][0] + lrows[0][1]) / 2.0) if lrows else None
    mis_x = abs(x20 - 20) * px_per_x if x20 is not None else 3.0
    mis_y = abs(y1 - 1.0) * px_per_y if y1 is not None else 3.0
    return max(mis_x, mis_y, 1.0), x20, y1


def read(image, at):
    g = image.astype(float).mean(axis=2)
    y_col, x_row, xt, yt, x_top, y_right = _axes(g)
    px_per_x = (xt[0] - y_col) / 5.0
    px_per_y = (x_row - yt[0]) / 0.5
    to_x = lambda c: (c - y_col) / px_per_x  # noqa: E731
    to_y = lambda r: (x_row - r) / px_per_y  # noqa: E731
    mis_px, x20, y1 = _misfit(g, x_row, y_col, xt, yt, to_x, to_y, px_per_x, px_per_y)
    # markers: gray fills and solid black disks, each dilated past its outline
    yy, xx = np.mgrid[-11:12, -11:12]
    disk = (xx ** 2 + yy ** 2) <= 121
    # opened, so that the antialiased gray edges of lines are not taken for marker fills
    fills = ndi.binary_opening((np.abs(g - 184) < 18) | (np.abs(g - 119) < 18), structure=disk)
    solid = ndi.binary_opening(g < 70, structure=disk)
    yy, xx = np.mgrid[-14:15, -14:15]
    markers = ndi.binary_dilation(fills | solid, structure=(xx ** 2 + yy ** 2) <= 196)
    dark = (g < 110) & ~markers
    out = []
    for xv in at:
        c = int(round(y_col + float(xv) * px_per_x))
        col = dark[:, c - 2: c + 3].all(axis=1)
        col[int(x_top) - 14:] = False          # the x axis and anything on it
        runs = [(a, b) for a, b in _runs(col) if 4 <= b - a + 1 <= 80]
        if not runs:
            out.append({"x": float(xv), "y": None, "note": "no clear line in this column"})
            continue
        a, b = runs[0] if PICK == "top" else runs[-1]
        mid = (a + b) / 2.0
        half = (b - a) / 2.0
        sig = np.hypot(half / 2.0, mis_px) + 1.0
        out.append({"x": float(xv), "y": to_y(mid), "lo": to_y(mid + 2 * sig), "hi": to_y(mid - 2 * sig),
                    "px": [float(c), mid], "px_lo": mid - 2 * sig, "px_hi": mid + 2 * sig,
                    "note": f"line rows {a}-{b} ({len(runs)} clear runs in the column); calibration misfit "
                            f"{mis_px:.1f} px (x label 20 at {x20 if x20 is None else round(x20, 2)}, "
                            f"y label 1.0 at {y1 if y1 is None else round(y1, 3)})"})
    return out

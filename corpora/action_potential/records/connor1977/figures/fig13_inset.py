# Fig. 13 (p. 97): repetitive firing frequency vs. stimulus current, standard model.
# Reads the open circles of the INSET (expanded view of the low-frequency range; its y axis is on the
# right, labelled 10 ... 50, with the inset x axis at 0; x labelled 8.0 at the left end of its axis, 8.5 ... 10.0).
# Calibration from the image: the main axes are the longest dark lines at the left and bottom; their tick
# marks lie on a uniform grid. Printed labels matched: x 10, 20, ..., 100 under every second tick, with the
# y axis at I = 0 (the first labelled tick, 10, is the second tick from it); y 40, 80, ..., 360 at every
# second tick, with the x axis at 0 spikes/s. Markers are found as the white holes of the open circles.
import numpy as np
from scipy import ndimage

PANEL = "inset"


def _runs(mask1d):
    """(start, end) of runs of True."""
    m = np.concatenate([[False], mask1d, [False]])
    d = np.diff(m.astype(int))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0] - 1))


def _longest_run(mask1d):
    r = _runs(mask1d)
    if not r:
        return 0, (0, 0)
    a, b = max(r, key=lambda t: t[1] - t[0])
    return b - a + 1, (a, b)


def _ticks(profile, min_w=2, max_w=16):
    return [0.5 * (a + b) for a, b in _runs(profile) if min_w <= b - a + 1 <= max_w]


def _grid_fit(cands, origin, sign, step_val, guess_px):
    """Keep tick candidates on a uniform grid anchored at the axis origin; fit pixel = a + b*value."""
    cands = np.asarray(cands, float)
    if len(cands) < 3:
        raise ValueError("too few ticks")
    a, b = float(origin), sign * guess_px  # pixel = a + b*k, k = tick index from the axis origin
    for it in range(6):
        k = (cands - a) / b
        keep = np.abs(k - np.round(k)) < 0.25
        if it >= 3:  # once the grid is found, drop marks more than 5 px off it (the curve, a marker)
            keep &= np.abs(cands - (a + b * np.round(k))) < 5.0
        if keep.sum() < 3:
            raise ValueError("too few ticks on the grid")
        kk = np.round(k[keep])
        A = np.vstack([np.ones_like(kk), kk]).T
        (a, b), *_ = np.linalg.lstsq(A, cands[keep], rcond=None)
    px = cands[keep]
    resid = px - (a + b * kk)
    return np.array([a, b / step_val]), float(np.sqrt(np.mean(resid ** 2))), int(keep.sum())


def _axes(dark):
    H, W = dark.shape
    # main y axis: the column, in the left fifth, with the longest vertical dark run
    best = max(range(W // 5), key=lambda c: _longest_run(dark[:, c])[0])
    _, (y_top, y_bot) = _longest_run(dark[:, best])
    yax = best
    # main x axis: the row, in the lower part, with the longest horizontal dark run
    bestr = max(range(H // 2, H), key=lambda r: _longest_run(dark[r, :])[0])
    xax = bestr
    return yax, xax, y_top


def _thick_center(dark, idx, axis):
    """Centre of the line through idx (a row if axis==0, column if axis==1)."""
    if axis == 0:
        prof = dark[max(idx - 15, 0):idx + 16, :].sum(axis=1)
        rows = np.arange(max(idx - 15, 0), idx + 16)
    else:
        prof = dark[:, max(idx - 15, 0):idx + 16].sum(axis=0)
        rows = np.arange(max(idx - 15, 0), idx + 16)
    thr = 0.5 * prof.max()
    sel = rows[prof >= thr]
    return 0.5 * (sel.min() + sel.max()), sel.max() - sel.min() + 1


def _holes(gray, dark):
    white = gray > 170
    lab, n = ndimage.label(white)
    H, W = gray.shape
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        if sl is None:
            continue
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        if sl[0].start == 0 or sl[1].start == 0 or sl[0].stop == H or sl[1].stop == W:
            continue
        area = int((lab[sl] == i).sum())
        if not (40 <= area <= 500) or not (0.6 <= h / max(w, 1) <= 1.6) or max(h, w) > 30:
            continue
        cy, cx = ndimage.center_of_mass(lab == i if False else (lab[sl] == i))
        cy += sl[0].start
        cx += sl[1].start
        r = 0.5 * max(h, w)
        # dark ring around the hole
        ang = np.linspace(0, 2 * np.pi, 48, endpoint=False)
        ring = []
        for rr in (r + 3, r + 5):
            yy = np.clip(np.round(cy + rr * np.sin(ang)).astype(int), 0, H - 1)
            xx = np.clip(np.round(cx + rr * np.cos(ang)).astype(int), 0, W - 1)
            ring.append(dark[yy, xx].mean())
        if max(ring) < 0.8:
            continue
        out.append((cx, cy, r))
    return out


def read(image, at):
    img = np.asarray(image)
    gray = img[..., :3].mean(axis=2) if img.ndim == 3 else img.astype(float)
    dark = gray < 128
    H, W = dark.shape
    yax0, xax0, _ = _axes(dark)
    xax, _ = _thick_center(dark, xax0, 0)
    yax, _ = _thick_center(dark, yax0, 1)
    xa, ya = int(round(xax)), int(round(yax))
    # main x ticks: short dark marks just above the x axis
    band = dark[xa - 16:xa - 9, :].all(axis=0) & ~dark[xa - 60:xa - 48, :].any(axis=0)
    xt = [c for c in _ticks(band) if c > yax + 20]
    cx_coef, cx_rms, nx = _grid_fit(xt, yax, +1, 5.0, 0.0433 * W)
    # main y ticks: short dark marks just right of the y axis
    bandy = dark[:, ya + 9:ya + 16].all(axis=1) & ~dark[:, ya + 48:ya + 60].any(axis=1)
    yt = [r for r in _ticks(bandy) if r < xax - 20]
    cy_coef, cy_rms, ny = _grid_fit(yt, xax, -1, 20.0, 0.0499 * H)

    # inset axes: its x axis is the longest dark row between the top third and the main x axis,
    # away from the main axis; its y axis the longest dark column in the right part of the image
    rows = range(H // 3, xa - 60)
    ir0 = max(rows, key=lambda r: _longest_run(dark[r, :])[0])
    _, (il, ir_end) = _longest_run(dark[ir0, :])
    ixax, _ = _thick_center(dark, ir0, 0)
    cols = range(W // 2, W - 60)
    ic0 = max(cols, key=lambda c: _longest_run(dark[:xa - 60, c])[0])
    _, (itop, ibot) = _longest_run(dark[:xa - 60, ic0])
    iyax, _ = _thick_center(dark, ic0, 1)
    ixa, iya = int(round(ixax)), int(round(iyax))
    # the inset y axis may be broken where the drawn line meets it: walk up over gaps of a few pixels
    colband = dark[:, iya - 2:iya + 3].any(axis=1)
    r, gap = itop, 0
    while r > 0 and gap <= 8:
        r -= 1
        gap = 0 if colband[r] else gap + 1
    itop = r + gap

    holes = _holes(gray, dark)
    res = []
    if PANEL == "main":
        for cx, cy, r in holes:
            if cx <= yax + 10 or cy >= xax - 2:
                continue
            if cx >= il - 30 and cy >= itop - 12:   # inside the inset box or its labels
                continue
            x = (cx - cx_coef[0]) / cx_coef[1]
            y = (cy - cy_coef[0]) / cy_coef[1]
            # 95% interval: hole-centre precision 3 px, calibration rms, and the drafting of the marker
            # (a quarter of the hole radius), added in quadrature, doubled
            e_px = 2 * np.sqrt(3.0 ** 2 + cy_rms ** 2 + (0.25 * r) ** 2)
            e = abs(e_px / cy_coef[1])
            res.append({"x": float(x), "y": float(y), "lo": float(y - e), "hi": float(y + e),
                        "px": [float(cx), float(cy)], "px_lo": float(cy + e_px), "px_hi": float(cy - e_px),
                        "note": f"x-axis fit rms {cx_rms:.1f} px on {nx} ticks; y-axis fit rms {cy_rms:.1f} px on {ny} ticks"})
    else:
        # inset x ticks: marks above the inset x axis, from its left end (labelled 8.0) every 0.25
        bandi = dark[ixa - 16:ixa - 9, :].all(axis=0) & ~dark[ixa - 60:ixa - 48, :].any(axis=0)
        ixt = [c for c in _ticks(bandi) if il - 5 <= c <= iyax - 20]
        icx, icx_rms, inx = _grid_fit(ixt, ixt[0], +1, 0.25, 0.054 * W)
        icx = np.array([icx[0] - 8.0 * icx[1], icx[1]])  # pixel = a + b*value with the first tick at 8.0
        # inset y ticks: marks left of the inset y axis, from the inset x axis (0) every 5
        bandyi = dark[:, iya - 16:iya - 9].all(axis=1) & ~dark[:, iya - 60:iya - 48].any(axis=1)
        iyt = [r for r in _ticks(bandyi) if itop - 5 <= r < ixax - 20]
        icy, icy_rms, iny = _grid_fit(iyt, ixax, -1, 5.0, 0.0499 * H)
        for cx, cy, r in holes:
            if not (il < cx < iyax - 10 and itop - 5 < cy < ixax - 2):
                continue
            x = (cx - icx[0]) / icx[1]
            y = (cy - icy[0]) / icy[1]
            e_px = 2 * np.sqrt(3.0 ** 2 + icy_rms ** 2 + (0.25 * r) ** 2)
            e = abs(e_px / icy[1])
            res.append({"x": float(x), "y": float(y), "lo": float(y - e), "hi": float(y + e),
                        "px": [float(cx), float(cy)], "px_lo": float(cy + e_px), "px_hi": float(cy - e_px),
                        "note": f"inset x fit rms {icx_rms:.1f} px on {inx} ticks; inset y fit rms {icy_rms:.1f} px on {iny} ticks"})
    res.sort(key=lambda d: d["x"])
    return res

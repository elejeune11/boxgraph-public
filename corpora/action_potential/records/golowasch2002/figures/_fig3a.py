"""Fig. 3A (p. 2): gmaxNa (y, 0-800 mS/cm2) against gmaxKd (x, 0-200 mS/cm2) of the bursting model
neurons, with the mean of the one-spike bursters (red square with a black outline and cross) and
their 1 SD covariance ellipse (thin black oval).

Black ink: max(R, G, B) < 110 and max - min < 45 (gray, unsaturated), which leaves out the blue,
green, olive, orange and burgundy dots. The frame is black: its left and right lines are the
columns with the most black pixels in the left and right parts of the image, its top and bottom
lines the rows with the most black pixels in the top and bottom parts (the dots hide parts of the
lines, not all). The ticks stick out of the frame: the y ticks are black runs present in most
of the columns 6-14 px left of the left line's left edge, the x ticks those in most of the rows
6-14 px below the bottom line's lower edge. Dots hide some ticks and add false candidates, so the
candidates are matched to an evenly spaced grid carrying the printed labels (0, 200, 400, 600, 800
bottom to top; 0, 50, 100, 150, 200 left to right): the grid that puts the most candidates within
3 px of a labelled position wins (_grid), at least 3 ticks per axis, and each axis is fitted to
those ticks by least squares (misfit: the largest residual, at least 0.5 px).

Mean: the red pixels (R > 150, G < 90, B < 90), closed with a 9 px square to rejoin the quarters
the black cross cuts, form the numbers 1-5, some burgundy-edged dots and the square; the square is
the red connected piece, more than 40 px across, whose box is closest
to square and most filled. Its centre is the centre of the red piece's box; 95% interval: q/2
(q, the thickness of the frame's top line, bounds the coarse raster's pixel) plus one pixel and the
misfit, in quadrature.

Ellipse: the black connected pieces inside the frame (more than 20 px from its lines) other
than the square's outline; the oval is the largest piece (8-connected). Dots touching the line add
short spurs, so an ellipse (a conic a x^2 + b xy + c y^2 + d x + e y = 1 in pixel coordinates
about the pieces' mean) is fitted to all the oval's pixels by least squares, three times, each
time dropping pixels farther from the fitted curve (|F| / |grad F|) than the larger of 12 px and 3
robust SDs (1.4826 MAD); fitting all pixels of the line puts the curve on the line's centre. The
oval's left end is cut off by the frame at gmaxKd = 0, so its top, bottom and rightmost points
are read from the fit: centre -+ sqrt of the (y, y) or (x, x) element of the inverse of the conic's
matrix. 95% interval: twice the jackknife SE over 12 angular sectors of the pixels (each left out
in turn), q/2, one pixel and the misfit, in quadrature.
"""
import numpy as np
from scipy import ndimage


def _runs(v):
    v = np.asarray(v, dtype=bool)
    d = np.diff(np.concatenate([[0], v.astype(int), [0]]))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


def _fit(pix, vals):
    pix, vals = np.asarray(pix, float), np.asarray(vals, float)
    a, b = np.polyfit(pix, vals, 1)
    mis = max(0.5, float(np.max(np.abs((a * pix + b - vals) / a))))
    return a, b, mis


def _grid(cands, labels, span, tol=3.0):
    """The candidates that lie on one evenly spaced grid carrying the labels in order: every pair of
    candidates, given every pair of labels, fixes a grid, whose end labels must lie within 20 px of
    the ends of `span` (the frame lines' centres: the frame's corners carry the end labels 0, 800
    and 0, 200 on the figure); the grid with the most candidates within `tol` px of a labelled position (then the
    smallest residual) wins. Returns those candidates and their labels; at least 3 are needed."""
    best = None
    n = len(labels)
    for i in range(len(cands)):
        for j in range(i + 1, len(cands)):
            for ki in range(n):
                for kj in range(ki + 1, n):
                    d = (cands[j] - cands[i]) / (kj - ki)
                    if d <= 0:
                        continue
                    p0 = cands[i] - ki * d
                    pos = [p0 + k * d for k in range(n)]
                    if abs(pos[0] - span[0]) > 20 or abs(pos[-1] - span[1]) > 20:
                        continue
                    hit = []
                    for k, p in enumerate(pos):
                        near = [c for c in cands if abs(c - p) <= tol]
                        if near:
                            hit.append((min(near, key=lambda c: abs(c - p)), labels[k], abs(min(near, key=lambda c: abs(c - p)) - p)))
                    key = (len(hit), -sum(h[2] for h in hit))
                    if best is None or key > best[0]:
                        best = (key, hit)
    if best is None or len(best[1]) < 3:
        raise ValueError("fewer than 3 ticks on a regular grid among %s" % cands)
    return [h[0] for h in best[1]], [h[1] for h in best[1]]


def _line(mask_sum, lo, hi):
    seg = mask_sum[lo:hi]
    c = lo + int(np.argmax(seg))
    m = seg.max()
    cols = [k for k in range(lo, hi) if mask_sum[k] >= 0.5 * m and abs(k - c) < 20]
    return min(cols), max(cols)


def calibrate(image):
    a = np.asarray(image)[..., :3].astype(int)
    mx, mn = a.max(axis=2), a.min(axis=2)
    blk = (mx < 110) & (mx - mn < 45)
    h, w = blk.shape
    cs, rs = blk.sum(axis=0), blk.sum(axis=1)
    L = _line(cs, int(0.1 * w), int(0.4 * w))
    Rr = _line(cs, int(0.75 * w), w)
    T = _line(rs, 0, int(0.25 * h))
    B = _line(rs, int(0.75 * h), int(0.97 * h))
    yt = _runs(blk[:, L[0] - 14:L[0] - 5].mean(axis=1) >= 0.6)
    yt = [(p + q - 1) / 2.0 for p, q in yt if T[0] - 10 <= p <= B[1] + 10]
    xt = _runs(blk[B[1] + 6:B[1] + 15, :].mean(axis=0) >= 0.6)
    xt = [(p + q - 1) / 2.0 for p, q in xt if L[0] - 10 <= p <= Rr[1] + 10]
    yt, ylab = _grid(yt, [800, 600, 400, 200, 0], ((T[0] + T[1]) / 2, (B[0] + B[1]) / 2))
    xt, xlab = _grid(xt, [0, 50, 100, 150, 200], ((L[0] + L[1]) / 2, (Rr[0] + Rr[1]) / 2))
    ya = _fit(yt, ylab)
    xa = _fit(xt, xlab)
    q = T[1] - T[0] + 1
    return a, blk, xa, ya, (L, Rr, T, B), q, yt, xt


def _square(a):
    red = (a[..., 0] > 150) & (a[..., 1] < 90) & (a[..., 2] < 90)
    red = ndimage.binary_closing(red, structure=np.ones((9, 9)))   # rejoin the quarters the cross cuts
    lab, n = ndimage.label(red)
    best = None
    for i, s in enumerate(ndimage.find_objects(lab), start=1):
        hh, ww = s[0].stop - s[0].start, s[1].stop - s[1].start
        if min(hh, ww) <= 40:
            continue
        fill = (lab[s] == i).mean()
        score = fill - abs(hh - ww) / max(hh, ww)
        if best is None or score > best[0]:
            best = (score, s)
    return best[1]


def read_mean(image, axis):
    """The red square's centre: `axis` 'y' gives gmaxNa (x: its gmaxKd), 'x' gives gmaxKd (x: its gmaxNa)."""
    a, blk, xa, ya, frame, q, yt, xt = calibrate(image)
    s = _square(a)
    r = (s[0].start + s[0].stop - 1) / 2.0
    c = (s[1].start + s[1].stop - 1) / 2.0
    gna, gkd = ya[0] * r + ya[1], xa[0] * c + xa[1]
    if axis == "y":
        e = float(np.sqrt((q / 2.0) ** 2 + 1 + ya[2] ** 2))
        y, y1, y2 = gna, ya[0] * (r - e) + ya[1], ya[0] * (r + e) + ya[1]
        return [{"x": float(gkd), "y": float(y), "lo": float(min(y1, y2)), "hi": float(max(y1, y2)),
                 "px": [c, r], "px_lo": r - e, "px_hi": r + e,
                 "note": "red square box rows %d-%d, columns %d-%d; y ticks %s, misfit %.2f px; raster %d px"
                         % (s[0].start, s[0].stop - 1, s[1].start, s[1].stop - 1, yt, ya[2], q)}]
    e = float(np.sqrt((q / 2.0) ** 2 + 1 + xa[2] ** 2))
    y, y1, y2 = gkd, xa[0] * (c - e) + xa[1], xa[0] * (c + e) + xa[1]
    return [{"x": float(gna), "y": float(y), "lo": float(min(y1, y2)), "hi": float(max(y1, y2)),
             "px": [c, r],
             "note": "red square box rows %d-%d, columns %d-%d; x ticks %s, misfit %.2f px; raster %d px; "
                     "the interval is horizontal on the figure" % (s[0].start, s[0].stop - 1, s[1].start, s[1].stop - 1, xt, xa[2], q)}]


def _oval(a, blk, frame):
    L, Rr, T, B = frame
    m = blk.copy()
    m[:T[1] + 20, :] = False
    m[B[0] - 20:, :] = False
    m[:, :L[1] + 20] = False
    m[:, Rr[0] - 20:] = False
    s = _square(a)
    m[s[0].start - 25:s[0].stop + 25, s[1].start - 25:s[1].stop + 25] = False
    lab, n = ndimage.label(m, structure=np.ones((3, 3)))
    sizes = ndimage.sum(m, lab, range(1, n + 1))
    k = int(np.argmax(sizes)) + 1
    return lab == k


def read_ellipse(image, which):
    """'top' or 'bottom': gmaxNa of that extreme (x: its gmaxKd); 'right': gmaxKd of the rightmost
    point (x: its gmaxNa)."""
    a, blk, xa, ya, frame, q, yt, xt = calibrate(image)
    ov = _oval(a, blk, frame)
    rows, cols = np.where(ov)
    x, y = cols.astype(float), rows.astype(float)
    keep = np.ones(len(x), dtype=bool)
    for _ in range(3):
        fit = _conic(x[keep], y[keep])
        d = _dist(fit, x, y)
        med = np.median(d[keep])
        sd = 1.4826 * np.median(np.abs(d[keep] - med))
        keep = d <= max(12.0, 3 * sd)
    fit = _conic(x[keep], y[keep])
    ext = _extremes(fit)
    # jackknife over 12 angular sectors about the fitted centre
    cx, cy = ext["centre"]
    ang = np.arctan2(y - cy, x - cx)
    sector = np.floor((ang + np.pi) / (2 * np.pi) * 12).astype(int) % 12
    jk = []
    for s in range(12):
        m = keep & (sector != s)
        if m.sum() < 50:
            continue
        jk.append(_extremes(_conic(x[m], y[m]))[which])
    jk = np.array(jk)
    n = len(jk)
    se = np.sqrt((n - 1) / n * ((jk - jk.mean(axis=0)) ** 2).sum(axis=0)) if n > 1 else np.zeros(2)
    c, r = ext[which]
    note = ("%s of the conic fitted to %d of the oval's %d pixels (%d dropped as spurs); fitted centre "
            "column %.1f, row %.1f; jackknife SE %.2f px over %d sectors; misfit %.2f px; q %d px"
            % (which, int(keep.sum()), len(x), int((~keep).sum()), cx, cy,
               float(se[1] if which != "right" else se[0]), n, (ya if which != "right" else xa)[2], q))
    if which in ("top", "bottom"):
        e = float(np.sqrt((2 * se[1]) ** 2 + (q / 2.0) ** 2 + 1 + ya[2] ** 2))
        v, v1, v2 = ya[0] * r + ya[1], ya[0] * (r - e) + ya[1], ya[0] * (r + e) + ya[1]
        return [{"x": float(xa[0] * c + xa[1]), "y": float(v), "lo": float(min(v1, v2)), "hi": float(max(v1, v2)),
                 "px": [float(c), float(r)], "px_lo": float(r - e), "px_hi": float(r + e), "note": note}]
    e = float(np.sqrt((2 * se[0]) ** 2 + (q / 2.0) ** 2 + 1 + xa[2] ** 2))
    v, v1, v2 = xa[0] * c + xa[1], xa[0] * (c - e) + xa[1], xa[0] * (c + e) + xa[1]
    return [{"x": float(ya[0] * r + ya[1]), "y": float(v), "lo": float(min(v1, v2)), "hi": float(max(v1, v2)),
             "px": [float(c), float(r)], "note": note + "; the interval is horizontal on the figure"}]


def _conic(x, y):
    mx, my = x.mean(), y.mean()
    u, v = x - mx, y - my
    A = np.column_stack([u * u, u * v, v * v, u, v])
    p, *_ = np.linalg.lstsq(A, np.ones(len(u)), rcond=None)
    return p, mx, my


def _dist(fit, x, y):
    (a, b, c, d, e), mx, my = fit
    u, v = x - mx, y - my
    F = a * u * u + b * u * v + c * v * v + d * u + e * v - 1
    gx, gy = 2 * a * u + b * v + d, b * u + 2 * c * v + e
    return np.abs(F) / np.maximum(np.hypot(gx, gy), 1e-12)


def _extremes(fit):
    (a, b, c, d, e), mx, my = fit
    M = np.array([[a, b / 2], [b / 2, c]])
    ctr = np.linalg.solve(2 * M, -np.array([d, e]))
    k = 1 + ctr @ M @ ctr                      # (p - ctr)^T M (p - ctr) = k
    Minv = np.linalg.inv(M / k)
    sx, sy = np.sqrt(Minv[0, 0]), np.sqrt(Minv[1, 1])
    # the point of the extreme: along the direction Minv e_i
    dx_top = Minv[:, 1] / sy                   # displacement to the extreme in y
    dx_right = Minv[:, 0] / sx
    cx, cy = ctr[0] + mx, ctr[1] + my
    return {"centre": (cx, cy),
            "top": np.array([cx - dx_top[0], cy - dx_top[1]]),
            "bottom": np.array([cx + dx_top[0], cy + dx_top[1]]),
            "right": np.array([cx + dx_right[0], cy + dx_right[1]])}

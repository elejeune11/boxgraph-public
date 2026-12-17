"""Fig. S13B, panel "3rd AP threshold (mV)": one point per family (Pvalb, Sst, Vip, Lamp5, Scng, Serpinf1); x: feature of the simulation from the family-average NPE-N MAP estimate (V1); y: feature of the simulation from the family-average sRRR prediction.

Method (the same for every scatter panel of Figs. 2B, 8B and S13B; only the constants differ): both axes are
calibrated on their two tick marks found in the image (y ticks left of the y spine, x ticks below the x axis),
matched to the printed labels X_TICKS and Y_TICKS. Every pixel is classified by its nearest colour among white,
black and the six family colours of the caption (FAMILIES); each family's mask is opened (5 px) and split into
connected components. The point radius R is the largest inscribed radius of any component. A component whose
inscribed radius is at least 0.9 R is a whole point, centred at the maximum of its distance transform; a smaller
one (at least 0.2 R; 0.45 R for a grey family, whose colour the dashed identity line shares) is a point partly
hidden by another, centred by fitting a circle of radius R to its edge that borders the white background. A
point wholly hidden, or clipped by the panel edge, is not found; the reading lists the points it found, with
the family in each note."""

import numpy as np
from scipy import ndimage

X_TICKS = [-49, -42]
Y_TICKS = [-49, -42]
FAMILIES = {'Pvalb': (139, 0, 0), 'Sst': (218, 165, 32), 'Vip': (238, 0, 238), 'Lamp5': (250, 128, 114), 'Scng': (128, 0, 128), 'Serpinf1': (32, 178, 170)}


def _runs(m):
    idx = np.flatnonzero(m)
    if idx.size == 0:
        return []
    groups = np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1)
    return [(g[0], g[-1]) for g in groups]


def read(image, at):
    rgb = np.asarray(image, dtype=float)[..., :3]
    black = rgb.max(axis=2) < 90
    h, w = black.shape
    _, sc, s_top, s_bot = max((b - a, c, a, b) for c in range(w // 2) for a, b in _runs(black[:, c]))
    _, xr, xl, xrr = max((b - a, r, a, b) for r in range(h // 2, h) for a, b in _runs(black[r, :]))
    sl = min(c for c in range(max(0, sc - 40), sc + 1) if black[s_top:s_bot, c].mean() > 0.7)
    sr = max(c for c in range(sc, min(w, sc + 40)) if black[s_top:s_bot, c].mean() > 0.7)
    xa = min(r for r in range(max(0, xr - 40), xr + 1) if black[r, xl:xrr].mean() > 0.7)
    xb = max(r for r in range(xr, min(h, xr + 40)) if black[r, xl:xrr].mean() > 0.7)
    yt = [0.5 * (a + b) for a, b in _runs(black[:, max(0, sl - 60):sl - 8].mean(axis=1) > 0.7)]
    xt = [0.5 * (a + b) for a, b in _runs(black[xb + 8:xb + 60, :].mean(axis=0) > 0.7)]
    if len(yt) != 2 or len(xt) != 2:
        raise ValueError(f"found {len(yt)} y ticks and {len(xt)} x ticks, expected 2 and 2")
    yt, xt = sorted(yt, reverse=True), sorted(xt)
    ky = (Y_TICKS[1] - Y_TICKS[0]) / (yt[1] - yt[0])
    kx = (X_TICKS[1] - X_TICKS[0]) / (xt[1] - xt[0])
    by, bx = Y_TICKS[0] - ky * yt[0], X_TICKS[0] - kx * xt[0]

    # classify every pixel by its nearest colour: background, axes, or one of the families
    refs = {"_white": (255, 255, 255), "_black": (0, 0, 0)}
    if not any(max(c) - min(c) < 20 for c in FAMILIES.values()):
        refs["_grey"] = (170, 170, 170)   # the dashed identity line, when no family is grey
    refs.update(FAMILIES)
    names = list(refs)
    best = np.full((h, w), np.inf, dtype=np.float32)
    cls = np.zeros((h, w), dtype=np.int16)
    for i, nm in enumerate(names):
        d = ((rgb - np.array(refs[nm], dtype=np.float32)) ** 2).sum(axis=2)
        better = d < best
        best[better] = d[better]
        cls[better] = i
    region = np.zeros((h, w), bool)
    region[:xa - 2, sr + 2:] = True
    white = (cls == 0) | ~region

    found = []   # (cx, cy, family, partial, dtmax)
    for i, nm in enumerate(names):
        if nm.startswith("_"):
            continue
        m = ndimage.binary_opening((cls == i) & region, structure=np.ones((5, 5), bool))
        lab, n = ndimage.label(m)
        for k in range(1, n + 1):
            comp = lab == k
            dt = ndimage.distance_transform_edt(comp)
            cy, cx = np.unravel_index(np.argmax(dt), dt.shape)
            found.append([float(cx), float(cy), nm, comp, float(dt[cy, cx])])
    if not found:
        return []
    R = max(f[4] for f in found)
    out = []
    ux, uy = abs(kx), abs(ky)
    for cx, cy, nm, comp, dmax in found:
        grey = max(FAMILIES[nm]) - min(FAMILIES[nm]) < 20
        if dmax < (0.45 if grey else 0.2) * R:
            continue   # a dash of the grey identity line (grey families only), or a sliver
        partial = dmax < 0.9 * R
        if partial:
            # fit a circle of radius R to the component's edge that borders the white background
            edge = comp & ~ndimage.binary_erosion(comp) & ndimage.binary_dilation(white, iterations=3)
            ys, xs = np.nonzero(edge)
            if len(xs) < 20:
                continue
            c = np.array([cx, cy], dtype=float)
            for _ in range(50):   # Gauss-Newton on sum (|p - c| - R)^2
                dx, dy = xs - c[0], ys - c[1]
                rr = np.hypot(dx, dy) + 1e-9
                res = rr - R
                J = np.stack([-dx / rr, -dy / rr], axis=1)
                step = np.linalg.lstsq(J, -res, rcond=None)[0]
                c += step
                if np.hypot(*step) < 0.01:
                    break
            cx, cy = float(c[0]), float(c[1])
            spread = float(np.sqrt(np.mean((np.hypot(xs - cx, ys - cy) - R) ** 2)))
        x, y = kx * cx + bx, ky * cy + by
        epx = 3 if not partial else 6 + 2 * spread
        hy = epx * uy + 0.002 * abs(Y_TICKS[1] - Y_TICKS[0])
        out.append({"x": float(x), "y": float(y), "lo": float(y - hy), "hi": float(y + hy),
                    "px": [int(cx), int(cy)],
                    "note": f"{nm}; x = {x:.4g} +- {epx * ux:.2g}; {'partly hidden, circle fit' if partial else 'whole'}; R {R:.0f} px"})
    out.sort(key=lambda d: d["x"])
    return out

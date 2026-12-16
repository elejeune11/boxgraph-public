"""Fig. 5 (p. 5): calibration shared by the point and the curve readings.

Calibration from the image: the abscissa is the longest dark row; the left and right frame edges are
the longest dark columns in the left and right thirds. x ticks are the short marks standing up from the
abscissa; there are eleven, labelled -50 ... 50 mV from left to right (the 0 tick sits under the dashed
vertical line). y is read on the right-hand (h) scale: its ticks are the short marks running left from
the right frame edge, labelled 0.1 ... 0.9 upward, with 0 at the abscissa (the 0.6 tick coincides with
the horizontal dashed line, which the tick search also finds). Each axis is a least-squares line
through its ticks; the misfit is the largest residual.
"""
import numpy as np


def group(idx, gap=1):
    out = []
    for c in idx:
        if out and c - out[-1][-1] <= gap:
            out[-1].append(c)
        else:
            out.append([c])
    return out


def fit(px, val):
    a, b = np.polyfit(px, val, 1)
    return float(a), float(b), float(np.max(np.abs(np.polyval([a, b], px) - val)) / abs(a))


def regular(cands, origin, step_guess):
    """Keep the candidates lying on a regular grid from origin; return (pixel, index) pairs."""
    c = np.array(cands, float)
    k = np.round((c - origin) / step_guess)
    ok = np.abs(c - origin - k * step_guess) < 0.08 * abs(step_guess)
    step = np.polyfit(k[ok], c[ok], 1)[0]
    k = np.round((c - origin) / step)
    res = np.abs(c - origin - k * step)
    ok = res < 0.08 * abs(step)
    best = {}
    for ci, ki, ri in zip(c[ok], k[ok], res[ok]):
        if ki not in best or ri < best[ki][1]:
            best[ki] = (ci, ri)
    ks = sorted(best)
    return np.array([best[q][0] for q in ks]), np.array(ks)


def calibrate(image):
    gray = image.astype(float).mean(axis=2)
    dark = gray < 128
    H, W = dark.shape
    rows = dark.sum(axis=1)
    axis_row = int(np.argmax(rows[H // 2:])) + H // 2
    # the abscissa line is several px thick: take its band
    band = [r for r in range(axis_row - 15, axis_row + 15) if rows[r] > 0.6 * rows[axis_row]]
    ab_top, ab_bot = min(band), max(band)
    cols = dark[: ab_top].sum(axis=0)
    left = int(np.argmax(cols[: W // 3]))
    right = int(np.argmax(cols[2 * W // 3:])) + 2 * W // 3
    lband = [c for c in range(left - 15, left + 15) if cols[c] > 0.6 * cols[left]]
    rband = [c for c in range(right - 15, right + 15) if cols[c] > 0.6 * cols[right]]
    # x ticks: columns dark for 12+ px just above the abscissa band, inside the frame
    xt = [c for c in range(max(lband) + 5, min(rband) - 5)
          if dark[ab_top - 14:ab_top - 1, c].all()]
    xg = [np.mean(g) for g in group(xt) if len(g) >= 3]
    d = np.diff(xg)
    xp, xk = regular(xg, xg[0], float(np.median(d[d > 100])))
    xl = -50.0 + 10.0 * xk
    ax, bx, misx = fit(xp, xl)
    xg = xp.tolist()
    # h ticks: rows dark for 15+ px just left of the right frame band
    rl = min(rband)
    yt = [r for r in range(0, ab_top - 20) if dark[r, rl - 16:rl - 1].all()]
    yg = [np.mean(g) for g in group(yt) if len(g) >= 3]
    # keep those regularly spaced from the abscissa: label = round(dist / step)
    y0 = 0.5 * (ab_top + ab_bot)
    d = np.diff(yg)
    yc, yk = regular(yg, y0, -float(np.median(d[d > 100])))
    keep = (yk >= 1) & (yk <= 9)
    py = np.concatenate([yc[keep], [y0]])
    ly = np.concatenate([yk[keep] * 0.1, [0.0]])
    ay, by, misy = fit(py, ly)
    return {"dark": dark, "ab": (ab_top, ab_bot), "left": max(lband), "right": min(rband),
            "ax": ax, "bx": bx, "misx": misx, "nx": len(xg),
            "ay": ay, "by": by, "misy": misy, "ny": int(keep.sum()) + 1,
            "xticks": xg, "yticks": py.tolist()}

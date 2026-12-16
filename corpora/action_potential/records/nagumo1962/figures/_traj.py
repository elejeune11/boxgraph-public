"""Figs. 13 and 14 (p. 7): shared calibration and curve tracing for the shooting trajectories xi(tau).

Calibration, all from the image:
- The x axis (xi = 0) is the band of rows more than half dark; the y axis (tau = 0, where every
  trajectory starts) the band of columns more than half dark.
- Tick candidates are short marks (at most 20 px across) standing next to an axis: above or below
  the x axis, right of the y axis. Curves crossing the band make wider marks and are dropped.
- The spacing is the step s (searched over 250-600 px for tau, 120-300 px for xi: a unit of tau is
  about twice a unit of xi in both figures, so a fraction of the true step is not taken) that puts the most candidates within 10 px
  of the axis position plus a whole multiple of s; those candidates are numbered by that multiple
  and labelled k * 1 for tau (printed 1.0, 2.0, ... in Fig. 13; 1, 2, ... in Fig. 14) and k * 2 for
  xi (printed ..., -2, 0, 2, ..., 14), with the axis itself as label 0. Each axis is a
  least-squares line through its marks; the largest residual is the misfit.

Curves: the dark mask without the axes and tick bands is followed column by column
(boxgraph.digitize.trace) from a seed point, given in printed axis values and placed on the curve
meant (see each reading's file). Where several trajectories run together the traced run is the
merged line, marked ambiguous, and its whole height goes into the interval. A value is the centre of
the traced run at the column of the requested tau; its 95% interval is the run's half-height plus
the y misfit, plus the x misfit times the local slope, plus half a pixel.
"""
import numpy as np
from boxgraph import digitize as dg


def _groups(idx, gap=3):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= gap:
            out[-1].append(i)
        else:
            out.append([i])
    return out


def _band(frac):
    idx = [i for i, f in enumerate(frac) if f > 0.5]
    g = max(_groups(idx, 1), key=len)
    return g[0], g[-1]


def _ticks(cands, p0, sign, s_lo, s_hi):
    """Step and (position, k) pairs of the candidates on the regular grid p0 + sign * k * s."""
    best = (0, 0.0, None)
    for s in np.arange(s_lo, s_hi, 0.5):
        k = sign * (np.array(cands) - p0) / s
        ok = (np.abs(k - np.round(k)) * s <= 10) & (np.round(k) != 0)
        n = int(ok.sum())
        res = float(np.sum((np.abs(k - np.round(k)) * s)[ok])) if n else 0.0
        if n > best[0] or (n == best[0] and n and res < best[1]):
            best = (n, res, s)
    s = best[2]
    k = sign * (np.array(cands) - p0) / s
    keep = [(c, int(round(kk))) for c, kk in zip(cands, k) if abs(kk - round(kk)) * s <= 10 and round(kk) != 0]
    return s, keep


def _fit(px, val):
    b, a = np.polyfit(px, val, 1)
    return a, b, float(np.max(np.abs(px - (val - a) / b)))


def calibrate(image):
    g = image.astype(float).mean(axis=2)
    dk = g < dg.dark_threshold(g)
    H, W = dk.shape
    r0, r1 = _band(dk.mean(axis=1))
    c0, c1 = _band(dk.mean(axis=0))
    axis_row, axis_col = (r0 + r1) / 2 + 0.5, (c0 + c1) / 2 + 0.5
    # x ticks, above or below the x axis
    xs = []
    for band in (dk[r0 - 24:r0, :], dk[r1 + 1:r1 + 25, :]):
        cnt = band.sum(axis=0)
        xs += [np.mean(gr) + 0.5 for gr in _groups([c for c in range(c1 + 5, W) if cnt[c] >= 6]) if len(gr) <= 20]
    xs = sorted(set(round(x, 1) for x in xs))
    _, xk = _ticks(xs, axis_col, 1, 250.0, 600.0)
    xk = sorted({k: c for c, k in xk}.items())
    xp = np.array([axis_col] + [c for _, c in xk])
    xl = np.array([0.0] + [float(k) for k, _ in xk])
    ax, bx, misx = _fit(xp, xl)
    # y ticks, right of the y axis
    cnt = dk[:, c1 + 1:c1 + 25].sum(axis=1)
    ys = [np.mean(gr) + 0.5 for gr in _groups([r for r in range(H) if cnt[r] >= 6 and not r0 - 4 <= r <= r1 + 4])
          if len(gr) <= 20]
    _, yk = _ticks(ys, axis_row, -1, 120.0, 300.0)
    yk = sorted({k: r for r, k in yk}.items())
    yp = np.array([axis_row] + [r for _, r in yk])
    yl = np.array([0.0] + [2.0 * k for k, _ in yk])
    ay, by, misy = _fit(yp, yl)
    m = dk.copy()
    m[r0 - 2:r1 + 3, :] = False
    m[:, : c1 + 26] = False
    return dict(mask=m, ax=ax, bx=bx, misx=misx, ay=ay, by=by, misy=misy, xp=xp, xl=xl, yp=yp, yl=yl)


def read_curve(image, at, seed, max_gap=18, what=""):
    cal = calibrate(image)
    col = lambda v: (v - cal["ax"]) / cal["bx"]  # noqa: E731
    row = lambda v: (v - cal["ay"]) / cal["by"]  # noqa: E731
    path = dg.trace(cal["mask"], (col(seed[0]), row(seed[1])), max_gap=max_gap)
    note0 = (f"{what}; tau marks {np.round(cal['xp'], 1).tolist()} px = {cal['xl'].tolist()}, misfit "
             f"{cal['misx']:.1f} px; xi marks {np.round(cal['yp'], 1).tolist()} px = {cal['yl'].tolist()}, "
             f"misfit {cal['misy']:.1f} px")
    out = []
    for a in at:
        c = col(float(a))
        ci = int(round(c))
        if ci not in path:
            out.append({"x": float(a), "y": None, "note": "curve not traced at this column; " + note0})
            continue
        centre, half, amb = path[ci]
        nb = [path[k][0] for k in (ci - 12, ci + 12) if k in path]
        slope = abs(nb[1] - nb[0]) / 24 if len(nb) == 2 else 0.0
        e_px = half + cal["misy"] + slope * cal["misx"] + 0.5
        y = cal["ay"] + cal["by"] * centre
        lo = cal["ay"] + cal["by"] * (centre + e_px)
        hi = cal["ay"] + cal["by"] * (centre - e_px)
        out.append({"x": float(a), "y": float(y), "lo": float(min(lo, hi)), "hi": float(max(lo, hi)),
                    "px": [float(c), float(centre)], "px_lo": float(centre - e_px), "px_hi": float(centre + e_px),
                    "note": ("merged with another trajectory; " if amb else "") + f"run half-height {half:.1f} px; "
                            + note0})
    return out

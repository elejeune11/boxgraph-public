"""f-I curves drawn as lines with round markers at each current step: Fig. 4b (page 7) and Fig. 6g, h
(page 9). Shared code.

Calibration, from the image only:
- x: the centres of the tick labels below the axis (first text block under the x axis line), matched
  in order to the printed labels; a straight line through them, largest misfit added to the intervals;
- y: the centres of the tick labels left of the y axis line (glyph groups taller than 40 px), matched
  in order to the printed labels, plus the x axis line itself as 0 when `zero_on_axis`; straight line,
  largest misfit added.
Markers: the pixels of the curve's colour are eroded with a disk of radius `erode` px, which removes the
connecting lines (thinner than 2*erode) and keeps the round markers (wider); each remaining blob is a
marker, at its centroid. For each requested step (the `at` values, in pA) the marker whose centroid
lies within `win` px of the step's column is taken; its value is the centroid row, with an interval of
+-3 px plus the misfit. A step with no marker of that colour there (hidden under a marker of another
curve drawn on top) reads None.
"""
import numpy as np
from scipy import ndimage


def groups(idx, gap):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= gap:
            out[-1].append(int(i))
        else:
            out.append([int(i)])
    return out


def runs(v):
    idx = np.nonzero(v)[0]
    return [(g[0], g[-1]) for g in groups(idx, 1)] if len(idx) else []


def disk(r):
    y, x = np.ogrid[-r:r + 1, -r:r + 1]
    return x * x + y * y <= r * r


def calibrate(image, xlabels, ylabels, zero_on_axis=True, gridlines=False):
    rgb = image[..., :3].astype(int)
    dark = rgb.max(axis=2) < 90
    cs = dark.sum(axis=0)
    yax = int(cs.argmax())
    rs = dark[:, yax + 20:].sum(axis=1)
    arows = [r for r in np.nonzero(rs > 0.6 * rs.max())[0] if abs(r - rs.argmax()) < 20]
    a_top, a_bot = min(arows), max(arows)
    a_mid = (a_top + a_bot) / 2.0
    # y labels: glyph groups left of the axis, taller than 40 px, in the columns just left of it
    reg = dark[:a_bot + 80, max(yax - 260, 0):yax - 12]
    prof = reg.any(axis=1)
    ylab = [(g[0] + g[-1]) / 2.0 for g in groups(np.nonzero(prof)[0], 12) if g[-1] - g[0] > 40]
    if len(ylab) != len(ylabels):
        raise ValueError(f"found {len(ylab)} y labels, expected {len(ylabels)}")
    yrows, yv = list(ylab), [float(v) for v in ylabels]  # labels top to bottom
    if zero_on_axis:
        yrows.append(a_mid)
        yv.append(0.0)
    grey = (rgb.min(axis=2) > 170) & (rgb.max(axis=2) < 225) & (np.ptp(rgb, axis=2) < 12)
    gs = grey[:, yax + 20:].sum(axis=1)
    grid = [(g[0] + g[-1]) / 2.0 for g in groups([r for r in np.nonzero(gs > 0.4 * (grey.shape[1] - yax))[0]], 2)]
    if gridlines and len(grid) == len(ylabels) - 1:
        # grid lines drawn at every labelled value except 0: they are the ticks; use them and the axis
        yrows = sorted(grid) + [a_mid]
        yv = [float(v) for v in ylabels]
    fy = np.polyfit(yrows, yv, 1)
    ymis = float(np.max(np.abs(np.polyval(fy, yrows) - yv)))
    tr = [t for t in runs(dark[a_bot + 15:, yax - 80:].any(axis=1)) if t[1] - t[0] > 20]
    r0, r1 = tr[0][0] + a_bot + 15, tr[0][1] + a_bot + 16
    cols = np.nonzero(dark[r0:r1, yax - 80:].any(axis=0))[0] + yax - 80
    xlab = [(g[0] + g[-1]) / 2.0 for g in groups(cols, 50)]
    if len(xlab) != len(xlabels):
        raise ValueError(f"found {len(xlab)} x labels, expected {len(xlabels)}")
    xv = [float(v) for v in xlabels]
    fx = np.polyfit(xlab, xv, 1)
    xmis = float(np.max(np.abs(np.polyval(fx, xlab) - xv)))
    return dict(fx=fx, fy=fy, xmis=xmis, ymis=ymis, yax=yax, a_top=a_top)


def calibrate_ticks(image, xlabels, ylabels):
    """Axes with tick marks (Fig. 6): the y axis is the column with most dark ink, the x axis the row
    with most dark ink right of it; x ticks are the short dark marks just below the x axis line, y ticks
    those just left of the y axis line; each set is matched in order to its printed labels and a straight
    line fitted through it (largest misfit added to the intervals)."""
    rgb = image[..., :3].astype(int)
    dark = rgb.max(axis=2) < 90
    cs = dark.sum(axis=0)
    yax = int(cs.argmax())
    ycols = [cc for cc in np.nonzero(cs > 0.7 * cs.max())[0] if abs(cc - yax) < 25]
    y_l = min(ycols)
    rs = dark[:, yax + 30:].sum(axis=1)
    arows = [r for r in np.nonzero(rs > 0.6 * rs.max())[0] if abs(r - rs.argmax()) < 25]
    a_top, a_bot = min(arows), max(arows)
    band = dark[a_bot + 4:a_bot + 22, :]
    xt = [(g[0] + g[-1]) / 2.0 for g in groups(np.nonzero(band.all(axis=0))[0], 2)
          if g[-1] - g[0] < 30 and g[0] >= y_l - 15]  # left of the y axis is the y label "0"
    vb = dark[:a_top, y_l - 24:y_l - 4]
    yt = [(g[0] + g[-1]) / 2.0 for g in groups(np.nonzero(vb.all(axis=1))[0], 2) if g[-1] - g[0] < 30]
    # the 0 tick of y coincides with the x axis line: add the axis line centre when one tick is missing
    if len(yt) == len(ylabels) - 1:
        yt.append((a_top + a_bot) / 2.0)
    if len(xt) != len(xlabels) or len(yt) != len(ylabels):
        raise ValueError(f"found {len(xt)} x ticks and {len(yt)} y ticks; expected {len(xlabels)} and {len(ylabels)}")
    xv, yv = [float(v) for v in xlabels], [float(v) for v in ylabels]
    fx = np.polyfit(xt, xv, 1)
    fy = np.polyfit(sorted(yt), yv, 1)
    xmis = float(np.max(np.abs(np.polyval(fx, xt) - xv)))
    ymis = float(np.max(np.abs(np.polyval(fy, sorted(yt)) - yv)))
    return dict(fx=fx, fy=fy, xmis=xmis, ymis=ymis, yax=yax, a_top=a_top)


def markers(mask, erode):
    m = ndimage.binary_erosion(mask, structure=disk(erode))
    lab, n = ndimage.label(m)
    if n == 0:
        return []
    cents = ndimage.center_of_mass(m, lab, range(1, n + 1))
    return [(float(c), float(r)) for r, c in cents]


def read_steps(image, at, mask, cal, erode, win):
    c = cal
    mk = markers(mask, erode)
    inv = lambda x: (x - c["fx"][1]) / c["fx"][0]
    out = []
    for a in at:
        x = float(a)
        col = inv(x)
        near = [m for m in mk if abs(m[0] - col) <= win]
        if not near and "a_top" in c:
            # a marker at 0 sits on the x axis line and is half hidden by it, so erosion removes it:
            # accept the curve's colour just above the axis at this column as a reading of 0, with an
            # interval up to the height of half a marker (erode px)
            a = c["a_top"]
            c0, c1 = int(col - win / 2), int(col + win / 2) + 1
            if mask[a - 2 * erode:a, c0:c1].sum() > erode * erode and not mask[a - 4 * erode:a - 2 * erode, c0:c1].any():
                d = c["ymis"]
                top = float(np.polyval(c["fy"], a - 2 * erode))
                out.append({"x": x, "y": 0.0, "lo": -d, "hi": top + d, "px": [col, a - erode],
                            "note": "marker on the x axis line, half hidden: read as 0, interval up to half a marker"})
                continue
        if not near:
            out.append({"x": x, "y": None, "note": f"no marker of this colour near column {col:.0f} (hidden under another curve's marker)"})
            continue
        mc, mr = min(near, key=lambda m: abs(m[0] - col))
        if "a_top" in c and mr > c["a_top"] - 1.5 * erode:
            # what survived the erosion is the upper half of a marker sitting on the axis line (with a
            # bit of the rising line): the marker is at 0, the interval reaching the remnant's centroid
            d = c["ymis"]
            out.append({"x": x, "y": 0.0, "lo": -d, "hi": float(np.polyval(c["fy"], mr)) + d, "px": [mc, mr],
                        "note": "marker on the x axis line (only its upper half survives the erosion): read as 0"})
            continue
        y = float(np.polyval(c["fy"], mr))
        # a marker partly covered by another curve has its centroid pulled off the step's column; the
        # same pull may act vertically, so the interval grows by that offset
        off = max(abs(mc - col) - 3.0, 0.0)
        d = (3 + off) * abs(c["fy"][0]) + c["ymis"]
        out.append({"x": x, "y": y, "lo": y - d, "hi": y + d, "px": [mc, mr],
                    "note": f"marker at column {mc:.0f} (step column {col:.0f}, i.e. {np.polyval(c['fx'], mc):.1f} pA); "
                            f"x misfit {c['xmis']:.2f} pA, y misfit {c['ymis']:.2f}"})
    return out

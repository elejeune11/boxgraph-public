"""Shared reading of Figs. 8 and 9 (pp. 10, 11): the initial displacement of membrane potential
against the charge of the short shock, at 1200 dpi.

Each figure has two panels (cathodal shocks above, anodal below; depolarization upward). Every
labelled curve has a dashed leader running from its label (the shock charge, mucoulomb/cm2) to the
curve's starting tip, which is the initial displacement. The x value of a point is that label,
matched by order: the positive `at` values, in decreasing order, are the upper panel's leaders from
the top down (after skipping `skip_upper_top` leaders whose curve tip the caption says is not shown);
the negative ones, in decreasing order (-5, -10, ...), the lower panel's leaders from the top down.

Calibration of each panel, all from the image:
- scale: the vertical scale bar at the right (110 mV in Fig. 8, 120 mV in Fig. 9, the label matched),
  the rows of its two end caps (the cap row is the row where the bar component is widest near each
  end);
- zero: the thick resting baseline just right of the panel's "0" label, its run centre in a column
  40 px left of the leftmost leader end. The cap of the bar at the baseline end should sit on it;
  their distance is reported and added to every interval.

Reading a curve tip: the leader is a chain of small dashes (components 40-2000 px, wider than
tall); from the end of its last dash the nearest dark pixel to the right that is not a dash is the
curve's stroke end. Its extreme row within a box of +-30 columns and +-80 rows on the same component
(topmost in the upper panel, lowest in the lower panel) is the edge of the tip; the curve's value is
half a line width inside it. Interval: 3 px centring, half a line width, the cap-baseline distance,
and the distance between the leader end's row and the tip (the drafted leader and the curve disagree
by that much about where the tip is).
"""
import numpy as np
from scipy import ndimage as ndi


def _setup(image):
    gray = image.astype(float).mean(axis=2)
    dark = gray < 128
    lab, n = ndi.label(dark)
    objs = ndi.find_objects(lab)
    sizes = ndi.sum(dark, lab, index=np.arange(1, n + 1))
    return dark, lab, objs, sizes


def _bars(dark, lab, objs):
    """The two scale bars, top to bottom. Each bar is broken by its label ('110 mV.') into an upper
    and a lower piece: thin vertical components (height > 150 px, width < 120 px, one column dark
    over most of the height) in the right third, joined when in the same column (within 30 px) and
    less than 300 px apart. The cap rows are where the end pieces are widest within 60 px of the end."""
    H, W = dark.shape
    pieces = []
    for i, sl in enumerate(objs):
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        if h > 150 and w < 120 and sl[1].start > W * 0.6:
            m = lab[sl] == i + 1
            if m.sum(axis=0).max() < 0.8 * h:
                continue
            col = float(np.argmax(m.sum(axis=0))) + sl[1].start
            pieces.append((sl[0].start, sl[0].stop, col, m))
    pieces.sort(key=lambda p: p[0])
    groups = []
    for p in pieces:
        if groups and abs(p[2] - groups[-1][-1][2]) < 30 and p[0] - groups[-1][-1][1] < 300:
            groups[-1].append(p)
        else:
            groups.append([p])
    out = []
    for g in groups:
        first, last = g[0], g[-1]
        if last[1] - first[0] < 800:
            continue
        top = first[0] + int(np.argmax(first[3].sum(axis=1)[:60]))
        hl = last[1] - last[0]
        bot = last[0] + hl - 60 + int(np.argmax(last[3].sum(axis=1)[-60:]))
        out.append((top, bot, first[2]))
    out.sort()
    if len(out) != 2:
        raise ValueError("expected two scale bars, found %d" % len(out))
    return out


def _dashes(lab, objs, sizes, c_max):
    out = []
    for i, sl in enumerate(objs):
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        if 40 <= sizes[i] <= 2000 and w >= 1.4 * h and h < 40 and w < 90 and sl[1].stop < c_max:
            out.append((0.5 * (sl[1].start + sl[1].stop), 0.5 * (sl[0].start + sl[0].stop), sl[1].stop, i + 1))
    return out


def _leaders(dashes):
    """Chains of at least 3 dashes, each dash within 80 px to the right of the previous and 25 px in
    row. Returns [(end column, end row of last dash, start column, label ids)] top to bottom."""
    ds = sorted(dashes)
    used = set()
    chains = []
    for k, d in enumerate(ds):
        if k in used:
            continue
        chain = [k]
        while True:
            c, r = ds[chain[-1]][0], ds[chain[-1]][1]
            nxt = [j for j in range(len(ds)) if j not in used and j not in chain
                   and 10 < ds[j][0] - c < 80 and abs(ds[j][1] - r) < 25]
            if not nxt:
                break
            chain.append(min(nxt, key=lambda j: ds[j][0] - c))
        if len(chain) >= 3:
            used.update(chain)
            last = ds[chain[-1]]
            chains.append((float(last[2]), float(last[1]), float(ds[chain[0]][0]), [ds[j][3] for j in chain]))
    chains.sort(key=lambda q: q[1])
    return chains


def _runs(v):
    idx = np.nonzero(v)[0]
    if idx.size == 0:
        return []
    out, s = [], idx[0]
    for p, q in zip(idx[:-1], idx[1:]):
        if q - p > 1:
            out.append((s, p))
            s = q
    out.append((s, idx[-1]))
    return out


def read(image, at, mv, skip_upper_top=0):
    dark, lab, objs, sizes = _setup(image)
    (ut, ub, ucol), (lt, lb, lcol) = _bars(dark, lab, objs)
    W = dark.shape[1]
    dsh = _dashes(lab, objs, sizes, c_max=int(0.35 * W))
    leaders = _leaders(dsh)
    dash_ids = {i for q in leaders for i in q[3]}
    mid = 0.5 * (ub + lt)
    up = [q for q in leaders if q[1] < mid][skip_upper_top:]
    lo = [q for q in leaders if q[1] > mid]
    pos = sorted([float(a) for a in at if float(a) > 0], reverse=True)
    neg = sorted([float(a) for a in at if float(a) < 0], reverse=True)
    if len(pos) != len(up) or len(neg) != len(lo):
        raise ValueError("leaders found: %d upper, %d lower; at gives %d and %d"
                         % (len(up), len(lo), len(pos), len(neg)))
    # line width: median vertical run of the curves far right of the tips, in the lower panel
    cw = int(0.5 * (min(q[0] for q in lo) + lcol))
    width = float(np.median([b - a + 1 for a, b in _runs(dark[int(lt) - 20:int(lb) + 20, cw])]))
    notdash = dark & ~np.isin(lab, list(dash_ids))
    yy, xx = np.nonzero(notdash)
    res = {}
    for panel, chains, vals in (("upper", up, pos), ("lower", lo, neg)):
        top, bot = (ut, ub) if panel == "upper" else (lt, lb)
        k = mv / (bot - top)                      # mV per px
        cap_zero = bot if panel == "upper" else top
        c0 = int(min(q[0] for q in chains) - 40)
        rs = _runs(dark[:, c0])
        zr = min(rs, key=lambda z: abs(0.5 * (z[0] + z[1]) - cap_zero))
        zero = 0.5 * (zr[0] + zr[1])
        dzero = abs(zero - cap_zero)
        for (ce, re, cs, ids), q in zip(chains, vals):
            # candidates: right of the leader end, not on the resting baseline
            sel = (xx > ce + 3) & (xx < ce + 200) & (np.abs(yy - re) < 150) & (np.abs(yy - zero) > 0.8 * width)
            if not sel.any():
                res[q] = {"x": q, "y": None, "note": "no curve found right of the leader"}
                continue
            d2 = (xx[sel] - ce) ** 2 + (yy[sel] - re) ** 2
            j = int(np.argmin(d2))
            pc, pr = int(xx[sel][j]), int(yy[sel][j])
            # the tip's own stroke: the piece of the box (dark, not a dash) that holds the pixel, so
            # that curves joining further right are not taken with it
            r0b, c0b = max(pr - 80, 0), max(pc - 30, 0)
            sub = notdash[r0b:pr + 81, c0b:pc + 31]
            sl_lab, _ = ndi.label(sub)
            box = sl_lab == sl_lab[pr - r0b, pc - c0b]
            br, bc = np.nonzero(box)
            if panel == "upper":
                er = br.min() + max(pr - 80, 0)
                tip = er + 0.5 * width
            else:
                er = br.max() + max(pr - 80, 0)
                tip = er - 0.5 * width
            y = (zero - tip) * k                    # depolarization upward positive
            dpx = 3.0 + 0.5 * width + dzero + abs(tip - re)
            res[q] = {"x": q, "y": float(y), "lo": float(y - dpx * k), "hi": float(y + dpx * k),
                      "px": [float(pc), float(tip)], "px_lo": float(tip + dpx), "px_hi": float(tip - dpx),
                      "note": ("%s panel; tip edge at row %d, value half a line width (%.0f px) inside; zero %.0f "
                               "(cap %.0f); %.0f mV over %.0f px; interval: 3 px + half line + %.1f px cap-zero + "
                               "%.1f px leader-tip" % (panel, er, width, zero, cap_zero, mv, bot - top, dzero, abs(tip - re)))}
    return [res.get(float(a), {"x": float(a), "y": None, "note": "label not matched"}) for a in at]

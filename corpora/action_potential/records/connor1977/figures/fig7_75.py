# Fig. 7 (p. 91): Vm (mV) vs. t (ms) of the four-branch circuit (gA = 0) under constant current, two traces
# drawn over each other: 7.4 uA/cm^2 fires one spike, 7.5 an infinite train. They coincide up to the
# second spike of the train (about 17 ms); after it the 7.4 trace is the one that does not spike again.
# PICK gives, for windows of time, which of two separate lines is this trace ("upper"/"lower"); outside
# them one line is expected (the traces coincide, or there is only one).
#   7.4: upper from 18 to 24 ms and from 31 to 37 ms (the 7.5 trace is in its afterhyperpolarization
#   below); 7.5 (this file): lower in those windows and upper from 27 to 29.5 ms (rising to its third spike).
#
# Calibration, from the image: the 0 mV line is the longest dark row (the time axis); the Vm axis is the
# longest dark column in the left quarter, followed row by row (it is drawn slightly kinked). Vm ticks are
# marks leaving the axis to the right; the longest ones (shorter than a trace leaving the axis) on the
# regular grid about the 0 mV line are the labelled ones, every Y_STEP mV, and the 0 mV line is 0. Time
# ticks are the marks on the 0 mV line rising at least 20 px on one side (a spike crossing the line runs
# through the whole window and is not one); their spacing is the one whose slots, counted from the Vm
# axis, are best filled, and each mark is numbered from the axis, MINOR ms per slot (MINOR matched to the
# labels: the k-th mark from the axis is k MINOR ms). Both are fitted by least squares, the time fit
# renumbered against itself once; the misfit enters each interval.
# Reading: at the column of each requested time, the dark runs that do not cross the 0 mV line and lie
# below -25 mV are the traces (every requested time is between spikes, where the traces are below -40 mV;
# tick labels and the axis title stand between 0 and -25 mV). Where the printed line has a gap at that
# column (a broken or dashed trace), the nearest column within 10 px with the expected number of lines is
# used and the shift widens the interval.
import numpy as np

PICK = [(18.0, 24.0, "lower"), (27.0, 29.5, "upper"), (31.0, 37.0, "lower")]
MINOR = 2.0   # ms between successive marks on the time axis (labelled every 8 ms, 8 to 40)
Y_STEP = 20.0  # mV between the labelled Vm ticks


def _runs(m):
    m = np.concatenate([[False], np.asarray(m, bool), [False]])
    d = np.diff(m.astype(int))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0] - 1))


def _longest(m):
    r = _runs(m)
    if not r:
        return 0, (0, 0)
    a, b = max(r, key=lambda t: t[1] - t[0])
    return b - a + 1, (a, b)


def _group(v, gap=4):
    out, cur = [], []
    for c in sorted(v) + [None]:
        if cur and (c is None or c > cur[-1] + gap):
            out.append(cur)
            cur = []
        if c is not None:
            cur.append(c)
    return out


def _fit(px, vals):
    px, vals = np.asarray(px, float), np.asarray(vals, float)
    b, a = np.polyfit(vals, px, 1)
    return a, b, float(np.sqrt(np.mean((px - (a + b * vals)) ** 2)))


def calibrate(dark):
    H, W = dark.shape
    zr = max(range(H), key=lambda r: _longest(dark[r, :])[0])
    _, (zc0, zc1) = _longest(dark[zr, :])
    zrows = [r for r in range(zr - 30, zr + 30) if _longest(dark[r, zc0:zc1])[0] > 0.7 * (zc1 - zc0)]
    ztop, zbot = min(zrows), max(zrows)
    zero = 0.5 * (ztop + zbot)
    # the Vm axis, row by row
    yc = max(range(W // 4), key=lambda c: _longest(dark[:, c])[0])
    axis = {}
    for r in range(H):
        runs = [(p, q) for p, q in _runs(dark[r, max(yc - 60, 0):yc + 60]) if q - p < 40]
        if runs:
            p, q = min(runs, key=lambda t: abs(0.5 * (t[0] + t[1]) - 60))
            axis[r] = (max(yc - 60, 0) + p, max(yc - 60, 0) + q)
    rr = np.array(sorted(axis))
    right = np.array([axis[r][1] for r in rr], float)
    med = np.median(right)
    # marks leaving the axis to the right: their length beyond the axis edge (the edge itself is local)
    ext = {}
    for r in range(int(rr.min()), int(rr.max()) + 1):  # tick rows themselves are not in rr (wider than the axis)
        if abs(r - zero) < 25:
            continue
        edge = np.median(right[max(0, np.searchsorted(rr, r) - 40):np.searchsorted(rr, r) + 40])
        n, (p, q) = _longest(dark[r, int(edge) - 2:int(edge) + 120])
        if p <= 3 and n < 100:  # longer runs are a trace leaving the axis, not a tick
            ext[r] = n
    longest = max(ext.values())
    major = [r for r, n in ext.items() if n >= 0.7 * longest]
    cand = [0.5 * (g[0] + g[-1]) for g in _group(major) if g[-1] - g[0] < 30]
    step = np.median(np.diff(sorted(cand + [zero])))
    # keep the marks on the regular grid about the 0 mV line (one per grid step, the nearest)
    best = {}
    for r in cand:
        k = round((zero - r) / step)
        off = abs(r - (zero - k * step))
        if k != 0 and off < 0.12 * step and (k not in best or off < best[k][1]):
            best[k] = (r, off)
    yt = [best[k][0] for k in sorted(best)] + [zero]
    yv = [Y_STEP * k for k in sorted(best)] + [0.0]
    ya, yb, yrms = _fit(yt, yv)
    # time marks on the 0 mV line: length above and below it
    lens = {}
    for c in range(int(med) + 60, zc1 - 2):
        up = _longest(dark[ztop - 80:ztop, c][::-1])
        dn = _longest(dark[zbot + 1:zbot + 80, c])
        u = up[0] if up[1][0] <= 2 else 0
        d = dn[0] if dn[1][0] <= 2 else 0
        if u < 75 and d < 75:  # a trace crossing the line (a spike) runs through the whole window
            lens[c] = (u, d)
    # every mark on the line (major or minor, on either side), evenly spaced every MINOR ms, numbered from
    # the Vm axis as t = 0
    marks = [c for c, (u, d) in lens.items() if max(u, d) >= 20]
    xt = sorted(0.5 * (g[0] + g[-1]) for g in _group(marks) if g[-1] - g[0] < 40)
    near = [r for r in axis if 25 < abs(r - zero) < 100]
    origin = float(np.median([0.5 * (axis[r][0] + axis[r][1]) for r in near]))
    # the spacing: the one whose slots from the origin are best filled (marks beside a spike are extra;
    # a slot is filled when a mark lies within 8% of the spacing; empty slots count against)
    xa_ = np.array(xt)
    best_s, best_score = None, -1e9
    for s in np.arange(40.0, (xt[-1] - origin) / 1.5, 0.5):
        K = int(np.floor((xt[-1] - origin) / s + 0.5))
        slots = origin + s * np.arange(1, K + 1)
        hits = int(sum(np.min(np.abs(xa_ - c)) < 0.08 * s for c in slots))
        score = hits - 0.5 * (K - hits)
        if score >= best_score:
            best_s, best_score = s, score
    sp = best_s
    # number the marks from the origin, then refit and renumber against the fit (the spacing drifts a
    # little along the axis); one mark per slot, the nearest (marks beside a spike can be doubled)
    a0, b0, tol = origin, sp, 0.3
    for _ in range(4):
        best = {}
        for x in xt:
            k = round((x - a0) / b0)
            off = abs(x - (a0 + k * b0))
            if k >= 1 and off < tol * b0 and (k not in best or off < best[k][1]):
                best[k] = (x, off)
        keep = [best[k][0] for k in sorted(best)]
        ks = sorted(best)
        b0, a0 = np.polyfit(ks, keep, 1)
        tol = 0.15
    xv = [MINOR * k for k in ks]
    xa, xb, xrms = _fit(keep, xv)
    return dict(xa=xa, xb=xb, xrms=xrms, nx=len(keep), ya=ya, yb=yb, yrms=yrms, ny=len(yt),
                ztop=ztop, zbot=zbot, axis_right=med, xt=list(zip(keep, xv)), yt=list(zip(yt, yv)),
                marks=[(round(x), lens[int(x)]) for x in xt if int(x) in lens], origin=origin, sp=sp)


def _pick(t):
    for a, b, which in PICK:
        if a <= t <= b:
            return which
    return None


def read(image, at):
    img = np.asarray(image)
    gray = img[..., :3].mean(axis=2) if img.ndim == 3 else img.astype(float)
    dark = gray < 128
    cal = calibrate(dark)
    e_cal = np.hypot(cal["xrms"], cal["yrms"])

    def lines(c):
        runs = [(p, q) for p, q in _runs(dark[:, c]) if not (p <= cal["zbot"] and q >= cal["ztop"])]
        runs = [(p, q) for p, q in runs if 6 <= q - p < 150]
        return [(p, q) for p, q in runs if (0.5 * (p + q) - cal["ya"]) / cal["yb"] < -25.0]

    res = []
    for t in at:
        c0 = int(round(cal["xa"] + cal["xb"] * t))
        which = _pick(t)
        want = 2 if which else 1
        for k in [0, -1, 1, -2, 2, -3, 3, -4, 4, -5, 5, -6, 6, -7, 7, -8, 8, -9, 9, -10, 10]:
            runs = lines(c0 + k)
            if len(runs) == want:
                break
        c = c0 + k
        if len(runs) != want:
            res.append({"x": float(t), "y": None, "px": [float(c0), float(cal["zbot"])],
                        "note": f"{len(runs)} lines in this column, {want} expected"})
            continue
        p, q = runs[0] if (which in (None, "upper")) else runs[1]
        r = 0.5 * (p + q)
        y = (r - cal["ya"]) / cal["yb"]
        e_px = 2 * np.sqrt((0.25 * (q - p + 1)) ** 2 + e_cal ** 2) + abs(k)
        e = abs(e_px / cal["yb"])
        res.append({"x": float(t), "y": float(y), "lo": float(y - e), "hi": float(y + e),
                    "px": [float(c), float(r)], "px_lo": float(r + e_px), "px_hi": float(r - e_px),
                    "note": f"line {q - p + 1} px{', ' + which if which else ''}"
                            f"{f', read {k} px aside (gap in the line)' if k else ''}; x fit {cal['nx']} ticks rms "
                            f"{cal['xrms']:.1f} px, y fit {cal['ny']} ticks rms {cal['yrms']:.1f} px"})
    return res

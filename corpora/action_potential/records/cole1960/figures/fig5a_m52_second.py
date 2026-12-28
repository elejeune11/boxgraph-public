"""Second, independent reading of Fig. 5a (p. 7): the record after the prepulse to -52 mv.

Own crop (panel a, 1100 dpi) and own calibration, all from the image:
  - the time axis is the long rule under the records; a straight line through its middle gives the
    tilt of the panel;
  - time from the three marks hanging under that rule (labelled 0, 0.5, 1.0 msec), one straight
    line through the three, positions measured along the rule;
  - current from the two dashes left of the records (labelled 10 and 5 ma/cm^2), measured
    perpendicular to the rule;
  - along the line of each current level (parallel to the rule) the rising records are separate
    strokes after the early transient; the -52 mv record is the first of them (its label leader
    ends on the leftmost rising record). Its middle is taken from a straight line through the
    stroke's middles over a band of rows about the level.
"""
import numpy as np
from scipy import ndimage as ndi

TICK_T = [0.0, 0.5, 1.0]      # printed labels under the three time marks, msec
DASH_I = [10.0, 5.0]          # printed labels at the two dashes, top to bottom, ma/cm^2
BAND = 14                     # px on each side of a level used for the stroke's line


def _runs(v):
    idx = np.flatnonzero(v)
    if not len(idx):
        return []
    cut = np.flatnonzero(np.diff(idx) > 1)
    starts = np.r_[idx[0], idx[cut + 1]]
    stops = np.r_[idx[cut], idx[-1]]
    return list(zip(starts.tolist(), stops.tolist()))


def calibrate(image):
    g = np.asarray(image, dtype=float)[..., :3].mean(axis=2)
    ink, paper = np.percentile(g, 1), np.percentile(g, 50)
    dark = g < 0.5 * (ink + paper)
    H, W = dark.shape

    # the time axis: the row of the lower third with most ink, then the stroke's middle by column
    low = 2 * H // 3
    r0 = low + int(np.argmax(dark[low:].sum(axis=1)))
    top = r0 - 45
    cols, tops, bots = [], [], []
    for c in range(W):
        rr = [(a + top, b + top) for a, b in _runs(dark[top:r0 + 75, c])]
        rr = [(a, b) for a, b in rr if a <= r0 + 12 and b >= r0 - 12]
        if not rr:
            continue
        a, b = max(rr, key=lambda ab: ab[1] - ab[0])
        cols.append(c)
        tops.append(a)
        bots.append(b)
    cols, tops, bots = np.array(cols), np.array(tops, float), np.array(bots, float)
    thick = bots - tops + 1
    mids = 0.5 * (tops + bots)
    plain = thick < np.median(thick) + 6          # columns without a mark hanging from the rule
    s, r_ax = np.polyfit(cols[plain], mids[plain], 1)   # row = r_ax + s * col
    for _ in range(2):
        res = mids - (r_ax + s * cols)
        keep = plain & (np.abs(res) < 2.5 * np.std(res[plain]) + 1)
        s, r_ax = np.polyfit(cols[keep], mids[keep], 1)
    half = 0.5 * float(np.median(thick[plain]))
    norm = float(np.hypot(1.0, s))

    def along(c, r):      # position along the rule, px
        return (c + s * r) / norm

    def across(c, r):     # position perpendicular to the rule, px (grows downward)
        return (r - s * c) / norm

    # the time marks: columns where the ink reaches well below the rule
    hang = bots - (r_ax + s * cols + half)
    mark = cols[hang > 3 * half + 6]
    groups = np.split(mark, np.flatnonzero(np.diff(mark) > 8) + 1)
    groups = [gp for gp in groups if len(gp) >= 4]
    if len(groups) != len(TICK_T):
        raise ValueError(f"expected {len(TICK_T)} time marks, found {len(groups)}")
    tick_c = [0.5 * (gp[0] + gp[-1]) for gp in groups]
    tick_p = np.array([along(c, r_ax + s * c) for c in tick_c])
    bt, at = np.polyfit(tick_p, TICK_T, 1)       # t = at + bt * p
    t_misfit = float(np.max(np.abs(at + bt * tick_p - np.array(TICK_T))))

    # the current dashes: short wide strokes left of the 0 mark, above the rule
    lab, _ = ndi.label(dark)
    dashes = []
    for i, sl in enumerate(ndi.find_objects(lab)):
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        if sl[1].stop <= tick_c[0] + 2 and sl[0].stop < r0 - 60 and w >= 30 and w >= 2.5 * h and h >= 6:
            rr, cc = np.nonzero(lab[sl] == i + 1)
            dashes.append((float(sl[0].start + rr.mean()), float(sl[1].start + cc.mean()), float(h)))
    dashes.sort()
    if len(dashes) != len(DASH_I):
        raise ValueError(f"expected {len(DASH_I)} current dashes, found {len(dashes)}")
    q = np.array([across(c, r) for r, c, _ in dashes])
    bi = (DASH_I[1] - DASH_I[0]) / (q[1] - q[0])  # ma/cm^2 per px (negative: up is larger)
    ai = DASH_I[0] - bi * q[0]
    dash_allow = 0.5 * float(np.mean([h for _, _, h in dashes]))   # px across

    return dict(dark=dark, s=float(s), r_ax=float(r_ax), norm=norm, at=float(at), bt=float(bt),
                ai=float(ai), bi=float(bi), t_misfit=t_misfit, dash_allow=dash_allow,
                tick_c=tick_c, tick_p=tick_p.tolist(), dashes=dashes, half=half)


def strokes_on_level(cal, level, dq=0.0):
    """Runs of ink along the line of one current level (parallel to the rule), and the line's offset."""
    dark = cal["dark"]
    H, W = dark.shape
    q = (level - cal["ai"]) / cal["bi"] + dq
    cc = np.arange(W)
    rr = np.rint(q * cal["norm"] + cal["s"] * cc).astype(int)
    ok = (rr >= 0) & (rr < H)
    v = np.zeros(W, bool)
    v[ok] = dark[rr[ok], cc[ok]]
    return _runs(v), q


def time_of(cal, c, r):
    return cal["at"] + cal["bt"] * (c + cal["s"] * r) / cal["norm"]


def first_record(cal, level):
    """The first rising record on the level's line: (col, row, half width px, cols per px across, scatter)."""
    # on the level itself: leave out the early transient (strokes that begin within three tenths
    # of the way from the 0 mark to the 0.5 mark; the records come later and the transient ends
    # well before) and take the first stroke after it
    runs, q = strokes_on_level(cal, level, 0)
    rising = [(a, b) for a, b in runs
              if time_of(cal, a, q * cal["norm"] + cal["s"] * a) > 0.15 and b - a >= 3]
    if not rising:
        return None
    a0, b0 = rising[0]
    out = [(0, 0.5 * (a0 + b0), b0 - a0 + 1)]
    # then follow that stroke line by line above and below the level
    for step in (-1, 1):
        prev, w0 = 0.5 * (a0 + b0), b0 - a0 + 1
        for n in range(1, BAND + 1):
            runs, _ = strokes_on_level(cal, level, step * n)
            if not runs:
                continue
            a, b = min(runs, key=lambda ab: abs(0.5 * (ab[0] + ab[1]) - prev))
            if abs(0.5 * (a + b) - prev) > w0 or b - a + 1 < 0.5 * w0:
                continue                         # a break in the stroke on this line
            prev = 0.5 * (a + b)
            out.append((step * n, prev, b - a + 1))
    if len(out) < BAND:
        return None
    dq = np.array([o[0] for o in out], float)
    mid = np.array([o[1] for o in out])
    wid = np.array([o[2] for o in out], float)
    k, c_at = np.polyfit(dq, mid, 1)
    res = mid - (c_at + k * dq)
    if np.max(np.abs(res)) > 0.6 * np.median(wid) + 2:
        return None                              # the band holds more than one stroke
    q0 = (level - cal["ai"]) / cal["bi"]
    row = q0 * cal["norm"] + cal["s"] * c_at
    return float(c_at), float(row), 0.5 * float(np.median(wid)), float(k), float(np.std(res))


def read(image, at):
    cal = calibrate(image)
    out = []
    for level in at:
        hit = first_record(cal, float(level))
        if hit is None:
            out.append({"x": float(level), "y": None,
                        "note": "the first rising record is not one clear stroke on this level"})
            continue
        c, r, halfw, k, scatter = hit
        t = time_of(cal, c, r)
        t_flat = cal["at"] + cal["bt"] * c       # the same point with the tilt ignored
        px_ms = abs(cal["bt"])
        err = (cal["t_misfit"]                                  # the three marks against one line
               + halfw * px_ms                                  # half the stroke
               + abs(k) * cal["dash_allow"] * px_ms             # half a dash, through the slope
               + abs(t - t_flat)                                # the whole tilt correction
               + 2 * scatter * px_ms)                           # roughness of the stroke
        out.append({"x": float(level), "y": float(t), "lo": float(t - err), "hi": float(t + err),
                    "px": [float(c), float(r)],
                    "note": (f"-52 mv record, first rising stroke on the level; marks misfit "
                             f"{cal['t_misfit']:.4f} ms, half stroke {halfw:.1f} px")})
    return out

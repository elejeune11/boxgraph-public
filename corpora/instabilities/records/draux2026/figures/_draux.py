"""Shared reading code for the plots of draux2026 (PDF pp. 2-4).

Calibration, from the image: every plot is drawn in a full rectangular frame, found as the
outermost long dark rows and columns. Tick marks stand inward from the left and bottom frame
sides; the labelled majors are the longest ones. Each axis is fitted (linear, or log10 for the
log axes) through the labelled majors found and the frame sides that carry a printed label
(Fig. 2: k-bar 0 and 2.5, sigma-bar -2 and 4; Fig. 3(a): x 10^-1 and 10^7, y 10^-2 at the
bottom; Fig. 3(b): x 10^0 and 10^6, y 10^0 and 10^3; Fig. 1(e): x 10^-2 at the left, y 10^-1
and 10^1; Fig. 1(f): y 0.2 at the bottom). The labels are matched to the ticks in order, as
printed on the page. The rms misfit of each fit is kept and widens every interval.

Curves are followed column by column in a colour mask (trace); markers are found as blobs of
their fill colour (blobs).
"""
import numpy as np
from scipy import ndimage as ndi


def groups(idx):
    out = []
    for c in idx:
        if out and c - out[-1][-1] <= 1:
            out[-1].append(int(c))
        else:
            out.append([int(c)])
    return out


def dark(image, thr=110):
    g = image[..., :3].astype(float).mean(axis=2)
    return g < thr


def frame(dk, frac=0.85):
    """Inner edge of each frame side: (top, bottom, left, right)."""
    rowfrac = dk.mean(axis=1)
    colfrac = dk.mean(axis=0)
    rows = np.where(rowfrac > frac * rowfrac.max())[0]
    cols = np.where(colfrac > frac * colfrac.max())[0]
    rg, cg = groups(rows), groups(cols)
    if len(rg) < 2 or len(cg) < 2:
        raise RuntimeError(f"frame not found: rows {rg}, cols {cg}")
    return rg[0][-1] + 1, rg[-1][0] - 1, cg[0][-1] + 1, cg[-1][0] - 1


def _tick_runs(lens, offset):
    idx = np.where(lens >= 8)[0]
    return [(offset + (g[0] + g[-1]) / 2.0, int(lens[g].max())) for g in groups(idx)]


def ticks(dk, fr, side, maxlen=120):
    """Tick marks inward from the left or bottom frame side: [(centre px, length)]."""
    top, bottom, left, right = fr
    if side == "left":
        rng = range(top + 3, bottom - 3)
        lens = np.array([_run(dk[r, left:left + maxlen]) for r in rng])
        return _tick_runs(lens, top + 3)
    rng = range(left + 3, right - 3)
    lens = np.array([_run(dk[bottom::-1, c][:maxlen]) for c in rng])
    return _tick_runs(lens, left + 3)


def _run(v):
    n = 0
    while n < len(v) and v[n]:
        n += 1
    return n


def majors(tk, min_len):
    return [p for p, n in tk if min_len <= n < 100]


class Axis:
    """Linear: value = a*px + b. Log: log10(value) = a*px + b."""

    def __init__(self, px, vals, log):
        self.log = log
        px = np.asarray(px, float)
        v = np.log10(np.asarray(vals, float)) if log else np.asarray(vals, float)
        self.a, self.b = np.polyfit(px, v, 1)
        res = v - (self.a * px + self.b)
        self.rms = float(np.sqrt(np.mean(res ** 2))) if len(px) > 2 else 0.0
        self.rms_px = self.rms / abs(self.a)
        self.n = len(px)

    def val(self, p):
        v = self.a * p + self.b
        return float(10 ** v) if self.log else float(v)

    def px(self, val):
        v = np.log10(val) if self.log else val
        return float((v - self.b) / self.a)


def colour_mask(image, rgb, tol):
    d = image[..., :3].astype(float) - np.asarray(rgb, float)
    return np.sqrt((d ** 2).sum(axis=2)) < tol


def col_runs(col):
    idx = np.where(col)[0]
    return [(g[0], g[-1]) for g in groups(idx)]


def trace(mask, c0, c1, r0, r1, seed_row=None, tol=40, maxgap=120, start_pick="single"):
    """Follow a curve in `mask` from column c0 towards c1 (either direction), rows r0..r1.
    Starts at the first column with exactly one run (or the run nearest seed_row).
    Returns {col: (centre_row, half_length, ambiguous)} and the median line thickness."""
    step = 1 if c1 > c0 else -1
    c = c0
    while True:
        runs = col_runs(mask[r0:r1, c])
        runs = [(a + r0, b + r0) for a, b in runs if b - a >= 3]
        if seed_row is not None and runs:
            a, b = min(runs, key=lambda ab: abs((ab[0] + ab[1]) / 2 - seed_row))
            if abs((a + b) / 2 - seed_row) < 150:
                break
        elif seed_row is None and len(runs) == 1:
            a, b = runs[0]
            break
        c += step
        if (c - c1) * step > 0:
            raise RuntimeError("no start column for the trace")
    pts = {c: ((a + b) / 2.0, (b - a + 1) / 2.0, False)}
    hist = [(c, (a + b) / 2.0)]
    thick = [b - a + 1]
    last = c
    for c in range(c + step, c1, step):
        if len(hist) >= 2:
            k = max(0, len(hist) - 40)
            cs = np.array([h[0] for h in hist[k:]], float)
            rs = np.array([h[1] for h in hist[k:]], float)
            sl = np.polyfit(cs, rs, 1)[0] if np.ptp(cs) > 0 else 0.0
            pred = hist[-1][1] + sl * (c - hist[-1][0])
        else:
            sl = 0.0
            pred = hist[-1][1]
        runs = [(a + r0, b + r0) for a, b in col_runs(mask[r0:r1, c])]
        best = None
        for a, b in runs:
            d = 0.0 if a <= pred <= b else min(abs(a - pred), abs(b - pred))
            if best is None or d < best[0]:
                best = (d, a, b)
        gap = abs(c - last)
        if best is None or best[0] > tol + abs(sl) * 2 + 0.3 * gap:
            if gap > maxgap:
                break
            continue
        _, a, b = best
        n = b - a + 1
        base = float(np.median(thick[:300]))
        expect = base + abs(sl) * 1.0 + base * abs(sl)
        if len(thick) > 30 and n > 2.0 * expect + 10:
            pts[c] = (pred, n / 2.0, True)  # something drawn over the line: keep the prediction
        else:
            pts[c] = ((a + b) / 2.0, n / 2.0, False)
            hist.append((c, (a + b) / 2.0))
            thick.append(n)
        last = c
    return pts, float(np.median(thick[:300]))


def value_at(pts, col, maxgap=120):
    """Row of the traced curve at column col: (row, half, gap, note)."""
    ci = int(round(col))
    if ci in pts and not pts[ci][2]:
        return pts[ci][0], pts[ci][1], 0, ""
    good = sorted(c for c in pts if not pts[c][2])
    left = [c for c in good if c < ci]
    right = [c for c in good if c > ci]
    if not left or not right or right[0] - left[-1] > maxgap:
        return None, None, None, "no curve found near this column"
    cl, cr = left[-1], right[0]
    row = pts[cl][0] + (pts[cr][0] - pts[cl][0]) * (ci - cl) / (cr - cl)
    return row, max(pts[cl][1], pts[cr][1]), cr - cl, f"interpolated across a gap of {cr - cl} px"


def read_traced(pts, xa, ya, at, extra_note=""):
    out = []
    good = sorted(c for c in pts if not pts[c][2])
    for x in at:
        col = xa.px(float(x))
        row, half, gap, note = value_at(pts, col)
        if row is None:
            out.append({"x": float(x), "y": None, "note": note})
            continue
        near = [c for c in good if abs(c - col) <= 25]
        sl = abs(np.polyfit(near, [pts[c][0] for c in near], 1)[0]) if len(near) >= 3 else 0.0
        dpx = half + 2 + 2 * ya.rms_px + sl * 2 * xa.rms_px + sl * 0.25 * gap
        y = ya.val(row)
        a_, b_ = ya.val(row + dpx), ya.val(row - dpx)
        lo, hi = min(a_, b_), max(a_, b_)
        out.append({"x": float(x), "y": y, "lo": lo, "hi": hi, "px": [col, row],
                    "px_lo": row - dpx, "px_hi": row + dpx,
                    "note": (note + "; " if note else "") + f"x rms {xa.rms_px:.1f} px, y rms {ya.rms_px:.1f} px"
                    + extra_note})
    if DEBUG:
        raise RuntimeError("DEBUG " + "; ".join(
            f"{r['x']:g}: " + (f"{r['y']:.4g} [{r['lo']:.4g},{r['hi']:.4g}] px {r['px'][0]:.0f},{r['px'][1]:.0f}"
                               if r['y'] is not None else r['note']) for r in out)
            + f" | traced cols {min(pts)}-{max(pts)} n={len(pts)} amb={sum(1 for v in pts.values() if v[2])}")
    return out


DEBUG = False  # True makes every reading raise with its values, for checking through the validator


def blobs(mask, open_r=0, min_area=50, fill=True):
    """Connected blobs of a mask (holes filled, opened by a disc of radius open_r):
    [(col, row, area, half_width, half_height)]."""
    m = ndi.binary_fill_holes(mask) if fill else mask
    if open_r > 0:
        yy, xx = np.mgrid[-open_r:open_r + 1, -open_r:open_r + 1]
        st = (yy ** 2 + xx ** 2) <= open_r * open_r
        m = ndi.binary_opening(m, structure=st)
    lab, n = ndi.label(m)
    out = []
    for i, sl in enumerate(ndi.find_objects(lab)):
        sub = lab[sl] == i + 1
        area = int(sub.sum())
        if area < min_area:
            continue
        rr, cc = np.nonzero(sub)
        out.append((float(cc.mean() + sl[1].start), float(rr.mean() + sl[0].start), area,
                    (sl[1].stop - sl[1].start) / 2.0, (sl[0].stop - sl[0].start) / 2.0))
    return out


def palette(image, box, n=14):
    c0, r0, c1, r1 = box
    sub = image[r0:r1, c0:c1, :3].astype(int)
    q = (sub // 16) * 16 + 8
    flat = q.reshape(-1, 3)
    sat = flat.max(1) - flat.min(1)
    flat = flat[sat > 50]
    if len(flat) == 0:
        return []
    keys, counts = np.unique(flat, axis=0, return_counts=True)
    order = np.argsort(-counts)[:n]
    return [(tuple(int(x) for x in keys[i]), int(counts[i])) for i in order]


def probe(image):
    dk = dark(image)
    fr = frame(dk)
    top, bottom, left, right = fr
    tl = ticks(dk, fr, "left")
    tb = ticks(dk, fr, "bottom")
    pal = palette(image, (left + 5, top + 5, right - 5, bottom - 5))
    raise RuntimeError(f"shape {image.shape}; frame {fr}; left ticks {[(round(a), b) for a, b in tl]}; "
                       f"bottom ticks {[(round(a), b) for a, b in tb]}; palette {pal}")

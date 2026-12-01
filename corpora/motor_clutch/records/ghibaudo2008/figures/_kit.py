"""Shared reading code for the data figures of Ghibaudo et al. 2008 (black-and-white plots, framed).

Each reading file (figures/<reading id>.py) holds a CONFIG dict and calls a reader below. The
reading file pins this file's SHA-256, because the build caches a reading by the bytes of the
reading file only.

Everything is found in the image. Typed in are only the printed tick labels that the found tick
marks are matched to (in order), which kind of marker is read, and the size of the opening used to
separate markers from thinner lines.

Calibration (`calibrate`)
- ink: pixels darker than halfway between paper and the darkest ink (grey markers are a second
  class: darker than paper but lighter than black ink, see `grey`).
- frame: the rows and columns whose longest dark run covers at least half the image; the lowest
  group of rows is the x axis line, the leftmost group of columns the y axis line.
- ticks: short dark stubs that start at an axis line and point into the plot (or out of it, when
  `ticks_out` is set): for each column (x) or row (y), the length of the dark run leaving the
  axis line. Positions with a run of `tick_len` (min, max) are grouped; groups wider than
  `tick_w` (a marker or a slanted line touching the axis) are dropped, as are stubs with ink
  attached to the axis just beside them. If more stubs than labels remain (a dash of a dashed
  line touching the axis, hatching of a bar touching it), the widest evenly spaced set is kept. The stubs are matched in order to
  the printed labels; if one is hidden (a line runs into the axis over it), the others are placed
  on the smallest spacing found, the first stub being the first label. A histogram without x
  ticks (`x_frame`) is calibrated by the centre lines of its left and right frame lines, under
  which the end labels are printed. Where a bar touching the y axis hides its lower ticks
  (`y_top_and_axis`), y is calibrated by the topmost tick (the last label) and the centre of the
  x axis line (labelled 0). A straight-line fit
  gives value per pixel; the misfit is the largest residual in pixels.

Markers (`read_points`)
- the ink mask inside the frame (inset by the frame thickness), holes filled (open circles), then
  a morphological opening with a square of side `open_px`: thinner things (error bar stems,
  caps, the fitted line, the dashed plateau) vanish, markers stay.
- each remaining component whose bounding box is about the marker size `marker_px` (0.6-1.6x)
  and roughly square is a marker; its centre is the centre of its bounding box. A component
  wider than 1.4x or taller than 1.6x the marker size is several overlapping markers: it cannot
  be separated and is left out of the reading.
- interval of the centre: +-(2 px + the y misfit + half the difference between the box's height
  and width: a marker box that is not square is partly merged with a line or partly cut) in
  rows, converted to values.
- error bars: from the marker's edge, along its centre column (a band of +-3 px), up and down
  while ink continues (gaps up to 2 px are bridged). The bar ends at the cap: the farthest group
  of rows where the dark run through the stem column is wider than 1.6x the stem width and
  extends on both sides of the stem; the end is that group's centre row. If no cap is found the
  end is the last ink row, and the outer interval is widened by the stem length beyond the
  last wide run (the stem may have run into another line). A bar that does not leave the marker
  is reported as at most the marker (its edge). Error bars are walked in the markers' own ink
  (black, or grey for grey markers). When two markers stand in one column their stems overlap
  and the caps cannot be assigned: no bar is reported for either.
- `black_max`: where grey markers share the plot, black markers are read from pixels darker than
  this grey level only; `marker: grey` reads the grey markers (grey level within `grey`).
"""
import numpy as np
from scipy import ndimage as ndi


# ---------------------------------------------------------------- masks
def gray(img):
    return np.asarray(img)[..., :3].astype(float).mean(axis=2)


def ink(img):
    g = gray(img)
    paper = float(np.percentile(g, 60))
    darkest = float(np.percentile(g, 0.5))
    return g < (paper + darkest) / 2


def grey(img, lo=60, hi=200):
    """Mid-grey ink (neither paper nor black)."""
    g = gray(img)
    return (g > lo) & (g < hi)


def _groups(idx):
    out, cur = [], []
    for i in list(idx) + [None]:
        if cur and (i is None or i != cur[-1] + 1):
            out.append(cur)
            cur = []
        if i is not None:
            cur.append(i)
    return out


def _longest(v):
    best, run = 0, 0
    for x in v:
        run = run + 1 if x else 0
        best = max(best, run)
    return best


# ---------------------------------------------------------------- calibration
class Axis:
    def __init__(self, px, vals):
        px, vals = np.asarray(px, float), np.asarray(vals, float)
        self.b, self.a = np.polyfit(px, vals, 1)
        self.misfit = float(np.max(np.abs(px - (vals - self.a) / self.b))) if len(px) > 2 else 0.5
        self.misfit = max(self.misfit, 0.5)

    def v(self, p):
        return float(self.a + self.b * p)

    def per_px(self):
        return abs(float(self.b))


def frame(d):
    H, W = d.shape
    rows = [r for r in range(H) if _longest(d[r]) >= 0.5 * W]
    cols = [c for c in range(W) if _longest(d[:, c]) >= 0.5 * H]
    rg, cg = _groups(rows), _groups(cols)
    bottom, top = rg[-1], rg[0]
    left, right = cg[0], cg[-1]
    return dict(top=top, bottom=bottom, left=left, right=right)


def _ticks(lengths, lo, hi, maxw):
    pos = [p for p, n in sorted(lengths.items()) if lo <= n <= hi]
    out = []
    for g in _groups(pos):
        # a tick stands alone: just beside it the axis line has nothing attached
        if len(g) <= maxw and lengths.get(g[0] - 14, 0) < lo and lengths.get(g[-1] + 14, 0) < lo:
            out.append((g[0] + g[-1]) / 2.0 + 0.5)
    return out


def _run_from(line):
    k = 0
    while k < 3 and k < len(line) and not line[k]:
        k += 1
    n = 0
    while k + n < len(line) and line[k + n]:
        n += 1
    return n


def _evenly(pos, n):
    """When more stubs than labels are found (a dashed line or a marker touching the axis), keep
    the n that are most evenly spaced (labels are evenly spaced on these linear axes)."""
    if len(pos) <= n or n < 2:
        return pos
    from itertools import combinations
    # among the sets that are evenly spaced (misfit within 2 px or 2% of the spacing), the widest
    # (hatching touching the axis makes closely spaced stubs)
    best, key = None, None
    for sub in combinations(pos, n):
        k = np.arange(n)
        p = np.polyfit(k, sub, 1)
        e = float(np.max(np.abs(np.polyval(p, k) - np.asarray(sub))))
        even = e <= max(2.0, 0.02 * abs(p[0]))
        kk = (even, abs(p[0]) if even else -e)
        if key is None or kk > key:
            best, key = list(sub), kk
    return best


def _match(pos, labels, name):
    """Pair tick positions (in label order) with the printed labels. When a tick is hidden (a
    line runs into the axis over it), the others are placed by the smallest spacing found: the
    first tick found must be the first label."""
    if len(pos) == len(labels):
        return list(pos), list(labels)
    if len(pos) < 3 or len(pos) > len(labels):
        raise RuntimeError(f"found {len(pos)} {name} ticks at {pos}, expected {len(labels)}")
    diffs = np.abs(np.diff(pos))
    step = float(diffs.min())
    idx = [int(round(abs(p - pos[0]) / step)) for p in pos]
    fit = np.polyfit(idx, pos, 1)
    res = np.abs(np.polyval(fit, idx) - np.asarray(pos))
    if max(idx) >= len(labels) or float(res.max()) > 0.05 * step:
        raise RuntimeError(f"{name} ticks at {pos} are not on one spacing")
    return list(pos), [labels[i] for i in idx]


def calibrate(img, cfg):
    d = ink(img)
    f = frame(d)
    lo, hi = cfg.get("tick_len", (12, 70))
    maxw = cfg.get("tick_w", 20)
    b0, b1 = f["bottom"][0], f["bottom"][-1]
    l0, l1 = f["left"][0], f["left"][-1]
    c_from, c_to = l1 + 3, f["right"][0] - 2
    r_from, r_to = f["top"][-1] + 3, b0 - 2
    if cfg.get("x_ticks_out"):
        xl = {c: _run_from(d[b1 + 1:, c]) for c in range(c_from, c_to)}
    else:
        xl = {c: _run_from(d[:b0, c][::-1]) for c in range(c_from, c_to)}
    if cfg.get("y_ticks_out"):
        yl = {r: _run_from(d[r, :l0][::-1]) for r in range(r_from, r_to)}
    else:
        yl = {r: _run_from(d[r, l1 + 1:]) for r in range(r_from, r_to)}
    xt = _ticks(xl, lo, hi, maxw)
    yt = _ticks(yl, lo, hi, maxw)
    if cfg.get("y_top_and_axis"):
        # the lower ticks are hidden behind a bar touching the y axis: the topmost tick (the last
        # label) and the x axis line (labelled 0) calibrate y
        yt = [((f["bottom"][0] + f["bottom"][-1] + 1) / 2.0), min(yt)][::-1]
        cfg = dict(cfg, ylabels=[0, cfg["ylabels"][-1]])
    yt = _evenly(yt, len(cfg["ylabels"]))
    if "x_frame" in cfg:
        # no x ticks: the labels printed under the left and right frame lines mark them
        xp = [(f["left"][0] + f["left"][-1] + 1) / 2.0, (f["right"][0] + f["right"][-1] + 1) / 2.0]
        xv = list(cfg["x_frame"])
    else:
        xt = _evenly(xt, len(cfg["xlabels"]))
        xp, xv = _match(xt, cfg["xlabels"], "x")
    yp, yv = _match(yt[::-1], cfg["ylabels"], "y")  # rows grow downwards: labels bottom to top
    xa = Axis(xp, xv)
    ya = Axis(yp, yv)
    box = (l1 + 1, f["top"][-1] + 1, f["right"][0], b0)
    return d, xa, ya, box, f


# ---------------------------------------------------------------- markers
def _bar_end(d, cx, start, step, stop, stem_w):
    """Walk from row `start` in direction `step` along column cx while ink continues.
    Returns (end_row, cap_found, last_ink_row)."""
    H, W = d.shape
    c0, c1 = max(cx - 3, 0), min(cx + 4, W)
    r, gap, last = start, 0, None
    runs = []
    while 0 <= r < H and r != stop:
        if d[r, c0:c1].any():
            last, gap = r, 0
            # the run through the stem column
            row = d[r]
            cc = c0 + int(np.argmax(row[c0:c1]))
            a = cc
            while a > 0 and row[a - 1]:
                a -= 1
            b = cc
            while b < W - 1 and row[b + 1]:
                b += 1
            runs.append((r, a, b))
        else:
            gap += 1
            if gap > 2:
                break
        r += step
    if last is None:
        return None, False, None
    # the stem: the median run; a cap is wider and sticks out on both sides of it
    sa = float(np.median([a for _, a, _ in runs]))
    sb = float(np.median([b for _, _, b in runs]))
    sw = sb - sa + 1
    wide = [r for r, a, b in runs if (b - a + 1) >= 1.6 * sw and a <= sa - 3 and b >= sb + 3]
    if wide:
        # the farthest group of wide rows
        gs = _groups(sorted(wide))
        g = gs[-1] if step > 0 else gs[0]
        return (g[0] + g[-1]) / 2.0, True, last
    return float(last), False, last


def _stem_width(d, cx, r0, r1):
    ws = []
    for r in range(min(r0, r1), max(r0, r1)):
        row = d[r]
        if not row[cx]:
            continue
        a = b = cx
        while a > 0 and row[a - 1]:
            a -= 1
        while b < len(row) - 1 and row[b + 1]:
            b += 1
        ws.append(b - a + 1)
    return float(np.median(ws)) if ws else 0.0


def read_points(img, at, cfg):
    d, xa, ya, box, f = calibrate(img, cfg)
    c0, r0, c1, r1 = box
    inset = cfg.get("inset", 6)
    if cfg.get("marker") == "grey":
        m = grey(img, *cfg.get("grey", (60, 200)))
    elif "black_max" in cfg:
        m = gray(img) < cfg["black_max"]  # black ink only, where grey markers share the plot
    else:
        m = d.copy()
    inner = np.zeros_like(m)
    inner[r0 + inset:r1 - inset, c0 + inset:c1 - inset] = m[r0 + inset:r1 - inset, c0 + inset:c1 - inset]
    if cfg.get("fill", False):
        inner = ndi.binary_fill_holes(inner)
    s = cfg["open_px"]
    op = ndi.binary_opening(inner, structure=np.ones((s, s), bool))
    lab, n = ndi.label(op)
    mp = cfg["marker_px"]
    out = []
    for sl in ndi.find_objects(lab):
        ex = cfg.get("exclude")  # the panel letter, in crop pixels (c0, r0, c1, r1)
        if ex and ex[0] <= sl[1].start and sl[1].stop <= ex[2] and ex[1] <= sl[0].start and sl[0].stop <= ex[3]:
            continue
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        cx = (sl[1].start + sl[1].stop - 1) / 2.0
        cy = (sl[0].start + sl[0].stop - 1) / 2.0
        if h < 0.6 * mp or w < 0.6 * mp:
            continue
        x = xa.v(cx)
        if h > 1.6 * mp or w > 1.4 * mp:
            # several overlapping markers: not separable, so not reported (figures.md lists them)
            continue
        if not (0.6 <= h / w <= 1.6):
            continue
        if "hollow" in cfg:
            # open markers have paper at their centre, filled ones ink
            ic, ir = int(round(cx)), int(round(cy))
            is_hollow = not d[ir - 2:ir + 3, ic - 2:ic + 3].any()
            if is_hollow != cfg["hollow"]:
                continue
        y = ya.v(cy)
        # markers are square: a box taller or shorter than wide is partly merged or cut
        dy = (2 + ya.misfit + abs(h - w) / 2.0) * ya.per_px()
        dx = (2 + xa.misfit) * xa.per_px()
        rec = {"x": x, "y": y, "lo": y - dy, "hi": y + dy, "px": [cx, cy],
               "note": f"marker {w}x{h} px; x +-{dx:.3g}"}
        if cfg.get("error_bars", True):
            d = m  # error bars are drawn in the markers' own ink (black, or grey)
            icx = int(round(cx))
            top, bot = sl[0].start, sl[0].stop - 1
            ws = [w for w in (_stem_width(d, icx, max(top - 60, r0), top),
                              _stem_width(d, icx, bot, min(bot + 60, r1))) if w > 0]
            sw = max(min(ws) if ws else 4.0, 4.0)
            ends = []
            for start, step, stop, edge in ((top - 1, -1, r0, top), (bot + 1, 1, r1, bot)):
                e, cap, last = _bar_end(d, icx, start, step, stop, sw)
                if e is None or abs(last - edge) <= 3:
                    ends.append((float(edge), float(edge), float(cy), "inside marker"))
                    continue
                if cap:
                    half = 2 + ya.misfit
                    ends.append((e, e - half, e + half, "cap"))
                else:
                    ends.append((e, min(e, edge), max(e, edge), "no cap found"))
            (ut, ut_a, ut_b, un), (lt, lt_a, lt_b, ln) = ends
            rec["bar_hi"] = ya.v(ut)
            rec["bar_lo"] = ya.v(lt)
            rec["bar_hi_outer"] = max(ya.v(ut_a), ya.v(ut_b))
            rec["bar_lo_outer"] = min(ya.v(lt_a), ya.v(lt_b))
            rec["px_lo"] = ut
            rec["px_hi"] = lt
            rec["note"] += f"; bar ends: upper {un}, lower {ln}"
        out.append(rec)
    out.sort(key=lambda r: r["x"])
    # two markers in one column share their error-bar stems: which caps belong to which marker
    # cannot be told, so their bars are not reported
    for r in out:
        if r.get("y") is None:
            continue
        if any(o is not r and o.get("y") is not None and abs(o["px"][0] - r["px"][0]) < mp / 6 for o in out):
            for k in ("bar_hi", "bar_lo", "bar_hi_outer", "bar_lo_outer", "px_lo", "px_hi"):
                r.pop(k, None)
            r["note"] += "; another marker in the same column shares the error-bar stem: bar not read"
    return out


# ---------------------------------------------------------------- histograms
def read_hist(img, at, cfg):
    """Bars of a histogram at the x positions `at` (bin centres): going up the bin's centre
    column (+-`band` px) from the x axis line, through anything darker than paper (black outline,
    black or grey hatching) with at most `gap` rows of paper in between (hatching leaves gaps),
    the last marked row is the top of the bar's top outline; the value is at the centre of the
    outline (its thickness `outline_px`). Interval: +-(outline/2 + 1 px +
    misfit). A bin whose column has no ink above the axis line reads 0."""
    d, xa, ya, box, f = calibrate(img, cfg)
    c0, r0, c1, r1 = box
    gapmax = cfg.get("gap", 12)
    ol = cfg.get("outline_px", 6)
    band = cfg.get("band", 2)
    out = []
    marked = gray(img) < cfg.get("paper_below", 200)  # ink or grey hatching: not paper
    for x in at:
        cx = int(round((x - xa.a) / xa.b))
        col = marked[r0 + 2:r1, cx - band:cx + band + 1].any(axis=1)
        top = None
        # scan from the axis upwards; stop at the first gap longer than gapmax
        r, gap = len(col) - 1, 0
        last = None
        while r >= 0:
            if col[r]:
                last, gap = r, 0
            else:
                gap += 1
                if gap > gapmax:
                    break
            r -= 1
        if last is None or last >= len(col) - 3:
            axis_row = (f["bottom"][0] + f["bottom"][-1] + 1) / 2.0
            y = ya.v(axis_row)
            out.append({"x": x, "y": y, "lo": y, "hi": y + (ol + ya.misfit) * ya.per_px(),
                        "px": [cx, axis_row], "note": "no bar above the axis line (the axis line's centre)"})
            continue
        top = r0 + 2 + last + ol / 2.0
        y = ya.v(top)
        dy = (ol / 2.0 + 1 + ya.misfit) * ya.per_px()
        out.append({"x": x, "y": y, "lo": y - dy, "hi": y + dy, "px": [cx, top], "note": "bar top"})
    return out

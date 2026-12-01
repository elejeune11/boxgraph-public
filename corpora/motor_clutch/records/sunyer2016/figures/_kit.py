"""Shared reading code for the data figures of Sunyer et al. 2016 (vector GraphPad/Illustrator plots).

Everything is found in the rendered crop itself; a reading's CONFIG gives only what the code cannot
know: the printed tick labels (matched in order to the tick marks found), the series colour, whether
an axis is logarithmic, and a box that keeps legends out.

Calibration. An axis is the longest dark line (vertical for y, horizontal for x). Its tick marks are
short dark stubs outside the line. The tick rows (columns) found are matched one to one, in order, to
the printed labels of the CONFIG; a count that differs is an error, not a guess. Value (or log10 of
it) is fitted linearly to the pixel position; the misfit is the largest residual in pixels.

Intervals (95%). A value's interval is its pixel position +- (2 x misfit + its own position
uncertainty): 2 px for a marker centre or bar top, half the line thickness for a curve. An error bar
end is the outer edge of its cap less half the cap's thickness; its outer interval adds 2 px + misfit.
A lower end hidden in a bar is taken as the mirror of the upper end, and the note says so. An error
bar shorter than its marker is reported as the marker's extent, and the note says so.
"""
import numpy as np
from scipy import ndimage as ndi


# ---------------------------------------------------------------- masks
def _f(img):
    return np.asarray(img)[..., :3].astype(float)


def dark(img, thr=110, sat=70):
    a = _f(img)
    return (a.mean(-1) < thr) & ((a.max(-1) - a.min(-1)) < sat)


def colour(img, rgb, tol=60):
    if isinstance(rgb, str) and rgb == "dark":
        return dark(img)
    if isinstance(rgb, (list, tuple)) and any(isinstance(c, (list, tuple, str)) for c in rgb):  # several colours
        out = np.zeros(np.asarray(img).shape[:2], bool)
        for c in rgb:
            out |= colour(img, c, tol)
        return out
    a = _f(img)
    return np.sqrt(((a - np.array(rgb, float)) ** 2).sum(-1)) < tol


def _box(mask, box):
    if box is None:
        return mask
    m = np.zeros_like(mask)
    x0, y0, x1, y1 = box
    m[y0:y1, x0:x1] = mask[y0:y1, x0:x1]
    return m


def _runs(v):
    """(start, end exclusive) of runs of True in a 1-D bool array."""
    v = np.concatenate([[False], np.asarray(v, bool), [False]])
    d = np.diff(v.astype(int))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


def _groups(idx, gap=2):
    out = []
    for i in sorted(idx):
        if out and i - out[-1][-1] <= gap:
            out[-1].append(i)
        else:
            out.append([i])
    return out


# ---------------------------------------------------------------- axes
class Axis:
    def __init__(self, px, labels, log=False):
        px, labels = np.asarray(px, float), np.asarray(labels, float)
        self.log = log
        v = np.log10(labels) if log else labels
        self.a, self.b = np.polyfit(px, v, 1)
        self.misfit = float(np.max(np.abs((v - self.b) / self.a - px))) if len(px) > 2 else 0.0
        self.px, self.labels = px, labels

    def val(self, p):
        v = self.a * p + self.b
        return float(10 ** v) if self.log else float(v)

    def pix(self, val):
        v = np.log10(val) if self.log else val
        return float((v - self.b) / self.a)


def _bridged(v, gap=40):
    merged = []
    for s, e in _runs(v):
        if merged and s - merged[-1][1] <= gap:
            merged[-1] = (merged[-1][0], e, merged[-1][2] + e - s)
        else:
            merged.append((s, e, e - s))
    return merged


def _yline(dk, cols):
    """The y axis: the column of the most dark pixels in a long run (gaps of up to 40 px bridged)."""
    best = (0, None)
    for c in cols:
        for s, e, cnt in _bridged(dk[:, c]):
            if cnt > best[0]:
                best = (cnt, (c, s, e))
    n, (c, s, e) = best
    n = e - s
    cs = [cc for cc in range(max(0, c - 15), min(dk.shape[1], c + 16))
          if dk[(s + e) // 2 - n // 4:(s + e) // 2 + n // 4, cc].mean() > 0.8]
    g = [gg for gg in _groups(cs, 1) if c in gg][0]
    return g[0], g[-1], s, e


def _xline(dk, rows):
    """The x axis: the row of the most dark pixels in a long run (gaps of up to 40 px, where
    other series are drawn over the axis, are bridged)."""
    best = (0, None)
    for r in rows:
        for s, e, cnt in _bridged(dk[r, :]):
            if cnt > best[0]:
                best = (cnt, (r, s, e))
    n, (r, s, e) = best
    n = e - s
    rs = [rr for rr in range(max(0, r - 15), min(dk.shape[0], r + 16))
          if dk[rr, (s + e) // 2 - n // 4:(s + e) // 2 + n // 4].mean() > 0.8]
    g = [gg for gg in _groups(rs, 1) if r in gg][0]
    return g[0], g[-1], s, e


def yticks(dk, line, side="left", probe=(4, 12)):
    c0, c1, r0, r1 = line
    cols = range(c0 - probe[1], c0 - probe[0]) if side == "left" else range(c1 + probe[0] + 1, c1 + probe[1] + 1)
    rows = [r for r in range(max(0, r0 - 8), min(dk.shape[0], r1 + 8)) if all(dk[r, c] for c in cols)]
    return [float(np.mean(g)) for g in _groups(rows)]


def xticks(dk, line, probe=(4, 12), skip=None):
    r0, r1, c0, c1 = line
    rows = range(r1 + probe[0] + 1, r1 + probe[1] + 1)
    cols = [c for c in range(max(0, c0 - 8), min(dk.shape[1], c1 + 8)) if all(dk[r, c] for r in rows)]
    t = [float(np.mean(g)) for g in _groups(cols)]
    if skip is not None:
        t = [x for x in t if abs(x - skip) > 12]
    return t


def calibrate(img, cfg):
    """Returns (x Axis or None, y Axis, dict of geometry). cfg keys: ylabels (bottom up), ylog,
    ycols (column range searched for the y axis line), yside ('left' ticks by default),
    xlabels (left to right, or None for categorical), xlog, xrows, xskip_axis (default True)."""
    dk = dark(img, thr=cfg.get("thr", 110))  # thr: a higher threshold for thin grey axes
    h, w = dk.shape
    yc = cfg.get("ycols", (0, int(0.45 * w)))
    yl = _yline(dk, range(*yc))
    yt = yticks(dk, yl, cfg.get("yside", "left"), cfg.get("yprobe", (4, 12)))
    if "ydrop" in cfg:
        yt = [t for i, t in enumerate(yt) if i not in cfg["ydrop"]]
    lab = cfg["ylabels"]
    if len(yt) != len(lab):
        raise ValueError(f"y: {len(yt)} ticks found at rows {[round(t) for t in yt]}, {len(lab)} labels")
    ya = Axis(sorted(yt, reverse=True), lab, cfg.get("ylog", False))
    geo = {"yline": yl}
    xa = None
    if cfg.get("xlabels") is not None:
        xr = cfg.get("xrows", (int(0.5 * h), h))
        xl = _xline(dk, range(*xr))
        xt = xticks(dk, xl, cfg.get("xprobe", (4, 12)), skip=(yl[0] + yl[1]) / 2 if cfg.get("xskip_axis", True) else None)
        if "xdrop" in cfg:
            xt = [t for i, t in enumerate(xt) if i not in cfg["xdrop"]]
        if len(xt) != len(cfg["xlabels"]):
            raise ValueError(f"x: {len(xt)} ticks found at columns {[round(t) for t in xt]}, {len(cfg['xlabels'])} labels")
        xa = Axis(xt, cfg["xlabels"], cfg.get("xlog", False))
        geo["xline"] = xl
    return xa, ya, geo


def cal_note(xa, ya):
    s = f"y: {len(ya.px)} ticks, misfit {ya.misfit:.1f} px"
    if xa is not None:
        s += f"; x: {len(xa.px)} ticks{' (log)' if xa.log else ''}, misfit {xa.misfit:.1f} px"
    return s


def _yint(ya, row, unc):
    a, b = ya.val(row + unc), ya.val(row - unc)
    return min(a, b), max(a, b)


# ---------------------------------------------------------------- error bars
def _thickness_at(mask, col, row, horizontal=True):
    """Thickness of the line through (col,row): vertical extent of the run in that column."""
    for s, e in _runs(mask[:, col]):
        if s <= row < e:
            return e - s
    return 0


def _walk(mask, col, start, step, wide, stop_row, gap=4):
    """From row start, go along the stem (any of cols col-wide..col+wide) while mask; bridging
    gaps of `gap` rows. Returns the last row with ink."""
    r, last, miss = start, None, 0
    h = mask.shape[0]
    c0, c1 = max(0, int(col) - wide), min(mask.shape[1], int(col) + wide + 1)
    while 0 <= r < h and (r - stop_row) * step < 0:
        if mask[r, c0:c1].any():
            last, miss = r, 0
        else:
            miss += 1
            if miss > gap:
                break
        r += step
    return last


def _cap(mask, col, end, step, stem_w):
    """Thickness of the cap at the outer end `end` of a stem: rows (going back) whose run is
    clearly wider than the stem."""
    n = 0
    r = end
    while 0 <= r < mask.shape[0] and n < 40:
        row = mask[r]
        w = 0
        for s, e in _runs(row):
            if s - 2 <= col <= e + 2:
                w = e - s
        if w > stem_w + 4:
            n += 1
            r -= step
        else:
            break
    return n


def _stem_w(mask, col, r0, r1):
    ws = []
    for r in range(min(r0, r1), max(r0, r1)):
        for s, e in _runs(mask[r]):
            if s - 1 <= col <= e + 1 and e - s <= 40:  # wider runs are a cap or an outline
                ws.append(e - s)
    return int(np.median(ws)) if ws else 3


def error_bar(mask, col, top, bottom, ya, plot_top, plot_bottom, hidden_low_ok=False, wide=3):
    """Error bar through column col of a mark spanning rows top..bottom (exclusive of the mark).
    Returns dict (bar_hi, bar_lo, outer ends, px rows) and a note."""
    up = _walk(mask, col, top - 1, -1, wide, plot_top - 1)
    dn = _walk(mask, col, bottom + 1, +1, wide, plot_bottom + 1) if bottom is not None else None
    note = []
    out = {}
    unc_o = 2 + ya.misfit
    if up is None or up >= top - 2:
        hi_r = top
        note.append("upper bar end hidden in the mark: reported as at most the mark")
    else:
        sw = _stem_w(mask, col, up + 10, top - 2)
        cap = _cap(mask, col, up, -1, sw)
        hi_r = up + max(cap, sw) / 2
    if bottom is None or dn is None or dn <= bottom + 2:
        if hidden_low_ok:
            lo_r = None
        else:
            lo_r = bottom if bottom is not None else None
            note.append("lower bar end hidden in the mark: reported as at most the mark")
    elif dn >= plot_bottom - 8:
        lo_r = None
        note.append("lower bar end reaches the x axis (clipped by the plot): taken as the mirror of the upper")
    else:
        sw = _stem_w(mask, col, bottom + 2, dn - 10)
        cap = _cap(mask, col, dn, +1, sw)
        lo_r = dn - max(cap, sw) / 2
    return hi_r, lo_r, unc_o, "; ".join(note)


def _bar_dict(ya, centre_row, hi_r, lo_r, unc_o, note):
    if lo_r is None:  # mirror
        lo_r = 2 * centre_row - hi_r
        if "mirror" not in note:
            note = (note + "; " if note else "") + "lower bar end hidden behind the bar: taken as the mirror of the upper"
    bh, bl = ya.val(hi_r), ya.val(lo_r)
    return {"bar_hi": bh, "bar_lo": bl,
            "bar_hi_outer": ya.val(hi_r - unc_o), "bar_lo_outer": ya.val(lo_r + unc_o),
            "px_lo": float(hi_r), "px_hi": float(lo_r)}, note


# ---------------------------------------------------------------- readers
def read_curve_bars(image, at, cfg):
    """A model curve whose points carry error bars of the curve's colour: each error bar found
    is one reading, x from its column, y the curve centre there (interpolated from both sides
    of the stem), bar ends from the stem's caps."""
    xa, ya, geo = calibrate(image, cfg)
    m = _box(colour(image, cfg["color"], cfg.get("tol", 60)), cfg.get("box"))
    h, w = m.shape
    # line thickness: median vertical run length
    runs = [e - s for c in range(0, w, 3) for s, e in _runs(m[:, c])]
    if not runs:
        raise ValueError("no ink of the series colour")
    th = float(np.median(runs))
    lim = cfg.get("bar_min", th + 4)
    longest = []
    for c in range(w):
        rr = _runs(m[:, c])
        longest.append(max(rr, key=lambda r: r[1] - r[0]) if rr else None)

    def _near(c, s, e):  # the run of column c overlapping rows s..e
        if not 0 <= c < w:
            return None
        rr = [r for r in _runs(m[:, c]) if r[0] < e and r[1] > s]
        return (min(r[0] for r in rr), max(r[1] for r in rr)) if rr else None

    d = cfg.get("side", 14)
    tall = []
    for c in range(w):
        r = longest[c]
        if r is None or r[1] - r[0] <= lim:
            continue
        a, b = _near(c - d, *r), _near(c + d, *r)
        tops = [x[0] for x in (a, b) if x]
        bots = [x[1] for x in (a, b) if x]
        if not tops or r[0] < min(tops) - 4 or r[1] > max(bots) + 4:
            tall.append(c)
    out = []
    for g in _groups(tall, 2):
        if len(g) > cfg.get("max_stem", 3 * th) or len(g) < cfg.get("min_stem", 2):
            continue
        col = float(np.mean(g))
        c = max(g, key=lambda cc: (longest[cc][1] - longest[cc][0], -abs(cc - col)))
        rs = longest[c]
        # stem centre and width from rows of the stem near its ends (away from the curve)
        cents, widths = [], []
        for rr in list(range(rs[0] + 2, rs[0] + 12)) + list(range(rs[1] - 12, rs[1] - 2)):
            for s, e in _runs(m[rr]):
                if s <= c < e:
                    cents.append((s + e - 1) / 2)
                    widths.append(e - s)
        if cents:
            sw_ = int(np.min(widths))
            col = float(np.median([x for x, wd in zip(cents, widths) if wd <= sw_ + 1]))
            c = int(round(col))
            g = list(range(c - sw_ // 2, c - sw_ // 2 + sw_))
        # curve centre from columns just beside the stem
        ys = []
        for dc in range(int(len(g) / 2) + 6, int(len(g) / 2) + 16):
            for cc in (c - dc, c + dc):
                if 0 <= cc < w:
                    cand = [(s + e) / 2 for s, e in _runs(m[:, cc]) if rs[0] - 5 <= s and e <= rs[1] + 5
                            and (e - s) < lim]
                    if cand:
                        ys.append(np.median(cand))
        if not ys or any(abs(col - o["px"][0]) < 12 for o in out):
            continue  # no curve beside it: not a stem of this curve (or the same stem again)
        yrow = float(np.median(ys))
        hw = th / 2
        # bar ends: outer edge of the stem run minus half the cap thickness
        top, bot = rs[0], rs[1] - 1
        sw = len(g)
        capt = _cap(m, c, top, -1, sw)
        capb = _cap(m, c, bot, +1, sw)
        hi_r = top + max(capt, sw) / 2
        lo_r = bot - max(capb, sw) / 2
        note = ""
        notes = []
        if hi_r > yrow - hw:
            notes.append("upper bar end within the line: reported as the line's extent")
            hi_r = yrow - hw
        if lo_r < yrow + hw:
            notes.append("lower bar end within the line: reported as the line's extent")
            lo_r = yrow + hw
        note = "; ".join(notes)
        unc = 2 * ya.misfit + hw
        lo, hi = _yint(ya, yrow, unc)
        bars, note = _bar_dict(ya, yrow, hi_r, lo_r, 2 + ya.misfit, note)
        r = {"x": xa.val(col), "y": ya.val(yrow), "lo": lo, "hi": hi, "px": [col, yrow],
             "note": "; ".join(s for s in (cal_note(xa, ya), f"line {th:.0f} px", note) if s)}
        r.update(bars)
        out.append(r)
    out.sort(key=lambda r: r["x"])
    return out


def read_markers(image, at, cfg):
    """Filled markers of the series colour (cfg color), each read at its centre, with the error
    bar through it in cfg bar_color (default dark). Categorical plots give x as 1, 2, ... in order."""
    xa, ya, geo = calibrate(image, cfg)
    m = _box(colour(image, cfg["color"], cfg.get("tol", 60)), cfg.get("box"))
    m = ndi.binary_opening(m, iterations=2)
    lab, n = ndi.label(m)
    objs = []
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        area = (lab[sl] == i).sum()
        hh, ww = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if area < cfg.get("min_area", 150) or area > cfg.get("max_area", 20000):
            continue
        if max(hh, ww) > 1.6 * min(hh, ww):
            continue
        cy, cx = ndi.center_of_mass(lab[sl] == i)
        objs.append((cx + sl[1].start, cy + sl[0].start, hh, ww))
    objs.sort()
    bm = _box(colour(image, cfg.get("bar_color", "dark"), cfg.get("bar_tol", 60)), cfg.get("bar_box"))
    yl = geo["yline"]
    plot_bottom = geo["xline"][0] if "xline" in geo else yl[3]
    out = []
    for k, (cx, cy, hh, ww) in enumerate(objs, 1):
        # the mark with its outline: extend over dark outline
        r_out = hh / 2 + cfg.get("outline", 0)
        top, bottom = int(cy - r_out), int(cy + r_out)
        hi_r, lo_r, uo, note = error_bar(bm, cx, top, bottom, ya, yl[2], plot_bottom, wide=cfg.get("wide", 3))
        unc = 2 * ya.misfit + 2
        lo, hi = _yint(ya, cy, unc)
        x = xa.val(cx) if xa is not None else float(k)
        bars, note = _bar_dict(ya, cy, hi_r, lo_r, uo, note)
        r = {"x": x, "y": ya.val(cy), "lo": lo, "hi": hi, "px": [cx, cy],
             "note": "; ".join(s for s in (cal_note(xa, ya), f"marker {ww}x{hh} px", note) if s)}
        if cfg.get("error_bars", True):
            r.update(bars)
        out.append(r)
    return out


def read_blobs(image, at, cfg):
    """Filled round markers of colour cfg color on a line and error bars of the same colour,
    overlapping each other (a blurred raster). Marker centres are the maxima of the distance
    transform of the colour mask that are at least 0.8 marker radius deep (lines and bars are
    thinner); x from the centre column. The error bar is the run of the colour through the centre
    column: an end beyond the marker is the bar end (no caps; +-4 px for the blur), an end within
    the marker is reported as at most the marker."""
    xa, ya, geo = calibrate(image, cfg)
    m = _box(colour(image, cfg["color"], cfg.get("tol", 70)), cfg.get("box"))
    for x0, y0, x1, y1 in cfg.get("exclude", []):  # printed labels of the series colour
        m[y0:y1, x0:x1] = False
    if cfg.get("close"):  # bridge thin stripes of another series drawn over the markers
        m = ndi.binary_closing(m, structure=np.ones((1, 3)), iterations=cfg["close"])
    m = ndi.binary_fill_holes(m)
    dt = ndi.distance_transform_edt(m)
    R = cfg.get("radius") or float(dt.max())
    peaks = (dt == ndi.maximum_filter(dt, size=int(cfg.get("sep", R)))) & (dt > cfg.get("depth", 0.8) * R)
    lab, n = ndi.label(peaks)
    cents = ndi.center_of_mass(peaks, lab, range(1, n + 1))
    cents = sorted((c, r) for r, c in cents)
    # merge centres closer than sep
    out_c = []
    for c, r in cents:
        if out_c and abs(c - out_c[-1][0]) < cfg.get("sep", R) * 0.6 and abs(r - out_c[-1][1]) < R:
            continue
        out_c.append((c, r))
    out = []
    for c, r in out_c:
        rr = int(round(r))
        cc = int(round(c))
        run = [x for x in _runs(m[:, cc]) if x[0] <= rr < x[1]][0]
        note = []
        if run[0] < r - R - 3:
            hi_r = run[0] + 0.5
        else:
            hi_r = r - R
            note.append("upper bar end hidden in the marker: reported as at most the marker")
        if run[1] > r + R + 3:
            lo_r = run[1] - 0.5
        else:
            lo_r = r + R
            note.append("lower bar end hidden in the marker: reported as at most the marker")
        unc = 2 * ya.misfit + 3
        lo, hi = _yint(ya, r, unc)
        uo = 4 + ya.misfit
        res = {"x": xa.val(c), "y": ya.val(r), "lo": lo, "hi": hi, "px": [float(c), float(r)],
               "bar_hi": ya.val(hi_r), "bar_lo": ya.val(lo_r), "bar_hi_outer": ya.val(hi_r - uo),
               "bar_lo_outer": ya.val(lo_r + uo), "px_lo": float(hi_r), "px_hi": float(lo_r),
               "note": "; ".join([cal_note(xa, ya), f"marker radius {R:.0f} px"] + note)}
        out.append(res)
    return out


def read_hist(image, at, cfg):
    """A histogram of colour cfg color: in every column the first row of the colour from the top
    is the top of the bar there (a bar behind another series shows no colour where it is hidden,
    and that column is skipped). Columns with the same top (+-3 px) make one bar, read at the
    centre of its visible columns; runs narrower than cfg min_run (px) are left out."""
    xa, ya, geo = calibrate(image, cfg)
    m = _box(colour(image, cfg["color"], cfg.get("tol", 40)), cfg.get("box"))
    m = ndi.binary_opening(m, iterations=2)
    base = geo["xline"][0]
    tops = []
    for c in range(m.shape[1]):
        rr = np.where(m[:base - 2, c])[0]
        tops.append(int(rr[0]) if len(rr) and base - rr[0] > 6 else None)
    runs, cur = [], []
    for c, t in enumerate(tops):
        if t is not None and cur and abs(t - tops[cur[-1]]) <= 3 and c - cur[-1] == 1:
            cur.append(c)
        else:
            if cur:
                runs.append(cur)
            cur = [c] if t is not None else []
    if cur:
        runs.append(cur)
    runs = [r for r in runs if len(r) >= cfg.get("min_run", 50)]
    # neighbouring bars of equal height make one run: split it into bars of the typical width
    wmed = float(np.median([len(r) for r in runs])) if runs else 1
    split = []
    for r in runs:
        k = int(round(len(r) / wmed))
        if k >= 2 and len(r) > 1.5 * wmed:
            split += [list(p) for p in np.array_split(np.array(r), k)]
        else:
            split.append(r)
    out = []
    for r in split:
        cx = (r[0] + r[-1]) / 2
        top = float(np.median([tops[c] for c in r]))
        unc = 2 * ya.misfit + 2
        lo, hi = _yint(ya, top, unc)
        out.append({"x": xa.val(cx), "y": ya.val(top), "lo": lo, "hi": hi, "px": [cx, top],
                    "note": cal_note(xa, ya) + f"; bar visible over columns {r[0]}-{r[-1]}"})
    return out


def read_squares(image, at, cfg):
    """Open square markers drawn with an outline of colour cfg color, each with its error bar in
    the same colour. A square whose outline is complete is read at its box centre. A square partly
    hidden behind another marker is read from what is visible: its top edge and the error bar stem
    above it give the centre, using the side length of the complete squares; the note says so."""
    xa, ya, geo = calibrate(image, cfg)
    m = colour(image, cfg["color"], cfg.get("tol", 60))
    mb = _box(m, cfg.get("box"))
    lab, n = ndi.label(mb)
    yl = geo["yline"]
    plot_bottom = geo["xline"][0] if "xline" in geo else yl[3]
    # the square: rows where the mask is wider than a stem by far (the outline's horizontal sides)
    found = []
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        comp = lab[sl] == i
        if comp.sum() < cfg.get("min_area", 300):
            continue
        widths = comp.sum(1)
        rows = np.where(widths > cfg.get("side_min", 30))[0]
        if len(rows) == 0:
            continue
        # the square body: the longest block of rows whose columns are spanned by the outline
        filled = ndi.binary_fill_holes(comp)
        sq_rows = [r for r in range(comp.shape[0]) if filled[r].sum() > cfg.get("side_min", 30)]
        blocks = _groups(sq_rows, 1)
        caps = [b for b in blocks if len(b) < cfg.get("side_min", 30) / 2]
        body = max(blocks, key=len)
        r0, r1 = body[0] + sl[0].start, body[-1] + sl[0].start
        # columns of the square from a row near its top (its middle row may carry an x error bar)
        cols = np.where(filled[body[min(3, len(body) - 1)]])[0] + sl[1].start
        found.append({"r0": r0, "r1": r1, "c0": cols.min(), "c1": cols.max(), "sl": sl, "comp": comp,
                      "closed": filled.sum() > comp.sum() + 50})
    sides = [f["r1"] - f["r0"] + 1 for f in found if f["closed"]]
    side = float(np.median(sides)) if sides else None
    if cfg.get("closed_only"):  # no marker is hidden: an open shape is a cap, not a marker
        found = [f for f in found if f["closed"]]
    out = []
    for k, f in enumerate(sorted(found, key=lambda f: f["c0"]), 1):
        note = ""
        cx = (f["c0"] + f["c1"]) / 2
        if f["closed"]:
            cy = (f["r0"] + f["r1"]) / 2
            unc = 2 * ya.misfit + 2
        else:
            # partly hidden: centre column from the stem above, centre row from the top edge
            top_rows = np.where(f["comp"].any(1))[0]
            stem_cols = []
            for rr in range(f["r0"] - 25, f["r0"] - 8):
                for s, e in _runs(m[rr]):
                    if e - s < 15 and f["c0"] - 5 <= s and e <= f["c1"] + 5:
                        stem_cols.append((s + e - 1) / 2)
            if stem_cols:
                cx = float(np.median(stem_cols))
            cy = f["r0"] + side / 2
            unc = 2 * ya.misfit + 4
            note = (f"square partly hidden behind another marker: centre from its top edge (row {f['r0']}) "
                    f"and the complete squares' side ({side:.0f} px)")
            del top_rows
        top, bottom = int(cy - side / 2) if side else f["r0"], int(cy + side / 2) if side else f["r1"]
        hi_r, lo_r, uo, n2 = error_bar(m, cx, top, bottom, ya, yl[2], plot_bottom, wide=3)
        if not f["closed"]:
            lo_r = None
            n2 = ""
        lo, hi = _yint(ya, cy, unc)
        bars, n3 = _bar_dict(ya, cy, hi_r, lo_r, uo, "; ".join(s for s in (note, n2) if s))
        r = {"x": xa.val(cx) if xa is not None else float(k), "y": ya.val(cy), "lo": lo, "hi": hi,
             "px": [float(cx), float(cy)], "note": "; ".join(s for s in (cal_note(xa, ya), n3) if s)}
        r.update(bars)
        out.append(r)
    return out


def read_bars(image, at, cfg):
    """Bars of colour cfg color (several colours: a list), left to right, x = 1, 2, ...; the value
    is the top edge of the bar (outline included), the error bar the stem above it."""
    xa, ya, geo = calibrate(image, cfg)
    cols = cfg["color"] if isinstance(cfg["color"][0], (list, tuple, str)) else [cfg["color"]]
    m = np.zeros(image.shape[:2], bool)
    for c in cols:
        m |= colour(image, c, cfg.get("tol", 60))
    m = _box(m, cfg.get("box"))
    base = cfg.get("base_row")
    if base is None:
        dk0 = dark(image)
        base = int(_xline(dk0, range(int(0.5 * m.shape[0]), m.shape[0]))[0])
    m[base - 1:, :] = False  # the x axis line is not part of a bar
    m[:, :geo["yline"][1] + 3] = False  # nor is the y axis or its labels
    m = ndi.binary_closing(m, iterations=3)  # join a fill to its outline across the anti-aliased seam
    m = ndi.binary_opening(m, iterations=2)
    lab, n = ndi.label(m)
    objs = []
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        ww = sl[1].stop - sl[1].start
        if ww < cfg.get("min_width", 100):
            continue
        if sl[0].stop < base - 25:  # a bar stands on the axis; anything else is a label or a line
            continue
        objs.append((sl[1].start, sl[1].stop, i))
    objs.sort()
    stem = np.zeros_like(m)
    for c in cfg.get("stem", ["dark"]):
        stem |= colour(image, c, cfg.get("stem_tol", 60))
    stem = _box(stem, cfg.get("box"))
    a = _f(image)
    dk = (a.mean(-1) < 235) & ((a.max(-1) - a.min(-1)) < 60)  # the bar's outline: any grey ink
    out = []
    yl = geo["yline"]
    for k, (c0, c1, i) in enumerate(objs, 1):
        cx = (c0 + c1 - 1) / 2
        q = [int(c0 + (c1 - c0) * f) for f in (0.2, 0.3, 0.7, 0.8)]
        tops = []
        for c in q:
            # the run that stands on the axis (a cap of the bar's own colour may sit above it)
            t = _runs(lab[:, c] == i)[-1][0]
            # dark outline above the fill
            r = t - 1
            while r >= 0 and dk[r, c]:
                r -= 1
            ol = t - 1 - r
            tops.append(r + 1 + ol / 2 if ol > 0 else t)
        top = float(np.median(tops))
        if cfg.get("value", "top") == "zero_based" and base is not None:
            pass
        # error bar: stem above the top at the centre column
        up = _walk(stem, cx, int(round(top)) + 2, -1, 3, yl[2] - 1, gap=12)
        note = ""
        unc = 2 * ya.misfit + 2 + cfg.get("top_unc", 0)  # top_unc: a blurred outline in a raster figure
        lo, hi = _yint(ya, top, unc)
        r = {"x": float(k), "y": ya.val(top), "lo": lo, "hi": hi, "px": [cx, top],
             "note": cal_note(xa, ya) + f"; bar columns {c0}-{c1}"}
        if cfg.get("error_bars", True):
            if up is None or up >= top - 10:
                hi_r = top
                note = "upper bar end hidden in the bar top: reported as at most the bar"
            else:
                sw = _stem_w(stem, cx, up + 8, int(top) - 4)
                cap = _cap(stem, cx, up, -1, sw)
                hi_r = up + max(cap, sw) / 2
            # lower end: look for a stem inside a light bar (visible below the top)
            lo_r = None
            if cfg.get("lower_visible", False):
                dn = _walk(stem, cx, int(round(top)) + 4, +1, 2, (base or m.shape[0]) - 2)
                if dn is not None and dn > top + 6:
                    sw = _stem_w(stem, cx, int(top) + 6, dn - 6)
                    cap = _cap(stem, cx, dn, +1, sw)
                    lo_r = dn - max(cap, sw) / 2
            bars, note = _bar_dict(ya, top, hi_r, lo_r, 2 + ya.misfit, note)
            r.update(bars)
            if note:
                r["note"] += "; " + note
        out.append(r)
    return out


def read_curve_at(image, at, cfg):
    """A plain curve of colour cfg color read at the x positions `at`: the centre of the run of
    the colour in that column (the run nearest the previous one when several), interval
    +- half the line thickness + 2 misfits."""
    xa, ya, geo = calibrate(image, cfg)
    m = _box(colour(image, cfg["color"], cfg.get("tol", 60)), cfg.get("box"))
    for x0, y0, x1, y1 in cfg.get("exclude", []):  # printed curve labels in the series colour
        m[y0:y1, x0:x1] = False
    out = []
    prev = None
    avg = cfg.get("avg", 2)
    for x in at:
        col = xa.pix(x)
        c = int(round(col))
        cands = []
        for cc in range(c - avg, c + avg + 1):
            for s, e in _runs(m[:, cc]):
                if e - s >= cfg.get("min_run", 2):
                    cands.append(((s + e - 1) / 2, e - s))
        if not cands:
            out.append({"x": x, "y": None, "note": "curve not found in this column"})
            continue
        if "rank" in cfg:  # several curves of one colour: the rank-th from the top (0 = top)
            groups = []
            for z in sorted(cands):
                if groups and z[0] - groups[-1][-1][0] < 2 * z[1] + 4:
                    groups[-1].append(z)
                else:
                    groups.append([z])
            if len(groups) <= cfg["rank"]:
                out.append({"x": x, "y": None, "note": "curves not separated in this column"})
                continue
            g = groups[cfg["rank"]]
            yrow, t = float(np.mean([z[0] for z in g])), max(z[1] for z in g)
        elif cfg.get("pick", "nearest") == "top":
            yrow, t = min(cands)
        elif prev is None:
            yrow, t = cands[0] if cfg.get("first", "top") == "top" else cands[-1]
        else:
            yrow, t = min(cands, key=lambda z: abs(z[0] - prev))
        sel = [z for z in cands if abs(z[0] - yrow) < 2 * t + 4]
        yrow = float(np.mean([z[0] for z in sel]))
        span = max(z[0] + z[1] / 2 for z in sel) - min(z[0] - z[1] / 2 for z in sel)
        prev = yrow
        unc = 2 * ya.misfit + span / 2 + 1
        lo, hi = _yint(ya, yrow, unc)
        out.append({"x": x, "y": ya.val(yrow), "lo": lo, "hi": hi, "px": [col, yrow],
                    "note": cal_note(xa, ya) + f"; line {span:.0f} px"})
    return out


def load_and_read(path_of_reader, sha, image, at, cfg, fn):
    import hashlib
    import importlib.util
    from pathlib import Path
    kit = Path(path_of_reader).with_name("_kit.py")
    if sha is not None and hashlib.sha256(kit.read_bytes()).hexdigest() != sha:
        raise RuntimeError("_kit.py changed; re-check this reading and update KIT_SHA256")
    spec = importlib.util.spec_from_file_location("sunyer2016_kit", kit)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return getattr(mod, fn)(image, at, cfg)

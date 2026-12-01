"""Shared reading code for this record's measured scatter ("dot") plots: GraphPad charts where each group of
cells is a column of dots with a black horizontal line at the mean and a black vertical error bar with caps
(mean +/- SD, as every caption of these figures says).

Everything is found in the image:
- the y axis line (the leftmost long dark column) and its tick marks (short dark segments left of it), fitted
  to the printed tick labels passed in by each figure's file; the misfit is carried into every interval;
- the mean lines: short black horizontal segments (black = dark and grey, so coloured dots are not taken)
  that have the error bar's vertical stem running through their middle, or (when the SD is smaller than the
  line) segments as wide as the other mean lines; significance brackets are left out because their legs
  only hang down from one end and their horizontal span is far wider than a mean line;
- the error bar ends: walking from the mean line along the stem to the last black row, which must end at a
  cap (a horizontal black segment narrower than the mean line).

Groups are numbered 1, 2, ... from left to right (x = category index, as printed under the axis and in the
legend's order); the caller says how many it expects and which to return.

Two readers: read_groups takes the mean lines found, left to right (clean vector panels); read_grid places the
groups on the grid of the x-axis category ticks and, in each group's window, takes the widest short black segment
whose error-bar stem runs about equally far up and down (mean +/- SD is symmetric), for raster panels where dots,
caps, brackets and asterisks also give black segments.
"""
import numpy as np


def _runs(mask):
    m = np.concatenate([[False], np.asarray(mask, bool), [False]])
    d = np.diff(m.astype(int))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0] - 1))


def black_mask(img, lum_max=110, sat_max=70):
    a = img[..., :3].astype(float)
    lum = a @ np.array([0.299, 0.587, 0.114])
    sat = a.max(axis=2) - a.min(axis=2)
    return (lum < lum_max) & (sat < sat_max)


class YAxis:
    def __init__(self, blk, ylabels, tick_side="left"):
        h, w = blk.shape
        # the axis is the leftmost column with a long unbroken black run (rotated axis-title text is broken)
        colsum = np.array([max((b - a + 1 for a, b in _runs(blk[:, c])), default=0) for c in range(w)])
        cols = colsum > 0.45 * colsum.max()
        c0, c1 = _runs(cols)[0]
        self.col = (c0, c1)
        th = c1 - c0 + 1
        self.line = th
        rows = np.where(blk[:, c0:c1 + 1].mean(axis=1) > 0.6)[0]
        self.top, self.bottom = int(rows.min()), int(rows.max())
        # a tick is a run of black pixels that starts at the axis line and reaches left at least 0.8 line widths
        # (tick labels stand apart from the axis, so they do not touch it)
        reach = np.zeros(h, int)
        for r in range(h):
            c = c0 - 1
            while c >= 0 and blk[r, c]:
                c -= 1
            reach[r] = c0 - 1 - c
        yt = [(a + b) / 2 for a, b in _runs(reach >= 0.8 * th) if b - a < 2.5 * th
              and self.top - 2 * th <= a and b <= self.bottom + 2 * th]
        if len(yt) != len(ylabels):
            raise ValueError(f"found {len(yt)} y ticks, expected {len(ylabels)}: {yt}")
        yt = sorted(yt, reverse=True)
        vals = [float(v) for v in ylabels]
        self.ya = np.polyfit(yt, vals, 1)
        self.misfit = float(np.max(np.abs(np.polyval(self.ya, yt) - np.array(vals))))
        self.ticks = yt

    def val(self, row):
        return float(np.polyval(self.ya, row))


def _segments(blk, c_min, min_len):
    """Horizontal black segments: (c0, c1, r0, r1) of runs of at least min_len in consecutive rows."""
    segs = []
    h = blk.shape[0]
    open_ = []
    for r in range(h):
        runs = [(a, b) for a, b in _runs(blk[r]) if b - a + 1 >= min_len and a >= c_min]
        new_open = []
        for a, b in runs:
            hit = None
            for s in open_:
                if abs(s[0] - a) <= 3 and abs(s[1] - b) <= 3:
                    hit = s
                    break
            if hit is not None:
                open_.remove(hit)
                new_open.append([min(hit[0], a), max(hit[1], b), hit[2], r])
            else:
                new_open.append([a, b, r, r])
        segs.extend(open_)
        open_ = new_open
    segs.extend(open_)
    return [tuple(s) for s in segs]


def _stem_extent(blk, c, r0, r1, step, hw, limit_top, limit_bot, gap=2):
    """From the mean line rows r0..r1, follow the stem at column c (+/- hw) up (step -1) or down (+1);
    return the last black row reached."""
    col = blk[:, max(c - hw, 0):c + hw + 1].mean(axis=1) > 0.5
    r = r0 if step < 0 else r1
    last = r
    miss = 0
    while limit_top < r + step < limit_bot:
        r += step
        if col[r]:
            last = r
            miss = 0
        else:
            miss += 1
            if miss > gap:
                break
    return last


def read_groups(img, at, ylabels, n_groups, x_values=None, lum_max=110, sat_max=70, min_rel_width=0.6,
                expect_width=None):
    blk = black_mask(img, lum_max, sat_max)
    ax = YAxis(blk, ylabels)
    th = ax.line
    c_min = ax.col[1] + 3
    # candidate mean lines: segments thicker than a hairline and no thicker than ~2.5 lines
    segs = [s for s in _segments(blk, c_min, 4 * th) if s[3] - s[2] + 1 <= 2.5 * th and s[3] - s[2] + 1 >= 0.5 * th]
    segs = [s for s in segs if s[3] < ax.bottom - 0.5 * th or s[2] <= ax.bottom - th]
    hw = max(int(th * 0.35), 1)
    cands = []
    for c0, c1, r0, r1 in segs:
        c = int(round((c0 + c1) / 2))
        up = _stem_extent(blk, c, r0, r1, -1, hw, 0, blk.shape[0])
        dn = _stem_extent(blk, c, r0, r1, +1, hw, 0, ax.bottom + th)
        cands.append({"c0": c0, "c1": c1, "r0": r0, "r1": r1, "c": c, "up": up, "dn": dn,
                      "w": c1 - c0 + 1, "stem": (r0 - up) + (dn - r1)})
    # mean lines carry a stem on both sides, or (SD hidden in the line) none at all; a bracket's horizontal
    # has legs on one side only and is wider than a mean line
    both = [d for d in cands if d["r0"] - d["up"] > th and d["dn"] - d["r1"] > th]
    if not both:
        raise ValueError("no mean line with an error bar found")
    width = float(np.median([d["w"] for d in both])) if expect_width is None else expect_width
    means = [d for d in both if abs(d["w"] - width) <= 0.25 * width]
    flat = [d for d in cands if d not in both and abs(d["w"] - width) <= 0.15 * width
            and d["r0"] - d["up"] <= th and d["dn"] - d["r1"] <= th]
    means += flat
    means.sort(key=lambda d: d["c"])
    # merge duplicates (same line found twice)
    merged = []
    for d in means:
        if merged and abs(d["c"] - merged[-1]["c"]) < 0.5 * width:
            continue
        merged.append(d)
    if len(merged) != n_groups:
        raise ValueError(f"found {len(merged)} mean lines, expected {n_groups}: {[m['c'] for m in merged]}")
    xs = x_values or list(range(1, n_groups + 1))
    out = []
    for x in at:
        i = min(range(n_groups), key=lambda k: abs(xs[k] - x))
        out.append(_record(merged[i], merged[i] in flat, x, ax, blk, th, width))
    return out


def _candidates(blk, ax, min_thick=0.5):
    th = ax.line
    c_min = ax.col[1] + 3
    # (mean lines are drawn up to about three axis-line widths thick)
    segs = [s for s in _segments(blk, c_min, 3 * th) if min_thick * th <= s[3] - s[2] + 1 <= 3.5 * th]
    segs = [s for s in segs if s[3] < ax.bottom - 0.5 * th or s[2] <= ax.bottom - th]
    hw = max(int(th * 0.35), 1)
    cands = []
    for c0, c1, r0, r1 in segs:
        cm = int(round((c0 + c1) / 2))
        # the stem may sit off the segment's middle when a dot joins the line: take the column near the middle
        # with the longest stem
        best = None
        for c in range(max(cm - th, c0), min(cm + th, c1) + 1):
            up = _stem_extent(blk, c, r0, r1, -1, hw, 0, blk.shape[0])
            dn = _stem_extent(blk, c, r0, r1, +1, hw, 0, ax.bottom + th)
            if best is None or (r0 - up) + (dn - r1) > (r0 - best[1]) + (best[2] - r1):
                best = (c, up, dn)
        c, up, dn = best
        cands.append({"c0": c0, "c1": c1, "r0": r0, "r1": r1, "c": c, "up": up, "dn": dn, "w": c1 - c0 + 1})
    return cands


def x_ticks(blk, ax, n_ticks=None):
    """Category tick marks under the x axis line: columns where black runs on below the line's lower edge."""
    th = ax.line
    h, w = blk.shape
    c_from = ax.col[1] + 2 * th
    rows = [r for r in range(max(ax.bottom - 3 * th, 0), min(ax.bottom + 3 * th, h))
            if blk[r, c_from:].mean() > 0.3]   # (a dotted second line under the axis counts as the axis)
    if not rows:
        raise ValueError("x axis line not found")
    r_low = max(rows)
    below = blk[r_low + 1:min(r_low + 1 + int(1.2 * th), h), :]
    if below.shape[0] < int(1.2 * th):
        raise ValueError("crop ends too close under the x axis to see its ticks")
    cols = below.mean(axis=0) >= 0.6
    cols[:c_from] = False
    ticks = [(a + b) / 2 for a, b in _runs(cols) if b - a + 1 <= 3.5 * th]
    if n_ticks and len(ticks) > n_ticks:
        # dots or circles touching the axis from below look like short ticks: keep the tallest marks
        def height(t):
            col = blk[r_low + 1:, int(round(t))]
            runs = _runs(col)
            return runs[0][1] - runs[0][0] + 1 if runs and runs[0][0] == 0 else 0
        ticks = sorted(sorted(ticks, key=height, reverse=True)[:n_ticks])
    if n_ticks and 1 < len(ticks) < n_ticks:
        # a tick lost in the raster (the end ticks are found): fill the gaps on the evenly spaced grid
        d0 = (ticks[-1] - ticks[0]) / (n_ticks - 1)
        full = [ticks[0]]
        for t in ticks[1:]:
            k = int(round((t - full[-1]) / d0))
            full += [full[-1] + (t - full[-1]) * j / k for j in range(1, k)] + [t]
        ticks = full
    return ticks, r_low


def read_grid(img, at, ylabels, per_tick, hidden=(), lum_max=110, sat_max=70, min_width=3, sym_tol=0.2,
              wbig_frac=0.6, n_ticks=None, min_thick=0.5):
    """Groups placed on a grid found in the image: the x axis category ticks (each the centre of `per_tick`
    evenly spaced groups) and the group spacing (the commonest distance between neighbouring mean-line
    candidates near one tick). In each group's column window the widest black horizontal segment with an error
    bar stem through its middle (or with none, when the SD is within the line) is its mean line. Groups listed in
    `hidden` (mean line under filled black or open dots, judged on the overlay) are not read."""
    blk = black_mask(img, lum_max, sat_max)
    ax = YAxis(blk, ylabels)
    th = ax.line
    ticks, _ = x_ticks(blk, ax, n_ticks)
    cands = _candidates(blk, ax, min_thick)
    T = float(np.median(np.diff(ticks))) if len(ticks) > 1 else 1e9
    # mean lines are the widest segments narrower than a group's share of the tick distance
    ws = [d["w"] for d in cands if d["w"] < T / per_tick]
    wbig = wbig_frac * float(np.percentile(ws, 90))
    if per_tick == 1:
        spacing = T
        centres = list(ticks)
    else:
        diffs = []
        for t in ticks:
            cs = sorted(d["c"] for d in cands if abs(d["c"] - t) < 0.5 * T and d["w"] >= wbig
                        and d["w"] < T / per_tick)
            for a, b in zip(cs, cs[1:]):
                # neighbouring groups are at least a fraction of the tick distance apart (as one surface's groups
                # share it with the gap to the next surface); closer pairs are one group's line and cap, or text
                if b - a > 0.8 * T / (per_tick + 2):
                    diffs.append(b - a)
        # the commonest distance (most other distances within 10 % of it); ties go to the smaller distance
        best = max(sorted(diffs), key=lambda d: sum(abs(x - d) < 0.1 * d for x in diffs))
        spacing = float(np.median([d for d in diffs if abs(d - best) < 0.1 * best]))
        centres = [t + (k - (per_tick - 1) / 2) * spacing for t in ticks for k in range(per_tick)]
    out = []
    for x in at:
        g = int(round(x))
        if g in hidden:
            out.append({"x": x, "y": None, "note": "mean line hidden among filled black or open dots"})
            continue
        if not 1 <= g <= len(centres):
            out.append({"x": x, "y": None, "note": "no such group in the image"})
            continue
        cg = centres[g - 1]
        # mean lines are the widest short segments in the panel (caps are narrower, asterisks narrower still)
        near = [d for d in cands if abs(d["c"] - cg) < 0.3 * spacing and wbig <= d["w"] < 0.9 * spacing
                and d["w"] >= min_width * th]

        # mean +/- SD is symmetric: the mean line is the segment whose stem runs equally far up and down
        # (a cap or a bracket has its stem on one side only), within the pixel steps of a coarse raster; a
        # lower end clipped at the x axis is let pass; an SD within ~1.5 line widths shows as a stub or nothing
        def ok(e):
            u, dn = e["r0"] - e["up"], e["dn"] - e["r1"]
            if max(u, dn) <= 1.5 * th:
                return True
            if e["dn"] >= ax.bottom - th:
                return u > th
            return u > 0.5 * th and dn > 0.5 * th and abs(u - dn) <= max(sym_tol * (u + dn), 1.5 * th)

        def asym(e):
            u, dn = e["r0"] - e["up"], e["dn"] - e["r1"]
            return abs(u - dn) / max(u + dn, 1)
        good = [d for d in near if ok(d)]
        if good:
            wmax = max(e["w"] for e in good)
            d = min([e for e in good if e["w"] >= 0.8 * wmax], key=asym)
            out.append(_record(d, False, x, ax, blk, th, d["w"]))
            continue
        out.append({"x": x, "y": None, "note": "no mean line with a symmetric SD bar found at this group"})
    return out


def _record(d, is_flat, x, ax, blk, th, width):
    if d is not None:   # (kept as a block: the body was the loop body of read_groups)
        cy = (d["r0"] + d["r1"]) / 2
        y = ax.val(cy)
        lo, hi = ax.val(d["r1"] + 1) - ax.misfit, ax.val(d["r0"] - 1) + ax.misfit
        rec = {"x": x, "y": y, "lo": lo, "hi": hi, "px": [d["c"], cy], "px_lo": d["r0"] - 1, "px_hi": d["r1"] + 1}
        if is_flat:
            rec.update(bar_lo=y, bar_hi=y, bar_lo_outer=lo, bar_hi_outer=hi,
                       note="error bar no longer than the mean line's thickness: SD within the interval")
        else:
            # a cap spans the stem: the cap's centre row is the bar end; the end is read to the cap's thickness
            top, bot = d["up"], d["dn"]
            cap_t = top + th / 2
            cap_b = bot - th / 2
            notes = []
            for end, rr in (("upper", top), ("lower", bot)):
                row_span = blk[rr + int(th / 2) if end == "upper" else rr - int(th / 2),
                               max(d["c"] - int(width), 0):d["c"] + int(width)]
                capw = max((b - a + 1 for a, b in _runs(row_span)), default=0)
                if capw < 2 * th:
                    notes.append(f"no cap seen at the {end} end")
            at_axis = bot >= ax.bottom - th
            if at_axis:
                notes.append("lower end reaches the x axis line (clipped at the axis)")
            b_hi = ax.val(cap_t)
            b_lo = ax.val(cap_b)
            rec.update(bar_hi=b_hi, bar_lo=b_lo,
                       bar_hi_outer=ax.val(top - 1) + ax.misfit, bar_lo_outer=ax.val(bot + 1) - ax.misfit,
                       note="mean line and SD bar" + ("; " + "; ".join(notes) if notes else ""))
            if at_axis:
                rec["bar_lo_outer"] = min(rec["bar_lo_outer"], ax.val(blk.shape[0]))
        return rec

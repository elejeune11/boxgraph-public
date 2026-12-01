"""Fig. S1b, right marginal (p. 10): histogram of unfolding step sizes of wild-type R1-R3, read bar by bar.

The bars are horizontal: the step size runs up the shared vertical axis, the count to the right.
Everything is found in the crop (the marginal panel with its count labels, at 2000 dpi):
- the bars: red outlines over pink hatching ("reddish" pixels);
- the panel frame: the long dark vertical line just left of the leftmost bar (left frame) and the
  long dark horizontal line at the bottom (bottom frame);
- the step axis from the long outward ticks left of the left frame (the short minor ticks between
  them do not reach as far). There are five, level with the labelled ticks of the scatter plot beside
  it (0, 10, 20, 30, 40 nm, the shared axis): matched bottom to top to those labels (the lowest sits at
  the frame's bottom edge);
- the count axis from the long outward ticks below the bottom frame (minor ticks are shorter):
  three, at the left frame and under the printed labels 20 and 40, matched left to right to 0, 20, 40
  (the zero is unlabelled: it is the frame the bars grow from). The misfit of a straight line through all of
  them is reported;
- the bins: horizontal reddish outlines that run far from the left frame, fitted as a regular grid
  of bin edges; every bin of the grid inside the frame with red in it is a bar (so the one-count bars,
  too short to show a long outline, are read too). A bar's count is where its right outline (the rightmost reddish column over the middle
  half of the bar) sits.
`at` is not used: every bar is read, at its centre.
"""

import numpy as np

STEP_TICKS = [0.0, 10.0, 20.0, 30.0, 40.0]
COUNT_TICKS = [0.0, 20.0, 40.0]


def _runs(v):
    v = np.concatenate([[False], np.asarray(v, bool), [False]])
    d = np.diff(v.astype(int))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


def read(image, at):
    img = image.astype(int)
    R, G, B = img[..., 0], img[..., 1], img[..., 2]
    dark = img.max(axis=2) < 110
    reddish = (R > 190) & (R - G > 90) & (R - B > 90)
    H, W = dark.shape
    redcols = np.where(reddish.any(axis=0))[0]
    rmin = int(redcols.min())
    # left frame: columns left of the first red column whose dark run is longer than half the height
    longcol = [c for c in range(rmin) if max((e - s for s, e in _runs(dark[:, c])), default=0) > 0.5 * H]
    grp = _runs(np.isin(np.arange(W), longcol))[-1]
    left0, left1 = int(grp[0]), int(grp[1]) - 1
    lw = left1 - left0 + 1
    # bottom frame: rows with a dark run longer than a third of the width, the lowest group
    longrow = [r for r in range(H) if max((e - s for s, e in _runs(dark[r, left0:])), default=0) > 0.33 * W]
    rg = _runs(np.isin(np.arange(H), longrow))
    top_grp, bot_grp = rg[0], rg[-1]
    b0, b1 = int(bot_grp[0]), int(bot_grp[1]) - 1
    t1 = int(top_grp[1]) - 1
    # right frame
    rcols = [c for c in range(rmin, W) if dark[t1 + 1:b0, c].mean() > 0.9]
    right0, right1 = min(rcols), max(rcols)
    # step-axis ticks: short dark runs just left of the left frame (a quarter of its width out)
    reach = max(3, lw // 4)
    probe = dark[:, left0 - reach:left0].all(axis=1)
    yt = sorted([(s + e - 1) / 2.0 for s, e in _runs(probe) if t1 - lw < s and e < b1 + lw], reverse=True)
    if len(yt) != len(STEP_TICKS):
        raise RuntimeError(f"found {len(yt)} step ticks, expected {len(STEP_TICKS)}")
    by, ay = np.polyfit(yt, STEP_TICKS, 1)
    ymis = float(np.max(np.abs(np.array(yt) - (np.array(STEP_TICKS) - ay) / by)))
    # count-axis ticks: short dark runs just below the bottom frame
    probe = dark[b1 + 1:b1 + 1 + reach, :].all(axis=0)
    xt = [(s + e - 1) / 2.0 for s, e in _runs(probe) if left0 - lw < s and e < right1 + lw]
    if len(xt) != len(COUNT_TICKS):
        raise RuntimeError(f"found {len(xt)} count ticks, expected {len(COUNT_TICKS)}")
    bx, ax = np.polyfit(xt, COUNT_TICKS, 1)
    xmis = float(np.max(np.abs(np.array(xt) - (np.array(COUNT_TICKS) - ax) / bx)))
    # horizontal outlines: rows where reddish runs unbroken from the left frame for a stretch
    inside = slice(left1 + 1, right0)
    rowlen = np.zeros(H, int)
    for r in range(t1 + 1, b0):
        rr = _runs(reddish[r, inside])
        rowlen[r] = max((e - s for s, e in rr if s <= 3 * lw), default=0)
    # an outline row: long red run, also across the hatching-free gap; take the rows where the run
    # reaches much further than the hatching alone allows (hatching runs are short)
    hlines = [(s + e - 1) / 2.0 for s, e in _runs(rowlen > 6 * lw)]
    olw = float(np.median([e - s for s, e in _runs(rowlen > 6 * lw)]))
    # the outlines lie on a regular grid of bin edges; fit it, then visit every bin of the grid inside the
    # frame, so that bars of a count or two (too short to show a long outline) are read as well
    pitch0 = float(np.median(np.diff(hlines)))
    k = np.round((np.array(hlines) - hlines[0]) / pitch0)
    pitch, h0 = np.polyfit(k, hlines, 1)
    gmis = float(np.max(np.abs(np.array(hlines) - (h0 + pitch * k))))
    # the raster behind the PDF: the most common length of short reddish runs along rows is one of its pixels
    lens = [e - s for r in range(t1 + 1, b0, 7) for s, e in _runs(reddish[r, inside]) if e - s < 4 * lw]
    q = float(np.bincount(lens).argmax()) if lens else 1.0
    kmin = int(np.ceil((t1 + 1 - h0) / pitch))
    kmax = int(np.floor((b0 - 1 - h0) / pitch))
    out = []
    for kk in range(kmin, kmax):
        y0, y1 = h0 + pitch * kk, h0 + pitch * (kk + 1)
        mid = range(int(y0 + (y1 - y0) / 4), int(y1 - (y1 - y0) / 4) + 1)
        ends = []
        for r in mid:
            cs = np.where(reddish[r, left1 + 1:right0])[0]
            if len(cs):
                ends.append(int(cs.max()) + left1 + 1)
        if len(ends) < len(mid) / 2:
            continue
        xend = float(np.median(ends)) - olw / 2.0 + 0.5
        spread = float(np.max(ends) - np.min(ends))
        yc = (y0 + y1) / 2.0
        step = float(ay + by * yc)
        cnt = float(ax + bx * xend)
        dpx = olw / 2.0 + q + xmis + spread / 2.0
        out.append({"x": step, "y": cnt, "lo": float(cnt - abs(bx) * dpx), "hi": float(cnt + abs(bx) * dpx),
                    "px": [xend, yc],
                    "note": (f"bar {ay + by * y1:.2f}-{ay + by * y0:.2f} nm; right outline at col {xend:.1f} "
                             f"(spread {spread:.0f} px, raster pixel {q:.0f} px); axis misfit step {ymis:.1f} px, "
                             f"count {xmis:.1f} px; bin grid misfit {gmis:.1f} px")})
    return sorted(out, key=lambda d: d["x"])

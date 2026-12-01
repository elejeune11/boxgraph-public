"""Shared reading code for the unfolding-force histograms of Fig. 2b and 2c (p. 3).

The crop holds both panels, stacked, each in its own frame of dark lines, sharing the
x axis printed under panel c. Everything is found in the crop:
- the frames: the four long horizontal dark lines (b top, b bottom, c top, c bottom) and the
  long vertical ones (left and right);
- the x axis from the outward ticks under panel c, matched left to right to the printed
  0, 5, 10, 15, 20;
- each panel's y axis from the outward ticks left of its frame, matched bottom to top to its
  printed labels (b: 0, 50, 100; c: 0, 50);
- a bar at a given force: the rows of the panel at that force, over a window a quarter of a
  pN either side, are walked up from the panel's bottom line; a hatched bar shows partly
  dark rows, its top a fully dark row (the outline) with light above. The count is the
  centre line of that top outline. Where no bar stands the walk stops at the bottom line and
  the count is 0.
"""

import numpy as np

X_LABELS = [0.0, 5.0, 10.0, 15.0, 20.0]


def _runs(v):
    v = np.concatenate([[False], np.asarray(v, bool), [False]])
    d = np.diff(v.astype(int))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


def read_panel(image, at, panel, y_labels):
    dark = image.max(axis=2) < 130
    H, W = dark.shape
    row_sum = dark.sum(axis=1)
    col_sum = dark.sum(axis=0)
    hl = _runs(row_sum > 0.6 * row_sum.max())
    if len(hl) != 4:
        raise RuntimeError(f"found {len(hl)} frame lines, expected 4")
    vl = _runs(col_sum > 0.5 * col_sum.max())
    left0, left1 = vl[0][0], vl[0][1] - 1
    lw = left1 - left0 + 1
    (bt, bb), (ct, cb) = (hl[0], hl[1]), (hl[2], hl[3])
    # x ticks below panel c
    base_c = cb[1] - 1
    xlen = np.zeros(W)
    for c in range(left0 - lw, W):
        r = base_c + 1
        while r < H and dark[r, c]:
            r += 1
        xlen[c] = r - (base_c + 1)
    xt = [(s + e - 1) / 2.0 for s, e in _runs(xlen > 0.75 * xlen.max())]  # majors; minors are half as long
    if len(xt) != len(X_LABELS):
        raise RuntimeError(f"found {len(xt)} x ticks")
    bx, ax = np.polyfit(xt, X_LABELS, 1)
    xmis = float(np.max(np.abs(np.array(xt) - (np.array(X_LABELS) - ax) / bx)))
    top_line, bot_line = (bt, bb) if panel == "b" else (ct, cb)
    p_top = top_line[1]          # first row inside the frame
    p_bot = bot_line[0] - 1      # last row inside the frame
    # y ticks left of the frame, within this panel (the bottom one on the frame line)
    ylen = np.zeros(H)
    for r in range(top_line[0], bot_line[1]):
        c = left0 - 1
        while c >= 0 and dark[r, c]:
            c -= 1
        ylen[r] = left0 - 1 - c
    yt = [(s + e - 1) / 2.0 for s, e in _runs(ylen > 0.5 * ylen.max())]
    if len(yt) != len(y_labels):
        raise RuntimeError(f"panel {panel}: found {len(yt)} y ticks")
    yt = sorted(yt, reverse=True)
    by, ay = np.polyfit(yt, y_labels, 1)
    ymis = float(np.max(np.abs(np.array(yt) - (np.array(y_labels) - ay) / by)))
    base_row = (bot_line[0] + bot_line[1] - 1) / 2.0
    half = 0.25 / bx  # a quarter of a pN, in pixels
    out = []
    for x in at:
        c0 = int(round((x - ax) / bx - half))
        c1 = int(round((x - ax) / bx + half))
        win = dark[:, c0:c1 + 1]
        frac = win.mean(axis=1)
        # hatching crosses a row only here and there: smooth over a few hatch periods
        k = max(3, int(0.04 * (p_bot - p_top)))
        sm = np.convolve(frac, np.ones(k) / k, mode="same")
        r = p_bot
        top_full = None
        full = 0.7  # an outline row: the hatching never darkens more than ~0.4 of a row
        while r > p_top:
            if frac[r] > full:
                top_full = r
            elif sm[r] <= 0.01:
                break
            r -= 1
        body = top_full is not None and top_full < p_bot - 2 * lw and \
            float(np.mean(frac[top_full + lw:p_bot - lw] > full)) < 0.5 if top_full is not None else False
        if top_full is None or top_full > p_bot - lw / 2.0:  # only the blur of the bottom line
            ytop = base_row
            note = "no bar: the walk up stops at the bottom line"
        else:
            # the outline: the block of full rows starting at top_full
            rr = top_full
            while rr < p_bot and frac[rr + 1] > full:
                rr += 1
            if body:
                ytop = (top_full + rr) / 2.0
                note = "bar top outline"
            else:  # a bar lower than its outline: the full rows run down into the bottom line
                ytop = top_full + lw / 2.0 - 0.5
                note = "a bar as low as its outline, merged with the bottom line"
        y = ay + by * ytop
        dpx = lw + 1.0 + ymis
        out.append({"x": float(x), "y": float(max(y, 0.0)) if abs(y) < abs(by) * dpx else float(y),
                    "lo": float(y - abs(by) * dpx), "hi": float(y + abs(by) * dpx),
                    "px": [float((x - ax) / bx), float(ytop)], "px_lo": float(ytop + dpx), "px_hi": float(ytop - dpx),
                    "note": f"panel {panel}: {note}; axis misfit x {xmis:.1f} px, y {ymis:.1f} px"})
    return out

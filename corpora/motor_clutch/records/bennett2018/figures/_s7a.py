"""SI Fig. S7(A): six bars in three pairs (blue 'Native', red 'VD1') with SD bars, and a legend of two
coloured keys above the bars in the same columns. Method in _kit.py; before the bars are read, every run
of colour in a column that does not reach down to the x axis (the legend keys) is painted white, so only
the bars are left. The bars are then split by hue (blue ~240 deg, red ~0 deg)."""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("bennett2018_kit", Path(__file__).with_name("_kit.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)


def read_series(image, hue):
    # lines about twice as thick as in the article's panels (24 px at 1200 dpi): size scale s = 8
    ax = K.calibrate(image, [0, 1, 2, 3], s=8.0)
    img = np.array(image, copy=True)
    col = K.any_colour(img)
    h, w = col.shape
    for c in range(ax.yr + 2, w):
        rr = K.runs(col[:ax.xt, c])
        for (a, b), (a2, _) in zip(rr, rr[1:]):
            # a run separated from the next run of colour below it by more than a cap or outline (8 px at
            # 300 dpi) is a legend key, not part of a bar (a bar is only interrupted by a cap or stem)
            if a2 - b > 8 * 8:
                img[max(0, a - 30):b + 31, c, :3] = 255
    bars = K.read_bars(img, ax, s=8.0)
    hh, _, _ = K.hsv(img)
    out = []
    for b in bars:
        c, r = int(b["px"][0]), int(b["px"][1])
        m = K.colour_mask(img, hue)[r + 20:ax.xt - 10, c - 10:c + 10]
        if m.mean() > 0.5:
            out.append(b)
    # the bar's value is re-read here as the middle of the dark outline on its top edge: the kit's outline
    # search stops at an anti-aliased blue/black blend at the edge of some bars (it then reports the
    # inner edge). Column: a quarter of the bar's width in from its left edge (away from the stem);
    # outline: from the topmost bar colour upward, every pixel darker than 160 in all channels.
    mx = img[..., :3].max(axis=2)
    cm = K.colour_mask(img, hue)
    tol = 2.0 + 2 * ax.ymis
    for i, b in enumerate(out, 1):
        b["x"] = i
        c, r = int(b["px"][0]), int(b["px"][1])
        # the bar's coloured columns in a row just below its top (the dark stem, ~24 px, may split them)
        cols = np.flatnonzero(cm[r + 40, :])
        grp = [g for g in K.groups(cols, gap=40) if g[0] - 40 <= c <= g[-1] + 40]
        left, right = grp[0][0], grp[0][-1]
        oc = int(left + (right - left) / 4)
        top = int(np.flatnonzero(cm[:ax.xt, oc])[0])
        rr = top - 1
        while rr > 0 and mx[rr, oc] < 160:
            rr -= 1
        o_top, o_bot = rr + 1, top - 1
        orow = (o_top + o_bot) / 2.0
        half = (o_bot - o_top + 1) / 2.0 + tol
        b["y"] = float(K.y_of(ax, orow))
        b["lo"] = float(K.y_of(ax, orow + half))
        b["hi"] = float(K.y_of(ax, orow - half))
        b["px"] = [float(c), orow]
    return out

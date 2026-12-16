"""Fig. 3a (p. 3): fraction of unblocked current U against U*[CTX] (nM). D431N: open
circles with a straight line; 9:1 mixture: filled squares with the Eq. 3 curve; a dotted
line (the asymptote) below. Reading method in _mk.py.

Calibration. The x axis is the darkest row near the bottom of the crop; its ticks (above
and below it) are matched to 0, 50, ..., 300. The y axis is the darkest column at the left;
its ticks are matched to 1.00, 0.75, 0.50, 0.25, and the x axis line carries 0.00.

Markers. Filled squares (about 80 px): parts left after an opening of 35 px. Open circles
(about 70 px): template score near rough positions that say which circle is meant. The
legend says the standard errors are smaller than the points, so no bars are read.

Curves. Thin lines: the dark mask (threshold 170, dashes bridged; labels and markers blanked)
traced from seeds on each line.
"""
import importlib.util
import os


def _load(name):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    s = importlib.util.spec_from_file_location("mackinnon1991_" + name, p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


M = _load("_mk")
THR = 128
BOX = (700, 40, 4250, 2215)
LABELS = [(2500, 230, 2960, 370), (2500, 850, 3200, 1000)]  # D431N, DN:WT=9:1
RINGS = [(1228, 214), (1718, 299), (2563, 466), (3320, 575), (3987, 682)]


def axes(image):
    g = M.gray(image)
    H, W = g.shape
    row, hr = M.line_row(g, THR, 2100, 2350, 760, W - 20)
    col, hc = M.line_col(g, THR, 600, 760, 20, 2100)
    xt = M.ticks_x(g, THR, row, hr, 20, W - 20, 40, "either")
    yt = M.ticks_y(g, THR, col, hc, 20, H - 20, 40, "either")
    xa = M.axis(M.match(xt, [(671, 0), (1241, 50), (1800, 100), (2368, 150), (2921, 200), (3492, 250),
                             (4061, 300)]))
    ya = M.axis(M.match(yt, [(114, 1.0), (640, 0.75), (1172, 0.5), (1695, 0.25)]) + [(row, 0.0)])
    return g, xa, ya


def squares(g):
    return M.filled(g, THR, BOX, 35, 2000, 9000)


def read_mix_points(image):
    g, xa, ya = axes(image)
    return [M.point_row(xa, ya, m, note="filled square (9:1 mixture); s.e. smaller than the point (legend)")
            for m in squares(g)]


def read_mut_points(image):
    g, xa, ya = axes(image)
    out = []
    for rough in RINGS:
        m = M.best_open(g, 200, rough, 45, "ring", 70, 7)
        if m is None:
            out.append({"x": float(xa.to_value(rough[0])), "y": None, "note": "no open circle found here"})
            continue
        out.append(M.point_row(xa, ya, m, note=f"open circle (D431N), template score {m['score']:.2f}; "
                                               "s.e. smaller than the point (legend)"))
    return out


def read_curve(image, at, seeds, thr=170, bridge=25, max_gap=120):
    g, xa, ya = axes(image)
    erase = list(LABELS)
    for m in squares(g):
        erase.append((int(m["col"] - 50), int(m["row"] - 50), int(m["col"] + 50), int(m["row"] + 50)))
    for c, r in RINGS:
        erase.append((c - 45, r - 45, c + 45, r + 45))
    mask = M.curve_mask(g, thr, BOX, bridge, erase)
    return M.read_traced(mask, xa, ya, at, seeds, max_gap=max_gap)

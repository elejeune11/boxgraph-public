"""Fig. 3b (p. 3): [ln(0.9)]^-1 * ln(U_mix/U_mut) against CTX concentration (nM), filled
squares with error bars and the Eq. 5 theory curve; a dotted line at 4. Reading method in
_mk.py.

Calibration. The axes are drawn in grey here, so the mask threshold is 200 (215 for faint
ticks). The x axis is the darkest row near the bottom; ticks are taken from two passes
(reach 25 px either side, and reach 14 px above at threshold 215, which finds the fainter
ones), and matched to 0, 100, ..., 500 where detected. The y axis is the darkest column at
the left; its ticks (the same two passes) are matched to 0, 1, ..., 5.

Markers. Filled squares (about 80 px): parts left after an opening of 35 px. Error bars are
grey, partly dotted lines with caps, followed at threshold 215 with gaps of up to 40 px.

Curve. The thin grey theory curve: mask at threshold 215, dashes bridged, squares blanked,
traced from seeds.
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
THR = 200
BOX = (475, 40, 4100, 2215)


def axes(image):
    g = M.gray(image)
    H, W = g.shape
    row, hr = M.line_row(g, THR, 2150, 2350, 520, W - 20)
    col, hc = M.line_col(g, THR, 380, 520, 20, 2150)
    xt = M.ticks_x(g, THR, row, hr, 20, W - 20, 25, "either") + M.ticks_x(g, 215, row, hr, 20, W - 20, 14, "up")
    yt = M.ticks_y(g, THR, col, hc, 20, H - 20, 25, "either") + M.ticks_y(g, 215, col, hc, 20, H - 20, 14, "either")
    xa = M.axis(M.match(xt, [(450, 0), (1151, 100), (1855, 200), (2548, 300), (3260, 400), (3963, 500)],
                        tol=30, optional=True))
    ya = M.axis(M.match(yt, [(31, 5), (467, 4), (906, 3), (1348, 2), (1787, 1), (2229, 0)], tol=30))
    return g, xa, ya


def squares(g):
    return M.filled(g, 128, BOX, 35, 2000, 9000)


def read_points(image):
    g, xa, ya = axes(image)
    out = []
    for m in squares(g):
        rd = M.point_row(xa, ya, m, note="filled square (f_mut = 0.9)")
        out.append(M.add_bars(rd, g, 215, xa, ya, m, gap=40))
    return out


def read_curve(image, at, seeds):
    g, xa, ya = axes(image)
    erase = [(int(m["col"] - 50), int(m["row"] - 50), int(m["col"] + 50), int(m["row"] + 50)) for m in squares(g)]
    mask = M.curve_mask(g, 215, BOX, 25, erase)
    return M.read_traced(mask, xa, ya, at, seeds, max_gap=120)

"""Fig. 1 (p. 2): fraction of unblocked K+ current against CTX concentration (nM).
Wild-type: filled circles; D431N: open circles; 1:1 mixture: open squares; each with its
fitted curve. Reading method in _mk.py.

Calibration. The x axis is the darkest row near the bottom of the crop; its ticks cross it
(both sides) and are matched to the labels 0, 20, 40, 60, 80, 100. The y axis is the darkest
column at the left; its ticks (crossing it) are matched to 1.00, 0.75, 0.50, 0.25, and the x
axis line itself carries 0.00 (the label 0.00 sits on it).

Markers. Wild-type disks: filled parts after an opening of 35 px (disks are about 66 px
across). Open squares (about 76 px) and rings (about 70 px) are found by template score near
rough positions that only say which marker is meant. Error bars on the disks and squares are
followed from the marker's edge along its column.

Curves. Thin lines: the dark mask (threshold 170) with dashes bridged, letters and markers
blanked, traced from a seed on the curve (boxgraph.digitize.trace).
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
BOX = (650, 40, 4250, 2245)  # plot interior, right of the y axis and above the x axis
LABELS = [(1460, 1830, 1680, 1950), (1640, 1840, 2300, 2000), (2740, 320, 3150, 430)]  # WT, DN:WT=1:1, D431N
SQUARES = [(730, 441), (905, 1025), (1183, 1305), (2365, 1790), (4090, 1885)]
RINGS = [(2358, 185), (4085, 280)]


def axes(image):
    g = M.gray(image)
    H, W = g.shape
    row, hr = M.line_row(g, THR, 2150, 2400, 750, W - 20)
    col, hc = M.line_col(g, THR, 500, 750, 20, 2150)
    xt = M.ticks_x(g, THR, row, hr, 20, W - 20, 40, "either")
    yt = M.ticks_y(g, THR, col, hc, 20, H - 20, 40, "either")
    xa = M.axis(M.match(xt, [(620, 0), (1318, 20), (2010, 40), (2698, 60), (3390, 80), (4092, 100)]))
    ya = M.axis(M.match(yt, [(113, 1.0), (661, 0.75), (1201, 0.5), (1738, 0.25)]) + [(row, 0.0)])
    return g, xa, ya


def wt_markers(g):
    return M.filled(g, THR, BOX, 35, 2000, 8000)


def read_wt_points(image):
    g, xa, ya = axes(image)
    out = []
    for m in wt_markers(g):
        rd = M.point_row(xa, ya, m, note="filled circle (wild-type)")
        out.append(M.add_bars(rd, g, 200, xa, ya, m, gap=30))
    return out


def read_open(image, kind):
    g, xa, ya = axes(image)
    out = []
    spots = SQUARES if kind == "square" else RINGS
    for rough in spots:
        if kind == "square":
            m = M.best_open(g, 170, rough, 45, "square", 76, 8)
        else:
            m = M.best_open(g, 200, rough, 45, "ring", 70, 7)
        if m is None:
            out.append({"x": float(xa.to_value(rough[0])), "y": None, "note": f"no open {kind} found here"})
            continue
        rd = M.point_row(xa, ya, m, note=f"open {kind}, template score {m['score']:.2f}")
        if kind == "square":
            rd = M.add_bars(rd, g, 200, xa, ya, m, gap=30)
        out.append(rd)
    return out


def read_curve(image, at, seeds, thr=170, bridge=25, max_gap=120):
    g, xa, ya = axes(image)
    erase = list(LABELS)
    for m in wt_markers(g):
        erase.append((int(m["col"] - 45), int(m["row"] - 45), int(m["col"] + 45), int(m["row"] + 45)))
    for c, r in SQUARES + RINGS:
        erase.append((c - 50, r - 50, c + 50, r + 50))
    mask = M.curve_mask(g, thr, BOX, bridge, erase)
    return M.read_traced(mask, xa, ya, at, seeds, max_gap=max_gap)

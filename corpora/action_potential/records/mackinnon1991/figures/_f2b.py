"""Fig. 2b (p. 3): single-channel current I (pA) against membrane voltage (mV), wild-type
(filled circles) and D431N (open squares, mostly hidden behind the circles), with a line.
Reading method in _mk.py.

Calibration. The x axis is the darkest row near the bottom; its ticks (crossing it) are
matched to -40, 0, 40, 80. The y axis is the darkest column (at V = 0); its ticks are matched
to 1.4 and 0.7, and the x axis line carries 0 (I = 0 is where the axes cross: the two tick
intervals, 1.4 to 0.7 and 0.7 to the axis, are equal on the image).

Markers. Filled circles (about 40 px): parts left after an opening of 21 px. Open squares
(about 34 px) by template score near rough positions; only those standing clear of the
circles are read (at about -40 and +60 mV): the others show only a corner above a circle.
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
BOX = (150, 100, 1500, 1495)
SQUARES = [(205, 1065), (1338, 182)]


def axes(image):
    g = M.gray(image)
    H, W = g.shape
    row, hr = M.line_row(g, THR, 1450, 1580, 700, W - 20)
    col, hc = M.line_col(g, THR, 600, 700, 120, 1450)
    xt = M.ticks_x(g, THR, row, hr, 20, W - 20, 40, "either")
    yt = M.ticks_y(g, THR, col, hc, 20, H - 20, 40, "either")
    xa = M.axis(M.match(xt, [(196, -40), (646, 0), (1096, 40), (1538, 80)], tol=30))
    ya = M.axis(_ymarks(yt, row))
    return g, xa, ya


def _ymarks(yt, row):
    marks = []
    for rough, v in [(161, 1.4), (837, 0.7)]:
        near = [c for c in yt if abs(c - rough) <= 30]
        if not near:
            raise M.D.CalibrationError(f"no tick found near pixel {rough} for the label {v}")
        marks.append((min(near, key=lambda c: abs(c - rough)), v))
    return marks + [(row, 0.0)]


def read_wt(image):
    g, xa, ya = axes(image)
    out = []
    for m in M.filled(g, THR, BOX, 21, 600, 3000):
        out.append(M.point_row(xa, ya, m, note="filled circle (wild-type)"))
    return out


def read_mut(image):
    g, xa, ya = axes(image)
    out = []
    for rough in SQUARES:
        m = M.best_open(g, 170, rough, 25, "square", 34, 5)
        if m is None:
            out.append({"x": float(xa.to_value(rough[0])), "y": None, "note": "no open square found here"})
            continue
        out.append(M.point_row(xa, ya, m, note=f"open square (D431N), template score {m['score']:.2f}"))
    return out

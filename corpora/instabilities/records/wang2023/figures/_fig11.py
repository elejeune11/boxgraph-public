"""Fig. 11 (PDF p. 10): lambda/lambda_c against t/t_c (log-log), numerical circles only, three
colours per panel (colours as Fig. 10, _fig10.colour); the dashed black scaling line
lambda ~ t^(1/4) is a guide with no stated prefactor and is not read.

Calibration: the frame and the y ticks with _common.Cal (major ticks; (a) y ticks 1, 1.25, 1.5,
1.75 found, 2 lies on the frame; (b) 1, 1.5, 2 found, 2.5 on the frame); log y. The x axis has
long ticks only at 1 and 10, so x is fitted (log) through every tick found on both the bottom
and the top side, short ones too, matched in order to 0.8, 0.9, 1, 2, ..., 10, 20 in (a) and
0.9, 1, 2, ..., 10 in (b); the misfit is the largest residual in pixels.
Readings: _bars.staircase (filled rings, 25 px opening; stacks of open circles read ring by ring);
x of a bar is the middle of the level. The legend (lower right) is left out."""
import importlib.util
from pathlib import Path


def _load(name):
    spec = importlib.util.spec_from_file_location("wang2023_" + name, Path(__file__).with_name(name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


C = _load("_common")
B = _load("_bars")
F10 = _load("_fig10")

AXES = {
    "a": ([0.8, 0.9] + list(range(1, 11)) + [20], [1.0, 1.25, 1.5, 1.75]),
    "b": ([0.9] + list(range(1, 11)), [1.0, 1.5, 2.0]),
}
LEGEND = {"a": [(0.55, 0.4, 1.0, 1.0)], "b": [(0.55, 0.45, 1.0, 1.0)]}


def cal(image, panel):
    xl, yl = AXES[panel]
    c = C.Cal(image, [1, 10], yl, x_log=True, y_log=True)
    c0, r0, c1, r1 = c.box
    w, h = c1 - c0, r1 - r0
    thick = max(4, (w + h) // 150)
    bottom = C._edge_ticks(c.d[r1 - 1:r0:-1, c0:c1], 3, max(6, h // 12), thick)
    top = C._edge_ticks(c.d[r0:r1, c0:c1], 3, max(6, h // 12), thick)
    xs = sorted(c0 + x for x, _ in C._both(bottom, top, max(3.0, w / 250)))
    c.ax, c.bx, c.mx = C._fit(xs, sorted(xl), True)
    c.xs = xs
    return c


def num(image, panel, kind):
    c = cal(image, panel)
    return B.staircase(image, c, F10.colour(image, kind), 25, exclude=LEGEND[panel], fill=True,
                       min_area=300, split_tall=True)

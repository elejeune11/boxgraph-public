"""Fig. 7B (p. 14): the -29 mV current as redrawn in panel B (top curve) at the times of the fourth-power fit's open circles. Followed from one seed on the curve at 200 msec, kept to times from 15 msec on (the curves meet near the axis).
The curve is followed as in this file.py and read at the times of the symbols of fig7b_fit4_29.py by
_atsym.py (interpolated across each symbol, 8 msec either side)."""
import importlib.util
import os


def _load(name):
    s = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


_a = _load("_atsym")
_f = _load("_fig7")
SEEDS = [(1495, 1598, 15, 400)]


def read(image, at):
    symbols = _load("fig7b_fit4_29").read(image, [])
    return _a.read_at_symbols(lambda xs: _f.read_curve(image, xs, SEEDS), symbols, 8, log=True, tmin=10)

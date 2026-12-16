"""Fig. 6 (p. 13): the -18 mV g_K trace at the times of the two-time-constant prediction's filled squares.
The curve is followed as in fig6_gK_m18.py and read at the times of the symbols of fig6_fit2_m18.py by
_atsym.py (interpolated across each symbol, 6 msec either side)."""
import importlib.util
import os


def _load(name):
    s = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


_a = _load("_atsym")
_f = _load("_fig6")
SEEDS = _load("fig6_gK_m18").SEEDS


def read(image, at):
    symbols = _load("fig6_fit2_m18").read(image, [])
    return _a.read_at_symbols(lambda xs: _f.read_curve(image, xs, SEEDS), symbols, 6, log=False, tmin=40)

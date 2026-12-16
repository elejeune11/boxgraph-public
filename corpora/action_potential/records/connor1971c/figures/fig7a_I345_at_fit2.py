"""Fig. 7A (p. 14): the -34.5 mV current (middle curve) at the times of the filled squares.
The curve is followed as in fig7a_I345.py and read at the times of the symbols of fig7a_fit2_345.py by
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
SEEDS = _load("fig7a_I345").SEEDS


def read(image, at):
    symbols = _load("fig7a_fit2_345").read(image, [])
    return _a.read_at_symbols(lambda xs: _f.read_curve(image, xs, SEEDS), symbols, 8, log=True, tmin=10)

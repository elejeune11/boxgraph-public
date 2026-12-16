"""Fig. 1d upper trace (p. 1): averaged and summed current of a passive RC circuit, 4,000 positive and
4,000 negative pulses. No thin line: zero is the trace level before the window opened; x is time after
the left arrow (window opening). See _ab.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_specs", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_specs.py"))
S = importlib.util.module_from_spec(_s)
_s.loader.exec_module(S)


def read(image, at):
    return S.read("fig1d_sum", image, at)

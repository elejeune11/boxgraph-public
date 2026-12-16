"""Fig. 2 lower trace (p. 2): sodium current for a single +70 mV pulse from -70 mV, 3.5 degC.
Zero is the thin line through the pre-pulse level; x is time after the left window arrow, which
the figure draws for the upper trace and shares with the lower one (same 0.4 ms bar). See _ab.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_specs", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_specs.py"))
S = importlib.util.module_from_spec(_s)
_s.loader.exec_module(S)


def read(image, at):
    return S.read("fig2_na", image, at)

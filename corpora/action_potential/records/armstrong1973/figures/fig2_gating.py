"""Fig. 2 upper trace (p. 2): presumed gating current, -70 mV holding, +-70 mV pulses, 3.5 degC.
Zero is the thin line under the trace; x is time after the left arrow (window opening). See _ab.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_specs", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_specs.py"))
S = importlib.util.module_from_spec(_s)
_s.loader.exec_module(S)


def read(image, at):
    return S.read("fig2_gating", image, at)

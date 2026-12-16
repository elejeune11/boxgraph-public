"""Fig. 3c (p. 2): presumed gating current, -100 mV holding, +-100 mV pulses, 2 degC.
Zero is the panel's thin line; x is time after the left arrow (window opening); the 0.4 ms bar is
the figure's one, under panel d. See _ab.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_specs", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_specs.py"))
S = importlib.util.module_from_spec(_s)
_s.loader.exec_module(S)


def read(image, at):
    return S.read("fig3c", image, at)

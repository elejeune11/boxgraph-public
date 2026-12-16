"""Fig. 3d (p. 2): gating (off) current at the end of +-70 mV pulses from -70 mV, 2 degC, another axon.
Zero is the panel's thin line; x is time after the left arrow (window opening, 20 us after the end
of the pulses); the 0.4 ms bar is under this panel. See _ab.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_specs", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_specs.py"))
S = importlib.util.module_from_spec(_s)
_s.loader.exec_module(S)


def read(image, at):
    return S.read("fig3d", image, at)

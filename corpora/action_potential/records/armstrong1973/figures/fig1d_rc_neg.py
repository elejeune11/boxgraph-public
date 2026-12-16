"""Fig. 1d lower traces (p. 1), lower branch: current of the passive RC circuit after a negative pulse
(single sweep, drawn dashed). Zero is the trace level before the window opened; x is time after the
left arrow. The branch is the lowest run in each column. See _ab.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_specs", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_specs.py"))
S = importlib.util.module_from_spec(_s)
_s.loader.exec_module(S)


def read(image, at):
    return S.read("fig1d_rc", image, at, mode="bottom")

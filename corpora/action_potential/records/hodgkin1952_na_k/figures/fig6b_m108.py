"""Fig. 6b (p. 11): potassium current trace 8 from the top (V = -108 mV).

Calibration and tracing in _fig8.py: time from the panel's axis, current from the scale bar of
panel a (0, 0.5, 1, 1.5, 2 mA/cm2), zero at the trace's stub before t = 0, counted upward
(inward current is drawn upward), so an outward current reads negative.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig8", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig8.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.trace_stub(image, 1, 7, at, 0, 2.0)

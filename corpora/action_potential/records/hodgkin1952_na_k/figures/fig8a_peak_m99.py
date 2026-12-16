"""Fig. 8a (p. 14): the peak of the fifth sodium conductance trace from the top (label -99).

Calibration and tracing in _fig8.py; the conductance scale is panel b's bar. peaks_a reads the
traces top to bottom, so the first four labels are passed as well and only the fifth is returned.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig8", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig8.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    labels = ["-41", "-55", "-70", "-84"] + list(at)
    return _f.peaks_a(image, labels)[4:]

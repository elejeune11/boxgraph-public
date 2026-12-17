"""Fig. 5 F: current-voltage relationship at the soma, I (nA) against Vm (mV); the dark blue curve (Na channels at the soma).
Adapted from ref. 31. See _fig5.py for the method. The tick values below are the printed labels
and the evenly spaced ticks between them; XE and YE are the values printed at the box edges
(left, right) and (top, bottom), None where no label stands at an edge."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("brette_fig5", Path(__file__).with_name("_fig5.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

XT = [-70, -65, -60, -55, -50]
YT = [0.3, 0.25, 0.2, 0.15, 0.1, 0.05, 0]
XE = (None, None)
YE = (None, None)


def read(image, at):
    cal = F.calibrate(image, XT, YT, XE, YE)
    return F.curve(cal, at, 'blue')

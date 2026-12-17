"""Fig. 5 E: proportion of open Na channels m against Vm (mV); the dark blue curve (Na channels at the soma).
Adapted from ref. 31. See _fig5.py for the method. The tick values below are the printed labels
and the evenly spaced ticks between them; XE and YE are the values printed at the box edges
(left, right) and (top, bottom), None where no label stands at an edge."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("brette_fig5", Path(__file__).with_name("_fig5.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

XT = [-70, -65, -60, -55, -50, -45, -40, -35]
YT = [0.8, 0.6, 0.4, 0.2]
XE = (None, -30)
YE = (1, 0)


def read(image, at):
    cal = F.calibrate(image, XT, YT, XE, YE)
    return F.curve(cal, at, 'blue')

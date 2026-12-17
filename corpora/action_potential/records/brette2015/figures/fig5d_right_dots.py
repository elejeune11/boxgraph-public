"""Fig. 5 D right (Na channels at 40 um): Na current I (nA) against axonal voltage Va (mV); the black dots (intersections of the axonal-current lines with the Na current).
Adapted from ref. 31. See _fig5.py for the method. The tick values below are the printed labels
and the evenly spaced ticks between them; XE and YE are the values printed at the box edges
(left, right) and (top, bottom), None where no label stands at an edge."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("brette_fig5", Path(__file__).with_name("_fig5.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

XT = [-60, -50, -40, -30, -20, -10]
YT = [0.4, 0.3, 0.2, 0.1]
XE = (None, None)
YE = (0.5, 0)


def read(image, at):
    cal = F.calibrate(image, XT, YT, XE, YE)
    return F.dots(cal)

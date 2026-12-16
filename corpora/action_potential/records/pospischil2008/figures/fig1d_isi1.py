"""Fig. 1d (p. 6): the red curve (first ISI) of the RS model. The darker firebrick curve (a later ISI)
is about 30 colour units away and outside the tolerance. See _fi.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fi", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fi.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read_curve(image, at, (219, 41, 26), 15, x_labels=[0.2, 0.4, 0.6, 0.8], x_step=0.2, x_axis_val=0.2,
                        y_labels=[0, 20, 40, 60, 80, 100], y_step=20)

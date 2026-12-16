"""Fig. 3b (p. 8): the red '1st spike' curve, rate of the first ISI of the recorded FS cell.
The y axis has an unlabelled top tick, dropped because 400 is not a printed label. See _fi.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fi", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fi.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read_curve(image, at, (220, 42, 29), 20, x_labels=[0.4, 0.5, 0.6, 0.7, 0.8], x_step=0.1, x_axis_val=0.4,
                        y_labels=[0, 100, 200, 300], y_step=100)

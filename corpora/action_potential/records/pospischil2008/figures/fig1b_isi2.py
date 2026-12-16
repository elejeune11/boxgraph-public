"""Fig. 1b (p. 6): the cyan curve (second in the legend), rate of the second ISI of the recorded RS cell. See _fi.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fi", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fi.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read_curve(image, at, (129, 215, 222), 20, x_labels=[0.2, 0.4, 0.6, 0.8], x_step=0.2, x_axis_val=0.2,
                        y_labels=[0, 50, 100, 150, 200, 250], y_step=50)

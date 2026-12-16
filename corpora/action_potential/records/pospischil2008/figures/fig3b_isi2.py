"""Fig. 3b (p. 8): the cyan curve (second ISI) of the recorded FS cell; it runs mostly under the
green and blue curves, so several points are partly hidden or hidden. See _fi.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fi", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fi.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read_curve(image, at, (129, 215, 222), 20, x_labels=[0.4, 0.5, 0.6, 0.7, 0.8], x_step=0.1, x_axis_val=0.4,
                        y_labels=[0, 100, 200, 300], y_step=100)

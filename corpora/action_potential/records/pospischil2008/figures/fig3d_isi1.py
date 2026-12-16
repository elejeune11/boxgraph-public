"""Fig. 3d (p. 8): the FS model's ten ISI curves overlap into one stack (no adaptation); the red first-ISI
curve shows only as a thin edge under the black ones. The reading is the whole stack, centre and extent:
the first-ISI rate lies inside it. See _fi.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fi", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fi.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read_bundle(image, at, x_labels=[0.2, 0.4, 0.6, 0.8], x_step=0.2, x_axis_val=0.2,
                         y_labels=[0, 20, 40, 60, 80, 100], y_step=20)

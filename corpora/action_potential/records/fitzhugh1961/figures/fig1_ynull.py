"""Fig. 1 (PDF p. 4): the broken straight y nullcline (labelled y-dot = 0), y against x, z = 0.
Calibration in _plane.py (BVP labels: y 1, 0, -1; x -1, 0, 1, 2, with -2 under the y axis).
Read dash by dash with _dashline.py; the seed dash is the ink piece nearest to (x, y) =
(0.3, 0.5), a dash of the falling straight line between the label y-dot = 0 and the upper
trajectories."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_dashline", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_dashline.py"))
D = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(D)


def read(image, at):
    return D.read(image, at, 0.3, 0.5)

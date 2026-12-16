"""Fig. 11, below left (PDF p. 16): the HH (I, V) characteristic of the complete (V, m, h, n) system,
the falling curve labelled "(V, m, h, n)", I (mA/cm2) against V (mV, HH convention). Calibration
in _fig11.py. Followed from the first ink from 40 px below the V axis (past the tick itself) in
the column of the V = -50 tick.
Where it runs along the V axis (near V = 0) or crosses a dashed line, no value is read."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig11", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig11.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    cal = F.lower_left(image)
    r = cal["axis_r"][1]
    return F.read_from_seed(image, at, cal, -50.0, "top", r + 40, image.shape[0])

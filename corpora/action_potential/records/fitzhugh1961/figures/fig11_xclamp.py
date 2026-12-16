"""Fig. 11, above right (PDF p. 16): the BVP (z, t) curve under x-clamp, z against t (model time).
Calibration in _fig11.py. The only curve; followed from the first ink from 40 px below the t axis
(past the tick itself) in the column of the t = 6 tick (the dashed z2 line lies lower)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig11", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig11.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    cal = F.upper_right(image)
    r = cal["axis_r"][1]
    return F.read_from_seed(image, at, cal, 6.0, "top", r + 40, image.shape[0])

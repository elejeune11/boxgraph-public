"""Fig. 11, below right (PDF p. 16): the HH (I, t) curve under V-clamp from V1 = 0 to V2, I (mA/cm2)
against t (ms). Calibration in _fig11.py. The only curve; followed from the first ink from 40 px
below the t axis (past the tick itself) in the column of the t = 4 ms tick. Where it merges with the dashed I2 line (late times)
or the axes, no value is read."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig11", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig11.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    cal = F.lower_right(image)
    r = cal["axis_r"][1]
    return F.read_from_seed(image, at, cal, 4.0, "top", r + 40, image.shape[0])

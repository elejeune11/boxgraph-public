"""Fig. 6 (p. 7): shared calibration. Crossing axes: x (V2, V1) ticks every 10 mV with the
y axis at 0; y (I2, I1) ticks every 0.1 mA/cm2 with the x axis at 0 (labels 1, 1.5 matched)."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_hh", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_hh.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)


def setup(image):
    fr = H.C.Frame(image)
    cal = H.C.cross_axes(fr, tick_len=12, min_gap=80, x_step=10, y_step=0.1)
    return fr, cal

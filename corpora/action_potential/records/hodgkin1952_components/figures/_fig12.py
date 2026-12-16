"""Fig. 12 (p. 17): shared calibration. Crossing axes: x (V2, V1) ticks every 10 mV (about
120 px at 900 dpi) with the y axis at 0; y (I2, I1) ticks at 1.0, -1.0 and -2.0 mA/cm2 with
the x axis at 0."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_hh", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_hh.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)


def setup(image):
    fr = H.C.Frame(image)
    cal = H.C.cross_axes(fr, tick_len=12, min_gap=80, x_step=10, y_step=1.0, x_px=120, y_px=600)
    return fr, cal

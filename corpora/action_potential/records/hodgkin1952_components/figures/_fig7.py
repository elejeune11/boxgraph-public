"""Fig. 7 (p. 9): shared calibration. Crossing axes: x ticks every 50 mV (labels -150, -100,
50 matched) with the y axis at 0; y ticks every 1 mA/cm2 (labels -1 to 4) with the x axis at 0."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_hh", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_hh.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)


def setup(image):
    fr = H.C.Frame(image)
    cal = H.C.cross_axes(fr, tick_len=12, min_gap=200, x_step=50, y_step=1.0, x_px=394, y_px=394)
    return fr, cal

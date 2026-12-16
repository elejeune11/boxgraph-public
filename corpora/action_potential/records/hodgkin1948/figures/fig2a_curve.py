"""Text-fig. 2, curve a (class 1 axon): the drawn recovery curve from just past the open circle at
~3.55 ms to just before the open circle at ~6.1 ms where it joins the 100 % line. Calibration and
tracing in _fig2.py; followed column by column from a seed at 4.5 ms, where only curve a lies near
95 % (curve b is above 120 %, the dashed line at 100 %). The steep foot below 3.8 ms is not read
from the line: it runs through three open circles, which hide it (those points are fig2a_points)."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig2", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig2.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)
Fig = _m.Fig


def read(image, at):
    F = Fig(image)
    return F.read_curve(at, [(3.75, 5.9, (4.5, 95.0))], "curve a (drawn line)")

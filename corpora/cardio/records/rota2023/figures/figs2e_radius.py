"""Fig. S2(e), left (PDF p. 14): the blue line, probability per bin of the network median radius of the eight-vessel network, each vessel with its own nominal radius. See _s2.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("rota_s2", Path(__file__).with_name("_s2.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)

X_LABELS = [10, 12, 14, 16, 18, 20]
Y_LABELS = [0, 0.005, 0.01, 0.015]


def read(image, at):
    cal = S.F.calibrate_box(image, X_LABELS, Y_LABELS, thr=200, ends=(True, True, True, False))
    return S.read_curve(image, at, cal)

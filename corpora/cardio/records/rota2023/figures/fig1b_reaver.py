"""Fig. 1(b) (PDF p. 3): cumulative length (mm) against branch length (um), single image: the green horizontal line (REAVER total length).
The line is a colour mask (MATLAB green); see _s2.read_curve for how a line is read at each x. A step's
vertical riser makes the run tall there: the interval says so."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("rota_s2", Path(__file__).with_name("_s2.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)
F = S.F

X_LABELS = [0, 100, 200, 300, 400, 500]
Y_LABELS = [0, 2, 4, 6, 8, 10, 12, 14, 16]


def read(image, at):
    cal = F.calibrate_box(image, X_LABELS, Y_LABELS)
    im = image[..., :3].astype(int)
    return S.read_curve(image, at, cal, (im[..., 1] - im[..., 0] > 30) & (im[..., 1] - im[..., 2] > 60) & (im[..., 1] > 110))

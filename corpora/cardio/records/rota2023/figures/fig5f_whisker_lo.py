"""Fig. 5(f) (PDF p. 8): the grey box plots of computed branch wall shear stress, the whisker_lo of each box (x: applied pressure difference). See _box.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("rota_box", Path(__file__).with_name("_box.py"))
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)

Y_LABELS = [0.00001, 0.0001, 0.001, 0.01, 0.1, 1, 10]
CATS = [100, 200, 400]


def read(image, at):
    return B.read_stat(image, Y_LABELS, CATS, "grey", "whisker_lo")

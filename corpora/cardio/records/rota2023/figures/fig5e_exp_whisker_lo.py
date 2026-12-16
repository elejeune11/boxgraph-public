"""Fig. 5(e) (PDF p. 8): the black (experimental, bead tracking) box plots of velocity, the whisker_lo of each box (x: applied pressure difference). See _box.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("rota_box", Path(__file__).with_name("_box.py"))
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)

Y_LABELS = [1, 10, 100, 1000, 10000]
CATS = [100, 200, 400]


def read(image, at):
    return B.read_stat(image, Y_LABELS, CATS, "black", "whisker_lo")

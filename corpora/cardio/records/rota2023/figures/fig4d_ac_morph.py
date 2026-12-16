"""Fig. 4(d): AC bars, end of the orange segment (segmentation + morphological measurements, cumulative). See _f4d.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("rota_f4d", Path(__file__).with_name("_f4d.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_end(image, "AC", 1)

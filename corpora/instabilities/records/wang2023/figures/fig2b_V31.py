"""Fig. 2(b) (PDF p. 5): the yellow dots, indentation rate 31.3 mm/min. Reading code in _fig2b.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("wang2023_fig2b", Path(__file__).with_name("_fig2b.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_series(image, "yellow")

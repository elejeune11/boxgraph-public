"""Fig. H17 D, right top (Pr5; log axis) (page 46): the bold blue line with dots (New model): the five-state model's prediction (Appendix H). Read with the Fig. 5D method (_fig5d.py beside this file: same
plotting style); the labels below are the printed tick labels, frame edges first and last as there."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig5d", Path(__file__).with_name("_fig5d.py"))
_f = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_f)


def read(image, at):
    return _f.read(image, at, [-120, -100, -80, -60], [1, 10, 100, 1000], "blue", x_edges=True, y_edges="bottom", y_scale="log10")

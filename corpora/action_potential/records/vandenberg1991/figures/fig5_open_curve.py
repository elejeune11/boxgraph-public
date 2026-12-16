"""Fig. 5A (p. 10): the predicted open-time density (solid line), one panel per voltage. y ticks
every 0.1 (labelled every 0.2), x ticks every 0.5 ms (labelled every 1). See open_hist_common."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("open_hist_common", os.path.join(os.path.dirname(__file__), "open_hist_common.py"))
_c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_c)


def read(image, at):
    return _c.read_curve(image, at, 0.1, 0.5)

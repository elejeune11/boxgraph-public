"""Fig. 4civ (PDF p. 7): the measured trace of panel civ; time ticks every 100 ms. See _fig4.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig4", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig4.py"))
_k = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_k)

STEP = 100


def read(image, at):
    return _k.read_panel(image, at, STEP)

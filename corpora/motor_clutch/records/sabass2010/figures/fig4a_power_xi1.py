"""Fig. 4(a), the black dotted 'friction power (xi*=1)' curve. Shared code and calibration in _fig4a_power.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sabass2010_fig4a_power", os.path.join(os.path.dirname(__file__), "_fig4a_power.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.curve(image, at, 'black')

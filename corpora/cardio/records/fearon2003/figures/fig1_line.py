"""Fig. 1 (PDF p. 3): the regression line of IMR on TMR, read at the requested TMR values.

Read by the shared code in _fig1.py: in each requested column, the one thin ink run inside the plot
frame that is not near a marker; its centre, +- (half its thickness + half an image pixel + the
calibration misfit). A column with no such run, or more than one, is not read.
"""
import importlib.util
from pathlib import Path


def _mod():
    spec = importlib.util.spec_from_file_location("fearon2003_fig1", Path(__file__).with_name("_fig1.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read(image, at):
    return _mod().read_line(image, at)

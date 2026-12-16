"""Fig. 10A (p. 19): the recorded membrane voltage (continuous line), as the change from its level before the stimulus.
See _fig10.py for the calibration (scale bars; t from the step onset in C, V and I from their
levels before the stimulus) and _cs.py for following the line, one seed per stretch: before and during the hyperpolarizing step, then from the minimum on."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig10", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig10.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)

SEEDS = [(885, 1530, -100, 489), (2085, 585, 489, 1300)]


def read(image, at):
    return _f.read_voltage(image, at, SEEDS)

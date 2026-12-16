"""SI Fig. 3a (p. 19), right panel (Htr3a 474637203): the red exponential fit, threshold against time since the
last spike. See _sfig3.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_sfig3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_sfig3.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_fit(image, at, ['0.00', '0.01', '0.02', '0.03', '0.04', '0.05', '0.06', '0.07'], ['-36.0', '-35.5', '-35.0', '-34.5', '-34.0', '-33.5', '-33.0', '-32.5', '-32.0'])

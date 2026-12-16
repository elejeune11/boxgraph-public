"""SI Fig. 3b (p. 19), right panel (Ctgf 512322162): the red exponential fit, threshold against time since the
last spike. See _sfig3.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_sfig3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_sfig3.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_fit(image, at, ['0.00', '0.05', '0.10', '0.15', '0.20', '0.25', '0.30', '0.35'], ['-44', '-43', '-42', '-41', '-40', '-39'])

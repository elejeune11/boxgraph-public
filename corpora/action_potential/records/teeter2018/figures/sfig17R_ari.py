"""SI Fig. 17 (p. 35), panel 'Comparison to clustering by features': the red (adjusted Rand index, right axis) markers, median and 5-95% bar, per category
(GLIF1, GLIF2, GLIF3, GLIF4, Features no spike-shape, GLIF1-4 + spike shape). See _sfig17.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_sfig17", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_sfig17.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read(image, at, "red", 9, ['0.0', '0.5', '1.0', '1.5', '2.0'], ['0', '0.05', '0.1', '0.15', '0.2', '0.25', '0.3'])

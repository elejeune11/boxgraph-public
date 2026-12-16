"""Fig. S3 (p. 41): one panel and colour, named by this file (measure_optimizer_opt|brute). See _figs3.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_figs3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_figs3.py"))
_f = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_f)


def read(image, at):
    return _f.read_named(image, at, __file__)

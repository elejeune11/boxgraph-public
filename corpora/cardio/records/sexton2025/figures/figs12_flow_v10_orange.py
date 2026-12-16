"""Fig. S12 (p. 61): one panel and series, named by this file (measure_vessel_colour). See _figs12.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_figs12", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_figs12.py"))
_f = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_f)


def read(image, at):
    return _f.read_named(image, at, __file__)

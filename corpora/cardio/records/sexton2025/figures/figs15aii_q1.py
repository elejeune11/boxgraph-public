"""Fig. S15A(ii) (p. 65): one statistic of the violins, named by this file. See _figs15aii.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_figs15aii", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_figs15aii.py"))
_f = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_f)


def read(image, at):
    return _f.read_named(image, at, __file__)

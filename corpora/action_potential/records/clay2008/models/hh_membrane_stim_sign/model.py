# Variant of hh_membrane: the stimulus current depolarizes (stim_sign = +1). All code is hh_membrane's.
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("clay2008_hh_membrane", Path(__file__).parent.parent / "hh_membrane" / "model.py")
_hh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_hh)


def run(inputs, settings):
    return _hh.evaluate(inputs, settings, stim_sign=1.0)

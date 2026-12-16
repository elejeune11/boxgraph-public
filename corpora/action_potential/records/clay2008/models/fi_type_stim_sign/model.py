# Variant of fi_type: the stimulus current depolarizes (stim_sign = +1), as in hh_membrane_stim_sign.
# All code is fi_type's.
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("clay2008_fi_type", Path(__file__).parent.parent / "fi_type" / "model.py")
_fi = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_fi)


def run(inputs, settings):
    return _fi.evaluate(inputs, settings, stim_sign=1.0)
